"""
Strict Reopened Verifier-Mirrored Audit & Cycles CPU Review Renderer
Rank 157: Burton D. Morgan Center for Entrepreneurship (MRGN, 1201 Mitch Daniels Blvd.)
Asset ID: burton_morgan_center (Purdue GIS FID 80, local_coordinates=True)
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
from mathutils import Vector

ASSET_ID = "burton_morgan_center"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

P_SW_X, P_SW_Y = -11.487, -29.185
P_SE_X, P_SE_Y =  11.901, -26.350
LEN_S = math.hypot(P_SE_X - P_SW_X, P_SE_Y - P_SW_Y)
COS_S = (P_SE_X - P_SW_X) / LEN_S
SIN_S = (P_SE_Y - P_SW_Y) / LEN_S


def s_to_local(us: float, vs: float, z: float) -> Vector:
    return Vector((P_SW_X + us * COS_S - vs * SIN_S, P_SW_Y + us * SIN_S + vs * COS_S, z))


# ==============================================================================
# 1. EXACT 2D-CLIPPED POLYGON SAT AUDIT (<= 6.0 mm, >= 0.005 m2, NO BUCKET CAP)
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

    buckets = defaultdict(list)
    for idx, f in enumerate(faces):
        n = f["n"]
        key = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        buckets[key].append(idx)

    diff_hits = []
    same_hits = []
    checked_pairs = set()

    for key, idxs in buckets.items():
        cand = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nk = (key[0] + dx, key[1] + dy, key[2] + dz)
                    if nk in buckets:
                        cand.extend(buckets[nk])
        cand_sorted = sorted(set(cand), key=lambda i: faces[i]["d"])
        n_c = len(cand_sorted)
        for a_i in range(n_c):
            i = cand_sorted[a_i]
            fi = faces[i]
            ai = fi["aabb"]
            for b_i in range(a_i + 1, n_c):
                j = cand_sorted[b_i]
                fj = faces[j]
                if fj["d"] - fi["d"] > dist_tol + 0.02:
                    break
                pair = (i, j) if i < j else (j, i)
                if pair in checked_pairs:
                    continue
                checked_pairs.add(pair)
                if fi["n"].dot(fj["n"]) < 0.998:
                    continue
                aj = fj["aabb"]
                if (ai[1] + dist_tol < aj[0] or aj[1] + dist_tol < ai[0] or
                    ai[3] + dist_tol < aj[2] or aj[3] + dist_tol < ai[2] or
                    ai[5] + dist_tol < aj[4] or aj[5] + dist_tol < ai[4]):
                    continue
                n_ref = fi["n"]
                d_ref = fi["d"]
                dists = [abs(n_ref.dot(p) - d_ref) for p in fj["pts"]]
                if max(dists) > dist_tol:
                    continue
                up = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
                u_ax = up.cross(n_ref).normalized()
                v_ax = n_ref.cross(u_ax).normalized()
                p2_i = _ensure_ccw_2d([(p.dot(u_ax), p.dot(v_ax)) for p in fi["pts"]])
                p2_j = _ensure_ccw_2d([(p.dot(u_ax), p.dot(v_ax)) for p in fj["pts"]])
                clipped = _clip_poly_2d(p2_i, p2_j)
                ov_area = _poly_area_2d(clipped)
                if ov_area >= area_min:
                    rec = {
                        "obj_a": fi["obj"], "mat_a": fi["mat"],
                        "obj_b": fj["obj"], "mat_b": fj["mat"],
                        "area_m2": round(ov_area, 5),
                        "sep_mm": round(max(dists) * 1000.0, 2),
                        "center": [round(sum(p.x for p in fj["pts"]) / len(fj["pts"]), 3),
                                   round(sum(p.y for p in fj["pts"]) / len(fj["pts"]), 3),
                                   round(sum(p.z for p in fj["pts"]) / len(fj["pts"]), 3)],
                    }
                    if fi["mat"] != fj["mat"]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    diff_hits.sort(key=lambda r: -r["area_m2"])
    same_hits.sort(key=lambda r: -r["area_m2"])
    return diff_hits, same_hits


# ==============================================================================
# 2. BLOCKED EXTERIOR GLAZING RAYCAST AUDIT
# ==============================================================================
def run_glazing_audit():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    total = 0
    blocked = []
    for obj in bpy.data.objects:
        if obj.type != "MESH" or "MRGN_Glass_MRGN_Glass_Ext" not in obj.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        for poly in me.polygons:
            if poly.area < 0.05:
                continue
            total += 1
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            for sign, label in [(1.0, "out"), (-1.0, "in")]:
                hit, loc, norm, idx, hit_obj, _ = scene.ray_cast(depsgraph, c + n * (sign * 0.03), n * sign, distance=0.28)
                if hit and hit_obj != obj and "Glass" not in hit_obj.name:
                    blocked.append({
                        "obj": obj.name, "side": label, "hit": hit_obj.name,
                        "dist_m": round((loc - c).length, 3),
                        "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                    })
                    break
    return total, blocked


def run_full_audit():
    abs_blend = os.path.abspath(BLEND_PATH)
    sha = hashlib.sha256(open(abs_blend, "rb").read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=abs_blend)
    scene = bpy.context.scene
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o for o in bpy.data.objects if o.type == "FONT"]
    roots = [o.name for o in bpy.data.objects if o.type == "EMPTY"]
    bad_lights = [l.name for l in lights if getattr(l, "visible_camera", True) or getattr(l, "visible_glossy", True)]
    packed = sorted(img.name for img in bpy.data.images if img.packed_file is not None)
    unpacked = sorted(img.name for img in bpy.data.images if img.packed_file is None)
    libs = [l.filepath for l in bpy.data.libraries]

    xs, ys, zs = [], [], []
    for o in meshes:
        mw = o.matrix_world
        for corner in o.bound_box:
            p = mw @ Vector(corner)
            xs.append(p.x); ys.append(p.y); zs.append(p.z)

    diff_hits, same_hits = run_exact_sat_audit()
    gl_total, gl_blocked = run_glazing_audit()

    report = {
        "asset_id": ASSET_ID,
        "sha256": sha,
        "scene": scene.name,
        "collections": [c.name for c in scene.collection.children],
        "root_empty": roots,
        "mesh_count": len(meshes),
        "verts": sum(len(o.data.vertices) for o in meshes),
        "faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "camera_count": len(cams),
        "font_count": len(fonts),
        "material_count": len(bpy.data.materials),
        "packed_images": packed,
        "unpacked_images": unpacked,
        "libraries": libs,
        "bounds_local": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_diff_count": len(diff_hits),
        "sat_same_count": len(same_hits),
        "sat_diff_top": diff_hits[:10],
        "sat_same_top": same_hits[:10],
        "glazing_total_panes": gl_total,
        "glazing_blocked_count": len(gl_blocked),
        "glazing_blocked": gl_blocked[:10],
    }
    print(json.dumps(report, indent=2))
    return report


# ==============================================================================
# 3. CYCLES CPU REVIEW RENDERER (10 EXT + 12 INT + 2 FLOORPLAN CUTAWAYS = 24)
# ==============================================================================
def setup_world(is_exterior: bool):
    scene = bpy.context.scene
    w = bpy.data.worlds.new("MRGN_ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if is_exterior:
        bg.inputs["Color"].default_value = (0.48, 0.64, 0.86, 1.0)
        bg.inputs["Strength"].default_value = 1.15
    else:
        bg.inputs["Color"].default_value = (0.50, 0.66, 0.84, 1.0)
        bg.inputs["Strength"].default_value = 0.72
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_sun(az_deg: float, el_deg: float, strength: float = 3.6):
    ld = bpy.data.lights.new("ReviewSun", type="SUN")
    ld.energy = strength
    ld.color = (1.0, 0.96, 0.90)
    ld.angle = math.radians(1.2)
    lo = bpy.data.objects.new("ReviewSun", ld)
    bpy.context.scene.collection.objects.link(lo)
    az = math.radians(az_deg); el = math.radians(el_deg)
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    lo.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return lo


def add_temp_horizon_ground():
    """Temporary wide horizon turf plane for exterior renders ONLY (never saved to .blend!)."""
    bm = bmesh.new()
    vs = [bm.verts.new(Vector((x, y, -0.045))) for x, y in [(-320, -320), (320, -320), (320, 320), (-320, 320)]]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("Audit_Ground")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Audit_Ground_Mat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.085, 0.168, 0.044, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.93
    me.materials.append(m)
    obj = bpy.data.objects.new("Audit_Ground", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def setup_camera(name: str, pos: tuple[float, float, float], tgt: tuple[float, float, float], lens: float = 28.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 800.0
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(pos)
    direction = Vector(tgt) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def render_review_set(out_dir: str, only_names: set[str] | None = None, samples_ext: int = 32, samples_int: int = 36):
    os.makedirs(out_dir, exist_ok=True)
    abs_blend = os.path.abspath(BLEND_PATH)

    ext_views = [
        ("ext_01_sw_hero_2004",    (-44.0, -54.0, 4.2),   (-2.0, -14.0, 5.2), 34.0, 215.0, 36.0),
        ("ext_02_west_elev",       (-74.0,   0.0, 5.2),   (-6.0,   0.0, 5.0), 32.0, 240.0, 38.0),
        ("ext_03_nw_oblique",      (-46.0,  50.0, 5.5),   (-2.0,   4.0, 4.8), 32.0, 295.0, 36.0),
        ("ext_04_north_elev",      ( -2.0,  62.0, 4.8),   (-2.0,  16.0, 4.5), 34.0, 330.0, 38.0),
        ("ext_05_ne_oblique",      ( 40.0,  48.0, 5.5),   ( 2.0,   4.0, 4.8), 32.0,  55.0, 38.0),
        ("ext_06_east_vcanopy",    ( 48.0, -34.0, 3.8),   ( 8.0,  -4.0, 4.8), 28.0, 125.0, 34.0),
        ("ext_07_se_oblique",      ( 38.0, -54.0, 4.2),   ( 4.0, -16.0, 5.2), 34.0, 150.0, 36.0),
        ("ext_08_south_pavilion",  ( -1.0, -58.0, 3.8),   ( 0.0, -24.0, 5.0), 34.0, 185.0, 38.0),
        ("ext_09_aerial_sw",       (-50.0, -52.0, 42.0),  (-2.0,  -2.0, 4.5), 32.0, 210.0, 46.0),
        ("ext_10_close_east_entry",( 30.2, -12.6, 2.5),   (10.0, -14.8, 5.0), 26.0, 120.0, 36.0),
    ]
    bpy.ops.wm.open_mainfile(filepath=abs_blend)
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
    scene.view_settings.exposure = 0.25
    setup_world(is_exterior=True)
    gnd = add_temp_horizon_ground()
    for (nm, pos, tgt, lens, az, el) in ext_views:
        if only_names and nm not in only_names:
            continue
        sun = add_review_sun(az, el, 4.4)
        cam = setup_camera(f"Cam_{nm}", pos, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(sun, do_unlink=True)
    # Top-down orthographic roof aerial matching Esri orthophoto (EXT-R1-4!)
    if not only_names or "ext_11_aerial_topdown" in only_names:
        scene.render.resolution_x = 768
        scene.render.resolution_y = 1024
        sun = add_review_sun(195.0, 56.0, 4.2)
        cd = bpy.data.cameras.new("Cam_ext_11_aerial_topdown")
        cd.type = "ORTHO"
        cd.ortho_scale = 72.0
        cam = bpy.data.objects.new("Cam_ext_11_aerial_topdown", cd)
        scene.collection.objects.link(cam)
        cam.location = Vector((-2.5, -0.5, 65.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = cam
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, "ext_11_aerial_topdown.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(sun, do_unlink=True)
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 576
    bpy.data.objects.remove(gnd, do_unlink=True)

    p_at_cam  = s_to_local(21.2, 12.6, 1.85); p_at_tgt  = s_to_local( 8.5, 11.4, 3.20)
    p_at2_cam = s_to_local( 3.2, 11.8, 1.80); p_at2_tgt = s_to_local(18.0, 11.8, 2.60)
    p_caf_cam = s_to_local( 1.5,  7.6, 1.75); p_caf_tgt = s_to_local(12.2,  4.8, 1.55)
    p_lng_cam = s_to_local( 9.8,  5.6, 1.75); p_lng_tgt = s_to_local( 3.4,  2.6, 1.35)
    p_pit_cam = s_to_local(17.2,  8.6, 1.75); p_pit_tgt = s_to_local(20.1,  2.2, 1.50)
    p_m2_cam  = s_to_local(19.8, 12.2, 6.20); p_m2_tgt  = s_to_local( 6.0, 11.8, 6.40)
    p_p2_cam  = s_to_local(14.8,  7.6, 6.20); p_p2_tgt  = s_to_local( 4.0,  3.2, 5.75)
    int_views = [
        ("int_01_f1_atrium_stair",    tuple(p_at_cam),  tuple(p_at_tgt),  20.0),
        ("int_02_f1_atrium_west",     tuple(p_at2_cam), tuple(p_at2_tgt), 21.0),
        ("int_03_f1_morgan_cafe",     tuple(p_caf_cam), tuple(p_caf_tgt), 21.0),
        ("int_04_f1_pavilion_lounge", tuple(p_lng_cam), tuple(p_lng_tgt), 22.0),
        ("int_05_f1_pitch_boardroom", tuple(p_pit_cam), tuple(p_pit_tgt), 21.0),
        ("int_06_f1_lecture_121",     (-0.6,  3.8, 3.05), (-6.0, -10.8, 1.85), 20.0),
        ("int_07_f1_innovation_lab",  (-0.5, 16.8, 1.85), (-7.2,   7.2, 1.40), 21.0),
        ("int_08_f1_east_corridor",   ( 4.8, -11.5, 1.75), ( 2.5,  14.0, 1.65), 22.0),
        ("int_09_f1_restroom",        (-8.6, 19.2, 1.75), (-8.2,  25.2, 1.45), 21.0),
        ("int_10_f2_atrium_bridge",   tuple(p_m2_cam),  tuple(p_m2_tgt),  20.0),
        ("int_11_f2_venture_commons", tuple(p_p2_cam),  tuple(p_p2_tgt),  20.0),
        ("int_12_f2_seminar_studio",  (-0.6, 16.8, 6.25), (-6.8,   6.8, 5.85), 21.0),
    ]
    bpy.ops.wm.open_mainfile(filepath=abs_blend)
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
    scene.view_settings.exposure = 0.25
    setup_world(is_exterior=False)
    sun = add_review_sun(210.0, 32.0, 3.0)
    for (nm, pos, tgt, lens) in int_views:
        if only_names and nm not in only_names:
            continue
        cam = setup_camera(f"Cam_{nm}", pos, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)

    plans = [
        ("plan_01_f1", 3.45),
        ("plan_02_f2", 7.35),
    ]
    for (nm, z_cut) in plans:
        if only_names and nm not in only_names:
            continue
        bpy.ops.wm.open_mainfile(filepath=abs_blend)
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 28
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 5
        scene.render.resolution_x = 768
        scene.render.resolution_y = 1280
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.exposure = 0.20
        setup_world(is_exterior=True)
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
        cam_d = bpy.data.cameras.new(f"Cam_{nm}")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 68.0
        cam = bpy.data.objects.new(f"Cam_{nm}", cam_d)
        scene.collection.objects.link(cam)
        cam.location = Vector((0.5, -0.5, z_cut + 35.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = cam
        sun = add_review_sun(205.0, 62.0, 2.2)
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
