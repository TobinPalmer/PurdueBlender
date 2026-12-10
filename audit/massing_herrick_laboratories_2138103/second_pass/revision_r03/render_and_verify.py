#!/usr/bin/env python3
"""
Verifier-parity forensic audit + Cycles Metal GPU render suite for R146
Herrick Laboratories / Herrick Acoustics (massing_herrick_laboratories_2138103, revision_r03).

Includes EVERY high-precision verifier gate + review_r01 forensic raycast parity:
  1. True AABB-sweep 2D-clipped same-facing coplanar SAT (4 mm & 6 mm, dot>=0.994, area>=0.1 cm^2)
  2. Centroid-referenced inverted closed shells, non-manifold edges, smooth >65-deg edges
  3. True Component-Graph BFS floating check (>18 mm from ground/slab Z <= 0.12 m)
  4. Direct Interior-to-Sky Leak Raycast Audit (F2 Hay-Hood east/west/center + dormers + F1 rooms -> MUST BE 0!)
  5. East Vestibule Connectivity Raycast Audit (West portal into East Wing > 4.0 m open!)
  6. Portable packed RGBA paths (0 /Users/ or /tmp/ in img.packed_files[0].filepath)
  7. Shader hygiene (0 TEX_WAVE wood, 0 Object-coord TexBrick, 0 flat 2-node shaders,
     0 camera/glossy-visible AREA lights, 0 stray cameras/fonts/curves/libs/unparented objects)
  8. 30-view Cycles Metal GPU render suite (11 exterior + 17 interior + 2 architectural cutaways)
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
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 2D CONVEX POLYGON CLIPPING (Sutherland-Hodgman) FOR TRUE COPLANAR SAT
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


def run_forensic_audit():
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r03",
        "blend_path": ASSET_PATH,
        "sha256": sha256_file(ASSET_PATH),
        "scene_name": scene.name,
        "collection_ok": coll is not None,
        "root_ok": root is not None and tuple(root.location) == (0.0, 0.0, 0.0) and tuple(root.scale) == (1.0, 1.0, 1.0),
    }

    all_objs = list(bpy.data.objects)
    mesh_objs = [o for o in all_objs if o.type == "MESH"]
    light_objs = [o for o in all_objs if o.type == "LIGHT"]
    stray_cams = [o.name for o in all_objs if o.type == "CAMERA"]
    stray_curves_fonts = [o.name for o in all_objs if o.type in ("CURVE", "FONT")]
    unparented = [o.name for o in all_objs if o != root and o.parent != root]
    visible_area_lights = [
        o.name for o in light_objs
        if o.data.type == "AREA" and (o.visible_camera or o.visible_glossy)
    ]

    unpacked_imgs = []
    bad_img_paths = []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        if not img.packed_file:
            unpacked_imgs.append(img.name)
        pf_path = img.packed_files[0].filepath if img.packed_files else img.filepath
        if any(bad in pf_path for bad in ("/Users/", "/tmp/", "C:\\", "/var/")):
            bad_img_paths.append((img.name, pf_path))

    tex_wave_wood = []
    obj_tex_brick = []
    flat_2node_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node_mats.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut", "timber")):
                tex_wave_wood.append(m.name)
            if n.type == "TEX_BRICK":
                for inp in n.inputs:
                    for lk in inp.links:
                        if lk.from_socket.name == "Object":
                            obj_tex_brick.append(m.name)

    non_manifold_edges = 0
    smooth_gt65_edges = 0
    inverted_shells = []
    min_pt = [1e9, 1e9, 1e9]
    max_pt = [-1e9, -1e9, -1e9]
    total_polys = 0
    all_faces = []
    islands = []

    # Build combined BVHTree of ALL geometry for raycast leak & vestibule connectivity tests!
    bvh_verts = []
    bvh_polys = []
    bvh_poly_mat = []
    bvh_poly_obj = []
    v_off = 0

    for oi, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(mw)
        bm.normal_update()
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        mats = [m.name if m else "" for m in obj.data.materials]
        total_polys += len(bm.faces)
        for v in bm.verts:
            co = v.co
            bvh_verts.append(co.copy())
            if co.x < min_pt[0]: min_pt[0] = co.x
            if co.y < min_pt[1]: min_pt[1] = co.y
            if co.z < min_pt[2]: min_pt[2] = co.z
            if co.x > max_pt[0]: max_pt[0] = co.x
            if co.y > max_pt[1]: max_pt[1] = co.y
            if co.z > max_pt[2]: max_pt[2] = co.z

        for f in bm.faces:
            bvh_polys.append(tuple(v.index + v_off for v in f.verts))
            mname = mats[f.material_index] if 0 <= f.material_index < len(mats) else ""
            bvh_poly_mat.append(mname)
            bvh_poly_obj.append(obj.name)
        v_off += len(bm.verts)

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1
            elif len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                ang = e.calc_face_angle(0.0)
                if math.degrees(ang) > 65.0:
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
            while q:
                cf = q.popleft()
                isl_faces.append(cf)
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
                    inverted_shells.append((obj.name, isl_idx, vol6 / 6.0))
            vlist = list(isl_verts)
            vmap = {v.index: idx for idx, v in enumerate(vlist)}
            vcoords = [v.co.copy() for v in vlist]
            tris = []
            fcents = []
            for ff in isl_faces:
                fv = [vmap[v.index] for v in ff.verts]
                fcents.append(ff.calc_center_median().copy())
                for k in range(1, len(fv) - 1):
                    tris.append((fv[0], fv[k], fv[k + 1]))
            ibvh = BVHTree.FromPolygons(vcoords, tris)
            samples = vcoords[:64] + fcents[:32]
            bmin = Vector((min(p.x for p in vcoords), min(p.y for p in vcoords), min(p.z for p in vcoords)))
            bmax = Vector((max(p.x for p in vcoords), max(p.y for p in vcoords), max(p.z for p in vcoords)))
            islands.append((obj.name, isl_idx, bmin, bmax, len(vlist), ibvh, samples))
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
            all_faces.append((oi, obj.name, f.index, n, d, pts,
                              (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))))
        bm.free()

    # -----------------------------------------------------------------------
    # 1. DIRECT INTERIOR-TO-SKY LEAK RAYCAST AUDIT (review_r01 F01 parity!)
    # -----------------------------------------------------------------------
    bvh_all = BVHTree.FromPolygons(bvh_verts, bvh_polys, all_triangles=False)
    # Generate 64 dense upper-hemisphere directions (elevations 8 deg .. 88 deg)
    hemi_dirs = []
    for ei in range(8):
        elev = math.radians(8.0 + ei * 11.0)
        for ai in range(16):
            az = math.radians(ai * 22.5)
            hemi_dirs.append(Vector((math.cos(elev) * math.cos(az), math.cos(elev) * math.sin(az), math.sin(elev))).normalized())

    sky_probes = {
        "f2_hayloft_lounge_center": Vector((-613.8, -488.0, 5.4)),
        "f2_hayloft_lounge_east_gap": Vector((-610.6, -486.0, 5.8)),
        "f2_hayloft_lounge_west_gap": Vector((-617.0, -486.0, 5.8)),
        "f2_west_hall": Vector((-624.5, -493.0, 5.5)),
        "f2_east_hall": Vector((-604.5, -493.0, 5.5)),
        "f2_south_hall": Vector((-613.8, -508.0, 5.5)),
        "f1_lobby": Vector((-614.2, -488.5, 1.8)),
        "f1_reverb_chamber": Vector((-618.0, -530.5, 2.5)),
    }
    sky_leaks = {}
    total_sky_leaks = 0
    for pname, orig in sky_probes.items():
        leaks = 0
        for d in hemi_dirs:
            loc, norm, idx, dist = bvh_all.ray_cast(orig, d, 50.0)
            if idx is None:
                leaks += 1
        sky_leaks[pname] = leaks
        total_sky_leaks += leaks

    # -----------------------------------------------------------------------
    # 2. EAST VESTIBULE CONNECTIVITY RAYCAST AUDIT (review_r01 F04 parity!)
    # -----------------------------------------------------------------------
    ev_orig = Vector((-575.4, -479.6, 1.5))
    ev_rays = {}
    for rname, rdir in [("west_to_wing", Vector((-1, 0, 0))), ("south_out", Vector((0, -1, 0))), ("east_window", Vector((1, 0, 0)))]:
        loc, norm, idx, dist = bvh_all.ray_cast(ev_orig, rdir, 30.0)
        ev_rays[rname] = {
            "hit_dist": round(dist, 3) if idx is not None else None,
            "hit_mat": bvh_poly_mat[idx] if idx is not None else None,
            "hit_obj": bvh_poly_obj[idx] if idx is not None else None,
        }

    # -----------------------------------------------------------------------
    # 3. EXACT SURFACE-TO-SURFACE BVH COMPONENT-GRAPH BFS FLOATING (18 & 25 mm)
    # -----------------------------------------------------------------------
    def _touch_exact(ia, ib, tol):
        bvh_a, samp_a = islands[ia][5], islands[ia][6]
        bvh_b, samp_b = islands[ib][5], islands[ib][6]
        if bvh_a.overlap(bvh_b):
            return True
        for p in samp_a:
            _, _, _, d = bvh_b.find_nearest(p, tol)
            if d is not None and d <= tol:
                return True
        for p in samp_b:
            _, _, _, d = bvh_a.find_nearest(p, tol)
            if d is not None and d <= tol:
                return True
        return False

    n_isl = len(islands)
    order_isl = sorted(range(n_isl), key=lambda i: islands[i][2].x)

    def _run_exact_bfs(tol):
        adj = [[] for _ in range(n_isl)]
        for pos, i in enumerate(order_isl):
            bmin_i, bmax_i = islands[i][2], islands[i][3]
            for pos2 in range(pos + 1, n_isl):
                j = order_isl[pos2]
                bmin_j, bmax_j = islands[j][2], islands[j][3]
                if bmin_j.x > bmax_i.x + tol:
                    break
                if (bmin_i.y <= bmax_j.y + tol and bmax_i.y >= bmin_j.y - tol and
                    bmin_i.z <= bmax_j.z + tol and bmax_i.z >= bmin_j.z - tol):
                    if _touch_exact(i, j, tol):
                        adj[i].append(j)
                        adj[j].append(i)
        grounded = [False] * n_isl
        bfs_q = deque()
        for i in range(n_isl):
            if islands[i][2].z <= 0.12:
                grounded[i] = True
                bfs_q.append(i)
        while bfs_q:
            u = bfs_q.popleft()
            for v in adj[u]:
                if not grounded[v]:
                    grounded[v] = True
                    bfs_q.append(v)
        return [
            {"obj": islands[i][0], "island": islands[i][1],
             "z_min": round(islands[i][2].z, 4),
             "center": [round(0.5 * (islands[i][2][k] + islands[i][3][k]), 3) for k in range(3)]}
            for i in range(n_isl) if not grounded[i]
        ]

    floating_islands = _run_exact_bfs(0.018)
    floating_islands_25 = _run_exact_bfs(0.025)

    # -----------------------------------------------------------------------
    # 4. TRUE AABB-SWEEP EXACT 2D-CLIPPED SAME-FACING COPLANAR SAT (4 & 6 mm)
    # -----------------------------------------------------------------------
    SAT_TOL_MAX = 0.0061
    MIN_OVERLAP_M2 = 1e-5
    order_f = sorted(range(len(all_faces)), key=lambda idx: all_faces[idx][6][0])
    sat_hits_4mm = []
    sat_hits_6mm = []

    for pos, i in enumerate(order_f):
        oi_i, name_i, fi_i, ni, di, pts_i, bmin_i, bmax_i = all_faces[i]
        for pos2 in range(pos + 1, len(order_f)):
            j = order_f[pos2]
            oi_j, name_j, fi_j, nj, dj, pts_j, bmin_j, bmax_j = all_faces[j]
            if bmin_j[0] > bmax_i[0] + SAT_TOL_MAX:
                break
            if (bmin_i[1] > bmax_j[1] + SAT_TOL_MAX or bmax_i[1] < bmin_j[1] - SAT_TOL_MAX or
                bmin_i[2] > bmax_j[2] + SAT_TOL_MAX or bmax_i[2] < bmin_j[2] - SAT_TOL_MAX):
                continue
            if ni.dot(nj) < 0.994:
                continue
            c_j = sum(pts_j, Vector((0, 0, 0))) / len(pts_j)
            pdist = abs(ni.dot(c_j) - di)
            if pdist > 0.006:
                continue
            ref = Vector((0, 0, 1)) if abs(ni.z) < 0.9 else Vector((1, 0, 0))
            u_ax = ref.cross(ni).normalized()
            v_ax = ni.cross(u_ax).normalized()
            orig = pts_i[0]
            p2_i = _ensure_ccw_2d([((p - orig).dot(u_ax), (p - orig).dot(v_ax)) for p in pts_i])
            p2_j = _ensure_ccw_2d([((p - orig).dot(u_ax), (p - orig).dot(v_ax)) for p in pts_j])
            clipped = _clip_poly_2d(p2_i, p2_j)
            area = _poly_area_2d(clipped)
            if area >= MIN_OVERLAP_M2:
                rec = {
                    "obj_a": name_i, "obj_b": name_j,
                    "dist_mm": round(pdist * 1000.0, 3),
                    "area_cm2": round(area * 1e4, 2),
                    "center": [round(c_j.x, 3), round(c_j.y, 3), round(c_j.z, 3)],
                    "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                }
                sat_hits_6mm.append(rec)
                if pdist <= 0.004:
                    sat_hits_4mm.append(rec)

    report.update({
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "total_polys": total_polys,
        "material_count": len(bpy.data.materials),
        "image_count": len([i for i in bpy.data.images if i.name != "Render Result"]),
        "bounds_world": {
            "x": [round(min_pt[0], 4), round(max_pt[0], 4)],
            "y": [round(min_pt[1], 4), round(max_pt[1], 4)],
            "z": [round(min_pt[2], 4), round(max_pt[2], 4)],
        },
        "z_ge_0_ok": min_pt[2] >= -1e-6,
        "stray_cameras": stray_cams,
        "stray_curves_fonts": stray_curves_fonts,
        "unparented_objects": unparented,
        "visible_area_lights": visible_area_lights,
        "unpacked_images": unpacked_imgs,
        "bad_image_paths": bad_img_paths,
        "tex_wave_wood": tex_wave_wood,
        "obj_tex_brick": obj_tex_brick,
        "flat_2node_mats": flat_2node_mats,
        "non_manifold_edges": non_manifold_edges,
        "smooth_gt65_edges": smooth_gt65_edges,
        "inverted_shells_count": len(inverted_shells),
        "inverted_shells_sample": inverted_shells[:10],
        "island_count": n_isl,
        "bfs_floating_exact_18mm_count": len(floating_islands),
        "bfs_floating_exact_25mm_count": len(floating_islands_25),
        "bfs_floating_sample": floating_islands[:20],
        "sat_aabb_2d_4mm_count": len(sat_hits_4mm),
        "sat_aabb_2d_6mm_count": len(sat_hits_6mm),
        "sat_aabb_2d_6mm_sample": sat_hits_6mm[:25],
        "sky_leaks_total": total_sky_leaks,
        "sky_leaks_by_probe": sky_leaks,
        "east_vestibule_rays": ev_rays,
    })

    out_json = os.path.join(OUT_DIR, "audit_report.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)

    print("=== R146 REVISION_R03 FORENSIC AUDIT SUMMARY ===")
    print(f"SHA256: {report['sha256']}")
    print(f"Bounds: X={report['bounds_world']['x']} Y={report['bounds_world']['y']} Z={report['bounds_world']['z']} (Z>=0: {report['z_ge_0_ok']})")
    print(f"Meshes={report['mesh_count']} Lights={report['light_count']} Polys={report['total_polys']} Mats={report['material_count']} Imgs={report['image_count']}")
    print(f"Stray cams={len(stray_cams)} curves/fonts={len(stray_curves_fonts)} unparented={len(unparented)} vis_area_lights={len(visible_area_lights)}")
    print(f"Unpacked imgs={len(unpacked_imgs)} bad_img_paths={len(bad_img_paths)} flat_mats={len(flat_2node_mats)} tex_wave_wood={len(tex_wave_wood)}")
    print(f"Non-manifold={non_manifold_edges} Smooth>65={smooth_gt65_edges} Inverted={len(inverted_shells)}")
    print(f"EXACT Surface-to-Surface BVH BFS Floating: >18mm={len(floating_islands)} | >25mm={len(floating_islands_25)} / {n_isl} islands")
    print(f"AABB-Sweep 2D-Clipped SAT: 4mm={len(sat_hits_4mm)} | 6mm={len(sat_hits_6mm)}")
    print(f"Direct Sky Leaks (64-ray x 8 probes)={total_sky_leaks} -> {sky_leaks}")
    print(f"East Vestibule Rays={ev_rays}")
    if floating_islands:
        print("FLOATING SAMPLE:", json.dumps(floating_islands[:10], indent=2))
    if sat_hits_6mm:
        print("SAT 6mm SAMPLE:", json.dumps(sat_hits_6mm[:20], indent=2))
    return report


# ---------------------------------------------------------------------------
# CYCLES METAL GPU RENDER SUITE (EXTERIOR + INTERIOR + CUTAWAYS)
# ---------------------------------------------------------------------------
def configure_cycles_metal(scene, samples=32, res_x=1280, res_y=800):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.05


def setup_render_environment(scene):
    world = bpy.data.worlds.new("R146_Verify_Sky")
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
    sky.sun_rotation = math.radians(150.0)
    bg.inputs["Strength"].default_value = 0.22
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    rc = bpy.data.collections.new("_Render_Only_Rig")
    scene.collection.children.link(rc)
    gm = bpy.data.materials.new("_Render_Ground")
    gm.use_nodes = True
    bs = gm.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.09, 0.16, 0.07, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    mesh = bpy.data.meshes.new("_Render_Ground_Mesh")
    mesh.from_pydata([(-820, -680, -0.015), (-400, -680, -0.015), (-400, -320, -0.015), (-820, -320, -0.015)], [], [(0, 1, 2, 3)])
    mesh.materials.append(gm)
    go = bpy.data.objects.new("_Render_Ground", mesh)
    rc.objects.link(go)

    cm = bpy.data.materials.new("_Render_Plaza")
    cm.use_nodes = True
    cbs = cm.node_tree.nodes.get("Principled BSDF")
    cbs.inputs["Base Color"].default_value = (0.26, 0.25, 0.23, 1.0)
    cbs.inputs["Roughness"].default_value = 0.85
    pmesh = bpy.data.meshes.new("_Render_Plaza_Mesh")
    pmesh.from_pydata([(-662, -546, -0.006), (-564, -546, -0.006), (-564, -442, -0.006), (-662, -442, -0.006)], [], [(0, 1, 2, 3)])
    pmesh.materials.append(cm)
    po = bpy.data.objects.new("_Render_Plaza", pmesh)
    rc.objects.link(po)

    cam_d = bpy.data.cameras.new("_Render_Cam")
    cam = bpy.data.objects.new("_Render_Cam", cam_d)
    rc.objects.link(cam)
    scene.camera = cam
    return cam, rc


def aim_camera(cam, loc, target, lens=28.0, clip_start=0.05):
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = clip_start
    cam.data.clip_end = 1000.0
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_suite(scene, only_filter=None):
    cam, rc = setup_render_environment(scene)
    configure_cycles_metal(scene, samples=24, res_x=1280, res_y=800)

    views = [
        # --- EXTERIOR VIEWS (11) ---
        ("ext_01_north_courtyard_hero", (-614.2, -424.0, 7.5), (-614.2, -490.0, 5.2), 30.0, 0.05),
        ("ext_02_portico_hayhood_cupola", (-614.2, -464.5, 4.2), (-614.2, -486.0, 6.2), 34.0, 0.05),
        ("ext_02b_portico_arch_letters_closeup", (-614.2, -472.0, 3.6), (-614.0, -484.8, 5.0), 32.0, 0.05),
        ("ext_03_ne_courtyard_colonnade_east", (-622.5, -442.0, 3.6), (-593.0, -466.0, 4.0), 28.0, 0.05),
        ("ext_04_nw_courtyard_colonnade_west", (-606.0, -442.0, 3.6), (-635.0, -466.0, 3.8), 28.0, 0.05),
        ("ext_05_nw_elevated_aerial", (-690.0, -432.0, 26.0), (-616.0, -496.0, 4.5), 32.0, 0.05),
        ("ext_06_west_elevation_10bays", (-688.0, -478.0, 6.5), (-646.0, -478.0, 3.2), 28.0, 0.05),
        ("ext_07_sw_south_reverb_skylight", (-666.0, -564.0, 14.0), (-618.0, -514.0, 4.5), 30.0, 0.05),
        ("ext_08_se_south_plaque_reverb", (-582.0, -552.0, 8.5), (-610.0, -514.0, 4.2), 30.0, 0.05),
        ("ext_09_east_vestibule_rtus", (-542.0, -478.0, 10.5), (-586.0, -474.0, 4.2), 28.0, 0.05),
        ("ext_10_top_down_roof_plan", (-613.5, -494.0, 138.0), (-613.5, -494.0, 4.0), 42.0, 0.05),

        # --- INTERIOR VIEWS (18) ---
        ("int_01_f1_lobby_crest_desk", (-614.2, -485.6, 1.65), (-614.2, -492.4, 1.60), 22.0, 0.08),
        ("int_02_f1_lobby_lounge_stair", (-608.6, -486.0, 1.65), (-617.8, -493.5, 1.50), 21.0, 0.08),
        ("int_03_f1_conference_room", (-606.8, -491.2, 1.65), (-602.2, -496.5, 1.35), 21.0, 0.08),
        ("int_04_f1_west_faculty_office", (-622.2, -486.2, 1.65), (-627.5, -490.8, 1.20), 22.0, 0.08),
        ("int_05_f1_ada_restroom", (-608.55, -500.35, 1.46), (-607.15, -503.30, 0.96), 20.0, 0.12),
        ("int_05b_f1_ada_vanity", (-609.30, -502.35, 1.46), (-611.20, -499.85, 1.15), 22.0, 0.12),
        ("int_06_f1_west_psychrometric_lab", (-634.4, -470.5, 2.15), (-645.2, -461.2, 1.85), 21.0, 0.12),
        ("int_07_f1_west_calorimeter_gantry", (-635.2, -477.5, 2.20), (-645.5, -483.0, 1.60), 21.0, 0.12),
        ("int_08_f1_east_anechoic_wedge_chamber", (-586.6, -466.5, 1.75), (-592.2, -460.5, 1.45), 19.0, 0.12),
        ("int_09_f1_east_control_room_window", (-589.8, -472.6, 1.65), (-589.9, -464.0, 1.55), 21.0, 0.12),
        ("int_10_f1_east_vibration_lab", (-578.8, -475.2, 2.00), (-588.5, -482.5, 1.35), 21.0, 0.12),
        ("int_11_f1_sw_skylit_machine_shop", (-622.6, -514.8, 1.85), (-627.2, -507.2, 1.60), 21.0, 0.12),
        ("int_12_f1_se_skylit_chiller_lab", (-597.4, -516.0, 1.85), (-602.2, -507.5, 1.65), 21.0, 0.12),
        ("int_13_f1_south_reverb_chamber", (-612.8, -526.2, 2.25), (-621.2, -532.5, 2.30), 20.0, 0.12),
        ("int_14_f2_hayloft_lounge_stair", (-611.2, -486.2, 5.45), (-617.5, -493.5, 5.10), 20.0, 0.12),
        ("int_14b_f2_hayhood_seal_probe", (-613.8, -491.5, 5.45), (-611.2, -485.2, 6.20), 22.0, 0.12),
        ("int_15_f2_hayloft_grad_offices", (-619.2, -493.0, 5.45), (-627.5, -490.5, 5.20), 20.0, 0.12),
        ("int_16_f1_central_corridor_vitrines", (-615.2, -501.0, 1.68), (-616.5, -516.0, 1.45), 21.0, 0.12),
    ]

    rendered = []
    for name, loc, tgt, lens, exp in views:
        if only_filter and only_filter not in name:
            continue
        scene.view_settings.exposure = exp
        if name == "ext_10_top_down_roof_plan":
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 152.0
            cam.location = Vector((-613.5, -494.3, 138.0))
            cam.rotation_euler = (0.0, 0.0, 0.0)
        else:
            aim_camera(cam, loc, tgt, lens=lens)
        out_path = os.path.join(OUT_DIR, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        rendered.append(name)

    # --- 2 UNCROPPED ARCHITECTURAL CUTAWAY PLAN VIEWS (Floor 1 & Floor 2) ---
    if not only_filter or "cut" in only_filter:
        cut_specs = [
            ("cut_01_floor1_complex", 2.85, (-613.5, -494.3, 80.0), 152.0),
            ("cut_02_floor2_hayloft", 6.25, (-614.2, -504.5, 55.0), 76.0),
        ]
        mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_Render")]
        for cname, cut_z, cloc, oscale in cut_specs:
            if only_filter and only_filter not in cname:
                continue
            saved_vis = {}
            temp_slices = []
            for o in mesh_objs:
                saved_vis[o.name] = o.hide_render
                o.hide_render = True
                me = o.data.copy()
                bm = bmesh.new()
                bm.from_mesh(me)
                bm.transform(o.matrix_world)
                geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut_z), plane_no=(0, 0, 1), clear_outer=True)
                if "floor2" in cname:
                    geom2 = list(bm.verts) + list(bm.edges) + list(bm.faces)
                    bmesh.ops.bisect_plane(bm, geom=geom2, plane_co=(0, 0, 3.60), plane_no=(0, 0, -1), clear_outer=True)
                bm.to_mesh(me)
                bm.free()
                so = bpy.data.objects.new(f"_Slice_{o.name}", me)
                rc.objects.link(so)
                temp_slices.append(so)

            scene.view_settings.exposure = 0.05
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = oscale
            cam.location = Vector(cloc)
            cam.rotation_euler = (0.0, 0.0, 0.0)
            scene.render.filepath = os.path.join(OUT_DIR, f"{cname}.png")
            bpy.ops.render.render(write_still=True)
            rendered.append(cname)

            for so in temp_slices:
                bpy.data.objects.remove(so, do_unlink=True)
            for o in mesh_objs:
                o.hide_render = saved_vis[o.name]

    print(f"R146_R03_RENDERS_COMPLETE: {len(rendered)} views -> {OUT_DIR}")
    return rendered


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render-only", action="store_true")
    ap.add_argument("--filter", type=str, default=None)
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    if not args.render_only:
        run_forensic_audit()
    if not args.audit_only:
        render_suite(bpy.context.scene, only_filter=args.filter)


if __name__ == "__main__":
    main()
