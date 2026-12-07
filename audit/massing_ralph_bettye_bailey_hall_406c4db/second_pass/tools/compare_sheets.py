"""Comparison sheets for one revision (plain Python + PIL; no Blender).

usage: python compare_sheets.py <rev_dir> [<baseline_dir>]
  <rev_dir>/cams.json + <rev_dir>/matched/<id>.png  -> <rev_dir>/comparisons/<id>_ref_vs_render.jpg
  13-view set in <rev_dir> (+ baseline)             -> comparisons/contact_sheet.jpg, before_after_<view>.jpg
All outputs are JPEG <= 1600 px wide. Fails if an expected render is missing.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

VIEWS = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
         'eye_north', 'eye_south', 'eye_east', 'eye_west']
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))


def fit_h(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 + 7 * len(text), 18], fill=(0, 0, 0))
    d.text((4, 3), text, fill=(255, 255, 255))
    return im


def side_by_side(a, b, la, lb, h, max_w=1600):
    a, b = label(fit_h(a.convert('RGB'), h), la), label(fit_h(b.convert('RGB'), h), lb)
    out = Image.new('RGB', (a.width + b.width + 8, h), (255, 255, 255))
    out.paste(a, (0, 0)); out.paste(b, (a.width + 8, 0))
    if out.width > max_w:
        out = out.resize((max_w, round(out.height * max_w / out.width)), Image.LANCZOS)
    return out


def main():
    rev = os.path.abspath(sys.argv[1])
    base = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
    tag = os.path.basename(rev)
    out = os.path.join(rev, 'comparisons'); os.makedirs(out, exist_ok=True)
    made = []
    cams = json.load(open(os.path.join(rev, 'cams.json'), encoding='utf-8'))['cams']
    for c in cams:
        r = os.path.join(rev, 'matched', c['id'] + '.png')
        if not os.path.exists(r):
            raise SystemExit('missing matched render ' + r)
        if c['ref']:
            sheet = side_by_side(Image.open(os.path.join(REPO, c['ref'])), Image.open(r),
                                 'reference ' + c['id'], tag + ' matched ' + c['id'], 560)
            p = os.path.join(out, '%s_ref_vs_render.jpg' % c['id'])
        else:
            sheet = label(fit_h(Image.open(r).convert('RGB'), 560), tag + ' ' + c['id'] + ' (no single reference)')
            p = os.path.join(out, '%s_view.jpg' % c['id'])
        sheet.save(p, quality=85); made.append(p)
    tiles = []
    for v in VIEWS:
        p = os.path.join(rev, v + '.png')
        if not os.path.exists(p):
            raise SystemExit('missing review render ' + p)
        tiles.append(label(fit_h(Image.open(p).convert('RGB'), 240), v))
        if base:
            sheet = side_by_side(Image.open(os.path.join(base, v + '.png')), Image.open(p), 'baseline ' + v, tag + ' ' + v, 420)
            q = os.path.join(out, 'before_after_%s.jpg' % v); sheet.save(q, quality=82); made.append(q)
    cols = 4; tw = max(t.width for t in tiles); rows = (len(tiles) + cols - 1) // cols
    cs = Image.new('RGB', (cols * (tw + 6), rows * 246), (255, 255, 255))
    for k, t in enumerate(tiles):
        cs.paste(t, ((k % cols) * (tw + 6), (k // cols) * 246))
    if cs.width > 1600:
        cs = cs.resize((1600, round(cs.height * 1600 / cs.width)), Image.LANCZOS)
    p = os.path.join(out, 'contact_sheet.jpg'); cs.save(p, quality=85); made.append(p)
    for p in made:
        print('%s %d KB' % (os.path.relpath(p, REPO), os.path.getsize(p) // 1024))


if __name__ == '__main__':
    main()
