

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
CORRIDORS = [(-29.5, -20.0, 29.6, -17.45), (-29.5, -17.45, -26.95, 19.6), (26.45, -17.45, 29.6, 19.6),
             (-26.95, 17.7, 26.45, 19.6), (-26.95, 5.75, 26.45, 8.7)]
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
TOP_STAIRS = ('S1', 'S2', 'S6')        # stairs that reach the attic storey (S3 stops at the 4th floor)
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
    """(axis, c, a, b, entries) for the corridor walls of floor n."""
    L = []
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
        # Mellon Library floor (p6b4; interior_layout.md:78-79): no corridor doors at x 0 / 9.394; the 301
        # entrance is a recess x -0.8..1.0 to a double door at y -22.8; 301A door (ESTIMATE); the S3_1 door
        # moves off the new x -20.2 partition
        ds = [(-21.6 if abs(u + 20.725) < 1e-6 else u) for u in dS] + [-4.5]
        L.append(('y', -20.0, -29.575, 29.675, sorted([D(u) for u in ds] + [(-0.725, 0.925, 0.0, 2.6, 'open')])))
        L.append(('x', -4.95, -30.585, -22.8, [D(-29.2)]))
        L.append(('y', -22.8, -14.175, 1.075, [D(0.1, 1.5)]))
        for x in (-14.1, -8.2, -0.8, 1.0):
            L.append(('x', x, -22.8, -20.075, []))
    else:
        L.append(('y', -20.0, -29.575, 29.675, [D(u) for u in sorted(dS + [0.0, 9.394])]))
    if n == 1:
        # 1st-floor lecture rooms (r02, p6b3; interior_layout.md:68-72, deviations.md B7): WTHR 172 rear-corner,
        # rear-west double, front-west and prep doors; 160 rear-NW and prep doors; 104 rear, mid-east double,
        # front-east and prep doors; 120 east door. The strip y -17.45..-15.6 east of the lift joins 1H02.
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
        if n == 2:      # 281 | 277 with its door at y -22.6..-21.6 (RESEARCH ANSWER 12c, RR11d grid reading)
            L.append(('x', -21.1, -27.81, -20.075, [D(-22.1)]))
            # 281 north alcove and the enclosed 285 remnant (RESEARCH ANSWER 12f): partition at x -13.3 to a
            # square column at y -22.5 (p6b2), room x -8.0..lobby wall, y -22.6..corridor, south door at x -6.0
            L.append(('x', -13.3, -22.3, -20.075, []))
            L.append(('x', -8.0, -22.6, -20.075, []))
            L.append(('y', -22.6, -8.075, -5.05, [D(-6.0)]))
    L.append(('y', -17.45, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', -17.45, 10.025, 12.5, [(10.76, 11.76, 0.0, 2.15, 'elev')]))
    L.append(('x', -29.5, -20.075, 19.675, [D(u) for u in (-18.95, -12.41, -2.51, 4.285, 7.18, 10.135, 15.67)]))
    if n == 1:      # r02 C6: the 1H02 corridor runs on east to the breezeway double door (vestibule 5.825..9.075)
        L.append(('x', 29.6, -20.075, 19.675, sorted([D(u) for u in (-18.95, -14.58, -8.245, -1.91, 3.3, 10.7,
                                                                       13.75, 16.5)] + [(5.825, 9.075, 0.0, 2.5, 'open')])))
        L.append(('y', 5.75, 29.675, 38.023, [D(31.4)]))          # 114 (north end) | vestibule
        L.append(('y', 9.15, 29.675, 38.023, [D(31.4)]))          # vestibule | 116B
    else:
        L.append(('x', 29.6, -20.075, 19.675, [D(u) for u in (-18.95, -14.58, -8.245, -1.91, 5.63, 11.35, 15.2)]))
    L.append(('x', -26.95, 8.7, 17.7, [D(13.2)]))
    L.append(('x', 26.45, 8.7, 17.7, [D(13.2)]))
    inner = (-23.575, -16.875, -9.275, -3.7, -0.1, 4.5, 10.1, 16.7, 23.225)
    L.append(('y', 17.7, -26.95, 26.45, [D(u) for u in inner]))
    L.append(('y', 19.6, -29.575, 29.675, [D(u) for u in (-27.2, -21.35, -14.28, -7.65, -1.65, 4.35, 8.85, 11.85,
                                                              15.67, 21.45, 27.3)]))
    L.append(('y', 5.75, -26.95, -13.55, [D(-14.9)] if n == 1 else [D(-20.25)]))
    L.append(('y', 5.75, -13.55, -9.95, [D(-11.75)]))
    L.append(('y', 5.75, 9.95, 26.45, [D(12.3), D(20.5)]))
    L.append(('y', 8.7, -26.95, 26.45, [D(u) for u in inner]))
    return L


def suite_lines(n):
    """(axis, c, a, b) cross partitions of floor n (5th floor handled by attic_partition)."""
    L = []
    for x in s_cuts(n)[1:-1]:
        if n in (1, 2) and abs(abs(x) - 4.95) < 1e-6:
            continue                      # lobby walls are built with the lobby
        if n == 2 and abs(x + 21.1) < 1e-6:
            continue                      # 281 | 277 is built in corridor_lines with its door
        if n == 3 and abs(x + 4.95) < 1e-6:
            continue                      # 301 | 301D is built in corridor_lines with its door
        if n == 2 and abs(x + 13.837) < 1e-6:
            continue                      # room 281 runs on west past this line (Commons photo 3)
        y0 = -30.585 if abs(x) < 13.8 else -27.81
        L.append(('x', x, y0, -20.075))
    for y in W_CUTS:
        if y in (5.83, 8.53):
            continue
        L.append(('y', y, -38.007, -29.575))
    for y in (E_CUTS_F1 if n == 1 else E_CUTS):
        L.append(('y', y, 29.675, 38.023))
    for x in N_CUTS:
        if x in (7.35, 10.35):
            continue
        y1 = 28.02 if -17.95 < x < 18.0 else 30.415
        if n == 1 and DOCK[0] < x < DOCK[2]:
            y1 = 24.3                     # stops at the back wall of the loading bay
        L.append(('x', x, 19.675, y1))
    for x in I_CUTS[1:-1]:
        if x not in (-5.0, -2.4):
            L.append(('x', x, 8.775, 17.625))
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
    """5th floor: (axis, c, corridor-side u, wall-line u, sgn)."""
    L = []
    for x in (-23.895, -4.95, 4.95, 21.565):
        L.append(('x', x, -20.075, wall_line_y_south(x), 1))
    for y in (-7.76, 11.74):
        L.append(('y', y, -29.575, -38.457, 1))
    for y in (-11.41, 0.665):
        L.append(('y', y, 29.675, 38.473, -1))
    for x in (-24.78, -4.65, 13.35, 24.9):
        L.append(('x', x, 19.675, wall_line_y_north(x), -1))
    return L


def core_lines(n=1):
    """Stair and lift shaft walls (axis, c, a, b) of floor n (S6 on the 5th floor is built separately)."""
    L = [('x', -5.0, 8.775, 17.625), ('x', -2.4, 8.775, 17.625), ('y', 10.425, -5.0, -2.4),         # S1
         ('y', -11.5, -13.55, -9.95),                                                             # S2
         ('x', 10.025, -17.45, -15.05), ('x', 12.5, -17.45, -15.05), ('y', -15.05, 10.025, 12.5)]  # lift
    if n < 5:
        L += [('y', 5.83, -38.007, -29.575), ('y', 8.53, -38.007, -29.575),                       # S3
              ('x', 7.35, 19.675, 28.02), ('x', 10.35, 19.675, 28.02), ('y', 25.6, 7.35, 10.35),  # S6
              ('y', -20.175, 29.675, 36.4), ('x', 36.5, -20.275, -17.825),                         # S7
              ('y', -20.175, -38.007, -29.575)]                                                    # S8
    return L


def slab_holes(n):
    if n == 1:
        return [HALL_X, DOCK]
    H = [(c[1] - TW, c[2] - TW, c[3] + TW, c[4] + TW) for c in COURTS]
    H += [HOLE_OVR.get(s[0], s[1]) for s in STAIRS if n < 5 or s[0] in TOP_STAIRS] + [ELEV]
    if n == 2:
        H.append(LOBBY)
    return H


def floor_mat(x, y):
    for r in CORRIDORS:
        if in_rect(x, y, r):
            return 'terrazzo'
    if in_rect(x, y, (-4.95, -30.6, 4.95, -20.0)):
        return 'terrazzo'
    return 'vinyl'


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
    ex = [r[0] for r in CORRIDORS] + [r[2] for r in CORRIDORS] + [-4.95, 4.95]
    ey = [r[1] for r in CORRIDORS] + [r[3] for r in CORRIDORS]
    for n in range(1, 6):
        acc = B('WTHR_InteriorFloor_%d' % n)
        z0, z1 = (ZB, FFL[1]) if n == 1 else (CEIL[n - 1], FFL[n])
        slab_cells(acc, INNER, slab_holes(n), z0, z1, None, 'ceiling' if n > 1 else None, None, ex, ey,
                   top_fn=floor_mat, sides=False)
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
            if n == 1 and axis == 'x' and abs(c - 36.5) < 0.01:
                # 1S02 grade exit (wthr_floorplan_1.jpg; research README.md:200-201): the glazed east door (p3b
                # east_door, y -18.85) opens into a vestibule closed by this wall, with a door through to the
                # stair, and by a short wall to the SE room. Simplification (deviations.md A13): the real stair
                # has its landing at grade at this end; the model's S7 mid-landing sits over it instead.
                thin_wall(cw, axis, c, a, b, z0, CEIL[n], FFL[n], [D(-18.85)], mat='plaster', t=0.2, leaf=cw)
                thin_wall(cw, 'y', -20.175, 36.6, 38.023, z0, CEIL[n], FFL[n], mat='plaster', t=0.2)
                continue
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
            thin_wall(cp, axis, c, a, b, z0, z1, FFL[n], ents, leaf=cp, glass=glass)
        if n < 5:
            for (axis, c, a, b) in suite_lines(n):
                thin_wall(sp, axis, c, a, b, z0, z1, FFL[n])
        else:
            for (axis, c, uc, uw, sgn) in attic_lines():
                attic_partition(sp, axis, c, uc, uw, z0, sgn)
    # attic storey: knee wall and sloped ceiling under the tile band
    at = B('WTHR2_Attic_Ceiling')
    sweep(at, RING_ROOF, [(-ROOF_IN - 0.10, Z_FLAT_U), (-KNEE_FLAT, Z_FLAT_U), (-KNEE, 16.2), (-KNEE, FFL[5] - 0.02)],
          'plaster', closed=True)
