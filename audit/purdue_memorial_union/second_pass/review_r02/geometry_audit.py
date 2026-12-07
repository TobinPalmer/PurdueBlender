import bpy, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/purdue_memorial_union.blend"
GIS_PATH = "research/second_pass/buildings/purdue_memorial_union/sources/purdue_footprint.json"
OUT_DIR = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r02")
os.makedirs(OUT_DIR, exist_ok=True)

ORIGIN_X = 205.75
ORIGIN_Y = -271.6500015258789
LAT0 = 40.4274
LON0 = -86.9137

def lonlat_to_local(lon, lat):
    wx = (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0))
    wy = (lat - LAT0) * 111040.0
    return (wx - ORIGIN_X, wy - ORIGIN_Y)

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

digest = sha256(BLEND_PATH)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_purdue_memorial_union")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
obj_summary = []

wall_pts_2d = []
plane_buckets = defaultdict(list)
glass_faces = []

for o in col_objs:
    rec = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None}
    if o.type == 'MESH':
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = mw @ v.co
            omn = Vector(map(min, omn, w)); omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
            if 0.5 <= w.z <= 3.5:
                wall_pts_2d.append((w.x, w.y))
        rec["verts"] = len(me.vertices)
        rec["faces"] = len(me.polygons)
        rec["bmin"] = [round(x, 2) for x in omn]
        rec["bmax"] = [round(x, 2) for x in omx]
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        mat_names = [m.name if m else "NONE" for m in o.data.materials]
        is_ext = any(k in o.name.lower() for k in ["ext", "roof", "tower", "facade", "terrace", "wall_s", "wall_n", "wall_e", "wall_w", "dormer", "gable", "pergola"])
        for poly in me.polygons:
            if poly.area < 0.005: continue
            verts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (nmat @ poly.normal).normalized()
            d = n.dot(verts[0])
            mname = mat_names[poly.material_index] if poly.material_index < len(mat_names) else "NONE"
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            u = n.cross(up).normalized()
            v = n.cross(u).normalized()
            us = [p.dot(u) for p in verts]
            vs = [p.dot(v) for p in verts]
            center = sum(verts, Vector((0,0,0))) / len(verts)
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 200))
            plane_buckets[key].append({
                "obj": o.name, "is_ext": is_ext, "mat": mname, "n": n, "d": d,
                "bbox2": (min(us), max(us), min(vs), max(vs)), "area": poly.area, "center": center
            })
            if "glass" in mname.lower() or "glaz" in mname.lower():
                glass_faces.append({"obj": o.name, "mat": mname, "n": n, "center": center, "area": poly.area})
        oe.to_mesh_clear()
    elif o.type == 'LIGHT':
        rec["light_type"] = o.data.type
        rec["energy"] = round(o.data.energy, 2)
        rec["loc"] = [round(x, 2) for x in o.location]
    obj_summary.append(rec)

# GIS footprint comparison
gis = json.load(open(GIS_PATH))
feats = gis.get("features", [])
gis_pts = []
if feats:
    geom = feats[0].get("geometry", {})
    rings = geom.get("rings") or geom.get("coordinates", [[]])
    ring = rings[0] if rings else []
    if ring and isinstance(ring[0][0], list):
        ring = ring[0]
    gis_pts = [lonlat_to_local(p[0], p[1]) for p in ring]
gis_xs = [p[0] for p in gis_pts] if gis_pts else [0]
gis_ys = [p[1] for p in gis_pts] if gis_pts else [0]
gis_dists = [round(min(math.hypot(gx-wx, gy-wy) for wx, wy in wall_pts_2d), 3) for gx, gy in gis_pts[:-1]] if (gis_pts and wall_pts_2d) else []

# Same-facing coplanar z-fighting detector
zf_pairs = defaultdict(int)
zf_samples = []
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 800: continue
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i+1, len(recs)):
            b = recs[j]
            if a["n"].dot(b["n"]) < 0.995: continue
            if abs(a["d"] - b["d"]) > 0.003: continue
            if a["mat"] == b["mat"]: continue
            ox = min(a["bbox2"][1], b["bbox2"][1]) - max(a["bbox2"][0], b["bbox2"][0])
            oy = min(a["bbox2"][3], b["bbox2"][3]) - max(a["bbox2"][2], b["bbox2"][2])
            if ox > 0.02 and oy > 0.02 and ox * oy > 0.02:
                pair = f"{min(a['mat'], b['mat'])} <-> {max(a['mat'], b['mat'])}"
                zf_pairs[pair] += 1
                if len(zf_samples) < 30:
                    zf_samples.append({
                        "pair": pair, "objs": [a["obj"], b["obj"]],
                        "dist_mm": round(abs(a["d"] - b["d"])*1000, 3),
                        "area_m2": round(ox*oy, 3),
                        "center": [round(x, 2) for x in a["center"]]
                    })

# Blocked glass check
blocked_glass = []
for gf in glass_faces:
    if gf["area"] < 0.15: continue
    c = gf["center"]; n = gf["n"]
    for sign in (1.0, -1.0):
        hit, loc, norm, idx, obj, mat = sc.ray_cast(dg, c + n * (0.004 * sign), n * sign, distance=0.06)
        if hit and obj and obj.type == 'MESH':
            mnames = [m.name if m else "NONE" for m in obj.data.materials]
            hm = mnames[obj.data.polygons[idx].material_index] if idx < len(obj.data.polygons) and obj.data.polygons[idx].material_index < len(mnames) else "NONE"
            if not any(k in hm.lower() for k in ["glass", "glaz", "mullion", "frame", "cream", "bronze", "metal", "wood"]):
                blocked_glass.append({
                    "glass_obj": gf["obj"], "center": [round(x, 2) for x in c],
                    "hit_obj": obj.name, "hit_mat": hm, "dist_mm": round((loc - c).length * 1000, 1)
                })
                break

libs = [l.filepath for l in bpy.data.libraries]
imgs = [{"name": i.name, "filepath": i.filepath, "packed": bool(i.packed_file)} for i in bpy.data.images]
texts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

report = {
    "asset_path": BLEND_PATH,
    "asset_sha256": digest,
    "scene_name": sc.name,
    "collection_name": col.name if col else None,
    "objects_in_collection": len(col_objs),
    "objects_outside_collection": [o.name for o in all_objs if o not in col_objs],
    "cameras_in_asset": [o.name for o in col_objs if o.type == 'CAMERA'],
    "lights_in_asset": [o.name for o in col_objs if o.type == 'LIGHT'],
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "gis_local_x": [round(min(gis_xs), 3), round(max(gis_xs), 3)],
    "gis_local_y": [round(min(gis_ys), 3), round(max(gis_ys), 3)],
    "gis_max_dist_m": max(gis_dists) if gis_dists else None,
    "gis_mean_dist_m": round(sum(gis_dists)/len(gis_dists), 3) if gis_dists else None,
    "external_libraries": libs,
    "images": imgs,
    "texts": texts,
    "same_facing_zfighting_total": sum(zf_pairs.values()),
    "same_facing_zfighting_pairs": dict(sorted(zf_pairs.items(), key=lambda x: -x[1])),
    "zfighting_samples": zf_samples,
    "glass_checked": sum(1 for g in glass_faces if g["area"] >= 0.15),
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:20],
    "objects": obj_summary,
}
out_p = os.path.join(OUT_DIR, "geometry_audit.json")
with open(out_p, "w") as f:
    json.dump(report, f, indent=2)
print("PMU_AUDIT_DONE:", out_p)
print("SHA256:", digest)
print("BOUNDS:", report["bounds_min"], "to", report["bounds_max"])
print("GIS X:", report["gis_local_x"], "Y:", report["gis_local_y"], "max_d:", report["gis_max_dist_m"], "mean_d:", report["gis_mean_dist_m"])
print("ZF_TOTAL:", report["same_facing_zfighting_total"], "PAIRS:", json.dumps(report["same_facing_zfighting_pairs"], indent=2))
print("BLOCKED_GLASS:", report["blocked_glass_count"], "/", report["glass_checked"])
