"""Reopen the saved Lambertus asset and inspect targeted views."""
import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


out = Path(__file__).parent
source = Path(bpy.data.filepath)
scene = bpy.context.scene
collection = bpy.data.collections["Asset_stewart_center"]
bpy.context.view_layer.update()
mesh_objects = [ob for ob in collection.all_objects if ob.type == "MESH" and not ob.hide_render]
world_bounds = [ob.matrix_world @ Vector(corner) for ob in mesh_objects for corner in ob.bound_box]
def extent(points):
    return [[min(p[i] for p in points) for i in range(3)],
            [max(p[i] for p in points) for i in range(3)]]
def probe(x, y, z):
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), Vector((x, y, z + 0.1)),
        Vector((0, 0, -1)), distance=0.22)
    return obj.name if hit else None

inspection = {
    "asset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "objects": len(collection.all_objects),
    "bounds": extent(world_bounds),
    "root_transforms": {ob.name: [list(row) for row in ob.matrix_world] for ob in collection.objects if ob.parent is None},
    "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    "external_images": [img.filepath for img in bpy.data.images if img.source == 'FILE' and not img.packed_file],
    "lights": {ob.name: ob.data.energy for ob in collection.all_objects if ob.type == "LIGHT"},
}
(out / "fresh_open.json").write_text(json.dumps(inspection, indent=2))

world = bpy.data.worlds.new("Comparison daylight")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.69, 0.77, 0.89, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
scene.world = world
sun_data = bpy.data.lights.new("Stewart sun", "SUN")
sun_data.energy = 2.8
sun_data.angle = math.radians(4)
sun = bpy.data.objects.new("Stewart sun", sun_data)
sun.rotation_euler = tuple(math.radians(v) for v in (50, 0, 35))
scene.collection.objects.link(sun)

camera_data = bpy.data.cameras.new("Stewart camera")
camera_data.clip_start = .035
camera = bpy.data.objects.new("Stewart camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.device = 'CPU'
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.render.resolution_percentage = 74
scene.view_settings.view_transform = "AgX"

views = {
    "welcome_desk": ((47.35,-40.61,2.65), (50.55,-38.5,1.96), 20, (1200,740)),
    "conference": ((55.18,-40.09,2.65), (57.75,-43.6,1.74), 19, (1100,720)),
    "loeb": ((-41,22,2.8),(-61,22,6.4), 20, (1200,750)),
    "west": ((-93,22,2.3),(-74,22,4.3), 29, (1200,750)),
}
(out / "render_meta.json").write_text(json.dumps({
    "asset_sha256": inspection["asset_sha256"], "engine": scene.render.engine,
    "samples": scene.cycles.samples, "lighting": "Saved asset lights, daylight world and sun",
    "cameras": {name: dict(location=location, target=target, lens_mm=lens, resolution=res)
                for name, (location, target, lens, res) in views.items()}
}, indent=2))
for name, (location, target, lens, res) in views.items():
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
