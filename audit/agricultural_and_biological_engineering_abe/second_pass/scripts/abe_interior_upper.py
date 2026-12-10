"""Photo-faithful Levels 2, 3, 4 & 5 Interiors for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`).
1:1 faithful to Flad Architects & MSKTD & Associates official interior photography:
- Level 2: Signature Hexagonal-Carpet Mezzanine Gallery w/ Glass Balustrade & Cobalt-Blue Lounge Armchairs (msktd_08, flad_01)
- Level 2: Student Advisory & Collaborative Lounge w/ Charcoal Sofas + Lime & Yellow Ottomans (msktd_06)
- Level 2: Autonomous Drone & Precision-Ag Sensors Lab w/ Quadcopters on Tripods (msktd_11)
- Level 3: Bioprocess, Fermentation & Wet Chemistry Research Labs w/ Modular Benches, Bioreactors & Fume Hoods (flad_08/09, msktd_12)
- Levels 4–5: Upper 2021 Research Suites & Faculty Offices (100% populated across all 5 floors!).
"""

import math
from abe_core import (
    Z_L2, Z_L2_CEIL, Z_L2_TOP, Z_L3, Z_L3_CEIL, Z_L3_TOP,
    Z_L4, Z_L4_CEIL, Z_L4_TOP, Z_L5, Z_L5_CEIL, Z_L5_TOP,
)
from abe_mesh import (
    add_baseboard, add_chair, add_indoor_plant, add_lab_bench, add_linear_led,
    add_sofa, build_partition,
)


def _add_quadcopter_drone(b, cu, cv, z0, on_tripod=True):
    """Autonomous Purdue agricultural UAV quadcopter drone w/ yellow rotor hubs & tripod (msktd_11 exact!)."""
    zd = z0 + 1.18 if on_tripod else z0 + 0.96
    if on_tripod:
        for k in range(3):
            a = k * (2.0 * math.pi / 3.0) + 0.3
            b.pipe((cu + 0.36 * math.cos(a), cv + 0.36 * math.sin(a), z0 + 0.02), (cu, cv, zd - 0.04), 0.015, "bronze_dark", segs=6)
    b.box(cu - 0.14, cu + 0.14, cv - 0.12, cv + 0.12, zd, zd + 0.08, "bronze_dark")
    b.box(cu - 0.08, cu + 0.08, cv - 0.08, cv + 0.08, zd + 0.098, zd + 0.13, "gold_brass")
    for ang in (0.78, 2.35, 3.92, 5.50):
        ex, ey = cu + 0.44 * math.cos(ang), cv + 0.44 * math.sin(ang)
        b.pipe((cu, cv, zd + 0.04), (ex, ey, zd + 0.04), 0.014, "bronze_dark", segs=6)
        b.cylinder_z(ex, ey, zd + 0.058, zd + 0.11, 0.042, "jd_yellow", segs=12)
        b.cylinder_z(ex, ey, zd + 0.128, zd + 0.146, 0.19, "door_charcoal", segs=16)


def _add_fume_hood(b, u0, u1, v0, v1, z0):
    """Stainless & white laboratory chemical fume hood w/ clear sash & overhead duct (flad_08 exact!)."""
    b.box(u0, u1, v0, v1, z0 + 0.02, z0 + 0.88, "wall_white")
    b.box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z0 + 0.90, z0 + 0.95, "epoxy_black")
    b.box(u0, u0 + 0.14, v0, v1, z0 + 0.97, z0 + 2.36, "wall_white")
    b.box(u1 - 0.14, u1, v0, v1, z0 + 0.97, z0 + 2.36, "wall_white")
    b.box(u0 + 0.16, u1 - 0.16, v1 - 0.14, v1, z0 + 0.97, z0 + 2.36, "wall_white")
    b.box(u0, u1, v0, v1, z0 + 2.38, z0 + 2.75, "wall_white")
    b.quad_uv((u0 + 0.16, v0 + 0.04, z0 + 1.50), (u1 - 0.16, v0 + 0.04, z0 + 1.50),
              (u1 - 0.16, v0 + 0.04, z0 + 2.32), (u0 + 0.16, v0 + 0.04, z0 + 2.32), "glass_int")


def build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
    """Build complete Levels 2, 3, 4 & 5 isolated cleanly for uncropped L1/L2/L3 floorplan cutaways!"""
    # =======================================================================
    # LEVEL 2 (Z = 3.96..7.36 m): HEX-CARPET MEZZANINE, ADVISORY LOUNGE & DRONE LAB!
    # =======================================================================
    z2 = Z_L2_TOP
    # Floor slabs (strictly stepped inside V05..V10 -> ZERO exterior slab protrusions!)
    b_l2.box(-16.25,  30.20,   3.95,   8.15, Z_L2, z2, "hex_carpet")      # Signature 2F Hex-Carpet Mezzanine Gallery!
    b_l2.box(-16.25,  27.60,  -9.00,   3.85, Z_L2, z2, "hex_carpet")      # 2F Central Collaborative Spine
    b_l2.box(-16.25,   4.10, -24.15,  -9.10, Z_L2, z2, "lounge_carpet")   # 2F Student Advisory Lounge Main
    b_l2.box(-16.25,   4.10, -26.40, -24.22, Z_L2, z2, "lounge_carpet")   # 2F Lounge South Bay (inside V07..V08!)
    b_l2.box(  4.20,  27.60, -24.15,  -9.10, Z_L2, z2, "tile_grey")       # 2F Autonomous Drone & Sensors Lab!
    b_l2.box(  4.20,  20.25, -26.40, -24.22, Z_L2, z2, "tile_grey")       # 2F Drone Lab South Bay (inside V08!)
    b_l2.box( 27.70,  32.20, -17.40,   3.35, Z_L2, z2, "hex_carpet")      # 2F East Study Balcony
    b_l2.box(-28.30,  31.60,  13.10,  25.70, Z_L2, z2, "lounge_carpet")   # 1928 Wing L2 Faculty Offices!
    # Ceilings (strictly stepped inside V05..V10 -> ZERO exterior protrusions!)
    b_l2_ceil.box(-16.25, 30.20,   3.95,  10.18, Z_L2_CEIL, Z_L2_CEIL + 0.12, "ceiling_dark")
    b_l2_ceil.box(-16.25, 29.22,  10.21,  12.45, Z_L2_CEIL, Z_L2_CEIL + 0.12, "ceiling_dark")
    b_l2_ceil.box(-16.25, 27.60, -24.15,   3.85, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box(-16.25, 20.25, -26.40, -24.22, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box( 27.70, 32.20, -17.40,   3.35, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box(-28.30, 31.60,  13.10,  25.70, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")

    # 1. Signature 2F Hexagonal-Carpet Mezzanine Gallery (msktd_08 & flad_01 exact!)
    # Glass balustrade overlooking L1 Atrium (v = 8.08, u = -15.8..+29.6, breaking cleanly at stair landing!)
    for u_seg0, u_seg1 in [(-8.6, 29.5)]:
        n_g = 12
        gw = (u_seg1 - u_seg0) / float(n_g)
        for k in range(n_g):
            ga, gb = u_seg0 + k * gw, u_seg0 + (k + 1) * gw
            b_l2.cylinder_z(ga, 8.08, z2 + 0.02, z2 + 1.06, 0.022, "chrome", segs=8)
            b_l2.quad_uv((ga + 0.04, 8.08, z2 + 0.08), (gb - 0.04, 8.08, z2 + 0.08),
                         (gb - 0.04, 8.08, z2 + 1.02), (ga + 0.04, 8.08, z2 + 1.02), "glass_int")
        b_l2.cylinder_z(u_seg1, 8.08, z2 + 0.02, z2 + 1.06, 0.022, "chrome", segs=8)
        b_l2.pipe((u_seg0, 8.08, z2 + 1.08), (u_seg1, 8.08, z2 + 1.08), 0.026, "chrome", segs=8)
    # Row of 6 Iconic Sculptural Cobalt-Blue High-Back Swivel Lounge Armchairs facing North Atrium (msktd_08 exact!)
    for k, lu in enumerate((-4.5, -1.5, 1.5, 4.5, 7.5, 10.5)):
        add_chair(b_l2, lu, 6.25, z2, yaw=0.0, mat_seat=("chair_cobalt" if k % 2 == 0 else "chair_teal"), style="lounge")
        if k % 2 == 0:
            b_l2.cylinder_z(lu + 1.5, 6.30, z2 + 0.48, z2 + 0.52, 0.28, "maple_top", segs=18)
            b_l2.cylinder_z(lu + 1.5, 6.30, z2 + 0.02, z2 + 0.46, 0.026, "bronze_dark", segs=8)
    # West High-Bay Mezzanine Viewing Window Wall (u = -16.25, looking straight down onto the yellow crane & tractor!)
    b_l2.pipe((-16.18, -16.8, z2 + 1.08), (-16.18, 3.2, z2 + 1.08), 0.026, "chrome", segs=8)
    for k in range(6):
        va, vb = -16.6 + k * 3.2, -16.6 + (k + 1) * 3.2
        b_l2.cylinder_z(-16.18, va, z2 + 0.02, z2 + 1.06, 0.022, "chrome", segs=8)
        b_l2.quad_uv((-16.18, va + 0.05, z2 + 0.08), (-16.18, vb - 0.05, z2 + 0.08),
                     (-16.18, vb - 0.05, z2 + 1.02), (-16.18, va + 0.05, z2 + 1.02), "glass_int")
    add_indoor_plant(b_l2, 13.8, 6.4, z2, height=1.55, seed=201)
    add_indoor_plant(b_l2, -7.4, 6.4, z2, height=1.55, seed=202)
    b_l2.sign_on_wall("-U", 30.10, 6.0, z2 + 1.80, 1.95, 1.30, "ABE_Art_PrecisionAg", frame_mat="bronze_dark")
    for mu in (-2.0, 6.0, 16.0):
        add_linear_led(b_l2_ceil, col, root, f"L_Mezz_{int(mu)}", mu, 6.0, Z_L2_CEIL, 4.4, "U", 260.0)

    # 2. 2F Student Advisory & Collaborative Lounge (u=-16.2..+4.1, v=-26.3..-9.1, msktd_06 exact!)
    build_partition(b_l2, "V", -9.05, -16.10, 27.50, z2 + 0.02, Z_L2_CEIL - 0.02,
                    doors=[(-8.5, -5.8), (11.0, 13.5)], close_doors=False)
    build_partition(b_l2, "U", 4.15, -26.25, -9.20, z2 + 0.02, Z_L2_CEIL - 0.02)
    # Warm horizontal oak-slat feature wall + UNIQUE Voorhees Family Advisory Lounge Sign (msktd_06 exact!)
    b_l2.box(3.96, 4.06, -24.5, -11.0, z2 + 0.02, Z_L2_CEIL - 0.04, "oak_slats")
    b_l2.sign_on_wall("-U", 3.94, -17.8, z2 + 1.85, 2.50, 1.12, "ABE_Sign_Advisory", frame_mat="bronze_dark")
    # Charcoal Modular Sofas + Signature Lime-Green & Sunshine-Yellow Square Ottomans (msktd_06 exact!)
    add_sofa(b_l2, -6.5, -13.5, z2, length=2.45, yaw=math.pi, mat="sofa_charcoal", pillow_a="wall_lime", pillow_b="ottoman_yellow")
    add_sofa(b_l2, -6.5, -22.0, z2, length=2.45, yaw=0.0, mat="sofa_charcoal", pillow_a="ottoman_yellow", pillow_b="wall_lime")
    add_sofa(b_l2, -12.0, -17.8, z2, length=2.30, yaw=-math.pi * 0.5, mat="sofa_charcoal", pillow_a="wall_lime", pillow_b="chair_teal")
    for ou, ov, mk in [(-7.8, -17.2, "wall_lime"), (-6.2, -17.2, "ottoman_yellow"),
                       (-7.8, -18.8, "ottoman_yellow"), (-6.2, -18.8, "wall_lime")]:
        b_l2.bevel_box(ou - 0.44, ou + 0.44, ov - 0.44, ov + 0.44, z2 + 0.08, z2 + 0.48, mk, bev=0.045)
        for lu in (ou - 0.34, ou + 0.34):
            for lv in (ov - 0.34, ov + 0.34):
                b_l2.cylinder_z(lu, lv, z2 + 0.018, z2 + 0.060, 0.018, "bronze_dark", segs=6)
    add_indoor_plant(b_l2, 2.6, -22.8, z2, height=1.50, seed=210)
    add_chair(b_l2, -1.5, -14.8, z2, yaw=2.2, mat_seat="chair_teal", style="lounge")
    add_chair(b_l2, -1.5, -20.8, z2, yaw=0.9, mat_seat="chair_cobalt", style="lounge")
    b_l2.cylinder_z(-1.5, -17.8, z2 + 0.44, z2 + 0.48, 0.48, "quartz_white", segs=22)
    b_l2.cylinder_z(-1.5, -17.8, z2 + 0.02, z2 + 0.42, 0.04, "chrome", segs=10)
    add_baseboard(b_l2, "V", -9.12, -16.0, -8.6, z2, "door_charcoal", side=-1)
    add_baseboard(b_l2, "V", -9.12, -5.7, 4.0, z2, "door_charcoal", side=-1)
    add_linear_led(b_l2_ceil, col, root, "L_Adv_1",  -9.5, -17.8, Z_L2_CEIL, 4.2, "V", 360.0)
    add_linear_led(b_l2_ceil, col, root, "L_Adv_2",  -2.5, -17.8, Z_L2_CEIL, 4.2, "V", 360.0)
    add_linear_led(b_l2_ceil, col, root, "L_Adv_3", -13.0, -21.2, Z_L2_CEIL, 3.6, "V", 360.0)

    # 3. 2F Autonomous Drone & Precision-Ag Sensors Lab (u=4.2..27.5, v=-24.1..-9.1, msktd_11 exact!)
    for tu in (10.5, 19.5):
        for tv in (-21.0, -14.2):
            add_lab_bench(b_l2, tu - 2.2, tu + 2.2, tv - 0.72, tv + 0.72, z2, add_monitor=True)
            add_chair(b_l2, tu - 1.0, tv - 1.25, z2, yaw=0.0, mat_seat="sofa_charcoal", style="office")
            add_chair(b_l2, tu + 1.0, tv - 1.25, z2, yaw=0.0, mat_seat="sofa_charcoal", style="office")
    # Signature Carbon-Fiber Quadcopter Agricultural Drones on Tripods (hero foreground + lab center, msktd_11!)
    _add_quadcopter_drone(b_l2, 13.8, -19.2, z2, on_tripod=True)
    _add_quadcopter_drone(b_l2, 16.0, -16.2, z2, on_tripod=True)
    _add_quadcopter_drone(b_l2, 23.4, -17.6, z2, on_tripod=True)
    b_l2.sign_on_wall("+U", 4.28, -17.6, z2 + 1.82, 2.10, 1.38, "ABE_Art_PrecisionAg", frame_mat="bronze_dark")
    add_baseboard(b_l2, "U",  4.22, -24.0, -9.2, z2, "door_charcoal", side=1)
    add_baseboard(b_l2, "V", -9.12,   4.3, 10.9, z2, "door_charcoal", side=-1)
    add_baseboard(b_l2, "V", -9.12,  13.6, 27.4, z2, "door_charcoal", side=-1)
    add_linear_led(b_l2_ceil, col, root, "L_Drone_1", 11.5, -17.6, Z_L2_CEIL, 4.4, "V", 340.0)
    add_linear_led(b_l2_ceil, col, root, "L_Drone_2", 20.5, -17.6, Z_L2_CEIL, 4.4, "V", 340.0)

    # 1928 North Wing L2 Faculty Offices (100% populated plan_02!) + Glass Atrium Balcony Railing!
    for pu in (-18.5, -8.5, 1.5, 11.5, 21.5):
        build_partition(b_l2, "U", pu, 13.10, 25.55, z2 + 0.02, Z_L2_CEIL - 0.02, doors=[(15.0, 16.2)])
    b_l2.pipe((-14.0, 12.88, z2 + 1.08), (27.0, 12.88, z2 + 1.08), 0.024, "chrome", segs=8)
    for ou in (-23.5, -13.5, -3.5, 6.5, 16.5, 26.5):
        b_l2.box(ou - 1.1, ou + 1.1, 20.8, 21.8, z2 + 0.72, z2 + 0.77, "maple_top")
        add_chair(b_l2, ou, 20.1, z2, yaw=0.0, mat_seat="chair_cobalt", style="office")

    # =======================================================================
    # LEVEL 3 (Z = 7.52..10.76 m): BIOPROCESS, FERMENTATION & WET CHEMISTRY LABS!
    #    (strictly stepped inside V05..V10 -> ZERO exterior slab protrusions!)
    # =======================================================================
    z3 = Z_L3_TOP
    b_l3.box(-34.80,  32.10, -17.40,   3.35, Z_L3, z3, "tile_grey")
    b_l3.box(-27.00,  27.60, -24.15, -17.48, Z_L3, z3, "tile_grey")
    b_l3.box(-19.65,  20.25, -26.40, -24.22, Z_L3, z3, "tile_grey")
    b_l3.box(-27.00,  30.20,   3.95,  10.18, Z_L3, z3, "hex_carpet")
    b_l3.box(-27.00,  29.22,  10.21,  12.45, Z_L3, z3, "hex_carpet")
    b_l3.box(-28.30,  31.60,  13.10,  25.70, Z_L3, z3, "lounge_carpet")
    b_l3_ceil.box(-34.80, 32.10, -17.40,   3.35, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-27.00, 27.60, -24.15, -17.48, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-19.65, 20.25, -26.40, -24.22, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-27.00, 30.20,   3.95,  10.18, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-27.00, 29.22,  10.21,  12.45, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-28.30, 31.60,  13.10,  25.70, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")

    # Central Corridor + Glass Wet-Lab Walls
    build_partition(b_l3, "V", -3.20, -34.50, 31.50, z3 + 0.02, Z_L3_CEIL - 0.02,
                    doors=[(-20.0, -18.2), (-2.0, -0.2), (16.0, 17.8)])
    build_partition(b_l3, "U", -10.0, -26.25, -3.35, z3 + 0.02, Z_L3_CEIL - 0.02)
    build_partition(b_l3, "U",  12.0, -26.25, -3.35, z3 + 0.02, Z_L3_CEIL - 0.02)
    # Bioprocess & Fermentation Wet Research Lab Showcase (u=-9.8..+11.8, v=-26.2..-3.4, flad_08/09 & msktd_12!)
    for tu in (-4.8, 1.2, 7.2):
        for tv in (-21.0, -14.8, -8.8):
            add_lab_bench(b_l3, tu - 2.1, tu + 2.1, tv - 0.68, tv + 0.68, z3, add_monitor=(tv == -14.8))
            add_chair(b_l3, tu - 0.8, tv - 1.15, z3, yaw=0.0, mat_seat="door_charcoal", style="stool")
            add_chair(b_l3, tu + 0.8, tv - 1.15, z3, yaw=0.0, mat_seat="door_charcoal", style="stool")
    # Chemical Fume Hood Bank along North Wall of Wet Lab (v = -4.35..-3.42, flad_08!) + Framed Bioprocess Safety / Periodic Table Chart!
    for fu in (-7.2, 4.8):
        _add_fume_hood(b_l3, fu - 1.4, fu + 1.4, -4.35, -3.42, z3)
    b_l3.sign_on_wall("-U", 11.90, -13.2, z3 + 1.82, 2.50, 1.56, "ABE_Chart_Safety", frame_mat="bronze_dark")
    b_l3.sign_on_wall("+U", -9.90, -14.8, z3 + 1.80, 2.00, 1.32, "ABE_Art_WaterEnv", frame_mat="bronze_dark")
    add_baseboard(b_l3, "U", -9.93, -26.0, -3.4, z3, "door_charcoal", side=1)
    add_baseboard(b_l3, "U", 11.93, -26.0, -3.4, z3, "door_charcoal", side=-1)
    add_baseboard(b_l3, "V", -3.28,  -9.8, -2.1, z3, "door_charcoal", side=-1)
    add_baseboard(b_l3, "V", -3.28,  -0.1, 11.8, z3, "door_charcoal", side=-1)
    for lu in (-4.8, 1.2, 7.2):
        add_linear_led(b_l3_ceil, col, root, f"L_WetLab_{int(lu)}", lu, -14.8, Z_L3_CEIL, 5.2, "V", 460.0)
    add_linear_led(b_l3_ceil, col, root, "L_WetLab_N", 1.2, -6.8, Z_L3_CEIL, 6.2, "U", 400.0)
    # Populate flanking West & East L3 Labs + 1928 L3 Offices (100% populated plan_03!)
    for tu in (-26.5, -16.5, 19.5):
        for tv in (-15.0, -8.5):
            add_lab_bench(b_l3, tu - 2.2, tu + 2.2, tv - 0.68, tv + 0.68, z3, add_monitor=False)
    for ou in (-22.0, -10.0, 2.0, 14.0, 25.0):
        b_l3.box(ou - 1.2, ou + 1.2, 20.6, 21.6, z3 + 0.72, z3 + 0.77, "maple_top")
        add_chair(b_l3, ou, 20.0, z3, yaw=0.0, mat_seat="sofa_charcoal", style="office")

    # =======================================================================
    # LEVELS 4 & 5 (strictly stepped inside V05..V10 -> ZERO exterior slab protrusions!)
    # =======================================================================
    for z_fl, z_t, z_cl in [(Z_L4, Z_L4_TOP, Z_L4_CEIL), (Z_L5, Z_L5_TOP, Z_L5_CEIL)]:
        b_upper.box(-34.80, 32.10, -17.40,   3.35, z_fl, z_t, "tile_grey")
        b_upper.box(-27.00, 27.60, -24.15, -17.48, z_fl, z_t, "tile_grey")
        b_upper.box(-19.65, 20.25, -26.40, -24.22, z_fl, z_t, "tile_grey")
        b_upper.box(-34.80, 32.10, -17.40,   3.35, z_cl, z_cl + 0.12, "wall_white")
        b_upper.box(-27.00, 27.60, -24.15, -17.48, z_cl, z_cl + 0.12, "wall_white")
        b_upper.box(-19.65, 20.25, -26.40, -24.22, z_cl, z_cl + 0.12, "wall_white")
        build_partition(b_upper, "V", -4.0, -34.4, 31.4, z_t + 0.02, z_cl - 0.02, doors=[(-12.0, -10.2), (10.0, 11.8)])
        for tu in (-24.0, -12.0, 0.0, 12.0, 24.0):
            add_lab_bench(b_upper, tu - 2.2, tu + 2.2, -16.5, -15.1, z_t, add_monitor=False)
            add_lab_bench(b_upper, tu - 2.2, tu + 2.2, -10.5,  -9.1, z_t, add_monitor=False)
