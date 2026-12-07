"""Side-by-side reference | render strips for the matched views.  python compare.py <render_dir> <prefix> <out_dir>"""
import sys, os, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '../../../research/second_pass/buildings/mechanical_engineering/sources')
PAIRS = json.load(open(os.path.join(HERE, 'comparison_pairs.json')))
rd, prefix, od = sys.argv[1:4]
os.makedirs(od, exist_ok=True)
for view, ref in PAIRS.items():
    rp = os.path.join(rd, f'{prefix}_{view}.png')
    if not os.path.exists(rp):
        continue
    a = Image.open(os.path.join(SRC, ref['file'])).convert('RGB')
    if ref.get('crop'):
        a = a.crop(ref['crop'])
    b = Image.open(rp).convert('RGB')
    H = 700
    a = a.resize((int(a.width * H / a.height), H))
    b = b.resize((int(b.width * H / b.height), H))
    im = Image.new('RGB', (a.width + b.width + 10, H + 30), (255, 255, 255))
    im.paste(a, (0, 30)); im.paste(b, (a.width + 10, 30))
    d = ImageDraw.Draw(im)
    d.text((5, 8), f"reference: {ref['file']} ({ref['label']})", fill=(0, 0, 0))
    d.text((a.width + 15, 8), f"model: {prefix}_{view}.png", fill=(0, 0, 0))
    im.save(os.path.join(od, f'{prefix}_compare_{view}.jpg'), quality=88)
    print(view)
