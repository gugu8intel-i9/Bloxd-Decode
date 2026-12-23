# Bloxd-Decode
Pls don't ToS me.

What can be worked out about bloxd.io from the files its site sends to the browser. The tables were generated from the build live on 23 December 2026 (main file `6adffc56`).

Start with the [full decode](BLOXD-FULL-DECODE.md). Its labels say how sure each claim is.

| File | What's in it |
|---|---|
| [block-ids.tsv](data/block-ids.tsv) | 11,223 block IDs and names |
| [block-properties.tsv](data/block-properties.tsv) | Break time, tool, drops, sounds and more for each block |
| [items.tsv](data/items.tsv) | 1,572 items: tools, armour, food, guns |
| [guns.tsv](data/guns.tsv) | Fire rate, damage, recoil and accuracy for 18 guns |
| [factory-machines.tsv](data/factory-machines.tsv), [factory-recipes.tsv](data/factory-recipes.tsv) | Factory machines and their recipes (18 of 22 machines) |
| [script-api.md](data/script-api.md) | World Code scripting signatures |
| [functions/](data/functions) | One row for every WASM function |
| [imports.tsv](data/imports.tsv), [exports.tsv](data/exports.tsv) | What the scrambled WASM names are used for |
| [vtables.tsv](data/vtables.tsv) | Likely Rust trait tables |
| [shaders.tsv](data/shaders.tsv) | What the shaders declare |
| [wasm.md](data/wasm.md) | Size, hash, crates and source paths of each module |
| [routes.txt](data/routes.txt), [versioned-names.txt](data/versioned-names.txt) | Server paths and feature names |

## Regenerating `data/`

Needs Python 3, Node 18 or later, curl and [wabt](https://github.com/WebAssembly/wabt).

```bash
python3 tools/fetch.py
(cd tools && npm install && npx playwright install chromium)
node tools/extract.js
python3 tools/extract_static.py
node tools/glue.js
node tools/factory.js
python3 tools/funcmap.py
python3 tools/shaders.py
python3 tools/vtables.py
```

`tools/build.json` holds the file names and module numbers for one build. When bloxd ships a new build, `extract.js` stops until you update it.
