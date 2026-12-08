"""
Reopened Independent-Grade Audit & Cycles Review Renderer for:
  Rank 149: Richard Owen Residence Hall (OWEN, 1160 W. Stadium Ave.)
  Stable Asset ID: owen_hall
"""

import os
import sys
import math
import json
import hashlib
import argparse
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLDG_ID = "owen_hall"
ASSET_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{BLDG_ID}.blend"))
OUT_ROOT = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass"))

THETA = math.radians(-0.157)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def to_local(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12
    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-14:
            return p1
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = list(subject)
    if len(out) < 3 or len(clip) < 3:
        return []
    area_c = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if area_c < 0:
        clip = list(reversed(clip))
    for i in range(len(clip)):
        a = clip[i]; b = clip[(i + 1) % len(clip)]
        inp = out; out = []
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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return abs(0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def run_strict_audit(rev_dir):
    coll = bpy.data.collections.get(f"Asset_{BLDG_ID}")
    assert coll is not None, f"Missing collection Asset_{BLDG_ID}"
    col_objs = list(coll.all_objects)
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]

    unpacked = [img.name for img in bpy.data.images if img.packed_file is None and img.source == "FILE"]
    packed = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    linked_libs = [lib.filepath for lib in bpy.data.libraries]

    xs, ys, zs = [], [], []
    polys = []
    for obj in meshes:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = [m.name if m else "None" for m in me.materials]
        for p in me.polygons:
            vw = [mw @ me.vertices[vi].co for vi in p.vertices]
            for v in vw:
                xs.append(v.x); ys.append(v.y); zs.append(v.z)
            if p.area < 0.004:
                continue
            n = (nm @ p.normal).normalized()
            if n.length < 0.5:
                continue
            d = n.dot(vw[0])
            mn = Vector((min(v.x for v in vw), min(v.y for v in vw), min(v.z for v in vw)))
            mx = Vector((max(v.x for v in vw), max(v.y for v in vw), max(v.z for v in vw)))
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            polys.append((obj.name, mname, n, d, vw, mn, mx, p.area))

    grid = {}
    CELL = 2.0
    for idx, (oname, mname, n, d, vw, mn, mx, area) in enumerate(polys):
        cn, cd = n, d
        if (abs(cn.x) > 1e-3 and cn.x < 0) or (abs(cn.x) <= 1e-3 and abs(cn.y) > 1e-3 and cn.y < 0) or (abs(cn.x) <= 1e-3 and abs(cn.y) <= 1e-3 and cn.z < 0):
            cn = -cn; cd = -cd
        nq = (round(cn.x * 10), round(cn.y * 10), round(cn.z * 10))
        dq = int(math.floor(cd / 0.02))
        ix0, ix1 = int(math.floor(mn.x / CELL)), int(math.floor(mx.x / CELL))
        iy0, iy1 = int(math.floor(mn.y / CELL)), int(math.floor(mx.y / CELL))
        iz0, iz1 = int(math.floor(mn.z / CELL)), int(math.floor(mx.z / CELL))
        for dd in (dq - 1, dq, dq + 1):
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    for iz in range(iz0, iz1 + 1):
                        grid.setdefault((nq, dd, ix, iy, iz), []).append(idx)

    seen_pairs = set()
    sat_diff, sat_same = [], []
    for bucket in grid.values():
        if len(bucket) < 2:
            continue
        for i in range(len(bucket)):
            ia = bucket[i]
            oa, ma, na, da, vwa, mna, mxa, area_a = polys[ia]
            for j in range(i + 1, len(bucket)):
                ib = bucket[j]
                key = (ia, ib) if ia < ib else (ib, ia)
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                ob, mb, nb, db, vwb, mnb, mxb, area_b = polys[ib]
                if (mxa.x < mnb.x - 0.006 or mxb.x < mna.x - 0.006 or
                    mxa.y < mnb.y - 0.006 or mxb.y < mna.y - 0.006 or
                    mxa.z < mnb.z - 0.006 or mxb.z < mna.z - 0.006):
                    continue
                dot = na.dot(nb)
                if dot < 0.996:
                    continue
                ctra = sum(vwa, Vector((0, 0, 0))) / len(vwa)
                ctrb = sum(vwb, Vector((0, 0, 0))) / len(vwb)
                sep = 0.5 * (abs(na.dot(ctrb - ctra)) + abs(nb.dot(ctra - ctrb)))
                if sep > 0.006:
                    continue
                up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                tx = na.cross(up).normalized()
                ty = na.cross(tx).normalized()
                p2a = [(v.dot(tx), v.dot(ty)) for v in vwa]
                p2b = [(v.dot(tx), v.dot(ty)) for v in vwb]
                ov_area = poly_area_2d(clip_poly_2d(p2a, p2b))
                if ov_area >= 0.004:
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "sep_mm": round(sep * 1000.0, 2), "area_m2": round(ov_area, 4),
                        "local_ctr": [round(ctra.x, 3), round(ctra.y, 3), round(ctra.z, 3)],
                    }
                    if ma != mb:
                        sat_diff.append(rec)
                    else:
                        sat_same.append(rec)

    # Blocked exterior glazing BVH raycast
    opq_verts, opq_tris = [], []
    glass_checks = []
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "None" for m in me.materials]
        base_v = len(opq_verts)
        for v in me.vertices:
            opq_verts.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            if "Glass_Exterior" in mname or "Glass_Frosted" in mname:
                if p.area >= 0.20:
                    vw = [mw @ me.vertices[vi].co for vi in p.vertices]
                    ctr = sum(vw, Vector((0, 0, 0))) / len(vw)
                    n = (mw.to_3x3().inverted_safe().transposed() @ p.normal).normalized()
                    if abs(n.z) < 0.35:
                        glass_checks.append((obj.name, mname, ctr, n, p.area))
            elif "Glass" not in mname:
                verts_p = list(p.vertices)
                for k in range(1, len(verts_p) - 1):
                    opq_tris.append((base_v + verts_p[0], base_v + verts_p[k], base_v + verts_p[k + 1]))

    bvh = BVHTree.FromPolygons(opq_verts, opq_tris)
    blocked = []
    for oname, mname, ctr, n, area in glass_checks:
        hit_pos, _, _, dist_pos = bvh.ray_cast(ctr + n * 0.03, n, 0.38)
        hit_neg, _, _, dist_neg = bvh.ray_cast(ctr - n * 0.03, -n, 0.38)
        if hit_pos is not None and hit_neg is not None:
            blocked.append({
                "obj": oname, "mat": mname, "ctr": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                "d_pos": round(dist_pos, 3), "d_neg": round(dist_neg, 3),
            })

    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission or l.visible_shadow)]
    sha256 = hashlib.sha256(open(ASSET_PATH, "rb").read()).hexdigest()

    report = {
        "building_id": BLDG_ID,
        "asset_path": ASSET_PATH,
        "sha256": sha256,
        "meshes": len(meshes),
        "lights": len(lights),
        "stray_objects": stray,
        "cameras_in_saved_file": cameras,
        "fonts_in_saved_file": fonts,
        "bad_visible_lights": len(bad_lights),
        "packed_images": packed,
        "unpacked_external_images": unpacked,
        "linked_libraries": linked_libs,
        "bounds_local_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_polygon_diff_count": len(sat_diff),
        "sat_polygon_same_count": len(sat_same),
        "exterior_glass_faces_checked": len(glass_checks),
        "blocked_exterior_glazing": len(blocked),
    }
    os.makedirs(rev_dir, exist_ok=True)
    with open(os.path.join(rev_dir, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    if sat_diff:
        from collections import Counter
        c = Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"]) for r in sat_diff)
        print("SAT DIFF BREAKDOWN:", c.most_common(12))
        print("SAT DIFF SAMPLES:", json.dumps(sat_diff[:6], indent=2))
    if sat_same:
        from collections import Counter
        c = Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"]) for r in sat_same)
        print("SAT SAME BREAKDOWN:", c.most_common(12))
        print("SAT SAME SAMPLES:", json.dumps(sat_same[:6], indent=2))
    if blocked:
        print("BLOCKED GLAZING SAMPLES:", json.dumps(blocked[:12], indent=2))


def setup_camera(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam_data = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    loc = to_local(*loc_uvz)
    tgt = to_local(*tgt_uvz)
    cam_obj.location = loc
    direction = tgt - loc
    if abs(direction.normalized().z) > 0.999:
        cam_obj.rotation_euler = (0.0, 0.0, THETA)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def render_views(rev_dir, only_list, samples, width, height):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.image_settings.file_format = "PNG"

    # Temporary campus lawn frame at grade Z = -0.02 w/ crisp footprint cutout so lawn NEVER slices through Lower-Level windows!
    import bmesh as _bm
    gbm = _bm.new()
    # Build 4 outer lawn strips surrounding [-46.85..+40.85] x [-52.0..+55.65] + 2 courtyard gaps (Central Commons excluded!)
    # Even simpler: 4 outer strips + South courtyard lawn (u in [-32.8..+28.9], v in [-52.0..-21.8]) + North lot (u in [-32.8..+28.9], v in [+26.1..+55.65])!
    g_rects = [
        (-220.0,  220.0, -220.0,  -51.95),  # South lawn
        (-220.0,  220.0,   55.60,  220.0),  # North lawn
        (-220.0,  -45.72, -51.95,   55.60), # West lawn
        (  39.67, 220.0,  -51.95,   55.60), # East lawn
        ( -32.78,  15.53, -51.95,  -21.78), # South central courtyard (West of SE Pavilion!)
        ( -32.78, -21.45, -21.78,  -16.08), # SW link south pocket
        (  15.53,  25.42, -51.95,  -24.22), # South of SE Pavilion
        (  25.42,  28.93, -51.95,  -16.08), # SE pocket
        ( -32.78, -21.45,  19.82,   26.08), # NW link north pocket
        (  15.55,  28.93,  19.82,   26.08), # NE link north pocket
        ( -32.78,  28.93,  26.08,   55.60), # North parking court
    ]
    for x0, x1, y0, y1 in g_rects:
        vs = [gbm.verts.new(to_local(x, y, -0.02)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        gbm.faces.new(vs)
    gme = bpy.data.meshes.new("_Temp_Review_Ground_Mesh")
    gbm.to_mesh(gme); gbm.free()
    gnd = bpy.data.objects.new("_Temp_Review_Ground", gme)
    scene.collection.objects.link(gnd)
    gm = bpy.data.materials.new("_Temp_Review_Ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.20, 0.09, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gnd.data.materials.append(gm)

    views = [
        # 10 Exterior Views (covering ALL elevations, South Loggia + SE Portal, Stair Towers, North Dock & Aerial!)
        ("ext_01_south_courtyard_hero",     ( -2.0, -86.0,  6.5), ( -2.0, -18.0,  4.2), 28.0, None, None, 0.0),
        ("ext_02_south_loggia_se_portal",   (  8.0, -48.0,  2.8), (  6.0, -21.0,  3.2), 26.0, None, None, 0.0),
        ("ext_03_sw_oblique_stadium",       (-78.0, -82.0,  9.5), (-18.0, -15.0,  4.8), 28.0, None, None, 0.0),
        ("ext_04_se_oblique_stadium",       ( 74.0, -82.0,  9.5), ( 12.0, -15.0,  4.8), 28.0, None, None, 0.0),
        ("ext_05_west_jischke_facade",      (-96.0,   2.0,  7.5), (-45.0,   2.0,  5.0), 26.0, None, None, 0.0),
        ("ext_06_west_stair_closeup",       (-64.0, -34.0,  3.2), (-46.0, -41.0,  4.8), 28.0, None, None, 0.0),
        ("ext_07_nw_oblique_tower",         (-78.0,  86.0,  9.5), (-18.0,  18.0,  4.8), 28.0, None, None, 0.0),
        ("ext_08_north_dock_courtyard",     ( -3.0,  86.0,  6.5), ( -3.0,  22.0,  4.0), 26.0, None, None, 0.0),
        ("ext_09_east_ford_facade",         ( 88.0,   2.0,  7.5), ( 39.0,   2.0,  5.0), 26.0, None, None, 0.0),
        ("ext_10_aerial_roof_ortho",        ( -3.0,   2.0,150.0), ( -3.0,   2.0,  0.0), 35.0, 185.0, None, 0.0),

        # 12 Native-Lit Interior Views at STRICT NEUTRAL AgX exposure = 0.0 (covering EVERY major zone across ALL 4 floors!)
        ("int_01_lobby_desk_sign",          (  4.8,  -7.5,  3.45), (  9.2,   4.8,  3.15), 22.0, None, None, 0.0),
        ("int_02_south_lounge_hero",        (-17.8,  -9.5,  3.45), (  2.5, -16.5,  3.05), 21.0, None, None, 0.0),
        ("int_03_lounge_piano_art",         ( -6.5, -17.5,  3.35), (-19.5, -11.5,  3.15), 21.0, None, None, 0.0),
        ("int_04_study_center_comp",        (-19.5,  -4.8,  3.35), ( -5.5,   2.8,  2.85), 21.0, None, None, 0.0),
        ("int_05_kitchenette_sink",         (-19.2,   9.2,  3.30), (-12.5,  14.8,  2.75), 22.0, None, None, 0.0),
        ("int_06_rec_lounge_hussar",        ( -8.5, -13.5,  0.65), (-12.2,   3.5,  0.35), 20.0, None, None, 0.0),
        ("int_07_rec_media_foosball",       (  2.5,  -4.8,  0.65), ( 12.2,  -9.2,  0.15), 21.0, None, None, 0.0),
        ("int_08_central_laundry",          (-11.2,  18.8,  0.72), (-11.2,   8.0,  0.08), 18.0, None, None, 0.0),
        ("int_09_west_1f_corridor",         (-39.25,-48.0,  3.35), (-39.25, -12.0, 3.15), 22.0, None, None, 0.0),
        ("int_10_dorm_room_2f_west",        (-40.6, -34.2,  6.08), (-44.8, -32.6,  5.45), 18.0, None, None, 0.0),
        ("int_11_community_restroom_2f",    (-37.8,  -2.2,  6.15), (-33.6,  -2.2,  5.65), 16.0, None, None, 0.0),
        ("int_12_glazed_stairwell_s2w",     (-41.2,   0.85, 6.05), (-46.5,   1.90, 5.60), 20.0, None, None, 0.0),

        # 4 Orthographic Floor-Plan Cutaways (Lower, 1F, 2F, 3F — verifying 100% furnished rooms & circulation!)
        ("plan_00_lower_level",             ( -3.0,   2.0, 80.0), ( -3.0,   2.0,  0.0), 35.0, 175.0, 80.0 - 1.15, 0.0),
        ("plan_01_floor1_main",             ( -3.0,   2.0, 80.0), ( -3.0,   2.0,  0.0), 35.0, 175.0, 80.0 - 3.95, 0.0),
        ("plan_02_floor2_res",              ( -3.0,   2.0, 80.0), ( -3.0,   2.0,  0.0), 35.0, 175.0, 80.0 - 6.75, 0.0),
        ("plan_03_floor3_res",              ( -3.0,   2.0, 80.0), ( -3.0,   2.0,  0.0), 35.0, 175.0, 80.0 - 9.55, 0.0),
    ]

    os.makedirs(rev_dir, exist_ok=True)
    for vname, loc, tgt, lens, ortho_s, clip_s, exp in views:
        if only_list and vname not in only_list:
            continue
        is_int = vname.startswith("int_")
        is_plan = vname.startswith("plan_")
        gnd.hide_render = is_int or is_plan
        if scene.world and scene.world.node_tree:
            for n in scene.world.node_tree.nodes:
                if n.type == "BACKGROUND":
                    n.inputs["Strength"].default_value = 0.08 if is_int else 0.16
                elif n.type == "TEX_SKY":
                    if "north" in vname or "nw_" in vname:
                        n.sun_rotation = math.radians(150.0); n.sun_elevation = math.radians(38.0)
                    elif "east" in vname:
                        n.sun_rotation = math.radians(65.0); n.sun_elevation = math.radians(38.0)
                    elif "west" in vname:
                        n.sun_rotation = math.radians(-105.0); n.sun_elevation = math.radians(38.0)
                    else:
                        n.sun_rotation = math.radians(-25.0); n.sun_elevation = math.radians(38.0)
        scene.view_settings.exposure = exp
        cam = setup_camera(scene, f"Cam_{vname}", loc, tgt, lens=lens, ortho_scale=ortho_s)
        if clip_s is not None:
            cam.data.clip_start = clip_s
        scene.render.filepath = os.path.join(rev_dir, f"{vname}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print(f"RENDERED: {vname}.png")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="revision_r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--res", default="960x640")
    args = ap.parse_args(argv)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    rev_dir = os.path.join(OUT_ROOT, args.rev)
    if args.audit_only:
        run_strict_audit(rev_dir)
        return
    only_list = [x.strip() for x in args.only.split(",") if x.strip()]
    w, h = [int(x) for x in args.res.lower().split("x")]
    render_views(rev_dir, only_list, args.samples, w, h)


if __name__ == "__main__":
    main()
