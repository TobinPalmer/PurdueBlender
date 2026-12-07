"""Matched-camera renders for the Union Club Hotel (reuses the sp_render scene setup).

usage (via run_blender.py):
  -- <asset.blend> --python audit/massing_union_club_hotel_0d22460/second_pass/tools/match_render.py --
     <out_dir> [--views marr02,se_eye] [--res 1400] [--samples 16]

Cameras are given in research-local metres (x east, y north, z above grade) and moved into
the asset frame by OFF. heading: compass degrees (0 = north, 90 = east); pitch: degrees
(negative = down); hfov: horizontal field of view in degrees (36 mm sensor width).
"""
import argparse
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

OFF = Vector((235.802, -284.826, 0.0))
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))

VIEWS = {
    # MARR-EXT-02 (Marriott dusk photo, 2000x1128, verticals corrected): level camera fitted with
    # camfit2.py to 9 image/model points (second_pass/camfit/marr02.json, rms 8.2 px)
    'marr02': dict(loc=(63.21, 3.26, 3.61), heading=290.54, pitch=0.0, hfov=58.40, aspect=1128 / 2000,
                   shift_y=0.0636),
    # MARR-EXT-01 style: eye level from the south-east on the drive
    'se_eye': dict(loc=(62.0, -22.0, 1.7), heading=305.0, pitch=4.0, hfov=62.0, aspect=0.62),
    # porte-cochere close view from the east
    'porte_e': dict(loc=(52.0, 9.0, 2.0), heading=280.0, pitch=8.0, hfov=55.0, aspect=0.62),
    # courtyard face (S_body east / E_part / D and F bays) from the north-east
    'court_ne': dict(loc=(45.0, 48.0, 9.0), heading=215.0, pitch=-10.0, hfov=60.0, aspect=0.62),
    # tower + oriel from the east
    'tower_e': dict(loc=(58.0, 40.0, 6.0), heading=272.0, pitch=6.0, hfov=50.0, aspect=0.62),
    # north block + penthouse from the north-west
    'north_nw': dict(loc=(-30.0, 150.0, 8.0), heading=140.0, pitch=2.0, hfov=60.0, aspect=0.62),
    # north courtyard from the east
    'ncourt_e': dict(loc=(70.0, 95.0, 10.0), heading=260.0, pitch=-6.0, hfov=60.0, aspect=0.62),
    # MARR-EXT-01 (2000x1129, verticals corrected -> level camera with lens shift); heading and
    # field of view solved from the porte-cochere east gable edges (image x 575 / 965 px)
    'marr01': dict(loc=(46.0, 2.0, 1.7), heading=343.0, pitch=0.0, hfov=62.0, aspect=1129 / 2000, shift_y=0.188),
    # SHIEL-EXT (1440x600 crop) from the hotel drive south of the porte-cochere (approximate)
    'shiel': dict(loc=(36.0, -18.0, 1.7), heading=352.0, pitch=0.0, hfov=58.0, aspect=600 / 1440, shift_y=0.06),
    # COMMONS-DD33 (2048x1415, level, verticals corrected): porte-cochere east gable face-on;
    # level camera fitted with camfit2.py to 9 points (second_pass/camfit/dd33.json, rms 9.7 px)
    'dd33': dict(loc=(51.48, 14.14, 1.25), heading=271.11, pitch=0.0, hfov=67.92, aspect=1415 / 2048,
                 shift_y=0.1803),
}


def load_sp_render():
    p = os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py')
    spec = importlib.util.spec_from_file_location('sp_render_mod', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)          # module only defines functions; main() is guarded
    return m


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--views', default=','.join(VIEWS))
    ap.add_argument('--res', type=int, default=1400)
    ap.add_argument('--samples', type=int, default=16)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    R = load_sp_render()
    sc = bpy.context.scene
    col = next((c for c in bpy.data.collections if c.name.startswith('Asset_')), None)
    objs = list(col.all_objects) if col else list(sc.objects)
    mn, mx = R.world_bounds(objs)
    R.setup_scene(a.res)
    sc.cycles.samples = a.samples
    R.add_ground(mn, mx)
    meta = {}
    for name in [v for v in a.views.split(',') if v]:
        v = VIEWS[name]
        cd = bpy.data.cameras.new('SP_Cam_' + name)
        cd.sensor_fit = 'HORIZONTAL'
        cd.sensor_width = 36.0
        cd.lens = 18.0 / math.tan(math.radians(v['hfov']) / 2)
        cd.shift_y = v.get('shift_y', 0.0)
        cd.clip_end = 5000
        cam = bpy.data.objects.new('SP_Cam_' + name, cd)
        sc.collection.objects.link(cam)
        cam.location = Vector(v['loc']) + OFF
        # Blender camera looks down -Z; rot X 90 = looking +Y (north); yaw = -heading
        cam.rotation_euler = Euler((math.radians(90 + v['pitch']), 0.0, math.radians(-v['heading'])), 'XYZ')
        sc.camera = cam
        sc.render.resolution_x = a.res
        sc.render.resolution_y = int(round(a.res * v['aspect']))
        sc.render.filepath = os.path.join(a.out, f'match_{name}.png')
        bpy.ops.render.render(write_still=True)
        meta[name] = dict(v, lens_mm=round(cd.lens, 2), file=f'match_{name}.png')
        print('RENDERED', name)
    json.dump(dict(views=meta, samples=a.samples, res=a.res, frame_offset=list(OFF)),
              open(os.path.join(a.out, 'match_render_meta.json'), 'w'), indent=1)


main()
