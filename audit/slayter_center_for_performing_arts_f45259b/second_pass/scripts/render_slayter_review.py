"""
Comprehensive Cycles Review Renderer — Rank 151: Slayter Center of Performing Arts (SCPA)
Calibrated to SINGLE_SCATTERING bg=0.16 neutral daylight, AgX exposure=0.0, 100% native interior lights!
Modes: ext (10 exteriors + roof), int (10 stage + lower-level interiors), plan (2 orthographic cutaways), all.
"""

import os
import sys
import math
import argparse
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_slayter_center_for_performing_arts_f45259b"
BLEND_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

CX = -750.4582
CY = 495.4768
THETA = math.radians(33.0383)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_world(u, v, z):
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)


def set_sky(scene, sun_elev_deg=34.0, sun_rot_deg=150.0, strength=0.16):
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    me = bpy.data.meshes.new("_ReviewGround")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=240.0)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new("_ReviewGround", me)
    obj.location = (CX, CY, -0.004)
    scene.collection.objects.link(obj)
    m = bpy.data.materials.new("_ReviewGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.19, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    obj.data.materials.append(m)
    return obj


def setup_cycles(scene, samples=24, res_x=800, res_y=534, exterior=True):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 6 if exterior else 8
    scene.cycles.diffuse_bounces = 3 if exterior else 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def render_uv_view(scene, out_dir, fname, loc_uvz, tgt_uvz, lens=28.0, sky=None, only=None):
    if only is not None and fname not in only:
        return
    if sky is not None:
        set_sky(scene, *sky)
    cd = bpy.data.cameras.new("_Cam")
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    cam = bpy.data.objects.new("_Cam", cd)
    p0 = Vector(uv_to_world(*loc_uvz))
    p1 = Vector(uv_to_world(*tgt_uvz))
    cam.location = p0
    cam.rotation_euler = (p1 - p0).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.filepath = os.path.abspath(os.path.join(out_dir, fname))
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cd)
    print(f"  [RENDERED] {fname}")


def render_cutaways(out_dir, only=None):
    """Orthographic BMesh Z-bisected floor-plan cutaways for Lower-Level Backstage (Z=2.6m) & Upper Stage (Z=6.5m)."""
    plans = [
        ("plan_01_lower_backstage.png", 2.55, 36.0, 2.0),
        ("plan_02_upper_stage_terrace.png", 6.80, 56.0, 3.0),
    ]
    for fn, z_cut, ortho_s, v_c in plans:
        if only is not None and fn not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        scene = bpy.context.scene
        setup_cycles(scene, samples=16, res_x=760, res_y=760, exterior=False)
        # Neutral soft ambient overhead lighting for architectural cutaway legibility
        w = scene.world
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Color"].default_value = (0.75, 0.75, 0.76, 1.0)
            bg.inputs["Strength"].default_value = 0.55
        for o in list(scene.objects):
            if o.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
                bm.to_mesh(o.data); bm.free()
                o.data.update()
        cd = bpy.data.cameras.new("_PlanCam")
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_s
        cam = bpy.data.objects.new("_PlanCam", cd)
        cam.location = uv_to_world(0.0, v_c, 45.0)
        cam.rotation_euler = (0.0, 0.0, THETA)
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.filepath = os.path.abspath(os.path.join(out_dir, fn))
        bpy.ops.render.render(write_still=True)
        print(f"  [RENDERED] {fn}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="revision_r01")
    ap.add_argument("--mode", default="all", choices=["all", "ext", "int", "plan"])
    ap.add_argument("--only", default="")
    args, _ = ap.parse_known_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    only = set(x.strip() for x in args.only.split(",") if x.strip()) if args.only else None

    out_dir = os.path.join("audit", ASSET_ID, "second_pass", args.rev, "renders")
    os.makedirs(out_dir, exist_ok=True)

    if args.mode in ("all", "ext", "int"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        scene = bpy.context.scene
        add_ground_plane(scene)

        if args.mode in ("all", "ext"):
            # Hide interior lights during exterior daylight pass for speed (keep stage lights off in bright sun)
            for o in scene.objects:
                if o.type == "LIGHT":
                    o.hide_render = True
            setup_cycles(scene, samples=22, res_x=800, res_y=534, exterior=True)
            ext_views = [
                # Front uphill Slayter Hill hero matching official_02_wikimedia_2016.jpg!
                ("ext_01_front_hill_hero.png",       (12.0,  56.0,  7.5), (0.0,  2.0,  9.8), 28.0, (34, 155, 0.16)),
                # Straight-on front concert view matching official_01 & official_03!
                ("ext_02_front_straight_stage.png",  ( 0.0,  52.0,  6.2), (0.0,  2.0, 10.2), 28.0, (34, 145, 0.16)),
                # Front-West oblique showing stelae, dalle-de-verre glow & West buttress!
                ("ext_03_front_west_oblique.png",    (-24.0, 48.0,  6.8), (-1.0, 2.0,  9.5), 28.0, (34, 210, 0.16)),
                # Side profile West matching sv_03_sw_stadium.jpg (upward-flaring horn canopy & battered stone wall!)
                ("ext_04_sw_profile_stadium.png",    (-44.0, -6.0,  4.2), (0.0, -1.0,  9.8), 26.0, (34, 230, 0.16)),
                # Rear SE Stadium Ave walkout view matching sv_01_south_stadium_center.jpg!
                ("ext_05_rear_se_stadium_doors.png", (-10.0,-38.0,  3.2), (0.0, -6.0,  9.2), 24.0, (34, 215, 0.16)),
                # Rear-East SE entrance matching sv_02_se_stadium_entry.jpg!
                ("ext_06_rear_se_entry_straight.png",( 2.0, -40.0,  3.2), (0.0, -6.0,  9.5), 24.0, (34, 160, 0.16)),
                # East parking lot profile matching sv_06_east_jischke.jpg!
                ("ext_07_east_profile_jischke.png",  (44.0, -4.0,   4.2), (0.0, -1.0,  9.8), 26.0, (34, 120, 0.16)),
                # Close-up of Front Stage, Stelae, Dalle-de-Verre & Bronze Plaque!
                ("ext_08_stage_stelae_closeup.png",  (-11.0, 25.0,  5.2), (-2.0, 3.0,  6.6), 28.0, (34, 175, 0.16)),
                # High Aerial Front-SE Oblique showing full tripod, canopy & FID 228 podium!
                ("ext_09_aerial_oblique.png",        (42.0,  42.0, 34.0), (0.0,  0.0,  6.5), 28.0, (38, 150, 0.16)),
            ]
            for fn, loc, tgt, lens, sky in ext_views:
                render_uv_view(scene, out_dir, fn, loc, tgt, lens=lens, sky=sky, only=only)

            # Top-down Orthographic Roof Plan matching esri_z20_aerial_clean.png!
            if only is None or "ext_10_roof_ortho.png" in only:
                cd = bpy.data.cameras.new("_RoofCam")
                cd.type = "ORTHO"; cd.ortho_scale = 64.0
                cam = bpy.data.objects.new("_RoofCam", cd)
                cam.location = uv_to_world(0.0, 2.0, 60.0)
                cam.rotation_euler = (0.0, 0.0, THETA)
                scene.collection.objects.link(cam); scene.camera = cam
                set_sky(scene, 48.0, 150.0, 0.16)
                scene.render.resolution_x = 760; scene.render.resolution_y = 760
                scene.render.filepath = os.path.abspath(os.path.join(out_dir, "ext_10_roof_ortho.png"))
                bpy.ops.render.render(write_still=True)
                bpy.data.objects.remove(cam, do_unlink=True)
                bpy.data.cameras.remove(cd)
                print("  [RENDERED] ext_10_roof_ortho.png")

        if args.mode in ("all", "int"):
            # Enable 100% of native invisible Cycles AREA lights for ALL interior views!
            for o in scene.objects:
                if o.type == "LIGHT":
                    o.hide_render = False
            setup_cycles(scene, samples=26, res_x=800, res_y=534, exterior=False)
            set_sky(scene, 30.0, 185.0, 0.16)
            int_views = [
                # Onstage Performance Interior: Grand Piano, Conductor Podium, Orchestra, Stelae & Golden Dalle-de-Verre!
                ("int_01_stage_orchestra_overview.png", ( 6.8,  8.8, 5.65), (-2.2,  1.5, 5.20), 22.0),
                ("int_02_stage_piano_and_stelae.png",   (-1.2,  9.2, 5.55), (-4.4,  4.0, 5.05), 24.0),
                ("int_03_stage_upward_canopy_shell.png",( 0.0,  8.8, 5.40), ( 0.0, -3.5, 8.60), 18.0),
                # Walkout Lower-Level Backstage Suites (100% native Cycles AREA illumination!)
                ("int_04_b1_loading_corridor.png",      ( 0.0,-14.6, 1.72), ( 0.0, -4.2, 1.55), 22.0),
                ("int_05_b1_rehearsal_green_room.png",  (-7.8, -1.8, 1.72), ( 4.2,  6.5, 1.45), 22.0),
                ("int_06_b1_green_room_lounge.png",     ( 1.2,  1.5, 1.72), (-6.8,  4.2, 1.35), 22.0),
                ("int_07_b1_womens_dressing_room.png",  (-6.2, -9.2, 1.70), (-4.8, -3.8, 1.45), 22.0),
                ("int_08_b1_performer_restroom.png",    (10.0, -9.4, 1.68), (11.4, -4.6, 1.60), 17.0),
                ("int_08b_b1_restroom_vanity.png",      (10.35,-6.50, 1.62), (11.45,-10.2, 1.20), 18.5),
                ("int_09_b1_storage_vault.png",         (-4.2,-14.5, 1.70), (-11.0,-12.5, 1.40), 22.0),
                ("int_10_b1_av_dimmer_mech.png",        ( 4.0,-14.6, 1.70), ( 9.5,-11.5, 1.40), 22.0),
            ]
            for fn, loc, tgt, lens in int_views:
                render_uv_view(scene, out_dir, fn, loc, tgt, lens=lens, only=only)

    if args.mode in ("all", "plan"):
        render_cutaways(out_dir, only=only)


if __name__ == "__main__":
    main()
