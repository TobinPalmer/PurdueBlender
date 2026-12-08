"""Measure the swatch renders written by render_swatches.py (plain CPython: PIL + numpy).

usage: python swatch_measure.py <swatch_dir> [--out <json>]

<swatch_dir> must hold swatches.json, swatch_north.png (shaded row, faces north) and
swatch_south.png (sunlit row, faces south). For every panel and row the inner pixel box
recorded in swatches.json is averaged.

Values reported per panel and row:
  srgb8          mean 8-bit sRGB of the box
  lin_display    mean of the inverse-sRGB values (linear display light, after exposure)
  scene          lin_display / 2**EXPOSURE (scene-linear radiance; exposure -0.4, Standard view)
  rg, bg         ratios of the scene values (R/G, B/G)
  std_lin        per-channel standard deviation of the linear display values (noise / brick pattern)

Calibration from the plain panels of each row (needs grey18_s0 and black_s05 in the spec):
  E  = scene(grey18_s0) / 0.18          irradiance factor per channel (diffuse only, spec 0)
  S1 = scene(black_s05) / 0.5           specular term per unit 'Specular IOR Level'
  For every panel: albedo_est = (scene - spec * S1) / E, which is the effective diffuse albedo
  (for brick panels: the area mix of brick and mortar, including the per-brick variation).
grey50_s0 and black_s025 are checked against the model (reported as model_check).
"""
import json
import os
import sys

import numpy as np
from PIL import Image

EXPOSURE = -0.4
EXPO_F = 2.0 ** EXPOSURE


def srgb_to_linear(v):
    v = np.asarray(v, dtype=np.float64) / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def box_stats(img, box):
    x0, y0, x1, y1 = box
    a = img[y0:y1, x0:x1, :3]
    if a.size == 0:
        raise ValueError('empty box %s' % (box,))
    lin = srgb_to_linear(a)
    srgb8 = a.reshape(-1, 3).mean(axis=0)
    lin_mean = lin.reshape(-1, 3).mean(axis=0)
    lin_std = lin.reshape(-1, 3).std(axis=0)
    return srgb8, lin_mean, lin_std


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    sdir = os.path.abspath(args[0])
    out = os.path.join(sdir, 'swatch_measure.json')
    if '--out' in args:
        out = os.path.abspath(args[args.index('--out') + 1])
    spec = json.load(open(os.path.join(sdir, 'swatches.json'), encoding='utf-8'))
    if spec.get('dry'):
        raise SystemExit('swatches.json comes from a --dry run; no renders to measure')
    imgs = {}
    for row in ('north', 'south'):
        im = Image.open(os.path.join(sdir, 'swatch_%s.png' % row)).convert('RGB')
        if list(im.size) != list(spec['res']):
            raise SystemExit('image %s size %s != spec res %s' % (row, im.size, spec['res']))
        imgs[row] = np.asarray(im)

    panels = []
    by_name = {}
    for p in spec['panels']:
        rec = {k: p[k] for k in p if k != 'boxes'}
        rec['rows'] = {}
        for row, box in p['boxes'].items():
            srgb8, lin, std = box_stats(imgs[row], box)
            scene = lin / EXPO_F
            rec['rows'][row] = {
                'srgb8': [round(float(x), 2) for x in srgb8],
                'lin_display': [round(float(x), 5) for x in lin],
                'scene': [round(float(x), 5) for x in scene],
                'rg': round(float(scene[0] / scene[1]), 4) if scene[1] > 0 else None,
                'bg': round(float(scene[2] / scene[1]), 4) if scene[1] > 0 else None,
                'std_lin': [round(float(x), 5) for x in std],
            }
        panels.append(rec)
        by_name[p['name']] = rec

    calib = {}
    for row in ('north', 'south'):
        if 'grey18_s0' not in by_name or 'black_s05' not in by_name:
            raise SystemExit('calibration panels grey18_s0 / black_s05 missing from the spec')
        E = np.array(by_name['grey18_s0']['rows'][row]['scene']) / 0.18
        S1 = np.array(by_name['black_s05']['rows'][row]['scene']) / 0.5
        c = {'E': [round(float(x), 5) for x in E], 'S_per_spec': [round(float(x), 5) for x in S1]}
        checks = {}
        if 'grey50_s0' in by_name:
            meas = np.array(by_name['grey50_s0']['rows'][row]['scene'])
            checks['grey50_s0'] = {'measured': [round(float(x), 5) for x in meas],
                                   'model': [round(float(x), 5) for x in 0.5 * E]}
        if 'black_s025' in by_name:
            meas = np.array(by_name['black_s025']['rows'][row]['scene'])
            checks['black_s025'] = {'measured': [round(float(x), 5) for x in meas],
                                    'model': [round(float(x), 5) for x in 0.25 * S1]}
        c['model_check'] = checks
        calib[row] = c
        for rec in panels:
            r = rec['rows'][row]
            sc = np.array(r['scene'])
            alb = (sc - float(rec.get('spec', 0.5)) * S1) / E
            r['albedo_est'] = [round(float(x), 4) for x in alb]
            r['albedo_rg'] = round(float(alb[0] / alb[1]), 4) if alb[1] > 0 else None
            r['albedo_bg'] = round(float(alb[2] / alb[1]), 4) if alb[1] > 0 else None

    result = {'swatch_dir': sdir, 'exposure': EXPOSURE, 'res': spec['res'],
              'blender': spec.get('blender'), 'calibration': calib, 'panels': panels}
    json.dump(result, open(out, 'w', encoding='utf-8'), indent=1)
    print('SWATCH_MEASURE panels=%d out=%s' % (len(panels), out))
    for row in ('north', 'south'):
        print('[%s] E=%s S/spec=%s' % (row, calib[row]['E'], calib[row]['S_per_spec']))
        for rec in panels:
            r = rec['rows'][row]
            print('  %-14s srgb8=%-24s scene=%-28s rg=%-7s bg=%-7s alb=%s' % (
                rec['name'], [round(x) for x in r['srgb8']], r['scene'], r['rg'], r['bg'],
                r['albedo_est']))


if __name__ == '__main__':
    main()
