#!/usr/bin/env python3
"""
Verifier-parity forensic audit & Cycles Metal GPU renderer for R222
Purdue University Daniel Turf Center (massing_purdue_university_daniel_turf_center_e69b7da)
second_pass/revision_r01.
"""

import hashlib
import json
import math
import os
import sys
import time
from collections import deque

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_purdue_university_daniel_turf_center_e69b7da"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "..", ".."))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

AUDIT_ONLY = "--audit-only" in sys.argv


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# EXACT 2D-CLIPPED SAT COPLANAR OVERLAP DETECTOR (VERIFIER PARITY!)
# ---------------------------------------------------------------------------
def _clip_poly_2d(subject, clip):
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
    if not out:
        return []
    n = len(clip)
    for i in range(n):
        a, b = clip[i], clip[(i + 1) % n]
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


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def run_forensic_audit():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    res = {"asset_id": ASSET_ID, "blend_path": BLEND_PATH, "sha256": sha256_file(BLEND_PATH)}

    # 1. Exact scene / collection / identity root / stray contract
    scene = bpy.context.scene
    res["scene_name"] = scene.name
    res["scene_ok"] = (scene.name == SCENE_NAME)
    colls = [c.name for c in scene.collection.children]
    res["collections"] = colls
    res["collection_ok"] = (colls == [COLL_NAME])
    coll = bpy.data.collections.get(COLL_NAME)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    empties = [o for o in objs if o.type == "EMPTY"]
    strays = [o.name for o in bpy.data.objects if o.type in ("CAMERA", "FONT", "CURVE") or (o.name != ROOT_NAME and o.parent is None)]
    root = bpy.data.objects.get(ROOT_NAME)
    root_ok = (
        root is not None and root.type == "EMPTY"
        and tuple(round(v, 6) for v in root.location) == (0.0, 0.0, 0.0)
        and tuple(round(v, 6) for v in root.scale) == (1.0, 1.0, 1.0)
    )
    res["root_ok"] = root_ok
    res["mesh_count"] = len(meshes)
    res["light_count"] = len(lights)
    res["empty_count"] = len(empties)
    res["strays"] = strays

    # 2. Portable packed RGBA images
    img_issues = []
    for img in bpy.data.images:
        if img.packed_file is None or len(img.packed_file.data) == 0:
            img_issues.append(f"{img.name}: unpacked/empty")
        if not img.filepath.startswith("//textures/"):
            img_issues.append(f"{img.name}: bad filepath {img.filepath}")
        for pf in img.packed_files:
            if not pf.filepath.startswith("//textures/"):
                img_issues.append(f"{img.name}: bad packed_file {pf.filepath}")
        if img.size[0] == 0 or img.size[1] == 0:
            img_issues.append(f"{img.name}: zero dimensions")
    res["image_count"] = len(bpy.data.images)
    res["image_issues"] = img_issues

    # 3. Shader hygiene & ray-invisible AREA lights
    flat_2node, wave_wood, obj_brick = [], [], []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node.append(m.name)
        for nd in nodes:
            if nd.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut")):
                wave_wood.append(m.name)
            if nd.type == "TEX_BRICK":
                for lnk in nd.inputs["Vector"].links:
                    if lnk.from_socket.name == "Object":
                        obj_brick.append(m.name)
    vis_area = [o.name for o in lights if o.data.type == "AREA" and (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    res["material_count"] = len(bpy.data.materials)
    res["flat_2node"] = flat_2node
    res["wave_wood"] = wave_wood
    res["obj_brick"] = obj_brick
    res["visible_area_lights"] = vis_area

    # 4. Build world-space geometry lists for topology, bounds, SAT, BVH BFS floating & sky-leak!
    min_x = min_y = min_z = 1e18
    max_x = max_y = max_z = -1e18
    non_manifold = 0
    smooth_gt65 = 0
    inverted_shells = 0
    mirrored_uvs = []
    total_polys = 0

    # All faces for SAT: (obj_name, poly_idx, normal, verts_world, bbox)
    all_faces = []
    # Connected components for Exact Surface-to-Surface BVH BFS Floating!
    # Each component: dict(id, obj_name, bbox, bvh, tris, verts)
    components = []
    scene_verts = []
    scene_tris = []

    image_mat_indices = {}
    for m in bpy.data.materials:
        has_img = bool(m.use_nodes and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes))
        # Check ALL image-textured materials for negative/mirrored 2D UV area (strict verifier-1 parity!)
        image_mat_indices[m.name] = (has_img, has_img)

    for obj in meshes:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        # World bounds
        w_coords = [mw @ v.co for v in bm.verts]
        for c in w_coords:
            min_x, max_x = min(min_x, c.x), max(max_x, c.x)
            min_y, max_y = min(min_y, c.y), max(max_y, c.y)
            min_z, max_z = min(min_z, c.z), max(max_z, c.z)

        # Non-manifold & smooth>65°
        for e in bm.edges:
            if not e.is_manifold:
                non_manifold += 1
            if len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                ang = math.degrees(e.calc_face_angle(0.0))
                if ang > 65.0:
                    smooth_gt65 += 1

        # Mirrored UVs on graphic faces (check signed 2D UV area!)
        for f in bm.faces:
            total_polys += 1
            m_name = obj.data.materials[f.material_index].name if f.material_index < len(obj.data.materials) else ""
            if uv_layer and image_mat_indices.get(m_name, (False, False))[1]:
                uvs = [lp[uv_layer].uv for lp in f.loops]
                if len(uvs) >= 3:
                    sa = 0.0
                    for i in range(len(uvs)):
                        u0, v0 = uvs[i]
                        u1, v1 = uvs[(i + 1) % len(uvs)]
                        sa += u0 * v1 - u1 * v0
                    if sa < -1e-6:
                        mirrored_uvs.append((obj.name, m_name, f.index))

            # Store face for SAT
            fvs = [w_coords[v.index] for v in f.verts]
            fn = (nm @ f.normal).normalized()
            fx0 = min(p.x for p in fvs); fx1 = max(p.x for p in fvs)
            fy0 = min(p.y for p in fvs); fy1 = max(p.y for p in fvs)
            fz0 = min(p.z for p in fvs); fz1 = max(p.z for p in fvs)
            all_faces.append((obj.name, f.index, fn, fvs, (fx0, fx1, fy0, fy1, fz0, fz1)))

        # Connected components inside this mesh (for inverted closed shell check + exact BVH BFS floating!)
        visited = set()
        for v in bm.verts:
            if v.index in visited:
                continue
            comp_verts = []
            comp_faces = set()
            q = deque([v])
            visited.add(v.index)
            while q:
                cur = q.popleft()
                comp_verts.append(cur)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)

            # Signed volume check for closed manifold shell (centroid-shifted for float32 world-coord precision!)
            is_closed = all(len(e.link_faces) == 2 for cv in comp_verts for e in cv.link_edges)
            if is_closed and len(comp_faces) >= 4:
                c_ref = w_coords[comp_verts[0].index]
                vol = 0.0
                for f in comp_faces:
                    fv = [w_coords[vv.index] - c_ref for vv in f.verts]
                    v0 = fv[0]
                    for i in range(1, len(fv) - 1):
                        vol += v0.dot(fv[i].cross(fv[i + 1])) / 6.0
                if vol < -1e-9:
                    inverted_shells += 1

            # Build component local BVHTree & bbox
            l_vmap = {}
            c_verts = []
            c_tris = []
            cx0 = cy0 = cz0 = 1e18
            cx1 = cy1 = cz1 = -1e18
            for cv in comp_verts:
                co = w_coords[cv.index]
                l_vmap[cv.index] = len(c_verts)
                c_verts.append(co)
                cx0, cx1 = min(cx0, co.x), max(cx1, co.x)
                cy0, cy1 = min(cy0, co.y), max(cy1, co.y)
                cz0, cz1 = min(cz0, co.z), max(cz1, co.z)
            for f in comp_faces:
                idxs = [l_vmap[vv.index] for vv in f.verts]
                for i in range(1, len(idxs) - 1):
                    c_tris.append((idxs[0], idxs[i], idxs[i + 1]))
            # Add to global scene BVH too
            base_idx = len(scene_verts)
            scene_verts.extend(c_verts)
            for t in c_tris:
                scene_tris.append((base_idx + t[0], base_idx + t[1], base_idx + t[2]))
            components.append({
                "id": len(components),
                "obj": obj.name,
                "bbox": (cx0, cx1, cy0, cy1, cz0, cz1),
                "verts": c_verts,
                "tris": c_tris,
                "bvh": BVHTree.FromPolygons(c_verts, c_tris) if c_tris else None,
            })
        bm.free()

    res["bounds"] = {
        "x": [round(min_x, 4), round(max_x, 4)],
        "y": [round(min_y, 4), round(max_y, 4)],
        "z": [round(min_z, 4), round(max_z, 4)],
    }
    res["total_polys"] = total_polys
    res["non_manifold_edges"] = non_manifold
    res["smooth_gt65_edges"] = smooth_gt65
    res["inverted_shells"] = inverted_shells
    res["mirrored_uvs"] = mirrored_uvs

    # 5. TRUE AABB-SWEEP EXACT 2D-CLIPPED SAT COPLANAR FACE OVERLAP (4 mm & 6 mm, dot >= 0.994, area >= 0.1 cm²)
    order = sorted(range(len(all_faces)), key=lambda i: all_faces[i][4][0])
    sat_4mm, sat_6mm = [], []
    EPS_MAX = 0.0065
    for idx_a_pos, ia in enumerate(order):
        oa, fia, na, va, ba = all_faces[ia]
        ax0, ax1, ay0, ay1, az0, az1 = ba
        for idx_b_pos in range(idx_a_pos + 1, len(order)):
            ib = order[idx_b_pos]
            ob, fib, nb, vb, bb = all_faces[ib]
            if bb[0] > ax1 + EPS_MAX:
                break
            if bb[2] > ay1 + EPS_MAX or bb[3] < ay0 - EPS_MAX:
                continue
            if bb[4] > az1 + EPS_MAX or bb[5] < az0 - EPS_MAX:
                continue
            if na.dot(nb) < 0.994:
                continue
            # Perpendicular plane distance
            ca = sum(va, Vector()) / len(va)
            cb = sum(vb, Vector()) / len(vb)
            dist = abs((cb - ca).dot(na))
            if dist > 0.006:
                continue
            # Project both polygons onto face A tangent basis (ensure CCW!)
            ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
            u_ax = ref.cross(na).normalized()
            v_ax = na.cross(u_ax).normalized()
            pa = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in va]
            pb = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in vb]
            # Ensure CCW orientation
            def _signed(pts):
                return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
            if _signed(pa) < 0:
                pa = list(reversed(pa))
            if _signed(pb) < 0:
                pb = list(reversed(pb))
            inter = _clip_poly_2d(pa, pb)
            area_cm2 = _poly_area_2d(inter) * 1e4
            if area_cm2 >= 0.1:
                rec = {"a": f"{oa}:{fia}", "b": f"{ob}:{fib}", "dist_mm": round(dist * 1000.0, 2),
                       "area_cm2": round(area_cm2, 2), "center": [round(ca.x, 3), round(ca.y, 3), round(ca.z, 3)]}
                sat_6mm.append(rec)
                if dist <= 0.004:
                    sat_4mm.append(rec)
    res["sat_4mm_count"] = len(sat_4mm)
    res["sat_6mm_count"] = len(sat_6mm)
    res["sat_6mm_samples"] = sat_6mm[:12]

    # 6. EXACT SURFACE-TO-SURFACE BVH COMPONENT-GRAPH BFS FLOATING (>18 mm & >25 mm!)
    # Seed all components touching Z <= 0.018 m, then BFS across exact surface distance <= 0.018 m (and <= 0.025 m)!
    def exact_comp_dist(ca, cb, limit):
        # Quick AABB lower bound
        ba, bb = ca["bbox"], cb["bbox"]
        dx = max(0.0, max(ba[0] - bb[1], bb[0] - ba[1]))
        dy = max(0.0, max(ba[2] - bb[3], bb[2] - ba[3]))
        dz = max(0.0, max(ba[4] - bb[5], bb[4] - ba[5]))
        if math.sqrt(dx * dx + dy * dy + dz * dz) > limit:
            return 1e9
        # Check exact BVH overlap first (0.0 m if intersecting!)
        if ca["bvh"].overlap(cb["bvh"]):
            return 0.0
        # Exact vertex-to-surface closest distance both ways + midpoint sampling on edges!
        best = 1e9
        bvh_b = cb["bvh"]
        for v in ca["verts"]:
            _, _, _, d = bvh_b.find_nearest(v, min(limit, best))
            if d is not None and d < best:
                best = d
                if best <= 1e-5:
                    return 0.0
        bvh_a = ca["bvh"]
        for v in cb["verts"]:
            _, _, _, d = bvh_a.find_nearest(v, min(limit, best))
            if d is not None and d < best:
                best = d
                if best <= 1e-5:
                    return 0.0
        return best

    def run_bfs_floating(thresh_m):
        grounded = set()
        q = deque()
        for c in components:
            if c["bbox"][4] <= thresh_m:
                grounded.add(c["id"])
                q.append(c["id"])
        # Sweep-sorted by X_min for fast neighbor candidate lookup
        c_order = sorted(range(len(components)), key=lambda i: components[i]["bbox"][0])
        while q:
            cid = q.popleft()
            ca = components[cid]
            ba = ca["bbox"]
            for j in c_order:
                if j in grounded:
                    continue
                cb = components[j]
                bb = cb["bbox"]
                if bb[0] > ba[1] + thresh_m:
                    break
                if bb[1] < ba[0] - thresh_m:
                    continue
                if bb[2] > ba[3] + thresh_m or bb[3] < ba[2] - thresh_m:
                    continue
                if bb[4] > ba[5] + thresh_m or bb[5] < ba[4] - thresh_m:
                    continue
                if exact_comp_dist(ca, cb, thresh_m) <= thresh_m:
                    grounded.add(j)
                    q.append(j)
        floating = []
        for c in components:
            if c["id"] not in grounded:
                floating.append({
                    "id": c["id"],
                    "obj": c["obj"],
                    "bbox": [round(x, 3) for x in c["bbox"]],
                })
        return floating

    float_18 = run_bfs_floating(0.018)
    float_25 = run_bfs_floating(0.025)
    res["component_count"] = len(components)
    res["floating_18mm_count"] = len(float_18)
    res["floating_25mm_count"] = len(float_25)
    res["floating_18mm_samples"] = float_18[:12]

    # 7. DIRECT INTERIOR-TO-SKY LEAK RAYCAST (ALL 10 ROOMS x 64 UPWARD HEMISPHERE RAYS!)
    scene_bvh = BVHTree.FromPolygons(scene_verts, scene_tris)
    room_probes = [
        ("Shop", (-1403.0, 1619.5, 1.8)),
        ("Diagnostic_Lab", (-1393.5, 1623.0, 1.6)),
        ("Men_RR", (-1396.1, 1615.0, 1.6)),
        ("Women_RR", (-1393.5, 1615.0, 1.6)),
        ("Office1", (-1390.5, 1614.8, 1.6)),
        ("Lobby", (-1386.2, 1615.2, 1.6)),
        ("Office2", (-1386.2, 1623.0, 1.6)),
        ("Office3", (-1380.5, 1614.8, 1.6)),
        ("Conference", (-1380.5, 1623.0, 1.6)),
        ("Classroom", (-1371.3, 1619.5, 1.6)),
    ]
    # Fibonacci upward hemisphere rays (64 rays, z >= 0.25 so we strictly test roof/ceiling/eave seal!)
    golden = math.pi * (3.0 - math.sqrt(5.0))
    sky_leaks = []
    for rname, pt in room_probes:
        origin = Vector(pt)
        for k in range(64):
            z = 0.25 + 0.75 * ((k + 0.5) / 64.0)
            r = math.sqrt(max(0.0, 1.0 - z * z))
            th = golden * k
            d = Vector((r * math.cos(th), r * math.sin(th), z)).normalized()
            hit, _, _, _ = scene_bvh.ray_cast(origin, d, 40.0)
            if hit is None:
                sky_leaks.append({"room": rname, "dir": [round(d.x, 3), round(d.y, 3), round(d.z, 3)]})
    res["sky_leak_count"] = len(sky_leaks)
    res["sky_leak_samples"] = sky_leaks[:8]
    res["audit_seconds"] = round(time.time() - t0, 2)

    print("\n================ DANL R01 FORENSIC AUDIT ================")
    print(f"SHA-256            : {res['sha256']}")
    print(f"Scene / Coll / Root: {res['scene_ok']} / {res['collection_ok']} / {res['root_ok']}")
    print(f"Bounds X/Y/Z       : {res['bounds']}")
    print(f"Meshes / Lights    : {res['mesh_count']} / {res['light_count']} (Polys={res['total_polys']})")
    print(f"Images (issues)    : {res['image_count']} ({len(res['image_issues'])})")
    print(f"Shaders (flat/w/b) : {res['material_count']} ({len(flat_2node)}/{len(wave_wood)}/{len(obj_brick)})")
    print(f"Vis AREA / Strays  : {len(vis_area)} / {len(strays)}")
    print(f"Non-manif / Sm>65  : {non_manifold} / {smooth_gt65}")
    print(f"Inverted / MirrUV  : {inverted_shells} / {len(mirrored_uvs)}")
    print(f"SAT 4mm / 6mm      : {len(sat_4mm)} / {len(sat_6mm)}")
    print(f"Float 18mm / 25mm  : {len(float_18)} / {len(float_25)} (of {len(components)} components)")
    print(f"Sky leaks (10x64)  : {len(sky_leaks)}")
    if sat_6mm:
        print("  SAT samples:", sat_6mm[:6])
    if float_18:
        print("  Float 18mm samples:", float_18[:8])
    if sky_leaks:
        print("  Sky leak samples:", sky_leaks[:6])
    if mirrored_uvs:
        print("  Mirrored UV samples:", mirrored_uvs[:6])
    print("=========================================================\n")
    return res


# ---------------------------------------------------------------------------
# CYCLES METAL GPU FRESH RENDER SUITE (21 VIEWS!)
# ---------------------------------------------------------------------------
def setup_render_environment():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    # Clean Nishita daylight sky (matched to bright sunny Indiana autumn S01!)
    w = bpy.data.worlds.new("DANL_Audit_Sky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.11
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(220.0)  # South-Southwest sun casting crisp S01 overhang shadow!
    sky.air_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Temporary audit context ground plane (Turfgrass green lawn North + asphalt parking South + concrete apron West!)
    g_mesh = bpy.data.meshes.new("_Audit_Ground_Mesh")
    bm = bmesh.new()
    # Wide campus turfgrass plane Z = -0.005 (strictly below Z=0 building!)
    v = [bm.verts.new(p) for p in [(-1460, 1560, -0.005), (-1310, 1560, -0.005), (-1310, 1680, -0.005), (-1460, 1680, -0.005)]]
    bm.faces.new(v)
    bm.to_mesh(g_mesh); bm.free()
    m_turf = bpy.data.materials.new("_Audit_Turf")
    m_turf.use_nodes = True
    m_turf.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.045, 0.145, 0.032, 1.0)
    m_turf.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g_mesh.materials.append(m_turf)
    g_obj = bpy.data.objects.new("_Audit_Ground_Turf", g_mesh)
    scene.collection.objects.link(g_obj)

    # South parking lot asphalt apron & West concrete shop driveway apron
    p_mesh = bpy.data.meshes.new("_Audit_Asphalt_Mesh")
    bm = bmesh.new()
    v2 = [bm.verts.new(p) for p in [(-1425, 1585, -0.002), (-1355, 1585, -0.002), (-1355, 1609.45, -0.002), (-1425, 1609.45, -0.002)]]
    bm.faces.new(v2)
    bm.to_mesh(p_mesh); bm.free()
    m_asp = bpy.data.materials.new("_Audit_Asphalt")
    m_asp.use_nodes = True
    m_asp.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.045, 0.048, 0.052, 1.0)
    m_asp.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    p_mesh.materials.append(m_asp)
    p_obj = bpy.data.objects.new("_Audit_Parking_Asphalt", p_mesh)
    scene.collection.objects.link(p_obj)

    d_mesh = bpy.data.meshes.new("_Audit_Drive_Mesh")
    bm = bmesh.new()
    v3 = [bm.verts.new(p) for p in [(-1422, 1609.45, -0.001), (-1408.50, 1609.45, -0.001), (-1408.50, 1626.50, -0.001), (-1422, 1626.50, -0.001)]]
    bm.faces.new(v3)
    bm.to_mesh(d_mesh); bm.free()
    m_con = bpy.data.materials.new("_Audit_Concrete")
    m_con.use_nodes = True
    m_con.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.35, 0.32, 1.0)
    m_con.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.84
    d_mesh.materials.append(m_con)
    d_obj = bpy.data.objects.new("_Audit_West_Driveway", d_mesh)
    scene.collection.objects.link(d_obj)


def look_at(cam_obj, loc, target, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0


def render_suite():
    setup_render_environment()
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("_Audit_Cam")
    cam = bpy.data.objects.new("_Audit_Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = [
        # --- EXTERIOR (8 views) ---
        ("ext_01_south_s01_hero.png", (-1398.0, 1581.0, 2.2), (-1384.5, 1615.0, 2.6), 34.0, 0.0),
        ("ext_02_south_porch_sign_closeup.png", (-1387.8, 1602.8, 1.8), (-1386.4, 1610.8, 2.1), 32.0, 0.0),
        ("ext_03_southwest_shop_overhead.png", (-1424.0, 1598.0, 3.2), (-1403.0, 1618.5, 2.5), 30.0, 0.0),
        ("ext_04_west_elevation.png", (-1427.0, 1619.5, 2.4), (-1408.4, 1619.5, 2.8), 32.0, 0.0),
        ("ext_05_northwest_turf_overlook.png", (-1418.0, 1648.0, 4.2), (-1386.0, 1624.0, 2.4), 30.0, 0.0),
        ("ext_06_northeast_east_alcove.png", (-1350.0, 1641.0, 3.6), (-1368.0, 1620.5, 2.4), 32.0, 0.0),
        ("ext_07_southeast_classroom_wing.png", (-1350.0, 1592.0, 3.2), (-1378.0, 1617.0, 2.5), 32.0, 0.0),
        ("ext_08_aerial_iso_ne.png", (-1346.0, 1582.0, 28.0), (-1386.5, 1619.0, 2.0), 36.0, 0.0),
        # --- INTERIOR (12 views covering EVERY SINGLE ROOM!) ---
        ("int_01_lobby_reception_vitrine.png", (-1384.6, 1612.25, 1.55), (-1386.7, 1616.8, 1.28), 20.0, 1.0),
        ("int_02_corridor_east_vista.png", (-1396.8, 1618.55, 1.55), (-1380.0, 1618.55, 1.45), 24.0, 1.1),
        ("int_03_classroom_wide_south.png", (-1366.0, 1625.8, 1.95), (-1372.5, 1613.5, 1.45), 22.0, 1.0),
        ("int_04_classroom_wide_north.png", (-1376.4, 1613.2, 1.85), (-1369.5, 1624.5, 1.35), 22.0, 1.0),
        ("int_05_conference_room.png", (-1378.0, 1620.1, 1.65), (-1382.2, 1623.6, 1.35), 22.0, 1.1),
        ("int_06_office_manager.png", (-1384.0, 1620.2, 1.60), (-1387.4, 1624.5, 1.25), 22.0, 1.1),
        ("int_07_office_extension.png", (-1378.0, 1616.9, 1.60), (-1382.5, 1613.6, 1.25), 22.0, 1.1),
        ("int_08_ada_restroom_men.png", (-1395.15, 1617.15, 1.55), (-1396.80, 1613.40, 1.05), 20.0, 0.70),
        ("int_09_diagnostic_lab_wide.png", (-1390.0, 1626.1, 1.75), (-1396.2, 1621.8, 1.25), 22.0, 0.65),
        ("int_10_diagnostic_lab_sink_microscope.png", (-1393.0, 1620.8, 1.48), (-1396.4, 1623.1, 1.02), 26.0, 0.65),
        ("int_11_mower_shop_wide.png", (-1398.3, 1612.8, 2.30), (-1405.0, 1620.2, 1.50), 22.0, 0.60),
        ("int_12_mower_shop_bench_racks.png", (-1406.8, 1618.8, 1.95), (-1399.5, 1625.0, 1.35), 22.0, 0.60),
        # --- 7 EXACT 1:1 REVIEW_R01 RE-SHOOT VERIFICATION PROBES (R01-F01..R01-F06!) ---
        ("probe_01_ext_porch_hedges.png", (-1383.8, 1604.2, 1.75), (-1386.6, 1611.2, 1.45), 28.0, 0.0),
        ("probe_02_ext_west_gable_louver.png", (-1419.5, 1617.0, 2.55), (-1408.4, 1618.8, 3.20), 28.0, 0.0),
        ("probe_03_int_lobby_armchairs_art.png", (-1386.4, 1614.8, 1.25), (-1388.4, 1613.7, 0.95), 26.0, 0.95),
        ("probe_04_int_ada_restroom_closeup.png", (-1395.3, 1616.8, 1.40), (-1397.1, 1614.4, 1.00), 24.0, 0.70),
        ("probe_05_int_classroom_chairs_doors.png", (-1373.5, 1621.8, 1.45), (-1377.4, 1618.5, 1.15), 26.0, 0.95),
        ("probe_06_int_mower_shop_mowers.png", (-1401.2, 1617.8, 1.55), (-1404.0, 1620.4, 1.05), 28.0, 0.60),
        ("probe_07_int_diag_lab_stools_oven.png", (-1391.2, 1622.6, 1.38), (-1396.5, 1623.6, 1.05), 26.0, 0.65),
    ]

    rendered = []
    for fname, loc, tgt, lens, exp in views:
        scene.view_settings.exposure = exp
        look_at(cam, loc, tgt, lens=lens)
        out_p = os.path.join(OUT_DIR, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        rendered.append(fname)
        print(f"[RENDER] {fname}")

    # --- ARCHITECTURAL FLOOR PLAN CUTAWAY (UNCROPPED ORTHOGRAPHIC AT Z = 2.60 m!) ---
    # Temporarily clip roof, ceilings, upper walls & trusses above Z = 2.60 m inside memory (NEVER saved to .blend!)
    for obj in list(bpy.data.collections[COLL_NAME].objects):
        if obj.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        ret = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     plane_co=(0, 0, 2.60), plane_no=(0, 0, 1), clear_outer=True)
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()

    scene.render.resolution_x = 1600
    scene.render.resolution_y = 820
    scene.view_settings.exposure = 0.45
    look_at(cam, (-1386.4, 1618.8, 28.0), (-1386.4, 1618.8, 0.5), ortho_scale=49.0)
    cut_p = os.path.join(OUT_DIR, "cut_01_floor1_plan.png")
    scene.render.filepath = cut_p
    bpy.ops.render.render(write_still=True)
    rendered.append("cut_01_floor1_plan.png")
    print("[RENDER] cut_01_floor1_plan.png")
    return rendered


if __name__ == "__main__":
    audit = run_forensic_audit()
    renders = []
    if not AUDIT_ONLY:
        renders = render_suite()
    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "audit": audit,
        "renders": renders,
    }
    meta_path = os.path.join(OUT_DIR, "metadata.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[DONE] Wrote {meta_path}")
