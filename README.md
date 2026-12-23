

[Full decode](BLOXD-FULL-DECODE.md) · [Block IDs](data/block-ids.tsv) · [Scripting API](data/script-api.md) · [WASM modules](data/wasm.md) · [Routes](data/routes.txt) · [Versioned names](data/versioned-names.txt)

## Regenerating `data/`

Needs Python 3, Node 18 or later and curl.

```bash
python3 tools/fetch.py
(cd tools && npm install && npx playwright install chromium)
node tools/extract.js
python3 tools/extract_static.py
```

`tools/build.json` holds the file names and module numbers for one build. When bloxd ships a new build, `extract.js` stops until you update it.
