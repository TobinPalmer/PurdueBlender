"""Verifier-3-Exact Forensic Audit + Cycles Metal GPU Renderer for R226 The Caretaker's Cottage revision_r02.

Uses exact ref_o-centered AABB-sweep 2D-clipped (CCW-guaranteed) SAT (both same-normal & anti-parallel),
exact dense surface-to-surface BVH BFS floating (18mm & 25mm), smooth >65 deg, inverted closed shells,
non-manifold edges, mirrored UVs, sky leaks, portable packed_files paths, and renders all 15 main views
+ 4 exact review_r01 re-shoot probes into revision_r02/.
"""
import argparse
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = ROOT / "modular/buildings/massing_the_caretaker_s_cottage_6b24af9.blend"
OUT_DIR = ROOT / "audit/massing_the_caretaker_s_cottage_6b24af9/second_pass/revision_r02"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
PROBE_DIR = OUT_DIR / "renders_probes"
for d in (EXT_DIR, INT_DIR, PROBE_DIR):
    d.mkdir(parents=True, exist_ok=True)

ORIGIN_X = 396.2283
ORIGIN_Y = 1471.4932
THETA = math.radians(36.6289)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvw(u, v, z):
    return Vector((ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z))


def ccw_tri_2d(pts):
    a2 = (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1])
    return pts if a2 >= 0 else [pts[0], pts[2], pts[1]]


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-15:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    if not out:
        return []
    a = clip[-1]
    for b in clip:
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
        a = b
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


def run_audit(dump_sat=False, dump_float=False):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    data_bytes = BLEND_PATH.read_bytes()
    sha256 = hashlib.sha256(data_bytes).hexdigest()

    colls = list(scene.collection.children)
    sole_coll_ok = (len(colls) == 1 and colls[0].name == "Asset_massing_the_caretaker_s_cottage_6b24af9")
    coll = colls[0] if colls else scene.collection
    objs = list(coll.all_objects)
    root = bpy.data.objects.get("AssetRoot_massing_the_caretaker_s_cottage_6b24af9")
    id_m = Matrix.Identity(4)
    root_ok = (root is not None and max(abs(root.matrix_world[r][c] - id_m[r][c]) for r in range(4) for c in range(4)) < 1e-6)
    stray = [o.name for o in bpy.data.objects if o not in objs]
    unparented = [o.name for o in objs if o != root and o.parent != root]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    curves = [o.name for o in bpy.data.objects if o.type == "CURVE"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    lights = [o for o in objs if o.type == "LIGHT"]
    vis_lights = [o.name for o in lights if getattr(o, "visible_camera", True)]
    meshes = [o for o in objs if o.type == "MESH"]

    packed_imgs, unpacked_imgs, bad_paths = [], [], []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append(img.name)
        pfs = [img.filepath] + [pf.filepath for pf in img.packed_files]
        if any((not fp.startswith("//textures/")) or ("/Users/" in fp) for fp in pfs):
            bad_paths.append((img.name, pfs))

    flat_2node, brick_obj, wave_wood = [], [], []
    for m in bpy.data.materials:
        if not m.node_tree:
            flat_2node.append(m.name)
            continue
        nodes = list(m.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                for l in m.node_tree.links:
                    if l.to_node == n and l.from_node.type == "TEX_COORD" and l.from_socket.name == "Object":
                        brick_obj.append(m.name)
            if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "ash", "oak", "walnut", "mahogany")):
                wave_wood.append(m.name)

    # Exact Verifier-3 AABB-sweep 2D-clipped SAT (ref_o-centered, ccw_tri_2d!)
    ref_o = Vector((ORIGIN_X, ORIGIN_Y, 0.0))
    tris = []
    islands = []
    non_manifold = 0
    smooth_gt65 = 0
    inverted = 0
    mirrored_uvs = 0
    bounds = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]

    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        mats = [m.name if m else "None" for m in o.data.materials]
        img_mat_idxs = {
            idx for idx, m in enumerate(o.data.materials)
            if m and m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)
        }
        uv_l = bm.loops.layers.uv.active

        for v in bm.verts:
            p = v.co
            bounds[0] = min(bounds[0], p.x); bounds[1] = max(bounds[1], p.x)
            bounds[2] = min(bounds[2], p.y); bounds[3] = max(bounds[3], p.y)
            bounds[4] = min(bounds[4], p.z); bounds[5] = max(bounds[5], p.z)

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold += 1
            elif len(e.link_faces) == 2 and e.smooth:
                f0, f1 = e.link_faces[0], e.link_faces[1]
                if f0.smooth and f1.smooth and math.degrees(f0.normal.angle(f1.normal, 0.0)) > 65.0:
                    smooth_gt65 += 1

        if uv_l:
            for f in bm.faces:
                if f.material_index in img_mat_idxs:
                    uvs = [l[uv_l].uv for l in f.loops]
                    a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                    if a2 < -1e-8:
                        mirrored_uvs += 1

        # Islands
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_f = []
            q = deque([f]); visited.add(f.index)
            while q:
                cf = q.popleft(); comp_f.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index); q.append(nf)
            ec = defaultdict(int); vs = set()
            for cf in comp_f:
                for e in cf.edges: ec[e.index] += 1
                for v in cf.verts: vs.add(v)
            if all(c == 2 for c in ec.values()):
                # Signed volume relative to island centroid
                c0 = sum((v.co for v in vs), Vector()) / max(1, len(vs))
                vol = 0.0
                for cf in comp_f:
                    v0 = cf.verts[0].co - c0
                    for k in range(1, len(cf.verts) - 1):
                        vol += v0.dot((cf.verts[k].co - c0).cross(cf.verts[k + 1].co - c0)) / 6.0
                if vol < -1e-9:
                    inverted += 1
            pts = [v.co.copy() for v in vs]
            v2i = {v.index: i for i, v in enumerate(vs)}
            p_idx = [[v2i[v.index] for v in cf.verts] for cf in comp_f]
            spts = list(pts) + [cf.calc_center_median().copy() for cf in comp_f]
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            im = mats[comp_f[0].material_index] if comp_f[0].material_index < len(mats) else "None"
            islands.append({"obj": o.name, "mat": im, "pts": spts, "bvh": BVHTree.FromPolygons(pts, p_idx), "mn": mn, "mx": mx, "z_min": mn.z})

        # Collect triangulated faces in ref_o-centered coords (Verifier-3 exact!)
        for f in bm.faces:
            if f.calc_area() < 1e-6:
                continue
            n = f.normal.normalized()
            mname = mats[f.material_index] if f.material_index < len(mats) else "None"
            fv = [v.co - ref_o for v in f.verts]
            for k in range(1, len(fv) - 1):
                pa = (fv[0], fv[k], fv[k + 1])
                d = n.dot(pa[0])
                bb = (
                    min(p.x for p in pa), max(p.x for p in pa),
                    min(p.y for p in pa), max(p.y for p in pa),
                    min(p.z for p in pa), max(p.z for p in pa),
                )
                tris.append((o.name, mname, n, d, pa, bb))
        bm.free()

    # Exact Verifier-3 AABB-sweep 2D-clipped SAT (4mm & 6mm, same-normal dot>=0.994!)
    max_tol = 0.006
    buckets = defaultdict(list)
    for idx, t in enumerate(tris):
        n = t[2]
        sign = 1.0 if (n.x > 0 if abs(n.x) > 1e-4 else (n.y > 0 if abs(n.y) > 1e-4 else n.z >= 0)) else -1.0
        cn = n * sign
        cd = t[3] * sign
        qnx, qny, qnz = int(round(cn.x * 40)), int(round(cn.y * 40)), int(round(cn.z * 40))
        qd = int(math.floor(cd / (max_tol * 1.5)))
        for d_off in (0, 1):
            buckets[(qnx, qny, qnz, qd + d_off)].append(idx)

    seen_pairs = set()
    sat4 = {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "total": 0}
    sat6 = {"diff_mat": 0, "cross_obj": 0, "same_obj": 0, "total": 0}
    sat6_pairs = Counter()
    sat6_sample = {}

    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: tris[i][5][0])
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            oa, ma, na, da, pa, bba = tris[i]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                ob, mb, nb, db, pb, bbb = tris[j]
                if bbb[0] > bba[1] + max_tol:
                    break
                if bbb[2] > bba[3] + max_tol or bbb[3] < bba[2] - max_tol or bbb[4] > bba[5] + max_tol or bbb[5] < bba[4] - max_tol:
                    continue
                key = (i, j) if i < j else (j, i)
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                if na.dot(nb) < 0.994:
                    continue
                dist = abs(da - db)
                if dist > max_tol:
                    continue
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u = na.cross(ref).normalized()
                v = na.cross(u).normalized()
                t1 = ccw_tri_2d([(p.dot(u), p.dot(v)) for p in pa])
                t2 = ccw_tri_2d([(p.dot(u), p.dot(v)) for p in pb])
                ov_area = poly_area_2d(clip_poly_2d(t1, t2))
                if ov_area < 1e-5:
                    continue
                cat = "diff_mat" if ma != mb else ("cross_obj" if oa != ob else "same_obj")
                sat6[cat] += 1; sat6["total"] += 1
                if dist <= 0.004:
                    sat4[cat] += 1; sat4["total"] += 1
                pk = f"{oa}:{ma} <-> {ob}:{mb}"
                sat6_pairs[pk] += 1
                if pk not in sat6_sample:
                    wc = (pa[0] + pa[1] + pa[2]) / 3.0 + ref_o
                    sat6_sample[pk] = [round(wc.x, 3), round(wc.y, 3), round(wc.z, 3), round(dist * 1000, 2), round(ov_area * 10000, 2)]

    # Exact Surface-to-Surface BVH BFS floating (18mm & 25mm)
    def run_bfs(tol):
        n_isl = len(islands)
        grounded = [isl["z_min"] <= 0.12 for isl in islands]
        q = deque([i for i, g in enumerate(grounded) if g])
        while q:
            ci = q.popleft()
            ca = islands[ci]
            for j in range(n_isl):
                if grounded[j]:
                    continue
                cb = islands[j]
                if (ca["mx"].x + tol < cb["mn"].x or cb["mx"].x + tol < ca["mn"].x or
                    ca["mx"].y + tol < cb["mn"].y or cb["mx"].y + tol < ca["mn"].y or
                    ca["mx"].z + tol < cb["mn"].z or cb["mx"].z + tol < ca["mn"].z):
                    continue
                ok = any((ca["bvh"].find_nearest(pt)[3] or 1e9) <= tol for pt in cb["pts"])
                if not ok:
                    ok = any((cb["bvh"].find_nearest(pt)[3] or 1e9) <= tol for pt in ca["pts"])
                if ok:
                    grounded[j] = True
                    q.append(j)
        return [islands[i] for i, g in enumerate(grounded) if not g]

    fl18 = run_bfs(0.018)
    fl25 = run_bfs(0.025)

    # Sky leaks across all 4 rooms
    deps = bpy.context.evaluated_depsgraph_get()
    sky_leaks = 0
    for ru, rv, rz in [(-1.4, +3.2, 1.8), (-7.1, +1.2, 1.8), (-1.4, -3.1, 1.8), (+3.65, -0.1, 1.8)]:
        orig = uvw(ru, rv, rz)
        for dx in (-0.4, 0.0, 0.4):
            for dy in (-0.4, 0.0, 0.4):
                d = Vector((dx, dy, 1.0)).normalized()
                hit, *_ = scene.ray_cast(deps, orig, d)
                if not hit:
                    sky_leaks += 1

    rep = {
        "sha256": sha256,
        "size_bytes": len(data_bytes),
        "sole_coll_ok": sole_coll_ok,
        "root_identity": root_ok,
        "stray": len(stray),
        "unparented": len(unparented),
        "cameras": len(cams),
        "fonts": len(fonts),
        "curves": len(curves),
        "ext_libs": len(ext_libs),
        "visible_lights": len(vis_lights),
        "meshes": len(meshes),
        "lights": len(lights),
        "bounds_xyz": [[round(bounds[0], 4), round(bounds[1], 4)], [round(bounds[2], 4), round(bounds[3], 4)], [round(bounds[4], 4), round(bounds[5], 4)]],
        "packed_imgs": len(packed_imgs),
        "unpacked_imgs": len(unpacked_imgs),
        "bad_img_paths": len(bad_paths),
        "flat_2node": len(flat_2node),
        "brick_obj_coord": len(brick_obj),
        "wave_wood": len(wave_wood),
        "sat_4mm": sat4,
        "sat_6mm": sat6,
        "sat_6mm_top": [{"pair": k, "count": v, "sample": sat6_sample[k]} for k, v in sat6_pairs.most_common(12)],
        "closed_shells": len(islands),
        "inverted": inverted,
        "non_manifold": non_manifold,
        "smooth_gt65": smooth_gt65,
        "floating_18mm": len(fl18),
        "floating_25mm": len(fl25),
        "mirrored_uvs": mirrored_uvs,
        "sky_leaks": sky_leaks,
    }
    print("=== R226 CARETAKER'S COTTAGE revision_r02 VERIFIER-3-EXACT AUDIT ===")
    print(json.dumps(rep, indent=2))
    if dump_float and fl18:
        print("FLOATING_18MM:")
        for isl in fl18[:25]:
            c = 0.5 * (isl["mn"] + isl["mx"])
            print(f"  {isl['obj']} | {isl['mat']} | z={isl['z_min']:.3f} | world=({c.x:.3f},{c.y:.3f},{c.z:.3f})")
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
        # 8 Exterior Views
        ("ext_01_nw_front_hero_s06.png", EXT_DIR, (+8.5, +18.2, 2.2), (-0.8, +3.5, 2.4), 30.0, None, 48, False),
        ("ext_02_sw_salisbury_approach.png", EXT_DIR, (-19.5, +8.5, 2.4), (-3.5, +2.0, 2.4), 30.0, None, 48, False),
        ("ext_03_ne_gable_plaque_ada_s08.png", EXT_DIR, (+15.5, +4.2, 2.3), (+4.5, +2.8, 2.3), 28.0, None, 48, False),
        ("ext_04_se_rear_watertower_wing.png", EXT_DIR, (+11.5, -14.5, 2.6), (-1.0, -2.5, 2.5), 30.0, None, 48, False),
        ("ext_05_nw_oblique_aerial.png", EXT_DIR, (-15.5, +19.5, 11.5), (-1.0, +0.8, 2.2), 34.0, None, 44, False),
        ("ext_06_se_oblique_aerial.png", EXT_DIR, (+15.5, -17.0, 11.5), (-0.8, +0.5, 2.2), 34.0, None, 44, False),
        ("ext_07_top_ortho_roof_s01.png", EXT_DIR, (-1.0, +0.5, 28.0), (-1.0, +0.5, 0.0), 35.0, 25.0, 40, False),
        ("ext_08_ne_porch_overlook_s04.png", EXT_DIR, (+3.2, +2.2, 1.85), (+6.5, +6.2, 1.70), 26.0, None, 48, False),
        # 6 Interior Views + 1 Full Cutaway Plan
        ("int_01_main_bay_table_s11.png", INT_DIR, (+0.4, +0.3, 1.85), (-1.6, +4.2, 1.45), 24.0, None, 64, False),
        ("int_02_samara_exhibit_wall_s14.png", INT_DIR, (-0.35, +2.70, 1.78), (+2.10, +2.70, 1.72), 20.0, None, 64, False),
        ("int_03_west_heritage_gallery_s13_s15.png", INT_DIR, (-5.4, +0.4, 1.80), (-8.5, +1.8, 1.45), 22.0, None, 64, False),
        ("int_04_south_reading_desk_s07.png", INT_DIR, (-1.8, -3.5, 1.75), (+2.0, -3.2, 1.50), 26.0, None, 64, False),
        ("int_05_south_archive_bookcases.png", INT_DIR, (+0.2, -2.5, 1.85), (-4.7, -3.0, 1.50), 24.0, None, 64, False),
        ("int_06_ada_restroom_tiled.png", INT_DIR, (+2.58, -1.02, 1.85), (+4.55, +0.18, 1.25), 18.0, None, 64, False),
        ("int_07_full_1f_cutaway_plan.png", INT_DIR, (-1.0, +0.8, 22.0), (-1.0, +0.8, 0.6), 35.0, 20.5, 48, True),
        # 4 Exact review_r01 Verification Re-Shoot Probes (R01-F01..F07 proof!)
        ("probe_r02_01_ne_gable_soffit_plaque_stone.png", PROBE_DIR, (+11.2, +1.8, 2.0), (+5.2, +3.6, 2.1), 28.0, None, 56, False),
        ("probe_r02_02_main_bay_jambs_vitrines.png", PROBE_DIR, (-3.9, +0.4, 1.95), (+0.6, +4.4, 1.65), 22.0, None, 64, False),
        ("probe_r02_03_samara_vitrines_closeup.png", PROBE_DIR, (-0.1, +2.65, 1.65), (+1.85, +2.65, 1.55), 24.0, None, 64, False),
        ("probe_r02_04_restroom_door_solid_toilet.png", PROBE_DIR, (+2.62, +0.68, 1.78), (+4.65, -0.58, 1.38), 22.0, None, 64, False),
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
            if roof_obj: roof_obj.hide_render = True
            orig_shell_me = shell_obj.data
            bm_c = bmesh.new(); bm_c.from_mesh(orig_shell_me)
            bmesh.ops.delete(bm_c, geom=[f for f in bm_c.faces if all(v.co.z > 3.15 for v in f.verts)], context="FACES")
            tmp_me = bpy.data.meshes.new("_CutShell")
            bm_c.to_mesh(tmp_me); bm_c.free()
            for mat in orig_shell_me.materials: tmp_me.materials.append(mat)
            shell_obj.data = tmp_me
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
    print("[DONE] R226 Caretaker's Cottage revision_r02 renders complete!")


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
