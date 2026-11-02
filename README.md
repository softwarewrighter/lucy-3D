# Lucy 25U server rack

This project builds a 25U open-frame server rack inspired by the linked
StarTech 4POSTRACK25U. Three views show the rack by itself and the two preserved Lucy layouts:

- Empty rack with reference-led corner, logo, bolt, and mounting-hole details.
- `lucy-early`: three servers in the initial sparse arrangement.
- `lucy-later`: twelve servers in the larger installation.

The later arrangement uses U25 for an HPE ProLiant DL360 Gen9 1U, U5–U24
for ten HPE ProLiant DL380 Gen9 2U servers, and U1–U4 for a generic 4U
storage server. Drive bays alternate between horizontal and vertical layouts.

## Empty rack

![Empty StarTech-style 25U rack with detailed frame, mounting holes, bolts, and StarTech wordmark](images/lucy-empty.png)

## Lucy early — three servers

![Lucy early with a top 1U server, a 2U server below it, and a bottom 4U storage chassis](images/lucy-early.png)

## Lucy later — more servers

![Lucy later with a top 1U server, ten 2U servers, and a bottom 4U storage chassis](images/lucy-later.png)

These are Blender renders. The populated layouts retain the Mac checkpoint's
rack positions; exact chassis generations and drive configurations still need
checking against Lucy's installation photos.

The rack is modeled in meters using Blender coordinates: Z is up, the server
front faces **−Y**, +X is rack-right, and the origin is at the center of the
rack footprint on the floor. The web viewer is the only place that converts
coordinates: glTF/model-viewer displays Blender `(x, y, z)` as `(x, z, −y)`.
Keeping this conversion at the viewer boundary avoids the camera-target drift
that affected the earlier sibling projects.

## Build

```sh
just render-early
just render-later
just view-serve
```

The recipes use `blender` from `PATH`, which is the usual Arch install. For a
macOS app-bundled Blender, override it with `BLENDER=/path/to/Blender just
render-later`.

Open `http://127.0.0.1:5800/` while `just view-serve` is running. The viewer
starts on `lucy-later` and can toggle to `lucy-early`; each variant contains
its own `server-rack.blend`, `server-rack.glb`, `server-rack.obj`, three PNG
renders, and `report.txt`.

The rack dimensions are based on the product listing’s 25U, 19-inch rack
format, approximately 23.76-inch overall width and 22–40-inch adjustable
mounting depth. HPE’s Gen9 references use the 1U DL360 and 2U DL380 physical
envelopes; this pass models their recognizable front geometry while leaving
internal hardware for later work.
