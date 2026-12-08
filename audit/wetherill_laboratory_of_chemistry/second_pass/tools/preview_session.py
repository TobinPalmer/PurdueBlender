"""Wetherill second pass: fast iteration preview in ONE Blender job. Never touches the official asset.

Builds a builder into a CACHE preview .blend (--out-blend), re-opens it, then renders chosen render_extra.py views
plus extra camera specs from a JSON file (same keys as render_extra VIEWS; 'base': 'INT' or 'EXT'), at low
resolution. render_extra.py itself is not modified (its VIEWS dict is extended in memory only).

  python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry \
      --timeout 7200 -- --python <abs>/preview_session.py -- --builder <abs builder.py> \
      --out-blend <abs cache .blend> --out <abs dir> [--views a,b] [--cams <abs json>] [--scale 0.5]
      [--samples 8] [--no-build]
"""
import bpy, json, os, runpy, sys, time, argparse

WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry'
TOOLS = os.path.join(WC, 'audit', 'wetherill_laboratory_of_chemistry', 'second_pass', 'tools')
ASSET = os.path.join(WC, 'modular', 'buildings', 'wetherill_laboratory_of_chemistry.blend')
T0 = time.time()


def log(*a):
    print('[PREVIEW %7.1fs]' % (time.time() - T0), *a, flush=True)


def tup(v):
    return tuple(tup(x) for x in v) if isinstance(v, (list, tuple)) else v


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--builder', required=True)
    ap.add_argument('--base', default=os.path.join(CACHE, 'assets', 'base_e94d053c69ce.blend'))
    ap.add_argument('--out-blend', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--views', default='')
    ap.add_argument('--cams', default='')
    ap.add_argument('--scale', type=float, default=0.5)
    ap.add_argument('--samples', type=int, default=8)
    ap.add_argument('--no-build', action='store_true')
    a = ap.parse_args(argv)
    for p in (a.builder, a.out_blend, a.out):
        if not os.path.isabs(p):
            raise SystemExit('absolute paths only: %s' % p)
    if os.path.normcase(os.path.abspath(a.out_blend)) == os.path.normcase(ASSET):
        raise SystemExit('preview must not write the official asset')
    if not a.no_build:
        old = sys.argv
        sys.argv = [bpy.app.binary_path, '--python', a.builder, '--', '--base', a.base, '--out', a.out_blend]
        try:
            runpy.run_path(a.builder, run_name='__main__')
        except SystemExit as e:
            if e.code not in (None, 0):
                raise
        finally:
            sys.argv = old
        log('built', a.out_blend, 'MB %.2f' % (os.path.getsize(a.out_blend) / 1048576.0))
    bpy.ops.wm.open_mainfile(filepath=a.out_blend, load_ui=False)
    g = runpy.run_path(os.path.join(TOOLS, 'render_extra.py'), run_name='rx_preview')
    V = g['VIEWS']
    extra = []
    if a.cams:
        for name, spec in json.load(open(a.cams)).items():
            v = dict(g[spec.pop('base', 'INT')])
            v.update({k: tup(x) for k, x in spec.items()})
            V[name] = v
            extra.append(name)
    names = [n for n in a.views.split(',') if n] + [n for n in extra if n not in a.views.split(',')]
    os.makedirs(a.out, exist_ok=True)
    sys.argv = [bpy.app.binary_path, '--python', 'render_extra.py', '--', '--out', a.out, '--views', ','.join(names),
                '--scale', str(a.scale), '--samples', str(a.samples)]
    g['main']()
    log('preview done', len(names), 'views ->', a.out)


main()
