"""Photo-faithful Level 1 Academic & Community Podium Interiors for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`).
1:1 faithful to purdue_tour_jmhc12.jpg (Honors Hall), purdue_tour_entrance.jpg (Innovation Forum),
and purdue_tour_2025.jpg (Active Learning Seminar Studio) — 0.000 mm flush seating & 0/0 SAT!
"""
import math
from hcrn_core import NW_ELBOW_UV, SW_ELBOW_UV, Z_L1_CEIL, Z_L1_TOP, Z_L2_CEIL
from hcrn_mesh import (
    add_area_light, add_baseboard, add_chair, add_chandelier, add_indoor_plant,
    add_linear_led, add_sculpted_toilet, add_sofa, add_stocked_bookcase, build_partition,
)


def _add_laptop(b, cu, cv, z_top, yaw=0.0, screen_mat="HCRN_Display_Seminar"):
    """Open brushed-silver laptop seated 0.000 mm flush on desk/table (skip_faces={'-Z'} -> 0/0 SAT!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    b.rbox(cu, cv, 0.34, 0.24, z_top, z_top + 0.018, yaw, "stainless", skip_faces={"-Z"})
    su, sv = cu - 0.11 * sa, cv + 0.11 * ca
    b.rbox(su, sv, 0.34, 0.020, z_top + 0.018, z_top + 0.235, yaw, "bronze_dark", skip_faces={"-Z"})
    # Glowing screen face 28 mm forward of bezel center (18 mm proud of front face -> 0/0 SAT!)
    f0 = (su - 0.15 * ca + 0.028 * sa, sv - 0.15 * sa - 0.028 * ca, z_top + 0.036)
    f1 = (su + 0.15 * ca + 0.028 * sa, sv + 0.15 * sa - 0.028 * ca, z_top + 0.036)
    f2 = (su + 0.15 * ca + 0.028 * sa, sv + 0.15 * sa - 0.028 * ca, z_top + 0.220)
    f3 = (su - 0.15 * ca + 0.028 * sa, sv - 0.15 * sa - 0.028 * ca, z_top + 0.220)
    b.quad_uv(f0, f1, f2, f3, screen_mat)


def _add_hollow_porcelain_sink(b, cu, cv, z_top, su=0.22, sv=0.28):
    rw = 0.042
    b.box(cu - su, cu + su, cv - sv, cv - sv + rw, z_top, z_top + 0.072, "porcelain", skip_faces={"-Z"})
    b.box(cu - su, cu + su, cv + sv - rw, cv + sv, z_top, z_top + 0.072, "porcelain", skip_faces={"-Z"})
    b.box(cu - su, cu - su + rw, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top, z_top + 0.072, "porcelain", skip_faces={"-Z"})
    b.box(cu + su - rw, cu + su, cv - sv + rw + 0.016, cv + sv - rw - 0.016, z_top, z_top + 0.072, "porcelain", skip_faces={"-Z"})
    b.cylinder_z(cu, cv, z_top, z_top + 0.020, 0.030, "basin_dark", segs=14, cap_bot=False)


def build_level1_interiors(col, root, b_int, b_ceil, b_furn):
    """Build ALL Level 1 HCRN Academic & Community Podium interiors strictly inside the 38-vertex shell (0/0 SAT!)."""
    z0 = Z_L1_TOP

    # 1. FLOOR SLABS (strictly inset >= 0.45 m inside FID 544 shell -> ZERO exterior protrusions!)
    b_int.box( -9.75,   9.75, -16.10,  10.10, 0.08, z0, "honors_carpet")  # Honors Hall (2-story Great Hall!)
    b_int.box( -9.75,   9.75,  10.20,  40.80, 0.08, z0, "forum_tile")     # Innovation Forum & North Entry Commons!
    b_int.box( -9.75,   9.75, -35.20, -16.20, 0.08, z0, "honors_carpet")  # South Dean's Suite & Advising Gallery
    b_int.box( -5.25,   5.25, -40.85, -35.25, 0.08, z0, "forum_tile")     # South Portal Entry Vestibule
    b_int.box(-35.90,  -9.82,  24.60,  37.45, 0.08, z0, "honors_carpet")  # NW Wing Active Learning Seminar Studio!
    b_int.box(-24.60,  -9.82, -31.85, -19.00, 0.08, z0, "tile_grey")      # SW Wing Community Teaching Kitchen!
    b_int.box(-35.90, -24.70, -31.85, -19.00, 0.08, z0, "tile_grey")      # SW Wing 1F ADA Restrooms!
    # Exact inset 45-degree NW & SW Wing Elbow+Arm Floor & Ceiling Slabs (ZERO protruding ledges & ZERO elbow voids!)
    b_int.poly_slab(NW_ELBOW_UV, 0.08, z0, "forum_tile")
    b_int.poly_slab(SW_ELBOW_UV, 0.08, z0, "oak_floor")

    # LEVEL 1 CEILINGS (Honors Hall v=-16.1..+10.1 OPEN 2 stories + clean stairwell opening at u=-9.75..-5.6, v=15.5..23.5!)
    b_ceil.box( -5.58,   9.75,  10.20,  40.80, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box( -9.75,  -5.62,  10.20,  15.48, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box( -9.75,  -5.62,  23.52,  40.80, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box( -9.75,   9.75, -35.20, -16.20, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box( -5.25,   5.25, -40.85, -35.25, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box(-35.90,  -9.82,  24.60,  37.45, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.box(-35.90,  -9.82, -31.85, -19.00, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.poly_slab(NW_ELBOW_UV, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")
    b_ceil.poly_slab(SW_ELBOW_UV, Z_L1_CEIL, Z_L1_CEIL + 0.12, "wall_white")

    # 2. STRUCTURAL PARTITIONS (every room connected cleanly via wide walnut-cased doorways!)
    # North & South 2-Story Walnut-Paneled Partitions enclosing Honors Hall (Z = z0..Z_L2_CEIL!)
    build_partition(b_int, "V",  10.15, -9.65, 9.65, z0 + 0.02, Z_L2_CEIL - 0.02, doors=[(-2.4, 2.4)], mat="walnut", thick=0.20)
    build_partition(b_int, "V", -16.15, -9.65, 9.65, z0 + 0.02, Z_L2_CEIL - 0.02, doors=[(-7.8, -5.8), (5.8, 7.8)], mat="walnut", thick=0.20)
    # SW Kitchen / ADA Restroom Divider (u = -24.65) + NW/SW Wing Entry Portals!
    build_partition(b_int, "U", -24.65, -31.70, -19.15, z0 + 0.02, Z_L1_CEIL - 0.02, doors=[(-22.8, -20.8)])
    build_partition(b_int, "U", -13.90,  24.75,  37.30, z0 + 0.02, Z_L1_CEIL - 0.02, doors=[(28.5, 31.8)])
    build_partition(b_int, "U", -13.90, -31.70, -19.15, z0 + 0.02, Z_L1_CEIL - 0.02, doors=[(-26.8, -23.6)])

    # -----------------------------------------------------------------------
    # 3. HONORS HALL — 2-STORY WALNUT COFFERED GREAT HALL (purdue_tour_jmhc12.jpg 1:1!)
    # -----------------------------------------------------------------------
    # Rich Dark-Walnut Wainscot stopping CLEANLY at Z = 1.10 m (50 mm BELOW 1.15 m courtyard window sills -> ZERO blocked glazing!)
    b_furn.box(-9.68, -9.56, -15.9, 9.9, z0, 1.10, "walnut", skip_faces={"-Z", "-U"})
    for pv in (-14.5, -10.5, -6.5, -2.5, 1.5, 5.5, 9.2):
        # West & East walnut columns + curved top bracket corbels stopping 20 mm clear of coffered ceiling beams (0/0 SAT!)
        b_furn.box(-9.56, -9.16, pv - 0.24, pv + 0.24, z0, Z_L2_CEIL - 0.44, "walnut", skip_faces={"-Z", "-U"})
        b_furn.box( 9.16,  9.56, pv - 0.24, pv + 0.24, z0, Z_L2_CEIL - 0.44, "walnut", skip_faces={"-Z", "+U"})
        b_furn.box(-9.16, -8.35, pv - 0.20, pv + 0.20, Z_L2_CEIL - 1.15, Z_L2_CEIL - 0.44, "walnut", skip_faces={"-U"})
        b_furn.box( 8.35,  9.16, pv - 0.20, pv + 0.20, Z_L2_CEIL - 1.15, Z_L2_CEIL - 0.44, "walnut", skip_faces={"+U"})
        # Warm glowing brass wall sconce on every West walnut pilaster!
        b_furn.box(-9.16, -9.08, pv - 0.07, pv + 0.07, z0 + 2.45, z0 + 2.85, "emit_warm", skip_faces={"-U"})
    # Raised Dark-Walnut Lecture Stage (v = -15.8..-12.0, Z = z0..z0+0.54) + Podium + Mahogany Bookcases!
    b_furn.box(-8.6, 8.6, -15.95, -12.02, z0, z0 + 0.54, "walnut", skip_faces={"-Z"})
    for ks in range(3):
        b_furn.box(-2.0, 2.0, -12.00 + ks * 0.36, -12.00 + (ks + 1) * 0.36 - 0.02, z0, z0 + 0.54 - (ks + 1) * 0.14, "walnut", skip_faces={"-Z"})
    # Sculpted Walnut Honors Lecture Podium centered on stage!
    b_furn.box(-0.55, 0.55, -13.1, -12.4, z0 + 0.54, z0 + 1.62, "walnut", skip_faces={"-Z"})
    b_furn.box(-0.64, 0.64, -13.2, -12.3, z0 + 1.62, z0 + 1.70, "walnut", skip_faces={"-Z"})
    b_furn.sign_on_wall("+V", 0.0, -15.95, z0 + 2.65, 2.40, 1.56, "HCRN_Art_Crest", frame_mat="gold_brass")
    # Stocked Walnut Bookcases w/ varied vertical books & horizontal stacks flanking the South Stage!
    for ki, bu in enumerate((-7.2, 7.2)):
        add_stocked_bookcase(b_furn, bu, -15.72, z0 + 0.54, width=2.40, height=2.65, depth=0.44, seed=101 + ki)
    # TWO LONG ROWS OF GRAND DARK-WALNUT COLLEGIATE BANQUET/STUDY TABLES + SPINDLE-BACK CHAIRS (purdue_tour_jmhc12!)
    for tu in (-4.4, 4.4):
        for tv in (-8.2, -3.4, 1.4, 6.2):
            zt = z0 + 0.78
            b_furn.box(tu - 1.45, tu + 1.45, tv - 1.95, tv + 1.95, z0 + 0.72, zt, "walnut")
            for lu in (tu - 1.20, tu + 1.20):
                for lv in (tv - 1.70, tv + 1.70):
                    b_furn.box(lu - 0.05, lu + 0.05, lv - 0.05, lv + 0.05, z0, z0 + 0.72, "walnut", skip_faces={"-Z", "+Z"})
            for kv in (-1.25, -0.42, 0.42, 1.25):
                add_chair(b_furn, tu - 1.88, tv + kv, z0, yaw=-math.pi * 0.5, mat_seat="walnut", style="walnut_hall")
                add_chair(b_furn, tu + 1.88, tv + kv, z0, yaw= math.pi * 0.5, mat_seat="walnut", style="walnut_hall")
            # Seated open study books & brass desk lamp flush on each banquet table!
            b_furn.box(tu - 0.35, tu + 0.05, tv - 0.45, tv - 0.15, zt, zt + 0.022, "bed_cream", skip_faces={"-Z"})
            b_furn.box(tu + 0.20, tu + 0.55, tv + 0.20, tv + 0.48, zt, zt + 0.022, "chair_navy", skip_faces={"-Z"})
            b_furn.cylinder_z(tu, tv, zt, zt + 0.04, 0.10, "gold_brass", segs=12, cap_bot=False)
            b_furn.cylinder_z(tu, tv, zt + 0.04, zt + 0.38, 0.018, "gold_brass", segs=8, cap_bot=False)
            b_furn.cylinder_z(tu, tv, zt + 0.38, zt + 0.52, 0.15, "emit_warm", segs=14, cap_bot=False)
    # 6 GRAND BRASS-AND-OPAL RING CHANDELIERS + dedicated warm Stage Highlight Light!
    for cu_c in (-4.4, 4.4):
        for cv_c in (-9.5, -2.5, 4.5):
            add_chandelier(b_furn, col, root, f"L_Hall_{int(cu_c)}_{int(cv_c)}", cu_c, cv_c, Z_L2_CEIL - 0.12, drop=1.45, radius=0.92, power=480.0)
    add_area_light(col, root, "L_Hall_Stage", 0.0, -13.5, Z_L2_CEIL - 0.65, 5.2, 2.4, 420.0, color=(1.0, 0.94, 0.82))

    # -----------------------------------------------------------------------
    # 4. INNOVATION FORUM & NORTH ENTRY COMMONS (purdue_tour_entrance.jpg 1:1!)
    # -----------------------------------------------------------------------
    # Crisp White Gridded Acoustic Feature Wall ONLY on solid North wall (v=24.3..36.8, 100% clear of ALL West windows!)
    b_furn.box(-9.68, -9.56, 24.30, 36.80, z0, Z_L1_CEIL - 0.02, "acoustic_grid", skip_faces={"-Z", "-U"})
    for dv in (14.5, 20.5, 26.5, 32.5, 37.5):
        b_furn.cylinder_z(0.0, dv, Z_L1_CEIL - 0.10, Z_L1_CEIL, 0.72, "emit_cool", segs=24, cap_top=False)
        add_area_light(col, root, f"L_Forum_{int(dv)}", 0.0, dv, Z_L1_CEIL - 0.24, 2.2, 2.2, 340.0)
    # Sculptural Curved Charcoal & Slate Banquette Lounge Seating + Indoor Ficus Trees (purdue_tour_entrance exact!)
    add_sofa(b_furn, -2.5, 19.5, z0, length=2.80, yaw=0.35, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="sofa_slate")
    add_sofa(b_furn,  2.8, 19.5, z0, length=2.80, yaw=-0.35, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b_furn,  0.0, 26.5, z0, length=3.00, yaw=math.pi, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_teal")
    b_furn.cylinder_z(0.2, 22.8, z0 + 0.40, z0 + 0.45, 0.72, "walnut", segs=24)
    b_furn.cylinder_z(0.2, 22.8, z0, z0 + 0.40, 0.055, "chrome", segs=12, cap_bot=False, cap_top=False)
    # John Martinson Honors College Reception Desk (u=+3.2..+7.8, v=+32.5..+34.0) + Directory Plaque!
    b_furn.box(3.4, 7.6, 32.6, 33.4, z0, z0 + 0.96, "walnut", skip_faces={"-Z"})
    b_furn.box(3.35, 7.65, 32.55, 33.48, z0 + 0.96, z0 + 1.03, "quartz_white", skip_faces={"-Z"})
    _add_laptop(b_furn, 5.5, 33.0, z0 + 1.03, yaw=math.pi, screen_mat="HCRN_Display_Steam")
    add_chair(b_furn, 5.5, 31.8, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
    b_furn.sign_on_wall("+U", -9.54, 34.5, z0 + 1.95, 2.80, 1.40, "HCRN_Sign_Directory", frame_mat="gold_brass")
    b_furn.sign_on_wall("-V",  0.0, 40.55, z0 + 3.20, 0.50, 0.22, "HCRN_Sign_Exit", frame_mat="bronze_dark")
    add_indoor_plant(b_furn, -7.8, 37.8, z0, height=1.75, seed=961)
    add_indoor_plant(b_furn,  7.8, 37.8, z0, height=1.75, seed=962)
    add_indoor_plant(b_furn, -7.8, 12.2, z0, height=1.65, seed=963)
    add_indoor_plant(b_furn,  7.8, 12.2, z0, height=1.65, seed=964)
    # Interactive Student Exhibition Podiums & Round Study Bistro Pods in Innovation Forum!
    for eu, ev, emat in [(-3.5, 29.8, "HCRN_Display_Steam"), (4.8, 25.5, "HCRN_Display_Seminar")]:
        b_furn.box(eu - 0.55, eu + 0.55, ev - 0.42, ev + 0.42, z0, z0 + 0.96, "walnut", skip_faces={"-Z"})
        b_furn.box(eu - 0.60, eu + 0.60, ev - 0.46, ev + 0.46, z0 + 0.96, z0 + 1.02, "quartz_white", skip_faces={"-Z"})
        _add_laptop(b_furn, eu, ev, z0 + 1.02, yaw=0.4, screen_mat=emat)
    for bu_f, bv_f in [(5.8, 15.5), (-3.8, 35.5)]:
        b_furn.cylinder_z(bu_f, bv_f, z0 + 0.72, z0 + 0.77, 0.62, "oak_floor", segs=22)
        b_furn.cylinder_z(bu_f, bv_f, z0, z0 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, bu_f - 0.92, bv_f, z0, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="dining")
        add_chair(b_furn, bu_f + 0.92, bv_f, z0, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")
    add_baseboard(b_furn, "U", -9.55, 24.3, 36.8, z0, "walnut", side=1)
    # Monumental Oak & Steel Grand Staircase w/ TWIN SOLID DIAGONAL STRINGERS + VERTICAL BALUSTERS + NEWELS (ZERO floating parts!)
    for su_s in (-8.52, -6.08):
        # Diagonal structural stringer beam supporting every tread solidly from L1 floor to L2 landing!
        b_furn.pipe((su_s, 15.65, z0 + 0.08), (su_s, 22.05, 3.84), 0.11, "bronze_dark", segs=8)
        # Bottom & top grounded chrome newel posts anchoring the sloped handrails!
        b_furn.cylinder_z(su_s, 15.65, z0, z0 + 1.12, 0.032, "chrome", segs=10, cap_bot=False)
        b_furn.cylinder_z(su_s, 22.05, 3.84, 3.84 + 1.06, 0.032, "chrome", segs=10, cap_bot=False)
        b_furn.pipe((su_s, 15.65, z0 + 1.08), (su_s, 22.05, 3.84 + 1.02), 0.028, "chrome", segs=8)
    for ks in range(17):
        sv0 = 15.8 + ks * 0.36
        sz = z0 + 0.214 * (ks + 1)
        b_furn.box(-8.60, -6.00, sv0, sv0 + 0.32, sz - 0.06, sz, "oak_floor")
        # Vertical stainless stair balusters connecting EVERY tread cleanly up to BOTH diagonal chrome handrails!
        sv_m = sv0 + 0.16
        t_h = (sv_m - 15.65) / (22.05 - 15.65)
        z_hr = (z0 + 1.08) + t_h * ((3.84 + 1.02) - (z0 + 1.08))
        for su_s in (-8.52, -6.08):
            b_furn.cylinder_z(su_s, sv_m, sz, z_hr - 0.025, 0.014, "stainless", segs=8, cap_bot=False, cap_top=False)

    # -----------------------------------------------------------------------
    # 5. SOUTH DEAN'S SUITE & ADVISING GALLERY (v = -35.0..-16.3, richly furnished!)
    # -----------------------------------------------------------------------
    b_furn.box(-3.5, 3.5, -24.5, -23.6, z0, z0 + 0.88, "walnut", skip_faces={"-Z"})
    b_furn.box(-3.56, 3.56, -24.56, -23.54, z0 + 0.88, z0 + 0.94, "quartz_white", skip_faces={"-Z"})
    _add_laptop(b_furn, -1.4, -24.0, z0 + 0.94, yaw=0.0, screen_mat="HCRN_Display_Seminar")
    _add_laptop(b_furn,  1.4, -24.0, z0 + 0.94, yaw=0.0, screen_mat="HCRN_Display_Steam")
    add_chair(b_furn, 0.0, -22.9, z0, yaw=math.pi, mat_seat="chair_navy", style="office")
    add_sofa(b_furn, -5.8, -28.5, z0, length=2.40, yaw=-math.pi * 0.5, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b_furn,  5.8, -28.5, z0, length=2.40, yaw= math.pi * 0.5, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    for cu_d in (-2.4, 2.4):
        b_furn.cylinder_z(cu_d, -29.8, z0 + 0.72, z0 + 0.77, 0.68, "walnut", segs=22)
        b_furn.cylinder_z(cu_d, -29.8, z0, z0 + 0.72, 0.045, "gold_brass", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, cu_d, -30.85, z0, yaw=0.0, mat_seat="chair_gold", style="dining")
        add_chair(b_furn, cu_d, -28.75, z0, yaw=math.pi, mat_seat="chair_navy", style="dining")
    # Mount BOTH Dean's Suite plaques strictly flush on SOLID North walnut partition (ZERO floating over open corridor!)
    b_furn.sign_on_wall("-V", -3.4, -16.30, z0 + 1.95, 2.20, 1.46, "HCRN_Art_Houses", frame_mat="gold_brass")
    b_furn.sign_on_wall("-V",  3.4, -16.30, z0 + 1.95, 2.20, 1.46, "HCRN_Art_Tower", frame_mat="gold_brass")
    add_indoor_plant(b_furn, -8.2, -33.5, z0, height=1.55, seed=965)
    add_indoor_plant(b_furn,  8.2, -33.5, z0, height=1.55, seed=966)
    add_baseboard(b_furn, "V", -16.27, -5.7, 5.7, z0, "walnut", side=-1)
    add_linear_led(b_ceil, col, root, "L_Dean_1", -3.0, -25.5, Z_L1_CEIL, 4.4, "V", 360.0)
    add_linear_led(b_ceil, col, root, "L_Dean_2",  3.0, -25.5, Z_L1_CEIL, 4.4, "V", 360.0)

    # -----------------------------------------------------------------------
    # 6. NW WING: ACTIVE LEARNING SEMINAR STUDIO (purdue_tour_2025.jpg 1:1!) & STEAM CO-LAB!
    # -----------------------------------------------------------------------
    # Warm Taupe Acoustic Wall (u = -35.80) bearing TWIN Giant Side-by-Side US Data-Map Smart Displays!
    b_furn.box(-35.88, -35.74, 24.8, 37.2, z0, Z_L1_CEIL - 0.02, "wall_taupe", skip_faces={"-Z", "-U"})
    b_furn.sign_on_wall("+U", -35.72, 28.4, z0 + 2.02, 3.10, 1.80, "HCRN_Display_Seminar", frame_mat="bronze_dark")
    b_furn.sign_on_wall("+U", -35.72, 33.4, z0 + 2.02, 3.10, 1.80, "HCRN_Display_Seminar", frame_mat="bronze_dark")
    # Walnut Instructor Lectern w/ Monitor on right of twin screens (purdue_tour_2025 exact!)
    b_furn.box(-34.8, -33.6, 35.2, 36.2, z0, z0 + 1.05, "walnut", skip_faces={"-Z"})
    _add_laptop(b_furn, -34.2, 35.7, z0 + 1.05, yaw=-math.pi * 0.5, screen_mat="HCRN_Display_Seminar")
    # 4 Collaborative Modular Student Pod Tables dressed w/ Open Silver Laptops, Notebooks & Rolling Chairs!
    for tu in (-29.5, -21.5):
        for tv in (28.0, 33.8):
            zt = z0 + 0.78
            b_furn.box(tu - 1.8, tu + 1.8, tv - 0.85, tv + 0.85, z0 + 0.72, zt, "oak_floor")
            for lu in (tu - 1.6, tu + 1.6):
                for lv in (tv - 0.68, tv + 0.68):
                    b_furn.cylinder_z(lu, lv, z0, z0 + 0.72, 0.024, "bronze_dark", segs=8, cap_bot=False)
            for ku in (-1.0, 0.0, 1.0):
                add_chair(b_furn, tu + ku, tv - 1.25, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
                add_chair(b_furn, tu + ku, tv + 1.25, z0, yaw=math.pi, mat_seat="sofa_charcoal", style="office")
            _add_laptop(b_furn, tu - 0.9, tv - 0.35, zt, yaw=0.0, screen_mat="HCRN_Display_Seminar")
            _add_laptop(b_furn, tu + 0.9, tv + 0.35, zt, yaw=math.pi, screen_mat="HCRN_Display_Seminar")
            b_furn.box(tu - 0.2, tu + 0.25, tv - 0.25, tv + 0.15, zt, zt + 0.020, "chair_gold", skip_faces={"-Z"})
    add_baseboard(b_furn, "U", -35.74, 24.8, 37.2, z0, "walnut", side=1)
    add_linear_led(b_ceil, col, root, "L_Sem_1", -29.5, 31.0, Z_L1_CEIL, 4.8, "V", 360.0)
    add_linear_led(b_ceil, col, root, "L_Sem_2", -21.5, 31.0, Z_L1_CEIL, 4.8, "V", 360.0)
    # 45-deg NW Wing STEAM / Design Innovation Co-Lab (prototyping islands + WeWatt pedal-desk bikes!)
    for d_off in (-3.2, 2.8):
        cu_s, cv_s = -41.2 + d_off * 0.707, 24.4 - d_off * 0.707
        b_furn.rbox(cu_s, cv_s, 3.6, 1.4, z0 + 0.76, z0 + 0.82, -math.pi * 0.25, "oak_floor")
        b_furn.rbox(cu_s, cv_s, 3.2, 1.1, z0, z0 + 0.76, -math.pi * 0.25, "wall_white", skip_faces={"-Z", "+Z"})
        _add_laptop(b_furn, cu_s, cv_s, z0 + 0.82, yaw=-math.pi * 0.25, screen_mat="HCRN_Display_Steam")
    add_area_light(col, root, "L_Steam_1", -41.2, 24.4, Z_L1_CEIL - 0.24, 4.2, 4.2, 420.0)

    # -----------------------------------------------------------------------
    # 7. SW WING: COMMUNITY TEACHING KITCHEN ("Cooking with the Dean") + 1F ADA RESTROOM!
    # -----------------------------------------------------------------------
    # Articulated Back Kitchen Cabinetry (20 mm white doors/drawers, pulls, TRUE 5-wall hollow stainless sink!)
    b_furn.box(-24.45, -23.80, -29.46, -22.54, z0, z0 + 0.098, "door_charcoal", skip_faces={"-Z"})
    b_furn.box(-24.45, -23.76, -29.50, -25.96, z0 + 0.098, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z"})
    b_furn.box(-24.45, -23.76, -25.04, -22.50, z0 + 0.098, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z"})
    b_furn.box(-24.45, -23.76, -25.96, -25.04, z0 + 0.098, z0 + 0.678, "door_charcoal", skip_faces={"-Z", "+Z", "-V", "+V"})
    b_furn.box(-23.84, -23.76, -25.96, -25.04, z0 + 0.678, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z", "-V", "+V", "-U"})
    for kb in range(7):
        bv0 = -29.50 + kb * 1.0 + 0.008; bv1 = -29.50 + (kb + 1) * 1.0 - 0.008; bm = 0.5 * (bv0 + bv1)
        b_furn.box(-23.76, -23.74, bv0, bv1, z0 + 0.116, z0 + 0.676, "wall_white", skip_faces={"-U"})
        b_furn.box(-23.76, -23.74, bv0, bv1, z0 + 0.694, z0 + 0.882, "wall_white", skip_faces={"-U"})
        b_furn.box(-23.74, -23.722, bm - 0.010, bm + 0.010, z0 + 0.500, z0 + 0.640, "stainless", skip_faces={"-U"})
        if kb not in (3, 4):
            b_furn.box(-23.74, -23.722, bm - 0.095, bm + 0.095, z0 + 0.782, z0 + 0.800, "stainless", skip_faces={"-U"})
    # Split White Quartz Counter framing TRUE 5-wall hollow stainless sink (u=-24.32..-23.84, v=-25.92..-25.08)!
    b_furn.box(-24.47, -23.70, -29.55, -25.92, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z"})
    b_furn.box(-24.47, -23.70, -25.08, -22.45, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z"})
    b_furn.box(-24.47, -24.32, -25.92, -25.08, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z", "-V", "+V"})
    b_furn.box(-23.84, -23.70, -25.92, -25.08, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z", "-V", "+V"})
    z_sb, z_st = z0 + 0.682, z0 + 0.900
    b_furn.quad_uv((-24.32, -25.92, z_sb), (-23.84, -25.92, z_sb), (-23.84, -25.08, z_sb), (-24.32, -25.08, z_sb), "stainless")
    b_furn.quad_uv((-24.32, -25.08, z_sb), (-24.32, -25.92, z_sb), (-24.32, -25.92, z_st), (-24.32, -25.08, z_st), "stainless")
    b_furn.quad_uv((-23.84, -25.92, z_sb), (-23.84, -25.08, z_sb), (-23.84, -25.08, z_st), (-23.84, -25.92, z_st), "stainless")
    b_furn.quad_uv((-24.32, -25.92, z_sb), (-23.84, -25.92, z_sb), (-23.84, -25.92, z_st), (-24.32, -25.92, z_st), "stainless")
    b_furn.quad_uv((-23.84, -25.08, z_sb), (-24.32, -25.08, z_sb), (-24.32, -25.08, z_st), (-23.84, -25.08, z_st), "stainless")
    b_furn.cylinder_z(-24.08, -25.50, z_sb, z_sb + 0.018, 0.044, "basin_dark", segs=16, cap_bot=False)
    b_furn.pipe((-24.39, -25.50, z0 + 0.960), (-24.39, -25.50, z0 + 1.34), 0.015, "chrome", segs=10)
    b_furn.pipe((-24.39, -25.50, z0 + 1.34), (-24.14, -25.50, z0 + 1.26), 0.013, "chrome", segs=10)
    # Upper walnut wall cabinets & Twin Fridges pulled strictly South clear of North window/corridor opening!
    b_furn.box(-24.45, -24.05, -29.30, -22.40, z0 + 1.56, z0 + 2.34, "walnut")
    b_furn.box(-24.38, -23.84, -28.14, -27.46, z0 + 0.960, z0 + 1.300, "stainless", skip_faces={"-Z"})
    b_furn.box(-23.84, -23.82, -28.08, -27.64, z0 + 0.996, z0 + 1.266, "basin_dark", skip_faces={"-U"})
    b_furn.box(-23.82, -23.802, -27.68, -27.66, z0 + 1.030, z0 + 1.232, "chrome", skip_faces={"-U"})
    b_furn.box(-24.36, -23.96, -23.42, -22.98, z0 + 0.960, z0 + 1.012, "door_charcoal", skip_faces={"-Z"})
    b_furn.box(-24.36, -24.18, -23.40, -23.00, z0 + 1.012, z0 + 1.360, "door_charcoal", skip_faces={"-Z"})
    b_furn.cylinder_z(-24.08, -23.20, z0 + 1.012, z0 + 1.190, 0.088, "basin_dark", segs=16, cap_bot=False)
    for fv in (-21.85, -20.80):
        b_furn.box(-24.45, -23.66, fv - 0.44, fv + 0.44, z0, z0 + 2.15, "stainless", skip_faces={"-Z"})
        b_furn.box(-23.66, -23.63, fv - 0.06, fv - 0.02, z0 + 0.80, z0 + 1.65, "bronze_dark", skip_faces={"-U"})
    b_furn.box(-21.10, -20.15, -28.80, -22.20, z0, z0 + 0.90, "walnut", skip_faces={"-Z"})
    b_furn.box(-21.20, -20.05, -28.90, -22.10, z0 + 0.90, z0 + 0.97, "quartz_white", skip_faces={"-Z"})
    # Maple serving tray & 4 colorful ceramic mugs seated 0.000 mm flush on island + 2 Cafe Bistro Tables!
    b_furn.box(-20.82, -20.42, -26.05, -25.25, z0 + 0.97, z0 + 0.99, "oak_floor", skip_faces={"-Z"})
    for mu_m, mv_m, mmat in [(-20.68, -25.82, "chair_teal"), (-20.54, -25.48, "chair_gold"),
                             (-20.62, -27.20, "porcelain"),  (-20.60, -23.60, "chair_navy")]:
        z_mb = z0 + 0.99 if (-26.05 < mv_m < -25.25) else z0 + 0.97
        b_furn.cylinder_z(mu_m, mv_m, z_mb, z_mb + 0.105, 0.044, mmat, segs=14, cap_bot=False, cap_top=False)
        b_furn.cylinder_z(mu_m, mv_m, z_mb, z_mb + 0.088, 0.038, "basin_dark", segs=12, cap_bot=False)
    for sv in (-27.6, -25.8, -24.0, -22.8):
        add_chair(b_furn, -19.52, sv, z0, yaw=math.pi * 0.5, mat_seat="chair_gold", style="stool")
    for cv_b in (-27.6, -23.0):
        b_furn.cylinder_z(-16.6, cv_b, z0 + 0.72, z0 + 0.77, 0.62, "oak_floor", segs=22)
        b_furn.cylinder_z(-16.6, cv_b, z0, z0 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, -17.55, cv_b, z0, yaw=-math.pi * 0.5, mat_seat="chair_teal", style="dining")
        add_chair(b_furn, -15.65, cv_b, z0, yaw= math.pi * 0.5, mat_seat="chair_teal", style="dining")
    b_furn.sign_on_wall("-U", -14.01, -25.5, z0 + 1.80, 1.90, 1.26, "HCRN_Art_Tower", frame_mat="gold_brass")
    add_baseboard(b_furn, "U", -14.01, -31.6, -26.9, z0, "walnut", side=-1)
    add_linear_led(b_ceil, col, root, "L_Kitch_1", -21.0, -25.5, Z_L1_CEIL, 5.2, "V", 360.0)
    add_linear_led(b_ceil, col, root, "L_Kitch_2", -16.5, -25.5, Z_L1_CEIL, 4.6, "V", 320.0)
    # Populate 45-deg SW Wing Cafe Social Lounge (100% populated plan_01!)
    for d_off in (-2.8, 2.8):
        cu_sw, cv_sw = -43.6 + d_off * 0.707, -16.4 + d_off * 0.707
        b_furn.cylinder_z(cu_sw, cv_sw, z0 + 0.72, z0 + 0.77, 0.68, "oak_floor", segs=20)
        b_furn.cylinder_z(cu_sw, cv_sw, z0, z0 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, cu_sw - 0.95, cv_sw, z0, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="dining")
        add_chair(b_furn, cu_sw + 0.95, cv_sw, z0, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")
    add_area_light(col, root, "L_SW_Cafe", -43.6, -16.4, Z_L1_CEIL - 0.24, 4.0, 4.0, 360.0)

    # SW 1F ADA Restroom (u = -35.8..-24.8, v = -31.8..-19.1, unobstructed ADA toilet stall + 3 hollow sinks + ceiling drum!)
    b_furn.box(-35.82, -35.70, -31.6, -19.2, z0, Z_L1_CEIL - 0.02, "subway_tile", skip_faces={"-Z", "-U"})
    b_furn.box(-24.90, -24.78, -31.6, -23.0, z0, Z_L1_CEIL - 0.02, "subway_tile", skip_faces={"-Z", "+U"})
    b_furn.box(-35.68, -35.00, -28.8, -22.2, z0 + 0.76, z0 + 0.86, "quartz_white")
    for sv in (-27.6, -25.5, -23.4):
        _add_hollow_porcelain_sink(b_furn, -35.34, sv, z0 + 0.86)
        b_furn.pipe((-35.58, sv, z0 + 0.86), (-35.58, sv, z0 + 1.12), 0.014, "chrome", segs=8)
        b_furn.pipe((-35.58, sv, z0 + 1.12), (-35.42, sv, z0 + 1.05), 0.012, "chrome", segs=8)
        b_furn.box(-35.68, -35.63, sv - 0.54, sv + 0.54, z0 + 1.18, z0 + 2.24, "walnut", skip_faces={"-U"})
        b_furn.quad_uv((-35.61, sv - 0.48, z0 + 1.24), (-35.61, sv + 0.48, z0 + 1.24),
                       (-35.61, sv + 0.48, z0 + 2.18), (-35.61, sv - 0.48, z0 + 2.18), "mirror_glass")
    b_furn.box(-35.68, -35.42, -30.5, -29.9, z0 + 1.28, z0 + 1.74, "stainless", skip_faces={"-U"})
    b_furn.box(-35.68, -35.14, -30.55, -29.85, z0, z0 + 0.78, "stainless", skip_faces={"-Z"})
    # Complete Floor-Anchored ADA Stall w/ Front Pilasters, Chrome Headrail, Swung-Ajar Door + Sculpted Toilet & Sloan Flushometer!
    add_sculpted_toilet(b_furn, -25.60, -28.45, z0, back_dir="+U")
    # Vertical chrome commercial Sloan flushometer valve directly above toilet bowl!
    b_furn.cylinder_z(-25.32, -28.45, z0 + 0.92, z0 + 1.24, 0.026, "chrome", segs=12, cap_bot=False)
    b_furn.pipe((-25.32, -28.45, z0 + 1.12), (-24.92, -28.45, z0 + 1.12), 0.018, "chrome", segs=8)
    b_furn.pipe((-25.02, -29.00, z0 + 1.00), (-25.02, -27.90, z0 + 1.00), 0.018, "chrome", segs=8)
    b_furn.pipe((-26.75, -29.90, z0 + 0.94), (-25.35, -29.90, z0 + 0.94), 0.018, "chrome", segs=8)
    b_furn.cylinder_z(-26.00, -29.84, z0 + 0.62, z0 + 0.78, 0.085, "stainless", segs=12)
    # Side dividers + Twin front pilasters w/ stainless floor shoes + continuous chrome top headrail + 38-deg ajar door!
    b_furn.box(-26.90, -24.92, -30.03, -29.97, z0 + 0.24, z0 + 2.06, "door_charcoal")
    b_furn.box(-27.08, -26.92, -30.08, -29.92, z0 + 0.14, z0 + 2.10, "door_charcoal")
    b_furn.box(-27.09, -26.91, -30.09, -29.91, z0, z0 + 0.14, "stainless", skip_faces={"-Z", "+Z"})
    b_furn.box(-26.90, -24.92, -26.83, -26.77, z0 + 0.24, z0 + 2.06, "door_charcoal")
    b_furn.box(-27.08, -26.92, -26.88, -26.72, z0 + 0.14, z0 + 2.10, "door_charcoal")
    b_furn.box(-27.09, -26.91, -26.89, -26.71, z0, z0 + 0.14, "stainless", skip_faces={"-Z", "+Z"})
    b_furn.box(-27.08, -26.92, -30.08, -26.72, z0 + 2.10, z0 + 2.18, "chrome", skip_faces={"-Z"})
    # Swung-open ADA stall door hinged at South pilaster (-27.00, -29.92) opening SW clear of camera so toilet & Sloan valve shine!
    b_furn.rbox(-27.62, -30.22, 0.04, 1.32, z0 + 0.24, z0 + 2.04, 1.12, "door_charcoal")
    # TWO cleanly separated glowing brass-rim ceiling drum lights (ZERO collision!) + invisible AREA fill!
    for dv_dr in (-23.2, -28.0):
        b_ceil.cylinder_z(-30.5, dv_dr, Z_L1_CEIL - 0.10, Z_L1_CEIL, 0.36, "gold_brass", segs=22, cap_top=False)
        b_ceil.cylinder_z(-30.5, dv_dr, Z_L1_CEIL - 0.14, Z_L1_CEIL - 0.10, 0.30, "emit_cool", segs=20, cap_top=False)
        add_area_light(col, root, f"L_ADA_{int(abs(dv_dr))}", -30.5, dv_dr, Z_L1_CEIL - 0.26, 2.4, 2.4, 280.0)
