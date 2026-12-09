"""Level 2 walkable sorority bedroom suites, showcase L2 communal bathroom & L3 attic gable lofts."""
from dz_core import (
    GAP, Z_L2_FLR, Z_L2_CEIL, Z_L3_FLR,
    MeshBuilder, add_wall_u, add_wall_v, add_swivel_chair, add_curved_chair, add_invisible_area_light,
)
from dz_int_l1 import _add_door_casing_u, _add_door_casing_v, _add_chandelier, _add_sofa


def _add_bed(mb: MeshBuilder, u0, u1, v0, v1, z_flr, head_side, mat_quilt, mat_throw, mats):
    """Grounded sorority platform bed w/ 4 walnut legs, grounded headboard, duvet, throw & pillows (0/0 SAT!)."""
    for lu in (u0 + 0.08, u1 - 0.08):
        for lv in (v0 + 0.08, v1 - 0.08):
            mb.add_box(lu - 0.035, lu + 0.035, lv - 0.035, lv + 0.035, z_flr + 0.004, z_flr + 0.14, mats["walnut"])
    mb.add_box(u0, u1, v0, v1, z_flr + 0.145, z_flr + 0.34, mats["trim_white"])
    mb.add_bevel_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z_flr + 0.345, z_flr + 0.56, mat_quilt, 0.03)
    if head_side == "W":
        mb.add_box(u0 - 0.06, u0 - GAP, v0, v1, z_flr + 0.004, z_flr + 1.08, mats["oak"])
        mb.add_bevel_box(u0 + 0.08, u0 + 0.44, v0 + 0.12, v1 - 0.12, z_flr + 0.564, z_flr + 0.70, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u1 - 0.55, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_flr + 0.564, z_flr + 0.61, mat_throw, 0.015)
    elif head_side == "E":
        mb.add_box(u1 + GAP, u1 + 0.06, v0, v1, z_flr + 0.004, z_flr + 1.08, mats["oak"])
        mb.add_bevel_box(u1 - 0.44, u1 - 0.08, v0 + 0.12, v1 - 0.12, z_flr + 0.564, z_flr + 0.70, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.04, u0 + 0.55, v0 + 0.04, v1 - 0.04, z_flr + 0.564, z_flr + 0.61, mat_throw, 0.015)
    elif head_side == "S":
        mb.add_box(u0, u1, v0 - 0.06, v0 - GAP, z_flr + 0.004, z_flr + 1.08, mats["oak"])
        mb.add_bevel_box(u0 + 0.12, u1 - 0.12, v0 + 0.08, v0 + 0.44, z_flr + 0.564, z_flr + 0.70, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.04, u1 - 0.04, v1 - 0.55, v1 - 0.04, z_flr + 0.564, z_flr + 0.61, mat_throw, 0.015)
    else:  # "N"
        mb.add_box(u0, u1, v1 + GAP, v1 + 0.06, z_flr + 0.004, z_flr + 1.08, mats["oak"])
        mb.add_bevel_box(u0 + 0.12, u1 - 0.12, v1 - 0.44, v1 - 0.08, z_flr + 0.564, z_flr + 0.70, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v0 + 0.55, z_flr + 0.564, z_flr + 0.61, mat_throw, 0.015)


def _add_study_desk(mb: MeshBuilder, cu, cv, z_flr, facing_deg, mats, chair_mat):
    """Articulated oak student desk w/ drawer pulls, glowing laptop & 5-star swivel chair."""
    mb.add_box(cu - 0.65, cu + 0.65, cv - 0.32, cv + 0.32, z_flr + 0.72, z_flr + 0.76, mats["oak"])
    mb.add_box(cu - 0.62, cu - 0.24, cv - 0.28, cv + 0.28, z_flr + 0.004, z_flr + 0.715, mats["trim_white"])
    mb.add_box(cu + 0.54, cu + 0.62, cv - 0.28, cv + 0.28, z_flr + 0.004, z_flr + 0.715, mats["trim_white"])
    # Open glowing Brightspace laptop
    mb.add_box(cu - 0.16, cu + 0.16, cv - 0.14, cv + 0.10, z_flr + 0.764, z_flr + 0.782, mats["stainless"])
    if facing_deg == 0:
        mb.add_box(cu - 0.16, cu + 0.16, cv + 0.105, cv + 0.125, z_flr + 0.784, z_flr + 1.02, mats["iron_black"])
        mb.add_quad_uv((cu - 0.14, cv + 0.100, z_flr + 0.80), (cu + 0.14, cv + 0.100, z_flr + 0.80),
                       (cu + 0.14, cv + 0.100, z_flr + 1.00), (cu - 0.14, cv + 0.100, z_flr + 1.00), mats["tex_laptop"])
        add_swivel_chair(mb, cu + 0.10, cv - 0.66, z_flr + 0.004, 0.0, chair_mat, mats["chrome"])
    else:
        mb.add_box(cu - 0.16, cu + 0.16, cv - 0.165, cv - 0.145, z_flr + 0.784, z_flr + 1.02, mats["iron_black"])
        mb.add_quad_uv((cu + 0.14, cv - 0.140, z_flr + 0.80), (cu - 0.14, cv - 0.140, z_flr + 0.80),
                       (cu - 0.14, cv - 0.140, z_flr + 1.00), (cu + 0.14, cv - 0.140, z_flr + 1.00), mats["tex_laptop"])
        add_swivel_chair(mb, cu + 0.10, cv + 0.66, z_flr + 0.004, 180.0, chair_mat, mats["chrome"])


def _add_recessed_vanity_3sink(mb: MeshBuilder, u0, u1, v0, v1, z_top, sink_us, mats):
    """3-sink Carrara marble vanity top with TRUE hollow recessed porcelain basins & gooseneck faucets!"""
    z_bot = z_top - 0.045
    sv0, sv1 = v0 + 0.10, v1 - 0.09
    mb.add_box(u0, u1, v0, sv0 - GAP, z_bot, z_top, mats["marble_wht"])
    mb.add_box(u0, u1, sv1 + GAP, v1, z_bot, z_top, mats["marble_wht"])
    cur = u0
    for su in sink_us:
        a0, a1 = su - 0.23, su + 0.23
        mb.add_box(cur, a0 - GAP, sv0, sv1, z_bot, z_top, mats["marble_wht"])
        # Hollow white porcelain basin recessed strictly below z_top!
        mb.add_box(a0, a1, sv0, sv1, z_bot - 0.11, z_bot - 0.085, mats["porcelain"])
        mb.add_box(a0, a0 + 0.025, sv0, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a1 - 0.025, a1, sv0, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a0 + 0.03, a1 - 0.03, sv0, sv0 + 0.025, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a0 + 0.03, a1 - 0.03, sv1 - 0.025, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        # Chrome drain + gooseneck faucet + soap pump!
        mb.add_cyl_z(su, 0.5 * (sv0 + sv1), z_bot - 0.082, z_bot - 0.075, 0.026, mats["chrome"], segs=10)
        mb.add_cyl_z(su, v0 + 0.055, z_top + GAP, z_top + 0.21, 0.015, mats["chrome"], segs=10)
        mb.add_box(su - 0.015, su + 0.015, v0 + 0.055, v0 + 0.18, z_top + 0.214, z_top + 0.236, mats["chrome"])
        mb.add_cyl_z(su - 0.30, v0 + 0.065, z_top + GAP, z_top + 0.15, 0.032, mats["stainless"], segs=12)
        cur = a1 + GAP
    mb.add_box(cur, u1, sv0, sv1, z_bot, z_top, mats["marble_wht"])


def build_interior_upper(coll, root_obj, mats):
    mb_shell = MeshBuilder("DZ_Int_L2_FloorsWallsCeil")
    mb_beds  = MeshBuilder("DZ_Int_L2_SororitySuites")
    mb_bath  = MeshBuilder("DZ_Int_L2_CommunalBath")
    mb_attic = MeshBuilder("DZ_Int_L3_AtticLofts")

    zf = Z_L2_FLR + 0.020  # 3.320 m finished L2 top of floor!

    # =========================================================================
    # 1. L2 FLOORS, CEILINGS & PARTITIONS (West Wing + East Wing + Rotunda Balcony)
    # =========================================================================
    mb_shell.add_box(-35.38,  4.42, -12.60, 3.65, Z_L2_FLR, zf, mats["wood_floor"])
    mb_shell.add_box(  4.43, 15.80,   0.80, 3.65, Z_L2_FLR, zf, mats["wood_floor"])   # Rotunda Overlook Balcony!
    mb_shell.add_box( -0.50,  8.62,   3.66, 23.68, Z_L2_FLR, zf, mats["wood_floor"])  # East Wing West Suites + Hall
    mb_shell.add_box(  8.63, 15.80,   3.66,  9.94, Z_L2_FLR, zf, mats["wood_floor"])  # East Wing SE Suite
    mb_shell.add_box(  8.63, 15.80,   9.95, 15.22, Z_L2_FLR, zf, mats["tile_floor"])  # Showcase L2 Communal Bathroom!
    mb_shell.add_box(  8.63, 15.80,  15.23, 23.68, Z_L2_FLR, zf, mats["wood_floor"])  # East Wing NE Suites

    # L2 Ceilings (Z = Z_L2_CEIL=6.32..6.44) spanning entire footprint cleanly above L2 partitions!
    mb_shell.add_box(-35.38,  4.42, -12.60, 3.65, Z_L2_CEIL, 6.44, mats["ceil_white"])
    mb_shell.add_box(  4.43, 15.80,  -1.20, 3.65, Z_L2_CEIL, 6.44, mats["ceil_white"])
    mb_shell.add_box( -0.50, 15.80,   3.66, 23.68, Z_L2_CEIL, 6.44, mats["ceil_white"])

    # L2 West Wing Central Corridor Walls (V = -5.45 & V = -3.35) w/ framed suite doorways!
    add_wall_u(mb_shell, -5.52, -5.40, -35.34, 4.335, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(-30.0, -29.0, zf + GAP, zf + 2.15), (-20.0, -19.0, zf + GAP, zf + 2.15),
                         (-10.0, -9.0, zf + GAP, zf + 2.15), (-1.2, -0.2, zf + GAP, zf + 2.15)])
    add_wall_u(mb_shell, -3.40, -3.28, -35.34, 4.335, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(-29.0, -28.0, zf + GAP, zf + 2.15), (-19.0, -18.0, zf + GAP, zf + 2.15),
                         (-9.0, -8.0, zf + GAP, zf + 2.15), (0.8, 2.2, zf + GAP, zf + 2.15)])
    # West Wing cross walls dividing 8 suites (U = -25.0, -15.0, -5.0)
    for xu in (-25.0, -15.0, -5.0):
        mb_shell.add_box(xu - 0.06, xu + 0.06, -12.56, -5.54, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"])
        mb_shell.add_box(xu - 0.06, xu + 0.06, -3.26, 3.62, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"])
    # Wall separating West Wing from Rotunda Balcony (U = 4.40, sealed to V=-11.08!) w/ wide framed balcony portal!
    add_wall_v(mb_shell, 4.34, 4.46, -11.08, 3.62, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(1.3, 2.9, zf + GAP, zf + 2.35)])
    _add_door_casing_v(mb_shell, 4.32, 4.48, 1.3, 2.9, zf + GAP, zf + 2.35, mats)

    # L2 East Wing Central Corridor Walls (U = 6.50 & U = 8.60, V = 3.66..23.64) w/ framed doorways!
    add_wall_u(mb_shell, 3.60, 3.72, 4.48, 15.76, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(6.6, 8.5, zf + GAP, zf + 2.35)])
    _add_door_casing_u(mb_shell, 6.6, 8.5, 3.58, 3.74, zf + GAP, zf + 2.35, mats)
    add_wall_v(mb_shell, 6.46, 6.58, 3.74, 23.64, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(7.0, 8.0, zf + GAP, zf + 2.15), (15.5, 16.5, zf + GAP, zf + 2.15)])
    for dv0, dv1 in [(7.0, 8.0), (15.5, 16.5)]:
        _add_door_casing_v(mb_shell, 6.44, 6.60, dv0, dv1, zf + GAP, zf + 2.15, mats)
    add_wall_v(mb_shell, 8.56, 8.68, 3.74, 23.64, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"],
               openings=[(7.0, 8.0, zf + GAP, zf + 2.15), (11.6, 12.6, zf + GAP, zf + 2.15), (18.5, 19.5, zf + GAP, zf + 2.15)])
    for dv0, dv1 in [(7.0, 8.0), (11.6, 12.6), (18.5, 19.5)]:
        _add_door_casing_v(mb_shell, 8.54, 8.70, dv0, dv1, zf + GAP, zf + 2.15, mats)
    # East Wing Corridor Runner Rug, 3 Brass Flush Ceiling Fixtures & Framed Corridor Art (int_10!)
    mb_beds.add_box(7.05, 8.15, 4.20, 22.80, zf + 0.002, zf + 0.015, mats["rug_rose"])
    for hv in (7.5, 13.5, 19.5):
        mb_beds.add_cyl_z(7.57, hv, Z_L2_CEIL - 0.044, Z_L2_CEIL - 0.004, 0.22, mats["brass"], segs=16)
        mb_beds.add_cyl_z(7.57, hv, Z_L2_CEIL - 0.105, Z_L2_CEIL - 0.048, 0.17, mats["led_warm"], segs=16)
    mb_beds.add_box(8.51, 8.55, 9.10, 10.20, zf + 1.25, zf + 2.05, mats["brass"])
    mb_beds.add_quad_uv((8.504, 10.14, zf + 1.30), (8.504, 9.16, zf + 1.30),
                        (8.504, 9.16, zf + 2.00), (8.504, 10.14, zf + 2.00), mats["tex_crest"])
    mb_beds.add_box(6.59, 6.63, 11.20, 12.30, zf + 1.25, zf + 2.05, mats["brass"])
    mb_beds.add_quad_uv((6.636, 11.26, zf + 1.30), (6.636, 12.24, zf + 1.30),
                        (6.636, 12.24, zf + 2.00), (6.636, 11.26, zf + 2.00), mats["tex_bedart"])
    # East Wing Suite & Communal Bathroom cross walls (V = 9.95..10.07 keeps BOTH V=11.0 & V=13.4 windows inside Bathroom!)
    mb_shell.add_box(8.70, 15.76,  9.95, 10.07, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"])
    mb_shell.add_box(8.70, 15.76, 15.18, 15.30, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"])
    mb_shell.add_box(-0.46, 6.44, 13.44, 13.56, zf + GAP, Z_L2_CEIL - GAP, mats["drywall"])
    # Closed white-framed privacy door into L2 Communal Bathroom (blocks corridor sightline!) w/ chrome lever!
    mb_shell.add_box(8.60, 8.64, 11.66, 12.54, zf + GAP, zf + 2.10, mats["oak"])
    mb_shell.add_box(8.645, 8.70, 12.40, 12.48, zf + 0.98, zf + 1.02, mats["chrome"])

    # =========================================================================
    # 2. FURNISHED L2 SORORITY BEDROOM SUITES (10 furnished suites across L2!)
    # =========================================================================
    # Showcase East Wing SE Corner Suite (U = 8.75..15.70, V = 3.80..9.90) + NE Suite (V = 15.38..23.55)
    for sv0, sv1 in [(3.85, 9.90), (15.38, 23.55)]:
        vc = 0.5 * (sv0 + sv1)
        mb_beds.add_box(10.60, 13.40, vc - 1.55, vc + 1.55, zf + 0.002, zf + 0.016, mats["rug_rose"])
        _add_bed(mb_beds, 13.45, 15.45, sv0 + 0.65, sv0 + 1.80, zf, "E", mats["dz_blush"], mats["dz_rose"], mats)
        _add_bed(mb_beds, 13.45, 15.45, sv1 - 1.85, sv1 - 0.70, zf, "E", mats["dz_sage"], mats["dz_green"], mats)
        # Oak Nightstands w/ Brass Pulls & Warm Bedside Lamps beside BOTH beds!
        for nsv in (sv0 + 2.24, sv1 - 2.24):
            mb_beds.add_box(14.96, 15.46, nsv - 0.26, nsv + 0.26, zf + 0.004, zf + 0.56, mats["oak"])
            mb_beds.add_box(14.93, 14.955, nsv - 0.20, nsv + 0.20, zf + 0.32, zf + 0.50, mats["trim_white"])
            mb_beds.add_box(14.90, 14.925, nsv - 0.04, nsv + 0.04, zf + 0.40, zf + 0.43, mats["brass"])
            mb_beds.add_cyl_z(15.20, nsv, zf + 0.564, zf + 0.80, 0.072, mats["brass"], segs=12, r_top=0.045)
            mb_beds.add_cyl_z(15.20, nsv, zf + 0.804, zf + 1.03, 0.145, mats["led_warm"], segs=14, r_top=0.115)
        _add_study_desk(mb_beds, 10.20, sv0 + 0.75, zf, 180, mats, mats["dz_rose"])
        _add_study_desk(mb_beds, 10.20, sv1 - 0.75, zf,   0, mats, mats["dz_green"])
        # Double Oak Wardrobes along West suite wall (U = 8.74..9.32)
        mb_beds.add_box(8.74, 9.32, vc - 1.25, vc - 0.15, zf + 0.004, zf + 2.15, mats["oak"])
        mb_beds.add_box(8.74, 9.32, vc + 0.15, vc + 1.25, zf + 0.004, zf + 2.15, mats["oak"])
        # Framed "BOILER UP • DELTA ZETA" wall art on North suite wall (unmirrored, facing int_09 camera!)
        mb_beds.add_box(11.40, 12.60, sv1 - 0.02, sv1 + 0.03, zf + 1.25, zf + 2.35, mats["brass"])
        mb_beds.add_quad_uv((11.45, sv1 - 0.026, zf + 1.30), (12.55, sv1 - 0.026, zf + 1.30),
                            (12.55, sv1 - 0.026, zf + 2.30), (11.45, sv1 - 0.026, zf + 2.30), mats["tex_bedart"])
        _add_chandelier(mb_beds, 12.2, vc, Z_L2_CEIL, mats, drop=0.45)

    # East Wing West Suites (U = -0.40..6.40) + West Wing South & North Suites (U = -35..+4)
    for bu0, bu1, bv0, bv1, hside in [
        (0.20, 2.20,  6.2,  7.35, "W"), (0.20, 2.20, 10.4, 11.55, "W"),
        (0.20, 2.20, 16.5, 17.65, "W"), (0.20, 2.20, 20.5, 21.65, "W"),
        (-33.5, -31.5, -11.5, -10.35, "S"), (-27.8, -25.8, -11.5, -10.35, "S"),
        (-23.2, -21.2, -11.5, -10.35, "S"), (-17.8, -15.8, -11.5, -10.35, "S"),
        (-13.2, -11.2, -11.5, -10.35, "S"), ( -7.8,  -5.8, -11.5, -10.35, "S"),
        ( -3.2,  -1.2, -11.5, -10.35, "S"), (  1.5,   3.5, -11.5, -10.35, "S"),
        (-32.5, -30.5,   1.4,   2.55, "N"), (-22.5, -20.5,   1.4,   2.55, "N"),
        (-12.5, -10.5,   1.4,   2.55, "N"), ( -2.5,  -0.5,   1.4,   2.55, "N"),
    ]:
        col_q = mats["dz_blush"] if int(abs(bu0 + bv0)) % 2 == 0 else mats["dz_sage"]
        col_t = mats["dz_rose"] if col_q == mats["dz_blush"] else mats["dz_green"]
        _add_bed(mb_beds, bu0, bu1, bv0, bv1, zf, hside, col_q, col_t, mats)
    for du, dv, fdeg in [
        (4.2, 8.6, 180), (4.2, 18.6, 0), (-30.0, -7.2, 0), (-20.0, -7.2, 0),
        (-10.0, -7.2, 0), (-0.4, -7.2, 0), (-29.0, -1.2, 180), (-19.0, -1.2, 180), (-9.0, -1.2, 180),
    ]:
        _add_study_desk(mb_beds, du, dv, zf, fdeg, mats, mats["dz_rose"])

    # =========================================================================
    # 3. MAGAZINE-GRADE L2 COMMUNAL SORORITY BATHROOM (U=8.70..15.76, V=10.08..15.16!)
    # =========================================================================
    # 4-Wall Running-Bond White Subway-Tile Wainscot (Z = zf..zf+1.75) + Marble Bullnose Cap!
    mb_bath.add_box(8.76, 15.74, 10.08, 10.12, zf + 0.004, zf + 1.75, mats["subway_tile"])
    mb_bath.add_box(8.76, 15.74, 15.12, 15.16, zf + 0.004, zf + 1.75, mats["subway_tile"])
    mb_bath.add_box(15.72, 15.76, 10.13, 15.11, zf + 0.004, zf + 0.72, mats["subway_tile"])  # below frosted windows!
    mb_bath.add_box(8.702, 8.736, 10.13, 11.54, zf + 0.004, zf + 1.75, mats["subway_tile"])
    mb_bath.add_box(8.702, 8.736, 12.66, 15.11, zf + 0.004, zf + 1.75, mats["subway_tile"])
    mb_bath.add_box(8.76, 15.74, 10.08, 10.125, zf + 1.754, zf + 1.79, mats["marble_wht"])
    mb_bath.add_box(8.76, 15.74, 15.11, 15.17, zf + 1.754, zf + 1.79, mats["marble_wht"])

    # 3-Sink Articulated White-Shaker Vanity along South Wall (U=9.60..14.60, V=10.14..10.78) w/ Hollow Sinks & Reflective Mirror!
    mb_bath.add_box(9.64, 14.56, 10.16, 10.68, zf + 0.004, zf + 0.095, mats["iron_black"])  # toe-kick
    mb_bath.add_box(9.64, 14.56, 10.16, 10.74, zf + 0.10, zf + 0.71, mats["trim_white"])
    for k in range(6):
        du0 = 9.68 + k * 0.81
        mb_bath.add_box(du0, du0 + 0.77, 10.744, 10.764, zf + 0.14, zf + 0.68, mats["oak"])
        mb_bath.add_box(du0 + 0.65, du0 + 0.68, 10.768, 10.788, zf + 0.52, zf + 0.64, mats["brass"])
    _add_recessed_vanity_3sink(mb_bath, 9.60, 14.60, 10.14, 10.78, zf + 0.88, [10.45, 12.10, 13.75], mats)
    # True Reflective Framed Mirror + Warm Hollywood Vanity Light Bar + Brushed Stainless Towel & Waste!
    mb_bath.add_box(9.65, 14.55, 10.13, 10.16, zf + 1.14, zf + 2.12, mats["brass"])
    mb_bath.add_box(9.70, 14.50, 10.164, 10.182, zf + 1.19, zf + 2.07, mats["mirror"])
    mb_bath.add_box(9.85, 14.35, 10.16, 10.24, zf + 2.16, zf + 2.26, mats["led_warm"])
    mb_bath.add_box(8.98, 9.38, 10.14, 10.28, zf + 1.15, zf + 1.58, mats["stainless"])  # towel dispenser
    mb_bath.add_box(8.98, 9.38, 10.18, 10.50, zf + 0.004, zf + 0.62, mats["stainless"]) # grounded waste bin

    # GROUNDED Toilet Stalls along North Wall (V = 13.65..15.10): Stall 1 (closed) + Stall 2 (WIDE-OPEN ADA revealing porcelain toilet!)
    for pu in (8.82, 10.62, 12.52):
        mb_bath.add_box(pu - 0.08, pu + 0.08, 13.62, 13.68, zf + 0.004, zf + 2.10, mats["dz_sage"])  # grounded floor pilasters!
    mb_bath.add_box(10.59, 10.65, 13.69, 15.10, zf + 0.24, zf + 2.06, mats["dz_sage"])  # middle divider
    mb_bath.add_box(12.49, 12.55, 13.69, 15.10, zf + 0.24, zf + 2.06, mats["dz_sage"])  # right divider
    for fu in (10.62, 12.52):
        mb_bath.add_cyl_z(fu, 14.38, zf + 0.004, zf + 0.236, 0.022, mats["chrome"], segs=10)  # grounded divider feet!
    mb_bath.add_box(8.74, 12.60, 13.62, 13.68, zf + 2.105, zf + 2.16, mats["chrome"])   # continuous overhead chrome headrail!
    # Stall 1 closed door (U=8.92..10.52) w/ chrome latch; Stall 2 ADA door swung WIDE OPEN inward (reveals full toilet!)
    mb_bath.add_box(8.92, 10.52, 13.63, 13.67, zf + 0.26, zf + 2.04, mats["dz_sage"])
    mb_bath.add_rot_box(10.88, 14.18, zf + 1.15, 0.82, 0.036, 1.76, 72.0, mats["dz_sage"])
    # FULL SCULPTED PORCELAIN ADA TOILETS inside BOTH stalls (pedestal, oval bowl, seat, tank, flushometer, ADA grab bars & TP!)
    for tu in (9.72, 11.62):
        mb_bath.add_cyl_z(tu, 14.54, zf + 0.004, zf + 0.32, 0.14, mats["porcelain"], segs=20, r_top=0.11)
        mb_bath.add_cyl_z(tu, 14.50, zf + 0.324, zf + 0.42, 0.195, mats["porcelain"], segs=24, r_top=0.20)
        mb_bath.add_cyl_z(tu, 14.50, zf + 0.424, zf + 0.445, 0.19, mats["porcelain"], segs=24)
        mb_bath.add_box(tu - 0.22, tu + 0.22, 14.76, 15.02, zf + 0.425, zf + 0.84, mats["porcelain"])
        mb_bath.add_cyl_z(tu, 14.70, zf + 0.45, zf + 0.68, 0.022, mats["chrome"], segs=12)
        mb_bath.add_cyl_u(tu - 0.58, tu + 0.58, 15.05, zf + 0.88, 0.020, mats["chrome"], segs=10)
    mb_bath.add_cyl_v(12.44, 13.90, 14.85, zf + 0.88, 0.020, mats["chrome"], segs=10)  # ADA side grab bar
    mb_bath.add_box(12.38, 12.48, 14.12, 14.30, zf + 0.62, zf + 0.74, mats["stainless"])# TP dispenser!

    # Prominently visible Brushed Stainless Paper Towel Dispenser & Grounded Waste Bin on East Pier (between windows!)
    mb_bath.add_box(15.56, 15.70, 11.98, 12.42, zf + 1.15, zf + 1.58, mats["stainless"])
    mb_bath.add_box(15.54, 15.558, 12.06, 12.34, zf + 1.16, zf + 1.22, mats["iron_black"])  # towel slot!
    mb_bath.add_box(15.38, 15.68, 11.98, 12.42, zf + 0.004, zf + 0.64, mats["stainless"])
    mb_bath.add_box(15.42, 15.64, 12.02, 12.38, zf + 0.644, zf + 0.66, mats["iron_black"])  # bin rim!

    # Tiled Sorority Walk-in Shower Stall in NE Corner (U = 13.50..15.68, V = 13.68..15.10) w/ Curtain, Valve & Showerhead!
    mb_bath.add_box(13.50, 15.68, 13.68, 15.10, zf + 0.004, zf + 0.12, mats["porcelain"])
    mb_bath.add_cyl_z(14.59, 14.39, zf + 0.122, zf + 0.128, 0.055, mats["chrome"], segs=14)
    mb_bath.add_box(13.44, 13.50, 13.68, 15.10, zf + 0.125, zf + 2.15, mats["subway_tile"])
    mb_bath.add_cyl_u(13.52, 15.66, 13.72, zf + 2.08, 0.020, mats["chrome"], segs=10)
    # Softly pleated white-blush shower curtain neatly drawn to right side of rod (clearly visible in int_11!)
    for k_c, cu_c in enumerate([15.16, 15.34, 15.52]):
        mb_bath.add_rot_box(cu_c, 13.72, zf + 1.12, 0.16, 0.024, 1.88, 14.0 if k_c % 2 == 0 else -14.0, mats["fabric_cream"])
    # Chrome shower mixing valve + angled shower arm + rainfall showerhead clearly visible on North tiled wall!
    mb_bath.add_cyl_v(14.35, 15.05, 15.11, zf + 1.18, 0.075, mats["chrome"], segs=14)
    mb_bath.add_cyl_v(14.35, 14.84, 15.11, zf + 2.04, 0.022, mats["chrome"], segs=10)
    mb_bath.add_cyl_z(14.35, 14.82, zf + 1.94, zf + 2.015, 0.075, mats["chrome"], segs=16, r_top=0.025)

    # =========================================================================
    # 4. FINISHED L3 ATTIC GABLE STUDY LOFTS (Z = Z_L3_FLR=6.50, Cathedral Ceiling & Beams!)
    # =========================================================================
    z3 = Z_L3_FLR + 0.020  # 6.520 m finished attic oak floor
    mb_attic.add_box(-28.5, 2.0, -7.8, -1.0, Z_L3_FLR, z3, mats["wood_floor"])
    mb_attic.add_box(3.50, 11.80, 4.00, 20.50, Z_L3_FLR, z3, mats["wood_floor"])
    # Finished East Loft Knee Walls, End Walls, Sloped Cathedral Drywall & Exposed Oak Collar Beams!
    mb_attic.add_box(3.55, 3.67, 4.02, 20.48, z3 + GAP, 7.95, mats["drywall"])
    mb_attic.add_box(11.63, 11.75, 4.02, 20.48, z3 + GAP, 7.95, mats["drywall"])
    mb_attic.add_box(3.674, 3.70, 4.13, 20.37, z3 + GAP, z3 + 0.12, mats["trim_white"])
    mb_attic.add_box(11.60, 11.626, 4.13, 20.37, z3 + GAP, z3 + 0.12, mats["trim_white"])
    mb_attic.add_box(3.68, 11.62, 4.02, 4.12, z3 + GAP, 7.95, mats["drywall"])
    mb_attic.add_box(3.68, 11.62, 20.38, 20.48, z3 + GAP, 7.95, mats["drywall"])
    mb_attic.add_box(5.65, 9.65, 4.10, 20.40, 9.35, 9.41, mats["ceil_white"])
    # Inward-facing sloped cathedral drywall planes & upper gable end trapezoids (100% watertight!)
    mb_attic.add_quad_uv((3.67, 4.10, 7.95), (3.67, 20.40, 7.95), (5.65, 20.40, 9.35), (5.65, 4.10, 9.35), mats["ceil_white"])
    mb_attic.add_quad_uv((11.63, 20.40, 7.95), (11.63, 4.10, 7.95), (9.65, 4.10, 9.35), (9.65, 20.40, 9.35), mats["ceil_white"])
    mb_attic.add_quad_uv((3.68, 20.37, 7.95), (11.62, 20.37, 7.95), (9.65, 20.37, 9.35), (5.65, 20.37, 9.35), mats["drywall"])
    mb_attic.add_quad_uv((11.62, 4.13, 7.95), (3.68, 4.13, 7.95), (5.65, 4.13, 9.35), (9.65, 4.13, 9.35), mats["drywall"])
    for bv in (7.5, 11.0, 14.5, 18.0):
        mb_attic.add_box(5.20, 10.10, bv - 0.08, bv + 0.08, 9.00, 9.14, mats["oak"])
    for pv in (9.2, 12.8, 16.4):
        mb_attic.add_cyl_z(7.65, pv, 8.68, 9.345, 0.014, mats["brass"], segs=8)
        mb_attic.add_cyl_z(7.65, pv, 8.42, 8.675, 0.145, mats["led_warm"], segs=16, r_top=0.115)
    # Cozy East Study Loft Furnishings: Woven Rug, Grounded Oak Table + Laptops + Lamp, 4 Chairs, Plush Cream Sofa & Bookcases!
    mb_attic.add_box(5.20, 10.10, 9.80, 16.20, z3 + 0.002, z3 + 0.016, mats["rug_rose"])
    mb_attic.add_box(6.45, 8.85, 12.05, 13.15, z3 + 0.72, z3 + 0.77, mats["oak"])
    for lx in (6.58, 8.72):
        for ly in (12.18, 13.02):
            mb_attic.add_box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, z3 + 0.020, z3 + 0.715, mats["oak"])
    for du in (7.05, 8.25):
        add_curved_chair(mb_attic, du, 11.45, z3 + 0.020, 0.0, mats["dz_rose"], mats["oak"])
        add_curved_chair(mb_attic, du, 13.75, z3 + 0.020, 180.0, mats["dz_green"], mats["oak"])
        mb_attic.add_box(du - 0.16, du + 0.16, 12.42, 12.66, z3 + 0.774, z3 + 0.792, mats["stainless"])
        mb_attic.add_box(du - 0.16, du + 0.16, 12.665, 12.685, z3 + 0.794, z3 + 1.02, mats["iron_black"])
        mb_attic.add_quad_uv((du - 0.14, 12.660, z3 + 0.81), (du + 0.14, 12.660, z3 + 0.81),
                             (du + 0.14, 12.660, z3 + 1.00), (du - 0.14, 12.660, z3 + 1.00), mats["tex_laptop"])
    mb_attic.add_cyl_z(7.65, 12.60, z3 + 0.774, z3 + 1.06, 0.055, mats["brass"], segs=12, r_top=0.030)
    mb_attic.add_cyl_z(7.65, 12.60, z3 + 1.064, z3 + 1.24, 0.16, mats["led_warm"], segs=14, r_top=0.11)
    _add_sofa(mb_attic, 7.65, 15.65, z3 + 0.020, 180.0, mats["fabric_cream"], mats["dz_rose"], mats["walnut"])
    # Low Knee-Wall Oak Bookcases w/ Colorful Books along West & East Knee Walls!
    for bu0, bu1 in [(3.74, 4.20), (11.10, 11.56)]:
        mb_attic.add_box(bu0, bu1, 10.20, 14.80, z3 + 0.004, z3 + 0.08, mats["oak"])
        mb_attic.add_box(bu0, bu1, 10.20, 14.80, z3 + 0.96, z3 + 1.02, mats["oak"])
        mb_attic.add_box(bu0, bu1, 10.20, 10.26, z3 + 0.084, z3 + 0.955, mats["oak"])
        mb_attic.add_box(bu0, bu1, 14.74, 14.80, z3 + 0.084, z3 + 0.955, mats["oak"])
        for sz in (0.36, 0.66):
            mb_attic.add_box(bu0 + 0.02, bu1 - 0.02, 10.27, 14.73, z3 + sz, z3 + sz + 0.03, mats["oak"])
            for k in range(11):
                bv0 = 10.38 + k * 0.38
                bmat = [mats["dz_rose"], mats["dz_green"], mats["walnut"], mats["dz_blush"]][k % 4]
                mb_attic.add_box(bu0 + 0.08, bu1 - 0.08, bv0, bv0 + 0.30, z3 + sz + 0.034, z3 + sz + 0.26, bmat)
    # Framed "BOILER UP • DELTA ZETA" Art on North Loft End Wall (unmirrored!)
    mb_attic.add_box(6.75, 8.55, 20.30, 20.35, z3 + 0.90, z3 + 2.25, mats["brass"])
    mb_attic.add_quad_uv((6.82, 20.294, z3 + 0.96), (8.48, 20.294, z3 + 0.96),
                         (8.48, 20.294, z3 + 2.19), (6.82, 20.294, z3 + 2.19), mats["tex_bedart"])
    # Grounded West Wing Attic Study Table & Chairs (-14.2, -4.4)
    mb_attic.add_box(-15.4, -13.0, -4.95, -3.85, z3 + 0.72, z3 + 0.77, mats["oak"])
    for lx in (-15.28, -13.12):
        for ly in (-4.82, -3.98):
            mb_attic.add_box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, z3 + 0.004, z3 + 0.715, mats["oak"])
    for du in (-14.85, -13.55):
        add_curved_chair(mb_attic, du, -5.25, z3 + 0.004, 0.0, mats["dz_rose"], mats["oak"])

    # =========================================================================
    # 5. INVISIBLE NATIVE CYCLES AREA LIGHTS (L2 CORRIDORS, SUITES, BATHROOM & L3 LOFTS!)
    # =========================================================================
    for lname, lu, lv, lz, su, sv, en in [
        ("DZ_L2_Balcony",  10.0,  2.2, 6.18, 2.4, 1.8, 280.0),
        ("DZ_L2_HallW",   -16.0, -4.4, 6.18, 5.0, 1.4, 300.0),
        ("DZ_L2_HallE",     7.6, 13.5, 6.18, 1.4, 5.0, 320.0),
        ("DZ_L2_SuiteNW1",  3.0,  8.5, 6.18, 2.4, 2.4, 280.0),
        ("DZ_L2_SuiteNW2",  3.0, 18.5, 6.18, 2.4, 2.4, 280.0),
        ("DZ_L2_SuiteSE",  12.2,  6.9, 6.18, 2.6, 2.6, 320.0),
        ("DZ_L2_SuiteNE",  12.2, 19.4, 6.18, 2.6, 2.6, 320.0),
        ("DZ_L2_Bath",     12.2, 12.6, 6.18, 2.6, 2.4, 360.0),
        ("DZ_L2_SuiteSW", -10.0, -9.0, 6.18, 2.6, 2.4, 280.0),
        ("DZ_L2_SuiteW",  -20.0, -9.0, 6.18, 2.6, 2.4, 280.0),
        ("DZ_L3_LoftE",    7.65, 12.6, 8.92, 2.8, 5.5, 420.0),
        ("DZ_L3_LoftW",   -14.2, -4.4, 8.65, 3.6, 2.2, 260.0),
    ]:
        add_invisible_area_light(lname, coll, root_obj, lu, lv, lz, su, sv, en, (1.0, 0.96, 0.90))

    return [
        mb_shell.finish(coll, root_obj),
        mb_beds.finish(coll, root_obj),
        mb_bath.finish(coll, root_obj),
        mb_attic.finish(coll, root_obj),
    ]
