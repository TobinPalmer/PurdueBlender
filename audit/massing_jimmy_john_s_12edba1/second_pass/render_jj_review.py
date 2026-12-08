"""
Reopened Independent-Grade Audit & Cycles Review Renderer for:
  Rank 141: Jimmy John's Gourmet Sandwiches (311 W. State St., Store #9006)
  Stable Asset ID: massing_jimmy_john_s_12edba1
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

BLDG_ID = "massing_jimmy_john_s_12edba1"
ASSET_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{BLDG_ID}.blend"))
OUT_ROOT = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass"))

CX = 449.5501
CY = -401.1609
THETA = math.radians(-10.3147)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def to_world(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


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
            if p.area < 0.0025:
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
    CELL = 1.5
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
                if ov_area >= 0.003:
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "sep_mm": round(sep * 1000.0, 2), "area_m2": round(ov_area, 4),
                        "world_ctr": [round(ctra.x, 3), round(ctra.y, 3), round(ctra.z, 3)],
                    }
                    (sat_diff if ma != mb else sat_same).append(rec)

    # Blocked exterior glazing audit
    bvh_verts, bvh_tris, glass_polys = [], [], []
    v_off = 0
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        if obj.name == "JJ_Exterior_Glazing_Frames":
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else ""
                if "Glass" in mname and p.area > 0.04:
                    vw = [mw @ me.vertices[vi].co for vi in p.vertices]
                    n = (mw.to_3x3() @ p.normal).normalized()
                    glass_polys.append((sum(vw, Vector((0, 0, 0))) / len(vw), n, p.area))
        if obj.name in ("JJ_Exterior_Walls", "JJ_Interior_Partitions_Beams", "JJ_Interior_Floors_Ceilings"):
            for v in me.vertices:
                bvh_verts.append(mw @ v.co)
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else ""
                if "Glass" in mname:
                    continue
                vs = list(p.vertices)
                for k in range(1, len(vs) - 1):
                    bvh_tris.append((v_off + vs[0], v_off + vs[k], v_off + vs[k + 1]))
            v_off += len(me.vertices)

    bvh = BVHTree.FromPolygons(bvh_verts, bvh_tris) if bvh_tris else None
    blocked_glazing = []
    for ctr, n, area in glass_polys:
        if bvh is None:
            continue
        hit_p = bvh.ray_cast(ctr + n * 0.02, n, 0.28)
        hit_m = bvh.ray_cast(ctr - n * 0.02, -n, 0.28)
        if hit_p[0] is not None and hit_m[0] is not None:
            blocked_glazing.append([round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)])

    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    sha = hashlib.sha256(open(ASSET_PATH, "rb").read()).hexdigest()
    report = {
        "building_id": BLDG_ID,
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "meshes": len(meshes),
        "lights": len(lights),
        "stray_objects": stray,
        "cameras_in_saved_file": cameras,
        "fonts_in_saved_file": fonts,
        "bad_visible_lights": len(bad_lights),
        "packed_images": packed,
        "unpacked_external_images": unpacked,
        "linked_libraries": linked_libs,
        "bounds_world_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_polygon_diff_count": len(sat_diff),
        "sat_polygon_same_count": len(sat_same),
        "sat_diff_samples": sat_diff[:20],
        "sat_same_samples": sat_same[:20],
        "exterior_glass_faces_checked": len(glass_polys),
        "blocked_exterior_glazing": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:15],
    }
    os.makedirs(rev_dir, exist_ok=True)
    with open(os.path.join(rev_dir, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: v for k, v in report.items() if "samples" not in k}, indent=2))
    if sat_diff:
        print("SAT DIFF SAMPLES:", json.dumps(sat_diff[:10], indent=2))
    if sat_same:
        print("SAT SAME SAMPLES:", json.dumps(sat_same[:10], indent=2))
    return report


def setup_camera(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam_data = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.06
    cam_data.clip_end = 250.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    loc = to_world(*loc_uvz)
    tgt = to_world(*tgt_uvz)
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

    # Temporary asphalt/concrete commercial site ground plane (never saved to .blend!)
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(CX, CY, -0.02))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("_Temp_Review_Pavement")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    views = [
        # 10 Exterior Views (matching every GSV angle + closeup + aerial!)
        ("ext_01_north_front_state_st",    (  0.0,  23.5,  2.2), ( 0.0,  8.5,  2.3), 28.0, None, None, 0.0),
        ("ext_02_north_closeup_storefront",(  2.5,  16.8,  1.8), ( 0.0,  8.5,  2.2), 28.0, None, None, 0.0),
        ("ext_03_nw_oblique_pylon_west",   (-17.5,  20.5,  2.8), (-2.0,  2.5,  2.3), 26.0, None, None, 0.0),
        ("ext_04_ne_oblique_patio",        ( 16.5,  19.5,  2.8), ( 1.0,  2.0,  2.2), 26.0, None, None, 0.0),
        ("ext_05_west_driveway_facade",    (-24.5,   0.0,  2.4), (-6.0,  0.0,  2.2), 28.0, None, None, 0.0),
        ("ext_06_sw_oblique_rear",         (-19.5, -20.5,  2.8), (-1.0, -3.5,  2.1), 26.0, None, None, 0.0),
        ("ext_07_south_rear_service",      (  0.0, -24.0,  2.4), ( 0.0, -9.0,  2.2), 28.0, None, None, 0.0),
        ("ext_08_se_oblique_rear",         ( 18.5, -19.5,  2.8), ( 1.0, -3.0,  2.2), 26.0, None, None, 0.0),
        ("ext_09_east_side_facade",        ( 24.5,   0.0,  2.4), ( 6.0,  0.0,  2.2), 28.0, None, None, 0.0),
        ("ext_10_aerial_roof_ortho",       (  0.0,   0.4, 32.0), ( 0.0,  0.4,  0.0), 35.0, 34.0, None, 0.0),

        # 9 Native-Lit Interior Views (covering EVERY space!)
        ("int_01_dining_hero_counter",     (-3.60,   7.45,  1.85), ( 2.20,  0.20,  1.65), 22.0, None, None, 0.25),
        ("int_02_dining_vault_front",      ( 2.80,   1.65,  1.85), (-2.20,  7.90,  2.10), 21.0, None, None, 0.25),
        ("int_03_dining_booths_signs",     (-2.40,   4.80,  1.75), ( 5.60,  4.40,  1.55), 22.0, None, None, 0.25),
        ("int_04_west_barstools_bev",      ( 0.80,   6.40,  1.75), (-5.20,  2.40,  1.45), 22.0, None, None, 0.25),
        ("int_05_order_counter_makeline",  (-1.80,   3.20,  1.75), ( 2.60, -0.35,  1.60), 22.0, None, None, 0.25),
        ("int_06_bread_ovens_backline",    (-0.40,  -1.10,  1.65), ( 2.40, -2.85,  1.35), 22.0, None, None, 0.25),
        ("int_07_ada_restroom_womens",     (-3.00,  -1.75,  1.55), (-5.45, -0.65,  1.25), 18.0, None, None, 0.30),
        ("int_08_boh_prep_slicer_sink",    (-3.20,  -7.80,  1.75), ( 4.40, -5.20,  1.35), 22.0, None, None, 0.25),
        ("int_09_boh_dispatch_racks",      ( 2.40,  -4.60,  1.75), (-4.80, -7.20,  1.25), 22.0, None, None, 0.25),

        # 1 Orthographic Floor-Plan Cutaway
        ("plan_01_floor1_cutaway",         (  0.0,  -0.35, 22.0), ( 0.0, -0.35,  0.0), 35.0, 30.0, 22.0 - 2.55, 0.30),
    ]

    os.makedirs(rev_dir, exist_ok=True)
    for vname, loc, tgt, lens, ortho_s, clip_s, exp in views:
        if only_list and vname not in only_list:
            continue
        is_int = vname.startswith("int_")
        gnd.hide_render = is_int or vname.startswith("plan_")
        if scene.world and scene.world.node_tree:
            for n in scene.world.node_tree.nodes:
                if n.type == "BACKGROUND":
                    n.inputs["Strength"].default_value = 0.08 if is_int else 0.16
                elif n.type == "TEX_SKY":
                    if is_int:
                        n.sun_rotation = math.radians(150.0); n.sun_elevation = math.radians(38.0)
                    elif "north" in vname or "nw_" in vname or "ne_" in vname:
                        n.sun_rotation = math.radians(150.0); n.sun_elevation = math.radians(38.0)
                    elif "south" in vname or "sw_" in vname or "se_" in vname:
                        n.sun_rotation = math.radians(-25.0); n.sun_elevation = math.radians(38.0)
                    elif "west" in vname:
                        n.sun_rotation = math.radians(-105.0); n.sun_elevation = math.radians(38.0)
                    else:
                        n.sun_rotation = math.radians(75.0); n.sun_elevation = math.radians(44.0)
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
