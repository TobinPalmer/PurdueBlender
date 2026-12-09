"""
Reopened Independent-Grade Audit & Cycles Review Renderer for:
  Rank 115: Philip E. Nelson Hall of Food Science (NLSN)
  Stable ID: massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b

Checks on reopened .blend:
  1. Native polygon/quad-level 2D-clipped SAT (<= 6.0 mm normal sep, >= 0.003 m2 overlap area)
  2. Exact BVH raycast blocked exterior glazing audit (0 / N blocked)
  3. Native Cycles interior light visibility audit (0 / M bad visible lights)
  4. 100% Portability & Manifest Contract audit (0 external images, 0 linked libs, exact world placement)
  5. 26-view Cycles review render suite (10 exterior, 13 interior, 3 floor-plan cutaways)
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

BLDG_ID = "massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b"
ASSET_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{BLDG_ID}.blend"))
OUT_ROOT = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass"))

CX = -151.997340
CY = -647.596842
THETA = math.radians(-1.3405)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def to_world(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


def clip_poly_2d(subject, clip):
    """Sutherland-Hodgman 2D convex polygon clipping for exact quad-level SAT overlap area."""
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
    # Ensure clip is CCW
    area_c = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if area_c < 0:
        clip = list(reversed(clip))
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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return abs(0.5 * a)


def run_strict_audit(rev_dir):
    coll = bpy.data.collections.get(f"Asset_{BLDG_ID}")
    assert coll is not None, f"Missing collection Asset_{BLDG_ID}"
    meshes = [o for o in coll.objects if o.type == "MESH"]
    lights = [o for o in coll.objects if o.type == "LIGHT"]

    # 1. Portability & Bounds
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None and img.source == "FILE"]
    linked_libs = [lib.filepath for lib in bpy.data.libraries]
    xs, ys, zs = [], [], []
    polys = []  # (obj_name, mat_name, normal, d, verts_w, bbox_min, bbox_max, area)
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

    # 2. Native Polygon/Quad-Level 2D-Clipped SAT (<= 6.0 mm, >= 0.003 m2)
    # Spatial hash by quantized normal direction + plane distance + XY grid
    grid = {}
    CELL = 2.0
    for idx, (oname, mname, n, d, vw, mn, mx, area) in enumerate(polys):
        # Canonicalize normal sign so opposite-facing coplanar pairs also hash together!
        cn = n
        cd = d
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
    sat_diff = []
    sat_same = []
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
                # AABB check with 6mm margin
                if (mxa.x < mnb.x - 0.006 or mxb.x < mna.x - 0.006 or
                    mxa.y < mnb.y - 0.006 or mxb.y < mna.y - 0.006 or
                    mxa.z < mnb.z - 0.006 or mxb.z < mna.z - 0.006):
                    continue
                dot = na.dot(nb)
                # True coplanar Z-fighting occurs between SAME-FACING polygons (dot > +0.996) within <= 6.0 mm
                if dot < 0.996:
                    continue
                ctra = sum(vwa, Vector((0, 0, 0))) / len(vwa)
                ctrb = sum(vwb, Vector((0, 0, 0))) / len(vwb)
                sep = 0.5 * (abs(na.dot(ctrb - ctra)) + abs(nb.dot(ctra - ctrb)))
                if sep > 0.006:
                    continue
                # Project both polygons onto 2D plane basis (tx, ty)
                up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                tx = na.cross(up).normalized()
                ty = na.cross(tx).normalized()
                p2a = [(v.dot(tx), v.dot(ty)) for v in vwa]
                p2b = [(v.dot(tx), v.dot(ty)) for v in vwb]
                clipped = clip_poly_2d(p2a, p2b)
                ov_area = poly_area_2d(clipped)
                if ov_area >= 0.003:
                    ctr = sum(vwa, Vector((0, 0, 0))) / len(vwa)
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "sep_mm": round(sep * 1000.0, 2), "area_m2": round(ov_area, 4),
                        "dot": round(dot, 3),
                        "world_ctr": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                    }
                    if ma != mb:
                        sat_diff.append(rec)
                    else:
                        sat_same.append(rec)

    # 3. Exact BVH Raycast Blocked Exterior Glazing Audit
    # Build BVH of all non-glass opaque masonry/partition geometry
    bvh_verts = []
    bvh_tris = []
    glass_polys = []
    v_off = 0
    for obj in meshes:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        # Collect exterior glass faces separately
        is_glass_mat = [1 if "Glazing" in m or "Glass" in m else 0 for m in mats]
        if obj.name == "NLSN_Exterior_Glazing_Frames":
            for p in me.polygons:
                if p.material_index < len(is_glass_mat) and is_glass_mat[p.material_index]:
                    vw = [mw @ me.vertices[vi].co for vi in p.vertices]
                    n = (mw.to_3x3() @ p.normal).normalized()
                    # Only check outward/inward main glazing faces (area > 0.08 m2)
                    if p.area > 0.08:
                        glass_polys.append((sum(vw, Vector((0, 0, 0))) / len(vw), n, p.area))
        # Add opaque architectural walls & partitions (exclude mullions/frames/glass/furniture) to opaque blocker BVH
        if obj.name in ("NLSN_Exterior_Masonry", "NLSN_Interior_Partitions_Doors", "NLSN_Interior_Slabs_Ceilings"):
            for v in me.vertices:
                bvh_verts.append(mw @ v.co)
            for p in me.polygons:
                mname = mats[p.material_index] if p.material_index < len(mats) else ""
                if "Glazing" in mname or "Glass" in mname:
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
        # Cast ray from glass center 0.35m in BOTH normal directions — if BOTH directions hit opaque wall within 0.32m, it's blocked!
        hit_p = bvh.ray_cast(ctr + n * 0.02, n, 0.30)
        hit_m = bvh.ray_cast(ctr - n * 0.02, -n, 0.30)
        if hit_p[0] is not None and hit_m[0] is not None:
            blocked_glazing.append([round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)])

    # 4. Native Light Visibility Audit
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]

    sha = hashlib.sha256(open(ASSET_PATH, "rb").read()).hexdigest()
    report = {
        "building_id": BLDG_ID,
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "meshes": len(meshes),
        "lights": len(lights),
        "bad_visible_lights": len(bad_lights),
        "bad_light_names": bad_lights,
        "unpacked_external_images": unpacked,
        "linked_libraries": linked_libs,
        "bounds_world_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_polygon_diff_count": len(sat_diff),
        "sat_polygon_same_count": len(sat_same),
        "sat_diff_samples": sat_diff[:25],
        "sat_same_samples": sat_same[:25],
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
    if blocked_glazing:
        print("BLOCKED GLAZING SAMPLES:", blocked_glazing[:10])
    return report


def setup_camera(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam_data = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 400.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    loc = to_world(*loc_uvz)
    tgt = to_world(*tgt_uvz)
    cam_obj.location = loc
    direction = tgt - loc
    if abs(direction.normalized().z) > 0.999:
        # Straight-down ortho aligned to building axes (North = up!)
        cam_obj.rotation_euler = (0.0, 0.0, THETA)
    else:
        rot_quat = direction.to_track_quat("-Z", "Y")
        cam_obj.rotation_euler = rot_quat.to_euler()
    scene.camera = cam_obj
    return cam_obj


def add_cutaway_booleans(z_cut):
    """Temporarily hide geometry above z_cut using clean camera clip_start on ortho top-down camera!"""
    # Using ortho camera positioned at z_cut + 25.0 with clip_start = 25.0 slices EVERY mesh cleanly at exact z_cut without mutating geometry!
    pass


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

    # Complete 26-view review suite (all local (u, v, z) coordinates!)
    views = [
        # 10 Exterior Views
        ("ext_01_north_front",           (0.0,   68.0,  7.5),   (0.0,   31.5,  8.5),  28.0, None, None, None),
        ("ext_02_nw_oblique",            (-54.0, 62.0,  9.0),   (-8.0,  16.0,  8.5),  28.0, None, None, None),
        ("ext_03_ne_oblique",            (54.0,  62.0,  9.0),   (8.0,   16.0,  8.5),  28.0, None, None, None),
        ("ext_04_west_facade",           (-68.0,  2.0,  7.5),   (-27.0,  2.0,  8.0),  26.0, None, None, None),
        ("ext_05_east_facade",           (68.0,   4.0,  7.5),   (26.5,   4.0,  8.0),  26.0, None, None, None),
        ("ext_06_sw_oblique",            (-56.0,-60.0,  9.5),   (-8.0, -14.0,  7.5),  28.0, None, None, None),
        ("ext_07_se_oblique",            (56.0, -56.0,  8.5),   (8.0,  -14.0,  6.8),  28.0, None, None, None),
        ("ext_08_south_facade",          (-1.0, -68.0,  7.5),   (-1.0, -32.0,  7.0),  28.0, None, None, None),
        ("ext_09_north_entrance_closeup",(-12.0, 48.0,  4.2),   (-5.0,  31.5,  5.5),  32.0, None, None, None),
        ("ext_10_roof_aerial_ortho",     (-0.5,   0.0, 85.0),   (-0.5,   0.0,  0.0),  35.0, 92.0, None, None),

        # 13 Interior Perspective Views
        ("int_01_atrium_lobby",          (-2.5,  27.8,  2.2),   (2.5,   17.5,  2.4),  22.0, None, None, 0.35),
        ("int_02_atrium_plaque_stair",   (4.2,   25.5,  2.2),   (-1.5,  17.0,  3.2),  22.0, None, None, 0.35),
        ("int_03_pilot_plant_wide",      (16.5, -16.5,  4.2),   (-10.0,-26.5,  2.4),  22.0, None, None, 0.45),
        ("int_04_pilot_plant_equipment", (-1.5, -17.2,  2.4),   (9.5,  -25.2,  1.8),  24.0, None, None, 0.45),
        ("int_05_skidmore_lab",          (-24.8,  9.5,  2.1),   (-12.5, -5.0,  1.5),  22.0, None, None, 0.35),
        ("int_06_room1215_lecture",      (17.0,   9.6,  3.3),   (17.0, -13.0,  2.0),  22.0, None, None, 0.40),
        ("int_07_room1195_seminar",      (24.2,  22.8,  2.1),   (13.0,  26.5,  1.4),  24.0, None, None, 0.35),
        ("int_08_f2_sensory_lab",        (-23.5,  7.5,  6.7),   (-16.5, -5.5,  5.9),  22.0, None, None, 0.40),
        ("int_09_f2_microbiology_lab",   (-25.2, 22.8,  6.7),   (-14.0, 27.5,  6.0),  22.0, None, None, 0.40),
        ("int_10_f2_gallery_offices",    (10.5,   9.5,  6.7),   (21.5,   1.5,  5.9),  24.0, None, None, 0.35),
        ("int_11_f3_research_commons",   (-5.8,  17.5, 11.4),   (1.5,   27.5, 10.9),  22.0, None, None, 0.40),
        ("int_12_ada_restroom",          (-3.2,  10.3,  1.8),   (-5.4,   4.8,  1.2),  22.0, None, None, 0.35),
        ("int_13_enclosed_stairwell",    (-6.1,  -4.8,  1.8),   (-6.1,   2.8,  3.1),  20.0, None, None, 0.50),

        # 3 Orthographic Floor-Plan Cutaways (full building footprint + clean horizontal slice!)
        ("plan_01_floor1_cutaway",       (-0.5,  -0.5, 29.0),   (-0.5,  -0.5,  0.0),  35.0, 88.0, 29.0 - 3.60, 0.40),
        ("plan_02_floor2_cutaway",       (-0.5,  -0.5, 29.0),   (-0.5,  -0.5,  0.0),  35.0, 88.0, 29.0 - 8.20, 0.40),
        ("plan_03_floor3_cutaway",       (-0.5,  -0.5, 29.0),   (-0.5,  -0.5,  0.0),  35.0, 88.0, 29.0 - 12.85, 0.40),

        # 10 Exact review_r01 Independent Probe Re-Checks (matching verifier-2's exact cameras!)
        ("probe_ext_01_north_pavilion_sign_close", (-10.0,  49.0,  4.8), ( -4.0,  31.5,  6.2), 32.0, None, None, 0.00),
        ("probe_ext_02_east_pavilion_steps_close", ( 48.0,  22.0,  4.0), ( 26.5,  14.5,  5.5), 30.0, None, None, 0.00),
        ("probe_ext_03_se_loading_dock_louver",    ( 44.0, -45.0,  4.2), ( 20.0, -24.0,  5.0), 30.0, None, None, 0.00),
        ("probe_ext_04_west_pavilion_sw_skirt",    (-52.0, -28.0,  4.6), (-26.0,  -8.0,  5.8), 30.0, None, None, 0.00),
        ("probe_int_01_f1_west_hall_nw_lab",       (-23.5,  17.5,  2.1), ( -3.5,  17.5,  2.0), 22.0, None, None, 0.35),
        ("probe_int_02_f1_elevator_south_hall",    (  4.5, -11.5,  2.1), ( -4.0,   4.5,  2.0), 22.0, None, None, 0.40),
        ("probe_int_03_f2_atrium_overlook_gallery",(  5.0,  14.2,  6.7), ( -4.2,  26.5,  5.1), 20.0, None, None, 0.35),
        ("probe_int_04_f2_pilot_obs_corridor",     (  5.2, -10.5,  6.7), ( -5.5, -20.5,  5.6), 22.0, None, None, 0.40),
        ("probe_int_05_f3_west_research_lab",      (-24.2,   8.0, 11.4), (-11.0,  -9.5, 10.6), 22.0, None, None, 0.40),
        ("probe_int_06_f3_east_research_offices",  ( 10.5,   8.0, 11.4), ( 24.5, -10.0, 10.7), 22.0, None, None, 0.40),
    ]

    os.makedirs(rev_dir, exist_ok=True)
    for vname, loc, tgt, lens, ortho_s, clip_s, exp in views:
        if only_list and vname not in only_list:
            continue
        # Adjust sun direction & ambient strength per view (dim ambient sky on interior views so native lights dominate!)
        if scene.world and scene.world.node_tree:
            is_int = vname.startswith("int_") or vname.startswith("probe_int_")
            for n in scene.world.node_tree.nodes:
                if n.type == "BACKGROUND":
                    n.inputs["Strength"].default_value = 0.06 if is_int else 0.16
                elif n.type == "TEX_SKY":
                    if is_int:
                        n.sun_rotation = math.radians(140.0)
                        n.sun_elevation = math.radians(38.0)
                    elif "north" in vname or "nw_" in vname or "ne_" in vname:
                        n.sun_rotation = math.radians(155.0)
                        n.sun_elevation = math.radians(38.0)
                    elif "south" in vname or "sw_" in vname or "se_" in vname:
                        n.sun_rotation = math.radians(-25.0)
                        n.sun_elevation = math.radians(40.0)
                    elif "east" in vname:
                        n.sun_rotation = math.radians(75.0)
                        n.sun_elevation = math.radians(38.0)
                    elif "west" in vname:
                        n.sun_rotation = math.radians(-105.0)
                        n.sun_elevation = math.radians(38.0)
                    else:
                        n.sun_rotation = math.radians(140.0)
                        n.sun_elevation = math.radians(48.0)
        scene.view_settings.exposure = exp if exp is not None else 0.0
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
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--res", default="1280x860")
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
