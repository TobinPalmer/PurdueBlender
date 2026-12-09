"""Exterior shell, 1966 Mid-Century Modern vertical dark-bronze window ribbons, low-slope L-roof & site for Alpha Sigma Phi."""
import math
from asp_core import (
    GAP, U_W_MIN, U_STEP, U_IN, U_E_MAX, V_SE_OUT, V_SE_IN, V_NW_SW, V_N_MAX,
    Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL, Z_L3_FLR, Z_L3_CEIL, Z_EAVE, Z_RIDGE, Z_CHIM,
    uvz, MeshBuilder, add_wall_u, add_wall_v, add_ribbon_window_u, add_ribbon_window_v, add_shrub, add_campus_tree,
)

T_BRK = 0.180
T_INT = 0.100
T_TOT = T_BRK + GAP + T_INT

# Exact pier-aligned vertical window ribbon centers (0 blocked glazing & 0 sliced windows on L1/L2/L3!)
SE_US = [-18.50, -15.10, -11.70, -8.30, -4.90, -1.50]          # 6 SE hero bays (sv_02, sv_03, sv_04!)
NW_SW_US = [-18.50, -15.10, -11.70, -8.30, -4.90]              # 5 NW courtyard bays of SW wing
NE_VS = [-7.80, -3.80, 0.20, 4.20, 8.20, 12.20, 16.00]         # 7 NE flank bays (sv_05, sv_06!)
NW_CT_VS = [4.20, 8.20, 12.20, 16.00]                          # 4 SW courtyard bays of NW wing
N_END_US = [3.80, 9.40]                                        # 2 NW rear gable bays


def _add_dual_u(mb_b, mb_i, v_ext, inward, u0, u1, z0, z1, mats, ops_brk=None, ops_int=None):
    b0, b1 = (v_ext, v_ext + T_BRK) if inward > 0 else (v_ext - T_BRK, v_ext)
    i0, i1 = (b1 + GAP, b1 + GAP + T_INT) if inward > 0 else (b0 - GAP - T_INT, b0 - GAP)
    add_wall_u(mb_b, b0, b1, u0, u1, z0, z1, mats["brick"], ops_brk, 0.52)
    # 3 clean story drywall bands strictly clear of floors & ceilings!
    oi = ops_int if ops_int is not None else (ops_brk or [])
    for za, zb in [(0.025, Z_L1_CEIL - GAP), (Z_L2_FLR + 0.025, Z_L2_CEIL - GAP), (Z_L3_FLR + 0.025, Z_L3_CEIL - GAP)]:
        sub_ops = [(a, b, oa, ob) for (a, b, oa, ob) in oi if ob > za and oa < zb]
        add_wall_u(mb_i, i0, i1, u0 + T_TOT + GAP, u1 - T_TOT - GAP, za, zb, mats["drywall"], sub_ops, 0.5)


def _add_dual_v(mb_b, mb_i, u_ext, inward, v0, v1, z0, z1, mats, ops_brk=None, ops_int=None):
    b0, b1 = (u_ext, u_ext + T_BRK) if inward > 0 else (u_ext - T_BRK, u_ext)
    i0, i1 = (b1 + GAP, b1 + GAP + T_INT) if inward > 0 else (b0 - GAP - T_INT, b0 - GAP)
    add_wall_v(mb_b, b0, b1, v0, v1, z0, z1, mats["brick"], ops_brk, 0.52)
    oi = ops_int if ops_int is not None else (ops_brk or [])
    for za, zb in [(0.025, Z_L1_CEIL - GAP), (Z_L2_FLR + 0.025, Z_L2_CEIL - GAP), (Z_L3_FLR + 0.025, Z_L3_CEIL - GAP)]:
        sub_ops = [(a, b, oa, ob) for (a, b, oa, ob) in oi if ob > za and oa < zb]
        add_wall_v(mb_i, i0, i1, v0 + GAP, v1 - GAP, za, zb, mats["drywall"], sub_ops, 0.5)


def _add_spandrel_u(mb_t, u0, u1, v_ext, inward, z0, z1, mats):
    vs0, vs1 = (v_ext + 0.045, v_ext + 0.145) if inward > 0 else (v_ext - 0.145, v_ext - 0.045)
    mb_t.add_box(u0 + GAP, u1 - GAP, vs0, vs1, z0 + GAP, z1 - GAP, mats["spandrel"])


def _add_spandrel_v(mb_t, v0, v1, u_ext, inward, z0, z1, mats):
    us0, us1 = (u_ext + 0.045, u_ext + 0.145) if inward > 0 else (u_ext - 0.145, u_ext - 0.045)
    mb_t.add_box(us0, us1, v0 + GAP, v1 - GAP, z0 + GAP, z1 - GAP, mats["spandrel"])


def build_exterior_and_site(coll, root_obj, mats):
    mb_brk   = MeshBuilder("ASP_Ext_BrickShell")
    mb_int_w = MeshBuilder("ASP_Int_PerimeterLiners")
    mb_trim  = MeshBuilder("ASP_Ext_TrimRibbonsEyebrow")
    mb_glass = MeshBuilder("ASP_Ext_ArchGlazing")
    mb_roof  = MeshBuilder("ASP_Ext_GabledRoofChimney")
    mb_site  = MeshBuilder("ASP_Site_PatioSignDrives")
    mb_fol   = MeshBuilder("ASP_Site_Landscaping")

    # =========================================================================
    # 1. EIGHT-SEGMENT ORTHOGONAL 3-STORY EXTERIOR BRICK SHELL (EXACT FID 763!)
    # =========================================================================
    # (a) SE Front Hero Facade facing David Ross Rd (V5..V6, V_SE_IN=-9.990, U=-20.710..+0.724)
    # 6 iconic full-height dark-bronze window-and-spandrel ribbons + recessed main double entry in bay 1!
    se_ops_brk, se_ops_int = [], []
    for idx, wu in enumerate(SE_US):
        u0, u1 = wu - 0.72, wu + 0.72
        if idx == 0:
            # Main covered double entrance doors on L1 + upper ribbon on L2/L3
            se_ops_brk.append((u0, u1, 0.02, 2.55))
            se_ops_int.append((u0, u1, 0.02, 2.55))
        else:
            se_ops_brk.append((u0, u1, 0.75, 2.55))
            se_ops_int.append((u0, u1, 0.75, 2.55))
        se_ops_brk.append((u0, u1, 3.46, 9.25))  # continuous vertical dark-bronze ribbon L2+L3!
        se_ops_int.append((u0, u1, 3.95, 5.55))
        se_ops_int.append((u0, u1, 7.05, 8.65))
    _add_dual_u(mb_brk, mb_int_w, V_SE_IN, +1, U_W_MIN, U_STEP - GAP, 0.0, Z_EAVE, mats, se_ops_brk, se_ops_int)
    for idx, wu in enumerate(SE_US):
        u0, u1 = wu - 0.72, wu + 0.72
        if idx == 0:
            # Recessed dark-bronze glazed double front entrance doors + transom (sv_02!)
            vm0, vm1 = V_SE_IN + 0.03, V_SE_IN + T_TOT - 0.02
            vc = 0.5 * (vm0 + vm1)
            mb_trim.add_box(u0 + GAP, u1 - GAP, vm0, vm1, 2.48, 2.545, mats["bronze"])
            mb_trim.add_box(u0 + GAP, u0 + 0.055, vm0, vm1, 0.024, 2.475, mats["bronze"])
            mb_trim.add_box(u1 - 0.055, u1 - GAP, vm0, vm1, 0.024, 2.475, mats["bronze"])
            mb_trim.add_box(wu - 0.028, wu + 0.028, vm0, vm1, 0.024, 2.08, mats["bronze"])
            mb_trim.add_box(u0 + 0.06, u1 - 0.06, vm0, vm1, 2.085, 2.135, mats["bronze"])
            mb_trim.add_box(u0 + 0.06, wu - 0.032, vm0, vm1, 0.024, 0.28, mats["bronze"])
            mb_trim.add_box(wu + 0.032, u1 - 0.06, vm0, vm1, 0.024, 0.28, mats["bronze"])
            for du0, du1 in [(u0 + 0.06, wu - 0.032), (wu + 0.032, u1 - 0.06)]:
                mb_glass.add_quad_uv((du0, vc, 0.285), (du1, vc, 0.285), (du1, vc, 2.08), (du0, vc, 2.08), mats["glass"])
            mb_glass.add_quad_uv((u0 + 0.06, vc, 2.14), (u1 - 0.06, vc, 2.14), (u1 - 0.06, vc, 2.475), (u0 + 0.06, vc, 2.475), mats["glass"])
            for hx in (wu - 0.11, wu + 0.11):
                mb_trim.add_box(hx - 0.015, hx + 0.015, V_SE_IN - 0.02, V_SE_IN + 0.025, 0.96, 1.24, mats["brass"])
        else:
            add_ribbon_window_u(mb_trim, mb_glass, u0, u1, V_SE_IN, V_SE_IN + T_TOT, 0.75, 2.55, True, mats)
        # Upper vertical dark-bronze window ribbons (L2 + L3) w/ dark charcoal spandrels & authentic AC units!
        _add_spandrel_u(mb_trim, u0, u1, V_SE_IN, +1, 3.46, 3.945, mats)
        add_ribbon_window_u(mb_trim, mb_glass, u0, u1, V_SE_IN, V_SE_IN + T_TOT, 3.95, 5.55, True, mats, ac_unit=(idx in (0, 1, 2, 3, 4)))
        _add_spandrel_u(mb_trim, u0, u1, V_SE_IN, +1, 5.555, 7.045, mats)
        add_ribbon_window_u(mb_trim, mb_glass, u0, u1, V_SE_IN, V_SE_IN + T_TOT, 7.05, 8.65, True, mats, ac_unit=(idx in (0, 1, 2, 3)))
        _add_spandrel_u(mb_trim, u0, u1, V_SE_IN, +1, 8.655, 9.245, mats)

    # Iconic Cantilevered Horizontal Pale-Concrete Eyebrow Overhang wrapping SE Facade & SW Corner (sv_01..04!)
    mb_trim.add_box(U_W_MIN - 0.42, U_STEP - 0.02, V_SE_IN - 1.18, V_SE_IN - GAP, 3.20, 3.42, mats["eyebrow_wht"])
    mb_trim.add_box(U_W_MIN - 0.42, U_STEP - 0.02, V_SE_IN - 1.22, V_SE_IN - 1.184, 3.34, 3.43, mats["bronze"])  # crisp drip edge
    mb_trim.add_box(U_W_MIN - 0.42, U_W_MIN - GAP, V_SE_IN + GAP, V_SE_IN + 1.45, 3.20, 3.42, mats["eyebrow_wht"])

    # (b) SE Step-Out Wall (V4..V5, U_STEP=+0.724, V=-11.227..-9.990) + Prominent BLIND BRICK SE End Gable (V3..V4!)
    _add_dual_v(mb_brk, mb_int_w, U_STEP, +1, V_SE_OUT + T_BRK + GAP, V_SE_IN - GAP, 0.0, Z_EAVE, mats)
    _add_dual_u(mb_brk, mb_int_w, V_SE_OUT, +1, U_STEP, U_E_MAX, 0.0, Z_EAVE, mats)  # 100% solid blind brick gable (sv_04/05!)

    # (c) NE Long Flank facing NE Driveway (V3..V2, U_E_MAX=+12.305, V=-11.227..+18.902, 7 vertical ribbons — sv_05/06!)
    ne_ops_brk, ne_ops_int = [], []
    for wv in NE_VS:
        v0, v1 = wv - 0.72, wv + 0.72
        ne_ops_brk.append((v0, v1, 0.85, 9.25))
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            ne_ops_int.append((v0, v1, za, zb))
    _add_dual_v(mb_brk, mb_int_w, U_E_MAX, -1, V_SE_OUT + T_BRK + GAP, V_N_MAX - T_BRK - GAP, 0.0, Z_EAVE, mats, ne_ops_brk, ne_ops_int)
    for wv in NE_VS:
        v0, v1 = wv - 0.72, wv + 0.72
        is_bath = (abs(wv - 4.20) < 0.1)  # Stacked L1 Guest ADA Restroom + L2/L3 Communal Bathrooms = frosted!
        add_ribbon_window_v(mb_trim, mb_glass, v0, v1, U_E_MAX, U_E_MAX - T_TOT, 0.85, 2.45, True, mats, frosted=is_bath)
        _add_spandrel_v(mb_trim, v0, v1, U_E_MAX, -1, 2.455, 3.945, mats)
        add_ribbon_window_v(mb_trim, mb_glass, v0, v1, U_E_MAX, U_E_MAX - T_TOT, 3.95, 5.55, True, mats, frosted=is_bath)
        _add_spandrel_v(mb_trim, v0, v1, U_E_MAX, -1, 5.555, 7.045, mats)
        add_ribbon_window_v(mb_trim, mb_glass, v0, v1, U_E_MAX, U_E_MAX - T_TOT, 7.05, 8.65, True, mats, frosted=is_bath)
        _add_spandrel_v(mb_trim, v0, v1, U_E_MAX, -1, 8.655, 9.245, mats)

    # (d) NW Rear End Gable (V2..V1, V_N_MAX=+18.902, U=+0.860..+12.305)
    n_ops_brk, n_ops_int = [(6.00, 7.20, 0.02, 2.22)], [(6.00, 7.20, 0.02, 2.22)]
    for wu in N_END_US:
        u0, u1 = wu - 0.72, wu + 0.72
        n_ops_brk.append((u0, u1, 0.85, 9.25))
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            n_ops_int.append((u0, u1, za, zb))
    _add_dual_u(mb_brk, mb_int_w, V_N_MAX, -1, U_IN, U_E_MAX, 0.0, Z_EAVE, mats, n_ops_brk, n_ops_int)
    mb_trim.add_box(6.02, 7.18, V_N_MAX - 0.14, V_N_MAX - 0.04, 0.024, 2.20, mats["bronze"])  # rear service door
    for wu in N_END_US:
        u0, u1 = wu - 0.72, wu + 0.72
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            add_ribbon_window_u(mb_trim, mb_glass, u0, u1, V_N_MAX, V_N_MAX - T_TOT, za, zb, False, mats)
        for sa, sb in [(2.455, 3.945), (5.555, 7.045), (8.655, 9.245)]:
            _add_spandrel_u(mb_trim, u0, u1, V_N_MAX, -1, sa, sb, mats)

    # (e) SW Courtyard Wall of NW Wing (V1..V0, U_IN=+0.860, V=+1.620..+18.902)
    ct_ops_brk, ct_ops_int = [], []
    for wv in NW_CT_VS:
        v0, v1 = wv - 0.72, wv + 0.72
        ct_ops_brk.append((v0, v1, 0.85, 9.25))
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            ct_ops_int.append((v0, v1, za, zb))
    _add_dual_v(mb_brk, mb_int_w, U_IN, +1, V_NW_SW + GAP, V_N_MAX - T_BRK - GAP, 0.0, Z_EAVE, mats, ct_ops_brk, ct_ops_int)
    for wv in NW_CT_VS:
        v0, v1 = wv - 0.72, wv + 0.72
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            add_ribbon_window_v(mb_trim, mb_glass, v0, v1, U_IN, U_IN + T_TOT, za, zb, False, mats)
        for sa, sb in [(2.455, 3.945), (5.555, 7.045), (8.655, 9.245)]:
            _add_spandrel_v(mb_trim, v0, v1, U_IN, +1, sa, sb, mats)

    # (f) NW Courtyard Wall of SW Wing (V0..V7, V_NW_SW=+1.620, U=-20.710..+0.860)
    nw_ops_brk, nw_ops_int = [(-2.40, -1.20, 0.02, 2.22)], [(-2.40, -1.20, 0.02, 2.22)]
    for wu in NW_SW_US:
        u0, u1 = wu - 0.72, wu + 0.72
        nw_ops_brk.append((u0, u1, 0.85, 9.25))
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            nw_ops_int.append((u0, u1, za, zb))
    _add_dual_u(mb_brk, mb_int_w, V_NW_SW, -1, U_W_MIN, U_IN - GAP, 0.0, Z_EAVE, mats, nw_ops_brk, nw_ops_int)
    mb_trim.add_box(-2.38, -1.22, V_NW_SW - 0.14, V_NW_SW - 0.04, 0.024, 2.20, mats["bronze"])  # West lot entry door
    for wu in NW_SW_US:
        u0, u1 = wu - 0.72, wu + 0.72
        for za, zb in [(0.85, 2.45), (3.95, 5.55), (7.05, 8.65)]:
            add_ribbon_window_u(mb_trim, mb_glass, u0, u1, V_NW_SW, V_NW_SW - T_TOT, za, zb, False, mats)
        for sa, sb in [(2.455, 3.945), (5.555, 7.045), (8.655, 9.245)]:
            _add_spandrel_u(mb_trim, u0, u1, V_NW_SW, -1, sa, sb, mats)

    # (g) SW Solid Brick End Gable facing SW Driveway (V7..V6, U_W_MIN=-20.710, V=-9.990..+1.620 — sv_01!)
    _add_dual_v(mb_brk, mb_int_w, U_W_MIN, +1, V_SE_IN + T_BRK + GAP, V_NW_SW - T_BRK - GAP, 0.0, Z_EAVE, mats)

    # Seal SE step-out re-entrant drywall corner on ALL 3 stories + stairwell inter-floor bands (ZERO raw brick indoors!)
    for za, zb in [(0.025, Z_L1_CEIL - GAP), (Z_L2_FLR + 0.025, Z_L2_CEIL - GAP), (Z_L3_FLR + 0.025, Z_L3_CEIL - GAP)]:
        mb_int_w.add_box(0.440, 0.904, -9.806, -9.706, za, zb, mats["drywall"], 0.5)
        mb_int_w.add_box(0.908, 1.008, -9.994, -9.706, za, zb, mats["drywall"], 0.5)
    for za, zb in [(Z_L1_CEIL, Z_L2_FLR + 0.021), (Z_L2_CEIL, Z_L3_FLR + 0.021)]:
        mb_int_w.add_box(U_W_MIN + T_BRK + GAP, U_W_MIN + T_TOT, -1.78, 1.33, za, zb, mats["drywall"], 0.5)
        mb_int_w.add_box(U_W_MIN + T_TOT + GAP, -16.82, V_NW_SW - T_TOT, V_NW_SW - T_BRK - GAP, za, zb, mats["drywall"], 0.5)

    # Dark-bronze perimeter roof fascia eaves flush (GAP=4mm) outside brick walls so 0 sky/white sliver shows in ext_09!
    mb_trim.add_box(U_W_MIN - 0.34, U_STEP - 0.02, V_SE_IN - 0.34, V_SE_IN - GAP, Z_EAVE - 0.16, Z_EAVE + 0.02, mats["bronze"])
    mb_trim.add_box(U_STEP - 0.34, U_E_MAX + 0.34, V_SE_OUT - 0.34, V_SE_OUT - GAP, Z_EAVE - 0.16, Z_EAVE + 0.02, mats["bronze"])
    mb_trim.add_box(U_E_MAX + GAP, U_E_MAX + 0.34, V_SE_OUT, V_N_MAX + 0.34, Z_EAVE - 0.16, Z_EAVE + 0.02, mats["bronze"])
    mb_trim.add_box(U_W_MIN - 0.34, U_IN - 0.02, V_NW_SW + GAP, V_NW_SW + 0.34, Z_EAVE - 0.16, Z_EAVE + 0.02, mats["bronze"])
    mb_trim.add_box(U_IN - 0.34, U_IN - GAP, V_NW_SW + 0.35, V_N_MAX + 0.34, Z_EAVE - 0.16, Z_EAVE + 0.02, mats["bronze"])
    for dsu, dsv in [(U_W_MIN - 0.06, 1.48), (U_E_MAX + 0.06, -11.0),
                     (U_E_MAX + 0.06, -1.80), (U_E_MAX + 0.06, 6.20), (U_E_MAX + 0.06, 18.6)]:
        mb_trim.add_box(dsu - 0.04, dsu + 0.04, dsv - 0.04, dsv + 0.04, 0.065, Z_EAVE - 0.17, mats["bronze"])

    # =========================================================================
    # 2. WATERTIGHT LOW-SLOPE PITCHED GABLED L-SHAPED SHINGLE ROOF & NW CHIMNEY
    # =========================================================================
    def _add_roof_face(pts_uvz, mat, scale=0.45, brick_wall=False):
        mi = mb_roof.mat_idx(mat)
        vs = [mb_roof.bm.verts.new(uvz(*p)) for p in pts_uvz]
        f = mb_roof.bm.faces.new(vs); f.material_index = mi
        if brick_wall:
            p0, p1 = pts_uvz[0], pts_uvz[1]
            du, dv = p1[0] - p0[0], p1[1] - p0[1]
            el = max(1e-4, math.hypot(du, dv)); hx, hy = du / el, dv / el
            for loop, p in zip(f.loops, pts_uvz):
                loop[mb_roof.uv_layer].uv = (((p[0] - p0[0]) * hx + (p[1] - p0[1]) * hy) * 0.52, p[2] * 0.52)
        else:
            for loop in f.loops:
                c = loop.vert.co
                loop[mb_roof.uv_layer].uv = (c.x * scale, (c.y + c.z) * scale)

    # Exact shared-vertex L-roof ridges meeting at (um_ne, vm_sw) matching indiana_ortho_6in_asp_overlay.jpg!
    u0_sw, u1_ne = U_W_MIN - 0.34, U_E_MAX + 0.34
    u_in_e, u_st_e = U_IN - 0.34, U_STEP - 0.34
    v0_se, v0_sw = V_SE_OUT - 0.34, V_SE_IN - 0.34
    v1_sw, v1_nw = V_NW_SW + 0.34, V_N_MAX + 0.34
    um_ne = 0.5 * (U_IN + U_E_MAX)        # +6.582 m ridge of NE/NW wing
    vm_sw = 0.5 * (V_SE_IN + V_NW_SW)     # -4.185 m ridge of SW wing
    ze, zr = Z_EAVE + 0.02, Z_RIDGE

    # NE/NW Wing East uninterrupted slope + West slope split cleanly at SW wing valley!
    _add_roof_face([(u1_ne, v0_se, ze), (u1_ne, v1_nw, ze), (um_ne, v1_nw, zr), (um_ne, v0_se, zr)], mats["shingle"])
    _add_roof_face([(u_in_e, v1_nw, ze), (u_in_e, v1_sw, ze), (um_ne, vm_sw, zr), (um_ne, v1_nw, zr)], mats["shingle"])
    _add_roof_face([(u_st_e, v0_sw, ze), (u_st_e, v0_se, ze), (um_ne, v0_se, zr), (um_ne, vm_sw, zr)], mats["shingle"])
    # SW Wing North & South slopes joining exact 90-deg valley into NE/NW ridge!
    _add_roof_face([(u_in_e, v1_sw, ze), (u0_sw, v1_sw, ze), (u0_sw, vm_sw, zr), (um_ne, vm_sw, zr)], mats["shingle"])
    _add_roof_face([(u0_sw, v0_sw, ze), (u_st_e, v0_sw, ze), (um_ne, vm_sw, zr), (u0_sw, vm_sw, zr)], mats["shingle"])
    # 3 Brick Gable End Triangles starting flush at Z_EAVE (0mm white eave sliver!) w/ horizontal running-bond brick UVs!
    _add_roof_face([(U_STEP, V_SE_OUT, Z_EAVE), (U_E_MAX, V_SE_OUT, Z_EAVE), (um_ne, V_SE_OUT, zr)], mats["brick"], brick_wall=True)
    _add_roof_face([(U_E_MAX, V_N_MAX, Z_EAVE), (U_IN, V_N_MAX, Z_EAVE), (um_ne, V_N_MAX, zr)], mats["brick"], brick_wall=True)
    _add_roof_face([(U_W_MIN, V_NW_SW, Z_EAVE), (U_W_MIN, V_SE_IN, Z_EAVE), (U_W_MIN, vm_sw, zr)], mats["brick"], brick_wall=True)
    # Dark-bronze gable rake bargeboards on all 3 gable ends!
    for pA, pB in [
        ((u_st_e, v0_se - 0.02, ze), (um_ne, v0_se - 0.02, zr)), ((um_ne, v0_se - 0.02, zr), (u1_ne, v0_se - 0.02, ze)),
        ((u1_ne, v1_nw + 0.02, ze), (um_ne, v1_nw + 0.02, zr)), ((um_ne, v1_nw + 0.02, zr), (u_in_e, v1_nw + 0.02, ze)),
        ((u0_sw - 0.02, v1_sw, ze), (u0_sw - 0.02, vm_sw, zr)), ((u0_sw - 0.02, vm_sw, zr), (u0_sw - 0.02, v0_sw, ze)),
    ]:
        mb_trim.add_quad_uv(pA, pB, (pB[0], pB[1], pB[2] + 0.16), (pA[0], pA[1], pA[2] + 0.16), mats["bronze"])

    # Authentic Brick Fireplace Chimney w/ Sloped Flashing Base, Limestone Cap & Twin Flue Pots on NW Slope of SW Wing!
    # Exact NW roof slope equation z(v) = ze + (zr - ze) * (v1_sw - v) / (v1_sw - vm_sw) so chimney sits 100% flush w/ 0 SAT!
    import bmesh
    bmesh.ops.remove_doubles(mb_roof.bm, verts=mb_roof.bm.verts, dist=0.004)
    cu0, cu1, cv0, cv1 = -14.25, -13.05, -2.05, -0.85
    z_s0 = ze + (zr - ze) * (v1_sw - cv0) / (v1_sw - vm_sw) + 0.006
    z_s1 = ze + (zr - ze) * (v1_sw - cv1) / (v1_sw - vm_sw) + 0.006
    z_ct = Z_CHIM - 0.24
    c_mi = mb_roof.mat_idx(mats["brick"])
    cvs = [
        mb_roof.bm.verts.new(uvz(cu0, cv0, z_s0)), mb_roof.bm.verts.new(uvz(cu1, cv0, z_s0)),
        mb_roof.bm.verts.new(uvz(cu1, cv1, z_s1)), mb_roof.bm.verts.new(uvz(cu0, cv1, z_s1)),
        mb_roof.bm.verts.new(uvz(cu0, cv0, z_ct)), mb_roof.bm.verts.new(uvz(cu1, cv0, z_ct)),
        mb_roof.bm.verts.new(uvz(cu1, cv1, z_ct)), mb_roof.bm.verts.new(uvz(cu0, cv1, z_ct)),
    ]
    for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = mb_roof.bm.faces.new([cvs[i] for i in idxs]); f.material_index = c_mi
        for lp in f.loops:
            c = lp.vert.co; lp[mb_roof.uv_layer].uv = ((c.x + c.y) * 0.55, c.z * 0.55)
    mb_roof.add_box(cu0 - 0.08, cu1 + 0.08, cv0 - 0.08, cv1 + 0.08, Z_CHIM - 0.236, Z_CHIM - 0.11, mats["limestone"])
    for cu in (-13.88, -13.42):
        mb_roof.add_cyl_z(cu, -1.45, Z_CHIM - 0.106, Z_CHIM, 0.11, mats["brick"], segs=12)

    # =========================================================================
    # 3. COURSED LIMESTONE FRONT PATIO, "AlphaSig" DISPLAY, MONUMENT SIGN & SITE
    # =========================================================================
    # Grounded site apron strictly under L-wing footprint + compact SW/West parking court + NE driveway (0 SAT!)
    mb_site.add_box(U_W_MIN - 0.02, U_STEP - 0.01, V_SE_IN - 0.01, V_NW_SW + 0.02, -0.028, -0.004, mats["concrete"])
    mb_site.add_box(U_STEP, U_E_MAX + 0.02, V_SE_OUT - 0.02, V_N_MAX + 0.02, -0.028, -0.004, mats["concrete"])
    mb_site.add_box(-26.8, -21.0, -16.5, 16.5, -0.024, -0.004, mats["asphalt"])      # SW driveway & West parking lot
    mb_site.add_box(-20.98, 0.4,   2.2,  16.5, -0.024, -0.004, mats["asphalt"])      # Recessed West courtyard lot
    for sv in (-10.0, -7.0, -4.0, -1.0, 4.5, 7.5, 10.5, 13.5):
        mb_site.add_box(-26.0, -22.2, sv - 0.045, sv + 0.045, -0.002, 0.004, mats["trim_white"])
    mb_site.add_box(U_E_MAX + 0.8, U_E_MAX + 4.4, -16.5, 18.5, -0.024, -0.004, mats["asphalt"])  # NE service drive (sv_05!)
    # Textured crushed river-gravel ornamental bed centered on East SE tree w/ circular cobblestone border curbing (sv_04/05!)
    gu_c, gv_c, gr = 10.95, -15.20, 1.85
    mb_site.add_cyl_z(gu_c, gv_c, -0.022, 0.016, gr, mats["gravel"], segs=24)
    for k in range(20):
        ang = k * (2 * math.pi / 20.0)
        su, sv = gu_c + (gr + 0.14) * math.cos(ang), gv_c + (gr + 0.14) * math.sin(ang)
        mb_site.add_rot_box(su, sv, 0.032, 0.20, 0.42, 0.09, math.degrees(ang), mats["limestone"])
    for k in range(12):
        ang = 0.4 + k * 2.39996
        rr = 0.58 + (k % 4) * 0.28
        rc = 0.058 + (k % 3) * 0.016
        mb_site.add_sphere(gu_c + rr * math.cos(ang), gv_c + rr * math.sin(ang), 0.020 + rc, rc,
                           mats["stone_wall"] if k % 2 == 0 else mats["limestone"], u_segs=8, v_segs=6)

    # Coursed Indiana Limestone Front Terrace Retaining Wall + Patio Slab + Entry Walk (sv_01..04!)
    mb_site.add_box(-20.70, -6.90, -12.00, -10.02, -0.02, 0.04, mats["concrete"])    # patio floor slab inside wall
    mb_site.add_box(-20.98, -20.72, -12.00, -10.02, -0.02, 0.04, mats["concrete"])   # SW approach link to driveway
    # Front stone retaining wall along SE terrace edge (-12.42..-12.02, U = -19.8..-6.5) w/ 4 coursed limestone tiers + cap!
    for ti in range(4):
        zt0 = -0.02 + ti * 0.305
        mb_site.add_box(-19.80, -6.48, -12.44 + ti * 0.006, -12.02 - ti * 0.006, zt0, zt0 + 0.298, mats["stone_wall"], 0.7)
    mb_site.add_box(-19.86, -6.42, -12.48, -11.98, 1.204, 1.28, mats["limestone"])   # limestone cap coping!
    # East return of terrace retaining wall (-6.88..-6.48, V = -12.00..-10.02)
    mb_site.add_box(-6.88, -6.48, -11.97, -10.02, -0.02, 1.20, mats["stone_wall"], 0.7)
    mb_site.add_box(-6.92, -6.44, -11.97, -10.02, 1.204, 1.28, mats["limestone"])
    # Entry walk from SW driveway onto terrace leading straight to front double doors (-18.50)
    mb_site.add_box(-20.98, -19.82, -12.00, -10.02, 0.044, 0.06, mats["concrete"])

    # Iconic Cardinal-Red "AlphaSig" Front Patio Display/Bench (sv_02..04, cleanly East of 951 monument sign!) + Benches!
    mb_site.add_box(-13.30, -10.30, -12.38, -12.16, 1.284, 2.26, mats["cardinal"])
    mb_site.add_quad_uv((-13.24, -12.386, 1.34), (-10.36, -12.386, 1.34),
                        (-10.36, -12.386, 2.20), (-13.24, -12.386, 2.20), mats["tex_alphasig"])
    # White wooden patio bench on SW patio left of AlphaSig sign (sv_02!)
    mb_site.add_box(-16.80, -15.10, -11.80, -11.30, 0.44, 0.49, mats["trim_white"])
    mb_site.add_box(-16.80, -15.10, -11.36, -11.30, 0.495, 0.92, mats["trim_white"])
    for lx in (-16.72, -15.18):
        for ly in (-11.74, -11.36):
            mb_site.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, 0.044, 0.436, mats["trim_white"])
    # Dark wood patio bench along SE patio right of AlphaSig sign (sv_02!)
    mb_site.add_box(-10.10, -7.20, -11.85, -11.45, 0.44, 0.49, mats["walnut"])
    for lx in (-9.95, -8.65, -7.35):
        mb_site.add_box(lx - 0.04, lx + 0.04, -11.80, -11.50, 0.044, 0.436, mats["walnut"])

    # Carved Indiana Limestone Lawn Monument Sign ("Α Σ Φ / ALPHA SIGMA PHI / 951", sv_02!)
    mb_site.add_box(-16.65, -13.95, -15.65, -14.85, -0.02, 0.36, mats["stone_wall"], 0.8)
    mb_site.add_box(-16.50, -14.10, -15.55, -14.95, 0.364, 1.62, mats["limestone"])
    mb_site.add_box(-16.58, -14.02, -15.60, -14.90, 1.624, 1.72, mats["limestone"])
    mb_site.add_quad_uv((-16.42, -15.556, 0.44), (-14.18, -15.556, 0.44),
                        (-14.18, -15.556, 1.56), (-16.42, -15.556, 1.56), mats["tex_monument"])

    # Tall Brushed-Aluminum Flagpole w/ Gold Finial & Crisp 50-Star American Flag beside SW Drive on lawn (sv_02!)
    mb_site.add_cyl_z(-20.35, -14.60, -0.02, 0.25, 0.22, mats["concrete"], segs=12)
    mb_site.add_cyl_z(-20.35, -14.60, 0.255, 9.20, 0.055, mats["stainless"], segs=12, r_top=0.032)
    mb_site.add_cyl_z(-20.35, -14.60, 9.205, 9.36, 0.075, mats["brass"], segs=12, r_top=0.02)
    mb_site.add_box(-20.31, -18.75, -14.612, -14.588, 8.20, 9.08, mats["trim_white"])
    mb_site.add_quad_uv((-20.31, -14.616, 8.20), (-18.75, -14.616, 8.20),
                        (-18.75, -14.616, 9.08), (-20.31, -14.616, 9.08), mats["tex_usflag"])
    mb_site.add_quad_uv((-18.75, -14.584, 8.20), (-20.31, -14.584, 8.20),
                        (-20.31, -14.584, 9.08), (-18.75, -14.584, 9.08), mats["tex_usflag"])

    # Lush 80-frond Boxwood Shrubs flanking monument sign & foundations + 3 Balanced Deciduous Campus Trees!
    for idx_s, (su, sv, sh, sr) in enumerate([
        (-17.15, -15.25, 0.56, 0.68), (-13.45, -15.25, 0.56, 0.68),  # flanking monument sign (sv_02!)
        (-5.6, -10.85, 0.62, 0.78), (-3.8, -10.85, 0.62, 0.78), (-2.0, -10.85, 0.62, 0.78), (0.0, -10.85, 0.62, 0.78),
        (2.4, -12.05, 0.66, 0.82), (4.6, -12.05, 0.66, 0.82), (6.8, -12.05, 0.66, 0.82), (9.0, -12.05, 0.66, 0.82),
        (11.2, -12.05, 0.66, 0.82),
    ]):
        add_shrub(mb_fol, su, sv, -0.025, sh, sr, mats["bark"], mats["leaf_green"], seed=idx_s + 1)
    # 3 Mature Multi-Limb Deciduous Campus Trees framed cleanly without blocking SE hero elevation!
    add_campus_tree(mb_fol, 10.95, -15.20, 0.018, mats, scale=1.18, seed=3)   # East gravel-bed tree centered in stone curb!
    add_campus_tree(mb_fol,  4.2, -17.2, -0.025, mats, scale=1.18, seed=11)  # SE lawn mature oak (sv_02!)
    add_campus_tree(mb_fol, -3.2,  18.2, -0.025, mats, scale=1.12, seed=19)  # North lawn tree clear of asphalt lot!

    return [
        mb_brk.finish(coll, root_obj),
        mb_int_w.finish(coll, root_obj),
        mb_trim.finish(coll, root_obj),
        mb_glass.finish(coll, root_obj),
        mb_roof.finish(coll, root_obj),
        mb_site.finish(coll, root_obj),
        mb_fol.finish(coll, root_obj),
    ]
