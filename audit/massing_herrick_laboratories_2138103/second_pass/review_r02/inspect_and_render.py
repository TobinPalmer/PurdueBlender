#!/usr/bin/env python3
"""
Independent Forensic Audit & 1:1 Verification Cycles Probes — review_r02
Building: R146 Herrick Laboratories / Herrick Acoustics (massing_herrick_laboratories_2138103)
Review:   review_r02 (Verifier #2 — Independent Gemini Visual & Forensic Reviewer)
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

ASSET_ID = "massing_herrick_laboratories_2138103"
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
REVIEW_DIR = os.path.dirname(os.path.abspath(__file__))
RENDERS_DIR = os.path.join(REVIEW_DIR, "renders")
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 2D Sutherland-Hodgman Convex Polygon Clipping for True Coplanar SAT
# ---------------------------------------------------------------------------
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
    """Exact symmetric surface-to-surface proximity check using per-island BVHTrees."""
    # Check BVH overlap first (exact intersection)
    if isl_a["bvh"].overlap(isl_b["bvh"]):
        return True
    # Sample vertices + face centroids of A against B's BVH, and B against A's BVH
    for pt in isl_a["samples"]:
        loc, _, _, dist = isl_b["bvh"].find_nearest(pt, tol)
        if loc is not None and dist <= tol:
            return True
    for pt in isl_b["samples"]:
        loc, _, _, dist = isl_a["bvh"].find_nearest(pt, tol)
        if loc is not None and dist <= tol:
            return True
    return False


def run_forensic_audit():
    scene = bpy.context.scene
    coll_name = f"Asset_{ASSET_ID}"
    root_name = f"AssetRoot_{ASSET_ID}"
    coll = bpy.data.collections.get(coll_name)
    root = bpy.data.objects.get(root_name)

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

    # Packed RGBA portability audit (BOTH img.filepath and ALL packed_files[*].filepath)
    unpacked_images = []
    bad_image_paths = []
    image_count = 0
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        image_count += 1
        if not img.packed_file:
            unpacked_images.append(img.name)
        paths = [img.filepath] + [pf.filepath for pf in img.packed_files]
        for p in paths:
            if any(bad in p for bad in ("/Users/", "/tmp/", "/var/", "C:\\", "D:\\")):
                bad_image_paths.append({"image": img.name, "path": p})

    # Material / shader audit
    flat_2node_mats = []
    tex_wave_wood = []
    obj_tex_brick = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node_mats.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "timber", "plank")):
                tex_wave_wood.append(m.name)
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    for lk in inp.links:
                        if lk.from_socket.name == "Object":
                            obj_tex_brick.append(m.name)

    # Collect geometry, topology, islands, AABB-sweep SAT, and diagnostic probes
    non_manifold_edges = 0
    smooth_gt65_edges = 0
    inverted_shells = []
    total_polys = 0
    min_pt = [1e9, 1e9, 1e9]
    max_pt = [-1e9, -1e9, -1e9]

    all_faces = []
    islands = []
    west_pipe_islands = []

    for oi, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        bm.normal_update()
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        mats = [ms.material.name if ms.material else "None" for ms in obj.material_slots]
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
                    inverted_shells.append({
                        "obj": obj.name, "island": isl_idx, "vol": round(vol6 / 6.0, 6), "mats": sorted(isl_mats)
                    })

            # Build per-island BVHTree & sample points for exact surface-to-surface BFS!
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
            ibvh = BVHTree.FromPolygons(vcoords, tris)
            # Keep sample count fast while covering corners + face centers
            samples = vcoords[:64] + face_cents[:32]
            bmin = Vector((min(p.x for p in vcoords), min(p.y for p in vcoords), min(p.z for p in vcoords)))
            bmax = Vector((max(p.x for p in vcoords), max(p.y for p in vcoords), max(p.z for p in vcoords)))
            islands.append({
                "obj": obj.name, "island": isl_idx, "bmin": bmin, "bmax": bmax,
                "verts": len(vlist), "mats": sorted(isl_mats), "bvh": ibvh, "samples": samples,
            })

            if (bmin.x > -652.0 and bmax.x < -632.0 and bmin.y > -490.0 and bmax.y < -452.0
                    and bmin.z > 3.5 and any("pipe" in m.lower() for m in isl_mats)):
                west_pipe_islands.append({
                    "obj": obj.name, "island": isl_idx, "mats": sorted(isl_mats),
                    "min": [round(bmin.x, 3), round(bmin.y, 3), round(bmin.z, 3)],
                    "max": [round(bmax.x, 3), round(bmax.y, 3), round(bmax.z, 3)],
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

    # True X-axis Sort-and-Sweep AABB Exact 2D-Clipped Same-Facing Coplanar SAT (4 mm & 6 mm)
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
                rec = {
                    "a": f"{fa[1]}#{fa[2]}({fa[8]})",
                    "b": f"{fb[1]}#{fb[2]}({fb[8]})",
                    "dist_mm": round(d_eff * 1000.0, 3),
                    "area_cm2": round(area * 1e4, 2),
                    "loc": [round(cent_a.x, 2), round(cent_a.y, 2), round(cent_a.z, 2)],
                }
                sat_6mm.append(rec)
                if d_eff <= 0.004:
                    sat_4mm.append(rec)

    # Exact Surface-to-Surface BVH Component-Graph BFS Floating Check (>18 mm & >25 mm)
    n_isl = len(islands)
    isl_order = sorted(range(n_isl), key=lambda i: islands[i]["bmin"].x)

    def run_bfs(tol, exact_bvh=True):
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
                    if not exact_bvh or _islands_touch_exact(a, b, tol):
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
                floats.append({
                    "obj": isl["obj"], "island": isl["island"], "verts": isl["verts"], "mats": isl["mats"],
                    "min": [round(isl["bmin"].x, 3), round(isl["bmin"].y, 3), round(isl["bmin"].z, 3)],
                    "max": [round(isl["bmax"].x, 3), round(isl["bmax"].y, 3), round(isl["bmax"].z, 3)],
                })
        return floats

    aabb_float_18 = run_bfs(0.018, exact_bvh=False)
    bvh_float_18 = run_bfs(0.018, exact_bvh=True)
    bvh_float_25 = run_bfs(0.025, exact_bvh=True)

    # Combined world BVHTree for 12-room dense sky-leak raycast & East Vestibule connectivity
    verts_all = []
    polys_all = []
    poly_meta = []
    v_off = 0
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [ms.material.name if ms.material else "None" for ms in obj.material_slots]
        for v in me.vertices:
            verts_all.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            if len(p.vertices) == 3:
                polys_all.append((p.vertices[0] + v_off, p.vertices[1] + v_off, p.vertices[2] + v_off))
                poly_meta.append((obj.name, mname))
            elif len(p.vertices) > 3:
                for k in range(1, len(p.vertices) - 1):
                    polys_all.append((p.vertices[0] + v_off, p.vertices[k] + v_off, p.vertices[k + 1] + v_off))
                    poly_meta.append((obj.name, mname))
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts_all, polys_all)

    sky_probe_pts = {
        "f1_lobby": Vector((-614.2, -488.5, 1.8)),
        "f1_central_corridor": Vector((-614.2, -508.0, 1.8)),
        "f1_conference": Vector((-603.5, -495.0, 1.8)),
        "f1_west_office": Vector((-625.5, -489.0, 1.8)),
        "f1_ada_restroom": Vector((-608.5, -502.0, 1.6)),
        "f1_west_psychro_lab": Vector((-642.0, -468.0, 2.0)),
        "f1_east_vibration_lab": Vector((-584.0, -480.0, 2.0)),
        "f1_reverb_chamber": Vector((-618.0, -530.0, 2.5)),
        "f2_hayloft_lounge_center": Vector((-614.2, -490.0, 5.4)),
        "f2_hayloft_lounge_east_gap": Vector((-611.2, -486.2, 5.45)),
        "f2_hayloft_lounge_west_gap": Vector((-617.0, -486.2, 5.45)),
        "f2_hayloft_grad_west": Vector((-623.0, -493.0, 5.4)),
        "f2_hayloft_south_loft": Vector((-614.2, -512.0, 5.4)),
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
        hits_sky = []
        for d in ray_dirs:
            loc, _, _, _ = bvh.ray_cast(pt, d, 50.0)
            if loc is None:
                hits_sky.append([round(d.x, 3), round(d.y, 3), round(d.z, 3)])
        if hits_sky:
            sky_leaks[rname] = {"count": len(hits_sky), "sample_dirs": hits_sky[:6]}

    # East Vestibule connectivity check (center X=-575.5, Y=-479.6, Z=1.5)
    east_vest_pt = Vector((-575.5, -479.6, 1.5))
    east_vest_rays = {}
    for dname, dvec in [("west_to_wing", Vector((-1, 0, 0))), ("east_window", Vector((1, 0, 0))),
                        ("north_wall", Vector((0, 1, 0))), ("south_storefront", Vector((0, -1, 0)))]:
        loc, _, idx, dist = bvh.ray_cast(east_vest_pt, dvec, 30.0)
        east_vest_rays[dname] = {
            "dist": round(dist, 3), "obj": poly_meta[idx][0], "mat": poly_meta[idx][1]
        } if loc else None

    report = {
        "asset_id": ASSET_ID,
        "asset_path": ASSET_PATH,
        "asset_sha256": sha256_file(ASSET_PATH),
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collection_ok": coll is not None and len(bpy.data.collections) == 1,
        "collections": [c.name for c in bpy.data.collections],
        "root_ok": (root is not None and tuple(root.location) == (0.0, 0.0, 0.0)
                    and tuple(root.rotation_euler) == (0.0, 0.0, 0.0)
                    and tuple(root.scale) == (1.0, 1.0, 1.0)),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_polys": total_polys,
        "material_count": len(bpy.data.materials),
        "image_count": image_count,
        "bounds_world": {
            "x": [round(min_pt[0], 4), round(max_pt[0], 4)],
            "y": [round(min_pt[1], 4), round(max_pt[1], 4)],
            "z": [round(min_pt[2], 4), round(max_pt[2], 4)],
        },
        "z_ge_0_ok": min_pt[2] >= -1e-6,
        "stray_cameras": stray_cameras,
        "stray_curves_fonts": stray_curves_fonts,
        "unparented_objects": unparented_objects,
        "visible_area_lights": visible_area_lights,
        "unpacked_images": unpacked_images,
        "bad_image_paths": bad_image_paths,
        "flat_2node_mats": flat_2node_mats,
        "tex_wave_wood": tex_wave_wood,
        "obj_tex_brick": obj_tex_brick,
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "inverted_shells_count": len(inverted_shells),
        "inverted_shells_sample": inverted_shells[:10],
        "island_count": n_isl,
        "aabb_bfs_floating_18mm_count": len(aabb_float_18),
        "bvh_bfs_floating_18mm_count": len(bvh_float_18),
        "bvh_bfs_floating_18mm_sample": bvh_float_18[:15],
        "bvh_bfs_floating_25mm_count": len(bvh_float_25),
        "bvh_bfs_floating_25mm_sample": bvh_float_25[:15],
        "sat_aabb_2d_4mm_count": len(sat_4mm),
        "sat_aabb_2d_6mm_count": len(sat_6mm),
        "sat_aabb_2d_6mm_sample": sat_6mm[:15],
        "sky_leaks": sky_leaks,
        "east_vestibule_rays": east_vest_rays,
        "west_pipe_islands": west_pipe_islands[:15],
    }

    os.makedirs(REVIEW_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"INDEPENDENT_R02_AUDIT_WRITTEN: {REPORT_PATH}")
    print(json.dumps({k: v for k, v in report.items() if k not in ("west_pipe_islands",)}, indent=2))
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

    scene.cycles.samples = 28
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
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

    world = bpy.data.worlds.new("_Verifier_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(32.0)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    rc = bpy.data.collections.new("_Verifier_Rig")
    scene.collection.children.link(rc)
    gm = bpy.data.materials.new("_Verifier_GroundMat")
    gm.use_nodes = True
    gbs = gm.node_tree.nodes.get("Principled BSDF")
    gbs.inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
    gbs.inputs["Roughness"].default_value = 0.90
    gmesh = bpy.data.meshes.new("_Verifier_GroundMesh")
    gmesh.from_pydata([(-800, -680, -0.012), (-420, -680, -0.012), (-420, -320, -0.012), (-800, -320, -0.012)], [], [(0, 1, 2, 3)])
    gmesh.materials.append(gm)
    go = bpy.data.objects.new("_Verifier_Ground", gmesh)
    rc.objects.link(go)

    cam_d = bpy.data.cameras.new("_Verifier_Cam")
    cam = bpy.data.objects.new("_Verifier_Cam", cam_d)
    rc.objects.link(cam)
    scene.camera = cam
    return cam


def aim_camera(cam, loc, target, lens=28.0):
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 1000.0
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def render_probes():
    os.makedirs(RENDERS_DIR, exist_ok=True)
    scene = bpy.context.scene
    cam = setup_render_scene(scene)

    probes = [
        # 1. Exact 1:1 re-shoot of r01 probe_01: North portico arch, letters, shrubs, brick & paired flanking windows
        ("probe_r02_01_portico_hayhood_arch_letters", (-616.5, -468.5, 4.8), (-618.0, -485.0, 5.4), 32.0, 0.05),
        # 2. Exact 1:1 re-shoot of r01 probe_02: F2 Hay-Loft East hay-hood/gambrel roof junction seal & capped office ceiling
        ("probe_r02_02_f2_hayloft_sealed_corner", (-613.0, -488.5, 5.45), (-607.5, -487.5, 6.25), 20.0, 0.15),
        # 3. Exact 1:1 re-shoot of r01 probe_03: F1 Central Corridor vitrines, fine terrazzo & framed walnut ADA Restroom doors
        ("probe_r02_03_f1_corridor_restroom_doors", (-614.2, -497.5, 1.65), (-610.0, -504.0, 1.35), 20.0, 0.12),
        # 4. Exact 1:1 re-shoot of r01 probe_04: SW Machine Shop Bridgeport mill, engine lathe, red tool chests, shop lights & white skylight shaft
        ("probe_r02_04_sw_shop_mill_lathe_skylight", (-624.0, -503.0, 1.75), (-629.5, -511.5, 1.45), 20.0, 0.15),
        # 5. Independent SE close-up of East Vestibule (V24..V27) verifying glazed South storefront entrance & East Wing connection
        ("probe_r02_05_east_vestibule_open_door", (-567.5, -491.5, 3.2), (-575.5, -480.5, 1.8), 32.0, 0.05),
        # 6. Exact 1:1 re-shoot of r01 probe_06: South Reverberation Chamber troweled concrete floor, 12-face dodecahedron & strap-hinged vault door
        ("probe_r02_06_reverb_dodecahedron_vault", (-614.5, -527.5, 1.85), (-622.0, -533.0, 1.55), 21.0, 0.15),
    ]

    for pname, loc, tgt, lens, exp in probes:
        scene.view_settings.exposure = exp
        aim_camera(cam, loc, tgt, lens=lens)
        out_path = os.path.join(RENDERS_DIR, f"{pname}.png")
        scene.render.filepath = out_path
        try:
            bpy.ops.render.render(write_still=True)
        except RuntimeError as exc:
            print(f"GPU render failed for {pname} ({exc}), falling back to CPU 24 spp")
            scene.cycles.device = "CPU"
            scene.cycles.samples = 24
            bpy.ops.render.render(write_still=True)
        print(f"PROBE_RENDERED: {out_path}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render-only", action="store_true")
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    if not args.render_only:
        run_forensic_audit()
    if not args.audit_only:
        render_probes()


if __name__ == "__main__":
    main()
