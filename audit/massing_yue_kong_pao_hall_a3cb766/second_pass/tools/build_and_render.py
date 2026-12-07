"""Chained main-lane job for massing_yue_kong_pao_hall_a3cb766 (brief section 4, "Current load"):
build -> reopen sanity check -> sp_render set -> matched/close-up renders, all in ONE Blender process.
The asset is written only by the builder's own save; the render steps never save.

python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 --no-quick \
    --timeout 10800 -- --python <ABS this file> -- --out <ABS out.blend> \
    [--builder <ABS builder_rNN.py> --base <ABS base.blend>] \
    [--sp-out <ABS dir> [--sp-res 1100] [--sp-samples 24] [--sp-views a,b]] \
    [--matched-out <ABS dir> [--matched-views a,b] [--matched-scale 1.0] [--matched-samples 16]]
Without --builder the existing --out file is only checked and rendered. Steps without an out dir are skipped.
The reopen check here is a sanity check only; gate claims use fresh_open_check.py on the committed asset.
"""
import hashlib
import os
import runpy
import sys
import time

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
opt = {argv[k]: argv[k + 1] for k in range(0, len(argv) - 1, 2)}
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'massing_yue_kong_pao_hall_a3cb766'
OUT = os.path.abspath(opt['--out'])
T0 = time.time()


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(path, args):
    saved = sys.argv
    sys.argv = [saved[0], '--'] + args
    try:
        runpy.run_path(path, run_name='__main__')
    finally:
        sys.argv = saved
    print('DRIVER_STEP_DONE', os.path.basename(path), 'elapsed_s', round(time.time() - T0, 1), flush=True)


if '--builder' in opt:
    run(os.path.abspath(opt['--builder']), [os.path.abspath(opt['--base']), OUT])
print('DRIVER_ASSET', OUT, 'sha256', sha(OUT), 'bytes', os.path.getsize(OUT), flush=True)

bpy.ops.wm.open_mainfile(filepath=OUT)
col = bpy.data.collections.get('Asset_' + BID)
root = bpy.data.objects.get('AssetRoot')
objs = list(col.all_objects) if col else []
zmin, bad_parent = 1e9, []
for o in objs:
    if o.type == 'MESH':
        zmin = min(zmin, min((o.matrix_world @ Vector(c)).z for c in o.bound_box))
    if o is not root and o.parent is not root:
        bad_parent.append(o.name)
ident = root is not None and all(abs(a - b) < 1e-9 for ra, rb in zip(root.matrix_world, Matrix.Identity(4))
                                 for a, b in zip(ra, rb))
print('DRIVER_REOPEN collection', bool(col), 'objects', len(objs), 'root', root is not None, 'root_identity', ident,
      'not_parented_to_root', len(bad_parent), 'zmin_bbox', round(zmin, 4),
      'images', [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file],
      'libraries', len(bpy.data.libraries), flush=True)

if '--sp-out' in opt:
    args = [OUT, os.path.abspath(opt['--sp-out']), '--collection', 'Asset_' + BID,
            '--res', opt.get('--sp-res', '1100'), '--samples', opt.get('--sp-samples', '24')]
    if '--sp-views' in opt:
        args += ['--views', opt['--sp-views']]
    run(os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py'), args)

if '--matched-out' in opt:
    args = [os.path.abspath(opt['--matched-out']), '--blend', OUT, '--scale', opt.get('--matched-scale', '1.0'),
            '--samples', opt.get('--matched-samples', '16')]
    if '--matched-views' in opt:
        args += ['--views', opt['--matched-views']]
    run(os.path.join(HERE, 'render_matched.py'), args)
print('DRIVER_DONE elapsed_s', round(time.time() - T0, 1))
