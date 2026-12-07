"""Peirce Hall second pass: annotated research crops (PIL only, no network).

Usage:  python research_crops.py <repo_root> <cache_dir> <out_dir> [stage]
Writes zoomed crops with a labelled pixel grid (original image coordinates) so
measurements can be read off and logged in viewpoint_log.json / second_pass_findings.md.
Stages: all (default) | sign | p1 | sv | aerial
"""
import glob
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageOps

REPO, CACHE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
STAGE = sys.argv[4] if len(sys.argv) > 4 else 'all'
os.makedirs(OUT, exist_ok=True)
ORIGIN = (-115.170644, -85.321301)
KX, KY = 111412.84 * math.cos(math.radians(40.4274)), 111040.0


def local_to_lonlat(x, y):
    return (x + ORIGIN[0]) / KX - 86.9137, (y + ORIGIN[1]) / KY + 40.4274


def merc(lon, lat):
    R = 6378137.0
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def grid_zoom(img, box, scale, step, name, marks=None, lines=None):
    """Crop box (orig coords), upscale, draw grid every `step` orig px labelled in orig coords."""
    x0, y0, x1, y1 = box
    c = img.crop(box).convert('RGB')
    c = c.resize((int((x1 - x0) * scale), int((y1 - y0) * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(c, 'RGBA')
    gx = (x0 // step + 1) * step
    while gx < x1:
        X = (gx - x0) * scale
        d.line([(X, 0), (X, c.height)], fill=(255, 0, 255, 90), width=1)
        d.text((X + 2, 2), str(gx), fill=(255, 255, 0, 255))
        gx += step
    gy = (y0 // step + 1) * step
    while gy < y1:
        Y = (gy - y0) * scale
        d.line([(0, Y), (c.width, Y)], fill=(255, 0, 255, 90), width=1)
        d.text((2, Y + 2), str(gy), fill=(255, 255, 0, 255))
        gy += step
    for (pts, col) in (lines or []):
        P = [((px - x0) * scale, (py - y0) * scale) for px, py in pts]
        d.line(P, fill=col, width=2)
    for (px, py, col, lab) in (marks or []):
        X, Y = (px - x0) * scale, (py - y0) * scale
        d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=col, width=2)
        if lab:
            d.text((X + 6, Y - 6), lab, fill=col)
    p = os.path.join(OUT, name)
    c.save(p, quality=90)
    print('wrote', p, c.size)
    return p


def find(pattern):
    hits = sorted(glob.glob(os.path.join(REPO, pattern)))
    return hits[0] if hits else None


rings = json.load(open(os.path.join(REPO, 'audit/peirce_hall/second_pass/gis_rings_local.json')))['features']
COLS = {'PRCE': (255, 40, 40, 255), 'CL50': (0, 230, 255, 255), 'PSYC': (255, 230, 0, 255),
        'SC': (60, 255, 60, 255), 'UNIV': (255, 140, 0, 255), 'SCHM': (200, 120, 255, 255)}

if STAGE in ('all', 'sign'):
    p = os.path.join(REPO, 'research/second_pass/buildings/psychological_sciences/sources/psych_sciences_sign_2014_original.jpg')
    im = ImageOps.exif_transpose(Image.open(p))
    print('sign photo transposed size', im.size)
    im.save(os.path.join(OUT, 'sign_transposed_full.jpg'), quality=92)
    grid_zoom(im, (0, 0, im.width, im.height), 0.4, 200, 'sign_grid_overview.jpg')
    grid_zoom(im, (0, 300, 1300, 1900), 0.75, 100, 'sign_left_face.jpg')
    grid_zoom(im, (1000, 300, 2448, 1900), 0.7, 100, 'sign_right_face.jpg')

if STAGE in ('all', 'p1'):
    p = os.path.join(REPO, 'research/second_pass/buildings/peirce_hall/sources/purdue_events_facade_2022.jpg')
    im = Image.open(p)
    print('P1 size', im.size)
    grid_zoom(im, (0, 0, im.width, im.height), 3, 20, 'p1_x3_grid.jpg')
    grid_zoom(im, (80, 10, 260, 210), 5, 10, 'p1_left_x5.jpg')
    grid_zoom(im, (230, 10, 400, 210), 5, 10, 'p1_right_x5.jpg')

if STAGE in ('all', 'sv'):
    for nm, box in (('streetview_northwest_context_2017', (560, 260, 820, 520)),
                    ('streetview_north_service_2017', (650, 280, 830, 520)),
                    ('streetview_north_middle_2017', (720, 300, 820, 520)),
                    ('streetview_north_close_2017', (760, 300, 900, 560))):
        p = find('research/second_pass/buildings/*/sources/%s.png' % nm) or find('research/second_pass/buildings/*/sources/%s.jpg' % nm)
        if not p:
            print('missing', nm)
            continue
        im = Image.open(p)
        print(nm, p, im.size)
        grid_zoom(im, box, 4, 10, 'sv_%s_x4.jpg' % nm.replace('streetview_', '').replace('_2017', ''))

if STAGE in ('all', 'aerial'):
    # CL50 aerial: WebMercator extent from its export json
    p = os.path.join(CACHE, 'neighbors', 'research__second_pass__buildings__class_of_1950__sources__aerial_world_imagery.png')
    if os.path.exists(p):
        im = Image.open(p)
        xmin, xmax, ymin, ymax = -9675487.777, -9675195.308, 4927946.756, 4928239.225
        W, H = im.size

        def px_cl50(x, y):
            mx, my = merc(*local_to_lonlat(x, y))
            return (mx - xmin) / (xmax - xmin) * W, (ymax - my) / (ymax - ymin) * H
        lines, marks = [], []
        for k, f in rings.items():
            for r in f['local_rings']:
                pts = [px_cl50(x, y) for x, y in r] + [px_cl50(*r[0])]
                lines.append((pts, COLS[k]))
        for x, y in rings['PRCE']['local_rings'][0]:
            u, v = px_cl50(x, y)
            print('CL50 aerial PRCE vertex local (%.2f, %.2f) -> px (%.1f, %.1f)' % (x, y, u, v))
        print('CL50 aerial m/px x %.4f' % ((xmax - xmin) / W * math.cos(math.radians(40.4274))))
        grid_zoom(im, (420, 260, 800, 580), 3, 20, 'aerial_cl50_peirce_overlay_x3.jpg', lines=lines)
        grid_zoom(im, (420, 260, 800, 580), 3, 20, 'aerial_cl50_peirce_raw_x3.jpg')
    # PSYC aerial: linear lon/lat extent (small area; linear interpolation of the bbox)
    p = find('research/second_pass/buildings/psychological_sciences/sources/current_world_imagery.jpg')
    if p:
        im = Image.open(p)
        W, H = im.size
        lo0, la0, lo1, la1 = -86.9162, 40.4262, -86.9134, 40.4279
        m0, n0 = merc(lo0, la0)
        m1, n1 = merc(lo1, la1)

        def px_psyc(x, y):
            mx, my = merc(*local_to_lonlat(x, y))
            return (mx - m0) / (m1 - m0) * W, (n1 - my) / (n1 - n0) * H
        lines = []
        for k, f in rings.items():
            for r in f['local_rings']:
                lines.append(([px_psyc(x, y) for x, y in r] + [px_psyc(*r[0])], COLS[k]))
        for x, y in rings['PRCE']['local_rings'][0]:
            u, v = px_psyc(x, y)
            print('PSYC aerial PRCE vertex local (%.2f, %.2f) -> px (%.1f, %.1f)' % (x, y, u, v))
        print('PSYC aerial m/px x %.4f y %.4f' % ((m1 - m0) / W * math.cos(math.radians(40.4274)), (n1 - n0) / H * math.cos(math.radians(40.4274))))
        grid_zoom(im, (380, 440, 780, 780), 3, 20, 'aerial_psyc_peirce_overlay_x3.jpg', lines=lines)
        grid_zoom(im, (380, 440, 780, 780), 3, 20, 'aerial_psyc_peirce_raw_x3.jpg')
