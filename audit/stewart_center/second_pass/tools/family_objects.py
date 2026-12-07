"""List first-pass objects of the kept interior families (small families in full, big ones sampled).

Usage: python audit/stewart_center/second_pass/tools/family_objects.py <baseline_objects.json>
"""
import json
import sys

d = json.load(open(sys.argv[1]))
objs = d['objects']
KEEP = ('Loeb_', 'HSSE_', 'Ringel_', 'STEW_Concourse', 'STEW_Desk', 'STEW_Directional', 'STEW_Lantern', 'STEW_Welcome')
fam = {}
for o in objs:
    n = o['name']
    if not n.startswith(KEEP):
        continue
    k = '_'.join(n.split('_')[:2])
    fam.setdefault(k, []).append(o)
for k in sorted(fam):
    lst = fam[k]
    show = lst if len(lst) <= 15 else lst[:6]
    print('== %s (%d)' % (k, len(lst)))
    for o in show:
        mn, mx = o.get('min'), o.get('max')
        bb = '(%.2f,%.2f,%.2f)-(%.2f,%.2f,%.2f)' % (tuple(mn) + tuple(mx)) if mn and mn[0] < 1e8 else '-'
        print('  %-40s %-6s %-48s v%-4s %s data=%s users=%s' % (
            o['name'], o['type'][:6], bb, o.get('verts'), ','.join(m.replace('Stewart_', '') for m in o.get('mats', [])),
            o.get('data'), o.get('users')))
# seat mesh sharing
seat = fam.get('Loeb_Seat', [])
datas = {}
for o in seat:
    datas.setdefault(o.get('data'), 0)
    datas[o.get('data')] += 1
print('seat mesh datablocks:', len(datas), 'max users', max(datas.values()) if datas else 0)
parts = {}
for o in seat:
    p = o['name'].split('_')[2] if len(o['name'].split('_')) > 2 else '?'
    parts[p] = parts.get(p, 0) + 1
print('seat parts:', parts)
xs = sorted(set(round((o['min'][1] + o['max'][1]) / 2, 2) for o in seat if 'Base' in o['name']))
print('seat base row Ys (%d):' % len(xs), xs[:40])
