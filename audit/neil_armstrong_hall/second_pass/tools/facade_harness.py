"""Offline facade harness for the Neil Armstrong Hall exterior builder (no Blender needed).

Runs the exterior wall builders with stub bpy / bmesh / mathutils modules, draws one flat-colour elevation PNG per
facade (painter's algorithm, viewed from outside, screen-right = along the ccw edge), and checks every glazed
opening against the interior partition lines that meet that facade and against the storey slabs and ceilings.

usage (from the repo root):
    python audit/neil_armstrong_hall/second_pass/tools/facade_harness.py BUILDER.py OUT_DIR [--scale 16]

The stub Vector is strict on purpose (dimension mismatches and Vector + tuple raise, as mathutils does), so a
builder edit that would crash inside Blender fails here first. It does not reproduce bmesh or materials.
"""
import argparse
import json
import math
import os
import sys
import types

from PIL import Image, ImageDraw


class Vector:
    __hash__ = None

    def __init__(self, v=(0.0, 0.0, 0.0)):
        self._v = [float(a) for a in v]

    def _o(self, o, op):
        if not isinstance(o, Vector):
            raise TypeError("Vector %s: invalid operand %r" % (op, type(o)))
        if len(o._v) != len(self._v):
            raise ValueError("Vector %s: size mismatch %d vs %d" % (op, len(self._v), len(o._v)))
        return o._v

    def __add__(self, o):
        return Vector([a + b for a, b in zip(self._v, self._o(o, "+"))])

    def __sub__(self, o):
        return Vector([a - b for a, b in zip(self._v, self._o(o, "-"))])

    def __mul__(self, s):
        if isinstance(s, Vector):
            return Vector([a * b for a, b in zip(self._v, self._o(s, "*"))])
        return Vector([a * float(s) for a in self._v])

    __rmul__ = __mul__

    def __truediv__(self, s):
        return Vector([a / float(s) for a in self._v])

    def __neg__(self):
        return Vector([-a for a in self._v])

    def __matmul__(self, o):
        return self.dot(o)

    def __eq__(self, o):
        return isinstance(o, Vector) and o._v == self._v

    def __ne__(self, o):
        return not self.__eq__(o)

    def __len__(self):
        return len(self._v)

    def __iter__(self):
        return iter(self._v)

    def __getitem__(self, i):
        return self._v[i]

    def __setitem__(self, i, a):
        self._v[i] = float(a)

    def __repr__(self):
        return "Vector(%s)" % ", ".join("%.3f" % a for a in self._v)

    def _ax(i):
        def g(self):
            if i >= len(self._v):
                raise AttributeError("axis %d invalid for a %dD vector" % (i, len(self._v)))
            return self._v[i]

        def s(self, a):
            if i >= len(self._v):
                raise AttributeError("axis %d invalid for a %dD vector" % (i, len(self._v)))
            self._v[i] = float(a)
        return property(g, s)

    x, y, z = _ax(0), _ax(1), _ax(2)

    @property
    def length_squared(self):
        return sum(a * a for a in self._v)

    @property
    def length(self):
        return math.sqrt(self.length_squared)

    def normalized(self):
        L = self.length
        return Vector([a / L for a in self._v]) if L > 0 else Vector([0.0] * len(self._v))

    def normalize(self):
        self._v = self.normalized()._v

    def copy(self):
        return Vector(self._v)

    def dot(self, o):
        return sum(a * b for a, b in zip(self._v, self._o(o, "dot")))

    def cross(self, o):
        b = self._o(o, "cross")
        a = self._v
        if len(a) == 2:
            return a[0] * b[1] - a[1] * b[0]
        return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))

    def lerp(self, o, f):
        return Vector([a + (b - a) * f for a, b in zip(self._v, self._o(o, "lerp"))])

    def to_2d(self):
        return Vector(self._v[:2])

    def to_3d(self):
        return Vector((self._v + [0.0, 0.0, 0.0])[:3])


def install_stubs():
    mu, geo = types.ModuleType("mathutils"), types.ModuleType("mathutils.geometry")
    mu.Vector, mu.geometry = Vector, geo
    geo.delaunay_2d_cdt = lambda *a, **k: ([], [], [], [], [], [])
    sys.modules.update({"bpy": types.ModuleType("bpy"), "bmesh": types.ModuleType("bmesh"), "mathutils": mu,
                        "mathutils.geometry": geo})


def load(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip() == "main()":
            lines[i] = "pass"
            break
    ns = {"__name__": "facade_harness", "__file__": os.path.abspath(path)}
    exec(compile("\n".join(lines), path, "exec"), ns)
    return ns


COL = {"brick": (150, 72, 52), "lime": (214, 204, 176), "glass": (92, 112, 126), "frame": (176, 180, 184),
       "bronze": (176, 180, 184), "seawolf": (98, 100, 100), "white": (228, 228, 222), "steel": (58, 60, 62),
       "red": (168, 38, 38), "roof": (140, 140, 140), "plaster": (232, 228, 218), "carpet": (90, 90, 104)}
LEVELS = {"L1": (0.05, 5.70), "L2": (5.95, 11.70), "L3": (11.95, 16.65)}
CEILS = (4.22, 10.02, 15.92)          # bar lay-in ceilings (interior CEIL + 0.02), x -48 .. 64
SLAB_TOPS = ((5.95, 0.25), (11.95, 0.25))


def faces(ns):
    V = ns["Vector"]
    f = {"north": (ns["BAR_NE"], ns["BAR_NW"]), "south": (V(ns["BAR"][0]), ns["E_SOUTH"]),
         "ne": (ns["E_TIP"], ns["BAR_NE"]), "se_sw": (ns["SE_W"], ns["SE_TIP"]), "se_se": (ns["SE_TIP"], ns["E_TIP"]),
         "w_nw": (ns["ENTRY_CORNER"] - ns["U_DIAG"] * ns["ENTRY_BAY"], ns["W_WB"]), "w_sw": (ns["W_WB"], ns["W_SB"]),
         "w_se": (ns["W_SB"], ns["W_E"]), "atrium": (ns["BAR_NW"], ns["ENTRY_CORNER"])}
    return {k: (Vector(a), Vector(b)) for k, (a, b) in f.items()}


def partitions(ns):
    """Interior walls meeting each facade: face -> [(u along the face, level names)]. Mirrors bar_level / se_wing."""
    out = {}
    A = Vector(ns["BAR_NE"])
    w = ns.get("NORTH_CUTS_W") or ([-48.0] + sorted(53.0 - 3.6667 * k for k in range(14, 28) if 53.0 - 3.6667 * k > -45.0))
    e = ns.get("NORTH_CUTS_E") or [1.66, 9.0, 16.33, 23.67, 31.0, 38.33, 45.67, 50.2, 58.5, 64.0]
    walls = ns.get("NORTH_WALLS") or [-48.0, 1.66]
    xs = sorted(set(w[1:-1] + e[1:-1] + list(walls)))
    out["north"] = [(A.x - x, ("L1", "L2", "L3")) for x in xs if x < A.x]
    S = Vector(ns["BAR"][0])
    l12 = ns.get("SOUTH_CUTS_L12") or [-15.0, -8.18, -1.36, 5.45, 8.0, 30.0, 35.25]
    l3 = ns.get("SOUTH_CUTS_L3") or [-15.0, -8.18, -1.36, 5.45, 12.27, 19.09, 25.91, 32.73]
    out["south"] = [(x - S.x, ("L1", "L2")) for x in l12] + [(x - S.x, ("L3",)) for x in l3]
    out["se_sw"] = [(u, ("L1", "L2")) for u in ns.get("SE_CUTS_SW", [7.37, 11.06, 14.75, 18.44, 22.12])]
    out["se_se"] = [(u, ("L1", "L2")) for u in ns.get("SE_CUTS_SE", [14.95, 22.43, 26.17])]
    return out


def run(builder, out_dir, scale):
    install_stubs()
    ns = load(builder)
    mb = ns["MB"]()
    for fn, args in (("build_bar", ()), ("build_atrium", ()), ("build_sw_wing", ()), ("build_wing", (ns["SE_WING"],))):
        ns[fn](mb, *args)
    quads = [(m, q) for m, qs in mb.parts.items() for q in qs]
    os.makedirs(out_dir, exist_ok=True)
    F, P = faces(ns), partitions(ns)
    report = {"builder": os.path.abspath(builder), "quads": len(quads), "windows": len(ns["WINDOWS"]), "faces": {}}
    for name, (A, B) in F.items():
        d = B - A
        L = d.length
        t = d / L
        n = Vector((t.y, -t.x))
        n3, t3 = Vector((n.x, n.y, 0.0)), Vector((t.x, t.y, 0.0))
        A3 = Vector((A.x, A.y, 0.0))
        items = []
        for m, q in quads:
            if len(q) < 3:
                continue
            q3 = [p if len(p) == 3 else Vector((p.x, p.y, 0.0)) for p in q]
            nm = Vector((0.0, 0.0, 0.0))
            for i in range(len(q3)):
                a, b = q3[i], q3[(i + 1) % len(q3)]
                nm = nm + Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            if nm.length < 1e-9 or abs(nm.normalized().dot(n3)) < 0.3:
                continue
            ds = [(p - A3).dot(n3) for p in q3]
            us = [(p - A3).dot(t3) for p in q3]
            dm, um = sum(ds) / len(ds), sum(us) / len(us)
            if not (-3.5 <= dm <= 3.5 and -1.0 <= um <= L + 1.0):
                continue
            items.append((dm, m, [(u, p.z) for u, p in zip(us, q3)]))
        items.sort(key=lambda it: it[0])
        W, H = int((L + 4.0) * scale), int(24.0 * scale)
        img = Image.new("RGB", (W, H), (250, 250, 250))
        dr = ImageDraw.Draw(img)
        X = lambda u: (u + 2.0) * scale
        Y = lambda z: (23.0 - z) * scale
        for dm, m, pts in items:
            dr.polygon([(X(u), Y(z)) for u, z in pts], fill=COL.get(m, (160, 160, 160)), outline=None)
        for z in (5.95, 11.95) if not name.startswith("w_") else (8.25, 11.95):
            dr.line([(X(0), Y(z)), (X(L), Y(z))], fill=(0, 140, 255), width=1)
        for u in range(0, int(L) + 1, 5):
            p = A + t * u
            dr.line([(X(u), Y(0)), (X(u), Y(-0.6))], fill=(0, 0, 0))
            dr.text((X(u) + 2, Y(-0.3)), "%d|%.0f,%.0f" % (u, p.x, p.y), fill=(0, 0, 0))
        for u, lv in P.get(name, []):
            z0, z1 = LEVELS[lv[0]][0], LEVELS[lv[-1]][1]
            dr.line([(X(u), Y(z0)), (X(u), Y(z1))], fill=(255, 0, 0), width=2)
        img.save(os.path.join(out_dir, "elev_%s.png" % name))
        # openings on this face
        ops, bad = [], []
        for (wA, wt, inw, u0, u1, za, zb, kind, ins) in ns["WINDOWS"]:
            wA2, wt2 = Vector((wA.x, wA.y)), Vector((wt.x, wt.y))
            if (wt2 - t).length > 1e-3 or abs((wA2 - A).dot(n)) > 0.6:
                continue
            a, b = sorted(((wA2 + wt2 * u0 - A).dot(t), (wA2 + wt2 * u1 - A).dot(t)))
            if b < -0.5 or a > L + 0.5:
                continue
            ops.append((round(a, 2), round(b, 2), round(za, 2), round(zb, 2), kind))
            for u, lv in P.get(name, []):
                for l in lv:
                    z0, z1 = LEVELS[l]
                    if za < z1 and zb > z0 and a - 0.15 < u < b + 0.15:
                        bad.append("partition u %.2f (%s) hits %s u %.2f-%.2f z %.2f-%.2f" % (u, l, kind, a, b, za, zb))
            if kind == "win" and name in ("north", "south", "ne"):
                xs = [(A + t * a).x, (A + t * b).x]
                if max(xs) > -48.0 and min(xs) < 64.0:
                    for c in CEILS:
                        if c >= za + 0.05 and c <= zb - 0.05:
                            bad.append("ceiling %.2f crosses window u %.2f-%.2f z %.2f-%.2f" % (c, a, b, za, zb))
                for zs, th in SLAB_TOPS:
                    if zs >= za + 0.05 and zs - th <= zb - 0.05 and not (zb - za > 8.0):
                        bad.append("slab %.2f crosses window u %.2f-%.2f z %.2f-%.2f" % (zs, a, b, za, zb))
        report["faces"][name] = {"length": round(L, 2), "openings": len(ops), "conflicts": bad, "ops": sorted(ops)}
        print("%-7s L %6.2f  openings %3d  conflicts %d" % (name, L, len(ops), len(bad)))
        for s in bad[:12]:
            print("    " + s)
    with open(os.path.join(out_dir, "harness_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("builder")
    ap.add_argument("out_dir")
    ap.add_argument("--scale", type=float, default=16.0)
    a = ap.parse_args()
    run(a.builder, a.out_dir, a.scale)
