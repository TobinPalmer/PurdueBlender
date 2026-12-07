import bpy
import os, sys, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/university_hall.blend"
OUT_DIR = os.path.abspath("audit/university_hall/second_pass/review_r03")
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
col = bpy.data.collections.get("Asset_university_hall")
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
obj_summaries = []
total_verts = 0
total_faces = 0
materials_used = set()
missing_mat_objs = []

for o in objs:
    if o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        nv = len(me.vertices); nf = len(me.polygons)
        total_verts += nv; total_faces += nf
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            omn = Vector(map(min, omn, w)); omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        mats = [m.name for m in o.data.materials if m is not None]
        if not mats:
            missing_mat_objs.append(o.name)
        for m in mats:
            materials_used.add(m)
        obj_summaries.append({
            "name": o.name, "verts": nv, "faces": nf,
            "min": [round(x, 3) for x in omn], "max": [round(x, 3) for x in omx],
            "materials": mats
        })
    else:
        non_mesh_objs.append({"name": o.name, "type": o.type, "loc": [round(x, 3) for x in o.location]})

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "university_hall"][0]
ox, oy = m_entry["placement_origin_xy_m"]

fp = json.load(open("research/second_pass/buildings/university_hall/sources/purdue_footprint.json"))
gis_pts = []
for feat in fp.get("features", []):
    r = feat["geometry"].get("rings", feat["geometry"].get("coordinates"))[0]
    for lon, lat in r:
        x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
        y = (lat - 40.4274) * 111040.0 - oy
        gis_pts.append((round(x, 3), round(y, 3)))

root_obj = bpy.data.objects.get("AssetRoot_university_hall")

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
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "gis_fid213_bounds": [
        [min(p[0] for p in gis_pts), max(p[0] for p in gis_pts)],
        [min(p[1] for p in gis_pts), max(p[1] for p in gis_pts)],
    ],
    "unpacked_images": unpacked_images,
    "missing_images": missing_images,
    "external_libraries": external_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat_objs,
    "materials_count": len(materials_used),
    "materials": sorted(materials_used),
    "object_names": [s["name"] for s in obj_summaries],
}

with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)
with open(os.path.join(OUT_DIR, "object_summaries.json"), "w") as f:
    json.dump(obj_summaries, f, indent=2)

print("UH INSPECTION:", json.dumps({k: v for k, v in report.items() if k not in ("object_names", "materials")}, indent=2))
print("OBJECTS:", report["object_names"])
