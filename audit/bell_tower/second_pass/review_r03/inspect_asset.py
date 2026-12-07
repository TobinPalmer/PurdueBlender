import bpy
import os, sys, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/bell_tower.blend"
OUT_DIR = os.path.abspath("audit/bell_tower/second_pass/review_r03")
os.makedirs(OUT_DIR, exist_ok=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

digest = sha256_file(ASSET)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))

sc = bpy.context.scene
col = bpy.data.collections.get("Asset_bell_tower")
all_cols = [c.name for c in bpy.data.collections]
all_scenes = [s.name for s in bpy.data.scenes]

unpacked_images = []
missing_images = []
for img in bpy.data.images:
    if img.source in {'FILE', 'SEQUENCE', 'MOVIE'} and img.packed_file is None:
        unpacked_images.append({"name": img.name, "filepath": img.filepath})
        if not os.path.exists(bpy.path.abspath(img.filepath)):
            missing_images.append({"name": img.name, "filepath": img.filepath})

external_libs = [{"name": l.name, "filepath": l.filepath} for l in bpy.data.libraries]
text_scripts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

objs = list(col.all_objects) if col else []
dg = bpy.context.evaluated_depsgraph_get()

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []
non_mesh_objs = []
total_verts = 0
total_faces = 0
materials_used = set()
missing_mat_objs = []
cameras_or_lights = []

for o in objs:
    if o.type in {'CAMERA', 'LIGHT'}:
        cameras_or_lights.append({"name": o.name, "type": o.type})
    if o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        mats = [m.name for m in o.data.materials if m is not None]
        if not mats:
            missing_mat_objs.append(o.name)
        for m in mats:
            materials_used.add(m)
    else:
        non_mesh_objs.append({"name": o.name, "type": o.type, "loc": [round(x, 4) for x in o.location], "rot": [round(math.degrees(x), 4) for x in o.rotation_euler]})

# Check GIS footprint alignment
manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "bell_tower"][0]
root_obj = bpy.data.objects.get("AssetRoot_bell_tower")

report = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": all_scenes,
    "active_scene": sc.name,
    "collections": all_cols,
    "expected_collection_present": col is not None,
    "asset_root": {
        "name": root_obj.name,
        "location": [round(x, 4) for x in root_obj.location],
        "rotation_deg": [round(math.degrees(x), 4) for x in root_obj.rotation_euler],
        "scale": [round(x, 4) for x in root_obj.scale],
    } if root_obj else None,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "non_mesh_objects": non_mesh_objs,
    "cameras_or_lights_in_asset": cameras_or_lights,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "unpacked_images": unpacked_images,
    "missing_images": missing_images,
    "external_libraries": external_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat_objs,
    "materials_count": len(materials_used),
    "materials": sorted(materials_used),
}

with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)

print("BELL TOWER INSPECTION:", json.dumps({k: v for k, v in report.items() if k != "materials"}, indent=2))
