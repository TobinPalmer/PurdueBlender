import os
import math
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", "massing_marriot_hall_7cd3eb5.blend")
REND_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", "massing_marriot_hall_7cd3eb5", "second_pass", "review_r04", "renders"))
os.makedirs(REND_DIR, exist_ok=True)

OX, OY, ANG = -280.50, -311.00, 0.0040579
CA, SA = math.cos(ANG), math.sin(ANG)

def uvz(u, v, z):
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 14
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 800
sc.render.resolution_y = 532
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Base Contrast'
sc.view_settings.exposure = 0.15

w = bpy.data.worlds.new("_MRRT_R04_VSKY2")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.18
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = math.radians(40.0)
sky.sun_rotation = math.radians(135.0)
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

cam_d = bpy.data.cameras.new("_MRRT_R04_VCAM2")
cam = bpy.data.objects.new("_MRRT_R04_VCAM2", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

for fname, loc_uvz, tgt_uvz, lens in [
    ("probe_05_demo_aud_i5.png", (5.8, 14.8, 3.10), (-5.5, 6.8, 2.35), 20.0),
    ("probe_06_f2_conf_i6.png", (7.8, -12.4, 6.35), (14.8, -19.2, 6.30), 20.0),
    ("probe_07_kitchen.png", (-17.5, -8.5, 1.70), (-12.5, 2.5, 1.45), 22.0),
    ("probe_08_f2_commons.png", (-4.8, -20.0, 6.35), (-1.8, -4.5, 6.15), 21.0),
]:
    p = uvz(*loc_uvz)
    t = uvz(*tgt_uvz)
    cam.location = p
    cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0
    sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
    bpy.ops.render.render(write_still=True)

print("REM4_DONE")
