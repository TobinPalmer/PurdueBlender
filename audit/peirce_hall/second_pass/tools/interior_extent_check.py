"""List first-pass interior objects that reach into the exterior wall zone (plain Python, shapely).

Usage: python interior_extent_check.py <inspect_json> [inset_m]
inspect_json = output of inspect_detail.py (objects with world bboxes).
Prints, for every kept interior mesh (collection Interior_Interpretive or name 'Interpretive ...'),
whether its XY bbox leaves the footprint inset by <inset_m> (default 0.42 m = new wall thickness).
"""
import json
import sys
from collections import Counter

from shapely.geometry import Polygon, box

d = json.load(open(sys.argv[1]))
inset = float(sys.argv[2]) if len(sys.argv) > 2 else 0.42
ring = [(-19.649, 12.748), (19.649, 12.673), (19.612, -6.53), (3.747, -6.499), (3.735, -12.748),
        (-18.802, -12.705), (-18.8, -11.976), (-19.644, -11.969)]
poly = Polygon(ring)
inner = poly.buffer(-inset, join_style=2)
objs = d['objects']
inter = [o for o in objs if o['name'].startswith('Interpretive ') or 'Interior_Interpretive' in o['collections']]
other = [o for o in objs if o not in inter]
print('objects', len(objs), 'interior', len(inter), 'other', len(other))
print('interior collections', Counter(c for o in inter for c in o['collections']))
print('other collections', Counter(c for o in other for c in o['collections']))
print('other prefixes', Counter(o['name'].split('.')[0].rstrip('0123456789 _') for o in other).most_common(60))
bad = []
for o in inter:
    if o['type'] != 'MESH':
        continue
    (x0, x1), (y0, y1), (z0, z1) = o['bbox']
    b = box(x0, y0, x1, y1) if (x1 > x0 and y1 > y0) else box(x0 - 1e-3, y0 - 1e-3, x1 + 1e-3, y1 + 1e-3)
    if not inner.contains(b):
        bad.append((o['name'], o['collections'][0], [x0, x1], [y0, y1], [z0, z1], round(b.difference(inner).area, 3)))
print('interior meshes leaving inset footprint:', len(bad))
for r in sorted(bad, key=lambda r: (r[4][0], r[0])):
    print('  %-42s %-24s x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f] out_area=%.3f' % (r[0][:42], r[1][:24], r[2][0], r[2][1], r[3][0], r[3][1], r[4][0], r[4][1], r[5]))
# coarse summary of interior by name prefix with z range
pref = {}
for o in inter:
    if o['type'] != 'MESH':
        continue
    k = o['name'].split('.')[0].rstrip('0123456789 _')
    z = o['bbox'][2]
    p = pref.setdefault(k, [0, 1e9, -1e9])
    p[0] += 1
    p[1] = min(p[1], z[0])
    p[2] = max(p[2], z[1])
print('interior prefixes (count, zmin, zmax):')
for k, v in sorted(pref.items(), key=lambda kv: -kv[1][0])[:50]:
    print('  %-40s %3d z[%.2f,%.2f]' % (k[:40], v[0], v[1], v[2]))
