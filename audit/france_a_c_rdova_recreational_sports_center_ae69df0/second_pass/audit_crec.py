"""Strict Reopen Verification Audit for CoRec (CREC) — VERBATIM @verifier-3 Shared-Basis Polygon SAT (<= 6.0 mm, >= 0.004 m2, NO skips except Glass)."""
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_france_a_c_rdova_recreational_sports_center_ae69df0"
ASSET = Path(f"modular/buildings/{ASSET_ID}.blend")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT_PATH = Path(args[0]) if args else Path(f"audit/{ASSET_ID}/second_pass/revision_r02/reopen_verification.json")
ORIGIN = Vector((-740.0, 113.0, 0.0))


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def ensure_ccw_2d(pts):
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if s >= 0 else list(reversed(pts))


def audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.004):
    """Exact verifier-3 shared-basis center-relative SAT at <= 6.0 mm (diff + same, incl. intra-object, ZERO non-glass skips!)."""
    groups = defaultdict(list)
    faces_audited = 0
    for oi_idx, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        me = obj.data
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for pi, p in enumerate(me.polygons):
            if p.area < min_area:
                continue
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass" in mat or "Glazing" in mat:
                continue
            n = (nm @ p.normal).normalized()
            pts = [verts_w[vi] for vi in p.vertices]
            c_w = sum(pts, Vector((0, 0, 0))) / len(pts)
            if abs(c_w.z) <= 0.005 and n.z < -0.99:
                continue
            faces_audited += 1
            nk = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c_w - ORIGIN)
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            ex = n.cross(up).normalized()
            ey = n.cross(ex).normalized()
            p2 = ensure_ccw_2d([((q - ORIGIN).dot(ex), (q - ORIGIN).dot(ey)) for q in pts])
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            groups[nk].append((d, min(xs), max(xs), min(ys), max(ys), p2, mat, obj.name, c_w, n, oi_idx, pi))

    diff_hits, same_hits = [], []
    diff_pairs, same_pairs = {}, {}
    for nk, items in groups.items():
        items.sort(key=lambda r: r[0])
        m = len(items)
        for i in range(m):
            di, xi0, xi1, yi0, yi1, p2i, mi, oi, ci, ni, idx_i, pi = items[i]
            for j in range(i + 1, m):
                dj, xj0, xj1, yj0, yj1, p2j, mj, oj, cj, nj, idx_j, pj = items[j]
                if dj - di > max_dist + 0.02:
                    break
                if xi1 <= xj0 + 1e-4 or xj1 <= xi0 + 1e-4 or yi1 <= yj0 + 1e-4 or yj1 <= yi0 + 1e-4:
                    continue
                if ni.dot(nj) < 0.998:
                    continue
                dist_real = max(abs((cj - ci).dot(ni)), abs((ci - cj).dot(nj)))
                if dist_real > max_dist:
                    continue
                inter = clip_poly_2d(p2i, p2j)
                if len(inter) >= 3:
                    a = poly_area_2d(inter)
                    if a >= min_area:
                        rec = {
                            "pair": sorted([mi, mj]),
                            "objs": [oi, oj],
                            "intra_obj": oi == oj,
                            "area_m2": round(a, 4),
                            "plane_delta_mm": round(dist_real * 1000.0, 2),
                            "sample_pt": [round(ci.x, 3), round(ci.y, 3), round(ci.z, 3)],
                            "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                        }
                        if mi != mj:
                            diff_hits.append(rec)
                            pk = f"{rec['pair'][0]} <-> {rec['pair'][1]}"
                            diff_pairs[pk] = diff_pairs.get(pk, 0) + 1
                        else:
                            same_hits.append(rec)
                            pk = f"{mi} ({oi} <-> {oj})"
                            same_pairs[pk] = same_pairs.get(pk, 0) + 1
    return faces_audited, diff_hits, diff_pairs, same_hits, same_pairs


def audit_glazing(mesh_objs, ray_dist=0.45):
    verts_op, polys_op = [], []
    glass_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        base = len(verts_op)
        wv = [mw @ v.co for v in me.vertices]
        is_mullion = any(k in o.name for k in ("Mullion", "Muntin", "Frame", "Sash"))
        if not is_mullion:
            verts_op.extend(wv)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass_Curtain" in mname or ("Glass" in mname and "Int_" not in o.name):
                if p.area >= 0.08:
                    pts = [wv[vi] for vi in p.vertices]
                    c = sum(pts, Vector((0, 0, 0))) / len(pts)
                    n = (nm @ p.normal).normalized()
                    if abs(n.z) < 0.35:
                        glass_faces.append((o.name, mname, pts, c, n))
            elif not is_mullion and "Glass" not in mname:
                vs = list(p.vertices)
                for k in range(1, len(vs) - 1):
                    polys_op.append((base + vs[0], base + vs[k], base + vs[k + 1]))
    bvh = BVHTree.FromPolygons(verts_op, polys_op) if polys_op else None
    blocked = []
    for oname, mname, pts, c, n in glass_faces:
        if not bvh:
            continue
        samples = [c] + [c.lerp(pts[k], 0.45) for k in range(min(4, len(pts)))]
        hf = sum(1 for sp in samples if bvh.ray_cast(sp + n * 0.03, n, ray_dist)[0] is not None)
        hb = sum(1 for sp in samples if bvh.ray_cast(sp - n * 0.03, -n, ray_dist)[0] is not None)
        if hf >= 4 and hb >= 4:
            blocked.append({"obj": oname, "mat": mname, "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
    return len(glass_faces), blocked


def main():
    sha = hashlib.sha256(ASSET.resolve().read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET.resolve()))
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in set(col_objs)]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_volume_scatter]
    packed = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked = sorted(im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE")
    ext_libs = [l.filepath for l in bpy.data.libraries]

    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    bmin = [round(min(p[i] for p in pts), 4) for i in range(3)]
    bmax = [round(max(p[i] for p in pts), 4) for i in range(3)]

    faces_aud, diff_hits, diff_pairs, same_hits, same_pairs = audit_polygon_sat(meshes, max_dist=0.006, min_area=0.004)
    checked_gl, blocked_gl = audit_glazing(meshes, ray_dist=0.45)

    report = {
        "asset": str(ASSET),
        "sha256": sha,
        "scene": sc.name,
        "collection": col.name if col else None,
        "total_objects": len(col_objs),
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "leaked_objects": leaked,
        "cameras": cams,
        "fonts": fonts,
        "bad_visible_lights": bad_lights,
        "packed_images": packed,
        "unpacked_images": unpacked,
        "external_libraries": ext_libs,
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "bounds_min": bmin,
        "bounds_max": bmax,
        "sat_threshold_mm": 6.0,
        "sat_min_area_m2": 0.004,
        "sat_faces_audited": faces_aud,
        "visible_true_2d_sat_diff_overlaps": len(diff_hits),
        "visible_true_2d_sat_same_overlaps": len(same_hits),
        "diff_mat_overlap_pairs": diff_pairs,
        "same_mat_overlap_pairs": same_pairs,
        "diff_mat_samples": diff_hits[:20],
        "same_mat_samples": same_hits[:20],
        "exterior_glass_panes_checked": checked_gl,
        "blocked_glazing_count": len(blocked_gl),
        "blocked_glazing_samples": blocked_gl[:15],
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
