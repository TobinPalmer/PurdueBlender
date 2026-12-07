"""MSEE second pass: first script of ONE chained main-lane job (replaces the old sleeping wait guard).

  run_blender.py --building materials_science_and_electrical_engineering_msee --timeout T -- \
      --python <this file> --python scripts/second_pass/sp_render.py --python <msee_views.py> -- \
      <asset.blend> <ABS out_dir> --res 1100 --samples 24 --collection Asset_<id>

Env: MSEE_BUILDER_LOG (builder_log.json), MSEE_T0 (epoch s), MSEE_BASE (r00 base .blend), MSEE_REV (rNN).
msee_views.py takes its own arguments from MSEE_VIEWS_ARGS in that chain.

If the asset already holds a valid build it does nothing; otherwise it builds it in this session (open the
base file, run the builder, check z_min) and restores sys.argv, so the next scripts get their own arguments.
Valid build = builder log newer than MSEE_T0 and newer than the builder source, out_sha256 == SHA-256(asset),
stats.z_min >= -0.021 and no below-grade warning.
It never sleeps waiting for another queued job. Only when another Blender process is building right now
(live build.lock, younger than 30 min) does it wait for that build, at most 10 minutes.
Exit 2 = lock still held, exit 3 = below-grade build: Blender stops the chain (--python-exit-code 1).
msee_build_views.py imports ensure() from here for the build + views job.
"""
import hashlib
import json
import os
import runpy
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'materials_science_and_electrical_engineering_msee'
BUILDER = os.path.join(WC, 'modular', 'buildings', 'build_%s_second_pass.py' % BID)
CACHE = os.path.abspath(os.path.join(WC, '..', 'cache', BID))
LOCK = os.path.join(CACHE, 'build.lock')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def pid_alive(pid):
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    except Exception:
        return False


def valid(asset, blog, t0):
    if not os.path.exists(blog) or not os.path.exists(asset):
        return False, 'no builder log or asset'
    m = os.path.getmtime(blog)
    if m < t0:
        return False, 'builder log older than T0'
    if m < os.path.getmtime(BUILDER):
        return False, 'builder source edited after the last build'
    try:
        with open(blog, encoding='utf-8') as fh:
            log = json.load(fh)
    except (OSError, ValueError) as e:
        return False, 'builder log unreadable: %s' % e
    zmin = log.get('stats', {}).get('z_min')
    if any('below grade' in w for w in log.get('warnings', [])) or zmin is None or zmin < -0.021:
        return False, 'last build was below grade (z_min %s)' % zmin
    sha = sha256(asset)
    if sha != log.get('out_sha256'):
        return False, 'asset sha %s != log %s' % (sha[:12], str(log.get('out_sha256'))[:12])
    return True, 'sha %s z_min %s' % (sha, zmin)


def lock_holder():
    try:
        if time.time() - os.path.getmtime(LOCK) > 1800:
            return None
        with open(LOCK, encoding='utf-8') as fh:
            d = json.load(fh)
        return d if pid_alive(d.get('pid', 0)) else None
    except (OSError, ValueError):
        return None


def build(asset, blog, rev, base):
    os.makedirs(CACHE, exist_ok=True)
    with open(LOCK, 'w', encoding='utf-8') as fh:
        json.dump({'pid': os.getpid(), 'since': time.strftime('%Y-%m-%dT%H:%M:%S'), 'asset': asset}, fh)
    try:
        if base:
            import bpy
            bpy.ops.wm.open_mainfile(filepath=os.path.abspath(base))
        saved = sys.argv
        sys.argv = [saved[0], '--', '--out', asset, '--log', blog, '--rev', rev]
        try:
            runpy.run_path(BUILDER, run_name='__main__')
        finally:
            sys.argv = saved
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass
    with open(blog, encoding='utf-8') as fh:
        log = json.load(fh)
    zmin = log.get('stats', {}).get('z_min')
    bad = [w for w in log.get('warnings', []) if 'below grade' in w]
    print('MSEE2 ensure: built %s z_min %s warnings %s' % (log.get('out_sha256'), zmin, log.get('warnings')),
          flush=True)
    if bad or zmin is None or zmin < -0.021:
        print('MSEE2 ensure: ABORT (below-grade geometry)', flush=True)
        sys.exit(3)


def ensure(asset, blog, rev, t0, base=None, wait_lock=600):
    """Return 'reused' or 'built'. base=None: the base file is already open in this session."""
    asset = os.path.abspath(asset)
    start = time.time()
    while True:
        ok, why = valid(asset, blog, t0)
        if ok:
            print('MSEE2 ensure: reuse existing build: %s' % why, flush=True)
            return 'reused'
        holder = lock_holder()
        if holder is None:
            break
        if time.time() - start > wait_lock:
            print('MSEE2 ensure: GIVE UP, build lock still held by %s' % holder, flush=True)
            sys.exit(2)
        time.sleep(10)
    print('MSEE2 ensure: building (%s)' % why, flush=True)
    build(asset, blog, rev, base)
    return 'built'


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    ensure(argv[0], os.environ['MSEE_BUILDER_LOG'], os.environ.get('MSEE_REV', 'r02'),
           float(os.environ['MSEE_T0']), base=os.environ['MSEE_BASE'])


if __name__ == '__main__':
    main()
