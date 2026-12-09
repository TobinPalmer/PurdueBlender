
# ---------------------------------------------------------------------------------------------- Mellon Library
# M. G. Mellon Library of Chemistry, 3rd floor (r02; research interior_layout.md:77-79, RESEARCH ANSWER 13h).
# 301 Main Reading Room x -4.95..13.837 behind the pavilion's 3rd-floor windows, entered by a recessed north
# double door at y -22.8 (x -0.8..1.0) from corridor 3H01; 301D West Stack Room x -20.2..-4.95 with the
# interconnecting door at y -29.2 (both in p6a corridor_lines); offices 301A and 301B/C along y -22.8..-20.2.
# Fit-out from the archival photo pbuildings:2368 (sources/earchives_wthr_interiors_sheet.jpg, bottom left):
# two-tier dark-stained glazed bookcases with multi-pane doors, a rolling ladder on an upper rail, a shallow
# coffered pale plaster ceiling, stem-hung white opal globes, long dark reading tables with wooden chairs.
# Bay counts, table count, the two pier islands' size and the 301D stack layout are ESTIMATES. The internal
# 301D stair to 482 and the 301F stack tier are not modelled (deviations.md A15).

MATDEF['lib_wood'] = lambda n: mat_plain(n, (0.15, 0.085, 0.045), 0.42, noise=0.12)
MATDEF['lib_globe'] = lambda n: mat_plain(n, (0.98, 0.96, 0.90), 0.3, emit=(1.0, 0.92, 0.76), estr=3.8)
MATDEF['lino_brown'] = lambda n: mat_plain(n, (0.29, 0.17, 0.11), 0.6, noise=0.05)
MATDEF['book_red'] = lambda n: mat_plain(n, (0.34, 0.07, 0.05), 0.7, noise=0.1)
MATDEF['book_green'] = lambda n: mat_plain(n, (0.08, 0.19, 0.11), 0.7, noise=0.1)
MATDEF['book_navy'] = lambda n: mat_plain(n, (0.07, 0.09, 0.21), 0.7, noise=0.1)
MATDEF['book_tan'] = lambda n: mat_plain(n, (0.52, 0.40, 0.24), 0.75, noise=0.1)
BOOKS = ('book_red', 'book_green', 'book_navy', 'book_tan', 'carton')

LIBRARY_ROOMS = ('S3_2', 'S3_3')                    # floor-3 lab rooms replaced by 301D and 301 (build_labs skips)
LIB_CZ, LIB_BEAM = 10.0, 0.22          # coffered ceiling plane (slab soffit CEIL[3] = 10.25) and beam depth
LIB_RECT = (-4.875, -30.585, 13.762, -22.875)       # 301 south part (partition faces, pavilion wall face)
LIB_NE = (1.075, -22.875, 13.762, -20.075)          # 301 north-east part beside the entrance recess
LIB_XB = (-1.65, 1.65, 4.95, 8.25, 11.05)           # N-S beams on the pavilion pilaster lines (p4 PIL_U)
LIB_YB = (-28.015, -25.445, -22.875)                # E-W beams (thirds of the south part, office-strip line)
LIB_TABLES = (-2.25, 1.15, 4.55, 7.95, 11.35)       # long N-S reading tables, y -29.4..-25.4
LIB_PIERS = (5.8, 11.8)                             # free-standing piers / bookcase islands at y -23.2
STACK_X = (-19.2, -17.85, -16.5, -15.15, -13.8, -12.45, -11.1, -9.75, -8.4)   # 301D ranges, y -27.3..-23.6


def lib_case_run(acc, gl, fc, u0, u1, seed, ladder_u=None):
    """Two-tier dark-stained glazed bookcase run on face fc (d grows into the room) from u0 to u1."""
    zf, D = FFL[3], 0.42
    nb = max(1, int(round((u1 - u0) / 0.95)))
    w = (u1 - u0) / nb
    fc.box(acc, u0, u1, 0.0, 0.02, zf, zf + 3.12, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D, zf, zf + 0.12, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D + 0.05, zf + 2.04, zf + 2.18, 'lib_wood')
    fc.box(acc, u0, u1, 0.0, D + 0.07, zf + 3.00, zf + 3.12, 'lib_wood')
    for i in range(nb + 1):
        u = u0 + i * w
        fc.box(acc, max(u0, u - 0.03), min(u1, u + 0.03), 0.0, D, zf + 0.12, zf + 3.0, 'lib_wood')
    k = seed
    for i in range(nb):
        a, b = u0 + i * w + 0.03, u0 + (i + 1) * w - 0.03
        for (t0, t1, nr) in ((0.12, 2.04, 5), (2.18, 3.00, 2)):
            hs = (t1 - t0) / nr
            for j in range(nr):
                z = zf + t0 + j * hs
                if j:
                    fc.box(acc, a, b, 0.02, D - 0.04, z, z + 0.02, 'lib_wood')
                u = a + 0.01
                while u < b - 0.08:
                    k = (k * 37 + 11) % 1000
                    bw = min(0.10 + (k % 5) * 0.05, b - 0.01 - u)
                    bh = min(hs - 0.06, 0.20 + (k % 4) * 0.035)
                    fc.box(acc, u, u + bw, 0.04, 0.30 - (k % 3) * 0.03, z + 0.02, z + 0.02 + bh, BOOKS[k % 5])
                    u += bw + (0.005 if k % 7 else 0.06)
            zd0, zd1 = zf + t0 + 0.01, zf + t1 - 0.01
            for (p, q) in ((a, (a + b) / 2.0), ((a + b) / 2.0, b)):
                fc.quad(gl, p, q, zd0, zd1, D - 0.02, 'glass')
                fc.box(acc, p, p + 0.045, D - 0.035, D - 0.005, zd0, zd1, 'lib_wood')
                fc.box(acc, q - 0.045, q, D - 0.035, D - 0.005, zd0, zd1, 'lib_wood')
                fc.box(acc, p, q, D - 0.035, D - 0.005, zd0, zd0 + 0.05, 'lib_wood')
                fc.box(acc, p, q, D - 0.035, D - 0.005, zd1 - 0.05, zd1, 'lib_wood')
                m = (p + q) / 2.0
                fc.box(acc, m - 0.008, m + 0.008, D - 0.03, D - 0.01, zd0, zd1, 'lib_wood')
                for r in range(1, nr):
                    zm = zf + t0 + r * hs
                    fc.box(acc, p, q, D - 0.03, D - 0.01, zm - 0.008, zm + 0.008, 'lib_wood')
    if ladder_u is None:
        return
    # brass rail on brackets and a rolling ladder hooked over it (photo)
    fc.box(acc, u0 + 0.05, u1 - 0.05, D + 0.10, D + 0.13, zf + 2.86, zf + 2.89, 'bronze')
    for i in range(nb + 1):
        u = min(max(u0 + i * w, u0 + 0.05), u1 - 0.05)
        fc.box(acc, u - 0.015, u + 0.015, D, D + 0.13, zf + 2.85, zf + 2.90, 'bronze')
    for s in (-0.22, 0.22):
        acc.beam(fc.p(ladder_u + s, D + 0.95, zf), fc.p(ladder_u + s, D + 0.14, zf + 2.92), 0.05, 0.07, 'lib_wood')
    for r in range(1, 10):
        t = r / 10.0
        d, z = D + 0.95 - 0.81 * t, zf + 2.92 * t
        fc.box(acc, ladder_u - 0.22, ladder_u + 0.22, d - 0.02, d + 0.02, z - 0.015, z + 0.015, 'lib_wood')


def lib_chair(acc, cx, cy, facing, zf):
    """Wooden side chair; facing is the direction the sitter looks."""
    h = 0.21
    acc.box(cx - h, cy - h, zf + 0.44, cx + h, cy + h, zf + 0.48, 'lib_wood')
    for (lx, ly) in ((cx - h + 0.02, cy - h + 0.02), (cx + h - 0.055, cy - h + 0.02),
                     (cx - h + 0.02, cy + h - 0.055), (cx + h - 0.055, cy + h - 0.055)):
        acc.box(lx, ly, zf, lx + 0.035, ly + 0.035, zf + 0.44, 'lib_wood')
    bx, by = {'E': (-1, 0), 'W': (1, 0), 'N': (0, -1), 'S': (0, 1)}[facing]
    if bx:
        x0 = cx + bx * (h - 0.02)
        for yy in (cy - h + 0.02, cy + h - 0.02):
            acc.box(x0 - 0.018, yy - 0.018, zf + 0.48, x0 + 0.018, yy + 0.018, zf + 0.92, 'lib_wood')
        acc.box(x0 - 0.015, cy - h + 0.02, zf + 0.82, x0 + 0.015, cy + h - 0.02, zf + 0.92, 'lib_wood')
        acc.box(x0 - 0.01, cy - 0.05, zf + 0.48, x0 + 0.01, cy + 0.05, zf + 0.82, 'lib_wood')
    else:
        y0 = cy + by * (h - 0.02)
        for xx in (cx - h + 0.02, cx + h - 0.02):
            acc.box(xx - 0.018, y0 - 0.018, zf + 0.48, xx + 0.018, y0 + 0.018, zf + 0.92, 'lib_wood')
        acc.box(cx - h + 0.02, y0 - 0.015, zf + 0.82, cx + h - 0.02, y0 + 0.015, zf + 0.92, 'lib_wood')
        acc.box(cx - 0.05, y0 - 0.01, zf + 0.48, cx + 0.05, y0 + 0.01, zf + 0.82, 'lib_wood')


def lib_table(acc, x0, y0, x1, y1, zf):
    """Long dark-wood reading table: top, apron boards, six square legs."""
    acc.box(x0, y0, zf + 0.72, x1, y1, zf + 0.77, 'lib_wood')
    acc.box(x0 + 0.06, y0 + 0.06, zf + 0.60, x0 + 0.09, y1 - 0.06, zf + 0.72, 'lib_wood')
    acc.box(x1 - 0.09, y0 + 0.06, zf + 0.60, x1 - 0.06, y1 - 0.06, zf + 0.72, 'lib_wood')
    acc.box(x0 + 0.06, y0 + 0.06, zf + 0.60, x1 - 0.06, y0 + 0.09, zf + 0.72, 'lib_wood')
    acc.box(x0 + 0.06, y1 - 0.09, zf + 0.60, x1 - 0.06, y1 - 0.06, zf + 0.72, 'lib_wood')
    long_x = (x1 - x0) >= (y1 - y0)
    mids = ((x0 + x1) / 2.0,) if long_x else ((y0 + y1) / 2.0,)
    pts = [(x0 + 0.06, y0 + 0.06), (x1 - 0.14, y0 + 0.06), (x0 + 0.06, y1 - 0.14), (x1 - 0.14, y1 - 0.14)]
    for m in mids:
        pts += [(m - 0.04, y0 + 0.06), (m - 0.04, y1 - 0.14)] if long_x else [(x0 + 0.06, m - 0.04), (x1 - 0.14, m - 0.04)]
    for (lx, ly) in pts:
        acc.box(lx, ly, zf, lx + 0.08, ly + 0.08, zf + 0.72, 'lib_wood')


def lib_stack_range(acc, x, y0, y1, zf, seed):
    """Double-faced steel book stack range running N-S, 0.5 m deep and 2.25 m high (301D)."""
    H, hd = 2.25, 0.25
    nsec = max(1, int(round((y1 - y0) / 0.92)))
    s = (y1 - y0) / nsec
    for i in range(nsec + 1):
        y = y0 + i * s
        acc.box(x - hd, max(y0, y - 0.02), zf, x + hd, min(y1, y + 0.02), zf + H, 'shelf')
    acc.box(x - 0.01, y0, zf + 0.08, x + 0.01, y1, zf + H, 'shelf')
    acc.box(x - hd, y0, zf + H - 0.04, x + hd, y1, zf + H, 'shelf')
    acc.box(x - hd, y0, zf, x + hd, y1, zf + 0.08, 'shelf')
    k = seed
    for sd in (-1, 1):
        xa, xb = sorted((x + sd * 0.012, x + sd * (hd - 0.01)))
        for j in range(7):
            z = zf + 0.08 + j * 0.305
            if j:
                acc.box(xa, y0, z - 0.02, xb, y1, z, 'shelf')
            for i in range(nsec):
                ya, yb = y0 + i * s + 0.02, y0 + (i + 1) * s - 0.02
                y = ya + 0.01
                while y < yb - 0.08:
                    k = (k * 41 + 13) % 1000
                    bw = min(0.14 + (k % 5) * 0.05, yb - 0.01 - y)
                    if k % 9:
                        bx0, bx1 = sorted((x + sd * 0.03, x + sd * (0.19 + (k % 3) * 0.02)))
                        acc.box(bx0, y, z, bx1, y + bw, z + 0.18 + (k % 4) * 0.025, BOOKS[k % 5])
                    y += bw + 0.01


def lib_ceiling(acc, lt):
    """Shallow coffered pale plaster ceiling with a perimeter cornice and a stem-hung opal globe per coffer."""
    z, zb, zf = LIB_CZ, LIB_CZ - LIB_BEAM, FFL[3]
    for (x0, y0, x1, y1) in (LIB_RECT, LIB_NE):
        acc.box(x0, y0, z, x1, y1, z + 0.04, 'plaster')
    for x in LIB_XB:
        y1 = LIB_RECT[3] if x < LIB_NE[0] + 1.0 else LIB_NE[3]
        acc.box(x - 0.15, LIB_RECT[1], zb, x + 0.15, y1, z, 'plaster')
    for y in LIB_YB:
        x0 = LIB_RECT[0] if y < LIB_RECT[3] - 0.01 else LIB_NE[0]
        acc.box(x0, y - 0.15, zb, LIB_RECT[2], y + 0.15, z, 'plaster')
    zc = z - 0.14
    for (x0, y0, x1, y1) in ((-4.875, -30.585, 13.762, -30.485), (-4.875, -30.585, -4.775, -22.875),
                             (-4.875, -22.975, 1.075, -22.875), (1.075, -22.875, 1.175, -20.075),
                             (1.075, -20.175, 13.762, -20.075), (13.662, -30.585, 13.762, -20.075)):
        acc.box(x0, y0, zc, x1, y1, z, 'plaster')
    xs = [LIB_RECT[0]] + list(LIB_XB) + [LIB_RECT[2]]
    ys = [LIB_RECT[1]] + list(LIB_YB)
    cells = [(xs[i], ys[j], xs[i + 1], ys[j + 1]) for i in range(len(xs) - 1) for j in range(len(ys) - 1)]
    xn = [LIB_NE[0]] + [x for x in LIB_XB if x > LIB_NE[0] + 1.0] + [LIB_NE[2]]
    cells += [(xn[i], LIB_NE[1], xn[i + 1], LIB_NE[3]) for i in range(len(xn) - 1)]
    zg = zf + 2.75
    for (x0, y0, x1, y1) in cells:
        ix0, iy0, ix1, iy1 = x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25
        for (a, b, c, d) in ((ix0, iy0, ix1, iy0 + 0.05), (ix0, iy1 - 0.05, ix1, iy1),
                             (ix0, iy0, ix0 + 0.05, iy1), (ix1 - 0.05, iy0, ix1, iy1)):
            acc.box(a, b, z - 0.035, c, d, z, 'plaster')
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        lt.cyl(cx, cy, z - 0.03, z, 0.07, 'bronze', 12)
        lt.cyl(cx, cy, zg + 0.15, z - 0.03, 0.012, 'bronze', 6, cap=False)
        lt.cyl(cx, cy, zg + 0.13, zg + 0.19, 0.055, 'bronze', 12)
        lt.sphere(cx, cy, zg, 0.17, 'lib_globe', 12, 8)
    return len(cells)


def build_mellon_library(B):
    zf = FFL[3]
    cw, gl = B('WTHR2_Library_Casework'), B('WTHR2_Interior_Glass')
    ce, lt = B('WTHR2_Library_Ceiling'), B('WTHR2_Library_Lights')
    fu, st = B('WTHR2_Library_Furniture'), B('WTHR2_Library_Stacks')
    # 301: linoleum floor, coffered ceiling, wall bookcases (west, north, recess side, corridor side, east)
    fu.box(LIB_RECT[0], LIB_RECT[1], zf, LIB_RECT[2], LIB_RECT[3], zf + 0.006, 'lino_brown')
    fu.box(LIB_NE[0], LIB_NE[1], zf, LIB_NE[2], LIB_NE[3], zf + 0.006, 'lino_brown')
    ncof = lib_ceiling(ce, lt)
    runs = [(Face('x', -4.875, 1), -30.535, -29.82, None), (Face('x', -4.875, 1), -28.58, -22.925, -25.5),
            (Face('y', -22.875, -1), -4.455, -0.85, None), (Face('x', 1.075, 1), -22.875, -20.495, None),
            (Face('y', -20.075, -1), 1.075, 13.342, 6.4), (Face('x', 13.762, -1), -30.535, -20.495, -26.0)]
    for i, (fc, u0, u1, lad) in enumerate(runs):
        lib_case_run(cw, gl, fc, u0, u1, 11 + 5 * i, lad)
    for j, px in enumerate(LIB_PIERS):
        fu.box(px - 0.25, -23.45, zf, px + 0.25, -22.95, LIB_CZ - LIB_BEAM, 'plaster')
        lib_case_run(cw, gl, Face('y', -23.2, -1), px - 0.75, px + 0.75, 41 + j)
        lib_case_run(cw, gl, Face('y', -23.2, 1), px - 0.75, px + 0.75, 47 + j)
    for x in LIB_TABLES:
        lib_table(fu, x - 0.55, -29.4, x + 0.55, -25.4, zf)
        for y in (-28.9, -27.9, -26.9, -25.9):
            lib_chair(fu, x - 0.80, y, 'E', zf)
            lib_chair(fu, x + 0.80, y, 'W', zf)
    # entrance recess off corridor 3H01: ceiling at the corridor height with one downlight
    ce.box(-0.725, -22.725, CZ[3], 0.925, -20.075, CZ[3] + 0.04, 'ceiling')
    lt.cyl(0.1, -21.4, CZ[3] - 0.004, CZ[3], 0.09, 'pendant_glow', 16)
    # 301D: steel stack ranges, a reading table by the pavilion windows, plain troffers
    for i, x in enumerate(STACK_X):
        lib_stack_range(st, x, -27.3, -23.6, zf, 17 + 7 * i)
    lib_table(fu, -12.6, -29.45, -8.6, -28.55, zf)
    for x in (-12.1, -11.1, -10.1, -9.1):
        lib_chair(fu, x, -28.0, 'S', zf)
        lib_chair(fu, x, -30.0, 'N', zf)
    A = lab_accs(B, 3)
    for (key, rect, win) in (('301D', (-20.125, -27.81, -5.025, -22.875), True),
                             ('301Ds', (-13.762, -30.585, -5.025, -27.81), True),
                             ('301Dn', (-20.125, -22.875, -14.175, -20.075), False)):
        troffers(Room(3, key, rect, 'S', win=win, kind='none'), A[4])
    # offices 301A and 301B/C on the corridor (plain office kit)
    for (key, rect) in (('301A', (-8.125, -22.725, -0.875, -20.075)), ('301BC', (-14.025, -22.725, -8.275, -20.075))):
        fit_room(Room(3, key, rect, 'N', win=False, kind='office'), A)
    log('Mellon Library: coffers', ncof, '| bookcase runs', len(runs) + 2 * len(LIB_PIERS), '| tables',
        len(LIB_TABLES) + 1, '| stack ranges', len(STACK_X))
