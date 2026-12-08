"""Contact sheets and reference|render comparison sheets (PIL only; JPEG kept <= 2 MB).

  python sheet.py contact <out.jpg> <img> [<img> ...] [--cols 4] [--width 1600]
  python sheet.py pair <out.jpg> <reference> <render> [--label TEXT] [--height 700]

contact: grid of downscaled images, each labelled with its file name.
pair: reference (left) and render (right) scaled to the same height, labelled, for review comparisons.
"""
import argparse
import os

from PIL import Image, ImageDraw

MAX_BYTES = 2 * 1024 * 1024


def save_jpeg(im, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    for q in (90, 85, 80, 70, 60, 50):
        im.save(out, 'JPEG', quality=q)
        if os.path.getsize(out) <= MAX_BYTES:
            return q
    raise RuntimeError('could not get %s under 2 MB' % out)


def label(im, text):
    d = ImageDraw.Draw(im)
    w = int(d.textlength(text)) + 8
    d.rectangle([0, 0, w, 14], fill=(0, 0, 0))
    d.text((4, 1), text, fill=(255, 255, 255))


def contact(a):
    tiles = [Image.open(p).convert('RGB') for p in a.images]
    cols = min(a.cols, len(tiles))
    cw = a.width // cols
    scaled = []
    for p, im in zip(a.images, tiles):
        h = int(im.height * cw / im.width)
        t = im.resize((cw, h), Image.LANCZOS)
        label(t, os.path.basename(p))
        scaled.append(t)
    rows = [scaled[i:i + cols] for i in range(0, len(scaled), cols)]
    heights = [max(t.height for t in r) for r in rows]
    sheet = Image.new('RGB', (cw * cols, sum(heights)), (40, 40, 40))
    y = 0
    for r, h in zip(rows, heights):
        for k, t in enumerate(r):
            sheet.paste(t, (k * cw, y))
        y += h
    return sheet


def pair(a):
    ref = Image.open(a.reference).convert('RGB')
    ren = Image.open(a.render).convert('RGB')
    h = a.height
    ref = ref.resize((int(ref.width * h / ref.height), h), Image.LANCZOS)
    ren = ren.resize((int(ren.width * h / ren.height), h), Image.LANCZOS)
    label(ref, a.ref_label or ('REFERENCE: ' + os.path.basename(a.reference)))
    label(ren, 'RENDER: ' + os.path.basename(a.render) + ((' | ' + a.label) if a.label else ''))
    sheet = Image.new('RGB', (ref.width + ren.width + 6, h), (255, 255, 255))
    sheet.paste(ref, (0, 0))
    sheet.paste(ren, (ref.width + 6, 0))
    return sheet


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('contact'); c.add_argument('out'); c.add_argument('images', nargs='+')
    c.add_argument('--cols', type=int, default=4); c.add_argument('--width', type=int, default=1600)
    p = sub.add_parser('pair'); p.add_argument('out'); p.add_argument('reference'); p.add_argument('render')
    p.add_argument('--label', default=''); p.add_argument('--height', type=int, default=700)
    p.add_argument('--ref-label', default='', help='replaces the left label (e.g. BEFORE: baseline north.png)')
    a = ap.parse_args()
    sheet = contact(a) if a.cmd == 'contact' else pair(a)
    q = save_jpeg(sheet, a.out)
    print('wrote', a.out, sheet.size, 'q', q, os.path.getsize(a.out))


if __name__ == '__main__':
    main()
