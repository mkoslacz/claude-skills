# Tools — the `.fig` ↔ HTML pipeline

Plain Node (**≥ 22**, for `zlib.zstd*`) plus `npm i kiwi-schema pako puppeteer-core`, and the
system `zip` / `unzip`. Nothing here talks to the Figma API — no account, no plugin, no token.

| Script | Direction | What it does |
|---|---|---|
| `decode.js` | `.fig` → JSON | Decodes `canvas.fig` to `nodes.jsonl` + `tree.txt` (page/frame tree with node ids) |
| `inspect.js` | `.fig` → report | Fonts, colour histogram, design variables/tokens |
| `render.js` | `.fig` → HTML | Renders chosen frames to standalone HTML for reading a design in the browser |
| `dump-dom.js` | HTML → JSON | One page → absolute-positioned visual tree |
| `dump-frames.js` | HTML → JSON | Every frame in the manifest, in parallel, in export mode |
| `generate-fig.js` | JSON → `.fig` | All frames → one importable Figma file |

## Reading a `.fig` (no Figma account needed)

A `.fig` is a ZIP: `canvas.fig` (binary) + `images/` (raster assets, sha1-named) + `meta.json`.

1. `unzip file.fig -d dir/`
2. `node decode.js dir/ [depth]` — format is **fig-kiwi**: 8-byte magic, uint32 version, then
   length-prefixed chunks — chunk 0 is the kiwi schema (**deflate-raw**), chunk 1 is the message
   (**zstd**). Writes `dir/nodes.jsonl` (one node per line; image hashes as hex = filenames under
   `images/`) and `dir/tree.txt`.
3. `node inspect.js dir/` — fonts, colours, tokens. This is how a borrowed design system is read.
4. `node render.js dir/ <frameId>...` — renders frames to standalone HTML in `dir/render/`.
   Component instances are resolved properly: override matching is by **`overrideKey`-based
   guidPath**, walking the chain of instance boundaries (not the raw node tree), outermost
   overrides winning.

**Gotcha:** split `nodes.jsonl` only on raw `\n` bytes. Figma text content contains characters
that make Node's `readline` split lines in the wrong place.

## Writing a `.fig` (HTML → Figma)

```bash
cp tools/prototype.example.json prototype.json      # then edit rows/frames
unzip -o -j any-figma-export.fig canvas.fig -d tools/.schema/   # one-time schema donor
node tools/dump-frames.js prototype.json            # all frames → tools/dumps/
node tools/generate-fig.js prototype.json out.fig   # one importable file
```

- **The schema is copied verbatim** from a real Figma export (`schemaFrom`). Any file you exported
  from Figma works; the compressed bytes are passed through untouched, never re-encoded.
- **Critical:** the data chunk must be **zstd**-compressed. With deflate, Figma's importer accepts
  the file and then hangs forever at "0 of 1 files" with no error message.
- **`?nopanel=1` is appended to every dump** — export mode: the prototype settings panel is not
  built and fixed bars join the normal flow. Without it the bars are captured at the bottom edge of
  the capture window, which lands in the middle of a several-thousand-pixel-tall frame.
- **States are frames.** A frame entry is a page plus the query params that pin its demo state
  (`?auth=in`, `?density=b`, `?inv=few`), so every variant exports without a click.
- Single-line texts are exported with `textAutoResize: WIDTH_AND_HEIGHT` so nothing re-wraps.
- Rows are laid out top to bottom, frames left to right; row height comes from the tallest frame.
- **Importing:** drag the `.fig` onto the Figma home screen. The first open right after an import
  sometimes sticks on the loading bar — one reload fixes it.

## Environment

- `CHROME_PATH` — Chrome/Chromium binary for `dump-dom.js` (defaults to the macOS app path).
- `JOBS` — parallel dumps in `dump-frames.js` (default 3; each one is a headless Chrome).
