"""Matched Exterior + Complete Interior Cutaway & Eye-Level Review Renderer for PMU (r03).

Opens modular/buildings/purdue_memorial_union.blend read-only (never saves) and renders:
  1. Matched exterior close-ups + East Courtyard + NW Oblique into <out_ext>/
  2. Cutaway floor plans (G, F1, F2) + 15 eye-level interior perspectives covering every signature space & verifier-2 probe into <out_int>/

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python audit/purdue_memorial_union/second_pass/render_pmu_review.py < /dev/null -- \
      modular/buildings/purdue_memorial_union.blend \
      audit/purdue_memorial_union/second_pass/revision_r03/renders \
      audit/purdue_memorial_union/second_pass/revision_r03/renders_interior
"""
import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector


def setup_render(res_x=1000, res_y=640, samples=22, exposure=-0.25):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure

    w = bpy.data.worlds.new("PMU_RevWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    sun_d = bpy.data.lights.new("PMU_RevSun", "SUN")
    sun_d.energy = 2.8
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("PMU_RevSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(10.0, 10.0, -0.22))
    g = bpy.context.active_object
    g.name = "PMU_RevGround"
    m = bpy.data.materials.new("PMU_RevGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.31, 0.25, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g.data.materials.append(m)
    return sc


def set_cam(sc, loc, target, lens=28, ortho_scale=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("PMU_RevCam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("PMU_RevCam")
    cd.clip_start = 0.1
    cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    c = bpy.data.objects.new("PMU_RevCam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = c


def render_view(sc, path, loc, target, lens=28, ortho_scale=None):
    set_cam(sc, loc, target, lens=lens, ortho_scale=ortho_scale)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", path)


def apply_z_cutaway(z_cut):
    """Slice all building meshes in memory above z_cut so floor plan interiors are crystal clear."""
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.name.startswith("PMU2_"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(
            bm,
            geom=geom,
            plane_co=(0.0, 0.0, z_cut),
            plane_no=(0.0, 0.0, 1.0),
            clear_outer=True,
            clear_inner=False,
        )
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    blend_path = os.path.abspath(argv[0])
    out_ext = os.path.abspath(argv[1])
    out_int = os.path.abspath(argv[2])
    part = argv[3] if len(argv) > 3 else "all"
    os.makedirs(out_ext, exist_ok=True)
    os.makedirs(out_int, exist_ok=True)

    ext_views = {
        "matched_south_tower.png": ((14.15, -70.0, 6.2), (14.15, -42.0, 10.6), 34),
        "matched_east_terrace.png": ((31.0, -56.0, 2.5), (32.5, -37.0, 6.8), 26),
        "matched_sw_oblique.png": ((-48.0, -64.0, 4.2), (-8.0, -40.0, 7.5), 26),
        "matched_west_tower.png": ((-68.0, 16.0, 6.5), (-37.0, 18.0, 8.0), 30),
        "matched_north_ballroom.png": ((-6.0, 92.0, 7.5), (-6.0, 57.0, 7.5), 32),
        "matched_east_grant.png": ((90.0, -26.0, 6.5), (58.0, -25.0, 7.5), 32),
        "matched_east_courtyard.png": ((48.0, 18.0, 14.0), (19.0, -10.0, 6.5), 26),
        "matched_nw_oblique.png": ((-66.0, 78.0, 24.0), (-15.0, 38.0, 9.0), 28),
        "matched_roof_aerial.png": ((10.0, -85.0, 115.0), (10.0, 8.0, 10.0), 32),
    }

    int_views_1 = {
        "int_great_hall_north.png": ((14.15, -40.2, 5.45), (14.15, -26.0, 7.5), 22),
        "int_great_hall_south.png": ((14.15, -23.0, 9.45), (14.15, -41.5, 7.2), 22),
        "int_grand_stair_mezzanine.png": ((14.15, -19.2, 5.55), (14.15, -12.5, 7.2), 22),
        "int_vaulted_concourse.png": ((4.5, -18.6, 5.45), (-22.0, -18.6, 5.3), 24),
        "int_west_main_lounge.png": ((-14.0, -30.5, 5.45), (-32.0, -35.5, 5.2), 24),
        "int_east_main_lounge.png": ((23.0, -30.0, 5.45), (36.5, -34.0, 5.2), 24),
        "int_8eleven_bar.png": ((48.5, -23.5, 5.45), (53.5, -13.8, 5.5), 22),
        "int_south_ballroom.png": ((-12.0, 17.5, 5.80), (10.0, 33.5, 7.0), 22),
        "int_north_ballroom.png": ((-14.0, 41.0, 5.80), (10.0, 52.0, 7.0), 22),
    }
    int_views_2 = {
        "int_ground_stained_glass.png": ((14.15, -25.2, 1.55), (14.15, -20.3, 1.95), 24),
        "int_ground_fireside_market.png": ((-2.5, -36.5, 1.75), (-2.5, -27.2, 1.65), 24),
        "int_ground_hail_purdue.png": ((-19.5, -34.5, 1.75), (-33.5, -30.4, 1.65), 22),
        "int_ground_terrace_dining.png": ((23.5, -31.5, 1.75), (38.5, -35.5, 1.65), 24),
        "int_ground_nw_rooms.png": ((-23.4, 18.0, 1.75), (-23.4, 48.0, 1.65), 22),
        "int_ground_rack_and_roll.png": ((-4.0, 20.0, 1.75), (-4.0, 48.0, 1.55), 22),
        "int_f2_degas_corridor.png": ((22.5, -22.5, 9.75), (40.0, -22.5, 9.65), 22),
        "int_second_anniversary.png": ((24.0, -31.8, 9.75), (38.0, -31.8, 9.65), 24),
        "int_ground_marketplace_stalls.png": ((4.5, -6.5, 1.75), (14.2, -5.5, 1.70), 22),
        "int_main_lounge_sw_pier.png": ((0.5, -36.5, 5.45), (-14.5, -40.5, 5.8), 24),
        "int_f3_room320.png": ((14.15, -30.5, 14.55), (14.15, -41.5, 14.8), 22),
    }

    if part == "r04ext":
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=1000, res_y=640, samples=18, exposure=-0.25)
        for fn in ["matched_south_tower.png", "matched_east_terrace.png", "matched_east_courtyard.png", "matched_nw_oblique.png", "matched_roof_aerial.png"]:
            loc, tgt, lens = ext_views[fn]
            render_view(sc, os.path.join(out_ext, fn), loc, tgt, lens=lens)

    if part == "r04probes":
        all_int = {**int_views_1, **int_views_2}
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=960, res_y=600, samples=16, exposure=0.05)
        sc.cycles.adaptive_threshold = 0.08
        for fn in ["int_main_lounge_sw_pier.png", "int_f3_room320.png", "int_ground_nw_rooms.png", "int_ground_marketplace_stalls.png", "int_great_hall_north.png", "int_ground_fireside_market.png"]:
            loc, tgt, lens = all_int[fn]
            render_view(sc, os.path.join(out_int, fn), loc, tgt, lens=lens)

    if part in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=1000, res_y=640, samples=18, exposure=-0.25)
        for fn, (loc, tgt, lens) in ext_views.items():
            render_view(sc, os.path.join(out_ext, fn), loc, tgt, lens=lens)

    if part in ("all", "int1"):
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=960, res_y=600, samples=16, exposure=0.05)
        sc.cycles.adaptive_threshold = 0.08
        for fn, (loc, tgt, lens) in int_views_1.items():
            render_view(sc, os.path.join(out_int, fn), loc, tgt, lens=lens)

    if part in ("all", "int2"):
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=960, res_y=600, samples=16, exposure=0.05)
        sc.cycles.adaptive_threshold = 0.08
        for fn, (loc, tgt, lens) in int_views_2.items():
            render_view(sc, os.path.join(out_int, fn), loc, tgt, lens=lens)

    if part in ("upd1", "upd2", "r04int"):
        upd_1 = ["int_great_hall_north.png", "int_great_hall_south.png", "int_west_main_lounge.png", "int_east_main_lounge.png", "int_8eleven_bar.png"]
        upd_2 = ["int_ground_stained_glass.png", "int_ground_fireside_market.png", "int_f2_degas_corridor.png", "int_second_anniversary.png", "int_f3_room320.png"]
        r04_k = [
            "int_great_hall_north.png", "int_main_lounge_sw_pier.png", "int_ground_marketplace_stalls.png",
            "int_ground_fireside_market.png", "int_ground_nw_rooms.png", "int_f3_room320.png",
            "int_8eleven_bar.png", "int_north_ballroom.png", "int_grand_stair_mezzanine.png",
        ]
        all_int = {**int_views_1, **int_views_2}
        keys = upd_1 if part == "upd1" else (upd_2 if part == "upd2" else r04_k)
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        sc = setup_render(res_x=960, res_y=600, samples=16, exposure=0.05)
        sc.cycles.adaptive_threshold = 0.08
        for fn in keys:
            loc, tgt, lens = all_int[fn]
            render_view(sc, os.path.join(out_int, fn), loc, tgt, lens=lens)

    if part in ("all", "cut"):
        cutaways = [
            ("cutaway_ground_floor.png", 3.15),
            ("cutaway_first_floor.png", 7.35),
            ("cutaway_second_floor.png", 11.75),
        ]
        for fn, z_cut in cutaways:
            bpy.ops.wm.open_mainfile(filepath=blend_path)
            for o in bpy.data.objects:
                if o.type == "LIGHT" and o.name.startswith("PMU2_Lt_"):
                    o.data.energy = 0.0
            sc = setup_render(res_x=1000, res_y=1000, samples=12, exposure=-0.25)
            apply_z_cutaway(z_cut)
            render_view(sc, os.path.join(out_int, fn), (10.0, 8.0, 120.0), (10.0, 8.0, z_cut - 1.5), ortho_scale=118.0)


if __name__ == "__main__":
    main()
