"""
Strict Reopened Verifier-Mirrored Audit & 25-View Cycles CPU Review Renderer
Rank 171: Gemini Cooperative (172 Littleton St, West Lafayette, IN)
Asset ID: massing_gemini_cooperative_fid825 (Purdue GIS FID 825, local_coordinates=True)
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

ASSET_ID = "massing_gemini_cooperative_fid825"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

THETA_B = math.radians(69.5672)
BX, BY = math.cos(THETA_B), math.sin(THETA_B)
AX, AY = BY, -BX


def h_to_local(a: float, b: float, z: float) -> Vector:
    return Vector((a * AX + b * BX, a * AY + b * BY, z))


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

    diff_hits, same_hits = [], []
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
        if obj.type != "MESH" or "GEM_Glass_GEM_Glass_Ext" not in obj.name:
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
# 3. CYCLES CPU REVIEW RENDERER (11 EXT + 11 INT + 3 FLOORPLANS = 25 VIEWS)
# ==============================================================================
def setup_world(is_exterior: bool):
    scene = bpy.context.scene
    w = bpy.data.worlds.new("GEM_ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if is_exterior:
        bg.inputs["Color"].default_value = (0.48, 0.65, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 1.15
    else:
        bg.inputs["Color"].default_value = (0.50, 0.66, 0.84, 1.0)
        bg.inputs["Strength"].default_value = 0.72
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_sun(az_deg: float, el_deg: float, strength: float = 4.2):
    ld = bpy.data.lights.new("ReviewSun", type="SUN")
    ld.energy = strength
    ld.color = (1.0, 0.96, 0.89)
    ld.angle = math.radians(1.2)
    lo = bpy.data.objects.new("ReviewSun", ld)
    bpy.context.scene.collection.objects.link(lo)
    az = math.radians(az_deg); el = math.radians(el_deg)
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    lo.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return lo


def add_temp_horizon_ground():
    bm = bmesh.new()
    vs = [bm.verts.new(Vector((x, y, -0.045))) for x, y in [(-320, -320), (320, -320), (320, 320), (-320, 320)]]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("Audit_Ground")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Audit_Ground_Mat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.088, 0.172, 0.046, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.93
    me.materials.append(m)
    obj = bpy.data.objects.new("Audit_Ground", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def setup_camera(name: str, pos: Vector, tgt: Vector, lens: float = 28.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 800.0
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = pos
    direction = tgt - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def render_review_set(out_dir: str, only_names: set[str] | None = None, samples_ext: int = 32, samples_int: int = 36):
    os.makedirs(out_dir, exist_ok=True)
    abs_blend = os.path.abspath(BLEND_PATH)

    ext_views = [
        ("ext_01_wnw_hero_official",  h_to_local(-34.0, -24.0, 2.4),  h_to_local(-2.0,  -3.5, 4.6), 30.0, 235.0, 34.0),
        ("ext_02_west_front_elev",    h_to_local(-52.0,  -1.0, 5.0),  h_to_local( 0.0,  -1.0, 4.8), 34.0, 255.0, 38.0),
        ("ext_03_nw_oblique",         h_to_local(-34.0,  34.0, 5.5),  h_to_local( 0.0,   2.0, 4.8), 32.0, 305.0, 36.0),
        ("ext_04_north_elev",         h_to_local(  0.0,  46.0, 5.2),  h_to_local( 0.0,   8.0, 4.8), 34.0, 340.0, 38.0),
        ("ext_05_ne_oblique",         h_to_local( 36.0,  34.0, 5.5),  h_to_local( 1.0,   2.0, 4.8), 32.0,  50.0, 38.0),
        ("ext_06_east_rear_elev",     h_to_local( 52.0,  -1.0, 5.0),  h_to_local( 1.0,  -1.0, 4.8), 34.0,  95.0, 38.0),
        ("ext_07_se_oblique",         h_to_local( 34.0, -34.0, 5.2),  h_to_local( 1.0,  -4.0, 4.6), 32.0, 145.0, 36.0),
        ("ext_08_south_sunroom_elev", h_to_local(  1.5, -44.0, 4.5),  h_to_local( 1.5, -14.0, 4.5), 34.0, 195.0, 38.0),
        ("ext_09_aerial_sw",          h_to_local(-38.0, -34.0, 34.0), h_to_local( 0.0,   0.0, 4.5), 32.0, 225.0, 46.0),
        ("ext_10_close_porch_sign",   h_to_local(-21.0, -14.5, 2.0),  h_to_local(-4.5,  -7.5, 2.8), 28.0, 240.0, 34.0),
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

    if not only_names or "ext_11_aerial_topdown" in only_names:
        scene.render.resolution_x = 768
        scene.render.resolution_y = 1024
        sun = add_review_sun(205.0, 56.0, 4.2)
        cd = bpy.data.cameras.new("Cam_ext_11_aerial_topdown")
        cd.type = "ORTHO"
        cd.ortho_scale = 52.0
        cam = bpy.data.objects.new("Cam_ext_11_aerial_topdown", cd)
        scene.collection.objects.link(cam)
        cam.location = Vector((-0.5, 0.0, 55.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = cam
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, "ext_11_aerial_topdown.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(sun, do_unlink=True)
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 576
    bpy.data.objects.remove(gnd, do_unlink=True)

    int_views = [
        ("int_01_f1_foyer_stair",       h_to_local(-2.5, -7.8, 2.25), h_to_local( 1.8,  -3.5, 2.05), 20.0),
        ("int_02_f1_living_hearth",     h_to_local(-3.2,-14.6, 2.20), h_to_local( 2.8, -11.2, 1.95), 21.0),
        ("int_03_f1_sunroom_game",      h_to_local(-4.5,-17.2, 2.20), h_to_local( 3.2, -16.6, 1.80), 21.0),
        ("int_04_f1_dining_hall",       h_to_local(-4.5,  4.8, 2.25), h_to_local( 5.8,   2.8, 1.80), 21.0),
        ("int_05_f1_commercial_kitchen",h_to_local(-3.4,  7.2, 2.25), h_to_local( 1.2,  12.4, 1.85), 20.0),
        ("int_06_f1_study_library",     h_to_local(-1.8, 17.5, 2.20), h_to_local( 1.6,  14.2, 1.85), 20.0),
        ("int_07_f2_study_alcove",      h_to_local( 0.4, -3.6, 5.40), h_to_local(-1.8,  -9.8, 5.05), 20.0),
        ("int_08_f2_bedroom_sw",        h_to_local(-0.2,-11.8, 5.40), h_to_local(-4.2, -14.2, 4.95), 20.0),
        ("int_09_f2_brotherhood_bath",  h_to_local( 4.10, -4.95, 5.38), h_to_local( 6.35, -6.70, 4.82), 18.0),
        ("int_10_f3_dormer_loft",       h_to_local( 0.85, -9.20, 8.42), h_to_local(-1.25, -4.40, 8.05), 20.0),
        ("int_11_f3_north_suite",       h_to_local(-2.40, 15.60, 8.08), h_to_local( 1.20, 11.40, 7.65), 19.0),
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
    sun = add_review_sun(225.0, 34.0, 3.0)
    for (nm, pos, tgt, lens) in int_views:
        if only_names and nm not in only_names:
            continue
        cam = setup_camera(f"Cam_{nm}", pos, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)

    plans = [
        ("plan_01_f1", 3.15),
        ("plan_02_f2", 6.25),
        ("plan_03_f3", 8.55),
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
        scene.render.resolution_y = 1200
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
        cam_d.ortho_scale = 48.0
        cam = bpy.data.objects.new(f"Cam_{nm}", cam_d)
        scene.collection.objects.link(cam)
        cam.location = Vector((-0.5, 0.0, z_cut + 35.0))
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = cam
        sun = add_review_sun(215.0, 62.0, 2.2)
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
