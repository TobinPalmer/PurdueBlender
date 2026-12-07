"""Render interior review set for Purdue Armory using 100% NATIVE lighting inside armory.blend!

Opens the exact saved modular/buildings/armory.blend, sets up neutral daylight sky + sun
(ZERO external injected interior lights — relies purely on the 25 built-in architectural lights
inside Asset_armory!), and renders all interior perspectives + 3 orthographic floor-plan cutaways.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

CX = -9.7972
X0, X1 = -35.2351, 15.6408
Y0, Y1 = -43.9673, 44.6450
Y_HH = Y0 + 13.80


def setup_render(res_x=1000, res_y=640, samples=16):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = -0.15

    w = bpy.data.worlds.new("AR_IntReviewWorld")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.68, 0.78, 0.90, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    sun_d = bpy.data.lights.new("INT_Sun", "SUN")
    sun_d.energy = 2.6
    sun_d.angle = math.radians(2.5)
    sun = bpy.data.objects.new("INT_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))
    return sc


def set_cam(sc, loc, target, lens=24, ortho=None, clip_start=0.1):
    for o in list(bpy.data.objects):
        if o.name.startswith("INT_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("INT_Cam")
    cd.clip_start = clip_start
    cd.clip_end = 500.0
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    co = bpy.data.objects.new("INT_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("out_dir")
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=16)
    a = ap.parse_args(argv)

    out_abs = os.path.abspath(a.out_dir)
    os.makedirs(out_abs, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    sc = setup_render(a.res, int(a.res * 0.64), a.samples)

    # All eye-level interior views rendered with 100% NATIVE lighting inside Asset_armory!
    eye_views = [
        ("int_drill_hall_hero",         (CX - 11.5, Y_HH + 6.5, 2.2), (CX + 3.0, 34.0, 6.2), 20),
        ("int_drill_hall_from_balcony", (CX - 6.0, Y_HH + 2.8, 6.65), (CX + 2.5, 32.0, 3.8), 21),
        ("int_drill_hall_north_end",    (CX - 3.5, 18.0, 2.4),        (CX + 2.5, Y1 - 0.5, 5.8), 21),
        ("int_drill_hall_south_balcony",(CX + 9.5, 18.0, 2.4),        (CX - 1.5, Y_HH + 1.0, 6.5), 22),
        ("int_main_lobby",              (CX - 0.6, Y0 + 3.1, 2.6),    (CX + 0.8, Y_HH + 6.0, 2.4), 21),
        ("int_l1_corridor_west",        (-14.2, Y_HH - 3.15, 2.55),   (-31.5, Y_HH - 3.15, 2.35), 21),
        ("int_west_stairwell",          (X0 + 4.2, Y_HH - 3.85, 2.35),(X0 + 1.1, Y_HH - 1.2, 4.4), 19),
        ("int_classroom_101",           (X0 + 1.4, Y_HH - 5.2, 2.55), (X0 + 8.5, Y0 + 1.8, 2.2), 21),
        ("int_level2_foyer",            (CX - 1.8, Y0 + 1.6, 6.65),   (CX + 1.2, Y_HH + 14.0, 6.4), 21),
        ("int_level2_wardroom",         (X1 - 8.5, Y_HH - 5.2, 6.65), (X1 - 1.5, Y0 + 1.8, 6.4), 21),
    ]
    for nm, loc, tgt, lens in eye_views:
        out_p = os.path.join(out_abs, nm + ".png")
        if os.path.exists(out_p):
            print("skipping existing interior:", nm)
            continue
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print("rendered interior:", nm)

    sc.render.resolution_x = a.res
    sc.render.resolution_y = int(a.res * 0.72)
    cut_views = [
        ("cutaway_level1_headhouse", (CX, Y0 + 7.5), 35.0, 35.0 - 4.10, 54.0),
        ("cutaway_level2_headhouse", (CX, Y0 + 8.5), 35.0, 35.0 - 8.40, 54.0),
        ("cutaway_drill_hall_plan",  (CX, 4.0),      60.0, 60.0 - 9.20, 96.0),
    ]
    for nm, (cx_v, cy_v), cz, cstart, oscale in cut_views:
        out_p = os.path.join(out_abs, nm + ".png")
        if os.path.exists(out_p):
            print("skipping existing cutaway:", nm)
            continue
        set_cam(sc, (cx_v, cy_v, cz), (cx_v, cy_v, 0.0), ortho=oscale, clip_start=cstart)
        sc.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        print("rendered cutaway:", nm)


if __name__ == "__main__":
    main()
