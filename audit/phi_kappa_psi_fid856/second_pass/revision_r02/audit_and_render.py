#!/usr/bin/env python3
"""
Fresh-open Verifier-2-Parity Forensic Audit + Full Cycles Metal GPU Render Suite
for R218 Phi Kappa Psi / Indiana Delta (phi_kappa_psi_fid856) — revision_r02.

Checks EVERY gate with exact Verifier-2 parity:
- True Polygon X-Axis Sort-and-Sweep AABB Exact 2D-Clipped Same-Facing Coplanar SAT (4 mm & 6 mm)
- Exact Surface-to-Surface BVH Component-Graph BFS Floating (>18 mm & >25 mm from Z <= 0.12 m)
- Non-manifold edges, smooth >65 deg edges, inverted closed shells, mirrored image UVs
- Direct interior-to-sky leak raycast (13 rooms x 121 rays)
- Master contract (Scene / Sole Collection / Identity Root / placement_origin_xy_m / Z >= 0)
- Shader & Image hygiene (portable //textures/... in BOTH img.filepath & packed_files, 0 flat 2-node / Obj-TexBrick / TEX_WAVE wood, 0 visible AREA lights)
- Renders 19 core views + 6 exact review_r01 probe re-shoots (25 fresh PNGs total)
"""
import argparse
import hashlib
import json
import math
import os
import sys
from collections import deque

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET_ID = "phi_kappa_psi_fid856"
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", f"{ASSET_ID}.blend")
REV_DIR = os.path.dirname(os.path.abspath(__file__))
RENDERS_DIR = os.path.join(REV_DIR, "renders")
REPORT_PATH = os.path.join(REV_DIR, "audit_report.json")

UX, UY = 0.8406055332355168, 0.5416477983836291
VX, VY = -0.5416477983836291, 0.8406055332355168


def uv_vec(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)

    out = list(subject)
    if not out:
        return []
    cp1 = clip[-1]
    for cp2 in clip:
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, cp1, cp2):
                if not inside(s, cp1, cp2):
                    out.append(intersect(s, e, cp1, cp2))
                out.append(e)
            elif inside(s, cp1, cp2):
                out.append(intersect(s, e, cp1, cp2))
            s = e
        cp1 = cp2
    return out


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def _ensure_ccw_2d(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return list(reversed(pts)) if a < 0 else pts


def _project_2d(pts3, normal):
    ref = Vector((0.0, 0.0, 1.0)) if abs(normal.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = normal.cross(ref).normalized()
    v = normal.cross(u).normalized()
    return _ensure_ccw_2d([(p.dot(u), p.dot(v)) for p in pts3])


def _islands_touch_exact(isl_a, isl_b, tol):
    if isl_a["bvh"].overlap(isl_b["bvh"]):
        return True
    for pt in isl_a["samples"]:
        loc, _, _, dist = isl_b["bvh"].find_nearest(pt, tol)
        if loc is not None and dist <= tol:
            return True
    for pt in isl_b["samples"]:
        loc, _, _, dist = isl_a["bvh"].find_nearest(pt, tol)
        if loc is not None and dist <= tol:
            return True
    return False


def run_audit():
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    light_objs = [o for o in all_objs if o.type == "LIGHT"]

    stray_cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    stray_curves_fonts = [o.name for o in all_objs if o.type in ("CURVE", "FONT")]
    unparented_objects = [o.name for o in all_objs if o != root and o.parent != root]
    visible_area_lights = [
        o.name for o in light_objs
        if o.data.type == "AREA" and (o.visible_camera or o.visible_glossy or o.visible_transmission)
    ]

    massing_hits = []
    for cn in ("objects", "meshes", "materials", "collections", "images", "lights"):
        for db in getattr(bpy.data, cn):
            if "massing" in db.name.lower():
                massing_hits.append(f"{cn}:{db.name}")

    unpacked_images = []
    bad_image_paths = []
    image_count = 0
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        image_count += 1
        if not img.packed_file:
            unpacked_images.append(img.name)
        for p in [img.filepath] + [pf.filepath for pf in img.packed_files]:
            if any(bad in p for bad in ("/Users/", "/tmp/", "/var/", "C:\\", "D:\\")):
                bad_image_paths.append({"image": img.name, "path": p})

    flat_2node_mats = []
    tex_wave_wood = []
    obj_tex_brick = []
    img_mats = set()
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node_mats.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_IMAGE" and n.image:
                img_mats.add(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "timber", "plank")):
                tex_wave_wood.append(m.name)
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    for lk in inp.links:
                        if lk.from_socket.name == "Object":
                            obj_tex_brick.append(m.name)

    non_manifold_edges = 0
    smooth_gt65_edges = 0
    inverted_shells = []
    mirrored_img_uvs = []
    total_polys = 0
    total_tris = 0
    min_pt = [1e9, 1e9, 1e9]
    max_pt = [-1e9, -1e9, -1e9]

    all_faces = []
    islands = []

    for oi, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        me = obj.data
        mats = [ms.material.name if ms.material else "None" for ms in obj.material_slots]
        if me.uv_layers:
            uv_data = me.uv_layers.active.data
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else "None"
                if mname in img_mats:
                    pts = [uv_data[li].uv for li in p.loop_indices]
                    area2d = sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y for i in range(len(pts))) * 0.5
                    if area2d < -1e-7:
                        mirrored_img_uvs.append({"obj": obj.name, "poly": p.index, "mat": mname})

        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(mw)
        bm.normal_update()
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        total_polys += len(bm.faces)
        for v in bm.verts:
            co = v.co
            for k in range(3):
                if co[k] < min_pt[k]: min_pt[k] = co[k]
                if co[k] > max_pt[k]: max_pt[k] = co[k]

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                if math.degrees(e.calc_face_angle(0.0)) > 65.0:
                    smooth_gt65_edges += 1

        visited = set()
        isl_idx = 0
        for f0 in bm.faces:
            if f0.index in visited:
                continue
            q = deque([f0])
            visited.add(f0.index)
            isl_faces = []
            isl_verts = set()
            isl_mats = set()
            while q:
                cf = q.popleft()
                isl_faces.append(cf)
                if cf.material_index < len(mats):
                    isl_mats.add(mats[cf.material_index])
                for v in cf.verts:
                    isl_verts.add(v)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)

            is_closed = all(len(e.link_faces) == 2 for f in isl_faces for e in f.edges)
            if is_closed and len(isl_verts) >= 4:
                cent = sum((v.co for v in isl_verts), Vector((0, 0, 0))) / len(isl_verts)
                vol6 = 0.0
                for f in isl_faces:
                    v0 = f.verts[0].co - cent
                    for k in range(1, len(f.verts) - 1):
                        v1 = f.verts[k].co - cent
                        v2 = f.verts[k + 1].co - cent
                        vol6 += v0.dot(v1.cross(v2))
                if vol6 < -1e-7:
                    inverted_shells.append({"obj": obj.name, "island": isl_idx, "vol": round(vol6 / 6.0, 6), "mats": sorted(isl_mats)})

            vlist = list(isl_verts)
            vmap = {v.index: idx for idx, v in enumerate(vlist)}
            vcoords = [v.co.copy() for v in vlist]
            tris = []
            face_cents = []
            for f in isl_faces:
                fv = [vmap[v.index] for v in f.verts]
                face_cents.append(f.calc_center_median().copy())
                for k in range(1, len(fv) - 1):
                    tris.append((fv[0], fv[k], fv[k + 1]))
            total_tris += len(tris)
            ibvh = BVHTree.FromPolygons(vcoords, tris)
            samples = vcoords[:64] + face_cents[:32]
            bmin = Vector((min(p.x for p in vcoords), min(p.y for p in vcoords), min(p.z for p in vcoords)))
            bmax = Vector((max(p.x for p in vcoords), max(p.y for p in vcoords), max(p.z for p in vcoords)))
            islands.append({
                "obj": obj.name, "island": isl_idx, "bmin": bmin, "bmax": bmax,
                "verts": len(vlist), "mats": sorted(isl_mats), "bvh": ibvh, "samples": samples,
            })
            isl_idx += 1

        for f in bm.faces:
            pts = [v.co.copy() for v in f.verts]
            n = f.normal.copy()
            if n.length < 1e-8:
                continue
            n.normalize()
            d = n.dot(pts[0])
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            mname = mats[f.material_index] if f.material_index < len(mats) else "None"
            all_faces.append((
                oi, obj.name, f.index, n, d, pts,
                (min(xs), min(ys), min(zs)),
                (max(xs), max(ys), max(zs)),
                mname,
            ))

        bm.free()

    # Exact Verifier-2 Polygon Sort-and-Sweep AABB 2D-Clipped SAT (4 mm & 6 mm)
    max_t = 0.0062
    order = sorted(range(len(all_faces)), key=lambda i: all_faces[i][6][0])
    sat_4mm = []
    sat_6mm = []
    for idx_a_pos in range(len(order)):
        ia = order[idx_a_pos]
        fa = all_faces[ia]
        ax_max = fa[7][0] + max_t
        for idx_b_pos in range(idx_a_pos + 1, len(order)):
            ib = order[idx_b_pos]
            fb = all_faces[ib]
            if fb[6][0] > ax_max:
                break
            if fa[7][1] + max_t < fb[6][1] or fb[7][1] + max_t < fa[6][1]:
                continue
            if fa[7][2] + max_t < fb[6][2] or fb[7][2] + max_t < fa[6][2]:
                continue
            if fa[3].dot(fb[3]) < 0.994:
                continue
            cent_b = sum(fb[5], Vector((0, 0, 0))) / len(fb[5])
            dist = abs(fa[3].dot(cent_b) - fa[4])
            if dist > 0.006:
                continue
            cent_a = sum(fa[5], Vector((0, 0, 0))) / len(fa[5])
            dist2 = abs(fb[3].dot(cent_a) - fb[4])
            d_eff = max(dist, dist2)
            if d_eff > 0.006:
                continue
            p2a = _project_2d(fa[5], fa[3])
            p2b = _project_2d(fb[5], fa[3])
            area = _poly_area_2d(_clip_poly_2d(p2a, p2b))
            if area >= 1e-5:
                u_loc = cent_a.x * UX + cent_a.y * UY
                v_loc = cent_a.x * VX + cent_a.y * VY
                rec = {
                    "a": f"{fa[1]}#{fa[2]}({fa[8]})",
                    "b": f"{fb[1]}#{fb[2]}({fb[8]})",
                    "dist_mm": round(d_eff * 1000.0, 3),
                    "area_cm2": round(area * 1e4, 2),
                    "uvz": [round(u_loc, 3), round(v_loc, 3), round(cent_a.z, 3)],
                }
                sat_6mm.append(rec)
                if d_eff <= 0.004:
                    sat_4mm.append(rec)

    # Exact Surface-to-Surface BVH Component-Graph BFS Floating (>18 mm & >25 mm)
    n_isl = len(islands)
    isl_order = sorted(range(n_isl), key=lambda i: islands[i]["bmin"].x)

    def run_bfs(tol):
        adj = [[] for _ in range(n_isl)]
        for pa in range(n_isl):
            ia = isl_order[pa]
            a = islands[ia]
            lim_x = a["bmax"].x + tol
            for pb in range(pa + 1, n_isl):
                ib = isl_order[pb]
                b = islands[ib]
                if b["bmin"].x > lim_x:
                    break
                if (a["bmax"].y + tol >= b["bmin"].y and b["bmax"].y + tol >= a["bmin"].y
                        and a["bmax"].z + tol >= b["bmin"].z and b["bmax"].z + tol >= a["bmin"].z):
                    if _islands_touch_exact(a, b, tol):
                        adj[ia].append(ib)
                        adj[ib].append(ia)
        grounded = [False] * n_isl
        q = deque()
        for i, isl in enumerate(islands):
            if isl["bmin"].z <= 0.12:
                grounded[i] = True
                q.append(i)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not grounded[v]:
                    grounded[v] = True
                    q.append(v)
        floats = []
        for i in range(n_isl):
            if not grounded[i]:
                isl = islands[i]
                cx = 0.5 * (isl["bmin"].x + isl["bmax"].x)
                cy = 0.5 * (isl["bmin"].y + isl["bmax"].y)
                floats.append({
                    "obj": isl["obj"], "island": isl["island"], "verts": isl["verts"], "mats": isl["mats"],
                    "uvz_mid": [round(cx * UX + cy * UY, 2), round(cx * VX + cy * VY, 2), round(0.5 * (isl["bmin"].z + isl["bmax"].z), 2)],
                    "z_range": [round(isl["bmin"].z, 3), round(isl["bmax"].z, 3)],
                })
        return floats

    bvh_float_18 = run_bfs(0.018)
    bvh_float_25 = run_bfs(0.025)

    # Direct Interior-to-Sky Leak Raycast (13 zones x 121 rays)
    verts_all, polys_all = [], []
    v_off = 0
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        for v in me.vertices:
            verts_all.append(mw @ v.co)
        for p in me.polygons:
            if len(p.vertices) == 3:
                polys_all.append((p.vertices[0] + v_off, p.vertices[1] + v_off, p.vertices[2] + v_off))
            elif len(p.vertices) > 3:
                for k in range(1, len(p.vertices) - 1):
                    polys_all.append((p.vertices[0] + v_off, p.vertices[k] + v_off, p.vertices[k + 1] + v_off))
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts_all, polys_all)

    sky_probe_pts = {
        "ll_dining": uv_vec(-6.0, 0.0, 1.3),
        "ll_kitchen": uv_vec(7.0, -2.5, 1.3),
        "ll_rec": uv_vec(7.0, 3.2, 1.3),
        "1f_foyer": uv_vec(0.0, 2.5, 4.0),
        "1f_lounge": uv_vec(8.5, 0.0, 4.0),
        "1f_west_study": uv_vec(-8.5, 2.0, 4.0),
        "1f_ada_bath": uv_vec(-6.5, -3.5, 4.0),
        "2f_gallery": uv_vec(0.0, 3.0, 7.2),
        "2f_corridor": uv_vec(8.0, 0.2, 7.2),
        "2f_bath": uv_vec(0.0, -3.5, 7.2),
        "3f_gallery": uv_vec(0.0, 3.0, 10.1),
        "3f_corridor": uv_vec(8.0, 0.2, 10.1),
        "3f_bath": uv_vec(0.0, -3.5, 10.1),
    }
    ray_dirs = []
    for elev_deg in (20, 35, 50, 65, 80, 90):
        el = math.radians(elev_deg)
        n_az = 1 if elev_deg == 90 else 24
        for k in range(n_az):
            az = 2.0 * math.pi * k / n_az
            ray_dirs.append(Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))))

    sky_leaks = {}
    for rname, pt in sky_probe_pts.items():
        cnt = sum(1 for d in ray_dirs if bvh.ray_cast(pt, d, 50.0)[0] is None)
        if cnt:
            sky_leaks[rname] = cnt

    report = {
        "asset_id": ASSET_ID,
        "asset_path": BLEND_PATH,
        "asset_size_bytes": os.path.getsize(BLEND_PATH),
        "asset_sha256": sha256_file(BLEND_PATH),
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collection_ok": coll is not None and len(bpy.data.collections) == 1,
        "root_ok": (root is not None and tuple(root.location) == (0.0, 0.0, 0.0)
                    and tuple(root.rotation_euler) == (0.0, 0.0, 0.0)
                    and tuple(root.scale) == (1.0, 1.0, 1.0)),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_polys": total_polys,
        "total_tris": total_tris,
        "material_count": len(bpy.data.materials),
        "image_count": image_count,
        "bounds_local": {
            "x": [round(min_pt[0], 4), round(max_pt[0], 4)],
            "y": [round(min_pt[1], 4), round(max_pt[1], 4)],
            "z": [round(min_pt[2], 4), round(max_pt[2], 4)],
        },
        "z_ge_0_ok": min_pt[2] >= -1e-6,
        "massing_datablocks": massing_hits,
        "stray_cameras": stray_cameras,
        "stray_curves_fonts": stray_curves_fonts,
        "unparented_objects": unparented_objects,
        "visible_area_lights": visible_area_lights,
        "unpacked_images": unpacked_images,
        "bad_image_paths": bad_image_paths,
        "flat_2node_mats": flat_2node_mats,
        "tex_wave_wood": tex_wave_wood,
        "obj_tex_brick": obj_tex_brick,
        "mirrored_img_uvs_count": len(mirrored_img_uvs),
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "inverted_shells_count": len(inverted_shells),
        "island_count": n_isl,
        "bvh_bfs_floating_18mm_count": len(bvh_float_18),
        "bvh_bfs_floating_18mm_sample": bvh_float_18[:15],
        "bvh_bfs_floating_25mm_count": len(bvh_float_25),
        "sat_aabb_2d_4mm_count": len(sat_4mm),
        "sat_aabb_2d_6mm_count": len(sat_6mm),
        "sat_6mm_sample": sat_6mm[:20],
        "sky_leaks": sky_leaks,
    }

    os.makedirs(REV_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


def setup_render_scene(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_set = False
    try:
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == "METAL")
        if any(d.use for d in prefs.devices):
            scene.cycles.device = "GPU"
            device_set = True
    except Exception:
        pass
    if not device_set:
        scene.cycles.device = "CPU"

    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 256

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        scene.view_settings.look = "None"

    world = bpy.data.worlds.new("_R02_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(135.0)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.45
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    rc = bpy.data.collections.new("_R02_Rig")
    scene.collection.children.link(rc)
    gm = bpy.data.materials.new("_R02_GroundMat")
    gm.use_nodes = True
    gbs = gm.node_tree.nodes.get("Principled BSDF")
    gbs.inputs["Base Color"].default_value = (0.14, 0.18, 0.11, 1.0)
    gbs.inputs["Roughness"].default_value = 0.90
    gmesh = bpy.data.meshes.new("_R02_GroundMesh")
    gmesh.from_pydata([(-120, -120, -0.008), (120, -120, -0.008), (120, 120, -0.008), (-120, 120, -0.008)], [], [(0, 1, 2, 3)])
    gmesh.materials.append(gm)
    go = bpy.data.objects.new("_R02_Ground", gmesh)
    rc.objects.link(go)

    cam_d = bpy.data.cameras.new("_R02_Cam")
    cam = bpy.data.objects.new("_R02_Cam", cam_d)
    rc.objects.link(cam)
    scene.camera = cam
    return cam, rc


def aim_camera(cam, pos_uv, tgt_uv, lens=24.0):
    p = uv_vec(*pos_uv)
    t = uv_vec(*tgt_uv)
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 500.0
    cam.location = p
    cam.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()


def render_views(only_filter=None):
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    cam, _ = setup_render_scene(scene)

    views = [
        # 8 Exterior Views
        ("ext_01_nw_front_hero_p1",          (-12.0, 34.0, 5.2),   (0.0, 4.0, 6.4),    28.0, -0.15, False),
        ("ext_02_nw_portico_closeup",        (-4.0, 21.5, 4.8),    (0.0, 6.2, 6.8),    30.0, -0.15, False),
        ("ext_03_nw_side_portico_p8",        (-25.0, 24.0, 3.8),   (-4.5, 5.5, 5.5),   28.0, -0.15, False),
        ("ext_04_se_rear_cantilever_p3",     (-14.0, -32.0, 5.2),  (-1.0, -5.5, 6.8),  28.0, -0.15, False),
        ("ext_05_se_rear_oblique_p4",        (-26.0, -25.0, 4.6),  (-3.5, -5.5, 6.0),  28.0, -0.15, False),
        ("ext_06_ne_3quarter",               (31.0, 24.0, 6.0),    (2.0, 0.0, 6.2),    28.0, -0.15, False),
        ("ext_07_sw_3quarter",               (-31.0, -18.0, 6.0),  (-2.0, 0.0, 6.2),   28.0, -0.15, False),
        ("ext_08_aerial_nadir",              (0.0, 4.0, 48.0),     (0.0, 0.0, 5.0),    32.0, -0.15, False),
        # 11 Core Interior Views
        ("int_01_foyer_crest_stair_p6",      (2.4, 5.3, 4.15),     (-2.8, 2.2, 3.85),  21.0,  0.20, False),
        ("int_02_formal_lounge_arch_p5",     (11.8, -3.5, 4.10),   (3.8, 2.2, 3.95),   21.0,  0.20, False),
        ("int_03_formal_lounge_trophies",    (6.2, -4.4, 4.10),    (13.2, 0.6, 3.90),  21.0,  0.20, False),
        ("int_04_west_study_parlor",         (-5.4, 4.9, 4.10),    (-12.2, 0.8, 3.75), 21.0,  0.20, False),
        ("int_05_1f_ada_restroom",           (-4.7, -5.2, 4.05),   (-7.2, -2.1, 3.60), 20.0,  0.20, False),
        ("int_06_ll_dining_hall",            (-12.4, 4.6, 1.70),   (-2.0, -1.6, 1.25), 21.0,  0.20, False),
        ("int_07_ll_kitchen_rec",            (3.2, 5.2, 1.70),     (11.6, 2.8, 1.25),  21.0,  0.20, False),
        ("int_08_2f_gallery_oval_window",    (3.4, 1.5, 7.35),     (-1.8, 5.6, 7.25),  21.0,  0.20, False),
        ("int_09_2f_member_suite",           (6.0, 1.8, 7.30),     (9.4, 5.4, 6.95),   20.0,  0.20, False),
        ("int_10_2f_communal_bathroom",      (3.6, -5.0, 7.30),    (-1.4, -1.4, 7.05), 20.0,  0.20, False),
        ("int_11_1f_cutaway_plan",           (0.0, 18.0, 26.0),    (0.0, 0.0, 3.2),    32.0,  0.10, True),
        # 6 Exact Verifier-2 review_r01 Probe Re-Shoots (1:1 comparison verifying R01-F01..F08!)
        ("probe_r02_01_se_rear_fence_shrubs",   (-8.5, -24.0, 3.6),   (-4.0, -6.5, 3.8),  30.0, -0.15, False),
        ("probe_r02_02_1f_lounge_sofa_rug",     (7.5, 3.2, 4.10),     (10.8, -4.5, 3.65), 21.0,  0.20, False),
        ("probe_r02_03_ll_commercial_kitchen",  (3.2, -4.2, 1.65),    (10.5, -1.2, 1.25), 21.0,  0.20, False),
        ("probe_r02_04_2f_bath_stalls_tile",    (-2.6, -2.0, 7.30),   (2.2, -5.0, 6.80),  20.0,  0.20, False),
        ("probe_r02_05_2f_oval_window_sealed",  (2.0, 2.2, 7.40),     (-0.2, 5.9, 7.35),  24.0,  0.20, False),
        ("probe_r02_06_3f_corridor_suite",      (-3.5, 0.2, 10.30),   (10.0, 0.4, 10.10), 21.0,  0.20, False),
    ]

    for name, pos_uv, tgt_uv, lens, exp, is_cutaway in views:
        if only_filter and name not in only_filter:
            continue
        scene.view_settings.exposure = exp
        aim_camera(cam, pos_uv, tgt_uv, lens=lens)

        # For 1F cutaway plan, temporarily slice away everything above Z = 5.55 via clean bmesh duplicate
        orig_hide = {}
        temp_objs = []
        if is_cutaway:
            for o in list(bpy.data.objects):
                if o.type == "MESH" and not o.name.startswith("_R02_"):
                    orig_hide[o] = o.hide_render
                    o.hide_render = True
                    bm = bmesh.new()
                    bm.from_mesh(o.data)
                    bm.transform(o.matrix_world)
                    del_f = [f for f in bm.faces if max(v.co.z for v in f.verts) > 5.55]
                    if del_f:
                        bmesh.ops.delete(bm, geom=del_f, context='FACES')
                    if len(bm.faces) > 0:
                        dm = bpy.data.meshes.new(f"_Cut_{o.name}")
                        bm.to_mesh(dm)
                        for m in o.data.materials:
                            dm.materials.append(m)
                        do = bpy.data.objects.new(f"_Cut_{o.name}", dm)
                        scene.collection.objects.link(do)
                        temp_objs.append(do)
                    bm.free()

        out_path = os.path.join(RENDERS_DIR, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {out_path}")

        if is_cutaway:
            for do in temp_objs:
                bpy.data.objects.remove(do, do_unlink=True)
            for o, h in orig_hide.items():
                o.hide_render = h


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render-only", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    if not args.render_only:
        run_audit()
    if not args.audit_only:
        render_views(only_filter=set(args.only) if args.only else None)


if __name__ == "__main__":
    main()
