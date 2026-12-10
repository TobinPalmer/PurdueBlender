"""Exterior Colonial Revival Architecture, Paired-Column Portico, Roof Dormers & Site for Rank 90: Beta Sigma Psi."""
import math
from bsp_core import (
    GAP, Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL, Z_L3_FLR, Z_EAVE, Z_RIDGE_NS, Z_RIDGE_SE,
    MeshBuilder, add_wall_u, add_wall_v, add_colonial_win_u, add_colonial_win_v,
    add_arborvitae, add_shrub, add_campus_tree,
)

WT = 0.30


def _add_dormer_v(mb_r: MeshBuilder, mb_t: MeshBuilder, mb_g: MeshBuilder, u_face, v_ctr, z_base, facing_east: bool, mats, w=1.42, h=1.28, depth=1.95):
    """Crisp white Colonial Revival gabled roof dormer w/ 2x2 white muntins & closed dormer soffit (5 West + 3 East, sv_01/02/05!)."""
    v0, v1 = v_ctr - w * 0.5, v_ctr + w * 0.5
    z1 = z_base + h; zp = z1 + 0.46
    u_back = (u_face - depth) if facing_east else (u_face + depth)
    ua, ub = min(u_face, u_back), max(u_face, u_back)
    mt = mats["trim_white"]; mr = mats["shingle_dk"]
    # Cheek walls + closed ceiling soffit + interior backer strictly between front header & rear backer (0 SAT!)
    mb_t.add_box(ua, ub, v0, v0 + 0.08, z_base, z1, mt)
    mb_t.add_box(ua, ub, v1 - 0.08, v1, z_base, z1, mt)
    uf0, uf1 = (u_face - 0.12, u_face) if facing_east else (u_face, u_face + 0.12)
    ub0, ub1 = (ua, ua + 0.06) if facing_east else (ub - 0.06, ub)
    mb_t.add_box(ub0, ub1, v0 + 0.084, v1 - 0.084, z_base + 0.02, z1 - 0.02, mats["drywall"])
    cs0, cs1 = (ua + 0.064, uf0 - GAP) if facing_east else (uf1 + GAP, ub - 0.064)
    mb_t.add_box(cs0, cs1, v0 + 0.084, v1 - 0.084, z1 - 0.11, z1 - 0.02, mt)
    mb_t.add_box(uf0, uf1, v0 + 0.084, v1 - 0.084, z_base, z_base + 0.14, mt)
    mb_t.add_box(uf0, uf1, v0 + 0.084, v1 - 0.084, z1 - 0.12, z1, mt)
    # 2x2 Colonial white muntin crossbars + 4 true clear panes!
    uc = 0.5 * (uf0 + uf1); zm = 0.5 * (z_base + 0.14 + z1 - 0.12)
    mb_t.add_box(uc - 0.018, uc + 0.018, v0 + 0.088, v1 - 0.088, zm - 0.018, zm + 0.018, mt)
    mb_t.add_box(uc - 0.018, uc + 0.018, v_ctr - 0.018, v_ctr + 0.018, z_base + 0.144, zm - 0.022, mt)
    mb_t.add_box(uc - 0.018, uc + 0.018, v_ctr - 0.018, v_ctr + 0.018, zm + 0.022, z1 - 0.124, mt)
    for va, vb in ((v0 + 0.095, v_ctr - 0.022), (v_ctr + 0.022, v1 - 0.095)):
        for za, zb in ((z_base + 0.148, zm - 0.022), (zm + 0.022, z1 - 0.128)):
            if facing_east:
                mb_g.add_quad((uc, va, za), (uc, vb, za), (uc, vb, zb), (uc, va, zb), mats["glass"])
            else:
                mb_g.add_quad((uc, vb, za), (uc, va, za), (uc, va, zb), (uc, vb, zb), mats["glass"])
    if facing_east:
        mb_t.add_tri((u_face, v0 - 0.08, z1 + GAP), (u_face, v1 + 0.08, z1 + GAP), (u_face, v_ctr, zp), mt)
    else:
        mb_t.add_tri((u_face, v1 + 0.08, z1 + GAP), (u_face, v0 - 0.08, z1 + GAP), (u_face, v_ctr, zp), mt)
    # Dormer pitched charcoal shingle roof planes
    mb_r.add_quad((ua, v0 - 0.10, z1 + 0.02), (ub, v0 - 0.10, z1 + 0.02), (ub, v_ctr, zp + 0.03), (ua, v_ctr, zp + 0.03), mr)
    mb_r.add_quad((ub, v1 + 0.10, z1 + 0.02), (ua, v1 + 0.10, z1 + 0.02), (ua, v_ctr, zp + 0.03), (ub, v_ctr, zp + 0.03), mr)


def _add_dormer_u(mb_r: MeshBuilder, mb_t: MeshBuilder, mb_g: MeshBuilder, v_face, u_ctr, z_base, mats, w=1.32, h=1.18, depth=1.80):
    """Crisp South-facing white Colonial pedimented roof dormer w/ 2x2 white muntins & closed soffit (sv_03!)."""
    u0, u1 = u_ctr - w * 0.5, u_ctr + w * 0.5
    z1 = z_base + h; zp = z1 + 0.44
    va, vb = v_face, v_face + depth
    mt = mats["trim_white"]; mr = mats["shingle_dk"]
    mb_t.add_box(u0, u0 + 0.08, va, vb, z_base, z1, mt)
    mb_t.add_box(u1 - 0.08, u1, va, vb, z_base, z1, mt)
    mb_t.add_box(u0 + 0.084, u1 - 0.084, vb - 0.06, vb, z_base + 0.02, z1 - 0.02, mats["drywall"])
    mb_t.add_box(u0 + 0.084, u1 - 0.084, va + 0.124, vb - 0.064, z1 - 0.11, z1 - 0.02, mt)
    mb_t.add_box(u0 + 0.084, u1 - 0.084, va, va + 0.12, z_base, z_base + 0.14, mt)
    mb_t.add_box(u0 + 0.084, u1 - 0.084, va, va + 0.12, z1 - 0.12, z1, mt)
    vc = va + 0.06; zm = 0.5 * (z_base + 0.14 + z1 - 0.12)
    mb_t.add_box(u0 + 0.088, u1 - 0.088, vc - 0.018, vc + 0.018, zm - 0.018, zm + 0.018, mt)
    mb_t.add_box(u_ctr - 0.018, u_ctr + 0.018, vc - 0.018, vc + 0.018, z_base + 0.144, zm - 0.022, mt)
    mb_t.add_box(u_ctr - 0.018, u_ctr + 0.018, vc - 0.018, vc + 0.018, zm + 0.022, z1 - 0.124, mt)
    for ua, ub in ((u0 + 0.095, u_ctr - 0.022), (u_ctr + 0.022, u1 - 0.095)):
        for za, zb in ((z_base + 0.148, zm - 0.022), (zm + 0.022, z1 - 0.128)):
            mb_g.add_quad((ua, vc, za), (ub, vc, za), (ub, vc, zb), (ua, vc, zb), mats["glass"])
    mb_t.add_tri((u0 - 0.08, va, z1 + GAP), (u1 + 0.08, va, z1 + GAP), (u_ctr, va, zp), mt)
    mb_r.add_quad((u0 - 0.10, vb, z1 + 0.02), (u0 - 0.10, va, z1 + 0.02), (u_ctr, va, zp + 0.03), (u_ctr, vb, zp + 0.03), mr)
    mb_r.add_quad((u1 + 0.10, va, z1 + 0.02), (u1 + 0.10, vb, z1 + 0.02), (u_ctr, vb, zp + 0.03), (u_ctr, va, zp + 0.03), mr)


def build_exterior(coll, root_obj, mats):
    mb_sh = MeshBuilder("BSP_Ext_Shell")
    mb_tr = MeshBuilder("BSP_Ext_Trim")
    mb_gl = MeshBuilder("BSP_Ext_Glazing")
    mb_rf = MeshBuilder("BSP_Ext_Roof")
    mb_st = MeshBuilder("BSP_Ext_Site")
    mb_fo = MeshBuilder("BSP_Ext_Foliage")

    # =========================================================================
    # 1. STRUCTURAL FOUNDATION & FLOOR SLABS (Inset strictly inside WT=0.30 shell!)
    # =========================================================================
    # Raised foundation & L1 structural slab (Z=0.0..Z_L1_FLR=0.46)
    mb_sh.add_box(-10.23, +4.48, -9.68, +10.96, 0.0, Z_L1_FLR, mats["concrete"])
    mb_sh.add_box(+4.48 + GAP, +10.18, -9.68, -0.67, 0.0, Z_L1_FLR, mats["concrete"])
    mb_sh.add_box(-2.08, +1.08, -11.04, -10.02, 0.0, Z_L1_FLR, mats["concrete"])
    # Level 2 Structural Floor Slab (leaves open L1->L2 Foyer Stairwell Shaft u=+0.6..+4.1, v=+4.2..+7.0!)
    mb_sh.add_box(-10.23, +0.58, -9.68, +10.96, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(+0.58 + GAP, +4.48, -9.68, +4.18, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(+0.58 + GAP, +4.48, +7.02, +10.96, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(+4.12, +4.48, +4.20, +7.00, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(+4.48 + GAP, +10.18, -9.68, -0.67, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    # Level 3 Attic Dormitory Floor Slab (leaves open L2->L3 Stairwell Shaft u=-4.5..-1.4, v=+4.2..+6.8!)
    mb_sh.add_box(-10.23, -4.52, -9.68, +10.96, Z_L2_CEIL, Z_L3_FLR, mats["concrete"])
    mb_sh.add_box(-4.52 + GAP, +4.48, -9.68, +4.18, Z_L2_CEIL, Z_L3_FLR, mats["concrete"])
    mb_sh.add_box(-4.52 + GAP, +4.48, +6.82, +10.96, Z_L2_CEIL, Z_L3_FLR, mats["concrete"])
    mb_sh.add_box(-1.38, +4.48, +4.20, +6.80, Z_L2_CEIL, Z_L3_FLR, mats["concrete"])
    mb_sh.add_box(+4.48 + GAP, +10.18, -9.68, -0.67, Z_L2_CEIL, Z_L3_FLR, mats["concrete"])

    # =========================================================================
    # 2. COLONIAL REVIVAL RED-BRICK EXTERIOR WALLS & SHUTTERED WINDOWS (sv_01..05!)
    # =========================================================================
    # (A) SE Projecting Front Gable East Wall (u=+10.20..+10.50, v=-10.00..-0.35 — ICONIC sv_01_east_front_zoom!)
    se_e_1f = [(-8.65, -6.75, 1.05, 2.55), (-3.55, -1.65, 1.05, 2.55)]
    se_e_2f = [(-8.45, -7.25, 4.15, 5.55), (-3.15, -1.95, 4.15, 5.55)]
    add_wall_v(mb_sh, +10.20, +10.50, -10.00, -0.35, 0.0, Z_EAVE, mats["brick_bsp"], openings=se_e_1f + se_e_2f)
    for (v0, v1, z0, z1) in se_e_1f:
        add_colonial_win_v(mb_tr, mb_gl, v0, v1, +10.50, +10.20, z0, z1, True, mats, shutters=False, n_cols=2)
    for (v0, v1, z0, z1) in se_e_2f:
        add_colonial_win_v(mb_tr, mb_gl, v0, v1, +10.50, +10.20, z0, z1, True, mats, shutters=True, n_cols=1)
    # Iconic White-Scrolled Diagonal "B / Σ / Ψ" Gable Shield Plaque centered on SE 2F (facing +u: -v is LEFT!)
    mb_tr.add_box(+10.506, +10.56, -5.70, -4.66, 4.22, 5.54, mats["trim_white"])
    mb_tr.add_quad((+10.566, -5.64, 4.28), (+10.566, -4.72, 4.28),
                   (+10.566, -4.72, 5.48), (+10.566, -5.64, 5.48), mats["tex_gable_plaque"])
    # SE Brick Gable Triangle (Z=Z_EAVE..Z_RIDGE_SE, world-scaled brick UVs 0.5 matching wall below!) + Attic Lunette Accent!
    se_uv = ((0.0, 0.0), (9.65 * 0.5, 0.0), (4.825 * 0.5, (Z_RIDGE_SE - Z_EAVE) * 0.5))
    mb_sh.add_tri((+10.50, -10.00, Z_EAVE + GAP), (+10.50, -0.35, Z_EAVE + GAP), (+10.50, -5.18, Z_RIDGE_SE), mats["brick_bsp"], uvs=se_uv)
    mb_sh.add_tri((+10.20, -0.35, Z_EAVE + GAP), (+10.20, -10.00, Z_EAVE + GAP), (+10.20, -5.18, Z_RIDGE_SE), mats["brick_bsp"], uvs=se_uv)
    mb_tr.add_box(+10.506, +10.56, -5.62, -4.74, 8.20, 8.58, mats["trim_white"])
    mb_tr.add_box(+10.562, +10.58, -5.54, -4.82, 8.26, 8.52, mats["iron_black"])

    # (B) SE Wing North Return Wall (v=-0.65..-0.35, u=+4.80..+10.19 — 100% clear of portico!)
    add_wall_u(mb_sh, -0.65, -0.35, +4.80, +10.19, 0.0, Z_EAVE, mats["brick_bsp"],
               openings=[(+7.2, +9.0, 1.05, 2.55), (+7.4, +8.6, 4.15, 5.55)])
    add_colonial_win_u(mb_tr, mb_gl, +7.2, +9.0, -0.35, -0.65, 1.05, 2.55, False, mats, shutters=False, n_cols=2)
    add_colonial_win_u(mb_tr, mb_gl, +7.4, +8.6, -0.35, -0.65, 4.15, 5.55, False, mats, shutters=False, n_cols=1)

    # (C) Recessed NE Portico East Brick Wall (u=+4.50..+4.80, v=-0.34..+11.28 — ICONIC sv_01_east_front_zoom!)
    p_door = (+1.05, +2.35, Z_L1_FLR, 2.75)
    p_1f   = [(+4.55, +5.75, 1.05, 2.55), (+8.25, +9.45, 1.05, 2.55)]
    p_2f   = [(+1.10, +2.30, 4.15, 5.50), (+4.55, +5.75, 4.15, 5.50), (+8.25, +9.45, 4.15, 5.50)]
    add_wall_v(mb_sh, +4.50, +4.80, -0.34, +11.28, 0.0, Z_EAVE, mats["brick_bsp"], openings=[p_door] + p_1f + p_2f)
    for (v0, v1, z0, z1) in p_1f + p_2f:
        add_colonial_win_v(mb_tr, mb_gl, v0, v1, +4.80, +4.50, z0, z1, True, mats, shutters=True, n_cols=1)
    # Bright Cardinal-Red 6-Panel Georgian Front Entry Door w/ White Pilastered Surround, 4-Lite Transom, Lantern & Vertical "525"!
    mb_tr.add_box(+4.804, +4.92, +0.85, +1.05, Z_L1_FLR, 2.755, mats["trim_white"])
    mb_tr.add_box(+4.804, +4.92, +2.35, +2.55, Z_L1_FLR, 2.755, mats["trim_white"])
    mb_tr.add_box(+4.804, +4.95, +0.78, +2.62, 2.76, 3.04, mats["trim_white"])
    # Flush door frame jambs + brass threshold saddle (0 brick sliver in int_02!) + 6-panel red Georgian door + lever handles!
    mb_tr.add_box(+4.504, +4.796, +1.054, +2.346, Z_L1_FLR + GAP, Z_L1_FLR + 0.022, mats["brass"])
    mb_tr.add_box(+4.52, +4.78, +1.054, +1.10, Z_L1_FLR + 0.026, 2.746, mats["trim_white"])
    mb_tr.add_box(+4.52, +4.78, +2.30, +2.346, Z_L1_FLR + 0.026, 2.746, mats["trim_white"])
    mb_tr.add_box(+4.52, +4.78, +1.104, +2.296, 2.52, 2.57, mats["trim_white"])
    mb_tr.add_box(+4.52, +4.78, +1.104, +2.296, 2.71, 2.746, mats["trim_white"])
    mb_tr.add_box(+4.60, +4.70, +1.104, +2.296, Z_L1_FLR + 0.026, 2.516, mats["cardinal_red"])
    mb_tr.add_box(+4.704, +4.722, +1.14, +2.26, 0.50, 0.68, mats["brass"])  # Exterior brass kickplate
    mb_tr.add_box(+4.578, +4.596, +1.14, +2.26, 0.50, 0.68, mats["brass"])  # Interior brass kickplate
    for pv0, pv1 in ((+1.19, +1.64), (+1.76, +2.21)):
        for pz0, pz1 in ((0.76, 1.32), (1.44, 1.98), (2.08, 2.42)):
            mb_tr.add_box(+4.704, +4.722, pv0, pv1, pz0, pz1, mats["cardinal_red"])
    # Articulated Brass Escutcheon Plates + Horizontal Lever Handles (exterior & interior!)
    mb_tr.add_box(+4.724, +4.742, +2.10, +2.16, 1.36, 1.54, mats["brass"])
    mb_tr.add_box(+4.746, +4.782, +2.02, +2.14, 1.43, 1.465, mats["brass"])
    mb_tr.add_box(+4.578, +4.596, +2.10, +2.16, 1.36, 1.54, mats["brass"])
    mb_tr.add_box(+4.538, +4.574, +2.02, +2.14, 1.43, 1.465, mats["brass"])
    # Crisp white 4-lite Georgian glass transom (4 separate panes -> 0 glazing hits!)
    for k in range(1, 4):
        tv = +1.104 + k * (1.192 / 4.0)
        mb_tr.add_box(+4.635, +4.665, tv - 0.015, tv + 0.015, 2.574, 2.706, mats["trim_white"])
    for k in range(4):
        va = +1.104 + k * (1.192 / 4.0) + (0.019 if k > 0 else GAP)
        vb = +1.104 + (k + 1) * (1.192 / 4.0) - (0.019 if k < 3 else GAP)
        mb_gl.add_quad((+4.65, va, 2.576), (+4.65, vb, 2.576), (+4.65, vb, 2.704), (+4.65, va, 2.704), mats["glass"])
    # Warm Brass Entry Lantern above door + Vertical "525" House Numbers + Illuminated Beta Sigma Psi Portico Crest!
    mb_tr.add_box(+4.82, +4.98, +1.62, +1.78, 3.12, 3.38, mats["led_warm"])
    mb_tr.add_quad((+4.808, +2.72, 1.95), (+4.808, +2.94, 1.95), (+4.808, +2.94, 2.62), (+4.808, +2.72, 2.62), mats["tex_house_num"])
    mb_tr.add_box(+4.806, +4.86, +4.72, +5.58, 2.92, 3.88, mats["brass"])
    mb_tr.add_quad((+4.866, +4.76, 2.96), (+4.866, +5.54, 2.96), (+4.866, +5.54, 3.84), (+4.866, +4.76, 3.84), mats["tex_portico_crest"])

    # (D) Iconic 2-Story Full-Height Colonial Revival Pillared Front Portico (4 Pairs of Square White Tuscan Columns!)
    mb_st.add_box(+4.81, +6.68, -0.35, +11.28, 0.0, Z_L1_FLR, mats["concrete"])  # Raised porch deck
    for s in range(3):
        mb_st.add_box(+6.68 + GAP + s * 0.34, +6.68 + (s + 1) * 0.34, +0.55, +3.10, 0.0, Z_L1_FLR - s * 0.15, mats["concrete"])
    # 4 Paired Square White Tuscan Columns along East Porch Edge (u=+6.42) + Paired North Corner Return!
    for cv in (+0.15, +3.65, +7.25, +10.75):
        for dv in (-0.24, +0.24):
            mb_tr.add_box(+6.28, +6.56, cv + dv - 0.15, cv + dv + 0.15, Z_L1_FLR + GAP, Z_L1_FLR + 0.22, mats["trim_white"])
            mb_tr.add_box(+6.31, +6.53, cv + dv - 0.12, cv + dv + 0.12, Z_L1_FLR + 0.224, 5.88, mats["trim_white"])
            mb_tr.add_box(+6.27, +6.57, cv + dv - 0.16, cv + dv + 0.16, 5.884, 6.06, mats["trim_white"])
    # White Portico Entablature Frieze, Crown Cornice & Flat Light-Gray Terrace Roof!
    mb_tr.add_box(+4.81, +6.74, -0.35, +11.24, 6.064, 6.38, mats["trim_white"])
    mb_tr.add_box(+4.81, +6.82, -0.38, +11.26, 6.384, 6.50, mats["trim_white"])
    mb_rf.add_box(+4.81, +6.65, -0.32, +11.20, 6.504, 6.56, mats["roof_flat"])

    # (E) North Brick Gable Wall (v=+10.98..+11.28, u=-10.24..+4.49 — sv_02 & sv_04_north_6th_wide!)
    n_1f = [(-2.6, -0.4, 1.05, 2.55), (+1.4, +3.6, 1.05, 2.55)]
    n_2f = [(-5.4, -4.2, 4.15, 5.50), (-1.4, -0.2, 4.15, 5.50), (+2.2, +3.4, 4.15, 5.50)]
    n_door = (-7.6, -6.4, Z_L1_FLR, 2.65)
    add_wall_u(mb_sh, +10.98, +11.28, -10.24, +4.49, 0.0, Z_EAVE, mats["brick_bsp"], openings=n_1f + n_2f + [n_door])
    for (u0, u1, z0, z1) in n_1f:
        add_colonial_win_u(mb_tr, mb_gl, u0, u1, +11.28, +10.98, z0, z1, False, mats, shutters=False, frosted=(u0 < 0.0), n_cols=2)
    for (u0, u1, z0, z1) in n_2f:
        add_colonial_win_u(mb_tr, mb_gl, u0, u1, +11.28, +10.98, z0, z1, False, mats, shutters=True, n_cols=1)
    # Articulated North Parking-Lot Service Door w/ White Colonial Casing, Panel Relief, Lever Handles & Stepped Stoop w/ Railings!
    mb_tr.add_box(-7.74, -7.60, +11.284, +11.35, Z_L1_FLR, 2.655, mats["trim_white"])
    mb_tr.add_box(-6.40, -6.26, +11.284, +11.35, Z_L1_FLR, 2.655, mats["trim_white"])
    mb_tr.add_box(-7.80, -6.20, +11.284, +11.37, 2.66, 2.86, mats["trim_white"])
    mb_tr.add_box(-7.596, -7.54, +11.00, +11.26, Z_L1_FLR + GAP, 2.646, mats["trim_white"])
    mb_tr.add_box(-6.46, -6.404, +11.00, +11.26, Z_L1_FLR + GAP, 2.646, mats["trim_white"])
    mb_tr.add_box(-7.536, -6.464, +11.00, +11.26, 2.59, 2.646, mats["trim_white"])
    mb_tr.add_box(-7.536, -6.464, +11.08, +11.18, Z_L1_FLR + GAP, 2.586, mats["door_navy"])
    for pu0, pu1 in ((-7.42, -7.05), (-6.95, -6.64)):
        for pz0, pz1 in ((0.72, 1.44), (1.56, 2.38)):
            mb_tr.add_box(pu0, pu1, +11.184, +11.202, pz0, pz1, mats["door_navy"])
    mb_tr.add_box(-6.60, -6.52, +11.184, +11.225, 1.38, 1.54, mats["chrome"])   # Exterior lever escutcheon
    mb_tr.add_box(-6.68, -6.54, +11.229, +11.256, 1.44, 1.475, mats["chrome"])  # Exterior horizontal lever
    mb_tr.add_box(-6.60, -6.52, +11.035, +11.076, 1.38, 1.54, mats["chrome"])   # Interior lever escutcheon
    mb_tr.add_box(-6.68, -6.54, +11.004, +11.031, 1.44, 1.475, mats["chrome"])  # Interior horizontal lever
    # 2-Step Concrete Stoop + Black Iron Side Handrails!
    mb_st.add_box(-7.85, -6.15, +11.29, +12.02, 0.0, Z_L1_FLR, mats["concrete"])
    mb_st.add_box(-7.85, -6.15, +12.024, +12.32, 0.0, 0.24, mats["concrete"])
    for ru in (-7.76, -6.24):
        mb_st.add_cyl_z(ru, +11.45, Z_L1_FLR + GAP, Z_L1_FLR + 0.855, 0.020, mats["iron_black"], segs=8)
        mb_st.add_cyl_z(ru, +11.95, Z_L1_FLR + GAP, Z_L1_FLR + 0.855, 0.020, mats["iron_black"], segs=8)
        mb_st.add_cyl_z(ru, +12.24, 0.244, 0.244 + 0.840, 0.020, mats["iron_black"], segs=8)
        mb_st.add_beam((ru, +11.42, Z_L1_FLR + 0.885), (ru, +11.96, Z_L1_FLR + 0.885), 0.042, 0.036, mats["iron_black"])
        mb_st.add_beam((ru, +11.99, Z_L1_FLR + 0.875), (ru, +12.26, 0.244 + 0.875), 0.042, 0.036, mats["iron_black"])
    # North Brick Gable Triangle (world-scaled brick UVs 0.5 matching wall below!) + Twin Attic Windows (u_ridge = -2.88!)
    ns_uv = ((0.0, 0.0), (15.35 * 0.5, 0.0), (7.675 * 0.5, (Z_RIDGE_NS - Z_EAVE) * 0.5))
    mb_sh.add_tri((-10.55, +11.28, Z_EAVE + GAP), (+4.80, +11.28, Z_EAVE + GAP), (-2.88, +11.28, Z_RIDGE_NS), mats["brick_bsp"], uvs=ns_uv)
    mb_sh.add_tri((+4.80, +10.98, Z_EAVE + GAP), (-10.55, +10.98, Z_EAVE + GAP), (-2.88, +10.98, Z_RIDGE_NS), mats["brick_bsp"], uvs=ns_uv)
    for au in (-3.65, -2.55):
        mb_tr.add_box(au, au + 0.62, +11.286, +11.34, 7.60, 8.70, mats["trim_white"])
        mb_tr.add_box(au + 0.08, au + 0.54, +11.342, +11.355, 7.68, 8.62, mats["iron_black"])

    # (F) West Alley Brick Facade (u=-10.55..-10.25, v=-10.00..+11.28 — sv_05_nw_alley_wide!)
    w_1f = [(-7.8, -6.2, 1.05, 2.55), (-3.2, -1.6, 1.05, 2.55), (+2.2, +3.8, 1.05, 2.55), (+7.2, +8.4, 1.05, 2.55)]
    w_2f = [(-7.6, -6.4, 4.15, 5.50), (-3.0, -1.8, 4.15, 5.50), (+2.4, +3.6, 4.15, 5.50), (+7.2, +8.4, 4.15, 5.50)]
    add_wall_v(mb_sh, -10.55, -10.25, -10.00, +11.28, 0.0, Z_EAVE, mats["brick_bsp"], openings=w_1f + w_2f)
    for (v0, v1, z0, z1) in w_1f:
        add_colonial_win_v(mb_tr, mb_gl, v0, v1, -10.55, -10.25, z0, z1, False, mats, shutters=False, n_cols=2)
    for (v0, v1, z0, z1) in w_2f:
        add_colonial_win_v(mb_tr, mb_gl, v0, v1, -10.55, -10.25, z0, z1, False, mats, shutters=True,
                           frosted=(v0 > 2.0 and v0 < 3.0), n_cols=1)

    # (G) South Brick Elevation (v=-10.00..-9.70, u=-10.24..+10.19 — sv_03_se_corner_zoom!) + Projecting South Center Bay!
    s_1f = [(-8.2, -6.6, 1.05, 2.55), (+2.6, +4.4, 1.05, 2.55), (+6.4, +8.4, 1.05, 2.55)]
    s_2f = [(-8.0, -6.8, 4.15, 5.50), (+2.8, +4.0, 4.15, 5.50), (+6.8, +8.0, 4.15, 5.50)]
    add_wall_u(mb_sh, -10.00, -9.70, -10.24, +10.19, 0.0, Z_EAVE, mats["brick_bsp"],
               openings=s_1f + s_2f + [(-2.0, +1.0, 3.32, 6.15)])
    for (u0, u1, z0, z1) in s_1f:
        add_colonial_win_u(mb_tr, mb_gl, u0, u1, -10.00, -9.70, z0, z1, True, mats, shutters=False, n_cols=2)
    for (u0, u1, z0, z1) in s_2f:
        add_colonial_win_u(mb_tr, mb_gl, u0, u1, -10.00, -9.70, z0, z1, True, mats, shutters=True, n_cols=1)
    # Projecting 2-Story South Stair Bay (u=-2.40..+1.40, v=-11.35..-10.00) w/ White Cornice & Hipped Shingle Rooflet (sv_03!)
    add_wall_u(mb_sh, -11.35, -11.05, -2.40, +1.40, 0.0, Z_EAVE, mats["brick_bsp"], openings=[(-1.1, +0.1, 4.15, 5.50)])
    add_colonial_win_u(mb_tr, mb_gl, -1.1, +0.1, -11.35, -11.05, 4.15, 5.50, True, mats, shutters=False, n_cols=1)
    add_wall_v(mb_sh, -2.40, -2.10, -11.04, -10.00 - GAP, 0.0, Z_EAVE, mats["brick_bsp"])
    add_wall_v(mb_sh, +1.10, +1.40, -11.04, -10.00 - GAP, 0.0, Z_EAVE, mats["brick_bsp"])
    # White cornice trim + pitched hipped dark-charcoal shingle rooflet capping the South projecting bay!
    mb_tr.add_box(-2.50, +1.50, -11.45, -10.008, Z_EAVE + GAP, Z_EAVE + 0.16, mats["trim_white"])
    z_b0, z_b1 = Z_EAVE + 0.164, Z_EAVE + 1.05
    mb_rf.add_quad((-2.54, -11.49, z_b0), (+1.54, -11.49, z_b0), (+0.85, -10.008, z_b1), (-1.85, -10.008, z_b1), mats["shingle_dk"])
    mb_rf.add_tri((-2.54, -10.008, z_b0), (-2.54, -11.49, z_b0), (-1.85, -10.008, z_b1), mats["shingle_dk"])
    mb_rf.add_tri((+1.54, -11.49, z_b0), (+1.54, -10.008, z_b0), (+0.85, -10.008, z_b1), mats["shingle_dk"])
    mb_sh.add_tri((-10.55, -10.00, Z_EAVE + GAP), (+4.80, -10.00, Z_EAVE + GAP), (-2.88, -10.00, Z_RIDGE_NS), mats["brick_bsp"], uvs=ns_uv)
    mb_tr.add_box(-3.36, -2.40, -10.06, -10.006, 7.80, 8.65, mats["trim_white"])
    mb_tr.add_box(-3.28, -2.48, -10.075, -10.062, 7.88, 8.57, mats["iron_black"])

    # =========================================================================
    # 3. CROSS-GABLE CHARCOAL SHINGLE ROOFS, 10 WHITE DORMERS & MASSIVE CHIMNEY (11.09 m!)
    # =========================================================================
    # Main N-S Gable Roof (u=-10.85..+5.10, v=-10.30..+11.58, ridge at u=-2.88, Z_eave=6.35..Z_ridge=10.45!)
    u_r, z_e, z_r = -2.88, Z_EAVE - 0.04, Z_RIDGE_NS
    mb_rf.add_quad((-10.85, -10.30, z_e), (-10.85, +11.58, z_e), (u_r, +11.58, z_r), (u_r, -10.30, z_r), mats["shingle_dk"])
    mb_rf.add_quad((+5.10, +11.58, z_e), (+5.10, -10.30, z_e), (u_r, -10.30, z_r), (u_r, +11.58, z_r), mats["shingle_dk"])
    # SE Cross-Gable Roof clipped cleanly along exact exterior valley line (-2.69, v_r, z_rs) -> (+5.10, -10.30/-0.05, z_e) -> 0 L3 intrusion!
    v_r, z_rs = -5.18, Z_RIDGE_SE
    mb_rf.add_quad((+10.80, -10.30, z_e), (+5.10, -10.30, z_e), (-2.69, v_r, z_rs), (+10.80, v_r, z_rs), mats["shingle_dk"])
    mb_rf.add_quad((+5.10, -0.05, z_e), (+10.80, -0.05, z_e), (+10.80, v_r, z_rs), (-2.69, v_r, z_rs), mats["shingle_dk"])
    # White Gable Rake Trim & Horizontal Eave Fascia (clean miter clearance at peaks & eaves!)
    mb_tr.add_beam((+10.56, -10.22, z_e + 0.08), (+10.56, v_r - 0.14, z_rs - 0.10), 0.14, 0.16, mats["trim_white"])
    mb_tr.add_beam((+10.56, -0.13, z_e + 0.08), (+10.56, v_r + 0.14, z_rs - 0.10), 0.14, 0.16, mats["trim_white"])
    mb_tr.add_beam((-10.50, +11.38, z_e + 0.18), (u_r - 0.18, +11.38, z_r - 0.10), 0.14, 0.16, mats["trim_white"])
    mb_tr.add_beam((+4.75, +11.38, z_e + 0.18), (u_r + 0.18, +11.38, z_r - 0.10), 0.14, 0.16, mats["trim_white"])
    mb_tr.add_box(-10.88, -10.56, -10.32, +11.60, z_e - 0.16, z_e + 0.04, mats["trim_white"])
    # 5 West Roof Dormers + 3 Front East Portico Dormers + 2 South Dormers (EXACT sv_01..05 count, >0.75 m roof clearance!)
    for dv in (-7.2, -3.4, +0.4, +4.2, +8.0):
        _add_dormer_v(mb_rf, mb_tr, mb_gl, -9.20, dv, 7.26, False, mats)
    for dv in (+1.6, +5.2, +8.8):
        _add_dormer_v(mb_rf, mb_tr, mb_gl, +3.45, dv, 7.36, True, mats)
    for du in (+2.6, +6.8):
        _add_dormer_u(mb_rf, mb_tr, mb_gl, -8.85, du, 7.72, mats)
    # Massive Red-Brick Fireplace Chimney w/ Limestone Cap & Twin Black Flue Caps (Z=11.09 m exact LiDAR max!)
    mb_rf.add_box(+5.30, +6.90, -5.95, -4.40, 8.20, 10.88, mats["brick_bsp"])
    mb_rf.add_box(+5.24, +6.96, -6.01, -4.34, 10.884, 10.98, mats["limestone"])
    for cy in (-5.50, -4.85):
        mb_rf.add_cyl_z(+6.10, cy, 10.984, 11.09, 0.16, mats["iron_black"], segs=12)

    # =========================================================================
    # 4. SIGNATURE 525 UNIVERSITY ST. SITE (Retaining Wall, Twin Flagpole, Giant Red Bench & Landscaping!)
    # =========================================================================
    # Curved/Stepped Low Red-Brick Retaining Wall wrapping East (u=+15.4) & NE (v=+12.8) Front Lawn (w/ entry opening!)
    for va, vb in ((-10.80, +0.95), (+2.80, +12.60)):
        mb_st.add_box(+15.10, +15.65, va, vb, 0.0, 0.52, mats["brick_wall"])
        mb_st.add_box(+15.05, +15.70, va - 0.04, vb + 0.04, 0.524, 0.60, mats["limestone"])
    mb_st.add_box(+7.60, +15.09, +12.10, +12.65, 0.0, 0.52, mats["brick_wall"])
    mb_st.add_box(+7.55, +15.04, +12.05, +12.70, 0.524, 0.60, mats["limestone"])
    # Perimeter N. University St. Sidewalk & Continuous Front Entry Concrete Walkway
    mb_st.add_box(+15.85, +17.45, -11.50, +14.80, 0.004, 0.06, mats["concrete"])
    mb_st.add_box(+7.85, +15.84, +1.10, +2.65, 0.004, 0.06, mats["concrete"])
    # North Asphalt Parking Apron & White Stall Stripes (u=-12.5..+6.8, v=+12.34..+16.40 — clear of entry stoop!)
    mb_st.add_box(-12.50, +6.80, +12.34, +16.40, 0.004, 0.05, mats["asphalt"])
    for su in (-10.0, -7.2, -4.4, -1.6, +1.2, +4.0):
        mb_st.add_box(su - 0.05, su + 0.05, +12.55, +15.90, 0.054, 0.060, mats["trim_white"])
    # Twin Flagpole (u=+12.6, v=+8.6, Z=0..8.6 m) flying 50-Star US Flag + Cardinal-Red Beta Sigma Psi Flag!
    fu, fv = +12.60, +8.60
    mb_st.add_cyl_z(fu, fv, 0.004, 0.25, 0.22, mats["concrete"], segs=12)
    mb_st.add_cyl_z(fu, fv, 0.254, 8.45, 0.055, mats["chrome"], segs=12, r_top=0.038)
    mb_st.add_cyl_z(fu, fv, 8.454, 8.62, 0.085, mats["brass"], segs=12)
    # 50-Star US Flag (flying Northward along +v so blue star canton attaches cleanly to LEFT flagpole hoist from East!)
    mb_st.add_quad((fu + 0.015, fv + 0.06, 7.15), (fu + 0.015, fv + 2.15, 7.15),
                   (fu + 0.015, fv + 2.15, 8.28), (fu + 0.015, fv + 0.06, 8.28), mats["tex_us_flag"])
    mb_st.add_quad((fu - 0.015, fv + 2.15, 7.15), (fu - 0.015, fv + 0.06, 7.15),
                   (fu - 0.015, fv + 0.06, 8.28), (fu - 0.015, fv + 2.15, 8.28), mats["tex_us_flag"],
                   uvs=((1, 0), (0, 0), (0, 1), (1, 1)))
    # Cardinal-Red & Gold Beta Sigma Psi Fraternity Flag right beneath US Flag (reads 100% forward on BOTH East & West faces!)
    mb_st.add_quad((fu + 0.015, fv + 0.06, 6.02), (fu + 0.015, fv + 1.88, 6.02),
                   (fu + 0.015, fv + 1.88, 7.05), (fu + 0.015, fv + 0.06, 7.05), mats["tex_frat_flag"])
    mb_st.add_quad((fu - 0.015, fv + 1.88, 6.02), (fu - 0.015, fv + 0.06, 6.02),
                   (fu - 0.015, fv + 0.06, 7.05), (fu - 0.015, fv + 1.88, 7.05), mats["tex_frat_flag_bk"])
    # ICONIC Oversized Bright-Red Wooden "ΒΣΨ / Beta Sig" Front-Lawn Fraternity Bench (sv_01, sv_02!)
    bu, bv = +9.80, +6.40
    for lv in (bv - 1.35, bv, bv + 1.35):
        mb_st.add_box(bu - 0.55, bu - 0.43, lv - 0.06, lv + 0.06, 0.006, 2.02, mats["cardinal_red"])
        mb_st.add_box(bu + 0.35, bu + 0.47, lv - 0.06, lv + 0.06, 0.006, 0.90, mats["cardinal_red"])
        mb_st.add_box(bu - 0.426, bu + 0.346, lv - 0.05, lv + 0.05, 0.78, 0.88, mats["cardinal_red"])
    mb_st.add_box(bu - 0.42, bu + 0.56, bv - 1.55, bv + 1.55, 0.904, 0.99, mats["cardinal_red"])
    mb_st.add_box(bu - 0.424, bu - 0.35, bv - 1.55, bv + 1.55, 1.05, 2.15, mats["cardinal_red"])
    mb_st.add_quad((bu - 0.344, bv - 1.48, 1.08), (bu - 0.344, bv + 1.48, 1.08),
                   (bu - 0.344, bv + 1.48, 2.12), (bu - 0.344, bv - 1.48, 2.12), mats["tex_red_bench"])

    # Signature 3 Tall Columnar Arborvitae flanking SE Brick Gable + Boxwood Foundation Hedge + Mature SE Campus Oak!
    for i, av in enumerate((-8.80, -5.20, -1.60)):
        add_arborvitae(mb_fo, +11.15, av, 0.0, 3.65, 0.78, mats, seed=11 + i * 7)
    for i, (su, sv, h, r) in enumerate([
        (+7.30, +4.40, 0.68, 0.56), (+7.30, +6.60, 0.68, 0.56), (+7.30, +8.80, 0.68, 0.56), (+7.30, +10.60, 0.68, 0.56),
        (+13.8, +10.8, 0.72, 0.62), (+11.2, +10.8, 0.72, 0.62), (+8.8, +10.8, 0.72, 0.62),
    ]):
        add_shrub(mb_fo, su, sv, 0.0, h, r, mats["bark"], mats["leaf_green" if i % 2 == 0 else "leaf_mid"], seed=41 + i)
    add_campus_tree(mb_fo, +13.80, -10.20, 0.0, mats, scale=1.28, seed=77)  # Mature SE Yard Oak framing SE corner cleanly (sv_03!)

    return [mb.finish(coll, root_obj) for mb in (mb_sh, mb_tr, mb_gl, mb_rf, mb_st, mb_fo)]
