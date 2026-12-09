"""Strict Fresh-Open Technical Auditor (manifest contract, 2D-clipped SAT inter/intra,
bidirectional blocked exterior glazing, packed RGBA images, invisible Cycles lights)
+ 24-View Museum Cycles CPU Renderer for Rank 197:
Niswonger Aviation Technology Building (`niswonger_aviation_tech`, NISW).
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

ASSET_ID = "niswonger_aviation_tech"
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
        inp, out = out, []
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
    return abs(0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def _check_sat_and_glazing(mesh_objs):
    """Strict 2D-clipped coplanar SAT test (inter & intra) + bidirectional glazing raycast."""
    polys, glass_panes = [], []
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        me, mw = obj.data, obj.matrix_world
        is_ext_glass = ("Exterior_Glazing" in obj.name)
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            pts = [mw @ me.vertices[vi].co for vi in p.vertices]
            nrm = (mw.to_3x3() @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = nrm.dot(pts[0])
            xs, ys, zs = [v.x for v in pts], [v.y for v in pts], [v.z for v in pts]
            polys.append((obj.name, p.index, pts, nrm, d, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), c))
            if is_ext_glass and p.area > 0.05:
                glass_panes.append((obj.name, p.index, c, nrm))

    buckets = {}
    for idx, rec in enumerate(polys):
        _, _, _, nrm, d, _, _ = rec
        qn = (round(nrm.x, 1), round(nrm.y, 1), round(nrm.z, 1))
        if qn < (-qn[0], -qn[1], -qn[2]):
            qn, qd = (-qn[0], -qn[1], -qn[2]), round(-d / 0.02)
        else:
            qd = round(d / 0.02)
        for off in (-1, 0, 1):
            buckets.setdefault((qn, qd + off), []).append(idx)

    seen, sat_inter, sat_intra = set(), [], []
    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        for a_i in range(len(idxs)):
            ia = idxs[a_i]
            oa, pia, pts_a, na, _, bba, _ = polys[ia]
            for b_i in range(a_i + 1, len(idxs)):
                ib = idxs[b_i]
                pair = (min(ia, ib), max(ia, ib))
                if pair in seen:
                    continue
                ob, pib, pts_b, nb, _, bbb, _ = polys[ib]
                if (bba[1] < bbb[0] - 0.01 or bbb[1] < bba[0] - 0.01 or
                        bba[3] < bbb[2] - 0.01 or bbb[3] < bba[2] - 0.01 or
                        bba[5] < bbb[4] - 0.01 or bbb[5] < bba[4] - 0.01):
                    continue
                if abs(na.dot(nb)) < 0.996 or abs(na.dot(pts_b[0] - pts_a[0])) > 0.010:
                    continue
                seen.add(pair)
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                ax1 = na.cross(ref).normalized()
                ax2 = na.cross(ax1).normalized()
                p2a = [((v - pts_a[0]).dot(ax1), (v - pts_a[0]).dot(ax2)) for v in pts_a]
                p2b = [((v - pts_a[0]).dot(ax1), (v - pts_a[0]).dot(ax2)) for v in pts_b]
                if _poly_area_2d(p2a) < 1e-4 or _poly_area_2d(p2b) < 1e-4:
                    continue

                def ccw(poly):
                    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
                    return poly if s > 0 else list(reversed(poly))

                area = _poly_area_2d(_clip_poly_2d(ccw(p2a), ccw(p2b)))
                if area > 0.002:
                    info = {"a": f"{oa}[{pia}]", "b": f"{ob}[{pib}]", "area": round(area, 4),
                            "dist_mm": round(abs(na.dot(pts_b[0] - pts_a[0])) * 1000, 2)}
                    (sat_intra if oa == ob else sat_inter).append(info)

    bvhs = [(o.name, BVHTree.FromObject(o, deps)) for o in mesh_objs if "Glazing" not in o.name]
    blocked = []
    for gname, gidx, gc, gn in glass_panes:
        for d_sgn, lbl in [(1.0, "out"), (-1.0, "in")]:
            orig = gc + gn * (0.04 * d_sgn)
            for oname, bvh in bvhs:
                hit, _, _, dist = bvh.ray_cast(orig, gn * d_sgn, 0.28)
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

    objs = list(col.all_objects) if col else []
    mesh_objs = [o for o in objs if o.type == "MESH"]
    light_objs = [o for o in objs if o.type == "LIGHT"]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]

    bad_lights = [l.name for l in light_objs if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    unpacked = [im.name for im in bpy.data.images if not im.packed_file and im.source == "FILE"]
    verts = sum(len(o.data.vertices) for o in mesh_objs)
    polys = sum(len(o.data.polygons) for o in mesh_objs)

    bb_pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bounds = {
        "x": [round(min(v.x for v in bb_pts), 4), round(max(v.x for v in bb_pts), 4)],
        "y": [round(min(v.y for v in bb_pts), 4), round(max(v.y for v in bb_pts), 4)],
        "z": [round(min(v.z for v in bb_pts), 4), round(max(v.z for v in bb_pts), 4)],
    }

    sat_inter, sat_intra, n_glass, blocked = _check_sat_and_glazing(mesh_objs)
    checks = {
        "scene_match": (scene.name == SCENE_NAME),
        "collection_match": (col is not None),
        "root_match": (root is not None and root.location.length < 1e-4),
        "zero_cameras": (len(cams) == 0),
        "zero_external_libs": (len(bpy.data.libraries) == 0),
        "zero_fonts": (len(bpy.data.fonts) == 0),
        "all_images_packed": (len(unpacked) == 0 and len(bpy.data.images) > 0),
        "zero_bad_visible_lights": (len(bad_lights) == 0),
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
            "objects": len(objs), "meshes": len(mesh_objs), "verts": verts, "polys": polys,
            "lights": len(light_objs), "bad_visible_lights": len(bad_lights),
            "images_total": len(bpy.data.images),
            "images_packed": sum(1 for im in bpy.data.images if im.packed_file),
            "ext_glass_panes": n_glass, "blocked_glazing": len(blocked),
            "sat_inter_count": len(sat_inter), "sat_intra_count": len(sat_intra),
        },
        "bounds_local": bounds,
        "sat_inter_samples": sat_inter[:15],
        "sat_intra_samples": sat_intra[:15],
        "blocked_glazing_samples": blocked[:15],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked,
    }
    out_json = os.path.join(rev_dir, "fresh_open_check.json")
    open(out_json, "w", encoding="utf-8").write(json.dumps(report, indent=2))
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]} | SAT={len(sat_inter)}/{len(sat_intra)} | "
          f"BlockedGlass={len(blocked)}/{n_glass} | BadLights={len(bad_lights)}/{len(light_objs)} | "
          f"PackedImg={report['counts']['images_packed']}/{report['counts']['images_total']}")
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
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("NISW_Render_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(235.0)  # Bright afternoon SW/West sun illuminating West entrance & South tarmac!
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Seamless airport turf + South/West concrete aircraft ramp tarmac + North Aviation Dr asphalt (render-only!)
    bpy.ops.mesh.primitive_plane_add(size=4500.0, location=(0.0, 0.0, -0.025))
    g = bpy.context.object
    mg = bpy.data.materials.new("Audit_Airport_Grass")
    mg.use_nodes = True
    mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.31, 0.13, 1.0)
    mg.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    g.data.materials.append(mg)

    mt = bpy.data.materials.new("Audit_Tarmac")
    mt.use_nodes = True
    mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.58, 0.57, 0.54, 1.0)
    mt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88

    mr = bpy.data.materials.new("Audit_Asphalt")
    mr.use_nodes = True
    mr.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.26, 1.0)
    mr.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88

    for name, loc, sx, sy, mat in [
        ("Audit_WestSouth_Ramp", (-35.0, -50.0, -0.016), 240.0, 140.0, mt),
        ("Audit_West_Dropoff",   (-56.0,  28.0, -0.012),  26.0,  58.0, mr),
        ("Audit_Aviation_Dr",    (  0.0,  58.0, -0.008), 320.0,  16.0, mr),
    ]:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
        rd = bpy.context.object
        rd.name = name
        rd.scale = (sx, sy, 1.0)
        rd.data.materials.append(mat)


def get_camera_specs():
    """24 museum review views (10 exterior + 12 showcase interiors + 2 floorplan cutaways)."""
    return [
        # --- EXTERIOR (10 views) ---
        ("ext_01_west_hero_msktd04_match",   (-66.0,  36.0,  2.4), (-34.0,  18.0,  3.6), 28, "EXT", 1280, 720),
        ("ext_02_west_entrance_msktd05",     (-55.0,  16.5,  2.0), (-38.0,  15.0,  3.6), 26, "EXT", 1280, 720),
        ("ext_03_nw_corner_aviation_dr",     (-54.0,  64.0,  5.5), (-18.0,  30.0,  3.6), 28, "EXT", 1280, 720),
        ("ext_04_north_aviation_dr_elev",    ( -8.0,  76.0,  4.2), ( -8.0,  41.0,  3.8), 26, "EXT", 1280, 720),
        ("ext_05_ne_hvac_spine_oblique",     ( 46.0,  66.0, 10.5), (  6.0,  24.0,  4.5), 28, "EXT", 1280, 720),
        ("ext_06_east_elevation_full",       ( 64.0,   6.0,  7.5), ( 18.0,   6.0,  4.0), 24, "EXT", 1280, 720),
        ("ext_07_se_tarmac_control_tower",   ( 42.0, -56.0,  8.0), ( -4.0, -20.0,  4.8), 28, "EXT", 1280, 720),
        ("ext_08_south_1934_tower_match",    (-10.5, -66.0,  4.5), (-10.5, -26.0,  5.0), 26, "EXT", 1280, 720),
        ("ext_09_sw_tarmac_wing_hangar",     (-62.0, -34.0,  6.5), (-22.0,  -4.0,  4.5), 28, "EXT", 1280, 720),
        ("ext_10_aerial_roof_hvac_ortho",    (-10.0,   6.0, 152.0),(-10.0,   6.0,  4.0), 30, "EXT", 1280, 720),
        # --- SHOWCASE INTERIORS (12 views) ---
        ("int_01_atrium_east_msktd06_match", (-34.5,  11.5,  1.8), ( -4.0,   9.6,  2.8), 20, "INT", 1280, 720),
        ("int_02_atrium_west_msktd01_match", ( -2.0,   9.8,  1.8), (-36.0,  13.0,  2.6), 20, "INT", 1280, 720),
        ("int_03_student_cafe_msktd02",      (-34.2,  23.4,  1.7), (-27.0,  29.5,  1.6), 20, "INT", 1280, 720),
        ("int_04_lecture_hall_149_msktd03",  (-11.2,  35.2,  2.8), (-16.2,  23.5,  1.8), 20, "INT", 1280, 720),
        ("int_05_flight_simulator_bay",      (  5.3, -22.0,  1.95),( 10.8, -25.6,  1.55),18, "INT", 1280, 720),
        ("int_06_atc_radar_tower_lab",       (  5.6, -10.2,  1.8), ( 13.5,  -1.5,  1.5), 20, "INT", 1280, 720),
        ("int_07_avionics_uas_lab",          (  5.6,  14.8,  1.8), ( 13.5,  26.5,  1.4), 20, "INT", 1280, 720),
        ("int_08_propulsion_hangar_jet",     (-22.5, -16.5,  2.2), ( -8.5,  -5.5,  1.8), 20, "INT", 1280, 720),
        ("int_09_tower_3f_flight_ops",       (-13.4, -21.2,  8.3), (-10.2, -26.8,  7.7), 20, "INT", 1280, 720),
        ("int_10_satt_advising_suite",       (-32.2,  39.6,  1.7), (-25.0,  35.6,  1.5), 22, "INT", 1280, 720),
        ("int_11_ada_student_restroom",      (  4.8,  39.8,  1.52),( 12.6,  37.2,  1.05),17, "INT", 1280, 720),
        ("int_12_east_connector_corridor",   (  5.4,   9.2,  1.7), ( 17.5,   9.2,  1.6), 22, "INT", 1280, 720),
        # --- FLOORPLAN CUTAWAYS (2 views) ---
        ("plan_01_campus_l1_cutaway",        (-10.0,   6.0, 120.0),(-10.0,   6.0,  0.5), 94, "PLAN", 1200, 1200),
        ("plan_02_east_labs_atrium_zoom",    (  0.0,  10.0,  70.0),(  0.0,  10.0,  0.5), 48, "PLAN", 1200, 1200),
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

    ceil_obj = bpy.data.objects.get("NISW_Interior_Ceilings")
    roof_obj = bpy.data.objects.get("NISW_Exterior_Roofs")
    l2_obj = bpy.data.objects.get("NISW_Upper_Floors_L2")

    specs = get_camera_specs()
    my_specs = [s for idx, s in enumerate(specs) if idx % shard_total == shard_idx]
    for name, loc, tgt, lens, mode, rx, ry in my_specs:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        if mode == "PLAN":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = float(lens)
            for o in (ceil_obj, roof_obj, l2_obj):
                if o:
                    o.hide_render = True
            cam_data.clip_start = float(loc[2]) - 3.35
        else:
            cam_data.type = "PERSP"
            cam_data.lens = float(lens)
            cam_data.clip_start = 0.08
            for o in (ceil_obj, roof_obj, l2_obj):
                if o:
                    o.hide_render = False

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
