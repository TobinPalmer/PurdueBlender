"""Fresh-open asset, write audit and matched Fowler view. Blender -b asset -P this -- outputdir label"""

import bpy, sys, json, hashlib
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
out = Path(args[0])
label = args[1]
out.mkdir(parents=True, exist_ok=True)
asset = Path(bpy.data.filepath)
coll = bpy.data.collections["Asset_stewart_center"]
root = coll.objects["AssetRoot_stewart_center"]
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for ob in coll.all_objects:
    if ob.type == "MESH":
        ev = ob.evaluated_get(dg)
        pts.extend(ev.matrix_world @ Vector(p) for p in ev.bound_box)
info = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "blender_version": bpy.app.version_string,
    "scene": bpy.context.scene.name,
    "collection": coll.name,
    "root_matrix": [list(r) for r in root.matrix_world],
    "objects": len(coll.all_objects),
    "evaluated_mesh_bounds_m": [
        [min(p[i] for p in pts) for i in range(3)],
        [max(p[i] for p in pts) for i in range(3)],
    ],
    "external_libraries": [x.filepath for x in bpy.data.libraries],
    "external_image_files": [
        x.filepath
        for x in bpy.data.images
        if x.filepath
        and not x.packed_file
        and x.source in {"FILE", "MOVIE", "SEQUENCE", "TILED"}
    ],
}
(out / (label + "_reopen.json")).write_text(json.dumps(info, indent=2) + "\n")
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.cycles.use_denoising = True
s.render.resolution_x = 760
s.render.resolution_y = 490
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.view_settings.view_transform = "AgX"
s.view_settings.exposure = 1.6
# Identical supplemental light for both fresh-open files; not saved into the asset.
for x in (-48, -55, -61):
    data = bpy.data.lights.new("temporary review light", "AREA")
    data.energy = 350
    data.shape = "DISK"
    data.size = 4
    ob = bpy.data.objects.new("temporary review light", data)
    s.collection.objects.link(ob)
    ob.location = (x, -40.5, 8.3)
camdata = bpy.data.cameras.new("temporary matched camera")
cam = bpy.data.objects.new("temporary matched camera", camdata)
s.collection.objects.link(cam)
cam.location = (-45.4, -40.1, 2.8)
target = Vector((-65.5, -40.5, 3.7))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
camdata.lens = 16
s.camera = cam
s.render.filepath = str(out / (label + "_fowler.png"))
bpy.ops.render.render(write_still=True)
