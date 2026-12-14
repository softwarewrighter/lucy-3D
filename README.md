# Lucy 25U server rack

A 25U open-frame server rack modeled on the StarTech 4POSTRACK25U, together
with the two preserved Lucy layouts. The hardware is generated in Blender from
Python, rendered with Cycles, exported to glTF and OBJ, and can be inspected in
a local browser viewer.

| Variant | Contents |
|---|---|
| Empty detailed rack | Reference-led frame: corner beams and brackets, perforated 19-inch mounting rails with U legends, bolts, casters and levelers, and the StarTech wordmark. |
| `lucy-early` | Three servers: a DL360 Gen9 1U at U25, a DL380 Gen9 2U at U23–U24 and a generic 4U storage server at U1–U4. |
| `lucy-later` | Twelve servers: a DL360 Gen9 1U at U25, ten DL380 Gen9 2U servers at U5–U24 and a generic 4U storage server at U1–U4 carrying `Lucy` and `10%` placards. |

The DL380 front panels use two studied layouts: horizontal 4×3 drive carriers,
and a vertical 8SFF bank with a central grille and media bay. `lucy-early` has
the vertical one; the `lucy-later` servers alternate between them.

## Renders

![Empty StarTech-style 25U rack with detailed frame, mounting holes, bolts, and StarTech wordmark](images/lucy-empty.png)

![Lucy early with a top 1U server, a 2U server below it, and a bottom 4U storage chassis](images/lucy-early.png)

![Lucy later with a top 1U server, ten 2U servers, and a bottom 4U storage chassis](images/lucy-later.png)

## Status

Confirmed so far: a StarTech 25U rack holding mostly HP/HPE ProLiant Gen8, Gen9,
Gen10 and Gen10 Plus servers. Everything else is provisional:

- 4POSTRACK25U is a candidate SKU, not a confirmed match.
- The product listing gives a 25U, 19-inch rack approximately 23.76 inches wide
  with 22–40 inch adjustable mounting depth. The model is 0.6 m wide and 1.215 m
  tall with a fixed 0.98 m mounting depth inferred from the Mac checkpoint, not
  measured.
- Server positions come from the Mac checkpoint (commit `3b775a8`). Which chassis
  generation and drive configuration sits in each position is unverified, and
  the drive layouts are configuration studies rather than Lucy's drives.

The server fronts follow HPE's Gen9 front-view references for the 1U DL360 and
the 2U DL380; internal hardware is not modeled. `references/README.md` records
the source of every saved photo and datasheet, and `models/lucy.json` holds the
layouts and dimensions as data. Refinement follows the workflow in
`skills/less-wrong-3d/SKILL.md`; `docs/survey.md` records the verified runs and
known limitations.

## Coordinates

The rack is modeled in meters using Blender coordinates: Z is up, the server
front faces **−Y**, +X is rack-right, and the origin is at the center of the
rack footprint on the floor. Only the viewer pages convert coordinates:
glTF/model-viewer displays Blender `(x, y, z)` as `(x, z, −y)`. Keeping this
conversion at the viewer boundary (`web/index.html` and the page generator in
`shared/viewer.py`) avoids the camera-target drift that affected the earlier
sibling projects.

## Build

Requirements are `just`, `python3`, Blender and Node (for `just check`). All
recorded builds and test runs used Blender 5.2.2 LTS. Blender is found through
`BLENDER_BIN`, defaulting to `blender` on `PATH`. The render device is
`BLENDER_DEVICE`: `CPU` by default, or `CUDA`, `OPTIX` or `METAL`.

```sh
just render   # builds the empty rack first if needed, then both Lucy layouts
just serve    # then open http://127.0.0.1:5830/
```

| Recipe | Result |
|---|---|
| `just` | List the recipes |
| `just render` | `lucy-early` and `lucy-later` into `work/lucy-server-pass/` |
| `just render-early`, `just render-later` | One layout |
| `just render-gpu` | Both layouts on OptiX |
| `just render-empty` | The empty rack into `work/detailed-rack/` |
| `just viewer` | Refresh the viewer page without rendering |
| `just serve`, `just view-serve` | Serve the viewer on `127.0.0.1:5830`; `view-serve` refreshes the page first |
| `just check` | Test the shared viewer controls and byte-compile the Python |
| `just check-gpu` | Three isolated OptiX Blender runs against `../s5100-3D/references/trellis5100-reference.glb` |

To render one layout on CUDA: `BLENDER_DEVICE=CUDA just render-early`. For an
app-bundled macOS Blender:
`BLENDER_BIN=/Applications/Blender.app/Contents/MacOS/Blender just render`.

Every build starts Blender as a factory-startup background process with a
240-second timeout and logs to `blender.log` in the output directory. The
runner renames an existing output directory to `<name>-before-<timestamp>`
instead of overwriting it, then fails unless every expected file exists and is
non-empty, so the previous candidate stays available for comparison. Blender's
user preferences and cache are kept in `blender-user/` and `cache/` inside each
output directory. Run Blender outside restricted agent sandboxes, where it can
hang during shutdown.

| Output | Contents |
|---|---|
| `work/detailed-rack/` | `rack-study.blend`, `rack-study.glb`, `startech-wordmark.png`, `reference-status.json`, four 1000×1000 orthographic renders (`front`, `right`, `left`, `corner`) and a viewer page |
| `work/lucy-server-pass/lucy-early/` and `lucy-later/` | `server-rack.blend`, `server-rack.glb`, `server-rack.obj` with `.mtl`, five 1280×900 renders (`overview`, `front`, `left`, `top`, `corner`), `report.txt` and `blender.log` |
| `work/lucy-server-pass/` | Viewer root: `index.html`, `viewer-controls.js`, `vendor/` and a `rack-empty` link to the empty rack build |

## Viewer

Open `http://127.0.0.1:5830/` while `just serve` is running. The page must be
served over HTTP; opening `index.html` from the file system will not load the
model. model-viewer 4.0.0 is vendored in `shared/vendor/` with its license and
SHA-256 provenance, so no network access is needed.

The viewer starts on `lucy-later` and switches between the empty rack,
`lucy-early` and `lucy-later`. Overview, Front and Top / depth are preset
camera positions. The Lucy, IBM 1130 and IBM 5100 viewers share one controls
implementation, `shared/viewer-controls.js`:

`W/S` zoom · `A/D` or ←/→ orbit · ↑/↓ elevation · `I/K` pan · `Space` pause or resume rotation · `R` reset

## Repository layout

| Path | Purpose |
|---|---|
| `models/lucy.json` | Confirmed facts, candidate rack dimensions and both server layouts |
| `scripts/build_rack.py` | Blender scene for the empty rack; reads `models/lucy.json` and `references/startech-4postrack25u-main.jpg` |
| `scripts/lucy_scene.py` | Blender scene for the populated layouts; imports the empty rack's GLB |
| `scripts/render_rack.py`, `scripts/render_lucy.py` | Process runners that start Blender, keep logs and check outputs |
| `scripts/prepare_lucy_viewer.py`, `scripts/make_viewer.py` | Write viewer pages from `web/index.html` and `shared/viewer.py` |
| `scripts/check_blender.py`, `scripts/blender_check.py` | Isolated Blender import, render, export and round-trip check |
| `scripts/build_model.py` | X_eTaL generation and checked Blender run for the IBM repositories |
| `scripts/stage_integration.py`, `scripts/apply_integration.py` | Stage proposed changes for the sibling repositories under `work/integration/`, then apply them only if their targets are unchanged |
| `shared/` | `viewer-controls.js`, the `viewer.py` page generator and the vendored model-viewer |
| `web/index.html` | Source of the Lucy viewer page |
| `references/` | Manufacturer photos and QuickSpecs images with provenance |
| `skills/less-wrong-3d/SKILL.md` | Reference-matching and refinement workflow |
| `docs/survey.md` | Three-repository survey, verified runs and known limitations |
| `images/` | The renders above |
| `work/` | Generated output; ignored by git |

## Shared code for the IBM repositories

This repository is the canonical home of the viewer controls, camera conversion
and Blender process runners used by `s1130-3D` and `s5100-3D`. Their justfiles
call it as `../lucy-3D`, so clone the three repositories side by side:

```text
parent/
├── lucy-3D/
├── s1130-3D/
└── s5100-3D/
```

`scripts/build_model.py` generates a scene with X_eTaL and renders it. Full IBM
builds also need the X_eTaL Blender extension libraries, which can be pointed at
with `XETAL_EXTENSIONS_ROOT` and `XETAL_BIN`. `scripts/make_viewer.py` writes an
inspection page for an existing output, and `scripts/check_blender.py` runs
isolated Blender diagnostics into `work/blender-check/<timestamp>/`. Change
shared code here rather than forking it into another repository.

## Generated files and git

`work/` is git-ignored. Renders, `.blend`, `.glb` and `.obj` files, logs,
Blender user directories and the staged sibling-repository changes are all
rebuilt from source, so a fresh clone starts with no output and `just render`
creates it. The renders shown above are kept in `images/` as the reference
copies.

The original Mac checkpoint (commit `3b775a8`) still holds the first
`lucy-early` and `lucy-later` assets. They are no longer tracked, so restore
them into the working tree only, without re-adding them to the index:

```sh
git restore --source=3b775a8 --worktree -- work/server-rack
```
