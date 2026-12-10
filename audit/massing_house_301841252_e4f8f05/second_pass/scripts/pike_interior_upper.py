"""Level 2 (2F: Z = 3.65..6.45 m — Brother Suites, Billiards/TV Rec Lounge & 3-Stall Bath) +
Level 3 (3F: Z = 6.65..9.40 m — Brother Suites, Academic Study Commons, Executive Boardroom & 3-Stall Bath)
for Rank 108: Pi Kappa Alpha — Beta Phi Chapter (629 N. University St.).
"""
import bmesh
from pike_config import (
    X_WEST, X_OUTER_E, X_MID_E, Y_S0, Y_S1, Y_N1, Y_N0, EXT_T,
    Z_F2, Z_F2_CEIL, Z_F3, Z_F3_CEIL, Z_EAVE,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh, add_area_light,
)
from pike_furniture import (
    add_sofa, add_armchair, add_slatted_chair, add_table, add_billiards_table,
    add_bookshelf, add_bed, add_study_desk, add_wardrobe,
    add_toilet_fixture, add_hollow_sink_vanity, add_chandelier, add_ceiling_drum,
)
from pike_interior_f1 import framed_art


def build_interior_upper(M, coll, root):
    """Build complete Level 2 & Level 3 partitions, corridors, stairs, suites, lounges, baths & lights."""
    bm_arch = bmesh.new()
    bm_furn = bmesh.new()

    arch_mats = [
        M["oak_floor"], M["carpet_garnet"], M["tile_bath"], M["subway_tile"],
        M["plaster_cream"], M["wainscot_wh"], M["ceil_white"], M["mahogany"],
        M["brass"], M["stall_panel"], M["tex_exit"],
    ]
    (MA_OAK, MA_CARP, MA_BTILE, MA_SUBWAY, MA_CREAM, MA_WAINS,
     MA_CEIL, MA_MAHOG, MA_BRASS, MA_STALL, MA_EXIT) = range(11)

    furn_mats = [
        M["leather_cognac"], M["fabric_garnet"], M["fabric_gold"], M["fabric_cream"],
        M["mahogany"], M["walnut"], M["oak_furn"], M["wainscot_wh"], M["linen_white"],
        M["felt_garnet"], M["brass"], M["chrome"], M["stainless"], M["porcelain"],
        M["marble_wh"], M["mirror"], M["warm_glow"], M["emerald_lamp"],
        M["book_red"], M["book_navy"], M["book_green"], M["book_tan"],
        M["tex_rug_garnet"], M["tex_rug_suite"], M["tex_composite"], M["tex_art_campus"],
        M["tex_art_house"], M["tex_tv"], M["tex_whiteboard"], M["tex_laptop"],
    ]
    (MF_LEATH, MF_GARN, MF_GOLD, MF_CREAM, MF_MAHOG, MF_WALNUT, MF_OAK, MF_WHITE, MF_LINEN,
     MF_FELT, MF_BRASS, MF_CHROME, MF_STEEL, MF_PORC, MF_MARBLE, MF_MIRROR, MF_GLOW, MF_EMER,
     MF_BRED, MF_BNAV, MF_BGRN, MF_BTAN, MF_RUG_G, MF_RUG_S, MF_COMP, MF_ART_C, MF_ART_H,
     MF_TV, MF_WB, MF_LAP) = range(30)

    uv_a = bm_arch.loops.layers.uv.verify()
    uv_f = bm_furn.loops.layers.uv.verify()

    xw = X_WEST + EXT_T       # -285.46
    xe_o = X_OUTER_E - EXT_T  # -274.52
    xe_m = X_MID_E - EXT_T    # -273.29
    # Central N-S Double-Loaded Corridor X = [-280.60 .. -278.75] (1.85 m wide, 100% clear of gable windows!)
    cx0, cx1 = -280.60, -278.75
    cxm = 0.5 * (cx0 + cx1)

    def _build_floor_shell_and_suites(z_fl, z_cl, z_next, is_f2):
        # 1. Floor Slabs (split cleanly around Grand Stairwell X=[-280.10..-277.15], Y=[406.90..408.95]!)
        bm_box(bm_arch, xw, xe_o, Y_S0 + EXT_T, Y_S1, z_fl - 0.02, z_fl, MA_OAK)
        bm_box(bm_arch, xw, cx0, Y_S1, 405.40, z_fl - 0.02, z_fl, MA_OAK)
        bm_box(bm_arch, xw, cx0, 405.40, Y_N1, z_fl - 0.02, z_fl, MA_BTILE)  # Multi-stall Brother Restroom!
        bm_box(bm_arch, cx1, xe_m, Y_S1, 406.90, z_fl - 0.02, z_fl, MA_OAK)
        bm_box(bm_arch, -277.15, xe_m, 406.90, 408.95, z_fl - 0.02, z_fl, MA_OAK)
        bm_box(bm_arch, cx1, xe_m, 408.95, Y_N1, z_fl - 0.02, z_fl, MA_OAK)
        bm_box(bm_arch, xw, xe_o, Y_N1, Y_N0 - EXT_T, z_fl - 0.02, z_fl, MA_OAK)
        # Garnet-carpeted central corridor (split cleanly around stairwell opening Y=406.90..408.95!)
        bm_box(bm_arch, cx0, cx1, Y_S1, 406.90, z_fl - 0.015, z_fl + 0.006, MA_CARP)
        bm_box(bm_arch, cx0, -280.10, 406.90, 408.95, z_fl - 0.015, z_fl + 0.006, MA_CARP)
        bm_box(bm_arch, cx0, cx1, 408.95, Y_N1, z_fl - 0.015, z_fl + 0.006, MA_CARP)

        # 2. Ceiling Slab (Z = z_cl .. z_next - 0.025 so upper finished oak floors NEVER z-fight!)
        z_top = (z_next - 0.025) if is_f2 else z_next
        bm_box(bm_arch, xw, xe_o, Y_S0 + EXT_T, Y_S1, z_cl, z_top, MA_CEIL)
        bm_box(bm_arch, xw, xe_o, Y_N1, Y_N0 - EXT_T, z_cl, z_top, MA_CEIL)
        if is_f2:
            bm_box(bm_arch, xw, xe_m, Y_S1, 406.90, z_cl, z_top, MA_CEIL)
            bm_box(bm_arch, xw, -280.10, 406.90, Y_N1, z_cl, z_top, MA_CEIL)
            bm_box(bm_arch, -277.15, xe_m, 406.90, 408.95, z_cl, z_top, MA_CEIL)
            bm_box(bm_arch, -280.10, xe_m, 408.95, Y_N1, z_cl, z_top, MA_CEIL)
        else:
            bm_box(bm_arch, xw, xe_m, Y_S1, Y_N1, z_cl, z_top, MA_CEIL)
        # Cream-plaster inner corner pilasters covering wing step-back brick corners
        bm_box(bm_arch, xe_o - 0.04, xe_o + EXT_T + 0.04, Y_S1 - 0.04, Y_S1 + EXT_T + 0.04, z_fl, z_cl, MA_CREAM)
        bm_box(bm_arch, xe_o - 0.04, xe_o + EXT_T + 0.04, Y_N1 - EXT_T - 0.04, Y_N1 + 0.04, z_fl, z_cl, MA_CREAM)

        # 3. Corridor & Suite Partitions (ALL aligned on safe gridlines 391.61, 399.15, 405.40, 408.95, 415.63!)
        # West Corridor Wall X = cx0 (-280.60): doors to Suite W1 [395.2..396.2], Suite W2 [401.8..402.8], Brother Bath [409.6..410.6]
        bm_wall_with_openings(bm_arch, "y", cx0, -0.07, 0.07, Y_S1, Y_N1, z_fl, z_cl,
                              [(395.20, 396.20, z_fl, z_fl + 2.15), (401.80, 402.80, z_fl, z_fl + 2.15),
                               (409.60, 410.60, z_fl, z_fl + 2.15)], MA_CREAM)
        # East Corridor Wall X = cx1 (-278.75): stops cleanly at stairwell Y=406.90, resumes Y=408.95..Y_N1!
        bm_wall_with_openings(bm_arch, "y", cx1, -0.07, 0.07, Y_S1, 406.90, z_fl, z_cl,
                              [(395.20, 396.20, z_fl, z_fl + 2.15), (401.80, 402.80, z_fl, z_fl + 2.15)], MA_CREAM)
        bm_wall_with_openings(bm_arch, "y", cx1, -0.07, 0.07, 408.95, Y_N1, z_fl, z_cl,
                              [(411.80, 412.80, z_fl, z_fl + 2.15)], MA_CREAM)
        # Suite Cross-Dividers (100% clear of ALL East & West windows!)
        bm_wall_with_openings(bm_arch, "x", 399.15, -0.07, 0.07, xw, cx0 - 0.07, z_fl, z_cl, [], MA_CREAM)
        bm_wall_with_openings(bm_arch, "x", 405.40, -0.07, 0.07, xw, cx0 - 0.07, z_fl, z_cl, [], MA_CREAM)
        bm_wall_with_openings(bm_arch, "x", 399.15, -0.07, 0.07, cx1 + 0.07, xe_m, z_fl, z_cl, [], MA_CREAM)
        bm_wall_with_openings(bm_arch, "x", 408.95, -0.07, 0.07, -277.15, xe_m, z_fl, z_cl, [], MA_CREAM)
        # North & South Wing End Partitions (Y = Y_S1 & Y = Y_N1) w/ wide corridor openings into South & North Commons!
        bm_wall_with_openings(bm_arch, "x", Y_S1, -0.07, 0.07, xw, xe_o, z_fl, z_cl,
                              [(cx0 + 0.05, cx1 - 0.05, z_fl, z_fl + 2.30)], MA_CREAM)
        bm_wall_with_openings(bm_arch, "x", Y_N1, -0.07, 0.07, xw, xe_o, z_fl, z_cl,
                              [(cx0 + 0.05, cx1 - 0.05, z_fl, z_fl + 2.30)], MA_CREAM)

        # Corridor Wainscoting, Chair Rails, Cased Mahogany Doorways, Ceiling EXIT Sign & Framed Composite!
        for xw_c, sgn, segs in [
            (cx0 + 0.075, +1, [(Y_S1, 395.18), (396.22, 401.78), (402.82, 409.58), (410.62, Y_N1)]),
            (cx1 - 0.075, -1, [(Y_S1, 395.18), (396.22, 401.78), (402.82, 406.88), (408.98, 411.78), (412.82, Y_N1)]),
        ]:
            for ya, yb in segs:
                bm_box(bm_arch, xw_c - 0.015, xw_c + 0.015, ya, yb, z_fl, z_fl + 0.96, MA_WAINS)
                bm_box(bm_arch, xw_c - 0.03, xw_c + 0.03, ya, yb, z_fl + 0.94, z_fl + 0.99, MA_WAINS)
        for dx, dy0, dy1 in [(cx0, 395.20, 396.20), (cx0, 401.80, 402.80), (cx0, 409.60, 410.60),
                             (cx1, 395.20, 396.20), (cx1, 401.80, 402.80), (cx1, 411.80, 412.80)]:
            bm_box(bm_arch, dx - 0.09, dx + 0.09, dy0 - 0.07, dy0, z_fl, z_fl + 2.21, MA_MAHOG)
            bm_box(bm_arch, dx - 0.09, dx + 0.09, dy1, dy1 + 0.07, z_fl, z_fl + 2.21, MA_MAHOG)
            bm_box(bm_arch, dx - 0.09, dx + 0.09, dy0 - 0.07, dy1 + 0.07, z_fl + 2.15, z_fl + 2.23, MA_MAHOG)
        # Ceiling-hung Illuminated Green EXIT Sign in Corridor (visible in int_09!)
        bm_box(bm_arch, cxm - 0.25, cxm + 0.25, 400.40, 400.48, z_cl - 0.32, z_cl - 0.08, MA_EXIT)
        bm_cyl(bm_arch, cxm, 400.44, z_cl - 0.08, z_cl, 0.014, 0.014, 8, MA_BRASS)
        bm_uv_quad(bm_arch, (cxm - 0.23, 400.396, z_cl - 0.30), (cxm + 0.23, 400.396, z_cl - 0.30),
                   (cxm + 0.23, 400.396, z_cl - 0.10), (cxm - 0.23, 400.396, z_cl - 0.10), MA_EXIT, uv_a)
        # Framed Chapter Composite in Corridor
        framed_art(bm_furn, (cx0 + 0.09, 397.40, z_fl + 1.15), (cx0 + 0.09, 398.90, z_fl + 1.15),
                   (cx0 + 0.09, 398.90, z_fl + 2.12), (cx0 + 0.09, 397.40, z_fl + 2.12), (+1, 0), MF_MAHOG, MF_COMP, uv_f)
        for cy_d in (393.8, 398.6, 404.2, 412.2):
            add_ceiling_drum(bm_furn, cxm, cy_d, z_cl, MF_BRASS, MF_GLOW, r=0.16)

        # Stairwell Guardrail along South Opening (Y = 406.92) + 2F->3F Grand Staircase (on 2F only!)
        bm_box(bm_arch, -280.10, -277.15, 406.88, 406.96, z_fl + 0.88, z_fl + 0.94, MA_MAHOG)
        for k in range(14):
            bm_cyl(bm_arch, -280.00 + k * 0.21, 406.92, z_fl, z_fl + 0.88, 0.016, 0.016, 8, MA_WAINS)
        if is_f2:
            n_st = 15
            st_dx = 2.85 / n_st
            st_dz = (Z_F3 - Z_F2) / n_st
            for k in range(n_st):
                sx1 = -277.20 - k * st_dx
                sx0 = sx1 - st_dx
                sz1 = z_fl + (k + 1) * st_dz
                bm_box(bm_arch, sx0, sx1, 407.02, 408.88, max(z_fl, sz1 - st_dz), sz1 - 0.04, MA_WAINS)
                bm_box(bm_arch, sx0 - 0.02, sx1 + 0.02, 407.00, 408.88, sz1 - 0.04, sz1, MA_MAHOG)
                bm_cyl(bm_arch, 0.5 * (sx0 + sx1), 407.06, sz1, sz1 + 0.86, 0.017, 0.017, 8, MA_WAINS)

        # 4. Furnish ALL 5 Spine Brother Suites on This Level (W1, W2, E1, E2, E3 — ZERO empty rooms, 0 blocked windows!)
        def _furnish_suite(x0, x1, y0, y1, side, quilt_mi, art_mi):
            cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            bm_uv_quad(bm_furn, (cx - 1.30, cy - 1.40, z_fl + 0.008), (cx + 1.30, cy - 1.40, z_fl + 0.008),
                       (cx + 1.30, cy + 1.40, z_fl + 0.008), (cx - 1.30, cy + 1.40, z_fl + 0.008), MF_RUG_S, uv_f)
            # Twin oak beds tucked neatly along South & North interior partitions (cleanly clear of exterior windows!)
            if side == "E":
                add_bed(bm_furn, x0 + 1.30, y0 + 0.65, z_fl, "E", MF_OAK, MF_LINEN, quilt_mi, MF_LINEN)
                add_bed(bm_furn, x0 + 1.30, y1 - 0.65, z_fl, "E", MF_OAK, MF_LINEN, MF_GOLD if quilt_mi == MF_GARN else MF_GARN, MF_LINEN)
                add_study_desk(bm_furn, x1 - 1.05, cy, z_fl, "W", MF_OAK, MF_STEEL, MF_LAP, MF_GARN, uv_f)
                add_wardrobe(bm_furn, x0 + 0.42, y0 + 1.85, z_fl, "E", MF_OAK, MF_BRASS)
            else:
                add_bed(bm_furn, x1 - 1.30, y0 + 0.65, z_fl, "W", MF_OAK, MF_LINEN, quilt_mi, MF_LINEN)
                add_bed(bm_furn, x1 - 1.30, y1 - 0.65, z_fl, "W", MF_OAK, MF_LINEN, MF_GOLD if quilt_mi == MF_GARN else MF_GARN, MF_LINEN)
                add_study_desk(bm_furn, x0 + 1.05, cy, z_fl, "E", MF_OAK, MF_STEEL, MF_LAP, MF_GARN, uv_f)
                add_wardrobe(bm_furn, x1 - 0.42, y0 + 1.85, z_fl, "W", MF_OAK, MF_BRASS)
            # Mount framed art cleanly on solid North interior suite wall (facing -Y -> x_lo to x_hi, ZERO doorway overlap!)
            framed_art(bm_furn, (cx - 0.60, y1 - 0.04, z_fl + 1.25), (cx + 0.60, y1 - 0.04, z_fl + 1.25),
                       (cx + 0.60, y1 - 0.04, z_fl + 2.02), (cx - 0.60, y1 - 0.04, z_fl + 2.02), (0, -1), MF_MAHOG, art_mi, uv_f)
            add_ceiling_drum(bm_furn, cx, cy, z_cl, MF_BRASS, MF_GLOW, r=0.20)

        _furnish_suite(xw + 0.08, cx0 - 0.08, Y_S1 + 0.08, 399.07, "W", MF_GARN, MF_ART_C)
        _furnish_suite(xw + 0.08, cx0 - 0.08, 399.23, 405.32, "W", MF_GOLD, MF_ART_H)
        _furnish_suite(cx1 + 0.08, xe_m - 0.08, Y_S1 + 0.08, 399.07, "E", MF_GARN, MF_ART_H)
        _furnish_suite(cx1 + 0.08, xe_m - 0.08, 399.23, 406.82, "E", MF_GOLD, MF_ART_C)
        _furnish_suite(cx1 + 0.08, xe_m - 0.08, 409.03, Y_N1 - 0.08, "E", MF_GARN, MF_ART_H)

        # 5. Multi-Stall Tiled Brother Restroom (X=xw..cx0, Y=405.48..415.55 — Frosted West Windows!)
        bm_box(bm_arch, cx0 - 0.11, cx0 - 0.07, 405.48, 409.55, z_fl, z_fl + 1.45, MA_SUBWAY)
        bm_box(bm_arch, cx0 - 0.11, cx0 - 0.07, 410.65, Y_N1 - 0.08, z_fl, z_fl + 1.45, MA_SUBWAY)
        for k, sy in enumerate([411.4, 412.8, 414.2]):
            bm_box(bm_arch, xw + 0.02, -283.30, sy - 0.68, sy - 0.62, z_fl + 0.24, z_fl + 1.98, MA_STALL)
            bm_box(bm_arch, -283.34, -283.24, sy - 0.68, sy - 0.56, z_fl, z_fl + 2.08, MA_STALL)
            if k != 1:
                bm_box(bm_arch, -283.32, -283.26, sy - 0.54, sy + 0.56, z_fl + 0.24, z_fl + 1.98, MA_STALL)
            else:
                bm_box(bm_arch, -284.10, -283.30, sy + 0.52, sy + 0.58, z_fl + 0.24, z_fl + 1.98, MA_STALL)
            add_toilet_fixture(bm_furn, -284.78, sy, z_fl, "E", MF_PORC, MF_CHROME)
        bm_box(bm_arch, -283.35, -283.23, 410.72, 415.48, z_fl + 2.04, z_fl + 2.11, MA_STALL)
        add_hollow_sink_vanity(bm_furn, cx0 - 0.78, cx0 - 0.12, 405.80, 409.30, z_fl, [406.50, 407.55, 408.60], "W",
                               MF_WHITE, MF_MARBLE, MF_PORC, MF_CHROME, MF_MIRROR)
        add_ceiling_drum(bm_furn, -283.0, 407.8, z_cl, MF_CHROME, MF_GLOW, r=0.20)
        add_ceiling_drum(bm_furn, -283.0, 412.6, z_cl, MF_CHROME, MF_GLOW, r=0.20)

    # Build Level 2 & Level 3 structural cores + spine suites + brother restrooms!
    _build_floor_shell_and_suites(Z_F2, Z_F2_CEIL, Z_F3, is_f2=True)
    _build_floor_shell_and_suites(Z_F3, Z_F3_CEIL, Z_EAVE, is_f2=False)

    # =========================================================================
    # LEVEL 2 WING SPECIALTY ROOMS (Z = Z_F2 = 3.65 m)
    # =========================================================================
    # (A) 2F NORTH BROTHERHOOD REC, BILLIARDS & SMART-TV LOUNGE (Y = 415.7..424.5)
    bm_uv_quad(bm_furn, (-284.20, 416.80, Z_F2 + 0.008), (-279.60, 416.80, Z_F2 + 0.008),
               (-279.60, 423.40, Z_F2 + 0.008), (-284.20, 423.40, Z_F2 + 0.008), MF_RUG_G, uv_f)
    # L-Shaped Cognac-Leather & Garnet Sectional facing 65" Smart TV on South Lounge Wall (Y = 415.72, X=-283.4..-281.4)!
    add_sofa(bm_furn, -282.40, 419.60, Z_F2, 2.50, "S", MF_LEATH, MF_GOLD, MF_MAHOG)
    add_sofa(bm_furn, -284.00, 417.80, Z_F2, 2.00, "E", MF_GARN, MF_CREAM, MF_MAHOG)
    add_table(bm_furn, -282.40, 417.90, Z_F2, 1.30, 0.78, 0.44, MF_MAHOG, MF_MAHOG)
    framed_art(bm_furn, (-281.45, Y_N1 + 0.08, Z_F2 + 1.05), (-283.35, Y_N1 + 0.08, Z_F2 + 1.05),
               (-283.35, Y_N1 + 0.08, Z_F2 + 2.12), (-281.45, Y_N1 + 0.08, Z_F2 + 2.12), (0, +1), MF_MAHOG, MF_TV, uv_f)
    # Custom Garnet-Felt Fraternity Billiards / Pool Table on East side of Rec Lounge!
    add_billiards_table(bm_furn, -277.30, 420.30, Z_F2, MF_MAHOG, MF_FELT, MF_BRASS, MF_LINEN)
    # Overhead 3-shade Emerald & Brass Billiard Lamp
    bm_box(bm_furn, -278.20, -276.40, 420.26, 420.34, Z_F2_CEIL - 0.72, Z_F2_CEIL - 0.68, MF_BRASS)
    for bx in (-278.00, -277.30, -276.60):
        bm_cyl(bm_furn, bx, 420.30, Z_F2_CEIL - 0.90, Z_F2_CEIL - 0.72, 0.16, 0.07, 12, MF_EMER)
    add_ceiling_drum(bm_furn, -282.40, 419.40, Z_F2_CEIL, MF_BRASS, MF_GLOW, r=0.22)

    # (B) 2F SOUTH 4-MAN SENIOR CORNER SUITE (Y = 382.7..391.5)
    bm_uv_quad(bm_furn, (-283.20, 384.60, Z_F2 + 0.008), (-276.60, 384.60, Z_F2 + 0.008),
               (-276.60, 389.60, Z_F2 + 0.008), (-283.20, 389.60, Z_F2 + 0.008), MF_RUG_S, uv_f)
    for bx, by, fc in [(-284.2, 387.2, "E"), (-284.2, 390.4, "E"), (-275.8, 387.2, "W"), (-275.8, 390.4, "W")]:
        add_bed(bm_furn, bx, by, Z_F2, fc, MF_OAK, MF_LINEN, MF_GARN, MF_LINEN)
    add_study_desk(bm_furn, -280.60, 383.60, Z_F2, "N", MF_OAK, MF_STEEL, MF_LAP, MF_GARN, uv_f)
    add_study_desk(bm_furn, -278.80, 383.60, Z_F2, "N", MF_OAK, MF_STEEL, MF_LAP, MF_GARN, uv_f)
    add_sofa(bm_furn, -279.80, 387.20, Z_F2, 2.10, "S", MF_LEATH, MF_GOLD, MF_OAK)
    add_ceiling_drum(bm_furn, -280.0, 387.2, Z_F2_CEIL, MF_BRASS, MF_GLOW, r=0.22)

    # =========================================================================
    # LEVEL 3 WING SPECIALTY ROOMS (Z = Z_F3 = 6.65 m)
    # =========================================================================
    # (C) 3F NORTH EXECUTIVE COUNCIL / CHAPTER BOARDROOM (Y = 415.7..424.5)
    bm_uv_quad(bm_furn, (-283.40, 417.50, Z_F3 + 0.008), (-276.20, 417.50, Z_F3 + 0.008),
               (-276.20, 423.10, Z_F3 + 0.008), (-283.40, 423.10, Z_F3 + 0.008), MF_RUG_G, uv_f)
    add_table(bm_furn, -279.80, 420.30, Z_F3, 4.40, 1.45, 0.76, MF_MAHOG, MF_MAHOG)
    for dx in (-1.55, -0.52, 0.52, 1.55):
        add_slatted_chair(bm_furn, -279.80 + dx, 420.30 - 0.92, Z_F3, "N", MF_MAHOG, MF_LEATH)
        add_slatted_chair(bm_furn, -279.80 + dx, 420.30 + 0.92, Z_F3, "S", MF_MAHOG, MF_LEATH)
    add_slatted_chair(bm_furn, -282.35, 420.30, Z_F3, "E", MF_MAHOG, MF_LEATH)
    add_slatted_chair(bm_furn, -277.25, 420.30, Z_F3, "W", MF_MAHOG, MF_LEATH)
    framed_art(bm_furn, (-281.30, Y_N1 + 0.08, Z_F3 + 1.15), (-283.10, Y_N1 + 0.08, Z_F3 + 1.15),
               (-283.10, Y_N1 + 0.08, Z_F3 + 2.25), (-281.30, Y_N1 + 0.08, Z_F3 + 2.25), (0, +1), MF_BRASS, MF_COMP, uv_f)
    add_chandelier(bm_furn, -279.80, 420.30, Z_F3_CEIL, MF_BRASS, MF_GLOW, arms=6)

    # (D) 3F SOUTH ACADEMIC STUDY & ENGINEERING TUTORING COMMONS (Y = 382.7..391.5)
    book_mis = [MF_BRED, MF_BNAV, MF_BGRN, MF_BTAN, MF_GARN]
    add_bookshelf(bm_furn, -283.10, Y_S1 - 0.28, Z_F3, 2.80, "S", MF_OAK, book_mis)
    # Wall-mounted Dry-Erase Engineering Whiteboard on North Partition Wall (Y = Y_S1 - 0.08, facing -Y -> x_lo to x_hi!)
    framed_art(bm_furn, (-278.00, Y_S1 - 0.08, Z_F3 + 1.05), (-275.40, Y_S1 - 0.08, Z_F3 + 1.05),
               (-275.40, Y_S1 - 0.08, Z_F3 + 2.25), (-278.00, Y_S1 - 0.08, Z_F3 + 2.25), (0, -1), MF_CHROME, MF_WB, uv_f)
    for tx in (-282.00, -277.60):
        add_table(bm_furn, tx, 387.10, Z_F3, 2.20, 1.15, 0.75, MF_OAK, MF_OAK)
        for dx in (-0.60, 0.60):
            add_slatted_chair(bm_furn, tx + dx, 387.10 - 0.76, Z_F3, "N", MF_OAK, MF_GARN)
            add_slatted_chair(bm_furn, tx + dx, 387.10 + 0.76, Z_F3, "S", MF_OAK, MF_GARN)
    add_ceiling_drum(bm_furn, -282.0, 387.1, Z_F3_CEIL, MF_BRASS, MF_GLOW, r=0.22)
    add_ceiling_drum(bm_furn, -277.6, 387.1, Z_F3_CEIL, MF_BRASS, MF_GLOW, r=0.22)

    # 6. Invisible Native Cycles AREA Lights across Level 2 & Level 3!
    for fl_tag, zc in [("F2", Z_F2_CEIL - 0.12), ("F3", Z_F3_CEIL - 0.12)]:
        for nm, loc, sx, sy, en in [
            (f"L_{fl_tag}_Corr_S", (cxm, 396.0, zc), 1.3, 3.0, 180),
            (f"L_{fl_tag}_Corr_N", (cxm, 405.5, zc), 1.3, 3.0, 180),
            (f"L_{fl_tag}_North_W", (-282.2, 420.2, zc), 2.4, 2.8, 280),
            (f"L_{fl_tag}_North_E", (-277.4, 420.2, zc), 2.4, 2.8, 280),
            (f"L_{fl_tag}_South", (-279.8, 387.1, zc), 3.2, 2.8, 300),
            (f"L_{fl_tag}_SuiteE", (-276.0, 395.5, zc), 2.0, 2.4, 220),
            (f"L_{fl_tag}_SuiteW", (-283.0, 395.5, zc), 2.0, 2.4, 220),
            (f"L_{fl_tag}_Bath", (-283.0, 410.4, zc), 1.8, 3.0, 240),
        ]:
            add_area_light(nm, loc, sx, sy, en, coll, root)

    finish_mesh(bm_arch, "PKA_Interior_Upper_Arch", arch_mats, coll, root)
    finish_mesh(bm_furn, "PKA_Interior_Upper_Furn", furn_mats, coll, root)
