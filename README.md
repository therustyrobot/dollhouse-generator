# Dollhouse Generator

A single-page tool that generates laser-cut dollhouse plans. Open `index.html` in a browser; nothing to build or install.

**Features**
- Closed or diorama-style houses, with any of the front, back, left or right walls open
- Finger joints and tab/slot joints with kerf compensation
- Multiple stories, rooms, gable or eave front, door (optionally arched), round window
- Window count per side with even spacing
- Porch with railing and posts, balcony deck over the porch, dormer, chimney
- Glue-on window and door frames, sill ledges and shutters
- Siding and roof-shingle engraving on its own layer
- 3D preview, cut-sheet layout, SVG and DXF export (cut = red, labels = blue, engraving = orange)

All design options are in the left-hand panel; settings are saved in the browser.

## Screenshots

![All options on](docs/preview-all-options.png)
![Frames, shutters and lap siding](docs/closeup-frames-shutters-siding.png)
![Scalloped shingles, vertical siding, plank shutters](docs/scallop-vertical-siding.png)
![Cut sheets with the engraving layer](docs/cut-sheets-engraving.png)

## Repo layout

- `index.html` — the whole app (geometry/export in `<script id="core">`, UI and 3D preview in the second script)
- `tests/` — Node checks that load `index.html` directly, no install needed (`node tests/test.js`)
  - `test.js` joint coverage and sheet packing across thousands of option combinations
  - `geo.js` valid outlines/holes and the clean preview model
  - `fit.js`, `fit2.js` tabs and slots line up through tilted roof panels, dormer and chimney
  - `details.js` frames, shutters and engraving: nothing overlaps, hangs off a wall, covers an opening, or leaves its part; export layers present
  - `regress.js`, `regress2.js` compare current output with `history/index.before-wincount.html`
  - `perf.js`, `perf2.js` timing on large houses
  - Set `X='{"trim":true,"shutters":true,...}'` to force options on in `test.js` and `geo.js`
- `history/` — snapshots of `index.html` taken before each larger change
- `tools/` — one-off scripts from development (patch scripts, Playwright screenshot/debug scripts). Historical: they still point at the original working paths and are kept as a record, not meant to be run as-is.
