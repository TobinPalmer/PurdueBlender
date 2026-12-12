import bpy, json, os
bid = "massing_windsor_halls_80aeb51"
out = {}
out["scenes"] = [s.name for s in bpy.data.scenes]
out["collection_exists"] = ("Asset_" + bid) in bpy.data.collections
root = bpy.data.objects.get("AssetRoot_" + bid)
out["root_exists"] = root is not None
out["root_loc"] = list(root.location) if root else None
out["objects"] = len(bpy.data.objects)
out["cameras"] = len(bpy.data.cameras)
out["camera_objects"] = len([o for o in bpy.data.objects if o.type == 'CAMERA'])
out["libraries"] = len(bpy.data.libraries)
imgs = [i for i in bpy.data.images if i.source in ('FILE', 'TILED', 'SEQUENCE', 'MOVIE')]
out["images_file"] = len(imgs)
out["images_unpacked"] = [i.name for i in imgs if not i.packed_file]
out["fonts"] = len([f for f in bpy.data.fonts if f.filepath and f.filepath != '<builtin>'])
col = bpy.data.collections.get("Asset_" + bid)
allobj = set(col.all_objects) if col else set()
out["objects_outside_asset_collection"] = [o.name for o in bpy.data.objects if o not in allobj][:20]
mn = [1e9]*3; mx = [-1e9]*3
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ __import__('mathutils').Vector(c)
        for k in range(3):
            mn[k] = min(mn[k], w[k]); mx[k] = max(mx[k], w[k])
out["bounds"] = {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]}
out["mesh_objects"] = sorted(o.name for o in bpy.data.objects if o.type == 'MESH')
print("GATEJSON" + json.dumps(out))
