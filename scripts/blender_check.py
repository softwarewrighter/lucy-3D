"""Blender-side import, render, export and round-trip check. CPU baseline."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--source', type=Path)
p.add_argument('--out', required=True, type=Path)
p.add_argument('--device', choices=['CPU','CUDA','OPTIX'], default='CPU')
p.add_argument('--samples', type=int, default=16)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
a.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if a.source:
    bpy.ops.import_scene.gltf(filepath=str(a.source.resolve()))
else:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .5))
    bpy.context.object.name = 'diagnostic cube'
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
assert meshes, 'source contains no meshes'
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
hi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
assert all(math.isfinite(v) for v in (*lo, *hi)), 'nonfinite bounds'
span = max(hi - lo)
assert span > 0, 'empty bounds'
# Normalize only the diagnostic copy, preserving imported hierarchy and proportions.
root = bpy.data.objects.new('diagnostic normalization', None)
bpy.context.scene.collection.objects.link(root)
for o in list(bpy.context.scene.objects):
    if o is not root and o.parent is None:
        o.parent = root
root.scale = (1 / span,) * 3
root.location = (-(lo.x + hi.x) / (2 * span), -(lo.y + hi.y) / (2 * span), -lo.z / span)
bpy.context.view_layer.update()
source_names = sorted(o.name for o in meshes)
report = {'blender': bpy.app.version_string, 'source': str(a.source),
          'source_bounds': [list(lo), list(hi)], 'normalization_scale': 1 / span,
          'mesh_count': len(meshes), 'vertices': sum(len(o.data.vertices) for o in meshes),
          'triangles': sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in meshes),
          'objects': source_names, 'engine': 'CYCLES', 'device': a.device,
          'purpose': 'pipeline diagnostic; not a fidelity approval'}
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
if a.device != 'CPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = a.device
    prefs.get_devices()
    gpu = [d for d in prefs.devices if d.type == a.device]
    assert gpu, f'No {a.device} GPU found'
    for d in prefs.devices:
        d.use = d in gpu
    report['devices'] = [d.name for d in gpu]
scene.cycles.device = 'CPU' if a.device == 'CPU' else 'GPU'
scene.cycles.samples = a.samples
scene.cycles.use_denoising = True
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.world = bpy.data.worlds.new('neutral world')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .3
for name, loc, power, size in [('key', (2,-3,4), 350, 3), ('fill', (-3,-1,2), 200, 3), ('rim', (1,3,3), 300, 2)]:
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.shape, data.size = power, 'DISK', size
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0,0,.5)) - o.location).to_track_quat('-Z','Y').to_euler()
views = {'front': (0,-2.8,.6), 'left': (-1.9,-2.3,1.4), 'right': (1.9,-2.3,1.4), 'top': (0,0,3)}
for name, loc in views.items():
    data = bpy.data.cameras.new(name)
    data.type, data.ortho_scale = 'ORTHO', 1.5
    cam = bpy.data.objects.new('camera_' + name, data)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector((0,0,.5)) - cam.location).to_track_quat('-Z','Y').to_euler()
    scene.camera = cam
    scene.render.filepath = str((a.out / (name + '.png')).resolve())
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str((a.out / 'diagnostic.blend').resolve()))
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
root.select_set(True)
bpy.ops.export_scene.gltf(filepath=str((a.out / 'diagnostic.glb').resolve()), use_selection=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str((a.out / 'diagnostic.glb').resolve()))
roundtrip = sorted(o.name for o in bpy.context.scene.objects if o.type == 'MESH')
assert roundtrip == source_names, 'round-trip mesh names changed'
report['roundtrip_mesh_names_match'] = True
(a.out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('PIPELINE_CHECK_PASSED')
