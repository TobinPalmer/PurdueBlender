import bpy
import os, sys, json, math, hashlib
from mathutils import Vector, Matrix
import bmesh

ASSET = "modular/buildings/electrical_engineering.blend"
OUT_DIR = "audit/electrical_engineering/second_pass/review_r03"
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

# Check external dependencies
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

# Check GIS footprint alignment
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

# Compute structural wall XY bounds (exclude eaves, plaza, steps, lamps, canopy if labeled)
wall_mn = Vector((1e9, 1e9, 1e9))
wall_mx = Vector((-1e9, -1e9, -1e9))
wall_objs = []
for s in obj_summaries:
    nm = s["name"].lower()
    if any(k in nm for k in ["wall", "pier", "facade", "duncan", "conn", "shell"]) and not any(k in nm for k in ["eave", "roof", "plaza", "step", "canopy", "lamp", "skybridge", "int_"]):
        wall_objs.append(s["name"])
        for i in range(3):
            wall_mn[i] = min(wall_mn[i], s["min"][i])
            wall_mx[i] = max(wall_mx[i], s["max"][i])

# Check for Z-fighting / duplicate coplanar faces across glass/wall objects or exact overlapping boxes
# Let's specifically inspect floor slabs vs exterior windows (check if any floor slab penetrates window glass Z ranges)
glass_objs = [s for s in obj_summaries if any("glass" in m.lower() or "glaz" in m.lower() or "win" in s["name"].lower() for m in s["materials"] + [s["name"]])]
slab_objs = [s for s in obj_summaries if any(k in s["name"].lower() for k in ["slab", "floor", "ceil"])]

# Check bounding box overlaps between structural columns and furniture/benches, and floor slabs vs windows
def bbox_overlap(a, b, tol=0.01):
    for i in range(3):
        if a["max"][i] <= b["min"][i] + tol or b["max"][i] <= a["min"][i] + tol:
            return False
    return True

# Check exact duplicate objects / overlapping meshes with identical bounds
exact_dup_bounds = []
for i in range(len(obj_summaries)):
    for j in range(i + 1, len(obj_summaries)):
        a, b = obj_summaries[i], obj_summaries[j]
        if a["min"] == b["min"] and a["max"] == b["max"] and a["faces"] == b["faces"]:
            exact_dup_bounds.append((a["name"], b["name"]))

# Check if AssetRoot has identity transform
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
    "asset_root": root_info,
    "object_count": len(objs),
    "mesh_object_count": len(mesh_objs),
    "non_mesh_objects": non_mesh_objs,
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 3) for x in mn],
    "bounds_max": [round(x, 3) for x in mx],
    "size_m": [round(x, 3) for x in (mx - mn)],
    "wall_bounds_min": [round(x, 3) for x in wall_mn] if wall_objs else None,
    "wall_bounds_max": [round(x, 3) for x in wall_mx] if wall_objs else None,
    "wall_obj_count": len(wall_objs),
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
    "exact_duplicate_bound_pairs": exact_dup_bounds[:20],
    "materials_count": len(materials_used),
    "materials": sorted(materials_used),
    "object_names": [s["name"] for s in obj_summaries],
}

with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
    json.dump(report, f, indent=2)

with open(os.path.join(OUT_DIR, "object_summaries.json"), "w") as f:
    json.dump(obj_summaries, f, indent=2)

print("INSPECTION DONE:", json.dumps({k: v for k, v in report.items() if k not in ("object_names", "materials")}, indent=2))
print("Total objects listed:", len(obj_summaries))
