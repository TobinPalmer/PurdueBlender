"""Run the independent review's SAT coplanar gate (review_r01/inspect_and_render.py::run_independent_sat_check)
on the saved asset and group the offenders. Usage: Blender -b <asset.blend> -P sat_gate.py -- out.json"""
import sys, os, json, importlib.util
from collections import Counter
import bpy
ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
import types
src = open(os.path.join(ROOT, "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r01/inspect_and_render.py")).read()
src = src.replace(") < 15:", ") < 100000:")  # keep every offender sample (counts unchanged)
irev = types.ModuleType("irev"); irev.__file__ = "irev.py"; exec(compile(src, "irev.py", "exec"), irev.__dict__)
out = sys.argv[sys.argv.index("--") + 1]
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
res = irev.run_independent_sat_check(meshes)
import math
OX, OY = 984.009338, 51.890934
TU = math.atan2(77.174591 - 51.890934, 992.070496 - 984.009338) - math.pi * 0.5 + math.pi * 0.0
# THETA_V = atan2(dy, dx) of P15 - P00 ; THETA_U = THETA_V - 90deg
TV = math.atan2(77.174591 - 51.890934, 992.070496 - 984.009338); TU = TV - math.pi * 0.5
CU, SU = math.cos(TU), math.sin(TU)
def uvz(p): rx, ry = p[0] - OX, p[1] - OY; return (round(rx * CU + ry * SU, 2), round(-rx * SU + ry * CU, 2), p[2])
g = {}
for k, lst in res["samples"].items():
    for sm in lst:
        key = (k[:-5], sm.get("obj_a", sm.get("obj")), sm.get("mat_a", sm.get("mat")), sm.get("obj_b", ""), sm.get("mat_b", ""))
        d = g.setdefault(key, {"n": 0, "min_mm": 99, "max_mm": 0, "pos": []})
        d["n"] += 1; d["min_mm"] = min(d["min_mm"], sm["dist_mm"]); d["max_mm"] = max(d["max_mm"], sm["dist_mm"])
        if len(d["pos"]) < 60: d["pos"].append(uvz(sm["pos"]))
res["grouped"] = sorted(([list(k), v] for k, v in g.items()), key=lambda x: -x[1]["n"])
json.dump(res, open(out, "w"), indent=1)
print("COUNTS", res["counts"])
