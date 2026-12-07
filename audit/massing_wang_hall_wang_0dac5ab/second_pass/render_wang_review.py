"""Reopen-verification, matched exterior, 100%-native interior & 4-level cutaway renderer for Seng-Liang Wang Hall."""
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = 'massing_wang_hall_wang_0dac5ab'
COLL_NAME = f'Asset_{ASSET_ID}'
BLEND_PATH = os.path.abspath(os.path.join('modular', 'buildings', f'{ASSET_ID}.blend'))

UX, UY = 0.637036, -0.770834
VX, VY = 0.770834, 0.637036
UMIN = -52.8330
VMIN = -19.0670


def uvz(u, v, z):
    ru = u + UMIN
    rv = v + VMIN
    return Vector((ru * UX + rv * VX, ru * UY + rv * VY, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(65536), b''):
            h.update(ch)
    return h.hexdigest()


def setup_cycles(sc, rx=1024, ry=640, samples=20):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 2
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        sc.view_settings.view_transform = 'Filmic'
    sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new('RV_World')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = (0.54, 0.62, 0.72, 1.0)
    bg.inputs['Strength'].default_value = 0.85


def add_sun(sc, az_deg=155.0, el_deg=44.0, energy=3.6):
    ld = bpy.data.lights.new('RV_Sun', 'SUN')
    ld.energy = energy
    ld.color = (1.0, 0.98, 0.94)
    ld.angle = math.radians(1.2)
    lo = bpy.data.objects.new('RV_Sun', ld)
    sc.collection.objects.link(lo)
    az = math.radians(az_deg)
    el = math.radians(el_deg)
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    lo.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return lo


def set_cam(sc, loc, tgt, lens=28.0, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('RV_Cam')
    cd.clip_start = 0.1
    cd.clip_end = 800.0
    if ortho is None:
        cd.type = 'PERSP'
        cd.lens = lens
    else:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new('RV_Cam', cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['audit/massing_wang_hall_wang_0dac5ab/second_pass/revision_r01']
    rev_dir = os.path.abspath(argv[0])
    mode = argv[1] if len(argv) > 1 else 'all'
    ext_dir = os.path.join(rev_dir, 'renders')
    int_dir = os.path.join(rev_dir, 'renders_interior')
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    digest = sha256(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COLL_NAME)
    objs = list(col.all_objects) if col else []

    unpacked = [im.name for im in bpy.data.images if im.packed_file is None and im.filepath]
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type == 'MESH':
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))

    verif = {
        'asset_path': os.path.relpath(BLEND_PATH),
        'asset_sha256': digest,
        'collection_found': col is not None,
        'collection_name': col.name if col else None,
        'scene_name': sc.name,
        'total_scene_objects': len(sc.objects),
        'collection_objects': len(objs),
        'leaked_objects': len(sc.objects) - len(objs),
        'packed_images': [im.name for im in bpy.data.images if im.packed_file is not None],
        'unpacked_external_images': unpacked,
        'bounds_min': [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        'bounds_max': [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        'size_m': [round(mx.x - mn.x, 4), round(mx.y - mn.y, 4), round(mx.z - mn.z, 4)],
        'blender': bpy.app.version_string,
    }
    json.dump(verif, open(os.path.join(rev_dir, 'reopen_verification.json'), 'w'), indent=2)
    print('VERIF:', json.dumps(verif, indent=2))

    setup_cycles(sc, rx=1040, ry=640, samples=20)
    sun = add_sun(sc, az_deg=210.0, el_deg=44.0, energy=3.8)
    bpy.ops.mesh.primitive_plane_add(size=450.0, location=(0.0, 0.0, -0.015))
    gnd = bpy.context.active_object
    gnd.name = 'RV_Ground'
    gm = bpy.data.materials.new('RV_GroundMat'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.36, 0.35, 1.0)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.92
    gnd.data.materials.append(gm)

    # 1. MATCHED EXTERIOR VIEWS
    ext_views = [
        ('matched_nw_corner_01.png', uvz(-22.0, -18.0, 2.8), uvz(36.0, 12.0, 9.0), 26.0),
        ('matched_sw_atrium_dedication.png', uvz(30.0, -24.0, 2.6), uvz(52.0, 4.0, 9.8), 32.0),
        ('matched_se_elevated_08.png', uvz(132.0, -26.0, 22.0), uvz(68.0, 15.0, 10.5), 28.0),
        ('matched_ne_rear_parking.png', uvz(118.0, 72.0, 16.0), uvz(52.0, 22.0, 9.0), 28.0),
        ('matched_se_radome_stair_closeup.png', uvz(124.0, 10.0, 8.5), uvz(104.0, 22.0, 13.0), 30.0),
    ]
    if mode in ('all', 'ext'):
        for fname, loc, tgt, lens in ext_views:
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(ext_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered ext:', fname)

    # 2. 100%-NATIVE INTERIOR EYE-LEVEL PERSPECTIVES (ZERO external fill lights!)
    sc.render.resolution_x = 960
    sc.render.resolution_y = 600
    sc.cycles.samples = 18
    sc.view_settings.exposure = 0.05
    int_views = [
        ('int_atrium_4story.png', uvz(50.5, 4.5, 2.1), uvz(52.5, 26.0, 9.2), 19.0),
        ('int_L2_open_neighborhood.png', uvz(77.5, 11.2, 6.1), uvz(91.0, 18.5, 5.7), 21.0),
        ('int_L2_mediascape_alcove.png', uvz(64.5, 20.5, 6.1), uvz(65.5, 25.8, 5.8), 21.0),
        ('int_L3_ideas_makerspace.png', uvz(86.8, 12.6, 10.0), uvz(94.5, 20.0, 9.7), 20.0),
        ('int_L2_red_soffit_kitchenette.png', uvz(66.5, 3.6, 6.1), uvz(72.5, 8.8, 5.8), 20.0),
        ('int_L2_prof_ed_corridor.png', uvz(36.2, 22.4, 6.05), uvz(28.0, 23.5, 6.0), 19.0),
        ('int_L2_seminar_classroom.png', uvz(18.0, 4.2, 6.1), uvz(6.0, 14.5, 5.7), 20.0),
        ('int_L1_ece_power_labs.png', uvz(78.2, 4.2, 1.9), uvz(89.5, 16.5, 1.5), 21.0),
    ]
    if mode in ('all', 'int', 'int_a', 'int_b'):
        for idx, (fname, loc, tgt, lens) in enumerate(int_views):
            if mode == 'int_a' and idx >= 4:
                continue
            if mode == 'int_b' and idx < 4:
                continue
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(int_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered int:', fname)

    # 3. 4-LEVEL ORTHOGRAPHIC CUTAWAY FLOOR PLANS (L4 -> L3 -> L2 -> L1)
    if mode in ('all', 'plans'):
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT' and o.name != 'RV_Sun':
                o.hide_render = True
        sc.render.resolution_x = 1200
        sc.render.resolution_y = 650
        sc.cycles.samples = 14
        sc.view_settings.exposure = -0.25
        sun.data.energy = 2.4
        # Align ortho camera cleanly along Wang Hall +U axis so the long building fills the 1200x650 landscape frame!
        center = uvz(53.5, 18.0, 0.0)
        cutaways = [
            ('plan_L4_cutaway.png', 14.50),
            ('plan_L3_cutaway.png', 10.70),
            ('plan_L2_cutaway.png', 6.85),
            ('plan_L1_cutaway.png', 3.00),
        ]
        for fname, z_slice in cutaways:
            for o in list(col.all_objects):
                if o.type != 'MESH':
                    continue
                if o.name.startswith('WANG_ExtRoof') or o.name.startswith('WANG_ExtTower') or o.name.startswith('WANG_IntCeil'):
                    o.hide_render = True
                    continue
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.bisect_plane(
                    bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                    plane_co=(0.0, 0.0, z_slice), plane_no=(0.0, 0.0, 1.0),
                    clear_outer=True, clear_inner=False
                )
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
            # Top-down camera rotated to align +U horizontally across the image!
            for o in list(sc.collection.objects):
                if o.type == 'CAMERA':
                    bpy.data.objects.remove(o, do_unlink=True)
            cd = bpy.data.cameras.new('RV_PlanCam')
            cd.type = 'ORTHO'
            cd.ortho_scale = 116.0
            co = bpy.data.objects.new('RV_PlanCam', cd)
            sc.collection.objects.link(co)
            co.location = Vector((center.x, center.y, 48.0))
            co.rotation_euler = (0.0, 0.0, math.atan2(UY, UX))
            sc.camera = co
            sc.render.filepath = os.path.join(int_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered plan:', fname)


if __name__ == '__main__':
    main()
