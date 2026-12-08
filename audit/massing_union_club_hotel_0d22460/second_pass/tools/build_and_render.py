"""Union Club Hotel second pass: one Blender session = build a revision, then render it.

Through the throttled wrapper (main queue; builds and renders never use the express lane):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 \
      --timeout 10800 --wait 36000 --log <cache>/logs/job_<rev>.log -- \
      --python audit/massing_union_club_hotel_0d22460/second_pass/tools/build_and_render.py -- \
      --rev r02 --base <ABS first-pass r00 .blend>
Steps (fail closed: any error stops the job; run_blender passes --python-exit-code 1):
 1) SHA-256 of the main builder and its lib/part modules, then the main builder runs in this
    process and saves modular/buildings/<id>.blend; the sources are hashed again afterwards and the
    job stops if they changed while it ran;
 2) SHA-256 of the saved asset, an exact copy <cache>/assets/<rev>_<sha12>.blend (verified by hash),
    the .blend1 backups removed, build_info.json written to audit/<id>/second_pass/<rev>/;
 3) the copy is opened from disk (wm.open_mainfile) and review_r01/tools/review_render.py runs on it:
    fresh_open_check (JSON into second_pass/<rev>/), inspection, the standard 13 sp_render views and
    the reviewer views, all into <cache>/renders/<rev>.
The fresh-open check here re-opens the saved copy inside the build process. It is a pre-review
check only, not a substitute for a reviewer's own fresh Blender process.
"""
import argparse
import hashlib
import json
import os
import runpy
import shutil
import sys
import time

import bpy

# r03: line-buffered stdout, so the --log file keeps the builder's prints (EDGE_FAR, OBJECTS, JOB ...)
# even when the job is killed (r02 lost them at the 00:53Z restart). Tested in Blender 5.2.3 with an
# express --python-expr job on 2026-12-08 (logs/expr_linebuf.log): sys.stdout is an _io.TextIOWrapper,
# line_buffering False -> True after reconfigure.
sys.stdout.reconfigure(line_buffering=True)

BID = 'massing_union_club_hotel_0d22460'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
CACHE = os.path.abspath(os.path.join(REPO, '..', 'cache', BID))
BUILDER = os.path.join(REPO, 'modular', 'buildings', f'build_{BID}_second_pass.py')
MODULES = [os.path.join(REPO, 'modular', 'buildings', 'second_pass', f'build_{BID}_{k}.py')
           for k in ('lib', 'partA', 'partB', 'partC', 'partD')]
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
RENDER = os.path.join(REPO, 'audit', BID, 'second_pass', 'review_r01', 'tools', 'review_render.py')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def rel(p):
    return os.path.relpath(p, REPO).replace('\\', '/')


i = sys.argv.index('--')
base_argv, argv = sys.argv[:i + 1], sys.argv[i + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('--rev', required=True)
ap.add_argument('--base', required=True)
ap.add_argument('--res', default='1100')
ap.add_argument('--samples', default='24')
ap.add_argument('--mres', default='1400')
ap.add_argument('--msamples', default='16')
a = ap.parse_args(argv)
t0 = time.time()
revdir = os.path.join(REPO, 'audit', BID, 'second_pass', a.rev)
os.makedirs(revdir, exist_ok=True)
os.makedirs(os.path.join(CACHE, 'assets'), exist_ok=True)
src_sha = {rel(p): sha256(p) for p in [BUILDER] + MODULES}
print('JOB SOURCES', json.dumps(src_sha))

# 1) build: the main builder reads '-- --base <file>' from sys.argv and saves ASSET
sys.argv = base_argv + ['--base', a.base]
runpy.run_path(BUILDER, run_name='__main__')
print('JOB BUILD DONE', round(time.time() - t0))
after = {k: sha256(os.path.join(REPO, k)) for k in src_sha}
changed = [k for k in src_sha if after[k] != src_sha[k]]
if changed:
    raise RuntimeError(f'builder sources changed while the job ran: {changed}')

# 2) hash, exact cache copy, backup removal, build record
sha = sha256(ASSET)
copy = os.path.join(CACHE, 'assets', f'{a.rev}_{sha[:12]}.blend')
shutil.copyfile(ASSET, copy)
if sha256(copy) != sha:
    raise RuntimeError('cache copy differs from the asset')
removed = []
for b in (ASSET + '1', copy + '1'):
    if os.path.exists(b):
        os.remove(b)
        removed.append(b)
info = {'rev': a.rev, 'asset': rel(ASSET), 'sha256': sha, 'bytes': os.path.getsize(ASSET),
        'cache_copy': copy, 'base': a.base, 'base_sha256': sha256(a.base),
        'builder_sources_sha256': src_sha, 'backups_removed': removed,
        'built_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'build_seconds': round(time.time() - t0)}
with open(os.path.join(revdir, 'build_info.json'), 'w', encoding='utf-8') as f:
    json.dump(info, f, indent=1)
print('JOB ASSET', sha, info['bytes'], copy)

# 3) open the copy from disk and render it (fresh check JSON into the repo revision folder)
bpy.ops.wm.open_mainfile(filepath=copy)
out = os.path.join(CACHE, 'renders', a.rev)
sys.argv = base_argv + [out, '--fresh', os.path.join(revdir, 'fresh_open_check.json'),
                        '--inspect', os.path.join(out, 'inspect_copy.json'), '--std',
                        '--res', a.res, '--samples', a.samples, '--mres', a.mres, '--msamples', a.msamples]
runpy.run_path(RENDER, run_name='__main__')
print('JOB DONE', round(time.time() - t0), 'sha', sha)
