"""Photo | render comparison sheets for the camera-matched views of one revision (plain CPython: PIL).

usage: python matched_sheets.py <rev> [height]

For every camera in <rev>/cams.json that has a reference photo ('ref'), writes
<rev>/comparisons/matched_<ID>.jpg: the photo on the left and <rev>/matched/<ID>.png on the right, both
scaled to the same height (default 700 px), sheet width capped at 1600 px, JPEG quality 88.
Fails if a listed photo or render is missing.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(SP, '..', '..', '..'))


def sheet(left, right, out, h):
    ims = []
    for p in (left, right):
        im = Image.open(p).convert('RGB')
        ims.append(im.resize((round(im.width * h / im.height), h), Image.LANCZOS))
    w = sum(i.width for i in ims) + 10
    sh = Image.new('RGB', (w, h), (255, 255, 255))
    x = 0
    for i in ims:
        sh.paste(i, (x, 0))
        x += i.width + 10
    if sh.width > 1600:
        sh = sh.resize((1600, round(h * 1600 / sh.width)), Image.LANCZOS)
    sh.save(out, quality=88)
    return sh.size


def main():
    rev = sys.argv[1]
    h = int(sys.argv[2]) if len(sys.argv) > 2 else 700
    d = os.path.join(SP, rev)
    cams = json.load(open(os.path.join(d, 'cams.json'), encoding='utf-8'))['cams']
    out_dir = os.path.join(d, 'comparisons')
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for c in cams:
        if not c.get('ref'):
            continue
        ref = os.path.join(REPO, c['ref'])
        ren = os.path.join(d, 'matched', c['id'] + '.png')
        for p in (ref, ren):
            if not os.path.isfile(p):
                raise SystemExit('missing %s' % p)
        out = os.path.join(out_dir, 'matched_%s.jpg' % c['id'])
        size = sheet(ref, ren, out, h)
        print('wrote %s %s %d bytes' % (out, size, os.path.getsize(out)))
        n += 1
    print('MATCHED_SHEETS %d' % n)


if __name__ == '__main__':
    main()
