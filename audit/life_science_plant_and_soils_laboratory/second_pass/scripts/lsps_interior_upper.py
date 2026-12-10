import math
from lsps_common import (
    A_FRM, Frame2D, Z_B, Z_BC, Z_L1, Z_L2, Z_L2C, Z_NLINK,
    W_MAIN, W_NLINK, add_area_light,
)
from lsps_interior_l1 import add_partition, add_lsps_bath
from lsps_furniture import (
    add_ceiling_troffer, add_exit_sign, add_lab_stool, add_office_chair,
    add_lab_island, add_fume_hood, add_growth_chamber, add_seed_rack,
    add_shaker_desk, add_monitor, add_bookcase,
)

def build_interior_upper_and_basement(ms, mf, lights_col, root):
    """Complete Level 2 (Plant Genetics Wet Lab, 4 Illuminated Conviron Plant Growth Chambers,
    Agronomy Seminar & Conference Room, Faculty Research Offices, 2F Restroom & Lilly Hall 2F Skybridge)
    + Basement Walk-In 1,163 sq ft Climate-Controlled Germplasm & Seed Storage Vault (10 galvanized racks)!
    """
    ins = 0.34; t = 0.14
    ms0, ms1, md0, md1 = W_MAIN; ns0, ns1, nd0, nd1 = W_NLINK

    # =========================================================================
    # LEVEL 2 (Z_L2 = 3.80 .. Z_L2C = 7.38m)
    # =========================================================================
    z0, z1 = Z_L2, Z_L2C
    # 2F Floor slabs (leaving stairwell opening at s=[-3.6..0.4], d=[-2.3..+1.8]!)
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, -5.40, z0 - t, z0, "lab_floor")
    ms.box(ms0 + ins, ms1 - ins, -5.40, -2.40, z0 - t, z0, "terrazzo")
    ms.box(ms0 + ins, -3.70, -2.40, md1 - ins, z0 - t, z0, "lab_floor")
    ms.box(0.50, 15.58, -2.40, md1 - ins, z0 - t, z0, "oak_flr")       # Seminar & office warm oak!
    ms.box(15.58, ms1 - ins, -2.40, md1 - ins, z0 - t, z0, "oak_flr")
    ms.box(-3.70, 0.50, 1.80, md1 - ins, z0 - t, z0, "terrazzo")
    ms.box(ns0 + ins, ns1 - ins, nd0, nd1 - ins, z0 - t, z0, "terrazzo")
    # 2F Ceilings (full continuous ceiling across main bar & North Lilly Skybridge)
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, md1 - ins, z1, z1 + t, "ceiling")
    ms.box(ns0 + ins, ns1 - ins, nd0, nd1 - ins, z1, z1 + t, "ceiling")

    # 2F Partitions (strictly aligned to N/S brick piers & stopped clear of West/East end-wall windows -> 0 bisected glazing!)
    add_partition(ms, -23.83, -5.40, 25.17, -5.40, z0, z1, doors=[(10.0, 11.4), (20.8, 22.4), (33.0, 34.6), (42.0, 43.6)], mk="plaster")
    add_partition(ms, -23.02, -2.40, 25.18, -2.40, z0, z1, doors=[(2.0, 3.6), (11.5, 13.1), (20.2, 22.4), (25.2, 26.4), (32.0, 33.6), (45.2, 46.8)], mk="plaster")
    for sx in (-14.23, -4.63, 6.17, 15.77, 25.17):
        add_partition(ms, sx, -12.56, sx, -5.40, z0, z1, doors=(), mk="plaster")
    for sx in (-13.42, -3.82, 1.18, 5.98, 15.58, 25.18):
        add_partition(ms, sx, -2.40, sx, 3.37, z0, z1, doors=(), mk="plaster")
    # Stairwell guardrail on 2F along South edge of open stair shaft
    mf.box(-3.65, 0.35, -2.28, -2.20, z0 + 0.92, z0 + 0.98, "iron")
    for k in range(10):
        mf.cyl_z(*A_FRM.xy(-3.55 + k * 0.42, -2.24), z0, z0 + 0.92, 0.014, 0.014, segs=8, mk="iron")
    add_exit_sign(mf, -14.2, -3.9, z1)
    add_exit_sign(mf, 6.0, -3.9, z1)

    # 1. WEST 2F PLANT GENETICS & MOLECULAR BIOLOGY WET LAB (s=[-30.4..-14.3], d=[-12.5..-5.5])
    # Open gallery passage on West end (s=[-30.4..-23.8]) -> both fume hoods sit cleanly along South corridor wall (-23.83..-14.23)!
    add_lab_island(mf, -29.0, -22.2, -9.6, -8.1, z0, with_shelf=True, with_microscopes=True, with_monitors=True)
    add_lab_island(mf, -21.0, -15.4, -9.6, -8.1, z0, with_shelf=True, with_microscopes=False, with_monitors=True)
    add_fume_hood(mf, -23.4, -21.0, -6.30, -5.52, z0, z1)
    add_fume_hood(mf, -18.8, -16.4, -6.30, -5.52, z0, z1)
    fr_gs2 = Frame2D(A_FRM.xy(-14.32, -8.0), A_FRM.xy(-14.32, -9.8))
    mf.art_panel(fr_gs2, 0.25, 1.55, -0.04, 0.0, z0 + 1.18, z0 + 2.48, "-D", "tex_safety", "charcoal")
    for sx_t in (-26.5, -22.0, -17.5): add_ceiling_troffer(mf, sx_t, -8.8, z1)
    lx, ly = A_FRM.xy(-22.5, -8.8)
    add_area_light("Light_Genetics_2F", lights_col, root, lx, ly, z1 - 0.18, 9.0, 4.0, 440.0)

    # 2. CONTROLLED-ENVIRONMENT PLANT GROWTH CHAMBER SUITE (s=[-14.1..-4.7], d=[-12.5..-5.5])!
    # 4 gleaming illuminated Conviron-style plant growth chambers lined cleanly East of Door 1 (s=[-13.83..-12.43])!
    for i in range(4):
        ca = -12.35 + i * 1.90
        add_growth_chamber(mf, ca, ca + 1.72, -6.75, -5.55, z0)
    # Center stainless plant-potting & phenotyping island + stools facing the 4 glowing chambers!
    add_lab_island(mf, -12.6, -6.2, -10.4, -9.1, z0, with_shelf=False, with_microscopes=True, with_monitors=True)
    fr_gc = Frame2D(A_FRM.xy(-4.72, -8.0), A_FRM.xy(-4.72, -9.8))
    mf.art_panel(fr_gc, 0.25, 1.55, -0.04, 0.0, z0 + 1.20, z0 + 2.48, "-D", "tex_safety", "charcoal")
    # Center South 2F Agronomy Microscopy Suite (s=[-4.5..+6.1], d=[-12.5..-5.5]) -> 100% furnished 2F floorplate!
    add_lab_island(mf, -3.2, 4.8, -9.6, -8.1, z0, with_shelf=True, with_microscopes=True, with_monitors=True)
    for sx_t in (-1.2, 2.8): add_ceiling_troffer(mf, sx_t, -8.8, z1)
    for sx_t in (-11.5, -7.2): add_ceiling_troffer(mf, sx_t, -8.2, z1)
    lx, ly = A_FRM.xy(-9.4, -8.8)
    add_area_light("Light_GrowthChambers", lights_col, root, lx, ly, z1 - 0.18, 6.0, 3.6, 380.0)

    # 3. 2F AGRONOMY SEMINAR & CONFERENCE ROOM (s=[6.1..15.5], d=[-2.3..+3.3])!
    # Long walnut conference table (10 seats + navy folios & laptops) + glowing Genomics Seminar screen facing +E!
    mf.box(8.0, 13.6, -0.35, 1.35, z0 + 0.72, z0 + 0.78, "walnut")
    for sx_p in (8.8, 10.8, 12.8):
        mf.box(sx_p - 0.14, sx_p + 0.14, 0.15, 0.85, z0, z0 + 0.72, "walnut")
    for sx_c in (8.6, 9.7, 10.8, 11.9, 13.0):
        add_office_chair(mf, sx_c, -0.82, z0, yaw_deg=90.0, mk="navy")
        add_office_chair(mf, sx_c, 1.82, z0, yaw_deg=-90.0, mk="navy")
        mf.box(sx_c - 0.14, sx_c + 0.14, -0.22, 0.04, z0 + 0.78, z0 + 0.80, "navy")
        mf.box(sx_c - 0.14, sx_c + 0.14, 0.96, 1.22, z0 + 0.78, z0 + 0.80, "navy")
    fr_sc = Frame2D(A_FRM.xy(6.10, 2.6), A_FRM.xy(6.10, -1.6))
    mf.art_panel(fr_sc, 0.35, 3.85, 0.0, 0.06, z0 + 1.05, z0 + 2.85, "+D", "tex_seminar", "charcoal")
    fr_wb = Frame2D(A_FRM.xy(15.48, 2.5), A_FRM.xy(15.48, -1.5))
    mf.art_panel(fr_wb, 0.40, 3.60, -0.05, 0.0, z0 + 1.10, z0 + 2.55, "-D", "tex_wb", "stainless")
    fr_sa = Frame2D(A_FRM.xy(11.4, -2.28), A_FRM.xy(14.6, -2.28))
    mf.art_panel(fr_sa, 0.25, 2.95, 0.0, 0.05, z0 + 1.20, z0 + 2.45, "+D", "tex_art", "walnut")
    for sx_t in (8.8, 12.8): add_ceiling_troffer(mf, sx_t, 0.5, z1)
    lx, ly = A_FRM.xy(10.8, 0.5)
    add_area_light("Light_Seminar_2F", lights_col, root, lx, ly, z1 - 0.18, 5.5, 3.0, 380.0)

    # 4. 2F FACULTY & GRADUATE RESEARCH OFFICES (s=[15.7..30.5], d=[-2.3..+3.3] & South East offices)
    for sx_o in (18.5, 22.8, 27.8):
        add_shaker_desk(mf, sx_o - 0.80, sx_o + 0.80, -0.60, 0.25, z0)
        add_monitor(mf, sx_o - 0.15, -0.05, z0 + 0.77, face="-D")
        add_office_chair(mf, sx_o - 0.10, -1.05, z0, yaw_deg=90.0, mk="navy")
        add_ceiling_troffer(mf, sx_o, 0.5, z1)
    fr_bk = Frame2D(A_FRM.xy(15.68, 2.2), A_FRM.xy(15.68, -1.4))
    add_bookcase(mf, fr_bk, 1.80, 2.60, z0, h=2.10, depth=0.34, seed=1952)
    fr_oa = Frame2D(A_FRM.xy(25.05, 2.2), A_FRM.xy(25.05, -1.2))
    mf.art_panel(fr_oa, 0.55, 2.85, -0.05, 0.0, z0 + 1.25, z0 + 2.45, "-D", "tex_art", "walnut")
    fr_ow = Frame2D(A_FRM.xy(17.5, -2.28), A_FRM.xy(21.2, -2.28))
    mf.art_panel(fr_ow, 0.25, 3.45, 0.0, 0.05, z0 + 1.15, z0 + 2.45, "+D", "tex_wb", "stainless")
    lx, ly = A_FRM.xy(20.5, 0.5)
    add_area_light("Light_Office_2F", lights_col, root, lx, ly, z1 - 0.18, 6.0, 3.0, 340.0)
    # 2F South-East Research Labs & Offices (s=[6.3..30.5], d=[-12.5..-5.5])
    add_lab_island(mf, 7.6, 14.4, -9.6, -8.1, z0, with_shelf=True, with_microscopes=True, with_monitors=False)
    add_lab_island(mf, 17.2, 23.8, -9.6, -8.1, z0, with_shelf=True, with_microscopes=False, with_monitors=True)
    add_shaker_desk(mf, 26.8, 28.8, -9.2, -8.2, z0)
    add_office_chair(mf, 27.8, -9.7, z0, yaw_deg=90.0, mk="navy")
    # 2F North-West Genetics Prep Lab (s=[-30.4..-3.9], d=[-2.3..+3.3])
    add_lab_island(mf, -28.6, -15.2, -0.2, 1.3, z0, with_shelf=True, with_microscopes=True, with_monitors=True)
    add_lab_island(mf, -12.0, -5.2, -0.2, 1.3, z0, with_shelf=True, with_microscopes=False, with_monitors=True)
    lx_nw2, ly_nw2 = A_FRM.xy(-20.0, 0.5)
    add_area_light("Light_NWLab_2F", lights_col, root, lx_nw2, ly_nw2, z1 - 0.18, 9.0, 3.0, 360.0)
    # 2F ADA Restroom (s=[1.26..5.90], d=[-2.32..3.32], frosted North window Z=4.75..6.55 -> 0 blocked glazing!)
    add_lsps_bath(ms, mf, 1.26, 5.90, -2.32, 3.32, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="2F",
                  south_door=(2.16, 3.44), north_win_z=(4.70, 6.60))

    # =========================================================================
    # BASEMENT LEVEL (Z_B = -3.45 .. Z_BC = -0.22m) — 1,163 SQ FT WALK-IN CLIMATE-CONTROLLED SEED STORAGE VAULT!
    # =========================================================================
    zb0, zb1 = Z_B, Z_BC
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, md1 - ins, zb0 - t, zb0, "concrete_flr")
    ms.box(ms0 + ins, -3.75, md0 + ins, md1 - ins, zb1, zb1 + t, "ceiling")
    ms.box(0.45, ms1 - ins, md0 + ins, md1 - ins, zb1, zb1 + t, "ceiling")
    ms.box(-3.75, 0.45, md0 + ins, -2.40, zb1, zb1 + t, "ceiling")
    ms.box(-3.75, 0.45, 1.85, md1 - ins, zb1, zb1 + t, "ceiling")
    # Walk-In Insulated Stainless Climate-Controlled Seed Vault (12.0m x 9.0m = 108 m2 = 1,163 sq ft EXACT Purdue report!)
    # Vault box: s=[-16.5..-4.5], d=[-11.8..-2.8] w/ wide insulated doorway on East face (s=-4.5, d=[-8.2..-6.4])!
    add_partition(ms, -16.5, -11.8, -4.5, -11.8, zb0, zb1, doors=(), thick=0.22, mk="stainless", base=False)
    add_partition(ms, -16.5,  -2.8, -4.5,  -2.8, zb0, zb1, doors=(), thick=0.22, mk="stainless", base=False)
    add_partition(ms, -16.5, -11.8, -16.5, -2.8, zb0, zb1, doors=(), thick=0.22, mk="stainless", base=False)
    add_partition(ms,  -4.5, -11.8,  -4.5, -2.8, zb0, zb1, doors=[(3.6, 5.4)], thick=0.22, mk="stainless", base=False)
    # 10 Heavy-Duty Galvanized Germplasm Shelving Racks (5 North bank + 5 South bank flanking wide center aisle!)
    for i in range(5):
        ra = -15.6 + i * 2.05
        add_seed_rack(mf, ra, ra + 1.85, -4.25, -3.15, zb0)
        add_seed_rack(mf, ra, ra + 1.85, -11.45, -10.35, zb0)
    # Center Vault Rolling Stainless Cart + Ceiling Evaporator Refrigeration Unit + Digital Climate Control Panel!
    mf.box(-11.4, -9.6, -7.8, -6.8, zb0 + 0.82, zb0 + 0.87, "stainless")
    for ox in (-11.3, -9.7):
        for oy in (-7.7, -6.9):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, zb0, zb0 + 0.82, "galv")
    mf.box(-11.1, -10.5, -7.6, -7.0, zb0 + 0.87, zb0 + 1.24, "bin_gold")
    mf.box(-10.3, -9.8, -7.6, -7.0, zb0 + 0.87, zb0 + 1.24, "bin_blue")
    # Overhead refrigeration evaporator unit mounted at West vault ceiling + glowing 4.0°C / 35% RH Vault Panel facing +E!
    mf.box(-16.1, -15.1, -8.5, -6.1, zb1 - 0.65, zb1 - 0.08, "stainless")
    fr_vp = Frame2D(A_FRM.xy(-16.32, -6.2), A_FRM.xy(-16.32, -8.4))
    mf.art_panel(fr_vp, 0.25, 1.95, 0.0, 0.06, zb0 + 1.15, zb0 + 2.30, "+D", "tex_vault", "charcoal")
    for sx_t in (-13.5, -10.5, -7.5): add_ceiling_troffer(mf, sx_t, -7.3, zb1)
    lx_v, ly_v = A_FRM.xy(-10.5, -7.3)
    add_area_light("Light_SeedVault_B", lights_col, root, lx_v, ly_v, zb1 - 0.18, 7.0, 3.2, 420.0, (0.92, 0.97, 1.0))
    # West Basement Soil Core Archive Racks (s=[-28..-19]) + East Mechanical / Chiller Plant!
    for i in range(4):
        ra_w = -28.0 + i * 2.20
        add_seed_rack(mf, ra_w, ra_w + 1.90, -10.5, -9.4, zb0)
        add_seed_rack(mf, ra_w, ra_w + 1.90, -4.5, -3.4, zb0)
    for sx_m in (4.5, 9.5, 14.5, 19.5, 24.5):
        mf.box(sx_m, sx_m + 2.6, -9.5, -7.5, zb0, zb0 + 1.65, "grinder_blu")
        mf.cyl_z(*A_FRM.xy(sx_m + 1.3, -8.5), zb0 + 1.65, zb1 - 0.02, 0.18, 0.18, segs=12, mk="galv")
