#!/usr/bin/env python3
"""
Independent Second-Pass Visual & Technical Review Script (review_r01)
Target: Rank 186 — Sigma Alpha Epsilon Fraternity (Indiana Beta Chapter)
Asset:  modular/buildings/massing_sigma_alpha_epsilon_fid849.blend

Performs completely independent technical verification & Cycles METAL GPU probe rendering.
Does NOT modify the target .blend file or any project asset.
"""

import os
import sys
import json
import math
import time
import hashlib
from collections import defaultdict

import bpy
import bmesh
import mathutils
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET_PATH = os.path.join(ROOT_DIR, "modular/buildings/massing_sigma_alpha_epsilon_fid849.blend")
BASELINE_PATH = os.path.join(ROOT_DIR, "audit/massing_sigma_alpha_epsilon_fid849/second_pass/baseline/baseline.blend")
MANIFEST_PATH = os.path.join(ROOT_DIR, "modular/manifest.json")
REVIEW_DIR = os.path.join(ROOT_DIR, "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r01")
RENDERS_DIR = os.path.join(REVIEW_DIR, "renders")
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")

EXPECTED_SHA256 = "827c658b8e3ce41a9d027d1cdf8f0da693c5f699acbde13db060839724fbd4f5"
EXPECTED_SCENE = "Building_massing_sigma_alpha_epsilon_fid849"
EXPECTED_COLLECTION = "Asset_massing_sigma_alpha_epsilon_fid849"
EXPECTED_ROOT = "AssetRoot_massing_sigma_alpha_epsilon_fid849"

os.makedirs(RENDERS_DIR, exist_ok=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_baseline_info():
    """Open baseline.blend first to extract exact baseline world bounds & 16-vertex GIS footprint."""
    bpy.ops.wm.open_mainfile(filepath=BASELINE_PATH)
    verts_xy = []
    min_pt = [1e9, 1e9, 1e9]
    max_pt = [-1e9, -1e9, -1e9]
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            for i in range(3):
                if w[i] < min_pt[i]:
                    min_pt[i] = w[i]
                if w[i] > max_pt[i]:
                    max_pt[i] = w[i]
            if abs(w.z) < 0.05:
                verts_xy.append((round(w.x, 4), round(w.y, 4)))

    # Extract bottom polygon boundary edges from baseline ground-level faces
    footprint_poly = []
    for o in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        # Look for downward-facing or Z=0 footprint polygon with ~16 vertices
        bottom_faces = [f for f in bm.faces if all(abs(v.co.z) < 0.05 for v in f.verts)]
        if bottom_faces:
            # Find boundary edges of bottom faces
            bf_set = set(bottom_faces)
            b_edges = []
            for f in bottom_faces:
                for e in f.edges:
                    if sum(1 for lf in e.link_faces if lf in bf_set) == 1:
                        b_edges.append((e.verts[0].co.xy.copy(), e.verts[1].co.xy.copy()))
            if b_edges:
                # Chain edges into loop
                adj = defaultdict(list)
                def key(p):
                    return (round(p.x, 3), round(p.y, 3))
                pts_map = {}
                for p0, p1 in b_edges:
                    k0, k1 = key(p0), key(p1)
                    pts_map[k0] = (p0.x, p0.y)
                    pts_map[k1] = (p1.x, p1.y)
                    adj[k0].append(k1)
                    adj[k1].append(k0)
                start = min(adj.keys())
                loop = [start]
                prev = None
                curr = start
                while True:
                    nbs = [n for n in adj[curr] if n != prev]
                    if not nbs:
                        break
                    nxt = nbs[0]
                    if nxt == start:
                        break
                    loop.append(nxt)
                    prev, curr = curr, nxt
                    if len(loop) > 500:
                        break
                # Simplify collinear consecutive points
                raw_poly = [pts_map[k] for k in loop]
                simp = []
                n = len(raw_poly)
                for i in range(n):
                    p_prev = raw_poly[(i - 1) % n]
                    p_curr = raw_poly[i]
                    p_next = raw_poly[(i + 1) % n]
                    v1 = Vector((p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]))
                    v2 = Vector((p_next[0] - p_curr[0], p_next[1] - p_curr[1]))
                    if v1.length > 1e-4 and v2.length > 1e-4:
                        ang = abs(v1.normalized().cross(v2.normalized()))
                        if ang > 1e-3:
                            simp.append([round(p_curr[0], 4), round(p_curr[1], 4)])
                if len(simp) >= 8:
                    footprint_poly = simp
        bm.free()

    return {
        "bounds_min": [round(x, 4) for x in min_pt],
        "bounds_max": [round(x, 4) for x in max_pt],
        "size_m": [round(max_pt[i] - min_pt[i], 4) for i in range(3)],
        "mesh_count": len(mesh_objs),
        "footprint_vertex_count": len(footprint_poly),
        "footprint_poly_xy": footprint_poly,
    }


def poly_area_2d(poly):
    a = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > y) != (y2 > y)):
            xinters = (x2 - x1) * (y - y1) / (y2 - y1 + 1e-30) + x1
            if x < xinters:
                inside = not inside
    return inside


def dist_point_to_segment_2d(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 < 1e-18:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def signed_dist_poly_2d(x, y, poly):
    """Negative inside, positive outside."""
    dmin = 1e9
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        d = dist_point_to_segment_2d(x, y, x1, y1, x2, y2)
        if d < dmin:
            dmin = d
    return -dmin if point_in_poly_2d(x, y, poly) else dmin


def clip_poly_halfplane(poly, ax, ay, bx, by):
    """Clip 2D CCW polygon to left half-plane of directed edge A->B."""
    if not poly:
        return []
    out = []
    ex, ey = bx - ax, by - ay
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        c1 = ex * (p1[1] - ay) - ey * (p1[0] - ax)
        c2 = ex * (p2[1] - ay) - ey * (p2[0] - ax)
        in1 = c1 >= -1e-10
        in2 = c2 >= -1e-10
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            t = c1 / (c1 - c2 + 1e-30)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
        elif not in1 and in2:
            t = c1 / (c1 - c2 + 1e-30)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            out.append(p2)
    return out


def tri_overlap_area_2d(t1, t2):
    """Exact 2D intersection area of two 2D triangles via Sutherland-Hodgman clipping."""
    def ensure_ccw(t):
        (x0, y0), (x1, y1), (x2, y2) = t
        cross = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        return t if cross >= 0 else [t[0], t[2], t[1]]

    p1 = ensure_ccw(t1)
    p2 = ensure_ccw(t2)
    poly = list(p1)
    for i in range(3):
        a = p2[i]
        b = p2[(i + 1) % 3]
        poly = clip_poly_halfplane(poly, a[0], a[1], b[0], b[1])
        if len(poly) < 3:
            return 0.0
    return poly_area_2d(poly)


def run_independent_sat_check(mesh_objs):
    """
    Independent true tangent-plane triangulated SAT coplanar overlap audit
    at BOTH 4mm (0.004m) and 6mm (0.006m) across ALL 3 categories:
      - diff_mat
      - cross_obj_same_mat
      - same_obj_same_mat
    Uses exact spatial grid broadphase + large-triangle bucket + tangent-plane clipping.
    """
    t0 = time.time()
    tris = []
    # Collect all world-space triangles
    for obj_idx, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            e1 = v1 - v0
            e2 = v2 - v0
            cr = e1.cross(e2)
            area2 = cr.length
            if area2 < 1e-8:
                continue
            n = cr / area2
            # Canonical normal (for consistent binning)
            cn = n.copy()
            if (cn.x < -1e-6) or (abs(cn.x) <= 1e-6 and cn.y < -1e-6) or (abs(cn.x) <= 1e-6 and abs(cn.y) <= 1e-6 and cn.z < 0):
                cn = -cn
            mat_name = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            xmin = min(v0.x, v1.x, v2.x)
            xmax = max(v0.x, v1.x, v2.x)
            ymin = min(v0.y, v1.y, v2.y)
            ymax = max(v0.y, v1.y, v2.y)
            zmin = min(v0.z, v1.z, v2.z)
            zmax = max(v0.z, v1.z, v2.z)
            tris.append((
                obj_idx, obj.name, mat_name,
                v0, v1, v2, n, cn,
                xmin, xmax, ymin, ymax, zmin, zmax,
                lt.polygon_index
            ))

    # Spatial broadphase with 0.5m cells; triangles spanning > 6 cells in any dim go to large_tris
    # Wait: even simpler and 100% exact: Sweep-and-Prune on X, or spatial hash with 1.0m cells!
    # Let's check normal-bucketed spatial hash: cell = 1.0m, max 8x8x8 cells per tri, else large bucket.
    cell_size = 1.0
    pad = 0.007
    grid = defaultdict(list)
    large_tris = []

    for idx, t in enumerate(tris):
        ix0 = int(math.floor((t[8] - pad) / cell_size))
        ix1 = int(math.floor((t[9] + pad) / cell_size))
        iy0 = int(math.floor((t[10] - pad) / cell_size))
        iy1 = int(math.floor((t[11] + pad) / cell_size))
        iz0 = int(math.floor((t[12] - pad) / cell_size))
        iz1 = int(math.floor((t[13] + pad) / cell_size))
        ncells = (ix1 - ix0 + 1) * (iy1 - iy0 + 1) * (iz1 - iz0 + 1)
        if ncells > 64:
            large_tris.append(idx)
        else:
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    for iz in range(iz0, iz1 + 1):
                        grid[(ix, iy, iz)].append(idx)

    # Also test large_tris against all cells they touch (by indexing into grid keys that exist)
    # Wait: we must pair (large_i, small_j) and (large_i, large_j).
    counts = {
        "diff_mat_4mm": 0, "diff_mat_6mm": 0,
        "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0,
        "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0,
    }
    samples = {
        "diff_mat_6mm": [],
        "cross_obj_same_mat_6mm": [],
        "same_obj_same_mat_6mm": [],
    }

    seen_pairs = set()

    def test_pair(i, j):
        if i == j:
            return
        a, b = (i, j) if i < j else (j, i)
        pk = (a, b)
        if pk in seen_pairs:
            return
        seen_pairs.add(pk)

        ta = tris[a]
        tb = tris[b]
        # Skip two triangles from the exact same source polygon
        if ta[0] == tb[0] and ta[14] == tb[14]:
            return
        # 3D AABB test with 6mm pad
        if (ta[9] + 0.0065 < tb[8] or tb[9] + 0.0065 < ta[8] or
            ta[11] + 0.0065 < tb[10] or tb[11] + 0.0065 < ta[10] or
            ta[13] + 0.0065 < tb[12] or tb[13] + 0.0065 < ta[12]):
            return
        # Normal coplanarity test: |nA . nB| >= 0.995 (~5.7 deg)
        na = ta[6]
        nb = tb[6]
        ndot = abs(na.dot(nb))
        if ndot < 0.995:
            return
        # Plane distance test (max vertex distance from other plane <= 0.006m, or avg <= 0.006m)
        va0, va1, va2 = ta[3], ta[4], ta[5]
        vb0, vb1, vb2 = tb[3], tb[4], tb[5]
        d0 = abs((vb0 - va0).dot(na))
        d1 = abs((vb1 - va0).dot(na))
        d2 = abs((vb2 - va0).dot(na))
        max_d = max(d0, d1, d2)
        if max_d > 0.006:
            return
        # Tangent plane basis from na
        ref = Vector((1.0, 0.0, 0.0)) if abs(na.x) < 0.9 else Vector((0.0, 1.0, 0.0))
        u_ax = na.cross(ref).normalized()
        v_ax = na.cross(u_ax).normalized()
        origin = va0
        t1_2d = [
            (0.0, 0.0),
            ((va1 - origin).dot(u_ax), (va1 - origin).dot(v_ax)),
            ((va2 - origin).dot(u_ax), (va2 - origin).dot(v_ax)),
        ]
        t2_2d = [
            ((vb0 - origin).dot(u_ax), (vb0 - origin).dot(v_ax)),
            ((vb1 - origin).dot(u_ax), (vb1 - origin).dot(v_ax)),
            ((vb2 - origin).dot(u_ax), (vb2 - origin).dot(v_ax)),
        ]
        area = tri_overlap_area_2d(t1_2d, t2_2d)
        if area < 1e-5:
            return

        # Classify overlap
        same_obj = (ta[0] == tb[0])
        same_mat = (ta[2] == tb[2])
        if not same_mat:
            counts["diff_mat_6mm"] += 1
            if max_d <= 0.004:
                counts["diff_mat_4mm"] += 1
            if len(samples["diff_mat_6mm"]) < 15:
                c = (vb0 + vb1 + vb2) / 3.0
                samples["diff_mat_6mm"].append({
                    "obj_a": ta[1], "mat_a": ta[2], "obj_b": tb[1], "mat_b": tb[2],
                    "dist_mm": round(max_d * 1000, 3), "area_cm2": round(area * 1e4, 2),
                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]
                })
        elif not same_obj:
            counts["cross_obj_same_mat_6mm"] += 1
            if max_d <= 0.004:
                counts["cross_obj_same_mat_4mm"] += 1
            if len(samples["cross_obj_same_mat_6mm"]) < 15:
                c = (vb0 + vb1 + vb2) / 3.0
                samples["cross_obj_same_mat_6mm"].append({
                    "obj_a": ta[1], "obj_b": tb[1], "mat": ta[2],
                    "dist_mm": round(max_d * 1000, 3), "area_cm2": round(area * 1e4, 2),
                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]
                })
        else:
            counts["same_obj_same_mat_6mm"] += 1
            if max_d <= 0.004:
                counts["same_obj_same_mat_4mm"] += 1
            if len(samples["same_obj_same_mat_6mm"]) < 15:
                c = (vb0 + vb1 + vb2) / 3.0
                samples["same_obj_same_mat_6mm"].append({
                    "obj": ta[1], "mat": ta[2],
                    "dist_mm": round(max_d * 1000, 3), "area_cm2": round(area * 1e4, 2),
                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]
                })

    # Small vs small in grid cells
    for cell, idxs in grid.items():
        n = len(idxs)
        if n < 2:
            continue
        for p in range(n):
            ip = idxs[p]
            tp = tris[ip]
            for q in range(p + 1, n):
                iq = idxs[q]
                tq = tris[iq]
                # Quick normal & AABB precheck before set insertion
                if abs(tp[6].dot(tq[6])) < 0.995:
                    continue
                if (tp[9] + 0.0065 < tq[8] or tq[9] + 0.0065 < tp[8] or
                    tp[11] + 0.0065 < tq[10] or tq[11] + 0.0065 < tp[10] or
                    tp[13] + 0.0065 < tq[12] or tq[13] + 0.0065 < tp[12]):
                    continue
                test_pair(ip, iq)

    # Large vs large
    nl = len(large_tris)
    for p in range(nl):
        ip = large_tris[p]
        for q in range(p + 1, nl):
            test_pair(ip, large_tris[q])

    # Large vs small
    for ip in large_tris:
        tp = tris[ip]
        ix0 = int(math.floor((tp[8] - pad) / cell_size))
        ix1 = int(math.floor((tp[9] + pad) / cell_size))
        iy0 = int(math.floor((tp[10] - pad) / cell_size))
        iy1 = int(math.floor((tp[11] + pad) / cell_size))
        iz0 = int(math.floor((tp[12] - pad) / cell_size))
        iz1 = int(math.floor((tp[13] + pad) / cell_size))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    bucket = grid.get((ix, iy, iz))
                    if not bucket:
                        continue
                    for iq in bucket:
                        tq = tris[iq]
                        if abs(tp[6].dot(tq[6])) < 0.995:
                            continue
                        if (tp[9] + 0.0065 < tq[8] or tq[9] + 0.0065 < tp[8] or
                            tp[11] + 0.0065 < tq[10] or tq[11] + 0.0065 < tp[10] or
                            tp[13] + 0.0065 < tq[12] or tq[13] + 0.0065 < tp[12]):
                            continue
                        test_pair(ip, iq)

    elapsed = round(time.time() - t0, 2)
    return {
        "triangles_checked": len(tris),
        "large_triangles": len(large_tris),
        "elapsed_sec": elapsed,
        "counts": counts,
        "samples": samples,
    }


def build_combined_bvh(mesh_objs, exclude_names=None):
    """Build a combined world-space BVHTree plus per-triangle metadata (obj_name, mat_name)."""
    exclude_names = set(exclude_names or [])
    verts = []
    polys = []
    meta = []
    v_off = 0
    for obj in mesh_objs:
        if obj.name in exclude_names:
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        for v in me.vertices:
            verts.append(mw @ v.co)
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices[0] + v_off, lt.vertices[1] + v_off, lt.vertices[2] + v_off
            polys.append((i0, i1, i2))
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            meta.append((obj.name, mname))
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts, polys)
    return bvh, meta


def check_interior_protrusions(mesh_objs, footprint_poly):
    """Check every vertex of interior meshes against GIS footprint, Floor 1 slab, and exterior roof."""
    int_objs = [o for o in mesh_objs if o.name.startswith("Int_")]
    ext_roof_objs = [o for o in mesh_objs if o.name in ("Ext_Roof", "Ext_Shell")]
    roof_bvh, _ = build_combined_bvh(ext_roof_objs)

    outside_fp = []
    below_zero = []
    below_f1_slab = []
    above_roof = []

    for obj in int_objs:
        mw = obj.matrix_world
        for v in obj.data.vertices:
            w = mw @ v.co
            sd = signed_dist_poly_2d(w.x, w.y, footprint_poly)
            if sd > 0.005:
                outside_fp.append((obj.name, round(sd, 4), [round(w.x, 3), round(w.y, 3), round(w.z, 3)]))
            if w.z < -0.002:
                below_zero.append((obj.name, [round(w.x, 3), round(w.y, 3), round(w.z, 3)]))
            elif w.z < 0.40 and obj.name != "Int_Structure":
                below_f1_slab.append((obj.name, [round(w.x, 3), round(w.y, 3), round(w.z, 3)]))
            # Check above roof: cast ray straight UP from vertex; if NO hit on Ext_Roof/Ext_Shell, it's above/outside roof!
            hit = roof_bvh.ray_cast(w + Vector((0, 0, 0.01)), Vector((0, 0, 1)), 20.0)
            if hit[0] is None:
                above_roof.append((obj.name, [round(w.x, 3), round(w.y, 3), round(w.z, 3)]))

    # Also check Int_Structure min Z details
    int_struct_low = []
    for obj in int_objs:
        if obj.name == "Int_Structure":
            mw = obj.matrix_world
            zs = [(mw @ v.co).z for v in obj.data.vertices]
            int_struct_low = {
                "min_z": round(min(zs), 4),
                "verts_below_0p40": sum(1 for z in zs if z < 0.40),
                "verts_below_0p00": sum(1 for z in zs if z < 0.0),
            }

    return {
        "outside_footprint_count": len(outside_fp),
        "outside_footprint_samples": outside_fp[:15],
        "below_zero_count": len(below_zero),
        "below_zero_samples": below_zero[:15],
        "furnishings_below_f1_slab_count": len(below_f1_slab),
        "above_roof_count": len(above_roof),
        "above_roof_samples": above_roof[:15],
        "int_structure_z_stats": int_struct_low,
    }


def check_glazing_and_dormers(mesh_objs):
    """Independent 3x3 inward/outward raycast across all Ext_Glass panes + dormer glass inspection."""
    ext_glass = bpy.data.objects.get("Ext_Glass")
    bvh_no_glass, meta_no_glass = build_combined_bvh(mesh_objs, exclude_names=["Ext_Glass", "Int_Glass"])

    blocked = []
    panes_checked = 0
    if ext_glass:
        mw = ext_glass.matrix_world
        me = ext_glass.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if len(p.vertices) < 3:
                continue
            panes_checked += 1
            pts = [verts[i] for i in p.vertices]
            center = sum(pts, Vector((0, 0, 0))) / len(pts)
            n = (mw.to_3x3() @ p.normal).normalized()
            # Build local UV basis on polygon
            e1 = (pts[1] - pts[0])
            if e1.length < 1e-5:
                continue
            u = e1.normalized()
            v = n.cross(u).normalized()
            us = [(pt - center).dot(u) for pt in pts]
            vs = [(pt - center).dot(v) for pt in pts]
            umin, umax = min(us), max(us)
            vmin, vmax = min(vs), max(vs)

            # 3x3 grid inside pane (20%, 50%, 80%)
            blocked_rays = 0
            hit_info = None
            for fu in (0.25, 0.5, 0.75):
                for fv in (0.25, 0.5, 0.75):
                    pt = center + u * (umin + fu * (umax - umin)) + v * (vmin + fv * (vmax - vmin))
                    # Check both +n and -n directions within 0.03m to 0.35m (immediate wall/partition blockage)
                    for sign in (1.0, -1.0):
                        orig = pt + n * sign * 0.025
                        loc, norm, idx, dist = bvh_no_glass.ray_cast(orig, n * sign, 0.28)
                        if loc is not None:
                            obj_n, mat_n = meta_no_glass[idx]
                            # Exclude window mullions/sills/frames right on edge? Only if center is blocked!
                            if fu == 0.5 and fv == 0.5:
                                blocked_rays += 1
                                hit_info = (obj_n, mat_n, round(dist, 3))
            if blocked_rays > 0:
                mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                blocked.append({
                    "poly_idx": p.index, "mat": mname,
                    "pos": [round(center.x, 3), round(center.y, 3), round(center.z, 3)],
                    "blocker": hit_info
                })

    # Inspect Attic Dormers & Roof Pavilion windows (anything with Z > 9.5m in Ext_Roof or Ext_Shell)
    dormer_mats = defaultdict(int)
    for obj_name in ("Ext_Roof", "Ext_Shell"):
        obj = bpy.data.objects.get(obj_name)
        if not obj:
            continue
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for p in me.polygons:
            c = sum((mw @ me.vertices[i].co for i in p.vertices), Vector((0, 0, 0))) / len(p.vertices)
            if c.z > 9.95:
                mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                dormer_mats[f"{obj_name}:{mname}"] += 1

    return {
        "ext_glass_panes_checked": panes_checked,
        "ext_glass_max_z": round(max((ext_glass.matrix_world @ v.co).z for v in ext_glass.data.vertices), 3) if ext_glass else 0.0,
        "blocked_panes_count": len(blocked),
        "blocked_panes_samples": blocked[:15],
        "upper_roof_z_gt_9p95_materials": dict(dormer_mats),
    }


def check_exposed_exterior_indoors(mesh_objs):
    """Dense 128-ray Fibonacci sphere raycast from every interior light (at eye & ceiling heights)."""
    bvh_all, meta_all = build_combined_bvh(mesh_objs)
    forbidden_ext_mats = {
        "SAE_Brick", "SAE_Stucco", "SAE_Roof_Shingle",
        "SAE_Gutter_Metal", "SAE_Terracotta"
    }
    glass_mats = {"SAE_Glass_Clear", "SAE_Glass_Frosted"}

    # Generate 128 Fibonacci sphere directions
    dirs = []
    N = 128
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(N):
        y = 1.0 - (i / float(N - 1)) * 2.0
        r = math.sqrt(max(0.0, 1.0 - y * y))
        theta = ga * i
        dirs.append(Vector((math.cos(theta) * r, y, math.sin(theta) * r)).normalized())

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    hits_ext = []
    sky_leaks = []

    for l in lights:
        p = l.matrix_world.translation
        for dz, tag in ((-0.2, "ceil"), (-1.4, "eye")):
            orig = Vector((p.x, p.y, p.z + dz))
            for d in dirs:
                loc, norm, idx, dist = bvh_all.ray_cast(orig, d, 30.0)
                if loc is None:
                    sky_leaks.append({
                        "light": l.name, "tag": tag,
                        "orig": [round(orig.x, 2), round(orig.y, 2), round(orig.z, 2)],
                        "dir": [round(d.x, 2), round(d.y, 2), round(d.z, 2)]
                    })
                else:
                    obj_n, mat_n = meta_all[idx]
                    if mat_n in forbidden_ext_mats:
                        hits_ext.append({
                            "light": l.name, "tag": tag,
                            "hit_obj": obj_n, "hit_mat": mat_n,
                            "dist": round(dist, 3),
                            "hit_pos": [round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)]
                        })

    return {
        "lights_sampled": len(lights),
        "rays_per_light": N * 2,
        "exposed_exterior_mat_hits": len(hits_ext),
        "exposed_exterior_mat_samples": hits_ext[:20],
        "direct_sky_leak_hits": len(sky_leaks),
        "direct_sky_leak_samples": sky_leaks[:20],
    }


def audit_pbr_materials():
    """Classify all materials into PBR/textured vs flat constant-color Principled shaders."""
    pbr_textured = []
    flat_constant = []
    glass_mirror_emissive = []
    for m in sorted(bpy.data.materials, key=lambda x: x.name):
        nt = m.node_tree
        if not nt:
            flat_constant.append(m.name)
            continue
        types = set(n.type for n in nt.nodes)
        has_tex = bool(types & {"TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "TEX_VORONOI", "TEX_WAVE", "TEX_CHECKER", "TEX_MUSGRAVE"})
        has_bump = bool(types & {"BUMP", "NORMAL_MAP"})
        # Check if Principled BSDF has emission or mirror/glass
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        is_special = False
        if m.name in ("SAE_Glass_Clear", "SAE_Glass_Frosted", "SAE_Mirror", "Int_Lamp_Warm", "Int_Exit_Red", "Int_Screen_Glow", "Int_Ember_Glow"):
            is_special = True
        if is_special:
            glass_mirror_emissive.append({"name": m.name, "nodes": sorted(types)})
        elif has_tex or has_bump:
            # Check if roughness is driven
            rough_linked = bool(bsdf and bsdf.inputs["Roughness"].is_linked)
            pbr_textured.append({
                "name": m.name, "has_tex": has_tex, "has_bump": has_bump, "rough_linked": rough_linked
            })
        else:
            flat_constant.append(m.name)

    return {
        "total_materials": len(bpy.data.materials),
        "pbr_textured_count": len(pbr_textured),
        "flat_constant_count": len(flat_constant),
        "special_glass_emissive_count": len(glass_mirror_emissive),
        "pbr_textured": pbr_textured,
        "flat_constant": flat_constant,
        "special_glass_emissive": glass_mirror_emissive,
    }


def setup_render_engine():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Neutral daylight Nishita physical sky (Blender 5.3 MULTIPLE_SCATTERING)
    world = bpy.data.worlds.new("Review_Nishita_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except TypeError:
        sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(125.0)
    for attr, val in (("air_density", 1.0), ("dust_density", 1.0), ("ozone_density", 1.0)):
        if hasattr(sky, attr):
            setattr(sky, attr, val)
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Add temporary ground plane for exterior context (not saved!)
    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1000.0, 74.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "_TempReviewGround"
    gm = bpy.data.materials.new("_TempReviewGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)
    return gp, sky


def point_camera(cam_obj, loc, target, lens=28.0, clip_start=0.05):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = 500.0


def render_probes(sky):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("_ReviewCam")
    cam_obj = bpy.data.objects.new("_ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Building orientation vectors:
    # +v (South->North along long axis): (0.3037, 0.9528, 0)
    # +u (West->East across width):      (0.9528, -0.3037, 0)
    # Let's define probes in exact world coordinates derived from light/mesh positions!
    ext_probes = [
        # 1. WNW Littleton St portico close-up (signage, lanterns, cone blobs, arch)
        ("probe_ext_01_portico_signage_close.png",
         (987.2, 81.2, 2.7), (994.8, 78.6, 2.6), 34.0, 125.0),
        # 2. ESE bluff central arched French doors + gold SAE + Juliet balcony close-up
        ("probe_ext_02_east_arcade_sae_juliet.png",
         (1015.5, 74.5, 3.6), (1006.8, 77.5, 3.4), 38.0, -55.0),
        # 3. ESE 3 pedimented attic dormers + chimney + eaves/gutters close-up
        ("probe_ext_03_dormers_eaves_close.png",
         (1020.0, 73.2, 11.2), (1006.5, 78.5, 10.4), 40.0, -55.0),
        # 4. South Wing exterior brick chimney intersecting belt courses & eave/gutter
        ("probe_ext_04_south_chimney_eave.png",
         (1009.5, 53.5, 7.5), (997.8, 59.5, 7.2), 36.0, -55.0),
        # 5. Rooftop RTUs close-up on pitched NW hipped roof
        ("probe_ext_05_rooftop_rtus_close.png",
         (995.5, 97.5, 14.5), (1002.2, 92.2, 10.6), 45.0, 125.0),
        # 6. North/NW service door + downspouts + eaves/soffit return close-up
        ("probe_ext_06_nw_eaves_downspout_service.png",
         (996.5, 106.0, 3.2), (1002.5, 96.5, 3.0), 34.0, 165.0),
        # 7. West elevated Central Pavilion attic/clerestory & roof valleys
        ("probe_ext_07_central_pavilion_west_roof.png",
         (978.0, 84.0, 13.5), (999.0, 78.5, 10.4), 38.0, 125.0),
    ]

    int_probes = [
        # 8. Grand Foyer & Main Oak Staircase close-up (handrail intersection, stair underside, table/vase)
        ("probe_int_01_foyer_stair_close.png",
         (996.2, 74.6, 1.55), (998.5, 80.5, 2.0), 22.0),
        # 9. Great Hall close-up: fireplace hearth, sofas/pillows, trophy cases, East arched doors
        ("probe_int_02_great_hall_trophy_sofas.png",
         (1006.4, 83.2, 1.55), (1003.4, 76.8, 1.35), 22.0),
        # 10. 1F South Wing Formal Alumni Lounge
        ("probe_int_03_alumni_lounge_south.png",
         (988.0, 52.8, 1.55), (992.2, 57.5, 1.4), 22.0),
        # 11. 1F South Wing Formal Chapter Room
        ("probe_int_04_chapter_room.png",
         (991.5, 61.5, 1.6), (994.2, 67.2, 1.4), 22.0),
        # 12. 1F Commercial Kitchen opposite view: 3-comp sink, range grates, hood underside, service door
        ("probe_int_05_kitchen_sink_coolers.png",
         (1005.6, 95.8, 1.55), (1001.2, 93.8, 1.3), 22.0),
        # 13. Enclosed Rear Service Stairwell (1F->2F)
        ("probe_int_06_rear_stairwell_1f2f.png",
         (999.4, 89.8, 1.65), (1002.6, 88.8, 2.1), 20.0),
        # 14. 1F Restroom interior
        ("probe_int_07_1f_restroom.png",
         (993.6, 70.6, 1.55), (991.5, 72.1, 1.25), 18.0),
        # 15. 2F Main Stairwell landing & open SW bedroom (L_2F_Bed_W5) partition check
        ("probe_int_08_2f_main_stair_landing_open_bed.png",
         (998.0, 78.6, 5.1), (994.3, 73.2, 4.9), 20.0),
        # 16. 2F Laundry Room (L_2F_NW_North)
        ("probe_int_09_2f_laundry_room.png",
         (1004.2, 94.8, 5.15), (1000.5, 95.6, 4.85), 20.0),
        # 17. 2F Communal Men's Bathroom — stalls, toilets, showers, frosted glazing
        ("probe_int_10_2f_bath_stalls_showers.png",
         (1010.8, 92.2, 5.15), (1007.8, 95.0, 4.95), 20.0),
        # 18. 2F Corridor Jog between Central Wing & South Wing (doors, baseboards, UV check)
        ("probe_int_11_2f_south_corridor_jog.png",
         (998.6, 74.5, 5.15), (993.8, 63.5, 5.05), 22.0),
        # 19. 3F East Central Dormer Study Lounge (L_3F_CenterE)
        ("probe_int_12_3f_dormer_study_lounge.png",
         (1002.2, 78.8, 8.2), (1006.2, 77.6, 8.0), 20.0),
        # 20. 3F NW Giant Bedroom & Baseboard/Bed/Desk close-up
        ("probe_int_13_3f_nw_bedroom_close.png",
         (996.4, 88.0, 8.2), (992.2, 90.8, 7.9), 20.0),
    ]

    rendered_files = []
    # Exterior renders
    scene.view_settings.exposure = -0.35
    for fname, loc, tgt, lens, sun_rot in ext_probes:
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens)
        out_path = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered_files.append(out_path)
        print(f"Rendered exterior probe: {fname}", flush=True)

    # Interior renders (neutral daylight outside + native interior Cycles lights)
    sky.sun_rotation = math.radians(125.0)
    scene.view_settings.exposure = 0.0
    for fname, loc, tgt, lens in int_probes:
        point_camera(cam_obj, loc, tgt, lens=lens)
        out_path = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered_files.append(out_path)
        print(f"Rendered interior probe: {fname}", flush=True)

    return rendered_files


def main():
    t_start = time.time()
    actual_sha = sha256_file(ASSET_PATH)
    baseline_info = extract_baseline_info()

    # Load manifest info
    with open(MANIFEST_PATH, "r") as f:
        mdata = json.load(f)
    m_list = mdata if isinstance(mdata, list) else mdata.get("assets", mdata.get("buildings", []))
    manifest_entry = next((x for x in m_list if x.get("id") == "massing_sigma_alpha_epsilon_fid849"), None)

    # Open target asset (READ-ONLY — never saved!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    # 1. Scene / Collection / Hierarchy / Datablock hygiene
    scenes = [s.name for s in bpy.data.scenes]
    collections = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and all(abs(c) < 1e-6 for c in root.location)
        and all(abs(r) < 1e-6 for r in root.rotation_euler)
        and all(abs(s - 1.0) < 1e-6 for s in root.scale)
    )
    asset_col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(asset_col.objects) if asset_col else set()
    stray_objs = [o.name for o in bpy.data.objects if o not in col_objs]
    unparented_objs = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
    font_datablocks = [f.name for f in bpy.data.fonts]
    unpacked_images = [i.name for i in bpy.data.images if i.packed_file is None]
    packed_images = [(i.name, list(i.size)) for i in bpy.data.images if i.packed_file is not None]
    external_libs = [l.filepath for l in bpy.data.libraries]

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = []
    for l in lights:
        if l.data.type not in ("AREA", "POINT") or l.visible_camera or l.visible_glossy or l.visible_transmission:
            bad_lights.append({
                "name": l.name, "type": l.data.type,
                "vis": [l.visible_camera, l.visible_glossy, l.visible_transmission]
            })

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    # World bounds
    bmin = [1e9, 1e9, 1e9]
    bmax = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            for i in range(3):
                if w[i] < bmin[i]:
                    bmin[i] = w[i]
                if w[i] > bmax[i]:
                    bmax[i] = w[i]

    # 2. Independent SAT overlap check
    print("Running independent SAT coplanar overlap audit (4mm & 6mm)...", flush=True)
    sat_report = run_independent_sat_check(mesh_objs)

    # 3. Independent Interior Protrusion check
    print("Running independent interior protrusion audit...", flush=True)
    protrusion_report = check_interior_protrusions(mesh_objs, baseline_info["footprint_poly_xy"])

    # 4. Independent Glazing & Dormer check
    print("Running independent glazing & dormer audit...", flush=True)
    glazing_report = check_glazing_and_dormers(mesh_objs)

    # 5. Independent Exposed Exterior Material Indoors check
    print("Running independent exposed-exterior-indoors raycast audit...", flush=True)
    indoor_ext_report = check_exposed_exterior_indoors(mesh_objs)

    # 6. PBR Material Coverage audit
    pbr_report = audit_pbr_materials()

    # 7. Render 20 independent Cycles METAL GPU probe images
    print("Setting up Cycles METAL GPU and rendering 20 independent probes...", flush=True)
    _, sky = setup_render_engine()
    rendered_files = render_probes(sky)

    report = {
        "asset_path": ASSET_PATH,
        "sha256_actual": actual_sha,
        "sha256_expected": EXPECTED_SHA256,
        "sha256_match": (actual_sha == EXPECTED_SHA256),
        "hygiene": {
            "scenes": scenes,
            "scene_ok": (scenes == [EXPECTED_SCENE]),
            "collections": collections,
            "collection_ok": (collections == [EXPECTED_COLLECTION]),
            "root_empty_ok": root_ok,
            "object_count": len(bpy.data.objects),
            "mesh_count": len(mesh_objs),
            "light_count": len(lights),
            "stray_objects": stray_objs,
            "unparented_objects": unparented_objs,
            "cameras": cameras,
            "font_objects": font_objs,
            "font_datablocks": font_datablocks,
            "packed_images": packed_images,
            "unpacked_images": unpacked_images,
            "external_libs": external_libs,
            "bad_lights": bad_lights,
            "total_verts": total_verts,
            "total_faces": total_faces,
        },
        "bounds_comparison": {
            "current_min": [round(x, 4) for x in bmin],
            "current_max": [round(x, 4) for x in bmax],
            "current_size": [round(bmax[i] - bmin[i], 4) for i in range(3)],
            "baseline": baseline_info,
            "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
            "manifest_source_bounds_world_m": manifest_entry.get("source_bounds_world_m") if manifest_entry else None,
        },
        "sat_coplanar_audit": sat_report,
        "interior_protrusions": protrusion_report,
        "glazing_and_dormers": glazing_report,
        "exposed_exterior_indoors": indoor_ext_report,
        "pbr_materials": pbr_report,
        "rendered_probes": rendered_files,
        "total_elapsed_sec": round(time.time() - t_start, 2),
    }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote independent inspection report to {REPORT_PATH}", flush=True)


if __name__ == "__main__":
    main()
