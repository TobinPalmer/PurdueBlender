"""Forney Hall (FRNY) second-pass pipeline: build / qc / full.  Plain Python 3; Blender only via run_blender.py.

  python audit/<id>/second_pass/tools/pipeline.py build --rev r01
  python audit/<id>/second_pass/tools/pipeline.py qc --tag r01d [--views a,b,group:interior] [--res 700] [--samples 8]
  python audit/<id>/second_pass/tools/pipeline.py full --rev r01 [--prev baseline|rNN] [--skip-sp] [--skip-extra]

* build: runs the builder on the exact first-pass base (cache/<id>/assets/base_24d28f56.blend), saves the asset at
  its official path, keeps the byte-exact copy cache/<id>/assets/<rev>_<sha12>.blend, runs the reopen check
  (fresh_open_check.py) into audit/<id>/second_pass/<rev>/ and writes build_info.json.
* qc: cheap render_extra views into cache/<id>/qc/<tag>/ plus contact sheets (never committed).
* full: copies the builder to build_<id>_second_pass_<rev>.py, renders the official sp_render set and every
  render_extra view into cache/<id>/renders/<rev>/ (full-size PNG), then writes JPEG copies (q 90), render
  metadata, matched comparison sheets, before/after sheets and contact sheets into audit/<id>/second_pass/<rev>/.
All Blender output paths are absolute.  Every committed image is <= 2 MB.
"""
import os, sys, json, glob, time, shutil, hashlib, subprocess, argparse, datetime
from PIL import Image, ImageDraw

BID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, HERE)
import sheets  # noqa: E402

CACHE = os.path.abspath(os.path.join(WC, '..', 'cache', BID))
SP = os.path.join(WC, 'audit', BID, 'second_pass')
ASSET = os.path.join(WC, 'modular', 'buildings', BID + '.blend')
BUILDER = os.path.join(WC, 'modular', 'buildings', 'second_pass', 'build_%s_second_pass.py' % BID)
BASE = os.path.join(CACHE, 'assets', 'base_24d28f56.blend')
BASE_SHA = '24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216'
TOOLS = os.path.join(WC, 'audit', 'second_pass_rossen_next30', 'tools')
RB = [sys.executable, os.path.join(TOOLS, 'run_blender.py'), '--building', BID, '--']
FOC = os.path.join(TOOLS, 'fresh_open_check.py')
SPR = os.path.join(WC, 'scripts', 'second_pass', 'sp_render.py')
EXTRA = os.path.join(HERE, 'render_extra.py')
COLN, SCENE, ROOT = 'Asset_' + BID, 'Building_' + BID, 'AssetRoot'
OFFICIAL = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
            'eye_south', 'eye_north', 'eye_east', 'eye_west']
PAIRS = [('F01', 'match_F01'), ('F02', 'match_F02'), ('P01', 'match_P01'), ('P02', 'match_P02'),
         ('A425', 'match_A425'), ('A427', 'match_A427'), ('D07', 'roof'), ('D08', 'close_roof_junction'),
         ('I01', 'int_i01_wall'), ('I02', 'int_corridor_sw'), ('I03', 'int_lobby_display')]
WIP = os.path.join(CACHE, 'assets', 'wip.blend')
QC_DEFAULT = ('close_atrium_top,close_add_step,cut_x14,cut_y45,plan_G,plan_F1,int_auditorium,int_lobby_display,'
              'int_atrium,int_atrium_ne,close_roof_junction,close_addition_arc')
LOG = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd, tail=25):
    log('RUN', ' '.join(os.path.basename(c) if (os.path.isabs(c) and len(c) > 60) else c for c in cmd))
    t0 = time.time()
    p = subprocess.run(cmd, cwd=WC, capture_output=True, text=True, encoding='utf-8', errors='replace')
    lines = ((p.stdout or '') + (p.stderr or '')).strip().splitlines()
    for ln in lines[-tail:]:
        log('  |', ln[:400])
    log('  -> exit', p.returncode, 'in %.0f s' % (time.time() - t0))
    return p.returncode


def to_jpg(src, dst, q=90):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.open(src).convert('RGB').save(dst, quality=q, optimize=True)


def find_ref(key):
    for pat in (key + '_*', key + '-*', key + '.*'):
        hits = sorted(h for h in glob.glob(os.path.join(SP, 'sources', pat)) if h.lower().endswith(('.jpg', '.jpeg', '.png')))
        if hits:
            return hits[0]
    return None


def find_dir_with(root, name):
    for dp, dn, fn in os.walk(root):
        for ext in ('.png', '.jpg'):
            if name + ext in fn:
                return dp, ext
    return None, None


def before_after(bdir, bext, adir, names, out, title, w=760):
    rows = []
    for n in names:
        pb, pa = os.path.join(bdir, n + bext), os.path.join(adir, n + '.png')
        if os.path.exists(pb) and os.path.exists(pa):
            ib = Image.open(pb).convert('RGB'); ia = Image.open(pa).convert('RGB')
            rows.append((n, ib.resize((w, int(ib.height * w / ib.width)), Image.LANCZOS),
                         ia.resize((w, int(ia.height * w / ia.width)), Image.LANCZOS)))
    if not rows:
        log('no before/after pairs for', out)
        return
    top, lab = 30, 20
    H = top + sum(max(r[1].height, r[2].height) + lab for r in rows)
    s = Image.new('RGB', (2 * w + 10, H), (255, 255, 255))
    d = ImageDraw.Draw(s); f = sheets.font(15)
    d.text((6, 6), title, fill=(0, 0, 0), font=sheets.font(17))
    y = top
    for n, ib, ia in rows:
        d.text((4, y + 2), n + ' - before', fill=(0, 0, 0), font=f)
        d.text((w + 14, y + 2), n + ' - after', fill=(0, 0, 0), font=f)
        s.paste(ib, (0, y + lab)); s.paste(ia, (w + 10, y + lab))
        y += max(ib.height, ia.height) + lab
    sheets.save_jpg(s, out)


def chunked_contact(imgs, out_stem, title, cols=3, per=9):
    imgs = [p for p in imgs if os.path.exists(p)]
    for ci in range(0, len(imgs), per):
        suffix = '' if ci == 0 else '_%d' % (ci // per + 1)
        sheets.contact(imgs[ci:ci + per], out_stem + suffix + '.jpg', cols=cols, width=1600, title=title)


def do_build(rev):
    if not os.path.exists(BASE) or sha256(BASE) != BASE_SHA:
        log('BASE missing or wrong sha:', BASE)
        return 1
    rc = run(RB + [BASE, '--python', BUILDER, '--', ASSET], tail=40)
    if rc != 0:
        return rc
    sha = sha256(ASSET); size = os.path.getsize(ASSET)
    keep = os.path.join(CACHE, 'assets', '%s_%s.blend' % (rev, sha[:12]))
    shutil.copy2(ASSET, keep)
    out = os.path.join(SP, rev)
    os.makedirs(out, exist_ok=True)
    foc = os.path.join(out, 'fresh_open_check.json')
    rc2 = run(RB + [ASSET, '--python', FOC, '--', COLN, SCENE, ROOT, foc], tail=15)
    info = {'revision': rev, 'asset_path': os.path.relpath(ASSET, WC).replace('\\', '/'), 'asset_sha256': sha,
            'size_bytes': size, 'cache_copy': keep, 'base_asset_sha256': BASE_SHA,
            'builder': os.path.relpath(BUILDER, WC).replace('\\', '/'),
            'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
            'fresh_open_check_exit': rc2}
    with open(os.path.join(out, 'build_info.json'), 'w') as fh:
        json.dump(info, fh, indent=1)
    log('SHA', sha, 'size', size, 'cache copy', keep)
    if os.path.exists(foc):
        log('FOC', open(foc).read()[:3000])
    return rc2


def do_wip():
    """Build the current builder into cache/assets/wip.blend (never touches the official asset)."""
    if not os.path.exists(BASE) or sha256(BASE) != BASE_SHA:
        log('BASE missing or wrong sha:', BASE)
        return 1
    rc = run(RB + [BASE, '--python', BUILDER, '--', WIP], tail=40)
    if rc == 0 and os.path.exists(WIP):
        log('WIP sha', sha256(WIP), 'size', os.path.getsize(WIP))
    return rc


def do_qc(tag, views, res, samples, blend=None):
    out = os.path.join(CACHE, 'qc', tag)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    src = os.path.abspath(blend) if blend else ASSET
    rc = run(RB + ['--python', EXTRA, '--', src, out, '--views', views, '--res', str(res), '--samples', str(samples)], tail=8)
    names = [v for v in views.split(',') if v and not v.startswith('group:')]
    fresh = [p for p in sorted(glob.glob(os.path.join(out, '*.png'))) if os.path.getmtime(p) >= t0 - 1]
    order = [os.path.join(out, n + '.png') for n in names]
    imgs = [p for p in order if p in fresh] + [p for p in fresh if p not in order]
    chunked_contact(imgs, os.path.join(out, 'qc_sheet'), '%s  sha %s' % (tag, sha256(src)[:12]))
    return rc


def do_full(rev, prev, skip_sp, skip_extra, res, samples, xres, xsamples):
    out = os.path.join(SP, rev)
    raw = os.path.join(CACHE, 'renders', rev)
    os.makedirs(out, exist_ok=True); os.makedirs(raw, exist_ok=True)
    shutil.copy2(BUILDER, BUILDER[:-3] + '_%s.py' % rev)
    sha = sha256(ASSET)
    rc = 0
    if not skip_sp:
        rc |= run(RB + ['--python', SPR, '--', ASSET, raw, '--res', str(res), '--samples', str(samples), '--collection', COLN], tail=10)
    if not skip_extra:
        rc |= run(RB + ['--python', EXTRA, '--', ASSET, os.path.join(raw, 'extra'), '--res', str(xres), '--samples', str(xsamples)], tail=10)
    n = 0
    for dp, dn, fn in os.walk(raw):
        for f in fn:
            src = os.path.join(dp, f)
            dst = os.path.join(out, os.path.relpath(src, raw))
            if f.lower().endswith('.png'):
                to_jpg(src, os.path.splitext(dst)[0] + '.jpg'); n += 1
            elif f.lower().endswith('.json'):
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
    log('jpeg copies written:', n)
    chunked_contact([os.path.join(raw, v + '.png') for v in OFFICIAL], os.path.join(out, 'contact_official'),
                    '%s official sp_render set  sha %s' % (rev, sha[:12]), cols=4, per=16)
    meta_p = os.path.join(raw, 'extra', 'render_meta.json')
    if os.path.exists(meta_p):
        groups = {}
        for k, v in json.load(open(meta_p))['views'].items():
            groups.setdefault(v['group'], []).append(k)
        for g, names in groups.items():
            chunked_contact([os.path.join(raw, 'extra', k + '.png') for k in names], os.path.join(out, 'extra', 'contact_' + g),
                            '%s %s views  sha %s' % (rev, g, sha[:12]))
    comp = os.path.join(out, 'comparisons')
    os.makedirs(comp, exist_ok=True)
    for key, view in PAIRS:
        ref = find_ref(key)
        ren = os.path.join(raw, view + '.png') if view in OFFICIAL else os.path.join(raw, 'extra', view + '.png')
        if ref and os.path.exists(ren):
            sheets.pair(ref, ren, os.path.join(comp, '%s_vs_%s.jpg' % (key, view)),
                        '%s reference (left)  |  %s render %s (right)' % (key, rev, view))
        else:
            log('missing pair', key, ref, ren)
    if prev == 'baseline':
        bdir, bext = find_dir_with(os.path.join(SP, 'baseline_next30'), 'north')
        bextra = None
    else:
        bdir, bext = os.path.join(CACHE, 'renders', prev), '.png'
        bextra = os.path.join(bdir, 'extra')
    if bdir:
        before_after(bdir, bext, raw, OFFICIAL[:7], os.path.join(comp, 'before_after_%s_1.jpg' % prev),
                     'before = %s (left)  |  after = %s (right)' % (prev, rev))
        before_after(bdir, bext, raw, OFFICIAL[7:], os.path.join(comp, 'before_after_%s_2.jpg' % prev),
                     'before = %s (left)  |  after = %s (right)' % (prev, rev))
        if bextra and os.path.isdir(bextra):
            ints = sorted(os.path.splitext(f)[0] for f in os.listdir(bextra) if f.startswith(('int_', 'cut_', 'plan_')) and f.endswith('.png'))
            for ci in range(0, len(ints), 6):
                before_after(bextra, '.png', os.path.join(raw, 'extra'), ints[ci:ci + 6],
                             os.path.join(comp, 'before_after_%s_interior_%d.jpg' % (prev, ci // 6 + 1)),
                             'before = %s (left)  |  after = %s (right): interior, cutaways, plans' % (prev, rev))
    else:
        log('no before set found for', prev)
    log('full done: rev', rev, 'sha', sha, 'rc', rc)
    return rc


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd')
    b = sub.add_parser('build'); b.add_argument('--rev', required=True)
    q = sub.add_parser('qc'); q.add_argument('--tag', required=True); q.add_argument('--views', default=QC_DEFAULT)
    q.add_argument('--res', type=int, default=700); q.add_argument('--samples', type=int, default=8)
    q.add_argument('--blend', default=None)
    sub.add_parser('wip')
    f = sub.add_parser('full'); f.add_argument('--rev', required=True); f.add_argument('--prev', default='baseline')
    f.add_argument('--skip-sp', action='store_true'); f.add_argument('--skip-extra', action='store_true')
    f.add_argument('--res', type=int, default=1100); f.add_argument('--samples', type=int, default=24)
    f.add_argument('--xres', type=int, default=1000); f.add_argument('--xsamples', type=int, default=16)
    a = ap.parse_args()
    t0 = time.time()
    if a.cmd == 'build':
        rc = do_build(a.rev); tag = a.rev
    elif a.cmd == 'qc':
        rc = do_qc(a.tag, a.views, a.res, a.samples, a.blend); tag = a.tag
    elif a.cmd == 'wip':
        rc = do_wip(); tag = 'wip'
    elif a.cmd == 'full':
        rc = do_full(a.rev, a.prev, a.skip_sp, a.skip_extra, a.res, a.samples, a.xres, a.xsamples); tag = a.rev
    else:
        ap.print_help(); return 4
    log('pipeline %s %s finished rc=%s in %.0f s' % (a.cmd, tag, rc, time.time() - t0))
    os.makedirs(os.path.join(CACHE, 'logs'), exist_ok=True)
    with open(os.path.join(CACHE, 'logs', 'pipeline_%s_%s.log' % (a.cmd, tag)), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(LOG) + '\n')
    return rc


if __name__ == '__main__':
    sys.exit(main())
