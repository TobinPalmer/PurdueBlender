# ============================================================================================== p6b3
# WTHR 172 / 160 / 104 and classroom 120: 1st-floor rooms under and between the light courts (r02).
# Evidence: interior_layout.md:68-72 (positions, fronts, rows, station counts, doors) and :116 with
# sources/jwmcq_wthr104_wthr320_sheet.jpg (WTHR 104: dark grey carpeted tiers, tan theatre seats with
# brown arms, wall handrails along the side aisles, rear doors at floor level with a short stair up to
# the top tier, oak demo bench with orange end panels and a black top, wide chalkboard, wood upper wall
# band and sage acoustic panels). ESTIMATES (deviations.md B7): row pitch and rise (rows start at FFL1:
# no geometry below grade, brief 1.5), aisle widths, door pockets, the furring that brings the walls
# out to the court walls above, 172 / 160 / 120 finishes.

MATDEF['carpet_grey'] = lambda n: mat_plain(n, (0.16, 0.16, 0.17), 0.95, noise=0.08)
MATDEF['seat_tan'] = lambda n: mat_plain(n, (0.55, 0.42, 0.27), 0.8, noise=0.05)
MATDEF['seat_arm'] = lambda n: mat_plain(n, (0.22, 0.11, 0.08), 0.5)
MATDEF['bench_orange'] = lambda n: mat_plain(n, (0.80, 0.33, 0.05), 0.45)
MATDEF['acoustic_sage'] = lambda n: mat_plain(n, (0.42, 0.46, 0.40), 0.9, noise=0.04)

LR_Z1 = 2.25                      # slab underside = foot of the W / E court walls (p5 COURT_WALL_Z0)
LR_RAIL_DROP = 0.39               # guard rail beside a door pocket where the floor next to it is >= 0.4 m higher


def lr_dedupe(vals):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > 1e-4:
            out.append(v)
    return out


class LRFrame:
    """Raked room: u runs along the front wall, d from the front wall (line c) into the room.
    pockets: (u0, u1, d0, d1, step axis 'u'|'d', +1 if the door is on the low side, top z, steps,
    landing at FFL1, seat margin) = a door at floor level and a short stair up to the tiers."""

    def __init__(self, front, c, u0, u1, dfront, dback, pitch, nrow, rise, runs, sp, maxp):
        self.ax = 'y' if front == 'N' else 'x'
        self.c, self.u0, self.u1, self.dfront, self.dback = c, u0, u1, dfront, dback
        self.pitch, self.nrow, self.rise, self.runs, self.sp, self.maxp = pitch, nrow, rise, runs, sp, maxp
        self.zf = FFL[1]
        self.pockets = []

    def xy(self, u, d):
        return (u, self.c - d) if self.ax == 'y' else (self.c - d, u)

    def box(self, acc, u0, u1, d0, d1, z0, z1, mat):
        xa, ya = self.xy(u0, d0)
        xb, yb = self.xy(u1, d1)
        acc.box(xa, ya, z0, xb, yb, z1, mat)

    def beam(self, acc, a, b, w, h, mat):
        """a, b = (u, d, z)."""
        acc.beam(self.xy(a[0], a[1]) + (a[2],), self.xy(b[0], b[1]) + (b[2],), w, h, mat)

    def row_d(self, k):
        return self.dfront + self.pitch * k

    def row_z(self, k):
        return self.zf + self.rise * k

    def rake_z(self, d):
        if d < self.dfront:
            return self.zf
        return self.row_z(min(self.nrow - 1, int((d - self.dfront) / self.pitch + 1e-9)))

    def steps(self, p):
        """Riser positions of pocket p along its step axis, from the door side."""
        lo, hi = (p[0], p[1]) if p[4] == 'u' else (p[2], p[3])
        tr = (hi - lo - p[8]) / p[7]
        if p[5] > 0:
            return [lo + p[8] + j * tr for j in range(p[7])]
        return [hi - p[8] - j * tr for j in range(p[7])]

    def level(self, u, d):
        for p in self.pockets:
            if p[0] <= u <= p[1] and p[2] <= d <= p[3]:
                t = u if p[4] == 'u' else d
                i = sum(1 for cv in self.steps(p) if (t > cv if p[5] > 0 else t < cv))
                return self.zf + i * (p[6] - self.zf) / p[7]
        return self.rake_z(d)

    def breaks(self):
        us, ds = {self.u0, self.u1}, {0.0, self.dback, self.dfront}
        ds.update(self.row_d(k) for k in range(1, self.nrow))
        for p in self.pockets:
            us.update(p[0:2])
            ds.update(p[2:4])
            (us if p[4] == 'u' else ds).update(self.steps(p))
        return lr_dedupe(us), lr_dedupe(ds)


def lr_tiers(acc, F):
    """Carpeted tiers and pocket stairs: a height field of boxes standing on the 1st floor."""
    F.box(acc, F.u0, F.u1, 0.0, F.dback, F.zf, F.zf + 0.004, 'carpet_grey')
    us, ds = F.breaks()
    for d0, d1 in zip(ds, ds[1:]):
        dm, run = (d0 + d1) / 2.0, None
        for u0, u1 in zip(us, us[1:]):
            z = F.level((u0 + u1) / 2.0, dm)
            if run is not None and abs(run[1] - z) < 1e-6:
                continue
            if run is not None and run[1] > F.zf + 0.01:
                F.box(acc, run[0], u0, d0, d1, F.zf, run[1], 'carpet_grey')
            run = (u0, z)
        if run[1] > F.zf + 0.01:
            F.box(acc, run[0], us[-1], d0, d1, F.zf, run[1], 'carpet_grey')


def lr_post(acc, F, u, d, z0, z1):
    F.box(acc, u - 0.02, u + 0.02, d - 0.02, d + 0.02, z0, z1, 'steel')


def lr_pocket_rails(acc, F):
    """Guard rails along the sides of each door pocket where the floor beside it stands higher."""
    us, ds = F.breaks()
    for p in F.pockets:
        if p[4] == 'u':
            edges, ts = (('d', p[2], -1), ('d', p[3], 1)), [t for t in us if p[0] - 1e-6 <= t <= p[1] + 1e-6]
        else:
            edges, ts = (('u', p[0], -1), ('u', p[1], 1)), [t for t in ds if p[2] - 1e-6 <= t <= p[3] + 1e-6]
        for (kind, val, s) in edges:
            walls = (F.u0, F.u1) if kind == 'u' else (0.0, F.dback)
            if min(abs(val - w) for w in walls) < 1e-6:
                continue                                  # this side of the pocket is a wall
            segs = []
            for t0, t1 in zip(ts, ts[1:]):
                tm = (t0 + t1) / 2.0
                if kind == 'd':
                    zi, zo = F.level(tm, val - 0.01 * s), F.level(tm, val + 0.01 * s)
                else:
                    zi, zo = F.level(val - 0.01 * s, tm), F.level(val + 0.01 * s, tm)
                if zo - zi < LR_RAIL_DROP:
                    continue
                if segs and abs(segs[-1][1] - t0) < 1e-6 and abs(segs[-1][2] - zo) < 1e-6:
                    segs[-1][1] = t1
                else:
                    segs.append([t0, t1, zo])
            o = val + 0.05 * s
            for (t0, t1, zo) in segs:
                if kind == 'd':
                    F.beam(acc, (t0, o, zo + 0.9), (t1, o, zo + 0.9), 0.05, 0.05, 'steel')
                    for t in (t0 + 0.03, t1 - 0.03):
                        lr_post(acc, F, t, o, zo, zo + 0.9)
                else:
                    F.beam(acc, (o, t0, zo + 0.9), (o, t1, zo + 0.9), 0.05, 0.05, 'steel')
                    for t in (t0 + 0.03, t1 - 0.03):
                        lr_post(acc, F, o, t, zo, zo + 0.9)


def lr_wall_rail(acc, F, uw, s, k0, k1):
    """Handrail on brackets along a side-aisle wall over rows k0..k1 (104 photos jw_purdue_1_3 / 1_7)."""
    pts = [(uw + 0.07 * s, F.row_d(k) + F.pitch / 2.0, F.row_z(k) + 0.9) for k in range(k0, k1 + 1)]
    for a, b in zip(pts, pts[1:]):
        F.beam(acc, a, b, 0.045, 0.045, 'steel')
    for (u, d, z) in pts:
        F.box(acc, min(uw, u), max(uw, u), d - 0.02, d + 0.02, z - 0.05, z - 0.02, 'steel')


def lr_seats(acc, F):
    """Theatre seats per row and run (centred, at most maxp[k]); returns the seat count."""
    cnt, hw = 0, min(0.23, F.sp / 2.0 - 0.035)
    for k in range(F.nrow):
        z, vb = F.row_z(k), F.row_d(k) + F.pitch
        dm = vb - F.pitch / 2.0
        blocks = [(p[0] - p[9], p[1] + p[9]) for p in F.pockets if p[2] <= dm <= p[3]]
        for (ra, rb) in F.runs:
            for (a, b) in free_iv(ra, rb, blocks):
                m = min(F.maxp[k], int((b - a) / F.sp + 1e-6))
                if m < 1:
                    continue
                u0 = (a + b) / 2.0 - m * F.sp / 2.0
                for j in range(m):
                    uc = u0 + F.sp * (j + 0.5)
                    # Contoured upholstered lecture theatre seat with sculpted lumbar back, wood shell & dark rail
                    F.box(acc, uc - hw, uc + hw, vb - 0.58, vb - 0.18, z + 0.40, z + 0.48, 'seat_tan')
                    F.box(acc, uc - hw + 0.01, uc + hw - 0.01, vb - 0.21, vb - 0.12, z + 0.46, z + 0.72, 'seat_tan')
                    F.box(acc, uc - hw + 0.015, uc + hw - 0.015, vb - 0.17, vb - 0.09, z + 0.72, z + 0.96, 'seat_tan')
                    F.box(acc, uc - hw, uc + hw, vb - 0.12, vb - 0.075, z + 0.44, z + 0.98, 'seat_arm')  # wood shell back
                    F.box(acc, uc - hw, uc + hw, vb - 0.18, vb - 0.075, z + 0.96, z + 0.99, 'oak')       # top trim rail
                    F.box(acc, uc - hw + 0.02, uc + hw - 0.02, vb - 0.54, vb - 0.22, z + 0.36, z + 0.40, 'seat_arm')
                for j in range(m + 1):
                    ue = u0 + F.sp * j
                    if j in (0, m):                       # aisle-end standard
                        F.box(acc, ue - 0.03, ue + 0.03, vb - 0.62, vb - 0.10, z, z + 0.68, 'seat_arm')
                    else:                                 # shared armrest on a narrow standard
                        F.box(acc, ue - 0.025, ue + 0.025, vb - 0.58, vb - 0.12, z + 0.62, z + 0.67, 'seat_arm')
                        F.box(acc, ue - 0.025, ue + 0.025, vb - 0.30, vb - 0.18, z, z + 0.62, 'seat_arm')
                cnt += m
    return cnt


def lr_furring(acc, x0, y0, x1, y1, face, gaps):
    """Plaster furring from FFL1 up to the court wall foot, flush with the court face; face = (axis,
    value, sign into the room). Door gaps get a lintel and a frame casing on the room side."""
    zf = FFL[1]
    ax, fv, s = face
    along_x = ax == 'y'

    def seg(a, b, z0, z1, mat, d0, d1):
        if along_x:
            acc.box(a, d0, z0, b, d1, z1, mat)
        else:
            acc.box(d0, a, z0, d1, b, z1, mat)

    lo, hi = (x0, x1) if along_x else (y0, y1)
    t0, t1 = (y0, y1) if along_x else (x0, x1)
    for (a, b) in free_iv(lo, hi, gaps):
        seg(a, b, zf, LR_Z1, 'plaster', t0, t1)
    for (g0, g1) in gaps:
        seg(g0, g1, zf + DOOR_H, LR_Z1, 'plaster', t0, t1)
        for (a, b, z0, z1) in ((g0 - 0.06, g0, zf, zf + DOOR_H + 0.06), (g1, g1 + 0.06, zf, zf + DOOR_H + 0.06),
                               (g0, g1, zf + DOOR_H, zf + DOOR_H + 0.06)):
            seg(a, b, z0, z1, 'frame', fv, fv + 0.025 * s)


def lr_front(acc, F, board, bench, bmat):
    """Chalkboard with chalk rail on the front wall and the demonstration bench (104: jw_purdue_1_1 / 1_2)."""
    zf = F.zf
    b0, b1 = board
    F.box(acc, b0, b1, 0.0, 0.03, zf + 0.9, zf + 2.15, 'chalkboard')
    F.box(acc, b0 - 0.1, b1 + 0.1, 0.0, 0.10, zf + 0.86, zf + 0.90, 'oak')
    u0, u1, d0, d1 = bench
    F.box(acc, u0, u1, d0 + 0.05, d1 - 0.05, zf, zf + 0.10, 'base_dark')
    F.box(acc, u0, u1, d0, d1, zf + 0.10, zf + 0.86, bmat)
    e = 0.0
    if bmat == 'oak':                                     # orange end panels (104 photos)
        e = 0.04
        F.box(acc, u0 - e, u0, d0 - 0.01, d1 + 0.01, zf, zf + 0.86, 'bench_orange')
        F.box(acc, u1, u1 + e, d0 - 0.01, d1 + 0.01, zf, zf + 0.86, 'bench_orange')
    F.box(acc, u0 - e - 0.03, u1 + e + 0.03, d0 - 0.03, d1 + 0.03, zf + 0.86, zf + 0.90, 'phenolic')


def lr_finish104(acc, F):
    """WTHR 104 walls (jw_purdue_1_7, jw_wthr_104): wood upper band on the court walls and stepped sage
    acoustic panels above the side-aisle handrails."""
    x0, y0, x1, y1, zt = 15.0, -15.0, 26.0, -3.0, 3.12
    acc.box(x0, y0, LR_Z1, x0 + 0.02, y1, zt, 'wood_panel')
    acc.box(x1 - 0.02, y0, LR_Z1, x1, y1, zt, 'wood_panel')
    acc.box(x0 + 0.02, y0, LR_Z1, x1 - 0.02, y0 + 0.02, zt, 'wood_panel')
    acc.box(x0 + 0.02, y1 - 0.02, LR_Z1, x1 - 0.02, y1, zt, 'wood_panel')
    for k in range(F.nrow):
        za, da, db = F.row_z(k) + 1.0, F.row_d(k) + 0.03, F.row_d(k) + F.pitch - 0.03
        F.box(acc, x0, x0 + 0.025, da, db, za, za + 0.85, 'acoustic_sage')
        if not 6.2 < (da + db) / 2.0 < 8.1:               # mid-east double door
            F.box(acc, x1 - 0.025, x1, da, db, za, za + 0.85, 'acoustic_sage')


def lr_frames():
    F172 = LRFrame('N', -3.3, -26.5, -14.0, 2.5, 13.7, 0.87, 12, 0.12, [(-24.9, -14.955)], 0.765,
                   [13] * 10 + [11, 10])
    r, z = F172.row_d, F172.row_z
    F172.pockets = [(-26.5, -24.9, r(7), r(9), 'u', 1, z(7), 5, 0.2, 0.0),      # rear-west double door
                    (-26.5, -24.8, r(10), 13.7, 'd', -1, z(9), 6, 0.7, 0.3),    # rear corner doors
                    (-15.5, -14.0, r(10), 13.7, 'd', -1, z(9), 6, 0.7, 0.3)]
    F104 = LRFrame('N', -3.0, 15.0, 26.0, 2.4, 12.0, 0.95, 9, 0.12, [(16.0, 25.0)], 0.5625, [16] * 8 + [10])
    r, z = F104.row_d, F104.row_z
    F104.pockets = [(25.0, 26.0, r(4), r(6), 'u', -1, z(4), 3, 0.1, 0.0),       # mid-east double door
                    (15.0, 16.5, r(8), 12.0, 'd', -1, z(7), 5, 0.5, 0.3),       # rear doors
                    (24.6, 26.0, r(8), 12.0, 'd', -1, z(7), 5, 0.5, 0.3)]
    F160 = LRFrame('E', -16.325, -2.925, 5.675, 2.5, 10.55, 0.9, 8, 0.11, [(-2.025, 0.775), (1.975, 4.775)],
                   0.7, [4] * 8)
    F160.pockets = [(4.1, 5.675, F160.row_d(5), 10.55, 'd', -1, F160.row_z(4), 4, 1.0, 0.0)]  # rear-NW door
    return F172, F104, F160


# furring boxes (x0, y0, x1, y1, room face, door gaps) between the partitions and the court faces
LR_FUR = {
    '172': [(-26.875, -17.375, -26.5, -3.075, ('x', -26.5, 1), [(-13.5, -12.0), (-4.6, -3.6)]),
            (-26.5, -17.375, -13.7, -17.0, ('y', -17.0, 1), [(-26.1, -25.1), (-15.4, -14.4)]),
            (-14.0, -17.0, -13.7, -3.075, ('x', -14.0, -1), [(-4.4, -3.4)]),
            (-26.5, -3.3, -14.0, -3.075, ('y', -3.3, -1), [])],
    '104': [(14.7, -15.45, 15.0, -2.55, ('x', 15.0, 1), []),
            (26.0, -15.45, 26.375, -2.55, ('x', 26.0, -1), [(-10.75, -9.25), (-4.1, -3.1)]),
            (15.0, -15.45, 26.0, -15.0, ('y', -15.0, 1), [(15.2, 16.2), (24.85, 25.85)]),
            (15.0, -3.0, 26.0, -2.55, ('y', -3.0, -1), [(15.2, 16.2)])],
}


def lr_strip_1h02(B, zf):
    """Corridor strip y -17.45..-15.6 east of the lift (joins 1H02 behind WTHR 104): finishes and lights."""
    B('WTHR_InteriorFloor_1').box(12.6, -17.45, zf, 26.45, -15.6, zf + 0.004, 'terrazzo')
    B('WTHR_CeilingSlab_1').box(12.6, -17.525, CZ[1], 26.525, -15.6, CZ[1] + 0.04, 'ceiling')
    lt, z = B('WTHR_CorridorLight_F1'), CZ[1] - 0.005
    for xc in (14.6, 17.6, 20.6, 23.6):
        x0, x1, y0, y1 = xc - 0.6, xc + 0.6, -16.625, -16.475
        lt.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'strip_light', (0, 0, -1))
        lt.box(x0 - 0.02, y0 - 0.02, z + 0.001, x1 + 0.02, y1 + 0.02, z + 0.004, 'frame')


def build_room120(B):
    """1st-floor lecture rooms WTHR 172 / 160 / 104, classroom 120 and the 1H02 strip (name kept for p7)."""
    zf = FFL[1]
    F172, F104, F160 = lr_frames()
    rails, cnt = B('WTHR2_LectureRoom_Rails'), {}
    for key, F, board, bench, bmat in (('172', F172, (-24.5, -16.0), (-22.05, -18.45, 0.9, 1.7), 'casework'),
                                       ('104', F104, (16.6, 24.4), (18.0, 23.0, 0.95, 1.75), 'oak'),
                                       ('160', F160, (-2.0, 1.85), (-1.275, 1.125, 0.9, 1.6), 'casework')):
        acc = B('WTHR2_Room' + key)
        lr_tiers(acc, F)
        lr_pocket_rails(rails, F)
        cnt[key] = lr_seats(B('WTHR2_Room%s_Seats' % key), F)
        lr_front(acc, F, board, bench, bmat)
        for (x0, y0, x1, y1, face, gaps) in LR_FUR.get(key, []):
            lr_furring(acc, x0, y0, x1, y1, face, gaps)
    lr_wall_rail(rails, F172, -26.5, 1, 0, 6)
    lr_wall_rail(rails, F172, -14.0, -1, 0, 9)
    lr_wall_rail(rails, F104, 15.0, 1, 0, 7)
    lr_wall_rail(rails, F104, 26.0, -1, 0, 3)
    lr_wall_rail(rails, F104, 26.0, -1, 6, 7)
    lr_finish104(B('WTHR2_Room104'), F104)
    acc, ch = B('WTHR2_Room120'), B('WTHR2_Room120_Chairs')
    board_wall(acc, Face('x', 19.475, 1), -1.4, 4.4, zf)
    table_room(acc, ch, [21.2 + 1.3 * k for k in range(4)], ((-1.9, 0.8), (2.6, 5.2)), zf)
    lr_strip_1h02(B, zf)
    log('lecture rooms (seats):', cnt)
