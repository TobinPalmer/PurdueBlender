"""Floor 2 (North Oriel Academic Study Lounge, 7 Furnished Chapter Suites & Restroom) + Floor 3 (Vaulted Gamma Omicron Ritual Hall, Dormer Suites & 1963 Cold-Air Dorm) + 20 Invisible Cycles Lights."""
from __future__ import annotations

import bpy
from ato_core import (
    MeshBuilder,
    add_baseboard_strip_uv,
    add_ceiling_drum_uv,
    add_partition_with_doors_uv,
    uv_to_world,
)
from ato_furniture import (
    add_ada_restroom_uv,
    add_bookcase_uv,
    add_chair_uv,
    add_dorm_suite_uv,
    add_open_laptop_uv,
    add_sofa_uv,
)


def build_interior_f2(mb_f2: MeshBuilder, mb_c2: MeshBuilder) -> None:
    """Build complete Floor 2 interior (Z = 4.25..7.15 m): North Oriel Study Lounge, 7 Suites & Brothers' Restroom."""
    z0 = 4.25
    zc = 7.15

    # Floor 2 slabs w/ TRUE OPEN STAIRWELL CUT-OUT (u ∈ [-4.08, -2.48], v ∈ [-4.02, -0.46]) & separate ceilings (0 SAT!)
    mb_f2.add_box_uv(-11.24, -8.18, -0.56, 3.58, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(-9.36, 5.34, 3.64, 18.48, z0 - 0.014, z0, "oak_floor")
    # Split mid-south Floor 2 oak slab cleanly around the open Grand Stairwell shaft!
    mb_f2.add_box_uv(-7.88, 4.24, -18.43, -4.03, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(-7.88, 4.24, -0.45, 3.58, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(-7.88, -4.09, -4.02, -0.46, z0 - 0.014, z0, "oak_floor")
    mb_f2.add_box_uv(-2.47, 4.24, -4.02, -0.46, z0 - 0.014, z0, "oak_floor")
    # Trimmed dark-oak stairwell rim fascia & grounded 2F oak guardrail w/ corner newel + turned balusters!
    mb_f2.add_box_uv(-4.08, -4.02, -4.02, -0.46, 4.155, z0 + 0.004, "walnut_dark")
    mb_f2.add_box_uv(-4.02, -2.50, -0.48, -0.43, 4.155, z0 + 0.004, "walnut_dark")
    mb_f2.add_box_uv(-4.02, -2.50, -4.05, -4.00, 4.155, z0 + 0.004, "walnut_dark")
    # 2F Guardrail along West edge (u = -4.04) & North edge (v = -0.46) of open stairwell (South edge open to step off top tread!)
    mb_f2.add_cyl_uv(-4.02, -4.02, z0 + 0.010, z0 + 0.96, 0.068, 0.062, "walnut_dark", segs=8)
    mb_f2.add_box_uv(-4.06, -3.98, -3.94, -0.58, z0 + 0.88, z0 + 0.94, "walnut_dark")
    for k in range(11):
        bv = -3.80 + k * 0.30
        mb_f2.add_cyl_uv(-4.02, bv, z0 + 0.010, z0 + 0.872, 0.020, 0.016, "walnut_dark", segs=8)
    mb_f2.add_box_uv(-3.84, -2.50, -0.50, -0.42, z0 + 0.88, z0 + 0.94, "walnut_dark")
    for k in range(5):
        bu = -3.66 + k * 0.26
        mb_f2.add_cyl_uv(bu, -0.46, z0 + 0.010, z0 + 0.872, 0.020, 0.016, "walnut_dark", segs=8)
    # Floor 2 Ceilings extending cleanly flush to North plaster wall (v = 18.52 -> ZERO ceiling shadow gap in 18_int!)
    mb_c2.add_box_uv(-11.22, -8.16, -0.54, 3.56, zc, zc + 0.07, "ceiling_white")
    mb_c2.add_box_uv(-9.36, 5.34, 3.64, 18.52, zc, zc + 0.07, "ceiling_white")
    mb_c2.add_box_uv(-7.86, 4.22, -18.41, 3.58, zc, zc + 0.07, "ceiling_white")

    # Central N-S Double-Loaded Chapter Corridor (u = -2.40..-0.35, flush T-joints + walnut crown molding -> ZERO slits!)
    add_partition_with_doors_uv(mb_f2, "u", -2.40, -13.55, 12.10, z0, zc, [(-11.8, -10.6, 2.28), (-7.0, -5.8, 2.28), (0.6, 2.4, 2.28), (7.0, 8.2, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", -0.35, -13.55, 12.10, z0, zc, [(-11.0, -9.8, 2.28), (-3.8, -2.6, 2.28), (7.0, 8.2, 2.28)], "plaster_warm")
    # North Oriel Study Lounge divider (v = 12.20, centered corridor archway u = -2.05..-0.70!)
    add_partition_with_doors_uv(mb_f2, "v", 12.20, -9.36, 5.34, z0, zc, [(-2.05, -0.70, 2.38)], "plaster_warm")
    # Cross dividers between West & East Chapter Suites (2F Stairwell Landing spans v = -4.85..+4.10 opening cleanly around stairwell!)
    add_partition_with_doors_uv(mb_f2, "v", 4.10, -9.36, -2.505, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -4.85, -7.88, -2.505, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -9.20, -7.88, -2.505, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", 4.25, -0.245, 5.30, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "v", -7.20, -0.245, 4.24, z0, zc, [], "plaster_warm")
    # South Wing divider (v = -13.65, opens into 2F Brothers' Restroom & SW/SE Suites!)
    add_partition_with_doors_uv(mb_f2, "v", -13.65, -7.88, 4.24, z0, zc, [(-2.05, -0.70, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", -2.40, -18.43, -13.755, z0, zc, [(-16.6, -15.4, 2.28)], "plaster_warm")
    add_partition_with_doors_uv(mb_f2, "u", 0.50, -18.43, -13.755, z0, zc, [(-16.6, -15.4, 2.28)], "plaster_warm")

    # Continuous Walnut Crown Molding along 2F Corridor + Oriel Study Lounge North/South ceiling + Framed Corridor Artwork
    mb_f2.add_box_uv(-2.322, -2.296, -13.52, 12.08, zc - 0.072, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-0.454, -0.428, -13.52, 12.08, zc - 0.072, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-9.34, 5.30, 18.47, 18.515, zc - 0.075, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-9.34, 5.30, 12.285, 12.33, zc - 0.075, zc - 0.013, "walnut_dark")
    mb_f2.add_box_uv(-2.32, -2.26, 2.80, 4.80, z0 + 1.05, z0 + 2.18, "walnut_dark")
    mb_f2.add_sign_quad_uv(-2.248, 3.80, z0 + 1.615, 1.84, 1.00, "+u", "tex_composite")
    mb_f2.add_box_uv(-2.32, -2.27, -7.80, -6.50, z0 + 1.25, z0 + 2.15, "walnut_dark")
    mb_f2.add_sign_quad_uv(-2.258, -7.15, z0 + 1.70, 1.12, 0.78, "+u", "tex_art_purdue")
    mb_f2.add_box_uv(-0.48, -0.43, -7.80, -6.50, z0 + 1.25, z0 + 2.15, "walnut_dark")
    mb_f2.add_sign_quad_uv(-0.492, -7.15, z0 + 1.70, 1.12, 0.78, "-u", "tex_maltese_crest")

    # Continuous Perimeter Walnut Baseboards on 2F exterior walls (skipping all cross-partitions -> 0 SAT!)
    add_baseboard_strip_uv(mb_f2, "u", -9.39, +1, 3.82, 18.48, z0, skips=[(3.98, 4.22), (12.08, 12.32)])
    add_baseboard_strip_uv(mb_f2, "v", 18.53, -1, -9.34, 5.32, z0)
    add_baseboard_strip_uv(mb_f2, "u", 5.37, -1, 3.82, 18.48, z0, skips=[(4.12, 4.38), (12.08, 12.32)])
    add_baseboard_strip_uv(mb_f2, "u", -7.92, +1, -18.40, -0.92, z0, skips=[(-13.78, -13.52), (-9.32, -9.08), (-4.98, -4.72)])
    add_baseboard_strip_uv(mb_f2, "u", 4.27, -1, -18.40, 3.60, z0, skips=[(-13.78, -13.52), (-7.32, -7.08)])

    # 2F NORTH ORIEL ACADEMIC STUDY LOUNGE (u ∈ [-9.35, +5.30], v ∈ [+12.35, +18.45] — bookcase on South wall, 0 blocked glazing at 0.50 m!)
    mb_f2.add_box_uv(-5.40, 1.60, 13.40, 17.60, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    mb_f2.add_box_uv(-3.80, -0.40, 14.85, 16.15, z0 + 0.72, z0 + 0.768, "walnut_dark")
    for lu in (-3.20, -1.00):
        mb_f2.add_box_uv(lu - 0.08, lu + 0.08, 15.15, 15.85, z0 + 0.026, z0 + 0.712, "walnut_dark")
    for cu in (-3.15, -2.10, -1.05):
        add_chair_uv(mb_f2, cu, 14.52, z0 + 0.016, yaw_deg=90.0)
        add_chair_uv(mb_f2, cu, 16.48, z0 + 0.016, yaw_deg=-90.0)
        add_open_laptop_uv(mb_f2, cu, 15.22, z0 + 0.768, yaw_deg=90.0)
    # Twin warm brass & glowing table lamps on the Oriel study table for warm ambient glow in 18_int!
    for lu in (-3.48, -0.72):
        mb_f2.add_cyl_uv(lu, 15.82, z0 + 0.776, z0 + 0.80, 0.070, 0.070, "brass_metal", segs=14)
        mb_f2.add_cyl_uv(lu, 15.82, z0 + 0.808, z0 + 1.05, 0.014, 0.014, "brass_metal", segs=10)
        mb_f2.add_cyl_uv(lu, 15.82, z0 + 1.058, z0 + 1.24, 0.13, 0.09, "lamp_shade", segs=16)
    mb_f2.add_box_uv(-7.60, -4.60, 12.28, 12.34, z0 + 1.05, z0 + 2.28, "walnut_dark")
    mb_f2.add_sign_quad_uv(-6.10, 12.352, z0 + 1.665, 2.86, 1.12, "+v", "tex_study_board")
    add_sofa_uv(mb_f2, 2.40, 15.50, z0 + 0.016, length=2.25, yaw_deg=180.0, mat="leather_cognac")
    add_bookcase_uv(mb_f2, 3.10, 12.50, z0, width=2.20, depth=0.36, height=2.05, face_dir="+v", seed=1045)

    # 8 Richly Furnished 2F Chapter Suites (including 2F SE Executive Suite — ZERO bare rooms in 24_cutaway!)
    add_dorm_suite_uv(mb_f2, -9.32, -2.52, 4.25, 12.05, z0, head_side="u0", south_wall_v=4.17)      # 2F NW Suite (19_int!)
    add_dorm_suite_uv(mb_f2, -7.85, -2.52, -9.05, -4.98, z0, head_side="u0", south_wall_v=-9.12)    # 2F Mid-West Suite
    add_dorm_suite_uv(mb_f2, -7.85, -2.52, -13.50, -9.35, z0, head_side="u0", south_wall_v=-13.58)  # 2F SW Suite
    add_dorm_suite_uv(mb_f2, -7.85, -2.52, -18.35, -13.80, z0, head_side="u0")                      # 2F South-End Suite
    add_dorm_suite_uv(mb_f2, -0.22, 5.30, 4.40, 12.05, z0, head_side="u1")                          # 2F NE Suite
    add_dorm_suite_uv(mb_f2, -0.22, 4.20, -7.05, 3.95, z0, head_side="u1")                          # 2F Mid-East Suite
    add_dorm_suite_uv(mb_f2, -0.22, 4.20, -13.50, -7.35, z0, head_side="u1")                        # 2F SE-Mid Suite
    # 2F SE Corner Executive Study Suite (u ∈ [+0.62, +4.18], v ∈ [-18.36, -13.78] — clear of South & East 2F windows at >0.8 m!)
    mb_f2.add_box_uv(1.05, 3.80, -17.75, -14.35, z0 + 0.010, z0 + 0.020, "ato_azure")
    # Bed along North solid partition wall (v = -14.95..-13.90, u = 1.65..3.65 -> cleanly clear of East & South windows!)
    mb_f2.add_box_uv(1.65, 3.65, -13.92, -13.86, z0 + 0.028, z0 + 1.06, "walnut_dark")
    mb_f2.add_box_uv(1.65, 3.65, -14.92, -13.93, z0 + 0.16, z0 + 0.34, "walnut_dark")
    mb_f2.add_box_uv(1.68, 3.62, -14.90, -13.95, z0 + 0.348, z0 + 0.54, "bed_white")
    mb_f2.add_box_uv(1.75, 3.55, -14.88, -14.22, z0 + 0.548, z0 + 0.588, "ato_azure")
    mb_f2.add_box_uv(1.85, 3.45, -14.84, -14.52, z0 + 0.595, z0 + 0.610, "ato_gold")
    mb_f2.add_box_uv(1.05, 1.55, -14.38, -13.90, z0 + 0.028, z0 + 0.56, "walnut_dark")
    mb_f2.add_cyl_uv(1.30, -14.14, z0 + 0.568, z0 + 0.72, 0.052, 0.030, "brass_metal", segs=12)
    mb_f2.add_cyl_uv(1.30, -14.14, z0 + 0.728, z0 + 0.90, 0.12, 0.085, "lamp_shade", segs=16)
    # Study desk + laptop + chair + low bookcase centered along West/Center floor clear of windows!
    mb_f2.add_box_uv(1.25, 2.55, -17.35, -16.72, z0 + 0.72, z0 + 0.76, "oak_warm")
    mb_f2.add_box_uv(1.28, 1.62, -17.32, -16.75, z0 + 0.028, z0 + 0.712, "oak_warm")
    mb_f2.add_box_uv(2.45, 2.52, -17.32, -16.75, z0 + 0.028, z0 + 0.712, "oak_warm")
    add_open_laptop_uv(mb_f2, 1.95, -17.04, z0 + 0.76, yaw_deg=-90.0)
    add_chair_uv(mb_f2, 1.95, -16.38, z0 + 0.016, yaw_deg=-90.0)
    add_bookcase_uv(mb_f2, 0.84, -17.55, z0, width=1.20, depth=0.34, height=1.80, face_dir="+u", seed=1049)
    # 2F Gothic Tower Reading Alcove (u ∈ [-11.20, -8.25], v ∈ [-0.50, +3.50]) & 2F Stairwell Landing Console
    add_sofa_uv(mb_f2, -9.60, 1.50, z0 + 0.016, length=2.10, yaw_deg=180.0, mat="leather_dark")
    add_bookcase_uv(mb_f2, -5.80, 3.84, z0, width=1.60, depth=0.34, height=1.85, face_dir="-v", seed=1048)
    # 2F Brothers' Tiled Restroom (u ∈ [-2.32, +0.42], v ∈ [-18.38, -13.78])
    add_ada_restroom_uv(mb_f2, -2.32, 0.42, -18.38, -13.78, z0)

    for lu, lv in ((-1.38, -10.5), (-1.38, -2.0), (-1.38, 7.5), (-2.0, 15.5), (-6.0, 8.2), (-5.2, -11.4), (-5.6, -1.5), (2.5, 8.0), (2.0, -1.5), (2.4, -16.0), (-0.95, -16.0)):
        add_ceiling_drum_uv(mb_c2, lu, lv, zc, r=0.22)


def build_interior_f3(mb_f3: MeshBuilder, mb_c3: MeshBuilder) -> None:
    """Build complete Floor 3 interior (Z = 7.25..9.42 m) strictly >= 0.35 m inside ALL sloped slate roofs:
    Vaulted Gamma Omicron Ritual Hall, Plastered West Dormer Alcoves & 1963 East Dormitory Suites (ZERO exterior poke-through, ZERO raw slate/brick indoors!)."""
    z0 = 7.25
    zc = 9.42

    # Stepped Floor 3 Slabs & Separate Ceilings STRICTLY inside the sloped hipped slate roof planes!
    # South 1963 wing (v ∈ [-16.85, +4.48], u ∈ [-5.05, +4.24])
    mb_f3.add_box_uv(-5.05, 4.24, -16.85, 4.48, z0 - 0.014, z0, "oak_floor")
    mb_c3.add_box_uv(-5.04, 4.23, -16.84, 4.48, zc, zc + 0.07, "ceiling_white")
    # North 1920 wing dormer zone (v ∈ [+4.50, +14.95], u ∈ [-6.20, +4.86] -> meets East 3F shed dormer plaster!)
    mb_f3.add_box_uv(-6.20, 4.86, 4.50, 14.95, z0 - 0.014, z0, "oak_floor")
    mb_c3.add_box_uv(-6.19, 4.85, 4.50, 14.95, zc, zc + 0.07, "ceiling_white")
    # North 1920 wing NE hip setback zone (v ∈ [+14.97, +16.85], u ∈ [-6.20, +2.60] -> 100% clear of NE roof hip!)
    mb_f3.add_box_uv(-6.20, 2.60, 14.97, 16.85, z0 - 0.014, z0, "oak_floor")
    mb_c3.add_box_uv(-6.19, 2.59, 14.97, 16.85, zc, zc + 0.07, "ceiling_white")

    # Plastered Exterior-Edge Attic Knee/Perimeter Walls (sealing 100% of Floor 3 against raw slate, brick & sky!)
    # South 1963 Ritual Hall South wall (v = -16.80 -> solid backdrop behind Α Τ Ω Ritual Banner!) & West wall (u = -5.00)
    add_partition_with_doors_uv(mb_f3, "v", -16.80, -4.92, 4.22, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "u", -5.00, -16.72, 4.395, z0, zc, [], "plaster_warm")
    # Seal SW Ritual Hall corner light-tight (ZERO 1-pixel vertical slit on far-right wall in 21_int, 0 SAT!)
    mb_f3.add_box_uv(-4.925, -4.855, -16.725, -16.655, z0 + 0.012, zc - 0.008, "plaster_warm")
    # Continuous partition at v = +4.50 spanning cleanly from North West knee wall (-6.065) to Corridor (-2.505) -> ZERO vertical seam in 22_int!
    add_partition_with_doors_uv(mb_f3, "v", 4.50, -6.065, -2.505, z0, zc, [], "plaster_warm")
    # North 1920 West knee wall (u = -6.15, v = +4.56..+16.70) with TWO wide cased plastered dormer alcoves (v = 7.55..9.45 & 12.05..13.95)!
    add_partition_with_doors_uv(mb_f3, "u", -6.15, 4.56, 16.70, z0, zc, [(7.55, 9.45, 2.08), (12.05, 13.95, 2.08)], "plaster_warm")
    # Finished warm-plaster Dormer Alcove Liners reaching cleanly from u = -6.255 out to the West wall dormer glazing at u = -9.38 (ZERO raw brick/slate, 0 SAT!)
    for dvc in (8.50, 13.00):
        mb_f3.add_box_uv(-9.36, -6.255, dvc - 0.96, dvc + 0.96, z0 - 0.014, z0 + 0.42, "oak_floor")
        mb_f3.add_box_uv(-9.36, -6.255, dvc - 0.98, dvc - 0.93, z0 + 0.428, zc - 0.010, "plaster_warm")
        mb_f3.add_box_uv(-9.36, -6.255, dvc + 0.93, dvc + 0.98, z0 + 0.428, zc - 0.010, "plaster_warm")
        mb_c3.add_box_uv(-9.36, -6.255, dvc - 0.98, dvc + 0.98, zc, zc + 0.07, "ceiling_white")
    # North attic closure wall (v = +16.80) + NE hip setback closure (u = +2.55, v = 15.02..16.70 & v = +14.95, u = 2.65..4.82)
    add_partition_with_doors_uv(mb_f3, "v", 16.80, -6.065, 2.46, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "u", 2.55, 15.04, 16.70, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", 14.95, 2.65, 4.82, z0, zc, [], "plaster_warm")
    # Step return connecting East 1963 wall (u = +4.24) to East 3F Shed Dormer (u = +4.86) at v = +4.50
    add_partition_with_doors_uv(mb_f3, "v", 4.50, 4.26, 4.82, z0, zc, [], "plaster_warm")

    # 3F Corridor & Vaulted Ritual Hall / Dormer Suite Interior Partitions (0 SAT!)
    add_partition_with_doors_uv(mb_f3, "u", -2.40, -8.40, 16.68, z0, zc, [(-5.0, -3.8, 2.08), (5.8, 7.0, 2.08), (12.0, 13.2, 2.08)], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "u", -0.35, -8.40, 16.68, z0, zc, [(-5.0, -3.8, 2.08), (5.8, 7.0, 2.08)], "plaster_warm")
    # South Vaulted Gamma Omicron Ritual & Chapter Meeting Hall divider (v = -8.50, u = -4.90..+4.20!)
    add_partition_with_doors_uv(mb_f3, "v", -8.50, -4.90, 4.20, z0, zc, [(-2.15, -0.60, 2.10)], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", 10.60, -6.05, -2.505, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_f3, "v", 4.50, -0.245, 4.20, z0, zc, [], "plaster_warm")
    # Perimeter Walnut Baseboards on East 1963 & East Shed Dormer walls!
    add_baseboard_strip_uv(mb_f3, "u", 4.22, -1, -16.70, 4.40, z0, skips=[(-8.62, -8.38)])
    add_baseboard_strip_uv(mb_f3, "u", 4.86, -1, 4.60, 14.85, z0)

    # GRAND 3F GAMMA OMICRON RITUAL & CHAPTER MEETING HALL (u ∈ [-4.90, +4.20], v ∈ [-16.72, -8.60]!)
    for bv in (-15.0, -12.6, -10.2):
        mb_c3.add_box_uv(-4.92, 4.18, bv - 0.10, bv + 0.10, zc - 0.14, zc - 0.012, "walnut_dark")
    # Azure-Blue Carpet Aisle & Raised Walnut Officer Dais along sealed South plaster wall (v = -16.70..-15.15)
    mb_f3.add_box_uv(-1.15, 0.45, -15.10, -8.80, z0 + 0.010, z0 + 0.020, "ato_azure")
    mb_f3.add_box_uv(-2.85, 2.15, -16.68, -15.15, z0 + 0.010, z0 + 0.18, "walnut_dark")
    # Articulated Officer Lectern (45-in authentic height -> ZERO occlusion of Α Τ Ω banner motto line above!)
    mb_f3.add_box_uv(-0.79, 0.09, -15.70, -15.20, z0 + 0.188, z0 + 0.27, "walnut_dark")
    mb_f3.add_box_uv(-0.73, 0.03, -15.66, -15.24, z0 + 0.278, z0 + 1.07, "walnut_dark")
    mb_f3.add_box_uv(-0.65, -0.05, -15.232, -15.216, z0 + 0.34, z0 + 0.99, "oak_warm")
    mb_f3.add_box_uv(-0.75, 0.05, -15.232, -15.208, z0 + 1.00, z0 + 1.045, "ato_gold")
    mb_f3.add_box_uv(-0.43, -0.27, -15.208, -15.194, z0 + 0.62, z0 + 0.78, "ato_gold")
    mb_f3.add_box_uv(-0.81, 0.11, -15.72, -15.18, z0 + 1.078, z0 + 1.14, "oak_warm")
    mb_f3.add_box_uv(-0.55, -0.15, -15.60, -15.32, z0 + 1.148, z0 + 1.182, "ato_azure")
    for ou in (-1.85, -0.35, 1.15):
        add_chair_uv(mb_f3, ou, -16.25, z0 + 0.188, yaw_deg=90.0, seat_mat="ato_azure")
    # Grand Azure-Blue & Old-Gold "Α Τ Ω • GAMMA OMICRON • PURDUE" Dais Banner raised +25 cm cleanly above lectern!
    mb_f3.add_box_uv(-1.80, 1.10, -16.72, -16.65, z0 + 1.24, z0 + 2.12, "walnut_dark")
    mb_f3.add_sign_quad_uv(-0.35, -16.638, z0 + 1.68, 2.74, 0.80, "+v", "tex_chapter_banner")
    # 3 Tiered Rows of Dark-Oak Chapter Benches flanking Azure Aisle!
    for rv in (-14.10, -12.50, -10.90):
        for bu0, bu1 in ((-4.35, -1.45), (0.75, 3.65)):
            mb_f3.add_box_uv(bu0, bu1, rv - 0.24, rv + 0.24, z0 + 0.44, z0 + 0.49, "oak_warm")
            mb_f3.add_box_uv(bu0, bu1, rv + 0.18, rv + 0.24, z0 + 0.50, z0 + 0.90, "walnut_dark")
            for lu in (bu0 + 0.10, bu1 - 0.10):
                mb_f3.add_box_uv(lu - 0.035, lu + 0.035, rv - 0.20, rv + 0.20, z0 + 0.010, z0 + 0.432, "walnut_dark")

    # 3F West Dormer Suites (22_int hero dormer suite!) + 3F SW Quiet Study & East 1963 Dormitory Suites strictly inside plastered knee walls!
    add_dorm_suite_uv(mb_f3, -6.02, -2.52, 4.65, 10.45, z0, head_side="u0", south_wall_v=4.58)   # 3F West Dormer Suite (22_int!)
    add_dorm_suite_uv(mb_f3, -6.02, -2.52, 10.75, 16.65, z0, head_side="u0", south_wall_v=10.68)
    # 3F SW Chapter Archive & Study Gallery (u ∈ [-4.88, -2.52], v ∈ [-8.35, +4.35] -> clean tailored furniture, 0 SAT!)
    mb_f3.add_box_uv(-4.36, -2.75, -7.20, 3.20, z0 + 0.010, z0 + 0.020, "ato_azure")
    add_bookcase_uv(mb_f3, -4.65, -2.00, z0, width=2.40, depth=0.36, height=1.95, face_dir="+u", seed=1046)
    add_bookcase_uv(mb_f3, -4.65, 1.40, z0, width=2.40, depth=0.36, height=1.95, face_dir="+u", seed=1047)
    mb_f3.add_box_uv(-4.20, -3.10, -6.80, -5.00, z0 + 0.72, z0 + 0.768, "walnut_dark")
    for lv in (-6.65, -5.15):
        mb_f3.add_box_uv(-4.10, -3.20, lv - 0.04, lv + 0.04, z0 + 0.026, z0 + 0.712, "walnut_dark")
    add_chair_uv(mb_f3, -2.85, -5.90, z0 + 0.016, yaw_deg=180.0)
    add_open_laptop_uv(mb_f3, -3.65, -5.90, z0 + 0.768, yaw_deg=180.0)
    add_dorm_suite_uv(mb_f3, -0.22, 4.76, 4.65, 14.80, z0, head_side="u1")
    # 3F SE East Suite starts at v0=-5.55 (solid brick pier cleanly between East 3F windows -7.6..-6.0 and -2.0..-0.4 -> 0 blocked at 0.50 m!)
    add_dorm_suite_uv(mb_f3, -0.22, 4.16, -5.55, 4.35, z0, head_side="u1")

    for lu, lv in ((-0.35, -13.8), (-0.35, -11.4), (-1.38, 0.0), (-1.38, 8.5), (-4.25, 7.6), (2.2, 9.6), (2.0, -2.0)):
        add_ceiling_drum_uv(mb_c3, lu, lv, zc, r=0.22)


def add_interior_lights(collection: bpy.types.Collection, parent: bpy.types.Object) -> None:
    """Add 20 completely invisible native Cycles AREA lights across all 3 floors (camera, glossy & transmission invisible!)."""
    specs = [
        # Floor 1 (z = 3.88)
        ("ATO_Light_F1_Foyer", -5.8, 1.5, 3.88, 2.8, 2.6, 220.0),
        ("ATO_Light_F1_LivingN", 0.5, 13.5, 3.88, 3.2, 3.2, 260.0),
        ("ATO_Light_F1_LivingW", -5.8, 10.0, 3.88, 2.8, 3.2, 240.0),
        ("ATO_Light_F1_Billiards", 1.35, -0.8, 3.88, 2.6, 3.0, 230.0),
        ("ATO_Light_F1_Dining", -2.0, -9.4, 3.88, 3.6, 3.6, 260.0),
        ("ATO_Light_F1_Kitchen", 8.6, 13.7, 3.88, 2.6, 2.6, 230.0),
        ("ATO_Light_F1_Library", -4.8, -16.0, 3.88, 2.6, 2.2, 220.0),
        ("ATO_Light_F1_Restroom", -0.05, -16.0, 3.88, 1.4, 1.8, 165.0),
        # Floor 2 (z = 6.92)
        ("ATO_Light_F2_HallS", -1.38, -6.5, 6.92, 1.4, 3.8, 155.0),
        ("ATO_Light_F2_HallN", -1.38, 5.5, 6.92, 1.4, 3.8, 155.0),
        ("ATO_Light_F2_Oriel", -2.0, 15.5, 6.92, 5.2, 3.2, 380.0),
        ("ATO_Light_F2_SuiteNW", -6.0, 8.2, 6.92, 2.4, 2.6, 180.0),
        ("ATO_Light_F2_SuiteSW", -5.2, -10.4, 6.92, 2.2, 2.4, 170.0),
        ("ATO_Light_F2_SuiteNE", 2.5, 8.0, 6.92, 2.2, 2.4, 170.0),
        ("ATO_Light_F2_SuiteSE", 2.0, -4.0, 6.92, 2.2, 2.6, 170.0),
        ("ATO_Light_F2_Bath", -0.95, -16.0, 6.92, 1.4, 1.8, 155.0),
        # Floor 3 (z = 9.20 -> strictly below 9.42 m ceiling!)
        ("ATO_Light_F3_Ritual", -0.35, -12.6, 9.20, 3.4, 3.2, 250.0),
        ("ATO_Light_F3_Hall", -1.38, 4.0, 9.20, 1.4, 4.0, 155.0),
        ("ATO_Light_F3_SuiteW", -4.25, 7.6, 9.20, 2.2, 2.6, 175.0),
        ("ATO_Light_F3_SuiteE", 2.2, 9.0, 9.20, 2.2, 3.0, 175.0),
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
