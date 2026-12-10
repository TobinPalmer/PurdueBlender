"""Level 2 (Hallway, Study Library, 4 Furnished Brother Bedrooms, 2F Bath) & Level 3 (Chapter Room & Rec Lounge) for Beta Sigma Psi."""
from bsp_core import (
    GAP, Z_L2_FLR, Z_L2_CEIL, Z_L3_FLR,
    MeshBuilder, add_wall_u, add_wall_v, add_spined_chair, add_sofa, add_invisible_area_light,
)
from bsp_int_l1 import _add_drum, _add_troffer, _add_door_casing_u, _add_door_casing_v, add_bsp_restroom


def _add_bookcase(mb: MeshBuilder, u0, u1, v0, v1, zf, mats, seed=1):
    mb.add_box(u0, u1, v0, v1, zf + GAP, zf + 0.08, mats["walnut"])
    mb.add_box(u0, u1, v0, v1, zf + 2.08, zf + 2.14, mats["walnut"])
    mb.add_box(u0, u1, v0, v0 + 0.04, zf + 0.084, zf + 2.076, mats["oak"])
    mb.add_box(u0, u1, v1 - 0.04, v1, zf + 0.084, zf + 2.076, mats["oak"])
    bcols = [mats["fabric_red"], mats["fabric_navy"], mats["brass"], mats["evergreen_dk"], mats["walnut"]]
    for sh in range(5):
        zs = zf + 0.10 + sh * 0.39
        if sh > 0:
            mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.044, v1 - 0.044, zs - 0.024, zs, mats["oak"])
        n_b = max(3, int((v1 - v0 - 0.14) / 0.14))
        for k in range(n_b):
            bv0 = v0 + 0.07 + k * 0.13
            if bv0 + 0.10 > v1 - 0.06: break
            bh = 0.23 + 0.05 * ((k + sh + seed) % 3)
            mb.add_box(u0 + 0.06, u1 - 0.06, bv0, bv0 + 0.10, zs + GAP, zs + bh, bcols[(k + sh + seed) % len(bcols)])


def _add_bed(mb: MeshBuilder, u0, u1, v0, v1, zf, mats):
    """Sculpted oak fraternity bed w/ headboard, footboard, white mattress, cardinal quilt & twin pillows!"""
    for lu in (u0 + 0.06, u1 - 0.06):
        for lv in (v0 + 0.06, v1 - 0.06):
            mb.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, zf + GAP, zf + 0.316, mats["oak"])
    mb.add_box(u0 + 0.02, u0 + 0.08, v0 + 0.02, v1 - 0.02, zf + 0.32, zf + 1.05, mats["oak"])  # Headboard at u0
    mb.add_box(u0 + 0.084, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf + 0.32, zf + 0.42, mats["oak"])
    mb.add_bevel_box(u0 + 0.09, u1 - 0.04, v0 + 0.04, v1 - 0.04, zf + 0.424, zf + 0.62, mats["bed_white"], 0.03)
    mb.add_bevel_box(u0 + 0.56, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + 0.624, zf + 0.69, mats["fabric_red"], 0.025)
    mb.add_bevel_box(u0 + 0.14, u0 + 0.48, v0 + 0.12, v1 - 0.12, zf + 0.624, zf + 0.74, mats["bed_white"], 0.035)


def _add_study_desk(mb: MeshBuilder, cu, cv, zf, face_south: bool, mats):
    mb.add_box(cu - 0.75, cu + 0.75, cv - 0.38, cv + 0.38, zf + 0.72, zf + 0.77, mats["oak"])
    mb.add_box(cu - 0.72, cu - 0.32, cv - 0.34, cv + 0.34, zf + GAP, zf + 0.716, mats["walnut"])
    mb.add_box(cu + 0.56, cu + 0.72, cv - 0.34, cv + 0.34, zf + GAP, zf + 0.716, mats["walnut"])
    mv = (cv + 0.16) if face_south else (cv - 0.16)
    mb.add_cyl_z(cu, mv, zf + 0.774, zf + 0.92, 0.024, mats["iron_black"], segs=8)
    mb.add_box(cu - 0.36, cu + 0.36, mv - 0.022, mv + 0.022, zf + 0.924, zf + 1.38, mats["iron_black"])
    if face_south:
        mb.add_quad((cu - 0.33, mv - 0.026, zf + 0.95), (cu + 0.33, mv - 0.026, zf + 0.95),
                    (cu + 0.33, mv - 0.026, zf + 1.35), (cu - 0.33, mv - 0.026, zf + 1.35), mats["tex_monitor"])
    else:
        mb.add_quad((cu + 0.33, mv + 0.026, zf + 0.95), (cu - 0.33, mv + 0.026, zf + 0.95),
                    (cu - 0.33, mv + 0.026, zf + 1.35), (cu + 0.33, mv + 0.026, zf + 1.35), mats["tex_monitor"])
    add_spined_chair(mb, cu, cv - 0.78 if face_south else cv + 0.78, zf, 0.0 if face_south else 180.0, mats["fabric_navy"], mats["chrome"])


def build_int_upper(coll, root_obj, mats):
    mb_w = MeshBuilder("BSP_Int_Upper_Walls")
    mb_f = MeshBuilder("BSP_Int_Upper_Furn")

    # =========================================================================
    # 1. LEVEL 2 EXTERIOR DRYWALL LINERS (Exact-fit to ALL 2F windows -> ZERO raw brick indoors!)
    # =========================================================================
    zf2, zc2 = Z_L2_FLR, Z_L2_CEIL
    add_wall_v(mb_w, +10.175, +10.196, -9.68, -0.66, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(-8.45, -7.25, 4.15, 5.55), (-3.15, -1.95, 4.15, 5.55)])
    add_wall_u(mb_w, -0.676, -0.654, +4.48, +10.17, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(+7.4, +8.6, 4.15, 5.55)])
    add_wall_v(mb_w, +4.475, +4.496, -0.65, +10.96, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(+1.10, +2.30, 4.15, 5.50), (+4.55, +5.75, 4.15, 5.50), (+8.25, +9.45, 4.15, 5.50)])
    add_wall_u(mb_w, +10.954, +10.976, -10.22, +4.47, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(-5.4, -4.2, 4.15, 5.50), (-1.4, -0.2, 4.15, 5.50), (+2.2, +3.4, 4.15, 5.50)])
    add_wall_v(mb_w, -10.246, -10.224, -9.68, +10.95, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(-7.6, -6.4, 4.15, 5.50), (-3.0, -1.8, 4.15, 5.50), (+2.4, +3.6, 4.15, 5.50), (+7.2, +8.4, 4.15, 5.50)])
    add_wall_u(mb_w, -9.696, -9.674, -10.22, +10.17, zf2 + GAP, zc2 - 0.026, mats["drywall"],
               openings=[(-8.0, -6.8, 4.15, 5.50), (-2.0, +1.0, 3.32, 6.15), (+2.8, +4.0, 4.15, 5.50), (+6.8, +8.0, 4.15, 5.50)])
    # Finished L2 South Bumpout Alcove Drywall, Oak Floor & Ceiling (strictly inset v=-11.03..-10.004 -> 0 brick overlap!)
    mb_w.add_box(-2.07, +1.07, -11.03, -10.004, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])
    mb_w.add_box(-1.99, +0.99, -10.00, -9.696, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])
    mb_w.add_box(-2.07, +1.07, -11.03, -10.004, zc2 - 0.056, zc2 - 0.036, mats["ceil_white"])
    mb_w.add_box(-1.99, +0.99, -10.00, -9.696, zc2 - 0.056, zc2 - 0.036, mats["ceil_white"])
    add_wall_u(mb_w, -11.046, -11.024, -2.07, +1.07, zf2 + 0.018, zc2 - 0.060, mats["drywall"], openings=[(-1.1, +0.1, 4.15, 5.50)])
    add_wall_v(mb_w, -2.096, -2.074, -11.02, -10.006, zf2 + 0.018, zc2 - 0.060, mats["drywall"])
    add_wall_v(mb_w, +1.074, +1.096, -11.02, -10.006, zf2 + 0.018, zc2 - 0.060, mats["drywall"])
    # Level 2 Ceiling Plaster (monolithic SE Library sheet -> 0 ceiling seam in int_08!)
    mb_w.add_box(-10.21, +1.36, -9.66, -0.68, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    mb_w.add_box(+1.38, +10.16, -9.66, -0.68, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    mb_w.add_box(-10.21, -4.52, -0.68 + GAP, +10.94, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    mb_w.add_box(-4.52 + GAP, +4.46, -0.68 + GAP, +4.18, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    mb_w.add_box(-4.52 + GAP, +4.46, +6.82, +10.94, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    mb_w.add_box(-1.38, +4.46, +4.20, +6.80, zc2 - 0.024, zc2 - GAP, mats["ceil_white"])
    # Sealed inter-floor stairwell rim fascia around L2->L3 opening (Z=6.18..6.34)
    mb_w.add_box(-4.52, -4.48, +4.20, +6.80, Z_L2_CEIL, Z_L3_FLR, mats["drywall"])
    mb_w.add_box(-1.42, -1.38, +4.20, +6.80, Z_L2_CEIL, Z_L3_FLR, mats["drywall"])
    mb_w.add_box(-4.476, -1.424, +4.18, +4.22, Z_L2_CEIL, Z_L3_FLR, mats["drywall"])
    mb_w.add_box(-4.476, -1.424, +6.78, +6.82, Z_L2_CEIL, Z_L3_FLR, mats["drywall"])

    # Level 2 Strip Hardwood Floors (strictly avoiding L1->L2 open stair shaft u=+0.58..+4.12, v=+4.18..+7.02!)
    mb_w.add_box(-10.21, +0.58, -9.66, +10.94, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])
    mb_w.add_box(+0.58 + GAP, +4.46, -9.66, +4.18, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])
    mb_w.add_box(+0.58 + GAP, +4.46, +7.02, +10.94, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])
    mb_w.add_box(+4.48 + GAP, +10.16, -9.66, -0.68, zf2 + GAP, zf2 + 0.014, mats["oak_floor"])

    # L2 Interior Partitions dividing SE Study Library, Central Hall, 4 Bedrooms & 2F Multi-Sink Brothers' Bath!
    add_wall_v(mb_w, +1.20, +1.38, -9.66, -0.68, zf2 + 0.018, zc2 - 0.026, mats["drywall"],
               openings=[(-4.05, -2.85, zf2, zf2 + 2.28)])  # Library West wall (strictly North of v=-4.20 bedroom wall!)
    _add_door_casing_v(mb_w, +1.38, -4.05, -2.85, zf2, zf2 + 2.28, True, mats)
    _add_door_casing_v(mb_w, +1.20, -4.05, -2.85, zf2, zf2 + 2.28, False, mats)
    add_wall_u(mb_w, -4.38, -4.20, -10.21, +1.18, zf2 + 0.018, zc2 - 0.026, mats["drywall"],
               openings=[(-7.2, -6.0, zf2, zf2 + 2.22), (-1.4, -0.2, zf2, zf2 + 2.22)])  # South Bedrooms North wall
    add_wall_v(mb_w, -3.58, -3.40, -9.66, -4.40, zf2 + 0.018, zc2 - 0.026, mats["drywall"])  # Between SW & SC Bedrooms
    add_wall_v(mb_w, -4.64, -4.46, -0.35, +10.94, zf2 + 0.018, zc2 - 0.026, mats["drywall"],
               openings=[(+7.2, +8.4, zf2, zf2 + 2.22)])  # West wall of L2 Hallway (Bath + NW Bed)
    add_wall_u(mb_w, +5.42, +5.60, -10.21, -4.66, zf2 + 0.018, zc2 - 0.026, mats["drywall"])  # Between 2F Bath & NW Bed
    add_wall_u(mb_w, -0.52, -0.34, -10.21, -4.66, zf2 + 0.018, zc2 - 0.026, mats["drywall"],
               openings=[(-6.2, -5.0, zf2, zf2 + 2.22)])  # 2F Bath South wall w/ entry door!
    add_wall_u(mb_w, +7.04, +7.22, +0.58, +4.46, zf2 + 0.018, zc2 - 0.026, mats["drywall"],
               openings=[(+1.8, +3.0, zf2, zf2 + 2.22)])  # NE Bedroom South wall

    # Grounded Oak L2 Stairwell Guardrail enclosing South & East open edges (North edge sealed by NE Bedroom wall v=+7.04!)
    for gu, gv in ((+0.58, +4.12), (+4.16, +4.12), (+4.16, +6.98)):
        mb_f.add_box(gu - 0.045, gu + 0.045, gv - 0.045, gv + 0.045, zf2 + 0.018, zf2 + 1.06, mats["oak"])
    mb_f.add_box(+0.63, +4.11, +4.085, +4.155, zf2 + 0.98, zf2 + 1.04, mats["oak"])
    for pu in [+1.05 + k * 0.45 for k in range(7)]:
        mb_f.add_cyl_z(pu, +4.12, zf2 + 0.018, zf2 + 0.976, 0.015, mats["iron_black"], segs=8)
    mb_f.add_box(+4.125, +4.195, +4.17, +6.93, zf2 + 0.98, zf2 + 1.04, mats["oak"])
    for pv in [+4.65 + k * 0.45 for k in range(5)]:
        mb_f.add_cyl_z(+4.16, pv, zf2 + 0.018, zf2 + 0.976, 0.015, mats["iron_black"], segs=8)
    # L2 -> L3 Oak Staircase w/ Grounded Newels, Matte-Black Balusters & Walnut Stringers (ZERO floating rails in int_10!)
    for st in range(13):
        zs = zf2 + 0.04 + st * 0.225
        us = -1.55 - st * 0.205
        mb_f.add_box(us - 0.195, us, +4.45, +6.55, zs, zs + 0.045, mats["oak"])
        mb_f.add_box(us - 0.04, us, +4.45, +6.55, max(zf2 + 0.02, zs - 0.175), zs - GAP, mats["trim_white"])
        if st % 2 == 0:
            mb_f.add_cyl_z(us - 0.095, +4.52, zs + 0.05, zs + 0.86, 0.015, mats["iron_black"], segs=8)
            mb_f.add_cyl_z(us - 0.095, +6.48, zs + 0.05, zs + 0.86, 0.015, mats["iron_black"], segs=8)
    for ny in (+4.52, +6.48):
        mb_f.add_box(-1.51, -1.43, ny - 0.042, ny + 0.042, zf2 + 0.018, zf2 + 1.04, mats["oak"])
    mb_f.add_beam((-1.58, +4.52, zf2 + 1.00), (-4.32, +4.52, Z_L3_FLR + 0.98), 0.052, 0.046, mats["oak"])
    mb_f.add_beam((-1.58, +6.48, zf2 + 1.00), (-4.32, +6.48, Z_L3_FLR + 0.98), 0.052, 0.046, mats["oak"])
    mb_f.add_beam((-1.48, +4.38, zf2 + 0.08), (-4.30, +4.38, Z_L3_FLR - 0.14), 0.055, 0.14, mats["walnut"])
    mb_f.add_beam((-1.48, +6.62, zf2 + 0.08), (-4.30, +6.62, Z_L3_FLR - 0.14), 0.055, 0.14, mats["walnut"])
    # Ceiling-Mounted Glowing Red EXIT Sign in L2 Hallway (twin dark-iron ceiling stems -> 0 floating!)
    mb_f.add_box(-0.85, -0.15, +1.50, +1.56, zf2 + 2.38, zf2 + 2.66, mats["iron_black"])
    for su in (-0.72, -0.28):
        mb_f.add_cyl_z(su, +1.53, zf2 + 2.664, zc2 - 0.028, 0.012, mats["iron_black"], segs=8)
    mb_f.add_quad((-0.80, +1.495, zf2 + 2.41), (-0.20, +1.495, zf2 + 2.41),
                  (-0.20, +1.495, zf2 + 2.63), (-0.80, +1.495, zf2 + 2.63), mats["tex_exit"])

    # =========================================================================
    # 2. L2 SE BETA CHAPTER STUDY LIBRARY (u=+1.40..+10.17, v=-9.66..-0.68, int_08!)
    # =========================================================================
    mb_f.add_box(+3.20, +8.60, -8.20, -2.20, zf2 + 0.018, zf2 + 0.028, mats["carpet_slate"])
    mb_w.add_box(+1.40, +10.16, -9.67, -9.645, zf2 + 0.018, zf2 + 0.13, mats["trim_white"])
    mb_w.add_box(+10.145, +10.17, -9.64, -0.72, zf2 + 0.018, zf2 + 0.13, mats["trim_white"])
    # Central 6-Seat Oak Study Table w/ Spined Chairs, Open Laptops & Brass Study Lamps!
    mb_f.add_box(+4.60, +7.20, -7.20, -3.20, zf2 + 0.72, zf2 + 0.78, mats["oak"])
    for lu in (+4.90, +6.90):
        for lv in (-6.80, -3.60):
            mb_f.add_cyl_z(lu, lv, zf2 + 0.032, zf2 + 0.716, 0.045, mats["walnut"], segs=8)
    for sv in (-6.30, -5.20, -4.10):
        add_spined_chair(mb_f, +4.08, sv, zf2 + 0.032, -90.0, mats["fabric_red"], mats["chrome"])
        add_spined_chair(mb_f, +7.72, sv, zf2 + 0.032, +90.0, mats["fabric_red"], mats["chrome"])
    for lu, lv in ((+5.20, -6.20), (+6.60, -4.20)):
        mb_f.add_box(lu - 0.18, lu + 0.18, lv - 0.13, lv + 0.13, zf2 + 0.784, zf2 + 0.802, mats["iron_black"])
        mb_f.add_box(lu - 0.18, lu + 0.18, lv + 0.11, lv + 0.13, zf2 + 0.806, zf2 + 1.01, mats["iron_black"])
        mb_f.add_quad((lu - 0.16, lv + 0.106, zf2 + 0.82), (lu + 0.16, lv + 0.106, zf2 + 0.82),
                      (lu + 0.16, lv + 0.106, zf2 + 0.99), (lu - 0.16, lv + 0.106, zf2 + 0.99), mats["tex_monitor"])
    # Center Brass Banker's Study Lamp & Engineering Textbooks on Study Table!
    mb_f.add_cyl_z(+5.90, -5.20, zf2 + 0.784, zf2 + 0.82, 0.09, mats["brass"], segs=12)
    mb_f.add_cyl_z(+5.90, -5.20, zf2 + 0.824, zf2 + 1.12, 0.015, mats["brass"], segs=8)
    mb_f.add_box(+5.76, +6.04, -5.32, -5.08, zf2 + 1.124, zf2 + 1.24, mats["evergreen_dk"])
    mb_f.add_box(+5.30, +5.62, -4.70, -4.44, zf2 + 0.784, zf2 + 0.825, mats["fabric_navy"])
    mb_f.add_box(+5.34, +5.58, -4.67, -4.47, zf2 + 0.829, zf2 + 0.865, mats["fabric_red"])
    # Stocked Floor-to-Ceiling Oak Bookcases + Framed "PER ASPERA AD ASTRA" Motto & Study Schedule Whiteboard!
    _add_bookcase(mb_f, +1.42, +1.86, -8.80, -4.55, zf2 + 0.018, mats, seed=5)
    mb_f.add_box(+1.39, +1.46, -2.65, -0.85, zf2 + 1.25, zf2 + 2.35, mats["walnut"])
    mb_f.add_quad((+1.466, -2.58, zf2 + 1.32), (+1.466, -0.92, zf2 + 1.32),
                  (+1.466, -0.92, zf2 + 2.28), (+1.466, -2.58, zf2 + 2.28), mats["tex_motto"])
    mb_f.add_box(+3.80, +7.40, -0.75, -0.68, zf2 + 1.15, zf2 + 2.40, mats["walnut"])
    mb_f.add_quad((+3.88, -0.756, zf2 + 1.22), (+7.32, -0.756, zf2 + 1.22),
                  (+7.32, -0.756, zf2 + 2.33), (+3.88, -0.756, zf2 + 2.33), mats["tex_study_board"])
    for lu in (+4.5, +7.5):
        for lv in (-7.2, -3.2):
            _add_troffer(mb_f, lu, lv, zc2, mats)

    # =========================================================================
    # 3. 4 FURNISHED 2-MAN BROTHER STUDY-BEDROOMS (int_09, int_10!) & 2F MULTI-SINK BATH (int_11!)
    # =========================================================================
    # SW Showcase Brother Bedroom (u=-10.21..-3.60, v=-9.66..-4.40, int_09!) w/ Woven Rug, Walnut Nightstand & Purdue Pennant!
    mb_f.add_box(-8.60, -5.60, -8.50, -5.70, zf2 + 0.018, zf2 + 0.026, mats["carpet_slate"])
    _add_bed(mb_f, -9.95, -7.85, -9.20, -7.80, zf2 + 0.030, mats)
    _add_bed(mb_f, -9.95, -7.85, -6.40, -5.00, zf2 + 0.030, mats)
    # Walnut Nightstand & Compact Brass Lamp cleanly between the beds strictly below West window sill (z_top=4.04 < 4.15!)
    mb_f.add_box(-9.90, -9.38, -7.45, -6.75, zf2 + 0.018, zf2 + 0.56, mats["walnut"])
    mb_f.add_box(-9.92, -9.36, -7.48, -6.72, zf2 + 0.564, zf2 + 0.60, mats["oak"])
    mb_f.add_cyl_z(-9.64, -7.10, zf2 + 0.604, zf2 + 0.70, 0.055, mats["brass"], segs=12)
    mb_f.add_cyl_z(-9.64, -7.10, zf2 + 0.704, zf2 + 0.80, 0.10, mats["led_warm"], segs=12, r_top=0.075)
    _add_study_desk(mb_f, -5.20, -5.00, zf2 + 0.018, True, mats)
    _add_study_desk(mb_f, -5.20, -8.80, zf2 + 0.018, False, mats)
    # Framed Purdue Boilermakers Pennant centered cleanly on solid North Bedroom Wall (u=-9.60..-7.60, 40 cm clear of doorway!)
    mb_f.add_box(-9.60, -7.60, -4.46, -4.40, zf2 + 1.35, zf2 + 2.15, mats["brass"])
    mb_f.add_quad((-9.54, -4.466, zf2 + 1.40), (-7.66, -4.466, zf2 + 1.40),
                  (-7.66, -4.466, zf2 + 2.10), (-9.54, -4.466, zf2 + 2.10), mats["tex_pennant"])
    _add_drum(mb_f, -6.90, -7.00, zc2 - 0.026, mats, r=0.25)
    # South-Center Brother Bedroom (u=-3.38..+1.18, v=-9.66..-4.40)
    _add_bed(mb_f, -3.15, -1.05, -9.15, -7.75, zf2 + 0.018, mats)
    _add_study_desk(mb_f, -0.30, -5.10, zf2 + 0.018, True, mats)
    _add_drum(mb_f, -1.10, -7.00, zc2 - 0.026, mats, r=0.25)
    # NW Brother Bedroom (u=-10.21..-4.66, v=+5.62..+10.94, int_10!)
    _add_bed(mb_f, -9.95, -7.85, +6.20, +7.60, zf2 + 0.018, mats)
    _add_bed(mb_f, -9.95, -7.85, +9.10, +10.50, zf2 + 0.018, mats)
    _add_study_desk(mb_f, -6.10, +10.20, zf2 + 0.018, True, mats)
    _add_drum(mb_f, -7.40, +8.30, zc2 - 0.026, mats, r=0.25)
    # NE Brother Bedroom (u=+0.60..+4.46, v=+7.24..+10.94)
    _add_bed(mb_f, +0.85, +2.95, +9.15, +10.55, zf2 + 0.018, mats)
    _add_study_desk(mb_f, +2.80, +7.75, zf2 + 0.018, False, mats)
    _add_drum(mb_f, +2.50, +9.10, zc2 - 0.026, mats, r=0.25)
    # 2F 4-Wall Subway-Tiled 3-Sink Brothers' Bathroom w/ Enclosed Privacy Toilet Stall (u=-10.21..-4.66, v=-0.34..+5.40, int_11!)
    add_bsp_restroom(mb_w, mb_f, -10.21, -4.66, -0.34, +5.40, zf2 + 0.016, zc2, mats, n_sinks=3,
                     win_ops_w=[(+2.4, +3.6, 4.15, 5.50)], door_s=[(-6.2, -5.0, zf2, zf2 + 2.22)], add_stall=True)

    # =========================================================================
    # 4. LEVEL 3 ATTIC CHAPTER ROOM & BROTHERHOOD REC LOUNGE (u=-6.15..+0.35, v=-7.60..+8.40, int_12!)
    # =========================================================================
    zf3, zc3 = Z_L3_FLR, 8.62
    # Cleanly inset inside pitched N-S gable roof (roof height at u=-6.15 & +0.35 is 8.75 m -> ZERO exterior poke!)
    mb_w.add_box(-6.14, +0.34, -7.60, +4.16, zf3 + GAP, zf3 + 0.014, mats["carpet_slate"])
    mb_w.add_box(-6.14, -4.54, +4.18, +6.84, zf3 + GAP, zf3 + 0.014, mats["carpet_slate"])
    mb_w.add_box(-1.36, +0.34, +4.18, +6.84, zf3 + GAP, zf3 + 0.014, mats["carpet_slate"])
    mb_w.add_box(-6.14, +0.34, +6.84, +8.40, zf3 + GAP, zf3 + 0.014, mats["carpet_slate"])
    add_wall_v(mb_w, -6.20, -6.14, -7.60, +8.40, zf3 + GAP, zc3 - 0.02, mats["drywall"])
    add_wall_v(mb_w, +0.34, +0.40, -7.60, +8.40, zf3 + GAP, zc3 - 0.02, mats["drywall"])
    add_wall_u(mb_w, -7.66, -7.60, -6.20, +0.40, zf3 + GAP, zc3 - 0.02, mats["drywall"])
    add_wall_u(mb_w, +8.40, +8.46, -6.20, +0.40, zf3 + GAP, zc3 - 0.02, mats["drywall"])
    mb_w.add_box(-6.20, +0.40, -7.66, +8.46, zc3 - 0.018, zc3 + 0.02, mats["ceil_white"])
    # Grounded 3-Side L3 Stairwell Guardrail around L2->L3 opening (u=-4.52..-1.38, v=+4.18..+6.82)
    for gv in (+4.14, +6.86):
        mb_f.add_box(-4.52, -1.38, gv - 0.035, gv + 0.035, zf3 + 0.96, zf3 + 1.02, mats["oak"])
        for pu in [-4.40 + k * 0.56 for k in range(6)]:
            mb_f.add_cyl_z(pu, gv, zf3 + 0.018, zf3 + 0.956, 0.015, mats["iron_black"], segs=8)
    mb_f.add_box(-1.41, -1.35, +4.18, +6.82, zf3 + 0.96, zf3 + 1.02, mats["oak"])
    # South Formal Chapter Meeting Room: Oak Ceremonial Podium + Giant Cardinal & Gold "Β Σ Ψ" Chapter Banner + Benches!
    mb_f.add_box(-4.80, -1.00, -7.58, -7.52, zf3 + 0.85, zf3 + 2.15, mats["brass"])
    mb_f.add_quad((-1.06, -7.514, zf3 + 0.91), (-4.74, -7.514, zf3 + 0.91),
                  (-4.74, -7.514, zf3 + 2.09), (-1.06, -7.514, zf3 + 2.09), mats["tex_chapter_ban"])
    mb_f.add_box(-3.35, -2.45, -6.40, -5.80, zf3 + 0.018, zf3 + 1.12, mats["walnut"])
    mb_f.add_box(-3.42, -2.38, -6.48, -5.72, zf3 + 1.124, zf3 + 1.18, mats["oak"])
    for bv in (-4.40, -3.10, -1.80):
        mb_f.add_box(-5.30, -0.50, bv - 0.22, bv + 0.22, zf3 + 0.44, zf3 + 0.49, mats["oak"])
        for lu in (-4.90, -2.90, -0.90):
            mb_f.add_box(lu - 0.04, lu + 0.04, bv - 0.18, bv + 0.18, zf3 + 0.018, zf3 + 0.436, mats["walnut"])
    # North Rec Lounge: Walnut & Emerald-Felt Billiard Table w/ 6 Pockets, Racked Balls, Pool Cues + Cardinal Sofa & Art!
    mb_f.add_box(-4.20, -1.60, +0.40, +3.00, zf3 + 0.72, zf3 + 0.82, mats["walnut"])
    mb_f.add_box(-4.04, -1.76, +0.56, +2.84, zf3 + 0.824, zf3 + 0.84, mats["felt_green"])
    for pu in (-4.04, -1.76):
        for pv in (+0.56, +1.70, +2.84):
            mb_f.add_cyl_z(pu, pv, zf3 + 0.842, zf3 + 0.848, 0.065, mats["iron_black"], segs=12)
    # Triangle Rack of 10 Glossy Spherical Billiard Balls + White Cue Ball + 2 Tapered Wood Cue Sticks!
    b_mats = [mats["brass"], mats["fabric_red"], mats["fabric_navy"], mats["iron_black"], mats["evergreen_dk"]]
    idx = 0
    for row in range(4):
        for col in range(row + 1):
            bu = -2.90 + (col - row * 0.5) * 0.072
            bv = +1.12 + row * 0.064
            mb_f.add_sphere(bu, bv, zf3 + 0.873, 0.029, b_mats[idx % len(b_mats)])
            idx += 1
    mb_f.add_sphere(-2.90, +2.25, zf3 + 0.873, 0.029, mats["porcelain"])
    mb_f.add_cyl_v(-1.68, +0.90, +2.35, zf3 + 0.845, 0.012, mats["oak"], segs=8)
    mb_f.add_cyl_v(-4.12, +1.00, +2.45, zf3 + 0.845, 0.012, mats["oak"], segs=8)
    for lu in (-4.05, -1.75):
        for lv in (+0.55, +2.85):
            mb_f.add_cyl_z(lu, lv, zf3 + 0.018, zf3 + 0.716, 0.065, mats["walnut"], segs=10)
    add_sofa(mb_f, -5.80, -4.85, +0.40, +3.20, zf3 + 0.018, "+u", mats["fabric_red"], mats["walnut"], mats["brass"])
    # Framed Wabash Valley Autumn Art on East L3 Rec Lounge Wall (u=+0.34, facing -u: +v is LEFT!)
    mb_f.add_box(+0.28, +0.336, +0.60, +2.60, zf3 + 0.95, zf3 + 2.05, mats["walnut"])
    mb_f.add_quad((+0.274, +2.53, zf3 + 1.02), (+0.274, +0.67, zf3 + 1.02),
                  (+0.274, +0.67, zf3 + 1.98), (+0.274, +2.53, zf3 + 1.98), mats["tex_wabash_art"])
    for lv in (-5.0, -1.8, +1.8, +7.5):
        _add_drum(mb_f, -2.90, lv, zc3 - 0.022, mats, r=0.26)

    # Invisible Native Cycles AREA Lights for ALL Level 2 & Level 3 Spaces!
    for nm, u, v, z, sx, sy, en, col in [
        ("BSP_Lt_L2_Lib",    +5.8, -5.2, zc2 - 0.18, 5.5, 6.0, 460.0, (1.00, 0.96, 0.88)),
        ("BSP_Lt_L2_Hall",   -0.5, +1.5, zc2 - 0.18, 3.5, 6.5, 340.0, (1.00, 0.96, 0.90)),
        ("BSP_Lt_L2_BedSW",  -6.9, -7.0, zc2 - 0.18, 4.5, 3.8, 340.0, (1.00, 0.95, 0.88)),
        ("BSP_Lt_L2_BedSC",  -1.1, -7.0, zc2 - 0.18, 3.2, 3.8, 300.0, (1.00, 0.95, 0.88)),
        ("BSP_Lt_L2_BedNW",  -7.4, +8.3, zc2 - 0.18, 4.2, 3.8, 320.0, (1.00, 0.95, 0.88)),
        ("BSP_Lt_L2_BedNE",  +2.5, +9.1, zc2 - 0.18, 3.0, 2.8, 280.0, (1.00, 0.95, 0.88)),
        ("BSP_Lt_L2_Bath",   -7.4, +2.5, zc2 - 0.18, 4.0, 4.2, 210.0, (0.98, 0.98, 1.00)),
        ("BSP_Lt_L3_Chap",   -2.9, -3.5, zc3 - 0.18, 4.5, 6.5, 420.0, (1.00, 0.95, 0.86)),
        ("BSP_Lt_L3_Rec",    -2.9, +1.8, zc3 - 0.18, 4.5, 4.5, 380.0, (1.00, 0.96, 0.88)),
    ]:
        add_invisible_area_light(nm, coll, root_obj, u, v, z, sx, sy, en, col)

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f)]
