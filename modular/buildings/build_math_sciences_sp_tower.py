# Math Sciences second pass - tower facades, copings, rooftop. Exec'd by build_math_sciences_second_pass.py
# Uses globals from the lib + main: MB, Facade, rect_fill, FL, COLL, ROOT, M (material name dict)

GROUPS_Y = [-16.8, -10.7, -4.55, 1.5, 7.6]
SINGLES_Y = [-22.85, 10.8]
STRIP_W, STRIP_OFF, JAMB = 0.95, 0.875, 0.13
SZ_W, SZ_E, SZ_S, SZ_N = -5.55, 17.35, -27.05, 13.35
CB_W, CB_E, CB_S, CB_N = -2.60, 14.45, -28.40, 14.75
SZ_COPE0, SZ_COPE1, SZ_DECK = 32.70, 33.40, 33.00
CB_COPE0, CB_COPE1, CB_DECK = 36.40, 37.10, 36.484
DROP = 0.60


def strip(F, mb, uc, z_bot, z_top, floors, top_floor_end):
    """Full-height paired-strip slot: brick hole uc+-STRIP_W/2 from z_bot to z_top (coping bottom)."""
    u0, u1 = uc - STRIP_W / 2, uc + STRIP_W / 2
    zd = z_top - DROP
    F.reveal(mb, M["white"], u0, u1, z_bot, zd, 0.0, 0.04, "lrb")
    F.slab(mb, M["white"], u0, u1, zd, z_top, -0.025, 0.04)  # coping drop
    pu0, pu1 = u0 + JAMB, u1 - JAMB
    panes = []
    for i, f in enumerate(floors):
        fn = floors[i + 1] if i + 1 < len(floors) else top_floor_end
        h = fn - f
        lo0 = max(f + 0.06, z_bot + 0.10)
        lo1 = f + h * 0.5 - 0.05
        up0, up1 = f + h * 0.5 + 0.05, min(fn - 0.06, zd - 0.06)
        if lo1 - lo0 > 0.2:
            panes.append((pu0, pu1, lo0, lo1, "spandrel"))
        if up1 - up0 > 0.2:
            panes.append((pu0, pu1, up0, up1, "glass"))
    F.wall(mb, M["frame"], u0, u1, z_bot, zd, [p[:4] for p in panes], depth=0.04)
    for a, b, c, d, kind in panes:
        F.reveal(mb, M["frame"], a, b, c, d, 0.04, 0.10)
        F.rect(mb, M["glass"] if kind == "glass" else M["spandrel"], a, b, c, d, depth=0.10)
    return (u0, u1, z_bot, z_top)


def single(F, mb, uc, f):
    """Punched single window 1.05 x 1.75 with white frame and hopper bar."""
    u0, u1 = uc - 0.525, uc + 0.525
    z0, z1 = f + 0.95, f + 2.70
    F.reveal(mb, M["white"], u0, u1, z0, z1, 0.0, 0.12, "lrt")
    F.reveal(mb, M["white"], u0, u1, z0, z1, 0.0, 0.12, "b")
    F.slab(mb, M["white"], u0 - 0.04, u1 + 0.04, z0 - 0.06, z0, -0.05, 0.0)  # sill
    fw = 0.09
    zb = z0 + 0.45
    panes = [(u0 + fw, u1 - fw, z0 + fw, zb - 0.025), (u0 + fw, u1 - fw, zb + 0.025, z1 - fw)]
    F.wall(mb, M["frame"], u0, u1, z0, z1, panes, depth=0.12)
    for a, b, c, d in panes:
        F.reveal(mb, M["frame"], a, b, c, d, 0.12, 0.16)
        F.rect(mb, M["glass"], a, b, c, d, depth=0.16)
    return (u0, u1, z0, z1)


def build_tower():
    br, win = MB("Tower"), MB("Windows")
    side_floors = FL[:8]          # F02..F09
    cb_floors = FL[:9]            # F02..F10
    # --- side-zone long faces ---
    for side in ("W", "E"):
        if side == "W":
            F = Facade((SZ_W, SZ_N), (SZ_W, SZ_S)); uy = lambda y: SZ_N - y
        else:
            F = Facade((SZ_E, SZ_S), (SZ_E, SZ_N)); uy = lambda y: y - SZ_S
        holes = []
        for yc in GROUPS_Y:
            for s in (-1, 1):
                holes.append(strip(F, win, uy(yc + s * STRIP_OFF), 4.40, SZ_COPE0, side_floors, SZ_COPE0 - DROP + 0.06))
        for yc in SINGLES_Y:
            for f in side_floors:
                holes.append(single(F, win, uy(yc), f))
        F.wall(br, M["brick"], 0.0, F.L, 4.40, SZ_COPE0, holes)
    # --- side-zone south / north end faces ---
    ends = [((SZ_W, SZ_S), (CB_W, SZ_S)), ((CB_E, SZ_S), (SZ_E, SZ_S)),
            ((CB_W, SZ_N), (SZ_W, SZ_N)), ((SZ_E, SZ_N), (CB_E, SZ_N))]
    for A, B in ends:
        F = Facade(A, B)
        holes = [single(F, win, F.L / 2, f) for f in side_floors]
        F.wall(br, M["brick"], 0.0, F.L, 4.40, SZ_COPE0, holes)
        F.rect(br, M["white"], 0.0, F.L, 0.0, 4.40)  # white ground-storey wall at the ends
    # --- central block south / north faces ---
    xs = 5.925
    Fs = Facade((CB_W, CB_S), (CB_E, CB_S))
    holes = [strip(Fs, win, xs - CB_W + s * STRIP_OFF, 5.0, CB_COPE0, cb_floors, CB_COPE0 - DROP + 0.06) for s in (-1, 1)]
    Fs.wall(br, M["brick"], 0.0, Fs.L, 0.0, CB_COPE0, holes)
    Fn = Facade((CB_E, CB_N), (CB_W, CB_N))
    holes = [strip(Fn, win, CB_E - xs + s * STRIP_OFF, 4.40, CB_COPE0, cb_floors, CB_COPE0 - DROP + 0.06) for s in (-1, 1)]
    Fn.wall(br, M["brick"], 0.0, Fn.L, 4.40, CB_COPE0, holes)
    Fn.rect(br, M["white"], 0.0, Fn.L, 0.0, 4.40)
    # --- returns (central block steps) ---
    for A, B, zb in [((CB_W, SZ_S), (CB_W, CB_S), 4.40), ((CB_E, CB_S), (CB_E, SZ_S), 4.40),
                     ((CB_W, CB_N), (CB_W, SZ_N), 0.0), ((CB_E, SZ_N), (CB_E, CB_N), 0.0)]:
        F = Facade(A, B)
        if zb > 0:
            F.wall(br, M["brick"], 0.0, F.L, 4.40, CB_COPE0, [])
        else:
            F.wall(br, M["brick"], 0.0, F.L, 4.40, CB_COPE0, [])
            F.rect(br, M["white"], 0.0, F.L, 0.0, 4.40)
    # --- central upper long walls with louvre grid (above side-zone roofs) ---
    for side in ("W", "E"):
        if side == "W":
            F = Facade((CB_W, SZ_N), (CB_W, SZ_S)); uy = lambda y: SZ_N - y
        else:
            F = Facade((CB_E, SZ_S), (CB_E, SZ_N)); uy = lambda y: y - SZ_S
        holes = []
        for i in range(30):
            yc = -16.29 + 0.62 * i
            for zc in (34.0, 34.6, 35.2, 35.8):
                u = uy(yc)
                h = (u - 0.18, u + 0.18, zc - 0.18, zc + 0.18)
                holes.append(h)
                F.reveal(win, M["louvre"], *h, 0.0, 0.10)
                F.rect(win, M["louvre"], *h, depth=0.10)
                F.slab(win, M["louvre_slat"], h[0], h[1], zc - 0.015, zc + 0.015, 0.03, 0.09)
        F.wall(br, M["brick"], 0.0, F.L, SZ_DECK - 0.05, CB_COPE0, holes)
    # --- copings ---
    cp = MB("Coping")
    W = M["white"]
    # side zones (outer projection 0.12, inner parapet face 0.25 behind face)
    for (x0, x1, xin0, xin1) in [(SZ_W - 0.12, CB_W, SZ_W + 0.25, CB_W), (CB_E, SZ_E + 0.12, CB_E, SZ_E - 0.25)]:
        if x0 < 0:
            cp.box(W, x0, xin0, SZ_S - 0.12, SZ_N + 0.12, SZ_COPE0, SZ_COPE1)
        else:
            cp.box(W, xin1, x1, SZ_S - 0.12, SZ_N + 0.12, SZ_COPE0, SZ_COPE1)
        a, b = (xin0, CB_W) if x0 < 0 else (CB_E, xin1)
        cp.box(W, a, b, SZ_S - 0.12, SZ_S + 0.25, SZ_COPE0, SZ_COPE1)
        cp.box(W, a, b, SZ_N - 0.25, SZ_N + 0.12, SZ_COPE0, SZ_COPE1)
    # central block ring
    o, i_ = 0.10, 0.25
    cp.box(W, CB_W - o, CB_E + o, CB_S - o, CB_S + i_, CB_COPE0, CB_COPE1)
    cp.box(W, CB_W - o, CB_E + o, CB_N - i_, CB_N + o, CB_COPE0, CB_COPE1)
    cp.box(W, CB_W - o, CB_W + i_, CB_S + i_, CB_N - i_, CB_COPE0, CB_COPE1)
    cp.box(W, CB_E - i_, CB_E + o, CB_S + i_, CB_N - i_, CB_COPE0, CB_COPE1)
    # --- roofs ---
    rf = MB("Roof")
    rf.hrect(M["membrane"], CB_W + i_, CB_E - i_, CB_S + i_, CB_N - i_, CB_DECK)
    rf.hrect(M["membrane"], SZ_W + 0.25, CB_W, SZ_S + 0.25, SZ_N - 0.25, SZ_DECK)
    rf.hrect(M["membrane"], CB_E, SZ_E - 0.25, SZ_S + 0.25, SZ_N - 0.25, SZ_DECK)
    PX0, PX1, PY0, PY1, PTOP = 3.8, 8.1, -25.5, 8.0, 40.50
    for yc in (5.4, -6.9, -18.8):
        rf.box(M["curb"], CB_W + i_, PX0, yc - 0.2, yc + 0.2, CB_DECK, CB_DECK + 0.25, skip=("-z",))
        rf.box(M["curb"], PX1, CB_E - i_, yc - 0.2, yc + 0.2, CB_DECK, CB_DECK + 0.25, skip=("-z",))
    # penthouse screen walls (ribbed light metal) + HVAC + north room
    t = 0.15
    for (x0, x1, y0, y1) in [(PX0, PX1, PY0, PY0 + t), (PX0, PX1, PY1 - t, PY1),
                             (PX0, PX0 + t, PY0 + t, PY1 - t), (PX1 - t, PX1, PY0 + t, PY1 - t)]:
        rf.box(M["screen"], x0, x1, y0, y1, CB_DECK, PTOP, skip=("-z",))
    y = PY0 + 0.6
    k = 0
    while y + 2.4 < 4.3:
        L = 2.4 if k % 3 else 3.2
        rf.box(M["hvac"], PX0 + 0.55, PX1 - 0.55, y, y + L, CB_DECK, 39.55 - 0.3 * (k % 2), skip=("-z",))
        rf.box(M["hvac_dark"], PX0 + 1.1, PX1 - 1.1, y + 0.3, y + L - 0.3, 39.55 - 0.3 * (k % 2), 39.60 - 0.3 * (k % 2), skip=("-z",))
        y += L + 0.9
        k += 1
    rf.box(M["screen"], PX0 + t, PX1 - t, 4.6, 4.75, CB_DECK, PTOP - 0.1, skip=("-z",))
    rf.hrect(M["membrane"], PX0 + t, PX1 - t, 4.75, PY1 - t, PTOP - 0.1)
    # side-zone 35.5 m element (LiDAR 2018 / aerial; nature unverified) + cross curbs
    for (ex0, ex1, cx0, cx1) in [(-5.10, -4.35, -4.35, CB_W), (16.15, 16.90, CB_E, 16.15)]:
        rf.box(M["metal"], ex0, ex1, SZ_S + 0.45, SZ_N - 0.45, SZ_DECK, 35.45, skip=("-z", "+z"))
        rf.box(M["hvac_dark"], ex0 - 0.04, ex1 + 0.04, SZ_S + 0.41, SZ_N - 0.41, 35.45, 35.55, skip=("-z",))
        yc = SZ_S + 1.6
        while yc < SZ_N - 1.0:
            rf.box(M["curb"], cx0, cx1, yc - 0.1, yc + 0.1, SZ_DECK, SZ_DECK + 0.45, skip=("-z",))
            yc += 3.05
    objs = []
    for mb in (br, win, cp, rf):
        objs += mb.build(COLL, ROOT)
    return objs
