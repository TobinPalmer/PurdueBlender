"""Cycles Review Render Suite for Frieda Parker Hall (PKRF, FID 409).

- Exterior views: Neutral physical sky (MULTIPLE_SCATTERING, bg=0.16, AgX Base Contrast, exposure=0.0).
- Interior views: 100% NATIVE invisible Cycles lighting inside the .blend ONLY (ZERO added review lights!).
- Cutaways: Crisp orthographic horizontal bisected floor plans.

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python audit/frieda_parker_hall/second_pass/scripts/render_fph_review.py -- --out audit/frieda_parker_hall/second_pass/revision_r01/renders --only ext_01,ext_03 < /dev/null
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSET_REL = "modular/buildings/frieda_parker_hall.blend"

def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    out = "audit/frieda_parker_hall/second_pass/revision_r01/renders"
    only = None
    samples = 24
    res_w, res_h = 840, 560
    for i, a in enumerate(argv):
        if a == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
        elif a == "--only" and i + 1 < len(argv):
            only = [s.strip() for s in argv[i + 1].split(",") if s.strip()]
        elif a == "--samples" and i + 1 < len(argv):
            samples = int(argv[i + 1])
        elif a == "--res" and i + 1 < len(argv):
            w, h = argv[i + 1].split("x")
            res_w, res_h = int(w), int(h)
    return out, only, samples, res_w, res_h


def setup_cycles(scene, samples=32, w=840, h=560):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0


def setup_sky(scene, sun_elev_deg=38.0, sun_rot_deg=135.0, bg_strength=0.16):
    w = scene.world or bpy.data.worlds.new("ReviewWorld")
    scene.world = w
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
    sky.air_density = 1.2
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    """Neutral review ground pad strictly below site paving (Z = -0.08) so exteriors don't float in void."""
    mesh = bpy.data.meshes.new("_RevGround")
    bm = bmesh.new()
    s = 220.0
    vs = [bm.verts.new((-s, -s, -0.08)), bm.verts.new((s, -s, -0.08)),
          bm.verts.new((s, s, -0.08)), bm.verts.new((-s, s, -0.08))]
    bm.faces.new(vs)
    bm.to_mesh(mesh); bm.free()
    m = bpy.data.materials.new("_RevGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    mesh.materials.append(m)
    o = bpy.data.objects.new("_RevGround", mesh)
    scene.collection.objects.link(o)
    return o


def aim_cam(cam_obj, loc, target, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0


def render_cutaway(scene, cam_obj, out_path, z_cut, cx, cy, ortho_scale):
    """Bisect all building meshes cleanly at z_cut for crisp orthographic floor-plan visualization."""
    # Duplicate scene objects into temporary sliced copies, hide originals
    col = bpy.data.collections["Asset_frieda_parker_hall"]
    orig_states = []
    temp_objs = []
    cut_mat = bpy.data.materials.new("_CutCapMat")
    cut_mat.use_nodes = True
    cut_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1.0)

    for o in list(col.objects):
        if o.type != 'MESH':
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zmin = min(v.z for v in bb)
        zmax = max(v.z for v in bb)
        orig_states.append((o, o.hide_render))
        if zmin >= z_cut - 0.01:
            o.hide_render = True
        elif zmax > z_cut + 0.01:
            o.hide_render = True
            me = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me)
            # Transform to world, bisect at z_cut, transform back
            bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=o.matrix_world.inverted(), verts=bm.verts)
            bm.to_mesh(me); bm.free()
            to = bpy.data.objects.new("_TmpCut_" + o.name, me)
            to.matrix_world = o.matrix_world
            scene.collection.objects.link(to)
            temp_objs.append(to)

    setup_sky(scene, sun_elev_deg=65.0, sun_rot_deg=140.0, bg_strength=0.18)
    aim_cam(cam_obj, (cx, cy, z_cut + 45.0), (cx, cy, z_cut - 2.0), ortho_scale=ortho_scale)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

    # Restore originals & delete temp sliced meshes
    for o, hr in orig_states:
        o.hide_render = hr
    for to in temp_objs:
        me = to.data
        bpy.data.objects.remove(to, do_unlink=True)
        bpy.data.meshes.remove(me)


def main():
    out_rel, only, samples, res_w, res_h = parse_args()
    out_abs = os.path.abspath(out_rel)
    os.makedirs(out_abs, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_REL))
    scene = bpy.context.scene
    setup_cycles(scene, samples=samples, w=res_w, h=res_h)
    add_ground_plane(scene)

    cam_data = bpy.data.cameras.new("_ReviewCamData")
    cam_obj = bpy.data.objects.new("_ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # (key, kind, loc, target, lens_or_ortho, sun_elev, sun_rot, bg_str, exposure)
    views = [
        # --- EXTERIORS (Neutral Physical Daylight: MULTIPLE_SCATTERING, bg=0.16, exposure=0.0) ---
        ("ext_01_east_hero_n59",     "ext", ( 56.0,   1.5,  5.5), (16.0,   2.5, 11.5), 26.0, 36.0,  55.0, 0.16, 0.0),
        ("ext_02_ne_corner_g2",      "ext", ( 46.0,  72.0,  4.8), (12.0,  24.0, 11.5), 28.0, 34.0,  45.0, 0.16, 0.0),
        ("ext_03_courtyard_g4",      "ext", (-22.0, -34.0,  4.5), ( 3.0,  -4.0, 11.0), 22.0, 38.0, 215.0, 0.16, 0.0),
        ("ext_04_se_corner_sv04",    "ext", ( 44.0, -72.0,  4.8), (14.0, -24.0, 11.5), 28.0, 36.0, 130.0, 0.16, 0.0),
        ("ext_05_west_end_sv08",     "ext", (-64.0,  11.0,  5.5), (-32.0, 13.0, 11.5), 28.0, 36.0, 240.0, 0.16, 0.0),
        ("ext_06_nw_oblique",        "ext", (-32.0,  58.0,  8.0), ( -6.0, 22.0, 11.5), 26.0, 36.0, 295.0, 0.16, 0.0),
        ("ext_07_entry_closeup_sv12","ext", ( 37.5,   9.5,  2.4), ( 20.5,  9.5,  5.0), 28.0, 36.0,  60.0, 0.16, 0.0),
        ("ext_08_roof_ortho",        "ortho",(-5.0,   0.0, 90.0), ( -5.0,  0.0, 22.0), 152.0, 52.0, 130.0, 0.16, 0.0),
        ("ext_09_aerial_se",         "ext", ( 78.0, -72.0, 52.0), ( -2.0,  0.0, 10.0), 32.0, 42.0, 115.0, 0.16, 0.0),
        ("ext_10_aerial_nw",         "ext", (-72.0,  78.0, 52.0), ( -2.0,  0.0, 10.0), 32.0, 42.0, 295.0, 0.16, 0.0),
        ("ext_11_tower_top_close",   "ext", ( 34.0,  -4.0, 22.0), ( 17.5,  6.5, 22.8), 32.0, 38.0,  65.0, 0.16, 0.0),
        ("ext_12_west_1f_close",     "ext", (-44.0,  28.0,  3.2), (-26.0, 18.0,  2.4), 28.0, 36.0, 275.0, 0.16, 0.0),

        # --- INTERIORS (100% NATIVE INVISIBLE LIGHTING ONLY — ZERO ADDED REVIEW LIGHTS!) ---
        ("int_01_lobby_desk_g7",     "int", ( 19.8,  10.8,  1.65), (14.2,  22.5,  1.55), 20.0, 30.0,  60.0, 0.08, 0.0),
        ("int_02_lobby_game_kitchen","int", ( 20.2,  24.2,  1.65), (17.0,  36.0,  1.45), 22.0, 30.0,  60.0, 0.08, 0.0),
        ("int_03_chick_fil_a",       "int", (-28.5,   7.4,  1.65), (-19.5, 15.2,  1.85), 22.0, 36.0, 195.0, 0.10, 0.0),
        ("int_04_jersey_mikes",      "int", (-10.2,   7.4,  1.65), ( -2.0, 15.2,  1.85), 22.0, 36.0, 195.0, 0.10, 0.0),
        ("int_05_south_commons",     "int", ( 20.5,  -7.0,  1.65), (13.0, -18.5,  1.50), 20.0, 32.0, 115.0, 0.10, 0.0),
        ("int_06_sky_lounge_g9",     "int", ( 16.5,   8.8, 13.05), ( 22.0, 10.6, 13.00), 18.0, 30.0,  75.0, 0.10, 0.0),
        ("int_07_sky_bridge",        "int", ( 13.4,  -3.6, 13.05), ( 12.6,  4.8, 12.85), 20.0, 34.0, 105.0, 0.10, 0.0),
        ("int_08_exposed_stairwell", "int", (  9.6,  -5.4, 13.10), (  6.2, -8.8, 12.10), 18.0, 34.0, 225.0, 0.10, 0.0),
        ("int_09_semi_suite_bedroom","int", ( 17.35, 16.0, 13.05), ( 21.2, 15.8, 12.40), 18.0, 32.0,  80.0, 0.10, 0.0),
        ("int_10_semi_suite_bath",   "int", ( 16.7,  16.0, 13.05), ( 15.1, 16.4, 12.60), 17.0, 32.0,  80.0, 0.08, 0.0),
        ("int_11_corner_suite_living","int",( 21.0,  43.8, 13.05), ( 16.8, 46.2, 12.60), 20.0, 32.0,  65.0, 0.10, 0.0),
        ("int_12_f1_public_bath",    "int", (  8.8, -28.4,  1.65), (  9.4, -35.8,  1.35), 20.0, 30.0, 120.0, 0.06, 0.0),
        ("int_13_semi_suite_reverse","int", ( 21.3,  16.0, 13.05), ( 16.8, 16.0, 12.60), 18.0, 32.0,  80.0, 0.10, 0.0),
        ("int_14_f1_study_room2",    "int", ( 20.5, -39.0,  1.65), ( 16.8, -42.5,  1.35), 20.0, 32.0, 115.0, 0.08, 0.0),

        # --- ORTHOGRAPHIC BISECTED FLOOR-PLAN CUTAWAYS ---
        ("cut_01_floor1_plan",       "cut",  2.40,  (-5.5, 0.5), 152.0, 65.0, 140.0, 0.18, 0.0),
        ("cut_02_floor4_plan",       "cut", 13.60,  (-5.5, 0.5), 152.0, 65.0, 140.0, 0.18, 0.0),
    ]

    for v in views:
        key, kind = v[0], v[1]
        if only and not any(key.startswith(o) or key == o for o in only):
            continue
        out_file = os.path.join(out_abs, f"{key}.png")
        print(f"Rendering {key} -> {out_file} ...")
        if kind == "cut":
            _, _, z_cut, (cx, cy), osc, _, _, _, exp = v
            scene.view_settings.exposure = exp
            render_cutaway(scene, cam_obj, out_file, z_cut, cx, cy, osc)
        elif kind == "ortho":
            _, _, loc, tgt, osc, se, sr, bgs, exp = v
            setup_sky(scene, se, sr, bgs)
            scene.view_settings.exposure = exp
            aim_cam(cam_obj, loc, tgt, ortho_scale=osc)
            scene.render.filepath = out_file
            bpy.ops.render.render(write_still=True)
        else:
            _, _, loc, tgt, lens, se, sr, bgs, exp = v
            setup_sky(scene, se, sr, bgs)
            scene.view_settings.exposure = exp
            aim_cam(cam_obj, loc, tgt, lens=lens)
            scene.render.filepath = out_file
            bpy.ops.render.render(write_still=True)
    print("DONE rendering review suite.")


if __name__ == "__main__":
    main()
