"""East Wing interior spaces: Lobby/Heritage, Watch/Dispatch, Chief Suite, Dayroom, Kitchen, Training, Bunkroom, Fitness & Restroom."""
from dmnt_common import (
    GAP,
    U_BAY_E, U_EN_W, U_E_MAIN, U_E_BUMP,
    V_ADMIN_S, V_BAY_S, V_BUMP_N, V_BAY_N, V_EN_N,
    Z_ADM_CEIL, Z_EN_CEIL,
    MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_recliner,
    add_indoor_plant, add_invisible_area_light,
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

    # Airtight Ceilings for Zone C (Z=2.84..2.92, strictly inside brick/liners & South/East of Hall!) & Zone D (Z=3.40..3.48)
    mb_shell.add_box(U_BAY_E + 0.26, 7.55, -14.89, V_BAY_S - 0.02, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.01, U_E_BUMP - 0.26, V_BAY_S, V_BUMP_N - 0.27, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(7.76, 11.84, V_ADMIN_S + 0.26, V_BAY_S - 0.02, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(11.85, U_E_BUMP - 0.26, -15.14, V_BAY_S - 0.02, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.01, U_E_MAIN - 0.26, V_BUMP_N - 0.26, V_BAY_N - 0.14, Z_ADM_CEIL, 2.92, mats["ceiling_tile"])
    mb_shell.add_box(U_EN_W + 0.26, U_E_MAIN - 0.26, V_BAY_N + 0.02, V_EN_N - 0.26, Z_EN_CEIL, 3.48, mats["ceiling_tile"])
    # Vertical step bulkhead cleanly below Zone D brick step wall (Z = 2.84..3.296, 0/0 SAT!)
    mb_shell.add_box(U_EN_W + 0.26, U_E_MAIN - 0.26, V_BAY_N - 0.12, V_BAY_N, Z_ADM_CEIL, 3.296, mats["drywall"])

    # Clean Interior Partition Walls (thickness = 0.12 m, strictly Z = 0.024..Z_CEIL-GAP!)
    # Solid Lobby North feature wall against Bay 3 (U = 3.21..4.66, V = -12.50..-12.39) -> grounds Heritage Plaque!
    mb_shell.add_box(U_BAY_E + 0.27, U_EN_W - 0.02, -12.50, -12.39, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    # Watch Office interior corner drywall liners sealing BOTH protruding plaque-bay brick returns!
    mb_shell.add_box(7.755, 7.835, V_ADMIN_S + 0.26, -14.90, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    mb_shell.add_box(11.66, 11.745, V_ADMIN_S + 0.26, -15.12, 0.024, Z_ADM_CEIL - GAP, mats["drywall"])
    add_wall_v(mb_shell, 7.50, 7.62, -14.88, -11.00, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(-13.8, -12.3, 1.00, 2.05)])
    add_wall_v(mb_shell, 11.75, 11.87, -15.10, -6.52, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(-8.0, -6.9, 0.024, 2.15)])
    add_wall_u(mb_shell, -6.30, -6.18, 6.55, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(7.2, 8.4, 0.024, 2.15)])
    # East Corridor wall — SOLID behind Dayroom 65" TV & Shift Board (-6.16..+0.40), open wide into Dining & Training!
    add_wall_v(mb_shell, 6.46, 6.58, -6.16, V_BAY_N - 0.14, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(1.4, 3.4, 0.024, 2.20), (6.4, 7.8, 0.024, 2.18)])
    add_wall_u(mb_shell, 5.34, 5.46, 6.60, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(7.1, 8.2, 0.024, 2.15)])
    add_wall_u(mb_shell, 9.10, 9.22, U_EN_W + 0.27, U_E_MAIN - 0.27, 0.024, Z_ADM_CEIL - GAP, mats["drywall"],
               openings=[(5.2, 6.4, 0.024, 2.18), (10.5, 11.5, 0.024, 2.15)])
    add_wall_v(mb_shell, 10.12, 10.24, 9.24, V_EN_N - 0.27, 0.024, Z_EN_CEIL - GAP, mats["drywall"],
               openings=[(10.0, 11.0, 0.024, 2.15), (14.0, 15.0, 0.024, 2.15)])
    add_wall_u(mb_shell, 12.86, 12.98, 10.26, U_E_MAIN - 0.27, 0.024, Z_EN_CEIL - GAP, mats["drywall"])

    # Realistic propped-open oak interior door leaves w/ chrome lever hardware & stainless kickplate!
    for du, dv, yaw in [(8.36, -6.10, 52), (8.16, 5.52, 55), (6.36, 9.28, 58), (10.85, 14.25, -55)]:
        mb_shell.add_rot_box(du - 0.35, dv + 0.32, 1.07, 0.86, 0.044, 2.10, yaw, mats["oak"])

    # =========================================================================
    # 2. FRONT LOBBY & PUFD HERITAGE DISPLAY (U = 3.2..7.5, V = -14.8..-12.4)
    # =========================================================================
    # PUFD Heritage Plaque mounted SOLIDLY on the Bay-3/Lobby North feature wall (V = -12.50, facing South!)
    mb_admin.add_box(3.32, 4.58, -12.56, -12.505, 1.24, 2.24, mats["walnut"])
    mb_admin.add_quad_uv((3.37, -12.566, 1.29), (4.53, -12.566, 1.29),
                         (4.53, -12.566, 2.19), (3.37, -12.566, 2.19), mats["tex_heritage"])
    # Historic Polished Brass Fire Bell on walnut pedestal directly beneath grounded Heritage Plaque!
    mb_admin.add_box(3.68, 4.22, -13.12, -12.60, 0.025, 0.82, mats["walnut"])
    mb_admin.add_cyl_z(3.95, -12.86, 0.825, 0.88, 0.21, mats["brass"], segs=16)
    mb_admin.add_cyl_z(3.95, -12.86, 0.885, 1.12, 0.17, mats["brass"], segs=16, r_top=0.065)
    # Glass-front Trophy & Historic Helmet Display Case along East Lobby wall (U = 6.96..7.48, V = -12.20..-11.05)
    mb_admin.add_box(6.96, 7.48, -12.20, -11.05, 0.025, 0.65, mats["walnut"])
    mb_admin.add_box(6.96, 7.48, -12.20, -11.05, 1.92, 2.02, mats["walnut"])
    for sv in (-12.18, -11.07):
        mb_admin.add_box(6.96, 7.48, sv - 0.02, sv + 0.02, 0.655, 1.915, mats["walnut"])
    mb_admin.add_box(7.00, 7.44, -12.14, -11.11, 1.24, 1.27, mats["walnut"])
    mb_admin.add_cyl_z(7.22, -11.82, 1.275, 1.34, 0.15, mats["brass"], segs=12)
    mb_admin.add_cyl_z(7.22, -11.82, 1.345, 1.48, 0.10, mats["brass"], segs=12, r_top=0.055)
    mb_admin.add_cyl_z(7.22, -11.38, 1.275, 1.62, 0.075, mats["chrome"], segs=12, r_top=0.105)
    # Visitor bench + lush full-canopy indoor ficus plant
    mb_admin.add_bevel_box(5.95, 7.25, -14.70, -14.15, 0.42, 0.52, mats["leather_navy"], 0.02)
    for lu in (6.05, 7.15):
        for lv in (-14.62, -14.23):
            mb_admin.add_cyl_z(lu, lv, 0.025, 0.415, 0.025, mats["chrome"], segs=8)
    add_indoor_plant(mb_admin, 5.20, -12.95, 0.025, mats["pot_ceramic"], mats["soil"], mats["wood_stem"], mats["leaf_indoor"], 1.05)

    # =========================================================================
    # 3. WATCH / DISPATCH OFFICE & FIRE CHIEF'S SUITE (U = 7.6..15.8, V = -15.2..-6.4)
    # =========================================================================
    # Watch / Dispatch Wrap-Around Console (U = 7.88..11.55, V = -14.40..-13.55)
    mb_admin.add_box(7.88, 11.55, -14.40, -13.55, 0.72, 0.77, mats["oak"])
    for lu in (7.94, 9.72, 11.49):
        mb_admin.add_box(lu - 0.04, lu + 0.04, -14.34, -13.60, 0.025, 0.715, mats["steel_dark"])
    # 3 Lit 24" Tippecanoe 911 / PUFD CAD Dispatch Monitors + Motorola Radio Console Turrets!
    for mu in (8.55, 9.70, 10.85):
        mb_admin.add_box(mu - 0.09, mu + 0.09, -14.22, -14.08, 0.775, 0.80, mats["steel_dark"])
        mb_admin.add_cyl_z(mu, -14.15, 0.805, 0.94, 0.022, mats["steel_dark"], segs=8)
        mb_admin.add_box(mu - 0.36, mu + 0.36, -14.17, -14.12, 0.945, 1.38, mats["app_black"])
        mb_admin.add_quad_uv((mu + 0.33, -14.115, 0.97), (mu - 0.33, -14.115, 0.97),
                             (mu - 0.33, -14.115, 1.35), (mu + 0.33, -14.115, 1.35), mats["tex_cad"])
        mb_admin.add_box(mu - 0.22, mu + 0.22, -13.90, -13.72, 0.775, 0.795, mats["steel_dark"])
    # Motorola Dispatch Radio Console Turret + Handset on desk between monitors
    mb_admin.add_box(9.05, 9.28, -14.05, -13.80, 0.775, 0.91, mats["steel_dark"])
    mb_admin.add_box(9.08, 9.25, -13.795, -13.78, 0.82, 0.88, mats["led_fixture"])
    # 2 Smooth Curved Ergonomic Watch Officer Chairs facing South (-V) toward CAD console
    add_curved_chair(mb_admin, 8.95, -12.95, 0.025, 180, mats["leather_navy"], mats["chrome"])
    add_curved_chair(mb_admin, 10.45, -12.95, 0.025, 180, mats["leather_navy"], mats["chrome"])
    # Wall-mounted Purdue Campus Fire Response & Hydrant Map RIGHT ABOVE CAD monitors on South Watch wall!
    mb_admin.add_box(8.35, 11.15, V_ADMIN_S + 0.265, V_ADMIN_S + 0.325, 1.54, 2.54, mats["walnut"])
    mb_admin.add_quad_uv((11.09, V_ADMIN_S + 0.332, 1.59), (8.41, V_ADMIN_S + 0.332, 1.59),
                         (8.41, V_ADMIN_S + 0.332, 2.49), (11.09, V_ADMIN_S + 0.332, 2.49), mats["tex_map"])

    # Fire Chief's Executive Office (U = 11.95..15.80, V = -14.8..-6.4)
    # Articulated Executive Walnut Desk w/ recessed modesty panel, drawers & chrome bar pulls!
    mb_admin.add_box(13.00, 14.90, -12.40, -11.40, 0.72, 0.78, mats["walnut"])
    mb_admin.add_box(13.04, 13.56, -12.34, -11.46, 0.025, 0.715, mats["walnut"])
    mb_admin.add_box(14.34, 14.86, -12.34, -11.46, 0.025, 0.715, mats["walnut"])
    mb_admin.add_box(13.57, 14.33, -11.62, -11.54, 0.14, 0.715, mats["walnut"])  # modesty panel
    for pu in (13.30, 14.60):
        for dz in (0.22, 0.42, 0.60):
            mb_admin.add_box(pu - 0.10, pu + 0.10, -11.455, -11.43, dz, dz + 0.022, mats["chrome"])
    # Grounded Chief's CAD monitor w/ proper base & riser (non-mirrored UVs!) + keyboard + ceremonial white helmet!
    mb_admin.add_box(13.84, 14.06, -12.22, -12.06, 0.785, 0.81, mats["steel_dark"])
    mb_admin.add_cyl_z(13.95, -12.15, 0.815, 0.90, 0.022, mats["steel_dark"], segs=8)
    mb_admin.add_box(13.65, 14.25, -12.18, -12.12, 0.905, 1.28, mats["app_black"])
    mb_admin.add_quad_uv((14.22, -12.115, 0.93), (13.68, -12.115, 0.93),
                         (13.68, -12.115, 1.25), (14.22, -12.115, 1.25), mats["tex_cad"])
    mb_admin.add_box(13.72, 14.18, -11.96, -11.78, 0.785, 0.805, mats["steel_dark"])
    # Ceremonial White Fire Chief Helmet on corner of desk!
    mb_admin.add_cyl_z(13.26, -11.76, 0.785, 0.825, 0.145, mats["app_white"], segs=14)
    mb_admin.add_cyl_z(13.26, -11.76, 0.83, 0.94, 0.105, mats["app_white"], segs=14, r_top=0.055)
    add_curved_chair(mb_admin, 13.95, -12.95, 0.025, 0, mats["leather_red"], mats["chrome"])
    add_curved_chair(mb_admin, 13.45, -10.75, 0.025, 180, mats["leather_navy"], mats["chrome"])
    add_curved_chair(mb_admin, 14.45, -10.75, 0.025, 180, mats["leather_navy"], mats["chrome"])
    # Open 4-Shelf Walnut Bookcase on West wall of Chief's office stocked w/ colorful NFPA Fire Code binders!
    mb_admin.add_box(11.92, 11.96, -12.60, -10.40, 0.025, 1.98, mats["walnut"])  # back panel
    mb_admin.add_box(11.965, 12.36, -12.60, -12.55, 0.025, 1.98, mats["walnut"])  # south upright
    mb_admin.add_box(11.965, 12.36, -10.45, -10.40, 0.025, 1.98, mats["walnut"])  # north upright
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
    # Long Solid-Oak Crew Dining Table (U = 7.35..10.25, V = 1.80..2.90) + 8 Sculpted Curved Chairs!
    mb_day.add_box(7.35, 10.25, 1.80, 2.90, 0.74, 0.80, mats["oak"])
    for lu in (7.48, 10.12):
        for lv in (1.92, 2.78):
            mb_day.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, 0.025, 0.735, mats["oak"])
    for idx in range(4):
        cu = 7.75 + idx * 0.70
        add_curved_chair(mb_day, cu, 1.38, 0.025, 0, mats["leather_red"], mats["steel_dark"])
        add_curved_chair(mb_day, cu, 3.32, 0.025, 180, mats["leather_red"], mats["steel_dark"])
    # Articulated Commercial Kitchen along North wall (V = 4.65..5.30) & Granite Prep Island!
    _add_cabinet_run_u(mb_day, 8.60, 11.40, 4.65, 5.28, 0.025, 0.92, True, mats, n_doors=4)
    # Commercial 6-Burner Stainless Gas Range (U = 11.50..12.80, V = 4.55..5.28) + Overhead Stainless Exhaust Hood!
    mb_day.add_box(11.50, 12.80, 4.55, 5.28, 0.025, 0.92, mats["stainless"])
    for k in range(3):
        bu = 11.72 + k * 0.42
        mb_day.add_box(bu - 0.14, bu + 0.14, 4.66, 5.18, 0.925, 0.96, mats["steel_dark"])
    # Red commercial range control knobs
    for k in range(6):
        ku = 11.62 + k * 0.21
        mb_day.add_cyl_v(ku, 4.50, 4.545, 0.82, 0.025, mats["fire_red"], segs=8)
    # Overhead commercial stainless exhaust hood (Z = 1.95..2.80)
    mb_day.add_box(11.40, 12.90, 4.45, 5.30, 1.95, 2.38, mats["stainless"])
    mb_day.add_box(11.85, 12.45, 4.75, 5.25, 2.385, Z_ADM_CEIL - GAP, mats["stainless"])
    # Commercial Double-Door Stainless Refrigerator (U = 12.95..14.25, V = 4.48..5.28, Z = 0.025..2.18)
    mb_day.add_box(12.95, 14.25, 4.48, 5.28, 0.025, 2.18, mats["stainless"])
    mb_day.add_box(13.52, 13.56, 4.43, 4.475, 0.90, 1.65, mats["chrome"])
    mb_day.add_box(13.64, 13.68, 4.43, 4.475, 0.90, 1.65, mats["chrome"])
    # Granite Kitchen Prep Island (U = 11.20..12.60, V = 1.60..3.10) w/ realistic 0.56 x 0.44 m recessed sink!
    mb_day.add_box(11.24, 12.56, 1.64, 3.06, 0.025, 0.74, mats["oak"])
    mb_day.add_box(11.24, 11.66, 1.64, 3.06, 0.745, 0.875, mats["oak"])
    mb_day.add_box(12.14, 12.56, 1.64, 3.06, 0.745, 0.875, mats["oak"])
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
    # CPR manikin torso & head + bright red AED/Stop-the-Bleed kit
    mb_day.add_bevel_box(10.05, 10.65, 8.18, 8.52, 0.775, 0.92, mats["turnout_tan"], 0.03)
    mb_day.add_cyl_z(9.92, 8.35, 0.775, 0.93, 0.095, mats["turnout_tan"], segs=12)
    mb_day.add_box(10.85, 11.25, 8.18, 8.50, 0.775, 0.91, mats["fire_red"])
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
        # Solid-oak bed frame + headboard + plush beveled mattress + navy duvet + Purdue-gold throw + white pillows!
        mb_north.add_box(bu0, bu1, bv0, bv1, 0.14, 0.34, mats["oak"])
        mb_north.add_bevel_box(bu0 + 0.03, bu1 - 0.03, bv0 + 0.03, bv1 - 0.03, 0.345, 0.56, mats["leather_navy"], 0.03)
        if bu0 < 7.0:
            mb_north.add_box(bu0 - 0.06, bu0 - GAP, bv0, bv1, 0.14, 0.96, mats["walnut"])  # headboard
            mb_north.add_bevel_box(bu1 - 0.58, bu1 - 0.04, bv0 + 0.03, bv1 - 0.03, 0.564, 0.61, mats["gold_fabric"], 0.015)
            mb_north.add_bevel_box(bu0 + 0.08, bu0 + 0.44, bv0 + 0.12, bv1 - 0.12, 0.564, 0.69, mats["bed_white"], 0.03)
            # Personal Red Firefighter Locker w/ chrome handle & vent louvers
            mb_north.add_box(lku, lku + 0.48, lkv - 0.28, lkv + 0.28, 0.025, 1.92, mats["fire_red"])
            mb_north.add_box(lku + 0.484, lku + 0.505, lkv + 0.14, lkv + 0.18, 0.95, 1.15, mats["chrome"])
            mb_north.add_box(lku + 0.484, lku + 0.495, lkv - 0.18, lkv + 0.18, 1.68, 1.80, mats["steel_dark"])
        else:
            mb_north.add_box(bu1 + GAP, bu1 + 0.06, bv0, bv1, 0.14, 0.96, mats["walnut"])  # headboard
            mb_north.add_bevel_box(bu0 + 0.04, bu0 + 0.58, bv0 + 0.03, bv1 - 0.03, 0.564, 0.61, mats["gold_fabric"], 0.015)
            mb_north.add_bevel_box(bu1 - 0.44, bu1 - 0.08, bv0 + 0.12, bv1 - 0.12, 0.564, 0.69, mats["bed_white"], 0.03)
            mb_north.add_box(lku, lku + 0.48, lkv - 0.28, lkv + 0.28, 0.025, 1.92, mats["fire_red"])
            mb_north.add_box(lku - 0.025, lku - 0.004, lkv + 0.14, lkv + 0.18, 0.95, 1.15, mats["chrome"])
            mb_north.add_box(lku - 0.015, lku - 0.004, lkv - 0.18, lkv + 0.18, 1.68, 1.80, mats["steel_dark"])
    # Subtle red night-alert overhead status strip running down bunkroom center aisle (Z = 3.30)
    mb_north.add_box(7.42, 7.64, 10.00, 16.00, 3.28, 3.34, mats["night_red"])

    # (b) Station Fitness / PT Room (U = 10.30..14.35, V = 13.05..16.65):
    for ru in (12.85, 13.95):
        for rv in (15.10, 16.15):
            mb_north.add_box(ru - 0.04, ru + 0.04, rv - 0.04, rv + 0.04, 0.025, 2.22, mats["steel_dark"])
        # Horizontal side safety bars connecting front & back rack uprights!
        mb_north.add_box(ru - 0.03, ru + 0.03, 15.145, 16.105, 0.72, 0.78, mats["steel_dark"])
        # Steel J-cup bracket hooks directly supporting Olympic barbell (Z = 1.24..1.292)!
        mb_north.add_box(ru - 0.035, ru + 0.035, 14.96, 15.055, 1.24, 1.292, mats["steel_dark"])
    mb_north.add_box(12.85, 13.95, 15.10, 15.18, 2.225, 2.28, mats["steel_dark"])
    mb_north.add_box(12.85, 13.95, 16.07, 16.15, 2.225, 2.28, mats["steel_dark"])
    # Olympic chrome barbell resting cleanly on J-cups (V = 15.01, Z = 1.32) + 45 lb red plates!
    mb_north.add_cyl_u(12.71, 14.03, 15.01, 1.32, 0.022, mats["chrome"], segs=10)
    for pu0, pu1 in [(12.50, 12.56), (12.60, 12.66), (14.08, 14.14), (14.18, 14.24)]:
        mb_north.add_cyl_u(pu0, pu1, 15.01, 1.32, 0.22, mats["fire_red"], segs=14)
    mb_north.add_cyl_u(12.40, 12.49, 15.01, 1.32, 0.025, mats["chrome"], segs=10)
    mb_north.add_cyl_u(14.25, 14.34, 15.01, 1.32, 0.025, mats["chrome"], segs=10)
    # 2-Tier Dumbbell Rack along South wall of Fitness Room
    mb_north.add_box(11.60, 13.60, 13.10, 13.52, 0.025, 0.78, mats["steel_dark"])
    for k in range(6):
        du = 11.78 + k * 0.32
        mb_north.add_cyl_v(du, 13.16, 13.46, 0.86, 0.075, mats["app_black"], segs=10)
    # Commercial Treadmill w/ LED display screen & chrome handrails!
    mb_north.add_box(11.00, 11.90, 14.65, 16.45, 0.025, 0.22, mats["app_black"])
    mb_north.add_box(11.03, 11.11, 16.15, 16.32, 0.225, 1.34, mats["steel_dark"])
    mb_north.add_box(11.79, 11.87, 16.15, 16.32, 0.225, 1.34, mats["steel_dark"])
    mb_north.add_box(11.03, 11.87, 16.05, 16.35, 1.345, 1.52, mats["steel_dark"])
    mb_north.add_box(11.15, 11.75, 16.03, 16.046, 1.38, 1.49, mats["led_fixture"])
    mb_north.add_cyl_v(11.07, 15.55, 16.14, 1.12, 0.02, mats["chrome"], segs=8)
    mb_north.add_cyl_v(11.83, 15.55, 16.14, 1.12, 0.02, mats["chrome"], segs=8)
    # Weight bench in center
    mb_north.add_bevel_box(12.25, 12.65, 14.15, 15.10, 0.42, 0.50, mats["app_black"], 0.02)
    mb_north.add_box(12.37, 12.53, 14.27, 14.98, 0.025, 0.415, mats["steel_dark"])

    # (c) Tiled Crew Restroom & Firefighter Shower Suite (U = 10.28..14.38, V = 9.28..12.82):
    mb_north.add_box(10.28, 14.38, 9.25, 9.29, 0.025, 1.62, mats["subway_tile"])
    mb_north.add_box(10.28, 14.38, 12.80, 12.84, 0.025, 1.62, mats["subway_tile"])
    mb_north.add_box(10.28, 14.38, 9.24, 9.30, 1.624, 1.66, mats["granite"])
    mb_north.add_box(10.28, 14.38, 12.79, 12.85, 1.624, 1.66, mats["granite"])
    # Double Vanity on South wall + recessed toe-kick + 2 true 3D recessed sinks + bronze-framed mirror + towel/waste!
    mb_north.add_box(11.44, 13.86, 9.34, 9.86, 0.025, 0.095, mats["gasket_dark"])
    mb_north.add_box(11.44, 13.86, 9.34, 9.94, 0.10, 0.71, mats["oak"])
    mb_north.add_box(11.44, 11.81, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    mb_north.add_box(12.29, 13.01, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    mb_north.add_box(13.49, 13.86, 9.34, 9.94, 0.715, 0.835, mats["oak"])
    _add_recessed_sink_counter_u(mb_north, 11.40, 13.90, 9.32, 9.98, 0.88, [12.05, 13.25], mats)
    # Bronze-framed mirror + stainless paper-towel dispenser + grounded stainless waste bin + soap dispensers!
    mb_north.add_box(11.42, 13.88, 9.30, 9.325, 1.14, 2.10, mats["bronze_frame"])
    mb_north.add_box(11.46, 13.84, 9.33, 9.35, 1.18, 2.06, mats["chrome"])
    mb_north.add_box(10.82, 11.18, 9.30, 9.44, 1.15, 1.56, mats["stainless"])  # paper-towel dispenser
    mb_north.add_box(10.82, 11.18, 9.34, 9.64, 0.025, 0.62, mats["stainless"])  # grounded waste bin
    for su in (11.72, 12.92):
        mb_north.add_cyl_z(su, 9.48, 0.885, 1.02, 0.032, mats["stainless"], segs=8)
    # Toilet Stall in NW corner (U = 10.30..11.85, V = 11.35..12.78) w/ outward-swung ajar door (clear of grab bars!)
    mb_north.add_box(11.80, 11.86, 11.35, 12.76, 0.25, 2.05, mats["bronze_frame"])  # right partition
    mb_north.add_box(10.30, 11.86, 11.32, 11.38, 2.055, 2.12, mats["chrome"])       # overhead chrome headrail
    # Outward-swung stall door (+58 deg into open room, 0 overlap with walls or grab bars!)
    mb_north.add_rot_box(10.85, 10.95, 1.15, 0.78, 0.04, 1.72, -58, mats["bronze_frame"])
    # Sculpted porcelain toilet + horizontal chrome ADA grab bar on North wall
    mb_north.add_cyl_z(11.05, 12.35, 0.025, 0.42, 0.19, mats["porcelain"], segs=12)
    mb_north.add_box(10.84, 11.26, 12.56, 12.76, 0.425, 0.84, mats["porcelain"])
    mb_north.add_cyl_u(10.42, 11.62, 12.72, 0.86, 0.018, mats["chrome"], segs=8)
    # Tiled Firefighter Shower Stall in NE corner (U = 12.55..14.35, V = 11.45..12.78)
    mb_north.add_box(12.55, 14.35, 11.45, 12.78, 0.025, 0.12, mats["porcelain"])  # shower pan
    mb_north.add_cyl_z(13.45, 12.12, 0.122, 0.128, 0.055, mats["chrome"], segs=10)
    mb_north.add_box(12.52, 12.58, 11.45, 12.78, 0.125, 2.15, mats["subway_tile"])
    mb_north.add_cyl_u(12.60, 14.32, 11.48, 2.08, 0.016, mats["chrome"], segs=8)  # shower curtain rod
    mb_north.add_cyl_v(13.45, 12.56, 12.78, 2.05, 0.022, mats["chrome"], segs=8)  # showerhead arm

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
