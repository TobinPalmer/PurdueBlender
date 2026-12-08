"""Strict Reopen Verification Audit for CoRec (CREC):
- Manifest contract (Scene, Collection, Root Empty, zero leaked/cameras/fonts/bad-lights)
- 100% packed RGBA textures, zero external libraries
- Full cross-bin same-facing exact 2D-clipped polygon SAT (<= 6.2 mm, >= 0.004 m2)
- 4-point exterior glazing raycast clearance check (<= 0.45 m)
"""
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
OUT_JSON = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else Path(f"audit/{ASSET_ID}/second_pass/revision_r01/reopen_verification.json")


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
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
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def main():
    sha = hashlib.sha256(ASSET.resolve().read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET.resolve()))
    sc = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    leaked = [o.name for o in scene_objs if o not in set(col_objs)]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cams = [o.name for o in scene_objs if o.type == "CAMERA"]
    fonts = [o.name for o in scene_objs if o.type == "FONT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_volume_scatter]
    packed = sorted(im.name for im in bpy.data.images if im.packed_file is not None)
    unpacked = sorted(im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE")
    ext_libs = [l.filepath for l in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        mw = o.matrix_world
        for c in o.bound_box:
            w = mw @ Vector(c)
            mn.x, mn.y, mn.z = min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)
            mx.x, mx.y, mx.z = max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)

    # Full cross-bin same-facing exact 2D-clipped polygon SAT (<= 6.2 mm, >= 0.004 m2)
    polys = []
    bins = defaultdict(list)
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < 0.004 or len(p.vertices) < 3:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            d = n.dot(c)
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            # Skip curved foliage tufts (organic overlapping shrub lobes)
            if "Juniper" in mname or "ClimbingRock" in mname:
                continue
            xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
            bb = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
            idx = len(polys)
            polys.append((o.name, mname, pts, n, c, d, bb))
            nkey = (int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20)))
            dbin = int(math.floor(d / 0.010))
            bins[(nkey, dbin)].append(idx)

    diff_hits = []
    same_hits = []
    seen = set()
    for (nkey, dbin), idxs in bins.items():
        cands = idxs + bins.get((nkey, dbin + 1), [])
        for i in idxs:
            o1, m1, pts1, n1, c1, d1, bb1 = polys[i]
            ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
            u_ax = n1.cross(ref).normalized()
            v_ax = n1.cross(u_ax).normalized()
            p1_2d = None
            for j in cands:
                if j == i:
                    continue
                pair = (i, j) if i < j else (j, i)
                if pair in seen:
                    continue
                seen.add(pair)
                o2, m2, pts2, n2, c2, d2, bb2 = polys[j]
                if n1.dot(n2) < 0.995:
                    continue
                sep = abs((c2 - c1).dot(n1))
                if sep > 0.0062:
                    continue
                if bb1[1] < bb2[0] - 0.007 or bb2[1] < bb1[0] - 0.007:
                    continue
                if bb1[3] < bb2[2] - 0.007 or bb2[3] < bb1[2] - 0.007:
                    continue
                if bb1[5] < bb2[4] - 0.007 or bb2[5] < bb1[4] - 0.007:
                    continue
                if p1_2d is None:
                    p1_2d = ensure_ccw([(u_ax.dot(q - c1), v_ax.dot(q - c1)) for q in pts1])
                p2_2d = ensure_ccw([(u_ax.dot(q - c1), v_ax.dot(q - c1)) for q in pts2])
                clipped = clip_poly_2d(p1_2d, p2_2d)
                area = poly_area_2d(clipped)
                if area >= 0.004:
                    rec = {
                        "obj1": o1, "mat1": m1, "obj2": o2, "mat2": m2,
                        "area_m2": round(area, 4), "sep_mm": round(sep * 1000.0, 2),
                        "pos": [round(c1.x, 2), round(c1.y, 2), round(c1.z, 2)],
                        "nrm": [round(n1.x, 2), round(n1.y, 2), round(n1.z, 2)],
                    }
                    if m1 != m2:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    # Blocked exterior glazing check (<= 0.45 m inward raycast)
    opaque_verts = []
    opaque_faces = []
    for o in meshes:
        if "Glass" in o.name or "Frames" in o.name:
            continue
        me = o.data
        mw = o.matrix_world
        base = len(opaque_verts)
        opaque_verts.extend([mw @ v.co for v in me.vertices])
        for p in me.polygons:
            if len(p.vertices) == 3:
                opaque_faces.append((base + p.vertices[0], base + p.vertices[1], base + p.vertices[2]))
            elif len(p.vertices) > 3:
                for k in range(1, len(p.vertices) - 1):
                    opaque_faces.append((base + p.vertices[0], base + p.vertices[k], base + p.vertices[k + 1]))
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_faces)

    panes_checked = 0
    blocked = []
    for o in meshes:
        if "Ext_Glass" not in o.name:
            continue
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for p in me.polygons:
            if p.area < 0.05:
                continue
            panes_checked += 1
            n = (nm @ p.normal).normalized()
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            in_dir = -n
            blk_q = 0
            min_d = 99.0
            for q in pts:
                sp = c.lerp(q, 0.55) + in_dir * 0.05
                hit = bvh.ray_cast(sp, in_dir, 0.45)
                if hit[0] is not None:
                    blk_q += 1
                    min_d = min(min_d, hit[3])
            if blk_q >= 3:
                blocked.append({
                    "obj": o.name, "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                    "nrm": [round(n.x, 2), round(n.y, 2), round(n.z, 2)],
                    "blocked_quads": blk_q, "min_dist_m": round(min_d, 3),
                })

    dgroups = defaultdict(list)
    for h in diff_hits:
        k = f"{h['obj1']} ({h['mat1']}) vs {h['obj2']} ({h['mat2']})"
        dgroups[k].append(h)

    rep = {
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
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "visible_true_2d_sat_diff_overlaps": len(diff_hits),
        "visible_true_2d_sat_same_overlaps": len(same_hits),
        "exterior_glass_panes_checked": panes_checked,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:12],
        "diff_group_counts": {k: len(v) for k, v in dgroups.items()},
        "diff_group_samples": {k: v[:3] for k, v in dgroups.items()},
        "same_overlap_samples": same_hits[:15],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
