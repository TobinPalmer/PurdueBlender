"""Independent verifier geometry, GIS, portability, and clipping inspector for Purdue Armory (r04)."""
import os
import json
import math
import hashlib
import bpy
import bmesh
from collections import defaultdict, Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/armory.blend")
GIS_PATH = os.path.abspath("audit/armory/purdue_gis_feature_207.json")
OUT_JSON = os.path.abspath("audit/armory/second_pass/review_r04/geometry_inspection.json")
EXPECTED_COL = "Asset_armory"
PLACEMENT_ORIGIN = (-208.7750015258789, 68.34999656677246)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lonlat_to_local(lon, lat):
    wx = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    wy = (lat - 40.4274) * 111040.0
    return (wx - PLACEMENT_ORIGIN[0], wy - PLACEMENT_ORIGIN[1])


def get_world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def merc_to_local(mx, my):
    lon = (mx / 20037508.34) * 180.0
    lat = math.degrees(2.0 * math.atan(math.exp((my / 20037508.34) * math.pi)) - math.pi / 2.0)
    return lonlat_to_local(lon, lat)


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    gis_data = json.load(open(GIS_PATH))
    feats = gis_data.get("query_response", gis_data).get("features", [])
    gis_xy = []
    if feats:
        geom = feats[0].get("geometry", {})
        rings = geom.get("rings") or geom.get("coordinates")
        if rings:
            ring = rings[0]
            if abs(ring[0][0]) < 180 and abs(ring[0][1]) < 90:
                gis_xy = [lonlat_to_local(p[0], p[1]) for p in ring[:-1]]
            else:
                gis_xy = [merc_to_local(p[0], p[1]) for p in ring[:-1]]

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    mn, mx = get_world_bbox(objs)

    obj_info = {}
    total_verts = 0
    total_faces = 0
    all_ext_xy = []
    for o in objs:
        if o.type != "MESH":
            obj_info[o.name] = {"type": o.type, "location": [round(v, 4) for v in o.location]}
            continue
        bmn, bmx = get_world_bbox([o])
        mats = [m.name if m else None for m in o.data.materials]
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        if "Exterior" in o.name or "Shell" in o.name or "Brick" in o.name or len(objs) <= 10:
            for v in o.data.vertices:
                w = mw @ v.co
                all_ext_xy.append((w.x, w.y))
        obj_info[o.name] = {
            "type": o.type,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "bounds_min": [round(v, 4) for v in bmn],
            "bounds_max": [round(v, 4) for v in bmx],
            "size": [round(bmx[i] - bmn[i], 4) for i in range(3)],
            "materials": mats,
            "parent": o.parent.name if o.parent else None,
            "modifiers": [m.name for m in o.modifiers],
        }

    gis_errs = []
    if gis_xy and all_ext_xy:
        for idx, (gx, gy) in enumerate(gis_xy):
            d = min(math.hypot(wx - gx, wy - gy) for wx, wy in all_ext_xy)
            gis_errs.append({"vertex": idx, "gis_local_xy": [round(gx, 3), round(gy, 3)], "nearest_m": round(d, 4)})

    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]
    texts = [t.name for t in bpy.data.texts]

    # Coplanar same-normal z-fighting check across all meshes
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.08:
                continue
            verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, p.area, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    grid = defaultdict(list)
    for i, f in enumerate(faces):
        bb = f[6]
        x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
        y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
        z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 150:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    same_norm_pairs = Counter()
    diff_mat_zfight = []
    for idxs in grid.values():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for a in range(len(idxs)):
            i = idxs[a]; fi = faces[i]
            for b in range(a + 1, len(idxs)):
                j = idxs[b]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.002:
                    continue
                bi, bj = fi[6], fj[6]
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                ov = sorted([ox, oy, oz], reverse=True)
                if ov[0] > 0.05 and ov[1] > 0.05:
                    key = tuple(sorted([(fi[0], fi[2]), (fj[0], fj[2])]))
                    same_norm_pairs[f"{key[0][0]}:{key[0][1]} vs {key[1][0]}:{key[1][1]}"] += 1
                    if fi[2] != fj[2] and len(diff_mat_zfight) < 30:
                        diff_mat_zfight.append({
                            "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "overlap": [round(ov[0], 3), round(ov[1], 3)],
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    # Check glazing obstruction: find polygons with Glass/Glaz material and raycast against all non-glass faces
    non_glass_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass:
            del_f = []
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if "glass" in mname.lower() or "glaz" in mname.lower():
                    if f.calc_area() > 0.08:
                        glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
                    del_f.append(f)
            bmesh.ops.delete(bm_tmp, geom=del_f, context="FACES")
        # merge into non_glass_bm
        me_tmp = bpy.data.meshes.new("_tmp_ng")
        bm_tmp.to_mesh(me_tmp)
        bm_tmp.free()
        non_glass_bm.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)

    bvh_ng = BVHTree.FromBMesh(non_glass_bm)
    non_glass_bm.free()

    blocked_glazing = []
    for oname, fidx, c, n, area, mname in glass_polys:
        if abs(n.z) > 0.35:
            continue
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_ng.ray_cast(c + n * (sign * 0.03), n * sign, 0.35)
            if hit is not None:
                blocked_glazing.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4), "hit_loc": [round(v, 3) for v in hit],
                })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "all_collections": [c.name for c in bpy.data.collections],
        "scenes": [s.name for s in bpy.data.scenes],
        "object_count": len(objs),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_vertex_errors": gis_errs,
        "max_gis_error_m": max((e["nearest_m"] for e in gis_errs), default=None),
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "embedded_texts": texts,
        "same_normal_coplanar_pair_counts": dict(same_norm_pairs.most_common(30)),
        "diff_material_zfight_samples": diff_mat_zfight,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_sample": blocked_glazing[:30],
        "objects": obj_info,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(report, f, indent=2)
    print("Armory SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Bounds:", report["bounds_min"], "..", report["bounds_max"])
    print("Max GIS error:", report["max_gis_error_m"])
    print("Same-normal coplanar pairs:", sum(same_norm_pairs.values()), "Diff-mat samples:", len(diff_mat_zfight))
    print("Glazing checked:", len(glass_polys), "Blocked hits:", len(blocked_glazing))


if __name__ == "__main__":
    main()
