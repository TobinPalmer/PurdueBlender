"""NW Commons Pavilion (1F & 2F) + Central 1F Link Bridge Interiors (r02 Polish) for Rank 221: Zeta Beta Tau."""
from zbt_core import (
    GAP, U_NW_MIN, U_NW_MAX, V_NW_MIN, V_NW_MAX,
    Z_P1_FLR, Z_P1_CEIL, Z_P2_FLR, Z_P_EAVE,
    U_LK_MIN, U_LK_MAX, V_LK_MIN, V_LK_MAX,
    MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_swivel_chair, add_invisible_area_light,
)

WT = 0.28


def _add_liner_and_base(mb, u0, u1, v0, v1, z0, z1, mats, wall_mat="drywall",
                        ops_s=None, ops_n=None, ops_w=None, ops_e=None,
                        base_cut_s=None, base_cut_n=None, base_cut_w=None, base_cut_e=None):
    """Interior drywall/tile liner & continuous white baseboards clear of openings, corners & interior partitions."""
    t = 0.022
    m = mats[wall_mat]
    zb = z0 + 0.022
    if ops_s is not None:
        add_wall_u(mb, v0, v0 + t, u0, u1, z0, z1, m, openings=ops_s)
        add_wall_u(mb, v0 + t + GAP, v0 + t + 0.018, u0 + 0.052, u1 - 0.052, zb, zb + 0.11, mats["trim_white"],
                   openings=ops_s + (base_cut_s or []))
    if ops_n is not None:
        add_wall_u(mb, v1 - t, v1, u0, u1, z0, z1, m, openings=ops_n)
        add_wall_u(mb, v1 - t - 0.018, v1 - t - GAP, u0 + 0.052, u1 - 0.052, zb, zb + 0.11, mats["trim_white"],
                   openings=ops_n + (base_cut_n or []))
    if ops_w is not None:
        add_wall_v(mb, u0, u0 + t, v0 + t + GAP, v1 - t - GAP, z0, z1, m, openings=ops_w)
        add_wall_v(mb, u0 + t + GAP, u0 + t + 0.018, v0 + 0.052, v1 - 0.052, zb, zb + 0.11, mats["trim_white"],
                   openings=ops_w + (base_cut_w or []))
    if ops_e is not None:
        add_wall_v(mb, u1 - t, u1, v0 + t + GAP, v1 - t - GAP, z0, z1, m, openings=ops_e)
        add_wall_v(mb, u1 - t - 0.018, u1 - t - GAP, v0 + 0.052, v1 - 0.052, zb, zb + 0.11, mats["trim_white"],
                   openings=ops_e + (base_cut_e or []))


def _add_part_trim_v(mb, u0, u1, v0, v1, z0, doors, mats):
    """Baseboards & proud walnut doorway casings on BOTH outer faces of a V-running interior partition wall."""
    zb = z0 + 0.022
    add_wall_v(mb, u0 - 0.018, u0 - GAP, v0 + 0.02, v1 - 0.02, zb, zb + 0.11, mats["trim_white"], openings=doors)
    add_wall_v(mb, u1 + GAP, u1 + 0.018, v0 + 0.02, v1 - 0.02, zb, zb + 0.11, mats["trim_white"], openings=doors)
    for d0, d1, dz0, dz1 in doors:
        for xu0, xu1 in ((u0 - 0.020, u0 - GAP), (u1 + GAP, u1 + 0.020)):
            mb.add_box(xu0, xu1, d0 - 0.08, d1 + 0.08, dz1 + GAP, dz1 + 0.08, mats["walnut"])
            mb.add_box(xu0, xu1, d0 - 0.08, d0 - GAP, zb + 0.114, dz1, mats["walnut"])
            mb.add_box(xu0, xu1, d1 + GAP, d1 + 0.08, zb + 0.114, dz1, mats["walnut"])


def _add_part_trim_u(mb, v0, v1, u0, u1, z0, doors, mats):
    """Baseboards & proud walnut doorway casings on BOTH outer faces of a U-running interior partition wall."""
    zb = z0 + 0.022
    add_wall_u(mb, v0 - 0.018, v0 - GAP, u0 + 0.02, u1 - 0.02, zb, zb + 0.11, mats["trim_white"], openings=doors)
    add_wall_u(mb, v1 + GAP, v1 + 0.018, u0 + 0.02, u1 - 0.02, zb, zb + 0.11, mats["trim_white"], openings=doors)
    for d0, d1, dz0, dz1 in doors:
        for xv0, xv1 in ((v0 - 0.020, v0 - GAP), (v1 + GAP, v1 + 0.020)):
            mb.add_box(d0 - 0.08, d1 + 0.08, xv0, xv1, dz1 + GAP, dz1 + 0.08, mats["walnut"])
            mb.add_box(d0 - 0.08, d0 - GAP, xv0, xv1, zb + 0.114, dz1, mats["walnut"])
            mb.add_box(d1 + GAP, d1 + 0.08, xv0, xv1, zb + 0.114, dz1, mats["walnut"])


def _add_ceiling_drum(mb, cu, cv, z_ceil, mats, r=0.22):
    mb.add_cyl_z(cu, cv, z_ceil - 0.028, z_ceil - GAP, r + 0.02, mats["brass"], segs=16)
    mb.add_cyl_z(cu, cv, z_ceil - 0.072, z_ceil - 0.032, r, mats["led_warm"], segs=16)


def _add_sofa(mb, u0, u1, v0, v1, z0, facing, mat_fab, mat_wood, pillow_mats=None):
    """Beveled leather/fabric fraternity lounge sofa w/ optional soft tilted square throw pillows."""
    for xu in (u0 + 0.07, u1 - 0.07):
        for xv in (v0 + 0.07, v1 - 0.07):
            mb.add_cyl_z(xu, xv, z0 + GAP, z0 + 0.12, 0.028, mat_wood, segs=8)
    mb.add_bevel_box(u0, u1, v0, v1, z0 + 0.124, z0 + 0.30, mat_fab, 0.025)
    if facing in ("+u", "-u"):
        bw = 0.24
        bu0, bu1 = (u0, u0 + bw) if facing == "+u" else (u1 - bw, u1)
        su0, su1 = (u0 + bw + GAP, u1 - 0.04) if facing == "+u" else (u0 + 0.04, u1 - bw - GAP)
        mb.add_bevel_box(bu0, bu1, v0 + 0.02, v1 - 0.02, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(su0, su1, v0, v0 + 0.18, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(su0, su1, v1 - 0.18, v1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(su0, su1, v0 + 0.19, v1 - 0.19, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mats:
            px = (su0 + 0.11) if facing == "+u" else (su1 - 0.11)
            for py, pm in ((v0 + 0.38, pillow_mats[0]), (v1 - 0.38, pillow_mats[1])):
                mb.add_bevel_box(px - 0.07, px + 0.07, py - 0.16, py + 0.16, z0 + 0.466, z0 + 0.74, pm, 0.035)
    else:
        bw = 0.24
        bv0, bv1 = (v0, v0 + bw) if facing == "+v" else (v1 - bw, v1)
        sv0, sv1 = (v0 + bw + GAP, v1 - 0.04) if facing == "+v" else (v0 + 0.04, v1 - bw - GAP)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.02, bv0, bv1, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(u0, u0 + 0.18, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(u1 - 0.18, u1, sv0, sv1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(u0 + 0.19, u1 - 0.19, sv0, sv1, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mats:
            py = (sv0 + 0.11) if facing == "+v" else (sv1 - 0.11)
            for px, pm in ((u0 + 0.38, pillow_mats[0]), (u1 - 0.38, pillow_mats[1])):
                mb.add_bevel_box(px - 0.16, px + 0.16, py - 0.07, py + 0.07, z0 + 0.466, z0 + 0.74, pm, 0.035)


def build_int_pavilion(coll, root_obj, mats):
    mb_w = MeshBuilder("ZBT_Int_Pavilion_Walls")
    mb_f = MeshBuilder("ZBT_Int_Pavilion_Furn")
    mb_l = MeshBuilder("ZBT_Int_Link_Interiors")

    ui0, ui1 = U_NW_MIN + WT + GAP, U_NW_MAX - WT - GAP
    vi0, vi1 = V_NW_MIN + WT + GAP, V_NW_MAX - WT - GAP

    # =========================================================================
    # 1. NW PAVILION 1F SHELL LINERS, SEALED PARTITIONS & FLOORS (Z=0.02..3.12 m)
    # =========================================================================
    nw1_ops = [(-5.25, -3.45, 0.62, 2.82), (-3.05, -1.25, 0.62, 2.82), (+0.55, +1.55, 0.62, 2.86),
               (+1.70, +3.50, 0.02, 2.86), (+3.65, +4.65, 0.62, 2.86),
               (+6.45, +8.25, 0.62, 2.82), (+8.65, +10.45, 0.62, 2.82)]
    se1_ops = [(-5.20, -2.20, 0.88, 2.74), (+1.40, +4.40, 0.02, 2.84), (+8.30, +10.50, 0.88, 2.74)]
    sw1_ops = [(4.60, 7.60, 0.88, 2.74), (10.50, 13.50, 0.88, 2.74), (16.40, 19.40, 0.88, 2.74)]
    ne1_ops = [(10.50, 13.50, 0.88, 2.74), (16.40, 19.40, 0.88, 2.74)]
    # Cut baseboards cleanly at interior partition junctions so partitions seal tight to outer liners (0 daylight slivers!)
    _add_liner_and_base(mb_w, ui0, ui1, vi0, vi1, Z_P1_FLR + GAP, Z_P1_CEIL - GAP, mats,
                        ops_s=se1_ops, ops_n=nw1_ops, ops_w=sw1_ops, ops_e=ne1_ops,
                        base_cut_n=[(-0.48, -0.28, 0.0, 0.30), (+5.53, +5.73, 0.0, 0.30)],
                        base_cut_s=[(+5.53, +5.73, 0.0, 0.30)],
                        base_cut_w=[(+7.65, +7.85, 0.0, 0.30)])
    # 1F Wood Floor overlays in West Parlor & East Billiards Lounge (Foyer stays terrazzo!)
    mb_w.add_box(ui0 + 0.03, -0.46, +7.83, vi1 - 0.03, Z_P1_FLR + GAP, Z_P1_FLR + 0.014, mats["wood_floor"])
    mb_w.add_box(+5.71, ui1 - 0.03, vi0 + 0.03, vi1 - 0.03, Z_P1_FLR + GAP, Z_P1_FLR + 0.014, mats["wood_floor"])
    # 1F Ceiling plaster (leaving open SW stairwell shaft U=-6.08..-3.12, V=+3.26..+7.68!)
    mb_w.add_box(-3.08, ui1 - 0.03, vi0 + 0.03, vi1 - 0.03, Z_P1_CEIL - 0.024, Z_P1_CEIL - GAP, mats["ceil_white"])
    mb_w.add_box(ui0 + 0.03, -3.10, +7.72, vi1 - 0.03, Z_P1_CEIL - 0.024, Z_P1_CEIL - GAP, mats["ceil_white"])
    mb_w.add_box(-3.145, -3.105, vi0 + 0.03, +7.65, Z_P1_CEIL, Z_P2_FLR, mats["drywall"])
    mb_w.add_box(ui0 + 0.03, -3.15, +7.655, +7.695, Z_P1_CEIL, Z_P2_FLR, mats["drywall"])

    # Sealed 1F Partitions (zero vertical daylight slivers in int_02!) + Continuous Baseboards & Walnut Door Casings!
    w_doors = [(9.20, 11.40, Z_P1_FLR, 2.52), (17.50, 19.30, Z_P1_FLR, 2.52)]
    e_doors = [(10.20, 12.20, Z_P1_FLR, 2.52), (17.50, 19.30, Z_P1_FLR, 2.52)]
    add_wall_u(mb_w, +7.68, +7.82, ui0 + 0.026, -0.31, Z_P1_FLR + 0.022, Z_P1_CEIL - 0.03, mats["drywall"])
    add_wall_v(mb_w, -0.45, -0.31, +7.824, vi1 - 0.026, Z_P1_FLR + 0.022, Z_P1_CEIL - 0.03, mats["drywall"], openings=w_doors)
    add_wall_v(mb_w, +5.56, +5.70, vi0 + 0.026, vi1 - 0.026, Z_P1_FLR + 0.022, Z_P1_CEIL - 0.03, mats["drywall"], openings=e_doors)
    _add_part_trim_v(mb_w, -0.45, -0.31, +7.85, vi1 - 0.055, Z_P1_FLR, w_doors, mats)
    _add_part_trim_v(mb_w, +5.56, +5.70, vi0 + 0.055, vi1 - 0.055, Z_P1_FLR, e_doors, mats)
    add_wall_u(mb_w, +7.824, +7.842, ui0 + 0.055, -0.475, Z_P1_FLR + 0.022, Z_P1_FLR + 0.132, mats["trim_white"])

    # --- 1F ENTRY FOYER, ARTICULATED TROPHY CASE & MAIN OAK STAIRCASE (int_01) ---
    mb_f.add_box(+1.65, +3.55, +20.12, +20.66, Z_P1_FLR + GAP, 0.14, mats["limestone"])
    mb_f.add_box(+1.70, +3.50, +18.30, +19.85, Z_P1_FLR + GAP, Z_P1_FLR + 0.014, mats["rug_navy"])
    # Illuminated Walnut & Brass Trophy Case w/ Articulated 4-Door Shaker Base + Brass Pulls!
    mb_f.add_box(+5.06, +5.53, +12.84, +16.56, Z_P1_FLR + GAP, 0.10, mats["walnut"])
    mb_f.add_box(+5.02, +5.53, +12.80, +16.60, 0.104, 0.72, mats["walnut"])
    for k in range(4):
        dv0 = 12.88 + k * 0.91
        mb_f.add_box(+4.996, +5.016, dv0, dv0 + 0.84, 0.15, 0.67, mats["oak"])
        mb_f.add_box(+4.974, +4.992, dv0 + 0.40, dv0 + 0.44, 0.44, 0.60, mats["brass"])
    mb_f.add_box(+5.47, +5.53, +12.80, +16.60, 0.724, 2.42, mats["zbt_navy"])
    mb_f.add_box(+5.02, +5.53, +12.80, +16.60, 2.424, 2.52, mats["walnut"])
    for vy in (+12.80, +16.52):
        mb_f.add_box(+5.02, +5.46, vy, vy + 0.08, 0.724, 2.42, mats["walnut"])
    for zs in (1.18, 1.62, 2.04):
        mb_f.add_box(+5.08, +5.45, +12.90, +16.50, zs, zs + 0.022, mats["oak"])
        for ty in (+13.45, +14.25, +15.05, +15.85):
            mb_f.add_cyl_z(+5.26, ty, zs + 0.026, zs + 0.09, 0.065, mats["walnut"], segs=10)
            mb_f.add_cyl_z(+5.26, ty, zs + 0.094, zs + 0.28, 0.032, mats["brass"], segs=12, r_top=0.072)
    # Framed ZBT Entry Plaque & 2025-26 Chapter Composite cleanly on solid West Foyer wall (clear of doorways!)
    mb_f.add_box(-0.30, -0.25, +11.55, +13.30, 1.22, 2.38, mats["walnut"])
    mb_f.add_quad_uv((-0.245, +11.62, 1.29), (-0.245, +13.23, 1.29),
                     (-0.245, +13.23, 2.31), (-0.245, +11.62, 2.31), mats["tex_entry"])
    mb_f.add_box(-0.30, -0.25, +13.65, +16.25, 1.22, 2.42, mats["walnut"])
    mb_f.add_quad_uv((-0.245, +13.73, 1.29), (-0.245, +16.17, 1.29),
                     (-0.245, +16.17, 2.35), (-0.245, +13.73, 2.35), mats["tex_composite"])
    # Round Center Foyer Pedestal Table w/ Brass Lamp
    mb_f.add_cyl_z(+2.60, +13.60, Z_P1_FLR + GAP, 0.78, 0.14, mats["walnut"], segs=12)
    mb_f.add_cyl_z(+2.60, +13.60, 0.784, 0.83, 0.62, mats["walnut"], segs=24)
    mb_f.add_cyl_z(+2.60, +13.60, 0.834, 1.18, 0.09, mats["brass"], segs=14, r_top=0.05)
    mb_f.add_cyl_z(+2.60, +13.60, 1.184, 1.44, 0.22, mats["fabric_cream"], segs=18, r_top=0.16)
    for fc_u, fc_v in ((+2.60, +16.8), (+2.60, +11.2), (+2.60, +6.2)):
        _add_ceiling_drum(mb_f, fc_u, fc_v, Z_P1_CEIL - 0.026, mats, r=0.24)

    # Grounded Wide Oak & Brass Main Staircase rising from Foyer to 2F Great Hall + 2F Guardrails on BOTH Open Sides!
    for st in range(16):
        zs = Z_P1_FLR + 0.01 + st * 0.200
        us = -1.60 - st * 0.265
        if us < -5.85:
            break
        mb_f.add_box(us - 0.26, us, +4.40, +6.40, zs, zs + 0.045, mats["oak"])
        mb_f.add_box(us - 0.04, us, +4.40, +6.40, max(Z_P1_FLR + GAP, zs - 0.155), zs - GAP, mats["trim_white"])
        if st % 2 == 0:
            mb_f.add_cyl_z(us - 0.13, +6.32, zs + 0.05, zs + 0.96, 0.016, mats["brass"], segs=8)
            mb_f.add_cyl_z(us - 0.13, +4.48, zs + 0.05, zs + 0.96, 0.016, mats["brass"], segs=8)
    # 2F Guardrail on North Great-Hall Side (V=+7.78) AND East Kitchen Side (U=-3.08, int_05 / plan_02!)
    for gu in [-5.80 + k * 0.42 for k in range(7)]:
        mb_f.add_cyl_z(gu, +7.78, Z_P2_FLR + GAP, Z_P2_FLR + 0.98, 0.018, mats["brass"], segs=8)
    mb_f.add_box(-5.90, -3.14, +7.74, +7.84, Z_P2_FLR + 0.984, Z_P2_FLR + 1.05, mats["walnut"])
    for gv in [+3.55 + k * 0.44 for k in range(10)]:
        mb_f.add_cyl_z(-3.08, gv, Z_P2_FLR + 0.02, Z_P2_FLR + 0.98, 0.018, mats["brass"], segs=8)
    mb_f.add_box(-3.13, -3.03, +3.38, +7.71, Z_P2_FLR + 0.984, Z_P2_FLR + 1.05, mats["walnut"])

    # --- WEST 1F FORMAL FIREPLACE PARLOR & UPRIGHT PIANO (int_02) ---
    mb_f.add_box(-5.10, -1.50, +12.20, +17.40, Z_P1_FLR + 0.018, Z_P1_FLR + 0.030, mats["rug_navy"])
    mb_f.add_box(-1.24, -0.47, +13.00, +16.40, Z_P1_FLR + 0.018, 0.18, mats["limestone"])
    mb_f.add_box(-1.08, -0.47, +13.20, +14.02, 0.184, 1.34, mats["stone_hearth"])
    mb_f.add_box(-1.08, -0.47, +15.38, +16.20, 0.184, 1.34, mats["stone_hearth"])
    mb_f.add_box(-1.08, -0.47, +13.20, +16.20, 1.344, Z_P1_CEIL - 0.03, mats["stone_hearth"])
    mb_f.add_box(-1.20, -1.084, +13.08, +16.32, 1.36, 1.46, mats["walnut"])
    mb_f.add_box(-0.98, -0.54, +14.12, +15.28, 0.188, 0.28, mats["hearth_glow"])
    mb_f.add_cyl_v(-0.78, +14.22, +15.18, 0.35, 0.072, mats["bark"], segs=8)
    mb_f.add_cyl_v(-0.72, +14.32, +15.08, 0.46, 0.060, mats["bark"], segs=8)
    mb_f.add_box(-1.05, -1.03, +14.08, +15.32, 0.188, 0.22, mats["iron_black"])
    mb_f.add_box(-1.05, -1.03, +14.08, +15.32, 1.15, 1.18, mats["iron_black"])
    for gy in [14.10 + k * 0.15 for k in range(9)]:
        mb_f.add_cyl_z(-1.04, gy, 0.224, 1.146, 0.008, mats["iron_black"], segs=6)
    mb_f.add_box(-1.14, -1.09, +14.05, +15.35, 1.56, 2.66, mats["walnut"])
    mb_f.add_quad_uv((-1.145, +15.28, 1.63), (-1.145, +14.12, 1.63),
                     (-1.145, +14.12, 2.59), (-1.145, +15.28, 2.59), mats["tex_credo"])
    # Cognac Leather & Royal-Blue Sofas w/ Soft Throw Pillows + Dressed Walnut Coffee Table!
    pm_par = (mats["zbt_gold_fab"], mats["fabric_cream"])
    _add_sofa(mb_f, -4.90, -3.95, +13.30, +16.10, Z_P1_FLR + 0.032, "+u", mats["leather_brn"], mats["walnut"], pm_par)
    _add_sofa(mb_f, -3.80, -1.70, +16.65, +17.60, Z_P1_FLR + 0.032, "-v", mats["zbt_royal"], mats["walnut"], pm_par)
    _add_sofa(mb_f, -3.80, -1.70, +11.80, +12.75, Z_P1_FLR + 0.032, "+v", mats["zbt_royal"], mats["walnut"], pm_par)
    mb_f.add_box(-3.35, -2.25, +14.05, +15.35, 0.44, 0.49, mats["walnut"])
    for lu in (-3.25, -2.35):
        for lv in (+14.15, +15.25):
            mb_f.add_cyl_z(lu, lv, Z_P1_FLR + 0.034, 0.436, 0.028, mats["walnut"], segs=8)
    # Coffee-table hardcover books, brass serving tray & ceramic mugs!
    mb_f.add_box(-3.08, -2.74, +14.78, +15.14, 0.494, 0.532, mats["zbt_navy"])
    mb_f.add_box(-3.06, -2.76, +14.80, +15.12, 0.536, 0.562, mats["zbt_gold_fab"])
    mb_f.add_box(-2.72, -2.38, +14.24, +14.66, 0.494, 0.514, mats["brass"])
    mb_f.add_cyl_z(-2.60, +14.38, 0.518, 0.61, 0.042, mats["porcelain"], segs=12)
    mb_f.add_cyl_z(-2.48, +14.52, 0.518, 0.61, 0.042, mats["porcelain"], segs=12)
    # Upright Mahogany Piano & Bench w/ readable "HAIL PURDUE!" Sheet Music
    mb_f.add_box(-5.82, -5.22, +8.80, +10.45, Z_P1_FLR + 0.018, 1.24, mats["walnut"])
    mb_f.add_box(-5.21, -4.92, +8.82, +10.43, 0.68, 0.78, mats["walnut"])
    mb_f.add_box(-5.18, -4.95, +8.90, +10.35, 0.784, 0.815, mats["porcelain"])
    mb_f.add_quad_uv((-5.20, +9.28, 0.90), (-5.20, +9.98, 0.90),
                     (-5.20, +9.98, 1.20), (-5.20, +9.28, 1.20), mats["tex_sheet"])
    mb_f.add_box(-4.68, -4.22, +9.25, +10.05, 0.44, 0.49, mats["walnut"])
    for bu in (-4.62, -4.28):
        for bv in (+9.30, +10.00):
            mb_f.add_cyl_z(bu, bv, Z_P1_FLR + 0.018, 0.436, 0.022, mats["walnut"], segs=8)
    for pu, pv in ((-3.20, +14.70), (-3.20, +10.00), (-3.20, +18.80)):
        _add_ceiling_drum(mb_f, pu, pv, Z_P1_CEIL - 0.026, mats, r=0.22)

    # --- EAST 1F BILLIARDS & GAME DAY REC LOUNGE (int_03) ---
    mb_f.add_box(+6.60, +10.50, +11.60, +16.40, Z_P1_FLR + 0.018, Z_P1_FLR + 0.030, mats["rug_stone"])
    # Regulation Walnut & Royal-Blue Felt Billiards Table w/ Raised Cushion Rails, 6 Dark Pockets & Cue Sticks!
    bu0, bu1, bv0, bv1 = +7.45, +9.65, +12.60, +15.40
    for lu in (bu0 + 0.16, bu1 - 0.16):
        for lv in (bv0 + 0.16, bv1 - 0.16):
            mb_f.add_cyl_z(lu, lv, Z_P1_FLR + 0.034, 0.64, 0.075, mats["walnut"], segs=12)
    mb_f.add_box(bu0, bu1, bv0, bv1, 0.644, 0.78, mats["walnut"])
    mb_f.add_box(bu0 + 0.12, bu1 - 0.12, bv0 + 0.12, bv1 - 0.12, 0.784, 0.815, mats["zbt_royal"])
    # 4 Raised Walnut Cushion Rails cleanly outside felt + 6 Dark Pockets!
    mb_f.add_box(bu0 + 0.12, bu1 - 0.12, bv0, bv0 + 0.114, 0.784, 0.858, mats["walnut"])
    mb_f.add_box(bu0 + 0.12, bu1 - 0.12, bv1 - 0.114, bv1, 0.784, 0.858, mats["walnut"])
    for sx0, sx1 in ((bu0, bu0 + 0.114), (bu1 - 0.114, bu1)):
        mb_f.add_box(sx0, sx1, bv0 + 0.12, 13.92, 0.784, 0.858, mats["walnut"])
        mb_f.add_box(sx0, sx1, 14.08, bv1 - 0.12, 0.784, 0.858, mats["walnut"])
    for pku, pkv in ((bu0+0.06, bv0+0.06), (bu1-0.06, bv0+0.06), (bu0+0.06, bv1-0.06), (bu1-0.06, bv1-0.06),
                     (bu0+0.06, 14.00), (bu1-0.06, 14.00)):
        mb_f.add_cyl_z(pku, pkv, 0.784, 0.862, 0.052, mats["iron_black"], segs=12)
    # 3D Spherical Racked Billiard Balls + Cue Ball + 3-Shade Overhead Pendant
    ball_cols = [mats["zbt_gold_fab"], mats["cardinal"], mats["zbt_navy"], mats["hoop_orange"], mats["emerald_glass"]]
    idx = 0
    for row in range(4):
        for col in range(row + 1):
            mb_f.add_sphere(8.55 + (col - row * 0.5) * 0.068, 14.55 + row * 0.060, 0.848, 0.030, ball_cols[idx % len(ball_cols)])
            idx += 1
    mb_f.add_sphere(8.55, 13.35, 0.848, 0.030, mats["porcelain"])
    mb_f.add_cyl_v(bu0 + 0.055, bv0 + 0.35, bv1 - 0.35, 0.878, 0.014, mats["oak"], segs=8)
    mb_f.add_cyl_v(8.55, 13.10, 14.90, 2.08, 0.020, mats["brass"], segs=10)
    for pv in (13.30, 14.00, 14.70):
        mb_f.add_cyl_z(8.55, pv, 2.106, Z_P1_CEIL - 0.028, 0.012, mats["brass"], segs=8)
        mb_f.add_cyl_z(8.55, pv, 1.90, 2.054, 0.21, mats["emerald_glass"], segs=20, r_top=0.06)
        mb_f.add_sphere(8.55, pv, 1.855, 0.038, mats["led_warm"])
    # Walnut 4-Cue Wall Rack + 4 Vertical Cues on West Wall behind Billiards Table!
    mb_f.add_box(+5.72, +5.82, +13.10, +14.70, 0.88, 0.96, mats["walnut"])
    mb_f.add_box(+5.72, +5.82, +13.10, +14.70, 2.18, 2.26, mats["walnut"])
    for cy in (13.35, 13.72, 14.08, 14.45):
        mb_f.add_cyl_z(+5.77, cy, 0.964, 2.176, 0.014, mats["oak"], segs=8, r_top=0.009)
    # Articulated Walnut & Oak Shaker TV Media Console + "WELCOME TO ZBT" TV + Charcoal Sectional!
    mb_f.add_box(+5.75, +6.20, +6.04, +8.96, Z_P1_FLR + 0.018, 0.10, mats["walnut"])
    mb_f.add_box(+5.73, +6.24, +6.00, +9.00, 0.104, 0.62, mats["walnut"])
    for dv0, dv1 in ((+6.06, +6.72), (+6.78, +7.44), (+7.56, +8.22), (+8.28, +8.94)):
        mb_f.add_box(+6.244, +6.264, dv0, dv1, 0.14, 0.57, mats["oak"])
        mb_f.add_box(+6.268, +6.286, 0.5*(dv0+dv1)-0.012, 0.5*(dv0+dv1)+0.012, 0.36, 0.50, mats["brass"])
    mb_f.add_box(+5.73, +5.80, +6.45, +8.55, 1.06, 2.28, mats["iron_black"])
    mb_f.add_quad_uv((+5.806, +6.52, 1.12), (+5.806, +8.48, 1.12),
                     (+5.806, +8.48, 2.22), (+5.806, +6.52, 2.22), mats["tex_tv"])
    _add_sofa(mb_f, +8.75, +9.75, +6.00, +9.10, Z_P1_FLR + 0.018, "-u", mats["charcoal_fab"], mats["walnut"], pm_par)
    _add_sofa(mb_f, +6.80, +8.70, +4.75, +5.70, Z_P1_FLR + 0.018, "+v", mats["charcoal_fab"], mats["walnut"], pm_par)
    mb_f.add_box(+7.20, +8.25, +6.75, +8.35, 0.44, 0.49, mats["oak"])
    for lu in (+7.30, +8.15):
        for lv in (+6.85, +8.25):
            mb_f.add_cyl_z(lu, lv, Z_P1_FLR + 0.018, 0.436, 0.028, mats["iron_black"], segs=8)
    for eu, ev in ((+8.55, +7.50), (+8.55, +18.20)):
        _add_ceiling_drum(mb_f, eu, ev, Z_P1_CEIL - 0.026, mats, r=0.22)

    # =========================================================================
    # 2. NW PAVILION 2F: VAULTED SKYLIGHT GRAND CHAPTER & DINING HALL + KITCHEN (Z=3.24..8.15 m)
    # =========================================================================
    nw2_ops = [(-5.40, -3.45, 3.82, 6.18), (-3.10, -1.15, 3.82, 6.18), (+0.35, +2.30, 3.82, 6.18),
               (+2.95, +4.90, 3.82, 6.18), (+6.35, +8.30, 3.82, 6.18), (+8.65, +10.60, 3.82, 6.18)]
    sw2_ops = [(4.05, 5.95, 3.82, 6.18), (6.30, 8.20, 3.82, 6.18), (9.75, 11.65, 3.82, 6.18),
               (12.00, 13.90, 3.82, 6.18), (15.75, 17.65, 3.82, 6.18), (18.00, 19.90, 3.82, 6.18)]
    ne2_ops = [(4.85, 6.05, 3.26, 5.42), (9.75, 11.65, 3.82, 6.18), (12.00, 13.90, 3.82, 6.18),
               (15.75, 17.65, 3.82, 6.18), (18.00, 19.90, 3.82, 6.18)]
    se2_ops = [(-5.20, -2.20, 3.82, 6.18), (+8.30, +10.50, 3.82, 6.18)]
    _add_liner_and_base(mb_w, ui0, ui1, vi0, vi1, Z_P2_FLR + GAP, Z_P_EAVE - GAP, mats,
                        ops_s=se2_ops, ops_n=nw2_ops, ops_w=sw2_ops, ops_e=ne2_ops,
                        base_cut_e=[(+7.68, +7.90, 3.20, 3.55)])
    mb_w.add_box(ui0 + 0.03, ui1 - 0.03, +7.86, vi1 - 0.03, Z_P2_FLR + GAP, Z_P2_FLR + 0.016, mats["wood_floor"])
    mb_w.add_box(-3.04, ui1 - 0.03, vi0 + 0.03, +7.70, Z_P2_FLR + GAP, Z_P2_FLR + 0.016, mats["quarry_tile"])
    k_doors = [(-2.40, -1.20, Z_P2_FLR, 5.54), (+6.80, +8.10, Z_P2_FLR, 5.54)]
    add_wall_u(mb_w, +7.72, +7.86, -3.04, ui1 - 0.026, Z_P2_FLR + 0.022, Z_P_EAVE - 0.035, mats["drywall"], openings=k_doors)
    _add_part_trim_u(mb_w, +7.72, +7.86, -3.02, ui1 - 0.055, Z_P2_FLR, k_doors, mats)
    mb_w.add_box(ui0 + 0.03, ui1 - 0.03, vi0 + 0.03, +7.86, Z_P_EAVE - 0.030, Z_P_EAVE - GAP, mats["ceil_white"])
    # Walnut Collar Ring + 4 Continuous Sloped Walnut Hip Beams Anchored Tight into Skylight Corners!
    su0, su1, sv0, sv1 = +0.48, +4.76, +9.84, +14.12
    mb_w.add_box(su0 - 0.16, su1 + 0.16, sv0 - 0.16, sv0, 7.96, 8.14, mats["walnut"])
    mb_w.add_box(su0 - 0.16, su1 + 0.16, sv1, sv1 + 0.16, 7.96, 8.14, mats["walnut"])
    mb_w.add_box(su0 - 0.16, su0, sv0 + GAP, sv1 - GAP, 7.96, 8.14, mats["walnut"])
    mb_w.add_box(su1, su1 + 0.16, sv0 + GAP, sv1 - GAP, 7.96, 8.14, mats["walnut"])
    vc_b = [(ui0 + 0.03, +7.88, Z_P_EAVE - 0.02), (ui1 - 0.03, +7.88, Z_P_EAVE - 0.02),
            (ui1 - 0.03, vi1 - 0.03, Z_P_EAVE - 0.02), (ui0 + 0.03, vi1 - 0.03, Z_P_EAVE - 0.02)]
    vc_t = [(su0 - 0.16, sv0 - 0.16, 8.00), (su1 + 0.16, sv0 - 0.16, 8.00),
            (su1 + 0.16, sv1 + 0.16, 8.00), (su0 - 0.16, sv1 + 0.16, 8.00)]
    for i in range(4):
        j = (i + 1) % 4
        mb_w.add_quad_uv(vc_b[j], vc_b[i], vc_t[i], vc_t[j], mats["ceil_white"])
        p0, p1 = vc_b[i], vc_t[i]
        b0 = (p0[0] + (p1[0] - p0[0]) * 0.055, p0[1] + (p1[1] - p0[1]) * 0.055, p0[2] + (p1[2] - p0[2]) * 0.055 - 0.11)
        b1 = (p0[0] + (p1[0] - p0[0]) * 0.990, p0[1] + (p1[1] - p0[1]) * 0.990, p0[2] + (p1[2] - p0[2]) * 0.990 - 0.11)
        mb_w.add_beam(b0, b1, 0.18, 0.14, mats["walnut"])

    # --- 2F GREAT HALL BANQUET TABLES, ARTICULATED BUFFET, DAIS & CRESTED ZBT FLAG (int_04, int_12) ---
    mb_f.add_box(+0.40, +4.84, +7.88, +7.94, 4.46, 6.14, mats["brass"])
    mb_f.add_quad_uv((+4.78, +7.948, 4.52), (+0.46, +7.948, 4.52),
                     (+0.46, +7.948, 6.08), (+4.78, +7.948, 6.08), mats["tex_banner"])
    mb_f.add_box(-1.60, -0.35, +7.88, +7.93, 4.56, 5.96, mats["walnut"])
    mb_f.add_quad_uv((-0.41, +7.936, 4.62), (-1.54, +7.936, 4.62),
                     (-1.54, +7.936, 5.90), (-0.41, +7.936, 5.90), mats["tex_belltower"])
    mb_f.add_box(+5.55, +6.65, +7.88, +7.93, 4.56, 5.96, mats["walnut"])
    mb_f.add_quad_uv((+6.59, +7.936, 4.62), (+5.61, +7.936, 4.62),
                     (+5.61, +7.936, 5.90), (+6.59, +7.936, 5.90), mats["tex_watertower"])
    # Articulated Buffet Servery Counter (recessed toe-kick, 8 walnut Shaker doors & brass pulls + chafing dishes!)
    mb_f.add_box(-0.56, +5.76, +8.08, +8.80, Z_P2_FLR + 0.02, 3.34, mats["walnut"])
    mb_f.add_box(-0.60, +5.80, +8.04, +8.86, 3.344, 4.14, mats["oak"])
    for k in range(8):
        du0 = -0.52 + k * 0.785
        mb_f.add_box(du0, du0 + 0.72, +8.864, +8.884, 3.39, 4.08, mats["walnut"])
        mb_f.add_box(du0 + 0.34, du0 + 0.38, +8.888, +8.906, 3.82, 4.00, mats["brass"])
    mb_f.add_box(-0.64, +5.84, +8.02, +8.92, 4.144, 4.20, mats["marble_wht"])
    for cu in (+0.30, +1.50, +2.70, +3.90, +5.00):
        mb_f.add_box(cu - 0.28, cu + 0.28, +8.24, +8.68, 4.204, 4.44, mats["brass"])
    # 4 Dressed Walnut Banquet Tables (32 porcelain plates, brass centerpieces & 32 Royal-Blue Curved Chairs!)
    for tu0, tu1 in ((-4.35, -3.25), (-1.15, -0.05), (+5.25, +6.35), (+8.45, +9.55)):
        tv0, tv1 = +11.20, +16.40
        um = 0.5 * (tu0 + tu1)
        mb_f.add_box(tu0, tu1, tv0, tv1, 3.96, 4.02, mats["walnut"])
        for lv in (tv0 + 0.35, 0.5 * (tv0 + tv1), tv1 - 0.35):
            mb_f.add_cyl_z(um, lv, Z_P2_FLR + 0.02, 3.956, 0.065, mats["iron_black"], segs=10)
        for cy in (11.75, 12.95, 14.15, 15.35):
            add_curved_chair(mb_f, tu0 - 0.34, cy, Z_P2_FLR + 0.02, -90.0, mats["zbt_royal"], mats["walnut"])
            add_curved_chair(mb_f, tu1 + 0.34, cy, Z_P2_FLR + 0.02, +90.0, mats["zbt_royal"], mats["walnut"])
            # Place settings (porcelain dinner plates + brass stem goblets)
            mb_f.add_cyl_z(tu0 + 0.22, cy, 4.024, 4.042, 0.13, mats["porcelain"], segs=14)
            mb_f.add_cyl_z(tu1 - 0.22, cy, 4.024, 4.042, 0.13, mats["porcelain"], segs=14)
        for cv_c in (12.35, 13.80, 15.25):
            mb_f.add_cyl_z(um, cv_c, 4.024, 4.24, 0.052, mats["brass"], segs=12, r_top=0.075)
            mb_f.add_sphere(um, cv_c, 4.314, 0.068, mats["fabric_cream"])
    # Chapter Dais, Paneled Lectern & Crested Ceremonial US / ZBT Flags on Brass Spear-Finial Poles!
    mb_f.add_box(+1.10, +4.14, +17.90, +19.65, Z_P2_FLR + 0.02, 3.40, mats["walnut"])
    mb_f.add_box(+2.22, +3.02, +18.30, +18.88, 3.404, 4.52, mats["walnut"])
    mb_f.add_box(+2.14, +3.10, +18.24, +18.96, 4.524, 4.58, mats["oak"])
    mb_f.add_cyl_z(+2.62, +18.42, 4.584, 4.78, 0.012, mats["iron_black"], segs=8)
    for fu, fmat in ((+1.45, mats["tex_usflag"]), (+3.78, mats["tex_zbt_flag"])):
        mb_f.add_cyl_z(fu, +19.25, 3.404, 3.52, 0.18, mats["brass"], segs=12)
        mb_f.add_cyl_z(fu, +19.25, 3.524, 5.95, 0.022, mats["brass"], segs=10)
        mb_f.add_cyl_z(fu, +19.25, 5.954, 6.18, 0.052, mats["brass"], segs=8, r_top=0.005)
        mb_f.add_box(fu - 0.32, fu + 0.32, +19.08, +19.14, 4.35, 5.82, mats["zbt_royal"] if fmat == mats["tex_zbt_flag"] else mats["fabric_cream"])
        mb_f.add_quad_uv((fu - 0.32, +19.074, 4.35), (fu + 0.32, +19.074, 4.35),
                         (fu + 0.32, +19.074, 5.82), (fu - 0.32, +19.074, 5.82), fmat)
        mb_f.add_quad_uv((fu + 0.32, +19.146, 4.35), (fu - 0.32, +19.146, 4.35),
                         (fu - 0.32, +19.146, 5.82), (fu + 0.32, +19.146, 5.82), fmat)

    # --- 2F COMMERCIAL FRATERNITY KITCHEN (int_05, Articulated Range, Island, Menu Board & Shelf!) ---
    mb_w.add_box(-2.85, +8.10, +3.30, +3.33, 4.14, 5.14, mats["subway_tile"])
    # Articulated 6-Burner Commercial Range (twin oven doors, chrome handles, 6 red burner knobs & canopy hood!)
    mb_f.add_box(+1.10, +4.10, +3.38, +4.26, Z_P2_FLR + 0.02, 4.12, mats["stainless"])
    for ou0, ou1 in ((+1.22, +2.54), (+2.66, +3.98)):
        mb_f.add_box(ou0, ou1, +4.264, +4.286, 3.36, 3.92, mats["ac_silver"])
        mb_f.add_box(ou0 + 0.14, ou1 - 0.14, +4.294, +4.324, 3.80, 3.84, mats["chrome"])
    for ku in (+1.35, +1.85, +2.35, +2.85, +3.35, +3.85):
        mb_f.add_cyl_v(ku, +4.264, +4.305, 4.02, 0.032, mats["cardinal"], segs=10)
    for bu in (+1.50, +2.20, +2.90, +3.60):
        for bv in (+3.62, +4.02):
            mb_f.add_cyl_z(bu, bv, 4.124, 4.16, 0.11, mats["iron_black"], segs=10)
    mb_f.add_box(+0.95, +4.25, +3.38, +4.40, 5.28, 5.88, mats["stainless"])
    mb_f.add_box(+2.20, +3.00, +3.55, +4.15, 5.884, Z_P_EAVE - 0.032, mats["stainless"])
    for ru0 in (+4.70, +6.05):
        mb_f.add_box(ru0, ru0 + 1.24, +3.38, +4.26, Z_P2_FLR + 0.02, 5.38, mats["stainless"])
        mb_f.add_box(ru0 + 0.56, ru0 + 0.60, +4.264, +4.31, 4.10, 4.95, mats["chrome"])
        mb_f.add_box(ru0 + 0.64, ru0 + 0.68, +4.264, +4.31, 4.10, 4.95, mats["chrome"])
    mb_f.add_box(-2.65, +0.65, +3.38, +4.22, Z_P2_FLR + 0.02, 4.12, mats["stainless"])
    for su in (-2.05, -1.00, +0.05):
        mb_f.add_cyl_z(su, +3.52, 4.124, 4.44, 0.018, mats["chrome"], segs=8)
    # Articulated Oak-Shaker & Carrara-Marble Central Prep Island (toe-kick + 12 walnut Shaker doors + brass pulls!)
    mb_f.add_box(+0.46, +5.34, +5.56, +6.34, Z_P2_FLR + 0.02, 3.34, mats["walnut"])
    mb_f.add_box(+0.40, +5.40, +5.50, +6.40, 3.344, 4.12, mats["oak"])
    for k in range(6):
        du0 = 0.48 + k * 0.81
        for fv0, fv1, hv0, hv1 in ((+5.476, +5.496, +5.454, +5.472), (+6.404, +6.424, +6.428, +6.446)):
            mb_f.add_box(du0, du0 + 0.74, fv0, fv1, 3.38, 4.06, mats["walnut"])
            mb_f.add_box(du0 + 0.35, du0 + 0.39, hv0, hv1, 3.80, 3.98, mats["brass"])
    mb_f.add_box(+0.34, +5.46, +5.42, +6.48, 4.124, 4.19, mats["marble_wht"])
    mb_f.add_box(+1.10, +1.65, +5.75, +6.15, 4.194, 4.23, mats["walnut"])
    mb_f.add_cyl_z(+3.40, +5.95, 4.194, 4.38, 0.16, mats["stainless"], segs=16)
    # Framed "ALPHA ALPHA • WEEKLY DINING MENU" Board + Stainless Prep Shelf on Blank North Kitchen Wall (int_05!)
    mb_f.add_box(+2.90, +5.20, +7.66, +7.71, 4.54, 5.92, mats["walnut"])
    mb_f.add_quad_uv((+2.96, +7.654, 4.60), (+5.14, +7.654, 4.60),
                     (+5.14, +7.654, 5.86), (+2.96, +7.654, 5.86), mats["tex_kitchen_menu"])
    mb_f.add_box(+0.20, +2.35, +7.34, +7.71, 4.86, 4.91, mats["stainless"])
    for svu in (+0.55, +1.15, +1.75):
        mb_f.add_cyl_z(svu, +7.52, 4.914, 5.10, 0.14, mats["porcelain"], segs=14)
    for ku in (-0.80, +2.60, +6.00, +9.20):
        mb_f.add_box(ku - 0.60, ku + 0.60, +5.25, +5.85, Z_P_EAVE - 0.052, Z_P_EAVE - 0.032, mats["led_warm"])

    # =========================================================================
    # 3. CENTRAL 1F LINK BRIDGE: STUDY LIBRARY + 4-WALL HOLLOW-SINK ADA RESTROOM (int_06, int_07)
    # =========================================================================
    lu0, lu1 = U_LK_MIN + WT + GAP, U_LK_MAX - WT - GAP
    lv0, lv1 = V_LK_MIN + GAP, V_LK_MAX - GAP
    _add_liner_and_base(mb_l, lu0, lu1, lv0, lv1, Z_P1_FLR + GAP, Z_P1_CEIL - GAP, mats,
                        ops_s=[(+1.35, +4.35, Z_P1_FLR, 2.82)],
                        ops_n=[(+1.40, +4.40, Z_P1_FLR, 2.84)],
                        ops_w=[(-3.80, -1.60, 0.85, 2.65), (-0.60, +1.60, 0.85, 2.65)],
                        ops_e=[(-3.90, -2.30, 1.38, 2.60), (+0.20, +2.10, 0.85, 2.65)],
                        base_cut_s=[(+3.71, +3.91, 0.0, 0.30)],
                        base_cut_e=[(-1.42, -1.20, 0.0, 0.30)])
    mb_l.add_box(lu0 + 0.03, lu1 - 0.03, lv0 + 0.03, lv1 - 0.03, Z_P1_CEIL - 0.024, Z_P1_CEIL - GAP, mats["ceil_white"])
    # Sealed white archway header soffits & jamb casings (ZERO dark brick underside in int_06!)
    mb_l.add_box(+1.36, +4.34, V_LK_MIN - WT + GAP, V_LK_MIN - GAP, 2.796, 2.816, mats["trim_white"])
    mb_l.add_box(+1.36, +1.385, V_LK_MIN - WT + GAP, V_LK_MIN - GAP, Z_P1_FLR + 0.02, 2.792, mats["trim_white"])
    mb_l.add_box(+4.315, +4.34, V_LK_MIN - WT + GAP, V_LK_MIN - GAP, Z_P1_FLR + 0.02, 2.792, mats["trim_white"])
    # Restroom partition walls w/ baseboards & walnut doorway casing!
    r_door = [(+4.20, +5.25, Z_P1_FLR, 2.24)]
    add_wall_v(mb_l, +3.74, +3.88, lv0 + 0.026, -1.25, Z_P1_FLR + 0.022, Z_P1_CEIL - 0.03, mats["drywall"])
    add_wall_u(mb_l, -1.38, -1.24, +3.89, lu1 - 0.026, Z_P1_FLR + 0.022, Z_P1_CEIL - 0.03, mats["drywall"], openings=r_door)
    add_wall_v(mb_l, +3.718, +3.736, lv0 + 0.055, -1.26, Z_P1_FLR + 0.022, Z_P1_FLR + 0.132, mats["trim_white"])
    add_wall_u(mb_l, -1.236, -1.218, +3.75, lu1 - 0.055, Z_P1_FLR + 0.022, Z_P1_FLR + 0.132, mats["trim_white"], openings=r_door)
    mb_l.add_box(+4.12, +5.33, -1.236, -1.216, 2.244, 2.32, mats["walnut"])
    mb_l.add_box(+4.12, +4.196, -1.236, -1.216, Z_P1_FLR + 0.136, 2.24, mats["walnut"])
    mb_l.add_box(+5.254, +5.33, -1.236, -1.216, Z_P1_FLR + 0.136, 2.24, mats["walnut"])

    # --- ACADEMIC STUDY LIBRARY (int_06) ---
    for tv_c in (-2.60, +0.40):
        mb_l.add_box(+0.50, +2.70, tv_c - 0.62, tv_c + 0.62, 0.74, 0.79, mats["oak"])
        for xu in (+0.62, +2.58):
            for xv in (tv_c - 0.52, tv_c + 0.52):
                mb_l.add_cyl_z(xu, xv, Z_P1_FLR + GAP, 0.736, 0.030, mats["iron_black"], segs=8)
        mb_l.add_cyl_z(+1.60, tv_c, 0.794, 0.84, 0.09, mats["brass"], segs=12)
        mb_l.add_cyl_z(+1.60, tv_c, 0.844, 1.12, 0.015, mats["brass"], segs=8)
        mb_l.add_box(+1.44, +1.76, tv_c - 0.09, tv_c + 0.09, 1.124, 1.24, mats["emerald_glass"])
        mb_l.add_box(+0.85, +1.28, tv_c - 0.26, tv_c + 0.02, 0.794, 0.812, mats["ac_silver"])
        mb_l.add_box(+0.85, +1.28, tv_c - 0.30, tv_c - 0.26, 0.814, 1.06, mats["iron_black"])
        mb_l.add_quad_uv((+1.26, tv_c - 0.256, 0.83), (+0.87, tv_c - 0.256, 0.83),
                         (+0.87, tv_c - 0.256, 1.04), (+1.26, tv_c - 0.256, 1.04), mats["tex_laptop"])
        for cu in (+1.05, +2.15):
            add_swivel_chair(mb_l, cu, tv_c - 0.88, Z_P1_FLR + GAP, 0.0, mats["zbt_royal"], mats["chrome"])
            add_swivel_chair(mb_l, cu, tv_c + 0.88, Z_P1_FLR + GAP, 180.0, mats["zbt_royal"], mats["chrome"])
    mb_l.add_box(+3.68, +3.73, -4.30, -1.90, 1.22, 2.38, mats["walnut"])
    mb_l.add_quad_uv((+3.675, -1.96, 1.28), (+3.675, -4.24, 1.28),
                     (+3.675, -4.24, 2.32), (+3.675, -1.96, 2.32), mats["tex_study"])
    mb_l.add_box(+6.82, +7.30, -1.10, +0.05, Z_P1_FLR + GAP, 2.38, mats["walnut"])
    for zs in (0.42, 0.88, 1.34, 1.80):
        mb_l.add_box(+6.86, +7.26, -1.04, -0.01, zs, zs + 0.025, mats["oak"])
        for bi, bm in enumerate((mats["zbt_navy"], mats["cardinal"], mats["zbt_gold_fab"], mats["oak"], mats["stone_fab"])):
            bv = -0.96 + bi * 0.19
            mb_l.add_box(+6.88, +7.22, bv, bv + 0.14, zs + 0.03, zs + 0.26 + (bi % 3) * 0.03, bm)
    for lcu, lcv in ((+1.60, -2.60), (+1.60, +0.40), (+5.40, +1.10)):
        _add_ceiling_drum(mb_l, lcu, lcv, Z_P1_CEIL - 0.026, mats, r=0.22)

    # --- 1F GUEST / LADIES' 4-WALL SUBWAY-TILED HOLLOW-SINK ADA RESTROOM (int_07) ---
    mb_l.add_box(+3.90, lu1 - 0.03, lv0 + 0.03, -1.40, Z_P1_FLR + GAP, Z_P1_FLR + 0.014, mats["tile_floor"])
    add_wall_v(mb_l, +3.89, +3.91, lv0 + 0.072, -1.41, Z_P1_FLR + 0.018, Z_P1_CEIL - 0.03, mats["subway_tile"])
    add_wall_u(mb_l, lv0 + 0.052, lv0 + 0.070, +3.92, lu1 - 0.074, Z_P1_FLR + 0.018, Z_P1_CEIL - 0.03, mats["subway_tile"])
    add_wall_u(mb_l, -1.42, -1.40, +3.92, lu1 - 0.074, Z_P1_FLR + 0.018, Z_P1_CEIL - 0.03, mats["subway_tile"],
               openings=[(+4.18, +5.27, Z_P1_FLR, 2.26)])
    add_wall_v(mb_l, lu1 - 0.068, lu1 - 0.048, lv0 + 0.072, -1.41, Z_P1_FLR + 0.018, Z_P1_CEIL - 0.03, mats["subway_tile"],
               openings=[(-3.90, -2.30, 1.38, 2.60)])
    # Consistent Commercial Sloan Flushometer Toilet + Cleanly Separated Rear ADA Grab Bar (ZERO collision!) + Chrome TP Holder!
    mb_l.add_cyl_z(+6.48, -4.34, Z_P1_FLR + 0.018, 0.30, 0.14, mats["porcelain"], segs=16, r_top=0.18)
    mb_l.add_cyl_z(+6.48, -4.34, 0.304, 0.42, 0.195, mats["porcelain"], segs=18)
    mb_l.add_cyl_z(+6.48, -4.56, 0.424, 0.72, 0.022, mats["chrome"], segs=10)
    mb_l.add_cyl_u(+6.48 + 0.026, +6.62, -4.56, 0.68, 0.014, mats["chrome"], segs=8)
    mb_l.add_cyl_u(+5.92, +7.04, -4.74, 0.92, 0.020, mats["stainless"], segs=8)
    mb_l.add_cyl_v(lu1 - 0.10, -4.70, -3.70, 0.92, 0.020, mats["stainless"], segs=8)
    mb_l.add_box(lu1 - 0.16, lu1 - 0.074, -4.18, -4.02, 0.64, 0.74, mats["chrome"])
    # Brushed-Stainless Paper-Towel Dispenser (w/ dark bottom slot) & Open-Chute Waste Bin clearly visible in int_07!
    mb_l.add_box(+5.12, +5.54, lv0 + 0.074, lv0 + 0.19, 1.24, 1.68, mats["stainless"])
    mb_l.add_box(+5.18, +5.48, lv0 + 0.09, lv0 + 0.17, 1.21, 1.236, mats["iron_black"])
    mb_l.add_box(+5.16, +5.50, lv0 + 0.074, lv0 + 0.32, Z_P1_FLR + 0.018, 0.66, mats["stainless"])
    mb_l.add_box(+5.20, +5.46, lv0 + 0.11, lv0 + 0.28, 0.664, 0.68, mats["iron_black"])
    # Articulated 2-Sink Shaker Vanity w/ TRUE HOLLOW RECESSED PORCELAIN UNDERMOUNT BOWLS & Chrome Drains!
    mb_l.add_box(+3.93, +4.50, -4.22, -1.98, Z_P1_FLR + 0.018, 0.10, mats["walnut"])
    mb_l.add_box(+3.93, +4.58, -4.25, -1.95, 0.104, 0.72, mats["oak"])
    mb_l.add_box(+4.54, +4.58, -4.25, -1.95, 0.724, 0.84, mats["oak"])
    mb_l.add_box(+3.93, +4.02, -4.25, -1.95, 0.724, 0.84, mats["oak"])
    for dv0, dv1 in ((-4.20, -3.68), (-3.64, -3.12), (-3.08, -2.56), (-2.52, -2.00)):
        mb_l.add_box(+4.584, +4.604, dv0, dv1, 0.15, 0.79, mats["walnut"])
        mb_l.add_box(+4.608, +4.626, 0.5*(dv0+dv1)-0.012, 0.5*(dv0+dv1)+0.012, 0.56, 0.72, mats["brass"])
    # Cutout Carrara Marble Countertop framing 2 true recessed hollow porcelain basins (V=-3.86..-3.44 & -2.76..-2.34)!
    mb_l.add_box(+3.93, +4.10, -4.28, -1.92, 0.844, 0.90, mats["marble_wht"])
    mb_l.add_box(+4.46, +4.64, -4.28, -1.92, 0.844, 0.90, mats["marble_wht"])
    for mv0, mv1 in ((-4.28, -3.864), (-3.436, -2.764), (-2.336, -1.92)):
        mb_l.add_box(+4.104, +4.456, mv0, mv1, 0.844, 0.90, mats["marble_wht"])
    for sv in (-3.65, -2.55):
        # 6 cm deep hollow recessed white porcelain undermount bowl + dark chrome drain + gooseneck faucet!
        mb_l.add_box(+4.08, +4.48, sv - 0.21, sv + 0.21, 0.75, 0.77, mats["porcelain"])
        mb_l.add_box(+4.08, +4.10, sv - 0.21, sv + 0.21, 0.774, 0.84, mats["porcelain"])
        mb_l.add_box(+4.46, +4.48, sv - 0.21, sv + 0.21, 0.774, 0.84, mats["porcelain"])
        mb_l.add_box(+4.104, +4.456, sv - 0.21, sv - 0.19, 0.774, 0.84, mats["porcelain"])
        mb_l.add_box(+4.104, +4.456, sv + 0.19, sv + 0.21, 0.774, 0.84, mats["porcelain"])
        mb_l.add_cyl_z(+4.28, sv, 0.774, 0.782, 0.038, mats["iron_black"], segs=12)
        mb_l.add_cyl_z(+4.03, sv, 0.904, 1.13, 0.015, mats["chrome"], segs=8)
        mb_l.add_cyl_u(+4.050, +4.22, sv, 1.11, 0.012, mats["chrome"], segs=8)
    mb_l.add_box(+3.92, +3.96, -4.18, -2.02, 1.16, 2.18, mats["brass"])
    mb_l.add_box(+3.962, +3.972, -4.12, -2.08, 1.22, 2.12, mats["mirror"])
    mb_l.add_box(+3.94, +4.02, -4.06, -2.14, 2.24, 2.34, mats["led_warm"])
    _add_ceiling_drum(mb_l, +5.65, -3.10, Z_P1_CEIL - 0.026, mats, r=0.24)

    for nm, u, v, z, su, sv, en, col in [
        ("ZBT_Lt_Foyer",     +2.60, +14.80, 2.94, 2.6, 4.2, 240.0, (1.0, 0.96, 0.88)),
        ("ZBT_Lt_Parlor",    -3.20, +14.70, 2.94, 3.0, 4.4, 240.0, (1.0, 0.94, 0.84)),
        ("ZBT_Lt_Billiards", +8.55, +13.60, 2.94, 2.8, 4.0, 240.0, (1.0, 0.96, 0.88)),
        ("ZBT_Lt_GameDay",   +8.20, +7.20,  2.94, 2.4, 2.8, 190.0, (1.0, 0.95, 0.88)),
        ("ZBT_Lt_GreatHall", +2.62, +13.80, 7.60, 4.2, 5.2, 680.0, (1.0, 0.97, 0.91)),
        ("ZBT_Lt_HallWest",  -2.40, +14.20, 6.45, 3.0, 4.6, 320.0, (1.0, 0.96, 0.89)),
        ("ZBT_Lt_HallEast",  +7.60, +14.20, 6.45, 3.0, 4.6, 320.0, (1.0, 0.96, 0.89)),
        ("ZBT_Lt_Kitchen",   +3.20, +5.50,  6.52, 5.4, 2.4, 360.0, (0.98, 0.98, 1.00)),
        ("ZBT_Lt_Library",   +1.60, -1.10,  2.94, 2.6, 4.6, 230.0, (1.0, 0.96, 0.89)),
        ("ZBT_Lt_LinkBath",  +5.60, -3.10,  2.94, 1.8, 2.0, 210.0, (0.98, 0.98, 1.00)),
    ]:
        add_invisible_area_light(nm, coll, root_obj, u, v, z, su, sv, en, col)

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f, mb_l)]
