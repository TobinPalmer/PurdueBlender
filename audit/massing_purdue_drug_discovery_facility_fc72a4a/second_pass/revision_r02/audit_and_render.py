#!/usr/bin/env python3
"""Verifier-parity technical audit & Cycles METAL GPU render suite for R132 revision_r02.
Matches review_r01/inspect_and_render.py gate-for-gate (incl. non_manifold_edges == 0,
interior_window_reveal_probe, exact BVH SAT 4/6mm, component-graph BFS floating >18mm,
blocked glazing 0.25/0.55m, sky leaks, mirrored UVs, packed RGBA paths).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from collections import defaultdict, deque
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_purdue_drug_discovery_facility_fc72a4a"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "revision_r02"
RENDERS_DIR = OUT_DIR / "renders"
RENDERS_DIR.mkdir(parents=True, exist_ok=True)

THETA = math.radians(1.3916923482822878)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_pt(u, v, z=0.0):
    return Vector((u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T, z))


def world_to_uvz(p):
    return (p.x * COS_T - p.y * SIN_T, p.x * SIN_T + p.y * COS_T, p.z)


def clip_poly_2d(poly, a, b):
    out = []
    if not poly:
        return out
    ex, ey = b[0] - a[0], b[1] - a[1]
    def side(p):
        return ex * (p[1] - a[1]) - ey * (p[0] - a[0])
    n = len(poly)
    for i in range(n):
        cur, nxt = poly[i], poly[(i + 1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= -1e-9:
            out.append(cur)
        if (sc > 1e-9 and sn < -1e-9) or (sc < -1e-9 and sn > 1e-9):
            t = sc / (sc - sn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out


def tri_overlap_area_2d(t1, t2):
    def area2(p):
        return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    p1, p2 = list(t1), list(t2)
    if area2(p1) < 0:
        p1.reverse()
    if area2(p2) < 0:
        p2.reverse()
    poly = p1
    for i in range(3):
        poly = clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(area2(poly)) * 0.5


def run_audit():
    report = {}
    report["blend_path"] = str(ASSET_PATH)
    report["size_bytes"] = ASSET_PATH.stat().st_size
    report["sha256"] = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
    report["blender_version"] = bpy.app.version_string
    report["scene_name"] = bpy.context.scene.name
    report["collections"] = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(f"AssetRoot_{BUILDING_ID}")
    report["root_exists"] = root is not None
    report["unparented_objects"] = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    packed_imgs, unpacked_imgs, broken_imgs, non_empty_fp = [], [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.filepath or img.filepath_raw:
            non_empty_fp.append({"name": img.name, "filepath": img.filepath})
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size)})
            if img.size[0] == 0 or img.size[1] == 0:
                broken_imgs.append(img.name)
    report["packed_images_count"] = len(packed_imgs)
    report["unpacked_images"] = unpacked_imgs
    report["broken_images"] = broken_imgs
    report["non_empty_image_paths"] = non_empty_fp

    flat_2node, img_mats, obj_coord_brick = [], set(), []
    for m in bpy.data.materials:
        if m.node_tree is None or len(m.node_tree.nodes) <= 2:
            flat_2node.append(m.name)
        else:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img_mats.add(m.name)
                if n.type == "TEX_BRICK":
                    vec_in = n.inputs.get("Vector")
                    if vec_in and vec_in.is_linked and vec_in.links[0].from_socket.name == "Object":
                        obj_coord_brick.append(m.name)
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node
    report["obj_coord_tex_brick"] = sorted(set(obj_coord_brick))

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    report["lights_total"] = len(lights)
    report["visible_lights"] = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    report["mesh_objects_count"] = len(mesh_objs)

    all_verts, all_tris, tri_meta = [], [], []
    min_xyz, max_xyz = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]
    total_verts = total_polys = islands_total = closed_islands = non_manifold_edges = 0
    inverted_shells, islands_info, mirrored_img_uvs = [], [], []

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            for k in range(3):
                if p[k] < min_xyz[k]:
                    min_xyz[k] = p[k]
                if p[k] > max_xyz[k]:
                    max_xyz[k] = p[k]

        for e in bm.edges:
            if len(e.link_faces) != 2:
                non_manifold_edges += 1

        if uv_layer is not None:
            for f in bm.faces:
                mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else ""
                if mn not in img_mats:
                    continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    mirrored_img_uvs.append({"obj": obj.name, "mat": mn, "uvz": [round(x, 2) for x in world_to_uvz(mw @ f.calc_center_median())]})

        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp_verts, comp_faces = [], set()
            q = deque([v])
            visited[v.index] = True
            while q:
                cur = q.popleft()
                comp_verts.append(cur.index)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            islands_total += 1
            is_closed = len(comp_faces) >= 4
            if is_closed:
                for f in comp_faces:
                    for e in f.edges:
                        if len(e.link_faces) != 2:
                            is_closed = False
                            break
                    if not is_closed:
                        break
            pts = [wcoords[vi] for vi in comp_verts]
            if is_closed:
                closed_islands += 1
                cent = sum(pts, Vector((0, 0, 0))) / len(pts)
                vol = 0.0
                for f in comp_faces:
                    vs = [wcoords[l.vert.index] - cent for l in f.loops]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 7), "mats": mats, "uvz": [round(x, 2) for x in world_to_uvz(cent)]})
            mn_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mats = sorted({me.materials[f.material_index].name for f in comp_faces if 0 <= f.material_index < len(me.materials) and me.materials[f.material_index]})
            islands_info.append({
                "id": islands_total - 1, "obj": obj.name, "mats": mats, "mn": mn_v, "mx": mx_v, "pts": pts,
                "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces],
            })

        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts:
            all_verts.append(mw @ v.co)
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8:
                continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mn, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["total_tris"] = len(all_tris)
    report["bounds_local_m"] = {"x": [round(min_xyz[0], 4), round(max_xyz[0], 4)],
                                "y": [round(min_xyz[1], 4), round(max_xyz[1], 4)],
                                "z": [round(min_xyz[2], 4), round(max_xyz[2], 4)]}
    report["islands_total"] = islands_total
    report["closed_islands"] = closed_islands
    report["non_manifold_edges"] = non_manifold_edges
    report["inverted_closed_shells"] = len(inverted_shells)
    report["inverted_shell_samples"] = inverted_shells[:10]
    report["mirrored_img_uvs_count"] = len(mirrored_img_uvs)

    # Exact BVH SAT 4mm & 6mm (dot >= 0.994, area >= 1e-4 m^2)
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    sat6 = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen:
            continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, a1 = tri_meta[i]
        o2, m2, n2, d2, v2, a2 = tri_meta[j]
        if n1.dot(n2) < 0.994:
            continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006:
            continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized()
        vx = n1.cross(ux).normalized()
        ov_area = tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2])
        if ov_area < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        rec = {"o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(dist * 1000, 2),
               "area_cm2": round(ov_area * 1e4, 2), "uvz": [round(x, 2) for x in world_to_uvz(c2)]}
        sat6[cat].append(rec)
        if dist <= 0.004:
            sat4[cat].append(rec)
    report["sat_4mm"] = {k: len(v) for k, v in sat4.items()}
    report["sat_6mm"] = {k: len(v) for k, v in sat6.items()}
    report["sat_6mm_samples"] = {k: v[:12] for k, v in sat6.items()}

    # Component-graph BFS floating check (> 18 mm from Z <= 0.12 m)
    TOL = 0.018
    cell = 1.5
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    isl_bvhs = {}
    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs)
                vs.extend(fp)
                for k in range(1, len(fp) - 1):
                    fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2):
            return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [False] * len(islands_info)
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)

    g_verts, g_tris = [], []
    for idx, isl in enumerate(islands_info):
        if not grounded[idx]:
            continue
        for fp in isl["faces"]:
            b = len(g_verts)
            g_verts.extend(fp)
            for k in range(1, len(fp) - 1):
                g_tris.append((b, b + k, b + k + 1))
    g_bvh = BVHTree.FromPolygons(g_verts, g_tris, all_triangles=True) if g_tris else None

    floating_list = []
    for idx, isl in enumerate(islands_info):
        if grounded[idx]:
            continue
        min_d = 999.0
        if g_bvh is not None:
            for p in isl["pts"]:
                loc, _, _, d = g_bvh.find_nearest(p)
                if loc is not None and d < min_d:
                    min_d = d
        c = (isl["mn"] + isl["mx"]) * 0.5
        floating_list.append({
            "obj": isl["obj"], "mats": isl["mats"], "dist_mm": round(min_d * 1000, 1),
            "uvz": [round(x, 2) for x in world_to_uvz(c)],
        })
    floating_list.sort(key=lambda x: -x["dist_mm"])
    report["floating_gt_18mm_count"] = len(floating_list)
    report["floating_samples"] = floating_list[:15]

    # Exterior glazing blockage check
    ng_verts, ng_tris, ng_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "DRUG_Ext_Glazing_Mullions":
            continue
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(ng_verts)
            for l in f.loops:
                ng_verts.append(mw @ l.vert.co)
            ng_tris.append((b, b + 1, b + 2))
            ng_meta.append((obj.name, mn))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)

    glaz = bpy.data.objects.get("DRUG_Ext_Glazing_Mullions")
    blocked_struct, blocked_furn = [], []
    panes = 0
    if glaz:
        mw_g = glaz.matrix_world
        bm_g = bmesh.new()
        bm_g.from_mesh(glaz.data)
        for f in bm_g.faces:
            mn = glaz.data.materials[f.material_index].name if (0 <= f.material_index < len(glaz.data.materials) and glaz.data.materials[f.material_index]) else ""
            if ("glass" not in mn.lower() and "glaz" not in mn.lower()) or "spandrel" in mn.lower() or f.calc_area() < 0.15:
                continue
            panes += 1
            pts = [mw_g @ l.vert.co for l in f.loops]
            fc = sum(pts, Vector((0, 0, 0))) / len(pts)
            n = (mw_g.to_3x3() @ f.normal).normalized()
            n_in = n if n.dot((Vector((0.0, 0.0, fc.z)) - fc).normalized()) >= 0 else -n
            spts = [fc] + [fc.lerp(p, 0.60) for p in pts[:4]]
            hs = hf = None
            for sp in spts:
                hp, _, ip, dp = ng_bvh.ray_cast(sp + n_in * 0.03, n_in, 0.25)
                if hp is not None and any(k in ng_meta[ip][1] for k in ("Wall", "Brick", "Drywall", "Slab", "Precast")):
                    hs = {"dist": round(dp, 3), "obj": ng_meta[ip][0], "mat": ng_meta[ip][1]}
                hf_p, _, ifu, df = ng_bvh.ray_cast(sp + n_in * 0.03, n_in, 0.55)
                if hf_p is not None and any(k in ng_meta[ifu][0] for k in ("Labs_Offices", "Commons_Conf", "F2_Interior", "F3_Interior")):
                    if not any(k in ng_meta[ifu][1] for k in ("Drywall", "Floor", "Ceiling")):
                        if hf is None or df < hf["dist"]:
                            hf = {"dist": round(df, 3), "obj": ng_meta[ifu][0], "mat": ng_meta[ifu][1]}
            if hs:
                blocked_struct.append({"uvz": [round(x, 2) for x in world_to_uvz(fc)], **hs})
            if hf:
                blocked_furn.append({"uvz": [round(x, 2) for x in world_to_uvz(fc)], **hf})
        bm_g.free()
    report["exterior_panes_checked"] = panes
    report["blocked_glazing_structural_count"] = len(blocked_struct)
    report["window_blocked_by_furniture_count"] = len(blocked_furn)

    # Sky leaks + interior window reveal brick probe
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = []
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        leaks_here = 0
        for k in range(64):
            z_dir = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir))
            th = golden * k
            if full_bvh.ray_cast(orig, Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized(), 60.0)[0] is None:
                leaks_here += 1
        if leaks_here > 0:
            sky_leaks.append({"light": l.name, "leaked_rays": leaks_here})
    report["sky_leaks_count"] = len(sky_leaks)

    reveal_probe = []
    for u_c, v_c, z_c, d_uvz, lbl in [
        (-14.5, 3.8, 2.2, (-0.7, 0.7, 0.0), "F1_West_PI_NorthJamb"),
        (14.5, -20.5, 11.5, (0.7, -0.7, 0.0), "F3_SE_Conf_CornerJamb"),
        (14.5, -20.5, 11.5, (0.8, -0.3, 0.0), "F3_SE_Conf_EastJamb"),
    ]:
        orig = uv_pt(u_c, v_c, z_c)
        dvec = (uv_pt(u_c + d_uvz[0], v_c + d_uvz[1], z_c + d_uvz[2]) - orig).normalized()
        hit, _, idx, dist = full_bvh.ray_cast(orig, dvec, 5.0)
        if hit:
            reveal_probe.append({"label": lbl, "dist": round(dist, 2), "mat": tri_meta[idx][1]})
    report["interior_window_reveal_probe"] = reveal_probe

    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print("=== R132 r02 VERIFIER-PARITY AUDIT SUMMARY ===")
    print("SHA256:", report["sha256"])
    print(f"VERTS: {total_verts} | POLYS: {total_polys} | ISLANDS: {islands_total} | CLOSED: {closed_islands} | NON_MANIFOLD: {non_manifold_edges}")
    print("SAT 4mm:", report["sat_4mm"], "| SAT 6mm:", report["sat_6mm"])
    print(f"INVERTED: {len(inverted_shells)} | FLOATING >18mm: {len(floating_list)} | BLOCKED_GLAZ: {len(blocked_struct)}/{len(blocked_furn)} | SKY_LEAKS: {len(sky_leaks)}")
    print("REVEAL PROBE:", reveal_probe)
    if report["sat_6mm_samples"]:
        for k, lst in report["sat_6mm_samples"].items():
            for s in lst[:6]:
                print("  SAT:", k, s)
    if floating_list:
        for fl in floating_list[:6]:
            print("  FLOAT:", fl)
    return report


def setup_cycles(scene, samples=32):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "METAL")
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    w = bpy.data.worlds.new("_Audit_Sky")
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(55.0)
    bg.inputs["Strength"].default_value = 0.24
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    gm = bpy.data.materials.new("_Audit_Ground")
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=220.0)
    for v in bm.verts:
        v.co.z = -0.02
    me = bpy.data.meshes.new("_Audit_GroundMesh")
    bm.to_mesh(me); bm.free()
    me.materials.append(gm)
    gob = bpy.data.objects.new("_Audit_GroundObj", me)
    scene.collection.objects.link(gob)
    return sky, bg


def render_view(scene, cam_obj, sky, bg, fname, loc, tgt, lens=28.0, ortho_scale=None,
                sky_rot=55.0, sun_el=34.0, bg_str=0.22, exposure=-0.30):
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    sky.sun_rotation = math.radians(sky_rot)
    sky.sun_elevation = math.radians(sun_el)
    bg.inputs["Strength"].default_value = bg_str
    scene.view_settings.exposure = exposure
    scene.render.filepath = str(RENDERS_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {fname}", flush=True)


def render_all_views(scene):
    sky, bg = setup_cycles(scene, samples=32)
    cam_data = bpy.data.cameras.new("_Audit_Cam")
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_Audit_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 5 Key Exterior Views (incl. SE receiving doors, North egress door & SW butterfly hero!)
    render_view(scene, cam_obj, sky, bg, "r02_ext_01_wnw_hero.png",
                (-54.0, 14.0, 4.5), (-6.0, -4.0, 8.2), lens=32.0, sky_rot=62.0, sun_el=32.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r02_ext_02_sw_butterfly_hero.png",
                (-40.0, -44.0, 4.5), (-8.0, -14.0, 9.8), lens=28.0, sky_rot=35.0, sun_el=26.0, bg_str=0.24, exposure=-0.25)
    render_view(scene, cam_obj, sky, bg, "r02_ext_03_se_east_doors.png",
                (52.0, -34.0, 14.0), (14.0, -2.0, 7.5), lens=30.0, sky_rot=295.0, sun_el=34.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r02_ext_04_ne_north_egress.png",
                (38.0, 46.0, 14.0), (2.0, 14.0, 7.5), lens=30.0, sky_rot=225.0, sun_el=34.0, bg_str=0.22, exposure=-0.35)
    render_view(scene, cam_obj, sky, bg, "r02_ext_05_aerial_nadir.png",
                (-1.0, -0.5, 78.0), (-1.0, -0.5, 0.0), ortho_scale=86.0, sky_rot=45.0, sun_el=48.0, bg_str=0.20, exposure=-0.35)

    # 11 Interior Views (exact 1:1 matches for ALL 5 review_r01 interior probes + all key rooms!)
    render_view(scene, cam_obj, sky, bg, "r02_int_01_commons_atrium_bevel.png",
                uv_pt(-17.4, -17.2, 1.65), uv_pt(-14.6, -5.5, 3.80), lens=20.0, sky_rot=55.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_02_f1_entry_reception.png",
                uv_pt(-15.5, -21.8, 1.65), uv_pt(-8.0, -20.4, 1.65), lens=22.0, sky_rot=45.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_03_f1_main_conference_fixed.png",
                uv_pt(-9.6, -11.2, 1.65), uv_pt(-3.5, -14.4, 1.45), lens=22.0, sky_rot=55.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_04_f1_wet_lab_hplc_benches.png",
                uv_pt(-9.6, 5.2, 1.68), uv_pt(-1.0, 12.2, 1.35), lens=22.0, sky_rot=60.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_05_f1_fume_hood_placard_fixed.png",
                uv_pt(-9.4, 10.5, 1.62), uv_pt(-5.2, 15.8, 1.45), lens=24.0, sky_rot=60.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_06_f1_pi_office_furnished.png",
                uv_pt(-13.0, 2.0, 1.60), uv_pt(-15.8, 5.2, 1.15), lens=20.0, sky_rot=60.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_07_f1_ada_restroom_fixed.png",
                uv_pt(4.55, -20.15, 1.58), uv_pt(2.55, -21.85, 1.05), lens=18.0, sky_rot=45.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_08_f1_elevator_lobby_lit.png",
                uv_pt(10.8, -19.2, 1.65), uv_pt(12.5, -16.2, 1.45), lens=22.0, sky_rot=45.0, bg_str=0.24, exposure=0.08)
    render_view(scene, cam_obj, sky, bg, "r02_int_09_south_stairwell_sealed.png",
                uv_pt(-5.6, -24.2, 1.55), uv_pt(-4.2, -20.6, 2.30), lens=18.0, sky_rot=35.0, bg_str=0.24, exposure=0.10)
    render_view(scene, cam_obj, sky, bg, "r02_int_10_f2_mezzanine_halos.png",
                uv_pt(-13.4, -17.0, 6.65), uv_pt(-16.2, -7.2, 5.60), lens=22.0, sky_rot=55.0, bg_str=0.24, exposure=0.05)
    render_view(scene, cam_obj, sky, bg, "r02_int_11_f3_se_conference_fixed.png",
                uv_pt(13.1, -18.4, 11.55), uv_pt(15.4, -21.6, 10.95), lens=22.0, sky_rot=35.0, bg_str=0.24, exposure=0.05)

    # 3 Uncropped Full-Floor Plan Cutaways (F1, F2, F3)
    roof_ob = bpy.data.objects.get("DRUG_Ext_Roof_Butterfly")
    if roof_ob:
        roof_ob.hide_render = True
    cut_targets = [bpy.data.objects[n] for n in [
        "DRUG_Ext_Masonry_Precast", "DRUG_Ext_Glazing_Mullions",
        "DRUG_Int_Structure_Slabs", "DRUG_Int_Stairs_Elevators",
        "DRUG_Int_F1_Commons_Conf", "DRUG_Int_F1_Labs_Offices",
        "DRUG_Int_F2_Interior", "DRUG_Int_F3_Interior",
    ] if n in bpy.data.objects]
    orig_meshes = {o.name: o.data for o in cut_targets}
    for fname, z_lo, z_hi in [
        ("r02_cut_01_floor1.png", -0.1, 2.75),
        ("r02_cut_02_floor2.png", 4.80, 7.65),
        ("r02_cut_03_floor3.png", 9.68, 12.60),
    ]:
        tmp_mes = []
        for o in cut_targets:
            bm = bmesh.new()
            bm.from_mesh(orig_meshes[o.name])
            mw = o.matrix_world
            del_f = [f for f in bm.faces if not (z_lo <= (mw @ f.calc_center_median()).z <= z_hi)]
            if del_f:
                bmesh.ops.delete(bm, geom=del_f, context="FACES")
            me = bpy.data.meshes.new(f"_tmp_{o.name}")
            bm.to_mesh(me); bm.free()
            for m in orig_meshes[o.name].materials:
                me.materials.append(m)
            o.data = me
            tmp_mes.append(me)
        render_view(scene, cam_obj, sky, bg, fname,
                    (0.0, -0.5, z_hi + 55.0), (0.0, -0.5, z_lo + 1.0),
                    ortho_scale=86.0, sky_rot=45.0, sun_el=68.0, bg_str=0.35, exposure=-0.25)
        for o in cut_targets:
            o.data = orig_meshes[o.name]
        for me in tmp_mes:
            bpy.data.meshes.remove(me)


if __name__ == "__main__":
    run_audit()
    if "--audit-only" not in sys.argv:
        render_all_views(bpy.context.scene)
