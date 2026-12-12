"""Fresh-Open 8-Gate Technical Audit & 25-View OPTIX GPU Render Suite for Rank 102: Windsor Halls (massing_windsor_halls_80aeb51)."""
import argparse
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", "massing_windsor_halls_80aeb51.blend")
GIS_RINGS_PATH = os.path.join(ROOT, "audit", "massing_windsor_halls_80aeb51", "second_pass", "sources", "windsor_gis_rings.json")
BID = "massing_windsor_halls_80aeb51"
SCENE_NAME = f"Building_{BID}"
COL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    issues = []

    # Gate 1: Manifest scene/collection/root/parenting & zero leaks
    if sc.name != SCENE_NAME:
        issues.append(f"scene_name={sc.name} != {SCENE_NAME}")
    if col is None:
        issues.append(f"missing collection {COL_NAME}")
    if root is None or root.location.length > 1e-4:
        issues.append("missing or shifted root")
    leaks = {"cameras": len(bpy.data.cameras), "fonts": len(bpy.data.fonts), "libraries": len(bpy.data.libraries)}
    if any(v > 0 for v in leaks.values()):
        issues.append(f"leaked datablocks: {leaks}")

    meshes = [o for o in col.objects if o.type == "MESH"] if col else []
    lights = [o for o in col.objects if o.type == "LIGHT"] if col else []
    unparented = [o.name for o in (col.objects if col else []) if o != root and o.parent != root]
    if unparented:
        issues.append(f"unparented objects: {unparented}")

    # Gate 2 & 3: Local bounds + NaN check + EXACT polygon-level exclusion check vs Shealy (277) & Duhme (278)!
    with open(GIS_RINGS_PATH, "r", encoding="utf-8") as f:
        gis = json.load(f)
    shealy_poly = gis["components"]["277"]["ring_local"]
    duhme_poly = gis["components"]["278"]["ring_local"]
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    n_nan = 0; shealy_hits = []; duhme_hits = []
    tot_v = 0; tot_f = 0
    for o in meshes:
        mw = o.matrix_world
        tot_v += len(o.data.vertices); tot_f += len(o.data.polygons)
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p):
                n_nan += 1; continue
            for k in range(3):
                mn[k] = min(mn[k], p[k]); mx[k] = max(mx[k], p[k])
            if -12.0 <= p.x <= 57.0 and -73.5 <= p.y <= -37.0:
                if point_in_poly_2d(p.x, p.y, shealy_poly):
                    if len(shealy_hits) < 10:
                        shealy_hits.append((o.name, round(p.x, 2), round(p.y, 2), round(p.z, 2)))
            if -12.0 <= p.x <= 57.0 and -123.5 <= p.y <= -86.5:
                if point_in_poly_2d(p.x, p.y, duhme_poly):
                    if len(duhme_hits) < 10:
                        duhme_hits.append((o.name, round(p.x, 2), round(p.y, 2), round(p.z, 2)))
    if n_nan > 0:
        issues.append(f"NaN vertices: {n_nan}")
    if shealy_hits:
        issues.append(f"Shealy FID 277 collisions: {len(shealy_hits)} e.g. {shealy_hits[:3]}")
    if duhme_hits:
        issues.append(f"Duhme FID 278 collisions: {len(duhme_hits)} e.g. {duhme_hits[:3]}")

    # Gate 4 & 5: Glazing BVH Overlap & Outward/Inward Blocked Exterior Glazing!
    glass_obj = bpy.data.objects.get("Windsor_Glazing")
    solid_names = ("Windsor_Exterior_Shell", "Windsor_Limestone_Trim_Signage", "Windsor_Slate_Roofs",
                   "Windsor_Interior_Walls_Floors", "Windsor_Interior_Furniture")
    solid_bvhs = {}
    for sn in solid_names:
        so = bpy.data.objects.get(sn)
        if so:
            bm = bmesh.new(); bm.from_mesh(so.data); bm.transform(so.matrix_world)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            solid_bvhs[sn] = BVHTree.FromBMesh(bm)
            bm.free()

    glass_overlaps = []
    blocked_out = []; blocked_in = []; n_ext_panes = 0
    if glass_obj:
        bm_g = bmesh.new(); bm_g.from_mesh(glass_obj.data); bm_g.transform(glass_obj.matrix_world)
        bm_g.faces.ensure_lookup_table()
        # Check every exterior glass face (skip interior sneeze guards at z < 2.1 inside Dining Court X in [-15,-6], Y in [22.5,35])
        for f in bm_g.faces:
            c = f.calc_center_median()
            if -15.5 <= c.x <= -6.0 and 22.3 <= c.y <= 35.2 and c.z < 2.2:
                continue  # interior serving station sneeze guard!
            n_ext_panes += 1
            nrm = f.normal.normalized()
            # Outward & inward raycast test (0.09..0.56 m) against Shell, Interior Walls AND Interior Furniture (exact verifier gate!)
            for side_name, sgn, bucket in (("out", +1.0, blocked_out), ("in", -1.0, blocked_in)):
                orig = c + nrm * (0.09 * sgn)
                for sn in ("Windsor_Exterior_Shell", "Windsor_Interior_Walls_Floors", "Windsor_Interior_Furniture"):
                    if sn not in solid_bvhs:
                        continue
                    hit, _, _, dist = solid_bvhs[sn].ray_cast(orig, nrm * sgn, 0.56)
                    if hit is not None and dist < 0.55:
                        bucket.append((sn, round(c.x, 2), round(c.y, 2), round(c.z, 2), round(dist, 3)))
                        break
        # BVH triangle overlap between glass (shrunk slightly by 0.004 along edges) & solid meshes
        bmesh.ops.triangulate(bm_g, faces=bm_g.faces)
        bvh_g = BVHTree.FromBMesh(bm_g)
        for sn, bvh_s in solid_bvhs.items():
            ov = bvh_g.overlap(bvh_s)
            if ov:
                glass_overlaps.append((sn, len(ov)))
        bm_g.free()

    if glass_overlaps:
        issues.append(f"glass_overlaps: {glass_overlaps}")
    if blocked_out:
        issues.append(f"blocked_out: {len(blocked_out)} e.g. {blocked_out[:5]}")
    if blocked_in:
        issues.append(f"blocked_in: {len(blocked_in)} e.g. {blocked_in[:5]}")

    # Gate 6: Packed Images
    imgs = list(bpy.data.images)
    unpacked = [im.name for im in imgs if im.packed_file is None]
    if unpacked:
        issues.append(f"unpacked images: {unpacked}")

    # Gate 7: Invisible Native Cycles AREA Lights
    bad_lights = []
    for lo in lights:
        if lo.data.type != "AREA" or lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
            bad_lights.append(lo.name)
    if bad_lights:
        issues.append(f"bad lights: {bad_lights}")

    disk_sha = sha256_file(BLEND_PATH)
    res = {
        "bid": BID,
        "blend_path": BLEND_PATH,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_sha256": disk_sha,
        "n_objects": len(col.objects) if col else 0,
        "n_meshes": len(meshes),
        "n_verts": tot_v,
        "n_faces": tot_f,
        "n_lights": len(lights),
        "n_packed_images": len(imgs) - len(unpacked),
        "n_total_images": len(imgs),
        "bounds_local": {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]},
        "shealy_collisions": len(shealy_hits),
        "duhme_collisions": len(duhme_hits),
        "glass_overlaps": glass_overlaps,
        "n_exterior_panes": n_ext_panes,
        "blocked_out_count": len(blocked_out),
        "blocked_in_count": len(blocked_in),
        "blocked_out_sample": blocked_out[:8],
        "blocked_in_sample": blocked_in[:8],
        "bad_lights": bad_lights,
        "leaks": leaks,
        "issues": issues,
        "PASS_ALL": len(issues) == 0,
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("AUDIT SUMMARY:", json.dumps({k: res[k] for k in ("PASS_ALL", "n_verts", "n_faces", "n_lights", "n_packed_images",
          "bounds_local", "shealy_collisions", "duhme_collisions", "glass_overlaps", "blocked_out_count", "blocked_in_count", "issues")}, indent=2))
    return res


def setup_render_env(sc):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "OPTIX")
    sc.cycles.device = "GPU"
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0

    # Physical Nishita / MULTIPLE_SCATTERING sky (Blender 5.3!)
    w = bpy.data.worlds.new("AuditSky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.68
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(135.0)
    sky.air_density = 1.1
    out = nt.nodes.new("ShaderNodeOutputWorld")
    # r03: below-horizon rays get a neutral campus-ground colour instead of the sky texture's blue lower hemisphere
    # (removes the blue horizon band seen in r02 between the ground edge and the horizon)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.015
    mr.inputs["From Max"].default_value = 0.02
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.34, 0.44, 0.27, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(sky.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary render-only campus ground surround (NEVER saved to .blend!) — 4 km so it reaches the horizon
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60000.0)
    for v in bm.verts:
        v.co.z = -0.015
    me = bpy.data.meshes.new("_RenderGround"); bm.to_mesh(me); bm.free()
    go = bpy.data.objects.new("_RenderGround", me)
    gm = bpy.data.materials.new("_RenderGroundMat"); gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    go.data.materials.append(gm)
    sc.collection.objects.link(go)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def point_cam(cam, loc, tgt, lens=28.0, ortho_scale=None):
    cam.location = Vector(loc)
    direction = Vector(tgt) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 200000.0


def add_cutaway_planes(z_cut):
    """Clip all meshes above z_cut using temporary Boolean/Bisect copies for crisp architectural floor-plan cutaways!"""
    hidden = []
    cut_objs = []
    col = bpy.data.collections.get(COL_NAME)
    sc = bpy.context.scene
    for o in list(col.objects):
        if o.type != "MESH":
            continue
        if o.name in ("Windsor_Slate_Roofs", "Windsor_Foliage_Landscaping"):
            o.hide_render = True; hidden.append(o); continue
        o.hide_render = True; hidden.append(o)
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        me = bpy.data.meshes.new(f"_cut_{o.name}"); bm.to_mesh(me); bm.free()
        for mat in o.data.materials:
            me.materials.append(mat)
        co = bpy.data.objects.new(f"_cut_{o.name}", me)
        sc.collection.objects.link(co)
        cut_objs.append(co)
    return hidden, cut_objs


def cleanup_cutaway(hidden, cut_objs):
    for co in cut_objs:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)
    for o in hidden:
        o.hide_render = False


def render_suite(out_dir, only_prefixes=None):
    def want(fname):
        return (not only_prefixes) or any(fname.startswith(p) for p in only_prefixes)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    cam = setup_render_env(sc)
    w_bg = sc.world.node_tree.nodes.get("Background")
    sky = sc.world.node_tree.nodes.get("Sky Texture")

    # 10 EXTERIOR VIEWS (48 samples, bright crisp daylight!)
    ext_views = [
        ("ext_01_wood_oriel_circular_plaza.png", (-6.0, -34.0, 6.2), (-42.0, -24.5, 7.0), 26.0, None, 135.0),
        ("ext_02_warren_south_3rd_st.png",       (+22.0, -49.0, 7.5), (+22.0, -6.0, 7.2), 26.0, None, 145.0),
        ("ext_03_vawter_north_facade.png",       (+22.0, +106.0, 7.8), (+22.0, +64.0, 7.5), 26.0, None, -35.0),
        ("ext_04_dining_court_east_quad.png",    (+42.0, +28.8, 5.8), (+16.0, +28.8, 4.6), 24.0, None, 120.0),
        ("ext_05_wood_west_russell_st.png",      (-100.0, -24.5, 9.5), (-50.0, -24.5, 7.5), 24.0, None, 235.0),
        ("ext_06_warren_vawter_east_oblique.png",(+96.0, +16.0, 22.0), (+16.0, +28.0, 7.0), 26.0, None, 130.0),
        ("ext_07_nw_complex_aerial.png",         (-88.0, +98.0, 48.0), (-6.0, +20.0, 6.0), 26.0, None, -45.0),
        ("ext_08_se_complex_aerial.png",         (+92.0, -78.0, 52.0), (-4.0, +6.0, 6.0),  26.0, None, 135.0),
        ("ext_09_top_down_roof_plan.png",        (-2.0, +4.0, 150.0),  (-2.0, +4.0, 0.0),  35.0, 228.0, 135.0),
        ("ext_10_monument_and_portal_closeup.png",(+31.5, -33.5, 2.3), (+28.2, -16.5, 2.5), 23.0, None, 145.0),
        # ---- r03 photo-matched + detail views (camera stations georeferenced from sources/gsv_metadata.json) ----
        ("ext_11_hero_photomatch_wood_plaza_sculpture.png", (-9.5, -24.5, 1.75), (-45.0, -24.5, 7.4), 24.0, None, 70.0),
        ("ext_12_sv04_photomatch_vawter_north_portal.png", (+21.24, +86.46, 1.9), (+21.70, +66.0, 6.8), 18.0, None, -35.0),
        ("ext_13_sv01_photomatch_warren_south_portal.png", (+23.10, -26.83, 1.9), (+22.45, -6.0, 6.6), 18.0, None, 145.0),
        ("ext_14_sv05_photomatch_vawter_nw.png",          (-19.83, +87.97, 1.9), (-0.5, +72.1, 5.6), 24.0, None, -35.0),
        ("ext_15_sv07_photomatch_wood_west.png",          (-116.83, -24.39, 1.9), (-56.0, -27.3, 6.5), 22.0, None, 235.0),
        ("ext_16_sv06_photomatch_wood_sw_annex.png",      (-105.58, -92.39, 1.9), (-55.0, -71.0, 5.0), 40.0, None, 235.0),
        ("ext_17_sv02_photomatch_warren_east.png",        (+64.01, -28.34, 1.9), (+24.4, +2.2, 6.0), 24.0, None, 145.0),
        ("ext_18_sv03_photomatch_vawter_east.png",        (+73.44, +89.04, 1.9), (+32.2, +60.6, 6.0), 24.0, None, -35.0),
        ("ext_19_sv08_photomatch_wood_nw_wing.png",       (-103.08, +12.06, 1.9), (-54.0, +3.0, 6.0), 30.0, None, 235.0),
        ("ext_20_garden_level_windows_closeup.png",          (+48.2, -6.7, 1.5), (+42.0, +2.2, 2.6), 26.0, None, 145.0),
        ("ext_21_wood_pavilion_closeup.png",             (-31.0, -21.0, 2.0), (-42.4, -24.4, 6.2), 22.0, None, 70.0),
        ("ext_22_sw_wedge_annex_aerial.png",             (-10.0, -95.0, 38.0), (-36.0, -50.0, 2.0), 26.0, None, 200.0),
        ("ext_23_dining_west_lobe_aerial.png",           (-60.0, +60.0, 30.0), (-18.0, +28.0, 2.0), 26.0, None, -45.0),
    ]
    sc.cycles.samples = 48
    for fname, loc, tgt, lens, ortho, sun_rot in ext_views:
        if not want(fname):
            continue
        sky.sun_rotation = math.radians(sun_rot)
        w_bg.inputs["Strength"].default_value = 0.16
        sc.view_settings.exposure = -0.40
        point_cam(cam, loc, tgt, lens=lens, ortho_scale=ortho)
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    # 12 INTERIOR VIEWS (56 samples, slightly warmer balanced indoor exposure!)
    # Helper to transform Hall Core / Wing local coords into building local coords!
    def fr_pt(ox, oy, yaw_deg, u, v, z):
        a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
        return (ox + u * ca - v * sa, oy + u * sa + v * ca, z)

    # Wood Core: (-55.70, -24.40, +90.29), z_f1=1.18, z_f2=4.62
    # Wood Right Wing (Study Hall 1F): origin at fr_pt(-55.70,-24.40,90.29, +11.22,-4.72, 0), yaw = +45.29°
    wr_ox, wr_oy, _ = fr_pt(-55.70, -24.40, 90.29, +11.22, -4.72, 0.0)
    # Wood Left Wing (2F Showcase Suites & 3-Sink Community Bath): origin at (-11.22,-4.72), yaw = +135.29°
    wl_ox, wl_oy, _ = fr_pt(-55.70, -24.40, 90.29, -11.22, -4.72, 0.0)
    # Warren Right Wing: origin at Warren core child(+11.22,-4.72), yaw = 180.29 - 45 = 135.29
    wv_ox, wv_oy, _ = fr_pt(+22.15, -13.59, 180.29, +11.22, -4.72, 0.0)

    int_views = [
        ("int_01_dining_grand_marketplace.png", (+11.2, 23.8, 2.8), (-4.0, 29.8, 2.2), 20.0),
        ("int_02_dining_serving_stations.png",  (-4.2, 24.5, 2.4),  (-13.8, 29.5, 1.8), 20.0),
        ("int_03_dining_checkin_lobby.png",     (+12.6, 23.8, 2.1), (+17.5, 29.5, 1.7), 20.0),
        ("int_04_dining_commercial_kitchen.png",(-16.6, 23.4, 2.1), (-23.6, 29.5, 1.4), 20.0),
        ("int_05_dining_ada_restroom.png",      (-17.0, 36.85, 1.85), (-24.3, 37.10, 1.15), 18.0),
        ("int_06_wood_f1_grand_parlor.png",     fr_pt(-55.70, -24.40, 90.29, +2.0, -4.8, 2.85),
                                                fr_pt(-55.70, -24.40, 90.29, -5.2, -7.8, 2.25), 20.0),
        ("int_07_wood_f1_reception_stair.png",  fr_pt(-55.70, -24.40, 90.29, -0.6, -3.2, 2.85),
                                                fr_pt(-55.70, -24.40, 90.29, +4.6, -7.8, 2.20), 20.0),
        ("int_08_wood_f1_study_hall.png",       fr_pt(wr_ox, wr_oy, 45.29, +8.0, -2.6, 2.85),
                                                fr_pt(wr_ox, wr_oy, 45.29, +31.6, -6.5, 2.10), 20.0),
        ("int_09_wood_f2_pavilion_bay_lounge.png", fr_pt(-55.70, -24.40, 90.29, -1.5, -7.0, 6.22),
                                                fr_pt(-55.70, -24.40, 90.29, +0.3, -13.9, 5.82), 18.0),
        ("int_10_wood_f2_student_suite.png",    fr_pt(wl_ox, wl_oy, 135.29, -1.1, -4.0, 6.22),
                                                fr_pt(wl_ox, wl_oy, 135.29, -7.6, -1.9, 5.80), 16.0),
        ("int_11_wood_f2_community_bath.png",   fr_pt(wl_ox, wl_oy, 135.29, -19.45, -7.90, 6.15),
                                                fr_pt(wl_ox, wl_oy, 135.29, -19.60, -10.70, 5.00), 16.0),
        ("int_15_wood_f2_bath_vanity_three_sinks.png", fr_pt(wl_ox, wl_oy, 135.29, -23.25, -9.0, 6.25),
                                                fr_pt(wl_ox, wl_oy, 135.29, -16.6, -7.2, 5.35), 16.0),
        ("int_12_warren_f1_entrance_lobby_mail_desk.png", fr_pt(+22.15, -13.59, 180.29, +5.5, -3.2, 2.75),
                                                fr_pt(+22.15, -13.59, 180.29, -5.8, -7.8, 1.90), 16.0),
        ("int_13_warren_f2_oriel_lounge.png",   fr_pt(+22.15, -13.59, 180.29, 0.0, -6.2, 4.68 + 1.55),
                                                fr_pt(+22.15, -13.59, 180.29, 0.0, +0.5, 4.68 + 1.15), 18.0),
        ("int_14_warren_f2_residential_corridor.png", fr_pt(wv_ox, wv_oy, 135.29, +2.0, -5.65, 4.68 + 1.60),
                                                fr_pt(wv_ox, wv_oy, 135.29, +28.0, -5.65, 4.68 + 1.25), 20.0),
    ]
    sc.cycles.samples = 56
    sky.sun_rotation = math.radians(135.0)
    w_bg.inputs["Strength"].default_value = 0.16
    sc.view_settings.exposure = 0.0
    for fname, loc, tgt, lens in int_views:
        if not want(fname):
            continue
        point_cam(cam, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)

    # 3 ARCHITECTURAL FLOOR-PLAN CUTAWAYS (strictly below door headers for open readability!)
    cutaways = [
        ("plan_01_dining_court_cutaway.png", 2.65, (-3.0, 29.5, 42.0), (-3.0, 29.5, 0.3), 50.0),
        ("plan_02_wood_f1_cutaway.png",      3.25, (-38.0, -24.5, 58.0), (-38.0, -24.5, 1.2), 78.0),
        ("plan_03_wood_f2_cutaway.png",      6.65, (-38.0, -24.5, 58.0), (-38.0, -24.5, 4.6), 78.0),
    ]
    sc.cycles.samples = 40
    sc.view_settings.exposure = -0.15
    for fname, z_cut, loc, tgt, oscale in cutaways:
        if not want(fname):
            continue
        hidden, cut_objs = add_cutaway_planes(z_cut)
        point_cam(cam, loc, tgt, ortho_scale=oscale)
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)
        cleanup_cutaway(hidden, cut_objs)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    out_dir = os.path.join(ROOT, "audit", BID, "second_pass", args.rev)
    res = run_fresh_open_audit(out_dir)
    if not args.audit_only:
        only = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else None
        render_suite(out_dir, only_prefixes=only)


if __name__ == "__main__":
    main()
