import bpy, math, os, json, time
from mathutils import Vector
SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)
def world_to_uv(pt):
    dx = pt.x - SW_X; dy = pt.y - SW_Y
    return dx*COS_T + dy*SIN_T, -dx*SIN_T + dy*COS_T
# ---------------------------------------------------------------------------
# 2D Sutherland-Hodgman Triangle Clipping for Exact Coplanar Overlap Area
# ---------------------------------------------------------------------------
def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def ensure_ccw(tri):
    (x1, y1), (x2, y2), (x3, y3) = tri
    cross = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)
    if cross < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)

def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        inp = out
        out = []
        sx, sy = inp[-1]
        s_in = (ex * (sy - ay) - ey * (sx - ax)) >= -1e-9
        for px, py in inp:
            p_in = (ex * (py - ay) - ey * (px - ax)) >= -1e-9
            if p_in:
                if not s_in:
                    # intersection: A + t*E = S + u*D => t = ((S - A) x D) / (E x D)
                    dx, dy = px - sx, py - sy
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-12:
                        t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                        out.append((ax + t * ex, ay + t * ey))
                out.append((px, py))
            elif s_in:
                dx, dy = px - sx, py - sy
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-12:
                    t = ((sx - ax) * dy - (sy - ay) * dx) / denom
                    out.append((ax + t * ex, ay + t * ey))
            sx, sy, s_in = px, py, p_in
    return out

def tri_overlap_area_2d(t1, t2):
    # Quick 2D AABB reject
    minx1 = min(t1[0][0], t1[1][0], t1[2][0])
    maxx1 = max(t1[0][0], t1[1][0], t1[2][0])
    minx2 = min(t2[0][0], t2[1][0], t2[2][0])
    maxx2 = max(t2[0][0], t2[1][0], t2[2][0])
    if maxx1 <= minx2 + 1e-6 or maxx2 <= minx1 + 1e-6:
        return 0.0
    miny1 = min(t1[0][1], t1[1][1], t1[2][1])
    maxy1 = max(t1[0][1], t1[1][1], t1[2][1])
    miny2 = min(t2[0][1], t2[1][1], t2[2][1])
    maxy2 = max(t2[0][1], t2[1][1], t2[2][1])
    if maxy1 <= miny2 + 1e-6 or maxy2 <= miny1 + 1e-6:
        return 0.0
    clipped = clip_poly_2d(ensure_ccw(t1), ensure_ccw(t2))
    return poly_area_2d(clipped)

# Self-test clipping math
assert abs(tri_overlap_area_2d([(0,0),(1,0),(0,1)], [(1,0),(2,0),(1,1)])) < 1e-9, "Adjacent tris must have 0 overlap"
assert abs(tri_overlap_area_2d([(0,0),(2,0),(0,2)], [(0,0),(1,0),(0,1)]) - 0.5) < 1e-6, "Contained tri area mismatch"
assert abs(tri_overlap_area_2d([(0,0),(1,0),(1,1)], [(0,1),(1,1),(1,2)])) < 1e-9, "Edge-sharing tris must have 0 overlap"

def tangent_basis(n):
    if abs(n.z) < 0.9:
        u = Vector((-n.y, n.x, 0.0)).normalized()
    else:
        u = Vector((1.0, 0.0, 0.0))
        u = (u - n * u.dot(n)).normalized()
    v = n.cross(u).normalized()
    return u, v
import sys
_SNAP_AXES = None
def _snap_normal(n):
    """Snap a unit normal to the exact building-frame axis direction (rotated by THETA) when within ~1.8 deg;
    makes plane-distance bucketing exact for axis-aligned faces (rep-normal tilt would otherwise hide pairs)."""
    global _SNAP_AXES
    if _SNAP_AXES is None:
        _SNAP_AXES = []
        import math as _m
        from mathutils import Vector as _V
        c, s = _m.cos(_m.radians(0.3147)), _m.sin(_m.radians(0.3147))
        for ax, ay, az in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            _SNAP_AXES.append(_V((c * ax - s * ay, s * ax + c * ay, az)))
    for a in _SNAP_AXES:
        if a.dot(n) > 0.9995:
            return a
    return n

def run_sat(blend_path=None, max_samples=200, verbose=True):
    """Port of verifier-1's zero-margin same-facing coplanar overlap SAT (<=6.5mm)."""
    if blend_path:
        bpy.ops.wm.open_mainfile(filepath=blend_path)
    deps = bpy.context.evaluated_depsgraph_get()
    tris = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        mw = o.matrix_world
        mats = [m.name if m else "<None>" for m in o.data.materials]
        wverts = [mw @ v.co for v in me.vertices]
        me.calc_loop_triangles()
        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "<None>"
            v0 = wverts[lt.vertices[0]]; v1 = wverts[lt.vertices[1]]; v2 = wverts[lt.vertices[2]]
            cr = (v1 - v0).cross(v2 - v0)
            area = 0.5 * cr.length
            if area < 1e-7:
                continue
            n = cr.normalized()
            tris.append((o.name, mname, n, v0, v1, v2, (v0 + v1 + v2) / 3.0, area))
        eo.to_mesh_clear()
    clusters = []
    for idx, tr in enumerate(tris):
        n = tr[2]
        for cl in clusters:
            if cl[0].dot(n) > 0.9995:
                cl[1].append(idx); break
        else:
            clusters.append([_snap_normal(n), [idx]])
    counts = {}
    samples = []
    for rep_n, idxs in clusters:
        if len(idxs) < 2:
            continue
        tu, tv = tangent_basis(rep_n)
        items = []
        for idx in idxs:
            obj, mat, n, v0, v1, v2, c, area = tris[idx]
            d = rep_n.dot(c)
            p0 = (tu.dot(v0), tv.dot(v0)); p1 = (tu.dot(v1), tv.dot(v1)); p2 = (tu.dot(v2), tv.dot(v2))
            items.append((d, idx, obj, mat, (p0, p1, p2),
                          min(p0[0], p1[0], p2[0]), max(p0[0], p1[0], p2[0]),
                          min(p0[1], p1[1], p2[1]), max(p0[1], p1[1], p2[1])))
        items.sort(key=lambda x: x[0])
        N = len(items)
        for i in range(N):
            di, idxi, obji, mati, ti2d, minui, maxui, minvi, maxvi = items[i]
            for j in range(i + 1, N):
                dj, idxj, objj, matj, tj2d, minuj, maxuj, minvj, maxvj = items[j]
                sep = dj - di
                if sep > 0.006:
                    break
                if maxui <= minuj + 1e-5 or maxuj <= minui + 1e-5:
                    continue
                if maxvi <= minvj + 1e-5 or maxvj <= minvi + 1e-5:
                    continue
                ni = tris[idxi][2]; ci = tris[idxi][6]
                mv = max(abs(ni.dot(tris[idxj][k] - ci)) for k in (3, 4, 5))
                if mv > 0.0065:
                    continue
                ov = tri_overlap_area_2d(ti2d, tj2d)
                if ov > 1e-5:
                    cat = "diff_mat" if mati != matj else ("cross_obj_same_mat" if obji != objj else "same_obj_same_mat")
                    counts[cat + "_6mm"] = counts.get(cat + "_6mm", 0) + 1
                    if sep <= 0.004 and mv <= 0.0045:
                        counts[cat + "_4mm"] = counts.get(cat + "_4mm", 0) + 1
                    if len(samples) < max_samples:
                        u_, v_ = world_to_uv(ci)
                        samples.append((cat, obji, mati, objj, matj, round(sep*1000,2), round(ov*1e4,2),
                                        round(u_,3), round(v_,3), round(ci.z,3), tuple(round(x,2) for x in rep_n),
                                        [tuple(round(c,3) for c in (*world_to_uv(tris[idxi][k]), tris[idxi][k].z)) for k in (3,4,5)],
                                        [tuple(round(c,3) for c in (*world_to_uv(tris[idxj][k]), tris[idxj][k].z)) for k in (3,4,5)]))
    return counts, samples, len(tris)

if __name__ == "__main__":
    blend = os.environ.get("BLEND", "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend")
    t0 = time.time()
    counts, samples, nt = run_sat(blend)
    print("SAT_TRIS", nt, "SAT_COUNTS", counts, "secs", round(time.time()-t0,1))
    # compress samples by (cat,obj1,mat1,obj2,mat2,z,normal)
    grp = {}
    for s in samples:
        k = (s[0], s[1], s[2], s[3], s[4], s[9], s[10])
        grp.setdefault(k, []).append(s)
    for k, v in sorted(grp.items(), key=lambda kv: -len(kv[1])):
        s = v[0]
        print("SATSAMPLE", len(v), k[0], k[1], k[2], "|", k[3], k[4], "sep", s[5], "ov", s[6], "uvz", s[7], s[8], s[9], "n", s[10])
