"""Site hardscape, Chauncey Ave walk, brick-ringed trees, shrubs, East lot & basketball hoop."""
from pkt_core import (
    MeshBuilder, X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Y_MID, Z_GROUND,
    add_organic_shrub, add_campus_tree,
)


def build_site(col, root, mats):
    mb = MeshBuilder("PKT_Site_Landscape", mats)

    # 1. Manicured Lawn Pad (West Chauncey front lawn + North/South side yards)
    mb.box(579.20, 601.50, 74.20, 112.40, -0.06, 0.00, "lawn_grass", uv_scale=0.35)

    # 2. West N. Chauncey Ave Public Sidewalk + Straight Entry Walkway meeting Portico Steps!
    mb.box(579.20, 580.95, 74.20, 112.40, -0.02, 0.03, "concrete_walk", uv_scale=0.4)
    mb.box(580.95, 583.82, Y_MID - 1.20, Y_MID + 1.20, -0.01, 0.035, "concrete_walk", uv_scale=0.4)
    # South service walkway from Chauncey to East parking lot & bike rack
    mb.box(580.95, 601.50, 75.80, 77.25, -0.01, 0.03, "concrete_walk", uv_scale=0.4)

    # 3. Red-Brown Mulch Foundation Beds (West front + North/South corners, matches gsv_02!)
    for (by0, by1) in ((Y_S - 0.30, Y_MID - 3.45), (Y_MID + 3.45, Y_N + 0.30)):
        mb.box(585.80, X_W + 0.05, by0, by1, -0.01, 0.05, "mulch_red", uv_scale=0.6)
    mb.box(X_W, X_SE, Y_S - 1.15, Y_S + 0.05, -0.01, 0.05, "mulch_red", uv_scale=0.6)
    mb.box(X_W, X_E, Y_N - 0.05, Y_N + 1.15, -0.01, 0.05, "mulch_red", uv_scale=0.6)

    # 4. Lush Multi-Frond Foundation Shrubs along West Hero Facade & Gables (zero blocking front portico!)
    shrub_pts = [
        (586.85, 79.65, 0.80, 0.98), (586.85, 81.30, 0.78, 0.92), (586.85, 82.90, 0.74, 0.88),
        (586.65, 85.15, 0.82, 1.02), (586.85, 87.45, 0.76, 0.92), (586.85, 89.10, 0.78, 0.96),
        (586.85, 97.80, 0.78, 0.96), (586.85, 99.45, 0.76, 0.92), (586.65, 101.75, 0.82, 1.02),
        (586.85, 104.00, 0.74, 0.88), (586.85, 105.60, 0.78, 0.92), (586.85, 107.25, 0.80, 0.98),
        (590.20, 77.95, 0.72, 0.86), (593.60, 77.95, 0.72, 0.86),
        (590.40, 108.95, 0.74, 0.88), (594.00, 108.95, 0.74, 0.88),
    ]
    for i, (sx, sy, sr, sh) in enumerate(shrub_pts):
        add_organic_shrub(mb, sx, sy, 0.04, r=sr, h=sh, seed=i + 3)

    # 5. Feathery Multi-Branch Campus Trees w/ Circular Brick Tree Rings (placed cleanly off center sightline!)
    # Matches pkt_house_416_chauncey.png (spring blossom tree SW + shade tree NW)
    add_campus_tree(mb, 582.75, 80.40, Z_GROUND, height=5.4, crown_r=1.95, seed=11, blossom=True)
    add_campus_tree(mb, 582.75, 106.40, Z_GROUND, height=6.1, crown_r=2.15, seed=23, blossom=False)
    add_campus_tree(mb, 597.80, 110.60, Z_GROUND, height=5.8, crown_r=2.00, seed=37, blossom=False)

    # 6. East Rear Asphalt Parking Lot + Concrete Curb + Tubular Metal Safety Guardrail + Basketball Hoop (gsv_06!)
    mb.box(601.50, 610.80, 74.20, 112.40, -0.05, 0.02, "asphalt_lot", uv_scale=0.3)
    mb.box(601.35, 601.55, 74.20, 112.40, -0.02, 0.14, "concrete_walk")
    # White parking stall stripes
    for py in (78.5, 81.3, 84.1, 86.9, 102.0, 104.8, 107.6):
        mb.box(604.60, 609.60, py - 0.06, py + 0.06, 0.02, 0.032, "white_trim")
    # Outdoor Basketball Hoop along East parking lot edge (gsv_06!)
    hx, hy = 602.15, 91.80
    mb.cyl(hx, hy, 0.00, 3.05, 0.065, "wrought_iron", segs=12)
    mb.box(hx, hx + 0.72, hy - 0.05, hy + 0.05, 2.95, 3.07, "wrought_iron")
    mb.box(hx + 0.70, hx + 0.76, hy - 0.72, hy + 0.72, 2.78, 3.68, "white_trim")
    mb.box(hx + 0.755, hx + 0.77, hy - 0.28, hy + 0.28, 2.96, 3.36, "upholstery_crimson")
    # Orange rim + white net
    mb.cyl_axis((hx + 0.76, hy, 3.02), (hx + 1.18, hy, 3.02), 0.015, 0.015, "upholstery_crimson", 8)
    mb.cyl(hx + 0.98, hy, 2.66, 3.02, 0.16, "linen_white", segs=14, r_top=0.22)
    # Galvanized tubular safety rail along East curb
    for ry in (86.0, 88.2, 90.4):
        mb.cyl(601.45, ry, 0.14, 1.05, 0.026, "galv_metal", 10)
    mb.cyl_axis((601.45, 86.0, 1.02), (601.45, 90.4, 1.02), 0.026, 0.026, "galv_metal", 10)
    mb.cyl_axis((601.45, 86.0, 0.58), (601.45, 90.4, 0.58), 0.022, 0.022, "galv_metal", 10)

    # 7. South Side Galvanized Metal Bicycle Rack (gsv_03!)
    mb.box(596.35, 598.40, 79.40, 82.80, -0.01, 0.035, "concrete_walk")
    for by in (79.85, 80.55, 81.25, 81.95):
        mb.cyl(597.00, by, 0.03, 0.78, 0.022, "galv_metal", 10)
        mb.cyl(597.80, by, 0.03, 0.78, 0.022, "galv_metal", 10)
        mb.cyl_axis((597.00, by, 0.78), (597.80, by, 0.78), 0.022, 0.022, "galv_metal", 10)

    return mb.finalize(col, root)
