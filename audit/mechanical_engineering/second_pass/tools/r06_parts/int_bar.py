# ======================================================================== r03 interior: 1932 bar (BAR frame: a = u, b = v)
# Levels from the r03 window rows (slab bottom >= head, floor top <= sill - 0.35): G 0.05, F1 3.45, F2 7.9; r04: F3
# 11.85 and attic 15.45 (I22 2022 section floor-to-floor estimate; F3 slab directly over the F2 heads). Double-loaded corridor b 8.975-11.325; rooms split on the 3.4911 m bay piers. Evidence: 2025 Purdue
# evacuation plans p12-p15 (corridor, portal switch-back stair and elevator on every floor, room numbers) and the 2015
# MSKTD space plans p42-p47 (bar rooms at the Gatewood junction); room uses and sizes elsewhere are estimates
# (interior_layout.md).
BAR_LV = [(0.05, None), (3.45, 3.0), (7.9, 7.25), (11.85, 11.5), (15.45, 15.1)]
BAR_CEIL = [3.0, 7.25, 11.5, 15.1]
BM0, BM1, BC0, BC1 = 0.35, 8.825, 11.475, 19.2   # mall-side and court-side room depths (b)
CORR = (8.975, 11.325)
END_A = 62.29   # r04: corridor and mall-side rooms end on the NE pier pair (r03's EK(18) line cut the 64.05 window)
END_C = 1.7 + 3.4911 * 18   # 64.54: court-side rooms keep the r03 pier line; the NE end room runs the full depth
ST1, ST1_LV = (12.3, 11.55, 15.55, 19.1), [0.05, 3.45, 7.9, 11.85, 15.45]
HALL = (52.2, 55.9)   # portal stair hall (p12-p15) between wall lines: H1 52.275-54.0, divider 54.0-54.1, H2 54.1-55.825
OUT_F1 = [(0.35, 0.35), (52.275, 0.35), (52.275, 8.52), (54.05, 8.52), (54.05, 4.6), (55.825, 4.6), (55.825, 0.35),
          (69.38, 0.35), (69.38, 19.2), (0.35, 19.2)]   # F1: notch over the G->F1 flight, F1 landing on the east half
ELEV = (46.3, 49.6, 3.6)   # elevator shaft a0, a1 and back wall b (p12-p15 'Elev.' beside the portal stair)
FLANK_U = (54.07 - 3.63, 54.07 + 3.63)   # r04: portal flanking window centres (build_1932: s_pc -/+ 3.63)


def EK(k):
    return 1.7 + 3.4911 * k


def PK(j):
    """r04 mall-side piers between the ANSWER 10 window bays (centres 1.93 + 3.515 k): partitions on the mall side
    land on these (and on the pavilion piers 49.22 / 58.92 and the NE pier 62.29), never across a window."""
    return 3.6875 + 3.515 * j


def offices(a0, a1, kind="office", K=EK):
    e = [a0] + [K(k) for k in range(0, 20) if a0 + 1.5 < K(k) < a1 - 1.5] + [a1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


# r04: mall-side rooms re-cut on PK (the r03 EK lines crossed the r04 mall windows at 19.16, 29.63, 40.10, 57.48 and
# 64.54); F1 1057 (I32/I42) and its SW twin are sage-green collaboration rooms
M_ROOMS = {
    0: [(0.35, PK(5), "lab"), (PK(5), PK(11), "lab"), (PK(11), 46.3, "lab"), (46.3, 49.6, "elev"), (49.6, 52.2, "office"),
        (52.2, 55.9, "hall"), (55.9, 58.92, "office"), (58.92, END_A, "lab")],
    1: offices(0.35, PK(5), K=PK) + [(PK(5), PK(8), "class"), (PK(8), PK(11), "class"), (PK(11), 46.3, "class"),
                                     (46.3, 49.6, "elev"), (49.6, 52.2, "collab"), (52.2, 55.9, "hall"),
                                     (55.9, 58.92, "collab"), (58.92, END_A, "office")],
    2: offices(0.35, PK(8), K=PK) + [(PK(8), PK(11), "class"), (PK(11), 46.3, "class"), (46.3, 49.6, "elev"),
                                     (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 58.92, "office"),
                                     (58.92, END_A, "office")],
    3: offices(0.35, PK(5), K=PK) + [(PK(5), PK(8), "class"), (PK(8), 46.3, "complab"), (46.3, 49.6, "elev"),
                                     (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 58.92, "office"),
                                     (58.92, END_A, "office")],
}
# r04 (research REQ 12g): no second court stair - its bay EK(12)-EK(13) is a closed shaft / custodial room. F1 court
# side per the lead's I11 sequence, snapped to the court piers (the lead's u values run ~1.2-1.5 m higher than this
# model's exterior-tied grid): ST1, class 1006, class 1012, 3D print lab 1020/1022, connector 1023 toward the 1929
# wing, restroom core 1062/1064 with the I40 navy alcove at its NE corner, then the class behind the donor wall
# (door moved past the donor wall: optional 4th item = door centre) and the offices.
C_ROOMS = {
    0: [(0.35, EK(3), "lab"), (EK(3), EK(4), "stair"), (EK(4), EK(7), "lab"), (EK(7), EK(12), "lab"),
        (EK(12), EK(13), "shaft"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), END_C, "lab")],
    1: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(6), "class"), (EK(6), EK(9), "class"),
                               (EK(9), EK(11), "lab"), (EK(11), EK(12), "corr"), (EK(12), EK(15), "core"),
                               (EK(15), EK(17), "class", EK(17) - 1.0)] + offices(EK(17), END_C),
    2: [(0.35, EK(3), "class"), (EK(3), EK(4), "stair")] + offices(EK(4), EK(7)) + [(EK(7), EK(10), "class")] +
       offices(EK(10), EK(12)) + [(EK(12), EK(13), "shaft"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest")] +
       offices(EK(15), END_C),
    3: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(7), "class")] + offices(EK(7), EK(12)) +
       [(EK(12), EK(13), "shaft"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), EK(17), "class")] +
       offices(EK(17), END_C),
}
END_ROOM = {0: "lab", 1: "class", 2: "class", 3: "complab"}


def pwall(mb, F, a0, b0, a1, b1, z0, z1, holes=(), doors=(), mat="int_wall", th=0.15, dh=2.2, dw=1.0,
          dmat="door", fmat="frame", lite=None, fronts=(), pair=False, wins=()):
    """Partition on an axis line of F with cased open passages (holes: (s0, s1, za, zb)) and leafed doors.
    r04 (I28): dmat / fmat = leaf and frame materials; lite = (width, z_lo, z_hi) vision lite centred in each leaf;
    fronts = (s0, s1) storefront spans (glass to 2.75 on 1.2 m mullions, frosted film band 0.9-1.8)."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    c = (b0 + b1) / 2 if along_a else (a0 + a1) / 2

    def bx(m, sa, sb, d0, d1, za, zb):
        if along_a:
            F.box(mb, m, sa, c + d0, sb, c + d1, za, zb)
        else:
            F.box(mb, m, c + d0, sa, c + d1, sb, za, zb)

    H = [(max(s0, h0), min(s1, h1), max(z0, za), min(z1, zb)) for h0, h1, za, zb in holes
         if h1 > s0 + 0.01 and h0 < s1 - 0.01]
    D = [d for d in doors if s0 + 0.05 <= d - dw / 2 and d + dw / 2 <= s1 - 0.05 and
         not any(h0 - 0.1 < d + dw / 2 and d - dw / 2 < h1 + 0.1 for h0, h1, _, _ in H)]
    SF = [(f0, f1) for f0, f1 in fronts if s0 + 0.05 <= f0 and f1 <= s1 - 0.05 and f1 - f0 > 0.6 and
          not any(f0 - 0.1 < d + dw / 2 and d - dw / 2 < f1 + 0.1 for d in D) and
          not any(h0 - 0.1 < f1 and f0 < h1 + 0.1 for h0, h1, _, _ in H)]
    # r04 (I35): interior windows (s0, s1, sill, head above z0), glazed and framed in fmat on four sides
    W = [(w0, w1, z0 + wa, min(z1 - 0.05, z0 + wb)) for w0, w1, wa, wb in wins if s0 + 0.05 <= w0 and w1 <= s1 - 0.05]
    zt = min(z1, z0 + dh)
    zs = min(z1, z0 + 2.75)
    for (sa, sb, za, zb) in rect_fill(s0, s1, z0, z1, H + [(d - dw / 2, d + dw / 2, z0, zt) for d in D] +
                                      [(f0, f1, z0, zs) for f0, f1 in SF] + W):
        bx(mat, sa, sb, -th / 2, th / 2, za, zb)
    e = th / 2 + 0.012
    for w0, w1, za, zb in W:
        bx("rail_glass", w0, w1, -0.006, 0.006, za, zb)
        for s in (w0, w1 - 0.05):
            bx(fmat, s, s + 0.05, -e, e, za, zb)
        for zz in (za, zb - 0.05):
            bx(fmat, w0, w1, -e, e, zz, zz + 0.05)
    for h0, h1, za, zb in H:
        for s in (h0, h1 - 0.05):
            bx("frame", s, s + 0.05, -e, e, za, zb)
        if zb < z1 - 0.01:
            bx("frame", h0, h1, -e, e, zb - 0.05, zb)
    for d in D:
        # pair=True: double door, two leaves meeting at d, each with its own centred lite
        leaves = ([(d - dw / 2 + 0.04, d - 0.005), (d + 0.005, d + dw / 2 - 0.04)] if pair else
                  [(d - dw / 2 + 0.04, d + dw / 2 - 0.04)])
        for l0, l1 in leaves:
            lc, lw = (l0 + l1) / 2, (min(lite[0], l1 - l0 - 0.2) if lite else 0.0)
            cut = [(lc - lw / 2, lc + lw / 2, z0 + lite[1], min(zt - 0.2, z0 + lite[2]))] if lw > 0.05 else []
            for (sa, sb, za, zb) in rect_fill(l0, l1, z0, zt - 0.04, cut):
                bx(dmat, sa, sb, -0.022, 0.022, za, zb)
            for (sa, sb, za, zb) in cut:
                bx("rail_glass", sa, sb, -0.006, 0.006, za, zb)
        for s in (d - dw / 2, d + dw / 2 - 0.05):
            bx(fmat, s, s + 0.05, -e, e, z0, zt)
        bx(fmat, d - dw / 2, d + dw / 2, -e, e, zt - 0.05, zt)
    for f0, f1 in SF:
        n = max(1, int(round((f1 - f0) / 1.2)))
        bx("rail_glass", f0, f1, -0.006, 0.006, z0 + 0.1, zs - 0.05)
        bx("frost", f0, f1, -0.009, 0.009, z0 + 0.9, z0 + 1.8)
        for k in range(n + 1):
            s = f0 + (f1 - f0 - 0.05) * k / n
            bx(fmat, s, s + 0.05, -e, e, z0, zs)
        bx(fmat, f0, f1, -e, e, z0, z0 + 0.1)
        bx(fmat, f0, f1, -e, e, zs - 0.05, zs)


def party(mb, A, t, out, u0, u1, z0, z1, m_out, m_in, wins=(), cased=()):
    """Party wall that replaces the hidden part of an exterior wall (same 0.35 m slot as the facade wall):
    outer half m_out, inner half m_in; wins = facade-style windows (old court windows kept inside the atrium)."""
    inw = -out
    for (a, b, za, zb) in rect_fill(u0, u1, z0, z1, [h[:4] for h in list(wins) + list(cased)]):
        mb.box(m_out, A + t * a, t, inw, b - a, 0.175, za, zb)
        mb.box(m_in, A + t * a + inw * 0.175, t, inw, b - a, 0.175, za, zb)
    for h in wins:
        window(mb, A, t, out, h[0], h[1], h[2], h[3], h[4], h[5])
    for (a, b, za, zb) in cased:
        for s in (a, b - 0.06):
            mb.box("frame", A + t * s - inw * 0.01, t, inw, 0.06, 0.37, za, zb)
        mb.box("frame", A + t * a - inw * 0.01, t, inw, b - a, 0.37, zb - 0.06, zb)


def _edge(p0, p1):
    A, B = Vector(p0), Vector(p1)
    L = (B - A).length
    t = (B - A) / L
    return A, t, Vector((t.y, -t.x)), L


def labroom(mb, F, a0, b0, a1, b1, z, machines=False):
    la, lb = a1 - a0, b1 - b0
    blen = min(3.2, la - 2.2)
    if blen < 1.2 or lb < 2.6:
        return
    nb = max(1, int((la - 1.6) / (blen + 1.2)))
    rows = max(1, int((lb - 1.8) / 2.4))
    for j in range(rows):
        cb = b0 + 1.1 + (lb - 2.2) * (j + 0.5) / rows
        for i in range(nb):
            ca = a0 + 0.8 + (la - 1.6) * (i + 0.5) / nb
            if machines and (i + j) % 2:
                machine(mb, F, ca - 0.8, cb - 0.6, 1.6, 1.2, z)
            else:
                bench(mb, F, ca - blen / 2, cb - 0.45, blen, 0.9, z)


def restroom(mb, F, a0, b0, a1, b1, z):
    """Toilet stalls along the a0 wall, vanity along the a1 wall."""
    n = max(1, int((b1 - b0 - 2.0) / 0.95))
    for k in range(n + 1):
        b = b0 + 1.2 + 0.95 * k
        F.box(mb, "int_white", a0, b - 0.015, a0 + 1.5, b + 0.015, z + 0.3, z + 2.0)
    F.box(mb, "int_white", a0 + 1.47, b0 + 1.2, a0 + 1.5, b0 + 1.2 + 0.95 * n, z + 0.3, z + 2.0)
    F.box(mb, "furn_dark", a1 - 0.55, b0 + 1.0, a1 - 0.1, b1 - 1.0, z, z + 0.8)
    F.box(mb, "lab_top", a1 - 0.6, b0 + 1.0, a1 - 0.05, b1 - 1.0, z + 0.8, z + 0.86)


def room_fill(mb, F, kind, a0, b0, a1, b1, z, win, front="-a", bspan=None):
    if a1 - a0 < 2.0 or b1 - b0 < 2.0:
        return
    if kind == "office":
        office(mb, F, a0, b0, a1, b1, z, win)
    elif kind in ("class", "complab"):
        classroom(mb, F, a0, b0, a1, b1, z, front=front, bspan=bspan)
    elif kind == "lab":
        labroom(mb, F, a0, b0, a1, b1, z, machines=z < 1.0)
    elif kind == "rest":
        restroom(mb, F, a0, b0, a1, b1, z)
    elif kind == "collab":
        collab(mb, F, a0, b0, a1, b1, z)


def elev_door(mb, F, ca, z0):
    """Stainless two-leaf elevator door in the corridor wall (b 8.9) with a dark centre seam."""
    F.box(mb, "lab_base", ca - 0.55, 8.88, ca + 0.55, 8.92, z0, z0 + 2.15)
    F.box(mb, "metal_dark", ca - 0.01, 8.865, ca + 0.01, 8.935, z0, z0 + 2.15)


def _solid(mb, mat, v):
    """Closed 8-vertex prism (v0-v3 a loop on one side, v4-v7 the matching loop); faces wound outward."""
    o = Vector((0.0, 0.0, 0.0))
    c = sum((Vector(p) for p in v), o) / 8.0
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        q = [Vector(v[i]) for i in f]
        n = (q[1] - q[0]).cross(q[2] - q[0])
        mb.poly(mat, q if n.dot(sum(q, o) / 4.0 - c) >= 0 else q[::-1])


def sband(mb, F, mat, a0, a1, bs, zs, be, ze, lo, hi):
    """Sloped band across a0..a1 of frame F following a flight from (bs, zs) to (be, ze), from lo to hi above it."""
    v = []
    for a in (a0, a1):
        v += [(*F.p(a, bs), zs + lo), (*F.p(a, be), ze + lo), (*F.p(a, be), ze + hi), (*F.p(a, bs), zs + hi)]
    _solid(mb, mat, v)


def portal_hall(mb):
    """1932 main stair hall behind the portal (2025 evacuation plans p12-p15: switch-back stair G-F3 beside the
    elevator). G: vestibule screen at b 1.9; H1 (west half) G->F1 straight run with a half landing, H2 (east half)
    passage to the corridor. F1->F3: switch-backs with half landings at the facade (behind the solid name panel and
    the solid upper wall); r04: open well with raked glass guards per I27 (r03 had a solid divider wall). Positions
    fitted to the portal."""
    F = BAR
    z0, z1 = 0.05, 3.45
    F.box(mb, "terrazzo", 52.275, 0.35, 55.825, 8.825, z0, z0 + 0.008, skip=("bottom",))
    pwall(mb, F, 52.2, 1.9, 55.9, 1.9, z0, 3.0, doors=(53.2, 54.9), dh=2.6)
    flight(mb, F, 52.275, 2.5, 54.0, 4.92, z0, 1.75)
    F.box(mb, "int_white", 52.275, 4.92, 54.0, 6.0, 1.45, 1.75, fm={"top": "terrazzo"})
    flight(mb, F, 52.275, 6.0, 54.0, 8.52, 1.75, z1)
    F.box(mb, "int_wall", 54.0, 1.9, 54.1, 8.52, z0, z1)       # G: run / passage divider (closes the soffit)
    F.box(mb, "int_wall", 54.0, 8.52, 54.1, 8.825, z0, 3.0)
    for zl, zm, zh in ((z1, 4.95, 7.9), (7.9, 9.875, 11.85)):   # H2 rises toward the facade, H1 back
        hs = 4.6 if zl < 4.0 else 7.2
        flight(mb, F, 54.1, 1.65, 55.825, hs, zl, zm, rev=True)
        F.box(mb, "int_white", 52.275, 0.45, 55.825, 1.65, zm - 0.3, zm, fm={"top": "terrazzo"})
        flight(mb, F, 52.275, 1.65, 54.0, 7.2, zm, zh)
        # r04 (I27): open well instead of the r03 divider wall - white steel stringers, raked glass guards with a
        # wood handrail on the well edge of each flight, stainless wall rails (I27 shows the glass guard between flights)
        for (bs, zs, be, ze), d in (((1.65, zm, 7.2, zh), -1.0), ((hs, zl, 1.65, zm), 1.0)):
            ae, ag = 54.05 + 0.05 * d, 54.05 + 0.015 * d
            sband(mb, F, "int_white", ae, ae - 0.02 * d, bs, zs, be, ze, -0.45, 0.22)
            sband(mb, F, "rail_glass", ag - 0.01, ag + 0.01, bs, zs, be, ze, 0.05, 1.01)
            sband(mb, F, "wood", ag - 0.03, ag + 0.03, bs, zs, be, ze, 1.01, 1.07)
            aw = 52.345 if d < 0 else 55.755
            sband(mb, F, "steel", aw - 0.02, aw + 0.02, bs, zs, be, ze, 0.88, 0.92)
    seg_rail(mb, F.p(54.05, 4.6), F.p(54.05, 8.52), z1)       # F1 landing edge over the G->F1 run
    seg_rail(mb, F.p(54.1, 7.2), F.p(55.825, 7.2), 11.85)     # F3 edge over the H2 flight
    lights(mb, F, 52.4, 0.6, 55.7, 8.6, 15.1, sa=1.65, sb=2.6)
    lights(mb, F, 52.4, 0.5, 55.7, 1.6, 4.65, sa=1.65, sb=1.1)   # vestibule, under the F1->F2 landing
    lights(mb, F, 54.2, 4.7, 55.6, 8.4, 3.0, sa=1.4, sb=1.8)     # G passage under the F1 landing
    for zc in (7.25, 11.5):                                       # landing strips at F1 and F2
        lights(mb, F, 52.4, 7.35, 55.7, 8.7, zc, sa=1.65, sb=1.3)


def corridor_finish(mb, F, z0, z1, a0=0.35, a1=END_A - 0.075):
    """r04 (I38 G and I40 F1, post-2025 photos of the bar corridors): grey checkerboard terrazzo in 3 ft squares on
    the corridor axis (square size an estimate), white 2x2 lay-in ceiling with transverse linear LED slots about
    every 2.4 m. (The r04 draft's resilient floor with inlay bands came from I28, which is the 1929 corridor.)"""
    b0, b1 = CORR
    F.box(mb, "terrazzo_check", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
    F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    n = max(1, int((a1 - a0) / 2.44))
    for k in range(n):
        ca = a0 + (a1 - a0) * (k + 0.5) / n
        F.box(mb, "led_slot", ca - 0.05, b0 + 0.3, ca + 0.05, b1 - 0.3, z1 - 0.017, z1 - 0.012, skip=("top",))


def corridor_i28(mb, F, z0, z1, a0=0.35, a1=END_A - 0.075):
    """r06 (review_r05 I5; I28 = MSKTD 'bar corridor' photo): pale sheet vinyl with dark grey accent stripes
    across the corridor about every 7 m, white lay-in ceiling with linear LED slots (stripe pitch is an estimate)."""
    b0, b1 = CORR
    F.box(mb, "vinyl_corr", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
    for k in range(int((a1 - a0) / 7.0)):
        ac = a0 + 3.5 + 7.0 * k
        F.box(mb, "inlay_dark", ac - 0.15, b0, ac + 0.15, b1, z0 + 0.008, z0 + 0.011, skip=("bottom",))
    F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    n = max(1, int((a1 - a0) / 2.44))
    for k in range(n):
        ca = a0 + (a1 - a0) * (k + 0.5) / n
        F.box(mb, "led_slot", ca - 0.6, b0 + 0.9, ca + 0.6, b1 - 0.9, z1 - 0.017, z1 - 0.012, skip=("top",))


def oak_pair(mb, F, d, b, z0, w=1.84, h=2.3):
    """r06: wood double door with tall narrow vision lites in a cased opening on wall line b (I28)."""
    for l0, l1 in ((d - w / 2 + 0.05, d - 0.005), (d + 0.005, d + w / 2 - 0.05)):
        lc = (l0 + l1) / 2
        for (sa, sb, za, zb) in rect_fill(l0, l1, z0, z0 + h - 0.05, [(lc - 0.12, lc + 0.12, z0 + 0.9, z0 + 1.95)]):
            F.box(mb, "oak_door", sa, b - 0.022, sb, b + 0.022, za, zb)
        F.box(mb, "rail_glass", lc - 0.12, b - 0.006, lc + 0.12, b + 0.006, z0 + 0.9, z0 + 1.95)
        F.box(mb, "steel", lc + (0.25 if lc < d else -0.29), b - 0.06, lc + (0.29 if lc < d else -0.25), b + 0.06,
              z0 + 0.95, z0 + 1.05)


def build_bar_interior(mb):
    F = BAR
    # ---- floor plates (vinyl over a tiled ceiling; concrete ground floor and attic)
    for i, (zt, zb) in enumerate(BAR_LV):
        if i == 0:
            plate(mb, F, rect(0.35, 0.35, 69.38, 19.2), [], zt, 0.05, "concrete", None, None)
            continue
        holes = [rect(ST1[0], ST1[1] + 1.3, ST1[2], ST1[3])]
        if i <= 3:   # the elevator shaft runs G-F3 (r04 REQ 12g: no second court stair ST2)
            holes += [rect(ELEV[0] + 0.075, ELEV[2] + 0.075, ELEV[1] - 0.075, 8.825)]
        if i in (2, 3):   # portal stair hall (F1 has the OUT_F1 notch)
            holes.append(rect(HALL[0] + 0.075, 0.45, HALL[1] - 0.075, 7.2))
        out_i = OUT_F1 if i == 1 else rect(0.35, 0.35, 69.38, 19.2)
        if i == 2:   # r04 (REQ 12a): slots in the F2 slab edge behind the flanking windows (sill 7.37 < floor 7.9)
            out_i = [(0.35, 0.35)] + [p for c in FLANK_U for p in ((c - 0.45, 0.35), (c - 0.45, 0.95),
                                                                     (c + 0.45, 0.95), (c + 0.45, 0.35))] + \
                [(69.38, 0.35), (69.38, 19.2), (0.35, 19.2)]
        plate(mb, F, out_i, holes, zt, zt - zb,
              "concrete" if i == 4 else "vinyl", "ceil_bar")
    # ---- floors G..F3: corridor, rooms, partitions, lights
    for i in range(4):
        z0, z1 = BAR_LV[i][0], BAR_CEIL[i]
        if i >= 2:
            corridor_i28(mb, F, z0, z1)
        else:
            corridor_finish(mb, F, z0, z1)
        for rooms, (b0, b1), bw, win, ae in ((M_ROOMS[i], (BM0, BM1), 8.9, "-b", END_A),
                                             (C_ROOMS[i], (BC0, BC1), 11.4, "+b", END_C)):
            doors, holes, fronts, pairs = [], [], [], []
            i28 = i >= 2   # r06 (review_r05 I5, I28 msktd_v17_bar_corridor): renovated F2 / F3 bar corridors
            for room in rooms:
                a0, a1, kind = room[:3]
                if kind == "hall":   # G: passage on the east half; F1-F3: landings open to the corridor
                    holes.append((54.15, 55.75, z0, z0 + 2.6) if i == 0 else (HALL[0] + 0.1, HALL[1] - 0.1, z0, z0 + 2.75))
                elif kind == "elev":   # shaft b 3.6-8.825 with doors on the corridor, small office at the facade
                    holes.append((a0 + 1.1, a1 - 1.1, z0, z0 + 2.15))
                    elev_door(mb, F, (a0 + a1) / 2, z0)
                    wall(mb, F, a0, ELEV[2], a1, ELEV[2], z0, z1)
                    room_fill(mb, F, "office", a0 + 0.075, b0, a1 - 0.075, ELEV[2] - 0.075, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, ELEV[2] - 0.4, z1)
                elif kind == "stair":
                    doors.append((a0 + a1) / 2)
                elif kind == "corr":   # r04 (REQ 12g): connector 1023 toward the 1929 wing
                    holes.append((a0 + 0.1, a1 - 0.1, z0, z0 + 2.6))
                    connector_1023(mb, F, a0, b0, a1, b1, z0, z1)
                elif kind == "core":   # r04 (REQ 12g): restroom core 1062 / 1064, open navy alcove at the NE corner
                    holes.append((a1 - 1.75, a1 - 0.075, z0, z0 + 2.75))
                    core_f1(mb, F, a0, b0, a1, b1, z0, z1)
                elif i28 and kind in ("class", "complab", "lab") and a1 - a0 > 5.0 and a1 < END_A - 0.5:
                    # r06: glazed storefront with frosted band and a wood double door (I28; spans are estimates)
                    dcen = a0 + 1.35
                    holes.append((dcen - 0.92, dcen + 0.92, z0, z0 + 2.3))
                    pairs.append(dcen)
                    fronts.append((dcen + 1.2, min(a1 - 0.45, dcen + 1.2 + 4.8)))
                    room_fill(mb, F, kind, a0 + 0.075, b0, a1 - 0.075, b1, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, b1 - 0.4, z1)
                else:
                    # r04: doors stay inside the corridor (it ends at END_A; the last court room runs to END_C)
                    doors.append(room[3] if len(room) > 3 else
                                 min(a0 + 1.0 if a1 - a0 > 2.6 else (a0 + a1) / 2, END_A - 0.65))
                    room_fill(mb, F, kind, a0 + 0.075, b0, a1 - 0.075, b1, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, b1 - 0.4, z1)
            pwall(mb, F, 0.35, bw, ae, bw, z0, z1, holes=holes, doors=doors, dmat="oak_door", fmat="frame_grey",
                  lite=(0.3, 0.55, 1.95), mat="int_white" if i28 else "int_wall", fronts=fronts)
            for dcen in pairs:
                oak_pair(mb, F, dcen, bw, z0)
            for r0, r1 in zip(rooms, rooms[1:]):
                wall(mb, F, r1[0], b0, r1[0], b1, z0, z1, doors=(2.0,) if r0[2] == "elev" else ())
        # r04: NE end room - mall side from the NE pier (END_A), court side from the r03 pier line (END_C)
        wall(mb, F, END_A, 0.35, END_A, 11.475, z0, z1, doors=(10.15,))
        wall(mb, F, END_C, 11.475, END_C, 19.2, z0, z1)
        # board on the solid court-wall stretch past the last court window (65.41-67.15), not over the glass
        room_fill(mb, F, END_ROOM[i], END_C + 0.075, 0.35, 69.38, 19.2, z0, "+a", front="+b", bspan=(67.45, 69.15))
        lights(mb, F, END_A + 0.4, 0.75, 69.0, 11.0, z1)
        lights(mb, F, END_C + 0.4, 11.9, 69.0, 18.8, z1)
    bar_features(mb)
    for c in FLANK_U:   # glass guard and steel cap on the F2 window slots
        F.box(mb, "rail_glass", c - 0.45, 0.945, c + 0.45, 0.955, 7.9, 8.9)
        F.box(mb, "steel", c - 0.45, 0.93, c + 0.45, 0.97, 8.9, 8.94)
    # ---- stairs (switch-back, court side; r04 REQ 12g: ST1 only, no second court stair) and the portal stair hall
    for (a0, b0, a1, b1), lv in ((ST1, ST1_LV),):
        ustair(mb, F, a0, b0, a1, b1, lv)
        seg_rail(mb, F.p(a0, b0 + 1.3), F.p((a0 + a1) / 2, b0 + 1.3), lv[-1])
    portal_hall(mb)
    # ---- attic: air handlers on the attic floor, a few service lights under the roof crown
    for a in (20.0, 34.0, 48.0):
        machine(mb, F, a, 7.5, 2.4, 1.6, 15.45, h=1.4)
    lights(mb, F, 8.0, 7.5, 62.0, 12.0, 18.9, sa=6.0, sb=4.5)
    # ---- party walls where the exterior wall is hidden by Gatewood / 1929 / 1942 (same runs() as facade())
    fam = FAM["old"]
    A, t, out, L = _edge(uv(0, 19.55), uv(69.73, 19.55))
    cen, _ = bays(L, fam)
    for (u0, u1, cov) in runs(A, t, out, L):
        if cov <= 0.0:
            continue
        gw = (u0 + u1) / 2 < 26.8   # atrium side: the old court windows stay as dark-framed interior windows
        wins = []
        if gw:
            for uc in cen:
                if EK(3) < uc < EK(4):
                    continue   # stair bay (landings would cross the windows)
                for r in fam["rows"]:
                    lab, za, zb, w = r[:4]
                    if lab in ("b", "1") and uc + w / 2 > 10.45:
                        continue   # back wall of Classroom 1130 (tiered floor, ceiling 7.3): rows b and 1 bricked
                    if lab in ("b", "1", "2") and zb <= cov - 0.3 and u0 + 0.05 <= uc - w / 2 and uc + w / 2 <= u1 - 0.05:
                        wins.append((uc - w / 2, uc + w / 2, za, zb, r[4], r[5]))
        party(mb, A, t, out, u0, u1, 0.0, cov, "int_wall_gw" if gw else "int_wall", "int_wall", wins)
    A, t, out, L = _edge(uv(0, 0), uv(0, 19.55))   # SW end behind Gatewood: corridor openings at G and F2
    for (s0, s1, cov) in runs(A, t, out, L):
        if cov <= 0.0:
            continue
        cased = [c for c in ((9.65, 10.65, 0.05, 2.3), (9.65, 10.65, 7.9, 10.2))
                 if c[0] >= s0 + 0.05 and c[1] <= s1 - 0.05 and c[3] <= cov]
        party(mb, A, t, out, s0, s1, 0.0, cov, "int_wall_gw", "int_wall", (), cased)


def collab(mb, F, a0, b0, a1, b1, z):
    """r04 (I32 / I42, room 1057 on F1 behind the NE flanking window, and its SW twin): sage green walls, grey
    marbled carpet, a 3.0 x 1.5 m cluster of grey tables with eight grey chairs, a 4.5 m whiteboard on the NE
    partition (sizes are photo estimates). a0..a1, b0..b1 are the inner wall faces (b1 = corridor wall)."""
    ca, cb = (a0 + a1) / 2, (b0 + b1) / 2
    zt = z + 3.75
    F.box(mb, "carpet_marble", a0, b0, a1, b1, z, z + 0.006, skip=("bottom",))
    side = [(1.45, 2.55, z, z + 2.25)] if abs(a0 - 0.075 - ELEV[1]) < 0.01 else []   # door from the elevator office
    for (sa, sb, za, zc) in rect_fill(b0, b1, z + 0.006, zt, side):
        F.box(mb, "sage", a0, sa, a0 + 0.012, sb, za, zc)
    F.box(mb, "sage", a1 - 0.012, b0, a1, b1, z + 0.006, zt)
    d = a0 + 0.925 if a1 - a0 > 2.45 else ca   # corridor door (build_bar_interior rule)
    for (sa, sb, za, zc) in rect_fill(a0 + 0.012, a1 - 0.012, z + 0.006, zt, [(d - 0.55, d + 0.55, z, z + 2.25)]):
        F.box(mb, "sage", sa, b1 - 0.012, sb, b1, za, zc)
    off = min(1.05, (a1 - a0) / 2 - 0.26)
    table(mb, F, ca - 0.75, cb - 1.5, 1.5, 3.0, z, top="frame_grey")
    for k in (-1.0, 0.0, 1.0):
        chair(mb, F, ca - off, cb + k, z, face="+a", mat="chair_grey")
        chair(mb, F, ca + off, cb + k, z, face="-a", mat="chair_grey")
    for s in (-1, 1):
        chair(mb, F, ca, cb + s * 1.95, z, face="-b" if s > 0 else "+b", mat="chair_grey")
    wboard(mb, F, a1 - 0.03, cb - 2.25, a1 - 0.012, cb + 2.25, z)
    # r05 (review_r04 I4): second whiteboard on the opposite (left in I32) partition, clear of the side door
    lb0 = b0 + 0.4 if not side else max(b0 + 0.4, 2.85)
    if b1 - 0.4 - lb0 > 1.5:
        wboard(mb, F, a0 + 0.012, lb0, a0 + 0.03, min(b1 - 0.4, lb0 + 3.6), z)


def bar_features(mb):
    """r04 corridor features from the post-2025 photos, fitted to the model's doors (positions are estimates):
    G 'One Brick Higher' history wall on the court-side wall u 16-35 (I38); F1 donor wall u 54.2-58.2 just NE of the
    navy-tiled restroom alcove (core_f1; research REQ 12g, I40 camera at the NE end looking SW; r04 draft: u 49-53
    with a tiled restroom door) and a flag sign beside the 1023 connector opening."""
    F = BAR
    bf = CORR[1]                      # court-side (SE) corridor wall face; the corridor lies at b < bf
    h = math.atan2(-V2.x, V2.y)       # FONT heading: faces -v (toward the corridor), reads toward -u
    # ---- G: salt-glazed buff brick, full height, around the lab doors at 16.66 and 27.14
    z0, z1 = BAR_LV[0][0], BAR_CEIL[0]
    for (sa, sb, za, zb) in rect_fill(15.9, 35.2, z0, z1, [(d - 0.55, d + 0.55, z0, z0 + 2.25) for d in (16.66, 27.14)]):
        F.box(mb, "brick_glazed", sa, bf - 0.012, sb, bf, za, zb)
    for a in (18.3, 20.3, 22.3, 24.3):         # black exhibit panels about 1.5 x 1.4 m
        F.box(mb, "panel_black", a, bf - 0.05, a + 1.5, bf - 0.012, z0 + 0.9, z0 + 2.3)
    for (a0, a1, za, zb) in ((29.3, 33.3, 0.85, 0.95), (29.3, 33.3, 1.95, 2.05), (29.3, 29.4, 0.95, 1.95),
                             (33.2, 33.3, 0.95, 1.95)):   # oak-framed display case under the title
        F.box(mb, "oak", a0, bf - 0.10, a1, bf - 0.012, z0 + za, z0 + zb)
    F.box(mb, "panel_black", 29.4, bf - 0.03, 33.2, bf - 0.012, z0 + 0.95, z0 + 1.95)
    F.box(mb, "rail_glass", 29.4, bf - 0.09, 33.2, bf - 0.08, z0 + 0.95, z0 + 1.95)
    F.box(mb, "red_box", 34.0, bf - 0.30, 34.6, bf - 0.012, z0 + 0.9, z0 + 1.5)
    for nm, body, size, zl, mk in (("Int_History_Wall_Title", "ONE BRICK HIGHER", 0.34, 2.3, "letter_white"),
                                   ("Int_History_Wall_Subtitle", "THE HISTORY OF PURDUE MECHANICAL ENGINEERING", 0.10,
                                    2.12, "letter_gold")):
        TEXTS.append((nm, body, size, (*F.p(31.3, bf - 0.025), z0 + zl), h, mk))
    # ---- F1: black donor wall with standoff glass name panels (the navy alcove is drawn by core_f1)
    z0, z1 = BAR_LV[1][0], BAR_CEIL[1]
    F.box(mb, "donor_black", 54.2, bf - 0.03, 58.2, bf, z0, z1)
    for i in range(4):
        for j in range(3):
            a, zb = 54.5 + 0.875 * i, z0 + 1.2 + 0.55 * j
            F.box(mb, "rail_glass", a, bf - 0.07, a + 0.7, bf - 0.06, zb, zb + 0.42)
            for k in range(3):
                F.box(mb, "letter_white", a + 0.12, bf - 0.036, a + 0.58, bf - 0.03, zb + 0.1 + 0.1 * k,
                      zb + 0.118 + 0.1 * k)
    TEXTS.append(("Int_Donor_Wall_Title", "IN GRATITUDE TO OUR DONORS", 0.15, (*F.p(56.2, bf - 0.045), z0 + 2.95), h,
                  "letter_white"))
    F.box(mb, "panel_black", 43.98, bf - 0.40, 44.02, bf - 0.012, z0 + 2.25, z0 + 2.55)   # flag sign



def connector_1023(mb, F, a0, b0, a1, b1, z0, z1):
    """r04 (research REQ 12g, I11 plan p13): connector 1023 from the bar corridor through the court-side rooms toward
    the 1929 wing. The 1929 floor 1 is 1.55 m higher; that level change is not modelled: the connector ends at a
    closed oak pair on the court party wall. a0 / a1 = partition lines, b0..b1 = corridor wall face to party wall."""
    c0, c1 = a0 + 0.075, a1 - 0.075
    F.box(mb, "terrazzo_check", c0, b0, c1, b1, z0, z0 + 0.008, skip=("bottom",))
    F.box(mb, "ceil_corr", c0, b0, c1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    for k in range(3):
        cb = b0 + (b1 - b0) * (k + 0.5) / 3
        F.box(mb, "led_slot", c0 + 0.3, cb - 0.05, c1 - 0.3, cb + 0.05, z1 - 0.017, z1 - 0.012, skip=("top",))
    m = (a0 + a1) / 2
    for l0, l1 in ((m - 0.865, m - 0.005), (m + 0.005, m + 0.865)):
        lc = (l0 + l1) / 2
        for (sa, sb, za, zb) in rect_fill(l0, l1, z0, z0 + 2.16, [(lc - 0.15, lc + 0.15, z0 + 0.55, z0 + 1.95)]):
            F.box(mb, "oak_door", sa, b1 - 0.05, sb, b1 - 0.006, za, zb)
        F.box(mb, "rail_glass", lc - 0.15, b1 - 0.034, lc + 0.15, b1 - 0.022, z0 + 0.55, z0 + 1.95)
    for s in (m - 0.915, m + 0.865):
        F.box(mb, "frame_grey", s, b1 - 0.07, s + 0.05, b1, z0, z0 + 2.16)
    F.box(mb, "frame_grey", m - 0.915, b1 - 0.07, m + 0.915, b1, z0 + 2.16, z0 + 2.22)


def core_f1(mb, F, a0, b0, a1, b1, z0, z1):
    """r04 (research REQ 12g; I40 gallery_18 and I11 p13): F1 restroom core 1062 / 1064 between the partition lines
    a0..a1, with an open navy-tiled entry alcove (1.75 x 1.725 m, photo estimate) at its NE corner on the corridor:
    restroom 1062 is entered from the alcove's SW side through a small vestibule, 1064 lies behind the alcove.
    The 1062 / 1064 wall sits on the court pier one bay west of a1 (EK(14)), so no partition ends behind the
    court-face glass (drycheck dry_r04i); the exact 1062 / 1064 split is an estimate."""
    aw, bb, e = a1 - 1.75, b0 + 1.725, a1 - 0.075
    ap = a1 - 3.4911   # court pier one bay west of a1 (EK(14) for the F1 core)
    zt = z0 + 2.75
    dm = (aw + a1) / 2
    wall(mb, F, aw - 0.075, b0, aw - 0.075, bb, z0, z1, doors=(b0 + 0.55,), dw=0.9)
    wall(mb, F, ap + 0.075, bb + 0.075, e, bb + 0.075, z0, z1, doors=(dm,), dw=0.9)
    wall(mb, F, ap, bb, ap, b1, z0, z1)
    F.box(mb, "terrazzo_check", aw, b0, e, bb, z0, z0 + 0.008, skip=("bottom",))
    F.box(mb, "ceil_corr", aw, b0, e, bb, zt, zt + 0.008, skip=("top",))
    for (sa, sb, za, zb) in rect_fill(b0 + 0.015, bb, z0, zt, [(b0 + 0.1, b0 + 1.0, z0, z0 + 2.2)]):
        F.box(mb, "tile_navy", aw, sa, aw + 0.015, sb, za, zb)
    for (sa, sb, za, zb) in rect_fill(aw + 0.015, e - 0.015, z0, zt, [(dm - 0.45, dm + 0.45, z0, z0 + 2.2)]):
        F.box(mb, "tile_navy", sa, bb - 0.015, sb, bb, za, zb)
    F.box(mb, "tile_navy", e - 0.015, b0 + 0.015, e, bb, z0, zt)
    lights(mb, F, aw + 0.3, b0 + 0.3, e - 0.3, bb - 0.3, zt, sa=1.2, sb=1.2)
    restroom(mb, F, a0 + 0.075, bb, ap - 0.075, b1, z0)   # 1062: fixtures clear of the vestibule strip b0..bb
    lights(mb, F, a0 + 0.4, b0 + 0.4, ap - 0.4, b1 - 0.4, z1)
    lights(mb, F, ap + 0.3, b0 + 0.3, aw - 0.45, bb - 0.3, z1, sa=1.2, sb=1.2)   # vestibule
    restroom(mb, F, ap + 0.075, bb + 0.15, e, b1, z0)   # 1064
    lights(mb, F, ap + 0.4, bb + 0.55, e - 0.4, b1 - 0.4, z1)
