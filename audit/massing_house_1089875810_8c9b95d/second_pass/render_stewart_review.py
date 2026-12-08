"""
Strict Reopened Verifier-Mirrored Audit & Cycles Review Renderer
Rank 139: Stewart Cooperative House (SOST, 800 Northwestern Ave., FID 802)
Asset ID: massing_house_1089875810_8c9b95d
"""
from __future__ import annotations
import os
import sys
import math
import json
import hashlib
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID   = "massing_house_1089875810_8c9b95d"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
OX, OY     = -105.301473, 676.582782
THETA_U    = math.radians(2.587513)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))

def world_to_uv(pt: Vector) -> tuple[float, float, float]:
    dx, dy = pt.x - OX, pt.y - OY
    return (dx * COS_U + dy * SIN_U, -dx * SIN_U + dy * COS_U, pt.z)

# ==============================================================================
# EXACT VERIFIER-MIRRORED 2D-CLIPPED POLYGON SAT (<= 6.0 mm, >= 0.005 m2, NO CAP)
# ==============================================================================
def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)
    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(a) * 0.5

def _ensure_ccw_2d(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(pts) if a >= 0 else list(reversed(pts))

def run_exact_sat_audit(dist_tol=0.006, area_min=0.005):
    faces = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < area_min:
                continue
            pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            d = n.dot(pts[0])
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            faces.append({
                "obj": obj.name, "mat": mat_name, "pts": pts, "n": n, "d": d,
                "aabb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
                "area": poly.area,
            })

    # Bucket by quantized directed normal (exact same-facing Z-fighting SAT, NO bucket cap!)
    buckets = defaultdict(list)
    for idx, f in enumerate(faces):
        n = f["n"]
        key = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        buckets[key].append(idx)

    diff_hits = []
    same_hits = []
    checked_pairs = set()

    for key, idxs in buckets.items():
        # Also include neighbor normal keys within +-1
        cand = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nk = (key[0] + dx, key[1] + dy, key[2] + dz)
                    if nk in buckets:
                        cand.extend(buckets[nk])
        # Sort by d for fast sweep-line filtering within dist_tol
        cand_sorted = sorted(set(cand), key=lambda i: faces[i]["d"])
        n_c = len(cand_sorted)
        for a_i in range(n_c):
            ia = cand_sorted[a_i]
            fa = faces[ia]
            da = fa["d"]
            ab_a = fa["aabb"]
            for b_i in range(a_i + 1, n_c):
                ib = cand_sorted[b_i]
                fb = faces[ib]
                if fb["d"] - da > dist_tol + 0.002:
                    break
                pair_k = (min(ia, ib), max(ia, ib))
                if pair_k in checked_pairs:
                    continue
                checked_pairs.add(pair_k)
                # Fast AABB overlap check
                ab_b = fb["aabb"]
                if (ab_a[1] + dist_tol < ab_b[0] or ab_b[1] + dist_tol < ab_a[0] or
                    ab_a[3] + dist_tol < ab_b[2] or ab_b[3] + dist_tol < ab_a[2] or
                    ab_a[5] + dist_tol < ab_b[4] or ab_b[5] + dist_tol < ab_a[4]):
                    continue
                # Exact same-facing parallel check (dot >= 0.998)
                dot_n = fa["n"].dot(fb["n"])
                if dot_n < 0.998:
                    continue
                # Exact plane-to-centroid separation
                ca = sum(fa["pts"], Vector()) / len(fa["pts"])
                cb = sum(fb["pts"], Vector()) / len(fb["pts"])
                sep = max(abs(fa["n"].dot(cb - ca)), abs(fb["n"].dot(ca - cb)))
                if sep > dist_tol:
                    continue
                # Project both polygons onto 2D plane orthogonal to fa["n"] and exact clip!
                cn = fa["n"]
                ref = Vector((1, 0, 0)) if abs(cn.x) < 0.9 else Vector((0, 1, 0))
                u_ax = cn.cross(ref).normalized()
                v_ax = cn.cross(u_ax).normalized()
                p2a = _ensure_ccw_2d([(p.dot(u_ax), p.dot(v_ax)) for p in fa["pts"]])
                p2b = _ensure_ccw_2d([(p.dot(u_ax), p.dot(v_ax)) for p in fb["pts"]])
                inter = _clip_poly_2d(p2a, p2b)
                area = _poly_area_2d(inter)
                if area >= area_min:
                    mid = 0.5 * (ca + cb)
                    uvz = world_to_uv(mid)
                    rec = {
                        "obj_a": fa["obj"], "mat_a": fa["mat"],
                        "obj_b": fb["obj"], "mat_b": fb["mat"],
                        "sep_mm": round(sep * 1000.0, 2),
                        "area_m2": round(area, 4),
                        "uvz": [round(x, 3) for x in uvz],
                    }
                    if fa["mat"] != fb["mat"]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    diff_hits.sort(key=lambda r: -r["area_m2"])
    same_hits.sort(key=lambda r: -r["area_m2"])
    return diff_hits, same_hits

def run_glazing_raycast(dist=0.45):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    total = 0
    blocked = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        me = obj.data
        mw = obj.matrix_world
        mats = [m.name if m else "" for m in me.materials]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else ""
            if "Glass" not in mname or poly.area < 0.05:
                continue
            total += 1
            pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = sum(pts, Vector()) / len(pts)
            # Test 4 quadrant sample points slightly inset toward centroid, raycasting outward & inward 0.45m
            hit_both_blocked = False
            blocked_side = None
            for side_s in (1.0, -1.0):
                side_hits = 0
                for p in pts[:4]:
                    sp = c.lerp(p, 0.45) + n * (side_s * 0.015)
                    ok, loc, norm, fi, hobj, hmat = scene.ray_cast(depsgraph, sp, n * side_s, distance=dist)
                    if ok and hobj != obj:
                        hm = hobj.data.materials[0].name if (hobj.type == "MESH" and hobj.data.materials) else ""
                        if "Glass" not in hm:
                            side_hits += 1
                if side_hits >= 3:
                    hit_both_blocked = True
                    blocked_side = f"{'out' if side_s>0 else 'in'}({side_hits}/4)"
            if hit_both_blocked:
                blocked.append({"obj": obj.name, "uvz": [round(x, 3) for x in world_to_uv(c)], "side": blocked_side})
    return total, blocked

def run_full_audit():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    with open(BLEND_PATH, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    bad_lights = [o.name for o in light_objs if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]

    # Bounds
    xs, ys, zs = [], [], []
    verts_n = 0; faces_n = 0
    for o in mesh_objs:
        verts_n += len(o.data.vertices)
        faces_n += len(o.data.polygons)
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    diff_hits, same_hits = run_exact_sat_audit()
    glass_total, glass_blocked = run_glazing_raycast()

    report = {
        "asset_id": ASSET_ID,
        "sha256": sha256,
        "scene": scene.name,
        "collections": [c.name for c in bpy.data.collections],
        "root_empty": [o.name for o in bpy.data.objects if o.type == "EMPTY"],
        "mesh_count": len(mesh_objs),
        "verts": verts_n,
        "faces": faces_n,
        "light_count": len(light_objs),
        "bad_visible_lights": bad_lights,
        "camera_count": len(cam_objs),
        "font_count": len(bpy.data.fonts),
        "material_count": len(bpy.data.materials),
        "packed_images": [im.name for im in bpy.data.images if im.packed_file is not None],
        "unpacked_images": unpacked_imgs,
        "libraries": [l.filepath for l in bpy.data.libraries],
        "bounds_world": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_diff_count": len(diff_hits),
        "sat_same_count": len(same_hits),
        "sat_diff_top": diff_hits[:20],
        "sat_same_top": same_hits[:20],
        "glazing_total_panes": glass_total,
        "glazing_blocked_count": len(glass_blocked),
        "glazing_blocked": glass_blocked[:15],
    }
    print(json.dumps(report, indent=2))
    return report

# ==============================================================================
# NEUTRAL-DAYLIGHT EXTERIOR + 100% NATIVE-LIT INTERIOR + CUTAWAY PLAN RENDERER
# ==============================================================================
def setup_camera(name, pos_uvz, tgt_uvz, lens=28.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    p = uv_to_world(*pos_uvz)
    t = uv_to_world(*tgt_uvz)
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam

def setup_world(is_exterior: bool):
    scene = bpy.context.scene
    w = bpy.data.worlds.new("ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if is_exterior:
        bg.inputs["Color"].default_value = (0.52, 0.66, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 0.42
    else:
        # Low cool exterior sky visible through windows ONLY — interior is 100% illuminated by native AREA lights!
        bg.inputs["Color"].default_value = (0.55, 0.70, 0.92, 1.0)
        bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def add_review_sun(az_deg=225.0, el_deg=36.0, energy=3.6):
    sd = bpy.data.lights.new("ReviewSun", type="SUN")
    sd.energy = energy
    sd.color = (1.0, 0.96, 0.89)
    sd.angle = math.radians(2.0)
    so = bpy.data.objects.new("ReviewSun", sd)
    bpy.context.scene.collection.objects.link(so)
    # Direction from sun to origin
    az = math.radians(az_deg) + THETA_U
    el = math.radians(el_deg)
    sv = Vector((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)))
    so.rotation_euler = (-sv).to_track_quat("-Z", "Y").to_euler()
    return so

def render_review_set(out_dir: str, samples_ext=28, samples_int=28, only_names: set[str] | None = None):
    os.makedirs(out_dir, exist_ok=True)
    # 1. EXTERIOR VIEWS (10 comprehensive angles matching sv_01..sv_08 + aerial + close-ups!)
    ext_views = [
        ("ext_01_sw_hero",       (-15.5, -14.5, 4.8),  (6.2, 9.5, 5.4),  30.0, 225.0, 34.0),
        ("ext_02_west_front",    (-17.5,  11.4, 4.6),  (5.5, 11.4, 5.8), 28.0, 215.0, 35.0),
        ("ext_03_nw_oblique",    (-14.5,  34.0, 5.2),  (6.2, 14.5, 5.6), 30.0, 145.0, 34.0),
        ("ext_04_north_facade",  (  6.8,  41.5, 5.4),  (6.8, 22.8, 5.8), 28.0, 130.0, 36.0),
        ("ext_05_south_dodge",   (  6.8, -17.5, 4.4),  (6.8,  2.5, 5.4), 28.0, 235.0, 35.0),
        ("ext_06_se_oblique",    ( 26.5, -12.5, 5.2),  (8.5,  9.5, 5.6), 30.0, 305.0, 34.0),
        ("ext_07_east_rear",     ( 29.0,  11.8, 5.4),  (9.5, 11.8, 5.8), 28.0, 320.0, 36.0),
        ("ext_08_aerial_roof",   (-16.0,  -9.0, 24.0), (6.5, 11.5, 6.5), 32.0, 225.0, 44.0),
        ("ext_09_close_sw_sign", ( -4.2,  -6.8, 1.8),  (4.0, -0.4, 1.9), 34.0, 225.0, 34.0),
        ("ext_10_close_bay_nw",  ( -8.5,  15.5, 3.2),  (1.0, 18.8, 4.0), 34.0, 200.0, 34.0),
    ]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples_ext
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 576
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.15
    setup_world(is_exterior=True)
    for (nm, pos, tgt, lens, az, el) in ext_views:
        if only_names and nm not in only_names:
            continue
        sun = add_review_sun(az, el, 3.8)
        cam = setup_camera(f"Cam_{nm}", pos, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(sun, do_unlink=True)

    # 2. 100% NATIVE-LIT INTERIOR EYE-LEVEL VIEWS (15 views across ALL 4 levels!)
    int_views = [
        ("int_01_f1_great_room",     ( 9.20,  1.20, 2.25), ( 4.80,  4.20, 2.00), 22.0),
        ("int_02_f1_foyer_winseat",  ( 5.20,  8.40, 2.20), ( 2.15, 13.00, 1.95), 21.0),
        ("int_03_f1_dining_hall",    (11.30,  5.80, 2.25), ( 8.40, 10.80, 1.75), 22.0),
        ("int_04_f1_kitchen",        (11.20, 18.20, 2.25), ( 5.90, 20.60, 1.90), 20.0),
        ("int_05_f2_sw_terracotta",  ( 4.10,  5.80, 5.25), ( 1.15,  7.45, 4.95), 22.0),
        ("int_06_f2_nw_sage_study",  ( 4.10, 17.50, 5.25), ( 1.25, 19.35, 4.95), 22.0),
        ("int_07_f2_loft_bedroom",   ( 4.15, 14.20, 5.30), ( 2.55, 10.60, 4.95), 22.0),
        ("int_08_f2_community_bath", (11.35, 20.10, 5.30), ( 7.60, 18.60, 4.95), 22.0),
        ("int_09_f3_hall_psalm",     ( 5.30, 15.60, 8.15), ( 5.30,  6.10, 7.90), 24.0),
        ("int_10_f3_east_dormer",    ( 6.60, 10.60, 8.15), (10.50, 14.50, 7.95), 22.0),
        ("int_11_bsm_laundry",       (10.60, 18.80, -0.75),( 6.80, 21.50, -1.05), 21.0),
        ("int_12_bsm_chapter",       ( 9.50,  8.80, -0.75),( 6.40,  1.20, -1.05), 22.0),
        ("int_13_f1_piano_console",  ( 6.40,  1.15, 2.20), (10.60,  4.45, 1.70), 24.0),
        ("int_14_bsm_laundry_cubby", ( 7.15, 21.10, -0.75),( 9.20, 17.80, -1.15), 22.0),
        ("int_15_f1_stair_foyer",    ( 4.10, 16.50, 2.20), ( 7.20, 15.20, 2.60), 22.0),
        ("int_16_f1_kitchen_sink",   ( 7.05, 18.70, 2.35), (11.65, 20.15, 1.65), 22.0),
        ("int_17_f1_foyer_console",  ( 2.85, 12.60, 2.20), ( 5.35,  6.20, 1.85), 21.0),
    ]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples_int
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 576
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.35
    setup_world(is_exterior=False)
    # Soft directional sunlight ONLY for realistic daylight through windows (zero fake interior fills!)
    sun = add_review_sun(220.0, 32.0, 2.8)
    for (nm, pos, tgt, lens) in int_views:
        if only_names and nm not in only_names:
            continue
        cam = setup_camera(f"Cam_{nm}", pos, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)

    # 3. 4 BMESH-CLIPPED ORTHOGRAPHIC FLOOR PLAN CUTAWAYS (BSM / F1 / F2 / F3!)
    plans = [
        ("plan_00_bsm", Z_CUT :=  0.15),
        ("plan_01_f1",            3.15),
        ("plan_02_f2",            6.15),
        ("plan_03_f3",            8.95),
    ]
    for (nm, z_cut) in plans:
        if only_names and nm not in only_names:
            continue
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 28
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 5
        scene.render.resolution_x = 800
        scene.render.resolution_y = 1120
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.exposure = 0.20
        setup_world(is_exterior=True)
        # Bisect & discard all geometry strictly above z_cut
        for obj in list(bpy.data.objects):
            if obj.type != "MESH":
                continue
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((0, 0, z_cut)),
                                   plane_no=Vector((0, 0, 1)), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=obj.matrix_world.inverted(), verts=bm.verts)
            bm.to_mesh(obj.data)
            bm.free()
        # Orthographic top-down camera aligned to building UV frame!
        cam_d = bpy.data.cameras.new(f"Cam_{nm}")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 26.5
        cam = bpy.data.objects.new(f"Cam_{nm}", cam_d)
        scene.collection.objects.link(cam)
        cam.location = uv_to_world(6.3, 11.4, z_cut + 22.0)
        cam.rotation_euler = (0.0, 0.0, THETA_U)
        scene.camera = cam
        sun = add_review_sun(220.0, 62.0, 2.2)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    rev_tag = "r01"
    for a in argv:
        if a.startswith("--rev="):
            rev_tag = a.split("=", 1)[1]
    rev_dir = os.path.join("audit", ASSET_ID, "second_pass", rev_tag)
    os.makedirs(rev_dir, exist_ok=True)
    report = run_full_audit()
    with open(os.path.join(rev_dir, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    if not audit_only:
        only = None
        for a in argv:
            if a.startswith("--only="):
                only = set(a.split("=", 1)[1].split(","))
        render_review_set(rev_dir, only_names=only)
