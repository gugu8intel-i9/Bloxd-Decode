#!/usr/bin/env python3
"""List what the shader text inside the WASM modules declares.

Writes data/shaders.tsv (entry points, bindings, uniforms, inputs, structs).
The shader text itself goes to site/shaders/ and is not committed.
"""
import glob
import os
import re

from funcmap import ROOT, SITE, data_segments

# Runs of text at least this long that look like shader code.
TEXT = re.compile(rb"[\t\n\r\x20-\x7e]{80,}")
LOOKS_LIKE_SHADER = re.compile(r"void main|@vertex|@fragment|@compute|@binding|gl_Position|\buniform\s+\w+\s+\w+|\bstruct\s+\w+\s*\{")

PATTERNS = [
    ("vertex_entry", re.compile(r"@vertex\s+fn\s+(\w+)()")),
    ("fragment_entry", re.compile(r"@fragment\s+fn\s+(\w+)()")),
    ("compute_entry", re.compile(r"@compute[^{]*?fn\s+(\w+)()")),
    ("binding", re.compile(r"@group\((\d+)\)\s*@binding\((\d+)\)\s*var(?:<[^>]*>)?\s+(\w+)\s*:\s*([^;]+);")),
    ("uniform", re.compile(r"^[ \t]*uniform\s+(?:(?:lowp|mediump|highp)\s+)?(\w+)\s+(\w+(?:\[\w+\])?)\s*;", re.M)),
    ("attribute", re.compile(r"^[ \t]*attribute\s+(?:(?:lowp|mediump|highp)\s+)?(\w+)\s+(\w+)\s*;", re.M)),
    ("varying", re.compile(r"^[ \t]*varying\s+(?:(?:lowp|mediump|highp)\s+)?(\w+)\s+(\w+(?:\[\w+\])?)\s*;", re.M)),
    ("struct", re.compile(r"\bstruct\s+(\w+)\s*\{([^{}]*)\}")),
]


def declarations(text):
    """(kind, name, detail) for everything PATTERNS finds, comments removed."""
    text = re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)
    for kind, pattern in PATTERNS:
        for match in pattern.finditer(text):
            if kind == "binding":
                group, slot, name, type_ = match.groups()
                yield kind, name, f"group {group} binding {slot}: {' '.join(type_.split())}"
            elif kind in ("uniform", "attribute", "varying"):
                yield kind, match[2], match[1]
            elif kind == "struct":
                fields = re.findall(r"(\w+)\s*:\s*[\w<>]+|\b\w+\s+(\w+)(?:\[\w+\])?\s*;", match[2])
                yield kind, match[1], ", ".join(a or b for a, b in fields)
            else:
                yield kind, match[1], ""


def main():
    out = os.path.join(SITE, "shaders")
    os.makedirs(out, exist_ok=True)
    rows = set()
    for path in sorted(glob.glob(os.path.join(SITE, "*.wasm"))):
        module = os.path.basename(path).split("_bg.")[0]
        with open(path, "rb") as handle:
            buf = handle.read()
        texts = []
        for _, blob in data_segments(buf):
            for run in TEXT.findall(blob):
                text = run.decode("ascii")
                if LOOKS_LIKE_SHADER.search(text):
                    texts.append(text)
        if not texts:
            continue
        with open(os.path.join(out, module + ".txt"), "w", encoding="utf-8") as handle:
            handle.write("\n\n//// ---- next run ----\n\n".join(texts))
        found = {(module,) + row for text in texts for row in declarations(text)}
        rows |= found
        counts = {}
        for row in found:
            counts[row[1]] = counts.get(row[1], 0) + 1
        print(f"{module}: {len(texts)} text runs, {counts}")
    with open(os.path.join(ROOT, "data", "shaders.tsv"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("module\tkind\tname\tdetail\n")
        handle.writelines("\t".join(row) + "\n" for row in sorted(rows))
    print(f"total: {len(rows)} declarations")


if __name__ == "__main__":
    main()
