"""Dry-run a Mechanical Engineering second-pass builder outside Blender, on the drycheck_mocks stand-ins.

    python drycheck_builder.py <assembled builder .py> [--out report.txt]

Runs the module code and the building half of main() (from 'M = mats()' on; the first-pass interior bookkeeping
before it needs the real asset) and reports: exceptions with tracebacks, material keys missing from mats(),
malformed polygons (non-3D points, NaN, below grade, zero area), partition doors / storefronts / interior windows
that no pwall() call on their wall line builds, interior windows overlapping other openings, interior faces standing
in front of the 1929 NE facade glass, shader socket names unknown to Blender 4.x/5.x, duplicate or over-long ID
names, and the overall bounds against r03. A clean report is not proof that Blender builds the asset: the real
build and the reopen check in a new process still decide.
"""
import inspect
import math
import os
import sys
import textwrap
import time
import traceback
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import drycheck_mocks as DM  # noqa: E402

R03_BOUNDS = ((-55.176, 62.785), (-33.895, 58.6), (0.0, 23.3))
NE_GLASS_U = (47.6, 48.4)      # 1929 NE facade glass line (inner wall face u 47.75, wall 0.35)
NE_BLOCK_U = (47.2, 47.78)     # interior faces standing just inside that wall
ROWS_1929 = {"G": (1.9, 4.6), "F1": (5.4, 8.1), "F2": (8.9, 11.3)}
OPAQUE = {"glass_dark", "glassblock"}   # opaque 'glass' materials: nothing behind them is visible
LINES = []
P = defaultdict(list)          # problem kind -> messages
INFO = defaultdict(list)


def out(*a):
    s = " ".join(str(x) for x in a)
    LINES.append(s)
    print(s, flush=True)


def merge(iv, gap=0.15):
    res = []
    for a, b in sorted(iv):
        if res and a <= res[-1][1] + gap:
            res[-1][1] = max(res[-1][1], b)
        else:
            res.append([a, b])
    return [(round(a, 3), round(b, 3)) for a, b in res]


class Probe:
    def __init__(self, ns):
        o, u, v = ns["O2"], ns["U2"], ns["V2"]
        self.o, self.u, self.v = (o.x, o.y), (u.x, u.y), (v.x, v.y)
        self.lo, self.hi = [1e9] * 3, [-1e9] * 3
        self.npoly, self.degen, self.objs = Counter(), Counter(), Counter()
        self.panes, self.glass, self.walls = [], [], defaultdict(list)
        self.gl = []   # exterior glass panes as (name, mat, u0, u1, v0, v1, z0, z1) for --near

    def to_uv(self, x, y):
        dx, dy = x - self.o[0], y - self.o[1]
        return dx * self.u[0] + dy * self.u[1], dx * self.v[0] + dy * self.v[1]

    def poly(self, name, mat, q):
        pts = [tuple(p) for p in q]
        if any(len(p) != 3 for p in pts):
            P["non-3D point (face silently dropped by MB.build)"].append("%s %s %s" % (name, mat, pts[:2]))
            return
        if any(math.isnan(c) or math.isinf(c) for p in pts for c in p):
            P["NaN/inf coordinate"].append("%s %s" % (name, mat))
            return
        nx = ny = nz = 0.0
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            nx += a[1] * b[2] - a[2] * b[1]
            ny += a[2] * b[0] - a[0] * b[2]
            nz += a[0] * b[1] - a[1] * b[0]
        if nx * nx + ny * ny + nz * nz < 1e-18:
            self.degen[name] += 1
            return
        self.npoly[name] += 1
        for p in pts:
            for k in range(3):
                self.lo[k], self.hi[k] = min(self.lo[k], p[k]), max(self.hi[k], p[k])
        zmin = min(p[2] for p in pts)
        if zmin < -1e-4:
            P["below grade (z < 0)"].append("%s %s zmin %.3f" % (name, mat, zmin))
        hl = math.hypot(nx, ny)
        if abs(nz) > 0.05 * math.sqrt(nx * nx + ny * ny + nz * nz):
            return                                       # only vertical faces matter below
        hx, hy = nx / hl, ny / hl
        ang = math.degrees(math.atan2(hy, hx))
        if not 0.0 <= ang < 180.0:                       # canonical normal: angle in [0, 180)
            hx, hy, ang = -hx, -hy, ang % 180.0
        ss, zs = [p[1] * hx - p[0] * hy for p in pts], [p[2] for p in pts]
        ext = "Interior" not in name
        rec = (ang, pts[0][0] * hx + pts[0][1] * hy, min(ss), max(ss), min(zs), max(zs), mat, name)
        if ext and "glass" in mat and mat not in OPAQUE and rec[3] - rec[2] >= 0.2 and rec[5] - rec[4] >= 0.2:
            self.glass.append(rec)
            uvs = [self.to_uv(p[0], p[1]) for p in pts]
            us, vs = [a for a, _ in uvs], [b for _, b in uvs]
            self.gl.append((name, mat, min(us), max(us), min(vs), max(vs), rec[4], rec[5]))
            if max(us) - min(us) < 0.03 and NE_GLASS_U[0] <= sum(us) / len(us) <= NE_GLASS_U[1]:
                self.panes.append((min(vs), max(vs), rec[4], rec[5]))
        elif not ext and "glass" not in mat and rec[3] - rec[2] >= 0.02 and rec[5] - rec[4] >= 0.02:
            self.walls[(int(round(ang)) % 180, int(math.floor(rec[1] / 0.5)))].append(rec)

    def behind_glass(self, depth=0.6, lap=0.05):
        """Interior faces parallel to an exterior glass pane, within 'depth' of its plane, overlapping it."""
        hits = defaultdict(list)
        for g in self.glass:
            ka, kd = int(round(g[0])) % 180, int(math.floor(g[1] / 0.5))
            for da in (-1, 0, 1):
                for dd in range(-2, 3):
                    for w in self.walls.get(((ka + da) % 180, kd + dd), ()):
                        if abs(w[1] - g[1]) > depth or min(abs(w[0] - g[0]), 180 - abs(w[0] - g[0])) > 1.5:
                            continue
                        ov, oz = min(w[3], g[3]) - max(w[2], g[2]), min(w[5], g[5]) - max(w[4], g[4])
                        if ov > lap and oz > lap:
                            hits[(w[7], w[6])].append((ov * oz, w, g))
        return hits

    def text(self, loc):
        for k in range(3):
            self.lo[k], self.hi[k] = min(self.lo[k], loc[k]), max(self.hi[k], loc[k])


def instrument(ns, probe, M_missing):
    MB = ns["MB"]
    orig_build = MB.build

    def build(self, name, M, parent):
        for mat, polys in self.parts.items():
            if mat not in M:
                M[mat] = DM.Material("DRYCHECK_missing_%s" % mat)
            if M[mat].name.startswith("DRYCHECK_missing_"):
                M_missing.append("%s: %r (%d polys)" % (name, mat, len(polys)))
            for q in polys:
                probe.poly(name, mat, q)
        objs = orig_build(self, name, M, parent)
        probe.objs[name] = len(objs)
        return objs

    MB.build = build
    orig_pwall = ns["pwall"]
    sig = inspect.signature(orig_pwall)
    req, kept = defaultdict(set), defaultdict(set)

    def pwall(*a, **k):
        ba = sig.bind(*a, **k)
        ba.apply_defaults()
        g = dict(ba.arguments)
        for nm in ("holes", "doors", "fronts", "wins"):   # older builders (r03) lack fronts / wins
            g.setdefault(nm, ())
        g.setdefault("dw", 1.0)
        a0, b0, a1, b1, z0, dw = g["a0"], g["b0"], g["a1"], g["b1"], g["z0"], g["dw"]
        along_a = abs(a1 - a0) >= abs(b1 - b0)
        s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
        c = (b0 + b1) / 2 if along_a else (a0 + a1) / 2
        key = (id(g["F"]), along_a, round(c, 2), round(z0, 2))
        H = [(max(s0, h0), min(s1, h1)) for h0, h1, za, zb in g["holes"] if h1 > s0 + 0.01 and h0 < s1 - 0.01]
        D = [d for d in g["doors"] if s0 + 0.05 <= d - dw / 2 and d + dw / 2 <= s1 - 0.05 and
             not any(h0 - 0.1 < d + dw / 2 and d - dw / 2 < h1 + 0.1 for h0, h1 in H)]
        SF = [(f0, f1) for f0, f1 in g["fronts"] if s0 + 0.05 <= f0 and f1 <= s1 - 0.05 and f1 - f0 > 0.6 and
              not any(f0 - 0.1 < d + dw / 2 and d - dw / 2 < f1 + 0.1 for d in D) and
              not any(h0 - 0.1 < f1 and f0 < h1 + 0.1 for h0, h1 in H)]
        W = [(w[0], w[1]) for w in g["wins"] if s0 + 0.05 <= w[0] and w[1] <= s1 - 0.05]
        for kind, asked, built in (("door", [round(d, 3) for d in g["doors"]], [round(d, 3) for d in D]),
                                   ("front", [tuple(round(x, 3) for x in f) for f in g["fronts"]],
                                    [tuple(round(x, 3) for x in f) for f in SF]),
                                   ("window", [tuple(round(x, 3) for x in w[:2]) for w in g["wins"]],
                                    [tuple(round(x, 3) for x in w) for w in W])):
            req[key + (kind,)].update(asked)
            kept[key + (kind,)].update(built)
        tag = "pwall a(%.3f..%.3f) b(%.3f..%.3f) z0 %.2f" % (min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), z0)
        opens = [(d - dw / 2, d + dw / 2, "door %.2f" % d) for d in D] + [(f0, f1, "front") for f0, f1 in SF] + \
                [(h0, h1, "hole") for h0, h1 in H]
        for w0, w1 in W:
            for o0, o1, what in opens:
                if w0 < o1 + 0.05 and o0 < w1 + 0.05:
                    P["pwall interior window overlaps/abuts another opening"].append(
                        "%s window %.2f-%.2f vs %s %.2f-%.2f" % (tag, w0, w1, what, o0, o1))
        INFO["pwall calls"].append(1)
        return orig_pwall(*a, **k)

    ns["pwall"] = pwall
    return req, kept


def main():
    args = sys.argv[1:]
    path = os.path.abspath(args[0])
    rep = os.path.abspath(args[args.index("--out") + 1]) if "--out" in args else None
    t0 = time.time()
    bpy = DM.install(os.path.join(os.path.dirname(path), "mechanical_engineering.blend"))

    def to_mesh(self, me):          # keep only counts: the dry run never reads mesh vertices back
        me.vertices, me.n_faces = [], len(self.faces)
    DM.BMesh.to_mesh = to_mesh
    coll = bpy.data.collections.new("Asset_mechanical_engineering")
    root = bpy.data.objects.new("AssetRoot_mechanical_engineering", None)
    coll.objects.link(root)
    sub = bpy.data.collections.new("ME_FirstPass_Interior_Superseded_r03")
    coll.children.link(sub)
    src = open(path, encoding="utf-8").read().split("\n")
    body = ["" if (l.rstrip() == "main()" or l.startswith("bpy.ops.wm.save_as_mainfile")) else l for l in src]
    ns = {"__name__": "__drycheck__", "__file__": path}
    out("DRYCHECK builder", path, "(%d lines, %d bytes)" % (len(src), os.path.getsize(path)))
    ok = True
    try:
        exec(compile("\n".join(body), path, "exec"), ns)
    except Exception:
        out("EXCEPTION in module code:\n" + traceback.format_exc())
        ok = False
    M_missing = []
    if ok:
        probe = Probe(ns)
        req, kept = instrument(ns, probe, M_missing)
        i0 = next(i for i, l in enumerate(src) if l.startswith("def main():"))
        i1 = next(i for i in range(i0, len(src)) if src[i].strip() == "M = mats()")
        i2 = next((i for i in range(i1 + 1, len(src)) if src[i].strip() and not src[i][0].isspace()), len(src))
        code = "\n" * i1 + textwrap.dedent("\n".join(src[i1:i2]))
        ns.update(coll=coll, root=root, sub=sub)
        try:
            exec(compile(code, path, "exec"), ns)
        except Exception:
            out("EXCEPTION in main() building half:\n" + traceback.format_exc())
            ok = False
        M = ns.get("M", {})
        for t in ns.get("TEXTS", []):
            if t[5] not in M:
                P["TEXTS material key missing (falls back to 'letter')"].append("%s %r" % (t[0], t[5]))
            if len(t[3]) != 3:
                P["TEXTS location not 3D"].append(t[0])
            else:
                probe.text(t[3])
        for k in sorted(req, key=str):
            lost = req[k] - kept[k]
            if lost:
                P["pwall %s requested on a wall line but built by no call there" % k[-1]].append(
                    "line %s=%.2f z0 %.2f: %s" % ("b" if k[1] else "a", k[2], k[3], sorted(lost)))
        out("\n== builds (objects / polys / zero-area polys skipped)")
        for nm in probe.objs:
            out("  %-48s %4d %7d %5d" % (nm, probe.objs[nm], probe.npoly[nm], probe.degen[nm]))
        out("  total objects in %s: %d (meshes %d, texts %d); pwall calls %d" % (
            coll.name, len(coll.all_objects), sum(1 for o in coll.all_objects if o.type == "MESH"),
            sum(1 for o in coll.all_objects if o.type == "FONT"), len(INFO["pwall calls"])))
        out("\n== bounds (meshes + text origins) vs r03")
        for k, ax in enumerate("xyz"):
            out("  %s [%.3f, %.3f]   r03 [%.3f, %.3f]" % (ax, probe.lo[k], probe.hi[k], *R03_BOUNDS[k]))
        out("\n== 1929 NE facade: glass panes (u %.2f-%.2f) per row, merged v-intervals" % NE_GLASS_U)
        for row, (za, zb) in ROWS_1929.items():
            iv = [(p[0], p[1]) for p in probe.panes if p[2] < zb - 0.05 and p[3] > za + 0.05]
            out("  %s z %.1f-%.1f: %d panes -> %s" % (row, za, zb, len(iv), merge(iv)))
        hits = probe.behind_glass()
        out("\n== interior faces within 0.6 m behind exterior glass (%d panes, %d interior vertical faces)" % (
            len(probe.glass), sum(len(v) for v in probe.walls.values())))
        for (nm, mat), hs in sorted(hits.items(), key=lambda kv: -sum(h[0] for h in kv[1])):
            hs.sort(key=lambda h: -h[0])
            ex = []
            for _, w, g in hs[:3]:
                a = math.radians(w[0])
                sm = (w[2] + w[3]) / 2
                u, v = probe.to_uv(w[1] * math.cos(a) - sm * math.sin(a), w[1] * math.sin(a) + sm * math.cos(a))
                ex.append("face at bar uv (%.2f, %.2f) s %.2f-%.2f z %.2f-%.2f (%.2f m behind) vs %s %s s %.2f-%.2f "
                          "z %.2f-%.2f" % (u, v, w[2], w[3], w[4], w[5], abs(w[1] - g[1]), g[7].replace("ME_SP_", ""),
                                         g[6], g[2], g[3], g[4], g[5]))
            P["interior face right behind exterior glass"].append("%s %s: %d overlaps, %.1f m2; e.g. %s" % (
                nm.replace("ME_SP_", ""), mat, len(hs), sum(h[0] for h in hs), " | ".join(ex)))
        for i, a in enumerate(args):   # --near u,v,r: list the exterior glass panes around a bar-uv point
            if a == "--near" and i + 1 < len(args):
                qu, qv, qr = (float(x) for x in args[i + 1].split(","))
                out("\n== exterior glass within %.1f m of bar uv (%.2f, %.2f): u0-u1 / v0-v1 / z0-z1" % (qr, qu, qv))
                for g in sorted(probe.gl, key=lambda g: (g[6], g[2], g[4])):
                    cu, cv = (g[2] + g[3]) / 2, (g[4] + g[5]) / 2
                    if math.hypot(cu - qu, cv - qv) <= qr:
                        out("  %-24s %-10s u %7.3f-%7.3f  v %7.3f-%7.3f  z %6.2f-%6.2f" % (
                            g[0].replace("ME_SP_", ""), g[1], *g[2:]))
    for m in M_missing:
        P["material key missing from mats() (KeyError in Blender)"].append(m)
    out("\n== problems")
    if not P:
        out("  none")
    for kind, msgs in P.items():
        out("  [%s] %d" % (kind, len(msgs)))
        for m in msgs[:12]:
            out("     " + m)
    out("\n== mock warnings (unique)")
    cnt = Counter(DM.WARN)
    if not cnt:
        out("  none")
    for (kind, msg), n in sorted(cnt.items()):
        out("  [%s] x%d %s" % (kind, n, msg))
    out("\nDRYCHECK %s in %.1fs" % ("OK" if ok and not P else "PROBLEMS" if ok else "FAILED", time.time() - t0))
    if rep:
        with open(rep, "w", encoding="utf-8") as f:
            f.write("\n".join(LINES) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
