#!/usr/bin/env python3
"""
Independent Visual Reviewer #1 (verifier-1) — R202 Alpha Chi Omega (alpha_chi_omega_fid765) review_r01
Read-only independent Blender 5.3.1 audit + Cycles METAL GPU verification probes.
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
import mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(REPO, "modular/buildings/alpha_chi_omega_fid765.blend")
OUT_DIR = os.path.join(REPO, "audit/alpha_chi_omega_fid765/second_pass/review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_tri_data(obj):
    me = obj.data
    me.calc_loop_triangles()
    mw = obj.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    verts = [mw @ v.co for v in me.vertices]
    tris = []
    tri_polys = []
    for lt in me.loop_triangles:
        v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
        cross = (v1 - v0).cross(v2 - v0)
        area2 = cross.length
        if area2 < 1e-10:
            continue
        n = cross / area2
        poly = me.polygons[lt.polygon_index]
        mat_idx = poly.material_index
        mat_name = (
            me.materials[mat_idx].name
            if (0 <= mat_idx < len(me.materials) and me.materials[mat_idx])
            else "NONE"
        )
        tris.append((v0, v1, v2, n, mat_name, lt.polygon_index))
        tri_polys.append((lt.vertices[0], lt.vertices[1], lt.vertices[2]))
    bvh = BVHTree.FromPolygons(verts, tri_polys, all_triangles=True)
    return verts, tris, bvh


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
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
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
    if n1.dot(n2) < 0.995:  # same-normal coplanar only
        return 0.0
    d0 = abs((u0 - v0).dot(n1))
    d1 = abs((u1 - v0).dot(n1))
    d2 = abs((u2 - v0).dot(n1))
    if max(d0, d1, d2) > max_dist:
        return 0.0
    # Orthonormal basis in plane
    ax = (v1 - v0)
    if ax.length < 1e-8:
        return 0.0
    ex = ax.normalized()
    ey = n1.cross(ex).normalized()
    p1 = ensure_ccw_2d([(0.0, 0.0), ((v1 - v0).dot(ex), (v1 - v0).dot(ey)), ((v2 - v0).dot(ex), (v2 - v0).dot(ey))])
    p2 = ensure_ccw_2d([((u - v0).dot(ex), (u - v0).dot(ey)) for u in (u0, u1, u2)])
    clipped = clip_poly_2d(p1, p2)
    return poly_area_2d(clipped)


def run_sat_audit(mesh_objs):
    # Prebuild BVH per object with slight inflation? BVHTree.overlap with epsilon=0.006m via vertex-based BBox expansion is fast:
    # Actually BVHTree.FromPolygons(..., epsilon=0.0065) natively inflates leaf AABBs!
    obj_data = {}
    for obj in mesh_objs:
        me = obj.data
        me.calc_loop_triangles()
        mw = obj.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        tris = []
        tri_polys = []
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
            pairs = bvh1.overlap(bvh2)
            for idx1, idx2 in pairs:
                if i == j and idx1 >= idx2:
                    continue
                t1 = tris1[idx1]
                t2 = tris2[idx2]
                if i == j and t1[5] == t2[5]:
                    continue
                area6 = coplanar_overlap_area(t1, t2, 0.006)
                if area6 > 1e-4:
                    cat = "diff" if i != j else ("cross" if t1[4] != t2[4] else "same")
                    counts_6[cat] += 1
                    area4 = coplanar_overlap_area(t1, t2, 0.004)
                    if area4 > 1e-4:
                        counts_4[cat] += 1
                    if len(samples) < 25:
                        c = (t1[0] + t1[1] + t1[2]) / 3.0
                        samples.append({
                            "cat": cat,
                            "obj1": n1,
                            "mat1": t1[4],
                            "obj2": n2,
                            "mat2": t2[4],
                            "area_m2": round(area6, 5),
                            "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                        })
    return counts_4, counts_6, samples


def run_normals_audit(mesh_objs):
    closed_total = 0
    inverted_total = 0
    inverted_samples = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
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
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            q.append(nf)
            # Check closed manifold: every edge has exactly 2 linked faces in comp
            is_closed = True
            edges_seen = set()
            for cf in comp:
                for e in cf.edges:
                    if e.index in edges_seen:
                        continue
                    edges_seen.add(e.index)
                    if len(e.link_faces) != 2:
                        is_closed = False
                        break
                if not is_closed:
                    break
            if not is_closed:
                continue
            closed_total += 1
            # Centroid-referenced signed volume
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
                        "obj": obj.name,
                        "faces": len(comp),
                        "vol": round(vol, 6),
                        "center": [round(centroid.x, 3), round(centroid.y, 3), round(centroid.z, 3)],
                    })
        bm.free()
    return closed_total, inverted_total, inverted_samples


def run_floating_audit(mesh_objs):
    # Build combined support BVH of structure/shell/patio/roof
    support_names = {
        "AXO_ExteriorShell", "AXO_ExteriorTrim", "AXO_MansardRoof",
        "AXO_PatioAndSite", "AXO_F1_Structure", "AXO_F2_Structure", "AXO_F3_Structure"
    }
    furn_names = {"AXO_F1_Furnishings", "AXO_F2_Furnishings", "AXO_F3_Furnishings"}

    all_verts = []
    all_polys = []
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

    # For each furnishings object, group connected components and then merge spatially adjacent components (furniture groups)
    islands_total = 0
    floating = []
    for obj in mesh_objs:
        if obj.name not in furn_names:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.faces.ensure_lookup_table()
        visited = set()
        comps = []
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_verts = set()
            mats = set()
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
            bm.verts.ensure_lookup_table()
            coords = [bm.verts[vi].co.copy() for vi in comp_verts]
            xs = [c.x for c in coords]; ys = [c.y for c in coords]; zs = [c.z for c in coords]
            comps.append({
                "min": Vector((min(xs), min(ys), min(zs))),
                "max": Vector((max(xs), max(ys), max(zs))),
                "mats": sorted(mats),
            })
        bm.free()
        islands_total += len(comps)
        # Union-find components whose expanded bboxes (by 0.03m) touch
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
        # Spatial hash grid of 0.5m cells
        grid = defaultdict(list)
        pad = 0.03
        for idx, c in enumerate(comps):
            x0 = int(math.floor((c["min"].x - pad) / 0.5))
            x1 = int(math.floor((c["max"].x + pad) / 0.5))
            y0 = int(math.floor((c["min"].y - pad) / 0.5))
            y1 = int(math.floor((c["max"].y + pad) / 0.5))
            z0 = int(math.floor((c["min"].z - pad) / 0.5))
            z1 = int(math.floor((c["max"].z + pad) / 0.5))
            for gx in range(x0, x1 + 1):
                for gy in range(y0, y1 + 1):
                    for gz in range(z0, z1 + 1):
                        grid[(gx, gy, gz)].append(idx)
        for idxs in grid.values():
            if len(idxs) < 2:
                continue
            for ii in range(len(idxs)):
                a = idxs[ii]
                ca = comps[a]
                for jj in range(ii + 1, len(idxs)):
                    b = idxs[jj]
                    cb = comps[b]
                    if (ca["min"].x - pad <= cb["max"].x and ca["max"].x + pad >= cb["min"].x and
                        ca["min"].y - pad <= cb["max"].y and ca["max"].y + pad >= cb["min"].y and
                        ca["min"].z - pad <= cb["max"].z and ca["max"].z + pad >= cb["min"].z):
                        union(a, b)
        groups = defaultdict(list)
        for idx in range(n):
            groups[find(idx)].append(comps[idx])
        # Check each group against support_bvh: either bottom near floor, top near ceiling, or side near wall
        for g in groups.values():
            gmin = Vector((min(c["min"].x for c in g), min(c["min"].y for c in g), min(c["min"].z for c in g)))
            gmax = Vector((max(c["max"].x for c in g), max(c["max"].y for c in g), max(c["max"].z for c in g)))
            gc = (gmin + gmax) * 0.5
            # Test nearest point to support_bvh from corners & face centers of bbox
            test_pts = [
                Vector((gc.x, gc.y, gmin.z)),
                Vector((gc.x, gc.y, gmax.z)),
                Vector((gmin.x, gc.y, gc.z)),
                Vector((gmax.x, gc.y, gc.z)),
                Vector((gc.x, gmin.y, gc.z)),
                Vector((gc.x, gmax.y, gc.z)),
                Vector((gmin.x, gmin.y, gmin.z)),
                Vector((gmax.x, gmax.y, gmin.z)),
                Vector((gmin.x, gmax.y, gmin.z)),
                Vector((gmax.x, gmin.y, gmin.z)),
                Vector((gmin.x, gmin.y, gmax.z)),
                Vector((gmax.x, gmax.y, gmax.z)),
            ]
            min_d = 999.0
            for pt in test_pts:
                loc, norm, idx_p, dist = support_bvh.find_nearest(pt)
                if dist is not None and dist < min_d:
                    min_d = dist
            if min_d > 0.018:
                mats = sorted({m for c in g for m in c["mats"]})
                floating.append({
                    "obj": obj.name,
                    "min_dist_m": round(min_d, 4),
                    "center": [round(gc.x, 3), round(gc.y, 3), round(gc.z, 3)],
                    "size": [round(gmax.x - gmin.x, 3), round(gmax.y - gmin.y, 3), round(gmax.z - gmin.z, 3)],
                    "mats": mats[:6],
                })
    return islands_total, floating


def run_glazing_and_dormer_audit():
    glz = bpy.data.objects["AXO_ExteriorGlazing"]
    ext = bpy.data.objects["AXO_ExteriorShell"]
    roof = bpy.data.objects["AXO_MansardRoof"]
    f1s = bpy.data.objects["AXO_F1_Structure"]
    f2s = bpy.data.objects["AXO_F2_Structure"]
    f3s = bpy.data.objects["AXO_F3_Structure"]

    def make_bvh(obj):
        mw = obj.matrix_world
        vs = [mw @ v.co for v in obj.data.vertices]
        ps = [list(p.vertices) for p in obj.data.polygons]
        return BVHTree.FromPolygons(vs, ps)

    bvh_ext = make_bvh(ext)
    bvh_roof = make_bvh(roof)
    bvh_f1 = make_bvh(f1s)
    bvh_f2 = make_bvh(f2s)
    bvh_f3 = make_bvh(f3s)

    total = len(glz.data.polygons)
    short_blocked = []
    dormer_3f_total = 0
    dormer_3f_blocked_by_f3_wall = []
    dormer_3f_blocked_by_roof = []

    for idx, p in enumerate(glz.data.polygons):
        mw = glz.matrix_world
        vs = [mw @ glz.data.vertices[vi].co for vi in p.vertices]
        c = sum(vs, Vector((0, 0, 0))) / len(vs)
        n = (mw.to_3x3() @ p.normal).normalized()
        # 3x3 grid across quad
        u = (vs[1] - vs[0]) if len(vs) >= 4 else Vector((0.2, 0, 0))
        v = (vs[3] - vs[0]) if len(vs) >= 4 else Vector((0, 0, 0.2))
        blocked_short_cnt = 0
        for a in (0.2, 0.5, 0.8):
            for b in (0.2, 0.5, 0.8):
                pt = vs[0] + u * a + v * b
                # check both +/- n within 0.35m against ext shell & roof
                h1 = bvh_ext.ray_cast(pt + n * 0.015, n, 0.35)
                h2 = bvh_ext.ray_cast(pt - n * 0.015, -n, 0.35)
                if h1[0] is not None or h2[0] is not None:
                    blocked_short_cnt += 1
        if blocked_short_cnt >= 5:
            short_blocked.append({"idx": idx, "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)]})

        if c.z > 6.8:
            dormer_3f_total += 1
            # Test inward (towards building interior — try both signs and pick whichever hits F3 wall)
            best_f3 = None
            best_roof = None
            for sign in (-1.0, 1.0):
                hf = bvh_f3.ray_cast(c + n * sign * 0.02, n * sign, 6.0)
                if hf[0] is not None and (best_f3 is None or hf[3] < best_f3[0]):
                    best_f3 = (hf[3], sign, hf[0])
                hr = bvh_roof.ray_cast(c + n * sign * 0.02, n * sign, 2.0)
                if hr[0] is not None and (best_roof is None or hr[3] < best_roof[0]):
                    best_roof = (hr[3], sign)
            if best_f3 is not None:
                dormer_3f_blocked_by_f3_wall.append({
                    "pane_idx": idx,
                    "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                    "dist_to_solid_f3_wall_m": round(best_f3[0], 3),
                })
            if best_roof is not None:
                dormer_3f_blocked_by_roof.append({
                    "pane_idx": idx,
                    "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                    "dist_to_roof_m": round(best_roof[0], 3),
                })

    return {
        "total_panes": total,
        "short_range_ext_blocked": len(short_blocked),
        "dormer_3f_total": dormer_3f_total,
        "dormer_3f_blocked_by_solid_f3_wall": len(dormer_3f_blocked_by_f3_wall),
        "dormer_3f_blocked_by_roof": len(dormer_3f_blocked_by_roof),
        "dormer_3f_samples": dormer_3f_blocked_by_f3_wall[:10],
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

    # Mirrored image UV check
    img_mats = set()
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None:
                    img_mats.add(m.name)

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
                area2 = 0.0
                for k in range(len(uvs)):
                    u1, v1 = uvs[k].x, uvs[k].y
                    u2, v2 = uvs[(k + 1) % len(uvs)].x, uvs[(k + 1) % len(uvs)].y
                    area2 += u1 * v2 - u2 * v1
                if area2 < -1e-6:
                    uv_mirrored.append({"obj": obj.name, "mat": mname, "poly": p.index})
    return flat_2node, uv_total, uv_mirrored


def run_room_and_floor_diagnostics():
    """Inspect 3F floor materials, 2F gallery floor, kitchen counters/sinks, patio fireplace back, and stair guardrails."""
    diag = {}
    for fname in ("AXO_F1_Structure", "AXO_F2_Structure", "AXO_F3_Structure"):
        obj = bpy.data.objects[fname]
        mat_areas = defaultdict(float)
        floor_mats = defaultdict(float)
        mw = obj.matrix_world
        for p in obj.data.polygons:
            mi = p.material_index
            mname = obj.data.materials[mi].name if (0 <= mi < len(obj.data.materials) and obj.data.materials[mi]) else "NONE"
            mat_areas[mname] += p.area
            n = (mw.to_3x3() @ p.normal).normalized()
            c = mw @ p.center
            if n.z > 0.9:
                floor_mats[f"{mname}@z={round(c.z,2)}"] += p.area
        diag[fname] = {
            "mat_areas_m2": {k: round(v, 2) for k, v in sorted(mat_areas.items(), key=lambda x: -x[1])},
            "upward_horizontal_surfaces_m2": {k: round(v, 2) for k, v in sorted(floor_mats.items(), key=lambda x: -x[1])[:12]},
        }
    return diag


def setup_cycles_metal(scene, width=1280, height=800, samples=44):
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


def set_world_dark(scene):
    world = bpy.data.worlds.new("_VerifierDark")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.04, 0.06, 0.09, 1.0)
    bg.inputs["Strength"].default_value = 0.35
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


def make_camera(scene, name, loc, target, lens=32.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def render_cutaway_z(scene, z_cut, cam_loc, cam_target, lens, out_path, hide_objs=()):
    """Create temporary horizontal bisect cutaway copy for clean architectural inspection."""
    orig_hide = {}
    temps = []
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith("_Verifier"):
            orig_hide[o.name] = o.hide_render
            if o.name in hide_objs:
                o.hide_render = True
                continue
            # Check z bounds
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            zmin = min(p.z for p in bb)
            zmax = max(p.z for p in bb)
            if zmin > z_cut:
                o.hide_render = True
            elif zmax > z_cut:
                o.hide_render = True
                me_copy = o.data.copy()
                co = bpy.data.objects.new(f"_VerifierCut_{o.name}", me_copy)
                co.matrix_world = o.matrix_world.copy()
                scene.collection.objects.link(co)
                bm = bmesh.new()
                bm.from_mesh(co.data)
                bm.transform(co.matrix_world)
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(
                    bm, geom=geom,
                    plane_co=(0.0, 0.0, z_cut),
                    plane_no=(0.0, 0.0, 1.0),
                    clear_outer=True, clear_inner=False
                )
                bm.transform(co.matrix_world.inverted())
                bm.to_mesh(co.data)
                bm.free()
                temps.append(co)
    cam = make_camera(scene, "_VerifierCutCam", cam_loc, cam_target, lens=lens)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    # Restore
    bpy.data.objects.remove(cam, do_unlink=True)
    for t in temps:
        me = t.data
        bpy.data.objects.remove(t, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    for name, hr in orig_hide.items():
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_render = hr


def main():
    t0 = time.time()
    asset_sha = sha256_file(BLEND_PATH)
    asset_bytes = os.path.getsize(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    # Record pre-render stats BEFORE adding any temporary cameras/grounds/worlds
    pre_cameras = len(bpy.data.cameras)
    pre_fonts = len(bpy.data.fonts)
    pre_libs = len(bpy.data.libraries)
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]

    massing_leaks = []
    for coll_name, coll in [
        ("scenes", bpy.data.scenes),
        ("collections", bpy.data.collections),
        ("objects", bpy.data.objects),
        ("meshes", bpy.data.meshes),
        ("materials", bpy.data.materials),
        ("images", bpy.data.images),
    ]:
        for item in coll:
            if "massing" in item.name.lower():
                massing_leaks.append(f"{coll_name}:{item.name}")

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    invisible_lights = sum(1 for l in light_objs if not l.visible_camera)

    # Local bounds across all meshes
    all_pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bounds = {
        "x": [round(min(p.x for p in all_pts), 4), round(max(p.x for p in all_pts), 4)],
        "y": [round(min(p.y for p in all_pts), 4), round(max(p.y for p in all_pts), 4)],
        "z": [round(min(p.z for p in all_pts), 4), round(max(p.z for p in all_pts), 4)],
    }

    print("[audit] running SAT coplanar audit...")
    sat4, sat6, sat_samples = run_sat_audit(mesh_objs)
    print(f"[audit] SAT 4mm={sat4} 6mm={sat6}")

    print("[audit] running centroid-referenced outward normals audit...")
    closed_tot, inv_tot, inv_samples = run_normals_audit(mesh_objs)
    print(f"[audit] closed={closed_tot} inverted={inv_tot}")

    print("[audit] running grouped floating furniture audit...")
    islands_tot, floating_list = run_floating_audit(mesh_objs)
    print(f"[audit] furn_islands={islands_tot} floating_gt18mm={len(floating_list)}")

    print("[audit] running glazing & 3F dormer deep raycast audit...")
    glazing_audit = run_glazing_and_dormer_audit()
    print(f"[audit] glazing={glazing_audit}")

    print("[audit] running material & UV audit...")
    flat_2node, uv_tot, uv_mirrored = run_material_and_uv_audit(mesh_objs)
    print(f"[audit] flat_2node={len(flat_2node)} uv_tot={uv_tot} uv_mirrored={len(uv_mirrored)}")

    floor_diag = run_room_and_floor_diagnostics()

    report = {
        "asset_path": "modular/buildings/alpha_chi_omega_fid765.blend",
        "asset_sha256": asset_sha,
        "asset_bytes": asset_bytes,
        "blender_version": bpy.app.version_string,
        "scene_name": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "root_objects": [o.name for o in bpy.data.objects if o.parent is None],
        "object_count": len(bpy.data.objects),
        "mesh_count": len(mesh_objs),
        "light_count": len(light_objs),
        "invisible_lights": invisible_lights,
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
        "furnishing_islands_total": islands_tot,
        "floating_groups_gt18mm_count": len(floating_list),
        "floating_groups_gt18mm": floating_list[:20],
        "glazing_and_3f_dormers": glazing_audit,
        "materials_total": len(bpy.data.materials),
        "flat_2node_materials": flat_2node,
        "image_uv_quads_total": uv_tot,
        "image_uv_quads_mirrored": len(uv_mirrored),
        "floor_diagnostics": floor_diag,
    }

    report_path = os.path.join(OUT_DIR, "inspection_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[audit] saved {report_path} in {time.time() - t0:.1f}s")

    # =====================================================================
    # INDEPENDENT CYCLES METAL GPU VERIFICATION PROBES
    # Building local axes:
    #   u (SW -> NE along main wing) = (+0.691, +0.723, 0)
    #   v (SE -> NW toward rear wing) = (-0.723, +0.691, 0)
    #   front SE normal = -v = (+0.723, -0.691, 0)
    # =====================================================================
    setup_cycles_metal(scene, width=1280, height=800, samples=44)
    ground = add_ground_plane(scene)
    set_world_sky(scene, strength=0.30, sun_elev_deg=34.0, sun_rot_deg=138.0)

    # Probe 1: Independent Exterior SE Hero & Classical Portico/Pediment
    cam = make_camera(scene, "_VerifierCam1", loc=(28.0, -25.0, 5.2), target=(4.5, -5.0, 4.8), lens=34.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_01_ext_front_portico_hero.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 2: Independent Exterior NE Rear Patio, Outdoor Stone Fireplace (Front + Back), 3F Dormers
    set_world_sky(scene, strength=0.30, sun_elev_deg=38.0, sun_rot_deg=45.0)
    cam = make_camera(scene, "_VerifierCam2", loc=(12.5, 22.5, 6.2), target=(1.5, 9.5, 3.8), lens=32.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_02_ext_rear_patio_fireplace.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Interior probes: turn off ground plane visually if needed, keep sky soft outside windows
    set_world_sky(scene, strength=0.25, sun_elev_deg=32.0, sun_rot_deg=135.0)

    # Probe 3: 1F Commercial Kitchen close-up (monolith cabinetless counter, flat un-recessed sink, plain fridge)
    # Kitchen lights: LT_1F_Kit_W (7.41, 7.03), LT_1F_Kit_E (10.87, 10.64)
    cam = make_camera(scene, "_VerifierCam3", loc=(6.5, 6.3, 1.95), target=(11.2, 10.8, 1.15), lens=26.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_03_int_1f_kitchen_monolith_sink.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 4: 1F Grand Foyer ceiling stair opening & exposed underside
    # Foyer lights: LT_1F_Foyer_C (4.18, -3.44), LT_1F_Foyer_N (2.43, -1.08)
    cam = make_camera(scene, "_VerifierCam4", loc=(6.0, -4.8, 1.70), target=(0.8, -5.2, 2.55), lens=24.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_04_int_1f_foyer_stair_ceiling_gap.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 5: 1F Formal Living Room box-like piano + SW fireplace + Chapter Library check
    # Parlor lights: LT_1F_Parlor_E (-1.68, -10.15), LT_1F_Parlor_W (-5.70, -13.92)
    cam = make_camera(scene, "_VerifierCam5", loc=(-3.2, -10.4, 1.55), target=(-0.2, -12.6, 0.90), lens=28.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_05_int_1f_living_box_piano.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 6: 2F Carnation Bathroom close-up (cabinetless box vanity, flat sinks, fixtureless showers)
    # Bath lights: LT_2F_Carn_N (-2.41, 6.74, 6.64), LT_2F_Carn_S (-0.25, 4.66, 6.64)
    cam = make_camera(scene, "_VerifierCam6", loc=(-3.2, 6.8, 5.15), target=(0.5, 4.4, 4.75), lens=24.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_06_int_2f_carnation_bath_fixtures.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 7: 3F Laundry Room close-up (giant solid pink/white brick blocks, plain washers, zero windows/baseboards)
    # Laundry light: LT_3F_Laundry (-5.88, 0.36, 9.81)
    cam = make_camera(scene, "_VerifierCam7", loc=(-7.3, -0.7, 8.40), target=(-4.6, 1.2, 7.80), lens=25.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_07_int_3f_laundry_bricks_windowless.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Probe 10: 2F Floating Red Carnation Artworks (min_dist_m = 0.933m from any wall!)
    # Floating artwork at (9.189, 0.587, 5.37) near LT_2F_NE1 (10.56, 2.03) / LT_2F_Corr_25 (6.25, 2.05)
    cam = make_camera(scene, "_VerifierCam10", loc=(11.2, 2.4, 5.25), target=(9.19, 0.59, 5.30), lens=28.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "probe_10_int_2f_floating_carnation_art.png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    # Cutaway probes: hide ground plane and set dark background
    ground.hide_render = True
    set_world_dark(scene)
    # Add soft overhead sun for clean architectural cutaway readability
    sun_d = bpy.data.lights.new("_VerifierCutSun", type="SUN")
    sun_d.energy = 2.4
    sun_o = bpy.data.objects.new("_VerifierCutSun", sun_d)
    scene.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(48), math.radians(15), math.radians(42))

    # Probe 8: 3rd-Floor Cutaway (z=9.15) proving ALL 23 3F mansard dormers sit OUTSIDE a solid windowless drywall box!
    render_cutaway_z(
        scene, z_cut=9.15,
        cam_loc=(25.0, -25.0, 29.0),
        cam_target=(0.5, -1.0, 7.5),
        lens=36.0,
        out_path=os.path.join(RENDERS_DIR, "probe_08_int_3f_cutaway_walled_off_dormers.png"),
        hide_objs=("AXO_MansardRoof",),
    )

    # Probe 9: 2nd-Floor Cutaway (z=6.20) inspecting unguarded stairwells, barren central hall, and sparse 2F rooms
    render_cutaway_z(
        scene, z_cut=6.20,
        cam_loc=(25.0, -25.0, 27.0),
        cam_target=(0.5, -1.0, 4.5),
        lens=36.0,
        out_path=os.path.join(RENDERS_DIR, "probe_09_int_2f_cutaway_stairs_and_rooms.png"),
        hide_objs=("AXO_MansardRoof", "AXO_F3_Structure", "AXO_F3_Furnishings"),
    )

    print(f"[done] All independent audits & 9 Cycles METAL probes finished in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
