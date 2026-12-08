# Math Sciences second pass (r02) - ground storey: canopies, open breezeway, south core, north lobby, NW vestibule,
# neck. Exec'd by the main builder after the tower file (uses its constants). Evidence: PURDUE_EVENTS_EAST (E side:
# deep canopy fascia with V-notches, open breezeway with columns and soffit downlights, white walls with punched
# silver doors), PURDUE_ALUMNUS_2019 + OEP_MATH (breezeway), GIS FID 227 (W canopy edge), FLICKR_4062109632 (W side),
# RCAC2024_NEWS (NW vestibule). RESEARCH ANSWER 9 (research 197de67e): 3 x 4 column grid, breezeway open north to
# y 6.87 except the recessed east lobby wing, door sets on x 13.30, precast NW vestibule S wall.
import hashlib as _hl


def _ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def _rnd(*k):
    return int(_hl.md5(repr(k).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def storefront(F, mb, u0, u1, z0, z1, pitch=1.525, transom=2.30, doors=(), ends=(True, True), mat=None):
    """Clear-anodized storefront: glass + mullions; doors = list of u centres (double door 1.8 wide).
    No two crossing members share a face plane (coincident faces render black in Cycles): mullions -0.055..0.035,
    rails -0.06..0.04, door jambs -0.08..0.045 stopping under the door transom bar, no mullion inside a door
    opening; ends=(False, .) drops an end mullion that an adjoining storefront already provides."""
    S = M[mat or "silver"]
    F.rect(mb, M["glass"], u0, u1, z0, z1)
    n = max(1, int(round((u1 - u0) / pitch)))
    p = (u1 - u0) / n
    for i in range(n + 1):
        u = u0 + i * p
        if (i == 0 and not ends[0]) or (i == n and not ends[1]) or any(abs(u - d) < 1.04 for d in doors):
            continue
        F.slab(mb, S, u - 0.03, u + 0.03, z0 + 0.002, z1 - 0.002, -0.055, 0.035)  # ends hidden inside the rails
    F.slab(mb, S, u0, u1, z0, z0 + 0.10, -0.06, 0.04)
    F.slab(mb, S, u0, u1, z1 - 0.08, z1, -0.06, 0.04)
    for d in doors:
        F.slab(mb, S, d - 0.95, d + 0.95, transom - 0.04, transom + 0.04, -0.08, 0.04)
        for u in (d - 0.95, d, d + 0.95):
            F.slab(mb, S, u - 0.05, u + 0.05, z0 + 0.002, transom - 0.04, -0.08, 0.045)
        for s in (-1, 1):
            F.slab(mb, S, d + s * 0.45 - 0.02, d + s * 0.45 + 0.02, 0.95, 1.05, -0.12, -0.08)
    for i in range(n):
        uc = u0 + (i + 0.5) * p
        if all(abs(uc - d) > 1.2 for d in doors):
            F.slab(mb, S, u0 + i * p, u0 + (i + 1) * p, transom - 0.03, transom + 0.03, -0.05, 0.03)


def punched_door(F, mb, uc, w, z_door=2.20, z_top=2.75):
    """Glazed door set in a white wall (PURDUE_EVENTS_EAST): white reveals, silver frame, transom, stiles."""
    S = M["silver"]
    u0, u1 = uc - w / 2, uc + w / 2
    F.reveal(mb, M["white"], u0, u1, 0.0, z_top, 0.0, 0.10, "lrt")
    F.rect(mb, M["glass"], u0, u1, 0.0, z_top, depth=0.10)
    a0, a1 = u0 + 0.005, u1 - 0.005
    F.slab(mb, S, a0, a0 + 0.06, 0.0, z_top - 0.005, 0.03, 0.09)  # jambs (5 mm off the reveals)
    F.slab(mb, S, a1 - 0.06, a1, 0.0, z_top - 0.005, 0.03, 0.09)
    F.slab(mb, S, a0 + 0.06, a1 - 0.06, z_top - 0.065, z_top - 0.005, 0.03, 0.09)  # head
    F.slab(mb, S, a0 + 0.06, a1 - 0.06, z_door - 0.03, z_door + 0.03, 0.03, 0.09)  # transom bar
    F.slab(mb, S, a0 + 0.06, a1 - 0.06, 0.0, 0.12, 0.03, 0.09)  # bottom rail
    n = max(2, int(round(w / 0.95)))
    for k in range(1, n):
        u = u0 + k * w / n
        F.slab(mb, S, u - 0.03, u + 0.03, 0.12, z_door - 0.03, 0.03, 0.09)  # stiles
    return (u0, u1, 0.0, z_top)


def build_ground():
    g, bz = MB("Ground"), MB("Breezeway")
    W = M["white"]
    # RA9: open breezeway from the south core (y -21.46) north to the full-width north end core (y 6.87..13.35), except
    # the recessed east lobby wing x 9.80..13.30, y -2.45..6.87. This replaces the r02-draft lobby (S wall y -4.59,
    # walls x -4.30 / 15.80), which the PURDUE_EVENTS_EAST rays and PURDUE_ALUMNUS_2019 contradict.
    BY0, BN = -21.46, 6.87
    LWX0, LWX1, LWY0 = 9.80, 13.30, -2.45
    ZS = 3.60  # RA7: breezeway soffit / canopy underside 3.55-3.60 (EVENTS calibrated); canopy roof 4.35 = BELT0
    # --- west canopy (GIS edge with V-notches) + flush fascia band north of the half notch ---
    edge = [(-7.136, -21.46), (-7.052, -17.79), (-5.982, -17.143), (-5.917, -16.564), (-7.07, -15.733),
            (-7.087, -11.789), (-5.922, -11.056), (-5.905, -10.419), (-7.013, -9.701), (-7.026, -5.638),
            (-5.852, -4.915), (-5.851, -4.351), (-7.019, -3.458), (-6.927, 0.437), (-5.81, 1.127),
            (-5.794, 1.785), (-6.974, 2.567), (-6.949, 6.524), (-5.814, 7.217)]
    g.prism(W, _ccw(edge + [(SZ_W, 7.217), (SZ_W, BY0)]), ZS, BELT0)
    g.box(W, SZ_W - 0.25, SZ_W, 7.217, SZ_N, ZS, BELT0, skip=("-y", "+x"))
    # --- east canopy: deep fascia with V-notches at the piers (PURDUE_EVENTS_EAST) ---
    XO, XI, XN = 18.55, 17.85, 17.60
    e = [(XN, SZ_S), (XN, -21.475), (XO, -20.525)]
    for c in (-16.85, -10.74, -4.63, 1.46):
        e += [(XO, c - 0.90), (XI, c - 0.29), (XI, c + 0.29), (XO, c + 0.90)]
    e += [(XO, 6.395), (XN, 7.345), (XN, SZ_N)]
    g.prism(W, _ccw(e + [(SZ_E, SZ_N), (SZ_E, SZ_S)]), ZS, BELT0)
    # --- open breezeway: soffit with downlights, columns with joint rings, paving ---
    for (x0, x1, y0, y1) in ((SZ_W, SZ_E, BY0, LWY0), (SZ_W, LWX0, LWY0, BN), (LWX1, SZ_E, LWY0, BN)):
        bz.hrect(M["soffit"], x0, x1, y0, y1, ZS, up=False)
        bz.hrect(M["paving"], x0, x1, y0, y1, 0.004)
    # columns (RA9: BOT2022_EXB 600-DPI plan, RCAC2024_NEWS G plan, PURDUE_EVENTS_EAST P1..P9 with the review_r01
    # camera, PURDUE_ALUMNUS_2019, FLICKR_4062109632): 12 freestanding 0.86 m precast-clad columns on the 3 x 4 grid
    # x -2.45 / 5.88 / 14.21 by y -16.85 / -10.74 / -4.63 / 1.46 (between the window pairs, on the canopy V-notches);
    # no columns on the outer facade lines (the side zones and canopies cantilever)
    cols = [(x, y) for y in (-16.85, -10.74, -4.63, 1.46) for x in (-2.45, 5.88, 14.21)]
    CH = 0.43
    for x in (-3.78, 0.0, 3.0, 6.0, 9.0, 12.0, 15.60):
        for y in (-20.0, -17.0, -14.0, -11.0, -8.0, -5.0, -2.0, 1.0, 4.0):
            in_wing = LWX0 - 0.3 < x < LWX1 + 0.3 and y > LWY0 - 0.3
            if not in_wing and all(abs(x - cx) > CH + 0.3 or abs(y - cy) > CH + 0.3 for cx, cy in cols):
                disc(bz, M["downlight"], x, y, ZS - 0.005, 0.12)
    for x, y in cols:
        bz.box(W, x - CH, x + CH, y - CH, y + CH, 0.0, ZS, skip=("-z", "+z"))
        for zr in (0.90, 1.80, 2.70):  # 3 panel joints (RA7)
            bz.box(M["joint"], x - CH - 0.003, x + CH + 0.003, y - CH - 0.003, y + CH + 0.003, zr - 0.006, zr + 0.006,
                   skip=("-z", "+z"))
    # --- south core (y -27.05..-21.46): white walls, punched door, curb; shallow interior behind the door ---
    Fn = Facade((SZ_E, BY0), (SZ_W, BY0))
    Fn.wall(g, W, 0.0, Fn.L, 0.0, ZS, [punched_door(Fn, g, SZ_E - 15.6, 1.9)])
    Facade((SZ_E, SZ_S), (SZ_E, BY0)).rect(g, W, 0.0, BY0 - SZ_S, 0.0, ZS)
    g.box(M["curb"], SZ_E, 17.75, SZ_S, BY0, 0.0, 0.55, skip=("-x", "-y", "-z"))
    g.hrect(M["int_ceiling"], SZ_W, SZ_E, -24.0, BY0, ZS - 0.01, up=False)
    g.hrect(M["terrazzo"], SZ_W, SZ_E, -24.0, BY0, 0.003)
    Facade((SZ_E, -24.0), (SZ_W, -24.0)).rect(g, M["int_wall"], 0.0, SZ_E - SZ_W, 0.0, ZS - 0.01)
    # --- north end core (y 6.87..13.35, full width) and recessed east lobby wing (RA9): white precast walls ---
    # E lobby wall x 13.30 (0.91 m west of column (14.21, 1.46)); door sets (RA9, PURDUE_EVENTS_EAST, camera bias
    # removed): y -1.95..-0.35 (1.60 m) and y 3.95..6.15 (2.20 m incl. sidelites), height 2.55
    Fl = Facade((LWX1, LWY0), (LWX1, BN))
    Fl.wall(g, W, 0.0, Fl.L, 0.0, ZS, [punched_door(Fl, g, -1.15 - LWY0, 1.60, z_door=2.13, z_top=2.55),
                                        punched_door(Fl, g, 5.05 - LWY0, 2.20, z_door=2.13, z_top=2.55)])
    Facade((LWX0, LWY0), (LWX1, LWY0)).rect(g, W, 0.0, LWX1 - LWX0, 0.0, ZS)  # wing S wall (corner at EVENTS u 738)
    Facade((LWX0, BN), (LWX0, LWY0)).rect(g, W, 0.0, BN - LWY0, 0.0, ZS)  # wing W wall: no photo, solid (ESTIMATE)
    Facade((SZ_W, BN), (LWX0, BN)).rect(g, W, 0.0, LWX0 - SZ_W, 0.0, ZS)  # north core S wall, W and centre
    Facade((LWX1, BN), (SZ_E, BN)).rect(g, W, 0.0, SZ_E - LWX1, 0.0, ZS)  # north core S wall, E return
    Facade((SZ_E, BN), (SZ_E, SZ_N)).rect(g, W, 0.0, SZ_N - BN, 0.0, ZS)  # E face north of the lobby (RA8)
    Fw = Facade((SZ_W, SZ_N), (SZ_W, BN))  # W face: solid y 11.9..13.35 and 6.87..9.0, NW vestibule opening between
    Fw.rect(g, W, 0.0, SZ_N - 11.9, 0.0, ZS)
    Fw.rect(g, W, SZ_N - 11.9, SZ_N - 9.0, 3.05, ZS)  # RA8 (b): vestibule fascia line 3.05-3.60 under the canopy soffit
    Fw.rect(g, W, SZ_N - 9.0, Fw.L, 0.0, ZS)
    for (x0, x1, y0, y1) in ((LWX0, LWX1, LWY0, BN), (SZ_W, SZ_E, BN, SZ_N)):
        g.hrect(M["int_ceiling"], x0, x1, y0, y1, ZS - 0.01, up=False)
        g.hrect(M["terrazzo"], x0, x1, y0, y1, 0.003)
    g.box(M["int_wall"], 3.0, 9.0, 7.40, 12.4, 0.0, ZS - 0.01, skip=("-z", "+z"))  # north stair core block
    for (x0, x1, y0, y1) in ((-7.15, SZ_W, BY0, 9.0), (-7.15, SZ_W, 11.9, SZ_N), (SZ_E, 18.58, SZ_S, SZ_N)):
        g.hrect(M["paving"], x0, x1, y0, y1, 0.004)
    # RA8 (c) (PURDUE_EVENTS_EAST, calibrated): low backless precast bench in front of the E wall north of the lobby,
    # y 9.6..13.8, x 17.9..18.5, seat slab 0.38-0.52 on two inset pedestals
    g.box(W, 17.90, 18.50, 9.60, 13.80, 0.38, 0.52)
    for yl in (10.30, 13.10):
        g.box(W, 18.02, 18.38, yl - 0.20, yl + 0.20, 0.0, 0.38, skip=("-z", "+z"))
    # --- NW vestibule (RCAC2024_NEWS): white north wall with slot window and sconce, storefronts W and S ---
    nx0, nx1, ny0, ny1 = -10.75, SZ_W, 9.0, 11.9
    Fv = Facade((nx1, ny1), (nx0, ny1))
    h = (2.30, 2.90, 0.60, 2.60)
    Fv.wall(g, W, 0.0, Fv.L, 0.0, 3.10, [h])
    Fv.reveal(g, W, *h, 0.0, 0.10)
    Fv.rect(g, M["hopper"], *h, depth=0.10)
    Fv.slab(g, M["frame"], 4.75, 4.95, 2.20, 2.45, -0.06, 0.01)
    Fw2 = Facade((nx0, ny1), (nx0, ny0))
    Fw2.rect(g, W, 0.0, 0.70, 0.0, 2.90)
    # the W storefront stops 0.05 m short of the S wall, so no rail end face lies in the S wall plane (coincident faces
    # render black); a white sliver closes the corner
    storefront(Fw2, g, 0.70, Fw2.L - 0.05, 0.0, 2.90, pitch=1.10, transom=2.20, doors=(1.80,))
    Fw2.rect(g, W, Fw2.L - 0.05, Fw2.L, 0.0, 2.90)
    Fw2.rect(g, W, 0.0, Fw2.L, 2.90, 3.10)
    # RA9 (PURDUE_ALUMNUS_2019): the vestibule S wall (y 9.0) is smooth precast, not a storefront as in the r02 draft
    Fs2 = Facade((nx0, ny0), (nx1, ny0))
    Fs2.rect(g, W, 0.0, Fs2.L, 0.0, 3.10)
    g.box(W, -10.80, nx1, 8.95, 11.95, 3.10, 3.65, skip=("+x",), mats={"+z": M["membrane_light"]})
    band(g, M["metal_dark"], [(nx1, 11.95), (-10.80, 11.95), (-10.80, 8.95), (nx1, 8.95)], 3.65, 3.70, 0.01,
         inn=0.08, closed=False, inner_z0=3.65)
    g.hrect(M["int_ceiling"], nx0 + 0.05, nx1, ny0 + 0.05, ny1 - 0.05, 2.89, up=False)
    g.hrect(M["terrazzo"], nx0, nx1, ny0, ny1, 0.003)
    # --- neck: glazed link to the north wing; entrance canopy on the east side only ---
    kx0, kx1, ky0, ky1 = -2.64, 15.0, CB_N, 18.08
    g.box(W, kx0, kx1, ky0, ky1, 3.40, 4.40, skip=("-z", "-y", "+y"), mats={"+z": M["membrane"]})
    g.hrect(M["int_ceiling"], kx0, kx1, ky0, ky1, 3.39, up=False)
    g.hrect(M["terrazzo"], kx0, kx1, ky0, ky1, 0.004)
    for A, B_ in [((kx0, ky1), (kx0, ky0)), ((kx1, ky0), (kx1, ky1))]:
        Fk = Facade(A, B_)
        storefront(Fk, g, 0.0, Fk.L, 0.0, 3.40, pitch=1.67, transom=2.4, doors=(Fk.L / 2,))
    g.box(W, kx1, 16.5, 15.0, 17.95, 3.70, 4.30, skip=("-x",))
    return g.build(COLL, ROOT) + bz.build(COLL, ROOT)
