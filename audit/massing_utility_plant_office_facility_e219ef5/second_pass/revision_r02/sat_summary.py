import sys, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from sat_check import run_sat
blend = os.environ.get("BLEND", "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend")
counts, samples, nt = run_sat(blend, max_samples=10**7)
print("SAT_COUNTS", counts)
g = collections.defaultdict(list)
for s in samples:
    ms = tuple(sorted((s[2], s[4])))
    g[(s[0][:9], s[1][5:], ms[0], ms[1], round(s[7]), round(s[8]), 0 if s[9]<3.6 else (4 if s[9]<7 else 7))].append(s)
# summary by region (u,v,z-bin 0.5m) and material pair
rows = sorted(g.items(), key=lambda kv: -len(kv[1]))
for k, v in rows[:int(os.environ.get("TOP", "60"))]:
    print("SATG", len(v), k, "z", v[0][9], "uv", v[0][7], v[0][8], "ov", v[0][6], "sep", v[0][5])

mp = os.environ.get("DBG")
if mp:
    for pair in mp.split(";"):
        a,b = pair.split(",")
        n=0
        for s in samples:
            if {s[2],s[4]}=={a,b}:
                print("DBG", s[1], s[2], s[3], s[4], "sep", s[5], "ov", s[6], "n", s[10], "z", s[9]); print("   A", s[11]); print("   B", s[12]); n+=1
                if n>=int(os.environ.get("DBGN","2")): break
