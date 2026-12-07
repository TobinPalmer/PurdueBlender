"""Matched reference views + close-ups for psychological_sciences (PSYC), Cycles CPU, never saves.

Usage (absolute paths):
  run_blender.py --building psychological_sciences -- --python audit/psychological_sciences/second_pass/tools/render_matched.py --
      <asset.blend> <out_dir> [--res 1100] [--samples 24] [--views a,b,...] [--collection Asset_psychological_sciences]

Cameras are ESTIMATES of the reference viewpoints (see reference_index.json / viewpoint_log.json).
Lighting/world = scripts/second_pass/sp_render.py setup_scene (same as the official set).
"""
import argparse
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'scripts' / 'second_pass'))
import sp_render as R  # noqa: E402

# name: (loc, target, lens_mm or None, aspect w/h, ortho_scale or None, note[, roll_deg])
# roll_deg (optional): rotation about the camera's local view axis applied after sp_render.cam_at
# (same convention as tools/fit_aerial_cams.py solve)
VIEWS = {
    'm_events_e': ((58.045, 10.667, 1.6), (33.718, 7.702, 6.542), 41.22, 750 / 563, None, 'EVENTS-PSYC-2022 (Purdue Events place photo, main-block E face): camera solved from hand-read pixels, Z fixed 1.6 m, k1 -0.007, rms 0.42 px (measure_events_e.py solve_fix_Z); roll -0.02 deg ignored'),
    'c_e_windows': ((44.0, 9.0, 7.0), (35.4, 9.0, 7.6), 35.0, 1.5, None, 'close-up: E face narrow windows, blank recesses, sills, panel joints (EVENTS measured)'),
    'm_peirce_p1': ((-56.0, -37.0, 1.6), (-26.047, -35.954, 2.909), 22.6, 750 / 499, None, 'PEIRCE-P1 (Purdue Events Peirce Hall photo 2022): research-lead camera position (-56,-37,1.6), heading 88 deg; focal 470.6 px (HFOV 77 deg) and pitch +2.5 deg fitted by hand to the F4 SW/SE top corners (orig px 77,102 / 135,142) = ESTIMATE; Peirce Hall is not modelled, so compare only the PSYC stem W face / F4 brick at the left'),
    'm_w004': ((45.5, 35.2, 1.7), (8.0, 19.3, 3.2), 31.2, 400 / 188, None, 'w004 Building2.jpg: N face east part from the NE, eye level, heading ~247 deg (r02: farther back)'),
    'm_w001': ((-0.8, 46.0, 1.7), (-5.0, 24.0, 8.5), 44.6, 218 / 150, None, 'w001 psychmap: N face west part from the north (r02: x fitted to the flush F4/precast NW edge, framed higher)'),
    'm_k7006': ((0.5, 50.0, 1.6), (-3.0, 24.0, 7.0), 35.0, 200 / 152, None, 'k7_006 buildfr.jpg: N face from Third Street (r02: x re-fitted to the NW edge)'),
    'm_s7001': ((-82.0, -16.0, 1.7), (-24.0, 6.0, 6.0), 50.0, 1.39, None, 's7_001 1995 QuickTake: from the WSW across the lawn (r02: tighter lens)'),
    'm_k7005_north_elev': ((0.0, 120.0, 9.0), (0.0, 0.0, 9.0), None, 360 / 177, 84.0, 'k7_005 cartoon: north elevation (orthographic)'),
    'm_ortho_roof': ((0.0, 0.0, 120.0), (0.0, 0.0, 0.0), None, 92 / 60, 92.0, 'PSYC-ORT-1: top orthographic x -46..46, y -30..30'),
    'c_n_ribbons': ((12.0, 36.0, 8.0), (12.0, 24.0, 8.0), 45.0, 1.5, None, 'close-up: N face window rows and spandrel'),
    'c_main_door': ((-8.0, 34.0, 1.7), (-8.0, 24.0, 3.0), 32.0, 1.5, None, 'close-up: north main entrance x=-8.0'),
    'c_ne_corner': ((41.0, 29.5, 2.0), (32.5, 22.0, 6.5), 28.0, 1.5, None, 'close-up: NE corner pier, NE door, NE strip'),
    'c_lantern_slots': ((24.0, 29.0, 2.2), (27.0, 24.0, 3.2), 35.0, 1.5, None, 'close-up: F1 slots + lantern east part of N face'),
    'c_e_face': ((52.0, 6.0, 2.0), (35.4, 6.0, 6.5), 30.0, 1.5, None, 'close-up: main block east face (EVENTS-PSYC-2022 measured layout)'),
    'c_s_face': ((16.0, -20.0, 2.0), (16.0, -3.3, 6.5), 30.0, 1.5, None, 'close-up: main block south face from the courtyard (estimate facade)'),
    'c_e_vestibule': ((7.0, -13.0, 1.7), (-1.0, -18.5, 2.0), 30.0, 1.5, None, 'close-up: east vestibule storefront (PSYC-V1 colour)'),
    'c_n_door_lettering': ((-9.1, 27.0, 1.65), (-9.1, 23.4, 1.65), 35.0, 1.5, None, 'close-up: PSYC-V1 lettering + gold slash on the north main door west leaf (r02, research answer 3; size/position estimate)'),
    'c_stem_e': ((12.0, -24.0, 2.0), (-3.06, -12.0, 6.0), 28.0, 1.5, None, 'close-up: stem east face + vestibule + main block SW corner (r02 LiDAR wall)'),
    'c_nw_corner': ((-30.0, 40.0, 2.0), (-12.0, 21.0, 9.0), 30.0, 1.5, None, 'close-up: NW returns, west brick and 4th-floor west face (r02)'),
    'c_west_wing': ((-52.0, 12.0, 2.0), (-38.9, 8.0, 3.5), 30.0, 1.5, None, 'close-up: west wing west face + fascia, brick main block behind'),
    'c_f4_split': ((42.0, -30.0, 32.0), (8.0, 6.0, 14.0), 35.0, 1.5, None, 'close-up from the SE, elevated: 4th floor light east part with the south-wall door, brick west part + penthouse, stem shaft (r02, EARCH-2617/2618/2621 reading)'),
    'm_earch2618': ((58.861, -1375.546, 379.884), (12.328, 5.201, 26.748), 683.479, 1190 / 770, None, 'EARCH-2618 2007 aerial from the S (lead crop EARCH-2618_2007_psyc_sw2_crop_x3p5.jpg): camera ESTIMATE from fit_aerial_cams.py solve, 9 hand-read points, rms 5.45 px / max 11.44 px (research/aerial_cam_fits.json)', -0.506),
    'm_earch2621': ((178.278, 165.173, 82.847), (25.63, 0.867, 7.59), 108.749, 1440 / 980, None, 'EARCH-2621 2007 aerial from the NE (lead crop EARCH-2621_psyc_ne_crop_x2.jpg): camera ESTIMATE from fit_aerial_cams.py solve, 9 hand-read points, rms 6.65 px / max 8.69 px (research/aerial_cam_fits.json)', -3.805),
}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('blend')
    ap.add_argument('out')
    ap.add_argument('--res', type=int, default=1100)
    ap.add_argument('--samples', type=int, default=24)
    ap.add_argument('--views', default='')
    ap.add_argument('--collection', default='Asset_psychological_sciences')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    digest = R.sha256(a.blend)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    col = bpy.data.collections.get(a.collection)
    objs = list(col.all_objects) if col else list(bpy.context.scene.objects)
    mn, mx = R.world_bounds(objs)
    sc = R.setup_scene(a.res)
    sc.cycles.samples = a.samples
    R.add_ground(mn, mx)
    spec = a.views
    if spec.startswith('file:'):       # view list read at render time, so a queued job picks up views added later
        spec = Path(spec[5:]).read_text(encoding='utf-8').replace('\n', ',')
    sel = [v.strip() for v in spec.split(',') if v.strip()] or list(VIEWS)
    unknown = [v for v in sel if v not in VIEWS]
    sel = [v for v in sel if v in VIEWS]
    if unknown:
        print('render_matched: skipping unknown views', unknown, flush=True)
    meta = {'asset_path': a.blend, 'asset_sha256': digest, 'engine': 'CYCLES CPU', 'samples': a.samples,
            'world': 'sp_render.setup_scene (uniform sky 0.6 + sun 2.6, Standard, exposure -0.4)', 'cameras': {},
            'skipped_unknown': unknown}
    mp = Path(a.out, 'render_meta_matched.json')
    if mp.exists():                    # keep the cameras of an earlier job on the same asset
        old = json.loads(mp.read_text(encoding='utf-8'))
        if old.get('asset_sha256') == digest:
            meta['cameras'].update(old.get('cameras', {}))
    for nm in sel:
        loc, tgt, lens, aspect, ortho, note = VIEWS[nm][:6]
        roll = VIEWS[nm][6] if len(VIEWS[nm]) > 6 else 0.0
        for o in list(bpy.data.objects):
            if o.name.startswith('SP_Cam'):
                bpy.data.objects.remove(o, do_unlink=True)
        c = R.cam_at(sc, loc, tgt, lens=lens or 35, ortho=ortho)
        if roll:
            c.rotation_euler = (c.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
        sc.render.resolution_x = a.res
        sc.render.resolution_y = max(64, int(round(a.res / aspect)))
        sc.render.filepath = os.path.join(a.out, nm + '.png')
        bpy.ops.render.render(write_still=True)
        hfov = None if ortho else round(math.degrees(2 * math.atan(18.0 / (lens or 35))), 1)
        meta['cameras'][nm] = {'loc': loc, 'target': tgt, 'lens_mm': lens, 'hfov_deg': hfov, 'ortho_scale': ortho,
                               'roll_deg': roll, 'res': [sc.render.resolution_x, sc.render.resolution_y], 'note': note}
        print('rendered', nm, flush=True)
    mp.write_text(json.dumps(meta, indent=1), encoding='utf-8')
    print('MATCHED_OK', len(sel))


if __name__ == '__main__':
    main()
