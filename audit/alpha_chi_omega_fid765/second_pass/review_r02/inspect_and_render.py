#!/usr/bin/env python3
"""
Independent Visual Reviewer #2 (verifier-2) — R202 Alpha Chi Omega (alpha_chi_omega_fid765) review_r02
Read-only independent Blender 5.3.1 audit (parity with review_r01) + Cycles METAL GPU verification probes.
Never modifies any .blend or shared repository files.
"""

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
BLEND_PATH = os.path.join(REPO, "modular/buildings/alpha_chi_omega_fid765.blend")
EXPECTED_SHA = "409a6c9da2448c77ea2bb5dfbaf0f8b898a8e6233bbe082c901c22e386d98c23"
OUT_DIR = os.path.join(REPO, "audit/alpha_chi_omega_fid765/second_pass/review_r02")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)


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

    output = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, output = output, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw_2d(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def coplanar_overlap_area(t1, t2, max_dist):
    v0, v1, v2, n1, _, _ = t1
    u0, u1, u2, n2, _, _ = t2
    if n1.dot(n2) < 0.995:
        return 0.0
    if max(abs((u0 - v0).dot(n1)), abs((u1 - v0).dot(n1)), abs((u2 - v0).dot(n1))) > max_dist:
        return 0.0
    ax = v1 - v0
    if ax.length < 1e-8:
        return 0.0
    ex = ax.normalized()
    ey = n1.cross(ex).normalized()
    p1 = ensure_ccw_2d([(0.0, 0.0), ((v1 - v0).dot(ex), (v1 - v0).dot(ey)), ((v2 - v0).dot(ex), (v2 - v0).dot(ey))])
    p2 = ensure_ccw_2d([((u - v0).dot(ex), (u - v0).dot(ey)) for u in (u0, u1, u2)])
    return poly_area_2d(clip_poly_2d(p1, p2))


def run_sat_audit(mesh_objs):
    obj_data = {}
    for obj in mesh_objs:
        me = obj.data
        me.calc_loop_triangles()
        mw = obj.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        tris, tri_polys = [], []
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            cross = (v1 - v0).cross(v2 - v0)
            area2 = cross.length
            if area2 < 1e-10:
                continue
            n = cross / area2
            poly = me.polygons[lt.polygon_index]
            mi = poly.material_index
            mname = me.materials[mi].name if (0 <= mi < len(me.materials) and me.materials[mi]) else "NONE"
            tris.append((v0, v1, v2, n, mname, lt.polygon_index))
            tri_polys.append((lt.vertices[0], lt.vertices[1], lt.vertices[2]))
        bvh = BVHTree.FromPolygons(verts, tri_polys, all_triangles=True, epsilon=0.0065)
        obj_data[obj.name] = (tris, bvh)

    names = sorted(obj_data.keys())
    counts_4 = {"diff": 0, "cross": 0, "same": 0}
    counts_6 = {"diff": 0, "cross": 0, "same": 0}
    samples = []
    for i, n1 in enumerate(names):
        tris1, bvh1 = obj_data[n1]
        for j in range(i, len(names)):
            n2 = names[j]
            tris2, bvh2 = obj_data[n2]
            for idx1, idx2 in bvh1.overlap(bvh2):
                if i == j and idx1 >= idx2:
                    continue
                t1, t2 = tris1[idx1], tris2[idx2]
                if i == j and t1[5] == t2[5]:
                    continue
                area6 = coplanar_overlap_area(t1, t2, 0.006)
                if area6 > 1e-4:
                    cat = "diff" if i != j else ("cross" if t1[4] != t2[4] else "same")
                    counts_6[cat] += 1
                    if coplanar_overlap_area(t1, t2, 0.004) > 1e-4:
                        counts_4[cat] += 1
                    if len(samples) < 25:
                        c = (t1[0] + t1[1] + t1[2]) / 3.0
                        samples.append({
                            "cat": cat, "obj1": n1, "mat1": t1[4], "obj2": n2, "mat2": t2[4],
                            "area_m2": round(area6, 5), "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                        })
    return counts_4, counts_6, samples


def run_normals_audit(mesh_objs):
    closed_total = 0
    inverted_total = 0
    inverted_samples = []
    nm_total = 0
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        nm_total += sum(1 for e in bm.edges if not e.is_manifold)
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
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            edges_seen = {e for cf in comp for e in cf.edges}
            if not all(len(e.link_faces) == 2 for e in edges_seen):
                continue
            closed_total += 1
            pts = [v.co for cf in comp for v in cf.verts]
            centroid = sum(pts, Vector((0, 0, 0))) / max(len(pts), 1)
            vol = 0.0
            for cf in comp:
                vs = [v.co - centroid for v in cf.verts]
                for k in range(1, len(vs) - 1):
                    vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6.0
            if vol < -1e-7:
                inverted_total += 1
                if len(inverted_samples) < 20:
                    inverted_samples.append({
                        "obj": obj.name, "faces": len(comp), "vol": round(vol, 6),
                        "center": [round(centroid.x, 3), round(centroid.y, 3), round(centroid.z, 3)],
                    })
        bm.free()
    return closed_total, inverted_total, inverted_samples, nm_total


def run_floating_audit(mesh_objs):
    support_names = {
        "AXO_ExteriorShell", "AXO_ExteriorTrim", "AXO_MansardRoof",
        "AXO_PatioAndSite", "AXO_F1_Structure", "AXO_F2_Structure", "AXO_F3_Structure"
    }
    furn_names = {"AXO_F1_Furnishings", "AXO_F2_Furnishings", "AXO_F3_Furnishings"}
    all_verts, all_polys = [], []
    offset = 0
    for obj in mesh_objs:
        if obj.name in support_names:
            mw = obj.matrix_world
            vs = [mw @ v.co for v in obj.data.vertices]
            all_verts.extend(vs)
            for p in obj.data.polygons:
                all_polys.append([vi + offset for vi in p.vertices])
            offset += len(vs)
    support_bvh = BVHTree.FromPolygons(all_verts, all_polys)

    islands_total = 0
    floating = []
    for obj in mesh_objs:
        if obj.name not in furn_names:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        visited = set()
        comps = []
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_verts, mats = set(), set()
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                mi = cur.material_index
                if 0 <= mi < len(obj.data.materials) and obj.data.materials[mi]:
                    mats.add(obj.data.materials[mi].name)
                for v in cur.verts:
                    comp_verts.add(v.index)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            coords = [bm.verts[vi].co.copy() for vi in comp_verts]
            xs, ys, zs = [c.x for c in coords], [c.y for c in coords], [c.z for c in coords]
            comps.append({"min": Vector((min(xs), min(ys), min(zs))), "max": Vector((max(xs), max(ys), max(zs))), "mats": sorted(mats)})
        bm.free()
        islands_total += len(comps)
        n = len(comps)
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        grid = defaultdict(list)
        pad = 0.03
        for idx, c in enumerate(comps):
            for gx in range(int(math.floor((c["min"].x - pad) / 0.5)), int(math.floor((c["max"].x + pad) / 0.5)) + 1):
                for gy in range(int(math.floor((c["min"].y - pad) / 0.5)), int(math.floor((c["max"].y + pad) / 0.5)) + 1):
                    for gz in range(int(math.floor((c["min"].z - pad) / 0.5)), int(math.floor((c["max"].z + pad) / 0.5)) + 1):
                        grid[(gx, gy, gz)].append(idx)
        for idxs in grid.values():
            for ii in range(len(idxs)):
                a, ca = idxs[ii], comps[idxs[ii]]
                for jj in range(ii + 1, len(idxs)):
                    b, cb = idxs[jj], comps[idxs[jj]]
                    if (ca["min"].x - pad <= cb["max"].x and ca["max"].x + pad >= cb["min"].x and
                            ca["min"].y - pad <= cb["max"].y and ca["max"].y + pad >= cb["min"].y and
                            ca["min"].z - pad <= cb["max"].z and ca["max"].z + pad >= cb["min"].z):
                        union(a, b)
        groups = defaultdict(list)
        for idx in range(n):
            groups[find(idx)].append(comps[idx])
        for g in groups.values():
            gmin = Vector((min(c["min"].x for c in g), min(c["min"].y for c in g), min(c["min"].z for c in g)))
            gmax = Vector((max(c["max"].x for c in g), max(c["max"].y for c in g), max(c["max"].z for c in g)))
            gc = (gmin + gmax) * 0.5
            test_pts = [
                Vector((gc.x, gc.y, gmin.z)), Vector((gc.x, gc.y, gmax.z)),
                Vector((gmin.x, gc.y, gc.z)), Vector((gmax.x, gc.y, gc.z)),
                Vector((gc.x, gmin.y, gc.z)), Vector((gc.x, gmax.y, gc.z)),
                Vector((gmin.x, gmin.y, gmin.z)), Vector((gmax.x, gmax.y, gmin.z)),
                Vector((gmin.x, gmax.y, gmin.z)), Vector((gmax.x, gmin.y, gmin.z)),
                Vector((gmin.x, gmin.y, gmax.z)), Vector((gmax.x, gmax.y, gmax.z)),
            ]
            min_d = min((support_bvh.find_nearest(pt)[3] for pt in test_pts if support_bvh.find_nearest(pt)[3] is not None), default=999.0)
            if min_d > 0.018:
                floating.append({
                    "obj": obj.name, "min_dist_m": round(min_d, 4),
                    "center": [round(gc.x, 3), round(gc.y, 3), round(gc.z, 3)],
                    "size": [round(gmax.x - gmin.x, 3), round(gmax.y - gmin.y, 3), round(gmax.z - gmin.z, 3)],
                    "mats": sorted({m for c in g for m in c["mats"]})[:6],
                })
    return islands_total, floating


def run_glazing_and_dormer_audit():
    glz = bpy.data.objects["AXO_ExteriorGlazing"]
    ext = bpy.data.objects["AXO_ExteriorShell"]
    roof = bpy.data.objects["AXO_MansardRoof"]
    f3s = bpy.data.objects["AXO_F3_Structure"]

    def make_bvh(obj):
        mw = obj.matrix_world
        return BVHTree.FromPolygons([mw @ v.co for v in obj.data.vertices], [list(p.vertices) for p in obj.data.polygons])

    bvh_ext, bvh_roof, bvh_f3 = make_bvh(ext), make_bvh(roof), make_bvh(f3s)
    total = len(glz.data.polygons)
    short_blocked, dormer_3f_blocked_f3, dormer_3f_blocked_roof = [], [], []
    dormer_3f_total = 0

    for idx, p in enumerate(glz.data.polygons):
        mw = glz.matrix_world
        vs = [mw @ glz.data.vertices[vi].co for vi in p.vertices]
        c = sum(vs, Vector((0, 0, 0))) / len(vs)
        n = (mw.to_3x3() @ p.normal).normalized()
        u = (vs[1] - vs[0]) if len(vs) >= 4 else Vector((0.2, 0, 0))
        v = (vs[3] - vs[0]) if len(vs) >= 4 else Vector((0, 0, 0.2))
        blocked_short = sum(
            1 for a in (0.2, 0.5, 0.8) for b in (0.2, 0.5, 0.8)
            if bvh_ext.ray_cast(vs[0] + u * a + v * b + n * 0.015, n, 0.35)[0] is not None
            or bvh_ext.ray_cast(vs[0] + u * a + v * b - n * 0.015, -n, 0.35)[0] is not None
        )
        if blocked_short >= 5:
            short_blocked.append({"idx": idx, "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]})

        if c.z > 6.8:
            dormer_3f_total += 1
            best_f3 = None
            best_roof = None
            for sign in (-1.0, 1.0):
                # Check within 2.2m for F3 kneewall blocking the dormer opening (matches builder & review_r01)
                hf = bvh_f3.ray_cast(c + n * sign * 0.02, n * sign, 2.2)
                if hf[0] is not None and (best_f3 is None or hf[3] < best_f3[0]):
                    best_f3 = (hf[3], sign)
                hr = bvh_roof.ray_cast(c + n * sign * 0.02, n * sign, 4.0)
                if hr[0] is not None and (best_roof is None or hr[3] < best_roof[0]):
                    best_roof = (hr[3], sign)
            if best_f3 is not None:
                dormer_3f_blocked_f3.append({"pane_idx": idx, "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)], "dist_m": round(best_f3[0], 3)})
            if best_roof is not None:
                dormer_3f_blocked_roof.append({"pane_idx": idx, "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)], "dist_m": round(best_roof[0], 3)})

    return {
        "total_panes": total,
        "short_range_ext_blocked": len(short_blocked),
        "dormer_3f_total": dormer_3f_total,
        "dormer_3f_blocked_by_solid_f3_wall_2_2m": len(dormer_3f_blocked_f3),
        "dormer_3f_blocked_by_roof_4m": len(dormer_3f_blocked_roof),
        "dormer_3f_f3_samples": dormer_3f_blocked_f3[:10],
        "dormer_3f_roof_samples": dormer_3f_blocked_roof[:10],
    }


def run_material_and_uv_audit(mesh_objs):
    flat_2node = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = [n for n in m.node_tree.nodes if n.type != "REROUTE"]
        if len(nodes) <= 2:
            flat_2node.append(m.name)

    img_mats = {
        m.name for m in bpy.data.materials
        if m.use_nodes and m.node_tree and any(n.type == "TEX_IMAGE" and n.image is not None for n in m.node_tree.nodes)
    }
    uv_total = 0
    uv_mirrored = []
    for obj in mesh_objs:
        me = obj.data
        uv_layer = me.uv_layers.active
        if not uv_layer:
            continue
        for p in me.polygons:
            mi = p.material_index
            mname = me.materials[mi].name if (0 <= mi < len(me.materials) and me.materials[mi]) else ""
            if mname not in img_mats:
                continue
            uv_total += 1
            if len(p.loop_indices) >= 3:
                uvs = [uv_layer.data[li].uv for li in p.loop_indices]
                area2 = sum(uvs[k].x * uvs[(k + 1) % len(uvs)].y - uvs[(k + 1) % len(uvs)].x * uvs[k].y for k in range(len(uvs)))
                if area2 < -1e-6:
                    uv_mirrored.append({"obj": obj.name, "mat": mname, "poly": p.index})
    return flat_2node, uv_total, uv_mirrored


def run_audit():
    t0 = time.time()
    asset_sha = sha256_file(BLEND_PATH)
    asset_bytes = os.path.getsize(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    pre_cameras = len(bpy.data.cameras)
    pre_fonts = len(bpy.data.fonts)
    pre_libs = len(bpy.data.libraries)
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]

    massing_leaks = [
        f"{cn}:{it.name}"
        for cn, coll in (("scenes", bpy.data.scenes), ("collections", bpy.data.collections),
                         ("objects", bpy.data.objects), ("meshes", bpy.data.meshes),
                         ("materials", bpy.data.materials), ("images", bpy.data.images))
        for it in coll if "massing" in it.name.lower()
    ]

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [l.name for l in light_objs if l.visible_camera or l.visible_glossy or l.visible_transmission]

    all_pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bounds = {
        "x": [round(min(p.x for p in all_pts), 4), round(max(p.x for p in all_pts), 4)],
        "y": [round(min(p.y for p in all_pts), 4), round(max(p.y for p in all_pts), 4)],
        "z": [round(min(p.z for p in all_pts), 4), round(max(p.z for p in all_pts), 4)],
    }

    sat4, sat6, sat_samples = run_sat_audit(mesh_objs)
    closed_tot, inv_tot, inv_samples, nm_tot = run_normals_audit(mesh_objs)
    islands_tot, floating_list = run_floating_audit(mesh_objs)
    glazing_audit = run_glazing_and_dormer_audit()
    flat_2node, uv_tot, uv_mirrored = run_material_and_uv_audit(mesh_objs)

    report = {
        "asset_path": "modular/buildings/alpha_chi_omega_fid765.blend",
        "asset_sha256": asset_sha,
        "sha256_match": asset_sha == EXPECTED_SHA,
        "asset_bytes": asset_bytes,
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "root_objects": [o.name for o in bpy.data.objects if o.parent is None],
        "object_count": len(bpy.data.objects),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "bad_visible_lights": bad_lights,
        "total_verts": sum(len(o.data.vertices) for o in mesh_objs),
        "total_faces": sum(len(o.data.polygons) for o in mesh_objs),
        "pre_render_cameras": pre_cameras,
        "pre_render_fonts": pre_fonts,
        "pre_render_libraries": pre_libs,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
        "massing_leaks": massing_leaks,
        "local_bounds_m": bounds,
        "sat_4mm_sameN": sat4,
        "sat_6mm_sameN": sat6,
        "sat_samples": sat_samples,
        "closed_shells_total": closed_tot,
        "closed_shells_inverted": inv_tot,
        "inverted_samples": inv_samples,
        "non_manifold_edges_total": nm_tot,
        "furnishing_islands_total": islands_tot,
        "floating_groups_gt18mm_count": len(floating_list),
        "floating_groups_gt18mm": floating_list[:20],
        "glazing_and_3f_dormers": glazing_audit,
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_2node,
        "image_uv_quads_total": uv_tot,
        "image_uv_quads_mirrored": len(uv_mirrored),
        "audit_seconds": round(time.time() - t0, 2),
    }

    report_path = os.path.join(OUT_DIR, "inspection_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(
        f"R202 R02 AUDIT DONE in {report['audit_seconds']}s | sha_ok={report['sha256_match']} | "
        f"SAT4={sat4} SAT6={sat6} | inv={inv_tot}/{closed_tot} | nm={nm_tot} | float18={len(floating_list)} | "
        f"dormer_f3={glazing_audit['dormer_3f_blocked_by_solid_f3_wall_2_2m']} dormer_roof={glazing_audit['dormer_3f_blocked_by_roof_4m']} | "
        f"flat={len(flat_2node)} | mirrored_uv={len(uv_mirrored)} | bad_lights={len(bad_lights)}"
    )
    return report


def setup_cycles_metal(scene, width=1280, height=800, samples=40):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 256
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - None"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def set_world_sky(scene, strength=0.30, sun_elev_deg=34.0, sun_rot_deg=140.0):
    world = bpy.data.worlds.new("_VerifierSky")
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
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0.0, 0.0, -0.02))
    g = bpy.context.active_object
    g.name = "_VerifierGround"
    m = bpy.data.materials.new("_VerifierLawn")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(m)
    return g


def render_cam(scene, fname, loc, target, lens=30.0, samples=40):
    out_path = os.path.join(RENDERS_DIR, fname)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 100000:
        return
    cam_data = bpy.data.cameras.new("_VCam")
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_VCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    scene.render.filepath = out_path
    try:
        scene.cycles.device = "GPU"
        scene.cycles.samples = samples
        scene.cycles.tile_size = 256
        bpy.ops.render.render(write_still=True)
    except RuntimeError:
        scene.cycles.device = "CPU"
        scene.cycles.samples = min(samples, 24)
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)


def render_all():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_cycles_metal(scene, width=1280, height=800, samples=36)
    add_ground_plane(scene)

    set_world_sky(scene, strength=0.30, sun_elev_deg=34.0, sun_rot_deg=138.0)
    render_cam(scene, "r02_v_ext_01_front_portico_doors.png", (28.0, -25.0, 5.2), (4.5, -5.0, 4.8), lens=34.0, samples=36)

    set_world_sky(scene, strength=0.30, sun_elev_deg=38.0, sun_rot_deg=45.0)
    render_cam(scene, "r02_v_ext_02_rear_patio_fp_dormers.png", (12.5, 22.5, 6.2), (1.5, 9.5, 3.8), lens=32.0, samples=36)

    set_world_sky(scene, strength=0.25, sun_elev_deg=32.0, sun_rot_deg=135.0)
    render_cam(scene, "r02_v_int_01_1f_kitchen_sink_fridge.png", (6.5, 6.3, 1.95), (11.2, 10.8, 1.15), lens=26.0, samples=36)
    render_cam(scene, "r02_v_int_02_1f_foyer_stair_soffit.png", (6.0, -4.8, 1.70), (0.8, -5.2, 2.55), lens=24.0, samples=36)
    render_cam(scene, "r02_v_int_03_1f_living_piano_bay.png", (-3.2, -10.4, 1.55), (-0.2, -12.6, 0.90), lens=28.0, samples=36)
    render_cam(scene, "r02_v_int_04_2f_carnation_bath.png", (-3.2, 6.8, 5.15), (0.5, 4.4, 4.75), lens=24.0, samples=36)
    render_cam(scene, "r02_v_int_05_3f_laundry_dormer.png", (-7.3, -0.7, 8.40), (-4.6, 1.2, 7.80), lens=25.0, samples=36)
    render_cam(scene, "r02_v_int_06_2f_ne1_art_walls.png", (11.2, 2.4, 5.25), (9.19, 0.59, 5.30), lens=28.0, samples=36)

    print("ALL 8 R202 REVIEW_R02 INDEPENDENT PROBES RENDERED.")


if __name__ == "__main__":
    if "--render-only" in sys.argv:
        render_all()
    elif "--audit-only" in sys.argv:
        run_audit()
    else:
        run_audit()
        render_all()
