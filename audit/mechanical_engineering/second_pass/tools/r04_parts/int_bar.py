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
END_A = 1.7 + 3.4911 * 18   # 64.54: NE end rooms run the full depth (NE-face windows at v 10.9-12.7)
ST1, ST1_LV = (12.3, 11.55, 15.55, 19.1), [0.05, 3.45, 7.9, 11.85, 15.45]
ST2, ST2_LV = (43.7, 11.55, 47.0, 19.1), [0.05, 3.45, 7.9, 11.85]
HALL = (52.2, 55.9)   # portal stair hall (p12-p15) between wall lines: H1 52.275-54.0, divider 54.0-54.1, H2 54.1-55.825
OUT_F1 = [(0.35, 0.35), (52.275, 0.35), (52.275, 8.52), (54.05, 8.52), (54.05, 4.6), (55.825, 4.6), (55.825, 0.35),
          (69.38, 0.35), (69.38, 19.2), (0.35, 19.2)]   # F1: notch over the G->F1 flight, F1 landing on the east half
ELEV = (46.3, 49.6, 3.6)   # elevator shaft a0, a1 and back wall b (p12-p15 'Elev.' beside the portal stair)


def EK(k):
    return 1.7 + 3.4911 * k


def offices(a0, a1, kind="office"):
    e = [a0] + [EK(k) for k in range(1, 20) if a0 + 1.0 < EK(k) < a1 - 1.0] + [a1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


M_ROOMS = {
    0: [(0.35, EK(5), "lab"), (EK(5), EK(11), "lab"), (EK(11), 46.3, "lab"), (46.3, 49.6, "elev"), (49.6, 52.2, "office"),
        (52.2, 55.9, "hall"), (55.9, 57.48, "office"), (57.48, END_A, "lab")],
    1: offices(0.35, EK(5)) + [(EK(5), EK(8), "class"), (EK(8), EK(11), "class"), (EK(11), 46.3, "class"),
                               (46.3, 49.6, "elev"), (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 57.48, "office"),
                               (57.48, END_A, "class")],
    2: offices(0.35, EK(8)) + [(EK(8), EK(11), "class"), (EK(11), 46.3, "class"), (46.3, 49.6, "elev"),
                               (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 57.48, "office")] +
       offices(57.48, END_A),
    3: offices(0.35, EK(5)) + [(EK(5), EK(8), "class"), (EK(8), 46.3, "complab"), (46.3, 49.6, "elev"),
                               (49.6, 52.2, "office"), (52.2, 55.9, "hall"), (55.9, 57.48, "office")] +
       offices(57.48, END_A),
}
C_ROOMS = {
    0: [(0.35, EK(3), "lab"), (EK(3), EK(4), "stair"), (EK(4), EK(7), "lab"), (EK(7), EK(12), "lab"),
        (EK(12), EK(13), "stair"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), END_A, "lab")],
    1: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(7), "class"), (EK(7), EK(10), "class"),
                               (EK(10), EK(12), "class"), (EK(12), EK(13), "stair"), (EK(13), EK(14), "rest"),
                               (EK(14), EK(15), "rest"), (EK(15), EK(17), "class")] + offices(EK(17), END_A),
    2: [(0.35, EK(3), "class"), (EK(3), EK(4), "stair")] + offices(EK(4), EK(7)) + [(EK(7), EK(10), "class")] +
       offices(EK(10), EK(12)) + [(EK(12), EK(13), "stair"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest")] +
       offices(EK(15), END_A),
    3: offices(0.35, EK(3)) + [(EK(3), EK(4), "stair"), (EK(4), EK(7), "class")] + offices(EK(7), EK(12)) +
       [(EK(12), EK(13), "stair"), (EK(13), EK(14), "rest"), (EK(14), EK(15), "rest"), (EK(15), EK(17), "class")] +
       offices(EK(17), END_A),
}
END_ROOM = {0: "lab", 1: "class", 2: "class", 3: "complab"}


def pwall(mb, F, a0, b0, a1, b1, z0, z1, holes=(), doors=(), mat="int_wall", th=0.15, dh=2.2, dw=1.0,
          dmat="door", fmat="frame", lite=None, fronts=()):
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
    zt = min(z1, z0 + dh)
    zs = min(z1, z0 + 2.75)
    for (sa, sb, za, zb) in rect_fill(s0, s1, z0, z1, H + [(d - dw / 2, d + dw / 2, z0, zt) for d in D] +
                                      [(f0, f1, z0, zs) for f0, f1 in SF]):
        bx(mat, sa, sb, -th / 2, th / 2, za, zb)
    e = th / 2 + 0.012
    for h0, h1, za, zb in H:
        for s in (h0, h1 - 0.05):
            bx("frame", s, s + 0.05, -e, e, za, zb)
        if zb < z1 - 0.01:
            bx("frame", h0, h1, -e, e, zb - 0.05, zb)
    for d in D:
        cut = [(d - lite[0] / 2, d + lite[0] / 2, z0 + lite[1], min(zt - 0.2, z0 + lite[2]))] if lite else []
        for (sa, sb, za, zb) in rect_fill(d - dw / 2 + 0.04, d + dw / 2 - 0.04, z0, zt - 0.04, cut):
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


def room_fill(mb, F, kind, a0, b0, a1, b1, z, win, front="-a"):
    if a1 - a0 < 2.0 or b1 - b0 < 2.0:
        return
    if kind == "office":
        office(mb, F, a0, b0, a1, b1, z, win)
    elif kind in ("class", "complab"):
        classroom(mb, F, a0, b0, a1, b1, z, front=front)
    elif kind == "lab":
        labroom(mb, F, a0, b0, a1, b1, z, machines=z < 1.0)
    elif kind == "rest":
        restroom(mb, F, a0, b0, a1, b1, z)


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
    """r04 (I28, post-2025 photo of a renovated bar corridor): light grey speckled resilient floor with dark grey
    inlay bands (two border bands and a transverse band at every second bay pier; band layout is an estimate),
    white 2x2 lay-in ceiling with transverse linear LED slots about every 2.4 m."""
    b0, b1 = CORR
    F.box(mb, "vinyl_corr", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
    for bb in (b0 + 0.3, b1 - 0.4):
        F.box(mb, "inlay_dark", a0, bb, a1, bb + 0.1, z0 + 0.008, z0 + 0.0095, skip=("bottom",))
    for k in range(2, 18, 2):
        F.box(mb, "inlay_dark", EK(k) - 0.05, b0 + 0.4, EK(k) + 0.05, b1 - 0.4, z0 + 0.008, z0 + 0.0095,
              skip=("bottom",))
    F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    n = max(1, int((a1 - a0) / 2.44))
    for k in range(n):
        ca = a0 + (a1 - a0) * (k + 0.5) / n
        F.box(mb, "led_slot", ca - 0.05, b0 + 0.3, ca + 0.05, b1 - 0.3, z1 - 0.017, z1 - 0.012, skip=("top",))


def build_bar_interior(mb):
    F = BAR
    # ---- floor plates (vinyl over a tiled ceiling; concrete ground floor and attic)
    for i, (zt, zb) in enumerate(BAR_LV):
        if i == 0:
            plate(mb, F, rect(0.35, 0.35, 69.38, 19.2), [], zt, 0.05, "concrete", None, None)
            continue
        holes = [rect(ST1[0], ST1[1] + 1.3, ST1[2], ST1[3])]
        if i <= 3:   # court stair 2 and the elevator shaft run G-F3
            holes += [rect(ST2[0], ST2[1] + 1.3, ST2[2], ST2[3]), rect(ELEV[0] + 0.075, ELEV[2] + 0.075, ELEV[1] - 0.075, 8.825)]
        if i in (2, 3):   # portal stair hall (F1 has the OUT_F1 notch)
            holes.append(rect(HALL[0] + 0.075, 0.45, HALL[1] - 0.075, 7.2))
        plate(mb, F, OUT_F1 if i == 1 else rect(0.35, 0.35, 69.38, 19.2), holes, zt, zt - zb,
              "concrete" if i == 4 else "vinyl", "ceil_bar")
    # ---- floors G..F3: corridor, rooms, partitions, lights
    for i in range(4):
        z0, z1 = BAR_LV[i][0], BAR_CEIL[i]
        corridor_finish(mb, F, z0, z1)
        for rooms, (b0, b1), bw, win in ((M_ROOMS[i], (BM0, BM1), 8.9, "-b"), (C_ROOMS[i], (BC0, BC1), 11.4, "+b")):
            doors, holes, fronts = [], [], []
            for (a0, a1, kind) in rooms:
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
                else:
                    doors.append(a0 + 1.0 if a1 - a0 > 2.6 else (a0 + a1) / 2)
                    if i == 1 and kind == "class" and a1 - a0 > 5.0:   # I28 (floor-1 room sign): lab storefronts
                        fronts.append((a0 + 1.7, a1 - 0.45))
                    room_fill(mb, F, kind, a0 + 0.075, b0, a1 - 0.075, b1, z0, win)
                    lights(mb, F, a0 + 0.4, b0 + 0.4, a1 - 0.4, b1 - 0.4, z1)
            pwall(mb, F, 0.35, bw, END_A, bw, z0, z1, holes=holes, doors=doors, dmat="oak_door", fmat="frame_grey",
                  lite=(0.3, 0.55, 1.95), fronts=fronts)
            for (_, _, pk), (a0, a1, kind) in zip(rooms, rooms[1:]):
                wall(mb, F, a0, b0, a0, b1, z0, z1, doors=(2.0,) if pk == "elev" else ())
        wall(mb, F, END_A, 0.35, END_A, 19.2, z0, z1, doors=(10.15,))
        room_fill(mb, F, END_ROOM[i], END_A + 0.075, 0.35, 69.38, 19.2, z0, "+a", front="+b")
        lights(mb, F, END_A + 0.4, 0.75, 69.0, 18.8, z1)
    # ---- stairs (switch-back, court side) and the portal stair hall
    for (a0, b0, a1, b1), lv in ((ST1, ST1_LV), (ST2, ST2_LV)):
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
