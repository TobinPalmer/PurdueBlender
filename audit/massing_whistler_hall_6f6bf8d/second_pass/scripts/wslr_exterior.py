"""Exterior Architecture, South Glass Research Greenhouse & Site Builder for Rank 78: Whistler Hall (WSLR, FID 84)."""
import math
from wslr_core import (
    GAP, Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL,
    Z_ROOF, Z_PARAPET, Z_LINK_ROOF, Z_LINK_PAR,
    Z_GH_KNEE, Z_GH_EAVE, Z_GH_PEAK,
    MeshBuilder, add_wall_x, add_wall_y, add_ribbon_win_x, add_ribbon_win_y, add_shrub, add_campus_tree,
)

WT = 0.30


def _add_sloped_crimson_roof(mb: MeshBuilder, x0, x1, y0, y1, z_low, z_high, slope_to_east, mats, n_ribs=7):
    """45-deg sloped crimson-red standing-seam metal mansard accent roof (sv_04, sv_05_zoom!)."""
    # Solid sloped prism wedge (high on one side, low on the other)
    if slope_to_east:
        p_bl = (x0, y0, z_low); p_br = (x1, y0, z_low); p_tr = (x1, y0, z_high)
        q_bl = (x0, y1, z_low); q_br = (x1, y1, z_low); q_tr = (x1, y1, z_high)
    else:
        p_bl = (x0, y0, z_low); p_br = (x1, y0, z_low); p_tr = (x0, y0, z_high)
        q_bl = (x0, y1, z_low); q_br = (x1, y1, z_low); q_tr = (x0, y1, z_high)
    # Bottom, vertical back, sloped crimson face, and 2 triangular russet-brick gable cheeks!
    mb.add_quad(p_bl, q_bl, q_br, p_br, mats["crimson_metal"])
    if slope_to_east:
        mb.add_quad(p_br, q_br, q_tr, p_tr, mats["brick_wslr"])
        mb.add_quad(p_bl, p_tr, q_tr, q_bl, mats["crimson_metal"])
        mb.add_tri(p_bl, p_br, p_tr, mats["brick_wslr"])
        mb.add_tri(q_br, q_bl, q_tr, mats["brick_wslr"])
    else:
        mb.add_quad(q_bl, p_bl, p_tr, q_tr, mats["brick_wslr"])
        mb.add_quad(p_br, q_br, q_tr, p_tr, mats["crimson_metal"])
        mb.add_tri(p_bl, p_br, p_tr, mats["brick_wslr"])
        mb.add_tri(q_br, q_bl, q_tr, mats["brick_wslr"])
    # Raised standing-seam vertical metal ribs cleanly 2 cm proud of sloped crimson face
    for k in range(n_ribs):
        ry = y0 + 0.22 + k * ((y1 - y0 - 0.44) / max(1, n_ribs - 1))
        if slope_to_east:
            mb.add_beam((x0 + 0.04, ry, z_low + 0.08), (x1 - 0.04, ry, z_high + 0.04), 0.04, 0.055, mats["crimson_metal"])
        else:
            mb.add_beam((x1 - 0.04, ry, z_low + 0.08), (x0 + 0.04, ry, z_high + 0.04), 0.04, 0.055, mats["crimson_metal"])


def _add_sloped_crimson_roof_south(mb: MeshBuilder, x0, x1, y0, y1, z_low, z_high, mats, n_ribs=7):
    """45-deg sloped crimson standing-seam metal roof sloping cleanly Southward (high at y1, low at y0)."""
    p_bl = (x0, y0, z_low); p_br = (x1, y0, z_low)
    q_bl = (x0, y1, z_low); q_br = (x1, y1, z_low)
    q_tl = (x0, y1, z_high); q_tr = (x1, y1, z_high)
    mb.add_quad(p_bl, q_bl, q_br, p_br, mats["crimson_metal"])
    mb.add_quad(q_br, q_bl, q_tl, q_tr, mats["brick_wslr"])
    mb.add_quad(p_bl, p_br, q_tr, q_tl, mats["crimson_metal"])
    mb.add_tri(q_bl, p_bl, q_tl, mats["brick_wslr"])
    mb.add_tri(p_br, q_br, q_tr, mats["brick_wslr"])
    for k in range(n_ribs):
        rx = x0 + 0.22 + k * ((x1 - x0 - 0.44) / max(1, n_ribs - 1))
        mb.add_beam((rx, y0 + 0.05, z_low + 0.06), (rx, y1 - 0.05, z_high + 0.04), 0.04, 0.055, mats["crimson_metal"])


def build_exterior(coll, root_obj, mats):
    mb_sh = MeshBuilder("WSLR_Ext_Shell")
    mb_tr = MeshBuilder("WSLR_Ext_Trim")
    mb_gl = MeshBuilder("WSLR_Ext_Glazing")
    mb_rf = MeshBuilder("WSLR_Ext_Roof")
    mb_gh = MeshBuilder("WSLR_Ext_Greenhouse")
    mb_st = MeshBuilder("WSLR_Ext_Site")
    mb_fo = MeshBuilder("WSLR_Ext_Foliage")

    # =========================================================================
    # 1. STRUCTURAL FLOOR SLABS (Inset strictly inside WT=0.30 perimeter shell!)
    # =========================================================================
    # Ground Slabs (L1: Z=0..0.020 m) across Main Bar, NW Wing, SW Wing, North Link & South Greenhouse!
    mb_sh.add_box(-9.58, +15.53, -31.53, +33.98, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-15.03, -9.58 - GAP, +9.14, +33.68, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-15.53, -9.58 - GAP, -27.68, -15.02, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-13.43, -9.58 - GAP, -33.23, -27.70 - GAP, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-9.58, -6.78, -33.23, -31.54, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-9.88, +15.53, +34.02, +43.07, 0.0, Z_L1_FLR, mats["terrazzo"])
    mb_sh.add_box(-1.32, +14.97, -43.11, -31.87, 0.0, Z_L1_FLR, mats["concrete"])  # Greenhouse concrete floor!

    # Level 2 Structural Floor Slabs (Z=4.25..4.42 m; leaves open L1->L2 NW Atrium Stairwell shaft X=-15.03..-10.16, Y=+24.16..+27.84!)
    mb_sh.add_box(-9.58, +15.53, -31.53, +33.98, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(-15.03, -9.58 - GAP, +9.14, +24.16, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(-15.03, -9.58 - GAP, +27.84, +33.68, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(-10.16, -9.58 - GAP, +24.18, +27.82, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(-15.53, -9.58 - GAP, -27.68, -15.02, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])
    mb_sh.add_box(-9.88, +15.53, +34.02, +43.07, Z_L1_CEIL, Z_L2_FLR, mats["concrete"])

    # =========================================================================
    # 2. MAIN BRICK RESEARCH SHELL + AUTHENTIC DARK-BRONZE RIBBON WINDOWS (sv_01..05!)
    # =========================================================================
    # (A) East Long Facade (X=+15.55..+15.85, Y=-31.55..+34.00, Z=0..Z_PARAPET)
    e_clr = [(-27.0, -15.5, 2.65, 3.35), (-12.5, +8.5, 2.65, 3.35), (+22.5, +32.5, 2.65, 3.35),
             (-27.0, -15.5, 6.75, 7.55), (-12.5, +12.0, 6.75, 7.55), (+22.5, +32.5, 6.75, 7.55)]
    e_fr  = [(+14.8, +20.8, 2.65, 3.35), (+14.8, +20.8, 6.75, 7.55)]
    e_door = (-30.4, -28.4, 0.02, 2.50)
    add_wall_y(mb_sh, +15.55, +15.85, -31.55, +34.00, 0.0, Z_PARAPET, mats["brick_wslr"],
               openings=e_clr + e_fr + [e_door])
    for (y0, y1, z0, z1) in e_clr:
        add_ribbon_win_y(mb_tr, mb_gl, y0, y1, +15.85, +15.55, z0, z1, True, mats, n_panes=max(4, int((y1 - y0) / 1.65)))
    for (y0, y1, z0, z1) in e_fr:
        add_ribbon_win_y(mb_tr, mb_gl, y0, y1, +15.85, +15.55, z0, z1, True, mats, n_panes=4, frosted=True)
    # East steel service double doors
    mb_tr.add_box(+15.59, +15.81, -30.38, -28.42, 0.024, 2.49, mats["bronze_dark"])

    # (B) Central Recessed West Facade (X=-9.90..-9.60, Y=-14.70..+8.82, Z=0..Z_PARAPET — exact sv_03_univ_center!)
    wc_wins = [(-13.8, +7.8, 0.14, 0.72), (-13.8, +7.8, 2.65, 3.35), (-13.8, +7.8, 6.75, 7.55)]
    add_wall_y(mb_sh, -9.90, -9.60, -14.70, +8.82, 0.0, Z_PARAPET, mats["brick_wslr"], openings=wc_wins)
    for (y0, y1, z0, z1) in wc_wins:
        add_ribbon_win_y(mb_tr, mb_gl, y0, y1, -9.90, -9.60, z0, z1, False, mats, n_panes=12)

    # (C) North Projecting West Wing (X=-15.35..-9.90, Y=+8.82..+34.00 — exact sv_01 & sv_02_zoom!)
    nw_curtain = (+10.20, +26.40, 1.15, 3.55)  # Iconic 12-pane floor-to-ceiling NW dark-bronze curtain wall!
    nw_entry   = (+28.20, +32.60, 0.02, 2.95)  # Recessed NW main glazed entrance vestibule!
    nw_2f_rib  = (+10.20, +32.60, 6.75, 7.55)  # Sleek 2F horizontal dark-bronze ribbon clerestory!
    add_wall_y(mb_sh, -15.35, -15.05, +8.82, +34.00, 0.0, Z_PARAPET, mats["brick_wslr"],
               openings=[nw_curtain, nw_entry, nw_2f_rib])
    add_ribbon_win_y(mb_tr, mb_gl, nw_curtain[0], nw_curtain[1], -15.35, -15.05, nw_curtain[2], nw_curtain[3], False, mats, n_panes=12)
    add_ribbon_win_y(mb_tr, mb_gl, nw_2f_rib[0],  nw_2f_rib[1],  -15.35, -15.05, nw_2f_rib[2],  nw_2f_rib[3],  False, mats, n_panes=14)
    # Recessed Main NW Glazed Double Doors + Sidelights + Brass Push Bars!
    ey0, ey1, ez0, ez1 = nw_entry
    mb_tr.add_box(-15.35, -15.05, ey0 + GAP, ey1 - GAP, ez1 - 0.055, ez1 - GAP, mats["bronze_dark"])
    mb_tr.add_box(-15.35, -15.05, ey0 + GAP, ey1 - GAP, 2.36, 2.42, mats["bronze_dark"])
    for yj in (ey0 + GAP, ey0 + 1.12, ey1 - 1.18, ey1 - 0.055):
        mb_tr.add_box(-15.35, -15.05, yj, yj + 0.05, ez0 + GAP, 2.355, mats["bronze_dark"])
        mb_tr.add_box(-15.35, -15.05, yj, yj + 0.05, 2.425, ez1 - 0.06, mats["bronze_dark"])
    xc_e = -15.20
    for py0, py1 in ((ey0 + 0.06, ey0 + 1.11), (ey0 + 1.18, 30.38), (30.42, ey1 - 1.19), (ey1 - 1.12, ey1 - 0.06)):
        mb_gl.add_quad((xc_e, py1, ez0 + 0.08), (xc_e, py0, ez0 + 0.08), (xc_e, py0, 2.35), (xc_e, py1, 2.35), mats["glass"])
        mb_gl.add_quad((xc_e, py1, 2.43), (xc_e, py0, 2.43), (xc_e, py0, ez1 - 0.06), (xc_e, py1, ez1 - 0.06), mats["glass"])
    for py0, py1 in ((ey0 + 1.24, 30.32), (30.48, ey1 - 1.25)):
        mb_tr.add_box(xc_e - 0.06, xc_e - 0.03, py0, py1, 1.06, 1.11, mats["brass"])
        mb_tr.add_box(xc_e + 0.03, xc_e + 0.06, py0, py1, 1.06, 1.11, mats["brass"])

    # South & North return walls of North Projecting West Wing
    nw_s_ops = [(-14.4, -10.6, 1.15, 3.55), (-14.4, -10.6, 6.75, 7.55)]
    add_wall_x(mb_sh, +8.82, +9.12, -15.04, -9.90 - GAP, 0.0, Z_PARAPET, mats["brick_wslr"], openings=nw_s_ops)
    for (x0, x1, z0, z1) in nw_s_ops:
        add_ribbon_win_x(mb_tr, mb_gl, x0, x1, +8.82, +9.12, z0, z1, True, mats, n_panes=3)
    nw_n_ops = [(-14.4, -10.8, 6.75, 7.55)]
    add_wall_x(mb_sh, +33.70, +34.00, -15.04, -10.20 - GAP, 0.0, Z_PARAPET, mats["brick_wslr"], openings=nw_n_ops)
    add_ribbon_win_x(mb_tr, mb_gl, nw_n_ops[0][0], nw_n_ops[0][1], +34.00, +33.70, nw_n_ops[0][2], nw_n_ops[0][3], False, mats, n_panes=3)

    # (D) South Projecting West Lab Wing (X=-15.85..-9.90, Y=-27.70..-14.70) + Stepped SW Crimson-Metal Pavilion!
    sw_w_ops = [(-26.4, -15.6, 2.65, 3.35), (-26.4, -15.6, 6.75, 7.55)]
    add_wall_y(mb_sh, -15.85, -15.55, -27.70, -14.70, 0.0, Z_PARAPET, mats["brick_wslr"], openings=sw_w_ops)
    for (y0, y1, z0, z1) in sw_w_ops:
        add_ribbon_win_y(mb_tr, mb_gl, y0, y1, -15.85, -15.55, z0, z1, False, mats, n_panes=7)
    add_wall_x(mb_sh, -15.00, -14.70, -15.54, -9.90 - GAP, 0.0, Z_PARAPET, mats["brick_wslr"])
    # Stepped SW Pavilion (X=-15.85..-13.75, Y=-31.55..-27.70, Z=0..6.75 m + Dramatic 45-deg Crimson Standing-Seam Roofs!)
    add_wall_x(mb_sh, -27.70, -27.40, -15.54, -13.76, 6.754, Z_PARAPET, mats["brick_wslr"])  # Seals upper SW corner!
    add_wall_y(mb_sh, -15.85, -15.55, -31.55, -27.70 - GAP, 0.0, 6.75, mats["brick_wslr"])
    add_wall_x(mb_sh, -31.55, -31.25, -15.54, -13.75, 0.0, 6.75, mats["brick_wslr"])
    add_wall_y(mb_sh, -13.75, -13.45, -33.55, -27.70 - GAP, 0.0, 9.45, mats["brick_wslr"])
    add_wall_x(mb_sh, -33.55, -33.25, -13.44, -6.47, 0.0, 9.45, mats["brick_wslr"],
               openings=[(-11.2, -8.4, 0.02, 2.65)])
    add_wall_y(mb_sh, -6.77, -6.47, -33.25 + GAP, -31.55 - GAP, 0.0, 9.45, mats["brick_wslr"])
    mb_rf.add_box(-13.44, -6.78, -33.24, -31.54, 9.25, 9.44, mats["roof_mem"])
    mb_rf.add_box(-13.44, -9.59, -31.53, -27.70 - GAP, 9.25, 9.44, mats["roof_mem"])
    # SW Recessed Glass Courtyard Doorway + Twin Iconic 45-deg Sloped Crimson Standing-Seam Accent Roofs (sv_05_zoom!)
    add_ribbon_win_x(mb_tr, mb_gl, -11.2, -8.4, -33.55, -33.25, 0.02, 2.65, True, mats, n_panes=2)
    _add_sloped_crimson_roof(mb_rf, -15.85, -13.75, -31.55, -27.70 - GAP, 6.754, 9.45, True, mats, n_ribs=7)
    _add_sloped_crimson_roof_south(mb_rf, -13.75, -6.47, -33.55, -31.55 - GAP, 9.454, Z_PARAPET, mats, n_ribs=9)
    _add_sloped_crimson_roof_south(mb_rf, -11.60, -8.00, -34.75, -33.56, 2.75, 3.85, mats, n_ribs=6)

    # (E) South Main Headhouse Wall above Greenhouse (Y=-31.85..-31.55, X=-6.46..+15.54)
    sh_ops = [(+4.80, +8.40, 0.02, 2.65), (+0.80, +13.60, 6.95, 7.75)]
    add_wall_x(mb_sh, -31.85, -31.55, -6.46, +15.54, 0.0, Z_PARAPET, mats["brick_wslr"], openings=sh_ops)
    add_ribbon_win_x(mb_tr, mb_gl, +0.80, +13.60, -31.85, -31.55, 6.95, 7.75, True, mats, n_panes=8)

    # (F) North BCHM Connector Link (X=-10.20..+15.85, Y=+34.00..+43.39, Z=0..Z_LINK_PAR=8.85 m!)
    add_wall_y(mb_sh, -10.20, -9.90, +34.00 + GAP, +43.39, 0.0, Z_LINK_PAR, mats["brick_wslr"],
               openings=[(+35.5, +41.5, 2.65, 3.35), (+35.5, +41.5, 6.10, 6.90)])
    add_ribbon_win_y(mb_tr, mb_gl, +35.5, +41.5, -10.20, -9.90, 2.65, 3.35, False, mats, n_panes=4)
    add_ribbon_win_y(mb_tr, mb_gl, +35.5, +41.5, -10.20, -9.90, 6.10, 6.90, False, mats, n_panes=4)
    add_wall_y(mb_sh, +15.55, +15.85, +34.00 + GAP, +43.39, 0.0, Z_LINK_PAR, mats["brick_wslr"],
               openings=[(+35.5, +41.5, 2.65, 3.35), (+35.5, +41.5, 6.10, 6.90)])
    add_ribbon_win_y(mb_tr, mb_gl, +35.5, +41.5, +15.85, +15.55, 2.65, 3.35, True, mats, n_panes=4)
    add_ribbon_win_y(mb_tr, mb_gl, +35.5, +41.5, +15.85, +15.55, 6.10, 6.90, True, mats, n_panes=4)
    add_wall_x(mb_sh, +43.09, +43.39, -9.89, +15.54, 0.0, Z_LINK_PAR, mats["brick_wslr"])
    # Upper step-down brick closure wall at Y=+33.70..+34.00 cleanly sealing down to North Link roof (Z_LINK_ROOF..Z_PARAPET)!
    add_wall_x(mb_sh, +33.70, +34.00, -10.19, +15.54, Z_LINK_ROOF + GAP, Z_PARAPET, mats["brick_wslr"])
    mb_rf.add_box(-9.88, +15.53, +34.02, +43.07, Z_LINK_ROOF - 0.14, Z_LINK_ROOF, mats["roof_mem"])

    # =========================================================================
    # 3. ICONIC ATTACHED SOUTH GLASS RESEARCH GREENHOUSE (X=-1.60..+15.25, Y=-43.39..-31.86, Z=0..6.20 m!)
    # =========================================================================
    gx0, gx1, gy0, gy1 = -1.60, +15.25, -43.39, -31.86
    gkt = 0.26
    y_ridge = -35.80  # Asymmetric sloped glass gable ridge (exact sv_05_zoom & sv_06 match!)
    # Russet-brick knee wall (Z=0..1.12 m) + pale Indiana limestone sill coping (Z=1.124..1.20 m)!
    mb_gh.add_box(gx0, gx1, gy0, gy0 + gkt, 0.0, Z_GH_KNEE, mats["brick_wslr"])
    mb_gh.add_box(gx0, gx0 + gkt, gy0 + gkt + GAP, gy1, 0.0, Z_GH_KNEE, mats["brick_wslr"])
    mb_gh.add_box(gx1 - gkt, gx1, gy0 + gkt + GAP, gy1, 0.0, Z_GH_KNEE, mats["brick_wslr"])
    mb_gh.add_box(gx0 - 0.03, gx1 + 0.03, gy0 - 0.03, gy0 + gkt + 0.03, Z_GH_KNEE + GAP, Z_GH_KNEE + 0.08, mats["limestone"])
    mb_gh.add_box(gx0 - 0.03, gx0 + gkt + 0.03, gy0 + gkt + 0.035, gy1, Z_GH_KNEE + GAP, Z_GH_KNEE + 0.08, mats["limestone"])
    mb_gh.add_box(gx1 - gkt - 0.03, gx1 + 0.03, gy0 + gkt + 0.035, gy1, Z_GH_KNEE + GAP, Z_GH_KNEE + 0.08, mats["limestone"])
    # Galvanized aluminum glazed greenhouse walls (Z=1.204..3.15 m)
    add_ribbon_win_x(mb_gh, mb_gl, gx0 + 0.04, gx1 - 0.04, gy0, gy0 + 0.14, Z_GH_KNEE + 0.085, Z_GH_EAVE, True, mats, n_panes=12, mat_frame="alum_gh")
    add_ribbon_win_y(mb_gh, mb_gl, gy0 + 0.16, gy1 - 0.04, gx0, gx0 + 0.14, Z_GH_KNEE + 0.085, Z_GH_EAVE, False, mats, n_panes=8, mat_frame="alum_gh")
    add_ribbon_win_y(mb_gh, mb_gl, gy0 + 0.16, gy1 - 0.04, gx1, gx1 - 0.14, Z_GH_KNEE + 0.085, Z_GH_EAVE, True, mats, n_panes=8, mat_frame="alum_gh")
    # Asymmetric Sloped Glass Gable Roof + Galvanized Rafter Bars + Glazed Triangular West & East Gables!
    mb_gh.add_box(gx0, gx1, y_ridge - 0.06, y_ridge + 0.06, Z_GH_PEAK - 0.06, Z_GH_PEAK + 0.06, mats["alum_gh"])
    n_bay = 10
    for k in range(n_bay + 1):
        rx = gx0 + 0.07 + k * ((gx1 - gx0 - 0.14) / n_bay)
        mb_gh.add_beam((rx, gy0 + 0.14, Z_GH_EAVE + 0.065), (rx, y_ridge - 0.11, Z_GH_PEAK - 0.045), 0.055, 0.065, mats["alum_gh"])
        mb_gh.add_beam((rx, gy1 - 0.06, Z_GH_EAVE + 0.065), (rx, y_ridge + 0.11, Z_GH_PEAK - 0.045), 0.055, 0.065, mats["alum_gh"])
        if k < n_bay:
            rx_n = gx0 + 0.07 + (k + 1) * ((gx1 - gx0 - 0.14) / n_bay)
            mb_gl.add_quad((rx + 0.032, gy0 + 0.14, Z_GH_EAVE + 0.065), (rx_n - 0.032, gy0 + 0.14, Z_GH_EAVE + 0.065),
                           (rx_n - 0.032, y_ridge - 0.11, Z_GH_PEAK - 0.045), (rx + 0.032, y_ridge - 0.11, Z_GH_PEAK - 0.045), mats["glass_gh"])
            mb_gl.add_quad((rx_n - 0.032, gy1 - 0.06, Z_GH_EAVE + 0.065), (rx + 0.032, gy1 - 0.06, Z_GH_EAVE + 0.065),
                           (rx + 0.032, y_ridge + 0.11, Z_GH_PEAK - 0.045), (rx_n - 0.032, y_ridge + 0.11, Z_GH_PEAK - 0.045), mats["glass_gh"])
    # Glazed Triangular West & East Greenhouse Gables
    mb_gl.add_tri((gx0 + 0.07, gy1 - 0.06, Z_GH_EAVE + 0.04), (gx0 + 0.07, gy0 + 0.09, Z_GH_EAVE + 0.04),
                  (gx0 + 0.07, y_ridge, Z_GH_PEAK - 0.08), mats["glass_gh"])
    mb_gl.add_tri((gx1 - 0.07, gy0 + 0.09, Z_GH_EAVE + 0.04), (gx1 - 0.07, gy1 - 0.06, Z_GH_EAVE + 0.04),
                  (gx1 - 0.07, y_ridge, Z_GH_PEAK - 0.08), mats["glass_gh"])
    # Internal Galvanized Steel Roof Truss Ties spanning cleanly inside greenhouse!
    for tx in [0.4 + k * 2.8 for k in range(5)]:
        mb_gh.add_beam((tx, gy0 + 0.28, Z_GH_EAVE - 0.05), (tx, gy1 - 0.14, Z_GH_EAVE - 0.05), 0.05, 0.06, mats["alum_gh"])
        mb_gh.add_cyl_z(tx, y_ridge, Z_GH_EAVE - 0.015, Z_GH_PEAK - 0.12, 0.022, mats["alum_gh"], segs=8)

    # =========================================================================
    # 4. FLAT MEMBRANE LAB ROOF & ICONIC GALVANIZED FUME-HOOD EXHAUST SPINE (indiana_ortho_6in!)
    # =========================================================================
    mb_rf.add_box(-9.58, +15.53, -31.53, +33.68, Z_ROOF - 0.16, Z_ROOF, mats["roof_mem"])
    mb_rf.add_box(-15.03, -9.58 - GAP, +9.14, +33.68, Z_ROOF - 0.16, Z_ROOF, mats["roof_mem"])
    mb_rf.add_box(-15.53, -9.58 - GAP, -27.38, -15.02, Z_ROOF - 0.16, Z_ROOF, mats["roof_mem"])
    # Dark-bronze parapet cap strips
    mb_rf.add_box(+15.52, +15.88, -31.58, +34.03, Z_PARAPET + GAP, Z_PARAPET + 0.06, mats["bronze_dark"])
    mb_rf.add_box(-15.38, -15.02, +8.79, +34.03, Z_PARAPET + GAP, Z_PARAPET + 0.06, mats["bronze_dark"])
    mb_rf.add_box(-9.93, -9.57, -14.73, +8.78, Z_PARAPET + GAP, Z_PARAPET + 0.06, mats["bronze_dark"])
    mb_rf.add_box(-15.88, -15.52, -27.73, -14.67, Z_PARAPET + GAP, Z_PARAPET + 0.06, mats["bronze_dark"])
    # Iconic East-Spine Galvanized Laboratory Fume-Hood Exhaust Manifold + 3 Transverse Trunk Ducts + Strobic Stacks!
    mb_rf.add_box(+10.40, +13.80, -29.20, +30.50, Z_ROOF + 0.01, 11.45, mats["galv_steel"])
    for sy in [-26.0 + k * 7.6 for k in range(8)]:
        mb_rf.add_cyl_z(+12.10, sy, 11.454, 13.56, 0.44, mats["galv_steel"], segs=16, r_top=0.38)
        mb_rf.add_cyl_z(+12.10, sy, 13.564, 13.62, 0.42, mats["iron_black"], segs=16)
    for ty, tx0 in ((+28.0, -7.5), (+3.2, -7.2), (-24.5, -8.0)):
        mb_rf.add_box(tx0, +10.38, ty - 0.55, ty + 0.55, Z_ROOF + 0.18, 11.18, mats["galv_steel"])
        mb_rf.add_box(tx0 - 0.85, tx0 - 0.02, ty - 0.85, ty + 0.85, Z_ROOF + 0.01, 11.55, mats["galv_steel"])

    # =========================================================================
    # 5. SITE: S. UNIVERSITY ST. WALK, PURDUE MONOLITH SIGN, SW BENCH PLAZA & OAKS (sv_01..06!)
    # =========================================================================
    mb_st.add_box(-21.20, -18.60, -43.50, +42.50, 0.004, 0.06, mats["concrete"])  # S. University St. sidewalk
    mb_st.add_box(-18.58, -15.38, +28.20, +32.80, 0.004, 0.06, mats["concrete"])  # NW Main entry walk
    mb_st.add_box(-18.58, +16.20, -47.20, -44.60, 0.004, 0.06, mats["concrete"])  # South Agricultural Mall walk
    # Official Purdue Dark-Bronze & Gold Monolith Sign (X=-17.6, Y=+35.8, facing West toward S. University St.!)
    sx, sy = -17.40, +35.80
    mb_st.add_box(sx - 0.34, sx + 0.34, sy - 1.45, sy + 1.45, 0.006, 0.42, mats["brick_wslr"])
    mb_st.add_box(sx - 0.38, sx + 0.38, sy - 1.50, sy + 1.50, 0.424, 0.50, mats["limestone"])
    mb_st.add_box(sx - 0.12, sx + 0.12, sy - 1.32, sy + 1.32, 0.504, 1.98, mats["bronze_dark"])
    mb_st.add_quad((sx - 0.126, sy + 1.26, 0.56), (sx - 0.126, sy - 1.26, 0.56),
                   (sx - 0.126, sy - 1.26, 1.92), (sx - 0.126, sy + 1.26, 1.92), mats["tex_campus_sign"])
    mb_st.add_quad((sx + 0.126, sy - 1.26, 0.56), (sx + 0.126, sy + 1.26, 0.56),
                   (sx + 0.126, sy + 1.26, 1.92), (sx + 0.126, sy - 1.26, 1.92), mats["tex_campus_sign"])

    # SW Landscaped Pocket Plaza & Black-Steel Slatted Park Benches + Curbed Dark-Mulch Boxwood Planter Bed (sv_05_zoom!)
    mb_st.add_box(-17.40, -3.40, -43.00, -34.20, 0.004, 0.055, mats["paver_dark"])
    # Indiana Limestone Curbed Planter Bed along South Edge of SW Plaza (cleanly seated above pavers, zero overlap!)
    mb_st.add_box(-14.70, -3.80, -42.85, -42.73, 0.059, 0.26, mats["limestone"])
    mb_st.add_box(-14.70, -3.80, -41.67, -41.55, 0.059, 0.26, mats["limestone"])
    mb_st.add_box(-14.70, -14.58, -42.726, -41.674, 0.059, 0.26, mats["limestone"])
    mb_st.add_box(-3.92, -3.80, -42.726, -41.674, 0.059, 0.26, mats["limestone"])
    mb_st.add_box(-14.576, -3.924, -42.726, -41.674, 0.059, 0.21, mats["soil_dark"])
    for bx, by in ((-14.8, -39.2), (-11.6, -39.2), (-8.4, -39.2)):
        for lx in (bx - 0.72, bx + 0.72):
            mb_st.add_box(lx - 0.04, lx + 0.04, by - 0.24, by + 0.24, 0.06, 0.44, mats["iron_black"])
        mb_st.add_box(bx - 0.84, bx + 0.84, by - 0.26, by + 0.26, 0.444, 0.50, mats["iron_black"])
        mb_st.add_box(bx - 0.84, bx + 0.84, by + 0.20, by + 0.26, 0.504, 0.88, mats["iron_black"])

    # Foundation Boxwoods (110-frond shrubs) & 4 Balanced 1,050-Frond Purdue Campus Oaks (clear of curtain wall & sign!)
    for i, (fx, fy, fz, h, r, wm) in enumerate([
        (-17.4, +37.8, 0.0,   0.72, 0.60, True),  (-17.4, +33.8, 0.0,   0.72, 0.60, True),
        (-11.2, +5.4,  0.0,   0.80, 0.72, True),  (-11.2, -3.4,  0.0,   0.80, 0.72, True), (-11.2, -11.4, 0.0, 0.80, 0.72, True),
        (-13.5, -42.2, 0.214, 0.68, 0.52, False), (-10.7, -42.2, 0.214, 0.68, 0.52, False),
        (-7.9,  -42.2, 0.214, 0.68, 0.52, False), (-5.1,  -42.2, 0.214, 0.68, 0.52, False),
    ]):
        add_shrub(mb_fo, fx, fy, fz, h, r, mats["bark"], mats["leaf_green" if i % 2 == 0 else "leaf_mid"], seed=21 + i, with_mulch=wm)
    for i, (tx, ty, sc) in enumerate([
        (-14.6, +3.6,  1.25),   # Central West lawn oak (clear of NW curtain wall!)
        (-14.8, -9.2,  1.20),   # South-Central West lawn oak
        (-16.2, -35.8, 1.05),   # SW Pocket Plaza ornamental tree
        (+19.8, -36.5, 1.15),   # SE Greenhouse framing oak
    ]):
        add_campus_tree(mb_fo, tx, ty, 0.0, mats, scale=sc, seed=61 + i * 9)

    return [mb.finish(coll, root_obj) for mb in (mb_sh, mb_tr, mb_gl, mb_rf, mb_gh, mb_st, mb_fo)]
