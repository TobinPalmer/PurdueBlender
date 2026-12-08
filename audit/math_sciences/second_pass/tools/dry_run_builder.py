# Dry run of the math_sciences second-pass exterior builder OUTSIDE Blender (plain Python, stub bpy/bmesh/mathutils).
# It execs the part files exactly as the main builder does and calls the build functions with a fake MB.build, so
# NameError/TypeError/signature bugs show up in seconds instead of after a Blender queue wait. It also reports per-object
# face counts and bounds, degenerate faces, manifest-bound overruns and coincident overlapping faces (the Cycles
# black-face problem): same-plane face pairs whose overlap area is > MIN_AREA.
# Usage: python audit/math_sciences/second_pass/tools/dry_run_builder.py <out.json>
import sys, os, types, math, json, collections, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BD = os.path.join(WC, "modular", "buildings")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dry_run.json")
MIN_AREA = 2e-3


class Vector:
    def __init__(self, c):
        self.c = [float(v) for v in c]
    x = property(lambda s: s.c[0])
    y = property(lambda s: s.c[1])
    z = property(lambda s: s.c[2])
    def __add__(s, o): return Vector([a + b for a, b in zip(s.c, o)])
    def __sub__(s, o): return Vector([a - b for a, b in zip(s.c, o)])
    def __mul__(s, k): return Vector([a * k for a in s.c])
    __rmul__ = __mul__
    def __neg__(s): return Vector([-a for a in s.c])
    def __iter__(s): return iter(s.c)
    def __len__(s): return len(s.c)
    def __getitem__(s, i): return s.c[i]
    @property
    def length(s): return math.sqrt(sum(a * a for a in s.c))
    def normalized(s):
        L = s.length
        return Vector([a / L for a in s.c]) if L > 0 else Vector(s.c)
    def normalize(s):
        L = s.length
        if L > 0:
            s.c = [a / L for a in s.c]
    def cross(s, o):
        a, b = s.c, list(o)
        return Vector([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])
    def dot(s, o): return sum(a * b for a, b in zip(s.c, o))


class _Any:
    def __getattr__(self, k): return _Any()
    def __call__(self, *a, **k): return _Any()
    def __iter__(self): return iter([])
    def __getitem__(self, k): return _Any()


bpy = types.ModuleType("bpy"); bpy.data = _Any(); bpy.context = _Any(); bpy.ops = _Any()
mu = types.ModuleType("mathutils"); mu.Vector = Vector; mu.Matrix = _Any()
sys.modules.update({"bpy": bpy, "bmesh": types.ModuleType("bmesh"), "mathutils": mu})


class KeyDict(dict):
    def __missing__(self, k):
        return "MATH_SP_" + k


G = {"__name__": "dry_run", "__file__": os.path.join(BD, "build_math_sciences_second_pass.py")}
res = {"errors": [], "objects": {}, "degenerate": [], "coincident_pairs": 0, "coincident_top": []}
STATS = {}
try:
    p = os.path.join(BD, "build_math_sciences_sp_lib.py")
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)

    def fake_build(self, coll, root, merge=0.0005):
        objs = []
        for mat, (v, f) in self.d.items():
            if f:
                nm = "MATH_SP_" + self.part + "_" + mat.replace("MATH_SP_", "")
                pv, pf = STATS.setdefault(nm, ([], []))
                base = len(pv)
                pv.extend(v)
                pf.extend(tuple(base + i for i in fc) for fc in f)
                objs.append(types.SimpleNamespace(name=nm))
        return objs
    G["MB"].build = fake_build
    G.update({"M": KeyDict(), "COLL": None, "ROOT": None, "rep": collections.defaultdict(list), "bpy": bpy})
    # r02: take the level lists (FL_GIS, FL) straight from the main builder so the dry run never drifts from it
    for ln in open(G["__file__"], encoding="utf-8"):
        if ln.startswith(("FL_GIS =", "FL =", "FL.append(")):
            exec(ln, G)
    res["FL"] = G["FL"]
    res["FL_GIS"] = G.get("FL_GIS")
    for part in ("tower", "roof", "ground", "wings"):
        p = os.path.join(BD, "build_math_sciences_sp_%s.py" % part)
        alt = os.path.join(os.environ.get("DRY_ALT_DIR", ""), "build_math_sciences_sp_%s.py" % part)
        if os.environ.get("DRY_ALT_DIR") and os.path.exists(alt):  # scratch variant (what-if checks only)
            p = alt
            res.setdefault("alt_parts", []).append(alt)
        exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
    objs = G["build_tower"]() + G["build_roof"]() + G["build_ground"]() + G["build_wings"]() + G["build_support"]()
    res["n_build_objects"] = len(objs)
except Exception:
    res["errors"].append(traceback.format_exc())

if os.environ.get("DRY_MESH_OUT"):  # optional mesh dump for tools/dry_preview.py (z-buffer preview, no Blender)
    json.dump({k: [[[round(c, 4) for c in p] for p in v], [list(fc) for fc in f]] for k, (v, f) in STATS.items()},
              open(os.environ["DRY_MESH_OUT"], "w", encoding="utf-8"))
LB = {"x": [-18.815, 18.58], "y": [-34.19, 33.805], "z": [0.0, 42.9]}
allf = []
for nm, (v, f) in sorted(STATS.items()):
    mn = [min(p[i] for p in v) for i in range(3)]
    mx = [max(p[i] for p in v) for i in range(3)]
    out = [k for i, k in enumerate("xyz") if mn[i] < LB[k][0] - 0.01 or mx[i] > LB[k][1] + 0.01]
    res["objects"][nm] = {"faces": len(f), "min": [round(a, 3) for a in mn], "max": [round(a, 3) for a in mx], "outside": out}
    for fc in f:
        P = [v[i] for i in fc]
        n = [0.0, 0.0, 0.0]
        for i in range(len(P)):  # Newell normal
            a, b = P[i], P[(i + 1) % len(P)]
            n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
        L = math.sqrt(sum(c * c for c in n))
        if L < 2e-6 or any(c != c for c in n):
            if len(res["degenerate"]) < 40:
                res["degenerate"].append([nm, [[round(c, 3) for c in q] for q in P]])
            continue
        allf.append((nm, P, [c / L for c in n], L / 2))
res["n_faces"] = len(allf)


def _basis(n):
    a = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    u = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]]
    L = math.sqrt(sum(c * c for c in u)); u = [c / L for c in u]
    w = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
    return u, w


def _area(poly):
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                         for i in range(len(poly))))


def _clip(subj, clip):  # Sutherland-Hodgman, clip polygon must be convex
    def ccw(pl):
        s = sum(pl[i][0] * pl[(i + 1) % len(pl)][1] - pl[(i + 1) % len(pl)][0] * pl[i][1] for i in range(len(pl)))
        return pl if s > 0 else pl[::-1]
    out, clip = ccw(subj), ccw(clip)
    for i in range(len(clip)):
        A, B = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        side = lambda p: (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        for j in range(len(inp)):
            P, Q = inp[j], inp[(j + 1) % len(inp)]
            sp, sq = side(P), side(Q)
            if sp >= 0:
                out.append(P)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


buckets = collections.defaultdict(list)
for nm, P, n, ar in allf:
    s = 1.0
    for c in n:
        if abs(c) > 1e-6:
            s = 1.0 if c > 0 else -1.0
            break
    cn = tuple(round(c * s, 3) + 0.0 for c in n)
    d = round(sum(cn[i] * P[0][i] for i in range(3)), 3) + 0.0
    buckets[(cn, d)].append((nm, P, s, ar))
pairs = []
for (cn, d), fs in buckets.items():
    if len(fs) < 2:
        continue
    u, w = _basis(cn)
    items = []
    for nm, P, s, ar in fs:
        q = [(sum(p[i] * u[i] for i in range(3)), sum(p[i] * w[i] for i in range(3))) for p in P]
        items.append((min(a for a, b in q), max(a for a, b in q), min(b for a, b in q), max(b for a, b in q), q, nm, s, P))
    items.sort(key=lambda t: t[0])
    for i in range(len(items)):
        a = items[i]
        for j in range(i + 1, len(items)):
            b = items[j]
            if b[0] >= a[1] - 1e-4:
                break
            if b[2] >= a[3] - 1e-4 or a[2] >= b[3] - 1e-4:
                continue
            ov = _area(_clip(a[4], b[4]))
            if ov > MIN_AREA:
                pairs.append((round(ov, 4), a[5], b[5], "same" if a[6] == b[6] else "opposite",
                              [round(sum(c) / len(a[7]), 2) for c in zip(*a[7])]))
pairs.sort(key=lambda t: -t[0])
res["coincident_pairs"] = len(pairs)
res["coincident_same_normal"] = sum(1 for p in pairs if p[3] == "same")
cnt = collections.Counter((p[1], p[2], p[3]) for p in pairs)
res["coincident_by_objects"] = [[k[0], k[1], k[2], v] for k, v in cnt.most_common(40)]
res["coincident_top"] = pairs[:60]
res["same_normal_pairs"] = [p for p in pairs if p[3] == "same"][:80]
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
print("DRY_RUN", "errors", len(res["errors"]), "objects", len(res["objects"]), "faces", res["n_faces"], "degenerate",
      len(res["degenerate"]), "coincident", res["coincident_pairs"], "same_normal", res["coincident_same_normal"],
      "outside", [k for k, o in res["objects"].items() if o["outside"]])
for p in res["same_normal_pairs"][:40]:
    print("SAME", p)
for e in res["errors"]:
    print(e)
