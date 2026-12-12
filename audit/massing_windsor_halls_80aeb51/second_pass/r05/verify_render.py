import bpy, json, hashlib, os, sys
from mathutils import Vector

S = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(S, exist_ok=True)
path = bpy.data.filepath
col = bpy.data.collections.get("Asset_massing_windsor_halls_80aeb51")
root = bpy.data.objects.get("AssetRoot_massing_windsor_halls_80aeb51")
info = {
    "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    "scene": bpy.context.scene.name,
    "collection": col.name if col else None,
    "root_location": list(root.location) if root else None,
    "objects": len(col.objects),
    "unparented": [o.name for o in col.objects if o != root and o.parent != root],
    "libraries": len(bpy.data.libraries),
    "unpacked_images": [
        im.name for im in bpy.data.images if not im.packed_file and im.source == "FILE"
    ],
    "new_mesh_present": bpy.data.objects.get("R05_Dining_Photo_Informed") is not None,
}
with open(os.path.join(S, "fresh_open.json"), "w") as f:
    json.dump(info, f, indent=2)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.world = bpy.data.worlds.new("Render_World")
scene.world.color = (0.3, 0.3, 0.3)
camdata = bpy.data.cameras.new("temp_camera")
cam = bpy.data.objects.new("temp_camera", camdata)
scene.collection.objects.link(cam)
scene.camera = cam
camdata.lens = 22
views = [
    ("int_seating", (10.8, 31.1, 2.0), (-5, 32.4, 2.0)),
    ("int_service", (7.8, 26.9, 2.0), (-9, 24.1, 1.8)),
    ("int_fireplace", (1.8, 31.2, 1.95), (9.1, 35.2, 1.55)),
    ("ext_vawter", (35, 105, 15), (22, 64, 7)),
]
for name, loc, target in views:
    cam.location = loc
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    camdata.lens = 35 if name.startswith("ext") else 22
    scene.render.filepath = os.path.join(S, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, flush=True)
