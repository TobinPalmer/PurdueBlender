"""Enhanced evidence crops for math_sciences (archive 823/824, Stats photo, RCAC).

Writes contact sheets to the cache view folder (not committed):
  cache/math_sciences/view/crops_823.jpg, crops_824_stats.jpg, rcac_small.jpg
Usage: python audit/math_sciences/second_pass/tools/evidence_crops.py
"""
import os
from PIL import Image, ImageOps

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
SRC = os.path.join(WC, 'research', 'second_pass', 'buildings', 'math_sciences', 'sources')
OUT = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\view'
os.makedirs(OUT, exist_ok=True)


def crop(im, box, scale, auto=True):
    c = im.crop(box)
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    if auto:
        c = ImageOps.autocontrast(c.convert('RGB'), cutoff=1)
    return c.convert('RGB')


def sheet(tiles, width=1600, pad=8):
    rows, row, w = [], [], 0
    for t in tiles:
        if t.width > width:
            t = t.resize((width, int(t.height * width / t.width)), Image.LANCZOS)
        if w + t.width + pad > width and row:
            rows.append(row)
            row, w = [], 0
        row.append(t)
        w += t.width + pad
    if row:
        rows.append(row)
    H = sum(max(t.height for t in r) + pad for r in rows)
    S = Image.new('RGB', (width, H), (40, 40, 40))
    y = 0
    for r in rows:
        x = 0
        for t in r:
            S.paste(t, (x, y))
            x += t.width + pad
        y += max(t.height for t in r) + pad
    return S


a823 = Image.open(os.path.join(SRC, 'archive', 'math_sciences_archive_823.jpg')).convert('L')
a824 = Image.open(os.path.join(SRC, 'archive', 'math_sciences_archive_824.jpg')).convert('L')
st = Image.open(os.path.join(SRC, 'purdue_statistics_math_building.jpg')).convert('RGB')

t823 = [
    crop(a823, (40, 30, 260, 160), 4),      # top corner: end face, step, side-zone coping
    crop(a823, (150, 60, 350, 230), 3),     # side-zone south face + east face upper rows
    crop(a823, (30, 330, 381, 430), 3),     # ground storey
    crop(a823, (190, 200, 345, 380), 3),    # paired groups mid/lower face
]
sheet(t823).save(os.path.join(OUT, 'crops_823.jpg'), quality=90)

t824 = [
    crop(a824, (140, 110, 480, 180), 3),    # top band, louvres, copings
    crop(a824, (130, 335, 480, 400), 3),    # ground storey
    crop(a824, (225, 150, 305, 260), 4),    # one paired group (upper)
    crop(a824, (0, 330, 160, 400), 4),      # low north wing at left
]
sheet(t824).save(os.path.join(OUT, 'crops_824.jpg'), quality=90)

tst = [
    crop(st, (20, 0, 196, 170), 4, auto=False),   # paired strips + end bay
    crop(st, (90, 120, 196, 215), 5, auto=False), # ground storey right
]
sheet(tst).save(os.path.join(OUT, 'crops_stats.jpg'), quality=90)

rc = Image.open(os.path.join(SRC, 'math_dc_showcase_window_progress_2026-08.png')).convert('RGB')
rc.thumbnail((1000, 1000))
rc.save(os.path.join(OUT, 'rcac_small.jpg'), quality=88)
print('ok', [os.path.getsize(os.path.join(OUT, f)) for f in ('crops_823.jpg', 'crops_824.jpg', 'crops_stats.jpg', 'rcac_small.jpg')])
