"""Independent Blender 5.3.1 audit + Cycles verification probe renderer for R216 Evans Scholars House review_r01.
Strictly read-only with respect to the .blend asset; writes ONLY under review_r01/.
"""
import hashlib
import json
import math
import os
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BUILDING_ID = "massing_house_301841610_b6ad6ed"
ASSET_PATH = os.path.join(REPO_ROOT, "modular", "buildings", f"{BUILDING_ID}.blend")
REVIEW_DIR = os.path.join(REPO_ROOT, "audit", BUILDING_ID, "second_pass", "review_r01")
RENDERS_DIR = os.path.join(REVIEW_DIR, "renders")
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
os.makedirs(RENDERS_DIR, exist_ok=True)

THETA = -0.380506  # -21.801 deg
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_xy(u, v):
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T)


def xy_to_uv(x, y):
    return (x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tri_2d_overlap_area(a2, b2):
    def clip(poly, p1, p2):
        out = []
        if not poly:
            return out
        ex, ey = p2[0] - p1[0], p2[1] - p1[1]

        def inside(pt):
            return ex * (pt[1] - p1[1]) - ey * (pt[0] - p1[0]) >= -1e-9

        def intersect(s, e):
            dx, dy = e[0] - s[0], e[1] - s[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return s
            t_se = ((p1[0] - s[0]) * ey - (p1[1] - s[1]) * ex) / (-denom)
            return (s[0] + t_se * dx, s[1] + t_se * dy)

        prev = poly[-1]
        prev_in = inside(prev)
        for cur in poly:
            cur_in = inside(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur))
            prev, prev_in = cur, cur_in
        return out

    def signed_area(pts):
        s = 0.0
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            s += x1 * y2 - x2 * y1
        return 0.5 * s

    pA, pB = list(a2), list(b2)
    if signed_area(pA) < 0:
        pA.reverse()
    if signed_area(pB) < 0:
        pB.reverse()
    poly = pA
    for i in range(3):
        poly = clip(poly, pB[i], pB[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(signed_area(poly))


def run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006)):
    tris, aabbs = [], []
    max_eps = max(eps_list)
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "<none>" for m in me.materials]
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            v0, v1, v2 = wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]
            e1, e2 = v1 - v0, v2 - v0
            cr = e1.cross(e2)
            area2 = cr.length
            if area2 < 1e-8:
                continue
            n = cr / area2
            d = n.dot(v0)
            u_ax = e1.normalized()
            v_ax = n.cross(u_ax)
            mat_name = mats[lt.material_index] if lt.material_index < len(mats) else "<none>"
            tris.append((v0, v1, v2, n, d, obj.name, mat_name, u_ax, v_ax))
            aabbs.append((
                min(v0.x, v1.x, v2.x) - max_eps, max(v0.x, v1.x, v2.x) + max_eps,
                min(v0.y, v1.y, v2.y) - max_eps, max(v0.y, v1.y, v2.y) + max_eps,
                min(v0.z, v1.z, v2.z) - max_eps, max(v0.z, v1.z, v2.z) + max_eps,
            ))

    plane_buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n, d = t[3], t[4]
        if n.x < -1e-4 or (abs(n.x) <= 1e-4 and (n.y < -1e-4 or (abs(n.y) <= 1e-4 and n.z < 0))):
            cn, cd = -n, -d
        else:
            cn, cd = n, d
        key = (round(cn.x * 20), round(cn.y * 20), round(cn.z * 20))
        plane_buckets[key].append((cd, idx))

    results = {}
    for eps in eps_list:
        results[f"{int(round(eps*1000))}mm"] = {
            "diff_mat_same_normal": 0,
            "cross_obj_same_mat_same_normal": 0,
            "same_obj_same_mat_same_normal": 0,
            "opp_normal_total": 0,
            "samples": [],
        }

    for key, items in plane_buckets.items():
        items.sort(key=lambda x: x[0])
        n_items = len(items)
        for a_pos in range(n_items):
            cd_a, i = items[a_pos]
            tA, bbA = tris[i], aabbs[i]
            for b_pos in range(a_pos + 1, n_items):
                cd_b, j = items[b_pos]
                if cd_b - cd_a > max_eps + 1e-4:
                    break
                bbB = aabbs[j]
                if bbA[1] < bbB[0] or bbB[1] < bbA[0] or bbA[3] < bbB[2] or bbB[3] < bbA[2] or bbA[5] < bbB[4] or bbB[5] < bbA[4]:
                    continue
                tB = tris[j]
                dot_n = tA[3].dot(tB[3])
                if abs(dot_n) < 0.998:
                    continue
                dist = abs(tA[3].dot(tB[0] - tA[0]))
                if dist > max_eps:
                    continue
                o, u_ax, v_ax = tA[0], tA[7], tA[8]
                a2 = [((p - o).dot(u_ax), (p - o).dot(v_ax)) for p in (tA[0], tA[1], tA[2])]
                b2 = [((p - o).dot(u_ax), (p - o).dot(v_ax)) for p in (tB[0], tB[1], tB[2])]
                area = tri_2d_overlap_area(a2, b2)
                if area < 1e-5:
                    continue
                same_n = dot_n > 0
                for eps in eps_list:
                    if dist <= eps:
                        rec = results[f"{int(round(eps*1000))}mm"]
                        if not same_n:
                            rec["opp_normal_total"] += 1
                        else:
                            if tA[6] != tB[6]:
                                rec["diff_mat_same_normal"] += 1
                                cat = "diff_mat"
                            elif tA[5] != tB[5]:
                                rec["cross_obj_same_mat_same_normal"] += 1
                                cat = "cross_obj_same_mat"
                            else:
                                rec["same_obj_same_mat_same_normal"] += 1
                                cat = "same_obj_same_mat"
                            if len(rec["samples"]) < 15:
                                c = (tA[0] + tA[1] + tA[2]) / 3.0
                                rec["samples"].append({
                                    "cat": cat,
                                    "pair": f"{tA[5]}:{tA[6]} <-> {tB[5]}:{tB[6]}",
                                    "dist_mm": round(dist * 1000, 2),
                                    "area_cm2": round(area * 1e4, 2),
                                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                                })
    return {"triangles_evaluated": len(tris), "results": results}


def run_closed_shells_audit(mesh_objs):
    total_closed, inverted = 0, []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp.append(cur)
                for e in cur.edges:
                    for lf in e.link_faces:
                        if lf.index not in visited:
                            visited.add(lf.index)
                            q.append(lf)
            edges_seen = set()
            is_closed = True
            for cf in comp:
                for e in cf.edges:
                    if e.index not in edges_seen:
                        edges_seen.add(e.index)
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                if not is_closed:
                    break
            if not is_closed or len(comp) < 4:
                continue
            total_closed += 1
            pts = [v.co for cf in comp for v in cf.verts]
            centroid = sum(pts, Vector((0, 0, 0))) / len(pts)
            vol = 0.0
            for cf in comp:
                v0 = cf.verts[0].co - centroid
                for k in range(1, len(cf.verts) - 1):
                    v1 = cf.verts[k].co - centroid
                    v2 = cf.verts[k + 1].co - centroid
                    vol += v0.dot(v1.cross(v2)) / 6.0
            if vol < -1e-7:
                inverted.append({
                    "object": obj.name,
                    "faces": len(comp),
                    "signed_vol": round(vol, 6),
                    "centroid": [round(centroid.x, 3), round(centroid.y, 3), round(centroid.z, 3)],
                })
        bm.free()
    return {"total_closed_shells": total_closed, "inverted_count": len(inverted), "inverted_samples": inverted[:20]}


def run_floating_audit(mesh_objs, tol_mm=18.0):
    tol = tol_mm / 1000.0
    furn = next((o for o in mesh_objs if "furn" in o.name.lower()), None)
    if not furn:
        return {"error": f"Furnishing mesh not found in {[o.name for o in mesh_objs]}"}

    support_verts, support_polys = [], []
    for obj in mesh_objs:
        if obj.name == furn.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            b = len(support_verts)
            support_verts.extend((wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]))
            support_polys.append((b, b + 1, b + 2))
    support_bvh = BVHTree.FromPolygons(support_verts, support_polys, all_triangles=True)

    bm = bmesh.new()
    bm.from_mesh(furn.data)
    bm.transform(furn.matrix_world)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    mats = [m.name if m else "<none>" for m in furn.data.materials]

    visited, islands = set(), []
    for f in bm.faces:
        if f.index in visited:
            continue
        comp = []
        q = deque([f])
        visited.add(f.index)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index)
                        q.append(lf)
        vset = {v.index: v.co.copy() for cf in comp for v in cf.verts}
        pts = list(vset.values())
        tris_i, iverts, ipolys = [], [], []
        for cf in comp:
            vs = [v.co.copy() for v in cf.verts]
            for k in range(1, len(vs) - 1):
                tris_i.append((vs[0], vs[k], vs[k + 1]))
                b = len(iverts)
                iverts.extend((vs[0], vs[k], vs[k + 1]))
                ipolys.append((b, b + 1, b + 2))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        mat_counts = defaultdict(int)
        for cf in comp:
            mname = mats[cf.material_index] if cf.material_index < len(mats) else "<none>"
            mat_counts[mname] += 1
        top_mat = max(mat_counts.items(), key=lambda kv: kv[1])[0]
        islands.append({
            "idx": len(islands),
            "pts": pts,
            "tris": tris_i,
            "bvh": BVHTree.FromPolygons(iverts, ipolys, all_triangles=True) if ipolys else None,
            "mn": mn,
            "mx": mx,
            "mat": top_mat,
            "faces": len(comp),
        })
    bm.free()

    def aabb_close(a, b, t):
        return not (
            a["mx"].x + t < b["mn"].x or b["mx"].x + t < a["mn"].x or
            a["mx"].y + t < b["mn"].y or b["mx"].y + t < a["mn"].y or
            a["mx"].z + t < b["mn"].z or b["mx"].z + t < a["mn"].z
        )

    def islands_touch(a, b, t):
        if not aabb_close(a, b, t):
            return False
        if a["bvh"] and b["bvh"] and a["bvh"].overlap(b["bvh"]):
            return True
        if b["bvh"]:
            for p in a["pts"]:
                loc, _, _, dist = b["bvh"].find_nearest(p, t)
                if loc is not None and dist <= t:
                    return True
        if a["bvh"]:
            for p in b["pts"]:
                loc, _, _, dist = a["bvh"].find_nearest(p, t)
                if loc is not None and dist <= t:
                    return True
        return False

    grounded = set()
    for isl in islands:
        hit = False
        if isl["bvh"] and isl["bvh"].overlap(support_bvh):
            hit = True
        else:
            for p in isl["pts"]:
                loc, _, _, dist = support_bvh.find_nearest(p, tol)
                if loc is not None and dist <= tol:
                    hit = True
                    break
        if hit:
            grounded.add(isl["idx"])

    cell = 0.5
    grid = defaultdict(list)
    for isl in islands:
        ix0, ix1 = int(math.floor((isl["mn"].x - tol) / cell)), int(math.floor((isl["mx"].x + tol) / cell))
        iy0, iy1 = int(math.floor((isl["mn"].y - tol) / cell)), int(math.floor((isl["mx"].y + tol) / cell))
        iz0, iz1 = int(math.floor((isl["mn"].z - tol) / cell)), int(math.floor((isl["mx"].z + tol) / cell))
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(isl["idx"])

    q = deque(grounded)
    while q:
        gi = q.popleft()
        g_isl = islands[gi]
        ix0, ix1 = int(math.floor((g_isl["mn"].x - tol) / cell)), int(math.floor((g_isl["mx"].x + tol) / cell))
        iy0, iy1 = int(math.floor((g_isl["mn"].y - tol) / cell)), int(math.floor((g_isl["mx"].y + tol) / cell))
        iz0, iz1 = int(math.floor((g_isl["mn"].z - tol) / cell)), int(math.floor((g_isl["mx"].z + tol) / cell))
        cands = set()
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    for ci in grid[(ix, iy, iz)]:
                        if ci not in grounded:
                            cands.add(ci)
        for ci in cands:
            if islands_touch(g_isl, islands[ci], tol):
                grounded.add(ci)
                q.append(ci)

    floating = []
    if len(grounded) < len(islands):
        g_verts, g_polys = list(support_verts), list(support_polys)
        for gi in grounded:
            for a, b, c in islands[gi]["tris"]:
                base = len(g_verts)
                g_verts.extend((a, b, c))
                g_polys.append((base, base + 1, base + 2))
        all_bvh = BVHTree.FromPolygons(g_verts, g_polys, all_triangles=True)
        for isl in islands:
            if isl["idx"] not in grounded:
                min_d = 999.0
                for p in isl["pts"]:
                    loc, _, _, dist = all_bvh.find_nearest(p)
                    if loc is not None and dist < min_d:
                        min_d = dist
                u, v = xy_to_uv((isl["mn"].x + isl["mx"].x) * 0.5, (isl["mn"].y + isl["mx"].y) * 0.5)
                floating.append({
                    "mat": isl["mat"],
                    "faces": isl["faces"],
                    "min_gap_mm": round(min_d * 1000.0, 1),
                    "uv_center": [round(u, 2), round(v, 2)],
                    "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
                })
        floating.sort(key=lambda x: -x["min_gap_mm"])

    return {
        "tol_mm": tol_mm,
        "total_islands": len(islands),
        "grounded_count": len(grounded),
        "floating_count": len(floating),
        "floating_samples": floating[:30],
    }


def run_glazing_blockage_audit(mesh_objs):
    glz = next((o for o in mesh_objs if "Glazing" in o.name), None)
    if not glz:
        return {"error": "Glazing mesh not found"}
    obs_v, obs_p, obs_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == glz.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        mats = [m.name if m else "<none>" for m in me.materials]
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            b = len(obs_v)
            obs_v.extend((wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]))
            obs_p.append((b, b + 1, b + 2))
            obs_meta.append(f"{obj.name}:{mats[lt.material_index] if lt.material_index < len(mats) else '<none>'}")
    obs_bvh = BVHTree.FromPolygons(obs_v, obs_p, all_triangles=True)

    mw, me = glz.matrix_world, glz.data
    blocked, total = [], 0
    for poly in me.polygons:
        if poly.area < 0.05:
            continue
        total += 1
        pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
        center = sum(pts, Vector((0, 0, 0))) / len(pts)
        n = (mw.to_3x3() @ poly.normal).normalized()
        hit_pos = obs_bvh.ray_cast(center + n * 0.03, n, 0.25)
        hit_neg = obs_bvh.ray_cast(center - n * 0.03, -n, 0.25)
        if hit_pos[0] is not None and hit_neg[0] is not None:
            u, v = xy_to_uv(center.x, center.y)
            blocked.append({
                "poly": poly.index,
                "uv": [round(u, 2), round(v, 2)],
                "z": round(center.z, 2),
                "blocker": f"{obs_meta[hit_pos[2]]} / {obs_meta[hit_neg[2]]}",
            })
    return {"total_glazing_polys": total, "blocked_count": len(blocked), "blocked_samples": blocked[:20]}


def run_uv_mirror_audit(mesh_objs):
    img_mats = set()
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img_mats.add(m.name)
    neg_uv_faces, total_img_faces = [], 0
    for obj in mesh_objs:
        me = obj.data
        if not me.uv_layers:
            continue
        uv_layer = me.uv_layers.active.data
        mats = [m.name if m else "<none>" for m in me.materials]
        mw = obj.matrix_world
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "<none>"
            if mname not in img_mats or poly.area < 0.08:
                continue
            n_w = (mw.to_3x3() @ poly.normal).normalized()
            if "Rug" in mname and n_w.z < 0.5:
                continue
            total_img_faces += 1
            uvs = [uv_layer[li].uv for li in poly.loop_indices]
            area = sum(uvs[i][0] * uvs[(i + 1) % len(uvs)][1] - uvs[(i + 1) % len(uvs)][0] * uvs[i][1] for i in range(len(uvs)))
            if area < -1e-6:
                c = mw @ poly.center
                neg_uv_faces.append({
                    "object": obj.name,
                    "mat": mname,
                    "uv_signed_area": round(0.5 * area, 5),
                    "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                })
    return {
        "image_materials": sorted(img_mats),
        "total_image_textured_faces": total_img_faces,
        "mirrored_uv_face_count": len(neg_uv_faces),
        "samples": neg_uv_faces[:15],
    }


def run_brick_shader_coord_audit():
    """Detect ShaderNodeTexBrick materials fed by Object coordinates (causes vertical stripes on vertical walls)."""
    bad = []
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_BRICK":
                vec_in = n.inputs.get("Vector")
                if vec_in and vec_in.is_linked:
                    src = vec_in.links[0].from_node
                    src_sock = vec_in.links[0].from_socket.name
                    if src.type == "MAPPING":
                        m_in = src.inputs.get("Vector")
                        if m_in and m_in.is_linked:
                            src = m_in.links[0].from_node
                            src_sock = m_in.links[0].from_socket.name
                    if src.type == "TEX_COORD" and src_sock == "Object":
                        bad.append(m.name)
    return sorted(set(bad))


def setup_probe_scene(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    used_gpu = False
    for backend in ("METAL", "CUDA", "OPTIX"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
            devs = [d for d in prefs.devices if d.type != "CPU"]
            if devs:
                for d in prefs.devices:
                    d.use = True
                scene.cycles.device = "GPU"
                used_gpu = True
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 48
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"

    world = bpy.data.worlds.new("ProbeWorld")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(40)
    sky.sun_rotation = math.radians(-125)
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180, location=(0, 0, -0.02))
    gnd = bpy.context.active_object
    gnd.name = "_ProbeGround"
    gmat = bpy.data.materials.new("_ProbeLawn")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("_ProbeCam")
    cam = bpy.data.objects.new("_ProbeCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam, used_gpu


def aim_camera(cam, eye_uvz, target_uvz, lens=32.0):
    ex, ey = uv_to_xy(eye_uvz[0], eye_uvz[1])
    tx, ty = uv_to_xy(target_uvz[0], target_uvz[1])
    eye, tgt = Vector((ex, ey, eye_uvz[2])), Vector((tx, ty, target_uvz[2]))
    cam.location = eye
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 400.0
    cam.rotation_euler = (tgt - eye).normalized().to_track_quat("-Z", "Y").to_euler()


def main():
    t0 = time.time()
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene

    exp_scene = f"Building_{BUILDING_ID}"
    exp_col = f"Asset_{BUILDING_ID}"
    exp_root = f"AssetRoot_{BUILDING_ID}"

    top_cols = list(scene.collection.children)
    sole_col_ok = len(top_cols) == 1 and top_cols[0].name == exp_col
    col = bpy.data.collections.get(exp_col)
    root = bpy.data.objects.get(exp_root)
    root_ok = (
        root is not None
        and root.type == "EMPTY"
        and root.location.length < 1e-6
        and Vector(root.rotation_euler).length < 1e-6
        and (root.scale - Vector((1, 1, 1))).length < 1e-6
    )

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    stray = [o.name for o in bpy.data.objects if col and o.name not in col.objects]
    unparented = [o.name for o in bpy.data.objects if o.name != exp_root and o.parent != root]
    visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    xs, ys, zs = [], [], []
    total_verts, total_polys = 0, 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_polys += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    bounds_local = {
        "x": [round(min(xs), 4), round(max(xs), 4)],
        "y": [round(min(ys), 4), round(max(ys), 4)],
        "z": [round(min(zs), 4), round(max(zs), 4)],
        "size": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)],
    }

    unpacked_imgs, packed_imgs = [], []
    for img in bpy.data.images:
        if img.source == "GENERATED" or img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is None:
            unpacked_imgs.append({"name": img.name, "filepath": img.filepath})
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "filepath": img.filepath})

    ext_libs = [lib.filepath for lib in bpy.data.libraries]
    flat_shaders, bump_count = [], 0
    for m in bpy.data.materials:
        if m.name == "Dots Stroke":
            continue
        if not m.node_tree:
            flat_shaders.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        if any(n.type in ("BUMP", "NORMAL_MAP", "DISPLACEMENT") for n in nodes):
            bump_count += 1
        if len(nodes) <= 2:
            flat_shaders.append(m.name)

    brick_obj_coord_mats = run_brick_shader_coord_audit()
    sat_res = run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006))
    shells_res = run_closed_shells_audit(mesh_objs)
    float_18 = run_floating_audit(mesh_objs, tol_mm=18.0)
    float_25 = run_floating_audit(mesh_objs, tol_mm=25.0)
    glazing_res = run_glazing_blockage_audit(mesh_objs)
    uv_res = run_uv_mirror_audit(mesh_objs)

    report = {
        "building_id": BUILDING_ID,
        "asset_path": ASSET_PATH,
        "asset_sha256": asset_sha,
        "file_size_bytes": os.path.getsize(ASSET_PATH),
        "blender_version": bpy.app.version_string,
        "contract": {
            "scene_name": scene.name,
            "scene_ok": scene.name == exp_scene,
            "sole_collection_ok": sole_col_ok,
            "root_ok": root_ok,
            "object_count": len(bpy.data.objects),
            "mesh_count": len(mesh_objs),
            "mesh_names": sorted([o.name for o in mesh_objs]),
            "light_count": len(light_objs),
            "total_verts": total_verts,
            "total_polys": total_polys,
            "stray_objects": stray,
            "unparented_objects": unparented,
            "camera_objects": [o.name for o in cam_objs],
            "font_objects": [o.name for o in font_objs],
            "font_datablocks": [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"],
            "external_libraries": ext_libs,
            "visible_any_ray_lights": visible_lights,
            "packed_images": packed_imgs,
            "unpacked_images": unpacked_imgs,
        },
        "bounds_local_m": bounds_local,
        "materials": {
            "total_materials": len([m for m in bpy.data.materials if m.name != "Dots Stroke"]),
            "flat_2node_count": len(flat_shaders),
            "flat_2node_names": flat_shaders,
            "bump_material_count": bump_count,
            "brick_tex_object_coord_materials": brick_obj_coord_mats,
        },
        "sat_coplanar_audit": sat_res,
        "closed_shells_audit": shells_res,
        "floating_18mm_audit": float_18,
        "floating_25mm_audit": float_25,
        "glazing_blockage_audit": glazing_res,
        "uv_mirror_audit": uv_res,
    }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[R216 R01 AUDIT DONE in {time.time()-t0:.1f}s] Report -> {REPORT_PATH}")
    print(json.dumps({
        "sha256": asset_sha,
        "sat_4mm": {k: v for k, v in sat_res["results"]["4mm"].items() if k != "samples"},
        "sat_6mm": {k: v for k, v in sat_res["results"]["6mm"].items() if k != "samples"},
        "inverted_shells": shells_res["inverted_count"],
        "floating_18mm": float_18.get("floating_count", float_18),
        "floating_25mm": float_25.get("floating_count", float_25),
        "blocked_glazing": glazing_res["blocked_count"],
        "mirrored_uvs": uv_res["mirrored_uv_face_count"],
        "flat_shaders": len(flat_shaders),
        "brick_obj_coord_mats": brick_obj_coord_mats,
    }, indent=2))

    # 8 Targeted Independent Cycles Verification Probes
    cam, used_gpu = setup_probe_scene(scene)
    probes = [
        ("r01_probe_ext_01_east_birdseye_match.png", (46.0, 2.0, 32.0), (14.0, 0.0, 4.0), 42.0, -0.3),
        ("r01_probe_ext_02_south_awning_brick.png", (-2.0, -21.0, 3.0), (-2.0, -7.8, 3.0), 32.0, -0.3),
        ("r01_probe_ext_03_north_patio_hvac.png", (4.0, 28.0, 12.0), (2.0, 7.6, 3.5), 34.0, -0.3),
        ("r01_probe_int_01_director_bed_door.png", (-22.0, -11.5, 1.55), (-17.2, -8.3, 1.45), 26.0, 0.5),
        ("r01_probe_int_02_director_ensuite_bath.png", (-18.9, -4.5, 1.55), (-15.8, -6.5, 1.25), 24.0, 0.6),
        ("r01_probe_int_03_kitchen_sink_coffee.png", (-8.5, 4.5, 1.65), (-13.5, 2.5, 1.15), 24.0, 0.5),
        ("r01_probe_int_04_2f_west_spa_bath.png", (-22.0, 10.5, 4.95), (-16.5, 5.2, 4.65), 24.0, 0.6),
        ("r01_probe_int_05_2f_east_spa_bath.png", (18.4, 9.8, 4.95), (21.5, 5.5, 4.75), 24.0, 0.6),
    ]
    for fname, eye, tgt, lens, exp in probes:
        aim_camera(cam, eye, tgt, lens=lens)
        scene.view_settings.exposure = exp
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} (GPU={used_gpu})")


if __name__ == "__main__":
    main()
