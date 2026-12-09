# ======================================================================== r03 interior: Gatewood W block and courtyard block


def w_excl(fl):
    """Areas of the W block that are not the open g2 zone on floor fl (1, 2, 3), as xy polygons."""
    ex = [uvp(rect(-30.6, 8.45, -4.11, 10.75)), uvp(rect(-17.7, 10.6, -4.11, 13.95)),
          gfp(rect(W_ST[0] - 0.7, W_ST[1] - 0.7, W_ST[2] + 0.7, W_ST[3] + 0.4))]
    ex.append(uvp(rect(-28.7, 2.85, -4.11, 10.75)) if fl == 1 else uvp(rect(-26.2, 2.85, -4.11, 8.6)))
    return ex


def build_w_interior(mb):
    F = BAR
    wf1, wup = uvp(W_F1), uvp(W_UP)
    sth = gfp(rect(W_ST[0], W_ST[1] + 1.3, W_ST[2], W_ST[3]))
    slab(mb, wf1, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, wup, [sth], zt, zt - zb, "carpet", "ceil_bar", "int_white")
    slab(mb, wup, [], 15.45, 0.0, None, "ceil_bar")
    se = piers(uv(-28.61, 14.30), uv(-3.76, 14.30), FAM["gw16"], BAR)
    s13, s85, s175 = snap(-13.0, se), snap(-8.5, se), snap(-17.5, se)
    # ---- floor 1 (0.15, double height to 7.3)
    z0, z1 = 0.15, 7.3
    wall(mb, F, -25.87, 4.15, -25.87, 7.4, z0, 4.6)                     # vestibule 1H12 behind the portal
    wall(mb, F, -20.91, 4.15, -20.91, 8.525, z0, z1)
    wall(mb, F, -25.87, 7.4, -20.91, 7.4, z0, 4.6, doors=(-24.5, -22.3), mat="rail_glass", th=0.04, dh=2.6, dw=1.6)
    F.box(mb, "int_white", -25.87, 4.15, -20.91, 7.4, 4.6, 4.66, fm={"bottom": "ceil_bar"})
    F.box(mb, "int_wall_gw", -25.87, 4.15, -20.91, 4.3, 4.66, z1)
    lights(mb, F, -25.5, 4.5, -21.3, 7.0, 4.6, sa=2.0, sb=1.6)
    F.box(mb, "wood", -27.7, 8.1, -26.6, 10.3, z0, z0 + 1.05)            # lobby: reception desk, seating
    F.box(mb, "lab_top", -27.75, 8.05, -26.55, 10.35, z0 + 1.05, z0 + 1.1)
    sofa(mb, F, -25.0, 9.7, 2.4, 0.8, z0, back="+b")
    sofa(mb, F, -22.3, 9.7, 1.2, 0.8, z0, back="+b")
    lights(mb, F, -28.0, 7.7, -21.2, 10.4, z1, sa=2.3, sb=1.4)
    iwall(mb, F, -20.91, 8.525, -4.11, 8.525, z0, z1, doors=(-19.7, -6.2))   # Research Lab 1164 (high bay)
    grid_fill(mb, F, -20.4, 3.5, -4.6, 8.0, z0, wf1, "machine", sa=3.4, sb=2.25)
    for b in (3.3, 8.1):   # bridge-crane runway beams and the bridge with its hoist
        F.box(mb, "metal_dark", -20.8, b - 0.12, -4.25, b + 0.12, 6.3, 6.6)
    F.box(mb, "metal_dark", -12.6, 3.2, -12.2, 8.2, 6.0, 6.3)
    F.box(mb, "machine", -12.55, 5.4, -12.25, 5.9, 5.4, 6.0)
    lights(mb, F, -20.5, 3.3, -4.5, 8.1, z1, sa=3.3, sb=2.4)
    F.box(mb, "int_white", -20.91, 8.6, -4.11, 10.6, 4.0, 4.06, fm={"bottom": "ceil_bar"})   # corridor ceiling
    lights(mb, F, -20.6, 8.6, -4.4, 10.6, 4.0, sa=2.4, sb=2.0)
    row(mb, F, [(s175, s13, "rest"), (s13, -8.7, "rest"), (-8.7, -6.3, "open"), (-6.3, -4.11, "office")],
        10.675, 13.95, z0, z1, 10.675, "+b", ceil=4.0, ends=(True, False))
    grid_fill(mb, GF, -15.5, 0.5, -0.5, 18.5, z0, wf1, "machine", w_excl(1), sa=3.4, sb=2.6)
    plights(mb, GF, -15.5, 0.5, -0.5, 18.5, z1, wf1, w_excl(1)[2:3], 3.0, 3.0)
    # ---- floors 2 and 3 (offices and conference rooms on the mall side, lab / open office in the g2 tail)
    nw = [-26.1, -23.39, -19.5, -15.53, -12.28, -9.035, -4.11]   # pier centres of the NW face
    for k, (z0, z1) in enumerate(((7.9, 11.75), (12.9, 15.45))):
        F.box(mb, "vinyl", -30.5, 8.6, -4.11, 10.6, z0, z0 + 0.006, skip=("bottom",))
        lights(mb, F, -30.2, 8.6, -4.4, 10.6, z1, sa=3.25, sb=2.0)
        mr = [(x, y, "office") for x, y in zip(nw, nw[1:])]
        if k == 0:   # conference rooms 2163-2165
            mr[2:5] = [(x, y, "class") for (x, y, _) in mr[2:5]]
            sr = [(s175, s13, "rest"), (s13, -9.0, "office"), (-9.0, -6.0, "open"), (-6.0, -4.11, "office")]
        else:
            sr = [(s175, s13, "rest"), (s13, s85, "office"), (s85, -4.11, "office")]
        row(mb, F, mr, 2.85, 8.525, z0, z1, 8.525, "-b", front="-a", ends=(True, False))
        row(mb, F, sr, 10.675, 13.95, z0, z1, 10.675, "+b", ends=(True, False))
        grid_fill(mb, GF, -15.5, 0.5, -0.5, 18.5, z0, wup, ("desk", "bench")[k], w_excl(2), sa=3.6, sb=3.0)
        plights(mb, GF, -15.5, 0.5, -0.5, 18.5, z1, wup, w_excl(2)[2:3], 3.0, 3.0)
    # ---- W stair (switch-back against the SW wall) with its enclosure
    ustair(mb, GF, *W_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, GF.p(W_ST[0], W_ST[1] + 1.3), GF.p((W_ST[0] + W_ST[2]) / 2, W_ST[1] + 1.3), 12.9)
    for z0, z1 in ((0.15, 7.3), (7.9, 11.75), (12.9, 15.45)):
        wall(mb, GF, W_ST[0] - 0.1, W_ST[1], W_ST[0] - 0.1, W_ST[3], z0, z1)
        wall(mb, GF, W_ST[2] + 0.1, W_ST[1], W_ST[2] + 0.1, W_ST[3], z0, z1, doors=(W_ST[1] + 0.65,))
    # ---- party walls: g1 / atrium (cased links at the corridor and the balcony), g1 / g3 corner, g2 / g3
    party_runs(mb, uv(-3.76, 14.30), uv(-3.76, 2.30), 0.0, 13.3, only=13.3,
               cased=[(3.9, 5.5, 0.15, 3.4), (3.9, 5.5, 7.9, 10.2)])
    party_runs(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), 0.0, 13.3, only=13.3,
               cased=[(20.11, 22.11, 0.15, 3.4), (19.61, 22.61, 7.9, 10.2)])
    party_runs(mb, uv(-28.61, 14.30), uv(-3.76, 14.30), 0.0, 16.0, only=20.0)
    party_runs(mb, GF.p(0.0, 19.1), GF.p(0.0, 0.0), 0.0, 15.8, clip=(0.0, 18.42),
               cased=[(15.6, 17.6, 0.15, 3.4), (15.6, 17.6, 7.9, 10.2), (15.6, 17.6, 12.9, 15.2)])


def store_wins(s0, s1, doors, cuts, dw=1.0, pier=0.35, maxw=3.0, za=0.6, zb=3.45):
    """r06: storefront lights filling the free stretches of a wall line between doors and cross walls."""
    blk = sorted([(d - dw / 2 - 0.25, d + dw / 2 + 0.25) for d in doors] + [(c - 0.3, c + 0.3) for c in cuts] +
                 [(s0 - 9.0, s0 + 0.3), (s1 - 0.3, s1 + 9.0)])
    free, cur = [], s0 - 9.0
    for a, b in blk:
        if a > cur:
            free.append((cur, a))
        cur = max(cur, b)
    wins = []
    for a, b in free:
        L = b - a
        if L < 1.2:
            continue
        n = max(1, int(math.ceil((L + pier) / (maxw + pier))))
        w = (L - (n - 1) * pier) / n
        for k in range(n):
            wins.append((a + w / 2 + k * (w + pier), w, za, zb))
    return wins


def storefront(mb, F, a0, a1, b, z0, z1, doors, cuts, side=-1):
    """r06 (review_r05 I3, photo I18): the atrium-side wall of the courtyard block is a run of large dark-bronze
    storefront / display windows (two lights with a slim transom) on a low base, glass display cabinets on the
    piers and lounge groups along it. Window sizes are estimates read from I18. side = direction of the atrium."""
    wins = store_wins(a0, a1, doors, cuts, za=z0 + 0.45, zb=z0 + 3.3)
    wall(mb, F, a0, b, a1, b, z0, z1, doors=doors, wins=wins)
    e = 0.087
    for (c, w, za, zb) in wins:
        F.box(mb, "frame", c - w / 2, b - e, c + w / 2, b + e, za + 2.25, za + 2.31)            # transom
        F.box(mb, "frame", c - w / 2 - 0.04, b - e - 0.01, c + w / 2 + 0.04, b + e + 0.01, za - 0.06, za)  # sill
    for c in cuts:   # glass display cabinets on the piers (wood plinth, lit glass case, wood cornice)
        bo, bi = b + side * 0.09, b + side * 0.62
        F.box(mb, "wood", c - 0.48, bo, c + 0.48, bi, z0, z0 + 0.82)
        F.box(mb, "glass", c - 0.45, bo, c + 0.45, bi, z0 + 0.82, z0 + 2.05)
        for s in (c - 0.45, c + 0.42):
            F.box(mb, "wood", s, bo, s + 0.03, bi, z0 + 0.82, z0 + 2.05)
        for zs in (1.25, 1.65):
            F.box(mb, "lab_top", c - 0.43, bo + side * 0.03, c + 0.43, bi - side * 0.03, z0 + zs, z0 + zs + 0.02)
        F.box(mb, "int_light", c - 0.43, bo + side * 0.03, c + 0.43, bi - side * 0.03, z0 + 2.0, z0 + 2.03)
        F.box(mb, "wood", c - 0.5, bo, c + 0.5, bi + side * 0.02, z0 + 2.05, z0 + 2.2)
    for (c, w, za, zb) in wins[::2]:   # lounge groups: sofa against the base, two lounge chairs and a low table
        if w < 2.0:
            continue
        s = side
        sofa(mb, F, c - 0.9, min(b + s * 0.95, b + s * 0.15), 1.8, 0.8, z0, back=("+b" if s < 0 else "-b"))
        for da in (-0.55, 0.55):
            bc = b + s * 2.75
            sofa(mb, F, c + da - 0.4, min(bc, bc + s * 0.8), 0.8, 0.8, z0, back=("-b" if s < 0 else "+b"))
        bt = b + s * 1.55
        F.box(mb, "wood", c - 0.5, min(bt, bt + s * 0.6), c + 0.5, max(bt, bt + s * 0.6), z0, z0 + 0.4)


def build_g3_interior(mb):
    F = GF
    g3p = gfp(G3P)
    sth = gfp(rect(G3_ST[0], G3_ST[1] + 1.3, G3_ST[2], G3_ST[3]))
    well = rect(6.5, 6.5, 27.7, 12.6)
    wellb = rect(6.38, 6.38, 27.82, 12.72)  # bulkhead 0.12 m outside the brick light-well walls (no z-fighting)
    slab(mb, g3p, [], 0.15, 0.15, "terrazzo", None, "int_white")
    for zt, zb in GW_LV[1:]:
        slab(mb, g3p, [sth], zt, zt - zb, "carpet", "ceil_g3", "int_white")
    slab(mb, g3p, [gfp(wellb)], 19.4, 0.0, None, "ceil_g3")
    slab(mb, gfp(wellb), [], 17.5, 0.0, None, "ceil_g3")
    F.box(mb, "int_white", *wellb[0], *wellb[2], 17.5, 19.4, skip=("top", "bottom"))   # bulkhead under the well
    S = [Vector(p) for p in VOL["g3_south"]]
    fam = FAM["gw20"]
    sp = sorted(piers(S[0], S[1], fam, F) + piers(S[4], S[5], fam, F) +
                piers(S[2], S[3], dict(fam, rows=fam["rows"][1:]), F))
    a7, a28 = snap(8.8, sp), snap(28.0, sp)   # r04: a7 on the pier past the 6.4-7.6 window (snap(7.0) missed by 0.07)
    a5 = snap(5.1, sp)   # r04: F2 landing / first office wall on the pier between the 2.47-4.07 and 6.2-7.8 windows
    # ---- floor 1: corridor open to the atrium, interior-window wall, study rooms, labs 1185 / 1183, south lobby
    z0, z1 = 0.15, 7.3
    # r06 (review_r05 I3, I18): the whole atrium-side wall (b = 4.0) is a dark-bronze storefront run with display
    # cabinets on the cross-wall piers and lounge groups; the lounge opening is glazed with a central door
    storefront(mb, F, 3.8, 33.85, 4.0, z0, z1, doors=(5.4, a7 + 1.0, 17.7, 22.8, a28 + 1.0),
               cuts=(a7, 13.65, 21.75, a28))
    for a in (a7, 13.65, 21.75, a28):
        wall(mb, F, a, 4.0, a, 17.3 if a in (13.65, 21.75) else 18.75, z0, z1)
    wall(mb, F, 3.8, 11.4, a7, 11.4, z0, 4.0, doors=(5.4,))
    for r in (rect(3.8, 4.0, a7, 18.75), rect(0.0, 13.75, 3.8, 18.75)):
        F.box(mb, "int_white", *r[0], *r[2], 4.0, 4.06, fm={"bottom": "ceil_bar"})
        lights(mb, F, r[0][0] + 0.4, r[0][1] + 0.4, r[2][0] - 0.4, r[2][1] - 0.4, 4.0)
    grid_fill(mb, F, 3.9, 4.1, a7 - 0.1, 11.3, z0, g3p, "study", sa=3.0, sb=3.4)
    grid_fill(mb, F, 3.9, 11.5, a7 - 0.1, 18.6, z0, g3p, "study", sa=3.0, sb=3.4)
    grid_fill(mb, F, 0.1, 13.85, 3.7, 18.6, z0, g3p, "study", sa=3.6, sb=2.5)
    labroom(mb, F, a7 + 0.1, 4.1, 13.55, 18.65, z0)
    grid_fill(mb, F, 14.3, 5.2, 21.1, 16.4, z0, g3p, "lounge", sa=3.4, sb=3.7)
    grid_fill(mb, F, 21.9, 4.2, a28 - 0.1, 18.6, z0, g3p, "machine", sa=3.0, sb=2.8)
    labroom(mb, F, a28 + 0.1, 4.1, 33.75, 18.65, z0, machines=True)
    for a0, a1 in ((a7, 13.65), (13.65, 21.75), (21.75, a28), (a28, 33.85)):
        lights(mb, F, a0 + 0.4, 4.4, a1 - 0.4, 18.3, z1, sa=2.6, sb=2.8)
    lights(mb, F, 0.8, 0.6, 33.4, 3.6, z1, sa=3.4, sb=3.0)
    # ---- floor 2: balcony over the atrium, inner rooms, corridor, south offices on the window piers
    z0, z1 = 7.9, 11.75
    seg_rail(mb, F.p(19.72, 0.0), F.p(30.04, 0.0), z0)
    iwall(mb, F, 3.8, 4.0, 33.85, 4.0, z0, z1, doors=(5.0, 11.6, 18.4, 25.2, 31.0))
    row(mb, F, [(3.8, 10.6, "class"), (10.6, 17.4, "class"), (17.4, 24.2, "lab"), (24.2, 33.85, "lab")],
        4.0, 11.0, z0, z1, 11.0, "-b", front="-a")
    lights(mb, F, 0.8, 0.6, 33.4, 3.6, z1, sa=3.4, sb=3.0)
    lights(mb, F, 4.1, 11.1, 33.6, 13.5, z1, sa=3.4, sb=2.4)
    for (a0, a1, b1) in ((a5, 13.65, 18.75), (13.65, 21.75, 17.255), (21.75, 33.85, 18.75)):
        e = [a0] + [m for m in sp if a0 + 1.5 < m < a1 - 1.5] + [a1]
        row(mb, F, [(x, y, "office") for x, y in zip(e, e[1:])], 13.6, b1, z0, z1, 13.6, "+b", ends=(True, False))
    lights(mb, F, 0.4, 13.9, a5 - 0.4, 18.4, z1, sa=1.5, sb=2.4)
    # ---- floor 3: open research lab under the hip ceiling and the light-well bulkhead
    z0 = 12.9
    grid_fill(mb, F, 4.4, 0.8, 33.4, 18.2, z0, g3p, "bench", sa=4.2, sb=2.9)
    plights(mb, F, 0.5, 0.5, 33.6, 18.5, 19.4, g3p, [gfp(wellb)], 3.4, 3.0)
    lights(mb, F, 6.8, 6.8, 27.4, 12.3, 17.5, sa=3.4, sb=2.0)
    # ---- stair and enclosure (all floors)
    ustair(mb, F, *G3_ST, [0.15, 7.9, 12.9])
    seg_rail(mb, F.p(G3_ST[0], G3_ST[1] + 1.3), F.p((G3_ST[0] + G3_ST[2]) / 2, G3_ST[1] + 1.3), 12.9)
    for z0, z1 in ((0.15, 7.3), (7.9, 11.75), (12.9, 19.4)):
        wall(mb, F, 3.8, 4.0, 3.8, 13.75, z0, z1, doors=(4.85,))
        wall(mb, F, 0.0, 13.75, 3.8, 13.75, z0, z1)   # r04: 13.5 -> 13.75, clear of the F3 clerestory window (b 12.07-13.57)
    # ---- party walls: east wing / atrium corner (cased links), floor-3 strip above the atrium roof
    party_runs(mb, F.p(34.2, 19.1), F.p(34.2, 0.0), 0.0, 19.2,
               cased=[(5.5, 8.1, 0.15, 3.4), (5.5, 8.1, 7.9, 10.2), (5.5, 8.1, 12.9, 15.2)])
    party_runs(mb, F.p(34.2, 0.0), F.p(0.0, 0.0), 12.9, 13.3, only=13.3)
