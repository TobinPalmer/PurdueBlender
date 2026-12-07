"""Side-by-side matched comparisons (reference photo | render) for stewart_center, plus one overview sheet.

python audit/stewart_center/second_pass/tools/compose_matched.py --renders <dir with match_*.png / int_*.png>
    --out <comparisons dir> [--pairs photo_id=render_name,...]
Exterior pairs come from research viewpoint_log.json (match_<id>.png); interior pairs are given with --pairs
(photo id from viewpoint_log -> interior render name). Photos are scaled to the render height; nothing is cropped.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

A = sys.argv[1:]


def arg(n, d=None):
    return A[A.index(n) + 1] if n in A else d


WC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
REN = arg('--renders')
OUT = arg('--out')
os.makedirs(OUT, exist_ok=True)
LOG = json.load(open(os.path.join(WC, 'research', 'second_pass', 'buildings', 'stewart_center', 'viewpoint_log.json'),
                     encoding='utf-8'))
BYID = {v['id']: v for v in LOG['views']}
pairs = []
for v in LOG['views']:
    if v.get('approx_camera_local') and os.path.exists(os.path.join(REN, 'match_%s.png' % v['id'])):
        pairs.append((v['id'], 'match_%s' % v['id']))
for p in (arg('--pairs', '') or '').split(','):
    if '=' in p:
        pid, rn = p.split('=', 1)
        if pid in BYID and os.path.exists(os.path.join(REN, rn + '.png')):
            pairs.append((pid, rn))
H = 520
tiles = []
for pid, rn in pairs:
    photo = Image.open(os.path.join(WC, BYID[pid]['local_path'])).convert('RGB')
    ren = Image.open(os.path.join(REN, rn + '.png')).convert('RGB')
    photo = photo.resize((max(1, int(photo.width * H / photo.height)), H))
    ren = ren.resize((max(1, int(ren.width * H / ren.height)), H))
    im = Image.new('RGB', (photo.width + ren.width + 12, H + 30), (255, 255, 255))
    im.paste(photo, (0, 30))
    im.paste(ren, (photo.width + 12, 30))
    d = ImageDraw.Draw(im)
    cam = BYID[pid].get('approx_camera_local') or {}
    d.text((6, 8), 'reference: %s  (%s)' % (pid, BYID[pid].get('captured', '')), fill=(0, 0, 0))
    d.text((photo.width + 18, 8), 'render: %s  camera confidence: %s' % (rn, cam.get('confidence', 'interior, approx.')),
           fill=(0, 0, 0))
    fn = os.path.join(OUT, '%s_vs_%s.jpg' % (pid, rn))
    im.save(fn, quality=88)
    tiles.append(im)
    print('PAIR', fn)
if tiles:
    W, TW = 1600, 794                      # two tiles per row
    rows = [t.resize((TW, int(t.height * TW / t.width))) for t in tiles]
    rh = max(r.height for r in rows) + 6
    sheet = Image.new('RGB', (W, rh * ((len(rows) + 1) // 2)), (255, 255, 255))
    for i, r in enumerate(rows):
        sheet.paste(r, ((i % 2) * (TW + 12), (i // 2) * rh))
    sheet.save(os.path.join(OUT, arg('--overview', 'matched_overview.jpg')), quality=82)
print('PAIRS', len(tiles))
