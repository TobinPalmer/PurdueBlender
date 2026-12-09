

# ----------------------------------------------------------------------------------------------
# Roof equipment (C7), traced from the 2018 LiDAR height grid (sources/lidar_in2018_height_raster.jpg; the flat
# roof reads 17.5 m there, the hall roof 11.3 and the court roofs 3.3-3.6, exactly the model levels) and the Esri
# aerial (sources/aerial_esri_z20_plain.jpg; it leans ~0.29 m north per metre of height, so roof items are read
# from the LiDAR and only counted on the aerial). Research README:222 lists the same items: NE penthouse,
# two overruns beside the south end of the WTHR 200 well, silver exhaust clusters over the north and south ranges.
# The fictional first-pass air-handler boxes are deleted (p7 DELETE_PREFIXES) in favour of these.
# ----------------------------------------------------------------------------------------------

MATDEF['roof_dark'] = lambda n: mat_plain(n, (0.26, 0.25, 0.21), 0.9, noise=0.14)    # aerial flat roof (143,140,126)
MATDEF['roof_dark_h'] = lambda n: mat_plain(n, (0.14, 0.145, 0.155), 0.88, noise=0.10)  # south hall roof membrane
MATDEF['roof_white'] = lambda n: mat_plain(n, (0.72, 0.70, 0.66), 0.8, noise=0.06)   # aerial hall roof (234,228,220)
MATDEF['duct_silver'] = lambda n: mat_plain(n, (0.76, 0.78, 0.79), 0.28, 0.80)       # bright galvanized rooftop ducts

# overruns: x0, y0, x1, y1, top (LiDAR blobs x -14.9..-9.4 / 8.6..14.1, y -17.9..-10.4; medians 20.42 / 22.15),
# trimmed to clear the court walls of the model (W court east wall -13.55, well walls -9.95 / 9.95)
OVERRUNS = ((-13.45, -17.3, -10.05, -10.5, 20.4), (10.05, -17.2, 14.0, -10.3, 22.0))
# high-plume lab exhaust fan clusters: name, fan x centres, fan y centres, top (LiDAR red cells 22.0-22.5;
# the aerial shows round fan discs: 2x2 N1, 2x3 N2, N3, S1 and a 2x2 group W1 on the west duct)
FANS = (('N1', (-16.5, -14.3), (14.6, 16.8), 22.2), ('N2', (-10.3, -8.9, -7.5), (14.4, 16.4), 22.3),
        ('N3', (-4.0, -2.8, -1.6), (8.9, 10.6), 22.2), ('W1', (-30.7, -28.6), (6.7, 8.8), 22.0),
        ('S1', (-3.9, -2.5, -1.1), (-22.3, -20.4), 22.1))
# r03 slimmed & branched rooftop exhaust ducts: kept low (top 18.12..18.42 m, tucked below/at the 18.05 m
# hipped tile ridge from ground/elevation views so they NEVER loom as a solid grey parapet wall above the roof;
# width 0.65..0.85 m, depth 0.50..0.68 m) matching aerial_esri_z20_plain and maps_far_front_georgeon_2017.
DUCTS = (
    # west trunk & branches
    (-30.1, -19.6, -29.35, 6.2, 18.35, 0.62), (-30.1, 9.3, -29.35, 19.7, 18.35, 0.62),
    # south collector runs (split & low so only S1 exhaust stacks project cleanly above the ridge)
    (-29.9, -20.35, -4.4, -19.60, 18.22, 0.55), (-0.6, -20.35, 29.8, -19.65, 18.20, 0.54),
    # east branches feeding S1 & east stacks
    (30.4, -19.65, 31.1, 2.2, 18.22, 0.55), (12.8, 1.4, 30.4, 2.05, 18.12, 0.48),
    # north collector manifolds & branched feeders into N1 / N2 / N3
    (-23.2, 20.7, 8.8, 21.45, 18.32, 0.58), (-29.35, 14.5, -17.0, 15.2, 18.35, 0.60),
    (-23.8, 10.0, -4.5, 10.75, 18.28, 0.56), (-24.0, 7.2, -10.2, 7.90, 18.24, 0.54),
    (-1.8, 11.0, -1.05, 20.7, 18.30, 0.56), (-29.35, 0.9, -13.0, 1.55, 18.18, 0.50),
    (-13.3, -7.8, -12.6, 0.9, 18.16, 0.48),
    # smaller feeder spurs matching the dense branched white duct pattern in aerial_esri_z20_plain
    (-28.8, 17.5, -20.5, 18.05, 18.15, 0.45), (-22.0, 18.05, -21.45, 20.7, 18.15, 0.45),
    (8.8, 20.8, 26.5, 21.35, 18.20, 0.48), (26.0, 17.2, 26.55, 21.35, 18.20, 0.48),
    (-26.5, -19.6, -26.0, -17.4, 18.14, 0.44), (-17.8, -19.6, -17.3, -17.4, 18.14, 0.44),
    (18.5, -19.65, 19.0, -17.4, 18.14, 0.44), (25.5, -19.65, 26.0, -17.4, 18.14, 0.44),
)
# NW roof intake manifold (slimmed from a giant 4.8x4.8 solid cube to compact duct manifold curb)
NW_MANIFOLD = (-31.0, 20.0, -28.0, 23.0, 18.55)
# small vent stacks (LiDAR single blobs 19.9-20.6 on the east half): x, y, top
VENTS = ((16.1, 19.4, 20.5), (20.1, 21.9, 20.2), (24.6, 24.1, 20.5), (25.4, 5.6, 20.0), (25.9, -21.4, 20.1),
         (7.1, -23.4, 20.6), (31.2, -1.4, 20.2), (31.2, -7.1, 20.3), (31.2, -17.4, 19.9), (-11.9, -11.0, 22.1))


def duct_run(acc, x0, y0, x1, y1, top, depth):
    zb = max(Z_FLAT + 0.14, top - depth)
    acc.box(x0, y0, zb, x1, y1, top, 'duct_silver')
    along_x = (x1 - x0) >= (y1 - y0)
    a0, a1 = (x0, x1) if along_x else (y0, y1)
    n = max(1, int((a1 - a0) / 2.2))
    for k in range(1, n):                                  # flanged joints
        u = a0 + (a1 - a0) * k / n
        if along_x:
            acc.box(u - 0.022, y0 - 0.025, zb - 0.022, u + 0.022, y1 + 0.025, top + 0.022, 'galv')
        else:
            acc.box(x0 - 0.025, u - 0.022, zb - 0.022, x1 + 0.025, u + 0.022, top + 0.022, 'galv')
    m = max(1, int((a1 - a0) / 3.2))                       # steel stands (sleepers under the low runs)
    for k in range(m + 1):
        u = a0 + 0.25 + (a1 - a0 - 0.5) * k / m
        if along_x:
            acc.box(u - 0.03, y0 - 0.06, Z_FLAT, u + 0.03, y1 + 0.06, zb, 'steel')
        else:
            acc.box(x0 - 0.06, u - 0.03, Z_FLAT, x1 + 0.06, u + 0.03, zb, 'steel')


def exhaust_fan(acc, cx, cy, zb, top):
    acc.cyl(cx, cy, zb, zb + 1.1, 0.46, 'duct_silver', 16)                 # fan and motor housing
    acc.cyl(cx, cy, zb + 1.1, zb + 1.55, 0.46, 'duct_silver', 16, r1=0.32) # transition
    acc.cyl(cx, cy, zb + 1.55, top - 0.45, 0.32, 'duct_silver', 16, r1=0.28)  # discharge nozzle
    acc.cyl(cx, cy, top - 0.45, top, 0.48, 'duct_silver', 16, cap=False, r1=0.52)  # open wind band
    acc.cyl(cx, cy, top - 0.30, top - 0.29, 0.46, 'door_dark', 16)         # dark throat seen from above


def roof_equipment(B):
    acc = B('WTHR2_Roof_Equipment')
    for (x0, y0, x1, y1, top) in OVERRUNS:
        ov = B('WTHR2_Penthouse')
        ov.box(x0, y0, Z_FLAT, x1, y1, top - 0.25, 'brick_court')
        flat_box(ov, x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, top - 0.25, top, 'membrane', None, 'lime')
        fn = Face('y', y1, 1, 'OV_N')
        cx = 0.5 * (x0 + x1)
        fn.box(ov, cx - 0.5, cx + 0.5, 0.0, 0.05, Z_FLAT, Z_FLAT + 2.15, 'door_dark')
        fn.box(ov, cx - 0.6, cx + 0.6, 0.0, 0.07, Z_FLAT + 2.15, Z_FLAT + 2.25, 'frame')
    nf = 0
    for (nm, xs, ys, top) in FANS:
        px0, px1 = min(xs) - 0.8, max(xs) + 0.8
        py0, py1 = min(ys) - 0.8, max(ys) + 0.8
        zb = Z_FLAT + 1.15
        acc.box(px0, py0, Z_FLAT, px1, py1, Z_FLAT + 0.18, 'concrete')                 # curb
        acc.box(px0 + 0.05, py0 + 0.05, Z_FLAT + 0.18, px1 - 0.05, py1 - 0.05, zb, 'duct_silver')  # plenum
        for x in xs:
            for y in ys:
                exhaust_fan(acc, x, y, zb, top)
                nf += 1
    for d in DUCTS:
        duct_run(acc, *d)
    x0, y0, x1, y1, top = NW_MANIFOLD
    acc.box(x0, y0, Z_FLAT, x1, y1, Z_FLAT + 0.15, 'concrete')
    acc.box(x0 + 0.1, y0 + 0.1, Z_FLAT + 0.15, x1 - 0.1, y1 - 0.1, top, 'duct_silver')
    for (x, y, top) in VENTS:
        zb = Z_FLAT
        for d in DUCTS:
            if d[0] <= x <= d[2] and d[1] <= y <= d[3]:
                zb = d[4]
        for o in OVERRUNS:                                  # the tall stack stands on the west overrun
            if o[0] <= x <= o[2] and o[1] <= y <= o[3]:
                zb = o[4]
        r = 0.45 if top > 21.5 else 0.16
        acc.cyl(x, y, zb, top - 0.25, r, 'galv', 12)
        acc.cyl(x, y, top - 0.25, top, r + 0.16, 'galv', 12, r1=0.06)          # rain cap
    log('roof equipment: overruns %d | exhaust fans %d in %d clusters | duct runs %d | vents %d'
        % (len(OVERRUNS), nf, len(FANS), len(DUCTS), len(VENTS)))
