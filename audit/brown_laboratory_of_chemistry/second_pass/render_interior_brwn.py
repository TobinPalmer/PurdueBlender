"""
100% Native-Lighting Interior & Cutaway Review Renderer for Brown Laboratory of Chemistry (BRWN)
================================================================================================
Renders 14 high-resolution views (9 eye-level native-lit interior perspectives + 5 orthographic
floor-plan cutaways F01..F05) using ONLY the asset's own built-in architectural area lights +
neutral outdoor daylight sky (ZERO injected studio fill lights!).
"""

import os
import sys
import math
import argparse
import bpy
from mathutils import Vector

ROT_RAD = math.radians(0.49207)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)


def uvz(u, v, z):
    return Vector((u * COS_R - v * SIN_R, u * SIN_R + v * COS_R, z))


def setup_cycles(sc, res, samples):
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
    sc.cycles.transmission_bounces = 4
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.render.resolution_x = res
    sc.render.resolution_y = int(res * 0.62)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Base Contrast"
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    # Neutral exterior daylight sky + sun for realistic sunlight through exterior windows
    w = bpy.data.worlds.new("BRWN_IntReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    sun_d = bpy.data.lights.new("BRWN_ReviewSun", "SUN")
    sun_d.energy = 2.4
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("BRWN_ReviewSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(35))


def render_cam(sc, out_path, loc_uvz, tgt_uvz, lens=24.0, ortho_scale=None, clip_start=0.05):
    cd = bpy.data.cameras.new("BRWN_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 500.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new("BRWN_Cam", cd)
    sc.collection.objects.link(co)
    p0 = uvz(*loc_uvz)
    p1 = uvz(*tgt_uvz)
    co.location = p0
    d = p1 - p0
    if abs(d.normalized().z) > 0.999:
        co.rotation_euler = (0.0, 0.0, ROT_RAD)
    else:
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("out_dir")
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--ext-probes-dir", default="")
    a = ap.parse_args(argv)

    out_dir = os.path.abspath(a.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    sc = bpy.context.scene
    setup_cycles(sc, a.res, a.samples)

    if a.ext_probes_dir:
        pdir = os.path.abspath(a.ext_probes_dir)
        os.makedirs(pdir, exist_ok=True)
        bpy.ops.mesh.primitive_plane_add(size=360.0, location=(0.0, 0.0, -0.02))
        g = bpy.context.active_object
        g.name = "BRWN_ProbeGround"
        ext_probes = [
            ("ext_nw_bridge_pilotis",    (-62.0, +24.0, 3.2),  (-45.0, +6.0, 7.5),   28.0),
            ("ext_north_portico",        (+6.0,  +38.0, 4.5),  (+6.0,  +16.3, 8.2),  28.0),
            ("ext_south_portico",        (+14.0, -39.0, 4.2),  (+2.0,  -16.4, 8.0),  28.0),
            ("ext_north_crown_closeup",  (-12.0, +31.0, 12.0), (-5.0,  +16.3, 17.5), 35.0),
            ("ext_east_wing_cryogen",    (+68.0, +23.0, 3.5),  (+52.0, +7.0, 8.5),   28.0),
        ]
        for name, loc, tgt, lens in ext_probes:
            render_cam(sc, os.path.join(pdir, f"{name}.png"), loc, tgt, lens=lens)
            print(f"rendered ext probe: {name}")
        bpy.data.objects.remove(g, do_unlink=True)

    # 9 Eye-Level 100% Native-Lit Interior Perspectives covering EVERY major space type!
    persp_views = [
        # 1. Floor 1 North Main Entrance Lobby & Herbert C. Brown 1979 Nobel Prize Showcase
        ("int_f1_nobel_lobby",      (+3.4, +14.2, 1.65), (+6.6, +6.8, 1.45), 24.0),
        # 2. Floor 1 Central Spine Corridor looking East (elevators, doors, plaques, EXIT signs!)
        ("int_f1_spine_corridor",   (-16.0, 0.0, 1.65),  (+12.0, 0.0, 1.55), 24.0),
        # 3. Floor 1 Chemistry Research Lab (Bay 2 North: island benches, reagent racks, fume hoods, stools!)
        ("int_f1_chem_lab",         (-14.2, +3.2, 1.65), (-8.5, +11.8, 1.35), 22.0),
        # 4. Open-Shaft Switchback Stairwell (West Stairwell H looking up from Floor 1 landing!)
        ("int_west_stairwell",      (-35.4, -2.2, 1.55), (-34.2, -7.8, 4.20), 20.0),
        # 5. Floor 2 Wetherill Bridge Chemistry Main Office (sunlit concrete-fin windows!)
        ("int_f2_bridge_office",    (-38.5, +6.6, 5.50), (-51.5, +3.8, 5.10), 22.0),
        # 6. Floor 3 Central Instrument Facility 3154 (3 Bruker Ascend 500 NMR Cryostats + workstations!)
        ("int_f3_nmr_facility",     (+9.2, +3.2, 9.35),  (+16.2, +11.4, 9.00), 22.0),
        # 7. Floor 3 Simpson Laser Lab 3184 (East wing optical table & windows!)
        ("int_f3_laser_lab",        (+49.5, +2.6, 9.35), (+53.8, +6.2, 8.95), 22.0),
        # 8. Floor 4 Sunlit Wetherill Bridge Large Conference Room 4100
        ("int_f4_bridge_conf",      (-54.8, +6.5, 13.20), (-41.5, +4.4, 12.60), 22.0),
        # 9. Floor 5 Top-Floor Research Chemistry Lab & Fume Hoods
        ("int_f5_research_lab",     (+23.2, +3.2, 17.05), (+31.0, +11.5, 16.65), 22.0),
    ]
    for name, loc, tgt, lens in persp_views:
        render_cam(sc, os.path.join(out_dir, f"{name}.png"), loc, tgt, lens=lens)
        print(f"rendered interior: {name}")

    # 5 Sunlit Orthographic Floor-Plan Cutaways (Floors 1 through 5!)
    # Use camera clip_start cleanly slicing ~2.55 m above each floor (just below acoustic ceiling!)
    sc.render.resolution_x = a.res
    sc.render.resolution_y = int(a.res * 0.45)
    for fl in range(5):
        zf = fl * 3.85
        cam_z = 35.0
        cut_z = zf + 2.65
        clip_s = cam_z - cut_z
        render_cam(sc, os.path.join(out_dir, f"cutaway_floor_{fl+1}.png"),
                   (0.0, 0.0, cam_z), (0.0, 0.0, zf), ortho_scale=116.0, clip_start=clip_s)
        print(f"rendered cutaway: cutaway_floor_{fl+1}")


if __name__ == "__main__":
    main()
