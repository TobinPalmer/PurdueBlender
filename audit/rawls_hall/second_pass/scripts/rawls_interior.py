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
    build_glass_balustrade_u, build_glass_balustrade_v, build_lectern,
    build_potted_plant, build_room1086_auditorium, build_tiled_ada_restroom,
    build_trading_lab,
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
        # Glass & Oak Atrium Mezzanine Balustrades guarding all 4 open edges w/ full-height grounded steel columns & takeoff/arrival decks!
        build_glass_balustrade_u(coll, f"Int_AtriumRail_{fl}_N", -19.45, 12.45, 9.68, z_flr)
        if fl == "L2":
            # L2 West arrival landing (from L1->L2) & East takeoff landing (to L2->L3, cleanly clear of AtriumCol_2.0!)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L2_S1", -19.45, -10.82, -2.50, z_flr)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L2_S2", -9.02, 2.38, -2.50, z_flr)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L2_S3", 3.62, 12.45, -2.50, z_flr)
            make_box(coll, "Int_AtriumStair_L2Landing", -10.80, -9.04, -2.41, -0.06, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
            make_cyl(coll, "Int_StairCol_L2W", -10.68, -0.14, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            make_cyl(coll, "Int_StairCol_L2E", -9.14, -0.14, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            build_glass_balustrade_u(coll, "Int_StairGuard_L2N", -10.76, -9.28, -0.28, z_flr)
            build_glass_balustrade_v(coll, "Int_StairGuard_L2E", -9.26, -2.38, -0.34, z_flr)
            # East takeoff landing deck for L2->L3 stair (u=2.40..3.60, grounded to L1, clear of AtriumCol_2.0!)
            make_box(coll, "Int_StairTakeoff_L2", 2.40, 3.60, -2.41, -0.06, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
            make_cyl(coll, "Int_StairTakeCol_L2W", 2.52, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            make_cyl(coll, "Int_StairTakeCol_L2E", 3.48, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            build_glass_balustrade_u(coll, "Int_StairTakeGuard_L2N", 2.44, 3.56, -0.12, z_flr)
            build_glass_balustrade_v(coll, "Int_StairTakeGuard_L2W", 2.46, -2.38, -0.18, z_flr)
        elif fl == "L3":
            # L3 West takeoff landing (to L3->L4, clear of AtriumCol_-19.2!) & East arrival landing (clear of AtriumCol_12.2!)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L3_S0", -19.45, -18.82, -2.50, z_flr)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L3_S1", -17.38, 10.20, -2.50, z_flr)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L3_S2", 11.82, 12.45, -2.50, z_flr)
            make_box(coll, "Int_AtriumStair_L3Landing", 10.22, 11.80, -2.41, -0.06, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
            make_cyl(coll, "Int_StairCol_L3W", 10.34, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            make_cyl(coll, "Int_StairCol_L3E", 11.68, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            build_glass_balustrade_u(coll, "Int_StairGuard_L3N", 10.26, 11.76, -0.12, z_flr)
            build_glass_balustrade_v(coll, "Int_StairGuard_L3E", 11.74, -2.38, -0.18, z_flr)
            # West takeoff landing deck for L3->L4 stair (u=-18.80..-17.40, grounded straight down to L1!)
            make_box(coll, "Int_StairTakeoff_L3", -18.80, -17.40, -2.41, -0.06, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
            make_cyl(coll, "Int_StairTakeCol_L3W", -18.68, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            make_cyl(coll, "Int_StairTakeCol_L3E", -17.96, -0.18, Z_L1 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            build_glass_balustrade_u(coll, "Int_StairTakeGuard_L3N", -18.76, -17.44, -0.12, z_flr)
            build_glass_balustrade_v(coll, "Int_StairTakeGuard_L3W", -18.74, -2.38, -0.18, z_flr)
        elif fl == "L4":
            # L4 West arrival landing (from L3->L4) w/ steel columns grounded cleanly onto L2 landing deck rim (clear of L2 guard!)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L4_S1", -19.45, -10.82, -2.50, z_flr)
            build_glass_balustrade_u(coll, "Int_AtriumRail_L4_S2", -9.02, 12.45, -2.50, z_flr)
            make_box(coll, "Int_AtriumStair_L4Landing", -10.80, -9.04, -2.41, -0.06, zc_below + 0.03, z_flr, MATS["terrazzo"], 0.4)
            make_cyl(coll, "Int_StairCol_L4W", -10.68, -0.14, Z_L2 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            make_cyl(coll, "Int_StairCol_L4E", -9.14, -0.14, Z_L2 + GAP, zc_below + 0.025, 0.065, mat=MATS["steel"])
            build_glass_balustrade_u(coll, "Int_StairGuard_L4N", -10.76, -9.08, -0.12, z_flr)
            build_glass_balustrade_v(coll, "Int_StairGuard_L4E", -9.10, -2.38, -0.18, z_flr)
        build_glass_balustrade_v(coll, f"Int_AtriumRail_{fl}_W", -19.66, -2.40, 9.58, z_flr)
        build_glass_balustrade_v(coll, f"Int_AtriumRail_{fl}_E", 12.68, -2.40, 9.58, z_flr)

    # Painted cream drywall + walnut baseboards lining Atrium South interior walls across L1–L4 (ZERO raw exterior brick indoors!)
    for fl, z0f, z1f in (("L1", Z_L1, Z_L1_CEIL - GAP), ("L2", Z_L2, Z_L2_CEIL - GAP), ("L3", Z_L3, Z_L3_CEIL - GAP), ("L4", Z_L4, Z_L4_CEIL - GAP)):
        # Line South wall of West Pylon (-28.94..-18.54) on L1–L3 (L4 covered full-height by Int_Skywalk_DrywallS!)
        if fl != "L4":
            make_box(coll, f"Int_AtriumSDryW_{fl}", -28.90, -18.56, -3.28, -3.24, z0f, z1f, MATS["wall_cream"])
            make_box(coll, f"Int_AtriumSBaseW_{fl}", -28.90, -18.56, -3.236, -3.215, z0f, z0f + 0.12, MATS["walnut"])
        if fl != "L1":
            # Line SW wing East interior face & SE return inside upper corridors
            make_box(coll, f"Int_AtriumSWDryE_{fl}", -3.55, -3.50, -23.72, -12.96, z0f, z1f, MATS["wall_cream"])
            make_box(coll, f"Int_AtriumSWBaseE_{fl}", -3.575, -3.554, -23.72, -12.96, z0f, z0f + 0.12, MATS["walnut"])
            # Clean cream corridor backdrop along South side of upper atrium walkways (hides deep raw brick in int_01/02!)
            make_box(coll, f"Int_AtriumCorWallS1_{fl}", -16.00, -11.50, -5.80, -5.66, z0f, z1f, MATS["wall_cream"])
            make_box(coll, f"Int_AtriumCorWallS2_{fl}", -8.50, 12.40, -5.80, -5.66, z0f, z1f, MATS["wall_cream"])
            make_box(coll, f"Int_AtriumCorBaseS_{fl}", -8.50, 12.40, -5.656, -5.635, z0f, z0f + 0.12, MATS["walnut"])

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

    # Continuous 4-Story Atrium Grand Staircases (L1->L2 West, L2->L3 East, L3->L4 West -> complete L1-L4 circulation!)
    build_atrium_stair(coll, "Int_AtriumGrandStair_L1L2", -17.80, -10.82, -2.25, -0.10, Z_L1, Z_L2, n_steps=18)
    build_atrium_stair(coll, "Int_AtriumGrandStair_L2L3", 3.62, 10.20, -2.25, -0.10, Z_L2, Z_L3, n_steps=18)
    build_atrium_stair(coll, "Int_AtriumGrandStair_L3L4", -17.38, -10.82, -2.25, -0.10, Z_L3, Z_L4, n_steps=18)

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
    # Commercial 2-group brushed-stainless espresso machine w/ portafilter heads, ceramic cup stack, POS, stocked bakery & condiment bar!
    make_box(coll, "Int_Cafe_Espresso", 9.72, 10.30, 16.60, 17.65, z0 + 1.085, z0 + 1.56, MATS["steel"])
    make_box(coll, "Int_Cafe_EspressoTop", 9.76, 10.26, 16.66, 17.59, z0 + 1.565, z0 + 1.62, MATS["black_metal"])
    for c_i, cv in enumerate((16.82, 17.04, 17.26, 17.46)):
        make_cyl(coll, f"Int_Cafe_Cup{c_i}", 10.02, cv, z0 + 1.624, z0 + 1.72, 0.042, 0.052, 14, MATS["porcelain"])
    for gv in (16.90, 17.35):
        make_cyl(coll, f"Int_Cafe_GroupHead_{gv:.2f}", 9.66, gv, z0 + 1.30, z0 + 1.42, 0.048, mat=MATS["black_metal"])
        make_cyl(coll, f"Int_Cafe_Steam_{gv:.2f}", 9.68, gv + 0.14, z0 + 1.24, z0 + 1.42, 0.010, mat=MATS["chrome"])
    make_box(coll, "Int_Cafe_POSBase", 9.78, 10.18, 15.95, 16.38, z0 + 1.085, z0 + 1.38, MATS["black_metal"])
    make_box(coll, "Int_Cafe_PastryBase", 9.66, 10.36, 14.10, 15.70, z0 + 1.085, z0 + 1.18, MATS["oak"])
    make_box(coll, "Int_Cafe_PastryShelf", 9.72, 10.30, 14.18, 15.62, z0 + 1.34, z0 + 1.36, MATS["steel"])
    make_box(coll, "Int_Cafe_PastryGlass", 9.68, 10.34, 14.12, 15.68, z0 + 1.185, z0 + 1.60, MATS["seafoam_transom"])
    for p_i in range(4):
        make_cyl(coll, f"Int_Cafe_PastryL_{p_i}", 10.00, 14.36 + p_i * 0.34, z0 + 1.19, z0 + 1.29, 0.11, mat=MATS["fabric_gold"])
        make_cyl(coll, f"Int_Cafe_PastryU_{p_i}", 10.00, 14.36 + p_i * 0.34, z0 + 1.365, z0 + 1.46, 0.09, mat=MATS["oak"])
    # Condiment & napkin caddy on south counter end + walnut baseboard on Café back wall + branching indoor potted plant!
    make_box(coll, "Int_Cafe_Condiment", 9.76, 10.22, 13.48, 13.94, z0 + 1.085, z0 + 1.28, MATS["walnut"])
    make_box(coll, "Int_Cafe_BackBase", 12.07, 12.096, 11.60, 19.95, z0, z0 + 0.12, MATS["walnut"])
    build_potted_plant(coll, "Int_Cafe_Plant", 11.55, 19.15, z0, height=1.55, seed=101)
    # Extra sunlit commons café bistro tables in foreground so Commons feels lively & social!
    for b_i, (bu, bv) in enumerate(((4.2, 13.8), (6.8, 15.2))):
        make_cyl(coll, f"Int_Cafe_BistroTop{b_i}", bu, bv, z0 + 0.72, z0 + 0.76, 0.56, mat=MATS["oak"])
        make_cyl(coll, f"Int_Cafe_BistroLeg{b_i}", bu, bv, z0, z0 + 0.715, 0.045, mat=MATS["black_metal"])
        build_exec_chair(coll, f"Int_Cafe_BChA{b_i}", bu - 0.85, bv, z0, face_u=+1, face_v=0, mat=MATS["fabric_sage"])
        build_exec_chair(coll, f"Int_Cafe_BChB{b_i}", bu + 0.85, bv, z0, face_u=-1, face_v=0, mat=MATS["fabric_sage"])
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

    # 3. CAREER & ADVISING CENTER (SW Wing: u in [-12.1, -3.6], v in [-23.7, -5.0] w/ punched sunlit windows, drywall, lounge & plant!)
    make_box(coll, "Int_Career_WallN1", -12.15, -8.80, -4.95, -4.78, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_WallN2", -6.80, -3.55, -4.95, -4.78, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_WallNH", -8.79, -6.81, -4.95, -4.78, z0 + 2.55, z1, MATS["wall_cream"])
    # Painted cream interior drywall lining West (punched cleanly around the 2 new SW Loggia storefront windows!), East & South + baseboards!
    for p_i, (pv0, pv1) in enumerate(((-23.72, -21.52), (-15.98, -14.02), (-7.48, -4.98))):
        make_box(coll, f"Int_Career_DryWP{p_i}", -12.23, -12.18, pv0, pv1, z0, z1, MATS["wall_cream"])
    for b_i, (bv0, bv1) in enumerate(((-21.50, -16.00), (-14.00, -7.50))):
        make_box(coll, f"Int_Career_DryWB{b_i}", -12.23, -12.18, bv0, bv1, z0, 0.80, MATS["wall_cream"])
        make_box(coll, f"Int_Career_DryWT{b_i}", -12.23, -12.18, bv0, bv1, 4.24, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_DrywallE", -3.56, -3.51, -23.72, -4.98, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_DrywallS", -12.16, -3.58, -23.77, -23.72, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Career_BaseW", -12.176, -12.155, -23.70, -4.98, z0, z0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Career_BaseE", -3.585, -3.564, -23.70, -4.98, z0, z0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Career_BaseS", -12.15, -3.59, -23.716, -23.695, z0, z0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Career_Rug", -11.40, -4.40, -21.50, -7.20, z0, z0 + 0.018, MATS["carpet_charcoal"])
    # Career Center Welcome Reception Desk w/ Glowing Monitor UI + Reception Chair + Visitor Lounge + Plant + Wall Art!
    make_box(coll, "Int_Career_DeskBody", -9.60, -6.00, -15.60, -14.70, z0 + 0.022, z0 + 1.02, MATS["walnut"])
    make_box(coll, "Int_Career_DeskTop", -9.68, -5.92, -15.68, -14.62, z0 + 1.025, z0 + 1.08, MATS["granite_cnt"])
    make_box(coll, "Int_Career_Mon", -8.25, -7.35, -15.20, -15.12, z0 + 1.18, z0 + 1.62, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Career_MonUI",
        (-7.39, -15.115, z0 + 1.21), (-8.21, -15.115, z0 + 1.21),
        (-8.21, -15.115, z0 + 1.59), (-7.39, -15.115, z0 + 1.59),
        MATS["tex_laptop"],
    )
    make_cyl(coll, "Int_Career_MonStd", -7.80, -15.16, z0 + 1.085, z0 + 1.175, 0.028, mat=MATS["steel"])
    build_exec_chair(coll, "Int_Career_RecCh", -7.80, -16.15, z0 + 0.022, face_u=0, face_v=+1)
    build_potted_plant(coll, "Int_Career_Plant", -5.20, -15.20, z0 + 0.022, height=1.55, seed=205)
    # Visitor Waiting Lounge Chairs & Oak Coffee Table + Framed Campus Art on East Wall
    make_box(coll, "Int_Career_CoffeeTop", -10.80, -9.40, -11.80, -10.90, z0 + 0.44, z0 + 0.49, MATS["oak"])
    for cu in (-10.68, -9.52):
        for cv in (-11.68, -11.02):
            make_cyl(coll, f"Int_Career_CLeg_{cu:.1f}_{cv:.1f}", cu, cv, z0 + 0.022, z0 + 0.435, 0.022, mat=MATS["black_metal"])
    build_exec_chair(coll, "Int_Career_Vis1", -11.15, -10.15, z0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_exec_chair(coll, "Int_Career_Vis2", -11.15, -12.45, z0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_bookshelf(coll, "Int_Career_ShelfE", -4.15, -3.62, -19.50, -15.20, z0, z0 + 2.35, face_dir=-1)
    make_box(coll, "Int_Career_ArtFrm", -3.64, -3.57, -12.80, -10.20, z0 + 1.40, z0 + 3.05, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Career_ArtFace",
        (-3.645, -10.28, z0 + 1.47), (-3.645, -12.72, z0 + 1.47),
        (-3.645, -12.72, z0 + 2.98), (-3.645, -10.28, z0 + 2.98),
        MATS["tex_art_dawn"],
    )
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

    # L1 NE Room 1011 Case-Study Classroom + L1 SE Team Breakout Rooms (fully partitioned & furnished in cut_01!)
    make_box(coll, "Int_L1_1011_WallS1", 12.32, 18.20, 11.46, 11.62, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_L1_1011_WallS2", 20.20, 33.40, 11.46, 11.62, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_L1_1011_WallE", 33.24, 33.40, 11.64, 19.90, z0, z1, MATS["wall_cream"])
    for r_i, rv in enumerate((13.6, 15.8, 18.0)):
        make_box(coll, f"Int_L1_1011_Desk{r_i}", 16.5, 27.5, rv - 0.35, rv + 0.35, z0 + 0.72, z0 + 0.76, MATS["oak"])
        for du in (18.2, 22.0, 25.8):
            build_exec_chair(coll, f"Int_L1_1011_Ch{r_i}_{du:.0f}", du, rv - 0.72, z0, face_u=0, face_v=+1, mat=MATS["fabric_navy"])
    build_lectern(coll, "Int_L1_1011_Lect", 30.8, 15.8, z0, face_u=-1)
    # L1 SE Partitioned Team Breakout Suites (u in [1.0, 22.0], v in [-12.5, -3.5])
    make_box(coll, "Int_L1_SE_WallN1", 0.5, 7.2, -3.60, -3.44, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_L1_SE_WallN2", 9.0, 21.5, -3.60, -3.44, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_L1_SE_Div", 10.6, 10.76, -12.0, -3.62, z0, z1, MATS["wall_cream"])
    for idx, (bu, bv) in enumerate(((4.5, -8.5), (15.8, -7.2))):
        make_box(coll, f"Int_L1_BreakTbl{idx}", bu - 2.0, bu + 2.0, bv - 0.70, bv + 0.70, z0 + 0.72, z0 + 0.77, MATS["oak"])
        make_box(coll, f"Int_L1_BreakPedA{idx}", bu - 1.3, bu - 1.1, bv - 0.40, bv + 0.40, z0, z0 + 0.715, MATS["walnut"])
        make_box(coll, f"Int_L1_BreakPedB{idx}", bu + 1.1, bu + 1.3, bv - 0.40, bv + 0.40, z0, z0 + 0.715, MATS["walnut"])
        for cu in (bu - 1.1, bu, bu + 1.1):
            build_exec_chair(coll, f"Int_L1_BChN{idx}_{cu:.1f}", cu, bv + 1.10, z0, face_u=0, face_v=-1, mat=MATS["fabric_navy"])
            build_exec_chair(coll, f"Int_L1_BChS{idx}_{cu:.1f}", cu, bv - 1.10, z0, face_u=0, face_v=+1, mat=MATS["fabric_navy"])

    # 4. LEVEL 1 TIGHT 4-WALL SUBWAY-TILED TWIN-BASIN ADA RESTROOM (East Wing: u in [31.5, 35.6], v in [6.2, 10.2])
    make_box(coll, "Int_Rest1_WallW", 31.34, 31.50, 6.20, 10.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallE", 35.60, 35.76, 6.20, 10.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallN", 31.52, 35.58, 10.20, 10.36, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallS1", 31.52, 31.88, 6.04, 6.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallS2", 32.95, 35.58, 6.04, 6.20, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_Rest1_WallSH", 31.89, 32.94, 6.04, 6.20, z0 + 2.35, z1, MATS["wall_cream"])
    build_tiled_ada_restroom(coll, "Int_Restroom_L1", 31.50, 35.60, 6.20, 10.20, z0, z1, variant=1)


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
    # Stacked Level 2 Tight 4-Wall Tiled Twin-Basin ADA Restroom (u in [31.5, 35.6], v in [6.2, 10.2])
    make_box(coll, "Int_Rest2_WallW", 31.34, 31.50, 6.20, 10.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallE", 35.60, 35.76, 6.20, 10.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallN", 31.52, 35.58, 10.20, 10.36, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallS1", 31.52, 31.88, 6.04, 6.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallS2", 32.95, 35.58, 6.04, 6.20, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_Rest2_WallSH", 31.89, 32.94, 6.04, 6.20, z2_0 + 2.35, z2_1, MATS["wall_cream"])
    build_tiled_ada_restroom(coll, "Int_Restroom_L2", 31.50, 35.60, 6.20, 10.20, z2_0, z2_1, variant=2)

    # --- LEVEL 3: GRADUATE MBA SEMINAR SUITE (North Wing: u in [4.0, 15.5], v in [12.0, 19.8]) & L3 MEZZANINE LOUNGE ---
    z3_0, z3_1 = Z_L3, Z_L3_CEIL - GAP
    # L3 Atrium North Mezzanine Lounge (visible on left of int_02! Furnishes sterile corridor w/ seating, art, plants & baseboards!)
    for idx, bu in enumerate((-13.5, -5.5)):
        make_box(coll, f"Int_L3Mezz_Rug{idx}", bu - 2.4, bu + 2.4, 12.2, 16.8, z3_0, z3_0 + 0.016, MATS["carpet_charcoal"])
        make_box(coll, f"Int_L3Mezz_Bench{idx}", bu - 1.4, bu + 1.4, 15.2, 16.0, z3_0 + 0.02, z3_0 + 0.46, MATS["fabric_gold"], bevel=0.015)
        make_box(coll, f"Int_L3Mezz_Back{idx}", bu - 1.4, bu + 1.4, 15.85, 16.05, z3_0 + 0.465, z3_0 + 0.96, MATS["fabric_gold"], bevel=0.015)
        make_box(coll, f"Int_L3Mezz_Tbl{idx}", bu - 1.0, bu + 1.0, 13.6, 14.5, z3_0 + 0.44, z3_0 + 0.49, MATS["oak"])
        for lu in (bu - 0.85, bu + 0.85):
            make_cyl(coll, f"Int_L3Mezz_TLeg{idx}_{lu:.1f}", lu, 14.05, z3_0 + 0.02, z3_0 + 0.435, 0.024, mat=MATS["black_metal"])
        build_exec_chair(coll, f"Int_L3Mezz_Ch{idx}", bu, 12.8, z3_0 + 0.02, face_u=0, face_v=+1, mat=MATS["fabric_navy"])
    build_potted_plant(coll, "Int_L3Mezz_Plant1", -16.8, 12.2, z3_0, height=1.50, seed=301)
    build_potted_plant(coll, "Int_L3Mezz_Plant2", 2.8, 12.4, z3_0, height=1.50, seed=302)
    # Framed Campus Art on L3 Seminar West Wall facing West into the North Mezzanine (visible in int_02!)
    make_box(coll, "Int_L3Mezz_ArtFrm", 3.76, 3.83, 14.40, 17.40, z3_0 + 1.35, z3_0 + 3.15, MATS["walnut"])
    make_textured_panel(
        coll, "Int_L3Mezz_ArtFace",
        (3.755, 17.32, z3_0 + 1.42), (3.755, 14.48, z3_0 + 1.42),
        (3.755, 14.48, z3_0 + 3.08), (3.755, 17.32, z3_0 + 3.08),
        MATS["tex_art_state"],
    )
    make_box(coll, "Int_L3Mezz_BaseW", 3.81, 3.835, 12.00, 19.90, z3_0, z3_0 + 0.12, MATS["walnut"])

    make_box(coll, "Int_Sem_WallW", 3.84, 4.00, 12.00, 19.92, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallE", 15.50, 15.66, 12.00, 19.92, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallS1", 4.02, 7.20, 11.84, 12.00, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallS2", 9.00, 15.48, 11.84, 12.00, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_WallSH", 7.21, 8.99, 11.84, 12.00, z3_0 + 2.45, z3_1, MATS["wall_cream"])
    # Painted cream drywall liner on North State St. wall inside MBA Seminar (punched cleanly around paired windows -> ZERO ashlar limestone indoors!)
    for p_i, (pu0, pu1) in enumerate(((4.02, 7.93), (9.77, 10.83), (12.67, 15.48))):
        make_box(coll, f"Int_Sem_DryNP{p_i}", pu0, pu1, 19.91, 19.95, z3_0, z3_1, MATS["wall_cream"])
    for b_i, (bu0, bu1) in enumerate(((7.95, 9.75), (10.85, 12.65))):
        make_box(coll, f"Int_Sem_DryNB{b_i}", bu0, bu1, 19.91, 19.95, z3_0, 11.20, MATS["wall_cream"])
        make_box(coll, f"Int_Sem_DryNT{b_i}", bu0, bu1, 19.91, 19.95, 14.40, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Sem_BaseN", 4.02, 15.48, 19.885, 19.906, z3_0, z3_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Sem_BaseE", 15.475, 15.496, 12.02, 19.88, z3_0, z3_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Sem_BaseS", 9.02, 15.48, 12.004, 12.025, z3_0, z3_0 + 0.12, MATS["walnut"])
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

    # L3 Faculty Office Suite (East Sheetz St. Wing: u in [38.0, 47.9], v in [3.8, 13.0] w/ punched drywall, seamless ceiling & bookcase!)
    # Warm-cream interior drywall lining South wall (punched cleanly around EastS L3 window u in [44.2, 47.0]!) & East piers (matching Wide|Narrow|Wide!)
    make_box(coll, "Int_Fac_DrySP0", 38.00, 44.18, 3.60, 3.65, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Fac_DrySP1", 47.02, 47.92, 3.60, 3.65, z3_0, z3_1, MATS["wall_cream"])
    make_box(coll, "Int_Fac_DrySB", 44.20, 47.00, 3.60, 3.65, z3_0, 11.20, MATS["wall_cream"])
    make_box(coll, "Int_Fac_DryST", 44.20, 47.00, 3.60, 3.65, 14.40, z3_1, MATS["wall_cream"])
    for p_i, (pv0, pv1) in enumerate(((3.66, 3.98), (6.82, 7.78), (9.12, 10.08), (12.82, 13.36))):
        make_box(coll, f"Int_Fac_DrywallEP{p_i}", 47.94, 47.99, pv0, pv1, z3_0, z3_1, MATS["wall_cream"])
    for b_i, (bv0, bv1) in enumerate(((4.00, 6.80), (7.80, 9.10), (10.10, 12.80))):
        make_box(coll, f"Int_Fac_DrywallEB{b_i}", 47.94, 47.99, bv0, bv1, z3_0, 11.20, MATS["wall_cream"])
        make_box(coll, f"Int_Fac_DrywallET{b_i}", 47.94, 47.99, bv0, bv1, 14.40, z3_1, MATS["wall_cream"])
    # Continuous walnut baseboards + seamless ceiling acoustic panel hiding u=40.70 slab joint in int_08!
    make_box(coll, "Int_Fac_BaseS", 38.02, 47.90, 3.654, 3.675, z3_0, z3_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Fac_BaseE", 47.915, 47.936, 3.68, 13.34, z3_0, z3_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Fac_SeamCeil", 38.20, 47.90, 3.68, 13.34, z3_1 - 0.018, z3_1 - 0.004, MATS["ceil_white"])
    make_box(coll, "Int_Fac_Rug", 38.60, 47.20, 4.40, 12.20, z3_0, z3_0 + 0.018, MATS["carpet_charcoal"])
    make_box(coll, "Int_Fac_DeskTop", 43.20, 44.30, 7.20, 9.80, z3_0 + 0.74, z3_0 + 0.80, MATS["walnut"])
    make_box(coll, "Int_Fac_DeskPedA", 43.30, 44.20, 7.28, 7.90, z3_0 + 0.022, z3_0 + 0.735, MATS["oak"])
    make_box(coll, "Int_Fac_DeskPedB", 43.30, 44.20, 9.10, 9.72, z3_0 + 0.022, z3_0 + 0.735, MATS["oak"])
    for pz in (z3_0 + 0.24, z3_0 + 0.44, z3_0 + 0.62):
        make_box(coll, f"Int_Fac_PullA_{pz:.2f}", 44.205, 44.23, 7.50, 7.68, pz, pz + 0.018, MATS["chrome"])
        make_box(coll, f"Int_Fac_PullB_{pz:.2f}", 44.205, 44.23, 9.32, 9.50, pz, pz + 0.018, MATS["chrome"])
    # Faculty Workstation Monitor w/ Glowing UI + Keyboard + Stacked Books + Brass Lamp + Framed Art (clear of South window!)
    make_box(coll, "Int_Fac_MonBody", 43.62, 43.68, 8.10, 8.90, z3_0 + 0.92, z3_0 + 1.38, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Fac_MonUI",
        (43.685, 8.14, z3_0 + 0.95), (43.685, 8.86, z3_0 + 0.95),
        (43.685, 8.86, z3_0 + 1.35), (43.685, 8.14, z3_0 + 1.35),
        MATS["tex_laptop"],
    )
    make_cyl(coll, "Int_Fac_MonStd", 43.65, 8.50, z3_0 + 0.805, z3_0 + 0.915, 0.025, mat=MATS["steel"])
    make_box(coll, "Int_Fac_KB", 43.88, 44.06, 8.22, 8.78, z3_0 + 0.804, z3_0 + 0.822, MATS["black_metal"])
    make_box(coll, "Int_Fac_Book1", 43.40, 43.68, 7.36, 7.68, z3_0 + 0.804, z3_0 + 0.844, MATS["book_red"])
    make_box(coll, "Int_Fac_Book2", 43.42, 43.66, 7.38, 7.66, z3_0 + 0.848, z3_0 + 0.884, MATS["book_blue"])
    make_cyl(coll, "Int_Fac_LampB", 43.75, 9.45, z3_0 + 0.805, z3_0 + 0.83, 0.09, mat=MATS["old_gold"])
    make_cyl(coll, "Int_Fac_LampS", 43.75, 9.45, z3_0 + 0.835, z3_0 + 1.18, 0.014, mat=MATS["old_gold"])
    make_cyl(coll, "Int_Fac_LampH", 43.75, 9.45, z3_0 + 1.185, z3_0 + 1.28, 0.14, 0.08, 16, MATS["lamp_opal"])
    make_box(coll, "Int_Fac_ArtFrm", 40.20, 43.00, 3.66, 3.74, z3_0 + 1.45, z3_0 + 3.15, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Fac_ArtFace",
        (42.92, 3.745, z3_0 + 1.52), (40.28, 3.745, z3_0 + 1.52),
        (40.28, 3.745, z3_0 + 3.08), (42.92, 3.745, z3_0 + 3.08),
        MATS["tex_art_bell"],
    )
    build_exec_chair(coll, "Int_Fac_ChMain", 44.80, 8.50, z3_0 + 0.022, face_u=-1, face_v=0)
    build_exec_chair(coll, "Int_Fac_ChG1", 42.30, 7.80, z3_0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_exec_chair(coll, "Int_Fac_ChG2", 42.30, 9.20, z3_0 + 0.022, face_u=+1, face_v=0, mat=MATS["fabric_gold"])
    build_bookshelf(coll, "Int_Fac_Shelf", 38.75, 39.25, 5.20, 10.60, z3_0 + 0.022, z3_0 + 2.45, face_dir=+1)
    build_potted_plant(coll, "Int_Fac_Plant", 39.65, 4.45, z3_0 + 0.022, height=1.55, seed=308)
    for lv in (6.8, 10.2):
        make_cyl(coll, f"Int_Fac_CeilR_{lv:.1f}", 43.4, lv, z3_1 - 0.07, z3_1 - 0.024, 0.28, mat=MATS["old_gold"])
        make_cyl(coll, f"Int_Fac_CeilL_{lv:.1f}", 43.4, lv, z3_1 - 0.10, z3_1 - 0.072, 0.24, mat=MATS["lamp_opal"])

    # L2 Partitioned Classrooms & MBA Team Breakout Rooms (populates cut_02 wall-to-wall!)
    make_box(coll, "Int_L2_N_WallS1", -18.5, -10.0, 11.46, 11.62, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_L2_N_WallS2", -8.0, 12.5, 11.46, 11.62, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_L2_N_Div", 2.0, 2.16, 11.64, 19.90, z2_0, z2_1, MATS["wall_cream"])
    make_box(coll, "Int_L2_SE_Div", 11.5, 11.66, -12.0, -5.84, z2_0, z2_1, MATS["wall_cream"])
    for idx, (bu, bv) in enumerate(((-9.5, -14.5), (-9.5, -8.5), (5.5, -9.2), (18.5, -7.2), (-6.0, 15.4), (8.5, 15.4))):
        make_box(coll, f"Int_L2_BreakTbl{idx}", bu - 1.8, bu + 1.8, bv - 0.65, bv + 0.65, z2_0 + 0.72, z2_0 + 0.77, MATS["oak"])
        make_box(coll, f"Int_L2_BreakPedA{idx}", bu - 1.2, bu - 1.0, bv - 0.40, bv + 0.40, z2_0, z2_0 + 0.715, MATS["walnut"])
        make_box(coll, f"Int_L2_BreakPedB{idx}", bu + 1.0, bu + 1.2, bv - 0.40, bv + 0.40, z2_0, z2_0 + 0.715, MATS["walnut"])
        for cu in (bu - 0.95, bu + 0.95):
            build_exec_chair(coll, f"Int_L2_BChN{idx}_{cu:.1f}", cu, bv + 1.05, z2_0, face_u=0, face_v=-1, mat=MATS["fabric_sage"])
            build_exec_chair(coll, f"Int_L2_BChS{idx}_{cu:.1f}", cu, bv - 1.05, z2_0, face_u=0, face_v=+1, mat=MATS["fabric_sage"])

    # --- LEVEL 4: DEAN'S EXECUTIVE BOARDROOM (NW Glass Tower u in [-28.8, -19.6], v in [3.6, 11.4]) & SKYWALK GALLERY ---
    z4_0, z4_1 = Z_L4, Z_L4_CEIL - GAP
    make_box(coll, "Int_Board_Rug", -28.00, -20.40, 4.40, 10.60, z4_0, z4_0 + 0.018, MATS["carpet_gold"])
    # 12-Seat Executive Walnut Boardroom Table w/ Old Gold inlay, Dressed Conference Props & Suspended Linear Pendant!
    make_box(coll, "Int_Board_TblTop", -26.80, -21.80, 6.40, 8.60, z4_0 + 0.74, z4_0 + 0.82, MATS["walnut"])
    make_box(coll, "Int_Board_TblInlay", -26.40, -22.20, 7.35, 7.65, z4_0 + 0.822, z4_0 + 0.830, MATS["old_gold"])
    # Conference speakerphone, glass water carafe & tumblers, executive leather folios + laptops on table!
    make_cyl(coll, "Int_Board_Phone", -24.30, 7.50, z4_0 + 0.834, z4_0 + 0.875, 0.16, 0.13, 18, MATS["black_metal"])
    make_cyl(coll, "Int_Board_Carafe", -23.40, 7.50, z4_0 + 0.834, z4_0 + 1.04, 0.055, 0.036, 16, MATS["seafoam_transom"])
    for tv in (7.30, 7.70):
        make_cyl(coll, f"Int_Board_Glass_{tv:.2f}", -23.15, tv, z4_0 + 0.834, z4_0 + 0.92, 0.028, 0.032, 12, MATS["seafoam_transom"])
    for f_i, fu in enumerate((-26.0, -24.8, -23.6, -22.4)):
        make_box(coll, f"Int_Board_FolioN{f_i}", fu - 0.16, fu + 0.16, 8.12, 8.46, z4_0 + 0.824, z4_0 + 0.838, MATS["fabric_navy"])
        make_box(coll, f"Int_Board_FolioS{f_i}", fu - 0.16, fu + 0.16, 6.54, 6.88, z4_0 + 0.824, z4_0 + 0.838, MATS["fabric_navy"])
    # Sleek suspended Old Gold & opal linear executive chandelier above boardroom table
    make_box(coll, "Int_Board_ChndBar", -26.20, -22.40, 7.38, 7.62, z4_0 + 3.95, z4_0 + 4.02, MATS["old_gold"])
    make_box(coll, "Int_Board_ChndLed", -26.12, -22.48, 7.42, 7.58, z4_0 + 3.92, z4_0 + 3.948, MATS["lamp_opal"])
    for bu in (-25.8, -22.8):
        make_box(coll, f"Int_Board_TblPed_{bu:.1f}", bu - 0.18, bu + 0.18, 6.90, 8.10, z4_0 + 0.022, z4_0 + 0.735, MATS["walnut"])
    for idx, cu in enumerate((-26.0, -24.8, -23.6, -22.4)):
        build_exec_chair(coll, f"Int_Board_ChN{idx}", cu, 9.10, z4_0 + 0.022, face_u=0, face_v=-1)
        build_exec_chair(coll, f"Int_Board_ChS{idx}", cu, 5.90, z4_0 + 0.022, face_u=0, face_v=+1)
    build_exec_chair(coll, "Int_Board_ChHead", -27.40, 7.50, z4_0 + 0.022, face_u=+1, face_v=0)
    # Full-height South divider wall extending all the way up to vault underside (ZERO exposed brick above boardroom in int_09!)
    make_box(coll, "Int_Board_WallS", -28.90, -20.20, 3.40, 3.58, z4_0, Z_VAULT_EAVE - 0.38, MATS["wall_cream"])
    make_box(coll, "Int_Board_BaseS", -28.88, -20.22, 3.584, 3.605, z4_0, z4_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Board_ScrFrm", -26.40, -22.20, 3.59, 3.68, z4_0 + 1.25, z4_0 + 3.55, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Board_ScrFace",
        (-22.28, 3.685, z4_0 + 1.32), (-26.32, 3.685, z4_0 + 1.32),
        (-26.32, 3.685, z4_0 + 3.48), (-22.28, 3.685, z4_0 + 3.48),
        MATS["tex_boardroom"],
    )
    # 4F Pedestrian Skywalk Gallery: Full-height Drywall + Slate Portal Trim (ZERO brick edges!) + Wayfinding Plaque + Handrails!
    make_box(coll, "Int_Skywalk_DrywallS", -28.92, -20.20, -3.28, -3.23, z4_0, Z_VAULT_EAVE - 0.38, MATS["wall_cream"])
    make_box(coll, "Int_Skywalk_DrywallW", -28.97, -28.92, -0.22, 3.38, z4_0, Z_VAULT_EAVE - 0.38, MATS["wall_cream"])
    make_box(coll, "Int_Skywalk_DrywallTop", -28.97, -28.92, -3.28, -0.23, 20.12, Z_VAULT_EAVE - 0.38, MATS["wall_cream"])
    make_box(coll, "Int_Skywalk_BaseS", -28.90, -20.22, -3.226, -3.205, z4_0, z4_0 + 0.12, MATS["walnut"])
    make_box(coll, "Int_Skywalk_BaseN", -28.90, -20.22, 3.375, 3.396, z4_0, z4_0 + 0.12, MATS["walnut"])
    # Sleek dark-slate portal jamb & head trim cleanly inside Skywalk entry opening (0 SAT overlap!)
    make_box(coll, "Int_Skywalk_TrimS", -29.36, -28.99, -3.29, -3.21, 15.66, 20.03, MATS["slate_dark"])
    make_box(coll, "Int_Skywalk_TrimN", -29.36, -28.99, -0.35, -0.27, 15.66, 20.03, MATS["slate_dark"])
    make_box(coll, "Int_Skywalk_TrimT", -29.36, -28.99, -3.28, -0.28, 20.035, 20.11, MATS["slate_dark"])
    # Level 4 Skywalk Corridor Wayfinding Plaque prominently visible on front-right vestibule wall next to Skywalk portal (int_10!)
    make_box(coll, "Int_Skywalk_PlqFrm", -28.91, -28.85, 0.25, 2.25, z4_0 + 1.45, z4_0 + 2.65, MATS["walnut"])
    make_textured_panel(
        coll, "Int_Skywalk_PlqFace",
        (-28.845, 0.31, z4_0 + 1.51), (-28.845, 2.19, z4_0 + 1.51),
        (-28.845, 2.19, z4_0 + 2.59), (-28.845, 0.31, z4_0 + 2.59),
        MATS["tex_skywalk_plaque"],
    )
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
    # L4 Partitioned Dean's Executive Suites & Faculty Conference Rooms (populates cut_03 wall-to-wall!)
    make_box(coll, "Int_L4_N_WallS1", -18.5, -10.5, 11.46, 11.62, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_L4_N_WallS2", -8.5, 29.0, 11.46, 11.62, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_L4_N_Div1", 2.0, 2.16, 11.64, 19.90, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_L4_N_Div2", 18.0, 18.16, 11.64, 19.90, z4_0, z4_1, MATS["wall_cream"])
    make_box(coll, "Int_L4_SE_Div", 11.5, 11.66, -12.0, -5.84, z4_0, z4_1, MATS["wall_cream"])
    for idx, (bu, bv) in enumerate(((-6.0, 15.4), (10.0, 15.4), (25.5, 15.4), (24.0, 4.5), (5.5, -9.2), (-9.5, -13.5))):
        make_box(coll, f"Int_L4_ExecTbl{idx}", bu - 1.7, bu + 1.7, bv - 0.65, bv + 0.65, z4_0 + 0.72, z4_0 + 0.77, MATS["walnut"])
        make_box(coll, f"Int_L4_ExecPedA{idx}", bu - 1.1, bu - 0.9, bv - 0.40, bv + 0.40, z4_0, z4_0 + 0.715, MATS["oak"])
        make_box(coll, f"Int_L4_ExecPedB{idx}", bu + 0.9, bu + 1.1, bv - 0.40, bv + 0.40, z4_0, z4_0 + 0.715, MATS["oak"])
        for cu in (bu - 0.9, bu + 0.9):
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
