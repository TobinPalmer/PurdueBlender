"""Run tools/colour_compare.py with fixed sample boxes on photos P1, P4, P5 and the matching
renders <rev_dir>/matched/{P1,P4,P5}.png. Writes <rev_dir>/colour_vs_photos.json.
Boxes were checked visually (cache tmp p1_boxes.jpg, p5_boxes.jpg; P4 on the grid sheet):
  P4: red = NW lounge middle pier between the window columns; buff = spandrel above the curtain wall.
  P5: red = left red pier of the N logo block; buff = logo field left of the sculpture.
  P1: red = SW wing west wall between window rows (photo buff box rejected: it hit red brick).
Render boxes assume the matched cameras of r01/cams.json (r02 uses a byte copy).
usage: python colour_runs.py <rev_dir>"""
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
SRC = os.path.join(SP, 'sources')
PHOTO = {'P1': 'P1_oep_west_south_2026.jpg', 'P4': 'P4_purdue_lib304_north_frontal.jpg',
         'P5': 'P5_purdue_news_2014_ne_oblique.jpg'}
BOXES = {
    'P4': ({'red': (1040, 280, 1120, 370), 'buff': (540, 66, 835, 150)},
           {'red': (482, 115, 518, 190), 'buff': (260, 55, 390, 95)}),
    'P5': ({'red': (532, 450, 568, 900), 'buff': (600, 520, 680, 760)},
           {'red': (303, 120, 316, 300), 'buff': (326, 110, 346, 230)}),
    'P1': ({'red': (1047, 620, 1117, 698)}, {'red': (530, 195, 580, 235)}),
}


def run(img, boxes, scale=1.0):
    args = [sys.executable, os.path.join(HERE, 'colour_compare.py'), img]
    args += ['%s=%d,%d,%d,%d' % ((k,) + tuple(int(round(c * scale)) for c in v)) for k, v in boxes.items()]
    if 'red' in boxes and 'buff' in boxes:
        args += ['--ratio', 'red/buff']
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return json.loads(out)


rev = os.path.abspath(sys.argv[1])
res = {}
for view, (pb, rb) in BOXES.items():
    rimg = os.path.join(rev, 'matched', view + '.png')
    scale = Image.open(rimg).size[0] / 700.0   # render boxes were picked on the 700 px r01 matched views
    res[view] = {'photo': run(os.path.join(SRC, PHOTO[view]), pb),
                 'render': run(rimg, rb, scale)}
    for side in ('photo', 'render'):
        b = res[view][side]['boxes']
        c = b['red']['lin_rgb']
        line = '%s %-6s red chroma %s r/g %.2f b/g %.2f' % (view, side, b['red']['chroma'], c[0] / c[1], c[2] / c[1])
        if 'buff' in b:
            d = b['buff']['lin_rgb']
            line += ' | buff chroma %s r/g %.2f b/g %.2f' % (b['buff']['chroma'], d[0] / d[1], d[2] / d[1])
        print(line)
out = os.path.join(rev, 'colour_vs_photos.json')
json.dump(res, open(out, 'w'), indent=1)
print('wrote', out)
