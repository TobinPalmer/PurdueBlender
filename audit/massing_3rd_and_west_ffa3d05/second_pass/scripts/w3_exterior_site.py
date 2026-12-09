"""Site hardscape, NE public entry plaza, North & South courtyards, hammock grove, curved river-rock bioswales & smooth organic foliage for 3rd & West."""
import math
import random
from mathutils import Vector
from w3_config import FOOTPRINT_CCW


def _add_organic_tree(b, x, y, z0=0.0, scale=1.0, seed=1):
    """Lush natural deciduous tree with smooth-shaded overlapping organic foliage clusters anchored directly onto branching limbs (zero floating octahedra!)."""
    rng = random.Random(seed)
    sc = scale * 1.15
    h_trunk = 2.15 * sc
    b.cyl_z(x, y, z0 - 0.010, z0 + h_trunk, 0.11 * sc, "Bark", segs=10, r_top=0.068 * sc)
    # 5 primary upward-spreading limbs + secondary forks anchoring the canopy solidly!
    anchors = [(x, y, z0 + h_trunk + 1.65 * sc), (x, y, z0 + h_trunk + 1.10 * sc)]
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0) + rng.uniform(-0.22, 0.22)
        rad = rng.uniform(0.75, 1.05) * sc
        zt = z0 + h_trunk + rng.uniform(0.85, 1.35) * sc
        tx, ty = x + math.cos(ang) * rad, y + math.sin(ang) * rad
        b.cyl_axis((x, y, z0 + h_trunk * 0.78), (tx, ty, zt), 0.042 * sc, "Bark", segs=7)
        anchors.append((tx, ty, zt))
        # Mid-limb anchor so canopy never has gaps or detached floating clusters
        anchors.append((0.5 * (x + tx), 0.5 * (y + ty), 0.5 * (z0 + h_trunk + zt) + 0.35 * sc))
    mats = ("LeafA", "LeafB", "LeafC")
    # Core inner crown body + 22 tightly overlapping smooth-shaded organic canopy puffs
    b.sphere_cluster(x, y, z0 + h_trunk + 1.35 * sc, 1.18 * sc, 1.15 * sc, 0.92 * sc, "LeafA", subdivs=2, smooth=True)
    for idx in range(22):
        cx, cy, cz = anchors[idx % len(anchors)]
        ox = rng.uniform(-0.38, 0.38) * sc
        oy = rng.uniform(-0.38, 0.38) * sc
        oz = rng.uniform(-0.18, 0.36) * sc
        rx = rng.uniform(0.55, 0.88) * sc
        ry = rng.uniform(0.50, 0.82) * sc
        rz = rng.uniform(0.42, 0.68) * sc
        b.sphere_cluster(cx + ox, cy + oy, cz + oz, rx, ry, rz, mats[idx % 3], subdivs=2, smooth=True, yaw_deg=rng.uniform(0, 180))


def _add_organic_shrub(b, x, y, z0=0.0, rx=0.65, ry=0.55, h=0.62, seed=1, flowers=False):
    """Dense ground-hugging rounded smooth-shaded evergreen/ornamental shrub mound (zero spiky crystal stars!)."""
    rng = random.Random(seed)
    mats = ("LeafA", "LeafB", "LeafC")
    # Central rounded base cushion + 6 tightly overlapping smooth-shaded lobes
    b.sphere_cluster(x, y, z0 + h * 0.42, rx * 0.72, ry * 0.72, h * 0.54, mats[seed % 3], subdivs=2, smooth=True)
    for i in range(6):
        ang = (2.0 * math.pi * i / 6.0) + rng.uniform(-0.25, 0.25)
        rr = rng.uniform(0.32, 0.58)
        px = x + math.cos(ang) * rx * rr
        py = y + math.sin(ang) * ry * rr
        rad_xy = rng.uniform(0.42, 0.56) * max(rx, ry)
        rad_z = h * rng.uniform(0.36, 0.52)
        b.sphere_cluster(px, py, z0 + rad_z * 0.85, rad_xy, rad_xy * 0.92, rad_z, mats[(i + seed) % 3], subdivs=2, smooth=True)
    if flowers:
        for i in range(5):
            ang = (2.0 * math.pi * i / 5.0) + rng.uniform(-0.2, 0.2)
            rr = rng.uniform(0.18, 0.55)
            px = x + math.cos(ang) * rx * rr
            py = y + math.sin(ang) * ry * rr
            b.sphere_cluster(px, py, z0 + h * 0.80, 0.11, 0.11, 0.08, "FlowerCream", subdivs=1, smooth=True)


def _add_curved_bioswale(b, ctrl_pts, width=1.65, seed=1):
    """Meandering grey river-rock stormwater bioswale proud of turf + smooth river cobbles along banks (dpd_ext_courtyard.jpg!)."""
    rng = random.Random(seed)
    n = len(ctrl_pts)
    for i in range(n - 1):
        x0, y0 = ctrl_pts[i]
        x1, y1 = ctrl_pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 0.05:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        # Slightly staggered Z bottom & top per segment (>8mm clear of LawnTurf -0.026 -> 0/0 SAT!)
        z_bot = -0.016 + (i % 2) * 0.007
        z_top = 0.008 + (i % 2) * 0.007
        b.rot_box_xy(mx, my, z_bot, z_top, L - 0.06, width, yaw, "GravelSwale")
        # Smooth rounded river-rock cobbles lining both meandering edges of the bioswale!
        nx, ny = -dy / L, dx / L
        steps = max(2, int(L / 0.95))
        for k in range(steps):
            u = (k + 0.5) / steps
            px, py = x0 + dx * u, y0 + dy * u
            for side in (-1.0, 1.0):
                off = side * (width * 0.44 + rng.uniform(-0.08, 0.08))
                rr = rng.uniform(0.12, 0.20)
                b.sphere_cluster(px + nx * off, py + ny * off, 0.025, rr * 1.15, rr, rr * 0.55,
                                 "SeatConcrete" if (k % 2 == 0) else "GravelSwale", subdivs=1, smooth=True, yaw_deg=rng.uniform(0, 180))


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
    """South Courtyard signature hammock bay: 2 timber posts + steel eye hooks + taut hanging ropes + oak spreader bars + sagging woven canvas bed."""
    b.cyl_z(x0, y0, z0, z0 + 1.58, 0.068, "WalnutDark", segs=10)
    b.cyl_z(x1, y1, z0, z0 + 1.58, 0.068, "WalnutDark", segs=10)
    p0 = Vector((x0, y0, z0 + 1.38))
    p1 = Vector((x1, y1, z0 + 1.38))
    d = p1 - p0
    L = d.length
    t = d / L
    side = Vector((-t.y, t.x, 0.0))
    # Wooden horizontal spreader bars at u = 0.17 and u = 0.83
    u_a, u_b = 0.17, 0.83
    bar_hw = 0.46
    za = z0 + 1.14
    pa = p0 + d * u_a
    pa.z = za
    pb = p0 + d * u_b
    pb.z = za
    b.cyl_axis(pa - side * bar_hw, pa + side * bar_hw, 0.024, "OakLight", segs=8)
    b.cyl_axis(pb - side * bar_hw, pb + side * bar_hw, 0.024, "OakLight", segs=8)
    # Taut braided hanging ropes & steel suspension rings from timber post to spreader bar tips!
    for end_pt, bar_pt in ((p0, pa), (p1, pb)):
        b.cyl_axis(end_pt, end_pt + (bar_pt - end_pt).normalized() * 0.09, 0.022, "SteelDark", segs=8)
        for frac in (-0.92, -0.45, 0.0, 0.45, 0.92):
            b.cyl_axis(end_pt + (bar_pt - end_pt).normalized() * 0.08, bar_pt + side * (bar_hw * frac), 0.008, "BeddingCream", segs=6)
    # Smooth 8-segment catenary woven canvas hammock slung strictly between the two wooden spreader bars!
    segs = 8
    for i in range(segs):
        s0 = i / segs
        s1 = (i + 1) / segs
        c0 = pa.lerp(pb, s0) + Vector((0, 0, -0.34 * math.sin(math.pi * s0)))
        c1 = pa.lerp(pb, s1) + Vector((0, 0, -0.34 * math.sin(math.pi * s1)))
        w0 = bar_hw * (0.96 + 0.10 * math.sin(math.pi * s0))
        w1 = bar_hw * (0.96 + 0.10 * math.sin(math.pi * s1))
        b.quad(c0 - side * w0, c0 + side * w0, c1 + side * w1, c1 - side * w1, "HammockCanvas")
        b.quad(c0 + side * w0 + Vector((0, 0, -0.022)), c0 - side * w0 + Vector((0, 0, -0.022)),
               c1 - side * w1 + Vector((0, 0, -0.022)), c1 + side * w1 + Vector((0, 0, -0.022)), "HammockCanvas")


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
    """Build complete grounds, NE brick entry plaza, North & South courtyards, bioswales, bike racks & smooth organic foliage."""
    # 1. Clean perimeter campus apron & sidewalks around all 4 street edges (strictly distinct Z tiers -> 0/0 SAT!)
    b_site.box_xy(-1427.5, -1297.5, -113.5, -3.5, -0.060, -0.026, "LawnTurf")
    b_site.box_xy(-1425.0, -1300.0, -9.8, -5.8, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1425.0, -1420.2, -110.5, -9.84, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1305.4, -1300.0, -110.5, -9.84, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1420.16, -1305.44, -110.5, -106.8, -0.016, 0.012, "ConcreteWalk")

    # 2. HERO NE PUBLIC ENTRY PLAZA (3rd St & East Dr -> Main Lobby 1401, matches dpd_ext_exterior.jpg!)
    b_site.box_xy(-1324.5, -1305.44, -48.9, -29.3, -0.014, 0.018, "PaverBrick")
    b_site.box_xy(-1317.1, -1305.44, -29.26, -9.84, -0.014, 0.018, "PaverBrick")
    b_site.box_xy(-1314.8, -1310.2, -31.8, -30.9, 0.028, 0.54, "SeatConcrete")
    b_site.box_xy(-1319.8, -1315.4, -36.4, -35.5, 0.028, 0.54, "SeatConcrete")
    # Stainless U-loop bike racks along North Wing plaza edge & East Dr (shrubs shifted strictly clear!)
    _add_bike_rack_row(b_site, -1336.5, -31.8, count=10, spacing=0.88, along_x=True, z0=0.028)
    _add_bike_rack_row(b_site, -1306.8, -62.0, count=7, spacing=0.88, along_x=False, z0=0.024)

    # 3. NORTH COURTYARD (between North Wing V11-V12 & Central Bar V3-V4-V5)
    b_site.box_xy(-1348.0, -1324.54, -47.4, -42.6, -0.014, 0.018, "PaverBrick")
    b_site.box_xy(-1397.0, -1324.54, -37.2, -34.2, -0.016, 0.012, "ConcreteWalk")
    b_site.rot_box_xy(-1362.0, -44.2, 0.024, 0.036, 30.0, 2.6, -10.0, "ConcreteWalk")
    # Meandering North Courtyard river-rock bioswale proud of lawn turf (clear of concrete walks!)
    _add_curved_bioswale(b_site, [
        (-1392.0, -50.2), (-1382.0, -49.2), (-1372.0, -48.6), (-1361.0, -49.6), (-1351.0, -48.4)
    ], width=1.65, seed=71)
    b_site.box_xy(-1395.0, -1325.0, -33.8, -31.2, -0.018, -0.010, "Mulch")
    b_site.box_xy(-1349.6, -1324.8, -49.0, -48.1, -0.020, -0.012, "Mulch")

    # 4. SOUTH COURTYARD (Private Courtyard: Outdoor Kitchen Patio + Hammock Grove + Curved River-Rock Bioswale)
    b_site.box_xy(-1368.0, -1334.0, -76.2, -69.2, -0.014, 0.020, "PaverBrick")
    b_site.box_xy(-1398.0, -1328.0, -79.2, -76.5, -0.016, 0.012, "ConcreteWalk")
    b_site.box_xy(-1362.0, -1358.8, -83.2, -79.24, -0.016, 0.012, "ConcreteWalk")
    # Winding curved grey river-rock bioswale along South Courtyard lawn (dpd_drone_03_0048.jpg, dpd_ext_courtyard.jpg!)
    _add_curved_bioswale(b_site, [
        (-1395.0, -84.2), (-1384.0, -85.6), (-1372.0, -84.0), (-1358.0, -85.5), (-1345.0, -84.2), (-1333.0, -85.4)
    ], width=1.80, seed=82)
    b_site.box_xy(-1399.0, -1327.0, -88.8, -87.4, -0.018, -0.010, "Mulch")
    # Outdoor Kitchen Grill Island (matches dpd_ext_courtyard.jpg & dpd_drone_04_0055.jpg!)
    b_site.box_xy(-1356.5, -1352.0, -74.6, -73.5, 0.030, 0.96, "SeatConcrete", mat_top="QuartzCharcoal")
    b_site.box_xy(-1355.4, -1354.1, -74.35, -73.75, 0.970, 1.18, "Stainless")
    b_site.box_xy(-1353.3, -1352.5, -74.30, -73.80, 0.970, 1.01, "Stainless")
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

    # 6. Lush Smooth-Shaded Multi-Cluster Deciduous Trees & Rounded Shrubs (NE Plaza, Courtyards & Streetscapes)
    trees = [
        (-1320.2, -45.8, 0.85, 11), (-1329.5, -40.8, 0.92, 12), (-1345.0, -40.2, 0.88, 13),
        (-1366.0, -39.8, 0.95, 14), (-1385.5, -42.5, 1.05, 15), (-1319.0, -31.8, 0.82, 16),
        (-1336.0, -81.6, 0.95, 21), (-1350.0, -82.0, 1.02, 22), (-1372.0, -81.8, 0.92, 23),
        (-1390.0, -81.6, 1.05, 24), (-1382.5, -71.2, 0.85, 25),
        (-1423.2, -22.0, 1.05, 31), (-1423.2, -46.0, 1.10, 32), (-1423.2, -74.0, 1.08, 33), (-1423.2, -96.0, 1.02, 34),
        (-1398.0, -7.8, 0.96, 35), (-1368.0, -7.8, 1.00, 36), (-1338.0, -7.8, 0.94, 37),
    ]
    for tx, ty, sc, sd in trees:
        _add_organic_tree(b_site, tx, ty, z0=0.0, scale=sc, seed=sd)

    shrubs = []
    # NE Plaza & North Courtyard beds — strictly SKIP bike-rack span X=[-1338.0..-1327.0] so ZERO bike-rack collision!
    for i in range(14):
        sx = -1326.0 - i * 4.8
        if -1338.2 <= sx <= -1327.0:
            continue
        shrubs.append((sx, -32.2, 0.72, 0.58, 0.58, 100 + i, i % 2 == 0))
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
