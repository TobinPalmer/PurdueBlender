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
# bays 1 and 6, four limestone frontispiece bays 2-5 between five colossal pilasters, twin G doors in bays 3-4.
# Bay and pilaster centres, 0.76 m pilasters and the frontispiece edges from the CAD plan (research answer 7d).
BE = [-8.70, -4.69, -1.83, 1.03, 3.89, 7.86]
PIL_E = [-6.12, -3.26, -0.40, 2.46, 5.31]
E_FR = (-6.50, 5.69)                            # limestone frontispiece field = outer pilaster edges
# rear central projection (r02, research answer 7, LiDAR 2018 + CAD): entablature 14.45-16.13, bump bays and
# pilasters, attic windows 12.35-13.95 on the bump only, belt course run around the projection
ZCR = 16.13
B_REAR = [(0.0, 14.45, "lime"), (14.45, 16.13, "lime_s")]
ZAT = (12.35, 13.95)
BB = [17.325, 19.48, 21.635]
PIL_B = [16.25, 18.40, 20.56, 22.71]
# r02 (r01 review L2, research answer 8): F01 doorway of the enclosed Elliott Hall bridge in the centre bump bay. The
# doorway is hidden inside the bridge enclosure in every photo, so it is an estimate: a double door filling the 1.39 m
# slot (the research estimate of ~1.8-2.0 m would cut the pilasters), head 2.48 m above the F01 floor. The bridge
# itself is outside the asset scope and is not modelled.
ZBD = (3.99, 6.47)
RP_BELT = [(12.68, -10.03), (12.68, -10.47), (15.84, -10.47), (15.84, -11.07), (23.12, -11.07), (23.12, -10.47),
           (26.28, -10.47), (26.28, -10.03)]
ED = [(-2.55, -1.11), (0.31, 1.75)]            # end-face twin G doors (v ranges) for the base moulding gaps
WT_DOOR = (-2.87, -1.21)                        # SE rear Staff Entrance surround (u range) for the water table gap
# r02 portico doors: 2.15 m glazed leaves, 0.10 transom bar, 0.73 m grilled transom (Herzog 2016-02 crop zz_door_c.jpg:
# transom 0.73, frieze 0.44, cornice 0.09, hood 0.48 m at 76.5 px/m from the 2.68 m column spacing; leaf height and the
# opening top are estimates because no current photo shows the door foot)
ZDL = (3.99, 7.05)
ZE1, ZE2 = (4.35, 6.95), (8.10, 10.55)          # end-face F01 / F02 windows (estimated from 405, +/- 0.3 m)
BL = [0.0, 0.35, 0.0, 0.6, 0.2, 0.0, 0.8, 0.0, 0.45, 0.1, 0.0, 0.3]  # deterministic blind fractions

PATH = [(12.68, 9.18), (-3.38, 9.18), (-3.38, 10.04), (-15.56, 10.04), (-15.56, -10.90), (-3.38, -10.90),
        (-3.38, -10.03), (12.68, -10.03)]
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
        self.mirror = mirror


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


def lattice(c, pl, a0, a1, zb, zt, mat="bronze", d0=-0.22, d1=-0.17):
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
                              (p[0] + na, p[1] + nz)], d0, d1, mat)


def grille(c, pl, a0, a1, zb, zt, mat="frame"):
    """Portico transom grille (r02): white border frame, two vertical bars and a diamond lattice."""
    d0, d1, w = -0.25, -0.20, 0.035
    for (q0, q1, r0, r1) in ((a0, a1, zb, zb + w), (a0, a1, zt - w, zt), (a0, a0 + w, zb, zt), (a1 - w, a1, zb, zt)):
        lbox(c.fr, pl, q0, q1, d0, d1, r0, r1, mat, "")
    for i in (1, 2):
        a = a0 + i * (a1 - a0) / 3
        lbox(c.fr, pl, a - 0.016, a + 0.016, d0, d1, zb + w, zt - w, mat, "zZ")
    lattice(c, pl, a0 + w, a1 - w, zb + w, zt - w, mat, d0 + 0.01, d1 - 0.01)


def glazed_door(c, pl, a0, a1, z0, z1):
    """Portico entrance (r02; Herzog 2016-02 crops z_h02_portico.jpg / zz_door_c.jpg, commons 2016): a pair of
    glazed leaves in white metal frames with two horizontal push bars, white jambs, head and transom bar, and a glazed
    transom with a white geometric grille. Leaf height 2.15 m is an estimate (the door foot is hidden in every
    current photo)."""
    fr, F = c.fr, "frame"
    zt = z0 + 2.15
    lbox(fr, pl, a0, a0 + 0.08, -0.36, -0.14, z0, z1, F, "l")
    lbox(fr, pl, a1 - 0.08, a1, -0.36, -0.14, z0, z1, F, "r")
    lbox(fr, pl, a0 + 0.08, a1 - 0.08, -0.36, -0.14, z1 - 0.08, z1, F, "Zlr")
    lbox(fr, pl, a0 + 0.08, a1 - 0.08, -0.34, -0.16, zt, zt + 0.10, F, "lr")
    am = (a0 + a1) / 2
    for (b0, b1) in ((a0 + 0.08, am - 0.004), (am + 0.004, a1 - 0.08)):
        lbox(c.dr, pl, b0, b0 + 0.10, -0.30, -0.24, z0, zt, F, "z")
        lbox(c.dr, pl, b1 - 0.10, b1, -0.30, -0.24, z0, zt, F, "z")
        lbox(c.dr, pl, b0 + 0.10, b1 - 0.10, -0.30, -0.24, zt - 0.12, zt, F, "lr")
        lbox(c.dr, pl, b0 + 0.10, b1 - 0.10, -0.30, -0.24, z0, z0 + 0.24, F, "lrz")
        c.gl.face([pl.P(b0 + 0.10, -0.27, z0 + 0.24), pl.P(b1 - 0.10, -0.27, z0 + 0.24),
                   pl.P(b1 - 0.10, -0.27, zt - 0.12), pl.P(b0 + 0.10, -0.27, zt - 0.12)], "glass", pl.nd(1))
        for zb in (1.02, 1.19):
            lbox(c.dr, pl, b0 + 0.07, b1 - 0.07, -0.33, -0.21, z0 + zb, z0 + zb + 0.035, "metal", "")
    c.gl.face([pl.P(a0 + 0.08, -0.26, zt + 0.10), pl.P(a1 - 0.08, -0.26, zt + 0.10), pl.P(a1 - 0.08, -0.26, z1 - 0.08),
               pl.P(a0 + 0.08, -0.26, z1 - 0.08)], "glass", pl.nd(1))
    grille(c, pl, a0 + 0.08, a1 - 0.08, zt + 0.10, z1 - 0.08)


def door(c, pl, a0, a1, z0, z1, kind):
    if kind == "DL":
        glazed_door(c, pl, a0, a1, z0, z1)
        return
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


def surround(t, pl, a0, a1, z0, z1, w=0.22, proj=0.10, stoop=True, zj=0.0, hc=0.26):
    lbox(t, pl, a0 - w, a0, 0, proj, zj, z1 + w, "lime_s", "bz")
    lbox(t, pl, a1, a1 + w, 0, proj, zj, z1 + w, "lime_s", "bz")
    lbox(t, pl, a0, a1, 0, proj, z1, z1 + w, "lime_s", "blr")
    lbox(t, pl, a0 - w - 0.14, a1 + w + 0.14, 0, proj + 0.10, z1 + w, z1 + w + hc, "lime_c", "b")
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
        # rear pavilions (r02, research answer 7): only the SE one keeps the HOVD7 door in the centre G bay; the NW
        # rear pavilion has three G windows and no door
        door = not c.mirror
        ops = [op(BP[0], 1.42, ZG, "G"), op(BP[2], 1.42, ZG, "G")]
        ops.append((BP[1] - 0.75, BP[1] + 0.75, 0.12, 2.60, "D2", False) if door else op(BP[1], 1.42, ZG, "G"))
        for b in BP:
            ops += [op(b, 1.42, Z1, "F1"), op(b, 1.42, Z2, "F2"), op(b, 1.42, Z3, "F3", False)]
        facade(c, pl, -15.56, -3.38, 0.0, 14.67, ops, B_PAV)
        for b in BP:
            lintel(t, pl, b - 0.71, b + 0.71, Z1[1])
            lintel(t, pl, b - 0.71, b + 0.71, Z2[1])
        if door:
            surround(t, pl, BP[1] - 0.75, BP[1] + 0.75, 0.12, 2.60)
    for a in PIL_P:
        pilaster(t, pl, a, 0.8, 3.80, 10.99)
        finial(t, pl, a, 0.06, 12.14)
    rv0, rv1 = (9.18, 10.04) if osign > 0 else (-10.90, -10.03)
    facade(c, Plane("u", -3.38, 1), rv0, rv1, 0.0, 14.67, [], B_PAV)


def end_face(c):
    """End face (r02): six bays. Outer brick bays 1 and 6 (stone sills, flat brick jack-arch lintels with carved
    keystones at F01 and F02, no architrave or shelf; research answer 7), a limestone frontispiece over bays 2-5
    between five 0.76 m colossal pilasters (triangular F01 hoods over sunk aprons, finials), a limestone G storey
    across the full width with twin recessed doors in bays 3-4 (1.44 x 2.52 m, CAD) and one bronze lantern on the
    centre pier (centre at z 1.85, LiDAR/photo via research answer 7). Bay and pilaster centres from the CAD plan."""
    pl = Plane("u", -15.56, -1)
    t = c.trim
    for (a0, a1, b) in ((-10.90, E_FR[0], BE[0]), (E_FR[1], 10.04, BE[5])):
        ops = [op(b, 1.42, ZG, "G"), op(b, 1.42, ZE1, "F1"), op(b, 1.42, ZE2, "F2"), op(b, 1.42, Z3, "F3", False)]
        facade(c, pl, a0, a1, 0.0, 14.67, ops, B_PAV)
        for zz in (ZE1, ZE2):
            lintel(t, pl, b - 0.71, b + 0.71, zz[1])
            keystone(t, pl, b, zz[1] - 0.05, zz[1] + 0.41)
    ops = []
    for i, b in enumerate(BE[1:5]):
        if i in (1, 2):
            ops.append((b - 0.72, b + 0.72, 0.02, 2.54, "D2", False))
        else:
            ops.append(op(b, 1.42, ZG, "G"))
        ops += [op(b, 1.42, ZE1, "F1"), op(b, 1.42, ZE2, "F2"), op(b, 1.42, Z3, "F3", False)]
    facade(c, pl, E_FR[0], E_FR[1], 0.0, 14.67, ops, B_END)
    for a in PIL_E:
        pilaster(t, pl, a, 0.76, 3.80, 10.99)
        finial(t, pl, a, 0.06, 12.14)
    for b in BE[1:5]:
        f01_hood(t, pl, b - 0.71, b + 0.71, "T", ZE1)
        apron(t, pl, b, 3.90, 4.22)
    lantern(c.dr, pl, PIL_E[2], 1.57)


def rear_wing(c):
    """Rear wing face (r02): windows in bays 1-4 on G, F01 and F02; the stair bay has the tall stair window between
    the landings. SE only: the Staff Entrance on the 1.64 half landing (clear door 1.03 x 2.36 m at u -2.04 in a stone
    surround projecting 0.20, lintel top 4.73), reached by an 11-riser side flight rising SE to a landing against the
    pavilion (brick cheek wall, stone coping, metal rail top about 2.55); CAD, LiDAR and photos via research answer 8.
    NW: no exterior door or stoop in the stair bay (blank brick at G)."""
    pl = Plane("v", -10.03, -1)
    se = not c.mirror
    zd, dh, dc, dw = 1.64, 2.36, -2.04, 0.515
    ops = [op(b, 1.42, ZG, "G") for b in BW[:4]]
    if se:
        ops += [(dc - dw, dc + dw, zd, zd + dh, "D2", False)]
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
    if se:
        surround(t, pl, dc - dw, dc + dw, zd, zd + dh, w=0.31, proj=0.20, stoop=False, zj=zd, hc=0.42)
        entrance_flight(t, pl, -3.39, -1.52, zd, n=11, tread=0.232, dep=1.72, hr=0.75)


def entrance_flight(t, pl, a_end, a_land, zd, n=12, tread=0.28, dep=1.30, cw=0.25, hr=0.95):
    """External side flight along a wall: landing a_end..a_land at zd, n risers falling towards +a, a brick cheek
    wall with a stone coping along the outer edge and a metal rail hr above the coping (SE Staff Entrance: landing,
    flight extent and rail height from CAD/LiDAR/photos via research answer 8; tread and cheek details estimated)."""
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
    dm = (d0 + d1) / 2

    def ztop(a):
        return zd + 0.18 if a <= a_land else 0.30 + (zd + 0.18 - 0.30) * (ae + 0.04 - a) / (ae + 0.04 - a_land)
    npost = int((ae - 0.10 - (a_end + 0.10)) / 0.9) + 1
    for k in range(npost + 1):
        a = ae - 0.10 - k * (ae - 0.10 - (a_end + 0.10)) / npost
        lbox(t, pl, a - 0.02, a + 0.02, dm - 0.02, dm + 0.02, ztop(a), ztop(a) + hr, "metal", "z")
    lprism(t, pl, [(ae - 0.10, ztop(ae - 0.10) + hr), (a_land, zd + 0.18 + hr), (a_land, zd + 0.23 + hr),
                   (ae - 0.10, ztop(ae - 0.10) + hr + 0.05)], dm - 0.03, dm + 0.03, "metal", back=True)
    lbox(t, pl, a_end + 0.08, a_land, dm - 0.03, dm + 0.03, zd + 0.18 + hr, zd + 0.23 + hr, "metal", "")


# rear projection bays (r02, research answer 7: LiDAR 2018, CAD plan, pbuildings/404, 2019 Street View): each bay has
# one recessed vertical slot holding the F01 and F02 windows with a red-brown brick spandrel between them (brick also
# in the narrow margins of the bump slots); F03 is blank ashlar on the flanks and has attic windows (ZAT) between
# short piers on the bump. Slot depth 0.11 per the research; brick margin widths estimated.


def strip_op(b, w=1.30):
    """Wall hole for one rear-projection bay slot, F01 sill to F02 head (filled by strip_fill)."""
    return (b - w / 2, b + w / 2, Z1[0], Z2[1], "OPEN", False)


def strip_fill(c, pl, b, th, w=1.30, ww=None, door=False):
    """Fill one slot: F01 and F02 windows (or, with door=True, the estimated F01 bridge doorway ZBD across the whole
    slot width, no sill), the brick spandrel between them and brick margins beside the narrower windows."""
    a0, a1 = b - w / 2, b + w / 2
    ww = w if ww is None else ww
    w0, w1 = b - ww / 2, b + ww / 2
    if door:
        zl = ZBD
        window(c, pl, a0, a1, zl[0], zl[1], "D2", False)
    else:
        zl = Z1
        window(c, pl, w0, w1, zl[0], zl[1], "F1", True)
    window(c, pl, w0, w1, Z2[0], Z2[1], "F2", True)
    lbox(c.wall, pl, a0, a1, -0.20, -0.09, zl[1], Z2[0], "brick", "blr")
    lbox(c.wall, pl, a0, a1, -th, -0.20, zl[1], Z2[0], "plaster", "flr")
    if ww < w - 1e-6:
        for zz in ((Z2,) if door else (Z1, Z2)):
            for (m0, m1, sk) in ((a0, w0, "l"), (w1, a1, "r")):
                lbox(c.wall, pl, m0, m1, -0.20, -0.09, zz[0], zz[1], "brick", "blrzZ")
                lbox(c.wall, pl, m0, m1, -th, -0.20, zz[0], zz[1], "plaster", "f" + sk + "zZ")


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
    facade(c, pl, -10.47, -10.03, 0.0, ZCR, [], B_REAR, omat="lime", inner=False)
    # rear projection flank, SE part (r02, research answer 7): plain ashlar at G, one 1.30 m recessed slot (F01 and
    # F02 with a brick spandrel), blank ashlar at F03, entablature 14.45-16.13; pilaster at the wing corner
    pr = Plane("v", -10.47, -1)
    facade(c, pr, 12.68, 15.84, 0.0, ZCR, [strip_op(14.09)], B_REAR, omat="lime")
    strip_fill(c, pr, 14.09, 0.6)
    pilaster(t, pr, 12.98, 0.6, 3.80, 10.99, proj=0.10, cap=0.5)
    facade(c, Plane("u", 15.84, -1), -11.07, -10.47, 0.0, ZCR, [], B_REAR, omat="lime", inner=False)


def central(c):
    """Full-width central pieces: rear projection bump and the loggia back wall."""
    t = c.trim
    pl = Plane("v", -11.07, -1)
    # bump (r02, research answer 7): G windows (estimated; no exit door per the BEP), one 1.39 m recessed slot per
    # bay with 1.19 m F01/F02 windows, brick margins and spandrel, F02 keystones, attic windows between short piers
    # above the belt, four 0.76 m colossal pilasters, the belt course run around the whole projection. The centre
    # slot starts at the F01 floor for the estimated bridge doorway ZBD (r01 review L2).
    ops = []
    for b in BB:
        so = strip_op(b, 1.39)
        if b == BB[1]:
            so = (so[0], so[1], ZBD[0]) + so[3:]
        ops += [op(b, 1.30, ZG, "G"), so, (b - 0.62, b + 0.62, ZAT[0], ZAT[1], "F3", False)]
    facade(c, pl, 15.84, 23.12, 0.0, ZCR, ops, B_REAR, omat="lime", th=1.2)
    for b in BB:
        strip_fill(c, pl, b, 1.2, 1.39, 1.19, door=(b == BB[1]))
        keystone(t, pl, b, 10.50, 10.96)
    for a in PIL_B:
        pilaster(t, pl, a, 0.76, 3.80, 10.99, proj=0.10, cap=0.5)
        lbox(t, pl, a - 0.38, a + 0.38, 0, 0.10, 12.14, 14.45, "lime", "b")
    sweep(t, RP_BELT, False, P_BELT, "lime_s", caps=True)
    pl = Plane("v", 11.2, 1)
    C = [14.28, 16.88, 19.48, 22.08, 24.68]
    ops = [op(C[0], 1.42, Z1, "F1"), op(C[4], 1.42, Z1, "F1")]
    ops += [(x - 0.75, x + 0.75, ZDL[0], ZDL[1], "DL", False) for x in C[1:4]]
    ops += [op(x, 1.42, Z2, "F2") for x in C] + [op(x, 1.42, Z3, "F3", True) for x in C]
    facade(c, pl, 13.28, 25.68, 0.0, 14.95, ops, [(0.0, 14.95, "lime")], omat="lime", th=0.5)
    for x in C[1:4]:
        door_hood(t, pl, x - 0.75, x + 0.75, x == C[2])


def swag(t, pl, s0, s1, ztop, sag=0.17, th=0.07, n=8):
    """Shallow carved garland (crescent) hanging between s0 and s1 below ztop."""
    lo = [(s0 + (s1 - s0) * k / n, ztop - sag * math.sin(math.pi * k / n)) for k in range(n + 1)]
    hi = [(s0 + (s1 - s0) * k / n, ztop - (sag - th) * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
    lprism(t, pl, lo + hi[1:-1], 0.06, 0.10, "lime_c")


def door_hood(t, pl, a0, a1, ped):
    """Portico door surround (r02, Herzog 2016-02 crop zz_door_c.jpg): stone architrave, carved frieze with swags and a
    cartouche, bed moulding and cornice shelf; a low triangular pediment (apex 8.16, below the 8.40 F02 sill) over the
    centre door only, flat cornices over the side doors."""
    z0, z1 = ZDL
    am = (a0 + a1) / 2
    lbox(t, pl, a0 - 0.15, a0, 0, 0.05, z0, z1 + 0.07, "lime_s", "bz")
    lbox(t, pl, a1, a1 + 0.15, 0, 0.05, z0, z1 + 0.07, "lime_s", "bz")
    lbox(t, pl, a0, a1, 0, 0.05, z1, z1 + 0.07, "lime_s", "blr")
    zf0, zf1 = z1 + 0.07, z1 + 0.47
    lbox(t, pl, a0 - 0.15, a1 + 0.15, 0, 0.06, zf0, zf1, "lime_c", "b")
    zm = (zf0 + zf1) / 2
    lprism(t, pl, [(am - 0.15, zf0 + 0.07), (am + 0.15, zf0 + 0.07), (am + 0.20, zm), (am + 0.15, zf1 - 0.07),
                   (am - 0.15, zf1 - 0.07), (am - 0.20, zm)], 0.06, 0.11, "lime_c")
    for sg in (-1, 1):
        swag(t, pl, am + sg * 0.24, am + sg * 0.80, zf1 - 0.08)
    lbox(t, pl, a0 - 0.19, a1 + 0.19, 0, 0.12, zf1, zf1 + 0.04, "lime_s", "b")
    zc = zf1 + 0.16
    lbox(t, pl, a0 - 0.24, a1 + 0.24, 0, 0.22, zf1 + 0.04, zc, "lime_s", "b")
    if not ped:
        return
    ap = 8.16
    e0, e1 = a0 - 0.24, a1 + 0.24
    lprism(t, pl, [(e0 + 0.06, zc), (e1 - 0.06, zc), (am, ap)], 0.0, 0.10, "lime_s")
    for (ea, eb) in ((e0, am), (e1, am)):
        za, zb = zc, ap
        lprism(t, pl, [(ea, za), (eb, zb), (eb, zb + 0.13), (ea, za + 0.13)], 0.0, 0.20, "lime_s")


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


def base_pieces(se):
    """Base moulding runs (r02): gaps at the end-face twin doors and, SE only, at the rear pavilion door and the
    Staff Entrance flight; continuous across the front pavilion, the NW rear pavilion and the NW stair bay."""
    p = [[(12.68, 9.18), (-3.38, 9.18), (-3.38, 10.04), (-15.56, 10.04), (-15.56, ED[1][1])],
         [(-15.56, ED[1][0]), (-15.56, ED[0][1])]]
    if se:
        p += [[(-15.56, ED[0][0]), (-15.56, -10.90), (-10.47, -10.90)],
              [(-8.47, -10.90), (-3.38, -10.90), (-3.38, -10.03)],
              [(1.10, -10.03), (12.68, -10.03)]]
    else:
        p.append([(-15.56, ED[0][0]), (-15.56, -10.90), (-3.38, -10.90), (-3.38, -10.03), (12.68, -10.03)])
    return p


def wing_mouldings(m, se=False):
    for piece in base_pieces(se):
        sweep(m, piece, False, P_BASE, "lime_s", caps=True)
    if se:  # water table stops at the Staff Entrance surround
        sweep(m, PATH[:-1] + [(WT_DOOR[0], -10.03)], False, P_WT, "lime_s", caps=False)
        sweep(m, [(WT_DOOR[1], -10.03), PATH[-1]], False, P_WT, "lime_s", caps=False)
    else:
        sweep(m, PATH, False, P_WT, "lime_s", caps=False)
    for prof in (P_BELT, P_BED, P_COR):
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
        wing_mouldings(Mirror(mould) if mirror else mould, se=not mirror)
    central(Ctx(mbs, False))
    objs = [build(mbs[k], M, coll, parent, merge=k in ("wall", "trim", "fr", "dr", "rail")) for k, _ in NAMES]
    objs.append(build(mould, M, coll, parent, merge=True))
    return [o for o in objs if o]
