"""Independent reopen/gate check for winifred_parker_hall r02 (verifier-pkrw-r02).
Run: blender -b --factory-startup modular/buildings/winifred_parker_hall.blend --python gate_check.py
Writes gate_check.json next to this script."""
import bpy, json, os, math
out = {}
out["scenes"] = [s.name for s in bpy.data.scenes]
out["collections"] = [c.name for c in bpy.data.collections if c.name.startswith(("Asset_", "Building_"))]
root = bpy.data.objects.get("AssetRoot_winifred_parker_hall")
out["root_exists"] = root is not None
out["root_loc"] = list(root.location) if root else None
out["objects"] = len(bpy.data.objects)
out["cameras"] = len(bpy.data.cameras)
out["camera_objects"] = sum(1 for o in bpy.data.objects if o.type == 'CAMERA')
out["libraries"] = [l.filepath for l in bpy.data.libraries]
imgs = [i for i in bpy.data.images if i.source in ('FILE', 'SEQUENCE', 'MOVIE')]
out["images_file"] = len(imgs)
out["images_unpacked"] = [i.name for i in imgs if not i.packed_file]
out["fonts"] = len(bpy.data.fonts)
col = bpy.data.collections.get("Asset_winifred_parker_hall")
out["asset_collection_objects"] = len(col.all_objects) if col else None
leaked = [o.name for o in bpy.data.objects if col and o.name not in col.all_objects]
out["objects_outside_asset_collection"] = leaked
# Building mesh bounds (exclude site/ground)
mn = [1e9]*3; mx = [-1e9]*3
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ __import__('mathutils').Vector(c)
        for k in range(3):
            mn[k] = min(mn[k], w[k]); mx[k] = max(mx[k], w[k])
out["mesh_bounds_local"] = {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]}
out["mesh_objects"] = sorted(o.name for o in bpy.data.objects if o.type == 'MESH')
json.dump(out, open(os.path.join(os.path.dirname(__file__), "gate_check.json"), "w"), indent=2)
print("GATE_CHECK_DONE")
