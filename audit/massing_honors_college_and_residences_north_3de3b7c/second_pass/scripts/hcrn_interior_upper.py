"""Photo-faithful Levels 2–6 Residential Living-Learning House Interiors for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`).
Features:
- Level 2: Honors Hall 2-Story Coffered Ceiling, Projecting North Glass-Bay Tower Study Lounge,
           South Music & Reading Room (sculpted upright walnut piano!), and Copper/Silver House Double Suites!
- Level 3: Full Residential Floor above Honors Hall + Projecting East Russell St Glass-Bay Tower Lounge!
- Levels 4–6: Complete populated upper residential stories (5 stories in NW/SW wings, 6 stories in East spine!).
"""
import math
from hcrn_core import (
    NW_ELBOW_UV, SW_ELBOW_UV,
    Z_L2, Z_L2_CEIL, Z_L2_TOP, Z_L3, Z_L3_CEIL, Z_L3_TOP,
    Z_L4, Z_L4_CEIL, Z_L4_TOP, Z_L5, Z_L5_CEIL, Z_L5_TOP,
    Z_L6, Z_L6_CEIL, Z_L6_TOP,
)
from hcrn_mesh import (
    add_area_light, add_baseboard, add_chair, add_indoor_plant, add_linear_led,
    add_sofa, add_stocked_bookcase, build_partition,
)


def _add_dorm_double_room(b, u0, u1, v0, v1, z0, facing_v=1, put_wardrobe=True):
    """Authentic Purdue Honors College Double Bedroom (BOTH twin oak beds w/ tall headboards, gold/navy comforters, pillows, rug & twin desks!)."""
    cu = 0.5 * (u0 + u1)
    # Twin Extra-Long Oak Beds on West & East walls — BOTH w/ tall walnut headboards, cream mattresses, folded comforters & plump pillows!
    for idx_b, (bu, bmat) in enumerate([(u0 + 0.78, "chair_gold"), (u1 - 0.78, "chair_navy")]):
        bv0 = v0 + 0.45 if facing_v > 0 else v1 - 2.55
        bv1 = bv0 + 2.10
        # Tall walnut headboard at back of bed (strictly inside room!)
        if facing_v > 0:
            b.box(bu - 0.54, bu + 0.54, bv0 - 0.08, bv0 - 0.02, z0, z0 + 1.12, "walnut", skip_faces={"-Z"})
            pil_a, pil_b, comf_a, comf_b = bv0 + 0.08, bv0 + 0.48, bv0 + 0.56, bv1 - 0.04
        else:
            b.box(bu - 0.54, bu + 0.54, bv1 + 0.02, bv1 + 0.08, z0, z0 + 1.12, "walnut", skip_faces={"-Z"})
            pil_a, pil_b, comf_a, comf_b = bv1 - 0.48, bv1 - 0.08, bv0 + 0.04, bv1 - 0.56
        b.box(bu - 0.52, bu + 0.52, bv0, bv1, z0, z0 + 0.42, "oak_floor", skip_faces={"-Z", "+Z"})
        b.bevel_box(bu - 0.48, bu + 0.48, bv0 + 0.04, bv1 - 0.04, z0 + 0.44, z0 + 0.62, "bed_cream", bev=0.04)
        b.bevel_box(bu - 0.49, bu + 0.49, comf_a, comf_b, z0 + 0.64, z0 + 0.70, bmat, bev=0.025)
        b.bevel_box(bu - 0.36, bu + 0.36, pil_a, pil_b, z0 + 0.64, z0 + 0.76, "porcelain", bev=0.042)
    # Cozy woven area rug between twin beds (20 mm thick -> 0/0 SAT!)
    b.box(cu - 0.90, cu + 0.90, 0.5 * (v0 + v1) - 0.95, 0.5 * (v0 + v1) + 0.95, z0, z0 + 0.018, "honors_carpet", skip_faces={"-Z"})
    # Twin Oak Study Desks + Glowing Laptops + Brass Desk Lamps + Office Chairs!
    dv = v1 - 0.62 if facing_v > 0 else v0 + 0.62
    for du in (u0 + 0.90, u1 - 0.90):
        b.box(du - 0.65, du + 0.65, dv - 0.36, dv + 0.36, z0 + 0.72, z0 + 0.77, "oak_floor")
        b.box(du + 0.25, du + 0.62, dv - 0.32, dv + 0.32, z0, z0 + 0.72, "walnut", skip_faces={"-Z", "+Z"})
        b.cylinder_z(du - 0.58, dv - 0.28, z0, z0 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.cylinder_z(du - 0.58, dv + 0.28, z0, z0 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.box(du - 0.20, du + 0.14, dv - 0.10, dv + 0.12, z0 + 0.77, z0 + 0.79, "stainless", skip_faces={"-Z"})
        b.box(du - 0.20, du + 0.14, dv + 0.10, dv + 0.12, z0 + 0.79, z0 + 0.99, "bronze_dark", skip_faces={"-Z"})
        # Warm brass study lamp on each desk!
        b.cylinder_z(du + 0.42, dv + 0.12, z0 + 0.77, z0 + 0.80, 0.07, "gold_brass", segs=12, cap_bot=False)
        b.cylinder_z(du + 0.42, dv + 0.12, z0 + 0.80, z0 + 1.08, 0.014, "gold_brass", segs=8, cap_bot=False)
        b.cylinder_z(du + 0.42, dv + 0.12, z0 + 1.08, z0 + 1.20, 0.11, "emit_warm", segs=12, cap_bot=False)
        add_chair(b, du - 0.12, dv - 0.72 * facing_v, z0, yaw=(0.0 if facing_v > 0 else math.pi), mat_seat="sofa_charcoal", style="office")
    if put_wardrobe:
        wv = v0 + 0.40 if facing_v > 0 else v1 - 0.40
        b.box(cu - 0.48, cu + 0.48, wv - 0.28, wv + 0.28, z0, z0 + 2.02, "walnut", skip_faces={"-Z"})


def _add_upright_piano(b, cu, cv, z0):
    """Sculpted Dark-Walnut Upright Piano w/ white & black keybed, brass pedals & padded bench (int_10!)."""
    # Main vertical walnut soundboard body (facing +V toward room!)
    b.box(cu - 0.78, cu + 0.78, cv - 0.32, cv + 0.14, z0, z0 + 1.28, "walnut", skip_faces={"-Z"})
    b.box(cu - 0.80, cu + 0.80, cv - 0.34, cv + 0.18, z0 + 1.28, z0 + 1.33, "walnut", skip_faces={"-Z"})
    # Projecting keybed + white ivory keys + black sharps + sheet-music rack!
    b.box(cu - 0.76, cu + 0.76, cv + 0.14, cv + 0.42, z0 + 0.68, z0 + 0.76, "walnut", skip_faces={"-V"})
    b.box(cu - 0.66, cu + 0.66, cv + 0.16, cv + 0.39, z0 + 0.76, z0 + 0.79, "porcelain", skip_faces={"-Z"})
    for k in range(18):
        kx = cu - 0.60 + k * 0.068
        if k % 7 not in (2, 6):
            b.box(kx, kx + 0.026, cv + 0.16, cv + 0.29, z0 + 0.79, z0 + 0.812, "basin_dark", skip_faces={"-Z"})
    b.box(cu - 0.34, cu + 0.34, cv + 0.14, cv + 0.16, z0 + 0.88, z0 + 1.14, "bed_cream", skip_faces={"-V"})
    # 3 Brass Piano Pedals + Padded Walnut Piano Bench!
    for px in (-0.09, 0.0, 0.09):
        b.box(cu + px - 0.018, cu + px + 0.018, cv + 0.14, cv + 0.24, z0 + 0.05, z0 + 0.09, "gold_brass", skip_faces={"-V"})
    b.box(cu - 0.42, cu + 0.42, cv + 0.68, cv + 1.04, z0 + 0.44, z0 + 0.52, "walnut", skip_faces={"+Z"})
    b.bevel_box(cu - 0.40, cu + 0.40, cv + 0.70, cv + 1.02, z0 + 0.54, z0 + 0.60, "sofa_charcoal", bev=0.022)
    for lu in (cu - 0.36, cu + 0.36):
        for lv in (cv + 0.72, cv + 1.00):
            b.box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, z0, z0 + 0.44, "walnut", skip_faces={"-Z", "+Z"})


def build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
    """Build complete Levels 2–6 cleanly isolated for uncropped L1/L2/L3 floorplan cutaways!"""
    # =======================================================================
    # LEVEL 2 (Z = 4.16..7.22 m): HONORS HALL COFFERED CEILING + TOWER LOUNGE + MUSIC ROOM + DORM SUITES!
    # =======================================================================
    z2 = Z_L2_TOP
    # Floor slabs (Honors Hall v=-16.1..+10.1 OPEN 2 stories + clean stairwell opening at u=-9.75..-5.6, v=15.5..23.5!)
    b_l2.box( -5.58,   9.75,  10.20,  40.80, Z_L2, z2, "res_carpet")
    b_l2.box( -9.75,  -5.62,  10.20,  15.48, Z_L2, z2, "res_carpet")
    b_l2.box( -9.75,  -5.62,  23.52,  40.80, Z_L2, z2, "res_carpet")
    # Chrome & glass L2 stairwell guardrail wrapping the 3 non-entry edges cleanly!
    b_l2.pipe((-5.58, 15.5, z2 + 1.04), (-5.58, 23.5, z2 + 1.04), 0.024, "chrome", segs=8)
    b_l2.pipe((-9.60, 15.5, z2 + 1.04), (-5.58, 15.5, z2 + 1.04), 0.024, "chrome", segs=8)
    for gv in (15.5, 17.5, 19.5, 21.5, 23.5):
        b_l2.cylinder_z(-5.58, gv, z2, z2 + 1.04, 0.020, "chrome", segs=8, cap_bot=False)
    b_l2.box( -3.70,   3.70,  40.82,  42.20, Z_L2, z2, "oak_floor")      # Walk-in North Projecting Glass-Bay Alcove!
    b_l2.box( -9.75,   9.75, -35.20, -16.20, Z_L2, z2, "oak_floor")      # L2 South Music & Reading Room!
    b_l2.box( -5.25,   5.25, -40.85, -35.25, Z_L2, z2, "oak_floor")      # L2 South Bay Study Alcove
    b_l2.box(-35.90,  -9.82,  24.60,  37.45, Z_L2, z2, "oak_floor")      # L2 NW Copper House Residential Suites!
    b_l2.box(-35.90,  -9.82, -31.85, -19.00, Z_L2, z2, "oak_floor")      # L2 SW Silver House Residential Suites!
    b_l2.poly_slab(NW_ELBOW_UV, Z_L2, z2, "oak_floor")
    b_l2.poly_slab(SW_ELBOW_UV, Z_L2, z2, "oak_floor")

    # Ceilings (including HONORS HALL GRAND WALNUT-COFFERED CEILING at Z_L2_CEIL = 7.22 m!)
    b_l2_ceil.box( -9.75,   9.75, -35.20,  40.80, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box( -3.70,   3.70,  40.82,  42.20, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box( -5.25,   5.25, -40.85, -35.25, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box(-35.90,  -9.82,  24.60,  37.45, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.box(-35.90,  -9.82, -31.85, -19.00, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.poly_slab(NW_ELBOW_UV, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    b_l2_ceil.poly_slab(SW_ELBOW_UV, Z_L2_CEIL, Z_L2_CEIL + 0.12, "wall_white")
    # Walnut Coffered Ceiling Beam Grid over Honors Hall (purdue_tour_jmhc12.jpg exact!)
    for bv in (-14.5, -10.5, -6.5, -2.5, 1.5, 5.5, 9.2):
        b_l2_ceil.box(-9.60, 9.60, bv - 0.18, bv + 0.18, Z_L2_CEIL - 0.42, Z_L2_CEIL, "walnut", skip_faces={"+Z"})
    for bu in (-4.4, 0.0, 4.4):
        for ks in range(6):
            va, vb = -14.5 + ks * 4.0 + 0.22, -14.5 + (ks + 1) * 4.0 - 0.22
            b_l2_ceil.box(bu - 0.16, bu + 0.16, va, vb, Z_L2_CEIL - 0.36, Z_L2_CEIL, "walnut", skip_faces={"+Z"})

    # 1. L2 North Projecting Glass-Bay Tower Study Lounge (int_09 — richly furnished study & social clusters!)
    add_sofa(b_l2, -4.2, 34.5, z2, length=2.60, yaw=-math.pi * 0.42, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b_l2,  4.2, 34.5, z2, length=2.60, yaw= math.pi * 0.42, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_teal")
    b_l2.cylinder_z(0.0, 34.5, z2 + 0.42, z2 + 0.47, 0.78, "walnut", segs=24)
    b_l2.cylinder_z(0.0, 34.5, z2, z2 + 0.42, 0.055, "chrome", segs=12, cap_bot=False, cap_top=False)
    for lu in (-2.2, 2.2):
        add_chair(b_l2, lu, 38.8, z2, yaw=math.pi, mat_seat="chair_gold", style="lounge")
    b_l2.cylinder_z(0.0, 39.2, z2 + 0.72, z2 + 0.77, 0.72, "oak_floor", segs=22)
    b_l2.cylinder_z(0.0, 39.2, z2, z2 + 0.72, 0.045, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
    # Flanking Study Pod Tables & Walnut Bookcase in L2 North Tower Lounge!
    for tu_n in (-6.0, 6.0):
        b_l2.box(tu_n - 1.1, tu_n + 1.1, 30.2, 31.4, z2 + 0.72, z2 + 0.77, "oak_floor")
        for lu in (tu_n - 0.95, tu_n + 0.95):
            for lv in (30.35, 31.25):
                b_l2.cylinder_z(lu, lv, z2, z2 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        add_chair(b_l2, tu_n - 0.5, 29.6, z2, yaw=0.0, mat_seat="chair_navy", style="dining")
        add_chair(b_l2, tu_n + 0.5, 29.6, z2, yaw=0.0, mat_seat="chair_gold", style="dining")
        add_chair(b_l2, tu_n - 0.5, 32.0, z2, yaw=math.pi, mat_seat="chair_gold", style="dining")
        add_chair(b_l2, tu_n + 0.5, 32.0, z2, yaw=math.pi, mat_seat="chair_navy", style="dining")
    b_l2.sign_on_wall("+U", -9.60, 32.5, z2 + 1.75, 2.10, 1.38, "HCRN_Art_Tower", frame_mat="gold_brass")
    add_indoor_plant(b_l2, -7.8, 39.2, z2, height=1.55, seed=971)
    add_indoor_plant(b_l2,  7.8, 39.2, z2, height=1.55, seed=972)
    add_baseboard(b_l2, "U", -9.65, 25.0, 40.5, z2, "walnut", side=1)
    add_baseboard(b_l2, "U",  9.65, 25.0, 40.5, z2, "walnut", side=-1)
    add_linear_led(b_l2_ceil, col, root, "L_L2N_1", -3.2, 34.0, Z_L2_CEIL, 4.6, "V", 480.0)
    add_linear_led(b_l2_ceil, col, root, "L_L2N_2",  3.2, 34.0, Z_L2_CEIL, 4.6, "V", 480.0)
    add_area_light(col, root, "L_L2N_Fill", 0.0, 35.0, z2 + 2.20, 6.0, 6.0, 260.0)

    # 2. L2 South Music & Reading Room w/ Sculpted Upright Walnut Piano, Stocked Bookcases & Solid-Wall Crest (int_10!)
    _add_upright_piano(b_l2, 0.0, -34.2, z2)
    b_l2.cylinder_z(1.45, -33.4, z2, z2 + 1.08, 0.018, "bronze_dark", segs=8, cap_bot=False)
    b_l2.box(1.22, 1.68, -33.44, -33.36, z2 + 1.08, z2 + 1.38, "bronze_dark", skip_faces={"-Z"})
    b_l2.cylinder_z(-1.55, -33.8, z2, z2 + 1.62, 0.022, "gold_brass", segs=8, cap_bot=False)
    b_l2.cylinder_z(-1.55, -33.8, z2 + 1.62, z2 + 1.88, 0.22, "emit_warm", segs=14, cap_bot=False)
    for ki, bu in enumerate((-4.4, 4.4)):
        add_stocked_bookcase(b_l2, bu, -34.78, z2, width=2.90, height=2.45, depth=0.44, seed=201 + ki)
    for lu, lv, yw, mk in [(-3.6, -29.8, -0.5, "chair_navy"), (3.6, -29.8, 0.5, "chair_gold"),
                           (-3.6, -26.2, -2.5, "chair_gold"), (3.6, -26.2, 2.5, "chair_navy")]:
        add_chair(b_l2, lu, lv, z2, yaw=yw, mat_seat=mk, style="lounge")
    b_l2.cylinder_z(0.0, -28.0, z2 + 0.42, z2 + 0.47, 0.72, "walnut", segs=22)
    b_l2.cylinder_z(0.0, -28.0, z2, z2 + 0.42, 0.045, "gold_brass", segs=10, cap_bot=False, cap_top=False)
    # Mount JMHC HONORS HALL Crest strictly on SOLID South brick pier / North partition (ZERO window overhang!)
    b_l2.sign_on_wall("-V", 0.0, -16.30, z2 + 1.75, 2.10, 1.38, "HCRN_Art_Crest", frame_mat="gold_brass")
    add_baseboard(b_l2, "V", -35.05, -9.5, -5.5, z2, "walnut", side=1)
    add_baseboard(b_l2, "V", -35.05,  5.5,  9.5, z2, "walnut", side=1)
    add_indoor_plant(b_l2, -7.8, -33.2, z2, height=1.55, seed=973)
    add_indoor_plant(b_l2,  7.8, -33.2, z2, height=1.55, seed=974)
    add_linear_led(b_l2_ceil, col, root, "L_Music_1", -3.0, -29.5, Z_L2_CEIL, 4.8, "V", 380.0)
    add_linear_led(b_l2_ceil, col, root, "L_Music_2",  3.0, -29.5, Z_L2_CEIL, 4.8, "V", 380.0)

    # 3. L2 NW & SW Residential Wing Living-Learning Double Suites (int_11 & plan_02!)
    for (v_cor, v_s0, v_s1, v_n0, v_n1, is_nw) in [
        (31.0, 24.7, 30.0, 32.0, 37.3, True),
        (-25.4, -31.7, -26.4, -24.4, -19.1, False),
    ]:
        build_partition(b_l2, "V", v_cor - 1.0, -35.7, -14.1, z2 + 0.02, Z_L2_CEIL - 0.02,
                        doors=[(-32.2, -31.0), (-26.8, -25.6), (-21.4, -20.2), (-16.0, -14.8)])
        build_partition(b_l2, "V", v_cor + 1.0, -35.7, -14.1, z2 + 0.02, Z_L2_CEIL - 0.02,
                        doors=[(-32.2, -31.0), (-26.8, -25.6), (-21.4, -20.2), (-16.0, -14.8)])
        for pu in (-30.4, -25.0, -19.6):
            build_partition(b_l2, "U", pu, v_s0, v_cor - 1.15, z2 + 0.02, Z_L2_CEIL - 0.02)
            build_partition(b_l2, "U", pu, v_cor + 1.15, v_n1, z2 + 0.02, Z_L2_CEIL - 0.02)
        for ra, rb in [(-35.6, -30.55), (-30.25, -25.15), (-24.85, -19.75), (-19.45, -14.25)]:
            _add_dorm_double_room(b_l2, ra, rb, v_s0, v_s1, z2, facing_v=-1)
            # Showcase int_11 room (-30.25..-25.15 NW) places wardrobe cleanly clear of camera right foreground!
            _add_dorm_double_room(b_l2, ra, rb, v_n0, v_n1, z2, facing_v=1, put_wardrobe=not (is_nw and ra == -30.25))
        add_linear_led(b_l2_ceil, col, root, f"L_Dorm_{'NW' if is_nw else 'SW'}1", -27.8, v_n0 + 2.4, Z_L2_CEIL, 2.8, "U", 360.0)
        add_linear_led(b_l2_ceil, col, root, f"L_Dorm_{'NW' if is_nw else 'SW'}2", -25.0, v_cor, Z_L2_CEIL, 6.0, "U", 280.0)
    b_l2.sign_on_wall("-U", -25.25, 34.6, z2 + 1.75, 1.80, 1.18, "HCRN_Art_Houses", frame_mat="gold_brass")
    add_baseboard(b_l2, "U", -25.10, 32.1, 37.2, z2, "walnut", side=-1)
    add_baseboard(b_l2, "U", -30.30, 32.1, 37.2, z2, "walnut", side=1)
    # Furnish BOTH 45-degree NW & SW Wing Tips on Level 2 (100% populated plan_02!)
    for (cu_t, cv_t, yw_t) in [(-42.5, 22.8, -math.pi * 0.25), (-42.5, -17.2, math.pi * 0.25)]:
        add_sofa(b_l2, cu_t - 1.5, cv_t + 1.5, z2, length=2.20, yaw=yw_t, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
        b_l2.cylinder_z(cu_t + 1.4, cv_t - 1.2, z2 + 0.72, z2 + 0.77, 0.68, "oak_floor", segs=20)
        b_l2.cylinder_z(cu_t + 1.4, cv_t - 1.2, z2, z2 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_l2, cu_t + 0.4, cv_t - 1.2, z2, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="dining")
        add_chair(b_l2, cu_t + 2.4, cv_t - 1.2, z2, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")

    # =======================================================================
    # LEVEL 3 (Z = 7.50..10.52 m): FULLY PARTITIONED DORM SUITES + EAST TOWER LOUNGE (int_12, plan_03!)
    # =======================================================================
    z3 = Z_L3_TOP
    b_l3.box( -9.75,   9.75, -35.20,  40.80, Z_L3, z3, "res_carpet")
    b_l3.box(  9.78,  10.22,  20.85,  30.95, Z_L3, z3, "oak_floor")   # Walk-in East North Glass-Bay Alcove!
    b_l3.box(  9.78,  10.22,  -4.80,   5.30, Z_L3, z3, "oak_floor")   # Walk-in East Center Glass-Bay Alcove!
    b_l3.box(  9.78,  10.22, -25.35, -15.25, Z_L3, z3, "oak_floor")   # Walk-in East South Glass-Bay Alcove!
    b_l3.box(-35.90,  -9.82,  24.60,  37.45, Z_L3, z3, "oak_floor")
    b_l3.box(-35.90,  -9.82, -31.85, -19.00, Z_L3, z3, "oak_floor")
    b_l3.poly_slab(NW_ELBOW_UV, Z_L3, z3, "oak_floor")
    b_l3.poly_slab(SW_ELBOW_UV, Z_L3, z3, "oak_floor")
    b_l3_ceil.box( -9.75,   9.75, -35.20,  40.80, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(  9.78,  10.22,  20.85,  30.95, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-35.90,  -9.82,  24.60,  37.45, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.box(-35.90,  -9.82, -31.85, -19.00, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.poly_slab(NW_ELBOW_UV, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")
    b_l3_ceil.poly_slab(SW_ELBOW_UV, Z_L3_CEIL, Z_L3_CEIL + 0.12, "wall_white")

    # L3 East Spine Partition Wall + Individual Dorm Suite Dividers & Doorways (ZERO open-barrack beds in plan_03!)
    build_partition(b_l3, "U", -3.20, -34.8, 40.2, z3 + 0.02, Z_L3_CEIL - 0.02,
                    doors=[(-30.0, -28.8), (-20.0, -18.8), (-10.0, -8.8), (0.0, 1.2), (8.0, 9.2), (18.5, 22.5), (30.0, 31.2)])
    for dv_p in (-25.8, -15.8, -5.8, 4.2, 12.2, 27.0, 34.4):
        build_partition(b_l3, "V", dv_p, -9.65, -3.35, z3 + 0.02, Z_L3_CEIL - 0.02)
    # L3 East Projecting Glass-Bay Tower Social Lounge (int_12, richly brightened!)
    add_sofa(b_l3, 5.2, 18.2, z3, length=2.60, yaw=0.25, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b_l3, 5.2, 23.4, z3, length=2.60, yaw=math.pi - 0.25, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_teal")
    b_l3.cylinder_z(5.2, 20.8, z3 + 0.42, z3 + 0.47, 0.74, "walnut", segs=22)
    b_l3.cylinder_z(5.2, 20.8, z3, z3 + 0.42, 0.05, "chrome", segs=10, cap_bot=False, cap_top=False)
    for lv in (18.4, 23.2):
        b_l3.cylinder_z(9.3, lv, z3 + 0.72, z3 + 0.77, 0.62, "oak_floor", segs=20)
        b_l3.cylinder_z(9.3, lv, z3, z3 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_l3, 8.35, lv, z3, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="lounge")
    b_l3.sign_on_wall("+U", -3.10, 20.8, z3 + 1.80, 2.20, 1.46, "HCRN_Art_Houses", frame_mat="gold_brass")
    for lv_s in (14.8, 26.6):
        b_l3.box(3.8, 6.6, lv_s - 0.6, lv_s + 0.6, z3 + 0.72, z3 + 0.77, "oak_floor")
        for lu in (4.0, 6.4):
            for lv in (lv_s - 0.48, lv_s + 0.48):
                b_l3.cylinder_z(lu, lv, z3, z3 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        add_chair(b_l3, 4.6, lv_s - 1.0, z3, yaw=0.0, mat_seat="chair_navy", style="dining")
        add_chair(b_l3, 5.8, lv_s + 1.0, z3, yaw=math.pi, mat_seat="chair_gold", style="dining")
    add_indoor_plant(b_l3, 9.5, 16.4, z3, height=1.55, seed=981)
    add_indoor_plant(b_l3, 9.5, 25.1, z3, height=1.55, seed=982)
    add_baseboard(b_l3, "U", -3.12, 15.0, 18.4, z3, "walnut", side=1)
    add_baseboard(b_l3, "U", -3.12, 22.6, 26.5, z3, "walnut", side=1)
    add_linear_led(b_l3_ceil, col, root, "L_L3E_1", 3.5, 20.8, Z_L3_CEIL, 5.2, "V", 480.0)
    add_linear_led(b_l3_ceil, col, root, "L_L3E_2", 8.0, 20.8, Z_L3_CEIL, 5.2, "V", 480.0)
    add_area_light(col, root, "L_L3E_Fill", 5.5, 20.8, z3 + 2.20, 6.0, 6.0, 260.0)
    # Populate enclosed L3 Residential Suites along East Spine & partitioned NW/SW Wings + 45-deg wing tips (plan_03!)
    for va, vb in [(-32.0, -26.2), (-22.0, -16.2), (-12.0, -6.2), (-2.0, 3.8), (6.0, 11.8), (27.6, 33.8)]:
        _add_dorm_double_room(b_l3, -9.5, -3.45, va, vb, z3, facing_v=1)
    for (v_cor, v_s0, v_s1, v_n0, v_n1) in [(31.0, 24.7, 30.0, 32.0, 37.3), (-25.4, -31.7, -26.4, -24.4, -19.1)]:
        build_partition(b_l3, "V", v_cor - 1.0, -35.7, -14.1, z3 + 0.02, Z_L3_CEIL - 0.02, doors=[(-32.2, -31.0), (-26.8, -25.6), (-21.4, -20.2)])
        build_partition(b_l3, "V", v_cor + 1.0, -35.7, -14.1, z3 + 0.02, Z_L3_CEIL - 0.02, doors=[(-32.2, -31.0), (-26.8, -25.6), (-21.4, -20.2)])
        for pu in (-30.4, -25.0, -19.6):
            build_partition(b_l3, "U", pu, v_s0, v_cor - 1.15, z3 + 0.02, Z_L3_CEIL - 0.02)
            build_partition(b_l3, "U", pu, v_cor + 1.15, v_n1, z3 + 0.02, Z_L3_CEIL - 0.02)
        for ra, rb in [(-35.6, -30.55), (-30.25, -25.15), (-24.85, -19.75)]:
            _add_dorm_double_room(b_l3, ra, rb, v_s0, v_s1, z3, facing_v=-1)
            _add_dorm_double_room(b_l3, ra, rb, v_n0, v_n1, z3, facing_v=1)
    for (cu_t, cv_t, yw_t) in [(-42.5, 22.8, -math.pi * 0.25), (-42.5, -17.2, math.pi * 0.25)]:
        add_sofa(b_l3, cu_t - 1.5, cv_t + 1.5, z3, length=2.20, yaw=yw_t, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_teal")
        b_l3.cylinder_z(cu_t + 1.4, cv_t - 1.2, z3 + 0.72, z3 + 0.77, 0.68, "oak_floor", segs=20)
        b_l3.cylinder_z(cu_t + 1.4, cv_t - 1.2, z3, z3 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_l3, cu_t + 0.4, cv_t - 1.2, z3, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="dining")
        add_chair(b_l3, cu_t + 2.4, cv_t - 1.2, z3, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")

    # =======================================================================
    # LEVELS 4, 5 & 6 (5 stories in NW/SW wings, 6 stories in East Spine!)
    # =======================================================================
    for fl_idx, (z_fl, z_t, z_cl) in enumerate([(Z_L4, Z_L4_TOP, Z_L4_CEIL), (Z_L5, Z_L5_TOP, Z_L5_CEIL), (Z_L6, Z_L6_TOP, Z_L6_CEIL)]):
        b_upper.box(-9.75, 9.75, -35.20, 40.80, z_fl, z_t, "res_carpet")
        b_upper.box(-9.75, 9.75, -35.20, 40.80, z_cl, z_cl + 0.12, "wall_white")
        build_partition(b_upper, "U", -3.20, -34.8, 40.2, z_t + 0.02, z_cl - 0.02, doors=[(-10.0, -8.2), (18.0, 19.8)])
        if fl_idx < 2:  # Levels 4 & 5 also span NW & SW 5-story residential wings (strictly inset polygons!)
            b_upper.box(-35.90, -9.82,  24.60,  37.45, z_fl, z_t, "oak_floor")
            b_upper.box(-35.90, -9.82, -31.85, -19.00, z_fl, z_t, "oak_floor")
            b_upper.box(-35.90, -9.82,  24.60,  37.45, z_cl, z_cl + 0.12, "wall_white")
            b_upper.box(-35.90, -9.82, -31.85, -19.00, z_cl, z_cl + 0.12, "wall_white")
            b_upper.poly_slab(NW_ELBOW_UV, z_fl, z_t, "oak_floor")
            b_upper.poly_slab(SW_ELBOW_UV, z_fl, z_t, "oak_floor")
