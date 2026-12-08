"""Hovde Hall second pass: exterior part B (Rossen batch, 2026-12-07).

Central-block entablature and pediments, the six colossal smooth Corinthian columns, the loggia soffit, the grand
stair, the wing roofs (tile slopes to a membrane deck), the cross gable and rooftop units. Numbers follow
research/second_pass/buildings/hovde_hall/second_pass_findings.md; the stair layout and roof decks are estimates.
"""
import math
from build_hovde_hall_sp_lib import MB, box, Plane, lbox, lprism, sweep, dentils, lathe, loft, poly_out
from build_hovde_hall_sp_ext_a import Mirror, OF, beam, MC, ZCR

COLS = [13.19, 15.59, 18.14, 20.82, 23.37, 25.77]
CV = 13.05
SL = 0.3835  # front pediment rake (21 deg, front photos)
ZRK = 16.23  # r02: front raking-cornice underside at u 12.18, so the apex top is 19.55 (LiDAR 2018, research answer 7)

P_ARCH = [(0.0, 14.15), (0.03, 14.15), (0.03, 14.45), (0.05, 14.45), (0.05, 14.75), (0.08, 14.78), (0.08, 14.95),
          (0.0, 14.95)]
P_BED2 = [(0.0, 15.66), (0.045, 15.70), (0.045, 15.75), (0.0, 15.75)]
P_CORN = [(0.0, 16.05), (0.12, 16.05), (0.15, 16.10), (0.36, 16.14), (0.36, 16.40), (0.42, 16.45), (0.50, 16.58),
          (0.50, 16.67), (0.0, 16.67)]
# r02 rear entablature (LiDAR 2018 via research answer 7): architrave and frieze 14.45-15.40, bed moulding, dentils
# 15.48-15.70, cornice to the 16.13 ledge
P_ARCH_R = [(0.0, 14.45), (0.03, 14.45), (0.03, 14.62), (0.05, 14.62), (0.05, 14.80), (0.08, 14.82), (0.08, 14.95),
            (0.0, 14.95)]
P_BED2_R = [(0.0, 15.40), (0.045, 15.43), (0.045, 15.48), (0.0, 15.48)]
P_CORN_R = [(0.0, 15.70), (0.12, 15.70), (0.15, 15.73), (0.36, 15.76), (0.36, 15.94), (0.42, 15.98), (0.50, 16.07),
            (0.50, ZCR), (0.0, ZCR)]
PF = [(26.28, 6.6), (26.28, 13.45), (12.68, 13.45), (12.68, 6.6)]
PR = [(12.68, -6.6), (12.68, -10.47), (15.84, -10.47), (15.84, -11.07), (23.12, -11.07), (23.12, -10.47),
      (26.28, -10.47), (26.28, -6.6)]

ZE, ZD = 15.05, 17.30
EAVE = [(12.69, 9.58), (-2.98, 9.58), (-2.98, 10.44), (-15.96, 10.44), (-15.96, -11.30), (-2.98, -11.30),
        (-2.98, -10.43), (12.69, -10.43)]
DECK = [(12.69, 5.68), (-6.88, 5.68), (-6.88, 6.54), (-12.06, 6.54), (-12.06, -7.40), (-6.88, -7.40),
        (-6.88, -6.53), (12.69, -6.53)]

RH, TD, LD = 0.153, 0.33, 1.50
CHEEK = [(13.65, 4.28), (15.0, 4.28), (17.31, 3.056), (18.81, 3.056), (21.12, 1.832), (22.62, 1.832), (24.93, 0.608),
         (25.68, 0.608)]
HR = [(14.70, 3.68), (15.0, 3.68), (17.31, 2.456), (18.81, 2.456), (21.12, 1.232), (22.62, 1.232), (24.93, 0.0),
      (25.30, 0.0)]
PEDS = [(13.65, 14.40), (17.685, 18.435), (21.495, 22.245), (24.93, 25.68)]


def zr(u):
    """Underside line of the front raking cornice and of the roof slopes (symmetric about the portico axis)."""
    return ZRK + SL * (min(u, MC - u) - 12.18)


def interp(pts, v):
    if v <= pts[0][0]:
        return pts[0][1]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if v <= b:
            return zb if b - a < 1e-9 else za + (zb - za) * (v - a) / (b - a)
    return pts[-1][1]


# ---------------------------------------------------------------- entablature and pediments

def entablature(t):
    """Front entablature (PF, 14.15-16.67) and the r02 rear one (PR, 14.45-16.13, LiDAR 2018)."""
    box(t, 12.68, 26.28, 12.45, 13.45, 14.15, 16.67, "lime_s", "")
    for path, profs, (zd0, zd1) in ((PF, (P_ARCH, P_BED2, P_CORN), (15.75, 16.05)),
                                    (PR, (P_ARCH_R, P_BED2_R, P_CORN_R), (15.48, 15.70))):
        for prof in profs:
            sweep(t, path, False, prof, "lime_s", caps=True)
        outs = poly_out(path, False)
        for i in range(len(path) - 1):
            dentils(t, path[i], path[i + 1], outs[i], zd0, zd1, 0.12, 0.12, 0.24, "lime_s", 0.0, 0.14)


def acroterion(t, vface, osign):
    pl = Plane("v", vface, osign)
    z0 = zr(19.48) + 0.52
    lbox(t, pl, 19.16, 19.80, -0.22, 0.12, z0 - 0.12, z0 + 0.12, "lime_s", "")
    pts = [(19.22, z0 + 0.12), (19.74, z0 + 0.12)]
    for i in range(17):
        th = math.pi * i / 16
        r = 0.34 + 0.11 * (0.5 + 0.5 * math.cos(8 * th))
        pts.append((19.48 + r * math.cos(th), z0 + 0.30 + r * math.sin(th)))
    lprism(t, pl, [pts[1]] + pts[2:] + [pts[0]], -0.07, 0.07, "lime_c", back=True)


def oculus(t, pl, a, zc, rw, rh, ring=0.15, n=28):
    """Vertical oval oculus on the stepped rear tympanum (r02, research answer 7: glazed 0.75 x 1.05 m, ring
    1.05 x 1.35 m, four radial keystones, overall 1.20 x 1.55 m, centre z 17.40): moulded stone ring proud of the
    face, glazed field with a thin cross bar."""
    def ell(k, r0, r1):
        th = 2 * math.pi * k / n
        return (a + r0 * math.cos(th), zc + r1 * math.sin(th))
    for k in range(n):
        lprism(t, pl, [ell(k, rw, rh), ell(k + 1, rw, rh), ell(k + 1, rw + ring, rh + ring),
                       ell(k, rw + ring, rh + ring)], 0.0, 0.08, "lime_s")
    lprism(t, pl, [ell(k, rw, rh) for k in range(n)], 0.0, 0.012, "glass")
    lbox(t, pl, a - 0.02, a + 0.02, 0.012, 0.04, zc - rh, zc + rh, "frame", "b")
    lbox(t, pl, a - rw, a + rw, 0.012, 0.04, zc - 0.02, zc + 0.02, "frame", "b")
    for sg in (-1, 1):
        r0, r1 = rh - 0.02, rh + ring + 0.10
        lprism(t, pl, [(a - 0.10, zc + sg * r0), (a + 0.10, zc + sg * r0), (a + 0.13, zc + sg * r1),
                       (a - 0.13, zc + sg * r1)], 0.0, 0.12, "lime_c")
        r0, r1 = rw - 0.02, rw + ring + 0.075
        lprism(t, pl, [(a + sg * r0, zc - 0.10), (a + sg * r1, zc - 0.13), (a + sg * r1, zc + 0.13),
                       (a + sg * r0, zc + 0.10)], 0.0, 0.12, "lime_c")


def pediment(t, vface, osign, vmid, w, base, bump=None):
    """Pediment over a horizontal cornice whose top is `base` (r02): tympanum, two-layer raking cornice, modillions
    on a 0.24 m grid, acroterion; apex top zr(19.48) + 0.52 = 19.55 on both fronts (LiDAR 2018). Where `base` lies
    below the front rake line (rear, 16.13) the rake springs from the cornice corner, which makes it 21.7 deg (LiDAR
    22.7). `bump` = (u0, u1, dv) steps the tympanum and the rakes forward by dv over the rear projection, with the
    oval oculus on the stepped face (research answer 7)."""
    za = zr(19.48)
    z0c = min(base, ZRK)
    s = (za - z0c) / (19.48 - 12.18)

    def rk(u):
        return z0c + s * (min(u, MC - u) - 12.18)

    def tymp(p, u0, d0):
        ua = 12.18 + (base - z0c) / s
        if ua >= u0:
            poly = [(ua, base), (MC - ua, base), (19.48, za)]
        else:
            poly = [(u0, base), (MC - u0, base), (MC - u0, rk(u0)), (19.48, za), (u0, rk(u0))]
        lprism(t, p, poly, d0, 0.0, "lime")

    tymp(Plane("v", vface, osign), 12.70, -1.0)
    segs = [(12.18, 12.12, 19.48, vmid)]
    vstep = 0.0
    if bump:
        u0, u1, vstep = bump
        pb = Plane("v", vface + vstep * osign, osign)
        tymp(pb, u0, -vstep)
        oculus(t, pb, 19.48, 17.40, 0.375, 0.525)
        segs = [(12.18, 12.12, u0 + 0.02, vmid), (u0, u0, 19.48, vmid + vstep * osign)]
    for m in (t, Mirror(t)):
        for (ub, ub2, ue, vm) in segs:
            beam(m, (ub, vm, rk(ub)), (ue, vm, rk(ue)), w, 0.42, "lime_s")
            beam(m, (ub2, vm, rk(ub2)), (ue, vm, rk(ue)), w + 0.12, 0.10, "lime_s", lift=0.42)
        u = 12.86
        while u < 19.30:
            if rk(u) - 0.20 >= base:
                vf = vface + (vstep * osign if bump and u >= bump[0] else 0.0)
                d0, d1 = sorted((vf, vf + 0.12 * osign))
                box(m, u - 0.06, u + 0.06, d0, d1, rk(u) - 0.20, rk(u) + 0.02, "lime_s", "")
            u += 0.24
    acroterion(t, vface + (vstep + 0.10) * osign, osign)


def soffit(t):
    t.face([(13.28, 11.2, 14.27), (25.68, 11.2, 14.27), (25.68, 12.45, 14.27), (13.28, 12.45, 14.27)], "lime_s",
           (0, 0, -1))
    for (v0, v1) in ((11.2, 11.32), (11.765, 11.885), (12.33, 12.45)):
        box(t, 13.28, 25.68, v0, v1, 14.15, 14.27, "lime_s", "Zuv")
    for k in range(11):
        u = 13.28 + k * 1.24
        box(t, max(13.28, u - 0.06), min(25.68, u + 0.06), 11.2, 12.45, 14.15, 14.27, "lime_s", "ZvV")
        if k < 10:
            for vc in (11.5425, 12.1075):
                box(t, u + 0.52, u + 0.72, vc - 0.10, vc + 0.10, 14.22, 14.27, "lime_c", "Z")


# ---------------------------------------------------------------- columns

def column(c, cu, cv):
    box(c, cu - 0.6, cu + 0.6, cv - 0.6, cv + 0.6, 3.68, 3.99, "lime_s", "z")
    prof = [(0.58, 3.99), (0.58, 4.09), (0.555, 4.12), (0.50, 4.15), (0.50, 4.19), (0.535, 4.24), (0.535, 4.30),
            (0.49, 4.36), (0.47, 4.41), (0.46, 4.45)]
    for k in range(1, 9):
        z = 4.45 + (13.05 - 4.45) * k / 8
        f = max(0.0, (z - 7.32) / (13.05 - 7.32))
        prof.append((0.46 - 0.07 * f ** 1.4, z))
    prof += [(0.43, 13.07), (0.43, 13.13), (0.395, 13.15), (0.40, 13.40), (0.43, 13.65), (0.48, 13.85),
             (0.50, 13.95)]
    lathe(c, cu, cv, prof, 24, "lime_s", smooth=True, cap_top=True)
    for (z0, z1, rr, off) in ((13.15, 13.55, 0.41, 0.0), (13.36, 13.82, 0.45, math.pi / 8)):
        for k in range(8):
            a = off + k * math.pi / 4
            ca, sa = math.cos(a), math.sin(a)
            fr = OF(cu + ca * rr, cv + sa * rr, -sa, ca, ca, sa)
            lprism(c, fr, [(-0.10, z0), (0.10, z0), (0.12, z1 - 0.12), (0.0, z1), (-0.12, z1 - 0.12)], 0.0, 0.05,
                   "lime_c")
            lbox(c, fr, -0.05, 0.05, 0.03, 0.12, z1 - 0.10, z1 - 0.02, "lime_c", "")
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        fr = OF(cu + ca * 0.64, cv + sa * 0.64, -sa, ca, ca, sa)
        octo = [(0.11 * math.cos(i * math.pi / 4), 13.84 + 0.11 * math.sin(i * math.pi / 4)) for i in range(8)]
        lprism(c, fr, octo, -0.05, 0.05, "lime_c", back=True)
        lbox(c, OF(cu, cv, -sa, ca, ca, sa), -0.06, 0.06, 0.40, 0.62, 13.78, 13.95, "lime_c", "")
    box(c, cu - 0.58, cu + 0.58, cv - 0.58, cv + 0.58, 13.95, 14.15, "lime_s", "")


# ---------------------------------------------------------------- grand stair

def stair_segs():
    segs, z, v = [], 3.68, 15.0
    for f in range(3):
        for k in range(8):
            z = round(z - RH, 4)
            if k < 7:
                segs.append((v, v + TD, z))
                v += TD
        if f < 2:
            segs.append((v, v + LD, z))
            v += LD
    return segs


def step_top(segs, v):
    if v < 15.0:
        return 3.68
    for (v0, v1, z) in segs:
        if v0 <= v < v1:
            return z
    return 0.0


def stair(s, r):
    box(s, 12.68, 26.28, 11.2, 12.45, 0.0, 3.99, "step", "zv")
    box(s, 12.58, 26.38, 12.45, 15.0, 0.0, 3.68, "step", "z")
    segs = stair_segs()
    for (v0, v1, z) in segs:
        box(s, 13.18, 25.78, v0, v1, 0.0, z, "step", "zuUv")
        box(s, 13.18, 25.78, v1, v1 + 0.03, z - 0.04, z, "step", "uUv")
    for m, rm in ((s, r), (Mirror(s), Mirror(r))):
        pl = Plane("u", 13.18, -1)
        for (a, za), (b, zb) in zip(CHEEK, CHEEK[1:]):
            lprism(m, pl, [(a, 0.0), (b, 0.0), (b, zb), (a, za)], 0.0, 0.6, "lime_s", back=True)
        for (a, b) in PEDS:
            zt = max(interp(CHEEK, a), interp(CHEEK, b)) + 0.66
            box(m, 12.505, 13.255, a, b, 0.0, zt, "lime_s", "z")
            box(m, 12.455, 13.305, a - 0.05, b + 0.05, zt, zt + 0.09, "lime_s", "")
            box(m, 12.545, 13.215, a + 0.04, b - 0.04, zt + 0.09, zt + 0.16, "lime_s", "z")
        vv = PEDS[0][1] + 0.10
        while vv < PEDS[-1][0] - 0.06:
            if not any(a - 0.03 < vv < b + 0.03 for a, b in PEDS):
                zt = interp(CHEEK, vv)
                box(rm, 12.865, 12.895, vv - 0.015, vv + 0.015, zt, zt + 0.55, "rail_white", "z")
            vv += 0.15
        rp = [(PEDS[0][1], CHEEK[1][1])] + CHEEK[1:-1]  # top rail from the first to the last pedestal
        for (a, za), (b, zb) in zip(rp, rp[1:]):
            beam(rm, (12.88, a, za), (12.88, b, zb), 0.07, 0.05, "rail_white", lift=0.55)
    for u in (18.13, 20.83):
        for (a, za), (b, zb) in zip(HR, HR[1:]):
            beam(r, (u, a, za), (u, b, zb), 0.05, 0.05, "metal", lift=0.92)
        vv = HR[0][0] + 0.05
        while vv < HR[-1][0]:
            zb = step_top(segs, vv)
            box(r, u - 0.02, u + 0.02, vv - 0.02, vv + 0.02, zb, interp(HR, vv) + 0.92, "metal", "z")
            vv += 1.17


# ---------------------------------------------------------------- roofs

def wing_roof(t, d, rid):
    loft(t, [(p[0], p[1], ZE) for p in EAVE], [(p[0], p[1], ZD) for p in DECK], "tile", 1.0)
    d.face([(p[0], p[1], ZD) for p in DECK], "membrane", (0, 0, 1))
    for i in (2, 3, 4, 5):
        beam(rid, (EAVE[i][0], EAVE[i][1], ZE), (DECK[i][0], DECK[i][1], ZD), 0.24, 0.11, "ridge", lift=-0.04)
    for i in range(len(DECK) - 1):
        a, b = DECK[i], DECK[i + 1]
        beam(rid, (a[0], a[1], ZD), (b[0], b[1], ZD), 0.12, 0.08, "metal", lift=-0.02)


def gable(t, rid):
    """Central gable roof, r02: lowered with the pediments (eave tiles 16.36-16.66 at u 12.10; research answer 7 gives
    16.40-16.55 at the rear corner), ridge top about 19.56."""
    for m in (t, Mirror(t)):
        beam(m, (12.10, 1.49, zr(12.10)), (19.48, 1.49, zr(19.48)), 23.92, 0.30, "tile", lift=0.16)
    za = zr(19.48) + 0.46
    beam(rid, (19.48, -10.47, za), (19.48, 13.45, za), 0.32, 0.14, "ridge", lift=-0.07)


def rooftop_unit(m, cu, cv):
    box(m, cu - 1.30, cu + 1.30, cv - 0.90, cv + 0.90, ZD, ZD + 0.12, "metal", "z")
    box(m, cu - 1.20, cu + 1.20, cv - 0.80, cv + 0.80, ZD + 0.12, ZD + 1.00, "unit", "z")
    for k in range(6):
        z = ZD + 0.25 + k * 0.11
        box(m, cu - 1.10, cu - 0.10, cv - 0.82, cv - 0.80, z, z + 0.04, "metal", "Vz")
    lathe(m, cu + 0.55, cv, [(0.42, ZD + 1.00), (0.42, ZD + 1.12), (0.38, ZD + 1.14)], 16, "metal", smooth=False,
          cap_top=True)


# ---------------------------------------------------------------- build

def build_exterior_b(M, coll, parent, build):
    ent, col, st = MB("HOVD2_Entablature_Pediments"), MB("HOVD2_Portico_Columns"), MB("HOVD2_Grand_Stair")
    rl, roof, deck = MB("HOVD2_Stair_Railings"), MB("HOVD2_Roof_Tiles"), MB("HOVD2_Roof_Decks")
    rid, un = MB("HOVD2_Roof_Ridges_Flashing"), MB("HOVD2_Rooftop_Units")
    entablature(ent)
    pediment(ent, 13.45, 1, 13.22, 1.54, 16.67)
    pediment(ent, -10.47, -1, -10.37, 1.00, ZCR, bump=(15.84, 23.12, 0.60))
    soffit(ent)
    for cu in COLS:
        column(col, cu, CV)
    stair(st, rl)
    for mirror in (False, True):
        wing_roof(Mirror(roof) if mirror else roof, Mirror(deck) if mirror else deck, Mirror(rid) if mirror else rid)
    for cu in (-5.0, 10.0, 40.0, 45.0):  # not mirrored: the deck units are not symmetric
        rooftop_unit(un, cu, -2.5)
    gable(roof, rid)
    out = []
    for mb, mg in ((ent, True), (col, False), (st, True), (rl, True), (roof, True), (deck, False), (rid, True),
                   (un, False)):
        o = build(mb, M, coll, parent, merge=mg)
        if o:
            out.append(o)
    return out
