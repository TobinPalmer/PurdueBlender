"""Independent Second-Pass Review (review_r03) Technical Inspection & Cycles METAL GPU Verification Renderer
for Rank 182: Phi Kappa Sigma Fraternity (massing_phi_kappa_sigma_fid829).
Read-only on the saved .blend asset; writes strictly under review_r03/.
"""

import bpy
import bmesh
import math
import json
import os
import hashlib
import time
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_phi_kappa_sigma_fid829.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/baseline/baseline.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

EXPECTED_SHA = "bb093afe019b812af35d1adbebbddee8955b369f23ae6f521ae51aa1d59ddf46"
EXPECTED_SCENE = "Building_massing_phi_kappa_sigma_fid829"
EXPECTED_COLLECTION = "Asset_massing_phi_kappa_sigma_fid829"
EXPECTED_ROOT = "AssetRoot_massing_phi_kappa_sigma_fid829"

V07 = Vector((875.563965, -209.968536, 0.0))
THETA_DEG = -22.0016
THETA = math.radians(THETA_DEG)
U_AXIS = Vector((math.cos(THETA), math.sin(THETA), 0.0))
V_AXIS = Vector((-math.sin(THETA), math.cos(THETA), 0.0))

INTERIOR_OBJ_NAMES = {"PKS_InteriorStructure", "PKS_InteriorFurnishings"}
EXTERIOR_OBJ_NAMES = {"PKS_ExteriorShell", "PKS_ArchitecturalTrim", "PKS_Roofs", "PKS_Glazing"}


def uvz_to_world(u, v, z):
    return V07 + U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


def world_to_uvz(p):
    d = p - V07
    return (d.dot(U_AXIS), d.dot(V_AXIS), p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def extract_baseline_footprint(baseline_path):
    bpy.ops.wm.open_mainfile(filepath=baseline_path)
    xs, ys, zs = [], [], []
    edges_z0 = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        ev = obj.evaluated_get(depsgraph)
        mesh = ev.to_mesh()
        mw = obj.matrix_world
        for v in mesh.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)
        ev.to_mesh_clear()

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        for e in bm.edges:
            if abs(e.verts[0].co.z) < 0.02 and abs(e.verts[1].co.z) < 0.02:
                if any(abs(f.normal.z) < 0.2 for f in e.link_faces):
                    p0 = (round(e.verts[0].co.x, 4), round(e.verts[0].co.y, 4))
                    p1 = (round(e.verts[1].co.x, 4), round(e.verts[1].co.y, 4))
                    if p0 != p1:
                        edges_z0.append((p0, p1))
        bm.free()

    adj = defaultdict(list)
    for a, b in edges_z0:
        if b not in adj[a]:
            adj[a].append(b)
        if a not in adj[b]:
            adj[b].append(a)

    visited = set()
    cycles = []
    for start in list(adj.keys()):
        if start in visited:
            continue
        cyc = [start]
        visited.add(start)
        cur = start
        prev = None
        while True:
            nbrs = [n for n in adj[cur] if n != prev]
            if not nbrs:
                break
            nxt = nbrs[0]
            if nxt == start or nxt in visited:
                break
            cyc.append(nxt)
            visited.add(nxt)
            prev, cur = cur, nxt
        if len(cyc) >= 3:
            cycles.append(cyc)

    footprint = max(cycles, key=len) if cycles else []
    return {
        "bounds_world_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "footprint_vertex_count": len(footprint),
        "footprint_area_m2": round(poly_area_2d(footprint), 2),
        "footprint_polygon_xy": [[round(p[0], 5), round(p[1], 5)] for p in footprint],
    }


def point_in_poly_2d(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-30) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_to_segment_2d(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-18:
        return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def signed_dist_poly_2d(px, py, poly):
    n = len(poly)
    min_d = 1e9
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d = dist_point_to_segment_2d(px, py, ax, ay, bx, by)
        if d < min_d:
            min_d = d
    return -min_d if point_in_poly_2d(px, py, poly) else min_d


def clip_poly_2d_by_tri(subject, clip_tri):
    (x0, y0), (x1, y1), (x2, y2) = clip_tri
    area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(area2) < 1e-14:
        return []
    if area2 < 0:
        clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]

    output = list(subject)
    for i in range(3):
        if not output:
            return []
        ax, ay = clip_tri[i]
        bx, by = clip_tri[(i + 1) % 3]
        ex, ey = bx - ax, by - ay
        inp = output
        output = []
        s = inp[-1]
        s_in = (ex * (s[1] - ay) - ey * (s[0] - ax)) >= -1e-11
        for e in inp:
            e_in = (ex * (e[1] - ay) - ey * (e[0] - ax)) >= -1e-11
            if e_in:
                if not s_in:
                    dx, dy = e[0] - s[0], e[1] - s[1]
                    denom = ex * dy - ey * dx
                    if abs(denom) > 1e-16:
                        t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                        output.append((s[0] + t * dx, s[1] + t * dy))
                output.append(e)
            elif s_in:
                dx, dy = e[0] - s[0], e[1] - s[1]
                denom = ex * dy - ey * dx
                if abs(denom) > 1e-16:
                    t = (ex * (ay - s[1]) - ey * (ax - s[0])) / denom
                    output.append((s[0] + t * dx, s[1] + t * dy))
            s, s_in = e, e_in
    return output


def run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006), min_area=1e-5, cos_tol=0.9985):
    t0 = time.time()
    all_verts = []
    all_tris_idx = []
    tri_meta = []

    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base_v = len(all_verts)
        wverts = [mw @ v.co for v in me.vertices]
        all_verts.extend(wverts)

        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            v0, v1, v2 = wverts[i0], wverts[i1], wverts[i2]
            cr = (v1 - v0).cross(v2 - v0)
            area2 = cr.length
            if area2 < 2e-7:
                continue
            n = cr / area2
            d = n.dot(v0)
            ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            t_u = n.cross(ref).normalized()
            t_v = n.cross(t_u).normalized()
            m_idx = lt.material_index
            mat_name = mats[m_idx] if 0 <= m_idx < len(mats) else "<NONE>"
            all_tris_idx.append((base_v + i0, base_v + i1, base_v + i2))
            tri_meta.append((obj.name, mat_name, lt.polygon_index, v0, v1, v2, n, d, t_u, t_v))

        ev.to_mesh_clear()

    max_tol = max(tolerances)
    bvh = BVHTree.FromPolygons(all_verts, all_tris_idx, all_triangles=True, epsilon=max_tol + 0.001)
    pairs = bvh.overlap(bvh)

    results = {}
    for tol in tolerances:
        key = f"{int(round(tol * 1000))}mm"
        results[key] = {
            "diff_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
            "cross_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
            "same_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "same_normal_samples": []},
        }

    checked = 0
    for i, j in pairs:
        if i >= j:
            continue
        mi = tri_meta[i]
        mj = tri_meta[j]
        obj_i, mat_i, poly_i, vi0, vi1, vi2, ni, di, tui, tvi = mi
        obj_j, mat_j, poly_j, vj0, vj1, vj2, nj, dj, tuj, tvj = mj

        if obj_i == obj_j and poly_i == poly_j:
            continue

        dot_n = ni.dot(nj)
        if abs(dot_n) < cos_tol:
            continue
        checked += 1

        if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > max_tol:
            continue

        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))

        inter = clip_poly_2d_by_tri([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
        if len(inter) < 3:
            continue
        area = poly_area_2d(inter)
        if area < min_area:
            continue

        cx = sum(p[0] for p in inter) / len(inter)
        cy = sum(p[1] for p in inter) / len(inter)
        c3d_on_i = vi0 + tui * cx + tvi * cy
        sep_dist = abs(nj.dot(c3d_on_i) - dj)
        if sep_dist > max_tol:
            continue

        if mat_i != mat_j:
            cat = "diff_mat"
        elif obj_i != obj_j:
            cat = "cross_obj_same_mat"
        else:
            cat = "same_obj_same_mat"

        same_normal = dot_n > 0.0
        uvz = world_to_uvz(c3d_on_i)
        pair_label = f"{obj_i}:{mat_i} <-> {obj_j}:{mat_j} ({'sameN' if same_normal else 'oppN'})"

        for tol in tolerances:
            if sep_dist <= tol:
                key = f"{int(round(tol * 1000))}mm"
                bucket = results[key][cat]
                bucket["total_count"] += 1
                if same_normal:
                    bucket["same_normal_count"] += 1
                    if len(bucket["same_normal_samples"]) < 20:
                        bucket["same_normal_samples"].append({
                            "obj_a": obj_i, "mat_a": mat_i, "obj_b": obj_j, "mat_b": mat_j,
                            "sep_mm": round(sep_dist * 1000.0, 3), "overlap_cm2": round(area * 10000.0, 2),
                            "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
                        })
                else:
                    bucket["opp_normal_count"] += 1
                bucket["by_pair"][pair_label] += 1

    for tol_key in results:
        for cat in results[tol_key]:
            results[tol_key][cat]["by_pair"] = dict(sorted(results[tol_key][cat]["by_pair"].items(), key=lambda kv: -kv[1]))

    return {
        "triangles_tested": len(tri_meta),
        "bvh_candidate_pairs": len(pairs),
        "parallel_candidate_pairs": checked,
        "elapsed_s": round(time.time() - t0, 2),
        "results": results,
    }


def check_mesh_normals_and_integrity(mesh_objs):
    """Check closed components for inverted (negative signed volume) shells and degenerate faces."""
    report = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(obj.matrix_world)
        bm.faces.ensure_lookup_table()
        zero_area = sum(1 for f in bm.faces if f.calc_area() < 1e-8)

        visited = set()
        neg_vol_components = []
        total_comps = 0
        closed_comps = 0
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
            total_comps += 1
            comp_edges = set(e for fc in comp for e in fc.edges)
            is_closed = all(len(e.link_faces) == 2 for e in comp_edges)
            if is_closed:
                closed_comps += 1
                vol = 0.0
                for fc in comp:
                    v0 = fc.verts[0].co
                    for k in range(1, len(fc.verts) - 1):
                        v1 = fc.verts[k].co
                        v2 = fc.verts[k + 1].co
                        vol += v0.dot(v1.cross(v2)) / 6.0
                if vol < -1e-6:
                    pts = [v.co for fc in comp for v in fc.verts]
                    c = sum(pts, Vector((0, 0, 0))) / len(pts)
                    uvz = world_to_uvz(c)
                    neg_vol_components.append({
                        "vol_m3": round(vol, 6),
                        "faces": len(comp),
                        "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
                    })
        bm.free()
        ev.to_mesh_clear()
        report[obj.name] = {
            "total_components": total_comps,
            "closed_components": closed_comps,
            "inverted_closed_components": len(neg_vol_components),
            "inverted_samples": neg_vol_components[:10],
            "zero_area_faces": zero_area,
        }
    return report


def check_interior_containment(mesh_objs, footprint_poly):
    ext_objs = [o for o in mesh_objs if o.name in EXTERIOR_OBJ_NAMES]
    int_objs = [o for o in mesh_objs if o.name in INTERIOR_OBJ_NAMES]

    depsgraph = bpy.context.evaluated_depsgraph_get()
    ext_verts, ext_tris = [], []
    for obj in ext_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        base = len(ext_verts)
        wv = [mw @ v.co for v in me.vertices]
        ext_verts.extend(wv)
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            ext_tris.append((base + i0, base + i1, base + i2))
        ev.to_mesh_clear()

    ext_bvh = BVHTree.FromPolygons(ext_verts, ext_tris, all_triangles=True)

    outside_footprint, above_roof, below_f1_slab = [], [], []
    min_int_z, max_int_z = 1e9, -1e9
    int_obj_summaries = {}

    for obj in int_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = obj.matrix_world
        oz_min, oz_max = 1e9, -1e9
        for v in me.vertices:
            w = mw @ v.co
            oz_min = min(oz_min, w.z)
            oz_max = max(oz_max, w.z)
            min_int_z = min(min_int_z, w.z)
            max_int_z = max(max_int_z, w.z)

            sd = signed_dist_poly_2d(w.x, w.y, footprint_poly)
            if sd > 0.005:
                uvz = world_to_uvz(w)
                outside_footprint.append({"obj": obj.name, "dist_outside_mm": round(sd * 1000.0, 2), "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)]})

            loc_dn, _, _, _ = ext_bvh.ray_cast(Vector((w.x, w.y, 20.0)), Vector((0.0, 0.0, -1.0)), 30.0)
            if loc_dn is None or w.z > loc_dn.z + 0.005:
                uvz = world_to_uvz(w)
                above_roof.append({"obj": obj.name, "z": round(w.z, 4), "local_ext_top_z": round(loc_dn.z, 4) if loc_dn else None, "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)]})

            if w.z < 0.275:
                uvz = world_to_uvz(w)
                below_f1_slab.append({"obj": obj.name, "z": round(w.z, 4), "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)]})

        int_obj_summaries[obj.name] = {"z_min": round(oz_min, 4), "z_max": round(oz_max, 4), "verts": len(me.vertices)}
        ev.to_mesh_clear()

    return {
        "interior_objects": int_obj_summaries,
        "min_interior_z": round(min_int_z, 4),
        "max_interior_z": round(max_int_z, 4),
        "outside_footprint_count": len(outside_footprint),
        "outside_footprint_samples": outside_footprint[:20],
        "above_roof_count": len(above_roof),
        "above_roof_samples": above_roof[:20],
        "below_f1_slab_count": len(below_f1_slab),
        "below_f1_slab_samples": below_f1_slab[:20],
    }


def check_exterior_glazing(mesh_objs):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    opaque_verts, opaque_tris, opaque_meta = [], [], []
    glass_components = []

    def is_glass_mat(mname):
        ml = mname.lower()
        return "glass" in ml or "glaz" in ml

    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base = len(opaque_verts)
        wv = [mw @ v.co for v in me.vertices]
        opaque_verts.extend(wv)

        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            if not is_glass_mat(mname):
                i0, i1, i2 = lt.vertices
                opaque_tris.append((base + i0, base + i1, base + i2))
                opaque_meta.append((obj.name, mname))

        if obj.name == "PKS_Glazing":
            bm = bmesh.new()
            bm.from_mesh(me)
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
                pts = [v.co.copy() for fc in comp for v in fc.verts]
                center = sum(pts, Vector((0, 0, 0))) / len(pts)
                largest = max(comp, key=lambda fc: fc.calc_area())
                n = largest.normal.normalized()
                if abs(n.z) > 0.5:
                    continue
                n = Vector((n.x, n.y, 0.0)).normalized()
                horiz = Vector((-n.y, n.x, 0.0)).normalized()
                up = Vector((0.0, 0.0, 1.0))
                hs = [(p - center).dot(horiz) for p in pts]
                zs = [(p - center).dot(up) for p in pts]
                w_pane = max(hs) - min(hs)
                h_pane = max(zs) - min(zs)
                if w_pane < 0.10 or h_pane < 0.10:
                    continue
                glass_components.append({"center": center, "normal": n, "horiz": horiz, "up": up, "w": w_pane, "h": h_pane})
            bm.free()

        ev.to_mesh_clear()

    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris, all_triangles=True)

    blocked, partial = [], []
    for idx, pane in enumerate(glass_components):
        c, n, hvec, uvec, w, h = pane["center"], pane["normal"], pane["horiz"], pane["up"], pane["w"], pane["h"]
        hits_pos, hits_neg = 0, 0
        info_pos, info_neg = [], []
        for fy in (-0.30, 0.0, 0.30):
            for fx in (-0.30, 0.0, 0.30):
                p = c + hvec * (fx * w) + uvec * (fy * h)
                lp, _, ip, dp = opaque_bvh.ray_cast(p + n * 0.08, n, 0.42)
                if lp is not None:
                    hits_pos += 1
                    info_pos.append((opaque_meta[ip][0], opaque_meta[ip][1], round(dp + 0.08, 3)))
                ln, _, in_, dn = opaque_bvh.ray_cast(p - n * 0.08, -n, 0.42)
                if ln is not None:
                    hits_neg += 1
                    info_neg.append((opaque_meta[in_][0], opaque_meta[in_][1], round(dn + 0.08, 3)))
        uvz = world_to_uvz(c)
        rec = {"pane_idx": idx, "size": [round(w, 2), round(h, 2)], "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)], "hits_pos_9": hits_pos, "hits_neg_9": hits_neg, "sample_pos": info_pos[:2], "sample_neg": info_neg[:2]}
        if hits_pos >= 5 or hits_neg >= 5:
            blocked.append(rec)
        elif hits_pos >= 2 or hits_neg >= 2:
            partial.append(rec)

    return {
        "exterior_panes_found": len(glass_components),
        "blocked_panes_count": len(blocked),
        "blocked_samples": blocked[:20],
        "partial_obstruction_count": len(partial),
        "partial_obstruction_samples": partial[:20],
    }


def check_exposed_brick_indoors(mesh_objs, footprint_poly):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    all_verts, all_tris, all_meta = [], [], []
    brick_faces = []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base = len(all_verts)
        wv = [mw @ v.co for v in me.vertices]
        all_verts.extend(wv)
        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            i0, i1, i2 = lt.vertices
            all_tris.append((base + i0, base + i1, base + i2))
            all_meta.append((obj.name, mname))
        if obj.name == "PKS_ExteriorShell":
            for poly in me.polygons:
                mname = mats[poly.material_index] if 0 <= poly.material_index < len(mats) else "<NONE>"
                if mname == "PKS_WhiteBrick":
                    c = mw @ poly.center
                    n = (mw.to_3x3() @ poly.normal).normalized()
                    if abs(n.z) < 0.3 and 0.4 < c.z < 9.5 and poly.area > 0.02:
                        p_probe = c + n * 0.15
                        sd_probe = signed_dist_poly_2d(p_probe.x, p_probe.y, footprint_poly)
                        if sd_probe < -0.40:
                            brick_faces.append((c, n, poly.area))
        ev.to_mesh_clear()

    bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    indoor_brick = []
    for c, n, area in brick_faces:
        loc_up, _, idx_up, _ = bvh.ray_cast(c + n * 0.15, Vector((0, 0, 1)), 4.0)
        if loc_up is not None:
            up_obj, up_mat = all_meta[idx_up]
            if up_mat in ("PKS_PlasterCeiling", "PKS_OakFloor", "PKS_PlasterWall", "PKS_ChapterWall", "PKS_LibraryWall", "PKS_DiningWall"):
                uvz = world_to_uvz(c)
                indoor_brick.append({"uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)], "area_m2": round(area, 3), "ceiling_above": f"{up_obj}:{up_mat}"})

    return {
        "exposed_brick_indoor_faces_count": len(indoor_brick),
        "samples": indoor_brick[:20],
    }


def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 40
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_nishita_world(scene, sun_elevation_deg=35.0, sun_rotation_deg=210.0, strength=0.28):
    world = bpy.data.worlds.get("ReviewWorldR03") or bpy.data.worlds.new("ReviewWorldR03")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.0)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(sun_elevation_deg)
    sky.sun_rotation = math.radians(sun_rotation_deg)
    sky.altitude = 200.0
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    sky.ozone_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("ReviewGroundMeshR03")
    obj = bpy.data.objects.new("ReviewGroundR03", mesh)
    scene.collection.objects.link(obj)
    c = uvz_to_world(15.0, 18.0, -0.015)
    bm = bmesh.new()
    s = 120.0
    v0 = bm.verts.new(c + Vector((-s, -s, 0)))
    v1 = bm.verts.new(c + Vector((s, -s, 0)))
    v2 = bm.verts.new(c + Vector((s, s, 0)))
    v3 = bm.verts.new(c + Vector((-s, s, 0)))
    bm.faces.new((v0, v1, v2, v3))
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.new("ReviewGroundMatR03")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    mesh.materials.append(mat)
    return obj


def point_camera(cam_obj, pos_uvz, target_uvz, lens=28.0):
    pos = uvz_to_world(*pos_uvz)
    tgt = uvz_to_world(*target_uvz)
    cam_obj.location = pos
    direction = (tgt - pos).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def render_probes():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene)
    add_review_ground(scene)

    cam_data = bpy.data.cameras.new("ReviewCamR03")
    cam_obj = bpy.data.objects.new("ReviewCamR03", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 5 Exterior verification renders (confirm zero regressions across all 4 facades + aerial)
    exterior_shots = [
        ("r03_ext_01_wnw_hero.png", (-15.0, 22.0, 5.2), (10.0, 21.0, 4.6), 34.0, 32.0, 120.0, 0.28),
        ("r03_ext_02_ese_colonnade.png", (42.0, 20.0, 4.8), (24.0, 22.0, 4.2), 34.0, 34.0, 290.0, 0.28),
        ("r03_ext_03_sw_mural_oblique.png", (-8.0, 21.0, 4.2), (8.5, 13.0, 4.8), 32.0, 34.0, 125.0, 0.28),
        ("r03_ext_04_north_sunporch.png", (20.0, 48.0, 6.2), (15.0, 33.0, 4.4), 34.0, 35.0, 225.0, 0.28),
        ("r03_ext_05_se_aerial_roof.png", (38.0, -16.0, 22.0), (14.0, 16.0, 5.5), 32.0, 38.0, 250.0, 0.28),
    ]

    # 12 Interior verification probes: targeting R02-F01, R02-F02, R02-F03 + previously unrendered/suspected rooms!
    interior_shots = [
        # R02-F01: Kitchen sink legs both ends & underside
        ("r03_int_01_kitchen_sink_legs_check.png", (19.0, 4.0, 0.72), (22.3, 6.0, 0.65), 24.0),
        # R02-F02: 2F South Lounge right/connector wall crown & baseboard probe
        ("r03_int_02_2f_south_lounge_crown_check.png", (15.2, 4.5, 5.25), (8.6, 8.8, 5.65), 20.0),
        # R02-F02: 3F South Lounge wall crown & sofa back check
        ("r03_int_03_3f_south_lounge_check.png", (15.2, 5.0, 8.30), (8.5, 8.2, 8.45), 22.0),
        # R02-F02: 1F Great Room fireplace crown & sofas
        ("r03_int_04_great_room_mantel_sofas.png", (21.8, 25.5, 1.55), (17.2, 22.0, 1.85), 24.0),
        # R02-F02: 1F Dining Hall far wall & pass-through crown/baseboard probe
        ("r03_int_05_dining_hall_walls_crown.png", (3.2, 2.2, 1.65), (12.5, 6.0, 2.10), 22.0),
        # R02-F02: 1F Sun Porch & Library archway walls/crown/baseboard + sofa back
        ("r03_int_06_sunporch_library_check.png", (12.2, 34.8, 1.60), (16.5, 36.2, 1.80), 20.0),
        # R02-F02: 2F Stair Gallery pavilion alcove baseboard/crown
        ("r03_int_07_2f_stair_alcove_check.png", (16.0, 21.8, 5.10), (10.2, 22.3, 4.70), 22.0),
        # R02-F02: 2F Chapter Room walls & crown
        ("r03_int_08_2f_chapter_room_crown.png", (12.5, 29.5, 5.20), (21.5, 31.8, 5.30), 22.0),
        # R02-F03: 2F Laundry detergent jugs close-up & room check
        ("r03_int_09_2f_laundry_jugs_macro.png", (18.4, 13.5, 5.25), (19.6, 12.0, 5.15), 32.0),
        # R02-F03: Sofa side/rear macro (3F stair lounge grey sofa)
        ("r03_int_10_sofa_back_side_macro.png", (14.2, 24.2, 8.20), (15.8, 22.2, 7.65), 26.0),
        # Unshown rooms check: 1F Library study room
        ("r03_int_11_1f_library_check.png", (11.0, 26.2, 1.55), (15.5, 31.2, 1.45), 22.0),
        # Unshown rooms check: 3F Communal Bathroom
        ("r03_int_12_3f_bath_check.png", (21.4, 6.8, 8.25), (19.0, 9.4, 7.90), 20.0),
    ]

    rendered = []
    for fname, pos, tgt, lens, elev, rot, w_str in exterior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        setup_nishita_world(scene, sun_elevation_deg=elev, sun_rotation_deg=rot, strength=w_str)
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered.append(out_path)

    setup_nishita_world(scene, sun_elevation_deg=30.0, sun_rotation_deg=140.0, strength=0.22)
    scene.cycles.samples = 32
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    for fname, pos, tgt, lens in interior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered.append(out_path)

    # Render in-memory floorplan cutaways (1F, 2F, 3F) by clipping faces above cut_z on temporary copies (never saved!)
    cutaway_specs = [
        ("r03_cut_01_floor1.png", 3.25),
        ("r03_cut_02_floor2.png", 6.55),
        ("r03_cut_03_floor3.png", 9.10),
    ]
    orig_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "ReviewGroundR03"]
    setup_nishita_world(scene, sun_elevation_deg=55.0, sun_rotation_deg=210.0, strength=0.35)
    for fname, z_cut in cutaway_specs:
        # Hide originals, create sliced temp copies
        temp_objs = []
        for o in orig_meshes:
            o.hide_render = True
            me_copy = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me_copy)
            bm.transform(o.matrix_world)
            # Delete faces whose max z > z_cut or center z > z_cut - 0.05
            to_del = [f for f in bm.faces if any(v.co.z > z_cut for v in f.verts)]
            if to_del:
                bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.to_mesh(me_copy)
            bm.free()
            t_obj = bpy.data.objects.new(f"CutTemp_{o.name}", me_copy)
            scene.collection.objects.link(t_obj)
            temp_objs.append((t_obj, me_copy))

        point_camera(cam_obj, (30.0, -8.0, z_cut + 28.0), (14.0, 17.5, z_cut - 2.2), lens=32.0)
        out_path = os.path.join(RENDERS_DIR, fname)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered cutaway {fname} in {time.time() - t0:.1f}s")
        rendered.append(out_path)

        for t_obj, me_copy in temp_objs:
            bpy.data.objects.remove(t_obj, do_unlink=True)
            bpy.data.meshes.remove(me_copy, do_unlink=True)
        for o in orig_meshes:
            o.hide_render = False

    return rendered


def inspect_scene():
    sha = sha256_file(ASSET_PATH)
    baseline_info = extract_baseline_footprint(BASELINE_PATH)

    with open(MANIFEST_PATH) as f:
        mdata = json.load(f)
    entries = mdata if isinstance(mdata, list) else mdata.get("assets", mdata.get("buildings", list(mdata.values())))
    manifest_entry = next((e for e in entries if isinstance(e, dict) and e.get("id") == "massing_phi_kappa_sigma_fid829"), None)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scenes = [s.name for s in bpy.data.scenes]
    scene = bpy.context.scene
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]

    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = False
    root_info = None
    if root and root.type == "EMPTY":
        loc, rot, scl = list(root.location), list(root.rotation_euler), list(root.scale)
        root_ok = (
            all(abs(x) < 1e-6 for x in loc)
            and all(abs(x) < 1e-6 for x in rot)
            and all(abs(x - 1.0) < 1e-6 for x in scl)
            and root.parent is None
        )
        root_info = {"name": root.name, "loc": loc, "rot": rot, "scale": scl, "parent": None if root.parent is None else root.parent.name}

    stray_objects, unparented_objects, cameras, font_objects, bad_visible_lights = [], [], [], [], []
    mesh_objs = []
    light_count = 0
    total_verts, total_polys = 0, 0

    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    for obj in bpy.data.objects:
        if obj not in col_objs:
            stray_objects.append(obj.name)
        if obj != root and obj.parent != root:
            unparented_objects.append({"name": obj.name, "parent": obj.parent.name if obj.parent else None})
        if obj.type == "CAMERA":
            cameras.append(obj.name)
        elif obj.type == "FONT":
            font_objects.append(obj.name)
        elif obj.type == "LIGHT":
            light_count += 1
            if obj.visible_camera or obj.visible_glossy or obj.visible_transmission or obj.data.type not in ("AREA", "POINT"):
                bad_visible_lights.append({"name": obj.name, "type": obj.data.type})
        elif obj.type == "MESH":
            mesh_objs.append(obj)
            total_verts += len(obj.data.vertices)
            total_polys += len(obj.data.polygons)

    font_datablocks = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    external_fonts = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
    unpacked_images = [img.name for img in bpy.data.images if img.source == "FILE" and not img.packed_file]
    packed_images = [{"name": img.name, "size": list(img.size)} for img in bpy.data.images if img.packed_file]
    external_libs = [lib.filepath for lib in bpy.data.libraries]

    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        ev.to_mesh_clear()

    bounds_world = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }

    flat_mats, bump_mats, no_bump_mats = [], [], []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        has_bump = any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if has_bump:
            bump_mats.append(mat.name)
        else:
            no_bump_mats.append(mat.name)

    sat_report = run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006))
    normals_report = check_mesh_normals_and_integrity(mesh_objs)
    footprint_xy = baseline_info["footprint_polygon_xy"]
    containment_report = check_interior_containment(mesh_objs, footprint_xy)
    glazing_report = check_exterior_glazing(mesh_objs)
    brick_report = check_exposed_brick_indoors(mesh_objs, footprint_xy)

    rendered_paths = render_probes()

    report = {
        "review_round": "review_r03",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "contract": {
            "scenes": scenes,
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": (top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION]),
            "root_empty": root_info,
            "root_ok": root_ok,
            "stray_objects": stray_objects,
            "unparented_objects": unparented_objects,
            "cameras": cameras,
            "font_objects": font_objects,
            "font_datablocks": font_datablocks,
            "external_fonts": external_fonts,
            "unpacked_images": unpacked_images,
            "packed_images": packed_images,
            "external_libraries": external_libs,
            "bad_visible_lights": bad_visible_lights,
            "light_count": light_count,
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
        },
        "bounds_world_m": bounds_world,
        "baseline_comparison": baseline_info,
        "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
        "materials_summary": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_untextured_count": len(flat_mats),
            "flat_2node_untextured": flat_mats,
            "materials_with_bump_count": len(bump_mats),
            "materials_without_bump": no_bump_mats,
        },
        "sat_coplanar_audit": sat_report,
        "normals_and_integrity": normals_report,
        "interior_containment_audit": containment_report,
        "exterior_glazing_audit": glazing_report,
        "exposed_brick_indoors_audit": brick_report,
        "probe_renders": rendered_paths,
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote review_r03 inspection report to {REPORT_PATH}")
    return report


if __name__ == "__main__":
    rep = inspect_scene()
    print("=== REVIEW R03 INDEPENDENT SUMMARY ===")
    print("SHA match:", rep["sha256_matches_expected"])
    print("Contract:", {k: rep["contract"][k] for k in ["scene_ok", "sole_collection_ok", "root_ok", "stray_objects", "unparented_objects", "cameras", "font_objects", "font_datablocks", "unpacked_images", "external_libraries", "bad_visible_lights", "light_count", "mesh_count", "total_polys"]})
    print("Materials:", rep["materials_summary"])
    for tol in ("4mm", "6mm"):
        r = rep["sat_coplanar_audit"]["results"][tol]
        print(f"SAT {tol}: diff_mat sameN={r['diff_mat']['same_normal_count']} oppN={r['diff_mat']['opp_normal_count']} | cross_obj sameN={r['cross_obj_same_mat']['same_normal_count']} oppN={r['cross_obj_same_mat']['opp_normal_count']} | same_obj sameN={r['same_obj_same_mat']['same_normal_count']} oppN={r['same_obj_same_mat']['opp_normal_count']}")
    print("Normals:", {k: v["inverted_closed_components"] for k, v in rep["normals_and_integrity"].items()})
    print("Containment:", {k: rep["interior_containment_audit"][k] for k in ["min_interior_z", "max_interior_z", "outside_footprint_count", "above_roof_count", "below_f1_slab_count"]})
    print("Glazing:", {k: rep["exterior_glazing_audit"][k] for k in ["exterior_panes_found", "blocked_panes_count", "partial_obstruction_count"]})
    print("Exposed brick indoors:", rep["exposed_brick_indoors_audit"])
    print(f"Rendered {len(rep['probe_renders'])} independent r03 probe PNGs.")
