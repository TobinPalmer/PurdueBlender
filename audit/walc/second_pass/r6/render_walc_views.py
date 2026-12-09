import bpy
import math
import mathutils
import os
import sys

out_dir = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "audit/walc/second_pass/r6/baseline"
os.makedirs(out_dir, exist_ok=True)

scene = bpy.context.scene

# Select render engine (Cycles CPU with denoiser or EEVEE)
# EEVEE in headless Windows sometimes works great, or Cycles CPU at 32 samples is rock solid.
# Let's test EEVEE first or use Cycles CPU? Wait: on Windows headless, EEVEE needs a GPU context which works on Windows!
# Let's use BLENDER_EEVEE if available, else CYCLES.
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
print("Available engines:", engines)
if 'BLENDER_EEVEE' in engines:
    scene.render.engine = 'BLENDER_EEVEE'
elif 'BLENDER_EEVEE_NEXT' in engines:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
else:
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True

scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0.0

# Setup clean daylight world
world = bpy.data.worlds.new("WALC_Inspect_World")
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38)
sky.sun_rotation = math.radians(225) # SW afternoon sun
sky.air_density = 1.0
bg.inputs["Strength"].default_value = 0.35
out_w = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out_w.inputs["Surface"])

# Add a sun lamp for crisp shadows
sun_data = bpy.data.lights.new("InspectSun", type='SUN')
sun_data.energy = 3.5
sun_data.angle = math.radians(1.5)
sun_obj = bpy.data.objects.new("InspectSun", sun_data)
scene.collection.objects.link(sun_obj)
sun_obj.rotation_euler = (math.radians(52), math.radians(10), math.radians(225))

# Add soft fill sun from NE so north/east faces are clearly readable
fill_data = bpy.data.lights.new("InspectFill", type='SUN')
fill_data.energy = 1.2
fill_data.angle = math.radians(25)
fill_obj = bpy.data.objects.new("InspectFill", fill_data)
scene.collection.objects.link(fill_obj)
fill_obj.rotation_euler = (math.radians(55), math.radians(-10), math.radians(45))

# Create camera
cam_data = bpy.data.cameras.new("InspectCam")
cam_obj = bpy.data.objects.new("InspectCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def aim_camera(loc, target, lens=35.0, ortho=False, ortho_scale=110.0):
    cam_obj.location = mathutils.Vector(loc)
    direction = mathutils.Vector(target) - cam_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    if ortho:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = 'PERSP'
        cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0

# Building bounds are approx X=[-18.84, 44.75] (center X=13.0), Y=[-44.42, 45.84] (center Y=0.7), Z=[-5.05, 22.40]
cx, cy, cz = 13.0, 0.7, 9.0

views = [
    ("01_obl_SW_V01.png", (-52.0, -52.0, 8.5), (4.0, -2.0, 9.5), 35.0, False, 0),
    ("02_obl_NW_V02.png", (-58.0, 62.0, 6.0), (5.0, 8.0, 9.5), 38.0, False, 0),
    ("03_obl_SE_V09.png", (85.0, -68.0, 6.0), (20.0, -10.0, 9.0), 35.0, False, 0),
    ("04_obl_NE.png", (88.0, 72.0, 12.0), (15.0, 5.0, 9.0), 35.0, False, 0),
    ("05_elevated_W_V03.png", (-75.0, -15.0, 42.0), (13.0, 0.0, 10.0), 35.0, False, 0),
    ("06_top_ortho.png", (13.0, 0.7, 120.0), (13.0, 0.7, 0.0), 35.0, True, 112.0),
    ("07_elev_W_entrance.png", (-55.0, 0.0, 6.0), (-15.0, 0.0, 9.0), 38.0, False, 0),
    ("08_elev_E.png", (105.0, 0.7, 9.0), (40.0, 0.7, 9.0), 40.0, False, 0),
    ("09_elev_N.png", (13.0, 110.0, 9.0), (13.0, 40.0, 9.0), 40.0, False, 0),
    ("10_elev_S.png", (13.0, -110.0, 9.0), (13.0, -40.0, 9.0), 40.0, False, 0),
]

for fname, loc, target, lens, ortho, oscale in views:
    aim_camera(loc, target, lens, ortho, oscale)
    scene.render.filepath = os.path.join(out_dir, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fname)

# Also inspect interior object bounding boxes so we know where to place interior cameras!
print("=== INTERIOR OBJECT BOUNDS ===")
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if "Interior" in o.name and o.type == 'MESH':
        xs = [(o.matrix_world @ mathutils.Vector(c)).x for c in o.bound_box]
        ys = [(o.matrix_world @ mathutils.Vector(c)).y for c in o.bound_box]
        zs = [(o.matrix_world @ mathutils.Vector(c)).z for c in o.bound_box]
        print(f"  {o.name}: X=[{min(xs):.2f},{max(xs):.2f}] Y=[{min(ys):.2f},{max(ys):.2f}] Z=[{min(zs):.2f},{max(zs):.2f}]")

# Render 3 interior views (Reading Room west side L2, Central Atrium L1/L2, Hiler Theatre)
# Add interior point lights if needed so EEVEE renders interior clearly
for i, (lx, ly, lz, energy) in enumerate([
    (-8.0, 0.0, 11.5, 4000),
    (12.0, 0.0, 12.0, 6000),
    (12.0, 0.0, 4.5, 3000),
    (15.0, -25.0, 4.5, 3000),
    (15.0, 25.0, 4.5, 3000),
]):
    ld = bpy.data.lights.new(f"IntLight_{i}", type='POINT')
    ld.energy = energy
    ld.shadow_soft_size = 1.5
    lo = bpy.data.objects.new(f"IntLight_{i}", ld)
    lo.location = (lx, ly, lz)
    scene.collection.objects.link(lo)

int_views = [
    ("11_int_reading_room.png", (-10.0, -18.0, 8.5), (-10.0, 12.0, 8.0), 24.0),
    ("12_int_atrium.png", (6.0, -16.0, 7.5), (16.0, 12.0, 6.5), 24.0),
    ("13_int_atrium_L1.png", (2.0, -10.0, 2.5), (18.0, 10.0, 4.5), 24.0),
]
for fname, loc, target, lens in int_views:
    aim_camera(loc, target, lens, False, 0)
    scene.render.filepath = os.path.join(out_dir, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fname)
