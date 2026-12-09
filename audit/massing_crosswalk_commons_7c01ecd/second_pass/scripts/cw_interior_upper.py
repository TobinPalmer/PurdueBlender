"""Level 2 Showcase Interiors (Mezzanine Overlook above 2-Story Great Room, Secured Corridor,
Showcase 4BR/2BA Apartment Living & Full Kitchen, Furnished Student Bedroom, Tiled Suite Bath,
and Complete Furnished L2 Suites) + Levels 3 & 4 Watertight Slabs & Pier-Aligned Partitions
for Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`).
"""

import math
from cw_core import (
    Z_L2, Z_L2_TOP, Z_L2_CEIL, Z_L3, Z_L3_TOP, Z_L3_CEIL, Z_L4, Z_L4_TOP, Z_L4_CEIL,
)
from cw_mesh import (
    add_area_light, add_baseboard, add_curved_chair, add_sofa, add_troffer, build_partition,
)
from cw_interior_l1 import _add_furn_bedroom_unit


def build_upper_levels(col, root, b_l2, b_l2_ceil, b_l34):
    """Build Level 2 (isolated in b_l2/b_l2_ceil for crystal-clear L1 & L2 cutaways)
    and Levels 3 & 4 (isolated in b_l34 for zero see-through windows & zero L2 shadows!).
    """
    z2 = Z_L2_TOP

    # -----------------------------------------------------------------------
    # 1. LEVEL 2 FLOOR SLABS & CEILINGS (strictly inside 14-vertex footprint — ZERO West SW notch protrusion!
    #    Leaves u=16.0..28.4, v=-7.7..1.85 OPEN for 2-Story Great Room Mezzanine void!)
    # -----------------------------------------------------------------------
    b_l2.box(-28.20, 4.80, -8.60, -1.20, Z_L2, z2, "wood_plank")      # West South L2 Suites (inset >=0.22 m!)
    b_l2.box(-28.20, 4.80, -1.16, 1.46, Z_L2, z2, "carpet_pat")       # West L2 Corridor
    b_l2.box(0.45, 4.80, 1.50, 6.80, Z_L2, z2, "tile_floor")          # L2 Suite Bathroom (frosted North window!)
    b_l2.box(-28.20, 0.40, 1.50, 6.80, Z_L2, z2, "wood_plank")        # West North L2 Suites
    b_l2.box(-31.75, -28.25, -5.05, 6.75, Z_L2, z2, "concrete")       # West Stairwell L2 Landing (strictly inside!)
    b_l2.box(4.84, 15.95, -7.72, 1.85, Z_L2, z2, "wood_plank")        # L2 Showcase Apt Living & Kitchen!
    b_l2.box(4.84, 28.42, 1.90, 4.45, Z_L2, z2, "carpet_pat")         # East L2 Corridor & Mezzanine Overlook!
    b_l2.box(4.84, 28.42, 4.50, 8.50, Z_L2, z2, "wood_plank")         # East North L2 Suites & Elevator Lobby
    b_l2.box(28.45, 31.35, -2.70, 6.80, Z_L2, z2, "concrete")         # East Stairwell L2 Landing (seals int_09 left!)

    # Unified non-overlapping L2 Ceilings (strictly >=0.22 m inside 14-vertex exterior walls — ZERO SW corner specks!)
    b_l2_ceil.box(-28.20, 4.82, -8.60, 6.82, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")
    b_l2_ceil.box(-31.75, -28.25, -5.05, 6.75, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")
    b_l2_ceil.box(4.86, 15.95, -7.72, 8.56, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")
    b_l2_ceil.box(16.00, 28.45, 1.90, 8.56, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")

    # -----------------------------------------------------------------------
    # 2. L2 MEZZANINE OVERLOOK BALCONY & SECURED CORRIDOR (u=16.0..23.4, v=1.90..4.45, cw_web_08/13/15!)
    # Open cherry-wood & stainless horizontal cable railing looking straight down into 2-Story Great Room!
    # -----------------------------------------------------------------------
    b_l2.box(16.0, 23.4, 1.92, 2.04, z2 + 1.02, z2 + 1.09, "cherry_wood")
    for pu in (16.1, 17.9, 19.7, 21.5, 23.3):
        b_l2.cylinder_z(pu, 1.98, z2 + 0.02, z2 + 1.00, 0.026, "steel_dark", segs=8)
    for rz in (0.22, 0.42, 0.62, 0.82):
        b_l2.pipe((16.1, 1.98, z2 + rz), (23.3, 1.98, z2 + rz), 0.008, "chrome", segs=6)
    # West & East L2 Corridor Partitions + Brushed-Steel Elevator Bank + Framed Art + EXIT Sign!
    build_partition(b_l2, "V", -1.20, -28.4, 4.8, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[(-2.2, -0.4), (-12.0, -10.4), (-22.0, -20.4)], mat="plaster_cream")
    build_partition(b_l2, "V", 1.48, -28.4, 4.8, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[(1.8, 3.2), (-4.0, -2.4), (-14.0, -12.4), (-24.0, -22.4)], mat="plaster_cream")
    build_partition(b_l2, "V", 1.88, 4.92, 15.86, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[(9.2, 10.6)], mat="plaster_cream")  # Solid L2 Apt North Wall!
    build_partition(b_l2, "V", 4.48, 4.9, 28.3, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[(7.5, 9.0), (17.5, 19.0)], mat="plaster_cream")
    build_partition(b_l2, "U", 4.82, -7.7, 8.5, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[(-0.6, 1.1)], mat="plaster_cream")
    build_partition(b_l2, "U", 15.95, -7.7, 1.85, z2 + 0.02, Z_L2_CEIL + 0.04, doors=[], mat="plaster_cream")
    # Closed Cherry Secured Apartment Suite Doors along West L2 Corridor (zero dark open voids in int_12!)
    for d0, d1, dv_p in [(-22.0, -20.4, -1.20), (-12.0, -10.4, -1.20), (-24.0, -22.4, 1.48), (-14.0, -12.4, 1.48), (-4.0, -2.4, 1.48)]:
        b_l2.box(d0 + 0.08, d1 - 0.08, dv_p - 0.028, dv_p + 0.028, z2 + 0.03, z2 + 2.06, "cherry_wood")
        hb_v = (dv_p + 0.05) if dv_p < 0 else (dv_p - 0.05)
        b_l2.pipe((d1 - 0.24, hb_v, z2 + 0.98), (d1 - 0.36, hb_v, z2 + 0.98), 0.014, "chrome", segs=6)
    # 3D Concrete Stair Treads inside West & East L2 Stairwells
    for ks in range(8):
        b_l2.box(-31.5, -28.9, -4.4 + ks * 0.36, -4.08 + ks * 0.36, z2 + 0.02 + ks * 0.19, z2 + 0.19 + ks * 0.19, "concrete")
        b_l2.box(28.7, 31.1, -2.0 + ks * 0.36, -1.68 + ks * 0.36, z2 + 0.02 + ks * 0.19, z2 + 0.19 + ks * 0.19, "concrete")
    # Elevator doors & glowing EXIT sign on corridor side of East L2 Hallway (strictly >=20 mm clear of v=4.48 partition!)
    b_l2.box(24.0, 26.2, 4.30, 4.39, z2 + 0.02, z2 + 2.15, "chrome")
    b_l2.sign_on_wall("-V", 25.1, 4.38, z2 + 2.38, 0.52, 0.24, "CW_Sign_Exit", frame_mat="steel_dark")
    b_l2.sign_on_wall("-V", 14.0, 4.40, z2 + 1.75, 1.35, 0.90, "CW_Sign_Art", frame_mat="cherry_wood")
    # Solid North corridor wall art (clear of ALL doorways — removed floating doorway painting at u=4.72!) + Continuous Corridor Baseboards!
    b_l2.sign_on_wall("-V", -8.2, 1.40, z2 + 1.72, 1.35, 0.90, "CW_Sign_ArtCampus", frame_mat="cherry_wood")
    for a0, a1 in [(-20.3, -12.1), (-10.3, -2.3), (-0.3, 4.65)]:
        add_baseboard(b_l2, "V", -1.13, a0, a1, z2, "cherry_wood", side=1)
    for a0, a1 in [(-22.3, -14.1), (-12.3, -4.1), (-2.3, 1.7), (3.3, 4.65)]:
        add_baseboard(b_l2, "V", 1.41, a0, a1, z2, "cherry_wood", side=-1)
    for lu in (-22.0, -11.0, 0.0, 10.5, 20.0):
        lv = 0.14 if lu < 4.5 else 3.20
        add_troffer(b_l2_ceil, col, root, f"L_Corr2_{int(lu)}", lu, lv, Z_L2_CEIL, 0.58, 1.20, 200.0)

    # -----------------------------------------------------------------------
    # 3. L2 SHOWCASE 4BR/2BA APARTMENT LIVING ROOM & FULL KITCHEN (u=5.0..15.8, v=-7.6..1.8!)
    # -----------------------------------------------------------------------
    # Plush Living Room Lounge (West half u=5.4..10.4, facing South curtain wall + media TV on East wall!)
    add_sofa(b_l2, 7.6, -5.8, z2, length=2.20, yaw=0.0, mat="leather_brown", pillow_mat="fabric_teal")
    add_sofa(b_l2, 5.8, -3.6, z2, length=1.05, yaw=-math.pi * 0.5, mat="fabric_cream", pillow_mat="fabric_rust")
    b_l2.box(6.8, 8.4, -4.4, -3.5, z2 + 0.42, z2 + 0.47, "cherry_wood")
    for lu in (6.92, 8.28):
        for lv in (-4.28, -3.62):
            b_l2.cylinder_z(lu, lv, z2 + 0.02, z2 + 0.40, 0.028, "walnut", segs=8)
    # Articulated Walnut TV Media Console (toe-kick, Shaker side doors + pulls, center media shelf!) + Unclipped Smart TV!
    b_l2.box(6.55, 9.05, 1.18, 1.76, z2 + 0.02, z2 + 0.08, "steel_dark")
    b_l2.box(6.50, 9.10, 1.15, 1.76, z2 + 0.10, z2 + 0.58, "walnut")
    b_l2.box(6.46, 9.14, 1.12, 1.77, z2 + 0.60, z2 + 0.64, "walnut")
    for du0, du1 in [(6.58, 7.36), (8.24, 9.02)]:
        b_l2.box(du0, du1, 1.105, 1.132, z2 + 0.14, z2 + 0.54, "cherry_wood")
        b_l2.box(0.5 * (du0 + du1) - 0.06, 0.5 * (du0 + du1) + 0.06, 1.072, 1.088, z2 + 0.34, z2 + 0.38, "chrome")
    b_l2.box(7.44, 8.16, 1.105, 1.132, z2 + 0.16, z2 + 0.52, "basin_dark")     # Open recessed center media niche
    b_l2.box(7.52, 8.08, 1.058, 1.086, z2 + 0.22, z2 + 0.29, "steel_dark")     # Streaming console box (19 mm clear!)
    b_l2.box(6.5, 9.6, -3.30, -0.80, z2 + 0.015, z2 + 0.032, "carpet_pat")     # Cozy Living Area Rug (clear of legs!)
    b_l2.box(7.55, 8.05, 1.32, 1.62, z2 + 0.66, z2 + 0.684, "steel_dark")
    b_l2.box(7.75, 7.85, 1.44, 1.50, z2 + 0.672, z2 + 0.82, "steel_dark")
    b_l2.box(6.90, 8.70, 1.42, 1.50, z2 + 0.74, z2 + 1.72, "steel_dark")
    b_l2.quad_uv((6.95, 1.40, z2 + 0.78), (8.65, 1.40, z2 + 0.78), (8.65, 1.40, z2 + 1.68), (6.95, 1.40, z2 + 1.68), "CW_Sign_Monitor")
    # Continuous L2 Apartment Living/Kitchen Baseboards (0/0 SAT!)
    add_baseboard(b_l2, "V", 1.81, 4.92, 6.42, z2, "cherry_wood", side=-1)
    add_baseboard(b_l2, "U", 15.88, -7.50, -0.65, z2, "cherry_wood", side=-1)
    # Full Student Apartment Kitchen (East half u=11.0..15.7, strictly clear of v=1.88 partition!): Cabinets, Range, Microwave, Fridge, Sink!
    b_l2.box(11.0, 15.7, 1.08, 1.76, z2 + 0.02, z2 + 0.12, "steel_dark")
    b_l2.box(11.0, 15.7, 1.05, 1.76, z2 + 0.14, z2 + 0.86, "cherry_wood")
    b_l2.box(10.95, 15.75, 1.00, 1.77, z2 + 0.88, z2 + 0.94, "granite")
    # Articulated Base Cabinet Shaker Doors + Brushed-Chrome Bar Pulls + Stainless Oven Front w/ Black Glass Door!
    for kc in range(4):
        cu0 = 11.1 + kc * 1.12
        if kc == 2:
            # 30" Stainless Range Oven Door w/ Black Window & Chrome Bar Handle!
            b_l2.box(cu0 + 0.04, cu0 + 1.00, 0.995, 1.032, z2 + 0.18, z2 + 0.82, "chrome")
            b_l2.box(cu0 + 0.16, cu0 + 0.88, 0.960, 0.978, z2 + 0.34, z2 + 0.66, "basin_dark")
            b_l2.box(cu0 + 0.14, cu0 + 0.90, 0.942, 0.960, z2 + 0.72, z2 + 0.76, "chrome")
        else:
            b_l2.box(cu0 + 0.04, cu0 + 1.00, 1.005, 1.032, z2 + 0.18, z2 + 0.82, "cherry_wood")
            b_l2.box(cu0 + 0.84, cu0 + 0.88, 0.965, 0.985, z2 + 0.60, z2 + 0.76, "chrome")
    # Countertop Stainless Microwave + Recessed Subway Backsplash + Upper Cabinets!
    b_l2.box(11.15, 11.78, 1.18, 1.62, z2 + 0.96, z2 + 1.28, "chrome")
    b_l2.box(11.20, 11.62, 1.145, 1.162, z2 + 1.00, z2 + 1.24, "basin_dark")
    b_l2.box(11.0, 15.7, 1.70, 1.76, z2 + 0.96, z2 + 1.58, "subway_tile")
    for kc in range(4):
        cu0 = 11.1 + kc * 1.12
        b_l2.box(cu0, cu0 + 1.04, 1.36, 1.76, z2 + 1.62, z2 + 2.38, "cherry_wood")
        b_l2.box(cu0 + 0.88, cu0 + 0.92, 1.31, 1.34, z2 + 1.70, z2 + 1.88, "chrome")
    b_l2.sign_on_wall("-U", 15.84, -3.2, z2 + 1.72, 1.65, 1.10, "CW_Sign_Art", frame_mat="cherry_wood")
    # Stainless Dual-Door Fridge (u=14.8..15.7, v=-0.6..0.8) + 4-Burner Electric Range & Sink on counter!
    b_l2.box(14.85, 15.75, -0.55, 0.75, z2 + 0.02, z2 + 2.02, "chrome")
    b_l2.box(14.80, 14.83, -0.05, 0.05, z2 + 0.65, z2 + 1.55, "steel_dark")
    # Recessed sink & gooseneck faucet at u=12.4
    b_l2.box(12.0, 12.8, 1.18, 1.62, z2 + 0.96, z2 + 0.98, "basin_dark")
    b_l2.pipe((12.4, 1.66, z2 + 0.96), (12.4, 1.66, z2 + 1.24), 0.015, "chrome", segs=8)
    b_l2.pipe((12.4, 1.66, z2 + 1.24), (12.4, 1.44, z2 + 1.18), 0.013, "chrome", segs=8)
    # 4-Burner Stove cooktop at u=14.0
    b_l2.box(13.55, 14.45, 1.12, 1.68, z2 + 0.96, z2 + 0.99, "steel_dark")
    for bu_b in (13.78, 14.22):
        for bv_b in (1.28, 1.52):
            b_l2.cylinder_z(bu_b, bv_b, z2 + 1.00, z2 + 1.02, 0.09, "bronze_dark", segs=12)
    # Apartment Dining Table + 4 Curved Chairs in sunlit South bay (u=12.6, v=-4.6)!
    b_l2.box(11.6, 13.6, -5.2, -4.0, z2 + 0.72, z2 + 0.78, "oak_light")
    for lu in (11.75, 13.45):
        for lv in (-5.05, -4.15):
            b_l2.cylinder_z(lu, lv, z2 + 0.02, z2 + 0.70, 0.028, "walnut", segs=8)
    for lu in (12.15, 13.05):
        add_curved_chair(b_l2, lu, -5.55, z2 + 0.01, yaw=0.0, mat_seat="fabric_charcoal", style="dining")
        add_curved_chair(b_l2, lu, -3.65, z2 + 0.01, yaw=math.pi, mat_seat="fabric_charcoal", style="dining")
    for lu in (7.8, 12.8):
        add_troffer(b_l2_ceil, col, root, f"L_Apt2_{int(lu)}", lu, -3.2, Z_L2_CEIL, 0.60, 1.20, 240.0)

    # -----------------------------------------------------------------------
    # 4. L2 SHOWCASE STUDENT BEDROOM (u=-0.9..+4.6, v=-8.6..-1.3) & TILED SUITE BATH (u=0.5..4.6, v=1.6..6.8!)
    # -----------------------------------------------------------------------
    build_partition(b_l2, "U", -6.5, -8.7, -1.28, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")
    build_partition(b_l2, "U", -0.95, -8.7, -1.28, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")  # Proper Suite Bedroom Divider!
    build_partition(b_l2, "U", 0.42, 1.56, 6.85, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_white")
    # Showcase Furnished Student Suite Bedrooms: bed strictly +0.63 m clear of South window jamb + Unique Bell Tower Art + Baseboards!
    _add_furn_bedroom_unit(b_l2, -6.2, -1.1, -8.4, -1.5, z2, flip_v=False)
    _add_furn_bedroom_unit(b_l2, -0.75, 4.45, -8.4, -1.5, z2, flip_v=False, bed_u=2.15)
    b_l2.box(0.5, 3.2, -6.0, -3.6, z2 + 0.015, z2 + 0.032, "carpet_pat")    # Cozy Student Bedroom Rug!
    b_l2.box(3.85, 4.55, -8.2, -6.4, z2 + 0.02, z2 + 0.92, "cherry_wood")   # 4-Drawer Dresser w/ pulls!
    for dz in (0.16, 0.36, 0.56, 0.76):
        b_l2.box(3.80, 3.83, -7.8, -6.8, z2 + dz, z2 + dz + 0.03, "chrome")
    b_l2.sign_on_wall("+U", -0.85, -4.8, z2 + 1.72, 1.50, 1.00, "CW_Sign_ArtCampus", frame_mat="cherry_wood")
    b_l2.sign_on_wall("-U", 4.65, -4.8, z2 + 1.72, 1.45, 0.96, "CW_Sign_Art", frame_mat="cherry_wood")
    add_baseboard(b_l2, "U", -0.88, -8.45, -1.32, z2, "cherry_wood", side=1)
    add_baseboard(b_l2, "V", -8.52, -0.82, 1.45, z2, "cherry_wood", side=1)
    add_baseboard(b_l2, "U", 4.75, -6.30, -1.32, z2, "cherry_wood", side=-1)
    add_troffer(b_l2_ceil, col, root, "L_Bed2_A", -3.6, -4.9, Z_L2_CEIL, 0.60, 1.15, 220.0)
    add_troffer(b_l2_ceil, col, root, "L_Bed2_B",  1.8, -4.9, Z_L2_CEIL, 0.60, 1.15, 220.0)

    # L2 Suite Bathroom (tiled tub/shower alcove, cherry/granite sink vanity, mirror, sculpted toilet!)
    b_l2.box(0.55, 4.65, 6.62, 6.80, z2 + 0.02, z2 + 1.42, "subway_tile")
    b_l2.box(0.75, 1.45, 2.8, 5.2, z2 + 0.02, z2 + 0.80, "cherry_wood")
    b_l2.box(0.72, 1.48, 2.75, 5.25, z2 + 0.82, z2 + 0.88, "granite")
    b_l2.cylinder_z(1.12, 4.0, z2 + 0.90, z2 + 0.94, 0.23, "porcelain", segs=16)
    b_l2.cylinder_z(1.12, 4.0, z2 + 0.955, z2 + 0.97, 0.16, "basin_dark", segs=16)
    b_l2.quad_uv((0.80, 3.0, z2 + 1.18), (0.80, 5.0, z2 + 1.18), (0.80, 5.0, z2 + 2.12), (0.80, 3.0, z2 + 2.12), "mirror_glass")
    b_l2.cylinder_z(3.85, 3.2, z2 + 0.02, z2 + 0.44, 0.20, "porcelain", segs=16)
    b_l2.box(3.0, 4.6, 4.8, 6.5, z2 + 0.02, z2 + 0.48, "porcelain")  # Tub/shower alcove!
    add_troffer(b_l2_ceil, col, root, "L_Bath2", 2.5, 4.2, Z_L2_CEIL, 0.55, 1.10, 200.0)

    # Furnish ALL remaining L2 West & East-North Suites so plan_02 is 100% populated!
    for cu in (-17.5, -28.2):
        build_partition(b_l2, "U", cu, -8.7, -1.28, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")
        build_partition(b_l2, "U", cu, 1.56, 6.85, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")
    build_partition(b_l2, "U", -6.5, 1.56, 6.85, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")
    for su0, su1 in [(-28.0, -17.7), (-17.3, -6.7)]:
        _add_furn_bedroom_unit(b_l2, su0 + 0.4, su0 + 5.0, -8.4, -1.5, z2, flip_v=False)
        _add_furn_bedroom_unit(b_l2, su0 + 5.4, su1 - 0.4, -8.4, -1.5, z2, flip_v=False)
        _add_furn_bedroom_unit(b_l2, su0 + 0.4, su0 + 5.0, 1.8, 6.6, z2, flip_v=True)
        _add_furn_bedroom_unit(b_l2, su0 + 5.4, su1 - 0.4, 1.8, 6.6, z2, flip_v=True)
    _add_furn_bedroom_unit(b_l2, -6.2, 0.1, 1.8, 6.6, z2, flip_v=True)
    for su0, su1 in [(5.2, 13.8), (14.2, 22.8)]:
        build_partition(b_l2, "U", su1 + 0.1, 4.55, 8.45, z2 + 0.02, Z_L2_CEIL + 0.04, mat="plaster_cream")
        _add_furn_bedroom_unit(b_l2, su0, su1, 4.7, 8.3, z2, flip_v=True)
    _add_furn_bedroom_unit(b_l2, 23.2, 28.1, 4.7, 8.3, z2, flip_v=True)  # NE L2 Suite -> 100% populated plan_02!

    # -----------------------------------------------------------------------
    # 5. LEVELS 3 & 4 WATERTIGHT FLOOR SLABS & PIER-ALIGNED BACKING PARTITIONS (isolated in b_l34!)
    # Strictly inside 14-vertex exterior walls -> ZERO West SW notch protrusions & ZERO see-through upper windows!
    # -----------------------------------------------------------------------
    for z_fl, z_top, z_cl in [(Z_L3, Z_L3_TOP, Z_L3_CEIL), (Z_L4, Z_L4_TOP, Z_L4_CEIL)]:
        b_l34.box(-28.20, 4.80, -8.60, 6.82, z_fl, z_top, "wood_plank")
        b_l34.box(-31.75, -28.25, -5.05, 6.75, z_fl, z_top, "concrete")
        b_l34.box(4.84, 28.45, -7.72, 8.56, z_fl, z_top, "wood_plank")
        b_l34.box(28.48, 31.35, -2.70, 6.80, z_fl, z_top, "concrete")
        # Opaque central double-loaded corridor walls eliminating straight-through exterior sky sightlines!
        b_l34.box(-28.4, 28.3, -1.25, -1.12, z_top + 0.02, z_cl, "plaster_cream")
        b_l34.box(-28.4, 28.3, 1.42, 1.55, z_top + 0.02, z_cl, "plaster_cream")
        # Pier-aligned room dividers strictly between windows (0/0 blocked glazing!)
        for cu in (-24.5, -16.5, -8.5, -0.5, 4.82, 12.8, 20.8):
            b_l34.box(cu - 0.07, cu + 0.07, -7.50 if cu > 4.5 else -8.40, -1.30, z_top + 0.02, z_cl, "plaster_cream")
            b_l34.box(cu - 0.07, cu + 0.07, 1.60, 8.20 if cu > 4.5 else 6.60, z_top + 0.02, z_cl, "plaster_cream")
