"""Photo vs matched-render comparison images (author's checking tool).

usage: python cmp_overlay.py <render.png> <photo.jpg> <out.jpg> [--crop x0 y0 x1 y1] [--scale s]
                             [--mode side|blend|both] [--alpha 0.5]

The render is resized to the photo's pixel size (matched cameras share the photo's aspect).
--crop is in photo pixels; --scale enlarges the crop. 'side' puts photo above render, 'blend'
mixes them, 'both' stacks photo / render / blend.
"""
import argparse

from PIL import Image, ImageDraw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('render')
    ap.add_argument('photo')
    ap.add_argument('out')
    ap.add_argument('--crop', type=int, nargs=4, default=None)
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--mode', default='side', choices=('side', 'blend', 'both'))
    ap.add_argument('--alpha', type=float, default=0.5)
    a = ap.parse_args()
    ph = Image.open(a.photo).convert('RGB')
    rn = Image.open(a.render).convert('RGB').resize(ph.size, Image.LANCZOS)
    if a.crop:
        ph = ph.crop(a.crop)
        rn = rn.crop(a.crop)
    if a.scale != 1.0:
        sz = (int(ph.width * a.scale), int(ph.height * a.scale))
        ph = ph.resize(sz, Image.LANCZOS)
        rn = rn.resize(sz, Image.LANCZOS)
    tiles = []
    if a.mode in ('side', 'both'):
        tiles += [ph, rn]
    if a.mode in ('blend', 'both'):
        tiles.append(Image.blend(ph, rn, a.alpha))
    out = Image.new('RGB', (ph.width, ph.height * len(tiles) + 4 * (len(tiles) - 1)), (255, 255, 255))
    for i, t in enumerate(tiles):
        out.paste(t, (0, i * (ph.height + 4)))
    d = ImageDraw.Draw(out)
    d.text((6, 4), 'photo', fill=(255, 255, 0))
    if len(tiles) > 1:
        d.text((6, ph.height + 8), 'render' if a.mode != 'blend' else 'blend', fill=(255, 255, 0))
    out.save(a.out, quality=88)
    print('wrote', a.out, out.size)


if __name__ == '__main__':
    main()
