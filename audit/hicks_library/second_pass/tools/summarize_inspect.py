"""Compact text summary of baseline_next30/inspect_detail.json (plain Python).

python summarize_inspect.py <inspect_detail.json> <out.txt>
Lists every non-furniture object (name, type, collections, world bbox, v/f, materials),
per-collection counts and z-ranges, so the builder can decide what to keep/replace.
"""
import json, sys
from collections import defaultdict

d = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
objs = d["objects"]
FURN = ("HIKS_2013_Study_Furnishing_Interpretation", "HIKS_R2_2013_Furnishing_Details")
colstat = defaultdict(lambda: [0, 1e9, -1e9, 1e9, -1e9, 1e9, -1e9])
for o in objs:
    cols = [c for c in o.get("collections", []) if c != "Asset_hicks_library"] or ["(Asset root level)"] if "Asset_hicks_library" in o.get("collections", []) else o.get("collections", [])
    for c in cols:
        s = colstat[c]
        s[0] += 1
        b = o.get("wbb")
        if b:
            s[1] = min(s[1], b[0][0]); s[2] = max(s[2], b[0][1])
            s[3] = min(s[3], b[1][0]); s[4] = max(s[4], b[1][1])
            s[5] = min(s[5], b[2][0]); s[6] = max(s[6], b[2][1])
out.append("== collections: count, x, y, z ranges ==")
for c, s in sorted(colstat.items()):
    out.append("%-48s n=%4d x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]" % (c, s[0], s[1], s[2], s[3], s[4], s[5], s[6]))
out.append("")
out.append("== non-furniture objects ==")
for o in objs:
    cols = o.get("collections", [])
    if any(c in FURN for c in cols):
        continue
    b = o.get("wbb")
    bs = " x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]" % (b[0][0], b[0][1], b[1][0], b[1][1], b[2][0], b[2][1]) if b else ""
    out.append("%s | %s | %s | par=%s | loc=%s%s | v=%s f=%s | mats=%s | mods=%s" % (
        o["name"], o["type"], ",".join(c for c in cols if c != "Asset_hicks_library") or "-", o.get("parent"),
        [round(x, 2) for x in o.get("loc", [])], bs, o.get("v"), o.get("f"), ",".join(o.get("mats", []) or []), o.get("mods")))
out.append("")
out.append("== furniture objects: name prefixes and z-range ==")
pref = defaultdict(lambda: [0, 1e9, -1e9])
for o in objs:
    if any(c in FURN for c in o.get("collections", [])):
        k = "_".join(o["name"].split("_")[:3])
        p = pref[k]; p[0] += 1
        b = o.get("wbb")
        if b:
            p[1] = min(p[1], b[2][0]); p[2] = max(p[2], b[2][1])
for k, p in sorted(pref.items()):
    out.append("%-40s n=%3d z[%.2f,%.2f]" % (k, p[0], p[1], p[2]))
for k in d:
    if k not in ("objects", "scene_collection_trees"):
        v = d[k]
        out.append("TOP %s: %s" % (k, json.dumps(v)[:1500]))
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out) + "\n")
print("wrote", sys.argv[2], len(out), "lines")
