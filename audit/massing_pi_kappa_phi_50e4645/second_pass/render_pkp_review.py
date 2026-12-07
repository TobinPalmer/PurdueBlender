"""Matched-angle exterior + 100%-native-lit interior + 3-floor orthographic cutaway renderer for Pi Kappa Phi.

Reopens the exact saved modular/buildings/massing_pi_kappa_phi_50e4645.blend (read-only) and renders:
  - revision_<rev>/renders/: 5 matched-angle exterior views (V1, V2, V4, Rear, A1 Aerial)
  - revision_<rev>/renders_interior/: 9 eye-level 100%-native-lit interior perspectives + 3 orthographic floor-plan cutaways

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_pi_kappa_phi_50e4645/second_pass/render_pkp_review.py < /dev/null -- r01
"""
import math
import os
import sys
import bmesh
import bpy
from mathutils import Vector

ASSET_ID = 'massing_pi_kappa_phi_50e4645'
BLEND_PATH = os.path.join('modular', 'buildings', f'{ASSET_ID}.blend')

OX, OY = 301.1946, -89.0919
UX, UY = 0.999953, 0.009645
VX, VY = -0.009645, 0.999953
ANG_U = math.atan2(UY, UX)


def uvz(u, v, z):
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    rev = argv[0] if len(argv) >= 1 else 'r01'
    mode = argv[1] if len(argv) >= 2 else 'all'  # all | ext | int | plans
    return rev, mode


def configure_cycles(sc, res_x=1000, res_y=720, samples=40, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = exposure


def setup_neutral_daylight(sc, sun_strength=3.6, sky_strength=0.45):
    w = bpy.data.worlds.new('PKP_ReviewWorld')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = (0.72, 0.80, 0.92, 1.0)
    bg.inputs['Strength'].default_value = sky_strength
    sc.world = w
    sd = bpy.data.lights.new('Review_Sun', type='SUN')
    sd.energy = sun_strength
    sd.color = (1.0, 0.97, 0.92)
    sd.angle = math.radians(1.5)
    so = bpy.data.objects.new('Review_Sun', sd)
    so.rotation_euler = (math.radians(46.0), math.radians(18.0), math.radians(-128.0))
    sc.collection.objects.link(so)
    # Subtle neutral ground plane for exterior views (strictly at Z = -0.02!)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uvz(8.0, 11.55, -0.02))
    gp = bpy.context.active_object
    gp.name = 'Review_Ground'
    gm = bpy.data.materials.new('Review_GroundMat')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.28, 0.31, 0.24, 1.0)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.92
    gp.data.materials.append(gm)
    return so, gp


def aim_camera(cam_ob, loc, target, lens=32.0):
    cam_ob.location = loc
    direction = (target - loc).normalized()
    cam_ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_ob.data.type = 'PERSP'
    cam_ob.data.lens = lens
    cam_ob.data.clip_start = 0.08
    cam_ob.data.clip_end = 250.0


def render_exterior_matched(sc, cam_ob, out_ext):
    os.makedirs(out_ext, exist_ok=True)
    configure_cycles(sc, res_x=1080, res_y=760, samples=36, exposure=-0.10)
    views = [
        ('matched_west_front_v2.png',  uvz(-22.5, 11.55,  2.6), uvz( 1.5, 11.55, 5.2), 36.0),
        ('matched_sw_oblique_v4.png',  uvz(-14.5, -14.5,  2.8), uvz( 5.0,  8.50, 5.0), 34.0),
        ('matched_west_low_v1.png',    uvz(-11.2,  8.80,  1.8), uvz( 0.0, 11.55, 4.3), 30.0),
        ('matched_east_rear.png',      uvz( 32.0,  2.50,  4.8), uvz(12.5, 11.55, 4.8), 34.0),
        ('matched_roof_aerial_a1.png', uvz(  8.2, 11.55, 36.0), uvz( 8.2, 11.55, 5.0), 42.0),
    ]
    for fname, loc, tgt, lens in views:
        aim_camera(cam_ob, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(out_ext, fname)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER EXT] {fname}')


def render_interior_perspectives(sc, cam_ob, out_int):
    os.makedirs(out_int, exist_ok=True)
    # 100% NATIVE INTERIOR LIGHTING (neutral daylight outside windows + asset's native Cycles area lights ONLY!)
    configure_cycles(sc, res_x=1000, res_y=720, samples=48, exposure=0.25)
    views = [
        ('int_L1_foyer_stair.png',         uvz( 2.35, 11.00, 1.65), uvz( 7.80, 13.40, 1.90), 22.0),
        ('int_L1_chapter_great_room.png',  uvz( 1.50,  2.00, 1.65), uvz( 9.60,  4.65, 1.50), 22.0),
        ('int_L1_study_library.png',       uvz( 1.55, 21.35, 1.65), uvz( 8.90, 17.50, 1.45), 22.0),
        ('int_L1_rec_game_room.png',       uvz(15.20,  9.55, 1.65), uvz(12.00,  5.60, 1.10), 22.0),
        ('int_L1_dining_room.png',         uvz(10.85, 13.35, 1.65), uvz(14.80, 15.80, 1.25), 22.0),
        ('int_L1_commercial_kitchen.png',  uvz(15.30, 16.75, 1.65), uvz(11.20, 18.45, 1.25), 22.0),
        ('int_L2_dorm_suite.png',          uvz( 4.65,  5.65, 4.95), uvz( 1.15,  4.10, 4.55), 22.0),
        ('int_L2_gang_bathroom.png',       uvz(12.60, 11.55, 4.95), uvz(15.40, 11.45, 4.75), 21.0),
        ('int_L3_barrel_dormer_suite.png', uvz( 4.90, 12.15, 8.05), uvz( 0.35, 11.55, 7.90), 21.0),
    ]
    for fname, loc, tgt, lens in views:
        aim_camera(cam_ob, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(out_int, fname)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER INT] {fname}')


def render_floor_plan_cutaways(out_int):
    os.makedirs(out_int, exist_ok=True)
    plans = [
        ('plan_L1_cutaway.png', 0.00, 2.85),
        ('plan_L2_cutaway.png', 3.40, 5.95),
        ('plan_L3_cutaway.png', 6.50, 8.85),
    ]
    for fname, z_min, z_max in plans:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        sc = bpy.context.scene
        configure_cycles(sc, res_x=1000, res_y=1200, samples=28, exposure=0.20)
        # Neutral top daylight so floor plan is crisp and bright
        w = bpy.data.worlds.new('PlanWorld')
        w.use_nodes = True
        w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.95, 0.96, 0.98, 1.0)
        w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.85
        sc.world = w
        # Slice every mesh cleanly in memory to [z_min, z_max] (never saved!)
        for ob in list(bpy.data.objects):
            if ob.type == 'LIGHT':
                ob.hide_render = not (z_min <= ob.location.z <= z_max + 0.65)
                continue
            if ob.type != 'MESH':
                continue
            me = ob.data
            mw = ob.matrix_world
            bm = bmesh.new()
            bm.from_mesh(me)
            to_del = []
            for f in bm.faces:
                cz = sum((mw @ v.co).z for v in f.verts) / len(f.verts)
                if cz > z_max or cz < z_min - 0.12:
                    to_del.append(f)
            if to_del:
                bmesh.ops.delete(bm, geom=to_del, context='FACES')
                bm.to_mesh(me)
                me.update()
            bm.free()
        cam_data = bpy.data.cameras.new('PlanCam')
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = 26.5
        cam_ob = bpy.data.objects.new('PlanCam', cam_data)
        sc.collection.objects.link(cam_ob)
        sc.camera = cam_ob
        cam_ob.location = uvz(8.15, 11.55, z_max + 15.0)
        cam_ob.rotation_euler = (0.0, 0.0, ANG_U)
        sc.render.filepath = os.path.join(out_int, fname)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER PLAN] {fname}')


def main():
    rev, mode = parse_args()
    base_dir = os.path.abspath(os.path.join('audit', ASSET_ID, 'second_pass', f'revision_{rev}'))
    out_ext = os.path.join(base_dir, 'renders')
    out_int = os.path.join(base_dir, 'renders_interior')

    if mode in ('all', 'ext', 'int'):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        sc = bpy.context.scene
        setup_neutral_daylight(sc)
        cam_data = bpy.data.cameras.new('ReviewCam')
        cam_ob = bpy.data.objects.new('ReviewCam', cam_data)
        sc.collection.objects.link(cam_ob)
        sc.camera = cam_ob
        if mode in ('all', 'ext'):
            render_exterior_matched(sc, cam_ob, out_ext)
        if mode in ('all', 'int'):
            render_interior_perspectives(sc, cam_ob, out_int)

    if mode in ('all', 'plans'):
        render_floor_plan_cutaways(out_int)


if __name__ == '__main__':
    main()
