"""Reviewer render session for massing_union_club_hotel_0d22460 r01 (never saves any .blend).

Run with the CACHE COPY opened on the command line (fresh_open_check.py reads bpy.data.filepath):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 --
     <ABS copy.blend> --python <this file> -- <ABS out_dir> --fresh <ABS json> --inspect <ABS json>
     [--std] [--res 1100] [--samples 24] [--mres 1400] [--msamples 16] [--only a,b]
Steps: 1) brief fresh_open_check on the opened copy, 2) reviewer inspection dump,
3) the standard 13-view sp_render set (if --std; it re-opens the copy), 4) reviewer views from
review_views.json (matched level cameras + look-at close-ups, glazing and cutaways) to <out>/extra.
"""
import argparse
import importlib.util
import json
import math
import os
import runpy
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
COL = 'Asset_massing_union_club_hotel_0d22460'
SCENE = 'Building_massing_union_club_hotel_0d22460'
OFF = (235.802, -284.826, 0.0)

i = sys.argv.index('--')
base, argv = sys.argv[:i + 1], sys.argv[i + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--fresh', default='')
ap.add_argument('--inspect', default='')
ap.add_argument('--std', action='store_true')
ap.add_argument('--res', default='1100')
ap.add_argument('--samples', default='24')
ap.add_argument('--mres', type=int, default=1400)
ap.add_argument('--msamples', type=int, default=16)
ap.add_argument('--only', default='')
a = ap.parse_args(argv)
blend = bpy.data.filepath
print('REVIEW_RENDER copy:', blend, 'repo:', REPO)
os.makedirs(a.out, exist_ok=True)
t0 = time.time()

# 1) fresh-open check of the copy as opened on the command line
if a.fresh:
    sys.argv = base + [COL, SCENE, 'AssetRoot', a.fresh, 'Union Club Hotel']
    runpy.run_path(os.path.join(REPO, 'audit', 'second_pass_rossen_next30', 'tools', 'fresh_open_check.py'),
                   run_name='__main__')
    print('FRESH DONE', round(time.time() - t0))

# 2) reviewer inspection
if a.inspect:
    sys.argv = base + [a.inspect]
    runpy.run_path(os.path.join(HERE, 'inspect_copy.py'), run_name='__main__')
    print('INSPECT DONE', round(time.time() - t0))

# 3) standard views via the shared helper (read-only import)
spec = importlib.util.spec_from_file_location('sp_render_mod', os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py'))
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)
if a.std:
    sys.argv = base + [blend, a.out, '--res', a.res, '--samples', a.samples, '--collection', COL]
    sp.main()
    print('STD DONE', round(time.time() - t0))
else:
    bpy.ops.wm.open_mainfile(filepath=blend)
    col = bpy.data.collections.get(COL)
    mn, mx = sp.world_bounds(list(col.all_objects))
    sp.setup_scene(int(a.res))
    sp.add_ground(mn, mx)

# 4) reviewer views
sc = bpy.context.scene
cfg = json.load(open(os.path.join(HERE, 'review_views.json')))
only = [v for v in a.only.split(',') if v]
xo = os.path.join(a.out, 'extra')
os.makedirs(xo, exist_ok=True)
log = {'copy': blend, 'offset': OFF, 'views': {}}


def new_cam():
    for o in list(bpy.data.objects):
        if o.name.startswith('SP_Cam') or o.name.startswith('RV_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('RV_Cam')
    cd.clip_end = 5000
    cd.sensor_width = 36.0
    cd.sensor_fit = 'HORIZONTAL'
    c = bpy.data.objects.new('RV_Cam', cd)
    sc.collection.objects.link(c)
    sc.camera = c
    return c, cd


def shoot(name, rx, ry, samples):
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = os.path.join(xo, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', name, round(time.time() - t0))


for name, m in cfg['matched'].items():
    if only and name not in only:
        continue
    c, cd = new_cam()
    hf = math.radians(m['hfov'])
    cd.lens = 18.0 / math.tan(hf / 2)
    cd.shift_y = m['shift_y']
    c.location = (m['X'] + OFF[0], m['Y'] + OFF[1], m['Z'])
    c.rotation_euler = (math.radians(90.0), 0.0, math.radians(-m['hdg']))
    rx = a.mres
    ry = int(round(a.mres * m['H'] / m['W']))
    log['views'][name] = dict(m, lens_mm=cd.lens, res=[rx, ry], samples=a.msamples)
    shoot(name, rx, ry, a.msamples)

for name, v in cfg['lookat'].items():
    if only and name not in only:
        continue
    c, cd = new_cam()
    cd.lens = v['lens']
    cd.clip_start = v.get('clip_start', 0.1)
    loc = Vector((v['loc'][0] + OFF[0], v['loc'][1] + OFF[1], v['loc'][2]))
    tgt = Vector((v['target'][0] + OFF[0], v['target'][1] + OFF[1], v['target'][2]))
    c.location = loc
    c.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    rx = v.get('res', a.mres)
    ry = int(round(rx * 0.62))
    smp = v.get('samples', a.msamples)
    log['views'][name] = dict(v, res=[rx, ry], samples=smp)
    shoot(name, rx, ry, smp)

json.dump(log, open(os.path.join(xo, 'cameras.json'), 'w'), indent=1)
print('REVIEW_RENDER DONE', round(time.time() - t0))
