

# ----------------------------------------------------------------------------------------------
# Copper cornice, red tile roof band, flat roof, light courts, monitor, penthouse (roof equipment: p5b)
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
# court windows per (court, wall) -> {floor: count (evenly spaced) or tuple of centres}: CAD plans 2-5,
# interior_layout.md:30-32. W court: 4 per floor on N/W/S (F2-5), 1 at Stair S2 (y -14.5) on E. E court: N 6
# (F2-4), E 4 (F2-4) + 2 (F5), S 4 (F2-5), W none. WTHR 200 well: F4 5 N, 5 S, 2 W, 2 E (y -1..4); F5 3 N, 5 S.
_F25 = {2: 4, 3: 4, 4: 4, 5: 4}
COURT_WIN = {('W', 'N'): _F25, ('W', 'W'): _F25, ('W', 'S'): _F25,
             ('W', 'E'): {fl: (-14.5,) for fl in (2, 3, 4, 5)},
             ('E', 'N'): {2: 6, 3: 6, 4: 6}, ('E', 'E'): {2: 4, 3: 4, 4: 4, 5: 2}, ('E', 'S'): _F25,
             ('H', 'N'): {4: 5, 5: 3}, ('H', 'S'): {4: 5, 5: 5}, ('H', 'W'): {4: (0.25, 2.75)},
             ('H', 'E'): {4: (0.25, 2.75)}}
COURT_WIN_HW = {('E', 'N'): 0.55}       # narrower lights where 6 share the 11 m east-court north wall
# court walls start under the court roof: W and E courts at the 2nd-floor slab underside (the room
# below gets a coffer up to the court roof), the hall well at the 1st-floor slab (WTHR 200 walls)
COURT_WALL_Z0 = {'W': 2.25, 'H': ZB, 'E': 2.25}
HALL_DOORS_S = ((-5.4, -3.1), (3.3, 5.6))         # from the 2nd-floor corridor onto the top cross aisle
HALL_DOORS_N = ((-8.2, -7.0), (7.0, 8.2))         # from the 1st-floor north corridor onto the platform
# east-court raised monitor: an OPAQUE curbed sheet-metal plenum box, not a laylight (research ANSWER 4:
# wthr_floorplan_1.jpg puts the windowless WTHR 104 below; jwmcq_wthr104_wthr320_sheet.jpg shows no daylight)
MONITOR = (18.5, -11.0, 22.5, -7.5, 3.5, 5.2)
# NE penthouse from the 2018 LiDAR blob x 12.6..18.6, y 8.1..15.1, top 22.04 (slab top = zt + 0.25); research
# README:222 gives y ~12..16 from the oblique views, the orthographic LiDAR is used for the plan position
PENTHOUSE = (12.6, 8.2, 18.4, 15.0, Z_FLAT, 21.75)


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
    slab_cells(acc, poly, court_holes(), Z_FLAT_U, Z_FLAT, 'roof_dark', 'ceiling', None, sides=False)
    # roof hatches and drains (hatches kept clear of the p5b fan curbs and ducts)
    for (x, y) in ((-4.6, 14.6), (12.0, 19.0), (-27.7, -1.2), (30.0, 12.0)):
        acc.box(x - 0.55, y - 0.55, Z_FLAT, x + 0.55, y + 0.55, Z_FLAT + 0.35, 'galv')
    for (x, y) in ((-20.0, -20.0), (0.0, -21.0), (20.0, -20.0), (-30.0, 20.0), (0.0, 20.5), (30.0, 22.0)):
        acc.cyl(x, y, Z_FLAT, Z_FLAT + 0.05, 0.18, 'iron', 10)


def court_walls(B):
    rf = B('WTHR2_Court_Roofs')
    for (nm, x0, y0, x1, y1, zr, floors) in COURTS:
        zbot = COURT_WALL_Z0[nm]
        zc = zr - 0.35
        if nm == 'H':
            # Aerial_esri_z20_plain shows a distinct tonal split on WTHR 200's roof: dark charcoal membrane
            # over the south third (Balcony 300 zone, y -17.0..-10.2) and bright white membrane north of it.
            flat_box(rf, x0, y0, x1, -10.2, zc, zr, 'roof_dark_h', 'ceiling')
            flat_box(rf, x0, -10.2, x1, y1, zc, zr, 'roof_white', 'ceiling')
            rf.box(x0, -10.28, zr, x1, -10.12, zr + 0.06, 'galv')              # seam flashing strip
            for dx in (-6.0, 0.0, 6.0):
                rf.cyl(dx, -13.5, zr, zr + 0.06, 0.22, 'iron', 10)             # roof drains
                rf.cyl(dx, -2.5, zr, zr + 0.06, 0.22, 'iron', 10)
        else:
            flat_box(rf, x0, y0, x1, y1, zc, zr, 'gravel', 'ceiling')
            # perimeter gravel-stop flashing and court roof drain/walkway pads seen in aerial_esri_z20_plain
            rf.box(x0 + 0.8, y0 + 0.8, zr, x1 - 0.8, y0 + 1.5, zr + 0.04, 'concrete')
            rf.cyl((x0 + x1) / 2.0, (y0 + y1) / 2.0, zr, zr + 0.05, 0.20, 'iron', 10)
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
                    # Balcony 300 doors from 3H01 onto the rear aisle at FFL3 (interior_layout.md:72, 87;
                    # x assumed equal to the FFL2 doors below: ESTIMATE)
                    fs.op(u0, u1, FFL[3], FFL[3] + 2.2, 'door', None, leaves=2, mat='wood_door', sb=0.12)
            if f.name == 'CH_N':
                for (u0, u1) in HALL_DOORS_N:
                    fs.op(u0, u1, -0.45, 1.75, 'door', None, leaves=1, mat='wood_door', sb=0.12)
            if zbot > 0.0:
                B('WTHR2_Court_Walls').poly([f.p(a - e, 0.0, zbot), f.p(b + e, 0.0, zbot), f.p(b + e, -TW, zbot),
                                             f.p(a - e, -TW, zbot)], 'plaster', (0, 0, -1))
            L = b - a
            hw = COURT_WIN_HW.get((nm, f.name[-1]), 0.62)
            for fl, spec in sorted(COURT_WIN.get((nm, f.name[-1]), {}).items()):
                cs = spec if isinstance(spec, tuple) else [a + L * (k + 0.5) / spec for k in range(spec)]
                z0, z1 = COURT_ROWS[fl]
                if nm == 'H' and fl == 4:
                    z0 = 11.9
                for c in cs:
                    seed = _h(nm, round(c, 1), fl)
                    fs.op(c - hw, c + hw, z0, z1, 'w66', None, ac=(seed % 9 == 0), blinds=True)
                    fs.box(c - hw - 0.08, c + hw + 0.08, 0.0, 0.06, z0 - 0.08, z0, 'lime')          # sill
                    fs.box(c - hw - 0.08, c + hw + 0.08, 0.0, 0.02, z1, z1 + 0.16, 'lime')          # lintel
            build_face(B, fs)
            # parapet and coping above the flat roof
            tr = B('WTHR2_Court_Trim')
            f.box(tr, a - e, b + e, -TW, 0.0, Z_FLAT, Z_FLAT + 0.42, 'brick_court')
            ce = (TW + 0.05) if ext else -0.05
            f.box(tr, a - ce, b + ce, -TW - 0.05 if ext else -TW, 0.05, Z_FLAT + 0.42, Z_FLAT + 0.50, 'lime')


def monitor(B):
    """Opaque plenum box on the east court roof: concrete curb, standing-seam sheet-metal sides, membrane top
    with a metal coping (no glazing anywhere, research ANSWER 4)."""
    x0, y0, x1, y1, zb, zt = MONITOR
    acc = B('WTHR2_Court_Monitor')
    zc = zb + 0.30
    acc.box(x0 - 0.15, y0 - 0.15, zb, x1 + 0.15, y1 + 0.15, zc, 'concrete')
    flat_box(acc, x0, y0, x1, y1, zc, zt, 'membrane', None, 'galv')
    for (a0, b0, a1, b1) in ((x0 - 0.05, y0 - 0.05, x1 + 0.05, y0 + 0.05), (x0 - 0.05, y1 - 0.05, x1 + 0.05, y1 + 0.05),
                             (x0 - 0.05, y0 + 0.05, x0 + 0.05, y1 - 0.05), (x1 - 0.05, y0 + 0.05, x1 + 0.05, y1 - 0.05)):
        acc.box(a0, b0, zt - 0.06, a1, b1, zt + 0.04, 'galv')
    for f, a, b in ((Face('y', y0, -1, 'MON_S'), x0, x1), (Face('y', y1, 1, 'MON_N'), x0, x1),
                    (Face('x', x0, -1, 'MON_W'), y0, y1), (Face('x', x1, 1, 'MON_E'), y0, y1)):
        n = max(2, int((b - a) / 0.45))
        for k in range(1, n):
            u = a + (b - a) * k / n
            f.box(acc, u - 0.012, u + 0.012, 0.0, 0.025, zc, zt - 0.06, 'galv')


def penthouse(B):
    x0, y0, x1, y1, zb, zt = PENTHOUSE
    acc = B('WTHR2_Penthouse')
    acc.box(x0, y0, zb, x1, y1, zt, 'brick_court')
    flat_box(acc, x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, zt, zt + 0.25, 'membrane', None, 'lime')
    fs = Face('y', y0, -1, 'PH_S')
    fs.box(acc, 14.2, 15.2, 0.0, 0.05, zb, zb + 2.2, 'door_dark')
    fs.box(acc, 14.1, 15.3, 0.0, 0.07, zb + 2.2, zb + 2.3, 'frame')
    fe = Face('x', x1, 1, 'PH_E')
    fe.box(acc, 10.0, 12.4, 0.0, 0.06, zb + 0.9, zb + 2.7, 'frame')
    for k in range(9):
        z = zb + 0.98 + k * 0.19
        fe.box(acc, 10.08, 12.32, 0.06, 0.14, z, z + 0.07, 'louver')
    # no stacks on the penthouse: the LiDAR blob is flat at 22.0 (the exhaust fans stand on the ranges, p5b)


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


def build_roof(B):
    cornice(B)
    tile_roof(B)
    flat_roof(B)
    court_walls(B)
    monitor(B)
    penthouse(B)
    roof_equipment(B)
