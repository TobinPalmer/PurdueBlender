"""Exact coplanar same-facing overlap areas (z-fighting) from inspect_asset_cand.json, using shapely."""
import json, sys
from collections import defaultdict
from shapely.geometry import Polygon
c = json.load(open('inspect_asset_cand.json'))
tot = defaultdict(float); ex = defaultdict(list)
for d in c:
    try:
        a = Polygon(d['pa']).buffer(0); b = Polygon(d['pb']).buffer(0)
        ar = a.intersection(b).area
    except Exception:
        continue
    if ar < 0.01:
        continue
    k = tuple(d['k']); tot[k] += ar
    ex[k].append((round(ar, 3), d['at'], d['n']))
rows = sorted(tot.items(), key=lambda x: -x[1])
out = []
for k, v in rows:
    e = sorted(ex[k], key=lambda x: -x[0])[:6]
    out.append(dict(pair=k, area_m2=round(v, 2), n=len(ex[k]), largest=e))
    print(round(v, 2), len(ex[k]), k, e[:3])
json.dump(out, open('zfight_exact.json', 'w'), indent=1)
