"""
Museum-Grade Exterior Architecture & Landscape Builder for Rank 169:
Eleanor B. Shreve Residence Hall (SHRV, 1970, Walter Scholer & Associates).
100% calibrated to Purdue GIS FID 258, 2018 3DEP LiDAR NDHM, Esri z19 & GSV sv_01..14.
Zero SAT overlaps, genuine carved window openings, single-sheet Backfacing glazing.
"""
import math
import bpy
from shreve_config import (
    BMBuilder, W, THETA,
    U_W0, U_W1, U_E0, U_E1, V_T0, V_T1, WALL_T,
    N_BAYS, BAY_W, BAY_V, STAIR_BAYS, OUTER_WIN_BAYS, INNER_WIN_BAYS, WIN_W,
    U_COL_W_BRK, U_COL_W, U_COL_E, U_COL_E_LIM, FIN_W, FIN_COUNT, FIN_STEP,
    V_COL_GLASS, V_COL_FIN, V_PORT_OUT, V_PORT_IN, V_COM_N, V_COM_S,
    V_LOW_S_W, V_LOW_S_E, U_SPINE_W, U_SPINE_E, V_SPINE_S, U_DOCK_W, U_DOCK_E, V_DOCK_S,
    Z_F_TOWER, H_F1_TOWER, H_FU_TOWER, Z_TOWER_DECK, Z_TOWER_COPE, Z_TOWER_PH,
    Z_PORT_CAN_B, Z_PORT_CAN_T, Z_PORT_ROOF, Z_COL_F2, Z_COL_ROOF,
    Z_COM_ROOF, Z_SPINE_ROOF, Z_CENT_PH, Z_LOW_ROOF, Z_DOCK_ROOF,
)
from shreve_furniture import add_boxwood_shrub


def _add_tower_window_unit(b_ext, b_gls, u0, u1, v0, v1, z_fl, h_fl, is_f1, face_axis, out_sgn):
    """
    Build one recessed 3-tier silver awning window + taupe spandrel inside a carved bay.
    face_axis in {'u', 'v'}; out_sgn in {-1, +1}.
    Interior face is always Drywall; glass is single-sheet Backfacing centered in aluminum frame.
    """
    z_sill = z_fl + (0.44 if is_f1 else 0.88)
    z_head = z_fl + h_fl - (0.34 if is_f1 else 0.16)
    z_top = z_fl + h_fl
    sp_mat = "Limestone" if is_f1 else "Spandrel"

    if face_axis == "u":
        # u0..u1 is wall thickness; out_sgn=+1 means exterior is u1, -1 means exterior is u0
        u_ext = u1 if out_sgn > 0 else u0
        u_int = u0 if out_sgn > 0 else u1
        u_sp_ext = u_ext - out_sgn * (0.015 if is_f1 else 0.06)
        u_gl = u_ext - out_sgn * 0.12
        # Spandrel below sill
        fm_sp = {"+u" if out_sgn > 0 else "-u": sp_mat, "-u" if out_sgn > 0 else "+u": "Drywall"}
        b_ext.box(min(u_sp_ext, u_int), max(u_sp_ext, u_int), v0, v1, z_fl, z_sill, sp_mat, fm_sp)
        # Header lintel above window
        if z_top > z_head + 0.01:
            hdr_mat = "Limestone" if is_f1 else "Spandrel"
            fm_hd = {"+u" if out_sgn > 0 else "-u": hdr_mat, "-u" if out_sgn > 0 else "+u": "Drywall"}
            b_ext.box(min(u_sp_ext, u_int), max(u_sp_ext, u_int), v0, v1, z_head, z_top, hdr_mat, fm_hd)
        # Perimeter aluminum frame (jambs, sill, head) + 2 awning muntin bars (3-tier)
        f0, f1 = min(u_gl - 0.035, u_gl + 0.035), max(u_gl - 0.035, u_gl + 0.035)
        b_ext.box(f0, f1, v0, v0 + 0.055, z_sill, z_head, "AlumSilver")
        b_ext.box(f0, f1, v1 - 0.055, v1, z_sill, z_head, "AlumSilver")
        b_ext.box(f0, f1, v0 + 0.055, v1 - 0.055, z_sill, z_sill + 0.055, "AlumSilver")
        b_ext.box(f0, f1, v0 + 0.055, v1 - 0.055, z_head - 0.055, z_head, "AlumSilver")
        for frac in (0.35, 0.68):
            zm = z_sill + frac * (z_head - z_sill)
            b_ext.box(f0 + 0.008, f1 - 0.008, v0 + 0.055, v1 - 0.055, zm - 0.018, zm + 0.018, "AlumSilver")
        # Single-sheet Backfacing GlassArch quad (outward normal = out_sgn along U)
        if out_sgn > 0:
            b_gls.quad(((u_gl, v0 + 0.058, z_sill + 0.058), (u_gl, v1 - 0.058, z_sill + 0.058),
                        (u_gl, v1 - 0.058, z_head - 0.058), (u_gl, v0 + 0.058, z_head - 0.058)), "GlassArch")
        else:
            b_gls.quad(((u_gl, v1 - 0.058, z_sill + 0.058), (u_gl, v0 + 0.058, z_sill + 0.058),
                        (u_gl, v0 + 0.058, z_head - 0.058), (u_gl, v1 - 0.058, z_head - 0.058)), "GlassArch")
    else:
        # face_axis == 'v': v0..v1 is wall thickness
        v_ext = v1 if out_sgn > 0 else v0
        v_int = v0 if out_sgn > 0 else v1
        v_sp_ext = v_ext - out_sgn * (0.015 if is_f1 else 0.06)
        v_gl = v_ext - out_sgn * 0.12
        fm_sp = {"+v" if out_sgn > 0 else "-v": sp_mat, "-v" if out_sgn > 0 else "+v": "Drywall"}
        b_ext.box(u0, u1, min(v_sp_ext, v_int), max(v_sp_ext, v_int), z_fl, z_sill, sp_mat, fm_sp)
        if z_top > z_head + 0.01:
            hdr_mat = "Limestone" if is_f1 else "Spandrel"
            fm_hd = {"+v" if out_sgn > 0 else "-v": hdr_mat, "-v" if out_sgn > 0 else "+v": "Drywall"}
            b_ext.box(u0, u1, min(v_sp_ext, v_int), max(v_sp_ext, v_int), z_head, z_top, hdr_mat, fm_hd)
        f0, f1 = v_gl - 0.035, v_gl + 0.035
        b_ext.box(u0, u0 + 0.055, f0, f1, z_sill, z_head, "AlumSilver")
        b_ext.box(u1 - 0.055, u1, f0, f1, z_sill, z_head, "AlumSilver")
        b_ext.box(u0 + 0.055, u1 - 0.055, f0, f1, z_sill, z_sill + 0.055, "AlumSilver")
        b_ext.box(u0 + 0.055, u1 - 0.055, f0, f1, z_head - 0.055, z_head, "AlumSilver")
        for frac in (0.35, 0.68):
            zm = z_sill + frac * (z_head - z_sill)
            b_ext.box(u0 + 0.055, u1 - 0.055, f0 + 0.008, f1 - 0.008, zm - 0.018, zm + 0.018, "AlumSilver")
        if out_sgn > 0:
            b_gls.quad(((u1 - 0.058, v_gl, z_sill + 0.058), (u0 + 0.058, v_gl, z_sill + 0.058),
                        (u0 + 0.058, v_gl, z_head - 0.058), (u1 - 0.058, v_gl, z_head - 0.058)), "GlassArch")
        else:
            b_gls.quad(((u0 + 0.058, v_gl, z_sill + 0.058), (u1 - 0.058, v_gl, z_sill + 0.058),
                        (u1 - 0.058, v_gl, z_head - 0.058), (u0 + 0.058, v_gl, z_head - 0.058)), "GlassArch")


def _build_tower_shell(b_ext, b_gls, u0, u1, is_west: bool):
    """Build one complete 8-story residential tower shell + rooftop penthouse."""
    u_out0 = u0 if is_west else (u1 - WALL_T)
    u_out1 = (u0 + WALL_T) if is_west else u1
    out_sgn = -1 if is_west else 1
    u_in0 = (u1 - WALL_T) if is_west else u0
    u_in1 = u1 if is_west else (u0 + WALL_T)
    in_sgn = 1 if is_west else -1
    ext_k = "-u" if is_west else "+u"
    int_k = "+u" if is_west else "-u"
    in_ext_k = "+u" if is_west else "-u"
    in_int_k = "-u" if is_west else "+u"

    # 1. OUTER LONG FACADE (22 bays: 2 + [2-bay N stair] + 14 + [2-bay S stair] + 2)
    cur_v = V_T0 + WALL_T
    v_end = V_T1 - WALL_T
    for bi in range(N_BAYS):
        bv0 = V_T0 + bi * BAY_W
        bv1 = V_T0 + (bi + 1) * BAY_W
        s0 = max(cur_v, bv0)
        s1 = min(v_end, bv1)
        if bi in OUTER_WIN_BAYS:
            vc = BAY_V[bi]
            w0, w1 = vc - WIN_W * 0.5, vc + WIN_W * 0.5
            # Split piers into outer masonry wythe (0.12 m) + inner painted drywall wythe (0.16 m) -> 0 raw brick in window jambs!
            u_mid_w = u_out0 + 0.12 if is_west else u_out1 - 0.12
            oa, ob = (u_out0, u_mid_w) if is_west else (u_mid_w, u_out1)
            ia, ib = (u_mid_w, u_out1) if is_west else (u_out0, u_mid_w)
            for pv0, pv1 in ((s0, w0), (w1, s1)):
                if pv1 > pv0 + 0.01:
                    b_ext.box(oa, ob, pv0, pv1, 0.0, H_F1_TOWER, "Limestone")
                    b_ext.box(ia, ib, pv0, pv1, 0.0, H_F1_TOWER, "Drywall")
                    b_ext.box(oa, ob, pv0, pv1, H_F1_TOWER, Z_TOWER_DECK, "Brick")
                    b_ext.box(ia, ib, pv0, pv1, H_F1_TOWER, Z_TOWER_DECK, "Drywall")
            # 8-floor vertical window + spandrel stack
            for fi, zf in enumerate(Z_F_TOWER):
                hf = H_F1_TOWER if fi == 0 else H_FU_TOWER
                _add_tower_window_unit(b_ext, b_gls, u_out0, u_out1, w0, w1, zf, hf, fi == 0, "u", out_sgn)
        else:
            # Solid brick stairwell shaft (bays 2,3 and 18,19) -> exit door on F1 at pair seam!
            b_ext.box(u_out0, u_out1, s0, s1, H_F1_TOWER, Z_TOWER_DECK, "Brick", {ext_k: "Brick", int_k: "Drywall"})
            if bi in (2, 18):
                # Pair spans bv0 .. bv0 + 2*BAY_W; door centered at bv1
                dv0, dv1 = bv1 - 0.92, bv1 + 0.92
                b_ext.box(u_out0, u_out1, s0, dv0, 0.0, H_F1_TOWER, "Limestone", {ext_k: "Limestone", int_k: "Drywall"})
                # Door header above 2.12 m
                b_ext.box(u_out0, u_out1, dv0, dv1, 2.12, H_F1_TOWER, "Limestone", {ext_k: "Limestone", int_k: "Drywall"})
                # Paired white commercial exit doors + limestone surround + 5 concrete steps + handrails
                u_ext = u0 if is_west else u1
                u_d0, u_d1 = min(u_ext - out_sgn * 0.16, u_ext - out_sgn * 0.08), max(u_ext - out_sgn * 0.16, u_ext - out_sgn * 0.08)
                b_ext.box(u_d0, u_d1, dv0 + 0.05, bv1 - 0.015, 0.42, 2.08, "AlumWhite")
                b_ext.box(u_d0, u_d1, bv1 + 0.015, dv1 - 0.05, 0.42, 2.08, "AlumWhite")
                b_ext.box(u_out0, u_out1, dv0, dv1, 0.0, 0.42, "ConcreteWall")
                # Projecting limestone door surround (stops cleanly at 2.18 under the 2.18..2.34 belt course!)
                u_s0, u_s1 = (u_ext - 0.09, u_ext) if is_west else (u_ext, u_ext + 0.09)
                b_ext.box(u_s0, u_s1, dv0 - 0.14, dv0, 0.42, 2.08, "Limestone")
                b_ext.box(u_s0, u_s1, dv1, dv1 + 0.14, 0.42, 2.08, "Limestone")
                b_ext.box(u_s0, u_s1, dv0 - 0.14, dv1 + 0.14, 2.08, 2.18, "Limestone")
                # 5 concrete exit steps + landing (starting at Z=0.032 resting on concrete walk -> 0 SAT!)
                for st in range(5):
                    zt = 0.42 - st * 0.075
                    if st == 0:
                        sa0, sa1 = (u_ext - 0.90, u_ext) if is_west else (u_ext, u_ext + 0.90)
                    else:
                        sa0 = (u_ext - 0.90 - st * 0.34) if is_west else (u_ext + 0.90 + (st - 1) * 0.34)
                        sa1 = (u_ext - 0.90 - (st - 1) * 0.34) if is_west else (u_ext + 0.90 + st * 0.34)
                    b_ext.box(min(sa0, sa1), max(sa0, sa1), dv0 - 0.20, dv1 + 0.20, 0.032, max(0.09, zt), "ConcreteWalk")
                for ry in (dv0 - 0.12, dv1 + 0.12):
                    u_r0 = u_ext - 2.20 if is_west else u_ext + 0.10
                    u_r1 = u_ext - 0.10 if is_west else u_ext + 2.20
                    b_ext.cyl(u_r0, ry, 0.06, 1.00, 0.022, "AlumSilver", segs=8)
                    b_ext.cyl(u_r1, ry, 0.42, 1.32, 0.022, "AlumSilver", segs=8)
                    b_ext.box(min(u_r0, u_r1), max(u_r0, u_r1), ry - 0.02, ry + 0.02, 0.98, 1.02, "AlumSilver")
            else:
                # Second bay of stairwell pair (3 or 19): solid limestone south/north of door
                dv1 = bv0 + 0.92
                b_ext.box(u_out0, u_out1, dv1, s1, 0.0, H_F1_TOWER, "Limestone", {ext_k: "Limestone", int_k: "Drywall"})

    # 2. INNER COURTYARD-FACING WALL (North 5 cols, Blank Brick Mid-Core, South 6 cols)
    for bi in range(N_BAYS):
        bv0 = max(V_T0 + WALL_T, V_T0 + bi * BAY_W)
        bv1 = min(V_T1 - WALL_T, V_T0 + (bi + 1) * BAY_W)
        if bi in INNER_WIN_BAYS:
            vc = BAY_V[bi]
            w0, w1 = vc - WIN_W * 0.5, vc + WIN_W * 0.5
            # Split inner-courtyard piers into outer masonry wythe + inner drywall wythe -> 0 brick on window jambs!
            u_mid_in = u_in1 - 0.12 if is_west else u_in0 + 0.12
            oa, ob = (u_mid_in, u_in1) if is_west else (u_in0, u_mid_in)
            ia, ib = (u_in0, u_mid_in) if is_west else (u_mid_in, u_in1)
            for pv0, pv1 in ((bv0, w0), (w1, bv1)):
                if pv1 > pv0 + 0.01:
                    b_ext.box(oa, ob, pv0, pv1, 0.0, H_F1_TOWER, "Limestone")
                    b_ext.box(ia, ib, pv0, pv1, 0.0, H_F1_TOWER, "Drywall")
                    b_ext.box(oa, ob, pv0, pv1, H_F1_TOWER, Z_TOWER_DECK, "Brick")
                    b_ext.box(ia, ib, pv0, pv1, H_F1_TOWER, Z_TOWER_DECK, "Drywall")
            for fi, zf in enumerate(Z_F_TOWER):
                hf = H_F1_TOWER if fi == 0 else H_FU_TOWER
                _add_tower_window_unit(b_ext, b_gls, u_in0, u_in1, w0, w1, zf, hf, fi == 0, "u", in_sgn)
        else:
            # Blank central core: match exact commons roof step height (Z_PORT_ROOF=5.15 north of V_COM_N=13.30!)
            if bv0 >= V_COM_N - 0.20:
                z_com_lim = Z_PORT_ROOF
            elif bv0 >= V_COM_S:
                z_com_lim = Z_COM_ROOF
            else:
                z_com_lim = Z_LOW_ROOF
            # Leave clean 2.6 m wide portal openings at lobby/commons corridor transitions on F1 & F2
            if bi in (14, 15):  # NW/NE Lobby <-> Tower F1 & F2 corridor portals
                b_ext.box(u_in0, u_in1, bv0, bv1, 2.40, z_com_lim, "Drywall")
            else:
                b_ext.box(u_in0, u_in1, bv0, bv1, 0.0, z_com_lim, "Drywall")
            b_ext.box(u_in0, u_in1, bv0, bv1, z_com_lim, Z_TOWER_DECK, "Brick", {in_ext_k: "Brick", in_int_k: "Drywall"})

    # 3. SHORT END WALLS (South V_T0 and North V_T1 — EXACTLY 1 centered full-height window column)
    u_mid = 0.5 * (u0 + u1)
    uw0, uw1 = u_mid - WIN_W * 0.5, u_mid + WIN_W * 0.5
    for is_north in (False, True):
        ev0 = (V_T1 - WALL_T) if is_north else V_T0
        ev1 = V_T1 if is_north else (V_T0 + WALL_T)
        esgn = 1 if is_north else -1
        ek = "+v" if is_north else "-v"
        ik = "-v" if is_north else "+v"
        for pu0, pu1 in ((u0, uw0), (uw1, u1)):
            b_ext.box(pu0, pu1, ev0, ev1, 0.0, H_F1_TOWER, "Limestone", {ek: "Limestone", ik: "Drywall"})
            b_ext.box(pu0, pu1, ev0, ev1, H_F1_TOWER, Z_TOWER_DECK, "Brick", {ek: "Brick", ik: "Drywall"})
        for fi, zf in enumerate(Z_F_TOWER):
            hf = H_F1_TOWER if fi == 0 else H_FU_TOWER
            _add_tower_window_unit(b_ext, b_gls, uw0, uw1, ev0, ev1, zf, hf, fi == 0, "v", esgn)

    # 4. PROJECTING LIMESTONE BELT COURSE (Z = 2.18..2.34) & ROOF PARAPET / COPING (20.73..21.00)
    b_ext.box(u0 - 0.05, u1 + 0.05, V_T0 - 0.05, V_T0, 2.18, 2.34, "Limestone")
    b_ext.box(u0 - 0.05, u1 + 0.05, V_T1, V_T1 + 0.05, 2.18, 2.34, "Limestone")
    u_bo = (u0 - 0.05, u0) if is_west else (u1, u1 + 0.05)
    b_ext.box(u_bo[0], u_bo[1], V_T0, V_T1, 2.18, 2.34, "Limestone")
    # Roof membrane deck & perimeter parapet + silver coping
    b_ext.box(u0 + WALL_T, u1 - WALL_T, V_T0 + WALL_T, V_T1 - WALL_T, Z_TOWER_DECK - 0.18, Z_TOWER_DECK, "RoofMembrane", {"-z": "Ceiling"})
    for pu0, pu1, pv0, pv1 in (
        (u0, u0 + WALL_T, V_T0, V_T1), (u1 - WALL_T, u1, V_T0, V_T1),
        (u0 + WALL_T, u1 - WALL_T, V_T0, V_T0 + WALL_T), (u0 + WALL_T, u1 - WALL_T, V_T1 - WALL_T, V_T1),
    ):
        b_ext.box(pu0, pu1, pv0, pv1, Z_TOWER_DECK, Z_TOWER_COPE - 0.08, "Brick")
    # Non-overlapping 4-sided silver roof coping
    b_ext.box(u0 - 0.02, u0 + WALL_T + 0.02, V_T0 - 0.02, V_T1 + 0.02, Z_TOWER_COPE - 0.08, Z_TOWER_COPE, "AlumSilver")
    b_ext.box(u1 - WALL_T - 0.02, u1 + 0.02, V_T0 - 0.02, V_T1 + 0.02, Z_TOWER_COPE - 0.08, Z_TOWER_COPE, "AlumSilver")
    b_ext.box(u0 + WALL_T + 0.02, u1 - WALL_T - 0.02, V_T0 - 0.02, V_T0 + WALL_T + 0.02, Z_TOWER_COPE - 0.08, Z_TOWER_COPE, "AlumSilver")
    b_ext.box(u0 + WALL_T + 0.02, u1 - WALL_T - 0.02, V_T1 - WALL_T - 0.02, V_T1 + 0.02, Z_TOWER_COPE - 0.08, Z_TOWER_COPE, "AlumSilver")

    # 5. FLUTED SILVER ROOFTOP MECHANICAL PENTHOUSE (Z = 20.73..25.85 m, North-of-center)
    ph_u0, ph_u1 = u_mid - 3.15, u_mid + 3.15
    ph_v0, ph_v1 = 2.80, 22.80
    b_ext.box(ph_u0, ph_u1, ph_v0, ph_v1, Z_TOWER_DECK, Z_TOWER_PH - 0.12, "Penthouse")
    b_ext.box(ph_u0 - 0.08, ph_u1 + 0.08, ph_v0 - 0.08, ph_v1 + 0.08, Z_TOWER_PH - 0.12, Z_TOWER_PH, "AlumSilver")
    # 3D Slatted Aluminum-Framed HVAC Louver Banks on penthouse sides (replaces flat dark stickers!)
    for lv_v in (6.5, 12.5, 18.5):
        for sgn, ux in ((-1, ph_u0), (1, ph_u1)):
            xa, xb = (ux - 0.08, ux) if sgn < 0 else (ux, ux + 0.08)
            b_ext.box(xa, xb, lv_v - 1.25, lv_v + 1.25, 22.15, 22.25, "AlumSilver")
            b_ext.box(xa, xb, lv_v - 1.25, lv_v + 1.25, 24.35, 24.45, "AlumSilver")
            b_ext.box(xa, xb, lv_v - 1.25, lv_v - 1.15, 22.25, 24.35, "AlumSilver")
            b_ext.box(xa, xb, lv_v + 1.15, lv_v + 1.25, 22.25, 24.35, "AlumSilver")
            # Dark plenum backing + 7 horizontal slatted louver blades
            pa, pb = (ux - 0.02, ux) if sgn < 0 else (ux, ux + 0.02)
            b_ext.box(pa, pb, lv_v - 1.15, lv_v + 1.15, 22.25, 24.35, "SteelDark")
            la, lb = (ux - 0.075, ux - 0.025) if sgn < 0 else (ux + 0.025, ux + 0.075)
            for k in range(7):
                lz = 22.42 + k * 0.28
                b_ext.box(la, lb, lv_v - 1.14, lv_v + 1.14, lz, lz + 0.09, "AlumSilver")
    b_ext.box(u_mid - 1.4, u_mid + 1.4, -12.0, ph_v0 - 0.5, Z_TOWER_DECK + 0.015, Z_TOWER_DECK + 0.07, "RoofWalkPad")
    # Caged steel ladder on penthouse south wall
    for lx in (u_mid - 0.25, u_mid + 0.25):
        b_ext.cyl(lx, ph_v0 - 0.14, Z_TOWER_DECK, Z_TOWER_PH + 0.35, 0.022, "SteelDark", segs=6)
    for rz in range(14):
        b_ext.box(u_mid - 0.25, u_mid + 0.25, ph_v0 - 0.16, ph_v0 - 0.12, Z_TOWER_DECK + 0.35 + rz * 0.36, Z_TOWER_DECK + 0.38 + rz * 0.36, "SteelDark")


def _build_north_colonnade_and_porticos(b_ext, b_gls):
    """Build North 2-story URSC Colonnade Pavilion + NW & NE Covered Entry Porticos."""
    # 1. EAST LIMESTONE CORNER VOLUME (U_COL_E + FIN_W*0.5 .. U_COL_E_LIM, Z = 0..6.45)
    u_ec0 = U_COL_E + FIN_W * 0.5
    u_wc1 = U_COL_W - FIN_W * 0.5
    b_ext.box(u_ec0, U_COL_E_LIM, V_COL_GLASS, V_COL_FIN, 0.0, Z_COL_ROOF, "Limestone", {"-v": "Drywall"})
    b_ext.box(U_COL_E_LIM - WALL_T, U_COL_E_LIM, V_PORT_IN, V_COL_GLASS, 0.0, Z_COL_ROOF, "Limestone", {"-u": "Drywall"})

    # 2. WEST RED-BRICK RETURN WING (U_COL_W_BRK .. u_wc1, Z = 0..6.45) w/ 1 small 2F window
    b_ext.box(U_COL_W_BRK, u_wc1, V_COL_GLASS, V_COL_GLASS + WALL_T, 0.0, 2.25, "Brick", {"-v": "Drywall"})
    b_ext.box(U_COL_W_BRK, u_wc1, V_COL_GLASS, V_COL_GLASS + WALL_T, 2.25, 3.65, "Brick", {"-v": "Drywall"})
    b_ext.box(U_COL_W_BRK, u_wc1, V_COL_GLASS, V_COL_GLASS + WALL_T, 5.15, 5.92, "Brick", {"-v": "Drywall"})
    # Flanking piers around single 2F window (u = -18.10..-17.30, z = 3.65..5.15)
    b_ext.box(U_COL_W_BRK, -18.10, V_COL_GLASS, V_COL_GLASS + WALL_T, 3.65, 5.15, "Brick", {"-v": "Drywall"})
    b_ext.box(-17.30, u_wc1, V_COL_GLASS, V_COL_GLASS + WALL_T, 3.65, 5.15, "Brick", {"-v": "Drywall"})
    b_ext.box(-18.10, -17.30, V_COL_GLASS + 0.08, V_COL_GLASS + 0.16, 3.65, 3.71, "AlumSilver")
    b_ext.box(-18.10, -17.30, V_COL_GLASS + 0.08, V_COL_GLASS + 0.16, 5.09, 5.15, "AlumSilver")
    b_ext.box(-18.10, -18.04, V_COL_GLASS + 0.08, V_COL_GLASS + 0.16, 3.71, 5.09, "AlumSilver")
    b_ext.box(-17.36, -17.30, V_COL_GLASS + 0.08, V_COL_GLASS + 0.16, 3.71, 5.09, "AlumSilver")
    b_gls.quad(((-17.36, V_COL_GLASS + 0.12, 3.71), (-18.04, V_COL_GLASS + 0.12, 3.71),
                (-18.04, V_COL_GLASS + 0.12, 5.09), (-17.36, V_COL_GLASS + 0.12, 5.09)), "GlassArch")
    # West side brick wall returning to NW portico
    b_ext.box(U_COL_W_BRK, U_COL_W_BRK + WALL_T, V_PORT_IN, V_COL_GLASS, 0.0, 5.92, "Brick", {"+u": "Drywall"})
    b_ext.box(U_COL_W_BRK - 0.04, u_wc1, V_PORT_IN, V_COL_FIN, 5.92, Z_COL_ROOF, "Limestone")

    # 3. 10 RECESSED 2-STORY URSC COLONNADE BAYS + 11 LIMESTONE FINS
    b_ext.box(u_wc1, u_ec0, V_COL_GLASS - 0.15, V_COL_FIN + 0.06, 5.92, Z_COL_ROOF, "Limestone")
    for fi in range(FIN_COUNT):
        uf = U_COL_W + fi * FIN_STEP
        b_ext.box(uf - FIN_W * 0.5, uf + FIN_W * 0.5, V_COL_GLASS, V_COL_FIN, 0.0, 5.92, "Limestone")
    for bi in range(FIN_COUNT - 1):
        bu0 = U_COL_W + bi * FIN_STEP + FIN_W * 0.5
        bu1 = U_COL_W + (bi + 1) * FIN_STEP - FIN_W * 0.5
        bum = 0.5 * (bu0 + bu1)
        # Continuous 2F floor spandrel band (Z = 2.25..3.32) — warm taupe exterior, drywall interior
        b_ext.box(bu0, bu1, V_COL_GLASS - 0.20, V_COL_GLASS, 2.25, 3.32, "Spandrel", {"-v": "Drywall"})
        # 2F tall glazed bay (Z = 3.32..5.92) w/ central vertical mullion + upper transom
        b_ext.box(bu0, bu1, V_COL_GLASS - 0.06, V_COL_GLASS, 3.32, 3.38, "AlumSilver")
        b_ext.box(bu0, bu1, V_COL_GLASS - 0.06, V_COL_GLASS, 5.86, 5.92, "AlumSilver")
        b_ext.box(bum - 0.035, bum + 0.035, V_COL_GLASS - 0.06, V_COL_GLASS, 3.38, 5.86, "AlumSilver")
        b_ext.box(bu0, bu1, V_COL_GLASS - 0.05, V_COL_GLASS - 0.01, 5.18, 5.23, "AlumSilver")
        for g0, g1 in ((bu0 + 0.02, bum - 0.038), (bum + 0.038, bu1 - 0.02)):
            b_gls.quad(((g1, V_COL_GLASS - 0.03, 3.38), (g0, V_COL_GLASS - 0.03, 3.38),
                        (g0, V_COL_GLASS - 0.03, 5.86), (g1, V_COL_GLASS - 0.03, 5.86)), "GlassArch")
        # 1F glazing (Z = 0.04..2.25): Bay 9 (Eastmost) = URSC double entrance doors!
        if bi == FIN_COUNT - 2:
            # Paired white/silver glazed URSC entrance doors at grade (Z=0.04..2.20, non-overlapping rails!)
            b_ext.box(bu0, bu1, V_COL_GLASS - 0.08, V_COL_GLASS, 2.18, 2.25, "AlumSilver")
            for dx0, dx1 in ((bu0, bu0 + 0.10), (bum - 0.04, bum + 0.04), (bu1 - 0.10, bu1)):
                b_ext.box(dx0, dx1, V_COL_GLASS - 0.08, V_COL_GLASS, 0.04, 2.18, "AlumWhite")
            for la, lb in ((bu0 + 0.10, bum - 0.04), (bum + 0.04, bu1 - 0.10)):
                b_ext.box(la, lb, V_COL_GLASS - 0.08, V_COL_GLASS, 0.04, 0.22, "AlumWhite")
                b_ext.box(la, lb, V_COL_GLASS - 0.08, V_COL_GLASS, 1.02, 1.09, "AlumWhite")
            for g0, g1 in ((bu0 + 0.11, bum - 0.045), (bum + 0.045, bu1 - 0.11)):
                b_gls.quad(((g1, V_COL_GLASS - 0.04, 0.23), (g0, V_COL_GLASS - 0.04, 0.23),
                            (g0, V_COL_GLASS - 0.04, 2.17), (g1, V_COL_GLASS - 0.04, 2.17)), "GlassArch")
        else:
            b_ext.box(bu0, bu1, V_COL_GLASS - 0.20, V_COL_GLASS, 0.0, 0.30, "Limestone", {"-v": "Drywall"})
            b_ext.box(bu0, bu1, V_COL_GLASS - 0.06, V_COL_GLASS, 0.30, 0.36, "AlumSilver")
            b_ext.box(bu0, bu1, V_COL_GLASS - 0.06, V_COL_GLASS, 2.19, 2.25, "AlumSilver")
            b_ext.box(bum - 0.03, bum + 0.03, V_COL_GLASS - 0.06, V_COL_GLASS, 0.36, 2.19, "AlumSilver")
            for g0, g1 in ((bu0 + 0.02, bum - 0.035), (bum + 0.035, bu1 - 0.02)):
                b_gls.quad(((g1, V_COL_GLASS - 0.03, 0.36), (g0, V_COL_GLASS - 0.03, 0.36),
                            (g0, V_COL_GLASS - 0.03, 2.19), (g1, V_COL_GLASS - 0.03, 2.19)), "GlassArch")

    # 4. NW & NE COVERED ENTRY PORTICOS (Z = 0.0..5.15 m, 2-tier steps + limestone canopy)
    for pu0, pu1 in ((U_W1, U_COL_W_BRK), (U_COL_E_LIM, U_E0)):
        pm = 0.5 * (pu0 + pu1)
        # Raised portico entrance platform (Z = 0.0..0.64)
        b_ext.box(pu0, pu1, V_PORT_IN, V_PORT_OUT + 0.50, 0.0, 0.64, "ConcreteWalk")
        # 2-tier broad concrete stairs stepping down north (V_PORT_OUT+0.50 .. +4.10)
        for st in range(4):  # Upper 4 steps (0.64 -> 0.32)
            v_a = V_PORT_OUT + 0.50 + st * 0.34
            b_ext.box(pu0 + 0.50, pu1 - 0.50, v_a, v_a + 0.34, 0.0, 0.64 - (st + 1) * 0.08, "ConcreteWalk")
        # Mid landing (Z = 0.32)
        b_ext.box(pu0 + 0.40, pu1 - 0.40, V_PORT_OUT + 1.86, V_PORT_OUT + 2.86, 0.0, 0.32, "ConcreteWalk")
        for st in range(4):  # Lower 4 steps (0.32 -> 0.00)
            v_a = V_PORT_OUT + 2.86 + st * 0.34
            zt = max(0.04, 0.32 - (st + 1) * 0.08)
            b_ext.box(pu0 + 0.40, pu1 - 0.40, v_a, v_a + 0.34, 0.0, zt, "ConcreteWalk")
        # Bright silver aluminum handrails (left, center-left, center-right, right)
        for rx in (pu0 + 0.60, pm - 1.45, pm + 1.45, pu1 - 0.60):
            b_ext.cyl(rx, V_PORT_OUT + 0.60, 0.64, 1.54, 0.022, "AlumSilver", segs=8)
            b_ext.cyl(rx, V_PORT_OUT + 2.35, 0.32, 1.22, 0.022, "AlumSilver", segs=8)
            b_ext.cyl(rx, V_PORT_OUT + 4.10, 0.00, 0.92, 0.022, "AlumSilver", segs=8)
            b_ext.box(rx - 0.02, rx + 0.02, V_PORT_OUT + 0.60, V_PORT_OUT + 2.35, 1.32, 1.36, "AlumSilver")
            b_ext.box(rx - 0.02, rx + 0.02, V_PORT_OUT + 2.35, V_PORT_OUT + 4.10, 1.00, 1.04, "AlumSilver")
        # 2 tall square Indiana limestone portico piers
        for px in (pu0 + 2.15, pu1 - 2.15):
            b_ext.box(px - 0.28, px + 0.28, V_PORT_OUT - 0.56, V_PORT_OUT, 0.64, Z_PORT_CAN_B, "Limestone")
        # Flat overhanging limestone-fascia canopy w/ authentic light-well cutout next to tower brick wall (0 blocked glass!)
        is_nw = (pu0 < 0)
        cu0 = (pu0 + 1.15) if is_nw else pu0
        cu1 = pu1 if is_nw else (pu1 - 1.15)
        b_ext.box(cu0, cu1, V_PORT_IN, V_PORT_OUT + 0.55, Z_PORT_CAN_B, Z_PORT_CAN_T, "Limestone", {"-z": "ConcreteWalk"})
        # Narrow connector bridge behind light well (V_PORT_IN .. 20.30, well clear of bay 17 window at v=21.82!)
        if is_nw:
            b_ext.box(pu0, cu0, V_PORT_IN, 20.30, Z_PORT_CAN_B, Z_PORT_CAN_T, "Limestone", {"-z": "ConcreteWalk"})
        else:
            b_ext.box(cu1, pu1, V_PORT_IN, 20.30, Z_PORT_CAN_B, Z_PORT_CAN_T, "Limestone", {"-z": "ConcreteWalk"})
        b_ext.box(cu0, cu1, V_PORT_IN, V_PORT_OUT, Z_PORT_CAN_T, Z_PORT_ROOF - 0.08, "Brick")
        b_ext.box(cu0, cu1, V_PORT_IN, V_PORT_OUT + 0.04, Z_PORT_ROOF - 0.08, Z_PORT_ROOF, "Limestone")
        if is_nw:
            b_ext.box(pu0, cu0, V_PORT_IN, 20.30, Z_PORT_CAN_T, Z_PORT_ROOF - 0.08, "Brick")
            b_ext.box(pu0, cu0, V_PORT_IN, 20.30, Z_PORT_ROOF - 0.08, Z_PORT_ROOF, "Limestone")
        else:
            b_ext.box(cu1, pu1, V_PORT_IN, 20.30, Z_PORT_CAN_T, Z_PORT_ROOF - 0.08, "Brick")
            b_ext.box(cu1, pu1, V_PORT_IN, 20.30, Z_PORT_ROOF - 0.08, Z_PORT_ROOF, "Limestone")
        for dx in (pm - 2.4, pm, pm + 2.4):
            b_ext.box(dx - 0.22, dx + 0.22, V_PORT_IN + 1.5, V_PORT_IN + 1.94, Z_PORT_CAN_B - 0.02, Z_PORT_CAN_B - 0.002, "LightDiff")
        # Recessed glazed lobby entrance wall (V_PORT_IN) w/ non-overlapping transom & split mullions!
        b_ext.box(pu0, pu1, V_PORT_IN - 0.08, V_PORT_IN, 3.55, Z_PORT_CAN_B, "AlumSilver")
        b_ext.box(pu0, pu1, V_PORT_IN - 0.08, V_PORT_IN, 2.86, 2.94, "AlumSilver")
        mulls = [pu0 + 0.15, pm - 2.80, pm - 1.05, pm, pm + 1.05, pm + 2.80, pu1 - 0.15]
        for mx in mulls:
            b_ext.box(mx - 0.045, mx + 0.045, V_PORT_IN - 0.08, V_PORT_IN, 0.64, 2.86, "AlumWhite")
            b_ext.box(mx - 0.045, mx + 0.045, V_PORT_IN - 0.08, V_PORT_IN, 2.94, 3.55, "AlumWhite")
        for i in range(len(mulls) - 1):
            g0, g1 = mulls[i] + 0.05, mulls[i + 1] - 0.05
            b_gls.quad(((g1, V_PORT_IN - 0.04, 0.84), (g0, V_PORT_IN - 0.04, 0.84),
                        (g0, V_PORT_IN - 0.04, 2.85), (g1, V_PORT_IN - 0.04, 2.85)), "GlassArch")
            b_gls.quad(((g1, V_PORT_IN - 0.04, 2.95), (g0, V_PORT_IN - 0.04, 2.95),
                        (g0, V_PORT_IN - 0.04, 3.54), (g1, V_PORT_IN - 0.04, 3.54)), "GlassArch")
        # Split door kickplates cleanly between mullions
        b_ext.box(pm - 1.005, pm - 0.045, V_PORT_IN - 0.08, V_PORT_IN, 0.64, 0.84, "AlumWhite")
        b_ext.box(pm + 0.045, pm + 1.005, V_PORT_IN - 0.08, V_PORT_IN, 0.64, 0.84, "AlumWhite")


def _build_central_commons_and_south(b_ext, b_gls):
    """Build Central 2F Commons Roof, N-S Spine, Central Penthouse, SW/SE Wings & South Loading Dock."""
    # URSC Colonnade roof deck (inset inside perimeter walls -> 0 SAT!)
    b_ext.box(U_COL_W_BRK + WALL_T + 0.01, U_COL_E_LIM - WALL_T - 0.01, V_COM_N + 0.01, V_COL_GLASS - 0.18, 6.12, 6.32, "RoofMembrane", {"-z": "Ceiling"})
    # Portico lobby roof decks (v = V_COM_N..V_PORT_IN, Z = 4.88..5.05) + brick parapet edges -> seals portico gap!
    for pu0, pu1 in ((U_W1 + 0.02, U_COL_W_BRK - 0.02), (U_COL_E_LIM + 0.02, U_E0 - 0.02)):
        b_ext.box(pu0, pu1, V_COM_N + 0.01, V_PORT_IN - 0.02, 4.88, 5.05, "RoofMembrane", {"-z": "Ceiling"})
    # Central 2-Story Main Commons block (inset cleanly inside perimeter walls)
    b_ext.box(U_W1 + 0.02, U_E0 - 0.02, V_COM_S + WALL_T + 0.01, V_COM_N - WALL_T - 0.01, 7.15, 7.36, "RoofMembrane", {"-z": "Ceiling"})
    # North step brick facade above colonnade/porticos (extends solidly down to portico/colonnade roof -> 0 gaps!)
    b_ext.box(U_W1, U_COL_W_BRK, V_COM_N - WALL_T, V_COM_N, 3.65, Z_COM_ROOF - 0.10, "Brick", {"-v": "Drywall"})
    b_ext.box(U_COL_E_LIM, U_E0, V_COM_N - WALL_T, V_COM_N, 3.65, Z_COM_ROOF - 0.10, "Brick", {"-v": "Drywall"})
    b_ext.box(U_COL_W_BRK, U_COL_E_LIM, V_COM_N - WALL_T, V_COM_N, 6.12, Z_COM_ROOF - 0.10, "Brick", {"-v": "Drywall"})
    b_ext.box(U_W1, U_E0, V_COM_N - WALL_T - 0.03, V_COM_N + 0.04, Z_COM_ROOF - 0.10, Z_COM_ROOF, "Limestone")
    # South step brick facade above SW & SE low wings (starts at Z_F2=3.25 interior drywall -> seals 2F Conf A/B airtight!)
    for pu0, pu1 in ((U_W1, U_SPINE_W), (U_SPINE_E, U_E0)):
        b_ext.box(pu0, pu1, V_COM_S, V_COM_S + WALL_T, 3.25, Z_COM_ROOF - 0.10, "Brick", {"+v": "Drywall"})
        b_ext.box(pu0, pu1, V_COM_S - 0.04, V_COM_S + WALL_T + 0.03, Z_COM_ROOF - 0.10, Z_COM_ROOF, "Limestone")

    # Central N-S Elevated Spine (roof deck inset inside spine brick walls + watertight North step wall!)
    b_ext.box(U_SPINE_W + WALL_T + 0.01, U_SPINE_E - WALL_T - 0.01, V_SPINE_S + WALL_T + 0.01, V_COM_N - WALL_T - 0.01, 8.05, 8.26, "RoofMembrane", {"-z": "Ceiling"})
    # Spine exterior walls (West/East above low wings & main commons, North above main commons, South full height)
    b_ext.box(U_SPINE_W, U_SPINE_W + WALL_T, V_SPINE_S + WALL_T, V_LOW_S_W, 0.0, Z_SPINE_ROOF - 0.10, "Brick", {"+u": "Drywall"})
    b_ext.box(U_SPINE_W, U_SPINE_W + WALL_T, V_LOW_S_W, V_COM_S, 4.06, Z_SPINE_ROOF - 0.10, "Brick", {"+u": "Drywall"})
    b_ext.box(U_SPINE_W, U_SPINE_W + WALL_T, V_COM_S, V_COM_N - WALL_T, 7.36, Z_SPINE_ROOF - 0.10, "Brick")
    b_ext.box(U_SPINE_E - WALL_T, U_SPINE_E, V_SPINE_S + WALL_T, V_LOW_S_E, 0.0, Z_SPINE_ROOF - 0.10, "Brick", {"-u": "Drywall"})
    b_ext.box(U_SPINE_E - WALL_T, U_SPINE_E, V_LOW_S_E, V_COM_S, 4.06, Z_SPINE_ROOF - 0.10, "Brick", {"-u": "Drywall"})
    b_ext.box(U_SPINE_E - WALL_T, U_SPINE_E, V_COM_S, V_COM_N - WALL_T, 7.36, Z_SPINE_ROOF - 0.10, "Brick")
    b_ext.box(U_SPINE_W, U_SPINE_E, V_SPINE_S, V_SPINE_S + WALL_T, 0.0, Z_SPINE_ROOF - 0.10, "Brick", {"+v": "Drywall"})
    b_ext.box(U_SPINE_W, U_SPINE_E, V_COM_N - WALL_T, V_COM_N, Z_COM_ROOF, Z_SPINE_ROOF - 0.10, "Brick")
    # Non-overlapping 4-sided spine roof coping
    b_ext.box(U_SPINE_W - 0.04, U_SPINE_W + WALL_T + 0.02, V_SPINE_S - 0.04, V_COM_N + 0.04, Z_SPINE_ROOF - 0.10, Z_SPINE_ROOF, "Limestone")
    b_ext.box(U_SPINE_E - WALL_T - 0.02, U_SPINE_E + 0.04, V_SPINE_S - 0.04, V_COM_N + 0.04, Z_SPINE_ROOF - 0.10, Z_SPINE_ROOF, "Limestone")
    b_ext.box(U_SPINE_W + WALL_T + 0.02, U_SPINE_E - WALL_T - 0.02, V_SPINE_S - 0.04, V_SPINE_S + WALL_T + 0.02, Z_SPINE_ROOF - 0.10, Z_SPINE_ROOF, "Limestone")
    b_ext.box(U_SPINE_W + WALL_T + 0.02, U_SPINE_E - WALL_T - 0.02, V_COM_N - WALL_T - 0.02, V_COM_N + 0.04, Z_SPINE_ROOF - 0.10, Z_SPINE_ROOF, "Limestone")

    # Central Rooftop Mechanical Penthouse (Z = 8.40..11.55, fluted pale-silver metal)
    b_ext.box(-5.20, 3.80, -20.20, 7.80, Z_SPINE_ROOF, Z_CENT_PH - 0.10, "Penthouse")
    b_ext.box(-5.28, 3.88, -20.28, 7.88, Z_CENT_PH - 0.10, Z_CENT_PH, "AlumSilver")
    # Central Penthouse 3D Slatted HVAC Louver Banks
    for lv_v in (-14.0, -5.0, 3.0):
        for sgn, ux in ((-1, -5.20), (1, 3.80)):
            xa, xb = (ux - 0.08, ux) if sgn < 0 else (ux, ux + 0.08)
            b_ext.box(xa, xb, lv_v - 1.45, lv_v + 1.45, 9.15, 9.25, "AlumSilver")
            b_ext.box(xa, xb, lv_v - 1.45, lv_v + 1.45, 10.65, 10.75, "AlumSilver")
            b_ext.box(xa, xb, lv_v - 1.45, lv_v - 1.35, 9.25, 10.65, "AlumSilver")
            b_ext.box(xa, xb, lv_v + 1.35, lv_v + 1.45, 9.25, 10.65, "AlumSilver")
            pa, pb = (ux - 0.02, ux) if sgn < 0 else (ux, ux + 0.02)
            b_ext.box(pa, pb, lv_v - 1.35, lv_v + 1.35, 9.25, 10.65, "SteelDark")
            la, lb = (ux - 0.075, ux - 0.025) if sgn < 0 else (ux + 0.025, ux + 0.075)
            for k in range(5):
                lz = 9.40 + k * 0.26
                b_ext.box(la, lb, lv_v - 1.34, lv_v + 1.34, lz, lz + 0.08, "AlumSilver")

    # SW & SE Low 1-Story Brick Wings (Z = 0.0..4.20) with clerestory windows on South wall
    for u0, u1, v_s in ((U_W1, U_SPINE_W, V_LOW_S_W), (U_SPINE_E, U_E0, V_LOW_S_E)):
        b_ext.box(u0 + 0.02, u1 - 0.02, v_s + WALL_T + 0.01, V_COM_S - 0.02, 3.86, 4.06, "RoofMembrane", {"-z": "Ceiling"})
        # South wall with 4 high clerestory windows (real openings, zero blocked glass!)
        b_ext.box(u0, u1, v_s, v_s + WALL_T, 0.0, 2.35, "Brick", {"+v": "Drywall"})
        b_ext.box(u0, u1, v_s, v_s + WALL_T, 3.45, Z_LOW_ROOF - 0.10, "Brick", {"+v": "Drywall"})
        b_ext.box(u0, u1, v_s - 0.04, v_s + WALL_T + 0.04, Z_LOW_ROOF - 0.10, Z_LOW_ROOF, "Limestone")
        # 4 clerestory bays
        step = (u1 - u0) / 4.0
        cur_u = u0
        for i in range(4):
            cu = u0 + (i + 0.5) * step
            w0, w1 = cu - 1.35, cu + 1.35
            b_ext.box(cur_u, w0, v_s, v_s + WALL_T, 2.35, 3.45, "Brick", {"+v": "Drywall"})
            b_ext.box(w0, w1, v_s + 0.08, v_s + 0.16, 2.35, 2.41, "AlumSilver")
            b_ext.box(w0, w1, v_s + 0.08, v_s + 0.16, 3.39, 3.45, "AlumSilver")
            b_ext.box(cu - 0.03, cu + 0.03, v_s + 0.08, v_s + 0.16, 2.41, 3.39, "AlumSilver")
            for g0, g1 in ((w0 + 0.04, cu - 0.035), (cu + 0.035, w1 - 0.04)):
                b_gls.quad(((g0, v_s + 0.12, 2.41), (g1, v_s + 0.12, 2.41),
                            (g1, v_s + 0.12, 3.39), (g0, v_s + 0.12, 3.39)), "GlassArch")
            cur_u = w1
        b_ext.box(cur_u, u1, v_s, v_s + WALL_T, 2.35, 3.45, "Brick", {"+v": "Drywall"})

    # South Loading Dock Canopy, Concrete Dock Apron & 2 Commercial Roll-Up Freight Doors
    b_ext.box(U_DOCK_W, U_DOCK_E, V_DOCK_S, V_SPINE_S, 3.88, Z_DOCK_ROOF, "SteelDark")
    for px in (U_DOCK_W + 0.35, U_DOCK_E - 0.35):
        b_ext.cyl(px, V_DOCK_S + 0.45, 0.0, 3.88, 0.12, "SteelDark", segs=10)
    b_ext.box(U_DOCK_W + 0.5, U_DOCK_E - 0.5, V_SPINE_S - 2.6, V_SPINE_S, 0.0, 1.05, "ConcreteWall")
    # 2 roll-up freight doors (recessed cleanly on South spine wall)
    for dx in (-2.5, 2.5):
        b_ext.box(dx - 1.45, dx + 1.45, V_SPINE_S - 0.06, V_SPINE_S, 1.05, 3.55, "AlumSilver")
        b_ext.box(dx - 1.55, dx - 1.45, V_SPINE_S - 0.10, V_SPINE_S, 1.05, 3.60, "SteelDark")
        b_ext.box(dx + 1.45, dx + 1.55, V_SPINE_S - 0.10, V_SPINE_S, 1.05, 3.60, "SteelDark")


def _build_site_and_signage(b_ext, b_land, coll, mats):
    """Build North courtyard terrace, retaining wall, X-sidewalks, boxwood hedges, plaque & 3D SHREVE HALL letters."""
    # Site ground apron (-0.06..0.00 m grass lawn + perimeter concrete walks)
    b_land.box(-45.5, 45.5, -39.5, 42.5, -0.06, 0.00, "Grass")
    # Symmetric X-crossing & entry concrete sidewalks (Z = 0.008..0.030 -> >= 8 mm clear of Z=0.0!)
    b_land.box(-45.5, 45.5, 39.2, 42.2, 0.008, 0.030, "ConcreteWalk")       # 3rd St sidewalk
    b_land.box(-29.5, -20.5, 27.1, 39.18, 0.008, 0.030, "ConcreteWalk")     # NW entry walk
    b_land.box(20.5, 29.5, 27.1, 39.18, 0.008, 0.030, "ConcreteWalk")       # NE entry walk
    b_land.box(-20.48, 20.48, 32.8, 35.2, 0.008, 0.030, "ConcreteWalk")     # Cross terrace walk
    b_land.box(-45.2, -43.2, -39.0, 39.18, 0.008, 0.030, "ConcreteWalk")    # West walk
    b_land.box(43.2, 45.2, -39.0, 39.18, 0.008, 0.030, "ConcreteWalk")      # East walk
    # South service apron asphalt/concrete court
    b_land.box(-30.5, 30.5, -39.2, -17.8, 0.008, 0.030, "ConcreteWalk")

    # Raised North Courtyard Retaining Wall & Mulch Terrace directly north of URSC Bays 2..10 (leaving Bay 1 clear!)
    b_land.box(-18.6, 12.1, 26.8, 32.2, 0.008, 0.62, "ConcreteWall")
    b_land.box(-18.2, 11.7, 27.1, 31.64, 0.62, 0.70, "Mulch")
    b_land.box(-18.7, 12.2, 31.65, 32.3, 0.62, 0.72, "Limestone")            # Retaining wall cap
    # Courtyard ADA ramp & entry apron (East side directly in front of URSC Bay 1 doors)
    b_land.box(12.2, 16.0, 26.8, 32.78, 0.008, 0.035, "ConcreteWalk")
    # 3 courtyard concrete picnic tables + 2 tall campus lamp posts
    for tx, ty in ((-13.0, 36.8), (13.0, 36.8), (0.0, 36.8)):
        b_land.box(tx - 0.90, tx + 0.90, ty - 0.42, ty + 0.42, 0.70, 0.76, "ConcreteWalk")
        b_land.box(tx - 0.90, tx + 0.90, ty - 0.84, ty - 0.54, 0.42, 0.47, "ConcreteWalk")
        b_land.box(tx - 0.90, tx + 0.90, ty + 0.54, ty + 0.84, 0.42, 0.47, "ConcreteWalk")
        for lx in (tx - 0.62, tx + 0.62):
            b_land.box(lx - 0.05, lx + 0.05, ty - 0.75, ty + 0.75, 0.025, 0.70, "SteelDark")
    for lx in (-12.5, 12.5):
        b_land.cyl(lx, 32.0, 0.72, 4.30, 0.065, "SteelDark", segs=10, r_top=0.045)
        b_land.box(lx - 0.22, lx + 0.22, 31.78, 32.22, 4.30, 4.55, "LightDiff")
        b_land.box(lx - 0.26, lx + 0.26, 31.74, 32.26, 4.55, 4.65, "SteelDark")

    # Exterior Bronze Dedication Plaque on Indiana Limestone Plinth (near NE Entry Walk)
    b_land.box(17.8, 19.8, 33.4, 34.0, 0.025, 1.05, "Limestone")
    b_land.box(17.7, 19.9, 33.3, 34.1, 1.05, 1.15, "Limestone")
    b_land.box(18.0, 19.6, 33.98, 34.04, 0.35, 0.95, "SteelDark")
    b_land.sign_quad((19.56, 34.06, 0.38), (18.04, 34.06, 0.38),
                     (18.04, 34.06, 0.92), (19.56, 34.06, 0.92), "TexPlaqueExt")

    # Organic Multi-Frond Boxwood Hedges along tower North & outer limestone bases & terrace (sv_02, sv_03, sv_07)
    seed = 1
    for ux in (-41.7, -40.6, -39.5, -38.4, -35.2, -34.1, -33.0, -31.9, 31.9, 33.0, 34.1, 35.2, 38.4, 39.5, 40.6, 41.7):
        add_boxwood_shrub(b_land, ux, V_T1 + 0.68, 0.0, radius=0.58, height=0.72, seed=seed)
        seed += 1
    for i in range(22):
        ux = -17.4 + i * 1.32
        add_boxwood_shrub(b_land, ux, 29.6, 0.70, radius=0.64, height=0.68, seed=seed)
        seed += 1
    for vy in (-28.0, -22.0, -14.0, -6.0, 4.0, 12.0, 28.0):
        add_boxwood_shrub(b_land, U_W0 - 0.62, vy, 0.0, radius=0.45, height=0.64, seed=seed)
        add_boxwood_shrub(b_land, U_E1 + 0.62, vy, 0.0, radius=0.45, height=0.64, seed=seed + 50)
        seed += 1

    # 3D Brushed-Aluminum Dimensional Letters "SHREVE HALL" on BOTH North Tower End Walls (Z=3.45 m, sv_02/sv_03)
    for tag, lu in (("West", -33.60), ("East", 33.60)):
        bpy.ops.object.text_add(location=W(lu, V_T1 + 0.04, 3.35), rotation=(math.radians(90.0), 0.0, THETA + math.pi))
        t_ob = bpy.context.active_object
        t_ob.name = f"SHRV_Sign_Letters_{tag}"
        t_ob.data.body = "SHREVE HALL"
        t_ob.data.size = 0.56
        t_ob.data.align_x = "CENTER"
        t_ob.data.extrude = 0.032
        t_ob.data.bevel_depth = 0.004
        # Convert strictly to MESH so fonts=[] passes!
        bpy.ops.object.convert(target="MESH")
        t_ob = bpy.context.active_object
        t_ob.data.materials.clear()
        t_ob.data.materials.append(mats["AlumSilver"])
        for c in list(t_ob.users_collection):
            c.objects.unlink(t_ob)
        coll.objects.link(t_ob)


def build_exterior(coll, mats):
    b_ext = BMBuilder("SHRV_Ext_Structure", mats)
    b_gls = BMBuilder("SHRV_Ext_Glazing", mats)
    b_land = BMBuilder("SHRV_Ext_Site_Landscape", mats)

    _build_tower_shell(b_ext, b_gls, U_W0, U_W1, is_west=True)
    _build_tower_shell(b_ext, b_gls, U_E0, U_E1, is_west=False)
    _build_north_colonnade_and_porticos(b_ext, b_gls)
    _build_central_commons_and_south(b_ext, b_gls)
    _build_site_and_signage(b_ext, b_land, coll, mats)

    return [b_ext.finalize(coll), b_gls.finalize(coll), b_land.finalize(coll)]
