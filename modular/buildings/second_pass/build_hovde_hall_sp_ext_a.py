"""Hovde Hall second pass: exterior part A, facades (Rossen batch, 2026-12-07).

SE half (mirrored about the portico axis u = 19.48 for the NW half) plus the symmetric central walls: wall slabs with
openings, windows, doors, stone trim and the wing mouldings. Dimensions follow
research/second_pass/buildings/hovde_hall/second_pass_findings.md (measured where stated there, else estimated).
"""
import math
from build_hovde_hall_sp_lib import MB, box, Plane, lbox, lprism, wall, sweep, dentils, poly_out

MC = 38.96  # mirror: u' = MC - u

ZG, Z1, Z2, Z3 = (0.45, 2.54), (4.21, 6.57), (8.48, 10.55), (12.14, 13.61)
B_WING = [(0.0, 0.40, "lime"), (2.65, 3.80, "lime"), (10.99, 12.14, "lime"), (13.67, 13.87, "soldier"),
          (14.01, 14.67, "lime_s")]
B_PAV = [(0.0, 3.80, "lime"), (10.99, 12.14, "lime"), (13.67, 13.87, "soldier"), (14.01, 14.67, "lime_s")]
B_END = [(0.0, 12.14, "lime"), (13.67, 13.87, "soldier"), (14.01, 14.67, "lime_s")]
B_STONE = [(0.0, 14.15, "lime"), (14.15, 16.67, "lime_s")]

BW = [10.72, 7.64, 4.56, 1.48, -1.60]          # wing bays, from the portico outward (measured, Herzog 02)
BP = [-12.24, -9.47, -6.70]                     # pavilion bays
PIL_P = [-13.62, -10.85, -8.09, -5.32]          # pavilion pilasters
# end faces (r02): six bays, pbuildings/405, 374, 604 and 2009 Street View via second_pass_findings.md: outer brick
# bays 1 and 6, four limestone frontispiece bays 2-5 between five colossal pilasters, twin G doors in bays 3-4
BE = [-8.72, -5.00, -1.94, 1.08, 4.14, 7.86]
PIL_E = [-6.44, -3.48, -0.43, 2.62, 5.58]
E_FR = (-6.84, 5.98)                            # limestone frontispiece field = outer pilaster edges
ZE1, ZE2 = (4.35, 6.95), (8.10, 10.55)          # end-face F01 / F02 windows (estimated from 405, +/- 0.3 m)
BL = [0.0, 0.35, 0.0, 0.6, 0.2, 0.0, 0.8, 0.0, 0.45, 0.1, 0.0, 0.3]  # deterministic blind fractions

PATH = [(12.68, 9.18), (-3.38, 9.18), (-3.38, 10.04), (-15.56, 10.04), (-15.56, -10.90), (-3.38, -10.90),
        (-3.38, -10.03), (12.68, -10.03)]
BASE_PIECES = [[(12.68, 9.18), (-3.38, 9.18), (-3.38, 10.04), (-8.47, 10.04)],
               [(-10.47, 10.04), (-15.56, 10.04), (-15.56, -10.90), (-10.47, -10.90)],
               [(-8.47, -10.90), (-3.38, -10.90), (-3.38, -10.03), (-2.45, -10.03)],
               [(-0.75, -10.03), (12.68, -10.03)]]
P_BASE = [(0.0, 0.0), (0.06, 0.0), (0.06, 0.32), (0.0, 0.40)]
P_WT = [(0.0, 2.65), (0.08, 2.65), (0.08, 3.60), (0.03, 3.74), (0.0, 3.80)]
P_BELT = [(0.0, 10.99), (0.03, 10.99), (0.03, 11.71), (0.06, 11.74), (0.09, 11.82), (0.10, 11.94), (0.13, 11.94),
          (0.13, 12.10), (0.11, 12.14), (0.0, 12.14)]
P_BED = [(0.0, 14.34), (0.035, 14.36), (0.035, 14.42), (0.0, 14.42)]
P_COR = [(0.0, 14.67), (0.13, 14.67), (0.16, 14.71), (0.33, 14.73), (0.33, 14.90), (0.37, 14.93), (0.41, 15.00),
         (0.41, 15.05), (0.0, 15.05)]


class Mirror:
    """Proxy that mirrors everything about u = 19.48 (orientation fixed through the hints)."""

    def __init__(self, mb):
        self.mb = mb
        self.name = mb.name

    def face(self, pts, mat, hint=None, uv=None, smooth=False):
        self.mb.face([(MC - p[0], p[1], p[2]) for p in pts], mat,
                     None if hint is None else (-hint[0], hint[1], hint[2]), uv, smooth)

    def vert(self, p):
        return self.mb.vert((MC - p[0], p[1], p[2]))

    def poly(self, idx, mat, uv, smooth=True):
        self.mb.poly(list(idx)[::-1], mat, list(uv)[::-1], smooth)


class OF:
    """Oriented wall frame (works with lbox/lprism): a along (tu, tv), d along the outward (ou, ov)."""

    def __init__(self, cu, cv, tu, tv, ou, ov):
        self.c, self.t, self.o = (cu, cv), (tu, tv), (ou, ov)

    def P(self, a, d, z):
        return (self.c[0] + self.t[0] * a + self.o[0] * d, self.c[1] + self.t[1] * a + self.o[1] * d, z)

    def nd(self, s=1.0):
        return (self.o[0] * s, self.o[1] * s, 0)

    def na(self, s=1.0):
        return (self.t[0] * s, self.t[1] * s, 0)


def beam(mb, p0, p1, w, h, mat, lift=0.0):
    """Sheared box along p0->p1 (u, v, z): width w horizontal, vertical extent [line + lift, line + lift + h]."""
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    l = math.hypot(du, dv)
    if l < 1e-9:
        nu, nv = 1.0, 0.0
    else:
        nu, nv = -dv / l, du / l
    hw = w / 2

    def q(p, s, top):
        return (p[0] + nu * hw * s, p[1] + nv * hw * s, p[2] + lift + (h if top else 0.0))

    a0, a1, a2, a3 = q(p0, -1, 0), q(p0, 1, 0), q(p0, 1, 1), q(p0, -1, 1)
    b0, b1, b2, b3 = q(p1, -1, 0), q(p1, 1, 0), q(p1, 1, 1), q(p1, -1, 1)
    mb.face([a3, a2, b2, b3], mat, (0, 0, 1))
    mb.face([a0, a1, b1, b0], mat, (0, 0, -1))
    mb.face([a1, b1, b2, a2], mat, (nu, nv, 0))
    mb.face([a0, b0, b3, a3], mat, (-nu, -nv, 0))
    mb.face([a0, a1, a2, a3], mat, (-du, -dv, 0))
    mb.face([b0, b1, b2, b3], mat, (du, dv, 0))


def hprism(mb, poly, z0, z1, mat, top=True, bot=True):
    """Vertical extrusion of a simple CCW (u, v) polygon."""
    n = len(poly)
    if top:
        mb.face([(p[0], p[1], z1) for p in poly], mat, (0, 0, 1))
    if bot:
        mb.face([(p[0], p[1], z0) for p in poly], mat, (0, 0, -1))
    s = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sg = 1.0 if s > 0 else -1.0
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        mb.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat,
                ((b[1] - a[1]) * sg, -(b[0] - a[0]) * sg, 0))


class Ctx:
    KEYS = ("wall", "trim", "fr", "gl", "bl", "dr", "rail")

    def __init__(self, mbs, mirror=False):
        for k in self.KEYS:
            setattr(self, k, Mirror(mbs[k]) if mirror else mbs[k])
        self.n = 7 if mirror else 0


def op(b, w, zz, kind, sill=None):
    return (b - w / 2, b + w / 2, zz[0], zz[1], kind, kind in ("G", "F1", "F2", "ST") if sill is None else sill)


# ---------------------------------------------------------------- windows and doors

FW = 0.07


def window(c, pl, a0, a1, z0, z1, kind, sill=True):
    if kind == "OPEN":
        return
    if kind in ("D2", "DL"):
        door(c, pl, a0, a1, z0, z1, kind)
        return
    fr, d0, d1 = c.fr, -0.19, -0.09
    lbox(fr, pl, a0, a1, d0, d1, z0, z0 + FW, "frame", "z")
    lbox(fr, pl, a0, a1, d0, d1, z1 - FW, z1, "frame", "Z")
    lbox(fr, pl, a0, a0 + FW, d0, d1, z0 + FW, z1 - FW, "frame", "lzZ")
    lbox(fr, pl, a1 - FW, a1, d0, d1, z0 + FW, z1 - FW, "frame", "rzZ")
    am = (a0 + a1) / 2
    zt = {"F1": z1 - 0.90, "F2": z1 - 0.70, "G": (z0 + z1) / 2, "ST": (z0 + z1) / 2}.get(kind)
    if zt is not None:
        lbox(fr, pl, a0 + FW, a1 - FW, d0 + 0.02, d1, zt - 0.035, zt + 0.035, "frame", "lr")
    if kind != "ST":
        ztop = zt - 0.035 if kind in ("F1", "F2") else z1 - FW
        lbox(fr, pl, am - 0.03, am + 0.03, d0 + 0.02, d1 - 0.01, z0 + FW, ztop, "frame", "zZ")
        if kind == "F2":
            lbox(fr, pl, am - 0.025, am + 0.025, d0 + 0.02, d1 - 0.01, zt + 0.035, z1 - FW, "frame", "zZ")
    c.gl.face([pl.P(a0, -0.14, z0), pl.P(a1, -0.14, z0), pl.P(a1, -0.14, z1), pl.P(a0, -0.14, z1)], "glass",
              pl.nd(1))
    f = BL[c.n % len(BL)]
    c.n += 1
    if f > 0:
        zb = z1 - FW - f * (z1 - z0 - 2 * FW)
        c.bl.face([pl.P(a0 + FW, -0.30, zb), pl.P(a1 - FW, -0.30, zb), pl.P(a1 - FW, -0.30, z1 - FW),
                   pl.P(a0 + FW, -0.30, z1 - FW)], "blind", pl.nd(1))
    if sill:
        lbox(c.trim, pl, a0 - 0.08, a1 + 0.08, -0.10, 0.07, z0 - 0.08, z0 + 0.02, "lime_s", "b")


def lattice(c, pl, a0, a1, zb, zt):
    w = a1 - a0
    n = max(3, int(round(w / 0.42)))
    half, zm, hh = w / (2 * n), (zb + zt) / 2, (zt - zb) / 2
    for i in range(n):
        ac = a0 + (i + 0.5) * w / n
        pts = [(ac - half, zm), (ac, zm + hh), (ac + half, zm), (ac, zm - hh)]
        for k in range(4):
            p, q = pts[k], pts[(k + 1) % 4]
            ea, ez = q[0] - p[0], q[1] - p[1]
            l = math.hypot(ea, ez)
            na, nz = -ez / l * 0.018, ea / l * 0.018
            lprism(c.fr, pl, [(p[0] - na, p[1] - nz), (q[0] - na, q[1] - nz), (q[0] + na, q[1] + nz),
                              (p[0] + na, p[1] + nz)], -0.22, -0.17, "bronze")


def door(c, pl, a0, a1, z0, z1, kind):
    fr = c.fr
    zt = min(z1 - 0.08, z0 + (2.0 if kind == "DL" else 2.40))
    lbox(fr, pl, a0, a0 + 0.08, -0.34, -0.16, z0, z1, "door_ext", "l")
    lbox(fr, pl, a1 - 0.08, a1, -0.34, -0.16, z0, z1, "door_ext", "r")
    lbox(fr, pl, a0 + 0.08, a1 - 0.08, -0.34, -0.16, z1 - 0.08, z1, "door_ext", "Zlr")
    am = (a0 + a1) / 2
    h = zt - z0
    for (b0, b1) in ((a0 + 0.08, am - 0.004), (am + 0.004, a1 - 0.08)):
        lbox(c.dr, pl, b0, b1, -0.30, -0.24, z0, zt, "door_ext", "bz")
        for (q0, q1) in ((z0 + 0.15, z0 + 0.15 + h * 0.42), (z0 + 0.25 + h * 0.42, zt - 0.15)):
            if b1 - b0 > 0.3:
                lbox(c.dr, pl, b0 + 0.09, b1 - 0.09, -0.24, -0.22, q0, q1, "door_ext", "b")
        hx = b1 - 0.10 if b0 < am else b0 + 0.06
        lbox(c.dr, pl, hx, hx + 0.04, -0.24, -0.19, z0 + 0.95, z0 + 1.15, "brass", "b")
    if z1 - 0.08 - zt > 0.15:
        lbox(fr, pl, a0 + 0.08, a1 - 0.08, -0.32, -0.18, zt, zt + 0.08, "door_ext", "lr")
        c.gl.face([pl.P(a0, -0.24, zt), pl.P(a1, -0.24, zt), pl.P(a1, -0.24, z1), pl.P(a0, -0.24, z1)], "glass",
                  pl.nd(1))
        if kind == "DL":
            lattice(c, pl, a0 + 0.08, a1 - 0.08, zt + 0.08, z1 - 0.08)


def railing(mb, pl, a0, a1, z0, d=-0.3, h=0.95, pitch=0.12, mat="metal"):
    n = max(2, int((a1 - a0) / pitch))
    for k in range(n + 1):
        a = a0 + 0.04 + k * (a1 - a0 - 0.08) / n
        lbox(mb, pl, a - 0.012, a + 0.012, d - 0.012, d + 0.012, z0, z0 + h, mat, "z")
    lbox(mb, pl, a0, a1, d - 0.03, d + 0.03, z0 + h, z0 + h + 0.05, mat, "lr")
    lbox(mb, pl, a0, a1, d - 0.02, d + 0.02, z0 + 0.10, z0 + 0.14, mat, "lr")


def facade(c, pl, a0, a1, z0, z1, ops, bands, omat="brick", th=0.6, imat="plaster", inner=True, caps=""):
    wall(c.wall, pl, a0, a1, z0, z1, th, [o[:4] for o in ops], bands, omat, imat, caps=caps, inner=inner)
    for o in ops:
        window(c, pl, o[0], o[1], o[2], o[3], o[4], o[5])


# ---------------------------------------------------------------- stone trim

def pilaster(t, pl, a, w, z0, z1, proj=0.12, cap=0.44, mat="lime"):
    lbox(t, pl, a - w / 2, a + w / 2, 0, proj, z0 + 0.25, z1 - cap, mat, "bzZ")
    lbox(t, pl, a - w / 2 - 0.05, a + w / 2 + 0.05, 0, proj + 0.05, z0, z0 + 0.25, "lime_s", "bz")
    lbox(t, pl, a - w / 2 - 0.03, a + w / 2 + 0.03, 0, proj + 0.03, z1 - cap, z1 - 0.14, "lime_c", "b")
    lbox(t, pl, a - w / 2 - 0.08, a + w / 2 + 0.08, 0, proj + 0.08, z1 - 0.14, z1, "lime_s", "b")


def finial(t, pl, a, d, z0, s=0.12, hb=0.18, hp=0.48):
    lbox(t, pl, a - s, a + s, d - s, d + s, z0, z0 + hb, "lime_s", "z")
    apex = pl.P(a, d, z0 + hb + hp)
    k = s * 0.85
    q = [pl.P(a - k, d - k, z0 + hb), pl.P(a + k, d - k, z0 + hb), pl.P(a + k, d + k, z0 + hb),
         pl.P(a - k, d + k, z0 + hb)]
    cx = pl.P(a, d, z0 + hb)
    for i in range(4):
        p1, p2 = q[i], q[(i + 1) % 4]
        t.face([p1, p2, apex], "lime_s", ((p1[0] + p2[0]) / 2 - cx[0], (p1[1] + p2[1]) / 2 - cx[1], 0.25))


def lintel(t, pl, a0, a1, z1):
    lbox(t, pl, a0 - 0.10, a1 + 0.10, 0, 0.012, z1, z1 + 0.215, "soldier", "b")


def keystone(t, pl, a, zb, zt):
    lprism(t, pl, [(a - 0.14, zb), (a + 0.14, zb), (a + 0.20, zt), (a - 0.20, zt)], 0.0, 0.10, "lime_c")
    lbox(t, pl, a - 0.23, a + 0.23, 0.0, 0.13, zt, zt + 0.03, "lime_s", "b")


def surround(t, pl, a0, a1, z0, z1, w=0.22, proj=0.10, stoop=True, zj=0.0):
    lbox(t, pl, a0 - w, a0, 0, proj, zj, z1 + w, "lime_s", "bz")
    lbox(t, pl, a1, a1 + w, 0, proj, zj, z1 + w, "lime_s", "bz")
    lbox(t, pl, a0, a1, 0, proj, z1, z1 + w, "lime_s", "blr")
    lbox(t, pl, a0 - w - 0.14, a1 + w + 0.14, 0, proj + 0.10, z1 + w, z1 + w + 0.26, "lime_c", "b")
    if stoop and z0 > 0.01:
        lbox(t, pl, a0 - w - 0.30, a1 + w + 0.30, 0, 1.0, 0.0, z0, "step", "bz")


def architrave(t, pl, a0, a1, zb, zh, w=0.16):
    lbox(t, pl, a0 - w, a0, 0, 0.06, zb, zh + w, "lime_s", "b")
    lbox(t, pl, a1, a1 + w, 0, 0.06, zb, zh + w, "lime_s", "b")
    lbox(t, pl, a0, a1, 0, 0.06, zh, zh + w, "lime_s", "blr")


def f01_hood(t, pl, a0, a1, kind, zz=Z1):
    """Stone architrave, frieze, shelf and triangular (T), segmental (S) or no (F, flat shelf) hood over an F01
    window."""
    w, zb, zh = 0.16, zz[0] - 0.08, zz[1]
    architrave(t, pl, a0, a1, zb, zh, w)
    lbox(t, pl, a0 - w, a1 + w, 0, 0.035, zh + w, zh + w + 0.20, "lime_s", "b")
    zs = zh + w + 0.20
    lbox(t, pl, a0 - 0.30, a1 + 0.30, 0, 0.20, zs, zs + 0.12, "lime_s", "b")
    if kind == "F":
        return
    zs += 0.12
    l0, l1 = a0 - 0.30, a1 + 0.30
    am = (l0 + l1) / 2
    if kind == "T":
        poly = [(l0, zs), (l1, zs), (am, zs + 0.50)]
    else:
        half, rise = (l1 - l0) / 2, 0.30
        R = (half * half + rise * rise) / (2 * rise)
        zc = zs + rise - R
        th = math.asin(half / R)
        poly = [(l0, zs), (l1, zs)]
        for k in range(1, 10):
            ang = th - 2 * th * k / 10
            poly.append((am + R * math.sin(ang), zc + R * math.cos(ang)))
    lprism(t, pl, poly, 0.0, 0.18, "lime_s")


def apron(t, pl, a, z0, z1, hw=0.66):
    """Sunk-framed stone apron panel (under an end-face F01 sill or a pavilion F02 sill)."""
    lbox(t, pl, a - hw, a + hw, 0, 0.03, z0, z1, "lime_s", "b")
    lbox(t, pl, a - hw + 0.14, a + hw - 0.14, 0.03, 0.06, z0 + 0.06, z1 - 0.06, "lime_c", "b")


def lantern(m, pl, a, z):
    """Bronze wall lantern on a bracket (end-face entrance pier); z = bottom of the lantern body."""
    lbox(m, pl, a - 0.09, a + 0.09, 0, 0.03, z + 0.50, z + 0.86, "bronze", "b")
    lbox(m, pl, a - 0.025, a + 0.025, 0.03, 0.30, z + 0.72, z + 0.77, "bronze", "")
    d0, d1 = 0.17, 0.43
    lbox(m, pl, a - 0.15, a + 0.15, d0 - 0.02, d1 + 0.02, z + 0.56, z + 0.62, "bronze", "")
    lbox(m, pl, a - 0.09, a + 0.09, d0 + 0.04, d1 - 0.04, z + 0.62, z + 0.70, "bronze", "z")
    lbox(m, pl, a - 0.12, a + 0.12, d0 + 0.01, d1 - 0.01, z, z + 0.05, "bronze", "")
    for (sa, sd) in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
        ac, dc = a + sa * 0.11, (d0 + 0.02) if sd == 0 else (d1 - 0.02)
        lbox(m, pl, ac - 0.015, ac + 0.015, dc - 0.015, dc + 0.015, z + 0.05, z + 0.56, "bronze", "zZ")
    lbox(m, pl, a - 0.10, a + 0.10, d0 + 0.01, d1 - 0.01, z + 0.05, z + 0.56, "glass", "zZ")
    lbox(m, pl, a - 0.04, a + 0.04, (d0 + d1) / 2 - 0.04, (d0 + d1) / 2 + 0.04, z + 0.18, z + 0.36, "lamp", "")


# ---------------------------------------------------------------- facades

def front_wing(c):
    pl = Plane("v", 9.18, 1)
    ops = []
    for b in BW:
        ops += [op(b, 1.42, ZG, "G"), op(b, 1.42, Z1, "F1"), op(b, 1.42, Z2, "F2"), op(b, 1.42, Z3, "F3", False)]
    facade(c, pl, -3.38, 12.68, 0.0, 14.67, ops, B_WING)
    for i, b in enumerate(BW):
        f01_hood(c.trim, pl, b - 0.71, b + 0.71, "T" if i % 2 == 0 else "S")
        lintel(c.trim, pl, b - 0.71, b + 0.71, Z2[1])
        keystone(c.trim, pl, b, 10.50, 10.96)


def pavilion(c, v, osign):
    pl = Plane("v", v, osign)
    t = c.trim
    front = osign > 0  # NE front pavilions: three G windows, no door (Debris 25666 via second_pass_findings.md)
    if front:
        # r02 (Debris 25666, 1937 frontal crop; 2017 SE Street View): limestone frontispiece between the outer
        # pilaster edges from the G storey to the belt, brick strips outside it; F01 triangular hood in the centre
        # bay and flat shelf hoods in the outer bays, sunk aprons under the outer F02 sills, stone F02 surrounds
        f0, f1 = PIL_P[0] - 0.40, PIL_P[-1] + 0.40
        facade(c, pl, -15.56, f0, 0.0, 14.67, [], B_PAV)
        facade(c, pl, f1, -3.38, 0.0, 14.67, [], B_PAV)
        ops = []
        for b in BP:
            ops += [op(b, 1.42, ZG, "G"), op(b, 1.42, Z1, "F1"), op(b, 1.42, Z2, "F2"), op(b, 1.42, Z3, "F3", False)]
        facade(c, pl, f0, f1, 0.0, 14.67, ops, B_END)
        for i, b in enumerate(BP):
            f01_hood(t, pl, b - 0.71, b + 0.71, "T" if i == 1 else "F")
            architrave(t, pl, b - 0.71, b + 0.71, Z2[0] - 0.08, Z2[1])
            if i != 1:
                apron(t, pl, b, 7.12, 8.34, hw=0.80)
    else:
        ops = [op(BP[0], 1.42, ZG, "G"), op(BP[2], 1.42, ZG, "G"),
               (BP[1] - 0.75, BP[1] + 0.75, 0.12, 2.60, "D2", False)]
        for b in BP:
            ops += [op(b, 1.42, Z1, "F1"), op(b, 1.42, Z2, "F2"), op(b, 1.42, Z3, "F3", False)]
        facade(c, pl, -15.56, -3.38, 0.0, 14.67, ops, B_PAV)
        for b in BP:
            lintel(t, pl, b - 0.71, b + 0.71, Z1[1])
            lintel(t, pl, b - 0.71, b + 0.71, Z2[1])
        surround(t, pl, BP[1] - 0.75, BP[1] + 0.75, 0.12, 2.60)
    for a in PIL_P:
        pilaster(t, pl, a, 0.8, 3.80, 10.99)
        finial(t, pl, a, 0.06, 12.14)
    rv0, rv1 = (9.18, 10.04) if osign > 0 else (-10.90, -10.03)
    facade(c, Plane("u", -3.38, 1), rv0, rv1, 0.0, 14.67, [], B_PAV)


def end_face(c):
    """End face (r02): six bays. Outer brick bays 1 and 6 (flat F01 shelf; F02 architrave with keystone), a limestone
    frontispiece over bays 2-5 between five colossal pilasters (triangular F01 hoods over sunk aprons, finials), a
    limestone G storey across the full width with twin doors in bays 3-4 and one bronze lantern on the centre pier."""
    pl = Plane("u", -15.56, -1)
    t = c.trim
    for (a0, a1, b) in ((-10.90, E_FR[0], BE[0]), (E_FR[1], 10.04, BE[5])):
        ops = [op(b, 1.42, ZG, "G"), op(b, 1.42, ZE1, "F1"), op(b, 1.42, ZE2, "F2"), op(b, 1.42, Z3, "F3", False)]
        facade(c, pl, a0, a1, 0.0, 14.67, ops, B_PAV)
        f01_hood(t, pl, b - 0.71, b + 0.71, "F", ZE1)
        architrave(t, pl, b - 0.71, b + 0.71, ZE2[0] - 0.08, ZE2[1])
        keystone(t, pl, b, ZE2[1] - 0.05, ZE2[1] + 0.41)
    ops = []
    for i, b in enumerate(BE[1:5]):
        if i in (1, 2):
            ops.append((b - 0.62, b + 0.62, 0.02, 2.70, "D2", False))
        else:
            ops.append(op(b, 1.42, ZG, "G"))
        ops += [op(b, 1.42, ZE1, "F1"), op(b, 1.42, ZE2, "F2"), op(b, 1.42, Z3, "F3", False)]
    facade(c, pl, E_FR[0], E_FR[1], 0.0, 14.67, ops, B_END)
    for a in PIL_E:
        pilaster(t, pl, a, 0.8, 3.80, 10.99)
        finial(t, pl, a, 0.06, 12.14)
    for b in BE[1:5]:
        f01_hood(t, pl, b - 0.71, b + 0.71, "T", ZE1)
        apron(t, pl, b, 3.90, 4.22)
    lantern(c.dr, pl, PIL_E[2], 2.05)


def rear_wing(c):
    """Rear wing face (r02, 2019 SE-rear Street View): windows in bays 1-4 on G, F01 and F02; the stair bay has the
    tall stair window between the 5.98 and 9.79 landings and a raised entrance on the 1.99 half landing, reached by
    a side flight that rises from the portico side to a landing against the pavilion (brick cheek wall, stone coping)."""
    pl = Plane("v", -10.03, -1)
    zd, dh = 1.99, 2.35
    ops = [op(b, 1.42, ZG, "G") for b in BW[:4]]
    ops += [(BW[4] - 0.55, BW[4] + 0.55, zd, zd + dh, "D2", False)]
    ops += [op(b, 1.42, Z1, "F1") for b in BW[:4]]
    ops += [op(BW[4], 1.0, (6.30, 9.20), "ST")]
    ops += [op(b, 1.42, Z2, "F2") for b in BW[:4]]
    ops += [op(b, 1.42, Z3, "F3", False) for b in BW]
    facade(c, pl, -3.38, 12.68, 0.0, 14.67, ops, B_WING)
    t = c.trim
    for b in BW[:4]:
        lintel(t, pl, b - 0.71, b + 0.71, Z1[1])
        lintel(t, pl, b - 0.71, b + 0.71, Z2[1])
    lintel(t, pl, BW[4] - 0.5, BW[4] + 0.5, 9.20)
    surround(t, pl, BW[4] - 0.55, BW[4] + 0.55, zd, zd + dh, stoop=False, zj=zd)
    entrance_flight(t, pl, -3.38, -0.85, zd)


def entrance_flight(t, pl, a_end, a_land, zd, n=12, tread=0.28, dep=1.30, cw=0.25):
    """External side flight along a wall: landing a_end..a_land at zd, n risers falling towards +a, a brick cheek
    wall with a stone coping along the outer edge (estimate from the 2019 SE-rear Street View)."""
    r = zd / n
    a_foot = a_land + (n - 1) * tread
    lbox(t, pl, min(a_end, a_land), max(a_end, a_land), 0.0, dep, 0.0, zd, "step", "bfz")
    for k in range(n - 1):
        a0 = a_land + (n - 2 - k) * tread
        lbox(t, pl, a0, a0 + tread, 0.0, dep, 0.0, (k + 1) * r, "step", "bflz")
    ae = a_foot + 0.30
    d0, d1 = dep, dep + cw
    lprism(t, pl, [(ae, 0.0), (a_end, 0.0), (a_end, zd + 0.10), (a_land, zd + 0.10), (ae, 0.22)], d0, d1, "brick",
           back=True)
    lprism(t, pl, [(ae + 0.04, 0.20), (a_land, zd + 0.08), (a_land, zd + 0.18), (ae + 0.04, 0.30)], d0 - 0.03,
           d1 + 0.03, "lime_s", back=True)
    lbox(t, pl, a_end, a_land, d0 - 0.03, d1 + 0.03, zd + 0.08, zd + 0.18, "lime_s", "")
    # metal guard rail on the coping (posts about 0.9 m apart, flat bar top rail 0.95 m above the coping)
    dm, hr = (d0 + d1) / 2, 0.95

    def ztop(a):
        return zd + 0.18 if a <= a_land else 0.30 + (zd + 0.18 - 0.30) * (ae + 0.04 - a) / (ae + 0.04 - a_land)
    npost = int((ae - 0.10 - (a_end + 0.10)) / 0.9) + 1
    for k in range(npost + 1):
        a = ae - 0.10 - k * (ae - 0.10 - (a_end + 0.10)) / npost
        lbox(t, pl, a - 0.02, a + 0.02, dm - 0.02, dm + 0.02, ztop(a), ztop(a) + hr, "metal", "z")
    lprism(t, pl, [(ae - 0.10, ztop(ae - 0.10) + hr), (a_land, zd + 0.18 + hr), (a_land, zd + 0.23 + hr),
                   (ae - 0.10, ztop(ae - 0.10) + hr + 0.05)], dm - 0.03, dm + 0.03, "metal", back=True)
    lbox(t, pl, a_end + 0.08, a_land, dm - 0.03, dm + 0.03, zd + 0.18 + hr, zd + 0.23 + hr, "metal", "")


# rear projection bays (r02): F01, F02 and F03 windows in one recessed vertical strip per bay with red-brown brick
# spandrels between them (2019 Street View SE-rear oblique and pbuildings/404; SV shows F02 and F03 above the Elliott
# connector, height ratio ~0.72 = F03/F02; 404 shows all three rows in the NW outer bay). Panel depth estimated.
ZA = (15.02, 15.58)   # attic windows in the rear frieze over the three bump bays (SV 2019, 404; size estimated)


def strip_op(b, w=1.30):
    """Wall hole for one rear-projection bay strip, F01 sill to F03 head (filled by strip_fill)."""
    return (b - w / 2, b + w / 2, Z1[0], Z3[1], "OPEN", False)


def strip_fill(c, pl, b, th, w=1.30):
    a0, a1 = b - w / 2, b + w / 2
    for zz, kind in ((Z1, "F1"), (Z2, "F2"), (Z3, "F3")):
        window(c, pl, a0, a1, zz[0], zz[1], kind, True)
    for zh, zs in ((Z1[1], Z2[0]), (Z2[1], Z3[0])):
        lbox(c.wall, pl, a0, a1, -0.20, -0.09, zh, zs, "brick", "blr")
        lbox(c.wall, pl, a0, a1, -th, -0.20, zh, zs, "plaster", "flr")


def attic_window(c, pl, b, th, w=1.30):
    a0, a1 = b - w / 2, b + w / 2
    window(c, pl, a0, a1, ZA[0], ZA[1], "F3", False)
    lbox(c.wall, pl, a0, a1, -th - 0.02, -th, ZA[0], ZA[1], "plaster", "blrzZ")


def central_side(c):
    """SE side of the central block: portico side face, anta, upper wall above the wing roof, rear return."""
    t = c.trim
    pl = Plane("u", 12.68, -1)
    ops_a = [(9.50, 10.60, 0.12, 2.50, "D2", False), op(10.05, 1.0, Z1, "F1"), op(10.05, 1.0, Z2, "F2"),
             op(10.05, 1.0, Z3, "F3", True)]
    facade(c, pl, 9.18, 11.2, 0.0, 16.67, ops_a, B_STONE, omat="lime")
    surround(t, pl, 9.50, 10.60, 0.12, 2.50, w=0.18)
    ops_b = [(11.42, 12.18, z0, z1, "OPEN", False) for (z0, z1) in ((3.99, 6.57), Z2, Z3)]
    facade(c, pl, 11.2, 12.45, 0.0, 16.67, ops_b, B_STONE, omat="lime", imat="lime", caps="r")
    railing(c.rail, pl, 11.42, 12.18, 3.99)
    box(t, 12.62, 13.34, 12.39, 12.53, 3.99, 4.40, "lime_s", "z")
    box(t, 12.60, 13.36, 12.37, 12.55, 13.62, 14.15, "lime_c", "")
    facade(c, pl, -10.03, 9.18, 13.75, 16.67, [], [(13.75, 14.15, "lime"), (14.15, 16.67, "lime_s")],
           omat="lime", inner=False)
    facade(c, pl, -10.47, -10.03, 0.0, 16.67, [], B_STONE, omat="lime", inner=False)
    # rear projection, SE part
    pr = Plane("v", -10.47, -1)
    ops = [op(14.26, 1.30, ZG, "G"), strip_op(14.26)]
    facade(c, pr, 12.68, 15.84, 0.0, 16.67, ops, B_STONE, omat="lime")
    strip_fill(c, pr, 14.26, 0.6)
    pilaster(t, pr, 12.98, 0.6, 3.80, 14.15, proj=0.10, cap=0.5)
    facade(c, Plane("u", 15.84, -1), -11.07, -10.47, 0.0, 16.67, [], B_STONE, omat="lime", inner=False)


def central(c):
    """Full-width central pieces: rear projection bump and the loggia back wall."""
    t = c.trim
    pl = Plane("v", -11.07, -1)
    BB = [17.205, 19.48, 21.755]
    ops = [op(BB[0], 1.30, ZG, "G"), op(BB[2], 1.30, ZG, "G"), (BB[1] - 0.75, BB[1] + 0.75, 0.12, 2.60, "D2", False)]
    for b in BB:
        ops += [strip_op(b), (b - 0.65, b + 0.65, ZA[0], ZA[1], "OPEN", False)]
    facade(c, pl, 15.84, 23.12, 0.0, 16.67, ops, B_STONE, omat="lime", th=1.2)
    for b in BB:
        strip_fill(c, pl, b, 1.2)
        attic_window(c, pl, b, 1.2)
    for a in (16.09, 18.32, 20.64, 22.87):
        pilaster(t, pl, a, 0.5, 3.80, 14.15, proj=0.10, cap=0.5)
    surround(t, pl, BB[1] - 0.75, BB[1] + 0.75, 0.12, 2.60)
    pl = Plane("v", 11.2, 1)
    C = [14.28, 16.88, 19.48, 22.08, 24.68]
    ops = [op(C[0], 1.42, Z1, "F1"), op(C[4], 1.42, Z1, "F1")]
    ops += [(x - 0.75, x + 0.75, 3.99, 6.75, "DL", False) for x in C[1:4]]
    ops += [op(x, 1.42, Z2, "F2") for x in C] + [op(x, 1.42, Z3, "F3", True) for x in C]
    facade(c, pl, 13.28, 25.68, 0.0, 14.95, ops, [(0.0, 14.95, "lime")], omat="lime", th=0.5)
    for x in C[1:4]:
        a0, a1 = x - 0.75, x + 0.75
        lbox(t, pl, a0 - 0.15, a0, 0, 0.05, 3.99, 6.90, "lime_s", "bz")
        lbox(t, pl, a1, a1 + 0.15, 0, 0.05, 3.99, 6.90, "lime_s", "bz")
        lbox(t, pl, a0, a1, 0, 0.05, 6.75, 6.90, "lime_s", "blr")
    lbox(t, pl, 19.48 - 1.15, 19.48 + 1.15, 0, 0.26, 6.93, 7.13, "lime_s", "b")
    lbox(t, pl, 19.48 - 0.95, 19.48 + 0.95, 0, 0.06, 7.13, 7.75, "lime_c", "b")
    lbox(t, pl, 19.48 - 0.50, 19.48 + 0.50, 0.06, 0.10, 7.22, 7.66, "lime_c", "b")


def fillers(c):
    box(c.wall, -3.98, -3.38, 8.58, 9.18, 0.0, 14.67, "plaster", "UVzZ")
    box(c.wall, -3.98, -3.38, -10.03, -9.43, 0.0, 14.67, "plaster", "UvzZ")
    # wing wall / central side wall corners (the central side wall is only built at the portico)
    box(c.wall, 12.68, 13.28, 8.58, 9.18, 0.0, 13.75, "plaster", "uVzZ")
    box(c.wall, 12.68, 13.28, -10.03, -9.43, 0.0, 13.75, "plaster", "uvUzZ")


def antefixes(m, p0, p1, out, pitch=1.5):
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dv)
    if L < 1.0:
        return
    tu, tv = du / L, dv / L
    n = max(1, int(L / pitch))
    s0 = (L - (n - 1) * pitch) / 2
    for k in range(n):
        s = s0 + k * pitch
        fr = OF(p0[0] + tu * s, p0[1] + tv * s, tu, tv, out[0], out[1])
        lprism(m, fr, [(-0.09, 15.04), (0.09, 15.04), (0.09, 15.16), (0.0, 15.29), (-0.09, 15.16)], 0.27, 0.34,
               "lime_s", back=True)


def wing_mouldings(m):
    for piece in BASE_PIECES:
        sweep(m, piece, False, P_BASE, "lime_s", caps=True)
    for prof in (P_WT, P_BELT, P_BED, P_COR):
        sweep(m, PATH, False, prof, "lime_s", caps=False)
    outs = poly_out(PATH, False)
    for i in range(len(PATH) - 1):
        dentils(m, PATH[i], PATH[i + 1], outs[i], 14.42, 14.67, 0.10, 0.10, 0.22, "lime_s", 0.0, 0.12)
        antefixes(m, PATH[i], PATH[i + 1], outs[i])


NAMES = (("wall", "HOVD2_Facade_Walls"), ("trim", "HOVD2_Stone_Trim"), ("fr", "HOVD2_Window_Frames"),
         ("gl", "HOVD2_Glazing"), ("bl", "HOVD2_Window_Blinds"), ("dr", "HOVD2_Exterior_Doors"),
         ("rail", "HOVD2_Loggia_Railings"))


def build_facades(M, coll, parent, build):
    mbs = {k: MB(n) for k, n in NAMES}
    mould = MB("HOVD2_Wing_Mouldings")
    for mirror in (False, True):
        c = Ctx(mbs, mirror)
        front_wing(c)
        pavilion(c, 10.04, 1)
        pavilion(c, -10.90, -1)
        end_face(c)
        rear_wing(c)
        central_side(c)
        fillers(c)
        wing_mouldings(Mirror(mould) if mirror else mould)
    central(Ctx(mbs, False))
    objs = [build(mbs[k], M, coll, parent, merge=k in ("wall", "trim", "fr", "dr", "rail")) for k, _ in NAMES]
    objs.append(build(mould, M, coll, parent, merge=True))
    return [o for o in objs if o]
