# Compact listing of coplanar_audit.py pairs (plain Python). Usage: python coplanar_summary.py <json> [prefix ...]
# Prints one line per pair whose objects match a prefix (default MATH_SP_): axis plane overlap-rect, and both faces
# (object short name, material, normal sign, rect u0 u1 v0 v1). Axis u/v: for x-plane (y,z); y-plane (x,z); z-plane (x,y).
import json, sys

d = json.load(open(sys.argv[1]))
pref = sys.argv[2:] or ["MATH_SP_"]
n = 0
for p in d["pairs"]:
    a, b = p["a"], p["b"]
    if not any(a[0].startswith(x) or b[0].startswith(x) for x in pref):
        continue
    ra, rb = a[3], b[3]
    ov = [max(ra[0], rb[0]), min(ra[1], rb[1]), max(ra[2], rb[2]), min(ra[3], rb[3])]
    sa = a[0].replace("MATH_SP_", "").replace("MATH_", "")
    sb = b[0].replace("MATH_SP_", "").replace("MATH_", "")
    print("%s=%.3f ov[%.2f..%.2f, %.2f..%.2f] %.2fm2 | %s %s %+d | %s %s %+d" % (
        p["axis"], p["plane"], ov[0], ov[1], ov[2], ov[3], p["overlap_m2"], sa, (a[1] or "-")[:18], a[2],
        sb, (b[1] or "-")[:18], b[2]))
    n += 1
print("LISTED", n, "of", d["pairs_total"])
