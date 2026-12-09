"""Cycles CPU evidence renders for stewart_center: floor-plan cuts, sections, interior and glazing close-ups.

Run through the throttled wrapper (absolute output dir; the blend is never saved):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- <asset.blend> \
      --python audit/stewart_center/second_pass/tools/render_interiors.py -- --out <ABS dir> \
      [--views name,name] [--samples 48] [--scale 1.0]
Plan views: orthographic camera at the cut height looking down (objects wholly above the cut hidden).
Section views: orthographic camera on the cut plane looking across it (objects wholly behind it hidden).
Interior views: perspective, lit only by the asset's own emissive fittings and lights plus a dim sky.
"""
import bpy
import hashlib
import json
import math
import os
import sys
from mathutils import Vector

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(n, d=None):
    return ARGV[ARGV.index(n) + 1] if n in ARGV else d


OUT = arg('--out')
assert OUT and os.path.isabs(OUT), 'absolute --out required'
SAMPLES = int(arg('--samples', '48'))
SCALE = float(arg('--scale', '1.0'))
WANT = set(arg('--views').split(',')) if arg('--views') else None
os.makedirs(OUT, exist_ok=True)

# name: (kind, cam xyz, target xyz | cut spec, lens or ortho scale, resolution, exposure)
VIEWS = {
    'plan_f1': ('plan', (-5.0, -4.0, 4.30), None, 152.0, (1800, 1300), 0.0),
    'plan_f2': ('plan', (-5.0, -4.0, 8.40), None, 152.0, (1800, 1300), 0.0),
    'plan_f3': ('plan', (-5.0, -4.0, 12.20), None, 152.0, (1800, 1300), 0.0),
    'sec_loeb_y22': ('secy', (-38.0, 21.9, 11.5), None, 78.0, (1800, 900), 0.6),
    'sec_south_y-40': ('secy', (-5.0, -40.5, 7.0), None, 140.0, (2000, 700), 0.6),
    'sec_hsse_x-27': ('secx', (-27.5, -10.0, 7.0), None, 100.0, (1800, 800), 0.6),
    'int_loeb_house': ('persp', (-63.5, 22.0, 3.0), (-38.0, 22.0, 4.8), 16.0, (1600, 900), 1.6),
    'int_loeb_stage': ('persp', (-35.5, 22.0, 2.9), (-64.0, 22.0, 6.0), 15.0, (1600, 900), 0.5),
    'int_loeb_lobby': ('persp', (-68.3, 15.0, 2.7), (-73.7, 23.0, 2.6), 16.0, (1600, 900), 2.2),    # 1H05 well (r02)
    'int_loeb_2h10': ('persp', (-67.2, 14.8, 6.9), (-72.5, 27.0, 5.6), 16.0, (1600, 900), 2.2),    # 2H10 (r02)
    'int_foyer_north': ('persp', (-62.5, -1.5, 2.6), (-62.5, 6.8, 4.4), 18.0, (1600, 900), 1.2),   # ea_1355
    'int_fowler': ('persp', (-44.4, -40.5, 2.4), (-66.0, -40.5, 3.6), 16.0, (1600, 900), 1.6),
    'int_foyer': ('persp', (-69.0, -31.0, 2.7), (-57.5, -17.0, 4.0), 16.0, (1600, 900), 0.4),       # eye 1.6 (r02); r04 exposure 1.2 -> 0.4
    'int_hsse': ('persp', (-50.0, -25.0, 2.8), (-27.4, -10.5, 2.0), 16.0, (1600, 900), 1.4),
    'int_ringel': ('persp', (-36.6, -26.8, 2.7), (-36.6, -19.0, 2.6), 15.0, (1600, 900), 1.4),
    'int_corridor': ('persp', (-40.0, -30.35, 2.7), (40.0, -30.35, 2.6), 22.0, (1600, 900), 1.4),
    'int_admissions': ('persp', (-27.5, -45.0, 2.7), (8.0, -36.0, 2.6), 16.0, (1600, 900), 1.2),
    'int_welcome': ('persp', (40.8, -38.0, 2.7), (59.0, -41.0, 2.3), 16.0, (1600, 900), 1.2),
    'int_theatre': ('persp', (29.3, -10.0, 2.9), (12.4, -12.5, 2.4), 16.0, (1600, 900), 1.4),   # faces west (r02)
    'sec_theatre_x20': ('secx', (20.0, -20.0, 6.5), None, 52.0, (1800, 900), 0.6),
    'int_over_theatre': ('persp', (13.2, -18.6, 7.0), (28.0, -6.0, 6.0), 16.0, (1600, 900), 1.4),
    'int_trustees': ('persp', (-30.0, -48.6, 10.7), (-38.5, -40.5, 10.2), 16.0, (1600, 900), 1.4),
    'int_classroom': ('persp', (10.3, -45.5, 10.7), (-9.0, -36.0, 10.0), 16.0, (1600, 900), 1.4),
    'int_hsse_upper': ('persp', (-56.0, -0.5, 6.9), (-20.0, -12.0, 6.2), 16.0, (1600, 900), 1.4),
    'int_lounge': ('persp', (58.6, -26.9, 2.7), (31.0, -21.0, 2.3), 16.0, (1600, 900), 1.4),
    'int_preevent': ('persp', (29.2, -27.0, 2.6), (13.0, -21.5, 2.0), 16.0, (1600, 900), 1.4),
    'glass_south': ('persp', (-10.0, -72.0, 3.0), (-10.0, -46.0, 3.5), 32.0, (1600, 900), 0.0),
    'glass_west': ('persp', (-97.0, -12.0, 3.0), (-70.0, -12.0, 4.5), 32.0, (1600, 900), 0.0),
    'glass_loeb_west': ('persp', (-97.0, 22.0, 3.0), (-74.0, 22.0, 5.0), 30.0, (1600, 900), 0.0),
    'aerial_sw': ('persp', (-150.0, -160.0, 85.0), (-2.0, -6.0, 4.0), 38.0, (1600, 1000), 0.0),
    'int_teamstore': ('persp', (19.8, -29.0, 2.7), (19.8, -40.0, 2.4), 16.0, (1600, 900), 1.2),
    'int_south_lobby': ('persp', (27.0, -48.6, 2.7), (36.5, -35.0, 3.0), 16.0, (1600, 900), 1.2),
    'int_attic': ('persp', (-15.0, -17.8, 14.3), (-38.0, -4.0, 13.4), 16.0, (1600, 900), 1.4),
    'glass_welcome': ('persp', (50.0, -75.0, 3.0), (50.0, -46.0, 3.5), 32.0, (1600, 900), 0.0),
    # exterior check views (iteration only; the official exterior set is sp_render's)
    'ext_ne_north': ('persp', (32.5, 52.0, 2.2), (33.0, 30.5, 3.0), 26.0, (1600, 900), 0.0),
    'ext_east_gable': ('persp', (78.0, -10.2, 5.0), (51.6, -8.0, 8.0), 24.0, (1600, 900), 0.0),
    'ext_ne_aerial': ('persp', (95.0, 40.0, 38.0), (40.0, 0.0, 9.0), 30.0, (1600, 900), 0.0),
    'ext_sw_pav': ('persp', (-36.0, -88.0, 4.0), (-36.0, -48.0, 5.5), 30.0, (1600, 900), 0.0),
    'ext_se_pav': ('persp', (32.6, -88.0, 4.0), (32.6, -48.0, 5.5), 30.0, (1600, 900), 0.0),
    'ext_west_setback': ('persp', (-95.0, -30.0, 16.0), (-55.0, -12.0, 10.0), 28.0, (1600, 900), 0.0),
'ext_west_foyer': ('persp', (-90.0, -9.0, 3.4), (-72.0, -2.4, 4.4), 26.0, (1600, 900), 0.0),
    'ext_north': ('persp', (-8.0, 100.0, 22.0), (-8.0, 15.0, 8.0), 26.0, (1600, 900), 0.0),
}

if '--matched' in ARGV:          # matched views: approximate photo cameras from the research viewpoint log
    try:
        _here = os.path.dirname(os.path.abspath(__file__))
        _wc = os.path.abspath(os.path.join(_here, '..', '..', '..', '..'))
    except NameError:
        _wc = os.getcwd()
    _log = json.load(open(os.path.join(_wc, 'research', 'second_pass', 'buildings', 'stewart_center',
                                       'viewpoint_log.json'), encoding='utf-8'))
    for _v in _log['views']:
        _c = _v.get('approx_camera_local')
        if not _c:
            continue
        _h = math.radians(_c['heading_deg'])
        _dx, _dy = math.sin(_h), math.cos(_h)
        _t = max(20.0, -_c['x'] * _dx - _c['y'] * _dy)          # closest approach of the view ray to the centre
        _tz = 6.0 if _c['z_eye'] < 5 else 4.0
        _lens = 18.0 / math.tan(math.radians(_c.get('hfov_deg') or 50) / 2)
        VIEWS['match_' + _v['id']] = ('persp', (_c['x'], _c['y'], _c['z_eye']),
                                      (_c['x'] + _t * _dx, _c['y'] + _t * _dy, _tz), _lens, (1500, 1000), 0.0)
    if WANT is None:                 # --matched alone renders only the matched cameras
        WANT = {k for k in VIEWS if k.startswith('match_')}

scn = bpy.context.scene
col = bpy.data.collections.get('Asset_stewart_center')
assert col is not None, 'collection missing'
if col.name not in [c.name for c in scn.collection.children_recursive]:
    scn.collection.children.link(col)
scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_adaptive_sampling = True
scn.cycles.use_denoising = True
scn.cycles.max_bounces = 8
scn.render.film_transparent = False
scn.render.image_settings.file_format = 'PNG'
for _vt in ('AgX', 'Filmic', 'Standard'):          # highlight roll-off for emissive fittings
    try:
        scn.view_settings.view_transform = _vt
        break
    except TypeError:
        continue
try:
    scn.view_settings.look = 'None'
except TypeError:
    pass

world = bpy.data.worlds.new('PreviewSky')
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.62, 0.70, 0.82, 1.0)
scn.world = world
sun_d = bpy.data.lights.new('PreviewSun', 'SUN')
sun_d.energy = 3.2
sun_d.angle = math.radians(1.0)
sun = bpy.data.objects.new('PreviewSun', sun_d)
sun.rotation_euler = (math.radians(50), 0.0, math.radians(-35))
scn.collection.objects.link(sun)
gme = bpy.data.meshes.new('PreviewGround')
S = 400.0
gme.from_pydata([(-S, -S, -0.01), (S, -S, -0.01), (S, S, -0.01), (-S, S, -0.01)], [], [(0, 1, 2, 3)])
gmat = bpy.data.materials.new('PreviewGroundMat')
gmat.diffuse_color = (0.30, 0.30, 0.28, 1)
gmat.use_nodes = True
gmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.30, 0.30, 0.28, 1)
gme.materials.append(gmat)
ground = bpy.data.objects.new('PreviewGround', gme)
scn.collection.objects.link(ground)
cam_d = bpy.data.cameras.new('PreviewCam')
cam = bpy.data.objects.new('PreviewCam', cam_d)
scn.collection.objects.link(cam)
scn.camera = cam
# fill light on the cut plane (plan: just below the cut, facing down; section: on the plane, facing in);
# never visible to the camera; geometry above / behind the cut does not shadow it
fill_d = bpy.data.lights.new('PreviewCutFill', 'AREA')
fill_d.shape = 'RECTANGLE'
fill = bpy.data.objects.new('PreviewCutFill', fill_d)
scn.collection.objects.link(fill)
try:
    fill.visible_camera = False
except AttributeError:
    pass

BB = {}
OBJS = list(col.all_objects)          # fixed list: toggling hide_render invalidates the all_objects cache
for ob in OBJS:
    if ob.type == 'MESH':
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        BB[ob.name] = ([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)])


def look(loc, tgt):
    d = Vector(tgt) - Vector(loc)
    return d.to_track_quat('-Z', 'Y').to_euler()


meta = {'asset': bpy.data.filepath, 'blender': bpy.app.version_string, 'engine': 'CYCLES CPU',
        'samples': SAMPLES, 'denoise': True, 'views': {}}
with open(bpy.data.filepath, 'rb') as fh:
    meta['asset_sha256'] = hashlib.sha256(fh.read()).hexdigest()
for name, (kind, loc, tgt, lens, res, expo) in VIEWS.items():
    if WANT and name not in WANT:
        continue
    for ob in OBJS:
        if ob.name in BB:
            lo, hi = BB[ob.name]
            hide = (kind == 'plan' and lo[2] > loc[2]) or (kind == 'secy' and hi[1] < loc[1]) or \
                   (kind == 'secx' and hi[0] < loc[0])
            ob.hide_render = hide
    ground.hide_render = kind != 'persp' or name.startswith('int_')
    sun.hide_render = kind == 'plan'
    fill.hide_render = kind == 'persp'
    if kind == 'plan':
        fill.location = (loc[0], loc[1], loc[2] - 0.05); fill.rotation_euler = (0.0, 0.0, 0.0)
        fill_d.size, fill_d.size_y = lens * 1.15, lens * 1.15 * res[1] / res[0]
        fill_d.energy = 2.2 * fill_d.size * fill_d.size_y
    elif kind in ('secy', 'secx'):
        off = (0.0, 0.05, 0.0) if kind == 'secy' else (0.05, 0.0, 0.0)
        fill.location = (loc[0] + off[0], loc[1] + off[1], loc[2])
        fill.rotation_euler = (math.radians(90), 0.0, 0.0 if kind == 'secy' else math.radians(-90))
        fill_d.size, fill_d.size_y = lens * 1.15, lens * 1.15 * res[1] / res[0]
        fill_d.energy = 1.2 * fill_d.size * fill_d.size_y
    bg.inputs['Strength'].default_value = 0.35 if name.startswith('int_') else 1.0
    cam.location = loc
    if kind == 'plan':
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = lens; cam.rotation_euler = (0.0, 0.0, 0.0)
    elif kind == 'secy':
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = lens; cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    elif kind == 'secx':
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = lens; cam.rotation_euler = (math.radians(90), 0.0, math.radians(-90))
    else:
        cam_d.type = 'PERSP'; cam_d.lens = lens; cam.rotation_euler = look(loc, tgt)
    cam_d.clip_start = 0.002 if kind != 'persp' else 0.05
    cam_d.clip_end = 1000.0
    scn.render.resolution_x = int(res[0] * SCALE)
    scn.render.resolution_y = int(res[1] * SCALE)
    scn.render.resolution_percentage = 100
    scn.view_settings.exposure = expo
    scn.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    meta['views'][name] = {'kind': kind, 'camera': loc, 'target': tgt, 'lens_or_ortho_scale': lens,
                           'resolution': [scn.render.resolution_x, scn.render.resolution_y], 'exposure': expo,
                           'hidden_objects': sum(1 for ob in OBJS if ob.hide_render)}
    print('RENDERED', name, flush=True)
with open(os.path.join(OUT, 'render_meta_interiors.json'), 'w', encoding='utf-8') as fh:
    json.dump(meta, fh, indent=1)
print('RENDER_DONE', len(meta['views']))
