


# ----------------------------------------------------------------------------------------------
# Room 281 lounge (2nd floor, west of the lobby). Evidence: Commons photo 1 (leighty_commons_1.jpg,
# looking west through the lobby's west portal) and Commons photo 3 (leighty_commons_3.jpg, inside 281
# looking west): yellow paint between the south windows, sage return wall with the 3x3 "CHEMISTRY"
# element print, an oak-slat soffit with linear lights and yellow drum pendants over a study counter
# behind the reeded parapet, suspended linear lights, acoustic tile ceiling, a high counter with stools,
# round beige tables with lime chairs, a white high-back booth, a slatted bench and cube seats.
# Every position and size here is an ESTIMATE read from those photos. r02: 281 runs west to the 277 wall
# at x -21.1 (RR11d grid, p6a s_cuts); Commons photo 1 shows the two posters and the 277 door on that wall.
# ----------------------------------------------------------------------------------------------

COMMONS_ROOMS = ('S2_2', 'S2_3')              # lab rooms replaced by the lounge (build_labs skips them)
L_X0, L_X1, L_XW = -13.837, -5.05, -21.025     # return-wall face, lobby-wall face, west (277) partition face
L_YS, L_YW, L_YN = -30.585, -27.81, -20.075   # pavilion south wall, wing south wall, corridor wall faces
L_CEIL = 6.0                                   # acoustic tile ceiling (photo 3); slab soffit is CEIL[2]
SOFFIT = (-8.6, -29.9, -5.05, -24.5, 5.30)     # lowered oak-slat soffit inside the west portal (photo 1)
L_CEIL_RECTS = [(L_XW, -24.5, -5.05, -20.075), (L_XW, -27.81, -13.837, -24.5),
                (-13.837, -30.585, -8.6, -24.5), (-8.6, -30.585, -5.05, -29.9)]
LW_OPP = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}

MATDEF['lounge_carpet'] = lambda n: mat_plain(n, (0.30, 0.28, 0.25), 0.95, noise=0.1)
MATDEF['wall_yellow'] = lambda n: mat_plain(n, (0.66, 0.40, 0.03), 0.8)
MATDEF['wall_sage'] = lambda n: mat_plain(n, (0.47, 0.48, 0.34), 0.8)
MATDEF['tile_ceiling'] = lambda n: mat_plain(n, (0.80, 0.80, 0.78), 0.9, noise=0.06)
MATDEF['tbar'] = lambda n: mat_plain(n, (0.88, 0.88, 0.86), 0.5)
MATDEF['drum_yellow'] = lambda n: mat_plain(n, (0.92, 0.62, 0.04), 0.5, emit=(1.0, 0.72, 0.18), estr=0.8)
MATDEF['booth_white'] = lambda n: mat_plain(n, (0.86, 0.86, 0.84), 0.5)
MATDEF['sofa_brown'] = lambda n: mat_plain(n, (0.30, 0.20, 0.13), 0.9, noise=0.05)
MATDEF['seat_greydark'] = lambda n: mat_plain(n, (0.22, 0.22, 0.23), 0.9, noise=0.05)
MATDEF['cube_green'] = lambda n: mat_plain(n, (0.42, 0.78, 0.14), 0.7)
MATDEF['cube_orange'] = lambda n: mat_plain(n, (0.95, 0.38, 0.06), 0.7)
MATDEF['poster_orange'] = lambda n: mat_plain(n, (0.90, 0.42, 0.08), 0.7)
MATDEF['poster_red'] = lambda n: mat_plain(n, (0.62, 0.06, 0.05), 0.7)
MATDEF['print_paper'] = lambda n: mat_plain(n, (0.86, 0.84, 0.76), 0.7)
MATDEF['desk_dark'] = lambda n: mat_plain(n, (0.20, 0.17, 0.14), 0.5)
MATDEF['column_grey'] = lambda n: mat_plain(n, (0.52, 0.50, 0.46), 0.8)
_LW_TILES = (('cyan', (0.10, 0.50, 0.72)), ('grey', (0.62, 0.64, 0.64)), ('orange', (0.92, 0.42, 0.05)),
             ('lime', (0.45, 0.78, 0.10)), ('teal', (0.04, 0.52, 0.42)), ('pink', (0.88, 0.30, 0.45)))
for _lw_k, _lw_c in _LW_TILES:
    MATDEF['ptile_' + _lw_k] = (lambda c: (lambda n: mat_plain(n, c, 0.6)))(_lw_c)
# element tiles of the print, rows top to bottom, read left to right (photo 3): C H Es / Mg I S / Ti Ra Y
PRINT_TILES = [('C', 'cyan'), ('H', 'grey'), ('Es', 'orange'), ('Mg', 'lime'), ('I', 'teal'), ('S', 'teal'),
               ('Ti', 'pink'), ('Ra', 'lime'), ('Y', 'pink')]


def lw_bar_stool(acc, x, y, zf):
    acc.cyl(x, y, zf, zf + 0.02, 0.20, 'steel', 12)
    acc.cyl(x, y, zf + 0.02, zf + 0.72, 0.025, 'steel', 6, cap=False)
    acc.cyl(x, y, zf + 0.30, zf + 0.32, 0.16, 'steel', 12, cap=False)          # foot ring
    acc.cyl(x, y, zf + 0.72, zf + 0.78, 0.19, 'stool', 14)


def lw_round_table(acc, x, y, zf, chairs=()):
    """Round beige table on a chrome pedestal (photo 3) with lime side chairs on the given sides."""
    acc.cyl(x, y, zf + 0.72, zf + 0.75, 0.40, 'counter_stone', 20)
    acc.cyl(x, y, zf + 0.02, zf + 0.72, 0.035, 'steel', 8, cap=False)
    acc.cyl(x, y, zf, zf + 0.02, 0.24, 'steel', 12)
    for f in chairs:
        dx, dy = FACING[f]
        chair(acc, acc, acc, x + 0.62 * dx, y + 0.62 * dy, LW_OPP[f], zf, 'accent_green')


def lw_drum(acc, x, y, zf, ztop):
    """Yellow drum pendant (photos 1 and 3): shade, glowing diffuser underneath, cord to the ceiling."""
    acc.cyl(x, y, zf + 1.90, zf + 2.06, 0.18, 'drum_yellow', 20)
    acc.cyl(x, y, zf + 1.894, zf + 1.90, 0.165, 'pendant_glow', 16)
    acc.cyl(x, y, zf + 2.06, ztop, 0.004, 'steel', 4, cap=False)


def lw_disc(acc, face, uc, zc, d, r, mat, n=16):
    face.polyuz(acc, [(uc + r * math.cos(2.0 * math.pi * k / n), zc + r * math.sin(2.0 * math.pi * k / n))
                      for k in range(n)], d, mat)


def lw_print(acc, zf):
    """Framed 3x3 element-tile print on the sage return wall (photos 1 and 3)."""
    f = Face('x', L_X0, 1)
    uc, zc = -29.25, zf + 1.70
    f.box(acc, uc - 0.28, uc + 0.28, 0.0, 0.03, zc - 0.43, zc + 0.43, 'frame')
    f.box(acc, uc - 0.25, uc + 0.25, 0.03, 0.032, zc - 0.40, zc + 0.40, 'print_paper')
    for k, (sym, col) in enumerate(PRINT_TILES):
        i, j = divmod(k, 3)
        u, z = uc + (j - 1) * 0.112, zc - 0.05 + (1 - i) * 0.112
        f.box(acc, u - 0.052, u + 0.052, 0.032, 0.034, z - 0.052, z + 0.052, 'ptile_' + col)
        text_in_frame(acc, sym, (L_X0 + 0.0345, u, z), (0, 1, 0), (0, 0, 1), 0.05, 'frame', 'sans', 0.001)


def lw_poster(acc, face, uc, zc, w, h, mat, ring=None):
    face.box(acc, uc - w / 2.0, uc + w / 2.0, 0.0, 0.012, zc - h / 2.0, zc + h / 2.0, mat)
    if ring:
        lw_disc(acc, face, uc, zc + 0.06, 0.013, 0.19, ring)
        lw_disc(acc, face, uc, zc + 0.06, 0.014, 0.11, 'print_paper')
    else:
        face.box(acc, uc - w / 2.0 + 0.05, uc + w / 2.0 - 0.05, 0.012, 0.014, zc + h / 2.0 - 0.18,
                 zc + h / 2.0 - 0.06, 'label_white')


def lw_finishes(fin, lt, zf):
    cz = L_CEIL
    # carpet over the vinyl in both parts of the room (the S2_2 / S2_3 partition is omitted, p6a)
    fin.box(L_X0, L_YS, zf, L_X1, L_YN, zf + 0.008, 'lounge_carpet')
    fin.box(L_XW, L_YW, zf, L_X0, L_YN, zf + 0.008, 'lounge_carpet')
    # paint: yellow between the south windows and on the corridor wall, sage return and west walls
    Face('y', L_YS, 1).box(fin, -11.60, -7.40, 0.0, 0.006, zf + 0.008, cz, 'wall_yellow')
    Face('x', L_X0, 1).box(fin, L_YS, L_YW, 0.0, 0.006, zf + 0.008, cz, 'wall_sage')
    ww, wd = Face('x', L_XW, 1), []
    for (ax, c, a, b, ents) in lines_of(2):
        if ax == 'x' and abs(c + PT / 2.0 - L_XW) < 0.01:      # partition centre line c, east face L_XW
            wd += [(e[0] - 0.06, e[1] + 0.06) for e in ents]
    for (u0, u1) in free_iv(L_YW, L_YN, wd):
        ww.box(fin, u0, u1, 0.0, 0.006, zf + 0.008, cz, 'wall_sage')
    for (u0, u1) in wd:
        ww.box(fin, u0, u1, 0.0, 0.006, zf + DOOR_H + 0.06, cz, 'wall_sage')
    cw = Face('y', L_YN, -1)
    doors = []
    for (ax, c, a, b, ents) in lines_of(2):
        if ax == 'y' and abs(c - L_YN) < 0.13:
            doors += [(e[0] - 0.06, e[1] + 0.06) for e in ents if e[1] > L_XW and e[0] < L_X1]
    for (u0, u1) in free_iv(L_XW, L_X1, doors):
        cw.box(fin, u0, u1, 0.0, 0.006, zf + 0.10, cz, 'wall_yellow')
    for (u0, u1) in doors:
        cw.box(fin, max(u0, L_XW), min(u1, L_X1), 0.0, 0.006, zf + DOOR_H + 0.06, cz, 'wall_yellow')
    # acoustic tile ceiling on a 0.6 m T-bar grid, around the lowered soffit
    for (x0, y0, x1, y1) in L_CEIL_RECTS:
        fin.box(x0, y0, cz, x1, y1, cz + 0.02, 'tile_ceiling')
        for k in range(int(math.ceil(x0 / 0.6)), int(math.floor(x1 / 0.6)) + 1):
            if x0 + 0.05 < k * 0.6 < x1 - 0.05:
                fin.box(k * 0.6 - 0.012, y0, cz - 0.006, k * 0.6 + 0.012, y1, cz, 'tbar')
        for k in range(int(math.ceil(y0 / 0.6)), int(math.floor(y1 / 0.6)) + 1):
            if y0 + 0.05 < k * 0.6 < y1 - 0.05:
                fin.box(x0, k * 0.6 - 0.012, cz - 0.006, x1, k * 0.6 + 0.012, cz, 'tbar')
    # soffit inside the portal: E-W oak slats on a dark backing over its south part, two linear lights
    sx0, sy0, sx1, sy1, sz = SOFFIT
    fin.box(sx0, sy0, sz, sx1, sy1, cz + 0.02, 'ceiling')
    fin.box(sx0, sy0, sz - 0.002, sx1, -27.35, sz, 'frame')
    y = sy0 + 0.03
    while y + 0.045 < -27.4:
        fin.box(sx0 + 0.02, y, sz - 0.035, sx1 - 0.02, y + 0.045, sz - 0.002, 'oak')
        y += 0.065
    for yl in (-26.55, -25.3):
        lt.poly([(sx0 + 0.3, yl - 0.05, sz - 0.003), (sx1 - 0.3, yl - 0.05, sz - 0.003),
                 (sx1 - 0.3, yl + 0.05, sz - 0.003), (sx0 + 0.3, yl + 0.05, sz - 0.003)], 'strip_light', (0, 0, -1))
    # recessed gypsum soffit with four downlights over the N-S high counter (interior_layout.md:108-110)
    fin.box(-17.5, -27.5, cz - 0.35, -15.5, -23.0, cz - 0.001, 'ceiling')
    for y in (-26.6, -25.6, -24.6, -23.6):
        lt.cyl(-16.5, y, cz - 0.354, cz - 0.35, 0.08, 'pendant_glow', 16)
    # pier by the portal's north end: white south face, grey east face with a framed dark poster (photo 1)
    fin.box(-7.2, -24.5, zf, -6.0, -24.0, cz, 'plaster')
    fin.box(-6.0, -24.5, zf + 0.008, -5.995, -24.0, cz, 'column_grey')
    fin.box(-5.995, -24.45, zf + 1.40, -5.985, -24.05, zf + 2.10, 'frame')
    fin.box(-5.985, -24.42, zf + 1.43, -5.983, -24.08, zf + 2.07, 'display_blue')
    lw_disc(fin, Face('x', -5.983, 1), -24.25, zf + 1.85, 0.001, 0.09, 'label_white')
    # suspended N-S linear lights (photo 3), hung on cords from the tile ceiling
    for (x, spans) in ((-12.4, ((-29.7, -27.3), (-26.7, -24.3), (-23.7, -21.3))),
                       (-9.6, ((-29.4, -27.0), (-26.7, -24.3), (-23.7, -21.3))),
                       (-19.0, ((-27.3, -24.9), (-24.3, -21.9)))):
        for (y0, y1) in spans:
            lt.box(x - 0.035, y0, zf + 2.50, x + 0.035, y1, zf + 2.56, 'tbar')
            lt.poly([(x - 0.03, y0 + 0.02, zf + 2.499), (x + 0.03, y0 + 0.02, zf + 2.499),
                     (x + 0.03, y1 - 0.02, zf + 2.499), (x - 0.03, y1 - 0.02, zf + 2.499)], 'strip_light',
                    (0, 0, -1))
            for yc in (y0 + 0.15, y1 - 0.15):
                lt.cyl(x, yc, zf + 2.56, cz - 0.006, 0.004, 'steel', 4, cap=False)


def lw_furniture(fu, lt, art, zf):
    sz = SOFFIT[4]
    # study counter behind the reeded west parapet, bar stools, three drum pendants over it (photo 1)
    fu.box(-5.70, -29.85, zf + 1.02, -5.05, -24.15, zf + 1.06, 'counter_stone')
    fu.box(-5.66, -29.85, zf + 0.80, -5.63, -24.15, zf + 1.02, 'oak')
    for yp in (-29.75, -27.0, -24.25):
        fu.box(-5.62, yp - 0.02, zf, -5.58, yp + 0.02, zf + 1.02, 'steel')
    for y in (-29.3, -28.2, -27.1, -26.0, -24.95):
        lw_bar_stool(fu, -6.05, y, zf)
    # three drums: photo 1 seen through the m_commons camera puts them at px 200/272/355 (model 193/269/343);
    # nothing shows at a fourth position y -28.85 (it would hang in front of the element print)
    for y in (-27.98, -27.11, -26.24):
        lw_drum(lt, -5.6, y, zf, sz - 0.035)
    # N-S high counter in the wing under its gypsum soffit (photo 3; interior_layout.md:108-110), stools
    fu.box(-16.8, -27.1, zf, -16.2, -23.4, zf + 1.0, 'desk')
    fu.box(-16.87, -27.15, zf + 1.0, -16.13, -23.35, zf + 1.04, 'counter_stone')
    for y in (-26.5, -25.5, -24.5):
        lw_bar_stool(fu, -17.27, y, zf)
        lw_bar_stool(fu, -15.73, y, zf)
    # booth pair by the south wall: white high-back seat with a brown cushion facing a dark grey seat
    y0, y1 = -30.35, -29.25
    fu.box(-12.40, y0, zf, -12.28, y1, zf + 1.40, 'booth_white')
    for (ya, yb) in ((y0, y0 + 0.05), (y1 - 0.05, y1)):
        fu.box(-12.40, ya, zf, -11.76, yb, zf + 1.20, 'booth_white')
    fu.box(-12.28, y0 + 0.05, zf, -11.80, y1 - 0.05, zf + 0.40, 'booth_white')
    fu.box(-12.28, y0 + 0.06, zf + 0.40, -11.78, y1 - 0.06, zf + 0.48, 'sofa_brown')
    fu.box(-12.28, y0 + 0.06, zf + 0.55, -12.20, y1 - 0.06, zf + 1.05, 'sofa_brown')
    fu.box(-11.74, y0 + 0.10, zf + 0.72, -11.16, y1 - 0.10, zf + 0.75, 'oak')
    fu.cyl(-11.45, (y0 + y1) / 2.0, zf + 0.02, zf + 0.72, 0.03, 'steel', 8, cap=False)
    fu.cyl(-11.45, (y0 + y1) / 2.0, zf, zf + 0.02, 0.22, 'steel', 12)
    fu.box(-10.62, y0, zf, -10.50, y1, zf + 1.00, 'seat_greydark')
    fu.box(-11.12, y0 + 0.03, zf, -10.62, y1 - 0.03, zf + 0.46, 'seat_greydark')
    # long study table, dark top in an oak edge, lime chairs on the north side and the east end
    fu.box(-10.9, -28.6, zf + 0.70, -9.3, -27.8, zf + 0.735, 'oak')
    fu.box(-10.86, -28.56, zf + 0.735, -9.34, -27.84, zf + 0.74, 'desk_dark')
    for (lx, ly) in ((-10.84, -28.54), (-9.40, -28.54), (-10.84, -27.90), (-9.40, -27.90)):
        fu.box(lx, ly, zf, lx + 0.04, ly + 0.04, zf + 0.70, 'steel')
    for x in (-10.5, -9.7):
        chair(fu, fu, fu, x, -27.18, 'S', zf, 'accent_green')
    chair(fu, fu, fu, -8.68, -28.2, 'W', zf, 'accent_green')
    # round tables with lime chairs
    for (x, y, ch) in ((-11.75, -28.65, 'WN'), (-12.3, -25.0, 'WEN'), (-10.5, -25.1, 'NES'),
                       (-10.65, -21.25, 'WE'), (-16.9, -21.45, 'WE'),
                       (-18.9, -21.45, 'WS'), (-19.25, -25.8, 'WEN')):
        lw_round_table(fu, x, y, zf, ch)
    # 281 north alcove (RESEARCH ANSWER 12f): square column ending the x -13.3 partition (p6a corridor_lines),
    # built-in bar x -11.3..-8.0, y -22.9..-22.3 with the open pass-through west of it; stools are an ESTIMATE
    fu.box(-13.5, -22.7, zf, -13.1, -22.3, L_CEIL, 'plaster')
    fu.box(-11.3, -22.85, zf, -8.075, -22.35, zf + 1.02, 'oak')
    fu.box(-11.3, -22.9, zf + 1.02, -8.075, -22.3, zf + 1.06, 'counter_stone')
    for x in (-10.5, -9.6, -8.7):
        lw_bar_stool(fu, x, -23.25, zf)
    # slatted oak bench on dark legs along the return wall, grey cushion; green and teal cubes (photo 3)
    bx0, bx1, by0, by1 = -13.79, -13.37, -28.9, -27.6
    for k in range(6):
        xs = bx0 + 0.01 + k * 0.07
        fu.box(xs, by0, zf + 0.40, xs + 0.055, by1, zf + 0.44, 'oak')
    for (lx, ly) in ((bx0 + 0.03, by0 + 0.05), (bx1 - 0.07, by0 + 0.05), (bx0 + 0.03, by1 - 0.09),
                     (bx1 - 0.07, by1 - 0.09)):
        fu.box(lx, ly, zf, lx + 0.04, ly + 0.04, zf + 0.40, 'stool')
    fu.box(bx0 + 0.02, -28.25, zf + 0.44, bx1 - 0.02, by1 - 0.02, zf + 0.52, 'seat_greydark')
    fu.box(-13.79, -29.40, zf, -13.34, -28.95, zf + 0.45, 'cube_green')
    fu.box(-14.30, -27.62, zf, -13.90, -27.22, zf + 0.62, 'teal')
    # black cube stool on oak legs and an orange cube seat
    fu.box(-11.40, -27.55, zf + 0.14, -11.00, -27.15, zf + 0.50, 'stool')
    for (lx, ly) in ((-11.37, -27.52), (-11.06, -27.52), (-11.37, -27.21), (-11.06, -27.21)):
        fu.box(lx, ly, zf, lx + 0.03, ly + 0.03, zf + 0.14, 'oak')
    fu.box(-12.81, -26.61, zf, -12.39, -26.19, zf + 0.42, 'cube_orange')
    # art: element print on the return wall, two posters on the west wall (photo 1)
    lw_print(art, zf)
    ww = Face('x', L_XW, 1)
    lw_poster(art, ww, -26.9, zf + 1.75, 0.60, 0.85, 'poster_orange', ring='teal')
    lw_poster(art, ww, -25.3, zf + 1.75, 0.60, 0.85, 'poster_red')


def build_commons_west(B):
    zf = FFL[2]
    fin, lt = B('WTHR2_281_Lounge_Finishes'), B('WTHR2_281_Lounge_Lights')
    fu, art = B('WTHR2_281_Lounge_Furniture'), B('WTHR2_281_Lounge_Art')
    lw_finishes(fin, lt, zf)
    lw_furniture(fu, lt, art, zf)
