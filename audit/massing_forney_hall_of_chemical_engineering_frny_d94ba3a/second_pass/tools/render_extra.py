"""Forney Hall (FRNY) second-pass extra review views. Cycles CPU only; NEVER saves the blend.

Usage (through the throttled wrapper, from the working copy):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_forney_hall_of_chemical_engineering_frny_d94ba3a -- \
      --python audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/tools/render_extra.py -- \
      <ABS asset.blend> <ABS out_dir> [--views name,name,group:interior] [--res 900] [--samples 16]

Cameras are defined in the building frame used by the builder and the dossier
(x' along the SE facade from the S corner, y' along the SW facade, z = 0 at grade) and converted
to campus/local XY with the same transform (W3).  World, sun, ground and exposure follow
scripts/second_pass/sp_render.py.  Cutaways: orthographic camera with clip_start on the section
plane plus a shadowless 'headlight' sun along the view direction so the section reads (documented
in render_meta.json).  Plans: top-down orthographic camera aligned with the building frame, clipped
at the cut height.  Interior views use only the asset's own emissive ceiling panels plus the
sp_render daylight entering through the glazing (exposure +0.5 instead of -0.4).
"""
import bpy, bmesh, sys, os, json, math, hashlib, argparse
from mathutils import Vector

SX, SY, EX, EY = -26.755, 193.22, 17.182, 229.45
_L = math.hypot(EX - SX, EY - SY)
CC, SS = (EX - SX) / _L, (EY - SY) / _L
THETA = math.atan2(SS, CC)


def W3(p):
    return (SX + CC * p[0] - SS * p[1], SY + SS * p[0] + CC * p[1], p[2])


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


V = {}


def persp(name, group, cam, tgt, lens, aspect=0.62, exposure=-0.4, headlight=0.0, note='', shift=(0.0, 0.0)):
    V[name] = dict(group=group, kind='persp', cam=cam, tgt=tgt, lens=lens, aspect=aspect,
                   exposure=exposure, headlight=headlight, clip=0.05, note=note, shift=shift)


def cut(name, axis, at, sign, c_other, zc, scale, note, D=80.0, aspect=0.45):
    if axis == 'y':
        cam = (c_other, at - sign * D, zc); tgt = (c_other, at, zc)
    else:
        cam = (at - sign * D, c_other, zc); tgt = (at, c_other, zc)
    V[name] = dict(group='cutaway', kind='ortho', cam=cam, tgt=tgt, ortho=scale, clip=D, aspect=aspect,
                   exposure=-0.4, headlight=1.8, note=note)


def plan(name, z, note, scale=76.0):
    V[name] = dict(group='plan', kind='plan', cam=(29.0, 34.8, z + 100.0), tgt=(29.0, 34.8, z), ortho=scale,
                   clip=100.0, aspect=1.0, exposure=-0.4, headlight=1.8, note=note)


# ---------------------------------------------------------------- exterior close-ups
persp('close_sw_portal', 'close', (-14.0, 33.64, 1.7), (0.0, 33.64, 5.6), 35,
      note='SW main portal, bay 9 of 17, roundel, pavilion surrounds (F01, D02, D04)')
persp('close_se_entrance', 'close', (28.47, -12.0, 1.7), (28.47, 0.0, 4.6), 35,
      note='SE entrance, bay 8 of 15: surround, scrolled pediment, glass-block stair windows (F02, D03)')
persp('close_windows_sw', 'close', (-6.0, 8.0, 3.0), (0.0, 14.0, 7.0), 40,
      note='SW facade window grammar bays 2-5: G/F1/F2/F3 rows, transoms, spandrels, pilasters (D02)')
persp('close_cornice_w', 'close', (-5.0, 55.0, 10.0), (0.0, 60.5, 15.0), 40,
      note='cornice, brick dentils, copper gutter and hip eave near the W corner (F01, P02)')
persp('close_s_corner', 'close', (-9.0, -9.0, 1.7), (0.0, 0.0, 8.0), 30,
      note='S corner: plinth, water table, belt, cornice return, downspouts (F01, A425)')
persp('close_roof_junction', 'close', (66.0, -14.0, 31.0), (36.0, 22.0, 17.0), 30,
      note='SE wing truncated hip and inner deck meeting the 2002-04 addition roofs (D07, D08)')
persp('close_addition_arc', 'close', (76.0, 44.0, 1.7), (57.0, 44.0, 3.0), 30,
      note='NE single-storey crescent along the GIS arc (estimate: no facade photo)')
persp('close_addition_nw', 'close', (35.0, 86.0, 1.7), (35.0, 62.35, 8.0), 28,
      note='addition NW face and N tip service block (estimate: no facade photo)')
persp('close_atrium_top', 'close', (5.0, 75.0, 34.0), (14.7, 33.0, 15.0), 30,
      note='Henson Atrium skylight between the SW wing hip and the addition roof (D07, D08)')
persp('close_add_step', 'close', (70.0, 45.0, 14.0), (54.5, 29.69, 10.0), 30,
      note='addition E face set-back (A_Estep) above the crescent roof (GIS jog, D07)')
persp('close_vestibule', 'close', (66.0, 21.0, 1.7), (55.51, 23.5, 2.6), 28,
      note='r03 E storefront vestibule (lintel, coping) with the NE curtain wall and proud overrun pier above (P03, README 110-118)')
# ---------------------------------------------------------------- through the glazing
persp('glass_sw', 'glazing', (-3.2, 21.0, 5.6), (1.0, 21.7, 5.4), 28,
      note='through the SW F1 window of bay 6')
persp('glass_sw_g', 'glazing', (-3.0, 45.0, 1.9), (1.0, 45.6, 1.9), 28,
      note='through the SW G window of bay 12')
persp('glass_se', 'glazing', (10.0, -3.2, 5.6), (10.68, 1.0, 5.4), 28,
      note='through the SE F1 window of bay 3')
persp('glass_add', 'glazing', (58.7, 22.5, 5.6), (55.0, 23.2, 5.4), 28,
      note='through an addition E-face F1 window (estimate facade)')
# ---------------------------------------------------------------- cutaways (one per main axis + atrium long section)
cut('cut_y14', 'y', 14.47, +1, 28.0, 12.0, 80.0,
    "section y'=14.47 through the SW bay-4 window centres, looking +y' (NW): SW wing floors vs SW windows")
cut('cut_y45', 'y', 45.62, +1, 28.0, 12.0, 80.0,
    "section y'=45.62 through SW bay 12: SW wing, Henson Atrium, G014 unit ops, G140 auditorium, crescent")
cut('cut_x21', 'x', 21.35, +1, 34.0, 12.0, 80.0,
    "section x'=21.35 through the SE bay-6 window centres, looking +x' (NE): SE wing floors vs SE windows, addition")
cut('cut_x14', 'x', 14.70, -1, 34.0, 12.0, 80.0,
    "long section x'=14.70 along the Henson Atrium, looking -x' (SW): balconies, bridges, skylight, courtyard windows")
# ---------------------------------------------------------------- plans
plan('plan_G', 2.6, 'G floor plan cut at z 2.6 m')
plan('plan_F1', 6.2, 'floor 1 plan cut at z 6.2 m')
plan('plan_F2', 10.3, 'floor 2 plan cut at z 10.3 m')
plan('plan_F3', 13.8, 'floor 3 plan cut at z 13.8 m')
# ---------------------------------------------------------------- interiors (signature spaces + typical rooms)
persp('int_atrium', 'interior', (15.8, 18.2, 1.7), (14.6, 50.0, 6.0), 16, exposure=0.5,   # r02: beside, not behind, the stair glass
      note='Robert T. Henson Atrium looking NW: I01 display wall, benches, balconies (I01, I03, T03)')
persp('int_atrium_ne', 'interior', (13.2, 48.5, 5.0), (16.0, 18.0, 6.0), 18, exposure=0.5,
      note='Henson Atrium looking SE: clock and name on the SE end wall, open stair, balconies (CAMPUSDB clock, T03)')
persp('int_atrium_up', 'interior', (14.2, 30.0, 1.5), (14.9, 37.0, 14.0), 14, exposure=0.5,
      note='atrium balconies, bridges and skylight (T03 multi-level balconies)')
persp('int_i01_wall', 'interior', (15.5, 48.0, 1.6), (14.3, 50.7, 2.1), 22, exposure=0.5,
      note='I01 analogue: cream panel wall, hexagon cluster, two-tone orange pier at the atrium NW end (placement estimate)')
persp('int_auditorium', 'interior', (49.6, 43.5, 5.55), (33.0, 43.5, 1.9), 18, exposure=1.0,   # r03 QC: +0.5 stop (I08 is bright)
      note='G140 Dow multimedia auditorium, flat front row + 9 curved tiers (~200 seats), from the rear cross-aisle (layout estimate)')
persp('int_unitops', 'interior', (31.6, 61.2, 2.0), (21.0, 45.5, 3.6), 16, exposure=1.2,   # r03 QC: I06 / I07 are bright
      note='G014 Fox unit operations laboratory, double height (layout estimate)')
persp('int_lobby_display', 'interior', (29.1, 33.5, 1.6), (29.1, 43.7, 1.7), 24, exposure=0.5,
      note='G lobby research display on the G014 south wall (I03)')
persp('int_corridor_sw', 'interior', (7.8, 13.0, 5.3), (7.8, 50.0, 5.0), 20, exposure=0.5,
      note='SW wing floor-1 corridor (I02 analogue; layout estimate)')
persp('int_corridor_se', 'interior', (14.0, 8.9, 1.75), (40.0, 8.9, 1.6), 20, exposure=0.5,
      note='SE wing G corridor (layout estimate)')
persp('int_lab_add', 'interior', (31.0, 27.0, 9.35), (24.8, 18.6, 8.6), 18, exposure=0.5,
      note='addition floor-2 S teaching lab: benches and fume hoods (layout estimate)')
persp('int_room_sw', 'interior', (6.0, 18.5, 5.3), (0.2, 14.0, 5.6), 20, exposure=1.0,   # r03 QC: +0.5 stop (r01: dim)
      note='SW wing floor-1 room toward the windows: slab, sill and head agreement')
persp('int_crescent_foyer', 'interior', (51.4, 31.2, 1.6), (56.0, 50.0, 2.0), 18, exposure=0.5,
      note='r03 G foyer in the vestibule and crescent drum looking N along the arc (layout estimate; P03/W02 show the exterior only)')
persp('int_unitops_i06', 'interior', (22.0, 50.0, 1.55), (21.2, 60.5, 3.4), 16, aspect=1.0, exposure=1.2,
      note='r03 I06 analogue from near the stair foot: grey stair along the W window wall to the crossover, black strut cages right (layout estimate)')
persp('int_auditorium_i08', 'interior', (35.6, 41.5, 1.6), (49.0, 46.0, 3.2), 16, exposure=1.0,
      note='r03 I08 analogue from the front: curved tiers, white desks, converging strips (layout estimate)')
# ---------------------------------------------------------------- matched views (approximate photo cameras)
# r02: level cameras + vertical lens shift (the photos have vertical verticals), solved by hand from the image
# positions of the S corner / W corner / portal / far ends and their eave-to-ground heights (approximate).
persp('match_F01', 'matched', (-22.8, -5.9, 1.6), (0.84, 12.58, 1.6), 24.5, aspect=620 / 956, shift=(0.0, 0.143),
      note='F01 events.purdue.edu venue photo; camera solved from the S corner, portal and W end (approx.)')
persp('match_F02', 'matched', (-7.9, -39.1, 1.6), (28.47, 0.0, 10.0), 27, aspect=0.75,
      note='F02 Commons ForneyHall-April2021, iPhone XR 26 mm-equiv, at the fountain N opening; pitch from the photo horizon (approx.)')
persp('match_P01', 'matched', (-92.4, -91.4, 16.0), (-71.1, -70.3, 16.0), 62, aspect=530 / 754, shift=(0.0, -0.028),
      note='P01 1939-40 elevated photo; camera solved from the facade spans and eave/ground heights (approx., ~130 m out, ~16 m up)')
persp('match_P02', 'matched', (-26.9, 77.0, 1.6), (-6.8, 54.7, 1.6), 25.4, aspect=884 / 1400, shift=(0.0, 0.06),
      note='P02 Purdue Libraries campus DB photo; camera solved from the W corner, portal and S corner (approx.)')
persp('match_A425', 'matched', (-28.5, -19.7, 1.6), (-8.7, 2.8, 1.6), 33.7, aspect=459 / 560, shift=(0.0, 0.181),
      note='A425 e-Archives PPBUC00372; camera solved from the S corner, portal and W end (approx.; reference has border/caption)')
persp('match_A427', 'matched', (-54.0, -144.0, 1.6), (-37.1, -119.2, 1.6), 47, aspect=448 / 560, shift=(0.0, 0.036),
      note='A427 e-Archives PPBUC00374 from the old fountain plaza; camera solved from the facade spans (approx.; reference has border/caption)')
# r03: P03 camera fitted by the modeler (hand-written numpy Levenberg-Marquardt, zero roll, 36 mm sensor fit to width) to
# 40 window head/sill points of NE bays 2-9 (z 15.75/14.0/11.0/9.2/6.35) + the NE-wall N corner: RMS 2.3 px (estimate).
persp('match_P03', 'matched', (74.14, 12.19, 3.21), (59.37, 25.03, 7.31), 32.84, aspect=581 / 1103, shift=(0.0, -0.0657),
      note='P03 2005 photo of the addition NE wall, vestibule and crescent; camera fitted to bays 2-9 + N corner, RMS 2.3 px (approx.)')


def world_bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {'MESH', 'CURVE', 'FONT'}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


def setup(samples):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('SPX_World'); w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1); bg.inputs[1].default_value = 0.6
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sun_d = bpy.data.lights.new('SPX_Sun', 'SUN'); sun_d.energy = 2.6; sun_d.angle = math.radians(2)
    sun = bpy.data.objects.new('SPX_Sun', sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    hl_d = bpy.data.lights.new('SPX_Headlight', 'SUN'); hl_d.energy = 0.0; hl_d.angle = math.radians(5)
    for attr, obj in (('use_shadow', hl_d), ('cast_shadow', getattr(hl_d, 'cycles', None))):
        try:
            setattr(obj, attr, False)
        except Exception:
            pass
    hl = bpy.data.objects.new('SPX_Headlight', hl_d); sc.collection.objects.link(hl)
    return sc, hl


def add_ground(sc, mn, mx):
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    s = max(mx.x - mn.x, mx.y - mn.y) * 2 + 25
    me = bpy.data.meshes.new('SPX_Ground')
    z = mn.z - 0.02
    me.from_pydata([(cx - s, cy - s, z), (cx + s, cy - s, z), (cx + s, cy + s, z), (cx - s, cy + s, z)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('SPX_Ground', me); sc.collection.objects.link(g)
    m = bpy.data.materials.new('SPX_GroundMat'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.3, 1)
    me.materials.append(m)


def dump_meta(out, meta):
    """Write render_meta.json, merging views of an earlier run only if it rendered the same asset SHA."""
    mp = os.path.join(out, 'render_meta.json')
    views = {}
    if os.path.exists(mp):
        try:
            old = json.load(open(mp))
        except (OSError, ValueError):
            old = {}
        if old.get('asset_sha256') == meta['asset_sha256']:
            views = old.get('views', {})
    views.update(meta['views'])
    json.dump(dict(meta, views=views), open(mp, 'w'), indent=1)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument('blend'); ap.add_argument('out')
    ap.add_argument('--views', default='')
    ap.add_argument('--res', type=int, default=900)
    ap.add_argument('--samples', type=int, default=16)
    a = ap.parse_args(argv)
    blend = os.path.abspath(a.blend); out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    digest = sha256(blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    col = bpy.data.collections.get('Asset_massing_forney_hall_of_chemical_engineering_frny_d94ba3a')
    objs = list(col.all_objects) if col else list(sc.objects)
    mn, mx = world_bounds(objs)
    sc, hl = setup(a.samples)
    add_ground(sc, mn, mx)
    sel = []
    for tok in [t for t in a.views.split(',') if t]:
        if tok.startswith('group:'):
            sel += [k for k, v in V.items() if v['group'] == tok[6:]]
        elif tok in V:
            sel.append(tok)
        else:
            print('unknown view', tok)
    if not sel:
        sel = list(V)
    meta = {'asset_path': blend, 'asset_sha256': digest, 'engine': 'CYCLES CPU', 'samples': a.samples, 'res_x': a.res,
            'world': 'as scripts/second_pass/sp_render.py: uniform sky 0.6 + sun 2.6 @ rot (50,0,35) deg, Standard view',
            'frame': {'S_corner_campus': [SX, SY], 'E_corner_campus': [EX, EY], 'cos': CC, 'sin': SS},
            'views': {}}
    for nm in sel:
        v = V[nm]
        for o in list(bpy.data.objects):
            if o.name.startswith('SPX_Cam'):
                bpy.data.objects.remove(o, do_unlink=True)
        cd = bpy.data.cameras.new('SPX_Cam'); cd.clip_end = 5000; cd.clip_start = v['clip']
        cam = bpy.data.objects.new('SPX_Cam', cd); sc.collection.objects.link(cam)
        loc = W3(v['cam']); tgt = W3(v['tgt'])
        cam.location = loc
        if v['kind'] == 'plan':
            cd.type = 'ORTHO'; cd.ortho_scale = v['ortho']
            cam.rotation_euler = (0.0, 0.0, THETA)
        else:
            d = Vector(tgt) - Vector(loc)
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            if v['kind'] == 'ortho':
                cd.type = 'ORTHO'; cd.ortho_scale = v['ortho']
            else:
                cd.lens = v['lens']
                cd.shift_x, cd.shift_y = v.get('shift', (0.0, 0.0))
        sc.camera = cam
        hl.rotation_euler = cam.rotation_euler
        hl.data.energy = v['headlight']
        sc.render.resolution_x = a.res
        sc.render.resolution_y = max(64, int(round(a.res * v['aspect'])))
        sc.view_settings.exposure = v['exposure']
        sc.render.filepath = os.path.join(out, nm + '.png')
        bpy.ops.render.render(write_still=True)
        meta['views'][nm] = {'group': v['group'], 'kind': v['kind'], 'frame_cam': list(v['cam']), 'frame_target': list(v['tgt']),
                             'campus_cam': [round(c, 3) for c in loc], 'campus_target': [round(c, 3) for c in tgt],
                             'lens_mm': v.get('lens'), 'lens_shift': list(v.get('shift', (0.0, 0.0))),
                             'ortho_scale': v.get('ortho'), 'clip_start': v['clip'],
                             'res': [sc.render.resolution_x, sc.render.resolution_y], 'exposure': v['exposure'],
                             'shadowless_headlight_energy': v['headlight'], 'note': v['note'], 'file': nm + '.png'}
        print('rendered', nm, flush=True)
        dump_meta(out, meta)      # r02: after every view, so a slot timeout keeps the metadata of the finished views


main()
