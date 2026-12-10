#!/usr/bin/env python3
"""Independent verifier-2 fresh-open audit & verification probe renderer for R136 Henni's Hair Shop review_r02."""

import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLDG_ID = "henni_s_hair_shop_57f732b"
ASSET_PATH = os.path.join(REPO, "modular/buildings", f"{BLDG_ID}.blend")
EXPECTED_SHA = "3fee19b4ee1f54e11769711baa72a2d167bddc8df62244bb4be391dfd8815f2f"
OUT_DIR = os.path.join(REPO, f"audit/{BLDG_ID}/second_pass/review_r02")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")

os.makedirs(RENDERS_DIR, exist_ok=True)

P0_SW = Vector((462.3789, -309.4907, 0.0))
P1_SE = Vector((474.1761, -309.5795, 0.0))
P2_NE = Vector((474.2185, -303.3169, 0.0))
P3_NW = Vector((462.4892, -303.0171, 0.0))
L_U = 11.77
L_V = 6.35


def W(u: float, v: float, z: float) -> Vector:
    s = u / L_U
    t = v / L_V
    p = (1.0 - s) * (1.0 - t) * P0_SW + s * (1.0 - t) * P1_SE + s * t * P2_NE + (1.0 - s) * t * P3_NW
    return Vector((p.x, p.y, z))


def to_uvz(pt: Vector):
    u_vec = (P1_SE - P0_SW).normalized()
    v_vec = (P3_NW - P0_SW).normalized()
    d = pt - P0_SW
    return (round(d.dot(u_vec), 3), round(d.dot(v_vec), 3), round(pt.z, 3))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def exact_sat_aabb_sweep(meshes, thresholds=(0.004, 0.006)):
    """Exact AABB-sweep 2D-clipped same-facing SAT (catches 0.00 mm parallel coplanar planes that BVHTree.overlap can skip)."""
    tris = []
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in me.materials]
        for f in bm.faces:
            verts = [mw @ v.co for v in f.verts]
            e1 = verts[1] - verts[0]
            e2 = verts[2] - verts[0]
            cross = e1.cross(e2)
            area = 0.5 * cross.length
            if area < 1e-7:
                continue
            n = cross.normalized()
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<none>"
            xs = (verts[0].x, verts[1].x, verts[2].x)
            ys = (verts[0].y, verts[1].y, verts[2].y)
            zs = (verts[0].z, verts[1].z, verts[2].z)
            tris.append((obj.name, mat_name, verts, n, n.dot(verts[0]), (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))
        bm.free()

    max_t = max(thresholds)
    # Sort-and-sweep along X with max_t padding
    order = sorted(range(len(tris)), key=lambda idx: tris[idx][5][0])
    res = {f"{int(t*1000)}mm": {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "samples": []} for t in thresholds}

    def ensure_ccw(p):
        s = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
        return p if s >= 0 else [p[0], p[2], p[1]]

    n_tris = len(order)
    for a_pos in range(n_tris):
        i = order[a_pos]
        o1, m1, v1, n1, d1, b1 = tris[i]
        x1_max = b1[1] + max_t
        for b_pos in range(a_pos + 1, n_tris):
            j = order[b_pos]
            b2 = tris[j][5]
            if b2[0] > x1_max:
                break
            if b1[3] + max_t < b2[2] or b2[3] + max_t < b1[2]:
                continue
            if b1[5] + max_t < b2[4] or b2[5] + max_t < b1[4]:
                continue
            o2, m2, v2, n2, d2, _ = tris[j]
            if n1.dot(n2) < 0.994:
                continue
            plane_dist = abs(n1.dot(v2[0]) - d1)
            if plane_dist > max_t:
                continue
            ax = max(range(3), key=lambda k: abs(n1[k]))
            i1, i2 = [k for k in range(3) if k != ax]
            p1 = [(v[i1], v[i2]) for v in v1]
            p2 = [(v[i1], v[i2]) for v in v2]
            ov = clip_poly_2d(ensure_ccw(p1), ensure_ccw(p2))
            area = poly_area_2d(ov)
            if area < 1e-5:
                continue
            for t in thresholds:
                if plane_dist <= t:
                    tk = f"{int(t*1000)}mm"
                    if m1 != m2:
                        res[tk]["diff_mat"] += 1
                        cat = "diff_mat"
                    elif o1 != o2:
                        res[tk]["cross_obj"] += 1
                        cat = "cross_obj"
                    else:
                        res[tk]["same_obj"] += 1
                        cat = "same_obj"
                    if len(res[tk]["samples"]) < 15:
                        c = (v1[0] + v1[1] + v1[2]) / 3.0
                        res[tk]["samples"].append(
                            {"cat": cat, "o1": o1, "m1": m1, "o2": o2, "m2": m2, "dist_mm": round(plane_dist * 1000, 2), "area_cm2": round(area * 1e4, 2), "uvz": to_uvz(c)}
                        )
    return {"triangles_tested": len(tris), "results": res}


def integrity_and_bfs_floating(meshes):
    closed_total = 0
    inverted_total = 0
    non_manifold_edges = 0
    inverted_samples = []
    components = []

    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "<none>" for m in me.materials]

        for e in bm.edges:
            if len(e.link_faces) != 2:
                non_manifold_edges += 1

        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            q = deque([f])
            visited.add(f.index)
            comp_faces = []
            while q:
                cf = q.popleft()
                comp_faces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            comp_edges = set()
            comp_verts = set()
            comp_mats = set()
            for cf in comp_faces:
                comp_mats.add(mats[cf.material_index] if cf.material_index < len(mats) else "<none>")
                for e in cf.edges:
                    comp_edges.add(e)
                for v in cf.verts:
                    comp_verts.add(v)
            is_closed = all(len(e.link_faces) == 2 for e in comp_edges)
            wpts = [mw @ v.co for v in comp_verts]
            xs = [p.x for p in wpts]
            ys = [p.y for p in wpts]
            zs = [p.z for p in wpts]
            cmin = Vector((min(xs), min(ys), min(zs)))
            cmax = Vector((max(xs), max(ys), max(zs)))
            components.append((obj.name, sorted(comp_mats), cmin, cmax, is_closed))

            if is_closed:
                closed_total += 1
                ref = (cmin + cmax) * 0.5
                vol = 0.0
                for cf in comp_faces:
                    vs = [mw @ v.co - ref for v in cf.verts]
                    for k in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
                if vol < -1e-9:
                    inverted_total += 1
                    if len(inverted_samples) < 10:
                        inverted_samples.append({"obj": obj.name, "mats": sorted(comp_mats)[:3], "vol": round(vol, 6), "uvz": to_uvz(ref)})
        bm.free()

    tol = 0.018
    n = len(components)
    grounded = [False] * n
    q = deque()
    for i, (_, _, cmin, _, _) in enumerate(components):
        if cmin.z <= 0.12:
            grounded[i] = True
            q.append(i)

    cell_size = 0.5
    grid = defaultdict(list)
    for i, (_, _, cmin, cmax, _) in enumerate(components):
        gx0 = int(math.floor((cmin.x - tol) / cell_size))
        gx1 = int(math.floor((cmax.x + tol) / cell_size))
        gy0 = int(math.floor((cmin.y - tol) / cell_size))
        gy1 = int(math.floor((cmax.y + tol) / cell_size))
        gz0 = int(math.floor((cmin.z - tol) / cell_size))
        gz1 = int(math.floor((cmax.z + tol) / cell_size))
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                for gz in range(gz0, gz1 + 1):
                    grid[(gx, gy, gz)].append(i)

    while q:
        cur = q.popleft()
        _, _, amin, amax, _ = components[cur]
        gx0 = int(math.floor((amin.x - tol) / cell_size))
        gx1 = int(math.floor((amax.x + tol) / cell_size))
        gy0 = int(math.floor((amin.y - tol) / cell_size))
        gy1 = int(math.floor((amax.y + tol) / cell_size))
        gz0 = int(math.floor((amin.z - tol) / cell_size))
        gz1 = int(math.floor((amax.z + tol) / cell_size))
        cand = set()
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                for gz in range(gz0, gz1 + 1):
                    cand.update(grid[(gx, gy, gz)])
        for j in cand:
            if grounded[j]:
                continue
            _, _, bmin, bmax, _ = components[j]
            if (
                amin.x <= bmax.x + tol
                and amax.x >= bmin.x - tol
                and amin.y <= bmax.y + tol
                and amax.y >= bmin.y - tol
                and amin.z <= bmax.z + tol
                and amax.z >= bmin.z - tol
            ):
                grounded[j] = True
                q.append(j)

    floating_samples = []
    floating_count = 0
    for i, (oname, mats, cmin, cmax, _) in enumerate(components):
        if not grounded[i]:
            floating_count += 1
            if len(floating_samples) < 15:
                floating_samples.append({"obj": oname, "mats": mats[:3], "min_uvz": to_uvz(cmin), "max_uvz": to_uvz(cmax)})

    return {
        "closed_total": closed_total,
        "inverted_total": inverted_total,
        "non_manifold_edges": non_manifold_edges,
        "inverted_samples": inverted_samples,
        "total_components": n,
        "grounded_components": sum(grounded),
        "floating_gt_18mm": floating_count,
        "floating_samples": floating_samples,
    }, components


def forensic_checks(meshes, components):
    bvh_verts = []
    bvh_polys = []
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            base = len(bvh_verts)
            bvh_verts.extend([mw @ v.co for v in f.verts])
            bvh_polys.append((base, base + 1, base + 2))
        bm.free()
    tree = BVHTree.FromPolygons(bvh_verts, bvh_polys, all_triangles=True)

    sky_leaks = []
    for u in [2.0, 4.5, 7.0, 9.5]:
        for v in [1.5, 3.2, 5.0]:
            for z in [1.5, 5.2]:
                p = W(u, v, z)
                hit = tree.ray_cast(p, Vector((0, 0, 1)), 20.0)
                if hit[0] is None:
                    sky_leaks.append({"u": u, "v": v, "z": z})

    flat_2node = []
    obj_brick = []
    wave_wood = []
    tmp_imgs = []
    unpacked_imgs = []
    frosted_mats = []
    host_packed_paths = []

    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        if "/tmp/" in (img.filepath or "") or "/var/folders" in (img.filepath or ""):
            tmp_imgs.append((img.name, img.filepath))
        for pf in getattr(img, "packed_files", []):
            if "/Users/" in (pf.filepath or "") or "/tmp/" in (pf.filepath or ""):
                host_packed_paths.append((img.name, pf.filepath))

    for m in bpy.data.materials:
        if "frosted" in m.name.lower():
            frosted_mats.append(m.name)
        if not m.use_nodes or not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    if inp.name == "Vector" and inp.is_linked:
                        if inp.links[0].from_socket.name == "Object":
                            obj_brick.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "door", "trim", "floor", "mahogany", "espresso")):
                wave_wood.append(m.name)

    # Verify F03, F04, F05 quantitatively
    shampoo_min_u = 99.0
    stair_handrail_max_u = -99.0
    guardrail_max_u = -99.0
    bedroom_door_leaf_found = False
    f2_baseboard_count = 0
    rear_grabbar_z = None

    for oname, mats, cmin, cmax, _ in components:
        u0, v0, z0 = to_uvz(cmin)
        u1, v1, z1 = to_uvz(cmax)
        if "HENNI_Shampoo_Bowl_Black" in mats or ("HENNI_Salon_Black_Leather" in mats and u0 < 4.5 and v0 < 2.2 and z1 < 1.2):
            shampoo_min_u = min(shampoo_min_u, u0)
        if oname == "HENNI_Staircase_And_Guardrail" and "HENNI_Warm_Walnut" in mats and (z1 - z0) > 1.5:
            stair_handrail_max_u = max(stair_handrail_max_u, u1)
        if oname == "HENNI_Staircase_And_Guardrail" and "HENNI_Warm_Walnut" in mats and z0 >= 4.75 and (z1 - z0) < 0.2:
            guardrail_max_u = max(guardrail_max_u, u1)
        if oname == "HENNI_Interior_Structure" and "HENNI_Warm_Walnut" in mats and u0 >= 2.8 and u1 <= 3.9 and v0 >= 2.2 and v1 <= 3.6 and z0 >= 3.84 and z1 >= 5.8:
            bedroom_door_leaf_found = True
        if oname == "HENNI_Interior_Structure" and z0 >= 3.84 and z1 <= 4.02 and (z1 - z0) <= 0.16 and ((u1 - u0) > 0.6 or (v1 - v0) > 0.6):
            f2_baseboard_count += 1
        if oname == "HENNI_Floor1_Salon_Furnishings" and "HENNI_Brushed_Stainless" in mats and u0 <= 0.45 and v0 <= 1.3 and z0 >= 0.90 and z1 <= 1.15 and (v1 - v0) > 0.4:
            rear_grabbar_z = [z0, z1]

    return {
        "direct_sky_leaks_count": len(sky_leaks),
        "direct_sky_leaks": sky_leaks,
        "flat_2node_materials": flat_2node,
        "object_coord_texbrick": obj_brick,
        "wave_wood_shaders": wave_wood,
        "unpacked_imgs": unpacked_imgs,
        "tmp_image_paths": tmp_imgs,
        "host_packed_paths": host_packed_paths,
        "frosted_glass_materials": frosted_mats,
        "r02_fix_verification": {
            "f03_shampoo_min_u_vs_door_u198": round(shampoo_min_u, 3),
            "f03_clear_distance_m": round(shampoo_min_u - 1.98, 3),
            "f04_stair_handrail_max_u": round(stair_handrail_max_u, 3),
            "f04_guardrail_max_u": round(guardrail_max_u, 3),
            "f04_bedroom_door_leaf_found": bedroom_door_leaf_found,
            "f05_f2_baseboard_segments": f2_baseboard_count,
            "f05_rear_grabbar_z": rear_grabbar_z,
        },
    }


def do_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    sha = sha256_file(ASSET_PATH)
    objs = list(scene.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    root = bpy.data.objects.get(f"AssetRoot_{BLDG_ID}")
    coll = bpy.data.collections.get(f"Asset_{BLDG_ID}")

    unparented = [o.name for o in objs if o != root and o.parent != root]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    all_pts = []
    total_verts = 0
    for o in meshes:
        mw = o.matrix_world
        total_verts += len(o.data.vertices)
        for v in o.data.vertices:
            all_pts.append(mw @ v.co)
    xs = [p.x for p in all_pts]
    ys = [p.y for p in all_pts]
    zs = [p.z for p in all_pts]

    sat = exact_sat_aabb_sweep(meshes)
    integ, comps = integrity_and_bfs_floating(meshes)
    forensic = forensic_checks(meshes, comps)

    report = {
        "building_id": BLDG_ID,
        "revision": "revision_r02",
        "asset_path": ASSET_PATH,
        "asset_bytes": os.path.getsize(ASSET_PATH),
        "asset_sha256": sha,
        "sha256_matches_expected": (sha == EXPECTED_SHA),
        "blender_version": bpy.app.version_string,
        "bounds": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "contract": {
            "scene": scene.name,
            "sole_collection": coll.name if coll and len(scene.collection.children) == 1 else [c.name for c in scene.collection.children],
            "root_ok": (root is not None and root.location.length < 1e-6),
            "unparented": unparented,
            "cameras": len([o for o in objs if o.type == "CAMERA"]),
            "fonts": len([o for o in objs if o.type == "FONT"]),
            "curves": len([o for o in objs if o.type == "CURVE"]),
            "libs": len(bpy.data.libraries),
            "packed_imgs": len([i for i in bpy.data.images if i.name != "Render Result" and i.packed_file is not None]),
            "lights_count": len(lights),
            "bad_lights": bad_lights,
            "mesh_count": len(meshes),
            "total_verts": total_verts,
        },
        "materials_total": len(bpy.data.materials),
        "sat": sat,
        "integrity_and_floating": integ,
        "forensic": forensic,
        "elapsed_s": round(time.time() - t0, 1),
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    s4 = sat["results"]["4mm"]
    s6 = sat["results"]["6mm"]
    print(
        f"R136 R02 AUDIT DONE in {report['elapsed_s']}s | sha_ok={report['sha256_matches_expected']} | "
        f"SAT4={s4['diff_mat']}/{s4['cross_obj']}/{s4['same_obj']} SAT6={s6['diff_mat']}/{s6['cross_obj']}/{s6['same_obj']} | "
        f"inv={integ['inverted_total']}/{integ['closed_total']} nm={integ['non_manifold_edges']} | "
        f"float18={integ['floating_gt_18mm']} | sky_leaks={forensic['direct_sky_leaks_count']} | "
        f"fixes={forensic['r02_fix_verification']}"
    )


def setup_world_and_cycles(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "METAL")
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"

    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 256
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

    w = bpy.data.worlds.new("VerifierWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(125.0)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(468.0, -306.0, -0.004))
    gp = bpy.context.active_object
    gp.name = "Verifier_Ground"
    gm = bpy.data.materials.new("Verifier_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.42, 0.41, 0.39, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)


def aim_camera(cam_obj, loc: Vector, tgt: Vector, lens: float = 35.0):
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 250.0


def do_render():
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    setup_world_and_cycles(scene)

    cam_data = bpy.data.cameras.new("VerifierCam")
    cam_obj = bpy.data.objects.new("VerifierCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    shots = [
        # 1. F02: East 2F arched windows vertical mullions + blade sign + AC
        ("r02_v_ext_01_east_2f_mullions.png", W(17.2, 8.2, 4.9), W(11.77, 3.1, 5.55), 42.0, 0.0),
        # 2. F01/F02: Roof continuous shingles & lifted vent flashings
        ("r02_v_ext_02_roof_seamless_vents.png", W(3.5, -5.0, 15.8), W(5.2, 3.2, 8.2), 34.0, 0.0),
        # 3. F03: F1 SW ADA restroom doorway clear of shifted shampoo stations
        ("r02_v_int_01_f1_ada_door_clear.png", W(5.1, 3.3, 1.45), W(2.4, 1.0, 1.05), 26.0, 0.55),
        # 4. F05: F1 ADA restroom tubular stainless grab bars & flanges above tank
        ("r02_v_int_02_f1_ada_grabbars.png", W(1.75, 1.55, 1.35), W(0.55, 0.55, 0.78), 24.0, 0.6),
        # 5. F04: F2 stairwell handrail terminated cleanly into East guardrail post
        ("r02_v_int_03_f2_stair_handrail_fixed.png", W(6.2, 3.8, 5.15), W(4.7, 5.1, 4.55), 32.0, 0.5),
        # 6. F04/F05: F2 living room contoured sofa/armchair, baseboards & SW bedroom door
        ("r02_v_int_04_f2_living_dining_door.png", W(7.6, 5.0, 5.35), W(4.5, 2.3, 4.65), 22.0, 0.5),
    ]

    for fname, loc, tgt, lens, exp in shots:
        aim_camera(cam_obj, loc, tgt, lens)
        scene.view_settings.exposure = exp
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as e:
            print(f"GPU render failed ({e}), falling back to CPU 24 spp for {fname}")
            scene.cycles.device = "CPU"
            scene.cycles.samples = 24
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if "--audit-only" in argv:
        do_audit()
    elif "--render-only" in argv:
        do_render()
    else:
        do_audit()
        do_render()
