"""Cycles Review Render Suite for Campus Edge on Pierce (massing_campus_edge_343e3d8).
Renders 10 Exterior + 4 Floor Plans + 12 Interior & Courtyard views from the reopened .blend!"""
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

ASSET_ID = "massing_campus_edge_343e3d8"
BLEND = f"modular/buildings/{ASSET_ID}.blend"
SW_X, SW_Y = 392.0808, -579.3571
THETA = math.radians(0.5828)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((SW_X + u * COS_T - v * SIN_T, SW_Y + u * SIN_T + v * COS_T, z))


def setup_cycles(samples=24, res=(960, 640)):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = 0.15

    w = bpy.data.worlds.new("CE_Review_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(142.0)
    bg.inputs["Strength"].default_value = 0.32
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Context ground plane below Z=-0.16 (never saved into .blend!)
    bpy.ops.mesh.primitive_plane_add(size=450, location=uvz(20.0, 45.0, -0.16))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("CtxGround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.36, 0.31, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)


def aim_cam(cam, loc, tgt, lens=28.0, ortho_scale=None):
    cam.location = loc
    d = tgt - loc
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens


def build_views():
    # (name, cam_uvz, tgt_uvz, lens, ortho_scale, sun_rot_deg, exposure, slice_z)
    return [
        # --- EXTERIORS (10 Views matching sv_01_2019, sv_06_2019, sv_07_2019, sv_05, orthophoto!) ---
        ("ext_01_sw_hero_sv01",     (-32.0, -28.0, 4.5),  (16.0, 28.0, 17.5),  24.0, None, 138, -0.35, None),
        ("ext_02_west_pierce_mid",  (-40.0,  46.0, 8.0),  (12.0, 46.0, 18.0),  22.0, None, 125, -0.35, None),
        ("ext_03_nw_corner_sv05",   (-30.0, 122.0, 6.0),  (18.0, 68.0, 18.0),  24.0, None,  55, -0.35, None),
        ("ext_04_north_diag",       ( 22.0, 132.0, 12.0), (20.0, 76.0, 18.5),  24.0, None,  35, -0.30, None),
        ("ext_05_south_wood_sv06",  ( 20.0, -34.0, 6.5),  (20.0,  6.0, 17.0),  24.0, None, 155, -0.35, None),
        ("ext_06_se_corner_sv07",   ( 74.0, -30.0, 6.0),  (26.0, 24.0, 18.0),  24.0, None, 215, -0.35, None),
        ("ext_07_east_spine",       ( 84.0,  38.0, 12.0), (34.0, 38.0, 18.5),  22.0, None, 245, -0.35, None),
        ("ext_08_sw_portico_close", (-12.0, -10.0, 2.5),  ( 4.0,  4.0,  5.5),  28.0, None, 145, -0.35, None),
        ("ext_09_roof_ortho",       ( 20.0,  45.0, 125.0),(20.0, 45.0, 35.6),  35.0, 108.0, 140, -0.40, None),
        ("ext_10_aerial_sw",        (-52.0, -45.0, 58.0), (18.0, 42.0, 16.0),  28.0, None, 138, -0.35, None),
        ("ext_11_pool_acrylic_close",(-12.0, 55.5, 8.8),  ( 3.0, 55.5,  9.8),  36.0, None, 125, -0.35, None),
        # --- COURTYARDS & INTERIORS (13 Views matching official_gallery_01..18 + L2 podium proof!) ---
        ("int_01_l4_pool_deck",     ( 16.5,  62.5, 12.6), ( 7.0, 54.0, 10.3),  22.0, None, 130, -0.25, None),
        ("int_02_l4_pool_pierce",   (-14.0,  55.5, 11.5), ( 5.5, 55.5, 10.6),  28.0, None, 125, -0.30, None),
        ("int_03_l4_social_deck",   ( 18.5,  19.2, 12.6), (13.0, 27.5, 11.2),  22.0, None, 135, -0.20, None),
        ("int_04_l4_bbq_pingpong",  (  4.0,  19.0, 12.2), ( 7.5, 25.5, 11.0),  22.0, None, 135, -0.20, None),
        ("int_05_l4_clubhouse",     ( 24.5,  50.5, 11.9), (31.5, 57.5, 11.6),  22.0, None, 130,  0.00, None),
        ("int_06_l1_lobby",         (  4.5,  50.0,  1.8), (13.5, 56.5,  1.6),  22.0, None, 130,  0.00, None),
        ("int_07_l1_fitness",       (  6.8,  30.8,  1.7), (12.0, 41.5,  1.6),  22.0, None, 130,  0.00, None),
        ("int_08_l5_apt_living",    (  2.0,   1.8, 15.1), ( 7.5,  5.5, 14.9),  22.0, None, 140,  0.00, None),
        ("int_09_l5_apt_bedroom",   (  5.8,   1.3, 15.1), ( 9.8,  3.2, 14.6),  22.0, None, 140,  0.00, None),
        ("int_10_l5_apt_bath",      (  8.62,  6.70, 15.15),(10.25, 5.25, 14.55), 17.0, None, 140,  0.00, None),
        ("int_11_l5_corridor",      ( 30.8,  16.0, 15.1), (30.8, 46.0, 15.0),  24.0, None, 140,  0.00, None),
        ("int_12_l5_stairwell",     ( 29.0,  10.8, 15.3), (24.5, 13.0, 14.6),  20.0, None, 140,  0.00, None),
        ("int_13_l2_podium_unit",   ( 17.4,  48.6,  5.05),(25.2, 52.8,  4.75), 20.0, None, 140,  0.00, None),
        # --- FLOOR CUTAWAY PLANS (5 Levels: L1, L2 Podium, L4 Amenity/Courtyard, L5 Typical E-Tower, L11 Top) ---
        ("plan_01_l1",              ( 20.0,  45.0, 120.0), (20.0, 45.0,  0.0),  35.0, 102.0, 140,  0.00,  2.95),
        ("plan_01b_l2_podium",      ( 20.0,  45.0, 120.0), (20.0, 45.0,  3.5),  35.0, 102.0, 140,  0.00,  6.05),
        ("plan_02_l4_courtyards",   ( 20.0,  45.0, 120.0), (20.0, 45.0, 10.0),  35.0, 102.0, 140, -0.15, 13.15),
        ("plan_03_l5_typical",      ( 20.0,  45.0, 120.0), (20.0, 45.0, 13.5),  35.0, 102.0, 140,  0.00, 16.35),
        ("plan_04_l11_top",         ( 20.0,  45.0, 120.0), (20.0, 45.0, 32.4),  35.0, 102.0, 140,  0.00, 35.10),
    ]


def main():
    out_dir = Path(f"audit/{ASSET_ID}/second_pass/revision_r01/renders")
    samples = 20
    only = None
    if "--out" in sys.argv:
        out_dir = Path(sys.argv[sys.argv.index("--out") + 1])
    if "--samples" in sys.argv:
        samples = int(sys.argv[sys.argv.index("--samples") + 1])
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=BLEND)
    setup_cycles(samples=samples)
    sc = bpy.context.scene

    cd = bpy.data.cameras.new("ReviewCam")
    cd.clip_start = 0.08
    cd.clip_end = 600.0
    cam = bpy.data.objects.new("ReviewCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    sky_node = next(n for n in sc.world.node_tree.nodes if n.type == 'TEX_SKY')
    for name, c_uvz, t_uvz, lens, oscale, srot, exp, slice_z in build_views():
        if only and not any(name.startswith(k) for k in only):
            continue
        sky_node.sun_rotation = math.radians(srot)
        sc.view_settings.exposure = exp
        aim_cam(cam, uvz(*c_uvz), uvz(*t_uvz), lens=lens, ortho_scale=oscale)
        if slice_z is not None:
            cd.clip_start = max(0.05, c_uvz[2] - slice_z)
        else:
            cd.clip_start = 0.08
        sc.render.filepath = str(out_dir / f"{name}.png")
        print(f"Rendering {name} ...")
        bpy.ops.render.render(write_still=True)
    print("DONE rendering Campus Edge review suite.")


if __name__ == "__main__":
    main()
