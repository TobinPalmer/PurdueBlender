"""Cycles Review Render Suite for Phi Gamma Delta (FIJI — 640 N. Russell St., FID 787).
- Exteriors: Neutral physical sky (MULTIPLE_SCATTERING, bg=0.16, AgX Base Contrast, exposure=0.0).
- Interiors: 100% NATIVE invisible Cycles AREA lighting inside the .blend ONLY (ZERO added review lights!).
- Cutaways: 4 crisp orthographic bisected floor plans (BSMT, F1, F2, F3).
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSET_REL = "modular/buildings/massing_house_301837281_58ead22.blend"
OX, OY = -442.7198, 397.6231
THETA = math.radians(0.6431)
U_VEC = Vector((math.cos(THETA), math.sin(THETA), 0.0))
V_VEC = Vector((-math.sin(THETA), math.cos(THETA), 0.0))
ORIGIN = Vector((OX, OY, 0.0))

def uvz(u, v, z):
    return ORIGIN + U_VEC * u + V_VEC * v + Vector((0.0, 0.0, z))

def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    out = "audit/massing_house_301837281_58ead22/second_pass/revision_r01/renders"
    only = None
    samples = 24
    w, h = 840, 560
    for i, a in enumerate(argv):
        if a == "--out" and i + 1 < len(argv): out = argv[i + 1]
        elif a == "--only" and i + 1 < len(argv): only = [s.strip() for s in argv[i + 1].split(",") if s.strip()]
        elif a == "--samples" and i + 1 < len(argv): samples = int(argv[i + 1])
    return out, only, samples, w, h

def setup_cycles(scene, samples=24, w=840, h=560):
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
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - Base Contrast'
    except Exception: scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0

def setup_sky(scene, sun_elev_deg=36.0, sun_rot_deg=135.0, bg_strength=0.16):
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

def add_ground(scene):
    """Outer site lawn strictly OUTSIDE the building footprint (hollow cutout so basement & stairwells NEVER show grass!)."""
    me = bpy.data.meshes.new("_RevGround")
    bm = bmesh.new()
    s = 140.0
    u0, u1, v0, v1 = -0.2, 25.4, -13.2, 25.9
    strips = [
        (-s, u0, -s,  s),   # West lawn
        (u1,  s, -s,  s),   # East lawn
        (u0, u1, -s, v0),   # South lawn
        (u0, u1, v1,  s),   # North lawn
    ]
    for xa, xb, ya, yb in strips:
        vs = [bm.verts.new(uvz(xa, ya, -0.09)), bm.verts.new(uvz(xb, ya, -0.09)),
              bm.verts.new(uvz(xb, yb, -0.09)), bm.verts.new(uvz(xa, yb, -0.09))]
        bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_RevGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.17, 0.08, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    o = bpy.data.objects.new("_RevGround", me)
    scene.collection.objects.link(o)
    return o

def aim_cam(cam_obj, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    loc = uvz(*loc_uvz)
    tgt = uvz(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 400.0

def render_cutaway(scene, cam_obj, out_path, z_cut, cu, cv, osc):
    col = bpy.data.collections["Asset_massing_house_301837281_58ead22"]
    orig_states, temp_objs = [], []
    for o in list(col.objects):
        if o.type != 'MESH': continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zmin, zmax = min(v.z for v in bb), max(v.z for v in bb)
        orig_states.append((o, o.hide_render))
        if zmin >= z_cut - 0.01:
            o.hide_render = True
        elif zmax > z_cut + 0.01:
            o.hide_render = True
            me = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=o.matrix_world.inverted(), verts=bm.verts)
            bm.to_mesh(me); bm.free()
            to = bpy.data.objects.new("_TmpCut_" + o.name, me)
            to.matrix_world = o.matrix_world
            scene.collection.objects.link(to)
            temp_objs.append(to)
    grd = bpy.data.objects.get("_RevGround")
    if grd is not None:
        orig_states.append((grd, grd.hide_render))
        if z_cut < 0.0:
            grd.hide_render = True
    setup_sky(scene, 65.0, 140.0, 0.18)
    aim_cam(cam_obj, (cu, cv, z_cut + 40.0), (cu, cv, z_cut - 2.0), ortho_scale=osc)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    for o, hr in orig_states: o.hide_render = hr
    for to in temp_objs:
        me = to.data
        bpy.data.objects.remove(to, do_unlink=True)
        bpy.data.meshes.remove(me)

def main():
    out_rel, only, samples, w, h = parse_args()
    out_abs = os.path.abspath(out_rel)
    os.makedirs(out_abs, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_REL))
    scene = bpy.context.scene
    setup_cycles(scene, samples=samples, w=w, h=h)
    add_ground(scene)
    cam_obj = bpy.data.objects.new("_ReviewCam", bpy.data.cameras.new("_ReviewCamData"))
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = [
        # --- EXTERIORS (Matched 1:1 to sv_01..sv_09 & Esri Aerial!) ---
        ("ext_01_west_hero_sv02",     "ext", (-24.0,  -4.0,  2.8), ( 6.0,  8.0,  4.8), 26.0, 36.0, 235.0, 0.16),
        ("ext_02_nw_corner_sv05",     "ext", (-24.0,  46.0,  3.2), ( 8.0, 16.0,  5.0), 28.0, 36.0, 305.0, 0.16),
        ("ext_03_north_stadium_sv07", "ext", ( 12.0,  50.0,  2.8), (12.0, 18.0,  5.2), 28.0, 36.0, 350.0, 0.16),
        ("ext_04_ne_east_sv08",       "ext", ( 48.0,  46.0,  3.5), (18.0, 16.0,  5.2), 28.0, 36.0,  45.0, 0.16),
        ("ext_05_sw_addition_sv04",   "ext", (-22.0, -32.0,  2.6), ( 9.0, -5.0,  4.2), 26.0, 36.0, 210.0, 0.16),
        ("ext_06_south_portal_close", "ext", ( 13.0, -28.0,  2.4), (13.0,-12.5,  3.2), 30.0, 36.0, 175.0, 0.16),
        ("ext_07_se_east_addition",   "ext", ( 44.0, -30.0,  3.8), (15.0, -2.0,  4.5), 26.0, 36.0, 130.0, 0.16),
        ("ext_08_west_portal_close",  "ext", (-12.5,  12.7,  2.2), ( 0.0, 12.7,  3.2), 28.0, 36.0, 255.0, 0.16),
        ("ext_09_roof_ortho",         "ortho",(11.5,   6.0, 65.0), (11.5,  6.0,  5.0), 64.0, 52.0, 140.0, 0.16),
        ("ext_10_aerial_sw",          "ext", (-36.0, -34.0, 28.0), (10.0,  6.0,  4.5), 32.0, 42.0, 225.0, 0.16),

        # --- INTERIORS (100% NATIVE INVISIBLE LIGHTING ONLY — ZERO ADDED LIGHTS!) ---
        ("int_01_f1_living_room",     "int", (  2.2,  16.0,  1.55), (10.8, 22.0,  1.45), 20.0, 34.0, 260.0, 0.10),
        ("int_02_f1_library",         "int", ( 22.2,  16.2,  1.55), (13.5, 22.2,  1.45), 20.0, 34.0,  40.0, 0.10),
        ("int_03_f1_entry_stair",     "int", (  1.6,  12.5,  1.55), ( 9.5, 12.6,  1.70), 20.0, 34.0, 255.0, 0.10),
        ("int_04_f1_dining_hall",     "int", (  9.6,   9.4,  1.55), ( 3.2, -1.5,  1.35), 20.0, 34.0, 225.0, 0.10),
        ("int_05_f1_kitchen",         "int", ( 13.6,   2.4,  1.55), (18.5,  9.2,  1.35), 20.0, 34.0, 115.0, 0.08),
        ("int_06_f1_brotherhood",     "int", (  1.8, -11.5,  1.65), ( 9.8, -8.4,  1.55), 20.0, 34.0, 220.0, 0.10),
        ("int_07_f1_crowder_study",   "int", ( 15.6, -11.8,  1.65), (19.6, -5.6,  1.45), 20.0, 34.0, 145.0, 0.10),
        ("int_08_f2_community_bath",  "int", ( 19.2,   1.0,  5.20), (19.6,  8.8,  4.95), 18.0, 34.0, 110.0, 0.08),
        ("int_09_f2_brother_suite",   "int", (  4.0,   6.8,  5.20), ( 1.0, 10.2,  4.75), 18.0, 34.0, 255.0, 0.10),
        ("int_10_f3_corridor_stair",  "int", (  5.5,  10.3,  7.90), ( 8.4, 13.8,  7.55), 18.0, 34.0, 255.0, 0.08),
        ("int_11_bsmt_chapter_hall",  "int", ( 22.8,  16.5, -1.50), (11.5, 20.2, -1.60), 20.0, 34.0,  45.0, 0.05),
        ("int_12_bsmt_billiards_rec", "int", ( 11.2, -11.2, -1.50), ( 4.8, -6.8, -1.75), 20.0, 34.0, 220.0, 0.05),
        ("int_13_bsmt_laundry",       "int", ( 16.0,  -3.8, -1.50), (21.6,  0.5, -1.80), 20.0, 34.0, 110.0, 0.05),

        # --- 4 ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (BSMT / F1 / F2 / F3) ---
        ("plan_00_bsmt",              "cut", -1.20,  (11.5, 6.0), 64.0, 65.0, 140.0, 0.18),
        ("plan_01_f1",                "cut",  1.95,  (11.5, 6.0), 64.0, 65.0, 140.0, 0.18),
        ("plan_02_f2",                "cut",  5.20,  (11.5, 6.0), 64.0, 65.0, 140.0, 0.18),
        ("plan_03_f3",                "cut",  7.85,  (11.5, 6.0), 64.0, 65.0, 140.0, 0.18),

        # --- TARGETED VERIFICATION PROBES (matching review_r01 exact checks!) ---
        ("probe_ext_01_west_portal",  "ext", (-12.0,  11.5,  3.0), ( 0.0, 12.7,  4.2), 30.0, 36.0, 250.0, 0.16),
        ("probe_ext_03_east_notch",   "ext", ( 40.0,   6.0,  5.5), (16.0,  8.0,  5.0), 28.0, 36.0,  95.0, 0.16),
        ("probe_int_01_bro_reverse",  "int", ( 10.6,  -5.0,  1.65), ( 2.5, -10.5, 1.60), 20.0, 34.0, 220.0, 0.08),
        ("probe_int_04_f3_ne_door",   "int", ( 16.5,  20.2,  7.90), (20.2,  20.2, 7.60), 20.0, 34.0,  45.0, 0.08),
        ("probe_int_05_bsmt_hall",    "int", ( 12.2,   4.5, -1.50), (12.2,  14.5, -1.55), 20.0, 34.0,  45.0, 0.05),
        ("probe_int_06_bsmt_nw",      "int", (  1.4,  15.4, -1.50), ( 7.8,  18.8, -1.70), 20.0, 34.0,  45.0, 0.05),
    ]

    for v in views:
        key, kind = v[0], v[1]
        if only and not any(key.startswith(o) or key == o for o in only): continue
        out_file = os.path.join(out_abs, f"{key}.png")
        print(f"Rendering {key} ...")
        if kind == "cut":
            _, _, zc, (cu, cv), osc, _, _, _ = v
            render_cutaway(scene, cam_obj, out_file, zc, cu, cv, osc)
        elif kind == "ortho":
            _, _, loc, tgt, osc, se, sr, bgs = v
            setup_sky(scene, se, sr, bgs)
            aim_cam(cam_obj, loc, tgt, ortho_scale=osc)
            scene.render.filepath = out_file
            bpy.ops.render.render(write_still=True)
        else:
            _, _, loc, tgt, lens, se, sr, bgs = v
            setup_sky(scene, se, sr, bgs)
            aim_cam(cam_obj, loc, tgt, lens=lens)
            scene.render.filepath = out_file
            bpy.ops.render.render(write_still=True)
    print("DONE rendering FIJI review suite.")

if __name__ == "__main__":
    main()
