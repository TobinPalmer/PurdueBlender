# Math Sciences second pass (r02) - low wings (SW block, south projection, north wing) and glazing support.
# Exec'd by the main builder after the tower and ground files (uses their constants and helpers).
# Evidence: GIS FID 227 polygons + LIDAR2018 heights + BRNG_DJI_0529 / GIO_ORTHO_2023 (roof layouts, stairs, units)
# + PURDUE_EVENTS_EAST (south projection east side). Door / stair / unit sizes are estimates from the photos.


def build_wings():
    lw = MB("LowWings")
    W, ST, MD = M["white"], M["steel"], M["metal_dark"]
    # --- SW block (white precast, GIS polygon): gravel stop, raised roof box, exterior steel stair ---
    sw = _ccw([(-15.112, -28.376), (-15.114, -24.718), (-18.815, -24.629), (-18.8, -21.596), (-7.136, -21.46),
               (SZ_W, -21.46), (SZ_W, -27.32), (-7.567, -27.351), (-7.569, -28.405)])
    lw.prism(W, sw, 0.0, 3.70, bottom=False, top_mat=M["membrane_light"])
    # gravel stop flush with the walls (0.04 proud would cross the manifest x bound on the GIS west edge)
    band(lw, MD, sw[3:] + sw[:3], 3.70, 3.76, 0.0, inn=0.15, closed=False, inner_z0=3.70, bottom=False)  # skips the tower edge
    lw.box(W, -14.2, -10.8, -24.8, -21.65, 3.70, 5.15, skip=("-z", "+z"))
    lw.box(MD, -14.24, -10.76, -24.84, -21.61, 5.15, 5.20)
    stair(lw, ST, "x", -14.6, -10.6, -29.4, -28.45, 0.0, 3.70)
    lw.box(ST, -10.6, -9.8, -29.4, -28.45, 3.62, 3.70)
    for yp in (-29.35, -28.50):
        beam(lw, ST, (-9.85, yp, 0.0), (-9.85, yp, 3.62), 0.06)
    # --- south projection: low west bay (roof 4.45) + east plant bay (deck 5.05, 2.55 m screen parapet) ---
    wb = [(-2.454, CB_S), (-2.303, -33.774), (2.40, -33.832), (2.40, CB_S)]
    band(lw, W, wb[:3], 0.0, 4.65, 0.0, inn=0.25, closed=False, inner_z0=4.45, bottom=False)
    lw.face(M["membrane"], [(x, y, 4.45) for x, y in offset_pts(wb[:3], -0.25, False) + [(2.40, CB_S)]])
    eb = [(2.40, CB_S), (2.40, -33.832), (12.922, -33.961), (12.829, CB_S)]
    band(lw, W, eb, 0.0, 7.60, 0.0, inn=0.25, closed=False, inner_z0=5.05, bottom=False)
    lw.face(M["membrane_light"], [(x, y, 5.05) for x, y in offset_pts(eb, -0.25, False)])
    for (x0, x1, y0, y1, zt) in [(4.5, 7.5, -33.2, -31.0, 7.1), (8.0, 11.5, -32.2, -31.0, 7.0)]:
        lw.box(M["hvac"], x0, x1, y0, y1, 5.05, zt, skip=("-z",))
        lw.box(M["hvac_dark"], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, zt, zt + 0.06, skip=("-z",))
    # east side: steel stair to a landing and an upper door; louvred ground door under the stair
    stair(lw, ST, "y", -33.6, -29.4, 12.95, 13.85, 0.0, 5.05)
    lw.box(ST, 12.95, 13.85, -29.4, -28.45, 4.97, 5.05)
    for xp in (12.98, 13.82):
        beam(lw, ST, (xp, -28.50, 0.0), (xp, -28.50, 4.97), 0.06)
    Fe2 = Facade((12.922, -33.961), (12.829, CB_S))
    Fe2.slab(lw, M["bronze"], 4.61, 5.51, 5.05, 7.05, -0.03, 0.01)
    Fe2.slab(lw, M["bronze"], 2.86, 4.66, 0.0, 2.40, -0.03, 0.01)
    Fe2.slab(lw, M["louvre"], 3.06, 4.46, 1.55, 2.20, -0.04, -0.02)
    for k in range(6):
        z = 1.58 + k * 0.10
        Fe2.slab(lw, M["louvre_slat"], 3.06, 4.46, z, z + 0.035, -0.06, -0.035)
    # west side: platform on legs over the west bay roof, short stair, upper door in the east bay wall
    lw.box(ST, 1.40, 2.38, -31.5, -30.5, 4.97, 5.05)
    for xp in (1.44, 2.34):
        for yp in (-31.46, -30.54):
            beam(lw, ST, (xp, yp, 4.45), (xp, yp, 4.97), 0.05)
    stair(lw, ST, "x", 0.80, 1.40, -31.5, -30.5, 4.45, 5.05)
    Facade((2.40, CB_S), (2.40, -33.832)).slab(lw, M["bronze"], 2.15, 3.05, 5.05, 7.05, -0.03, 0.01)
    # one-storey ground boxes under the side-zone south ends
    lw.box(W, -5.95, CB_W, CB_S, SZ_S, 0.0, BELT0, skip=("-z",))
    lw.box(W, CB_E, 17.87, CB_S, SZ_S, 0.0, BELT0, skip=("-z",))
    # --- north wing (GIS polygon): brick with pilasters, white band and white coping ---
    # north face set 0.12 m inside the GIS line (corners slid along the slanted edges) so the 0.12 m white band,
    # the 0.09 m pilasters and the coping stay inside the manifest y bound; the band face sits on the GIS line
    nw = _ccw([(-2.622, 18.098), (-1.448, 18.574), (-1.85, 20.325), (1.964, 33.685), (10.710, 33.681),
               (14.375, 20.379), (13.982, 18.832), (15.034, 18.034)])
    lw.prism(M["brick"], nw, 0.0, 5.55, top=False, bottom=False)
    band(lw, W, nw, 5.15, 5.35, 0.12)
    band(lw, W, nw, 5.55, 5.92, 0.06, inn=0.30, inner_z0=5.85)
    lw.face(M["membrane"], [(x, y, 5.85) for x, y in offset_pts(nw, -0.30)])
    for i in range(len(nw)):
        A, B_ = nw[i], nw[(i + 1) % len(nw)]
        if A[1] < 18.2 and B_[1] < 18.2:  # south edge meets the neck
            continue
        Fq = Facade(A, B_)
        n = int(round(Fq.L / 2.4))
        for k in range(1, n):
            u = Fq.L * k / n
            Fq.slab(lw, M["brick"], u - 0.225, u + 0.225, 0.0, 5.148, -0.09, 0.02)
    return lw.build(COLL, ROOT)


def build_support():
    """Glazing support behind every window (exterior work): ceilings, back walls, partitions, blinds."""
    s = MB("GlazingSupport")
    IW, IC, BL = M["int_wall"], M["int_ceiling"], M["blind"]
    side_floors = FL[:8]
    lo = [min(a, b) for a, b in zip(FL, FL_GIS)]  # r02: rooms span the kept GIS-level plates and the new frame levels
    tops_side = lo[1:8] + [min(SZ_DECK - 0.40, FL_GIS[8])]
    tops_cb = lo[1:9] + [CB_DECK - 0.40]
    for i, f in enumerate(side_floors):
        zc = tops_side[i] - 0.20
        fb = lo[i]
        if abs(f - FL[1]) < 1e-6:  # F03 library floor: keep existing interior, add plate ceiling only
            continue
        for (xa, xb, xback) in [(SZ_W + 0.18, CB_W + 0.15, CB_W + 0.15), (CB_E - 0.15, SZ_E - 0.18, CB_E - 0.15)]:
            s.hrect(IC, xa, xb, SZ_S, SZ_N, zc, up=False)
            Fb = Facade((xback, SZ_S), (xback, SZ_N)) if xa < 0 else Facade((xback, SZ_N), (xback, SZ_S))
            Fb.rect(s, IW, 0.0, Fb.L, fb - 0.02, zc)
            for py in MODB:  # partitions on the piers between window groups
                s.face(IW, [(xa, py, fb), (xb, py, fb), (xb, py, zc), (xa, py, zc)])
    # central south / north perimeter rooms (F02..F09; north skips F03; F10 has its own ceiling)
    for i, f in enumerate(FL[:8]):
        zc = tops_cb[i] - 0.20
        fb = lo[i]
        for (ya, yb, yback, north) in [(CB_S + 0.18, CB_S + 3.1, CB_S + 3.1, False), (CB_N - 3.1, CB_N - 0.18, CB_N - 3.1, True)]:
            if north and abs(f - FL[1]) < 1e-6:
                continue
            s.hrect(IC, CB_W + 0.15, CB_E - 0.15, ya, yb, zc, up=False)
            s.face(IW, [(CB_W + 0.15, yback, fb), (CB_E - 0.15, yback, fb), (CB_E - 0.15, yback, zc), (CB_W + 0.15, yback, zc)])
            for px in (3.0, 8.85):
                s.face(IW, [(px, ya, fb), (px, yb, fb), (px, yb, zc), (px, ya, zc)])
    s.hrect(IC, SZ_W + 0.18, SZ_E - 0.18, SZ_S + 0.18, SZ_N - 0.18, lo[2] - 0.19, up=False)  # F03 plate ceiling
    # F10 ceiling below the kept GIS roof level (36.48) so no legacy roof slab shows through the F10 vision panes
    s.hrect(IC, CB_W + 0.18, CB_E - 0.18, CB_S + 0.18, CB_N - 0.18, 36.10, up=False)

    def blinds(F, uc, floors, key):  # behind the vision panes, deterministic drops (most panes read light)
        for i, f in enumerate(floors):
            r = _rnd(key, i)
            if r < 0.12:
                continue
            top = f + VIS1 - 0.01
            drop = 0.45 + 0.64 * (r - 0.12) / 0.88
            F.rect(s, BL, uc - 0.36, uc + 0.36, top - drop, top, depth=0.24)
    for side in ("W", "E"):
        if side == "W":
            F = Facade((SZ_W, SZ_N), (SZ_W, SZ_S)); uy = lambda y: SZ_N - y
        else:
            F = Facade((SZ_E, SZ_S), (SZ_E, SZ_N)); uy = lambda y: y - SZ_S
        for yc in GROUPS_Y:
            for sgn in (-1, 1):
                blinds(F, uy(yc + sgn * STRIP_OFF), FL[:8], (side, yc, sgn))
        for yc, w in SINGLES:
            blinds(F, uy(yc), FL[:8], (side, "single", yc))
    for A, B_, key in [((SZ_W, SZ_S), (CB_W, SZ_S), "W"), ((CB_E, SZ_S), (SZ_E, SZ_S), "E"),
                       ((CB_W, SZ_N), (SZ_W, SZ_N), "W"), ((SZ_E, SZ_N), (CB_E, SZ_N), "E")]:
        F = Facade(A, B_)
        blinds(F, abs(END_X[key] - A[0]), FL[:8], ("end", A[0], A[1]))
    for A, B_, key in [((CB_W, CB_S), (CB_E, CB_S), "S"), ((CB_E, CB_N), (CB_W, CB_N), "N")]:
        F = Facade(A, B_)
        for sgn in (-1, 1):
            blinds(F, abs(PAIR_X - A[0]) + sgn * STRIP_OFF, FL[:9], (key, sgn))
    return s.build(COLL, ROOT)
