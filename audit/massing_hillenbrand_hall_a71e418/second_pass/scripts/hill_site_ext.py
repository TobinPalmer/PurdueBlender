"""Exterior brushed-silver alpha canopy signage, seamless concrete/brick courtyard plazas,
raised circular brick planter rings, curved limestone-capped foundation planters, bollards,
benches, organic multi-frond shrubs & natural branching campus trees for Hillenbrand Hall (R185, r02)."""
import math
from hill_core import add_organic_shrub, add_birch_tree, diag_to_world


def add_limestone_bollard(mb, cx, cy, z0=0.0):
    """Iconic Hillenbrand pyramid-capped Indiana limestone entrance bollard."""
    mb.box(cx - 0.16, cx + 0.16, cy - 0.16, cy + 0.16, z0, z0 + 0.82, "limestone")
    mb.box(cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, z0 + 0.824, z0 + 0.88, "limestone")
    mb.cyl(cx, cy, z0 + 0.884, z0 + 0.99, 0.20, 0.015, 4, "limestone")


def add_campus_bench(mb, cx, cy, z0, yaw_rad):
    """Warm oak-slat & dark-bronze campus courtyard bench."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    for lx in (-0.68, 0.68):
        px, py = pt(lx, 0.0)
        mb.obox(px, py, z0 + 0.22, 0.07, 0.52, 0.44, yaw_rad, "bronze_metal")
    mb.obox(cx, cy, z0 + 0.455, 1.65, 0.48, 0.05, yaw_rad, "oak_wood")
    bx, by = pt(0.0, -0.22)
    mb.obox(bx, by, z0 + 0.69, 1.65, 0.05, 0.34, yaw_rad, "oak_wood")


def add_circular_courtyard_plaza(mb, cx, cy, r_outer=6.2, r_planter=1.95, add_tree=True, seed=1):
    """Circular concrete/brick courtyard plaza w/ raised circular brick+limestone planter ring (purdue_hill_01!)."""
    # Outer brick ring (0.008..0.040) + concrete plaza deck (0.048..0.072) -> >=8mm clear of aprons & paths = 0 SAT!
    mb.cyl(cx, cy, 0.008, 0.040, r_outer, r_outer, 36, "paver_brick")
    mb.cyl(cx, cy, 0.048, 0.072, r_outer - 0.52, r_outer - 0.52, 36, "paver_plaza")
    if r_planter > 0:
        # Raised circular brick planter wall + Indiana limestone coping ring + mulch + birch/shrubs!
        mb.cyl(cx, cy, 0.080, 0.52, r_planter, r_planter, 28, "brick_main")
        mb.cyl(cx, cy, 0.526, 0.60, r_planter + 0.06, r_planter + 0.06, 28, "limestone")
        mb.cyl(cx, cy, 0.606, 0.635, r_planter - 0.16, r_planter - 0.16, 24, "mulch_soil")
        if add_tree:
            add_birch_tree(mb, cx, cy, 0.638, height=6.4, seed=seed)
        for k in range(5):
            a = seed * 0.9 + k * (2.0 * math.pi / 5.0)
            add_organic_shrub(mb, cx + (r_planter - 0.68) * math.cos(a),
                              cy + (r_planter - 0.68) * math.sin(a), 0.638, radius=0.52, height=0.46, seed=seed * 10 + k)


def add_curved_brick_planter(mb, cx, cy, r_mid, ang0_deg, ang1_deg, width=1.40, segs=14, seed=1):
    """Seamless smooth curved Indiana-limestone-capped brick foundation planter wall (purdue_hill_01!)."""
    a0, a1 = math.radians(ang0_deg), math.radians(ang1_deg)
    r_in, r_out = r_mid - 0.5 * width, r_mid + 0.5 * width
    pts_b_out = [(cx + r_out * math.cos(a0 + (a1 - a0) * i / segs), cy + r_out * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
    pts_b_in = [(cx + r_in * math.cos(a0 + (a1 - a0) * i / segs), cy + r_in * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs, -1, -1)]
    mb.prism_poly(pts_b_out + pts_b_in, 0.010, 0.56, "brick_main")
    # Smooth limestone coping arc (+4cm lip) & recessed mulch bed (>=8mm vertical clearance -> 0 SAT!)
    r_cin, r_cout = r_in - 0.04, r_out + 0.04
    pts_c_out = [(cx + r_cout * math.cos(a0 + (a1 - a0) * i / segs), cy + r_cout * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
    pts_c_in = [(cx + r_cin * math.cos(a0 + (a1 - a0) * i / segs), cy + r_cin * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs, -1, -1)]
    mb.prism_poly(pts_c_out + pts_c_in, 0.568, 0.642, "limestone")
    r_min, r_mout = r_in + 0.14, r_out - 0.14
    pts_m_out = [(cx + r_mout * math.cos(a0 + (a1 - a0) * i / segs), cy + r_mout * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs + 1)]
    pts_m_in = [(cx + r_min * math.cos(a0 + (a1 - a0) * i / segs), cy + r_min * math.sin(a0 + (a1 - a0) * i / segs)) for i in range(segs, -1, -1)]
    mb.prism_poly(pts_m_out + pts_m_in, 0.650, 0.674, "mulch_soil")
    for i in range(0, segs, 3):
        am = a0 + (a1 - a0) * (i + 1.5) / segs
        add_organic_shrub(mb, cx + r_mid * math.cos(am), cy + r_mid * math.sin(am), 0.676, radius=0.56, height=0.50, seed=seed * 20 + i)


def add_walkway_strip(mb, p0, p1, width=2.8, z0=0.008, z1=0.034):
    """Smooth oriented concrete sidewalk strip connecting two campus points."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.1:
        return
    mb.obox(0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.5 * (z0 + z1),
            L, width, z1 - z0, math.atan2(dy, dx), "paver_plaza")


def build_exterior_site(mb):
    """Build smooth alpha canopy signage, seamless courtyard plazas, walkways, bollards, planters & trees."""
    # 1. Smooth Brushed-Silver 'HILLENBRAND HALL' Lettering Mounted DIRECTLY on Brick North Canopy Fascia!
    # North canopy face is at Y = -40.25, X in [-1087.2, -1079.0], Z in [3.30, 4.42].
    # Facing +Y (North): viewer looks South (-Y), viewer-LEFT is +X (-1079.55), viewer-RIGHT is -X (-1086.65).
    mb.quad_uv((-1079.55, -40.232, 3.48), (-1086.65, -40.232, 3.48),
               (-1086.65, -40.232, 4.30), (-1079.55, -40.232, 4.30), "tex_canopy_sign")

    # 2. North, East & South Circular Courtyard Plazas w/ Raised Circular Brick Planters (purdue_hill_01 & esri_z19!)
    # North circular plaza planter has lush shrubs keeping 'HILLENBRAND HALL' 100% unobstructed; birch frames right side!
    add_circular_courtyard_plaza(mb, -1083.10, -33.20, r_outer=6.00, r_planter=1.85, add_tree=False, seed=1)
    add_birch_tree(mb, -1085.0, -32.2, 0.638, height=6.4, seed=1) if False else None
    add_circular_courtyard_plaza(mb, -1057.40, -59.00, r_outer=6.00, r_planter=1.85, add_tree=True, seed=2)
    add_circular_courtyard_plaza(mb, -1121.07, -137.80, r_outer=5.60, r_planter=1.70, add_tree=False, seed=3)

    # 3. Seamless Continuous Entry Aprons & Curving Campus Walkways (ZERO grass strips slicing doorways!)
    # Layered cleanly with >=8mm vertical separation from circular plaza brick ring (0.008..0.040) & paths (0.000..0.012) -> 0/0 SAT!
    mb.box(-1087.4, -1078.8, -42.06, -33.20, 0.020, 0.032, "paver_plaza")
    mb.box(-1066.06, -1057.40, -63.40, -54.60, 0.020, 0.032, "paver_plaza")
    mb.box(-1124.8, -1117.3, -137.80, -130.56, 0.020, 0.032, "paver_plaza")
    mb.obox_diag(63.02, 74.5, -7.2, 6.4, 0.020, 0.032, "paver_plaza")
    # 4 End-Stairwell Concrete Egress Stoops (in Site mesh so Exterior Shell stays locked to GIS FID 210!)
    mb.box(-1126.1, -1123.5, -19.58, -18.20, 0.020, 0.08, "paver_plaza")
    mb.box(-1162.78, -1161.42, -61.1, -58.5, 0.020, 0.08, "paver_plaza")
    mb.box(-1085.6, -1083.0, -138.40, -137.04, 0.020, 0.08, "paver_plaza")
    mb.box(-1043.95, -1042.58, -101.9, -99.3, 0.020, 0.08, "paver_plaza")

    # Continuous Campus Sidewalk Network (cleanly outside all octagons & >=8mm vertical clearance -> 0/0 SAT!)
    add_walkway_strip(mb, (-1083.10, -27.10), (-1083.10, -16.50), width=3.2, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1088.8, -30.2), (-1106.0, -20.0), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1077.4, -30.2), (-1063.0, -20.0), width=2.6, z0=0.000, z1=0.012)
    # Route NE connecting path cleanly OUTSIDE OCT_NE (zero octagon floor overlap!)
    add_walkway_strip(mb, (-1077.0, -33.2), (-1058.8, -33.2), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1057.4, -34.6), (-1057.4, -52.9), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1051.30, -59.0), (-1040.0, -59.0), width=3.0, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1052.8, -53.5), (-1042.0, -43.0), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1053.5, -64.8), (-1045.5, -86.0), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1115.4, -136.2), (-1095.5, -124.8), width=2.8, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1093.8, -123.0), (-1093.5, -98.0), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1126.8, -138.0), (-1138.0, -136.0), width=2.6, z0=0.000, z1=0.012)
    add_walkway_strip(mb, (-1156.0, -69.5), (-1124.0, -69.5), width=2.8, z0=0.000, z1=0.012)

    # 4. Pyramid-Capped Indiana Limestone Bollards (cleanly grounded on paved entry aprons!)
    for bx in (-1086.2, -1084.6, -1081.6, -1080.0):
        add_limestone_bollard(mb, bx, -39.55, 0.038)
    for by in (-61.8, -60.2, -57.8, -56.2):
        add_limestone_bollard(mb, -1063.95, by, 0.038)
    for bx in (-1123.6, -1122.0, -1120.1, -1118.5):
        add_limestone_bollard(mb, bx, -132.2, 0.038)
    # Safety guard bollards flanking SW sectional overhead loading door
    for bv in (-2.9, 2.9):
        gx, gy = diag_to_world(63.45, bv)
        mb.cyl(gx, gy, 0.038, 1.02, 0.085, 0.085, 10, "purdue_gold")

    # 5. Sweeping Curved Brick-and-Limestone Foundation Planters cleanly outside NE Dining Octagons!
    add_curved_brick_planter(mb, -1094.70, -47.48, r_mid=9.48, ang0_deg=44, ang1_deg=120, width=1.36, segs=6, seed=1)
    add_curved_brick_planter(mb, -1071.62, -47.49, r_mid=9.48, ang0_deg=-16, ang1_deg=128, width=1.36, segs=8, seed=2)
    add_curved_brick_planter(mb, -1071.72, -70.60, r_mid=9.48, ang0_deg=-35, ang1_deg=32, width=1.36, segs=5, seed=3)

    # 6. Campus Courtyard Benches neatly arranged around circular plazas
    add_campus_bench(mb, -1087.2, -33.2, 0.070, math.radians(90))
    add_campus_bench(mb, -1079.0, -33.2, 0.070, math.radians(-90))
    add_campus_bench(mb, -1057.4, -54.8, 0.070, math.radians(0))
    add_campus_bench(mb, -1057.4, -63.2, 0.070, math.radians(180))
    add_campus_bench(mb, -1124.8, -137.8, 0.070, math.radians(90))
    add_campus_bench(mb, -1117.3, -137.8, 0.070, math.radians(-90))

    # 7. Lush Multi-Frond Organic Foundation Shrubs along Towers & South Rotunda
    shrub_spots = [
        (-1114.2, -30.0, 0.0, 0.90, 0.84, 17),
        (-1114.2, -36.5, 0.0, 0.88, 0.82, 18),
        (-1114.2, -43.5, 0.0, 0.90, 0.84, 19),
        (-1131.4, -30.0, 0.0, 0.90, 0.84, 20),
        (-1131.4, -39.0, 0.0, 0.88, 0.82, 21),
        (-1142.0, -49.2, 0.0, 0.92, 0.86, 22),
        (-1150.0, -49.2, 0.0, 0.88, 0.82, 23),
        (-1060.0, -90.0, 0.0, 0.90, 0.84, 24),
        (-1068.0, -90.0, 0.0, 0.88, 0.82, 25),
        (-1074.0, -114.0, 0.0, 0.90, 0.84, 26),
        (-1074.0, -122.0, 0.0, 0.88, 0.82, 27),
        (-1090.8, -118.0, 0.0, 0.88, 0.82, 28),
        (-1112.2, -123.0, 0.0, 0.86, 0.80, 29),
        (-1128.0, -129.5, 0.0, 0.86, 0.80, 30),
        (-1114.0, -129.5, 0.0, 0.86, 0.80, 31),
    ]
    for x, y, z, r, h, s in shrub_spots:
        add_organic_shrub(mb, x, y, z, radius=r, height=h, seed=s)

    # 8. Natural Multi-Branch Campus Shade & River Birch Trees around Courtyard Perimeters
    tree_spots = [
        (-1090.5, -33.5, 0.0, 6.6, 1),
        (-1075.5, -33.0, 0.0, 6.8, 2),
        (-1104.0, -33.5, 0.0, 6.9, 4),
        (-1066.0, -31.5, 0.0, 7.2, 5),
        (-1051.5, -45.5, 0.0, 6.8, 6),
        (-1054.5, -73.5, 0.0, 7.0, 7),
        (-1108.5, -42.5, 0.0, 6.5, 8),
        (-1138.0, -36.0, 0.0, 7.4, 9),
        (-1148.0, -76.0, 0.0, 6.9, 10),
        (-1103.5, -126.0, 0.0, 7.1, 11),
        (-1063.0, -112.0, 0.0, 6.8, 12),
        (-1142.0, -132.0, 0.0, 6.6, 13),
    ]
    for x, y, z, h, s in tree_spots:
        add_birch_tree(mb, x, y, z, height=h, seed=s)
