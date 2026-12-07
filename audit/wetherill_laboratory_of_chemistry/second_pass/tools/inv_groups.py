"""Summarise first-pass object groups (rooftop, interior, Leighty Commons) from baseline_detail.json.

Read-only helper for the second-pass builder (Rossen batch). Prints one line per object for the
groups that the builder keeps and re-places, so their positions can be checked.
"""
import json, re, sys

SRC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry\baseline_detail.json'
d = json.load(open(SRC))
pat = re.compile(sys.argv[1] if len(sys.argv) > 1 else r'^(WTHR_Rooftop|Leighty)')
for r in d['rows']:
    n = r['name']
    if not pat.search(n):
        continue
    mn = r.get('min'); mx = r.get('max')
    if mn:
        print(f"{n:44s} {r.get('type','')[:4]} x[{mn[0]:7.2f},{mx[0]:7.2f}] y[{mn[1]:7.2f},{mx[1]:7.2f}] z[{mn[2]:6.2f},{mx[2]:6.2f}] v={r.get('verts')}")
    else:
        print(f"{n:44s} {r.get('type','')[:4]} (no bbox) parent={r.get('parent')}")
