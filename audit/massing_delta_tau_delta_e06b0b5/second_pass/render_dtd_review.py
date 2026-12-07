"""Render matched exterior views, 3 floor cutaways, and 10 eye-level 100%-native-lit
interior perspectives for Delta Tau Delta (`massing_delta_tau_delta_e06b0b5`).

Usage:
  blender --background --threads 2 --python audit/massing_delta_tau_delta_e06b0b5/second_pass/render_dtd_review.py \
      < /dev/null -- <out_root> <samples> <matched|cutaways|interior> [comma_view_names]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ASSET_BLEND = Path("modular/buildings/massing_delta_tau_delta_e06b0b5.blend").resolve()


def setup_cycles(samples=20, res_x=1000, res_y=640, is_interior=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 8 if is_interior else 5
    sc.cycles.diffuse_bounces = 4 if is_interior else 3
    sc.cycles.glossy_bounces = 4 if is_interior else 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    sc.view_settings.exposure = 0.0 if is_interior else -0.55

    w = bpy.data.worlds.new("DTD_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if is_interior:
        bg.inputs["Color"].default_value = (0.62, 0.72, 0.86, 1.0)
        bg.inputs["Strength"].default_value = 0.75
    else:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_elevation = math.radians(38.0)
        sky.sun_rotation = math.radians(225.0)
        sky.altitude = 180.0
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.22
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    if is_interior:
        sun_d = bpy.data.lights.new("Rev_Sun", "SUN")
        sun_d.energy = 2.2; sun_d.angle = math.radians(2.0)
        sun = bpy.data.objects.new("Rev_Sun", sun_d)
        sun.rotation_euler = (math.radians(48), 0.0, math.radians(-125))
        sc.collection.objects.link(sun)

    # Neutral ground plane at Z=-0.02
    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(324.0, 82.0, -0.02))
    g = bpy.context.active_object; g.name = "Rev_Ground"
    gm = bpy.data.materials.new("Rev_GroundMat"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.26, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)
    return sc


def place_cam(sc, loc, target, lens=28.0, ortho_scale=None):
    cd = bpy.data.cameras.new("Rev_Cam")
    cd.clip_start = 0.05; cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"; cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cam = bpy.data.objects.new("Rev_Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam


def render_standard(out_dir: Path, samples: int, only: set[str]):
    """Render all 4 principal elevations, 4 corner obliques, and full uncropped roof plan."""
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1000, res_y=640, is_interior=False)
    cx, cy, cz = 324.3, 82.6, 7.2
    views = [
        ("north",     (cx, 152.0, 8.0),  (cx, cy, cz), 38.0, None),
        ("south",     (cx, 12.0, 8.0),   (cx, cy, cz), 38.0, None),
        ("east",      (404.0, cy, 8.0),  (cx, cy, cz), 36.0, None),
        ("west",      (244.0, cy, 8.0),  (cx, cy, cz), 36.0, None),
        ("northeast", (368.0, 132.0, 20.0), (cx, cy, cz), 32.0, None),
        ("northwest", (280.0, 132.0, 20.0), (cx, cy, cz), 32.0, None),
        ("southeast", (368.0, 32.0, 20.0),  (cx, cy, cz), 32.0, None),
        ("southwest", (280.0, 32.0, 20.0),  (cx, cy, cz), 32.0, None),
        ("roof",      (cx, cy, 90.0),    (cx, cy, 8.0), 35.0, 52.0),
    ]
    for name, loc, tgt, lens, ortho in views:
        if only and name not in only:
            continue
        if name == "roof":
            sc.render.resolution_x = 860
            sc.render.resolution_y = 1120
        else:
            sc.render.resolution_x = 1000
            sc.render.resolution_y = 640
        cam = place_cam(sc, loc, tgt, lens=lens, ortho_scale=ortho)
        if name == "roof":
            cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED STD:", name)


def render_matched(out_dir: Path, samples: int, only: set[str]):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1000, res_y=640, is_interior=False)
    views = [
        ("matched_west_1961",     (286.0, 74.5, 5.2),  (322.5, 77.5, 6.4), 38.0),
        ("matched_sw_1970",       (286.0, 44.0, 6.8),  (323.5, 79.0, 6.8), 32.0),
        ("matched_nw_snowy",      (289.0, 96.0, 4.8),  (321.0, 84.5, 6.5), 34.0),
        ("matched_east_alley",    (366.0, 80.0, 7.5),  (327.0, 82.5, 6.2), 34.0),
        ("detail_entry_arch",     (305.5, 76.5, 3.2),  (318.2, 77.5, 4.2), 40.0),
        ("matched_roof_oblique",  (292.0, 56.0, 34.0), (324.0, 83.0, 8.0), 34.0),
    ]
    for name, loc, tgt, lens in views:
        if only and name not in only:
            continue
        cam = place_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print("RENDERED EXT:", name)


def render_cutaways(out_dir: Path, samples: int, only: set[str]):
    cuts = [
        ("cutaway_f1_first",  3.35, 2.2),
        ("cutaway_f2_second", 6.45, 5.2),
        ("cutaway_f3_third",  9.05, 8.2),
    ]
    for name, z_cut, z_tgt in cuts:
        if only and name not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
        sc = setup_cycles(samples=samples, res_x=860, res_y=1120, is_interior=True)
        # Bisect all mesh geometry cleanly above z_cut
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
        cam = place_cam(sc, (324.0, 82.5, 48.0), (324.0, 82.5, z_tgt), ortho_scale=46.5)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED CUTAWAY:", name)


def render_interior(out_dir: Path, samples: int, only: set[str]):
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_BLEND))
    sc = setup_cycles(samples=samples, res_x=1000, res_y=640, is_interior=True)
    views = [
        ("int_f1_entry_foyer",    (318.8, 74.6, 2.15), (324.8, 78.2, 2.05), 22.0),
        ("int_f1_great_room",     (316.6, 81.8, 2.15), (324.6, 84.4, 2.00), 22.0),
        ("int_f1_dining_hall",    (322.5, 72.3, 2.20), (326.8, 64.2, 1.85), 22.0),
        ("int_f1_kitchen",        (331.4, 74.6, 2.15), (332.6, 83.2, 1.75), 22.0),
        ("int_f1_library",        (319.6, 92.8, 2.10), (324.8, 89.6, 1.75), 22.0),
        ("int_f1_rec_room",       (314.0, 94.8, 2.20), (319.8, 100.8, 1.65), 22.0),
        ("int_f1_chapter_room",   (324.0, 95.2, 2.20), (331.4, 99.0, 1.95), 22.0),
        ("int_f2_corner_suite",   (316.8, 81.4, 5.45), (323.5, 86.2, 5.10), 22.0),
        ("int_f2_bathroom",       (327.30, 80.10, 5.48), (329.85, 77.70, 5.15), 20.0),
        ("int_f3_attic_dorm",     (326.0, 69.6, 8.55), (326.0, 63.8, 8.25), 22.0),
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
