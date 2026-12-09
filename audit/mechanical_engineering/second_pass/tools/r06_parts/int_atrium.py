# ======================================================================== r03 interior: Gatewood atrium, east wing, assembly
# Atrium floor 2 follows the 2015 MSKTD space plan p45 (to scale) and the 2025 evacuation plan p14, fitted to the
# model envelope (the atrium/east-wing party line at v 39.45-39.8 comes from the exterior).
LOW2 = [(0, 5.5), (-3.76, 5.5), (-3.76, 14.30), (-16.53, 14.30), (-3.4, 27.43), (9.2, 27.43), (9.2, 32.31),
        (5.34, 36.17), (6.825, 37.655), (5.03, 39.45), (26.8, 39.45), (26.8, 19.55), (0, 19.55)]   # void B notch
COLS = [(-11.2, 18.95), (-1.55, 18.95), (-1.55, 23.05), (9.55, 27.1), (9.55, 32.3)]  # r04: no column at (-2.3, 26.9)
CLOCK_GF = (33.1, -1.5)   # p14 'Clock' at the apex landing (GF frame), dial facing down the atrium (-a)


def edge_piers(poly, d, fam, F):
    """Pier midpoints (frame a) of the facade edges of poly whose outward normal is along d (xy)."""
    P = ccw([tuple(p) for p in poly])
    res = []
    for i in range(len(P)):
        A, t, out, L = _edge(P[i], P[(i + 1) % len(P)])
        if out.dot(Vector(d)) > 0.9 and L > 3.0:
            res += piers(P[i], P[(i + 1) % len(P)], fam, F)
    return sorted(res)


def classroom_1130(mb):
    """Tiered classroom (Purdue room list: ME 1130 in the Gatewood atrium block): eight 0.15 m tiers rising to the
    back (the old court wall of the 1932 bar), continuous tables with black chairs, centre aisle, front flat zone
    with lectern and whiteboards; double height to the 7.3 soffit. Size and orientation are estimates."""
    F = BAR
    wall(mb, F, 10.6, 19.55, 10.6, 39.45, 0.15, 7.3, doors=(35.8, 38.2), dw=1.6)
    for k in range(8):
        v1 = 34.5 - 1.87 * k
        v0, h = v1 - 1.87, 0.15 + 0.15 * (k + 1)
        F.box(mb, "int_white", 10.675, max(19.55, v0), 26.8, v1, 0.15, h, fm={"top": "carpet"}, skip=("bottom",))
        for (s0, s1) in ((11.3, 17.9), (19.3, 26.2)):
            table(mb, F, s0, v1 - 0.58, s1 - s0, 0.45, h)
            n = int((s1 - s0) / 0.7)
            for j in range(n):
                chair(mb, F, s0 + (s1 - s0) * (j + 0.5) / n, v1 - 1.05, h, face="+b")
    # r05 (review_r04 I2, I15 photo): one long dark slate chalkboard with a chalk tray instead of two whiteboards,
    # and horizontal wood rails across the front wall (heights are photo estimates)
    F.box(mb, "chalkboard", 11.6, 39.39, 25.6, 39.45, 1.0, 2.0)
    F.box(mb, "frame_grey", 11.6, 39.33, 25.6, 39.45, 0.96, 1.0)
    for k in range(6):   # horizontal panel reveals on the front wall above the board (I15)
        zr = 2.45 + 0.62 * k
        F.box(mb, "frame_grey", 10.675, 39.43, 26.8, 39.45, zr, zr + 0.025)
    for k in range(7):   # and on the aisle-side wall above the doors
        zr = 2.45 + 0.62 * k
        F.box(mb, "frame_grey", 10.675, 19.6, 10.695, 39.43, zr, zr + 0.025)
    F.box(mb, "wood", 17.9, 37.0, 19.3, 37.6, 0.15, 1.1)   # lectern / instructor station
    F.box(mb, "board", 14.5, 39.4, 23.2, 39.42, 3.3, 6.6)  # projection screen
    lights(mb, F, 11.0, 19.9, 26.4, 39.1, 7.3, sa=2.4, sb=2.4)


def build_atrium(mb):
    F = BAR
    low, low2 = uvp(LOW), uvp(LOW2)
    va, vb = uvp(VOID_A), uvp(VOID_B)
    cof = sky_coffer()
    slab(mb, low, [], 0.15, 0.15, "terrazzo", None, "int_white")
    slab(mb, low2, [va], 7.9, 0.6, "carpet", "ceil_g3", "int_white")
    slab(mb, low, [cof], 11.9, 0.0, None, "ceil_g3")   # r04: tile grid on the courtyard axis (I25, ANSWER 9)
    for i in range(4):  # coffer sides 11.9-12.15 (rect runs clockwise in world xy: faces point into the recess)
        p, q = Vector(cof[i]), Vector(cof[(i + 1) % 4])
        mb.poly("int_white", [(p.x, p.y, 11.9), (q.x, q.y, 11.9), (q.x, q.y, 12.15), (p.x, p.y, 12.15)])
    slab(mb, cof, sky_shafts(), 12.15, 0.0, None, "int_white")
    for c in COLS:
        cyl(mb, "column", uv(*c), 0.33, 0.15, 11.9)
    for P in (VOID_A, VOID_B):
        for i in range(len(P) - (1 if P is not VOID_A else 0)):
            rail = seg_rail
            if P is VOID_B and i == 2:     # r04: frameless glass nose in front of the clock (I25)
                rail = glass_rail
            elif P is VOID_B and i == 1:   # r04: side bridge with three warm-wood rails on steel posts (I26)
                rail = wood_rail
            rail(mb, uv(*P[i]), uv(*P[(i + 1) % len(P)]), 7.9)
    clock(mb, GF.p(*CLOCK_GF), -(Vector(U2) + Vector(V2)) / SQ2, 7.9)
    # ---- floor 1: link corridor, open atrium (lounge, study, display cases), kitchen / IDF, classroom 1130
    classroom_1130(mb)
    wall(mb, F, 7.0, 22.0, 7.0, 32.0, 0.15, 4.0, doors=(24.5, 29.5))
    for v in (22.0, 27.0, 32.0):
        wall(mb, F, 7.0, v, 10.6, v, 0.15, 4.0)
    F.box(mb, "int_white", 7.0, 22.0, 10.6, 32.0, 4.0, 4.06, fm={"bottom": "ceil_bar"})
    F.box(mb, "furn_dark", 9.95, 22.3, 10.5, 26.7, 0.15, 1.05)
    F.box(mb, "lab_top", 9.9, 22.3, 10.55, 26.7, 1.05, 1.1)
    F.box(mb, "machine", 9.7, 27.6, 10.45, 31.4, 0.15, 2.3)
    lights(mb, F, 7.4, 22.4, 10.2, 31.6, 4.0, sa=1.8, sb=2.5)
    for (a0, a1) in ((1.0, 4.4), (5.0, 8.4)):   # display cases along the old court wall
        F.box(mb, "wood", a0, 19.75, a1, 20.25, 0.15, 0.95)
        F.box(mb, "glass", a0 + 0.05, 19.8, a1 - 0.05, 20.2, 0.95, 1.95)
    cx = [uvp(rect(c[0] - 0.9, c[1] - 0.9, c[0] + 0.9, c[1] + 0.9)) for c in COLS]
    ex1 = cx + [uvp(rect(6.8, 19.55, 26.8, 39.45)), uvp(rect(-3.76, 5.5, 0.0, 19.9)), uvp(rect(5.4, 34.2, 8.6, 37.4))]
    grid_fill(mb, F, -12.0, 15.0, 6.8, 27.0, 0.15, low, "lounge", ex1, sa=4.2, sb=4.0)
    grid_fill(mb, F, -3.0, 27.0, 6.8, 38.5, 0.15, low, "study", ex1, sa=3.2, sb=3.0)
    plights(mb, F, -16.0, 5.5, 26.8, 39.45, 7.3, low2, [va, uvp(rect(6.8, 19.55, 26.8, 39.45))], 3.0, 3.0)
    lights(mb, F, -3.5, 5.8, -0.25, 19.3, 7.3, sa=3.0, sb=2.4)
    # ---- floor 2 (p45 / p14): tutoring rooms 2142 / 2138 / 2134 and student workroom 2130 on the old court wall,
    #      corridor v 25.3-27.43 on the void-B edge, void-edge corridor u 9.2-10.6, student lounge 2137, the open
    #      Railside lounge 2108, offices 2129-2121 and 2128-2122 either side of corridor u 21.0-22.6; clock landing
    z0, z1 = 7.9, 11.9
    row(mb, F, [(0.0, 6.65, "class"), (6.65, 13.15, "class"), (13.15, 19.65, "class"), (19.65, 26.8, "complab")],
        19.55, 25.3, z0, z1, 25.3, "-b", front="-a", ends=(True, False))
    wall(mb, F, 10.6, 27.43, 26.8, 27.43, z0, z1)
    wall(mb, F, 10.6, 27.43, 10.6, 33.2, z0, z1, doors=(32.3,), wins=((29.4, 2.4, z0 + 0.9, z0 + 3.0),))
    wall(mb, F, 10.6, 33.2, 16.4, 33.2, z0, z1)
    grid_fill(mb, F, 11.0, 27.5, 16.4, 33.1, z0, low2, "lounge", [], sa=2.9, sb=2.8)     # 2137 student lounge
    lights(mb, F, 11.0, 27.8, 16.0, 32.8, z1)
    grid_fill(mb, F, 10.8, 33.3, 16.4, 39.2, z0, low2, "lounge", [], sa=2.9, sb=2.95)    # 2108 Railside (open)
    for k in range(3):   # counter with stools facing the void along the Railside edge
        F.box(mb, "lab_top", 10.75, 33.6 + 1.9 * k, 11.15, 35.2 + 1.9 * k, z0 + 1.02, z0 + 1.07)
        F.box(mb, "furn_dark", 10.85, 33.7 + 1.9 * k, 11.05, 35.1 + 1.9 * k, z0, z0 + 1.02)
    wall(mb, F, 16.4, 27.43, 16.4, 39.45, z0, z1)
    pwall(mb, F, 21.0, 27.43, 21.0, 39.45, z0, z1, doors=[27.43 + 2.404 * k + 1.8 for k in range(5)], dw=0.9)
    pwall(mb, F, 22.6, 27.43, 22.6, 39.45, z0, z1, doors=[27.43 + 3.005 * k + 2.1 for k in range(4)], dw=0.9)
    for k in range(5):   # offices 2129 .. 2121 (interior offices, desk away from the door wall)
        b0, b1 = 27.43 + 2.404 * k, 27.43 + 2.404 * (k + 1)
        if k:
            wall(mb, F, 16.4, b0, 21.0, b0, z0, z1)
        office(mb, F, 16.5, b0 + 0.08, 20.9, b1 - 0.08, z0, win="-a")
        lights(mb, F, 16.8, b0 + 0.4, 20.6, b1 - 0.4, z1)
    for k in range(4):   # student organisation offices 2128 .. 2122 against the 1929 wall
        b0, b1 = 27.43 + 3.005 * k, 27.43 + 3.005 * (k + 1)
        if k:
            wall(mb, F, 22.6, b0, 26.8, b0, z0, z1)
        office(mb, F, 22.7, b0 + 0.08, 26.7, b1 - 0.08, z0, win="+a")
        lights(mb, F, 23.0, b0 + 0.4, 26.4, b1 - 0.4, z1)
    lights(mb, F, 21.0, 25.5, 22.6, 39.2, z1, sa=1.6, sb=3.0)
    ex2 = cx + [uvp(rect(-0.2, 19.55, 26.8, 25.4)), uvp(rect(10.45, 27.35, 26.8, 33.3)),
                uvp(rect(16.25, 33.1, 26.8, 39.45)), va, vb]
    plights(mb, F, -16.0, 5.5, 26.8, 39.45, z1, low2, ex2 + [cof], 3.0, 3.0)
    # ---- party walls: atrium / east wing (floor-1 lab door; floor-2 corridor u 21.0-22.6 continues north)
    pwall(mb, F, 5.03, 39.625, 26.8, 39.625, 0.0, 13.3, th=0.35, mat="int_wall_gw",
          holes=[(5.4, 6.8, 0.15, 2.5), (21.15, 22.45, 7.9, 10.1)])
    lob = uvp(LOBBY)
    slab(mb, lob, [], 0.15, 0.15, "terrazzo", None, "int_white")
    slab(mb, lob, [], 4.0, 0.0, None, "ceil_bar")
    for poly in VOL["gw_east"]:
        P = ccw([tuple(p) for p in poly])
        for i in range(len(P)):
            party_runs(mb, P[i], P[(i + 1) % len(P)], 4.0, 4.6, only=4.6)
    plights(mb, F, 3.8, 50.7, 9.2, 56.1, 4.0, lob, (), 1.6, 1.6)


def build_east_interior(mb):
    F = BAR
    east = uvp(EAST)
    sth = uvp(rect(E_ST[0], E_ST[1] + 1.3, E_ST[2], E_ST[3]))
    slab(mb, east, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, east, [sth], zt, zt - zb, "vinyl", "ceil_bar", "int_white")
    slab(mb, east, [], 15.45, 0.0, None, "ceil_bar")
    fam = dict(FAM["gw18"], end=0.45, pitch=2.9)
    npr = edge_piers(VOL["gw_east"][0], -Vector(V2), fam, F)
    spr = edge_piers(VOL["gw_east"][0], Vector(V2), fam, F)
    ex = [uvp(rect(EW - 0.3, ES - 0.3, 26.8, 53.99))]
    # ---- floor 1: high-bay lab open to the side lobby, stair enclosure
    grid_fill(mb, F, -5.0, 40.4, 22.4, 53.6, 0.15, east, "machine", ex + [uvp(rect(2.5, 47.5, 9.5, 54.0))],
              sa=3.4, sb=2.6)
    plights(mb, F, -6.0, 39.8, 26.8, 54.0, 7.3, east, ex, 3.0, 3.0)
    for (z0, z1) in ((0.15, 7.3), (7.9, 11.75), (12.9, 15.45)):
        wall(mb, F, EW, ES, EW, 53.99, z0, z1, doors=(45.15,))
        wall(mb, F, EW, ES, 26.8, ES, z0, z1)
    ustair(mb, F, *E_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, F.p(E_ST[0], E_ST[1] + 1.3), F.p((E_ST[0] + E_ST[2]) / 2, E_ST[1] + 1.3), 12.9)
    # ---- floors 2 and 3: corridor v 44.5-46.5, offices / classroom on the north, labs in the sawtooth bays
    for k, (z0, z1) in enumerate(((7.9, 11.75), (12.9, 15.45))):
        F.box(mb, "terrazzo", -0.5, 44.5, EW, 46.5, z0, z0 + 0.006, skip=("bottom",))
        lights(mb, F, 0.0, 44.5, 22.6, 46.5, z1, sa=3.0, sb=2.0)
        e = [4.75] + [snap(x, npr) for x in (9.4, 14.1, 18.6)] + [EW]
        kinds = ("office", "class", "office", "open") if k == 0 else ("office",) * 4   # F2: link to the atrium
        row(mb, F, [(x, y, kd) for x, y, kd in zip(e, e[1:], kinds)], 39.8, 44.5, z0, z1, 44.5, "-b",
            front="-a", ends=(False, False))
        s1 = snap(14.5, spr)
        pwall(mb, F, -0.5, 46.5, EW, 46.5, z0, z1, doors=(1.0, 7.0, s1 + 1.0))
        wall(mb, F, 6.04, 46.5, 6.04, 50.6, z0, z1)
        wall(mb, F, s1, 46.5, s1, 53.9, z0, z1)
        grid_fill(mb, F, -6.0, 46.8, 22.6, 53.8, z0, east, "bench" if k == 0 else "desk", ex, sa=3.6, sb=2.6)
        plights(mb, F, -6.0, 46.6, 22.8, 54.0, z1, east, ex, 2.8, 2.6)
    # ---- party walls: gw_east / 1929 above the 1929 roof belongs to the facade; nothing else to add


def build_interior(M, root):
    """r03 interior: one object per material for each part, all parented to AssetRoot (first-pass interior objects
    stay in the hidden ME_FirstPass_Interior_Superseded_r03 collection)."""
    parts = (("Interior_1932_Bar", build_bar_interior), ("Interior_1929", build_1929_interior),
             ("Interior_1942_1948", build_1942_interior), ("Interior_Gatewood_W", build_w_interior),
             ("Interior_Gatewood_Court", build_g3_interior), ("Interior_Gatewood_East", build_east_interior),
             ("Interior_Gatewood_Atrium", build_atrium))
    n = 0
    for name, fn in parts:
        mb = MB()
        fn(mb)
        n += len(mb.build(PFX + name, M, root))
    return n
