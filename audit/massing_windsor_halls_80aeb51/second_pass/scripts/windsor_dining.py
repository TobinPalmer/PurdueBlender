"""Windsor Dining Court (FID 66) Exterior + Signature Marketplace Interior, Wood SW Annex & 3rd St. Circular Plaza."""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_tudor_win_u, add_tudor_win_v,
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
    mb_tr.add_box(-25.26, +19.26, 21.64, 21.72, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(-16.20, +19.26, 35.78, 35.86, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(-25.26, -25.18, 21.64, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(+19.18, +19.26, 21.64, 35.86, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    # North Kitchen/ADA Restroom extension: X in [-25.2, -16.2], Y in [35.80, 38.60] (clear of Vawter L-end X=-11.39!)
    mb_sh.add_box(-25.2, -16.2, 35.80, 38.60, 0.0, z_f1, mats["concrete"])
    mb_tr.add_box(-25.26, -16.14, 38.58, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    mb_tr.add_box(-16.22, -16.14, 35.80, 38.66, z_f1 - 0.06, z_f1 + 0.06, mats["limestone"])
    # East Bay Entrance Pavilion projecting to X=+20.30, Y=[26.6, 30.9] (exact GIS FID 66 East projection!)
    mb_sh.add_box(+19.2, +20.30, 26.60, 30.90, 0.0, z_f1, mats["limestone"])

    # NE & SE 1-story Dining Terrace Wings seated FLUSH against Warren & Vawter inner walls (indiana_2023_6in_windsor_overlay.jpg!)
    se_poly = [(-3.20, 21.68), (+18.85, -0.35), (+18.85, 21.68)]
    ne_poly = [(-3.20, 35.82), (+18.85, 35.82), (+18.85, 57.85)]
    for poly in (se_poly, ne_poly):
        mb_sh.add_prism(poly, 0.0, z_d1, mats["brick_tudor"])
        mb_tr.add_prism(poly, z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
        # Parapet coping around pocket edges
        for i in range(len(poly)):
            p0, p1 = poly[i], poly[(i + 1) % len(poly)]
            if abs(p0[1] - p1[1]) < 0.05:
                continue  # skip shared seam with main terrace
            mb_tr.add_beam((p0[0], p0[1], z_par - 0.16), (p1[0], p1[1], z_par - 0.16), 0.34, 0.32, mats["brick_tudor"])
            mb_tr.add_beam((p0[0], p0[1], z_par + 0.04), (p1[0], p1[1], z_par + 0.04), 0.42, 0.10, mats["limestone"])

    # SW 1-Story Brick Connector Wing connecting Dining Court SW FLUSH into Wood Hall NE end wall (0 lawn gap!)
    sw_conn = [(-25.20, 21.68), (-25.20, 6.25), (-21.00, 2.05), (-21.00, 21.68)]
    mb_sh.add_prism(sw_conn, 0.0, z_d1, mats["brick_tudor"])
    mb_tr.add_prism(sw_conn, z_d1 + GAP, z_d1 + 0.14, mats["tpo_roof"])
    for p0, p1 in (((-25.20, 21.68), (-25.20, 6.25)), ((-21.00, 2.05), (-21.00, 21.68))):
        mb_tr.add_beam((p0[0], p0[1], z_par - 0.16), (p1[0], p1[1], z_par - 0.16), 0.34, 0.32, mats["brick_tudor"])
        mb_tr.add_beam((p0[0], p0[1], z_par + 0.04), (p1[0], p1[1], z_par + 0.04), 0.42, 0.10, mats["limestone"])

    # =========================================================================
    # 2. 1-STORY WEST KITCHEN & ADA RESTROOM SHELL (X in [-25.2, -15.8], Y in [21.70, 38.60])
    # =========================================================================
    k_s_ops = [(-19.8, -17.4, z_f1 + 1.05, z_f1 + 2.55)]  # Clear of SW flush connector (-25.2..-21.0)!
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
    dn_ops = []
    for xb in xs_bays:
        if xb <= -4.5:
            dn_ops.append((xb - 1.15, xb + 1.15, z_f1 + 0.85, z_f1 + 3.15))  # Tall 1F dining hall windows
        dn_ops.append((xb - 1.00, xb + 1.00, z_d1 + 0.70, z_eave - 0.65))  # 2F Clerestory windows
    add_wall_u(mb_sh, 21.70, 21.70 + WT, -15.8, +19.2, z_f1 + 0.064, z_eave, mats["brick_tudor"], openings=dn_ops)
    add_wall_u(mb_sh, 35.80 - WT, 35.80, -15.8, +19.2, z_f1 + 0.064, z_eave, mats["brick_tudor"], openings=dn_ops)
    for (xa, xb, za, zb) in dn_ops:
        add_tudor_win_u(mb_tr, mb_gl, xa, xb, 21.70, 21.70 + WT, za, zb, False, mats, n_cols=3, transom=(za < z_d1))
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
        mb_gl.add_quad((19.08, y0 + 0.15, z_f1 + 1.06), (19.08, y1 - 0.15, z_f1 + 1.06),
                       (19.08, y1 - 0.15, z_f1 + 2.93), (19.08, y0 + 0.15, z_f1 + 2.93), mats["glass"])
    # Brass handles + copper entry lanterns + 2 broad limestone steps
    for yh in (28.60, 28.90):
        mb_tr.add_cyl_z(19.20, yh, z_f1 + 1.02, z_f1 + 1.38, 0.018, mats["brass_gold"], segs=8)
    for yl in (26.96, 30.54):
        mb_tr.add_box(19.76, 19.98, yl - 0.12, yl + 0.12, z_f1 + 2.15, z_f1 + 2.65, mats["copper_pat"])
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
        mb_fu.add_cyl_z(xt, ym, z_eave - 2.55, z_eave - 2.15, 0.34, mats["lamp_glow"], segs=12)
        mb_fu.add_cyl_z(xt, ym, z_eave - 2.60, z_eave - 2.55, 0.38, mats["brass_gold"], segs=12)
    # Interior drywall liners on South, North, East, West Dining Hall walls + Baseboards!
    add_wall_u(mb_in, 22.046, 22.066, -15.44, 18.84, z_f1 + GAP, z_eave - 0.18, mats["drywall"], openings=dn_ops)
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
                mb_fu.add_cyl_z(px, ty - 0.26, z_f1 + 0.794, z_f1 + 0.818, 0.13, mats["porcelain"], segs=12)
                mb_fu.add_cyl_z(px, ty + 0.26, z_f1 + 0.794, z_f1 + 0.818, 0.13, mats["porcelain"], segs=12)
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
    for (sx, sy, mkey, is_pizza) in stations:
        # Articulated serving counter w/ recessed dark charcoal toe-kick & walnut Shaker front panels!
        mb_fu.add_box(sx - 0.86, sx + 0.86, sy - 1.52, sy + 1.52, z_f1 + 0.02, z_f1 + 0.12, mats["metal_dark"])
        mb_fu.add_box(sx - 0.90, sx + 0.90, sy - 1.55, sy + 1.55, z_f1 + 0.124, z_f1 + 0.92, mats["limestone"])
        for py_p in (sy - 1.00, sy, sy + 1.00):
            mb_fu.add_box(sx + 0.90, sx + 0.93, py_p - 0.42, py_p + 0.42, z_f1 + 0.20, z_f1 + 0.84, mats["wood_walnut"])
        mb_fu.add_box(sx - 0.96, sx + 0.96, sy - 1.60, sy + 1.60, z_f1 + 0.924, z_f1 + 0.98, mats["stainless"])
        # 4 stainless chafing pans w/ appetizing culinary trays recessed on counter top!
        food_mats = [mats["fabric_gold"], mats["fabric_green"], mats["fabric_burg"], mats["wood_oak"]]
        for fi, py in enumerate((sy - 1.10, sy - 0.38, sy + 0.38, sy + 1.10)):
            mb_fu.add_box(sx - 0.44, sx + 0.44, py - 0.29, py + 0.29, z_f1 + 0.985, z_f1 + 1.05, mats["stainless"])
            mb_fu.add_box(sx - 0.38, sx + 0.38, py - 0.23, py + 0.23, z_f1 + 1.054, z_f1 + 1.08, food_mats[fi % 4])
        # Glass sneeze guard canopy on stainless uprights (strictly clear of glass plane — 0 BVH overlap!)
        for py in (sy - 1.53, sy + 1.53):
            mb_fu.add_cyl_z(sx + 0.72, py, z_f1 + 0.984, z_f1 + 1.43, 0.02, mats["stainless"], segs=8)
        mb_gl.add_quad((sx + 0.88, sy - 1.48, z_f1 + 1.44), (sx + 0.88, sy + 1.48, z_f1 + 1.44),
                       (sx + 0.15, sy + 1.48, z_f1 + 1.56), (sx + 0.15, sy - 1.48, z_f1 + 1.56), mats["glass"])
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
    # Hollow Stainless Double Sink on South Kitchen Wall (-22.6..-19.8, Y=[22.15..23.05])
    mb_fu.add_box(-22.60, -19.80, 22.12, 23.05, z_f1 + 0.02, z_f1 + 0.88, mats["stainless"])
    # Hollow sink rim around two basins (-22.3..-21.35 & -21.05..-20.1)
    for (x0, x1, y0, y1) in ((-22.60, -19.80, 22.12, 22.30), (-22.60, -19.80, 22.90, 23.05),
                             (-22.60, -22.30, 22.304, 22.896), (-21.35, -21.05, 22.304, 22.896), (-20.10, -19.80, 22.304, 22.896)):
        mb_fu.add_box(x0, x1, y0, y1, z_f1 + 0.884, z_f1 + 0.95, mats["stainless"])
    mb_fu.add_cyl_z(-21.20, 22.24, z_f1 + 0.954, z_f1 + 1.24, 0.022, mats["chrome"], segs=8)
    mb_fu.add_box(-21.24, -21.16, 22.24, 22.52, z_f1 + 1.21, z_f1 + 1.26, mats["chrome"])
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


def build_wood_sw_annex_and_site(mb_sh, mb_tr, mb_rf, mb_st, mb_fo, mats):
    """Build Wood Hall 1-story SW service annex (FID 64) + 3rd St. Circular Sculpture/Petunia Plaza + Courtyards (clear of Shealy!)."""
    # 1. Wood Hall 1-Story SW Brick Service Annex seated 100% FLUSH against Wood SE outer brick wall (>0.85m clear of bay 1!)
    fr_wood_l = Frame(-55.70, -24.40, +90.29).child(-11.22, -4.72, +45.0)
    mb_sh.add_box(-31.95, -23.80, +0.01, +9.80, 0.0, 3.85, mats["brick_tudor"], fr=fr_wood_l)
    mb_tr.add_box(-32.00, -23.74, +0.01, +9.86, 3.854, 3.98, mats["tpo_roof"], fr=fr_wood_l)
    for (u0, u1, v0, v1) in ((-32.00, -23.74, +9.54, +9.86), (-32.00, -31.68, +0.01, +9.53), (-24.06, -23.74, +0.01, +9.53)):
        mb_tr.add_box(u0, u1, v0, v1, 3.984, 4.28, mats["limestone"], fr=fr_wood_l)
    # Recessed double service doors on SW annex outer face
    mb_tr.add_box(-28.80, -26.40, +9.805, +9.90, 0.0, 2.45, mats["door_oak_dk"], fr=fr_wood_l)
    mb_tr.add_box(-29.00, -26.20, +9.805, +9.94, 2.454, 2.68, mats["limestone"], fr=fr_wood_l)

    # =========================================================================
    # 2. ICONIC 3RD ST. CIRCULAR PINK-PETUNIA SCULPTURE PLAZA (1:1 purdue_housing_windsor_hero.jpg!)
    # Centered at (-25.5, -24.5) right in front of Wood Hall's East 3-story Limestone Oriel Bay!
    # Strictly X in [-38.5, -13.5], Y in [-37.0, -11.5] -> >= 2.4 m CLEAR of Shealy (X=-11.09, Y=-37.76)!
    # =========================================================================
    cx, cy = -25.5, -24.5
    # Concentric concrete pedestrian ring + brick band + limestone raised curb ring + soil bed!
    mb_st.add_cyl_z(cx, cy, 0.0, 0.035, 11.2, mats["concrete_walk"], segs=36)
    mb_st.add_cyl_z(cx, cy, 0.036, 0.050, 7.6, mats["brick_paver"], segs=32)
    mb_st.add_cyl_z(cx, cy, 0.052, 0.34, 4.35, mats["limestone"], segs=28)
    mb_st.add_cyl_z(cx, cy, 0.344, 0.44, 4.05, mats["soil_mulch"], segs=28)
    # Lush Circular Pink/Rose Petunia Floral Ring (dense multi-cluster floral petals matching hero photo!)
    for i in range(28):
        ang = 2.0 * math.pi * i / 28.0
        for r_ring in (2.35, 3.25):
            fx = cx + r_ring * math.cos(ang + (0.11 if r_ring > 2.8 else 0.0))
            fy = cy + r_ring * math.sin(ang + (0.11 if r_ring > 2.8 else 0.0))
            add_shrub(mb_fo, fx, fy, 0.44, radius=0.46, height=0.38, mat_fol=mats["fol_green"],
                      seed=100 + i * 7 + int(r_ring * 10), mat_bloom=mats["flower_pink"])
    # Central Purdue Modern Bronze Arch/Ribbon Sculpture on Stepped Limestone Pedestal (purdue_housing_windsor_hero.jpg!)
    mb_tr.add_cyl_z(cx, cy, 0.444, 0.78, 1.35, mats["limestone"], segs=16)
    mb_tr.add_cyl_z(cx, cy, 0.784, 1.25, 0.92, mats["limestone"], segs=16)
    # Sweeping dark-bronze twin sculptural arcs rising to Z = 3.85 m!
    for k in range(12):
        t0, t1 = k / 12.0, (k + 1) / 12.0
        a0, a1 = -0.35 + t0 * 3.84, -0.35 + t1 * 3.84
        p0 = (cx + 0.85 * math.cos(a0), cy + 0.32 * math.sin(a0), 1.25 + 2.45 * math.sin(t0 * math.pi))
        p1 = (cx + 0.85 * math.cos(a1), cy + 0.32 * math.sin(a1), 1.25 + 2.45 * math.sin(t1 * math.pi))
        mb_tr.add_beam(p0, p1, 0.14, 0.18, mats["bronze_frame"])
        q0 = (cx - 0.32 * math.sin(a0), cy + 0.85 * math.cos(a0), 1.25 + 2.10 * math.sin(t0 * math.pi))
        q1 = (cx - 0.32 * math.sin(a1), cy + 0.85 * math.cos(a1), 1.25 + 2.10 * math.sin(t1 * math.pi))
        mb_tr.add_beam(q0, q1, 0.12, 0.16, mats["copper_pat"])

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
    lamp_pts = [(-35.0, -21.2), (-35.0, -27.8), (-16.5, -24.5), (+23.2, +25.4), (+23.2, +32.1),
                (+38.0, +25.4), (+38.0, +32.1), (+16.2, -17.8), (+28.2, -17.8), (+16.2, +75.2), (+28.2, +75.2)]
    for lx, ly in lamp_pts:
        mb_tr.add_cyl_z(lx, ly, 0.0, 0.45, 0.14, mats["metal_dark"], segs=10, r_top=0.10)
        mb_tr.add_cyl_z(lx, ly, 0.454, 3.25, 0.055, mats["metal_dark"], segs=10, r_top=0.04)
        mb_tr.add_sphere(lx, ly, 3.45, 0.20, mats["lamp_glow"], segs=10, rings=7)
        mb_tr.add_cyl_z(lx, ly, 3.62, 3.74, 0.12, mats["metal_dark"], segs=10, r_top=0.02)
    for bx, by in ((-25.5, -14.2), (-25.5, -34.8), (+31.0, +25.6), (+31.0, +31.9)):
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
    for idx, (tx, ty, th, tr) in enumerate(tree_pts):
        add_campus_tree(mb_fo, tx, ty, 0.0, height=th, crown_r=tr, mat_bark=mats["bark"],
                        mat_fol=mats["fol_green"] if idx % 2 == 0 else mats["fol_dark"], seed=900 + idx * 19)
