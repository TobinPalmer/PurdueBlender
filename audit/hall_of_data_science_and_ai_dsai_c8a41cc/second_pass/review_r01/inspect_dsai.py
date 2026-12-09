"""Independent verifier geometry, GIS, portability, and clipping inspector for DSAI (r01)."""
import os
import json
import math
import hashlib
import bpy
import bmesh
from collections import defaultdict, Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend")
GIS_PATH = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/sources/purdue_arcgis_FID196.json")
OUT_JSON = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r01/geometry_inspection.json")
EXPECTED_COL = "Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lonlat_to_campus(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return (x, y)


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


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    gis_data = json.load(open(GIS_PATH))
    feats = gis_data.get("features", [])
    gis_xy = []
    if feats:
        ring = feats[0]["geometry"]["rings"][0]
        if abs(ring[0][0]) < 180 and abs(ring[0][1]) < 90:
            gis_xy = [lonlat_to_campus(p[0], p[1]) for p in ring[:-1]]

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    wall_xy = []
    obj_summary = []
    for o in objs:
        if o.type != "MESH":
            obj_summary.append({"name": o.name, "type": o.type})
            continue
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        bmn, bmx = get_world_bbox([o])
        obj_summary.append({
            "name": o.name, "verts": len(o.data.vertices), "faces": len(o.data.polygons),
            "bmin": [round(v, 3) for v in bmn], "bmax": [round(v, 3) for v in bmx],
        })
        if any(k in o.name.lower() for k in ("wall", "brick", "pier", "plinth", "porte", "ext")):
            for v in o.data.vertices:
                w = mw @ v.co
                if w.z <= 13.0:
                    wall_xy.append((w.x, w.y))

    gis_errs = []
    if gis_xy and wall_xy:
        for idx, (gx, gy) in enumerate(gis_xy):
            d = min(math.hypot(wx - gx, wy - gy) for wx, wy in wall_xy)
            gis_errs.append({"vertex": idx, "gis_xy": [round(gx, 3), round(gy, 3)], "nearest_m": round(d, 4)})

    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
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

    # Check exterior glazing obstruction (raycast through exterior window glass faces)
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        is_wall_or_slab = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass and ("win" in o.name.lower() or "glass" in o.name.lower() or "glaz" in o.name.lower() or "ext" in o.name.lower()):
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_wall_or_slab and not ("glass" in o.name.lower() or "railing" in o.name.lower()):
            del_f = [f for f in bm_tmp.faces if "glass" in (mats[f.material_index] if f.material_index < len(mats) else "").lower()]
            if del_f:
                bmesh.ops.delete(bm_tmp, geom=del_f, context="FACES")
            me_tmp = bpy.data.meshes.new("_tmp_w")
            bm_tmp.to_mesh(me_tmp)
            ext_wall_bm.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        bm_tmp.free()

    bvh_w = BVHTree.FromBMesh(ext_wall_bm)
    ext_wall_bm.free()

    blocked = []
    for oname, fidx, c, n, area, mname in glass_polys:
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.30)
            if hit is not None:
                blocked.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4), "hit_loc": [round(v, 3) for v in hit],
                })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_vertex_count": len(gis_errs),
        "max_gis_error_m": max((e["nearest_m"] for e in gis_errs), default=None),
        "gis_errs_over_02m": [e for e in gis_errs if e["nearest_m"] > 0.2],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "embedded_texts": texts,
        "same_normal_coplanar_total": sum(same_norm_pairs.values()),
        "same_normal_coplanar_top": dict(same_norm_pairs.most_common(25)),
        "diff_material_zfight_samples": diff_mat_zfight,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:25],
        "objects": obj_summary,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(report, f, indent=2)
    print("DSAI SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"])
    print("Max GIS error:", report["max_gis_error_m"], "Over 0.2m:", len(report["gis_errs_over_02m"]))
    print("Packed imgs:", len(packed_images), "Unpacked:", len(unpacked_images))
    print("Same-normal coplanar pairs:", report["same_normal_coplanar_total"], "Diff-mat samples:", len(diff_mat_zfight))
    print("Glazing checked:", len(glass_polys), "Blocked hits:", len(blocked))


if __name__ == "__main__":
    main()
