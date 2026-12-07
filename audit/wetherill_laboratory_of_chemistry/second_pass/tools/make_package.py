"""Wetherill second pass: render the full revision package (official views, extra views, comparisons, meta).

Usage (from anywhere):
  python audit/wetherill_laboratory_of_chemistry/second_pass/tools/make_package.py r01 [--prev baseline_next30]
         [--scale 0.75] [--samples 16] [--skip-sp] [--skip-extra] [--views a,b]
Blender only through run_blender.py; absolute output paths; nothing saves the asset (SHA checked before/after).
"""
import argparse, hashlib, json, os, subprocess, sys, time

WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry'
ID = 'wetherill_laboratory_of_chemistry'
SP = os.path.join(WC, 'audit', ID, 'second_pass')
ASSET = os.path.join(WC, 'modular', 'buildings', ID + '.blend')
RB = [sys.executable, os.path.join(WC, 'audit', 'second_pass_rossen_next30', 'tools', 'run_blender.py'),
      '--building', ID, '--timeout', '14400', '--']
CS = os.path.join(SP, 'tools', 'contact_sheet.py')
REF_DIRS = [os.path.join(WC, 'research', 'second_pass', 'buildings', ID, 'sources'), os.path.join(SP, 'sources')]
PAIRS = [  # (sheet name, reference file, render_extra view)
    ('north_service', 'streetview_north_service_2017.png', 'm_north_service'),
    ('northwest', 'streetview_northwest_2017.png', 'm_northwest'),
    ('northeast', 'streetview_northeast_connection_2017.png', 'm_northeast'),
    ('far_south', 'maps_far_front_georgeon_2017.png', 'm_far_south'),
    ('southwest', 'oep_wthr_southwest_view.jpg', 'm_southwest'),
    ('southeast', 'southeast_andrew_2019_crop.jpg', 'm_southeast'),
    ('roof_aerial', 'aerial_esri_z20_plain.jpg', 'top_roof'),
    ('plan_f2', 'bcce_2006_wthr_2nd_floor_northup.jpg', 'cut_plan_f2'),
    ('portico', 'front_full_1600.jpg', 'det_portico'),
    ('commons', 'leighty_commons_1.jpg', 'm_commons'),
]
GROUPS = [('elevations', ['north', 'south', 'east', 'west']),
          ('obliques', ['northeast', 'northwest', 'southeast', 'southwest']),
          ('eye_level', ['eye_south', 'eye_north', 'eye_east', 'eye_west']),
          ('roof', ['roof'])]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd, log):
    t = time.time()
    with open(log, 'w', encoding='utf-8', errors='replace') as f:
        rc = subprocess.call(cmd, cwd=WC, stdout=f, stderr=subprocess.STDOUT)
    print('rc %d in %.0fs: %s' % (rc, time.time() - t, os.path.basename(log)), flush=True)
    return rc


def ref(name):
    for d in REF_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def sheet(out, imgs, cols=2, cell=780):
    rc = subprocess.call([sys.executable, CS, out, str(cols), str(cell)] + imgs, cwd=WC)
    return rc == 0 and os.path.exists(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rev')
    ap.add_argument('--prev', default='baseline_next30')
    ap.add_argument('--scale', type=float, default=0.75)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--skip-sp', action='store_true')
    ap.add_argument('--skip-extra', action='store_true')
    ap.add_argument('--views', default='')
    a = ap.parse_args()
    R = os.path.join(SP, a.rev)
    for sub in ('renders', 'extra', 'comparisons'):
        os.makedirs(os.path.join(R, sub), exist_ok=True)
    h0 = sha(ASSET)
    print('asset sha', h0, flush=True)
    cmds = {}
    if not a.skip_sp:
        cmds['sp_render'] = RB + ['--python', 'scripts/second_pass/sp_render.py', '--', ASSET, os.path.join(R, 'renders'),
                                  '--res', '1100', '--samples', '24', '--collection', 'Asset_' + ID]
        run(cmds['sp_render'], os.path.join(CACHE, 'pkg_%s_sp.log' % a.rev))
    if not a.skip_extra:
        cmds['render_extra'] = RB + [ASSET, '--python', os.path.join(SP, 'tools', 'render_extra.py'), '--',
                                     '--out', os.path.join(R, 'extra'), '--scale', str(a.scale),
                                     '--samples', str(a.samples)] + (['--views', a.views] if a.views else [])
        run(cmds['render_extra'], os.path.join(CACHE, 'pkg_%s_extra.log' % a.rev))
    made = []
    for name, rf, view in PAIRS:
        rp, img = ref(rf), os.path.join(R, 'extra', view + '.jpg')
        if rp and os.path.exists(img) and sheet(os.path.join(R, 'comparisons', 'cmp_%s.jpg' % name), [rp, img]):
            made.append(dict(sheet='comparisons/cmp_%s.jpg' % name, reference=os.path.relpath(rp, WC), render='extra/%s.jpg' % view))
        else:
            print('skip comparison', name, rp, os.path.exists(img))
    prev = os.path.join(SP, a.prev, 'renders')
    if not os.path.exists(os.path.join(prev, 'north.png')):
        prev = os.path.join(SP, a.prev)
    for g, views in GROUPS:
        imgs = []
        for v in views:
            b, n = os.path.join(prev, v + '.png'), os.path.join(R, 'renders', v + '.png')
            if os.path.exists(b) and os.path.exists(n):
                imgs += [b, n]
        if imgs and sheet(os.path.join(R, 'comparisons', 'before_after_%s.jpg' % g), imgs):
            made.append(dict(sheet='comparisons/before_after_%s.jpg' % g, left=os.path.relpath(prev, WC), right=a.rev + '/renders',
                             views=views))
        else:
            print('skip before/after', g)
    h1 = sha(ASSET)
    meta = dict(building_id=ID, revision=a.rev, asset_sha256=h0, asset_unchanged_after_renders=(h0 == h1),
                created=time.strftime('%Y-%m-%dT%H:%M:%S%z'), blender='5.2.3 LTS via run_blender.py (Cycles CPU)',
                official_views=dict(dir=a.rev + '/renders', script='scripts/second_pass/sp_render.py', res=1100, samples=24,
                                    settings_file=a.rev + '/renders/render_settings.json'),
                extra_views=dict(dir=a.rev + '/extra', script='audit/%s/second_pass/tools/render_extra.py' % ID,
                                 scale=a.scale, samples=a.samples, cameras_file=a.rev + '/extra/render_meta_extra.json',
                                 note='camera/target/lens per view in render_meta_extra.json; m_* views use asset-local '
                                      'coordinates (viewpoint_log.json frame), the rest the building frame'),
                comparisons=made, commands={k: ' '.join(v) for k, v in cmds.items()})
    ss = os.path.join(R, 'session_steps.json')      # renders made in one Blender session by tools/blender_session.py
    if os.path.exists(ss):
        sess = json.load(open(ss))
        meta['session'] = dict(file=a.rev + '/session_steps.json', script='audit/%s/second_pass/tools/blender_session.py' % ID,
                               asset_sha256=sess.get('asset_sha256'), matches_asset=(sess.get('asset_sha256') == h0),
                               steps=[(s['step'], s['script'], ' '.join(s['argv'])) for s in sess.get('steps', [])])
        print('session file', 'matches the asset' if sess.get('asset_sha256') == h0 else 'IS FOR ANOTHER SHA', flush=True)
    mp = os.path.join(R, 'render_meta.json')
    old = json.load(open(mp)) if os.path.exists(mp) else {}
    if old.get('asset_sha256') == h0:
        old_cmds = old.get('commands', {})
        old_cmds.update(meta['commands'])
        meta['commands'] = old_cmds
    with open(mp, 'w') as f:
        json.dump(meta, f, indent=1)
    big = []
    for root, _, files in os.walk(R):
        for fn in files:
            p = os.path.join(root, fn)
            if os.path.getsize(p) > 3 * 1024 * 1024:
                big.append((os.path.relpath(p, R), round(os.path.getsize(p) / 1048576, 2)))
    n = {sub: len(os.listdir(os.path.join(R, sub))) for sub in ('renders', 'extra', 'comparisons')}
    print('files', n, 'over 3 MB', big, 'sha after', h1, 'unchanged' if h0 == h1 else 'CHANGED!', flush=True)


if __name__ == '__main__':
    main()
