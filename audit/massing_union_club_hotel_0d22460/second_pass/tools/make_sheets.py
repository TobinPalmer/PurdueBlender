"""Comparison sheets for one revision (plain Python + PIL).

usage: python audit/massing_union_club_hotel_0d22460/second_pass/tools/make_sheets.py rNN [--prev baseline_next30]
Writes audit/<id>/second_pass/rNN/comparisons/:
  ref_<view>.jpg            reference photo | matched render (pairs whose files exist)
  before_after_<group>.jpg  previous revision | this revision for the 13 standard views
JPEG quality is lowered until each sheet is under 2 MB.
"""
import argparse
import io
import os

from PIL import Image, ImageDraw, ImageFont

BID = 'massing_union_club_hotel_0d22460'
HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.abspath(os.path.join(HERE, '..'))
REPO = os.path.abspath(os.path.join(SP, '..', '..', '..'))
RS = os.path.join(REPO, 'research', 'second_pass', 'buildings', BID, 'sources')
AS = os.path.join(SP, 'sources')

PAIRS = [   # (sheet name, reference file, reference label, matched render, render label)
    ('marr02', os.path.join(RS, 'marriott_exterior_dusk.jpg'), 'MARR-EXT-02 (Marriott, dusk, from the east)', 'match_marr02.png', 'matched camera'),
    ('cdg', os.path.join(RS, 'circle_design_group_exterior.jpeg'), 'CDG-EXT-01 (Circle Design Group, from the east)', 'match_cdg.png', 'matched camera'),
    ('marr01', os.path.join(RS, 'marriott_exterior.jpg'), 'MARR-EXT-01 (Marriott, drive, looking NNW)', 'match_marr01.png', 'matched camera'),
    ('marr01_se', os.path.join(RS, 'marriott_exterior.jpg'), 'MARR-EXT-01 (Marriott, drive, looking NNW)', 'match_se_eye.png', 'south-east eye-level camera'),
    ('shiel', os.path.join(AS, 'shiel_ext_2024.jpg'), 'SHIEL-EXT (Shiel Sexton, porte-cochere from the south)', 'match_shiel.png', 'matched camera'),
    ('shiel2', os.path.join(AS, 'shiel_ext2_2024.jpg'), 'SHIEL-EXT-2 (Shiel Sexton, closer, NNE)', 'match_shiel2.png', 'matched camera'),
    ('dd33', os.path.join(AS, 'commons_DD33_2012_porte_cochere_east.jpg'), 'COMMONS-DD33 (2012, pre-renovation lettering)', 'match_dd33.png', 'matched camera'),
    ('dd33_porte', os.path.join(AS, 'commons_DD33_2012_porte_cochere_east.jpg'), 'COMMONS-DD33 (2012, pre-renovation lettering)', 'match_porte_e.png', 'porte-cochere camera from the east'),
    ('esri_roof', os.path.join(AS, 'esri_z20_aerial_clean.jpg'), 'ESRI z20 orthophoto (north up)', '../roof.png', 'roof view (ortho, north up)'),
]
GROUPS = {
    'elevations': ['north', 'south', 'east', 'west'],
    'obliques': ['northeast', 'northwest', 'southeast', 'southwest', 'roof'],
    'eye': ['eye_south', 'eye_north', 'eye_east', 'eye_west'],
}


def font(sz):
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def fit_h(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


def labelled_row(items, h, pad=8, bar=34):
    ims = [fit_h(Image.open(p).convert('RGB'), h) for p, _ in items]
    W = sum(i.width for i in ims) + pad * (len(ims) + 1)
    row = Image.new('RGB', (W, h + bar + pad), (245, 245, 245))
    d = ImageDraw.Draw(row)
    x = pad
    for im, (_, lab) in zip(ims, items):
        row.paste(im, (x, bar))
        d.text((x + 4, 6), lab, fill=(20, 20, 20), font=font(20))
        x += im.width + pad
    return row


def stack(rows, title):
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows) + 44
    sheet = Image.new('RGB', (W, H), (255, 255, 255))
    ImageDraw.Draw(sheet).text((10, 8), title, fill=(0, 0, 0), font=font(24))
    y = 44
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    return sheet


def save_small(im, path, limit=2_000_000, long_edge=2048):
    if max(im.size) > long_edge:   # brief line 215: contact sheets long edge <= 1600-2048 px
        k = long_edge / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    for q in (88, 82, 76, 70, 62, 55):
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=q, optimize=True)
        if buf.tell() <= limit:
            break
    if buf.tell() > limit:
        im = im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS)
        return save_small(im, path, limit)
    open(path, 'wb').write(buf.getvalue())
    print(os.path.relpath(path, REPO), im.size, buf.tell())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rev')
    ap.add_argument('--prev', default='baseline_next30')
    a = ap.parse_args()
    rdir = os.path.join(SP, a.rev)
    pdir = os.path.join(SP, a.prev)
    out = os.path.join(rdir, 'comparisons')
    os.makedirs(out, exist_ok=True)
    for name, ref, rlab, ren, nlab in PAIRS:
        rp = os.path.normpath(os.path.join(rdir, 'match', ren))
        if not (os.path.exists(ref) and os.path.exists(rp)):
            continue
        row = labelled_row([(ref, rlab), (rp, f'{a.rev} {nlab}')], 760)
        save_small(stack([row], f'{BID} {a.rev}: reference vs render ({name})'),
                   os.path.join(out, f'ref_{name}.jpg'))
    for g, views in GROUPS.items():
        rows = []
        for v in views:
            p0, p1 = os.path.join(pdir, v + '.png'), os.path.join(rdir, v + '.png')
            if os.path.exists(p0) and os.path.exists(p1):
                rows.append(labelled_row([(p0, f'{a.prev} {v}'), (p1, f'{a.rev} {v}')], 520))
        if rows:
            save_small(stack(rows, f'{BID}: {a.prev} (left) vs {a.rev} (right), {g}'),
                       os.path.join(out, f'before_after_{g}.jpg'))


if __name__ == '__main__':
    main()
