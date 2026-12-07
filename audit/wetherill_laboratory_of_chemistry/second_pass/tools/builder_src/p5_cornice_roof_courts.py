

# ----------------------------------------------------------------------------------------------
# Copper cornice, red tile roof band, flat roof, light courts, monitor, penthouse, rooftop units
# (research_notes.md "Roof"; aerial imagery: tile band about 5.6 m deep around a flat centre)
# ----------------------------------------------------------------------------------------------

ROOF_IN = 5.6                    # plan run of the tile band, from the wall line to the curb
Z_RIDGE = 18.05
Z_FLAT = 17.5
Z_FLAT_U = 17.15                 # flat roof underside = 5th-floor ceiling
# finished floor levels and ceilings (slab undersides), interior_layout.md "Levels"
FFL = {1: -0.6, 2: 2.6, 3: 6.6, 4: 10.6, 5: 14.5}
CEIL = {1: 2.25, 2: 6.25, 3: 10.25, 4: 14.15, 5: 17.15}
FFL_2 = FFL[2]
EAVE_D = 0.35                    # tile band starts this far outside the wall line (on the cornice top)
# the 0.18 m jog of the east wall (P6/P7) is dropped for the large inward offsets
RING_ROOF = RING[:6] + [(38.473, 30.865)] + RING[9:]
CORNICE = [(0.0, 14.19), (0.06, 14.19), (0.06, 14.32), (0.13, 14.36), (0.13, 14.40), (0.18, 14.40),
           (0.18, 14.54), (0.30, 14.58), (0.60, 14.60), (0.60, 14.78), (0.63, 14.80), (0.66, 14.86),
           (0.66, 14.95), (0.0, 14.95)]
COURTS = [  # name, x0, y0, x1, y1, court roof (top), floors with court windows
    ('W', -26.5, -17.0, -14.0, -3.3, 3.3, (2, 3, 4, 5)),
    ('H', -9.5, -17.0, 9.5, 5.3, 11.3, (4, 5)),
    ('E', 15.0, -15.0, 26.0, -3.0, 3.5, (3, 4, 5)),
]
COURT_ROWS = {2: (3.62, 5.70), 3: ROW_B, 4: ROW_A, 5: (15.15, 16.85)}
# court walls start under the court roof: W and E courts at the 2nd-floor slab underside (the room
# below gets a coffer up to the court roof), the hall well at the 1st-floor slab (WTHR 200 walls)
COURT_WALL_Z0 = {'W': 2.25, 'H': ZB, 'E': 2.25}
HALL_DOORS_S = ((-5.4, -3.1), (3.3, 5.6))         # from the 2nd-floor corridor onto the top cross aisle
HALL_DOORS_N = ((-8.2, -7.0), (7.0, 8.2))         # from the 1st-floor north corridor onto the platform
MONITOR = (18.0, -11.0, 23.0, -7.0, 3.5, 5.2)
MATDEF['laylight'] = lambda n: mat_plain(n, (0.78, 0.80, 0.79), 0.35)
PENTHOUSE = (13.0, 12.0, 18.0, 16.0, Z_FLAT, 21.0)


def court_holes(expand=TW):
    return [(c[1] - expand, c[2] - expand, c[3] + expand, c[4] + expand) for c in COURTS]


def flat_box(acc, x0, y0, x1, y1, z0, z1, top, bot, side=None):
    acc.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top, (0, 0, 1))
    if bot is not None:
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], bot, (0, 0, -1))
    if side is not None:
        acc.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side, (0, -1, 0))
        acc.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], side, (0, 1, 0))
        acc.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side, (-1, 0, 0))
        acc.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side, (1, 0, 0))


def corner_kinds(pts):
    """+1 for a convex (left-turn) vertex of a CCW ring, -1 for a reflex vertex."""
    out = []
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        cr = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        out.append(1 if cr > 0 else -1)
    return out


def cornice(B):
    acc = B('WTHR2_Cornice')
    sweep(acc, RING, CORNICE, 'copper', closed=True)
    # dentil course in front of the band between 14.40 and 14.54
    n = len(RING)
    kinds = corner_kinds(RING)
    for i in range(n):
        (x0, y0), (x1, y1) = RING[i], RING[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1.0:
            continue
        tx, ty = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = ty, -tx
        s0 = 0.14 + (0.30 if kinds[i] < 0 else 0.0)
        s1 = L - 0.14 - (0.30 if kinds[(i + 1) % n] < 0 else 0.0)
        if kinds[i] > 0:
            s0 -= 0.18          # run the dentils round the convex corner
        if kinds[(i + 1) % n] > 0:
            s1 += 0.18
        cnt = max(1, int((s1 - s0) / 0.17))
        for k in range(cnt + 1):
            s = s0 + (s1 - s0) * k / cnt
            cx, cy = x0 + tx * s + nx * 0.225, y0 + ty * s + ny * 0.225
            hx = abs(tx) * 0.045 + abs(nx) * 0.045
            hy = abs(ty) * 0.045 + abs(ny) * 0.045
            acc.box(cx - hx, cy - hy, 14.415, cx + hx, cy + hy, 14.525, 'copper')


def tile_roof(B):
    acc = B('WTHR2_Tile_Roof')
    sweep(acc, RING_ROOF, [(EAVE_D, 14.95), (-ROOF_IN, Z_RIDGE)], 'tile', closed=True)
    fl = B('WTHR2_Roof_Flashing')
    sweep(fl, RING_ROOF, [(-ROOF_IN + 0.18, Z_RIDGE - 0.1), (-ROOF_IN + 0.18, Z_RIDGE + 0.07),
                          (-ROOF_IN - 0.08, Z_RIDGE + 0.07), (-ROOF_IN - 0.08, Z_FLAT)], 'copper', closed=True)
    mt = mitres(RING_ROOF, True)
    kinds = corner_kinds(RING_ROOF)
    slope = (Z_RIDGE - 14.95) / (EAVE_D + ROOF_IN)
    for i, P in enumerate(RING_ROOF):
        m = mt[i]
        da, db = EAVE_D - 0.05, -ROOF_IN + 0.2
        za, zb = 14.95 + 0.05 * slope, Z_RIDGE - 0.2 * slope
        lift = 0.06 if kinds[i] > 0 else 0.012
        p0 = (P[0] + da * m[0], P[1] + da * m[1], za + lift)
        p1 = (P[0] + db * m[0], P[1] + db * m[1], zb + lift)
        if kinds[i] > 0:
            acc.beam(p0, p1, 0.20, 0.12, 'tile')            # hip ridge tiles
        else:
            fl.beam(p0, p1, 0.34, 0.02, 'copper_dark')      # valley flashing


def flat_roof(B):
    acc = B('WTHR2_Roof')
    poly = offset_pts(RING_ROOF, -ROOF_IN - 0.10)    # runs 2 cm under the curb face (no slot at the edge)
    slab_cells(acc, poly, court_holes(), Z_FLAT_U, Z_FLAT, 'membrane', 'ceiling', None, sides=False)
    # roof hatches and drains
    for (x, y) in ((-6.5, 14.0), (12.0, 19.0), (-30.0, 0.0), (30.0, 12.0)):
        acc.box(x - 0.55, y - 0.55, Z_FLAT, x + 0.55, y + 0.55, Z_FLAT + 0.35, 'galv')
    for (x, y) in ((-20.0, -20.0), (0.0, -21.0), (20.0, -20.0), (-30.0, 20.0), (0.0, 20.5), (30.0, 22.0)):
        acc.cyl(x, y, Z_FLAT, Z_FLAT + 0.05, 0.18, 'iron', 10)


def court_walls(B):
    rf = B('WTHR2_Court_Roofs')
    for (nm, x0, y0, x1, y1, zr, floors) in COURTS:
        zbot = COURT_WALL_Z0[nm]
        zc = zr - 0.35
        flat_box(rf, x0, y0, x1, y1, zc, zr, 'gravel', 'ceiling')
        faces = [(Face('y', y0, 1, 'C%s_S' % nm), x0, x1, True), (Face('y', y1, -1, 'C%s_N' % nm), x0, x1, True),
                 (Face('x', x0, 1, 'C%s_W' % nm), y0, y1, False), (Face('x', x1, -1, 'C%s_E' % nm), y0, y1, False)]
        for (f, a, b, ext) in faces:
            e = TW if ext else 0.0
            fs = FaceSpec(f, a - e, b + e, zbot, Z_FLAT, base='brick_court', wall_obj='WTHR2_Court_Walls',
                          trim_obj='WTHR2_Court_Trim')
            fs.caps = (ext, ext)
            # below the court roof the court-side face is an interior wall (room coffer or lecture hall)
            if nm == 'H':
                fs.rect(a - e, b + e, zbot, 6.2 if f.name == 'CH_N' else 3.8, 'wood_panel')
            fs.rect(a - e, b + e, zbot, zc, 'plaster')
            if f.name == 'CH_S':
                for (u0, u1) in HALL_DOORS_S:
                    fs.op(u0, u1, FFL_2, FFL_2 + 2.2, 'door', None, leaves=2, mat='wood_door', sb=0.12)
            if f.name == 'CH_N':
                for (u0, u1) in HALL_DOORS_N:
                    fs.op(u0, u1, -0.45, 1.75, 'door', None, leaves=1, mat='wood_door', sb=0.12)
            if zbot > 0.0:
                B('WTHR2_Court_Walls').poly([f.p(a - e, 0.0, zbot), f.p(b + e, 0.0, zbot), f.p(b + e, -TW, zbot),
                                             f.p(a - e, -TW, zbot)], 'plaster', (0, 0, -1))
            L = b - a
            nb = max(1, int(round((L - 0.8) / 3.1)))
            for k in range(nb):
                c = a + L * (k + 0.5) / nb
                for fl in floors:
                    z0, z1 = COURT_ROWS[fl]
                    if nm == 'H' and fl == 4:
                        z0 = 11.9
                    seed = _h(nm, round(c, 1), fl)
                    fs.op(c - 0.62, c + 0.62, z0, z1, 'w66', None, ac=(seed % 9 == 0), blinds=True)
                    fs.box(c - 0.70, c + 0.70, 0.0, 0.06, z0 - 0.08, z0, 'lime')          # sill
                    fs.box(c - 0.70, c + 0.70, 0.0, 0.02, z1, z1 + 0.16, 'lime')          # lintel
            build_face(B, fs)
            # parapet and coping above the flat roof
            tr = B('WTHR2_Court_Trim')
            f.box(tr, a - e, b + e, -TW, 0.0, Z_FLAT, Z_FLAT + 0.42, 'brick_court')
            ce = (TW + 0.05) if ext else -0.05
            f.box(tr, a - ce, b + ce, -TW - 0.05 if ext else -TW, 0.05, Z_FLAT + 0.42, Z_FLAT + 0.50, 'lime')


def monitor(B):
    x0, y0, x1, y1, zb, zt = MONITOR
    acc = B('WTHR2_Court_Monitor')
    # concrete curb as a ring outside the glass line (no solid block under the laylight, so no coplanar faces)
    c = 0.25
    acc.box(x0 - c, y0 - c, zb, x1 + c, y0, zb + 0.30, 'concrete')
    acc.box(x0 - c, y1, zb, x1 + c, y1 + c, zb + 0.30, 'concrete')
    acc.box(x0 - c, y0, zb, x0, y1, zb + 0.30, 'concrete')
    acc.box(x1, y0, zb, x1 + c, y1, zb + 0.30, 'concrete')
    flat_box(acc, x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, zt - 0.22, zt, 'copper', 'ceiling', 'copper_dark')
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        acc.box(x - 0.08, y - 0.08, zb + 0.30, x + 0.08, y + 0.08, zt - 0.22, 'frame')
    acc.poly([(x0, y0, zb + 0.30), (x1, y0, zb + 0.30), (x1, y1, zb + 0.30), (x0, y1, zb + 0.30)], 'laylight',
             (0, 0, 1))
    for k in range(1, 5):          # laylight glazing bars over WTHR 120
        xg = x0 + (x1 - x0) * k / 5.0
        acc.box(xg - 0.03, y0, zb + 0.30, xg + 0.03, y1, zb + 0.33, 'frame')
    for k in range(1, 4):
        yg = y0 + (y1 - y0) * k / 4.0
        acc.box(x0, yg - 0.03, zb + 0.30, x1, yg + 0.03, zb + 0.33, 'frame')
    for f, a, b in ((Face('y', y0, -1, 'MON_S'), x0, x1), (Face('y', y1, 1, 'MON_N'), x0, x1),
                    (Face('x', x0, -1, 'MON_W'), y0, y1), (Face('x', x1, 1, 'MON_E'), y0, y1)):
        multipane(B, f, a + 0.08, b - 0.08, zb + 0.30, zt - 0.22, nc=max(2, int((b - a) / 0.9)), nr=1, sb=0.02)


def penthouse(B):
    x0, y0, x1, y1, zb, zt = PENTHOUSE
    acc = B('WTHR2_Penthouse')
    acc.box(x0, y0, zb, x1, y1, zt, 'brick_court')
    flat_box(acc, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, zt, zt + 0.25, 'membrane', None, 'lime')
    fs = Face('y', y0, -1, 'PH_S')
    fs.box(acc, 14.2, 15.2, 0.0, 0.05, zb, zb + 2.2, 'door_dark')
    fs.box(acc, 14.1, 15.3, 0.0, 0.07, zb + 2.2, zb + 2.3, 'frame')
    fe = Face('x', x1, 1, 'PH_E')
    fe.box(acc, 12.8, 15.2, 0.0, 0.06, zb + 0.9, zb + 2.7, 'frame')
    for k in range(9):
        z = zb + 0.98 + k * 0.19
        fe.box(acc, 12.88, 15.12, 0.06, 0.14, z, z + 0.07, 'louver')
    for (x, y) in ((14.0, 13.2), (15.5, 14.0), (17.0, 14.8)):
        acc.cyl(x, y, zt + 0.25, 22.4, 0.28, 'galv', 16)
        acc.cyl(x, y, 22.4, 22.6, 0.40, 'galv', 16, r1=0.18)


# Rooftop units of the first pass: lifted onto the new roof (17.5) and moved off the courts and hall well.
UNIT_MOVES = {'01': (-20.0, 9.0), '02': (-27.0, -20.0), '03': (22.0, 8.5), '04': (12.2, -10.0),
              '05': (-12.6, 2.0), '06': (-20.0, 17.0), '07': (29.2, -8.0)}
UNIT_LIFT = 1.15


def apply_world(objs, T):
    """Apply a world-space transform to a set of objects exactly once (parents and children together)."""
    def depth(o):
        d = 0
        p = o.parent
        while p is not None:
            d += 1
            p = p.parent
        return d
    tg = {o.name: T @ o.matrix_world.copy() for o in objs}
    for o in sorted(objs, key=lambda o: (depth(o), o.name)):
        o.matrix_world = tg[o.name]
        bpy.context.view_layer.update()


def move_rooftop_units():
    moved = 0
    for k in ['%02d' % i for i in range(1, 11)]:
        ah = bpy.data.objects.get('WTHR_RooftopAirHandler_' + k)
        if ah is None:
            continue
        group = [o for o in bpy.data.objects if o.name.startswith('WTHR_Rooftop') and
                 (o.name.endswith('_' + k) or ('_' + k + '.') in o.name)]
        bb = [ah.matrix_world @ Vector(c) for c in ah.bound_box]
        cx = sum(v.x for v in bb) / 8.0
        cy = sum(v.y for v in bb) / 8.0
        dx = dy = 0.0
        if k in UNIT_MOVES:
            t = to_local((UNIT_MOVES[k][0], UNIT_MOVES[k][1], 0.0))
            dx, dy = t[0] - cx, t[1] - cy
        T = Matrix.Translation((dx, dy, UNIT_LIFT))
        apply_world(group, T)
        moved += len(group)
    log('rooftop objects moved:', moved)


def build_roof(B):
    cornice(B)
    tile_roof(B)
    flat_roof(B)
    court_walls(B)
    monitor(B)
    penthouse(B)
