"""Multi-angle exterior, 100%-native-lit interior, and bisected floor-plan cutaway renderer for Grant Street Parking Garage (PGG).

Usage:
  blender --background --threads 2 --python audit/.../render_pgg_review.py -- --out audit/.../revision_r01/renders --batch ext|int|plan|all [--samples 48]

Neutral-daylight exterior contract:
  MULTIPLE_SCATTERING sky, bg=0.16, AgX - Base Contrast, exposure=0.0, sun_elevation=34 deg, ground plane at z=-0.02m.
100%-native-lit interior contract:
  ZERO added review lights! Exact reopened `.blend` native invisible Cycles AREA lights only (exposure=0.25 for covered garage clarity).
"""
import argparse
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

BLEND_REL = "modular/buildings/massing_grant_street_parking_garage_pgg_f46c894.blend"


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch", default="all", choices=["ext", "int", "plan", "all"])
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--res", type=int, default=960)
    ap.add_argument("--only", default="", help="Comma-separated filename stems to render")
    return ap.parse_args(argv)


def setup_cycles(scene, samples=32, res_x=840, res_y=560, exposure=0.0):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        scene.view_settings.look = 'None'
    scene.view_settings.exposure = exposure


def setup_world(scene, bg_strength=0.16, sun_elev_deg=34.0, sun_rot_deg=215.0):
    if scene.world is None:
        scene.world = bpy.data.worlds.new("PGG_Review_World")
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky, bg


def add_context_ground(scene):
    """Neutral asphalt street & warm concrete sidewalk apron outside the garage footprint (review-only, never saved!)."""
    me = bpy.data.meshes.new("Review_Ground")
    obj = bpy.data.objects.new("Review_Ground", me)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    # Large neutral urban campus asphalt + sidewalk pad at z = -0.025m (strictly clear of L1 slab top at z=0.00!)
    cx, cy = 334.0, -242.0
    s = 220.0
    verts = [bm.verts.new(Vector((cx - s, cy - s, -0.025))), bm.verts.new(Vector((cx + s, cy - s, -0.025))),
             bm.verts.new(Vector((cx + s, cy + s, -0.025))), bm.verts.new(Vector((cx - s, cy + s, -0.025)))]
    bm.faces.new(verts)
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("Review_Asphalt")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.145, 0.15, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    me.materials.append(m)
    return obj


def make_camera(scene, name, loc, target, lens=32.0, ortho_scale=None, clip_start=0.1, clip_end=600.0):
    cam_d = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_d)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_d.type = 'ORTHO'
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
    cam_d.clip_start = clip_start
    cam_d.clip_end = clip_end
    scene.camera = cam
    return cam


def render_view(scene, out_dir, fname, loc, target, lens=32.0, ortho_scale=None, res_x=960, res_y=640):
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    cam = make_camera(scene, "ReviewCam", loc, target, lens=lens, ortho_scale=ortho_scale)
    scene.render.filepath = os.path.join(out_dir, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print(f"RENDERED: {fname}", flush=True)


def render_ext_batch(scene, out_dir, samples, res_x, only_set=None):
    res_y = int(res_x * 2 / 3)
    setup_cycles(scene, samples=samples, res_x=res_x, res_y=res_y, exposure=0.0)
    sky, bg = setup_world(scene, bg_strength=0.16, sun_elev_deg=34.0, sun_rot_deg=225.0)
    add_context_ground(scene)

    # Exterior shots matched 1:1 to sv_01..11, arsee_grant_street_garage.jpg & esri_z19_aerial_pgg.jpg!
    # Sun azimuth tweaked gently per elevation so each facade has crisp raking sunlight (zero flat backlit walls!)
    views = [
        # (filename, loc, target, lens, ortho, sun_rot_deg, res_x, res_y)
        ("ext_01_sw_hero_match.png",   (262.0, -326.0, 2.2),  (316.0, -276.0, 9.5),  30.0, None, 220.0, res_x, res_y),
        ("ext_02_sw_aerial_arsee.png", (236.0, -352.0, 56.0), (334.0, -242.0, 8.5),  35.0, None, 225.0, res_x, res_y),
        ("ext_03_west_grant_st.png",   (256.0, -242.0, 2.5),  (302.0, -242.0, 8.8),  24.0, None, 245.0, res_x, res_y),
        ("ext_04_nw_tower_match.png",  (268.0, -162.0, 2.2),  (312.0, -206.0, 9.5),  30.0, None, 310.0, res_x, res_y),
        ("ext_05_north_exit_match.png",(340.0, -150.0, 2.2),  (334.0, -196.0, 7.5),  26.0, None, 325.0, res_x, res_y),
        ("ext_06_ne_east_match.png",   (412.0, -168.0, 4.5),  (364.0, -230.0, 8.5),  28.0, None, 55.0,  res_x, res_y),
        ("ext_07_south_enter_match.png",(328.0, -328.0, 2.2), (328.0, -288.0, 7.2),  28.0, None, 195.0, res_x, res_y),
        ("ext_08_se_tower_match.png",  (404.0, -320.0, 2.2),  (362.0, -280.0, 9.2),  30.0, None, 140.0, res_x, res_y),
        ("ext_09_roof_ortho.png",      (334.0, -242.0, 140.0),(334.0, -242.0, 13.0), 35.0, 118.0, 220.0, res_x, res_x),
        # Dedicated r02 closeups verifying EXT-1 (arched flanking tower windows, zero wedges, articulated NE bastion, 3D masonry ENTER/EXIT)!
        ("ext_10_sw_tower_closeup.png",(276.0, -314.0, 6.5),  (303.0, -286.0, 10.5), 32.0, None, 215.0, res_x, res_y),
        ("ext_11_ne_bastion_close.png",(394.0, -172.0, 6.0),  (364.0, -198.0, 8.5),  32.0, None, 55.0,  res_x, res_y),
    ]
    for (fn, loc, tgt, lens, ortho, srot, rx, ry) in views:
        if only_set and os.path.splitext(fn)[0] not in only_set:
            continue
        sky.sun_rotation = math.radians(srot)
        render_view(scene, out_dir, fn, loc, tgt, lens=lens, ortho_scale=ortho, res_x=rx, res_y=ry)


def render_int_batch(scene, out_dir, samples, res_x, only_set=None):
    res_y = int(res_x * 2 / 3)
    # 100% NATIVE-LIT INTERIOR (ZERO added review lights! Neutral daylight world for natural open-deck perimeter daylight)
    setup_cycles(scene, samples=samples, res_x=res_x, res_y=res_y, exposure=0.15)
    setup_world(scene, bg_strength=0.14, sun_elev_deg=34.0, sun_rot_deg=220.0)
    add_context_ground(scene)

    views = [
        # 1. South ENTER drive-in portal (showing ticket kiosks, bollards, gate arms, MAX CLEARANCE 7'-6" bar & bright L1 deck!)
        ("int_01_south_enter_portal.png",  (328.14, -296.5, 1.75), (328.14, -276.0, 1.65), 24.0),
        # 2. Covered Level 2 parking deck (double-tee ceiling ribs, girders, yellow columns w/ LEVEL 2 plaques, striping, ADA bays, LED strips!)
        ("int_02_l2_parking_deck.png",     (309.2,  -276.0, 5.20), (317.5,  -248.0, 4.90), 22.0),
        # 3. Sloped central vehicular ramp (L2->L3 ramp deck, concrete ramp parapets, wall LED strips, upper deck vista!)
        ("int_03_central_ramp.png",        (329.3,  -260.0, 5.25), (329.3,  -222.0, 7.60), 22.0),
        # 4. Glazed SW Elevator Lobby (L2 terrazzo floor, twin stainless elevators, lanterns, call panel, directory plaque, green EXIT sign!)
        ("int_04_sw_elevator_lobby.png",   (301.4,  -288.2, 5.20), (306.2,  -285.8, 5.05), 20.0),
        # 5. SW Concrete Switchback Stairwell (strictly inside SW stairwell shaft showcasing smooth soffits, dark nosings, solid 3D rails & dense balusters!)
        ("int_05_sw_glazed_stairwell.png", (299.1,  -286.4, 5.30), (298.8,  -283.4, 6.00), 18.0),
        # 6. North EXIT gate portal (inside looking out toward W. North St, striped barrier arms, pay kiosks & 2-sided clearance bar!)
        ("int_06_north_exit_portal.png",   (338.67, -203.0, 1.75), (338.67, -189.0, 1.75), 24.0),
        # 7. Level 5 Open-Air Rooftop Parking Deck (eye-level vista of brick arch parapet, pier caps, ramp parapets, stall striping & light poles!)
        ("int_07_l5_roof_deck_oblique.png",(309.5,  -278.0, 15.20),(345.0,  -222.0, 14.50), 24.0),
        # 8. SE Glazed Corner Stairwell (verifying smooth soffits + anchored balustrades + zero floating diagonal rails!)
        ("int_08_se_glazed_stairwell.png", (366.8,  -287.8, 5.30), (366.7,  -284.1, 6.00), 18.0),
        # 9. NW L3 Elevator Lobby (exact verifier-3 probe verifying stray ceiling beam removed!)
        ("int_09_nw_elevator_lobby_l3.png",(301.2,  -194.6, 8.35), (305.4,  -197.4, 8.20), 22.0),
        # 10. SW Stairwell Wide (exact verifier-3 probe verifying smooth soffits, anchored mid-landing & full balustrades!)
        ("int_10_sw_stairwell_wide.png",   (300.6,  -287.2, 4.95), (298.6,  -284.2, 6.10), 18.0),
        # 11. L5 SW Tower Roof Exit Entry (exact verifier-3 probe verifying framed glazed weatherproof exit doors!)
        ("int_11_l5_sw_tower_roof_entry.png",(307.2, -275.5, 14.85),(302.5, -284.5, 15.10), 26.0),
    ]
    for (fn, loc, tgt, lens) in views:
        if only_set and os.path.splitext(fn)[0] not in only_set:
            continue
        render_view(scene, out_dir, fn, loc, tgt, lens=lens, res_x=res_x, res_y=res_y)


def bisect_scene_at_z(z_cut):
    """In-memory bisect of all mesh objects cleanly at z_cut (discarding geometry above z_cut for orthographic floor plans!)."""
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name == "Review_Ground":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        mwi = mw.inverted()
        co_local = mwi @ Vector((0.0, 0.0, z_cut))
        no_local = (mwi.to_3x3() @ Vector((0.0, 0.0, 1.0))).normalized()
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co_local, plane_no=no_local, clear_outer=True, clear_inner=False)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def render_plan_batch(out_dir, samples, res_x):
    for (fn, z_cut) in (("plan_01_level1.png", 2.10), ("plan_02_level2_ramps.png", 5.60)):
        bpy.ops.wm.open_mainfile(filepath=BLEND_REL)
        scene = bpy.context.scene
        setup_cycles(scene, samples=samples, res_x=res_x, res_y=res_x, exposure=0.10)
        setup_world(scene, bg_strength=0.18, sun_elev_deg=55.0, sun_rot_deg=220.0)
        add_context_ground(scene)
        bisect_scene_at_z(z_cut)
        render_view(scene, out_dir, fn, (334.0, -242.0, 120.0), (334.0, -242.0, z_cut - 1.5),
                    ortho_scale=116.0, res_x=res_x, res_y=res_x)


def main():
    args = parse_args()
    out_abs = os.path.abspath(args.out)
    os.makedirs(out_abs, exist_ok=True)
    only_set = {s.strip() for s in args.only.split(",") if s.strip()} or None
    if args.batch in ("ext", "all"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_REL)
        render_ext_batch(bpy.context.scene, out_abs, args.samples, args.res, only_set=only_set)
    if args.batch in ("int", "all"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_REL)
        render_int_batch(bpy.context.scene, out_abs, args.samples, args.res, only_set=only_set)
    if args.batch in ("plan", "all"):
        render_plan_batch(out_abs, max(24, args.samples - 8), args.res)


if __name__ == "__main__":
    main()
