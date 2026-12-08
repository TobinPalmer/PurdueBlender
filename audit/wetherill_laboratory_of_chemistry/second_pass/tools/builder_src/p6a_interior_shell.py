

# ----------------------------------------------------------------------------------------------
# Interior shell: slabs, corridors, partitions, doors, stairs, elevator, attic storey, lights, labs
# Layout follows interior_layout.md (ESTIMATE where no public plan exists; labelled there).
# Partitions meet the exterior walls only at piers (window schedules in p3b / p4).
# ----------------------------------------------------------------------------------------------

PT = 0.15
DOOR_W, DOOR_H = 1.0, 2.15
HALL = (-9.5, -17.0, 9.5, 5.3)
HALL_X = (-9.95, -17.45, 9.95, 5.75)
LOBBY = (-4.95, -30.585, 4.95, -23.6)
DOCK = (10.45, 24.4, 16.25, 28.02)        # drive-under loading bay (east end of the north recess)
ELEV = (10.025, -17.45, 12.5, -15.05)
CORRIDORS_BY_FLOOR = {
    # Per-floor CAD corridors read directly from wthr_floorplan_1..5.jpg (r03):
    # F1: south/west/east/middle ring + east breezeway vestibule + short N/NE stubs; NO north corridor
    #     (Store Room 127 and Shop 141A span full north depth y 8.7..28.02).
    1: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 8.7), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 29.6, 8.7), (29.6, 5.75, 38.023, 9.15), (-26.95, 8.7, -24.8, 19.6),
        (17.9, 8.7, 20.6, 17.7)],
    # F2: south/west/middle ring + north corridor ONLY west of x 17.9 (NE block is Biology/Tasker 216/217)
    #     + east corridor ONLY south of y 8.7; middle corridor 2H02 runs east to the Brown connector.
    2: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 19.6), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 17.7, 17.9, 19.6), (-26.95, 5.75, 38.023, 8.7)],
    # F3: NO north perimeter corridor and NO east corridor north of middle corridor 3H02 (occupied by
    #     large Biology/research suites 316, 317, 327, 333, 345, 357-359); short stubs 3H05 & 3H04.
    3: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 19.6), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 38.023, 8.7), (-2.4, 8.7, 0.2, 18.0)],
    # F4: NO north perimeter corridor and NO east corridor north of middle corridor 499C (occupied by
    #     large suites 415/417, 419/423, 427, 430, 440, 450); short west stub 499H.
    4: [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 18.0), (26.45, -17.45, 29.6, 8.7),
        (-26.95, 5.75, 38.023, 8.7)],
    # F5: Open column-grid attic mechanical/storage floor; ONLY short TA-office south corridor 599A!
    5: [(-10.5, -21.8, 4.2, -19.8)],
}
CORRIDORS = CORRIDORS_BY_FLOOR[2]
# name, hole box, run axis, floor-landing side (-1 = low end), mid-landing depth
STAIRS = [('S1', (-5.0, 10.5, -2.4, 16.3), 'y', 1, 1.3),
          ('S2', (-13.55, -15.95, -9.95, -11.5), 'y', -1, 1.3),
          # 1S05 stair (wthr_floorplan_1.jpg: grade door in the west wall at y 7.64, the k=6 window column of
          # p3b W_BRICK); west mid-landings kept 0.6 m back from the window glass like S8 (r02)
          ('S3', (-37.4, 5.83, -33.0, 8.53), 'x', 1, 1.3),
          # (r02) the r01 east-range stair S5 (x 33..38, y 10..12.7) is removed: wthr_floorplan_1..4.jpg show no
          # stair there (F1 116 suite, F2 216 suite, F3 316/314, F4 415-419), and interior_layout.md:83-86 lists none
          ('S6', (7.35, 21.0, 10.35, 25.6), 'y', -1, 1.3),
          ('S7', (32.6, -20.075, 36.4, -17.825), 'x', -1, 1.0),    # SE stair: 2006 plan hatch east of the corridor end
          # SW stair 1S06-3S06 (interior_layout.md:85: x -38.3..-33.0, y -20.0..-17.5, floor landings at the east end,
          # west mid-landings kept >= 0.6 m back from the west-wall glass); it replaces the SWL lab rooms (r02)
          ('S8', (-37.4, -20.075, -33.0, -17.135), 'x', 1, 1.0)]
S8_HOLE = (-38.05, -20.075, -33.0, -17.135)    # S8 well opens to the west wall; its mid-landings stop 0.6 m short
HOLE_OVR = {'S8': S8_HOLE, 'S3': (-38.05, 5.83, -33.0, 8.53)}    # slab holes that run to the west-wall glass
S_CUTS = [-38.007, -23.895, -17.555, -13.837, -4.95, 4.95, 13.837, 21.565, 27.905, 38.023]
W_CUTS = [-17.06, -7.76, 3.48, 5.83, 8.53, 11.74, 20.1]     # all on brick piers of the r02 west rhythm
E_CUTS = [-17.75, -11.41, -5.08, 0.665, 10.0, 17.7]     # on piers of the r02 east rhythm (p3b E_*)
# 1st floor (r02 C6): the Brown-link breezeway wall has Row D windows at y 4.84/10.52/13.72/16.86/19.40 and the
# 1H02 double door at 7.49 (p3b E_BREEZE_WIN / E_1H02); 116B/D/F offices between them (wthr_floorplan_1.jpg)
E_CUTS_F1 = [-17.75, -11.41, -5.08, 0.665, 12.2, 15.3, 17.7]
N_CUTS = [-24.78, -17.914, -10.65, -4.65, 1.35, 7.35, 10.35, 13.35, 17.997, 24.9]
I_CUTS = [-26.95, -20.2, -13.55, -5.0, -2.4, 2.2, 6.8, 13.4, 20.0, 26.45]
TOP_STAIRS = ('S1', 'S2', 'S3', 'S6')  # CAD wthr_floorplan_5.jpg: S1, S2(599S), S3(599J), S6 reach F5; SW/SE stop at F4
KNEE, KNEE_FLAT = 2.72, 4.544          # attic knee wall and start of the flat ceiling (from the wall line)


def s_cuts(n):
    """South-range cross-partition lines of floor n. 2nd floor (r02): 277 Brown Archive | 273 labs at x -26.6
    and 281 | 277 at x -21.1 (wthr_floorplan_2.jpg room labels; RR11d grid wthr_281_and_mellon_library_grid.jpg
    reads the 277 | 281 wall at x -21.07). Both sit on piers (SW-3|SW-4, SW-5|SW-6 of p3b S_W_COLS); the
    research text's x -22.2 would cut the SW-5 window column (deviations.md A6)."""
    if n == 3:      # Mellon Library (p6b4): 301D x -20.2..-4.95 (on the SW-6|SW-7 pier), 301 x -4.95..13.837
        return sorted([x for x in S_CUTS if x not in (-17.555, -13.837, 4.95)] + [-20.2])
    if n != 2:
        return S_CUTS
    m = ((-23.895, -26.6), (-17.555, -21.1))
    return [next((v for (k, v) in m if abs(x - k) < 1e-6), x) for x in S_CUTS]


def wall_line_y_south(x):
    return -31.035 if abs(x) < 14.28 else -28.26


def wall_line_y_north(x):
    return 28.47 if -17.464 < x < 17.547 else 30.865


def D(u, w=DOOR_W):
    return (u - w / 2.0, u + w / 2.0, 0.0, DOOR_H, 'door')


def G(u0, u1, za=0.9, zb=2.4):
    return (u0, u1, za, zb, 'glass')


def thin_wall(acc, axis, c, a, b, z0, z1, zf, entries=(), mat='partition', t=PT, leaf=None, glass=None,
              caps=(True, True), top=False):
    """Partition centred on the line axis=c, from a to b; entries are door/glass/elevator openings."""
    if b - a < 0.04:
        return
    face = Face(axis, c + t / 2.0, 1)
    ops = []
    for (u0, u1, za, zb, kind) in entries:
        ops.append((u0, u1, zf + za - (0.01 if za <= 0.0 else 0.0), zf + zb, mat))
    wall(acc, face, a, b, z0, z1, t, ops, lambda u, z: mat, mat, top=top, bottom=False, caps=caps)
    for (u0, u1, za, zb, kind) in entries:
        if kind == 'door' and leaf is not None:
            face.box(leaf, u0 + 0.02, u1 - 0.02, -t / 2 - 0.022, -t / 2 + 0.022, zf + 0.005, zf + zb - 0.01,
                     'wood_door')
            hu = u1 - 0.12
            face.box(leaf, hu - 0.012, hu + 0.012, -t / 2 + 0.022, -t / 2 + 0.07, zf + 0.98, zf + 1.1, 'steel')
            face.box(leaf, hu - 0.012, hu + 0.012, -t / 2 - 0.07, -t / 2 - 0.022, zf + 0.98, zf + 1.1, 'steel')
        elif kind == 'glass' and glass is not None:
            face.quad(glass, u0, u1, zf + za, zf + zb, -t / 2, 'glass')
            face.box(leaf, u0, u1, -t, 0.0, zf + za - 0.03, zf + za, 'frame')


def attic_partition(acc, axis, c, u_corr, u_wall, z0, sgn):
    """5th-floor cross partition under the roof slope; sgn = +1 when u grows from the wall line inward."""
    uk, uf = u_wall + sgn * KNEE, u_wall + sgn * KNEE_FLAT
    pts = [(u_corr, z0), (uk, z0), (uk, 16.2), (uf, Z_FLAT_U), (u_corr, Z_FLAT_U)]
    if sgn < 0:
        pts = pts[::-1]
    Face(axis, c, 1).prism(acc, pts, -PT / 2, PT / 2, 'partition')


def corridor_lines(n):
    """(axis, c, a, b, entries) for the corridor walls of floor n, matched to CAD plans wthr_floorplan_1..5.jpg."""
    L = []
    # ---- Floor 5: Open column-grid attic (wthr_floorplan_5.jpg) ----
    if n == 5:
        # TA offices 501-505 south of WTHR 200 well (x -9.5..3.8, y -19.8..-17.45) + corridor 599A (-21.8..-19.8)
        L.append(('y', -19.8, -9.95, 3.8, [D(-8.17), D(-5.51), D(-2.85), D(-0.19), D(2.47)]))
        L.append(('y', -21.8, -10.5, 4.2, [D(-1.5)]))
        L.append(('x', -9.95, -21.8, -17.45, [D(-20.8)]))
        L.append(('x', 3.8, -21.8, -17.45, [D(-20.8)]))
        # Library storage 506 south of East court (x 14.0..26.5, y -19.6..-15.45)
        L.append(('y', -19.6, 12.5, 26.5, [D(19.5)]))
        L.append(('x', 14.0, -19.6, -15.45, [D(-17.5)]))
        L.append(('x', 26.5, -19.6, -15.45, [D(-17.5)]))
        # Swihart/Safety 560 & Wolinsky 562 north of West court (x -26.5..-9.95, y -2.85..5.75)
        L.append(('x', -26.5, -2.85, 5.75, [D(1.5)]))
        L.append(('y', 5.75, -26.5, -9.95, [D(-18.0), D(-11.8)]))
        L.append(('x', -13.625, -2.85, 5.75, [D(3.0)]))
        L.append(('y', 1.4, -13.625, -9.95, [D(-11.8)]))
        # North attic storage rooms 537 (-17.5..-11.2) & 535 (-11.2..-4.8) along y 21.5..25.7
        L.append(('y', 21.5, -17.5, 4.0, [D(-14.3), D(-8.0)]))
        L.append(('x', -17.5, 21.5, 25.7, []))
        L.append(('x', -11.2, 21.5, 25.7, []))
        L.append(('x', -4.8, 21.5, 25.7, []))
        # Room 527 partial L-partition (x 4.0..12.8, y 16.5..25.7)
        L.append(('x', 4.0, 16.5, 21.5, []))
        # West room 565 (x -35.68..-31.5, y -2.5..5.75)
        L.append(('x', -31.5, -2.5, 5.75, [D(1.5)]))
        L.append(('y', -2.5, -35.68, -31.5, []))
        L.append(('y', 5.75, -35.68, -31.5, []))
        # East rooms 516 (x 30.2..35.7, y 5.5..9.2) & 513 (x 28.0..31.5, y -10.5..-7.5)
        L.append(('x', 30.2, 5.5, 9.2, [D(7.35)]))
        L.append(('y', 5.5, 30.2, 35.7, []))
        L.append(('y', 9.2, 30.2, 35.7, []))
        L.append(('x', 28.0, -10.5, -7.5, [D(-9.0)]))
        L.append(('x', 31.5, -10.5, -7.5, []))
        L.append(('y', -10.5, 28.0, 31.5, []))
        L.append(('y', -7.5, 28.0, 31.5, []))
        # Core doors (S2, lift, S3/599J)
        L.append(('y', -17.45, -13.55, -9.95, [D(-11.75)]))
        L.append(('y', -17.45, 10.025, 12.5, [(10.76, 11.76, 0.0, 2.15, 'elev')]))
        return L

    dS = [-26.735, -20.725, -15.696, -9.394, 17.70, 24.735, 28.79]
    if n in (1, 2):
        # 2nd floor west doors read on the RR11d grid: 273, 277, 281 and the 281 alcove (r02)
        west = dS if n == 1 else [-28.3, -22.3, -15.45, -12.05]
        L.append(('y', -20.0, -29.575, -4.95, [D(u) for u in west if u < 0]))
        if n == 2:      # Leighty Commons storefront on the corridor
            L.append(('y', -20.0, 4.95, 29.675, [G(5.5, 8.6, 0.1, 2.6), D(9.4, 1.5), G(10.2, 13.3, 0.1, 2.6)] +
                      [D(u) for u in dS if u > 14.0]))
        else:
            L.append(('y', -20.0, 4.95, 29.675, [D(u) for u in [9.394] + dS if u > 0]))
    elif n == 3:
        # Mellon Library floor (p6b4; interior_layout.md:78-79)
        ds = [(-21.6 if abs(u + 20.725) < 1e-6 else u) for u in dS] + [-4.5]
        L.append(('y', -20.0, -29.575, 29.675, sorted([D(u) for u in ds] + [(-0.725, 0.925, 0.0, 2.6, 'open')])))
        L.append(('x', -4.95, -30.585, -22.8, [D(-29.2)]))
        L.append(('y', -22.8, -14.175, 1.075, [D(0.1, 1.5)]))
        for x in (-14.1, -8.2, -0.8, 1.0):
            L.append(('x', x, -22.8, -20.075, []))
    else:
        # Floor 4: 475 SW, 482/401/402 library upper, 405/409/410 SE
        L.append(('y', -20.0, -29.575, 29.675, [D(u) for u in sorted(dS + [-2.0, 2.0, 9.394])]))
    if n == 1:
        L.append(('y', -17.45, -26.95, -13.55, [D(-25.6), D(-14.9)]))
        L.append(('y', -15.525, 12.5, 26.45, [D(13.55), D(15.7), D(25.35)]))
        L.append(('x', -26.95, -17.45, 5.75, [D(-12.75, 1.5), D(-4.1), D(4.65)]))
        L.append(('x', 26.45, -15.525, 5.75, [D(-10.0, 1.5), D(-3.6), D(1.6)]))
        L.append(('x', -13.625, -17.45, -3.0, [D(-3.9)]))
        L.append(('x', -16.25, -3.0, 5.75, [D(2.6)]))
        L.append(('y', -2.475, 14.625, 26.45, [D(15.7)]))
    else:
        L.append(('y', -17.45, 12.5, 26.45, [D(13.5), D(19.5), D(25.4)]))
        L.append(('x', -26.95, -2.85, 5.75, [D(1.45)]))
        L.append(('x', 26.45, -17.45, -15.45, []))
        L.append(('x', 26.45, -2.55, 5.75, [D(1.6)]))
        if n == 2:      # 281 | 277 + 281 north alcove and 285 remnant
            L.append(('x', -21.1, -27.81, -20.075, [D(-22.1)]))
            L.append(('x', -13.3, -22.3, -20.075, []))
            L.append(('x', -8.0, -22.6, -20.075, []))
            L.append(('y', -22.6, -8.075, -5.05, [D(-6.0)]))
    L.append(('y', -17.45, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', -17.45, 10.025, 12.5, [(10.76, 11.76, 0.0, 2.15, 'elev')]))

    # West corridor outer wall (x = -29.5)
    if n == 1:
        L.append(('x', -29.5, -20.075, 8.775, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18)]))
        # Short NW stub corridor 1H04 (x -26.95..-24.8, y 8.7..19.6)
        L.append(('x', -26.95, 8.7, 19.675, [D(10.5), D(15.2)]))
        L.append(('x', -24.8, 8.7, 19.675, [D(11.0), D(15.8)]))
        L.append(('y', 19.6, -26.95, -24.8, [D(-25.87)]))
    elif n == 2:
        L.append(('x', -29.5, -20.075, 19.675, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 10.135, 15.67)]))
        L.append(('x', -26.95, 8.7, 17.7, [D(13.2)]))
    elif n == 3:
        # West corridor runs to 3H05 stub (y 19.6) serving 352/354/358/355/353
        L.append(('x', -29.5, -20.075, 19.675, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 11.0, 16.5)]))
        L.append(('x', -26.95, 8.7, 19.675, [D(11.2), D(16.2)]))
        L.append(('y', 19.6, -29.575, -26.95, [D(-28.25)]))
        # Short central north stub 3H04 (x -2.4..0.2, y 8.7..18.0) serving 333/327/331
        L.append(('x', 0.2, 8.7, 18.0, [D(11.5), D(15.8)]))
        L.append(('y', 18.0, -2.4, 0.2, [D(-1.1)]))
    else:  # Floor 4
        L.append(('x', -29.5, -20.075, 18.0, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 13.5)]))
        L.append(('x', -26.95, 8.7, 18.0, [D(13.0)]))
        L.append(('y', 18.0, -29.575, -26.95, [D(-28.25)]))

    # East corridor outer wall (x = 29.6): stops at middle corridor y = 8.7 on ALL floors F1-F4!
    if n == 1:
        # 1H02 runs east through the breezeway vestibule (5.75..9.15) to the east door; 116/117 NE north stub
        L.append(('x', 29.6, -20.075, 9.15, sorted([D(u) for u in (-18.95, -11.0, -2.0, 3.0)] +
                                                    [(5.825, 9.075, 0.0, 2.5, 'open')])))
        L.append(('y', 5.75, 29.675, 38.023, [D(31.4)]))
        L.append(('y', 9.15, 29.675, 38.023, [D(31.4)]))
        # Short 1H02 north stub into 116/117 Resource Room (x 17.9..20.6, y 8.7..17.7)
        L.append(('x', 17.9, 8.7, 17.7, [D(12.5)]))
        L.append(('x', 20.6, 8.7, 17.7, [D(12.5), D(16.0)]))
        L.append(('y', 17.7, 17.9, 20.6, [D(19.25)]))
    else:
        # F2-F4: east corridor stops at y = 8.7; middle corridor runs east to Brown link (y 5.75..8.7, x 29.6..38.023)
        L.append(('x', 29.6, -20.075, 5.75, [D(u) for u in (-18.95, -14.58, -8.245, -1.91, 3.0)]))
        L.append(('y', 5.75, 29.6, 38.023, [D(32.5)]))
        L.append(('y', 8.7, 29.6, 38.023, [D(33.5)]))

    # North corridor walls: ONLY Floor 2 has the north corridor (y 17.7..19.6, x -26.95..17.9)
    if n == 2:
        inner2 = (-23.575, -16.875, -9.275, -3.7, -0.1, 4.5, 10.1, 15.5)
        L.append(('y', 17.7, -26.95, 17.9, [D(u) for u in inner2]))
        L.append(('y', 19.6, -29.575, 17.9, [D(u) for u in (-27.2, -21.35, -14.28, -7.65, -1.65, 4.35, 8.85, 11.85,
                                                              15.67)]))
        L.append(('x', 17.9, 8.7, 19.675, [D(18.65)]))         # closes east end of 2H03 at NE block 217

    # Middle corridor south & north walls (y = 5.75 and y = 8.7)
    L.append(('y', 5.75, -26.95, -13.55, [D(-14.9)] if n == 1 else [D(-20.25)]))
    L.append(('y', 5.75, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', 5.75, 9.95, 26.45, [D(12.3), D(20.5)]))
    if n == 1:
        L.append(('y', 8.7, -24.8, 17.9, [D(-20.0), D(-11.0), D(-3.7), D(4.5), D(13.5)]))
        L.append(('y', 8.7, 20.6, 29.6, [D(25.0)]))
    elif n == 2:
        L.append(('y', 8.7, -26.95, 29.6, [D(u) for u in (-23.575, -16.875, -9.275, -3.7, -0.1, 4.5, 10.1, 15.5, 23.2)]))
    elif n == 3:
        L.append(('y', 8.7, -26.95, -2.4, [D(-22.0), D(-13.5), D(-7.2), D(-3.7)]))
        L.append(('y', 8.7, 0.2, 29.6, [D(5.5), D(13.5), D(23.0)]))
    else:  # Floor 4
        L.append(('y', 8.7, -26.95, 29.6, [D(-21.5), D(-12.5), D(-6.5), D(-3.7), D(5.5), D(13.5), D(23.0)]))
    return L


def suite_lines(n):
    """(axis, c, a, b) cross partitions of floor n, matched to CAD plans wthr_floorplan_1..4.jpg."""
    L = []
    for x in s_cuts(n)[1:-1]:
        if n in (1, 2) and abs(abs(x) - 4.95) < 1e-6:
            continue                      # lobby walls are built with the lobby
        if n == 2 and abs(x + 21.1) < 1e-6:
            continue                      # 281 | 277 is built in corridor_lines with its door
        if n == 3 and abs(x + 4.95) < 1e-6:
            continue                      # 301 | 301D is built in corridor_lines with its door
        if n == 2 and abs(x + 13.837) < 1e-6:
            continue                      # room 281 runs west past this line
        if n == 1 and abs(x + 23.895) < 1e-6:
            continue                      # F1: WTHR 175 is one large SW teaching lab (x -32.5..-17.55)
        if n == 4 and abs(x + 23.895) < 1e-6:
            continue                      # F4: WTHR 475 is one large SW lab (x -33..-17.55)
        y0 = -30.585 if abs(x) < 13.8 else -27.81
        L.append(('x', x, y0, -20.075))
    # West range cross partitions per floor
    if n in (1, 4):
        # F1: 165/168 Mass Spec + 144/148/152 NW; F4: 465 large Mei lab (y -17..5.8) + 454/450 NW
        w_cuts_n = [-17.06, -5.0, 5.83, 8.53, 19.6] if n == 1 else [-17.06, 5.83, 8.53, 19.6]
    elif n == 3:
        # F3: NMR 365/367B/369 + 352/354/358 NW
        w_cuts_n = [-17.06, -11.0, -3.5, 5.83, 8.53, 13.5, 19.6]
    else:
        w_cuts_n = W_CUTS
    for y in w_cuts_n:
        if y in (5.83, 8.53):
            continue
        L.append(('y', y, -38.007, -29.575))

    # East range cross partitions (south of middle corridor y = 5.75)
    if n == 1:
        # 111 + large open 114 ITaP (y -14.2..5.75) + NE 116 offices north of y 9.15
        L.append(('y', -14.2, 29.675, 38.023))
        for y in (12.2, 15.3, 19.6, 24.5):
            L.append(('y', y, 29.675, 38.023))
    elif n == 2:
        # 211 + large 214 ITaP (y -13.0..5.75)
        L.append(('y', -13.0, 29.675, 38.023))
        L.append(('y', -3.5, 29.675, 38.023))
    elif n == 3:
        # 311 + 312/313 Biology + 314
        for y in (-14.0, -3.5):
            L.append(('y', y, 29.675, 38.023))
    else:  # Floor 4: 411 + large 413 Wei lab (y -14.0..5.75)
        L.append(('y', -14.0, 29.675, 38.023))

    # North & NE suites per floor (TRUE CAD layouts!)
    if n == 1:
        # Shop 141A (-17.9..-5.0, y 8.7..28.02), Store Room 127 (-2.4..17.9, y 8.7..28.02),
        # NW Mass Spec 152/151/149/148/150, NE 117/116 Resource Room (x 20.6..38.02)
        L.append(('x', -17.914, 8.775, 30.415))
        L.append(('x', -24.8, 19.675, 30.415))
        L.append(('y', 19.6, -24.8, -17.914))
        L.append(('x', 17.9, 17.7, 30.415))
        L.append(('x', 29.6, 9.15, 30.415))                   # 117 | 116 spine
        for y in (15.5, 22.0):
            L.append(('y', y, 20.6, 29.6))                    # 117A/B/C/D
    elif n == 2:
        # North range (west of x 17.9) + inner north band (west of x 17.9) + large NE Biology 217 & Tasker 216
        for x in (-24.78, -17.914, -10.65, -4.65, 1.35, 13.35):
            y1 = 28.02 if -17.95 < x < 18.0 else 30.415
            L.append(('x', x, 19.675, y1))
        for x in (-20.2, -13.55, 2.2, 6.8, 13.4):
            L.append(('x', x, 8.775, 17.625))
        # NE block (x 17.9..38.023, y 8.7..30.415): 217 Biology (17.9..28.5) | 216 Tasker (28.5..38.023)
        L.append(('x', 28.5, 8.775, 30.415))
        L.append(('y', 21.5, 17.9, 28.5))
        L.append(('y', 19.6, 28.5, 38.023))
    elif n == 3:
        # F3 CAD (wthr_floorplan_3.jpg): NO north corridor! Large suites spanning y 8.7..28.02/30.415:
        # NW 358/359 Mao (-38..-24.8, y 19.6..30.4), 357 Mei (-24.8..-17.9, y 19.6..30.4),
        # 345/333 Skrynnikov (-26.95..-5.0, y 8.7..28.02), 327 Tantama (0.2..17.9, y 8.7..28.02),
        # 317 Biology (17.9..28.5, y 8.7..30.415), 316 Biology (28.5..38.023, y 8.7..30.415)
        L.append(('x', -24.8, 19.6, 30.415))
        L.append(('x', -17.914, 8.775, 30.415))
        L.append(('y', 19.6, -26.95, -17.914))
        L.append(('y', 19.0, -17.914, -5.0))                  # 345 | 333A/B/C sub-division
        L.append(('x', -11.0, 19.0, 28.02))                   # 333C | 333B
        L.append(('x', -5.0, 17.625, 28.02))                  # 333B | 331/327 (closes east wall of 333B!)
        L.append(('x', 6.5, 8.775, 28.02))                    # 327 west | 327 east
        L.append(('y', 19.675, 6.5, 10.35))                   # closes south of S6 stair bay in 327
        L.append(('x', 10.35, 8.775, 19.675))                 # divides 327e clear of S6
        L.append(('x', 17.997, 8.775, 30.415))                # 327 | 317 Biology
        L.append(('x', 28.5, 8.775, 30.415))                  # 317 | 316 Biology
        L.append(('y', 14.5, 28.5, 38.023))                   # 316A | 316 main
    else:
        # F4 CAD (wthr_floorplan_4.jpg): NO north corridor! Large suites spanning y 8.7..28.02/30.415:
        # 450 Negishi (NW), 442/440 Chmielewski, 430 Darkroom/Wei, 427 Wei, 419/423 Uyeda, 415/417 Negishi
        L.append(('y', 19.6, -38.007, -17.914))               # 454 | 450
        L.append(('x', -24.8, 19.6, 30.415))                  # 450A | 450D
        L.append(('x', -17.914, 8.775, 30.415))               # 442/450 | 440
        L.append(('y', 19.6, -17.914, 6.5))                   # 440/428 | 440B/430C
        L.append(('x', -9.0, 8.775, 28.02))                   # 440 | 430
        L.append(('x', 0.5, 8.775, 28.02))                    # 430 | 428
        L.append(('x', 10.5, 8.775, 28.02))                   # 428/430 | 427 Wei
        L.append(('x', 17.997, 8.775, 30.415))                # 427 | 419/423 Uyeda
        L.append(('x', 28.5, 8.775, 30.415))                  # 419/423 | 415/417 Negishi
        L.append(('y', 20.5, 17.997, 38.023))                 # 419/417 | 423/415

    # Central strip (between light courts and WTHR 200)
    if n == 1:
        L.append(('y', -3.0, -26.95, -9.95))           # 172 | 160 and 162; 162B | 162
        L.append(('x', 14.625, -15.525, -2.475))       # 104 | shafts 199 and the 121 south leg
        L.append(('y', -8.4, 9.95, 14.625))            # 121 south leg | shafts 199
        L.append(('x', 19.4, -2.475, 5.75))            # 121 Demo Prep | 120 Outreach
    else:
        L.append(('x', -13.625, -2.85, 5.75))
        L.append(('x', 14.625, -2.55, 5.75))
    return L


def attic_lines():
    """5th floor CAD rooms (wthr_floorplan_5.jpg): open attic; only TA offices 501-505 cross-walls."""
    return []


def core_lines(n=1):
    """Stair and lift shaft walls (axis, c, a, b) of floor n (S6 on the 5th floor is built separately)."""
    L = [('x', -5.0, 8.775, 17.625), ('x', -2.4, 8.775, 17.625), ('y', 10.425, -5.0, -2.4),         # S1
         ('y', -11.5, -13.55, -9.95),                                                             # S2
         ('x', 10.025, -17.45, -15.05), ('x', 12.5, -17.45, -15.05), ('y', -15.05, 10.025, 12.5)]  # lift
    if n < 5:
        L += [('y', 5.83, -38.007, -29.575), ('y', 8.53, -38.007, -29.575),                       # S3
              ('x', 7.35, 19.675, 28.02), ('x', 10.35, 19.675, 28.02), ('y', 25.6, 7.35, 10.35),  # S6
              ('y', -20.175, 29.675, 38.023), ('y', -17.75, 29.675, 38.023),                       # S7 full enclosure
              ('y', -20.175, -38.007, -29.575)]                                                    # S8
        if n > 1:
            L.append(('x', 36.5, -20.275, -17.825))
    else:
        # F5: S3 (599J) reaches F5 inside knee wall (-35.68..-31.5, y 5.83..8.53) -> clipped below roof slope
        L += [('y', 5.83, -33.8, -31.5), ('y', 8.53, -33.8, -31.5)]
    return L


def slab_holes(n):
    if n == 1:
        return [HALL_X, DOCK]
    H = [(c[1] - TW, c[2] - TW, c[3] + TW, c[4] + TW) for c in COURTS]
    for s in STAIRS:
        if n == 5 and s[0] not in TOP_STAIRS:
            continue
        if n == 2 and s[0] == 'S7':
            H.append((31.4, -20.075, 36.6, -17.825))          # F1 straight flight 1S02 from grade landing
        else:
            H.append(HOLE_OVR.get(s[0], s[1]))
    H.append(ELEV)
    if n == 2:
        H.append(LOBBY)
    return H


def floor_mat_for(n):
    corrs = CORRIDORS_BY_FLOOR[n]
    def _fn(x, y):
        for r in corrs:
            if in_rect(x, y, r):
                return 'terrazzo'
        if n in (1, 2) and in_rect(x, y, (-4.95, -30.6, 4.95, -20.0)):
            return 'terrazzo'
        if n == 1 and in_rect(x, y, (36.4, -20.1, 38.05, -17.8)):
            return 'terrazzo'                                  # 1S02 at-grade east entrance landing
        return 'concrete' if n == 5 else 'vinyl'
    return _fn


def hole_edge(acc, rect, side, z0, z1, mat='plaster'):
    """Vertical edge face of a slab hole, facing into the hole (side: 'S','N','W','E' edge of the rect)."""
    x0, y0, x1, y1 = rect
    if side == 'S':
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mat, (0, 1, 0))
    elif side == 'N':
        acc.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], mat, (0, -1, 0))
    elif side == 'W':
        acc.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], mat, (1, 0, 0))
    else:
        acc.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], mat, (-1, 0, 0))


def build_slabs(B):
    for n in range(1, 6):
        corrs = CORRIDORS_BY_FLOOR[n]
        ex = [r[0] for r in corrs] + [r[2] for r in corrs] + [-4.95, 4.95, 36.4]
        ey = [r[1] for r in corrs] + [r[3] for r in corrs] + [-20.1, -17.8]
        acc = B('WTHR_InteriorFloor_%d' % n)
        z0, z1 = (ZB, FFL[1]) if n == 1 else (CEIL[n - 1], FFL[n])
        slab_cells(acc, INNER, slab_holes(n), z0, z1, None, 'ceiling' if n > 1 else None, None, ex, ey,
                   top_fn=floor_mat_for(n), sides=False)
        if n == 1:
            continue
        for (nm, box, run, land, LD) in STAIRS:
            if n == 5 and nm not in TOP_STAIRS:
                continue
            side = {('y', 1): 'N', ('y', -1): 'S', ('x', 1): 'E', ('x', -1): 'W'}[(run, land)]
            hole_edge(acc, box, side, z0, z1)
        if n == 2:
            hole_edge(acc, LOBBY, 'N', z0, z1)


def stair_flight_set(acc, rail, box, run, land, LD, z0, z1):
    x0, y0, x1, y1 = box
    h = z1 - z0
    nr = max(6, int(math.ceil(h / 2.0 / 0.18)))
    rise = h / 2.0 / nr
    a0, a1, w0, w1 = (y0, y1, x0, x1) if run == 'y' else (x0, x1, y0, y1)
    s_f, s_far, sg = (a0, a1, 1) if land < 0 else (a1, a0, -1)
    tread = (abs(s_far - s_f) - LD) / (nr - 1)
    wm = (w0 + w1) / 2.0

    def sbox(sa, sb, wa, wb, za, zb, mat='stair_tread'):
        if run == 'y':
            acc.box(min(wa, wb), min(sa, sb), za, max(wa, wb), max(sa, sb), zb, mat)
        else:
            acc.box(min(sa, sb), min(wa, wb), za, max(sa, sb), max(wa, wb), zb, mat)

    def P(s, w, z):
        return (w, s, z) if run == 'y' else (s, w, z)

    zm = z0 + h / 2.0
    s_land = s_far - sg * LD
    for k in range(nr - 1):
        sa, sb = s_f + sg * k * tread, s_f + sg * (k + 1) * tread
        zt = z0 + (k + 1) * rise
        sbox(sa, sb, w0, wm - 0.03, max(zt - rise - 0.18, ZB), zt)
        sa2, sb2 = s_land - sg * k * tread, s_land - sg * (k + 1) * tread
        zt2 = zm + (k + 1) * rise
        sbox(sa2, sb2, wm + 0.03, w1, zt2 - rise - 0.18, zt2)
    sbox(s_land, s_far, w0, w1, zm - 0.25, zm)
    # handrails on both sides of the well and balusters
    for (wa, za, zb, sa, sb) in ((wm - 0.06, z0, zm, s_f, s_land), (wm + 0.06, zm, z1, s_land, s_f)):
        rail.beam(P(sa, wa, za + 0.95), P(sb, wa, zb + 0.95), 0.05, 0.05, 'steel')
        cnt = max(2, int(abs(sb - sa) / 0.9))
        for i in range(cnt + 1):
            s = sa + (sb - sa) * i / cnt
            z = za + (zb - za) * i / cnt
            q = P(s, wa, 0)
            rail.box(q[0] - 0.015, q[1] - 0.015, z, q[0] + 0.015, q[1] + 0.015, z + 0.95, 'steel')


def well_guard(rail, box, run, land, LD, zf):
    """Top landing of a stair that does not continue up: glass guard along the well and across the
    open half over the flight below, with a steel cap."""
    x0, y0, x1, y1 = box
    a0, a1, w0, w1 = (y0, y1, x0, x1) if run == 'y' else (x0, x1, y0, y1)
    s_f, s_far, sg = (a0, a1, 1) if land < 0 else (a1, a0, -1)
    wm = (w0 + w1) / 2.0
    s_land = s_far - sg * LD

    def gbox(sa, sb, wa, wb, za, zb, mat):
        if run == 'y':
            rail.box(min(wa, wb), min(sa, sb), za, max(wa, wb), max(sa, sb), zb, mat)
        else:
            rail.box(min(sa, sb), min(wa, wb), za, max(sa, sb), max(wa, wb), zb, mat)
    for (sa, sb, wa, wb) in ((s_f, s_land, wm - 0.03, wm + 0.03),
                             (s_f + sg * 0.02, s_f + sg * 0.08, w0 + 0.02, wm - 0.03)):
        gbox(sa, sb, wa, wb, zf, zf + 0.98, 'glass')
        gbox(sa, sb, wa - 0.01, wb + 0.01, zf + 0.98, zf + 1.03, 'steel')


def build_stairs_and_cores(B):
    for n in range(1, 6):
        tr = B('WTHR_StairTread_F%d' % n)
        rail = B('WTHR2_Stair_Rails')
        if n < 5:
            for (nm, box, run, land, LD) in STAIRS:
                if n == 4 and nm not in TOP_STAIRS:
                    well_guard(rail, box, run, land, LD, FFL[4])
                    continue
                if n == 1 and nm == 'S7':
                    # 1S02 dedicated at-grade east entrance landing (x 36.6..38.023, FFL[1] = -0.60) + straight
                    # CAD flight rising WEST from x = 36.6 to Floor 2 landing x = 31.4 (wthr_floorplan_1.jpg)
                    nr = 18
                    rise = (FFL[2] - FFL[1]) / nr
                    tr_w = (36.6 - 31.4) / nr
                    for k in range(nr):
                        xa = 36.6 - (k + 1) * tr_w
                        xb = 36.6 - k * tr_w
                        zt = FFL[1] + (k + 1) * rise
                        tr.box(xa, -20.02, max(zt - rise - 0.20, ZB), xb, -17.88, zt, 'stair_tread')
                    for yr in (-19.95, -17.95):
                        rail.beam((36.6, yr, FFL[1] + 0.92), (31.4, yr, FFL[2] + 0.92), 0.045, 0.045, 'steel')
                        for t in (0.0, 0.33, 0.66, 1.0):
                            xr = 36.6 - 5.2 * t
                            zr = FFL[1] + (FFL[2] - FFL[1]) * t
                            rail.box(xr - 0.015, yr - 0.015, zr, xr + 0.015, yr + 0.015, zr + 0.92, 'steel')
                    continue
                stair_flight_set(tr, rail, box, run, land, LD, FFL[n], FFL[n + 1])
                if nm in HOLE_OVR:  # S3/S8: glass guard on the free west edge of the mid-landing, 0.6 m off the glass
                    zm = (FFL[n] + FFL[n + 1]) / 2.0
                    rail.box(box[0] - 0.02, box[1], zm, box[0], box[3], zm + 0.98, 'glass')
                    rail.box(box[0] - 0.03, box[1], zm + 0.98, box[0] + 0.01, box[3], zm + 1.03, 'steel')
        else:
            # roof-access stair to the penthouse (straight flight, 5th floor to the roof slab)
            nr = 16
            rise = (Z_FLAT_U - FFL[5]) / nr
            for k in range(nr):
                y = 12.3 + k * 0.21
                tr.box(15.0, y, FFL[5] + k * rise, 16.2, y + 0.21, FFL[5] + (k + 1) * rise, 'stair_tread')
            rail.beam((14.95, 12.3, FFL[5] + 0.95), (14.95, 15.66, Z_FLAT_U), 0.05, 0.05, 'steel')
            for (nm, box, run, land, LD) in STAIRS:
                if nm in TOP_STAIRS:
                    well_guard(rail, box, run, land, LD, FFL[5])
        cw = B('WTHR_StairCoreWall_F%d' % n)
        z0 = ZB if n == 1 else FFL[n] - 0.35
        for (axis, c, a, b) in core_lines(n):
            thin_wall(cw, axis, c, a, b, z0, CEIL[n], FFL[n], mat='plaster', t=0.2)
        if n == 5:
            # S6 stands under the north roof slope: its walls follow the attic ceiling profile
            prof = [(19.675, z0), (25.7, z0), (25.7, 16.226), (23.926, Z_FLAT_U), (19.675, Z_FLAT_U)]
            for xc in (7.35, 10.35):
                Face('x', xc, 1).prism(cw, prof, -0.1, 0.1, 'plaster')
            Face('x', 7.45, 1).prism(cw, [(25.5, z0), (25.7, z0), (25.7, 16.226), (25.5, 16.33)], 0.0, 2.8,
                                     'plaster')
        ed = B('WTHR_ElevatorDoor_F%d' % n)
        f = Face('y', -17.45, -1)
        f.box(ed, 10.78, 11.26, 0.04, 0.07, FFL[n], FFL[n] + 2.12, 'steel')
        f.box(ed, 11.26, 11.74, 0.04, 0.07, FFL[n], FFL[n] + 2.12, 'steel')
        f.box(ed, 10.68, 11.84, 0.075, 0.1, FFL[n] + 2.12, FFL[n] + 2.22, 'frame')
        f.box(ed, 10.68, 10.76, 0.075, 0.1, FFL[n], FFL[n] + 2.12, 'frame')
        f.box(ed, 11.76, 11.84, 0.075, 0.1, FFL[n], FFL[n] + 2.12, 'frame')
        f.box(ed, 11.95, 12.05, 0.075, 0.09, FFL[n] + 1.0, FFL[n] + 1.25, 'steel')        # call button plate


def build_partitions(B):
    glass = B('WTHR2_Interior_Glass')
    for n in range(1, 6):
        cp = B('WTHR_CorridorPartition_F%d' % n)
        sp = B('WTHR_LabSuitePartition_F%d' % n)
        z0, z1 = FFL[n] - 0.02, CEIL[n]
        for (axis, c, a, b, entries) in corridor_lines(n):
            ents = [e for e in entries if a + 0.1 < e[0] and e[1] < b - 0.1]
            # On Floor 5, clip walls that enter the sloped-roof perimeter band (outside KNEE_FLAT) to z = 16.15
            # so no partition edge ever pokes through the sloped terracotta tile roof!
            wz1 = z1
            if n == 5:
                mx = (a + b) / 2.0 if axis == 'y' else c
                my = c if axis == 'y' else (a + b) / 2.0
                if not (under_flat(mx, my) and (under_flat(a, c) if axis == 'y' else under_flat(c, a))
                        and (under_flat(b, c) if axis == 'y' else under_flat(c, b))):
                    wz1 = 16.15
            thin_wall(cp, axis, c, a, b, z0, wz1, FFL[n], ents, leaf=cp, glass=glass)
        if n < 5:
            for (axis, c, a, b) in suite_lines(n):
                thin_wall(sp, axis, c, a, b, z0, z1, FFL[n])
        else:
            # Floor 5 (wthr_floorplan_5.jpg): TA offices 501-505 cross-partitions + open column grid!
            for xc in (-6.84, -4.18, -1.52, 1.14):
                thin_wall(sp, 'x', xc, -19.8, -17.45, z0, z1, FFL[5])
            # Structural attic column grid (~6.3 m spacing across open attic floor per wthr_floorplan_5.jpg)
            cols = B('WTHR2_Attic_Columns')
            col_xs = (-31.5, -25.2, -18.9, -12.6, -6.3, 0.0, 6.3, 12.6, 18.9, 25.2, 31.5)
            col_ys = (-23.8, -16.8, -10.2, -3.6, 3.0, 9.6, 16.2, 22.8)
            for cx in col_xs:
                for cy in col_ys:
                    if not under_flat(cx, cy):
                        continue
                    if any(in_rect(cx, cy, h, 0.6) for h in slab_holes(5)):
                        continue
                    if -9.9 < cx < 3.8 and -21.8 < cy < -17.4:
                        continue
                    cols.box(cx - 0.18, cy - 0.18, FFL[5], cx + 0.18, cy + 0.18, Z_FLAT_U, 'concrete')
            # Attic mechanical air handlers & ductwork in open NW / NE / S bays (matching wthr_floorplan_5.jpg)
            mech = B('WTHR2_Attic_Mech')
            for (mx0, my0, mx1, my1, mz1) in (
                (-31.0, 12.0, -24.5, 16.8, FFL[5] + 2.1),    # NW AHU
                (-22.0, 12.0, -15.5, 15.8, FFL[5] + 1.9),    # N-W fan unit
                (21.0, 18.0, 29.0, 23.5, FFL[5] + 2.1),      # NE attic AHU
                (21.0, 10.5, 27.5, 14.2, FFL[5] + 1.8),      # NE fan unit
                (-31.0, -15.5, -28.0, -6.0, FFL[5] + 1.7),   # West duct plenum
                (-23.0, -24.2, -13.5, -21.8, FFL[5] + 1.7),  # SW attic mechanical
                (17.0, -24.2, 27.5, -21.6, FFL[5] + 1.6),    # 596A library storage racks
            ):
                mech.box(mx0, my0, FFL[5], mx1, my1, mz1, 'mech')
                mech.box(mx0 + 0.2, my0 + 0.2, mz1, mx1 - 0.2, my1 - 0.2, mz1 + 0.18, 'galv')
            # Exposed overhead galvanized supply trunks running beneath the flat roof
            for (dx0, dy0, dx1, dy1) in (
                (-28.0, 14.0, 24.0, 15.0),
                (-29.5, -22.5, -28.6, 14.5),
                (27.5, -18.5, 28.4, 21.0),
            ):
                mech.box(dx0, dy0, Z_FLAT_U - 0.65, dx1, dy1, Z_FLAT_U - 0.10, 'galv')
    # attic storey: knee wall and sloped ceiling under the tile band
    at = B('WTHR2_Attic_Ceiling')
    sweep(at, RING_ROOF, [(-ROOF_IN - 0.10, Z_FLAT_U), (-KNEE_FLAT, Z_FLAT_U), (-KNEE, 16.2), (-KNEE, FFL[5] - 0.02)],
          'plaster', closed=True)
