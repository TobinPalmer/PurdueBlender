"""Independently reopen the saved Lambertus asset and inspect targeted views."""

import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


out = Path(__file__).parent / ("render_" + Path(bpy.data.filepath).stem)
out.mkdir(exist_ok=True)
source = Path(bpy.data.filepath)
scene = bpy.context.scene
collection = bpy.data.collections["Asset_lambertus_hall"]
bpy.context.view_layer.update()
mesh_objects = [
    ob for ob in collection.all_objects if ob.type == "MESH" and not ob.hide_render
]
world_bounds = [
    ob.matrix_world @ Vector(corner) for ob in mesh_objects for corner in ob.bound_box
]


def extent(points):
    return [
        [min(p[i] for p in points) for i in range(3)],
        [max(p[i] for p in points) for i in range(3)],
    ]


def probe(x, y, z):
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        Vector((x, y, z + 0.1)),
        Vector((0, 0, -1)),
        distance=0.22,
    )
    return obj.name if hit else None


inspection = {
    "asset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "objects": len(collection.all_objects),
    "bounds": extent(world_bounds),
    "root_transforms": {
        ob.name: [list(row) for row in ob.matrix_world]
        for ob in collection.objects
        if ob.parent is None
    },
    "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    "external_images": [
        img.filepath
        for img in bpy.data.images
        if img.source == "FILE" and not img.packed_file
    ],
    "catwalk_objects": [
        ob.name for ob in collection.all_objects if "catwalk" in ob.name.lower()
    ],
    "west_recess_slab_checks": [
        {"xyz": [x, y, z], "hit": probe(x, y, z)}
        for x in (-2.6, -1.8)
        for y in (-13, -12.5, -12)
        for z in (8.4, 12.4, 16.2)
    ],
    "lights": {
        ob.name: ob.data.energy for ob in collection.all_objects if ob.type == "LIGHT"
    },
}
(out / "fresh_open.json").write_text(json.dumps(inspection, indent=2))

world = bpy.data.worlds.new("Reviewer daylight")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (
    0.69,
    0.77,
    0.89,
    1,
)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
scene.world = world
sun_data = bpy.data.lights.new("Reviewer sun", "SUN")
sun_data.energy = 2.8
sun_data.angle = math.radians(4)
sun = bpy.data.objects.new("Reviewer sun", sun_data)
sun.rotation_euler = tuple(math.radians(v) for v in (50, 0, 35))
scene.collection.objects.link(sun)

camera_data = bpy.data.cameras.new("Reviewer camera")
camera_data.clip_start = 0.035
camera = bpy.data.objects.new("Reviewer camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"

views = {
    "north_webcam_pose": ((-21.0, 100.0, 24.0), (7.3, 20.0, 10.0), 49, (1030, 650)),
    "east_cycles": ((82, 11.0, 11.0), (10.0, 0.0, 9.9), 31, (1120, 650)),
    "west_cycles": ((-65, 16.0, 16.0), (9.0, 0.0, 9.5), 30, (1120, 650)),
    "high_bay_cross": ((9.8, 12, 1.75), (0, 1, 4.6), 17, (950, 630)),
    "east_alcove": ((17.3, 11.2, 1.45), (25.1, 40.2, 1.45), 16, (650, 850)),
}
(out / "review_render_meta.json").write_text(
    json.dumps(
        {
            "asset_sha256": inspection["asset_sha256"],
            "engine": scene.render.engine,
            "samples": scene.cycles.samples,
            "lighting": "Saved asset lights, daylight world and sun",
            "cameras": {
                name: dict(
                    location=location, target=target, lens_mm=lens, resolution=res
                )
                for name, (location, target, lens, res) in views.items()
            },
        },
        indent=2,
    )
)
for name, (location, target, lens, res) in views.items():
    if name not in ("north_webcam_pose", "high_bay_cross"):
        continue
    camera.location = location
    camera.rotation_euler = (
        (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    camera_data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = str(out / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
