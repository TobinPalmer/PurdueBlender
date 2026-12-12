"""Read-only supplementary views for the independent r03 review."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sc = bpy.context.scene
out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(exist_ok=True)
asset = Path(bpy.data.filepath)
theta = math.radians(39.3718)
u = Vector((math.cos(theta), math.sin(theta), 0))
v = Vector((-u.y, u.x, 0))

def point(x, y, z):
    return Vector((-0.4781, -0.6579, z)) + u * (x - 15.8547 / 2) + v * (y - 8.2821 / 2)

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 10
sc.cycles.use_denoising = True
sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x = 780
sc.render.resolution_y = 510
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
sc.view_settings.view_transform = "AgX"
world = bpy.data.worlds.new("Independent sky")
world.use_nodes = True
sky = world.node_tree.nodes["Background"]
sky.inputs[0].default_value = (0.74, 0.82, 0.92, 1)
sky.inputs[1].default_value = 0.86
sc.world = world
light = bpy.data.lights.new("Independent sun", "SUN")
light.energy = 2.0
light.angle = math.radians(3)
sun = bpy.data.objects.new(light.name, light)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(45), math.radians(-24), math.radians(-47))
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -0.02))
ground = bpy.context.object
ground.name = "Temporary grade plane"
m = bpy.data.materials.new("Temporary neutral grade")
m.diffuse_color = (0.27, 0.285, 0.288, 1)
ground.data.materials.append(m)
cam = bpy.data.objects.new("Independent camera", bpy.data.cameras.new("Independent camera"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = 0.03
cameras = {
    "SW_tablet_detail": ((-11.5, 4.1, 3.8), (0.0, 4.14, 5.0), 34, 0.18),
    "SE_six_arches": ((10.7, -19.7, 2.1), (8.0, 0.0, 4.4), 29, 0.18),
    "first_floor_stair_and_cafe": ((7.7, 3.77, 1.6), (2.40, 6.55, 1.60), 17, 0.64),
    "upper_stair_arrival": ((5.72, 6.66, 4.45), (2.76, 6.75, 2.88), 19, 0.64),
}
for name, (location, target, lens, exposure) in cameras.items():
    cam.location = point(*location)
    cam.rotation_euler = (point(*target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.view_settings.exposure = exposure
    sc.render.filepath = str(out / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)
(out / "render_settings.json").write_text(json.dumps({
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "cameras": cameras,
    "samples": sc.cycles.samples,
}, indent=2) + "\n", encoding="utf-8")
