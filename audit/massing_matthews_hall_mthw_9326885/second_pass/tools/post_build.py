"""Post-build bookkeeping for one revision (plain Python + PIL, no Blender, never writes the asset).

  python post_build.py rNN [--no-copy]

1. Hashes the asset and compares it with rNN/fresh_open.json (the reopen record written by fresh_open_check.py).
2. Prints the gate-relevant fields of that record and the file size.
3. Copies the asset to cache/<id>/assets/rNN_<sha12>.blend (brief 5) and the builder to
   build_<id>_second_pass_rNN.py and cache/<id>/scratch/build_rNN.py (skipped with --no-copy).
4. Makes review sheets in rNN/comparisons/: photo | matched render pairs (the matched cameras are EST fits),
   baseline | rNN before/after pairs for every standard view rendered in both, and contact sheets of the
   standard views, close-ups and matched views.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ID = 'massing_matthews_hall_mthw_9326885'
HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)                                          # audit/<id>/second_pass
REPO = os.path.abspath(os.path.join(SP, '..', '..', '..'))
CACHE = os.path.abspath(os.path.join(REPO, '..', 'cache', ID))
ASSET = os.path.join(REPO, 'modular', 'buildings', ID + '.blend')
BUILDER = os.path.join(REPO, 'modular', 'buildings', 'second_pass', 'build_%s_second_pass.py' % ID)
SHEET = os.path.join(HERE, 'sheet.py')
PHOTOS = {
    'm_s01': 's01_purdue_hhs_south_frontal_2022.jpg',
    'm_s02': 's02_purdue_events_south_oblique.jpg',
    'm_s04': 's04_purdue_archives_msp43_se_1923.jpg',
    'm_s07': 's07_earchives_586_east_broadside_hist.jpg',
    'm_s10': 's10_flickr_4176959774_east_northwing_leafoff.jpg',
}
STD = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
       'eye_south', 'eye_north', 'eye_east', 'eye_west']


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sheet(*args):
    r = subprocess.run([sys.executable, SHEET] + [str(a) for a in args], capture_output=True, text=True)
    print('  ' + (r.stdout.strip() or r.stderr.strip()[-300:]))


def main():
    rev = sys.argv[1]
    copy = '--no-copy' not in sys.argv
    rd = os.path.join(SP, rev)
    fo = json.load(open(os.path.join(rd, 'fresh_open.json'), encoding='utf-8'))
    s = sha256(ASSET)
    print('asset', ASSET, os.path.getsize(ASSET), 'bytes')
    print('sha256 now  ', s)
    print('fresh_open  ', fo.get('asset_sha256'), 'MATCH' if s == fo.get('asset_sha256') else 'MISMATCH')
    for k in ('blender', 'scene_present', 'collection_present', 'root_present', 'root_is_identity', 'object_count',
              'mesh_count', 'linked_libraries', 'external_images', 'objects_without_material', 'world_bounds',
              'footprint_object', 'footprint_vertex_count'):
        print('  %-26s %s' % (k, fo.get(k)))
    if copy:
        dst = os.path.join(CACHE, 'assets', '%s_%s.blend' % (rev, s[:12]))
        if not os.path.exists(dst):
            shutil.copy2(ASSET, dst)
        print('cache copy', dst, 'ok' if sha256(dst) == s else 'SHA MISMATCH')
        frozen = BUILDER[:-3] + '_%s.py' % rev
        shutil.copy2(BUILDER, frozen)
        shutil.copy2(BUILDER, os.path.join(CACHE, 'scratch', 'build_%s.py' % rev))
        print('builder copies', frozen, sha256(frozen)[:12])
    comp = os.path.join(rd, 'comparisons')
    os.makedirs(comp, exist_ok=True)
    for v, ph in PHOTOS.items():
        ren = os.path.join(rd, 'matched', v + '.png')
        if os.path.exists(ren):
            sheet('pair', os.path.join(comp, '%s_photo_vs_%s.jpg' % (v[2:].upper(), v)), os.path.join(SP, 'sources', ph),
                  ren, '--label', '%s, matched camera = EST fit (tools/views_match.json)' % rev, '--height', '700')
    base = os.path.join(SP, 'baseline_next30')
    for v in STD:
        a, b = os.path.join(base, v + '.png'), os.path.join(rd, v + '.png')
        if os.path.exists(a) and os.path.exists(b):
            sheet('pair', os.path.join(comp, 'before_after_%s.jpg' % v), a, b, '--label', 'AFTER: ' + rev,
                  '--ref-label', 'BEFORE: first-pass baseline %s.png (SHA ce113b68)' % v, '--height', '640')
    std = [os.path.join(rd, v + '.png') for v in STD if os.path.exists(os.path.join(rd, v + '.png'))]
    if std:
        sheet('contact', os.path.join(comp, 'contact_std.jpg'), *std, '--cols', '4', '--width', '1600')
    for sub in ('closeups', 'matched'):
        d = os.path.join(rd, sub)
        imgs = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.png')) if os.path.isdir(d) else []
        if imgs:
            sheet('contact', os.path.join(comp, 'contact_%s.jpg' % sub), *imgs, '--cols', '3', '--width', '1600')


if __name__ == '__main__':
    main()
