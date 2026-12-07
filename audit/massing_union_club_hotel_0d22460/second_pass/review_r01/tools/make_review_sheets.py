"""Reviewer comparison sheets for massing_union_club_hotel_0d22460 r01 (PIL only).

usage: python make_review_sheets.py <cache renders dir> <review dir>
Writes <review>/comparisons/*.jpg (reference | render | 50% overlay for matched views),
contact sheets of the 13 standard views, and JPEG copies of every render in <review>/renders/.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

R = sys.argv[1]
OUT = sys.argv[2]
REPO = os.path.abspath(os.path.join(OUT, '..', '..', '..', '..'))
SRC_R = os.path.join(REPO, 'research', 'second_pass', 'buildings', 'massing_union_club_hotel_0d22460', 'sources')
SRC_A = os.path.join(REPO, 'audit', 'massing_union_club_hotel_0d22460', 'second_pass', 'sources')
CMP = os.path.join(OUT, 'comparisons')
RJ = os.path.join(OUT, 'renders')
os.makedirs(CMP, exist_ok=True)
os.makedirs(RJ, exist_ok=True)
try:
    FONT = ImageFont.truetype('arial.ttf', 18)
except Exception:
    FONT = ImageFont.load_default()

MATCHED = [
    ('MARR-EXT-02 (dusk, from Grant St)', os.path.join(SRC_R, 'marriott_exterior_dusk.jpg'), 'm_marr02'),
    ('CDG-EXT-01 (same viewpoint, wider)', os.path.join(SRC_R, 'circle_design_group_exterior.jpeg'), 'm_cdg'),
    ('MARR-EXT-01 (drive, looking NNW)', os.path.join(SRC_R, 'marriott_exterior.jpg'), 'm_marr01'),
    ('SHIEL-EXT (porte-cochere from S)', os.path.join(SRC_A, 'shiel_ext_2024.jpg'), 'm_shiel'),
    ('SHIEL-EXT-2 (drive, looking NNE)', os.path.join(SRC_A, 'shiel_ext2_2024.jpg'), 'm_shiel2'),
    ('COMMONS-DD33 2012 (porte-cochere E, pre-renovation)', os.path.join(SRC_A, 'commons_DD33_2012_porte_cochere_east.jpg'), 'm_dd33'),
]


def fit(im, w):
    return im.resize((w, int(round(im.size[1] * w / im.size[0]))), Image.LANCZOS)


def save(im, path):
    q = 88
    while True:
        im.save(path, quality=q, optimize=True)
        if os.path.getsize(path) <= 2_000_000 or q <= 50:
            break
        q -= 8
    print('wrote', path, os.path.getsize(path))


def sheet(title, panels, path, pw=680):
    ims = [(cap, fit(im.convert('RGB'), pw)) for cap, im in panels]
    h = max(im.size[1] for _, im in ims)
    W = pw * len(ims) + 8 * (len(ims) + 1)
    S = Image.new('RGB', (W, h + 70), (245, 245, 245))
    d = ImageDraw.Draw(S)
    d.text((8, 6), title, fill=(0, 0, 0), font=FONT)
    x = 8
    for cap, im in ims:
        d.text((x, 34), cap, fill=(40, 40, 40), font=FONT)
        S.paste(im, (x, 62))
        x += pw + 8
    save(S, path)


for title, ref, name in MATCHED:
    rp = os.path.join(R, 'extra', name + '.png')
    if not (os.path.exists(ref) and os.path.exists(rp)):
        print('skip', name)
        continue
    a = Image.open(ref).convert('RGB')
    b = Image.open(rp).convert('RGB').resize(a.size, Image.LANCZOS)
    ov = Image.blend(a, b, 0.5)
    sheet('massing_union_club_hotel_0d22460 r01 review: ' + title, [('reference', a), ('r01 render, reviewer camera', b),
                                                                 ('50% overlay', ov)], os.path.join(CMP, 'cmp_' + name + '.jpg'))

# roof vs Esri orthophoto
esri = os.path.join(SRC_A, 'esri_z20_aerial_clean.jpg')
roof = os.path.join(R, 'roof.png')
if os.path.exists(esri) and os.path.exists(roof):
    sheet('Roof plan: Esri World Imagery z20 (north up) | r01 orthographic roof render (north up)',
          [('ESRI-Z20', Image.open(esri)), ('r01 roof', Image.open(roof))], os.path.join(CMP, 'cmp_roof_esri.jpg'), pw=1010)

# contact sheets of the 13 standard views
groups = {'contact_elevations_obliques': ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest'],
          'contact_roof_eye': ['roof', 'eye_south', 'eye_north', 'eye_east', 'eye_west']}
for gname, views in groups.items():
    ims = [(v, Image.open(os.path.join(R, v + '.png')).convert('RGB')) for v in views if os.path.exists(os.path.join(R, v + '.png'))]
    if not ims:
        continue
    cw = 500
    rows = (len(ims) + 3) // 4
    ch = int(cw * 0.62)
    S = Image.new('RGB', (4 * cw + 40, rows * (ch + 30) + 40), (245, 245, 245))
    d = ImageDraw.Draw(S)
    d.text((8, 6), 'massing_union_club_hotel_0d22460 r01 reviewer renders: ' + gname, fill=(0, 0, 0), font=FONT)
    for k, (v, im) in enumerate(ims):
        x, y = 8 + (k % 4) * (cw + 8), 34 + (k // 4) * (ch + 30)
        d.text((x, y), v, fill=(40, 40, 40), font=FONT)
        S.paste(fit(im, cw).crop((0, 0, cw, ch)), (x, y + 24))
    save(S, os.path.join(CMP, gname + '.jpg'))

# JPEG copies of all renders
for root in (R, os.path.join(R, 'extra')):
    for fn in sorted(os.listdir(root)):
        if fn.endswith('.png'):
            im = Image.open(os.path.join(root, fn)).convert('RGB')
            if im.size[0] > 1400:
                im = fit(im, 1400)
            save(im, os.path.join(RJ, fn[:-4] + '.jpg'))
