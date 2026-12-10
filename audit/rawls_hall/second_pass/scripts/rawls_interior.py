"""Complete 4-story "Three-Dimensional Town Square" interior for Jerry S. Rawls Hall
(rawls_hall, RAWL): Soaring 4-story Barrel-Vaulted Central Atrium, State St. Commons &
Boiler Café, Room 1086 Tiered Case-Study Auditorium, Career & Advising Center, L2 Finance
& Markets Trading Lab, L3 Graduate MBA Seminar & Faculty Suites, L4 Glass Pedestrian
Skywalk Gallery & Dean's Executive Boardroom, plus stacked 4-Wall Tiled ADA Restrooms."""

import math
from rawls_core import (
    MATS, Z_GROUND, Z_L1, Z_L1_CEIL, Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL,
    Z_L4, Z_L4_CEIL, Z_ROOF, Z_VAULT_EAVE, Z_VAULT_PEAK, add_area_light,
    make_box, make_cyl, make_prism, make_quad_extrude_u, make_textured_panel,
)
from rawls_fixtures import (
    build_atrium_stair, build_bookshelf, build_exec_chair,
    build_glass_balustrade_u, build_glass_balustrade_v,
    build_room1086_auditorium, build_tiled_ada_restroom, build_trading_lab,
)

GAP = 0.008


def _build_slabs_and_atrium_structure(coll):
    """4-story structural floor slabs with a dramatic 4-story central atrium opening
    (u in [-19.5, +12.5], v in [-2.8, +10.2]), soaring acoustic barrel-vault ribs,
    limestone columns, glass mezzanine balustrades & grand atrium staircase."""
    # Level 1 Ground Floor Slab across entire building footprint (strictly inside walls -> 0 SAT, 0 gaps!)
    make_box(coll, "Int_Slab_L1_North", -20.76, 33.58, 11.48, 19.96, Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_box(coll, "Int_Slab_L1_Atrium", -28.95, 40.70, -3.28, 11.46, Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_box(coll, "Int_Slab_L1_East", 40.72, 47.98, 3.60, 13.38, Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_box(coll, "Int_Slab_L1_SW", -12.24, -3.50, -23.78, -3.30, Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_box(coll, "Int_Slab_L1_SWSEJoin", -3.48, -2.72, -12.68, -3.30, Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_prism(coll, "Int_Slab_L1_SE", [(-2.70, -12.70), (0.62, -16.18), (40.55, -3.30), (-2.70, -3.30)], Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)
    make_prism(coll, "Int_Slab_L1_SECorner", [(40.72, 3.12), (40.78, 3.12), (42.56, -2.84), (40.72, -3.28)], Z_GROUND, Z_L1, MATS["terrazzo"], 0.4)

    # Levels 2, 3, 4 Floor Slabs + Ceilings with OPEN 4-STORY CENTRAL ATRIUM VOID (u in [-19.58, 12.60], v in [-2.42, 9.60])
    for fl, zc_below, z_flr in (("L2", Z_L1_CEIL, Z_L2), ("L3", Z_L2_CEIL, Z_L3), ("L4", Z_L3_CEIL, Z_L4)):
        # North Wing + Atrium North Mezzanine Walkway (cleanly partitioned -> 0 SAT!)
        make_box(coll, f"Int_Slab_{fl}_North", -20.76, 33.58, 9.60, 19.96, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_North", -20.76, 33.58, 9.60, 19.96, zc_below, zc_below + 0.025, MATS["ceil_white"])
        # NE Corner Extension (u in [33.62, 40.68], v in [9.60, 18.98])
        make_box(coll, f"Int_Slab_{fl}_NE", 33.62, 40.68, 9.60, 18.98, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_NE", 33.62, 40.68, 9.60, 18.98, zc_below, zc_below + 0.025, MATS["ceil_white"])
        # West Tower / Boardroom & Skywalk Gallery Deck (cleanly clear of North & Atrium columns!)
        make_box(coll, f"Int_Slab_{fl}_West", -28.95, -20.78, -3.28, 11.46, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_West", -28.95, -20.78, -3.28, 11.46, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_box(coll, f"Int_Slab_{fl}_WestMezz", -20.76, -19.58, -3.28, 9.58, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_WestMezz", -20.76, -19.58, -3.28, 9.58, zc_below, zc_below + 0.025, MATS["ceil_white"])
        # East Wing + Atrium East Mezzanine Gallery (split cleanly clear of North, East SouthWall & Atrium columns!)
        make_box(coll, f"Int_Slab_{fl}_EastAtrium", 12.60, 40.70, -2.40, 9.58, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_EastAtrium", 12.60, 40.70, -2.40, 9.58, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_box(coll, f"Int_Slab_{fl}_EastSheetz", 40.72, 47.98, 3.60, 13.38, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_EastSheetz", 40.72, 47.98, 3.60, 13.38, zc_below, zc_below + 0.025, MATS["ceil_white"])
        # South Mezzanine Bridge + SW & SE Wings (cleanly clear of Atrium columns & SE walls!)
        make_box(coll, f"Int_Slab_{fl}_SBridge", -19.56, -16.10, -3.28, -2.42, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_SBridge", -19.56, -16.10, -3.28, -2.42, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_box(coll, f"Int_Slab_{fl}_SW", -16.08, -3.50, -23.78, -2.42, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_SW", -16.08, -3.50, -23.78, -2.42, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_box(coll, f"Int_Slab_{fl}_SEBridge", -3.48, 40.70, -3.28, -2.42, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_SEBridge", -3.48, 40.70, -3.28, -2.42, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_box(coll, f"Int_Slab_{fl}_SWSEJoin", -3.48, -2.72, -12.68, -3.30, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_box(coll, f"Int_Ceil_{fl}_SWSEJoin", -3.48, -2.72, -12.68, -3.30, zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_prism(coll, f"Int_Slab_{fl}_SE", [(-2.70, -12.70), (0.62, -16.18), (40.55, -3.30), (-2.70, -3.30)],
                   zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_prism(coll, f"Int_Ceil_{fl}_SE", [(-2.70, -12.70), (0.62, -16.18), (40.55, -3.30), (-2.70, -3.30)],
                   zc_below, zc_below + 0.025, MATS["ceil_white"])
        make_prism(coll, f"Int_Slab_{fl}_SECorner", [(40.72, 3.12), (40.78, 3.12), (42.56, -2.84), (40.72, -3.28)],
                   zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        make_prism(coll, f"Int_Ceil_{fl}_SECorner", [(40.72, 3.12), (40.78, 3.12), (42.56, -2.84), (40.72, -3.28)],
                   zc_below, zc_below + 0.025, MATS["ceil_white"])
        # Glass & Oak Atrium Mezzanine Balustrades guarding all 4 open edges (split cleanly around L2 stair landing!)
        build_glass_balustrade_u(coll, f"Int_AtriumRail_{fl}_N", -19.45, 12.45, 9.68, z_flr)
        if fl == "L2":
            build_glass_balustrade_u(coll, f"Int_AtriumRail_{fl}_S1", -19.45, -10.80, -2.50, z_flr)
            build_glass_balustrade_u(coll, f"Int_AtriumRail_{fl}_S2", -9.05, 12.45, -2.50, z_flr)
            make_box(coll, "Int_AtriumStair_L2Landing", -10.76, -9.08, -2.40, -0.05, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
        else:
            build_glass_balustrade_u(coll, f"Int_AtriumRail_{fl}_S", -19.45, 12.45, -2.50, z_flr)
        build_glass_balustrade_v(coll, f"Int_AtriumRail_{fl}_W", -19.66, -2.40, 9.58, z_flr)
        build_glass_balustrade_v(coll, f"Int_AtriumRail_{fl}_E", 12.68, -2.40, 9.58, z_flr)

    # Level 4 Upper Ceilings over perimeter wings (Z = Z_L4_CEIL = 20.15, unique names -> 0 SAT!)
    make_box(coll, "Int_TopCeil_L4_North", -20.76, 33.58, 11.92, 19.96, Z_L4_CEIL, Z_L4_CEIL + 0.03, MATS["ceil_white"])
    make_box(coll, "Int_TopCeil_L4_NE", 33.62, 40.68, 13.82, 18.98, Z_L4_CEIL, Z_L4_CEIL + 0.03, MATS["ceil_white"])
    make_box(coll, "Int_TopCeil_L4_EastMain", 33.62, 47.98, 3.60, 13.38, Z_L4_CEIL, Z_L4_CEIL + 0.03, MATS["ceil_white"])
    make_box(coll, "Int_TopCeil_L4_EastMid", 24.22, 33.58, 3.60, 11.88, Z_L4_CEIL, Z_L4_CEIL + 0.03, MATS["ceil_white"])
    make_box(coll, "Int_TopCeil_L4_SW", -16.08, -3.50, -23.78, -3.72, Z_L4_CEIL, Z_L4_CEIL + 0.03, MATS["ceil_white"])

    # Soaring Arched Steel & Oak Acoustic Barrel-Vault Ribs overhead in Central Atrium (Z = 24.4..27.4 m!)
    v_min, v_max = -3.20, 11.40
    v_mid = 0.5 * (v_min + v_max)
    half_s = 0.5 * (v_max - v_min)
    segs = 14
    for r_i, ru in enumerate((-18.5, -11.5, -4.5, 2.5, 9.5, 16.5)):
        pts_t, pts_b = [], []
        for s in range(segs + 1):
            t = -1.0 + 2.0 * (s / segs)
            vv = v_mid + t * half_s
            zz = Z_VAULT_EAVE + (Z_VAULT_PEAK - Z_VAULT_EAVE) * math.cos(t * math.pi * 0.5) - 0.50
            pts_t.append((vv, zz))
            pts_b.append((vv, zz - 0.32))
        make_quad_extrude_u(coll, f"Int_AtriumArchRib_{r_i}", ru - 0.14, ru + 0.14, pts_t + list(reversed(pts_b)), MATS["steel"])

    # 8 Monumental Full-Height Limestone & Oak Atrium Columns framing the "3D Town Square"
    for cu in (-19.2, -8.5, 2.0, 12.2):
        for cv in (-2.0, 9.2):
            make_cyl(coll, f"Int_AtriumCol_{cu:.1f}_{cv:.1f}", cu, cv, Z_L1 + GAP, Z_VAULT_EAVE - 0.45, 0.36, segs=18, mat=MATS["limestone"])

    # Monumental Open Oak-and-Steel Grand Atrium Staircase rising cleanly onto the L2 South Landing!
    build_atrium_stair(coll, "Int_AtriumGrandStair_L1L2", -17.8, -10.80, -2.25, -0.10, Z_L1, Z_L2, n_steps=18)

    # Vertical Old Gold & Black Daniels School of Business Atrium Welcome Banners hanging from L4!
    for idx, bu in enumerate((-5.0, 5.5)):
        make_box(coll, f"Int_AtriumBannerRod_{idx}", bu - 1.15, bu + 1.15, 9.52, 9.58, 19.20, 19.26, MATS["old_gold"])
        make_textured_panel(
            coll, f"Int_AtriumBanner_{idx}",
            (bu - 1.08, 9.50, 14.80), (bu + 1.08, 9.50, 14.80),
            (bu + 1.08, 9.50, 19.16), (bu - 1.08, 9.50, 19.16),
            MATS["tex_banner"],
        )

    # Ground-Floor Atrium Building Directory Kiosk + Modern Lounge Seating Pods!
    make_box(coll, "Int_AtriumDir_Body", -17.50, -17.20, 4.20, 6.20, Z_L1, Z_L1 + 2.55, MATS["walnut"])
    make_textured_panel(
        coll, "Int_AtriumDir_Face",
        (-17.19, 6.08, Z_L1 + 0.30), (-17.19, 4.32, Z_L1 + 0.30),
        (-17.19, 4.32, Z_L1 + 2.45), (-17.19, 6.08, Z_L1 + 2.45),
        MATS["tex_directory"],
    )
    # 3 Modern Atrium Collaborative Study Lounge Tables & Upholstered Chairs on L1 Terrazzo Commons
    for idx, (lu, lv) in enumerate(((-5.0, 4.5), (1.5, 4.5), (7.8, 4.5))):
        make_cyl(coll, f"Int_AtriumTblTop_{idx}", lu, lv, Z_L1 + 0.72, Z_L1 + 0.77, 0.92, segs=24, mat=MATS["oak"])
        make_cyl(coll, f"Int_AtriumTblBase_{idx}", lu, lv, Z_L1, Z_L1 + 0.715, 0.08, mat=MATS["black_metal"])
        for c_i, (du, dv) in enumerate(((-1.25, 0), (1.25, 0), (0, -1.25), (0, 1.25))):
            build_exec_chair(coll, f"Int_AtriumCh_{idx}_{c_i}", lu + du, lv + dv, Z_L1, face_u=-du, face_v=-dv, mat=MATS["fabric_gold"] if c_i % 2 == 0 else MATS["fabric_navy"])


def _build_level1_rooms(coll):
    """Level 1: State St. Business Commons & Boiler Café (North), Room 1086 Tiered Case-Study
    Business Auditorium (SE), Career & Advising Center (SW), and 1F 4-Wall Tiled ADA Restroom (East)."""
    z0, z1 = Z_L1, Z_L1_CEIL - GAP

    # 1. STATE ST. BUSINESS COMMONS & BOILER CAFÉ (u in [-18.5, +12.5], v in [11.6, 19.9])
    # Espresso & Boiler Coffee Counter on East side of Commons w/ walnut front slats, twin group heads & bakery display!
    make_box(coll, "Int_Cafe_CounterBody", 9.60, 10.45, 13.40, 18.60, z0, z0 + 1.02, MATS["walnut"])
    for sl_i in range(14):
        sv = 13.55 + sl_i * 0.36
        make_box(coll, f"Int_Cafe_CounterSlat{sl_i}", 9.57, 9.596, sv, sv + 0.05, z0 + 0.06, z0 + 0.98, MATS["oak"])
    make_box(coll, "Int_Cafe_CounterTop", 9.50, 10.55, 13.30, 18.70, z0 + 1.025, z0 + 1.08, MATS["granite_cnt"])
    # Commercial 2-group brushed-stainless espresso machine w/ black portafilter heads + POS + pastry case w/ pastries
    make_box(coll, "Int_Cafe_Espresso", 9.72, 10.30, 16.60, 17.65, z0 + 1.085, z0 + 1.56, MATS["steel"])
    make_box(coll, "Int_Cafe_EspressoTop", 9.76, 10.26, 16.66, 17.59, z0 + 1.565, z0 + 1.62, MATS["black_metal"])
    for gv in (16.90, 17.35):
        make_cyl(coll, f"Int_Cafe_GroupHead_{gv:.2f}", 9.66, gv, z0 + 1.30, z0 + 1.42, 0.048, mat=MATS["black_metal"])
    make_box(coll, "Int_Cafe_POSBase", 9.78, 10.18, 15.95, 16.38, z0 + 1.085, z0 + 1.38, MATS["black_metal"])
    make_box(coll, "Int_Cafe_PastryBase", 9.66, 10.36, 14.10, 15.70, z0 + 1.085, z0 + 1.18, MATS["oak"])
    make_box(coll, "Int_Cafe_PastryGlass", 9.68, 10.34, 14.12, 15.68, z0 + 1.185, z0 + 1.58, MATS["seafoam_transom"])
    for p_i in range(4):
        make_cyl(coll, f"Int_Cafe_Pastry_{p_i}", 10.00, 14.38 + p_i * 0.34, z0 + 1.19, z0 + 1.29, 0.11, mat=MATS["fabric_gold"])
    # Back café wall & crisp "RAWLS COMMONS • BOILER COFFEE BAR" Menu Board (facing West -> LEFT=+v, RIGHT=-v!)
    make_box(coll, "Int_Cafe_BackWall", 12.10, 12.30, 11.60, 19.96, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Cafe_MenuFrm", 12.02, 12.09, 13.80, 18.20, z0 + 2.05, z0 + 4.15, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Cafe_MenuFace",
        (12.015, 18.12, z0 + 2.13), (12.015, 13.88, z0 + 2.13),
        (12.015, 13.88, z0 + 4.07), (12.015, 18.12, z0 + 4.07),
        MATS["tex_cafe_menu"],
    )
    # Sunlit State St. Café Bistro Tables & Upholstered Lounge Booths (gsv_02..03 visible right through State St. glass!)
    for b_i, bu in enumerate((-12.5, -5.0, 2.5)):
        make_box(coll, f"Int_Cafe_BoothBase{b_i}", bu - 0.90, bu + 0.90, 17.80, 18.55, z0, z0 + 0.46, MATS["fabric_gold"], bevel=0.015)
        make_box(coll, f"Int_Cafe_BoothBack{b_i}", bu - 0.90, bu + 0.90, 18.42, 18.60, z0 + 0.465, z0 + 1.05, MATS["fabric_gold"], bevel=0.015)
        make_box(coll, f"Int_Cafe_TblTop{b_i}", bu - 0.85, bu + 0.85, 16.50, 17.50, z0 + 0.72, z0 + 0.77, MATS["oak"])
        make_cyl(coll, f"Int_Cafe_TblLeg{b_i}", bu, 17.00, z0, z0 + 0.715, 0.06, mat=MATS["black_metal"])
        build_exec_chair(coll, f"Int_Cafe_ChA{b_i}", bu - 0.45, 16.05, z0, face_u=0, face_v=+1, mat=MATS["fabric_sage"])
        build_exec_chair(coll, f"Int_Cafe_ChB{b_i}", bu + 0.45, 16.05, z0, face_u=0, face_v=+1, mat=MATS["fabric_sage"])
    for lu in (-12.5, -4.5, 3.5, 9.8):
        make_box(coll, f"Int_Cafe_LedF_{lu:.1f}", lu - 0.75, lu + 0.75, 15.80, 16.40, z1 - 0.04, z1 - GAP, MATS["steel"])
        make_box(coll, f"Int_Cafe_LedL_{lu:.1f}", lu - 0.68, lu + 0.68, 15.86, 16.34, z1 - 0.055, z1 - 0.042, MATS["lamp_opal"])

    # 2. ROOM 1086 TIERED CASE-STUDY AUDITORIUM (u in [13.5, 29.0], v in [-3.1, +8.5] — grand enclosed East-SE hall!)
    # Enclosing partitions w/ wide entry double doors from Atrium on West wall (u = 13.5, v in [2.0, 4.2])
    make_box(coll, "Int_1086_WallW1", 13.36, 13.52, -3.20, 1.98, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_1086_WallW2", 13.36, 13.52, 4.22, 8.60, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_1086_WallWH", 13.36, 13.52, 1.99, 4.21, z0 + 2.55, z1, MATS["wall_cream"])
    make_box(coll, "Int_1086_WallN", 13.54, 29.10, 8.50, 8.66, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_1086_WallS", 13.54, 29.10, -3.26, -3.10, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_1086_WallE", 28.94, 29.10, -3.08, 8.48, z0, z1, MATS["wall_cream"])
    # Illuminated LED EXIT Sign above Room 1086 Entry Doorway (facing West into Atrium!)
    make_box(coll, "Int_1086_ExitBox", 13.30, 13.35, 2.75, 3.45, z0 + 2.66, z0 + 2.98, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_1086_ExitFace",
        (13.295, 3.41, z0 + 2.70), (13.295, 2.79, z0 + 2.70),
        (13.295, 2.79, z0 + 2.94), (13.295, 3.41, z0 + 2.94),
        MATS["tex_exit"],
    )
    # Framed Purdue State St. Gallery Artwork in Atrium East Hallway (facing West -> LEFT=+v, RIGHT=-v!)
    make_box(coll, "Int_Atrium_ArtFrm", 13.28, 13.35, 5.10, 7.60, z0 + 1.35, z0 + 3.05, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Atrium_ArtFace",
        (13.275, 7.52, z0 + 1.42), (13.275, 5.18, z0 + 1.42),
        (13.275, 5.18, z0 + 2.98), (13.275, 7.52, z0 + 2.98),
        MATS["tex_art_state"],
    )
    build_room1086_auditorium(coll, 13.54, 28.92, -3.08, 8.48, z0, z1)

    # 3. CAREER & ADVISING CENTER (SW Wing: u in [-12.1, -3.6], v in [-23.7, -5.0] w/ full painted drywall & lounge!)
    make_box(coll, "Int_Career_WallN1", -12.15, -8.80, -4.95, -4.78, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_WallN2", -6.80, -3.55, -4.95, -4.78, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_WallNH", -8.79, -6.81, -4.95, -4.78, z0 + 2.55, z1, MATS["wall_cream"])
    # Painted cream interior drywall lining hiding exterior tan brick on West, East & South walls!
    make_box(coll, "Int_Career_DrywallW", -12.23, -12.18, -23.72, -4.98, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_DrywallE", -3.56, -3.51, -23.72, -4.98, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_DrywallS", -12.16, -3.58, -23.77, -23.72, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_Rug", -11.40, -4.40, -21.50, -7.20, z0, z0 + 0.018, MATS["carpet_charcoal"])
    # Career Center Welcome Reception Desk w/ Monitor + Visitor Lounge + Stocked Brochure Bookcase + RIGHT-WAY-ROUND Wall Sign!
    make_box(coll, "Int_Career_DeskBody", -9.60, -6.00, -15.60, -14.70, z0 + 0.022, z0 + 1.02, MATS["walnut"])
    make_box(coll, "Int_Career_DeskTop", -9.68, -5.92, -15.68, -14.62, z0 + 1.025, z0 + 1.08, MATS["granite_cnt"])
    make_box(coll, "Int_Career_Mon", -8.25, -7.35, -15.20, -15.12, z0 + 1.18, z0 + 1.62, MATS["black_metal"])
    make_cyl(coll, "Int_Career_MonStd", -7.80, -15.16, z0 + 1.085, z0 + 1.175, 0.028, mat=MATS["steel"])
    build_exec_chair(coll, "Int_Career_RecCh", -7.80, -16.15, z0 + 0.022, face_u=0, face_v=+1)
    # Visitor Waiting Lounge Chairs & Oak Coffee Table in foreground
    make_box(coll, "Int_Career_CoffeeTop", -10.80, -9.40, -11.80, -10.90, z0 + 0.44, z0 + 0.49, MATS["oak"])
    for cu in (-10.68, -9.52):
        for cv in (-11.68, -11.02):
            make_cyl(coll, f"Int_Career_CLeg_{cu:.1f}_{cv:.1f}", cu, cv, z0 + 0.022, z0 + 0.435, 0.022, mat=MATS["black_metal"])
    build_exec_chair(coll, "Int_Career_Vis1", -11.15, -10.15, z0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_exec_chair(coll, "Int_Career_Vis2", -11.15, -12.45, z0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_bookshelf(coll, "Int_Career_ShelfE", -4.15, -3.62, -19.50, -15.20, z0, z0 + 2.35, face_dir=-1)
    # South Wall Sign facing North (+v -> LEFT is +u, RIGHT is -u!)
    make_box(coll, "Int_Career_SignFrm", -11.20, -4.40, -23.70, -23.60, z0 + 1.65, z0 + 4.05, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Career_SignFace",
        (-4.48, -23.595, z0 + 1.72), (-11.12, -23.595, z0 + 1.72),
        (-11.12, -23.595, z0 + 3.98), (-4.48, -23.595, z0 + 3.98),
        MATS["tex_career"],
    )
    for lu in (-9.6, -6.0):
        for lv in (-11.2, -17.8):
            make_box(coll, f"Int_Career_LedF_{lu:.1f}_{lv:.1f}", lu - 0.55, lu + 0.55, lv - 0.28, lv + 0.28, z1 - 0.04, z1 - GAP, MATS["steel"])
            make_box(coll, f"Int_Career_LedL_{lu:.1f}_{lv:.1f}", lu - 0.48, lu + 0.48, lv - 0.22, lv + 0.22, z1 - 0.055, z1 - 0.042, MATS["lamp_opal"])

    # L1 SE & NE Collaborative Case-Study Breakout Clusters (fills L1 plan naturally!)
    for idx, (bu, bv) in enumerate(((4.0, -9.5), (14.5, -7.8), (21.5, 15.5))):
        make_box(coll, f"Int_L1_BreakTbl{idx}", bu - 1.5, bu + 1.5, bv - 0.65, bv + 0.65, z0 + 0.72, z0 + 0.77, MATS["oak"])
        make_box(coll, f"Int_L1_BreakPedA{idx}", bu - 1.1, bu - 0.9, bv - 0.40, bv + 0.40, z0, z0 + 0.715, MATS["walnut"])
        make_box(coll, f"Int_L1_BreakPedB{idx}", bu + 0.9, bu + 1.1, bv - 0.40, bv + 0.40, z0, z0 + 0.715, MATS["walnut"])
        for cu in (bu - 0.85, bu + 0.85):
            build_exec_chair(coll, f"Int_L1_BChN{idx}_{cu:.1f}", cu, bv + 1.05, z0, face_u=0, face_v=-1, mat=MATS["fabric_navy"])
            build_exec_chair(coll, f"Int_L1_BChS{idx}_{cu:.1f}", cu, bv - 1.05, z0, face_u=0, face_v=+1, mat=MATS["fabric_navy"])

    # 4. LEVEL 1 4-WALL SUBWAY-TILED ADA RESTROOM (East Wing: u in [31.0, 36.2], v in [5.5, 11.2])
    make_box(coll, "Int_Rest1_WallW", 30.84, 31.00, 5.50, 11.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallE", 36.20, 36.36, 5.50, 11.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallN", 31.02, 36.18, 11.20, 11.36, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallS1", 31.02, 31.38, 5.34, 5.50, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallS2", 32.45, 36.18, 5.34, 5.50, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallSH", 31.39, 32.44, 5.34, 5.50, z0 + 2.35, z1, MATS["wall_cream"])
    build_tiled_ada_restroom(coll, "Int_Restroom_L1", 31.00, 36.20, 5.50, 11.20, z0, z1)


def _build_upper_levels(coll):
    """Levels 2, 3 & 4: L2 Finance & Markets Trading Lab + 2F ADA Restroom,
    L3 Graduate MBA Seminar Room & Faculty Office Suite, L4 Glass Pedestrian Skywalk
    Gallery & NW 4F Dean's Executive Boardroom."""
    # --- LEVEL 2: FINANCE & MARKETS TRADING LAB (East Wing: u in [15.5, 26.5], v in [2.5, 11.2]) ---
    z2_0, z2_1 = Z_L2, Z_L2_CEIL - GAP
    make_box(coll, "Int_Trad_WallW1", 15.34, 15.50, 2.50, 5.80, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Trad_WallW2", 15.34, 15.50, 7.60, 11.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Trad_WallWH", 15.34, 15.50, 5.81, 7.59, z2_0 + 2.45, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Trad_WallE", 26.50, 26.66, 2.50, 11.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Trad_WallN", 15.52, 26.48, 11.20, 11.36, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Trad_WallS", 15.52, 26.48, 2.34, 2.50, z2_0, z2_1, MATS["wall_cream"])
    build_trading_lab(coll, 15.50, 26.50, 2.50, 11.20, z2_0, z2_1)
    # Stacked Level 2 4-Wall Tiled ADA Restroom (u in [31.0, 36.2], v in [5.5, 11.2])
    make_box(coll, "Int_Rest2_WallW", 30.84, 31.00, 5.50, 11.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallE", 36.20, 36.36, 5.50, 11.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallN", 31.02, 36.18, 11.20, 11.36, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallS1", 31.02, 31.38, 5.34, 5.50, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallS2", 32.45, 36.18, 5.34, 5.50, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallSH", 31.39, 32.44, 5.34, 5.50, z2_0 + 2.35, z2_1, MATS["wall_cream"])
    build_tiled_ada_restroom(coll, "Int_Restroom_L2", 31.00, 36.20, 5.50, 11.20, z2_0, z2_1)

    # --- LEVEL 3: GRADUATE MBA SEMINAR SUITE (North Wing: u in [4.0, 15.5], v in [12.0, 19.8]) & FACULTY SUITE (East: u in [36.0, 47.8], v in [3.8, 13.0]) ---
    z3_0, z3_1 = Z_L3, Z_L3_CEIL - GAP
    make_box(coll, "Int_Sem_WallW", 3.84, 4.00, 12.00, 19.92, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallE", 15.50, 15.66, 12.00, 19.92, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallS1", 4.02, 7.20, 11.84, 12.00, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallS2", 9.00, 15.48, 11.84, 12.00, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallSH", 7.21, 8.99, 11.84, 12.00, z3_0 + 2.45, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_Rug", 5.20, 14.20, 13.20, 18.60, z3_0, z3_0 + 0.018, MATS["carpet_charcoal"])
    # Seminar Conference Table + 10 Chairs + MGMT 645 Whiteboard on East Wall!
    make_box(coll, "Int_Sem_TblTop", 7.20, 12.40, 15.10, 16.90, z3_0 + 0.74, z3_0 + 0.80, MATS["oak"])
    for lu in (7.80, 11.80):
        make_box(coll, f"Int_Sem_TblPed_{lu:.1f}", lu - 0.12, lu + 0.12, 15.45, 16.55, z3_0 + 0.022, z3_0 + 0.735, MATS["walnut"])
    for i, cu in enumerate((7.8, 9.1, 10.4, 11.7)):
        build_exec_chair(coll, f"Int_Sem_ChN{i}", cu, 17.35, z3_0 + 0.022, face_u=0, face_v=-1, mat=MATS["fabric_navy"])
        build_exec_chair(coll, f"Int_Sem_ChS{i}", cu, 14.65, z3_0 + 0.022, face_u=0, face_v=+1, mat=MATS["fabric_navy"])
    # Open Analyst Laptops on MBA Seminar Table (screens angled toward camera!)
    for idx, lu in enumerate((8.45, 11.05)):
        make_box(coll, f"Int_Sem_LapBase{idx}", lu - 0.18, lu + 0.18, 15.60, 15.88, z3_0 + 0.805, z3_0 + 0.822, MATS["steel"])
        make_box(coll, f"Int_Sem_LapLid{idx}", lu - 0.18, lu + 0.18, 15.885, 15.905, z3_0 + 0.822, z3_0 + 1.06, MATS["steel"])
        make_textured_panel(
            coll, f"Int_Sem_LapScr{idx}",
            (lu - 0.16, 15.880, z3_0 + 0.84), (lu + 0.16, 15.880, z3_0 + 0.84),
            (lu + 0.16, 15.880, z3_0 + 1.04), (lu - 0.16, 15.880, z3_0 + 1.04),
            MATS["tex_laptop"],
        )
    make_box(coll, "Int_Sem_WBFrm", 15.41, 15.49, 13.40, 18.40, z3_0 + 1.15, z3_0 + 3.15, MATS["steel"])
    make_textured_panel(
        coll, "Int_Sem_WBFace",
        (15.405, 18.32, z3_0 + 1.22), (15.405, 13.48, z3_0 + 1.22),
        (15.405, 13.48, z3_0 + 3.08), (15.405, 18.32, z3_0 + 3.08),
        MATS["tex_whiteboard"],
    )
    make_box(coll, "Int_Sem_ArtFrm", 4.01, 4.08, 14.60, 17.20, z3_0 + 1.35, z3_0 + 3.10, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Sem_ArtFace",
        (4.085, 14.68, z3_0 + 1.42), (4.085, 17.12, z3_0 + 1.42),
        (4.085, 17.12, z3_0 + 3.03), (4.085, 14.68, z3_0 + 3.03),
        MATS["tex_art_dawn"],
    )
    for lu in (7.8, 11.8):
        make_box(coll, f"Int_Sem_LedF_{lu:.1f}", lu - 0.65, lu + 0.65, 15.70, 16.30, z3_1 - 0.04, z3_1 - GAP, MATS["steel"])
        make_box(coll, f"Int_Sem_LedL_{lu:.1f}", lu - 0.58, lu + 0.58, 15.76, 16.24, z3_1 - 0.055, z3_1 - 0.042, MATS["lamp_opal"])

    # L3 Faculty Office Suite (East Sheetz St. Wing: u in [38.0, 47.9], v in [3.8, 13.0] w/ painted drywall & workstation!)
    # Warm-cream interior drywall lining South wall & East piers around the 3 Sheetz St. windows (0 blocked glazing!)
    make_box(coll, "Int_Fac_DrywallS", 38.00, 47.92, 3.60, 3.65, z3_0, z3_1, MATS["wall_cream"])
    for p_i, (pv0, pv1) in enumerate(((3.66, 4.38), (6.82, 7.58), (10.02, 10.78), (12.82, 13.36))):
        make_box(coll, f"Int_Fac_DrywallEP{p_i}", 47.94, 47.99, pv0, pv1, z3_0, z3_1, MATS["wall_cream"])
    for b_i, (bv0, bv1) in enumerate(((4.40, 6.80), (7.60, 10.00), (10.80, 12.80))):
        make_box(coll, f"Int_Fac_DrywallEB{b_i}", 47.94, 47.99, bv0, bv1, z3_0, 11.20, MATS["wall_cream"])
        make_box(coll, f"Int_Fac_DrywallET{b_i}", 47.94, 47.99, bv0, bv1, 14.40, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Fac_Rug", 39.40, 46.60, 5.20, 11.60, z3_0, z3_0 + 0.018, MATS["carpet_charcoal"])
    make_box(coll, "Int_Fac_DeskTop", 43.20, 44.30, 7.20, 9.80, z3_0 + 0.74, z3_0 + 0.80, MATS["walnut"])
    make_box(coll, "Int_Fac_DeskPedA", 43.30, 44.20, 7.28, 7.90, z3_0 + 0.022, z3_0 + 0.735, MATS["oak"])
    make_box(coll, "Int_Fac_DeskPedB", 43.30, 44.20, 9.10, 9.72, z3_0 + 0.022, z3_0 + 0.735, MATS["oak"])
    for pz in (z3_0 + 0.24, z3_0 + 0.44, z3_0 + 0.62):
        make_box(coll, f"Int_Fac_PullA_{pz:.2f}", 44.205, 44.23, 7.50, 7.68, pz, pz + 0.018, MATS["chrome"])
        make_box(coll, f"Int_Fac_PullB_{pz:.2f}", 44.205, 44.23, 9.32, 9.50, pz, pz + 0.018, MATS["chrome"])
    # Faculty Workstation Monitor + Brass Banker's Desk Lamp + Framed Purdue Art on South Wall!
    make_box(coll, "Int_Fac_MonBody", 43.62, 43.68, 8.10, 8.90, z3_0 + 0.92, z3_0 + 1.38, MATS["black_metal"])
    make_cyl(coll, "Int_Fac_MonStd", 43.65, 8.50, z3_0 + 0.805, z3_0 + 0.915, 0.025, mat=MATS["steel"])
    make_cyl(coll, "Int_Fac_LampB", 43.75, 9.45, z3_0 + 0.805, z3_0 + 0.83, 0.09, mat=MATS["old_gold"])
    make_cyl(coll, "Int_Fac_LampS", 43.75, 9.45, z3_0 + 0.835, z3_0 + 1.18, 0.014, mat=MATS["old_gold"])
    make_cyl(coll, "Int_Fac_LampH", 43.75, 9.45, z3_0 + 1.185, z3_0 + 1.28, 0.14, 0.08, 16, MATS["lamp_opal"])
    make_box(coll, "Int_Fac_ArtFrm", 41.80, 44.40, 3.66, 3.74, z3_0 + 1.45, z3_0 + 3.15, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Fac_ArtFace",
        (44.32, 3.745, z3_0 + 1.52), (41.88, 3.745, z3_0 + 1.52),
        (41.88, 3.745, z3_0 + 3.08), (44.32, 3.745, z3_0 + 3.08),
        MATS["tex_art_bell"],
    )
    build_exec_chair(coll, "Int_Fac_ChMain", 44.80, 8.50, z3_0 + 0.022, face_u=-1, face_v=0)
    build_exec_chair(coll, "Int_Fac_ChG1", 42.30, 7.80, z3_0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_exec_chair(coll, "Int_Fac_ChG2", 42.30, 9.20, z3_0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_bookshelf(coll, "Int_Fac_Shelf", 38.20, 38.68, 5.50, 11.20, z3_0, z3_0 + 2.45, face_dir=+1)
    for lv in (6.8, 10.2):
        make_cyl(coll, f"Int_Fac_CeilR_{lv:.1f}", 43.4, lv, z3_1 - 0.05, z3_1 - GAP, 0.28, mat=MATS["old_gold"])
        make_cyl(coll, f"Int_Fac_CeilL_{lv:.1f}", 43.4, lv, z3_1 - 0.08, z3_1 - 0.052, 0.24, mat=MATS["lamp_opal"])

    # L2 & L4 Collaborative Study Lounges & Breakout Tables (populates L2/L4 floor plans richly!)
    for idx, (bu, bv) in enumerate(((-9.5, -13.5), (5.5, -8.5), (-6.0, 15.2), (10.0, 15.2))):
        make_box(coll, f"Int_L2_BreakTbl{idx}", bu - 1.6, bu + 1.6, bv - 0.65, bv + 0.65, z2_0 + 0.72, z2_0 + 0.77, MATS["oak"])
        make_box(coll, f"Int_L2_BreakPedA{idx}", bu - 1.1, bu - 0.9, bv - 0.40, bv + 0.40, z2_0, z2_0 + 0.715, MATS["walnut"])
        make_box(coll, f"Int_L2_BreakPedB{idx}", bu + 0.9, bu + 1.1, bv - 0.40, bv + 0.40, z2_0, z2_0 + 0.715, MATS["walnut"])
        for cu in (bu - 0.85, bu + 0.85):
            build_exec_chair(coll, f"Int_L2_BChN{idx}_{cu:.1f}", cu, bv + 1.05, z2_0, face_u=0, face_v=-1, mat=MATS["fabric_sage"])
            build_exec_chair(coll, f"Int_L2_BChS{idx}_{cu:.1f}", cu, bv - 1.05, z2_0, face_u=0, face_v=+1, mat=MATS["fabric_sage"])

    # --- LEVEL 4: DEAN'S EXECUTIVE BOARDROOM (NW Glass Tower u in [-28.8, -19.6], v in [3.6, 11.4]) & SKYWALK GALLERY ---
    z4_0, z4_1 = Z_L4, Z_L4_CEIL - GAP
    make_box(coll, "Int_Board_Rug", -28.00, -20.40, 4.40, 10.60, z4_0, z4_0 + 0.018, MATS["carpet_gold"])
    # 12-Seat Executive Walnut Boardroom Table w/ Old Gold inlay + 10 Black Leather Executive Chairs
    make_box(coll, "Int_Board_TblTop", -26.80, -21.80, 6.40, 8.60, z4_0 + 0.74, z4_0 + 0.82, MATS["walnut"])
    make_box(coll, "Int_Board_TblInlay", -26.40, -22.20, 7.35, 7.65, z4_0 + 0.822, z4_0 + 0.830, MATS["old_gold"])
    for bu in (-25.8, -22.8):
        make_box(coll, f"Int_Board_TblPed_{bu:.1f}", bu - 0.18, bu + 0.18, 6.90, 8.10, z4_0 + 0.022, z4_0 + 0.735, MATS["walnut"])
    for idx, cu in enumerate((-26.0, -24.8, -23.6, -22.4)):
        build_exec_chair(coll, f"Int_Board_ChN{idx}", cu, 9.10, z4_0 + 0.022, face_u=0, face_v=-1)
        build_exec_chair(coll, f"Int_Board_ChS{idx}", cu, 5.90, z4_0 + 0.022, face_u=0, face_v=+1)
    build_exec_chair(coll, "Int_Board_ChHead", -27.40, 7.50, z4_0 + 0.022, face_u=+1, face_v=0)
    # South divider wall between Boardroom & 4F Skywalk Gallery carrying RIGHT-WAY-ROUND 4K Daniels Strategic Display!
    make_box(coll, "Int_Board_WallS", -28.90, -20.20, 3.40, 3.58, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_Board_ScrFrm", -26.40, -22.20, 3.59, 3.68, z4_0 + 1.25, z4_0 + 3.55, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Board_ScrFace",
        (-22.28, 3.685, z4_0 + 1.32), (-26.32, 3.685, z4_0 + 1.32),
        (-26.32, 3.685, z4_0 + 3.48), (-22.28, 3.685, z4_0 + 3.48),
        MATS["tex_boardroom"],
    )
    # 4F Pedestrian Skywalk Gallery: Painted Vestibule Drywall + Interior Glass Handrails + RIGHT-WAY-ROUND Sign!
    make_box(coll, "Int_Skywalk_DrywallS", -28.92, -20.20, -3.28, -3.23, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_Skywalk_DrywallW", -28.97, -28.92, -0.22, 3.38, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_Skywalk_Runner", -47.90, -21.00, -2.85, -0.95, 15.655, 15.675, MATS["carpet_charcoal"])
    # Sleek interior stainless handrails & linear ceiling LED strips inside glass skywalk
    make_box(coll, "Int_Skywalk_RailN", -47.90, -29.50, -0.44, -0.39, 16.65, 16.70, MATS["steel"])
    make_box(coll, "Int_Skywalk_RailS", -47.90, -29.50, -3.41, -3.36, 16.65, 16.70, MATS["steel"])
    for su in (-44.0, -38.5, -33.0):
        make_box(coll, f"Int_Skywalk_LedL_{su:.1f}", su - 1.4, su + 1.4, -2.05, -1.75, 19.99, 20.03, MATS["lamp_opal"])
    make_box(coll, "Int_Skywalk_SignBox", -29.30, -29.10, -3.10, -0.70, 19.05, 19.85, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Skywalk_SignFace",
        (-29.09, -3.02, 19.12), (-29.09, -0.78, 19.12),
        (-29.09, -0.78, 19.78), (-29.09, -3.02, 19.78),
        MATS["tex_skywalk"],
    )
    # L4 Executive & Faculty Lounge Pods across North & East wings (populates L4 plan!)
    for idx, (bu, bv) in enumerate(((-6.0, 15.2), (10.0, 15.2), (26.0, 15.2), (24.0, 4.5), (-9.5, -13.5))):
        make_box(coll, f"Int_L4_ExecTbl{idx}", bu - 1.5, bu + 1.5, bv - 0.65, bv + 0.65, z4_0 + 0.72, z4_0 + 0.77, MATS["walnut"])
        make_box(coll, f"Int_L4_ExecPedA{idx}", bu - 1.1, bu - 0.9, bv - 0.40, bv + 0.40, z4_0, z4_0 + 0.715, MATS["oak"])
        make_box(coll, f"Int_L4_ExecPedB{idx}", bu + 0.9, bu + 1.1, bv - 0.40, bv + 0.40, z4_0, z4_0 + 0.715, MATS["oak"])
        for cu in (bu - 0.85, bu + 0.85):
            build_exec_chair(coll, f"Int_L4_EChN{idx}_{cu:.1f}", cu, bv + 1.05, z4_0, face_u=0, face_v=-1, mat=MATS["fabric_gold"])
            build_exec_chair(coll, f"Int_L4_EChS{idx}_{cu:.1f}", cu, bv - 1.05, z4_0, face_u=0, face_v=+1, mat=MATS["fabric_gold"])
    # Framed Purdue Bell Tower Gallery Art on L4 Atrium North Corridor
    make_box(coll, "Int_L4_ArtFrm", -11.50, -8.50, 19.86, 19.95, z4_0 + 1.25, z4_0 + 3.25, MATS["walnut"])
    make_textured_panel(
        coll, "Int_L4_ArtFace",
        (-8.58, 19.855, z4_0 + 1.32), (-11.42, 19.855, z4_0 + 1.32),
        (-11.42, 19.855, z4_0 + 3.18), (-8.58, 19.855, z4_0 + 3.18),
        MATS["tex_art_bell"],
    )


def _add_interior_lighting(coll):
    """Balanced warm & crisp invisible native Cycles AREA lights across all 4 levels (0 bad lights!)."""
    # 4-Story Barrel-Vaulted Central Atrium
    for i, lu in enumerate((-13.0, -3.0, 7.0)):
        add_area_light(coll, f"Light_Atrium_High{i}", lu, 4.0, 23.80, 6.0, 8.0, 2200.0, (1.0, 0.96, 0.90))
    add_area_light(coll, "Light_Atrium_Low", -3.0, 4.0, 5.00, 12.0, 7.0, 750.0, (1.0, 0.95, 0.86))
    # Level 1 Rooms (State St. Commons/Café, Room 1086 Auditorium, Career Center, 1F Restroom)
    add_area_light(coll, "Light_Cafe_W", -7.5, 16.0, 4.95, 8.0, 4.0, 480.0, (1.0, 0.95, 0.86))
    add_area_light(coll, "Light_Cafe_E", 5.5, 16.0, 4.95, 8.0, 4.0, 480.0, (1.0, 0.95, 0.86))
    add_area_light(coll, "Light_1086_W", 18.0, 2.7, 4.95, 6.0, 7.0, 680.0, (1.0, 0.95, 0.88))
    add_area_light(coll, "Light_1086_E", 25.0, 2.7, 4.95, 5.0, 7.0, 680.0, (1.0, 0.95, 0.88))
    add_area_light(coll, "Light_Career", -7.8, -12.5, 4.95, 5.5, 8.0, 520.0, (1.0, 0.96, 0.88))
    add_area_light(coll, "Light_Rest1", 33.6, 8.3, 4.95, 2.6, 2.6, 260.0, (0.98, 0.99, 1.0))
    # Level 2 (Finance & Trading Lab + 2F Restroom)
    add_area_light(coll, "Light_Trading", 21.0, 6.8, 9.95, 7.5, 5.5, 620.0, (0.97, 0.98, 1.0))
    add_area_light(coll, "Light_Rest2", 33.6, 8.3, 9.95, 2.6, 2.6, 260.0, (0.98, 0.99, 1.0))
    # Level 3 (Graduate MBA Seminar + Faculty Suite)
    add_area_light(coll, "Light_Seminar", 9.8, 16.0, 14.95, 7.0, 4.5, 480.0, (1.0, 0.96, 0.90))
    add_area_light(coll, "Light_Faculty", 43.2, 8.4, 14.95, 5.5, 5.5, 420.0, (1.0, 0.96, 0.88))
    # Level 4 (Dean's Boardroom + 4F Skywalk Gallery)
    add_area_light(coll, "Light_Boardroom", -24.2, 7.5, 19.95, 5.5, 4.5, 520.0, (1.0, 0.96, 0.88))
    add_area_light(coll, "Light_Skywalk", -38.5, -1.9, 19.85, 12.0, 2.2, 380.0, (0.98, 0.99, 1.0))


def build_interior(coll):
    _build_slabs_and_atrium_structure(coll)
    _build_level1_rooms(coll)
    _build_upper_levels(coll)
    _add_interior_lighting(coll)
