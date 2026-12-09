"""Exterior shell, 5 cross-gables, 45-deg SE arched entrance pavilion, roofs & site for Delta Zeta."""
import math
from dz_core import (
    GAP, U_W_MIN, U_L_IN, U_SE_SW, U_E_MAX, V_S_MIN, V_W_N, V_E_S, V_N_MAX,
    Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL, Z_EAVE, Z_RIDGE_W, Z_RIDGE_E, Z_ENT_EAVE, Z_ENT_PEAK, Z_CHIM_TOP,
    uvz, MeshBuilder, add_wall_u, add_wall_v, add_paired_window_u, add_paired_window_v, add_shrub, add_redbud_tree,
)

T_BRK = 0.160
T_INT = 0.100
T_TOT = T_BRK + GAP + T_INT

# Exact SE 45-deg diagonal entrance pavilion local frame -> UV
# Origin at outer SE facade plane center (u=9.60, v=-7.20); +ex runs NE (+0.7071,+0.7071), +ey runs SE outward (+0.7071,-0.7071)
ENT_CU, ENT_CV = 9.55, -7.25
SQ2 = math.sqrt(0.5)


def ent_uv(ex, ey):
    """Map diagonal SE entrance coordinates (ex along facade NE, ey outward SE) into building UV."""
    return ENT_CU + (ex + ey) * SQ2, ENT_CV + (ex - ey) * SQ2


def _add_dual_u(mb_b, mb_i, v_ext, inward, u0, u1, z0, z1, mats, ops=None):
    b0, b1 = (v_ext, v_ext + T_BRK) if inward > 0 else (v_ext - T_BRK, v_ext)
    i0, i1 = (b1 + GAP, b1 + GAP + T_INT) if inward > 0 else (b0 - GAP - T_INT, b0 - GAP)
    add_wall_u(mb_b, b0, b1, u0, u1, z0, z1, mats["brick"], ops, 0.52)
    # Split interior drywall cleanly into L1 & L2 bands strictly clear of floors & ceilings!
    ops_l1 = [(a, b, za, zb) for (a, b, za, zb) in (ops or []) if za < Z_L1_CEIL]
    ops_l2 = [(a, b, za, zb) for (a, b, za, zb) in (ops or []) if zb > Z_L2_FLR]
    add_wall_u(mb_i, i0, i1, u0 + T_TOT + GAP, u1 - T_TOT - GAP, 0.025, Z_L1_CEIL - GAP, mats["drywall"], ops_l1, 0.5)
    add_wall_u(mb_i, i0, i1, u0 + T_TOT + GAP, u1 - T_TOT - GAP, Z_L2_FLR + 0.025, Z_L2_CEIL - GAP, mats["drywall"], ops_l2, 0.5)


def _add_dual_v(mb_b, mb_i, u_ext, inward, v0, v1, z0, z1, mats, ops=None):
    b0, b1 = (u_ext, u_ext + T_BRK) if inward > 0 else (u_ext - T_BRK, u_ext)
    i0, i1 = (b1 + GAP, b1 + GAP + T_INT) if inward > 0 else (b0 - GAP - T_INT, b0 - GAP)
    add_wall_v(mb_b, b0, b1, v0, v1, z0, z1, mats["brick"], ops, 0.52)
    ops_l1 = [(a, b, za, zb) for (a, b, za, zb) in (ops or []) if za < Z_L1_CEIL]
    ops_l2 = [(a, b, za, zb) for (a, b, za, zb) in (ops or []) if zb > Z_L2_FLR]
    add_wall_v(mb_i, i0, i1, v0 + GAP, v1 - GAP, 0.025, Z_L1_CEIL - GAP, mats["drywall"], ops_l1, 0.5)
    add_wall_v(mb_i, i0, i1, v0 + GAP, v1 - GAP, Z_L2_FLR + 0.025, Z_L2_CEIL - GAP, mats["drywall"], ops_l2, 0.5)


def _add_ent_box(mb, ex0, ex1, ey0, ey1, z0, z1, mat, uv_scale=0.5):
    """Axis-aligned box in the 45-deg SE diagonal entrance frame (exact 0/0 SAT!)."""
    cu, cv = ent_uv(0.5 * (ex0 + ex1), 0.5 * (ey0 + ey1))
    mb.add_rot_box(cu, cv, 0.5 * (z0 + z1), ex1 - ex0, ey1 - ey0, z1 - z0, 45.0, mat, uv_scale)


def _add_ent_quad(mb, p0, p1, p2, p3, mat, uvs=None):
    pts = [(*ent_uv(ex, ey), z) for ex, ey, z in (p0, p1, p2, p3)]
    mb.add_quad_uv(pts[0], pts[1], pts[2], pts[3], mat, uvs)


def build_exterior(coll, root_obj, mats):
    mb_brk   = MeshBuilder("DZ_Ext_BrickShell")
    mb_int_w = MeshBuilder("DZ_Int_PerimeterLiners")
    mb_trim  = MeshBuilder("DZ_Ext_TrimFramesWindows")
    mb_glass = MeshBuilder("DZ_Ext_ArchGlazing")
    mb_roof  = MeshBuilder("DZ_Ext_RoofsAndGables")
    mb_site  = MeshBuilder("DZ_Site_TerraceStepsSigns")
    mb_fol   = MeshBuilder("DZ_Site_Landscaping")

    # =========================================================================
    # 1. MAIN L-WING PERIMETER BRICK + DRYWALL LINERS + PAIRED WHITE WINDOWS
    # =========================================================================
    # (a) South Facade of West Wing (v00..v01, V_S_MIN=-12.875, U=-35.662..+4.688)
    # 3 steep South cross-gables centered at U = -26.2, -14.2, -2.2 (matching esri_z20 & sv_08!)
    s_win_us = [-32.8, -28.0, -24.4, -20.2, -16.0, -12.4, -8.2, -4.0, -0.4, 2.8]
    s_ops = []
    for wu in s_win_us:
        s_ops.append((wu - 0.72, wu + 0.72, 0.90, 2.35))
        s_ops.append((wu - 0.72, wu + 0.72, 4.05, 5.50))
    _add_dual_u(mb_brk, mb_int_w, V_S_MIN, +1, U_W_MIN, U_SE_SW, 0.0, Z_EAVE, mats, s_ops)
    for wu in s_win_us:
        for z0, z1 in ((0.90, 2.35), (4.05, 5.50)):
            add_paired_window_u(mb_trim, mb_glass, wu - 0.72, wu + 0.72, V_S_MIN, V_S_MIN + T_TOT, z0, z1, True, mats)
    # White horizontal gutter & 4 vertical downspouts along South facade
    mb_trim.add_box(U_W_MIN - 0.25, U_SE_SW + 0.03, V_S_MIN - 0.34, V_S_MIN - 0.04, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])
    for dsu in (-30.4, -22.0, -10.0, 2.0):
        mb_trim.add_box(dsu - 0.045, dsu + 0.045, V_S_MIN - 0.10, V_S_MIN - GAP, 0.05, Z_EAVE - 0.15, mats["trim_white"])

    # (b) West End Gable Facade (v01..v02, U_W_MIN=-35.662, V=-12.875..+3.922) — faces resident parking lot
    w_win_vs = [-9.6, -5.8, -1.6, 1.4]
    w_ops = [(-4.1, -2.9, 0.02, 2.20)]  # West parking lot rear entry door!
    for wv in w_win_vs:
        if abs(wv + 3.5) > 1.2:
            w_ops.append((wv - 0.70, wv + 0.70, 0.95, 2.35))
        w_ops.append((wv - 0.70, wv + 0.70, 4.05, 5.50))
    _add_dual_v(mb_brk, mb_int_w, U_W_MIN, +1, V_S_MIN + T_BRK + GAP, V_W_N - T_BRK - GAP, 0.0, Z_EAVE, mats, w_ops)
    for wv in w_win_vs:
        if abs(wv + 3.5) > 1.2:
            add_paired_window_v(mb_trim, mb_glass, wv - 0.70, wv + 0.70, U_W_MIN, U_W_MIN + T_TOT, 0.95, 2.35, False, mats)
        add_paired_window_v(mb_trim, mb_glass, wv - 0.70, wv + 0.70, U_W_MIN, U_W_MIN + T_TOT, 4.05, 5.50, False, mats)
    # West entry black door w/ white frame & small rain canopy
    mb_trim.add_box(U_W_MIN + 0.04, U_W_MIN + 0.12, -4.08, -2.92, 0.02, 2.18, mats["iron_black"])
    mb_trim.add_box(U_W_MIN - 1.10, U_W_MIN - GAP, -4.35, -2.65, 2.35, 2.52, mats["trim_white"])

    # (c) North Rear Facade of West Wing (v02..v03, V_W_N=+3.922, U=-35.662..-0.780)
    nw_win_us = [-32.0, -27.2, -22.4, -17.6, -12.8, -8.0, -3.8]
    nw_ops = []
    for wu in nw_win_us:
        nw_ops.append((wu - 0.72, wu + 0.72, 0.90, 2.35))
        nw_ops.append((wu - 0.72, wu + 0.72, 4.05, 5.50))
    _add_dual_u(mb_brk, mb_int_w, V_W_N, -1, U_W_MIN, U_L_IN - GAP, 0.0, Z_EAVE, mats, nw_ops)
    for wu in nw_win_us:
        for z0, z1 in ((0.90, 2.35), (4.05, 5.50)):
            add_paired_window_u(mb_trim, mb_glass, wu - 0.72, wu + 0.72, V_W_N, V_W_N - T_TOT, z0, z1, False, mats)
    mb_trim.add_box(U_W_MIN - 0.25, U_L_IN - 0.35, V_W_N + 0.04, V_W_N + 0.34, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])

    # (d) West Courtyard Facade of North-East Wing (v03..v04, U_L_IN=-0.780, V=+3.922..+23.970)
    en_w_vs = [7.2, 11.2, 15.2, 19.2, 22.0]
    en_w_ops = [(5.0, 6.2, 0.02, 2.20)]  # Courtyard terrace door
    for wv in en_w_vs:
        en_w_ops.append((wv - 0.70, wv + 0.70, 0.90, 2.35))
        en_w_ops.append((wv - 0.70, wv + 0.70, 4.05, 5.50))
    _add_dual_v(mb_brk, mb_int_w, U_L_IN, +1, V_W_N + GAP, V_N_MAX - T_BRK - GAP, 0.0, Z_EAVE, mats, en_w_ops)
    for wv in en_w_vs:
        for z0, z1 in ((0.90, 2.35), (4.05, 5.50)):
            add_paired_window_v(mb_trim, mb_glass, wv - 0.70, wv + 0.70, U_L_IN, U_L_IN + T_TOT, z0, z1, False, mats)
    mb_trim.add_box(U_L_IN + 0.04, U_L_IN + 0.12, 5.02, 6.18, 0.02, 2.18, mats["iron_black"])
    mb_trim.add_box(U_L_IN - 0.34, U_L_IN - 0.04, V_W_N + 0.04, V_N_MAX + 0.25, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])

    # (e) North End Gable of North-East Wing (v04..v05, V_N_MAX=+23.970 — solid L1 center bay for Chapter Banner!)
    n_win_us_l1 = [2.4, 12.8]
    n_win_us_l2 = [2.4, 7.6, 12.8]
    n_ops = [(wu - 0.72, wu + 0.72, 0.90, 2.35) for wu in n_win_us_l1] + [(wu - 0.72, wu + 0.72, 4.05, 5.50) for wu in n_win_us_l2]
    _add_dual_u(mb_brk, mb_int_w, V_N_MAX, -1, U_L_IN, U_E_MAX, 0.0, Z_EAVE, mats, n_ops)
    for wu in n_win_us_l1:
        add_paired_window_u(mb_trim, mb_glass, wu - 0.72, wu + 0.72, V_N_MAX, V_N_MAX - T_TOT, 0.90, 2.35, False, mats)
    for wu in n_win_us_l2:
        add_paired_window_u(mb_trim, mb_glass, wu - 0.72, wu + 0.72, V_N_MAX, V_N_MAX - T_TOT, 4.05, 5.50, False, mats)

    # (f) East Hilltop Drive Facade (v05..v06, U_E_MAX=+16.082, V=-1.474..+23.970 — EXACT 7-bay rhythm from sv_04..07 & sv_11!)
    e_win_vs_l1 = [4.5, 7.7, 11.0, 13.4, 16.5, 19.7, 22.4]
    e_win_vs_l2 = [0.6, 4.5, 7.7, 11.0, 13.4, 16.5, 19.7, 22.4]
    e_ops = [(wv - 0.70, wv + 0.70, 0.90, 2.35) for wv in e_win_vs_l1] + [(wv - 0.70, wv + 0.70, 4.05, 5.50) for wv in e_win_vs_l2]
    _add_dual_v(mb_brk, mb_int_w, U_E_MAX, -1, V_E_S + GAP, V_N_MAX - T_BRK - GAP, 0.0, Z_EAVE, mats, e_ops)
    for wv in e_win_vs_l1:
        add_paired_window_v(mb_trim, mb_glass, wv - 0.70, wv + 0.70, U_E_MAX, U_E_MAX - T_TOT, 0.90, 2.35, True, mats)
    for wv in e_win_vs_l2:
        add_paired_window_v(mb_trim, mb_glass, wv - 0.70, wv + 0.70, U_E_MAX, U_E_MAX - T_TOT, 4.05, 5.50, True, mats, frosted=(wv in (11.0, 13.4)))
    # White gutter + 4 vertical downspouts along East Hilltop Drive facade (sv_04, sv_05, sv_11!)
    mb_trim.add_box(U_E_MAX + 0.04, U_E_MAX + 0.34, V_E_S - 0.15, V_N_MAX + 0.25, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])
    for dsv in (2.5, 9.7, 14.5, 21.48):
        mb_trim.add_box(U_E_MAX + GAP, U_E_MAX + 0.10, dsv - 0.045, dsv + 0.045, 0.05, Z_EAVE - 0.15, mats["trim_white"])

    # =========================================================================
    # 2. MONUMENTAL 45-DEG DIAGONAL SE GRAND ENTRANCE GABLE PAVILION (sv_01, sv_08, sv_09, sv_11!)
    # =========================================================================
    # Close connector returns from main L-wings (v06..v07 & v10..v00) 100% WATERTIGHT into the 45-deg pavilion!
    _add_dual_u(mb_brk, mb_int_w, V_E_S, +1, 13.60, U_E_MAX - T_TOT - GAP, 0.0, Z_EAVE, mats)
    # Seal corner & double-height L1/L2 band drywall on V_E_S inside Rotunda (0 raw brick in int_02!)
    mb_int_w.add_box(13.44, 13.862, V_E_S + T_BRK + GAP, V_E_S + T_TOT, 0.025, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    mb_int_w.add_box(13.868, U_E_MAX - T_TOT - GAP, V_E_S + T_BRK + GAP, V_E_S + T_TOT, Z_L1_CEIL, Z_L2_FLR + 0.022, mats["drywall"], 0.5)
    _add_dual_v(mb_brk, mb_int_w, U_SE_SW, -1, V_S_MIN + T_BRK + GAP, -11.35, 0.0, Z_EAVE, mats)
    # Exact watertight brick + interior drywall connector closures sealing BOTH SE shoulders (0 gap, 0 SAT, 0 raw brick indoors!)
    mb_brk.add_box(13.558, 13.695, -3.24, V_E_S - GAP, 0.0, Z_EAVE - 0.15, mats["brick"], 0.52)
    mb_int_w.add_box(13.34, 13.435, -3.116, V_E_S + T_TOT, 0.025, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    mb_int_w.add_box(13.24, 13.31, -3.160, -3.100, 0.025, Z_L2_CEIL - GAP, mats["trim_white"], 0.5)  # clean corner casing!
    mb_brk.add_box(U_SE_SW + GAP, 5.55, -11.39, -11.258, 0.0, Z_EAVE - 0.15, mats["brick"], 0.52)
    mb_int_w.add_box(U_SE_SW + GAP, 5.36, -11.185, -11.09, 0.025, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    mb_trim.add_box(13.44, U_E_MAX + 0.03, V_E_S - 0.30, V_E_S - 0.04, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])
    mb_trim.add_box(U_SE_SW + 0.04, U_SE_SW + 0.30, V_S_MIN - 0.30, -11.395, Z_EAVE - 0.14, Z_EAVE + 0.02, mats["trim_white"])

    # Diagonal Front Facade Wall (ex = -5.50..+5.50, ey = -0.26..0.00 outer brick + -0.36..-0.264 inner drywall)
    # Punched for: Central Monumental Recessed Arch (ex=-1.75..+1.75, Z=0.92..7.35) + Twin 2.5-story Atrium Windows (ex=±2.95..±4.25, Z=2.05..7.85)!
    ent_cols = [
        (-5.50, -4.26, [(0.0, Z_ENT_EAVE)]),
        (-4.25, -2.95, [(0.0, 2.04), (7.86, Z_ENT_EAVE)]),
        (-2.94, -1.76, [(0.0, Z_ENT_EAVE)]),
        (-1.75,  1.75, [(7.36, Z_ENT_EAVE)]),   # Spandrel above monumental arch (holds carved DZ crest!)
        ( 1.76,  2.94, [(0.0, Z_ENT_EAVE)]),
        ( 2.95,  4.25, [(0.0, 2.04), (7.86, Z_ENT_EAVE)]),
        ( 4.26,  5.50, [(0.0, Z_ENT_EAVE)]),
    ]
    for ex0, ex1, z_spans in ent_cols:
        for za, zb in z_spans:
            _add_ent_box(mb_brk, ex0, ex1, -0.18, 0.0, za, zb, mats["brick"], 0.52)
            _add_ent_box(mb_int_w, ex0 + 0.006, ex1 - 0.006, -0.285, -0.185, max(0.025, za), min(Z_ENT_EAVE - 0.05, zb), mats["drywall"], 0.5)
    # White interior transom/jamb reveal trim inside recessed vestibule doorway (seals header brick in int_02!)
    _add_ent_box(mb_trim, -1.04, 1.04, -1.35, -1.255, 4.02, 4.115, mats["trim_white"])

    # Recessed Arch Vestibule Box (ey = -1.15..-0.19) + SMOOTH 24-SEG CURVED SEMICIRCULAR BRICK ARCH + INTERIOR DRYWALL LINER!
    _add_ent_box(mb_brk, -1.75, -1.58, -1.15, -0.19, 0.92, 5.595, mats["brick"], 0.52)
    _add_ent_box(mb_brk,  1.58,  1.75, -1.15, -0.19, 0.92, 5.595, mats["brick"], 0.52)
    # Recessed back wall around black double doors + crisp cream interior drywall liner sealing raw brick inside Rotunda!
    _add_ent_box(mb_brk, -1.57, -1.06, -1.25, -1.155, 0.92, 7.35, mats["brick"], 0.52)
    _add_ent_box(mb_brk,  1.06,  1.57, -1.25, -1.155, 0.92, 7.35, mats["brick"], 0.52)
    _add_ent_box(mb_brk, -1.05,  1.05, -1.25, -1.155, 4.12, 7.35, mats["brick"], 0.52)
    _add_ent_box(mb_int_w, -1.75, -1.06, -1.35, -1.255, 0.91, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w,  1.06,  1.75, -1.35, -1.255, 0.91, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w, -1.75, -1.46, -1.35, -1.255, 0.025, 0.905, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w,  1.46,  1.75, -1.35, -1.255, 0.025, 0.905, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w, -1.05,  1.05, -1.35, -1.255, 4.12, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w, -1.85, -1.76, -1.35, -0.29, 0.025, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    _add_ent_box(mb_int_w,  1.76,  1.85, -1.35, -0.29, 0.025, Z_L2_CEIL - GAP, mats["drywall"], 0.5)
    # TRUE SMOOTH 24-SEGMENT CURVED SEMICIRCULAR BRICK ARCH SPANDREL & SOFFIT (zero stair-stepping!)
    mi_ab = mb_brk.mat_idx(mats["brick"])
    n_arc = 24
    r_arc = 1.75
    z_spr, z_top = 5.60, 7.355
    for k in range(n_arc):
        a0 = math.pi * k / n_arc
        a1 = math.pi * (k + 1) / n_arc
        x0, z0 = -r_arc * math.cos(a0), z_spr + r_arc * math.sin(a0)
        x1, z1 = -r_arc * math.cos(a1), z_spr + r_arc * math.sin(a1)
        # Front curved spandrel quad, back quad, and smooth arch intrados soffit quad!
        vf0 = mb_brk.bm.verts.new(uvz(*ent_uv(x0,  0.00), z0))
        vf1 = mb_brk.bm.verts.new(uvz(*ent_uv(x1,  0.00), z1))
        vt1 = mb_brk.bm.verts.new(uvz(*ent_uv(x1,  0.00), z_top))
        vt0 = mb_brk.bm.verts.new(uvz(*ent_uv(x0,  0.00), z_top))
        vb0 = mb_brk.bm.verts.new(uvz(*ent_uv(x0, -1.14), z0))
        vb1 = mb_brk.bm.verts.new(uvz(*ent_uv(x1, -1.14), z1))
        wu0 = mb_brk.bm.verts.new(uvz(*ent_uv(x0, -1.14), z_top))
        wu1 = mb_brk.bm.verts.new(uvz(*ent_uv(x1, -1.14), z_top))
        for q_verts, uvs_q in [
            ([vf0, vf1, vt1, vt0], [(x0*0.52, z0*0.52), (x1*0.52, z1*0.52), (x1*0.52, z_top*0.52), (x0*0.52, z_top*0.52)]),
            ([vb1, vb0, wu0, wu1], [(x1*0.52, z1*0.52), (x0*0.52, z0*0.52), (x0*0.52, z_top*0.52), (x1*0.52, z_top*0.52)]),
            ([vb0, vb1, vf1, vf0], [(0.0, a0*0.9), (0.6, a0*0.9), (0.6, a1*0.9), (0.0, a1*0.9)]),
        ]:
            f = mb_brk.bm.faces.new(q_verts); f.material_index = mi_ab
            for lp, uvc in zip(f.loops, uvs_q):
                lp[mb_brk.uv_layer].uv = uvc
    # Black Double Entrance Doors + Glazed Door Lites + White Arched Fanlight Transom (disjoint Z -> 0/0 SAT!)
    _add_ent_box(mb_trim, -1.04,  1.04, -1.24, -1.16, 0.93, 1.90, mats["iron_black"])
    _add_ent_box(mb_trim, -1.04, -0.96, -1.24, -1.16, 1.905, 3.155, mats["iron_black"])
    _add_ent_box(mb_trim,  0.96,  1.04, -1.24, -1.16, 1.905, 3.155, mats["iron_black"])
    _add_ent_box(mb_trim, -0.04,  0.04, -1.24, -1.16, 1.905, 3.155, mats["iron_black"])
    _add_ent_box(mb_trim, -1.04,  1.04, -1.24, -1.16, 3.16, 3.26, mats["trim_white"])
    _add_ent_box(mb_trim, -1.04,  1.04, -1.24, -1.16, 4.02, 4.10, mats["trim_white"])
    for dx0, dx1 in [(-0.95, -0.05), (0.05, 0.95)]:
        _add_ent_quad(mb_glass, (dx0, -1.20, 1.91), (dx1, -1.20, 1.91), (dx1, -1.20, 3.15), (dx0, -1.20, 3.15), mats["glass"])
    _add_ent_quad(mb_glass, (-0.98, -1.20, 3.27), (0.98, -1.20, 3.27), (0.98, -1.20, 4.01), (-0.98, -1.20, 4.01), mats["glass"])
    # Brass door handles
    for hx in (-0.12, 0.12):
        _add_ent_box(mb_trim, hx - 0.02, hx + 0.02, -1.15, -1.10, 1.85, 2.15, mats["brass"])

    # Carved Square Limestone "ΔΖ 1988" Crest Plaque centered directly above the entrance arch (sv_08, sv_11!)
    _add_ent_box(mb_trim, -0.58, 0.58, 0.005, 0.065, 7.52, 8.68, mats["limestone"])
    _add_ent_quad(mb_trim, (-0.54, 0.070, 7.56), (0.54, 0.070, 7.56), (0.54, 0.070, 8.64), (-0.54, 0.070, 8.64), mats["tex_crest"])

    # Twin Black Wrought-Iron Carriage Wall Lanterns w/ black corner cage & tapered cap (sv_01, sv_08!)
    for lx in (-2.35, 2.35):
        _add_ent_box(mb_trim, lx - 0.05, lx + 0.05, 0.005, 0.18, 3.65, 3.74, mats["iron_black"])
        _add_ent_box(mb_trim, lx - 0.19, lx + 0.19, 0.185, 0.45, 3.16, 3.23, mats["iron_black"])
        _add_ent_box(mb_trim, lx - 0.11, lx + 0.11, 0.24, 0.39, 3.235, 3.635, mats["led_warm"])
        for dx_c in (-0.16, 0.16):
            for dy_c in (0.20, 0.43):
                _add_ent_box(mb_trim, lx + dx_c - 0.018, lx + dx_c + 0.018, dy_c - 0.018, dy_c + 0.018, 3.235, 3.635, mats["iron_black"])
        _add_ent_box(mb_trim, lx - 0.21, lx + 0.21, 0.18, 0.46, 3.64, 3.72, mats["iron_black"])
        _add_ent_box(mb_trim, lx - 0.12, lx + 0.12, 0.24, 0.40, 3.725, 3.82, mats["iron_black"])

    # TWIN MONUMENTAL 2.5-STORY VERTICAL WHITE-FRAMED 6x2 MULTIPANE ATRIUM WINDOWS (ex=±2.95..±4.25, Z=2.05..7.85!)
    for wx0, wx1 in [(-4.25, -2.95), (2.95, 4.25)]:
        _add_ent_box(mb_trim, wx0 + GAP, wx1 - GAP, -0.22, -0.02, 2.05, 2.11, mats["trim_white"])
        _add_ent_box(mb_trim, wx0 + GAP, wx1 - GAP, -0.22, -0.02, 7.79, 7.85, mats["trim_white"])
        _add_ent_box(mb_trim, wx0 + GAP, wx0 + 0.06, -0.22, -0.02, 2.12, 7.78, mats["trim_white"])
        _add_ent_box(mb_trim, wx1 - 0.06, wx1 - GAP, -0.22, -0.02, 2.12, 7.78, mats["trim_white"])
        wm = 0.5 * (wx0 + wx1)
        _add_ent_box(mb_trim, wm - 0.025, wm + 0.025, -0.18, -0.04, 2.12, 7.78, mats["trim_white"])
        # 5 horizontal transoms creating 6 crisp stacked rows of bright glass panes!
        z_rows = [2.11, 3.06, 4.01, 4.96, 5.91, 6.86, 7.79]
        for zr in z_rows[1:-1]:
            _add_ent_box(mb_trim, wx0 + 0.065, wm - 0.03, -0.17, -0.05, zr - 0.02, zr + 0.02, mats["trim_white"])
            _add_ent_box(mb_trim, wm + 0.03, wx1 - 0.065, -0.17, -0.05, zr - 0.02, zr + 0.02, mats["trim_white"])
        for ri in range(6):
            za, zb = z_rows[ri] + 0.024, z_rows[ri + 1] - 0.024
            for px0, px1 in [(wx0 + 0.065, wm - 0.03), (wm + 0.03, wx1 - 0.065)]:
                _add_ent_quad(mb_glass, (px0, -0.11, za), (px1, -0.11, za), (px1, -0.11, zb), (px0, -0.11, zb), mats["glass"])
        _add_ent_box(mb_trim, wx0 - 0.04, wx1 + 0.04, 0.004, 0.065, 1.98, 2.04, mats["limestone"])

    # Side corner trim returns flush with outer SE brick wall (ey = -0.18..0.0 -> ZERO brick protruding inside Rotunda!)
    _add_ent_box(mb_brk, -5.66, -5.504, -0.18, 0.0, 0.0, Z_ENT_EAVE, mats["brick"], 0.52)
    _add_ent_box(mb_brk,  5.504,  5.66, -0.18, 0.0, 0.0, Z_ENT_EAVE, mats["brick"], 0.52)

    # =========================================================================
    # 3. WATERTIGHT SHARED-VERTEX MULTI-GABLE SHINGLE ROOFS, 5 CROSS-GABLES & CHIMNEY
    # =========================================================================
    def _add_roof_face(pts_uvz, mat, scale=0.45, brick_wall=False):
        mi = mb_roof.mat_idx(mat)
        vs = [mb_roof.bm.verts.new(uvz(*p)) for p in pts_uvz]
        f = mb_roof.bm.faces.new(vs)
        f.material_index = mi
        if brick_wall:
            # Horizontal running-bond brick UV aligned along horizontal base edge + vertical Z!
            p0 = pts_uvz[0]
            p1 = pts_uvz[1]
            du, dv = p1[0] - p0[0], p1[1] - p0[1]
            el = max(1e-4, math.hypot(du, dv))
            hx, hy = du / el, dv / el
            for loop, p in zip(f.loops, pts_uvz):
                s_h = (p[0] - p0[0]) * hx + (p[1] - p0[1]) * hy
                loop[mb_roof.uv_layer].uv = (s_h * 0.52, p[2] * 0.52)
        else:
            for loop in f.loops:
                c = loop.vert.co
                loop[mb_roof.uv_layer].uv = (c.x * scale, (c.y + c.z) * scale)

    # (a) West Wing Watertight Continuous Roof w/ 3 Exact Valley-Joined South Cross-Gables (U=-35.95..+4.95, V=-13.18..+4.22)!
    u0w, u1w, v0w, v1w = U_W_MIN - 0.30, U_SE_SW + 0.25, V_S_MIN - 0.30, V_W_N + 0.30
    vmw = 0.5 * (v0w + v1w)
    ze, zr = Z_EAVE + 0.02, Z_RIDGE_W
    # North uninterrupted roof slope + West & East end gable triangles (horizontal brick UVs!)
    _add_roof_face([(u1w, v1w, ze), (u0w, v1w, ze), (u0w, vmw, zr), (u1w, vmw, zr)], mats["shingle_roof"])
    _add_roof_face([(u0w, v0w, ze), (u0w, v1w, ze), (u0w, vmw, zr)], mats["brick"], brick_wall=True)
    _add_roof_face([(u1w, v1w, ze), (u1w, v0w, ze), (u1w, vmw, zr)], mats["brick"], brick_wall=True)
    # South roof slope split cleanly across the 3 South cross-gables (-26.2, -14.2, -2.2, half-width 3.55 m)!
    gw = 3.55
    s_gables = [-26.2, -14.2, -2.2]
    cur_u = u0w
    for gu in s_gables:
        ga, gb = gu - gw, gu + gw
        if ga > cur_u + 0.05:
            _add_roof_face([(cur_u, v0w, ze), (ga, v0w, ze), (ga, vmw, zr), (cur_u, vmw, zr)], mats["shingle_roof"])
        _add_roof_face([(ga, v0w, ze), (gu, v0w, zr), (gu, vmw, zr)], mats["shingle_roof"])
        _add_roof_face([(gb, v0w, ze), (gu, vmw, zr), (gu, v0w, zr)], mats["shingle_roof"])
        _add_roof_face([(ga, v0w, ze), (gu, vmw, zr), (ga, vmw, zr)], mats["shingle_roof"])
        _add_roof_face([(gb, v0w, ze), (gb, vmw, zr), (gu, vmw, zr)], mats["shingle_roof"])
        _add_roof_face([(ga, v0w, ze), (gb, v0w, ze), (gu, v0w, zr)], mats["brick"], brick_wall=True)
        for side_s in (-1.0, 1.0):
            ax, az = gu + side_s * gw, ze
            bx, bz = gu, zr
            mb_trim.add_quad_uv((ax, v0w - 0.04, az), (bx, v0w - 0.04, bz), (bx, v0w - 0.04, bz + 0.14), (ax, v0w - 0.04, az + 0.14), mats["trim_white"])
        # Crisp white paired 2-over-2 L3 attic gable window (with white center mullion + horizontal meeting bar!)
        mb_trim.add_box(gu - 0.72, gu + 0.72, v0w - 0.08, v0w - 0.02, 6.95, 8.15, mats["trim_white"])
        for px0, px1 in [(gu - 0.64, gu - 0.04), (gu + 0.04, gu + 0.64)]:
            mb_trim.add_box(px0, px1, v0w - 0.09, v0w - 0.082, 7.03, 7.52, mats["granite_blk"])
            mb_trim.add_box(px0, px1, v0w - 0.09, v0w - 0.082, 7.58, 8.07, mats["granite_blk"])
        cur_u = gb
    if u1w > cur_u + 0.05:
        _add_roof_face([(cur_u, v0w, ze), (u1w, v0w, ze), (u1w, vmw, zr), (cur_u, vmw, zr)], mats["shingle_roof"])

    # (b) North-East Wing Watertight Continuous Roof w/ 2 Exact Valley-Joined East Cross-Gables (U=-1.08..+16.38, V=-1.78..+24.27)!
    u0e, u1e, v0e, v1e = U_L_IN - 0.30, U_E_MAX + 0.30, V_E_S - 0.30, V_N_MAX + 0.30
    ume = 0.5 * (u0e + u1e)
    zre = Z_RIDGE_E
    _add_roof_face([(u0e, v1e, ze), (u0e, V_W_N + 0.32, ze), (ume, V_W_N + 0.32, zre), (ume, v1e, zre)], mats["shingle_roof"])
    _add_roof_face([(u0e, V_W_N + 0.32, ze), (ume, v0e, zre), (ume, V_W_N + 0.32, zre)], mats["shingle_roof"])
    _add_roof_face([(u1e, v1e, ze), (u0e, v1e, ze), (ume, v1e, zre)], mats["brick"], brick_wall=True)
    # Seal SE-to-East hipped roof connector triangle (eliminates black triangle in ext_01/ext_02/ext_10!)
    _add_roof_face([(13.40, -3.40, ze), (u1e, v0e, ze), (ume, v0e, zre)], mats["shingle_roof"])
    _add_roof_face([(13.40, -3.40, ze), (ume, v0e, zre), (13.40, -3.40, Z_ENT_EAVE)], mats["brick"], brick_wall=True)
    mb_trim.add_quad_uv((u0e, v1e + 0.04, ze), (ume, v1e + 0.04, zre), (ume, v1e + 0.04, zre + 0.15), (u0e, v1e + 0.04, ze + 0.15), mats["trim_white"])
    mb_trim.add_quad_uv((ume, v1e + 0.04, zre), (u1e, v1e + 0.04, ze), (u1e, v1e + 0.04, ze + 0.15), (ume, v1e + 0.04, zre + 0.15), mats["trim_white"])
    e_gables = [6.1, 18.1]
    cur_v = v0e
    for gv in e_gables:
        ga, gb = gv - gw, gv + gw
        if ga > cur_v + 0.05:
            _add_roof_face([(u1e, cur_v, ze), (u1e, ga, ze), (ume, ga, zre), (ume, cur_v, zre)], mats["shingle_roof"])
        _add_roof_face([(u1e, ga, ze), (ume, gv, zre), (u1e, gv, zre)], mats["shingle_roof"])
        _add_roof_face([(u1e, gb, ze), (u1e, gv, zre), (ume, gv, zre)], mats["shingle_roof"])
        _add_roof_face([(u1e, ga, ze), (ume, ga, zre), (ume, gv, zre)], mats["shingle_roof"])
        _add_roof_face([(u1e, gb, ze), (ume, gv, zre), (ume, gb, zre)], mats["shingle_roof"])
        _add_roof_face([(u1e, ga, ze), (u1e, gb, ze), (u1e, gv, zre)], mats["brick"], brick_wall=True)
        mb_trim.add_quad_uv((u1e + 0.04, ga, ze), (u1e + 0.04, gv, zre), (u1e + 0.04, gv, zre + 0.15), (u1e + 0.04, ga, ze + 0.15), mats["trim_white"])
        mb_trim.add_quad_uv((u1e + 0.04, gv, zre), (u1e + 0.04, gb, ze), (u1e + 0.04, gb, ze + 0.15), (u1e + 0.04, gv, zre + 0.15), mats["trim_white"])
        mb_trim.add_box(u1e + 0.02, u1e + 0.08, gv - 0.72, gv + 0.72, 6.95, 8.15, mats["trim_white"])
        for py0, py1 in [(gv - 0.64, gv - 0.04), (gv + 0.04, gv + 0.64)]:
            mb_trim.add_box(u1e + 0.082, u1e + 0.09, py0, py1, 7.03, 7.52, mats["granite_blk"])
            mb_trim.add_box(u1e + 0.082, u1e + 0.09, py0, py1, 7.58, 8.07, mats["granite_blk"])
        cur_v = gb
    if v1e > cur_v + 0.05:
        _add_roof_face([(u1e, cur_v, ze), (u1e, v1e, ze), (ume, v1e, zre), (ume, cur_v, zre)], mats["shingle_roof"])

    # (c) Monumental 45-deg Diagonal SE Grand Entrance Gable Roof (Z = 8.40..12.25 peak!) + Horizontal Brick UVs!
    ey_f, ey_b, gx = 0.35, -6.20, 5.85
    efl, efr, efp = (*ent_uv(-gx, ey_f), Z_ENT_EAVE), (*ent_uv(gx, ey_f), Z_ENT_EAVE), (*ent_uv(0.0, ey_f), Z_ENT_PEAK)
    ebl, ebr, ebp = (*ent_uv(-gx, ey_b), Z_ENT_EAVE), (*ent_uv(gx, ey_b), Z_ENT_EAVE), (*ent_uv(0.0, ey_b), Z_ENT_PEAK)
    _add_roof_face([efl, ebl, ebp, efp], mats["shingle_roof"])
    _add_roof_face([efr, efp, ebp, ebr], mats["shingle_roof"])
    _add_roof_face([efl, efr, efp], mats["brick"], brick_wall=True)
    _add_roof_face([ebr, ebl, ebp], mats["brick"], brick_wall=True)
    # Crisp white overhanging gable rake boards + cornice returns on SE Grand Entrance Gable (sv_08, sv_11!)
    _add_ent_quad(mb_trim, (-gx, ey_f + 0.04, Z_ENT_EAVE), (0.0, ey_f + 0.04, Z_ENT_PEAK),
                  (0.0, ey_f + 0.04, Z_ENT_PEAK + 0.18), (-gx, ey_f + 0.04, Z_ENT_EAVE + 0.18), mats["trim_white"])
    _add_ent_quad(mb_trim, (0.0, ey_f + 0.04, Z_ENT_PEAK), (gx, ey_f + 0.04, Z_ENT_EAVE),
                  (gx, ey_f + 0.04, Z_ENT_EAVE + 0.18), (0.0, ey_f + 0.04, Z_ENT_PEAK + 0.18), mats["trim_white"])
    _add_ent_box(mb_trim, -5.90, -4.60, 0.005, 0.42, Z_ENT_EAVE - 0.16, Z_ENT_EAVE + 0.04, mats["trim_white"])
    _add_ent_box(mb_trim,  4.60,  5.90, 0.005, 0.42, Z_ENT_EAVE - 0.16, Z_ENT_EAVE + 0.04, mats["trim_white"])

    # (d) Tall Golden-Tan Brick Central Fireplace Chimney w/ Limestone Cap & Twin Dark Flue Pots (Z = 10.7..13.55 m! sv_06, sv_08, sv_11!)
    mb_roof.add_box(5.60, 7.15, -0.45, 0.85, 10.68, Z_CHIM_TOP - 0.45, mats["brick"], 0.55)
    mb_roof.add_box(5.52, 7.23, -0.53, 0.93, Z_CHIM_TOP - 0.445, Z_CHIM_TOP - 0.30, mats["limestone"])
    for fu in (6.05, 6.70):
        mb_roof.add_cyl_z(fu, 0.20, Z_CHIM_TOP - 0.295, Z_CHIM_TOP, 0.14, mats["iron_black"], segs=12)

    # =========================================================================
    # 4. SITE LAWN, AIRTIGHT SUBFLOOR, RAISED SE TERRACE, GRAND STAIRS, MONUMENT SIGNS & REDBUD TREE
    # =========================================================================
    # Base lawn strictly below subfloor (Z = -0.042..-0.028) + Full-footprint airtight subfloor (Z = -0.024..-0.004)
    mb_site.add_box(-48.0, 32.0, -26.0, 34.0, -0.042, -0.028, mats["lawn"])
    mb_site.add_box(U_W_MIN + 0.04, U_SE_SW - 0.04, V_S_MIN + 0.04, V_W_N - 0.04, -0.024, -0.004, mats["concrete"])
    mb_site.add_box(U_L_IN + 0.04, U_E_MAX - 0.04, V_W_N, V_N_MAX - 0.04, -0.024, -0.004, mats["concrete"])
    mb_site.add_box(U_SE_SW, U_E_MAX - 0.04, V_E_S + 0.04, V_W_N - 0.004, -0.024, -0.004, mats["concrete"])
    # Exact full-coverage SE Rotunda subfloor reaching right up to the diagonal facade (ZERO green grass indoors!)
    mb_site.add_prism_poly([(U_SE_SW + 0.004, -11.15), (5.65, -11.15), (13.42, -3.38), (13.42, V_E_S - 0.004), (U_SE_SW + 0.004, V_E_S - 0.004)], -0.024, -0.004, mats["concrete"])

    # East Hilltop Drive concrete public sidewalk + curb (running along U = 24.5..26.3, V = -22..+30!)
    mb_site.add_box(24.50, 26.30, -22.0, 30.0, -0.024, 0.015, mats["concrete"])
    # West Resident Asphalt Parking Lot + white stall stripes (U = -46.5..-37.2, V = -16..+10!)
    mb_site.add_box(-46.5, -37.2, -16.0, 10.0, -0.024, -0.004, mats["asphalt"])
    for sv in range(-14, 10, 3):
        mb_site.add_box(-45.8, -40.8, sv - 0.05, sv + 0.05, -0.002, 0.005, mats["trim_white"])
    mb_site.add_box(-37.18, U_W_MIN - 0.04, -4.6, -2.4, -0.024, 0.005, mats["concrete"])  # West rear walkway

    # Raised Brick SE Grand Entrance Terrace + Black Wrought-Iron Railings + Concrete Grand Staircase (sv_01, sv_08, sv_09!)
    _add_ent_box(mb_site, -5.50, 5.50, 0.05, 3.15, 0.0, 0.86, mats["brick"], 0.55)
    _add_ent_box(mb_site, -5.56, 5.56, 0.02, 3.22, 0.864, 0.92, mats["limestone"])
    # Black wrought-iron terrace railings left & right of central staircase opening (ex = -1.65..+1.65 open for stairs!)
    for rx0, rx1 in [(-5.42, -1.68), (1.68, 5.42)]:
        _add_ent_box(mb_site, rx0, rx1, 3.04, 3.10, 1.84, 1.89, mats["iron_black"])
        _add_ent_box(mb_site, rx0, rx1, 3.04, 3.10, 0.97, 1.01, mats["iron_black"])
        n_bal = 14
        for k in range(n_bal + 1):
            bx = rx0 + (rx1 - rx0) * k / n_bal
            _add_ent_box(mb_site, bx - 0.016, bx + 0.016, 3.05, 3.09, 1.015, 1.835, mats["iron_black"])
    # Sweeping 7-step concrete grand staircase + 3 black steel handrails + entry walk connected cleanly to Hilltop Dr sidewalk!
    for st_i in range(7):
        sy0 = 3.24 + st_i * 0.42
        sy1 = sy0 + 0.41
        sz1 = 0.86 - st_i * 0.12
        _add_ent_box(mb_site, -1.62, 1.62, sy0, sy1, 0.0, sz1, mats["concrete"])
        # 3 black steel handrail balusters + stepped rail caps (left, center, right — sv_01 & sv_08!)
        for h_ex in (-1.54, 0.0, 1.54):
            hu, hv = ent_uv(h_ex, sy0 + 0.20)
            mb_site.add_cyl_z(hu, hv, sz1 + 0.004, sz1 + 0.88, 0.018, mats["iron_black"], segs=8)
            _add_ent_box(mb_site, h_ex - 0.022, h_ex + 0.022, sy0, sy1, sz1 + 0.884, sz1 + 0.92, mats["iron_black"])
    # Broad entry plaza apron + seamless concrete sidewalk link connecting directly into Hilltop Drive sidewalk (U=24.50)!
    _add_ent_box(mb_site, -2.20, 2.20, 6.20, 11.80, -0.022, 0.015, mats["concrete"])
    mb_site.add_prism_poly([(17.20, -17.05), (24.48, -17.05), (24.48, -14.20), (19.65, -14.20)], -0.022, 0.015, mats["concrete"])
    # 6 Dark Cylindrical LED Pathway Bollards flanking lower steps (sv_01, sv_09!)
    for b_ex in (-1.95, 1.95):
        for b_ey in (6.50, 8.20, 9.90):
            bu, bv = ent_uv(b_ex, b_ey)
            mb_site.add_cyl_z(bu, bv, 0.016, 0.72, 0.085, mats["iron_black"], segs=12)
            mb_site.add_cyl_z(bu, bv, 0.724, 0.82, 0.082, mats["led_warm"], segs=12)
            mb_site.add_cyl_z(bu, bv, 0.824, 0.88, 0.088, mats["iron_black"], segs=12)

    # Iconic Black-Granite & Limestone "XI OMEGA CHAPTER / Delta Zeta / 825" Monument Sign on 4-Course Stacked Retaining Wall (sv_01, sv_08, sv_09!)
    for ti in range(4):
        ins = ti * 0.018
        zt0 = -0.02 + ti * 0.144
        zt1 = zt0 + 0.138
        _add_ent_box(mb_site, 2.38 + ins, 7.62 - ins, 4.78 + ins, 8.22 - ins, zt0, zt1, mats["stone_wall"], 0.85)
    _add_ent_box(mb_site, 2.40, 7.60, 4.80, 8.20, 0.556, 0.606, mats["limestone"])  # retaining wall cap coping!
    _add_ent_box(mb_site, 2.52, 7.48, 4.92, 8.08, 0.610, 0.635, mats["gravel"])     # river-gravel planter bed!
    _add_ent_box(mb_site, 3.65, 5.35, 6.25, 6.75, 0.640, 2.52, mats["limestone"])
    _add_ent_box(mb_site, 3.55, 5.45, 6.20, 6.80, 2.524, 2.66, mats["limestone"])
    _add_ent_box(mb_site, 3.85, 5.15, 6.754, 6.81, 0.72, 2.44, mats["granite_blk"])
    _add_ent_quad(mb_site, (3.88, 6.816, 0.76), (5.12, 6.816, 0.76), (5.12, 6.816, 2.40), (3.88, 6.816, 2.40), mats["tex_monument"])
    for idx_m, (mx, my) in enumerate([(2.98, 6.50), (6.10, 6.50), (6.95, 6.45)]):
        su, sv = ent_uv(mx, my)
        add_shrub(mb_fol, su, sv, 0.638, 0.44, 0.56, mats["bark"], mats["leaf_green"], seed=idx_m + 61)

    # Iconic White Wood-Framed Rose-Pink "Delta Zeta" Welcome Sign on Left Side of Upper Terrace (sv_01, sv_08!)
    _add_ent_box(mb_site, -4.60, -2.50, 3.55, 3.65, 0.0, 1.98, mats["trim_white"])
    _add_ent_quad(mb_site, (-4.52, 3.658, 0.85), (-2.58, 3.658, 0.85), (-2.58, 3.658, 1.90), (-4.52, 3.658, 1.90), mats["tex_welcome"])

    # Lush dense organic boxwood shrubs + Signature Flowering Pink Eastern Redbud Tree on East Hilltop Lawn!
    for idx_s, sv in enumerate([2.8, 4.4, 6.0, 7.6, 9.2, 11.4, 13.6, 15.8, 17.8, 19.8, 21.8]):
        add_shrub(mb_fol, U_E_MAX + 0.92, sv, -0.025, 0.58, 0.82, mats["bark"], mats["leaf_green"], seed=idx_s + 1)
    for idx_s, su in enumerate([-32.5, -28.0, -23.5, -18.5, -14.0, -9.5, -5.0, -0.5, 3.0]):
        add_shrub(mb_fol, su, V_S_MIN - 0.92, -0.025, 0.62, 0.86, mats["bark"], mats["leaf_green"], seed=idx_s + 21)
    for idx_s, ex in enumerate([-4.4, -3.2, 2.8, 4.0, 5.2]):
        su, sv = ent_uv(ex, 3.85)
        add_shrub(mb_fol, su, sv, -0.025, 0.52, 0.74, mats["bark"], mats["leaf_green"], seed=idx_s + 41)
    # Pink-flowering Eastern Redbud Tree centered on East Hilltop Drive lawn!
    add_redbud_tree(mb_fol, U_E_MAX + 5.20, 12.60, -0.025, mats, scale=1.22, seed=7)

    return [
        mb_brk.finish(coll, root_obj),
        mb_int_w.finish(coll, root_obj),
        mb_trim.finish(coll, root_obj),
        mb_glass.finish(coll, root_obj),
        mb_roof.finish(coll, root_obj),
        mb_site.finish(coll, root_obj),
        mb_fol.finish(coll, root_obj),
    ]
