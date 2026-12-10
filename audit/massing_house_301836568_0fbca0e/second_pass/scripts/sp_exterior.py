"""Museum-grade English Tudor Revival exterior for Rank 86: Sigma Pi (130 N. Russell St., Purdue GIS FID 776)."""
from __future__ import annotations

import math
from mathutils import Vector
from sp_core import (
    MeshBuilder,
    add_tudor_window_uv,
    add_wall_with_openings_uv,
    uv_to_world,
)


def _add_x_brace_panel_uv(
    mb_trim: MeshBuilder,
    axis: str,
    pos_ext: float,
    out_sign: int,
    s0: float,
    s1: float,
    z0: float,
    z1: float,
) -> None:
    """Signature Sigma Pi Tudor XX cross-timber spandrel panel directly beneath 2F windows (gsv_01..07!)."""
    d0 = pos_ext + out_sign * 0.012
    d1 = pos_ext + out_sign * 0.044
    u_lo, u_hi = min(d0, d1), max(d0, d1)
    # Horizontal top/bottom rails + central vertical divider + twin X diagonals (2 bays: XX!)
    mid = 0.5 * (s0 + s1)
    if axis == "u":
        mb_trim.add_box_uv(u_lo, u_hi, s0, s1, z0, z0 + 0.055, "timber_espresso")
        mb_trim.add_box_uv(u_lo, u_hi, s0, s1, z1 - 0.055, z1, "timber_espresso")
        mb_trim.add_box_uv(u_lo, u_hi, mid - 0.032, mid + 0.032, z0 + 0.062, z1 - 0.062, "timber_espresso")
    else:
        mb_trim.add_box_uv(s0, s1, u_lo, u_hi, z0, z0 + 0.055, "timber_espresso")
        mb_trim.add_box_uv(s0, s1, u_lo, u_hi, z1 - 0.055, z1, "timber_espresso")
        mb_trim.add_box_uv(mid - 0.032, mid + 0.032, u_lo, u_hi, z0 + 0.062, z1 - 0.062, "timber_espresso")
    for ba, bb in ((s0 + 0.04, mid - 0.04), (mid + 0.04, s1 - 0.04)):
        zb0, zb1 = z0 + 0.065, z1 - 0.065
        t = 0.036
        # Two crisp diagonal bars separated 8 mm in depth so diagonals NEVER overlap in SAT!
        for k, pts2 in enumerate((
            [(ba, zb0), (ba + t, zb0), (bb, zb1), (bb - t, zb1)],
            [(bb - t, zb0), (bb, zb0), (ba + t, zb1), (ba, zb1)],
        )):
            da = pos_ext + out_sign * (0.014 + k * 0.018)
            db = pos_ext + out_sign * (0.026 + k * 0.018)
            if axis == "u":
                mb_trim.add_prism_vz(pts2, min(da, db), max(da, db), "timber_espresso")
            else:
                mb_trim.add_prism_uz(pts2, min(da, db), max(da, db), "timber_espresso")


def _add_half_timber_grid_uv(
    mb_trim: MeshBuilder,
    axis: str,
    pos_ext: float,
    out_sign: int,
    s0: float,
    s1: float,
    z0: float,
    z1: float,
    stiles: list[float],
    rails: list[float],
    openings: list[tuple[float, float, float, float]],
) -> None:
    """Dark espresso Tudor half-timber rails & vertical stiles strictly split clear of windows (0 SAT, 0 blocked glazing!)."""
    d_r0, d_r1 = pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.052
    d_s0, d_s1 = pos_ext + out_sign * 0.012, pos_ext + out_sign * 0.044
    hr = 0.070
    hs = 0.055

    def _bar(a: float, b: float, za: float, zb: float, da: float, db: float) -> None:
        if b <= a + 0.03 or zb <= za + 0.03:
            return
        if axis == "u":
            mb_trim.add_box_uv(min(da, db), max(da, db), a, b, za, zb, "timber_espresso")
        else:
            mb_trim.add_box_uv(a, b, min(da, db), max(da, db), za, zb, "timber_espresso")

    for rz in rails:
        _bar(s0, s1, rz - hr, rz + hr, d_r0, d_r1)

    z_breaks = sorted({z0} | {rz - hr - 0.010 for rz in rails if z0 < rz - hr - 0.010 < z1} | {rz + hr + 0.010 for rz in rails if z0 < rz + hr + 0.010 < z1} | {z1})
    for st in stiles:
        if any(oa - 0.10 <= st <= ob + 0.10 for oa, ob, _, _ in openings):
            # Split around overlapping opening z-range
            for i in range(len(z_breaks) - 1):
                za, zb = z_breaks[i], z_breaks[i + 1]
                if any(abs(0.5 * (za + zb) - rz) < hr + 0.005 for rz in rails):
                    continue
                blocked = False
                for oa, ob, oza, ozb in openings:
                    if oa - 0.10 <= st <= ob + 0.10 and not (zb <= oza - 0.10 or za >= ozb + 0.10):
                        blocked = True
                        break
                if not blocked:
                    _bar(st - hs, st + hs, za, zb, d_s0, d_s1)
        else:
            for i in range(len(z_breaks) - 1):
                za, zb = z_breaks[i], z_breaks[i + 1]
                if any(abs(0.5 * (za + zb) - rz) < hr + 0.005 for rz in rails):
                    continue
                _bar(st - hs, st + hs, za, zb, d_s0, d_s1)


def _add_west_dormer_uv(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder, vc: float) -> None:
    """Steep projecting West front Tudor gable dormer breaking cleanly through the eave (gsv_03/08 & eta_2004!)."""
    u_f = -9.82
    u_b = -6.70
    hw = 1.28
    ze = 9.35
    zp = 11.90
    # Dormer side cheeks, SOLID front stucco wall w/ recessed Tudor attic double window & gable face (>=12 mm clear -> 0 SAT!)
    mb_ext.add_box_uv(u_f, u_b, vc - hw, vc - hw + 0.14, ze + 0.015, ze + 1.14, "stucco_cream")
    mb_ext.add_box_uv(u_f, u_b, vc + hw - 0.14, vc + hw, ze + 0.015, ze + 1.14, "stucco_cream")
    mb_ext.add_box_uv(u_f, u_f + 0.14, vc - hw + 0.15, vc + hw - 0.15, ze + 0.015, ze + 1.14, "stucco_cream")
    # Recessed dark-espresso Tudor dormer attic window frame & dark reflective panes (>= 8 mm clear -> 0 SAT!)
    mb_trim.add_box_uv(u_f - 0.044, u_f - 0.010, vc - 0.72, vc + 0.72, ze + 0.16, ze + 0.98, "timber_espresso")
    mb_trim.add_box_uv(u_f - 0.064, u_f - 0.052, vc - 0.64, vc - 0.03, ze + 0.24, ze + 0.90, "charcoal_metal")
    mb_trim.add_box_uv(u_f - 0.064, u_f - 0.052, vc + 0.03, vc + 0.64, ze + 0.24, ze + 0.90, "charcoal_metal")
    mb_ext.add_prism_vz([(vc - hw, ze + 1.155), (vc + hw, ze + 1.155), (vc, zp - 0.14)], u_f, u_f + 0.14, "stucco_cream")
    # Dark timber gable collar-tie & vertical king-post
    mb_trim.add_box_uv(u_f - 0.044, u_f - 0.010, vc - 0.68, vc + 0.68, zp - 0.85, zp - 0.74, "timber_espresso")
    mb_trim.add_box_uv(u_f - 0.044, u_f - 0.010, vc - 0.055, vc + 0.055, zp - 0.73, zp - 0.22, "timber_espresso")
    # Sloped charcoal-shingle dormer roof planes + dark timber bargeboards
    p_l = [(vc - hw - 0.22, ze + 0.96), (vc - 0.010, zp), (vc - 0.010, zp + 0.16), (vc - hw - 0.22, ze + 1.12)]
    p_r = [(vc + 0.010, zp), (vc + hw + 0.22, ze + 0.96), (vc + hw + 0.22, ze + 1.12), (vc + 0.010, zp + 0.16)]
    mb_ext.add_prism_vz(p_l, u_f - 0.28, u_b, "shingle_roof")
    mb_ext.add_prism_vz(p_r, u_f - 0.28, u_b, "shingle_roof")
    mb_trim.add_prism_vz([(vc - hw - 0.22, ze + 0.90), (vc - 0.010, zp - 0.06), (vc - 0.010, zp + 0.04), (vc - hw - 0.22, ze + 1.00)], u_f - 0.36, u_f - 0.29, "timber_espresso")
    mb_trim.add_prism_vz([(vc + 0.010, zp - 0.06), (vc + hw + 0.22, ze + 0.90), (vc + hw + 0.22, ze + 1.00), (vc + 0.010, zp + 0.04)], u_f - 0.36, u_f - 0.29, "timber_espresso")


def build_exterior(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder) -> None:
    """Build Sigma Pi FID 776 exterior: fieldstone terrace, dark clinker brick 1F & SW catslide wing, half-timbered 2F/3F stucco & multi-gable Tudor roof."""
    z_t = 1.18   # Top of fieldstone raised terrace wall (1F floor = 1.20 m!)
    z_12 = 4.05  # 1F brick top / 2F timber belt course
    z_23 = 6.75  # 2F/3F timber belt course
    z_eave = 9.35

    # Exact FID 776 orthogonal boundaries in (u, v):
    u_w = -9.685
    u_e_n = 1.093
    u_e_s = -1.318
    u_e_wing = 9.752
    v_n = 16.579
    v_s = -16.538
    v_ew_n = 4.284
    v_ew_s = -12.846
    v_sol_n = -10.134
    u_sol_e = 2.722

    # =========================================================================
    # 1. FIELDSTONE RUBBLE BASE & RAISED FRONT/NORTH TERRACE DECK (z = -0.06..1.18 m, gsv_01/02/05/08!)
    # =========================================================================
    # Main building plinth base under enclosed wings (strictly below z_f1 = 1.20 -> 0 SAT!)
    mb_ext.add_box_uv(u_w, u_e_n, v_ew_n + 0.012, v_n, -0.06, z_t, "fieldstone")
    mb_ext.add_box_uv(u_w, u_e_wing, v_sol_n + 0.012, v_ew_n, -0.06, z_t, "fieldstone")
    mb_ext.add_box_uv(u_w, u_e_s, v_s, v_sol_n, -0.06, z_t, "fieldstone")
    mb_ext.add_box_uv(u_sol_e, u_e_wing, v_ew_s, v_sol_n, -0.06, z_t, "fieldstone")
    # Projecting Raised West Russell St. Fieldstone Terrace (u = -11.45..-9.70, v = -16.54..+11.20) w/ limestone cap!
    mb_ext.add_box_uv(-11.45, u_w - 0.012, v_s, 11.20, -0.06, z_t - 0.08, "fieldstone")
    mb_trim.add_box_uv(-11.52, u_w - 0.012, v_s - 0.04, 11.24, z_t - 0.07, z_t + 0.01, "limestone_cap")
    # Chamfered NW Concrete Corner Porch Deck (holds signature purple-and-gold ΣΠ bench! gsv_02/05!)
    mb_ext.add_box_uv(-11.85, u_w - 0.012, 11.25, 16.58, -0.06, 0.72, "fieldstone")
    mb_trim.add_box_uv(-11.92, u_w - 0.012, 11.25, 16.64, 0.73, 0.84, "concrete_walk")
    # North Fieldstone Terrace Cheek Wall along W. 4th St. (v = 16.59..17.15)
    mb_ext.add_box_uv(u_w, u_e_n, v_n + 0.012, v_n + 0.56, -0.06, z_t - 0.08, "fieldstone")
    mb_trim.add_box_uv(u_w - 0.04, u_e_n + 0.04, v_n + 0.012, v_n + 0.62, z_t - 0.07, z_t + 0.01, "limestone_cap")

    # TWO Iconic West Front Concrete Entry Stairways w/ Sloped Cheek Walls (discrete step blocks -> 0 SAT!)
    for sv in (-5.70, 5.90):
        hw_s = 1.25 if sv < 0 else 0.95
        for step in range(6):
            st_u0 = -13.25 + step * 0.30
            st_u1 = st_u0 + 0.288
            sz1 = 0.18 + step * 0.17
            mb_trim.add_box_uv(st_u0, st_u1, sv - hw_s, sv + hw_s, 0.008, sz1, "concrete_walk")
        for side in (-1, 1):
            cv0 = sv + side * (hw_s + 0.012)
            cv1 = sv + side * (hw_s + 0.34)
            p_chk = [(-13.35, 0.02), (-11.46, 0.02), (-11.46, z_t + 0.24), (-13.35, 0.42)]
            mb_ext.add_prism_uz(p_chk, min(cv0, cv1), max(cv0, cv1), "fieldstone")
            p_cap = [(-13.40, 0.43), (-11.46, z_t + 0.25), (-11.46, z_t + 0.35), (-13.40, 0.53)]
            mb_trim.add_prism_uz(p_cap, min(cv0, cv1) - 0.02, max(cv0, cv1) + 0.02, "limestone_cap")
    # Black Wrought-Iron SW Terrace Railing (v = -16.40..-7.35, gsv_01/03/08!)
    mb_trim.add_box_uv(-11.42, -11.35, -16.40, -7.35, z_t + 0.88, z_t + 0.94, "iron_black")
    mb_trim.add_box_uv(-11.42, -11.35, -16.40, -7.35, z_t + 0.14, z_t + 0.18, "iron_black")
    for k in range(18):
        pv = -16.30 + k * 0.52
        mb_trim.add_box_uv(-11.41, -11.36, pv - 0.018, pv + 0.018, z_t + 0.02, z_t + 0.87, "iron_black")

    # =========================================================================
    # 2. WEST FRONT FACADE (u = -9.685, FACING N. RUSSELL STREET — HERO ELEVATION!)
    # =========================================================================
    # 2a. Recessed Open NW Corner Brick Veranda Colonnade (1F: v ∈ [+10.80, +16.58], u ∈ [-9.685, -7.30], gsv_02/05!)
    mb_ext.add_box_uv(u_w, u_w + 0.62, 15.96, v_n, z_t + 0.012, z_12, "brick_clinker")   # NW corner brick pier
    mb_ext.add_box_uv(u_w, u_w + 0.62, 10.80, 11.42, z_t + 0.012, z_12, "brick_clinker") # West porch south pier
    mb_ext.add_box_uv(u_w, u_w + 0.62, 11.43, 15.95, 3.45, z_12, "brick_clinker")        # West porch spandrel header
    # Recessed 1F inner brick wall behind NW porch (u = -7.30, v = 10.80..13.52 -> 0 SAT with North inner wall!)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -7.30, -1, 10.80, 13.52, z_t + 0.012, z_12, [(11.40, 13.20, 1.55, 3.42)], "brick_clinker", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -7.30, -1, 11.40, 13.20, 1.55, 3.42, cols=2)
    # 2b. Main West 1F Dark Clinker Brick Facade (v = -16.538..+10.78)
    w_f1_ops = [
        (-15.05, -13.15, 1.85, 3.38),  # SW Library south bay
        (-11.85, -9.95, 1.85, 3.38),   # SW Library north bay
        (-6.45, -4.95, 1.22, 3.35),    # GRAND ARCHED MAIN FRONT DOORWAY!
        (-3.60, -1.60, 1.85, 3.38),    # Foyer window
        (0.80, 3.40, 1.85, 3.38),      # Great Hall triple window
        (5.40, 6.40, 1.22, 3.35),      # Secondary West Timber-Gabled Entry Door!
        (8.00, 9.90, 1.85, 3.38),      # Great Hall North bay window
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w, -1, v_s, 10.78, z_t + 0.012, z_12, w_f1_ops, "brick_clinker", "plaster_warm")
    for va, vb, za, zb in w_f1_ops:
        if za > 1.50:
            add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_w, -1, va, vb, za, zb, cols=3 if (vb - va) > 2.2 else 2)
    # Grand Main Arched Brick Front Entry Doorway (v = -6.45..-4.95) w/ dark-timber arch hood + Illuminated Sigma Pi Cross Badge!
    mb_trim.add_box_uv(u_w - 0.05, u_w + 0.14, -6.44, -4.96, 1.230, 3.34, "timber_espresso")
    mb_trim.add_box_uv(u_w - 0.09, u_w - 0.06, -6.28, -5.12, 1.24, 3.18, "walnut_dark")
    mb_trim.add_box_uv(u_w - 0.11, u_w - 0.095, -6.16, -5.24, 2.38, 3.04, "charcoal_metal")  # Upper door window light
    mb_trim.add_box_uv(u_w - 0.12, u_w - 0.10, -5.26, -5.22, 2.02, 2.34, "brass_metal")      # Brass door pull
    mb_trim.add_box_uv(u_w - 0.20, u_w - 0.018, -6.58, -4.82, 3.395, 3.55, "timber_espresso") # Heavy Tudor arch lintel beam
    # Secondary West Timber-Gabled Entry Hood (v = +5.90, crimson door + white Sigma Pi Coat-of-Arms shield! gsv_01/05!)
    mb_trim.add_box_uv(u_w - 0.05, u_w + 0.14, 5.41, 6.39, 1.230, 3.34, "timber_espresso")
    mb_trim.add_box_uv(u_w - 0.08, u_w - 0.055, 5.48, 6.32, 1.24, 3.24, "door_crimson")
    mb_trim.add_box_uv(u_w - 0.11, u_w - 0.09, 6.18, 6.21, 2.04, 2.28, "brass_metal")
    # Steep projecting timber canopy hood over secondary entry
    mb_ext.add_prism_vz([(5.05, 3.38), (5.89, 4.48), (5.89, 4.62), (5.05, 3.52)], u_w - 1.15, u_w - 0.015, "shingle_roof")
    mb_ext.add_prism_vz([(5.91, 4.48), (6.75, 3.38), (6.75, 3.52), (5.91, 4.62)], u_w - 1.15, u_w - 0.015, "shingle_roof")
    for sv_p in (5.20, 6.60):
        mb_trim.add_box_uv(u_w - 1.05, u_w - 0.90, sv_p - 0.06, sv_p + 0.06, z_t + 0.02, 3.42, "timber_espresso")
    # White Sigma Pi Coat-of-Arms Shield plaque mounted North of secondary entry (v = +7.35, z = 2.68, gsv_01/05!)
    mb_trim.add_box_uv(u_w - 0.045, u_w - 0.012, 7.05, 7.65, 2.30, 3.06, "limestone_cap")
    mb_trim.add_sign_quad_uv(u_w - 0.058, 7.35, 2.68, 0.54, 0.70, "-u", "tex_crest_shield")

    # 2c. West Upper 2F/3F Facade: Split cleanly into SW FULL-HEIGHT BRICK WING (v ∈ [-16.54, -7.20]) + HALF-TIMBERED STUCCO (v ∈ [-7.18, +16.58])!
    w_sw_hi_ops = [
        (-15.05, -13.15, 4.92, 6.32), (-11.85, -9.95, 4.92, 6.32),
        (-15.05, -13.15, 7.58, 8.92), (-11.85, -9.95, 7.58, 8.92),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w, -1, v_s, -7.20, z_12 + 0.012, z_eave, w_sw_hi_ops, "brick_clinker", "plaster_warm")
    for va, vb, za, zb in w_sw_hi_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_w, -1, va, vb, za, zb, cols=2)

    # Half-Timbered Cream Stucco West Facade (v ∈ [-7.18, +16.58], z = 4.06..9.35 m!)
    w_stucco_ops = [
        # 2F windows (each gets signature XX cross-braced spandrel directly below!)
        (-3.20, -1.50, 4.95, 6.32), (1.40, 3.10, 4.95, 6.32), (4.80, 6.50, 4.95, 6.32),
        (8.00, 9.70, 4.95, 6.32), (12.20, 14.00, 4.95, 6.32),
        # 3F windows aligned cleanly beneath the 4 West front gable dormers!
        (-2.90, -1.50, 7.58, 8.92), (1.70, 3.10, 7.58, 8.92),
        (8.10, 9.50, 7.58, 8.92), (12.50, 13.90, 7.58, 8.92),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w, -1, -7.18, v_n, z_12 + 0.012, z_eave, w_stucco_ops, "stucco_cream", "plaster_warm")
    for va, vb, za, zb in w_stucco_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_w, -1, va, vb, za, zb, cols=2)
        if za < 5.5:
            _add_x_brace_panel_uv(mb_trim, "u", u_w, -1, va, vb, z_12 + 0.125, za - 0.11)
    _add_half_timber_grid_uv(
        mb_trim, "u", u_w, -1, -7.18, v_n, z_12, z_eave,
        stiles=[-6.4, -4.4, -0.4, 0.7, 3.8, 7.2, 10.6, 11.6, 14.8, 16.4],
        rails=[z_12 + 0.04, z_23, z_eave - 0.06],
        openings=w_stucco_ops,
    )
    # Vertical Tudor half-timber accent trim across the 3F panel above the middle West crimson door (01_ext!)
    for tv in (4.85, 5.65, 6.45):
        mb_trim.add_box_uv(u_w - 0.044, u_w - 0.012, tv - 0.052, tv + 0.052, z_23 + 0.082, z_eave - 0.142, "timber_espresso")

    # DRAMATIC SW ALL-BRICK CATSLIDE GABLE TRIANGLE & SWEEPING OVERHANG OVER MAIN ENTRY (v ∈ [-16.54, -4.30], gsv_01/03/08!)
    # Brick gable facade rising above u_w at v ∈ [-16.54, -7.20], sweeping North to v = -4.30 at z = 3.65 m!
    p_catslide_brick = [(-16.54, z_eave + 0.012), (-11.80, 12.75), (-4.40, 3.65), (-7.18, 3.65), (-7.18, z_eave + 0.012)]
    mb_ext.add_prism_vz([(-16.54, z_eave + 0.012), (-11.80, 12.75), (-7.20, z_eave + 0.012)], u_w - 0.14, u_w + 0.04, "brick_clinker")
    # Sweeping brick catslide hood triangle directly over arched main door (u = u_w - 0.24..u_w - 0.015, v = -7.20..-4.30)
    mb_ext.add_prism_vz([(-7.20, 3.60), (-7.20, z_eave + 0.012), (-4.30, 3.60)], u_w - 0.26, u_w - 0.015, "brick_clinker")
    # Iconic Illuminated Sigma Pi Greek Cross Badge mounted right above arched main portal (v = -5.70, z = 4.35, eta_2004_p1 & gsv_01!)
    mb_trim.add_box_uv(u_w - 0.30, u_w - 0.265, -6.08, -5.32, 3.97, 4.73, "timber_espresso")
    mb_trim.add_sign_quad_uv(u_w - 0.314, -5.70, 4.35, 0.78, 0.78, "-u", "tex_greek_badge")

    # =========================================================================
    # 3. NORTH ELEVATION (v = +16.579, FACING W. 4TH STREET & SAND VOLLEYBALL COURT, gsv_02/05!)
    # =========================================================================
    # 1F Open Brick Veranda Colonnade along North face (u = -9.685..+1.093, 4 brick piers + clean split spandrels -> 0 SAT!)
    for pu in (-6.55, -2.95, 0.45):
        mb_ext.add_box_uv(pu, pu + 0.62, v_n - 0.62, v_n, z_t + 0.012, z_12, "brick_clinker")
    for la, lb in ((-9.05, -6.565), (-5.915, -2.965), (-2.315, 0.435)):
        mb_ext.add_box_uv(la, lb, v_n - 0.62, v_n, 3.45, z_12, "brick_clinker")
    # Recessed 1F inner Great Hall North brick wall (v = +13.80, u = -7.02..u_e_n - 0.28 -> 0 SAT with East wall!)
    n_f1_ops = [(-6.20, -4.40, 1.55, 3.42), (-2.40, -0.40, 1.55, 3.42)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 13.80, +1, -7.02, u_e_n - 0.28, z_t + 0.012, z_12, n_f1_ops, "brick_clinker", "plaster_warm")
    for ua, ub, za, zb in n_f1_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 13.80, +1, ua, ub, za, zb, cols=2)
    # 2F & 3F Half-Timbered Cream Stucco North Facade (v = +16.579, u = -9.40..+1.093, gsv_02/05!)
    n_hi_ops = [
        (-8.40, -6.70, 4.95, 6.32), (-5.20, -3.50, 4.95, 6.32), (-1.90, -0.10, 4.95, 6.32),
        (-8.20, -6.70, 7.58, 8.92), (-5.00, -3.50, 7.58, 8.92), (-1.80, -0.20, 7.58, 8.92),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_n, +1, u_w + 0.275, u_e_n, z_12 + 0.012, z_eave, n_hi_ops, "stucco_cream", "plaster_warm")
    for ua, ub, za, zb in n_hi_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_n, +1, ua, ub, za, zb, cols=2)
        if za < 5.5:
            _add_x_brace_panel_uv(mb_trim, "v", v_n, +1, ua, ub, z_12 + 0.125, za - 0.11)
    _add_half_timber_grid_uv(
        mb_trim, "v", v_n, +1, u_w + 0.28, u_e_n, z_12, z_eave,
        stiles=[-9.1, -5.9, -2.7, 0.8], rails=[z_12 + 0.04, z_23, z_eave - 0.06], openings=n_hi_ops,
    )
    # North Half-Timbered Gable Peak Triangle (Z = 9.35..12.55 m!)
    mb_ext.add_prism_uz([(u_w + 0.15, z_eave + 0.012), (u_e_n - 0.15, z_eave + 0.012), (0.5 * (u_w + u_e_n), 12.48)], v_n - 0.20, v_n, "stucco_cream")
    nc_u = 0.5 * (u_w + u_e_n)
    mb_trim.add_box_uv(nc_u - 2.60, nc_u + 2.60, v_n + 0.012, v_n + 0.056, 10.65, 10.80, "timber_espresso")
    for tu in (nc_u - 1.60, nc_u, nc_u + 1.60):
        mb_trim.add_box_uv(tu - 0.06, tu + 0.06, v_n + 0.012, v_n + 0.052, z_eave + 0.02, 10.64, "timber_espresso")
    mb_trim.add_box_uv(nc_u - 0.07, nc_u + 0.07, v_n + 0.012, v_n + 0.056, 10.81, 12.35, "timber_espresso")

    # =========================================================================
    # 4. SOUTH ELEVATION (SW ALL-BRICK WING + SE GLASS SOLARIUM + SE WING, gsv_08!)
    # =========================================================================
    s_sw_ops = [
        (-8.40, -6.50, 1.85, 3.38), (-4.60, -2.70, 1.85, 3.38),
        (-8.40, -6.50, 4.92, 6.32), (-4.60, -2.70, 4.92, 6.32),
        (-8.20, -6.60, 7.58, 8.92), (-4.50, -2.90, 7.58, 8.92),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_s, -1, u_w + 0.275, u_e_s, z_t + 0.012, z_eave, s_sw_ops, "brick_clinker", "plaster_warm")
    for ua, ub, za, zb in s_sw_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_s, -1, ua, ub, za, zb, cols=2)
    # SW Wing East Return Wall (u = u_e_s = -1.318, v = -16.538..-10.134) — brick 1F + stucco 2F/3F
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_s, +1, v_s + 0.275, v_sol_n, z_t + 0.012, z_12, [(-14.6, -12.8, 1.85, 3.38)], "brick_clinker", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_s, +1, -14.6, -12.8, 1.85, 3.38, cols=2)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_s, +1, v_s + 0.275, v_sol_n, z_12 + 0.012, z_eave, [(-14.6, -12.8, 4.95, 6.32), (-14.5, -12.9, 7.58, 8.92)], "stucco_cream", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_s, +1, -14.6, -12.8, 4.95, 6.32, cols=2)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_s, +1, -14.5, -12.9, 7.58, 8.92, cols=2)
    # SE Solarium Glass Sunroom (u ∈ [-1.30, +2.705], v ∈ [-12.85, -10.13], esri_z20_overlay! 0 SAT!)
    u_se_lim = u_sol_e - 0.015
    mb_ext.add_box_uv(-1.30, u_se_lim, v_ew_s, v_sol_n, -0.06, z_t, "fieldstone")
    mb_ext.add_box_uv(-1.30, u_se_lim, v_ew_s, v_ew_s + 0.14, z_t + 0.012, 2.08, "brick_clinker")
    mb_trim.add_box_uv(-1.30, u_se_lim, v_ew_s - 0.01, v_ew_s + 0.14, 2.09, 2.18, "limestone_cap")
    for su in (-1.20, -0.30, 0.70, 1.70, 2.64):
        mb_trim.add_box_uv(su - 0.035, su + 0.035, v_ew_s + 0.02, v_ew_s + 0.11, 2.19, 3.15, "paint_white")
    for pa, pb in ((-1.14, -0.36), (-0.24, 0.64), (0.76, 1.64), (1.76, 2.58)):
        mb_glass.add_glass_quad_uv(0.5 * (pa + pb), v_ew_s + 0.07, 2.67, pb - pa, 0.90, "-v", "glass_solarium")
    # Sloped white-mullioned solarium skylight roof (rafters cleanly 10 mm above top bar -> 0 SAT!)
    mb_trim.add_box_uv(-1.26, u_se_lim, v_ew_s + 0.01, v_ew_s + 0.12, 3.16, 3.24, "paint_white")
    for su in (-1.20, -0.30, 0.70, 1.70, 2.64):
        mb_trim.add_prism_vz([(v_ew_s + 0.01, 3.25), (v_sol_n, 3.94), (v_sol_n, 4.02), (v_ew_s + 0.01, 3.33)], su - 0.035, su + 0.035, "paint_white")
    mb_ext.add_quad_3d_thick([(-1.26, v_ew_s + 0.04, 3.26), (u_se_lim - 0.04, v_ew_s + 0.04, 3.26), (u_se_lim - 0.04, v_sol_n - 0.04, 3.96), (-1.26, v_sol_n - 0.04, 3.96)], 0.035, "glass_solarium")
    # Upper 2F/3F South Wall above Solarium (v = v_sol_n = -10.134, u = -1.30..+2.72) + SE Return Wall at u = u_sol_e (seals 06_ext inner notch!)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_sol_n, -1, u_e_s + 0.015, u_sol_e, z_12 + 0.012, z_eave, [(0.0, 1.50, 4.95, 6.32), (0.0, 1.50, 7.58, 8.92)], "stucco_cream", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_sol_n, -1, 0.0, 1.50, 4.95, 6.32, cols=2)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_sol_n, -1, 0.0, 1.50, 7.58, 8.92, cols=2)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_sol_e, -1, v_ew_s + 0.275, v_sol_n - 0.012, z_12 + 0.012, z_eave, [], "stucco_cream", "plaster_warm")
    _add_half_timber_grid_uv(mb_trim, "u", u_sol_e, -1, v_ew_s + 0.28, v_sol_n - 0.02, z_12, z_eave, [-11.5], [z_12 + 0.04, z_23, z_eave - 0.06], [])

    # =========================================================================
    # 5. EAST WING, NE 1-STORY BRICK KITCHEN & BATTERED FIELDSTONE CHIMNEY (gsv_04/07!)
    # =========================================================================
    # East Wing South Wall (v = -12.846, u = +2.72..+9.75)
    ew_s_ops = [(4.20, 6.20, 1.85, 3.38), (7.20, 8.80, 1.85, 3.38), (4.20, 6.00, 4.95, 6.32), (7.20, 8.80, 4.95, 6.32), (4.40, 6.00, 7.58, 8.92), (7.20, 8.60, 7.58, 8.92)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_ew_s, -1, u_sol_e, u_e_wing - 0.275, z_t + 0.012, z_12, ew_s_ops[:2], "brick_clinker", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_ew_s, -1, u_sol_e, u_e_wing - 0.275, z_12 + 0.012, z_eave, ew_s_ops[2:], "stucco_cream", "plaster_warm")
    for ua, ub, za, zb in ew_s_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_ew_s, -1, ua, ub, za, zb, cols=2)
    _add_half_timber_grid_uv(mb_trim, "v", v_ew_s, -1, u_sol_e, u_e_wing - 0.28, z_12, z_eave, [3.5, 6.6, 9.2], [z_12 + 0.04, z_23, z_eave - 0.06], ew_s_ops[2:])

    # East Wing Main East Wall (u = +9.752, v = -12.846..+4.284, facing East parking lot, gsv_04/07!)
    ew_e_f1 = [(-10.8, -8.8, 1.85, 3.38), (-6.8, -4.6, 1.85, 3.38), (-2.6, -0.4, 1.85, 3.38), (1.2, 3.0, 1.85, 3.38)]
    ew_e_hi = [
        (-10.8, -9.0, 4.95, 6.32), (-6.8, -5.0, 4.95, 6.32), (-2.4, -0.6, 4.95, 6.32), (1.2, 2.9, 4.95, 6.32),
        (-10.6, -9.0, 7.58, 8.92), (-6.6, -5.0, 7.58, 8.92), (-2.4, -0.8, 7.58, 8.92), (1.2, 2.8, 7.58, 8.92),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_wing, +1, v_ew_s, v_ew_n, z_t + 0.012, z_12, ew_e_f1, "brick_clinker", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_wing, +1, v_ew_s, v_ew_n, z_12 + 0.012, z_eave, ew_e_hi, "stucco_cream", "plaster_warm")
    for va, vb, za, zb in ew_e_f1 + ew_e_hi:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_wing, +1, va, vb, za, zb, cols=2)
        if 4.5 < za < 5.5:
            _add_x_brace_panel_uv(mb_trim, "u", u_e_wing, +1, va, vb, z_12 + 0.125, za - 0.11)
    _add_half_timber_grid_uv(mb_trim, "u", u_e_wing, +1, v_ew_s, v_ew_n, z_12, z_eave, [-12.0, -7.8, -3.6, 0.2, 3.8], [z_12 + 0.04, z_23, z_eave - 0.06], ew_e_hi)

    # East Wing North Wall (v = +4.284, u = +1.093..+9.752, visible in gsv_04/07!)
    ew_n_hi = [(2.6, 4.3, 4.95, 6.32), (6.0, 7.7, 4.95, 6.32), (2.8, 4.2, 7.58, 8.92), (6.1, 7.5, 7.58, 8.92)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_ew_n, +1, u_e_n + 0.015, u_e_wing - 0.275, z_t + 0.012, z_12, [(7.8, 9.1, 1.85, 3.38)], "brick_clinker", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_ew_n, +1, 7.8, 9.1, 1.85, 3.38, cols=2)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_ew_n, +1, u_e_n + 0.015, u_e_wing - 0.275, z_12 + 0.012, z_eave, ew_n_hi, "stucco_cream", "plaster_warm")
    for ua, ub, za, zb in ew_n_hi:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_ew_n, +1, ua, ub, za, zb, cols=2)
    _add_half_timber_grid_uv(mb_trim, "v", v_ew_n, +1, u_e_n + 0.02, u_e_wing - 0.28, z_12, z_eave, [1.8, 5.1, 8.4], [z_12 + 0.04, z_23, z_eave - 0.06], ew_n_hi)

    # Main North Wing East Wall (u = +1.093, v = +4.30..+15.94 on 1F & +4.30..+16.30 on 2F/3F -> 0 SAT with colonnade & EW North wall!)
    nw_e_hi = [(6.2, 7.9, 4.95, 6.32), (12.2, 13.9, 4.95, 6.32), (6.3, 7.7, 7.58, 8.92), (12.3, 13.7, 7.58, 8.92)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, v_ew_n + 0.02, v_n - 0.64, z_t + 0.012, z_12, [(12.2, 13.9, 1.85, 3.38)], "brick_clinker", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_n, +1, 12.2, 13.9, 1.85, 3.38, cols=2)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, v_ew_n + 0.02, v_n - 0.275, z_12 + 0.012, z_eave, nw_e_hi, "stucco_cream", "plaster_warm")
    for va, vb, za, zb in nw_e_hi:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_n, +1, va, vb, za, zb, cols=2)
    _add_half_timber_grid_uv(mb_trim, "u", u_e_n, +1, v_ew_n + 0.02, v_n - 0.28, z_12, z_eave, [5.2, 8.8, 11.4, 15.0], [z_12 + 0.04, z_23, z_eave - 0.06], nw_e_hi)

    # 1-Story Flat-Roof NE Brick Commercial Kitchen Wing (windows clear of fieldstone chimney + grounded concrete service stoop!)
    mb_ext.add_box_uv(1.11, 7.35, 4.30, 9.25, -0.06, z_t, "fieldstone")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 9.25, +1, 1.38, 7.08, z_t + 0.012, 4.20, [(3.05, 4.25, 2.05, 3.35), (4.65, 5.80, 2.05, 3.35)], "brick_clinker", "subway_tile")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 9.25, +1, 3.05, 4.25, 2.05, 3.35, cols=2)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 9.25, +1, 4.65, 5.80, 2.05, 3.35, cols=2)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 7.35, +1, 4.32, 9.25, z_t + 0.012, 4.20, [(5.6, 6.7, 1.24, 3.32)], "brick_clinker", "subway_tile")
    # Commercial NE Kitchen Service Door w/ limestone header, dark surround, vision light, chrome lever & concrete stoop/steps (05_ext!)
    mb_trim.add_box_uv(7.30, 7.42, 5.62, 6.68, 1.24, 3.30, "timber_espresso")
    mb_trim.add_box_uv(7.428, 7.46, 5.70, 6.60, 1.26, 3.22, "walnut_dark")
    mb_trim.add_box_uv(7.468, 7.484, 5.86, 6.44, 2.48, 3.02, "charcoal_metal")
    mb_trim.add_box_uv(7.468, 7.515, 5.78, 5.83, 2.12, 2.26, "chrome_metal")
    mb_trim.add_box_uv(7.36, 7.49, 5.48, 6.82, 3.32, 3.46, "limestone_cap")
    # Grounded concrete service stoop + 5 concrete steps descending East + wrought-iron handrail (clear of parking lot u >= 10.20!)
    mb_trim.add_box_uv(7.38, 8.38, 5.38, 6.92, 0.008, 1.18, "concrete_walk")
    for k in range(5):
        su0 = 8.40 + k * 0.28
        mb_trim.add_box_uv(su0, su0 + 0.268, 5.44, 6.86, 0.008, 1.00 - k * 0.18, "concrete_walk")
    for hv in (5.44, 6.86):
        mb_trim.add_box_uv(8.30, 8.35, hv - 0.02, hv + 0.02, 1.19, 2.08, "iron_black")
        mb_trim.add_box_uv(9.62, 9.67, hv - 0.02, hv + 0.02, 0.02, 1.10, "iron_black")
        mb_trim.add_prism_uz([(8.32, 2.04), (9.65, 1.06), (9.65, 1.12), (8.32, 2.10)], hv - 0.022, hv + 0.022, "iron_black")
    mb_ext.add_box_uv(1.12, 7.34, 4.32, 9.24, 4.21, 4.34, "roof_flat_dark")
    mb_trim.add_box_uv(1.10, 7.40, 9.18, 9.32, 4.22, 4.44, "limestone_cap")
    mb_trim.add_box_uv(7.28, 7.42, 4.30, 9.17, 4.22, 4.44, "limestone_cap")
    # Commercial stainless kitchen exhaust blower on solid East brick pier (v = +3.60 -> 100% clear of East windows! gsv_04/07!)
    mb_trim.add_cyl_uv(u_e_wing + 0.36, 3.60, 3.25, 3.85, 0.30, 0.30, "stainless_satin", segs=18)

    # Massive Battered Fieldstone & Brick NE Exterior Fireplace Chimney (u ∈ [+1.11, +2.38], v ∈ [+9.55, +11.45], Z = 12.60 m, gsv_04/07!)
    mb_ext.add_prism_uz([(1.11, -0.06), (2.42, -0.06), (1.98, 4.35), (1.11, 4.35)], 9.55, 11.45, "fieldstone")
    mb_trim.add_box_uv(1.11, 2.04, 9.52, 11.48, 4.36, 4.48, "limestone_cap")
    mb_ext.add_box_uv(1.11, 1.94, 9.75, 11.25, 4.49, 12.48, "brick_clinker")
    mb_trim.add_box_uv(1.08, 2.02, 9.68, 11.32, 12.49, 12.64, "limestone_cap")

    # =========================================================================
    # 6. STEEP MULTI-GABLED CHARCOAL-SHINGLE TUDOR ROOF + CENTRAL FLAT WELL (Z = 9.35..12.85 m!)
    # =========================================================================
    ze = z_eave + 0.012
    zw = 12.08
    ov = 0.42
    # Central recessed flat dark membrane roof well (LiDAR 12.0-12.1 m, esri_z20_overlay!)
    mb_ext.add_box_uv(-7.10, -1.60, -9.80, 13.60, zw - 0.16, zw, "roof_flat_dark")
    mb_ext.add_box_uv(-1.58, 6.80, -9.80, 1.80, zw - 0.16, zw, "roof_flat_dark")

    # Perimeter steep charcoal-shingle pitched roof slopes framing the flat well (16 mm valley/ridge clearances -> 0 SAT!)
    # West slope extended cleanly into SW gable valley (-10.20..+16.95 -> ZERO open valley gap in 01_ext/07_ext!)
    mb_ext.add_quad_3d_thick([(u_w - ov, -7.18, ze), (-7.12, -10.20, zw), (-7.12, 13.60, zw), (u_w - ov, v_n + ov, ze)], 0.18, "shingle_roof")
    # Seal SW Gable East End Triangle cleanly at u = u_e_s = -1.318 with half-timbered cream stucco (06_ext!)
    mb_ext.add_prism_vz([(v_s + 0.15, ze), (-11.80, 12.76), (-7.25, ze)], u_e_s - 0.18, u_e_s, "stucco_cream")
    mb_trim.add_box_uv(u_e_s + 0.012, u_e_s + 0.052, -13.60, -10.00, 10.65, 10.78, "timber_espresso")
    mb_trim.add_box_uv(u_e_s + 0.012, u_e_s + 0.052, -11.86, -11.74, 10.79, 12.65, "timber_espresso")
    mb_trim.add_box_uv(u_e_s + 0.012, u_e_s + 0.052, -11.86, -11.74, ze + 0.02, 10.64, "timber_espresso")
    # North main gable roof slopes (v = 13.62..16.95, ridge at nc_u = -4.30, Z = 12.55 m! 16 mm valley clearance -> 0 SAT!)
    mb_ext.add_quad_3d_thick([(u_w - ov + 0.02, v_n + ov, ze), (nc_u - 0.01, v_n + ov, 12.55), (nc_u - 0.01, 13.62, zw), (-7.10, 13.62, zw)], 0.18, "shingle_roof")
    mb_ext.add_quad_3d_thick([(nc_u + 0.01, v_n + ov, 12.55), (u_e_n + ov - 0.02, v_n + ov, ze), (-1.60, 13.62, zw), (nc_u + 0.01, 13.62, zw)], 0.18, "shingle_roof")
    # North Wing East slope (v = +4.28..+16.95)
    mb_ext.add_quad_3d_thick([(-1.58, 1.82, zw), (u_e_n + ov, v_ew_n + ov + 0.02, ze), (u_e_n + ov, v_n + ov, ze), (-1.58, 13.60, zw)], 0.18, "shingle_roof")
    # East Wing North, East & South steep gable/hipped slopes (16 mm valley clearances -> 0 SAT!)
    mb_ext.add_quad_3d_thick([(-1.56, 1.80, zw), (6.78, 1.80, zw), (u_e_wing + ov - 0.02, v_ew_n + ov, ze), (u_e_n + ov + 0.02, v_ew_n + ov, ze)], 0.18, "shingle_roof")
    mb_ext.add_quad_3d_thick([(6.80, -9.78, zw), (u_e_wing + ov, v_ew_s - ov + 0.02, ze), (u_e_wing + ov, v_ew_n + ov - 0.02, ze), (6.80, 1.78, zw)], 0.18, "shingle_roof")
    mb_ext.add_quad_3d_thick([(-1.58, -9.80, zw), (u_sol_e - 0.10, v_ew_s - ov, ze), (u_e_wing + ov - 0.02, v_ew_s - ov, ze), (6.78, -9.80, zw)], 0.18, "shingle_roof")

    # Iconic SW ALL-BRICK STEEP GABLE ROOF & SWEEPING WEST CATSLIDE SLOPE (16 mm ridge separation -> 0 SAT!)
    mb_ext.add_quad_3d_thick([(u_w - ov, v_s - ov, ze), (u_e_s + ov, v_s - ov, ze), (u_e_s + ov, -11.815, 12.82), (u_w - ov, -11.815, 12.82)], 0.18, "shingle_roof")
    mb_ext.add_quad_3d_thick([(u_w - ov, -11.785, 12.82), (u_e_s + ov, -11.785, 12.82), (u_e_s + ov, -7.20, ze), (u_w - ov, -7.20, ze)], 0.18, "shingle_roof")
    # Sweeping asymmetric catslide roof lip descending down to z = 3.50 over the arched brick main entrance (gsv_01/03!)
    mb_ext.add_quad_3d_thick([(u_w - 0.56, -7.22, ze), (u_w + 0.04, -7.22, ze), (u_w + 0.04, -4.18, 3.45), (u_w - 0.56, -4.18, 3.45)], 0.16, "shingle_roof")
    mb_trim.add_prism_vz([(-16.96, ze - 0.08), (-11.815, 12.74), (-11.815, 12.92), (-16.96, ze + 0.10)], u_w - 0.56, u_w - 0.44, "timber_espresso")
    mb_trim.add_prism_vz([(-11.785, 12.74), (-4.14, 3.36), (-4.14, 3.56), (-11.785, 12.92)], u_w - 0.56, u_w - 0.44, "timber_espresso")

    # 4 Steep Projecting West Front Tudor Gable Dormers (gsv_03/08, eta_2004_page6 & esri_z20_overlay!)
    for dv in (-2.20, 2.40, 8.80, 13.20):
        _add_west_dormer_uv(mb_ext, mb_trim, mb_glass, mb_int, dv)

    # Twin South Brick-Wing Half-Timbered Tudor Gable Dormers sitting cleanly ABOVE South roof slope (0 SAT, 03_ext & 07_ext!)
    for du in (-7.40, -3.70):
        vf = v_s - 0.16
        hw_d = 1.04
        z_bot, zb_d, zp_d = 9.84, 10.50, 11.88
        # Dormer triangular side cheeks & solid front wall strictly above South roof top (z_roof_top <= 9.81 at vf+0.14!)
        cheek_poly = [(vf, z_bot), (-15.78, zb_d), (vf, zb_d)]
        mb_ext.add_prism_vz(cheek_poly, du - hw_d, du - hw_d + 0.12, "stucco_cream")
        mb_ext.add_prism_vz(cheek_poly, du + hw_d - 0.12, du + hw_d, "stucco_cream")
        mb_ext.add_box_uv(du - hw_d + 0.13, du + hw_d - 0.13, vf, vf + 0.14, z_bot, zb_d, "stucco_cream")
        mb_ext.add_prism_uz([(du - hw_d, zb_d + 0.012), (du + hw_d, zb_d + 0.012), (du, zp_d - 0.12)], vf, vf + 0.14, "stucco_cream")
        # Recessed dark-espresso attic double window + half-timber gable collar-tie & king-post
        mb_trim.add_box_uv(du - 0.62, du + 0.62, vf - 0.044, vf - 0.010, z_bot + 0.08, zb_d - 0.04, "timber_espresso")
        mb_trim.add_box_uv(du - 0.54, du - 0.03, vf - 0.064, vf - 0.052, z_bot + 0.14, zb_d - 0.10, "charcoal_metal")
        mb_trim.add_box_uv(du + 0.03, du + 0.54, vf - 0.064, vf - 0.052, z_bot + 0.14, zb_d - 0.10, "charcoal_metal")
        mb_trim.add_box_uv(du - 0.64, du + 0.64, vf - 0.044, vf - 0.010, zp_d - 0.80, zp_d - 0.70, "timber_espresso")
        mb_trim.add_box_uv(du - 0.05, du + 0.05, vf - 0.044, vf - 0.010, zp_d - 0.69, zp_d - 0.18, "timber_espresso")
        # Sloped shingle dormer roof planes terminating cleanly along true roof valley + dark-espresso bargeboards
        mb_ext.add_quad_3d_thick([(du - hw_d - 0.16, vf - 0.18, zb_d - 0.08), (du - 0.01, vf - 0.18, zp_d), (du - 0.01, -13.72, zp_d), (du - hw_d - 0.16, -15.74, zb_d - 0.08)], 0.15, "shingle_roof")
        mb_ext.add_quad_3d_thick([(du + 0.01, vf - 0.18, zp_d), (du + hw_d + 0.16, vf - 0.18, zb_d - 0.08), (du + hw_d + 0.16, -15.74, zb_d - 0.08), (du + 0.01, -13.72, zp_d)], 0.15, "shingle_roof")
        mb_trim.add_prism_uz([(du - hw_d - 0.16, zb_d - 0.14), (du - 0.01, zp_d - 0.06), (du - 0.01, zp_d + 0.04), (du - hw_d - 0.16, zb_d - 0.04)], vf - 0.26, vf - 0.19, "timber_espresso")
        mb_trim.add_prism_uz([(du + 0.01, zp_d - 0.06), (du + hw_d + 0.16, zb_d - 0.14), (du + hw_d + 0.16, zb_d - 0.04), (du + 0.01, zp_d + 0.04)], vf - 0.26, vf - 0.19, "timber_espresso")

    # Secondary Brick Chimney rising cleanly from central flat well (visible in esri_z20_overlay!)
    mb_ext.add_box_uv(-4.60, -3.55, -5.80, -4.65, zw + 0.012, 13.25, "brick_clinker")
    mb_trim.add_box_uv(-4.66, -3.49, -5.86, -4.59, 13.26, 13.40, "limestone_cap")
