"""Level 2 (2F) Residential Suites, Study Lounge & Sister Restroom + Level 3 (3F) Mansard Attic Dormer Dorms
for Rank 92: Kappa Kappa Gamma (Z_F2 = 4.10..7.10 m, Z_F3 = 7.35..10.55 m).
"""
import bmesh
from kkg_config import (
    NW_X0, NW_X1, NW_Y0, NW_Y1, CS_X0, CS_X1, CS_Y0, CS_Y1, SW_X0, SW_X1, SW_Y0, SW_Y1,
    EXT_T, Z_F2, Z_F2_CEIL, Z_F3, Z_F3_CEIL, MANSARD_SETBACK,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh, add_area_light,
)
from kkg_furniture import (
    add_sofa, add_armchair, add_dining_chair, add_table, add_bed, add_study_desk,
    add_bookshelf, add_toilet_fixture, add_hollow_sink_vanity, add_ceiling_drum, add_dresser, add_nightstand,
)
from kkg_interior_f1 import _framed_art


def build_interior_upper(M, coll, root):
    """Build complete Level 2 (suites, corridor, lounge, restroom) & Level 3 (mansard dormer dorms & archive)."""
    bm_arch = bmesh.new()
    bm_furn = bmesh.new()

    arch_mats = [
        M["oak_floor"], M["carpet_hall"], M["tile_bath"], M["plaster_cream"],
        M["plaster_blue"], M["wainscot_wh"], M["ceil_white"], M["mahogany"],
        M["brass"], M["stall_panel"], M["tex_exit"], M["warm_glow"],
    ]
    (MA_OAK, MA_CARP, MA_BTILE, MA_CREAM, MA_PBLUE, MA_WAINS, MA_CEIL,
     MA_MAHOG, MA_BRASS, MA_STALL, MA_EXIT, MA_GLOW) = range(12)

    furn_mats = [
        M["sofa_cream"], M["sofa_blue"], M["fabric_gold"], M["mahogany"], M["walnut"],
        M["oak_floor"], M["wainscot_wh"], M["linen_white"], M["kappa_blue"], M["kappa_light"],
        M["brass"], M["chrome"], M["stainless"], M["porcelain"], M["marble_wh"],
        M["mirror"], M["warm_glow"], M["book_red"], M["book_green"], M["book_navy"],
        M["book_tan"], M["tex_rug_suite"], M["tex_rug_parlor"], M["tex_tv"], M["tex_laptop"],
        M["tex_composite"], M["tex_art_flora"], M["tex_art_sketch"], M["tex_art_lib"],
    ]
    (MF_SCREAM, MF_SBLUE, MF_GOLD, MF_MAHOG, MF_WALNUT, MF_OAK, MF_WHITE, MF_LINEN,
     MF_KBLUE, MF_KLT, MF_BRASS, MF_CHROME, MF_STEEL, MF_PORC, MF_MARBLE, MF_MIRROR,
     MF_GLOW, MF_BRED, MF_BGRN, MF_BNAV, MF_BTAN, MF_RUG_S, MF_RUG_P, MF_TV, MF_LAP,
     MF_COMP, MF_ART_F, MF_ART_SK, MF_ART_L) = range(29)
    uv_a = bm_arch.loops.layers.uv.verify()
    uv_f = bm_furn.loops.layers.uv.verify()

    # =========================================================================
    # LEVEL 2 (2F: Z = 4.10..7.10 m)
    # =========================================================================
    z2, z2c = Z_F2, Z_F2_CEIL
    # Finished 2F floor pads SPLIT CLEANLY AROUND GRAND STAIRWELL SHAFT X=[-396.45, -393.55], Y=[69.90, 71.85]!
    bm_box(bm_arch, NW_X0 + EXT_T, NW_X1 - EXT_T, NW_Y0 + EXT_T, NW_Y1 - EXT_T, z2 - 0.02, z2, MA_OAK)
    bm_box(bm_arch, SW_X0 + EXT_T, SW_X1 - EXT_T, SW_Y0 + EXT_T, SW_Y1 - EXT_T, z2 - 0.02, z2, MA_OAK)
    bm_box(bm_arch, -395.70, CS_X1 - EXT_T, SW_Y1 - EXT_T, 69.90, z2 - 0.02, z2, MA_OAK)
    bm_box(bm_arch, -393.55, CS_X1 - EXT_T, 69.90, NW_Y0 + EXT_T, z2 - 0.02, z2, MA_OAK)
    bm_box(bm_arch, -397.70, -395.70, SW_Y1 - EXT_T, 69.90, z2 - 0.015, z2 + 0.005, MA_CARP)
    bm_box(bm_arch, -397.70, -396.45, 69.90, NW_Y0 + EXT_T, z2 - 0.015, z2 + 0.005, MA_CARP)
    bm_box(bm_arch, CS_X0 + EXT_T, -397.70, 58.00, 68.50, z2 - 0.02, z2, MA_BTILE)
    bm_box(bm_arch, CS_X0 + EXT_T, -397.70, SW_Y1 - EXT_T, 58.00, z2 - 0.02, z2, MA_OAK)
    bm_box(bm_arch, CS_X0 + EXT_T, -397.70, 68.50, NW_Y0 + EXT_T, z2 - 0.02, z2, MA_OAK)

    # 2F Ceiling / 3F Subfloor Slab (Z = 7.10..7.35 m), punched cleanly for 2F->3F stairwell!
    bm_box(bm_arch, SW_X0 + EXT_T, SW_X1 - EXT_T, SW_Y0 + EXT_T, SW_Y1, z2c, Z_F3, MA_CEIL)
    bm_box(bm_arch, NW_X0 + EXT_T, NW_X1 - EXT_T, NW_Y0, NW_Y1 - EXT_T, z2c, Z_F3, MA_CEIL)
    bm_box(bm_arch, CS_X0 + EXT_T, CS_X1 - EXT_T, SW_Y1 - EXT_T, 69.90, z2c, Z_F3, MA_CEIL)
    bm_box(bm_arch, CS_X0 + EXT_T, -396.45, 69.90, NW_Y0 + 0.10, z2c, Z_F3, MA_CEIL)
    bm_box(bm_arch, -393.55, CS_X1 - EXT_T, 69.90, NW_Y0 + 0.10, z2c, Z_F3, MA_CEIL)

    # 2F Corridor & Suite Partitions (ALL rooms connected via cased doorways -> ZERO walled-off rooms!)
    # West corridor wall at X = -397.70 (doors to 2F Study/Linen Alcove [55.8..56.8], Sister Restroom [62.6..63.65], 2F Laundry [69.4..70.4]!)
    bm_wall_with_openings(bm_arch, "y", -397.70, -0.07, 0.07, SW_Y1 - EXT_T, NW_Y0, z2, z2c,
                          [(55.80, 56.80, z2, z2 + 2.20), (62.60, 63.65, z2, z2 + 2.20), (69.40, 70.40, z2, z2 + 2.20)], MA_CREAM)
    bm_wall_with_openings(bm_arch, "y", -395.70, -0.07, 0.07, SW_Y1 - EXT_T, 68.20, z2, z2c,
                          [(57.80, 58.80, z2, z2 + 2.20), (64.40, 65.40, z2, z2 + 2.20)], MA_CREAM)
    # East-side Central Suites divider (Y = 61.50)
    bm_wall_with_openings(bm_arch, "x", 61.50, -0.07, 0.07, -395.63, CS_X1 - EXT_T, z2, z2c, [], MA_CREAM)
    # West-side Sister Restroom North/South walls (Y = 58.00, Y = 68.50)
    bm_wall_with_openings(bm_arch, "x", 58.00, -0.07, 0.07, CS_X0 + EXT_T, -397.77, z2, z2c, [], MA_CREAM)
    bm_wall_with_openings(bm_arch, "x", 68.50, -0.07, 0.07, CS_X0 + EXT_T, -397.77, z2, z2c, [], MA_CREAM)
    # North Wing 2F Corridor & 3 Suites (Y=74.95 cleanly clear of West 2F window at Y=73.80!)
    bm_wall_with_openings(bm_arch, "x", 74.95, -0.07, 0.07, NW_X0 + EXT_T, NW_X1 - EXT_T, z2, z2c,
                          [(-399.5, -398.5, z2, z2 + 2.20), (-391.5, -390.5, z2, z2 + 2.20), (-384.5, -383.5, z2, z2 + 2.20)], MA_CREAM)
    bm_wall_with_openings(bm_arch, "y", -394.50, -0.07, 0.07, 75.02, NW_Y1 - EXT_T, z2, z2c, [], MA_CREAM)
    bm_wall_with_openings(bm_arch, "y", -387.50, -0.07, 0.07, 75.02, NW_Y1 - EXT_T, z2, z2c, [], MA_CREAM)
    # South Wing 2F Partition at Y = 54.65: WIDE OPEN corridor landing into BOTH SW Suite S1 AND East 2F Recruitment Lounge!
    bm_wall_with_openings(bm_arch, "x", 54.65, -0.07, 0.07, SW_X0 + EXT_T, CS_X1 - EXT_T, z2, z2c,
                          [(-397.55, -395.85, z2, z2 + 2.40), (-393.30, -391.60, z2, z2 + 2.40)], MA_CREAM)
    bm_wall_with_openings(bm_arch, "y", -394.00, -0.07, 0.07, SW_Y0 + EXT_T, 54.58, z2, z2c,
                          [(52.10, 53.70, z2, z2 + 2.40)], MA_CREAM)
    # Furnish 2F West Study/Linen Alcove (Y=55.0..57.9) & 2F Laundry Room (Y=68.6..71.8) so ZERO rooms on plan_02 are empty!
    add_study_desk(bm_furn, -400.20, 56.40, z2, "E", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)
    for ly in (69.30, 70.35):
        bm_box(bm_furn, -402.05, -401.30, ly - 0.36, ly + 0.36, z2, z2 + 0.92, MF_WHITE)
        bm_cyl(bm_furn, -401.28, ly, z2 + 0.48, z2 + 0.50, 0.22, 0.22, 12, MF_CHROME)
    bm_box(bm_furn, -400.20, -399.10, 70.80, 71.75, z2, z2 + 0.88, MF_WHITE)  # Folding table

    # 2F Corridor Wainscoting, Chair Rails, Baseboards & Cased Mahogany Doorway Trim!
    bm_box(bm_arch, -397.62, -397.59, SW_Y1, 55.78, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -397.62, -397.59, 56.82, 62.58, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -397.62, -397.59, 63.67, 69.38, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -397.62, -397.56, 56.82, 62.58, z2 + 1.03, z2 + 1.08, MA_WAINS)
    bm_box(bm_arch, -395.81, -395.78, SW_Y1, 57.78, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -395.81, -395.78, 58.82, 64.38, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -395.81, -395.78, 65.42, 68.18, z2, z2 + 1.05, MA_WAINS)
    bm_box(bm_arch, -395.84, -395.78, 58.82, 64.38, z2 + 1.03, z2 + 1.08, MA_WAINS)
    # Ceiling-mounted illuminated green EXIT sign hanging in 2F Chapter Corridor (visible in int_09!)
    bm_box(bm_arch, -396.95, -396.45, 62.40, 62.48, z2c - 0.34, z2c - 0.08, MA_EXIT)
    bm_cyl(bm_arch, -396.70, 62.44, z2c - 0.08, z2c, 0.015, 0.015, 8, MA_BRASS)
    bm_uv_quad(bm_arch, (-396.93, 62.398, z2c - 0.32), (-396.47, 62.398, z2c - 0.32),
               (-396.47, 62.398, z2c - 0.10), (-396.93, 62.398, z2c - 0.10), MA_EXIT, uv_a)
    # Cased mahogany doorway frames along 2F corridor
    for dx, dy0, dy1 in [(-397.70, 55.80, 56.80), (-397.70, 62.60, 63.65), (-397.70, 69.40, 70.40),
                         (-395.70, 57.80, 58.80), (-395.70, 64.40, 65.40)]:
        bm_box(bm_arch, dx - 0.09, dx + 0.09, dy0 - 0.07, dy0, z2, z2 + 2.26, MA_MAHOG)
        bm_box(bm_arch, dx - 0.09, dx + 0.09, dy1, dy1 + 0.07, z2, z2 + 2.26, MA_MAHOG)
        bm_box(bm_arch, dx - 0.09, dx + 0.09, dy0 - 0.07, dy1 + 0.07, z2 + 2.20, z2 + 2.28, MA_MAHOG)
    # Inner corner plaster covers on 2F (ZERO raw Rostone visible indoors!)
    bm_box(bm_arch, CS_X1 - EXT_T - 0.06, CS_X1 + 0.02, SW_Y1 - EXT_T - 0.06, SW_Y1 + 0.02, z2, z2c, MA_CREAM)
    bm_box(bm_arch, CS_X1 - EXT_T - 0.06, CS_X1 + 0.02, NW_Y0 - 0.02, NW_Y0 + EXT_T + 0.06, z2, z2c, MA_CREAM)

    # 2F -> 3F Hardwood Staircase flush to North stairwell wall (Y=70.05..71.88) w/ smooth sloped handrail!
    n_st = 15
    st_dx = 2.65 / n_st
    st_dz = (Z_F3 - Z_F2) / n_st
    st_y0, st_y1 = 70.05, 71.88
    for k in range(n_st):
        sx1 = -393.65 - k * st_dx
        sx0 = sx1 - st_dx
        sz1 = z2 + (k + 1) * st_dz
        bm_box(bm_arch, sx0, sx1, st_y0, st_y1, max(z2, sz1 - st_dz), sz1 - 0.04, MA_WAINS)
        bm_box(bm_arch, sx0 - 0.02, sx1 + 0.02, st_y0 - 0.02, st_y1, sz1 - 0.04, sz1, MA_MAHOG)
        bm_cyl(bm_arch, 0.5 * (sx0 + sx1), st_y0 + 0.04, sz1, sz1 + 0.88, 0.017, 0.017, 8, MA_WAINS)
    # Smooth sloped handrail for 2F->3F stair
    pts_hr = [(-393.65, st_y0 - 0.01, z2 + 0.96), (-396.32, st_y0 - 0.01, Z_F3 + 0.88), (-396.32, st_y0 + 0.09, Z_F3 + 0.88), (-393.65, st_y0 + 0.09, z2 + 0.96),
              (-393.65, st_y0 - 0.01, z2 + 1.02), (-396.32, st_y0 - 0.01, Z_F3 + 0.94), (-396.32, st_y0 + 0.09, Z_F3 + 0.94), (-393.65, st_y0 + 0.09, z2 + 1.02)]
    vs_h = [bm_arch.verts.new(p) for p in pts_hr]
    for ids in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm_arch.faces.new([vs_h[i] for i in ids]).material_index = MA_MAHOG
    # Guardrail around 2F stairwell opening
    bm_box(bm_arch, -396.45, -393.55, 69.88, 69.96, z2 + 0.92, z2 + 0.98, MA_MAHOG)
    for k in range(14):
        bm_cyl(bm_arch, -396.35 + k * 0.21, 69.92, z2, z2 + 0.92, 0.016, 0.016, 8, MA_WAINS)

    # --- FURNISH ALL 6 2F SORORITY SUITES! ---
    def furnish_twin_suite(x0, x1, y0, y1, art_mi, quilt_mi):
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        bm_uv_quad(bm_furn, (cx - 1.35, cy - 1.35, z2 + 0.008), (cx + 1.35, cy - 1.35, z2 + 0.008),
                   (cx + 1.35, cy + 1.35, z2 + 0.008), (cx - 1.35, cy + 1.35, z2 + 0.008), MF_RUG_S, uv_f)
        add_bed(bm_furn, x0 + 0.85, y1 - 1.20, z2, "S", MF_WHITE, MF_LINEN, quilt_mi, MF_LINEN)
        add_bed(bm_furn, x1 - 0.85, y1 - 1.20, z2, "S", MF_WHITE, MF_LINEN, quilt_mi, MF_LINEN)
        # Bedside nightstand w/ glowing brass table lamp + visible study desk along East wall (showcased in int_10!)
        add_nightstand(bm_furn, x0 + 1.78, y1 - 0.34, z2, "S", MF_WHITE, MF_BRASS, MF_GLOW)
        add_study_desk(bm_furn, x1 - 0.52, cy - 0.35, z2, "W", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)
        add_study_desk(bm_furn, x0 + 1.00, y0 + 0.65, z2, "N", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)
        add_dresser(bm_furn, cx, y1 - 0.29, z2, 0.94, 0.46, 0.86, "S", MF_WHITE, MF_BRASS)
        _framed_art(bm_furn, (cx + 0.55, y1 - 0.06, z2 + 1.18), (cx - 0.55, y1 - 0.06, z2 + 1.18),
                    (cx - 0.55, y1 - 0.06, z2 + 2.02), (cx + 0.55, y1 - 0.06, z2 + 2.02), (0, -1), MF_BRASS, art_mi, uv_f)
        _framed_art(bm_furn, (x1 - 0.04, cy + 0.30, z2 + 1.25), (x1 - 0.04, cy - 0.80, z2 + 1.25),
                    (x1 - 0.04, cy - 0.80, z2 + 2.05), (x1 - 0.04, cy + 0.30, z2 + 2.05), (-1, 0), MF_BRASS, MF_ART_F, uv_f)
        # White baseboards wrapping suite walls
        bm_box(bm_arch, x0, x1, y1 - 0.04, y1, z2, z2 + 0.12, MA_WAINS)
        bm_box(bm_arch, x1 - 0.04, x1, y0, y1, z2, z2 + 0.12, MA_WAINS)
        add_ceiling_drum(bm_furn, cx, cy, z2c, MF_BRASS, MF_GLOW, r=0.22)

    furnish_twin_suite(-402.00, -394.70, 75.10, 82.45, MF_ART_F, MF_KLT)     # Suite N1
    furnish_twin_suite(-394.35, -387.65, 75.10, 82.45, MF_ART_SK, MF_KBLUE)  # Suite N2
    furnish_twin_suite(-387.35, -380.15, 75.10, 82.45, MF_ART_F, MF_KLT)     # Suite N3
    furnish_twin_suite(-403.35, -394.15, 44.15, 54.50, MF_ART_SK, MF_KBLUE)  # Suite S1 (4-bed corner suite!)
    # Central East Suites C1 & C2 (X = -395.6..-391.3, Y = 55.0..61.4 & 61.6..68.1)
    for y_lo, y_hi, ami in [(55.0, 61.3, MF_ART_F), (61.7, 68.0, MF_ART_SK)]:
        cy = 0.5 * (y_lo + y_hi)
        bm_uv_quad(bm_furn, (-395.10, cy - 1.30, z2 + 0.008), (-391.90, cy - 1.30, z2 + 0.008),
                   (-391.90, cy + 1.30, z2 + 0.008), (-395.10, cy + 1.30, z2 + 0.008), MF_RUG_S, uv_f)
        add_bed(bm_furn, -394.40, cy - 1.45, z2, "E", MF_WHITE, MF_LINEN, MF_KLT, MF_LINEN)
        add_bed(bm_furn, -394.40, cy + 1.45, z2, "E", MF_WHITE, MF_LINEN, MF_KBLUE, MF_LINEN)
        add_study_desk(bm_furn, -392.10, cy, z2, "W", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)
        _framed_art(bm_furn, (-395.60, cy - 0.60, z2 + 1.25), (-395.60, cy + 0.60, z2 + 1.25),
                    (-395.60, cy + 0.60, z2 + 2.15), (-395.60, cy - 0.60, z2 + 2.15), (+1, 0), MF_BRASS, ami, uv_f)
        add_ceiling_drum(bm_furn, -393.50, cy, z2c, MF_BRASS, MF_GLOW, r=0.20)

    # --- 2F CORNER STUDY & RECRUITMENT LOUNGE (South Wing East: X=-393.9..-385.1, Y=44.1..54.5) ---
    bm_uv_quad(bm_furn, (-392.40, 45.80, z2 + 0.008), (-386.60, 45.80, z2 + 0.008),
               (-386.60, 52.80, z2 + 0.008), (-392.40, 52.80, z2 + 0.008), MF_RUG_P, uv_f)
    # L-shaped plush cream & blue sofas facing 65" Smart TV on West divider wall (X = -393.88)!
    add_sofa(bm_furn, -389.40, 49.40, z2, 2.50, "W", MF_SCREAM, MF_SBLUE, MF_OAK)
    add_sofa(bm_furn, -391.40, 46.50, z2, 2.00, "N", MF_SBLUE, MF_GOLD, MF_OAK)
    add_table(bm_furn, -391.20, 49.40, z2, 0.85, 1.40, 0.45, MF_MARBLE, MF_BRASS)
    # Dress 2F Lounge coffee table w/ stacked books, brass tray & mugs + baseboards + cased doorway!
    bm_box(bm_furn, -391.40, -391.05, 49.00, 49.30, z2 + 0.45, z2 + 0.49, MF_BNAV)
    bm_box(bm_furn, -391.38, -391.07, 49.02, 49.28, z2 + 0.49, z2 + 0.525, MF_GOLD)
    bm_box(bm_furn, -391.42, -391.00, 49.55, 49.95, z2 + 0.45, z2 + 0.47, MF_BRASS)
    bm_cyl(bm_furn, -391.28, 49.70, z2 + 0.47, z2 + 0.57, 0.042, 0.042, 10, MF_LINEN)
    bm_cyl(bm_furn, -391.12, 49.80, z2 + 0.47, z2 + 0.57, 0.042, 0.042, 10, MF_KBLUE)
    bm_box(bm_arch, -393.92, -393.88, 44.10, 52.08, z2, z2 + 0.13, MA_WAINS)
    bm_box(bm_arch, -393.92, -385.10, 54.52, 54.56, z2, z2 + 0.13, MA_WAINS)
    # 65" Wall-Mounted Smart TV displaying Gamma Delta Chapter Calendar!
    _framed_art(bm_furn, (-393.90, 48.55, z2 + 1.22), (-393.90, 50.25, z2 + 1.22),
                (-393.90, 50.25, z2 + 2.22), (-393.90, 48.55, z2 + 2.22), (+1, 0), MF_MAHOG, MF_TV, uv_f)
    # Study group table + 4 chairs + bookcase in NE corner of lounge
    add_table(bm_furn, -387.40, 52.20, z2, 1.50, 1.20, 0.75, MF_OAK, MF_OAK)
    for dx, dy, fc in [(-0.92, 0, "E"), (0.92, 0, "W"), (0, -0.78, "N"), (0, 0.78, "S")]:
        add_dining_chair(bm_furn, -387.40 + dx, 52.20 + dy, z2, fc, MF_OAK, MF_SBLUE)
    book_mis = [MF_BRED, MF_BGRN, MF_BNAV, MF_BTAN, MF_KBLUE]
    add_bookshelf(bm_furn, -389.50, 54.35, z2, 2.20, "S", MF_WHITE, book_mis)
    add_ceiling_drum(bm_furn, -391.00, 49.40, z2c, MF_BRASS, MF_GLOW, r=0.22)
    add_ceiling_drum(bm_furn, -387.40, 51.60, z2c, MF_BRASS, MF_GLOW, r=0.20)

    # --- 2F MULTI-STALL TILED SISTER RESTROOM (Central West: X=-402.1..-397.8, Y=58.1..68.4) ---
    # 3 Enclosed Toilet/Shower Stalls along North end (Y = 64.5..68.4, West wall X = -402.1..-400.2)
    for k, sy in enumerate([64.9, 66.2, 67.5]):
        bm_box(bm_arch, -402.10, -400.20, sy - 0.65, sy - 0.59, z2 + 0.25, z2 + 2.02, MA_STALL)
        bm_box(bm_arch, -400.24, -400.16, sy - 0.65, sy - 0.52, z2, z2 + 2.12, MA_STALL)
        # Leave middle stall door swung ajar so porcelain toilet & flushometer read clearly!
        if k != 1:
            bm_box(bm_arch, -400.22, -400.18, sy - 0.50, sy + 0.54, z2 + 0.25, z2 + 2.02, MA_STALL)
        else:
            bm_box(bm_arch, -400.90, -400.20, sy + 0.50, sy + 0.54, z2 + 0.25, z2 + 2.02, MA_STALL)
        add_toilet_fixture(bm_furn, -401.72, sy, z2, "E", MF_PORC, MF_CHROME)
    bm_box(bm_arch, -400.25, -400.15, 64.25, 68.38, z2 + 2.09, z2 + 2.15, MA_STALL)
    # 4-Basin Recessed Hollow Porcelain Sister Vanity Counter along East Wall (X = -398.45..-397.78, Y = 58.6..64.0)
    add_hollow_sink_vanity(bm_furn, -398.45, -397.80, 58.60, 63.80, z2, [59.35, 60.65, 61.95, 63.15], "W",
                           MF_WHITE, MF_MARBLE, MF_PORC, MF_CHROME, MF_MIRROR)
    for ry in (60.4, 63.6, 66.6):
        add_ceiling_drum(bm_furn, -399.80, ry, z2c, MF_CHROME, MF_GLOW, r=0.20)

    # 2F Corridor Artwork & Lighting
    _framed_art(bm_furn, (-397.60, 60.20, z2 + 1.25), (-397.60, 61.60, z2 + 1.25),
                (-397.60, 61.60, z2 + 2.18), (-397.60, 60.20, z2 + 2.18), (+1, 0), MF_MAHOG, MF_COMP, uv_f)
    for cy in (56.8, 61.0, 65.5, 72.8):
        add_ceiling_drum(bm_furn, -396.70, cy, z2c, MF_BRASS, MF_GLOW, r=0.16)

    # =========================================================================
    # LEVEL 3 (3F MANSARD ATTIC DORMITORY LEVEL: Z = 7.35..10.55 m)
    # =========================================================================
    z3, z3c = Z_F3, Z_F3_CEIL
    # Finished 3F hardwood floor SPLIT CLEANLY AROUND 2F->3F STAIRWELL SHAFT X=[-396.45, -393.55], Y=[69.90, 71.85]!
    bm_box(bm_arch, NW_X0 + 0.35, NW_X1 - 0.35, NW_Y0 + 0.35, NW_Y1 - 0.35, z3 - 0.02, z3, MA_OAK)
    bm_box(bm_arch, SW_X0 + 0.35, SW_X1 - 0.35, SW_Y0 + 0.35, SW_Y1 - 0.35, z3 - 0.02, z3, MA_OAK)
    bm_box(bm_arch, CS_X0 + 0.35, CS_X1 - 0.35, SW_Y1 - 0.35, 69.90, z3 - 0.02, z3, MA_OAK)
    bm_box(bm_arch, CS_X0 + 0.35, -396.45, 69.90, NW_Y0 + 0.35, z3 - 0.02, z3, MA_OAK)
    bm_box(bm_arch, -393.55, CS_X1 - 0.35, 69.90, NW_Y0 + 0.35, z3 - 0.02, z3, MA_OAK)
    # Guardrail around 3F stairwell opening + clean cream plaster North/South dormer wing partitions w/ cased doorways!
    bm_box(bm_arch, -396.45, -393.55, 69.88, 69.96, z3 + 0.92, z3 + 0.98, MA_MAHOG)
    for k in range(14):
        bm_cyl(bm_arch, -396.35 + k * 0.21, 69.92, z3, z3 + 0.92, 0.016, 0.016, 8, MA_WAINS)
    # 3F North & South clean cream plaster partitions w/ open cased doorways into North & South Cold-Dorm Wings (ZERO raw slate indoors!)
    bm_wall_with_openings(bm_arch, "x", 71.90, -0.07, 0.07, -400.95, -392.45, z3, z3c,
                          [(-398.10, -395.50, z3, z3 + 2.35)], MA_CREAM)
    bm_wall_with_openings(bm_arch, "x", 55.05, -0.07, 0.07, -400.95, -392.45, z3, z3c,
                          [(-398.10, -395.50, z3, z3 + 2.35)], MA_CREAM)
    # 3F East & West clean knee-wall plaster wainscoting along Central Study Alcove (hides lower mansard edge cleanly!)
    bm_box(bm_arch, -402.10, -401.98, 55.12, 71.82, z3, z3 + 0.56, MA_WAINS)
    bm_box(bm_arch, -391.42, -391.30, 55.12, 71.82, z3, z3 + 0.56, MA_WAINS)
    # Framed Heritage Crest & bookshelves flanking the 3F North Dorm doorway!
    add_bookshelf(bm_furn, -399.50, 71.65, z3, 1.90, "S", MF_WHITE, book_mis)
    add_bookshelf(bm_furn, -394.00, 71.65, z3, 1.90, "S", MF_WHITE, book_mis)

    # 3F Central Chapter Archive & Dormer Quiet Study Alcove (Central Spine: X=-401..-392.5, Y=55.5..68.0)
    bm_uv_quad(bm_furn, (-399.50, 57.50, z3 + 0.008), (-394.00, 57.50, z3 + 0.008),
               (-394.00, 66.50, z3 + 0.008), (-399.50, 66.50, z3 + 0.008), MF_RUG_P, uv_f)
    add_sofa(bm_furn, -396.80, 61.60, z3, 2.20, "N", MF_SCREAM, MF_SBLUE, MF_OAK)
    add_table(bm_furn, -396.80, 63.10, z3, 1.30, 0.72, 0.45, MF_OAK, MF_OAK)
    # Dormer window study desks bathed in natural daylight right beneath the East & West arched dormers!
    for dy in (57.6, 61.6, 65.6):
        add_study_desk(bm_furn, -393.10, dy, z3, "W", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)
        add_study_desk(bm_furn, -400.30, dy, z3, "E", MF_WHITE, MF_STEEL, MF_LAP, MF_SBLUE, uv_f)

    # 3F North & South Historic Sorority Cold-Dorm Sleeping Wings (tidy rows of twin beds w/ Kappa linens!)
    for bx in (-399.0, -395.5, -392.0, -388.5, -385.0):
        add_bed(bm_furn, bx, 79.40, z3, "S", MF_OAK, MF_LINEN, MF_KLT, MF_LINEN)
        add_bed(bm_furn, bx, 75.20, z3, "N", MF_OAK, MF_LINEN, MF_KBLUE, MF_LINEN)
    for bx in (-400.4, -397.2, -394.0, -390.8, -387.6):
        add_bed(bm_furn, bx, 51.60, z3, "S", MF_OAK, MF_LINEN, MF_KBLUE, MF_LINEN)
        add_bed(bm_furn, bx, 47.00, z3, "N", MF_OAK, MF_LINEN, MF_KLT, MF_LINEN)

    for lx, ly in [(-396.8, 59.6), (-396.8, 65.0), (-392.0, 77.3), (-385.5, 77.3), (-397.0, 49.3), (-390.5, 49.3)]:
        add_ceiling_drum(bm_furn, lx, ly, z3c - 0.02, MF_BRASS, MF_GLOW, r=0.20)

    # Native Cycles Invisible AREA Lights for ALL 2F & 3F spaces!
    warm, cool = (1.0, 0.94, 0.85), (0.98, 0.98, 0.96)
    upper_lights = [
        ("L_F2_Corridor",  (-396.7, 62.5, z2c - 0.14), (-396.7, 62.5, z2), 240, 1.4, 5.5, warm),
        ("L_F2_SuiteN1",   (-398.3, 78.4, z2c - 0.14), (-398.3, 78.4, z2), 220, 2.2, 2.4, warm),
        ("L_F2_SuiteN2",   (-391.0, 78.4, z2c - 0.14), (-391.0, 78.4, z2), 220, 2.2, 2.4, warm),
        ("L_F2_SuiteN3",   (-383.8, 78.4, z2c - 0.14), (-383.8, 78.4, z2), 220, 2.2, 2.4, warm),
        ("L_F2_SuiteS1",   (-398.8, 49.3, z2c - 0.14), (-398.8, 49.3, z2), 240, 2.6, 2.8, warm),
        ("L_F2_Lounge",    (-389.5, 49.4, z2c - 0.14), (-389.5, 49.4, z2), 300, 2.8, 3.0, warm),
        ("L_F2_Restroom",  (-399.8, 63.2, z2c - 0.14), (-399.8, 63.2, z2), 280, 1.8, 4.5, cool),
        ("L_F2_SuiteC1",   (-393.5, 58.2, z2c - 0.14), (-393.5, 58.2, z2), 180, 1.6, 2.0, warm),
        ("L_F2_SuiteC2",   (-393.5, 64.8, z2c - 0.14), (-393.5, 64.8, z2), 180, 1.6, 2.0, warm),
        ("L_F3_Central",   (-396.8, 62.0, z3c - 0.18), (-396.8, 62.0, z3), 260, 2.2, 4.5, warm),
        ("L_F3_NorthDorm", (-391.5, 77.3, z3c - 0.18), (-391.5, 77.3, z3), 280, 4.5, 2.4, warm),
        ("L_F3_SouthDorm", (-394.0, 49.3, z3c - 0.18), (-394.0, 49.3, z3), 280, 4.5, 2.4, warm),
    ]
    for nm, loc, tgt, en, sx, sy, col in upper_lights:
        add_area_light(nm, loc, tgt, en, sx, sy, col, coll, root)

    o_arch = finish_mesh(bm_arch, "KKG_Interior_Upper_Arch", arch_mats, coll, root, uv_scale=0.5)
    o_furn = finish_mesh(bm_furn, "KKG_Interior_Upper_Furn", furn_mats, coll, root, uv_scale=0.5)
    return [o_arch, o_furn]
