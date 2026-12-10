"""Photo-faithful Level 1 Interiors for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`).
1:1 faithful to Flad Architects, MSKTD & Associates & Pepper Construction official interior photography:
- 2-Story Main Atrium Commons, Warm-Oak Slatted Feature Wall, Living-Moss ABE Wall & Department Reception (flad_01/04/05/12, msktd_05/07/09)
- 2-Story West High-Bay Agricultural Machinery & Bioprocess Lab w/ Steel Joists, Yellow Crane & John Deere Tractor (flad_06, pepper_05)
- Lime-Green Makerspace & Senior Capstone Design Studio (flad_02, msktd_10)
- Department Breakroom Waterfall Quartz Island (pepper_02)
- Burnt-Orange Terracotta Accent ADA Restroom w/ Wood-Framed Mirrors & 3 Hollow Porcelain Sinks (pepper_04)
- Historic 1928 North Wing Heritage Vestibule & Faculty Advising Offices!
"""

import math
from abe_core import Z_L1_CEIL, Z_L1_TOP, Z_L2_CEIL
from abe_mesh import (
    add_ag_tractor, add_area_light, add_baseboard, add_chair, add_hollow_sink,
    add_indoor_plant, add_linear_led, add_sculpted_toilet, add_sofa, build_partition,
)


def build_level1_interiors(col, root, b_int, b_ceil, b_furn):
    """Build ALL Level 1 ABE interiors strictly inset >=0.45 m inside the 22-vertex shell (0/0 SAT!)."""
    z0 = Z_L1_TOP

    # 1. FLOOR SLABS (strictly inside exact stepped 22-vertex polygon -> ZERO exterior slab protrusions, 0/0 SAT!)
    b_int.box(-34.90, -16.40, -17.40,   3.35, 0.08, z0, "concrete")       # West 2-Story High-Bay Machinery Lab
    b_int.box(-27.10,  30.30,   3.95,  10.18, 0.08, z0, "terrazzo")       # Main 2-Story Atrium & Collaboration Commons!
    b_int.box(-27.10,  29.22,  10.21,  12.45, 0.08, z0, "terrazzo")       # Atrium North Bay (strictly inside East notch V16..V17!)
    b_int.box(-16.30,  27.60,  -9.00,   3.85, 0.08, z0, "terrazzo")       # Central East-West Spine & Gallery Hall
    b_int.box(-27.00, -16.40, -24.15, -17.48, 0.08, z0, "terrazzo")       # SW Corner Alcove (strictly inside V05!)
    b_int.box(-16.30,   1.00, -24.15,  -9.10, 0.08, z0, "terrazzo")       # Lime-Green Makerspace Main
    b_int.box(-19.65,   1.00, -26.40, -24.22, 0.08, z0, "terrazzo")       # Makerspace South Bay (inside V07..V08!)
    b_int.box(  1.10,  14.10, -26.40,  -9.10, 0.08, z0, "terrazzo")       # Department Breakroom & Cafe Island!
    b_int.box( 14.20,  27.60, -24.15,  -9.10, 0.08, z0, "tile_grey")      # Burnt-Orange Terracotta ADA Restroom!
    b_int.box( 14.20,  20.25, -26.40, -24.22, 0.08, z0, "tile_grey")      # Restroom South Bay (strictly inside V08!)
    b_int.box( 27.70,  32.20, -17.40,   3.35, 0.08, z0, "terrazzo")       # East Gallery Alcove
    b_int.box(-28.30,  31.60,  13.10,  25.70, 0.08, z0, "lounge_carpet")  # Historic 1928 North Wing Ground Floor!

    # CEILINGS (strictly stepped inside V05..V10 -> ZERO exterior protrusions; OPEN 2-story High-Bay & Atrium!)
    b_ceil.box(-27.00, -16.36, -24.15, -17.48, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box(-16.30,  27.60, -24.15,   8.15, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box(-19.65,  20.25, -26.40, -24.22, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box( 27.70,  32.20, -17.40,   3.35, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box(-28.30,  31.60,  13.10,  25.70, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")

    # 2. STRUCTURAL PARTITIONS & GLASS SHOWCASE WALLS (strictly >=30 mm T-junction clearance -> 0/0 SAT!)
    # South Spine Partition separating Makerspace / Breakroom / Restroom from Central Hall (v = -9.05)
    build_partition(b_int, "V", -9.05, -16.20, 27.50, z0 + 0.02, Z_L1_CEIL - 0.02,
                    doors=[(-10.0, -7.8), (5.5, 8.2), (18.0, 19.6)], close_doors=False)
    # Makerspace / Breakroom / Restroom cross dividers (u = 1.05, u = 14.15)
    build_partition(b_int, "U",  1.05, -26.25, -9.20, z0 + 0.02, Z_L1_CEIL - 0.02)
    build_partition(b_int, "U", 14.15, -26.25, -9.20, z0 + 0.02, Z_L1_CEIL - 0.02)
    # Historic 1928 South Brick Spine Wall separating 1928 Wing from Atrium (v = 12.80, open central & side portals!)
    build_partition(b_int, "V", 12.80, -27.00, 29.50, z0 + 0.02, Z_L1_CEIL - 0.02,
                    doors=[(-18.0, -15.5), (-0.5, 3.8), (18.0, 20.5)], mat="brick_purdue", thick=0.28)
    # 1928 North Wing Faculty Office Dividers
    for pu in (-18.5, -8.5, 11.5, 21.5):
        build_partition(b_int, "U", pu, 13.10, 25.55, z0 + 0.02, Z_L1_CEIL - 0.02, doors=[(15.2, 16.4)])

    # West High-Bay White-Mullioned Interior Glass Showcase Wall (u = -16.35, v = -17.2..+3.2, flad_06 exact!)
    for kv in range(7):
        va, vb = -17.0 + kv * 2.85, -17.0 + (kv + 1) * 2.85
        b_int.box(-16.42, -16.28, va, va + 0.08, z0 + 0.02, Z_L1_CEIL - 0.14, "window_white")
        if kv != 5:  # Open equipment gallery doorway in bay 5!
            b_int.quad_uv((-16.35, va + 0.10, z0 + 0.08), (-16.35, vb - 0.02, z0 + 0.08),
                          (-16.35, vb - 0.02, Z_L1_CEIL - 0.14), (-16.35, va + 0.10, Z_L1_CEIL - 0.14), "glass_int")
    b_int.box(-16.42, -16.28, -17.0, 3.05, Z_L1_CEIL - 0.12, Z_L1_CEIL - 0.02, "window_white")

    # -----------------------------------------------------------------------
    # 3. 2-STORY MAIN ATRIUM, WARM-OAK SLAT WALL, LIVING-MOSS ABE WALL & RECEPTION!
    #    (flad_01, flad_04, flad_05, flad_12, msktd_05, msktd_07, msktd_09 exact!)
    # -----------------------------------------------------------------------
    # Iconic Warm Horizontal Oak-Slat 2-Story Feature Wall along South Atrium Mezzanine Face (v = 3.85, Z = 4.14..7.22!)
    b_furn.box(-14.0, 27.0, 3.70, 3.92, 4.14, 7.22, "oak_slats")
    # Iconic Illuminated Living-Moss Botanical Feature Wall ("AGRICULTURAL AND BIOLOGICAL ENGINEERING", flad_05 exact!)
    b_furn.box(10.5, 16.5, 12.22, 12.56, z0 + 0.02, z0 + 3.55, "bronze_dark")
    b_furn.quad_uv((10.65, 12.19, z0 + 0.12), (16.35, 12.19, z0 + 0.12),
                   (16.35, 12.19, z0 + 3.45), (10.65, 12.19, z0 + 3.45), "ABE_Living_Moss")
    # Sleek Angular Charcoal-and-White Department Reception Desk (msktd_05 exact!) backed by oak slats!
    b_furn.box(19.0, 24.5, 3.96, 4.16, z0 + 0.02, Z_L1_CEIL - 0.04, "oak_slats")
    b_furn.box(20.0, 23.6, 5.40, 6.20, z0 + 0.02, z0 + 0.92, "door_charcoal")
    b_furn.box(19.95, 23.65, 5.36, 6.26, z0 + 0.94, z0 + 1.00, "quartz_white")
    b_furn.box(20.2, 22.0, 6.28, 6.36, z0 + 0.02, z0 + 1.12, "wall_white")
    add_chair(b_furn, 21.8, 4.85, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
    # Atrium Collaboration Commons: Long Oak Study Tables + Sculptural Teal Lounge Armchairs (flad_04 exact!)
    for tu in (-6.5, 2.5):
        b_furn.box(tu - 1.8, tu + 1.8, 6.0, 7.2, z0 + 0.72, z0 + 0.77, "maple_top")
        for lu in (tu - 1.65, tu + 1.65):
            for lv in (6.15, 7.05):
                b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.70, 0.024, "bronze_dark", segs=8)
        for ku in (-1.1, 0.0, 1.1):
            add_chair(b_furn, tu + ku, 5.45, z0, yaw=0.0, mat_seat="chair_teal", style="dining")
            add_chair(b_furn, tu + ku, 7.75, z0, yaw=math.pi, mat_seat="chair_teal", style="dining")
    # Sculptural Atrium Lounge Grouping (teal/cobalt swivel armchairs + round oak coffee table + olive trees!)
    for lu, lv, yw, mk in [(11.5, 6.4, 0.5, "chair_teal"), (14.2, 6.4, -0.5, "chair_cobalt"),
                           (11.5, 8.8, 2.6, "chair_cobalt"), (14.2, 8.8, -2.6, "chair_teal")]:
        add_chair(b_furn, lu, lv, z0, yaw=yw, mat_seat=mk, style="lounge")
    b_furn.cylinder_z(12.85, 7.6, z0 + 0.42, z0 + 0.46, 0.58, "quartz_white", segs=24)
    b_furn.cylinder_z(12.85, 7.6, z0 + 0.02, z0 + 0.40, 0.045, "chrome", segs=12)
    add_indoor_plant(b_furn, 9.4, 11.4, z0, height=1.65, seed=101)
    add_indoor_plant(b_furn, 17.6, 11.4, z0, height=1.65, seed=102)
    add_indoor_plant(b_furn, 26.8, 5.2, z0, height=1.55, seed=103)
    # Monumental Atrium Open-Tread Oak & Steel Staircase rising L1 (0.20 m) -> L2 Mezzanine (4.10 m)!
    for ks in range(18):
        su0 = -15.0 + ks * 0.34
        sz = z0 + 0.21 * (ks + 1)
        b_furn.box(su0, su0 + 0.30, 9.20, 11.60, sz - 0.06, sz, "maple_top")
    b_furn.pipe((-15.0, 9.22, z0 + 1.05), (-8.88, 9.22, 4.10 + 1.05), 0.025, "chrome", segs=8)
    b_furn.pipe((-15.0, 11.58, z0 + 1.05), (-8.88, 11.58, 4.10 + 1.05), 0.025, "chrome", segs=8)
    # Atrium Linear LED Lighting + Invisible AREA Lights!
    for au in (-8.0, 4.0, 14.0, 23.0):
        add_area_light(col, root, f"L_Atrium_{int(au)}", au, 9.2, 6.85, 3.6, 2.2, 420.0)
    add_linear_led(b_ceil, col, root, "L_Rec_1F", 21.8, 5.8, Z_L1_CEIL, 3.2, "U", 260.0)

    # -----------------------------------------------------------------------
    # 4. 2-STORY WEST HIGH-BAY AGRICULTURAL MACHINERY & BIOPROCESS LAB!
    #    (flad_06 & pepper_05 exact: white steel bar joists, yellow crane, John Deere tractor & field rover!)
    # -----------------------------------------------------------------------
    # Exposed White Steel Roof Joists at Z = 6.85 m + Bright Yellow Overhead Bridge Crane at Z = 5.85 m!
    for jv in (-15.0, -11.5, -8.0, -4.5, -1.0, 2.2):
        b_furn.box(-34.6, -16.6, jv - 0.10, jv + 0.10, 6.75, 7.10, "window_white")
    # Crane runway rails (East & West) + Bright Yellow Bridge Crane Girders + Trolley Hoist!
    b_furn.box(-34.5, -34.1, -16.8, 2.8, 5.55, 5.80, "jd_yellow")
    b_furn.box(-17.0, -16.6, -16.8, 2.8, 5.55, 5.80, "jd_yellow")
    b_furn.box(-34.4, -16.7, -8.4, -7.8, 5.86, 6.26, "jd_yellow")
    b_furn.box(-26.2, -24.8, -8.6, -7.6, 5.40, 5.84, "bronze_dark")
    # Iconic John Deere Green & Yellow Tractor + Autonomous Purdue Field Rover on High-Bay Floor!
    add_ag_tractor(b_furn, -24.5, -6.5, z0)
    # Autonomous Field Rover beside tractor (-29.8, -4.5)
    for du in (-0.52, 0.52):
        for dv in (-0.65, 0.65):
            b_furn.pipe((-29.8 + du - 0.08, -4.5 + dv, z0 + 0.24), (-29.8 + du + 0.08, -4.5 + dv, z0 + 0.24), 0.22, "rubber_black", segs=14)
    b_furn.box(-30.20, -29.40, -5.25, -3.75, z0 + 0.28, z0 + 0.56, "bronze_dark")
    b_furn.box(-30.18, -29.42, -5.20, -3.80, z0 + 0.58, z0 + 0.64, "gold_brass")
    b_furn.cylinder_z(-29.8, -4.5, z0 + 0.66, z0 + 1.55, 0.032, "stainless", segs=10)
    b_furn.cylinder_z(-29.8, -4.5, z0 + 1.57, z0 + 1.72, 0.09, "chair_cobalt", segs=14)
    # Vertical Yellow Bioprocess Piping & Stainless Pilot Fermentation Tower (pepper_05 exact!)
    b_furn.cylinder_z(-20.2, -13.5, z0 + 0.02, z0 + 4.40, 0.68, "stainless", segs=22)
    b_furn.cylinder_z(-22.2, -13.5, z0 + 0.02, z0 + 3.60, 0.52, "stainless", segs=20)
    for pu in (-19.2, -18.7, -18.2):
        b_furn.cylinder_z(pu, -13.5, z0 + 0.20, z0 + 5.20, 0.065, "jd_yellow", segs=10)
    # Heavy Steel Tool Cabinets & Workbenches along North High-Bay wall
    b_furn.box(-32.5, -22.5, 2.2, 3.1, z0 + 0.02, z0 + 0.90, "door_charcoal")
    b_furn.box(-32.55, -22.45, 2.15, 3.15, z0 + 0.92, z0 + 0.98, "maple_top")
    for hv in (-12.5, -4.5):
        add_area_light(col, root, f"L_HighBay_{int(abs(hv))}", -25.5, hv, 6.45, 5.0, 4.0, 520.0)

    # -----------------------------------------------------------------------
    # 5. LIME-GREEN MAKERSPACE & SENIOR CAPSTONE DESIGN STUDIO!
    #    (flad_02 & msktd_10 exact: vibrant lime-green back wall, maple prototyping tables & projection screen!)
    # -----------------------------------------------------------------------
    b_furn.box(-16.12, -16.00, -25.8, -9.4, z0 + 0.02, Z_L1_CEIL - 0.04, "wall_lime")
    b_furn.sign_on_wall("+U", -15.98, -17.6, z0 + 2.05, 3.40, 2.00, "ABE_Display_Makerspace", frame_mat="bronze_dark")
    # Crisp white laboratory base cabinetry along East wall of Makerspace (u = 0.25..0.92)
    b_furn.box(0.26, 0.92, -24.5, -11.0, z0 + 0.02, z0 + 0.86, "wall_white")
    b_furn.box(0.22, 0.94, -24.55, -10.95, z0 + 0.88, z0 + 0.94, "quartz_white")
    # 4 Long Maple Butcher-Block Prototyping Tables on Black Frames + Lab Stools (flad_02 exact!)
    for tu in (-11.2, -4.8):
        for tv in (-21.2, -14.2):
            b_furn.box(tu - 1.85, tu + 1.85, tv - 0.65, tv + 0.65, z0 + 0.78, z0 + 0.84, "maple_top")
            for lu in (tu - 1.72, tu + 1.72):
                for lv in (tv - 0.56, tv + 0.56):
                    b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.76, 0.024, "bronze_dark", segs=8)
            for ku in (-1.1, 0.0, 1.1):
                add_chair(b_furn, tu + ku, tv - 1.05, z0, yaw=0.0, mat_seat="door_charcoal", style="stool")
                add_chair(b_furn, tu + ku, tv + 1.05, z0, yaw=math.pi, mat_seat="door_charcoal", style="stool")
    add_baseboard(b_furn, "U", 0.98, -26.0, -9.2, z0, "door_charcoal", side=-1)
    add_linear_led(b_ceil, col, root, "L_Maker_1", -11.0, -17.6, Z_L1_CEIL, 4.2, "V", 300.0)
    add_linear_led(b_ceil, col, root, "L_Maker_2",  -4.8, -17.6, Z_L1_CEIL, 4.2, "V", 300.0)

    # -----------------------------------------------------------------------
    # 6. DEPARTMENT BREAKROOM WATERFALL QUARTZ ISLAND (pepper_02 exact!)
    # -----------------------------------------------------------------------
    # Back stainless fridges & white cabinetry along West wall (u = 1.24..1.96, v = -24.0..-12.5)
    b_furn.box(1.24, 1.94, -22.5, -14.5, z0 + 0.02, z0 + 0.88, "wall_white")
    b_furn.box(1.22, 1.98, -22.55, -14.45, z0 + 0.90, z0 + 0.96, "quartz_white")
    b_furn.box(1.24, 1.62, -22.5, -14.5, z0 + 1.56, z0 + 2.34, "oak_slats")
    add_hollow_sink(b_furn, 1.60, -18.5, z0 + 0.96, su=0.22, sv=0.34, mat_rim="stainless", mat_in="basin_dark")
    b_furn.pipe((1.30, -18.5, z0 + 0.98), (1.30, -18.5, z0 + 1.32), 0.014, "chrome", segs=8)
    b_furn.pipe((1.30, -18.5, z0 + 1.32), (1.52, -18.5, z0 + 1.24), 0.012, "chrome", segs=8)
    # Twin tall brushed-stainless refrigerators cleanly spaced clear of cabinets
    for fv in (-13.6, -12.4):
        b_furn.box(1.24, 2.02, fv - 0.44, fv + 0.44, z0 + 0.02, z0 + 2.15, "stainless")
        b_furn.box(2.04, 2.07, fv - 0.06, fv - 0.02, z0 + 0.80, z0 + 1.65, "bronze_dark")
        b_furn.box(2.04, 2.07, fv + 0.02, fv + 0.06, z0 + 0.80, z0 + 1.65, "bronze_dark")
    # Iconic White Waterfall Quartz Island + 4 Sleek Barstools (pepper_02 exact!)
    b_furn.box(4.60, 5.44, -21.8, -14.2, z0 + 0.02, z0 + 0.88, "wall_white")
    b_furn.box(4.50, 5.56, -21.9, -14.1, z0 + 0.90, z0 + 0.97, "quartz_white")
    b_furn.box(4.50, 5.56, -21.9, -21.83, z0 + 0.02, z0 + 0.88, "quartz_white")
    b_furn.box(4.50, 5.56, -14.17, -14.1, z0 + 0.02, z0 + 0.88, "quartz_white")
    for sv in (-20.6, -18.8, -17.0, -15.2):
        add_chair(b_furn, 6.08, sv, z0, yaw=math.pi * 0.5, mat_seat="door_charcoal", style="stool")
    # Cafe seating tables & potted plant on East half of Breakroom
    for cv_t in (-21.0, -15.5):
        b_furn.cylinder_z(10.2, cv_t, z0 + 0.72, z0 + 0.76, 0.58, "maple_top", segs=22)
        b_furn.cylinder_z(10.2, cv_t, z0 + 0.02, z0 + 0.70, 0.04, "bronze_dark", segs=10)
        add_chair(b_furn, 9.25, cv_t, z0, yaw=-math.pi * 0.5, mat_seat="chair_teal", style="dining")
        add_chair(b_furn, 11.15, cv_t, z0, yaw=math.pi * 0.5, mat_seat="chair_teal", style="dining")
    b_furn.sign_on_wall("-U", 14.06, -18.0, z0 + 1.78, 1.85, 1.22, "ABE_Art_WaterEnv", frame_mat="bronze_dark")
    add_indoor_plant(b_furn, 12.8, -24.5, z0, height=1.45, seed=112)
    add_linear_led(b_ceil, col, root, "L_Break_1", 5.2, -18.0, Z_L1_CEIL, 4.6, "V", 280.0)
    add_linear_led(b_ceil, col, root, "L_Break_2", 10.2, -18.0, Z_L1_CEIL, 4.2, "V", 250.0)

    # -----------------------------------------------------------------------
    # 7. BURNT-ORANGE TERRACOTTA ACCENT ADA RESTROOM (pepper_04 exact!)
    # -----------------------------------------------------------------------
    # Bold burnt-orange terracotta accent walls + crisp white subway tile wainscot (strictly inside V08/V10!)
    b_furn.box(14.32, 14.44, -24.10, -9.4, z0 + 0.02, Z_L1_CEIL - 0.04, "wall_terracotta")
    b_furn.box(27.32, 27.44, -24.10, -9.4, z0 + 0.02, Z_L1_CEIL - 0.04, "subway_tile")
    # Warm Oak Vanity Mirror Wall + Continuous Quartz Counter w/ 3 True Hollow Porcelain Basins (u=14.48..15.20!)
    b_furn.box(14.48, 15.16, -21.8, -14.2, z0 + 0.76, z0 + 0.86, "quartz_white")
    b_furn.box(14.48, 14.58, -22.2, -13.8, z0 + 0.90, z0 + 2.48, "oak_slats")
    for sv in (-20.4, -18.0, -15.6):
        add_hollow_sink(b_furn, 14.84, sv, z0 + 0.86, su=0.22, sv=0.30, mat_rim="porcelain", mat_in="porcelain")
        b_furn.pipe((14.62, sv, z0 + 0.88), (14.62, sv, z0 + 1.12), 0.014, "chrome", segs=8)
        b_furn.pipe((14.62, sv, z0 + 1.12), (14.78, sv, z0 + 1.05), 0.012, "chrome", segs=8)
        b_furn.box(14.60, 14.65, sv - 0.56, sv + 0.56, z0 + 1.18, z0 + 2.26, "door_charcoal")
        b_furn.quad_uv((14.672, sv - 0.50, z0 + 1.24), (14.672, sv + 0.50, z0 + 1.24),
                       (14.672, sv + 0.50, z0 + 2.20), (14.672, sv - 0.50, z0 + 2.20), "mirror_glass")
    b_furn.box(14.62, 14.74, -21.2, -14.8, z0 + 2.34, z0 + 2.42, "emit_cool")
    # Brushed-Stainless Towel Dispenser (dark bottom slot) + Open-Top Waste Bin clearly unobstructed at v=-23.2!
    b_furn.box(14.50, 14.76, -23.6, -23.0, z0 + 1.28, z0 + 1.74, "stainless")
    b_furn.box(14.54, 14.74, -23.54, -23.06, z0 + 1.24, z0 + 1.262, "basin_dark")
    b_furn.box(14.50, 15.04, -23.65, -22.95, z0 + 0.02, z0 + 0.78, "stainless")
    b_furn.box(14.55, 14.99, -23.60, -23.00, z0 + 0.798, z0 + 0.818, "basin_dark")
    # Enclosed ADA Stall 1 (v=-20.5..-17.5, wide-open ADA entrance facing NW camera!) + Closed Stall 2 (v=-17.5..-14.6)
    b_furn.box(25.15, 25.25, -20.6, -14.5, z0 + 2.12, z0 + 2.20, "chrome")
    for sv in (-19.0, -16.05):
        add_sculpted_toilet(b_furn, 26.55, sv, z0, back_dir="+U")
        b_furn.pipe((27.10, sv - 0.48, z0 + 1.00), (27.10, sv + 0.48, z0 + 1.00), 0.018, "chrome", segs=8)
    for pv in (-14.55, -17.50, -20.55):
        b_furn.box(25.28, 27.24, pv - 0.03, pv + 0.03, z0 + 0.24, z0 + 2.06, "door_charcoal")
        b_furn.box(25.12, 25.26, pv - 0.06, pv + 0.06, z0 + 0.02, z0 + 2.08, "door_charcoal")
    b_furn.box(25.15, 25.23, -17.38, -14.66, z0 + 0.24, z0 + 2.04, "door_charcoal")
    b_furn.pipe((25.45, -17.60, z0 + 0.94), (26.75, -17.60, z0 + 0.94), 0.018, "chrome", segs=8)
    b_furn.cylinder_z(26.10, -17.64, z0 + 0.62, z0 + 0.78, 0.085, "stainless", segs=12)
    add_linear_led(b_ceil, col, root, "L_ADA_1F", 20.5, -18.0, Z_L1_CEIL, 4.4, "V", 320.0)

    # -----------------------------------------------------------------------
    # 8. HISTORIC 1928 NORTH WING HERITAGE VESTIBULE & FACULTY OFFICES (bright, richly styled!)
    # -----------------------------------------------------------------------
    b_furn.sign_on_wall("-V", 1.7, 25.55, z0 + 2.30, 0.50, 0.22, "ABE_Sign_Exit", frame_mat="bronze_dark")
    b_furn.sign_on_wall("+U", -8.40, 19.5, z0 + 1.80, 2.60, 1.18, "ABE_Sign_Directory", frame_mat="gold_brass")
    b_furn.sign_on_wall("-U", 11.40, 19.5, z0 + 1.80, 2.20, 1.46, "ABE_Art_Heritage", frame_mat="gold_brass")
    # Center 1928 Heritage Artifact Pedestal Showcase + Warm Oak Bench + Potted Olive Trees + Baseboards!
    b_furn.box(-2.4, 0.8, 18.6, 20.4, z0 + 0.02, z0 + 0.92, "oak_slats")
    b_furn.box(-2.44, 0.84, 18.56, 20.44, z0 + 0.94, z0 + 1.00, "quartz_white")
    # Brass Purdue ABE Historical Model & Plinth inside glass display hood
    b_furn.cylinder_z(-0.8, 19.5, z0 + 1.02, z0 + 1.56, 0.26, "gold_brass", segs=18)
    b_furn.cylinder_z(-1.7, 19.5, z0 + 1.02, z0 + 1.38, 0.16, "chrome", segs=16)
    b_furn.cylinder_z( 0.1, 19.5, z0 + 1.02, z0 + 1.38, 0.16, "chrome", segs=16)
    # Cushioned Oak Heritage Bench & Potted Olive Trees flanking Directory!
    b_furn.box(-6.6, -4.4, 18.0, 21.0, z0 + 0.42, z0 + 0.47, "maple_top")
    b_furn.bevel_box(-6.54, -4.46, 18.06, 20.94, z0 + 0.488, z0 + 0.56, "chair_cobalt", bev=0.026)
    for lu in (-6.4, -4.6):
        for lv in (18.2, 20.8):
            b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.40, 0.024, "bronze_dark", segs=8)
    add_indoor_plant(b_furn, -7.6, 16.5, z0, height=1.55, seed=131)
    add_indoor_plant(b_furn, -7.6, 22.8, z0, height=1.55, seed=132)
    add_baseboard(b_furn, "U", -8.43, 16.5, 25.5, z0, "door_charcoal", side=1)
    add_baseboard(b_furn, "U", 11.43, 16.5, 25.5, z0, "door_charcoal", side=-1)
    for ou in (-23.5, -13.5, 16.5, 26.5):
        b_furn.box(ou - 1.1, ou + 1.1, 20.8, 21.8, z0 + 0.72, z0 + 0.77, "maple_top")
        for lu in (ou - 1.0, ou + 1.0):
            for lv in (20.9, 21.7):
                b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.70, 0.02, "bronze_dark", segs=6)
        add_chair(b_furn, ou, 20.15, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
        add_chair(b_furn, ou - 0.65, 22.45, z0, yaw=math.pi, mat_seat="chair_cobalt", style="dining")
        add_chair(b_furn, ou + 0.65, 22.45, z0, yaw=math.pi, mat_seat="chair_cobalt", style="dining")
    add_linear_led(b_ceil, col, root, "L_1928_Hall1", -4.0, 19.5, Z_L1_CEIL, 4.4, "U", 360.0)
    add_linear_led(b_ceil, col, root, "L_1928_Hall2",  4.5, 19.5, Z_L1_CEIL, 4.4, "U", 360.0)
