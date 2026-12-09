import bpy
import math
import mathutils
import os
import sys

out_dir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out_dir, exist_ok=True)
scene = bpy.context.scene

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons.get('cycles')
if prefs:
    cp = prefs.preferences
    for backend in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            cp.compute_device_type = backend
            cp.get_devices()
            if any(d.type == backend for d in cp.devices):
                for d in cp.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = 'GPU'
                break
        except Exception:
            pass

scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0.0

# Physically calibrated neutral daylight (NO double-sun!)
world = bpy.data.worlds.new("WALC_Calibrated_World")
scene.world = world
nt = world.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38)
sky.sun_rotation = math.radians(225)
bg.inputs["Strength"].default_value = 0.08
out_w = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out_w.inputs["Surface"])

# Gentle opposite-side sky fill sun (low energy so shadows stay natural)
fill_d = bpy.data.lights.new("CalFill", type='SUN')
fill_d.energy = 0.45
fill_d.angle = math.radians(35.0)
fill_o = bpy.data.objects.new("CalFill", fill_d)
scene.collection.objects.link(fill_o)
fill_o.rotation_euler = (math.radians(55), math.radians(-10), math.radians(45))

# Ground plane
bpy.ops.mesh.primitive_plane_add(size=400.0, location=(13.0, 0.7, -0.02))
ground = bpy.context.active_object
gmat = bpy.data.materials.new("CalGroundMat")
gbsdf = gmat.node_tree.nodes.get("Principled BSDF")
gbsdf.inputs["Base Color"].default_value = (0.28, 0.27, 0.25, 1.0)
gbsdf.inputs["Roughness"].default_value = 0.92
ground.data.materials.append(gmat)

cam_d = bpy.data.cameras.new("CalCam")
cam_o = bpy.data.objects.new("CalCam", cam_d)
scene.collection.objects.link(cam_o)
scene.camera = cam_o

def render_view(fname, loc, target, lens=35.0, ortho=False, ortho_scale=110.0):
    cam_o.location = mathutils.Vector(loc)
    direction = mathutils.Vector(target) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_d.type = 'ORTHO'
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
    cam_d.clip_start = 0.1
    cam_d.clip_end = 500.0
    scene.render.filepath = os.path.join(out_dir, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered calibrated:", fname, flush=True)

views = [
    ("cal_01_obl_sw_hero.png",       (-50.0, -50.0, 6.5),  (2.0, -4.0, 9.5),   34.0, False, 0),
    ("cal_02_obl_nw_hero.png",       (-56.0, 62.0, 5.5),   (6.0, 10.0, 9.0),   36.0, False, 0),
    ("cal_03_obl_se_hero.png",       (82.0, -68.0, 5.5),   (22.0, -18.0, 8.5), 34.0, False, 0),
    ("cal_04_elevated_west_v03.png", (-82.0, -24.0, 38.0), (10.0, 0.0, 9.5),   36.0, False, 0),
    ("cal_05_det_west_entry.png",    (-34.0, -8.0, 4.2),   (-9.5, -1.0, 8.2),  32.0, False, 0),
    ("cal_06_top_ortho_v10.png",     (13.0, 0.7, 130.0),   (13.0, 0.7, 0.0),   35.0, True, 108.0),
]

for fname, loc, target, lens, ortho, oscale in views:
    render_view(fname, loc, target, lens, ortho, oscale)
