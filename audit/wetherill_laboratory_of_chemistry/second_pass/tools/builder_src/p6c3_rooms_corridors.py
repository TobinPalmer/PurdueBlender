

# ---------------------------------------------------------------------------------------------- room lists

W_RANGE = [(-16.985, -7.835), (-7.685, 3.405), (3.555, 5.73), (8.63, 11.665), (11.815, 20.025)]
E_RANGE = [(-17.675, -11.485), (-11.335, -5.155), (-5.005, 0.59), (0.74, 9.925), (10.075, 17.625)]
# 1st floor (r02 C6, wthr_floorplan_1.jpg): 114 north end, the 1H02 breezeway vestibule (p6a corridor_lines), then
# the 116B / 116D / 116F offices of the 116-117 Resource Room suite behind the breezeway windows
E_RANGE_F1 = [(-17.675, -11.485), (-11.335, -5.155), (-5.005, 0.59), (0.74, 5.675)]
E_OFFICES_F1 = [(9.225, 12.125), (12.275, 15.225), (15.375, 17.625)]
N_RANGE = [(-24.705, -17.989), (-17.839, -10.725), (-10.575, -4.725), (-4.575, 1.275), (1.425, 7.25),
           (10.45, 13.275), (13.425, 17.922), (18.072, 24.825)]
I_BAND = [(-26.875, -20.275), (-20.125, -13.625), (-13.475, -5.1), (-2.3, 2.125), (2.275, 6.725),
          (6.875, 13.325), (13.475, 19.925), (20.075, 26.375)]
ATTIC = [  # key, rect, front, hood limits (5th floor under the tile band; knee wall = front)
    ('A1', (-35.687, -25.49, -23.97, -20.075), 'S', (-29.475, -24.07)),
    ('A1L', (-35.687, -20.075, -29.575, -7.835), 'W', None),
    ('A2', (-23.82, -25.49, -5.025, -20.075), 'S', None),
    ('A3', (-4.875, -28.265, 4.875, -20.075), 'S', None),
    ('A4', (5.025, -25.49, 21.49, -20.075), 'S', None),
    ('A5', (21.64, -25.49, 35.703, -20.075), 'S', (21.74, 29.575)),
    ('A5L', (29.675, -20.075, 35.703, -11.485), 'E', None),
    ('A6', (-35.687, -7.685, -29.575, 11.665), 'W', None),
    ('A7', (-35.687, 11.815, -29.575, 19.675), 'W', None),
    ('A8', (-35.687, 19.675, -24.855, 28.095), 'N', (-29.475, -24.955)),
    ('A9', (-24.705, 19.675, -4.725, 25.7), 'N', None),
    ('A10a', (-4.575, 19.675, 7.25, 25.7), 'N', None),
    ('A10b', (10.45, 19.675, 13.275, 25.7), 'N', None),
    ('A11', (13.425, 19.675, 24.825, 25.7), 'N', None),
    ('A12', (24.975, 19.675, 35.703, 28.095), 'N', (25.075, 29.575)),
    ('A13', (29.675, -11.335, 35.703, 0.59), 'E', None),
    ('A14', (29.675, 0.74, 35.703, 19.675), 'E', None),
]


def rooms_of(n):
    R = []
    lob = n in (1, 2)
    if n < 5:
        cuts = s_cuts(n)
        last = len(cuts) - 2
        for i in range(last + 1):
            a, b = cuts[i], cuts[i + 1]
            if lob and (abs(a + 4.95) < 1e-6 or abs(a - 4.95) < 1e-6):
                continue                                  # lobby; store (1st) / Leighty Commons (2nd)
            ia = 0.1 if (lob and abs(abs(a) - 4.95) < 1e-6) else 0.075
            ib = 0.1 if (lob and abs(abs(b) - 4.95) < 1e-6) else 0.075
            x0 = a if i == 0 else a + ia
            x1 = b if i == last else b - ib
            y0 = -30.585 if abs((a + b) / 2.0) < 13.837 else -27.81
            hood = (-29.475, x1 - 0.1) if i == 0 else ((x0 + 0.1, 29.575) if i == last else None)
            # 277 "Brown Archive" (wthr_floorplan_2.jpg label) is fitted as an office, not a lab
            kind = 'office' if (n == 2 and i == 1) else None
            R.append(Room(n, 'S%d_%d' % (n, i), (x0, y0, x1, -20.075), 'S', hood=hood, kind=kind))
        # the SW corner of the west range holds stair S8 (interior_layout.md:85); no SWL lab room any more (r02)
        # the SE end of the south range holds stair S7 (2006 plan); no lab room there any more
        R.append(Room(n, 'NEL%d' % n, (29.675, 17.775, 38.023, 19.675), 'E', islands=False, side_bench='u0'))
        for k, (a, b) in enumerate(W_RANGE):
            R.append(Room(n, 'W%d_%d' % (n, k), (-38.007, a, -29.575, b), 'W',
                          hood=(11.915, 19.5) if k == len(W_RANGE) - 1 else None))
        R.append(Room(n, 'NW%d' % n, (-38.007, 19.675, -24.855, 30.415), 'N', hood=(-29.475, -24.955), tv1=8.5))
        for k, (a, b) in enumerate(E_RANGE_F1 if n == 1 else E_RANGE):
            R.append(Room(n, 'E%d_%d' % (n, k), (29.675, a, 38.023, b), 'E'))
        if n == 1:
            for k, (a, b) in enumerate(E_OFFICES_F1):
                R.append(Room(1, 'E116_%d' % k, (29.675, a, 38.023, b), 'E', kind='office'))
        R.append(Room(n, 'NE%d' % n, (24.975, 19.675, 38.023, 30.415), 'N', hood=(25.075, 29.575)))
        for k, (a, b) in enumerate(N_RANGE):
            y1 = 30.415 if k in (0, len(N_RANGE) - 1) else 28.02
            win = True
            if n == 1 and k in (5, 6):
                y1, win = 24.25, False                        # south of the loading bay (DOCK)
            R.append(Room(n, 'N%d_%d' % (n, k), (a, 19.675, b, y1), 'N', win=win))
    else:
        for (key, rect, front, hood) in ATTIC:
            R.append(Room(5, key, rect, front, win=False, hood=hood, islands=False, attic=True))
    for k, (a, b) in enumerate(I_BAND):
        if n == 5 and k == 6:
            R.append(Room(n, 'I5_6', (a, 8.775, b, 17.625), 'S', win=False, v0=1.6, islands=False,
                          avoid=((14.7, 12.0, 16.5, 16.0),)))
        else:
            R.append(Room(n, 'I%d_%d' % (n, k), (a, 8.775, b, 17.625), 'S', win=False, v0=1.6))
    if n == 1:
        # interior_layout.md:68-72: 121 Demo Prep is L-shaped (121A north leg + 121B south leg), shafts 199
        # (SH1) south of it, 162 prep east of 160. Lecture rooms 172/160/104/120 are built in p6b3.
        R.append(Room(1, 'P121A', (9.95, -2.4, 19.325, 5.675), 'S', win=False))
        R.append(Room(1, 'P121B', (9.95, -8.325, 14.55, -2.4), 'N', win=False, islands=False, side_bench='u0'))
        R.append(Room(1, 'SH1', (9.95, -14.95, 14.55, -8.475), 'S', win=False, kind='none'))
        R.append(Room(1, 'R162', (-16.175, -2.925, -9.95, 5.675), 'S', win=False))
    else:
        R.append(Room(n, 'WS%d' % n, (-26.875, -2.85, -13.7, 5.675), 'S'))
        R.append(Room(n, 'ES%d' % n, (14.7, -2.55, 26.375, 5.675), 'S', win=n >= 3))
        R.append(Room(n, 'LONG%d' % n, (9.95, -14.95, 14.55, 5.675), 'S', win=False))
        R.append(Room(n, 'SVC%d' % n, (14.55, -17.375, 26.375, -15.45), 'N', win=n >= 3, islands=False))
    if n == 1:      # 162B prep behind 172 (front-east door), north end closed by the 172 | 160 line
        R.append(Room(1, 'NAR1', (-13.55, -11.4, -9.95, -3.075), 'S', win=False, hood=(-12.5, -10.05)))
    else:
        R.append(Room(n, 'NAR%d' % n, (-13.55, -11.4, -9.95, 5.675), 'S', win=False))
    return R


def lab_accs(B, n):
    p = 'WTHR2_' if n == 2 else 'WTHR_'
    cab = B(p + 'LabBaseCabinet_F%d' % n)
    top = B(p + 'LabBenchTop_F%d' % n)
    H = tuple(B(p + 'FumeHood%s_F%d' % (s, n)) for s in ('Body', 'Sash', 'Sill', 'Mullion'))
    return cab, top, H, B('WTHR2_Lab_Fittings_F%d' % n), B('WTHR2_Lab_Lights_F%d' % n)


def build_labs(B):
    cnt = {}
    for n in range(1, 6):
        A = lab_accs(B, n)
        for R in rooms_of(n):
            if n == 2 and R.key in COMMONS_ROOMS:
                cnt['lounge'] = cnt.get('lounge', 0) + 1
                continue                      # room 281 lounge (Commons photos 1 and 3): build_commons_west
            if n == 3 and R.key in LIBRARY_ROOMS:
                cnt['library'] = cnt.get('library', 0) + 1
                continue                      # Mellon Library 301 / 301D: build_mellon_library (p6b4)
            fit_room(R, A)
            cnt[R.kind] = cnt.get(R.kind, 0) + 1
    store_racks(B('WTHR2_Lab_Fittings_F1'), FFL[1])
    l1, l2 = B('WTHR2_Lab_Lights_F1'), B('WTHR2_Lab_Lights_F2')
    troffers(Room(1, 'ST', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l1)
    troffers(Room(2, 'CM', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l2)
    troffers(Room(1, 'C172', (-26.5, -17.0, -14.0, -3.3), 'S', win=False, kind='none'), l1, z=2.95)
    troffers(Room(1, 'C104', (15.0, -15.0, 26.0, -3.0), 'S', win=False, kind='none'), l1, z=3.15)
    troffers(Room(1, 'C160', (-26.875, -2.925, -16.325, 5.675), 'S', win=False, kind='none'), l1)
    troffers(Room(1, 'C120', (19.475, -2.4, 26.375, 5.675), 'S', win=False, kind='none'), l1)
    log('lab rooms fitted:', cnt)


# ---------------------------------------------------------------------------------------------- corridors

CZ = {1: 1.95, 2: 5.85, 3: 9.85, 4: 13.5}
CORR_CEIL = [(-29.425, -19.925, 29.525, -17.525), (-29.425, -17.525, -27.025, 19.525),
             (26.525, -17.525, 29.525, 19.525), (-27.025, 17.775, 26.525, 19.525), (-27.025, 5.825, 26.525, 8.625)]
CORR_LIGHTS = [('y', -18.725, -28.7, 28.8), ('x', -28.225, -17.0, 18.8), ('x', 28.025, -17.0, 18.8),
               ('y', 18.65, -26.5, 26.0), ('y', 7.225, -26.5, 26.0)]       # (fixed axis, value, run from, to)
# strips stay 0.1 m clear of the corridor end walls (the old runs poked 0.045 m through x +-29.5 / y 19.6)
STAIR_LIGHTS = [(30.5, -19.025, 31.7, -18.875)]            # S7 floor landings (ceiling = slab underside)


def build_ceilings_and_lights(B):
    for n in range(1, 6):
        lt = B('WTHR_CorridorLight_F%d' % n)
        if n < 5:
            cs = B('WTHR_CeilingSlab_%d' % n)
            for (x0, y0, x1, y1) in CORR_CEIL + ([(29.675, 5.825, 38.0, 9.075)] if n == 1 else []):
                cs.box(x0, y0, CZ[n], x1, y1, CZ[n] + 0.04, 'ceiling')
            z = CZ[n] - 0.005
        else:
            z = Z_FLAT_U - 0.01
        for (ax, c, a, b) in CORR_LIGHTS + ([('y', 7.45, 30.4, 37.3)] if n == 1 else []):
            k = max(1, int((b - a) / 2.4))
            for i in range(k + 1):
                m = a + (b - a) * i / k
                if ax == 'y':
                    x0, x1, y0, y1 = m - 0.6, m + 0.6, c - 0.075, c + 0.075
                else:
                    x0, x1, y0, y1 = c - 0.075, c + 0.075, m - 0.6, m + 0.6
                lt.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'strip_light', (0, 0, -1))
                lt.box(x0 - 0.02, y0 - 0.02, z + 0.001, x1 + 0.02, y1 + 0.02, z + 0.004, 'frame')
        if n < 5:
            zs = CEIL[n] - 0.005
            for (x0, y0, x1, y1) in STAIR_LIGHTS:
                lt.poly([(x0, y0, zs), (x1, y0, zs), (x1, y1, zs), (x0, y1, zs)], 'strip_light', (0, 0, -1))
                lt.box(x0 - 0.02, y0 - 0.02, zs + 0.001, x1 + 0.02, y1 + 0.02, zs + 0.004, 'frame')



# ---------------------------------------------------------------------------------------------- corridor trim

MATDEF['base_dark'] = lambda n: mat_plain(n, (0.07, 0.07, 0.075), 0.55)
MATDEF['cork'] = lambda n: mat_plain(n, (0.50, 0.36, 0.22), 0.95, noise=0.15)
MATDEF['notice'] = lambda n: mat_plain(n, (0.86, 0.85, 0.80), 0.8, noise=0.05)

# corridor-facing side of each corridor wall line (axis, c) -> sign of the face normal
CORR_SIDE = {('y', 19.6): -1, ('y', 17.7): 1, ('y', -20.0): 1, ('y', -17.45): -1, ('x', -29.5): 1,
             ('x', -26.95): -1, ('x', 26.45): 1, ('x', 29.6): -1, ('y', 5.75): 1, ('y', 8.7): -1}


def build_corridor_trim(B):
    """Dark vinyl base on both faces of the corridor walls, painted steel door frames, and cork notice
    boards with pinned sheets between the doors on the corridor side (ESTIMATE: typical finish)."""
    nb = 0
    for n in range(1, 6):
        acc = B('WTHR2_Corridor_Trim_F%d' % n)
        zf = FFL[n]
        for (axis, c, a, b, entries) in corridor_lines(n):
            ents = [e for e in entries if a + 0.1 < e[0] and e[1] < b - 0.1]
            gaps = [(e[0], e[1]) for e in ents if e[2] <= 0.15]
            doors = [(e[0], e[1]) for e in ents if e[4] == 'door']
            for s in (-1, 1):
                f = Face(axis, c + s * PT / 2.0, s)
                for (u0, u1) in free_iv(a, b, gaps):
                    if u1 - u0 > 0.05:
                        f.box(acc, u0, u1, 0.0, 0.012, zf, zf + 0.10, 'base_dark')
                for (u0, u1) in doors:
                    f.box(acc, u0 - 0.06, u0, 0.0, 0.025, zf, zf + DOOR_H + 0.06, 'frame')
                    f.box(acc, u1, u1 + 0.06, 0.0, 0.025, zf, zf + DOOR_H + 0.06, 'frame')
                    f.box(acc, u0 - 0.06, u1 + 0.06, 0.0, 0.025, zf + DOOR_H, zf + DOOR_H + 0.06, 'frame')
            s = CORR_SIDE.get((axis, round(c, 2)))
            if s is None:
                continue
            f = Face(axis, c + s * PT / 2.0, s)
            blocks = [(e[0] - 0.35, e[1] + 0.35) for e in ents]
            for (u0, u1) in free_iv(a + 0.6, b - 0.6, blocks):
                if u1 - u0 < 2.0:
                    continue
                um = (u0 + u1) / 2.0
                w = 1.2 if u1 - u0 > 3.0 else 0.9
                f.box(acc, um - w / 2 - 0.03, um + w / 2 + 0.03, 0.0, 0.02, zf + 1.07, zf + 1.93, 'oak')
                f.box(acc, um - w / 2, um + w / 2, 0.0, 0.026, zf + 1.10, zf + 1.90, 'cork')
                h = _h('nb', n, axis, round(c, 2), round(um, 1))
                for j in range(3 + h % 3):
                    pu = um - w / 2 + 0.12 + ((h // 7 + j * 37) % 90) / 100.0 * (w - 0.36)
                    pz = zf + 1.18 + ((h // 3 + j * 53) % 50) / 100.0
                    f.box(acc, pu, pu + 0.21, 0.026, 0.03, pz, pz + 0.28, 'notice')
                nb += 1
    log('corridor notice boards:', nb)
