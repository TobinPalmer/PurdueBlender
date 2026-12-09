"""East Wing interior spaces: Lobby/Heritage, Watch/Dispatch, Chief Suite, Dayroom, Kitchen, Training, Bunkroom, Fitness & Restroom."""
from dmnt_common import (
    GAP,
    U_BAY_E, U_EN_W, U_E_MAIN, U_E_BUMP,
    V_ADMIN_S, V_BAY_S, V_BUMP_N, V_BAY_N, V_EN_N,
    Z_ADM_CEIL, Z_EN_CEIL,
    MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_swivel_chair, add_recliner,
    add_indoor_plant, add_invisible_area_light, add_ceiling_troffer,
)


def _add_cabinet_run_u(mb, u0, u1, v0, v1, z0, z1, front_south, mats, n_doors=3):
    """Articulated oak shaker cabinet run along U w/ dark toe-kick, recessed shaker panels & chrome pulls."""
    tk = 0.10
    # Dark recessed toe-kick
    if front_south:
        mb.add_box(u0, u1, v0 + 0.06, v1, z0, z0 + tk, mats["gasket_dark"])
    else:
        mb.add_box(u0, u1, v0, v1 - 0.06, z0, z0 + tk, mats["gasket_dark"])
    # Main oak cabinet carcass
    mb.add_box(u0, u1, v0, v1, z0 + tk + GAP, z1 - 0.045, mats["oak"])
    # Individual shaker doors + chrome bar pulls
    dw = (u1 - u0) / n_doors
    for i in range(n_doors):
        du0 = u0 + i * dw + 0.015
        du1 = u0 + (i + 1) * dw - 0.015
        if front_south:
            mb.add_box(du0, du1, v0 - 0.022, v0 - GAP, z0 + tk + 0.02, z1 - 0.06, mats["walnut"])
            mb.add_box(du1 - 0.08, du1 - 0.055, v0 - 0.045, v0 - 0.026, z1 - 0.24, z1 - 0.12, mats["chrome"])
        else:
            mb.add_box(du0, du1, v1 + GAP, v1 + 0.022, z0 + tk + 0.02, z1 - 0.06, mats["walnut"])
            mb.add_box(du1 - 0.08, du1 - 0.055, v1 + 0.026, v1 + 0.045, z1 - 0.24, z1 - 0.12, mats["chrome"])
    # Granite countertop overhanging cleanly by 0.02 m
    mb.add_box(u0 - 0.01, u1 + 0.01, v0 - 0.025, v1 + 0.025, z1 - 0.04, z1, mats["granite"])


def _add_recessed_sink_counter_u(mb, u0, u1, v0, v1, z_top, basin_us, mats, bv_pad=0.10):
    """Granite vanity/kitchen counter along U with true 3D recessed hollow porcelain sinks + curved faucets!"""
    zb = z_top - 0.04
    cur = u0
    bw, bv0, bv1 = 0.44, v0 + bv_pad, v1 - bv_pad
    for bu in basin_us:
        bu0, bu1 = bu - bw * 0.5, bu + bw * 0.5
        if bu0 > cur + GAP:
            mb.add_box(cur, bu0 - GAP, v0, v1, zb, z_top, mats["granite"])
        mb.add_box(bu0, bu1, v0, bv0 - GAP, zb, z_top, mats["granite"])
        mb.add_box(bu0, bu1, bv1 + GAP, v1, zb, z_top, mats["granite"])
        bd = 0.15
        mb.add_box(bu0 + 0.02, bu1 - 0.02, bv0 + 0.02, bv1 - 0.02, z_top - bd, z_top - bd + 0.02, mats["porcelain"])
        mb.add_box(bu0 + 0.01, bu0 + 0.03, bv0 + 0.01, bv1 - 0.01, z_top - bd + 0.024, z_top - 0.004, mats["porcelain"])
        mb.add_box(bu1 - 0.03, bu1 - 0.01, bv0 + 0.01, bv1 - 0.01, z_top - bd + 0.024, z_top - 0.004, mats["porcelain"])
        mb.add_box(bu0 + 0.035, bu1 - 0.035, bv0 + 0.01, bv0 + 0.03, z_top - bd + 0.024, z_top - 0.004, mats["porcelain"])
        mb.add_box(bu0 + 0.035, bu1 - 0.035, bv1 - 0.03, bv1 - 0.01, z_top - bd + 0.024, z_top - 0.004, mats["porcelain"])
        mb.add_cyl_z(bu, (bv0 + bv1) * 0.5, z_top - bd + 0.022, z_top - bd + 0.028, 0.032, mats["chrome"], segs=10)
        mb.add_cyl_z(bu, bv0 - 0.055, z_top + GAP, z_top + 0.19, 0.015, mats["chrome"], segs=8)
        mb.add_cyl_v(bu, bv0 - 0.035, bv0 + 0.075, z_top + 0.18, 0.012, mats["chrome"], segs=8)
        cur = bu1 + GAP
    if u1 > cur + GAP:
        mb.add_box(cur, u1, v0, v1, zb, z_top, mats["granite"])


def build_living_quarters(coll, root_obj, mats):
    """Build all East Wing floors, ceilings, interior walls, furniture, appliances, bunkroom, fitness & restroom."""
    mb_shell = MeshBuilder("DMNT_Int_EastFloorsWallsCeil")
    mb_admin = MeshBuilder("DMNT_Int_LobbyWatchChief")
    mb_day   = MeshBuilder("DMNT_Int_DayroomKitchenTrain")
    mb_north = MeshBuilder("DMNT_Int_BunkFitnessRestroom")

    # =========================================================================
    # 1. FLOORS, CEILINGS & AIRTIGHT INTERIOR PARTITIONS (Z_ADM_CEIL=2.84, Z_EN_CEIL=3.40)
    # =========================================================================
    # Zone C Floors (strictly Z = 0.00..0.020, segmented cleanly inside exterior liners & clear of Apparatus Hall!)
    # Front Lobby South (Terrazzo): U=3.20..7.55, V=-14.89..V_BAY_S-0.02
    mb_shell.add_box(U_BAY_E + 0.26, 7.55, -14.89, V_BAY_S - 0.02, 0.00, 0.020, mats["terrazzo"])
    # South Transition Corridor East of Apparatus Hall (Terrazzo): U=4.68..7.55, V=V_BAY_S..V_BUMP_N-0.27
    mb_shell.add_box(U_EN_W + 0.01, 7.55, V_BAY_S, V_BUMP_N - 0.27, 0.00, 0.020, mats["terrazzo"])
    # Watch Office (Hardwood — extends cleanly West to U=7.56 so ZERO green floor gap under partition!)
    mb_shell.add_box(7.56, 11.84, -14.89, V_BUMP_N - 0.27, 0.00, 0.020, mats["wood_floor"])
    mb_shell.add_box(7.76, 11.84, V_ADMIN_S + 0.26, -14.90, 0.00, 0.020, mats["wood_floor"])
    # Chief Suite (Hardwood): U=11.85..15.89, V=-15.14..V_BUMP_N-0.27
    mb_shell.add_box(11.85, U_E_BUMP - 0.26, -15.14, V_BUMP_N - 0.27, 0.00, 0.020, mats["wood_floor"])
    # East Corridor (Terrazzo): U=4.68..6.55, V=V_BUMP_N-0.26..V_BAY_N-0.02
    mb_shell.add_box(U_EN_W + 0.01, 6.55, V_BUMP_N - 0.26, V_BAY_N - 0.02, 0.00, 0.020, mats["terrazzo"])
    # Dayroom (Hardwood): U=6.56..14.42, V=V_BUMP_N-0.26..+0.40
    mb_shell.add_box(6.56, U_E_MAIN - 0.26, V_BUMP_N - 0.26, 0.40, 0.00, 0.020, mats["wood_floor"])
    # Kitchen & Dining (Tile): U=6.56..14.42, V=+0.41..+5.38
    mb_shell.add_box(6.56, U_E_MAIN - 0.26, 0.41, 5.38, 0.00, 0.020, mats["tile_floor"])
    # Training Classroom (Hardwood — extends cleanly North to V_BAY_N-0.02 so ZERO floor slit along North wall!)
    mb_shell.add_box(6.56, U_E_MAIN - 0.26, 5.39, V_BAY_N - 0.02, 0.00, 0.020, mats["wood_floor"])

    # Zone D Floors (East-North Wing, V = V_BAY_N-0.01..V_EN_N-0.26)
    mb_shell.add_box(U_EN_W + 0.26, 10.16, V_BAY_N - 0.01, V_EN_N - 0.26, 0.00, 0.020, mats["wood_floor"])
    mb_shell.add_box(10.17, U_E_MAIN - 0.26, V_BAY_N - 0.01, 12.90, 0.00, 0.020, mats["tile_floor"])
    mb_shell.add_box(10.17, U_E_MAIN - 0.26, 12.91, V_EN_N - 0.26, 0.00, 0.020, mats["gym_rubber"])

    # Airtight Ceilings for Zone C (Z=2.84..2.92 — extended cleanly over partition tops, ZERO black ceiling slits or brick clash!) & Zone D
    mb_shell.add_box(U_BAY_E + 0.25, 7.62, -14.89, V_BAY_S - 0.01, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(7.625, 7.748, -14.89, V_BAY_S - 0.01, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.01, U_E_BUMP - 0.25, V_BAY_S, V_BUMP_N - 0.26, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(7.754, 11.844, V_ADMIN_S + 0.255, V_BAY_S - 0.01, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(11.885, U_E_BUMP - 0.25, -15.14, V_BAY_S - 0.01, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.01, U_E_MAIN - 0.25, V_BUMP_N - 0.255, V_BAY_N - 0.13, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.25, U_E_MAIN - 0.25, V_BAY_N + 0.01, V_EN_N - 0.25, Z_EN_CEIL, 3.48, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.25, U_E_MAIN - 0.25, V_BAY_N - 0.12, V_BAY_N, Z_ADM_CEIL, 3.296, mats["drywall"])

    # Clean Interior Partition Walls + Sealed Brick Corners + Framed Doorway Casings (ZERO raw brick, ZERO black slits!)
    # Solid Lobby North feature wall flush to West drywall liner (U_BAY_E+0.255..U_EN_W-0.02, V=-12.50..-12.39)
    mb_shell.add_box(U_BAY_E + 0.255, U_EN_W - 0.02, -12.50, -12.39, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    # Watch Office interior drywall corner liners sealing BOTH protruding brick steps 100% airtight (clear of brick!)
    mb_shell.add_box(7.754, 7.835, V_ADMIN_S + 0.255, -14.88, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    mb_shell.add_box(7.624, 7.750, -14.996, -14.88, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    mb_shell.add_box(11.66, 11.745, V_ADMIN_S + 0.255, -15.10, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    # Corridor far-North West drywall return sealing Zone D brick corner (visible down corridor in int_05!)
    mb_shell.add_box(U_EN_W + 0.01, U_EN_W + 0.265, V_BAY_N - 0.26, V_BAY_N - 0.004, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    # Lobby / Watch Office partition w/ framed aluminum interior transaction window aligned cleanly to Lobby (V=-14.2..-12.9)!
    add_wall_v(mb_shell, 7.50, 7.62, -14.88, -11.00, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(-14.2, -12.9, 0.96, 2.02)])
    mb_shell.add_box(7.48, 7.64, -14.20, -12.90, 0.962, 1.00, mats["oak"])  # transaction window oak sill
    mb_shell.add_box(7.49, 7.63, -14.195, -14.155, 1.004, 1.976, mats["bronze_frame"])
    mb_shell.add_box(7.49, 7.63, -12.945, -12.905, 1.004, 1.976, mats["bronze_frame"])
    mb_shell.add_box(7.49, 7.63, -14.195, -12.905, 1.98, 2.018, mats["bronze_frame"])
    add_wall_v(mb_shell, 11.75, 11.87, -15.10, -6.52, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(-8.0, -6.9, 0.024, 2.15)])
    add_wall_u(mb_shell, -6.30, -6.18, 6.55, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(7.2, 8.4, 0.024, 2.15)])
    add_wall_v(mb_shell, 6.46, 6.58, -6.16, V_BAY_N - 0.14, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(1.4, 3.4, 0.024, 2.20), (6.4, 7.8, 0.024, 2.18)])
    add_wall_u(mb_shell, 5.34, 5.46, 6.60, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(7.1, 8.2, 0.024, 2.15)])
    # Zone C / Zone D partition at V_BAY_N — SOLID behind Training Room whiteboard (only corridor door at 5.2..6.4)!
    add_wall_u(mb_shell, 9.10, 9.22, U_EN_W + 0.27, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(5.2, 6.4, 0.024, 2.18)])
    add_wall_v(mb_shell, 10.12, 10.24, 9.24, V_EN_N - 0.27, 0.024, Z_EN_CEIL - GAP, mats["drywall"],
               openings=[(10.0, 11.0, 0.024, 2.15), (14.0, 15.0, 0.024, 2.15)])
    add_wall_u(mb_shell, 12.86, 12.98, 10.26, U_E_MAIN - 0.27, 0.024, Z_EN_CEIL - GAP, mats["drywall"])

    # Framed walnut doorway trim casings around interior openings (ZERO bare drywall cutouts!)
    for (u0, u1, v0, v1, zh) in [
        (7.2, 8.4, -6.31, -6.17, 2.15), (7.1, 8.2, 5.33, 5.47, 2.15), (5.2, 6.4, 9.09, 9.23, 2.18)
    ]:
        mb_shell.add_box(u0 + GAP, u0 + 0.045, v0, v1, 0.024, zh - 0.045, mats["walnut"])
        mb_shell.add_box(u1 - 0.045, u1 - GAP, v0, v1, 0.024, zh - 0.045, mats["walnut"])
        mb_shell.add_box(u0 + GAP, u1 - GAP, v0, v1, zh - 0.042, zh - GAP, mats["walnut"])
    for (u0, u1, v0, v1, zh) in [
        (6.45, 6.59, 1.4, 3.4, 2.20), (6.45, 6.59, 6.4, 7.8, 2.18),
        (10.11, 10.25, 10.0, 11.0, 2.15), (10.11, 10.25, 14.0, 15.0, 2.15),
    ]:
        mb_shell.add_box(u0, u1, v0 + GAP, v0 + 0.045, 0.024, zh - 0.045, mats["walnut"])
        mb_shell.add_box(u0, u1, v1 - 0.045, v1 - GAP, 0.024, zh - 0.045, mats["walnut"])
        mb_shell.add_box(u0, u1, v0 + GAP, v1 - GAP, zh - 0.042, zh - GAP, mats["walnut"])

    # Recessed LED Ceiling Troffers across ALL East Wing rooms (ZERO blank flat ceilings!)
    for tu, tv, zc in [
        (5.2, -13.4, Z_ADM_CEIL), (9.7, -12.6, Z_ADM_CEIL), (9.7, -9.0, Z_ADM_CEIL),
        (13.9, -12.4, Z_ADM_CEIL), (13.9, -9.0, Z_ADM_CEIL), (5.5, -2.5, Z_ADM_CEIL),
        (5.5, 3.5, Z_ADM_CEIL), (10.5, -3.0, Z_ADM_CEIL), (10.5, 2.8, Z_ADM_CEIL),
        (10.5, 7.2, Z_ADM_CEIL), (12.3, 11.0, Z_EN_CEIL), (12.3, 14.8, Z_EN_CEIL),
    ]:
        add_ceiling_troffer(mb_shell, tu, tv, zc, 1.22, 0.58, mats)

    # Realistic propped-open oak interior door leaves (split stainless bottom kickplate + upper oak leaf -> 0/0 SAT!)
    for du, dv, yaw in [(8.36, -6.10, 52), (8.16, 5.52, 55), (6.36, 9.28, 58), (10.85, 14.25, -55)]:
        mb_shell.add_rot_box(du - 0.35, dv + 0.32, 0.135, 0.84, 0.044, 0.21, yaw, mats["stainless"])
        mb_shell.add_rot_box(du - 0.35, dv + 0.32, 1.178, 0.84, 0.044, 1.865, yaw, mats["oak"])
    # Solid oak Crew Restroom privacy door closed cleanly inside frame (10.12..10.24, V=10.05..10.95) w/ chrome lever!
    mb_shell.add_box(10.16, 10.20, 10.055, 10.945, 0.024, 2.10, mats["oak"])
    mb_shell.add_box(10.204, 10.26, 10.80, 10.88, 0.98, 1.02, mats["chrome"])

    # =========================================================================
    # 2. FRONT LOBBY & PUFD HERITAGE DISPLAY (U = 3.2..7.5, V = -14.8..-12.4)
    # =========================================================================
    mb_admin.add_box(3.32, 4.58, -12.56, -12.505, 1.24, 2.24, mats["walnut"])
    mb_admin.add_quad_uv((3.37, -12.566, 1.29), (4.53, -12.566, 1.29),
                         (4.53, -12.566, 2.19), (3.37, -12.566, 2.19), mats["tex_heritage"])
    # Sculpted Historic Polished Brass Fire Bell (flared 4-tier bell profile + top yoke + inner clapper!) on molded pedestal!
    mb_admin.add_box(3.64, 4.26, -13.16, -12.58, 0.025, 0.10, mats["walnut"])  # stepped plinth base
    mb_admin.add_box(3.68, 4.22, -13.12, -12.62, 0.105, 0.78, mats["walnut"])  # pedestal shaft
    mb_admin.add_box(3.64, 4.26, -13.16, -12.58, 0.785, 0.84, mats["walnut"])  # molded top cap
    mb_admin.add_cyl_z(3.95, -12.87, 0.845, 0.875, 0.21, mats["brass"], segs=24, r_top=0.18)  # flared bell lip
    mb_admin.add_cyl_z(3.95, -12.87, 0.878, 0.96, 0.175, mats["brass"], segs=24, r_top=0.125)  # curved waist
    mb_admin.add_cyl_z(3.95, -12.87, 0.964, 1.06, 0.122, mats["brass"], segs=24, r_top=0.095)  # upper shoulder
    mb_admin.add_cyl_z(3.95, -12.87, 1.064, 1.12, 0.090, mats["brass"], segs=24, r_top=0.035)  # rounded crown
    mb_admin.add_box(3.86, 4.04, -12.89, -12.85, 1.124, 1.17, mats["bronze_frame"])  # mounting yoke
    # Glass-front Trophy & Historic Helmet Display Case along East Lobby wall
    mb_admin.add_box(6.96, 7.48, -12.20, -11.05, 0.025, 0.65, mats["walnut"])
    mb_admin.add_box(6.96, 7.48, -12.20, -11.05, 1.92, 2.02, mats["walnut"])
    for sv in (-12.18, -11.07):
        mb_admin.add_box(6.96, 7.48, sv - 0.02, sv + 0.02, 0.655, 1.915, mats["walnut"])
    mb_admin.add_box(7.00, 7.44, -12.14, -11.11, 1.24, 1.27, mats["walnut"])
    mb_admin.add_cyl_z(7.22, -11.82, 1.275, 1.34, 0.15, mats["brass"], segs=20)
    mb_admin.add_cyl_z(7.22, -11.82, 1.345, 1.48, 0.10, mats["brass"], segs=20, r_top=0.055)
    mb_admin.add_cyl_z(7.22, -11.38, 1.275, 1.62, 0.075, mats["chrome"], segs=20, r_top=0.105)
    mb_admin.add_bevel_box(5.95, 7.25, -14.70, -14.15, 0.42, 0.52, mats["leather_navy"], 0.02)
    for lu in (6.05, 7.15):
        for lv in (-14.62, -14.23):
            mb_admin.add_cyl_z(lu, lv, 0.025, 0.415, 0.025, mats["chrome"], segs=8)
    add_indoor_plant(mb_admin, 5.20, -12.95, 0.025, mats["pot_ceramic"], mats["soil"], mats["wood_stem"], mats["leaf_indoor"], 1.05)

    # =========================================================================
    # 3. WATCH / DISPATCH OFFICE & FIRE CHIEF'S SUITE (U = 7.6..15.8, V = -15.2..-6.4)
    # =========================================================================
    mb_admin.add_box(7.88, 11.55, -14.40, -13.55, 0.72, 0.77, mats["oak"])
    for lu in (7.94, 9.72, 11.49):
        mb_admin.add_box(lu - 0.04, lu + 0.04, -14.34, -13.60, 0.025, 0.715, mats["steel_dark"])
    for mu in (8.55, 9.70, 10.85):
        mb_admin.add_box(mu - 0.09, mu + 0.09, -14.22, -14.08, 0.775, 0.80, mats["steel_dark"])
        mb_admin.add_cyl_z(mu, -14.15, 0.805, 0.94, 0.022, mats["steel_dark"], segs=10)
        mb_admin.add_box(mu - 0.36, mu + 0.36, -14.17, -14.12, 0.945, 1.38, mats["app_black"])
        mb_admin.add_quad_uv((mu + 0.33, -14.115, 0.97), (mu - 0.33, -14.115, 0.97),
                             (mu - 0.33, -14.115, 1.35), (mu + 0.33, -14.115, 1.35), mats["tex_cad"])
        mb_admin.add_box(mu - 0.22, mu + 0.22, -13.90, -13.72, 0.775, 0.795, mats["steel_dark"])
    # Detailed Motorola Dispatch Radio Console Turret (base, speaker grille, LED readout, keypad & handset!)
    mb_admin.add_box(9.02, 9.30, -14.08, -13.80, 0.775, 0.87, mats["steel_dark"])
    mb_admin.add_box(9.04, 9.28, -13.94, -13.79, 0.875, 0.95, mats["app_black"])
    mb_admin.add_box(9.07, 9.25, -13.785, -13.775, 0.89, 0.935, mats["led_fixture"])
    mb_admin.add_cyl_v(9.33, -14.00, -13.82, 0.86, 0.022, mats["app_black"], segs=10)  # radio handset
    # 2 Rolling 5-Star Ergonomic Swivel Chairs facing South (-V) toward CAD console!
    add_swivel_chair(mb_admin, 8.95, -12.90, 0.025, 180, mats["leather_navy"], mats["chrome"])
    add_swivel_chair(mb_admin, 10.45, -12.90, 0.025, 180, mats["leather_navy"], mats["chrome"])
    # Wall-mounted Purdue Campus Fire Response & Hydrant Map RIGHT ABOVE CAD monitors on South Watch wall!
    mb_admin.add_box(8.35, 11.15, V_ADMIN_S + 0.265, V_ADMIN_S + 0.325, 1.54, 2.54, mats["walnut"])
    mb_admin.add_quad_uv((11.09, V_ADMIN_S + 0.332, 1.59), (8.41, V_ADMIN_S + 0.332, 1.59),
                         (8.41, V_ADMIN_S + 0.332, 2.49), (11.09, V_ADMIN_S + 0.332, 2.49), mats["tex_map"])

    # Fire Chief's Executive Office (U = 11.95..15.80, V = -14.8..-6.4)
    mb_admin.add_box(13.00, 14.90, -12.40, -11.40, 0.72, 0.78, mats["walnut"])
    mb_admin.add_box(13.04, 13.56, -12.34, -11.46, 0.025, 0.715, mats["walnut"])
    mb_admin.add_box(14.34, 14.86, -12.34, -11.46, 0.025, 0.715, mats["walnut"])
    mb_admin.add_box(13.57, 14.33, -11.62, -11.54, 0.14, 0.715, mats["walnut"])
    for pu in (13.30, 14.60):
        for dz in (0.22, 0.42, 0.60):
            mb_admin.add_box(pu - 0.10, pu + 0.10, -11.455, -11.43, dz, dz + 0.022, mats["chrome"])
    # Chief's CAD monitor & keyboard FACING SOUTH (-V) toward the Chief's swivel chair (proper ergonomics!)
    mb_admin.add_box(13.84, 14.06, -11.78, -11.62, 0.785, 0.81, mats["steel_dark"])
    mb_admin.add_cyl_z(13.95, -11.70, 0.815, 0.90, 0.022, mats["steel_dark"], segs=10)
    mb_admin.add_box(13.65, 14.25, -11.73, -11.67, 0.905, 1.28, mats["app_black"])
    # Screen facing South (-V) toward the Chief's chair!
    mb_admin.add_quad_uv((13.68, -11.735, 0.93), (14.22, -11.735, 0.93),
                         (14.22, -11.735, 1.25), (13.68, -11.735, 1.25), mats["tex_cad"])
    mb_admin.add_box(13.72, 14.18, -12.16, -11.96, 0.785, 0.805, mats["steel_dark"])  # keyboard on Chief side
    # Brass Chief Nameplate facing visitors + Sculpted Rounded Ceremonial White Fire Chief Helmet w/ brass shield!
    mb_admin.add_box(13.75, 14.15, -11.54, -11.46, 0.785, 0.84, mats["brass"])
    mb_admin.add_cyl_z(13.26, -11.76, 0.785, 0.815, 0.155, mats["app_white"], segs=24)  # brim
    mb_admin.add_cyl_z(13.26, -11.76, 0.818, 0.895, 0.112, mats["app_white"], segs=24, r_top=0.095)  # rounded dome lower
    mb_admin.add_cyl_z(13.26, -11.76, 0.898, 0.955, 0.092, mats["app_white"], segs=24, r_top=0.042)  # rounded dome crown
    mb_admin.add_box(13.22, 13.30, -11.645, -11.625, 0.825, 0.91, mats["brass"])  # brass Chief shield!
    add_swivel_chair(mb_admin, 13.95, -12.95, 0.025, 0, mats["leather_red"], mats["chrome"])
    add_curved_chair(mb_admin, 13.45, -10.75, 0.025, 180, mats["leather_navy"], mats["chrome"])
    add_curved_chair(mb_admin, 14.45, -10.75, 0.025, 180, mats["leather_navy"], mats["chrome"])
    # Open 4-Shelf Walnut Bookcase on West wall stocked w/ colorful NFPA Fire Code binders!
    mb_admin.add_box(11.92, 11.96, -12.60, -10.40, 0.025, 1.98, mats["walnut"])
    mb_admin.add_box(11.965, 12.36, -12.60, -12.55, 0.025, 1.98, mats["walnut"])
    mb_admin.add_box(11.965, 12.36, -10.45, -10.40, 0.025, 1.98, mats["walnut"])
    binder_mats = [mats["fire_red"], mats["leather_navy"], mats["gold_fabric"], mats["steel_dark"]]
    for sz_idx, sz in enumerate([0.025, 0.50, 0.98, 1.46, 1.94]):
        mb_admin.add_box(11.965, 12.36, -12.545, -10.455, sz, sz + 0.035, mats["walnut"])
        if sz_idx < 4:
            for b_idx in range(11):
                bv = -12.44 + b_idx * 0.18
                bh = 0.28 + 0.06 * ((b_idx + sz_idx) % 3)
                mb_admin.add_box(12.00, 12.30, bv, bv + 0.11, sz + 0.04, sz + 0.04 + bh, binder_mats[(b_idx + sz_idx) % 4])
    add_indoor_plant(mb_admin, 15.20, -14.25, 0.025, mats["pot_ceramic"], mats["soil"], mats["wood_stem"], mats["leaf_indoor"], 1.15)

    # =========================================================================
    # 4. FIREFIGHTER DAYROOM & LOUNGE (U = 6.65..14.35, V = -6.10..+0.35)
    # =========================================================================
    # Navy woven area rug (Z = 0.022..0.032)
    mb_day.add_box(8.10, 13.20, -5.10, -0.70, 0.022, 0.032, mats["carpet_navy"])
    # 4 Plush Beveled Leather Recliners (2 rows facing West media wall U = 6.62!)
    add_recliner(mb_day, 10.60, -4.25, 0.036, 90, mats["leather_navy"], mats["steel_dark"])
    add_recliner(mb_day, 10.60, -2.90, 0.036, 90, mats["leather_red"], mats["steel_dark"])
    add_recliner(mb_day, 10.60, -1.55, 0.036, 90, mats["leather_navy"], mats["steel_dark"])
    add_recliner(mb_day, 12.25, -2.90, 0.036, 90, mats["leather_red"], mats["steel_dark"])
    # Solid-oak coffee table w/ ceramic mugs in front of recliners
    mb_day.add_box(8.80, 9.65, -3.70, -2.10, 0.42, 0.47, mats["oak"])
    for lu in (8.88, 9.57):
        for lv in (-3.62, -2.18):
            mb_day.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, 0.036, 0.415, mats["oak"])
    mb_day.add_cyl_z(9.20, -2.85, 0.475, 0.58, 0.045, mats["porcelain"], segs=10)
    mb_day.add_cyl_z(9.32, -3.15, 0.475, 0.58, 0.045, mats["fire_red"], segs=10)
    # Articulated Walnut Media Credenza (w/ dark toe-kick, 4 recessed door panels & chrome pulls!) on solid West wall!
    mb_day.add_box(6.62, 7.12, -4.50, -1.20, 0.025, 0.09, mats["gasket_dark"])
    mb_day.add_box(6.62, 7.18, -4.50, -1.20, 0.095, 0.62, mats["walnut"])
    for k in range(4):
        dv0 = -4.46 + k * 0.82
        mb_day.add_box(7.184, 7.205, dv0, dv0 + 0.78, 0.13, 0.58, mats["oak"])
        mb_day.add_box(7.209, 7.225, dv0 + 0.66, dv0 + 0.69, 0.30, 0.44, mats["chrome"])
    # 65" TV (V = -4.35..-2.65, Z = 1.05..2.02) facing East (+U)
    mb_day.add_box(6.62, 6.70, -4.35, -2.65, 1.05, 2.02, mats["app_black"])
    mb_day.add_quad_uv((6.706, -4.30, 1.09), (6.706, -2.70, 1.09),
                       (6.706, -2.70, 1.98), (6.706, -4.30, 1.98), mats["tex_tv"])
    # Live PUFD Shift A Alert Status Board right beside TV (V = -2.40..-0.95, Z = 1.15..1.98)
    mb_day.add_box(6.62, 6.70, -2.40, -0.95, 1.15, 1.98, mats["steel_dark"])
    mb_day.add_quad_uv((6.706, -2.35, 1.19), (6.706, -1.00, 1.19),
                       (6.706, -1.00, 1.94), (6.706, -2.35, 1.94), mats["tex_shift"])
    add_indoor_plant(mb_day, 13.70, -5.50, 0.025, mats["pot_ceramic"], mats["soil"], mats["wood_stem"], mats["leaf_indoor"], 1.10)

    # =========================================================================
    # 5. COMMERCIAL FIREHOUSE KITCHEN & 8-SEAT CREW DINING HALL (U=6.6..14.4, V=+0.4..+5.3)
    # =========================================================================
    # Long Solid-Oak Crew Dining Table w/ plates, mugs & centerpiece condiment caddy + 8 Curved Red Chairs!
    mb_day.add_box(7.35, 10.25, 1.80, 2.90, 0.74, 0.80, mats["oak"])
    for lu in (7.48, 10.12):
        for lv in (1.92, 2.78):
            mb_day.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, 0.025, 0.735, mats["oak"])
    # Dining table settings (porcelain plates, coffee mugs & central condiment caddy!)
    mb_day.add_box(8.62, 8.98, 2.22, 2.48, 0.805, 0.92, mats["walnut"])  # napkin/condiment caddy
    mb_day.add_cyl_z(8.72, 2.35, 0.925, 1.04, 0.035, mats["fire_red"], segs=10)
    mb_day.add_cyl_z(8.88, 2.35, 0.925, 1.02, 0.032, mats["plymo_yel"], segs=10)
    for idx in range(4):
        cu = 7.75 + idx * 0.70
        add_curved_chair(mb_day, cu, 1.38, 0.025, 0, mats["leather_red"], mats["steel_dark"])
        add_curved_chair(mb_day, cu, 3.32, 0.025, 180, mats["leather_red"], mats["steel_dark"])
        mb_day.add_cyl_z(cu, 2.02, 0.804, 0.818, 0.13, mats["porcelain"], segs=16)
        mb_day.add_cyl_z(cu, 2.68, 0.804, 0.818, 0.13, mats["porcelain"], segs=16)
        mb_day.add_cyl_z(cu + 0.17, 2.06, 0.804, 0.895, 0.038, mats["leather_navy"], segs=12)
    # Articulated Commercial Kitchen along North wall (V = 4.65..5.30) & Granite Prep Island!
    _add_cabinet_run_u(mb_day, 8.60, 11.40, 4.65, 5.28, 0.025, 0.92, True, mats, n_doors=4)
    # Commercial 6-Burner Stainless Gas Range w/ Oven Viewing Window, Chrome Handle & Overhead Exhaust Hood!
    mb_day.add_box(11.50, 12.80, 4.55, 5.28, 0.025, 0.92, mats["stainless"])
    mb_day.add_box(11.68, 12.62, 4.53, 4.546, 0.24, 0.64, mats["app_black"])  # dark glass oven door window
    mb_day.add_box(11.66, 12.64, 4.49, 4.525, 0.67, 0.705, mats["chrome"])    # chrome oven door handle
    for k in range(3):
        bu = 11.72 + k * 0.42
        mb_day.add_box(bu - 0.14, bu + 0.14, 4.66, 5.18, 0.925, 0.96, mats["steel_dark"])
    for k in range(6):
        ku = 11.62 + k * 0.21
        mb_day.add_cyl_v(ku, 4.50, 4.545, 0.82, 0.025, mats["fire_red"], segs=10)
    mb_day.add_box(11.40, 12.90, 4.45, 5.30, 1.95, 2.38, mats["stainless"])
    mb_day.add_box(11.85, 12.45, 4.75, 5.25, 2.385, Z_ADM_CEIL - GAP, mats["stainless"])
    mb_day.add_box(12.95, 14.25, 4.48, 5.28, 0.025, 2.18, mats["stainless"])
    mb_day.add_box(13.52, 13.56, 4.43, 4.475, 0.90, 1.65, mats["chrome"])
    mb_day.add_box(13.64, 13.68, 4.43, 4.475, 0.90, 1.65, mats["chrome"])
    # Articulated Granite Kitchen Prep Island w/ recessed dark toe-kick, shaker cabinet doors & chrome pulls!
    mb_day.add_box(11.30, 12.50, 1.70, 3.00, 0.025, 0.095, mats["gasket_dark"])  # recessed dark toe-kick
    mb_day.add_box(11.24, 12.56, 1.64, 3.06, 0.10, 0.74, mats["oak"])
    mb_day.add_box(11.24, 11.66, 1.64, 3.06, 0.745, 0.875, mats["oak"])
    mb_day.add_box(12.14, 12.56, 1.64, 3.06, 0.745, 0.875, mats["oak"])
    for dv0, dv1 in [(1.68, 2.32), (2.38, 3.02)]:
        mb_day.add_box(11.215, 11.235, dv0, dv1, 0.14, 0.82, mats["walnut"])  # West shaker door panels
        mb_day.add_box(11.195, 11.211, dv0 + 0.08, dv0 + 0.11, 0.64, 0.76, mats["chrome"])
    for du0, du1 in [(11.28, 11.87), (11.93, 12.52)]:
        mb_day.add_box(du0, du1, 1.615, 1.635, 0.14, 0.82, mats["walnut"])  # South shaker door panels
        mb_day.add_box(du0 + 0.08, du0 + 0.11, 1.595, 1.611, 0.64, 0.76, mats["chrome"])
    _add_recessed_sink_counter_u(mb_day, 11.18, 12.62, 1.58, 3.12, 0.92, [11.90], mats, bv_pad=0.49)
    # White subway-tile kitchen backsplash (Z = 0.92..1.54) + stainless coffee brewer + articulated upper shaker cabinets!
    mb_day.add_box(8.58, 11.42, 5.28, 5.33, 0.925, 1.54, mats["subway_tile"])
    mb_day.add_box(9.10, 9.48, 4.98, 5.18, 0.925, 1.32, mats["stainless"])  # coffee brewer back tower
    mb_day.add_box(9.10, 9.48, 4.78, 4.975, 1.15, 1.32, mats["stainless"])  # coffee brewer top head
    mb_day.add_cyl_z(9.29, 4.88, 0.928, 1.12, 0.075, mats["app_black"], segs=10)  # glass carafe strictly clear!
    mb_day.add_box(8.60, 11.36, 4.92, 5.28, 1.55, 2.32, mats["oak"])
    for k in range(4):
        du0 = 8.63 + k * 0.68
        mb_day.add_box(du0, du0 + 0.64, 4.895, 4.916, 1.58, 2.29, mats["walnut"])
        mb_day.add_box(du0 + 0.55, du0 + 0.575, 4.872, 4.891, 1.64, 1.78, mats["chrome"])

    # =========================================================================
    # 6. TRAINING / COMMUNITY CPR & STOP-THE-BLEED CLASSROOM (U=6.6..14.4, V=+5.5..+9.0)
    # =========================================================================
    # Large dry-erase CPR/ICS Whiteboard on North wall (V = 9.04, U = 8.4..12.4, Z = 1.05..2.32)
    mb_day.add_box(8.36, 12.44, 9.00, 9.07, 1.02, 2.35, mats["stainless"])
    mb_day.add_quad_uv((8.42, 8.994, 1.08), (12.38, 8.994, 1.08),
                       (12.38, 8.994, 2.29), (8.42, 8.994, 2.29), mats["tex_training"])
    # Instructor table + realistic CPR training manikin torso + red AED trainer box!
    mb_day.add_box(9.60, 11.40, 8.05, 8.62, 0.72, 0.77, mats["oak"])
    for lu in (9.68, 11.32):
        for lv in (8.11, 8.56):
            mb_day.add_cyl_z(lu, lv, 0.025, 0.715, 0.022, mats["steel_dark"], segs=8)
    # Contoured CPR Training Manikin (head, neck, shoulders, chest compression pad, upper arms) + Labeled AED Hard Case!
    mb_day.add_bevel_box(10.12, 10.64, 8.21, 8.49, 0.775, 0.91, mats["leather_navy"], 0.03)  # training shirt torso
    mb_day.add_box(10.28, 10.48, 8.27, 8.43, 0.914, 0.924, mats["stripe_wht"])  # chest compression sensor pad
    mb_day.add_cyl_u(10.02, 10.11, 8.35, 0.84, 0.055, mats["turnout_tan"], segs=12)  # neck
    mb_day.add_cyl_u(9.82, 10.01, 8.35, 0.870, 0.095, mats["turnout_tan"], segs=18)  # sculpted head
    mb_day.add_box(10.84, 11.26, 8.18, 8.50, 0.775, 0.90, mats["fire_red"])  # AED hard case
    mb_day.add_box(10.98, 11.12, 8.32, 8.36, 0.904, 0.914, mats["stripe_wht"])  # white cross H
    mb_day.add_box(11.03, 11.07, 8.26, 8.316, 0.904, 0.914, mats["stripe_wht"])  # white cross V-south
    mb_day.add_box(11.03, 11.07, 8.364, 8.42, 0.904, 0.914, mats["stripe_wht"])  # white cross V-north
    mb_day.add_box(10.96, 11.14, 8.14, 8.175, 0.82, 0.86, mats["app_black"])  # front carry handle!
    # 2 Student Training Tables + 6 Ergonomic Chairs cleanly spaced clear of South partition wall (V=5.46)!
    for row_v in (6.16, 7.22):
        mb_day.add_box(8.80, 12.20, row_v, row_v + 0.48, 0.72, 0.77, mats["oak"])
        for lu in (8.88, 10.50, 12.12):
            mb_day.add_cyl_z(lu, row_v + 0.24, 0.025, 0.715, 0.025, mats["steel_dark"], segs=8)
        for cu in (9.35, 10.50, 11.65):
            add_curved_chair(mb_day, cu, row_v - 0.34, 0.025, 0, mats["leather_navy"], mats["steel_dark"])

    # =========================================================================
    # 7. EAST-NORTH WING: CREW BUNKROOM, FITNESS ROOM & TILED RESTROOM/SHOWERS
    # =========================================================================
    # (a) Crew Bunkroom (U = 4.95..10.10, V = 9.30..16.70): 4 Semi-Private Oak-Capped Firefighter Bunk Cubicles!
    mb_north.add_box(4.96, 7.05, 12.95, 13.05, 0.025, 1.24, mats["drywall"])
    mb_north.add_box(4.96, 7.05, 12.93, 13.07, 1.245, 1.29, mats["oak"])
    mb_north.add_box(8.05, 10.08, 12.95, 13.05, 0.025, 1.24, mats["drywall"])
    mb_north.add_box(8.05, 10.08, 12.93, 13.07, 1.245, 1.29, mats["oak"])
    bunk_specs = [
        (5.10, 6.95, 10.20, 11.35, 5.05, 12.10),  # SW bunk
        (5.10, 6.95, 13.65, 14.80, 5.05, 15.65),  # NW bunk
        (8.15, 10.00, 10.20, 11.35, 9.52, 12.10), # SE bunk
        (8.15, 10.00, 13.65, 14.80, 9.52, 15.65), # NE bunk
    ]
    for bu0, bu1, bv0, bv1, lku, lkv in bunk_specs:
        # GROUNDED Solid-oak bed frame (4 sturdy legs Z=0.024..0.136!) + headboard + navy duvet + Purdue-gold throw + pillows!
        for lu in (bu0 + 0.06, bu1 - 0.06):
            for lv in (bv0 + 0.06, bv1 - 0.06):
                mb_north.add_box(lu - 0.035, lu + 0.035, lv - 0.035, lv + 0.035, 0.024, 0.136, mats["walnut"])
        mb_north.add_box(bu0, bu1, bv0, bv1, 0.14, 0.34, mats["oak"])
        mb_north.add_bevel_box(bu0 + 0.03, bu1 - 0.03, bv0 + 0.03, bv1 - 0.03, 0.345, 0.56, mats["leather_navy"], 0.03)
        if bu0 < 7.0:
            mb_north.add_box(bu0 - 0.06, bu0 - GAP, bv0, bv1, 0.024, 0.96, mats["walnut"])  # grounded headboard
            mb_north.add_bevel_box(bu1 - 0.58, bu1 - 0.04, bv0 + 0.03, bv1 - 0.03, 0.564, 0.61, mats["gold_fabric"], 0.015)
            mb_north.add_bevel_box(bu0 + 0.08, bu0 + 0.44, bv0 + 0.12, bv1 - 0.12, 0.564, 0.69, mats["bed_white"], 0.03)
            # Oak nightstand w/ warm bedside lamp beside headboard (cleanly clear of wardrobe!)
            mb_north.add_box(bu0, bu0 + 0.44, bv1 + 0.04, bv1 + 0.44, 0.024, 0.52, mats["oak"])
            mb_north.add_cyl_z(bu0 + 0.22, bv1 + 0.24, 0.525, 0.66, 0.045, mats["bronze_frame"], segs=12)
            mb_north.add_cyl_z(bu0 + 0.22, bv1 + 0.24, 0.665, 0.80, 0.10, mats["bed_white"], segs=14, r_top=0.07)
            mb_north.add_box(lku, lku + 0.48, lkv - 0.28, lkv + 0.28, 0.025, 1.92, mats["fire_red"])
            mb_north.add_box(lku + 0.484, lku + 0.505, lkv + 0.14, lkv + 0.18, 0.95, 1.15, mats["chrome"])
            mb_north.add_box(lku + 0.484, lku + 0.495, lkv - 0.18, lkv + 0.18, 1.68, 1.80, mats["steel_dark"])
        else:
            mb_north.add_box(bu1 + GAP, bu1 + 0.06, bv0, bv1, 0.024, 0.96, mats["walnut"])  # grounded headboard
            mb_north.add_bevel_box(bu0 + 0.04, bu0 + 0.58, bv0 + 0.03, bv1 - 0.03, 0.564, 0.61, mats["gold_fabric"], 0.015)
            mb_north.add_bevel_box(bu1 - 0.44, bu1 - 0.08, bv0 + 0.12, bv1 - 0.12, 0.564, 0.69, mats["bed_white"], 0.03)
            mb_north.add_box(bu1 - 0.44, bu1, bv1 + 0.04, bv1 + 0.44, 0.024, 0.52, mats["oak"])
            mb_north.add_cyl_z(bu1 - 0.22, bv1 + 0.24, 0.525, 0.66, 0.045, mats["bronze_frame"], segs=12)
            mb_north.add_cyl_z(bu1 - 0.22, bv1 + 0.24, 0.665, 0.80, 0.10, mats["bed_white"], segs=14, r_top=0.07)
            mb_north.add_box(lku, lku + 0.48, lkv - 0.28, lkv + 0.28, 0.025, 1.92, mats["fire_red"])
            mb_north.add_box(lku - 0.025, lku - 0.004, lkv + 0.14, lkv + 0.18, 0.95, 1.15, mats["chrome"])
            mb_north.add_box(lku - 0.015, lku - 0.004, lkv - 0.18, lkv + 0.18, 1.68, 1.80, mats["steel_dark"])
    mb_north.add_box(7.42, 7.64, 10.00, 16.00, 3.28, 3.34, mats["night_red"])

    # (b) Station Fitness / PT Room (Power Rack centered cleanly AWAY from East window wall!)
    for ru in (12.20, 13.30):
        for rv in (15.10, 16.15):
            mb_north.add_box(ru - 0.04, ru + 0.04, rv - 0.04, rv + 0.04, 0.025, 2.22, mats["steel_dark"])
        mb_north.add_box(ru - 0.03, ru + 0.03, 15.145, 16.105, 0.72, 0.78, mats["steel_dark"])
        mb_north.add_box(ru - 0.035, ru + 0.035, 14.96, 15.055, 1.24, 1.292, mats["steel_dark"])
    mb_north.add_box(12.20, 13.30, 15.10, 15.18, 2.225, 2.28, mats["steel_dark"])
    mb_north.add_box(12.20, 13.30, 16.07, 16.15, 2.225, 2.28, mats["steel_dark"])
    # Olympic chrome barbell resting cleanly on J-cups + SMOOTH 32-SEG 45-lb red plates (well clear of East window!)
    mb_north.add_cyl_u(12.06, 13.38, 15.01, 1.32, 0.022, mats["chrome"], segs=16)
    for pu0, pu1 in [(11.86, 11.92), (11.96, 12.02), (13.43, 13.49), (13.53, 13.59)]:
        mb_north.add_cyl_u(pu0, pu1, 15.01, 1.32, 0.22, mats["fire_red"], segs=32)
    mb_north.add_cyl_u(11.74, 11.84, 15.01, 1.32, 0.025, mats["chrome"], segs=16)
    mb_north.add_cyl_u(13.61, 13.71, 15.01, 1.32, 0.025, mats["chrome"], segs=16)
    # 2-Tier Dumbbell Rack along South wall of Fitness Room
    mb_north.add_box(11.60, 13.60, 13.10, 13.52, 0.025, 0.78, mats["steel_dark"])
    for k in range(6):
        du = 11.78 + k * 0.32
        mb_north.add_cyl_v(du, 13.16, 13.46, 0.86, 0.075, mats["app_black"], segs=12)
    # Sleek Commercial Treadmill w/ cushioned running deck, side rails, dark HUD console & curved handrails (clear of Fitness door!)
    mb_north.add_box(10.83, 11.71, 14.55, 16.45, 0.025, 0.16, mats["steel_dark"])  # base frame
    mb_north.add_box(10.90, 11.64, 14.60, 16.07, 0.165, 0.20, mats["app_black"])   # running belt deck
    mb_north.add_box(10.84, 10.92, 16.08, 16.32, 0.165, 1.28, mats["steel_dark"])  # left upright
    mb_north.add_box(11.62, 11.70, 16.08, 16.32, 0.165, 1.28, mats["steel_dark"])  # right upright
    mb_north.add_box(10.84, 11.70, 15.96, 16.36, 1.285, 1.48, mats["app_black"])   # dark console hood
    mb_north.add_box(10.94, 11.60, 15.94, 15.956, 1.33, 1.44, mats["led_fixture"]) # bright HUD display
    mb_north.add_box(10.86, 10.92, 15.32, 16.06, 1.06, 1.12, mats["chrome"])       # left handrail
    mb_north.add_box(11.62, 11.68, 15.32, 16.06, 1.06, 1.12, mats["chrome"])       # right handrail
    mb_north.add_bevel_box(12.55, 12.95, 14.05, 14.95, 0.42, 0.50, mats["app_black"], 0.025)
    mb_north.add_box(12.67, 12.83, 14.17, 14.83, 0.025, 0.415, mats["steel_dark"])

    # (c) Tiled Crew Restroom & Firefighter Shower Suite (4-Wall Subway Tile, GROUNDED Stalls, Toilet & Shower!)
    # White running-bond subway-tile wainscot on ALL 4 walls + dark granite bullnose cap!
    mb_north.add_box(10.28, 14.38, 9.25, 9.29, 0.025, 1.62, mats["subway_tile"])
    mb_north.add_box(10.28, 14.38, 12.80, 12.84, 0.025, 1.62, mats["subway_tile"])
    mb_north.add_box(14.36, 14.40, 9.30, 12.78, 0.025, 1.52, mats["subway_tile"])
    mb_north.add_box(10.26, 10.30, 11.02, 12.78, 0.025, 1.62, mats["subway_tile"])
    mb_north.add_box(10.28, 14.38, 9.24, 9.30, 1.624, 1.66, mats["granite"])
    mb_north.add_box(10.28, 14.38, 12.79, 12.85, 1.624, 1.66, mats["granite"])
    # Double Vanity on South wall (U = 11.40..13.90) w/ recessed toe-kick, shaker doors, 2 hollow sinks, mirror & accessories!
    mb_north.add_box(11.44, 13.86, 9.34, 9.86, 0.025, 0.095, mats["gasket_dark"])
    mb_north.add_box(11.44, 13.86, 9.34, 9.94, 0.10, 0.71, mats["oak"])
    mb_north.add_box(11.44, 11.81, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    mb_north.add_box(12.29, 13.01, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    mb_north.add_box(13.49, 13.86, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    for k in range(4):
        du0 = 11.47 + k * 0.595
        mb_north.add_box(du0, du0 + 0.56, 9.944, 9.962, 0.14, 0.70, mats["walnut"])
        mb_north.add_box(du0 + 0.46, du0 + 0.485, 9.966, 9.985, 0.54, 0.66, mats["chrome"])
    _add_recessed_sink_counter_u(mb_north, 11.40, 13.90, 9.32, 9.98, 0.88, [12.05, 13.25], mats)
    mb_north.add_box(11.42, 13.88, 9.30, 9.325, 1.14, 2.10, mats["bronze_frame"])
    mb_north.add_box(11.46, 13.84, 9.33, 9.35, 1.18, 2.06, mats["chrome"])
    mb_north.add_box(10.82, 11.18, 9.30, 9.44, 1.15, 1.56, mats["stainless"])
    mb_north.add_box(10.82, 11.18, 9.34, 9.64, 0.025, 0.62, mats["stainless"])
    for su in (11.72, 12.92):
        mb_north.add_cyl_z(su, 9.48, 0.885, 1.02, 0.032, mats["stainless"], segs=12)
    # GROUNDED ADA Toilet Stall in NW corner (U = 10.30..12.10, V = 11.42..12.78) — floor pilasters, chrome headrail & open view!
    mb_north.add_box(10.31, 10.48, 11.40, 11.46, 0.025, 2.08, mats["bronze_frame"])  # GROUNDED left floor pilaster!
    mb_north.add_box(11.96, 12.12, 11.40, 11.46, 0.025, 2.08, mats["bronze_frame"])  # GROUNDED right floor pilaster!
    mb_north.add_box(12.02, 12.08, 11.47, 12.76, 0.25, 2.05, mats["bronze_frame"])   # right divider panel
    mb_north.add_cyl_z(12.05, 12.12, 0.025, 0.246, 0.022, mats["chrome"], segs=10)   # grounded chrome divider foot!
    mb_north.add_box(10.30, 12.14, 11.40, 11.46, 2.085, 2.14, mats["chrome"])        # continuous overhead chrome headrail!
    # Wide-open outward-swung stall door (+72 deg hinged cleanly at right pilaster -> reveals full toilet/grab bars to int_12!)
    mb_north.add_rot_box(11.74, 11.02, 1.12, 0.78, 0.038, 1.72, 68, mats["bronze_frame"])
    # Full Sculpted Porcelain ADA Toilet (pedestal base, contoured bowl, seat/lid, tank, chrome flushometer, grab bars & TP!)
    mb_north.add_cyl_z(11.12, 12.26, 0.025, 0.32, 0.14, mats["porcelain"], segs=20, r_top=0.11)  # pedestal base
    mb_north.add_cyl_z(11.12, 12.22, 0.324, 0.42, 0.195, mats["porcelain"], segs=24, r_top=0.20) # contoured bowl
    mb_north.add_cyl_z(11.12, 12.22, 0.424, 0.445, 0.19, mats["porcelain"], segs=24)             # toilet seat
    mb_north.add_box(10.90, 11.34, 12.48, 12.72, 0.425, 0.84, mats["porcelain"])                 # porcelain tank
    mb_north.add_cyl_z(11.12, 12.42, 0.45, 0.68, 0.022, mats["chrome"], segs=12)                 # chrome flushometer valve
    mb_north.add_cyl_u(10.50, 11.74, 12.73, 0.88, 0.020, mats["chrome"], segs=10)                # rear ADA chrome grab bar
    mb_north.add_cyl_v(10.36, 11.65, 12.55, 0.88, 0.020, mats["chrome"], segs=10)                # side ADA chrome grab bar
    mb_north.add_box(10.32, 10.44, 11.88, 12.06, 0.62, 0.74, mats["stainless"])                  # TP dispenser!
    # Tiled Firefighter Shower Stall in NE corner (U = 12.60..14.34, V = 11.45..12.78)
    mb_north.add_box(12.60, 14.34, 11.45, 12.78, 0.025, 0.12, mats["porcelain"])
    mb_north.add_cyl_z(13.47, 12.12, 0.122, 0.128, 0.055, mats["chrome"], segs=14)
    mb_north.add_box(12.56, 12.62, 11.45, 12.78, 0.125, 2.15, mats["subway_tile"])
    mb_north.add_cyl_u(12.64, 14.32, 11.48, 2.08, 0.016, mats["chrome"], segs=10)
    mb_north.add_cyl_v(13.47, 12.56, 12.78, 2.05, 0.022, mats["chrome"], segs=10)
    mb_north.add_cyl_z(13.47, 12.54, 1.98, 2.025, 0.06, mats["chrome"], segs=16, r_top=0.02)     # showerhead cone!

    # =========================================================================
    # 8. INVISIBLE NATIVE CYCLES AREA LIGHTS (ALL EAST WING ROOMS — 0 BAD LIGHTS!)
    # =========================================================================
    lights_spec = [
        ("DMNT_L_Lobby",     5.40, -13.00, 2.66, 1.4, 1.4, 240.0),
        ("DMNT_L_Watch",     9.60, -11.40, 2.66, 1.8, 2.0, 260.0),
        ("DMNT_L_Chief",    13.90, -11.40, 2.66, 1.6, 1.8, 240.0),
        ("DMNT_L_Corridor",  5.55,   1.20, 2.66, 0.9, 3.2, 220.0),
        ("DMNT_L_Dayroom",  10.50,  -2.90, 2.66, 2.0, 2.2, 300.0),
        ("DMNT_L_Kitchen",  10.50,   2.80, 2.66, 2.0, 2.0, 320.0),
        ("DMNT_L_Training", 10.50,   7.20, 2.66, 2.0, 1.6, 280.0),
        ("DMNT_L_BunkS",     7.55,  11.20, 3.12, 1.6, 1.8, 220.0),
        ("DMNT_L_BunkN",     7.55,  14.80, 3.12, 1.6, 1.8, 220.0),
        ("DMNT_L_Restroom", 12.30,  11.00, 3.12, 1.4, 1.4, 240.0),
        ("DMNT_L_Fitness",  12.30,  14.80, 3.12, 1.8, 1.8, 280.0),
    ]
    for lname, lu, lv, lz, su, sv, en in lights_spec:
        add_invisible_area_light(lname, coll, root_obj, lu, lv, lz, su, sv, en, (1.0, 0.96, 0.90))

    return [
        mb_shell.finish(coll, root_obj),
        mb_admin.finish(coll, root_obj),
        mb_day.finish(coll, root_obj),
        mb_north.finish(coll, root_obj),
    ]
