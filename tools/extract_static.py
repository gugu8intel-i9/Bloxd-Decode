#!/usr/bin/env python3
"""Text and WASM tables that need no JavaScript execution."""
import glob
import hashlib
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
DATA = os.path.join(ROOT, "data")


def uleb(buf, pos):
    value = shift = 0
    while True:
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def text(buf, pos):
    size, pos = uleb(buf, pos)
    return buf[pos:pos + size].decode("utf-8"), pos + size


def limits(buf, pos):
    flags, pos = uleb(buf, pos)
    low, pos = uleb(buf, pos)
    high = None
    if flags & 1:
        high, pos = uleb(buf, pos)
    return low, high, pos


def parse_wasm(buf):
    if buf[:8] != b"\0asm\x01\0\0\0":
        raise ValueError("not a version 1 WASM module")
    kinds = ("func", "table", "memory", "global", "tag")
    info = {"imports": [], "exports": [], "functions": 0, "memory": [], "code_bytes": 0, "data_bytes": 0}
    pos = 8
    while pos < len(buf):
        section = buf[pos]
        size, pos = uleb(buf, pos + 1)
        end = pos + size
        if end > len(buf):
            raise ValueError("truncated section")
        cursor = pos
        if section == 2:
            count, cursor = uleb(buf, cursor)
            for _ in range(count):
                module, cursor = text(buf, cursor)
                name, cursor = text(buf, cursor)
                kind = buf[cursor]
                cursor += 1
                if kind == 0:
                    _, cursor = uleb(buf, cursor)
                elif kind == 1:
                    _, _, cursor = limits(buf, cursor + 1)
                elif kind == 2:
                    low, high, cursor = limits(buf, cursor)
                    info["memory"].append({"min_pages": low, "max_pages": high, "imported": True})
                elif kind == 3:
                    cursor += 2
                else:
                    _, cursor = uleb(buf, cursor + 1)
                info["imports"].append({"module": module, "name": name, "kind": kinds[kind]})
        elif section == 3:
            info["functions"], _ = uleb(buf, cursor)
        elif section == 5:
            count, cursor = uleb(buf, cursor)
            for _ in range(count):
                low, high, cursor = limits(buf, cursor)
                info["memory"].append({"min_pages": low, "max_pages": high, "imported": False})
        elif section == 7:
            count, cursor = uleb(buf, cursor)
            for _ in range(count):
                name, cursor = text(buf, cursor)
                kind = buf[cursor]
                index, cursor = uleb(buf, cursor + 1)
                info["exports"].append({"name": name, "kind": kinds[kind], "index": index})
        elif section == 10:
            info["code_bytes"] = size
        elif section == 11:
            info["data_bytes"] = size
        pos = end
    return info


def wasm_tables():
    modules = []
    for path in sorted(glob.glob(os.path.join(SITE, "*.wasm"))):
        with open(path, "rb") as handle:
            buf = handle.read()
        info = parse_wasm(buf)
        # Rust panic locations are packed end to end, so each match starts at a
        # crate folder to avoid gluing on the preceding string.
        paths = re.findall(rb"(?:src|patches|crates|[a-z0-9_]+-\d+\.\d+\.\d+)/[A-Za-z0-9_\-/]{1,120}\.rs", buf)
        crates = re.findall(rb"/([a-z][a-z0-9_-]*?)-(\d+\.\d+\.\d+)/src/", buf)
        modules.append({
            "file": os.path.basename(path),
            "bytes": len(buf),
            "sha256": hashlib.sha256(buf).hexdigest(),
            **info,
            "rust_paths": sorted({p.decode() for p in paths}),
            "crates": sorted({f"{n.decode()} {v.decode()}" for n, v in crates}),
        })
    if not modules:
        raise SystemExit("no WASM files in site/; run tools/fetch.py")
    with open(os.path.join(DATA, "wasm.json"), "w", encoding="utf-8") as handle:
        json.dump(modules, handle, indent=1)
        handle.write("\n")
    lines = [
        "# WASM modules", "",
        "Read from the module headers and embedded Rust panic paths. See data/functions/ for the per-function table.", "",
        "| File | Bytes | Functions | Imports | Exports | Source paths | Crates |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in modules:
        lines.append(f"| `{m['file']}` | {m['bytes']:,} | {m['functions']:,} | {len(m['imports'])} "
                     f"| {len(m['exports'])} | {len(m['rust_paths'])} | {len(m['crates'])} |")
    for m in modules:
        lines += ["", f"## {m['file']}", "", f"SHA-256 `{m['sha256']}`"]
        if m["crates"]:
            lines += ["", "**Crates:** " + ", ".join(m["crates"])]
        if m["rust_paths"]:
            lines += ["", "```text", *m["rust_paths"], "```"]
    write("wasm.md", lines)
    return len(modules)


def write(name, lines):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def script_tables():
    routes, names = set(), set()
    for path in glob.glob(os.path.join(SITE, "*.js")):
        with open(path, encoding="utf-8", errors="replace") as handle:
            source = handle.read()
        routes.update(re.findall(r"""["'`](/(?:index|social|matchmake)/[A-Za-z0-9_\-/]+)""", source))
        if ".main." in os.path.basename(path):
            names.update(re.findall(r"""["']([a-z][a-z0-9_]*_v\d+)["']""", source))
    write("routes.txt", sorted(routes))
    names = {n for n in names if "thumbnail" not in n}
    write("versioned-names.txt", sorted(names))
    return len(routes), len(names)


def main():
    os.makedirs(DATA, exist_ok=True)
    modules = wasm_tables()
    routes, names = script_tables()
    print(f"wasm modules {modules}, routes {routes}, versioned names {names}")


if __name__ == "__main__":
    main()
