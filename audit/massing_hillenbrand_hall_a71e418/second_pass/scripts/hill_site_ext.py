"""Exterior 3D dimensional signage, circular brick/limestone courtyard plazas, bollards,
benches, walkways, organic multi-frond shrubs & river birch trees for Hillenbrand Hall (R185)."""
import math
from hill_core import add_organic_shrub, add_birch_tree, diag_to_world

# Clean geometric stroke definitions for 3D brushed-silver uppercase letters (normalized 0..1 x 0..1)
_GLYPHS = {
    "H": [(0.0, 0.0, 0.20, 1.0), (0.80, 0.0, 1.0, 1.0), (0.22, 0.42, 0.78, 0.58)],
    "I": [(0.39, 0.16, 0.61, 0.84), (0.14, 0.0, 0.86, 0.14), (0.14, 0.86, 0.86, 1.0)],
    "L": [(0.0, 0.0, 0.20, 1.0), (0.22, 0.0, 0.92, 0.16)],
    "E": [(0.0, 0.0, 0.20, 1.0), (0.22, 0.0, 0.94, 0.16), (0.22, 0.43, 0.82, 0.57), (0.22, 0.84, 0.94, 1.0)],
    "N": [(0.0, 0.0, 0.18, 1.0), (0.82, 0.0, 1.0, 1.0)],
    "B": [(0.0, 0.0, 0.20, 1.0), (0.22, 0.0, 0.78, 0.15), (0.22, 0.43, 0.78, 0.57), (0.22, 0.85, 0.78, 1.0), (0.80, 0.15, 0.96, 0.43), (0.80, 0.57, 0.94, 0.85)],
    "R": [(0.0, 0.0, 0.20, 1.0), (0.22, 0.84, 0.78, 1.0), (0.22, 0.46, 0.78, 0.60), (0.80, 0.60, 0.96, 0.84)],
    "A": [(0.22, 0.30, 0.78, 0.44)],
    "D": [(0.0, 0.0, 0.20, 1.0), (0.22, 0.0, 0.78, 0.16), (0.22, 0.84, 0.78, 1.0), (0.80, 0.16, 0.98, 0.84)],
    " ": [],
}


def _add_angled_stroke_north(mb, x0, z0, x1, z1, y_back, depth, thick, mat):
    """Smooth angled 3D bar in the XZ plane for crisp N, A, R diagonal letter strokes."""
    cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz)
    ang = math.atan2(dz, dx)
    mb.leaf_frond(cx, y_back + 0.5 * depth, cz, L, depth, thick, 0.0, -ang, 0.0, mat)


def add_3d_text_north(mb, text, cx, y_face, z_bot, char_h=0.40, char_w=0.28, spacing=0.09, depth=0.065):
    """Build crisp 3D brushed-silver dimensional lettering on a sleek dark-bronze fascia bar facing +Y.
    When viewed from North looking South (-Y), screen-left is +X and screen-right is -X."""
    total_w = len(text) * char_w + max(0, len(text) - 1) * spacing
    x_left_edge = cx + 0.5 * total_w
    mb.box(cx - 0.5 * total_w - 0.30, cx + 0.5 * total_w + 0.30, y_face + 0.010, y_face + 0.032,
           z_bot - 0.11, z_bot + char_h + 0.11, "bronze_metal")
    yb = y_face + 0.042
    for idx, ch in enumerate(text):
        x_ch_left = x_left_edge - idx * (char_w + spacing)
        for u0, v0, u1, v1 in _GLYPHS.get(ch, []):
            xa = x_ch_left - u1 * char_w
            xb = x_ch_left - u0 * char_w
            mb.box(xa, xb, yb, yb + depth, z_bot + v0 * char_h, z_bot + v1 * char_h, "brushed_silver")
        # Smooth angled diagonal strokes for N, A, R (zero pixel stair-stepping!)
        if ch == "N":
            _add_angled_stroke_north(mb, x_ch_left - 0.20 * char_w, z_bot + 0.90 * char_h,
                                     x_ch_left - 0.80 * char_w, z_bot + 0.10 * char_h, yb, depth, 0.15 * char_w, "brushed_silver")
        elif ch == "R":
            _add_angled_stroke_north(mb, x_ch_left - 0.52 * char_w, z_bot + 0.44 * char_h,
                                     x_ch_left - 0.90 * char_w, z_bot + 0.03 * char_h, yb, depth, 0.17 * char_w, "brushed_silver")
        elif ch == "A":
            _add_angled_stroke_north(mb, x_ch_left - 0.08 * char_w, z_bot + 0.02 * char_h,
                                     x_ch_left - 0.44 * char_w, z_bot + 0.96 * char_h, yb, depth, 0.16 * char_w, "brushed_silver")
            _add_angled_stroke_north(mb, x_ch_left - 0.56 * char_w, z_bot + 0.96 * char_h,
                                     x_ch_left - 0.92 * char_w, z_bot + 0.02 * char_h, yb, depth, 0.16 * char_w, "brushed_silver")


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


def add_circular_courtyard_plaza(mb, cx, cy, r_outer=6.0):
    """Circular raised-brick & Indiana-limestone-capped courtyard plaza (verified on Esri z19)."""
    # Outer brick ring + inner concrete paver plaza (stacked subtly for crisp architectural step)
    mb.cyl(cx, cy, 0.008, 0.042, r_outer, r_outer, 32, "paver_brick")
    mb.cyl(cx, cy, 0.048, 0.076, r_outer - 0.55, r_outer - 0.55, 32, "paver_plaza")
    mb.cyl(cx, cy, 0.082, 0.098, 1.45, 1.45, 24, "paver_brick")


def build_exterior_site(mb):
    """Build 3D canopy signage, circular courtyard plazas, sidewalks, bollards, benches & foliage."""
    # 1. 3D Brushed-Silver Dimensional Lettering 'HILLENBRAND HALL' on North Entrance Canopy!
    # North canopy face is at Y = -40.25, X in [-1087.2, -1079.0], Z in [3.30, 4.42]
    add_3d_text_north(mb, "HILLENBRAND HALL", -1083.10, -40.25, 3.64, char_h=0.44, char_w=0.30, spacing=0.09, depth=0.055)

    # 2. North & East Circular Courtyard Plazas (verified in esri_z19_hill_aerial.jpg!)
    add_circular_courtyard_plaza(mb, -1083.10, -34.20, r_outer=5.40)
    add_circular_courtyard_plaza(mb, -1058.40, -59.00, r_outer=5.40)

    # Connecting paved walkways cleanly outside octagon edges
    mb.box(-1086.2, -1080.0, -40.24, -39.70, 0.008, 0.042, "paver_plaza")
    mb.box(-1066.08, -1063.90, -62.2, -55.8, 0.008, 0.042, "paver_plaza")
    mb.box(-1103.5, -1062.0, -28.4, -25.8, 0.008, 0.040, "paver_plaza")
    mb.box(-1052.8, -1050.2, -88.0, -34.0, 0.008, 0.040, "paver_plaza")
    # South Rotunda approach plaza cleanly south of Y=-130.6 octagon face!
    mb.cyl(-1121.07, -135.8, 0.008, 0.042, 4.6, 4.6, 28, "paver_plaza")
    mb.obox_diag(63.1, 69.5, -4.5, 4.5, 0.008, 0.042, "paver_plaza")

    # 3. Pyramid-Capped Indiana Limestone Bollards (verified in purdue_hill_01_hillenbrand_exterior.jpg!)
    for bx in (-1086.2, -1084.6, -1081.6, -1080.0):
        add_limestone_bollard(mb, bx, -39.55, 0.04)
    for by in (-61.8, -60.2, -57.8, -56.2):
        add_limestone_bollard(mb, -1063.95, by, 0.04)
    for bx in (-1123.6, -1121.8, -1120.2, -1118.4):
        add_limestone_bollard(mb, bx, -131.6, 0.035)

    # 4. Limestone-Capped Brick Planter Walls & Mulch Beds framing North & East Entries
    for px0, px1, py0, py1 in [
        (-1090.0, -1087.3, -40.8, -39.1),
        (-1078.9, -1076.2, -40.8, -39.1),
        (-1065.6, -1063.9, -65.2, -62.8),
        (-1065.6, -1063.9, -55.2, -52.8),
    ]:
        mb.box(px0, px1, py0, py1, 0.008, 0.56, "brick_main")
        mb.box(px0 - 0.04, px1 + 0.04, py0 - 0.04, py1 + 0.04, 0.564, 0.64, "limestone")
        mb.box(px0 + 0.16, px1 - 0.16, py0 + 0.16, py1 - 0.16, 0.644, 0.67, "mulch_soil")

    # 5. Campus Courtyard Benches
    add_campus_bench(mb, -1086.8, -34.2, 0.068, math.radians(90))
    add_campus_bench(mb, -1079.4, -34.2, 0.068, math.radians(-90))
    add_campus_bench(mb, -1058.4, -55.2, 0.068, math.radians(0))
    add_campus_bench(mb, -1058.4, -62.8, 0.068, math.radians(180))
    add_campus_bench(mb, -1124.2, -135.2, 0.035, math.radians(90))
    add_campus_bench(mb, -1117.9, -135.2, 0.035, math.radians(-90))

    # 6. Lush Multi-Frond Organic Foundation Shrubs (ZERO geometric spheres!)
    shrub_spots = [
        # Planter bed shrubs (elevated z=0.67)
        (-1088.9, -39.9, 0.67, 0.68, 0.66, 1),
        (-1077.4, -39.9, 0.67, 0.68, 0.66, 2),
        (-1064.7, -64.4, 0.67, 0.68, 0.66, 3),
        (-1064.7, -53.6, 0.67, 0.68, 0.66, 4),
        # Ground-level foundation shrubs wrapping NE Dining Octagons
        (-1098.8, -38.8, 0.0, 0.85, 0.80, 5),
        (-1094.7, -38.6, 0.0, 0.88, 0.84, 6),
        (-1090.6, -38.8, 0.0, 0.82, 0.78, 7),
        (-1075.5, -38.8, 0.0, 0.86, 0.82, 8),
        (-1071.6, -38.6, 0.0, 0.90, 0.86, 9),
        (-1067.6, -38.8, 0.0, 0.84, 0.78, 10),
        (-1062.8, -43.8, 0.0, 0.88, 0.84, 11),
        (-1062.6, -47.5, 0.0, 0.92, 0.88, 12),
        (-1062.8, -51.0, 0.0, 0.82, 0.76, 13),
        (-1062.8, -66.8, 0.0, 0.85, 0.80, 14),
        (-1062.6, -70.6, 0.0, 0.90, 0.84, 15),
        (-1062.8, -74.5, 0.0, 0.84, 0.78, 16),
        # NW & SE Tower foundation hedges
        (-1114.2, -32.0, 0.0, 0.92, 0.86, 17),
        (-1114.2, -38.0, 0.0, 0.88, 0.82, 18),
        (-1114.2, -44.0, 0.0, 0.90, 0.84, 19),
        (-1131.4, -32.0, 0.0, 0.90, 0.84, 20),
        (-1131.4, -40.0, 0.0, 0.88, 0.82, 21),
        (-1142.0, -49.2, 0.0, 0.92, 0.86, 22),
        (-1150.0, -49.2, 0.0, 0.88, 0.82, 23),
        (-1060.0, -90.0, 0.0, 0.90, 0.84, 24),
        (-1068.0, -90.0, 0.0, 0.88, 0.82, 25),
        (-1074.0, -114.0, 0.0, 0.90, 0.84, 26),
        (-1074.0, -122.0, 0.0, 0.88, 0.82, 27),
        (-1090.8, -118.0, 0.0, 0.88, 0.82, 28),
        # South Rotunda foundation shrubs
        (-1112.2, -123.0, 0.0, 0.85, 0.80, 29),
        (-1125.5, -131.5, 0.0, 0.86, 0.82, 30),
    ]
    for x, y, z, r, h, s in shrub_spots:
        add_organic_shrub(mb, x, y, z, radius=r, height=h, seed=s)

    # 7. Multi-Trunk Campus River Birch & Shade Trees (matching purdue_hill_01 & esri_z19!)
    birch_spots = [
        (-1096.0, -33.2, 0.0, 6.8, 1),
        (-1070.2, -33.0, 0.0, 7.2, 2),
        (-1057.2, -45.5, 0.0, 6.6, 3),
        (-1057.0, -72.5, 0.0, 7.0, 4),
        (-1108.0, -36.5, 0.0, 6.5, 5),
        (-1136.5, -36.0, 0.0, 7.4, 6),
        (-1148.0, -72.0, 0.0, 6.9, 7),
        (-1104.0, -128.0, 0.0, 7.1, 8),
        (-1065.0, -112.0, 0.0, 6.8, 9),
        (-1138.0, -134.0, 0.0, 6.6, 10),
    ]
    for x, y, z, h, s in birch_spots:
        add_birch_tree(mb, x, y, z, height=h, seed=s)
