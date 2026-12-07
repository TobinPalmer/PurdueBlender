"""Matched-camera renders for reference-photo comparisons (headless bpy; never saves the asset).

Run inside Blender on the open asset (driver step with "open"):
  argv: <ABS out_dir> <ABS cams.json>
cams.json: {"collection": "Asset_<id>", "samples": 16, "width": 1000,
            "cams": [{"id", "ref", "loc": [x, y, z], "heading": deg clockwise from N, "pitch": deg up,
                      "lens": mm (36 mm sensor, horizontal fit), "aspect": w/h}]}
Uses the shared review lighting/ground from scripts/second_pass/sp_render.py so matched views and the
13-view review set are lit the same way. Writes <id>.png per camera and matched_meta.json.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts', 'second_pass'))
import sp_render as R  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    out_dir, cams_path = argv[0], argv[1]
    if not (os.path.isabs(out_dir) and os.path.isabs(cams_path)):
        raise SystemExit('matched_views: out_dir and cams.json must be absolute paths')
    spec = json.load(open(cams_path, encoding='utf-8'))
    os.makedirs(out_dir, exist_ok=True)
    col = bpy.data.collections[spec['collection']]
    objs = list(col.all_objects)
    mn, mx = R.world_bounds(objs)
    sc = R.setup_scene(spec['width'])
    sc.cycles.samples = spec['samples']
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    R.add_ground(mn, mx)
    meta = {'blend': bpy.data.filepath, 'collection': col.name, 'bounds_min': list(mn), 'bounds_max': list(mx),
            'engine': 'CYCLES CPU', 'samples': spec['samples'], 'cams': {}}
    for cam in spec['cams']:
        for o in list(bpy.data.objects):
            if o.name.startswith('SP_Cam'):
                bpy.data.objects.remove(o, do_unlink=True)
        h, p = math.radians(cam['heading']), math.radians(cam['pitch'])
        x, y, z = cam['loc']
        tgt = (x + 10 * math.sin(h) * math.cos(p), y + 10 * math.cos(h) * math.cos(p), z + 10 * math.sin(p))
        c = R.cam_at(sc, (x, y, z), tgt, lens=cam['lens'])
        c.data.sensor_width = 36.0
        c.data.sensor_fit = 'HORIZONTAL'
        sc.render.resolution_x = spec['width']
        sc.render.resolution_y = int(round(spec['width'] / cam['aspect']))
        sc.render.filepath = os.path.join(out_dir, cam['id'] + '.png')
        bpy.ops.render.render(write_still=True)
        meta['cams'][cam['id']] = dict(cam, target=list(tgt), res=[sc.render.resolution_x, sc.render.resolution_y])
        print('MATCHED rendered', cam['id'])
    with open(os.path.join(out_dir, 'matched_meta.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)
    print('MATCHED_DONE', len(spec['cams']))


if __name__ == '__main__':
    main()
