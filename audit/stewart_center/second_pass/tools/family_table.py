"""Print a compact table of the first-pass object families (from cache/stewart_center/baseline_objects.json).

Usage: python audit/stewart_center/second_pass/tools/family_table.py <baseline_objects.json>
"""
import json
import sys

d = json.load(open(sys.argv[1]))
fams = d['families']
print('%-34s %5s %24s %24s %6s  %s' % ('family', 'n', 'min', 'max', 'verts', 'mats'))
for k in sorted(fams):
    f = fams[k]
    mn = f['min']; mx = f['max']
    if mn[0] > 1e8:
        print('%-34s %5d %s' % (k, f['n'], '(no geometry)'))
        continue
    print('%-34s %5d %24s %24s %6d  %s' % (
        k, f['n'], '(%.1f,%.1f,%.1f)' % tuple(mn), '(%.1f,%.1f,%.1f)' % tuple(mx), f['verts'],
        ','.join(m.replace('Stewart_', '') for m in f['mats'])[:60]))
other = [k for k in d if k != 'families']
print('other keys:', other)
for k in other:
    v = d[k]
    if isinstance(v, (int, float, str)):
        print(k, v)
    elif isinstance(v, list):
        print(k, 'list', len(v), str(v[:3])[:300])
    elif isinstance(v, dict):
        print(k, 'dict', len(v), str(list(v.items())[:3])[:300])
