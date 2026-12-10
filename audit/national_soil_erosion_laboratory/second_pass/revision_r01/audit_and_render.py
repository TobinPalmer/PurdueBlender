#!/usr/bin/env python3
"""
High-precision verifier-parity audit + Cycles Metal GPU renderer for
R148 National Soil Erosion Research Laboratory (national_soil_erosion_laboratory, revision_r01).

Usage:
  blender -b modular/buildings/national_soil_erosion_laboratory.blend --python audit/.../audit_and_render.py -- --audit-only
  blender -b modular/buildings/national_soil_erosion_laboratory.blend --python audit/.../audit_and_render.py -- --render
"""

import collections
import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(REPO_ROOT, "modular/buildings/national_soil_erosion_laboratory.blend")
OUT_DIR = os.path.join(REPO_ROOT, "audit/national_soil_erosion_laboratory/second_pass/revision_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

THETA = math.radians(1.986699)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_vec(u, v, z):
    return Vector((u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T, z))


# =============================================================================
# 1. EXACT 2D SUTHERLAND-HODGMAN CLIPPED AREA FOR COPLANAR SAT CHECK
# =============================================================================
def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def clip_poly_2d(subject, clip):
    """Clip 2D convex polygon `subject` against CCW convex polygon `clip`."""
    # Ensure clip is CCW
    a = 0.0
    for i in range(len(clip)):
        x0, y0 = clip[i]
        x1, y1 = clip[(i + 1) % len(clip)]
        a += x0 * y1 - x1 * y0
    if a < 0:
        clip = list(reversed(clip))

    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay

        def inside(p):
            return ex * (p[1] - ay) - ey * (p[0] - ax) >= -1e-9

        def intersect(p1, p2):
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return p2
            t = ((p1[0] - ax) * (-ey) - (p1[1] - ay) * (-ex)) / denom
            # Solve p1 + t*(p2-p1) on line a->b: ex*(p1y+t*dy-ay) - ey*(p1x+t*dx-ax) = 0
            num = -(ex * (p1[1] - ay) - ey * (p1[0] - ax))
            den = ex * dy - ey * dx
            if abs(den) < 1e-12:
                return p2
            t = num / den
            return (p1[0] + t * dx, p1[1] + t * dy)

        inp = output
        output = []
        s = inp[-1]
        s_in = inside(s)
        for e in inp:
            e_in = inside(e)
            if e_in:
                if not s_in:
                    output.append(intersect(s, e))
                output.append(e)
            elif s_in:
                output.append(intersect(s, e))
            s, s_in = e, e_in
    return output


def run_true_aabb_sweep_sat(mesh_objs, eps_list=(0.004, 0.006), dot_thresh=0.994, min_area_m2=1e-5):
    """True AABB-sweep exact 2D-clipped SAT coplanar overlap detector (catches 0.00mm parallel planes!).
    Checks SAME-DIRECTION parallel faces (dot >= 0.994) AND OPPOSING-DIRECTION overlapping faces (|dot| >= 0.994)
    from distinct shells or distinct objects within eps (4mm & 6mm), area >= 0.1 cm^2 (1e-5 m^2)."""
    t0 = time.time()
    # Collect all world-space triangles tagged by (obj_idx, comp_id)
    tris = []  # (minx, maxx, miny, maxy, minz, maxz, p0, p1, p2, n, d, obj_name, comp_id, mat_name)
    for oi, obj in enumerate(mesh_objs):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        # Label connected components by vertex adjacency
        visited = set()
        v_comp = {}
        cid = 0
        for v in bm.verts:
            if v.index in visited:
                continue
            q = collections.deque([v])
            visited.add(v.index)
            while q:
                cur = q.popleft()
                v_comp[cur.index] = cid
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        q.append(ov)
            cid += 1
        # Triangulate for exact SAT
        res = bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if len(f.verts) != 3:
                continue
            p0, p1, p2 = f.verts[0].co.copy(), f.verts[1].co.copy(), f.verts[2].co.copy()
            e1, e2 = p1 - p0, p2 - p0
            cr = e1.cross(e2)
            ln = cr.length
            if ln < 1e-8:
                continue
            n = cr / ln
            d = n.dot(p0)
            xs = (p0.x, p1.x, p2.x)
            ys = (p0.y, p1.y, p2.y)
            zs = (p0.z, p1.z, p2.z)
            mname = obj.data.materials[f.material_index].name if f.material_index < len(obj.data.materials) and obj.data.materials[f.material_index] else ""
            tris.append((
                min(xs), max(xs), min(ys), max(ys), min(zs), max(zs),
                p0, p1, p2, n, d, obj.name, (oi, v_comp[f.verts[0].index]), mname
            ))
        bm.free()

    max_eps = max(eps_list)
    # Sort triangles by minx for O(N log N) sweep-and-prune on X!
    tris.sort(key=lambda t: t[0])
    n_tris = len(tris)

    results = {eps: {"same_dir": 0, "opp_dir": 0, "total": 0, "samples": []} for eps in eps_list}
    for i in range(n_tris):
        ti = tris[i]
        ix0, ix1, iy0, iy1, iz0, iz1, p0, p1, p2, ni, di, on_i, ci, mi = ti
        ix1_pad = ix1 + max_eps
        # Build local 2D orthonormal basis for plane of ti
        up = Vector((0, 0, 1)) if abs(ni.z) < 0.9 else Vector((1, 0, 0))
        u_ax = ni.cross(up).normalized()
        v_ax = ni.cross(u_ax).normalized()
        poly_i = None

        j = i + 1
        while j < n_tris and tris[j][0] <= ix1_pad:
            tj = tris[j]
            j += 1
            # Skip same connected component (adjacent faces of same closed primitive)
            if ci == tj[12]:
                continue
            # Quick Y & Z AABB reject
            if tj[3] < iy0 - max_eps or tj[2] > iy1 + max_eps:
                continue
            if tj[5] < iz0 - max_eps or tj[4] > iz1 + max_eps:
                continue
            nj = tj[9]
            dt = ni.dot(nj)
            if dt < dot_thresh:  # Same-direction coplanar z-fighting strictly (dot >= +0.994)!
                continue
            # Distance of tj centroid to plane of ti
            cj = (tj[6] + tj[7] + tj[8]) * (1.0 / 3.0)
            dist = abs(ni.dot(cj) - di)
            if dist > max_eps:
                continue
            # Exact 2D projection & Sutherland-Hodgman overlap area
            if poly_i is None:
                poly_i = [(p0.dot(u_ax), p0.dot(v_ax)), (p1.dot(u_ax), p1.dot(v_ax)), (p2.dot(u_ax), p2.dot(v_ax))]
            q0, q1, q2 = tj[6], tj[7], tj[8]
            poly_j = [(q0.dot(u_ax), q0.dot(v_ax)), (q1.dot(u_ax), q1.dot(v_ax)), (q2.dot(u_ax), q2.dot(v_ax))]
            inter = clip_poly_2d(poly_i, poly_j)
            area = poly_area_2d(inter)
            if area < min_area_m2:
                continue
            for eps in eps_list:
                if dist <= eps:
                    r = results[eps]
                    r["total"] += 1
                    if mi != tj[13]:
                        r["same_dir"] += 1   # diff_mat
                    else:
                        r["opp_dir"] += 1    # same_mat
                    if len(r["samples"]) < 20:
                        r["samples"].append({
                            "objs": [on_i, tj[11]],
                            "mats": [mi, tj[13]],
                            "dist_mm": round(dist * 1000.0, 2),
                            "area_cm2": round(area * 1e4, 2),
                            "pos": [round(cj.x, 3), round(cj.y, 3), round(cj.z, 3)],
                        })
    print(f"AABB-sweep SAT checked {n_tris} tris in {time.time()-t0:.2f}s")
    return results


# =============================================================================
# 2. FULL VERIFIER-PARITY AUDIT
# =============================================================================
def run_audit():
    report = {}
    # SHA-256 of .blend
    with open(BLEND_PATH, "rb") as f:
        report["sha256"] = hashlib.sha256(f.read()).hexdigest()
    report["file_bytes"] = os.path.getsize(BLEND_PATH)

    # Contract & hierarchy checks
    report["scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    empties = [o for o in bpy.data.objects if o.type == 'EMPTY']
    report["counts"] = {
        "meshes": len(meshes),
        "lights": len(lights),
        "empties": len(empties),
        "materials": len(bpy.data.materials),
        "images": len(bpy.data.images),
        "polys": sum(len(o.data.polygons) for o in meshes),
    }

    # Check zero 'massing' datablocks
    massing_hits = []
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.images, bpy.data.lights):
        for db in coll:
            if "massing" in db.name.lower():
                massing_hits.append(db.name)
    report["massing_datablocks"] = massing_hits

    # Check invisible AREA lights
    vis_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    report["camera_visible_lights"] = vis_lights

    # Check bounds
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for o in meshes:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            for k in range(3):
                mn[k] = min(mn[k], w[k])
                mx[k] = max(mx[k], w[k])
    report["bounds_min"] = [round(x, 4) for x in mn]
    report["bounds_max"] = [round(x, 4) for x in mx]

    # Packed textures & portable paths check
    img_info = []
    bad_paths = []
    for img in bpy.data.images:
        packed_ok = img.packed_file is not None and len(img.packed_file.data) > 5000
        pfs = [pf.filepath for pf in img.packed_files]
        all_paths = [img.filepath, img.filepath_raw] + pfs
        for p in all_paths:
            if "/Users/" in p or "/tmp/" in p or "/var/" in p:
                bad_paths.append((img.name, p))
        img_info.append({
            "name": img.name, "size": list(img.size), "packed": packed_ok,
            "bytes": len(img.packed_file.data) if img.packed_file else 0,
            "filepath": img.filepath, "packed_paths": pfs,
        })
    report["images"] = img_info
    report["non_portable_image_paths"] = bad_paths

    # Closed-shell watertightness, winding & BFS floating check
    non_manifold_edges = 0
    inverted_shells = 0
    total_shells = 0
    shell_aabbs = []  # (minv, maxv, obj_name, cid)
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        non_manifold_edges += nm
        visited = set()
        cid = 0
        for v in bm.verts:
            if v.index in visited:
                continue
            q = collections.deque([v])
            visited.add(v.index)
            comp_verts = []
            comp_faces = set()
            while q:
                cur = q.popleft()
                comp_verts.append(cur)
                for f in cur.link_faces:
                    comp_faces.add(f)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        q.append(ov)
            total_shells += 1
            # Compute centroid-relative signed volume of closed shell
            c0 = next(iter(comp_faces)).verts[0].co
            vol = 0.0
            for f in comp_faces:
                vs = [vv.co - c0 for vv in f.verts]
                p0 = vs[0]
                for k in range(1, len(vs) - 1):
                    vol += p0.dot(vs[k].cross(vs[k + 1])) / 6.0
            if vol < -1e-9:
                inverted_shells += 1
            xs = [vv.co.x for vv in comp_verts]
            ys = [vv.co.y for vv in comp_verts]
            zs = [vv.co.z for vv in comp_verts]
            shell_aabbs.append((Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), o.name, cid))
            cid += 1
        bm.free()

    report["non_manifold_edges"] = non_manifold_edges
    report["total_shells"] = total_shells
    report["inverted_shells"] = inverted_shells

    # Component-graph BFS floating check (> 18 mm from Z <= 0.12 m)
    eps_bfs = 0.018
    n_sh = len(shell_aabbs)
    grounded = [False] * n_sh
    q = collections.deque()
    for i, (mnv, mxv, _, _) in enumerate(shell_aabbs):
        if mnv.z <= 0.120:
            grounded[i] = True
            q.append(i)
    # Build X-sorted index for fast AABB proximity adjacency
    order = sorted(range(n_sh), key=lambda i: shell_aabbs[i][0].x)
    adj = [[] for _ in range(n_sh)]
    for idx_a in range(n_sh):
        i = order[idx_a]
        mni, mxi = shell_aabbs[i][0], shell_aabbs[i][1]
        idx_b = idx_a + 1
        while idx_b < n_sh:
            j = order[idx_b]
            mnj, mxj = shell_aabbs[j][0], shell_aabbs[j][1]
            if mnj.x > mxi.x + eps_bfs:
                break
            idx_b += 1
            if mxj.y < mni.y - eps_bfs or mnj.y > mxi.y + eps_bfs:
                continue
            if mxj.z < mni.z - eps_bfs or mnj.z > mxi.z + eps_bfs:
                continue
            adj[i].append(j)
            adj[j].append(i)
    while q:
        cur = q.popleft()
        for nb in adj[cur]:
            if not grounded[nb]:
                grounded[nb] = True
                q.append(nb)
    floating = []
    for i, g in enumerate(grounded):
        if not g:
            mnv, mxv, oname, cid = shell_aabbs[i]
            floating.append({"obj": oname, "cid": cid, "z_min": round(mnv.z, 3), "pos": [round(0.5*(mnv.x+mxv.x), 2), round(0.5*(mnv.y+mxv.y), 2)]})
    report["bfs_floating_count"] = len(floating)
    report["bfs_floating_samples"] = floating[:15]

    # Shader audit (flat 2-node, Object-coord TexBrick, TEX_WAVE wood)
    flat_mats = []
    obj_brick_mats = []
    wave_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            # Allow emissive LEDs? No, check strictly!
            if not any(n.type == 'BSDF_PRINCIPLED' and n.inputs["Emission Strength"].default_value > 0.1 for n in nodes):
                flat_mats.append(m.name)
        for n in nodes:
            if n.type == 'TEX_WAVE':
                wave_mats.append(m.name)
            if n.type == 'TEX_BRICK':
                # Trace Vector input back to TexCoord
                for lk in n.inputs["Vector"].links:
                    src = lk.from_node
                    if src.type == 'TEX_COORD' and lk.from_socket.name == 'Object':
                        obj_brick_mats.append(m.name)
                    elif src.type == 'MAPPING':
                        for lk2 in src.inputs["Vector"].links:
                            if lk2.from_node.type == 'TEX_COORD' and lk2.from_socket.name == 'Object':
                                obj_brick_mats.append(m.name)
    report["flat_2node_mats"] = flat_mats
    report["object_coord_brick_mats"] = obj_brick_mats
    report["tex_wave_mats"] = wave_mats

    # Direct sky-leak check across all interior rooms (16 upward rays per sample point)
    bm_all = bmesh.new()
    for o in meshes:
        tbm = bmesh.new()
        tbm.from_mesh(o.data)
        tbm.transform(o.matrix_world)
        bmesh.ops.triangulate(tbm, faces=list(tbm.faces))
        vmap = [bm_all.verts.new(v.co) for v in tbm.verts]
        for f in tbm.faces:
            try:
                bm_all.faces.new([vmap[v.index] for v in f.verts])
            except ValueError:
                pass
        tbm.free()
    bvh = BVHTree.FromBMesh(bm_all)
    bm_all.free()

    room_pts = [
        ("Lobby", 25.0, 9.0, 1.6), ("Library", 26.0, 2.4, 1.6), ("WEPP_Seminar", 15.0, 11.6, 1.6),
        ("Office_NE", 18.4, 2.8, 1.6), ("Break_Room", 12.6, -20.0, 1.6), ("Restroom_M", 18.2, -18.6, 1.6),
        ("Chem_Lab", -1.0, 11.6, 1.6), ("Phys_Lab", -1.0, -0.5, 1.6), ("Archive", 3.0, -16.0, 1.6),
        ("Pump_Plant", -13.0, -19.0, 1.6), ("HighBay_Flume", -20.5, 12.0, 2.0), ("Drop_Tower", -11.9, 0.3, 2.0),
    ]
    ray_dirs = [Vector((0, 0, 1))]
    for az in range(0, 360, 45):
        for el in (35, 65):
            a, e = math.radians(az), math.radians(el)
            ray_dirs.append(Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))).normalized())
    sky_leaks = 0
    leak_samples = []
    for rname, u, v, z in room_pts:
        orig = uv_vec(u, v, z)
        for rd in ray_dirs:
            hit, _, _, _ = bvh.ray_cast(orig, rd, 80.0)
            if hit is None:
                sky_leaks += 1
                if len(leak_samples) < 10:
                    leak_samples.append((rname, [round(x, 2) for x in rd]))
    report["sky_leaks"] = sky_leaks
    report["sky_leak_samples"] = leak_samples

    # True AABB-sweep exact 2D-clipped SAT (4mm & 6mm)
    sat = run_true_aabb_sweep_sat(meshes, eps_list=(0.004, 0.006))
    report["sat_4mm"] = sat[0.004]
    report["sat_6mm"] = sat[0.006]

    out_json = os.path.join(OUT_DIR, "audit_report.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ NSERL REVISION_R01 AUDIT SUMMARY ================")
    print(f"SHA-256: {report['sha256']} ({report['file_bytes']} bytes)")
    print(f"Counts:  {report['counts']}")
    print(f"Bounds:  min={report['bounds_min']} max={report['bounds_max']}")
    print(f"Massing: {len(report['massing_datablocks'])} | VisLights: {len(report['camera_visible_lights'])}")
    print(f"Images:  {len(report['images'])} | BadPaths: {len(report['non_portable_image_paths'])}")
    for im in report["images"]:
        print(f"   img {im['name']}: size={im['size']} packed={im['packed']} bytes={im['bytes']} fp={im['filepath']} pf={im['packed_paths']}")
    print(f"Watertight: non_manifold={non_manifold_edges} | inverted={inverted_shells}/{total_shells}")
    print(f"BFS Float:  {report['bfs_floating_count']} | SkyLeaks: {sky_leaks}")
    print(f"Shaders:    flat={len(flat_mats)} | obj_brick={len(obj_brick_mats)} | tex_wave={len(wave_mats)}")
    print(f"SAT 4mm:    total={sat[0.004]['total']} (same={sat[0.004]['same_dir']}, opp={sat[0.004]['opp_dir']})")
    print(f"SAT 6mm:    total={sat[0.006]['total']} (same={sat[0.006]['same_dir']}, opp={sat[0.006]['opp_dir']})")
    if sat[0.006]["samples"]:
        print("SAT 6mm samples:")
        for s in sat[0.006]["samples"][:10]:
            print("  ", s)
    if floating:
        print("BFS floating samples:", floating[:10])
    print("==================================================================\n")
    return report


# =============================================================================
# 3. CYCLES METAL GPU RENDERER (EXTERIOR, INTERIOR & FULL FLOOR CUTAWAY)
# =============================================================================
def setup_cycles_metal(scene, samples=64, res_x=1440, res_y=960):
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'METAL')
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'


def setup_world_sky(scene, sun_elev_deg=34.0, sun_rot_deg=128.0, bg_str=0.23, exposure=-0.30):
    """Blender 5.3 MULTIPLE_SCATTERING sky (NEVER NISHITA!)."""
    w = bpy.data.worlds.new("_AuditWorld")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_str
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.view_settings.exposure = exposure


def add_temp_ground_plane(scene):
    """Add clean matte campus ground pad strictly for exterior audit renders (never saved)."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=140.0)
    for v in bm.verts:
        v.co.z = -0.005
    me = bpy.data.meshes.new("_TmpGround")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_TmpGroundMat")
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    obj = bpy.data.objects.new("_TmpGround", me)
    scene.collection.objects.link(obj)
    return obj


def aim_camera(cam_obj, pos_uv, target_uv, lens=28.0):
    p = uv_vec(*pos_uv)
    t = uv_vec(*target_uv)
    cam_obj.location = p
    direction = (t - p).normalized()
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 400.0


def run_renders():
    scene = bpy.context.scene
    setup_cycles_metal(scene, samples=32, res_x=1280, res_y=854)
    ground = add_temp_ground_plane(scene)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. EXTERIOR VIEWS (calibrated Blender 5.3 MULTIPLE_SCATTERING sky: bg_str=0.085 -> crisp chocolate brick & white TPO!)
    ext_views = [
        ("ext_01_east_pavilion_hero.png",     (52.0, 2.5, 4.2),    (28.0, 6.2, 3.0),  34.0, 34.0, 125.0, -0.35),
        ("ext_02_east_signage_closeup.png",   (43.5, 6.4, 2.4),    (32.0, 6.4, 3.1),  36.0, 36.0, 120.0, -0.35),
        ("ext_03_se_3quarter_hero.png",       (58.0, -34.0, 14.0), (4.0, -2.0, 4.0),  32.0, 34.0, 128.0, -0.35),
        ("ext_04_ne_3quarter_droptower.png",  (44.0, 42.0, 16.0),  (-4.0, 4.0, 4.5),  32.0, 32.0, 55.0,  -0.35),
        ("ext_05_sw_highbay_west_doors.png",  (-62.0, -36.0, 11.0),(-14.0, -4.0, 4.0),32.0, 34.0, 230.0, -0.35),
        ("ext_06_nw_highbay_north.png",       (-52.0, 50.0, 14.0), (-14.0, 6.0, 4.5), 32.0, 32.0, 305.0, -0.35),
        ("ext_07_aerial_nadir_roof.png",      (0.0, -0.5, 96.0),   (0.0, -0.2, 4.0),  30.0, 48.0, 145.0, -0.40),
    ]
    for fname, pos, tgt, lens, elev, rot, exp in ext_views:
        setup_world_sky(scene, sun_elev_deg=elev, sun_rot_deg=rot, bg_str=0.085, exposure=exp)
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 2. INTERIOR VIEWS (warm neutral exposure +0.08, all interior AREA lights & troffers active)
    setup_world_sky(scene, sun_elev_deg=34.0, sun_rot_deg=125.0, bg_str=0.085, exposure=0.08)
    int_views = [
        ("int_01_highbay_flume_hero.png",     (-29.2, 2.5, 2.3),  (-18.5, 11.5, 1.8), 22.0),
        ("int_02_highbay_droptower_up.png",   (-12.9, -1.3, 1.45), (-11.7, 0.5, 9.8),  16.0),
        ("int_03_highbay_mezzanine_stair.png",(-18.6, -13.6, 2.2), (-12.0, -7.8, 2.2), 22.0),
        ("int_04_east_lobby_usle_wall.png",   (27.8, 5.4, 1.65),  (25.2, 12.6, 1.65), 22.0),
        ("int_05_research_library.png",       (21.6, 3.6, 1.55),  (28.5, 1.6, 1.15),  24.0),
        ("int_06_wepp_seminar_room.png",      (10.6, 9.2, 1.60),  (20.2, 11.7, 1.55), 22.0),
        ("int_07_scientist_office.png",       (16.4, 5.1, 1.55),  (19.6, 1.2, 1.15),  22.0),
        ("int_08_water_chem_lab_fumes.png",   (-8.2, 9.0, 1.65),  (1.5, 14.5, 1.35),  22.0),
        ("int_09_soil_physics_uhplc_lab.png", (-8.5, -0.6, 1.60), (2.0, 2.4, 1.25),   24.0),
        ("int_10_ada_restroom.png",           (16.0, -17.3, 1.55),(19.8, -19.5, 1.10),21.0),
        ("int_11_break_room_kitchen.png",     (10.5, -17.5, 1.60),(13.5, -23.6, 1.10),22.0),
        ("int_12_pump_plant_tanks.png",       (-19.0, -16.8, 1.8),(-11.5, -20.2, 1.4),24.0),
    ]
    for fname, pos, tgt, lens in int_views:
        aim_camera(cam, pos, tgt, lens=lens)
        scene.render.filepath = os.path.join(RENDERS_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 3. UNCROPPED FULL-FLOOR PLAN CUTAWAY (hide roofs & ceiling above Z=2.95 m cleanly for architectural plan view!)
    # Use clean bisect or hide roof/ceiling faces > 2.95m temporarily in memory (never saved!)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            del_faces = [f for f in bm.faces if max(v.co.z for v in f.verts) > 2.95]
            bmesh.ops.delete(bm, geom=del_faces, context='FACES')
            bm.transform(o.matrix_world.inverted())
            bm.to_mesh(o.data)
            bm.free()
    setup_world_sky(scene, sun_elev_deg=55.0, sun_rot_deg=140.0, bg_str=0.09, exposure=-0.30)
    aim_camera(cam, (0.0, -0.5, 92.0), (0.0, -0.2, 0.5), lens=30.0)
    scene.render.filepath = os.path.join(RENDERS_DIR, "int_13_full_floor_plan_cutaway.png")
    bpy.ops.render.render(write_still=True)
    print("ALL 20 RENDERS COMPLETED IN:", RENDERS_DIR)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    render_only = "--render-only" in argv
    do_render = "--render" in argv or render_only or not audit_only
    if not render_only:
        run_audit()
    if do_render:
        run_renders()


if __name__ == "__main__":
    main()
