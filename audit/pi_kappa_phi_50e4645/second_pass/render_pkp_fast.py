"""Fast adaptive-sampled Cycles reviewer for Pi Kappa Phi (massing_pi_kappa_phi_50e4645).

Uses Cycles adaptive sampling + OpenImageDenoise (0.032 noise threshold, max_bounces=4) to render
sharp exterior, interior (100% native lighting), and orthographic cutaway views ~4x faster.

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_pi_kappa_phi_50e4645/second_pass/render_pkp_fast.py < /dev/null -- r01 <ext|int|plans|all>
"""
import hashlib
import json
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
    mode = argv[1] if len(argv) >= 2 else 'all'
    only = set(argv[2].split(',')) if len(argv) >= 3 and argv[2] else None
    return rev, mode, only


def configure_cycles(sc, res_x=960, res_y=680, samples=26, exposure=0.0, max_bounces=4):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.032
    sc.cycles.adaptive_min_samples = 10
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = max_bounces
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = exposure


def setup_neutral_daylight(sc, sun_elev=42.0, sun_rot=235.0):
    w = bpy.data.worlds.new('PKP_ReviewWorld')
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs['Strength'].default_value = 0.16
    nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sc.world = w
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uvz(8.0, 11.55, -0.02))
    gp = bpy.context.active_object
    gp.name = 'Review_Ground'
    gm = bpy.data.materials.new('Review_GroundMat')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.28, 0.31, 0.24, 1.0)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.92
    gp.data.materials.append(gm)
    return None, gp


def aim_camera(cam_ob, loc, target, lens=32.0):
    cam_ob.location = loc
    direction = (target - loc).normalized()
    cam_ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam_ob.data.type = 'PERSP'
    cam_ob.data.lens = lens
    cam_ob.data.clip_start = 0.08
    cam_ob.data.clip_end = 250.0


def render_exterior_matched(sc, cam_ob, out_ext, only=None):
    os.makedirs(out_ext, exist_ok=True)
    configure_cycles(sc, res_x=1040, res_y=740, samples=26, exposure=0.0, max_bounces=4)
    views = [
        ('matched_west_front_v2.png',  uvz(-22.5, 11.55,  2.6), uvz( 1.5, 11.55, 5.2), 36.0),
        ('matched_sw_oblique_v4.png',  uvz(-14.5, -14.5,  2.8), uvz( 5.0,  8.50, 5.0), 34.0),
        ('matched_west_low_v1.png',    uvz(-11.2,  8.80,  1.8), uvz( 0.0, 11.55, 4.3), 30.0),
        ('matched_east_rear.png',      uvz( 32.0,  2.50,  4.8), uvz(12.5, 11.55, 4.8), 34.0),
        ('matched_roof_aerial_a1.png', uvz(  8.2, 11.55, 36.0), uvz( 8.2, 11.55, 5.0), 42.0),
        ('north.png',                  uvz(  8.2, 46.00,  6.5), uvz( 8.2, 11.55, 5.2), 36.0),
        ('south.png',                  uvz(  8.2, -23.0,  6.5), uvz( 8.2, 11.55, 5.2), 36.0),
        ('northeast.png',              uvz( 32.0, 36.00, 11.0), uvz( 8.2, 11.55, 5.0), 36.0),
        ('southeast.png',              uvz( 32.0, -13.0, 11.0), uvz( 8.2, 11.55, 5.0), 36.0),
        ('northwest.png',              uvz(-18.0, 36.00, 11.0), uvz( 8.2, 11.55, 5.0), 36.0),
        ('southwest.png',              uvz(-18.0, -13.0, 11.0), uvz( 8.2, 11.55, 5.0), 36.0),
        ('west.png',                   uvz(-28.0, 11.55,  6.5), uvz( 8.2, 11.55, 5.2), 36.0),
        ('east.png',                   uvz( 42.0, 11.55,  6.5), uvz( 8.2, 11.55, 5.2), 36.0),
        ('roof.png',                   uvz(  8.2, 11.55, 42.0), uvz( 8.2, 11.55, 5.0), 42.0),
        ('eye_west.png',               uvz(-18.0, 11.55,  1.7), uvz( 1.5, 11.55, 4.4), 34.0),
        ('eye_east.png',               uvz( 34.0, 11.55,  1.7), uvz(14.5, 11.55, 4.4), 34.0),
        ('eye_north.png',              uvz(  8.2, 38.00,  1.7), uvz( 8.2, 19.00, 4.4), 34.0),
        ('eye_south.png',              uvz(  8.2, -15.0,  1.7), uvz( 8.2,  4.00, 4.4), 34.0),
    ]
    # Write synchronized inspection.json matching exact saved .blend SHA-256!
    coll = bpy.data.collections.get(f'Asset_{ASSET_ID}')
    if coll:
        mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
        meshes = 0
        for ob in coll.all_objects:
            if ob.type == 'MESH':
                meshes += 1
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    w = mw @ v.co
                    for k in range(3):
                        mn[k] = min(mn[k], w[k]); mx[k] = max(mx[k], w[k])
        info = {
            'asset_path': BLEND_PATH.replace('\\', '/'),
            'asset_sha256': hashlib.sha256(open(BLEND_PATH, 'rb').read()).hexdigest(),
            'collection': coll.name,
            'object_count': len(coll.all_objects),
            'mesh_objects': meshes,
            'bounds_min': [mn.x, mn.y, mn.z],
            'bounds_max': [mx.x, mx.y, mx.z],
            'size_m': [mx.x - mn.x, mx.y - mn.y, mx.z - mn.z],
            'blender': bpy.app.version_string,
        }
        with open(os.path.join(out_ext, 'inspection.json'), 'w') as fp:
            json.dump(info, fp, indent=2)
    for fname, loc, tgt, lens in views:
        if only and fname not in only:
            continue
        aim_camera(cam_ob, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(out_ext, fname)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER EXT] {fname}', flush=True)


def render_interior_perspectives(sc, cam_ob, out_int, only=None):
    os.makedirs(out_int, exist_ok=True)
    # 100% NATIVE INTERIOR LIGHTING (zero extra camera lights!)
    configure_cycles(sc, res_x=960, res_y=680, samples=28, exposure=0.25, max_bounces=4)
    views = [
        ('int_L1_foyer_stair.png',         uvz( 2.35, 11.00, 1.65), uvz( 7.80, 13.40, 1.90), 22.0),
        ('int_L1_chapter_great_room.png',  uvz( 1.50,  2.00, 1.65), uvz( 9.60,  4.65, 1.50), 22.0),
        ('int_L1_study_library.png',       uvz( 1.55, 21.35, 1.65), uvz( 8.90, 17.50, 1.45), 22.0),
        ('int_L1_rec_game_room.png',       uvz(15.20,  9.55, 1.65), uvz(12.00,  5.60, 1.10), 22.0),
        ('int_L1_dining_room.png',         uvz(10.85, 13.35, 1.65), uvz(14.80, 15.80, 1.25), 22.0),
        ('int_L1_commercial_kitchen.png',  uvz(15.30, 16.75, 1.65), uvz(11.20, 18.45, 1.25), 22.0),
        ('int_L2_dorm_suite.png',          uvz( 4.65,  5.65, 4.95), uvz( 1.15,  4.10, 4.55), 22.0),
        ('int_L2_gang_bathroom.png',       uvz(15.52, 11.28, 4.95), uvz(12.60, 11.22, 4.65), 21.0),
        ('int_L3_barrel_dormer_suite.png', uvz( 4.85, 11.45, 8.05), uvz( 0.35, 11.55, 7.85), 21.0),
    ]
    for fname, loc, tgt, lens in views:
        if only and fname not in only:
            continue
        aim_camera(cam_ob, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(out_int, fname)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER INT] {fname}', flush=True)


def render_floor_plan_cutaways(out_int, only=None):
    os.makedirs(out_int, exist_ok=True)
    plans = [
        ('plan_L1_cutaway.png', 0.00, 2.85),
        ('plan_L2_cutaway.png', 3.40, 5.95),
        ('plan_L3_cutaway.png', 6.50, 8.35),
    ]
    for fname, z_min, z_max in plans:
        if only and fname not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        sc = bpy.context.scene
        configure_cycles(sc, res_x=960, res_y=1150, samples=22, exposure=0.20, max_bounces=4)
        w = bpy.data.worlds.new('PlanWorld')
        w.use_nodes = True
        w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.95, 0.96, 0.98, 1.0)
        w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.85
        sc.world = w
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
            is_stair = ob.name.startswith('PKP_IntStair')
            z_lo_keep = z_min - 3.35 if is_stair else z_min - 0.12
            to_del = []
            for f in bm.faces:
                cz = sum((mw @ v.co).z for v in f.verts) / len(f.verts)
                if cz > z_max or cz < z_lo_keep:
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
        print(f'[RENDER PLAN] {fname}', flush=True)


def main():
    rev, mode, only = parse_args()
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
            render_exterior_matched(sc, cam_ob, out_ext, only=only)
        if mode in ('all', 'int'):
            render_interior_perspectives(sc, cam_ob, out_int, only=only)

    if mode in ('all', 'plans'):
        render_floor_plan_cutaways(out_int, only=only)


if __name__ == '__main__':
    main()
