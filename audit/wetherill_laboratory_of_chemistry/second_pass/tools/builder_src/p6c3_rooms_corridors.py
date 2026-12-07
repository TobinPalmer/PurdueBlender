

# ---------------------------------------------------------------------------------------------- room lists

W_RANGE = [(-16.985, -7.835), (-7.685, 2.665), (2.815, 5.73), (8.63, 11.665), (11.815, 20.865)]
E_RANGE = [(-17.675, -11.485), (-11.335, -5.155), (-5.005, 1.185), (1.335, 9.9), (12.8, 17.625)]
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
    ('A13', (29.675, -11.335, 35.703, 1.185), 'E', None),
    ('A14', (29.675, 1.335, 35.703, 19.675), 'E', None),
]


def rooms_of(n):
    R = []
    lob = n in (1, 2)
    if n < 5:
        cuts = S_CUTS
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
            R.append(Room(n, 'S%d_%d' % (n, i), (x0, y0, x1, -20.075), 'S', hood=hood))
        R.append(Room(n, 'SWL%d' % n, (-38.007, -20.075, -29.575, -17.135), 'W', islands=False, side_bench='u1'))
        R.append(Room(n, 'SEL%d' % n, (29.675, -20.075, 38.023, -17.825), 'E', islands=False, side_bench='u1'))
        R.append(Room(n, 'NEL%d' % n, (29.675, 17.775, 38.023, 19.675), 'E', islands=False, side_bench='u0'))
        for k, (a, b) in enumerate(W_RANGE):
            R.append(Room(n, 'W%d_%d' % (n, k), (-38.007, a, -29.575, b), 'W',
                          hood=(11.915, 19.5) if k == len(W_RANGE) - 1 else None))
        R.append(Room(n, 'NW%d' % n, (-38.007, 19.675, -24.855, 30.415), 'N', hood=(-29.475, -24.955), tv1=8.5))
        for k, (a, b) in enumerate(E_RANGE):
            R.append(Room(n, 'E%d_%d' % (n, k), (29.675, a, 38.023, b), 'E'))
        R.append(Room(n, 'NE%d' % n, (24.975, 19.675, 38.023, 30.415), 'N', hood=(25.075, 29.575)))
        for k, (a, b) in enumerate(N_RANGE):
            y1 = 30.415 if k in (0, len(N_RANGE) - 1) else 28.02
            win = True
            if n == 1 and k == 1:
                y1, win = 24.3, False                         # beside the loading dock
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
        R.append(Room(1, 'WS1', (-26.875, -2.925, -13.7, 5.675), 'S', win=False))
        R.append(Room(1, 'ES1', (12.65, -2.4, 26.375, 5.675), 'S', win=False))
        R.append(Room(1, 'PREP1', (9.95, -14.95, 12.5, 5.675), 'S', win=False, islands=False, side_bench='u0'))
    else:
        R.append(Room(n, 'WS%d' % n, (-26.875, -2.85, -13.7, 5.675), 'S'))
        R.append(Room(n, 'ES%d' % n, (14.7, -2.55, 26.375, 5.675), 'S', win=n >= 3))
        R.append(Room(n, 'LONG%d' % n, (9.95, -14.95, 14.55, 5.675), 'S', win=False))
        R.append(Room(n, 'SVC%d' % n, (14.55, -17.375, 26.375, -15.45), 'N', win=n >= 3, islands=False))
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
            fit_room(R, A)
            cnt[R.kind] = cnt.get(R.kind, 0) + 1
    store_racks(B('WTHR2_Lab_Fittings_F1'), FFL[1])
    l1, l2 = B('WTHR2_Lab_Lights_F1'), B('WTHR2_Lab_Lights_F2')
    troffers(Room(1, 'ST', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l1)
    troffers(Room(2, 'CM', (5.05, -30.585, 13.762, -20.075), 'S', kind='none'), l2)
    troffers(Room(1, 'C160', (-26.5, -17.0, -14.0, -3.3), 'S', win=False, kind='none'), l1, z=2.95)
    troffers(Room(1, 'C120', (15.0, -15.0, 26.0, -3.0), 'S', win=False, kind='none'), l1, z=3.15)
    log('lab rooms fitted:', cnt)


# ---------------------------------------------------------------------------------------------- corridors

CZ = {1: 1.95, 2: 5.85, 3: 9.85, 4: 13.5}
CORR_CEIL = [(-29.425, -19.925, 29.525, -17.525), (-29.425, -17.525, -27.025, 19.525),
             (26.525, -17.525, 29.525, 19.525), (-27.025, 17.775, 26.525, 19.525), (-27.025, 5.825, 26.525, 8.625)]
CORR_LIGHTS = [('y', -18.725, -29.0, 29.1), ('x', -28.225, -17.0, 19.1), ('x', 28.025, -17.0, 19.1),
               ('y', 18.65, -26.5, 26.0), ('y', 7.225, -26.5, 26.0)]       # (fixed axis, value, run from, to)


def build_ceilings_and_lights(B):
    for n in range(1, 6):
        lt = B('WTHR_CorridorLight_F%d' % n)
        if n < 5:
            cs = B('WTHR_CeilingSlab_%d' % n)
            for (x0, y0, x1, y1) in CORR_CEIL:
                cs.box(x0, y0, CZ[n], x1, y1, CZ[n] + 0.04, 'ceiling')
            z = CZ[n] - 0.005
        else:
            z = Z_FLAT_U - 0.01
        for (ax, c, a, b) in CORR_LIGHTS:
            k = max(1, int((b - a) / 2.4))
            for i in range(k + 1):
                m = a + (b - a) * i / k
                if ax == 'y':
                    x0, x1, y0, y1 = m - 0.6, m + 0.6, c - 0.075, c + 0.075
                else:
                    x0, x1, y0, y1 = c - 0.075, c + 0.075, m - 0.6, m + 0.6
                lt.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'strip_light', (0, 0, -1))
                lt.box(x0 - 0.02, y0 - 0.02, z + 0.001, x1 + 0.02, y1 + 0.02, z + 0.004, 'frame')
