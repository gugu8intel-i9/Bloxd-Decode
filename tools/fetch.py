#!/usr/bin/env python3
"""Download the static files listed in bloxd.io's asset manifest into site/."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ORIGIN = "https://bloxd.io"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")


def get(path):
    target = os.path.join(OUT, os.path.basename(path))
    done = subprocess.run(
        ["curl", "-sS", "--compressed", "-f", "--retry", "3", "-o", target, ORIGIN + path],
        capture_output=True,
        text=True,
    )
    return None if done.returncode == 0 else f"{path}: {done.stderr.strip()}"


def main():
    os.makedirs(OUT, exist_ok=True)
    error = get("/asset-manifest.json")
    if error:
        sys.exit(error)
    with open(os.path.join(OUT, "asset-manifest.json"), encoding="utf-8") as handle:
        files = json.load(handle)["files"].values()
    wanted = sorted({p for p in files if p.startswith("/static/") and p.endswith((".js", ".wasm"))})
    with ThreadPoolExecutor(8) as pool:
        failed = [e for e in pool.map(get, wanted) if e]
    print(f"{len(wanted) - len(failed)} of {len(wanted)} files")
    if failed:
        sys.exit("\n".join(failed))


if __name__ == "__main__":
    main()
