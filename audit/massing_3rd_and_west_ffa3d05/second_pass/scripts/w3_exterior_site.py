"""Site hardscape, NE public entry plaza, North & South courtyards, hammock grove & organic foliage for 3rd & West."""
import math
import random
from mathutils import Vector
from w3_config import FOOTPRINT_CCW


def _add_organic_tree(b, x, y, z0=0.0, scale=1.0, seed=1):
    """Natural multi-branch deciduous tree with 115 varied 3-hue faceted diamond foliage clusters (zero cubes!)."""
    rng = random.Random(seed)
    sc = scale * 1.18
    h_trunk = 2.25 * sc
    b.cyl_z(x, y, z0 - 0.005, z0 + h_trunk, 0.105 * sc, "Bark", segs=8, r_top=0.060 * sc)
    tips = []
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0) + rng.uniform(-0.30, 0.30)
        rad = rng.uniform(0.85, 1.30) * sc
        zt = z0 + h_trunk + rng.uniform(1.05, 1.75) * sc
        tx, ty = x + math.cos(ang) * rad, y + math.sin(ang) * rad
        b.cyl_axis((x, y, z0 + h_trunk * 0.78), (tx, ty, zt), 0.036 * sc, "Bark", segs=6)
        tips.append((tx, ty, zt))
    tips.append((x, y, z0 + h_trunk + 2.15 * sc))
    mats = ("LeafA", "LeafB", "LeafC")
    for idx in range(115):
        cx, cy, cz = tips[idx % len(tips)]
        ox = rng.gauss(0.0, 0.68 * sc)
        oy = rng.gauss(0.0, 0.68 * sc)
        oz = rng.gauss(0.18 * sc, 0.48 * sc)
        rx = rng.uniform(0.28, 0.54) * sc
        ry = rng.uniform(0.24, 0.48) * sc
        rz = rng.uniform(0.20, 0.38) * sc
        b.leaf_tuft(cx + ox, cy + oy, cz + oz, rx, ry, rz, rng.uniform(0, 180), mats[idx % 3])


def _add_organic_shrub(b, x, y, z0=0.0, rx=0.65, ry=0.55, h=0.62, seed=1, flowers=False):
    """Dense ground-hugging multi-frond rounded shrub mound (28 angled organic leaf tufts, zero cubes!)."""
    rng = random.Random(seed)
    mats = ("LeafA", "LeafB", "LeafC")
    for i in range(28):
        ang = (2.0 * math.pi * i / 28.0) + rng.uniform(-0.22, 0.22)
        rr = rng.uniform(0.0, 0.78)
        px = x + math.cos(ang) * rx * rr
        py = y + math.sin(ang) * ry * rr
        ph = h * rng.uniform(0.45, 0.96) * (1.0 - 0.38 * rr)
        w = rng.uniform(0.24, 0.40) * max(rx, ry)
        b.leaf_tuft(px, py, z0 + ph * 0.55 + 0.04, w, w * 0.85, ph * 0.58, rng.uniform(0, 180), mats[i % 3])
    if flowers:
        for i in range(7):
            ang = rng.uniform(0, 2.0 * math.pi)
            rr = rng.uniform(0.15, 0.68)
            px = x + math.cos(ang) * rx * rr
            py = y + math.sin(ang) * ry * rr
            b.leaf_tuft(px, py, z0 + h * 0.78, 0.11, 0.11, 0.09, rng.uniform(0, 90), "FlowerCream")


def _add_bike_rack_row(b, x0, y0, count=8, spacing=0.82, along_x=True, z0=0.02):
    """Stainless steel inverted-U campus bike rack row matching purdue_3rd_west_exterior.png."""
    for i in range(count):
        cx = x0 + (i * spacing if along_x else 0.0)
        cy = y0 + (0.0 if along_x else i * spacing)
        dx = 0.0 if along_x else 0.34
        dy = 0.34 if along_x else 0.0
        b.cyl_z(cx - dx, cy - dy, z0, z0 + 0.78, 0.024, "Stainless", segs=8)
        b.cyl_z(cx + dx, cy + dy, z0, z0 + 0.78, 0.024, "Stainless", segs=8)
        b.cyl_axis((cx - dx, cy - dy, z0 + 0.78), (cx + dx, cy + dy, z0 + 0.78), 0.024, "Stainless", segs=8)


def _add_pole_lamp(b, x, y, z0=0.0, h=4.2):
    """Sleek matte-charcoal pedestrian plaza/courtyard light pole matching dpd_ext_exterior.jpg."""
    b.cyl_z(x, y, z0 + 0.012, z0 + h - 0.048, 0.065, "BronzeFrame", segs=10, r_top=0.048)
    b.cyl_z(x, y, z0 + h - 0.040, z0 + h + 0.232, 0.09, "LightWarm", segs=10)
    b.cyl_z(x, y, z0 + h + 0.240, z0 + h + 0.30, 0.11, "BronzeFrame", segs=10)


def _add_hammock_bay(b, x0, y0, x1, y1, z0=0.02):
    """South Courtyard signature hammock grove bay (2 dark timber posts + sagging canvas hammock)."""
    b.cyl_z(x0, y0, z0, z0 + 1.55, 0.065, "WalnutDark", segs=8)
    b.cyl_z(x1, y1, z0, z0 + 1.55, 0.065, "WalnutDark", segs=8)
    p0 = Vector((x0, y0, z0 + 1.28))
    p1 = Vector((x1, y1, z0 + 1.28))
    d = p1 - p0
    L = d.length
    t = d / L
    side = Vector((-t.y, t.x, 0.0))
    # 6-segment catenary hammock ribbon
    segs = 6
    for i in range(segs):
        u0, u1 = i / segs, (i + 1) / segs
        s0_dip = -0.42 * math.sin(math.pi * u0)
        s1_dip = -0.42 * math.sin(math.pi * u1)
        w0 = 0.14 + 0.38 * math.sin(math.pi * u0)
        w1 = 0.14 + 0.38 * math.sin(math.pi * u1)
        c0 = p0 + d * u0 + Vector((0, 0, s0_dip))
        c1 = p0 + d * u1 + Vector((0, 0, s1_dip))
        # Thin 3D slab segment
        b.quad(c0 - side * w0, c0 + side * w0, c1 + side * w1, c1 - side * w1, "HammockCanvas")
        b.quad(c0 + side * w0 + Vector((0, 0, -0.025)), c0 - side * w0 + Vector((0, 0, -0.025)),
               c1 - side * w1 + Vector((0, 0, -0.025)), c1 + side * w1 + Vector((0, 0, -0.025)), "HammockCanvas")


def _add_patio_table_set(b, cx, cy, z0=0.04, chair_mat="YellowPatio"):
    """Outdoor courtyard dining table with 4 sleek patio chairs (matches dpd_ext_courtyard.jpg!)."""
    b.box_xy(cx - 0.85, cx + 0.85, cy - 0.45, cy + 0.45, z0 + 0.72, z0 + 0.76, "SeatConcrete")
    for dx in (-0.68, 0.68):
        for dy in (-0.34, 0.34):
            b.cyl_z(cx + dx, cy + dy, z0 + 0.010, z0 + 0.710, 0.025, "SteelDark", segs=8)
    for dx in (-0.42, 0.42):
        for dy, back_dy in ((-0.74, -0.92), (0.74, 0.92)):
            b.box_xy(cx + dx - 0.21, cx + dx + 0.21, cy + dy - 0.20, cy + dy + 0.20, z0 + 0.43, z0 + 0.47, chair_mat)
            b.box_xy(cx + dx - 0.21, cx + dx + 0.21, cy + back_dy - 0.025, cy + back_dy + 0.025, z0 + 0.478, z0 + 0.82, chair_mat)
            for lx in (-0.17, 0.17):
                for ly in (-0.16, 0.16):
                    b.cyl_z(cx + dx + lx, cy + dy + ly, z0 + 0.010, z0 + 0.420, 0.016, "SteelDark", segs=6)


def build_exterior_site(b_site):
    """Build complete grounds, NE brick entry plaza, North & South courtyards, bike racks & trees."""
    # 1. Clean perimeter campus apron & sidewalks around all 4 street edges (strictly distinct Z tiers -> 0/0 SAT!)
    # Outer turf lawn mat (Z = -0.060..-0.026)
    b_site.box_xy(-1427.5, -1297.5, -113.5, -3.5, -0.060, -0.026, "LawnTurf")

    # Perimeter concrete public sidewalks along 3rd St (North), McCormick Rd (West), East Dr (East), South Dr (Z = -0.016..0.012)
    b_site.box_xy(-1425.0, -1300.0, -9.8, -5.8, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1425.0, -1420.2, -110.5, -9.84, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1305.4, -1300.0, -110.5, -9.84, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1420.16, -1305.44, -110.5, -106.8, -0.016, 0.012, "ConcreteWalk")

    # 2. HERO NE PUBLIC ENTRY PLAZA (3rd St & East Dr -> Main Lobby 1401, matches dpd_ext_exterior.jpg!)
    # Warm terracotta brick-paver plaza (Z = -0.014..0.018)
    b_site.box_xy(-1324.5, -1305.44, -48.9, -29.3, -0.014, 0.018, "PaverBrick")
    b_site.box_xy(-1317.1, -1305.44, -29.26, -9.84, -0.014, 0.018, "PaverBrick")
    # Concrete seat walls along NE plaza corner (strictly 10mm above paver!)
    b_site.box_xy(-1314.8, -1310.2, -31.8, -30.9, 0.028, 0.54, "SeatConcrete")
    b_site.box_xy(-1319.8, -1315.4, -36.4, -35.5, 0.028, 0.54, "SeatConcrete")
    # Stainless U-loop bike racks along North Wing plaza edge & East Dr
    _add_bike_rack_row(b_site, -1336.5, -31.8, count=10, spacing=0.88, along_x=True, z0=0.028)
    _add_bike_rack_row(b_site, -1306.8, -62.0, count=7, spacing=0.88, along_x=False, z0=0.024)

    # 3. NORTH COURTYARD (between North Wing V11-V12 & Central Bar V3-V4-V5)
    b_site.box_xy(-1348.0, -1324.54, -47.4, -42.6, -0.014, 0.018, "PaverBrick")
    b_site.box_xy(-1397.0, -1324.54, -37.2, -34.2, -0.016, 0.012, "ConcreteWalk")
    b_site.rot_box_xy(-1362.0, -44.2, 0.024, 0.036, 30.0, 2.6, -10.0, "ConcreteWalk")
    # Gravel bioswales (Z = -0.008..0.000) & dark-mulch native beds (strictly disjoint in XY!)
    b_site.box_xy(-1388.0, -1350.0, -49.0, -46.8, -0.008, 0.000, "GravelSwale")
    b_site.box_xy(-1395.0, -1325.0, -33.8, -31.2, -0.018, -0.010, "Mulch")
    b_site.box_xy(-1349.6, -1324.8, -49.0, -48.1, -0.020, -0.012, "Mulch")

    # 4. SOUTH COURTYARD (Private Courtyard: Outdoor Kitchen Patio + Hammock Grove + Bioswale)
    b_site.box_xy(-1368.0, -1334.0, -76.2, -69.2, -0.014, 0.020, "PaverBrick")
    b_site.box_xy(-1398.0, -1328.0, -79.2, -76.5, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1362.0, -1358.8, -85.2, -79.24, -0.016, 0.012, "ConcreteWalk")
    # Meandering gravel bioswale & mulch beds strictly clear of Edge 9 South Wing wall!
    b_site.box_xy(-1396.0, -1332.0, -87.2, -85.4, -0.008, 0.000, "GravelSwale")
    b_site.box_xy(-1399.0, -1327.0, -88.8, -87.4, -0.018, -0.010, "Mulch")
    # Outdoor Kitchen Grill Island (matches dpd_ext_courtyard.jpg & dpd_drone_04_0055.jpg!)
    b_site.box_xy(-1356.5, -1352.0, -74.6, -73.5, 0.030, 0.96, "SeatConcrete", mat_top="QuartzCharcoal")
    b_site.box_xy(-1355.4, -1354.1, -74.35, -73.75, 0.970, 1.18, "Stainless")  # Built-in stainless BBQ grill hood
    b_site.box_xy(-1353.3, -1352.5, -74.30, -73.80, 0.970, 1.01, "Stainless")  # Outdoor prep sink
    for sx in (-1355.8, -1354.6, -1353.4, -1352.4):
        b_site.cyl_z(sx, -75.05, 0.030, 0.68, 0.16, "YellowPatio", segs=10)
    # 3 Yellow & Charcoal Outdoor Courtyard Dining Table Sets
    for tx, ty in ((-1346.5, -73.0), (-1341.0, -73.0), (-1362.5, -73.2)):
        _add_patio_table_set(b_site, tx, ty, z0=0.022)
    # Signature 4-Bay South Courtyard Hammock Grove (matches dpd_ext_courtyard.jpg foreground!)
    b_site.box_xy(-1393.0, -1370.0, -76.2, -72.0, -0.008, 0.018, "PaverBrick")
    for hx in (-1391.0, -1385.5, -1380.0, -1374.5):
        _add_hammock_bay(b_site, hx, -74.2, hx + 4.2, -74.2, z0=0.028)

    # 5. Sleek pedestrian pole lamps across NE Plaza, North Courtyard, South Courtyard & McCormick Rd
    lamps = [
        (-1312.5, -39.0), (-1315.5, -24.0), (-1322.0, -41.5), (-1336.0, -39.5),
        (-1354.0, -42.0), (-1374.0, -45.5), (-1344.0, -77.6), (-1364.0, -77.6),
        (-1384.0, -77.6), (-1421.8, -32.0), (-1421.8, -60.0), (-1421.8, -88.0),
    ]
    for lx, ly in lamps:
        _add_pole_lamp(b_site, lx, ly, z0=0.012, h=4.1)

    # 6. Organic Multi-Cluster Deciduous Trees & Dense Native Shrubs (NE Plaza, Courtyards & Streetscapes)
    trees = [
        # NE Plaza & North Courtyard
        (-1320.2, -45.8, 0.85, 11), (-1329.5, -40.8, 0.92, 12), (-1345.0, -40.2, 0.88, 13),
        (-1366.0, -39.8, 0.95, 14), (-1385.5, -42.5, 1.05, 15), (-1319.0, -31.8, 0.82, 16),
        # South Courtyard
        (-1336.0, -82.8, 0.95, 21), (-1350.0, -83.2, 1.02, 22), (-1372.0, -83.5, 0.92, 23),
        (-1390.0, -83.0, 1.05, 24), (-1382.5, -71.5, 0.85, 25),
        # Streetscape trees along McCormick Rd (West) & 3rd St (North)
        (-1423.2, -22.0, 1.05, 31), (-1423.2, -46.0, 1.10, 32), (-1423.2, -74.0, 1.08, 33), (-1423.2, -96.0, 1.02, 34),
        (-1398.0, -7.8, 0.96, 35), (-1368.0, -7.8, 1.00, 36), (-1338.0, -7.8, 0.94, 37),
    ]
    for tx, ty, sc, sd in trees:
        _add_organic_tree(b_site, tx, ty, z0=0.0, scale=sc, seed=sd)

    # Dense ground-hugging boxwood & flowering shrubs along plaza beds, courtyards & building foundations
    shrubs = []
    # NE Plaza & North Courtyard beds
    for i in range(14):
        shrubs.append((-1326.0 - i * 4.8, -32.2, 0.72, 0.58, 0.58, 100 + i, i % 2 == 0))
    for i in range(12):
        shrubs.append((-1315.0 - i * 5.2, -48.5 - max(0.0, (i - 4) * 0.45), 0.65, 0.52, 0.52, 200 + i, i % 3 == 0))
    # South Courtyard perimeter beds
    for i in range(14):
        shrubs.append((-1331.0 - i * 4.9, -88.2, 0.75, 0.60, 0.62, 300 + i, i % 2 == 0))
    # McCormick Rd & 3rd St foundation mulch strip
    b_site.box_xy(-1420.1, -1417.6, -104.0, -14.2, -0.012, 0.010, "Mulch")
    b_site.box_xy(-1417.0, -1318.0, -12.5, -10.0, -0.012, 0.010, "Mulch")
    for i in range(16):
        shrubs.append((-1418.8, -18.0 - i * 5.3, 0.62, 0.78, 0.56, 400 + i, i % 3 == 0))
    for i in range(16):
        shrubs.append((-1412.0 + i * 5.8, -11.3, 0.76, 0.60, 0.54, 500 + i, i % 2 == 0))
    for sx, sy, rx, ry, h, sd, fl in shrubs:
        _add_organic_shrub(b_site, sx, sy, z0=0.010, rx=rx, ry=ry, h=h, seed=sd, flowers=fl)
