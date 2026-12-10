"""Level 1 (1F: Z = 0.45..3.45 m) Grand Formal & Brotherhood Common Floor for Rank 108: Pi Kappa Alpha.
Rooms: Grand Marble Foyer w/ Closed-Spandrel Staircase & 1922 Charter, Formal Brotherhood Great Room w/ Carved
Limestone Fireplace & Smythe Trophy Wall, Chapter Library, 3-Table Formal Chapter Dining Hall, Commercial Kitchen
& Scullery, 1F ADA Guest Restroom (frosted windows + open stall), and Rear Parking Vestibule.
"""
import bmesh
from pike_config import (
    X_WEST, X_OUTER_E, X_MID_E, Y_S0, Y_S1, Y_N1, Y_N0, Y_CTR, EXT_T,
    Z_F1, Z_F1_CEIL, Z_F2,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh, add_area_light,
)
from pike_furniture import (
    add_sofa, add_armchair, add_slatted_chair, add_table, add_candelabra,
    add_fireplace, add_bookshelf, add_toilet_fixture, add_hollow_sink_vanity,
    add_chandelier, add_ceiling_drum,
)


def framed_art(bm, p0, p1, p2, p3, normal_xy, m_frame, m_art, uv_layer):
    """Mounted framed painting / charter plaque / TV strictly flush to wall."""
    nx, ny = normal_xy
    bm_uv_quad(bm, (p0[0] + nx * 0.032, p0[1] + ny * 0.032, p0[2]),
               (p1[0] + nx * 0.032, p1[1] + ny * 0.032, p1[2]),
               (p2[0] + nx * 0.032, p2[1] + ny * 0.032, p2[2]),
               (p3[0] + nx * 0.032, p3[1] + ny * 0.032, p3[2]), m_art, uv_layer)
    xs = [p[0] for p in (p0, p1, p2, p3)]
    ys = [p[1] for p in (p0, p1, p2, p3)]
    zs = [p[2] for p in (p0, p1, p2, p3)]
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    t = 0.045
    if abs(nx) > 0.5:
        xa, xb = (x0, x0 + 0.030) if nx > 0 else (x0 - 0.030, x0)
        bm_box(bm, xa, xb, y0 - t, y1 + t, z0 - t, z0, m_frame)
        bm_box(bm, xa, xb, y0 - t, y1 + t, z1, z1 + t, m_frame)
        bm_box(bm, xa, xb, y0 - t, y0, z0, z1, m_frame)
        bm_box(bm, xa, xb, y1, y1 + t, z0, z1, m_frame)
    else:
        ya, yb = (y0, y0 + 0.030) if ny > 0 else (y0 - 0.030, y0)
        bm_box(bm, x0 - t, x1 + t, ya, yb, z0 - t, z0, m_frame)
        bm_box(bm, x0 - t, x1 + t, ya, yb, z1, z1 + t, m_frame)
        bm_box(bm, x0 - t, x0, ya, yb, z0, z1, m_frame)
        bm_box(bm, x1, x1 + t, ya, yb, z0, z1, m_frame)


def build_interior_f1(M, coll, root):
    """Build complete Level 1 architectural slabs, partitions, grand stair, furnishings & invisible Cycles lights."""
    bm_arch = bmesh.new()
    bm_furn = bmesh.new()

    arch_mats = [
        M["foyer_tile"], M["oak_floor"], M["tile_kitchen"], M["tile_bath"], M["subway_tile"],
        M["plaster_cream"], M["wainscot_wh"], M["ceil_white"], M["mahogany"], M["brass"],
        M["stall_panel"], M["tex_exit"], M["walnut"],
    ]
    (MA_FOYER, MA_OAK, MA_KTILE, MA_BTILE, MA_SUBWAY, MA_CREAM, MA_WAINS,
     MA_CEIL, MA_MAHOG, MA_BRASS, MA_STALL, MA_EXIT, MA_WALNUT) = range(13)

    furn_mats = [
        M["leather_cognac"], M["fabric_garnet"], M["fabric_gold"], M["fabric_cream"],
        M["mahogany"], M["walnut"], M["oak_furn"], M["wainscot_wh"], M["linen_white"],
        M["limestone"], M["wrought_iron"], M["hearth_fire"], M["charred_log"],
        M["brass"], M["chrome"], M["stainless"], M["porcelain"], M["marble_wh"],
        M["mirror"], M["warm_glow"], M["emerald_lamp"],
        M["book_red"], M["book_navy"], M["book_green"], M["book_tan"],
        M["tex_rug_garnet"], M["tex_rug_suite"], M["tex_charter"], M["tex_composite"],
        M["tex_art_campus"], M["tex_art_house"],
    ]
    (MF_LEATH, MF_GARN, MF_GOLD, MF_CREAM, MF_MAHOG, MF_WALNUT, MF_OAK, MF_WHITE, MF_LINEN,
     MF_LIME, MF_IRON, MF_FIRE, MF_LOG, MF_BRASS, MF_CHROME, MF_STEEL, MF_PORC, MF_MARBLE,
     MF_MIRROR, MF_GLOW, MF_EMER, MF_BRED, MF_BNAV, MF_BGRN, MF_BTAN,
     MF_RUG_G, MF_RUG_S, MF_CHARTER, MF_COMP, MF_ART_C, MF_ART_H) = range(31)

    uv_a = bm_arch.loops.layers.uv.verify()
    uv_f = bm_furn.loops.layers.uv.verify()

    z0, zc = Z_F1, Z_F1_CEIL
    xw = X_WEST + EXT_T          # -285.46
    xe_o = X_OUTER_E - EXT_T     # -274.52
    xe_m = X_MID_E - EXT_T       # -273.29

    # 1. Room-Specific Finished 1F Floor Slabs (Z = z0 - 0.03 .. z0)
    # Formal Dining Hall (South Outer + South Intermediate East): Y = 382.72..399.15
    bm_box(bm_arch, xw, xe_o, Y_S0 + EXT_T, Y_S1, z0 - 0.03, z0, MA_OAK)
    bm_box(bm_arch, -280.10, xe_m, Y_S1, 399.15, z0 - 0.03, z0, MA_OAK)
    # Commercial Kitchen & Scullery (West South-Intermediate): X = xw..-280.10, Y = Y_S1..399.15
    bm_box(bm_arch, xw, -280.10, Y_S1, 399.15, z0 - 0.03, z0, MA_KTILE)
    # Grand Checkered Marble Foyer & Rear Vestibule (Center): Y = 399.15..408.95 (except West ADA Restroom Y=405.40..415.63)
    bm_box(bm_arch, -280.10, xe_m, 399.15, 408.95, z0 - 0.03, z0, MA_FOYER)
    bm_box(bm_arch, xw, -280.10, 399.15, 405.40, z0 - 0.03, z0, MA_FOYER)
    # 1F Guest ADA Restroom (West Center-North): X = xw..-280.10, Y = 405.40..415.63
    bm_box(bm_arch, xw, -280.10, 405.40, Y_N1, z0 - 0.03, z0, MA_BTILE)
    # Formal Brotherhood Great Room (East/Center North-Intermediate): X = -280.10..xe_m, Y = 408.95..415.63
    bm_box(bm_arch, -280.10, xe_m, 408.95, Y_N1, z0 - 0.03, z0, MA_OAK)
    # Chapter Library & Study (Far North Outer Wing): X = xw..xe_o, Y = Y_N1..Y_N0 - EXT_T
    bm_box(bm_arch, xw, xe_o, Y_N1, Y_N0 - EXT_T, z0 - 0.03, z0, MA_OAK)

    # 2. Continuous 1F Ceiling / 2F Subfloor Slab (Z = 3.45..Z_F2 - 0.025 m so 2F finished floors NEVER z-fight!)
    z_sub = Z_F2 - 0.025
    bm_box(bm_arch, xw, xe_o, Y_S0 + EXT_T, Y_S1, zc, z_sub, MA_CEIL)
    bm_box(bm_arch, xw, xe_m, Y_S1, 406.90, zc, z_sub, MA_CEIL)
    bm_box(bm_arch, xw, -280.10, 406.90, Y_N1, zc, z_sub, MA_CEIL)
    bm_box(bm_arch, -277.15, xe_m, 406.90, 408.95, zc, z_sub, MA_CEIL)
    bm_box(bm_arch, -280.10, xe_m, 408.95, Y_N1, zc, z_sub, MA_CEIL)
    bm_box(bm_arch, xw, xe_o, Y_N1, Y_N0 - EXT_T, zc, z_sub, MA_CEIL)
    # Clean cream-plaster inner corner pilasters covering wing step-back brick corners (ZERO raw brick indoors!)
    bm_box(bm_arch, xe_o - 0.04, xe_o + EXT_T + 0.04, Y_S1 - 0.04, Y_S1 + EXT_T + 0.04, z0, zc, MA_CREAM)
    bm_box(bm_arch, xe_o - 0.04, xe_o + EXT_T + 0.04, Y_N1 - EXT_T - 0.04, Y_N1 + 0.04, z0, zc, MA_CREAM)

    # 3. 1F Interior Partitions (100% clear of ALL East/West windows!) + Cased Mahogany Archways & Doorways!
    # (a) Foyer / Dining Hall E-W wall at Y = 399.15 (wide formal archway into Dining + service door to Kitchen)
    bm_wall_with_openings(bm_arch, "x", 399.15, -0.07, 0.07, xw, xe_m, z0, zc,
                          [(-283.20, -282.10, z0, z0 + 2.20), (-277.30, -275.00, z0, z0 + 2.55)], MA_CREAM)
    # (b) Foyer / Great Room E-W wall at Y = 408.95 (wide formal archway East of stair!)
    bm_wall_with_openings(bm_arch, "x", 408.95, -0.07, 0.07, -280.10, xe_m, z0, zc,
                          [(-276.60, -274.40, z0, z0 + 2.55)], MA_CREAM)
    # (c) Kitchen / Dining & Vestibule / Foyer & Restroom / Great Room N-S spine wall at X = -280.10
    bm_wall_with_openings(bm_arch, "y", -280.10, -0.07, 0.07, Y_S1, Y_N1, z0, zc,
                          [(394.50, 395.60, z0, z0 + 2.20), (401.60, 403.30, z0, z0 + 2.35), (406.40, 407.45, z0, z0 + 2.20)], MA_CREAM)
    # (d) Kitchen South Wall at Y = Y_S1 (391.61) w/ double swing butler doorway into South Dining Hall!
    bm_wall_with_openings(bm_arch, "x", Y_S1, -0.07, 0.07, xw, -280.03, z0, zc,
                          [(-283.40, -281.90, z0, z0 + 2.22)], MA_CREAM)
    # (e) Rear Vestibule / 1F ADA Restroom E-W wall at Y = 405.40 (doorway from Rear Vestibule into Restroom!)
    bm_wall_with_openings(bm_arch, "x", 405.40, -0.07, 0.07, xw, -280.03, z0, zc,
                          [(-282.60, -281.55, z0, z0 + 2.20)], MA_CREAM)
    # (f) Great Room & Restroom / North Chapter Library E-W wall at Y = Y_N1 (415.63) w/ grand pocket archway into Library!
    bm_wall_with_openings(bm_arch, "x", Y_N1, -0.07, 0.07, xw, xe_o, z0, zc,
                          [(-278.50, -276.30, z0, z0 + 2.55)], MA_CREAM)

    # Cased Mahogany Trim on Key 1F Doorways & Archways
    for (x0, x1, y0, y1, h_op) in [
        (-277.30, -275.00, 399.06, 399.24, 2.55), (-276.60, -274.40, 408.86, 409.04, 2.55),
        (-278.50, -276.30, Y_N1 - 0.09, Y_N1 + 0.09, 2.55), (-282.60, -281.55, 405.31, 405.49, 2.20),
    ]:
        bm_box(bm_arch, x0 - 0.08, x0, y0, y1, z0, z0 + h_op + 0.07, MA_MAHOG)
        bm_box(bm_arch, x1, x1 + 0.08, y0, y1, z0, z0 + h_op + 0.07, MA_MAHOG)
        bm_box(bm_arch, x0 - 0.08, x1 + 0.08, y0, y1, z0 + h_op, z0 + h_op + 0.09, MA_MAHOG)
    for (dy0, dy1, h_op) in [(401.60, 403.30, 2.35), (406.40, 407.45, 2.20)]:
        bm_box(bm_arch, -280.19, -280.01, dy0 - 0.08, dy0, z0, z0 + h_op + 0.07, MA_MAHOG)
        bm_box(bm_arch, -280.19, -280.01, dy1, dy1 + 0.08, z0, z0 + h_op + 0.07, MA_MAHOG)
        bm_box(bm_arch, -280.19, -280.01, dy0 - 0.08, dy1 + 0.08, z0 + h_op, z0 + h_op + 0.09, MA_MAHOG)

    # Continuous White Baseboards & Wainscoting in Formal 1F Rooms + 4-Wall White Subway Tile in 1F ADA Restroom!
    bm_box(bm_arch, -280.02, -279.99, 403.32, 406.38, z0, z0 + 0.14, MA_WAINS)
    bm_box(bm_arch, -280.02, -279.99, 399.22, 401.58, z0, z0 + 0.14, MA_WAINS)
    bm_box(bm_arch, -280.02, xe_m - 0.01, 399.22, 399.25, z0, z0 + 0.14, MA_WAINS)
    # 1F Dining Hall Wainscot + Chair Rail along South & West walls (strictly below 1F window sill 1.33 m!)
    bm_box(bm_arch, xw + 0.01, xe_o - 0.01, Y_S0 + EXT_T + 0.01, Y_S0 + EXT_T + 0.04, z0, z0 + 0.80, MA_WAINS)
    bm_box(bm_arch, xw + 0.01, xe_o - 0.01, Y_S0 + EXT_T + 0.01, Y_S0 + EXT_T + 0.065, z0 + 0.78, z0 + 0.83, MA_WAINS)
    bm_box(bm_arch, xw + 0.01, xw + 0.04, Y_S0 + EXT_T + 0.01, Y_S1 - 0.08, z0, z0 + 0.80, MA_WAINS)
    # 1F Chapter Library Walnut Wainscot along North Wall (strictly below 1.33 m window sill!)
    bm_box(bm_arch, xw + 0.01, xe_o - 0.01, Y_N0 - EXT_T - 0.04, Y_N0 - EXT_T - 0.01, z0, z0 + 0.80, MA_WALNUT)
    bm_box(bm_arch, xw + 0.01, xe_o - 0.01, Y_N0 - EXT_T - 0.065, Y_N0 - EXT_T - 0.01, z0 + 0.78, z0 + 0.83, MA_WALNUT)
    # 1F ADA Restroom 4-Wall White Subway Tile Wainscot (X=xw..-280.17, Y=405.47..415.56, Z=z0..z0+1.45, clear of West windows!)
    bm_box(bm_arch, -280.21, -280.17, 407.48, Y_N1 - 0.08, z0, z0 + 1.45, MA_SUBWAY)
    bm_box(bm_arch, xw + 0.01, -280.17, Y_N1 - 0.11, Y_N1 - 0.07, z0, z0 + 1.45, MA_SUBWAY)
    bm_box(bm_arch, xw + 0.01, -282.65, 405.47, 405.51, z0, z0 + 1.45, MA_SUBWAY)
    bm_box(bm_arch, -281.50, -280.17, 405.47, 405.51, z0, z0 + 1.45, MA_SUBWAY)
    bm_box(bm_arch, xw + 0.01, xw + 0.04, 405.48, Y_N1 - 0.08, z0, z0 + 0.82, MA_SUBWAY)  # Under frosted West windows!

    # 4. Grand Hardwood & White-Spindle Staircase flush to North Foyer Wall (Y = 407.02..408.88) w/ Finished Closed Spandrel!
    n_st = 16
    st_dx = 2.85 / n_st
    st_dz = (Z_F2 - Z_F1) / n_st
    st_y0, st_y1 = 407.02, 408.88
    for k in range(n_st):
        sx1 = -277.20 - k * st_dx
        sx0 = sx1 - st_dx
        sz1 = z0 + (k + 1) * st_dz
        bm_box(bm_arch, sx0, sx1, st_y0, st_y1, max(z0, sz1 - st_dz), sz1 - 0.04, MA_WAINS)
        bm_box(bm_arch, sx0 - 0.02, sx1 + 0.02, st_y0 - 0.02, st_y1, sz1 - 0.04, sz1, MA_MAHOG)
        bm_cyl(bm_arch, 0.5 * (sx0 + sx1), st_y0 + 0.04, sz1, sz1 + 0.88, 0.017, 0.017, 8, MA_WAINS)
    # Closed finished cream-plaster under-stair spandrel enclosure + continuous white baseboard (ZERO floating gaps!)
    sp_pts = [
        (-277.20, st_y0 + 0.02, z0), (-280.03, st_y0 + 0.02, z0), (-280.03, st_y0 + 0.02, Z_F2 - 0.08), (-277.20, st_y0 + 0.02, z0 + 0.06),
        (-277.20, st_y1,        z0), (-280.03, st_y1,        z0), (-280.03, st_y1,        Z_F2 - 0.08), (-277.20, st_y1,        z0 + 0.06),
    ]
    sp_vs = [bm_arch.verts.new(p) for p in sp_pts]
    for ids in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm_arch.faces.new([sp_vs[i] for i in ids]).material_index = MA_CREAM
    bm_box(bm_arch, -280.02, -277.18, st_y0 - 0.01, st_y0 + 0.03, z0, z0 + 0.14, MA_WAINS)
    # Smooth sloped mahogany outer stringer & handrail + newel post w/ brass finial
    def _sloped(xa, za, xb, zb, y0, y1, th, mi):
        pts = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za),
               (xa, y0, za + th), (xb, y0, zb + th), (xb, y1, zb + th), (xa, y1, za + th)]
        vs = [bm_arch.verts.new(p) for p in pts]
        for ids in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
            bm_arch.faces.new([vs[i] for i in ids]).material_index = mi
    _sloped(-277.16, z0 + 0.96, -280.05, Z_F2 + 0.86, st_y0 - 0.01, st_y0 + 0.09, 0.065, MA_MAHOG)
    _sloped(-277.16, z0 + 0.04, -280.05, Z_F2 - 0.08, st_y0 - 0.04, st_y0 + 0.02, 0.24, MA_MAHOG)
    bm_box(bm_arch, -277.24, -277.08, st_y0 - 0.04, st_y0 + 0.12, z0, z0 + 1.12, MA_MAHOG)
    bm_cyl(bm_arch, -277.16, st_y0 + 0.04, z0 + 1.12, z0 + 1.22, 0.055, 0.055, 10, MA_BRASS)

    # Illuminated Green EXIT signs over Front Entry & West Rear Exit!
    bm_box(bm_arch, xe_m - 0.08, xe_m - 0.02, Y_CTR - 0.24, Y_CTR + 0.24, z0 + 2.48, z0 + 2.70, MA_EXIT)
    bm_uv_quad(bm_arch, (xe_m - 0.082, Y_CTR + 0.22, z0 + 2.50), (xe_m - 0.082, Y_CTR - 0.22, z0 + 2.50),
               (xe_m - 0.082, Y_CTR - 0.22, z0 + 2.68), (xe_m - 0.082, Y_CTR + 0.22, z0 + 2.68), MA_EXIT, uv_a)
    bm_box(bm_arch, xw + 0.02, xw + 0.08, 402.45 - 0.24, 402.45 + 0.24, z0 + 2.34, z0 + 2.56, MA_EXIT)
    bm_uv_quad(bm_arch, (xw + 0.082, 402.45 - 0.22, z0 + 2.36), (xw + 0.082, 402.45 + 0.22, z0 + 2.36),
               (xw + 0.082, 402.45 + 0.22, z0 + 2.54), (xw + 0.082, 402.45 - 0.22, z0 + 2.54), MA_EXIT, uv_a)

    # =========================================================================
    # 5. MUSEUM-GRADE 1F FURNISHING ACROSS ALL 7 ROOMS!
    # =========================================================================

    # --- (A) GRAND MARBLE FOYER (X=-280.0..-273.3, Y=399.2..408.9) ---
    # Framed 1922 Beta Phi Charter Plaque on West Foyer Wall (facing East!)
    framed_art(bm_furn, (-280.02, 404.05, z0 + 1.15), (-280.02, 405.15, z0 + 1.15),
               (-280.02, 405.15, z0 + 2.45), (-280.02, 404.05, z0 + 2.45), (+1, 0), MF_BRASS, MF_CHARTER, uv_f)
    # Upholstered Garnet Leather Foyer Bench beneath Charter Plaque (cleanly clear of stair spandrel!)
    bm_box(bm_furn, -279.96, -279.46, 404.10, 405.80, z0 + 0.38, z0 + 0.44, MF_MAHOG)
    bm_box(bm_furn, -279.94, -279.48, 404.13, 405.77, z0 + 0.44, z0 + 0.51, MF_GARN)
    for bx in (-279.90, -279.52):
        for by in (404.18, 405.72):
            bm_box(bm_furn, bx - 0.025, bx + 0.025, by - 0.025, by + 0.025, z0, z0 + 0.38, MF_MAHOG)
    # Smythe Award Trophy Console Table along South Foyer Wall (Y = 399.55) w/ 2 stemmed brass chalice trophies & glowing lamp!
    add_table(bm_furn, -278.75, 399.58, z0, 1.85, 0.46, 0.80, MF_MAHOG, MF_MAHOG)
    bm_cyl(bm_furn, -279.35, 399.58, z0 + 0.80, z0 + 1.14, 0.06, 0.04, 10, MF_BRASS)
    bm_cyl(bm_furn, -279.35, 399.58, z0 + 1.14, z0 + 1.38, 0.17, 0.11, 12, MF_GLOW)
    for tx in (-278.65, -278.20):  # Stemmed brass Smythe Chalice Trophies!
        bm_box(bm_furn, tx - 0.06, tx + 0.06, 399.52, 399.64, z0 + 0.80, z0 + 0.87, MF_WALNUT)
        bm_cyl(bm_furn, tx, 399.58, z0 + 0.87, z0 + 1.00, 0.025, 0.018, 10, MF_BRASS)
        bm_cyl(bm_furn, tx, 399.58, z0 + 1.00, z0 + 1.18, 0.045, 0.092, 12, MF_BRASS)
    add_chandelier(bm_furn, -276.60, Y_CTR, zc, MF_BRASS, MF_GLOW, arms=6)
    # Rear Parking Vestibule Bench & Coat Hooks (X = xw..-280.2, Y = 399.3..405.3)
    bm_box(bm_furn, -284.40, -282.80, 404.70, 405.22, z0 + 0.40, z0 + 0.46, MF_OAK)
    for bx in (-284.30, -282.90):
        bm_box(bm_furn, bx - 0.03, bx + 0.03, 404.75, 405.17, z0, z0 + 0.40, MF_OAK)
    add_ceiling_drum(bm_furn, -282.80, 402.40, zc, MF_BRASS, MF_GLOW, r=0.20)

    # --- (B) FORMAL BROTHERHOOD GREAT ROOM / LIVING LOUNGE (X=-280.0..-273.3, Y=409.0..415.5) ---
    bm_uv_quad(bm_furn, (-279.10, 409.90, z0 + 0.008), (-274.30, 409.90, z0 + 0.008),
               (-274.30, 414.70, z0 + 0.008), (-279.10, 414.70, z0 + 0.008), MF_RUG_G, uv_f)
    # Carved Indiana Limestone Fireplace on West Wall (X = -280.00, facing East!) + Purdue Bell Tower Oil Painting above!
    add_fireplace(bm_furn, -280.00, 412.25, z0, "E", MF_LIME, MF_IRON, MF_FIRE, MF_BRASS, MF_LOG)
    framed_art(bm_furn, (-279.96, 411.35, z0 + 1.54), (-279.96, 413.15, z0 + 1.54),
               (-279.96, 413.15, z0 + 2.66), (-279.96, 411.35, z0 + 2.66), (+1, 0), MF_BRASS, MF_ART_C, uv_f)
    # Plush Cognac-Leather & Garnet Conversation Grouping facing Fireplace!
    add_sofa(bm_furn, -275.40, 412.25, z0, 2.40, "W", MF_LEATH, MF_GOLD, MF_MAHOG)
    add_sofa(bm_furn, -277.50, 410.25, z0, 2.00, "N", MF_GARN, MF_CREAM, MF_MAHOG)
    add_armchair(bm_furn, -277.60, 414.30, z0, "S", MF_LEATH, MF_MAHOG, MF_GOLD)
    add_table(bm_furn, -277.45, 412.25, z0, 0.90, 1.35, 0.45, MF_MAHOG, MF_MAHOG)
    # Coffee table books + brass tray + mugs
    bm_box(bm_furn, -277.65, -277.25, 411.80, 412.15, z0 + 0.45, z0 + 0.49, MF_BRED)
    bm_box(bm_furn, -277.62, -277.28, 411.83, 412.12, z0 + 0.49, z0 + 0.525, MF_GOLD)
    bm_box(bm_furn, -277.68, -277.22, 412.40, 412.78, z0 + 0.45, z0 + 0.47, MF_BRASS)
    bm_cyl(bm_furn, -277.50, 412.56, z0 + 0.47, z0 + 0.57, 0.04, 0.04, 10, MF_LINEN)
    # Framed Beta Phi Composite on South Great Room Wall (Y = 409.04, facing +Y -> x_hi to x_lo un-mirrored!)
    framed_art(bm_furn, (-277.35, 409.04, z0 + 1.18), (-278.95, 409.04, z0 + 1.18),
               (-278.95, 409.04, z0 + 2.28), (-277.35, 409.04, z0 + 2.28), (0, +1), MF_MAHOG, MF_COMP, uv_f)
    add_chandelier(bm_furn, -277.00, 412.25, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (C) WALNUT CHAPTER LIBRARY & STUDY (North Outer Wing: X=xw..xe_o, Y=415.7..424.5) ---
    book_mis = [MF_BRED, MF_BNAV, MF_BGRN, MF_BTAN, MF_GARN]
    # Twin stocked mahogany bookcases along South Library Wall (Y = 415.92, cleanly clear of archway X=-278.5..-276.3!)
    add_bookshelf(bm_furn, -282.60, 415.92, z0, 2.80, "N", MF_WALNUT, book_mis)
    add_bookshelf(bm_furn, -279.95, 415.92, z0, 2.10, "N", MF_WALNUT, book_mis)
    # Grand Mahogany Seminar Study Table w/ 8 slatted chairs + 2 glowing emerald bankers' lamps!
    bm_uv_quad(bm_furn, (-283.20, 417.60, z0 + 0.008), (-276.20, 417.60, z0 + 0.008),
               (-276.20, 422.90, z0 + 0.008), (-283.20, 422.90, z0 + 0.008), MF_RUG_G, uv_f)
    add_table(bm_furn, -279.80, 420.25, z0, 4.20, 1.35, 0.76, MF_MAHOG, MF_MAHOG)
    for dx in (-1.45, -0.48, 0.48, 1.45):
        add_slatted_chair(bm_furn, -279.80 + dx, 420.25 - 0.88, z0, "N", MF_WALNUT, MF_GARN)
        add_slatted_chair(bm_furn, -279.80 + dx, 420.25 + 0.88, z0, "S", MF_WALNUT, MF_GARN)
    for lx in (-280.90, -278.70):  # Glowing emerald bankers' lamps on library table!
        bm_cyl(bm_furn, lx, 420.25, z0 + 0.76, z0 + 0.80, 0.08, 0.07, 10, MF_BRASS)
        bm_cyl(bm_furn, lx, 420.25, z0 + 0.80, z0 + 1.08, 0.016, 0.014, 8, MF_BRASS)
        bm_box(bm_furn, lx - 0.14, lx + 0.14, 420.16, 420.34, z0 + 1.06, z0 + 1.18, MF_EMER)
    # Framed archival 2023 Chapter House print on North wall between North windows (X = -279.95, Y = Y_N0 - EXT_T)!
    framed_art(bm_furn, (-278.95, Y_N0 - EXT_T - 0.02, z0 + 1.25), (-280.95, Y_N0 - EXT_T - 0.02, z0 + 1.25),
               (-280.95, Y_N0 - EXT_T - 0.02, z0 + 2.45), (-278.95, Y_N0 - EXT_T - 0.02, z0 + 2.45), (0, -1), MF_BRASS, MF_ART_H, uv_f)
    # Twin Reading Armchairs in NE corner
    add_armchair(bm_furn, -276.00, 423.20, z0, "W", MF_LEATH, MF_WALNUT, MF_GOLD)
    add_chandelier(bm_furn, -281.30, 420.25, zc, MF_BRASS, MF_GLOW, arms=6)
    add_chandelier(bm_furn, -278.10, 420.25, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (D) FORMAL CHAPTER DINING & BANQUET HALL (South Wing + South-East Intermediate: Y=382.8..399.0) ---
    # 3 Grand Mahogany Banquet Tables w/ Garnet Runners, Porcelain Plates, 3-Arm Brass Candelabras & 24 Slatted Chairs!
    for tx, ty, twx, twy, orient in [
        (-280.00, 385.10, 4.40, 1.15, "EW"),
        (-280.00, 389.00, 4.40, 1.15, "EW"),
        (-276.80, 395.30, 1.20, 4.60, "NS"),
    ]:
        add_table(bm_furn, tx, ty, z0, twx, twy, 0.76, MF_MAHOG, MF_MAHOG)
        if orient == "EW":
            bm_box(bm_furn, tx - 2.05, tx + 2.05, ty - 0.16, ty + 0.16, z0 + 0.76, z0 + 0.768, MF_GARN)
            for cx_o in (-1.15, 0.0, 1.15):
                add_candelabra(bm_furn, tx + cx_o, ty, z0 + 0.768, MF_BRASS, MF_LINEN, MF_GLOW)
            for dx in (-1.65, -0.55, 0.55, 1.65):
                add_slatted_chair(bm_furn, tx + dx, ty - 0.76, z0, "N", MF_MAHOG, MF_GARN)
                add_slatted_chair(bm_furn, tx + dx, ty + 0.76, z0, "S", MF_MAHOG, MF_GARN)
                bm_cyl(bm_furn, tx + dx, ty - 0.36, z0 + 0.76, z0 + 0.78, 0.13, 0.13, 12, MF_PORC)
                bm_cyl(bm_furn, tx + dx, ty + 0.36, z0 + 0.76, z0 + 0.78, 0.13, 0.13, 12, MF_PORC)
        else:
            bm_box(bm_furn, tx - 0.16, tx + 0.16, ty - 2.15, ty + 2.15, z0 + 0.76, z0 + 0.768, MF_GARN)
            for cy_o in (-1.20, 0.0, 1.20):
                add_candelabra(bm_furn, tx, ty + cy_o, z0 + 0.768, MF_BRASS, MF_LINEN, MF_GLOW)
            for dy in (-1.65, -0.55, 0.55, 1.65):
                add_slatted_chair(bm_furn, tx - 0.78, ty + dy, z0, "E", MF_MAHOG, MF_GARN)
                add_slatted_chair(bm_furn, tx + 0.78, ty + dy, z0, "W", MF_MAHOG, MF_GARN)
                bm_cyl(bm_furn, tx - 0.38, ty + dy, z0 + 0.76, z0 + 0.78, 0.13, 0.13, 12, MF_PORC)
                bm_cyl(bm_furn, tx + 0.38, ty + dy, z0 + 0.76, z0 + 0.78, 0.13, 0.13, 12, MF_PORC)
    # Articulated Mahogany Buffet Sideboard (turned legs, recessed paneled doors, brass knobs, molded top & silver urn!)
    for lx in (-279.90, -279.48):
        for ly in (392.28, 394.02):
            bm_cyl(bm_furn, lx, ly, z0, z0 + 0.14, 0.032, 0.026, 8, MF_MAHOG)
    bm_box(bm_furn, -279.96, -279.44, 392.22, 394.08, z0 + 0.14, z0 + 0.86, MF_MAHOG)
    bm_box(bm_furn, -279.98, -279.39, 392.18, 394.12, z0 + 0.86, z0 + 0.91, MF_MAHOG)
    for dy0, dy1 in [(392.30, 392.84), (392.92, 393.40), (393.48, 394.00)]:
        bm_box(bm_furn, -279.44, -279.41, dy0, dy1, z0 + 0.20, z0 + 0.80, MF_WALNUT)
        bm_cyl(bm_furn, -279.40, 0.5 * (dy0 + dy1), z0 + 0.52, z0 + 0.55, 0.018, 0.018, 8, MF_BRASS)
    bm_cyl(bm_furn, -279.68, 393.15, z0 + 0.91, z0 + 1.32, 0.12, 0.10, 12, MF_STEEL)
    bm_box(bm_furn, -279.82, -279.52, 392.42, 392.88, z0 + 0.91, z0 + 0.93, MF_BRASS)
    framed_art(bm_furn, (-278.95, Y_S0 + EXT_T + 0.02, z0 + 1.25), (-280.95, Y_S0 + EXT_T + 0.02, z0 + 1.25),
               (-280.95, Y_S0 + EXT_T + 0.02, z0 + 2.45), (-278.95, Y_S0 + EXT_T + 0.02, z0 + 2.45), (0, +1), MF_BRASS, MF_ART_H, uv_f)
    for cx_c, cy_c in [(-280.00, 385.10), (-280.00, 389.00), (-276.80, 395.30)]:
        add_chandelier(bm_furn, cx_c, cy_c, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (E) COMMERCIAL CHAPTER KITCHEN & SCULLERY (X=xw..-280.2, Y=391.7..399.0) ---
    # White subway-tile backsplash behind East commercial range & dishwashing wall
    bm_box(bm_arch, -280.21, -280.17, 395.65, 399.06, z0, z0 + 2.15, MA_SUBWAY)
    bm_box(bm_arch, -280.21, -280.17, 391.70, 394.45, z0, z0 + 1.65, MA_SUBWAY)
    # Stainless Prep Island w/ brushed steel stockpot & mixing bowls!
    add_table(bm_furn, -282.80, 395.40, z0, 1.35, 2.70, 0.90, MF_STEEL, MF_STEEL)
    bm_box(bm_furn, -283.35, -282.25, 394.20, 396.60, z0 + 0.22, z0 + 0.26, MF_STEEL)
    bm_cyl(bm_furn, -282.75, 395.95, z0 + 0.90, z0 + 1.16, 0.16, 0.16, 14, MF_CHROME)
    bm_cyl(bm_furn, -282.85, 394.85, z0 + 0.90, z0 + 1.02, 0.12, 0.18, 12, MF_CHROME)
    # 6-Burner Commercial Gas Range w/ Oven Handles, Red Control Knobs & Overhead Exhaust Hood (X = -280.22)
    bm_box(bm_furn, -281.05, -280.22, 396.00, 398.10, z0, z0 + 0.92, MF_STEEL)
    for ky in (396.25, 396.60, 396.95, 397.30, 397.65, 397.95):
        bm_cyl(bm_furn, -281.07, ky, z0 + 0.80, z0 + 0.84, 0.025, 0.025, 8, MF_GARN)
    bm_box(bm_furn, -281.08, -281.04, 396.18, 396.98, z0 + 0.62, z0 + 0.65, MF_CHROME)
    bm_box(bm_furn, -281.08, -281.04, 397.12, 397.92, z0 + 0.62, z0 + 0.65, MF_CHROME)
    for by in (396.35, 397.05, 397.75):
        for bx in (-280.82, -280.44):
            bm_cyl(bm_furn, bx, by, z0 + 0.92, z0 + 0.95, 0.11, 0.11, 10, MF_IRON)
    bm_box(bm_furn, -281.20, -280.18, 395.90, 398.20, z0 + 2.05, z0 + 2.65, MF_STEEL)  # Exhaust hood
    # Double-Door Commercial Refrigerators against North Kitchen Wall (Y = 399.04, strictly clear of doorway X=-283.2..-282.1!)
    bm_box(bm_furn, -285.35, -283.55, 398.15, 399.04, z0, z0 + 2.12, MF_STEEL)
    bm_box(bm_furn, -284.50, -284.42, 398.12, 398.15, z0 + 0.90, z0 + 1.45, MF_CHROME)
    bm_box(bm_furn, -284.38, -284.30, 398.12, 398.15, z0 + 0.90, z0 + 1.45, MF_CHROME)
    # 3-Bay Stainless Dishwashing Sink along South-East Wall (X=-281.0..-280.2, Y=392.0..394.2)
    bm_box(bm_furn, -281.00, -280.20, 392.00, 394.20, z0 + 0.72, z0 + 0.90, MF_STEEL)
    for ly in (392.10, 394.10):
        for lx in (-280.92, -280.28):
            bm_cyl(bm_furn, lx, ly, z0, z0 + 0.72, 0.025, 0.025, 8, MF_STEEL)
    bm_cyl(bm_furn, -280.28, 393.10, z0 + 0.90, z0 + 1.24, 0.02, 0.018, 8, MF_CHROME)
    add_ceiling_drum(bm_furn, -282.80, 395.40, zc, MF_CHROME, MF_GLOW, r=0.24)

    # --- (F) 1F GUEST ADA RESTROOM (X=xw..-280.2, Y=405.5..415.5 — Frosted West Windows + Open ADA Stall!) ---
    # Floor-anchored ADA Toilet Stall at North-West end (Y = 412.2..415.4, door swung wide open toward center!)
    bm_box(bm_arch, xw + 0.02, -283.20, 412.60, 412.66, z0 + 0.24, z0 + 2.02, MA_STALL)
    bm_box(bm_arch, -283.24, -283.14, 412.60, 412.74, z0, z0 + 2.12, MA_STALL)
    bm_box(bm_arch, -283.24, -283.14, 414.90, 415.52, z0, z0 + 2.12, MA_STALL)
    bm_box(bm_arch, -283.25, -283.13, 412.60, 415.52, z0 + 2.08, z0 + 2.15, MA_STALL)
    # Swung-open stall door revealing porcelain toilet + Sloan flushometer + grab bar cleanly!
    bm_box(bm_arch, -284.15, -283.22, 414.84, 414.90, z0 + 0.24, z0 + 2.02, MA_STALL)
    add_toilet_fixture(bm_furn, -284.72, 413.85, z0, "E", MF_PORC, MF_CHROME)
    # 2-Basin Articulated Marble Vanity along East Wall (X = -280.95..-280.22, Y = 408.2..412.4) + Glowing Sconces!
    add_hollow_sink_vanity(bm_furn, -280.95, -280.22, 408.20, 412.40, z0, [409.40, 411.20], "W",
                           MF_WHITE, MF_MARBLE, MF_PORC, MF_CHROME, MF_MIRROR)
    for sy in (408.60, 410.30, 412.00):
        bm_cyl(bm_furn, -280.28, sy, z0 + 1.72, z0 + 1.92, 0.055, 0.042, 10, MF_GLOW)
    add_ceiling_drum(bm_furn, -282.80, 409.20, zc, MF_CHROME, MF_GLOW, r=0.22)
    add_ceiling_drum(bm_furn, -282.80, 413.20, zc, MF_CHROME, MF_GLOW, r=0.22)

    # 6. Invisible Native Cycles AREA Lights for Rich 1F Illumination!
    for nm, loc, sx, sy, en in [
        ("L_F1_Foyer", (-276.6, Y_CTR, zc - 0.12), 2.2, 2.4, 280),
        ("L_F1_Vestibule", (-282.8, 402.4, zc - 0.12), 1.6, 1.8, 160),
        ("L_F1_GreatRoom", (-277.0, 412.25, zc - 0.12), 2.8, 2.8, 320),
        ("L_F1_Library_W", (-281.5, 420.25, zc - 0.12), 2.4, 2.4, 260),
        ("L_F1_Library_E", (-277.8, 420.25, zc - 0.12), 2.4, 2.4, 260),
        ("L_F1_Dining_S", (-280.0, 386.8, zc - 0.12), 3.4, 3.0, 360),
        ("L_F1_Dining_N", (-276.8, 395.3, zc - 0.12), 2.2, 2.8, 280),
        ("L_F1_Kitchen", (-282.8, 395.4, zc - 0.12), 2.2, 2.8, 300),
        ("L_F1_Restroom", (-282.8, 410.8, zc - 0.12), 2.0, 3.2, 280),
    ]:
        add_area_light(nm, loc, sx, sy, en, coll, root)

    finish_mesh(bm_arch, "PKA_Interior_F1_Arch", arch_mats, coll, root)
    finish_mesh(bm_furn, "PKA_Interior_F1_Furn", furn_mats, coll, root)
