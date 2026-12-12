"""Windsor Dining Court (FID 66) Exterior + Signature Marketplace Interior, Wood SW Annex & 3rd St. Circular Plaza."""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_tudor_win_u, add_tudor_win_v, glass_quad,
    add_opening_liners, add_iron_lantern, offset_convex_ring, _add_branch,
    add_dining_chair, add_spined_chair, add_shrub, add_campus_tree, add_invisible_area_light,
)

WT = 0.34


def build_dining_court(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, mb_fu, root_obj, col, mats):
    """Build Windsor Dining Court (FID 66): 1-story brick/TPO terrace + 2-story steep dark-slate gabled hall + full interior."""
    z_f1 = 0.30
    z_d1 = 3.70   # 1-story TPO terrace deck (LiDAR p50 = 3.59 m)
    z_par = 4.05  # Limestone-coped brick parapet
    z_eave = 7.40 # 2-story Dining Hall clerestory eave
    z_ridge = 11.55  # 2-story steep slate ridge (LiDAR p95 = 11.59 m!)

    # =========================================================================
    # 1. 1-STORY TERRACE BASE & MITERED POCKETS (Strictly clear of Warren Y<=21.38 & Vawter Y>=36.13!)
    # =========================================================================
    # Central hall + West Kitchen wing base footprint: X in [-25.2, +19.2], Y in [21.70, 35.80]
    mb_sh.add_box(-25.2, +19.2, 21.70, 35.80, 0.0, z_f1, mats["concrete"])
    # EXTERIOR-ONLY limestone water-table skirt (ZERO interior floor overlap -> reveals rich oak, slate & mosaic floors!)
    mb_tr.add_box(+18.86, +19.26, 21.64, 21.72, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])  # rest is enclosed by the SW wedge / SE terrace
    mb_tr.add_box(-16.20, +19.26, 35.78, 35.86, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(-25.26, -25.18, 21.64, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(+19.18, +19.26, 21.64, 35.86, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    # North Kitchen/ADA Restroom extension: X in [-25.2, -16.2], Y in [35.80, 38.60] (clear of Vawter L-end X=-11.39!)
    mb_sh.add_box(-25.2, -16.2, 35.80, 38.60, 0.0, z_f1, mats["concrete"])
    mb_tr.add_box(-25.26, -16.14, 38.58, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(-16.22, -16.14, 35.80, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    # East Bay Entrance Pavilion projecting to X=+20.30, Y=[26.6, 30.9] (exact GIS FID 66 East projection!)
    mb_sh.add_box(+19.2, +20.30, 26.60, 30.90, 0.0, z_f1, mats["limestone"])

    # NE & SE 1-story Dining Terrace Wings seated exactly FLUSH against the Warren / Vawter courtyard faces
    # (edge computed from the wing frames -> no slot between the terrace and the hall walls)
    fr_war_r = Frame(22.15, -13.59, 180.29).child(11.22, -4.72, -45.0)
    fr_vaw_l = Frame(21.83, 71.10, 0.29).child(-11.22, -4.72, 45.0)
    fr_wood_r = Frame(-55.70, -24.40, 90.29).child(11.22, -4.72, -45.0)
    W_W = 11.27
    p1 = fr_war_r.pt(31.30, -W_W - 0.005); p2 = fr_war_r.pt(0.39, -W_W - 0.005)
    q1 = fr_vaw_l.pt(-31.30, -W_W - 0.005); q2 = fr_vaw_l.pt(-0.24, -W_W - 0.005)
    se_poly = [(p1.x, 21.68), (p1.x, p1.y), (p2.x, p2.y), (18.85, p2.y), (18.85, 21.68)]
    ne_poly = [(q1.x, 35.82), (18.85, 35.82), (18.85, q2.y), (q2.x, q2.y), (q1.x, q1.y)]

    def _coping(pa, pb):
        # (pa -> pb) in CCW ring order: parapet sits on the wall head, outer face flush, limestone coping 0.04 proud
        dxe, dye = pb[0] - pa[0], pb[1] - pa[1]; Le = math.hypot(dxe, dye)
        nx, ny = -dye / Le * 0.17, dxe / Le * 0.17
        mb_tr.add_beam((pa[0] + nx, pa[1] + ny, z_d1 + 0.185), (pb[0] + nx, pb[1] + ny, z_d1 + 0.185), 0.34, 0.32, mats["brick_tudor"])
        mb_tr.add_beam((pa[0] + nx, pa[1] + ny, z_par + 0.04), (pb[0] + nx, pb[1] + ny, z_par + 0.04), 0.42, 0.10, mats["limestone"])

    for poly in (se_poly, ne_poly):
        mb_sh.add_prism(poly, 0.0, z_d1, mats["brick_tudor"])
        mb_tr.add_prism(offset_convex_ring(poly, 0.02), z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
    _coping((18.85, p2.y), (18.85, 21.68))
    _coping((18.85, 35.82), (18.85, q2.y))

    # SW 1-Story Brick Connector, flush against the Wood right-wing END wall (edge from the Wood frame)
    w_a = fr_wood_r.pt(32.0 + 0.005, 0.0); w_b = fr_wood_r.pt(32.0 + 0.005, -W_W)
    def _y_on(pa, pb, x):
        return pa.y + (x - pa.x) * (pb.y - pa.y) / (pb.x - pa.x)
    y_w252, y_w21 = _y_on(w_a, w_b, -25.20), _y_on(w_a, w_b, -21.00)
    # Dining FID 66 SW wedge: bounded by x=-21, the Warren end-wall plane (extended SW) and y=21.68
    e_out = fr_war_r.pt(31.305, 0.0); e_cy = fr_war_r.pt(31.305, -W_W)
    y_a = _y_on(e_out, e_cy, -21.00)
    sw_conn = [(-25.20, 21.68), (-25.20, y_w252), (-21.00, y_w21), (-21.00, y_a), (-21.00, 21.68)]
    mb_sh.add_prism([(-25.20, 21.68), (-25.20, y_w252), (-21.00, y_w21), (-21.00, 21.68)], 0.0, z_d1, mats["brick_tudor"])
    mb_tr.add_prism([(-25.18, 21.68), (-25.18, y_w252 + 0.03), (-21.00, y_w21 + 0.03), (-21.00, 21.68)],
                    z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
    _coping((-21.00, y_w21 + 0.02), (-21.00, y_a))
    # West lobe of FID 66 (to (-32.4, 17.4)) -- solid 1-storey brick service block, coped
    y_lobe = 15.50 - (30.40 - 25.20)
    lobe = [(-30.40, 15.50), (-25.205, y_lobe), (-25.205, 23.90), (-26.00, 23.90), (-32.40, 17.40)]
    mb_sh.add_prism(lobe, 0.0, z_d1, mats["brick_tudor"])
    mb_tr.add_prism(offset_convex_ring(lobe, 0.02), z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
    _coping((-25.20, y_lobe), (-25.20, y_w252 + 0.02))
    for i in (0, 2, 3, 4):
        _coping(lobe[i], lobe[(i + 1) % 5])
    # two oak service doors + louvre on the lobe's west faces
    fr_lb, L_lb = Frame(-32.40, 17.40, math.degrees(math.atan2(23.90 - 17.40, -26.00 + 32.40))), math.hypot(6.4, 6.5)
    mb_tr.add_box(3.0, 4.1, -0.06, 0.0, 0.0, 2.30, mats["door_oak_dk"], fr=fr_lb)
    mb_tr.add_box(2.86, 4.24, -0.10, 0.0, 2.30, 2.48, mats["limestone"], fr=fr_lb)
    mb_tr.add_box(6.2, 7.6, -0.05, 0.0, 1.70, 2.60, mats["hvac_gray"], fr=fr_lb)
    for k in range(6):
        mb_tr.add_box(6.25, 7.55, -0.08, -0.05, 1.78 + k * 0.14, 1.82 + k * 0.14, mats["iron_black"], fr=fr_lb)

    # Hollow SW wedge room (built in the Warren right-wing frame: its exposed wall continues the Warren end plane,
    # u in [31.305, 31.645], facing -u towards the Wood/Warren courtyard, with three leaded Tudor windows)
    wedge = [(-21.00, y_a), (e_out.x, e_out.y), (e_cy.x, e_cy.y), (e_cy.x, 21.68), (-21.00, 21.68)]
    i_out = fr_war_r.pt(31.305 + WT, 0.0); i_cy = fr_war_r.pt(31.305 + WT, -W_W)
    wedge_in = [(-20.995, _y_on(i_out, i_cy, -20.995)), (i_out.x, i_out.y), (i_cy.x, i_cy.y), (e_cy.x, 21.675), (-20.995, 21.675)]
    mb_sh.add_prism(wedge_in, 0.0, z_f1, mats["concrete"])
    mb_sh.add_prism(wedge_in, z_d1 - 0.16, z_d1, mats["concrete"])
    mb_tr.add_prism(offset_convex_ring(wedge, 0.02), z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
    # v of the x=-21 corner in the Warren frame
    dx, dy = -21.00 - fr_war_r.ox, y_a - fr_war_r.oy
    v_a = -dx * fr_war_r.s + dy * fr_war_r.c
    uw0, uw1 = 31.305, 31.305 + WT
    wd_ops = [(vc - 0.80, vc + 0.80, z_f1 + 0.95, z_f1 + 2.85) for vc in (0.26 * v_a, 0.52 * v_a, 0.78 * v_a)]
    add_wall_v(mb_sh, uw0, uw1, -W_W, v_a, z_f1, z_d1, mats["brick_tudor"], openings=wd_ops, fr=fr_war_r)
    add_wall_v(mb_sh, uw0, uw1, 0.0, v_a, 0.0, z_f1, mats["brick_tudor"], fr=fr_war_r)
    mb_tr.add_box(uw0 - 0.05, uw0 + 0.02, 0.0, v_a, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_war_r)
    for (va, vb, za, zb) in wd_ops:
        add_tudor_win_v(mb_tr, mb_gl, va, vb, uw0, uw1, za, zb, False, mats, n_cols=2, fr=fr_war_r)
    mb_tr.add_beam((uw0 + 0.17, 0.0, z_d1 + 0.185), (uw0 + 0.17, v_a, z_d1 + 0.185), 0.34, 0.32, mats["brick_tudor"], fr=fr_war_r)
    mb_tr.add_beam((uw0 + 0.17, -0.02, z_par + 0.04), (uw0 + 0.17, v_a, z_par + 0.04), 0.42, 0.10, mats["limestone"], fr=fr_war_r)
    # wedge interior: oak floor, ceiling, plaster liners, an overflow dining room
    mb_in.add_prism(wedge_in, z_f1 + GAP, z_f1 + 0.015, mats["oak_floor"])
    mb_in.add_prism(wedge_in, z_d1 - 0.184, z_d1 - 0.162, mats["ceil_white"])
    add_wall_v(mb_in, uw1 + 0.004, uw1 + 0.026, -W_W + 0.4, v_a - 0.02, z_f1 + GAP, z_d1 - 0.18, mats["drywall"],
               openings=wd_ops, fr=fr_war_r)
    mb_in.add_box(-20.996, -20.974, y_a + 0.05, 21.66, z_f1 + GAP, z_d1 - 0.18, mats["drywall"])
    mb_in.add_box(-20.97, e_cy.x - 0.02, 21.656, 21.676, z_f1 + GAP, z_d1 - 0.18, mats["drywall"])
    for (tx, ty) in ((-16.2, 15.6), (-12.6, 18.4), (-17.6, 19.6)):
        mb_fu.add_box(tx - 0.75, tx + 0.75, ty - 0.45, ty + 0.45, z_f1 + 0.74, z_f1 + 0.79, mats["wood_oak"])
        for lx in (tx - 0.62, tx + 0.62):
            for ly in (ty - 0.33, ty + 0.33):
                mb_fu.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_f1 + 0.02, z_f1 + 0.736, mats["metal_dark"])
        for cx in (tx - 0.38, tx + 0.38):
            add_dining_chair(mb_fu, cx, ty - 0.72, z_f1 + 0.02, +90.0, mats["wood_oak"], mats["fabric_gold"])
            add_dining_chair(mb_fu, cx, ty + 0.72, z_f1 + 0.02, -90.0, mats["wood_oak"], mats["fabric_gold"])
    add_invisible_area_light("L_Dining_SW_Room", (-15.0, 16.5, z_d1 - 0.30), 5.0, 4.0, 260.0, (1.0, 0.94, 0.84), root_obj, col)

    # =========================================================================
    # 2. 1-STORY WEST KITCHEN & ADA RESTROOM SHELL (X in [-25.2, -15.8], Y in [21.70, 38.60])
    # =========================================================================
    k_s_ops = []  # kitchen south wall is now enclosed by the FID 66 SW wedge room (solid party wall)
    k_n_ops = [(-22.8, -20.8, z_f1 + 1.25, z_f1 + 2.55)]  # Frosted ADA Restroom exterior window!
    k_w_ops = [(24.5, 26.5, z_f1 + 1.05, z_f1 + 2.55), (30.5, 32.5, z_f1 + 1.05, z_f1 + 2.55)]
    add_wall_u(mb_sh, 21.70, 21.70 + WT, -25.2, -15.8, z_f1 + 0.064, z_d1, mats["brick_tudor"], openings=k_s_ops)
    add_wall_u(mb_sh, 38.60 - WT, 38.60, -25.2, -16.2, z_f1 + 0.064, z_d1, mats["brick_tudor"], openings=k_n_ops)
    add_wall_v(mb_sh, -25.2, -25.2 + WT, 21.70 + WT + GAP, 38.60 - WT - GAP, z_f1 + 0.064, z_d1, mats["brick_tudor"], openings=k_w_ops)
    add_wall_v(mb_sh, -16.2 - WT, -16.2, 35.80 + GAP, 38.60 - WT - GAP, z_f1 + 0.064, z_d1, mats["brick_tudor"])
    for (ua, ub, za, zb) in k_s_ops:
        add_tudor_win_u(mb_tr, mb_gl, ua, ub, 21.70, 21.70 + WT, za, zb, False, mats, n_cols=2)
    for (ua, ub, za, zb) in k_n_ops:
        add_tudor_win_u(mb_tr, mb_gl, ua, ub, 38.60, 38.60 - WT, za, zb, True, mats, n_cols=2, frosted=True)
    for (va, vb, za, zb) in k_w_ops:
        add_tudor_win_v(mb_tr, mb_gl, va, vb, -25.2, -25.2 + WT, za, zb, False, mats, n_cols=2)
    # Flat light-gray TPO roof deck over West Kitchen/Restroom + Limestone Parapet + Screened Rooftop HVAC!
    mb_sh.add_box(-25.18, -15.82, 21.72, 35.78, z_d1 - 0.16, z_d1, mats["concrete"])
    mb_sh.add_box(-25.18, -16.22, 35.78, 38.58, z_d1 - 0.16, z_d1, mats["concrete"])
    mb_tr.add_box(-25.10, -15.86, 21.78, 35.72, z_d1 + GAP, z_d1 + 0.08, mats["tpo_roof"])
    mb_tr.add_box(-25.10, -16.26, 35.72, 38.52, z_d1 + GAP, z_d1 + 0.08, mats["tpo_roof"])
    # Parapet rails on West/North/South edges of West Kitchen deck
    mb_sh.add_box(-25.20, -24.88, 21.70, 38.60, z_d1 + GAP, z_par - 0.08, mats["brick_tudor"])
    mb_tr.add_box(-25.24, -24.84, 21.66, 38.64, z_par - 0.076, z_par + 0.02, mats["limestone"])
    mb_sh.add_box(-24.87, -15.85, 21.70, 22.02, z_d1 + GAP, z_par - 0.08, mats["brick_tudor"])
    mb_tr.add_box(-24.87, -15.85, 21.66, 22.06, z_par - 0.076, z_par + 0.02, mats["limestone"])
    mb_sh.add_box(-24.87, -16.20, 38.28, 38.60, z_d1 + GAP, z_par - 0.08, mats["brick_tudor"])
    mb_tr.add_box(-24.87, -16.16, 38.24, 38.64, z_par - 0.076, z_par + 0.02, mats["limestone"])
    # Screened Rooftop HVAC units on West kitchen TPO terrace (visible on indiana_2023_6in_windsor.jpg!)
    mb_tr.add_box(-23.2, -18.2, 24.0, 27.6, z_d1 + 0.085, z_d1 + 1.45, mats["hvac_gray"])
    mb_tr.add_box(-23.2, -18.2, 29.2, 33.4, z_d1 + 0.085, z_d1 + 1.55, mats["hvac_gray"])
    for sx0, sx1, sy0, sy1 in ((-23.6, -17.8, 23.6, 23.75), (-23.6, -17.8, 33.75, 33.90),
                               (-23.6, -23.45, 23.76, 33.74), (-17.95, -17.8, 23.76, 33.74)):
        mb_tr.add_box(sx0, sx1, sy0, sy1, z_d1 + 0.085, z_d1 + 1.78, mats["bronze_frame"])

    # =========================================================================
    # 3. 2-STORY STEEP DARK-SLATE GABLED DINING PAVILION (X=[-15.8, +19.2], Y=[21.70, 35.80], Z=0.30..11.55 m!)
    # =========================================================================
    # Rhythmic tall Tudor dining windows on 1F (open-air bays xb<=-4.0, strictly clear of flush SE/NE attached terrace wings!) + ALL 8 2F Clerestory bays!
    xs_bays = [-13.4, -9.2, -5.0, -0.8, +3.4, +7.6, +11.8, +16.0]
    dn_ops_s, dn_ops = [], []
    for xb in xs_bays:
        if xb <= -4.5:
            dn_ops.append((xb - 1.15, xb + 1.15, z_f1 + 0.85, z_f1 + 3.15))  # Tall 1F dining hall windows (north only)
        dn_ops.append((xb - 1.00, xb + 1.00, z_d1 + 0.70, z_eave - 0.65))  # 2F Clerestory windows
        dn_ops_s.append((xb - 1.00, xb + 1.00, z_d1 + 0.70, z_eave - 0.65))
    add_wall_u(mb_sh, 21.70, 21.70 + WT, -15.8, +19.2, z_f1 + 0.064, z_eave, mats["brick_tudor"], openings=dn_ops_s)
    add_wall_u(mb_sh, 35.80 - WT, 35.80, -15.8, +19.2, z_f1 + 0.064, z_eave, mats["brick_tudor"], openings=dn_ops)
    for (xa, xb, za, zb) in dn_ops_s:
        add_tudor_win_u(mb_tr, mb_gl, xa, xb, 21.70, 21.70 + WT, za, zb, False, mats, n_cols=3, transom=(za < z_d1))
    for (xa, xb, za, zb) in dn_ops:
        add_tudor_win_u(mb_tr, mb_gl, xa, xb, 35.80, 35.80 - WT, za, zb, True, mats, n_cols=3, transom=(za < z_d1))

    # East Facade (X = +19.2) — GRAND TUDOR LIMESTONE DINING COURT ENTRY PORTAL facing Central Quad!
    e_door = (27.30, 30.20, z_f1, z_f1 + 3.10)
    e_wins = [(23.2, 25.6, z_f1 + 0.90, z_f1 + 3.10), (31.9, 34.3, z_f1 + 0.90, z_f1 + 3.10),
              (26.2, 31.3, z_d1 + 0.80, z_eave - 0.60)]
    add_wall_v(mb_sh, 19.2 - WT, 19.2, 21.70 + WT + GAP, 35.80 - WT - GAP, z_f1 + 0.064, z_eave, mats["brick_tudor"], openings=[e_door] + e_wins)
    for (va, vb, za, zb) in e_wins:
        add_tudor_win_v(mb_tr, mb_gl, va, vb, 19.2, 19.2 - WT, za, zb, True, mats, n_cols=(4 if (vb - va) > 3.0 else 2), transom=(za < z_d1))
    # Grand Limestone Tudor Portal Surround + WINDSOR DINING COURT Carved Lintel + Glazed Double Oak Doors!
    mb_tr.add_box(19.205, 19.75, 26.60, 27.32, z_f1, z_f1 + 3.75, mats["limestone"])
    mb_tr.add_box(19.205, 19.75, 30.18, 30.90, z_f1, z_f1 + 3.75, mats["limestone"])
    mb_tr.add_box(19.205, 19.82, 26.55, 30.95, z_f1 + 3.12, z_f1 + 3.92, mats["limestone"])
    # Forward-reading WINDSOR DINING COURT sign facing +X East!
    mb_tr.add_quad((19.83, 27.15, z_f1 + 3.22), (19.83, 30.35, z_f1 + 3.22),
                   (19.83, 30.35, z_f1 + 3.82), (19.83, 27.15, z_f1 + 3.82), mats["tex_dining_sign"])
    # Double oak & glass entrance doors (glazed upper lights + interior oak jamb casing + brushed-brass panic push-bars!)
    mb_tr.add_box(18.82, 19.18, 27.24, 27.33, z_f1, z_f1 + 3.16, mats["door_oak_dk"])  # Full-depth oak jamb wrap (0 brick edge!)
    mb_tr.add_box(18.82, 19.18, 30.17, 30.26, z_f1, z_f1 + 3.16, mats["door_oak_dk"])
    mb_tr.add_box(18.82, 19.18, 27.24, 30.26, z_f1 + 3.09, z_f1 + 3.18, mats["door_oak_dk"])
    for y0, y1 in ((27.34, 28.72), (28.78, 30.16)):
        mb_tr.add_box(19.00, 19.16, y0, y1, z_f1 + 0.015, z_f1 + 1.05, mats["door_oak_dk"])
        mb_tr.add_box(19.00, 19.16, y0, y0 + 0.14, z_f1 + 1.054, z_f1 + 3.08, mats["door_oak_dk"])
        mb_tr.add_box(19.00, 19.16, y1 - 0.14, y1, z_f1 + 1.054, z_f1 + 3.08, mats["door_oak_dk"])
        mb_tr.add_box(19.00, 19.16, y0 + 0.144, y1 - 0.144, z_f1 + 2.94, z_f1 + 3.08, mats["door_oak_dk"])
        mb_tr.add_box(18.92, 18.99, y0 + 0.16, y1 - 0.16, z_f1 + 0.96, z_f1 + 1.03, mats["brass_gold"])  # Interior panic push-bar!
        glass_quad(mb_gl, y0 + 0.15, y1 - 0.15, -19.08, z_f1 + 1.06, z_f1 + 2.93, False, mats["glass"], fr=Frame(0.0, 0.0, 90.0))
    # Brass handles + copper entry lanterns + 2 broad limestone steps
    for yh in (28.60, 28.90):
        mb_tr.add_cyl_z(19.20, yh, z_f1 + 1.02, z_f1 + 1.38, 0.018, mats["brass_gold"], segs=8)
    for yl in (26.96, 30.54):
        add_iron_lantern(mb_tr, yl, -19.82, z_f1 + 2.40, +1.0, mats, fr=Frame(0.0, 0.0, 90.0))
    mb_tr.add_box(20.30, 20.85, 26.80, 30.70, 0.0, z_f1 * 0.55, mats["limestone"])

    # West Clerestory Wall (X = -15.8) above Kitchen roof + Open Dining-to-Kitchen Pass-Throughs below z_d1!
    add_wall_v(mb_sh, -15.8, -15.8 + WT, 21.70 + WT + GAP, 35.80 - WT - GAP, z_d1 + GAP, z_eave, mats["brick_tudor"],
               openings=[(25.5, 32.0, z_d1 + 0.85, z_eave - 0.65)])
    add_tudor_win_v(mb_tr, mb_gl, 25.5, 32.0, -15.8, -15.8 + WT, z_d1 + 0.85, z_eave - 0.65, False, mats, n_cols=4)
    # Partition between Serving Area and Kitchen below z_d1 (SOLID behind Brick Pizza Oven Y=22.08..25.30 — ZERO sky/window peek!)
    add_wall_v(mb_in, -15.8 + 0.04, -15.8 + 0.24, 22.06, 35.44, z_f1 + GAP, z_d1 - 0.160, mats["drywall"],
               openings=[(25.35, 26.85, z_f1, z_f1 + 2.35), (27.40, 30.80, z_f1 + 1.05, z_f1 + 2.30), (32.60, 34.40, z_f1, z_f1 + 2.35)])

    # Steep Charcoal-Brown Slate Pitched Roof over 2-Story Dining Hall (X=[-16.1, +19.5], Y=[21.38..36.12], Z=7.34..11.55 m!)
    ym = 28.75
    guv = ((0, 0), (7.0, 0), (3.5, (z_ridge - z_eave) * 0.5))
    # East & West brick gable triangles + limestone rake coping + finals
    for xg, sgn in ((19.2, +1), (-15.8, -1)):
        x_in = xg - WT * sgn
        if sgn > 0:
            mb_sh.add_tri((xg, 21.70, z_eave + GAP), (xg, 35.80, z_eave + GAP), (xg, ym, z_ridge + 0.18), mats["brick_tudor"], uvs=guv)
            mb_sh.add_tri((x_in, 35.80, z_eave + GAP), (x_in, 21.70, z_eave + GAP), (x_in, ym, z_ridge + 0.18), mats["brick_tudor"], uvs=guv)
        else:
            mb_sh.add_tri((xg, 35.80, z_eave + GAP), (xg, 21.70, z_eave + GAP), (xg, ym, z_ridge + 0.18), mats["brick_tudor"], uvs=guv)
            mb_sh.add_tri((x_in, 21.70, z_eave + GAP), (x_in, 35.80, z_eave + GAP), (x_in, ym, z_ridge + 0.18), mats["brick_tudor"], uvs=guv)
        mb_tr.add_beam((xg, 21.62, z_eave + 0.10), (xg, ym - 0.14, z_ridge + 0.22), 0.28, 0.18, mats["limestone"])
        mb_tr.add_beam((xg, 35.88, z_eave + 0.10), (xg, ym + 0.14, z_ridge + 0.22), 0.28, 0.18, mats["limestone"])
        mb_tr.add_cyl_z(xg, ym, z_ridge + 0.24, z_ridge + 0.68, 0.15, mats["limestone"], segs=10, r_top=0.08)
    ruv = ((0, 0), (17.8, 0), (17.8, 4.2), (0, 4.2))
    mb_rf.add_quad((-16.1, 21.40, z_eave - 0.06), (+19.5, 21.40, z_eave - 0.06), (+19.5, ym, z_ridge), (-16.1, ym, z_ridge), mats["slate_roof"], uvs=ruv)
    mb_rf.add_quad((+19.5, 36.10, z_eave - 0.06), (-16.1, 36.10, z_eave - 0.06), (-16.1, ym, z_ridge), (+19.5, ym, z_ridge), mats["slate_roof"], uvs=ruv)
    # Interior warm timber-lined cathedral ceiling underside (extended tightly to East/West gable walls -> 0 upper brick sliver!)
    mb_in.add_quad((+18.92, 22.04, z_eave - 0.12), (-15.50, 22.04, z_eave - 0.12), (-15.50, ym, z_ridge - 0.34), (+18.92, ym, z_ridge - 0.34), mats["ceil_white"])
    mb_in.add_quad((-15.50, 35.46, z_eave - 0.12), (+18.92, 35.46, z_eave - 0.12), (+18.92, ym, z_ridge - 0.34), (-15.50, ym, z_ridge - 0.34), mats["ceil_white"])
    # Interior cream-plaster East gable triangle sealing upper East gable cleanly inside Check-in Lobby!
    mb_in.add_tri((18.84, 35.46, z_eave - 0.18), (18.84, 22.04, z_eave - 0.18), (18.84, ym, z_ridge - 0.34), mats["drywall"])
    # 7 Exposed Tudor Dark-Oak Hammer-Beam Roof Trusses spanning Dining Hall!
    for xt in (-12.0, -7.2, -2.4, +2.4, +7.2, +12.0, +16.4):
        mb_in.add_box(xt - 0.14, xt + 0.14, 22.10, 35.40, z_eave - 0.32, z_eave - 0.04, mats["wood_walnut"])
        mb_in.add_box(xt - 0.12, xt + 0.12, ym - 0.12, ym + 0.12, z_eave - 0.036, z_ridge - 0.42, mats["wood_walnut"])
        mb_in.add_beam((xt, 22.25, z_eave - 0.06), (xt, ym - 0.18, z_ridge - 0.46), 0.24, 0.24, mats["wood_walnut"])
        mb_in.add_beam((xt, 35.25, z_eave - 0.06), (xt, ym + 0.18, z_ridge - 0.46), 0.24, 0.24, mats["wood_walnut"])
        # Hanging brass chandelier lantern from each truss center!
        mb_fu.add_cyl_z(xt, ym, z_eave - 2.15, z_eave - 0.33, 0.025, mats["bronze_frame"], segs=8)
        mb_fu.add_cyl_z(xt, ym, z_eave - 2.55, z_eave - 2.15, 0.34, mats["lamp_glow"], segs=32)
        mb_fu.add_cyl_z(xt, ym, z_eave - 2.60, z_eave - 2.55, 0.38, mats["brass_gold"], segs=32)
    # Interior drywall liners on South, North, East, West Dining Hall walls + Baseboards!
    add_wall_u(mb_in, 22.046, 22.066, -15.44, 18.84, z_f1 + GAP, z_eave - 0.18, mats["drywall"], openings=dn_ops_s)
    # West clerestory wall + west gable: plaster inside (no exposed brick reveal above the kitchen roof)
    add_wall_v(mb_in, -15.456, -15.436, 22.07, 35.43, z_d1 - 0.18, z_eave - 0.12, mats["drywall"],
               openings=[(25.5, 32.0, z_d1 + 0.85, z_eave - 0.65)])
    mb_in.add_tri((-15.44, 22.04, z_eave - 0.18), (-15.44, 35.46, z_eave - 0.18), (-15.44, ym, z_ridge - 0.34), mats["drywall"])
    add_wall_u(mb_in, 35.434, 35.454, -15.44, 18.84, z_f1 + GAP, z_eave - 0.18, mats["drywall"], openings=dn_ops)
    add_wall_v(mb_in, 18.834, 18.854, 22.07, 35.43, z_f1 + GAP, z_eave - 0.18, mats["drywall"], openings=[e_door] + e_wins)
    mb_in.add_box(-15.44, 18.84, 22.07, 22.10, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"])
    mb_in.add_box(-15.44, 18.84, 35.40, 35.43, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"])

    # =========================================================================
    # 4. SIGNATURE MARKETPLACE DINING COURT INTERIOR (Lobby, Seating, 5 Stations, Kitchen & 4-Wall ADA Bath!)
    # =========================================================================
    # Floor zones: Check-in Lobby (slate), Marketplace Seating (warm oak), Serving Stations (mosaic), Kitchen (quarry tile)
    mb_in.add_box(+12.2, +18.82, 22.08, 35.42, z_f1 + GAP, z_f1 + 0.018, mats["slate_tile"])
    mb_in.add_box(-5.2, +12.18, 22.08, 35.42, z_f1 + GAP, z_f1 + 0.018, mats["oak_floor"])
    mb_in.add_box(-15.42, -5.22, 22.08, 35.42, z_f1 + GAP, z_f1 + 0.018, mats["mosaic_tile"])
    mb_in.add_box(-24.82, -15.82, 22.08, 34.86, z_f1 + GAP, z_f1 + 0.018, mats["mosaic_tile"])

    # A. Check-In Lobby (+12.2..+18.82): Articulated Shaker walnut desk w/ toe-kick, glowing POS & Swipe screens facing entrants!
    mb_fu.add_box(+14.84, +15.76, 26.82, 30.68, z_f1 + 0.02, z_f1 + 0.12, mats["metal_dark"])  # Toe-kick
    mb_fu.add_box(+14.80, +15.80, 26.80, 30.70, z_f1 + 0.124, z_f1 + 1.06, mats["wood_walnut"])
    for py0, py1 in ((27.05, 28.05), (28.25, 29.25), (29.45, 30.45)):
        mb_fu.add_box(+14.77, +14.80, py0, py1, z_f1 + 0.22, z_f1 + 0.94, mats["wood_oak"])
        mb_fu.add_box(+15.80, +15.83, py0, py1, z_f1 + 0.22, z_f1 + 0.94, mats["wood_oak"])
    mb_fu.add_box(+14.72, +15.92, 26.72, 30.78, z_f1 + 1.064, z_f1 + 1.12, mats["marble_top"])
    mb_fu.add_box(+15.10, +15.26, 28.45, 29.15, z_f1 + 1.19, z_f1 + 1.56, mats["metal_dark"])
    mb_fu.add_box(+15.14, +15.22, 28.74, 28.86, z_f1 + 1.124, z_f1 + 1.186, mats["metal_dark"])
    mb_fu.add_quad((+15.092, 29.12, z_f1 + 1.22), (+15.092, 28.48, z_f1 + 1.22),
                   (+15.092, 28.48, z_f1 + 1.53), (+15.092, 29.12, z_f1 + 1.53), mats["monitor_scr"])
    mb_fu.add_quad((+15.268, 28.48, z_f1 + 1.22), (+15.268, 29.12, z_f1 + 1.22),
                   (+15.268, 29.12, z_f1 + 1.53), (+15.268, 28.48, z_f1 + 1.53), mats["tex_swipe"])
    mb_fu.add_box(+15.08, +15.28, 27.45, 27.90, z_f1 + 1.125, z_f1 + 1.42, mats["metal_dark"])
    mb_fu.add_quad((+15.072, 27.88, z_f1 + 1.16), (+15.072, 27.47, z_f1 + 1.16),
                   (+15.072, 27.47, z_f1 + 1.39), (+15.072, 27.88, z_f1 + 1.39), mats["tex_swipe"])
    # Framed Purdue Seal Banner, Windsor Dining Banner & Directory on Lobby North & South walls!
    mb_fu.add_box(+14.42, +16.98, 35.34, 35.42, z_f1 + 1.48, z_f1 + 3.12, mats["wood_walnut"])
    mb_fu.add_quad((+14.5, 35.332, z_f1 + 1.55), (+16.9, 35.332, z_f1 + 1.55),
                   (+16.9, 35.332, z_f1 + 3.05), (+14.5, 35.332, z_f1 + 3.05), mats["tex_purdue_crest"])
    mb_fu.add_quad((+12.2, 35.38, z_f1 + 1.75), (+9.2, 35.38, z_f1 + 1.75),
                   (+9.2, 35.38, z_f1 + 3.05), (+12.2, 35.38, z_f1 + 3.05), mats["tex_dining_banner"])
    mb_fu.add_quad((+16.9, 22.12, z_f1 + 1.65), (+14.1, 22.12, z_f1 + 1.65),
                   (+14.1, 22.12, z_f1 + 3.05), (+16.9, 22.12, z_f1 + 3.05), mats["tex_dining_sign"])
    # Lobby waiting benches
    for yb in (23.6, 33.9):
        mb_fu.add_box(+14.0, +17.2, yb - 0.30, yb + 0.30, z_f1 + 0.44, z_f1 + 0.50, mats["wood_oak"])
        for xl in (14.25, 16.95):
            mb_fu.add_box(xl - 0.05, xl + 0.05, yb - 0.25, yb + 0.25, z_f1 + 0.02, z_f1 + 0.436, mats["metal_dark"])

    # B. Grand Marketplace Seating Hall (-5.2..+12.18): 9 Long Butcher-Block Tables + 36 Spined Dining Chairs + Beverage Island!
    for tx in (-2.4, +2.6, +7.6):
        for ty in (24.4, 28.75, 33.1):
            mb_fu.add_box(tx - 1.35, tx + 1.35, ty - 0.55, ty + 0.55, z_f1 + 0.74, z_f1 + 0.79, mats["wood_oak"])
            for lx in (tx - 1.15, tx + 1.15):
                for ly in (ty - 0.42, ty + 0.42):
                    mb_fu.add_box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, z_f1 + 0.02, z_f1 + 0.736, mats["metal_dark"])
            for cx in (tx - 0.72, tx + 0.72):
                add_dining_chair(mb_fu, cx, ty - 0.88, z_f1 + 0.02, +90.0, mats["wood_oak"], mats["fabric_gold"])
                add_dining_chair(mb_fu, cx, ty + 0.88, z_f1 + 0.02, -90.0, mats["wood_oak"], mats["fabric_gold"])
            # Tableware (ceramic plates & water glasses!)
            for px in (tx - 0.70, tx + 0.70):
                mb_fu.add_cyl_z(px, ty - 0.26, z_f1 + 0.794, z_f1 + 0.818, 0.13, mats["porcelain"], segs=24)
                mb_fu.add_cyl_z(px, ty + 0.26, z_f1 + 0.794, z_f1 + 0.818, 0.13, mats["porcelain"], segs=24)
    # Central Beverage & Coffee Station (+10.8, 28.75)
    mb_fu.add_box(+10.3, +11.6, 26.8, 30.7, z_f1 + 0.02, z_f1 + 0.92, mats["wood_walnut"])
    mb_fu.add_box(+10.24, +11.66, 26.74, 30.76, z_f1 + 0.924, z_f1 + 0.98, mats["stainless"])
    for yd in (27.6, 28.75, 29.9):
        mb_fu.add_box(+10.65, +11.25, yd - 0.34, yd + 0.34, z_f1 + 0.985, z_f1 + 1.62, mats["stainless"])
        mb_fu.add_box(+10.58, +10.646, yd - 0.28, yd + 0.28, z_f1 + 1.15, z_f1 + 1.52, mats["metal_dark"])

    # C. 5 Signature Marketplace Serving Stations (-15.0..-6.0): Limestone/Stainless Counters, Sneeze Guards, Chafing Pans & Menu Boards!
    stations = [
        (-13.8, 23.6, "tex_menu_portobello", True),   # Portobello Road (Pizza & Pasta)
        (-13.8, 28.75, "tex_menu_burlington", False), # Burlington Deli
        (-13.8, 33.9, "tex_menu_abbey", False),       # Abbey Road (Vegetarian/Stir-Fry)
        (-8.6,  24.2, "tex_menu_chelsea", False),     # Chelsea's (Comfort & Carvery)
        (-8.6,  33.3, "tex_menu_piccadilly", False),  # Piccadilly (Burrito/Salad Bar)
    ]
    import random as _rnd
    st_food = {
        "tex_menu_portobello": ("food_pasta", "food_sauce", "food_greens", "food_corn"),
        "tex_menu_burlington": ("food_roast", "food_greens", "food_rice", "food_corn"),
        "tex_menu_abbey":      ("food_greens", "food_rice", "food_corn", "food_sauce"),
        "tex_menu_chelsea":    ("food_roast", "food_pasta", "food_rice", "food_greens"),
        "tex_menu_piccadilly": ("food_rice", "food_sauce", "food_greens", "food_corn"),
    }
    for si, (sx, sy, mkey, is_pizza) in enumerate(stations):
        rng = _rnd.Random(4100 + si * 37)
        zt0, zt1 = z_f1 + 0.800, z_f1 + 0.900    # stainless top frame (hotel-pan wells cut through it)
        # Counter body: charcoal toe-kick, limestone body, walnut Shaker panels on the guest (+X) face
        mb_fu.add_box(sx - 0.86, sx + 0.86, sy - 1.52, sy + 1.52, z_f1 + 0.02, z_f1 + 0.12, mats["metal_dark"])
        mb_fu.add_box(sx - 0.90, sx + 0.90, sy - 1.55, sy + 1.55, z_f1 + 0.124, zt0 - 0.004, mats["limestone"])
        for py_p in (sy - 1.00, sy, sy + 1.00):
            mb_fu.add_box(sx + 0.90, sx + 0.93, py_p - 0.42, py_p + 0.42, z_f1 + 0.20, z_f1 + 0.74, mats["wood_walnut"])
        # Tray slide (tubular stainless rails) on the guest side
        for zr in (z_f1 + 0.80, z_f1 + 0.84):
            mb_fu.add_cyl_v(sx + 1.16, sy - 1.50, sy + 1.50, zr, 0.016, mats["stainless"], segs=8)
        for py_b in (sy - 1.30, sy, sy + 1.30):
            mb_fu.add_box(sx + 0.96, sx + 1.15, py_b - 0.015, py_b + 0.015, z_f1 + 0.81, z_f1 + 0.83, mats["stainless"])
        # Stainless top frame around 4 recessed hotel-pan wells
        pys = (sy - 1.10, sy - 0.37, sy + 0.37, sy + 1.10)
        PW_U, PW_V = 0.30, 0.25
        mb_fu.add_box(sx - 0.96, sx - PW_U, sy - 1.60, sy + 1.60, zt0, zt1, mats["stainless"])
        mb_fu.add_box(sx + PW_U, sx + 0.96, sy - 1.60, sy + 1.60, zt0, zt1, mats["stainless"])
        edges_v = [sy - 1.60] + [c for py in pys for c in (py - PW_V, py + PW_V)] + [sy + 1.60]
        for k in range(0, len(edges_v), 2):
            mb_fu.add_box(sx - PW_U, sx + PW_U, edges_v[k], edges_v[k + 1], zt0, zt1, mats["stainless"])
        fkeys = st_food.get(mkey, ("food_rice", "food_greens", "food_roast", "food_corn"))
        for fi, py in enumerate(pys):
            fm = mats[fkeys[fi]]
            # pan floor + rolled rim lip
            mb_fu.add_box(sx - PW_U, sx + PW_U, py - PW_V, py + PW_V, zt0 - 0.004, zt0 + 0.012, mats["stainless"])
            for (u0, u1, v0, v1) in ((sx - PW_U - 0.02, sx + PW_U + 0.02, py - PW_V - 0.02, py - PW_V + 0.004),
                                     (sx - PW_U - 0.02, sx + PW_U + 0.02, py + PW_V - 0.004, py + PW_V + 0.02),
                                     (sx - PW_U - 0.02, sx - PW_U + 0.004, py - PW_V + 0.004, py + PW_V - 0.004),
                                     (sx + PW_U - 0.004, sx + PW_U + 0.02, py - PW_V + 0.004, py + PW_V - 0.004)):
                mb_fu.add_box(u0, u1, v0, v1, zt1 + 0.002, zt1 + 0.014, mats["stainless"])
            # mounded food: base layer + cluster of irregular lumps
            mb_fu.add_box(sx - PW_U + 0.01, sx + PW_U - 0.01, py - PW_V + 0.01, py + PW_V - 0.01,
                          zt0 + 0.014, zt0 + 0.055, fm)
            for k in range(16):
                fu = rng.uniform(-PW_U + 0.07, PW_U - 0.07); fv = rng.uniform(-PW_V + 0.07, PW_V - 0.07)
                rr = rng.uniform(0.040, 0.066)
                hump = 1.0 - 0.5 * ((fu / PW_U) ** 2 + (fv / PW_V) ** 2)
                mb_fu.add_sphere(sx + fu, py + fv, zt0 + 0.035 + 0.040 * hump, rr, fm, subdivs=1)
            # serving spoon resting in the pan
            mb_fu.add_beam((sx - 0.06, py + 0.04, zt0 + 0.07), (sx - 0.46, py + 0.10, zt1 + 0.10), 0.022, 0.012, mats["chrome"])
            mb_fu.add_sphere(sx - 0.03, py + 0.035, zt0 + 0.07, 0.035, mats["chrome"], subdivs=1)
        # Two-post framed sneeze guard (front vertical pane + sloped top pane), plain unleaded glass
        gx = sx + 0.80
        for py in (sy - 1.44, sy + 1.44):
            mb_fu.add_cyl_z(gx, py, zt1 + 0.004, z_f1 + 1.50, 0.019, mats["stainless"], segs=10)
            mb_fu.add_cyl_z(gx, py, zt1 + 0.004, zt1 + 0.030, 0.035, mats["stainless"], segs=10)
            mb_fu.add_beam((gx, py, z_f1 + 1.49), (sx + 0.22, py, z_f1 + 1.60), 0.026, 0.026, mats["stainless"])
        mb_fu.add_cyl_v(gx, sy - 1.425, sy + 1.425, z_f1 + 1.385, 0.014, mats["stainless"], segs=8)   # front top rail
        mb_fu.add_cyl_v(sx + 0.22, sy - 1.44, sy + 1.44, z_f1 + 1.62, 0.016, mats["stainless"], segs=8)  # rear rail
        glass_quad(mb_gl, sy - 1.40, sy + 1.40, -gx, z_f1 + 0.97, z_f1 + 1.36, True, mats["glass_plain"],
                   fr=Frame(0, 0, 90))
        mb_gl.add_quad((gx - 0.03, sy - 1.40, z_f1 + 1.43), (gx - 0.03, sy + 1.40, z_f1 + 1.43),
                       (sx + 0.27, sy + 1.40, z_f1 + 1.565), (sx + 0.27, sy - 1.40, z_f1 + 1.565), mats["glass_plain"])
        # heat-lamp strip under the rear rail (warm LED)
        mb_fu.add_box(sx - 0.20, sx + 0.18, sy - 1.30, sy + 1.30, z_f1 + 1.70, z_f1 + 1.76, mats["stainless"])
        mb_fu.add_box(sx - 0.16, sx + 0.14, sy - 1.26, sy + 1.26, z_f1 + 1.694, z_f1 + 1.699, mats["led_warm"])
        for py in (sy - 1.20, sy + 1.20):
            mb_fu.add_cyl_z(sx, py, z_f1 + 1.764, z_f1 + 2.55, 0.010, mats["metal_dark"], segs=6)
        # Hanging illuminated Menu Board facing +X Dining Hall!
        mb_fu.add_box(sx + 0.65, sx + 0.75, sy - 1.25, sy + 1.25, z_f1 + 2.55, z_f1 + 3.35, mats["metal_dark"])
        mb_fu.add_quad((sx + 0.758, sy - 1.20, z_f1 + 2.60), (sx + 0.758, sy + 1.20, z_f1 + 2.60),
                       (sx + 0.758, sy + 1.20, z_f1 + 3.30), (sx + 0.758, sy - 1.20, z_f1 + 3.30), mats[mkey])
        for py in (sy - 1.0, sy + 1.0):
            mb_fu.add_cyl_z(sx + 0.70, py, z_f1 + 3.354, z_eave - 0.35, 0.015, mats["metal_dark"], segs=6)
        if is_pizza:
            # Warm refractory brick arched Pizza Oven w/ limestone hearth ledge, glowing hearth mouth & stacked wood niche!
            mb_fu.add_box(sx - 1.75, sx - 0.92, sy - 1.15, sy + 1.15, z_f1 + 0.02, z_f1 + 0.92, mats["brick_tudor"])
            mb_fu.add_box(sx - 1.80, sx - 0.84, sy - 1.20, sy + 1.20, z_f1 + 0.924, z_f1 + 1.02, mats["limestone"])
            mb_fu.add_box(sx - 1.75, sx - 0.92, sy - 1.05, sy + 1.05, z_f1 + 1.024, z_f1 + 2.35, mats["brick_tudor"])
            mb_fu.add_box(sx - 1.78, sx - 0.88, sy - 1.10, sy + 1.10, z_f1 + 2.354, z_f1 + 2.48, mats["limestone"])
            mb_fu.add_box(sx - 1.05, sx - 0.91, sy - 0.56, sy + 0.56, z_f1 + 1.024, z_f1 + 1.68, mats["limestone"])
            mb_fu.add_box(sx - 0.91, sx - 0.86, sy - 0.44, sy + 0.44, z_f1 + 1.04, z_f1 + 1.56, mats["fire_glow"])
            # Wood-stack niche below hearth
            mb_fu.add_box(sx - 0.98, sx - 0.90, sy - 0.50, sy + 0.50, z_f1 + 0.14, z_f1 + 0.72, mats["soot_dark"])
            for wy in (sy - 0.30, sy, sy + 0.30):
                mb_fu.add_cyl_z(sx - 0.92, wy, z_f1 + 0.18, z_f1 + 0.58, 0.07, mats["wood_walnut"], segs=8)

    # D. Commercial Kitchen (-24.8..-15.9, Y=[22.1..34.8]): Ceiling-Ducted Hood (clear of windows!), Detailed Range, Hollow Double Sink & Island!
    mb_in.add_box(-24.86, -15.80, 22.04, 34.88, z_d1 - 0.185, z_d1 - 0.160, mats["ceil_white"])
    add_wall_u(mb_in, 22.044, 22.066, -24.88, -15.80, z_f1 + GAP, z_d1 - 0.184, mats["subway_tile"], openings=k_s_ops)
    add_wall_v(mb_in, -24.856, -24.834, 22.04, 34.88, z_f1 + GAP, z_d1 - 0.184, mats["subway_tile"], openings=k_w_ops)
    # 6-Burner Commercial Range (w/ twin oven doors & rotary knobs!) + Ceiling-Ducted Hood strictly clear of West window (Y=30.5..32.5)!
    mb_fu.add_box(-24.75, -23.65, 26.75, 29.75, z_f1 + 0.02, z_f1 + 0.92, mats["stainless"])
    for oy0, oy1 in ((26.90, 28.15), (28.35, 29.60)):
        mb_fu.add_box(-23.65, -23.61, oy0, oy1, z_f1 + 0.16, z_f1 + 0.70, mats["stall_slate"])
        mb_fu.add_box(-23.60, -23.56, oy0 + 0.10, oy1 - 0.10, z_f1 + 0.62, z_f1 + 0.66, mats["chrome"])  # Oven handle!
    for ki in range(8):
        ky = 26.95 + ki * 0.36
        mb_fu.add_sphere(-23.63, ky, z_f1 + 0.82, 0.032, mats["metal_dark"], subdivs=1)  # Rotary burner knobs!
    for by in (27.15, 27.85, 28.60, 29.30):
        for bx in (-24.40, -23.95):
            mb_fu.add_cyl_z(bx, by, z_f1 + 0.925, z_f1 + 0.96, 0.14, mats["metal_dark"], segs=12)
    mb_fu.add_box(-24.78, -23.45, 26.65, 29.95, z_f1 + 2.18, z_f1 + 2.68, mats["stainless"])
    mb_fu.add_box(-24.55, -23.95, 27.90, 28.70, z_f1 + 2.684, z_d1 - 0.184, mats["stainless"])  # Duct to ceiling!
    # Stainless Prep Island (-21.4..-19.6, Y=[26.2..30.8]) + FLAT-BOTTOMED SLANTED WELDED KNIFE BLOCK (0.000mm flush!)
    mb_fu.add_box(-21.40, -19.60, 26.20, 30.80, z_f1 + 0.88, z_f1 + 0.94, mats["stainless"])
    for lx in (-21.28, -19.72):
        for ly in (26.32, 28.50, 30.68):
            mb_fu.add_cyl_z(lx, ly, z_f1 + 0.02, z_f1 + 0.876, 0.032, mats["stainless"], segs=8)
    mb_fu.add_box(-21.25, -19.75, 26.35, 30.65, z_f1 + 0.24, z_f1 + 0.28, mats["stainless"])
    mb_fu.add_box(-20.90, -20.10, 27.60, 28.40, z_f1 + 0.944, z_f1 + 0.985, mats["wood_oak"])  # Cutting board
    # Welded prism knife block flush at z = z_f1 + 0.944!
    kb_z0, kb_z1 = z_f1 + 0.944, z_f1 + 1.14
    mb_fu.add_box(-20.72, -20.42, 29.05, 29.22, kb_z0, kb_z0 + 0.07, mats["wood_walnut"])
    mb_fu.add_box(-20.68, -20.46, 29.07, 29.20, kb_z0 + 0.074, kb_z1, mats["wood_walnut"])
    for ky in (29.09, 29.135, 29.18):
        mb_fu.add_box(-20.62, -20.52, ky - 0.012, ky + 0.012, kb_z1 + 0.003, kb_z1 + 0.11, mats["metal_dark"])
    # NSF 3-compartment stainless pot sink with twin drainboards on the South kitchen wall (wash / rinse / sanitise)
    ks_y0, ks_y1 = 22.10, 22.84
    kz0, kz1 = z_f1 + 0.60, z_f1 + 0.90
    basins = [(-23.36, -22.74), (-22.70, -22.08), (-22.04, -21.42)]
    for lx in (-24.10, -23.38, -21.40, -20.62):
        for ly in (ks_y0 + 0.08, ks_y1 - 0.08):
            mb_fu.add_cyl_z(lx, ly, z_f1 + 0.02, kz0 - 0.004, 0.022, mats["stainless"], segs=8)
            mb_fu.add_cyl_z(lx, ly, z_f1 + 0.02, z_f1 + 0.05, 0.032, mats["stainless"], segs=8)
    mb_fu.add_box(-24.12, -20.60, ks_y0 + 0.06, ks_y1 - 0.06, z_f1 + 0.20, z_f1 + 0.23, mats["stainless"])  # undershelf
    for (b0, b1) in basins:
        mb_fu.add_box(b0, b1, ks_y0 + 0.08, ks_y1 - 0.06, kz0, kz0 + 0.02, mats["stainless"])           # basin floor
        mb_fu.add_box(b0, b1, ks_y0 + 0.06, ks_y0 + 0.08, kz0, kz1, mats["stainless"])                 # back
        mb_fu.add_box(b0, b1, ks_y1 - 0.06, ks_y1 - 0.04, kz0, kz1, mats["stainless"])                 # front
        mb_fu.add_cyl_z(0.5 * (b0 + b1), 0.5 * (ks_y0 + ks_y1), kz0 + 0.021, kz0 + 0.025, 0.04, mats["metal_dark"], segs=10)
    for (w0, w1) in ((-23.40, -23.36), (-22.74, -22.70), (-22.08, -22.04), (-21.42, -21.38)):
        mb_fu.add_box(w0, w1, ks_y0 + 0.06, ks_y1 - 0.04, kz0, kz1 + 0.012, mats["stainless"])          # dividers
    for (d0, d1) in ((-24.14, -23.40), (-21.38, -20.58)):                                               # drainboards
        mb_fu.add_box(d0, d1, ks_y0 + 0.06, ks_y1, kz1 - 0.03, kz1 - 0.01, mats["stainless"])
        for k in range(5):
            rx = d0 + 0.10 + k * (d1 - d0 - 0.20) / 4.0
            mb_fu.add_box(rx - 0.008, rx + 0.008, ks_y0 + 0.14, ks_y1 - 0.08, kz1 - 0.008, kz1 - 0.002, mats["stainless"])
        mb_fu.add_box(d0, d1, ks_y1 - 0.02, ks_y1, kz1 - 0.01, kz1 + 0.03, mats["stainless"])           # front lip
    mb_fu.add_box(-24.14, -20.58, ks_y0 - 0.034, ks_y0 + 0.06, kz0, kz1 + 0.26, mats["stainless"])      # backsplash
    for (b0, b1) in basins:                                                                             # gooseneck faucets
        fxc = 0.5 * (b0 + b1)
        mb_fu.add_cyl_z(fxc, ks_y0 + 0.02, kz1 + 0.10, kz1 + 0.13, 0.03, mats["chrome"], segs=10)
        mb_fu.add_beam((fxc, ks_y0 + 0.06, kz1 + 0.115), (fxc, ks_y0 + 0.14, kz1 + 0.115), 0.03, 0.03, mats["chrome"])
        mb_fu.add_beam((fxc, ks_y0 + 0.14, kz1 + 0.115), (fxc, ks_y0 + 0.14, kz1 + 0.42), 0.026, 0.026, mats["chrome"])
        mb_fu.add_beam((fxc, ks_y0 + 0.14, kz1 + 0.42), (fxc, ks_y0 + 0.40, kz1 + 0.36), 0.024, 0.024, mats["chrome"])
        for hx in (fxc - 0.10, fxc + 0.10):
            mb_fu.add_box(hx - 0.012, hx + 0.012, ks_y0 + 0.06, ks_y0 + 0.13, kz1 + 0.10, kz1 + 0.13, mats["chrome"])
    # pre-rinse spray unit over the right drainboard
    mb_fu.add_cyl_z(-20.95, ks_y0 + 0.10, kz1 + 0.01, kz1 + 1.05, 0.016, mats["chrome"], segs=8)
    mb_fu.add_cyl_z(-20.95, ks_y0 + 0.10, kz1 + 0.28, kz1 + 0.70, 0.045, mats["chrome"], segs=10)
    mb_fu.add_beam((-20.95, ks_y0 + 0.10, kz1 + 1.05), (-20.95, ks_y0 + 0.40, kz1 + 0.90), 0.02, 0.02, mats["chrome"])
    mb_fu.add_cyl_z(-20.95, ks_y0 + 0.42, kz1 + 0.62, kz1 + 0.88, 0.035, mats["metal_dark"], segs=10)
    # Kitchen ceiling: 2x4 LED troffers in the lay-in ceiling + hood lamps
    for tx in (-21.9, -18.3):
        for ty in (24.3, 28.5, 32.7):
            mb_in.add_box(tx - 0.64, tx + 0.64, ty - 0.33, ty + 0.33, z_d1 - 0.215, z_d1 - 0.189, mats["stainless"])
            mb_in.add_box(tx - 0.60, tx + 0.60, ty - 0.29, ty + 0.29, z_d1 - 0.219, z_d1 - 0.2155, mats["led_cool"])
    for hy in (27.3, 29.3):
        mb_fu.add_box(-24.40, -23.80, hy - 0.20, hy + 0.20, z_f1 + 2.174, z_f1 + 2.178, mats["led_cool"])
    # Walk-in Cooler & Commercial Fridge doors along North Kitchen Partition (Y = 34.65)
    for cx in (-23.6, -21.8, -19.8):
        mb_fu.add_box(cx - 0.72, cx + 0.72, 33.85, 34.80, z_f1 + 0.02, z_f1 + 2.28, mats["stainless"])
        mb_fu.add_box(cx + 0.50, cx + 0.58, 33.79, 33.845, z_f1 + 0.92, z_f1 + 1.42, mats["chrome"])

    # E. 4-Wall Subway-Tiled ADA Restroom (-24.8..-16.6, Y=[35.02..38.22]) w/ Frosted Exterior Window!
    add_wall_u(mb_in, 34.88, 35.04, -24.84, -16.54, z_f1 + GAP, z_d1 - 0.165, mats["subway_tile"],
               openings=[(-18.2, -17.1, z_f1, z_f1 + 2.15)])
    add_wall_u(mb_in, 38.234, 38.254, -24.84, -16.54, z_f1 + GAP, z_d1 - 0.186, mats["subway_tile"], openings=k_n_ops)
    add_wall_v(mb_in, -24.854, -24.834, 35.044, 38.23, z_f1 + GAP, z_d1 - 0.186, mats["subway_tile"])
    add_wall_v(mb_in, -16.564, -16.544, 35.044, 38.23, z_f1 + GAP, z_d1 - 0.186, mats["subway_tile"])
    mb_in.add_box(-24.83, -16.56, 35.05, 38.23, z_f1 + GAP, z_f1 + 0.018, mats["mosaic_tile"])
    mb_in.add_box(-24.83, -16.56, 35.05, 38.23, z_d1 - 0.185, z_d1 - 0.165, mats["ceil_white"])
    # Articulated 4-Door Shaker Walnut Vanity + Hollow Porcelain Basins + Soap Dispensers + Mirrors + Sconces!
    mb_fu.add_box(-21.6, -18.8, 35.06, 35.68, z_f1 + 0.02, z_f1 + 0.82, mats["wood_walnut"])
    for dx in (-21.48, -20.80, -20.10, -19.42):
        mb_fu.add_box(dx, dx + 0.60, 35.682, 35.71, z_f1 + 0.12, z_f1 + 0.76, mats["wood_oak"])
        mb_fu.add_cyl_z(dx + 0.52, 35.73, z_f1 + 0.56, z_f1 + 0.68, 0.012, mats["chrome"], segs=8)
    mb_fu.add_box(-21.64, -18.76, 35.06, 35.72, z_f1 + 0.824, z_f1 + 0.88, mats["marble_top"])
    for sx in (-20.9, -19.5):
        # Hollow porcelain basin (rim + recessed dark drain!)
        mb_fu.add_cyl_z(sx, 35.42, z_f1 + 0.884, z_f1 + 0.95, 0.24, mats["porcelain"], segs=16)
        mb_fu.add_cyl_z(sx, 35.42, z_f1 + 0.952, z_f1 + 0.956, 0.19, mats["marble_top"], segs=14)
        mb_fu.add_cyl_z(sx, 35.42, z_f1 + 0.957, z_f1 + 0.960, 0.035, mats["chrome"], segs=10)
        mb_fu.add_cyl_z(sx, 35.16, z_f1 + 0.884, z_f1 + 1.08, 0.02, mats["chrome"], segs=8)
        mb_fu.add_box(sx - 0.018, sx + 0.018, 35.16, 35.34, z_f1 + 1.05, z_f1 + 1.08, mats["chrome"])
        mb_fu.add_box(sx - 0.42, sx + 0.42, 35.06, 35.09, z_f1 + 1.15, z_f1 + 1.95, mats["mirror"])
        mb_fu.add_box(sx - 0.28, sx + 0.28, 35.06, 35.12, z_f1 + 2.00, z_f1 + 2.10, mats["lamp_glow"])
        # Wall-mounted chrome soap dispenser right beside each sink!
        mb_fu.add_box(sx + 0.26, sx + 0.34, 35.06, 35.14, z_f1 + 1.02, z_f1 + 1.24, mats["chrome"])
    # Wall-mounted brushed-stainless paper towel dispenser & recessed waste bin on North wall clear of window!
    mb_fu.add_box(-19.50, -19.10, 38.08, 38.22, z_f1 + 1.18, z_f1 + 1.65, mats["stainless"])
    mb_fu.add_box(-19.52, -19.08, 37.88, 38.22, z_f1 + 0.02, z_f1 + 0.72, mats["stainless"])
    # Floor-Anchored ADA Toilet Stall w/ WIDE-OPEN DOOR revealing Toilet, Chrome Sloan Flushometer, Grab Bars & TP Holder!
    mb_fu.add_box(-22.66, -22.60, 35.65, 36.25, z_f1 + 0.02, z_f1 + 2.05, mats["stall_slate"])  # Left pilaster!
    mb_fu.add_box(-22.66, -22.60, 37.90, 38.20, z_f1 + 0.02, z_f1 + 2.05, mats["stall_slate"])  # Right pilaster!
    mb_fu.add_box(-22.68, -22.58, 35.65, 38.20, z_f1 + 2.054, z_f1 + 2.12, mats["chrome"])      # Continuous headrail!
    # Wide-open ADA stall door swung outward-left (clear of toilet sightline!)
    fr_door = Frame(-22.63, 36.25, -25.0)
    mb_fu.add_box(0.0, 0.88, -0.025, +0.025, z_f1 + 0.18, z_f1 + 1.95, mats["stall_slate"], fr=fr_door)
    mb_fu.add_box(-24.80, -23.95, 35.65, 35.71, z_f1 + 0.02, z_f1 + 2.05, mats["stall_slate"])
    mb_fu.add_cyl_z(-24.22, 37.18, z_f1 + 0.02, z_f1 + 0.42, 0.21, mats["porcelain"], segs=14)
    mb_fu.add_box(-24.76, -24.40, 36.92, 37.44, z_f1 + 0.42, z_f1 + 0.90, mats["porcelain"])
    mb_fu.add_cyl_z(-24.58, 37.18, z_f1 + 0.904, z_f1 + 1.20, 0.024, mats["chrome"], segs=8)
    mb_fu.add_box(-24.78, -23.50, 38.10, 38.16, z_f1 + 0.84, z_f1 + 0.89, mats["chrome"])  # Rear ADA grab bar!
    mb_fu.add_box(-24.78, -24.72, 36.60, 37.80, z_f1 + 0.84, z_f1 + 0.89, mats["chrome"])  # Side ADA grab bar!
    mb_fu.add_box(-24.00, -23.82, 38.08, 38.20, z_f1 + 0.62, z_f1 + 0.76, mats["chrome"])  # TP dispenser!

    # Native Invisible Cycles AREA Lights across Dining Court Marketplace, Kitchen & ADA Restroom!
    add_invisible_area_light("L_Dining_Hall_E", (+9.0, 28.75, z_eave - 0.60), 6.0, 5.0, 520.0, (1.0, 0.93, 0.82), root_obj, col)
    add_invisible_area_light("L_Dining_Hall_C", (+1.5, 28.75, z_eave - 0.60), 6.5, 5.5, 560.0, (1.0, 0.93, 0.82), root_obj, col)
    add_invisible_area_light("L_Dining_Stations", (-10.5, 28.75, z_eave - 0.60), 6.5, 6.0, 580.0, (1.0, 0.95, 0.86), root_obj, col)
    add_invisible_area_light("L_Dining_Lobby", (+16.0, 28.75, z_eave - 0.60), 3.6, 4.8, 340.0, (1.0, 0.94, 0.84), root_obj, col)
    add_invisible_area_light("L_Dining_Kitchen", (-20.8, 28.50, z_d1 - 0.25), 5.0, 5.5, 420.0, (0.98, 0.98, 1.0), root_obj, col)
    add_invisible_area_light("L_Dining_ADABath", (-20.8, 36.60, z_d1 - 0.25), 4.0, 2.2, 220.0, (1.0, 0.96, 0.90), root_obj, col)


def _add_conifer(mb, cx, cy, z0, h, r, mat_leaf, mat_bark, seed=1):
    """Dense conical evergreen: trunk + ~1100 drooping needle-spray cards on a cone envelope."""
    import random
    rng = random.Random(4421 + seed * 97)
    mb.add_cyl_z(cx, cy, z0 + 0.002, z0 + h * 0.92, 0.13, mat_bark, segs=8, r_top=0.03)
    for k in range(1100):
        t = (k + rng.random()) / 1100.0
        zt = z0 + h * (0.10 + 0.90 * t)
        rr = r * (1.0 - t) ** 0.95 * rng.uniform(0.35, 1.0) + 0.05
        ang = k * 2.39996 + rng.uniform(-0.2, 0.2)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca
        L = (0.30 + 0.25 * (1.0 - t)) * rng.uniform(0.8, 1.15)
        W = L * 0.30
        x0, y0 = cx + max(0.0, rr - L * 0.7) * ca, cy + max(0.0, rr - L * 0.7) * sa
        x1, y1 = cx + (rr + L * 0.3) * ca, cy + (rr + L * 0.3) * sa
        droop = 0.16 * L
        mb.add_quad((x0, y0, zt + 0.02),
                    (0.5 * (x0 + x1) + W * px, 0.5 * (y0 + y1) + W * py, zt - droop * 0.4),
                    (x1, y1, zt - droop),
                    (0.5 * (x0 + x1) - W * px, 0.5 * (y0 + y1) - W * py, zt - droop * 0.4), mat_leaf)


def build_wood_sw_annex_and_site(mb_sh, mb_tr, mb_rf, mb_st, mb_fo, mats):
    """Build Wood Hall 1-story SW service annex (FID 64) + 3rd St. Circular Sculpture/Petunia Plaza + Courtyards (clear of Shealy!)."""
    # 1. Wood Hall 1-Story SW Brick Service Annex seated 100% FLUSH against Wood SE outer brick wall (>0.85m clear of bay 1!)
    fr_wood_l = Frame(-55.70, -24.40, +90.29).child(-11.22, -4.72, +45.0)
    # Full GIS FID 64 union footprint (CCW, Wood left-wing frame): reaches world Y = -71.8 at its SW corner
    ann = [(-18.74, 3.69), (-18.76, 13.66), (-37.64, 13.68), (-37.68, 5.76), (-31.95, 5.13),
           (-31.95, 0.01), (-23.80, 0.01), (-23.80, 4.24)]
    z_rf, z_pt = 3.82, 4.12
    mb_sh.add_prism(ann, 0.0, z_rf, mats["brick_tudor"], fr=fr_wood_l)
    mb_tr.add_prism(offset_convex_ring(ann, 0.302), z_rf + GAP, z_rf + 0.04, mats["tpo_roof"], fr=fr_wood_l)
    ann_in = offset_convex_ring(ann, 0.30)
    ann_cp_o = offset_convex_ring(ann, -0.04)
    ann_cp_i = offset_convex_ring(ann, 0.34)
    n_a = len(ann)
    for i in range(n_a):
        j = (i + 1) % n_a
        if i == 5:   # edge against the Wood wall: no parapet
            continue
        mb_sh.add_prism([ann[i], ann[j], ann_in[j], ann_in[i]], z_rf + GAP, z_pt, mats["brick_tudor"], fr=fr_wood_l)
        mb_tr.add_prism([ann_cp_o[i], ann_cp_o[j], ann_cp_i[j], ann_cp_i[i]], z_pt + GAP, z_pt + 0.13,
                        mats["limestone"], fr=fr_wood_l)
    # limestone water table + plinth course around the exposed faces
    ann_wt = offset_convex_ring(ann, -0.05)
    for i in range(n_a):
        j = (i + 1) % n_a
        if i == 5:
            continue
        mb_tr.add_prism([ann_wt[i], ann_wt[j], ann[j], ann[i]], 0.0, 0.42, mats["limestone"], fr=fr_wood_l)
    # Service face (v = 13.66, toward 3rd St.): oak double door w/ limestone head, louvres, wall lantern
    for (d0, d1) in ((-29.70, -27.30),):
        mb_tr.add_box(d0 - 0.20, d1 + 0.20, 13.66, 13.76, 0.0, 2.72, mats["limestone"], fr=fr_wood_l)
        mb_tr.add_box(d0, d1, 13.76, 13.80, 0.0, 2.45, mats["door_oak_dk"], fr=fr_wood_l)
        mb_tr.add_box(0.5 * (d0 + d1) - 0.01, 0.5 * (d0 + d1) + 0.01, 13.80, 13.82, 0.05, 2.40, mats["iron_black"], fr=fr_wood_l)
        for hx in (0.5 * (d0 + d1) - 0.12, 0.5 * (d0 + d1) + 0.12):
            mb_tr.add_box(hx - 0.015, hx + 0.015, 13.80, 13.86, 0.95, 1.25, mats["brass"], fr=fr_wood_l)
        add_iron_lantern(mb_tr, d1 + 0.65, 13.66, 2.35, +1, mats, fr=fr_wood_l)
    for (l0, l1) in ((-23.60, -21.80), (-34.60, -32.80)):
        mb_tr.add_box(l0 - 0.12, l1 + 0.12, 13.66, 13.74, 1.95, 3.20, mats["limestone"], fr=fr_wood_l)
        mb_tr.add_box(l0, l1, 13.74, 13.77, 2.05, 3.10, mats["iron_black"], fr=fr_wood_l)
        for k in range(8):
            zl = 2.10 + k * 0.125
            mb_tr.add_box(l0 + 0.02, l1 - 0.02, 13.77, 13.83, zl, zl + 0.05, mats["hvac_gray"], fr=fr_wood_l)
    # Rooftop exhaust fan on the annex deck
    mb_tr.add_box(-28.6, -27.4, 8.0, 9.2, z_rf + 0.044, z_rf + 0.50, mats["hvac_gray"], fr=fr_wood_l)
    mb_tr.add_cyl_z(-28.0, 8.6, z_rf + 0.504, z_rf + 0.85, 0.42, mats["hvac_gray"], segs=16, r_top=0.30, fr=fr_wood_l)

    # =========================================================================
    # 2. ICONIC 3RD ST. CIRCULAR PINK-PETUNIA SCULPTURE PLAZA (1:1 purdue_housing_windsor_hero.jpg!)
    # Centered at (-25.5, -24.5) right in front of Wood Hall's East 3-story Limestone Oriel Bay!
    # Strictly X in [-38.5, -13.5], Y in [-37.0, -11.5] -> >= 2.4 m CLEAR of Shealy (X=-11.09, Y=-37.76)!
    # =========================================================================
    cx, cy = -25.5, -24.5
    # Concentric concrete pedestrian ring + brick band + limestone raised curb ring + soil bed!
    # asphalt turning circle around the raised bed (hero photo), concrete curb ring at the drive edge
    mb_st.add_cyl_z(cx, cy, 0.0, 0.024, 11.4, mats["concrete_walk"], segs=64)
    mb_st.add_cyl_z(cx, cy, 0.0245, 0.040, 11.0, mats["asphalt"], segs=64)
    mb_st.add_cyl_z(cx, cy, 0.0405, 0.34, 4.35, mats["limestone"], segs=48)
    mb_st.add_cyl_z(cx, cy, 0.344, 0.44, 4.05, mats["soil_mulch"], segs=48)
    # Lush Circular Pink/Rose Petunia Floral Ring (dense multi-cluster floral petals matching hero photo!)
    for i in range(28):
        ang = 2.0 * math.pi * i / 28.0
        for r_ring in (1.70, 2.45, 3.25, 3.75):
            fx = cx + r_ring * math.cos(ang + 0.055 * (int(r_ring * 4) % 3))
            fy = cy + r_ring * math.sin(ang + 0.055 * (int(r_ring * 4) % 3))
            add_shrub(mb_fo, fx, fy, 0.44, radius=0.46, height=0.38, mat_fol=mats["fol_green"],
                      seed=100 + i * 7 + int(r_ring * 10), mat_bloom=mats["flower_pink"])
    # Bronze seated figure group (parent reading with child) on a 2-tier round limestone pedestal (hero photo)
    mb_tr.add_cyl_z(cx, cy, 0.444, 0.78, 1.35, mats["limestone"], segs=32)
    mb_tr.add_cyl_z(cx, cy, 0.784, 0.84, 1.10, mats["limestone"], segs=32)
    mb_tr.add_cyl_z(cx, cy, 0.844, 1.25, 0.92, mats["limestone"], segs=32)
    mb_tr.add_cyl_z(cx, cy, 1.254, 1.31, 0.98, mats["limestone"], segs=32)
    fs = Frame(cx, cy, -26.0)          # local +u faces the 3rd St. / hero viewpoint
    zb = 1.314
    B = mats["bronze_stat"]
    mb_tr.add_box(-0.30, 0.18, -0.78, 0.74, zb, zb + 0.06, B, fr=fs)                    # cast bronze base slab
    mb_tr.add_bevel_box(-0.28, 0.16, -0.74, 0.70, zb + 0.064, zb + 0.46, B, 0.04, fr=fs)  # bench / rock seat

    def limb(p, q, r0, r1):
        _add_branch(mb_tr, p, q, r0, r1, B, segs=10, fr=fs)
        mb_tr.add_sphere(q[0], q[1], q[2], r1 * 1.02, B, subdivs=1, fr=fs)

    zs = zb + 0.46
    # adult figure (left, v = -0.30): hips, torso, head, legs, arms around the child
    hv = -0.30
    limb((-0.04, hv, zs + 0.10), (-0.10, hv, zs + 0.62), 0.19, 0.15)          # torso
    mb_tr.add_sphere(-0.08, hv, zs + 0.86, 0.115, B, subdivs=2, fr=fs)        # head
    _add_branch(mb_tr, (-0.10, hv, zs + 0.62), (-0.09, hv, zs + 0.76), 0.055, 0.05, B, segs=8, fr=fs)  # neck
    mb_tr.add_sphere(-0.12, hv, zs + 0.92, 0.09, B, subdivs=1, fr=fs)        # hair bun
    for lv in (hv - 0.11, hv + 0.11):
        limb((0.00, lv, zs + 0.08), (0.44, lv, zs + 0.10), 0.095, 0.075)         # thigh
        limb((0.44, lv, zs + 0.10), (0.50, lv, zb + 0.12), 0.07, 0.055)          # shin
        mb_tr.add_bevel_box(0.44, 0.66, lv - 0.05, lv + 0.05, zb + 0.064, zb + 0.13, B, 0.02, fr=fs)  # foot
    _add_branch(mb_tr, (-0.02, hv, zs + 0.06), (0.46, hv, zs + 0.06), 0.20, 0.17, B, segs=10, fr=fs)  # skirt drape
    limb((-0.08, hv - 0.17, zs + 0.56), (0.08, hv - 0.24, zs + 0.30), 0.055, 0.045)  # left upper arm
    limb((0.08, hv - 0.24, zs + 0.30), (0.34, hv + 0.02, zs + 0.34), 0.045, 0.038)   # left forearm -> book
    limb((-0.08, hv + 0.17, zs + 0.56), (-0.02, hv + 0.42, zs + 0.52), 0.055, 0.045) # right arm around child
    limb((-0.02, hv + 0.42, zs + 0.52), (0.04, hv + 0.64, zs + 0.40), 0.045, 0.036)
    # open book held across both laps
    mb_tr.add_rot_box(0.36, 0.0, zs + 0.36, 0.20, 0.30, 0.025, 0.0, B, fr=fs)
    mb_tr.add_rot_box(0.37, -0.08, zs + 0.38, 0.20, 0.14, 0.02, 0.0, B, fr=fs)
    mb_tr.add_rot_box(0.37, +0.08, zs + 0.38, 0.20, 0.14, 0.02, 0.0, B, fr=fs)
    # child figure (right, v = +0.36), smaller, leaning toward the book
    cvv = 0.36
    limb((-0.02, cvv, zs + 0.06), (0.02, cvv - 0.04, zs + 0.44), 0.13, 0.10)
    mb_tr.add_sphere(0.05, cvv - 0.06, zs + 0.60, 0.095, B, subdivs=2, fr=fs)
    for lv in (cvv - 0.07, cvv + 0.07):
        limb((0.02, lv, zs + 0.06), (0.32, lv, zs + 0.08), 0.065, 0.055)
        limb((0.32, lv, zs + 0.08), (0.40, lv, zs - 0.26), 0.05, 0.04)
    limb((0.02, cvv - 0.11, zs + 0.38), (0.24, cvv - 0.20, zs + 0.34), 0.04, 0.032)  # hand on the book
    limb((0.02, cvv + 0.11, zs + 0.38), (0.14, cvv + 0.16, zs + 0.18), 0.04, 0.032)
    # small bronze dedication plaque on the pedestal (faces the walk)
    mb_tr.add_rot_box(0.93, 0.0, 1.02, 0.03, 0.42, 0.24, 0.0, mats["bronze_frame"], fr=fs)

    # Radiating Pedestrian Walkways linking Wood Portal (-39.5,-24.5), Central Dining Quad (+21..+48, +28.7), Warren & Vawter!
    mb_st.add_box(-39.2, -36.5, -26.8, -22.2, 0.0, 0.032, mats["concrete_walk"])  # Plaza -> Wood East Oriel Portal
    mb_st.add_box(-27.2, -23.8, -13.5, +4.2, 0.0, 0.032, mats["concrete_walk"])   # Plaza North toward Dining/Warren
    mb_st.add_box(+20.8, +52.5, +26.4, +31.1, 0.0, 0.032, mats["concrete_walk"])  # East Quad Spine -> Dining Entry!
    mb_st.add_box(+20.5, +24.2, +19.5, +37.5, 0.0, 0.032, mats["concrete_walk"])  # Warren <-> Dining <-> Vawter link
    mb_st.add_box(+18.5, +25.5, -21.5, -14.2, 0.0, 0.032, mats["concrete_walk"])  # Warren South 3rd St. entry walk
    mb_st.add_box(+18.5, +25.5, +71.8, +77.5, 0.0, 0.032, mats["concrete_walk"])  # Vawter North entry walk
    # Turf lawn pads in Central Quad (between Warren, Vawter & Dining Court — strictly clear of Shealy!)
    mb_st.add_box(+24.5, +46.5, +31.2, +36.0, 0.0, 0.018, mats["grass"])
    mb_st.add_box(+24.5, +46.5, +21.5, +26.3, 0.0, 0.018, mats["grass"])
    mb_st.add_box(+10.0, +34.0, -21.0, -14.2, 0.0, 0.014, mats["grass"])
    mb_st.add_box(+10.0, +34.0, +71.8, +77.0, 0.0, 0.014, mats["grass"])

    # 3. WINDSOR HALLS Brick & Limestone Campus Monument Sign (facing South on 3rd St. promenade at (+33.5, -19.5), well clear of Shealy Y=-37.76!)
    mx, my = +33.5, -19.5
    mb_tr.add_box(mx - 2.35, mx + 2.35, my - 0.36, my + 0.36, 0.0, 0.24, mats["limestone"])
    mb_sh.add_box(mx - 2.20, mx - 1.72, my - 0.28, my + 0.28, 0.244, 1.88, mats["brick_tudor"])
    mb_sh.add_box(mx + 1.72, mx + 2.20, my - 0.28, my + 0.28, 0.244, 1.88, mats["brick_tudor"])
    mb_tr.add_box(mx - 2.26, mx - 1.66, my - 0.34, my + 0.34, 1.884, 2.02, mats["limestone"])
    mb_tr.add_box(mx + 1.66, mx + 2.26, my - 0.34, my + 0.34, 1.884, 2.02, mats["limestone"])
    mb_tr.add_box(mx - 1.71, mx + 1.71, my - 0.20, my + 0.20, 0.244, 1.68, mats["limestone"])
    mb_tr.add_box(mx - 1.74, mx + 1.74, my - 0.24, my + 0.24, 1.684, 1.80, mats["limestone"])
    # Forward-reading monument sign plates on BOTH South (-Y) and North (+Y) faces!
    mb_tr.add_quad((mx - 1.56, my - 0.208, 0.42), (mx + 1.56, my - 0.208, 0.42),
                   (mx + 1.56, my - 0.208, 1.56), (mx - 1.56, my - 0.208, 1.56), mats["tex_monument"])
    mb_tr.add_quad((mx + 1.56, my + 0.208, 0.42), (mx - 1.56, my + 0.208, 0.42),
                   (mx - 1.56, my + 0.208, 1.56), (mx + 1.56, my + 0.208, 1.56), mats["tex_monument"])

    # 4. Purdue Wrought-Iron Campus Lamp Posts & Stone Courtyard Benches (strictly clear of building plaques!)
    lamp_pts = [(-35.0, -21.2), (-35.0, -27.8), (-21.5, -11.4), (-21.5, -37.6), (+23.2, +25.4), (+23.2, +32.1),
                (+38.0, +25.4), (+38.0, +32.1), (+16.2, -17.8), (+28.2, -17.8), (+16.2, +75.2), (+28.2, +75.2)]
    for lx, ly in lamp_pts:
        mb_tr.add_cyl_z(lx, ly, 0.0, 0.45, 0.14, mats["metal_dark"], segs=10, r_top=0.10)
        mb_tr.add_cyl_z(lx, ly, 0.454, 3.25, 0.055, mats["metal_dark"], segs=10, r_top=0.04)
        mb_tr.add_sphere(lx, ly, 3.45, 0.20, mats["lamp_glow"], segs=10, rings=7)
        mb_tr.add_cyl_z(lx, ly, 3.62, 3.74, 0.12, mats["metal_dark"], segs=10, r_top=0.02)
    for bx, by in ((-21.4, -13.0), (-21.4, -36.0), (+31.0, +25.6), (+31.0, +31.9)):
        mb_tr.add_box(bx - 0.85, bx + 0.85, by - 0.24, by + 0.24, 0.42, 0.50, mats["limestone"])
        mb_tr.add_box(bx - 0.72, bx - 0.54, by - 0.20, by + 0.20, 0.0, 0.416, mats["limestone"])
        mb_tr.add_box(bx + 0.54, bx + 0.72, by - 0.20, by + 0.20, 0.0, 0.416, mats["limestone"])

    # 5. Organic Multi-Frond Foundation Shrubs & Mature Campus Trees (Strictly clear of ALL glazing & Shealy!)
    shrub_pts = [
        (+15.0, -14.9, 0.85, 0.90), (+29.0, -14.9, 0.85, 0.90), (+36.8, -19.5, 0.75, 0.80), (+30.2, -19.5, 0.75, 0.80),
        (+15.0, +72.4, 0.85, 0.90), (+29.0, +72.4, 0.85, 0.90),
        (-39.0, -18.5, 0.85, 0.90), (-39.0, -30.5, 0.85, 0.90),
        (+21.5, +24.5, 0.80, 0.85), (+21.5, +33.0, 0.80, 0.85),
        (-57.2, -19.0, 0.85, 0.90), (-57.2, -29.8, 0.85, 0.90),
    ]
    for idx, (sx, sy, sr, sh) in enumerate(shrub_pts):
        add_shrub(mb_fo, sx, sy, 0.0, radius=sr, height=sh,
                  mat_fol=mats["fol_dark"] if idx % 2 else mats["fol_green"], seed=400 + idx * 13)
    # 8 Mature Campus Deciduous Trees framing courtyards (strictly clear of ext_01 plaza hero sightline, portals, glazing & Shealy!)
    tree_pts = [
        (+32.5, +34.5, 8.0, 3.0), (+32.5, +23.0, 7.8, 2.9), (+45.5, +34.5, 8.4, 3.2), (+45.5, +23.0, 8.2, 3.1),
        (-16.5, -13.2, 7.6, 2.9), (-16.5, -45.5, 7.8, 3.0),
        (+9.5, -19.5, 7.5, 2.8), (+9.5, +76.0, 7.8, 3.0),
    ]
    # r03: Wood courtyard ornamentals + Wood west-lawn shade trees (hero photo, sv_07), all > 6 m from any glazing
    tree_pts += [
        (-28.4, -10.2, 5.6, 2.2), (-28.3, -38.3, 5.4, 2.1),
        (-70.5, -4.5, 9.0, 3.4), (-71.5, -45.0, 8.8, 3.3), (-86.0, -9.0, 9.6, 3.6), (-86.5, -41.0, 9.2, 3.5),
    ]
    for idx, (tx, ty, th, tr) in enumerate(tree_pts):
        add_campus_tree(mb_fo, tx, ty, 0.0, mats=mats, height=th, crown_r=tr, mat_bark=mats["bark"],
                        seed=900 + idx * 19)
    # dark evergreen conifers flanking the Wood portal-pavilion walk (hero photo)
    for idx, (tx, ty, th, tr) in enumerate(((-37.45, -20.9, 6.4, 1.55), (-36.5, -28.1, 5.8, 1.45))):
        _add_conifer(mb_fo, tx, ty, 0.0, th, tr, mats["evergreen_dk"], mats["bark"], seed=31 + idx * 7)
