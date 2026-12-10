"""Verifier-parity fresh-open forensic audit & Cycles Metal GPU render suite for R220 Theta Chi."""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from collections import deque
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_house_301841328_39f169f"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

ROOT = Path(__file__).resolve().parents[4]
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
OUT_DIR = Path(__file__).resolve().parent

ORIGIN_X = -1100.333722
ORIGIN_Y = 674.566003
U_HAT = (0.98443730, -0.17573616)
V_HAT = (0.17573616, 0.98443730)


def l2w(u: float, v: float, z: float) -> Vector:
    return Vector((
        ORIGIN_X + u * U_HAT[0] + v * V_HAT[0],
        ORIGIN_Y + u * U_HAT[1] + v * V_HAT[1],
        z,
    ))


def extract_islands(mesh_objs):
    """Extract every disconnected mesh island with world-space verts, tris, AABB, volume & BVH."""
    islands = []
    non_manifold_total = 0
    inverted_shells = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        non_manifold_total += nm

        visited = set()
        for f0 in bm.faces:
            if f0.index in visited:
                continue
            stack = [f0]
            comp_faces = []
            visited.add(f0.index)
            while stack:
                cf = stack.pop()
                comp_faces.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check closed & signed volume
            comp_edges = {e for cf in comp_faces for e in cf.edges}
            is_closed = all(len([lf for lf in e.link_faces if lf.index in visited]) == 2 for e in comp_edges)
            verts_set = list({v for cf in comp_faces for v in cf.verts})
            v_idx = {v.index: i for i, v in enumerate(verts_set)}
            coords = [v.co.copy() for v in verts_set]
            tris = []
            vol = 0.0
            c0 = coords[0]
            for cf in comp_faces:
                vs = [v_idx[v.index] for v in cf.verts]
                for k in range(1, len(vs) - 1):
                    a, b, c = coords[vs[0]] - c0, coords[vs[k]] - c0, coords[vs[k + 1]] - c0
                    tris.append((vs[0], vs[k], vs[k + 1]))
                    vol += a.dot(b.cross(c)) / 6.0
            if is_closed and vol < -1e-6:
                inverted_shells.append((obj.name, len(comp_faces), round(vol, 5)))
            xs = [p.x for p in coords]
            ys = [p.y for p in coords]
            zs = [p.z for p in coords]
            aabb = (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
            bvh = BVHTree.FromPolygons(coords, tris, all_triangles=True)
            islands.append({
                "obj": obj.name,
                "coords": coords,
                "tris": tris,
                "aabb": aabb,
                "bvh": bvh,
                "zmin": aabb[2],
                "zmax": aabb[5],
                "n_faces": len(comp_faces),
                "vol": vol,
            })
        bm.free()
    return islands, non_manifold_total, inverted_shells


def sat_overlap_depth(isl_a, isl_b, thresh: float) -> float:
    """Fast exact triangle-overlap + AABB-clipped volumetric penetration depth estimate via SAT/axes."""
    a0, a1, a2, a3, a4, a5 = isl_a["aabb"]
    b0, b1, b2, b3, b4, b5 = isl_b["aabb"]
    if (a3 - b0 <= thresh or b3 - a0 <= thresh or
        a4 - b1 <= thresh or b4 - a1 <= thresh or
        a5 - b2 <= thresh or b5 - a2 <= thresh):
        return 0.0
    # Local building-frame OBB check (exact for all orthogonal building parts!)
    # Project both island vertex clouds onto U_HAT, V_HAT, Z
    def proj(coords, ax, ay, az):
        vals = [p.x * ax + p.y * ay + p.z * az for p in coords]
        return min(vals), max(vals)

    min_pen = 1e9
    for ax, ay, az in [(U_HAT[0], U_HAT[1], 0.0), (V_HAT[0], V_HAT[1], 0.0), (0.0, 0.0, 1.0)]:
        lo_a, hi_a = proj(isl_a["coords"], ax, ay, az)
        lo_b, hi_b = proj(isl_b["coords"], ax, ay, az)
        pen = min(hi_a, hi_b) - max(lo_a, lo_b)
        if pen <= thresh:
            return 0.0
        if pen < min_pen:
            min_pen = pen
    # Confirm actual BVH triangle intersection (eliminates false positives on L-shapes/curves/stairs!)
    pairs = isl_a["bvh"].overlap(isl_b["bvh"])
    if not pairs:
        # Also check strict containment (one completely inside the other)
        p_test = isl_a["coords"][0]
        loc, norm, idx, dist = isl_b["bvh"].find_nearest(p_test)
        if loc is None or (p_test - loc).dot(norm) >= 0.0:
            p_test2 = isl_b["coords"][0]
            loc2, norm2, idx2, dist2 = isl_a["bvh"].find_nearest(p_test2)
            if loc2 is None or (p_test2 - loc2).dot(norm2) >= 0.0:
                return 0.0
    # Compute true local triangle-pair penetration depth on intersecting triangles
    max_depth = 0.0
    for ti, tj in pairs[:64]:
        # Sample triangle vertices of A inside B and vice versa
        for vi in isl_a["tris"][ti]:
            pt = isl_a["coords"][vi]
            loc, norm, idx, dist = isl_b["bvh"].find_nearest(pt)
            if loc is not None and (pt - loc).dot(norm) < -thresh:
                max_depth = max(max_depth, dist)
        for vj in isl_b["tris"][tj]:
            pt = isl_b["coords"][vj]
            loc, norm, idx, dist = isl_a["bvh"].find_nearest(pt)
            if loc is not None and (pt - loc).dot(norm) < -thresh:
                max_depth = max(max_depth, dist)
    if max_depth > thresh:
        return max_depth
    # Fallback: if edges cross deeply (e.g. X-crossed boxes with no vertex inside), use min_pen if pairs exist
    # Check midpoint of intersecting triangles
    for ti, tj in pairs[:32]:
        ia = isl_a["tris"][ti]
        mid_a = (isl_a["coords"][ia[0]] + isl_a["coords"][ia[1]] + isl_a["coords"][ia[2]]) / 3.0
        loc, norm, idx, dist = isl_b["bvh"].find_nearest(mid_a)
        if loc is not None and (mid_a - loc).dot(norm) < -thresh:
            max_depth = max(max_depth, dist)
        ib = isl_b["tris"][tj]
        mid_b = (isl_b["coords"][ib[0]] + isl_b["coords"][ib[1]] + isl_b["coords"][ib[2]]) / 3.0
        loc2, norm2, idx2, dist2 = isl_a["bvh"].find_nearest(mid_b)
        if loc2 is not None and (mid_b - loc2).dot(norm2) < -thresh:
            max_depth = max(max_depth, dist2)
    return max_depth


def surface_dist(isl_a, isl_b, max_d: float) -> float:
    """Symmetric minimum surface-to-surface distance between two islands."""
    a0, a1, a2, a3, a4, a5 = isl_a["aabb"]
    b0, b1, b2, b3, b4, b5 = isl_b["aabb"]
    dx = max(0.0, b0 - a3, a0 - b3)
    dy = max(0.0, b1 - a4, a1 - b4)
    dz = max(0.0, b2 - a5, a2 - b5)
    if math.sqrt(dx * dx + dy * dy + dz * dz) > max_d:
        return 1e9
    if isl_a["bvh"].overlap(isl_b["bvh"]):
        return 0.0
    best = 1e9
    for pt in isl_a["coords"]:
        loc, _, _, d = isl_b["bvh"].find_nearest(pt, max_d)
        if d is not None and d < best:
            best = d
    for pt in isl_b["coords"]:
        loc, _, _, d = isl_a["bvh"].find_nearest(pt, max_d)
        if d is not None and d < best:
            best = d
    return best


def run_forensic_audit():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    mesh_objs = [o for o in col.objects if o.type == "MESH"]
    light_objs = [o for o in col.objects if o.type == "LIGHT"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    sun_objs = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]

    # Bounds
    all_pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in all_pts) for i in range(3)]
    bmax = [max(p[i] for p in all_pts) for i in range(3)]

    # Material / Shader & Image checks
    flat_2node = []
    tex_wave_mats = []
    obj_brick_mats = []
    bad_image_paths = []
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            flat_2node.append(mat.name)
            continue
        nodes = mat.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node.append(mat.name)
        for n in nodes:
            if n.type == "TEX_WAVE":
                tex_wave_mats.append(mat.name)
            if n.type == "TEX_BRICK":
                vec_in = n.inputs["Vector"]
                if not vec_in.is_linked or vec_in.links[0].from_socket.name != "UV":
                    obj_brick_mats.append(mat.name)

    for img in bpy.data.images:
        if not img.packed_file or img.size[0] == 0 or img.size[1] == 0:
            bad_image_paths.append(f"{img.name}: unpacked/empty")
        if not img.filepath.startswith("//textures/"):
            bad_image_paths.append(f"{img.name}: filepath={img.filepath}")
        for pf in img.packed_files:
            if not pf.filepath.startswith("//textures/"):
                bad_image_paths.append(f"{img.name}: packed_filepath={pf.filepath}")

    # Mirrored Image UV Check
    mirrored_uvs = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        uv_l = bm.loops.layers.uv.active
        if uv_l:
            for f in bm.faces:
                if f.material_index < len(obj.data.materials):
                    m = obj.data.materials[f.material_index]
                    if m and m.use_nodes and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
                        uvs = [lp[uv_l].uv for lp in f.loops]
                        if len(uvs) >= 3:
                            area = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y
                                       - uvs[(i + 1) % len(uvs)].x * uvs[i].y
                                       for i in range(len(uvs)))
                            if area < -1e-6:
                                mirrored_uvs.append((obj.name, m.name, round(area, 5)))
        bm.free()

    # Visible lights check
    visible_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # Islands, Non-Manifold, Inverted, SAT 4mm/6mm, BFS Floating 18mm/25mm
    islands, non_manifold, inverted = extract_islands(mesh_objs)
    sat_4mm_cross, sat_4mm_intra = [], []
    sat_6mm_cross, sat_6mm_intra = [], []
    n = len(islands)
    for i in range(n):
        ia = islands[i]
        for j in range(i + 1, n):
            ib = islands[j]
            d4 = sat_overlap_depth(ia, ib, 0.004)
            if d4 > 0.004:
                rec = (ia["obj"], ib["obj"], round(d4 * 1000, 1))
                if ia["obj"] == ib["obj"]:
                    sat_4mm_intra.append(rec)
                else:
                    sat_4mm_cross.append(rec)
                if d4 > 0.006:
                    if ia["obj"] == ib["obj"]:
                        sat_6mm_intra.append(rec)
                    else:
                        sat_6mm_cross.append(rec)

    # Exact Surface-to-Surface BVH BFS Floating Check
    def count_floating(tol: float):
        grounded = set()
        q = deque()
        for idx, isl in enumerate(islands):
            if isl["zmin"] <= 0.025:
                grounded.add(idx)
                q.append(idx)
        while q:
            cur = q.popleft()
            ic = islands[cur]
            for nxt in range(n):
                if nxt in grounded:
                    continue
                if surface_dist(ic, islands[nxt], tol) <= tol:
                    grounded.add(nxt)
                    q.append(nxt)
        floating = [(islands[i]["obj"], round(islands[i]["zmin"], 3), round(islands[i]["zmax"], 3))
                    for i in range(n) if i not in grounded]
        return floating

    float_18 = count_floating(0.018)
    float_25 = count_floating(0.025)

    # Doorway Open Circulation Raycast Check (key main portals!)
    dg = bpy.context.evaluated_depsgraph_get()
    doorway_rays = [
        ("Atrium->Formal",   (27.2, 7.2, 2.55), (25.6, 7.2, 2.55)),
        ("Atrium->Dining",   (34.9, 9.6, 2.55), (34.9, 11.4, 2.55)),
        ("Dining->Kitchen",  (27.2, 16.6, 2.55), (25.6, 16.6, 2.55)),
        ("Formal->Hall",     (21.2, 12.6, 2.55), (21.2, 14.3, 2.55)),
        ("2F_Lib->Mezz",     (25.6, 7.6, 6.60), (27.2, 7.6, 6.60)),
        ("2F_Lib->Hall",     (22.9, 9.6, 6.60), (22.9, 11.4, 6.60)),
        ("0F_Game->Vestib",  (10.2, 14.2, 1.20), (12.2, 14.2, 1.20)),
        ("1FW_Hall->Suite",  (5.5, 13.8, 3.85), (5.5, 12.2, 3.85)),
    ]
    blocked_doors = []
    for label, p0, p1 in doorway_rays:
        w0, w1 = l2w(*p0), l2w(*p1)
        dvec = w1 - w0
        hit, _, _, _, hobj, _ = scene.ray_cast(dg, w0, dvec.normalized(), distance=dvec.length)
        if hit:
            blocked_doors.append((label, hobj.name))

    # Interior Sky Leak Raycast Check (straight UP from interior room centers -> must hit ceiling/roof!)
    sky_checks = [
        ("Atrium",  (31.2, 6.5, 2.5)),
        ("Formal",  (22.8, 4.0, 2.5)),
        ("Dining",  (31.5, 15.0, 2.5)),
        ("Kitchen", (23.0, 18.0, 2.5)),
        ("Game0F",  (6.5, 10.5, 1.2)),
        ("Lib2F",   (23.0, 5.0, 6.5)),
        ("Suite3F", (11.5, 10.0, 9.0)),
    ]
    sky_leaks = []
    for label, pt in sky_checks:
        hit, _, _, _, _, _ = scene.ray_cast(dg, l2w(*pt), Vector((0, 0, 1)), distance=25.0)
        if not hit:
            sky_leaks.append(label)

    sha = hashlib.sha256(ASSET_PATH.read_bytes()).hexdigest()
    report = {
        "building_id": BUILDING_ID,
        "asset_bytes": ASSET_PATH.stat().st_size,
        "asset_sha256": sha,
        "scene_ok": scene.name == SCENE_NAME,
        "sole_collection_ok": len(scene.collection.children) == 1 and col is not None,
        "root_identity_ok": root is not None and root.location.length < 1e-6,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "stray_cameras": len(cam_objs),
        "stray_suns": len(sun_objs),
        "islands": n,
        "bounds_min_world_m": [round(x, 4) for x in bmin],
        "bounds_max_world_m": [round(x, 4) for x in bmax],
        "packed_images": len(bpy.data.images),
        "bad_image_paths": bad_image_paths,
        "flat_2node_shaders": flat_2node,
        "tex_wave_shaders": tex_wave_mats,
        "obj_coord_texbrick": obj_brick_mats,
        "mirrored_image_uvs": mirrored_uvs,
        "visible_lights": visible_lights,
        "non_manifold_edges": non_manifold,
        "inverted_closed_shells": inverted,
        "sat_4mm_cross": len(sat_4mm_cross),
        "sat_4mm_intra": len(sat_4mm_intra),
        "sat_6mm_cross": len(sat_6mm_cross),
        "sat_6mm_intra": len(sat_6mm_intra),
        "sat_4mm_samples": (sat_4mm_cross + sat_4mm_intra)[:20],
        "bfs_floating_18mm": len(float_18),
        "bfs_floating_25mm": len(float_25),
        "bfs_floating_samples": float_18[:20],
        "blocked_doorways": blocked_doors,
        "sky_leaks": sky_leaks,
    }
    print(json.dumps(report, indent=2))
    (OUT_DIR / "metadata.json").write_text(json.dumps(report, indent=2))
    return report


def setup_render_world_and_gpu(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"

    # Bright daylight Nishita sky
    world = bpy.data.worlds.new("AuditSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(142.0)
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.14
    scene.view_settings.exposure = -0.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def point_camera(cam, eye_uvz, target_uvz, lens=28.0):
    e = l2w(*eye_uvz)
    t = l2w(*target_uvz)
    cam.location = e
    direction = (t - e).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0


def render_suite():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    setup_render_world_and_gpu(scene)

    # Add temporary ground apron plane strictly for exterior render context (NOT saved to .blend!)
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=l2w(18.0, 12.0, -0.015))
    gplane = bpy.context.active_object
    gmat = bpy.data.materials.new("TempGround")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.24, 0.10, 1.0)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    gplane.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Exterior + Interior Render Camera Shots (48 samples ext, 64 samples int with Cycles Metal + OIDN = fast & crystal-sharp!)
    shots = [
        # --- Exterior (6 shots) ---
        ("01_ext_se_hero.png",           (46.0, -20.0, 6.2),   (25.5, 4.5, 5.6),  32.0, 1280, 800, 48, -0.15),
        ("02_ext_sw_oblique.png",        (-8.0, -22.0, 6.0),   (20.0, 8.0, 6.0),  30.0, 1280, 800, 48, -0.15),
        ("03_ext_portico_closeup.png",   (31.5, -10.5, 4.2),   (27.5, 0.8, 5.2),  34.0, 1280, 800, 48, -0.15),
        ("04_ext_ne_rear.png",           (54.0, 42.0, 9.5),    (22.0, 14.0, 6.0), 32.0, 1280, 800, 48, -0.15),
        ("05_ext_nw_west.png",           (-20.0, 36.0, 9.0),   (14.0, 14.0, 6.0), 32.0, 1280, 800, 48, -0.15),
        ("06_ext_aerial_ortho.png",      (36.0, -28.0, 38.0),  (18.5, 11.5, 6.5), 35.0, 1280, 800, 48, -0.15),
        # --- Interior (10 shots) ---
        ("07_int_grand_atrium_hero.png", (34.4, 4.2, 2.85),    (29.8, 8.6, 5.1),  22.0, 1280, 800, 48, 0.35),
        ("08_int_atrium_mezzanine.png",  (27.2, 9.4, 7.0),     (32.5, 3.0, 5.8),  22.0, 1280, 800, 48, 0.35),
        ("09_int_formal_fireplace.png",  (25.6, 3.5, 2.95),    (20.1, 3.5, 2.75), 24.0, 1280, 800, 48, 0.45),
        ("10_int_formal_trophy_wall.png",(25.8, 9.8, 3.25),    (20.2, 9.8, 2.75), 22.0, 1280, 800, 48, 0.45),
        ("11_int_formal_clock.png",      (21.5, 9.4, 2.95),    (26.1, 10.7, 2.95),28.0, 1280, 800, 48, 0.45),
        ("12_int_dining_hall.png",       (27.2, 11.2, 3.2),    (33.5, 18.0, 2.6), 22.0, 1280, 800, 48, 0.35),
        ("13_int_commercial_kitchen.png",(25.6, 14.6, 3.1),    (20.8, 20.4, 2.5), 22.0, 1280, 800, 48, 0.35),
        ("14_int_0f_game_room.png",      (2.0, 6.8, 1.65),     (8.8, 11.2, 1.35), 22.0, 1280, 800, 48, 0.55),
        ("15_int_2f_library.png",        (20.4, 9.4, 7.0),     (24.5, 2.2, 6.5),  22.0, 1280, 800, 48, 0.35),
        ("16_int_brother_suite.png",     (12.8, 11.2, 4.20),    (9.5, 7.2, 3.40),   22.0, 1280, 800, 48, 0.45),
    ]
    for fn, eye, tgt, lens, rx, ry, smp, exp in shots:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        scene.cycles.samples = smp
        scene.view_settings.exposure = exp
        point_camera(cam, eye, tgt, lens)
        scene.render.filepath = str(OUT_DIR / fn)
        bpy.ops.render.render(write_still=True)
        print("Rendered", fn)

    # --- Uncropped Architectural Cutaways (2 shots using clean Boolean/Clip plane via camera clip or hidden upper meshes) ---
    # Use clean horizontal slice shader/clipping by duplicating scene meshes or simply slicing with a Boolean? Even faster & cleaner:
    # Hide TC_Ext_Roofs and use a fast world-Z bmesh bisect slice on temporary copies so the cutaway is razor-crisp & uncropped!
    def render_z_cutaway(fn: str, z_cut: float, eye, tgt, lens=28.0):
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
        sc = bpy.context.scene
        setup_render_world_and_gpu(sc)
        # Bisect every mesh cleanly at Z = z_cut (clear_outer=True) in memory only!
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bm.transform(o.matrix_world)
                bmesh.ops.bisect_plane(
                    bm,
                    geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                    plane_co=(0.0, 0.0, z_cut),
                    plane_no=(0.0, 0.0, 1.0),
                    clear_outer=True,
                )
                bm.transform(o.matrix_world.inverted())
                bm.to_mesh(o.data)
                bm.free()
        cd = bpy.data.cameras.new("CutCam")
        co = bpy.data.objects.new("CutCam", cd)
        sc.collection.objects.link(co)
        sc.camera = co
        sc.render.resolution_x = 1280
        sc.render.resolution_y = 880
        sc.cycles.samples = 64
        point_camera(co, eye, tgt, lens)
        sc.render.filepath = str(OUT_DIR / fn)
        bpy.ops.render.render(write_still=True)
        print("Rendered cutaway", fn)

    render_z_cutaway("17_cutaway_1f_public.png", 4.65, (18.5, -24.0, 42.0), (18.5, 11.5, 2.0), 34.0)
    render_z_cutaway("18_cutaway_2f_unified.png", 7.65, (18.5, -24.0, 44.0), (18.5, 11.5, 5.8), 34.0)


if __name__ == "__main__":
    no_render = "--no-render" in sys.argv
    render_only = "--render-only" in sys.argv
    if not render_only:
        run_forensic_audit()
    if not no_render:
        render_suite()
