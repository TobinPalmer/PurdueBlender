"""One-slot revision pipeline for psychological_sciences (Blender script; Cycles CPU only).

Runs, in ONE Blender session (to avoid repeated slot waits):
  1. the builder (modular/buildings/build_psychological_sciences_second_pass.py) -> saves the official asset
  2. snapshot: SHA-256, size, exact cache copy cache/psychological_sciences/assets/<rev>_<sha12>.blend,
     per-revision builder copy modular/buildings/build_psychological_sciences_second_pass_<rev>.py
  3. fresh reopen + audit/second_pass_rossen_next30/tools/fresh_open_check.py -> <rev_dir>/fresh_open_check.json,
     plus <rev_dir>/asset_inventory.json (objects, types, hide flags, materials)
  4. official 13-view set: scripts/second_pass/sp_render.py -> <rev_dir>/
  5. matched views + close-ups: tools/render_matched.py -> <rev_dir>/matched/
The render steps re-open the saved file themselves and never save it.

Usage (absolute paths):
  run_blender.py --building psychological_sciences --timeout 5400 -- --python <this> --
      <rev> <base.blend> <out.blend> <rev_dir> [--res 1100] [--samples 24] [--skip-build] [--skip-official]
      [--skip-matched] [--matched-views a,b]
"""
import argparse
import hashlib
import json
import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve()
REPO = HERE.parents[4]
CACHE = REPO.parent / 'cache' / 'psychological_sciences'
BUILDER = REPO / 'modular' / 'buildings' / 'build_psychological_sciences_second_pass.py'
FRESH = REPO / 'audit' / 'second_pass_rossen_next30' / 'tools' / 'fresh_open_check.py'
SPR = REPO / 'scripts' / 'second_pass' / 'sp_render.py'
MATCHED = HERE.parent / 'render_matched.py'
COL, SCENE, ROOT = 'Asset_psychological_sciences', 'Building_psychological_sciences', 'AssetRoot'

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('rev')
ap.add_argument('base')
ap.add_argument('out')
ap.add_argument('rev_dir')
ap.add_argument('--res', default='1100')
ap.add_argument('--samples', default='24')
ap.add_argument('--skip-build', action='store_true')
ap.add_argument('--skip-official', action='store_true')
ap.add_argument('--skip-matched', action='store_true')
ap.add_argument('--matched-views', default='')
ap.add_argument('--log-name', default='pipeline_log.json')     # second job of a revision: e.g. pipeline_log_renders.json
ap.add_argument('--require-built', action='store_true')       # with --skip-build: render only a clean build of rev
a = ap.parse_args(argv)
REV_DIR = Path(a.rev_dir)
REV_DIR.mkdir(parents=True, exist_ok=True)
ARGV0 = sys.argv[0]
LOG = {'rev': a.rev, 'started': time.strftime('%Y-%m-%dT%H:%M:%S'), 'stages': {}}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def stage(name, script, args, run_name='__main__'):
    t0 = time.time()
    sys.argv = [ARGV0, '--'] + [str(x) for x in args]
    code = 0
    try:
        runpy.run_path(str(script), run_name=run_name)
    except SystemExit as e:
        code = e.code if e.code not in (None, 0) else 0
    LOG['stages'][name] = {'seconds': round(time.time() - t0, 1), 'exit': code if isinstance(code, int) else str(code)}
    dump()
    print('PIPELINE stage', name, 'exit', code, 'secs', round(time.time() - t0, 1), flush=True)
    if code:
        raise SystemExit(1)


def dump():
    (REV_DIR / a.log_name).write_text(json.dumps(LOG, indent=1), encoding='utf-8')


# 1. build
if not a.skip_build:
    stage('build', BUILDER, [a.base, a.out, REV_DIR / 'builder_report.json'])
    shutil.copyfile(BUILDER, BUILDER.with_name(f'build_psychological_sciences_second_pass_{a.rev}.py'))

# 2. snapshot
digest = sha256(a.out)
if a.require_built:
    # a queued render-only job must not render an asset that no clean build of this revision saved
    prev = REV_DIR / 'pipeline_log.json'
    P = json.loads(prev.read_text(encoding='utf-8')) if prev.exists() else {}
    st = P.get('stages', {})
    if not (st.get('build', {}).get('exit') == 0 and st.get('fresh_open', {}).get('exit') == 0
            and P.get('asset', {}).get('sha256') == digest):
        LOG['precondition_failed'] = 'no clean build + fresh open of the current asset in pipeline_log.json'
        dump()
        raise SystemExit('PIPELINE precondition failed: ' + LOG['precondition_failed'])
    LOG['built_by'] = {'log': str(prev), 'build_started': P.get('started')}
size = os.path.getsize(a.out)
(CACHE / 'assets').mkdir(parents=True, exist_ok=True)
cache_copy = CACHE / 'assets' / f'{a.rev}_{digest[:12]}.blend'
if not cache_copy.exists():
    shutil.copyfile(a.out, cache_copy)
LOG['asset'] = {'path': a.out, 'sha256': digest, 'size_bytes': size, 'cache_copy': str(cache_copy),
                'cache_copy_sha256': sha256(cache_copy)}
dump()
print('PIPELINE asset', digest, size, flush=True)

# 3. fresh reopen + inventory
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.out))
stage('fresh_open', FRESH, [COL, SCENE, ROOT, REV_DIR / 'fresh_open_check.json'], run_name='fresh_open_check')
col = bpy.data.collections.get(COL)
inv = []
for o in sorted(col.all_objects, key=lambda o: o.name):
    inv.append({'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
                'hide_render': o.hide_render, 'hide_viewport': o.hide_viewport,
                'materials': [m.name for m in getattr(o.data, 'materials', []) if m] if o.data else [],
                'verts': len(o.data.vertices) if o.type == 'MESH' else None})
tc = {}
for r in inv:
    tc[r['type']] = tc.get(r['type'], 0) + 1
(REV_DIR / 'asset_inventory.json').write_text(json.dumps(
    {'asset_sha256': digest, 'type_counts': tc, 'hidden_render': [r['name'] for r in inv if r['hide_render']],
     'materials': sorted(m.name for m in bpy.data.materials if m.users), 'objects': inv}, indent=1), encoding='utf-8')

# 4. official set
if not a.skip_official:
    stage('sp_render', SPR, [a.out, REV_DIR, '--res', a.res, '--samples', a.samples, '--collection', COL])

# 5. matched views
if not a.skip_matched:
    extra = ['--views', a.matched_views] if a.matched_views else []
    stage('matched', MATCHED, [a.out, REV_DIR / 'matched', '--res', a.res, '--samples', a.samples] + extra)

if sha256(a.out) != digest:
    LOG['asset_changed_during_renders'] = True
    dump()
    raise SystemExit('asset changed during renders')
LOG['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S')
dump()
print('PIPELINE_OK', a.rev, digest, flush=True)
