"""Comparison sheets for psychological_sciences (PSYC) second pass (plain Python + PIL).

Usage: python make_comparisons.py <rev_dir_abs> [--baseline <dir>] [--prev-label baseline]
  * sources/ is the research lead's write set (split mode, brief 1.7): this script only reads it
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

EVENTS_CACHE = CACHE / 'research' / 'fetch10' / 'p39874616875585.jpg'   # EVENTS-PSYC-2022 (reference only)


def events_ref():
    """The research lead's committed EVENTS-PSYC-2022 snapshot if present, else the cache copy."""
    found = sorted(SRC.glob('*EVENTS*2022*')) + sorted(SRC.glob('*events*2022*'))
    return found[0] if found else EVENTS_CACHE


def rel(p):
    p = Path(p)
    try:
        return p.relative_to(WC).as_posix()
    except ValueError:
        return str(p)


PAIRS = [
    ('EVENTS_E', events_ref(), 'm_events_e.png'),
    ('PEIRCE_P1', 'PEIRCE-P1_purdue_events_2022_750px.jpg', 'm_peirce_p1.png'),
    ('w004', 'wayback_2001_psych_dept_building2_w004_x3.jpg', 'm_w004.png'),
    ('w001', 'wayback_1999_psychmap_w001_crop_x3.jpg', 'm_w001.png'),
    ('k7_006', 'k7_006_clinical_buildfr_2003_x3.jpg', 'm_k7006.png'),
    ('s7_001', 's7_001_sla_1995_quicktake_from_wsw_x3.jpg', 'm_s7001.png'),
    ('k7_005', 'k7_005_psychnet_cartoon_1997_x3.jpg', 'm_k7005_north_elev.png'),
    ('ORT-1', 'PSYC-ORT1_ortho_psyc_ring_grid.jpg', 'm_ortho_roof.png'),
    ('V1', 'PSYC-V1_door_lettering_2014_1600.jpg', 'c_n_door_lettering.png'),     # r02: V1 = north main entrance (answer 3)
    ('V1_context', 'PSYC-V1_door_lettering_2014_1600.jpg', 'c_main_door.png'),
    ('EARCH_2618', 'EARCH-2618_2007_psyc_sw2_crop_x3p5.jpg', 'm_earch2618.png'),   # fitted camera (aerial_cam_fits.json)
    ('EARCH_2621', 'EARCH-2621_psyc_ne_crop_x2.jpg', 'm_earch2621.png'),           # fitted camera (aerial_cam_fits.json)
    ('IND_ORT_2023', 'IND-ORT-2023_psyc_crop.jpg', 'm_ortho_roof.png'),            # top view; framing not matched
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


def list_sources():
    """Read-only: which PAIRS references exist (no writes into sources/)."""
    return {key: rel(SRC / ref) for key, ref, _ in PAIRS if (SRC / ref).exists()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rev')
    ap.add_argument('--baseline', default=str(SP / 'baseline_next30'))
    ap.add_argument('--prev-label', default='baseline r00')
    ap.add_argument('--label', default='r01')
    a = ap.parse_args()
    rev = Path(a.rev)
    rep = {'sources': list_sources(), 'comparisons': {}, 'before_after': {}}
    m = rev / 'matched'
    for key, ref, ren in PAIRS:
        rp, mp = SRC / ref, m / ren
        if rp.exists() and mp.exists():
            out = rev / 'comparisons' / ('cmp_%s.jpg' % key.replace('-', '_'))
            rep['comparisons'][key] = {'ref': rel(rp), 'render': rel(mp), 'sheet': rel(out),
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
