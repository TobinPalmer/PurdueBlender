"""Level 1 walkable interiors for Alpha Sigma Phi (951 David Ross Rd): Foyer/Trophy, Parlor, Billiards, Dining, Kitchen, Study & 1F ADA Restroom."""
import math
from asp_core import (
    GAP, Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR,
    uvz, MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_swivel_chair, add_invisible_area_light,
)


def _add_sofa(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_fab, mat_pil, mat_leg):
    """Plush softly beveled 3-seat tufted fraternity leather/fabric sofa on walnut legs (0/0 SAT!)."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    loc = lambda lx, ly: (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)

    def add_rb(lu0, lu1, lv0, lv1, lz0, lz1, mat, bev=0.035):
        b = min(bev, (lu1 - lu0) * 0.28, (lv1 - lv0) * 0.28, (lz1 - lz0) * 0.28)
        mi = mb.mat_idx(mat)
        rings = [(lz0, b), (lz0 + b, 0.0), (lz1 - b, 0.0), (lz1, b)]
        rv = []
        for zr, ins in rings:
            pts = [(lu0 + ins, lv0 + ins), (lu1 - ins, lv0 + ins), (lu1 - ins, lv1 - ins), (lu0 + ins, lv1 - ins)]
            rv.append([mb.bm.verts.new(uvz(*loc(px, py), z0 + zr)) for px, py in pts])
        for k in range(3):
            rA, rB = rv[k], rv[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                f = mb.bm.faces.new([rA[i], rA[j], rB[j], rB[i]]); f.material_index = mi; f.smooth = True
        mb.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        mb.bm.faces.new(rv[3]).material_index = mi

    for lx in (-0.95, 0.95):
        for ly in (-0.34, 0.34):
            mb.add_cyl_z(*loc(lx, ly), z0 + GAP, z0 + 0.13, 0.026, mat_leg, segs=8)
    add_rb(-1.04, 1.04, -0.42, 0.42, 0.135, 0.305, mat_fab, 0.03)
    for cx_l in (-0.58, 0.0, 0.58):
        add_rb(cx_l - 0.275, cx_l + 0.275, -0.18, 0.40, 0.31, 0.435, mat_fab, 0.038)
    add_rb(-0.885, 0.885, -0.41, -0.23, 0.31, 0.90, mat_fab, 0.048)
    for ax_l in (-0.97, 0.97):
        add_rb(ax_l - 0.08, ax_l + 0.08, -0.41, 0.41, 0.31, 0.66, mat_fab, 0.045)
    for px_l in (-0.68, 0.68):
        add_rb(px_l - 0.13, px_l + 0.13, -0.15, -0.02, 0.445, 0.68, mat_pil, 0.035)


def _add_chandelier(mb: MeshBuilder, cu, cv, z_ceil, mats, drop=0.52):
    z_hub = z_ceil - drop
    mb.add_cyl_z(cu, cv, z_ceil - 0.035, z_ceil - GAP, 0.11, mats["brass"], segs=12)
    mb.add_cyl_z(cu, cv, z_hub + 0.04, z_ceil - 0.04, 0.015, mats["brass"], segs=8)
    mb.add_cyl_z(cu, cv, z_hub - 0.02, z_hub + 0.035, 0.06, mats["brass"], segs=12)
    for k in range(6):
        ang = k * (math.pi / 3.0); ca, sa = math.cos(ang), math.sin(ang)
        mb.add_rot_box(cu + 0.20 * ca, cv + 0.20 * sa, z_hub + 0.01, 0.25, 0.016, 0.016, math.degrees(ang), mats["brass"])
        mb.add_cyl_z(cu + 0.34 * ca, cv + 0.34 * sa, z_hub + 0.025, z_hub + 0.145, 0.048, mats["led_warm"], segs=10)


def _add_door_casing_u(mb: MeshBuilder, u0, u1, v0, v1, z0, z1, mats):
    """Crisp white architrave doorway casing on BOTH faces of wall along U (0 SAT overlap w/ wall core!)."""
    for va, vb in [(v0, v0 + 0.016), (v1 - 0.016, v1)]:
        mb.add_box(u0 - 0.07, u0 - GAP, va, vb, z0, z1, mats["trim_white"])
        mb.add_box(u1 + GAP, u1 + 0.07, va, vb, z0, z1, mats["trim_white"])
        mb.add_box(u0 - 0.07, u1 + 0.07, va, vb, z1 + GAP, z1 + 0.07, mats["trim_white"])


def _add_door_casing_v(mb: MeshBuilder, u0, u1, v0, v1, z0, z1, mats):
    """Crisp white architrave doorway casing on BOTH faces of wall along V (0 SAT overlap w/ wall core!)."""
    for ua, ub in [(u0, u0 + 0.016), (u1 - 0.016, u1)]:
        mb.add_box(ua, ub, v0 - 0.07, v0 - GAP, z0, z1, mats["trim_white"])
        mb.add_box(ua, ub, v1 + GAP, v1 + 0.07, z0, z1, mats["trim_white"])
        mb.add_box(ua, ub, v0 - 0.07, v1 + 0.07, z1 + GAP, z1 + 0.07, mats["trim_white"])


def _add_recessed_vanity(mb: MeshBuilder, u0, u1, v0, v1, z_top, sink_us, mats):
    """Articulated Carrara marble vanity top w/ TRUE hollow recessed porcelain basins & gooseneck faucets!"""
    z_bot = z_top - 0.045
    sv0, sv1 = v0 + 0.10, v1 - 0.09
    mb.add_box(u0, u1, v0, sv0 - GAP, z_bot, z_top, mats["marble_wht"])
    mb.add_box(u0, u1, sv1 + GAP, v1, z_bot, z_top, mats["marble_wht"])
    cur = u0
    for su in sink_us:
        a0, a1 = su - 0.23, su + 0.23
        mb.add_box(cur, a0 - GAP, sv0, sv1, z_bot, z_top, mats["marble_wht"])
        mb.add_box(a0, a1, sv0, sv1, z_bot - 0.11, z_bot - 0.085, mats["porcelain"])
        mb.add_box(a0, a0 + 0.025, sv0, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a1 - 0.025, a1, sv0, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a0 + 0.03, a1 - 0.03, sv0, sv0 + 0.025, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_box(a0 + 0.03, a1 - 0.03, sv1 - 0.025, sv1, z_bot - 0.08, z_top - 0.005, mats["porcelain"])
        mb.add_cyl_z(su, 0.5 * (sv0 + sv1), z_bot - 0.082, z_bot - 0.075, 0.026, mats["chrome"], segs=10)
        mb.add_cyl_z(su, v0 + 0.055, z_top + GAP, z_top + 0.21, 0.015, mats["chrome"], segs=10)
        mb.add_box(su - 0.015, su + 0.015, v0 + 0.055, v0 + 0.18, z_top + 0.214, z_top + 0.236, mats["chrome"])
        mb.add_cyl_z(su - 0.30, v0 + 0.065, z_top + GAP, z_top + 0.15, 0.030, mats["stainless"], segs=12)
        cur = a1 + GAP
    mb.add_box(cur, u1, sv0, sv1, z_bot, z_top, mats["marble_wht"])


def build_interior_l1(coll, root_obj, mats):
    mb_shell = MeshBuilder("ASP_Int_L1_FloorsWallsCeil")
    mb_foyer = MeshBuilder("ASP_Int_L1_FoyerParlorRec")
    mb_dine  = MeshBuilder("ASP_Int_L1_DiningKitchen")
    mb_study = MeshBuilder("ASP_Int_L1_StudyRestroom")

    # =========================================================================
    # 1. L1 FLOORS, CEILINGS, PIER-ALIGNED PARTITIONS & CONTINUOUS BASEBOARDS
    # =========================================================================
    # Floors (Z = 0.00..0.020) strictly inside exterior drywall perimeter!
    mb_shell.add_box(-20.42, -16.82,  -9.70,  1.33, 0.00, Z_L1_FLR, mats["terrazzo"])     # Entry Foyer & Trophy Gallery
    mb_shell.add_box(-16.81,   0.86,  -9.70,  1.33, 0.00, Z_L1_FLR, mats["wood_floor"])   # Social Parlor + Billiards Rec
    mb_shell.add_box(  1.02,  12.02, -10.94, -9.71, 0.00, Z_L1_FLR, mats["wood_floor"])   # Grand Dining South step-out
    mb_shell.add_box(  0.87,  12.02,  -9.70,  1.33, 0.00, Z_L1_FLR, mats["wood_floor"])   # Grand Dining main floor
    mb_shell.add_box(  1.15,  12.02,   1.34,  2.18, 0.00, Z_L1_FLR, mats["wood_floor"])   # Grand Dining North bay
    mb_shell.add_box(  1.15,   6.58,   2.19,  6.18, 0.00, Z_L1_FLR, mats["wood_floor"])   # 1F Hallway Connector
    mb_shell.add_box(  6.59,  12.02,   2.19,  6.18, 0.00, Z_L1_FLR, mats["tile_floor"])   # 1F Guest/Ladies' ADA Restroom
    mb_shell.add_box(  1.15,  12.02,   6.19, 10.18, 0.00, Z_L1_FLR, mats["wood_floor"])   # Academic Study Library
    mb_shell.add_box(  1.15,  12.02,  10.19, 18.61, 0.00, Z_L1_FLR, mats["quarry_tile"])  # Commercial Fraternity Kitchen

    # L1 Ceilings (Z = Z_L1_CEIL=2.98..3.09) w/ clean stairwell opening over Foyer stairs (-20.4..-16.8, -1.8..+1.3)!
    mb_shell.add_box(-20.42, -16.82,  -9.70, -1.80, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(-16.81,   0.86,  -9.70,  1.33, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(  1.02,  12.02, -10.94, -9.71, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(  0.87,  12.02,  -9.70,  1.33, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(  1.15,  12.02,   1.34,  2.18, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(  1.15,  12.02,   2.19, 18.61, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])

    # Pier-Aligned Interior Partitions w/ Crisp White Architrave Casings (0 sliced windows, 0 blocked glazing!)
    # Foyer / Parlor wall (U = -16.80)
    add_wall_v(mb_shell, -16.86, -16.74, -9.68, 1.31, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-8.2, -5.8, 0.024, 2.38)])
    _add_door_casing_v(mb_shell, -16.88, -16.72, -8.2, -5.8, 0.024, 2.38, mats)
    # Parlor / Billiards Rec wall (U = -6.60)
    add_wall_v(mb_shell, -6.66, -6.54, -9.68, 1.31, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-5.8, -3.0, 0.024, 2.38)])
    _add_door_casing_v(mb_shell, -6.68, -6.52, -5.8, -3.0, 0.024, 2.38, mats)
    # Billiards / Dining Hall wall (U = +0.86)
    add_wall_v(mb_shell, 0.80, 0.92, -9.68, 1.31, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-6.5, -3.5, 0.024, 2.38)])
    _add_door_casing_v(mb_shell, 0.78, 0.94, -6.5, -3.5, 0.024, 2.38, mats)
    # Dining / 1F Hall & Restroom South wall (V = +2.20)
    add_wall_u(mb_shell, 2.14, 2.26, 1.17, 12.00, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(2.8, 4.8, 0.024, 2.35)])
    _add_door_casing_u(mb_shell, 2.8, 4.8, 2.12, 2.28, 0.024, 2.35, mats)
    # 1F Hall / 1F ADA Restroom West wall (U = +6.60, V = 2.27..6.13) w/ closed oak privacy door!
    add_wall_v(mb_shell, 6.54, 6.66, 2.28, 6.12, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(3.4, 4.4, 0.024, 2.15)])
    _add_door_casing_v(mb_shell, 6.52, 6.68, 3.4, 4.4, 0.024, 2.15, mats)
    mb_shell.add_box(6.58, 6.62, 3.46, 4.34, 0.024, 2.10, mats["oak"])
    mb_shell.add_box(6.625, 6.68, 4.20, 4.28, 0.98, 1.02, mats["chrome"])
    # Restroom / Study Library wall (V = +6.20)
    add_wall_u(mb_shell, 6.14, 6.26, 1.17, 12.00, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(2.8, 4.8, 0.024, 2.35)])
    _add_door_casing_u(mb_shell, 2.8, 4.8, 6.12, 6.28, 0.024, 2.35, mats)
    # Study Library / Commercial Kitchen wall (V = +10.20) — single West service doorway so South cooking wall is 100% solid!
    add_wall_u(mb_shell, 10.14, 10.26, 1.17, 12.00, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(2.4, 3.8, 0.024, 2.35)])
    _add_door_casing_u(mb_shell, 2.4, 3.8, 10.12, 10.28, 0.024, 2.35, mats)

    # Continuous Crisp White L1 Baseboards across all main rooms (strictly clear of doorways & counters!)
    for bu0, bu1, bv0, bv1 in [
        (-16.70, -6.70, -9.68, -9.65), (-16.70, -14.36, 1.28, 1.31), (-12.44, -10.90, 1.28, 1.31), (-9.10, -6.70, 1.28, 1.31),
        ( -6.50,  0.76, -9.68, -9.65), ( -6.50,  -2.50, 1.28, 1.31),
        (  1.02, 11.98, -10.92, -10.89), (5.00, 11.98, 2.10, 2.13),
        (  5.00, 11.98,  6.27,  6.30), ( 4.00,  9.00, 10.10, 10.13),
    ]:
        mb_shell.add_box(bu0, bu1, bv0, bv1, 0.024, 0.14, mats["trim_white"])

    # =========================================================================
    # 2. ENTRY FOYER, 1979 ALPHA PI TROPHY CASE GALLERY & OAK STAIRWELL (int_01!)
    # =========================================================================
    # Illuminated Oak & Brass Alpha Pi Trophy Case along West Wall (U = -20.40..-19.86, V = -7.8..-4.2!)
    mb_foyer.add_box(-20.40, -19.86, -7.80, -4.20, 0.024, 0.72, mats["walnut"])      # lower trophy base cabinet
    mb_foyer.add_box(-20.40, -19.84, -7.80, -4.20, 2.26, 2.40, mats["walnut"])       # top cornice w/ warm strip
    mb_foyer.add_box(-20.38, -20.28, -7.73, -4.27, 0.725, 2.255, mats["cardinal"])   # Cardinal-red velvet backing!
    for tv in (-7.80, -4.26):
        mb_foyer.add_box(-20.40, -19.86, tv, tv + 0.06, 0.725, 2.255, mats["walnut"])
    mb_foyer.add_box(-20.24, -19.94, -7.68, -4.32, 2.21, 2.25, mats["led_warm"])     # interior showcase LED bar!
    for sz in (1.06, 1.48, 1.88):
        mb_foyer.add_box(-20.26, -19.90, -7.72, -4.28, sz, sz + 0.03, mats["oak"])
        for ti, tv in enumerate([-7.2, -6.4, -5.6, -4.8]):
            mb_foyer.add_cyl_z(-20.08, tv, sz + 0.034, sz + 0.08, 0.055, mats["walnut"], segs=10)
            mb_foyer.add_cyl_z(-20.08, tv, sz + 0.084, sz + 0.25 + (ti % 2) * 0.04, 0.032, mats["brass"], segs=12, r_top=0.062)
    # Framed "ALPHA SIGMA PHI • EST. 1939" Entry Crest Plaque on West Wall (V = -3.6..-1.8)
    mb_foyer.add_box(-20.40, -20.34, -3.60, -1.80, 1.15, 2.35, mats["brass"])
    mb_foyer.add_quad_uv((-20.334, -3.54, 1.21), (-20.334, -1.86, 1.21),
                         (-20.334, -1.86, 2.29), (-20.334, -3.54, 2.29), mats["tex_entry"])
    # Framed Alpha Pi Composite Wall + Walnut/Marble Console on East Foyer Wall (U = -16.92, V = -5.4..-2.6)
    mb_foyer.add_box(-16.93, -16.87, -5.40, -2.60, 1.18, 2.48, mats["walnut"])
    mb_foyer.add_quad_uv((-16.936, -2.68, 1.25), (-16.936, -5.32, 1.25),
                         (-16.936, -5.32, 2.41), (-16.936, -2.68, 2.41), mats["tex_composite"])
    mb_foyer.add_box(-17.42, -16.90, -4.90, -3.10, 0.78, 0.83, mats["marble_wht"])
    for lu in (-17.34, -16.98):
        for lv in (-4.82, -3.18):
            mb_foyer.add_cyl_z(lu, lv, 0.024, 0.775, 0.022, mats["brass"], segs=8)
    _add_chandelier(mb_foyer, -18.6, -5.2, Z_L1_CEIL, mats, drop=0.48)

    # Grounded Oak Staircase climbing from Foyer (V = -1.75) up to Level 2 (Z = 3.10, U = -19.5..-17.3)!
    for st_i in range(15):
        sv0 = -1.75 + st_i * 0.195
        sz_t = 0.024 + (st_i + 1) * 0.205
        mb_foyer.add_box(-19.50, -17.30, sv0, sv0 + 0.190, sz_t - 0.19, sz_t, mats["trim_white"])
        mb_foyer.add_box(-19.50, -17.30, sv0 - 0.01, sv0 + 0.195, sz_t + 0.002, sz_t + 0.032, mats["oak"])
        mb_foyer.add_cyl_z(-19.42, sv0 + 0.09, sz_t + 0.036, sz_t + 0.86, 0.016, mats["trim_white"], segs=8)
    mb_foyer.add_box(-19.48, -19.36, -1.92, -1.80, 0.024, 1.14, mats["walnut"])  # bottom newel post
    # Continuous sloped walnut handrail resting cleanly atop all 15 white balusters!
    hr_mi = mb_foyer.mat_idx(mats["walnut"])
    v_a, v_b, z_a, z_b = -1.78, 1.15, 1.08, 4.12
    hvs = [
        mb_foyer.bm.verts.new(uvz(-19.46, v_a, z_a)), mb_foyer.bm.verts.new(uvz(-19.38, v_a, z_a)),
        mb_foyer.bm.verts.new(uvz(-19.38, v_b, z_b)), mb_foyer.bm.verts.new(uvz(-19.46, v_b, z_b)),
        mb_foyer.bm.verts.new(uvz(-19.46, v_a, z_a + 0.06)), mb_foyer.bm.verts.new(uvz(-19.38, v_a, z_a + 0.06)),
        mb_foyer.bm.verts.new(uvz(-19.38, v_b, z_b + 0.06)), mb_foyer.bm.verts.new(uvz(-19.46, v_b, z_b + 0.06)),
    ]
    for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = mb_foyer.bm.faces.new([hvs[i] for i in idxs]); f.material_index = hr_mi

    # =========================================================================
    # 3. FORMAL CARDINAL-RED FIREPLACE SOCIAL LOUNGE & PIANO PARLOR (int_02!)
    # =========================================================================
    # Mid-Century Red-Brick Fireplace Hearth centered on solid pier U=-13.40 (between courtyard windows -15.1 & -11.7!)
    mb_foyer.add_box(-14.32, -12.48, 0.40, 1.30, 0.024, 0.14, mats["limestone"])     # raised hearth
    mb_foyer.add_box(-14.20, -13.75, 0.65, 1.30, 0.145, 1.18, mats["brick"], 0.6)
    mb_foyer.add_box(-13.05, -12.60, 0.65, 1.30, 0.145, 1.18, mats["brick"], 0.6)
    mb_foyer.add_box(-14.20, -12.60, 0.65, 1.30, 1.185, 1.40, mats["brick"], 0.6)
    mb_foyer.add_box(-14.30, -12.50, 0.56, 1.30, 1.405, 1.52, mats["walnut"])        # timber mantel shelf!
    mb_foyer.add_box(-13.74, -13.06, 1.10, 1.30, 0.145, 1.18, mats["granite_blk"])
    # Cast-iron grate, glowing embers, 3 charred oak logs & wrought-iron vertical mesh spark screen!
    for gu in (-13.62, -13.40, -13.18):
        mb_foyer.add_box(gu - 0.014, gu + 0.014, 0.82, 1.06, 0.146, 0.215, mats["iron_black"])
    for eu in (-13.52, -13.28):
        mb_foyer.add_cyl_z(eu, 0.94, 0.148, 0.205, 0.052, mats["hearth_glow"], segs=8, r_top=0.028)
    mb_foyer.add_cyl_u(-13.66, -13.14, 0.99, 0.265, 0.042, mats["bark"], segs=10)
    mb_foyer.add_cyl_u(-13.64, -13.16, 0.88, 0.265, 0.040, mats["bark"], segs=10)
    mb_foyer.add_cyl_u(-13.58, -13.22, 0.94, 0.348, 0.036, mats["bark"], segs=10)
    mb_foyer.add_box(-13.72, -13.68, 0.68, 0.71, 0.145, 0.92, mats["iron_black"])
    mb_foyer.add_box(-13.12, -13.08, 0.68, 0.71, 0.145, 0.92, mats["iron_black"])
    mb_foyer.add_box(-13.72, -13.08, 0.68, 0.71, 0.925, 0.955, mats["iron_black"])
    for su in (-13.60, -13.50, -13.40, -13.30, -13.20):
        mb_foyer.add_cyl_z(su, 0.695, 0.148, 0.920, 0.006, mats["iron_black"], segs=6)
    # Framed "Α Σ Φ" Phoenix Coat of Arms Overmantel Crest centered strictly on pier U=-13.40!
    mb_foyer.add_box(-14.20, -12.60, 1.22, 1.29, 1.66, 2.80, mats["walnut"])
    mb_foyer.add_quad_uv((-14.13, 1.214, 1.73), (-12.67, 1.214, 1.73),
                         (-12.67, 1.214, 2.73), (-14.13, 1.214, 2.73), mats["tex_phoenix"])
    # Stone-Gray Area Rug, 3 Plush Beveled Leather & Charcoal Sofas + Dressed Coffee Table + Upright Mahogany Piano!
    mb_foyer.add_box(-15.50, -10.00, -5.80, -0.60, 0.022, 0.036, mats["rug_stone"])
    _add_sofa(mb_foyer, -12.80, -4.60, 0.038,   0.0, mats["leather_brn"], mats["cardinal_fab"], mats["walnut"])
    _add_sofa(mb_foyer, -14.80, -2.60, 0.038, -90.0, mats["charcoal_fab"], mats["cardinal_fab"], mats["walnut"])
    _add_sofa(mb_foyer, -10.80, -2.60, 0.038,  90.0, mats["charcoal_fab"], mats["fabric_cream"], mats["walnut"])
    mb_foyer.add_box(-13.65, -11.95, -3.15, -2.05, 0.44, 0.49, mats["walnut"])
    for lu in (-13.55, -12.05):
        for lv in (-3.05, -2.15):
            mb_foyer.add_cyl_z(lu, lv, 0.038, 0.435, 0.024, mats["brass"], segs=8)
    mb_foyer.add_box(-13.25, -12.80, -2.80, -2.45, 0.494, 0.526, mats["cardinal"])
    mb_foyer.add_box(-13.21, -12.84, -2.76, -2.49, 0.530, 0.558, mats["stone_fab"])
    mb_foyer.add_cyl_z(-12.40, -2.60, 0.494, 0.62, 0.11, mats["brass"], segs=14, r_top=0.14)
    # Articulated Upright Mahogany Piano centered strictly on solid pier U=-10.00 (between bays -11.7 & -8.3!)
    mb_foyer.add_box(-10.82, -9.18, 0.72, 1.24, 0.024, 1.32, mats["walnut"])          # piano body
    mb_foyer.add_box(-10.78, -9.22, 0.46, 0.716, 0.70, 0.78, mats["walnut"])          # keybed
    mb_foyer.add_box(-10.70, -9.30, 0.48, 0.71, 0.784, 0.815, mats["trim_white"])     # ivory keyboard
    for kk in range(15):
        if kk % 7 not in (2, 6):
            ku = -10.64 + kk * 0.088
            mb_foyer.add_box(ku, ku + 0.030, 0.57, 0.70, 0.819, 0.836, mats["granite_blk"])
    mb_foyer.add_box(-10.42, -9.58, 0.66, 0.71, 0.85, 1.12, mats["trim_white"])       # music desk w/ printed sheet music!
    mb_foyer.add_quad_uv((-10.38, 0.654, 0.87), (-9.62, 0.654, 0.87),
                         (-9.62, 0.654, 1.10), (-10.38, 0.654, 1.10), mats["tex_sheet"])
    for pu in (-10.15, -10.00, -9.85):
        mb_foyer.add_box(pu - 0.02, pu + 0.02, 0.62, 0.71, 0.04, 0.075, mats["brass"])
    mb_foyer.add_box(-10.48, -9.52, -0.04, 0.36, 0.46, 0.52, mats["walnut"])          # close piano bench
    for lu in (-10.40, -9.60):
        for lv in (0.02, 0.30):
            mb_foyer.add_cyl_z(lu, lv, 0.024, 0.455, 0.022, mats["walnut"], segs=8)
    _add_chandelier(mb_foyer, -12.8, -2.6, Z_L1_CEIL, mats, drop=0.52)
    _add_chandelier(mb_foyer,  -8.4, -5.2, Z_L1_CEIL, mats, drop=0.52)

    # =========================================================================
    # 4. BILLIARDS & BOILERMAKER GAME DAY REC LOUNGE (U = -6.54..+0.80, int_03!)
    # =========================================================================
    # Cardinal-Red Felt Slate Billiards Table w/ Brass Pockets, 3D Balls, Cue Sticks & 3-Shade Pendant!
    mb_foyer.add_box(-4.40, -1.60, -4.40, -2.90, 0.74, 0.82, mats["walnut"])
    mb_foyer.add_box(-4.26, -1.74, -4.26, -3.04, 0.822, 0.84, mats["cardinal_fab"])  # Cardinal-Red felt!
    for lu in (-4.24, -1.76):
        for lv in (-4.24, -3.06):
            mb_foyer.add_box(lu - 0.06, lu + 0.06, lv - 0.06, lv + 0.06, 0.024, 0.735, mats["walnut"])
    # Raised walnut bumper rails around felt
    mb_foyer.add_box(-4.40, -1.60, -4.40, -4.27, 0.822, 0.88, mats["walnut"])
    mb_foyer.add_box(-4.40, -1.60, -3.03, -2.90, 0.822, 0.88, mats["walnut"])
    mb_foyer.add_box(-4.40, -4.27, -4.26, -3.04, 0.822, 0.88, mats["walnut"])
    mb_foyer.add_box(-1.73, -1.60, -4.26, -3.04, 0.822, 0.88, mats["walnut"])
    # True 3D spherical billiard balls neatly racked + white cue ball + cue stick resting cleanly on felt!
    for bu, bv, bm in [
        (-3.65, -3.65, mats["trim_white"]),
        (-2.52, -3.65, mats["brass"]),
        (-2.44, -3.60, mats["cardinal"]), (-2.44, -3.70, mats["flag_blue"]),
        (-2.36, -3.55, mats["emerald_glass"]), (-2.36, -3.65, mats["granite_blk"]), (-2.36, -3.75, mats["brass"]),
    ]:
        mb_foyer.add_sphere(bu, bv, 0.872, 0.029, bm, u_segs=14, v_segs=10)
    mb_foyer.add_cyl_u(-4.05, -2.95, -3.22, 0.865, 0.012, mats["oak"], segs=8)
    # 3-Shade Billiards Pendant suspended on twin bronze rods!
    mb_foyer.add_cyl_u(-3.95, -2.05, -3.65, 2.28, 0.016, mats["bronze"], segs=8)
    for pu in (-3.70, -3.00, -2.30):
        mb_foyer.add_cyl_z(pu, -3.65, 2.02, 2.26, 0.16, mats["cardinal"], segs=14, r_top=0.05)
        mb_foyer.add_cyl_z(pu, -3.65, 1.98, 2.015, 0.045, mats["led_warm"], segs=10)
    for ru in (-3.65, -2.35):
        mb_foyer.add_cyl_z(ru, -3.65, 2.30, Z_L1_CEIL - GAP, 0.012, mats["bronze"], segs=8)
    # Wall-mounted Welcome Game Day TV on East Wall (U = 0.72, V = -9.1..-6.9) + Charcoal Viewing Sofa!
    mb_foyer.add_box(0.72, 0.78, -9.15, -6.85, 1.25, 2.45, mats["iron_black"])
    mb_foyer.add_quad_uv((0.714, -6.92, 1.32), (0.714, -9.08, 1.32),
                         (0.714, -9.08, 2.38), (0.714, -6.92, 2.38), mats["tex_tv"])
    _add_sofa(mb_foyer, -2.60, -8.00, 0.024, -90.0, mats["charcoal_fab"], mats["cardinal_fab"], mats["walnut"])

    # =========================================================================
    # 5. GRAND CHAPTER DINING HALL (U = +0.92..+12.02, V = -10.94..+2.14, int_04!)
    # =========================================================================
    for tu in (3.6, 8.8):
        for tv in (-7.2, -3.2, 0.2):
            mb_dine.add_box(tu - 1.55, tu + 1.55, tv - 0.62, tv + 0.62, 0.74, 0.79, mats["walnut"])
            for lu in (tu - 1.40, tu + 1.40):
                for lv in (tv - 0.50, tv + 0.50):
                    mb_dine.add_cyl_z(lu, lv, 0.024, 0.735, 0.028, mats["walnut"], segs=8)
            for cu in (tu - 0.96, tu, tu + 0.96):
                add_curved_chair(mb_dine, cu, tv - 0.94, 0.024,   0.0, mats["cardinal_fab"], mats["walnut"])
                add_curved_chair(mb_dine, cu, tv + 0.94, 0.024, 180.0, mats["cardinal_fab"], mats["walnut"])
                mb_dine.add_cyl_z(cu, tv - 0.36, 0.794, 0.812, 0.125, mats["porcelain"], segs=14)
                mb_dine.add_cyl_z(cu, tv + 0.36, 0.794, 0.812, 0.125, mats["porcelain"], segs=14)
            mb_dine.add_cyl_z(tu, tv, 0.794, 0.94, 0.055, mats["brass"], segs=12, r_top=0.04)
    # Visible South Blind-Wall Oak/Marble Chafing Buffet Servery + Unique Purdue Bell Tower Watercolor!
    mb_dine.add_box(3.40, 9.40, -10.86, -10.18, 0.024, 0.86, mats["oak"])
    mb_dine.add_box(3.36, 9.44, -10.88, -10.14, 0.864, 0.91, mats["marble_wht"])
    for cu in (4.5, 6.4, 8.3):
        mb_dine.add_box(cu - 0.36, cu + 0.36, -10.74, -10.28, 0.915, 1.08, mats["stainless"])
    mb_dine.add_box(4.60, 8.20, -10.92, -10.86, 1.32, 2.55, mats["brass"])
    mb_dine.add_quad_uv((8.12, -10.854, 1.38), (4.68, -10.854, 1.38),
                        (4.68, -10.854, 2.49), (8.12, -10.854, 2.49), mats["tex_belltower"])
    # Unique Ross-Ade Stadium Heritage Print on West Dining Wall (facing East +U -> v_min to v_max = 100% forward!)
    mb_dine.add_box(0.93, 0.99, -2.40, 0.80, 1.25, 2.52, mats["brass"])
    mb_dine.add_quad_uv((0.996, -2.32, 1.32), (0.996, 0.72, 1.32),
                        (0.996, 0.72, 2.45), (0.996, -2.32, 2.45), mats["tex_rossade"])
    for cu in (3.6, 8.8):
        for cv in (-6.5, -1.2):
            _add_chandelier(mb_dine, cu, cv, Z_L1_CEIL, mats, drop=0.52)

    # =========================================================================
    # 6. COMMERCIAL FRATERNITY KITCHEN (U = +1.15..+12.02, V = +10.26..+18.61, int_05!)
    # =========================================================================
    # Subway backsplash proportionately behind 6-burner range & exhaust hood (U=4.78..7.42) + fridge cleanly on solid wall!
    mb_dine.add_box(4.78, 7.42, 10.28, 10.34, 0.90, 2.04, mats["subway_tile"])
    mb_dine.add_box(5.00, 7.20, 10.36, 11.24, 0.024, 0.90, mats["stainless"])          # 6-burner range
    mb_dine.add_box(5.30, 6.90, 11.245, 11.28, 0.24, 0.68, mats["granite_blk"])
    mb_dine.add_box(5.35, 6.85, 11.28, 11.31, 0.72, 0.76, mats["chrome"])
    for ku in (5.35, 5.65, 5.95, 6.25, 6.55, 6.85):
        mb_dine.add_cyl_v(ku, 11.245, 11.29, 0.83, 0.028, mats["cardinal"], segs=10)
    for gu in (5.45, 6.10, 6.75):
        mb_dine.add_box(gu - 0.24, gu + 0.24, 10.48, 11.12, 0.904, 0.93, mats["iron_black"])
    mb_dine.add_box(4.80, 7.40, 10.34, 11.36, 2.02, 2.48, mats["stainless"])           # exhaust hood
    mb_dine.add_box(5.80, 6.40, 10.50, 11.00, 2.484, Z_L1_CEIL - GAP, mats["stainless"])
    mb_dine.add_box(7.80, 9.10, 10.36, 11.26, 0.024, 2.22, mats["stainless"])          # commercial fridge on 100% solid wall!
    for fu in (8.38, 8.52):
        mb_dine.add_box(fu - 0.02, fu + 0.02, 11.265, 11.30, 1.05, 1.72, mats["chrome"])
    # Central Stainless Prep Island w/ Toe-kick, Articulated Oak Shaker Doors, Brass Pulls, Sink & Cutting Board!
    mb_dine.add_box(4.66, 8.54, 13.86, 15.34, 0.024, 0.095, mats["iron_black"])
    mb_dine.add_box(4.60, 8.60, 13.80, 15.40, 0.10, 0.88, mats["trim_white"])
    for k in range(5):
        du0 = 4.70 + k * 0.76
        mb_dine.add_box(du0, du0 + 0.70, 15.404, 15.424, 0.14, 0.82, mats["oak"])
        mb_dine.add_box(du0 + 0.56, du0 + 0.59, 15.428, 15.448, 0.62, 0.74, mats["brass"])
    mb_dine.add_box(4.52, 8.68, 13.72, 15.48, 0.884, 0.93, mats["stainless"])
    mb_dine.add_box(4.90, 5.65, 14.30, 14.95, 0.934, 0.96, mats["oak"])                # cutting board
    mb_dine.add_cyl_z(7.85, 14.60, 0.934, 1.08, 0.16, mats["porcelain"], segs=16, r_top=0.20)
    mb_dine.add_box(6.15, 7.05, 14.30, 14.90, 0.932, 0.94, mats["chrome"])             # 2-bay sink
    mb_dine.add_cyl_z(6.60, 14.12, 0.934, 1.24, 0.018, mats["chrome"], segs=10)
    mb_dine.add_box(6.58, 6.62, 14.12, 14.32, 1.244, 1.27, mats["chrome"])
    # Articulated East Perimeter Counter w/ Oak Shaker Doors, Brass Pulls, Microwave & Stacked Plates!
    mb_dine.add_box(11.34, 11.96, 13.00, 17.80, 0.024, 0.095, mats["iron_black"])
    mb_dine.add_box(11.28, 12.00, 12.96, 17.84, 0.10, 0.84, mats["trim_white"])
    for k in range(6):
        dv0 = 13.06 + k * 0.78
        mb_dine.add_box(11.256, 11.276, dv0, dv0 + 0.72, 0.14, 0.78, mats["oak"])
        mb_dine.add_box(11.232, 11.252, dv0 + 0.56, dv0 + 0.59, 0.58, 0.70, mats["brass"])
    mb_dine.add_box(11.24, 12.00, 12.92, 17.88, 0.844, 0.885, mats["stainless"])
    mb_dine.add_box(11.34, 11.92, 13.50, 14.30, 0.890, 1.26, mats["stainless"])        # commercial microwave
    mb_dine.add_cyl_z(11.60, 15.60, 0.890, 1.06, 0.14, mats["porcelain"], segs=14)
    for tu in (4.5, 8.8):
        mb_dine.add_box(tu - 0.75, tu + 0.75, 14.25, 14.95, Z_L1_CEIL - 0.025, Z_L1_CEIL - GAP, mats["stainless"])
        mb_dine.add_box(tu - 0.68, tu + 0.68, 14.32, 14.88, Z_L1_CEIL - 0.032, Z_L1_CEIL - 0.026, mats["led_warm"])

    # =========================================================================
    # 7. ACADEMIC STUDY LIBRARY (U = +1.15..+12.02, V = +6.26..+10.14, int_06!)
    # =========================================================================
    mb_study.add_box(4.50, 8.50, 10.06, 10.13, 1.15, 2.48, mats["walnut"])
    mb_study.add_quad_uv((4.56, 10.054, 1.22), (8.44, 10.054, 1.22),
                         (8.44, 10.054, 2.42), (4.56, 10.054, 2.42), mats["tex_study"])
    mb_study.add_box(2.00, 11.20, 6.75, 9.65, 0.022, 0.032, mats["rug_stone"])
    # Stocked Walnut Bookcases along South Study Wall (V = 6.30..6.70, clear of doorway 2.8..4.8!)
    mb_study.add_box(5.60, 10.40, 6.30, 6.70, 0.024, 2.15, mats["walnut"])
    for sh_z in (0.48, 0.96, 1.44, 1.88):
        for bk in range(14):
            bcol = [mats["cardinal"], mats["stone_fab"], mats["oak"], mats["fabric_cream"]][bk % 4]
            bu = 5.74 + bk * 0.32
            mb_study.add_box(bu, bu + 0.24, 6.704, 6.74, sh_z - 0.30, sh_z - 0.02, bcol)
    # 3 Oak Study Tables w/ Glowing Laptops, Sculpted Emerald-Glass Bankers Lamps & 5-Star Swivel Chairs!
    for stu in (3.6, 6.8, 10.0):
        stv = 8.20
        mb_study.add_box(stu - 1.15, stu + 1.15, stv - 0.58, stv + 0.58, 0.72, 0.77, mats["oak"])
        for lu in (stu - 1.02, stu + 1.02):
            for lv in (stv - 0.46, stv + 0.46):
                mb_study.add_cyl_z(lu, lv, 0.036, 0.715, 0.026, mats["walnut"], segs=8)
        for cu in (stu - 0.55, stu + 0.55):
            add_swivel_chair(mb_study, cu, stv - 0.92, 0.036,   0.0, mats["cardinal_fab"], mats["chrome"])
            add_swivel_chair(mb_study, cu, stv + 0.92, 0.036, 180.0, mats["charcoal_fab"], mats["chrome"])
            mb_study.add_box(cu - 0.16, cu + 0.16, stv - 0.36, stv - 0.12, 0.774, 0.792, mats["stainless"])
            mb_study.add_box(cu - 0.16, cu + 0.16, stv - 0.115, stv - 0.095, 0.794, 1.02, mats["iron_black"])
            mb_study.add_quad_uv((cu - 0.14, stv - 0.120, 0.81), (cu + 0.14, stv - 0.120, 0.81),
                                 (cu + 0.14, stv - 0.120, 1.00), (cu - 0.14, stv - 0.120, 1.00), mats["tex_laptop"])
        mb_study.add_cyl_z(stu, stv, 0.774, 0.805, 0.088, mats["brass"], segs=14, r_top=0.068)
        mb_study.add_cyl_z(stu, stv, 0.809, 1.055, 0.016, mats["brass"], segs=10)
        mb_study.add_cyl_u(stu - 0.13, stu + 0.13, stv, 1.154, 0.048, mats["emerald_glass"], segs=14)
        mb_study.add_cyl_u(stu - 0.09, stu + 0.09, stv, 1.080, 0.018, mats["led_warm"], segs=8)
    for cu in (4.6, 9.0):
        _add_chandelier(mb_study, cu, 8.2, Z_L1_CEIL, mats, drop=0.50)

    # =========================================================================
    # 8. 1F GUEST / LADIES' ADA RESTROOM (U = +6.68..+12.00, V = +2.28..+6.12, int_07!)
    # =========================================================================
    mb_study.add_box(6.74, 11.98, 2.28, 2.32, 0.024, 1.72, mats["subway_tile"])
    mb_study.add_box(6.74, 11.98, 6.08, 6.12, 0.024, 1.72, mats["subway_tile"])
    mb_study.add_box(11.96, 12.00, 2.33, 6.07, 0.024, 0.78, mats["subway_tile"])       # below frosted East window!
    mb_study.add_box(6.69, 6.73, 2.33, 3.31, 0.024, 1.72, mats["subway_tile"])
    mb_study.add_box(6.69, 6.73, 4.49, 6.07, 0.024, 1.72, mats["subway_tile"])
    mb_study.add_box(6.74, 11.98, 2.28, 2.325, 1.724, 1.76, mats["marble_wht"])
    mb_study.add_box(6.74, 11.98, 6.075, 6.12, 1.724, 1.76, mats["marble_wht"])
    # 2-Sink Walnut/Marble Recessed Porcelain Vanity along South Wall (U = 7.6..11.0, V = 2.34..2.98)
    mb_study.add_box(7.64, 10.96, 2.36, 2.88, 0.024, 0.095, mats["iron_black"])
    mb_study.add_box(7.64, 10.96, 2.36, 2.94, 0.10, 0.71, mats["walnut"])
    for k in range(4):
        du0 = 7.70 + k * 0.81
        mb_study.add_box(du0, du0 + 0.76, 2.944, 2.964, 0.14, 0.68, mats["oak"])
        mb_study.add_box(du0 + 0.62, du0 + 0.65, 2.968, 2.988, 0.52, 0.64, mats["brass"])
    _add_recessed_vanity(mb_study, 7.60, 11.00, 2.34, 2.98, 0.88, [8.55, 10.05], mats)
    mb_study.add_box(7.65, 10.95, 2.33, 2.36, 1.14, 2.08, mats["brass"])
    mb_study.add_box(7.70, 10.90, 2.364, 2.382, 1.19, 2.03, mats["mirror"])
    mb_study.add_box(7.90, 10.70, 2.36, 2.44, 2.12, 2.22, mats["led_warm"])
    # Prominently visible Brushed Stainless Paper Towel Dispenser & Waste Bin on solid East pier (V = 2.65..3.15!)
    mb_study.add_box(11.80, 11.94, 2.65, 3.10, 1.15, 1.58, mats["stainless"])
    mb_study.add_box(11.64, 11.94, 2.65, 3.10, 0.024, 0.64, mats["stainless"])
    # Grounded Charcoal Toilet Stalls along North Wall (U=6.74..11.88, V=4.96..6.06, clear of East window!):
    # Stall 1 (LEFT, flush against tiled West wall U=6.74..9.45 -> ZERO foreground panel!) = WIDE-OPEN ADA; Stall 2 = closed!
    for pu in (9.45, 11.84):
        mb_study.add_box(pu - 0.07, pu + 0.07, 4.96, 5.02, 0.024, 2.10, mats["charcoal_fab"])
    mb_study.add_box(9.42, 9.48, 5.03, 6.06, 0.24, 2.06, mats["charcoal_fab"])
    mb_study.add_cyl_z(9.45, 5.55, 0.024, 0.236, 0.022, mats["chrome"], segs=10)
    mb_study.add_box(6.74, 11.91, 4.96, 5.02, 2.105, 2.16, mats["chrome"])
    # Stall 1 ADA door hinged on center divider swung cleanly open along divider (0% obstruction!) + Stall 2 closed door!
    mb_study.add_rot_box(9.28, 5.44, 1.15, 0.78, 0.036, 1.76, 84.0, mats["charcoal_fab"])
    mb_study.add_box(9.54, 11.75, 4.97, 5.01, 0.26, 2.04, mats["charcoal_fab"])
    for tu in (8.15, 10.65):
        mb_study.add_cyl_z(tu, 5.58, 0.024, 0.34, 0.14, mats["porcelain"], segs=18, r_top=0.11)
        mb_study.add_cyl_z(tu, 5.54, 0.344, 0.44, 0.195, mats["porcelain"], segs=22, r_top=0.20)
        mb_study.add_cyl_z(tu, 5.54, 0.444, 0.465, 0.19, mats["porcelain"], segs=22)
        mb_study.add_box(tu - 0.22, tu + 0.22, 5.80, 6.04, 0.445, 0.86, mats["porcelain"])
        mb_study.add_cyl_z(tu, 5.74, 0.47, 0.70, 0.022, mats["chrome"], segs=10)
        mb_study.add_cyl_u(tu - 0.54, tu + 0.54, 6.04, 0.90, 0.020, mats["chrome"], segs=10)
    mb_study.add_cyl_v(6.78, 5.10, 5.95, 0.90, 0.020, mats["chrome"], segs=10)
    mb_study.add_box(6.74, 6.84, 5.28, 5.46, 0.64, 0.76, mats["stainless"])
    # Visible Brushed-Brass & Warm LED Flush Ceiling Fixture clearly in upper camera frame!
    mb_study.add_box(8.55, 10.25, 3.65, 4.35, Z_L1_CEIL - 0.035, Z_L1_CEIL - GAP, mats["brass"])
    mb_study.add_box(8.62, 10.18, 3.72, 4.28, Z_L1_CEIL - 0.052, Z_L1_CEIL - 0.038, mats["led_warm"])

    # 1F Hallway Connector Furnishing (U=1.2..6.5, V=2.2..6.1 -> 100% populated L1 plan!)
    mb_study.add_box(2.30, 5.40, 2.75, 5.65, 0.022, 0.032, mats["rug_stone"])
    mb_study.add_box(5.75, 6.45, 2.35, 3.25, 0.44, 0.49, mats["oak"])                  # coat bench
    for lu in (5.84, 6.36):
        for lv in (2.44, 3.16):
            mb_study.add_cyl_z(lu, lv, 0.024, 0.435, 0.024, mats["walnut"], segs=8)
    mb_study.add_box(5.80, 6.45, 4.75, 5.95, 0.78, 0.83, mats["marble_wht"])           # hall console
    for lu in (5.88, 6.38):
        for lv in (4.84, 5.86):
            mb_study.add_cyl_z(lu, lv, 0.024, 0.775, 0.022, mats["brass"], segs=8)

    # =========================================================================
    # 9. INVISIBLE NATIVE CYCLES AREA LIGHTS (L1 COMMONS!)
    # =========================================================================
    for lname, lu, lv, lz, su, sv, en in [
        ("ASP_L1_Foyer",   -18.6, -5.0, 2.86, 2.4, 4.0, 320.0),
        ("ASP_L1_Parlor",  -11.8, -4.0, 2.86, 4.2, 4.0, 440.0),
        ("ASP_L1_Rec",      -3.0, -4.4, 2.86, 3.2, 3.6, 360.0),
        ("ASP_L1_Dining",    6.2, -4.2, 2.86, 4.4, 4.8, 440.0),
        ("ASP_L1_Hall",      3.8,  4.2, 2.86, 2.0, 2.4, 220.0),
        ("ASP_L1_Restroom",  9.3,  4.2, 2.86, 2.6, 2.0, 340.0),
        ("ASP_L1_Study",     6.6,  8.2, 2.86, 4.4, 2.2, 360.0),
        ("ASP_L1_Kitchen",   6.6, 14.5, 2.86, 4.4, 4.2, 420.0),
    ]:
        add_invisible_area_light(lname, coll, root_obj, lu, lv, lz, su, sv, en, (1.0, 0.96, 0.90))

    return [
        mb_shell.finish(coll, root_obj),
        mb_foyer.finish(coll, root_obj),
        mb_dine.finish(coll, root_obj),
        mb_study.finish(coll, root_obj),
    ]
