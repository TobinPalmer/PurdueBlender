# Math Sciences second pass - ground storey, low wings, glazing support. Exec'd by the main builder.
import hashlib as _hl


def _ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def _rnd(*k):
    return int(_hl.md5(repr(k).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def storefront(F, mb, u0, u1, z0, z1, pitch=1.525, transom=2.30, doors=(), ends=(True, True)):
    """Dark-bronze storefront: glass + mullions; doors = list of u centres (double door 1.8 wide).
    No two crossing members share a face plane (coincident faces render black in Cycles): mullions -0.055..0.035,
    rails -0.06..0.04, door jambs -0.08..0.045 stopping under the door transom bar, no mullion inside a door
    opening; ends=(False, .) drops an end mullion that an adjoining storefront already provides."""
    F.rect(mb, M["glass"], u0, u1, z0, z1)
    n = max(1, int(round((u1 - u0) / pitch)))
    p = (u1 - u0) / n
    for i in range(n + 1):
        u = u0 + i * p
        if (i == 0 and not ends[0]) or (i == n and not ends[1]) or any(abs(u - d) < 1.04 for d in doors):
            continue
        F.slab(mb, M["bronze"], u - 0.03, u + 0.03, z0, z1, -0.055, 0.035)
    F.slab(mb, M["bronze"], u0, u1, z0, z0 + 0.10, -0.06, 0.04)
    F.slab(mb, M["bronze"], u0, u1, z1 - 0.08, z1, -0.06, 0.04)
    for d in doors:
        F.slab(mb, M["bronze"], d - 0.95, d + 0.95, transom - 0.04, transom + 0.04, -0.08, 0.04)
        for u in (d - 0.95, d, d + 0.95):
            F.slab(mb, M["bronze"], u - 0.05, u + 0.05, z0, transom - 0.04, -0.08, 0.045)
        for s in (-1, 1):
            F.slab(mb, M["bronze"], d + s * 0.45 - 0.02, d + s * 0.45 + 0.02, 0.95, 1.05, -0.12, -0.08)
    rest = [d for d in doors]
    for i in range(n):
        uc = u0 + (i + 0.5) * p
        if all(abs(uc - d) > 1.2 for d in rest):
            F.slab(mb, M["bronze"], u0 + i * p, u0 + (i + 1) * p, transom - 0.03, transom + 0.03, -0.05, 0.03)


def build_ground():
    g = MB("Ground")
    W = M["white"]
    # --- west canopy (GIS edge with V-notches) ---
    edge = [(-7.136, -21.46), (-7.052, -17.79), (-5.982, -17.143), (-5.917, -16.564), (-7.07, -15.733),
            (-7.087, -11.789), (-5.922, -11.056), (-5.905, -10.419), (-7.013, -9.701), (-7.026, -5.638),
            (-5.852, -4.915), (-5.851, -4.351), (-7.019, -3.458), (-6.927, 0.437), (-5.81, 1.127),
            (-5.794, 1.785), (-6.974, 2.567), (-6.949, 6.524), (-5.814, 7.217)]
    wpoly = _ccw(edge + [(SZ_W, 7.217), (SZ_W, -21.46)])
    g.prism(W, wpoly, 2.95, 4.40, side_mat=M["white"], top_mat=M["white"])
    g.box(W, SZ_W - 0.25, SZ_W, 7.217, SZ_N, 2.95, 4.40)  # flush fascia band north of the half notch
    # --- east canopy (LiDAR extent, clipped to manifest bound x<=18.58) ---
    e = [(18.55, -20.2)]
    for yc in MODB[1:5]:  # notches on the piers between pairs (mirrors the GIS west edge)
        e += [(18.55, yc - 0.875), (17.60, yc - 0.275), (17.60, yc + 0.275), (18.55, yc + 0.875)]
    e += [(18.55, 11.0)]
    epoly = _ccw(e + [(SZ_E, 11.0), (SZ_E, -20.2)])
    g.prism(W, epoly, 2.95, 4.40)
    g.box(W, SZ_E, SZ_E + 0.25, 11.0, SZ_N, 2.95, 4.40)
    # soffits between face line and storefront line; columns at group centres
    g.hrect(M["soffit"], SZ_W, -4.30, -21.46, SZ_N, 2.95, up=False)
    g.hrect(M["soffit"], 16.10, SZ_E, -20.2, SZ_N, 2.95, up=False)
    for yc in GROUPS_Y:
        g.box(W, SZ_W, SZ_W + 0.5, yc - 0.25, yc + 0.25, 0.0, 2.95, skip=("-z", "+z"))
        g.box(W, SZ_E - 0.5, SZ_E, yc - 0.25, yc + 0.25, 0.0, 2.95, skip=("-z", "+z"))
    # storefronts
    Fw = Facade((-4.30, 11.9), (-4.30, -20.2))
    storefront(Fw, g, 0.0, Fw.L, 0.0, 2.95, doors=(11.9 - (-16.6), 11.9 - (-4.4), 11.9 - 10.45))
    Fe = Facade((16.10, -20.2), (16.10, 12.0))
    storefront(Fe, g, 0.0, Fe.L, 0.0, 2.95, doors=(-4.4 + 20.2, 1.7 + 20.2))
    # solid white end bays / ground boxes
    g.box(W, SZ_W, -4.30, -21.46, -20.2, 0.0, 2.95, skip=("-z",))
    # closes the arcade end at the vestibule's north line AND the north end of the west corridor (r01d: the
    # corridor x -4.30..CB_W was open to the north at y 11.9..13.35 and read as a black doorway in NW views)
    # (+y skipped: it was coplanar with the tower's white end face at y 13.35 and rendered black - not a void)
    g.box(W, SZ_W, CB_W + 0.15, 11.9, SZ_N, 0.0, 2.95, skip=("-z", "+y"))
    g.box(W, 16.10, SZ_E, -27.05, -20.2, 0.0, 4.40, skip=("-z", "-y"))  # r02: -y coplanar with the tower face y -27.05
    g.box(W, 16.10, SZ_E, 12.0, SZ_N, 0.0, 2.95, skip=("-z", "+y"))  # +y coplanar with the tower end face
    g.box(W, -5.95, CB_W, CB_S, SZ_S, 0.0, 4.40, skip=("-z",))
    g.box(W, CB_E, 17.87, CB_S, SZ_S, 0.0, 4.40, skip=("-z",))
    Fd = Facade((SZ_E, -27.05), (SZ_E, -20.2))
    u = -24.5 + 27.05
    Fd.slab(g, M["bronze"], u - 0.95, u + 0.95, 0.0, 2.35, -0.03, 0.0)
    Fd.slab(g, M["spandrel"], u - 0.85, u + 0.85, 0.08, 2.25, -0.035, -0.03)
    # paving under canopies, interior floor
    g.hrect(M["paving"], -7.15, -4.30, -21.46, 9.0, 0.004)  # split around the vestibule floor (no coplanar overlap)
    g.hrect(M["paving"], -7.15, SZ_W, 11.9, SZ_N, 0.004)
    g.hrect(M["paving"], 16.10, 18.58, -20.2, SZ_N, 0.004)
    g.hrect(M["terrazzo"], -4.30, 16.10, CB_S, CB_N, 0.003)
    # --- SW projection (white precast, GIS polygon) ---
    sw = _ccw([(-15.112, -28.376), (-15.114, -24.718), (-18.815, -24.629), (-18.8, -21.596), (-7.136, -21.46),
               (SZ_W, -21.46), (SZ_W, -27.32), (-7.567, -27.351), (-7.569, -28.405)])
    g.prism(W, sw, 0.0, 3.70, bottom=False, top_mat=M["membrane_light"])
    for i in range(len(sw)):
        A, B = sw[i], sw[(i + 1) % len(sw)]
        Fp = Facade(A, B)
        if Fp.L > 0.3 and not (abs(A[0] - SZ_W) < 1e-3 and abs(B[0] - SZ_W) < 1e-3):
            Fp.slab(g, W, 0.0, Fp.L, 3.70, 3.88 + 0.004 * (i % 3), 0.0, 0.25)  # corner overlaps: distinct tops
    g.box(W, -14.2, -10.8, -25.2, -21.9, 3.70, 5.20, skip=("-z",), mats={"+z": M["membrane_light"]})
    # --- south projection (white precast + roof units) ---
    sp = _ccw([(-2.454, CB_S), (-2.303, -33.774), (12.922, -33.961), (12.829, CB_S)])
    g.prism(W, sp, 0.0, 4.60, bottom=False, top_mat=M["membrane"])
    for i in range(3):
        A, B = sp[i], sp[i + 1]
        Fp = Facade(A, B)
        Fp.slab(g, W, -0.03, Fp.L + 0.03, 4.60, 5.00 + 0.004 * (i % 3), -0.03, 0.25)  # corner overlaps: distinct tops
    Fe2 = Facade((12.922, -33.961), (12.829, CB_S))
    u = 2.75
    Fe2.slab(g, M["bronze"], u - 0.95, u + 0.95, 0.0, 2.35, -0.03, 0.0)
    Fe2.slab(g, M["spandrel"], u - 0.85, u + 0.85, 0.08, 2.25, -0.035, -0.03)
    for (x0, x1, y0, y1, zt) in [(2.6, 5.0, -33.0, -30.0, 7.2), (5.6, 8.0, -33.0, -30.0, 7.4), (8.6, 11.0, -33.0, -30.0, 7.2),
                                 (3.0, 6.0, -29.7, -29.0, 6.0), (0.0, 2.0, -33.2, -31.2, 6.2)]:
        g.box(M["hvac"], x0, x1, y0, y1, 4.60, zt, skip=("-z",))
        g.box(M["hvac_dark"], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, zt, zt + 0.06, skip=("-z",))
    # --- NW projection: glazed vestibule ---
    nx0, nx1, ny0, ny1 = -10.75, SZ_W, 9.0, 11.9
    g.box(W, nx0, nx1, ny0, ny1, 2.90, 3.70, skip=("-z", "+x"), mats={"+z": M["membrane_light"]})
    g.hrect(M["int_ceiling"], nx0 + 0.05, nx1, ny0 + 0.05, ny1 - 0.05, 2.89, up=False)
    g.hrect(M["terrazzo"], nx0, -4.30, ny0, ny1, 0.004)  # whole vestibule incl. the arcade strip it encloses
    for A, B, dr in [((nx0, ny1), (nx0, ny0), (1.45,)), ((nx0, ny0), (nx1, ny0), ()), ((nx1, ny1), (nx0, ny1), ())]:
        Fv = Facade(A, B)
        storefront(Fv, g, 0.0, Fv.L, 0.0, 2.90, pitch=1.45, doors=dr)
    Fv = Facade((nx1, ny0), (-4.30, ny0))  # vestibule closure under the canopy, back to the storefront line
    storefront(Fv, g, 0.0, Fv.L, 0.0, 2.95, pitch=1.25, ends=(False, True))
    # --- neck: enclosed glazed link ---
    kx0, kx1, ky0, ky1 = -2.64, 15.0, CB_N, 18.08
    g.box(W, kx0, kx1, ky0, ky1, 3.40, 4.40, skip=("-z", "-y", "+y"), mats={"+z": M["membrane"]})
    g.hrect(M["int_ceiling"], kx0, kx1, ky0, ky1, 3.39, up=False)
    g.hrect(M["terrazzo"], kx0, kx1, ky0, ky1, 0.004)
    for A, B in [((kx0, ky1), (kx0, ky0)), ((kx1, ky0), (kx1, ky1))]:
        Fk = Facade(A, B)
        storefront(Fk, g, 0.0, Fk.L, 0.0, 3.40, pitch=1.67, transom=2.4, doors=(Fk.L / 2,))
        Fk.slab(g, W, Fk.L / 2 - 1.6, Fk.L / 2 + 1.6, 3.10, 3.40, -1.5, -0.065)  # entrance canopy (clear of glass/rail)
    # --- north wing (GIS polygon, brick with bands) ---
    nw = _ccw([(-2.622, 18.098), (-1.448, 18.574), (-1.85, 20.325), (1.998, 33.805), (10.677, 33.801),
               (14.375, 20.379), (13.982, 18.832), (15.034, 18.034)])
    g.prism(M["brick"], nw, 0.0, 4.35, top=False, bottom=False)
    g.face(M["membrane"], [(x, y, 5.90) for x, y in nw])
    for i in range(len(nw)):
        A, B = nw[i], nw[(i + 1) % len(nw)]
        Fq = Facade(A, B)
        Fq.slab(g, W, 0.0, Fq.L, 5.35 + 0.004 * (i % 3), 5.92 + 0.004 * (i % 3), -0.0, 0.30)  # corner overlaps: distinct tops/bottoms (r02)
        Fq.rect(g, M["spandrel"], 0.0, Fq.L, 4.80, 5.35, depth=0.0)
        Fq.rect(g, W, 0.0, Fq.L, 4.35, 4.80, depth=0.0)
        k = 1
        while k * 3.0 < Fq.L - 0.5 and max(A[1], B[1]) < 33.7:
            Fq.rect(g, M["joint"], k * 3.0 - 0.02, k * 3.0 + 0.02, 0.0, 4.35, depth=-0.004)
            k += 1
    return g.build(COLL, ROOT)


def build_support():
    """Glazing support behind every window (exterior work): ceilings, back walls, partitions, blinds."""
    s = MB("GlazingSupport")
    IW, IC, BL = M["int_wall"], M["int_ceiling"], M["blind"]
    side_floors = FL[:8]
    tops_side = FL[1:8] + [SZ_DECK - 0.40]
    tops_cb = FL[1:9] + [CB_DECK - 0.40]
    parts_y = list(MODB)  # partitions on the piers between window pairs
    for i, f in enumerate(side_floors):
        zc = tops_side[i] - 0.20
        if abs(f - FL[1]) < 1e-6:  # F03 library floor: keep existing interior, add plate ceiling only
            continue
        for (xa, xb, xback) in [(SZ_W + 0.18, CB_W + 0.15, CB_W + 0.15), (CB_E - 0.15, SZ_E - 0.18, CB_E - 0.15)]:
            s.hrect(IC, xa, xb, SZ_S, SZ_N, zc, up=False)
            Fb = Facade((xback, SZ_S), (xback, SZ_N)) if xa < 0 else Facade((xback, SZ_N), (xback, SZ_S))
            Fb.rect(s, IW, 0.0, Fb.L, f - 0.02, zc)
            for py in parts_y:
                s.face(IW, [(xa, py, f), (xb, py, f), (xb, py, zc), (xa, py, zc)])
    # central south / north perimeter rooms (F02..F09; north skips F03)
    for i, f in enumerate(FL[:8]):
        zc = tops_cb[i] - 0.20
        for (ya, yb, yback, north) in [(CB_S + 0.18, CB_S + 3.1, CB_S + 3.1, False), (CB_N - 3.1, CB_N - 0.18, CB_N - 3.1, True)]:
            if north and abs(f - FL[1]) < 1e-6:
                continue
            s.hrect(IC, CB_W + 0.15, CB_E - 0.15, ya, yb, zc, up=False)
            s.face(IW, [(CB_W + 0.15, yback, f), (CB_E - 0.15, yback, f), (CB_E - 0.15, yback, zc), (CB_W + 0.15, yback, zc)])
            for px in (3.0, 8.85):
                s.face(IW, [(px, ya, f), (px, yb, f), (px, yb, zc), (px, ya, zc)])
    s.hrect(IC, SZ_W + 0.18, SZ_E - 0.18, SZ_S + 0.18, SZ_N - 0.18, FL[2] - 0.19, up=False)  # F03 plate ceiling
    s.hrect(IC, CB_W + 0.18, CB_E - 0.18, CB_S + 0.18, CB_N - 0.18, CB_DECK - 0.45, up=False)  # F10 ceiling
    # blinds behind upper panes of strips (deterministic heights)
    def blinds(F, uc, floors, ends, key):
        for i, f in enumerate(floors):
            fn = floors[i + 1] if i + 1 < len(floors) else ends
            top = fn - 0.10
            r = _rnd(key, i)
            if r < 0.35:
                continue
            drop = 0.25 + 1.3 * (r - 0.35) / 0.65
            F.rect(s, BL, uc - 0.36, uc + 0.36, top - drop, top, depth=0.24)
    for side in ("W", "E"):
        if side == "W":
            F = Facade((SZ_W, SZ_N), (SZ_W, SZ_S)); uy = lambda y: SZ_N - y
        else:
            F = Facade((SZ_E, SZ_S), (SZ_E, SZ_N)); uy = lambda y: y - SZ_S
        for yc in GROUPS_Y:
            for sgn in (-1, 1):
                blinds(F, uy(yc + sgn * STRIP_OFF), FL[:8], SZ_COPE0 - DROP, (side, yc, sgn))
    # ground floor: corridor ceilings, lobby ceiling, core box
    s.hrect(IC, -4.30, CB_W + 0.15, -20.2, 12.4, 2.95, up=False)
    s.hrect(IC, CB_E - 0.15, 16.10, -20.2, 12.0, 2.95, up=False)
    s.hrect(IC, CB_W + 0.15, CB_E - 0.15, -4.2, 12.4, 3.60, up=False)
    s.box(IW, 3.0, 9.0, -4.4, 12.4, 0.0, 4.40, skip=("-z",))
    return s.build(COLL, ROOT)
