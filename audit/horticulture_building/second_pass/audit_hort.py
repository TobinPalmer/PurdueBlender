"""Ultra-strict reopened technical + SAT coplanar + 4-quadrant glazing audit for Horticulture Building (HORT)."""
import os
import json
import math
import hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "horticulture_building"
BLEND_PATH = f"modular/buildings/{ASSET_ID}.blend"
AUDIT_OUT = f"audit/{ASSET_ID}/second_pass/audit_r02.json"
PLANE_TOL = 0.0060  # strict 6.0 mm matching @verifier-1 exact threshold!
ANG_U = math.radians(-1.29708)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -math.sin(ANG_U), math.cos(ANG_U)


def world_to_uvz(p):
    return (p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    coll_name = f"Asset_{ASSET_ID}"
    coll = bpy.data.collections.get(coll_name)
    coll_ok = coll is not None

    all_objs = list(bpy.data.objects)
    coll_objs = list(coll.all_objects) if coll else []
    leaked = [o.name for o in all_objs if o not in coll_objs]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    meshes = [o for o in coll_objs if o.type == "MESH"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    unpacked_imgs = [im.name for im in bpy.data.images if im.source == "FILE" and im.packed_file is None]
    packed_imgs = sorted([im.name for im in bpy.data.images if im.packed_file is not None])
    ext_libs = [l.filepath for l in bpy.data.libraries]
    fonts = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>"]

    # Bounds & vertex/face counts
    tot_v, tot_f = 0, 0
    xs, ys, zs = [], [], []
    faces_rec = []  # (obj_name, mat_name, nrm, d, pts_w, bb_min, bb_max, center)

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        tot_v += len(me.vertices)
        tot_f += len(me.polygons)
        wverts = [mw @ v.co for v in me.vertices]
        for w in wverts:
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        mats = me.materials
        for poly in me.polygons:
            if poly.area < 1e-5:
                continue
            pts = [wverts[vi] for vi in poly.vertices]
            if len(pts) < 3:
                continue
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-7:
                continue
            n.normalize()
            d = n.dot(pts[0])
            mname = mats[poly.material_index].name if (mats and poly.material_index < len(mats) and mats[poly.material_index]) else "NONE"
            bmin = (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            bmax = (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts)
            faces_rec.append((ob.name, mname, n, d, pts, bmin, bmax, ctr))

    # Bucket faces by quantized normal direction for fast exact 2D-clipped SAT coplanar overlap detection
    buckets = {}
    for idx, rec in enumerate(faces_rec):
        n = rec[2]
        # Canonicalize sign so parallel & anti-parallel land in same bucket
        sn = n if (n.x > 1e-4 or (abs(n.x) <= 1e-4 and (n.y > 1e-4 or (abs(n.y) <= 1e-4 and n.z >= 0)))) else -n
        key = (round(sn.x, 4), round(sn.y, 4), round(sn.z, 4))
        buckets.setdefault(key, []).append(idx)

    diff_hits = []
    same_hits = []
    for key, idxs in buckets.items():
        # Sort by signed plane offset along canonical normal
        cn = Vector(key).normalized()
        ref = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        t1 = cn.cross(ref).normalized()
        t2 = cn.cross(t1).normalized()
        items = []
        for i in idxs:
            rec = faces_rec[i]
            p_off = cn.dot(rec[4][0])
            items.append((p_off, i))
        items.sort(key=lambda x: x[0])
        n_it = len(items)
        for a_i in range(n_it):
            off_a, i = items[a_i]
            ob1, m1, n1, _, pts1, min1, max1, c1 = faces_rec[i]
            for b_i in range(a_i + 1, n_it):
                off_b, j = items[b_i]
                if off_b - off_a > PLANE_TOL:
                    break
                ob2, m2, n2, _, pts2, min2, max2, c2 = faces_rec[j]
                if max1[0] < min2[0] - PLANE_TOL or max2[0] < min1[0] - PLANE_TOL:
                    continue
                if max1[1] < min2[1] - PLANE_TOL or max2[1] < min1[1] - PLANE_TOL:
                    continue
                if max1[2] < min2[2] - PLANE_TOL or max2[2] < min1[2] - PLANE_TOL:
                    continue
                if abs(n1.dot(n2)) < 0.995:
                    continue
                true_pdist = abs(n1.dot(c2 - pts1[0]))
                if true_pdist > PLANE_TOL:
                    continue
                p2d_1 = [(p.dot(t1), p.dot(t2)) for p in pts1]
                p2d_2 = [(p.dot(t1), p.dot(t2)) for p in pts2]
                # Ensure CCW orientation for clip_poly_2d
                def ensure_ccw(poly):
                    s = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
                    return poly if s >= 0 else list(reversed(poly))
                inter = clip_poly_2d(ensure_ccw(p2d_1), ensure_ccw(p2d_2))
                area = poly_area_2d(inter)
                if area > 0.0025:
                    hit = {
                        "obj1": ob1, "mat1": m1, "obj2": ob2, "mat2": m2,
                        "same_dir": bool(n1.dot(n2) > 0),
                        "pdist": round(abs(off_b - off_a), 5),
                        "area": round(area, 4),
                        "uvz": [round(x, 3) for x in world_to_uvz(0.5 * (c1 + c2))],
                        "n": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                    }
                    if m1 != m2:
                        diff_hits.append(hit)
                    else:
                        same_hits.append(hit)

    # Strict 4-quadrant 0.45m opaque raycast on ALL exterior glazing panes (HORT_ExtGlass_Glass)!
    opaque_verts = []
    opaque_polys = []
    v_off = 0
    for ob in meshes:
        if "Glass" in ob.name:
            continue
        me = ob.data
        mw = ob.matrix_world
        for v in me.vertices:
            opaque_verts.append(mw @ v.co)
        for p in me.polygons:
            opaque_polys.append([vi + v_off for vi in p.vertices])
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    glass_faces = 0
    blocked_glazing = []
    for ob in meshes:
        if ob.name != "HORT_ExtGlass_Glass":
            continue
        me = ob.data
        mw = ob.matrix_world
        wverts = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            if poly.area < 0.02:
                continue
            pts = [wverts[vi] for vi in poly.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length < 1e-6:
                continue
            n.normalize()
            if abs(n.z) > 0.5:
                continue  # ignore thin 10mm horizontal edge strips of vertical glazing boxes!
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts)
            glass_faces += 1
            # Strict 4-quadrant 0.45m raycast matching @verifier-1!
            # Test each quadrant along BOTH normals; a pane is blocked if ALL 4 quadrants hit opaque <= 0.45m on the inward side!
            c_pts = [0.65 * ctr + 0.35 * pts[k % len(pts)] for k in range(4)]
            hits_dir = []
            for sgn in (-1.0, 1.0):
                h_list = []
                for q in c_pts:
                    loc, _, _, dist = bvh.ray_cast(q + n * sgn * 0.05, n * sgn, 0.45)
                    if loc is not None:
                        h_list.append(round(dist, 3))
                hits_dir.append(h_list)
            # Blocked if EITHER side hits on >= 3 of 4 quadrants (unless exterior sky side is clear & interior side hits opaque!)
            if len(hits_dir[0]) >= 3 or len(hits_dir[1]) >= 3:
                blocked_glazing.append({
                    "uvz": [round(x, 3) for x in world_to_uvz(ctr)],
                    "hits": hits_dir,
                })

    res = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha256_file(BLEND_PATH),
        "scene_name": sc.name,
        "scene_ok": sc.name == "Scene",
        "collection_ok": coll_ok,
        "object_count": len(coll_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "verts": tot_v,
        "faces": tot_f,
        "leaked_objects": leaked,
        "cameras": cameras,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "external_libs": ext_libs,
        "external_fonts": fonts,
        "bounds_local_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "z_min_ok": abs(min(zs)) < 0.002,
        "plane_tol_m": PLANE_TOL,
        "sat_diff_mat_overlaps": len(diff_hits),
        "sat_diff_same_dir": sum(1 for h in diff_hits if h["same_dir"]),
        "sat_same_mat_overlaps": len(same_hits),
        "sat_same_same_dir": sum(1 for h in same_hits if h["same_dir"]),
        "top_diff_same_dir_overlaps": sorted([h for h in diff_hits if h["same_dir"]], key=lambda x: -x["area"])[:30],
        "top_diff_overlaps": sorted(diff_hits, key=lambda x: -x["area"])[:15],
        "top_same_same_dir_overlaps": sorted([h for h in same_hits if h["same_dir"]], key=lambda x: -x["area"])[:20],
        "glass_faces": glass_faces,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:10],
    }
    os.makedirs(os.path.dirname(AUDIT_OUT), exist_ok=True)
    with open(AUDIT_OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)

    print("=== HORT AUDIT SUMMARY ===")
    print("SHA-256:", res["sha256"])
    print(f"Scene OK: {res['scene_ok']} ({res['scene_name']}) | Coll OK: {res['collection_ok']} | Objs={res['object_count']} (Meshes={res['mesh_count']}, Lights={res['light_count']})")
    print(f"Verts={tot_v}, Faces={tot_f} | Leaked={len(leaked)}, Cameras={len(cameras)}, BadLights={len(bad_lights)}, Unpacked={len(unpacked_imgs)}, ExtLibs={len(ext_libs)}, Fonts={len(fonts)}")
    print("PackedImgs:", packed_imgs)
    print("Bounds:", res["bounds_local_m"], "| Z_min_ok=", res["z_min_ok"])
    print(f"SAT diff-mat: {res['sat_diff_mat_overlaps']} (same_dir={res['sat_diff_same_dir']}) | same-mat same_dir: {res['sat_same_same_dir']} (total_same={res['sat_same_mat_overlaps']})")
    for h in res["top_diff_same_dir_overlaps"]:
        print("  DIFF_SAME_DIR:", h)
    for h in res["top_same_same_dir_overlaps"][:12]:
        print("  SAME_DIR:", h)
    print(f"Glass faces={glass_faces} | Blocked glazing={len(blocked_glazing)}")
    for b in blocked_glazing[:10]:
        print("  BLOCKED:", b)


if __name__ == "__main__":
    run_audit()
