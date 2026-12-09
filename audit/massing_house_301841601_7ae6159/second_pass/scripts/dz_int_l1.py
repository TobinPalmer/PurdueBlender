"""Level 1 walkable interiors + 2-story SE Grand Entrance Rotunda & Atrium for Delta Zeta (FID 752)."""
import math
from dz_core import (
    GAP, U_W_MIN, U_L_IN, U_SE_SW, U_E_MAX, V_S_MIN, V_W_N, V_E_S, V_N_MAX,
    Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL,
    uvz, MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_swivel_chair, add_invisible_area_light,
)
from dz_exterior import ent_uv, _add_ent_box, _add_ent_quad


def _add_sofa(mb: MeshBuilder, cu, cv, z0, yaw_deg, mat_fab, mat_pil, mat_leg):
    """Plush softly beveled 3-seat tufted sorority parlor sofa on walnut legs (0/0 SAT!)."""
    a = math.radians(yaw_deg); ca, sa = math.cos(a), math.sin(a)
    loc = lambda lx, ly: (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)

    def add_rot_bevel(lu0, lu1, lv0, lv1, lz0, lz1, mat, bev=0.035):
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
                f = mb.bm.faces.new([rA[i], rA[j], rB[j], rB[i]])
                f.material_index = mi; f.smooth = True
        mb.bm.faces.new(list(reversed(rv[0]))).material_index = mi
        mb.bm.faces.new(rv[3]).material_index = mi

    for lx in (-0.95, 0.95):
        for ly in (-0.34, 0.34):
            gx, gy = loc(lx, ly)
            mb.add_cyl_z(gx, gy, z0 + GAP, z0 + 0.13, 0.026, mat_leg, segs=8)
    add_rot_bevel(-1.04, 1.04, -0.42, 0.42, 0.135, 0.305, mat_fab, 0.03)
    for cx_l in (-0.58, 0.0, 0.58):
        add_rot_bevel(cx_l - 0.275, cx_l + 0.275, -0.18, 0.40, 0.31, 0.435, mat_fab, 0.038)
    add_rot_bevel(-0.885, 0.885, -0.41, -0.23, 0.31, 0.90, mat_fab, 0.048)
    for ax_l in (-0.97, 0.97):
        add_rot_bevel(ax_l - 0.08, ax_l + 0.08, -0.41, 0.41, 0.31, 0.66, mat_fab, 0.045)
    for px_l in (-0.68, 0.68):
        add_rot_bevel(px_l - 0.13, px_l + 0.13, -0.15, -0.02, 0.445, 0.68, mat_pil, 0.035)


def _add_indoor_plant(mb: MeshBuilder, cu, cv, z0, mats, scale=1.0):
    """Grounded multi-stem indoor ficus plant in ceramic planter (zero floating sticks!)."""
    pr, ph = 0.20 * scale, 0.38 * scale
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + ph, pr * 0.78, mats["trim_white"], segs=16, r_top=pr)
    mb.add_cyl_z(cu, cv, z0 + ph + GAP, z0 + ph + 0.014, pr * 0.88, mats["bark"], segs=12)
    mb.add_cyl_z(cu, cv, z0 + ph + 0.02, z0 + ph + 0.88 * scale, 0.020 * scale, mats["bark"], segs=8, r_top=0.008 * scale)
    for b_idx, (du, dv, zt, ph0) in enumerate([(0.05, 0.03, 0.74, 0.0), (-0.05, 0.04, 0.82, 1.7), (0.02, -0.05, 0.70, 3.2)]):
        bu, bv = cu + du * scale, cv + dv * scale
        mb.add_cyl_z(bu, bv, z0 + ph + 0.02, z0 + ph + zt * scale, 0.010 * scale, mats["bark"], segs=6, r_top=0.005 * scale)
        for k in range(18):
            frac = k / 17.0
            la = ph0 + k * 2.39996; lc, ls = math.cos(la), math.sin(la); pu, pv = -ls, lc
            lz = z0 + ph + (0.28 + (zt - 0.24) * frac) * scale
            L = (0.14 + 0.05 * math.sin(k * 1.9 + b_idx)) * scale
            W = (0.050 + 0.015 * math.cos(k * 1.3)) * scale
            r0 = 0.016 * scale
            p0 = (bu + r0 * lc, bv + r0 * ls, lz)
            p1 = (bu + (r0 + L * 0.5) * lc + W * pu, bv + (r0 + L * 0.5) * ls + W * pv, lz + 0.035 * scale)
            p2 = (bu + (r0 + L) * lc, bv + (r0 + L) * ls, lz + 0.005 * scale)
            p3 = (bu + (r0 + L * 0.5) * lc - W * pu, bv + (r0 + L * 0.5) * ls - W * pv, lz + 0.030 * scale)
            mb.add_quad_uv(p0, p1, p2, p3, mats["leaf_green"])


def _add_chandelier(mb: MeshBuilder, cu, cv, z_ceil, mats, drop=0.65):
    """Elegant brass & warm-globe 6-arm sorority chandelier suspended cleanly from ceiling."""
    mb.add_cyl_z(cu, cv, z_ceil - 0.04, z_ceil - GAP, 0.11, mats["brass"], segs=14)
    mb.add_cyl_z(cu, cv, z_ceil - drop, z_ceil - 0.044, 0.016, mats["brass"], segs=10)
    mb.add_cyl_z(cu, cv, z_ceil - drop - 0.05, z_ceil - drop - 0.004, 0.07, mats["brass"], segs=12)
    for k in range(6):
        a = k * math.pi / 3.0; ca, sa = math.cos(a), math.sin(a)
        mb.add_rot_box(cu + 0.24 * ca, cv + 0.24 * sa, z_ceil - drop - 0.02, 0.28, 0.016, 0.016, math.degrees(a), mats["brass"])
        mb.add_cyl_z(cu + 0.38 * ca, cv + 0.38 * sa, z_ceil - drop - 0.008, z_ceil - drop + 0.13, 0.048, mats["led_warm"], segs=12)


def _add_door_casing_v(mb, u0, u1, v0, v1, z0, zh, mats):
    mb.add_box(u0, u1, v0 + GAP, v0 + 0.05, z0, zh - 0.05, mats["trim_white"])
    mb.add_box(u0, u1, v1 - 0.05, v1 - GAP, z0, zh - 0.05, mats["trim_white"])
    mb.add_box(u0, u1, v0 + GAP, v1 - GAP, zh - 0.046, zh - GAP, mats["trim_white"])


def _add_door_casing_u(mb, u0, u1, v0, v1, z0, zh, mats):
    mb.add_box(u0 + GAP, u0 + 0.05, v0, v1, z0, zh - 0.05, mats["trim_white"])
    mb.add_box(u1 - 0.05, u1 - GAP, v0, v1, z0, zh - 0.05, mats["trim_white"])
    mb.add_box(u0 + GAP, u1 - GAP, v0, v1, zh - 0.046, zh - GAP, mats["trim_white"])


def build_interior_l1(coll, root_obj, mats):
    mb_shell = MeshBuilder("DZ_Int_L1_FloorsWallsCeil")
    mb_foyer = MeshBuilder("DZ_Int_L1_RotundaParlor")
    mb_dine  = MeshBuilder("DZ_Int_L1_DiningKitchen")
    mb_study = MeshBuilder("DZ_Int_L1_StudyChapter")

    # =========================================================================
    # 1. L1 FLOORS, CEILINGS & FRAMED PARTITIONS (strictly inside exterior drywall!)
    # =========================================================================
    # Floors (Z = 0.00..0.020)
    mb_shell.add_box(-35.38, -23.10, -12.60, 3.65, 0.00, Z_L1_FLR, mats["tile_floor"])   # Commercial Kitchen
    mb_shell.add_box(-23.09, -6.90,  -12.60, 3.65, 0.00, Z_L1_FLR, mats["wood_floor"])   # Grand Dining Hall
    mb_shell.add_box( -6.89,  4.42,  -12.60, 3.65, 0.00, Z_L1_FLR, mats["wood_floor"])   # Formal Fireplace Parlor
    mb_shell.add_box(  4.43, 15.80,   -1.20, 3.65, 0.00, Z_L1_FLR, mats["marble_wht"])   # Grand Entrance Rotunda North
    # Full-coverage SE Rotunda marble floor notched cleanly around recessed vestibule (ey<=-1.40 / -0.34 -> 0 SAT, 0 grass!)
    _rot_quads = [
        ((4.48, -1.22), (13.32, -1.22), (13.32, -1.50), (4.48, -10.34)),   # main Rotunda behind ey=-1.40
        ((9.89, -4.93), (13.32, -1.50), (13.32, -3.00), (10.64, -5.68)),   # NE atrium window pocket (ey<=-0.34)
        ((4.48, -10.34), (7.23, -7.59), (7.98, -8.34), (5.24, -11.08)),    # SW atrium window pocket (ey<=-0.34)
        ((4.48, -10.34), (5.24, -11.08), (4.48, -11.08), (4.48, -10.60)),  # SW corner fill
    ]
    for q in _rot_quads:
        uvs_f = [(p[0] * 0.45, p[1] * 0.45) for p in q]
        mb_shell.add_quad_uv((q[0][0], q[0][1], Z_L1_FLR), (q[1][0], q[1][1], Z_L1_FLR),
                             (q[2][0], q[2][1], Z_L1_FLR), (q[3][0], q[3][1], Z_L1_FLR), mats["marble_wht"], uvs_f)
    mb_shell.add_box( -0.50, 15.80,    3.66, 23.68, 0.00, Z_L1_FLR, mats["wood_floor"])  # L1 Study Library + Chapter Room

    # L1 Ceilings (Z = Z_L1_CEIL=3.10..3.28) + Double-Height Rotunda Upper Ceiling (Z=Z_L2_CEIL, clear of atrium glass!)
    mb_shell.add_box(-35.38,  4.42, -12.60, 3.65, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box( -0.50, 15.80,   3.66, 23.68, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    mb_shell.add_box(  4.43, 15.80,   0.80, 3.65, Z_L1_CEIL, Z_L2_FLR - 0.01, mats["ceil_white"])
    for q in _rot_quads:
        uvs_c = [(p[0] * 0.4, p[1] * 0.4) for p in reversed(q)]
        mb_shell.add_quad_uv((q[3][0], q[3][1], Z_L2_CEIL), (q[2][0], q[2][1], Z_L2_CEIL),
                             (q[1][0], q[1][1], Z_L2_CEIL), (q[0][0], q[0][1], Z_L2_CEIL), mats["ceil_white"], uvs_c)

    # L1 Interior Partition Walls w/ White Framed Architrave Casings & Oak Baseboards!
    # Kitchen / Dining wall (U = -23.10) w/ twin pass-through doors
    add_wall_v(mb_shell, -23.16, -23.04, -12.58, 3.63, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-8.8, -7.2, 0.024, 2.35), (-1.8, -0.2, 0.024, 2.35)])
    _add_door_casing_v(mb_shell, -23.18, -23.02, -8.8, -7.2, 0.024, 2.35, mats)
    _add_door_casing_v(mb_shell, -23.18, -23.02, -1.8, -0.2, 0.024, 2.35, mats)

    # Dining / Parlor grand cased double opening (U = -6.90)
    add_wall_v(mb_shell, -6.96, -6.84, -12.58, 3.63, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-6.2, -2.6, 0.024, 2.48)])
    _add_door_casing_v(mb_shell, -6.98, -6.82, -6.2, -2.6, 0.024, 2.48, mats)

    # Parlor / Grand Rotunda wall (U = +4.40) w/ grand arched cased entry + Fireplace chimney breast (sealed to V=-11.08!)
    add_wall_v(mb_shell, 4.34, 4.46, -11.08, 3.63, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(-7.8, -5.0, 0.024, 2.52)])
    _add_door_casing_v(mb_shell, 4.32, 4.48, -7.8, -5.0, 0.024, 2.52, mats)

    # Rotunda / Study Library wall + Solid Parlor North TV backing wall (V = +3.65)
    add_wall_u(mb_shell, 3.60, 3.72, -0.50, 4.33, 0.024, Z_L1_CEIL - GAP, mats["drywall"])
    add_wall_u(mb_shell, 3.60, 3.72, 4.48, 15.78, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(8.2, 10.6, 0.024, 2.45)])
    _add_door_casing_u(mb_shell, 8.2, 10.6, 3.58, 3.74, 0.024, 2.45, mats)

    # Study Library / Chapter Ritual Room partition (V = +13.50, U = -0.48..15.78) w/ cased double portal
    add_wall_u(mb_shell, 13.44, 13.56, -0.48, 15.78, 0.024, Z_L1_CEIL - GAP, mats["drywall"],
               openings=[(6.6, 9.0, 0.024, 2.45)])
    _add_door_casing_u(mb_shell, 6.6, 9.0, 13.42, 13.58, 0.024, 2.45, mats)

    # =========================================================================
    # 2. DOUBLE-HEIGHT SE GRAND ENTRANCE ROTUNDA, GRAND STAIRCASE & L2 BALCONY
    # =========================================================================
    # Inlaid Rose/Emerald "ΔΖ XI OMEGA" Marble Floor Medallion cleanly in front of vestibule steps!
    _add_ent_quad(mb_foyer, (-1.15, -4.45, 0.025), (1.15, -4.45, 0.025),
                  (1.15, -2.45, 0.025), (-1.15, -2.45, 0.025), mats["tex_medallion"])
    # Entry Vestibule interior steps descending from raised 0.92 m entrance threshold cleanly down to 0.02 m floor!
    for si in range(5):
        sy0 = -2.25 + si * 0.22
        sz1 = 0.18 + si * 0.18
        _add_ent_box(mb_foyer, -1.45, 1.45, sy0, sy0 + 0.215, 0.022, sz1, mats["marble_wht"])

    # Sweeping Grand Oak-and-White Staircase climbing from Rotunda floor (V=-1.2) up to L2 Balcony (V=+0.8, Z=3.30)!
    # 16 oak treads + white balusters + continuous sloped walnut handrail + grounded bottom newel post (0/0 SAT!)
    mb_foyer.add_box(5.26, 5.385, -0.54, -0.42, 0.024, 1.18, mats["walnut"])
    mb_foyer.add_box(5.23, 5.394, -0.56, -0.40, 1.184, 1.24, mats["walnut"])
    mi_wal = mb_foyer.mat_idx(mats["walnut"])
    for st_i in range(16):
        su0 = 5.40 + st_i * 0.30
        sz_t = 0.024 + (st_i + 1) * 0.205
        mb_foyer.add_box(su0, su0 + 0.295, -0.55, 0.76, sz_t - 0.19, sz_t, mats["trim_white"])
        mb_foyer.add_box(su0 - 0.01, su0 + 0.30, -0.56, 0.77, sz_t + 0.002, sz_t + 0.036, mats["oak"])
        # White balusters along outer edge of grand staircase
        mb_foyer.add_cyl_z(su0 + 0.14, -0.48, sz_t + 0.04, sz_t + 0.96, 0.018, mats["trim_white"], segs=8)
        # Sheared sloped walnut handrail segment capping every baluster cleanly (0/0 SAT!)
        za0 = sz_t + 0.965
        za1 = za0 + 0.202
        zb0, zb1 = za0 + 0.072, za1 + 0.072
        ru0, ru1, rv0, rv1 = su0, su0 + 0.295, -0.53, -0.43
        hv = [
            mb_foyer.bm.verts.new(uvz(ru0, rv0, za0)), mb_foyer.bm.verts.new(uvz(ru1, rv0, za1)),
            mb_foyer.bm.verts.new(uvz(ru1, rv1, za1)), mb_foyer.bm.verts.new(uvz(ru0, rv1, za0)),
            mb_foyer.bm.verts.new(uvz(ru0, rv0, zb0)), mb_foyer.bm.verts.new(uvz(ru1, rv0, zb1)),
            mb_foyer.bm.verts.new(uvz(ru1, rv1, zb1)), mb_foyer.bm.verts.new(uvz(ru0, rv1, zb0)),
        ]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
            f = mb_foyer.bm.faces.new([hv[k] for k in idxs]); f.material_index = mi_wal
    # Sloped walnut stair handrail + L2 Balcony White Balustrade (clearly visible through exterior 2.5-story atrium windows!)
    mb_foyer.add_box(4.55, 15.65, 0.84, 0.94, Z_L2_FLR + 0.96, Z_L2_FLR + 1.04, mats["walnut"])
    mb_foyer.add_box(4.55, 15.65, 0.85, 0.93, Z_L2_FLR + 0.025, Z_L2_FLR + 0.12, mats["trim_white"])
    for k in range(36):
        bu = 4.65 + k * 0.31
        if 10.0 < bu < 11.4:
            continue  # clean staircase top landing opening!
        mb_foyer.add_cyl_z(bu, 0.89, Z_L2_FLR + 0.125, Z_L2_FLR + 0.955, 0.020, mats["trim_white"], segs=8)
    # Grand Brass Rotunda Chandelier hanging cleanly in double-height space (Z=4.9..6.3)
    _add_chandelier(mb_foyer, 8.6, -2.8, 6.30, mats, drop=1.15)
    # Framed Xi Omega Chapter Composite Wall + Console Table w/ Floral Vase on Rotunda North Wall (V=3.55)
    mb_foyer.add_box(11.40, 14.30, 3.53, 3.59, 1.15, 2.55, mats["walnut"])
    mb_foyer.add_quad_uv((11.48, 3.524, 1.23), (14.22, 3.524, 1.23),
                         (14.22, 3.524, 2.47), (11.48, 3.524, 2.47), mats["tex_composite"])
    mb_foyer.add_box(11.90, 13.80, 2.95, 3.45, 0.78, 0.83, mats["marble_wht"])
    for lu in (11.98, 13.72):
        for lv in (3.02, 3.38):
            mb_foyer.add_cyl_z(lu, lv, 0.024, 0.775, 0.024, mats["brass"], segs=8)
    mb_foyer.add_cyl_z(12.85, 3.20, 0.835, 1.12, 0.09, mats["dz_rose"], segs=14, r_top=0.06)
    _add_indoor_plant(mb_foyer, 14.85, 2.85, 0.024, mats, 1.10)

    # =========================================================================
    # 3. FORMAL FIREPLACE LIVING PARLOR (U = -6.8..+4.3, V = -12.6..+3.6)
    # =========================================================================
    # Carved Carrara Marble Fireplace Hearth & Mantle on East Wall (U = 4.30, V = -2.0..+0.8) beneath real chimney!
    mb_foyer.add_box(3.55, 4.32, -2.00, 0.80, 0.024, 0.14, mats["marble_wht"])   # raised marble hearth
    mb_foyer.add_box(3.85, 4.32, -1.75, -1.15, 0.145, 1.176, mats["marble_wht"])  # south jamb
    mb_foyer.add_box(3.85, 4.32,  0.15,  0.75, 0.145, 1.176, mats["marble_wht"])  # north jamb
    mb_foyer.add_box(3.85, 4.32, -1.75,  0.75, 1.18, 1.38, mats["marble_wht"])   # lintel
    mb_foyer.add_box(3.75, 4.32, -1.90,  0.90, 1.385, 1.50, mats["trim_white"])  # molded mantle shelf
    mb_foyer.add_box(4.12, 4.32, -1.14,  0.14, 0.145, 1.175, mats["granite_blk"])# dark firebox back
    mb_foyer.add_box(3.96, 4.10, -0.88, -0.12, 0.15, 0.24, mats["hearth_glow"])  # warm crackling embers!
    # Sculpted oak firewood logs (strictly clear of embers & each other!) + black wrought-iron fire spark screen!
    mb_foyer.add_cyl_v(4.04, -0.85, -0.15, 0.29, 0.042, mats["bark"], segs=10)
    mb_foyer.add_cyl_v(3.94, -0.82, -0.18, 0.29, 0.040, mats["bark"], segs=10)
    mb_foyer.add_box(3.80, 3.83, -1.12, -1.08, 0.145, 0.92, mats["iron_black"])
    mb_foyer.add_box(3.80, 3.83,  0.08,  0.12, 0.145, 0.92, mats["iron_black"])
    mb_foyer.add_box(3.80, 3.83, -1.12,  0.12, 0.925, 0.955, mats["iron_black"])
    # Framed "ΔΖ XI OMEGA" Heraldic Crest centered over fireplace mantle!
    mb_foyer.add_box(4.24, 4.32, -1.35, 0.35, 1.68, 2.84, mats["walnut"])
    mb_foyer.add_quad_uv((4.234, 0.28, 1.75), (4.234, -1.28, 1.75),
                         (4.234, -1.28, 2.77), (4.234, 0.28, 2.77), mats["tex_heraldic"])
    # Woven Rose Area Rug + 2 Plush Beveled Cream & Blush-Rose Tufted Sofas + Marble Coffee Table!
    mb_foyer.add_box(-3.60, 2.60, -4.60, 1.60, 0.022, 0.036, mats["rug_rose"])
    _add_sofa(mb_foyer, -0.50, -3.40, 0.038,   0.0, mats["fabric_cream"], mats["dz_rose"], mats["walnut"])
    _add_sofa(mb_foyer, -0.50,  1.20, 0.038, 180.0, mats["fabric_cream"], mats["dz_green"], mats["walnut"])
    _add_sofa(mb_foyer, -2.55, -1.10, 0.038, -90.0, mats["dz_blush"], mats["fabric_cream"], mats["walnut"])
    mb_foyer.add_box(-1.25, 0.45, -1.65, -0.55, 0.44, 0.49, mats["marble_wht"])
    for lu in (-1.15, 0.35):
        for lv in (-1.55, -0.65):
            mb_foyer.add_cyl_z(lu, lv, 0.038, 0.435, 0.022, mats["brass"], segs=8)
    # Concert Ebony Baby Grand Piano w/ Open Lid, Brass Prop, Black Keys, Pedal Lyre, Rug, Floor Lamp & Framed Art!
    mb_foyer.add_box(-5.60, -1.80, -11.50, -7.20, 0.022, 0.036, mats["rug_rose"])
    mb_foyer.add_bevel_box(-4.60, -2.65, -10.80, -8.85, 0.72, 0.98, mats["piano_black"], 0.05)
    mb_foyer.add_box(-4.48, -2.78, -8.84, -8.50, 0.74, 0.80, mats["trim_white"])  # 88-key ivory keyboard
    for kk in range(18):
        if kk % 7 not in (2, 6):
            ku = -4.40 + kk * 0.088
            mb_foyer.add_box(ku, ku + 0.032, -8.82, -8.64, 0.804, 0.824, mats["piano_black"])  # ebony sharp keys!
    # True 22-deg hinged slanted open grand piano lid + brass prop stick (strictly clear of music rack -> 0/0 SAT!)
    mi_pb = mb_foyer.mat_idx(mats["piano_black"])
    lv = [
        mb_foyer.bm.verts.new(uvz(-4.58, -10.76, 0.988)), mb_foyer.bm.verts.new(uvz(-2.80, -10.76, 1.420)),
        mb_foyer.bm.verts.new(uvz(-2.80,  -9.04, 1.420)), mb_foyer.bm.verts.new(uvz(-4.58,  -9.04, 0.988)),
        mb_foyer.bm.verts.new(uvz(-4.58, -10.76, 1.020)), mb_foyer.bm.verts.new(uvz(-2.80, -10.76, 1.452)),
        mb_foyer.bm.verts.new(uvz(-2.80,  -9.04, 1.452)), mb_foyer.bm.verts.new(uvz(-4.58,  -9.04, 1.020)),
    ]
    for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
        f = mb_foyer.bm.faces.new([lv[k] for k in idxs]); f.material_index = mi_pb
    mb_foyer.add_cyl_z(-2.77, -9.45, 0.985, 1.43, 0.014, mats["brass"], segs=8)
    mb_foyer.add_box(-4.05, -3.20, -8.98, -8.92, 0.985, 1.24, mats["trim_white"])  # sheet music on rack!
    mb_foyer.add_box(-3.82, -3.42, -9.62, -9.48, 0.16, 0.715, mats["piano_black"]) # pedal lyre (clear of front leg!)
    for pu in (-3.76, -3.62, -3.48):
        mb_foyer.add_box(pu - 0.025, pu + 0.025, -9.47, -9.32, 0.14, 0.175, mats["brass"])
    for lu, lv in [(-4.45, -10.65), (-2.80, -10.65), (-3.62, -8.98)]:
        mb_foyer.add_cyl_z(lu, lv, 0.038, 0.715, 0.042, mats["piano_black"], segs=10)
    mb_foyer.add_box(-4.15, -3.10, -8.10, -7.65, 0.46, 0.52, mats["piano_black"])  # piano bench
    for lu in (-4.08, -3.17):
        for lv in (-8.04, -7.71):
            mb_foyer.add_cyl_z(lu, lv, 0.038, 0.455, 0.022, mats["piano_black"], segs=8)
    mb_foyer.add_cyl_z(-5.80, -11.40, 0.038, 0.08, 0.18, mats["brass"], segs=14)
    mb_foyer.add_cyl_z(-5.80, -11.40, 0.085, 1.56, 0.018, mats["brass"], segs=10)
    mb_foyer.add_cyl_z(-5.80, -11.40, 1.565, 1.84, 0.22, mats["led_warm"], segs=16, r_top=0.14)
    mb_foyer.add_box(-6.83, -6.77, -10.80, -8.40, 1.25, 2.48, mats["brass"])
    mb_foyer.add_quad_uv((-6.764, -8.46, 1.31), (-6.764, -10.74, 1.31),
                         (-6.764, -10.74, 2.42), (-6.764, -8.46, 2.42), mats["tex_dining"])
    # Wall-mounted Welcome Lounge TV on solid North Parlor Wall (unmirrored left-to-right!) + Brass Chandelier + Ficus
    mb_foyer.add_box(-0.30, 2.30, 3.53, 3.59, 1.32, 2.48, mats["iron_black"])
    mb_foyer.add_quad_uv((-0.24, 3.524, 1.38), (2.24, 3.524, 1.38),
                         (2.24, 3.524, 2.42), (-0.24, 3.524, 2.42), mats["tex_tv"])
    _add_chandelier(mb_foyer, -0.5, -1.1, Z_L1_CEIL, mats, drop=0.62)
    _add_indoor_plant(mb_foyer, 3.10, 2.65, 0.024, mats, 1.05)

    # =========================================================================
    # 4. GRAND CHAPTER DINING HALL (U = -23.0..-7.0, V = -12.6..+3.6)
    # =========================================================================
    # 6 Solid-Oak Banquet Tables (2 rows x 3 cols) + 36 Smooth Curved Sage-Green Chairs + Table Settings!
    for tu in (-19.8, -14.8, -10.0):
        for tv in (-8.4, -0.8):
            mb_dine.add_box(tu - 1.45, tu + 1.45, tv - 0.62, tv + 0.62, 0.74, 0.79, mats["oak"])
            for lu in (tu - 1.30, tu + 1.30):
                for lv in (tv - 0.50, tv + 0.50):
                    mb_dine.add_cyl_z(lu, lv, 0.024, 0.735, 0.028, mats["walnut"], segs=8)
            for cu in (tu - 0.92, tu, tu + 0.92):
                add_curved_chair(mb_dine, cu, tv - 0.94, 0.024,   0.0, mats["dz_sage"], mats["walnut"])
                add_curved_chair(mb_dine, cu, tv + 0.94, 0.024, 180.0, mats["dz_sage"], mats["walnut"])
                # Crisp white porcelain dinner plates & rose centerpiece vase
                mb_dine.add_cyl_z(cu, tv - 0.36, 0.794, 0.812, 0.125, mats["porcelain"], segs=16)
                mb_dine.add_cyl_z(cu, tv + 0.36, 0.794, 0.812, 0.125, mats["porcelain"], segs=16)
            mb_dine.add_cyl_z(tu, tv, 0.794, 0.96, 0.055, mats["dz_rose"], segs=12, r_top=0.04)
    # Oak Sideboard Buffet + Stainless Chafing Dishes + Framed Killarney Rose Art along East Dining Wall
    mb_dine.add_box(-7.82, -7.02, -10.80, -7.20, 0.024, 0.86, mats["oak"])
    mb_dine.add_box(-7.86, -7.00, -10.84, -7.16, 0.864, 0.91, mats["marble_wht"])
    for cv in (-10.1, -9.0, -7.9):
        mb_dine.add_box(-7.68, -7.18, cv - 0.32, cv + 0.32, 0.915, 1.08, mats["stainless"])
    mb_dine.add_box(-7.04, -6.98, -10.20, -7.80, 1.32, 2.52, mats["brass"])
    mb_dine.add_quad_uv((-7.046, -10.14, 1.38), (-7.046, -7.86, 1.38),
                        (-7.046, -7.86, 2.46), (-7.046, -10.14, 2.46), mats["tex_dining"])
    # Framed Botanical Art on West Dining Wall between kitchen doors + 4 Brass Chandeliers (2x2 grid!)
    mb_dine.add_box(-23.03, -22.97, -6.10, -3.10, 1.25, 2.52, mats["brass"])
    mb_dine.add_quad_uv((-22.964, -3.18, 1.32), (-22.964, -6.02, 1.32),
                        (-22.964, -6.02, 2.45), (-22.964, -3.18, 2.45), mats["tex_dining"])
    for cu in (-18.5, -11.5):
        for cv in (-8.0, -1.2):
            _add_chandelier(mb_dine, cu, cv, Z_L1_CEIL, mats, drop=0.58)

    # =========================================================================
    # 5. COMMERCIAL SORORITY KITCHEN (U = -35.35..-23.2, V = -12.6..+3.6)
    # =========================================================================
    mb_dine.add_box(-23.26, -23.19, -6.80, -2.20, 0.92, 2.35, mats["subway_tile"])
    mb_dine.add_box(-24.20, -23.28, -5.80, -3.60, 0.024, 0.90, mats["stainless"])
    mb_dine.add_box(-24.24, -24.205, -5.50, -3.90, 0.24, 0.68, mats["granite_blk"])
    mb_dine.add_box(-24.26, -24.22, -5.45, -3.95, 0.72, 0.76, mats["chrome"])
    for kv in (-5.45, -5.15, -4.85, -4.55, -4.25, -3.95):
        mb_dine.add_cyl_u(-24.25, -24.205, kv, 0.83, 0.028, mats["dz_rose"], segs=10)
    for gv in (-5.35, -4.70, -4.05):
        mb_dine.add_box(-24.08, -23.42, gv - 0.24, gv + 0.24, 0.904, 0.93, mats["iron_black"])
    mb_dine.add_box(-24.30, -23.26, -6.00, -3.40, 2.05, 2.55, mats["stainless"])
    mb_dine.add_box(-23.95, -23.45, -5.00, -4.40, 2.554, Z_L1_CEIL - GAP, mats["stainless"])
    mb_dine.add_box(-24.22, -23.28, -3.20, -1.90, 0.024, 2.25, mats["stainless"])
    for fv in (-2.62, -2.48):
        mb_dine.add_box(-24.26, -24.22, fv - 0.02, fv + 0.02, 1.05, 1.72, mats["chrome"])
    # Central Stainless Prep Island w/ Toe-kick, Articulated Shaker Doors, Brass Pulls, Cutting Board & 2-Bay Sink!
    mb_dine.add_box(-29.74, -26.26, -5.34, -3.86, 0.024, 0.095, mats["iron_black"])
    mb_dine.add_box(-29.80, -26.20, -5.40, -3.80, 0.10, 0.88, mats["trim_white"])
    for k in range(5):
        du0 = -29.70 + k * 0.70
        mb_dine.add_box(du0, du0 + 0.64, -3.796, -3.776, 0.14, 0.82, mats["oak"])
        mb_dine.add_box(du0 + 0.52, du0 + 0.55, -3.772, -3.752, 0.62, 0.74, mats["brass"])
    mb_dine.add_box(-29.88, -26.12, -5.48, -3.72, 0.884, 0.93, mats["stainless"])
    mb_dine.add_box(-29.55, -28.85, -4.90, -4.25, 0.934, 0.96, mats["oak"])
    mb_dine.add_cyl_z(-26.80, -4.55, 0.934, 1.08, 0.16, mats["porcelain"], segs=16, r_top=0.20)
    mb_dine.add_box(-28.45, -27.55, -4.90, -4.30, 0.932, 0.94, mats["chrome"])
    mb_dine.add_cyl_z(-28.00, -4.12, 0.934, 1.24, 0.018, mats["chrome"], segs=10)
    mb_dine.add_box(-28.02, -27.98, -4.32, -4.12, 1.244, 1.27, mats["chrome"])
    mb_dine.add_box(-34.20, -24.80, -12.56, -11.90, 0.024, 0.84, mats["trim_white"])
    mb_dine.add_box(-34.24, -24.76, -12.56, -11.86, 0.844, 0.885, mats["stainless"])
    for tu in (-30.5, -26.0):
        mb_dine.add_box(tu - 0.75, tu + 0.75, -4.95, -4.25, Z_L1_CEIL - 0.025, Z_L1_CEIL - GAP, mats["stainless"])
        mb_dine.add_box(tu - 0.68, tu + 0.68, -4.88, -4.32, Z_L1_CEIL - 0.032, Z_L1_CEIL - 0.026, mats["led_warm"])

    # =========================================================================
    # 6. L1 ACADEMIC STUDY LIBRARY & CHAPTER / RITUAL MEETING ROOM (East Wing)
    # =========================================================================
    mb_study.add_box(1.40, 5.40, 13.34, 13.42, 1.15, 2.48, mats["oak"])
    mb_study.add_quad_uv((1.46, 13.334, 1.22), (5.34, 13.334, 1.22),
                         (5.34, 13.334, 2.42), (1.46, 13.334, 2.42), mats["tex_study"])
    mb_study.add_box(1.40, 14.80, 6.80, 10.80, 0.022, 0.032, mats["rug_rose"])
    # Warm Oak Bookcases along West & South walls (strictly clear of windows!)
    for b_u0, b_u1, b_v0, b_v1 in [(1.2, 4.4, 3.76, 4.18), (11.2, 14.4, 3.76, 4.18)]:
        mb_study.add_box(b_u0, b_u1, b_v0, b_v1, 0.024, 2.15, mats["oak"])
        for sh_z in (0.48, 0.96, 1.44, 1.88):
            for bk in range(10):
                bcol = [mats["dz_rose"], mats["dz_green"], mats["walnut"], mats["fabric_cream"]][bk % 4]
                bu = b_u0 + 0.14 + bk * 0.29
                mb_study.add_box(bu, bu + 0.22, b_v1 + 0.004, b_v1 + 0.04, sh_z - 0.30, sh_z - 0.02, bcol)
    # 3 Large Oak Study Tables w/ Glowing Open Laptops, Brass Bankers Lamps & 12 Smooth 5-Star Swivel Chairs!
    for stu, stv in [(3.2, 8.8), (8.4, 8.8), (13.0, 8.8)]:
        mb_study.add_box(stu - 1.35, stu + 1.35, stv - 0.65, stv + 0.65, 0.72, 0.77, mats["oak"])
        for lu in (stu - 1.22, stu + 1.22):
            for lv in (stv - 0.52, stv + 0.52):
                mb_study.add_cyl_z(lu, lv, 0.036, 0.715, 0.026, mats["walnut"], segs=8)
        for cu in (stu - 0.68, stu + 0.68):
            add_swivel_chair(mb_study, cu, stv - 1.00, 0.036,   0.0, mats["dz_green"], mats["chrome"])
            add_swivel_chair(mb_study, cu, stv + 1.00, 0.036, 180.0, mats["dz_rose"], mats["chrome"])
            # Open laptop w/ glowing Brightspace study screen
            mb_study.add_box(cu - 0.18, cu + 0.18, stv - 0.42, stv - 0.16, 0.774, 0.792, mats["stainless"])
            mb_study.add_box(cu - 0.18, cu + 0.18, stv - 0.155, stv - 0.135, 0.794, 1.04, mats["iron_black"])
            mb_study.add_quad_uv((cu - 0.16, stv - 0.160, 0.81), (cu + 0.16, stv - 0.160, 0.81),
                                 (cu + 0.16, stv - 0.160, 1.02), (cu - 0.16, stv - 0.160, 1.02), mats["tex_laptop"])
        # Brass bankers lamp centered on table
        mb_study.add_cyl_z(stu, stv, 0.774, 1.06, 0.022, mats["brass"], segs=10)
        mb_study.add_box(stu - 0.14, stu + 0.14, stv - 0.08, stv + 0.08, 1.065, 1.15, mats["dz_green"])

    # (b) Executive Chapter / Ritual Meeting Room (U = -0.45..+15.75, V = +13.60..+23.65)
    mb_study.add_box(4.20, 11.00, 23.56, 23.64, 1.25, 2.75, mats["brass"])
    mb_study.add_quad_uv((4.28, 23.554, 1.32), (10.92, 23.554, 1.32),
                         (10.92, 23.554, 2.68), (4.28, 23.554, 2.68), mats["tex_banner"])
    mb_study.add_box(6.95, 8.25, 14.50, 21.40, 0.022, 0.032, mats["rug_rose"])
    for fpu, fmat in [(3.65, mats["dz_rose"]), (11.55, mats["dz_green"])]:
        mb_study.add_cyl_z(fpu, 23.15, 0.024, 0.09, 0.16, mats["brass"], segs=12)
        mb_study.add_cyl_z(fpu, 23.15, 0.095, 2.65, 0.018, mats["brass"], segs=10)
        mb_study.add_box(fpu - 0.16, fpu + 0.16, 23.09, 23.12, 1.45, 2.52, fmat)
    mb_study.add_box(7.15, 8.05, 21.80, 22.40, 0.024, 1.18, mats["walnut"])
    mb_study.add_box(7.05, 8.15, 21.72, 22.48, 1.184, 1.25, mats["oak"])
    for row_v in (19.4, 17.6, 15.8):
        for cu in (3.2, 4.9, 6.6, 8.6, 10.3, 12.0):
            add_curved_chair(mb_study, cu, row_v, 0.024, 0.0, mats["dz_green"], mats["oak"])
    _add_chandelier(mb_study, 7.6, 18.6, Z_L1_CEIL, mats, drop=0.60)
    for cu in (4.5, 11.2):
        _add_chandelier(mb_study, cu, 8.8, Z_L1_CEIL, mats, drop=0.60)

    # =========================================================================
    # 7. INVISIBLE NATIVE CYCLES AREA LIGHTS (L1 + DOUBLE-HEIGHT ROTUNDA!)
    # =========================================================================
    for lname, lu, lv, lz, su, sv, en in [
        ("DZ_L1_Rotunda",  8.8, -3.2, 5.95, 2.6, 2.6, 460.0),
        ("DZ_L1_Parlor",  -0.6, -3.2, 2.95, 3.0, 3.0, 380.0),
        ("DZ_L1_Piano",   -3.6, -9.2, 2.95, 2.2, 2.2, 260.0),
        ("DZ_L1_DiningE", -11.5, -4.6, 2.95, 3.2, 3.2, 380.0),
        ("DZ_L1_DiningW", -18.5, -4.6, 2.95, 3.2, 3.2, 380.0),
        ("DZ_L1_Kitchen", -28.0, -4.6, 2.95, 3.2, 3.2, 400.0),
        ("DZ_L1_Study",    7.6,  8.8, 2.95, 3.4, 3.0, 380.0),
        ("DZ_L1_Chapter",  7.6, 18.6, 2.95, 3.4, 3.2, 380.0),
    ]:
        add_invisible_area_light(lname, coll, root_obj, lu, lv, lz, su, sv, en, (1.0, 0.96, 0.90))

    return [
        mb_shell.finish(coll, root_obj),
        mb_foyer.finish(coll, root_obj),
        mb_dine.finish(coll, root_obj),
        mb_study.finish(coll, root_obj),
    ]
