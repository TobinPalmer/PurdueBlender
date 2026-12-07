import bpy
import os, sys, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/electrical_engineering.blend"
OUT_DIR = os.path.abspath("audit/electrical_engineering/second_pass/review_r06")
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
col = bpy.data.collections.get("Asset_electrical_engineering")
all_cols = [c.name for c in bpy.data.collections]
all_scenes = [s.name for s in bpy.data.scenes]

unpacked_images = []
missing_images = []
for img in bpy.data.images:
    if img.source in {'FILE', 'SEQUENCE', 'MOVIE'} and img.packed_file is None:
        unpacked_images.append({"name": img.name, "filepath": img.filepath})
        abs_p = bpy.path.abspath(img.filepath)
        if not os.path.exists(abs_p):
            missing_images.append({"name": img.name, "filepath": img.filepath})

external_libs = [{"name": l.name, "filepath": l.filepath} for l in bpy.data.libraries]
text_scripts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

objs = list(col.all_objects) if col else []
stray_objs = [o.name for o in bpy.data.objects if col is None or o.name not in col.all_objects]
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
        nv = len(me.vertices)
        nf = len(me.polygons)
        total_verts += nv
        total_faces += nf
        omn = Vector((1e9, 1e9, 1e9))
        omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            omn = Vector(map(min, omn, w))
            omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        mats = [m.name for m in o.data.materials if m is not None]
        if not mats:
            missing_mat_objs.append(o.name)
        for m in mats:
            materials_used.add(m)
        obj_summaries.append({
            "name": o.name,
            "parent": o.parent.name if o.parent else None,
            "verts": nv,
            "faces": nf,
            "min": [round(x, 3) for x in omn],
            "max": [round(x, 3) for x in omx],
            "materials": mats,
        })
    else:
        non_mesh_objs.append({"name": o.name, "type": o.type, "loc": [round(x, 3) for x in o.location]})

manifest = json.load(open("modular/manifest.json"))
m_entry = [x for x in manifest["assets"] if x["id"] == "electrical_engineering"][0]
ox, oy = m_entry["placement_origin_xy_m"]

fp = json.load(open("research/second_pass/buildings/electrical_engineering/sources/purdue_footprint.json"))
gis_polys = {}
for feat in fp.get("features", []):
    props = feat.get("properties", feat.get("attributes", {}))
    fid = props.get("FID", props.get("OBJECTID"))
    geom = feat.get("geometry", {})
    rings = geom.get("coordinates", geom.get("rings", []))
    pts = []
    for ring in rings:
        for lon, lat in ring:
            x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
            y = (lat - 40.4274) * 111040.0 - oy
            pts.append((round(x, 3), round(y, 3)))
    gis_polys[str(fid)] = pts

exact_dup_bounds = []
for i in range(len(obj_summaries)):
    for j in range(i + 1, len(obj_summaries)):
        a, b = obj_summaries[i], obj_summaries[j]
        if a["min"] == b["min"] and a["max"] == b["max"] and a["faces"] == b["faces"]:
            exact_dup_bounds.append((a["name"], b["name"]))

root_obj = bpy.data.objects.get("AssetRoot_electrical_engineering")
root_info = None
if root_obj:
    root_info = {
        "name": root_obj.name,
        "type": root_obj.type,
        "location": [round(x, 4) for x in root_obj.location],
        "rotation_euler": [round(x, 4) for x in root_obj.rotation_euler],
        "scale": [round(x, 4) for x in root_obj.scale],
    }

report = {
    "asset_path": ASSET,
    "asset_sha256": digest,
    "scenes": all_scenes,
    "active_scene": sc.name,
    "collections": all_cols,
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray_objs,
    "asset_root": root_info,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "non_mesh_objects": non_mesh_objs,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 3) for x in mn],
    "bounds_max": [round(x, 3) for x in mx],
    "size_m": [round(x, 3) for x in (mx - mn)],
    "manifest_local_bounds": m_entry["local_bounds_m"],
    "gis_fid292_bounds": [
        [min(p[0] for p in gis_polys["292"]), max(p[0] for p in gis_polys["292"])],
        [min(p[1] for p in gis_polys["292"]), max(p[1] for p in gis_polys["292"])],
    ],
    "gis_fid109_bounds": [
        [min(p[0] for p in gis_polys["109"]), max(p[0] for p in gis_polys["109"])],
        [min(p[1] for p in gis_polys["109"]), max(p[1] for p in gis_polys["109"])],
    ],
    "unpacked_images": unpacked_images,
    "missing_images": missing_images,
    "external_libraries": external_libs,
    "text_scripts": text_scripts,
    "missing_material_objs": missing_mat_objs,
    "materials_count": len(materials_used),
    "exact_duplicate_bounds_count": len(exact_dup_bounds),
    "exact_duplicate_bounds_sample": exact_dup_bounds[:20],
}

with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)
with open(os.path.join(OUT_DIR, "object_summaries.json"), "w") as f:
    json.dump(obj_summaries, f, indent=2)

print("INSPECTION COMPLETE:", json.dumps(report, indent=2))
