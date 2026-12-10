"""Strict Verifier-Parity Technical Audit & Cycles Metal GPU Renderer
for R216 Purdue University Evans Scholars House (massing_house_301841610_b6ad6ed) — revision_r01.
Matches independent verifier strictness:
  - BVH/plane-bucketed SAT 4mm & 6mm down to 0.1 cm^2 (1e-5 m^2)
  - Symmetric surface-to-surface connected-component grounding at 18mm & 25mm
  - Outward normals on all closed manifold shells
  - Exterior glazing blockage raycast
  - Right-reading UV mirror audit on all packed-RGBA image faces
  - Interior containment & contract verification
"""

import bpy
import bmesh
import math
import json
import os
import sys
import hashlib
import time
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301841610_b6ad6ed"
ASSET_PATH = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r02"
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
META_PATH = os.path.join(OUT_DIR, "metadata.json")

EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLLECTION = f"Asset_{ASSET_ID}"
EXPECTED_ROOT = f"AssetRoot_{ASSET_ID}"

THETA = -0.3805
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)
U_AXIS = Vector((COS_T, SIN_T, 0.0))
V_AXIS = Vector((-SIN_T, COS_T, 0.0))

INTERIOR_NAMES = {"ES_InteriorShell", "ES_InteriorFurniture"}
IMAGE_MAT_NAMES = {"ES_PedimentCrest", "ES_MonumentSign", "ES_ArtCrest", "ES_ArtComposite", "ES_ArtGolf", "ES_RugWoven"}


def uvz_to_local(u, v, z):
    return U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


def local_to_uvz(p):
    return (p.dot(U_AXIS), p.dot(V_AXIS), p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tri_2d_overlap_area(a2, b2):
    """Exact 2D Sutherland-Hodgman polygon intersection area of two triangles."""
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

    pA = list(a2)
    pB = list(b2)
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
    """Strict verifier-parity 3-category SAT coplanar overlap audit down to 0.1 cm^2 (1e-5 m^2)."""
    tris = []
    aabbs = []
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
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "<none>"
            tris.append((v0, v1, v2, n, d, obj.name, mname, u_ax, v_ax))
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
        results[f"{int(round(eps * 1000))}mm"] = {
            "diff_mat_same_normal": 0,
            "cross_obj_same_normal": 0,
            "same_obj_same_normal": 0,
            "opp_normal_total": 0,
            "samples": [],
        }

    for items in plane_buckets.values():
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
                        rec = results[f"{int(round(eps * 1000))}mm"]
                        if not same_n:
                            rec["opp_normal_total"] += 1
                        else:
                            if tA[6] != tB[6]:
                                rec["diff_mat_same_normal"] += 1
                                cat = "diff_mat"
                            elif tA[5] != tB[5]:
                                rec["cross_obj_same_normal"] += 1
                                cat = "cross_obj"
                            else:
                                rec["same_obj_same_normal"] += 1
                                cat = "same_obj"
                            if len(rec["samples"]) < 25:
                                c = (tA[0] + tA[1] + tA[2]) / 3.0
                                uvz = [round(x, 3) for x in local_to_uvz(c)]
                                rec["samples"].append({
                                    "cat": cat,
                                    "pair": f"{tA[5]}:{tA[6]} <-> {tB[5]}:{tB[6]}",
                                    "dist_mm": round(dist * 1000, 2),
                                    "area_cm2": round(area * 1e4, 2),
                                    "uvz": uvz,
                                })
    return {"triangles_evaluated": len(tris), "results": results}


def run_closed_shells_audit(mesh_objs):
    total_closed = 0
    inverted = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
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
            if len(comp) < 4 or not all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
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
                inverted.append({"object": obj.name, "faces": len(comp), "signed_vol": round(vol, 6)})
        bm.free()
    return {"total_closed_shells": total_closed, "inverted_count": len(inverted), "inverted_samples": inverted[:15]}


def run_floating_audit(mesh_objs, tol_mm=18.0):
    """Strict verifier-parity symmetric surface-to-surface connected-component grounding audit."""
    tol = tol_mm / 1000.0
    furn = bpy.data.objects.get("ES_InteriorFurniture")
    if not furn:
        return {"error": "ES_InteriorFurniture not found"}
    sup_v, sup_p = [], []
    for obj in mesh_objs:
        if obj.name == "ES_InteriorFurniture":
            continue
        mw = obj.matrix_world
        me = obj.data
        me.calc_loop_triangles()
        wv = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            b = len(sup_v)
            sup_v.extend((wv[lt.vertices[0]], wv[lt.vertices[1]], wv[lt.vertices[2]]))
            sup_p.append((b, b + 1, b + 2))
    support_bvh = BVHTree.FromPolygons(sup_v, sup_p, all_triangles=True)

    bm = bmesh.new()
    bm.from_mesh(furn.data)
    bm.transform(furn.matrix_world)
    bm.faces.ensure_lookup_table()
    mats = [m.name if m else "<none>" for m in furn.data.materials]
    visited = set()
    islands = []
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
        tris_i, iv, ip = [], [], []
        for cf in comp:
            vs = [v.co.copy() for v in cf.verts]
            for k in range(1, len(vs) - 1):
                tris_i.append((vs[0], vs[k], vs[k + 1]))
                b = len(iv)
                iv.extend((vs[0], vs[k], vs[k + 1]))
                ip.append((b, b + 1, b + 2))
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        mc = defaultdict(int)
        for cf in comp:
            mc[mats[cf.material_index] if cf.material_index < len(mats) else "<none>"] += 1
        islands.append({
            "idx": len(islands), "pts": pts, "tris": tris_i,
            "bvh": BVHTree.FromPolygons(iv, ip, all_triangles=True) if ip else None,
            "mn": mn, "mx": mx, "mat": max(mc.items(), key=lambda kv: kv[1])[0], "faces": len(comp),
        })
    bm.free()

    def aabb_close(a, b, t):
        return not (a["mx"].x + t < b["mn"].x or b["mx"].x + t < a["mn"].x or
                    a["mx"].y + t < b["mn"].y or b["mx"].y + t < a["mn"].y or
                    a["mx"].z + t < b["mn"].z or b["mx"].z + t < a["mn"].z)

    def islands_touch(a, b, t):
        if not aabb_close(a, b, t):
            return False
        if a["bvh"] and b["bvh"] and a["bvh"].overlap(b["bvh"]):
            return True
        if b["bvh"]:
            for p in a["pts"]:
                loc, _, _, d = b["bvh"].find_nearest(p, t)
                if loc is not None and d <= t:
                    return True
        if a["bvh"]:
            for p in b["pts"]:
                loc, _, _, d = a["bvh"].find_nearest(p, t)
                if loc is not None and d <= t:
                    return True
        return False

    grounded = set()
    for isl in islands:
        hit = bool(isl["bvh"] and isl["bvh"].overlap(support_bvh))
        if not hit:
            for p in isl["pts"]:
                loc, _, _, d = support_bvh.find_nearest(p, tol)
                if loc is not None and d <= tol:
                    hit = True
                    break
        if hit:
            grounded.add(isl["idx"])

    cell = 0.5
    grid = defaultdict(list)
    for isl in islands:
        for ix in range(int(math.floor((isl["mn"].x - tol) / cell)), int(math.floor((isl["mx"].x + tol) / cell)) + 1):
            for iy in range(int(math.floor((isl["mn"].y - tol) / cell)), int(math.floor((isl["mx"].y + tol) / cell)) + 1):
                for iz in range(int(math.floor((isl["mn"].z - tol) / cell)), int(math.floor((isl["mx"].z + tol) / cell)) + 1):
                    grid[(ix, iy, iz)].append(isl["idx"])

    q = deque(grounded)
    while q:
        gi = q.popleft()
        g_isl = islands[gi]
        cands = set()
        for ix in range(int(math.floor((g_isl["mn"].x - tol) / cell)), int(math.floor((g_isl["mx"].x + tol) / cell)) + 1):
            for iy in range(int(math.floor((g_isl["mn"].y - tol) / cell)), int(math.floor((g_isl["mx"].y + tol) / cell)) + 1):
                for iz in range(int(math.floor((g_isl["mn"].z - tol) / cell)), int(math.floor((g_isl["mx"].z + tol) / cell)) + 1):
                    for ci in grid[(ix, iy, iz)]:
                        if ci not in grounded:
                            cands.add(ci)
        for ci in cands:
            if islands_touch(g_isl, islands[ci], tol):
                grounded.add(ci)
                q.append(ci)

    floating = []
    if len(grounded) < len(islands):
        gv, gp = list(sup_v), list(sup_p)
        for gi in grounded:
            for a, b, c in islands[gi]["tris"]:
                base = len(gv); gv.extend((a, b, c)); gp.append((base, base + 1, base + 2))
        all_bvh = BVHTree.FromPolygons(gv, gp, all_triangles=True)
        for isl in islands:
            if isl["idx"] not in grounded:
                min_d = 999.0
                for p in isl["pts"]:
                    loc, _, _, d = all_bvh.find_nearest(p)
                    if loc is not None and d < min_d:
                        min_d = d
                c = 0.5 * (isl["mn"] + isl["mx"])
                u, v, z = local_to_uvz(c)
                floating.append({
                    "mat": isl["mat"], "faces": isl["faces"], "min_gap_mm": round(min_d * 1000.0, 1),
                    "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                    "z_range": [round(isl["mn"].z, 3), round(isl["mx"].z, 3)],
                })
        floating.sort(key=lambda x: -x["min_gap_mm"])

    return {"tol_mm": tol_mm, "total_islands": len(islands), "grounded_count": len(grounded),
            "floating_count": len(floating), "floating_samples": floating[:25]}


def run_glazing_blockage_audit(mesh_objs):
    glz = bpy.data.objects.get("ES_Glazing")
    if not glz:
        return {"error": "ES_Glazing not found"}
    obs_v, obs_p, obs_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "ES_Glazing":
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
        hp = obs_bvh.ray_cast(center + n * 0.03, n, 0.25)
        hn = obs_bvh.ray_cast(center - n * 0.03, -n, 0.25)
        if hp[0] is not None and hn[0] is not None:
            u, v, z = local_to_uvz(center)
            blocked.append({"uvz": [round(u, 2), round(v, 2), round(z, 2)], "blocker": f"{obs_meta[hp[2]]} / {obs_meta[hn[2]]}"})
    return {"total_glazing_polys": total, "blocked_count": len(blocked), "blocked_samples": blocked[:15]}


def run_uv_mirror_audit(mesh_objs):
    """Verify every packed-RGBA vertical image panel (crest, sign, framed art) has positive UV Jacobian (right-reading!)."""
    checked, mirrored = 0, []
    for obj in mesh_objs:
        me = obj.data
        if not me.uv_layers:
            continue
        uv_data = me.uv_layers.active.data
        mats = [m.name if m else "<none>" for m in me.materials]
        mw = obj.matrix_world
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "<none>"
            if mname not in IMAGE_MAT_NAMES or mname == "ES_RugWoven" or len(poly.loop_indices) < 3:
                continue
            checked += 1
            li = poly.loop_indices
            p0, p1, p2 = [mw @ me.vertices[me.loops[k].vertex_index].co for k in li[:3]]
            uv0, uv1, uv2 = [uv_data[k].uv for k in li[:3]]
            du1, dv1 = uv1.x - uv0.x, uv1.y - uv0.y
            du2, dv2 = uv2.x - uv0.x, uv2.y - uv0.y
            det = du1 * dv2 - du2 * dv1
            n = (mw.to_3x3() @ poly.normal).normalized()
            gn = (p1 - p0).cross(p2 - p0)
            if det * gn.dot(n) < 0:
                c = (p0 + p1 + p2) / 3.0
                mirrored.append({"obj": obj.name, "mat": mname, "uvz": [round(x, 2) for x in local_to_uvz(c)]})
    return {"checked_faces": checked, "mirrored_count": len(mirrored), "mirrored_samples": mirrored[:10]}


def check_interior_containment(mesh_objs):
    poly = [
        (-24.15, 12.53), (-14.94, 12.53), (-14.94, 7.62),
        (13.71, 7.62), (13.71, 11.97), (22.88, 11.97),
        (22.88, -11.82), (13.71, -11.82), (13.71, -8.00),
        (-14.94, -8.00), (-14.94, -12.86), (-24.15, -12.86),
    ]
    def _pip(u, v):
        inside, n, j = False, len(poly), len(poly) - 1
        for i in range(n):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > v) != (yj > v)) and (u < (xj - xi) * (v - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        return inside
    outside, above_roof, below_slab, checked = [], [], [], 0
    for o in mesh_objs:
        if o.name not in INTERIOR_NAMES:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            checked += 1
            u, vv, z = local_to_uvz(mw @ v.co)
            if not _pip(u, vv) and len(outside) < 10:
                outside.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
            if z > 6.485 and len(above_roof) < 10:
                above_roof.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
            if z < 0.355 and len(below_slab) < 10:
                below_slab.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
    return {"verts_checked": checked, "outside_count": len(outside), "above_roof_count": len(above_roof),
            "below_slab_count": len(below_slab), "outside_samples": outside, "above_samples": above_roof, "below_samples": below_slab}


def setup_cycles_metal(scene, samples=36, res=(1280, 800)):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 512
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_sky(scene, elev=34.0, rot=215.0, strength=0.085):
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
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground(scene):
    me = bpy.data.meshes.new("AuditGroundMesh")
    obj = bpy.data.objects.new("AuditGround", me)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    s = 120.0
    bm.faces.new([bm.verts.new(Vector((x, y, -0.015))) for x, y in ((-s, -s), (s, -s), (s, s), (-s, s))])
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("AuditGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.14, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat)
    return obj


def point_cam(cam_obj, pos_uvz, tgt_uvz, lens=28.0, ortho=False, ortho_scale=64.0):
    pos = uvz_to_local(*pos_uvz)
    tgt = uvz_to_local(*tgt_uvz)
    cam_obj.location = pos
    cam_obj.rotation_euler = (tgt - pos).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def render_cutaways(scene, cam_obj, int_dir, skip_existing=False):
    cut_paths = []
    specs = [
        ("int_cut_01_floor1.png", 2.85, (0.0, -40.0, 44.0), (0.0, 0.0, 1.2)),
        ("int_cut_02_floor2.png", 5.95, (0.0, -40.0, 48.0), (0.0, 0.0, 4.6)),
    ]
    orig_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "AuditGround"]
    setup_sky(scene, elev=48.0, rot=200.0, strength=0.095)
    scene.cycles.samples = 32
    for fname, z_cut, pos, tgt in specs:
        out_p = os.path.join(int_dir, fname)
        if skip_existing and os.path.exists(out_p):
            cut_paths.append(out_p)
            continue
        sliced = []
        for o in orig_objs:
            o.hide_render = True
            if o.name == "ES_RoofSystem":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True, use_snap_center=False)
            me = bpy.data.meshes.new(f"_cut_{o.name}")
            bm.to_mesh(me); bm.free()
            for m in o.data.materials:
                me.materials.append(m)
            co = bpy.data.objects.new(f"_cut_{o.name}", me)
            scene.collection.objects.link(co)
            sliced.append(co)
        point_cam(cam_obj, pos, tgt, lens=28.0)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        cut_paths.append(out_p)
        for co in sliced:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)
        for o in orig_objs:
            o.hide_render = False
    return cut_paths


def render_suite(skip_existing=False):
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene, samples=36, res=(1280, 800))
    add_ground(scene)
    cam_d = bpy.data.cameras.new("AuditCam")
    cam_o = bpy.data.objects.new("AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    ext_shots = [
        ("ext_01_east_portico_hero.png",     (54.0, -6.0, 7.5),   (22.0, 1.5, 4.8),   34.0, 34.0, 115.0, 0.085, False),
        ("ext_02_east_portico_closeup.png",  (38.0, -3.5, 4.5),   (25.2, 2.0, 4.8),   32.0, 34.0, 110.0, 0.085, False),
        ("ext_03_se_oblique_birdseye.png",   (44.0, -36.0, 22.0), (2.0, 0.0, 4.6),    32.0, 36.0, 140.0, 0.085, False),
        ("ext_04_south_parking_awning.png",  (-2.0, -36.0, 5.5),  (-2.0, -8.0, 3.8),  30.0, 34.0, 175.0, 0.085, False),
        ("ext_05_sw_oblique_birdseye.png",   (-46.0, -36.0, 22.0),(0.0, 0.0, 4.6),    32.0, 36.0, 210.0, 0.085, False),
        ("ext_06_west_elevation.png",        (-52.0, 0.0, 6.5),   (-20.0, 0.0, 4.6),  34.0, 34.0, 250.0, 0.085, False),
        ("ext_07_north_golf_rear_oblique.png",(-26.0, 44.0, 18.0),(0.0, 2.0, 4.6),    30.0, 36.0, 325.0, 0.085, False),
        ("ext_08_ne_chimney_cupola_hvac.png",(36.0, 34.0, 16.0),  (14.0, 4.0, 5.5),   32.0, 36.0, 40.0,  0.085, False),
        ("ext_09_top_ortho_roof.png",        (0.0, 0.0, 65.0),    (0.0, 0.0, 0.0),    35.0, 45.0, 180.0, 0.085, True),
        ("ext_10_hvac_north_closeup.png",    (6.3, 18.5, 4.2),    (6.3, 8.2, 1.0),    34.0, 36.0, 340.0, 0.085, False),
    ]
    int_shots = [
        ("int_01_1f_east_trophy_foyer.png",      (21.6, 2.8, 1.75),   (15.2, -1.2, 1.55),  22.0),
        ("int_02_1f_ne_fireside_great_room.png", (15.4, 5.2, 1.65),   (18.6, 10.6, 1.45),  22.0),
        ("int_03_1f_se_study_library.png",       (21.4, -5.2, 1.65),  (15.2, -9.2, 1.35),  22.0),
        ("int_04_1f_formal_dining_hall.png",     (0.6, -5.8, 1.75),   (12.2, 2.5, 1.55),   22.0),
        ("int_05_1f_commercial_kitchen.png",     (-13.2, 5.8, 1.65),  (-4.2, 1.8, 1.25),   22.0),
        ("int_05b_1f_kitchen_coffee_station.png",(-5.2, 5.6, 1.65),   (-1.2, 5.6, 1.35),   24.0),
        ("int_06_1f_game_billiards_lounge.png",  (-12.2, -6.2, 1.65), (-5.8, 0.4, 1.35),   22.0),
        ("int_07_1f_powder_room_vanity.png",     (-13.3, -7.0, 1.50), (-14.5, -4.6, 1.25), 20.0),
        ("int_08_1f_director_suite.png",         (-22.8, -11.4, 1.55),(-17.4, -7.8, 1.30), 22.0),
        ("int_08b_1f_director_ensuite_bath.png", (-18.6, -6.8, 1.55), (-16.2, -4.6, 1.20), 20.0),
        ("int_09_1f_laundry_caddie_lockers.png", (-22.6, 10.6, 1.65), (-16.2, 4.6, 1.35),  22.0),
        ("int_10_2f_east_stair_overlook.png",    (21.2, 2.6, 5.15),   (16.2, -0.8, 4.65),  22.0),
        ("int_10b_2f_west_stair_overlook.png",   (-22.8, -2.6, 5.15), (-18.5, 2.4, 4.65),  22.0),
        ("int_11_2f_central_corridor_lounge.png",(-12.8, -0.05, 5.10),(6.0, 0.4, 5.00),    22.0),
        ("int_12_2f_scholar_bedroom_203.png",    (-9.8, -6.8, 5.05),  (-5.2, -3.2, 4.85),  22.0),
        ("int_13_2f_west_spa_bath_vanity.png",   (-22.8, 9.8, 5.05),  (-17.8, 4.6, 4.85),  20.0),
        ("int_14_2f_east_spa_bath_showers.png",  (18.5, 10.8, 5.05),  (20.6, 5.8, 4.80),   20.0),
    ]

    ext_paths, int_paths = [], []
    for fname, pos, tgt, lens, elev, rot, w_str, is_ortho in ext_shots:
        out_p = os.path.join(EXT_DIR, fname)
        if skip_existing and os.path.exists(out_p):
            ext_paths.append(out_p)
            continue
        setup_sky(scene, elev=elev, rot=rot, strength=w_str)
        point_cam(cam_o, pos, tgt, lens=lens, ortho=is_ortho, ortho_scale=64.0)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        ext_paths.append(out_p)

    setup_sky(scene, elev=32.0, rot=165.0, strength=0.18)
    scene.cycles.samples = 36
    for fname, pos, tgt, lens in int_shots:
        out_p = os.path.join(INT_DIR, fname)
        if skip_existing and os.path.exists(out_p):
            int_paths.append(out_p)
            continue
        point_cam(cam_o, pos, tgt, lens=lens)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        int_paths.append(out_p)

    int_paths.extend(render_cutaways(scene, cam_o, INT_DIR, skip_existing=skip_existing))
    return ext_paths, int_paths


def main():
    do_render = ("--no-render" not in sys.argv)
    skip_existing = ("--skip-existing" in sys.argv)
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    scenes = [s.name for s in bpy.data.scenes]
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = bool(root and root.type == "EMPTY" and root.parent is None
                   and all(abs(x) < 1e-6 for x in root.location)
                   and all(abs(x) < 1e-6 for x in root.rotation_euler)
                   and all(abs(x - 1.0) < 1e-6 for x in root.scale))
    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    stray, unparented, cameras, fonts, bad_lights, mesh_objs = [], [], [], [], [], []
    n_lights = n_verts = n_polys = 0
    for o in bpy.data.objects:
        if o not in col_objs: stray.append(o.name)
        if o != root and o.parent != root: unparented.append(o.name)
        if o.type == "CAMERA": cameras.append(o.name)
        elif o.type == "FONT": fonts.append(o.name)
        elif o.type == "LIGHT":
            n_lights += 1
            if o.visible_camera or o.visible_glossy or o.visible_transmission:
                bad_lights.append(o.name)
        elif o.type == "MESH":
            mesh_objs.append(o)
            n_verts += len(o.data.vertices)
            n_polys += len(o.data.polygons)

    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    unpacked_imgs = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
    packed_imgs = [{"name": i.name, "size": list(i.size), "filepath": i.filepath} for i in bpy.data.images if i.packed_file]
    bad_img_paths = [i["name"] for i in packed_imgs if i["filepath"]]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    xs, ys, zs = [], [], []
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    bounds_local = {"x": [round(min(xs), 4), round(max(xs), 4)],
                    "y": [round(min(ys), 4), round(max(ys), 4)],
                    "z": [round(min(zs), 4), round(max(zs), 4)],
                    "size": [round(max(xs)-min(xs), 4), round(max(ys)-min(ys), 4), round(max(zs)-min(zs), 4)]}

    flat_mats, bump_mats, bad_brick_mats = [], [], []
    for m in bpy.data.materials:
        nt = m.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(m.name)
        if any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT")):
            bump_mats.append(m.name)
        if nt and "TEX_BRICK" in nodes:
            for lnk in nt.links:
                if lnk.from_node.type == "TEX_COORD" and lnk.from_socket.name == "Object":
                    bad_brick_mats.append(m.name)
                    break

    sat_rep = run_sat_coplanar_audit(mesh_objs, eps_list=(0.004, 0.006))
    norm_rep = run_closed_shells_audit(mesh_objs)
    flt_18 = run_floating_audit(mesh_objs, tol_mm=18.0)
    flt_25 = run_floating_audit(mesh_objs, tol_mm=25.0)
    glz_rep = run_glazing_blockage_audit(mesh_objs)
    uv_rep = run_uv_mirror_audit(mesh_objs)
    cnt_rep = check_interior_containment(mesh_objs)

    ext_r, int_r = ([], [])
    if do_render:
        ext_r, int_r = render_suite(skip_existing=skip_existing)

    report = {
        "revision": "revision_r02",
        "building_id": ASSET_ID,
        "building_name": "Purdue University Evans Scholars House",
        "address": "1001 Hilltop Drive, West Lafayette, IN 47906",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "contract": {
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION],
            "root_ok": root_ok,
            "stray_objects": stray,
            "unparented_objects": unparented,
            "cameras": cameras,
            "font_objects": fonts,
            "font_datablocks": font_dbs,
            "unpacked_images": unpacked_imgs,
            "packed_images": packed_imgs,
            "bad_image_paths": bad_img_paths,
            "external_libraries": ext_libs,
            "bad_visible_lights": bad_lights,
            "light_count": n_lights,
            "mesh_count": len(mesh_objs),
            "total_verts": n_verts,
            "total_polys": n_polys,
        },
        "bounds_local_m": bounds_local,
        "materials_summary": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_untextured_count": len(flat_mats),
            "flat_2node_untextured": flat_mats,
            "bad_object_coord_brick_mats": bad_brick_mats,
            "materials_with_bump_count": len(bump_mats),
        },
        "sat_coplanar_audit": sat_rep,
        "outward_normals_audit": norm_rep,
        "floating_islands_18mm": flt_18,
        "floating_islands_25mm": flt_25,
        "exterior_glazing_audit": glz_rep,
        "uv_mirror_audit": uv_rep,
        "interior_containment_audit": cnt_rep,
        "renders_exterior": ext_r,
        "renders_interior": int_r,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(META_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("=== R216 REVISION R02 STRICT VERIFIER-PARITY AUDIT ===")
    print("SHA256:", sha)
    print("Contract:", report["contract"]["scene_ok"], report["contract"]["sole_collection_ok"], report["contract"]["root_ok"],
          f"stray={len(stray)} unp={len(unparented)} cam={len(cameras)} fnt={len(fonts)}/{len(font_dbs)} unpk={len(unpacked_imgs)} pk={len(packed_imgs)} badPath={len(bad_img_paths)} badL={len(bad_lights)} meshes={len(mesh_objs)} verts={n_verts} polys={n_polys}")
    print("Bounds local:", bounds_local)
    print("Materials:", report["materials_summary"])
    print("Normals:", norm_rep)
    print(f"Floating 18mm: {flt_18['floating_count']}/{flt_18['total_islands']}")
    for s in flt_18["floating_samples"][:15]:
        print("  [FLT18]", s)
    print(f"Floating 25mm: {flt_25['floating_count']}/{flt_25['total_islands']}")
    print("Glazing:", glz_rep)
    print("UV Mirror:", uv_rep)
    print("Containment:", cnt_rep)
    for tol in ("4mm", "6mm"):
        r = sat_rep["results"][tol]
        print(f"SAT {tol} (>=0.1cm2): diff={r['diff_mat_same_normal']} cross={r['cross_obj_same_normal']} same={r['same_obj_same_normal']} opp={r['opp_normal_total']}")
        for s in r["samples"][:20]:
            print(f"  [SAT {tol}] {s}")


if __name__ == "__main__":
    main()
