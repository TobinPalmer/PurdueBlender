"""Extract neighbour-dossier photos (EE / Physics) from origin/master into the cache and build a contact sheet.

Usage: python fetch_neighbor_sources.py <cache_out_dir>
Images stay cache-only (licence: see each source's metadata); only the printed notes are used in MSEE docs.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
EE = 'research/second_pass/buildings/electrical_engineering/sources/'
PH = 'research/second_pass/buildings/physics_building/sources/'
FILES = [EE + f'streetview_{n}.{e}' for n in ('northeast_front_2025', 'northwest_corner_2025', 'southeast_entry_gap_2025',
                                               'south_approach_2017', 'south_service_2017') for e in ('png', 'txt')]
FILES += [EE + n for n in ('maps_download_index.json', 'maps_northwest_rejected_interior.txt', 'maps_southwest_rejected_interior.txt',
                           'purdue_front_2025.jpg', 'msktd_2019_hero.jpg', 'purdue_2024_banner.jpg', 'reference_download_index.json')]
FILES += [PH + n for n in ('purdue_physics_event_2022.jpg', 'purdue_physics_facade_contact.jpg', 'site_download_index.json')]
FILES += ['audit/physics_building/purdue_physics_official_facade.jpg', 'audit/physics_building/purdue_physics_official_entrance.jpg',
          'audit/batch2_hicks/purdue_physics_2023_hicks_exterior.jpg']

got = []
for p in FILES:
    dst = os.path.join(OUT, p.replace('/', '__'))
    if not os.path.isfile(dst):
        if os.path.isfile(p):
            with open(p, 'rb') as f, open(dst, 'wb') as g:
                g.write(f.read())
        else:
            with open(dst, 'wb') as g:
                r = subprocess.run(['git', 'show', f'origin/master:{p}'], stdout=g, stderr=subprocess.PIPE)
            if r.returncode != 0:
                os.remove(dst)
                print('MISSING', p, r.stderr.decode(errors='ignore')[:120].strip())
                continue
    got.append(dst)

for d in got:
    if d.endswith('.txt'):
        print('=====', os.path.basename(d))
        print(open(d, encoding='utf-8', errors='ignore').read()[:1500])
for d in got:
    if d.endswith('.json'):
        print('=====', os.path.basename(d))
        txt = open(d, encoding='utf-8', errors='ignore').read()
        print(txt[:2500])

imgs = [d for d in got if d.lower().endswith(('.png', '.jpg', '.jpeg'))]
W, cols = 520, 3
tiles = []
for d in imgs:
    try:
        im = Image.open(d).convert('RGB')
    except Exception as e:
        print('BADIMG', d, e)
        continue
    print('IMG', os.path.basename(d), im.size)
    h = int(im.height * W / im.width)
    im = im.resize((W, h))
    canvas = Image.new('RGB', (W, h + 22), (255, 255, 255))
    canvas.paste(im, (0, 22))
    ImageDraw.Draw(canvas).text((4, 4), os.path.basename(d).split('__')[-1][:70], fill=(0, 0, 0))
    tiles.append(canvas)
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
H = sum(max(t.height for t in r) for r in rows)
sheet = Image.new('RGB', (W * cols, H), (255, 255, 255))
y = 0
for r in rows:
    for i, t in enumerate(r):
        sheet.paste(t, (i * W, y))
    y += max(t.height for t in r)
sheet.save(os.path.join(OUT, 'contact_neighbors.jpg'), quality=85)
print('SHEET', sheet.size)
