# Use Blender from PATH on Linux/Arch; override with BLENDER=/path/to/blender
# when using an app-bundled install on macOS.
blender := env_var_or_default("BLENDER", "blender")

render: render-later

render-early:
    {{blender}} --factory-startup --gpu-backend metal -b --python work/server-rack/scene.py -- --variant lucy-early --out work/server-rack/lucy-early

render-later:
    {{blender}} --factory-startup --gpu-backend metal -b --python work/server-rack/scene.py -- --variant lucy-later --out work/server-rack/lucy-later
    cp web/index.html work/server-rack/index.html

serve:
    python3 -m http.server 5800 --bind 127.0.0.1 -d work/server-rack

view-serve: render
    python3 -m http.server 5800 --bind 127.0.0.1 -d work/server-rack
