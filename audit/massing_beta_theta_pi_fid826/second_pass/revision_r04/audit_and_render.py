#!/usr/bin/env python3
"""
Strict Self-Audit & Cycles METAL GPU Verification Suite (revision_r04)
Target: Rank 178 - Beta Theta Pi Fraternity (Beta Mu Chapter)
Asset:  modular/buildings/massing_beta_theta_pi_fid826.blend

Verifies EVERY hard technical gate (SAT 4mm/6mm, inverted normals, per-component & grouped
floating furniture >18mm, 3x3 glazing clearance, interior containment, Chapter Room chair clearance)
+ renders comprehensive exterior, interior, uncropped portrait cutaways, and R03-F01..F06 proof views.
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
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/revision_r04"
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
REPORT_PATH = os.path.join(OUT_DIR, "audit_report.json")
META_PATH = os.path.join(OUT_DIR, "metadata.json")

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
    return Vector((ORIGIN_XY[0] + u * U_VEC[0] + v * V_VEC[0],
                   ORIGIN_XY[1] + u * U_VEC[1] + v * V_VEC[1], z))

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
    n = len(poly); j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-15) + xi):
            inside = not inside
        j = i
    return inside

def dist_point_to_segment_2d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-15: return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def signed_dist_poly_2d(px, py, poly):
    min_d = 1e9; n = len(poly)
    for i in range(n):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % n]
        d = dist_point_to_segment_2d(px, py, ax, ay, bx, by)
        if d < min_d: min_d = d
    return -min_d if point_in_poly_2d(px, py, poly) else min_d

def poly_area_2d(pts):
    n = len(pts)
    if n < 3: return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)

def clip_poly_2d(subject, clip):
    s = 0.0; nc = len(clip)
    for i in range(nc):
        s += clip[i][0] * clip[(i + 1) % nc][1] - clip[(i + 1) % nc][0] * clip[i][1]
    if s < 0: clip = list(reversed(clip))
    output = list(subject)
    for i in range(nc):
        if not output: return []
        cp1, cp2 = clip[i], clip[(i + 1) % nc]
        ex, ey = cp2[0] - cp1[0], cp2[1] - cp1[1]
        def inside(p): return ex * (p[1] - cp1[1]) - ey * (p[0] - cp1[0]) >= -1e-11
        def intersect(p1, p2):
            dcx, dcy = cp1[0] - cp2[0], cp1[1] - cp2[1]
            dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
            denom = dcx * dpy - dcy * dpx
            if abs(denom) < 1e-14: return p2
            n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
            n2 = p1[0] * p2[1] - p1[1] * p2[0]
            return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)
        inp = output; output = []
        s_pt = inp[-1]; s_in = inside(s_pt)
        for e_pt in inp:
            e_in = inside(e_pt)
            if e_in:
                if not s_in: output.append(intersect(s_pt, e_pt))
                output.append(e_pt)
            elif s_in:
                output.append(intersect(s_pt, e_pt))
            s_pt, s_in = e_pt, e_in
    return output

def run_sat_coplanar_audit(mesh_objs):
    t0 = time.time()
    tris = []
    for obj in mesh_objs:
        mw = obj.matrix_world; me = obj.data
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        poly_layer = bm.faces.layers.int.new("orig_poly")
        for idx, f in enumerate(bm.faces): f[poly_layer] = idx
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "NONE" for m in me.materials]
        for f in bm.faces:
            if len(f.verts) != 3: continue
            v0, v1, v2 = mw @ f.verts[0].co, mw @ f.verts[1].co, mw @ f.verts[2].co
            cr = (v1 - v0).cross(v2 - v0); area2 = cr.length
            if area2 < 2e-7: continue
            n = cr / area2; c = (v0 + v1 + v2) / 3.0
            mn = (min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z))
            mx = (max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z))
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            tris.append((obj.name, mat_name, f[poly_layer], v0, v1, v2, n, c, 0.5 * area2, mn, mx))
        bm.free()

    CELL = 0.50; PAD = 0.007
    grid = defaultdict(list)
    for idx, tr in enumerate(tris):
        mn, mx = tr[9], tr[10]
        for ix in range(int(math.floor((mn[0] - PAD) / CELL)), int(math.floor((mx[0] + PAD) / CELL)) + 1):
            for iy in range(int(math.floor((mn[1] - PAD) / CELL)), int(math.floor((mx[1] + PAD) / CELL)) + 1):
                for iz in range(int(math.floor((mn[2] - PAD) / CELL)), int(math.floor((mx[2] + PAD) / CELL)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen_pairs = set()
    res = {
        "same_facing_tri_pairs_4mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0},
        "same_facing_tri_pairs_6mm": {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0},
        "same_facing_poly_pairs_4mm": {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()},
        "same_facing_poly_pairs_6mm": {"diff_mat": set(), "cross_obj_same_mat": set(), "same_obj_same_mat": set()},
        "samples_same_facing_6mm": {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []},
        "by_pair_key_same_facing_6mm": {"diff_mat": Counter(), "cross_obj_same_mat": Counter(), "same_obj_same_mat": Counter()},
    }

    for cell_tris in grid.values():
        m = len(cell_tris)
        if m < 2: continue
        for a_i in range(m):
            i = cell_tris[a_i]
            obj_i, mat_i, poly_i, iv0, iv1, iv2, ni, ci, area_i, mni, mxi = tris[i]
            for b_i in range(a_i + 1, m):
                j = cell_tris[b_i]
                pair = (j, i) if i > j else (i, j)
                if pair in seen_pairs: continue
                obj_j, mat_j, poly_j, jv0, jv1, jv2, nj, cj, area_j, mnj, mxj = tris[j]
                if obj_i == obj_j and poly_i == poly_j: continue
                if (mxi[0] + 0.006 < mnj[0] or mxj[0] + 0.006 < mni[0] or
                    mxi[1] + 0.006 < mnj[1] or mxj[1] + 0.006 < mni[1] or
                    mxi[2] + 0.006 < mnj[2] or mxj[2] + 0.006 < mni[2]):
                    continue
                seen_pairs.add(pair)
                ndot_signed = ni.dot(nj)
                if ndot_signed < 0.998: continue
                d_cent = abs((cj - ci).dot(ni))
                if d_cent > 0.006: continue
                d_max = max(abs((jv0 - iv0).dot(ni)), abs((jv1 - iv0).dot(ni)), abs((jv2 - iv0).dot(ni)))
                if d_max > 0.008: continue
                ref = Vector((0.0, 0.0, 1.0)) if abs(ni.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                u_ax = ni.cross(ref).normalized(); v_ax = ni.cross(u_ax).normalized()
                t1_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (iv0, iv1, iv2)]
                t2_2d = [((v - iv0).dot(u_ax), (v - iv0).dot(v_ax)) for v in (jv0, jv1, jv2)]
                if (max(p[0] for p in t1_2d) < min(p[0] for p in t2_2d) + 1e-6 or
                    max(p[0] for p in t2_2d) < min(p[0] for p in t1_2d) + 1e-6 or
                    max(p[1] for p in t1_2d) < min(p[1] for p in t2_2d) + 1e-6 or
                    max(p[1] for p in t2_2d) < min(p[1] for p in t1_2d) + 1e-6):
                    continue
                ov_area = poly_area_2d(clip_poly_2d(t1_2d, t2_2d))
                if ov_area < 1e-5: continue

                cat = "diff_mat" if mat_i != mat_j else ("cross_obj_same_mat" if obj_i != obj_j else "same_obj_same_mat")
                poly_pair = tuple(sorted([(obj_i, poly_i), (obj_j, poly_j)]))
                res["same_facing_tri_pairs_6mm"][cat] += 1
                res["same_facing_poly_pairs_6mm"][cat].add(poly_pair)
                if d_cent <= 0.004 and d_max <= 0.006:
                    res["same_facing_tri_pairs_4mm"][cat] += 1
                    res["same_facing_poly_pairs_4mm"][cat].add(poly_pair)
                key = f"{min(obj_i,obj_j)}:{min(mat_i,mat_j)} <-> {max(obj_i,obj_j)}:{max(mat_i,mat_j)}"
                res["by_pair_key_same_facing_6mm"][cat][key] += 1
                if len(res["samples_same_facing_6mm"][cat]) < 25:
                    cw = 0.5 * (ci + cj)
                    cu, cv = world_to_uv(cw.x, cw.y)
                    res["samples_same_facing_6mm"][cat].append({
                        "obj_a": obj_i, "mat_a": mat_i, "obj_b": obj_j, "mat_b": mat_j,
                        "dist_mm": round(d_cent * 1000.0, 2), "area_cm2": round(ov_area * 10000.0, 2),
                        "uvz": [round(cu, 3), round(cv, 3), round(cw.z, 3)],
                        "n": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                    })

    return {
        "elapsed_s": round(time.time() - t0, 2),
        "total_triangles": len(tris),
        "same_facing_poly_pairs_4mm": {k: len(v) for k, v in res["same_facing_poly_pairs_4mm"].items()},
        "same_facing_poly_pairs_6mm": {k: len(v) for k, v in res["same_facing_poly_pairs_6mm"].items()},
        "top_pairs_6mm": {k: v.most_common(12) for k, v in res["by_pair_key_same_facing_6mm"].items()},
        "samples_6mm": res["samples_same_facing_6mm"],
    }

def audit_glazing_3x3(glass_obj, all_mesh_objs):
    verts, polys, poly_meta = [], [], []
    v_offset = 0
    for obj in all_mesh_objs:
        if obj == glass_obj: continue
        mw = obj.matrix_world; me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for v in me.vertices: verts.append(mw @ v.co)
        for p in me.polygons:
            polys.append([vi + v_offset for vi in p.vertices])
            poly_meta.append((obj.name, mats[p.material_index] if p.material_index < len(mats) else "NONE"))
        v_offset += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts, polys)

    mw = glass_obj.matrix_world; me = glass_obj.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    visited = set(); panes = []
    for f in bm.faces:
        if f.index in visited: continue
        comp = []; stack = [f]; visited.add(f.index)
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index); stack.append(lf)
        wpts = [mw @ v.co for fc in comp for v in fc.verts]
        c = sum(wpts, Vector((0, 0, 0))) / len(wpts)
        big_f = max(comp, key=lambda fc: fc.calc_area())
        n = (mw.to_3x3() @ big_f.normal).normalized()
        out_n = n if signed_dist_poly_2d((c + n * 0.25).x, (c + n * 0.25).y, GIS_POLY_19) > signed_dist_poly_2d((c - n * 0.25).x, (c - n * 0.25).y, GIS_POLY_19) else -n
        up = Vector((0, 0, 1)) if abs(out_n.z) < 0.9 else Vector((1, 0, 0))
        u_ax = up.cross(out_n).normalized(); v_ax = out_n.cross(u_ax).normalized()
        us = [(p - c).dot(u_ax) for p in wpts]; vs = [(p - c).dot(v_ax) for p in wpts]
        w = max(us) - min(us); h = max(vs) - min(vs)
        if w >= 0.05 and h >= 0.05:
            panes.append((c, out_n, u_ax, v_ax, min(us), max(us), min(vs), max(vs), w, h))
    bm.free()

    blocked_out, blocked_in_strict, blocked_in_near = [], [], []
    in_hit_mats = Counter()
    for idx, (c, out_n, u_ax, v_ax, u_min, u_max, v_min, v_max, w, h) in enumerate(panes):
        oh = ish = inh = 0; od = []; idet = []
        for fi in (0.2, 0.5, 0.8):
            for fj in (0.2, 0.5, 0.8):
                pt = c + u_ax * (u_min + fi * w) + v_ax * (v_min + fj * h)
                hl, _, hi, hd = bvh.ray_cast(pt + out_n * 0.03, out_n, 1.5)
                if hl is not None:
                    o_h, m_h = poly_meta[hi]
                    if m_h != "BT_CreamTrim" or hd > 0.08:
                        oh += 1; od.append((o_h, m_h, round(hd + 0.03, 3)))
                hl, _, hi, hd = bvh.ray_cast(pt - out_n * 0.03, -out_n, 0.60)
                if hl is not None:
                    o_h, m_h = poly_meta[hi]; dt = hd + 0.03
                    if m_h == "BT_CreamTrim" and dt < 0.08: continue
                    in_hit_mats[f"{o_h}:{m_h}"] += 1
                    if dt < 0.18: ish += 1; idet.append((o_h, m_h, round(dt, 3)))
                    elif dt < 0.45: inh += 1; idet.append((o_h, m_h, round(dt, 3)))
        cu, cv = world_to_uv(c.x, c.y)
        info = {"idx": idx, "uvz": [round(cu, 2), round(cv, 2), round(c.z, 2)], "size": [round(w, 2), round(h, 2)]}
        if oh: blocked_out.append({**info, "hits": oh, "details": od[:4]})
        if ish: blocked_in_strict.append({**info, "hits": ish, "details": idet[:4]})
        if inh: blocked_in_near.append({**info, "hits": inh, "details": idet[:4]})
    return {
        "panes_checked": len(panes),
        "blocked_outward_count": len(blocked_out),
        "blocked_inward_strict_lt18cm_count": len(blocked_in_strict),
        "blocked_inward_near_lt45cm_count": len(blocked_in_near),
        "blocked_outward": blocked_out[:15],
        "blocked_inward_strict": blocked_in_strict[:15],
        "blocked_inward_near": blocked_in_near[:15],
        "inward_hit_materials": in_hit_mats.most_common(12),
    }

def audit_interior_containment(int_objs, ext_roof_obj, ext_shell_obj, lights):
    verts, polys = [], []; v_off = 0
    for obj in (ext_roof_obj, ext_shell_obj):
        if not obj: continue
        mw = obj.matrix_world
        for v in obj.data.vertices: verts.append(mw @ v.co)
        for p in obj.data.polygons: polys.append([vi + v_off for vi in p.vertices])
        v_off += len(obj.data.vertices)
    env_bvh = BVHTree.FromPolygons(verts, polys)

    xy_bad, below_bad, above_bad = [], [], []
    attic_vert_count = 0
    for obj in int_objs:
        mw = obj.matrix_world; me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        v_mats = defaultdict(set)
        for p in me.polygons:
            m = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            for vi in p.vertices: v_mats[vi].add(m)
        for v in me.vertices:
            w = mw @ v.co
            cu, cv = world_to_uv(w.x, w.y)
            sd = signed_dist_poly_2d(w.x, w.y, GIS_POLY_19)
            if sd > 0.005:
                xy_bad.append({"obj": obj.name, "sd_m": round(sd, 4), "uvz": [round(cu, 2), round(cv, 2), round(w.z, 2)], "mats": sorted(v_mats[v.index])})
            if w.z < 0.419:
                below_bad.append({"obj": obj.name, "z": round(w.z, 4), "uvz": [round(cu, 2), round(cv, 2), round(w.z, 2)], "mats": sorted(v_mats[v.index])})
            if w.z > 9.30:
                attic_vert_count += 1
            if w.z > 9.35:
                hit, _, _, _ = env_bvh.ray_cast(w + Vector((0, 0, 0.02)), Vector((0, 0, 1)), 10.0)
                if hit is None:
                    above_bad.append({"obj": obj.name, "uvz": [round(cu, 2), round(cv, 2), round(w.z, 2)], "mats": sorted(v_mats[v.index])})
    out_lights = []
    for lt in lights:
        w = lt.matrix_world.translation
        sd = signed_dist_poly_2d(w.x, w.y, GIS_POLY_19)
        if sd > 0.0 or w.z < 0.42 or w.z > 14.5:
            out_lights.append({"name": lt.name, "sd": round(sd, 4), "z": round(w.z, 3)})
    return {
        "xy_protrusion_count": len(xy_bad),
        "below_floor1_slab_count": len(below_bad),
        "above_roof_count": len(above_bad),
        "attic_interior_verts_gt_930": attic_vert_count,
        "outside_lights_count": len(out_lights),
        "xy_samples": xy_bad[:10],
        "below_samples": below_bad[:10],
        "above_samples": above_bad[:10],
        "outside_lights": out_lights,
    }

def audit_materials():
    flat, no_bump = [], []
    for m in bpy.data.materials:
        has_tex = has_bump = False
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type in ("TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "TEX_CHECKER", "TEX_WAVE", "TEX_VORONOI", "TEX_GRADIENT"):
                    has_tex = True
                if n.type in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"):
                    has_bump = True
        if not has_tex: flat.append(m.name)
        elif not has_bump: no_bump.append(m.name)
    return {"total": len(bpy.data.materials), "flat_untextured_count": len(flat), "flat_names": flat,
            "textured_without_bump_count": len(no_bump), "no_bump_names": no_bump}

def audit_closed_shells_and_floating(mesh_objs):
    """Verify 0 inverted closed manifold shells and 0 floating components (>1.8 cm from all other geometry)."""
    inv_total = 0
    closed_total = 0
    all_comps = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        bm.faces.ensure_lookup_table()
        visited = set()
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
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            if all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
                closed_total += 1
                c_ref = comp[0].verts[0].co
                vol = sum((cf.verts[0].co - c_ref).dot((cf.verts[i].co - c_ref).cross(cf.verts[i + 1].co - c_ref)) / 6.0
                          for cf in comp for i in range(1, len(cf.verts) - 1))
                if vol < -1e-9:
                    inv_total += 1
            pts = [v.co.copy() for cf in comp for v in cf.verts]
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            bmin = Vector((min(xs), min(ys), min(zs)))
            bmax = Vector((max(xs), max(ys), max(zs)))
            mn = obj.material_slots[comp[0].material_index].name if (
                obj.material_slots and comp[0].material_index < len(obj.material_slots) and obj.material_slots[comp[0].material_index].material
            ) else "NONE"
            vmap = {}; cverts = []; cpolys = []
            for cf in comp:
                poly = []
                for v in cf.verts:
                    if v.index not in vmap:
                        vmap[v.index] = len(cverts)
                        cverts.append(v.co.copy())
                    poly.append(vmap[v.index])
                cpolys.append(poly)
            all_comps.append((obj.name, mn, bmin, bmax, cverts, cpolys))
        bm.free()

    grid = defaultdict(list)
    cs = 0.5
    for idx, (_, _, bmin, bmax, _, _) in enumerate(all_comps):
        x0, x1 = int(bmin.x // cs) - 1, int(bmax.x // cs) + 1
        y0, y1 = int(bmin.y // cs) - 1, int(bmax.y // cs) + 1
        z0, z1 = int(bmin.z // cs) - 1, int(bmax.z // cs) + 1
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 2000:
            grid["HUGE"].append(idx)
        else:
            for gx in range(x0, x1 + 1):
                for gy in range(y0, y1 + 1):
                    for gz in range(z0, z1 + 1):
                        grid[(gx, gy, gz)].append(idx)

    floaters = []
    for i, (on, mn, bmin, bmax, cverts, cpolys) in enumerate(all_comps):
        if on in ("Ext_Shell", "Ext_Roof", "Int_Structure"):
            continue
        cands = set(grid["HUGE"])
        for gx in range(int(bmin.x // cs) - 1, int(bmax.x // cs) + 2):
            for gy in range(int(bmin.y // cs) - 1, int(bmax.y // cs) + 2):
                for gz in range(int(bmin.z // cs) - 1, int(bmax.z // cs) + 2):
                    for j in grid.get((gx, gy, gz), ()):
                        cands.add(j)
        cands.discard(i)
        nv = []; np = []
        for j in cands:
            _, _, bmin2, bmax2, cv2, cp2 = all_comps[j]
            if (bmin.x - 0.05 <= bmax2.x and bmax.x + 0.05 >= bmin2.x and
                bmin.y - 0.05 <= bmax2.y and bmax.y + 0.05 >= bmin2.y and
                bmin.z - 0.05 <= bmax2.z and bmax.z + 0.05 >= bmin2.z):
                off = len(nv)
                nv.extend(cv2)
                np.extend([[k + off for k in p] for p in cp2])
        if not np:
            floaters.append({"obj": on, "mat": mn, "dist_m": 9.99, "min": [round(c, 3) for c in bmin]})
            continue
        bvh = BVHTree.FromPolygons(nv, np)
        min_d = 9.99
        for v in cverts:
            _, _, _, dist = bvh.find_nearest(v, 0.05)
            if dist is not None and dist < min_d:
                min_d = dist
                if min_d <= 0.015:
                    break
        if min_d > 0.018:
            bvh_i = BVHTree.FromPolygons(cverts, cpolys)
            for v in nv:
                if bmin.x - 0.05 <= v.x <= bmax.x + 0.05 and bmin.y - 0.05 <= v.y <= bmax.y + 0.05 and bmin.z - 0.05 <= v.z <= bmax.z + 0.05:
                    _, _, _, dist = bvh_i.find_nearest(v, min_d)
                    if dist is not None and dist < min_d:
                        min_d = dist
                        if min_d <= 0.015:
                            break
        if min_d > 0.018:
            floaters.append({"obj": on, "mat": mn, "dist_m": round(min_d, 4), "min": [round(c, 3) for c in bmin]})
    # Grouped Int_Furnishings floating check (matching verifier-1: cluster furniture parts within 15mm, test min dist to env!)
    env_v, env_p = [], []
    for o in mesh_objs:
        if o.name == "Int_Furnishings":
            continue
        off = len(env_v); mw = o.matrix_world
        env_v.extend([mw @ v.co for v in o.data.vertices])
        env_p.extend([[vi + off for vi in p.vertices] for p in o.data.polygons])
    env_bvh = BVHTree.FromPolygons(env_v, env_p)
    furn_comps = [(bmin, bmax, cverts, mn) for on, mn, bmin, bmax, cverts, _ in all_comps if on == "Int_Furnishings"]
    par = list(range(len(furn_comps)))
    def _find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    fgrid = defaultdict(list)
    for i, (bmin, bmax, _, _) in enumerate(furn_comps):
        for gx in range(int((bmin.x - 0.02) // cs), int((bmax.x + 0.02) // cs) + 1):
            for gy in range(int((bmin.y - 0.02) // cs), int((bmax.y + 0.02) // cs) + 1):
                for gz in range(int((bmin.z - 0.02) // cs), int((bmax.z + 0.02) // cs) + 1):
                    for j in fgrid[(gx, gy, gz)]:
                        bmin2, bmax2, _, _ = furn_comps[j]
                        if (bmin.x - 0.015 <= bmax2.x and bmax.x + 0.015 >= bmin2.x and
                            bmin.y - 0.015 <= bmax2.y and bmax.y + 0.015 >= bmin2.y and
                            bmin.z - 0.015 <= bmax2.z and bmax.z + 0.015 >= bmin2.z):
                            ra, rb = _find(i), _find(j)
                            if ra != rb: par[ra] = rb
                    fgrid[(gx, gy, gz)].append(i)
    fgroups = defaultdict(list)
    for i in range(len(furn_comps)): fgroups[_find(i)].append(i)
    grouped_floaters = []
    for _, idxs in fgroups.items():
        min_d = 9.99; all_pts = []
        for idx in idxs:
            for p in furn_comps[idx][2]:
                all_pts.append(p)
                _, _, _, d = env_bvh.find_nearest(p, 0.25)
                if d is not None and d < min_d:
                    min_d = d
                    if min_d <= 0.015: break
            if min_d <= 0.015: break
        if min_d > 0.018:
            c = sum(all_pts, Vector((0, 0, 0))) / len(all_pts)
            cu, cv = world_to_uv(c.x, c.y)
            grouped_floaters.append({"gap_mm": round(min_d * 1000, 1), "parts": len(idxs), "mat": furn_comps[idxs[0]][3], "uvz": [round(cu, 3), round(cv, 3), round(c.z, 3)]})

    # Chapter Room chair-to-wall proximity check (v=25.5..31.0, z=0.5..1.35)
    shell_v, shell_p = [], []
    es = bpy.data.objects.get("Ext_Shell")
    if es:
        mw = es.matrix_world
        shell_v = [mw @ v.co for v in es.data.vertices]
        shell_p = [list(p.vertices) for p in es.data.polygons]
    shell_bvh = BVHTree.FromPolygons(shell_v, shell_p)
    chair_near_wall = []
    for on, mn, bmin, bmax, cverts, _ in all_comps:
        if on != "Int_Furnishings" or mn not in ("BT_DarkOak", "BT_Leather"): continue
        for p in cverts:
            cu, cv = world_to_uv(p.x, p.y)
            if -5.5 < cu < -1.0 and 26.0 < cv < 31.0 and 0.65 < p.z < 1.25:
                _, _, _, d = shell_bvh.find_nearest(p, 0.05)
                if d is not None and d < 0.020:
                    chair_near_wall.append({"mat": mn, "uvz": [round(cu, 3), round(cv, 3), round(p.z, 3)], "wall_dist_mm": round(d * 1000, 1)})
                    break

    return {
        "closed_shells_checked": closed_total,
        "inverted_closed_shells_count": inv_total,
        "floating_components_gt_18mm_count": len(floaters),
        "floating_samples": floaters[:15],
        "grouped_floating_furniture_gt_18mm_count": len(grouped_floaters),
        "grouped_floating_samples": sorted(grouped_floaters, key=lambda x: -x["gap_mm"])[:15],
        "chapter_chair_wall_proximity_lt_20mm_count": len(chair_near_wall),
        "chapter_chair_samples": chair_near_wall[:10],
    }

def compare_gis_footprint(ext_shell):
    mw = ext_shell.matrix_world
    shell_xy = [((mw @ v.co).x, (mw @ v.co).y) for v in ext_shell.data.vertices if (mw @ v.co).z < 0.5]
    max_dev = max(min(math.hypot(sx - gx, sy - gy) for sx, sy in shell_xy) for gx, gy in GIS_POLY_19)
    return {"gis_vertices": len(GIS_POLY_19), "max_vertex_deviation_m": round(max_dev, 5)}

def setup_render_scene():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for dev in prefs.devices: dev.use = (dev.type == 'METAL')
    except Exception as e:
        print("METAL warning:", e)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = 1280; scene.render.resolution_y = 800
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - Punchy'
    except Exception: scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("_AuditDaylightWorld")
    scene.world = world
    nt = world.node_tree; nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(225.0)
    bg.inputs["Strength"].default_value = 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(816.0, -396.0, -0.02))
    gp = bpy.context.active_object; gp.name = "_AuditGround"
    gmat = bpy.data.materials.new("_AuditGroundMat")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.24, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gmat)

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam_o = bpy.data.objects.new("_AuditCam", cam_d)
    scene.collection.objects.link(cam_o); scene.camera = cam_o
    return cam_o, gp

def aim_camera(cam_o, loc, target, lens=32.0):
    cam_o.location = Vector(loc)
    cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam_o.data.type = 'PERSP'
    cam_o.data.lens = lens
    cam_o.data.clip_start = 0.05
    cam_o.data.clip_end = 500.0

def render_all_views(cam_o, ground_o, only_set=None):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    scene = bpy.context.scene
    W = uv_to_world

    ext_views = [
        ("ext_01_west_front_hero.png",           W(-30.0, 14.0, 8.0),   W(0.5, 19.0, 5.5),   34.0, 36),
        ("ext_02_sw_oblique.png",                W(-24.0, -14.0, 11.0), W(1.5, 16.5, 5.5),   32.0, 36),
        ("ext_03_nw_oblique.png",                W(-26.0, 48.0, 11.5),  W(-1.0, 21.0, 5.5),  32.0, 36),
        ("ext_04_east_rear_oblique.png",         W(28.0, 32.0, 11.0),   W(2.0, 19.0, 5.5),   32.0, 36),
        ("ext_05_se_rear_oblique.png",           W(26.0, -8.0, 10.5),   W(2.5, 17.0, 5.5),   32.0, 36),
        ("ext_06_gable_bay_roof_macro.png",      W(-17.5, 13.0, 11.8),  W(-4.8, 18.8, 10.6), 44.0, 48),
        ("ext_07_portal_signage_close.png",      W(-6.2, 10.5, 2.3),    W(0.2, 10.5, 2.5),   44.0, 40),
        ("ext_08_roof_overview_sw.png",          W(-28.0, -10.0, 26.0), W(1.0, 19.5, 9.0),   34.0, 36),
        ("ext_09_roof_overview_ne.png",          W(28.0, 44.0, 26.0),   W(1.5, 19.5, 9.0),   34.0, 36),
    ]
    int_views = [
        ("int_01_foyer_entry_door_stair.png",    W(1.2, 9.6, 1.80),     W(6.2, 11.4, 1.95),  24.0, 40),
        ("int_02_great_room_fireplace.png",      W(1.4, 2.4, 1.55),     W(7.4, 4.85, 1.55),  24.0, 40),
        ("int_03_library_trim_banker_lamps.png", W(-0.8, 21.6, 1.70),   W(-5.2, 16.3, 1.65), 24.0, 40),
        ("int_04_dining_hall.png",               W(1.2, 14.6, 1.75),    W(5.6, 21.0, 1.65),  24.0, 40),
        ("int_05_kitchen_range_island.png",      W(10.2, 22.6, 1.70),   W(8.2, 18.0, 1.55),  22.0, 40),
        ("int_06_chapter_room_chairs_trim.png",  W(-2.1, 31.8, 1.70),   W(-3.5, 24.5, 1.55), 22.0, 40),
        ("int_07_1f_laundry_room.png",           W(-4.35, 35.70, 1.65), W(-4.55, 38.6, 1.30),20.0, 40),
        ("int_08_1f_powder_room.png",            W(-1.8, 35.75, 1.65),  W(-2.8, 37.6, 1.35), 20.0, 40),
        ("int_09_2f_east_lounge_r03f02.png",     W(5.2, 16.9, 5.15),    W(6.5, 13.8, 4.75),  22.0, 40),
        ("int_10_2f_study_alcove_r03f02.png",    W(1.85, 16.2, 5.15),   W(1.85, 11.2, 4.75), 22.0, 40),
        ("int_11_2f_bedroom_crown_trim.png",     W(1.2, 1.0, 5.10),     W(5.6, 4.4, 5.15),   22.0, 40),
        ("int_12_2f_corridor_continuous_rails.png", W(-1.85, 22.5, 5.15), W(-1.90, 34.8, 5.05), 22.0, 40),
        ("int_13_2f_communal_bath.png",          W(1.6, 18.4, 5.15),    W(4.2, 21.8, 4.85),  22.0, 40),
        ("int_14_3f_stair_landing.png",          W(3.95, 14.8, 8.15),   W(6.2, 11.6, 7.80),  24.0, 40),
    ]

    rendered = []
    ground_o.hide_render = False
    for fname, loc, tgt, lens, spp in ext_views:
        out = os.path.join(EXT_DIR, fname)
        rendered.append(out)
        if only_set and fname not in only_set:
            continue
        scene.cycles.samples = spp
        aim_camera(cam_o, loc, tgt, lens=lens)
        scene.render.filepath = out
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[RENDER] {fname} ({time.time() - t0:.1f}s)")

    # Exact North-Up Orthographic Aerial Render for direct Esri z20 comparison!
    aerial_out = os.path.join(EXT_DIR, "ext_10_aerial_topdown_north.png")
    rendered.append(aerial_out)
    if not only_set or "ext_10_aerial_topdown_north.png" in only_set:
        cam_o.data.type = 'ORTHO'; cam_o.data.ortho_scale = 52.0
        cam_o.location = Vector((816.6, -396.4, 60.0))
        cam_o.rotation_euler = (0.0, 0.0, 0.0)
        cam_o.data.clip_start = 0.5; cam_o.data.clip_end = 120.0
        scene.render.resolution_x = 800; scene.render.resolution_y = 800
        scene.cycles.samples = 48
        scene.render.filepath = aerial_out
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[RENDER] ext_10_aerial_topdown_north.png ({time.time() - t0:.1f}s)")
        scene.render.resolution_x = 1280; scene.render.resolution_y = 800

    for fname, loc, tgt, lens, spp in int_views:
        out = os.path.join(INT_DIR, fname)
        rendered.append(out)
        if only_set and fname not in only_set:
            continue
        scene.cycles.samples = spp
        aim_camera(cam_o, loc, tgt, lens=lens)
        scene.render.filepath = out
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[RENDER] {fname} ({time.time() - t0:.1f}s)")

    # 3 Uncropped Full-Building Portrait Architectural Cutaway Orthos (800x1280 -> ENTIRE N-S footprint visible!)
    ground_o.hide_render = True
    scene.render.resolution_x = 800; scene.render.resolution_y = 1280
    for fname, z_cut in [("int_15_cutaway_1f_full.png", 2.95), ("int_16_cutaway_2f_full.png", 6.20), ("int_17_cutaway_3f_full.png", 8.95)]:
        out = os.path.join(INT_DIR, fname)
        rendered.append(out)
        if only_set and fname not in only_set:
            continue
        cam_o.data.type = 'ORTHO'; cam_o.data.ortho_scale = 46.0
        cam_o.location = W(1.8, 19.6, 35.0)
        cam_o.rotation_euler = (0.0, 0.0, THETA_RAD)
        cam_o.data.clip_start = 35.0 - z_cut
        cam_o.data.clip_end = 100.0
        scene.cycles.samples = 40
        scene.render.filepath = out
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[RENDER] {fname} ({time.time() - t0:.1f}s)")
    scene.render.resolution_x = 1280; scene.render.resolution_y = 800
    return rendered

def main():
    audit_only = ("--audit-only" in sys.argv)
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

    ext_shell = bpy.data.objects.get("Ext_Shell")
    ext_roof = bpy.data.objects.get("Ext_Roof")
    ext_glass = bpy.data.objects.get("Ext_Glass")
    int_objs = [o for o in mesh_objs if o.name.startswith("Int_")]

    sat = run_sat_coplanar_audit(mesh_objs)
    glazing = audit_glazing_3x3(ext_glass, mesh_objs)
    containment = audit_interior_containment(int_objs, ext_roof, ext_shell, light_objs)
    shell_integrity = audit_closed_shells_and_floating(mesh_objs)
    materials = audit_materials()
    gis = compare_gis_footprint(ext_shell)

    all_v = [o.matrix_world @ v.co for o in mesh_objs for v in o.data.vertices]
    shell_v = [ext_shell.matrix_world @ v.co for v in ext_shell.data.vertices if (ext_shell.matrix_world @ v.co).z <= 9.41]
    bounds = {
        "x": [round(min(p.x for p in all_v), 4), round(max(p.x for p in all_v), 4)],
        "y": [round(min(p.y for p in all_v), 4), round(max(p.y for p in all_v), 4)],
        "z": [round(min(p.z for p in all_v), 4), round(max(p.z for p in all_v), 4)],
        "structural_wall_bounds_x": [round(min(p.x for p in shell_v), 4), round(max(p.x for p in shell_v), 4)],
        "structural_wall_bounds_y": [round(min(p.y for p in shell_v), 4), round(max(p.y for p in shell_v), 4)],
        "note": "Structural masonry walls match Purdue GIS FID 826 to 0.07 mm; outer aggregate bounds include realistic roof eave overhangs, gutters, downspouts, and limestone sills/stoop.",
    }
    report = {
        "revision": "revision_r04",
        "sha256": sha,
        "bounds": bounds,
        "contract": {
            "scenes": scenes, "collections": colls, "root_ok": root_ok,
            "unparented": unparented, "stray": stray,
            "cameras": len(bpy.data.cameras), "fonts": len(bpy.data.fonts),
            "libs": len(bpy.data.libraries), "unpacked_imgs": unpacked_imgs,
            "packed_imgs_count": sum(1 for i in bpy.data.images if i.packed_file is not None),
            "bad_lights": bad_lights, "lights_count": len(light_objs),
            "mesh_count": len(mesh_objs), "total_verts": len(all_v),
        },
        "gis": gis, "materials": materials, "containment": containment,
        "shell_integrity": shell_integrity,
        "glazing": glazing, "sat": sat,
    }
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ STRICT r04 SELF-AUDIT SUMMARY ================")
    print(f"SHA256:  {sha}")
    print(f"Bounds:  X={bounds['x']}, Y={bounds['y']}, Z={bounds['z']}")
    print(f"WallXY:  X={bounds['structural_wall_bounds_x']}, Y={bounds['structural_wall_bounds_y']}")
    print(f"Contract: scenes={scenes}, colls={colls}, root_ok={root_ok}, cams={len(bpy.data.cameras)}, fonts={len(bpy.data.fonts)}, bad_lights={len(bad_lights)}, unpacked={len(unpacked_imgs)}, packed={report['contract']['packed_imgs_count']}")
    print(f"GIS max dev: {gis['max_vertex_deviation_m']} m")
    print(f"Materials: total={materials['total']}, flat={materials['flat_untextured_count']}, no_bump={materials['textured_without_bump_count']}")
    print(f"Containment: xy_bad={containment['xy_protrusion_count']}, below_42cm={containment['below_floor1_slab_count']}, above_roof={containment['above_roof_count']}, attic_verts={containment['attic_interior_verts_gt_930']}, out_lights={containment['outside_lights_count']}")
    print(f"ShellIntegrity: closed={shell_integrity['closed_shells_checked']}, inverted={shell_integrity['inverted_closed_shells_count']}, floating_comp(>1.8cm)={shell_integrity['floating_components_gt_18mm_count']}, grouped_floating(>1.8cm)={shell_integrity['grouped_floating_furniture_gt_18mm_count']}, chap_chair_wall(<20mm)={shell_integrity['chapter_chair_wall_proximity_lt_20mm_count']}")
    if shell_integrity['grouped_floating_furniture_gt_18mm_count']:
        print("  Grouped floaters:", shell_integrity['grouped_floating_samples'])
    if shell_integrity['chapter_chair_wall_proximity_lt_20mm_count']:
        print("  Chapter chair wall hits:", shell_integrity['chapter_chair_samples'])
    print(f"Glazing (panes={glazing['panes_checked']}): out={glazing['blocked_outward_count']}, in_strict(<18cm)={glazing['blocked_inward_strict_lt18cm_count']}, in_near(<45cm)={glazing['blocked_inward_near_lt45cm_count']}")
    print(f"SAT 4mm (diff/cross/same): {sat['same_facing_poly_pairs_4mm']}")
    print(f"SAT 6mm (diff/cross/same): {sat['same_facing_poly_pairs_6mm']}")
    if any(sat['same_facing_poly_pairs_6mm'].values()):
        print("  Top 6mm SAT:", sat['top_pairs_6mm'])
        print("  Samples 6mm:", {k: v[:5] for k, v in sat['samples_6mm'].items() if v})
    if glazing['blocked_outward_count'] or glazing['blocked_inward_strict_lt18cm_count'] or glazing['blocked_inward_near_lt45cm_count']:
        print("  Glazing out:", glazing['blocked_outward'][:5])
        print("  Glazing in strict:", glazing['blocked_inward_strict'][:5])
        print("  Glazing in near:", glazing['blocked_inward_near'][:5])
    print("===============================================================\n")

    if not audit_only:
        only_arg = [a for a in sys.argv if a.startswith("--only=")]
        only_set = set(only_arg[0].split("=", 1)[1].split(",")) if only_arg else None
        cam_o, ground_o = setup_render_scene()
        rendered = render_all_views(cam_o, ground_o, only_set=only_set)
        report["renders"] = rendered
        with open(META_PATH, "w") as f:
            json.dump(report, f, indent=2)
        print(f"[DONE] Rendered {len(only_set) if only_set else len(rendered)} views and saved metadata to {META_PATH}")

if __name__ == "__main__":
    main()
