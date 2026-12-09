"""Strict Fresh-Open Technical Auditor (manifest contract, 2D-clipped SAT inter/intra,
blocked glazing, packed images, invisible lights) + 24-View Cycles CPU Renderer
for Rank 183: West Lafayette Junior-Senior High School (WLJSHS).
"""

import argparse
import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_west_lafayette_junior_senior_high_school_fa45bd1"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", "..", ".."))
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")


def _clip_poly_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    for i in range(len(clip_poly)):
        if not out:
            return []
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
        inp = out
        out = []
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
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(0.5 * a)


def _check_sat_and_glazing(mesh_objs):
    """Strict coplanar-face 2D-clipped SAT overlap test (inter & intra) + blocked glazing raycast."""
    polys = []
    glass_panes = []
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        is_ext_glass = ("Exterior_Glazing" in obj.name)
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            nrm = (mw.to_3x3() @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = nrm.dot(pts[0])
            xs = [v.x for v in pts]
            ys = [v.y for v in pts]
            zs = [v.z for v in pts]
            polys.append((obj.name, p.index, pts, nrm, d, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), c))
            if is_ext_glass and p.area > 0.05:
                glass_panes.append((obj.name, p.index, c, nrm))

    # Spatial grid bucketing (2 m cells) to audit coplanar overlaps fast across large school
    buckets = {}
    for idx, rec in enumerate(polys):
        _, _, _, nrm, d, bb, _ = rec
        # Quantize normal orientation + plane offset (ignoring sign)
        qn = (round(nrm.x, 1), round(nrm.y, 1), round(nrm.z, 1))
        if qn < (-qn[0], -qn[1], -qn[2]):
            qn = (-qn[0], -qn[1], -qn[2])
            qd = round(-d / 0.02)
        else:
            qd = round(d / 0.02)
        for off in (-1, 0, 1):
            key = (qn, qd + off)
            buckets.setdefault(key, []).append(idx)

    seen = set()
    sat_inter, sat_intra = [], []
    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        for a_i in range(len(idxs)):
            ia = idxs[a_i]
            oa, pia, pts_a, na, da, bba, _ = polys[ia]
            for b_i in range(a_i + 1, len(idxs)):
                ib = idxs[b_i]
                pair = (min(ia, ib), max(ia, ib))
                if pair in seen:
                    continue
                ob, pib, pts_b, nb, db, bbb, _ = polys[ib]
                if bba[1] < bbb[0] - 0.01 or bbb[1] < bba[0] - 0.01:
                    continue
                if bba[3] < bbb[2] - 0.01 or bbb[3] < bba[2] - 0.01:
                    continue
                if bba[5] < bbb[4] - 0.01 or bbb[5] < bba[4] - 0.01:
                    continue
                dot_n = abs(na.dot(nb))
                if dot_n < 0.996:
                    continue
                dist = abs(na.dot(pts_b[0] - pts_a[0]))
                if dist > 0.010:
                    continue
                seen.add(pair)
                # Project both polygons onto 2D plane of A
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                ax1 = na.cross(ref).normalized()
                ax2 = na.cross(ax1).normalized()
                p2a = [((v - pts_a[0]).dot(ax1), (v - pts_a[0]).dot(ax2)) for v in pts_a]
                p2b = [((v - pts_a[0]).dot(ax1), (v - pts_a[0]).dot(ax2)) for v in pts_b]
                if _poly_area_2d(p2a) < 1e-4 or _poly_area_2d(p2b) < 1e-4:
                    continue
                # Ensure CCW 2D winding for Sutherland-Hodgman
                def ccw(poly):
                    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
                    return poly if s > 0 else list(reversed(poly))

                inter = _clip_poly_2d(ccw(p2a), ccw(p2b))
                area = _poly_area_2d(inter)
                if area > 0.002:
                    info = {"a": f"{oa}[{pia}]", "b": f"{ob}[{pib}]", "area": round(area, 4), "dist_mm": round(dist * 1000, 2)}
                    if oa == ob:
                        sat_intra.append(info)
                    else:
                        sat_inter.append(info)

    # Blocked exterior glazing raycast check (test 25 cm inward & outward along normal against non-glass meshes)
    bvhs = []
    for obj in mesh_objs:
        if "Glazing" in obj.name:
            continue
        bvhs.append((obj.name, BVHTree.FromObject(obj, deps)))
    blocked = []
    for gname, gidx, gc, gn in glass_panes:
        for d_sgn, lbl in [(1.0, "out"), (-1.0, "in")]:
            orig = gc + gn * (0.04 * d_sgn)
            direction = gn * d_sgn
            for oname, bvh in bvhs:
                hit, _, _, dist = bvh.ray_cast(orig, direction, 0.28)
                if hit is not None:
                    blocked.append({"pane": f"{gname}[{gidx}]", "dir": lbl, "hit_obj": oname, "dist_m": round(dist, 3)})
                    break
    return sat_inter, sat_intra, len(glass_panes), blocked


def run_fresh_open_audit(rev_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    mtime = os.path.getmtime(BLEND_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    objs = list(col.objects) if col else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    unpacked = [im.name for im in bpy.data.images if not im.packed_file]

    xs, ys, zs = [], [], []
    tot_v, tot_p = 0, 0
    for o in meshes:
        tot_v += len(o.data.vertices)
        tot_p += len(o.data.polygons)
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)

    sat_inter, sat_intra, n_glass, blocked = _check_sat_and_glazing(meshes)
    checks = {
        "scene_match": (scene.name == SCENE_NAME),
        "collection_match": (col is not None and len(bpy.data.objects) == len(objs)),
        "root_match": (root is not None and tuple(round(c, 4) for c in root.location) == (0.0, 0.0, 0.0)),
        "zero_cameras": (len(bpy.data.cameras) == 0),
        "zero_external_libs": (len(bpy.data.libraries) == 0),
        "zero_fonts": (len(bpy.data.fonts) == 0),
        "all_images_packed": (len(bpy.data.images) > 0 and len(unpacked) == 0),
        "zero_bad_visible_lights": (len(bad_lights) == 0 and len(lights) > 0),
        "zero_sat_inter": (len(sat_inter) == 0),
        "zero_sat_intra": (len(sat_intra) == 0),
        "zero_blocked_glazing": (len(blocked) == 0),
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha,
        "blend_mtime": mtime,
        "PASS_ALL": all(checks.values()),
        "checks": checks,
        "counts": {
            "objects": len(objs),
            "meshes": len(meshes),
            "verts": tot_v,
            "polys": tot_p,
            "lights": len(lights),
            "bad_visible_lights": len(bad_lights),
            "images_total": len(bpy.data.images),
            "images_packed": len(bpy.data.images) - len(unpacked),
            "ext_glass_panes": n_glass,
            "blocked_glazing": len(blocked),
            "sat_inter_count": len(sat_inter),
            "sat_intra_count": len(sat_intra),
        },
        "bounds_world": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_inter_samples": sat_inter[:10],
        "sat_intra_samples": sat_intra[:10],
        "blocked_glazing_samples": blocked[:10],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked,
    }
    os.makedirs(rev_dir, exist_ok=True)
    with open(os.path.join(rev_dir, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(
        f"[AUDIT] PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]} | SAT={len(sat_inter)}/{len(sat_intra)} "
        f"| BlockedGlass={len(blocked)}/{n_glass} | BadLights={len(bad_lights)}/{len(lights)} "
        f"| PackedImg={report['counts']['images_packed']}/{report['counts']['images_total']}"
    )
    if not report["PASS_ALL"]:
        print("[AUDIT] FAIL DETAILS:", json.dumps({k: v for k, v in checks.items() if not v}))
        if sat_inter:
            print("  SAT INTER:", sat_inter[:5])
        if sat_intra:
            print("  SAT INTRA:", sat_intra[:5])
        if blocked:
            print("  BLOCKED:", blocked[:5])
    return report


def setup_render_world(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 44
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("WL_Render_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(125.0)  # Bright SE/East sun illuminating Grant St & South wings!
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Large seamless 4500 m grass ground plane + Grant St asphalt road + South parking lot (render-only!)
    bpy.ops.mesh.primitive_plane_add(size=4500.0, location=(155.0, 962.0, -0.02))
    g = bpy.context.object
    g.name = "Audit_Ground"
    mg = bpy.data.materials.new("Audit_Grass")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.19, 0.30, 0.13, 1.0)
    mg.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    g.data.materials.append(mg)

    # Grant St (East) + Leslie Ave (North) + South Parking Lot asphalt pads
    mr = bpy.data.materials.new("Audit_Road")
    mr.use_nodes = True
    mr.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.17, 0.18, 0.19, 1.0)
    mr.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    for name, loc, sx, sy in [
        ("Audit_GrantSt", (244.0, 965.0, -0.005), 14.0, 320.0),
        ("Audit_LeslieAve", (142.0, 1046.0, -0.004), 190.0, 18.0),
        ("Audit_SouthLot", (155.0, 880.0, -0.004), 160.0, 26.0),
    ]:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
        rd = bpy.context.object
        rd.name = name
        rd.scale = (sx, sy, 1.0)
        rd.data.materials.append(mr)


def get_camera_specs():
    """24 museum review views (10 exterior + 12 showcase interiors + 2 floorplan cutaways)."""
    return [
        # --- EXTERIOR (10 views) ---
        ("ext_01_ne_james_guy_photo_match", (252.0, 1044.0, 3.8), (212.0, 1004.0, 5.2), 26, "EXT", 1280, 720),
        ("ext_02_east_grant_main_match",    (266.0, 986.0, 3.0),  (222.0, 982.0, 5.2),  28, "EXT", 1280, 720),
        ("ext_03_north_james_guy_tower",    (194.0, 1054.0, 2.8), (189.0, 1028.0, 5.4), 28, "EXT", 1280, 720),
        ("ext_04_nw_leslie_loading_bay",    (112.0, 1052.0, 3.5), (132.0, 1022.0, 5.0), 28, "EXT", 1280, 720),
        ("ext_05_sw_aquatic_center_hero",   (52.0, 868.0, 6.5),   (104.0, 922.0, 5.2),  28, "EXT", 1280, 720),
        ("ext_06_south_athletic_door12",    (160.0, 845.0, 4.5),  (160.0, 906.0, 5.2),  24, "EXT", 1280, 720),
        ("ext_07_se_varsity_gym_colonnade", (264.0, 882.0, 7.5),  (208.0, 938.0, 5.2),  28, "EXT", 1280, 720),
        ("ext_08_east_canopy_marquee",      (246.0, 1008.0, 2.2), (226.0, 999.0, 2.8),  32, "EXT", 1280, 720),
        ("ext_09_west_elevation_full",      (36.0, 962.0, 8.0),   (90.0, 962.0, 5.0),   24, "EXT", 1280, 720),
        ("ext_10_aerial_roof_hvac",         (298.0, 824.0, 128.0),(155.0, 962.0, 4.0),  34, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views) ---
        ("int_01_learning_stair_atrium",    (218.0, 1004.5, 1.9), (213.2, 1018.5, 3.6), 20, "INT", 1280, 720),
        ("int_02_library_media_center",     (187.0, 1005.2, 1.8), (201.0, 1018.5, 1.6), 22, "INT", 1280, 720),
        ("int_03_main_lobby_trophy_cases",  (219.0, 996.0, 1.7),  (204.0, 983.5, 1.5),  22, "INT", 1280, 720),
        ("int_04_stem_physics_classroom",   (183.5, 1006.5, 1.7), (164.0, 1015.0, 1.5), 20, "INT", 1280, 720),
        ("int_05_locker_corridor_spine",    (190.5, 950.0, 1.65), (190.5, 994.0, 1.6),  24, "INT", 1280, 720),
        ("int_06_ada_student_restroom",     (145.1, 984.4, 1.52), (152.6, 981.6, 1.05), 17, "INT", 1280, 720),
        ("int_07_aquatic_center_natatorium",(113.0, 902.0, 4.3),  (95.0, 932.0, 2.2),   20, "INT", 1280, 720),
        ("int_08_aquatic_deck_lanes",       (108.5, 898.5, 1.7),  (96.0, 926.0, 1.4),   22, "INT", 1280, 720),
        ("int_09_kelly_auditorium_stage",   (174.0, 961.0, 4.6),  (124.0, 961.0, 2.2),  20, "INT", 1280, 720),
        ("int_10_pac_slate_lobby",          (184.4, 951.2, 1.62), (179.0, 959.5, 1.65), 20, "INT", 1280, 720),
        ("int_11_dining_commons_cafeteria", (171.5, 908.5, 2.0),  (171.5, 938.0, 2.2),  20, "INT", 1280, 720),
        ("int_12_varsity_red_devils_gym",   (197.2, 947.5, 3.6),  (208.2, 910.0, 3.4),  20, "INT", 1280, 720),
        # --- FLOORPLAN CUTAWAYS (2 views) ---
        ("plan_01_campus_l1_cutaway",       (155.0, 962.0, 180.0),(155.0, 962.0, 0.5), 165, "PLAN", 1200, 1200),
        ("plan_02_east_academic_zoom",      (192.0, 995.0, 80.0), (192.0, 995.0, 0.5),  68, "PLAN", 1200, 1200),
    ]


def render_views(rev_dir, shard_idx, shard_total):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_render_world(scene)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_data.clip_start = 0.08
    cam_data.clip_end = 6000.0
    cam = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Prepare cutaway visibility toggling (hide roofs, ceilings & L2 upper floors only for L1 PLAN shots!)
    ceil_obj = bpy.data.objects.get("WLJSHS_Interior_Ceilings")
    roof_obj = bpy.data.objects.get("WLJSHS_Exterior_Roofs")
    l2_obj = bpy.data.objects.get("WLJSHS_Upper_Floors_L2")

    specs = get_camera_specs()
    my_specs = [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]
    for name, loc, tgt, lens, mode, rx, ry in my_specs:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        if mode == "PLAN":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = float(lens)
            if ceil_obj:
                ceil_obj.hide_render = True
            if roof_obj:
                roof_obj.hide_render = True
            if l2_obj:
                l2_obj.hide_render = True
            # True horizontal section cut at Z = 3.72 m (keeps Learning Stair landing bright, zero L2 shadows!)
            cam_data.clip_start = float(loc[2]) - 3.72
        else:
            cam_data.type = "PERSP"
            cam_data.lens = float(lens)
            cam_data.clip_start = 0.08
            if ceil_obj:
                ceil_obj.hide_render = False
            if roof_obj:
                roof_obj.hide_render = False
            if l2_obj:
                l2_obj.hide_render = False

        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        out_path = os.path.join(rev_dir, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] Saved {out_path}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--shard", default="0/1")
    args = ap.parse_args(argv)
    rev_dir = os.path.join(THIS_DIR, args.rev)
    os.makedirs(rev_dir, exist_ok=True)
    if args.audit_only:
        run_fresh_open_audit(rev_dir)
    else:
        si, st = [int(x) for x in args.shard.split("/")]
        render_views(rev_dir, si, st)


if __name__ == "__main__":
    main()
