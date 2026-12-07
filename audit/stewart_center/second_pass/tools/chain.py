"""Run several stewart_center steps in ONE Blender session, so a revision needs one run_blender slot.

python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center --timeout 14400 -- \
    <base copy .blend if 'build' is a step, else the asset> \
    --python audit/stewart_center/second_pass/tools/chain.py -- \
    --steps build,fresh,sp,int,matched --asset <ABS asset> --rev-dir <ABS audit rNN dir> --cache-dir <ABS cache rNN dir> \
    [--samples 24] [--scale 0.75] [--mscale 0.6] [--int-views a,b] [--sp-samples 24]

Each step runs the unchanged tool script with runpy (sys.argv patched); every step after 'build' reopens the saved
asset from disk first. Absolute paths only. The asset is only written by the 'build' step (the builder's own save).
"""
import os
import runpy
import sys
import time
import traceback

import bpy

ARGV = sys.argv[sys.argv.index('--') + 1:]


def arg(n, d=None):
    return ARGV[ARGV.index(n) + 1] if n in ARGV else d


WC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
STEPS = arg('--steps', '').split(',')
ASSET = arg('--asset')
REV = arg('--rev-dir')
CACHE = arg('--cache-dir')
for _p in (ASSET, REV, CACHE):
    assert _p and os.path.isabs(_p), 'absolute --asset, --rev-dir and --cache-dir required'
SAMPLES = arg('--samples', '24')
SCALE = arg('--scale', '0.75')
MSCALE = arg('--mscale', '0.6')
SP_SAMPLES = arg('--sp-samples', '24')
INT_VIEWS = arg('--int-views', '')
T = os.path.join('audit', 'stewart_center', 'second_pass', 'tools')
RESULTS = []


def run(name, script, args, reopen=True):
    t0 = time.time()
    try:
        if reopen:
            bpy.ops.wm.open_mainfile(filepath=ASSET)
        sys.argv = ['blender', '--'] + args
        runpy.run_path(os.path.join(WC, script), run_name='__main__')
        ok = True
    except SystemExit as exc:
        ok = exc.code in (0, None)
    except Exception:
        traceback.print_exc()
        ok = False
    RESULTS.append((name, ok, round(time.time() - t0)))
    print('CHAIN_STEP %s %s %ds' % (name, 'OK' if ok else 'FAIL', time.time() - t0), flush=True)
    return ok


if 'build' in STEPS:
    if not run('build', os.path.join('modular', 'buildings', 'build_stewart_center_second_pass.py'),
               ['--out', ASSET, '--report', os.path.join(REV, 'build_report.json')], reopen=False):
        STEPS = []                         # never render a stale asset after a failed build
if 'fresh' in STEPS:
    run('fresh', os.path.join('audit', 'second_pass_rossen_next30', 'tools', 'fresh_open_check.py'),
        ['Asset_stewart_center', 'Building_stewart_center', 'AssetRoot_stewart_center',
         os.path.join(REV, 'fresh_open_check.json')])
if 'sp' in STEPS:                          # sp_render opens the asset itself
    run('sp', os.path.join('scripts', 'second_pass', 'sp_render.py'),
        [ASSET, REV, '--collection', 'Asset_stewart_center', '--samples', SP_SAMPLES], reopen=False)
if 'int' in STEPS:
    a = ['--out', os.path.join(CACHE, 'interiors'), '--samples', SAMPLES, '--scale', SCALE]
    if INT_VIEWS:
        a += ['--views', INT_VIEWS]
    run('int', os.path.join(T, 'render_interiors.py'), a)
if 'matched' in STEPS:
    run('matched', os.path.join(T, 'render_interiors.py'),
        ['--out', os.path.join(CACHE, 'matched'), '--matched', '--samples', SAMPLES, '--scale', MSCALE])
print('CHAIN_DONE', ' '.join('%s=%s/%ds' % (n, 'ok' if ok else 'FAIL', s) for n, ok, s in RESULTS), flush=True)
