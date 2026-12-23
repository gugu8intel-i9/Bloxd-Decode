#!/usr/bin/env python3
"""Map each WASM function to the Rust source locations and messages it refers to.

Needs wasm2wat and wasm-decompile from wabt. Writes data/functions/*.tsv, and
full pseudocode to site/decompiled/ (not committed).

Evidence, not names: a file listed for a function means the function holds a
panic location in that file. Inlined callees bring their locations with them.
"""
import glob
import os
import re
import struct
import subprocess
import sys
from collections import defaultdict

from extract_static import parse_wasm, uleb

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(ROOT, "data", "functions")


def sleb(buf, pos):
    value = shift = 0
    while True:
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if byte < 0x80:
            return (value - (1 << shift) if byte & 0x40 else value), pos


def data_segments(buf):
    """Active data segments as (address, bytes)."""
    segments = []
    pos = 8
    while pos < len(buf):
        section = buf[pos]
        size, pos = uleb(buf, pos + 1)
        if section == 11:
            count, cursor = uleb(buf, pos)
            for _ in range(count):
                mode, cursor = uleb(buf, cursor)
                if mode == 2:
                    _, cursor = uleb(buf, cursor)
                address = None
                if mode != 1:
                    if buf[cursor] != 0x41:
                        raise ValueError("data offset is not an i32.const")
                    address, cursor = sleb(buf, cursor + 1)
                    if buf[cursor] != 0x0B:
                        raise ValueError("data offset expression too long")
                    cursor += 1
                length, cursor = uleb(buf, cursor)
                if address is not None:
                    segments.append((address, buf[cursor:cursor + length]))
                cursor += length
        pos += size
    return segments


def short_path(path):
    """Drop build-machine prefixes; standard library files start with std:."""
    path = re.sub(r"^.*rustlib/src/rust/library/", "std:", path)
    return re.sub(r"^/rust/deps/", "", path)


class Memory:
    def __init__(self, segments):
        self.segments = sorted(segments)

    def read(self, address, length):
        for start, blob in self.segments:
            if start <= address and address + length <= start + len(blob):
                return blob[address - start:address - start + length]
        return None

    def locations(self):
        """Address -> (file, line) for every core::panic::Location in data."""
        found = {}
        for start, blob in self.segments:
            for offset in range(-start % 4, len(blob) - 15, 4):
                pointer, length, line, column = struct.unpack_from("<IIII", blob, offset)
                if not (3 < length < 200 and 0 < line < 100000 and 0 < column < 1000):
                    continue
                path = self.read(pointer, length)
                if path and path.endswith(b".rs") and all(32 < c < 127 for c in path):
                    found[start + offset] = (short_path(path.decode()), line)
        return found

    def message(self, address, length):
        if not 12 <= length <= 200:
            return None
        blob = self.read(address, length)
        if not blob or not all(32 <= c < 127 for c in blob) or b" " not in blob:
            return None
        return blob.decode()


def walk_functions(wat, memory, locations):
    functions = {}
    current = None
    previous = None
    header = re.compile(r"^  \(func \(;(\d+);\)")
    constant = re.compile(r"^\s+i32\.const (-?\d+)\)*$")
    call = re.compile(r"^\s+call (\d+)\b")
    for line in wat:
        found = header.match(line)
        if found:
            current = functions[int(found.group(1))] = {
                "lines": 0, "calls": set(), "sources": defaultdict(set), "messages": set()}
            previous = None
            continue
        if current is None:
            continue
        if line.startswith("  ("):
            current = None
            continue
        current["lines"] += 1
        found = constant.match(line)
        if found:
            value = int(found.group(1)) & 0xFFFFFFFF
            if value in locations:
                path, number = locations[value]
                current["sources"][path].add(number)
            if previous is not None:
                message = memory.message(previous, value)
                if message:
                    current["messages"].add(message)
            previous = value
            continue
        previous = None
        found = call.match(line)
        if found:
            current["calls"].add(int(found.group(1)))
    return functions


def read_glue(name, column):
    """data/<name>.tsv from tools/glue.js as {(module, function index): text}."""
    path = os.path.join(ROOT, "data", name + ".tsv")
    if not os.path.exists(path):
        sys.exit("run node tools/glue.js first")
    with open(path, encoding="utf-8") as handle:
        rows = [line.rstrip("\n").split("\t") for line in handle][1:]
    return {(row[0], int(row[1])): row[column] for row in rows}


def own_files(function):
    """bloxd's own source files a function refers to: no std:, no crates."""
    return {p for p in function["sources"] if not p.startswith("std:") and "-" not in p.split("/")[0]}


def caller_files(functions, called_by):
    """File hints for functions with no location: index -> the one file all direct callers belong to.

    A caller belongs to a file through its own location or through an earlier
    hint, so hints follow call chains until nothing changes.
    """
    hints = {}
    changed = True
    while changed:
        changed = False
        for index, function in functions.items():
            if function["sources"] or index in hints:
                continue
            files = set()
            for caller in called_by.get(index, ()):
                known = own_files(functions[caller]) or ({hints[caller]} if caller in hints else set())
                if not known:
                    files = set()
                    break
                files |= known
            if len(files) == 1:
                hints[index] = files.pop()
                changed = True
    return hints


def main():
    imports = read_glue("imports", 3)
    js_exports = read_glue("exports", 3)
    os.makedirs(OUT, exist_ok=True)
    pseudo = os.path.join(SITE, "decompiled")
    os.makedirs(pseudo, exist_ok=True)
    paths = sorted(glob.glob(os.path.join(SITE, "*.wasm")))
    if not paths:
        sys.exit("no WASM files in site/; run tools/fetch.py")
    summary = []
    for path in paths:
        name = os.path.basename(path).split("_bg.")[0]
        with open(path, "rb") as handle:
            buf = handle.read()
        info = parse_wasm(buf)
        memory = Memory(data_segments(buf))
        locations = memory.locations()
        wat_path = os.path.join(pseudo, name + ".wat")
        subprocess.run(["wasm2wat", "--enable-all", path, "-o", wat_path], check=True)
        subprocess.run(["wasm-decompile", "--enable-all", path, "-o", os.path.join(pseudo, name + ".dcmp")], check=True)
        with open(wat_path, encoding="utf-8", errors="replace") as handle:
            functions = walk_functions(handle, memory, locations)
        if len(functions) != info["functions"]:
            sys.exit(f"{name}: parsed {len(functions)} functions, module declares {info['functions']}")
        exports = defaultdict(list)
        for export in info["exports"]:
            if export["kind"] == "func":
                exports[export["index"]].append(export["name"])
        called_by = defaultdict(set)
        for index, function in functions.items():
            for target in function["calls"]:
                if target != index:
                    called_by[target].add(index)
        hints = caller_files(functions, called_by)
        rows = ["index\texport\tjs_callers\twat_lines\tcalls\tcalled_by\tbrowser_calls\tsource_locations\tonly_caller_file\tmessages"]
        for index, function in sorted(functions.items()):
            sources = "; ".join(f"{p}:{','.join(map(str, sorted(n)))}" for p, n in sorted(function["sources"].items()))
            browser = sorted({imports[(name, t)] for t in function["calls"] if (name, t) in imports} - {"(none named)"})
            rows.append("\t".join([
                str(index), ",".join(exports.get(index, [])), js_exports.get((name, index), ""),
                str(function["lines"]), str(len(function["calls"])), str(len(called_by.get(index, ()))),
                " | ".join(browser), sources,
                hints.get(index, ""),
                " | ".join(sorted(function["messages"])[:4])]))
        with open(os.path.join(OUT, name + ".tsv"), "w", encoding="utf-8") as handle:
            handle.write("\n".join(rows) + "\n")
        located = sum(1 for f in functions.values() if f["sources"])
        summary.append((name, len(functions), located, len(hints)))
        print(f"{name}: {len(functions)} functions, {located} with a source location")
    total = [sum(row[i] for row in summary) for i in (1, 2, 3)]
    print(f"total: {total[0]} functions, {total[1]} with a source location, {total[2]} more with one caller file")


if __name__ == "__main__":
    main()
