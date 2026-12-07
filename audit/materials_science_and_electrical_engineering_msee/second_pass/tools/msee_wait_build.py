"""Guard placed in front of the stock official harness so the render job can take its queue ticket early:

  run_blender.py --building materials_science_and_electrical_engineering_msee --timeout 2400 --
      --python <this file> --python scripts/second_pass/sp_render.py -- <asset.blend> <out_dir> --res 1100 ...

It reads only files (no bpy data): it waits at most MSEE_WAIT_MAX seconds (default 900) until the builder log
MSEE_BUILDER_LOG is newer than MSEE_T0 (epoch seconds), its out_sha256 equals the SHA-256 of <asset.blend>,
stats.z_min >= -0.021 and no below-grade warning is logged. Otherwise it exits 2, so sp_render.py never
renders a stale or failed build. sp_render.py itself runs unmodified with its normal arguments.
"""
import hashlib
import json
import os
import sys
import time


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def check(asset, blog, t0):
    if not os.path.exists(blog) or os.path.getmtime(blog) < t0:
        return False, 'builder log not written yet'
    try:
        with open(blog, encoding='utf-8') as fh:
            log = json.load(fh)
    except (OSError, ValueError) as e:
        return False, 'builder log unreadable: %s' % e
    zmin = log.get('stats', {}).get('z_min')
    if any('below grade' in w for w in log.get('warnings', [])) or zmin is None or zmin < -0.021:
        return None, 'below-grade build (z_min %s)' % zmin
    sha = sha256(asset)
    if sha != log.get('out_sha256'):
        return False, 'asset sha %s != log %s' % (sha[:12], str(log.get('out_sha256'))[:12])
    return True, 'sha %s z_min %s' % (sha, zmin)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    asset = os.path.abspath(argv[0])
    blog = os.environ['MSEE_BUILDER_LOG']
    t0 = float(os.environ['MSEE_T0'])
    tmax = float(os.environ.get('MSEE_WAIT_MAX', '900'))
    start = time.time()
    while True:
        ok, why = check(asset, blog, t0)
        if ok:
            print('MSEE2 wait: build ready after %.0fs: %s' % (time.time() - start, why))
            return
        if ok is None or time.time() - start > tmax:
            print('MSEE2 wait: GIVE UP after %.0fs: %s' % (time.time() - start, why))
            sys.stdout.flush()
            sys.exit(2)
        time.sleep(5)


main()
