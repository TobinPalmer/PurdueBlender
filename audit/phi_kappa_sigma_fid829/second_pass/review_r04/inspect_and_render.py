"""Independent Second-Pass Review (review_r04) Technical Inspection & Cycles METAL GPU Verification Renderer
for Rank 182: Phi Kappa Sigma Fraternity (phi_kappa_sigma_fid829).
Read-only on the saved .blend asset; writes strictly under review_r04/.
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

ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/phi_kappa_sigma_fid829.blend"
BASELINE_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/phi_kappa_sigma_fid829/second_pass/baseline/baseline.blend"
MANIFEST_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/manifest.json"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/phi_kappa_sigma_fid829/second_pass/review_r04"
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

EXPECTED_SHA = "4c5a5f50602b14532924dd799e259a78e5ef001905c95f1d54a587b2545c327b"
EXPECTED_SCENE = "Building_phi_kappa_sigma_fid829"
EXPECTED_COLLECTION = "Asset_phi_kappa_sigma_fid829"
EXPECTED_ROOT = "AssetRoot_phi_kappa_sigma_fid829"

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
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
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
        "bounds_world_m": {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)], "z": [round(min(zs), 4), round(max(zs), 4)]},
        "footprint_vertex_count": len(footprint),
        "footprint_area_m2": round(poly_area_2d(footprint), 2),
        "footprint_polygon_xy": [[round(p[0], 5), round(p[1], 5)] for p in footprint],
    }


def point_in_poly_2d(px, py, poly):
    inside = False
    n = len(poly); j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-30) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_to_segment_2d(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-18: return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def signed_dist_poly_2d(px, py, poly):
    n = len(poly); min_d = 1e9
    for i in range(n):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % n]
        d = dist_point_to_segment_2d(px, py, ax, ay, bx, by)
        if d < min_d: min_d = d
    return -min_d if point_in_poly_2d(px, py, poly) else min_d


def clip_poly_2d_by_tri(subject, clip_tri):
    (x0, y0), (x1, y1), (x2, y2) = clip_tri
    area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    if abs(area2) < 1e-14: return []
    if area2 < 0: clip_tri = [clip_tri[0], clip_tri[2], clip_tri[1]]
    output = list(subject)
    for i in range(3):
        if not output: return []
        ax, ay = clip_tri[i]; bx, by = clip_tri[(i + 1) % 3]
        ex, ey = bx - ax, by - ay
        inp = output; output = []
        s = inp[-1]; s_in = (ex * (s[1] - ay) - ey * (s[0] - ax)) >= -1e-11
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
    all_verts, all_tris_idx, tri_meta = [], [], []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh(); me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base_v = len(all_verts)
        wverts = [mw @ v.co for v in me.vertices]
        all_verts.extend(wverts)
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            v0, v1, v2 = wverts[i0], wverts[i1], wverts[i2]
            cr = (v1 - v0).cross(v2 - v0); area2 = cr.length
            if area2 < 2e-7: continue
            n = cr / area2; d = n.dot(v0)
            ref = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
            t_u = n.cross(ref).normalized(); t_v = n.cross(t_u).normalized()
            mat_name = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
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
            "diff_mat": {"same_normal_count": 0, "opp_normal_count": 0, "same_normal_samples": []},
            "cross_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "same_normal_samples": []},
            "same_obj_same_mat": {"same_normal_count": 0, "opp_normal_count": 0, "same_normal_samples": []},
        }
    for i, j in pairs:
        if i >= j: continue
        obj_i, mat_i, poly_i, vi0, vi1, vi2, ni, di, tui, tvi = tri_meta[i]
        obj_j, mat_j, poly_j, vj0, vj1, vj2, nj, dj, tuj, tvj = tri_meta[j]
        if obj_i == obj_j and poly_i == poly_j: continue
        dot_n = ni.dot(nj)
        if abs(dot_n) < cos_tol: continue
        if min(abs(ni.dot(vj0) - di), abs(ni.dot(vj1) - di), abs(ni.dot(vj2) - di)) > max_tol: continue
        def proj2(v):
            dv = v - vi0
            return (dv.dot(tui), dv.dot(tvi))
        inter = clip_poly_2d_by_tri([proj2(vj0), proj2(vj1), proj2(vj2)], [(0.0, 0.0), proj2(vi1), proj2(vi2)])
        if len(inter) < 3: continue
        area = poly_area_2d(inter)
        if area < min_area: continue
        cx = sum(p[0] for p in inter) / len(inter); cy = sum(p[1] for p in inter) / len(inter)
        c3d_on_i = vi0 + tui * cx + tvi * cy
        sep_dist = abs(nj.dot(c3d_on_i) - dj)
        if sep_dist > max_tol: continue
        cat = "diff_mat" if mat_i != mat_j else ("cross_obj_same_mat" if obj_i != obj_j else "same_obj_same_mat")
        same_normal = dot_n > 0.0
        uvz = world_to_uvz(c3d_on_i)
        for tol in tolerances:
            if sep_dist <= tol:
                bucket = results[f"{int(round(tol * 1000))}mm"][cat]
                if same_normal:
                    bucket["same_normal_count"] += 1
                    if len(bucket["same_normal_samples"]) < 15:
                        bucket["same_normal_samples"].append({"obj_a": obj_i, "mat_a": mat_i, "obj_b": obj_j, "mat_b": mat_j, "sep_mm": round(sep_dist * 1000.0, 3), "uvz": [round(uvz[0], 3), round(uvz[1], 3), round(uvz[2], 3)]})
                else:
                    bucket["opp_normal_count"] += 1
    return {"triangles_tested": len(tri_meta), "elapsed_s": round(time.time() - t0, 2), "results": results}


def check_normals_centroid(mesh_objs):
    report = {}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        bm = bmesh.new(); bm.from_mesh(me); bm.transform(obj.matrix_world); bm.faces.ensure_lookup_table()
        visited = set(); pos_c = 0; neg_c = 0
        for f in bm.faces:
            if f.index in visited: continue
            comp = []; st = [f]; visited.add(f.index)
            while st:
                cur = st.pop(); comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited: visited.add(nf.index); st.append(nf)
            edges = set(e for fc in comp for e in fc.edges)
            if not all(len(e.link_faces) == 2 for e in edges): continue
            pts = [v.co for fc in comp for v in fc.verts]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for fc in comp:
                v0 = fc.verts[0].co - c
                for k in range(1, len(fc.verts) - 1):
                    vol += v0.dot((fc.verts[k].co - c).cross(fc.verts[k + 1].co - c)) / 6.0
            if vol > 1e-8: pos_c += 1
            elif vol < -1e-8: neg_c += 1
        bm.free(); ev.to_mesh_clear()
        report[obj.name] = {"closed_outward": pos_c, "closed_inverted": neg_c}
    return report


def check_interior_containment(mesh_objs, footprint_poly):
    ext_objs = [o for o in mesh_objs if o.name in EXTERIOR_OBJ_NAMES]
    int_objs = [o for o in mesh_objs if o.name in INTERIOR_OBJ_NAMES]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ext_verts, ext_tris = [], []
    for obj in ext_objs:
        ev = obj.evaluated_get(depsgraph); me = ev.to_mesh(); me.calc_loop_triangles()
        mw = obj.matrix_world; base = len(ext_verts)
        ext_verts.extend([mw @ v.co for v in me.vertices])
        for lt in me.loop_triangles:
            i0, i1, i2 = lt.vertices
            ext_tris.append((base + i0, base + i1, base + i2))
        ev.to_mesh_clear()
    ext_bvh = BVHTree.FromPolygons(ext_verts, ext_tris, all_triangles=True)
    out_fp, above_rf, below_f1 = 0, 0, 0
    min_z, max_z = 1e9, -1e9
    for obj in int_objs:
        ev = obj.evaluated_get(depsgraph); me = ev.to_mesh(); mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            min_z = min(min_z, w.z); max_z = max(max_z, w.z)
            if signed_dist_poly_2d(w.x, w.y, footprint_poly) > 0.005: out_fp += 1
            loc_dn, _, _, _ = ext_bvh.ray_cast(Vector((w.x, w.y, 20.0)), Vector((0.0, 0.0, -1.0)), 30.0)
            if loc_dn is None or w.z > loc_dn.z + 0.005: above_rf += 1
            if w.z < 0.275: below_f1 += 1
        ev.to_mesh_clear()
    return {"min_interior_z": round(min_z, 4), "max_interior_z": round(max_z, 4), "outside_footprint_count": out_fp, "above_roof_count": above_rf, "below_f1_slab_count": below_f1}


def check_exterior_glazing(mesh_objs):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    opaque_verts, opaque_tris, glass_components = [], [], []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph); me = ev.to_mesh(); me.calc_loop_triangles()
        mw = obj.matrix_world; mats = [m.name if m else "<NONE>" for m in obj.data.materials]
        base = len(opaque_verts); opaque_verts.extend([mw @ v.co for v in me.vertices])
        for lt in me.loop_triangles:
            mname = mats[lt.material_index] if 0 <= lt.material_index < len(mats) else "<NONE>"
            if "glass" not in mname.lower() and "glaz" not in mname.lower():
                i0, i1, i2 = lt.vertices
                opaque_tris.append((base + i0, base + i1, base + i2))
        if obj.name == "PKS_Glazing":
            bm = bmesh.new(); bm.from_mesh(me); bm.transform(mw); bm.faces.ensure_lookup_table()
            visited = set()
            for f in bm.faces:
                if f.index in visited: continue
                comp = []; st = [f]; visited.add(f.index)
                while st:
                    cur = st.pop(); comp.append(cur)
                    for e in cur.edges:
                        for nf in e.link_faces:
                            if nf.index not in visited: visited.add(nf.index); st.append(nf)
                pts = [v.co.copy() for fc in comp for v in fc.verts]
                center = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = max(comp, key=lambda fc: fc.calc_area()).normal.normalized()
                if abs(n.z) > 0.5: continue
                n = Vector((n.x, n.y, 0.0)).normalized(); horiz = Vector((-n.y, n.x, 0.0)).normalized()
                w_p = max((p - center).dot(horiz) for p in pts) - min((p - center).dot(horiz) for p in pts)
                h_p = max(p.z for p in pts) - min(p.z for p in pts)
                if w_p >= 0.10 and h_p >= 0.10:
                    glass_components.append({"center": center, "normal": n, "horiz": horiz, "w": w_p, "h": h_p})
            bm.free()
        ev.to_mesh_clear()
    opaque_bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris, all_triangles=True)
    blocked, partial = 0, 0
    for pane in glass_components:
        c, n, hv, w, h = pane["center"], pane["normal"], pane["horiz"], pane["w"], pane["h"]
        hp, hn = 0, 0
        for fy in (-0.30, 0.0, 0.30):
            for fx in (-0.30, 0.0, 0.30):
                p = c + hv * (fx * w) + Vector((0, 0, fy * h))
                if opaque_bvh.ray_cast(p + n * 0.08, n, 0.42)[0] is not None: hp += 1
                if opaque_bvh.ray_cast(p - n * 0.08, -n, 0.42)[0] is not None: hn += 1
        if hp >= 5 or hn >= 5: blocked += 1
        elif hp >= 2 or hn >= 2: partial += 1
    return {"exterior_panes_found": len(glass_components), "blocked_panes_count": blocked, "partial_obstruction_count": partial}


def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 5
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_nishita_world(scene, sun_elevation_deg=34.0, sun_rotation_deg=125.0, strength=0.26):
    world = bpy.data.worlds.get("ReviewWorldR04") or bpy.data.worlds.new("ReviewWorldR04")
    scene.world = world
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"; sky.sun_disc = True
    sky.sun_size = math.radians(1.0); sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(sun_elevation_deg)
    sky.sun_rotation = math.radians(sun_rotation_deg)
    sky.altitude = 200.0; sky.air_density = 1.0; sky.ozone_density = 1.0
    if hasattr(sky, "aerosol_density"): sky.aerosol_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("ReviewGroundMeshR04")
    obj = bpy.data.objects.new("ReviewGroundR04", mesh)
    scene.collection.objects.link(obj)
    c = uvz_to_world(15.0, 18.0, -0.015)
    bm = bmesh.new(); s = 120.0
    bm.faces.new((bm.verts.new(c + Vector((-s, -s, 0))), bm.verts.new(c + Vector((s, -s, 0))), bm.verts.new(c + Vector((s, s, 0))), bm.verts.new(c + Vector((-s, s, 0)))))
    bm.to_mesh(mesh); bm.free()
    mat = bpy.data.materials.new("ReviewGroundMatR04")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.18, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    mesh.materials.append(mat)


def point_camera(cam_obj, pos_uvz, target_uvz, lens=26.0):
    pos = uvz_to_world(*pos_uvz); tgt = uvz_to_world(*target_uvz)
    cam_obj.location = pos
    cam_obj.rotation_euler = (tgt - pos).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens; cam_obj.data.clip_start = 0.05; cam_obj.data.clip_end = 500.0


def render_probes():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene)
    add_review_ground(scene)
    cam_data = bpy.data.cameras.new("ReviewCamR04")
    cam_obj = bpy.data.objects.new("ReviewCamR04", cam_data)
    scene.collection.objects.link(cam_obj); scene.camera = cam_obj

    shots = [
        # Exterior hero confirmation
        ("r04_ext_01_wnw_hero.png", (-15.0, 22.0, 5.2), (10.0, 21.0, 4.6), 34.0, 32.0, 120.0, 0.28),
        # R03-F01 #1 + R03-F02: 2F South Lounge connector-side crown + single-silhouette sofa
        ("r04_int_01_2f_south_lounge_crown_sofa.png", (15.5, 6.2, 5.15), (9.5, 9.2, 5.35), 22.0, 30.0, 140.0, 0.22),
        # R03-F01 #2: 1F Dining Hall East wall crown + cased kitchen doorway + marble pass-through
        ("r04_int_02_dining_east_wall_passthrough.png", (6.5, 2.2, 1.70), (14.2, 6.5, 1.95), 24.0, 30.0, 140.0, 0.22),
        # R03-F01 #2 REVERSE: Kitchen side looking back at new service partition & marble pass-through
        ("r04_int_03_kitchen_passthrough_reverse.png", (16.2, 10.1, 1.75), (12.8, 7.6, 1.80), 22.0, 30.0, 140.0, 0.22),
        # R03-F01 #3: 1F Sun Porch East window wall crown & baseboard
        ("r04_int_04_sunporch_east_wall_trim.png", (12.4, 34.8, 1.65), (17.5, 36.2, 1.80), 20.0, 30.0, 140.0, 0.22),
        # R03-F01 #4: 2F Stair Gallery WNW pavilion window alcove wrap-around baseboard
        ("r04_int_05_2f_stair_alcove_baseboard.png", (15.8, 21.8, 5.00), (10.2, 22.3, 4.60), 22.0, 30.0, 140.0, 0.22),
        # R03-F02: 1F Great Room sofas/armchair rear silhouette & fireplace crown
        ("r04_int_06_great_room_sofa_back.png", (21.6, 25.5, 1.55), (17.2, 22.0, 1.50), 24.0, 30.0, 140.0, 0.22),
    ]
    rendered = []
    for fname, pos, tgt, lens, elev, rot, w_str in shots:
        out_path = os.path.join(RENDERS_DIR, fname)
        setup_nishita_world(scene, sun_elevation_deg=elev, sun_rotation_deg=rot, strength=w_str)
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
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    scenes = [s.name for s in bpy.data.scenes]
    scene = bpy.context.scene
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = bool(root and root.type == "EMPTY" and root.parent is None and all(abs(x) < 1e-6 for x in root.location) and all(abs(x) < 1e-6 for x in root.rotation_euler) and all(abs(x - 1.0) < 1e-6 for x in root.scale))
    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    stray, unparented, cameras, fonts, bad_lights, mesh_objs = [], [], [], [], [], []
    light_count, total_verts, total_polys = 0, 0, 0
    for obj in bpy.data.objects:
        if obj not in col_objs: stray.append(obj.name)
        if obj != root and obj.parent != root: unparented.append(obj.name)
        if obj.type == "CAMERA": cameras.append(obj.name)
        elif obj.type == "FONT": fonts.append(obj.name)
        elif obj.type == "LIGHT":
            light_count += 1
            if obj.visible_camera or obj.visible_glossy or obj.visible_transmission or obj.data.type not in ("AREA", "POINT"):
                bad_lights.append(obj.name)
        elif obj.type == "MESH":
            mesh_objs.append(obj)
            total_verts += len(obj.data.vertices); total_polys += len(obj.data.polygons)

    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    unpacked = [img.name for img in bpy.data.images if img.source == "FILE" and not img.packed_file]
    packed = [{"name": img.name, "size": list(img.size)} for img in bpy.data.images if img.packed_file]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys, zs = [], [], []
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph); me = ev.to_mesh(); mw = obj.matrix_world
        for v in me.vertices:
            w = mw @ v.co; xs.append(w.x); ys.append(w.y); zs.append(w.z)
        ev.to_mesh_clear()
    bounds = {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)], "z": [round(min(zs), 4), round(max(zs), 4)]}

    flat_mats, bump_mats = [], []
    for mat in bpy.data.materials:
        nt = mat.node_tree; nodes = [n.type for n in nt.nodes] if nt else []
        if not any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER", "TEX_MUSGRAVE")) and len(nodes) <= 2:
            flat_mats.append(mat.name)
        if any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT")):
            bump_mats.append(mat.name)

    sat_rep = run_sat_coplanar_audit(mesh_objs)
    norm_rep = check_normals_centroid(mesh_objs)
    cont_rep = check_interior_containment(mesh_objs, baseline_info["footprint_polygon_xy"])
    glaz_rep = check_exterior_glazing(mesh_objs)
    rendered = render_probes()

    report = {
        "review_round": "review_r04",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "contract": {
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": (top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION]),
            "root_ok": root_ok,
            "stray_objects": stray, "unparented_objects": unparented, "cameras": cameras,
            "font_objects": fonts, "font_datablocks": font_dbs, "unpacked_images": unpacked,
            "packed_images": packed, "external_libraries": ext_libs, "bad_visible_lights": bad_lights,
            "light_count": light_count, "mesh_count": len(mesh_objs), "total_verts": total_verts, "total_polys": total_polys,
        },
        "bounds_world_m": bounds,
        "baseline_comparison": baseline_info,
        "materials_summary": {"total_materials": len(bpy.data.materials), "flat_2node_untextured_count": len(flat_mats), "materials_with_bump_count": len(bump_mats)},
        "sat_coplanar_audit": sat_rep,
        "normals_centroid_audit": norm_rep,
        "interior_containment_audit": cont_rep,
        "exterior_glazing_audit": glaz_rep,
        "probe_renders": rendered,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote {REPORT_PATH}")
    return report


if __name__ == "__main__":
    rep = inspect_scene()
    print("=== R182 REVIEW R04 INDEPENDENT SUMMARY ===")
    print("SHA match:", rep["sha256_matches_expected"])
    print("Contract:", rep["contract"])
    print("Materials:", rep["materials_summary"])
    for tol in ("4mm", "6mm"):
        r = rep["sat_coplanar_audit"]["results"][tol]
        print(f"SAT {tol}: diff_mat sameN={r['diff_mat']['same_normal_count']} | cross_obj sameN={r['cross_obj_same_mat']['same_normal_count']} | same_obj sameN={r['same_obj_same_mat']['same_normal_count']}")
    print("Normals inverted:", {k: v["closed_inverted"] for k, v in rep["normals_centroid_audit"].items()})
    print("Containment:", rep["interior_containment_audit"])
    print("Glazing:", rep["exterior_glazing_audit"])
