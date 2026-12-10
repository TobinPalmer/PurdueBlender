"""Complete 2-level bi-level church interior for Riverside Covenant Church
(massing_riverside_covenannt_church_3a60684): Split-Foyer Narthex, Soaring Vaulted
Worship Sanctuary, Pastor's Study, Choir Room, Fellowship Hall, Warming Kitchen,
Sunday School Classroom, Children's Nursery & Stacked 4-Wall Tiled ADA Restrooms."""

from rcc_core import (
    IN_U, IN_V, MATS, Z_EAVE, Z_GROUND, Z_LOW_CEIL, Z_LOW_FLR, Z_MAIN_FLR,
    Z_PORCH, Z_RIDGE, add_area_light, make_box, make_cyl, make_quad_extrude_u,
    make_textured_panel, make_tube, vault_z,
)
from rcc_fixtures import (
    build_banquet_table_set, build_bookshelf, build_church_pew,
    build_communion_table, build_office_desk, build_pendant_lantern,
    build_pulpit, build_split_staircase, build_tiled_ada_restroom,
    build_upright_piano,
)

GAP = 0.004


def _build_structural_slabs_and_ceilings(coll):
    """Non-overlapping lower floor slab, upper sanctuary floor slab (with crisp stairwell cutouts),
    vaulted timber-decked sanctuary ceiling + glulam trusses, and flat East-wing ceiling."""
    # 1. Full Lower Daylight Basement slab (Z = 0.00..0.06)
    make_box(coll, "Int_Slab_Lower", -IN_U + GAP, IN_U - GAP, -IN_V + GAP, IN_V - GAP, Z_GROUND, Z_LOW_FLR, MATS["floor_oak"], 0.65)

    # 2. Split-Foyer West Narthex landing slab at Z = 1.40..1.50 (u in [-15.90, -13.45], v in [-2.20, +2.20])
    make_box(coll, "Int_Slab_NarthexLanding", -IN_U + GAP, -13.45, -2.20, 2.20, Z_PORCH - 0.12, Z_PORCH, MATS["floor_slate"], 0.8)

    # 3. Upper Main Level floor slab (Z = 2.40..2.52) with clean cutouts for:
    #    - West Split-Foyer stair well (u in [-15.90, -11.65], v in [-2.20, +2.20])
    #    - East Rear stair well (u in [12.15, 15.90], v in [-0.95, +0.95])
    # Main Sanctuary + Mid-East continuous floor (u in [-11.65, +12.15], full width) + crisp white Lower Level acoustic ceiling underside!
    make_box(coll, "Int_Slab_UpperMain", -11.645, 12.145, -IN_V + GAP, IN_V - GAP, Z_LOW_CEIL, Z_MAIN_FLR, MATS["floor_oak"], 0.55)
    make_box(coll, "Int_Ceil_LowerMain", -11.645, 12.145, -IN_V + GAP, IN_V - GAP, Z_LOW_CEIL - 0.024, Z_LOW_CEIL - GAP, MATS["ceil_white"])
    # West flanking Upper Narthex / Balcony alcoves North & South of split-foyer stairwell
    make_box(coll, "Int_Slab_UpperWN", -IN_U + GAP, -11.65, 2.205, IN_V - GAP, Z_LOW_CEIL, Z_MAIN_FLR, MATS["floor_oak"], 0.55)
    make_box(coll, "Int_Ceil_LowerWN", -IN_U + GAP, -11.65, 2.205, IN_V - GAP, Z_LOW_CEIL - 0.024, Z_LOW_CEIL - GAP, MATS["ceil_white"])
    make_box(coll, "Int_Slab_UpperWS", -IN_U + GAP, -11.65, -IN_V + GAP, -2.205, Z_LOW_CEIL, Z_MAIN_FLR, MATS["floor_oak"], 0.55)
    make_box(coll, "Int_Ceil_LowerWS", -IN_U + GAP, -11.65, -IN_V + GAP, -2.205, Z_LOW_CEIL - 0.024, Z_LOW_CEIL - GAP, MATS["ceil_white"])
    # East flanking Upper Pastor's Study (North) & Choir Room (South) beside East stairwell
    make_box(coll, "Int_Slab_UpperEN", 12.15, IN_U - GAP, 0.955, IN_V - GAP, Z_LOW_CEIL, Z_MAIN_FLR, MATS["floor_oak"], 0.55)
    make_box(coll, "Int_Ceil_LowerEN", 12.15, IN_U - GAP, 0.955, IN_V - GAP, Z_LOW_CEIL - 0.024, Z_LOW_CEIL - GAP, MATS["ceil_white"])
    make_box(coll, "Int_Slab_UpperES", 12.15, IN_U - GAP, -IN_V + GAP, -0.955, Z_LOW_CEIL, Z_MAIN_FLR, MATS["floor_oak"], 0.55)
    make_box(coll, "Int_Ceil_LowerES", 12.15, IN_U - GAP, -IN_V + GAP, -0.955, Z_LOW_CEIL - 0.024, Z_LOW_CEIL - GAP, MATS["ceil_white"])

    # 4. Vaulted Timber-Decked Cathedral Ceiling over West Narthex & Main Sanctuary (u in [-15.90, +7.60])
    vz_eave = vault_z(IN_V)      # 4.60 m
    vz_peak = vault_z(0.0)       # 7.06 m
    for lbl, s in (("N", 1.0), ("S", -1.0)):
        pts = [(s * 0.004, vz_peak - 0.06), (s * (IN_V - GAP), vz_eave - 0.06),
               (s * (IN_V - GAP), vz_eave), (s * 0.004, vz_peak)]
        if s < 0:
            pts = list(reversed(pts))
        make_quad_extrude_u(coll, f"Int_SanctuaryVault_{lbl}", -IN_U + 0.06, 7.60, pts, MATS["wood_deck"], 0.5)

    # Exposed Glulam Cathedral Ridge Beam + 5 Heavy Timber Roof Trusses (strictly parallel below sloped vault!)
    make_box(coll, "Int_Vault_RidgeBeam", -IN_U + 0.06, 7.58, -0.11, 0.11, vz_peak - 0.38, vz_peak - 0.12, MATS["glulam"])
    for idx, tu in enumerate((-11.6, -7.2, -2.3, 2.5, 7.10)):
        for lbl, s in (("N", 1.0), ("S", -1.0)):
            v_in, v_out = 0.118, IN_V - 0.04
            z_in_top = vault_z(v_in) - 0.085
            z_out_top = vault_z(v_out) - 0.085
            pts = [(s * v_in, z_in_top - 0.26), (s * v_out, z_out_top - 0.26),
                   (s * v_out, z_out_top), (s * v_in, z_in_top)]
            if s < 0:
                pts = list(reversed(pts))
            make_quad_extrude_u(coll, f"Int_GlulamTruss_{idx}_{lbl}", tu - 0.11, tu + 0.11, pts, MATS["glulam"])
        # High steel collar-tie tension rod on trusses 0..3 ONLY (omitted on East chancel truss #4 so Cross & Screen stay 100% clear!)
        if idx < 4:
            make_tube(coll, f"Int_TrussTieRod_{idx}", (tu, -1.42, 6.08),
                      (tu, 1.42, 6.08), 0.015, mat=MATS["wrought_iron"])

    # 5. Flat Acoustic Ceiling over East Administrative Wing (u in [7.76, IN_U], Z = 4.56..4.64)
    make_box(coll, "Int_Ceil_EastWing", 7.76, IN_U - GAP, -IN_V + GAP, IN_V - GAP, 4.56, 4.64, MATS["ceil_white"])


def _build_split_foyer_narthex(coll):
    """West Split-Foyer Welcome Narthex: 6 steps UP to Main Sanctuary (North half),
    8 steps DOWN to Lower Fellowship (South half), grounded slab fascia skirts, oak-and-iron
    balustrades + closing South drop-off guardrail, paneled welcome desk & raised Ministries board."""
    # Grounded oak-capped wrought-iron balustrades on North & South stairwell rims (no floating brown slabs!)
    for lbl, rv in (("N", 2.25), ("S", -2.25)):
        make_box(coll, f"Int_Narthex_RailCap_{lbl}", -15.80, -11.66, rv - 0.045, rv + 0.045, Z_MAIN_FLR + 0.90, Z_MAIN_FLR + 0.96, MATS["oak_dark"])
        make_box(coll, f"Int_Narthex_RailBot_{lbl}", -15.80, -11.66, rv - 0.030, rv + 0.030, Z_MAIN_FLR + 0.04, Z_MAIN_FLR + 0.08, MATS["oak_dark"])
        for k in range(18):
            bu = -15.70 + k * 0.235
            make_cyl(coll, f"Int_Narthex_Bal_{lbl}{k}", bu, rv, Z_MAIN_FLR + 0.085, Z_MAIN_FLR + 0.895,
                     0.016 if k in (0, 8, 17) else 0.009, mat=MATS["wrought_iron"])
    # Grounded East drop-off guardrail closing the open 2.5 m drop behind the South Sanctuary back pew (int_04!)
    make_box(coll, "Int_Narthex_DropCapE", -11.63, -11.55, -2.18, -0.14, Z_MAIN_FLR + 0.90, Z_MAIN_FLR + 0.96, MATS["oak_dark"])
    make_box(coll, "Int_Narthex_DropBotE", -11.62, -11.56, -2.18, -0.14, Z_MAIN_FLR + 0.04, Z_MAIN_FLR + 0.08, MATS["oak_dark"])
    for k in range(10):
        bv = -2.10 + k * 0.215
        make_cyl(coll, f"Int_Narthex_DropBalE{k}", -11.59, bv, Z_MAIN_FLR + 0.085, Z_MAIN_FLR + 0.895,
                 0.016 if k in (0, 9) else 0.009, mat=MATS["wrought_iron"])
    # Divider balustrade between UP flight (v in [0.15, 2.12]) and DOWN flight (v in [-2.12, -0.15])
    make_box(coll, "Int_Narthex_CenterWall", -13.44, -11.66, -0.10, 0.10, Z_LOW_FLR + GAP, Z_MAIN_FLR + 0.94, MATS["wall_cream"])
    make_box(coll, "Int_Narthex_CenterCap", -13.44, -11.66, -0.12, 0.12, Z_MAIN_FLR + 0.945, Z_MAIN_FLR + 0.985, MATS["oak_dark"])

    # UP flight: 6 oak steps from Z_PORCH (1.50) to Z_MAIN_FLR (2.52) along u in [-13.42, -11.66], v in [0.14, 2.14]
    build_split_staircase(coll, "Int_Stair_WestUp", -13.42, -11.66, 0.14, 2.14, Z_PORCH, Z_MAIN_FLR, 6, dir_u=+1)
    # DOWN flight: 8 oak steps from Z_PORCH (1.50) down to Z_LOW_FLR (0.06) along u in [-13.42, -11.66], v in [-2.14, -0.14]
    build_split_staircase(coll, "Int_Stair_WestDown", -13.42, -11.66, -2.14, -0.14, Z_PORCH, Z_LOW_FLR, 8, dir_u=+1)

    # Articulated Paneled Welcome Desk & Detailed Coffee Urns on Upper NW Narthex Alcove (int_05!)
    make_box(coll, "Int_WelcomeDesk_Body", -15.20, -14.40, 3.20, 5.10, Z_MAIN_FLR, Z_MAIN_FLR + 0.86, MATS["oak"])
    make_box(coll, "Int_WelcomeDesk_Top", -15.26, -14.34, 3.14, 5.16, Z_MAIN_FLR + 0.865, Z_MAIN_FLR + 0.915, MATS["counter_granite"])
    for idx_p, (pv0, pv1) in enumerate(((3.28, 3.82), (3.88, 4.42), (4.48, 5.02))):
        make_box(coll, f"Int_WelcomeDesk_Panel{idx_p}", -14.396, -14.378, pv0, pv1, Z_MAIN_FLR + 0.14, Z_MAIN_FLR + 0.78, MATS["oak_dark"])
    make_box(coll, "Int_WelcomeDesk_ToeKick", -14.396, -14.382, 3.24, 5.06, Z_MAIN_FLR, Z_MAIN_FLR + 0.08, MATS["oak_dark"])
    # Detailed stainless coffee urns w/ black base, domed lid, side handles & spigot tap (shortened cleanly below raised board!)
    for u_i, uv in enumerate((4.72, 4.30)):
        make_cyl(coll, f"Int_Welcome_UrnBase{u_i}", -14.80, uv, Z_MAIN_FLR + 0.920, Z_MAIN_FLR + 0.97, 0.105, mat=MATS["wrought_iron"])
        make_cyl(coll, f"Int_Welcome_UrnBody{u_i}", -14.80, uv, Z_MAIN_FLR + 0.975, Z_MAIN_FLR + 1.24, 0.105, mat=MATS["steel"])
        make_cyl(coll, f"Int_Welcome_UrnLid{u_i}", -14.80, uv, Z_MAIN_FLR + 1.245, Z_MAIN_FLR + 1.28, 0.10, 0.04, mat=MATS["wrought_iron"])
        make_box(coll, f"Int_Welcome_UrnSpigot{u_i}", -14.69, -14.64, uv - 0.014, uv + 0.014, Z_MAIN_FLR + 0.99, Z_MAIN_FLR + 1.03, MATS["wrought_iron"])
    make_box(coll, "Int_Welcome_Bulletins", -14.95, -14.65, 3.40, 3.88, Z_MAIN_FLR + 0.920, Z_MAIN_FLR + 1.00, MATS["ivory"])

    # Raised Riverside Ministries Bulletin Board cleanly ABOVE desk & coffee urns (Z = 3.56..4.78, 100% unobstructed in int_05!)
    make_box(coll, "Int_Ministries_Frame", -IN_U + 0.01, -IN_U + 0.055, 2.55, 5.35, Z_MAIN_FLR + 1.04, Z_MAIN_FLR + 2.24, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Ministries_Face",
        (-IN_U + 0.060, 2.62, Z_MAIN_FLR + 1.09), (-IN_U + 0.060, 5.28, Z_MAIN_FLR + 1.09),
        (-IN_U + 0.060, 5.28, Z_MAIN_FLR + 2.19), (-IN_U + 0.060, 2.62, Z_MAIN_FLR + 2.19),
        MATS["tex_ministries"],
    )
    # Framed Wabash Valley landscape painting on West wall South of Main Entry
    make_box(coll, "Int_Narthex_ArtFrame", -IN_U + 0.01, -IN_U + 0.055, -4.95, -2.85, Z_MAIN_FLR + 0.65, Z_MAIN_FLR + 1.92, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Narthex_ArtFace",
        (-IN_U + 0.060, -4.88, Z_MAIN_FLR + 0.72), (-IN_U + 0.060, -2.92, Z_MAIN_FLR + 0.72),
        (-IN_U + 0.060, -2.92, Z_MAIN_FLR + 1.85), (-IN_U + 0.060, -4.88, Z_MAIN_FLR + 1.85),
        MATS["tex_painting"],
    )
    # Illuminated EXIT sign above West Main Entry double doors inside Narthex
    make_box(coll, "Int_ExitSign_WestBox", -IN_U + 0.01, -IN_U + 0.08, -0.32, 0.32, 3.74, 4.02, MATS["white_trim"])
    make_textured_panel(
        coll, "Int_ExitSign_WestFace",
        (-IN_U + 0.085, -0.30, 3.76), (-IN_U + 0.085, 0.30, 3.76),
        (-IN_U + 0.085, 0.30, 4.00), (-IN_U + 0.085, -0.30, 4.00),
        MATS["tex_exit"],
    )

    # Rear Sanctuary AV / Sound Tech Desk on Upper SW Narthex Alcove (u in [-15.2, -13.6], v in [-5.3, -2.8])
    make_box(coll, "Int_AVDesk_Body", -14.70, -13.90, -5.20, -3.10, Z_MAIN_FLR, Z_MAIN_FLR + 0.78, MATS["oak_dark"])
    make_box(coll, "Int_AVDesk_Mixer", -14.55, -14.05, -4.75, -3.55, Z_MAIN_FLR + 0.785, Z_MAIN_FLR + 0.88, MATS["ebony"])
    make_box(coll, "Int_AVDesk_MonBox", -14.06, -13.98, -4.45, -3.85, Z_MAIN_FLR + 0.89, Z_MAIN_FLR + 1.24, MATS["ebony"])
    make_textured_panel(
        coll, "Int_AVDesk_MonFace",
        (-14.065, -4.42, Z_MAIN_FLR + 0.91), (-14.065, -3.88, Z_MAIN_FLR + 0.91),
        (-14.065, -3.88, Z_MAIN_FLR + 1.22), (-14.065, -4.42, Z_MAIN_FLR + 1.22),
        MATS["tex_av_mon"],
    )


def _build_main_worship_sanctuary(coll):
    """Soaring vaulted Main Worship Sanctuary (u in [-11.6, +7.6], full 12.7 m span):
    14 cushioned oak pews, burgundy aisle runner, raised 2-step oak chancel, backlit sculpted oak
    cross, pulpit, communion table, upright piano, projection screen & brass pendant lanterns."""
    # Chancel Back Wall (u in [7.60, 7.75]) — SOLID along entire South side behind Upper ADA Restroom (seals int_07 upper-right!)
    # North chancel access doorway to Pastor's Study/East Wing at v in [4.65, 5.55] w/ proper header Z=4.44..4.64!
    make_box(coll, "Int_ChancelWall_Center", 7.60, 7.75, -IN_V + GAP, 4.64, Z_MAIN_FLR, 4.64, MATS["wall_cream"])
    make_box(coll, "Int_ChancelWall_FarN", 7.60, 7.75, 5.56, IN_V - GAP, Z_MAIN_FLR, 4.64, MATS["wall_cream"])
    make_box(coll, "Int_ChancelWall_HeadN", 7.60, 7.75, 4.645, 5.555, Z_MAIN_FLR + 1.92, 4.64, MATS["wall_cream"])
    # Cathedral gable triangle above chancel back wall (Z = 4.645 .. vault peak 7.05)
    make_quad_extrude_u(coll, "Int_ChancelWall_Gable", 7.60, 7.75,
                        [(-IN_V + GAP, 4.645), (IN_V - GAP, 4.645), (0.0, vault_z(0.0) - 0.065)], MATS["wall_cream"])

    # Warm architectural oak slatted reredos accent behind cross on East Chancel wall (below vault!)
    make_box(coll, "Int_Chancel_Reredos", 7.54, 7.595, -2.15, 2.15, Z_MAIN_FLR + 0.36, 6.08, MATS["oak"])
    # Sculpted Warm-Backlit Oak Wall Cross (split horizontal arms so 0 self-SAT!)
    make_box(coll, "Int_Chancel_CrossGlowV", 7.515, 7.535, -0.14, 0.14, Z_MAIN_FLR + 1.45, Z_MAIN_FLR + 3.45, MATS["cross_glow"])
    make_box(coll, "Int_Chancel_CrossGlowHS", 7.515, 7.535, -0.78, -0.145, Z_MAIN_FLR + 2.65, Z_MAIN_FLR + 2.92, MATS["cross_glow"])
    make_box(coll, "Int_Chancel_CrossGlowHN", 7.515, 7.535, 0.145, 0.78, Z_MAIN_FLR + 2.65, Z_MAIN_FLR + 2.92, MATS["cross_glow"])
    make_box(coll, "Int_Chancel_CrossOakV", 7.45, 7.51, -0.11, 0.11, Z_MAIN_FLR + 1.40, Z_MAIN_FLR + 3.50, MATS["oak_dark"])
    make_box(coll, "Int_Chancel_CrossOakHS", 7.45, 7.51, -0.82, -0.115, Z_MAIN_FLR + 2.68, Z_MAIN_FLR + 2.90, MATS["oak_dark"])
    make_box(coll, "Int_Chancel_CrossOakHN", 7.45, 7.51, 0.115, 0.82, Z_MAIN_FLR + 2.68, Z_MAIN_FLR + 2.90, MATS["oak_dark"])

    # Vertical Liturgical Banner on South Chancel Wall (correct left-to-right UV facing West!)
    make_cyl(coll, "Int_BannerRod_S", 7.53, -3.30, 5.42, 5.45, 0.02, mat=MATS["brass"])
    make_textured_panel(
        coll, "Int_Banner_S",
        (7.55, -2.75, Z_MAIN_FLR + 1.05), (7.55, -3.85, Z_MAIN_FLR + 1.05),
        (7.55, -3.85, 5.40), (7.55, -2.75, 5.40),
        MATS["tex_banner"],
    )
    make_box(coll, "Int_ProjScreen_Case", 7.44, 7.56, 2.52, 4.56, 5.06, 5.14, MATS["ebony"])
    make_textured_panel(
        coll, "Int_ProjScreen_Face",
        (7.49, 4.52, 3.96), (7.49, 2.56, 3.96),
        (7.49, 2.56, 5.05), (7.49, 4.52, 5.05),
        MATS["tex_sanctuary_screen"],
    )

    # Raised 2-Step Oak Chancel Platform (u in [4.15, 7.58], v in [-4.55, +4.55])
    z_st1 = Z_MAIN_FLR + 0.17
    z_ch = Z_MAIN_FLR + 0.34
    make_box(coll, "Int_Chancel_Step1", 3.80, 4.145, -4.55, 4.55, Z_MAIN_FLR, z_st1, MATS["oak"])
    make_box(coll, "Int_Chancel_Deck", 4.15, 7.59, -4.55, 4.55, Z_MAIN_FLR, z_ch, MATS["oak_dark"])
    make_box(coll, "Int_Chancel_Carpet", 4.30, 7.45, -4.35, 4.35, z_ch + GAP, z_ch + 0.022, MATS["carpet_burgundy"])
    z_ch_top = z_ch + 0.026

    # Chancel Liturgical Furniture: Pulpit (South-center), Communion Table (center-East), Upright Piano (cleanly forward of screen!)
    build_pulpit(coll, "Int_Chancel_Pulpit", 5.05, -1.65, z_ch_top)
    build_communion_table(coll, "Int_Chancel_Communion", 6.15, 0.0, z_ch_top)
    build_upright_piano(coll, "Int_Chancel_Piano", 5.35, 3.05, z_ch_top)
    # Two oak worship chairs flanking communion table
    for lbl, cv in (("N", 1.55), ("S", -1.55)):
        make_box(coll, f"Int_ChancelChair_{lbl}_Seat", 6.55, 7.05, cv - 0.25, cv + 0.25, z_ch_top + 0.42, z_ch_top + 0.48, MATS["pew_cushion"])
        make_box(coll, f"Int_ChancelChair_{lbl}_Back", 7.00, 7.07, cv - 0.25, cv + 0.25, z_ch_top + 0.485, z_ch_top + 1.04, MATS["oak_dark"])
        for du in (6.58, 7.02):
            for dv in (cv - 0.22, cv + 0.22):
                make_box(coll, f"Int_ChancelChair_{lbl}_Leg_{du:.2f}_{dv:.2f}", du - 0.02, du + 0.02, dv - 0.02, dv + 0.02, z_ch_top, z_ch_top + 0.415, MATS["oak_dark"])

    # Burgundy Center Aisle Carpet Runner + Neutral Pew-Zone Flooring
    make_box(coll, "Int_Sanctuary_AisleRunner", -11.55, 3.79, -1.05, 1.05, Z_MAIN_FLR + GAP, Z_MAIN_FLR + 0.020, MATS["carpet_burgundy"])
    # 14 Custom Cushioned Oak Pews (7 rows North, 7 rows South, generous 1.48 m row spacing!)
    for row in range(7):
        pu = -10.20 + row * 1.92
        build_church_pew(coll, f"Int_Pew_N{row}", pu, 1.25, 5.15, Z_MAIN_FLR)
        build_church_pew(coll, f"Int_Pew_S{row}", pu, -5.15, -1.25, Z_MAIN_FLR)

    # 8 Hanging Brass & Opal Sanctuary Pendant Lanterns (4 North row, 4 South row)
    for idx, lu in enumerate((-8.8, -3.9, 1.0, 5.4)):
        build_pendant_lantern(coll, f"Int_Pendant_N{idx}", lu, 2.75, Z_MAIN_FLR + 2.45)
        build_pendant_lantern(coll, f"Int_Pendant_S{idx}", lu, -2.75, Z_MAIN_FLR + 2.45)


def _build_upper_east_wing(coll):
    """Upper East Wing (u in [7.76, IN_U], Z = Z_MAIN_FLR..4.56):
    Pastor's Study (NE, Bay 5 North), Upper 4-Wall Tiled ADA Restroom (SE-Mid, Bay 5 South),
    Choir & Music Prep Room (Far SE), and East Rear Stairwell Hall."""
    z0, z1 = Z_MAIN_FLR, 4.55
    # North hallway wall (v in [0.95, 1.09]) separating Pastor's Study (North) from East Hall (center)
    # Leave doorway into Pastor's Study at u in [10.4, 11.4]
    make_box(coll, "Int_UpEast_WallN1", 7.76, 10.38, 0.95, 1.09, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallN2", 11.42, IN_U - GAP, 0.95, 1.09, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallNH", 10.385, 11.415, 0.95, 1.09, z0 + 2.02, z1, MATS["wall_cream"])
    # South hallway wall (v in [-1.09, -0.95]) separating Restroom & Choir Room from East Hall
    # Leave doorway into Upper ADA Restroom at u in [8.10, 9.05] & Choir Room at u in [12.35, 13.30]
    make_box(coll, "Int_UpEast_WallS1", 7.76, 8.09, -1.09, -0.95, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallS2", 9.06, 12.34, -1.09, -0.95, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallS3", 13.31, IN_U - GAP, -1.09, -0.95, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallSH1", 8.095, 9.055, -1.09, -0.95, z0 + 2.02, z1, MATS["wall_cream"])
    make_box(coll, "Int_UpEast_WallSH2", 12.345, 13.305, -1.09, -0.95, z0 + 2.02, z1, MATS["wall_cream"])
    # Partition dividing Upper ADA Restroom (u in [7.76, 11.85]) & Choir Room (u in [11.99, 15.90])
    make_box(coll, "Int_UpEast_DivS", 11.85, 11.99, -IN_V + GAP, -1.095, z0, z1, MATS["wall_cream"])

    # 1. PASTOR'S STUDY & CHURCH OFFICE (u in [7.76, IN_U], v in [1.10, IN_V])
    make_box(coll, "Int_Pastor_Rug", 9.60, 14.50, 2.00, 5.20, z0 + GAP, z0 + 0.018, MATS["carpet_neutral"])
    build_office_desk(coll, "Int_Pastor_Desk", 12.40, 3.65, z0 + 0.022)
    # Two upholstered pastoral counseling guest chairs facing desk (-u side)
    for lbl, gv in (("A", 2.95), ("B", 4.35)):
        make_box(coll, f"Int_PastorGuest_{lbl}_Seat", 10.65, 11.20, gv - 0.28, gv + 0.28, z0 + 0.42, z0 + 0.48, MATS["chair_sage"], bevel=0.015)
        make_box(coll, f"Int_PastorGuest_{lbl}_Back", 10.65, 10.74, gv - 0.28, gv + 0.28, z0 + 0.485, z0 + 0.92, MATS["chair_sage"], bevel=0.015)
        for du in (10.68, 11.16):
            for dv in (gv - 0.24, gv + 0.24):
                make_box(coll, f"Int_PastorGuest_{lbl}_Leg_{du:.2f}_{dv:.2f}", du - 0.02, du + 0.02, dv - 0.02, dv + 0.02, z0 + 0.022, z0 + 0.415, MATS["oak_dark"])
    # Full-height stocked oak bookshelves facing WEST into Study + Seminary Diploma + North wall painting + baseboards/casing + flush ceiling drums!
    build_bookshelf(coll, "Int_Pastor_Bookshelf", 15.50, IN_U - 0.02, 2.05, 5.45, z0, z0 + 1.92, face_dir=-1)
    make_box(coll, "Int_Pastor_DiplomaFrm", 11.80, 13.00, 1.10, 1.14, z0 + 1.18, z0 + 1.92, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Pastor_DiplomaFace",
        (12.95, 1.145, z0 + 1.22), (11.85, 1.145, z0 + 1.22),
        (11.85, 1.145, z0 + 1.88), (12.95, 1.145, z0 + 1.88),
        MATS["tex_diploma"],
    )
    # Framed landscape painting on North Pastor's Study wall (clear of Bay 5 North window at u=9.80!)
    make_box(coll, "Int_Pastor_ArtFrm", 11.40, 13.40, IN_V - 0.055, IN_V - 0.01, z0 + 0.92, z0 + 1.88, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Pastor_ArtFace",
        (11.46, IN_V - 0.060, z0 + 0.98), (13.34, IN_V - 0.060, z0 + 0.98),
        (13.34, IN_V - 0.060, z0 + 1.82), (11.46, IN_V - 0.060, z0 + 1.82),
        MATS["tex_painting"],
    )
    # Pastor's Study continuous oak baseboards, doorway trim casing & 2 visible flush ceiling drums
    make_box(coll, "Int_Pastor_BaseN1", 7.80, 9.20, IN_V - 0.022, IN_V - GAP, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_BaseN2", 10.42, 15.84, IN_V - 0.022, IN_V - GAP, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_BaseS1", 7.80, 10.315, 1.095, 1.115, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_BaseS2", 11.485, 15.84, 1.095, 1.115, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_DoorTrimL", 10.32, 10.38, 1.095, 1.12, z0, z0 + 2.04, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_DoorTrimR", 11.42, 11.48, 1.095, 1.12, z0, z0 + 2.04, MATS["oak_dark"])
    make_box(coll, "Int_Pastor_DoorTrimT", 10.32, 11.48, 1.095, 1.12, z0 + 2.045, z0 + 2.11, MATS["oak_dark"])
    for d_i, du in enumerate((10.4, 13.6)):
        make_cyl(coll, f"Int_Pastor_CeilRing{d_i}", du, 3.65, z1 - 0.045, z1 - GAP, 0.22, mat=MATS["brass"])
        make_cyl(coll, f"Int_Pastor_CeilLens{d_i}", du, 3.65, z1 - 0.075, z1 - 0.048, 0.19, mat=MATS["lamp_opal"])

    # 2. UPPER 4-WALL TILED ADA RESTROOM (u in [7.76, 11.84], v in [-IN_V, -1.10], Bay 5 South Frosted Window!)
    build_tiled_ada_restroom(coll, "Int_UpperRestroom", 7.76, 11.84, -IN_V, -1.10, z0, z1)

    # 3. CHOIR & MUSIC PREP ROOM (u in [12.00, IN_U], v in [-IN_V, -1.10])
    make_box(coll, "Int_Choir_TableTop", 13.10, 14.90, -4.40, -3.10, z0 + 0.72, z0 + 0.76, MATS["oak"])
    for du in (13.20, 14.80):
        for dv in (-4.30, -3.20):
            make_box(coll, f"Int_Choir_TLeg_{du:.1f}_{dv:.1f}", du - 0.03, du + 0.03, dv - 0.03, dv + 0.03, z0, z0 + 0.715, MATS["oak_dark"])
    build_bookshelf(coll, "Int_Choir_MusicShelf", 15.50, IN_U - 0.02, -5.60, -2.20, z0, z0 + 1.85, face_dir=-1)

    # 4. EAST REAR STAIRCASE (connecting Lower East Vestibule Z=0.06 up to Upper East Hall Z=2.52!)
    build_split_staircase(coll, "Int_Stair_EastRear", 12.16, 15.40, -0.88, 0.88, Z_MAIN_FLR, Z_LOW_FLR, 14, dir_u=+1)


def _build_lower_fellowship_and_rooms(coll):
    """Full-footprint Lower Daylight Basement Level (Z = 0.06..2.40):
    Fellowship Hall (6 banquet tables + coffee sideboard + banner), Warming Kitchen (4-wall subway tile,
    pass-through counter, range/hood, fridge, prep island, 3-bay sink), Sunday School Classroom,
    Children's Nursery (rainbow mural, play rug, cubbies, crib), and Lower 4-Wall Tiled ADA Restroom."""
    z0, z1 = Z_LOW_FLR, Z_LOW_CEIL - 0.028

    # --- LOWER LEVEL PARTITIONS (strictly aligned clear of ALL 5 window bays!) ---
    # Wall at u in [2.20, 2.34] separating Fellowship Hall (West) from Kitchen (North) & Classroom (South)
    # Leave central corridor opening v in [-0.95, +0.95] AND wide kitchen pass-through serving window v in [2.10, 4.70], Z in [1.05, 1.98]
    make_box(coll, "Int_LowWall_KitchLow", 2.20, 2.34, 0.96, 4.705, z0, z0 + 0.98, MATS["wall_cream"])
    make_box(coll, "Int_LowWall_KitchPierN", 2.20, 2.34, 4.71, IN_V - GAP, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowWall_KitchPierS", 2.20, 2.34, 0.96, 2.09, z0 + 0.985, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowWall_KitchHead", 2.20, 2.34, 2.095, 4.705, z0 + 1.98, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowWall_KitchCounter", 1.98, 2.56, 2.095, 4.705, z0 + 0.985, z0 + 1.04, MATS["steel"])
    make_box(coll, "Int_LowWall_ClassW", 2.20, 2.34, -IN_V + GAP, -0.96, z0, z1, MATS["wall_cream"])

    # Corridor Walls along v = +0.96..+1.10 & v = -1.10..-0.96 from u = 2.345 .. IN_U
    # North doorways: Kitchen (u in [5.95, 6.95]), Nursery (u in [9.85, 10.85])
    make_box(coll, "Int_LowHall_N1", 2.345, 5.94, 0.96, 1.10, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_N2", 6.96, 9.84, 0.96, 1.10, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_N3", 10.86, IN_U - GAP, 0.96, 1.10, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_NH1", 5.945, 6.955, 0.96, 1.10, z0 + 2.02, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_NH2", 9.845, 10.855, 0.96, 1.10, z0 + 2.02, z1, MATS["wall_cream"])
    # South doorways: Classroom (u in [3.20, 4.20]), Lower Restroom (u in [8.10, 9.05]), SE Archive/Storage (u in [12.55, 13.50])
    make_box(coll, "Int_LowHall_S1", 2.345, 3.19, -1.10, -0.96, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_S2", 4.21, 8.09, -1.10, -0.96, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_S3", 9.06, 12.54, -1.10, -0.96, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_S4", 13.51, IN_U - GAP, -1.10, -0.96, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_SH1", 3.195, 4.205, -1.10, -0.96, z0 + 2.02, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_SH2", 8.095, 9.055, -1.10, -0.96, z0 + 2.02, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowHall_SH3", 12.545, 13.505, -1.10, -0.96, z0 + 2.02, z1, MATS["wall_cream"])

    # Cross walls at u = 7.60..7.74 (dividing Kitchen/Nursery & Classroom/Restroom) & u = 11.85..11.99 (South)
    make_box(coll, "Int_LowDiv_N", 7.60, 7.74, 1.105, IN_V - GAP, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowDiv_S1", 7.60, 7.74, -IN_V + GAP, -1.105, z0, z1, MATS["wall_cream"])
    make_box(coll, "Int_LowDiv_S2", 11.85, 11.99, -IN_V + GAP, -1.105, z0, z1, MATS["wall_cream"])

    # 1. FELLOWSHIP HALL (u in [-11.5, +2.18], full 12.7 m width)
    for idx, (tu, tv) in enumerate(((-9.2, 3.1), (-4.4, 3.1), (-0.4, 3.1), (-9.2, -3.1), (-4.4, -3.1), (-0.4, -3.1))):
        build_banquet_table_set(coll, f"Int_Fellowship_Tbl{idx}", tu, tv, z0, n_chairs=4)
    # Hospitality coffee & refreshment sideboard along West lower alcove (u in [-15.4, -14.2], v in [2.6, 5.4])
    make_box(coll, "Int_Fellowship_Buffet", -15.30, -14.55, 2.75, 5.35, z0, z0 + 0.84, MATS["oak"])
    make_box(coll, "Int_Fellowship_BuffetTop", -15.34, -14.51, 2.70, 5.40, z0 + 0.845, z0 + 0.89, MATS["counter_granite"])
    make_cyl(coll, "Int_Fellowship_UrnA", -14.92, 4.75, z0 + 0.895, z0 + 1.32, 0.12, mat=MATS["steel"])
    make_cyl(coll, "Int_Fellowship_UrnB", -14.92, 4.30, z0 + 0.895, z0 + 1.32, 0.12, mat=MATS["steel"])
    # Fellowship Hall horizontal welcome banner + continuous baseboards, corridor doorway casing & 6 flush LED ceiling panels!
    make_box(coll, "Int_Fellowship_BannerFrm", 2.15, 2.19, -5.55, -1.55, z0 + 0.92, z0 + 2.08, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Fellowship_BannerFace",
        (2.145, -1.62, z0 + 0.98), (2.145, -5.48, z0 + 0.98),
        (2.145, -5.48, z0 + 2.02), (2.145, -1.62, z0 + 2.02),
        MATS["tex_fellowship"],
    )
    make_box(coll, "Int_Fellowship_BaseES", 2.17, 2.195, -IN_V + 0.04, -0.96, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Fellowship_BaseEN", 2.17, 2.195, 0.96, IN_V - 0.04, z0, z0 + 0.11, MATS["oak_dark"])
    for f_i, (lu, lv) in enumerate(((-8.6, 2.8), (-4.0, 2.8), (-0.2, 2.8), (-8.6, -2.8), (-4.0, -2.8), (-0.2, -2.8))):
        make_box(coll, f"Int_Fellowship_LedFrm{f_i}", lu - 0.56, lu + 0.56, lv - 0.28, lv + 0.28, z1 - 0.032, z1 - GAP, MATS["white_trim"])
        make_box(coll, f"Int_Fellowship_LedLens{f_i}", lu - 0.50, lu + 0.50, lv - 0.22, lv + 0.22, z1 - 0.045, z1 - 0.034, MATS["lamp_opal"])

    # 2. CHURCH WARMING & SERVING KITCHEN (u in [2.35, 7.59], v in [1.11, IN_V])
    make_box(coll, "Int_Kitchen_Floor", 2.36, 7.58, 1.12, IN_V - 0.02, z0, z0 + 0.015, MATS["floor_tile"], 1.2)
    zk = z0 + 0.018
    # 4-wall full-height subway tile in kitchen INCLUDING cleanly above Bay 4 North lower window header!
    make_box(coll, "Int_Kitchen_TileE", 7.56, 7.59, 1.14, IN_V - 0.04, zk, z1 - GAP, MATS["subway_tile"], 1.0)
    make_box(coll, "Int_Kitchen_TileS", 2.38, 5.90, 1.11, 1.13, zk, z1 - GAP, MATS["subway_tile"], 1.0)
    make_box(coll, "Int_Kitchen_TileNW", 2.38, 4.35, IN_V - 0.03, IN_V - 0.01, zk, z1 - GAP, MATS["subway_tile"], 1.0)
    make_box(coll, "Int_Kitchen_TileNE", 5.55, 7.55, IN_V - 0.03, IN_V - 0.01, zk, z1 - GAP, MATS["subway_tile"], 1.0)
    make_box(coll, "Int_Kitchen_TileNAboveWin", 4.355, 5.545, IN_V - 0.03, IN_V - 0.01, 1.20, z1 - GAP, MATS["subway_tile"], 1.0)
    # Stainless Commercial 6-Burner Range + Grates + Control Knobs + Oven Handle + Exhaust Hood
    make_box(coll, "Int_Kitchen_Range", 6.72, 7.52, 3.25, 4.55, zk, zk + 0.90, MATS["steel"])
    make_box(coll, "Int_Kitchen_OvenDoor", 6.69, 6.715, 3.35, 4.45, zk + 0.14, zk + 0.68, MATS["wrought_iron"])
    make_box(coll, "Int_Kitchen_OvenHandle", 6.64, 6.68, 3.45, 4.35, zk + 0.62, zk + 0.65, MATS["chrome"])
    for k_i in range(6):
        kv = 3.42 + k_i * 0.19
        make_box(coll, f"Int_Kitchen_Knob{k_i}", 6.67, 6.715, kv - 0.025, kv + 0.025, zk + 0.77, zk + 0.82, MATS["book_red"])
    for b_i in range(3):
        bv = 3.48 + b_i * 0.42
        make_box(coll, f"Int_Kitchen_Grate{b_i}", 6.78, 7.42, bv - 0.14, bv + 0.14, zk + 0.905, zk + 0.935, MATS["wrought_iron"])
    make_box(coll, "Int_Kitchen_Hood", 6.62, 7.54, 3.15, 4.65, zk + 1.68, zk + 2.18, MATS["steel"])
    # Double-Door Commercial Refrigerator with center gasket seam & chrome handles
    make_box(coll, "Int_Kitchen_Fridge", 6.72, 7.52, 1.45, 2.85, zk, zk + 2.02, MATS["steel"])
    make_box(coll, "Int_Kitchen_FridgeSeam", 6.705, 6.716, 2.14, 2.16, zk + 0.04, zk + 1.98, MATS["wrought_iron"])
    make_box(coll, "Int_Kitchen_FridgeHandleA", 6.66, 6.70, 2.04, 2.08, zk + 0.85, zk + 1.55, MATS["chrome"])
    make_box(coll, "Int_Kitchen_FridgeHandleB", 6.66, 6.70, 2.22, 2.26, zk + 0.85, zk + 1.55, MATS["chrome"])
    # Hollow Recessed Stainless Wash Sink RIGHT IN FRAME (right of Bay 4 window) + Prep Cabinet (left of Bay 4 window, 100% unobstructed!)
    make_box(coll, "Int_Kitchen_SinkCabW", 2.48, 4.28, IN_V - 0.72, IN_V - 0.05, zk, zk + 0.86, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkCabEL", 5.62, 5.86, IN_V - 0.72, IN_V - 0.05, zk, zk + 0.86, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkCabER", 6.46, 6.68, IN_V - 0.72, IN_V - 0.05, zk, zk + 0.86, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkCabELow", 5.865, 6.455, IN_V - 0.72, IN_V - 0.05, zk, zk + 0.62, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkCabEF", 5.865, 6.455, IN_V - 0.72, IN_V - 0.64, zk + 0.625, zk + 0.86, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkCabEB", 5.865, 6.455, IN_V - 0.16, IN_V - 0.05, zk + 0.625, zk + 0.86, MATS["steel"])
    make_box(coll, "Int_Kitchen_SinkDrain", 6.11, 6.21, IN_V - 0.44, IN_V - 0.34, zk + 0.625, zk + 0.635, MATS["wrought_iron"])
    make_box(coll, "Int_Kitchen_SinkFaucet", 6.13, 6.19, IN_V - 0.13, IN_V - 0.08, zk + 0.865, zk + 1.16, MATS["chrome"])
    make_box(coll, "Int_Kitchen_SinkSpout", 6.145, 6.175, IN_V - 0.34, IN_V - 0.135, zk + 1.13, zk + 1.155, MATS["chrome"])
    # Center Stainless Prep Island dressed w/ warm oak cutting board, stainless stockpot & ceramic pitcher!
    make_box(coll, "Int_Kitchen_IslandTop", 3.80, 5.65, 2.85, 3.85, zk + 0.84, zk + 0.90, MATS["steel"])
    make_box(coll, "Int_Kitchen_CutBoard", 4.05, 4.65, 3.10, 3.55, zk + 0.904, zk + 0.932, MATS["oak"])
    make_cyl(coll, "Int_Kitchen_StockPot", 5.20, 3.35, zk + 0.904, zk + 1.12, 0.15, mat=MATS["chrome"])
    make_cyl(coll, "Int_Kitchen_Pitcher", 4.82, 3.58, zk + 0.904, zk + 1.14, 0.08, 0.06, mat=MATS["porcelain"])
    make_box(coll, "Int_Kitchen_IslandShelf", 3.91, 5.54, 2.96, 3.74, zk + 0.22, zk + 0.26, MATS["steel"])
    for du in (3.86, 5.59):
        for dv in (2.91, 3.79):
            make_cyl(coll, f"Int_Kitchen_ILeg_{du:.2f}_{dv:.2f}", du, dv, zk, zk + 0.835, 0.025, mat=MATS["steel"])
    # Flush LED troffers on Kitchen ceiling
    for k_l, lu in enumerate((3.9, 5.8)):
        make_box(coll, f"Int_Kitchen_LedFrm{k_l}", lu - 0.45, lu + 0.45, 3.30, 3.80, z1 - 0.032, z1 - GAP, MATS["white_trim"])
        make_box(coll, f"Int_Kitchen_LedLens{k_l}", lu - 0.40, lu + 0.40, 3.35, 3.75, z1 - 0.045, z1 - 0.034, MATS["lamp_opal"])
    # Kitchen Cleanup Checklist mounted on South kitchen tile wall (correct UV!)
    make_box(coll, "Int_Kitchen_ChartFrm", 3.45, 4.35, 1.135, 1.16, zk + 1.05, zk + 1.98, MATS["oak_dark"])
    make_textured_panel(
        coll, "Int_Kitchen_ChartFace",
        (4.32, 1.165, zk + 1.08), (3.48, 1.165, zk + 1.08),
        (3.48, 1.165, zk + 1.95), (4.32, 1.165, zk + 1.95),
        MATS["tex_kitchen"],
    )

    # 3. ADULT & YOUTH SUNDAY SCHOOL CLASSROOM (u in [2.35, 7.59], v in [-IN_V, -1.11])
    # Large Bible Study Whiteboard on East classroom wall (correct left-to-right UV!)
    make_box(coll, "Int_Class_WBFrm", 7.54, 7.59, -5.15, -2.15, z0 + 0.88, z0 + 2.08, MATS["steel"])
    make_textured_panel(
        coll, "Int_Class_WBFace",
        (7.535, -2.22, z0 + 0.94), (7.535, -5.08, z0 + 0.94),
        (7.535, -5.08, z0 + 2.02), (7.535, -2.22, z0 + 2.02),
        MATS["tex_whiteboard"],
    )
    # Two rows of seminar tables dressed w/ study Bibles & notebooks + baseboards + ceiling LED troffers (int_10!)
    for r, tu in enumerate((3.95, 5.65)):
        make_box(coll, f"Int_Class_Tbl{r}", tu - 0.36, tu + 0.36, -5.10, -2.10, z0 + 0.72, z0 + 0.76, MATS["oak"])
        for du in (tu - 0.30, tu + 0.30):
            for dv in (-5.00, -2.20):
                make_cyl(coll, f"Int_Class_TLeg{r}_{du:.1f}_{dv:.1f}", du, dv, z0, z0 + 0.715, 0.022, mat=MATS["wrought_iron"])
        for c, cv in enumerate((-4.55, -3.60, -2.65)):
            cu = tu - 0.72
            make_box(coll, f"Int_Class_Ch{r}_{c}_Seat", cu - 0.21, cu + 0.21, cv - 0.21, cv + 0.21, z0 + 0.42, z0 + 0.47, MATS["chair_blue"])
            make_box(coll, f"Int_Class_Ch{r}_{c}_Back", cu - 0.22, cu - 0.17, cv - 0.20, cv + 0.20, z0 + 0.475, z0 + 0.84, MATS["chair_blue"])
            for ldu in (-0.17, 0.17):
                for ldv in (-0.17, 0.17):
                    make_cyl(coll, f"Int_Class_ChLeg{r}_{c}_{ldu:+.1f}_{ldv:+.1f}", cu + ldu, cv + ldv, z0, z0 + 0.415, 0.014, mat=MATS["wrought_iron"])
            # Study Bible & open notebook on table in front of each seat
            make_box(coll, f"Int_Class_Bible{r}_{c}", tu - 0.14, tu + 0.06, cv - 0.14, cv + 0.04, z0 + 0.764, z0 + 0.80, MATS["book_red" if (r + c) % 2 == 0 else "book_blue"])
            make_box(coll, f"Int_Class_Pad{r}_{c}", tu + 0.09, tu + 0.26, cv - 0.10, cv + 0.14, z0 + 0.764, z0 + 0.778, MATS["ivory"])
    build_bookshelf(coll, "Int_Class_Shelf", 2.36, 2.74, -5.45, -2.45, z0, z0 + 1.80)
    make_box(coll, "Int_Class_BaseE", 7.575, 7.596, -IN_V + 0.04, -1.12, z0, z0 + 0.11, MATS["oak_dark"])
    make_box(coll, "Int_Class_BaseN", 4.22, 7.57, -1.125, -1.105, z0, z0 + 0.11, MATS["oak_dark"])
    for c_l, lu in enumerate((4.1, 6.1)):
        make_box(coll, f"Int_Class_LedFrm{c_l}", lu - 0.45, lu + 0.45, -3.85, -3.35, z1 - 0.032, z1 - GAP, MATS["white_trim"])
        make_box(coll, f"Int_Class_LedLens{c_l}", lu - 0.40, lu + 0.40, -3.80, -3.40, z1 - 0.045, z1 - 0.034, MATS["lamp_opal"])

    # 4. CHILDREN'S NURSERY & PLAYROOM (u in [7.75, IN_U], v in [1.11, IN_V])
    make_box(coll, "Int_Nursery_PlayRug", 9.60, 14.30, 2.15, 5.10, z0 + GAP, z0 + 0.020, MATS["rug_play"])
    # Storybook Noah's Ark & Rainbow Mural on East nursery wall (correct left-to-right UV!)
    make_box(coll, "Int_Nursery_MuralFrm", IN_U - 0.05, IN_U - 0.01, 1.80, 5.45, z0 + 0.65, z0 + 2.15, MATS["white_trim"])
    make_textured_panel(
        coll, "Int_Nursery_MuralFace",
        (IN_U - 0.055, 5.39, z0 + 0.70), (IN_U - 0.055, 1.86, z0 + 0.70),
        (IN_U - 0.055, 1.86, z0 + 2.10), (IN_U - 0.055, 5.39, z0 + 2.10),
        MATS["tex_nursery"],
    )
    # Toddler round activity table dressed w/ colorful stacking blocks & storybook + 4 colorful stools
    make_cyl(coll, "Int_Nursery_TblTop", 11.95, 3.65, z0 + 0.46, z0 + 0.50, 0.62, mat=MATS["oak"])
    make_cyl(coll, "Int_Nursery_TblLeg", 11.95, 3.65, z0 + 0.022, z0 + 0.455, 0.06, mat=MATS["oak_dark"])
    stool_mats = [MATS["book_red"], MATS["book_gold"], MATS["book_green"], MATS["book_blue"]]
    for b_i, (bu, bv, bh, bmat) in enumerate((
        (11.78, 3.55, 0.09, MATS["book_red"]), (11.92, 3.58, 0.13, MATS["book_blue"]),
        (11.86, 3.74, 0.09, MATS["book_gold"]), (12.16, 3.66, 0.04, MATS["book_green"]),
    )):
        make_box(coll, f"Int_Nursery_Block{b_i}", bu - 0.055, bu + 0.055, bv - 0.055, bv + 0.055, z0 + 0.504, z0 + 0.504 + bh, bmat)
    for i, (su, sv) in enumerate(((11.15, 3.65), (12.75, 3.65), (11.95, 2.85), (11.95, 4.45))):
        make_cyl(coll, f"Int_Nursery_Stool{i}", su, sv, z0 + 0.022, z0 + 0.30, 0.16, mat=stool_mats[i])
    # Open-slatted wooden toddler crib along North wall (clear of mural AND clear of Bay 5 North window -> reads cleanly as a crib!)
    make_box(coll, "Int_Nursery_CribMatt", 12.18, 13.42, 5.48, 6.20, z0 + 0.34, z0 + 0.46, MATS["linen_cream"])
    # Open slatted West & East ends + open slatted South front + 4 corner posts so crib reads unmistakably from every angle!
    for pu in (12.14, 13.46):
        for pv in (5.44, 6.24):
            make_box(coll, f"Int_Nursery_CribPost_{pu:.2f}_{pv:.2f}", pu - 0.025, pu + 0.025, pv - 0.025, pv + 0.025, z0, z0 + 1.04, MATS["oak"])
    for k in range(7):
        su = 12.26 + k * 0.18
        make_cyl(coll, f"Int_Nursery_CribBarF{k}", su, 5.44, z0 + 0.34, z0 + 0.98, 0.011, mat=MATS["oak"])
        make_cyl(coll, f"Int_Nursery_CribBarB{k}", su, 6.24, z0 + 0.34, z0 + 0.98, 0.011, mat=MATS["oak"])
    for k in range(4):
        sv = 5.56 + k * 0.18
        make_cyl(coll, f"Int_Nursery_CribBarW{k}", 12.14, sv, z0 + 0.34, z0 + 0.98, 0.011, mat=MATS["oak"])
        make_cyl(coll, f"Int_Nursery_CribBarE{k}", 13.46, sv, z0 + 0.34, z0 + 0.98, 0.011, mat=MATS["oak"])
    make_box(coll, "Int_Nursery_CribRailF", 12.17, 13.43, 5.415, 5.465, z0 + 0.985, z0 + 1.03, MATS["oak"])
    make_box(coll, "Int_Nursery_CribRailB", 12.17, 13.43, 6.215, 6.265, z0 + 0.985, z0 + 1.03, MATS["oak"])
    make_box(coll, "Int_Nursery_CribRailW", 12.115, 12.165, 5.47, 6.21, z0 + 0.985, z0 + 1.03, MATS["oak"])
    make_box(coll, "Int_Nursery_CribRailE", 13.435, 13.485, 5.47, 6.21, z0 + 0.985, z0 + 1.03, MATS["oak"])
    make_box(coll, "Int_Nursery_CribDeck", 12.17, 13.43, 5.47, 6.21, z0 + 0.29, z0 + 0.335, MATS["oak_dark"])
    # Articulated open wooden toy cubby unit + Nursery baseboards & 2 flush LED ceiling drums
    make_box(coll, "Int_Nursery_CubbyBack", 11.20, 14.40, 1.14, 1.17, z0, z0 + 0.88, MATS["oak_dark"])
    make_box(coll, "Int_Nursery_CubbyTop", 11.20, 14.40, 1.175, 1.54, z0 + 0.84, z0 + 0.88, MATS["oak"])
    make_box(coll, "Int_Nursery_CubbyMid", 11.24, 14.36, 1.175, 1.52, z0 + 0.42, z0 + 0.455, MATS["oak"])
    make_box(coll, "Int_Nursery_CubbyBot", 11.24, 14.36, 1.175, 1.52, z0, z0 + 0.04, MATS["oak"])
    for idx_c in range(5):
        cu = 11.20 + idx_c * 0.79
        make_box(coll, f"Int_Nursery_CubbyDivB{idx_c}", cu, cu + 0.036, 1.175, 1.53, z0 + 0.045, z0 + 0.415, MATS["oak"])
        make_box(coll, f"Int_Nursery_CubbyDivT{idx_c}", cu, cu + 0.036, 1.175, 1.53, z0 + 0.460, z0 + 0.835, MATS["oak"])
        if idx_c < 4:
            make_box(coll, f"Int_Nursery_BinBot{idx_c}", cu + 0.08, cu + 0.72, 1.21, 1.50, z0 + 0.045, z0 + 0.34, stool_mats[idx_c])
            make_box(coll, f"Int_Nursery_BinTop{idx_c}", cu + 0.08, cu + 0.72, 1.21, 1.50, z0 + 0.46, z0 + 0.74, stool_mats[(idx_c + 2) % 4])
    make_box(coll, "Int_Nursery_BaseE", IN_U - 0.025, IN_U - GAP, 1.14, IN_V - 0.04, z0, z0 + 0.11, MATS["white_trim"])
    make_box(coll, "Int_Nursery_BaseN", 10.42, IN_U - 0.03, IN_V - 0.025, IN_V - GAP, z0, z0 + 0.11, MATS["white_trim"])
    for n_l, lu in enumerate((10.6, 13.6)):
        make_cyl(coll, f"Int_Nursery_CeilRing{n_l}", lu, 3.65, z1 - 0.045, z1 - GAP, 0.22, mat=MATS["white_trim"])
        make_cyl(coll, f"Int_Nursery_CeilLens{n_l}", lu, 3.65, z1 - 0.075, z1 - 0.048, 0.19, mat=MATS["lamp_opal"])

    # 5. LOWER 4-WALL TILED ADA RESTROOM (u in [7.75, 11.84], v in [-IN_V, -1.11], Bay 5 South Frosted Window + tile above window!)
    build_tiled_ada_restroom(coll, "Int_LowerRestroom", 7.75, 11.84, -IN_V, -1.11, z0, z1, win_z1=1.18)

    # 6. FURNISHED LOWER SE CHURCH ARCHIVE, AV RACK & HOSPITALITY STORAGE ROOM (u in [12.00, IN_U], v in [-IN_V, -1.11], cut_02!)
    # Stocked heavy-duty steel storage rack along East wall (shelves inset cleanly inside posts -> 0 SAT!)
    for s_i in range(4):
        sz = z0 + 0.10 + s_i * 0.52
        make_box(coll, f"Int_Storage_Shelf{s_i}", 15.29, IN_U - 0.085, -5.56, -2.045, sz, sz + 0.035, MATS["steel"])
        if s_i < 3:
            for b_k in range(5):
                bv = -5.45 + b_k * 0.68
                make_box(coll, f"Int_Storage_Box{s_i}_{b_k}", 15.32, 15.79, bv, bv + 0.52, sz + 0.04, sz + 0.38,
                         MATS["linen_cream"] if (s_i + b_k) % 2 == 0 else MATS["oak"])
    for pu in (15.25, IN_U - 0.08):
        for pv in (-5.60, -3.80, -2.04):
            make_box(coll, f"Int_Storage_Post_{pu:.2f}_{pv:.2f}", pu, pu + 0.035, pv, pv + 0.035, z0, z0 + 1.85, MATS["wrought_iron"])
    # Rolling hospitality utility cart in center of SE storage room + church audio rack on West wall
    make_box(coll, "Int_Storage_CartBot", 13.13, 14.17, -4.07, -3.53, z0 + 0.18, z0 + 0.22, MATS["steel"])
    make_box(coll, "Int_Storage_CartTop", 13.05, 14.25, -4.15, -3.45, z0 + 0.82, z0 + 0.86, MATS["steel"])
    for cu in (13.10, 14.20):
        for cv in (-4.10, -3.50):
            make_cyl(coll, f"Int_Storage_CartLeg_{cu:.1f}_{cv:.1f}", cu, cv, z0, z0 + 0.815, 0.018, mat=MATS["wrought_iron"])
    make_box(coll, "Int_Storage_AVRack", 12.04, 12.64, -5.60, -4.75, z0, z0 + 1.78, MATS["ebony"])


def _add_interior_lighting(coll):
    """Balanced warm invisible Cycles area lights across every room (ZERO visible floating cards!)."""
    # Upper Main Worship Sanctuary (warm architectural downlights + chancel cross highlight)
    for idx, lu in enumerate((-8.5, -3.5, 1.5)):
        add_area_light(coll, f"Light_Sanctuary_{idx}", lu, 0.0, 5.20, 3.2, 4.4, 340.0, (1.0, 0.93, 0.82))
    add_area_light(coll, "Light_Chancel_Key", 5.6, 0.0, 5.30, 2.4, 4.2, 420.0, (1.0, 0.95, 0.86))
    # West Split-Foyer Narthex + NW Welcome Alcove warm fill (brightens Ministries board & desk in int_05!)
    add_area_light(coll, "Light_Narthex", -14.2, 0.0, 4.40, 2.2, 3.8, 260.0, (1.0, 0.94, 0.84))
    add_area_light(coll, "Light_Narthex_NW", -13.9, 4.1, 4.35, 1.8, 2.2, 185.0, (1.0, 0.96, 0.88))
    # Upper East Wing (Pastor's Study, Upper ADA Restroom, Choir Room, East Stair)
    add_area_light(coll, "Light_PastorStudy", 11.8, 3.6, 4.45, 2.2, 2.2, 200.0, (1.0, 0.96, 0.90))
    add_area_light(coll, "Light_UpperRestroom", 9.8, -3.6, 4.45, 1.4, 1.6, 155.0, (0.98, 0.98, 1.0))
    add_area_light(coll, "Light_ChoirRoom", 14.0, -3.6, 4.45, 1.6, 1.8, 145.0, (1.0, 0.95, 0.88))
    add_area_light(coll, "Light_EastHall", 11.5, 0.0, 4.45, 3.2, 1.1, 130.0, (1.0, 0.95, 0.88))
    # Lower Daylight Basement (Fellowship Hall, Warming Kitchen, Sunday School, Nursery, Lower Restroom)
    for idx, lu in enumerate((-8.6, -3.8, 0.2)):
        add_area_light(coll, f"Light_Fellowship_{idx}", lu, 0.0, 2.30, 2.8, 4.2, 210.0, (1.0, 0.95, 0.88))
    add_area_light(coll, "Light_Kitchen", 5.0, 3.6, 2.30, 2.4, 2.2, 220.0, (0.98, 0.99, 1.0))
    add_area_light(coll, "Light_Classroom", 5.0, -3.6, 2.30, 2.4, 2.2, 195.0, (1.0, 0.96, 0.90))
    add_area_light(coll, "Light_Nursery", 11.8, 3.6, 2.30, 2.6, 2.4, 210.0, (1.0, 0.96, 0.90))
    add_area_light(coll, "Light_LowerRestroom", 9.8, -3.6, 2.30, 1.4, 1.6, 155.0, (0.98, 0.98, 1.0))


def build_interior(coll):
    _build_structural_slabs_and_ceilings(coll)
    _build_split_foyer_narthex(coll)
    _build_main_worship_sanctuary(coll)
    _build_upper_east_wing(coll)
    _build_lower_fellowship_and_rooms(coll)
    _add_interior_lighting(coll)
