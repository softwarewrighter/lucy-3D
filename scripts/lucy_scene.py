"""Refine both preserved Mac layouts with the shared reference-led rack.

Coordinate contract (keep this in one place): Blender is Z-up, the rack front
faces -Y, +X is rack-right, and the origin is the centre of the rack footprint
at floor level. model-viewer/glTF will display this as X-right, Y-up, Z-back.
All authored dimensions and camera targets below stay in Blender coordinates.
"""

import math
import os
import sys

import bpy
from mathutils import Vector


BLENDER_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VARIANT = "lucy-later"
OUT = "work/server-rack/out"
for i, arg in enumerate(BLENDER_ARGS):
    if arg == "--variant" and i + 1 < len(BLENDER_ARGS):
        VARIANT = BLENDER_ARGS[i + 1]
    if arg == "--out" and i + 1 < len(BLENDER_ARGS):
        OUT = BLENDER_ARGS[i + 1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
device=os.environ.get('BLENDER_DEVICE','CPU')
scene.cycles.device='CPU' if device=='CPU' else 'GPU'
if device!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=device
    prefs.get_devices()
    assert any(d.type==device for d in prefs.devices), f'No {device} render device'
    for d in prefs.devices: d.use=d.type==device
scene.render.resolution_x = 1280
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.fps = 30
scene.world = bpy.data.worlds.new("rack world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.018, 0.022, 0.030, 1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32


def mat(name, color, metallic=0.0, roughness=0.45, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1.0)
        p.inputs["Emission Strength"].default_value = 5.0
    return m


BLACK = mat("rack black powder coat", (0.025, 0.031, 0.040), 0.65, 0.30)
RAIL = mat("rack rail steel", (0.12, 0.14, 0.16), 0.82, 0.23)
EDGE = mat("brushed rail edge", (0.30, 0.33, 0.36), 0.88, 0.20)
SERVER = mat("server graphite", (0.065, 0.078, 0.095), 0.55, 0.30)
SERVER_TOP = mat("server top", (0.11, 0.125, 0.145), 0.35, 0.34)
HP_FASCIA = mat("HPE Gen9 fascia", (0.025, 0.037, 0.060), 0.42, 0.28)
HP_BADGE = mat("HPE badge", (0.11, 0.20, 0.34), 0.55, 0.22)
DRIVE = mat("drive bay", (0.008, 0.011, 0.016), 0.25, 0.22)
HANDLE = mat("server handles", (0.23, 0.25, 0.28), 0.9, 0.18)
WHITE = mat("label white", (0.82, 0.86, 0.91), 0.05, 0.32)
LED_GREEN = mat("status green", (0.02, 0.45, 0.12), 0.05, 0.20, (0.02, 0.8, 0.10))
LED_AMBER = mat("status amber", (0.75, 0.30, 0.02), 0.05, 0.20, (1.0, 0.18, 0.01))
FAN = mat("fan black", (0.006, 0.008, 0.011), 0.25, 0.30)
FLOOR = mat("floor", (0.055, 0.065, 0.080), 0.05, 0.52)
BLUE = mat("generic server blue", (0.045, 0.16, 0.30), 0.45, 0.31)
HPE_GREEN = mat('HPE green outline',(.0,.42,.30),.1,.4)
RELEASE = mat('SmartCarrier magenta release',(.44,.025,.12),.05,.5)
RED = mat("Lucy placard red", (0.72, 0.025, 0.018), 0.05, 0.28)


def cube(name, loc, scale, material, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("soft molded edges", "BEVEL")
        b.width = bevel
        b.segments = 2
    if parent:
        o.parent = parent
    return o


def cyl(name, loc, radius, depth, material, rotation=(math.pi / 2, 0, 0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rotation)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o


def text(name, body, loc, size, material, extrude=0.0003, align="CENTER", parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = extrude
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, 0)  # text face points toward -Y
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o



def grille(name, center, width, height, parent, cols=20, rows=7):
    # A single mesh of thin ribs leaves real apertures in the bezel surface.
    verts, faces = [], []
    def rib(cx, cz, w, h):
        x,y,z=center; n=len(verts)
        verts.extend([(x+cx+dx*w/2,y+dy*.0015,z+cz+dz*h/2) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
        faces.extend([tuple(n+i for i in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
    for i in range(cols+1):rib(-width/2+i*width/cols,0,.0009,height)
    for j in range(rows+1):rib(0,-height/2+j*height/rows,width,.0009)
    data=bpy.data.meshes.new(name); data.from_pydata(verts,[],faces)
    o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.data.materials.append(HP_FASCIA);o.parent=parent
    return o


def smart_carrier(name,x,y,z,w,h,parent):
    cube(name+' carrier frame',(x,y,z),(w,.008,h),DRIVE,.0008,parent)
    vertical=h>w
    cube(name+' latch lever',(x,y-.005,z+.002 if vertical else z),(w*.35 if vertical else w*.67,.003,h*.66 if vertical else h*.27),SERVER,.0006,parent)
    rx=x if vertical else x+w*.31
    rz=z-h*.23 if vertical else z
    bpy.ops.mesh.primitive_torus_add(major_segments=16,minor_segments=6,location=(rx,y-.008,rz),rotation=(math.pi/2,0,0),major_radius=.0022,minor_radius=.00055)
    o=bpy.context.object;o.name=name+' activity ring';o.data.materials.append(LED_GREEN);o.parent=parent
    cube(name+' magenta release',(x if vertical else x+w*.43,y-.008,z-h*.39 if vertical else z),(w*.64 if vertical else .006,.002,.007 if vertical else h*.65),RELEASE,.0005,parent)


def proliant_front(name,z,h,u_height,y,parent,style):
    # Gen9 anatomy from HPE c04375627 / c04375623 front-view images.
    # Drive configuration is a modeled variant; exact Lucy generation mapping awaits photos.
    if u_height==1:
        for row in range(2):
            for col in range(4):
                x=-.154+col*.089
                zz=z+(row-.5)*.019
                smart_carrier(name+f' SFF {row*4+col+1}',x,y-.019,zz,.084,.016,parent)
    elif style=='horizontal':
        # LFF configuration: 4 columns x 3 rows, rather than the old 6x2 blocks.
        for row in range(3):
            for col in range(4):
                smart_carrier(name+f' LFF {row*4+col+1}',-.153+col*.093,y-.019,z+(row-1)*.025,.087,.022,parent)
    else:
        # 8SFF bank at rack-right; ventilated blank center; media bay at left.
        for col in range(8):smart_carrier(name+f' SFF {col+1}',.065+col*.017,y-.019,z,.0145,.065,parent)
        for cx in (-.002,-.141):
            cube(name+' recessed ventilation well',(cx,y+.001,z),(.132,.006,.069),DRIVE,.001,parent)
            grille(name+' perforated grille '+str(cx),(cx,y-.006,z if cx>-.1 else z-.014),.131,.067 if cx>-.1 else .039,parent,cols=18,rows=9 if cx>-.1 else 5)
        cube(name+' optical media bay',(-.141,y-.01,z+.026),(.126,.007,.012),DRIVE,.0008,parent)
        cube(name+' optical eject',(-.094,y-.015,z+.026),(.008,.002,.003),SERVER,.0004,parent)
        for xx in (-.17,-.137):cube(name+' media USB port',(xx,y-.014,z+.009),(.010,.004,.004),DRIVE,.0003,parent)
        cube(name+' media VGA shell',(-.106,y-.015,z+.009),(.016,.004,.006),HANDLE,.0004,parent)
        cube(name+' media VGA insert',(-.106,y-.018,z+.009),(.012,.002,.004),HP_BADGE,.0003,parent)
    # Right-side status/UID/service strip, with small recessed USB connector.
    cube(name+' control strip',(.208,y-.013,z),(.020,.006,h*.87),DRIVE,.001,parent)
    for i,material in enumerate([LED_GREEN,LED_GREEN,LED_GREEN]):
        cyl(name+f' control indicator {i}',(.208,y-.019,z+h*.29-i*.007),.0014,.002,material,vertices=12).parent=parent
    cube(name+' USB service recess',(.208,y-.018,z-h*.26),(.010,.003,.005),HANDLE,.0003,parent)
    cube(name+' USB blue insert',(.208,y-.020,z-h*.26),(.007,.001,.002),HP_BADGE,.0002,parent)
    # Small label and green outline mark stay on the right rack ear.
    for zz in (-.002,.002):cube(name+' HPE badge horizontal',(.23255,y-.031,z+zz),(.014,.001,.0006),HPE_GREEN,0,parent)
    for xx in (-.0067,.0067):cube(name+' HPE badge vertical',(.23255+xx,y-.031,z),(.0006,.001,.004),HPE_GREEN,0,parent)
    text(name+' model label','DL360' if u_height==1 else 'DL380',(.23255,y-.032,z-.008),.0035,WHITE,parent=parent)
    text(name+' generation label','Gen9',(.23255,y-.032,z-.012),.0032,WHITE,parent=parent)

def server_shell(name, u_start, u_height, depth, fascia, accent, label, drive_style="vertical"):
    U = 0.04445
    rack_floor = 0.075
    h = u_height * U - 0.003
    z = rack_floor + (u_start - 1) * U + h / 2
    y_front = -0.5075
    y_body = y_front + depth / 2 + 0.013
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    cube(name + " chassis", (0, y_body, z), (0.445, depth, h), SERVER, 0.006, root)
    cube(name + " front bezel", (0, y_front, z), (0.482, 0.026, h), fascia, 0.004, root)
    # Rack ears and pull handles are intentionally at the front plane.
    for x in (-0.23255, 0.23255):
        cube(name + " rack ear", (x, y_front - 0.006, z), (0.026, 0.045, h * 0.92), HANDLE, 0.002, root)
        cube(name + " pull handle", (x * 0.84, y_front - 0.031, z), (0.026, 0.032, h * 0.72), HANDLE, 0.003, root)
    # Rear PSU blocks make the adjustable-depth rack read as equipment, not boxes.
    for x in (-0.13, 0.13):
        cube(name + " rear PSU", (x, y_front + depth - 0.06, z), (0.105, 0.10, h * 0.72), DRIVE, 0.004, root)
    if u_height in (1,2):
        proliant_front(name,z,h,u_height,y_front-.014,root,drive_style)
        root['reference']='HPE c04375623 (DL360 Gen9) / c04375627 (DL380 Gen9)'
        return root
    # Front drive bays alternate between the photo's horizontal and vertical
    # carrier presentations. Horizontal bays are wide/short; vertical bays
    # are narrow/tall. Keep them as separate named parts for later interaction.
    if drive_style == "horizontal":
        cols = 4 if u_height == 1 else 6 if u_height == 2 else 5
        rows = 1 if u_height == 1 else 2
        bay_w, bay_h = (0.052, min(0.026, h * 0.48)) if u_height == 1 else (0.052, min(0.032, h * 0.34))
    else:
        cols = 8 if u_height == 1 else 12 if u_height == 2 else 10
        rows = 1
        bay_w, bay_h = (0.027, min(0.036, h * 0.56)) if u_height == 1 else (0.023, min(0.050, h * 0.64))
    gap = 0.004
    total_w = cols * bay_w + (cols - 1) * gap
    total_h = rows * bay_h + (rows - 1) * gap
    drive_index = 0
    for row in range(rows):
        for col in range(cols):
            x = -total_w / 2 + bay_w / 2 + col * (bay_w + gap)
            zz = z - total_h / 2 + bay_h / 2 + row * (bay_h + gap)
            drive_index += 1
            cube(name + " drive bay %02d" % drive_index, (x, y_front - 0.040, zz), (bay_w, 0.008, bay_h), DRIVE, 0.002, root)
            cyl(name + " drive status %02d" % drive_index, (x + bay_w * 0.30, y_front - 0.046, zz - bay_h * 0.28), 0.0024, 0.003, LED_GREEN if drive_index % 3 else LED_AMBER, rotation=(math.pi / 2, 0, 0), vertices=12).parent = root
    # I/O/status strip and a restrained HPE-style badge.
    cube(name + " status strip", (0.18, y_front - 0.046, z + h * 0.31), (0.075, 0.006, 0.010), DRIVE, 0.001, root)
    for i in range(3):
        cyl(name + " status LED %d" % i, (0.19 + i * 0.014, y_front - 0.051, z + h * 0.31), 0.0025, 0.003, LED_GREEN if i != 1 else LED_AMBER, rotation=(math.pi / 2, 0, 0), vertices=12).parent = root
    cube(name + " badge", (-0.18, y_front - 0.048, z + h * 0.30), (0.075, 0.004, 0.018), accent, 0.001, root)
    text(name + " label", label, (0, y_front - 0.052, z - h * 0.33), 0.011 if u_height < 4 else 0.014, WHITE, parent=root)
    return root


def fan_grille(name, x, y, z, w, h, parent):
    for i in range(5):
        xx = x - w / 2 + (i + 0.5) * w / 5
        cyl(name + " fan", (xx, y, z), min(w, h) * 0.18, 0.006, FAN, rotation=(math.pi / 2, 0, 0), vertices=16).parent = parent
        for j in range(3):
            cube(name + " grille", (xx - w * 0.12 + j * w * 0.12, y - 0.005, z), (0.003, 0.004, h * 0.76), EDGE, 0.001, parent)


def placard(name, body, z, width, height):
    y = -0.548
    cube(name + " white card", (0, y, z), (width, 0.006, height), WHITE, 0.001)
    text(name + " red text", body, (0, y - 0.005, z), height * 0.52, RED, extrude=0.0005)


# Rack constants: 25U and 19-inch EIA mounting width.
U = 0.04445
RACK_U_FLOOR = 0.075
RACK_U_TOP = RACK_U_FLOOR + 25 * U

# Floor and a subtle back shadow card.
cube("presentation floor", (0, 0, -0.018), (1.8, 1.55, 0.036), FLOOR, 0.01)
cube("presentation back", (0, 0.56, 0.76), (1.65, 0.035, 1.65), FLOOR, 0.01)

# Import the reference-refined rack at native meter scale. This preserves real
# through holes, folded corners, fasteners and logo through the same GLB path
# used in the browser. Original Mac rack remains preserved in work/server-rack/.
front_y, rear_y = -.49, .49
rack_asset=os.environ['LUCY_RACK_ASSET']
bpy.ops.import_scene.gltf(filepath=rack_asset)

# Equipment layout. The early build is preserved under lucy-early. The later
# build follows the supplied installation photo: a top 1U, ten 2U servers in
# the middle, and the original 4U chassis at the bottom, with alternating
# horizontal and vertical drive-bank treatments.
if VARIANT == "lucy-early":
    dl360 = server_shell("HPE ProLiant DL360 Gen9 1U", 25, 1, 0.70, HP_FASCIA, HP_BADGE, "DL360 G9")
    dl380 = server_shell("HPE ProLiant DL380 Gen9 2U", 23, 2, 0.72, HP_FASCIA, HP_BADGE, "DL380 G9")
    generic = server_shell("Generic storage server 4U", 1, 4, 0.76, BLUE, BLUE, "GENERIC 4U")
    fan_grille("generic rear cooling", 0, front_y + 0.04 + 0.76, RACK_U_FLOOR + 2 * U, 0.28, 0.10, generic)
else:
    later_servers = []
    later_servers.append(server_shell("HPE ProLiant DL360 Gen9 1U", 25, 1, 0.70, HP_FASCIA, HP_BADGE, "DL360 G9", "horizontal"))
    for index, u in enumerate(range(5, 25, 2), start=1):
        style = "horizontal" if index % 2 else "vertical"
        later_servers.append(server_shell("HPE ProLiant DL380 Gen9 2U %02d" % index, u, 2, 0.72, HP_FASCIA, HP_BADGE, "DL380 G9", style))
    generic = server_shell("Generic storage server 4U", 1, 4, 0.76, BLUE, BLUE, "GENERIC 4U", "horizontal")
    fan_grille("generic rear cooling", 0, front_y + 0.04 + 0.76, RACK_U_FLOOR + 2 * U, 0.28, 0.10, generic)
    placard("Lucy placard", "Lucy", RACK_U_FLOOR + 3.0 * U, 0.17, 0.095)
    placard("ten percent placard", "10%", RACK_U_FLOOR + 1.0 * U, 0.17, 0.095)

# Lighting and cameras. These are Blender-space coordinates; viewer targets are
# converted only in web/index.html using blenderToViewer().
def area(name, loc, energy, size):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.shape = "DISK"
    d.size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler=(Vector((0,0,.65))-o.location).to_track_quat('-Z','Y').to_euler()
    return o


area("key light", (1.3, -1.5, 2.0), 120, 1.1)
area("fill light", (-1.1, -0.8, 1.3), 80, 1.5)
area("rim light", (0.8, 0.8, 1.9), 100, 0.9)


def camera(name, loc, target, lens):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.clip_end = 20
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    t = bpy.data.objects.new(name + " target", None)
    scene.collection.objects.link(t)
    t.location = target
    c = o.constraints.new("TRACK_TO")
    c.target = t
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return o


cams = {
    "overview": camera("camera overview", (1.85, -2.50, 1.45), (0, 0, 0.61), 48),
    "front": camera("camera front", (0.0, -2.05, 0.72), (0, -0.16, 0.66), 65),
    "left": camera("camera left", (-1.65,-2.10,1.35),(0,0,.66),52),
    "corner": camera("camera corner", (.9,-1.5,1.6),(.14,-.4,1.16),75),
    "top": camera("camera top", (1.45, -1.65, 2.15), (0, 0, 0.82), 58),
}

scene.camera = cams["overview"]
for view, cam in cams.items():
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, view + ".png")
    bpy.ops.render.render(write_still=True)

scene.camera = cams["overview"]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "server-rack.blend"))
# Keep presentation surfaces out of the interactive hardware asset.
bpy.ops.object.select_all(action='DESELECT')
for o in list(scene.objects):
    if o.type=='FONT':
        o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.object.convert(target='MESH');o.select_set(False)
for o in scene.objects:
    if o.type in ('MESH','EMPTY') and not o.name.startswith('presentation '): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "server-rack.glb"), export_format="GLB", use_selection=True)
bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "server-rack.obj"))

with open(os.path.join(OUT, "report.txt"), "w") as f:
    f.write("Server rack 25U %s build\n" % VARIANT)
    f.write("Coordinate contract: Blender Z-up, front -Y, origin at rack footprint centre\n")
    f.write("Viewer mapping: (x, y, z)_blender -> (x, z, -y)_model-viewer\n")
    f.write("Rack: 25U, 19-inch EIA mounting width, 0.98 m modeled mounting depth (inferred from Mac checkpoint)\n")
    f.write("Equipment: %s\n" % ("U25 DL360 Gen9 1U; U23-U24 DL380 Gen9 2U; U1-U4 generic 4U" if VARIANT == "lucy-early" else "U25 DL360 Gen9 1U; U5-U24 ten DL380 Gen9 2U servers; U1-U4 generic 4U"))
    f.write("Scene objects: %d; meshes: %d\n" % (len(scene.objects), len(bpy.data.meshes)))
