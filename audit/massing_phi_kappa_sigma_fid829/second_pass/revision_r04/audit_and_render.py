"""Comprehensive Zero-Defect Audit & Cycles METAL GPU Verification Renderer
for Rank 182: Phi Kappa Sigma Fraternity (massing_phi_kappa_sigma_fid829) — revision_r03.

Mirrors the exact 3-category SAT coplanar overlap audit (4mm & 6mm), roof-overhead
interior containment check, 3x3 exterior glazing raycast, material audit, and
asset contract verification.

Usage:
  blender --background --python audit_and_render.py -- --no-render
  blender --background --python audit_and_render.py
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
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_phi_kappa_sigma_fid829.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/baseline/baseline.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r04"
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
META_PATH = os.path.join(OUT_DIR, "metadata.json")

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


def extract_baseline_footprint(baseline_path):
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
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        eval_obj.to_mesh_clear()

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
        if b not in adj[a]: adj[a].append(b)
        if a not in adj[b]: adj[b].append(a)

    visited = set()
    cycles = []
    for start in list(adj.keys()):
        if start in visited: continue
        cyc = [start]; visited.add(start)
        cur, prev = start, None
        while True:
            nbrs = [n for n in adj[cur] if n != prev]
            if not nbrs: break
            nxt = nbrs[0]
            if nxt == start or nxt in visited: break
            cyc.append(nxt); visited.add(nxt)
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
            "diff_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": [], "samples_by_pair": defaultdict(list)},
            "cross_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": [], "samples_by_pair": defaultdict(list)},
            "same_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "total_count": 0, "by_pair": defaultdict(int), "samples": [], "samples_by_pair": defaultdict(list)},
        }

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
            "obj_a": obj_i, "mat_a": mat_i,
            "obj_b": obj_j, "mat_b": mat_j,
            "same_normal": same_normal,
            "sep_mm": round(sep_dist * 1000.0, 3),
            "overlap_cm2": round(area * 10000.0, 2),
            "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)],
            "n": [round(ni.dot(U_AXIS), 2), round(ni.dot(V_AXIS), 2), round(ni.z, 2)],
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
                if same_normal and len(bucket["samples"]) < 40:
                    bucket["samples"].append(sample_rec)
                if same_normal and len(bucket["samples_by_pair"][pair_label]) < 6:
                    bucket["samples_by_pair"][pair_label].append(sample_rec)

    for tol_key in results:
        for cat in results[tol_key]:
            results[tol_key][cat]["by_pair"] = dict(sorted(results[tol_key][cat]["by_pair"].items(), key=lambda kv: -kv[1]))
            results[tol_key][cat]["samples_by_pair"] = dict(results[tol_key][cat]["samples_by_pair"])

    return {
        "triangles_tested": len(tri_meta),
        "elapsed_s": round(time.time() - t0, 2),
        "results": results,
    }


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
        ext_verts.extend([mw @ v.co for v in me.vertices])
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            ext_tris.append((base + i0, base + i1, base + i2))
        ev.to_mesh_clear()

    ext_bvh = BVHTree.FromPolygons(ext_verts, ext_tris, all_triangles=True)

    outside_footprint, above_roof, below_f1_slab = [], [], []
    min_int_z, max_int_z = 1e9, -1e9
    for obj in int_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            min_int_z = min(min_int_z, w.z)
            max_int_z = max(max_int_z, w.z)

            sd = signed_dist_poly_2d(w.x, w.y, footprint_poly)
            if sd > 0.005:
                uvz = world_to_uvz(w)
                outside_footprint.append({"obj": obj.name, "dist_mm": round(sd * 1000, 2), "uvz": [round(x, 3) for x in uvz]})

            loc_dn, _, _, _ = ext_bvh.ray_cast(Vector((w.x, w.y, 20.0)), Vector((0.0, 0.0, -1.0)), 30.0)
            if loc_dn is None or w.z > loc_dn.z + 0.005:
                uvz = world_to_uvz(w)
                above_roof.append({"obj": obj.name, "z": round(w.z, 4), "top_z": round(loc_dn.z, 4) if loc_dn else None, "uvz": [round(x, 3) for x in uvz]})

            if w.z < 0.275:
                uvz = world_to_uvz(w)
                below_f1_slab.append({"obj": obj.name, "z": round(w.z, 4), "uvz": [round(x, 3) for x in uvz]})
        ev.to_mesh_clear()

    return {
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
        opaque_verts.extend([mw @ v.co for v in me.vertices])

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
                if f.index in visited: continue
                comp, stack = [], [f]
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
                if abs(n.z) > 0.5: continue
                n = Vector((n.x, n.y, 0.0)).normalized()
                horiz = Vector((-n.y, n.x, 0.0)).normalized()
                up = Vector((0.0, 0.0, 1.0))
                hs = [(p - center).dot(horiz) for p in pts]
                zs = [(p - center).dot(up) for p in pts]
                w_pane, h_pane = max(hs) - min(hs), max(zs) - min(zs)
                if w_pane < 0.10 or h_pane < 0.10: continue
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
                    hits_pos += 1; info_pos.append((opaque_meta[ip][0], opaque_meta[ip][1], round(dp + 0.08, 3)))
                ln, _, in_, dn = opaque_bvh.ray_cast(p - n * 0.08, -n, 0.42)
                if ln is not None:
                    hits_neg += 1; info_neg.append((opaque_meta[in_][0], opaque_meta[in_][1], round(dn + 0.08, 3)))
        uvz = world_to_uvz(c)
        rec = {"pane_idx": idx, "size": [round(w, 2), round(h, 2)], "uvz": [round(x, 2) for x in uvz],
               "hits_pos_9": hits_pos, "hits_neg_9": hits_neg, "sample_pos": info_pos[:2], "sample_neg": info_neg[:2]}
        if hits_pos >= 5 or hits_neg >= 5: blocked.append(rec)
        elif hits_pos >= 2 or hits_neg >= 2: partial.append(rec)

    return {
        "exterior_panes_found": len(glass_components),
        "blocked_panes_count": len(blocked),
        "blocked_samples": blocked[:20],
        "partial_obstruction_count": len(partial),
        "partial_obstruction_samples": partial[:20],
    }


def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 4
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


def setup_nishita_world(scene, sun_elevation_deg=35.0, sun_rotation_deg=210.0, strength=0.30):
    world = bpy.data.worlds.get("AuditWorld") or bpy.data.worlds.new("AuditWorld")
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


def add_ground(scene):
    mesh = bpy.data.meshes.new("AuditGroundMesh")
    obj = bpy.data.objects.new("AuditGround", mesh)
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
    mat = bpy.data.materials.new("AuditGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    mesh.materials.append(mat)
    return obj


def point_camera(cam_obj, pos_uvz, target_uvz, lens=28.0, ortho=False, ortho_scale=46.0):
    pos = uvz_to_world(*pos_uvz)
    tgt = uvz_to_world(*target_uvz)
    cam_obj.location = pos
    direction = (tgt - pos).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def render_suite(only_names=None):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene)
    add_ground(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_shots = [
        ("ext_01_wnw_front_elev.png", (-18.0, 22.0, 5.5), (10.5, 22.0, 5.2), 34.0, 32.0, 120.0, 0.28, False),
        ("ext_02_wnw_pavilion_closeup.png", (1.2, 22.3, 3.8), (10.0, 22.3, 3.9), 38.0, 32.0, 115.0, 0.28, False),
        ("ext_03_ese_colonnade_sunlit.png", (44.0, 14.0, 5.2), (24.5, 22.8, 4.6), 34.0, 34.0, 290.0, 0.28, False),
        ("ext_04_north_sunporch_terrace.png", (21.0, 48.0, 4.8), (15.0, 34.0, 3.8), 32.0, 35.0, 225.0, 0.28, False),
        ("ext_05_mural_connector_chimney.png", (-5.0, 19.5, 4.6), (5.5, 9.8, 4.8), 38.0, 34.0, 130.0, 0.28, False),
        ("ext_06_south_wing_sunlit.png", (15.0, -18.0, 5.2), (11.5, 1.5, 4.6), 32.0, 34.0, 340.0, 0.28, False),
        ("ext_07_roof_rtus_chimney.png", (38.0, 44.0, 22.0), (15.5, 19.5, 9.5), 34.0, 40.0, 250.0, 0.28, False),
        ("ext_08_sw_hero_oblique.png", (-14.0, -12.0, 9.0), (13.0, 17.0, 4.8), 30.0, 35.0, 140.0, 0.28, False),
        ("ext_09_top_ortho.png", (13.5, 19.0, 50.0), (13.5, 19.0, 0.0), 35.0, 45.0, 220.0, 0.28, True),
    ]

    int_shots = [
        ("int_01_foyer_stair_frontdoor.png", (15.8, 19.8, 1.65), (10.5, 23.8, 2.25), 22.0),
        ("int_02_great_room_fireplace.png", (22.6, 27.5, 1.55), (17.8, 21.8, 1.45), 24.0),
        ("int_03_sunporch_conservatory.png", (11.6, 36.8, 1.55), (17.5, 34.5, 1.25), 22.0),
        ("int_04_trophy_den_pantry.png", (10.8, 18.2, 1.55), (14.8, 13.8, 1.35), 22.0),
        ("int_05_dining_hall_connector.png", (1.6, 1.5, 1.55), (11.8, 5.5, 1.30), 24.0),
        ("int_06_kitchen_sink_range.png", (15.5, 1.4, 1.60), (20.8, 7.8, 1.35), 22.0),
        ("int_06b_kitchen_range_hood.png", (21.4, 7.2, 1.55), (15.6, 2.2, 1.30), 24.0),
        ("int_07_rear_service_stair.png", (20.3, 11.4, 1.65), (22.2, 14.0, 2.10), 20.0),
        ("int_08_2f_chapter_billiards.png", (11.2, 28.4, 5.20), (21.5, 31.8, 4.75), 22.0),
        ("int_09_2f_stair_gallery.png", (16.4, 21.2, 5.20), (11.2, 24.5, 4.95), 20.0),
        ("int_10_2f_south_lounge_conn.png", (15.5, 6.2, 5.20), (7.5, 8.2, 4.85), 22.0),
        ("int_11_2f_corridor_doors.png", (17.1, 13.8, 5.15), (19.6, 12.2, 4.75), 22.0),
        ("int_12_2f_laundry_washers.png", (18.1, 14.0, 5.15), (19.3, 11.8, 4.45), 20.0),
        ("int_13_2f_bedroom_204.png", (11.4, 18.5, 5.20), (16.0, 14.8, 4.65), 22.0),
        ("int_14_2f_bath_vanity_stalls.png", (22.3, 9.8, 5.20), (18.4, 6.6, 4.65), 20.0),
        ("int_15_2f_bath_toilet_shower.png", (21.6, 7.2, 5.10), (19.4, 9.6, 4.55), 20.0),
        ("int_16_3f_lounge_stair.png", (16.2, 24.5, 8.45), (11.5, 20.5, 8.00), 22.0),
        ("int_17_3f_south_lounge_bed.png", (15.8, 6.8, 8.25), (6.8, 5.5, 7.95), 22.0),
        ("int_18_3f_corridor_baseboards.png", (16.77, 11.6, 8.10), (16.77, 26.0, 7.95), 24.0),
        ("int_19_2f_bedroom_202_end_walls.png", (15.5, 15.0, 5.20), (10.9, 18.6, 4.55), 22.0),
        ("int_20_3f_bedroom_end_walls.png", (15.5, 15.0, 8.50), (10.9, 18.6, 7.85), 22.0),
        ("int_21_laundry_detergent_macro.png", (17.9, 13.7, 5.15), (19.44, 12.3, 5.30), 32.0),
        ("int_22_kitchen_sink_legs_macro.png", (19.6, 2.6, 0.95), (22.2, 4.6, 0.75), 30.0),
        ("int_23_great_room_sofa_rear.png", (20.2, 19.6, 1.30), (20.2, 21.3, 0.85), 28.0),
        ("int_24_2f_south_lounge_walls.png", (15.5, 6.2, 5.20), (4.8, 6.0, 4.70), 22.0),
        ("int_25_great_room_fireplace_crown.png", (21.8, 23.2, 1.60), (16.7, 23.2, 2.40), 26.0),
        # R04 targeted verification probes for R03-F01 (1)-(4) & R03-F02:
        ("int_26_r04_2f_south_lounge_conn_crown.png", (15.0, 6.0, 5.25), (10.5, 9.6, 5.65), 22.0),
        ("int_27_r04_dining_east_wall_passthrough.png", (3.2, 2.2, 1.65), (12.5, 6.0, 2.10), 22.0),
        ("int_28_r04_dining_east_wall_closeup.png", (9.2, 4.2, 1.85), (15.0, 5.8, 2.15), 24.0),
        ("int_29_r04_sunporch_east_wall_trim.png", (12.2, 34.8, 1.60), (16.5, 36.2, 1.80), 20.0),
        ("int_30_r04_2f_stair_alcove_baseboard.png", (16.0, 21.8, 5.10), (10.2, 22.3, 4.70), 22.0),
        ("int_31_r04_sofa_back_side_macro.png", (14.4, 5.9, 4.65), (12.3, 6.65, 4.25), 28.0),
        ("int_32_r04_sunporch_sofa_3qtr_rear.png", (11.6, 36.8, 1.55), (15.5, 35.2, 1.25), 24.0),
    ]

    rendered_ext, rendered_int = [], []
    for fname, pos, tgt, lens, elev, rot, w_str, is_ortho in ext_shots:
        out_path = os.path.join(EXT_DIR, fname)
        if only_names and fname not in only_names:
            if os.path.exists(out_path):
                rendered_ext.append(out_path)
            continue
        setup_nishita_world(scene, sun_elevation_deg=elev, sun_rotation_deg=rot, strength=w_str)
        point_camera(cam_obj, pos, tgt, lens=lens, ortho=is_ortho, ortho_scale=46.0)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered_ext.append(out_path)

    setup_nishita_world(scene, sun_elevation_deg=30.0, sun_rotation_deg=140.0, strength=0.22)
    scene.cycles.samples = 48
    scene.cycles.adaptive_threshold = 0.03
    for fname, pos, tgt, lens in int_shots:
        out_path = os.path.join(INT_DIR, fname)
        if only_names and fname not in only_names:
            if os.path.exists(out_path):
                rendered_int.append(out_path)
            continue
        point_camera(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        rendered_int.append(out_path)

    return rendered_ext, rendered_int


def check_outward_normals(mesh_objs):
    """Verify 0 inverted closed mesh components via centroid-referenced signed volume."""
    total_closed = 0
    inverted = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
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
            is_closed = all(len(e.link_faces) == 2 for cf in comp for e in cf.edges)
            if not is_closed:
                continue
            total_closed += 1
            verts = {v for cf in comp for v in cf.verts}
            c = sum((v.co for v in verts), Vector((0.0, 0.0, 0.0))) / len(verts)
            vol6 = 0.0
            for cf in comp:
                a, b, d = cf.verts[0].co - c, cf.verts[1].co - c, cf.verts[2].co - c
                vol6 += a.dot(b.cross(d))
            if vol6 < -1e-9:
                inverted.append({"object": obj.name, "faces": len(comp), "vol": round(vol6 / 6.0, 6)})
        bm.free()
    return {"closed_components_checked": total_closed, "inverted_count": len(inverted), "inverted_samples": inverted[:10]}


def main():
    do_render = ("--no-render" not in sys.argv)
    only_names = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        only_names = set(sys.argv[idx + 1].split(","))
    sha = sha256_file(ASSET_PATH)
    baseline_info = extract_baseline_footprint(BASELINE_PATH)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scenes = [s.name for s in bpy.data.scenes]
    scene = bpy.context.scene
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]

    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = bool(
        root and root.type == "EMPTY" and root.parent is None
        and all(abs(x) < 1e-6 for x in root.location)
        and all(abs(x) < 1e-6 for x in root.rotation_euler)
        and all(abs(x - 1.0) < 1e-6 for x in root.scale)
    )

    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    stray, unparented, cameras, font_objs, bad_lights, mesh_objs = [], [], [], [], [], []
    light_count, total_verts, total_polys = 0, 0, 0
    for obj in bpy.data.objects:
        if obj not in col_objs: stray.append(obj.name)
        if obj != root and obj.parent != root: unparented.append(obj.name)
        if obj.type == "CAMERA": cameras.append(obj.name)
        elif obj.type == "FONT": font_objs.append(obj.name)
        elif obj.type == "LIGHT":
            light_count += 1
            if obj.visible_camera or obj.visible_glossy or obj.visible_transmission:
                bad_lights.append(obj.name)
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

    flat_mats, bump_mats = [], []
    for mat in bpy.data.materials:
        nt = mat.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE"))
        has_bump = any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if has_bump:
            bump_mats.append(mat.name)

    sat_report = run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006))
    normals_report = check_outward_normals(mesh_objs)
    containment_report = check_interior_containment(mesh_objs, baseline_info["footprint_polygon_xy"])
    glazing_report = check_exterior_glazing(mesh_objs)

    ext_renders, int_renders = ([], [])
    if do_render:
        ext_renders, int_renders = render_suite(only_names)

    report = {
        "revision": "revision_r04",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "contract": {
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": (top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION]),
            "root_ok": root_ok,
            "stray_objects": stray,
            "unparented_objects": unparented,
            "cameras": cameras,
            "font_objects": font_objs,
            "font_datablocks": font_datablocks,
            "external_fonts": external_fonts,
            "unpacked_images": unpacked_images,
            "packed_images": packed_images,
            "external_libraries": external_libs,
            "bad_visible_lights": bad_lights,
            "light_count": light_count,
            "mesh_count": len(mesh_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
        },
        "bounds_world_m": bounds_world,
        "baseline_bounds_world_m": baseline_info["bounds_world_m"],
        "materials_summary": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_untextured_count": len(flat_mats),
            "flat_2node_untextured": flat_mats,
            "materials_with_bump_count": len(bump_mats),
        },
        "sat_coplanar_audit": sat_report,
        "outward_normals_audit": normals_report,
        "interior_containment_audit": containment_report,
        "exterior_glazing_audit": glazing_report,
        "renders_exterior": ext_renders,
        "renders_interior": int_renders,
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(META_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("=== REVISION R04 AUDIT SUMMARY ===")
    print("Normals:", normals_report)
    print("SHA256:", sha)
    print("Contract OK:", report["contract"]["scene_ok"], report["contract"]["sole_collection_ok"], report["contract"]["root_ok"],
          "stray:", len(stray), "unparented:", len(unparented), "cams:", len(cameras), "fonts:", len(font_objs), len(font_datablocks),
          "unpacked:", len(unpacked_images), "bad_lights:", len(bad_lights), "verts:", total_verts, "polys:", total_polys)
    print("Bounds:", bounds_world)
    print("Baseline:", baseline_info["bounds_world_m"])
    print("Materials:", report["materials_summary"])
    for tol in ("4mm", "6mm"):
        r = sat_report["results"][tol]
        print(f"SAT {tol}:")
        for cat in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat"):
            print(f"  {cat}: sameN={r[cat]['same_normal_count']} oppN={r[cat]['opp_normal_count']} pairs={r[cat]['by_pair']}")
            if r[cat]["same_normal_count"] > 0:
                for s in r[cat]["samples"][:12]:
                    print("    SAMPLE:", s)
    print("Containment:", {k: containment_report[k] for k in ["min_interior_z", "max_interior_z", "outside_footprint_count", "above_roof_count", "below_f1_slab_count"]})
    if containment_report["above_roof_count"] > 0:
        print("  ABOVE_ROOF:", containment_report["above_roof_samples"][:10])
    if containment_report["outside_footprint_count"] > 0:
        print("  OUTSIDE_FP:", containment_report["outside_footprint_samples"][:10])
    if containment_report["below_f1_slab_count"] > 0:
        print("  BELOW_F1:", containment_report["below_f1_slab_samples"][:10])
    print("Glazing:", {k: glazing_report[k] for k in ["exterior_panes_found", "blocked_panes_count", "partial_obstruction_count"]})
    if glazing_report["blocked_panes_count"] > 0:
        print("  BLOCKED:", glazing_report["blocked_samples"][:10])
    if glazing_report["partial_obstruction_count"] > 0:
        print("  PARTIAL:", glazing_report["partial_obstruction_samples"][:10])


if __name__ == "__main__":
    main()
