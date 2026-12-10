"""Level 1 (1F) Museum-Grade Historic Interiors for Rank 92: Kappa Kappa Gamma (Z = 0.60..3.85 m):
1. Green-Slate Formal Foyer & Grand Staircase (1F -> 2F)
2. Formal Living Parlor (carved limestone fireplace, tufted sofas, baby grand piano, Savonnerie rug)
3. Formal Chapter Dining Room (3 mahogany dining tables, 24 chairs, sideboard, twin chandeliers)
4. Commercial Sorority Kitchen & Butler's Pantry (recessed stainless double sink, range/hood, twin fridges)
5. Walnut Study & Library Lounge (floor-to-ceiling bookcases, seminar table w/ laptops, reading chairs)
6. House Director Suite (queen bed, desk, wardrobe, chair)
7. Enclosed 1F ADA Powder / Guest Restroom (full ADA stall w/ ajar door, porcelain toilet, twin marble vanity sinks)
"""
import bmesh
from kkg_config import (
    NW_X0, NW_X1, NW_Y0, NW_Y1, CS_X0, CS_X1, CS_Y0, CS_Y1, SW_X0, SW_X1, SW_Y0, SW_Y1,
    EXT_T, INT_T, Z_F1, Z_F1_CEIL, Z_F2, ENTRY_Y,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh, add_area_light,
)
from kkg_furniture import (
    add_sofa, add_armchair, add_dining_chair, add_table, add_baby_grand_piano,
    add_fireplace, add_bed, add_study_desk, add_bookshelf, add_toilet_fixture,
    add_hollow_sink_vanity, add_chandelier, add_ceiling_drum, add_wardrobe,
    add_nightstand, add_sideboard,
)


def _framed_art(bm, p0, p1, p2, p3, out_vec, mi_frame, mi_art, uv_l):
    """Mount a framed artwork cleanly 2.5 cm proud of an interior wall with GUARANTEED forward-reading UVs!"""
    ox, oy = out_vec
    xs = [p[0] for p in (p0, p1, p2, p3)]
    ys = [p[1] for p in (p0, p1, p2, p3)]
    zs = [p[2] for p in (p0, p1, p2, p3)]
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    if ox > 0:    # Facing East (+X): viewer looks West -> left is smaller Y (y0), right is larger Y (y1)
        bm_box(bm, x0, x0 + 0.025, y0 - 0.04, y1 + 0.04, z0 - 0.04, z1 + 0.04, mi_frame)
        q = [(x0 + 0.028, y0, z0), (x0 + 0.028, y1, z0), (x0 + 0.028, y1, z1), (x0 + 0.028, y0, z1)]
    elif ox < 0:  # Facing West (-X): viewer looks East -> left is larger Y (y1), right is smaller Y (y0)
        bm_box(bm, x1 - 0.025, x1, y0 - 0.04, y1 + 0.04, z0 - 0.04, z1 + 0.04, mi_frame)
        q = [(x1 - 0.028, y1, z0), (x1 - 0.028, y0, z0), (x1 - 0.028, y0, z1), (x1 - 0.028, y1, z1)]
    elif oy > 0:  # Facing North (+Y): viewer looks South -> left is larger X (x1), right is smaller X (x0)
        bm_box(bm, x0 - 0.04, x1 + 0.04, y0, y0 + 0.025, z0 - 0.04, z1 + 0.04, mi_frame)
        q = [(x1, y0 + 0.028, z0), (x0, y0 + 0.028, z0), (x0, y0 + 0.028, z1), (x1, y0 + 0.028, z1)]
    else:         # Facing South (-Y): viewer looks North -> left is smaller X (x0), right is larger X (x1)!
        bm_box(bm, x0 - 0.04, x1 + 0.04, y1 - 0.025, y1, z0 - 0.04, z1 + 0.04, mi_frame)
        q = [(x0, y1 - 0.028, z0), (x1, y1 - 0.028, z0), (x1, y1 - 0.028, z1), (x0, y1 - 0.028, z1)]
    bm_uv_quad(bm, q[0], q[1], q[2], q[3], mi_art, uv_l)


def build_interior_f1(M, coll, root):
    """Build complete Level 1 structure, partitions, finishes, furniture, and invisible Cycles AREA lights."""
    bm_arch = bmesh.new()
    bm_furn = bmesh.new()

    arch_mats = [
        M["oak_floor"], M["tex_slate_flr"], M["tile_kitchen"], M["tile_bath_flr"],
        M["plaster_cream"], M["plaster_blue"], M["wainscot_wh"], M["walnut"],
        M["ceil_white"], M["mahogany"], M["brass"], M["tile_bath"], M["stall_panel"],
        M["tex_exit"], M["warm_glow"],
    ]
    (MA_OAK, MA_SLATE, MA_KTILE, MA_MARBLE, MA_CREAM, MA_PBLUE, MA_WAINS, MA_WALNUT,
     MA_CEIL, MA_MAHOG, MA_BRASS, MA_BTILE, MA_STALL, MA_EXIT, MA_GLOW) = range(15)

    furn_mats = [
        M["sofa_cream"], M["sofa_blue"], M["fabric_gold"], M["mahogany"], M["walnut"],
        M["oak_floor"], M["wainscot_wh"], M["linen_white"], M["kappa_blue"], M["kappa_light"],
        M["piano_black"], M["limestone"], M["wrought_iron"], M["hearth_fire"], M["brass"],
        M["chrome"], M["stainless"], M["porcelain"], M["marble_wh"], M["mirror"],
        M["warm_glow"], M["book_red"], M["book_green"], M["book_navy"], M["book_tan"],
        M["tex_rug_parlor"], M["tex_rug_suite"], M["tex_charter"], M["tex_composite"],
        M["tex_art_parlor"], M["tex_art_dining"], M["tex_art_lib"], M["tex_art_flora"],
        M["tex_laptop"], M["tex_clock"], M["charred_log"],
    ]
    (MF_SCREAM, MF_SBLUE, MF_GOLD, MF_MAHOG, MF_WALNUT, MF_OAK, MF_WHITE, MF_LINEN,
     MF_KBLUE, MF_KLT, MF_PIANO, MF_LIME, MF_IRON, MF_FIRE, MF_BRASS, MF_CHROME,
     MF_STEEL, MF_PORC, MF_MARBLE, MF_MIRROR, MF_GLOW, MF_BRED, MF_BGRN, MF_BNAV,
     MF_BTAN, MF_RUG_P, MF_RUG_S, MF_CHARTER, MF_COMP, MF_ART_P, MF_ART_D, MF_ART_L,
     MF_ART_F, MF_LAP, MF_CLOCK, MF_LOG) = range(36)
    uv_a = bm_arch.loops.layers.uv.verify()
    uv_f = bm_furn.loops.layers.uv.verify()

    z0, zc = Z_F1, Z_F1_CEIL
    # 1. Room-Specific 1F Finished Floor Slabs (strictly inside outer walls, Z = 0.58..0.60 m!)
    # Green Vermont Slate Foyer (Central East North: X=-396.6..-391.3, Y=62.5..71.85)
    bm_box(bm_arch, -396.60, CS_X1 - EXT_T, 62.50, NW_Y0, z0 - 0.03, z0, MA_SLATE)
    # Formal Living Parlor (North Wing East: X=-391.3..-380.07, Y=72.17..82.56)
    bm_box(bm_arch, -391.30, NW_X1 - EXT_T, NW_Y0 + EXT_T, NW_Y1 - EXT_T, z0 - 0.03, z0, MA_OAK)
    # Walnut Library / Study (North Wing West: X=-402.13..-391.30, Y=71.85..82.56)
    bm_box(bm_arch, NW_X0 + EXT_T, -391.30, NW_Y0, NW_Y1 - EXT_T, z0 - 0.03, z0, MA_OAK)
    # Formal Chapter Dining Room (South Wing: X=-403.46..-385.04, Y=44.04..54.66)
    bm_box(bm_arch, SW_X0 + EXT_T, SW_X1 - EXT_T, SW_Y0 + EXT_T, SW_Y1 - EXT_T, z0 - 0.03, z0, MA_OAK)
    # Commercial Kitchen (Central West South: X=-402.13..-396.60, Y=54.66..64.80)
    bm_box(bm_arch, CS_X0 + EXT_T, -396.60, SW_Y1 - EXT_T, 64.80, z0 - 0.03, z0, MA_KTILE)
    # 1F Formal ADA Powder / Guest Restroom (Central West North: X=-402.13..-396.60, Y=64.80..71.85)
    bm_box(bm_arch, CS_X0 + EXT_T, -396.60, 64.80, NW_Y0, z0 - 0.03, z0, MA_MARBLE)
    # House Director Suite (Central East South: X=-396.60..-391.30, Y=54.66..62.50)
    bm_box(bm_arch, -396.60, CS_X1 - EXT_T, SW_Y1 - EXT_T, 62.50, z0 - 0.03, z0, MA_OAK)

    # 2. Continuous 1F Ceiling / 2F Subfloor Slab (Z = 3.85..4.10 m) sealed cleanly across wing joints & punched for Grand Stairwell!
    bm_box(bm_arch, SW_X0 + EXT_T, SW_X1 - EXT_T, SW_Y0 + EXT_T, SW_Y1, zc, Z_F2, MA_CEIL)
    bm_box(bm_arch, NW_X0 + EXT_T, NW_X1 - EXT_T, NW_Y0, NW_Y1 - EXT_T, zc, Z_F2, MA_CEIL)
    bm_box(bm_arch, CS_X0 + EXT_T, CS_X1 - EXT_T, SW_Y1 - EXT_T, 69.90, zc, Z_F2, MA_CEIL)
    bm_box(bm_arch, CS_X0 + EXT_T, -396.45, 69.90, NW_Y0 + 0.10, zc, Z_F2, MA_CEIL)
    bm_box(bm_arch, -393.55, CS_X1 - EXT_T, 69.90, NW_Y0 + 0.10, zc, Z_F2, MA_CEIL)

    # 3. 1F Interior Partitions with Cased Privacy Doorways & Formal Archways!
    # (a) Central Spine N–S Divider at X = -396.60 (sealed cleanly into North wall Y=71.95 -> ZERO corner light-slit!)
    bm_wall_with_openings(bm_arch, "y", -396.60, -0.07, 0.07, SW_Y1 - EXT_T, NW_Y0 + 0.12, z0, zc,
                          [(63.10, 64.10, z0, z0 + 2.22), (65.40, 66.35, z0, z0 + 2.20)], MA_CREAM)
    # Cased mahogany doorway frames & privacy door for 1F ADA Restroom & Kitchen!
    for dy0, dy1 in [(63.10, 64.10), (65.40, 66.35)]:
        bm_box(bm_arch, -396.69, -396.51, dy0 - 0.07, dy0, z0, z0 + 2.26, MA_MAHOG)
        bm_box(bm_arch, -396.69, -396.51, dy1, dy1 + 0.07, z0, z0 + 2.26, MA_MAHOG)
        bm_box(bm_arch, -396.69, -396.51, dy0 - 0.07, dy1 + 0.07, z0 + 2.20, z0 + 2.28, MA_MAHOG)
    # (b) Kitchen / 1F ADA Restroom East-West Wall at Y = 64.80
    bm_wall_with_openings(bm_arch, "x", 64.80, -0.07, 0.07, CS_X0 + EXT_T, -396.67, z0, zc, [], MA_CREAM)
    # (c) Foyer / House Director Suite Wall at Y = 62.50 (cased privacy doorway into HD Suite)
    bm_wall_with_openings(bm_arch, "x", 62.50, -0.07, 0.07, -396.53, CS_X1 - EXT_T, z0, zc,
                          [(-395.55, -394.60, z0, z0 + 2.20)], MA_CREAM)
    bm_box(bm_arch, -395.62, -395.55, 62.41, 62.59, z0, z0 + 2.26, MA_MAHOG)
    bm_box(bm_arch, -394.60, -394.53, 62.41, 62.59, z0, z0 + 2.26, MA_MAHOG)
    bm_box(bm_arch, -395.62, -394.53, 62.41, 62.59, z0 + 2.20, z0 + 2.28, MA_MAHOG)
    # (d) South Wing / Central Spine Partition at Y = 54.80 (Butler door to Kitchen + standard cased privacy doorway w/ closed mahogany door to HD Suite!)
    bm_wall_with_openings(bm_arch, "x", 54.80, -0.07, 0.07, CS_X0 + EXT_T, CS_X1 - EXT_T, z0, zc,
                          [(-399.80, -398.60, z0, z0 + 2.25), (-394.50, -393.55, z0, z0 + 2.20)], MA_CREAM)
    bm_box(bm_arch, -394.57, -394.50, 54.71, 54.89, z0, z0 + 2.26, MA_MAHOG)
    bm_box(bm_arch, -393.55, -393.48, 54.71, 54.89, z0, z0 + 2.26, MA_MAHOG)
    bm_box(bm_arch, -394.57, -393.48, 54.71, 54.89, z0 + 2.20, z0 + 2.28, MA_MAHOG)
    bm_box(bm_arch, -394.49, -393.56, 54.78, 54.83, z0 + 0.01, z0 + 2.19, MA_MAHOG)  # Privacy door to HD Suite!
    bm_cyl(bm_arch, -393.68, 54.74, z0 + 0.96, z0 + 1.04, 0.025, 0.025, 8, MA_BRASS)
    # (e) North Wing / Central Spine Partition at Y = 71.95 (SEALED solid behind 1F ADA Restroom West of -396.60! Wide cased archway from Foyer to Parlor!)
    bm_wall_with_openings(bm_arch, "x", 71.95, -0.07, 0.07, CS_X0 + EXT_T, CS_X1 - EXT_T, z0, zc,
                          [(-393.30, -391.50, z0, z0 + 2.65)], MA_CREAM)
    # (f) North Wing Parlor / Library Divider at X = -392.10 (wide cased double pocket-door archway!)
    bm_wall_with_openings(bm_arch, "y", -392.10, -0.07, 0.07, NW_Y0 + EXT_T, NW_Y1 - EXT_T, z0, zc,
                          [(75.60, 78.80, z0, z0 + 2.65)], MA_CREAM)

    # Continuous White Baseboards & Chair-Rail Moldings over Wainscoting in Formal 1F Rooms (Foyer, Parlor, Dining, Library, HD Suite!)
    # South Wing Dining Room wainscot + chair rail + baseboard
    bm_box(bm_arch, SW_X0 + EXT_T + 0.01, SW_X1 - EXT_T - 0.01, SW_Y0 + EXT_T + 0.01, SW_Y0 + EXT_T + 0.04, z0, z0 + 1.05, MA_WAINS)
    bm_box(bm_arch, SW_X0 + EXT_T + 0.01, SW_X1 - EXT_T - 0.01, SW_Y0 + EXT_T + 0.01, SW_Y0 + EXT_T + 0.065, z0 + 1.03, z0 + 1.08, MA_WAINS)
    bm_box(bm_arch, SW_X0 + EXT_T + 0.01, SW_X1 - EXT_T - 0.01, SW_Y0 + EXT_T + 0.01, SW_Y0 + EXT_T + 0.06, z0, z0 + 0.13, MA_WAINS)
    bm_box(bm_arch, SW_X0 + EXT_T + 0.01, SW_X0 + EXT_T + 0.04, SW_Y0 + EXT_T + 0.01, SW_Y1 - EXT_T - 0.01, z0, z0 + 0.13, MA_WAINS)
    bm_box(bm_arch, CS_X0 + EXT_T + 0.01, SW_X1 - EXT_T - 0.01, 54.68, 54.73, z0, z0 + 0.13, MA_WAINS)
    # North Wing Parlor & Library wainscot + chair rail + baseboards
    bm_box(bm_arch, -392.02, NW_X1 - EXT_T - 0.01, NW_Y1 - EXT_T - 0.04, NW_Y1 - EXT_T - 0.01, z0, z0 + 1.05, MA_WAINS)
    bm_box(bm_arch, -392.02, NW_X1 - EXT_T - 0.01, NW_Y1 - EXT_T - 0.065, NW_Y1 - EXT_T - 0.01, z0 + 1.03, z0 + 1.08, MA_WAINS)
    bm_box(bm_arch, -392.02, NW_X1 - EXT_T - 0.01, NW_Y1 - EXT_T - 0.06, NW_Y1 - EXT_T - 0.01, z0, z0 + 0.13, MA_WAINS)
    bm_box(bm_arch, NW_X1 - EXT_T - 0.04, NW_X1 - EXT_T - 0.01, NW_Y0 + EXT_T + 0.01, NW_Y1 - EXT_T - 0.01, z0, z0 + 0.13, MA_WAINS)
    # Foyer & House Director Suite baseboards
    bm_box(bm_arch, -396.52, -396.49, 54.88, 62.42, z0, z0 + 0.13, MA_WAINS)
    bm_box(bm_arch, -396.52, -396.49, 66.42, 71.88, z0, z0 + 0.13, MA_WAINS)
    bm_box(bm_arch, -396.52, CS_X1 - EXT_T - 0.01, 62.38, 62.43, z0, z0 + 0.13, MA_WAINS)

    # 4. Grand Hardwood & White-Spindle Staircase flush to North wall (Y=70.05..71.88) w/ Finished Closed Under-Stair Spandrel!
    n_st = 16
    st_dx = 2.75 / n_st
    st_dz = (Z_F2 - Z_F1) / n_st
    st_y0, st_y1 = 70.05, 71.88
    for k in range(n_st):
        sx1 = -393.60 - k * st_dx
        sx0 = sx1 - st_dx
        sz1 = z0 + (k + 1) * st_dz
        bm_box(bm_arch, sx0, sx1, st_y0, st_y1, max(z0, sz1 - st_dz), sz1 - 0.04, MA_WAINS)
        bm_box(bm_arch, sx0 - 0.02, sx1 + 0.02, st_y0 - 0.02, st_y1, sz1 - 0.04, sz1, MA_MAHOG)
        bm_cyl(bm_arch, 0.5 * (sx0 + sx1), st_y0 + 0.04, sz1, sz1 + 0.90, 0.017, 0.017, 8, MA_WAINS)
    # Finished historic cream-plaster closed under-stair spandrel & closet enclosure (eliminates open void & stray 2F sun-sliver!)
    sp_pts = [
        (-393.60, st_y0 + 0.02, z0), (-396.53, st_y0 + 0.02, z0), (-396.53, st_y0 + 0.02, Z_F2 - 0.10), (-393.60, st_y0 + 0.02, z0 + 0.06),
        (-393.60, st_y1,        z0), (-396.53, st_y1,        z0), (-396.53, st_y1,        Z_F2 - 0.10), (-393.60, st_y1,        z0 + 0.06),
    ]
    sp_vs = [bm_arch.verts.new(p) for p in sp_pts]
    for ids in [(0,1,2,3), (7,6,5,4), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)]:
        bm_arch.faces.new([sp_vs[i] for i in ids]).material_index = MA_CREAM
    bm_box(bm_arch, -396.52, -393.58, st_y0 - 0.01, st_y0 + 0.03, z0, z0 + 0.13, MA_WAINS)
    # Continuous smooth sloped mahogany handrail & outer stringer
    def sloped_beam(xa, za, xb, zb, y0, y1, th, mi):
        pts = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za),
               (xa, y0, za + th), (xb, y0, zb + th), (xb, y1, zb + th), (xa, y1, za + th)]
        vs = [bm_arch.verts.new(p) for p in pts]
        for ids in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
            bm_arch.faces.new([vs[i] for i in ids]).material_index = mi
    sloped_beam(-393.56, z0 + 1.00, -396.40, Z_F2 + 0.90, st_y0 - 0.01, st_y0 + 0.09, 0.065, MA_MAHOG)
    sloped_beam(-393.56, z0 + 0.04, -396.40, Z_F2 - 0.10, st_y0 - 0.04, st_y0 + 0.02, 0.24, MA_MAHOG)
    # Newel post at foot of grand stair
    bm_box(bm_arch, -393.64, -393.48, st_y0 - 0.04, st_y0 + 0.12, z0, z0 + 1.14, MA_MAHOG)
    bm_cyl(bm_arch, -393.56, st_y0 + 0.04, z0 + 1.14, z0 + 1.24, 0.055, 0.055, 10, MA_BRASS)
    # Clean plaster inner corner pilasters hiding any exterior Rostone edge inside Parlor/Dining!
    bm_box(bm_arch, CS_X1 - EXT_T - 0.06, CS_X1 + 0.02, NW_Y0 - 0.02, NW_Y0 + EXT_T + 0.06, z0, zc, MA_CREAM)
    bm_box(bm_arch, CS_X1 - EXT_T - 0.06, CS_X1 + 0.02, SW_Y1 - EXT_T - 0.06, SW_Y1 + 0.02, z0, zc, MA_CREAM)

    # =========================================================================
    # 5. FURNISHING EVERY 1F ROOM TO MUSEUM-GRADE 10/10 DETAIL!
    # =========================================================================

    # --- (A) GRAND GREEN-SLATE FOYER (X=-396.5..-391.3, Y=62.6..69.0) ---
    # Welcoming Mahogany Console Table against South foyer wall (Y = 62.95) w/ brass lamp & golden vase
    add_table(bm_furn, -393.20, 62.95, z0, 1.50, 0.44, 0.78, MF_MAHOG, MF_MAHOG)
    bm_cyl(bm_furn, -393.65, 62.95, z0 + 0.78, z0 + 1.12, 0.06, 0.04, 10, MF_BRASS)
    bm_cyl(bm_furn, -393.65, 62.95, z0 + 1.12, z0 + 1.36, 0.17, 0.11, 12, MF_GLOW)
    bm_cyl(bm_furn, -392.85, 62.95, z0 + 0.78, z0 + 1.06, 0.09, 0.06, 10, MF_KBLUE)
    # Framed Gamma Delta 1919 Charter Plaque mounted on West Foyer wall (X = -396.50, facing East!)
    _framed_art(bm_furn, (-396.52, 66.85, z0 + 1.25), (-396.52, 67.85, z0 + 1.25),
                (-396.52, 67.85, z0 + 2.45), (-396.52, 66.85, z0 + 2.45), (+1, 0), MF_BRASS, MF_CHARTER, uv_f)
    # Welcoming upholstered mahogany Foyer Bench tucked neatly along the West Foyer wall beneath the Grand Stair!
    bm_box(bm_furn, -396.46, -395.98, 68.15, 69.55, z0 + 0.38, z0 + 0.44, MF_MAHOG)
    bm_box(bm_furn, -396.44, -396.00, 68.18, 69.52, z0 + 0.44, z0 + 0.50, MF_SBLUE)
    for bx in (-396.42, -396.02):
        for by in (68.22, 69.48):
            bm_box(bm_furn, bx - 0.025, bx + 0.025, by - 0.025, by + 0.025, z0, z0 + 0.38, MF_MAHOG)
    add_chandelier(bm_furn, -393.80, 66.20, zc, MF_BRASS, MF_GLOW, arms=6)
    # Illuminated green EXIT sign above front entry door inside foyer
    bm_box(bm_arch, CS_X1 - EXT_T - 0.08, CS_X1 - EXT_T - 0.02, ENTRY_Y - 0.24, ENTRY_Y + 0.24, z0 + 2.74, z0 + 2.98, MA_EXIT)
    bm_uv_quad(bm_arch, (CS_X1 - EXT_T - 0.082, ENTRY_Y + 0.22, z0 + 2.76), (CS_X1 - EXT_T - 0.082, ENTRY_Y - 0.22, z0 + 2.76),
               (CS_X1 - EXT_T - 0.082, ENTRY_Y - 0.22, z0 + 2.96), (CS_X1 - EXT_T - 0.082, ENTRY_Y + 0.22, z0 + 2.96), MA_EXIT, uv_a)

    # --- (B) FORMAL LIVING ROOM / PARLOR (North Wing East: X=-391.2..-380.1, Y=72.2..82.5) ---
    # Huge Savonnerie Parlor Rug centered around fireplace conversation area
    bm_uv_quad(bm_furn, (-389.60, 74.60, z0 + 0.008), (-384.20, 74.60, z0 + 0.008),
               (-384.20, 80.20, z0 + 0.008), (-389.60, 80.20, z0 + 0.008), MF_RUG_P, uv_f)
    # Carved Cream Limestone Fireplace on North wall (X = -386.9, Y = 82.56) + Purdue Bell Tower oil painting above mantel!
    add_fireplace(bm_furn, -386.90, NW_Y1 - EXT_T - 0.02, z0, MF_LIME, MF_IRON, MF_FIRE, MF_BRASS, MF_LOG)
    _framed_art(bm_furn, (-386.05, NW_Y1 - EXT_T - 0.04, z0 + 1.62), (-387.75, NW_Y1 - EXT_T - 0.04, z0 + 1.62),
                (-387.75, NW_Y1 - EXT_T - 0.04, z0 + 2.72), (-386.05, NW_Y1 - EXT_T - 0.04, z0 + 2.72), (0, -1), MF_BRASS, MF_ART_P, uv_f)
    # Conversation Grouping: 2 Plush Beveled Sofas + 2 Soft Armchairs w/ Throw Pillows + Dressed Brass Coffee Table!
    add_sofa(bm_furn, -386.90, 75.50, z0, 2.30, "N", MF_SCREAM, MF_SBLUE, MF_MAHOG)
    add_sofa(bm_furn, -389.30, 77.90, z0, 2.00, "E", MF_SBLUE, MF_GOLD, MF_MAHOG)
    add_armchair(bm_furn, -384.60, 78.60, z0, "W", MF_SCREAM, MF_MAHOG, MF_SBLUE)
    add_armchair(bm_furn, -384.60, 76.60, z0, "W", MF_SCREAM, MF_MAHOG, MF_GOLD)
    add_table(bm_furn, -386.90, 77.70, z0, 1.35, 0.78, 0.46, MF_MARBLE, MF_BRASS)
    # Dressed Parlor Coffee Table: stacked hardbound art books + brass floral bowl!
    bm_box(bm_furn, -387.35, -386.98, 77.52, 77.82, z0 + 0.46, z0 + 0.50, MF_BNAV)
    bm_box(bm_furn, -387.32, -387.01, 77.55, 77.80, z0 + 0.50, z0 + 0.535, MF_GOLD)
    bm_cyl(bm_furn, -386.58, 77.70, z0 + 0.46, z0 + 0.58, 0.08, 0.13, 12, MF_BRASS)
    bm_cyl(bm_furn, -386.58, 77.70, z0 + 0.58, z0 + 0.70, 0.15, 0.12, 10, MF_KLT)
    # Glossy Black Baby Grand Piano in bright NE sunlit corner!
    add_baby_grand_piano(bm_furn, -381.90, 78.80, z0, MF_PIANO, MF_LINEN, MF_BRASS, MF_SBLUE)
    # Twin brass parlor chandeliers
    add_chandelier(bm_furn, -386.90, 77.80, zc, MF_BRASS, MF_GLOW, arms=8)
    add_chandelier(bm_furn, -382.20, 76.20, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (C) FORMAL CHAPTER DINING HALL (South Wing: X=-403.4..-385.1, Y=44.1..54.6) ---
    # 3 Long Polished Mahogany Chapter Dining Tables w/ 24 Curved Chairs + white runners + centerpieces!
    for tx in (-399.50, -394.20, -388.90):
        add_table(bm_furn, tx, 49.40, z0, 1.30, 4.60, 0.76, MF_MAHOG, MF_MAHOG)
        bm_box(bm_furn, tx - 0.24, tx + 0.24, 47.25, 51.55, z0 + 0.762, z0 + 0.768, MF_LINEN)
        for cy in (48.0, 49.4, 50.8):
            bm_cyl(bm_furn, tx, cy, z0 + 0.768, z0 + 0.94, 0.06, 0.08, 10, MF_BRASS)
            bm_cyl(bm_furn, tx, cy, z0 + 0.94, z0 + 1.04, 0.12, 0.09, 10, MF_KLT)
        for ky in (47.55, 48.78, 50.02, 51.25):
            add_dining_chair(bm_furn, tx - 0.88, ky, z0, "E", MF_MAHOG, MF_SBLUE)
            add_dining_chair(bm_furn, tx + 0.88, ky, z0, "W", MF_MAHOG, MF_SBLUE)
    # Articulated Mahogany Buffet Sideboard + Silver Tea Service + Framed French Iris Print!
    add_sideboard(bm_furn, -392.70, -390.60, 54.08, 54.62, z0, "S", MF_MAHOG, MF_BRASS, MF_CHROME)
    _framed_art(bm_furn, (-390.80, 54.62, z0 + 1.25), (-392.60, 54.62, z0 + 1.25),
                (-392.60, 54.62, z0 + 2.45), (-390.80, 54.62, z0 + 2.45), (0, -1), MF_BRASS, MF_ART_D, uv_f)
    # Framed Chapter Composite Gallery on Dining North-West wall
    _framed_art(bm_furn, (-395.50, 54.62, z0 + 1.25), (-397.70, 54.62, z0 + 1.25),
                (-397.70, 54.62, z0 + 2.65), (-395.50, 54.62, z0 + 2.65), (0, -1), MF_MAHOG, MF_COMP, uv_f)
    for tx in (-399.50, -394.20, -388.90):
        add_chandelier(bm_furn, tx, 49.40, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (D) COMMERCIAL SORORITY KITCHEN (Central West South: X=-402.1..-396.7, Y=54.9..64.7) ---
    # Articulated Commercial Stainless Prep Table (4 tubular legs, undershelf w/ sheet pans, cutting board, coffee brewer & mugs!)
    bm_box(bm_furn, -399.90, -398.50, 58.20, 61.80, z0 + 0.84, z0 + 0.90, MF_STEEL)
    bm_box(bm_furn, -399.84, -398.56, 58.26, 61.74, z0 + 0.22, z0 + 0.26, MF_STEEL)
    for lx in (-399.82, -398.58):
        for ly in (58.28, 60.00, 61.72):
            bm_cyl(bm_furn, lx, ly, z0, z0 + 0.84, 0.028, 0.028, 8, MF_CHROME)
    # Props flush on prep table: maple butcher block, stainless mixing bowls, coffee urn & ceramic mugs!
    bm_box(bm_furn, -399.55, -398.85, 58.65, 59.35, z0 + 0.90, z0 + 0.945, MF_OAK)
    bm_cyl(bm_furn, -399.20, 60.15, z0 + 0.90, z0 + 1.06, 0.10, 0.16, 12, MF_CHROME)
    bm_cyl(bm_furn, -399.20, 61.10, z0 + 0.90, z0 + 1.28, 0.13, 0.13, 12, MF_STEEL)
    bm_cyl(bm_furn, -399.20, 61.10, z0 + 1.28, z0 + 1.34, 0.13, 0.04, 12, MF_IRON)
    for k, my in enumerate([60.55, 60.75, 60.90]):
        bm_cyl(bm_furn, -398.78, my, z0 + 0.90, z0 + 1.00, 0.042, 0.042, 10, MF_KBLUE if k % 2 == 0 else MF_LINEN)
    # Stacked stainless pans on lower undershelf
    bm_box(bm_furn, -399.60, -398.80, 58.80, 59.60, z0 + 0.26, z0 + 0.36, MF_CHROME)
    bm_box(bm_furn, -399.60, -398.80, 60.20, 61.20, z0 + 0.26, z0 + 0.34, MF_STEEL)
    # Commercial 6-Burner Stainless Range (w/ dark iron grates, oven doors, handles & red control knobs!) + Hood
    bm_box(bm_furn, -397.55, -396.68, 56.60, 59.00, z0, z0 + 0.90, MF_STEEL)
    bm_box(bm_furn, -397.52, -396.72, 56.65, 58.95, z0 + 0.90, z0 + 0.94, MF_IRON)
    for by in (57.05, 57.80, 58.55):
        for bx in (-397.32, -396.94):
            bm_box(bm_furn, bx - 0.15, bx + 0.15, by - 0.24, by + 0.24, z0 + 0.94, z0 + 0.96, MF_IRON)
        bm_cyl(bm_furn, -397.57, by, z0 + 0.78, z0 + 0.84, 0.025, 0.025, 8, MF_BRED)
    for oy0, oy1 in [(56.72, 57.72), (57.88, 58.88)]:
        bm_box(bm_furn, -397.58, -397.55, oy0, oy1, z0 + 0.14, z0 + 0.68, MF_STEEL)
        bm_box(bm_furn, -397.62, -397.58, oy0 + 0.10, oy1 - 0.10, z0 + 0.58, z0 + 0.62, MF_CHROME)
    bm_box(bm_furn, -397.55, -396.68, 56.55, 59.05, z0 + 2.08, z0 + 2.65, MF_STEEL)
    bm_box(bm_furn, -397.30, -396.72, 57.40, 58.20, z0 + 2.65, zc, MF_STEEL)
    # Twin Commercial Double-Door Stainless Refrigerators (North kitchen wall Y = 64.0..64.7)
    for rx in (-401.30, -399.50):
        bm_box(bm_furn, rx - 0.65, rx + 0.65, 63.82, 64.70, z0, z0 + 2.15, MF_STEEL)
        bm_box(bm_furn, rx - 0.08, rx - 0.04, 63.76, 63.82, z0 + 0.85, z0 + 1.55, MF_CHROME)
        bm_box(bm_furn, rx + 0.04, rx + 0.08, 63.76, 63.82, z0 + 0.85, z0 + 1.55, MF_CHROME)
    # True 5-Wall Hollow Recessed Double Stainless Sink w/ Articulated Shaker Cabinet Doors, Toe-Kick & Chrome Bar Pulls!
    add_hollow_sink_vanity(bm_furn, -402.10, -401.38, 61.00, 63.40, z0, [61.75, 62.65], "E",
                           MF_WHITE, MF_STEEL, MF_STEEL, MF_CHROME, None)
    for ky0, ky1 in [(61.08, 61.62), (61.68, 62.18), (62.24, 62.74), (62.80, 63.32)]:
        bm_box(bm_furn, -401.38, -401.355, ky0, ky1, z0 + 0.12, z0 + 0.74, MF_WHITE)
        bm_box(bm_furn, -401.355, -401.33, 0.5*(ky0+ky1)-0.015, 0.5*(ky0+ky1)+0.015, z0 + 0.54, z0 + 0.68, MF_CHROME)
    # Classic Roman-numeral kitchen wall clock mounted cleanly on North wall clear of range hood!
    _framed_art(bm_furn, (-398.15, 64.72, z0 + 1.95), (-397.55, 64.72, z0 + 1.95),
                (-397.55, 64.72, z0 + 2.55), (-398.15, 64.72, z0 + 2.55), (0, -1), MF_IRON, MF_CLOCK, uv_f)
    for ky in (57.2, 60.0, 62.8):
        add_ceiling_drum(bm_furn, -399.30, ky, zc, MF_CHROME, MF_GLOW, r=0.22)

    # --- (E) WALNUT STUDY / LIBRARY LOUNGE (North Wing West: X=-402.1..-391.4, Y=72.1..82.5) ---
    book_mis = [MF_BRED, MF_BGRN, MF_BNAV, MF_BTAN, MF_KBLUE]
    # Floor-to-ceiling walnut bookcases along South & East Library walls
    add_bookshelf(bm_furn, -395.20, 72.22, z0, 2.80, "N", MF_WALNUT, book_mis)
    add_bookshelf(bm_furn, -392.36, 73.80, z0, 2.20, "W", MF_WALNUT, book_mis)
    add_bookshelf(bm_furn, -392.36, 80.50, z0, 2.20, "W", MF_WALNUT, book_mis)
    # Large Oak Seminar Study Table w/ 6 Chairs & 4 Glowing Laptops!
    add_table(bm_furn, -396.80, 77.40, z0, 3.20, 1.30, 0.76, MF_WALNUT, MF_WALNUT)
    for kx in (-397.80, -396.80, -395.80):
        add_dining_chair(bm_furn, kx, 76.45, z0, "N", MF_WALNUT, MF_SCREAM)
        add_dining_chair(bm_furn, kx, 78.35, z0, "S", MF_WALNUT, MF_SCREAM)
    for lx, ly in [(-397.60, 77.05), (-396.00, 77.05), (-397.60, 77.75), (-396.00, 77.75)]:
        bm_box(bm_furn, lx - 0.16, lx + 0.16, ly - 0.11, ly + 0.11, z0 + 0.76, z0 + 0.78, MF_STEEL)
        bm_box(bm_furn, lx - 0.16, lx + 0.16, ly + 0.09, ly + 0.11, z0 + 0.78, z0 + 1.00, MF_STEEL)
        bm_uv_quad(bm_furn, (lx + 0.15, ly + 0.088, z0 + 0.79), (lx - 0.15, ly + 0.088, z0 + 0.79),
                   (lx - 0.15, ly + 0.088, z0 + 0.99), (lx + 0.15, ly + 0.088, z0 + 0.99), MF_LAP, uv_f)
    # Cozy reading corner (two leather/blue armchairs + framed Kappa Heritage Crest!)
    add_armchair(bm_furn, -400.60, 80.80, z0, "S", MF_SBLUE, MF_WALNUT)
    add_armchair(bm_furn, -400.60, 74.20, z0, "N", MF_SCREAM, MF_WALNUT)
    _framed_art(bm_furn, (-392.22, 74.00, z0 + 2.20), (-392.22, 73.10, z0 + 2.20),
                (-392.22, 73.10, z0 + 3.25), (-392.22, 74.00, z0 + 3.25), (-1, 0), MF_BRASS, MF_ART_L, uv_f)
    add_chandelier(bm_furn, -396.80, 77.40, zc, MF_BRASS, MF_GLOW, arms=6)

    # --- (F) HOUSE DIRECTOR SUITE (Central East South: X=-396.5..-391.3, Y=54.9..62.4) ---
    bm_uv_quad(bm_furn, (-395.90, 56.20, z0 + 0.008), (-392.10, 56.20, z0 + 0.008),
               (-392.10, 61.20, z0 + 0.008), (-395.90, 61.20, z0 + 0.008), MF_RUG_S, uv_f)
    add_bed(bm_furn, -395.10, 58.60, z0, "E", MF_MAHOG, MF_LINEN, MF_KLT, MF_LINEN, width=1.54, length=2.04)
    add_nightstand(bm_furn, -396.15, 57.30, z0, "E", MF_MAHOG, MF_BRASS, MF_GLOW)
    add_study_desk(bm_furn, -392.40, 61.60, z0, "S", MF_MAHOG, MF_STEEL, MF_LAP, MF_SCREAM, uv_f)
    add_armchair(bm_furn, -392.40, 56.60, z0, "W", MF_SBLUE, MF_MAHOG, MF_GOLD)
    add_wardrobe(bm_furn, -396.48, -395.88, 60.40, 61.90, z0, 2.08, "E", MF_MAHOG, MF_BRASS)
    _framed_art(bm_furn, (-396.50, 57.90, z0 + 1.35), (-396.50, 59.30, z0 + 1.35),
                (-396.50, 59.30, z0 + 2.35), (-396.50, 57.90, z0 + 2.35), (+1, 0), MF_BRASS, MF_ART_F, uv_f)
    add_ceiling_drum(bm_furn, -394.40, 58.90, zc, MF_BRASS, MF_GLOW, r=0.24)

    # --- (G) 1F 4-WALL SUBWAY-TILED ENCLOSED ADA GUEST RESTROOM (Central West North: X=-402.1..-396.7, Y=64.9..71.8) ---
    # 4-Wall White Subway Tile Wainscoting (Z = z0..z0+1.95 m, cleanly framing around both frosted West windows!)
    bm_box(bm_arch, -402.12, -396.68, 64.88, 64.91, z0, z0 + 1.95, MA_BTILE)   # South wall
    bm_box(bm_arch, -402.12, -396.68, 71.84, 71.87, z0, z0 + 1.95, MA_BTILE)   # North wall
    bm_box(bm_arch, -396.71, -396.68, 66.38, 71.86, z0, z0 + 1.95, MA_BTILE)   # East wall
    bm_box(bm_arch, -402.12, -402.09, 64.88, 65.44, z0, z0 + 1.95, MA_BTILE)   # West wall South pier
    bm_box(bm_arch, -402.12, -402.09, 66.96, 68.54, z0, z0 + 1.95, MA_BTILE)   # West wall Center pier
    bm_box(bm_arch, -402.12, -402.09, 70.06, 71.86, z0, z0 + 1.95, MA_BTILE)   # West wall North pier
    bm_box(bm_arch, -402.12, -402.09, 65.44, 70.06, z0, z0 + 0.78, MA_BTILE)   # Below West windows
    # Full floor-anchored ADA Toilet Stall in North-West corner (strictly NORTH of Y=69.3 window, wide open ajar door revealing toilet!)
    bm_box(bm_arch, -402.10, -400.05, 70.12, 70.18, z0 + 0.28, z0 + 2.02, MA_STALL)  # South stall panel
    bm_box(bm_arch, -400.09, -400.01, 70.10, 70.24, z0, z0 + 2.15, MA_STALL)         # South pilaster
    bm_box(bm_arch, -400.09, -400.01, 71.60, 71.84, z0, z0 + 2.15, MA_STALL)         # North pilaster
    bm_box(bm_arch, -400.10, -400.00, 70.10, 71.84, z0 + 2.12, z0 + 2.18, MA_STALL)  # Continuous headrail
    # Swung-open stall door tucked neatly along North wall so toilet + flushometer + grab bars + TP holder shine cleanly!
    bm_box(bm_arch, -400.04, -399.18, 71.64, 71.70, z0 + 0.28, z0 + 2.02, MA_STALL)
    add_toilet_fixture(bm_furn, -401.28, 70.95, z0, "E", MF_PORC, MF_CHROME)
    bm_box(bm_furn, -401.95, -400.55, 70.22, 70.26, z0 + 0.84, z0 + 0.88, MF_CHROME)  # Side ADA grab bar
    bm_box(bm_furn, -402.04, -402.00, 70.40, 71.48, z0 + 0.84, z0 + 0.88, MF_CHROME)  # Rear ADA grab bar
    bm_box(bm_furn, -400.75, -400.60, 70.20, 70.30, z0 + 0.62, z0 + 0.74, MF_CHROME)  # Toilet paper dispenser!
    # Twin Hollow Recessed Porcelain Vanity Sinks + Articulated Cabinet + Mirrors + Linear Brass Vanity Sconce!
    add_hollow_sink_vanity(bm_furn, -401.40, -398.10, 64.92, 65.58, z0, [-400.45, -399.05], "N",
                           MF_WHITE, MF_MARBLE, MF_PORC, MF_BRASS, MF_MIRROR)
    for vx0, vx1 in [(-401.30, -400.55), (-400.45, -399.80), (-399.70, -399.10), (-399.00, -398.20)]:
        bm_box(bm_furn, vx0, vx1, 65.58, 65.605, z0 + 0.12, z0 + 0.74, MF_WHITE)
        bm_box(bm_furn, 0.5*(vx0+vx1)-0.015, 0.5*(vx0+vx1)+0.015, 65.605, 65.63, z0 + 0.60, z0 + 0.66, MF_BRASS)
    for sx in (-400.80, -399.40):
        bm_cyl(bm_furn, sx, 65.10, z0 + 0.84, z0 + 0.98, 0.032, 0.028, 8, MF_BRASS)
    # Brushed-brass linear glowing vanity sconces above BOTH mirrors!
    for mx in (-400.45, -399.05):
        bm_box(bm_furn, mx - 0.30, mx + 0.30, 64.92, 64.98, z0 + 2.10, z0 + 2.18, MF_BRASS)
        bm_box(bm_furn, mx - 0.28, mx + 0.28, 64.98, 65.03, z0 + 2.11, z0 + 2.17, MF_GLOW)
    # Stainless wall towel dispenser & floor waste bin
    bm_box(bm_furn, -397.70, -397.35, 64.92, 65.06, z0 + 1.15, z0 + 1.55, MF_STEEL)
    bm_box(bm_furn, -397.70, -397.30, 64.98, 65.38, z0, z0 + 0.56, MF_STEEL)
    add_ceiling_drum(bm_furn, -399.60, 68.40, zc, MF_BRASS, MF_GLOW, r=0.24)
    add_ceiling_drum(bm_furn, -399.60, 66.20, zc, MF_BRASS, MF_GLOW, r=0.20)

    # 6. Native Cycles Invisible AREA Lights lighting EVERY 1F room cleanly (0 camera/glossy/transmission visibility!)
    warm = (1.0, 0.94, 0.84)
    cool_w = (0.98, 0.97, 0.94)
    f1_lights = [
        ("L_F1_Foyer",     (-393.8, 66.2, zc - 0.16), (-393.8, 66.2, z0), 260, 1.8, 2.2, warm),
        ("L_F1_Parlor_W",  (-386.9, 77.6, zc - 0.16), (-386.9, 77.6, z0), 340, 2.6, 2.6, warm),
        ("L_F1_Parlor_E",  (-382.2, 77.5, zc - 0.16), (-382.2, 77.5, z0), 260, 2.0, 2.2, warm),
        ("L_F1_Dining_W",  (-399.4, 49.4, zc - 0.16), (-399.4, 49.4, z0), 280, 2.2, 3.2, warm),
        ("L_F1_Dining_C",  (-394.2, 49.4, zc - 0.16), (-394.2, 49.4, z0), 280, 2.2, 3.2, warm),
        ("L_F1_Dining_E",  (-388.9, 49.4, zc - 0.16), (-388.9, 49.4, z0), 280, 2.2, 3.2, warm),
        ("L_F1_Kitchen",   (-399.3, 60.0, zc - 0.16), (-399.3, 60.0, z0), 320, 2.4, 4.0, cool_w),
        ("L_F1_Library",   (-396.8, 77.4, zc - 0.16), (-396.8, 77.4, z0), 300, 2.8, 2.8, warm),
        ("L_F1_HDSuite",   (-393.9, 58.6, zc - 0.16), (-393.9, 58.6, z0), 200, 1.8, 2.2, warm),
        ("L_F1_Restroom",  (-399.4, 68.0, zc - 0.16), (-399.4, 68.0, z0), 260, 2.0, 2.6, cool_w),
    ]
    for nm, loc, tgt, en, sx, sy, col in f1_lights:
        add_area_light(nm, loc, tgt, en, sx, sy, col, coll, root)

    o_arch = finish_mesh(bm_arch, "KKG_Interior_F1_Arch", arch_mats, coll, root, uv_scale=0.5)
    o_furn = finish_mesh(bm_furn, "KKG_Interior_F1_Furn", furn_mats, coll, root, uv_scale=0.5)
    return [o_arch, o_furn]
