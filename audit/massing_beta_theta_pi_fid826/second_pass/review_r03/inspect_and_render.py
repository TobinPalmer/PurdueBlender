#!/usr/bin/env python3
"""
Independent Second-Pass Technical Audit & Cycles METAL Verification Probes
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Target:   Rank 178 - Beta Theta Pi (massing_beta_theta_pi_fid826) revision_r03
Asset:    modular/buildings/massing_beta_theta_pi_fid826.blend
"""
from __future__ import annotations
import os
import sys
import json
import math
import time
import hashlib
from collections import defaultdict, Counter

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_beta_theta_pi_fid826.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/review_r03"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

GIS_POLY_19 = [
    (827.1098, -396.1248), (824.4083, -402.3078), (821.3627, -401.3150),
    (815.7729, -417.2683), (808.0693, -414.8311), (813.1169, -401.0293),
    (807.7422, -399.3143), (808.8239, -396.3567), (806.1368, -395.3647),
    (808.3885, -389.9879), (811.0758, -390.8903), (812.5168, -387.4850),
    (810.5471, -386.4048), (811.4487, -383.8057), (812.6132, -384.1668),
    (815.4988, -375.6523), (820.5151, -377.2768), (815.8277, -390.2721),
    (815.0168, -392.3333),
]

ORIGIN_XY = (808.0693, -414.8311)
THETA_RAD = math.radians(-19.3596)
U_VEC = (math.cos(THETA_RAD), math.sin(THETA_RAD))
V_VEC = (-math.sin(THETA_RAD), math.cos(THETA_RAD))


def uv_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((
        ORIGIN_XY[0] + u * U_VEC[0] + v * V_VEC[0],
        ORIGIN_XY[1] + u * U_VEC[1] + v * V_VEC[1],
        z,
    ))


def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - ORIGIN_XY[0], y - ORIGIN_XY[1]
    return (rx * U_VEC[0] + ry * U_VEC[1], rx * V_VEC[0] + ry * V_VEC[1])


def sha256_file(path: str) -> str:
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
        cp1, cp2 = clip[i], clip[(i + 1) % nc]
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
    t0 = time.time()
    tris = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        poly_layer = bm.faces.layers.int.new("orig_poly")
        for idx, f in enumerate(bm.faces):
            f[poly_layer] = idx
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in me.materials]
        for f in bm.faces:
            if len(f.verts) != 3:
                continue
            v0, v1, v2 = mw @ f.verts[0].co, mw @ f.verts[1].co, mw @ f.verts[2].co
            cr = (v1 - v0).cross(v2 - v0)
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            c = (v0 + v1 + v2) / 3.0
            mn = (min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z))
            mx = (max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z))
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            tris.append((obj.name, mat_name, f[poly_layer], v0, v1, v2, n, c, 0.5 * area2, mn, mx))
        bm.free()

    CELL = 0.50
    PAD = 0.007
    grid = defaultdict(list)
    for idx, tr in enumerate(tris):
        mn, mx = tr[9], tr[10]
        for ix in range(int(math.floor((mn[0] - PAD) / CELL)), int(math.floor((mx[0] + PAD) / CELL)) + 1):
            for iy in range(int(math.floor((mn[1] - PAD) / CELL)), int(math.floor((mx[1] + PAD) / CELL)) + 1):
                for iz in range(int(math.floor((mn[2] - PAD) / CELL)), int(math.floor((mx[2] + PAD) / CELL)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    p4 = {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()}
    p6 = {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()}
    samples6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}

    for cell_tris in grid.values():
        m = len(cell_tris)
        if m < 2:
            continue
        for a_i in range(m):
            i = cell_tris[a_i]
            obj_i, mat_i, poly_i, iv0, iv1, iv2, ni, ci, area_i, mni, mxi = tris[i]
            for b_i in range(a_i + 1, m):
                j = cell_tris[b_i]
                pair = (j, i) if i > j else (i, j)
                if pair in seen_pairs:
                    continue
                obj_j, mat_j, poly_j, jv0, jv1, jv2, nj, cj, area_j, mnj, mxj = tris[j]
                if obj_i == obj_j and poly_i == poly_j:
                    continue
                if (mxi[0] + 0.006 < mnj[0] or mxj[0] + 0.006 < mni[0] or
                        mxi[1] + 0.006 < mnj[1] or mxj[1] + 0.006 < mni[1] or
                        mxi[2] + 0.006 < mnj[2] or mxj[2] + 0.006 < mni[2]):
                    continue
                seen_pairs.add(pair)
                if ni.dot(nj) < 0.998:
                    continue
                d_cent = abs((cj - ci).dot(ni))
                if d_cent > 0.006:
                    continue
                d_max = max(abs((jv0 - iv0).dot(ni)), abs((jv1 - iv0).dot(ni)), abs((jv2 - iv0).dot(ni)))
                if d_max > 0.008:
                    continue
                ref = Vector((0.0, 0.0, 1.0)) if abs(ni.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                u_ax = ni.cross(ref).normalized()
                v_ax = ni.cross(u_ax).normalized()
                t1_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (iv0, iv1, iv2)]
                t2_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (jv0, jv1, jv2)]
                if (max(p[0] for p in t1_2d) < min(p[0] for p in t2_2d) + 1e-6 or
                        max(p[0] for p in t2_2d) < min(p[0] for p in t1_2d) + 1e-6 or
                        max(p[1] for p in t1_2d) < min(p[1] for p in t2_2d) + 1e-6 or
                        max(p[1] for p in t2_2d) < min(p[1] for p in t1_2d) + 1e-6):
                    continue
                ov_area = poly_area_2d(clip_poly_2d(t1_2d, t2_2d))
                if ov_area < 1e-5:
                    continue
                cat = "diff_mat" if mat_i != mat_j else ("cross_obj_same_mat" if obj_i != obj_j else "same_obj_same_mat")
                poly_pair = tuple(sorted([(obj_i, poly_i), (obj_j, poly_j)]))
                p6[cat].add(poly_pair)
                if d_cent <= 0.004 and d_max <= 0.006:
                    p4[cat].add(poly_pair)
                if len(samples6[cat]) < 15:
                    cw = 0.5 * (ci + cj)
                    cu, cv = world_to_uv(cw.x, cw.y)
                    samples6[cat].append({
                        "obj_a": obj_i, "mat_a": mat_i, "obj_b": obj_j, "mat_b": mat_j,
                        "dist_mm": round(d_cent * 1000.0, 2),
                        "area_cm2": round(ov_area * 10000.0, 2),
                        "uvz": [round(cu, 3), round(cv, 3), round(cw.z, 3)],
                    })

    return {
        "elapsed_s": round(time.time() - t0, 2),
        "total_triangles": len(tris),
        "same_facing_poly_pairs_4mm": {k: len(v) for k, v in p4.items()},
        "same_facing_poly_pairs_6mm": {k: len(v) for k, v in p6.items()},
        "samples_6mm": samples6,
    }


def audit_centroid_referenced_normals_and_floating(mesh_objs):
    """
    Independent closed-manifold outward normal check using centroid-referenced
    signed volume (eliminates world-coordinate FP cancellation) + floating check.
    """
    closed_total = 0
    inverted = []
    by_obj = {}

    # Build combined BVH of Ext_Shell, Ext_Roof, Ext_Trim, Int_Structure for support check
    support_verts, support_polys = [], []
    v_off = 0
    for obj in mesh_objs:
        if obj.name in ("Ext_Shell", "Ext_Roof", "Ext_Trim", "Int_Structure"):
            mw = obj.matrix_world
            me = obj.data
            for v in me.vertices:
                support_verts.append(mw @ v.co)
            for p in me.polygons:
                support_polys.append([vi + v_off for vi in p.vertices])
            v_off += len(me.vertices)
    support_bvh = BVHTree.FromPolygons(support_verts, support_polys)

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in me.materials]

        visited = set()
        obj_closed = 0
        obj_inv = 0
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
            # Check closed manifold
            is_closed = True
            for fc in comp:
                for e in fc.edges:
                    if len(e.link_faces) != 2:
                        is_closed = False
                        break
                if not is_closed:
                    break
            if not is_closed:
                continue
            obj_closed += 1
            closed_total += 1
            # Centroid-referenced signed volume (robust at world coords ~800m!)
            pts = [mw @ v.co for fc in comp for v in fc.verts]
            centroid = sum(pts, Vector((0, 0, 0))) / max(len(pts), 1)
            vol6 = 0.0
            for fc in comp:
                fverts = [mw @ v.co - centroid for v in fc.verts]
                v0 = fverts[0]
                for k in range(1, len(fverts) - 1):
                    vol6 += v0.dot(fverts[k].cross(fverts[k + 1]))
            if vol6 < -1e-7:
                obj_inv += 1
                if len(inverted) < 25:
                    cu, cv = world_to_uv(centroid.x, centroid.y)
                    mat_name = mats[comp[0].material_index] if comp[0].material_index < len(mats) else "NONE"
                    inverted.append({
                        "obj": obj.name, "mat": mat_name,
                        "vol_cm3": round((vol6 / 6.0) * 1e6, 2),
                        "uvz": [round(cu, 3), round(cv, 3), round(centroid.z, 3)],
                    })
        bm.free()
        by_obj[obj.name] = {"closed": obj_closed, "inverted": obj_inv}

    # Independent connected-component clustering in Int_Furnishings (with proximity clustering so multi-part props stay grouped)
    furn = bpy.data.objects.get("Int_Furnishings")
    floating_furn = []
    if furn is not None:
        mw = furn.matrix_world
        me = furn.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in me.materials]
        visited = set()
        comps = []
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
            wpts = [mw @ v.co for fc in comp for v in fc.verts]
            mn = Vector((min(p.x for p in wpts), min(p.y for p in wpts), min(p.z for p in wpts)))
            mx = Vector((max(p.x for p in wpts), max(p.y for p in wpts), max(p.z for p in wpts)))
            mat_c = Counter(mats[fc.material_index] if fc.material_index < len(mats) else "NONE" for fc in comp)
            comps.append({"mn": mn, "mx": mx, "wpts": wpts, "mat": mat_c.most_common(1)[0][0]})
        bm.free()

        # Union-find components whose AABBs touch within 2.5cm (groups multi-part furniture pieces like tables+props, lamps, wall frames)
        n_c = len(comps)
        parent = list(range(n_c))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        # Spatial hash for fast AABB touching
        CELL = 0.5
        chash = defaultdict(list)
        PAD = 0.025
        for idx, cp in enumerate(comps):
            mn, mx = cp["mn"], cp["mx"]
            for ix in range(int(math.floor((mn.x - PAD) / CELL)), int(math.floor((mx.x + PAD) / CELL)) + 1):
                for iy in range(int(math.floor((mn.y - PAD) / CELL)), int(math.floor((mx.y + PAD) / CELL)) + 1):
                    for iz in range(int(math.floor((mn.z - PAD) / CELL)), int(math.floor((mx.z + PAD) / CELL)) + 1):
                        chash[(ix, iy, iz)].append(idx)

        for ids in chash.values():
            L = len(ids)
            for a in range(L):
                ia = ids[a]
                mna, mxa = comps[ia]["mn"], comps[ia]["mx"]
                for b in range(a + 1, L):
                    ib = ids[b]
                    if find(ia) == find(ib):
                        continue
                    mnb, mxb = comps[ib]["mn"], comps[ib]["mx"]
                    if (mxa.x + PAD >= mnb.x and mxb.x + PAD >= mna.x and
                            mxa.y + PAD >= mnb.y and mxb.y + PAD >= mna.y and
                            mxa.z + PAD >= mnb.z and mxb.z + PAD >= mna.z):
                        union(ia, ib)

        groups = defaultdict(list)
        for idx in range(n_c):
            groups[find(idx)].append(idx)

        for gid, members in groups.items():
            # Find minimum distance from any vertex in group to structural/shell/trim support BVH
            best_d = 1e9
            all_pts = []
            for m_i in members:
                all_pts.extend(comps[m_i]["wpts"])
            # Sample boundary/extreme vertices + stride for speed
            step = max(1, len(all_pts) // 200)
            sample_pts = all_pts[::step]
            # Always include min-z, max-z, min-x, max-x, min-y, max-y verts
            sample_pts.append(min(all_pts, key=lambda p: p.z))
            sample_pts.append(max(all_pts, key=lambda p: p.z))
            sample_pts.append(min(all_pts, key=lambda p: p.x))
            sample_pts.append(max(all_pts, key=lambda p: p.x))
            sample_pts.append(min(all_pts, key=lambda p: p.y))
            sample_pts.append(max(all_pts, key=lambda p: p.y))
            for p in sample_pts:
                _, _, _, d = support_bvh.find_nearest(p)
                if d is not None and d < best_d:
                    best_d = d
                    if best_d <= 0.018:
                        break
            if best_d > 0.018:
                c = sum(all_pts, Vector((0, 0, 0))) / len(all_pts)
                cu, cv = world_to_uv(c.x, c.y)
                min_z = min(p.z for p in all_pts)
                max_z = max(p.z for p in all_pts)
                floating_furn.append({
                    "gap_mm": round(best_d * 1000.0, 1),
                    "parts": len(members),
                    "mat": comps[members[0]]["mat"],
                    "uvz": [round(cu, 3), round(cv, 3), round(c.z, 3)],
                    "z_range": [round(min_z, 3), round(max_z, 3)],
                })

    return {
        "closed_shells_checked": closed_total,
        "inverted_closed_shells_count": len(inverted),
        "inverted_samples": inverted,
        "by_object": by_obj,
        "floating_furniture_groups_gt_18mm": len(floating_furn),
        "floating_furniture_samples": floating_furn[:25],
    }


def audit_glazing_3x3(glass_obj, all_mesh_objs):
    verts, polys, poly_meta = [], [], []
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
            poly_meta.append((obj.name, mats[p.material_index] if p.material_index < len(mats) else "NONE"))
        v_offset += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts, polys)

    mw = glass_obj.matrix_world
    me = glass_obj.data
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
        wpts = [mw @ v.co for fc in comp for v in fc.verts]
        c = sum(wpts, Vector((0, 0, 0))) / len(wpts)
        big_f = max(comp, key=lambda fc: fc.calc_area())
        n = (mw.to_3x3() @ big_f.normal).normalized()
        # Orient outward using GIS polygon
        p_pos = c + n * 0.25
        p_neg = c - n * 0.25
        if signed_dist_poly_2d(p_neg.x, p_neg.y, GIS_POLY_19) > signed_dist_poly_2d(p_pos.x, p_pos.y, GIS_POLY_19):
            n = -n
        ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n.cross(ref).normalized()
        v_ax = n.cross(u_ax).normalized()
        us = [(p - c).dot(u_ax) for p in wpts]
        vs = [(p - c).dot(v_ax) for p in wpts]
        umin, umax = min(us), max(us)
        vmin, vmax = min(vs), max(vs)
        panes.append((c, n, u_ax, v_ax, umin, umax, vmin, vmax))
    bm.free()

    out_blk, in_strict, in_near = [], [], []
    for idx, (c, n, u_ax, v_ax, umin, umax, vmin, vmax) in enumerate(panes):
        for tu in (0.25, 0.5, 0.75):
            for tv in (0.25, 0.5, 0.75):
                pt = c + u_ax * (umin + tu * (umax - umin)) + v_ax * (vmin + tv * (vmax - vmin))
                loc_o, _, fi_o, d_o = bvh.ray_cast(pt + n * 0.03, n, 0.50)
                if loc_o is not None:
                    o_name, m_name = poly_meta[fi_o]
                    if "Muntin" not in m_name and "Frame" not in m_name and "Glass" not in m_name:
                        cu, cv = world_to_uv(c.x, c.y)
                        out_blk.append({"pane": idx, "hit": f"{o_name}:{m_name}", "d": round(d_o, 3), "uvz": [round(cu, 2), round(cv, 2), round(c.z, 2)]})
                        break
                loc_i, _, fi_i, d_i = bvh.ray_cast(pt - n * 0.03, -n, 0.45)
                if loc_i is not None:
                    o_name, m_name = poly_meta[fi_i]
                    if "Muntin" not in m_name and "Sill" not in m_name and "Frame" not in m_name:
                        cu, cv = world_to_uv(c.x, c.y)
                        item = {"pane": idx, "hit": f"{o_name}:{m_name}", "d": round(d_i, 3), "uvz": [round(cu, 2), round(cv, 2), round(c.z, 2)]}
                        if d_i < 0.18:
                            in_strict.append(item)
                        else:
                            in_near.append(item)
                        break
            else:
                continue
            break

    return {
        "panes_checked": len(panes),
        "blocked_outward_count": len(out_blk),
        "blocked_inward_strict_lt18cm_count": len(in_strict),
        "blocked_inward_near_lt45cm_count": len(in_near),
        "samples_out": out_blk[:10],
        "samples_in_strict": in_strict[:10],
        "samples_in_near": in_near[:10],
    }


def diagnose_interior_suspects():
    """
    Targeted geometry diagnostics on visually suspected interior defects:
    1. Dark void region next to 2F & 3F main staircase (u in [2.5, 8.0], v in [13.5, 19.0])
    2. Broken/missing baseboards, crown molding, and picture rails in key rooms
    3. Chapter Room far-right chair vs. oriel wall corner clearance
    """
    diag = {}
    int_struct = bpy.data.objects.get("Int_Structure")
    int_furn = bpy.data.objects.get("Int_Furnishings")
    ext_shell = bpy.data.objects.get("Ext_Shell")
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']

    # 1. Inspect all lights by floor and UV
    lights_by_floor = {"1F": [], "2F": [], "3F": []}
    for l in lights:
        u, v = world_to_uv(l.location.x, l.location.y)
        z = l.location.z
        fl = "1F" if z < 3.6 else ("2F" if z < 6.8 else "3F")
        lights_by_floor[fl].append({
            "name": l.name, "uvz": [round(u, 2), round(v, 2), round(z, 2)],
            "energy": round(l.data.energy, 1),
        })
    diag["lights_by_floor_count"] = {k: len(v) for k, v in lights_by_floor.items()}

    # Check specifically what is inside the dark void box u in [2.5, 8.0], v in [13.0, 19.0] on 2F & 3F
    void_check = {}
    for fl_name, z0, z1 in [("2F", 3.65, 6.75), ("3F", 6.80, 9.60)]:
        fl_lights = [x for x in lights_by_floor[fl_name] if 2.0 <= x["uvz"][0] <= 8.5 and 12.5 <= x["uvz"][1] <= 19.5]
        furn_mats = Counter()
        struct_mats = Counter()
        for obj, counter in ((int_furn, furn_mats), (int_struct, struct_mats)):
            if obj is None:
                continue
            mw = obj.matrix_world
            me = obj.data
            mats = [m.name if m else "NONE" for m in me.materials]
            for p in me.polygons:
                c = mw @ p.center
                if z0 <= c.z <= z1:
                    u, v = world_to_uv(c.x, c.y)
                    if 3.2 <= u <= 7.8 and 13.8 <= v <= 18.2:
                        counter[mats[p.material_index] if p.material_index < len(mats) else "NONE"] += 1
        void_check[fl_name] = {
            "lights_in_region": fl_lights,
            "furn_polys_in_box": dict(furn_mats.most_common(10)),
            "struct_polys_in_box": dict(struct_mats.most_common(10)),
        }
    diag["dark_void_stair_north_region"] = void_check

    # 2. Check trim material polygons (crown, baseboard, wainscot, rail) across rooms
    if int_struct is not None:
        mw = int_struct.matrix_world
        me = int_struct.data
        mats = [m.name if m else "NONE" for m in me.materials]
        diag["int_structure_materials"] = mats

        # Inspect white/trim polygons in 2F SW Bedroom (u in [-0.5, 8.2], v in [0.0, 8.8], z in [3.7, 6.8])
        # Specifically look at crown heights (z > 6.2) and baseboard heights (z < 4.1)
        def trim_summary(u0, u1, v0, v1, z_base_max, z_crown_min, z_floor_min, z_floor_max):
            base_pts = []
            crown_pts = []
            for p in me.polygons:
                m = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                if not any(k in m.lower() for k in ("trim", "crown", "base", "white", "wood", "wainscot", "oak", "walnut", "mahogany")):
                    continue
                c = mw @ p.center
                if not (z_floor_min <= c.z <= z_floor_max):
                    continue
                u, v = world_to_uv(c.x, c.y)
                if not (u0 <= u <= u1 and v0 <= v <= v1):
                    continue
                if c.z <= z_base_max and ("trim" in m.lower() or "base" in m.lower() or "white" in m.lower()):
                    base_pts.append((round(u, 2), round(v, 2), round(c.z, 2), m))
                if c.z >= z_crown_min and ("trim" in m.lower() or "crown" in m.lower() or "white" in m.lower()):
                    crown_pts.append((round(u, 2), round(v, 2), round(c.z, 2), m))
            return {
                "base_polys": len(base_pts),
                "crown_polys": len(crown_pts),
                "crown_u_range": [min(x[0] for x in crown_pts), max(x[0] for x in crown_pts)] if crown_pts else None,
                "crown_v_range": [min(x[1] for x in crown_pts), max(x[1] for x in crown_pts)] if crown_pts else None,
                "base_u_range": [min(x[0] for x in base_pts), max(x[0] for x in base_pts)] if base_pts else None,
                "base_v_range": [min(x[1] for x in base_pts), max(x[1] for x in base_pts)] if base_pts else None,
            }

        diag["trim_coverage"] = {
            "1F_library_west_bay": trim_summary(-8.0, -1.5, 13.0, 22.0, 0.70, 3.25, 0.42, 3.60),
            "1F_chapter_room": trim_summary(-8.0, -0.5, 22.5, 34.0, 0.70, 3.25, 0.42, 3.60),
            "2F_sw_bedroom": trim_summary(-0.5, 8.0, 0.0, 8.6, 4.00, 6.20, 3.70, 6.60),
            "2F_north_corridor": trim_summary(-4.0, 0.5, 24.0, 39.5, 4.00, 6.20, 3.70, 6.60),
            "3F_stair_landing": trim_summary(2.5, 8.0, 9.5, 16.5, 7.20, 8.95, 6.90, 9.35),
        }

    # 3. Check Chapter Room table & chairs vs walls (u in [-7.5, 0.5], v in [23.0, 33.0], z in [0.45, 2.0])
    if int_furn is not None and ext_shell is not None:
        # Build BVH of Ext_Shell + Int_Structure in Chapter Room zone
        w_verts, w_polys = [], []
        v_off = 0
        for obj in (ext_shell, int_struct):
            if obj is None:
                continue
            mw = obj.matrix_world
            me = obj.data
            for v in me.vertices:
                w_verts.append(mw @ v.co)
            for p in me.polygons:
                w_polys.append([vi + v_off for vi in p.vertices])
            v_off += len(me.vertices)
        wall_bvh = BVHTree.FromPolygons(w_verts, w_polys)

        mw = int_furn.matrix_world
        me = int_furn.data
        mats = [m.name if m else "NONE" for m in me.materials]
        # Check chair/wood vertices in Chapter Room east/west edges
        chap_hits = []
        for p in me.polygons:
            c = mw @ p.center
            if not (0.55 <= c.z <= 1.40):
                continue
            u, v = world_to_uv(c.x, c.y)
            if not (-7.2 <= u <= -0.2 and 24.0 <= v <= 32.5):
                continue
            loc, norm, fi, dist = wall_bvh.find_nearest(c)
            if dist is not None and dist < 0.02:
                m = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                if any(k in m.lower() for k in ("chair", "leather", "wood", "oak", "walnut", "mahogany")):
                    chap_hits.append({"mat": m, "uvz": [round(u, 3), round(v, 3), round(c.z, 3)], "wall_dist_mm": round(dist * 1000.0, 1)})
        diag["chapter_room_chair_wall_proximity_lt_20mm"] = {
            "count": len(chap_hits),
            "samples": chap_hits[:15],
        }

    return diag


def setup_render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = (dev.type == 'METAL')
    except Exception as e:
        print("METAL warning:", e)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.samples = 40
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("_VerifierDaylightWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(220.0)
    bg.inputs["Strength"].default_value = 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(816.0, -396.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "_VerifierGround"
    gmat = bpy.data.materials.new("_VerifierGroundMat")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.24, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gmat)

    cam_d = bpy.data.cameras.new("_VerifierCam")
    cam_o = bpy.data.objects.new("_VerifierCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    return cam_o, gp


def aim_camera(cam_o, loc, target, lens=32.0):
    cam_o.location = Vector(loc)
    cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam_o.data.type = 'PERSP'
    cam_o.data.lens = lens
    cam_o.data.clip_start = 0.05
    cam_o.data.clip_end = 500.0


def render_probes(cam_o, ground_o):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    W = uv_to_world

    # Perspective exterior & interior diagnostic probes
    persp_views = [
        # Exterior verification (independent angles checking F01-F04)
        ("r03_ext_01_west_hero.png",           W(-27.0, 10.0, 7.5),   W(0.0, 18.5, 5.8),   32.0, 36, True),
        ("r03_ext_02_gable_bay_macro.png",     W(-17.5, 16.5, 11.2),  W(-5.5, 19.2, 11.0), 42.0, 40, True),
        ("r03_ext_03_portal_macro.png",        W(-5.2, 10.5, 2.2),    W(0.2, 10.5, 2.45),  42.0, 40, True),
        # Interior diagnostic probes targeting observed defects
        ("r03_int_01_2f_bedroom_crown.png",    W(2.4, 1.8, 5.25),     W(3.5, 7.8, 5.75),   22.0, 40, True),
        ("r03_int_02_2f_corridor_rails.png",   W(-1.8, 25.5, 5.25),   W(-2.3, 35.5, 5.35), 24.0, 40, True),
        ("r03_int_03_1f_library_trim_lamps.png", W(-1.2, 20.5, 1.55), W(-5.8, 16.0, 1.45), 24.0, 40, True),
        ("r03_int_04_1f_chapter_chair_trim.png", W(-5.2, 31.5, 1.55), W(-1.8, 25.0, 1.35), 24.0, 40, True),
        ("r03_int_05_3f_stair_landing.png",    W(6.2, 13.8, 8.20),    W(2.6, 10.5, 7.75),  22.0, 40, True),
        ("r03_int_09_2f_dark_void_probe.png",  W(5.6, 16.0, 5.15),    W(4.5, 14.2, 4.95),  20.0, 36, True),
    ]

    rendered = []
    for fname, loc, tgt, lens, spp, show_ground in persp_views:
        ground_o.hide_render = not show_ground
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 800
        scene.cycles.samples = spp
        aim_camera(cam_o, loc, tgt, lens=lens)
        out = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[PROBE] {fname} ({time.time() - t0:.1f}s)")
        rendered.append(out)

    # Full uncropped portrait orthographic cutaways (covering full v=-2..42, u=-10..13)
    ground_o.hide_render = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1440
    for fname, z_cut in [
        ("r03_int_06_full_cutaway_1f.png", 2.95),
        ("r03_int_07_full_cutaway_2f.png", 6.20),
        ("r03_int_08_full_cutaway_3f.png", 8.95),
    ]:
        cam_o.data.type = 'ORTHO'
        cam_o.data.ortho_scale = 48.0  # portrait height covers 48m (>42m full building length!)
        cam_o.location = W(1.2, 19.8, 35.0)
        cam_o.rotation_euler = (0.0, 0.0, THETA_RAD)
        cam_o.data.clip_start = 35.0 - z_cut
        cam_o.data.clip_end = 100.0
        scene.cycles.samples = 40
        out = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[PROBE] {fname} ({time.time() - t0:.1f}s)")
        rendered.append(out)

    return rendered


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get("AssetRoot_massing_beta_theta_pi_fid826")
    root_ok = (root is not None and root.type == 'EMPTY' and root.location.length < 1e-6)
    sole_col = bpy.data.collections.get("Asset_massing_beta_theta_pi_fid826")
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    stray = [o.name for o in bpy.data.objects if sole_col and o.name not in sole_col.objects]
    mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
    light_objs = [o for o in bpy.data.objects if o.type == 'LIGHT']
    bad_lights = [l.name for l in light_objs if l.data.type not in ('AREA', 'POINT') or l.visible_camera or l.visible_glossy or l.visible_transmission]
    unpacked_imgs = [i.name for i in bpy.data.images if i.packed_file is None]
    packed_imgs = [i.name for i in bpy.data.images if i.packed_file is not None]

    # GIS FID 826 wall vertex match check
    ext_shell = bpy.data.objects.get("Ext_Shell")
    ext_glass = bpy.data.objects.get("Ext_Glass")
    mw_s = ext_shell.matrix_world
    shell_xy = [(p.x, p.y) for v in ext_shell.data.vertices for p in [mw_s @ v.co] if p.z <= 9.45]
    max_gis_dev = 0.0
    for gx, gy in GIS_POLY_19:
        d = min(math.hypot(gx - sx, gy - sy) for sx, sy in shell_xy)
        if d > max_gis_dev:
            max_gis_dev = d

    # Materials check
    flat_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_mats.append(m.name)

    sat = run_sat_coplanar_audit(mesh_objs)
    shell_integrity = audit_centroid_referenced_normals_and_floating(mesh_objs)
    glazing = audit_glazing_3x3(ext_glass, mesh_objs)
    interior_diag = diagnose_interior_suspects()

    all_v = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
    bounds = {
        "x": [round(min(p.x for p in all_v), 4), round(max(p.x for p in all_v), 4)],
        "y": [round(min(p.y for p in all_v), 4), round(max(p.y for p in all_v), 4)],
        "z": [round(min(p.z for p in all_v), 4), round(max(p.z for p in all_v), 4)],
    }

    report = {
        "building_id": "massing_beta_theta_pi_fid826",
        "revision": "revision_r03",
        "asset_path": ASSET_PATH,
        "asset_sha256": sha,
        "bounds": bounds,
        "contract": {
            "scenes": scenes, "collections": colls, "root_ok": root_ok,
            "unparented": unparented, "stray": stray,
            "cameras": len(bpy.data.cameras), "fonts": len(bpy.data.fonts),
            "libs": len(bpy.data.libraries),
            "unpacked_imgs": unpacked_imgs,
            "packed_imgs": packed_imgs,
            "bad_lights": bad_lights,
            "lights_count": len(light_objs),
            "mesh_count": len(mesh_objs),
            "total_verts": len(all_v),
        },
        "gis_max_vertex_deviation_m": round(max_gis_dev, 5),
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_mats,
        "sat": sat,
        "shell_integrity": shell_integrity,
        "glazing": glazing,
        "interior_diagnostics": interior_diag,
    }

    cam_o, ground_o = setup_render_scene()
    report["probes_rendered"] = render_probes(cam_o, ground_o)

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("\n===== INDEPENDENT VERIFIER-1 r03 AUDIT SUMMARY =====")
    print(f"SHA256:  {sha}")
    print(f"GIS dev: {report['gis_max_vertex_deviation_m']} m")
    print(f"Contract: scenes={scenes}, colls={colls}, root_ok={root_ok}, cams={len(bpy.data.cameras)}, fonts={len(bpy.data.fonts)}, unpacked={len(unpacked_imgs)}, packed={len(packed_imgs)}, bad_lights={len(bad_lights)}")
    print(f"Materials: total={report['materials_total']}, flat_2node={len(flat_mats)}")
    print(f"SAT 4mm: {sat['same_facing_poly_pairs_4mm']} | SAT 6mm: {sat['same_facing_poly_pairs_6mm']}")
    print(f"Closed shells: {shell_integrity['closed_shells_checked']}, inverted={shell_integrity['inverted_closed_shells_count']}, floating_furn_groups={shell_integrity['floating_furniture_groups_gt_18mm']}")
    print(f"Glazing ({glazing['panes_checked']} panes): out={glazing['blocked_outward_count']}, in_strict={glazing['blocked_inward_strict_lt18cm_count']}, in_near={glazing['blocked_inward_near_lt45cm_count']}")
    print(f"Dark void check: {json.dumps(interior_diag['dark_void_stair_north_region'])}")
    print(f"Chapter chair wall proximity <20mm: {interior_diag.get('chapter_room_chair_wall_proximity_lt_20mm', {}).get('count')}")
    print(f"Saved report to {REPORT_PATH}")


if __name__ == "__main__":
    main()
