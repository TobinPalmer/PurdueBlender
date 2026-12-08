# Lawson Hall second pass, part 3: Commons curtain wall, rooftop block/overrun/rods, west porch, SW and north
# vestibules, north landing, south ramp, sconces, site; plus the protrusion/opening audit of kept interior objects.
# Faces are emitted wound inward (L.opoly / prism / sweep conventions); L.flush flips them.
import math
from mathutils import Vector
import build_lawson_hall_p1_walls as P1
L = None   # set by the main builder

def lft(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy) or 1.0
    return (-dy / n, dx / n)

def offset(path, d, closed=False):
    """Mitred offset of a polyline by d to the LEFT of travel (outward on the clockwise ring)."""
    n = len(path); out = []
    for i in range(n):
        if closed or 0 < i < n - 1:
            a = path[(i - 1) % n]; b = path[i]; c = path[(i + 1) % n]
            l1 = lft(a, b); l2 = lft(b, c); m = (l1[0] + l2[0], l1[1] + l2[1]); k = math.hypot(*m) or 1.0
            m = (m[0] / k, m[1] / k); s = 1.0 / max(0.3, m[0] * l1[0] + m[1] * l1[1])
        else:
            m = lft(path[0], path[1]) if i == 0 else lft(path[-2], path[-1]); s = 1.0
        out.append((path[i][0] + m[0] * d * s, path[i][1] + m[1] * d * s))
    return out

def resample(path, n):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    tot = sum(seg); out = [tuple(path[0])]
    for k in range(1, n):
        s = tot * k / n; i = 0
        while i < len(seg) - 1 and s > seg[i]:
            s -= seg[i]; i += 1
        f = s / seg[i]; a, b = path[i], path[i + 1]
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    out.append(tuple(path[-1]))
    return out

def beam(acc, p0, p1, r=0.025):
    """Square-section bar between two 3D points (rails, posts, rods)."""
    a = Vector(p0); b = Vector(p1); d = b - a
    if d.length < 1e-6:
        return
    t = d.normalized(); up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    u = t.cross(up).normalized() * r; v = t.cross(u).normalized() * r
    cs = [-u - v, u - v, u + v, -u + v]
    A = [a + c for c in cs]; B = [b + c for c in cs]; mid = (a + b) / 2
    for i in range(4):
        q = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]
        c = (q[0] + q[1] + q[2] + q[3]) / 4
        L.opoly(acc, [tuple(x) for x in q], tuple(c - mid))
    L.opoly(acc, [tuple(x) for x in A], tuple(-t)); L.opoly(acc, [tuple(x) for x in B], tuple(t))

def rail(pts, h=0.95, step=1.4, r=0.022, key="metal"):
    """Guard/hand rail over a 3D walking-surface polyline: top rail, mid rail and posts."""
    acc = L.A(key)
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        beam(acc, (p[0], p[1], p[2] + h), (q[0], q[1], q[2] + h), r)
        beam(acc, (p[0], p[1], p[2] + h * 0.5), (q[0], q[1], q[2] + h * 0.5), r * 0.6)
        n = max(1, round(math.dist(p[:2], q[:2]) / step))
        for k in range(n + (1 if i == len(pts) - 2 else 0)):
            f = k / n; x = [p[j] + (q[j] - p[j]) * f for j in range(3)]
            beam(acc, (x[0], x[1], x[2]), (x[0], x[1], x[2] + h), r)

def quad_up(key, x0, x1, y0, y1, z):
    L.opoly(L.A(key), [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1))

def quad_down(key, x0, x1, y0, y1, z):
    L.opoly(L.A(key), [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, -1))

def box(key, x0, x1, y0, y1, z0, z1):
    L.wbox(L.A(key), x0, x1, y0, y1, z0, z1)

def rect(x0, x1, y0, y1):
    return L.cw([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

# ------------------------------------------------------------------ Commons curtain wall (GIS 12..40)
def commons(REP):
    # r02: full-height glass on a 0.2 m curb, 10 bays, thin silver cap 15.45-15.63, no brick parapet, no spandrels.
    # r03: 6 glass rows / 5 transoms at 2.40, 4.70 (flush with the belt-course top), 7.50, 10.10, 12.75
    # (facade_schedule.md Commons rows, R; review_r01 windows item 4: 10 bays x 6 rows).
    R = P1.RING; src = R[12:41]; path = resample(src, 10)
    ZR = [0.2, 2.40, 4.70, 7.50, 10.10, 12.75, 15.45]
    g = offset(path, 0.04)
    for i in range(len(path) - 1):
        o = lft(path[i], path[i + 1]); out = (o[0], o[1], 0.0)
        for j in range(len(ZR) - 1):
            za, zb = ZR[j], ZR[j + 1]
            L.opoly(L.A("cwglass"), [(g[i][0], g[i][1], za), (g[i + 1][0], g[i + 1][1], za),
                                     (g[i + 1][0], g[i + 1][1], zb), (g[i][0], g[i][1], zb)], out)
    mc = offset(path, 0.05)
    for i in range(len(path)):
        a = path[max(i - 1, 0)]; b = path[min(i + 1, len(path) - 1)]
        t = (b[0] - a[0], b[1] - a[1]); k = math.hypot(*t); t = (t[0] / k, t[1] / k); nn = (-t[1], t[0])
        L.obox(L.A("mullion"), mc[i], (t[0] * 0.04, t[1] * 0.04), (nn[0] * 0.11, nn[1] * 0.11), 0, 0.2, 15.45)
    tc = offset(path, 0.04)
    for i in range(len(path) - 1):
        p, q = tc[i], tc[i + 1]; c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        t = (q[0] - p[0], q[1] - p[1]); k = math.hypot(*t); t = (t[0] / k, t[1] / k); nn = (-t[1], t[0])
        h = k / 2 - 0.04
        for z in ZR:
            z0 = min(max(0.2, z - 0.04), 15.45 - 0.08)
            L.obox(L.A("mullion"), c, (t[0] * h, t[1] * h), (nn[0] * 0.08, nn[1] * 0.08), 0, z0, z0 + 0.08)
    L.sweep_profile(L.A("concrete"), src, [(0.10, 0.0), (0.10, 0.2), (-0.40, 0.2), (-0.40, 0.0)])          # low curb
    L.sweep_profile(L.A("dark"), src, [(-0.30, 0.2), (-0.30, 0.9), (-0.45, 0.9), (-0.45, 0.2)])            # floor edge
    L.sweep_profile(L.A("frame"), src, [(0.12, 15.45), (0.12, 15.63), (-0.42, 15.63), (-0.42, 15.45)])     # silver cap
    REP["notes"].append("commons curtain wall: 10 bays, rows %s, silver cap 15.45-15.63, no parapet" % ZR)

def cyl(key, cx, cy, r, z0, z1, n=16):
    acc = L.A(key); P = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]; m = math.pi * (2 * k + 1) / n
        L.opoly(acc, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], (math.cos(m), math.sin(m), 0.0))
    L.opoly(acc, [(p[0], p[1], z1) for p in P], (0, 0, 1))

# ------------------------------------------------------------------ rooftop
def rooftop(REP):
    # r02: penthouse x -11.5..2.5 with the L-leg to x -15.2 (facade_schedule.md roof), precast to 18.25, light cap
    # 18.25-18.62, charcoal membrane, 2 louver panels on the upper south wall (positions E), 2 white flues.
    blk = L.cw([(-11.5, 27.5), (2.5, 27.5), (2.5, -30.5), (-15.2, -30.5), (-15.2, -19.4), (-11.5, -19.4)])
    L.prism(L.A("precast"), blk, 15.08, 18.25, top=False, bottom=False)
    cap = L.cw(offset(blk, 0.15, closed=True))
    L.prism(L.A("coping"), cap, 18.25, 18.62)
    L.prism(L.A("roof"), L.cw(offset(blk, -0.25, closed=True)), 18.62, 18.63, side=False, bottom=False)
    for x0, x1 in ((-10.4, -7.4), (-5.3, -2.3)):
        box("louver", x0, x1, -30.56, -30.46, 16.7, 17.9)
    for y in (-26.5, -28.0):
        cyl("coping", -12.5, y, 0.3, 18.6, 19.0)
    # r03 north overrun: precast walls to 17.85, light coping rim 17.85-18.0, charcoal membrane top (3-inch ortho shows
    # a dark top with a white outline; r02 had a solid precast top).
    ox0, ox1, oy0, oy1, w = -7.5, -1.5, 27.5, 32.0, 0.25
    L.prism(L.A("precast"), rect(ox0, ox1, oy0, oy1), 15.08, 17.85, top=False, bottom=False)
    for a0, a1, b0, b1 in ((ox0 - 0.06, ox1 + 0.06, oy0 - 0.06, oy0 + w), (ox0 - 0.06, ox1 + 0.06, oy1 - w, oy1 + 0.06),
                           (ox0 - 0.06, ox0 + w, oy0 + w, oy1 - w), (ox1 - w, ox1 + 0.06, oy0 + w, oy1 - w)):
        box("coping", a0, a1, b0, b1, 17.85, 18.0)
    box("roof", ox0 + w, ox1 - w, oy0 + w, oy1 - w, 17.80, 17.93)
    crickets(REP)
    acc = L.A("metal")
    R = P1.RING; T1, T2, T3, T4 = P1.T1, P1.T2, P1.T3, P1.T4
    per = R[0:6] + R[8:43] + [T1, T2, T3, T4, R[51], R[52]]
    s_acc = 0.0; nxt = 2.0
    for i in range(len(per)):
        a = per[i]; b = per[(i + 1) % len(per)]; seg = math.dist(a, b)
        if seg < 1e-6:
            continue
        inw = ((b[1] - a[1]) / seg, -(b[0] - a[0]) / seg)
        while nxt <= s_acc + seg:
            f = (nxt - s_acc) / seg; x = a[0] + (b[0] - a[0]) * f + inw[0] * 0.2; y = a[1] + (b[1] - a[1]) * f + inw[1] * 0.2
            beam(acc, (x, y, 15.80), (x, y, 16.50), 0.012); nxt += 8.0
        s_acc += seg
    for c in blk:
        beam(acc, (c[0], c[1], 18.60), (c[0], c[1], 19.25), 0.012)
    REP["notes"].append("rooftop block 15.08-18.62, overrun, lightning rods")

def crickets(REP):
    # r03: 4 diamond drainage crickets on the east half of the 15.08 deck plus 1 smaller E-W diamond on the south bay
    # (facade_schedule.md roof at research commit 6886cedd, R: east x ~3.5..14.2, Y ~-18..+38; south Y ~-36,
    # x ~-12..+2; 4 IGIO epochs). Positions and sizes are my reading of indiana_gio_2023_ortho_3in.jpg at ~0.098 m/px
    # anchored on the north parapet py 125 = y 40.6 and the east parapet px 760 = x 14.9 (label P/E); the third east
    # cricket (Y ~1) is placed from R between the drain at py ~465 and the V at py ~620. Low membrane pyramids (0.14 m)
    # with light edge lines.
    D = ((8.0, 28.9, 3.4, 5.6), (7.6, 14.7, 3.4, 8.5), (7.3, 1.0, 3.3, 4.8), (7.1, -10.0, 3.2, 5.0),
         (-5.0, -35.8, 6.5, 2.6))
    z0, h = 15.08, 0.14; rf = L.A("roof"); ln = L.A("concrete")
    for cx, cy, hx, hy in D:
        V = [(cx, cy + hy), (cx + hx, cy), (cx, cy - hy), (cx - hx, cy)]; ap = (cx, cy, z0 + h)
        for i in range(4):
            a, b = V[i], V[(i + 1) % 4]; m = ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy)
            L.opoly(rf, [(a[0], a[1], z0 + 0.003), (b[0], b[1], z0 + 0.003), ap], (m[0], m[1], 1.0))
            dx, dy = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2; k = math.hypot(dx, dy)
            L.obox(ln, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (dx, dy), (-dy / k * 0.06, dx / k * 0.06), 0, z0, z0 + 0.012)
    REP["notes"].append("roof crickets r03: %s" % (D,))

# ------------------------------------------------------------------ entrances outside the ring
def steps_x(x_edge, sgn, y0, y1, n=4, rise=0.18, run=0.3, key="concrete"):
    """Treads descending away from a platform edge at x_edge (sgn -1 = westward)."""
    for k in range(1, n + 1):
        xa = x_edge + sgn * run * (k - 1); xb = x_edge + sgn * run * k
        box(key, min(xa, xb), max(xa, xb), y0, y1, 0.0, 0.9 - rise * k)

def steps_y(y_edge, sgn, x0, x1, n=4, rise=0.18, run=0.3, key="concrete"):
    for k in range(1, n + 1):
        ya = y_edge + sgn * run * (k - 1); yb = y_edge + sgn * run * k
        box(key, x0, x1, min(ya, yb), max(ya, yb), 0.0, 0.9 - rise * k)

def west_porch():
    L.prism(L.A("concrete"), rect(-18.0, -13.1, 2.5, 8.0), 0.0, 0.9, bottom=False)
    steps_x(-18.0, -1, 3.1, 7.4)
    box("brick", -18.0, -17.45, 2.5, 3.05, 0.9, 4.9); box("brick", -18.0, -17.45, 7.45, 8.0, 0.9, 4.9)
    L.prism(L.A("precast"), rect(-18.2, -13.1, 2.3, 8.2), 4.9, 5.45)                 # fascia to the 5.45 coping (LiDAR)
    L.prism(L.A("roof"), rect(-18.0, -13.1, 2.5, 8.0), 5.45, 5.46, side=False, bottom=False)
    quad_down("light", -15.9, -15.5, 5.0, 5.4, 4.89)
    rail([(-18.0, 3.15, 0.9), (-19.2, 3.15, 0.18)], h=0.9); rail([(-18.0, 7.35, 0.9), (-19.2, 7.35, 0.18)], h=0.9)

def sw_vestibule():
    x0, x1, y0, y1 = -17.1, -15.3, -33.6, -26.2
    L.prism(L.A("concrete"), rect(x0, x1, y0, y1), 0.0, 0.9, bottom=False)
    box("brick", x0, x1, y0, y0 + 0.3, 0.9, 4.0); box("brick", x0, x1, y1 - 0.3, y1, 0.9, 4.0)
    L.prism(L.A("stone"), rect(x0 - 0.2, x1, y0 - 0.2, y1 + 0.2), 4.0, 4.46)           # cast-stone fascia, roof 4.46
    L.prism(L.A("roof"), rect(x0, x1, y0, y1), 4.46, 4.47, side=False, bottom=False)
    Fv = L.Frame((x0, y0 + 0.3), (x0, y1 - 0.3)); u = lambda Y: Y - (y0 + 0.3)
    for a, b, cols in ((y0 + 0.3, -31.6, 1), (-31.6, -30.0, 2), (-30.0, -29.6, 1), (-29.6, -28.0, 2), (-28.0, y1 - 0.3, 1)):
        L.window(Fv, u(a), u(b), 0.9, 4.0, cols=cols, transoms=(3.2,), sill=False, depth=0.05)
    steps_x(x0, -1, -32.0, -27.6)
    quad_down("light", -16.4, -16.0, -29.9, -29.7, 3.99)

def north_vestibule():
    x0, x1, y0, y1 = 4.6, 7.8, 40.35, 42.1
    L.prism(L.A("concrete"), rect(x0, x1, y0, y1), 0.0, 0.9, bottom=False)
    box("brick", x0, x0 + 0.3, y0, y1, 0.9, 4.25); box("brick", x1 - 0.3, x1, y0, y1, 0.9, 4.25)
    L.prism(L.A("stone"), rect(x0 - 0.1, x1 + 0.1, y0, y1 + 0.15), 4.25, 4.51)          # cast-stone fascia, roof 4.51
    L.prism(L.A("roof"), rect(x0, x1, y0, y1), 4.51, 4.52, side=False, bottom=False)
    Fv = L.Frame((x0 + 0.3, y1), (x1 - 0.3, y1))
    for a, b, cols in ((0.0, 0.4, 1), (0.4, 2.2, 2), (2.2, 2.6, 1)):
        L.window(Fv, a, b, 0.9, 4.25, cols=cols, transoms=(3.3,), sill=False, depth=0.05)
    steps_y(y1, 1, 5.0, 7.4)
    rail([(5.05, 42.1, 0.9), (5.05, 43.3, 0.18)], h=0.9); rail([(7.35, 42.1, 0.9), (7.35, 43.3, 0.18)], h=0.9)

def north_landing():
    # r02: the GIS bump x -3.0..0.96 is a flush, concrete-curbed areaway grate at z 0-0.08 (facade_schedule.md N,
    # LiDAR returns -0.08..+0.11); the r01 raised landing, rails, steps and exit door are removed.
    box("concrete", -3.008, 0.960, 40.6, 42.27, 0.0, 0.08)
    quad_up("dark", -2.85, 0.80, 40.72, 42.12, 0.081)
    acc = L.A("grate")
    for k in range(18):
        x = -2.85 + 3.65 * (k + 1) / 19
        beam(acc, (x, 40.72, 0.086), (x, 42.12, 0.086), 0.012)
    for y in (41.2, 41.65):
        beam(acc, (-2.85, y, 0.088), (0.80, y, 0.088), 0.012)

def south_ramp(ctx):
    a = L.A("concrete"); xa, xb, yo, yi = -8.0, 4.99, -44.0, -42.45
    L.opoly(a, [(xa, yo, 0.0), (xb, yo, 0.9), (xb, yi, 0.9), (xa, yi, 0.0)], (0, 0, 1))
    L.opoly(a, [(xa, yo, 0.0), (xb, yo, 0.0), (xb, yo, 0.9)], (0, -1, 0))
    L.opoly(a, [(xb, yo, 0.0), (xb, yi, 0.0), (xb, yi, 0.9), (xb, yo, 0.9)], (1, 0, 0))
    rail([(xa, yo + 0.08, 0.0), (xb, yo + 0.08, 0.9)], h=0.95)
    rail([(xa, yi - 0.20, 0.0), (xb, yi - 0.20, 0.9)], h=0.95)           # r02: double rails on both sides
    Fs = ctx["Fs"]
    for X in (2.8, -5.6, -12.8):                                          # hooded sconces, z ~5.05 (facade_schedule.md S)
        u = Fs.u_of_x(X)
        L.fbox(L.A("metal"), Fs, u - 0.12, u + 0.12, 4.95, 5.25, -0.22, 0.0)
        L.fbox(L.A("lantern"), Fs, u - 0.08, u + 0.08, 4.92, 4.95, -0.18, -0.04)

def site(REP):
    quad_up("concrete", -17.6, 19.0, -44.6, 44.3, 0.0)
    quad_up("concrete", -17.6, 19.0, 44.3, 52.0, 0.0)            # north entrance plaza
    quad_up("concrete", -26.0, -17.6, -44.6, 52.0, 0.0)          # west service drive (x < -18)
    quad_up("grass", -17.6, 2.0, -52.0, -44.6, 0.0)              # south turf lawn between the ramp and the Third St walk
    quad_up("concrete", -26.0, 22.0, -55.0, -52.0, 0.0)          # Third St walk
    quad_up("grass", 19.0, 22.0, -52.0, 52.0, 0.0)               # east turf parkway strip
    c = P1.se(5.98, -3.204); th = math.atan2(P1.SE_N[1], P1.SE_N[0]); ph = 1.0897; rp = 18.0
    # r03: the r02 fan (r 10 from the canopy centre, 3.2 m inside the SE line) showed only as a thin rim beyond the
    # steps; the 3-inch ortho shows the paving reaching the Third/University corner (~24 m, P). Radius 18, clipped to
    # the site (x 2..19, y >= -52), grey bands every 3 m and 6 radials (pattern E).
    CL = ((0, 2.0, True), (0, 19.0, False), (1, -52.0, True))
    def put(acc, q):
        q = clip(q, CL)
        if len(q) >= 3:
            L.opoly(acc, q, (0, 0, 1))
    put(L.A("pavers"), [(c[0], c[1], 0.01)] + [(c[0] + rp * math.cos(th - ph + 2 * ph * k / 96),
                                                c[1] + rp * math.sin(th - ph + 2 * ph * k / 96), 0.01) for k in range(97)])
    band = L.A("concrete")                                        # grey concentric / radial bands on a ~3 m grid
    for r0 in (3.0, 6.0, 9.0, 12.0, 15.0):
        for k in range(96):
            a0 = th - ph + 2 * ph * k / 96; a1 = th - ph + 2 * ph * (k + 1) / 96
            put(band, [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0.015) for r, a in ((r0, a0), (r0, a1), (r0 + 0.3, a1), (r0 + 0.3, a0))])
    for j in range(1, 7):
        a = th - ph + 2 * ph * j / 7; d = (math.cos(a), math.sin(a)); pp = (-d[1] * 0.15, d[0] * 0.15)
        put(band, [(c[0] + d[0] * r + s * pp[0], c[1] + d[1] * r + s * pp[1], 0.016) for r, s in ((1.0, -1), (rp, -1), (rp, 1), (1.0, 1))])
    REP["notes"].append("site r03: concrete apron/plaza/drive, south lawn, east parkway, SE paver fan r=%.1f clipped to the site, grey bands" % rp)

def clip(pts, tests):
    """Sutherland-Hodgman clip of a convex polygon by axis half-planes (axis, value, keep_greater)."""
    for ax, v, ge in tests:
        out = []; n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ia = a[ax] >= v if ge else a[ax] <= v; ib = b[ax] >= v if ge else b[ax] <= v
            if ia:
                out.append(a)
            if ia != ib:
                t = (v - a[ax]) / (b[ax] - a[ax]); out.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(len(a))))
        pts = out
        if not pts:
            break
    return pts

def build(ctx, REP):
    commons(REP); rooftop(REP)
    west_porch(); sw_vestibule(); north_vestibule(); north_landing(); south_ramp(ctx); site(REP)
    REP["notes"].append("part3 commons/rooftop/entrances/ramp/site built")

# ------------------------------------------------------------------ interior protrusion / opening audit
CAND2D = sorted(((0.05 * i, 0.05 * j) for i in range(-30, 31) for j in range(-30, 31) if 0 < i * i + j * j <= 900),
                key=lambda v: (round(v[0] * v[0] + v[1] * v[1], 6), v))
def _inside(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i + 1) % n]
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c

def _edist(p, poly):
    best = 1e9; n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i + 1) % n]; dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy; t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best

def _wbb(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs),
            min(c.z for c in cs), max(c.z for c in cs))

def interior_audit(ctx, interior, REP):
    import bpy
    root = bpy.data.objects["AssetRoot_lawson_hall"]; R = P1.RING
    bpy.context.view_layer.update()
    cnt = {"moved": 0, "hidden": 0, "log_only": 0, "near_wall_kept": 0, "opening_overlap": 0}
    ok = lambda cs: all(_inside(c, R) and _edist(c, R) >= 0.45 for c in cs)
    for o in interior:
        if o.type != "MESH":
            continue
        bb = _wbb(o); diag = math.dist((bb[0], bb[2], bb[4]), (bb[1], bb[3], bb[5]))
        cs = [(bb[0], bb[2]), (bb[1], bb[2]), (bb[1], bb[3]), (bb[0], bb[3])]
        for (F, u0, u1, z0, z1) in L.OPEN:
            us = []; ds = []
            for c in cs:
                v = Vector((c[0], c[1])) - F.p0; us.append(v.dot(F.t)); ds.append(v.dot(F.n))
            if min(us) < u1 and max(us) > u0 and min(ds) < 0.4 and max(ds) > -0.2 and bb[4] < z1 and bb[5] > z0:
                cnt["opening_overlap"] += 1
                REP["audit"].append({"name": o.name, "action": "opening_overlap_log", "opening": [round(u0, 2), round(u1, 2), z0, z1]})
                break
        if all(_inside(c, R) and _edist(c, R) >= 0.42 for c in cs):
            continue
        rec = {"name": o.name, "bbox": [round(v, 3) for v in bb], "diag": round(diag, 2)}
        if diag > 12.0 or o.parent not in (None, root):
            rec["action"] = "log_only"; cnt["log_only"] += 1; REP["audit"].append(rec); continue
        best = None
        for k in range(1, 51):
            s = 0.05 * k
            for dx, dy in ((s, 0.0), (-s, 0.0), (0.0, s), (0.0, -s)):
                if ok([(c[0] + dx, c[1] + dy) for c in cs]):
                    best = (dx, dy); break
            if best:
                break
        if best is None and diag >= 1.5:                  # 2D fallback for larger corner objects (stair landing)
            for dx, dy in CAND2D:
                if ok([(c[0] + dx, c[1] + dy) for c in cs]):
                    best = (dx, dy); break
        if best:
            o.location.x += best[0]; o.location.y += best[1]
            rec["action"] = "moved"; rec["delta"] = [round(best[0], 2), round(best[1], 2)]; cnt["moved"] += 1
        elif any(not _inside(c, R) for c in cs):
            o.hide_render = True; o.hide_viewport = True; rec["action"] = "hidden"; cnt["hidden"] += 1
        else:
            rec["action"] = "near_wall_kept"; cnt["near_wall_kept"] += 1
        REP["audit"].append(rec)
    REP["audit_summary"] = cnt
