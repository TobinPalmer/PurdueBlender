"""Reopen verification + matched exterior & full interior review renderer for DSAI.
Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/render_dsai_review.py < /dev/null -- <rev_dir>
"""
import sys
import os
import json
import math
import hashlib
import bpy
from mathutils import Vector

ASSET_ID = 'massing_hall_of_data_science_and_ai_dsai_c8a41cc'
COLL_NAME = 'Asset_' + ASSET_ID
BLEND_PATH = os.path.abspath(os.path.join('modular', 'buildings', ASSET_ID + '.blend'))

P0_X, P0_Y = -105.10555549211085, 139.66237598145653
UX, UY = 0.7648482493860583, 0.6442105514590712
VX, VY = -0.6442105514590712, 0.7648482493860583


def uvz(u, v, z):
    return Vector((P0_X + UX * u + VX * v, P0_Y + UY * u + VY * v, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def setup_cycles(res_x=1000, res_y=640, samples=24, exposure=-0.2):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('DSAI_ReviewWorld')
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (0.64, 0.75, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    return sc


def add_light(sc, name, ltype, loc, rot, energy, size=2.0, col=(1.0, 0.98, 0.94)):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = col
    if ltype == 'AREA':
        ld.size = size
    elif ltype == 'SUN':
        ld.angle = math.radians(2.0)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot
    return lo


def set_cam(sc, loc, target, lens=28.0, ortho=None, clip_start=0.1, clip_end=500.0):
    for o in list(bpy.data.objects):
        if o.name.startswith('RV_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('RV_Cam')
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = clip_end
    if ortho is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new('RV_Cam', cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/revision_r01']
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

    # Portability & reopen verification
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.filepath]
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
        'total_scene_objects': len(sc.objects),
        'collection_objects': len(objs),
        'leaked_objects': len(sc.objects) - len(objs),
        'packed_images': [im.name for im in bpy.data.images if im.packed_file is not None],
        'unpacked_external_images': unpacked_imgs,
        'bounds_min': list(mn),
        'bounds_max': list(mx),
        'size_m': list(mx - mn),
        'blender': bpy.app.version_string,
    }
    with open(os.path.join(rev_dir, 'reopen_verification.json'), 'w') as f:
        json.dump(verif, f, indent=2)
    print('VERIF:', json.dumps(verif, indent=2))

    setup_cycles(1000, 640, samples=22, exposure=-0.35)
    # Neutral ground plane at Z = -0.02
    cx, cy = 0.5 * (mn.x + mx.x), 0.5 * (mn.y + mx.y)
    bpy.ops.mesh.primitive_plane_add(size=320.0, location=(cx, cy, -0.02))
    g = bpy.context.active_object; g.name = 'RV_Ground'
    gm = bpy.data.materials.new('RV_GroundMat'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.34, 0.36, 0.32, 1.0)
    g.data.materials.append(gm)

    # Daylight sun (afternoon sun illuminating SW & NW facades like DSC_7263!)
    sun = add_light(sc, 'RV_Sun', 'SUN', (0, 0, 50), (math.radians(48), 0, math.radians(-145)), 2.8)

    # 1. MATCHED-ANGLE EXTERIOR RENDERS (comparing directly to real photographs!)
    matched_ext = [
        # Matched to msktd_exterior_design_article.jpg & purdue_dsai_exterior_DSC_7263.jpg (West corner oblique!)
        ('matched_west_corner_dsc7263.png', uvz(-22.0, 52.0, 2.2), uvz(14.0, 22.0, 6.2), 28.0),
        # Matched to purdue_dsai_photo_7235.jpg (NW junction between 1929 wing and NW accessible entrance!)
        ('matched_nw_junction_7235.png', uvz(24.0, 58.0, 2.0), uvz(39.0, 41.0, 6.2), 28.0),
        # Matched to schleman_hall_pre_renovation_events_exterior.jpg (SE porte-cochere & stepped courtyard!)
        ('matched_se_canopy_courtyard.png', uvz(28.0, -14.0, 2.2), uvz(22.0, 12.0, 6.0), 28.0),
        # Matched to schleman_green_roof_north_2019.jpg (standing on Green Roof terrace looking NE!)
        ('matched_green_roof_terrace.png', uvz(20.5, 9.5, 6.6), uvz(38.0, 12.2, 7.6), 24.0),
        # Direct NE 1929 historic wing oblique (Engineering Fountain side!)
        ('matched_ne_1929_historic.png', uvz(80.0, 24.0, 5.5), uvz(52.0, 25.5, 6.5), 30.0),
        # Close-up of SW Entrance Portal 3D bronze lettering
        ('matched_sw_portal_closeup.png', uvz(-10.5, 19.2, 2.3), uvz(0.0, 19.2, 3.6), 34.0),
    ]
    if mode in ('all', 'ext', 'ext_rest'):
        for fname, loc, tgt, lens in matched_ext:
            if mode == 'ext_rest' and fname in ('matched_west_corner_dsc7263.png', 'matched_nw_junction_7235.png', 'matched_se_canopy_courtyard.png'):
                continue
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(ext_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered ext:', fname)

    # 2. INTERIOR EYE-LEVEL PERSPECTIVES (100% NATIVE ASSET LIGHTING — zero external fill lights!)
    sc.render.resolution_x = 960
    sc.render.resolution_y = 600
    sc.cycles.samples = 20
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 3.0
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception:
        sc.view_settings.view_transform = 'Filmic'
    sc.view_settings.exposure = 0.05

    int_views = [
        # 1. L1 Terrazzo Lobby with Purdue Gold Seal, Donor Wall & Lounge (matches msktd_exterior_wide.jpg)
        ('int_L1_lobby_seal.png', uvz(21.5, 8.6, 2.05), uvz(20.8, 17.5, 1.55), 22.0),
        # 2. L1->L2 Oak Amphitheater Social Stair & Neural-Net Glass Wall (standing in open lobby, outside West Stair!)
        ('int_L1_amphitheater_stair.png', uvz(17.4, 15.6, 2.05), uvz(21.4, 24.5, 2.75), 21.0),
        # 3. L1 Colloquium Room w/ Open Overhead Folding Glass Garage Doors (matches msktd_blog_08.jpg)
        ('int_L1_colloquium_folding_doors.png', uvz(27.0, 17.2, 2.10), uvz(30.2, 10.5, 1.80), 22.0),
        # 4. L1 Data Center Server Room (matches msktd_blog_03.jpg: NEMA switchgear on solid wall + unobstructed window + server racks!)
        ('int_L1_datacenter.png', uvz(42.2, 33.9, 1.95), uvz(43.0, 41.2, 1.70), 19.0),
        # 5. L2 Green Roof Lounge looking out through 4-bay glass wall onto Green Roof (in open lounge, clear of comm stair!)
        ('int_L2_greenroof_lounge.png', uvz(28.8, 17.4, 6.75), uvz(22.5, 11.8, 6.25), 21.0),
        # 6. L2 Research Neighborhood blue desks & glass/oak faculty offices (matches msktd_partII_image13.jpg)
        ('int_L2_neighborhood_offices.png', uvz(9.6, 23.2, 6.75), uvz(4.8, 32.5, 6.35), 22.0),
        # 7. L3 Work Cafe & Communicating Stair (matches msktd_partII_image12.jpg)
        ('int_L3_work_cafe.png', uvz(27.4, 16.8, 10.75), uvz(21.0, 22.8, 10.25), 22.0),
        # 8. L3 East Historic Skylight Stairwell & Marble Counter (standing in open lounge at U=40.3, clear of restrooms!)
        ('int_L3_east_stair_skylight.png', uvz(40.1, 23.6, 10.85), uvz(44.5, 26.4, 11.40), 20.0),
    ]
    if mode in ('all', 'int', 'int_a', 'int_b', 'int_fix', 'int_2fix', 'int_3fix'):
        for idx, (fname, loc, tgt, lens) in enumerate(int_views):
            if mode == 'int_a' and idx >= 4:
                continue
            if mode == 'int_b' and idx < 4:
                continue
            if mode == 'int_fix' and idx == 0:
                continue
            if mode == 'int_2fix' and idx not in (4, 5):
                continue
            if mode == 'int_3fix' and idx not in (0, 3, 7):
                continue
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(int_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered int:', fname)

    # 3. HORIZONTAL CUTAWAY FLOOR PLANS PER LEVEL (L1, L2, L3)
    if mode in ('all', 'plans'):
        # Temporarily hide native interior area lights for crisp sunlit orthographic cutaway floorplans
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT' and o.name != 'RV_Sun':
                o.hide_render = True
        sc.render.resolution_x = 1100
        sc.render.resolution_y = 950
        sc.cycles.samples = 16
        sc.view_settings.exposure = -0.30
        sun.data.energy = 2.4
        plan_center = uvz(27.5, 23.5, 0.0)
        cutaways = [
            ('plan_L3_cutaway.png', 11.45),
            ('plan_L2_cutaway.png', 7.65),
            ('plan_L1_cutaway.png', 3.45),
        ]
        import bmesh
        cam_z = 42.0
        for fname, z_slice in cutaways:
            for o in list(col.all_objects):
                if o.type != 'MESH':
                    continue
                if o.name.startswith('DSAI_ExtRoof_TileRoof') or o.name.startswith('DSAI_ExtRoof_FlatRoof') or o.name.startswith('DSAI_ExtRoof_DarkBronze') or o.name.startswith('DSAI_IntCeil'):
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
            loc = Vector((plan_center.x, plan_center.y, cam_z))
            tgt = Vector((plan_center.x, plan_center.y, 0.0))
            set_cam(sc, loc, tgt, ortho=78.0)
            sc.render.filepath = os.path.join(int_dir, fname)
            bpy.ops.render.render(write_still=True)
            print('rendered plan:', fname)


if __name__ == '__main__':
    main()
