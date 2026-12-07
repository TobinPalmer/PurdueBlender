"""Wetherill second pass: run several steps in ONE Blender session (one run_blender slot).

Each step runs an existing script unchanged (runpy, with its own argv after '--') on the asset freshly
re-opened from disk, so no state leaks between steps. Only the build step saves (the builder itself).

  python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry \
      --timeout 21600 -- --python audit/wetherill_laboratory_of_chemistry/second_pass/tools/blender_session.py -- \
      --rev r01 --steps build,fresh,probe,gate,extra,sp [--base <base.blend>] [--scale 0.75] [--samples 16]

Steps: build (assembled builder, --base -> asset), fresh (fresh_open_check.py -> rNN/fresh_open_check.json),
probe (probe_points.py), gate (cut_plan_f2 at scale 0.5 into the cache; stops the session if the E court
monitor laylight renders dark), extra (render_extra.py, all views -> rNN/extra), sp (sp_render.py -> rNN/renders).
Writes rNN/session_steps.json (argv of every step, SHA before/after). Absolute paths only.
"""
import bpy, hashlib, json, os, runpy, shutil, sys, time, argparse

WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry'
ID = 'wetherill_laboratory_of_chemistry'
SP = os.path.join(WC, 'audit', ID, 'second_pass')
TOOLS = os.path.join(SP, 'tools')
ASSET = os.path.join(WC, 'modular', 'buildings', ID + '.blend')
BUILDER = os.path.join(WC, 'modular', 'buildings', 'build_%s_second_pass.py' % ID)
FRESH = os.path.join(WC, 'audit', 'second_pass_rossen_next30', 'tools', 'fresh_open_check.py')
SPR = os.path.join(WC, 'scripts', 'second_pass', 'sp_render.py')
T0 = time.time()


def log(*a):
    print('[SESSION %7.1fs]' % (time.time() - T0), *a, flush=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run_script(path, args, steps, name):
    log('step', name, os.path.basename(path), ' '.join(args))
    steps.append(dict(step=name, script=os.path.relpath(path, WC), argv=list(args), started=time.strftime('%H:%M:%S')))
    t = time.time()
    old = sys.argv
    sys.argv = [bpy.app.binary_path, '--python', path, '--'] + list(args)
    ok = True
    try:
        runpy.run_path(path, run_name='__main__')
    except SystemExit as e:          # a script calling sys.exit() must not end the whole session
        ok = e.code in (None, 0)
        steps[-1]['exit'] = str(e.code)
    except Exception:
        import traceback
        traceback.print_exc()
        ok = False
    finally:
        sys.argv = old
    steps[-1]['ok'] = ok
    steps[-1]['seconds'] = round(time.time() - t, 1)
    log('step', name, 'OK' if ok else 'FAILED', '%.0fs' % steps[-1]['seconds'])
    return ok


def reopen():
    bpy.ops.wm.open_mainfile(filepath=ASSET, load_ui=False)


def monitor_gate(img_path):
    """Mean display value inside the E court monitor (BF x 18.2..22.8, y -10.8..-7.2) on cut_plan_f2
    (top camera centred on BF (0,-3), ortho width 84 m, image axes = building frame), vs the court roof beside it."""
    im = bpy.data.images.load(img_path)
    W, H = im.size
    px = list(im.pixels)
    ppm = W / 84.0

    def mean(x0, x1, y0, y1):
        c0, c1 = int(W / 2 + x0 * ppm), int(W / 2 + x1 * ppm)
        r0, r1 = int(H / 2 + (y0 + 3.0) * ppm), int(H / 2 + (y1 + 3.0) * ppm)   # pixel rows count from the bottom
        s = n = 0
        for r in range(r0, r1):
            for c in range(c0, c1):
                i = 4 * (r * W + c)
                s += (px[i] + px[i + 1] + px[i + 2]) / 3.0
                n += 1
        return s / max(n, 1)
    m, ref = mean(18.2, 22.8, -10.8, -7.2), mean(15.4, 17.6, -14.6, -12.2)
    bpy.data.images.remove(im)
    return m, ref


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--rev', required=True)
    ap.add_argument('--steps', default='build,fresh,probe,gate,extra,sp')
    ap.add_argument('--base', default=os.path.join(CACHE, 'assets', 'base_e94d053c69ce.blend'))
    ap.add_argument('--scale', type=float, default=0.75)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--gate-min', type=float, default=0.25)
    ap.add_argument('--builder', default='')   # default: the frozen revision copy build_<id>_second_pass_<rev>.py
    a = ap.parse_args(argv)
    steps_req = [s for s in a.steps.split(',') if s]
    R = os.path.join(SP, a.rev)
    os.makedirs(R, exist_ok=True)
    steps = []
    builder = a.builder or (BUILDER[:-3] + '_%s.py' % a.rev)
    if not os.path.exists(builder):
        builder = BUILDER
    rec = dict(building_id=ID, revision=a.rev, steps=steps, blender=bpy.app.version_string,
               builder=os.path.relpath(builder, WC))
    if 'build' in steps_req:
        log('builder', builder)
        if not run_script(builder, ['--base', a.base, '--out', ASSET], steps, 'build'):
            rec['stopped'] = 'build failed'
            with open(os.path.join(R, 'session_steps.json'), 'w') as f:
                json.dump(rec, f, indent=1)
            log('BUILD FAILED; session stopped')
            return
        h = sha(ASSET)
        cp = os.path.join(CACHE, 'assets', '%s_%s.blend' % (a.rev, h[:12]))
        shutil.copy2(ASSET, cp)
        log('built sha', h, 'MB %.2f' % (os.path.getsize(ASSET) / 1048576.0), 'cache copy', cp)
        rec['cache_copy'] = cp
    h0 = sha(ASSET)
    rec['asset_sha256'] = h0
    log('asset sha', h0)
    if 'fresh' in steps_req:
        reopen()
        run_script(FRESH, ['Asset_' + ID, 'Building_' + ID, 'AssetRoot_' + ID, os.path.join(R, 'fresh_open_check.json')],
                   steps, 'fresh')
    if 'probe' in steps_req:
        reopen()
        run_script(os.path.join(TOOLS, 'probe_points.py'), [], steps, 'probe')
    if 'gate' in steps_req:
        reopen()
        q = os.path.join(CACHE, 'renders', a.rev + '_gate')
        run_script(os.path.join(TOOLS, 'render_extra.py'), ['--out', q, '--views', 'cut_plan_f2', '--scale', '0.5',
                                                             '--samples', '12'], steps, 'gate')
        try:
            m, ref = monitor_gate(os.path.join(q, 'cut_plan_f2.jpg'))
        except Exception as e:      # no image -> gate unknown; renders continue, recorded as such
            log('GATE could not be measured:', repr(e))
            rec['monitor_gate'] = dict(error=repr(e), min=a.gate_min, passed=None)
        else:
            ok = m >= a.gate_min
            rec['monitor_gate'] = dict(monitor_mean=round(m, 3), court_roof_mean=round(ref, 3), min=a.gate_min,
                                       passed=ok)
            log('GATE monitor mean %.3f court roof mean %.3f -> %s' % (m, ref, 'PASS' if ok else 'FAIL'))
            if not ok:
                rec['stopped'] = 'monitor gate failed'
                steps_req = []
    if 'extra' in steps_req:
        reopen()
        run_script(os.path.join(TOOLS, 'render_extra.py'), ['--out', os.path.join(R, 'extra'), '--scale', str(a.scale),
                                                             '--samples', str(a.samples)], steps, 'extra')
    if 'sp' in steps_req:
        run_script(SPR, [ASSET, os.path.join(R, 'renders'), '--res', '1100', '--samples', '24',
                         '--collection', 'Asset_' + ID], steps, 'sp')
    h1 = sha(ASSET)
    rec['asset_sha256_after'] = h1
    rec['asset_unchanged_after_renders'] = (h0 == h1)
    with open(os.path.join(R, 'session_steps.json'), 'w') as f:
        json.dump(rec, f, indent=1)
    log('session done; sha after', h1, 'unchanged' if h0 == h1 else 'CHANGED!')


main()
