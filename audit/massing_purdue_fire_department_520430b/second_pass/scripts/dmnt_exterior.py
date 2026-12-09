"""Exterior architecture, roofs, doors, windows, site apron, flagpole, hydrant & landscaping for DMNT."""
import math
from dmnt_common import (
    GAP,
    U_W_EXT, U_W_REAR, U_BAY_W, U_BAY_E, U_EN_W, U_E_MAIN, U_E_BUMP,
    V_ADMIN_S, V_BAY_S, V_WEST_S, V_BUMP_N, V_WEST_N, V_BAY_N, V_EN_N,
    Z_HALL_TOP, Z_HALL_CEIL, Z_EN_TOP, Z_EN_CEIL, Z_WEST_TOP, Z_WEST_CEIL, Z_ADM_TOP, Z_ADM_CEIL,
    BAY_SPANS, BAY_CENTERS, BAY_DOOR_H,
    MeshBuilder, add_wall_u, add_wall_v, add_window_u, add_window_v, add_shrub_cluster,
)

T_BRK = 0.150
T_INT = 0.100
T_TOT = T_BRK + GAP + T_INT  # 0.254 m total wall thickness


def _add_dual_wall_u(mb_ext, mb_int, v_ext, inward_dir, u0, u1, z0, z1,
                     mat_ext, mat_int, openings=None):
    """Dual-wythe wall along U: exterior brick at v_ext, interior liner offset by inward_dir (+1 or -1)."""
    if inward_dir > 0:
        b0, b1 = v_ext, v_ext + T_BRK
        i0, i1 = b1 + GAP, b1 + GAP + T_INT
    else:
        b0, b1 = v_ext - T_BRK, v_ext
        i0, i1 = b0 - GAP - T_INT, b0 - GAP
    z1_int = 2.835 if abs(z1 - 2.86) < 0.01 else (3.395 if abs(z1 - 3.48) < 0.01 else z1)
    add_wall_u(mb_ext, b0, b1, u0, u1, z0, z1, mat_ext, openings=openings, uv_scale=0.55)
    add_wall_u(mb_int, i0, i1, u0 + T_TOT + GAP, u1 - T_TOT - GAP, z0, z1_int, mat_int, openings=openings, uv_scale=0.5)


def _add_dual_wall_v(mb_ext, mb_int, u_ext, inward_dir, v0, v1, z0, z1,
                     mat_ext, mat_int, openings=None):
    """Dual-wythe wall along V: exterior brick at u_ext, interior liner offset by inward_dir (+1 or -1)."""
    if inward_dir > 0:
        b0, b1 = u_ext, u_ext + T_BRK
        i0, i1 = b1 + GAP, b1 + GAP + T_INT
    else:
        b0, b1 = u_ext - T_BRK, u_ext
        i0, i1 = b0 - GAP - T_INT, b0 - GAP
    z1_int = 2.835 if abs(z1 - 2.86) < 0.01 else (3.395 if abs(z1 - 3.48) < 0.01 else z1)
    add_wall_v(mb_ext, b0, b1, v0, v1, z0, z1, mat_ext, openings=openings, uv_scale=0.55)
    add_wall_v(mb_int, i0, i1, v0 + GAP, v1 - GAP, z0, z1_int, mat_int, openings=openings, uv_scale=0.5)


def _add_sectional_bay_door(mb_doors, mb_glass, u0, u1, v_center, facing_south, mats):
    """White horizontal-ribbed sectional overhead bay door w/ 4 transparent single-sheet vision lites."""
    th = 0.055
    v0, v1 = v_center - th * 0.5, v_center + th * 0.5
    # 7 horizontal panels across Z = 0.01..3.64; panel #2 (Z=1.06..1.56) carries 4 vision lites
    z_bands = [
        (0.01, 0.53),
        (0.54, 1.05),
        (1.06, 1.56),  # vision-lite row (4 dark single-sheet glass panes!)
        (1.57, 2.08),
        (2.09, 2.60),
        (2.61, 3.12),
        (3.13, 3.63),
    ]
    for idx, (za, zb) in enumerate(z_bands):
        if idx != 2:
            mb_doors.add_box(u0 + GAP, u1 - GAP, v0, v1, za, zb, mats["door_white"])
            # Crisp dark panel-joint gasket strip at top of panel
            if idx < len(z_bands) - 1:
                mb_doors.add_box(u0 + GAP, u1 - GAP, v0 + 0.005, v1 - 0.005, zb + 0.001, zb + 0.009, mats["gasket_dark"])
        else:
            # Top & bottom white rails of vision-lite panel
            mb_doors.add_box(u0 + GAP, u1 - GAP, v0, v1, za, za + 0.065, mats["door_white"])
            mb_doors.add_box(u0 + GAP, u1 - GAP, v0, v1, zb - 0.065, zb, mats["door_white"])
            # 4 transparent vision lites separated by 5 white stiles
            n_lites = 4
            stile_w = 0.14
            total_w = (u1 - u0) - 2 * GAP
            lite_w = (total_w - (n_lites + 1) * stile_w) / n_lites
            gz0, gz1 = za + 0.065 + GAP, zb - 0.065 - GAP
            for k in range(n_lites + 1):
                su0 = u0 + GAP + k * (stile_w + lite_w)
                su1 = su0 + stile_w
                mb_doors.add_box(su0, su1, v0, v1, gz0, gz1, mats["door_white"])
                if k < n_lites:
                    lu0 = su1 + GAP
                    lu1 = su1 + lite_w - GAP
                    # Thin dark rubber gasket trim inside vision lite
                    gt = 0.018
                    mb_doors.add_box(lu0, lu1, v0 + 0.005, v1 - 0.005, gz0, gz0 + gt, mats["gasket_dark"])
                    mb_doors.add_box(lu0, lu1, v0 + 0.005, v1 - 0.005, gz1 - gt, gz1, mats["gasket_dark"])
                    mb_doors.add_box(lu0, lu0 + gt, v0 + 0.005, v1 - 0.005, gz0 + gt + GAP, gz1 - gt - GAP, mats["gasket_dark"])
                    mb_doors.add_box(lu1 - gt, lu1, v0 + 0.005, v1 - 0.005, gz0 + gt + GAP, gz1 - gt - GAP, mats["gasket_dark"])
                    # Single-sheet outward-normal transparent glass!
                    gu0, gu1 = lu0 + gt + GAP, lu1 - gt - GAP
                    ggz0, ggz1 = gz0 + gt + GAP, gz1 - gt - GAP
                    if facing_south:
                        mb_glass.add_quad_uv((gu0, v_center, ggz0), (gu1, v_center, ggz0),
                                             (gu1, v_center, ggz1), (gu0, v_center, ggz1), mats["glass"])
                    else:
                        mb_glass.add_quad_uv((gu1, v_center, ggz0), (gu0, v_center, ggz0),
                                             (gu0, v_center, ggz1), (gu1, v_center, ggz1), mats["glass"])
            mb_doors.add_box(u0 + GAP, u1 - GAP, v0 + 0.005, v1 - 0.005, zb + 0.001, zb + 0.009, mats["gasket_dark"])


def _add_stepped_fascia_ring(mb, u0, u1, v0, v1, z_bot, z_top, overhang, mats, skip_sides=()):
    """Overhanging Mid-Century stepped crimson-red metal fascia + dark recessed soffit (strict 0/0 SAT)."""
    eu0 = u0 - (0.0 if "W" in skip_sides else overhang)
    eu1 = u1 + (0.0 if "E" in skip_sides else overhang)
    ev0 = v0 - (0.0 if "S" in skip_sides else overhang)
    ev1 = v1 + (0.0 if "N" in skip_sides else overhang)
    ft = 0.09
    z_mid = z_bot + (z_top - z_bot) * 0.42
    ins = 0.025
    # Inner clear bounds strictly inside lower fascia boards on all non-skipped sides
    in_u0 = eu0 + (0.0 if "W" in skip_sides else ins + ft + GAP)
    in_u1 = eu1 - (0.0 if "E" in skip_sides else ins + ft + GAP)
    in_v0 = ev0 + (0.0 if "S" in skip_sides else ins + ft + GAP)
    in_v1 = ev1 - (0.0 if "N" in skip_sides else ins + ft + GAP)
    # S & N fascia strips run full width [eu0, eu1]; W & E tucked strictly between
    if "S" not in skip_sides:
        mb.add_box(eu0 + ins, eu1 - ins, ev0 + ins, ev0 + ins + ft, z_bot, z_mid - GAP, mats["fascia_red"])
        mb.add_box(eu0, eu1, ev0, ev0 + ft, z_mid, z_top, mats["fascia_red"])
        mb.add_box(in_u0, in_u1, in_v0, v0 - GAP, z_bot + 0.02, z_bot + 0.08, mats["soffit_dark"])
    if "N" not in skip_sides:
        mb.add_box(eu0 + ins, eu1 - ins, ev1 - ins - ft, ev1 - ins, z_bot, z_mid - GAP, mats["fascia_red"])
        mb.add_box(eu0, eu1, ev1 - ft, ev1, z_mid, z_top, mats["fascia_red"])
        mb.add_box(in_u0, in_u1, v1 + GAP, in_v1, z_bot + 0.02, z_bot + 0.08, mats["soffit_dark"])
    ws_v0_low = ev0 + (0.0 if "S" in skip_sides else ins + ft + GAP)
    ws_v1_low = ev1 - (0.0 if "N" in skip_sides else ins + ft + GAP)
    ws_v0_hi  = ev0 + (0.0 if "S" in skip_sides else ft + GAP)
    ws_v1_hi  = ev1 - (0.0 if "N" in skip_sides else ft + GAP)
    if "W" not in skip_sides:
        mb.add_box(eu0 + ins, eu0 + ins + ft, ws_v0_low, ws_v1_low, z_bot, z_mid - GAP, mats["fascia_red"])
        mb.add_box(eu0, eu0 + ft, ws_v0_hi, ws_v1_hi, z_mid, z_top, mats["fascia_red"])
        mb.add_box(in_u0, u0 - GAP, v0, v1, z_bot + 0.02, z_bot + 0.08, mats["soffit_dark"])
    if "E" not in skip_sides:
        mb.add_box(eu1 - ins - ft, eu1 - ins, ws_v0_low, ws_v1_low, z_bot, z_mid - GAP, mats["fascia_red"])
        mb.add_box(eu1 - ft, eu1, ws_v0_hi, ws_v1_hi, z_mid, z_top, mats["fascia_red"])
        mb.add_box(u1 + GAP, in_u1, v0, v1, z_bot + 0.02, z_bot + 0.08, mats["soffit_dark"])


def build_exterior(coll, root_obj, mats):
    """Build complete DMNT exterior shell, roofs, doors, windows, site apron, flagpole, hydrant & hedges."""
    mb_brick  = MeshBuilder("DMNT_Ext_BrickShell")
    mb_int_w  = MeshBuilder("DMNT_Int_PerimeterLiners")
    mb_fascia = MeshBuilder("DMNT_Ext_RoofFasciaAndDecks")
    mb_doors  = MeshBuilder("DMNT_Ext_BayAndEntryDoors")
    mb_frames = MeshBuilder("DMNT_Ext_WindowFramesAndTrim")
    mb_glass  = MeshBuilder("DMNT_Ext_ArchGlazing")
    mb_site   = MeshBuilder("DMNT_Site_ApronFenceFixtures")
    mb_shrubs = MeshBuilder("DMNT_Site_Landscaping")

    # =========================================================================
    # 1. ZONE A: CENTRAL 3-BAY DRIVE-THROUGH APPARATUS HALL (Z = 0.0..4.80 m)
    # =========================================================================
    # South 3-bay facade (V_BAY_S = -12.519, U = U_BAY_W..U_BAY_E)
    south_bay_ops = [(a, b, 0.0, BAY_DOOR_H) for (a, b) in BAY_SPANS]
    # Brick masonry piers up to concrete lintel beam (Z = 3.66), plus crimson metal pier cladding between bays
    add_wall_u(mb_brick, V_BAY_S, V_BAY_S + T_BRK, U_BAY_W, U_BAY_E, 0.0, 3.65,
               mats["brick"], openings=south_bay_ops, uv_scale=0.55)
    add_wall_u(mb_int_w, V_BAY_S + T_BRK + GAP, V_BAY_S + T_TOT, U_BAY_W + T_TOT + GAP, U_BAY_E - T_TOT - GAP,
               0.0, Z_HALL_CEIL, mats["cmu_wall"], openings=south_bay_ops, uv_scale=0.5)
    # Crimson painted steel/brick pier facing strips between Bays 1-2 & 2-3 (exact sv_01/sv_04 match!)
    for pu0, pu1 in [(-5.67, -5.29), (-1.67, -1.29)]:
        mb_frames.add_box(pu0, pu1, V_BAY_S - 0.022, V_BAY_S - GAP, 0.01, 3.64, mats["fascia_red"])
    # Raw precast light-buff concrete header beam strictly in exterior wythe across South bays (Z = 3.66..4.39)
    mb_fascia.add_box(U_BAY_W, U_BAY_E - GAP, V_BAY_S - 0.08, V_BAY_S + T_BRK, 3.66, 4.39, mats["concrete"])
    # 3 exterior dark-bronze floodlight wall-packs centered above Bays 1, 2, 3
    for bc in BAY_CENTERS:
        mb_frames.add_box(bc - 0.14, bc + 0.14, V_BAY_S - 0.24, V_BAY_S - 0.085, 3.92, 4.08, mats["bronze_frame"])
        mb_frames.add_box(bc - 0.11, bc + 0.11, V_BAY_S - 0.245, V_BAY_S - 0.09, 3.90, 3.916, mats["led_fixture"])

    # North drive-through rear facade (V_BAY_N = +9.177, U = U_W_REAR..U_EN_W)
    north_bay_ops = [(a, b, 0.0, BAY_DOOR_H) for (a, b) in BAY_SPANS] + [(3.15, 4.10, 0.0, 2.15)]
    _add_dual_wall_u(mb_brick, mb_int_w, V_BAY_N, -1, U_W_REAR, U_EN_W, 0.0, 4.33,
                     mats["brick"], mats["cmu_wall"], openings=north_bay_ops)
    # Rear steel personnel exit door at U=3.15..4.10
    mb_doors.add_box(3.16, 4.09, V_BAY_N - 0.11, V_BAY_N - 0.05, 0.01, 2.14, mats["door_white"])
    mb_frames.add_box(3.15, 4.10, V_BAY_N - 0.14, V_BAY_N - 0.115, 2.10, 2.15, mats["bronze_frame"])
    # 6 White sectional overhead bay doors (3 South + 3 North) w/ 4 transparent single-sheet vision lites each!
    for a, b in BAY_SPANS:
        _add_sectional_bay_door(mb_doors, mb_glass, a, b, V_BAY_S + 0.09, True, mats)
        _add_sectional_bay_door(mb_doors, mb_glass, a, b, V_BAY_N - 0.09, False, mats)

    # Apparatus Hall West exterior walls:
    # Lower return step v13..v00 (U_BAY_W, V_BAY_S..V_WEST_S) + seamless interior CMU corner closure to V_WEST_S+0.255!
    add_wall_v(mb_brick, U_BAY_W, U_BAY_W + T_BRK, V_BAY_S + T_BRK + GAP, V_WEST_S - GAP, 0.0, 4.33, mats["brick"], uv_scale=0.55)
    add_wall_v(mb_int_w, U_BAY_W + T_BRK + GAP, U_BAY_W + T_TOT, V_BAY_S + T_TOT + GAP, V_WEST_S + 0.255, 0.024, Z_HALL_CEIL, mats["cmu_wall"], uv_scale=0.5)
    # Upper clerestory wall above West Wing roof (U_BAY_W, V_WEST_S..V_WEST_N, Z = 3.68..4.33)
    mb_brick.add_box(U_BAY_W, U_BAY_W + T_BRK, V_WEST_S, V_WEST_N, Z_WEST_TOP + GAP, 4.33, mats["brick"], 0.55)
    # Rear-West alcove step wall v03..v04 (U_W_REAR, V_WEST_N..V_BAY_N) w/ high window cleanly ABOVE 2.02 m lockers!
    _add_dual_wall_v(mb_brick, mb_int_w, U_W_REAR, +1, V_WEST_N + T_BRK + GAP, V_BAY_N - T_BRK - GAP, 0.0, 4.33,
                     mats["brick"], mats["cmu_wall"], openings=[(4.0, 5.4, 2.18, 2.88)])
    add_window_v(mb_frames, mb_glass, 4.0, 5.4, U_W_REAR, U_W_REAR + T_TOT, 2.18, 2.88, False,
                 mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # Close step wall between U_W_REAR and U_BAY_W at V_WEST_N FULL HEIGHT (Z = 0.0..4.33) + interior CMU liner!
    mb_brick.add_box(U_W_REAR, U_BAY_W - GAP, V_WEST_N, V_WEST_N + T_BRK, 0.0, 4.33, mats["brick"], 0.55)
    mb_int_w.add_box(U_W_REAR + T_TOT + GAP, U_BAY_W + T_BRK, V_WEST_N + T_BRK + GAP, V_WEST_N + T_TOT, 0.024, Z_HALL_CEIL, mats["cmu_wall"], 0.5)
    # Apparatus Hall East upper wall rising above East-South Wing roof (U_EN_W, V_BAY_S..V_BAY_N, Z = 3.31..4.33)
    # Note: South segment U_BAY_E..U_EN_W above Admin wing + FULL interior CMU liner sealing U_BAY_E..U_EN_W at V_BAY_S!
    mb_brick.add_box(U_BAY_E + GAP, U_EN_W - GAP, V_BAY_S, V_BAY_S + T_BRK, Z_ADM_TOP + GAP, 4.33, mats["brick"], 0.55)
    mb_int_w.add_box(U_BAY_E - T_TOT + GAP, U_EN_W - T_TOT - GAP, V_BAY_S + T_BRK + GAP, V_BAY_S + T_TOT, 0.024, Z_HALL_CEIL, mats["cmu_wall"], 0.5)
    mb_brick.add_box(U_EN_W - T_BRK, U_EN_W, V_BAY_S + T_BRK + GAP, V_BAY_N - T_BRK - GAP, Z_ADM_TOP + GAP, 4.33, mats["brick"], 0.55)

    # Signature Mid-Century exposed light-concrete projecting roof-beam tails on BOTH East & West eaves (sv_06 & sv_08!)
    beam_vs = [-11.2, -8.8, -6.4, -4.0, -1.6, 0.8, 3.2, 5.6, 8.0]
    for bv in beam_vs:
        # East side beam tails projecting out over East Admin roof
        mb_fascia.add_box(U_EN_W + GAP, U_EN_W + 0.44, bv - 0.14, bv + 0.14, 4.06, 4.33, mats["concrete"])
        # West side beam tails projecting out over West Wing roof / rear apron
        wu = U_BAY_W if bv < V_WEST_N else U_W_REAR
        mb_fascia.add_box(wu - 0.44, wu - GAP, bv - 0.14, bv + 0.14, 4.06, 4.33, mats["concrete"])

    # Apparatus Hall UNIFIED watertight L-shaped crimson fascia & standing-seam roof deck (ZERO double-fascia horn!)
    oh = 0.50
    zb, zt = 4.40, Z_HALL_TOP
    zm = zb + (zt - zb) * 0.42
    ft, ins = 0.09, 0.025
    # South fascia + soffit
    mb_fascia.add_box(U_BAY_W - oh + ins, U_EN_W + oh - ins, V_BAY_S - oh + ins, V_BAY_S - oh + ins + ft, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_BAY_W - oh, U_EN_W + oh, V_BAY_S - oh, V_BAY_S - oh + ft, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_BAY_W - oh + ins + ft + GAP, U_EN_W + oh - ins - ft - GAP, V_BAY_S - oh + ins + ft + GAP, V_BAY_S - GAP, zb + 0.02, zb + 0.08, mats["soffit_dark"])
    # North fascia + soffit (full width from U_W_REAR-oh to U_EN_W+oh!)
    mb_fascia.add_box(U_W_REAR - oh + ins, U_EN_W + oh - ins, V_BAY_N + oh - ins - ft, V_BAY_N + oh - ins, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh, U_EN_W + oh, V_BAY_N + oh - ft, V_BAY_N + oh, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh + ins + ft + GAP, U_EN_W + oh - ins - ft - GAP, V_BAY_N + GAP, V_BAY_N + oh - ins - ft - GAP, zb + 0.02, zb + 0.08, mats["soffit_dark"])
    # East fascia + soffit
    mb_fascia.add_box(U_EN_W + oh - ins - ft, U_EN_W + oh - ins, V_BAY_S - oh + ins + ft + GAP, V_BAY_N + oh - ins - ft - GAP, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_EN_W + oh - ft, U_EN_W + oh, V_BAY_S - oh + ft + GAP, V_BAY_N + oh - ft - GAP, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_EN_W + GAP, U_EN_W + oh - ins - ft - GAP, V_BAY_S, V_BAY_N, zb + 0.02, zb + 0.08, mats["soffit_dark"])
    # Stepped West fascia (ONE continuous L-shaped perimeter edge — zero double fascia horn!)
    v_jog = V_WEST_N - oh
    mb_fascia.add_box(U_BAY_W - oh + ins, U_BAY_W - oh + ins + ft, V_BAY_S - oh + ins + ft + GAP, v_jog - GAP, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_BAY_W - oh, U_BAY_W - oh + ft, V_BAY_S - oh + ft + GAP, v_jog - GAP, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_BAY_W - oh + ins + ft + GAP, U_BAY_W - GAP, V_BAY_S, v_jog + ins + ft, zb + 0.02, zb + 0.08, mats["soffit_dark"])
    # Jog E-W fascia at v_jog connecting U_W_REAR-oh to U_BAY_W-oh+ft
    mb_fascia.add_box(U_W_REAR - oh + ins, U_BAY_W - oh + ins + ft, v_jog + ins, v_jog + ins + ft, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh, U_BAY_W - oh + ft, v_jog, v_jog + ft, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh + ins + ft + GAP, U_BAY_W - GAP, v_jog + ins + ft + GAP, V_WEST_N - GAP, zb + 0.02, zb + 0.08, mats["soffit_dark"])
    # North-West alcove West fascia leg
    mb_fascia.add_box(U_W_REAR - oh + ins, U_W_REAR - oh + ins + ft, v_jog + ins + ft + GAP, V_BAY_N + oh - ins - ft - GAP, zb, zm - GAP, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh, U_W_REAR - oh + ft, v_jog + ft + GAP, V_BAY_N + oh - ft - GAP, zm, zt, mats["fascia_red"])
    mb_fascia.add_box(U_W_REAR - oh + ins + ft + GAP, U_W_REAR - GAP, V_WEST_N, V_BAY_N, zb + 0.02, zb + 0.08, mats["soffit_dark"])

    # Continuous watertight Light-Gray Standing-Seam Metal Roof Deck spanning the ENTIRE L-shape right to fascia!
    mb_fascia.add_box(U_BAY_W - oh + ins + ft + GAP, U_EN_W + oh - ins - ft - GAP, V_BAY_S - oh + ins + ft + GAP, V_WEST_N - GAP, 4.49, 4.62, mats["roof_metal"])
    mb_fascia.add_box(U_W_REAR - oh + ins + ft + GAP, U_EN_W + oh - ins - ft - GAP, V_WEST_N, V_BAY_N + oh - ins - ft - GAP, 4.49, 4.62, mats["roof_metal"])
    # 16 crisp N-S standing-seam ribs across full continuous roof deck
    for k in range(16):
        su = U_W_REAR + 0.15 + k * 0.98
        if su < U_EN_W - 0.15:
            rv0 = (V_WEST_N + 0.05) if su < U_BAY_W else (V_BAY_S + 0.05)
            mb_fascia.add_box(su - 0.018, su + 0.018, rv0, V_BAY_N - 0.05, 4.624, 4.68, mats["roof_metal"])
    # 2 Rooftop exhaust fans + PUFD VHF radio antenna mast on Apparatus Hall roof (strictly between ribs!)
    for fu, fv in [(-6.45, 2.5), (-0.52, 5.2)]:
        mb_fascia.add_box(fu - 0.36, fu + 0.36, fv - 0.36, fv + 0.36, 4.625, 4.92, mats["stainless"])
        mb_fascia.add_box(fu - 0.42, fu + 0.42, fv - 0.42, fv + 0.42, 4.925, 5.10, mats["roof_metal"])
    mb_fascia.add_cyl_z(3.6, 7.6, 4.625, 6.45, 0.025, mats["chrome"], segs=8)

    # =========================================================================
    # 2. ZONE B: WEST 1-STORY SUPPORT / WORKSHOP WING (Z = 0.0..3.70 m)
    # =========================================================================
    # South facade (V_WEST_S = -11.548, U = U_W_EXT..U_BAY_W): white exit door + 2 small square windows (sv_06!)
    west_s_ops = [(-14.70, -13.85, 1.32, 2.18), (-12.90, -12.05, 1.32, 2.18), (-11.05, -10.10, 0.0, 2.15)]
    _add_dual_wall_u(mb_brick, mb_int_w, V_WEST_S, +1, U_W_EXT, U_BAY_W - GAP, 0.0, 3.30,
                     mats["brick"], mats["cmu_wall"], openings=west_s_ops)
    for wu0, wu1 in [(-14.70, -13.85), (-12.90, -12.05)]:
        add_window_u(mb_frames, mb_glass, wu0, wu1, V_WEST_S, V_WEST_S + T_TOT, 1.32, 2.18, True,
                     mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=1)
    # Flush white painted steel exit door adjacent to Bay 1 (matches sv_06!, strictly clear of bronze frame!)
    mb_doors.add_box(-11.005, -10.145, V_WEST_S + 0.04, V_WEST_S + 0.10, 0.01, 2.10, mats["door_white"])
    mb_frames.add_box(-11.045, -11.015, V_WEST_S + 0.01, V_WEST_S + 0.14, 0.01, 2.104, mats["bronze_frame"])
    mb_frames.add_box(-10.135, -10.105, V_WEST_S + 0.01, V_WEST_S + 0.14, 0.01, 2.104, mats["bronze_frame"])
    mb_frames.add_box(-11.045, -10.105, V_WEST_S + 0.01, V_WEST_S + 0.14, 2.11, 2.145, mats["bronze_frame"])
    mb_frames.add_box(-10.28, -10.22, V_WEST_S - 0.02, V_WEST_S + 0.035, 1.00, 1.06, mats["chrome"])

    # West facade (U_W_EXT = -15.781, V_WEST_S..V_WEST_N): 2 horizontal workshop windows
    west_w_ops = [(-6.80, -5.20, 1.65, 2.35), (-1.50, 0.10, 1.65, 2.35)]
    _add_dual_wall_v(mb_brick, mb_int_w, U_W_EXT, +1, V_WEST_S + T_BRK + GAP, V_WEST_N - T_BRK - GAP, 0.0, 3.30,
                     mats["brick"], mats["cmu_wall"], openings=west_w_ops)
    for wv0, wv1 in [(-6.80, -5.20), (-1.50, 0.10)]:
        add_window_v(mb_frames, mb_glass, wv0, wv1, U_W_EXT, U_W_EXT + T_TOT, 1.65, 2.35, False,
                     mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)

    # North facade of West Wing (V_WEST_N = +1.537, U_W_EXT..U_W_REAR)
    _add_dual_wall_u(mb_brick, mb_int_w, V_WEST_N, -1, U_W_EXT, U_W_REAR - GAP, 0.0, 3.30,
                     mats["brick"], mats["cmu_wall"])
    # West Wing overhanging stepped crimson fascia (stop North edge strictly West of U_W_REAR rear-alcove wall!)
    _add_stepped_fascia_ring(mb_fascia, U_W_EXT, U_W_REAR - GAP, V_WEST_S, V_WEST_N, 3.31, Z_WEST_TOP, 0.36, mats, skip_sides=("E",))
    _add_stepped_fascia_ring(mb_fascia, U_W_REAR + 0.02, U_BAY_W - 0.01, V_WEST_S, V_WEST_N, 3.31, Z_WEST_TOP, 0.36, mats, skip_sides=("W", "E", "N"))
    mb_fascia.add_box(U_W_EXT + 0.02, U_BAY_W - 0.02, V_WEST_S + 0.02, V_WEST_N - 0.02, 3.36, 3.52, mats["roof_epdm"])
    # Rooftop square exhaust vent visible on West wing in sv_02/aerial
    mb_fascia.add_box(-13.6, -12.6, -6.4, -5.4, 3.525, 3.92, mats["stainless"])
    mb_fascia.add_box(-13.68, -12.52, -6.48, -5.32, 3.925, 4.02, mats["roof_metal"])

    # =========================================================================
    # 3. ZONE C: EAST-SOUTH ADMIN / WATCH / DAYROOM / KITCHEN WING (Z = 0.0..3.30 m)
    # =========================================================================
    # Articulated South facade matching sv_05_closeup_east_plaque.jpg 1:1!!
    # (a) SW Recessed Entry & Watch Bay: U = U_BAY_E..7.60 at V_REC_SW = -15.15
    V_REC_SW = -15.15
    sw_rec_ops = [(3.18, 4.16, 0.0, 2.18), (4.48, 5.72, 0.50, 2.42)]
    _add_dual_wall_u(mb_brick, mb_int_w, V_REC_SW, +1, U_BAY_E + GAP, 7.60 - GAP, 0.0, 2.86,
                     mats["brick"], mats["drywall"], openings=sw_rec_ops)
    # Recessed Front Entry full-glass dark-bronze aluminum door (3.18..4.16)
    mb_frames.add_box(3.18 + GAP, 4.16 - GAP, V_REC_SW + 0.04, V_REC_SW + 0.14, 2.13, 2.175, mats["bronze_frame"])
    mb_frames.add_box(3.18 + GAP, 3.24, V_REC_SW + 0.04, V_REC_SW + 0.14, 0.01, 2.125, mats["bronze_frame"])
    mb_frames.add_box(4.10, 4.16 - GAP, V_REC_SW + 0.04, V_REC_SW + 0.14, 0.01, 2.125, mats["bronze_frame"])
    # Bottom aluminum kickplate + horizontal push bar + single-sheet clear glazing!
    mb_doors.add_box(3.245, 4.095, V_REC_SW + 0.06, V_REC_SW + 0.11, 0.01, 0.28, mats["bronze_frame"])
    mb_doors.add_box(3.245, 4.095, V_REC_SW + 0.06, V_REC_SW + 0.11, 0.98, 1.05, mats["chrome"])
    mb_glass.add_quad_uv((3.245, V_REC_SW + 0.085, 0.285), (4.095, V_REC_SW + 0.085, 0.285),
                         (4.095, V_REC_SW + 0.085, 0.975), (3.245, V_REC_SW + 0.085, 0.975), mats["glass"])
    mb_glass.add_quad_uv((3.245, V_REC_SW + 0.085, 1.055), (4.095, V_REC_SW + 0.085, 1.055),
                         (4.095, V_REC_SW + 0.085, 2.125), (3.245, V_REC_SW + 0.085, 2.125), mats["glass"])
    # Door access keypad on left brick jamb
    mb_frames.add_box(3.01, 3.13, V_REC_SW - 0.04, V_REC_SW - GAP, 1.24, 1.44, mats["stainless"])
    # Tall Watch Office Picture Window (4.48..5.72, Z=0.50..2.42)
    add_window_u(mb_frames, mb_glass, 4.48, 5.72, V_REC_SW, V_REC_SW + T_TOT, 0.50, 2.42, True,
                 mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2, add_sill=False)
    # Low red-brick planter bench w/ limestone coping cap right below Watch window (sv_05!)
    mb_brick.add_box(4.32, 7.56, V_ADMIN_S, V_REC_SW - GAP, 0.0, 0.36, mats["brick"], 0.55)
    mb_frames.add_box(4.29, 7.58, V_ADMIN_S - 0.03, V_REC_SW - GAP, 0.364, 0.43, mats["limestone"])
    # Small square wall-mounted dark-framed AC louver right of Watch window (sv_05!)
    mb_frames.add_box(6.35, 6.95, V_REC_SW - 0.06, V_REC_SW - GAP, 1.65, 2.10, mats["bronze_frame"])
    for k in range(5):
        lz = 1.70 + k * 0.075
        mb_frames.add_box(6.39, 6.91, V_REC_SW - 0.075, V_REC_SW - 0.064, lz, lz + 0.03, mats["stainless"])

    # (b) Protruding Center Plaque Bay: U = 7.60..12.00 flush at V_ADMIN_S = -15.751 (full-width interior drywall!)
    mb_brick.add_box(7.60, 7.60 + T_BRK, V_ADMIN_S, V_REC_SW - GAP, 0.0, 2.86, mats["brick"], 0.55)
    mb_brick.add_box(12.00 - T_BRK, 12.00, V_ADMIN_S, -15.40 - GAP, 0.0, 2.86, mats["brick"], 0.55)
    add_wall_u(mb_brick, V_ADMIN_S, V_ADMIN_S + T_BRK, 7.60 + T_BRK + GAP, 12.00 - T_BRK - GAP, 0.0, 2.86, mats["brick"], uv_scale=0.55)
    add_wall_u(mb_int_w, V_ADMIN_S + T_BRK + GAP, V_ADMIN_S + T_TOT, 7.60 + T_BRK + GAP, 12.00 - T_BRK - GAP, 0.0, 2.835, mats["drywall"], uv_scale=0.5)
    # Iconic Limestone/Bronze "PURDUE | FIRE DEPARTMENT" Station Plaque centered on protruding brick bay!
    pu0, pu1, pz0, pz1 = 9.18, 10.42, 1.30, 2.38
    mb_frames.add_box(pu0 - 0.035, pu1 + 0.035, V_ADMIN_S - 0.065, V_ADMIN_S - GAP, pz0 - 0.035, pz1 + 0.035, mats["bronze_frame"])
    mb_frames.add_quad_uv((pu0, V_ADMIN_S - 0.070, pz0), (pu1, V_ADMIN_S - 0.070, pz0),
                          (pu1, V_ADMIN_S - 0.070, pz1), (pu0, V_ADMIN_S - 0.070, pz1), mats["tex_plaque"])

    # (c) SE Recessed Corner Bay: U = 12.00..U_E_BUMP at V_REC_SE = -15.40 w/ full-width drywall liner (0 brick behind bookcase!)
    V_REC_SE = -15.40
    se_ops = [(13.70, 15.35, 1.95, 2.65)]
    add_wall_u(mb_brick, V_REC_SE, V_REC_SE + T_BRK, 12.00 + GAP, U_E_BUMP, 0.0, 2.86, mats["brick"], openings=se_ops, uv_scale=0.55)
    add_wall_u(mb_int_w, V_REC_SE + T_BRK + GAP, V_REC_SE + T_TOT, 11.88, U_E_BUMP - T_TOT - GAP, 0.0, 2.835, mats["drywall"], openings=se_ops, uv_scale=0.5)
    add_window_u(mb_frames, mb_glass, 13.70, 15.35, V_REC_SE, V_REC_SE + T_TOT, 1.95, 2.65, True,
                 mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)

    # Admin Wing West return wall v11..v12 (U_BAY_E = +2.944, V_REC_SW..V_BAY_S)
    _add_dual_wall_v(mb_brick, mb_int_w, U_BAY_E, +1, V_REC_SW + T_BRK + GAP, V_BAY_S - GAP, 0.0, 2.86,
                     mats["brick"], mats["drywall"])

    # SE Bump-out East wall v10..v09 (U_E_BUMP = +16.153, V_REC_SE..V_BUMP_N): side door + Chief's window (sv_08!)
    se_e_ops = [(-14.20, -13.25, 0.0, 2.15), (-11.50, -9.80, 1.35, 2.22)]
    _add_dual_wall_v(mb_brick, mb_int_w, U_E_BUMP, -1, V_REC_SE + T_BRK + GAP, V_BUMP_N - T_BRK - GAP, 0.0, 2.86,
                     mats["brick"], mats["drywall"], openings=se_e_ops)
    # SE side personnel door w/ full interior bronze door casing (0 exposed brick on jamb!)
    mb_doors.add_box(U_E_BUMP - 0.11, U_E_BUMP - 0.05, -14.15, -13.30, 0.01, 2.11, mats["roof_metal"])
    mb_frames.add_box(U_E_BUMP - T_TOT, U_E_BUMP - 0.01, -14.195, -14.155, 0.01, 2.11, mats["bronze_frame"])
    mb_frames.add_box(U_E_BUMP - T_TOT, U_E_BUMP - 0.01, -13.295, -13.255, 0.01, 2.11, mats["bronze_frame"])
    mb_frames.add_box(U_E_BUMP - T_TOT, U_E_BUMP - 0.01, -14.195, -13.255, 2.115, 2.148, mats["bronze_frame"])
    mb_frames.add_box(U_E_BUMP - 0.045, U_E_BUMP + 0.01, -13.42, -13.36, 1.00, 1.06, mats["chrome"])
    add_window_v(mb_frames, mb_glass, -11.50, -9.80, U_E_BUMP, U_E_BUMP - T_TOT, 1.35, 2.22, True,
                 mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # Bump-out North return step v09..v08 (V_BUMP_N = -6.221, U_E_MAIN..U_E_BUMP)
    _add_dual_wall_u(mb_brick, mb_int_w, V_BUMP_N, -1, U_E_MAIN + GAP, U_E_BUMP, 0.0, 2.86,
                     mats["brick"], mats["drywall"])

    # East Mid Wing East facade (U_E_MAIN = +14.683, V_BUMP_N..V_BAY_N): crew patio door + 4 dayroom/kitchen/training windows (sv_08!)
    e_mid_ops = [
        (-5.40, -3.90, 1.35, 2.22),
        (-3.15, -2.20, 0.0,  2.15),  # crew patio side entry door under green awning
        ( 0.20,  1.80, 1.35, 2.22),
        ( 2.80,  4.40, 1.35, 2.22),
        ( 6.20,  7.80, 1.35, 2.22),
    ]
    _add_dual_wall_v(mb_brick, mb_int_w, U_E_MAIN, -1, V_BUMP_N + GAP, V_BAY_N - GAP, 0.0, 2.86,
                     mats["brick"], mats["drywall"], openings=e_mid_ops)
    for wv0, wv1 in [(-5.40, -3.90), (0.20, 1.80), (2.80, 4.40), (6.20, 7.80)]:
        add_window_v(mb_frames, mb_glass, wv0, wv1, U_E_MAIN, U_E_MAIN - T_TOT, 1.35, 2.22, True,
                     mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # Crew patio door w/ TRUE punched vision-lite opening (0 blocked glazing!) + dark-green awning (sv_08!)
    mb_doors.add_box(U_E_MAIN - 0.11, U_E_MAIN - 0.05, -3.14, -2.21, 0.01, 1.14, mats["bronze_frame"])
    mb_doors.add_box(U_E_MAIN - 0.11, U_E_MAIN - 0.05, -3.14, -2.21, 1.96, 2.14, mats["bronze_frame"])
    mb_doors.add_box(U_E_MAIN - 0.11, U_E_MAIN - 0.05, -3.14, -2.96, 1.145, 1.955, mats["bronze_frame"])
    mb_doors.add_box(U_E_MAIN - 0.11, U_E_MAIN - 0.05, -2.39, -2.21, 1.145, 1.955, mats["bronze_frame"])
    mb_glass.add_quad_uv((U_E_MAIN - 0.08, -2.95, 1.15), (U_E_MAIN - 0.08, -2.40, 1.15),
                         (U_E_MAIN - 0.08, -2.40, 1.95), (U_E_MAIN - 0.08, -2.95, 1.95), mats["glass"])
    mb_frames.add_box(U_E_MAIN + GAP, U_E_MAIN + 0.92, -3.45, -1.90, 2.25, 2.68, mats["awning_green"])

    # East-South Admin Wing deep overhanging stepped crimson-red flat fascia (Z = 2.87..3.30) + EPDM roof!
    # Stop West fascia strictly South of Apparatus Hall V_BAY_S so zero clash with Bay 3 pier!
    _add_stepped_fascia_ring(mb_fascia, U_BAY_E, U_E_BUMP, V_ADMIN_S, V_BAY_S - 0.04, 2.87, Z_ADM_TOP, 0.52, mats, skip_sides=("N",))
    _add_stepped_fascia_ring(mb_fascia, U_EN_W + 0.02, U_E_BUMP, V_BAY_S, V_BUMP_N, 2.87, Z_ADM_TOP, 0.52, mats, skip_sides=("W", "S", "N"))
    _add_stepped_fascia_ring(mb_fascia, U_EN_W + 0.02, U_E_MAIN, V_BUMP_N, V_BAY_N - 0.14, 2.87, Z_ADM_TOP, 0.42, mats, skip_sides=("W", "S", "N"))
    # Deep soffit ceiling covering recessed SW entry/watch bay and SE bay cleanly!
    mb_fascia.add_box(U_BAY_E + 0.02, 7.59, V_ADMIN_S + 0.04, V_REC_SW - GAP, 2.87, 2.94, mats["soffit_dark"])
    mb_fascia.add_box(12.01, U_E_BUMP - 0.02, V_ADMIN_S + 0.04, V_REC_SE - GAP, 2.87, 2.94, mats["soffit_dark"])
    # Flat EPDM roof decks on Zone C (strictly South of V_BAY_S or East of U_EN_W!)
    mb_fascia.add_box(U_BAY_E + 0.02, U_E_BUMP - 0.02, V_ADMIN_S + 0.02, V_BAY_S - 0.04, 2.95, 3.14, mats["roof_epdm"])
    mb_fascia.add_box(U_EN_W + 0.02, U_E_BUMP - 0.02, V_BAY_S, V_BUMP_N - 0.02, 2.95, 3.14, mats["roof_epdm"])
    mb_fascia.add_box(U_EN_W + 0.02, U_E_MAIN - 0.02, V_BUMP_N + 0.02, V_BAY_N - 0.14, 2.95, 3.14, mats["roof_epdm"])

    # =========================================================================
    # 4. ZONE D: EAST-NORTH LIVING / BUNK / FITNESS / RESTROOM WING (Z = 0.0..3.90 m)
    # =========================================================================
    # West wall v05..v06 (U_EN_W = +4.677, V_BAY_N..V_EN_N)
    _add_dual_wall_v(mb_brick, mb_int_w, U_EN_W, +1, V_BAY_N + GAP, V_EN_N - T_BRK - GAP, 0.0, 3.48,
                     mats["brick"], mats["drywall"], openings=[(11.6, 13.0, 1.45, 2.30), (14.4, 15.8, 1.45, 2.30)])
    for wv0, wv1 in [(11.6, 13.0), (14.4, 15.8)]:
        add_window_v(mb_frames, mb_glass, wv0, wv1, U_EN_W, U_EN_W + T_TOT, 1.45, 2.30, False,
                     mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # North wall v06..v07 (V_EN_N = +16.984, U_EN_W..U_E_MAIN): 3 bunkroom/fitness windows
    en_n_ops = [(5.60, 7.20, 1.45, 2.32), (8.40, 10.00, 1.45, 2.32), (11.60, 13.40, 1.45, 2.32)]
    _add_dual_wall_u(mb_brick, mb_int_w, V_EN_N, -1, U_EN_W, U_E_MAIN, 0.0, 3.48,
                     mats["brick"], mats["drywall"], openings=en_n_ops)
    for wu0, wu1 in [(5.60, 7.20), (8.40, 10.00), (11.60, 13.40)]:
        add_window_u(mb_frames, mb_glass, wu0, wu1, V_EN_N, V_EN_N - T_TOT, 1.45, 2.32, False,
                     mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # East wall (U_E_MAIN = +14.683, V_BAY_N..V_EN_N): Restroom frosted privacy window + Fitness window!
    en_e_ops = [(10.60, 11.80, 1.55, 2.32), (13.80, 15.40, 1.45, 2.32)]
    _add_dual_wall_v(mb_brick, mb_int_w, U_E_MAIN, -1, V_BAY_N + GAP, V_EN_N - T_BRK - GAP, 0.0, 3.48,
                     mats["brick"], mats["drywall"], openings=en_e_ops)
    # Frosted privacy glass for Crew Restroom window (10.60..11.80)!
    add_window_v(mb_frames, mb_glass, 10.60, 11.80, U_E_MAIN, U_E_MAIN - T_TOT, 1.55, 2.32, True,
                 mats["bronze_frame"], mats["limestone"], mats["glass_frosted"], mullions=2)
    add_window_v(mb_frames, mb_glass, 13.80, 15.40, U_E_MAIN, U_E_MAIN - T_TOT, 1.45, 2.32, True,
                 mats["bronze_frame"], mats["limestone"], mats["glass"], mullions=2)
    # Upper South step wall of Zone D rising above Zone C roof (strictly South of Zone D ceiling/partitions!)
    mb_brick.add_box(U_EN_W + T_TOT + GAP, U_E_MAIN - T_TOT - GAP, V_BAY_N - T_BRK - GAP, V_BAY_N - GAP, Z_ADM_TOP + GAP, 3.48, mats["brick"], 0.55)
    # Zone D stepped overhanging crimson fascia (Z = 3.49..3.90), West/South strictly clear of Apparatus Hall!
    _add_stepped_fascia_ring(mb_fascia, U_EN_W, U_E_MAIN, V_BAY_N + 0.04, V_EN_N, 3.49, Z_EN_TOP, 0.42, mats, skip_sides=("S",))
    # South fascia bar of Zone D strictly East of Apparatus Hall (U >= U_EN_W + 0.04)
    _add_stepped_fascia_ring(mb_fascia, U_EN_W + 0.04, U_E_MAIN, V_BAY_N + 0.04, V_EN_N, 3.49, Z_EN_TOP, 0.34, mats, skip_sides=("W", "E", "N"))
    mb_fascia.add_box(U_EN_W + 0.02, U_E_MAIN - 0.02, V_BAY_N + 0.04, V_EN_N - 0.02, 3.55, 3.72, mats["roof_epdm"])
    # Packaged Rooftop RTU + exhaust mushroom fan on Zone D roof (matching Esri z19 aerial!)
    mb_fascia.add_box(7.8, 10.2, 11.4, 13.2, 3.725, 4.46, mats["roof_metal"])
    mb_fascia.add_box(7.9, 10.1, 11.34, 11.39, 3.85, 4.35, mats["bronze_frame"])
    mb_fascia.add_box(11.6, 12.4, 10.6, 11.4, 3.725, 4.18, mats["stainless"])

    # =========================================================================
    # 5. SITE APRON, LANE STRIPES, FLAGPOLE, FIRE HYDRANT, CEDAR FENCE & HEDGES
    # =========================================================================
    # Base lawn strictly below subfloor (Z = -0.042..-0.028) + FULL-FOOTPRINT AIRTIGHT CONCRETE SUBFLOOR SLAB (Z=-0.024..-0.004)!
    mb_site.add_box(-19.5, 19.2, -19.2, 19.2, -0.042, -0.028, mats["lawn"])
    # Continuous airtight foundation/subfloor spanning EVERY doorway & wall base -> 0 green grass indoors!
    mb_site.add_box(U_W_EXT + 0.02, U_BAY_W - 0.01, V_WEST_S + 0.02, V_WEST_N - 0.02, -0.024, -0.004, mats["epoxy_floor"])
    mb_site.add_box(U_BAY_W + 0.01, U_EN_W - 0.01, V_BAY_S + 0.02, V_BAY_N - 0.02, -0.024, -0.004, mats["epoxy_floor"])
    mb_site.add_box(U_W_REAR + 0.02, U_BAY_W, V_WEST_N + 0.02, V_BAY_N - 0.02, -0.024, -0.004, mats["epoxy_floor"])
    mb_site.add_box(U_BAY_E + 0.02, U_E_BUMP - 0.02, V_REC_SW + 0.02, V_BAY_S, -0.024, -0.004, mats["terrazzo"])
    mb_site.add_box(7.62, 11.98, V_ADMIN_S + 0.02, V_REC_SW, -0.024, -0.004, mats["wood_floor"])
    mb_site.add_box(U_EN_W, U_E_BUMP - 0.02, V_BAY_S + 0.02, V_BUMP_N - 0.02, -0.024, -0.004, mats["terrazzo"])
    mb_site.add_box(U_EN_W, U_E_MAIN - 0.02, V_BUMP_N, V_EN_N - 0.02, -0.024, -0.004, mats["terrazzo"])
    # South concrete apparatus driveway apron (strictly clear of foundation subfloor!)
    mb_site.add_box(-10.15, U_BAY_E + 0.016, -19.15, V_BAY_S - GAP, -0.024, -0.004, mats["apron_conc"])
    mb_site.add_box(U_BAY_E + 0.020, 4.35, -15.95, V_REC_SW - GAP, -0.024, -0.004, mats["apron_conc"])
    # West wing exit stoop pad
    mb_site.add_box(-11.25, -10.16, -13.20, V_WEST_S - GAP, -0.024, -0.004, mats["apron_conc"])
    # North rear drive-through concrete apron
    mb_site.add_box(-11.20, 4.65, V_BAY_N + GAP, 18.80, -0.024, -0.004, mats["apron_conc"])
    # East concrete patio & service pad (split cleanly around SE bump-out!)
    mb_site.add_box(U_E_BUMP + GAP, 18.80, -16.20, V_BUMP_N - 0.024, -0.024, -0.004, mats["apron_conc"])
    mb_site.add_box(U_E_MAIN + GAP, 18.80, V_BUMP_N - 0.016, 17.50, -0.024, -0.004, mats["apron_conc"])

    # Authentic painted bay apron lane markings matching sv_01 & sv_04!
    # Yellow outer lane stripes (left of Bay 1, between Bay 1-2, right of Bay 3) + White stripe between Bay 2-3!
    for su, mat_s in [(-9.35, mats["stripe_yel"]), (-5.48, mats["stripe_yel"]),
                      (-1.48, mats["stripe_wht"]), (2.42, mats["stripe_yel"])]:
        mb_site.add_box(su - 0.055, su + 0.055, -18.90, V_BAY_S - 0.15, 0.002, 0.008, mat_s)

    # Tall brushed-silver aluminum Flagpole strictly on East lawn w/ halyard + ATTACHED US Flag & tapered crimson pennant!
    fpu, fpv = 2.75, -16.85
    mb_site.add_cyl_z(fpu, fpv, 0.0, 0.18, 0.22, mats["concrete"], segs=12)
    mb_site.add_cyl_z(fpu, fpv, 0.185, 8.85, 0.068, mats["chrome"], segs=16, r_top=0.042)
    mb_site.add_cyl_z(fpu, fpv, 8.855, 9.02, 0.095, mats["brass"], segs=16)
    # Halyard rope running right beside pole shaft (fpu + 0.074 -> 0.006 m clear of 0.068 base taper!)
    mb_site.add_cyl_z(fpu + 0.074, fpv, 1.25, 8.78, 0.005, mats["stripe_wht"], segs=6)
    # Wavy 3D US Flag anchored directly to halyard at fpu + 0.078 (ZERO sky gap, 0/0 SAT!)
    fw, fh = 1.95, 1.05
    fz0, fz1 = 7.62, 7.62 + fh
    n_seg = 8
    for i in range(n_seg):
        t0, t1 = i / n_seg, (i + 1) / n_seg
        u_a = fpu + 0.078 + t0 * fw
        u_b = fpu + 0.078 + t1 * fw
        dv_a = 0.09 * math.sin(t0 * math.pi * 2.2) * t0
        dv_b = 0.09 * math.sin(t1 * math.pi * 2.2) * t1
        uvs_f = [(t0, 0.0), (t1, 0.0), (t1, 1.0), (t0, 1.0)]
        mb_site.add_quad_uv((u_a, fpv + dv_a, fz0), (u_b, fpv + dv_b, fz0),
                            (u_b, fpv + dv_b, fz1), (u_a, fpv + dv_a, fz1), mats["tex_usflag"], uvs_f)
    # Tapered waving crimson PUFD pennant anchored directly to halyard at fpu + 0.078 (ZERO sky gap!)
    pw, ph = 1.15, 0.34
    pz_mid = 7.26
    for i in range(6):
        t0, t1 = i / 6.0, (i + 1) / 6.0
        u_a = fpu + 0.078 + t0 * pw
        u_b = fpu + 0.078 + t1 * pw
        dv_a = 0.05 * math.sin(t0 * math.pi * 2.0) * t0
        dv_b = 0.05 * math.sin(t1 * math.pi * 2.0) * t1
        h_a = ph * 0.5 * (1.0 - 0.85 * t0)
        h_b = ph * 0.5 * (1.0 - 0.85 * t1)
        mb_site.add_quad_uv((u_a, fpv + dv_a, pz_mid - h_a), (u_b, fpv + dv_b, pz_mid - h_b),
                            (u_b, fpv + dv_b, pz_mid + h_b), (u_a, fpv + dv_a, pz_mid + h_a), mats["fascia_red"])

    # Classic bright yellow Purdue Fire Hydrant on SW front lawn right beside apron (sv_01, sv_02, sv_06!)
    hu, hv = -11.35, -15.35
    mb_site.add_cyl_z(hu, hv, 0.0, 0.07, 0.21, mats["hydrant_yel"], segs=10)
    mb_site.add_cyl_z(hu, hv, 0.074, 0.62, 0.135, mats["hydrant_yel"], segs=12)
    mb_site.add_cyl_z(hu, hv, 0.624, 0.74, 0.165, mats["hydrant_yel"], segs=12, r_top=0.11)
    mb_site.add_cyl_z(hu, hv, 0.744, 0.84, 0.055, mats["hydrant_yel"], segs=6)  # pentagonal operating nut
    # Two side 2.5" hose nozzles & front 4.5" pumper steamer nozzle
    mb_site.add_cyl_u(hu - 0.22, hu - 0.14, hv, 0.44, 0.055, mats["hydrant_yel"], segs=10)
    mb_site.add_cyl_u(hu + 0.14, hu + 0.22, hv, 0.44, 0.055, mats["hydrant_yel"], segs=10)
    mb_site.add_cyl_v(hu, hv - 0.24, hv - 0.14, 0.42, 0.082, mats["hydrant_yel"], segs=10)

    # Weathered vertical-board cedar privacy fence enclosing East crew patio & HVAC yard (sv_03, sv_08!)
    # Runs along U = +16.12 from V = -6.05 to +0.85 and returns West to East wall at V = +0.85
    for k in range(38):
        pv = -6.00 + k * 0.18
        mb_site.add_box(16.08, 16.14, pv, pv + 0.165, 0.02, 1.24, mats["cedar_fence"])
    for k in range(7):
        pu = 14.78 + k * 0.18
        mb_site.add_box(pu, pu + 0.165, 0.86, 0.92, 0.02, 1.24, mats["cedar_fence"])
    # 2 stainless HVAC condensing units + outdoor crew propane grill inside East patio fence!
    for hv_v in (-5.2, -4.1):
        mb_site.add_box(14.85, 15.65, hv_v - 0.40, hv_v + 0.40, 0.02, 0.88, mats["stainless"])
        mb_site.add_cyl_z(15.25, hv_v, 0.885, 0.92, 0.30, mats["gasket_dark"], segs=12)
    # Crew stainless BBQ grill inside patio
    mb_site.add_box(15.00, 15.58, -1.20, -0.25, 0.02, 0.88, mats["stainless"])
    mb_site.add_box(15.02, 15.56, -1.16, -0.29, 0.885, 1.16, mats["gasket_dark"])

    # Lush organic multi-frond foundation shrubs matching sv_01, sv_02, sv_05, sv_06, sv_08 (0/0 SAT!)
    # Burgundy barberry shrubs right under West wing South windows (sv_06!)
    for idx, su in enumerate([-14.8, -13.6, -12.4]):
        add_shrub_cluster(mb_shrubs, su, V_WEST_S - 0.65, 0.0, 0.52, 0.98,
                          mats["shrub_burg"], mats["shrub_burg2"], mats["wood_stem"], seed=10 + idx)
    # Taller dark-green evergreen hedge wrapping SW corner & West edge (sv_06!)
    for idx, (su, sv) in enumerate([(-16.25, -11.95), (-16.65, -10.80), (-16.65, -9.40), (-16.65, -8.00)]):
        add_shrub_cluster(mb_shrubs, su, sv, 0.0, 0.62, 1.28,
                          mats["shrub_green"], mats["shrub_green2"], mats["wood_stem"], seed=20 + idx)
    # Continuous trimmed dark-green boxwood/yew hedge along SE Admin South & East lawn (sv_05, sv_08!)
    for idx, su in enumerate([11.8, 12.85, 13.9, 14.95, 16.0]):
        add_shrub_cluster(mb_shrubs, su, V_ADMIN_S - 0.65, 0.0, 0.48, 0.92,
                          mats["shrub_green"], mats["shrub_green2"], mats["wood_stem"], seed=30 + idx)
    for idx, sv in enumerate([-15.0, -13.8, -12.6, -11.4, -10.2, -9.0, -7.8]):
        add_shrub_cluster(mb_shrubs, U_E_BUMP + 0.62, sv, 0.0, 0.44, 0.88,
                          mats["shrub_green"], mats["shrub_green2"], mats["wood_stem"], seed=40 + idx)

    objs = [
        mb_brick.finish(coll, root_obj),
        mb_int_w.finish(coll, root_obj),
        mb_fascia.finish(coll, root_obj),
        mb_doors.finish(coll, root_obj),
        mb_frames.finish(coll, root_obj),
        mb_glass.finish(coll, root_obj),
        mb_site.finish(coll, root_obj),
        mb_shrubs.finish(coll, root_obj),
    ]
    return objs
