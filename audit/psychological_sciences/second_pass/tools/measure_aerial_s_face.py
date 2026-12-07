"""Window rhythm on the PSYC south (courtyard) face from the 2007 e-Archives obliques (read-only on sources/).

Usage: python measure_aerial_s_face.py <out_dir_abs>
For each crop: a 2x enlarged, gridded copy of the S-face band (grid every 10 crop px, labels every 50) for manual
reading, plus a column-darkness profile along each window row (mean of the darkest 30% of the band per column,
3-px smoothing) with local minima below median - 2.5 * MAD. Prints the minima, their spacing and a JSON summary.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

WC = Path(__file__).resolve().parents[4]
SRC = WC / 'audit/psychological_sciences/second_pass/sources'
# crop file, S-face x range (crop px), window-row bands (y0, y1), region shown in the gridded copy (x0, y0, x1, y1)
CROPS = {
    'EARCH-2617': ('EARCH-2617_psyc_south_courtyard_crop_x3.jpg', (330, 995), [(612, 650), (672, 712)],
                   (300, 440, 1070, 780)),
    'EARCH-2618': ('EARCH-2618_2007_psyc_sw2_crop_x3p5.jpg', (405, 970), [(660, 698), (718, 758)],
                   (380, 520, 1030, 770)),
}


def lum(px):
    r, g, b = px[:3]
    return 0.299 * r + 0.587 * g + 0.114 * b


def profile(im, x0, x1, y0, y1):
    out = []
    for x in range(x0, x1):
        col = sorted(lum(im.getpixel((x, y))) for y in range(y0, y1))
        k = max(1, int(len(col) * 0.3))
        out.append(sum(col[:k]) / k)
    sm = [sum(out[max(0, i - 1):i + 2]) / len(out[max(0, i - 1):i + 2]) for i in range(len(out))]
    return sm


def minima(sm, x0):
    s = sorted(sm)
    med = s[len(s) // 2]
    mad = sorted(abs(v - med) for v in sm)[len(sm) // 2] or 1.0
    thr = med - 2.5 * mad
    pts, i = [], 0
    while i < len(sm):
        if sm[i] < thr:
            j = i
            while j < len(sm) and sm[j] < thr:
                j += 1
            seg = sm[i:j]
            k = i + seg.index(min(seg))
            pts.append({'x': x0 + k, 'w': j - i, 'v': round(min(seg), 1)})
            i = j
        else:
            i += 1
    return pts, round(med, 1), round(mad, 1), round(thr, 1)


def gridded(im, box, out):
    x0, y0, x1, y1 = box
    c = im.crop(box).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for x in range(x0 - x0 % 10 + 10, x1, 10):
        X = (x - x0) * 2
        d.line([(X, 0), (X, c.height)], fill=(0, 255, 255) if x % 50 == 0 else (90, 90, 90), width=1)
        if x % 50 == 0:
            d.text((X + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(y0 - y0 % 10 + 10, y1, 10):
        Y = (y - y0) * 2
        d.line([(0, Y), (c.width, Y)], fill=(0, 255, 255) if y % 50 == 0 else (90, 90, 90), width=1)
        if y % 50 == 0:
            d.text((2, Y + 2), str(y), fill=(255, 255, 0))
    c.save(out, quality=92)


def main():
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    res = {}
    for key, (fn, (fx0, fx1), rows, box) in CROPS.items():
        im = Image.open(SRC / fn).convert('RGB')
        gridded(im, box, out_dir / f'{key}_sface_grid.jpg')
        r = {'file': fn, 'size': im.size, 'face_x': [fx0, fx1], 'rows': []}
        for y0, y1 in rows:
            pts, med, mad, thr = minima(profile(im, fx0, fx1, y0, y1), fx0)
            xs = [p['x'] for p in pts]
            gaps = [b - a for a, b in zip(xs, xs[1:])]
            r['rows'].append({'band': [y0, y1], 'median': med, 'mad': mad, 'thr': thr, 'n': len(pts),
                              'minima': pts, 'gaps': gaps})
            print(key, 'band', (y0, y1), 'n', len(pts), 'x', xs, 'gaps', gaps)
        res[key] = r
    (out_dir / 'sface_rhythm.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    print('SFACE_OK', out_dir)


if __name__ == '__main__':
    main()
