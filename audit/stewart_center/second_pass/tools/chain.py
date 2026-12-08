"""Run several stewart_center steps in ONE Blender session, so a revision needs one run_blender slot.

python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center --timeout 14400 -- \
    <base copy .blend if 'build' is a step, else the asset> \
    --python audit/stewart_center/second_pass/tools/chain.py -- \
    --steps build,fresh,sp,int,matched --asset <ABS asset> --rev-dir <ABS audit rNN dir> --cache-dir <ABS cache rNN dir> \
    [--samples 24] [--scale 0.75] [--mscale 0.6] [--int-views a,b] [--sp-samples 24]

Each step runs the unchanged tool script with runpy (sys.argv patched); every step after 'build' reopens the saved
asset from disk first. Absolute paths only. The asset is only written by the 'build' step (the builder's own save).

Builder snapshot: the 'build' step first copies the live builder to <cache-dir>/builder_snapshot.py and executes that
copy, so the per-revision builder copy (run_revision.ps1) is exactly the code that built the asset, even if the live
builder is edited while the job waits in the queue. Its SHA-256 is logged (CHAIN_BUILDER) and added to build_report.json.

Extra views: if <cache-dir>/extra_views.txt exists when the job starts (comma or newline separated view names) and
--int-views was given, those views are appended to the 'int' step (logged as CHAIN_EXTRA_VIEWS). This lets a job that
is already waiting in the queue cover more views without taking a second slot.
"""
import hashlib
import json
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
# Overrides read when the job gets its slot (so a queued job can be retargeted without losing its queue place):
#   <cache-dir>/steps_override.txt      replaces --steps (comma separated)
#   <cache-dir>/int_views_override.txt  replaces --int-views
#   <cache-dir>/builder_source.txt      absolute path of the builder file to snapshot instead of the live builder
_ov = os.path.join(CACHE, 'steps_override.txt')
if os.path.exists(_ov):
    STEPS = [s.strip() for s in open(_ov, encoding='utf-8').read().replace('\n', ',').split(',') if s.strip()]
    print('CHAIN_STEPS_OVERRIDE', ','.join(STEPS), flush=True)
SAMPLES = arg('--samples', '24')
SCALE = arg('--scale', '0.75')
MSCALE = arg('--mscale', '0.6')
SP_SAMPLES = arg('--sp-samples', '24')
INT_VIEWS = arg('--int-views', '')
_iv = os.path.join(CACHE, 'int_views_override.txt')
if os.path.exists(_iv):
    INT_VIEWS = ','.join(v.strip() for v in open(_iv, encoding='utf-8').read().replace('\n', ',').split(',') if v.strip())
    print('CHAIN_INT_VIEWS_OVERRIDE', INT_VIEWS, flush=True)
EXTRA = os.path.join(CACHE, 'extra_views.txt')
if INT_VIEWS and os.path.exists(EXTRA):
    _x = [v.strip() for v in open(EXTRA, encoding='utf-8').read().replace('\n', ',').split(',') if v.strip()]
    _have = [v for v in INT_VIEWS.split(',') if v]
    INT_VIEWS = ','.join(_have + [v for v in _x if v not in _have])
    print('CHAIN_EXTRA_VIEWS', ','.join(_x), flush=True)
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
    os.makedirs(CACHE, exist_ok=True)
    _live = os.path.join(WC, 'modular', 'buildings', 'build_stewart_center_second_pass.py')
    _bs = os.path.join(CACHE, 'builder_source.txt')
    if os.path.exists(_bs):
        _live = open(_bs, encoding='utf-8').read().strip()
        print('CHAIN_BUILDER_SOURCE', _live, flush=True)
    _src = open(_live, 'rb').read()
    _snap = os.path.join(CACHE, 'builder_snapshot.py')
    open(_snap, 'wb').write(_src)
    _bsha = hashlib.sha256(_src).hexdigest()
    print('CHAIN_BUILDER sha256=%s bytes=%d snapshot=%s' % (_bsha, len(_src), _snap), flush=True)
    _rep = os.path.join(REV, 'build_report.json')
    if not run('build', _snap, ['--out', ASSET, '--report', _rep], reopen=False):
        STEPS = []                         # never render a stale asset after a failed build
    elif os.path.exists(_rep):
        _d = json.load(open(_rep, encoding='utf-8'))
        _d['builder_sha256'] = _bsha
        _d['builder_bytes'] = len(_src)
        json.dump(_d, open(_rep, 'w', encoding='utf-8'), indent=1)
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
