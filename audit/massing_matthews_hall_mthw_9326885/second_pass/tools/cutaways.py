"""Interior-status cutaways (brief 1.6): one section render per main axis. Render-only; never saves.

  run_blender.py --building <id> -- --python <abs>/cutaways.py -- <asset.blend> <abs out_dir> <collection>
      [--res 900] [--samples 16]

Reuses the scene helpers of scripts/second_pass/sp_render.py (setup_scene, add_ground, cam_at,
world_bounds). Each view is an orthographic camera whose clip_start cuts the building at its
mid-plane; point lights placed just behind the cut light the inside (the clipped half still
casts shadows for the sun and sky). Writes <out>/<view>.png and <out>/cutaways.json.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys

import bpy
from mathutils import Vector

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
    ap.add_argument('blend'); ap.add_argument('out'); ap.add_argument('collection')
    ap.add_argument('--res', type=int, default=900)
    ap.add_argument('--samples', type=int, default=16)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    with open(a.blend, 'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
    col = bpy.data.collections[a.collection]
    objs = list(col.all_objects)
    mn, mx = R.world_bounds(objs)
    sc = R.setup_scene(a.res)
    sc.cycles.samples = a.samples
    R.add_ground(mn, mx)
    c = (mn + mx) / 2
    size = mx - mn
    meta = {'asset': a.blend, 'asset_sha256': digest, 'collection': col.name,
            'objects': sorted([o.name, o.type, [u.name for u in o.users_collection]] for o in objs),
            'bounds_min': list(mn), 'bounds_max': list(mx), 'views': {}}
    off = 40.0
    views = {
        # cut on the E-W mid-plane (y = centre), looking north into the northern half
        'section_ew_look_north': ((c.x, mn.y - off, c.z), (c.x, mx.y + 10, c.z), off + size.y / 2,
                                  max(size.x, size.z) * 1.2, Vector((0, 1.5, 0)), 'x'),
        # cut on the N-S mid-plane (x = centre), looking west into the western half
        'section_ns_look_west': ((mx.x + off, c.y, c.z), (mn.x - 10, c.y, c.z), off + size.x / 2,
                                 max(size.y, size.z) * 1.1, Vector((-1.5, 0, 0)), 'y'),
    }
    for nm, (loc, tgt, clip, ortho, push, along) in views.items():
        for o in list(bpy.data.objects):
            if o.name.startswith('SP_Cam') or o.name.startswith('SP_CutLight'):
                bpy.data.objects.remove(o, do_unlink=True)
        cam = R.cam_at(sc, loc, tgt, ortho=ortho)
        cam.data.clip_start = clip
        lights = []
        for i in range(5):
            f = (i + 0.5) / 5
            p = Vector(c)
            if along == 'x':
                p.x = mn.x + size.x * f
            else:
                p.y = mn.y + size.y * f
            for zf in (0.25, 0.7):
                p.z = mn.z + size.z * zf
                ld = bpy.data.lights.new('SP_CutLight', 'POINT')
                ld.energy = 1500.0
                lo = bpy.data.objects.new('SP_CutLight', ld)
                lo.location = p + push
                sc.collection.objects.link(lo)
                lights.append(list(lo.location))
        sc.render.filepath = os.path.join(a.out, nm + '.png')
        bpy.ops.render.render(write_still=True)
        meta['views'][nm] = {'camera_loc': list(loc), 'target': list(tgt), 'clip_start': clip,
                             'ortho_scale': ortho, 'interior_point_lights': lights}
        print('rendered', nm, flush=True)
    meta['settings'] = {'engine': 'CYCLES CPU', 'samples': a.samples, 'res_x': sc.render.resolution_x,
                        'res_y': sc.render.resolution_y}
    with open(os.path.join(a.out, 'cutaways.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=1)


if __name__ == '__main__':
    main()
