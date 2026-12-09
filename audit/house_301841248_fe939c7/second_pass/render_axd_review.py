#!/usr/bin/env python3
"""Neutral-daylight exterior + 100%-native-lighting interior review renderer for Alpha Xi Delta."""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

ASSET_ID = "massing_house_301841248_fe939c7"
ASSET_BLEND = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()

# Local (u, v, z) -> campus world (x, y, z) matching build script
ORIGIN_X = -297.468980
ORIGIN_Y = 242.126085
THETA_RAD = math.radians(-0.4124)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uv_to_world(u, v, z):
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)


def setup_cycles(samples=16, res_x=1120, res_y=720, is_interior=False, sun_az_deg=118.0):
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

    # Neutral physical Nishita sky (AgX exposure=0.0, bg=0.16 — EXACT @verifier-2 calibration!)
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

    # Clean matte neutral ground plane at Z = -0.02
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uv_to_world(12.0, 14.0, -0.02))
    gp = bpy.context.active_object
    gp.name = "Rev_Ground"
    gm = bpy.data.materials.new("Rev_GroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.31, 1.0)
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
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    co = bpy.data.objects.new("Rev_Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    loc = Vector(uv_to_world(*loc_uv))
    tgt = Vector(uv_to_world(*tgt_uv))
    co.location = loc
    co.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    return co


def render_standard(out_dir: Path, samples: int, only: set):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1080, res_y=700, is_interior=False, sun_az_deg=118.0)
    cx, cy, cz = 11.8, 13.8, 5.2
    views = [
        ("east",      (56.0, cy, 6.2),   (cx, cy, cz), 42.0, None, 118.0),
        ("west",      (-32.0, cy, 6.2),  (cx, cy, cz), 42.0, None, 298.0),
        ("south",     (cx, -30.0, 6.2),  (cx, cy, cz), 42.0, None, 148.0),
        ("north",     (cx, 58.0, 6.2),   (cx, cy, cz), 42.0, None, 325.0),
        ("southeast", (44.0, -18.0, 14.0), (cx, cy, 4.8), 36.0, None, 118.0),
        ("northeast", (44.0, 46.0, 14.0),  (cx, cy, 4.8), 36.0, None, 72.0),
        ("southwest", (-20.0, -18.0, 14.0),(cx, cy, 4.8), 36.0, None, 225.0),
        ("northwest", (-20.0, 46.0, 14.0), (cx, cy, 4.8), 36.0, None, 305.0),
        ("roof",      (cx, cy, 62.0),      (cx, cy, 5.0), 35.0, 34.0, 118.0),
    ]
    sky = [n for n in sc.world.node_tree.nodes if n.type == "TEX_SKY"][0]
    for name, loc, tgt, lens, oscale, az in views:
        if only and name not in only:
            continue
        sky.sun_rotation = math.radians(az)
        if name == "roof":
            sc.render.resolution_x, sc.render.resolution_y = 920, 1020
        else:
            sc.render.resolution_x, sc.render.resolution_y = 1080, 700
        cam = place_cam(sc, loc, tgt, lens=lens, ortho_scale=oscale)
        if name == "roof":
            cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED STD:", name)


def render_matched(out_dir: Path, samples: int, only: set):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1160, res_y=740, is_interior=False, sun_az_deg=118.0)
    sky = [n for n in sc.world.node_tree.nodes if n.type == "TEX_SKY"][0]
    views = [
        ("matched_v1_east_front",    (52.0, 14.2, 3.2),  (21.0, 14.2, 5.4), 34.0, 118.0),
        ("matched_v2_entry_closeup", (37.5, 13.8, 3.2),  (22.5, 14.8, 5.0), 40.0, 118.0),
        ("matched_v3_se_patio_sign", (40.5, -2.5, 2.8),  (20.5, 11.0, 4.8), 32.0, 118.0),
        ("matched_v4_south_oblique", (30.0, -24.0, 3.5), (10.5, 4.5, 5.2),  30.0, 145.0),
        ("matched_v5_ne_oblique",    (43.0, 33.0, 3.2),  (20.0, 18.5, 5.2), 34.0,  75.0),
        ("matched_v7_west_rear",     (-25.0, 32.0, 3.4), ( 4.0, 14.0, 5.2), 34.0, 295.0),
    ]
    for name, loc, tgt, lens, az in views:
        if only and name not in only:
            continue
        sky.sun_rotation = math.radians(az)
        cam = place_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED MATCHED:", name)


def render_cutaways(out_dir: Path, samples: int, only: set):
    cuts = [
        ("cutaway_f1_first",  3.30, 2.0),
        ("cutaway_f2_second", 6.50, 5.2),
        ("cutaway_f3_third",  9.05, 8.2),
    ]
    for name, z_cut, z_tgt in cuts:
        if only and name not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
        sc = setup_cycles(samples=samples, res_x=900, res_y=1020, is_interior=True)
        for obj in list(bpy.data.objects):
            if obj.type == "MESH" and not obj.name.startswith("Rev_"):
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bmesh.ops.transform(bm, matrix=obj.matrix_world, verts=bm.verts)
                geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                bmesh.ops.transform(bm, matrix=obj.matrix_world.inverted(), verts=bm.verts)
                bm.to_mesh(obj.data); bm.free(); obj.data.update()
            elif obj.type == "LIGHT" and obj.location.z > z_cut + 0.35:
                obj.hide_render = True
        cam = place_cam(sc, (11.8, 13.8, 48.0), (11.8, 13.8, z_tgt), ortho_scale=32.5)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED CUTAWAY:", name)


def render_interior(out_dir: Path, samples: int, only: set):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1000, res_y=640, is_interior=True)
    views = [
        ("int_f1_foyer_stair",     (22.6, 11.4, 2.05), (16.4, 13.6, 1.95), 22.0),
        ("int_f1_formal_parlor",   (19.9, 16.6, 2.05), (14.4, 18.9, 1.85), 22.0),
        ("int_f1_study_library",   (21.4, 22.4, 2.05), (16.4, 25.0, 1.80), 22.0),
        ("int_f1_dining_hall",     (19.5,  1.2, 2.10), (12.4,  6.2, 1.75), 22.0),
        ("int_f1_kitchen",         ( 1.8,  5.6, 2.10), ( 8.8,  8.8, 1.75), 22.0),
        ("int_f1_chapter_room",    (14.4, 23.0, 2.10), ( 5.2, 24.6, 1.85), 22.0),
        ("int_f2_corner_suite",    (19.8,  1.0, 5.45), (16.2,  4.4, 5.10), 22.0),
        ("int_f2_study_lounge",    (21.4, 16.2, 5.45), (18.9, 19.6, 5.15), 22.0),
        ("int_f2_bathroom",        ( 9.8,  8.5, 5.45), ( 6.2,  9.2, 5.10), 20.0),
        ("int_f3_attic_dorm",      (15.3,  8.9, 8.55), (15.3,  2.2, 8.25), 22.0),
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
    if mode == "standard":
        render_standard(out_root / "renders", samples, only)
    elif mode == "matched":
        render_matched(out_root / "renders", samples, only)
    elif mode == "cutaways":
        render_cutaways(out_root / "renders_interior", samples, only)
    elif mode == "interior":
        render_interior(out_root / "renders_interior", samples, only)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
