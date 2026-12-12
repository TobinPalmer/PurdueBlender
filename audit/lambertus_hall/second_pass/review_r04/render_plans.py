"""Show the saved floor layouts with orthographic camera section planes."""
import json
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(__file__).parent
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "MATERIAL"
shading.show_shadows = False
shading.show_cavity = True
shading.cavity_type = "BOTH"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
scene.render.resolution_percentage = 100
scene.render.resolution_x = 680
scene.render.resolution_y = 980
camera_data = bpy.data.cameras.new("Reviewer section")
camera_data.type = "ORTHO"
camera_data.ortho_scale = 76
camera = bpy.data.objects.new("Reviewer section", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera.location = (9.85, .75, 50)
camera.rotation_euler = (0, 0, 0)
views = {}
for level, z in enumerate((1.4, 5.8, 9.8, 13.8, 17.6), 1):
    camera_data.clip_start = 50 - z
    camera_data.clip_end = 51
    name = f"floor_{level}"
    scene.render.filepath = str(out / f"{name}.jpg")
    bpy.ops.render.render(write_still=True)
    views[name] = {"z_cut": z, "camera": list(camera.location), "ortho_scale": camera_data.ortho_scale}
collection = bpy.data.collections["Asset_lambertus_hall"]
assert collection
camera_data.type = "PERSP"
camera_data.clip_start = .05
camera_data.clip_end = 200
camera_data.lens = 40
scene.render.resolution_x = 850
scene.render.resolution_y = 540
scene.render.engine = "BLENDER_EEVEE"
camera.location = (-18, -34.5, 1.8)
target = Vector((-4.0, -30.4, 3.1))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
world = bpy.data.worlds.new("Neutral backdrop")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.63,.71,.81,1)
scene.world = world
light = bpy.data.lights.new("Neutral detail daylight", "SUN")
light.energy = 2.4
sun = bpy.data.objects.new("Neutral detail daylight", light)
sun.rotation_euler = (.8, -.32, -.85)
scene.collection.objects.link(sun)
scene.render.filepath = str(out / "southwest_sign.jpg")
bpy.ops.render.render(write_still=True)
views["southwest_sign"] = {"camera": list(camera.location), "target": list(target), "lens": 40}
(out / "plan_render_meta.json").write_text(json.dumps(views, indent=2))
