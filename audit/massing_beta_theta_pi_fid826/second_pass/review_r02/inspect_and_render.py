#!/usr/bin/env python3
"""
Independent Second-Pass Visual & Technical Review (review_r02)
Target: Rank 178 - Beta Theta Pi Fraternity (Beta Mu Chapter)
Asset:  modular/buildings/massing_beta_theta_pi_fid826.blend

Performs complete, independent technical verification and renders 20 fresh
Cycles METAL GPU probe views (1280x800, neutral daylight Nishita sky, OIDN).
Does NOT modify the target .blend file.
"""

import os
import sys
import json
import math
import time
import hashlib
from collections import defaultdict, Counter

import bpy
import bmesh
import mathutils
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_beta_theta_pi_fid826.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/baseline/baseline.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/review_r02"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
EXPECTED_SHA256 = "305dc8436c92fd7e0672dee710d62b4ce94ff62f5e5d4660b9eccd7c7eca9b78"

# Exact 19-vertex GIS FID 826 polygon (CCW from baseline.blend)
GIS_POLY_19 = [
    (827.1098, -396.1248),
    (824.4083, -402.3078),
    (821.3627, -401.3150),
    (815.7729, -417.2683),
    (808.0693, -414.8311),
    (813.1169, -401.0293),
    (807.7422, -399.3143),
    (808.8239, -396.3567),
    (806.1368, -395.3647),
    (808.3885, -389.9879),
    (811.0758, -390.8903),
    (812.5168, -387.4850),
    (810.5471, -386.4048),
    (811.4487, -383.8057),
    (812.6132, -384.1668),
    (815.4988, -375.6523),
    (820.5151, -377.2768),
    (815.8277, -390.2721),
    (815.0168, -392.3333),
]

# Local (u, v) frame aligned with Littleton Street (N 19.3596 E)
ORIGIN_XY = (808.0693, -414.8311)
THETA_RAD = math.radians(-19.3596)
U_VEC = (math.cos(THETA_RAD), math.sin(THETA_RAD))
V_VEC = (-math.sin(THETA_RAD), math.cos(THETA_RAD))


def uv_to_world(u, v, z):
    x = ORIGIN_XY[0] + u * U_VEC[0] + v * V_VEC[0]
    y = ORIGIN_XY[1] + u * U_VEC[1] + v * V_VEC[1]
    return Vector((x, y, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_to_segment_2d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-15:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def signed_dist_poly_2d(px, py, poly):
    """Negative inside, positive outside."""
    min_d = 1e9
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d = dist_point_to_segment_2d(px, py, ax, ay, bx, by)
        if d < min_d:
            min_d = d
    return -min_d if point_in_poly_2d(px, py, poly) else min_d


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)


def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman polygon clipping; ensures clip is CCW."""
    # Ensure clip is CCW
    s = 0.0
    nc = len(clip)
    for i in range(nc):
        s += clip[i][0] * clip[(i + 1) % nc][1] - clip[(i + 1) % nc][0] * clip[i][1]
    if s < 0:
        clip = list(reversed(clip))

    output = list(subject)
    for i in range(nc):
        if not output:
            return []
        cp1 = clip[i]
        cp2 = clip[(i + 1) % nc]
        ex, ey = cp2[0] - cp1[0], cp2[1] - cp1[1]

        def inside(p):
            return ex * (p[1] - cp1[1]) - ey * (p[0] - cp1[0]) >= -1e-11

        def intersect(p1, p2):
            dcx, dcy = cp1[0] - cp2[0], cp1[1] - cp2[1]
            dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
            denom = dcx * dpy - dcy * dpx
            if abs(denom) < 1e-14:
                return p2
            n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
            n2 = p1[0] * p2[1] - p1[1] * p2[0]
            return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)

        inp = output
        output = []
        s_pt = inp[-1]
        s_in = inside(s_pt)
        for e_pt in inp:
            e_in = inside(e_pt)
            if e_in:
                if not s_in:
                    output.append(intersect(s_pt, e_pt))
                output.append(e_pt)
            elif s_in:
                output.append(intersect(s_pt, e_pt))
            s_pt, s_in = e_pt, e_in
    return output


def run_sat_coplanar_audit(mesh_objs):
    """
    True tangent-plane triangulated SAT coplanar overlap audit at 4mm & 6mm
    across ALL THREE categories:
      1. diff_mat
      2. cross_obj_same_mat
      3. same_obj_same_mat
    """
    t0 = time.time()
    tris = []
    # Collect triangulated faces in world coordinates
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        # Preserve original polygon index via int layer
        poly_layer = bm.faces.layers.int.new("orig_poly")
        for idx, f in enumerate(bm.faces):
            f[poly_layer] = idx
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in me.materials]
        for f in bm.faces:
            if len(f.verts) != 3:
                continue
            v0 = mw @ f.verts[0].co
            v1 = mw @ f.verts[1].co
            v2 = mw @ f.verts[2].co
            e1 = v1 - v0
            e2 = v2 - v0
            cr = e1.cross(e2)
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            area = 0.5 * area2
            c = (v0 + v1 + v2) / 3.0
            mn = (min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z))
            mx = (max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z))
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            tris.append((
                obj.name, mat_name, f[poly_layer],
                v0, v1, v2, n, c, area, mn, mx
            ))
        bm.free()

    # Spatial grid hash (cell = 0.50m)
    CELL = 0.50
    PAD = 0.007
    grid = defaultdict(list)
    for idx, tr in enumerate(tris):
        mn, mx = tr[9], tr[10]
        ix0 = int(math.floor((mn[0] - PAD) / CELL))
        ix1 = int(math.floor((mx[0] + PAD) / CELL))
        iy0 = int(math.floor((mn[1] - PAD) / CELL))
        iy1 = int(math.floor((mx[1] + PAD) / CELL))
        iz0 = int(math.floor((mn[2] - PAD) / CELL))
        iz1 = int(math.floor((mx[2] + PAD) / CELL))
        # Guard against huge tris spanning too many cells -> still insert cleanly
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    res = {
        "total_triangles": len(tris),
        "same_facing_tri_pairs_4mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0},
        "same_facing_tri_pairs_6mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0},
        "same_facing_poly_pairs_4mm": {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()},
        "same_facing_poly_pairs_6mm": {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()},
        "opp_facing_poly_pairs_6mm": {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()},
        "samples_same_facing_6mm": {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []},
        "by_pair_key_same_facing_6mm": {"diff_mat": Counter(), "cross_obj_same_mat": Counter(), "same_obj_same_mat": Counter()},
    }

    for cell_tris in grid.values():
        m = len(cell_tris)
        if m < 2:
            continue
        for a_i in range(m):
            i = cell_tris[a_i]
            ti = tris[i]
            obj_i, mat_i, poly_i, iv0, iv1, iv2, ni, ci, area_i, mni, mxi = ti
            for b_i in range(a_i + 1, m):
                j = cell_tris[b_i]
                if i > j:
                    pair = (j, i)
                else:
                    pair = (i, j)
                if pair in seen_pairs:
                    continue
                tj = tris[j]
                obj_j, mat_j, poly_j, jv0, jv1, jv2, nj, cj, area_j, mnj, mxj = tj
                if obj_i == obj_j and poly_i == poly_j:
                    continue
                # Quick AABB 6mm overlap
                if (mxi[0] + 0.006 < mnj[0] or mxj[0] + 0.006 < mni[0] or
                    mxi[1] + 0.006 < mnj[1] or mxj[1] + 0.006 < mni[1] or
                    mxi[2] + 0.006 < mnj[2] or mxj[2] + 0.006 < mni[2]):
                    continue
                seen_pairs.add(pair)
                # Parallel normal check (~3.6 deg) - track sign to separate true same-facing z-fighting from thin-sheet opposite faces
                ndot_signed = ni.dot(nj)
                ndot = abs(ndot_signed)
                if ndot < 0.998:
                    continue
                same_facing = (ndot_signed > 0.0)
                # Plane perpendicular distance check
                d_cent = abs((cj - ci).dot(ni))
                if d_cent > 0.006:
                    continue
                # Max vertex distance to opposite plane (guard against skewed)
                d_max = max(
                    abs((jv0 - iv0).dot(ni)),
                    abs((jv1 - iv0).dot(ni)),
                    abs((jv2 - iv0).dot(ni)),
                )
                if d_max > 0.008:
                    continue
                # Build tangent basis on plane i
                ref = Vector((0.0, 0.0, 1.0)) if abs(ni.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                u_ax = ni.cross(ref).normalized()
                v_ax = ni.cross(u_ax).normalized()
                t1_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (iv0, iv1, iv2)]
                t2_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (jv0, jv1, jv2)]
                # Quick 2D bbox reject
                if (max(p[0] for p in t1_2d) < min(p[0] for p in t2_2d) + 1e-6 or
                    max(p[0] for p in t2_2d) < min(p[0] for p in t1_2d) + 1e-6 or
                    max(p[1] for p in t1_2d) < min(p[1] for p in t2_2d) + 1e-6 or
                    max(p[1] for p in t2_2d) < min(p[1] for p in t1_2d) + 1e-6):
                    continue
                inter = clip_poly_2d(t1_2d, t2_2d)
                ov_area = poly_area_2d(inter)
                if ov_area < 1e-5:
                    continue

                # Categorize
                if mat_i != mat_j:
                    cat = "diff_mat"
                elif obj_i != obj_j:
                    cat = "cross_obj_same_mat"
                else:
                    cat = "same_obj_same_mat"

                poly_pair = tuple(sorted([(obj_i, poly_i), (obj_j, poly_j)]))
                if not same_facing:
                    res["opp_facing_poly_pairs_6mm"][cat].add(poly_pair)
                    continue

                res["same_facing_tri_pairs_6mm"][cat] += 1
                res["same_facing_poly_pairs_6mm"][cat].add(poly_pair)
                if d_cent <= 0.004 and d_max <= 0.006:
                    res["same_facing_tri_pairs_4mm"][cat] += 1
                    res["same_facing_poly_pairs_4mm"][cat].add(poly_pair)

                key = f"{min(obj_i,obj_j)}:{min(mat_i,mat_j)} <-> {max(obj_i,obj_j)}:{max(mat_i,mat_j)}"
                res["by_pair_key_same_facing_6mm"][cat][key] += 1
                if len(res["samples_same_facing_6mm"][cat]) < 25:
                    res["samples_same_facing_6mm"][cat].append({
                        "obj_a": obj_i, "mat_a": mat_i, "poly_a": poly_i,
                        "obj_b": obj_j, "mat_b": mat_j, "poly_b": poly_j,
                        "perp_dist_mm": round(d_cent * 1000.0, 3),
                        "max_vdist_mm": round(d_max * 1000.0, 3),
                        "ndot_signed": round(ndot_signed, 5),
                        "overlap_area_cm2": round(ov_area * 10000.0, 3),
                        "center_world": [round(0.5 * (ci.x + cj.x), 3),
                                         round(0.5 * (ci.y + cj.y), 3),
                                         round(0.5 * (ci.z + cj.z), 3)],
                        "normal_a": [round(ni.x, 3), round(ni.y, 3), round(ni.z, 3)],
                    })

    out = {
        "elapsed_s": round(time.time() - t0, 2),
        "total_triangles": res["total_triangles"],
        "same_facing_tri_pairs_4mm": res["same_facing_tri_pairs_4mm"],
        "same_facing_tri_pairs_6mm": res["same_facing_tri_pairs_6mm"],
        "same_facing_poly_pairs_4mm": {k: len(v) for k, v in res["same_facing_poly_pairs_4mm"].items()},
        "same_facing_poly_pairs_6mm": {k: len(v) for k, v in res["same_facing_poly_pairs_6mm"].items()},
        "opp_facing_poly_pairs_6mm_reference": {k: len(v) for k, v in res["opp_facing_poly_pairs_6mm"].items()},
        "top_pairs_same_facing_6mm": {k: v.most_common(15) for k, v in res["by_pair_key_same_facing_6mm"].items()},
        "samples_same_facing_6mm": res["samples_same_facing_6mm"],
    }
    return out


def audit_glazing_3x3(glass_obj, all_mesh_objs):
    """
    3x3 inward and outward raycast across all exterior glazing panes.
    Detects both direct blockage (<0.15m) and near-field interior intrusion (<0.45m).
    """
    # Build combined BVHTree of all non-glass meshes, keeping object+material lookup
    verts = []
    polys = []
    poly_meta = []
    v_offset = 0
    for obj in all_mesh_objs:
        if obj == glass_obj:
            continue
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for v in me.vertices:
            verts.append(mw @ v.co)
        for p in me.polygons:
            polys.append([vi + v_offset for vi in p.vertices])
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            poly_meta.append((obj.name, mat))
        v_offset += len(me.vertices)

    bvh = BVHTree.FromPolygons(verts, polys)

    # Cluster glass polygons by spatial proximity into window panes
    mw = glass_obj.matrix_world
    me = glass_obj.data
    # Each glass pane may be double-sided or single-sided; cluster connected faces
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    visited = set()
    panes = []
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        stack = [f]
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index)
                        stack.append(lf)
        # Compute pane bounding box, center, dominant normal
        wpts = [mw @ v.co for fc in comp for v in fc.verts]
        c = sum(wpts, Vector((0, 0, 0))) / len(wpts)
        # Largest face normal
        big_f = max(comp, key=lambda fc: fc.calc_area())
        n = (mw.to_3x3() @ big_f.normal).normalized()
        # Orient normal outward relative to GIS polygon
        p_plus = c + n * 0.25
        p_minus = c - n * 0.25
        d_plus = signed_dist_poly_2d(p_plus.x, p_plus.y, GIS_POLY_19)
        d_minus = signed_dist_poly_2d(p_minus.x, p_minus.y, GIS_POLY_19)
        out_n = n if d_plus > d_minus else -n
        # Tangent axes on glass plane
        up = Vector((0, 0, 1)) if abs(out_n.z) < 0.9 else Vector((1, 0, 0))
        u_ax = up.cross(out_n).normalized()
        v_ax = out_n.cross(u_ax).normalized()
        us = [(p - c).dot(u_ax) for p in wpts]
        vs = [(p - c).dot(v_ax) for p in wpts]
        u_min, u_max = min(us), max(us)
        v_min, v_max = min(vs), max(vs)
        w = u_max - u_min
        h = v_max - v_min
        if w < 0.05 or h < 0.05:
            continue
        panes.append((c, out_n, u_ax, v_ax, u_min, u_max, v_min, v_max, w, h))
    bm.free()

    blocked_outward = []
    blocked_inward_strict = []   # < 0.18m (directly blocked by wall/trim/solid)
    blocked_inward_near = []     # < 0.45m (partition/shower/bookcase intruding into opening)
    inward_hit_materials = Counter()

    for idx, (c, out_n, u_ax, v_ax, u_min, u_max, v_min, v_max, w, h) in enumerate(panes):
        out_hits = 0
        in_strict_hits = 0
        in_near_hits = 0
        out_details = []
        in_details = []
        for fi in (0.2, 0.5, 0.8):
            for fj in (0.2, 0.5, 0.8):
                pt = c + u_ax * (u_min + fi * w) + v_ax * (v_min + fj * h)
                # Outward ray from 3cm outside pane to 1.5m
                hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(pt + out_n * 0.03, out_n, 1.5)
                if hit_loc is not None:
                    obj_h, mat_h = poly_meta[hit_idx]
                    # Ignore window mullions/sashes within 0.05m if cream trim? No, check everything!
                    if mat_h != "BT_CreamTrim" or hit_dist > 0.08:
                        out_hits += 1
                        out_details.append((obj_h, mat_h, round(hit_dist + 0.03, 3)))
                # Inward ray from 3cm inside pane
                hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(pt - out_n * 0.03, -out_n, 0.60)
                if hit_loc is not None:
                    obj_h, mat_h = poly_meta[hit_idx]
                    d_total = hit_dist + 0.03
                    # Ignore window frame/mullions very close (<0.07m)
                    if mat_h == "BT_CreamTrim" and d_total < 0.08:
                        continue
                    inward_hit_materials[f"{obj_h}:{mat_h}"] += 1
                    if d_total < 0.18:
                        in_strict_hits += 1
                        in_details.append((obj_h, mat_h, round(d_total, 3)))
                    elif d_total < 0.45:
                        in_near_hits += 1
                        in_details.append((obj_h, mat_h, round(d_total, 3)))

        if out_hits > 0:
            blocked_outward.append({
                "pane_idx": idx,
                "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "size": [round(w, 2), round(h, 2)],
                "hits_of_9": out_hits,
                "details": out_details[:5],
            })
        if in_strict_hits > 0:
            blocked_inward_strict.append({
                "pane_idx": idx,
                "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "size": [round(w, 2), round(h, 2)],
                "hits_of_9": in_strict_hits,
                "details": in_details[:5],
            })
        if in_near_hits > 0:
            blocked_inward_near.append({
                "pane_idx": idx,
                "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "size": [round(w, 2), round(h, 2)],
                "hits_of_9": in_near_hits,
                "details": in_details[:5],
            })

    return {
        "panes_checked": len(panes),
        "blocked_outward_count": len(blocked_outward),
        "blocked_inward_strict_lt18cm_count": len(blocked_inward_strict),
        "blocked_inward_near_lt45cm_count": len(blocked_inward_near),
        "blocked_outward": blocked_outward[:20],
        "blocked_inward_strict": blocked_inward_strict[:20],
        "blocked_inward_near": blocked_inward_near[:20],
        "inward_hit_materials": inward_hit_materials.most_common(15),
    }


def audit_interior_containment(int_objs, ext_roof_obj, ext_shell_obj, lights):
    """
    Check ALL interior mesh vertices for:
      1. Protrusion outside exact 19-vertex GIS polygon (> 0.005m)
      2. Piercing below Floor 1 slab (Z < 0.42m)
      3. Protrusion above roof envelope (raycast upward to Ext_Roof/Ext_Shell)
      4. Light containment
    """
    # Build BVHTree for exterior roof+shell for vertical roof envelope check
    verts, polys = [], []
    v_off = 0
    for obj in (ext_roof_obj, ext_shell_obj):
        if not obj:
            continue
        mw = obj.matrix_world
        for v in obj.data.vertices:
            verts.append(mw @ v.co)
        for p in obj.data.polygons:
            polys.append([vi + v_off for vi in p.vertices])
        v_off += len(obj.data.vertices)
    env_bvh = BVHTree.FromPolygons(verts, polys)

    xy_protrusions = []
    below_slab_verts = []
    above_roof_verts = []

    for obj in int_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        # Map vertex -> material names for diagnostics
        v_mats = defaultdict(set)
        for p in me.polygons:
            m = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            for vi in p.vertices:
                v_mats[vi].add(m)

        for v in me.vertices:
            w = mw @ v.co
            sd = signed_dist_poly_2d(w.x, w.y, GIS_POLY_19)
            if sd > 0.005:
                xy_protrusions.append({
                    "obj": obj.name,
                    "dist_outside_m": round(sd, 4),
                    "co": [round(w.x, 3), round(w.y, 3), round(w.z, 3)],
                    "mats": sorted(v_mats[v.index]),
                })
            if w.z < 0.419:
                below_slab_verts.append({
                    "obj": obj.name,
                    "z": round(w.z, 4),
                    "pierce_below_42cm_m": round(0.42 - w.z, 4),
                    "co": [round(w.x, 3), round(w.y, 3), round(w.z, 3)],
                    "mats": sorted(v_mats[v.index]),
                })
            if w.z > 9.35:
                # Check if there is roof/shell above this vertex
                hit, _, _, _ = env_bvh.ray_cast(w + Vector((0, 0, 0.02)), Vector((0, 0, 1)), 10.0)
                if hit is None:
                    above_roof_verts.append({
                        "obj": obj.name,
                        "co": [round(w.x, 3), round(w.y, 3), round(w.z, 3)],
                        "mats": sorted(v_mats[v.index]),
                    })

    outside_lights = []
    for lt in lights:
        w = lt.matrix_world.translation
        sd = signed_dist_poly_2d(w.x, w.y, GIS_POLY_19)
        if sd > 0.0 or w.z < 0.42 or w.z > 14.5:
            outside_lights.append({
                "name": lt.name,
                "co": [round(w.x, 3), round(w.y, 3), round(w.z, 3)],
                "sd": round(sd, 4),
            })

    return {
        "xy_protrusion_count": len(xy_protrusions),
        "below_floor1_slab_count": len(below_slab_verts),
        "below_floor1_min_z": round(min((x["z"] for x in below_slab_verts), default=0.42), 4),
        "above_roof_count": len(above_roof_verts),
        "outside_lights_count": len(outside_lights),
        "xy_protrusion_samples": xy_protrusions[:15],
        "below_floor1_samples": below_slab_verts[:20],
        "above_roof_samples": above_roof_verts[:15],
        "outside_lights": outside_lights,
    }


def audit_materials():
    flat_mats = []
    textured_mats = []
    for m in bpy.data.materials:
        has_tex = False
        has_bump = False
        has_img = False
        node_types = []
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                node_types.append(n.type)
                if n.type in ("TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "TEX_CHECKER", "TEX_WAVE", "TEX_VORONOI", "TEX_MUSGRAVE", "TEX_GRADIENT"):
                    has_tex = True
                if n.type == "TEX_IMAGE":
                    has_img = True
                if n.type in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"):
                    has_bump = True
        info = {
            "name": m.name,
            "has_texture": has_tex,
            "has_image": has_img,
            "has_bump": has_bump,
            "node_count": len(node_types),
        }
        if has_tex:
            textured_mats.append(info)
        else:
            flat_mats.append(info)
    return {
        "total": len(bpy.data.materials),
        "textured_count": len(textured_mats),
        "flat_untextured_count": len(flat_mats),
        "flat_untextured_names": [x["name"] for x in flat_mats],
        "textured_without_bump": [x["name"] for x in textured_mats if not x["has_bump"]],
    }


def compare_gis_footprint(ext_shell):
    """Compare Ext_Shell bottom vertices against the exact 19 GIS polygon vertices."""
    mw = ext_shell.matrix_world
    shell_xy = [( (mw @ v.co).x, (mw @ v.co).y ) for v in ext_shell.data.vertices if (mw @ v.co).z < 0.5]
    max_dev = 0.0
    devs = []
    for idx, (gx, gy) in enumerate(GIS_POLY_19):
        d = min(math.hypot(sx - gx, sy - gy) for sx, sy in shell_xy)
        max_dev = max(max_dev, d)
        devs.append(round(d, 5))
    return {
        "gis_vertex_count": len(GIS_POLY_19),
        "max_vertex_deviation_m": round(max_dev, 5),
        "all_deviations_m": devs,
    }


def setup_render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = (dev.type == 'METAL')
    except Exception as e:
        print("METAL device setup warning:", e)

    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.samples = 64
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'

    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0

    # Neutral daylight Nishita sky world
    world = bpy.data.worlds.new("ReviewDaylightWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(225.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = 1.0
    bg.inputs["Strength"].default_value = 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Ground plane for exterior context (neutral lawn)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(816.0, -396.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "_ReviewGroundPlane"
    gmat = bpy.data.materials.new("_ReviewGroundMat")
    gmat.use_nodes = True
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.24, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gmat)

    # Create probe camera
    cam_data = bpy.data.cameras.new("_ReviewProbeCam")
    cam_obj = bpy.data.objects.new("_ReviewProbeCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, gp


def aim_camera(cam_obj, loc, target, lens=32.0, clip_start=0.05):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = 500.0


def render_probes(cam_obj, ground_obj):
    os.makedirs(RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene

    # Helper to convert local (u, v, z) to world coords
    W = uv_to_world

    # 20 independent probe views
    probes = [
        # --- EXTERIOR PROBES (7) ---
        ("probe_01_ext_portal_signage_close.png",
         W(-6.8, 9.6, 2.2), W(0.2, 10.6, 2.5), 42.0, 64, True),
        ("probe_02_ext_limestone_bay_close.png",
         W(-14.5, 13.5, 5.5), W(-5.4, 16.3, 6.2), 38.0, 64, True),
        ("probe_03_ext_gable_roof_eaves_close.png",
         W(-19.5, 17.5, 10.5), W(-6.0, 20.6, 11.2), 36.0, 64, True),
        ("probe_04_ext_oriel_north_eave_close.png",
         W(-16.5, 31.5, 9.5), W(-6.5, 29.0, 9.4), 38.0, 64, True),
        ("probe_05_ext_rear_chimney_dormer_close.png",
         W(22.0, 14.0, 10.5), W(7.5, 12.0, 10.5), 35.0, 64, True),
        ("probe_06_ext_north_rear_elev_close.png",
         W(16.0, 34.5, 4.5), W(1.5, 29.0, 4.8), 32.0, 64, True),
        ("probe_07_ext_roof_overview_sw.png",
         W(-28.0, -10.0, 26.0), W(1.0, 19.5, 9.0), 34.0, 64, True),

        # --- INTERIOR PROBES (12 + 1 CUTAWAY) ---
        # 08: Grand Foyer looking WEST at entry doors, transom, vestibule, urn
        ("probe_08_int_foyer_entry_door_back.png",
         W(5.6, 10.6, 1.85), W(0.3, 10.6, 1.85), 24.0, 64, True),
        # 09: Great Room close-up of fireplace, fire, trophy case, sofas
        ("probe_09_int_great_room_closeup.png",
         W(1.5, 2.5, 1.55), W(7.3, 5.2, 1.45), 26.0, 64, True),
        # 10: 1F Chapter Library looking SW into Pale Limestone Arched Bay & bookcases
        ("probe_10_int_library_limestone_bay.png",
         W(-1.0, 21.8, 1.70), W(-5.2, 16.3, 1.65), 24.0, 64, True),
        # 11: 1F Formal Dining Hall looking East/NE at sideboard, kitchen doorway, art
        ("probe_11_int_dining_sideboard_art.png",
         W(1.2, 16.2, 1.75), W(6.0, 21.8, 1.65), 26.0, 64, True),
        # 12: 1F Commercial Kitchen looking North/NW at 3-comp sink, reach-in coolers, island, windows
        ("probe_12_int_kitchen_sink_coolers.png",
         W(7.3, 18.2, 1.70), W(10.8, 22.8, 1.35), 22.0, 64, True),
        # 13: 1F Formal Chapter Room / Alumni Lounge + West Oriel Bay nook (NEVER rendered by builder!)
        ("probe_13_int_chapter_room_oriel.png",
         W(-2.0, 24.6, 1.65), W(-4.2, 31.0, 1.45), 22.0, 64, True),
        # 14: 1F North Enclosed Fire-Stairwell (NEVER rendered by builder!)
        ("probe_14_int_north_stairwell.png",
         W(-2.0, 32.5, 1.65), W(-4.8, 34.0, 1.95), 20.0, 64, True),
        # 15: 1F Laundry Room & Powder Room (NEVER rendered by builder!)
        ("probe_15_int_laundry_room.png",
         W(-5.1, 35.6, 1.65), W(-2.2, 38.6, 1.25), 20.0, 64, True),
        # 16: 2F Stairwell Gallery & Limestone Bay Study Alcove
        ("probe_16_int_2f_stair_gallery_bay.png",
         W(5.6, 13.5, 5.10), W(-4.5, 16.5, 4.95), 24.0, 64, True),
        # 17: 2F Communal Bathroom close-up INTO ajar toilet stall & shower window intrusion
        ("probe_17_int_2f_bathroom_stalls_close.png",
         W(1.5, 18.0, 5.15), W(5.8, 21.5, 4.80), 22.0, 64, True),
        # 18: 2F North Wing Corridor looking North toward North stairwell & far-North bedroom
        ("probe_18_int_2f_north_corridor_bedroom.png",
         W(-1.8, 25.0, 5.15), W(-2.2, 37.5, 4.95), 22.0, 64, True),
        # 19: 3F Upper Stairwell Landing & 3F Bedroom
        ("probe_19_int_3f_stair_landing.png",
         W(2.0, 15.2, 8.15), W(5.6, 10.5, 7.90), 24.0, 64, True),
    ]

    rendered_files = []
    for fname, loc, target, lens, samples, show_ground in probes:
        ground_obj.hide_render = not show_ground
        scene.cycles.samples = samples
        aim_camera(cam_obj, loc, target, lens=lens)
        out_path = os.path.join(RENDER_DIR, fname)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered_files.append(out_path)

    # Probe 20: 1F Powder Room close-up (check inside 1F powder room too!)
    scene.cycles.samples = 64
    aim_camera(cam_obj, W(-2.2, 35.6, 1.65), W(-1.8, 38.6, 1.25), lens=20.0)
    out20 = os.path.join(RENDER_DIR, "probe_20_int_powder_room.png")
    scene.render.filepath = out20
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"Rendered probe_20_int_powder_room.png in {time.time() - t0:.1f}s")
    rendered_files.append(out20)

    # Probe 21: Architectural 3D Cutaway at Z=6.55m (showing 2F walls/slabs/stair cutouts in perspective)
    # Use a temporary Boolean box on copies or live objects (never saving .blend!)
    ground_obj.hide_render = True
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(816.5, -396.0, 11.5))
    cutter = bpy.context.active_object
    cutter.scale = (60.0, 60.0, 10.0)  # cuts everything above Z = 6.5m
    cutter.hide_render = True
    for obj in list(bpy.data.objects):
        if obj.type == 'MESH' and obj not in (ground_obj, cutter):
            mod = obj.modifiers.new("_Cut", 'BOOLEAN')
            mod.operation = 'DIFFERENCE'
            mod.object = cutter
    scene.cycles.samples = 48
    aim_camera(cam_obj, W(-24.0, -6.0, 24.0), W(1.0, 19.0, 4.5), lens=32.0)
    out21 = os.path.join(RENDER_DIR, "probe_21_int_cutaway_iso_2f.png")
    scene.render.filepath = out21
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"Rendered probe_21_int_cutaway_iso_2f.png in {time.time() - t0:.1f}s")
    rendered_files.append(out21)

    return rendered_files


def main():
    t_start = time.time()
    os.makedirs(OUT_DIR, exist_ok=True)
    actual_sha = sha256_file(ASSET_PATH)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    # 1. Contract checks
    scenes = [s.name for s in bpy.data.scenes]
    collections = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get("AssetRoot_massing_beta_theta_pi_fid826")
    root_ok = (
        root is not None and
        root.type == 'EMPTY' and
        root.location.length < 1e-6 and
        tuple(round(x, 6) for x in root.rotation_euler) == (0.0, 0.0, 0.0) and
        tuple(round(x, 6) for x in root.scale) == (1.0, 1.0, 1.0)
    )
    sole_col = bpy.data.collections.get("Asset_massing_beta_theta_pi_fid826")
    stray_objs = []
    unparented_objs = []
    for o in bpy.data.objects:
        if o != root and o.parent != root:
            unparented_objs.append(o.name)
        if sole_col and o.name not in sole_col.objects:
            stray_objs.append(o.name)

    mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
    light_objs = [o for o in bpy.data.objects if o.type == 'LIGHT']
    cam_objs = [o for o in bpy.data.objects if o.type == 'CAMERA']
    font_objs = [o for o in bpy.data.objects if o.type == 'FONT']
    bad_lights = []
    for l in light_objs:
        if l.data.type not in ('AREA', 'POINT') or l.visible_camera or l.visible_glossy or l.visible_transmission:
            bad_lights.append({
                "name": l.name, "type": l.data.type,
                "vis": [l.visible_camera, l.visible_glossy, l.visible_transmission]
            })

    unpacked_imgs = [i.name for i in bpy.data.images if i.packed_file is None]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    font_blocks = [f.name for f in bpy.data.fonts]

    # World bounds
    all_min = [1e9, 1e9, 1e9]
    all_max = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_faces = 0
    obj_summary = {}
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(v[i] for v in bb), 4) for i in range(3)]
        mx = [round(max(v[i] for v in bb), 4) for i in range(3)]
        for i in range(3):
            all_min[i] = min(all_min[i], mn[i])
            all_max[i] = max(all_max[i], mx[i])
        obj_summary[o.name] = {
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "min": mn, "max": mx,
            "materials": [m.name if m else None for m in o.data.materials],
        }

    # 2. GIS footprint deviation
    ext_shell = bpy.data.objects.get("Ext_Shell")
    ext_roof = bpy.data.objects.get("Ext_Roof")
    ext_glass = bpy.data.objects.get("Ext_Glass")
    int_objs = [o for o in mesh_objs if o.name.startswith("Int_")]

    gis_check = compare_gis_footprint(ext_shell) if ext_shell else {}

    # 3. True tangent-plane triangulated SAT coplanar overlap audit (ALL 3 categories, 4mm & 6mm)
    print("Running full 3-category SAT coplanar overlap audit...")
    sat_report = run_sat_coplanar_audit(mesh_objs)
    print("SAT audit complete:", json.dumps({
        "same_facing_tri_4mm": sat_report["same_facing_tri_pairs_4mm"],
        "same_facing_tri_6mm": sat_report["same_facing_tri_pairs_6mm"],
        "same_facing_poly_4mm": sat_report["same_facing_poly_pairs_4mm"],
        "same_facing_poly_6mm": sat_report["same_facing_poly_pairs_6mm"],
    }))

    # 4. Interior containment & Floor 1 slab piercing check
    print("Running interior containment & Floor 1 slab audit...")
    containment_report = audit_interior_containment(int_objs, ext_roof, ext_shell, light_objs)
    print("Containment:", {k: containment_report[k] for k in ("xy_protrusion_count", "below_floor1_slab_count", "below_floor1_min_z", "above_roof_count", "outside_lights_count")})

    # 5. Glazing 3x3 inward/outward raycast
    print("Running 3x3 inward/outward glazing raycast audit...")
    glazing_report = audit_glazing_3x3(ext_glass, mesh_objs) if ext_glass else {}
    print("Glazing:", {k: glazing_report[k] for k in ("panes_checked", "blocked_outward_count", "blocked_inward_strict_lt18cm_count", "blocked_inward_near_lt45cm_count")})

    # 6. Material PBR audit
    mat_report = audit_materials()

    # 7. Check attic/dormer interior presence
    attic_int_verts = sum(
        1 for o in int_objs for v in o.data.vertices if (o.matrix_world @ v.co).z > 9.30
    )

    # Save technical inspection report BEFORE rendering (so even if a render fails, we have full data)
    report = {
        "asset_path": ASSET_PATH,
        "expected_sha256": EXPECTED_SHA256,
        "actual_sha256": actual_sha,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "contract": {
            "scenes": scenes,
            "scene_exact_match": scenes == ["Building_massing_beta_theta_pi_fid826"],
            "collections": collections,
            "collection_exact_match": collections == ["Asset_massing_beta_theta_pi_fid826"],
            "root_identity_ok": root_ok,
            "unparented_objects": unparented_objs,
            "stray_objects": stray_objs,
            "cameras": len(cam_objs),
            "font_objects": len(font_objs),
            "font_datablocks": font_blocks,
            "unpacked_images": unpacked_imgs,
            "external_libraries": ext_libs,
            "light_count": len(light_objs),
            "bad_lights": bad_lights,
            "total_objects": len(bpy.data.objects),
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
            "total_faces": total_faces,
        },
        "bounds_world_m": {
            "min": [round(x, 4) for x in all_min],
            "max": [round(x, 4) for x in all_max],
            "size": [round(all_max[i] - all_min[i], 4) for i in range(3)],
            "baseline_min": [805.9833, -417.2683, -0.12],
            "baseline_max": [827.1098, -375.6523, 15.0],
        },
        "gis_footprint_check": gis_check,
        "objects": obj_summary,
        "sat_coplanar_audit": sat_report,
        "interior_containment": containment_report,
        "attic_interior_verts_above_9p30m": attic_int_verts,
        "glazing_audit": glazing_report,
        "materials_audit": mat_report,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote initial technical report to {REPORT_PATH}")

    # 8. Render 21 independent Cycles METAL GPU probe renders
    print("Setting up Cycles METAL GPU and rendering 21 independent probes...")
    if os.environ.get("TECH_ONLY"):
        print("TECH_ONLY: skipping renders"); return
    cam_obj, ground_obj = setup_render_scene()
    rendered = render_probes(cam_obj, ground_obj)
    report["probe_renders"] = rendered
    report["total_runtime_s"] = round(time.time() - t_start, 2)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"ALL DONE in {report['total_runtime_s']}s. Report saved to {REPORT_PATH}")


if __name__ == "__main__":
    main()
