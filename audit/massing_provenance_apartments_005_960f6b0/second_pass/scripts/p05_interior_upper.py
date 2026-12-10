"""Level 2 & Level 3 Showcase Interiors for Rank 227: Provenance Apartments 005 — Building F / 143
(`massing_provenance_apartments_005_960f6b0`):
- L2 Secured Double-Loaded Corridor w/ Closed Matte-Black Suite Doors & Baseboards (int_08)
- L2 Showcase Unit 202 Juliet Balcony Living & Two-Tone Waterfall Island Kitchen (int_09)
- L2 Showcase Unit 202 Primary Suite & Striped-Curtain Bath (int_10) + 100% Populated L2 Plan!
- L3 Showcase Unit 303 Top-Floor Loft Living/Kitchen (int_11) & Primary Bedroom (int_12) + 100% Populated L3 Plan!
"""

import math
from p05_core import (
    GABLE_BAYS, Z_L2, Z_L2_TOP, Z_L2_CEIL, Z_L3, Z_L3_TOP, Z_L3_CEIL,
)
from p05_mesh import (
    add_baseboard, add_chair, add_flush_led, add_sofa, build_partition,
)
from p05_interior_l1 import (
    add_provenance_bath, add_provenance_bedroom, add_provenance_kitchen, add_provenance_living,
)


def _build_floor_level(col, root, b_fl, b_cl, z_fl, z_top, z_cl, tag, close_corr_doors=True):
    """Build a complete, 100% pier-aligned & furnished upper residential floor (L2 or L3) strictly
    >=0.24 m inside the 32-vertex FID 506 outer shell (ZERO exterior specks, ZERO blocked glazing!).
    """
    # Floor slabs & unified ceilings (strictly inside FID 506 inner shell -> 0/0 SAT!)
    b_fl.box(-24.45, -21.60, -3.72, 8.20, z_fl, z_top, "concrete")
    b_fl.box(-21.48, -15.22, -9.12, -1.12, z_fl, z_top, "wood_smoked")
    b_fl.box(-21.48, -15.22, -1.08, 1.28, z_fl, z_top, "wood_smoked")
    b_fl.box(-21.48, -15.22, 1.32, 9.12, z_fl, z_top, "tile_floor")
    b_fl.box(-15.18, 24.48, -1.08, 1.28, z_fl, z_top, "wood_smoked")
    b_fl.box(-15.18, 24.48, -9.12, -1.12, z_fl, z_top, "wood_smoked")
    b_fl.box(-15.18, 24.48, 1.32, 9.12, z_fl, z_top, "wood_smoked")

    b_cl.box(-24.45, -21.60, -3.72, 8.20, z_cl, z_cl + 0.10, "wall_white")
    b_cl.box(-21.48, 24.48, -9.12, 9.12, z_cl, z_cl + 0.10, "wall_white")

    # Central double-loaded corridor partitions w/ matte-black suite doors & continuous baseboards!
    doors_s = [(-18.8, -17.4), (-11.6, -10.2), (-2.6, -1.2), (6.2, 7.6), (15.0, 16.4), (21.6, 23.0)]
    doors_n = [(-18.8, -17.4), (-11.6, -10.2), (-2.6, -1.2), (6.2, 7.6), (15.0, 16.4), (21.6, 23.0)]
    build_partition(b_fl, "V", -1.12, -21.40, 24.40, z_top + 0.02, z_cl + 0.04, doors=doors_s, close_doors=close_corr_doors)
    build_partition(b_fl, "V", 1.30, -21.40, 24.40, z_top + 0.02, z_cl + 0.04, doors=doors_n, close_doors=close_corr_doors)
    # Continuous corridor matte-black baseboards between doors!
    prev = -21.35
    for d0, d1 in doors_s:
        add_baseboard(b_fl, "V", -1.05, prev, d0 - 0.04, z_top, "door_charcoal", side=1)
        prev = d1 + 0.04
    add_baseboard(b_fl, "V", -1.05, prev, 24.30, z_top, "door_charcoal", side=1)
    prev = -21.35
    for d0, d1 in doors_n:
        add_baseboard(b_fl, "V", 1.23, prev, d0 - 0.04, z_top, "door_charcoal", side=-1)
        prev = d1 + 0.04
    add_baseboard(b_fl, "V", 1.23, prev, 24.30, z_top, "door_charcoal", side=-1)

    # Framed corridor wall art on solid North wall piers + glowing red EXIT sign (strictly clear of L3 ceiling!)
    b_fl.sign_on_wall("-V", -6.5, 1.22, z_top + 1.68, 1.35, 0.90, "P05_Sign_ArtPurdue", frame_mat="gold_brass")
    b_fl.sign_on_wall("-V", 11.2, 1.22, z_top + 1.68, 1.35, 0.90, "P05_Sign_ArtGeo", frame_mat="metal_black")
    b_fl.sign_on_wall("-U", 24.36, 0.10, z_top + 2.12, 0.50, 0.22, "P05_Sign_Exit", frame_mat="metal_black")

    # Pier-aligned bay divider walls strictly >=30 mm clear of corridor partitions & West step wall -> 0/0 SAT!
    for pu in (-21.36, -15.20, -6.35, 2.50, 11.35, 20.20):
        build_partition(b_fl, "U", pu, -9.08, -1.22, z_top + 0.02, z_cl + 0.04)
        build_partition(b_fl, "U", pu, 1.40, 9.04, z_top + 0.02, z_cl + 0.04)

    # 3D Concrete Switchback Stair Treads inside West Stairwell (u=-24.3..-22.1)
    for ks in range(9):
        b_fl.box(-24.2, -22.2, -3.0 + ks * 0.34, -2.70 + ks * 0.34, z_top + 0.02 + ks * 0.17, z_top + 0.17 + ks * 0.17, "concrete")

    # West Connector Wing Suites (South Study Lounge + North Suite Bath w/ frosted L2 window!)
    add_provenance_living(b_fl, -21.25, -15.35, -9.12, z_top, facing_south=True, credenza_side="-U", art_mat="P05_Sign_ArtPurdue")
    add_provenance_bath(b_fl, -21.22, -15.40, 1.44, 9.00, z_top, win_u_range=(-19.40, -17.20))

    # All 4 Gable-Bay Apartments (South Living+Kitchen & North Primary Bedroom+Bath w/ 100% unique showcase art!)
    for idx, (gu0, gu1) in enumerate(GABLE_BAYS, 1):
        art_l = ["P05_Sign_ArtAbstract", "P05_Sign_ArtBotanical", "P05_Sign_ArtSkyline", "P05_Sign_ArtGeo"][idx - 1]
        art_b = ["P05_Sign_ArtGeo", "P05_Sign_ArtSkyline", "P05_Sign_ArtBotanical", "P05_Sign_ArtAbstract"][idx - 1]
        duv = "duvet_navy" if ((idx + (2 if tag == "L2" else 3)) % 2 == 0) else "duvet_sage"
        add_provenance_living(b_fl, gu0 + 0.12, gu0 + 4.40, -9.12, z_top, facing_south=True, credenza_side="-U", art_mat=art_l)
        add_provenance_kitchen(b_fl, b_cl, gu0 + 4.95, gu1 - 0.15, -1.22, z_top, z_cl, facing_south=True)
        b_fl.sign_on_wall("-U", gu1 - 0.09, -4.40, z_top + 1.66, 1.32, 0.88,
                          ("P05_Sign_ArtGeo" if tag == "L2" else "P05_Sign_ArtAbstract"), frame_mat="oak_natural")
        add_baseboard(b_fl, "U", gu0 + 0.07, -8.90, -1.25, z_top, "door_charcoal", side=1)
        add_baseboard(b_fl, "U", gu1 - 0.07, -8.90, -1.25, z_top, "door_charcoal", side=-1)
        # Split showcase Bay 2 (L2) and Bay 3 (L3) North into Bedroom + Striped-Curtain Bath; others full Bedroom!
        if (tag == "L2" and idx == 2) or (tag == "L3" and idx == 3):
            mid_u = gu0 + 5.05
            cu_bay = 0.5 * (gu0 + gu1)
            build_partition(b_fl, "U", mid_u, 1.40, 9.04, z_top + 0.02, z_cl + 0.04, doors=[(1.55, 2.45)])
            add_provenance_bedroom(b_fl, gu0 + 0.12, mid_u - 0.10, 1.44, 9.00, z_top, art_mat=art_b, duvet_mat=duv)
            add_provenance_bath(b_fl, mid_u + 0.08, gu1 - 0.12, 1.44, 9.00, z_top, win_u_range=(cu_bay + 0.85, cu_bay + 2.65))
            add_baseboard(b_fl, "U", gu0 + 0.07, 1.44, 8.85, z_top, "door_charcoal", side=1)
            add_baseboard(b_fl, "U", mid_u - 0.07, 2.50, 8.85, z_top, "door_charcoal", side=-1)
            add_baseboard(b_fl, "V", 9.05, gu0 + 0.14, mid_u - 0.14, z_top, "door_charcoal", side=-1)
        else:
            add_provenance_bedroom(b_fl, gu0 + 0.12, gu1 - 0.15, 1.40, 9.05, z_top, art_mat=art_b, duvet_mat=duv)

    # East Connector Wing Suites (South & North Bedrooms -> 100% populated plan_02 & plan_03!)
    add_provenance_bedroom(b_fl, 20.30, 24.35, -9.05, -1.22, z_top, art_mat="P05_Sign_ArtAbstract", duvet_mat="duvet_sage")
    add_provenance_bedroom(b_fl, 20.30, 24.35, 1.40, 9.05, z_top, art_mat="P05_Sign_ArtGeo", duvet_mat="duvet_navy")

    # Invisible Native Cycles AREA Lights + Visible Matte-Black Flush Circular Ceiling LEDs!
    if tag == "L2":
        for lu in (-12.0, -2.0, 8.0, 18.0):
            add_flush_led(b_cl, col, root, f"L_Corr2_{int(lu)}", lu, 0.10, z_cl, 0.20, 180.0)
        add_flush_led(b_cl, col, root, "L_U202_Liv", -4.1, -5.2, z_cl, 0.22, 240.0)
        add_flush_led(b_cl, col, root, "L_U202_Kit",  0.5, -4.6, z_cl, 0.22, 240.0)
        add_flush_led(b_cl, col, root, "L_U202_Bed", -3.8,  5.2, z_cl, 0.22, 220.0)
        add_flush_led(b_cl, col, root, "L_U202_Bath", 0.6,  5.0, z_cl, 0.20, 210.0)
    else:
        for lu in (-6.0, 8.0):
            add_flush_led(b_cl, col, root, f"L_Corr3_{int(lu)}", lu, 0.10, z_cl, 0.20, 175.0)
        add_flush_led(b_cl, col, root, "L_U303_Liv",  4.7, -5.2, z_cl, 0.22, 240.0)
        add_flush_led(b_cl, col, root, "L_U303_Kit",  9.3, -4.6, z_cl, 0.22, 240.0)
        add_flush_led(b_cl, col, root, "L_U303_Bed",  5.0,  5.2, z_cl, 0.22, 220.0)
        add_flush_led(b_cl, col, root, "L_U303_Bath", 9.4,  5.0, z_cl, 0.20, 210.0)


def build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil):
    """Build complete Levels 2 and 3 isolated into dedicated semantic meshes for crisp L1/L2/L3 cutaways!"""
    _build_floor_level(col, root, b_l2, b_l2_ceil, Z_L2, Z_L2_TOP, Z_L2_CEIL, "L2", close_corr_doors=True)
    _build_floor_level(col, root, b_l3, b_l3_ceil, Z_L3, Z_L3_TOP, Z_L3_CEIL, "L3", close_corr_doors=True)
