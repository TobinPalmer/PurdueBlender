"""Level 2 adaptive-reuse PCRD interior for Schowe House (Rank 219): Heritage Gallery, 2 Senior Fellow Suites, Collaboration Room & 2F Restroom."""
from __future__ import annotations

from scho_core import (
    MeshBuilder,
    add_ceiling_drum_light_uv,
    add_desk_workstation_uv,
    add_office_chair_uv,
    add_open_bookcase_uv,
    add_partition_with_doors_uv,
    add_restroom_fixtures_uv,
)


def build_interior_f2(mb_int: MeshBuilder) -> None:
    """Build complete Level 2 PCRD interior (Z = 3.35..5.85 m), tucked cleanly beneath steep slate cross-gables (0 roof pokes!)."""
    z0 = 3.35
    zc = 5.82  # Strictly below ALL 48-54 deg slate roof planes!

    # =========================================================================
    # 1. LEVEL 2 FLOOR SLABS (non-overlapping, cleanly leaving stairwell hole u ∈ [5.66, 6.94], v ∈ [0.40, 4.05]!)
    # =========================================================================
    mb_int.add_box_uv(5.66, 9.84, 4.08, 7.19, z0 - 0.014, z0, "oak_floor")          # NE Gallery North
    mb_int.add_box_uv(6.96, 9.84, 0.22, 4.06, z0 - 0.014, z0, "oak_floor")          # NE Gallery East landing
    mb_int.add_box_uv(0.32, 5.64, 0.22, 2.65, z0 - 0.014, z0, "oak_floor")          # 2F Central Hall Link
    mb_int.add_box_uv(0.96, 5.90, -10.24, 0.20, z0 - 0.014, z0, "oak_floor")        # 2F South Gable Fellow Suite
    mb_int.add_box_uv(5.92, 10.96, -5.28, -2.16, z0 - 0.014, z0, "oak_floor")       # 2F East Gable Fellow Suite
    mb_int.add_box_uv(-6.50, 0.30, 1.96, 6.54, z0 - 0.014, z0, "oak_floor")         # 2F West Collaboration Room
    mb_int.add_box_uv(-9.20, -6.52, 1.96, 4.15, z0 - 0.014, z0, "ceramic_floor")    # 2F Restroom
    mb_int.add_box_uv(-9.20, -6.52, 4.17, 6.54, z0 - 0.014, z0, "oak_floor")        # 2F West Alcove Hall
    # Twin North dormer floor alcoves reaching out cleanly to dormer windows!
    mb_int.add_box_uv(-7.32, -5.98, 6.56, 7.42, z0 - 0.014, z0, "oak_floor")
    mb_int.add_box_uv(-3.02, -1.68, 6.56, 7.42, z0 - 0.014, z0, "oak_floor")

    # =========================================================================
    # 2. LEVEL 2 CEILING SLABS & ATTIC KNEE WALLS (100% enclosed beneath steep slate roofs!)
    # =========================================================================
    mb_int.add_box_uv(5.66, 9.84, 0.22, 7.19, zc, zc + 0.07, "ceiling_white")       # NE Gallery ceiling
    mb_int.add_box_uv(0.32, 5.595, 0.22, 2.65, 5.64, 5.71, "ceiling_white")          # Central Link ceiling (clear of fascia u>=5.60!)
    # Header fascia & upper corner return sealing NE Gallery <-> Central Link doorway 100% cleanly (ZERO slate/notch in 19_int!)
    mb_int.add_box_uv(5.60, 5.658, 0.22, 2.918, 5.64, zc, "plaster_warm")
    mb_int.add_box_uv(5.42, 5.596, 2.654, 2.918, z0, zc, "plaster_warm")
    mb_int.add_box_uv(0.96, 5.90, -10.24, 0.20, zc, zc + 0.07, "ceiling_white")     # South Suite ceiling
    mb_int.add_box_uv(5.92, 10.96, -5.28, -2.16, zc, zc + 0.07, "ceiling_white")    # East Suite ceiling
    mb_int.add_box_uv(-9.20, 0.30, 1.96, 6.54, zc, zc + 0.07, "ceiling_white")      # West Collaboration + Restroom ceiling
    # Knee walls enclosing attic eaves cleanly so ZERO raw roof rafters/exterior cladding appear indoors!
    mb_int.add_box_uv(0.90, 0.96, -10.24, 0.20, z0, zc, "plaster_warm")             # South Suite West knee wall
    add_partition_with_doors_uv(mb_int, "u", 5.93, -10.24, 0.20, z0, zc, [(-4.35, -3.15, 5.55)], "plaster_warm")  # South <-> East Suite
    mb_int.add_box_uv(6.00, 10.94, -5.34, -5.28, z0, zc, "plaster_warm")            # East Suite South knee wall (clear of u=5.93!)
    mb_int.add_box_uv(6.00, 10.94, -2.16, -2.10, z0, zc, "plaster_warm")            # East Suite North knee wall (clear of u=5.93!)
    mb_int.add_box_uv(-9.20, 0.30, 1.90, 1.96, z0, zc, "plaster_warm")              # West Wing South knee wall
    # West Wing North knee wall (split cleanly around the twin North Dormer alcoves u=-7.32..-5.98 & u=-3.02..-1.68!)
    mb_int.add_box_uv(-9.20, -7.33, 6.54, 6.60, z0, zc, "plaster_warm")
    mb_int.add_box_uv(-5.97, -3.03, 6.54, 6.60, z0, zc, "plaster_warm")
    mb_int.add_box_uv(-1.67, 0.30, 6.54, 6.60, z0, zc, "plaster_warm")
    # NE Gallery South closure wall (v = 0.16..0.22, u ∈ [5.95, 9.84])
    mb_int.add_box_uv(5.95, 9.84, 0.16, 0.22, z0, zc, "plaster_warm")
    # Central Link South closure wall + wide unobstructed doorway into South Suite (clearly visible in 24_cutaway!)
    add_partition_with_doors_uv(mb_int, "v", 0.20, 0.96, 5.90, z0, 5.63, [(2.35, 3.95, 5.48)], "plaster_warm")
    # Central Link <-> West Wing partition (u = +0.31) -> wide open passage to West Wing!
    add_partition_with_doors_uv(mb_int, "u", 0.31, 1.96, 6.54, z0, 5.63, [(2.10, 3.45, 5.48)], "plaster_warm")
    # 2F 4-Wall Subway-Tiled Restroom partitions: warm plaster on Collab Room exterior, subway tile ONLY inside 2F restroom!
    add_partition_with_doors_uv(mb_int, "u", -6.52, 1.96, 4.15, z0, zc, [(3.10, 3.95, 5.45)], "plaster_warm", thick=0.12)
    add_partition_with_doors_uv(mb_int, "v", 4.15, -9.20, -6.58, z0, zc, [], "plaster_warm", thick=0.12)
    mb_int.add_box_uv(-9.18, -6.58, 1.96, 1.995, z0, zc, "subway_tile")
    mb_int.add_box_uv(-9.18, -6.58, 4.055, 4.085, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.615, -6.585, 2.00, 3.09, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.615, -6.585, 3.96, 4.05, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.615, -6.585, 3.09, 3.96, 5.455, zc, "subway_tile")
    mb_int.add_box_uv(-9.20, -9.16, 2.004, 4.05, z0, 4.34, "subway_tile")  # Under frosted west window

    # Continuous walnut baseboards & ceiling crown moldings across ALL Level 2 rooms (ZERO wall-ceiling slits!)
    mb_int.add_box_uv(7.02, 9.80, 0.225, 0.255, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(9.80, 9.835, 0.26, 7.15, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(0.97, 5.86, -10.22, -10.18, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(0.965, 0.995, -10.17, 0.12, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(5.83, 5.865, -10.17, -4.40, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(6.02, 10.92, -5.275, -5.245, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(6.02, 10.92, -2.195, -2.165, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(10.91, 10.945, -5.24, -2.20, z0 + 0.002, z0 + 0.13, "walnut_trim")
    mb_int.add_box_uv(-6.45, 0.24, 1.965, 1.995, z0 + 0.002, z0 + 0.13, "walnut_trim")
    # Ceiling crown trims sealing South, East & West 2F room tops cleanly!
    mb_int.add_box_uv(0.97, 5.86, -10.23, -10.19, zc - 0.075, zc - 0.002, "walnut_trim")
    mb_int.add_box_uv(10.91, 10.95, -5.27, -2.17, zc - 0.075, zc - 0.002, "walnut_trim")
    mb_int.add_box_uv(-6.45, 0.24, 1.965, 1.995, zc - 0.075, zc - 0.002, "walnut_trim")

    # =========================================================================
    # 3. ROOM 6 — NE UPPER LANDING & SCHOWE HOUSE HERITAGE GALLERY
    # =========================================================================
    # Walnut stair guardrail around stairwell opening (clean non-overlapping corner!)
    mb_int.add_box_uv(6.92, 7.00, 0.40, 4.10, z0 + 0.92, z0 + 0.98, "walnut_trim")
    mb_int.add_box_uv(5.66, 6.916, 4.02, 4.10, z0 + 0.92, z0 + 0.98, "walnut_trim")
    for k in range(12):
        bv = 0.52 + k * 0.31
        mb_int.add_box_uv(6.94, 6.98, bv - 0.016, bv + 0.016, z0 + 0.004, z0 + 0.916, "walnut_trim")
    for k in range(5):
        bu = 5.76 + k * 0.28
        mb_int.add_box_uv(bu - 0.016, bu + 0.016, 4.04, 4.08, z0 + 0.004, z0 + 0.916, "walnut_trim")
    # Heritage timeline display plaque on South Gallery wall (v = 0.25, u = 8.45, facing +v)
    mb_int.add_box_uv(7.35, 9.55, 0.225, 0.265, z0 + 0.95, z0 + 2.15, "walnut_trim")
    mb_int.add_sign_quad_uv(8.45, 0.27, z0 + 1.55, 2.04, 1.12, "+v", "tex_history_plaque")
    # Articulated 4-legged walnut console table with drawers & brass pulls under Heritage Timeline Exhibit!
    mb_int.add_box_uv(7.45, 9.35, 4.45, 6.55, z0 + 0.002, z0 + 0.015, "rug_navy")
    mb_int.add_box_uv(7.65, 9.25, 0.30, 0.76, z0 + 0.72, z0 + 0.765, "walnut_trim")
    mb_int.add_box_uv(7.69, 9.21, 0.32, 0.74, z0 + 0.56, z0 + 0.716, "walnut_trim")
    for du in (7.74, 8.48):
        mb_int.add_box_uv(du, du + 0.68, 0.742, 0.762, z0 + 0.58, z0 + 0.70, "oak_cabinet")
        mb_int.add_box_uv(du + 0.31, du + 0.37, 0.765, 0.785, z0 + 0.63, z0 + 0.65, "brass_metal")
    for lu in (7.71, 9.19):
        for lv in (0.34, 0.72):
            mb_int.add_box_uv(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, z0 + 0.004, z0 + 0.556, "walnut_trim")
    add_office_chair_uv(mb_int, 7.65, 5.75, z0, yaw_deg=0.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, 9.15, 5.75, z0, yaw_deg=180.0, mat="leather_cognac")
    mb_int.add_cyl_uv(8.40, 5.75, z0 + 0.016, z0 + 0.48, 0.04, 0.035, "walnut_trim", segs=16)
    mb_int.add_cyl_uv(8.40, 5.75, z0 + 0.484, z0 + 0.52, 0.36, 0.36, "walnut_trim", segs=24)
    add_ceiling_drum_light_uv(mb_int, 8.35, 5.45, zc)
    add_ceiling_drum_light_uv(mb_int, 8.35, 2.25, zc)

    # =========================================================================
    # 4. ROOM 7 — 2F SOUTH GABLE SENIOR FELLOW SUITE (+ North Reading Lounge!)
    # =========================================================================
    mb_int.add_box_uv(1.55, 5.25, -9.25, -5.25, z0 + 0.002, z0 + 0.015, "rug_burgundy")
    add_desk_workstation_uv(mb_int, 3.45, -7.25, z0, width=1.65, depth=0.78, face_dir="+v", wood_mat="walnut_trim", dual_monitor=False)
    add_office_chair_uv(mb_int, 3.45, -8.02, z0, yaw_deg=90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, 2.55, -5.85, z0, yaw_deg=-45.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, 4.35, -5.85, z0, yaw_deg=-135.0, mat="leather_cognac")
    add_open_bookcase_uv(mb_int, 1.24, -6.45, z0, width=1.75, depth=0.38, height=2.05, face_dir="+u", wood_mat="walnut_trim", seed=2194)
    # Furnished North Reading Alcove (fills north half of 2F South Suite cleanly in 24_cutaway!)
    mb_int.add_box_uv(1.65, 5.15, -3.75, -1.15, z0 + 0.002, z0 + 0.015, "rug_gold")
    add_office_chair_uv(mb_int, 2.35, -2.45, z0, yaw_deg=0.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, 4.55, -2.45, z0, yaw_deg=180.0, mat="leather_cognac")
    mb_int.add_cyl_uv(3.45, -2.45, z0 + 0.016, z0 + 0.48, 0.045, 0.04, "walnut_trim", segs=16)
    mb_int.add_cyl_uv(3.45, -2.45, z0 + 0.484, z0 + 0.52, 0.48, 0.48, "walnut_trim", segs=24)
    # Framed J. C. Allen heritage print on West knee wall
    mb_int.add_box_uv(0.97, 1.01, -4.15, -3.15, z0 + 0.95, z0 + 1.82, "walnut_trim")
    mb_int.add_sign_quad_uv(1.015, -3.65, z0 + 1.385, 0.92, 0.78, "+u", "tex_allen_photo")
    add_ceiling_drum_light_uv(mb_int, 3.45, -7.25, zc)
    add_ceiling_drum_light_uv(mb_int, 3.45, -2.45, zc)

    # =========================================================================
    # 5. ROOM 8 — 2F EAST GABLE SENIOR FELLOW SUITE (Unique Purdue Engineering Mall Art!)
    # =========================================================================
    mb_int.add_box_uv(6.65, 10.35, -4.85, -2.55, z0 + 0.002, z0 + 0.015, "rug_gold")
    add_desk_workstation_uv(mb_int, 9.05, -3.72, z0, width=1.55, depth=0.75, face_dir="-u", wood_mat="oak_cabinet", dual_monitor=False)
    add_office_chair_uv(mb_int, 9.78, -3.72, z0, yaw_deg=180.0, mat="leather_dark")
    add_office_chair_uv(mb_int, 7.65, -3.72, z0, yaw_deg=0.0, mat="leather_cognac")
    add_open_bookcase_uv(mb_int, 7.65, -4.98, z0, width=1.65, depth=0.38, height=2.05, face_dir="+v", wood_mat="oak_cabinet", seed=2195)
    mb_int.add_box_uv(7.35, 8.25, -2.22, -2.18, z0 + 0.95, z0 + 1.92, "walnut_trim")
    mb_int.add_sign_quad_uv(7.80, -2.226, z0 + 1.435, 0.80, 0.88, "-v", "tex_campus_quad")
    add_ceiling_drum_light_uv(mb_int, 8.45, -3.72, zc)

    # =========================================================================
    # 6. ROOM 9 — 2F WEST WING COLLABORATION ROOM & 2F SUBWAY-TILED RESTROOM
    # =========================================================================
    add_restroom_fixtures_uv(mb_int, -9.16, -6.58, 2.00, 4.05, z0)
    add_ceiling_drum_light_uv(mb_int, -7.85, 3.05, zc, r=0.18)

    # 6-Seat Dressed Oak Collaboration Table under twin North Slate Dormers!
    mb_int.add_box_uv(-5.15, -1.25, 3.15, 5.75, z0 + 0.002, z0 + 0.015, "rug_navy")
    mb_int.add_box_uv(-4.45, -1.95, 3.88, 5.02, z0 + 0.72, z0 + 0.765, "oak_cabinet")
    mb_int.add_box_uv(-4.05, -3.75, 4.18, 4.72, z0 + 0.018, z0 + 0.716, "oak_cabinet")
    mb_int.add_box_uv(-2.65, -2.35, 4.18, 4.72, z0 + 0.018, z0 + 0.716, "oak_cabinet")
    # Dressed collaboration tabletop: speakerphone pod, portfolios & mugs!
    mb_int.add_cyl_uv(-3.20, 4.45, z0 + 0.769, z0 + 0.798, 0.14, 0.12, "bronze_frame", segs=16)
    for pu in (-3.85, -2.55):
        mb_int.add_box_uv(pu - 0.14, pu + 0.14, 4.72, 4.94, z0 + 0.769, z0 + 0.785, "leather_dark")
        mb_int.add_box_uv(pu - 0.14, pu + 0.14, 3.96, 4.18, z0 + 0.769, z0 + 0.785, "leather_dark")
        mb_int.add_cyl_uv(pu + 0.21, 4.82, z0 + 0.769, z0 + 0.855, 0.034, 0.034, "porcelain_white", segs=12)
        mb_int.add_cyl_uv(pu - 0.21, 4.08, z0 + 0.769, z0 + 0.855, 0.034, 0.034, "porcelain_white", segs=12)
    for cu in (-3.85, -2.55):
        add_office_chair_uv(mb_int, cu, 5.45, z0, yaw_deg=-90.0, mat="leather_dark")
        add_office_chair_uv(mb_int, cu, 3.45, z0, yaw_deg=90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, -4.92, 4.45, z0, yaw_deg=0.0, mat="leather_dark")
    add_office_chair_uv(mb_int, -1.48, 4.45, z0, yaw_deg=180.0, mat="leather_dark")
    # Unique INDIANA REGIONAL COLLABORATION Project Board on South knee wall (ZERO duplication of 17_int!)
    mb_int.add_box_uv(-4.25, -2.15, 1.965, 2.00, z0 + 0.88, z0 + 2.15, "bronze_frame")
    mb_int.add_sign_quad_uv(-3.20, 2.006, z0 + 1.515, 1.98, 1.18, "+v", "tex_collab_board")
    # Stocked open-front oak bookcase along West wall of Collaboration Room
    add_open_bookcase_uv(mb_int, -6.18, 5.25, z0, width=1.65, depth=0.38, height=2.05, face_dir="+u", wood_mat="oak_cabinet", seed=2196)
    add_ceiling_drum_light_uv(mb_int, -3.20, 4.45, zc, r=0.26)
    add_ceiling_drum_light_uv(mb_int, -7.85, 5.35, zc, r=0.20)
