# Math Sciences second pass (r02) - tower facades, belt course, cornices. Exec'd by build_math_sciences_second_pass.py
# Uses globals from the lib + main: MB, Facade, band, FL, COLL, ROOT, M (material name dict)
# Positions: BOT2022_EXB window schedule (5 strip pairs at ~6.1 m + 2 singles per long face, one single per end
# face, one pair per central face), FLICKR_4062109632 (W face 1:1), PURDUE_EVENTS_EAST (E face: hopper / vision /
# spandrel per floor, white feet and drops, 0.35 m belt course, 0.50 m cornice with relief blocks), LIDAR2018 heights.

GROUPS_Y = [-19.90, -13.83, -7.74, -1.66, 4.45]
SINGLES = [(-24.47, 1.02), (9.00, 0.96)]  # (y centre, width) on both long faces
MODB = [-22.2, -16.85, -10.74, -4.63, 1.46, 6.7]  # piers between window groups (canopy notches, partitions)
STRIP_W, STRIP_OFF, JAMB = 0.99, 0.815, 0.15
SZ_W, SZ_E, SZ_S, SZ_N = -5.55, 17.35, -27.05, 13.35
CB_W, CB_E, CB_S, CB_N = -2.60, 14.45, -28.40, 14.75
# r02 top band (estimate, FLICKR_4062109632 1:1 row-luminance profile, 171 px = one 3.444 m storey): window head frame
# to cornice band 34-35 px = 0.69 m, cornice band 31-32 px = 0.63-0.65 m (review_r01: gap about 0.7-0.8 m)
SZ_COPE0, SZ_COPE1, SZ_DECK = 32.31, 32.96, 32.62
CB_COPE0, CB_COPE1, CB_DECK = 36.55, 37.10, 36.484
BELT0, BELT1, FOOT1 = 4.40, 4.75, 5.60
# window frame above each floor level (same profile): white sill frame 1.00-1.16, dark hopper 1.16-1.45, white rail
# 1.45-1.61, vision 1.61-2.71 (1.10 m, research README: 1.11 m), white head frame 2.71-2.91 (frame 95 px = 1.91 m)
SILL, LOW0, RAIL0, RAIL1, VIS1, HEAD = 1.00, 1.16, 1.45, 1.61, 2.71, 2.91
END_X = {"W": -4.05, "E": 15.85}
PAIR_X = 5.90
OUTLINE = [(SZ_W, SZ_S), (CB_W, SZ_S), (CB_W, CB_S), (CB_E, CB_S), (CB_E, SZ_S), (SZ_E, SZ_S),
           (SZ_E, SZ_N), (CB_E, SZ_N), (CB_E, CB_N), (CB_W, CB_N), (CB_W, SZ_N), (SZ_W, SZ_N)]


def strip(F, mb, uc, floors, z_top):
    """Full-height window strip: white foot under the first sill, white jamb reveals, per floor a dark hopper pane,
    a vision pane and a black-glass spandrel in a white frame, white drop panel up to the cornice."""
    W = M["white"]
    u0, u1 = uc - STRIP_W / 2, uc + STRIP_W / 2
    e0, e1 = u0 - 0.06, u1 + 0.06
    zb = BELT0 + 0.005
    # foot: back slab + raised border (pieces touch but never overlap)
    F.slab(mb, W, e0, e1, zb, FOOT1, -0.02, 0.04)
    F.slab(mb, W, e0, e1, zb, zb + 0.10, -0.045, -0.02)
    F.slab(mb, W, e0, e1, FOOT1 - 0.10, FOOT1, -0.045, -0.02)
    F.slab(mb, W, e0, e0 + 0.12, zb + 0.10, FOOT1 - 0.10, -0.045, -0.02)
    F.slab(mb, W, e1 - 0.12, e1, zb + 0.10, FOOT1 - 0.10, -0.045, -0.02)
    z_head = floors[-1] + HEAD
    F.reveal(mb, W, u0, u1, FOOT1, z_head, 0.0, 0.04, "lr")
    pu0, pu1 = u0 + JAMB, u1 - JAMB
    panes = []
    for i, f in enumerate(floors):
        panes.append((pu0, pu1, f + LOW0, f + RAIL0, "hopper", 0.10))
        panes.append((pu0, pu1, f + RAIL1, f + VIS1, "glass", 0.10))
        if i + 1 < len(floors):
            panes.append((pu0, pu1, f + HEAD + 0.02, floors[i + 1] + SILL - 0.02, "spandrel", 0.07))
    F.wall(mb, M["frame"], u0, u1, FOOT1, z_head, [p[:4] for p in panes], depth=0.04)
    for a, b, c, d, kind, dp in panes:
        F.reveal(mb, M["frame"], a, b, c, d, 0.04, dp)
        F.rect(mb, M[kind], a, b, c, d, depth=dp)
    F.slab(mb, W, e0, e1, z_head, z_top - 0.002, -0.03, 0.04)  # drop panel
    return (u0, u1, BELT1, z_top)


def single(F, mb, uc, f, w):
    """Punched single window (frame f+1.00..f+2.91): white reveals and sill, dark hopper below the rail."""
    W = M["white"]
    u0, u1 = uc - w / 2, uc + w / 2
    z0, z1 = f + SILL, f + HEAD
    F.reveal(mb, W, u0, u1, z0, z1, 0.0, 0.12, "lrtb")
    F.slab(mb, W, u0 - 0.04, u1 + 0.04, z0 - 0.06, z0, -0.05, 0.0)  # sill
    fw = 0.09
    panes = [(u0 + fw, u1 - fw, f + LOW0, f + RAIL0, "hopper"), (u0 + fw, u1 - fw, f + RAIL1, f + VIS1, "glass")]
    F.wall(mb, M["frame"], u0, u1, z0, z1, [p[:4] for p in panes], depth=0.12)
    for a, b, c, d, kind in panes:
        F.reveal(mb, M["frame"], a, b, c, d, 0.12, 0.16)
        F.rect(mb, M[kind], a, b, c, d, depth=0.16)
    return (u0, u1, z0, z1)


def build_tower():
    br, win, cp = MB("Tower"), MB("Windows"), MB("Coping")
    B, W = M["brick"], M["white"]
    side_floors, cb_floors = FL[:8], FL[:9]  # F02..F09 side zones, F02..F10 central block
    # --- side-zone long faces: 5 strip pairs + 2 singles per floor ---
    for side in ("W", "E"):
        if side == "W":
            F = Facade((SZ_W, SZ_N), (SZ_W, SZ_S)); uy = lambda y: SZ_N - y
        else:
            F = Facade((SZ_E, SZ_S), (SZ_E, SZ_N)); uy = lambda y: y - SZ_S
        holes = []
        for yc in GROUPS_Y:
            for s in (-1, 1):
                holes.append(strip(F, win, uy(yc + s * STRIP_OFF), side_floors, SZ_COPE0))
        for yc, w in SINGLES:
            for f in side_floors:
                holes.append(single(F, win, uy(yc), f, w))
        F.wall(br, B, 0.0, F.L, BELT1, SZ_COPE0, holes)
        if side == "W":  # white band between the SW block roof (3.70) and the belt course
            F.rect(br, W, uy(-21.46), uy(SZ_S), 3.70, BELT0)
        for yc in GROUPS_Y:  # cornice relief blocks centred over each strip pair
            F.slab(cp, W, uy(yc) - 0.25, uy(yc) + 0.25, SZ_COPE0 + 0.11, SZ_COPE1 - 0.12, -0.15, -0.10)
    # --- side-zone south / north end faces: one single per floor ---
    for A, B_, key, south in [((SZ_W, SZ_S), (CB_W, SZ_S), "W", True), ((CB_E, SZ_S), (SZ_E, SZ_S), "E", True),
                              ((CB_W, SZ_N), (SZ_W, SZ_N), "W", False), ((SZ_E, SZ_N), (CB_E, SZ_N), "E", False)]:
        F = Facade(A, B_)
        holes = [single(F, win, abs(END_X[key] - A[0]), f, 1.00) for f in side_floors]
        F.wall(br, B, 0.0, F.L, BELT1, SZ_COPE0, holes)
        if not south:  # the south ends stand on the one-storey ground boxes (their faces close the storey)
            F.rect(br, W, 0.0, F.L, 0.0, BELT0)
    # --- central block south / north faces: one strip pair (F02..F10) ---
    for A, B_ in [((CB_W, CB_S), (CB_E, CB_S)), ((CB_E, CB_N), (CB_W, CB_N))]:
        F = Facade(A, B_)
        uc = abs(PAIR_X - A[0])
        holes = [strip(F, win, uc + s * STRIP_OFF, cb_floors, CB_COPE0) for s in (-1, 1)]
        F.wall(br, B, 0.0, F.L, BELT1, CB_COPE0, holes)
        F.rect(br, W, 0.0, F.L, 0.0, BELT0)
    # --- returns (steps between the central block and the side zones) ---
    for A, B_, north in [((CB_W, SZ_S), (CB_W, CB_S), False), ((CB_E, CB_S), (CB_E, SZ_S), False),
                         ((CB_W, CB_N), (CB_W, SZ_N), True), ((CB_E, SZ_N), (CB_E, CB_N), True)]:
        F = Facade(A, B_)
        F.wall(br, B, 0.0, F.L, BELT1, CB_COPE0, [])
        if north:  # south returns are covered by the ground boxes
            F.rect(br, W, 0.0, F.L, 0.0, BELT0)
    # --- central block long walls above the side-zone roofs (plain brick; the screen wall stands in front) ---
    for F in (Facade((CB_W, SZ_N), (CB_W, SZ_S)), Facade((CB_E, SZ_S), (CB_E, SZ_N))):
        F.wall(br, B, 0.0, F.L, SZ_DECK - 0.05, CB_COPE0, [])
    # --- belt course, side cornices, central coping: mitred bands (no coincident corner faces) ---
    band(cp, W, OUTLINE, BELT0 + 0.002, BELT1, 0.015)
    for pl in ([(CB_W, SZ_N), (SZ_W, SZ_N), (SZ_W, SZ_S), (CB_W, SZ_S)],
               [(CB_E, SZ_S), (SZ_E, SZ_S), (SZ_E, SZ_N), (CB_E, SZ_N)]):
        band(cp, W, pl, SZ_COPE0, SZ_COPE1, 0.12, inn=0.25, closed=False, inner_z0=SZ_DECK)
    band(cp, W, [(CB_W, CB_S), (CB_E, CB_S), (CB_E, CB_N), (CB_W, CB_N)], CB_COPE0, CB_COPE1, 0.10, inn=0.25,
         inner_z0=CB_DECK)
    objs = []
    for mb in (br, win, cp):
        objs += mb.build(COLL, ROOT)
    return objs
