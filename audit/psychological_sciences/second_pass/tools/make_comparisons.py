"""Comparison sheets for psychological_sciences (PSYC) second pass (plain Python + PIL).

Usage: python make_comparisons.py <rev_dir_abs> [--baseline <dir>] [--prev-label baseline]
  * sources: writes missing committed snapshots of s7_001 / k7_005 / k7_006 (native + x3) into sources/
  * <rev_dir>/comparisons/cmp_<id>.jpg : reference | matched render (same height), JPEG q88, <= 1600 px wide
  * <rev_dir>/comparisons/before_after_<view>.jpg : previous | this revision for key official views
  * <rev_dir>/contact_sheet.jpg : the official 13 views
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

WC = Path(__file__).resolve().parents[4]
SP = WC / 'audit/psychological_sciences/second_pass'
SRC = SP / 'sources'
CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences')
F7 = CACHE / 'research' / 'fetch7'

NEW_SOURCES = {
    's7_001_sla_1995_quicktake_from_wsw': 's7_001',
    'k7_005_psychnet_cartoon_1997': 'k7_005',
    'k7_006_clinical_buildfr_2003': 'k7_006',
}
PAIRS = [
    ('w004', 'wayback_2001_psych_dept_building2_w004_x3.jpg', 'm_w004.png'),
    ('w001', 'wayback_1999_psychmap_w001_crop_x3.jpg', 'm_w001.png'),
    ('k7_006', 'k7_006_clinical_buildfr_2003_x3.jpg', 'm_k7006.png'),
    ('s7_001', 's7_001_sla_1995_quicktake_from_wsw_x3.jpg', 'm_s7001.png'),
    ('k7_005', 'k7_005_psychnet_cartoon_1997_x3.jpg', 'm_k7005_north_elev.png'),
    ('ORT-1', 'PSYC-ORT1_ortho_psyc_ring_grid.jpg', 'm_ortho_roof.png'),
    ('V1', 'PSYC-V1_door_lettering_2014_1600.jpg', 'c_e_vestibule.png'),
]
BA_VIEWS = ['north', 'northeast', 'northwest', 'southeast', 'southwest', 'west', 'east', 'south', 'roof',
            'eye_north', 'eye_east', 'eye_south', 'eye_west']


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.width, 16], fill=(0, 0, 0))
    d.text((4, 2), text[:120], fill=(255, 255, 255))
    return im


def side_by_side(a, b, la, lb, out, maxw=1600, h=560):
    ims = []
    for p, l in ((a, la), (b, lb)):
        im = Image.open(p).convert('RGB')
        im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
        ims.append(label(im, l))
    W = sum(i.width for i in ims) + 8
    sheet = Image.new('RGB', (W, h), (30, 30, 30))
    x = 0
    for i in ims:
        sheet.paste(i, (x, 0))
        x += i.width + 8
    if sheet.width > maxw:
        sheet = sheet.resize((maxw, round(sheet.height * maxw / sheet.width)), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return sheet.size


def prep_sources():
    done = {}
    for stem, key in NEW_SOURCES.items():
        cands = sorted(F7.glob(key + '.*'))
        if not cands:
            continue
        im = Image.open(cands[0]).convert('RGB')
        nat = SRC / (stem + '.jpg')
        if not nat.exists():
            im.save(nat, quality=92)
        x3 = SRC / (stem + '_x3.jpg')
        if not x3.exists():
            im.resize((im.width * 3, im.height * 3), Image.LANCZOS).save(x3, quality=90)
        done[key] = {'from': str(cands[0]), 'native': nat.relative_to(WC).as_posix(), 'x3': x3.relative_to(WC).as_posix(),
                     'native_px': list(im.size)}
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rev')
    ap.add_argument('--baseline', default=str(SP / 'baseline_next30'))
    ap.add_argument('--prev-label', default='baseline r00')
    ap.add_argument('--label', default='r01')
    a = ap.parse_args()
    rev = Path(a.rev)
    rep = {'sources': prep_sources(), 'comparisons': {}, 'before_after': {}}
    m = rev / 'matched'
    for key, ref, ren in PAIRS:
        rp, mp = SRC / ref, m / ren
        if rp.exists() and mp.exists():
            out = rev / 'comparisons' / ('cmp_%s.jpg' % key.replace('-', '_'))
            rep['comparisons'][key] = {'ref': rp.relative_to(WC).as_posix(), 'render': mp.relative_to(WC).as_posix(),
                                       'sheet': out.relative_to(WC).as_posix(),
                                       'size': side_by_side(rp, mp, 'REFERENCE %s' % key, '%s matched render %s' % (a.label, ren), out)}
    base = Path(a.baseline)
    for v in BA_VIEWS:
        bp, rp = base / (v + '.png'), rev / (v + '.png')
        if bp.exists() and rp.exists():
            out = rev / 'comparisons' / ('before_after_%s.jpg' % v)
            rep['before_after'][v] = side_by_side(bp, rp, '%s %s' % (a.prev_label, v), '%s %s' % (a.label, v), out, h=500)
    tiles = [rev / (v + '.png') for v in BA_VIEWS if (rev / (v + '.png')).exists()]
    if tiles:
        tw, cols = 400, 4
        ims = []
        for p in tiles:
            im = Image.open(p).convert('RGB')
            im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
            ims.append(label(im, p.stem))
        rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
        H = sum(max(t.height for t in r) for r in rows)
        sheet = Image.new('RGB', (tw * cols, H), (30, 30, 30))
        y = 0
        for r in rows:
            for c, t in enumerate(r):
                sheet.paste(t, (c * tw, y))
            y += max(t.height for t in r)
        sheet.save(rev / 'contact_sheet.jpg', quality=88)
        rep['contact_sheet'] = (rev / 'contact_sheet.jpg').relative_to(WC).as_posix()
    (rev / 'comparisons').mkdir(parents=True, exist_ok=True)
    (rev / 'comparisons' / 'comparisons_index.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    print('CMP_OK', len(rep['comparisons']), len(rep['before_after']))


if __name__ == '__main__':
    main()
