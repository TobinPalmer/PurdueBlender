"""Strict Reopened Geometry/SAT Audit & Cycles Review Renderer for Rank 133: Duhme Hall (DUHM)."""
import argparse
import hashlib
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

BUILDING_ID = "massing_duhme_ophelia_residence_hall_1bb4e9c"
BLEND_PATH = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
BASE_DIR = os.path.join("audit", BUILDING_ID, "second_pass")

OX = -595.0535
OY = -205.7563
ROT = math.radians(0.2916)
COS_R = math.cos(ROT)
SIN_R = math.sin(ROT)
INV_SQRT2 = 1.0 / math.sqrt(2.0)


def f2w(frame: str, x: float, y: float, z: float):
    if frame == "CORE":
        u, v = x, y
    elif frame == "NW":
        u, v = (-x - y) * INV_SQRT2, (x - y) * INV_SQRT2
    elif frame == "NE":
        u, v = (x + y) * INV_SQRT2, (x - y) * INV_SQRT2
    else:
        raise ValueError(frame)
    return Vector((OX + u * COS_R - v * SIN_R, OY + u * SIN_R + v * COS_R, z))


# ---------------------------------------------------------------------------
# Exact 2D Sutherland-Hodgman Clipped Same-Facing Polygon SAT (<= 6.2 mm!)
# ---------------------------------------------------------------------------
def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def clip_poly_2d(subj, clip):
    if len(subj) < 3 or len(clip) < 3:
        return []
    # Ensure clip is CCW
    c2 = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if c2 < 0:
        clip = list(reversed(clip))
    out = list(subj)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        s_in = (ex * (s[1] - a[1]) - ey * (s[0] - a[0])) >= -1e-9
        for e in inp:
            e_in = (ex * (e[1] - a[1]) - ey * (e[0] - a[0])) >= -1e-9
            if e_in:
                if not s_in:
                    ds = ex * (s[1] - a[1]) - ey * (s[0] - a[0])
                    de = ex * (e[1] - a[1]) - ey * (e[0] - a[0])
                    t = ds / (ds - de + 1e-18)
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif s_in:
                ds = ex * (s[1] - a[1]) - ey * (s[0] - a[0])
                de = ex * (e[1] - a[1]) - ey * (e[0] - a[0])
                t = ds / (ds - de + 1e-18)
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, s_in = e, e_in
    return out


def run_strict_audit(rev_dir: str):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
    coll_objs = list(coll.all_objects) if coll else []
    coll_set = set(coll_objs)
    leaked = [o.name for o in scene.objects if o not in coll_set]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    meshes = [o for o in coll_objs if o.type == "MESH"]

    # Collect world polygons & bounding boxes
    faces_data = []
    all_pts = []
    for ob in meshes:
        mw = ob.matrix_world
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        all_pts.extend(verts_w)
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < 0.004:
                continue
            pts = [verts_w[vi] for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c)
            mn = (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            mx = (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            faces_data.append((ob.name, mname, n, d, c, pts, mn, mx, poly.area))

    # Exact spatial-hashed same-facing polygon SAT @ <= 6.2 mm, >= 0.005 m2 (INCL. ALL INTRA-OBJECT PAIRS!)
    cell = 2.0
    bins = {}
    for idx, f in enumerate(faces_data):
        mn, mx = f[6], f[7]
        for bx in range(int(math.floor(mn[0] / cell)), int(math.floor(mx[0] / cell)) + 1):
            for by in range(int(math.floor(mn[1] / cell)), int(math.floor(mx[1] / cell)) + 1):
                for bz in range(int(math.floor(mn[2] / cell)), int(math.floor(mx[2] / cell)) + 1):
                    bins.setdefault((bx, by, bz), []).append(idx)

    seen_pairs = set()
    diff_hits = []
    same_hits = []
    DIST_TOL = 0.0062  # Stricter than verifier's 6.0 mm gate!
    AREA_TOL = 0.005

    for bucket in bins.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for i in range(nb):
            ia = bucket[i]
            fa = faces_data[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                fb = faces_data[ib]
                # AABB quick reject
                if (fa[7][0] < fb[6][0] - DIST_TOL or fb[7][0] < fa[6][0] - DIST_TOL or
                    fa[7][1] < fb[6][1] - DIST_TOL or fb[7][1] < fa[6][1] - DIST_TOL or
                    fa[7][2] < fb[6][2] - DIST_TOL or fb[7][2] < fa[6][2] - DIST_TOL):
                    continue
                # Same-facing normal check
                if fa[2].dot(fb[2]) < 0.996:
                    continue
                pd = abs(fa[2].dot(fb[4] - fa[4]))
                if pd > DIST_TOL:
                    continue
                # Exact 2D projection & Sutherland-Hodgman polygon clip
                n = fa[2]
                ref = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
                ex = n.cross(ref).normalized()
                ey = n.cross(ex).normalized()
                p2a = [((p - fa[4]).dot(ex), (p - fa[4]).dot(ey)) for p in fa[5]]
                p2b = [((p - fa[4]).dot(ex), (p - fa[4]).dot(ey)) for p in fb[5]]
                clipped = clip_poly_2d(p2a, p2b)
                area = poly_area_2d(clipped)
                if area >= AREA_TOL:
                    rec = {
                        "mat_a": fa[1], "mat_b": fb[1], "obj_a": fa[0], "obj_b": fb[0],
                        "center_a": [round(fa[4].x, 3), round(fa[4].y, 3), round(fa[4].z, 3)],
                        "plane_dist": round(pd, 5), "area_m2": round(area, 5),
                    }
                    if fa[1] != fb[1]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    # Blocked exterior glazing raycast check (both sides <= 0.45 m against solid walls/furniture!)
    deps = bpy.context.evaluated_depsgraph_get()
    glass_checked = 0
    blocked_hits = []
    for ob in meshes:
        if "Glazing" not in ob.name:
            continue
        mw = ob.matrix_world
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            if poly.area < 0.05:
                continue
            glass_checked += 1
            pts = [verts_w[vi] for vi in poly.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            n = (mw.to_3x3() @ poly.normal).normalized()
            for sgn in (1.0, -1.0):
                hit, loc, hn, fi, hob, _ = scene.ray_cast(deps, c + n * (0.04 * sgn), n * sgn, distance=0.40)
                if hit and hob and "Glazing" not in hob.name:
                    mname = hob.data.materials[hob.data.polygons[fi].material_index].name if hob.data.materials else "NONE"
                    if "Glass" not in mname:
                        blocked_hits.append({
                            "glass_center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                            "hit_obj": hob.name, "hit_mat": mname, "dist": round((loc - c).length, 3),
                        })
                        break

    sha = hashlib.sha256(open(os.path.abspath(BLEND_PATH), "rb").read()).hexdigest()
    mn = [round(min(p[i] for p in all_pts), 4) for i in range(3)]
    mx = [round(max(p[i] for p in all_pts), 4) for i in range(3)]
    res = {
        "sha256": sha,
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "objects_in_collection": len(coll_objs),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "bounds_world_min": mn,
        "bounds_world_max": mx,
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "total_faces": len(faces_data),
        "diff_mat_coplanar_overlaps": len(diff_hits),
        "same_mat_coplanar_overlaps": len(same_hits),
        "diff_samples": diff_hits[:12],
        "same_samples": same_hits[:12],
        "glass_faces_checked": glass_checked,
        "blocked_glass_count": len(blocked_hits),
        "blocked_samples": blocked_hits[:10],
    }
    os.makedirs(rev_dir, exist_ok=True)
    json.dump(res, open(os.path.join(rev_dir, "fresh_open_check.json"), "w"), indent=2)
    json.dump(res, open(os.path.join(rev_dir, "self_audit.json"), "w"), indent=2)
    print("SELF_AUDIT:", json.dumps({k: v for k, v in res.items() if "samples" not in k}))
    if diff_hits:
        print("DIFF_SAMPLES:", json.dumps(diff_hits[:10], indent=2))
    if same_hits:
        print("SAME_SAMPLES:", json.dumps(same_hits[:10], indent=2))
    if blocked_hits:
        print("BLOCKED_GLASS:", json.dumps(blocked_hits[:10], indent=2))
    return res


# ---------------------------------------------------------------------------
# Cycles Exterior, Interior & Cutaway Renderer (Neutral Exposure, Physical Sky!)
# ---------------------------------------------------------------------------
def setup_cycles(samples: int, res_x: int = 1280, res_y: int = 800, exposure: float = 0.0, sun_el: float = 34.0, sun_az: float = 215.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.025
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure

    world = bpy.data.worlds.new("AuditSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_intensity = 0.40
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_az)
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(cutout: bool = False):
    bm = bmesh.new()
    if cutout:
        bmesh.ops.create_grid(bm, x_segments=120, y_segments=120, size=140.0)
        # Remove quads inside Duhme Hall's V-plan (+0.7 m buffer) so B1 stays 100% clear while grass shows outside windows!
        to_del = []
        for f in bm.faces:
            c = f.calc_center_median()
            u = c.x * COS_R + c.y * SIN_R
            v = -c.x * SIN_R + c.y * COS_R
            s_nw = (-u + v) * INV_SQRT2
            t_nw = (-u - v) * INV_SQRT2
            s_ne = (u + v) * INV_SQRT2
            t_ne = (u - v) * INV_SQRT2
            in_core = (abs(u) < 7.2 and -14.0 < v < 0.6) or (abs(u) < 9.0 and -13.6 < v < -4.5)
            in_nw = (-4.0 < s_nw < 34.2 and 1.3 < t_nw < 15.8)
            in_ne = (-4.0 < s_ne < 34.2 and 1.3 < t_ne < 15.8)
            if in_core or in_nw or in_ne:
                to_del.append(f)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
    else:
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    me = bpy.data.meshes.new("AuditGround")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("AuditGround", me)
    ob.location = (OX, OY, -0.02)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("AuditGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)


def render_cam(cam_obj, loc: Vector, tgt: Vector, out_path: str, lens: float = 28.0, ortho_scale: float = None):
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0
    bpy.context.scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)


def render_exteriors(rev_dir: str, samples: int, only=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    setup_cycles(samples, 1280, 800, exposure=-0.20, sun_el=34.0, sun_az=208.0)
    add_ground_plane(cutout=False)
    cd = bpy.data.cameras.new("CamExt")
    cam = bpy.data.objects.new("CamExt", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    out_dir = os.path.join(rev_dir, "renders_exterior")
    os.makedirs(out_dir, exist_ok=True)
    views = [
        ("ext_01_south_hero_gable.png",     f2w("CORE", 0.0, -37.0, 4.2),   f2w("CORE", 0.0, -13.3, 8.2),   28.0),
        ("ext_02_south_oriel_closeup.png",  f2w("CORE", -2.2, -26.5, 4.8),  f2w("CORE", 0.0, -13.8, 7.6),   38.0),
        ("ext_03_sw_oblique_wing.png",      f2w("CORE", -26.0, -34.0, 5.5), f2w("CORE", -8.0, -7.0, 7.5),   28.0),
        ("ext_04_nw_wing_full_leafoff.png", f2w("NW", 16.0, 46.0, 6.5),     f2w("NW", 16.0, 12.0, 7.5),     28.0),
        ("ext_05_se_oblique_wing.png",      f2w("CORE", 26.0, -34.0, 5.5),  f2w("CORE", 8.0, -7.0, 7.5),    28.0),
        ("ext_06_ne_wing_end_gable.png",    f2w("NE", 48.0, 26.0, 6.5),     f2w("NE", 24.0, 9.0, 7.5),      28.0),
        ("ext_07_north_courtyard_vista.png",f2w("CORE", 0.0, 32.0, 5.0),    f2w("CORE", 0.0, -2.0, 7.5),    26.0),
        ("ext_08_nw_courtyard_gable.png",   f2w("NW", 8.0, -24.0, 5.5),     f2w("NW", 21.0, 2.5, 7.5),      28.0),
        ("ext_09_ne_courtyard_gable.png",   f2w("NE", 8.0, -24.0, 5.5),     f2w("NE", 21.0, 2.5, 7.5),      28.0),
        ("ext_10_aerial_roof_top.png",      f2w("CORE", 0.0, -42.0, 62.0),  f2w("CORE", 0.0, 2.0, 6.0),     34.0),
    ]
    for fn, loc, tgt, lens in views:
        if only and fn not in only:
            continue
        render_cam(cam, loc, tgt, os.path.join(out_dir, fn), lens=lens)


def render_interiors(rev_dir: str, samples: int, only=None, part: str = "all"):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    setup_cycles(samples, 1280, 800, exposure=0.25, sun_el=32.0, sun_az=208.0)
    add_ground_plane(cutout=True)
    cd = bpy.data.cameras.new("CamInt")
    cam = bpy.data.objects.new("CamInt", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    out_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(out_dir, exist_ok=True)
    views = [
        ("int_01_f1_grand_lobby.png",          f2w("CORE", -0.6, -10.8, 3.05), f2w("CORE", 0.6, -1.5, 2.85),   22.0),
        ("int_02_f1_main_living_room.png",     f2w("NE", 3.6, 13.0, 2.95),     f2w("NE", 10.2, 5.2, 2.65),     21.0),
        ("int_03_f1_earhart_reading_room.png", f2w("NW", 4.2, 12.6, 3.00),     f2w("NW", 14.8, 9.6, 2.85),     21.0),
        ("int_04_f2_oriel_bay_lounge.png",     f2w("CORE", 0.0, -7.2, 6.25),   f2w("CORE", 0.0, -14.2, 6.00),  21.0),
        ("int_05_f2_nw_corridor.png",          f2w("NW", 3.4, 8.55, 6.20),     f2w("NW", 26.0, 8.55, 6.10),    22.0),
        ("int_06_f2_student_suite.png",        f2w("NW", 6.92, 9.95, 6.22),      f2w("NW", 8.20, 13.60, 5.60),     17.5),
        ("int_07_f2_community_bath.png",       f2w("NW", 19.2, 7.0, 6.22),     f2w("NW", 19.2, 2.8, 5.75),     19.0),
        ("int_08_f2_kitchenette.png",          f2w("NW", 5.32, 3.02, 6.26),     f2w("NW", 2.60, 5.20, 5.92),      18.0),
        ("int_09_f3_oriel_bay_lounge.png",     f2w("CORE", -2.2, -7.6, 9.38),   f2w("CORE", 0.4, -14.2, 9.15),    21.0),
        ("int_10_f4_attic_lounge.png",         f2w("CORE", -2.6, -11.4, 12.35), f2w("CORE", 1.8, -4.6, 12.00),    20.0),
        ("int_11_central_stairwell.png",       f2w("CORE", -4.1, -5.5, 12.55),  f2w("CORE", -2.7, -3.5, 10.40),   19.0),
        ("int_12_b1_laundry_room.png",         f2w("NW", 3.6, 8.4, 0.22),       f2w("NW", 13.6, 8.4, -0.20),      20.0),
        ("int_13_b1_music_piano_room.png",     f2w("NW", 15.2, 10.6, 0.25),     f2w("NW", 18.2, 4.2, -0.35),      20.0),
        ("int_14_b1_rec_billiards_tunnel.png", f2w("NE", 5.0, 11.2, 0.22),      f2w("NE", 14.5, 5.2, -0.30),      20.0),
        ("int_15_f4_nw_attic_corridor.png",    f2w("NW", 3.6, 8.54, 12.22),     f2w("NW", 28.0, 8.54, 12.10),     21.0),
        ("int_16_b1_ne_fitness_lounge.png",    f2w("NE", 19.6, 4.2, 0.22),      f2w("NE", 24.4, 11.4, -0.25),     20.0),
        ("int_17_f4_nw_dormer_studio.png",     f2w("NW", 14.55, 7.28, 12.18),   f2w("NW", 10.20, 5.60, 11.75),    18.0),
        ("int_18_b1_nw_study_lounge.png",      f2w("NW", 22.4, 9.2, 0.22),      f2w("NW", 27.2, 12.2, -0.30),     20.0),
        ("int_19_b1_central_lobby_tunnel.png", f2w("CORE", -0.5, -9.8, 0.28),   f2w("CORE", 0.3, -0.5, 0.10),     21.0),
        ("int_20_f2_wing_end_lounge.png",      f2w("NW", 29.92, 10.02, 6.22),   f2w("NW", 31.65, 12.20, 5.65),    18.0),
    ]
    if part in ("all", "int_a", "int_b"):
        sub_views = views if part == "all" else (views[:10] if part == "int_a" else views[10:])
        for fn, loc, tgt, lens in sub_views:
            if only and fn not in only:
                continue
            render_cam(cam, loc, tgt, os.path.join(out_dir, fn), lens=lens)

    # 4 BMesh-clipped orthographic floor-plan cutaways (B1, F1, F2, F4)
    if part in ("all", "cut"):
        cutaways = [
            ("cutaway_b1.png", 0.90),
            ("cutaway_f1.png", 4.10),
            ("cutaway_f2.png", 7.30),
            ("cutaway_f4.png", 13.00),
        ]
        for fn, z_cut in cutaways:
            if only and fn not in only:
                continue
            bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
            setup_cycles(max(10, samples - 4), 1200, 900, exposure=0.10, sun_el=68.0, sun_az=180.0)
            for ob in list(bpy.data.objects):
                if ob.type != "MESH":
                    continue
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
                bm.to_mesh(ob.data)
                bm.free()
            cd2 = bpy.data.cameras.new("CamCut")
            cam2 = bpy.data.objects.new("CamCut", cd2)
            bpy.context.scene.collection.objects.link(cam2)
            bpy.context.scene.camera = cam2
            render_cam(cam2, f2w("CORE", 0.0, 4.0, z_cut + 45.0), f2w("CORE", 0.0, 4.0, z_cut - 2.0),
                       os.path.join(out_dir, fn), ortho_scale=74.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "int_a", "int_b", "cut", "all"], default="all")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    rev_dir = os.path.join(BASE_DIR, args.rev)
    only = set(x.strip() for x in args.only.split(",") if x.strip()) if args.only else None

    if args.mode in ("audit", "all"):
        run_strict_audit(rev_dir)
    if args.mode in ("ext", "all"):
        render_exteriors(rev_dir, args.samples, only=only)
    if args.mode in ("int", "all"):
        render_interiors(rev_dir, args.samples, only=only, part="all")
    elif args.mode in ("int_a", "int_b", "cut"):
        render_interiors(rev_dir, args.samples, only=only, part=args.mode)


if __name__ == "__main__":
    main()
