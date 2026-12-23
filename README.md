

[Full decode](BLOXD-FULL-DECODE.md) · [Block IDs](data/block-ids.tsv) · [Block properties](data/block-properties.tsv) · [Scripting API](data/script-api.md) · [WASM functions](data/functions) · [Imports](data/imports.tsv) · [Exports](data/exports.tsv) · [Shaders](data/shaders.tsv) · [Trait tables](data/vtables.tsv) · [WASM modules](data/wasm.md) · [Routes](data/routes.txt) · [Versioned names](data/versioned-names.txt)

## Regenerating `data/`

Needs Python 3, Node 18 or later, curl and [wabt](https://github.com/WebAssembly/wabt).

```bash
python3 tools/fetch.py
(cd tools && npm install && npx playwright install chromium)
node tools/extract.js
python3 tools/extract_static.py
node tools/glue.js
python3 tools/funcmap.py
python3 tools/shaders.py
python3 tools/vtables.py
```

`tools/build.json` holds the file names and module numbers for one build. When bloxd ships a new build, `extract.js` stops until you update it.
