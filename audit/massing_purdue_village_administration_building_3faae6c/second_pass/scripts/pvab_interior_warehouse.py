"""Walkable 23,360 sq ft Main Shops, Maintenance, Dispatch, Warehouse & Fleet Garage interior for R189 PVAB."""
from pvab_config import (
    BMBuilder, add_invisible_area_light,
    U_WH0, U_NE_WALL, V_WH0, V_WH1, Z_EAVE, Z_RIDGE, Z_DOCK, roof_z_wh,
)
from pvab_furniture import (
    add_curved_chair, add_articulated_desk, add_pallet_rack_bay,
    add_forklift, add_service_van, add_riding_mower,
)


def _highbay(b, coll, name, u, v, energy=420.0):
    zl = roof_z_wh(v) - 0.55
    b.box(u - 0.35, u + 0.35, v - 0.35, v + 0.35, zl - 0.06, zl, "SteelDark")
    b.box(u - 0.30, u + 0.30, v - 0.30, v + 0.30, zl - 0.08, zl - 0.06, "TrofferEmit")
    add_invisible_area_light(coll, name, u, v, zl - 0.14, energy=energy, sx=1.2, sy=1.2)


def _add_workbench(b, u0, u1, v0, v1, z0):
    """Heavy industrial steel & butcher-block maintenance workbench with lower shelf, red vise & pegboard."""
    z0 = z0 + 0.008
    b.box(u0, u1, v0, v1, z0 + 0.86, z0 + 0.92, "WoodOak")
    b.box(u0 + 0.10, u1 - 0.10, v0 + 0.10, v1 - 0.10, z0 + 0.24, z0 + 0.28, "SteelGalv")
    for uu in (u0 + 0.06, u1 - 0.06):
        for vv in (v0 + 0.06, v1 - 0.06):
            b.box(uu - 0.03, uu + 0.03, vv - 0.03, vv + 0.03, z0, z0 + 0.854, "SteelDark")
    b.box(u0 + 0.28, u0 + 0.52, v0 + 0.04, v0 + 0.22, z0 + 0.928, z0 + 1.08, "ToolRed")
    b.box(u0, u1, v1 - 0.04, v1, z0 + 0.928, z0 + 1.844, "WoodMaple")
    b.box(u0, u1, v1 - 0.06, v1 - 0.01, z0 + 1.852, z0 + 1.90, "SteelDark")


def _add_tool_chest(b, u0, v0, z0, lu=1.15, lv=0.58):
    """Bright red rolling mechanics tool chest with dark casters & chrome drawer pulls."""
    z0 = z0 + 0.008
    u1, v1 = u0 + lu, v0 + lv
    for cu in (u0 + 0.08, u1 - 0.08):
        for cv in (v0 + 0.08, v1 - 0.08):
            b.cyl_z(cu, cv, z0, z0 + 0.094, 0.045, "TireRubber", segs=8)
    b.box(u0, u1, v0, v1, z0 + 0.102, z0 + 0.974, "ToolRed")
    b.box(u0 - 0.01, u1 + 0.01, v0 - 0.01, v1 + 0.01, z0 + 0.982, z0 + 1.02, "SteelDark")
    for k in range(5):
        dz = z0 + 0.18 + k * 0.16
        b.box(u0 + 0.06, u1 - 0.06, v0 - 0.024, v0 - 0.006, dz, dz + 0.028, "Chrome")


def build_interior_warehouse(coll, mats):
    b_arch = BMBuilder("PVAB_Int_Warehouse_Arch", mats)
    b_furn = BMBuilder("PVAB_Int_Warehouse_Furn", mats)

    ui0, ui1 = U_WH0 + 0.34, U_NE_WALL - 0.34
    vi0, vi1 = V_WH0 + 0.34, V_WH1 - 0.34
    zf = 0.06

    # 1. Continuous Sealed Gray Epoxy Concrete Floor Slab + Non-Overlapping Yellow Safety Aisle Markings!
    b_arch.box(ui0, ui1, vi0, vi1, 0.044, zf, "WarehouseFloor")
    for sv in (-2.35, 2.35, 7.65):
        b_arch.box(ui0 + 1.2, 16.16, sv - 0.06, sv + 0.06, zf + 0.008, zf + 0.016, "SafetyYellow")
        b_arch.box(16.36, 23.8, sv - 0.06, sv + 0.06, zf + 0.008, zf + 0.016, "SafetyYellow")
    b_arch.box(16.20, 16.32, vi0 + 0.8, vi1 - 0.8, zf + 0.008, zf + 0.016, "SafetyYellow")

    # 2. Clean Interior Liner Walls + Steel Columns + 10 Open-Web Gable Roof Trusses!
    b_arch.box(ui0, 10.50, vi1 - 0.05, vi1, zf + 0.008, Z_EAVE - 0.05, "Drywall")
    b_arch.box(10.51, 12.29, vi1 - 0.05, vi1, 2.26, Z_EAVE - 0.05, "Drywall")
    b_arch.box(12.30, ui1, vi1 - 0.05, vi1, zf + 0.008, Z_EAVE - 0.05, "Drywall")
    b_arch.box(ui0, -18.25, vi0, vi0 + 0.05, zf + 0.008, Z_EAVE - 0.05, "Drywall")
    b_arch.box(-18.24, -14.16, vi0, vi0 + 0.05, 3.76, Z_EAVE - 0.05, "Drywall")
    b_arch.box(-14.15, ui1, vi0, vi0 + 0.05, zf + 0.008, Z_EAVE - 0.05, "Drywall")
    for idx, tu in enumerate(range(-30, 30, 6)):
        b_arch.box(tu - 0.12, tu + 0.12, vi0 + 0.06, vi0 + 0.30, zf + 0.008, Z_EAVE - 0.08, "SteelDark")
        b_arch.box(tu - 0.12, tu + 0.12, vi1 - 0.30, vi1 - 0.06, zf + 0.008, Z_EAVE - 0.08, "SteelDark")
        b_arch.box(tu - 0.06, tu + 0.06, vi0 + 0.32, vi1 - 0.32, 4.60, 4.72, "SteelGalv")
        b_arch.cyl_axis((tu, vi0 + 0.32, Z_EAVE - 0.14), (tu, 0.0, Z_RIDGE - 0.14), 0.065, "SteelGalv", segs=6)
        b_arch.cyl_axis((tu, 0.0, Z_RIDGE - 0.14), (tu, vi1 - 0.32, Z_EAVE - 0.14), 0.065, "SteelGalv", segs=6)
        for wv in range(-12, 13, 3):
            zt = roof_z_wh(wv) - 0.22
            b_arch.cyl_z(tu, wv, 4.73, zt, 0.032, "SteelGalv", segs=6)
            if wv < 12:
                zt_n = roof_z_wh(wv + 3) - 0.22
                b_arch.cyl_axis((tu, wv + 0.04, 4.73), (tu, wv + 2.96, zt_n), 0.025, "SteelGalv", segs=6)
    for pv in (-10.0, -5.0, 0.0, 5.0, 10.0):
        zp = roof_z_wh(pv) - 0.04
        b_arch.box(ui0 + 0.1, ui1 - 0.1, pv - 0.05, pv + 0.05, zp - 0.08, zp, "SteelGalv")

    # 3. High-Bay Industrial LED Lighting Grid
    for iu, lu in enumerate((-26.0, -16.0, -6.0, 4.0, 14.0, 23.0)):
        for iv, lv in enumerate((-9.5, 0.0, 10.5)):
            _highbay(b_arch, coll, f"L_WH_HB_{iu}_{iv}", lu, lv, energy=440.0)

    # 4. ZONE 1: WORK-ORDER DISPATCH & MAIL/RECORDS BAY
    b_arch.box(4.55, 4.70, 8.20, vi1 - 0.06, zf + 0.008, 3.20, "Drywall")
    b_furn.box(5.60, 14.40, 8.60, 9.35, zf + 0.008, zf + 0.096, "SteelDark")
    b_furn.box(5.55, 14.45, 8.55, 9.40, zf + 0.104, zf + 1.016, "WoodOak")
    b_furn.box(5.50, 14.50, 8.50, 9.45, zf + 1.024, zf + 1.08, "Quartz")
    add_articulated_desk(b_furn, 7.60, 12.20, zf, yaw_deg=180.0, lu=1.65, lv=0.78, with_pc=True)
    add_curved_chair(b_furn, 7.60, 13.05, zf, yaw_deg=180.0, fab="FabNavy")
    add_articulated_desk(b_furn, 13.80, 12.20, zf, yaw_deg=180.0, lu=1.65, lv=0.78, with_pc=True)
    add_curved_chair(b_furn, 13.80, 13.05, zf, yaw_deg=180.0, fab="FabNavy")
    b_furn.box(4.71, 4.77, 10.40, 13.40, 1.25, 2.75, "BronzeFrame")
    b_furn.sign_quad((4.78, 10.46, 1.31), (4.78, 13.34, 1.31), (4.78, 13.34, 2.69), (4.78, 10.46, 2.69), "TexWorkOrders")
    # Real open-frame 4-post galvanized steel mail & package sorting racks stocked with varied parcels!
    for r_idx, mu in enumerate((5.5, 7.1, 8.7)):
        u_a, u_b = mu, mu + 1.40
        v_a, v_b = 14.20, 14.82
        for uu in (u_a, u_b - 0.045):
            for vv in (v_a, v_b - 0.045):
                b_furn.box(uu, uu + 0.045, vv, vv + 0.045, zf + 0.008, zf + 2.08, "SteelGalv")
        for s_idx, sz in enumerate((0.18, 0.68, 1.18, 1.68)):
            b_furn.box(u_a + 0.052, u_b - 0.052, v_a + 0.01, v_b - 0.01, zf + sz, zf + sz + 0.032, "SteelGalv")
            # Varied cardboard shipping parcels sitting neatly ON each open shelf
            b_furn.box(u_a + 0.12, u_a + 0.64, v_a + 0.08, v_b - 0.08, zf + sz + 0.04, zf + sz + 0.34, "Cardboard")
            b_furn.box(u_a + 0.72, u_b - 0.12, v_a + 0.10, v_b - 0.08, zf + sz + 0.04, zf + sz + 0.28 + 0.05 * ((r_idx + s_idx) % 2), "Cardboard")

    # 5. ZONE 2: PLUMBING, ELECTRICAL & PAINT MAINTENANCE SHOPS
    for idx, wu in enumerate((-29.5, -22.5, -15.5, -8.5, -1.5)):
        _add_workbench(b_furn, wu, wu + 3.20, 13.96, 14.86, zf)
        _add_tool_chest(b_furn, wu + 3.35, 14.18, zf, lu=1.10, lv=0.58)
        if idx % 2 == 0:
            _add_workbench(b_furn, wu + 0.6, wu + 3.0, 9.60, 10.50, zf)
    for pz in (0.75, 1.35, 1.95):
        b_furn.cyl_axis((-33.0, 9.4, zf + pz), (-33.0, 13.8, zf + pz), 0.042, "CopperPipe", segs=10)
        b_furn.cyl_axis((-32.6, 9.4, zf + pz + 0.18), (-32.6, 13.8, zf + pz + 0.18), 0.036, "SteelGalv", segs=10)
    b_furn.box(3.15, 4.35, 14.15, 14.88, zf + 0.008, zf + 1.75, "SafetyYellow")
    b_furn.box(3.13, 4.37, 14.12, 14.142, zf + 0.85, zf + 0.88, "SteelDark")
    b_furn.box(3.74, 3.76, 14.12, 14.142, zf + 0.06, zf + 0.84, "SteelDark")
    b_furn.box(3.74, 3.76, 14.12, 14.142, zf + 0.89, zf + 1.70, "SteelDark")

    # 6. ZONE 3: CENTRAL RESIDENCE HALLS FURNISHINGS & APPLIANCE WAREHOUSE
    for idx, ru in enumerate(range(-29, 11, 3)):
        add_pallet_rack_bay(b_furn, float(ru), 3.10, zf, lu=2.82, lv=1.05, h=3.80, stock_kind=idx)
        add_pallet_rack_bay(b_furn, float(ru), 4.35, zf, lu=2.82, lv=1.05, h=3.80, stock_kind=idx + 2)
    for idx, ru in enumerate(range(-29, 11, 3)):
        add_pallet_rack_bay(b_furn, float(ru), -4.15, zf, lu=2.82, lv=1.05, h=3.80, stock_kind=idx + 1)
        add_pallet_rack_bay(b_furn, float(ru), -5.40, zf, lu=2.82, lv=1.05, h=3.80, stock_kind=idx + 3)
    for idx, ru in enumerate((-30, -27, -24, -21, -12, -9, -6, -3, 0, 3, 6, 9)):
        add_pallet_rack_bay(b_furn, float(ru), -14.45, zf, lu=2.82, lv=1.05, h=3.80, stock_kind=idx)
    add_forklift(b_furn, 4.50, -0.15, zf, yaw_deg=22.0)
    add_forklift(b_furn, -24.5, -9.2, zf, yaw_deg=25.0)
    for su_s in (-9.0, 9.0):
        b_furn.box(su_s - 0.85, su_s + 0.85, vi0 + 0.06, vi0 + 0.11, 2.25, 3.10, "SteelDark")
        b_furn.sign_quad((su_s - 0.82, vi0 + 0.12, 2.28), (su_s + 0.82, vi0 + 0.12, 2.28),
                         (su_s + 0.82, vi0 + 0.12, 3.07), (su_s - 0.82, vi0 + 0.12, 3.07), "TexSafetySign")

    # 7. ZONE 4: GROUNDS MAINTENANCE & FLEET SERVICE GARAGE + INTERIOR NE LOADING DOCK STAGING
    b_arch.box(24.20, ui1 - 0.01, vi0 + 0.06, 6.35, zf + 0.008, Z_DOCK, "Concrete")
    b_arch.quad((18.80, -2.20, zf + 0.008), (24.19, -2.20, Z_DOCK), (24.19, 2.20, Z_DOCK), (18.80, 2.20, zf + 0.008), "Concrete")
    b_arch.tri((18.80, -2.20, zf + 0.008), (24.19, -2.20, zf + 0.008), (24.19, -2.20, Z_DOCK), "Concrete")
    b_arch.tri((18.80, 2.20, zf + 0.008), (24.19, 2.20, Z_DOCK), (24.19, 2.20, zf + 0.008), "Concrete")
    for dv in (-10.5, -4.2, 2.1):
        b_furn.box(ui1 - 2.20, ui1 - 0.10, dv - 1.10, dv + 1.10, Z_DOCK + 0.008, Z_DOCK + 0.032, "SteelDark")
        b_furn.box(25.2, 26.4, dv - 0.55, dv + 0.55, Z_DOCK + 0.008, Z_DOCK + 0.122, "WoodPallet")
        b_furn.box(25.3, 26.3, dv - 0.45, dv + 0.45, Z_DOCK + 0.13, Z_DOCK + 0.96, "Cardboard")
    # Prominent "LOADING DOCK BAYS 1-4" Header Banner above NE dock doors (u = ui1 - 0.08, v = -8.0..+2.0, Z = 4.15..5.10)
    b_furn.box(ui1 - 0.10, ui1 - 0.04, -7.8, 1.8, 4.18, 5.12, "SteelDark")
    b_furn.sign_quad((ui1 - 0.11, 1.72, 4.22), (ui1 - 0.11, -7.72, 4.22),
                     (ui1 - 0.11, -7.72, 5.08), (ui1 - 0.11, 1.72, 5.08), "TexBayNumbers")
    # Parked Purdue Housing White Maintenance Cargo Van aligned to the NE 2-window drive-in bay (v = 11.3)!
    add_service_van(b_furn, 23.40, 11.30, zf, yaw_deg=180.0)
    # Commercial Purdue Grounds Riding Turf Mower + Fleet Mechanic Tool Bench
    add_riding_mower(b_furn, 19.80, 8.20, zf, yaw_deg=155.0)
    _add_workbench(b_furn, 18.2, 21.8, 13.96, 14.86, zf)
    _add_tool_chest(b_furn, 22.1, 14.18, zf, lu=1.10, lv=0.58)
    # Green EXIT Sign above SE personnel exit door (u = 14.0, v = vi0 + 0.08, correct left-to-right UV!)
    b_arch.box(13.68, 14.26, vi0 + 0.06, vi0 + 0.12, 3.05, 3.32, "SteelDark")
    b_arch.sign_quad((14.24, vi0 + 0.13, 3.07), (13.70, vi0 + 0.13, 3.07),
                     (13.70, vi0 + 0.13, 3.30), (14.24, vi0 + 0.13, 3.30), "TexExit")

    return [b_arch.finalize(coll), b_furn.finalize(coll)]
