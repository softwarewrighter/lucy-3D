"""Reference-led rack candidate. Actual Lucy v1/v2 populations remain unknown."""
import json
import math
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector
config_path, out_path = sys.argv[sys.argv.index('--')+1:]
cfg=json.loads(Path(config_path).read_text())
out=Path(out_path).resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name,color,metal=0,rough=.4):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    return m
steel=material('satin black powder coated steel',(.018,.022,.028),.55,.37)
fastener=material('blackened bolt heads',(.035,.04,.045),.8,.3)
zinc=material('zinc plated caster forks',(.38,.4,.42),.9,.26)
rubber=material('caster rubber',(.012,.014,.016),0,.65)
white=material('white unit legends',(.85,.87,.88),0,.5)

def box(name,loc,size,mat=steel,bevel=.0004):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object
    o.name=name
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new('manufactured edge radius','BEVEL'); b.width=bevel; b.segments=2
        o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o

def cylinder(name,loc,radius,depth,axis=(0,0,1),mat=fastener,vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
    o=bpy.context.object; o.name=name
    o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    o.data.materials.append(mat)
    b=o.modifiers.new('machined edge','BEVEL'); b.width=.00035; b.segments=2
    return o

def bolt(name,loc,axis):
    v=Vector(loc); axis=Vector(axis)
    cylinder(name+' washer',v,.0075,.0015,axis)
    cylinder(name+' hex head',v+axis*.0025,.0065,.004,axis,vertices=6)

def legend(name,text,loc,size=.006):
    data=bpy.data.curves.new(name,'FONT'); data.body=text; data.size=size
    o=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(math.pi/2,0,0); o.data.materials.append(white)
    # Mesh text exports reliably to glTF; retain semantic object names.
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH')
    return o

rack=cfg['rack']
width,height,depth=rack['width_m'],rack['height_m'],rack['mounting_depth_m']
unit=.04445
bottom=.075
for side in (-1,1):
    for end in (-1,1):
        x,y=side*.23255,end*depth/2
        name=f'{"left" if side<0 else "right"} {"front" if end<0 else "rear"}'
        # Broad outside post, folded flange, then the recessed perforated mounting face.
        box(name+' front post face',(side*.274,y,bottom+(height-bottom)/2),(.052,.002,height-bottom))
        box(name+' folded side return',(side*.299,y-end*.021,bottom+(height-bottom)/2),(.002,.044,height-bottom))
        rail_y=y-end*.006
        for edge in (-1,1):
            box(name+f' rail edge {edge}',(x+edge*.0095,rail_y,bottom+25*unit/2),(.0095,.002,25*unit),bevel=0)
        holes=[bottom+u*unit+offset for u in range(25) for offset in (.00635,.022225,.0381)]
        previous=bottom
        for i,hole in enumerate(holes+[bottom+25*unit+.00475]):
            end_z=hole-.00475
            if end_z>previous:
                box(name+f' mounting web {i}',(x,rail_y,(previous+end_z)/2),(.0095,.002,end_z-previous),bevel=0)
            previous=hole+.00475
        if end<0:
            for u in range(25):
                legend(name+f' U{u+1} legend',str(u+1),(x+side*.011,rail_y-.0012,bottom+u*unit+.018),.004)
        for z in (height-.013,height-.050,.105,.075):
            bolt(name+f' post fastener {z}',(side*.276,y+end*.002,z),(0,end,0))
# Separate front/rear top brackets, flush between corner posts, with folded top lips.
for end in (-1,1):
    y=end*depth/2
    box(f'top bracket face {end}',(0,y,height-.014),(.548,.002,.028))
    box(f'top bracket folded lip {end}',(0,y-end*.014,height-.001),(.548,.028,.002))
    box(f'base bracket face {end}',(0,y,.093),(.6,.002,.048))
    box(f'base bracket flange {end}',(0,y-end*.023,.07),(.6,.048,.002))

# Photo-visible telescoping side beams: slotted outer ends around a recessed center.
# One boolean panel mesh is reused for all 8 ends, avoiding repeated CSG work.
panel=box('perforated corner beam prototype',(0,0,0),(.002,.25,.056),bevel=0)
cutters=[]
for i in range(9):
    y=-.109+i*.0254
    for z in (-.018,.018):
        c=cylinder('beam round-hole cutter',(0,y,z),.0032,.012,(1,0,0),vertices=16)
        c.modifiers.clear(); cutters.append(c)
    cutters.append(box('beam slot cutter',(0,y,0),(.012,.0045,.012),bevel=0))
bpy.ops.object.select_all(action='DESELECT')
for c in cutters: c.select_set(True)
bpy.context.view_layer.objects.active=cutters[0]
bpy.ops.object.join()
cutter=bpy.context.object
bpy.context.view_layer.objects.active=panel
mod=panel.modifiers.new('actual through holes','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cutter
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter,do_unlink=True)
for side in (-1,1):
    for z in (.098,height-.028):
        box(f'recessed center beam {side} {z}',(side*.289,0,z),(.002,depth-.40,.047))
        box(f'center beam return {side} {z}',(side*.28,0,z+.023),(.02,depth-.40,.002))
        for end in (-1,1):
            o=bpy.data.objects.new(f'perforated corner beam {side} {end} {z}',panel.data)
            bpy.context.collection.objects.link(o)
            o.location=(side*.293,end*(depth/2-.125),z)
            box(f'corner beam top return {side} {end} {z}',(side*.282,o.location.y,z+.027),(.024,.25,.002))
            for dy in (-.018,.018):
                for dz in (-.018,.018):
                    bolt(f'depth adjustment bolt {side} {end} {z} {dy} {dz}',(side*.296,end*(depth/2-.235)+dy,z+dz),(side,0,0))
bpy.data.objects.remove(panel,do_unlink=True)
for side in (-1,1):
    for end in (-1,1):
        x,y=side*.265,end*(depth/2-.025)
        box(f'caster mounting plate {side} {end}',(x,y,.066),(.052,.06,.004),zinc)
        cylinder(f'caster swivel {side} {end}',(x,y,.057),.017,.012,mat=zinc)
        for dx in (-.012,.012):
            box(f'caster fork {side} {end} {dx}',(x+dx,y,.037),(.003,.025,.033),zinc)
        cylinder(f'caster wheel {side} {end}',(x,y,.026),.025,.021,(1,0,0),rubber)
        cylinder(f'caster axle {side} {end}',(x,y,.026),.005,.031,(1,0,0),zinc)
        cylinder(f'leveler stem {side} {end}',(x-side*.035,y,.042),.004,.05,mat=zinc)
        cylinder(f'leveler pad {side} {end}',(x-side*.035,y,.02),.012,.008,mat=rubber)

# Authentic wordmark sampled from the original manufacturer's rack photograph.
# UV window is a documented material crop, rather than substitute typography.
photo=Path(config_path).resolve().parent.parent/'references/startech-4postrack25u-main.jpg'
source_image=bpy.data.images.load(str(photo))
# Bake a compact RGBA decal so Blender and glTF use the same alpha channel.
# Pixel window is from the unmodified manufacturer photo stored in references/.
source_pixels=list(source_image.pixels)
w,h=source_image.size
x_start,x_end=round(w*898/1600),round(w*1023/1600)
y_start,y_end=h-round(h*94/1600),h-round(h*63/1600)
image=bpy.data.images.new('StarTech white print RGBA',width=x_end-x_start,height=y_end-y_start,alpha=True)
pixels=[]
for yy in range(y_start,y_end):
    for xx in range(x_start,x_end):
        offset=4*(yy*w+xx)
        rgb=source_pixels[offset:offset+3]
        luminance=sum(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in rgb)/3
        alpha=max(0,min(1,(luminance-.32)/.33))
        pixels.extend((.9,.92,.94,alpha))
alphas=pixels[3::4]
assert sum(v<.1 for v in alphas)>len(alphas)*.4, 'Wordmark background failed alpha extraction'
assert sum(v>.8 for v in alphas)>len(alphas)*.02, 'Wordmark text missing'
image.pixels=pixels
image.filepath_raw=str(out/'startech-wordmark.png'); image.file_format='PNG'; image.save(); image.pack()
logo=bpy.data.materials.new('StarTech wordmark from manufacturer photograph'); logo.use_nodes=True
nodes=logo.node_tree.nodes; links=logo.node_tree.links; bs=nodes.get('Principled BSDF')
tex=nodes.new('ShaderNodeTexImage'); tex.image=image
links.new(tex.outputs['Color'],bs.inputs['Base Color']); links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
bs.inputs['Roughness'].default_value=.45
logo.surface_render_method='DITHERED'
x0,x1=.118,.218; z0,z1=height-.024,height-.004; y=-depth/2-.0012
mesh=bpy.data.meshes.new('wordmark decal mesh')
mesh.from_pydata([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[],[(0,1,2,3)])
mesh.uv_layers.new()
for loop,uv in zip(mesh.uv_layers.active.data,[(0,0),(1,0),(1,1),(0,1)]): loop.uv=uv
obj=bpy.data.objects.new('StarTech.com front top bracket wordmark',mesh); bpy.context.collection.objects.link(obj); obj.data.materials.append(logo)
scene=bpy.context.scene; scene.unit_settings.system='METRIC'
scene['reference_status']=cfg['status']
scene['unconfirmed_dimensions']='installed depth, rail/beam section dimensions and exact fastener locations remain inferred'
# Export hardware only, before adding the render stage.
bpy.ops.export_scene.gltf(filepath=str(out/'rack-study.glb'))
scene.render.engine='CYCLES'; scene.cycles.samples=32
device=os.environ.get('BLENDER_DEVICE','CPU')
scene.cycles.device='CPU' if device=='CPU' else 'GPU'
if device!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type=device; prefs.get_devices()
    assert any(d.type==device for d in prefs.devices), f'No {device} device found'
    for d in prefs.devices: d.use=d.type==device
scene.render.resolution_x=1000; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('studio'); scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.6,.6,.6,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
for name,loc,power in [('key',(1,-2,3),700),('fill',(-2,-1,2),500),('rim',(1,2,2),800)]:
    data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.size=2
    o=bpy.data.objects.new(name,data); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,.6))-o.location).to_track_quat('-Z','Y').to_euler()
views=[('front',(0,-2.8,.7),(0,0,.65),1.45),('right',(1.5,-2.3,1.5),(0,0,.65),1.55),('left',(-1.5,-2.3,1.5),(0,0,.65),1.55),('corner',(.9,-1.3,1.55),(.16,-depth/2+.08,height-.06),.44)]
for name,loc,aim,scale in views:
    data=bpy.data.cameras.new(name); data.type='ORTHO'; data.ortho_scale=scale
    cam=bpy.data.objects.new('camera_'+name,data); scene.collection.objects.link(cam); cam.location=loc
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
    scene.render.image_settings.file_format='PNG'; scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'rack-study.blend'))
(out/'reference-status.json').write_text(json.dumps(cfg,indent=2)+'\n')
print('REFERENCE_RACK_CANDIDATE_COMPLETE')
