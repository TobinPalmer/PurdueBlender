


# ---------------------------------------------------------------------------------------------- WTHR 200 (r02)
# Lecture hall WTHR 200 and its 3rd-floor balcony (Balcony 300), rebuilt for r02.
# EVIDENCE: interior_layout.md:85-88 (outline x -9.5..9.5, y -16.6..5.3; 18 rows A-R rising from the FFL1 pit
# to the FFL2 south doors; 2 aisles in line with the south double doors; booth 200A x -1.2..1.2,
# y -16.6..-14.4; 35 ft chalkboard + projection screen on the north wall; balcony rows S-V over
# y -16.6..-11.5 entered from 3H01 at FFL3; plaster ceiling z 10.0-10.4) and
# sources/registrar_seating_wthr200.jpg (places per row: 7|10|7 on rows B-O and S-U; A 7|6|7 with two
# wheelchair places; P 7|P8, 4 wheelchair places, P9|7; Q 7|-|7; R 4|-|4 on the wall side; V 6|8|6;
# 394 main floor + 92 balcony = 486 stations).
# ESTIMATES (deviations.md B6): row-arc sags and pitch read from the grid sheet, seat width 0.62, even risers,
# balcony rows stepping DOWN from the rear aisle at FFL3 (the doors are at the back), booth height, ceiling 10.2.

# Row edges are arcs through (0, y_mid) and (+-9.5, y_mid + sag). Read on the calibrated grid of
# sources/wthr_200_and_court_rooms_grid.jpg (RR11(b), my 1.6x crop): row A front y -0.68 at x 0 / +0.9 at the
# walls, last riser -14.5 / -12.4, so the rear rows curve MORE than the front ones (not concentric).
H_Y0, H_PITCH, H_NROW = -0.65, 0.813, 18        # row A front at x = 0; row pitch at x = 0; rows A-R
H_SAG = (1.6, 2.1)                              # sag at the side walls of the row A front / row R front
H_SEAT = 0.62                                   # seat width, centre to centre
H_SECT = ((-8.59, -4.25, 7), (-3.10, 3.10, 10), (4.25, 8.59, 7))   # west | centre | east: x0, x1, places
H_CEIL = 10.2                                   # plaster ceiling (interior_layout.md:88: 10.0-10.4)
# Balcony 300: concentric arcs; parapet N face at y -13.0 (x 0) / -11.6 (walls): the same grid gives
# -13.4 / -12.0, the research lead -12.4 / -10.8 (RESEARCH ANSWER 11(b)); 0.9 m rows S-V, rear aisle behind V.
BAL_C = -13.0 + (9.5 ** 2 + 1.4 ** 2) / 2.8     # common centre y of the balcony arcs (sag 1.4 at the parapet)
BAL_R = tuple((BAL_C + 13.0 + d, BAL_C) for d in (0.0, 0.2, 1.1, 2.0, 2.9, 3.8))  # parapet N face; S, T, U, V, aisle
BAL_Z = (5.0, 5.4, 5.8, 6.2, FFL[3])            # tread tops S, T, U, V and the rear aisle (= FFL3 doors)
BAL_PAR = (4.55, 5.85)                          # balcony parapet bottom / top (oak cap above)
BOOTH = (-1.6, -14.3, 1.6)                      # booth 200A: x0, north face, x1 (RR11(b): x -1.6..1.6, y -16.6..-14.2)
H_SEG = 24                                      # plan segments across the hall for the curved tiers
H_ROWNAMES = 'ABCDEFGHIJKLMNOPQR'


def row_arc(ym, sag, half=9.5):
    """(radius, centre y) of the arc through (0, ym) and (+-half, ym + sag)."""
    R = (half * half + sag * sag) / (2.0 * sag)
    return (R, ym + R)


def hall_edge(k):
    """Front edge of main-floor row k (0 = A ... 17 = R); k may be fractional."""
    t = k / float(H_NROW - 1)
    return row_arc(H_Y0 - H_PITCH * k, H_SAG[0] + (H_SAG[1] - H_SAG[0]) * t)


def arc_off(Rc, d):
    """The parallel arc d metres further from the centre (south)."""
    return (Rc[0] + d, Rc[1])


def arc_y(Rc, x):
    """y at x of the arc Rc = (radius, centre y); the rows curve round the lecture bench."""
    return Rc[1] - math.sqrt(Rc[0] * Rc[0] - x * x)


def hall_row_z(i):
    """Tread top of main-floor row i (0 = A): even risers from the FFL1 pit to FFL2 at row R."""
    return FFL[1] + (i + 1) * (FFL[2] - FFL[1]) / H_NROW


def hall_places(row, sec):
    """Places of one section of one row from the registrar chart: list of (j, chair), j counted west->east.
    chair False = wheelchair place (writing desk only)."""
    n = H_SECT[sec][2]
    if row == 'A' and sec == 1:
        return [(j, True) for j in range(2, 8)]                   # A8-A13, wheelchair places at both ends
    if row == 'P' and sec == 1:
        return [(0, True), (3, False), (4, False), (5, False), (6, False), (9, True)]
    if row in ('Q', 'R') and sec == 1:
        return []                                                  # booth 200A and the door landing
    if row == 'R':
        return [(j, True) for j in (range(4) if sec == 0 else range(3, 7))]   # wall side; door landings inside
    if row == 'V':
        return [(j, True) for j in (range(1, 9) if sec == 1 else range(6))]
    return [(j, True) for j in range(n)]


def lecture_place(st, x, Rc, z, chair):
    """Continuous writing desk at the row front with a fixed upholstered seat behind it (v grows backwards)."""
    fy = arc_y(Rc, x)
    R = Rc[0]
    b = (x / R, (fy - Rc[1]) / R)
    t = (-b[1], b[0])
    hd = H_SEAT / 2.0 / max(0.5, -b[1]) + 0.003                     # desks close up along the curve
    pbox(st, x, fy, t, b, -hd, hd, 0.04, 0.30, z + 0.70, z + 0.73, 'oak')
    pbox(st, x, fy, t, b, -hd, hd, 0.04, 0.07, z, z + 0.70, 'wood_panel')
    if not chair:
        return 0
    # Contoured upholstered auditorium seat: angled seat pan, lumbar-contoured backrest with oak top cap, armrests
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.38, 0.68, z + 0.40, z + 0.47, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.62, 0.70, z + 0.47, z + 0.72, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.23, 0.23, 0.66, 0.74, z + 0.72, z + 0.94, 'seat_fabric')
    pbox(st, x, fy, t, b, -0.24, 0.24, 0.66, 0.75, z + 0.94, z + 0.97, 'oak')
    for sgn in (-1, 1):
        pbox(st, x, fy, t, b, sgn * 0.24 - 0.02, sgn * 0.24 + 0.02, 0.42, 0.68, z + 0.60, z + 0.64, 'seat_arm')
    pbox(st, x, fy, t, b, -0.035, 0.035, 0.48, 0.60, z, z + 0.40, 'steel')
    return 1


def hall_seat_row(st, row, R, z):
    n_ch = 0
    for sec, (sa, sb, n) in enumerate(H_SECT):
        w = (sb - sa) / n
        for (j, ch) in hall_places(row, sec):
            n_ch += lecture_place(st, sa + (j + 0.5) * w, R, z, ch)
    return n_ch


def arc_band(acc, xs, Ra, Rb, z, mat, nrm, yb=None):
    """Horizontal curved band between radii Ra (front) and Rb (back; or the straight wall yb)."""
    for k in range(len(xs) - 1):
        xa, xc = xs[k], xs[k + 1]
        ba, bc = (yb, yb) if Rb is None else (arc_y(Rb, xa), arc_y(Rb, xc))
        acc.poly([(xa, ba, z), (xc, bc, z), (xc, arc_y(Ra, xc), z), (xa, arc_y(Ra, xa), z)], mat, nrm)


def arc_wall(acc, xs, R, z0, z1, mat, nrm):
    """Vertical curved strip on radius R from z0 to z1."""
    for k in range(len(xs) - 1):
        xa, xc = xs[k], xs[k + 1]
        ya, yc = arc_y(R, xa), arc_y(R, xc)
        acc.poly([(xa, ya, z0), (xc, yc, z0), (xc, yc, z1), (xa, ya, z1)], mat, nrm)


def build_hall200(B):
    x0, y0, x1, y1 = HALL
    xs = [x0 + (x1 - x0) * k / H_SEG for k in range(H_SEG + 1)]
    tf = B('WTHR2_Hall200_Tiers')
    tf.box(HALL_X[0], HALL_X[1], ZB, HALL_X[2], HALL_X[3], FFL[1], 'vinyl')
    zp = FFL[1] + 0.15
    tf.box(x0, 0.7, FFL[1], x1, y1, zp, 'oak')                                   # lecture platform
    for i in range(H_NROW):
        z = hall_row_z(i)
        zq = FFL[1] if i == 0 else hall_row_z(i - 1)
        Rf = hall_edge(i)
        last = i == H_NROW - 1                                                  # row R runs to the wall
        arc_band(tf, xs, Rf, None if last else hall_edge(i + 1), z, 'carpet', (0, 0, 1), y0)
        arc_wall(tf, xs, Rf, zq, z, 'wood_panel', (0, 1, 0))
    # seating: 18 main-floor rows and 4 balcony rows, three sections, places per the registrar chart
    st = B('WTHR2_Hall200_Seating')
    n_ch = 0
    for i in range(H_NROW):
        n_ch += hall_seat_row(st, H_ROWNAMES[i], hall_edge(i), hall_row_z(i))
    for k in range(4):
        n_ch += hall_seat_row(st, 'STUV'[k], BAL_R[k + 1], BAL_Z[k])
    print('WTHR 200 fixed seats:', n_ch, '+ 6 wheelchair places (registrar chart: 486 stations)')
    # lecture bench, lectern, 35 ft chalkboard, projection screen, fume hoods on the side walls
    fr = B('WTHR2_Hall200_Front')
    fr.box(-4.0, 2.1, zp, 4.0, 3.0, zp + 0.86, 'casework')
    fr.box(-4.05, 2.05, zp + 0.86, 4.05, 3.05, zp + 0.90, 'phenolic')
    fr.box(-4.0, 2.06, zp + 0.02, 4.0, 2.10, zp + 0.84, 'wood_panel')
    fr.box(-0.35, 2.35, zp + 0.90, 0.35, 2.80, zp + 0.905, 'steel')
    fr.cyl(0.0, 2.9, zp + 0.90, zp + 1.25, 0.015, 'steel', 8)
    fr.box(5.0, 2.2, zp, 5.6, 2.8, zp + 1.10, 'oak')
    fn = Face('y', y1, -1)
    for (a, b) in ((-5.35, -1.81), (-1.76, 1.76), (1.81, 5.35)):                 # 10.7 m = 35 ft of board
        fn.box(fr, a, b, 0.0, 0.04, 0.35, 2.55, 'chalkboard')
    fn.box(fr, -5.45, 5.45, 0.0, 0.05, 2.55, 2.62, 'oak')
    fn.box(fr, -5.45, 5.45, 0.0, 0.12, 0.31, 0.35, 'oak')
    for a in (-5.45, 5.35):
        fn.box(fr, a, a + 0.10, 0.0, 0.05, 0.35, 2.55, 'oak')
    fn.box(fr, -4.8, 4.8, 0.0, 0.02, 3.40, 8.80, 'screen')
    fn.box(fr, -5.0, 5.0, 0.0, 0.20, 8.80, 9.00, 'frame')
    for f in (Face('x', x1, -1), Face('x', x0, 1)):
        fume_hood((fr, fr, fr, fr), f, 2.0, 3.8, zp)
        # Warm vertical oak acoustic wall ribs & sconce washes along WTHR 200 side walls
        for yw in (-14.5, -11.5, -8.5, -5.5, -2.5, 0.5):
            f.box(fr, yw - 0.14, yw + 0.14, 0.0, 0.08, 0.2, H_CEIL - 0.1, 'oak')
            f.box(fr, yw - 0.10, yw + 0.10, 0.08, 0.14, 4.4, 5.1, 'hall_light')
    # Stage wash light strip illuminating the 35 ft chalkboard & demonstration bench
    fr.poly([(-5.2, 3.8, H_CEIL - 0.02), (5.2, 3.8, H_CEIL - 0.02),
             (5.2, 4.4, H_CEIL - 0.02), (-5.2, 4.4, H_CEIL - 0.02)], 'hall_light', (0, 0, -1))
    # projection booth 200A on the back landing, under the balcony
    bt = B('WTHR2_Hall200_Booth')
    bx0, byf, bx1 = BOOTH
    zb0, zf2 = hall_row_z(H_NROW - 2), FFL[2]
    zt = zf2 + 2.4
    bt.box(bx0, y0, zb0, bx0 + 0.12, byf, zt, 'wood_panel')
    bt.box(bx1 - 0.12, y0, zb0, bx1, byf, zt, 'wood_panel')
    bt.box(bx0 + 0.12, byf - 0.12, zb0, bx1 - 0.12, byf, zf2 + 1.0, 'wood_panel')
    bt.box(bx0 + 0.12, byf - 0.12, zf2 + 1.55, bx1 - 0.12, byf, zt, 'wood_panel')
    bt.box(bx0 - 0.04, y0, zt, bx1 + 0.04, byf + 0.04, zt + 0.06, 'oak')
    B('WTHR2_Interior_Glass').poly([(bx0 + 0.12, byf - 0.06, zf2 + 1.0), (bx1 - 0.12, byf - 0.06, zf2 + 1.0),
                                    (bx1 - 0.12, byf - 0.06, zf2 + 1.55), (bx0 + 0.12, byf - 0.06, zf2 + 1.55)],
                                   'glass', (0, 1, 0))
    # Balcony 300: four tiers stepping down from the rear aisle, bright warm plaster soffit & oak fascia
    # (eliminates heavy dark under-balcony band in int_hall200.jpg)
    bl = B('WTHR2_Hall200_Balcony')
    for k in range(5):
        Rf = BAL_R[k + 1]
        Rb = BAL_R[k + 2] if k < 4 else None
        ztop, zbot = BAL_Z[k], BAL_Z[k] - 0.30
        arc_band(bl, xs, Rf, Rb, ztop, 'carpet', (0, 0, 1), y0)
        arc_band(bl, xs, Rf, Rb, zbot, 'plaster_warm', (0, 0, -1), y0)
        if k > 0:
            arc_wall(bl, xs, Rf, BAL_Z[k - 1], ztop, 'oak', (0, 1, 0))
        if Rb is not None:
            arc_wall(bl, xs, Rb, zbot, ztop, 'plaster_warm', (0, -1, 0))
    p0, p1 = BAL_PAR
    arc_wall(bl, xs, BAL_R[0], p0, p1, 'oak', (0, 1, 0))
    arc_wall(bl, xs, BAL_R[1], p0, p1, 'plaster_warm', (0, -1, 0))
    arc_band(bl, xs, BAL_R[0], BAL_R[1], p0, 'plaster_warm', (0, 0, -1))
    ca, cb = arc_off(BAL_R[0], -0.03), arc_off(BAL_R[1], 0.03)
    arc_band(bl, xs, ca, cb, p1 + 0.05, 'oak', (0, 0, 1))
    arc_band(bl, xs, ca, cb, p1, 'oak', (0, 0, -1))
    arc_wall(bl, xs, ca, p1, p1 + 0.05, 'oak', (0, 1, 0))
    arc_wall(bl, xs, cb, p1, p1 + 0.05, 'oak', (0, -1, 0))
    arc_wall(bl, xs, arc_off(BAL_R[0], -0.005), p0, p0 + 0.08, 'oak', (0, 1, 0))  # base rail of the parapet
    # Bright warm recessed soffit downlights across EVERY under-balcony tier + continuous warm cove wash
    for (Rl, zl) in ((arc_off(BAL_R[1], 0.45), BAL_Z[0] - 0.30),
                     (arc_off(BAL_R[2], 0.45), BAL_Z[1] - 0.30),
                     (arc_off(BAL_R[3], 0.45), BAL_Z[2] - 0.30),
                     (arc_off(BAL_R[4], 0.45), BAL_Z[3] - 0.30)):
        for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
            bl.cyl(x, arc_y(Rl, x), zl - 0.025, zl - 0.002, 0.16, 'hall_light', 14)
    # Continuous subtle warm linear light cove along the underside front of Balcony 300
    arc_band(bl, xs, arc_off(BAL_R[0], 0.04), arc_off(BAL_R[0], 0.14), p0 - 0.004, 'hall_light', (0, 0, -1))
    # Acoustic ceiling with bright warm auditorium light panels (interior_layout.md:88)
    cl = B('WTHR2_Hall200_Ceiling')
    cl.box(x0, y0, H_CEIL, x1, y1, H_CEIL + 0.1, 'ceiling')
    for cx in (-6.75, -2.25, 2.25, 6.75):
        for cy in (-15.0, -11.5, -8.0, -4.5, -1.0, 2.5):
            cl.poly([(cx - 0.72, cy - 0.72, H_CEIL - 0.01), (cx + 0.72, cy - 0.72, H_CEIL - 0.01),
                     (cx + 0.72, cy + 0.72, H_CEIL - 0.01), (cx - 0.72, cy + 0.72, H_CEIL - 0.01)], 'hall_light', (0, 0, -1))
