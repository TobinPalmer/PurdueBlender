"""Comprehensive Cycles review renderer for Rank 97: Cary Quadrangle South (CQS).
Renders:
  - 10 neutral physical-daylight exterior/aerial/roof-ortho views (AgX, exposure=0.0, Nishita sky bg=0.16)
  - 11 100%-native-lit eye-level interior views (ZERO added review lamps!)
  - 3 bisected orthographic floor-plan cutaways (F1, F2, F3)
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSET_ID = "massing_cary_quadrangle_south_cqs_7ee2283"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
REV = sys.argv[sys.argv.index("--rev") + 1] if "--rev" in sys.argv else "revision_r01"
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{REV}/renders")
MODE = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "all"
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None

CX = -362.1071
CY = 501.3711
THETA = math.radians(-1.399474)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


def setup_cycles(scene, samples=32, res_x=960, res_y=640):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_light_tree"):
        scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def set_sky(scene, elev_deg=32.0, rot_deg=140.0, strength=0.16):
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING" if hasattr(sky, "sky_type") else "NISHITA"
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    elif hasattr(sky, "dust_density"):
        sky.dust_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_ground(scene):
    """Add temporary campus grass/pavement review ground plane (never saved to asset .blend)."""
    me = bpy.data.meshes.new("_RevGround")
    bm = bmesh.new()
    s = 260.0
    verts = [bm.verts.new(uvz(-s, -s, -0.02)), bm.verts.new(uvz(s, -s, -0.02)),
             bm.verts.new(uvz(s, s, -0.02)), bm.verts.new(uvz(-s, s, -0.02))]
    bm.faces.new(verts)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_RevGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.19, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(m)
    obj = bpy.data.objects.new("_RevGround", me)
    scene.collection.objects.link(obj)
    return obj


def make_camera(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    cam = bpy.data.objects.new(name, cd)
    cam.location = uvz(*loc_uvz)
    direction = uvz(*tgt_uvz) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def render_view(scene, fname, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, sky=None):
    if ONLY is not None and fname not in ONLY:
        return
    if sky is not None:
        set_sky(scene, *sky)
    cam = make_camera(scene, "_RevCam", loc_uvz, tgt_uvz, lens=lens, ortho_scale=ortho_scale)
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print(f"  [RENDERED] {fname}")


def render_floor_plans():
    """Render clean bisected orthographic floor-plan cutaways for F1, F2, F3."""
    for fname, z_cut in [("plan_f1.png", 2.90), ("plan_f2.png", 6.50), ("plan_f3.png", 10.10)]:
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        setup_cycles(scene, samples=32, res_x=1600, res_y=640)
        set_sky(scene, elev_deg=65.0, rot_deg=150.0, strength=0.30)
        # Bisect all meshes cleanly at z = z_cut removing upper geometry
        for obj in list(scene.objects):
            if obj.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bmesh.ops.bisect_plane(
                    bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                    plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
                    clear_outer=True, clear_inner=False,
                )
                bm.to_mesh(obj.data)
                bm.free()
                obj.data.update()
        # Orthographic top-down camera aligned to symmetric local frame!
        cd = bpy.data.cameras.new("_PlanCam")
        cd.type = "ORTHO"
        cd.ortho_scale = 180.0
        cam = bpy.data.objects.new("_PlanCam", cd)
        cam.location = uvz(0.0, 0.0, 80.0)
        cam.rotation_euler = (0.0, 0.0, THETA)
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [RENDERED] {fname}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if MODE in ("all", "ext", "int"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        add_review_ground(scene)

    if MODE in ("all", "ext"):
        setup_cycles(scene, samples=32, res_x=960, res_y=640)
        ext_views = [
            ("ext_01_south_center_towers.png", (0.0, -28.0, 2.6), (0.0, 8.9, 10.2), 34.0, None, (32, 145, 0.16)),
            ("ext_02_south_wide_forecourt.png", (0.0, -82.0, 4.5), (0.0, 4.0, 9.5), 25.0, None, (32, 145, 0.16)),
            ("ext_03_south_east_wing.png", (60.0, -56.0, 3.2), (57.0, -20.5, 7.5), 28.0, None, (32, 140, 0.16)),
            ("ext_04_south_west_wing.png", (-60.0, -56.0, 3.2), (-57.0, -20.5, 7.5), 28.0, None, (32, 215, 0.16)),
            ("ext_05_east_university_end.png", (112.0, -14.0, 3.0), (81.4, -14.0, 8.5), 32.0, None, (30, 110, 0.16)),
            ("ext_06_west_russell_end.png", (-112.0, -14.0, 3.0), (-81.4, -14.0, 8.5), 32.0, None, (30, 250, 0.16)),
            ("ext_07_north_courtyard_center.png", (0.0, 62.0, 3.2), (0.0, 22.5, 10.5), 34.0, None, (32, 320, 0.16)),
            ("ext_08_aerial_se_oblique.png", (105.0, -95.0, 58.0), (5.0, -2.0, 8.0), 30.0, None, (35, 135, 0.16)),
            ("ext_09_aerial_nw_oblique.png", (-105.0, 95.0, 58.0), (-5.0, 2.0, 8.0), 30.0, None, (35, 315, 0.16)),
            ("ext_p01_gatehouse_crest_close.png", (3.5, -6.5, 10.5), (0.0, 8.9, 14.8), 44.0, None, (32, 145, 0.16)),
            ("ext_p02_south_connector_eave.png", (42.5, -42.0, 6.0), (43.5, -20.8, 10.5), 32.0, None, (32, 140, 0.16)),
            ("ext_p03_east_vestibule_close.png", (91.5, -16.0, 2.2), (83.8, -14.1, 2.1), 36.0, None, (30, 110, 0.16)),
        ]
        for fn, loc, tgt, lens, osc, sky in ext_views:
            render_view(scene, fn, loc, tgt, lens=lens, ortho_scale=osc, sky=sky)
        # Roof vertical orthographic aligned to building frame
        if ONLY is None or "ext_10_roof_ortho.png" in ONLY:
            cd = bpy.data.cameras.new("_RoofCam")
            cd.type = "ORTHO"
            cd.ortho_scale = 185.0
            cam = bpy.data.objects.new("_RoofCam", cd)
            cam.location = uvz(0.0, 0.0, 110.0)
            cam.rotation_euler = (0.0, 0.0, THETA)
            scene.collection.objects.link(cam)
            scene.camera = cam
            set_sky(scene, 48.0, 145.0, 0.16)
            scene.render.resolution_x = 1400
            scene.render.resolution_y = 560
            scene.render.filepath = os.path.join(OUT_DIR, "ext_10_roof_ortho.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
            print("  [RENDERED] ext_10_roof_ortho.png")

    if MODE in ("all", "int"):
        # 100% NATIVE INTERIOR ILLUMINATION — ZERO added review lamps!
        setup_cycles(scene, samples=40, res_x=960, res_y=640)
        set_sky(scene, 30.0, 150.0, 0.16)
        int_views = [
            ("int_01_f1_central_lobby.png", (-3.2, 11.4, 2.25), (0.0, 19.2, 1.95), 24.0),
            ("int_02_f1_lobby_gothic_window.png", (3.6, 17.5, 2.25), (0.0, 9.5, 2.15), 24.0),
            ("int_03_f1_heritage_fireplace_lounge.png", (-18.5, 14.5, 2.20), (-28.6, 15.7, 1.85), 24.0),
            ("int_04_f1_knight_spot_cafe.png", (52.5, -19.2, 2.25), (65.5, -10.8, 1.95), 22.0),
            ("int_05_f1_knight_spot_banquettes.png", (55.0, -11.2, 2.20), (46.5, -17.2, 1.65), 22.0),
            ("int_06_f1_knight_spot_kitchen.png", (69.5, -6.2, 2.20), (61.5, -3.5, 1.50), 22.0),
            ("int_07_f2_oriel_study_lounge.png", (-4.2, 18.8, 5.85), (0.0, 8.2, 5.60), 24.0),
            ("int_08_f2_residential_corridor.png", (46.5, -14.07, 5.80), (74.0, -14.07, 5.75), 24.0),
            ("int_09_f2_renovated_double_suite.png", (56.2, -15.9, 5.75), (56.2, -20.2, 5.10), 22.0),
            ("int_10_f2_community_restroom.png", (57.2, -8.2, 5.80), (61.5, -11.8, 5.35), 22.0),
            ("int_11_stairwell_reentrant.png", (44.3, -15.1, 6.20), (44.3, -20.0, 4.90), 20.0),
            ("int_p01_f1_billiards_room.png", (13.2, 13.5, 2.25), (23.5, 15.8, 1.55), 24.0),
            ("int_p03_f4_tower_archive.png", (-8.5, 14.5, 13.10), (9.5, 16.2, 12.90), 22.0),
            ("int_p04_stair_3f4f.png", (3.6, 16.2, 9.45), (9.5, 19.6, 10.35), 22.0),
            ("int_p05_connector_bay_alcove.png", (36.11, -16.2, 5.85), (36.11, -22.8, 5.55), 22.0),
            ("int_p06_suite_reverse_dresser.png", (56.2, -20.0, 5.80), (56.2, -15.6, 5.20), 22.0),
            ("int_p07_stairwell_landing_north.png", (44.3, -15.6, 5.85), (44.3, -8.0, 5.50), 22.0),
            ("int_p08_f1_kitchen_sink_portal.png", (71.5, -5.8, 2.20), (64.8, -6.6, 1.45), 22.0),
        ]
        for fn, loc, tgt, lens in int_views:
            render_view(scene, fn, loc, tgt, lens=lens)

    if MODE in ("all", "plan"):
        render_floor_plans()


if __name__ == "__main__":
    main()
