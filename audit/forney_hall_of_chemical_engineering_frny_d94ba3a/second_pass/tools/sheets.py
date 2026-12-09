"""PIL sheet helpers for the Forney second pass (plain Python 3, no Blender).

  python sheets.py contact --out sheet.jpg [--cols 3] [--width 1600] [--title T] img1 img2 ...
  python sheets.py pairs --spec pairs.json        # [{"ref":..., "render":..., "out":..., "title":...}, ...]
  python sheets.py beforeafter --before DIR --after DIR --names a,b,c --out sheet.jpg [--title T]
JPEG quality starts at 88 and is lowered until the file is <= 2 MB.
"""
import os, sys, json, argparse
from PIL import Image, ImageDraw, ImageFont


def font(sz):
    for f in ('arial.ttf', 'C:/Windows/Fonts/arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def save_jpg(im, out, maxbytes=2_000_000):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    q = 88
    while True:
        im.save(out, quality=q, optimize=True)
        if os.path.getsize(out) <= maxbytes or q <= 58:
            break
        q -= 6
    print('wrote', out, os.path.getsize(out))


def contact(paths, out, cols=3, width=1600, title=None, labels=None):
    paths = [p for p in paths if os.path.exists(p)]
    if not paths:
        print('no images for', out); return
    cw = width // cols
    cells = []
    for p in paths:
        im = Image.open(p).convert('RGB')
        cells.append(im.resize((cw, max(1, int(im.height * cw / im.width))), Image.LANCZOS))
    lab_h = 22; top = 30 if title else 0
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    H = top + sum(max(c.height for c in r) + lab_h for r in rows)
    sheet = Image.new('RGB', (width, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet); f = font(15)
    if title:
        d.text((6, 6), title, fill=(0, 0, 0), font=font(17))
    y = top; k = 0
    for r in rows:
        rh = max(c.height for c in r)
        for i, c in enumerate(r):
            sheet.paste(c, (i * cw, y + lab_h))
            name = labels[k] if labels else os.path.splitext(os.path.basename(paths[k]))[0]
            d.text((i * cw + 4, y + 3), name, fill=(0, 0, 0), font=f)
            k += 1
        y += rh + lab_h
    save_jpg(sheet, out)


def pair(ref, ren, out, title, h=620):
    a = Image.open(ref).convert('RGB'); b = Image.open(ren).convert('RGB')
    a = a.resize((max(1, int(a.width * h / a.height)), h), Image.LANCZOS)
    b = b.resize((max(1, int(b.width * h / b.height)), h), Image.LANCZOS)
    W = a.width + b.width + 10
    s = Image.new('RGB', (W, h + 30), (255, 255, 255))
    s.paste(a, (0, 30)); s.paste(b, (a.width + 10, 30))
    d = ImageDraw.Draw(s)
    d.text((6, 6), title, fill=(0, 0, 0), font=font(16))
    if W > 2000:
        s = s.resize((2000, int(s.height * 2000 / W)), Image.LANCZOS)
    save_jpg(s, out)


def beforeafter(bdir, adir, names, out, title=None, w=760):
    rows = []
    for n in names:
        pb, pa = os.path.join(bdir, n + '.png'), os.path.join(adir, n + '.png')
        if not (os.path.exists(pb) and os.path.exists(pa)):
            continue
        ib = Image.open(pb).convert('RGB'); ia = Image.open(pa).convert('RGB')
        ib = ib.resize((w, int(ib.height * w / ib.width)), Image.LANCZOS)
        ia = ia.resize((w, int(ia.height * w / ia.width)), Image.LANCZOS)
        rows.append((n, ib, ia))
    if not rows:
        print('no pairs for', out); return
    top = 30; lab = 20
    H = top + sum(max(r[1].height, r[2].height) + lab for r in rows)
    s = Image.new('RGB', (2 * w + 10, H), (255, 255, 255))
    d = ImageDraw.Draw(s); f = font(15)
    d.text((6, 6), title or 'before (left) | after (right)', fill=(0, 0, 0), font=font(17))
    y = top
    for n, ib, ia in rows:
        d.text((4, y + 2), n + ' - before', fill=(0, 0, 0), font=f)
        d.text((w + 14, y + 2), n + ' - after', fill=(0, 0, 0), font=f)
        s.paste(ib, (0, y + lab)); s.paste(ia, (w + 10, y + lab))
        y += max(ib.height, ia.height) + lab
    save_jpg(s, out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd')
    c = sub.add_parser('contact'); c.add_argument('--out', required=True); c.add_argument('--cols', type=int, default=3)
    c.add_argument('--width', type=int, default=1600); c.add_argument('--title', default=None); c.add_argument('imgs', nargs='+')
    p = sub.add_parser('pairs'); p.add_argument('--spec', required=True)
    b = sub.add_parser('beforeafter'); b.add_argument('--before', required=True); b.add_argument('--after', required=True)
    b.add_argument('--names', required=True); b.add_argument('--out', required=True); b.add_argument('--title', default=None)
    a = ap.parse_args()
    if a.cmd == 'contact':
        contact(a.imgs, a.out, a.cols, a.width, a.title)
    elif a.cmd == 'pairs':
        for e in json.load(open(a.spec)):
            if os.path.exists(e['ref']) and os.path.exists(e['render']):
                pair(e['ref'], e['render'], e['out'], e.get('title', ''))
            else:
                print('missing', e)
    elif a.cmd == 'beforeafter':
        beforeafter(a.before, a.after, [n for n in a.names.split(',') if n], a.out, a.title)
    else:
        ap.print_help()


if __name__ == '__main__':
    main()
