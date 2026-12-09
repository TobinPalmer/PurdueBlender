#!/usr/bin/env python3
"""Neutral-daylight exterior + 100%-native-lit interior review renderer for Baptist Student Foundation."""
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_baptist_student_foundation_c3d8114"
ASSET_BLEND = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()

ORIGIN_X = -445.138961
ORIGIN_Y = -113.036819
THETA_RAD = math.radians(1.651927)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_world(u, v, z):
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)


def setup_cycles(samples=16, res_x=1080, res_y=700, is_interior=False, sun_az_deg=142.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6 if is_interior else 4
    sc.cycles.diffuse_bounces = 4 if is_interior else 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("Rev_SkyWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.air_density = 1.2
    bg.inputs["Strength"].default_value = 0.06 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Clean matte lawn ground plane at Z = -0.02 (strictly outside basement interior when is_interior!)
    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=160.0, location=uv_to_world(12.0, 12.0, -0.02))
        gp = bpy.context.active_object
        gp.name = "Rev_Ground"
        gm = bpy.data.materials.new("Rev_GroundMat")
        gm.use_nodes = True
        bsdf = gm.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.28, 0.31, 0.25, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.94
        gp.data.materials.append(gm)
    return sc


def place_cam(sc, loc_uv, tgt_uv, lens=32.0, ortho_scale=None):
    cd = bpy.data.cameras.new("Rev_Cam")
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 500.0
    co = bpy.data.objects.new("Rev_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = Vector(uv_to_world(*loc_uv))
    tgt = Vector(uv_to_world(*tgt_uv))
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    return co


def render_exterior(out_dir: Path, samples: int, only: set):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1080, res_y=700, is_interior=False)
    sky = [n for n in sc.world.node_tree.nodes if n.type == "TEX_SKY"][0]
    cx, cy, cz = 12.0, 12.0, 2.8
    views = [
        ("ext_01_west_russell",    (-26.0, 11.5, 2.5),  ( 6.0, 11.5, 2.8), 34.0, None, 245.0),
        ("ext_02_sw_corner_entry", (-16.0, -14.0, 2.4), ( 6.5,  8.5, 2.6), 34.0, None, 215.0),
        ("ext_03_south_2nd_west",  (  6.5, -24.0, 2.5), ( 9.0,  5.0, 2.8), 34.0, None, 175.0),
        ("ext_04_south_2nd_east",  ( 24.0, -20.0, 2.5), (15.5,  8.5, 2.8), 34.0, None, 140.0),
        ("ext_05_east_alley",      ( 48.0,  9.5, 2.8),  (20.0, 14.5, 2.8), 36.0, None, 110.0),
        ("ext_06_ne_rear",         ( 42.0, 38.0, 4.0),  (16.0, 16.0, 2.8), 34.0, None,  55.0),
        ("ext_07_north_rear",      ( 12.0, 52.0, 3.5),  (12.0, 16.0, 2.8), 38.0, None, 330.0),
        ("ext_08_nw_oblique",      (-20.0, 40.0, 5.5),  ( 8.0, 14.0, 2.8), 34.0, None, 295.0),
        ("ext_09_se_aerial",       ( 40.0, -18.0, 16.0),(12.0, 12.0, 2.5), 34.0, None, 135.0),
        ("ext_10_roof_ortho",      ( 12.0, 12.0, 55.0), (12.0, 12.0, 3.0), 35.0, 30.0, 140.0),
        ("ext_11_sw_entry_close",  ( -6.8,  -3.5,  2.1),( 3.5,  6.5, 2.3), 30.0, None, 225.0),
        ("ext_12_se_courtyard_cl", ( 23.2,   0.8,  2.1),(17.6,  8.5, 2.3), 30.0, None, 145.0),
    ]
    for name, loc, tgt, lens, oscale, az in views:
        if only and name not in only:
            continue
        sky.sun_rotation = math.radians(az)
        if name == "ext_10_roof_ortho":
            sc.render.resolution_x, sc.render.resolution_y = 920, 920
        else:
            sc.render.resolution_x, sc.render.resolution_y = 1080, 700
        cam = place_cam(sc, loc, tgt, lens=lens, ortho_scale=oscale)
        if name == "ext_10_roof_ortho":
            cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED EXT:", name)


def render_cutaways(out_dir: Path, samples: int, only: set):
    cuts = [
        ("cutaway_main_level",  3.35, 1.50,  0.90),
        ("cutaway_lower_level", 0.72, -1.20, -1.80),
    ]
    for name, z_cut, z_tgt, z_min_light in cuts:
        if only and name not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
        sc = setup_cycles(samples=samples, res_x=960, res_y=960, is_interior=True)
        for obj in list(bpy.data.objects):
            if obj.type == "MESH" and not obj.name.startswith("Rev_"):
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
                geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                bmesh.ops.transform(bm, matrix=obj.matrix_world.inverted(), verts=bm.verts)
                bm.to_mesh(obj.data); bm.free(); obj.data.update()
            elif obj.type == "LIGHT" and (obj.location.z > z_cut + 0.65 or obj.location.z < z_min_light):
                obj.hide_render = True
        cam = place_cam(sc, (12.0, 11.8, 45.0), (12.0, 11.8, z_tgt), ortho_scale=28.0)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED CUTAWAY:", name)


def render_interior(out_dir: Path, samples: int, only: set):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1000, res_y=640, is_interior=True)
    views = [
        ("int_01_entry_vestibule",     ( 1.25, 10.15, 1.55), ( 3.10, 13.80, 1.60), 20.0),
        ("int_02_main_sanctuary",      ( 6.80, 10.80, 2.75), (11.20,  1.20, 2.35), 22.0),
        ("int_03_main_west_lounge",    ( 1.25, 16.40, 2.60), ( 3.20, 21.60, 2.30), 20.0),
        ("int_04_main_fellowship",     (18.00, 11.50, 2.65), (21.50, 21.80, 2.30), 21.0),
        ("int_05_main_pastor_study",   ( 5.20, 17.20, 2.60), ( 9.60, 21.20, 2.30), 21.0),
        ("int_06_main_restroom",       (15.05, 16.02, 2.52), (12.40, 14.40, 2.15), 18.0),
        ("int_07_bsm_coffeehouse",     (15.60, 10.60, -0.15),( 6.40,  3.20, -0.45), 21.0),
        ("int_08_bsm_ace_pantry",      (17.80, 21.20, -0.15),(21.60, 11.60, -0.35), 21.0),
        ("int_09_bsm_game_lounge",     ( 5.40, 12.60, -0.15),(14.20, 20.50, -0.45), 21.0),
        ("int_10_sanctuary_north",     (10.65,  3.20, 2.65), (10.65, 11.60, 2.55), 20.0),
        ("int_11_coffeehouse_bar",     ( 6.80,  4.20, -0.15),(11.60, 10.80, -0.45), 20.0),
        ("int_12_lower_restroom",      ( 2.35, 17.20, -0.20),( 1.45, 21.60, -0.45), 20.0),
    ]
    for name, loc, tgt, lens in views:
        if only and name not in only:
            continue
        cam = place_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED INT:", name)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_root = Path(argv[0]).resolve()
    samples = int(argv[1])
    mode = argv[2]
    only = set(argv[3].split(",")) if len(argv) > 3 and argv[3] else set()
    (out_root / "renders").mkdir(parents=True, exist_ok=True)
    (out_root / "renders_interior").mkdir(parents=True, exist_ok=True)
    if mode == "exterior":
        render_exterior(out_root / "renders", samples, only)
    elif mode == "cutaways":
        render_cutaways(out_root / "renders_interior", samples, only)
    elif mode == "interior":
        render_interior(out_root / "renders_interior", samples, only)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
