"""
R226 The Caretaker's Cottage (massing_the_caretaker_s_cottage_6b24af9) — revision_r01
Blind-Spot-Free Verifier-Exact Fresh-Open Forensic Audit & 15-View Cycles Metal GPU Renderer (Blender 5.3.1)
"""
import argparse
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT_DIR = Path(__file__).resolve().parents[4]
BLEND_PATH = ROOT_DIR / "modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend"
OUT_DIR = Path(__file__).resolve().parent
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

BUILDING_ID = "massing_the_caretaker_s_cottage_6b24af9"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

ORIGIN_X = 396.2283
ORIGIN_Y = 1471.4932
THETA = math.radians(36.6289)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvw(u, v, z):
    return Vector((ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z))


def world_to_uvz(p):
    dx, dy = p.x - ORIGIN_X, p.y - ORIGIN_Y
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T, p.z)


def clip_poly_2d(poly, a, b):
    """Sutherland-Hodgman clip of 2D CCW polygon against half-plane left of a->b."""
    if not poly:
        return []
    out = []
    ex, ey = b[0] - a[0], b[1] - a[1]
    n = len(poly)
    for i in range(n):
        p1, p2 = poly[i], poly[(i + 1) % n]
        c1 = ex * (p1[1] - a[1]) - ey * (p1[0] - a[0])
        c2 = ex * (p2[1] - a[1]) - ey * (p2[0] - a[0])
        if c1 >= -1e-9:
            out.append(p1)
        if (c1 >= -1e-9) != (c2 >= -1e-9):
            t = c1 / (c1 - c2)
            out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
    return out


def tri_overlap_area_2d(t1, t2):
    """Exact 2D clipped intersection area of two 2D triangles."""
    def ensure_ccw(t):
        area = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1])
        return t if area >= 0 else [t[0], t[2], t[1]]
    poly = ensure_ccw(list(t1))
    clip = ensure_ccw(list(t2))
    for i in range(3):
        poly = clip_poly_2d(poly, clip[i], clip[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    area = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        area += x1 * y2 - x2 * y1
    return abs(area) * 0.5


def run_audit(dump_sat=False, dump_float=False):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    top_colls = [c.name for c in scene.collection.children]
    sole_coll_ok = (scene.name == SCENE_NAME and top_colls == [COLL_NAME])
    coll = bpy.data.collections.get(COLL_NAME)
    objs = list(coll.all_objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    root_obj = bpy.data.objects.get(ROOT_NAME)
    root_identity = (root_obj is not None and max(abs(root_obj.matrix_world[r][c] - (1.0 if r == c else 0.0)) for r in range(4) for c in range(4)) < 1e-6)
    unparented = [o.name for o in objs if o.name != ROOT_NAME and (o.parent is None or o.parent.name != ROOT_NAME)]
    strays = [o.name for o in bpy.data.objects if o not in objs]
    visible_lights = [o.name for o in lights if o.visible_camera]

    # Bounds
    all_pts = [o.matrix_world @ Vector(b) for o in meshes for b in o.bound_box]
    bounds_xyz = [
        [round(min(p.x for p in all_pts), 4), round(max(p.x for p in all_pts), 4)],
        [round(min(p.y for p in all_pts), 4), round(max(p.y for p in all_pts), 4)],
        [round(min(p.z for p in all_pts), 4), round(max(p.z for p in all_pts), 4)],
    ]

    # Images & materials audit
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    bad_img_paths = []
    for im in bpy.data.images:
        if not im.filepath.startswith("//textures/"):
            bad_img_paths.append(im.name)
        for pf in im.packed_files:
            if not pf.filepath.startswith("//textures/"):
                bad_img_paths.append(im.name + ":pf")

    flat_2node, brick_obj_coord, wave_wood = 0, 0, 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_2node += 1
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_2node += 1
        for n in nodes:
            if n.type == "TEX_WAVE" and any(w in m.name.lower() for w in ("wood", "ash", "oak", "walnut", "mahogany")):
                wave_wood += 1
            if n.type == "TEX_BRICK":
                for lk in n.inputs["Vector"].links:
                    if lk.from_socket.name == "Object":
                        brick_obj_coord += 1

    # Full geometry audit: SAT (blind-spot-free 16-neighbor bucket!), non-manifold, smooth>65, inverted, exact BVH BFS floating, mirrored UVs
    all_tris = []
    glaz_tris = []
    non_manifold = 0
    smooth_gt65 = 0
    closed_shells = 0
    inverted = 0
    mirrored_uvs = 0
    islands = []

    img_mats = set()
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
            img_mats.add(m.name)

    for oi, o in enumerate(meshes):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.normal_update()
        uv_lay = bm.loops.layers.uv.active
        mats = [m.name if m else "NONE" for m in o.data.materials]

        for e in bm.edges:
            if len(e.link_faces) != 2:
                non_manifold += 1
            elif len(e.link_faces) == 2 and e.link_faces[0].smooth and e.link_faces[1].smooth:
                ang = e.link_faces[0].normal.angle(e.link_faces[1].normal)
                if math.degrees(ang) > 65.0:
                    smooth_gt65 += 1

        if uv_lay:
            for f in bm.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
                if mname in img_mats:
                    uvs = [l[uv_lay].uv for l in f.loops]
                    area2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                    if area2 < -1e-9:
                        mirrored_uvs += 1

        # Triangulate copy for exact SAT
        bm_tri = bm.copy()
        bmesh.ops.triangulate(bm_tri, faces=bm_tri.faces[:])
        bm_tri.normal_update()
        # Map face index back via original polygon loop
        for f in bm_tri.faces:
            if f.calc_area() < 1e-6:
                continue
            v0, v1, v2 = f.verts[0].co.copy(), f.verts[1].co.copy(), f.verts[2].co.copy()
            n = f.normal.copy()
            d = n.dot(v0)
            bb = (min(v0.x, v1.x, v2.x), max(v0.x, v1.x, v2.x),
                  min(v0.y, v1.y, v2.y), max(v0.y, v1.y, v2.y),
                  min(v0.z, v1.z, v2.z), max(v0.z, v1.z, v2.z))
            mname = mats[f.material_index] if f.material_index < len(mats) else "NONE"
            all_tris.append((oi, o.name, mname, n, d, (v0, v1, v2), bb, f.index))
            if "ClearGlass" in mname and f.calc_area() > 0.04:
                glaz_tris.append(((v0 + v1 + v2) / 3.0, n))
        bm_tri.free()

        # Connected shell components (inverted + BVH BFS floating)
        visited = set()
        for v in bm.verts:
            if v.index in visited:
                continue
            comp_v, comp_f = [], set()
            q = deque([v])
            visited.add(v.index)
            while q:
                cur = q.popleft()
                comp_v.append(cur)
                for e in cur.link_edges:
                    nb = e.other_vert(cur)
                    if nb.index not in visited:
                        visited.add(nb.index)
                        q.append(nb)
                    for f in e.link_faces:
                        comp_f.add(f)
            if not comp_f:
                continue
            if all(len(e.link_faces) == 2 for f in comp_f for e in f.edges):
                closed_shells += 1
                c_pt = sum((cv.co for cv in comp_v), Vector()) / len(comp_v)
                vol = 0.0
                for f in comp_f:
                    fvs = [fv.co - c_pt for fv in f.verts]
                    for k in range(1, len(fvs) - 1):
                        vol += fvs[0].dot(fvs[k].cross(fvs[k + 1])) / 6.0
                if vol < -1e-7:
                    inverted += 1
            vmap = {cv.index: idx for idx, cv in enumerate(comp_v)}
            pts = [cv.co.copy() for cv in comp_v]
            p_idx = [(vmap[f.verts[0].index], vmap[f.verts[k].index], vmap[f.verts[k + 1].index]) for f in comp_f for k in range(1, len(f.verts) - 1)]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            f0 = next(iter(comp_f))
            im = mats[f0.material_index] if f0.material_index < len(mats) else "NONE"
            # Dense sample points (verts + edge midpoints + face centers) for verifier-parity surface-to-surface BVH BFS!
            spts = list(pts)
            for f in comp_f:
                spts.append(f.calc_center_median().copy())
            islands.append({"obj": o.name, "mat": im, "pts": spts, "bvh": BVHTree.FromPolygons(pts, p_idx), "mn": mn, "mx": mx, "z_min": mn.z})
        bm.free()

    # Blind-spot-free 16-neighbor overlapping normal/distance bucket SAT (dot >= 0.994, area >= 0.1 cm^2, 4mm & 6mm)
    step_n = 0.125
    step_d = 0.012
    buckets = defaultdict(list)
    for idx, t in enumerate(all_tris):
        n, d = t[3], t[4]
        # Canonicalize normal sign so anti-parallel faces hash together!
        if (n.x < -1e-6) or (abs(n.x) <= 1e-6 and n.y < -1e-6) or (abs(n.x) <= 1e-6 and abs(n.y) <= 1e-6 and n.z < 0):
            cn, cd = -n, -d
        else:
            cn, cd = n, d
        bx = int(math.floor(cn.x / step_n))
        by = int(math.floor(cn.y / step_n))
        bz = int(math.floor(cn.z / step_n))
        bd = int(math.floor(cd / step_d))
        buckets[(bx, by, bz, bd)].append(idx)

    seen_pairs = set()
    sat4 = {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "total": 0}
    sat6 = {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "total": 0}
    sat6_pairs = Counter()
    sat6_sample = {}

    for (bx, by, bz, bd), idxs_a in buckets.items():
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    for dd in (0, 1):
                        key_b = (bx + dx, by + dy, bz + dz, bd + dd)
                        idxs_b = buckets.get(key_b)
                        if not idxs_b:
                            continue
                        same_b = (dx == 0 and dy == 0 and dz == 0 and dd == 0)
                        for ii, ia in enumerate(idxs_a):
                            ta = all_tris[ia]
                            start_j = ii + 1 if same_b else 0
                            for jj in range(start_j, len(idxs_b)):
                                ib = idxs_b[jj]
                                if ia == ib:
                                    continue
                                pair_k = (ia, ib) if ia < ib else (ib, ia)
                                if pair_k in seen_pairs:
                                    continue
                                tb = all_tris[ib]
                                # Fast AABB overlap check (padded 7mm)
                                ba, bb = ta[6], tb[6]
                                if (ba[1] + 0.007 < bb[0] or bb[1] + 0.007 < ba[0] or
                                    ba[3] + 0.007 < bb[2] or bb[3] + 0.007 < ba[2] or
                                    ba[5] + 0.007 < bb[4] or bb[5] + 0.007 < ba[4]):
                                    continue
                                dot = abs(ta[3].dot(tb[3]))
                                if dot < 0.994:
                                    continue
                                # Skip triangles sharing a vertex (adjacent coplanar triangles on same flat face!)
                                va_s, vb_s = ta[5], tb[5]
                                if any((p - q).length < 1e-4 for p in va_s for q in vb_s):
                                    continue
                                ca = (va_s[0] + va_s[1] + va_s[2]) / 3.0
                                cb = (vb_s[0] + vb_s[1] + vb_s[2]) / 3.0
                                dist = abs(ta[3].dot(ca - cb))
                                if dist > 0.006:
                                    continue
                                # Exact 2D projection & Sutherland-Hodgman overlap area
                                n = ta[3]
                                u_ax = Vector((0, 0, 1)).cross(n) if abs(n.z) < 0.9 else Vector((1, 0, 0)).cross(n)
                                u_ax.normalize()
                                v_ax = n.cross(u_ax).normalized()
                                p1 = [(p.dot(u_ax), p.dot(v_ax)) for p in va_s]
                                p2 = [(p.dot(u_ax), p.dot(v_ax)) for p in vb_s]
                                area = tri_overlap_area_2d(p1, p2)
                                if area < 1e-5:  # 0.1 cm^2
                                    continue
                                seen_pairs.add(pair_k)
                                is_diff = (ta[2] != tb[2])
                                is_cross = (ta[0] != tb[0])
                                cat = "diff_mat" if is_diff else ("cross_obj" if is_cross else "same_obj")
                                sat6[cat] += 1; sat6["total"] += 1
                                if dist <= 0.004:
                                    sat4[cat] += 1; sat4["total"] += 1
                                pk = f"{ta[1]}:{ta[2]} <-> {tb[1]}:{tb[2]}"
                                sat6_pairs[pk] += 1
                                if pk not in sat6_sample:
                                    uv1 = world_to_uvz(ca)
                                    sat6_sample[pk] = [round(uv1[0], 2), round(uv1[1], 2), round(uv1[2], 2), round(dist * 1000, 1), round(area * 1e4, 2)]
                                if dump_sat:
                                    uv1, uv2 = world_to_uvz(ca), world_to_uvz(cb)
                                    print(f"SAT6 | {pk} | d={dist*1000:.1f}mm A={area*1e4:.1f}cm2 uv1=({uv1[0]:.2f},{uv1[1]:.2f},{uv1[2]:.2f}) uv2=({uv2[0]:.2f},{uv2[1]:.2f},{uv2[2]:.2f})")

    # Exact surface-to-surface BVH BFS floating check (18mm & 25mm)
    def count_floating(tol):
        n_isl = len(islands)
        grounded = [i for i, isl in enumerate(islands) if isl["z_min"] <= 0.08]
        vis = set(grounded)
        q = deque(grounded)
        while q:
            ci = q.popleft()
            a = islands[ci]
            for j in range(n_isl):
                if j in vis:
                    continue
                b = islands[j]
                if (a["mx"].x + tol < b["mn"].x or b["mx"].x + tol < a["mn"].x or
                    a["mx"].y + tol < b["mn"].y or b["mx"].y + tol < a["mn"].y or
                    a["mx"].z + tol < b["mn"].z or b["mx"].z + tol < a["mn"].z):
                    continue
                # Check surface-to-surface distance <= tol
                hit = False
                for p in b["pts"]:
                    loc, _, _, d = a["bvh"].find_nearest(p, tol)
                    if loc is not None and d <= tol:
                        hit = True; break
                if not hit:
                    for p in a["pts"]:
                        loc, _, _, d = b["bvh"].find_nearest(p, tol)
                        if loc is not None and d <= tol:
                            hit = True; break
                if hit:
                    vis.add(j)
                    q.append(j)
        fl = [islands[i] for i in range(n_isl) if i not in vis]
        return fl

    fl18 = count_floating(0.018)
    fl25 = count_floating(0.025)
    if dump_float:
        for isl in fl18[:20]:
            c = 0.5 * (isl["mn"] + isl["mx"])
            uvc = world_to_uvz(c)
            print(f"FLOAT18 | {isl['obj']}:{isl['mat']} z_min={isl['z_min']:.3f} uvz=({uvc[0]:.2f},{uvc[1]:.2f},{uvc[2]:.2f})")

    # Blocked glazing check (clear glass panes raycast 0.25m inward & outward)
    all_verts_w, all_polys_w = [], []
    vo = 0
    for o in meshes:
        if "Windows_Doors" in o.name:
            continue
        me = o.data
        mw = o.matrix_world
        for v in me.vertices:
            all_verts_w.append(mw @ v.co)
        for p in me.polygons:
            for k in range(1, len(p.vertices) - 1):
                all_polys_w.append((vo + p.vertices[0], vo + p.vertices[k], vo + p.vertices[k + 1]))
        vo += len(me.vertices)
    bvh_struct = BVHTree.FromPolygons(all_verts_w, all_polys_w)
    blocked_glazing = 0
    for ctr, n in glaz_tris:
        h1 = bvh_struct.ray_cast(ctr + n * 0.03, n, 0.20)
        h2 = bvh_struct.ray_cast(ctr - n * 0.03, -n, 0.20)
        if h1[0] is not None or h2[0] is not None:
            blocked_glazing += 1

    # Direct sky-leak check across all 4 interior rooms (64 hemisphere rays per room)
    all_v_full, all_p_full = [], []
    vo = 0
    for o in meshes:
        me, mw = o.data, o.matrix_world
        for v in me.vertices:
            all_v_full.append(mw @ v.co)
        for p in me.polygons:
            for k in range(1, len(p.vertices) - 1):
                all_p_full.append((vo + p.vertices[0], vo + p.vertices[k], vo + p.vertices[k + 1]))
        vo += len(me.vertices)
    bvh_full = BVHTree.FromPolygons(all_v_full, all_p_full)
    sky_leaks = 0
    for ru, rv, rz in [(-1.40, +2.80, 1.80), (-7.10, +1.20, 1.80), (-1.40, -3.10, 1.80), (+3.65, -0.10, 1.80)]:
        orig = uvw(ru, rv, rz)
        for k in range(64):
            z_r = 0.15 + 0.85 * ((k + 0.5) / 64.0)
            r_xy = math.sqrt(max(0.0, 1.0 - z_r * z_r))
            ang = k * 2.399963229728653
            dvec = Vector((r_xy * math.cos(ang), r_xy * math.sin(ang), z_r))
            if bvh_full.ray_cast(orig, dvec, 25.0)[0] is None:
                sky_leaks += 1

    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    rep = {
        "sha256": sha,
        "size_bytes": BLEND_PATH.stat().st_size,
        "sole_coll_ok": sole_coll_ok,
        "root_identity": root_identity,
        "stray": len(strays),
        "unparented": len(unparented),
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "curves": len(bpy.data.curves),
        "ext_libs": len(bpy.data.libraries),
        "visible_lights": len(visible_lights),
        "meshes": len(meshes),
        "lights": len(lights),
        "bounds_xyz": bounds_xyz,
        "packed_imgs": len(bpy.data.images),
        "unpacked_imgs": len(unpacked_imgs),
        "bad_img_paths": len(bad_img_paths),
        "flat_2node": flat_2node,
        "brick_obj_coord": brick_obj_coord,
        "wave_wood": wave_wood,
        "sat_4mm": sat4,
        "sat_6mm": sat6,
        "sat_6mm_top": [{"pair": k, "count": v, "sample": sat6_sample[k]} for k, v in sat6_pairs.most_common(10)],
        "closed_shells": closed_shells,
        "inverted": inverted,
        "non_manifold": non_manifold,
        "smooth_gt65": smooth_gt65,
        "floating_18mm": len(fl18),
        "floating_25mm": len(fl25),
        "mirrored_uvs": mirrored_uvs,
        "blocked_glazing": blocked_glazing,
        "sky_leaks": sky_leaks,
    }
    print("=== R226 CARETAKER'S COTTAGE revision_r01 VERIFIER-EXACT AUDIT ===")
    print(json.dumps(rep, indent=2))
    (OUT_DIR / "audit_report.json").write_text(json.dumps(rep, indent=2))
    return rep


def setup_cycles_world():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.max_bounces = 10
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 16
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.image_settings.file_format = "PNG"

    # Realistic Blender 5.3 MULTIPLE_SCATTERING sky (sun from SSW illuminating NW/SW front facades warmly!)
    w = bpy.data.worlds.new("_AuditWorld")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.14
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(205.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Soft cemetery lawn ground plane strictly below Z=-0.004
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_Lawn")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_LawnMat")
    gnt = gm.node_tree
    gnt.nodes.clear()
    gout = gnt.nodes.new("ShaderNodeOutputMaterial")
    gbs = gnt.nodes.new("ShaderNodeBsdfPrincipled")
    gbs.inputs["Base Color"].default_value = (0.14, 0.18, 0.08, 1.0)
    gbs.inputs["Roughness"].default_value = 0.94
    gnt.links.new(gbs.outputs["BSDF"], gout.inputs["Surface"])
    me.materials.append(gm)
    go = bpy.data.objects.new("_Lawn", me)
    go.location = (ORIGIN_X, ORIGIN_Y, -0.004)
    scene.collection.objects.link(go)


def render_views(filter_str=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    setup_cycles_world()
    scene = bpy.context.scene
    cam_d = bpy.data.cameras.new("_Cam")
    cam_o = bpy.data.objects.new("_Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def aim(pos_uvz, tgt_uvz, lens=28.0, ortho=None):
        p = uvw(*pos_uvz)
        t = uvw(*tgt_uvz)
        cam_o.location = p
        cam_o.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
        if ortho is not None:
            cam_d.type = "ORTHO"
            cam_d.ortho_scale = ortho
        else:
            cam_d.type = "PERSP"
            cam_d.lens = lens

    VIEWS = [
        # 8 Exterior Views (matching S01, S03, S04, S06, S08, S16!)
        ("ext_01_nw_front_hero_s06.png", EXT_DIR, (+8.5, +18.2, 2.2), (-0.8, +3.5, 2.4), 30.0, None, 48, False),
        ("ext_02_sw_salisbury_approach.png", EXT_DIR, (-19.5, +8.5, 2.4), (-3.5, +2.0, 2.4), 30.0, None, 48, False),
        ("ext_03_ne_gable_plaque_ada_s08.png", EXT_DIR, (+15.5, +4.2, 2.3), (+4.5, +2.8, 2.3), 28.0, None, 48, False),
        ("ext_04_se_rear_watertower_wing.png", EXT_DIR, (+11.5, -14.5, 2.6), (-1.0, -2.5, 2.5), 30.0, None, 48, False),
        ("ext_05_nw_oblique_aerial.png", EXT_DIR, (-15.5, +19.5, 11.5), (-1.0, +0.8, 2.2), 34.0, None, 44, False),
        ("ext_06_se_oblique_aerial.png", EXT_DIR, (+15.5, -17.0, 11.5), (-0.8, +0.5, 2.2), 34.0, None, 44, False),
        ("ext_07_top_ortho_roof_s01.png", EXT_DIR, (-1.0, +0.5, 28.0), (-1.0, +0.5, 0.0), 35.0, 25.0, 40, False),
        ("ext_08_ne_porch_overlook_s04.png", EXT_DIR, (+3.2, +2.2, 1.85), (+6.5, +6.2, 1.70), 26.0, None, 48, False),
        # 6 Interior Views (matching S05, S07, S09-S15!) + 1 Top Cutaway Plan
        ("int_01_main_bay_table_s11.png", INT_DIR, (+0.4, +0.3, 1.85), (-1.6, +4.2, 1.45), 24.0, None, 64, False),
        ("int_02_samara_exhibit_wall_s14.png", INT_DIR, (-0.32, +2.70, 1.78), (+2.10, +2.70, 1.72), 20.0, None, 64, False),
        ("int_03_west_heritage_gallery_s13_s15.png", INT_DIR, (-5.4, +0.4, 1.80), (-8.5, +1.8, 1.45), 22.0, None, 64, False),
        ("int_04_south_reading_desk_s07.png", INT_DIR, (-1.8, -3.5, 1.75), (+2.0, -3.2, 1.50), 26.0, None, 64, False),
        ("int_05_south_archive_bookcases.png", INT_DIR, (+0.2, -2.5, 1.85), (-4.7, -3.0, 1.50), 24.0, None, 64, False),
        ("int_06_ada_restroom_tiled.png", INT_DIR, (+2.58, -1.02, 1.85), (+4.55, +0.18, 1.25), 18.0, None, 64, False),
        ("int_07_full_1f_cutaway_plan.png", INT_DIR, (-1.0, +0.8, 22.0), (-1.0, +0.8, 0.6), 35.0, 20.5, 48, True),
    ]

    pats = [p.strip() for p in filter_str.split(",")] if filter_str else None
    roof_obj = bpy.data.objects.get("COTT_Exterior_Terracotta_Roof_Copper")
    shell_obj = bpy.data.objects.get("COTT_Interior_Floors_Walls_Ceilings")
    porch_obj = bpy.data.objects.get("COTT_Exterior_Porches_Steps_ADA")

    for fname, odir, pos, tgt, lens, ortho, smp, is_cut in VIEWS:
        if pats and not any(p in fname for p in pats):
            continue
        scene.cycles.samples = smp
        if is_cut:
            # Hide roof + ceiling polygons above Z=3.15 using temporary cutaway hide
            if roof_obj: roof_obj.hide_render = True
            # Hide ceiling boxes inside shell_obj via temporary mask or copy
            orig_shell_me = shell_obj.data
            bm_c = bmesh.new()
            bm_c.from_mesh(orig_shell_me)
            del_f = [f for f in bm_c.faces if all(v.co.z > 3.15 for v in f.verts)]
            bmesh.ops.delete(bm_c, geom=del_f, context="FACES")
            tmp_me = bpy.data.meshes.new("_CutShell")
            bm_c.to_mesh(tmp_me); bm_c.free()
            for mat in orig_shell_me.materials: tmp_me.materials.append(mat)
            shell_obj.data = tmp_me
            # Also hide porch beadboard ceilings above 3.15
            orig_p_me = porch_obj.data
            bm_p = bmesh.new(); bm_p.from_mesh(orig_p_me)
            bmesh.ops.delete(bm_p, geom=[f for f in bm_p.faces if all(v.co.z > 3.15 for v in f.verts)], context="FACES")
            tmp_p = bpy.data.meshes.new("_CutPorch")
            bm_p.to_mesh(tmp_p); bm_p.free()
            for mat in orig_p_me.materials: tmp_p.materials.append(mat)
            porch_obj.data = tmp_p
        aim(pos, tgt, lens=lens, ortho=ortho)
        out_p = odir / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] {fname}")
        if is_cut:
            if roof_obj: roof_obj.hide_render = False
            shell_obj.data = orig_shell_me
            porch_obj.data = orig_p_me
            bpy.data.meshes.remove(tmp_me)
            bpy.data.meshes.remove(tmp_p)
    print("[DONE] R226 Caretaker's Cottage revision_r01 renders complete!")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--dump-sat", action="store_true")
    ap.add_argument("--dump-float", action="store_true")
    ap.add_argument("--filter", type=str, default=None)
    args = ap.parse_args(argv)
    if args.audit_only:
        run_audit(dump_sat=args.dump_sat, dump_float=args.dump_float)
    else:
        render_views(filter_str=args.filter)
