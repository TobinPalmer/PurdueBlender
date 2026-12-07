"""Extra review views (close-ups and photo-matched cameras) with the standard review lighting. Render-only.

  run_blender.py --building <id> -- --python <abs>/views_extra.py -- <asset.blend> <abs out_dir> <collection>
      <abs views.json> [--samples 24] [--only a,b]

views.json: {"views": {"<name>": {"loc": [x,y,z], "target": [x,y,z], "lens": 35,
                                  "ortho": null, "res": [w, h]}, ...}}
Reuses scripts/second_pass/sp_render.py (setup_scene, add_ground, cam_at, world_bounds) so the light,
world, exposure and ground match the 13 standard views. Writes <out>/<name>.png and
<out>/views_extra.json (asset SHA-256, cameras, settings).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, *rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = load('sp_render', ('scripts', 'second_pass', 'sp_render.py'))


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument('blend'); ap.add_argument('out'); ap.add_argument('collection'); ap.add_argument('views')
    ap.add_argument('--samples', type=int, default=24)
    ap.add_argument('--only', default='')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    with open(a.views, encoding='utf-8-sig') as f:
        spec = json.load(f)
    with open(a.blend, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    col = bpy.data.collections[a.collection]
    mn, mx = R.world_bounds(list(col.all_objects))
    sc = R.setup_scene(1100)
    sc.cycles.samples = a.samples
    R.add_ground(mn, mx)
    only = [v for v in a.only.split(',') if v]
    meta = {'asset': a.blend, 'asset_sha256': digest, 'collection': col.name, 'bounds_min': list(mn),
            'bounds_max': list(mx), 'samples': a.samples, 'engine': 'CYCLES CPU',
            'light': 'sp_render.setup_scene (sky 0.6 + sun 2.6, elev 40 deg, az ~145 deg)', 'views': {}}
    for nm, v in spec['views'].items():
        if only and nm not in only:
            continue
        for o in list(bpy.data.objects):
            if o.name.startswith('SP_Cam'):
                bpy.data.objects.remove(o, do_unlink=True)
        cam = R.cam_at(sc, v['loc'], v['target'], lens=v.get('lens') or 35, ortho=v.get('ortho'))
        cam.data.clip_start = v.get('clip_start', 0.1)
        w, h = v.get('res', [1100, 682])
        sc.render.resolution_x, sc.render.resolution_y = int(w), int(h)
        sc.render.filepath = os.path.join(a.out, nm + '.png')
        bpy.ops.render.render(write_still=True)
        meta['views'][nm] = dict(v)
        print('rendered', nm, flush=True)
    with open(os.path.join(a.out, 'views_extra.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)


if __name__ == '__main__':
    main()
