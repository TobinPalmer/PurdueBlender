"""List first-pass object names (sample per family) and parent info from the cached baseline objects.json.
Run: python audit/hovde_hall/second_pass/tools/list_names.py"""
import json, re, collections
P = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\hovde_hall\baseline\objects.json"
d = json.load(open(P, encoding="utf-8"))
objs = d if isinstance(d, list) else d.get("objects", d)
if isinstance(objs, dict):
    objs = [dict(name=k, **(v if isinstance(v, dict) else {})) for k, v in objs.items()]
print("count", len(objs), "keys", sorted(objs[0].keys()))
fam = collections.OrderedDict()
for o in objs:
    n = o["name"]
    f = re.sub(r"(_?[EW]?\d+(\.\d+)?)+$", "", n)
    fam.setdefault(f, []).append(n)
for f, ns in fam.items():
    print(f, len(ns), ns[:3] + (["..."] if len(ns) > 3 else []))
print("types", collections.Counter(o.get("type") for o in objs))
print("parents", collections.Counter(o.get("parent") for o in objs).most_common(5))
