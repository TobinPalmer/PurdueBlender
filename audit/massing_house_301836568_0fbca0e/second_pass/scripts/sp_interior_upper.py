"""Floor 2 (Chapter Bedroom Suites, Academic Study Lounge & Brother Restroom) + Floor 3 (Vaulted Chapter Ritual Hall & Dormer Suites) + Invisible Cycles Lights."""
from __future__ import annotations

import bpy
from sp_core import (
    MeshBuilder,
    add_baseboard_strip_uv,
    add_ceiling_drum_uv,
    add_partition_with_doors_uv,
    uv_to_world,
)
from sp_furniture import (
    add_ada_restroom_uv,
    add_bookcase_uv,
    add_chair_uv,
    add_dorm_suite_uv,
    add_open_laptop_uv,
    add_sofa_uv,
)


def build_interior_f2(mb_f2: MeshBuilder, mb_c2: MeshBuilder) -> None:
    """Build complete Floor 2 interior (Z = 4.10..6.72 m): 6 furnished 2-man Chapter Suites, Study Lounge & Restroom."""
    z0 = 4.10
    zc = 6.72

    # Floor 2 slabs (trimmed cleanly inside SE Solarium return wall u >= 2.99 -> ZERO white slivers in 06_ext!)
    mb_f2.add_box_uv(-9.42, 0.84, -9.85, 16.30, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(-9.42, -1.56, -16.26, -9.87, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(0.86, 9.48, -9.85, 4.02, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(2.99, 9.48, -12.58, -9.87, z0 - 0.014, z0, "oak_floor")
    mb_c2.add_box_uv(-9.40, 0.82, -9.85, 16.28, zc, zc + 0.08, "ceiling_white")
    mb_c2.add_box_uv(-9.40, -1.61, -16.24, -9.87, zc, zc + 0.08, "ceiling_white")
    mb_c2.add_box_uv(0.86, 9.46, -9.85, 4.00, zc, zc + 0.08, "ceiling_white")
    mb_c2.add_box_uv(2.99, 9.46, -12.56, -9.87, zc, zc + 0.08, "ceiling_white")

    # Central N-S Double-Loaded Chapter Corridor (flush T-joints -> ZERO dark vertical slit in 20_int & 0 SAT!)
    add_partition_with_doors_uv(mb_f2, "u", -4.10, -9.76, 11.31, z0, zc, [(-6.8, -5.6, 2.28), (-1.2, 0.0, 2.28), (5.2, 6.4, 2.28), (9.6, 10.8, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", -2.05, -3.022, 11.31, z0, zc, [(0.4, 1.6, 2.28), (7.6, 8.8, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", -2.05, -9.76, -5.178, z0, zc, [(-8.6, -7.4, 2.28)], "plaster_warm")
    # Cross dividers between West Suites (v = -9.85 extended to -1.32 + corner pier sealing 18_int 20 cm corner gap!)
    add_partition_with_doors_uv(mb_f2, "v", 11.40, -9.40, 0.82, z0, zc, [(-3.70, -2.45, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", 3.80, -9.40, -4.205, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -3.80, -9.40, -4.205, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -9.85, -9.40, -1.32, z0, zc, [(-3.70, -2.45, 2.28)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f2, "v", -9.78, +1, -9.30, -1.62, z0, skips=[(-4.20, -4.00), (-3.72, -2.43), (-2.15, -1.95)])
    add_baseboard_strip_uv(mb_f2, "v", -9.92, -1, -9.30, -1.62, z0, skips=[(-3.72, -2.43)])
    mb_f2.add_box_uv(-1.572, -1.324, -10.126, -9.930, z0 + 0.0095, zc - 0.0055, "plaster_warm")
    # East Wing Corridor & Suite Dividers (start flush at u = -2.12 -> ZERO vertical gap on right corridor wall in 20_int!)
    add_partition_with_doors_uv(mb_f2, "v", -3.10, -2.12, 9.46, z0, zc, [(1.6, 2.8, 2.28), (6.4, 7.6, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -5.10, -2.12, 9.46, z0, zc, [(3.6, 4.8, 2.28), (6.6, 7.8, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", 5.20, -2.995, 4.00, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", 5.80, -12.56, -5.205, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", 0.90, -9.85, -5.205, z0, zc, [], "plaster_warm")

    # Continuous Walnut Crown Molding along 2F Corridor (8 mm clear of walls & 7 mm below partition top -> 0 SAT!)
    mb_f2.add_box_uv(-4.022, -3.996, -9.74, 11.29, zc - 0.072, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-2.154, -2.128, -3.02, 11.29, zc - 0.072, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-2.154, -2.128, -9.74, -5.18, zc - 0.072, zc - 0.013, "walnut_dark")
    # Continuous Perimeter Walnut Baseboards on 2F exterior walls (cleanly skipping cross-partitions -> 0 SAT!)
    add_baseboard_strip_uv(mb_f2, "u", -9.425, +1, -16.20, 16.24, z0, skips=[(-9.98, -9.72), (-3.93, -3.67), (3.67, 3.93), (11.27, 11.53)])
    add_baseboard_strip_uv(mb_f2, "v", -16.278, +1, -9.36, -1.62, z0)
    add_baseboard_strip_uv(mb_f2, "u", -1.578, -1, -16.20, -10.16, z0)
    mb_f2.add_box_uv(-4.02, -3.96, 1.20, 3.20, z0 + 1.05, z0 + 2.18, "walnut_dark")
    mb_f2.add_sign_quad_uv(-3.948, 2.20, z0 + 1.615, 1.84, 1.00, "+u", "tex_composite")
    # 2F Chapter House Director / Executive Office Suite (fills NE main block room cleanly!)
    mb_f2.add_box_uv(-1.60, 0.50, 5.20, 10.60, z0 + 0.010, z0 + 0.020, "fabric_navy")
    mb_f2.add_box_uv(-1.20, 0.25, 9.20, 9.95, z0 + 0.72, z0 + 0.768, "walnut_dark")
    mb_f2.add_box_uv(-1.16, -0.78, 9.24, 9.91, z0 + 0.028, z0 + 0.712, "walnut_dark")
    mb_f2.add_box_uv(-0.12, 0.21, 9.24, 9.91, z0 + 0.028, z0 + 0.712, "walnut_dark")
    add_chair_uv(mb_f2, -0.48, 10.35, z0 + 0.016, yaw_deg=-90.0)
    add_bookcase_uv(mb_f2, -1.75, 5.60, z0, width=1.60, depth=0.36, height=1.95, face_dir="+u", seed=869)

    # 8 Fully Furnished Chapter Bedroom / Study Suites (every single room populated & accessible!)
    add_dorm_suite_uv(mb_f2, -9.35, -4.20, 4.00, 11.25, z0, head_side="u0", south_wall_v=3.87)  # NW Suite (19_int!)
    add_dorm_suite_uv(mb_f2, -9.35, -4.20, -3.65, 3.65, z0, head_side="u0", south_wall_v=-3.73) # Mid-West Suite
    add_dorm_suite_uv(mb_f2, -9.35, -4.20, -9.70, -3.95, z0, head_side="u0")                    # SW-Mid Suite
    add_dorm_suite_uv(mb_f2, -9.35, 0.75, 11.55, 16.20, z0, head_side="u0", south_wall_v=11.47) # North Panorama Suite
    add_dorm_suite_uv(mb_f2, 5.35, 9.40, -2.95, 3.85, z0, head_side="u1")                       # NE East-Wing Suite
    add_dorm_suite_uv(mb_f2, 5.95, 9.40, -12.40, -5.25, z0, head_side="u1")                     # SE East-Wing Suite
    add_dorm_suite_uv(mb_f2, 1.05, 5.65, -10.00, -5.25, z0, head_side="u0")                     # South-Central Suite
    add_dorm_suite_uv(mb_f2, -1.95, 5.05, -2.95, 3.85, z0, head_side="u1")                      # Central East Suite

    # 2F ACADEMIC STUDY & GAME LOUNGE (SW Wing: u ∈ [-9.35, -1.65], v ∈ [-16.18, -9.95])
    mb_f2.add_box_uv(-8.40, -2.60, -15.30, -10.60, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    # 8-seat walnut study table + chairs + open articulated glowing laptops & books!
    mb_f2.add_box_uv(-7.10, -3.90, -13.65, -12.35, z0 + 0.72, z0 + 0.768, "walnut_dark")
    for lu in (-6.50, -4.50):
        mb_f2.add_box_uv(lu - 0.08, lu + 0.08, -13.35, -12.65, z0 + 0.026, z0 + 0.712, "walnut_dark")
    for cu in (-6.50, -5.50, -4.50):
        add_chair_uv(mb_f2, cu, -13.98, z0 + 0.016, yaw_deg=90.0)
        add_chair_uv(mb_f2, cu, -12.02, z0 + 0.016, yaw_deg=-90.0)
        add_open_laptop_uv(mb_f2, cu, -13.28, z0 + 0.768, yaw_deg=-90.0)
    # Crisp Study Lounge Schedule Whiteboard on North wall (v = -9.96, u = -8.2..-5.2)
    mb_f2.add_box_uv(-8.20, -5.20, -10.02, -9.96, z0 + 1.05, z0 + 2.28, "walnut_dark")
    mb_f2.add_sign_quad_uv(-6.70, -10.032, z0 + 1.665, 2.86, 1.12, "-v", "tex_study_board")
    # Leather Study Sofa & Bookcase
    add_sofa_uv(mb_f2, -2.65, -13.10, z0 + 0.016, length=2.20, yaw_deg=180.0, mat="leather_dark")
    add_bookcase_uv(mb_f2, -8.98, -11.40, z0, width=1.60, depth=0.36, height=1.95, face_dir="+u", seed=864)

    # 2F Brother Tiled Restroom (u ∈ [-1.96, +0.80], v ∈ [-9.75, -5.20])
    add_ada_restroom_uv(mb_f2, -1.96, 0.80, -9.75, -5.20, z0)

    # 2F Ceiling Drum Lights across corridor, lounge & suites
    for lu, lv in ((-3.08, -7.0), (-3.08, 0.0), (-3.08, 8.0), (3.0, -4.1), (-5.50, -13.0), (-6.8, 8.0), (-6.8, 0.0), (7.4, 0.5), (7.6, -8.8), (-0.5, -7.5)):
        add_ceiling_drum_uv(mb_c2, lu, lv, zc, r=0.22)


def build_interior_f3(mb_f3: MeshBuilder, mb_c3: MeshBuilder) -> None:
    """Build complete Floor 3 interior (Z = 6.82..9.25 m): Vaulted SW Chapter Meeting/Ritual Hall & Dormer Suites."""
    z0 = 6.82
    zc = 9.25

    # Floor 3 slabs + separate Floor 3 ceiling object (trimmed cleanly inside SE Solarium return wall u >= 2.99!)
    mb_f3.add_box_uv(-9.42, 0.84, -9.85, 16.30, z0 - 0.014, z0, "oak_floor")
    mb_f3.add_box_uv(-9.42, -1.56, -16.26, -9.87, z0 - 0.014, z0, "oak_floor")
    mb_f3.add_box_uv(0.86, 9.48, -9.85, 4.02, z0 - 0.014, z0, "oak_floor")
    mb_f3.add_box_uv(2.99, 9.48, -12.58, -9.87, z0 - 0.014, z0, "oak_floor")
    mb_c3.add_box_uv(-9.40, 0.82, -9.85, 16.28, zc, zc + 0.08, "ceiling_white")
    mb_c3.add_box_uv(-9.40, -1.61, -16.24, -9.87, zc, zc + 0.08, "ceiling_white")
    mb_c3.add_box_uv(0.86, 9.46, -9.85, 4.00, zc, zc + 0.08, "ceiling_white")
    mb_c3.add_box_uv(2.99, 9.46, -12.56, -9.87, zc, zc + 0.08, "ceiling_white")

    # 3F Corridor & Suite Partitions (8 mm T-joint clearances + sealed Ritual Hall NE corner -> 0 SAT!)
    add_partition_with_doors_uv(mb_f3, "u", -4.10, -9.76, 11.31, z0, zc, [(-6.8, -5.6, 2.22), (1.0, 2.2, 2.22), (8.2, 9.4, 2.22)], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "u", -2.05, -9.76, 11.31, z0, zc, [(-4.8, -3.6, 2.22), (2.4, 3.6, 2.22)], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", -9.85, -9.40, -1.32, z0, zc, [(-3.80, -2.35, 2.24)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f3, "v", -9.78, +1, -9.30, -1.62, z0, skips=[(-4.20, -4.00), (-3.82, -2.33), (-2.15, -1.95)])
    add_baseboard_strip_uv(mb_f3, "v", -9.92, -1, -9.30, -1.62, z0, skips=[(-3.82, -2.33)])
    mb_f3.add_box_uv(-1.572, -1.324, -10.126, -9.930, z0 + 0.0095, zc - 0.0055, "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", 11.40, -9.40, 0.82, z0, zc, [(-3.70, -2.45, 2.22)], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", 4.60, -9.40, -4.205, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", -3.20, -9.40, -4.205, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", -4.20, -1.96, 9.46, z0, zc, [(3.5, 4.8, 2.22)], "plaster_warm")
    # Continuous Perimeter Walnut Baseboards on 3F exterior walls (cleanly skipping cross-partitions -> 0 SAT!)
    add_baseboard_strip_uv(mb_f3, "u", -9.425, +1, -16.20, 16.24, z0, skips=[(-9.98, -9.72), (-3.33, -3.07), (4.47, 4.73), (11.27, 11.53)])
    add_baseboard_strip_uv(mb_f3, "v", -16.278, +1, -9.36, -1.62, z0, skips=[(-7.84, -2.96)])
    add_baseboard_strip_uv(mb_f3, "u", -1.578, -1, -16.20, -10.16, z0)

    # GRAND 3F CHAPTER MEETING & RITUAL HALL (SW Brick Gable Wing: u ∈ [-9.35, -1.65], v ∈ [-16.18, -9.95])!
    # Exposed dark-oak ceiling beams
    for bv in (-15.0, -13.0, -11.0):
        mb_c3.add_box_uv(-9.36, -1.62, bv - 0.10, bv + 0.10, zc - 0.16, zc - 0.012, "walnut_dark")
    # Royal Purple Carpet Aisle & Raised Walnut Officer Dais along South wall (v = -16.10..-14.55)
    mb_f3.add_box_uv(-6.20, -4.60, -14.50, -10.10, z0 + 0.010, z0 + 0.020, "sigma_purple")
    mb_f3.add_box_uv(-7.80, -3.00, -16.10, -14.55, z0 + 0.010, z0 + 0.18, "walnut_dark")
    # Articulated Officer Lectern w/ stepped plinth, Shaker front oak panel, gold trim band, brass medallion & ritual book (21_int!)
    mb_f3.add_box_uv(-5.84, -4.96, -15.12, -14.62, z0 + 0.188, z0 + 0.28, "walnut_dark")
    mb_f3.add_box_uv(-5.78, -5.02, -15.08, -14.66, z0 + 0.288, z0 + 1.24, "walnut_dark")
    mb_f3.add_box_uv(-5.70, -5.10, -14.652, -14.636, z0 + 0.36, z0 + 1.14, "oak_warm")
    mb_f3.add_box_uv(-5.80, -5.00, -14.652, -14.628, z0 + 1.155, z0 + 1.205, "sigma_gold")
    mb_f3.add_box_uv(-5.48, -5.32, -14.628, -14.614, z0 + 0.72, z0 + 0.90, "sigma_gold")
    mb_f3.add_box_uv(-5.86, -4.94, -15.14, -14.60, z0 + 1.248, z0 + 1.32, "oak_warm")
    mb_f3.add_box_uv(-5.60, -5.20, -15.02, -14.74, z0 + 1.328, z0 + 1.365, "sigma_purple")
    for ou in (-6.85, -5.40, -3.95):
        add_chair_uv(mb_f3, ou, -15.65, z0 + 0.188, yaw_deg=90.0, seat_mat="sigma_purple")
    # Grand Purple & Gold "Σ Π • ETA CHAPTER • PURDUE • EST. 1912" Dais Banner mounted cleanly above lectern!
    mb_f3.add_box_uv(-6.45, -4.62, -16.24, -16.17, z0 + 1.12, z0 + 2.26, "walnut_dark")
    mb_f3.add_sign_quad_uv(-5.535, -16.158, z0 + 1.69, 1.72, 1.04, "+v", "tex_chapter_banner")
    # 3 Tiered Rows of Dark-Oak Chapter Benches on West & East sides of Purple Aisle!
    for rv in (-13.55, -12.35, -11.15):
        for bu0, bu1 in ((-8.60, -6.35), (-4.45, -2.30)):
            mb_f3.add_box_uv(bu0, bu1, rv - 0.24, rv + 0.24, z0 + 0.44, z0 + 0.49, "oak_warm")
            mb_f3.add_box_uv(bu0, bu1, rv + 0.18, rv + 0.24, z0 + 0.50, z0 + 0.90, "walnut_dark")
            for lu in (bu0 + 0.10, bu1 - 0.10):
                mb_f3.add_box_uv(lu - 0.035, lu + 0.035, rv - 0.20, rv + 0.20, z0 + 0.010, z0 + 0.432, "walnut_dark")

    # 3F Furnished Dormer Suites across remaining wings (100% populated!)
    add_dorm_suite_uv(mb_f3, -9.35, -4.20, 4.75, 11.25, z0, head_side="u0", south_wall_v=4.67)  # 3F NW Dormer Suite (22_int!)
    add_dorm_suite_uv(mb_f3, -9.35, -4.20, -3.05, 4.45, z0, head_side="u0", south_wall_v=-3.13)
    add_dorm_suite_uv(mb_f3, -9.35, -4.20, -9.70, -3.35, z0, head_side="u0")
    add_dorm_suite_uv(mb_f3, -9.35, 0.75, 11.55, 16.20, z0, head_side="u0", south_wall_v=11.47)
    add_dorm_suite_uv(mb_f3, -1.95, 9.40, -4.05, 3.85, z0, head_side="u1")
    add_dorm_suite_uv(mb_f3, 3.05, 9.40, -12.40, -4.35, z0, head_side="u1")

    for lu, lv in ((-5.40, -12.0), (-3.08, 0.0), (-3.08, 8.0), (-6.8, 8.5), (4.0, 0.0), (4.0, -8.5)):
        add_ceiling_drum_uv(mb_c3, lu, lv, zc, r=0.22)


def add_interior_lights(collection: bpy.types.Collection, parent: bpy.types.Object) -> None:
    """Add 20 completely invisible native Cycles AREA lights across all 3 floors (camera, glossy & transmission invisible!)."""
    specs = [
        # Floor 1 (z = 3.72)
        ("SP_Light_F1_Foyer", -4.2, -4.2, 3.72, 2.6, 2.8, 220.0),
        ("SP_Light_F1_GreatS", -4.4, 3.2, 3.72, 2.8, 3.0, 250.0),
        ("SP_Light_F1_GreatN", -3.0, 10.2, 3.72, 2.8, 2.6, 240.0),
        ("SP_Light_F1_DiningS", 5.2, -7.0, 3.72, 3.0, 2.6, 230.0),
        ("SP_Light_F1_DiningN", 5.2, -0.5, 3.72, 3.0, 3.0, 240.0),
        ("SP_Light_F1_Kitchen", 4.2, 6.6, 3.72, 2.4, 2.0, 220.0),
        ("SP_Light_F1_Library", -5.4, -12.0, 3.72, 2.8, 2.8, 220.0),
        ("SP_Light_F1_Restroom", -0.3, -8.8, 3.72, 1.2, 1.4, 150.0),
        # Floor 2 (z = 6.50)
        ("SP_Light_F2_HallS", -3.1, -3.5, 6.50, 1.4, 3.6, 150.0),
        ("SP_Light_F2_HallN", -3.1, 6.5, 6.50, 1.4, 3.6, 150.0),
        ("SP_Light_F2_Study", -5.5, -13.0, 6.50, 2.8, 2.8, 220.0),
        ("SP_Light_F2_SuiteNW", -6.8, 8.2, 6.50, 2.0, 2.2, 165.0),
        ("SP_Light_F2_SuiteMW", -6.8, 0.0, 6.50, 2.0, 2.2, 165.0),
        ("SP_Light_F2_SuiteE1", 7.4, 0.5, 6.50, 2.0, 2.2, 165.0),
        ("SP_Light_F2_SuiteE2", 7.6, -8.8, 6.50, 2.0, 2.2, 165.0),
        ("SP_Light_F2_Bath", -0.6, -7.5, 6.50, 1.4, 1.8, 155.0),
        # Floor 3 (z = 9.04)
        ("SP_Light_F3_Ritual", -5.4, -13.0, 9.04, 3.0, 3.0, 240.0),
        ("SP_Light_F3_Hall", -3.1, 3.0, 9.04, 1.4, 4.0, 150.0),
        ("SP_Light_F3_SuiteW", -6.8, 8.5, 9.04, 2.0, 2.2, 160.0),
        ("SP_Light_F3_SuiteE", 4.5, -3.0, 9.04, 2.6, 3.0, 180.0),
    ]
    for name, u, v, z, sx, sy, energy in specs:
        ld = bpy.data.lights.new(name + "_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = (1.0, 0.96, 0.89)
        ob = bpy.data.objects.new(name, ld)
        ob.location = uv_to_world(u, v, z)
        ob.visible_camera = False
        ob.visible_glossy = False
        ob.visible_transmission = False
        collection.objects.link(ob)
        ob.parent = parent
