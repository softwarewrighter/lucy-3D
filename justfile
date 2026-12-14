# Blender executable and device can be set with BLENDER_BIN and BLENDER_DEVICE.
set positional-arguments
device := env_var_or_default("BLENDER_DEVICE", "CPU")

default:
    @just --list

render:
    python3 scripts/render_lucy.py --device {{device}}

render-gpu:
    python3 scripts/render_lucy.py --device OPTIX

render-early:
    python3 scripts/render_lucy.py --device {{device}} --variant lucy-early

render-later:
    python3 scripts/render_lucy.py --device {{device}} --variant lucy-later

render-empty:
    python3 scripts/render_rack.py --device {{device}} --out work/detailed-rack

viewer:
    python3 scripts/prepare_lucy_viewer.py --out work/lucy-server-pass

serve:
    python3 -m http.server 5830 --bind 127.0.0.1 --directory work/lucy-server-pass

view-serve: viewer serve

check:
    node tests/viewer-controls.cjs
    python3 -m compileall -q scripts shared

check-gpu:
    python3 scripts/check_blender.py --source ../s5100-3D/references/trellis5100-reference.glb --device OPTIX
