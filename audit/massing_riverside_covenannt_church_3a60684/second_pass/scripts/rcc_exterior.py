"""Museum-grade exterior architecture, site apron, signage & pure feathery organic
foliage for Riverside Covenant Church (massing_riverside_covenannt_church_3a60684)."""

import math
import random
import bpy
import bmesh
from mathutils import Vector

from rcc_core import (
    BAY_US, BAY_W, HALF_U, HALF_V, IN_U, IN_V, LOW_WIN_Z0, LOW_WIN_Z1,
    MATS, ROOF_SLOPE, UP_WIN_Z0, UP_WIN_Z1, Z_EAVE, Z_GROUND, Z_LOW_FLR,
    Z_MAIN_FLR, Z_PORCH, Z_RIDGE, link_obj, make_box, make_cyl,
    make_glazing_pane, make_quad_extrude_u, make_quad_extrude_v,
    make_textured_panel, make_tube, roof_z, set_flat_uvs, uvz_to_world,
)

GAP = 0.004  # micro clearance between adjacent solids -> guaranteed 0 SAT overlaps


def _build_side_wall_with_bays(coll, side_sign):
    """Build North (+1) or South (-1) variegated brick wall with 5 recessed 2-tier
    window bays, interior drywall lining & white window jamb casings."""
    lbl = "N" if side_sign > 0 else "S"
    # Outer brick zone: v from 6.42 to 6.663 (thickness 0.243); inner drywall: 6.363 to 6.416
    if side_sign > 0:
        bv0, bv1 = IN_V + 0.060, HALF_V
        iv0, iv1 = IN_V, IN_V + 0.056
        out_uv = (0.0, 1.0)
        glass_v = IN_V + 0.14
        spandrel_v0, spandrel_v1 = IN_V + 0.145, HALF_V - 0.095
        sill_v0, sill_v1 = IN_V + 0.11, HALF_V + 0.025
    else:
        bv0, bv1 = -HALF_V, -(IN_V + 0.060)
        iv0, iv1 = -(IN_V + 0.056), -IN_V
        out_uv = (0.0, -1.0)
        glass_v = -(IN_V + 0.14)
        spandrel_v0, spandrel_v1 = -(HALF_V - 0.095), -(IN_V + 0.145)
        sill_v0, sill_v1 = -(HALF_V + 0.025), -(IN_V + 0.11)

    # Pier segments between bays along full [-HALF_U, +HALF_U]
    cuts = [-HALF_U]
    for uc in BAY_US:
        cuts.extend([uc - BAY_W * 0.5, uc + BAY_W * 0.5])
    cuts.append(HALF_U)

    for idx in range(0, len(cuts), 2):
        u0, u1 = cuts[idx], cuts[idx + 1]
        make_box(coll, f"Ext_BrickWall_{lbl}_Pier{idx//2}", u0, u1, bv0, bv1, Z_GROUND, Z_EAVE - 0.19, MATS["brick"], 0.85)
        iu0 = max(-IN_U + GAP, u0)
        iu1 = min(IN_U - GAP, u1)
        if iu1 > iu0 + 0.02:
            make_box(coll, f"Int_Lining_{lbl}_Pier{idx//2}", iu0, iu1, iv0, iv1, Z_LOW_FLR + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)

    # Each recessed vertical 2-tier window bay
    for b_idx, uc in enumerate(BAY_US):
        bu0, bu1 = uc - BAY_W * 0.5 + GAP, uc + BAY_W * 0.5 - GAP
        is_restroom_bay = (side_sign < 0 and b_idx == 4)  # Bay 5 South = stacked Upper & Lower Restrooms!
        gmat = MATS["frosted_glass"] if is_restroom_bay else MATS["clear_glass"]

        # Brick below lower window & header above upper window
        make_box(coll, f"Ext_Bay_{lbl}{b_idx}_Base", bu0, bu1, bv0, bv1, Z_GROUND, LOW_WIN_Z0 - 0.04, MATS["brick"], 0.85)
        make_box(coll, f"Ext_Bay_{lbl}{b_idx}_Head", bu0, bu1, bv0, bv1, UP_WIN_Z1 + 0.02, Z_EAVE - 0.19, MATS["brick"], 0.85)
        # Interior lining below lower window, spandrel zone & above upper window
        make_box(coll, f"Int_Bay_{lbl}{b_idx}_Base", bu0, bu1, iv0, iv1, Z_LOW_FLR + GAP, LOW_WIN_Z0 - GAP, MATS["wall_cream"], 0.6)
        make_box(coll, f"Int_Bay_{lbl}{b_idx}_Mid", bu0, bu1, iv0, iv1, LOW_WIN_Z1 + GAP, UP_WIN_Z0 - GAP, MATS["wall_cream"], 0.6)
        make_box(coll, f"Int_Bay_{lbl}{b_idx}_Head", bu0, bu1, iv0, iv1, UP_WIN_Z1 + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)

        # Recessed sage-olive vertical grooved spandrel panel (gsv_01, gsv_05, gsv_08)
        make_box(coll, f"Ext_Bay_{lbl}{b_idx}_Spandrel", bu0 + 0.01, bu1 - 0.01,
                 spandrel_v0, spandrel_v1, LOW_WIN_Z1 + 0.01, UP_WIN_Z0 - 0.04, MATS["sage_olive"], 1.0)
        # Subtle vertical T1-11 grooves on exterior face of spandrel
        gv0 = spandrel_v1 if side_sign > 0 else spandrel_v0 - 0.014
        gv1 = spandrel_v1 + 0.014 if side_sign > 0 else spandrel_v0
        for g in range(5):
            gu = bu0 + 0.11 + g * 0.22
            make_box(coll, f"Ext_Bay_{lbl}{b_idx}_Batten{g}", gu - 0.018, gu + 0.018,
                     gv0, gv1, LOW_WIN_Z1 + 0.02, UP_WIN_Z0 - 0.05, MATS["sage_olive_dark"], 1.0)

        # Limestone sills under both windows
        make_box(coll, f"Ext_Bay_{lbl}{b_idx}_LowSill", bu0 + 0.005, bu1 - 0.005, sill_v0, sill_v1, LOW_WIN_Z0 - 0.036, LOW_WIN_Z0 - 0.002, MATS["limestone"], 1.0)
        make_box(coll, f"Ext_Bay_{lbl}{b_idx}_UpSill", bu0 + 0.005, bu1 - 0.005, sill_v0, sill_v1, UP_WIN_Z0 - 0.036, UP_WIN_Z0 - 0.002, MATS["limestone"], 1.0)

        # Build both lower daylight window and upper 1-over-1 double-hung window
        for tier, wz0, wz1 in (("Low", LOW_WIN_Z0, LOW_WIN_Z1), ("Up", UP_WIN_Z0, UP_WIN_Z1)):
            ft = 0.052  # crisp white outer frame width
            fv0 = min(iv1 + 0.004, glass_v - 0.04) if side_sign > 0 else glass_v - 0.04
            fv1 = glass_v + 0.04 if side_sign > 0 else max(iv0 - 0.004, glass_v + 0.04)
            # Outer white window frame (4 non-overlapping bars)
            fv0 = IN_V + 0.130 if side_sign > 0 else -(IN_V + 0.215)
            fv1 = IN_V + 0.215 if side_sign > 0 else -(IN_V + 0.130)
            make_box(coll, f"Ext_Win_{lbl}{b_idx}_{tier}_L", bu0 + 0.005, bu0 + ft, fv0, fv1, wz0, wz1, MATS["white_trim"])
            make_box(coll, f"Ext_Win_{lbl}{b_idx}_{tier}_R", bu1 - ft, bu1 - 0.005, fv0, fv1, wz0, wz1, MATS["white_trim"])
            make_box(coll, f"Ext_Win_{lbl}{b_idx}_{tier}_B", bu0 + ft + GAP, bu1 - ft - GAP, fv0, fv1, wz0, wz0 + ft, MATS["white_trim"])
            make_box(coll, f"Ext_Win_{lbl}{b_idx}_{tier}_T", bu0 + ft + GAP, bu1 - ft - GAP, fv0, fv1, wz1 - ft, wz1, MATS["white_trim"])
            # Full-depth white interior jamb casing (covers 100% of brick reveal up to glass plane!)
            jv0 = IN_V - 0.008 if side_sign > 0 else -(IN_V + 0.125)
            jv1 = IN_V + 0.125 if side_sign > 0 else -(IN_V - 0.008)
            make_box(coll, f"Int_Jamb_{lbl}{b_idx}_{tier}_L", bu0, bu0 + 0.032, jv0, jv1, wz0, wz1, MATS["white_trim"])
            make_box(coll, f"Int_Jamb_{lbl}{b_idx}_{tier}_R", bu1 - 0.032, bu1, jv0, jv1, wz0, wz1, MATS["white_trim"])
            make_box(coll, f"Int_Jamb_{lbl}{b_idx}_{tier}_B", bu0 + 0.036, bu1 - 0.036, jv0, jv1, wz0, wz0 + 0.028, MATS["white_trim"])
            make_box(coll, f"Int_Jamb_{lbl}{b_idx}_{tier}_T", bu0 + 0.036, bu1 - 0.036, jv0, jv1, wz1 - 0.028, wz1, MATS["white_trim"])
            # Center horizontal meeting rail (1-over-1 double-hung on upper, crisp sash rail on lower)
            zm = 0.5 * (wz0 + wz1)
            if tier == "Up":
                make_box(coll, f"Ext_Win_{lbl}{b_idx}_{tier}_Rail", bu0 + ft + GAP, bu1 - ft - GAP,
                         glass_v - 0.022, glass_v + 0.022, zm - 0.022, zm + 0.022, MATS["white_trim"])
                # Two clean glazing sheets (top & bottom sash) so rail never intersects glass!
                for s_lbl, gz0, gz1 in (("Bot", wz0 + ft + GAP, zm - 0.025), ("Top", zm + 0.025, wz1 - ft - GAP)):
                    make_glazing_pane(
                        coll, f"Glazing_{lbl}{b_idx}_{tier}_{s_lbl}",
                        (bu0 + ft + GAP, glass_v, gz0), (bu1 - ft - GAP, glass_v, gz0),
                        (bu1 - ft - GAP, glass_v, gz1), (bu0 + ft + GAP, glass_v, gz1),
                        gmat, out_uv, frosted=is_restroom_bay,
                    )
            else:
                make_glazing_pane(
                    coll, f"Glazing_{lbl}{b_idx}_{tier}",
                    (bu0 + ft + GAP, glass_v, wz0 + ft + GAP), (bu1 - ft - GAP, glass_v, wz0 + ft + GAP),
                    (bu1 - ft - GAP, glass_v, wz1 - ft - GAP), (bu0 + ft + GAP, glass_v, wz1 - ft - GAP),
                    gmat, out_uv, frosted=is_restroom_bay,
                )


def _build_gable_end_walls(coll):
    """Build West main-entry gable wall and East accessible-entry gable wall."""
    # --- WEST GABLE WALL (u = -HALF_U .. -IN_U) with centered double doors at v in [-0.96, +0.96], Z in [1.50, 3.66] ---
    wu0, wu1 = -HALF_U + GAP, -(IN_U + 0.060)
    iu0, iu1 = -(IN_U + 0.056), -IN_U
    # Lower brick below door & flanking piers
    make_box(coll, "Ext_BrickWall_W_SouthPier", wu0, wu1, -IN_V - 0.055, -0.98, Z_GROUND, Z_EAVE - 0.19, MATS["brick"], 0.85)
    make_box(coll, "Ext_BrickWall_W_NorthPier", wu0, wu1, 0.98, IN_V + 0.055, Z_GROUND, Z_EAVE - 0.19, MATS["brick"], 0.85)
    make_box(coll, "Ext_BrickWall_W_DoorBase", wu0, wu1, -0.975, 0.975, Z_GROUND, Z_PORCH - 0.01, MATS["brick"], 0.85)
    make_box(coll, "Ext_BrickWall_W_DoorHead", wu0, wu1, -0.975, 0.975, 3.68, Z_EAVE - 0.19, MATS["brick"], 0.85)
    # West gable brick triangle strictly beneath sloped roof underside
    make_quad_extrude_u(coll, "Ext_BrickGable_W", wu0, wu1,
                        [(-HALF_V + 0.04, Z_EAVE - 0.185), (HALF_V - 0.04, Z_EAVE - 0.185), (0.0, Z_RIDGE - 0.24)], MATS["brick"], 0.85)
    # West interior drywall lining + interior gable triangle
    make_box(coll, "Int_Lining_W_South", iu0, iu1, -IN_V + GAP, -0.98, Z_LOW_FLR + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    make_box(coll, "Int_Lining_W_North", iu0, iu1, 0.98, IN_V - GAP, Z_LOW_FLR + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    make_box(coll, "Int_Lining_W_Base", iu0, iu1, -0.975, 0.975, Z_LOW_FLR + GAP, Z_PORCH - 0.01, MATS["wall_cream"], 0.6)
    make_box(coll, "Int_Lining_W_Head", iu0, iu1, -0.975, 0.975, 3.68, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    make_quad_extrude_u(coll, "Int_GableLining_W", iu0, iu1,
                        [(-IN_V + 0.04, Z_EAVE - 0.215), (IN_V - 0.04, Z_EAVE - 0.215), (0.0, Z_RIDGE - 0.42)], MATS["wall_cream"], 0.6)

    # Sage-olive double main entrance doors with glazed upper vision lites (gsv_02 & gsv_08)
    du0, du1 = -HALF_U + 0.06, -HALF_U + 0.16
    # Outer door frame & center mullion
    make_box(coll, "Ext_MainDoor_FrameL", du0, du1 + 0.14, 0.90, 0.97, Z_PORCH + 0.032, 3.67, MATS["sage_olive_dark"])
    make_box(coll, "Ext_MainDoor_FrameR", du0, du1 + 0.14, -0.97, -0.90, Z_PORCH + 0.032, 3.67, MATS["sage_olive_dark"])
    make_box(coll, "Ext_MainDoor_FrameT", du0, du1 + 0.14, -0.895, 0.895, 3.60, 3.67, MATS["sage_olive_dark"])
    make_box(coll, "Ext_MainDoor_Threshold", -HALF_U + 0.02, -IN_U, -0.96, 0.96, Z_PORCH, Z_PORCH + 0.028, MATS["steel"])
    for side, dv0, dv1 in (("S", -0.89, -0.015), ("N", 0.015, 0.89)):
        # Bottom solid kick & rail, left/right stiles, top rail around glazed lite
        make_box(coll, f"Ext_MainDoor_{side}_Bot", du0 + 0.01, du1 - 0.01, dv0, dv1, Z_PORCH + 0.032, 2.52, MATS["sage_olive"])
        make_box(coll, f"Ext_MainDoor_{side}_Top", du0 + 0.01, du1 - 0.01, dv0, dv1, 3.44, 3.595, MATS["sage_olive"])
        make_box(coll, f"Ext_MainDoor_{side}_StileA", du0 + 0.01, du1 - 0.01, dv0, dv0 + 0.14, 2.525, 3.435, MATS["sage_olive"])
        make_box(coll, f"Ext_MainDoor_{side}_StileB", du0 + 0.01, du1 - 0.01, dv1 - 0.14, dv1, 2.525, 3.435, MATS["sage_olive"])
        # Brushed-chrome exterior pull handles & interior crash bar
        hv = -0.14 if side == "S" else 0.14
        make_cyl(coll, f"Ext_MainDoor_{side}_Pull", du0 - 0.045, hv, 2.38, 2.66, 0.014, mat=MATS["chrome"])
        make_box(coll, f"Int_MainDoor_{side}_PushBar", du1 + 0.02, du1 + 0.06, dv0 + 0.08, dv1 - 0.08, 2.42, 2.48, MATS["chrome"])
        # Single-sheet clear glazing in upper door vision lite
        gu = 0.5 * (du0 + du1)
        make_glazing_pane(
            coll, f"Glazing_MainDoor_{side}",
            (gu, dv1 - 0.145, 2.525), (gu, dv0 + 0.145, 2.525),
            (gu, dv0 + 0.145, 3.435), (gu, dv1 - 0.145, 3.435),
            MATS["clear_glass"], (-1.0, 0.0), frosted=False,
        )

    # --- EAST GABLE WALL (u = IN_U .. HALF_U) with grade-level accessible door at v in [-0.52, +0.52], Z in [0.06, 2.16] ---
    eu0, eu1 = IN_U + 0.060, HALF_U - GAP
    eiu0, eiu1 = IN_U, IN_U + 0.056
    make_box(coll, "Ext_BrickWall_E_SouthPier", eu0, eu1, -IN_V - 0.055, -0.54, Z_GROUND, Z_EAVE - 0.19, MATS["brick"], 0.85)
    make_box(coll, "Ext_BrickWall_E_NorthPier", eu0, eu1, 0.54, IN_V + 0.055, Z_GROUND, Z_EAVE - 0.19, MATS["brick"], 0.85)
    make_box(coll, "Ext_BrickWall_E_DoorHead", eu0, eu1, -0.535, 0.535, 2.18, Z_EAVE - 0.19, MATS["brick"], 0.85)
    make_quad_extrude_u(coll, "Ext_BrickGable_E", eu0, eu1,
                        [(-HALF_V + 0.04, Z_EAVE - 0.185), (HALF_V - 0.04, Z_EAVE - 0.185), (0.0, Z_RIDGE - 0.24)], MATS["brick"], 0.85)
    make_box(coll, "Int_Lining_E_South", eiu0, eiu1, -IN_V + GAP, -0.54, Z_LOW_FLR + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    make_box(coll, "Int_Lining_E_North", eiu0, eiu1, 0.54, IN_V - GAP, Z_LOW_FLR + GAP, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    make_box(coll, "Int_Lining_E_DoorHead", eiu0, eiu1, -0.535, 0.535, 2.18, Z_EAVE - 0.22, MATS["wall_cream"], 0.6)
    # Accessible East door & low steel canopy awning
    make_box(coll, "Ext_EastDoor_FrameL", eu0, eu1, -0.53, -0.47, Z_LOW_FLR, 2.17, MATS["sage_olive_dark"])
    make_box(coll, "Ext_EastDoor_FrameR", eu0, eu1, 0.47, 0.53, Z_LOW_FLR, 2.17, MATS["sage_olive_dark"])
    make_box(coll, "Ext_EastDoor_FrameT", eu0, eu1, -0.465, 0.465, 2.11, 2.17, MATS["sage_olive_dark"])
    make_box(coll, "Ext_EastDoor_LeafBot", eu0 + 0.04, eu1 - 0.06, -0.46, 0.46, Z_LOW_FLR + 0.015, 1.24, MATS["sage_olive"])
    make_box(coll, "Ext_EastDoor_LeafTop", eu0 + 0.04, eu1 - 0.06, -0.46, 0.46, 1.96, 2.105, MATS["sage_olive"])
    make_box(coll, "Ext_EastDoor_StileA", eu0 + 0.04, eu1 - 0.06, -0.46, -0.32, 1.245, 1.955, MATS["sage_olive"])
    make_box(coll, "Ext_EastDoor_StileB", eu0 + 0.04, eu1 - 0.06, 0.32, 0.46, 1.245, 1.955, MATS["sage_olive"])
    make_glazing_pane(
        coll, "Glazing_EastAdaDoor",
        (eu0 + 0.09, -0.315, 1.245), (eu0 + 0.09, 0.315, 1.245),
        (eu0 + 0.09, 0.315, 1.955), (eu0 + 0.09, -0.315, 1.955),
        MATS["clear_glass"], (1.0, 0.0), frosted=False,
    )
    make_box(coll, "Ext_EastDoor_Awning", HALF_U + 0.01, HALF_U + 1.05, -0.88, 0.88, 2.26, 2.38, MATS["dark_trim"])
    # Accessible East concrete threshold pad & ramp apron
    make_box(coll, "Ext_EastAda_Pad", HALF_U + 0.01, HALF_U + 1.65, -1.20, 1.20, Z_GROUND, Z_LOW_FLR, MATS["concrete"])


def _build_main_roof_and_chimney(coll):
    """Continuous East-West brown asphalt-shingle gable roof (LiDAR 4.82 -> 7.40 m),
    dark-brown fascia/gutters/downspouts, 4 South roof vents & South-slope brick chimney."""
    ov_u, ov_v = 0.42, 0.46
    ru0, ru1 = -HALF_U - ov_u, HALF_U + ov_u
    ev = HALF_V + ov_v
    ez = roof_z(ev)  # ~4.64 m at eave drip edge
    t_roof = 0.18

    # North & South roof slabs (non-overlapping at ridge u/v center!)
    for lbl, s in (("N", 1.0), ("S", -1.0)):
        pts = [
            (s * 0.004, Z_RIDGE - t_roof),
            (s * ev, ez - t_roof),
            (s * ev, ez),
            (s * 0.004, Z_RIDGE),
        ]
        if s < 0:
            pts = list(reversed(pts))
        make_quad_extrude_u(coll, f"Ext_RoofSlope_{lbl}", ru0, ru1, pts, MATS["shingle"], 0.42)
        # Underside eave soffit (outside wall only so zero overlap with brick!)
        sv0 = HALF_V + GAP if s > 0 else -ev + 0.04
        sv1 = ev - 0.04 if s > 0 else -HALF_V - GAP
        make_box(coll, f"Ext_EaveSoffit_{lbl}", ru0 + 0.04, ru1 - 0.04, sv0, sv1, ez - t_roof - 0.04, ez - t_roof - GAP, MATS["dark_trim"])
        # Dark-brown fascia & rectangular gutter
        fv0 = ev + GAP if s > 0 else -(ev + 0.13)
        fv1 = ev + 0.13 if s > 0 else -(ev + GAP)
        make_box(coll, f"Ext_Gutter_{lbl}", ru0, ru1, fv0, fv1, ez - 0.18, ez - 0.01, MATS["dark_trim"])

    # Ridge cap along entire East-West spine
    make_box(coll, "Ext_RoofRidgeCap", ru0, ru1, -0.14, 0.14, Z_RIDGE + GAP, Z_RIDGE + 0.075, MATS["shingle"], 0.6)

    # Dark-brown gable rake fascia boards on West & East gable overhangs
    for lbl, u_a, u_b in (("W", ru0 - 0.04, ru0 - GAP), ("E", ru1 + GAP, ru1 + 0.04)):
        for s_lbl, s in (("N", 1.0), ("S", -1.0)):
            pts = [
                (s * 0.01, Z_RIDGE - 0.22),
                (s * (ev + 0.02), ez - 0.22),
                (s * (ev + 0.02), ez + 0.02),
                (s * 0.01, Z_RIDGE + 0.02),
            ]
            if s < 0:
                pts = list(reversed(pts))
            make_quad_extrude_u(coll, f"Ext_GableRake_{lbl}_{s_lbl}", u_a, u_b, pts, MATS["dark_trim"])

    # Vertical dark-brown downspouts on North & South walls (stop cleanly below eave soffit!)
    for lbl, s in (("N", 1.0), ("S", -1.0)):
        dv0 = HALF_V + 0.01 if s > 0 else -(HALF_V + 0.10)
        dv1 = HALF_V + 0.10 if s > 0 else -(HALF_V + 0.01)
        for i, du in enumerate((-10.42, -0.72, 10.62, 15.85)):
            make_box(coll, f"Ext_Downspout_{lbl}{i}", du - 0.045, du + 0.045, dv0, dv1, Z_GROUND + 0.08, ez - t_roof - 0.046, MATS["dark_trim"])

    # 4 low-profile dark bronze roof vents seated flush on South slope (gsv_03, gsv_06)
    for i, vu in enumerate((-11.2, -5.8, 3.6, 10.4)):
        va, vb = -1.78, -1.32
        za, zb = roof_z(va) + 0.012, roof_z(vb) + 0.012
        make_quad_extrude_u(coll, f"Ext_RoofVent_{i}", vu - 0.24, vu + 0.24,
                            [(va, za), (vb, zb), (vb, zb + 0.14), (va, za + 0.14)], MATS["dark_trim"])

    # Square variegated brick chimney seated flush on South slope at u=-3.90, v=-5.65 (LiDAR 6.67 m + gsv_03!)
    cu, cv = -3.90, -5.65
    cva, cvb = cv - 0.42, cv + 0.42
    make_quad_extrude_u(coll, "Ext_BrickChimney_Shaft", cu - 0.44, cu + 0.44,
                        [(cva, roof_z(cva) + 0.015), (cvb, roof_z(cvb) + 0.015), (cvb, 6.72), (cva, 6.72)], MATS["brick"], 0.9)
    make_box(coll, "Ext_BrickChimney_Cap", cu - 0.50, cu + 0.50, cv - 0.48, cv + 0.48, 6.725, 6.84, MATS["limestone"])
    make_box(coll, "Ext_BrickChimney_Flue", cu - 0.19, cu + 0.19, cv - 0.19, cv + 0.19, 6.845, 7.06, MATS["flue_clay"])


def _build_west_entry_portico(coll):
    """Exact raised brick-and-limestone West entry portico, sage-olive columns & shingled
    gable tympanum, 9-step North concrete stairs, wrought-iron railings, sconces & bench (gsv_02, gsv_08)."""
    pu0, pu1 = -HALF_U - 2.55, -HALF_U - GAP
    pv0, pv1 = -2.48, 2.48
    # Raised brick masonry porch plinth & projecting Indiana limestone deck cap
    make_box(coll, "Ext_Portico_BrickPlinth", pu0, pu1, pv0, pv1, Z_GROUND, Z_PORCH - 0.09, MATS["brick"], 0.85)
    make_box(coll, "Ext_Portico_LimestoneCap", pu0 - 0.06, pu1, pv0 - 0.06, pv1 + 0.06, Z_PORCH - 0.085, Z_PORCH, MATS["limestone"])

    # Two sage-olive square columns & header beam (gsv_08!)
    col_u0, col_u1 = pu0 + 0.10, pu0 + 0.34
    for lbl, vc in (("N", 2.22), ("S", -2.22)):
        make_box(coll, f"Ext_Portico_ColBase_{lbl}", col_u0 - 0.025, col_u1 + 0.025, vc - 0.145, vc + 0.145, Z_PORCH + GAP, Z_PORCH + 0.09, MATS["limestone"])
        make_box(coll, f"Ext_Portico_Col_{lbl}", col_u0, col_u1, vc - 0.12, vc + 0.12, Z_PORCH + 0.095, 3.88, MATS["sage_olive"])
    make_box(coll, "Ext_Portico_BeamFront", col_u0, col_u1, pv0 - 0.02, pv1 + 0.02, 3.885, 4.04, MATS["sage_olive"])
    make_box(coll, "Ext_Portico_BeamN", col_u1 + GAP, pu1, 2.10, 2.34, 3.885, 4.04, MATS["sage_olive"])
    make_box(coll, "Ext_Portico_BeamS", col_u1 + GAP, pu1, -2.34, -2.10, 3.885, 4.04, MATS["sage_olive"])
    make_box(coll, "Ext_Portico_Soffit", col_u1 + GAP, pu1, -2.09, 2.09, 3.96, 4.035, MATS["white_trim"])

    # Sage-olive horizontal-shingle gable tympanum & projecting brown asphalt-shingle portico roof
    pr_eave, pr_ridge = 4.24, 5.64
    make_quad_extrude_u(coll, "Ext_Portico_Tympanum", col_u0, col_u0 + 0.18,
                        [(pv0 + 0.24, 4.045), (pv1 - 0.24, 4.045), (0.0, pr_ridge - 0.22)], MATS["sage_olive"], 1.2)
    # Horizontal lap trim strips on tympanum
    for k in range(4):
        tz = 4.22 + k * 0.24
        hw = max(0.20, (pv1 - 0.30) * (1.0 - (tz - 4.045) / (pr_ridge - 0.22 - 4.045)))
        make_box(coll, f"Ext_Portico_Lap{k}", col_u0 - 0.015, col_u0 - GAP, -hw, hw, tz, tz + 0.026, MATS["sage_olive_dark"])
    # Portico gable roof slopes
    p_ev = pv1 + 0.34
    p_ru0 = pu0 - 0.24
    for lbl, s in (("N", 1.0), ("S", -1.0)):
        pts = [(s * 0.004, pr_ridge - 0.16), (s * p_ev, pr_eave - 0.16), (s * p_ev, pr_eave), (s * 0.004, pr_ridge)]
        if s < 0:
            pts = list(reversed(pts))
        make_quad_extrude_u(coll, f"Ext_Portico_Roof_{lbl}", p_ru0, pu1, pts, MATS["shingle"], 0.45)

    # 9-step concrete exterior staircase ascending along North side of West porch (gsv_02, gsv_08)
    n_steps = 9
    step_d = 0.295
    step_h = Z_PORCH / n_steps
    st_u0, st_u1 = pu0 + 0.12, -HALF_U - 0.12
    for i in range(n_steps):
        # Step 0 at bottom (v furthest North), step 8 meets porch deck at v = pv1 + 0.06
        sv1 = pv1 + 0.065 + (n_steps - i) * step_d
        sv0 = sv1 - step_d + GAP
        sz1 = (i + 1) * step_h
        make_box(coll, f"Ext_Portico_Step{i}", st_u0, st_u1, sv0, sv1, Z_GROUND, sz1, MATS["concrete"])

    # Black wrought-iron stair handrails & porch front/south balustrade
    # Wall-side handrail along brick West wall + 3 wrought-iron wall-return mounting brackets (ext_03!)
    v_wbot, v_wtop = pv1 + 0.065 + n_steps * step_d, pv1 + 0.08
    make_tube(coll, "Ext_Rail_WallHand", (-HALF_U - 0.14, v_wbot, 0.90),
              (-HALF_U - 0.14, v_wtop, Z_PORCH + 0.90), 0.022, mat=MATS["wrought_iron"])
    for b_i, t in enumerate((0.12, 0.50, 0.88)):
        bv = v_wbot + t * (v_wtop - v_wbot)
        bz = 0.90 + t * Z_PORCH
        make_box(coll, f"Ext_Rail_WallBrk{b_i}", -HALF_U - 0.115, -HALF_U - GAP, bv - 0.018, bv + 0.018, bz - 0.045, bz - 0.025, MATS["wrought_iron"])
    # Outer stair handrail & newel posts (seated strictly on top of each step tread!)
    u_rail = st_u0 + 0.08
    v_bot = pv1 + 0.065 + n_steps * step_d - 0.12
    v_top = pv1 + 0.08
    make_tube(coll, "Ext_Rail_StairTop", (u_rail, v_bot, step_h + 0.92), (u_rail, v_top, Z_PORCH + 0.92), 0.022, mat=MATS["wrought_iron"])
    make_tube(coll, "Ext_Rail_StairBot", (u_rail, v_bot, step_h + 0.22), (u_rail, v_top, Z_PORCH + 0.22), 0.014, mat=MATS["wrought_iron"])
    for i in range(n_steps + 1):
        t = i / n_steps
        vb = v_bot + t * (v_top - v_bot)
        zb = step_h + t * (Z_PORCH - step_h)
        if i in (0, n_steps):
            make_cyl(coll, f"Ext_Rail_StairPost{i}", u_rail, vb, zb + 0.01, zb + 0.19, 0.014, mat=MATS["wrought_iron"])
        make_cyl(coll, f"Ext_Rail_StairBal{i}", u_rail, vb, zb + 0.255, zb + 0.875, 0.010 if i in (0, n_steps) else 0.008, mat=MATS["wrought_iron"])
    # Porch front railing (between columns, leaving North stair opening clear!) & South side railing
    make_box(coll, "Ext_Rail_FrontTop", col_u0 + 0.09, col_u0 + 0.14, -2.08, 2.08, Z_PORCH + 0.88, Z_PORCH + 0.92, MATS["wrought_iron"])
    make_box(coll, "Ext_Rail_FrontBot", col_u0 + 0.09, col_u0 + 0.14, -2.08, 2.08, Z_PORCH + 0.10, Z_PORCH + 0.13, MATS["wrought_iron"])
    for k in range(21):
        bv = -2.00 + k * 0.20
        make_cyl(coll, f"Ext_Rail_FrontBal{k}", col_u0 + 0.115, bv, Z_PORCH + 0.135, Z_PORCH + 0.875, 0.008, mat=MATS["wrought_iron"])
    make_box(coll, "Ext_Rail_SouthTop", col_u1 + 0.02, pu1 - 0.04, -2.28, -2.22, Z_PORCH + 0.88, Z_PORCH + 0.92, MATS["wrought_iron"])
    make_box(coll, "Ext_Rail_SouthBot", col_u1 + 0.02, pu1 - 0.04, -2.28, -2.22, Z_PORCH + 0.10, Z_PORCH + 0.13, MATS["wrought_iron"])
    for k in range(10):
        bu = col_u1 + 0.14 + k * 0.21
        make_cyl(coll, f"Ext_Rail_SouthBal{k}", bu, -2.25, Z_PORCH + 0.135, Z_PORCH + 0.875, 0.008, mat=MATS["wrought_iron"])

    # Twin tall vertical frosted-white modern exterior wall sconces flanking entry doors (gsv_02, gsv_08)
    for lbl, sv in (("N", 1.44), ("S", -1.44)):
        make_box(coll, f"Ext_Sconce_Back_{lbl}", -HALF_U - 0.12, -HALF_U - 0.01, sv - 0.08, sv + 0.08, 2.58, 3.16, MATS["wrought_iron"])
        make_box(coll, f"Ext_Sconce_Lens_{lbl}", -HALF_U - 0.15, -HALF_U - 0.125, sv - 0.06, sv + 0.06, 2.62, 3.12, MATS["sconce_glow"])

    # Black wrought-iron porch bench on South half of raised porch (gsv_02, gsv_08)
    bu0, bu1 = pu0 + 0.58, pu0 + 1.10
    make_box(coll, "Ext_Bench_Seat", bu0, bu1, -2.02, -1.04, Z_PORCH + 0.44, Z_PORCH + 0.48, MATS["wrought_iron"])
    make_box(coll, "Ext_Bench_Back", bu1 - 0.05, bu1, -2.02, -1.04, Z_PORCH + 0.50, Z_PORCH + 0.92, MATS["wrought_iron"])
    for lx in (bu0 + 0.04, bu1 - 0.04):
        for ly in (-1.98, -1.08):
            make_box(coll, f"Ext_Bench_Leg_{lx:.2f}_{ly:.2f}", lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, Z_PORCH + GAP, Z_PORCH + 0.435, MATS["wrought_iron"])


def _build_exterior_signage(coll):
    """Exact Riverside Covenant Church NE-North wall sign, RAMP ACCESS sign,
    East ADA parking sign & West cornerstone (gsv_04, gsv_05, gsv_07, gsv_08)."""
    # Large crisp white Riverside Covenant Church wall sign on NE-North brick bay (gsv_05 & gsv_08!)
    su0, su1, sz0, sz1 = 12.15, 15.15, 1.62, 3.48
    make_box(coll, "Ext_WallSign_Backing", su0, su1, HALF_V + 0.01, HALF_V + 0.055, sz0, sz1, MATS["white_trim"])
    make_textured_panel(
        coll, "Ext_WallSign_Face",
        (su1 - 0.02, HALF_V + 0.060, sz0 + 0.02), (su0 + 0.02, HALF_V + 0.060, sz0 + 0.02),
        (su0 + 0.02, HALF_V + 0.060, sz1 - 0.02), (su1 - 0.02, HALF_V + 0.060, sz1 - 0.02),
        MATS["tex_wall_sign"],
    )
    # Small white "RAMP ACCESS" sign near NE brick corner (gsv_04 & gsv_07!)
    make_box(coll, "Ext_RampSign_Back", HALF_U + 0.01, HALF_U + 0.035, 5.55, 6.25, 2.25, 2.78, MATS["white_trim"])
    make_textured_panel(
        coll, "Ext_RampSign_Face",
        (HALF_U + 0.040, 5.57, 2.27), (HALF_U + 0.040, 6.23, 2.27),
        (HALF_U + 0.040, 6.23, 2.76), (HALF_U + 0.040, 5.57, 2.76),
        MATS["tex_ramp_sign"],
    )
    # Blue accessible parking sign on East brick wall (gsv_07!)
    make_box(coll, "Ext_AdaSign_Back", HALF_U + 0.01, HALF_U + 0.035, 1.65, 2.05, 1.25, 1.78, MATS["white_trim"])
    make_textured_panel(
        coll, "Ext_AdaSign_Face",
        (HALF_U + 0.040, 1.67, 1.27), (HALF_U + 0.040, 2.03, 1.27),
        (HALF_U + 0.040, 2.03, 1.76), (HALF_U + 0.040, 1.67, 1.76),
        MATS["tex_ada_sign"],
    )
    # Dedication cornerstone on NW-North brick bay (gsv_01, gsv_08)
    make_box(coll, "Ext_Cornerstone_Block", -14.80, -13.70, HALF_V + 0.005, HALF_V + 0.030, 0.72, 1.22, MATS["limestone"])
    make_textured_panel(
        coll, "Ext_Cornerstone_Face",
        (-13.72, HALF_V + 0.035, 0.74), (-14.78, HALF_V + 0.035, 0.74),
        (-14.78, HALF_V + 0.035, 1.20), (-13.72, HALF_V + 0.035, 1.20),
        MATS["tex_cornerstone"],
    )


def _bm_add_tube(bm, p0_uvz, p1_uvz, r0, r1, segs=8):
    w0 = uvz_to_world(*p0_uvz)
    w1 = uvz_to_world(*p1_uvz)
    dv = w1 - w0
    if dv.length < 1e-5:
        return
    z_axis = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(z_axis.z) < 0.95 else Vector((1, 0, 0))
    x_axis = ref.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    v0s, v1s = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        v0s.append(bm.verts.new(w0 + (x_axis * ca + y_axis * sa) * r0))
        v1s.append(bm.verts.new(w1 + (x_axis * ca + y_axis * sa) * r1))
    bm.faces.new(list(reversed(v0s)))
    bm.faces.new(v1s)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])


def _add_organic_tree(coll, name, u0, v0, trunk_h, crown_r, seed=1, evergreen=False):
    """Pure unified branching trunk + limbs + multi-tone feathery leaf fronds (ZERO spheres, 0 self-SAT!)."""
    rng = random.Random(seed)
    me_wood = bpy.data.meshes.new(f"{name}_Wood")
    bm_wood = bmesh.new()
    _bm_add_tube(bm_wood, (u0, v0, Z_GROUND), (u0, v0, trunk_h), 0.16 if not evergreen else 0.19, 0.08, segs=10)
    anchors = []
    if evergreen:
        tiers = 9
        for t in range(tiers):
            frac = t / max(1, tiers - 1)
            tz = trunk_h * (0.26 + 0.72 * frac)
            tr = crown_r * (1.10 - 0.78 * frac)
            n_boughs = 8 - t // 3
            for b in range(n_boughs):
                ang = (2.0 * math.pi * b / n_boughs) + t * 0.52 + rng.uniform(-0.18, 0.18)
                p_end = (u0 + math.cos(ang) * tr, v0 + math.sin(ang) * tr, tz - 0.22)
                _bm_add_tube(bm_wood, (u0, v0, tz + 0.12), p_end, 0.036 * (1.0 - 0.4 * frac), 0.012, segs=6)
                anchors.append((p_end, 0.72 * (1.0 - 0.32 * frac)))
                anchors.append(((0.45 * u0 + 0.55 * p_end[0], 0.45 * v0 + 0.55 * p_end[1], tz + 0.02), 0.65))
        anchors.append(((u0, v0, trunk_h + 0.48), 0.60))
    else:
        n_limbs = 9
        for b in range(n_limbs):
            ang = 2.0 * math.pi * b / n_limbs + rng.uniform(-0.18, 0.18)
            tier_f = 0.78 if b % 2 == 0 else 1.04
            l_len = crown_r * tier_f * rng.uniform(0.75, 1.02)
            z_start = trunk_h * rng.uniform(0.58, 0.88)
            z_end = trunk_h + crown_r * rng.uniform(0.35, 0.86)
            p_mid = (u0 + math.cos(ang) * l_len * 0.55, v0 + math.sin(ang) * l_len * 0.55, 0.5 * (z_start + z_end) + 0.18)
            p_end = (u0 + math.cos(ang) * l_len, v0 + math.sin(ang) * l_len, z_end)
            _bm_add_tube(bm_wood, (u0, v0, z_start), p_mid, 0.056, 0.036, segs=7)
            _bm_add_tube(bm_wood, p_mid, p_end, 0.036, 0.018, segs=6)
            anchors.append((p_mid, 0.72))
            for sub in (-0.52, 0.52):
                sa = ang + sub
                p_sub = (p_end[0] + math.cos(sa) * crown_r * 0.44, p_end[1] + math.sin(sa) * crown_r * 0.44, z_end + rng.uniform(0.14, 0.52))
                _bm_add_tube(bm_wood, p_end, p_sub, 0.022, 0.010, segs=5)
                anchors.append((p_sub, 0.78))
            anchors.append((p_end, 0.84))
        for cz_off in (0.35, 0.75, 1.05):
            anchors.append(((u0 + rng.uniform(-0.35, 0.35), v0 + rng.uniform(-0.35, 0.35), trunk_h + crown_r * cz_off), 0.88))
    bmesh.ops.recalc_face_normals(bm_wood, faces=bm_wood.faces)
    set_flat_uvs(bm_wood, 1.0)
    bm_wood.to_mesh(me_wood)
    bm_wood.free()
    obj_w = bpy.data.objects.new(f"{name}_Wood", me_wood)
    for p in obj_w.data.polygons:
        p.use_smooth = True
    obj_w.data.materials.append(MATS["bark"])
    link_obj(obj_w, coll)

    # Lush multi-tone feathery leaf frond canopy anchored tightly around limbs & twigs
    leaf_mats = [MATS["pine_needle"], MATS["leaf_1"]] if evergreen else [MATS["leaf_1"], MATS["leaf_2"], MATS["leaf_3"]]
    for m_idx, lmat in enumerate(leaf_mats):
        me = bpy.data.meshes.new(f"{name}_Leaves_{m_idx}")
        bm = bmesh.new()
        for a_idx, ((au, av, az), rad) in enumerate(anchors):
            n_cards = 20 if evergreen else 16
            for _ in range(n_cards):
                ang = rng.uniform(0, 2.0 * math.pi)
                tilt = rng.uniform(-0.85, 0.85)
                dist = rng.uniform(0.04, rad * 0.92)
                cu = au + math.cos(ang) * dist
                cv = av + math.sin(ang) * dist
                cz = az + rng.uniform(-rad * 0.42, rad * 0.48)
                fw = rng.uniform(0.20, 0.38)
                fl = rng.uniform(0.32, 0.56)
                ca, sa = math.cos(ang), math.sin(ang)
                st = math.sin(tilt)
                pts = [
                    (cu - ca * fl * 0.45, cv - sa * fl * 0.45, cz - st * fl * 0.32),
                    (cu - sa * fw * 0.5, cv + ca * fw * 0.5, cz + 0.08),
                    (cu + ca * fl * 0.55, cv + sa * fl * 0.55, cz + st * fl * 0.38),
                    (cu + sa * fw * 0.5, cv - ca * fw * 0.5, cz - 0.06),
                ]
                bm.faces.new([bm.verts.new(uvz_to_world(*p)) for p in pts])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        set_flat_uvs(bm, 1.0)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(f"{name}_Leaves_{m_idx}", me)
        obj.data.materials.append(lmat)
        link_obj(obj, coll)


def _add_organic_shrub_row(coll, name, pts_uv, seed=10):
    """Feathery multi-stem foundation shrubs (ZERO spheres!) with optional daffodils."""
    rng = random.Random(seed)
    leaf_mats = [MATS["leaf_1"], MATS["leaf_2"], MATS["leaf_3"]]
    for m_idx, lmat in enumerate(leaf_mats):
        me = bpy.data.meshes.new(f"{name}_Sprigs_{m_idx}")
        bm = bmesh.new()
        for (su, sv, rad, ht) in pts_uv:
            for _ in range(68):
                a = rng.uniform(0, 2.0 * math.pi)
                r = rng.uniform(0.03, rad)
                z = rng.uniform(0.08, ht)
                cu, cv = su + math.cos(a) * r, sv + math.sin(a) * r
                fw, fl = rng.uniform(0.11, 0.20), rng.uniform(0.18, 0.32)
                ca, sa = math.cos(a), math.sin(a)
                pts = [
                    (cu - ca * fl * 0.4, cv - sa * fl * 0.4, z - 0.05),
                    (cu - sa * fw * 0.5, cv + ca * fw * 0.5, z + 0.03),
                    (cu + ca * fl * 0.6, cv + sa * fl * 0.6, z + 0.11),
                    (cu + sa * fw * 0.5, cv - ca * fw * 0.5, z + 0.01),
                ]
                bm.faces.new([bm.verts.new(uvz_to_world(*p)) for p in pts])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new(f"{name}_Sprigs_{m_idx}", me)
        obj.data.materials.append(lmat)
        link_obj(obj, coll)


def _build_site_and_landscaping(coll):
    """Non-overlapping site apron (North asphalt parking w/ white stalls, concrete walks,
    gravel foundation drip strip, lawns, NW daffodil bed, yard lantern, and organic trees)."""
    # Strict non-overlapping planar tiles at Z = -0.04..0.00 (ZERO Z-fighting!)
    # 1. Perimeter gravel foundation drip strip cleanly around ALL 4 sides (zero dark gap!)
    make_box(coll, "Site_Gravel_N", -HALF_U - 0.45, HALF_U + 0.45, HALF_V + GAP, HALF_V + 0.55, -0.04, 0.00, MATS["gravel"])
    make_box(coll, "Site_Gravel_S", -HALF_U - 0.45, HALF_U + 0.45, -HALF_V - 0.55, -HALF_V - GAP, -0.04, 0.00, MATS["gravel"])
    make_box(coll, "Site_Gravel_E", HALF_U + GAP, HALF_U + 0.45, -HALF_V, HALF_V, -0.04, 0.00, MATS["gravel"])
    make_box(coll, "Site_Gravel_W", -HALF_U - 0.45, -HALF_U - GAP, -HALF_V, HALF_V, -0.04, 0.00, MATS["gravel"])
    # 2. North asphalt parking lot (v = +7.22 .. +14.20) & East parking apron (u = +16.66 .. +19.40)
    make_box(coll, "Site_Asphalt_N", -16.65, 19.40, HALF_V + 0.555, 14.20, -0.04, 0.00, MATS["asphalt"])
    make_box(coll, "Site_Asphalt_E", HALF_U + 0.455, 19.40, -HALF_V - 0.55, HALF_V + 0.55, -0.04, 0.00, MATS["asphalt"])
    # Painted crisp white perpendicular parking stall stripes along North lot (gsv_01, gsv_04)
    for k in range(11):
        su = -13.2 + k * 2.85
        make_box(coll, f"Site_ParkingStripe_{k}", su - 0.055, su + 0.055, 9.20, 13.75, 0.001, 0.008, MATS["paint_stripe"])
    # Concrete sidewalk along North edge (Lindberg Rd edge)
    make_box(coll, "Site_Sidewalk_N", -21.20, 19.40, 14.205, 15.65, -0.04, 0.025, MATS["concrete"])
    # West concrete entry apron connecting staircase to NW sidewalk & Woodland Ave
    make_box(coll, "Site_Walk_WEntry", -21.20, -HALF_U - 0.455, 5.20, 8.80, -0.04, 0.015, MATS["concrete"])
    make_box(coll, "Site_Sidewalk_W", -21.20, -19.85, -10.50, 5.195, -0.04, 0.025, MATS["concrete"])
    make_box(coll, "Site_Sidewalk_NWLink", -21.20, -19.85, 8.805, 14.20, -0.04, 0.025, MATS["concrete"])
    # Clean non-overlapping grass lawns (NW corner, West front lawn, South lawn)
    make_box(coll, "Site_Lawn_NW", -19.845, -16.655, 8.805, 14.20, -0.04, 0.00, MATS["grass"])
    make_box(coll, "Site_Lawn_WFront", -19.845, -HALF_U - 0.455, -10.50, 5.195, -0.04, 0.00, MATS["grass"])
    make_box(coll, "Site_Lawn_South", -HALF_U - 0.45, 19.40, -10.50, -HALF_V - 0.555, -0.04, 0.00, MATS["grass"])

    # NW lawn mulched daffodil flowerbed (organic scattered blooms with >=14 cm spacing -> 0 SAT!)
    make_box(coll, "Site_Flowerbed_NW", -19.10, -17.10, 9.35, 10.65, 0.002, 0.045, MATS["mulch"])
    rng_d = random.Random(88)
    daff_pts = []
    for _ in range(300):
        if len(daff_pts) >= 18:
            break
        fu = rng_d.uniform(-18.95, -17.25)
        fv = rng_d.uniform(9.50, 10.50)
        if all((fu - pu) ** 2 + (fv - pv) ** 2 >= 0.15 ** 2 for (pu, pv) in daff_pts):
            daff_pts.append((fu, fv))
    for k, (fu, fv) in enumerate(daff_pts):
        fh = rng_d.uniform(0.20, 0.30)
        make_cyl(coll, f"Site_DaffStem_{k}", fu, fv, 0.048, fh, 0.011, mat=MATS["leaf_2"])
        make_cyl(coll, f"Site_DaffBloom_{k}", fu, fv, fh + 0.005, fh + 0.075, 0.044, 0.022, segs=7, mat=MATS["flower_yellow"])

    # Classic black South-lawn post lantern (gsv_06!)
    make_cyl(coll, "Site_YardPost_Pole", -8.20, -8.85, Z_GROUND, 2.05, 0.036, mat=MATS["wrought_iron"])
    make_box(coll, "Site_YardPost_Head", -8.32, -8.08, -8.97, -8.73, 2.055, 2.34, MATS["sconce_glow"])
    make_box(coll, "Site_YardPost_Cap", -8.36, -8.04, -9.01, -8.69, 2.345, 2.42, MATS["wrought_iron"])

    # Lush foundation shrubs along South wall (gsv_03 & gsv_06) + small shrub beside SW porch (gsv_08!)
    south_shrubs = [(-13.8, -7.8, 0.78, 1.35), (-11.6, -7.8, 0.85, 1.48), (-7.2, -7.8, 0.78, 1.32),
                    (-2.4, -7.8, 0.88, 1.50), (2.5, -7.8, 0.82, 1.40), (7.4, -7.8, 0.78, 1.30), (12.8, -7.8, 0.86, 1.46)]
    _add_organic_shrub_row(coll, "Site_SouthShrubs", south_shrubs, seed=21)
    _add_organic_shrub_row(coll, "Site_SWPorchShrub", [(-18.2, -4.6, 0.74, 1.18)], seed=37)

    # Organic branching deciduous & evergreen trees matching gsv_01, gsv_05, gsv_06, gsv_08
    # (Placed carefully clear of window lines & building eaves so 0 pokes & 0 blocked glazing!)
    _add_organic_tree(coll, "Site_Tree_NWLawn", -18.3, 12.1, 3.1, 2.25, seed=101, evergreen=False)
    _add_organic_tree(coll, "Site_Tree_SouthPine", -2.35, -9.85, 6.2, 2.15, seed=202, evergreen=True)
    _add_organic_tree(coll, "Site_Tree_SEShade", 15.8, -9.6, 4.4, 2.25, seed=303, evergreen=False)
    _add_organic_tree(coll, "Site_Tree_SWShade", -18.5, -9.2, 3.9, 2.15, seed=404, evergreen=False)


def build_exterior(coll):
    _build_side_wall_with_bays(coll, +1)
    _build_side_wall_with_bays(coll, -1)
    _build_gable_end_walls(coll)
    _build_main_roof_and_chimney(coll)
    _build_west_entry_portico(coll)
    _build_exterior_signage(coll)
    _build_site_and_landscaping(coll)
