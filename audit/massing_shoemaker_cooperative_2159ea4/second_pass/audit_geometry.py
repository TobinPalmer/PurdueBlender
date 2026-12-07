"""Automated portability, structure & true-2D coplanar Z-fighting audit for Shoemaker Cooperative."""
import bpy
import os
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector

BLEND_REL = os.path.join("modular", "buildings", "massing_shoemaker_cooperative_2159ea4.blend")
COL_NAME = "Asset_massing_shoemaker_cooperative_2159ea4"
ROOT_NAME = "AssetRoot_massing_shoemaker_cooperative_2159ea4"


def poly_clip_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-12:
            return p2
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(subj)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
    return abs(a) * 0.5


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def main():
    blend_abs = os.path.abspath(BLEND_REL)
    h = hashlib.sha256()
    with open(blend_abs, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    digest = h.hexdigest()

    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs = list(col.all_objects)

    # Collect all world-space triangles grouped by canonical plane (normal, d)
    planes = defaultdict(list)
    total_tris = 0
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.data
        me.calc_loop_triangles()
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            e1, e2 = v1 - v0, v2 - v0
            n = e1.cross(e2)
            area = 0.5 * n.length
            if area < 1e-5:
                continue
            total_tris += 1
            n.normalize()
            # Canonical orientation so opposite-facing coplanar faces land in same bucket
            sign = 1
            if n.x < -1e-4 or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < -1e-4):
                cn = -n
                sign = -1
            else:
                cn = n
            d = cn.dot(v0)
            key = (round(cn.x, 3), round(cn.y, 3), round(cn.z, 3), round(d, 3))
            mat_name = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            planes[key].append((o.name, mat_name, sign, v0, v1, v2, cn, d))

    # Check within each plane bucket for 2D polygon overlap > 1e-4 m2
    overlaps = []
    for key, tris in planes.items():
        if len(tris) < 2:
            continue
        cn = tris[0][6]
        up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        tx = cn.cross(up).normalized()
        ty = cn.cross(tx).normalized()
        proj = []
        for idx, (oname, mname, sgn, v0, v1, v2, _, d) in enumerate(tris):
            p2 = ensure_ccw([(v.dot(tx), v.dot(ty)) for v in (v0, v1, v2)])
            xs = [p[0] for p in p2]; ys = [p[1] for p in p2]
            proj.append((oname, mname, sgn, d, p2, min(xs), max(xs), min(ys), max(ys), (v0 + v1 + v2) / 3.0))

        n = len(proj)
        for i in range(n):
            oi, mi, si, di, pi, x0i, x1i, y0i, y1i, ci = proj[i]
            for j in range(i + 1, n):
                oj, mj, sj, dj, pj, x0j, x1j, y0j, y1j, cj = proj[j]
                if abs(di - dj) > 0.0025:
                    continue
                if x1i <= x0j + 1e-4 or x1j <= x0i + 1e-4 or y1i <= y0j + 1e-4 or y1j <= y0i + 1e-4:
                    continue
                inter = poly_clip_2d(pi, pj)
                ia = poly_area_2d(inter)
                if ia > 1e-4:
                    overlaps.append({
                        "area_m2": round(ia, 5),
                        "same_normal": (si == sj),
                        "obj_a": oi, "mat_a": mi,
                        "obj_b": oj, "mat_b": mj,
                        "center": [round(ci.x, 3), round(ci.y, 3), round(ci.z, 3)],
                        "normal": [round(cn.x, 3), round(cn.y, 3), round(cn.z, 3)],
                    })

    same_norm = [o for o in overlaps if o["same_normal"]]
    opp_norm = [o for o in overlaps if not o["same_normal"]]
    print(f"SHA256: {digest}")
    print(f"TOTAL TRIS: {total_tris}")
    print(f"COPLANAR OVERLAPS TOTAL: {len(overlaps)} (same_normal={len(same_norm)}, opp_normal={len(opp_norm)})")
    for o in sorted(overlaps, key=lambda x: -x["area_m2"])[:30]:
        print("  ", o)


if __name__ == "__main__":
    main()
