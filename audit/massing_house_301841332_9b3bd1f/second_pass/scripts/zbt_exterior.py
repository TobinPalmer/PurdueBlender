"""Exterior Architecture & Site Builder for Rank 221: Zeta Beta Tau (900 David Ross Rd, FID 762)."""
import math
from zbt_core import (
    GAP, U_NW_MIN, U_NW_MAX, V_NW_MIN, V_NW_MAX,
    Z_P1_FLR, Z_P1_CEIL, Z_P2_FLR, Z_P_EAVE, Z_P_HIP, Z_P_CUP, Z_P_HOOD,
    U_LK_MIN, U_LK_MAX, V_LK_MIN, V_LK_MAX, Z_LK_ROOF, Z_LK_PAR,
    U_SE_MIN, U_SE_MAX, V_SE_MIN, V_SE_MAX,
    Z_D1_FLR, Z_D1_CEIL, Z_D2_FLR, Z_D2_CEIL, Z_D3_FLR, Z_D3_CEIL, Z_D_ROOF, Z_D_PAR,
    MeshBuilder, add_wall_u, add_wall_v, add_window_u, add_window_v, add_shrub, add_campus_tree,
)

WT = 0.28
# Shared structural bay grid for SE 3-Story Residential Dormitory Bar (12 equal 3.50 m bays!)
SE_U0 = -26.92
SE_BAY_W = 3.50
SE_BAYS = [(SE_U0 + i * SE_BAY_W, SE_U0 + (i + 1) * SE_BAY_W) for i in range(12)]


def _add_frustum(mb: MeshBuilder, u0, u1, v0, v1, z0, tu0, tu1, tv0, tv1, z1, mat, open_top=False, uv_s=0.35):
    """Watertight 4-sided truncated pyramidal roof frustum (exterior + optional underside ceiling)."""
    mi = mb.mat_idx(mat)
    b = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0)]
    t = [(tu0, tv0, z1), (tu1, tv0, z1), (tu1, tv1, z1), (tu0, tv1, z1)]
    for i in range(4):
        j = (i + 1) % 4
        du = math.hypot(b[j][0] - b[i][0], b[j][1] - b[i][1]) * uv_s
        dh = math.hypot(t[i][0] - b[i][0], t[i][1] - b[i][1], z1 - z0) * uv_s
        mb.add_quad_uv(b[i], b[j], t[j], t[i], mat, ((0, 0), (du, 0), (du, dh), (0, dh)))
    if not open_top:
        mb.add_quad_uv(t[0], t[1], t[2], t[3], mat, ((0, 0), (1, 0), (1, 1), (0, 1)))


def build_exterior(coll, root_obj, mats):
    mb_sh = MeshBuilder("ZBT_Ext_Shell")
    mb_tr = MeshBuilder("ZBT_Ext_Trim")
    mb_gl = MeshBuilder("ZBT_Ext_Glazing")
    mb_rf = MeshBuilder("ZBT_Ext_Roof")
    mb_st = MeshBuilder("ZBT_Ext_Site")
    mb_fo = MeshBuilder("ZBT_Ext_Foliage")

    # =========================================================================
    # 1. VOLUME A: NW 2-STORY CONCRETE-FRAME COMMONS PAVILION (U=-6.39..+11.62, V=+2.96..+21.00)
    # =========================================================================
    # Ground slab + 2F floor slab (inset cleanly inside WT shell so zero exterior bleed)
    mb_sh.add_box(U_NW_MIN + WT + GAP, U_NW_MAX - WT - GAP, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, 0.0, Z_P1_FLR, mats["terrazzo"])
    # 2F floor slab leaves open stairwell shaft at SW Pavilion corner (U=-5.95..-3.15, V=+3.35..+7.65)
    mb_sh.add_box(-3.10, U_NW_MAX - WT - GAP, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, Z_P1_CEIL, Z_P2_FLR, mats["conc_tan"])
    mb_sh.add_box(U_NW_MIN + WT + GAP, -3.10 - GAP, +7.70, V_NW_MAX - WT - GAP, Z_P1_CEIL, Z_P2_FLR, mats["conc_tan"])

    # NW Front Facade (V=20.72..21.00, facing David Ross Rd + Terracotta Deck!)
    nw_1f_wins = [(-5.25, -3.45, 0.62, 2.82), (-3.05, -1.25, 0.62, 2.82),
                  (+0.55, +1.55, 0.62, 2.86), (+3.65, +4.65, 0.62, 2.86),
                  (+6.45, +8.25, 0.62, 2.82), (+8.65, +10.45, 0.62, 2.82)]
    nw_1f_door = (+1.70, +3.50, 0.26, 2.86)
    nw_2f_wins = [(-5.40, -3.45, 3.82, 6.18), (-3.10, -1.15, 3.82, 6.18),
                  (+0.35, +2.30, 3.82, 6.18), (+2.95, +4.90, 3.82, 6.18),
                  (+6.35, +8.30, 3.82, 6.18), (+8.65, +10.60, 3.82, 6.18)]
    add_wall_u(mb_sh, V_NW_MAX - WT, V_NW_MAX, U_NW_MIN, U_NW_MAX, 0.0, Z_P_EAVE, mats["brick_dark"],
               openings=nw_1f_wins + [nw_1f_door] + nw_2f_wins)
    for (u0, u1, z0, z1) in nw_1f_wins:
        add_window_u(mb_tr, mb_gl, u0, u1, V_NW_MAX, V_NW_MAX - WT, z0, z1, False, mats, "trim_white", mullions=True)
    for (u0, u1, z0, z1) in nw_2f_wins:
        add_window_u(mb_tr, mb_gl, u0, u1, V_NW_MAX, V_NW_MAX - WT, z0, z1, False, mats, "trim_white", mullions=True)

    # Recessed Main Double Glass Entrance Doors + Transom + Brass Push Bars (U=+1.70..+3.50, V=20.72..21.00)
    du0, du1, dz0, dz1 = nw_1f_door
    vc_d = V_NW_MAX - WT * 0.5
    mb_tr.add_box(du0 + GAP, du1 - GAP, V_NW_MAX - WT, V_NW_MAX, dz0 + GAP, dz0 + 0.04, mats["fascia_dark"])
    mb_tr.add_box(du0 + GAP, du1 - GAP, V_NW_MAX - WT, V_NW_MAX, 2.36, 2.42, mats["fascia_dark"])
    mb_tr.add_box(du0 + GAP, du1 - GAP, V_NW_MAX - WT, V_NW_MAX, dz1 - 0.04, dz1 - GAP, mats["fascia_dark"])
    for xj in (du0 + GAP, du1 - 0.055):
        mb_tr.add_box(xj, xj + 0.05, V_NW_MAX - WT, V_NW_MAX, dz0 + 0.045, 2.355, mats["fascia_dark"])
        mb_tr.add_box(xj, xj + 0.05, V_NW_MAX - WT, V_NW_MAX, 2.425, dz1 - 0.045, mats["fascia_dark"])
    for leaf_u0, leaf_u1 in ((du0 + 0.06, 2.58), (2.62, du1 - 0.06)):
        mb_tr.add_box(leaf_u0, leaf_u1, vc_d - 0.03, vc_d + 0.03, dz0 + 0.045, dz0 + 0.24, mats["walnut"])
        mb_tr.add_box(leaf_u0, leaf_u1, vc_d - 0.03, vc_d + 0.03, 2.26, 2.355, mats["walnut"])
        mb_tr.add_box(leaf_u0, leaf_u0 + 0.075, vc_d - 0.03, vc_d + 0.03, dz0 + 0.245, 2.255, mats["walnut"])
        mb_tr.add_box(leaf_u1 - 0.075, leaf_u1, vc_d - 0.03, vc_d + 0.03, dz0 + 0.245, 2.255, mats["walnut"])
        mb_gl.add_quad_uv((leaf_u1 - 0.078, vc_d, dz0 + 0.248), (leaf_u0 + 0.078, vc_d, dz0 + 0.248),
                          (leaf_u0 + 0.078, vc_d, 2.252), (leaf_u1 - 0.078, vc_d, 2.252), mats["glass"])
        mb_tr.add_box(leaf_u0 + 0.14, leaf_u1 - 0.14, vc_d + 0.036, vc_d + 0.065, 1.18, 1.23, mats["brass"])
        mb_tr.add_box(leaf_u0 + 0.14, leaf_u1 - 0.14, vc_d - 0.065, vc_d - 0.036, 1.18, 1.23, mats["brass"])
    mb_gl.add_quad_uv((du1 - 0.06, vc_d, 2.425), (du0 + 0.06, vc_d, 2.425),
                      (du0 + 0.06, vc_d, dz1 - 0.045), (du1 - 0.06, vc_d, dz1 - 0.045), mats["glass"])

    # SW Side Wall of Pavilion (U=-6.39..-6.11)
    sw_1f = [(4.60, 7.60, 0.88, 2.74), (10.50, 13.50, 0.88, 2.74), (16.40, 19.40, 0.88, 2.74)]
    sw_2f = [(4.05, 5.95, 3.82, 6.18), (6.30, 8.20, 3.82, 6.18),
             (9.75, 11.65, 3.82, 6.18), (12.00, 13.90, 3.82, 6.18),
             (15.75, 17.65, 3.82, 6.18), (18.00, 19.90, 3.82, 6.18)]
    add_wall_v(mb_sh, U_NW_MIN, U_NW_MIN + WT, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, 0.0, Z_P_EAVE, mats["brick_dark"], openings=sw_1f + sw_2f)
    for (v0, v1, z0, z1) in sw_1f + sw_2f:
        add_window_v(mb_tr, mb_gl, v0, v1, U_NW_MIN, U_NW_MIN + WT, z0, z1, False, mats, "trim_white", mullions=True)

    # NE Side Wall of Pavilion (U=+11.34..+11.62) — includes 2F Fire-Escape Exit Door (sv_04_zoom!)
    ne_1f = [(10.50, 13.50, 0.88, 2.74), (16.40, 19.40, 0.88, 2.74)]
    ne_2f = [(9.75, 11.65, 3.82, 6.18), (12.00, 13.90, 3.82, 6.18),
             (15.75, 17.65, 3.82, 6.18), (18.00, 19.90, 3.82, 6.18)]
    ne_fire_door = (4.85, 6.05, 3.26, 5.42)
    add_wall_v(mb_sh, U_NW_MAX - WT, U_NW_MAX, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, 0.0, Z_P_EAVE, mats["brick_dark"],
               openings=ne_1f + ne_2f + [ne_fire_door])
    for (v0, v1, z0, z1) in ne_1f + ne_2f:
        add_window_v(mb_tr, mb_gl, v0, v1, U_NW_MAX, U_NW_MAX - WT, z0, z1, True, mats, "trim_white", mullions=True)
    # 2F Steel Fire Exit Door w/ glazed top vision lite
    mb_tr.add_box(U_NW_MAX - WT + 0.04, U_NW_MAX - 0.04, 4.86, 6.04, 3.265, 4.35, mats["fascia_dark"])
    mb_tr.add_box(U_NW_MAX - WT + 0.04, U_NW_MAX - 0.04, 4.86, 5.02, 4.355, 5.415, mats["fascia_dark"])
    mb_tr.add_box(U_NW_MAX - WT + 0.04, U_NW_MAX - 0.04, 5.88, 6.04, 4.355, 5.415, mats["fascia_dark"])
    mb_tr.add_box(U_NW_MAX - WT + 0.04, U_NW_MAX - 0.04, 5.025, 5.875, 5.26, 5.415, mats["fascia_dark"])
    mb_gl.add_quad_uv((U_NW_MAX - WT * 0.5, 5.03, 4.36), (U_NW_MAX - WT * 0.5, 5.87, 4.36),
                      (U_NW_MAX - WT * 0.5, 5.87, 5.255), (U_NW_MAX - WT * 0.5, 5.03, 5.255), mats["glass"])

    # SE Wall of Pavilion (V=+2.96..+3.24) — 1F open archway into Link Bridge, 2F solid kitchen wall behind Link Bridge!
    se_pav_ops = [(+1.40, +4.40, Z_P1_FLR, 2.84),
                  (-5.20, -2.20, 0.88, 2.74), (+8.30, +10.50, 0.88, 2.74),
                  (-5.20, -2.20, 3.82, 6.18), (+8.30, +10.50, 3.82, 6.18)]
    add_wall_u(mb_sh, V_NW_MIN, V_NW_MIN + WT, U_NW_MIN, U_NW_MAX, 0.0, Z_P_EAVE, mats["brick_dark"], openings=se_pav_ops)
    for (u0, u1, z0, z1) in se_pav_ops[1:]:
        add_window_u(mb_tr, mb_gl, u0, u1, V_NW_MIN, V_NW_MIN + WT, z0, z1, True, mats, "trim_white", mullions=True)

    # Exposed Mid-Century Buff-Tan Cast-Concrete Structural Frame (4 pilasters/face + 2 horizontal spandrel bands!)
    u_pil = [(-6.39, -5.85), (-0.66, -0.12), (+5.35, +5.89), (+11.08, +11.62)]
    v_pil = [(+2.96, +3.50), (+8.70, +9.24), (+14.72, +15.26), (+20.46, +21.00)]
    for u0, u1 in u_pil:
        mb_tr.add_box(u0, u1, V_NW_MAX + GAP, V_NW_MAX + 0.07, 0.02, Z_P_EAVE - GAP, mats["conc_tan"])
        z_se0 = Z_LK_PAR + 0.02 if (u1 > U_LK_MIN - 0.06 and u0 < U_LK_MAX + 0.06) else 0.02
        mb_tr.add_box(u0, u1, V_NW_MIN - 0.07, V_NW_MIN - GAP, z_se0, Z_P_EAVE - GAP, mats["conc_tan"])
    for v0, v1 in v_pil:
        mb_tr.add_box(U_NW_MIN - 0.07, U_NW_MIN - GAP, v0, v1, 0.02, Z_P_EAVE - GAP, mats["conc_tan"])
        mb_tr.add_box(U_NW_MAX + GAP, U_NW_MAX + 0.07, v0, v1, 0.02, Z_P_EAVE - GAP, mats["conc_tan"])
    for zb0, zb1 in ((3.04, 3.74), (6.26, Z_P_EAVE - GAP)):
        for u0, u1 in [(-5.84, -0.67), (-0.11, +5.34), (+5.90, +11.07)]:
            mb_tr.add_box(u0, u1, V_NW_MAX + GAP, V_NW_MAX + 0.06, zb0, zb1, mats["conc_tan"])
            if zb0 > 5.0:
                mb_tr.add_box(u0, u1, V_NW_MIN - 0.06, V_NW_MIN - GAP, zb0, zb1, mats["conc_tan"])
            else:
                if u0 < U_LK_MIN - 0.08:
                    mb_tr.add_box(u0, min(u1, U_LK_MIN - 0.06), V_NW_MIN - 0.06, V_NW_MIN - GAP, zb0, zb1, mats["conc_tan"])
                if u1 > U_LK_MAX + 0.08:
                    mb_tr.add_box(max(u0, U_LK_MAX + 0.06), u1, V_NW_MIN - 0.06, V_NW_MIN - GAP, zb0, zb1, mats["conc_tan"])
        for v0, v1 in [(3.51, 8.69), (9.25, 14.71), (15.27, 20.45)]:
            mb_tr.add_box(U_NW_MIN - 0.06, U_NW_MIN - GAP, v0, v1, zb0, zb1, mats["conc_tan"])
            mb_tr.add_box(U_NW_MAX + GAP, U_NW_MAX + 0.06, v0, v1, zb0, zb1, mats["conc_tan"])

    # Iconic Raised White Serif "Z B T" Letters on NW Center Concrete Spandrel (sv_02, sv_03!)
    mb_tr.add_quad_uv((+4.45, V_NW_MAX + 0.085, 3.12), (+0.80, V_NW_MAX + 0.085, 3.12),
                      (+0.80, V_NW_MAX + 0.085, 3.68), (+4.45, V_NW_MAX + 0.085, 3.68), mats["tex_facade_zbt"])

    # Deep Charcoal Projecting Fascia (4-sided hollow perimeter ring so 2F Vaulted Skylight Hall opens freely to cupola!)
    ov = 0.56
    mb_rf.add_box(U_NW_MIN - ov, U_NW_MAX + ov, V_NW_MIN - ov, V_NW_MIN + WT, Z_P_EAVE + GAP, 7.08, mats["fascia_dark"])
    mb_rf.add_box(U_NW_MIN - ov, U_NW_MAX + ov, V_NW_MAX - WT, V_NW_MAX + ov, Z_P_EAVE + GAP, 7.08, mats["fascia_dark"])
    mb_rf.add_box(U_NW_MIN - ov, U_NW_MIN + WT, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, Z_P_EAVE + GAP, 7.08, mats["fascia_dark"])
    mb_rf.add_box(U_NW_MAX - WT, U_NW_MAX + ov, V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP, Z_P_EAVE + GAP, 7.08, mats["fascia_dark"])
    cu0, cu1, cv0, cv1 = +0.20, +5.04, +9.56, +14.40
    _add_frustum(mb_rf, U_NW_MIN - ov, U_NW_MAX + ov, V_NW_MIN - ov, V_NW_MAX + ov, 7.084,
                 cu0, cu1, cv0, cv1, Z_P_HIP, mats["shingle_brn"], open_top=True)
    # Central Square Skylight Cupola Tower (4.84 m x 4.84 m, hollow perimeter curb so real daylight floods 2F Great Hall!)
    ct = 0.24
    mb_rf.add_box(cu0, cu1, cv0, cv0 + ct, Z_P_HIP + GAP, 8.28, mats["conc_tan"])
    mb_rf.add_box(cu0, cu1, cv1 - ct, cv1, Z_P_HIP + GAP, 8.28, mats["conc_tan"])
    mb_rf.add_box(cu0, cu0 + ct, cv0 + ct + GAP, cv1 - ct - GAP, Z_P_HIP + GAP, 8.28, mats["conc_tan"])
    mb_rf.add_box(cu1 - ct, cu1, cv0 + ct + GAP, cv1 - ct - GAP, Z_P_HIP + GAP, 8.28, mats["conc_tan"])
    for xp in (cu0, cu1 - ct):
        for yp in (cv0, cv1 - ct):
            mb_rf.add_box(xp, xp + ct, yp, yp + ct, 8.284, 9.14, mats["conc_tan"])
    # Continuous white-mullioned skylight glazing on all 4 cupola faces!
    add_window_u(mb_tr, mb_gl, cu0 + ct + GAP, cu1 - ct - GAP, cv1, cv1 - ct, 8.29, 9.13, False, mats, "trim_white", mullions=True)
    add_window_u(mb_tr, mb_gl, cu0 + ct + GAP, cu1 - ct - GAP, cv0, cv0 + ct, 8.29, 9.13, True, mats, "trim_white", mullions=True)
    add_window_v(mb_tr, mb_gl, cv0 + ct + GAP, cv1 - ct - GAP, cu0, cu0 + ct, 8.29, 9.13, False, mats, "trim_white", mullions=True)
    add_window_v(mb_tr, mb_gl, cv0 + ct + GAP, cv1 - ct - GAP, cu1, cu1 - ct, 8.29, 9.13, True, mats, "trim_white", mullions=True)
    mb_rf.add_box(cu0 - 0.24, cu1 + 0.24, cv0 - 0.24, cv1 + 0.24, 9.144, 9.28, mats["fascia_dark"])
    _add_frustum(mb_rf, cu0 - 0.24, cu1 + 0.24, cv0 - 0.24, cv1 + 0.24, 9.284,
                 2.52, 2.72, 11.88, 12.08, Z_P_CUP, mats["shingle_brn"], open_top=False)
    # Brushed-aluminum kitchen exhaust hood on SE Pavilion roof slope (matching LiDAR max 10.20 m!)
    mb_rf.add_box(+2.10, +3.10, +4.40, +5.40, 7.60, 9.82, mats["ac_silver"])
    mb_rf.add_box(+1.96, +3.24, +4.26, +5.54, 9.824, Z_P_HOOD, mats["stainless"])

    # Terracotta-Red Elevated Timber Front Deck + Dark Lattice Skirt + 3-Rail Guard + SW Concrete Steps (sv_02..04!)
    du_min, du_max, dv_min, dv_max = -5.60, +10.80, V_NW_MAX + 0.08, V_NW_MAX + 2.62
    mb_tr.add_box(du_min, du_max, dv_min, dv_max, 0.18, 0.26, mats["deck_red"])
    mb_tr.add_box(du_min + 0.04, du_max - 0.04, dv_max - 0.06, dv_max - 0.01, 0.01, 0.175, mats["lattice_blk"])
    mb_tr.add_box(du_min + 0.01, du_min + 0.06, dv_min + 0.04, dv_max - 0.065, 0.01, 0.175, mats["lattice_blk"])
    mb_tr.add_box(du_max - 0.06, du_max - 0.01, dv_min + 0.04, dv_max - 0.065, 0.01, 0.175, mats["lattice_blk"])
    # Square terracotta deck posts + 3 horizontal rails (leaving SW steps open at U=-5.60, V=21.2..22.8!)
    deck_posts = [(-5.58, dv_max - 0.08), (-3.20, dv_max - 0.08), (-0.80, dv_max - 0.08), (+1.60, dv_max - 0.08),
                  (+4.00, dv_max - 0.08), (+6.40, dv_max - 0.08), (+8.60, dv_max - 0.08), (+10.72, dv_max - 0.08),
                  (+10.72, dv_min + 0.06)]
    for px, py in deck_posts:
        mb_tr.add_box(px, px + 0.09, py, py + 0.09, 0.264, 1.18, mats["deck_red"])
    for zr in (0.52, 0.80, 1.10):
        for i in range(7):
            mb_tr.add_box(deck_posts[i][0] + 0.094, deck_posts[i + 1][0] - GAP, dv_max - 0.06, dv_max - 0.01, zr, zr + 0.065, mats["deck_red"])
        mb_tr.add_box(10.74, 10.79, dv_min + 0.154, dv_max - 0.084, zr, zr + 0.065, mats["deck_red"])
    # Broad SW Concrete Approach Steps up onto the Terracotta Front Deck (sv_02_zoom!)
    mb_st.add_box(-6.90, du_min - GAP, dv_min + 0.20, dv_max - 0.20, 0.005, 0.13, mats["concrete"])
    mb_st.add_box(-6.25, du_min - GAP, dv_min + 0.20, dv_max - 0.20, 0.134, 0.255, mats["concrete"])

    # NE Exterior Black-Steel Fire-Escape Staircase descending from 2F Fire Door (grounded stringers & handrail, sv_04!)
    fu0, fu1 = U_NW_MAX + 0.08, U_NW_MAX + 1.38
    mb_tr.add_box(fu0, fu1, 4.55, 6.25, 3.16, 3.25, mats["iron_black"])
    mb_tr.add_cyl_z(fu1 - 0.08, 4.63, 0.01, 3.155, 0.045, mats["iron_black"], segs=8)
    mb_tr.add_cyl_z(fu1 - 0.08, 6.17, 0.01, 3.155, 0.045, mats["iron_black"], segs=8)
    for px, py in ((fu1 - 0.08, 4.63), (fu1 - 0.08, 6.17), (fu0 + 0.06, 6.17)):
        mb_tr.add_cyl_z(px, py, 3.255, 4.22, 0.024, mats["iron_black"], segs=8)
    mb_tr.add_box(fu0 + 0.09, fu1 - 0.11, 6.15, 6.19, 4.18, 4.22, mats["iron_black"])
    mb_tr.add_box(fu1 - 0.10, fu1 - 0.06, 4.66, 6.14, 4.18, 4.22, mats["iron_black"])
    # Continuous sloped black-steel side stringers + sloped handrail connecting 2F landing cleanly to ground pad!
    mb_st.add_box(fu0 - 0.05, fu1 + 0.05, 1.10, 2.00, 0.005, 0.06, mats["concrete"])
    mb_tr.add_beam((fu0 + 0.025, 1.60, 0.15), (fu0 + 0.025, 4.52, 3.12), 0.04, 0.14, mats["iron_black"])
    mb_tr.add_beam((fu1 - 0.025, 1.60, 0.15), (fu1 - 0.025, 4.52, 3.12), 0.04, 0.14, mats["iron_black"])
    mb_tr.add_beam((fu1 - 0.08, 1.62, 1.15), (fu1 - 0.08, 4.56, 4.18), 0.036, 0.036, mats["iron_black"])
    for st in range(13):
        zs = 0.22 + st * 0.228
        vs = 1.60 + st * 0.225
        mb_tr.add_box(fu0 + 0.06, fu1 - 0.06, vs, vs + 0.21, zs, zs + 0.04, mats["iron_black"])
        if st % 3 == 0:
            mb_tr.add_cyl_z(fu1 - 0.08, vs + 0.10, zs + 0.044, zs + 0.94, 0.018, mats["iron_black"], segs=6)

    # =========================================================================
    # 2. VOLUME B: CENTRAL 1-STORY FLAT-ROOF LINK BRIDGE (U=-1.03..+7.64, V=-5.20..+2.96, Z=0..4.88)
    # =========================================================================
    mb_sh.add_box(U_LK_MIN + WT + GAP, U_LK_MAX - WT - GAP, V_LK_MIN + GAP, V_LK_MAX - GAP, 0.0, Z_P1_FLR, mats["wood_floor"])
    # SW Link Wall (U=-1.03..-0.75, 2 large clear library courtyard windows)
    lk_sw = [(-3.80, -1.60, 0.85, 2.65), (-0.60, +1.60, 0.85, 2.65)]
    add_wall_v(mb_sh, U_LK_MIN, U_LK_MIN + WT, V_LK_MIN + GAP, V_LK_MAX - GAP, 0.0, Z_LK_ROOF, mats["brick_dark"], openings=lk_sw)
    for (v0, v1, z0, z1) in lk_sw:
        add_window_v(mb_tr, mb_gl, v0, v1, U_LK_MIN, U_LK_MIN + WT, z0, z1, False, mats, "trim_white", mullions=True)
    # NE Link Wall (U=+7.36..+7.64, 1 clear gallery window + 1 FROSTED 1F Guest ADA Restroom privacy window!)
    lk_ne_clr = [(+0.20, +2.10, 0.85, 2.65)]
    lk_ne_fr  = [(-3.90, -2.30, 1.38, 2.60)]
    add_wall_v(mb_sh, U_LK_MAX - WT, U_LK_MAX, V_LK_MIN + GAP, V_LK_MAX - GAP, 0.0, Z_LK_ROOF, mats["brick_dark"], openings=lk_ne_clr + lk_ne_fr)
    for (v0, v1, z0, z1) in lk_ne_clr:
        add_window_v(mb_tr, mb_gl, v0, v1, U_LK_MAX, U_LK_MAX - WT, z0, z1, True, mats, "trim_white", mullions=True)
    for (v0, v1, z0, z1) in lk_ne_fr:
        add_window_v(mb_tr, mb_gl, v0, v1, U_LK_MAX, U_LK_MAX - WT, z0, z1, True, mats, "trim_white", frosted=True, mullions=False)
    # Flat dark EPDM roof + buff-tan concrete parapet coping along SW & NE edges of Link Bridge
    mb_rf.add_box(U_LK_MIN + WT + GAP, U_LK_MAX - WT - GAP, V_LK_MIN + GAP, V_LK_MAX - GAP, 4.46, 4.62, mats["epdm_dark"])
    mb_rf.add_box(U_LK_MIN - 0.04, U_LK_MIN + WT + 0.04, V_LK_MIN + GAP, V_LK_MAX - GAP, Z_LK_ROOF + GAP, Z_LK_PAR, mats["conc_tan"])
    mb_rf.add_box(U_LK_MAX - WT - 0.04, U_LK_MAX + 0.04, V_LK_MIN + GAP, V_LK_MAX - GAP, Z_LK_ROOF + GAP, Z_LK_PAR, mats["conc_tan"])

    # =========================================================================
    # 3. VOLUME C: SE 3-STORY DARK-BRICK DORMITORY BAR (U=-27.86..+16.02, V=-16.52..-5.20, Z=0..9.56)
    # =========================================================================
    # Ground + L2 + L3 structural floor slabs (inset cleanly inside WT shell; open stair shafts at Bays 0 & 11 NW!)
    mb_sh.add_box(U_SE_MIN + WT + GAP, U_SE_MAX - WT - GAP, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 0.0, Z_D1_FLR, mats["terrazzo"])
    for zc, zf in ((Z_D1_CEIL, Z_D2_FLR), (Z_D2_CEIL, Z_D3_FLR)):
        mb_sh.add_box(U_SE_MIN + WT + GAP, U_SE_MAX - WT - GAP, V_SE_MIN + WT + GAP, -9.80 - GAP, zc, zf, mats["conc_tan"])
        mb_sh.add_box(SE_BAYS[1][0] + GAP, SE_BAYS[10][1] - GAP, -9.80, V_SE_MAX - WT - GAP, zc, zf, mats["conc_tan"])

    # Collect 12-bay paired portrait windows on SE Rear Wall (all 12 bays x 3 floors!) & NW Wall (clear of Link Bridge!)
    se_wins_clr, se_wins_fr = [], []
    nw_wins_clr = []
    fl_z = [(1.02, 2.58, 1.38), (4.10, 5.66, 4.46), (7.20, 8.76, 7.56)]
    for fi, (zw0, zw1, zfr0) in enumerate(fl_z):
        for bi, (bu0, bu1) in enumerate(SE_BAYS):
            uc = 0.5 * (bu0 + bu1)
            pair = [(uc - 1.16, uc - 0.18), (uc + 0.18, uc + 1.16)]
            # SE Rear Facade (all 12 bays open; Bays 4 & 5 are stacked frosted Communal Bathrooms!)
            for wu0, wu1 in pair:
                if bi in (4, 5):
                    se_wins_fr.append((wu0, wu1, zfr0, zw1))
                else:
                    se_wins_clr.append((wu0, wu1, zw0, zw1))
            # NW Facade of SE Bar (Bays 7,8,9 sit behind Volume B Link Bridge on L1/L2, open on L3!)
            if fi == 2 or bi <= 6 or bi >= 10:
                for wu0, wu1 in pair:
                    nw_wins_clr.append((wu0, wu1, zw0, zw1))

    # Build SE Rear Wall (V=-16.52..-16.24) + NW Dorm Wall (V=-5.48..-5.20, with L1 archway from Link Bridge!)
    add_wall_u(mb_sh, V_SE_MIN, V_SE_MIN + WT, U_SE_MIN, U_SE_MAX, 0.0, 9.16, mats["brick_dark"], openings=se_wins_clr + se_wins_fr)
    for (u0, u1, z0, z1) in se_wins_clr:
        add_window_u(mb_tr, mb_gl, u0, u1, V_SE_MIN, V_SE_MIN + WT, z0, z1, True, mats, "trim_white", mullions=False, ac_below=True)
    for (u0, u1, z0, z1) in se_wins_fr:
        add_window_u(mb_tr, mb_gl, u0, u1, V_SE_MIN, V_SE_MIN + WT, z0, z1, True, mats, "trim_white", frosted=True, mullions=False)

    lk_arch = (+1.35, +4.35, Z_D1_FLR, 2.82)
    add_wall_u(mb_sh, V_SE_MAX - WT, V_SE_MAX, U_SE_MIN, U_SE_MAX, 0.0, 9.16, mats["brick_dark"], openings=nw_wins_clr + [lk_arch])
    for (u0, u1, z0, z1) in nw_wins_clr:
        add_window_u(mb_tr, mb_gl, u0, u1, V_SE_MAX, V_SE_MAX - WT, z0, z1, False, mats, "trim_white", mullions=False, ac_below=True)

    # Solid Blind Dark-Brick SW End Wall (U=-27.86..-27.58, iconic sv_06_zoom / sv_07_zoom!) + Proud ZBT Diamond Crest!
    add_wall_v(mb_sh, U_SE_MIN, U_SE_MIN + WT, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 0.0, 9.16, mats["brick_dark"])
    mb_tr.add_quad_uv((U_SE_MIN - 0.085, -9.36, 6.56), (U_SE_MIN - 0.085, -12.36, 6.56),
                      (U_SE_MIN - 0.085, -12.36, 9.04), (U_SE_MIN - 0.085, -9.36, 9.04), mats["tex_diamond"])

    # NE End Wall of SE Bar (U=+15.74..+16.02, L1 egress door + L2/L3 corridor windows)
    ne_bar_ops = [(-11.46, -10.26, 0.02, 2.24), (-11.56, -10.16, 4.10, 5.66), (-11.56, -10.16, 7.20, 8.76)]
    add_wall_v(mb_sh, U_SE_MAX - WT, U_SE_MAX, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 0.0, 9.16, mats["brick_dark"], openings=ne_bar_ops)
    mb_tr.add_box(U_SE_MAX - WT + 0.04, U_SE_MAX - 0.04, -11.45, -10.27, 0.025, 2.235, mats["fascia_dark"])
    for (v0, v1, z0, z1) in ne_bar_ops[1:]:
        add_window_v(mb_tr, mb_gl, v0, v1, U_SE_MAX, U_SE_MAX - WT, z0, z1, True, mats, "trim_white", mullions=True)

    # Continuous Pale Beige Horizontal Concrete Floor-Slab Bands & Parapet Cornice on Volume C (sv_02, sv_06, sv_07!)
    for zb0, zb1 in ((2.96, 3.30), (6.06, 6.40)):
        mb_tr.add_box(U_SE_MIN - 0.06, U_SE_MAX + 0.06, V_SE_MIN - 0.06, V_SE_MIN - GAP, zb0, zb1, mats["conc_tan"])
        mb_tr.add_box(U_SE_MIN - 0.06, U_SE_MIN - GAP, V_SE_MIN, V_SE_MAX, zb0, zb1, mats["conc_tan"])
        mb_tr.add_box(U_SE_MAX + GAP, U_SE_MAX + 0.06, V_SE_MIN, V_SE_MAX, zb0, zb1, mats["conc_tan"])
        if zb0 < 5.0:
            mb_tr.add_box(U_SE_MIN - 0.06, U_LK_MIN - GAP, V_SE_MAX + GAP, V_SE_MAX + 0.06, zb0, zb1, mats["conc_tan"])
            mb_tr.add_box(U_LK_MAX + GAP, U_SE_MAX + 0.06, V_SE_MAX + GAP, V_SE_MAX + 0.06, zb0, zb1, mats["conc_tan"])
        else:
            mb_tr.add_box(U_SE_MIN - 0.06, U_SE_MAX + 0.06, V_SE_MAX + GAP, V_SE_MAX + 0.06, zb0, zb1, mats["conc_tan"])
    # Parapet coping ring around SE Bar roof (Z=9.164..9.56 m)
    mb_rf.add_box(U_SE_MIN - 0.06, U_SE_MAX + 0.06, V_SE_MIN - 0.06, V_SE_MIN + WT, 9.164, Z_D_PAR, mats["conc_tan"])
    mb_rf.add_box(U_SE_MIN - 0.06, U_SE_MAX + 0.06, V_SE_MAX - WT, V_SE_MAX + 0.06, 9.164, Z_D_PAR, mats["conc_tan"])
    mb_rf.add_box(U_SE_MIN - 0.06, U_SE_MIN + WT, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 9.164, Z_D_PAR, mats["conc_tan"])
    mb_rf.add_box(U_SE_MAX - WT, U_SE_MAX + 0.06, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 9.164, Z_D_PAR, mats["conc_tan"])

    # Bright White Flat TPO Roof w/ Authentic Giant Painted "Z B T" & "A A" (indiana_ortho_6in_zbt.jpg!) + Vent Spine + HVAC
    mb_rf.add_box(U_SE_MIN + WT + GAP, U_SE_MAX - WT - GAP, V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP, 9.18, Z_D_ROOF, mats["tpo_white"])
    mb_rf.add_quad_uv((U_SE_MIN + 0.35, V_SE_MIN + 0.35, Z_D_ROOF + 0.008), (U_SE_MAX - 0.35, V_SE_MIN + 0.35, Z_D_ROOF + 0.008),
                      (U_SE_MAX - 0.35, V_SE_MAX - 0.35, Z_D_ROOF + 0.008), (U_SE_MIN + 0.35, V_SE_MAX - 0.35, Z_D_ROOF + 0.008),
                      mats["tex_roof_paint"])
    mb_rf.add_box(U_SE_MIN + 2.0, U_SE_MAX - 2.0, -11.02, -10.70, Z_D_ROOF + 0.014, 9.58, mats["ac_silver"])
    for hu0, hu1, hv0, hv1, hz in ((+10.2, +12.0, -14.8, -13.2, 10.08), (+12.6, +14.4, -14.6, -13.0, 10.02), (+11.2, +12.8, -8.4, -7.0, 9.96)):
        mb_rf.add_box(hu0, hu1, hv0, hv1, Z_D_ROOF + 0.014, hz, mats["ac_silver"])

    # =========================================================================
    # 4. AUTHENTIC SITE FEATURES (sv_02..07 + indiana_ortho_6in_zbt.jpg!)
    # =========================================================================
    # NW Front Entry Concrete Walk + Asphalt Drive Apron along David Ross Rd side (w/ lawn border before deck!)
    mb_st.add_box(-8.60, -6.92, +21.30, +24.75, 0.004, 0.055, mats["concrete"])
    mb_st.add_box(-10.50, +13.50, +24.82, +27.60, 0.004, 0.045, mats["asphalt"])

    # Iconic Twin-Post Brushed-Silver "Z B T / ALPHA ALPHA CHAPTER / 900 David Ross Road" Brick-Plinth Monument Sign (sv_02!)
    msu, msv = -11.40, +23.10
    mb_st.add_box(msu - 1.55, msu + 1.55, msv - 0.34, msv + 0.34, 0.006, 0.56, mats["brick_mon"])
    mb_st.add_box(msu - 1.62, msu + 1.62, msv - 0.40, msv + 0.40, 0.564, 0.68, mats["limestone"])
    for pu in (msu - 1.18, msu + 1.18):
        mb_st.add_box(pu - 0.045, pu + 0.045, msv - 0.045, msv + 0.045, 0.684, 1.92, mats["ac_silver"])
    mb_st.add_box(msu - 1.13, msu + 1.13, msv - 0.03, msv + 0.03, 0.90, 1.84, mats["ac_silver"])
    mb_st.add_quad_uv((msu + 1.11, msv + 0.036, 0.92), (msu - 1.11, msv + 0.036, 0.92),
                      (msu - 1.11, msv + 0.036, 1.82), (msu + 1.11, msv + 0.036, 1.82), mats["tex_monument"])
    mb_st.add_quad_uv((msu - 1.11, msv - 0.036, 0.92), (msu + 1.11, msv - 0.036, 0.92),
                      (msu + 1.11, msv - 0.036, 1.82), (msu - 1.11, msv - 0.036, 1.82), mats["tex_monument"])

    # NE Paved Basketball Court w/ Twin Hoops ("Z B T" acrylic backboards) & Yellow Fire Hydrant (sv_04_zoom!)
    mb_st.add_box(+13.20, +22.20, +6.20, +21.00, 0.004, 0.048, mats["asphalt"])
    # White court key + half-court & baseline stripes
    mb_st.add_box(+13.50, +21.90, +6.50, +6.62, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+13.50, +21.90, +20.58, +20.70, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+13.50, +13.62, +6.64, +20.56, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+21.78, +21.90, +6.64, +20.56, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+13.64, +21.76, +13.54, +13.66, 0.052, 0.058, mats["trim_white"])
    for ky0, ky1 in ((+6.64, +10.20), (+17.00, +20.56)):
        mb_st.add_box(+16.20, +16.30, ky0, ky1, 0.052, 0.058, mats["trim_white"])
        mb_st.add_box(+19.10, +19.20, ky0, ky1, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+16.32, +19.08, +10.12, +10.22, 0.052, 0.058, mats["trim_white"])
    mb_st.add_box(+16.32, +19.08, +16.98, +17.08, 0.052, 0.058, mats["trim_white"])
    for hv, dir_v in ((+6.85, +1.0), (+20.35, -1.0)):
        mb_st.add_box(+17.62, +17.78, hv - 0.08, hv + 0.08, 0.054, 3.32, mats["iron_black"])
        mb_st.add_box(+17.64, +17.76, min(hv + 0.08 * dir_v, hv + 0.72 * dir_v), max(hv + 0.08 * dir_v, hv + 0.72 * dir_v), 3.16, 3.28, mats["iron_black"])
        bv = hv + 0.76 * dir_v
        mb_st.add_box(+16.82, +18.58, bv - 0.025, bv + 0.025, 2.92, 3.96, mats["trim_white"])
        bf = bv + 0.032 * dir_v
        if dir_v > 0:
            mb_st.add_quad_uv((+18.54, bf, 2.95), (+16.86, bf, 2.95), (+16.86, bf, 3.93), (+18.54, bf, 3.93), mats["tex_backboard"])
        else:
            mb_st.add_quad_uv((+16.86, bf, 2.95), (+18.54, bf, 2.95), (+18.54, bf, 3.93), (+16.86, bf, 3.93), mats["tex_backboard"])
        mb_st.add_cyl_z(+17.70, bv + 0.28 * dir_v, 3.04, 3.08, 0.23, mats["hoop_orange"], segs=12)
    # Yellow Fire Hydrant near NE drive edge (sv_04_zoom!)
    mb_st.add_cyl_z(+12.40, +22.60, 0.01, 0.76, 0.14, mats["hydrant_yel"], segs=10)
    mb_st.add_cyl_z(+12.40, +22.60, 0.764, 0.88, 0.17, mats["hydrant_yel"], segs=10, r_top=0.05)

    # SE Angled Asphalt Parking Lot w/ Painted Stalls + Tall Silver Flagpole w/ 50-Star US Flag (sv_06_zoom!)
    mb_st.add_box(U_SE_MIN + 0.4, U_SE_MAX + 0.4, -24.80, V_SE_MIN - 0.35, 0.004, 0.048, mats["asphalt"])
    mb_st.add_box(U_SE_MIN + 0.4, U_SE_MAX + 0.4, V_SE_MIN - 0.34, V_SE_MIN - 0.04, 0.004, 0.12, mats["concrete"])
    for su in [U_SE_MIN + 2.5 + k * 2.85 for k in range(15)]:
        mb_st.add_box(su, su + 0.10, -21.20, V_SE_MIN - 0.55, 0.052, 0.058, mats["trim_white"])
    fpu, fpv = -28.60, -19.20
    mb_st.add_cyl_z(fpu, fpv, 0.006, 0.22, 0.34, mats["concrete"], segs=12)
    mb_st.add_cyl_z(fpu, fpv, 0.224, 9.20, 0.068, mats["ac_silver"], segs=12, r_top=0.042)
    mb_st.add_sphere(fpu, fpv, 9.30, 0.09, mats["brass"])
    mb_st.add_quad_uv((fpu + 0.06, fpv, 7.82), (fpu + 2.16, fpv + 0.18, 7.82),
                      (fpu + 2.16, fpv + 0.18, 9.02), (fpu + 0.06, fpv, 9.02), mats["tex_usflag"])
    mb_st.add_quad_uv((fpu + 2.16, fpv + 0.17, 7.82), (fpu + 0.06, fpv - 0.01, 7.82),
                      (fpu + 0.06, fpv - 0.01, 9.02), (fpu + 2.16, fpv + 0.17, 9.02), mats["tex_usflag"])

    # SW Octagonal Dark-Roof Lawn Gazebo on Concrete Pad (sv_02_wide + indiana_ortho_6in!)
    gu, gv = -16.80, +1.20
    mb_st.add_box(gu - 2.20, gu + 2.20, gv - 2.20, gv + 2.20, 0.006, 0.12, mats["concrete"])
    for k in range(8):
        ang = k * (math.pi / 4.0) + math.pi / 8.0
        mb_st.add_cyl_z(gu + 1.65 * math.cos(ang), gv + 1.65 * math.sin(ang), 0.124, 2.48, 0.075, mats["walnut"], segs=8)
    _add_frustum(mb_st, gu - 2.05, gu + 2.05, gv - 2.05, gv + 2.05, 2.484,
                 gu - 0.12, gu + 0.12, gv - 0.12, gv + 0.12, 3.55, mats["shingle_brn"])

    # Foundation Boxwoods (110-frond organic shrubs) + 5 Balanced 1,050-Frond Branching Purdue Campus Oaks!
    for i, (su, sv, h, r) in enumerate([
        (-12.90, +23.20, 0.65, 0.55), (-9.90, +23.20, 0.65, 0.55),
        (-7.40, +18.20, 0.78, 0.68), (-7.40, +12.20, 0.78, 0.68), (-7.40, +6.20, 0.78, 0.68),
        (-4.00, +1.80, 0.74, 0.62), (+9.20, +1.80, 0.74, 0.62),
        (-28.90, -14.20, 0.82, 0.72), (-28.90, -7.20, 0.82, 0.72),
        (-13.80, -3.90, 0.76, 0.64), (-6.80, -3.90, 0.76, 0.64),
    ]):
        add_shrub(mb_fo, su, sv, 0.0, h, r, mats["bark"], mats["leaf_green" if i % 2 == 0 else "leaf_mid"], seed=11 + i)

    for i, (tu, tv, sc) in enumerate([
        (-15.50, +16.80, 1.18),  # SW Lawn framing oak (clear of NW facade & monument sign)
        (-23.50, +4.20,  1.24),  # Far SW oak behind gazebo
        (+15.80, +25.20, 1.10),  # Far NE roadside oak (clear of basketball court!)
        (+23.80, -3.20,  1.20),  # Far East oak behind court
        (-31.80, -3.50,  1.15),  # Far SW end oak (clear of blind brick diamond crest!)
    ]):
        add_campus_tree(mb_fo, tu, tv, 0.0, mats, scale=sc, seed=41 + i * 7)

    return [mb.finish(coll, root_obj) for mb in (mb_sh, mb_tr, mb_gl, mb_rf, mb_st, mb_fo)]
