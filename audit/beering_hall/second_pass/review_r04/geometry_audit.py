import bpy, bmesh, os, sys, json, math, hashlib
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/beering_hall.blend"
GIS_PATH = "research/second_pass/buildings/beering_hall/sources/purdue_footprint.json"
OUT_DIR = "audit/beering_hall/second_pass/review_r04"
os.makedirs(OUT_DIR, exist_ok=True)

ORIGIN_X = -201.3499984741211
ORIGIN_Y = -206.14999389648438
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
col = bpy.data.collections.get("Asset_beering_hall")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
obj_info = []
total_verts = 0
total_faces = 0
mat_usage = defaultdict(int)

for o in col_objs:
    info = {
        "name": o.name,
        "type": o.type,
        "parent": o.parent.name if o.parent else None,
        "loc": [round(x, 4) for x in o.location],
        "rot_deg": [round(math.degrees(x), 3) for x in o.rotation_euler],
        "scale": [round(x, 4) for x in o.scale],
    }
    if o.type == 'MESH':
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        omn = Vector((1e9, 1e9, 1e9)); omx = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            omn = Vector(map(min, omn, w))
            omx = Vector(map(max, omx, w))
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
        info["verts"] = len(me.vertices)
        info["faces"] = len(me.polygons)
        info["bounds_min"] = [round(x, 3) for x in omn]
        info["bounds_max"] = [round(x, 3) for x in omx]
        mats = [m.name if m else None for m in o.data.materials]
        info["materials"] = mats
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else None
            mat_usage[str(mname)] += 1
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        oe.to_mesh_clear()
    obj_info.append(info)

# Check materials
mats_info = {}
for m in bpy.data.materials:
    mi = {"use_nodes": m.use_nodes}
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                bc = n.inputs.get('Base Color')
                em = n.inputs.get('Emission Color')
                es = n.inputs.get('Emission Strength')
                tr = n.inputs.get('Transmission Weight') or n.inputs.get('Transmission')
                al = n.inputs.get('Alpha')
                ro = n.inputs.get('Roughness')
                me_in = n.inputs.get('Metallic')
                mi["base_color"] = [round(c, 3) for c in bc.default_value[:4]] if bc and not bc.is_linked else "LINKED"
                mi["roughness"] = round(ro.default_value, 3) if ro and not ro.is_linked else "LINKED"
                mi["metallic"] = round(me_in.default_value, 3) if me_in and not me_in.is_linked else "LINKED"
                mi["emission_strength"] = round(es.default_value, 3) if es and not es.is_linked else "LINKED"
                mi["transmission"] = round(tr.default_value, 3) if tr and not tr.is_linked else "LINKED"
                mi["alpha"] = round(al.default_value, 3) if al and not al.is_linked else "LINKED"
    mats_info[m.name] = mi

# Portability check
libs = [l.filepath for l in bpy.data.libraries]
imgs = [{"name": i.name, "filepath": i.filepath, "packed": bool(i.packed_file)} for i in bpy.data.images]
texts = [{"name": t.name, "use_module": t.use_module} for t in bpy.data.texts]

# GIS footprint comparison
gis = json.load(open(GIS_PATH))
rings = gis["features"][0]["geometry"]["rings"][0]
gis_pts = [lonlat_to_local(lon, lat) for lon, lat in rings]
gis_xs = [p[0] for p in gis_pts]
gis_ys = [p[1] for p in gis_pts]

# Measure structural exterior wall envelope at Z in [0.5, 4.0]
wall_pts_2d = []
for o in col_objs:
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    for v in me.vertices:
        w = oe.matrix_world @ v.co
        if 0.5 <= w.z <= 4.0:
            wall_pts_2d.append((w.x, w.y))
    oe.to_mesh_clear()

# Compute nearest distance from each GIS vertex to any model ground-floor vertex
def pt_seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx*dx + dy*dy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax)*dx + (py - ay)*dy) / l2))
    return math.hypot(px - (ax + t*dx), py - (ay + t*dy))

gis_to_model = []
for gx, gy in gis_pts[:-1]:
    dmin = min(math.hypot(gx - wx, gy - wy) for wx, wy in wall_pts_2d) if wall_pts_2d else 999.0
    gis_to_model.append(round(dmin, 3))

# Coplanar face overlap / z-fighting detector
# Collect axis-aligned and general planar quads/tris by normal bucket & plane distance
plane_buckets = defaultdict(list)
glass_faces = []
for o in col_objs:
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mat_names = [m.name if m else "NONE" for m in o.data.materials]
    mw = oe.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    for poly in me.polygons:
        if poly.area < 0.005: continue
        verts = [mw @ me.vertices[vi].co for vi in poly.vertices]
        n = (nmat @ poly.normal).normalized()
        # canonical normal orientation
        cn = n.copy()
        if (cn.x < -1e-4) or (abs(cn.x) <= 1e-4 and cn.y < -1e-4) or (abs(cn.x) <= 1e-4 and abs(cn.y) <= 1e-4 and cn.z < -1e-4):
            cn = -cn
        d = cn.dot(verts[0])
        mname = mat_names[poly.material_index] if poly.material_index < len(mat_names) else "NONE"
        # Compute 2D tangent basis
        up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        u = cn.cross(up).normalized()
        v = cn.cross(u).normalized()
        us = [p.dot(u) for p in verts]
        vs = [p.dot(v) for p in verts]
        bbox2 = (min(us), max(us), min(vs), max(vs))
        center = sum(verts, Vector((0,0,0))) / len(verts)
        rec = {
            "obj": o.name, "mat": mname, "n": n, "cn": cn, "d": d,
            "bbox2": bbox2, "area": poly.area, "center": center
        }
        key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 200))  # 5mm buckets
        plane_buckets[key].append(rec)
        if "glass" in mname.lower() or "glaz" in mname.lower():
            glass_faces.append(rec)
    oe.to_mesh_clear()

coplanar_overlaps = []
overlap_pairs = defaultdict(int)
for key, recs in plane_buckets.items():
    if len(recs) < 2 or len(recs) > 800:
        continue
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i+1, len(recs)):
            b = recs[j]
            if abs(a["d"] - b["d"]) > 0.0025:
                continue
            if a["n"].dot(b["n"]) < 0.99:
                # opposite normals on same plane -> back-to-back zero thickness
                pass
            # Check 2D bbox overlap
            ox = min(a["bbox2"][1], b["bbox2"][1]) - max(a["bbox2"][0], b["bbox2"][0])
            oy = min(a["bbox2"][3], b["bbox2"][3]) - max(a["bbox2"][2], b["bbox2"][2])
            if ox > 0.02 and oy > 0.02:
                oa = ox * oy
                if oa > 0.02 and a["mat"] != b["mat"]:
                    pair = tuple(sorted([a["mat"], b["mat"]]))
                    overlap_pairs[f"{pair[0]} <-> {pair[1]}"] += 1
                    if len(coplanar_overlaps) < 40:
                        coplanar_overlaps.append({
                            "mats": list(pair),
                            "objs": [a["obj"], b["obj"]],
                            "plane_dist_mm": round(abs(a["d"] - b["d"]) * 1000, 3),
                            "same_facing": bool(a["n"].dot(b["n"]) > 0.5),
                            "overlap_approx_m2": round(oa, 3),
                            "center": [round(x, 2) for x in a["center"]]
                        })

# Check exterior glass pane blockage via BVH / raycast against solid non-glass geometry
# Build a temporary combined non-glass mesh or use scene raycast (with glass faces ignored by checking hit mat)
# Simpler: check if any non-glass face sits within 0.06m behind/in front of glass face center along normal
blocked_glass = []
for gf in glass_faces:
    if gf["area"] < 0.15:
        continue
    c = gf["center"]
    n = gf["n"]
    # raycast both directions up to 0.08m
    for sign in (1.0, -1.0):
        hit, loc, norm, idx, obj, mat = sc.ray_cast(dg, c + n * (0.004 * sign), n * sign, distance=0.06)
        if hit and obj and obj.type == 'MESH':
            mnames = [m.name if m else "NONE" for m in obj.data.materials]
            hm = mnames[obj.data.polygons[idx].material_index] if idx < len(obj.data.polygons) and obj.data.polygons[idx].material_index < len(mnames) else "NONE"
            if "glass" not in hm.lower() and "glaz" not in hm.lower() and "mullion" not in hm.lower() and "frame" not in hm.lower() and "bronze" not in hm.lower() and "dark_metal" not in hm.lower():
                blocked_glass.append({
                    "glass_obj": gf["obj"], "glass_center": [round(x, 2) for x in c],
                    "hit_obj": obj.name, "hit_mat": hm, "dist_mm": round((loc - c).length * 1000, 1)
                })
                break

report = {
    "asset_path": BLEND_PATH,
    "asset_sha256": digest,
    "scene_name": sc.name,
    "expected_collection_exists": col is not None,
    "collection_name": col.name if col else None,
    "total_objects_in_file": len(all_objs),
    "objects_in_collection": len(col_objs),
    "objects_outside_collection": [o.name for o in all_objs if o not in col_objs],
    "cameras_in_asset": [o.name for o in all_objs if o.type == 'CAMERA'],
    "lights_in_asset": [o.name for o in all_objs if o.type == 'LIGHT'],
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "gis_local_bounds_x": [round(min(gis_xs), 3), round(max(gis_xs), 3)],
    "gis_local_bounds_y": [round(min(gis_ys), 3), round(max(gis_ys), 3)],
    "gis_vertex_to_model_dist_max_m": max(gis_to_model) if gis_to_model else None,
    "gis_vertex_to_model_dist_mean_m": round(sum(gis_to_model)/len(gis_to_model), 3) if gis_to_model else None,
    "gis_vertex_dists_over_0_5m": [d for d in gis_to_model if d > 0.5],
    "external_libraries": libs,
    "images": imgs,
    "texts": texts,
    "material_count": len(mats_info),
    "materials": mats_info,
    "material_face_counts": dict(sorted(mat_usage.items(), key=lambda x: -x[1])),
    "coplanar_diff_mat_overlap_pairs": dict(sorted(overlap_pairs.items(), key=lambda x: -x[1])),
    "coplanar_overlap_samples": coplanar_overlaps[:25],
    "glass_faces_checked": sum(1 for g in glass_faces if g["area"] >= 0.15),
    "blocked_glass_count": len(blocked_glass),
    "blocked_glass_samples": blocked_glass[:20],
    "objects": obj_info,
}

out_json = os.path.join(OUT_DIR, "geometry_audit.json")
with open(out_json, "w") as f:
    json.dump(report, f, indent=2)
print("AUDIT_WRITTEN:", out_json)
print("SHA256:", digest)
print("BOUNDS:", report["bounds_min"], "to", report["bounds_max"], "size:", report["size_m"])
print("GIS X:", report["gis_local_bounds_x"], "Y:", report["gis_local_bounds_y"], "max_d:", report["gis_vertex_to_model_dist_max_m"], "mean_d:", report["gis_vertex_to_model_dist_mean_m"])
print("COPLANAR_PAIRS:", json.dumps(report["coplanar_diff_mat_overlap_pairs"], indent=2))
print("BLOCKED_GLASS:", report["blocked_glass_count"], "/", report["glass_faces_checked"])
