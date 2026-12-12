"""Render the saved Armstrong asset under daylight using source-comparison cameras."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
scene = bpy.context.scene
source = Path(bpy.data.filepath)
cameras = json.loads((Path(__file__).parent / "cameras_reference.json").read_text())
names = {"atrium_sw", "atrium_balcony", "nw_lobby", "arms1010", "arms1010_stage", "corridor_l2", "tower_lobby", "match_2016_01_NW", "close_rear_doors", "close_SW_wing_curve", "l2_west_labs", "atrium_rear_vestibule"}
if len(args) > 1:
    names = set(args[1].split(","))
cameras = [view for view in cameras if view["name"] in names]

world = bpy.data.worlds.new("Review daylight")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (.67, .74, .86, 1)
bg.inputs[1].default_value = .7
scene.world = world
sun_data = bpy.data.lights.new("Review sun", "SUN")
sun_data.energy = 2.5
sun_data.angle = math.radians(4)
sun = bpy.data.objects.new("Review sun", sun_data)
sun.rotation_euler = tuple(math.radians(a) for a in (52, 0, 40))
scene.collection.objects.link(sun)
camera_data = bpy.data.cameras.new("Review camera")
camera_data.clip_start = .04
camera = bpy.data.objects.new("Review camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = 780
scene.render.resolution_y = 490
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 91
scene.view_settings.view_transform = "AgX"
for view in cameras:
    if "sun" in view:
        elevation, azimuth = view["sun"]
        sun.rotation_euler = tuple(math.radians(a) for a in (90 - elevation, 0, azimuth))
    camera.location = view["loc"]
    camera.rotation_euler = (Vector(view["look"]) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = view["lens"]
    camera_data.shift_x, camera_data.shift_y = view.get("shift", (0, 0))
    scene.view_settings.exposure = view.get("exposure", .25)
    scene.render.filepath = str(out / (view["name"] + ".jpg"))
    bpy.ops.render.render(write_still=True)
(out / (args[2] if len(args) > 2 else "detail_render_meta.json")).write_text(json.dumps({
    "asset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "engine": scene.render.engine, "samples": scene.cycles.samples, "cameras": cameras,
    "lighting": "Saved fixtures with neutral daylight world and sunlight."
}, indent=2))
