"""Independent Second-Pass Technical Inspection & Cycles METAL GPU Probe Renderer
for Rank 182: Phi Kappa Sigma Fraternity (massing_phi_kappa_sigma_fid829).
"""

import bpy
import bmesh
import math
import json
import os
import sys
import hashlib
import time
from collections import defaultdict
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_phi_kappa_sigma_fid829.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/baseline/baseline.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r01"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

EXPECTED_SHA = "cb7fc72d8304add5c0645f5bcc32e3ff4cd0f322f4344c33dcea3208a0045260"
EXPECTED_SCENE = "Building_massing_phi_kappa_sigma_fid829"
EXPECTED_COLLECTION = "Asset_massing_phi_kappa_sigma_fid829"
EXPECTED_ROOT = "AssetRoot_massing_phi_kappa_sigma_fid829"

# Local architectural frame from research dossier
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


def extract_baseline_footprint(baseline_path):
    """Open baseline.blend in a clean pass to extract world bounds & 13-vertex GIS ground polygon."""
    bpy.ops.wm.open_mainfile(filepath=baseline_path)
    xs, ys, zs = [], [], []
    edges_z0 = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        mw = obj.matrix_world
        for v in mesh.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)
        eval_obj.to_mesh_clear()

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        for e in bm.edges:
            if abs(e.verts[0].co.z) < 0.02 and abs(e.verts[1].co.z) < 0.02:
                has_vert = any(abs(f.normal.z) < 0.2 for f in e.link_faces)
                if has_vert:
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
    area = poly_area_2d(footprint)
    return {
        "bounds_world_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "footprint_vertex_count": len(footprint),
        "footprint_area_m2": round(area, 2),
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
    projx, projy = ax + t * vx, ay + t * vy
    return math.hypot(px - projx, py - projy)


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
    """True tangent-plane triangulated SAT coplanar overlap audit across ALL THREE categories:
    1. diff_mat
    2. cross_obj_same_mat
    3. same_obj_same_mat
    """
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
            e1 = v1 - v0
            e2 = v2 - v0
            cr = e1.cross(e2)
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
            "diff_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": []},
            "cross_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": []},
            "same_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": []},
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

        d0 = abs(ni.dot(vj0) - di)
        d1 = abs(ni.dot(vj1) - di)
        d2 = abs(ni.dot(vj2) - di)
        if min(d0, d1, d2) > max_tol:
            continue

        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))

        ti_2d = [(0.0, 0.0), proj2(vi1), proj2(vi2)]
        tj_2d = [proj2(vj0), proj2(vj1), proj2(vj2)]

        inter = clip_poly_2d_by_tri(tj_2d, ti_2d)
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
        sample_rec = {
            "obj_a": obj_i,
            "mat_a": mat_i,
            "obj_b": obj_j,
            "mat_b": mat_j,
            "same_normal": same_normal,
            "sep_mm": round(sep_dist * 1000.0, 3),
            "overlap_cm2": round(area * 10000.0, 2),
            "world": [round(c3d_on_i.x, 3), round(c3d_on_i.y, 3), round(c3d_on_i.z, 3)],
            "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
        }

        for tol in tolerances:
            if sep_dist <= tol:
                key = f"{int(round(tol * 1000))}mm"
                bucket = results[key][cat]
                bucket["total_count"] += 1
                if same_normal:
                    bucket["same_normal_count"] += 1
                else:
                    bucket["opp_normal_count"] += 1
                bucket["by_pair"][pair_label] += 1
                if len(bucket["samples"]) < 20:
                    bucket["samples"].append(sample_rec)

    # Convert defaultdicts to plain dicts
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


def check_interior_containment(mesh_objs, footprint_poly):
    """Verify 0 interior mesh vertices protrude outside exterior footprint/roof envelope
    and 0 interior vertices pierce below Floor 1 slab (z < 0.28m).
    """
    ext_objs = [o for o in mesh_objs if o.name in EXTERIOR_OBJ_NAMES]
    int_objs = [o for o in mesh_objs if o.name in INTERIOR_OBJ_NAMES]

    depsgraph = bpy.context.evaluated_depsgraph_get()
    ext_verts = []
    ext_tris = []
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

    outside_footprint = []
    above_roof = []
    below_f1_slab = []
    min_int_z = 1e9
    max_int_z = -1e9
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
                outside_footprint.append({
                    "obj": obj.name,
                    "dist_outside_mm": round(sd * 1000.0, 2),
                    "world": [round(w.x, 3), round(w.y, 3), round(w.z, 3)],
                    "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
                })

            loc_dn, _, _, _ = ext_bvh.ray_cast(Vector((w.x, w.y, 20.0)), Vector((0.0, 0.0, -1.0)), 30.0)
            if loc_dn is None or w.z > loc_dn.z + 0.005:
                uvz = world_to_uvz(w)
                above_roof.append({
                    "obj": obj.name,
                    "z": round(w.z, 4),
                    "local_ext_top_z": round(loc_dn.z, 4) if loc_dn else None,
                    "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
                })

            # Floor 1 slab top is at z=0.28m / structure starts at 0.30m; check below 0.275m
            if w.z < 0.275:
                uvz = world_to_uvz(w)
                below_f1_slab.append({
                    "obj": obj.name,
                    "z": round(w.z, 4),
                    "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
                })

        int_obj_summaries[obj.name] = {"z_min": round(oz_min, 4), "z_max": round(oz_max, 4), "verts": len(me.vertices)}
        ev.to_mesh_clear()

    return {
        "exterior_objects": [o.name for o in ext_objs],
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
    """Find all glass panes in PKS_Glazing (connected components) and run 3x3 inward/outward raycast."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    opaque_verts = []
    opaque_tris = []
    opaque_meta = []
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
                glass_components.append({
                    "obj": obj.name,
                    "center": center,
                    "normal": n,
                    "horiz": horiz,
                    "up": up,
                    "w": w_pane,
                    "h": h_pane,
                })
            bm.free()

        ev.to_mesh_clear()

    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris, all_triangles=True)

    blocked = []
    partial_hits = []
    for idx, pane in enumerate(glass_components):
        c = pane["center"]
        n = pane["normal"]
        hvec = pane["horiz"]
        uvec = pane["up"]
        w = pane["w"]
        h = pane["h"]

        # 3x3 grid across inner 60% of pane; start ray 0.08m clear of glass plane to skip muntins/sash, cast 0.45m both sides
        hits_pos = 0
        hits_neg = 0
        hit_info_pos = []
        hit_info_neg = []
        for fy in (-0.30, 0.0, 0.30):
            for fx in (-0.30, 0.0, 0.30):
                p = c + hvec * (fx * w) + uvec * (fy * h)
                lp, _, ip, dp = opaque_bvh.ray_cast(p + n * 0.08, n, 0.42)
                if lp is not None:
                    hits_pos += 1
                    hit_info_pos.append((opaque_meta[ip][0], opaque_meta[ip][1], round(dp + 0.08, 3)))
                ln, _, in_, dn = opaque_bvh.ray_cast(p - n * 0.08, -n, 0.42)
                if ln is not None:
                    hits_neg += 1
                    hit_info_neg.append((opaque_meta[in_][0], opaque_meta[in_][1], round(dn + 0.08, 3)))

        uvz = world_to_uvz(c)
        rec = {
            "pane_idx": idx,
            "size": [round(w, 2), round(h, 2)],
            "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
            "hits_pos_9": hits_pos,
            "hits_neg_9": hits_neg,
            "sample_pos": hit_info_pos[:2],
            "sample_neg": hit_info_neg[:2],
        }
        if hits_pos >= 5 or hits_neg >= 5:
            blocked.append(rec)
        elif hits_pos >= 2 or hits_neg >= 2:
            partial_hits.append(rec)

    return {
        "exterior_panes_found": len(glass_components),
        "blocked_panes_count": len(blocked),
        "blocked_samples": blocked[:20],
        "partial_obstruction_count": len(partial_hits),
        "partial_obstruction_samples": partial_hits[:20],
    }


def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 64
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_nishita_world(scene, sun_elevation_deg=35.0, sun_rotation_deg=210.0, strength=0.35):
    world = bpy.data.worlds.get("ReviewWorld") or bpy.data.worlds.new("ReviewWorld")
    scene.world = world
    world.use_nodes = True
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
    """Temporary matte neutral campus turf ground plane at Z=-0.015 for exterior shadows (not saved)."""
    mesh = bpy.data.meshes.new("ReviewGroundMesh")
    obj = bpy.data.objects.new("ReviewGround", mesh)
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
    mat = bpy.data.materials.new("ReviewGroundMat")
    mat.use_nodes = True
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
    ground = add_review_ground(scene)

    cam_data = bpy.data.cameras.new("ReviewCam")
    cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Exterior shots: (filename, pos_uvz, target_uvz, lens, sun_elev, sun_rot_deg, world_str)
    # Note: +u is ESE (-22 deg), -u is WNW (158 deg), +v is NNE (68 deg), -v is SSW (-112 deg)
    # In Blender Nishita, sun_rotation=0 puts sun at -Y (south); rotating adjusts azimuth.
    exterior_shots = [
        ("probe_ext_01_wnw_pavilion_closeup.png", (1.5, 22.3, 3.6), (9.8, 22.3, 3.6), 40.0, 32.0, 115.0, 0.28),
        ("probe_ext_02_ese_colonnade_sunlit.png", (42.0, 14.0, 5.2), (24.5, 22.8, 4.6), 34.0, 34.0, 290.0, 0.28),
        ("probe_ext_03_north_sunporch_terrace.png", (21.0, 48.0, 4.8), (15.0, 34.0, 3.8), 32.0, 35.0, 225.0, 0.28),
        ("probe_ext_04_mural_connector_chimney.png", (-5.0, 19.5, 4.4), (5.5, 9.8, 4.8), 38.0, 34.0, 130.0, 0.28),
        ("probe_ext_05_roof_rtus_parapet.png", (38.0, 44.0, 22.0), (15.5, 19.5, 9.5), 34.0, 40.0, 250.0, 0.28),
        ("probe_ext_06_south_wing_elev_sunlit.png", (15.0, -18.0, 5.2), (11.5, 1.5, 4.6), 32.0, 34.0, 340.0, 0.28),
    ]

    # Interior shots: neutral soft exterior sky so interior lighting & window views look realistic
    interior_shots = [
        # 1F Foyer looking WNW toward front door, sidelights, stair left side & upper gallery
        ("probe_int_01_foyer_stair_upper.png", (15.8, 19.8, 1.65), (10.5, 23.8, 2.35), 22.0),
        # 1F Great Room close-up on fireplace, mantel, sofas, trophy case & French doors
        ("probe_int_02_great_room_fireplace.png", (22.6, 27.5, 1.55), (17.8, 21.8, 1.45), 24.0),
        # 1F North Sun Porch Conservatory
        ("probe_int_03_sunporch_conservatory.png", (11.6, 36.8, 1.55), (17.5, 34.5, 1.25), 22.0),
        # 1F Trophy Den & South Hall / Butler's Pantry
        ("probe_int_04_trophy_den_pantry.png", (10.8, 18.2, 1.55), (14.8, 13.8, 1.35), 22.0),
        # 1F Formal Dining Hall looking toward buffet, tables & patio doors
        ("probe_int_05_dining_hall_detail.png", (1.6, 1.5, 1.55), (11.8, 5.5, 1.30), 24.0),
        # 1F Commercial Kitchen opposite view (sink, reach-in coolers, island, range)
        ("probe_int_06_kitchen_sink_coolers.png", (15.5, 1.4, 1.60), (20.8, 7.8, 1.35), 22.0),
        # 1F Rear Enclosed Service Stairwell
        ("probe_int_07_rear_service_stair.png", (20.3, 11.4, 1.65), (22.2, 14.0, 2.10), 20.0),
        # 2F Formal Chapter Meeting & Billiards Room
        ("probe_int_08_2f_chapter_billiards.png", (11.2, 28.4, 5.20), (21.5, 31.8, 4.75), 22.0),
        # 2F Upper Stair Gallery & balustrades
        ("probe_int_09_2f_stair_gallery.png", (16.4, 21.2, 5.20), (11.2, 24.5, 4.95), 20.0),
        # 2F South Wing Lounge & Connector study nook
        ("probe_int_10_2f_south_lounge_conn.png", (15.5, 6.2, 5.20), (7.5, 8.2, 4.85), 22.0),
        # 2F Laundry Room & main corridor door/hardware closeup
        ("probe_int_11_2f_laundry_corridor.png", (17.1, 13.8, 5.15), (19.6, 12.2, 4.75), 22.0),
        # 2F Communal Bathroom reverse angle (inside shower/toilet zone looking across vanity & stalls)
        ("probe_int_12_2f_bath_stalls_showers.png", (22.3, 9.8, 5.20), (18.4, 6.6, 4.65), 20.0),
        # 3F Stair Landing, Study Lounge & open railing
        ("probe_int_13_3f_lounge_stair.png", (16.2, 24.5, 8.45), (11.5, 20.5, 8.00), 22.0),
        # 3F South Wing Study Lounge & Bedroom corridor (lower 9.22m ceiling)
        ("probe_int_14_3f_south_lounge_bed.png", (15.8, 6.8, 8.25), (6.8, 5.5, 7.95), 22.0),
        # 2F Laundry Room interior closeup (washers/dryers/folding counter)
        ("probe_int_15_2f_laundry_inside.png", (18.1, 14.0, 5.15), (19.3, 11.8, 4.45), 20.0),
        # 2F Communal Bathroom interior closeup (inside toilet stall & shower bays)
        ("probe_int_16_2f_bath_toilet_shower.png", (21.6, 7.2, 5.10), (19.4, 9.6, 4.55), 20.0),
    ]

    rendered = []
    for fname, pos, tgt, lens, elev, rot, w_str in exterior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        if os.path.exists(out_path):
            rendered.append(out_path)
            continue
        setup_nishita_world(scene, sun_elevation_deg=elev, sun_rotation_deg=rot, strength=w_str)
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered.append(out_path)

    # Interior daylight sky (fast clean denoised Cycles METAL GPU)
    setup_nishita_world(scene, sun_elevation_deg=30.0, sun_rotation_deg=140.0, strength=0.22)
    scene.cycles.samples = 32
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    for fname, pos, tgt, lens in interior_shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        if os.path.exists(out_path):
            rendered.append(out_path)
            continue
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered.append(out_path)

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
        loc = list(root.location)
        rot = list(root.rotation_euler)
        scl = list(root.scale)
        root_ok = (
            all(abs(x) < 1e-6 for x in loc)
            and all(abs(x) < 1e-6 for x in rot)
            and all(abs(x - 1.0) < 1e-6 for x in scl)
            and root.parent is None
        )
        root_info = {"name": root.name, "loc": loc, "rot": rot, "scale": scl, "parent": None if root.parent is None else root.parent.name}

    stray_objects = []
    unparented_objects = []
    cameras = []
    font_objects = []
    bad_visible_lights = []
    lights_summary = []
    mesh_objs = []
    total_verts = 0
    total_polys = 0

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
            ld = obj.data
            vis_bad = (obj.visible_camera or obj.visible_glossy or obj.visible_transmission)
            if vis_bad or ld.type not in ("AREA", "POINT"):
                bad_visible_lights.append({
                    "name": obj.name,
                    "type": ld.type,
                    "visible_camera": obj.visible_camera,
                    "visible_glossy": obj.visible_glossy,
                    "visible_transmission": obj.visible_transmission,
                })
            uvz = world_to_uvz(obj.matrix_world.translation)
            lights_summary.append({
                "name": obj.name,
                "type": ld.type,
                "energy": round(ld.energy, 1),
                "uvz": [round(uvz[0], 2), round(uvz[1], 2), round(uvz[2], 2)],
            })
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
    mesh_summaries = []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = obj.matrix_world
        oxs, oys, ozs = [], [], []
        ous, ovs = [], []
        for v in me.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
            oxs.append(w.x); oys.append(w.y); ozs.append(w.z)
            u, vv, _ = world_to_uvz(w)
            ous.append(u); ovs.append(vv)
        mesh_summaries.append({
            "name": obj.name,
            "verts": len(me.vertices),
            "polys": len(me.polygons),
            "materials": [m.name if m else "<NONE>" for m in obj.data.materials],
            "bounds_world": {"x": [round(min(oxs), 3), round(max(oxs), 3)], "y": [round(min(oys), 3), round(max(oys), 3)], "z": [round(min(ozs), 3), round(max(ozs), 3)]},
            "bounds_uvz": {"u": [round(min(ous), 3), round(max(ous), 3)], "v": [round(min(ovs), 3), round(max(ovs), 3)], "z": [round(min(ozs), 3), round(max(ozs), 3)]},
        })
        ev.to_mesh_clear()

    bounds_world = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }

    mat_audit = []
    flat_mats = []
    bump_mats = []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        has_bump = any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"))
        mat_audit.append({"name": mat.name, "has_tex": has_tex, "has_bump": has_bump, "node_count": len(nodes)})
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if has_bump:
            bump_mats.append(mat.name)

    sat_report = run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006))
    footprint_xy = baseline_info["footprint_polygon_xy"]
    containment_report = check_interior_containment(mesh_objs, footprint_xy)
    glazing_report = check_exterior_glazing(mesh_objs)

    rendered_paths = render_probes()

    report = {
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "contract": {
            "scenes": scenes,
            "scene_ok": scenes == [EXPECTED_SCENE],
            "top_collections": top_cols,
            "all_collections": all_cols,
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
            "light_count": len(lights_summary),
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
        },
        "bounds_world_m": bounds_world,
        "baseline_comparison": baseline_info,
        "manifest_bounds_world_m": manifest_entry.get("bounds_world_m") if manifest_entry else None,
        "meshes": mesh_summaries,
        "materials_summary": {
            "total_materials": len(mat_audit),
            "flat_2node_untextured_count": len(flat_mats),
            "materials_with_bump_count": len(bump_mats),
            "materials_with_bump": bump_mats,
            "flat_2node_untextured": flat_mats,
        },
        "sat_coplanar_audit": sat_report,
        "interior_containment_audit": containment_report,
        "exterior_glazing_audit": glazing_report,
        "probe_renders": rendered_paths,
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote full inspection report to {REPORT_PATH}")
    return report


if __name__ == "__main__":
    rep = inspect_scene()
    print("=== FULL INSPECTION SUMMARY ===")
    print("SHA match:", rep["sha256_matches_expected"])
    print("Bounds:", rep["bounds_world_m"])
    print("Baseline:", rep["baseline_comparison"]["bounds_world_m"], "verts:", rep["baseline_comparison"]["footprint_vertex_count"], "area:", rep["baseline_comparison"]["footprint_area_m2"])
    print("Materials:", {k: rep["materials_summary"][k] for k in ["total_materials", "flat_2node_untextured_count", "materials_with_bump_count"]})
    for tol in ("4mm", "6mm"):
        r = rep["sat_coplanar_audit"]["results"][tol]
        print(f"SAT {tol}:")
        for cat in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat"):
            print(f"  {cat}: sameN={r[cat]['same_normal_count']} oppN={r[cat]['opp_normal_count']} total={r[cat]['total_count']} pairs={r[cat]['by_pair']}")
    ic = rep["interior_containment_audit"]
    print("Containment:", {k: ic[k] for k in ["min_interior_z", "max_interior_z", "outside_footprint_count", "above_roof_count", "below_f1_slab_count"]})
    eg = rep["exterior_glazing_audit"]
    print("Glazing:", {k: eg[k] for k in ["exterior_panes_found", "blocked_panes_count", "partial_obstruction_count"]})
    print(f"Rendered {len(rep['probe_renders'])} independent probe PNGs.")
