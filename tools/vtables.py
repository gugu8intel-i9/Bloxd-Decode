#!/usr/bin/env python3
"""Find the Rust trait tables (vtables) in each module's data.

A trait table is [drop, size, align, method, ...], with functions stored as
indices into the WASM table. Run after funcmap.py: it reads the .wat files and
data/functions/. Writes data/vtables.tsv. The layout match is a heuristic.
"""
import csv
import glob
import os
import re
import struct

from extract_static import uleb
from funcmap import ROOT, SITE, data_segments, sleb


def table_functions(buf):
    """Table slot -> function index, from the active element segments."""
    slots = {}
    pos = 8
    while pos < len(buf):
        section = buf[pos]
        size, pos = uleb(buf, pos + 1)
        if section == 9:
            count, cursor = uleb(buf, pos)
            for _ in range(count):
                flags, cursor = uleb(buf, cursor)
                if flags != 0 or buf[cursor] != 0x41:
                    raise ValueError(f"unsupported element segment, flags {flags}")
                offset, cursor = sleb(buf, cursor + 1)
                length, cursor = uleb(buf, cursor + 1)  # skip the end opcode
                for slot in range(offset, offset + length):
                    slots[slot], cursor = uleb(buf, cursor)
        pos += size
    return slots


def find_tables(segments, slots, referenced):
    """Vtables that start at an address the code loads as a constant."""
    for start, blob in segments:
        words = {start + i: struct.unpack_from("<I", blob, i)[0] for i in range(-start % 4, len(blob) - 3, 4)}
        for address in sorted(referenced & words.keys()):
            drop, size, align = (words.get(address + i) for i in (0, 4, 8))
            if align not in (1, 2, 4, 8, 16) or size is None or size >= 1 << 24 or size % align:
                continue
            if drop != 0 and drop not in slots:
                continue
            methods, at = [], address + 12
            # Stop at the next address the code refers to: another object starts.
            while words.get(at) in slots and at not in referenced:
                methods.append(slots[words[at]])
                at += 4
            if methods:
                yield address, size, align, slots.get(drop), methods


def main():
    rows = ["module\taddress\tsize\talign\tdrop\tmethods\tmethod_source_files"]
    for path in sorted(glob.glob(os.path.join(SITE, "*.wasm"))):
        module = os.path.basename(path).split("_bg.")[0]
        with open(path, "rb") as handle:
            buf = handle.read()
        with open(os.path.join(SITE, "decompiled", module + ".wat"), encoding="utf-8", errors="replace") as handle:
            referenced = {int(n) for n in re.findall(r"i32\.const (\d+)", handle.read())}
        with open(os.path.join(ROOT, "data", "functions", module + ".tsv"), encoding="utf-8") as handle:
            sources = {int(r["index"]): r["source_locations"] for r in csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE)}
        found = list(find_tables(data_segments(buf), table_functions(buf), referenced))
        methods_seen = set()
        for address, size, align, drop, methods in found:
            # source_locations reads "file.rs:1,2; other.rs:3"; std: is left out.
            files = sorted({part.split(":")[0] for m in methods
                            for part in sources.get(m, "").split("; ") if part and not part.startswith("std:")})
            methods_seen.update(methods)
            rows.append("\t".join([module, str(address), str(size), str(align), "" if drop is None else str(drop),
                                   " ".join(map(str, methods)), " ".join(files)]))
        print(f"{module}: {len(found)} tables, {len(methods_seen)} distinct methods")
    with open(os.path.join(ROOT, "data", "vtables.tsv"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
