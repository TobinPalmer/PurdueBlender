from pathlib import Path
import bpy, os
from mathutils import Vector

s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 16
s.cycles.use_denoising = True
s.render.resolution_x = 960
s.render.resolution_y = 640
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.world = bpy.data.worlds.new("ReviewWorld")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 1, 1)
s.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
s.view_settings.view_transform = "AgX"


def point(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(name, typ, loc, power, target, size=1):
    d = bpy.data.lights.new(name, typ)
    d.energy = power
    if typ == "AREA":
        d.shape = "DISK"
        d.size = size
    o = bpy.data.objects.new(name, d)
    s.collection.objects.link(o)
    o.location = loc
    point(o, target)


light("ReviewSun", "SUN", (-80, -90, 100), 2, (-20, -10, 0))
light("ReviewInterior", "AREA", (-19, -5, 11.5), 400, (-19, -5, 5), 10)
d = bpy.data.cameras.new("ReviewCam")
cam = bpy.data.objects.new("ReviewCam", d)
s.collection.objects.link(cam)
s.camera = cam
cam.location = (-29, -6, 9.6)
point(cam, (-5, -9, 9.8))
d.lens = 24
label = "r09" if "mechanical_r09" in bpy.data.filepath else "r08"
s.render.filepath = str(Path(__file__).with_name(label + "_i14.png"))
bpy.ops.render.render(write_still=True)
