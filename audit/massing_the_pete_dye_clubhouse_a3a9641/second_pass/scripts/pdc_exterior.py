"""Authentic 2-story exterior shell, golden Indiana fieldstone cross-gables, cathedral glazing, dark-slate gable roof & elevated 2F Boilerhouse Prime terrace for The Pete Dye Clubhouse (R217)."""
import math
from pdc_config import (
    HALF_U, HALF_V, Z_F1, Z_F2, Z_EAVE, Z_RIDGE, Z_CROSS_RIDGE, WALL_T,
    roof_z_at_v, cross_gable_z_at_u, uvz,
)


def _add_punched_wall_v(b, u0, u1, v_ext, sign_v, z0, z1, sill_h, head_h, win_u0, win_u1,
                        mat_ext, mat_int="Drywall", glass_mat="GlassArch", add_mullion=True,
                        has_transom_z=None, is_door=False):
    """Build watertight wall segment along u at v_ext (outward normal sign_v in {+1,-1}) with true open glazed aperture (0/0 SAT!)."""
    v_in = v_ext - sign_v * WALL_T
    va, vb = (v_in, v_ext) if sign_v > 0 else (v_ext, v_in)
    kw = {"mat_pos_v": mat_ext, "mat_neg_v": mat_int} if sign_v > 0 else {"mat_neg_v": mat_ext, "mat_pos_v": mat_int}
    zs, zh = z0 + sill_h, z1 - head_h
    if zs > z0 + 0.02:
        b.box_uvz(u0 + 0.008, u1 - 0.008, va, vb, z0 + 0.008, zs - 0.008, mat_ext, **kw)
    if z1 > zh + 0.02:
        b.box_uvz(u0 + 0.008, u1 - 0.008, va, vb, zh + 0.008, z1 - 0.008, mat_ext, **kw)
    if win_u0 - u0 > 0.05:
        b.box_uvz(u0 + 0.008, win_u0 - 0.008, va, vb, zs + 0.002, zh - 0.002, mat_ext, **kw)
    if u1 - win_u1 > 0.05:
        b.box_uvz(win_u1 + 0.008, u1 - 0.008, va, vb, zs + 0.002, zh - 0.002, mat_ext, **kw)
    # Slim bronze frame strictly 8mm clear of masonry & each other
    ft = 0.055
    vf0, vf1 = (v_ext - 0.24, v_ext - 0.04) if sign_v > 0 else (v_ext + 0.04, v_ext + 0.24)
    vg = v_ext - sign_v * 0.14
    b.box_uvz(win_u0 + 0.002, win_u0 + ft, vf0, vf1, zs + 0.006, zh - 0.006, "BronzeFrame")
    b.box_uvz(win_u1 - ft, win_u1 - 0.002, vf0, vf1, zs + 0.006, zh - 0.006, "BronzeFrame")
    b.box_uvz(win_u0 + ft + 0.008, win_u1 - ft - 0.008, vf0, vf1, zs + 0.006, zs + ft, "BronzeFrame")
    b.box_uvz(win_u0 + ft + 0.008, win_u1 - ft - 0.008, vf0, vf1, zh - ft, zh - 0.006, "BronzeFrame")
    z_g0 = zs + ft + 0.008
    z_g1 = zh - ft - 0.008
    if has_transom_z is not None and z_g0 + 0.3 < has_transom_z < z_g1 - 0.3:
        b.box_uvz(win_u0 + ft + 0.008, win_u1 - ft - 0.008, vf0, vf1, has_transom_z - 0.025, has_transom_z + 0.025, "BronzeFrame")
        z_bands = [(z_g0, has_transom_z - 0.034), (has_transom_z + 0.034, z_g1)]
    else:
        z_bands = [(z_g0, z_g1)]
    if add_mullion and (win_u1 - win_u0) > 1.35:
        um = 0.5 * (win_u0 + win_u1)
        for za, zb in z_bands:
            b.box_uvz(um - 0.022, um + 0.022, vf0, vf1, za, zb, "BronzeFrame")
            for ga, gb in ((win_u0 + ft + 0.008, um - 0.030), (um + 0.030, win_u1 - ft - 0.008)):
                if sign_v > 0:
                    b.quad_uvz((gb, vg, za), (ga, vg, za), (ga, vg, zb), (gb, vg, zb), glass_mat)
                else:
                    b.quad_uvz((ga, vg, za), (gb, vg, za), (gb, vg, zb), (ga, vg, zb), glass_mat)
        if is_door:
            for du in (-0.12, 0.12):
                b.box_uvz(um + du - 0.014, um + du + 0.014, v_ext - sign_v * 0.01, v_ext + sign_v * 0.05, z0 + 0.92, z0 + 1.32, "Stainless")
    else:
        ga, gb = win_u0 + ft + 0.008, win_u1 - ft - 0.008
        for za, zb in z_bands:
            if sign_v > 0:
                b.quad_uvz((gb, vg, za), (ga, vg, za), (ga, vg, zb), (gb, vg, zb), glass_mat)
            else:
                b.quad_uvz((ga, vg, za), (gb, vg, za), (gb, vg, zb), (ga, vg, zb), glass_mat)


def _add_cathedral_gable_wall(b, v_front, sign_v, z_ridge_peak, is_entry=True):
    """Build iconic projecting golden-fieldstone central cross-gable w/ monumental 2-story peaked cathedral glazing (ces_web_02 & exterior_37!)."""
    half_w = 5.20
    v_back = sign_v * HALF_V
    va, vb = (v_front - WALL_T, v_front) if sign_v > 0 else (v_front, v_front + WALL_T)
    vg = v_front - sign_v * 0.14
    kw = {"mat_pos_v": "Fieldstone", "mat_neg_v": "WalnutDark"} if sign_v > 0 else {"mat_neg_v": "Fieldstone", "mat_pos_v": "WalnutDark"}
    # 1. Left & right return side cheeks (v between main wall & v_front) with tall side windows / flush 2F terrace French door!
    vc0, vc1 = (v_back + 0.008, v_front - WALL_T - 0.008) if sign_v > 0 else (v_front + WALL_T + 0.008, v_back - 0.008)
    for su in (-1.0, 1.0):
        ua, ub = (su * half_w - WALL_T, su * half_w) if su > 0 else (su * half_w, su * half_w + WALL_T)
        if abs(vc1 - vc0) > 1.2:
            vm = 0.5 * (vc0 + vc1)
            hw_win = min(0.72, abs(vc1 - vc0) * 0.34)
            is_terrace_door = (sign_v < 0 and su < 0)
            b.box_uvz(ua, ub, vc0, vm - hw_win - 0.008, 0.01, Z_EAVE - 0.01, "Fieldstone")
            b.box_uvz(ua, ub, vm + hw_win + 0.008, vc1, 0.01, Z_EAVE - 0.01, "Fieldstone")
            b.box_uvz(ua, ub, vm - hw_win, vm + hw_win, 0.01, 0.72, "Fieldstone")
            z_f2_sill = 4.43 if is_terrace_door else 4.95
            b.box_uvz(ua, ub, vm - hw_win, vm + hw_win, 3.25, z_f2_sill - 0.01, "Limestone")
            b.box_uvz(ua, ub, vm - hw_win, vm + hw_win, 7.65, Z_EAVE - 0.01, "Fieldstone")
            ux_g = 0.5 * (ua + ub)
            for zga, zgb in ((0.76, 3.20), (z_f2_sill + 0.05, 7.60)):
                # Perimeter dark-bronze frame around side window / flush 2F terrace French door!
                b.box_uvz(ua + 0.04, ub - 0.04, vm - hw_win + 0.004, vm - hw_win + 0.054, zga - 0.03, zgb + 0.03, "BronzeFrame")
                b.box_uvz(ua + 0.04, ub - 0.04, vm + hw_win - 0.054, vm + hw_win - 0.004, zga - 0.03, zgb + 0.03, "BronzeFrame")
                b.box_uvz(ua + 0.04, ub - 0.04, vm - hw_win + 0.062, vm + hw_win - 0.062, zga - 0.03, zga + 0.02, "BronzeFrame")
                b.box_uvz(ua + 0.04, ub - 0.04, vm - hw_win + 0.062, vm + hw_win - 0.062, zgb - 0.02, zgb + 0.03, "BronzeFrame")
                if is_terrace_door and zga > 4.0:
                    b.box_uvz(ua + 0.05, ub - 0.05, vm - 0.022, vm + 0.022, zga + 0.028, zgb - 0.028, "BronzeFrame")
                    b.box_uvz(ua - 0.04, ua - 0.01, vm - 0.14, vm - 0.10, zga + 0.88, zga + 1.24, "Stainless")
                    b.box_uvz(ua - 0.04, ua - 0.01, vm + 0.10, vm + 0.14, zga + 0.88, zga + 1.24, "Stainless")
                    for ga, gb in ((vm - hw_win + 0.062, vm - 0.030), (vm + 0.030, vm + hw_win - 0.062)):
                        b.quad_uvz((ux_g, gb, zga + 0.028), (ux_g, ga, zga + 0.028), (ux_g, ga, zgb - 0.028), (ux_g, gb, zgb - 0.028), "GlassArch")
                elif su > 0:
                    b.quad_uvz((ux_g, vm - hw_win + 0.062, zga + 0.028), (ux_g, vm + hw_win - 0.062, zga + 0.028),
                               (ux_g, vm + hw_win - 0.062, zgb - 0.028), (ux_g, vm - hw_win + 0.062, zgb - 0.028), "GlassArch")
                else:
                    b.quad_uvz((ux_g, vm + hw_win - 0.062, zga + 0.028), (ux_g, vm - hw_win + 0.062, zga + 0.028),
                               (ux_g, vm - hw_win + 0.062, zgb - 0.028), (ux_g, vm + hw_win - 0.062, zgb - 0.028), "GlassArch")
        else:
            b.box_uvz(ua, ub, vc0, vc1, 0.01, Z_EAVE - 0.01, "Fieldstone")

    # 2. Front F1 opening (Entry '1295' double doors w/ black canopy OR Course walkout patio doors!)
    _add_punched_wall_v(b, -half_w, half_w, v_front, sign_v, 0.0, Z_F2 - 0.02,
                        0.02, 0.65, -2.55, 2.55, "Fieldstone", mat_int="WalnutDark",
                        has_transom_z=2.55, is_door=True)
    if is_entry:
        # Cantilevered flat matte-black metal main entry canopy + crisp '1295' address numerals on front fascia!
        b.box_uvz(-2.95, 2.95, v_front + 0.012, v_front + 1.68, 3.32, 3.66, "BlackMetal")
        b.sign_uvz((0.55, v_front + 1.692, 3.34), (-0.55, v_front + 1.692, 3.34),
                   (-0.55, v_front + 1.692, 3.64), (0.55, v_front + 1.692, 3.64), "TexEntry1295")

    # 3. Front F2 Monumental Peaked Cathedral Window Wall (`u in [-2.65, +2.65]`, `Z = 4.45..12.25`)!
    # Side fieldstone piers up to Z_EAVE + smooth limestone vertical jambs framing the cathedral glass!
    b.box_uvz(-half_w + 0.008, -2.92, va, vb, Z_F2 + 0.008, Z_EAVE - 0.008, "Fieldstone", **kw)
    b.box_uvz(2.92, half_w - 0.008, va, vb, Z_F2 + 0.008, Z_EAVE - 0.008, "Fieldstone", **kw)
    b.box_uvz(-2.90, -2.66, va, vb, Z_F2 + 0.008, Z_EAVE - 0.008, "Limestone")
    b.box_uvz(2.66, 2.90, va, vb, Z_F2 + 0.008, Z_EAVE - 0.008, "Limestone")
    # Horizontal limestone sill & upper transom bar at Z = 8.40
    b.box_uvz(-2.65, 2.65, va, vb, Z_F2 + 0.008, Z_F2 + 0.42 if is_entry else Z_F2 + 0.14, "Limestone")
    z_g_bot = Z_F2 + (0.44 if is_entry else 0.16)
    z_bar = 8.35
    b.box_uvz(-2.65, 2.65, va + 0.04, vb - 0.04, z_bar - 0.12, z_bar + 0.12, "Limestone")
    # Lower 3-pane cathedral glazing (`z_g_bot .. z_bar - 0.14`)
    mull_us = (-2.60, -0.88, 0.88, 2.60)
    for mu in mull_us:
        b.box_uvz(mu - 0.032, mu + 0.032, va + 0.06, vb - 0.06, z_g_bot, z_bar - 0.13, "BronzeFrame")
    for k in range(3):
        ga, gb = mull_us[k] + 0.042, mull_us[k + 1] - 0.042
        if sign_v > 0:
            b.quad_uvz((gb, vg, z_g_bot + 0.01), (ga, vg, z_g_bot + 0.01), (ga, vg, z_bar - 0.14), (gb, vg, z_bar - 0.14), "GlassArch")
        else:
            b.quad_uvz((ga, vg, z_g_bot + 0.01), (gb, vg, z_g_bot + 0.01), (gb, vg, z_bar - 0.14), (ga, vg, z_bar - 0.14), "GlassArch")

    # Upper triangular cathedral glass peak (`Z = z_bar + 0.14 .. 12.10`) framed cleanly by stepped/sloped stone gable!
    z_apex = 12.05
    z_base_tri = z_bar + 0.14
    # Center vertical mullion & 2 flanking vertical mullions inside triangle
    for mu in (-0.88, 0.0, 0.88):
        z_top_m = z_apex - abs(mu) * ((z_apex - z_base_tri) / 2.60) - 0.04
        b.box_uvz(mu - 0.028, mu + 0.028, va + 0.06, vb - 0.06, z_base_tri, z_top_m, "BronzeFrame")
    # 4 single-sheet trapezoidal/triangular cathedral glass panes (strictly clear of mullions!)
    tri_us = [(-2.56, -0.92), (-0.84, -0.04), (0.04, 0.84), (0.92, 2.56)]
    for ga, gb in tri_us:
        za_t = z_apex - abs(ga) * ((z_apex - z_base_tri) / 2.60) - 0.04
        zb_t = z_apex - abs(gb) * ((z_apex - z_base_tri) / 2.60) - 0.04
        if sign_v > 0:
            b.quad_uvz((gb, vg, z_base_tri + 0.01), (ga, vg, z_base_tri + 0.01), (ga, vg, za_t), (gb, vg, zb_t), "GlassArch")
        else:
            b.quad_uvz((ga, vg, z_base_tri + 0.01), (gb, vg, z_base_tri + 0.01), (gb, vg, zb_t), (ga, vg, za_t), "GlassArch")

    # Watertight Golden Fieldstone gable spandrels flanking & crowning the cathedral glass peak (0/0 SAT!)
    # Left & right sloped fieldstone gable cheeks tucked strictly beneath cross-gable roof thickness (zero roof pokes!)
    for su in (-1.0, 1.0):
        u_in, u_out = su * 2.68, su * (half_w - 0.24)
        z_in_top = cross_gable_z_at_u(2.68, half_w) - 0.28
        z_in_bot = Z_EAVE + 0.01
        ua, ub = (u_in, u_out) if su > 0 else (u_out, u_in)
        za_t = z_in_top if su > 0 else Z_EAVE + 0.02
        zb_t = Z_EAVE + 0.02 if su > 0 else z_in_top
        # Front, back, top, bottom, inner vertical faces
        p = [
            uvz(ua, va, z_in_bot), uvz(ub, va, z_in_bot), uvz(ub, vb, z_in_bot), uvz(ua, vb, z_in_bot),
            uvz(ua, va, za_t), uvz(ub, va, zb_t), uvz(ub, vb, zb_t), uvz(ua, vb, za_t),
        ]
        vs = [b.bm.verts.new(pt) for pt in p]
        m_ext, m_int = b._mid("Fieldstone"), b._mid("TealFrieze")
        for idxs, mi in (
            ((0, 3, 2, 1), m_ext), ((4, 5, 6, 7), m_ext),
            ((0, 1, 5, 4), m_int if sign_v > 0 else m_ext),
            ((2, 3, 7, 6), m_ext if sign_v > 0 else m_int),
            ((1, 2, 6, 5), m_ext), ((3, 0, 4, 7), m_ext),
        ):
            try:
                f = b.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass
    # Upper stone gable crown strictly above the cathedral glass triangle (strictly clear of ±2.66 Limestone jambs!)
    for su in (-1.0, 1.0):
        u_a, u_b = (0.01, 2.64) if su > 0 else (-2.64, -0.01)
        za0 = z_apex + 0.04 if su > 0 else Z_EAVE + 0.02
        zb0 = Z_EAVE + 0.02 if su > 0 else z_apex + 0.04
        za1 = z_ridge_peak - 0.14 if su > 0 else cross_gable_z_at_u(2.66, half_w) - 0.16
        zb1 = cross_gable_z_at_u(2.66, half_w) - 0.16 if su > 0 else z_ridge_peak - 0.14
        p = [
            uvz(u_a, va, za0), uvz(u_b, va, zb0), uvz(u_b, vb, zb0), uvz(u_a, vb, za0),
            uvz(u_a, va, za1), uvz(u_b, va, zb1), uvz(u_b, vb, zb1), uvz(u_a, vb, za1),
        ]
        vs = [b.bm.verts.new(pt) for pt in p]
        m_ext, m_int = b._mid("Fieldstone"), b._mid("TealFrieze")
        for idxs, mi in (
            ((0, 3, 2, 1), m_ext), ((4, 5, 6, 7), m_ext),
            ((0, 1, 5, 4), m_int if sign_v > 0 else m_ext),
            ((2, 3, 7, 6), m_ext if sign_v > 0 else m_int),
            ((1, 2, 6, 5), m_ext), ((3, 0, 4, 7), m_ext),
        ):
            try:
                f = b.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass


def _add_black_vertical_bay_entry(b, uc, frosted_f1=False):
    """Iconic 2-story projecting matte-black vertical window bay on NE Entry facade (exterior_04 & ces_web_02!)."""
    w = 2.60
    u0, u1 = uc - w * 0.5, uc + w * 0.5
    v0, v1 = HALF_V, HALF_V + 0.72
    # Projecting left & right black metal cheeks + top roof cap rising above eave!
    b.box_uvz(u0, u0 + 0.24, v0 - 0.34, v1, 0.01, 9.25, "BlackMetal")
    b.box_uvz(u1 - 0.24, u1, v0 - 0.34, v1, 0.01, 9.25, "BlackMetal")
    b.box_uvz(u0, u1, v0 - 0.34, v1 + 0.04, 9.26, 9.42, "BlackMetal")
    # Front face between cheeks: limestone spandrel between F1 & F2 windows + black metal upper crown
    b.box_uvz(u0 + 0.248, u1 - 0.248, v1 - 0.32, v1, 0.01, 0.42, "Limestone")
    b.box_uvz(u0 + 0.248, u1 - 0.248, v1 - 0.32, v1, 3.28, 4.65, "Limestone", mat_neg_v="Drywall")
    b.box_uvz(u0 + 0.248, u1 - 0.248, v1 - 0.32, v1, 7.62, 9.24, "BlackMetal", mat_neg_v="TealFrieze")
    # F1 & F2 glazed openings (F1 frosted on NW restroom bay!)
    for (za, zb, gm) in ((0.44, 3.26, "GlassFrosted" if frosted_f1 else "GlassArch"), (4.67, 7.60, "GlassArch")):
        _add_punched_wall_v(b, u0 + 0.24, u1 - 0.24, v1, +1.0, za, zb, 0.0, 0.0, u0 + 0.28, u1 - 0.28,
                            "BlackMetal", glass_mat=gm, add_mullion=True, has_transom_z=0.5 * (za + zb))


def _add_course_2f_black_box(b, u0, u1):
    """Iconic 3-bay projecting matte-black 2F Boilerhouse Prime window box on SW Course facade (exterior_37 & ces_web_07!)."""
    v_out = -HALF_V - 0.52
    # Top & bottom soffit/fascia frames + side cheeks (strictly clear of roof eave!)
    b.box_uvz(u0, u1, v_out, -HALF_V + 0.34, Z_F2 + 0.01, Z_F2 + 0.38, "BlackMetal")
    b.box_uvz(u0, u1, v_out, -HALF_V + 0.34, Z_EAVE - 0.72, Z_EAVE - 0.42, "BlackMetal")
    b.box_uvz(u0, u0 + 0.26, v_out, -HALF_V + 0.34, Z_F2 + 0.39, Z_EAVE - 0.73, "BlackMetal")
    b.box_uvz(u1 - 0.26, u1, v_out, -HALF_V + 0.34, Z_F2 + 0.39, Z_EAVE - 0.73, "BlackMetal")
    # 3 equal portrait windows across [u0+0.28 .. u1-0.28]
    span = (u1 - 0.28) - (u0 + 0.28)
    bw = span / 3.0
    for k in range(3):
        ba, bb = u0 + 0.28 + k * bw, u0 + 0.28 + (k + 1) * bw
        _add_punched_wall_v(b, ba, bb, v_out, -1.0, Z_F2 + 0.39, Z_EAVE - 0.73,
                            0.30, 0.24, ba + 0.24, bb - 0.24, "BlackMetal", mat_int="WalnutDark",
                            add_mullion=False, has_transom_z=Z_F2 + 2.60)


def _add_end_gable_wall(b, sign_u):
    """NW (-u) & SE (+u) limestone-and-fieldstone end gables w/ tall narrow apex slit window & 2F dining window!"""
    u_ext = sign_u * HALF_U
    u_in = u_ext - sign_u * WALL_T
    ua, ub = (u_in, u_ext) if sign_u > 0 else (u_ext, u_in)
    kw_ls = {"mat_pos_u": "Limestone", "mat_neg_u": "WalnutDark"} if sign_u > 0 else {"mat_neg_u": "Limestone", "mat_pos_u": "WalnutDark"}
    kw_fs = {"mat_pos_u": "Fieldstone", "mat_neg_u": "WalnutDark"} if sign_u > 0 else {"mat_neg_u": "Fieldstone", "mat_pos_u": "WalnutDark"}
    # Smooth pale Indiana limestone outer wings + full perimeter bronze frames & mullions on BOTH SE & NW 2F end-gable windows!
    if sign_u > 0:
        b.box_uvz(ua, ub, -HALF_V + 0.01, -4.12, 0.01, Z_F2 + 0.45, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, -HALF_V + 0.01, -7.22, Z_F2 + 0.46, Z_EAVE - 0.01, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, -4.38, -4.12, Z_F2 + 0.46, Z_EAVE - 0.01, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, -7.20, -4.40, Z_EAVE - 0.65, Z_EAVE - 0.01, "Limestone", **kw_ls)
        ug = u_ext - 0.14
        zwa, zwb = Z_F2 + 0.46, Z_EAVE - 0.66
        ztm = 0.5 * (zwa + zwb) + 0.35
        b.box_uvz(ua + 0.05, ub - 0.05, -7.20, -7.12, zwa + 0.006, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, -4.48, -4.40, zwa + 0.006, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, -7.11, -4.49, zwa + 0.006, zwa + 0.075, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, -7.11, -4.49, zwb - 0.075, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, -7.11, -4.49, ztm - 0.024, ztm + 0.024, "BronzeFrame")
        for za, zb in ((zwa + 0.084, ztm - 0.032), (ztm + 0.032, zwb - 0.084)):
            b.box_uvz(ua + 0.05, ub - 0.05, -5.83, -5.77, za, zb, "BronzeFrame")
            for ga, gb in ((-7.11, -5.84), (-5.76, -4.49)):
                b.quad_uvz((ug, ga, za), (ug, gb, za), (ug, gb, zb), (ug, ga, zb), "GlassArch")
        b.box_uvz(ua, ub, 4.12, HALF_V - 0.01, 0.01, Z_EAVE - 0.01, "Limestone", **kw_ls)
    else:
        b.box_uvz(ua, ub, -HALF_V + 0.01, -4.12, 0.01, Z_EAVE - 0.01, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, 4.12, HALF_V - 0.01, 0.01, Z_F2 + 0.55, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, 4.12, 5.10, Z_F2 + 0.56, Z_EAVE - 0.01, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, 6.80, HALF_V - 0.01, Z_F2 + 0.56, Z_EAVE - 0.01, "Limestone", **kw_ls)
        b.box_uvz(ua, ub, 5.12, 6.78, Z_EAVE - 0.72, Z_EAVE - 0.01, "Limestone", **kw_ls)
        ug = u_ext + 0.14
        zwa, zwb = Z_F2 + 0.56, Z_EAVE - 0.73
        ztm = 0.5 * (zwa + zwb) + 0.30
        b.box_uvz(ua + 0.05, ub - 0.05, 5.12, 5.20, zwa + 0.006, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, 6.70, 6.78, zwa + 0.006, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, 5.21, 6.69, zwa + 0.006, zwa + 0.075, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, 5.21, 6.69, zwb - 0.075, zwb - 0.006, "BronzeFrame")
        b.box_uvz(ua + 0.05, ub - 0.05, 5.21, 6.69, ztm - 0.024, ztm + 0.024, "BronzeFrame")
        for za, zb in ((zwa + 0.084, ztm - 0.032), (ztm + 0.032, zwb - 0.084)):
            b.box_uvz(ua + 0.05, ub - 0.05, 5.92, 5.98, za, zb, "BronzeFrame")
            for ga, gb in ((5.21, 5.91), (5.99, 6.69)):
                b.quad_uvz((ug, gb, za), (ug, ga, za), (ug, ga, zb), (ug, gb, zb), "GlassArch")
    # Center Fieldstone tower wall (`v in [-4.10..+4.10]`) split around RECESSED DARK-BRONZE SERVICE/EGRESS DOUBLE DOORS under canopy!
    b.box_uvz(ua, ub, -4.10, -1.36, 0.01, Z_EAVE - 0.01, "Fieldstone", **kw_fs)
    b.box_uvz(ua, ub, 0.56, 4.10, 0.01, Z_EAVE - 0.01, "Fieldstone", **kw_fs)
    b.box_uvz(ua, ub, -1.34, 0.54, 2.58, Z_EAVE - 0.01, "Fieldstone", **kw_fs)
    # Recessed dark-bronze service/egress doorway frame, twin flush steel door leaves & stainless handles (`v in [-1.34..+0.54]`)!
    b.box_uvz(ua + 0.04, ub - 0.04, -1.34, -1.26, 0.02, 2.57, "BronzeFrame")
    b.box_uvz(ua + 0.04, ub - 0.04, 0.46, 0.54, 0.02, 2.57, "BronzeFrame")
    b.box_uvz(ua + 0.04, ub - 0.04, -1.25, 0.45, 2.49, 2.57, "BronzeFrame")
    b.box_uvz(ua + 0.04, ub - 0.04, -0.43, -0.37, 0.02, 2.48, "BronzeFrame")
    ud0, ud1 = (ua + 0.06, ua + 0.22) if sign_u > 0 else (ub - 0.22, ub - 0.06)
    b.box_uvz(ud0, ud1, -1.25, -0.44, 0.02, 2.48, "BlackMetal", mat_neg_u="WalnutDark" if sign_u > 0 else "BlackMetal", mat_pos_u="BlackMetal" if sign_u > 0 else "WalnutDark")
    b.box_uvz(ud0, ud1, -0.36, 0.45, 0.02, 2.48, "BlackMetal", mat_neg_u="WalnutDark" if sign_u > 0 else "BlackMetal", mat_pos_u="BlackMetal" if sign_u > 0 else "WalnutDark")
    uh0, uh1 = (ud1 + 0.01, ud1 + 0.06) if sign_u > 0 else (ud0 - 0.06, ud0 - 0.01)
    b.box_uvz(uh0, uh1, -0.56, -0.50, 0.96, 1.24, "Stainless")
    b.box_uvz(uh0, uh1, -0.30, -0.24, 0.96, 1.24, "Stainless")
    b.box_uvz(u_ext + (0.01 if sign_u > 0 else -0.95), u_ext + (0.95 if sign_u > 0 else -0.01), -1.6, 0.8, 2.75, 2.95, "BlackMetal")
    # Steep End Gable Triangle (`Z = Z_EAVE..Z_RIDGE`) — tucked cleanly under roof thickness (zero eave pokes!)
    for sv in (-1.0, 1.0):
        va_t, vb_t = (0.30, HALF_V - 0.28) if sv > 0 else (-HALF_V + 0.28, -0.30)
        za_t = roof_z_at_v(0.30) - 0.24 if sv > 0 else Z_EAVE + 0.03
        zb_t = Z_EAVE + 0.03 if sv > 0 else roof_z_at_v(0.30) - 0.24
        p = [
            uvz(ua, va_t, Z_EAVE + 0.01), uvz(ub, va_t, Z_EAVE + 0.01), uvz(ub, vb_t, Z_EAVE + 0.01), uvz(ua, vb_t, Z_EAVE + 0.01),
            uvz(ua, va_t, za_t), uvz(ub, va_t, za_t), uvz(ub, vb_t, zb_t), uvz(ua, vb_t, zb_t),
        ]
        vs = [b.bm.verts.new(pt) for pt in p]
        m_ext, m_int = b._mid("Fieldstone"), b._mid("TealFrieze")
        for idxs, mi in (
            ((0, 3, 2, 1), m_ext), ((4, 5, 6, 7), m_ext),
            ((0, 1, 5, 4), m_ext), ((2, 3, 7, 6), m_ext),
            ((1, 2, 6, 5), m_ext if sign_u > 0 else m_int),
            ((3, 0, 4, 7), m_int if sign_u > 0 else m_ext),
        ):
            try:
                f = b.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass
    # Center strip below & above narrow vertical attic slit window + framed bronze slit glass
    b.box_uvz(ua, ub, -0.29, 0.29, Z_EAVE + 0.01, 10.48, "Fieldstone", **kw_fs)
    b.box_uvz(ua, ub, -0.29, 0.29, 13.22, Z_RIDGE - 0.34, "Fieldstone", **kw_fs)
    b.box_uvz(ua + 0.05, ub - 0.05, -0.28, -0.22, 10.50, 13.20, "BronzeFrame")
    b.box_uvz(ua + 0.05, ub - 0.05, 0.22, 0.28, 10.50, 13.20, "BronzeFrame")
    b.box_uvz(ua + 0.05, ub - 0.05, -0.21, 0.21, 10.50, 10.56, "BronzeFrame")
    b.box_uvz(ua + 0.05, ub - 0.05, -0.21, 0.21, 13.14, 13.20, "BronzeFrame")
    ug = u_ext - sign_u * 0.14
    if sign_u > 0:
        b.quad_uvz((ug, -0.21, 10.57), (ug, 0.21, 10.57), (ug, 0.21, 13.13), (ug, -0.21, 13.13), "GlassArch")
    else:
        b.quad_uvz((ug, 0.21, 10.57), (ug, -0.21, 10.57), (ug, -0.21, 13.13), (ug, 0.21, 13.13), "GlassArch")


def _add_elevated_2f_terrace(b):
    """Iconic 2F Boilerhouse Prime Outdoor Dining Terrace on 4 massive Fieldstone piers w/ cable rails, umbrellas & exterior stair (ces_web_08.jpg!)."""
    # Elevated granite-paver deck slab (`Z = 4.20..4.42`, spanning u=[-12.6..+5.4], v=[-14.4..-10.54] + wrap wings!)
    b.box_uvz(-12.6, 5.4, -14.4, -10.54, 4.20, 4.42, "BlackMetal", mat_top="TerracePaver", mat_bot="SlattedOak")
    b.box_uvz(-12.6, -5.24, -10.52, -8.74, 4.20, 4.42, "BlackMetal", mat_top="TerracePaver", mat_bot="SlattedOak")
    # 4 massive square Golden Fieldstone structural piers supporting terrace (`exterior_37.webp`!)
    for pu in (-11.9, -6.1, -0.3, 4.8):
        b.box_uvz(pu - 0.48, pu + 0.48, -14.32, -13.36, 0.01, 0.16, "Limestone")
        b.box_uvz(pu - 0.44, pu + 0.44, -14.28, -13.40, 0.17, 4.19, "Fieldstone")
    # Sleek Dark-Bronze Horizontal-Cable Balcony Railing (`ces_web_08.jpg`!)
    posts_u = [-12.5, -10.2, -7.8, -5.4, -3.0, -0.6, 1.8, 4.2, 5.3]
    for pu in posts_u:
        b.box_uvz(pu - 0.032, pu + 0.032, -14.36, -14.29, 4.43, 5.48, "BronzeFrame")
    b.box_uvz(-12.54, 5.34, -14.38, -14.27, 5.49, 5.54, "BronzeFrame")
    for kz in range(6):
        zc = 4.58 + kz * 0.15
        b.cyl_axis_uvz((-12.5, -14.32, zc), (5.3, -14.32, zc), 0.006, "Chrome", segs=6)
    # East & West terrace side railings
    for su, u_rail, v_end in ((1, 5.30, -10.56), (-1, -12.50, -11.80)):
        for pv in (-12.5, v_end):
            b.box_uvz(u_rail - 0.032, u_rail + 0.032, pv - 0.032, pv + 0.032, 4.43, 5.48, "BronzeFrame")
        b.box_uvz(u_rail - 0.04, u_rail + 0.04, -14.26, v_end, 5.49, 5.54, "BronzeFrame")
        for kz in range(6):
            zc = 4.58 + kz * 0.15
            b.cyl_axis_uvz((u_rail, -14.26, zc), (u_rail, v_end, zc), 0.006, "Chrome", segs=6)
    # 5 Dark Patio Dining Tables + Articulated Open-Slatted Chairs + 3 White Market Umbrellas (idx 1, 2, 4 -> clear 04_ext!)
    for idx, tu in enumerate((-10.4, -7.2, -3.8, -0.2, 3.0)):
        tv = -12.55
        b.box_uvz(tu - 0.56, tu + 0.56, tv - 0.56, tv + 0.56, 5.14, 5.18, "SteelDark")
        b.cyl_uvz(tu, tv, 4.43, 5.13, 0.045, "SteelDark", segs=8)
        for du, dv in ((-0.78, 0.0), (0.78, 0.0), (0.0, -0.78), (0.0, 0.78)):
            cu_c, cv_c = tu + du, tv + dv
            # Open-frame patio chair w/ slim seat cushion (strictly clear of backrest stiles!), twin stiles & 3 backrest slats!
            b.box_uvz(cu_c - 0.21, cu_c + 0.21, cv_c - 0.21, cv_c + 0.21, 4.84, 4.88, "BronzeFrame")
            b.box_uvz(cu_c - 0.16, cu_c + 0.16, cv_c - 0.16, cv_c + 0.16, 4.888, 4.925, "CharcoalVelvet")
            for lx in (-0.18, 0.18):
                for ly in (-0.18, 0.18):
                    b.cyl_uvz(cu_c + lx, cv_c + ly, 4.43, 4.83, 0.014, "BronzeFrame", segs=6)
            if abs(du) > 0.1:
                bx = cu_c + (0.19 if du > 0 else -0.19)
                for sy in (-0.18, 0.18):
                    b.cyl_uvz(bx, cv_c + sy, 4.89, 5.34, 0.013, "BronzeFrame", segs=6)
                for zs in (5.00, 5.14, 5.28):
                    b.box_uvz(bx - 0.014, bx + 0.014, cv_c - 0.16, cv_c + 0.16, zs, zs + 0.045, "BronzeFrame")
            else:
                by = cv_c + (0.19 if dv > 0 else -0.19)
                for sx in (-0.18, 0.18):
                    b.cyl_uvz(cu_c + sx, by, 4.89, 5.34, 0.013, "BronzeFrame", segs=6)
                for zs in (5.00, 5.14, 5.28):
                    b.box_uvz(cu_c - 0.16, cu_c + 0.16, by - 0.014, by + 0.014, zs, zs + 0.045, "BronzeFrame")
        if idx in (1, 2, 4):
            b.cyl_uvz(tu, tv, 5.19, 6.72, 0.025, "Stainless", segs=8)
            b.cyl_uvz(tu, tv, 6.42, 6.82, 1.38, "UmbrellaCream", segs=12, r_top=0.06)
    # Exterior Dark-Steel Egress Stair descending West from 2F Terrace w/ twin sloped stringers, stanchions & cable rails!
    n_st = 14
    for i in range(n_st):
        su = -12.68 - i * 0.25
        sz = 4.22 - (i + 1) * (4.18 / n_st)
        b.box_uvz(su - 0.22, su, -11.82, -10.68, sz, sz + 0.06, "SteelDark")
    for sv_e in (-11.86, -10.64):
        # Twin sloped dark-steel side stringers + handrails + stanchions + 4 stainless cable rails!
        b.cyl_axis_uvz((-12.60, sv_e, 4.18), (-16.18, sv_e, 0.08), 0.055, "SteelDark", segs=8)
        b.cyl_axis_uvz((-12.54, sv_e, 5.50), (-16.18, sv_e, 1.06), 0.026, "BronzeFrame", segs=8)
        for pk in range(5):
            frac = pk / 4.0
            pu = -12.62 + frac * (-16.16 - (-12.62))
            pz0 = 4.24 + frac * (0.04 - 4.24)
            pz1 = 5.46 + frac * (1.04 - 5.46)
            b.cyl_uvz(pu, sv_e, pz0, pz1, 0.020, "BronzeFrame", segs=8)
        for ck in range(4):
            off_z = 0.26 + ck * 0.20
            b.cyl_axis_uvz((-12.60, sv_e, 4.24 + off_z), (-16.16, sv_e, 0.06 + off_z), 0.005, "Chrome", segs=6)


def build_exterior_shell(b_shell):
    """Build complete photo-matched exterior shell, slate gable roofs, cross-gables & 2F terrace."""
    # 1. NE ENTRY / PARKING FACADE (`+v = +HALF_V`, exterior_04 & ces_web_02)
    _add_cathedral_gable_wall(b_shell, HALF_V + 2.42, +1.0, Z_CROSS_RIDGE, is_entry=True)
    # 4 projecting matte-black vertical bays (NW bay u=-14.4 frosted on F1 for ADA Restroom!)
    for idx, bu in enumerate((-14.4, -9.2, 9.2, 14.4)):
        _add_black_vertical_bay_entry(b_shell, bu, frosted_f1=(idx == 0))
    # Fieldstone wall piers strictly filling between bays & corners on +v wall
    for ua, ub in ((-HALF_U + 0.37, -15.72), (-13.08, -10.52), (-7.88, -5.22),
                   (5.22, 7.88), (10.52, 13.08), (15.72, HALF_U - 0.37)):
        b_shell.box_uvz(ua, ub, HALF_V - WALL_T, HALF_V, 0.01, Z_EAVE - 0.01, "Fieldstone", mat_neg_v="WalnutDark")

    # 2. SW COURSE-FACING HERO FACADE (`-v = -HALF_V`, exterior_37 & ces_web_07)
    _add_cathedral_gable_wall(b_shell, -HALF_V - 1.80, -1.0, Z_CROSS_RIDGE, is_entry=False)
    # 2 iconic 3-bay projecting matte-black 2F Boilerhouse Prime window boxes
    _add_course_2f_black_box(b_shell, -16.60, -7.20)
    _add_course_2f_black_box(b_shell, 6.60, 16.00)
    # F1 Course wings: glazed storefronts + fieldstone Pro Shop doors + smooth limestone corners!
    b_shell.box_uvz(-HALF_U + 0.37, -16.62, -HALF_V, -HALF_V + WALL_T, 0.01, Z_EAVE - 0.01, "Limestone", mat_pos_v="WalnutDark")
    b_shell.box_uvz(16.02, HALF_U - 0.37, -HALF_V, -HALF_V + WALL_T, 0.01, Z_EAVE - 0.01, "Limestone", mat_pos_v="WalnutDark")
    b_shell.box_uvz(-7.18, -5.22, -HALF_V, -HALF_V + WALL_T, 0.01, Z_EAVE - 0.01, "Fieldstone", mat_pos_v="WalnutDark")
    b_shell.box_uvz(5.22, 6.58, -HALF_V, -HALF_V + WALL_T, Z_F2 + 0.01, Z_EAVE - 0.01, "Fieldstone", mat_pos_v="WalnutDark")
    # F1 SW West Grill walkout windows (`u in [-16.60..-7.20]`)
    _add_punched_wall_v(b_shell, -16.60, -11.90, -HALF_V, -1.0, 0.0, Z_F2 - 0.02, 0.15, 0.55, -16.0, -12.4, "Fieldstone", mat_int="WalnutDark", has_transom_z=2.55)
    _add_punched_wall_v(b_shell, -11.88, -7.20, -HALF_V, -1.0, 0.0, Z_F2 - 0.02, 0.15, 0.55, -11.4, -7.7, "Fieldstone", mat_int="WalnutDark", has_transom_z=2.55, is_door=True)
    # F1 SE Pro Shop floor-to-ceiling glass + twin fieldstone doors (`u in [+5.22..+16.00]`) + continuous black canopy
    _add_punched_wall_v(b_shell, 5.22, 11.20, -HALF_V, -1.0, 0.0, Z_F2 - 0.02, 0.08, 0.55, 5.6, 10.8, "BlackMetal", mat_int="Drywall", has_transom_z=2.55)
    _add_punched_wall_v(b_shell, 11.22, 16.00, -HALF_V, -1.0, 0.0, Z_F2 - 0.02, 0.02, 0.65, 12.1, 15.1, "Fieldstone", mat_int="Drywall", has_transom_z=2.45, is_door=True)
    b_shell.box_uvz(5.22, 16.00, -HALF_V - 0.92, -HALF_V - 0.01, 3.72, 4.02, "BlackMetal")

    # 3. NW & SE End Gables
    _add_end_gable_wall(b_shell, -1.0)
    _add_end_gable_wall(b_shell, +1.0)

    # 4. Elevated 2F Boilerhouse Prime Outdoor Dining Terrace + Exterior Egress Stair
    _add_elevated_2f_terrace(b_shell)

    # 5. WATER-TIGHT CONTINUOUS STEEP DARK-SLATE GABLE ROOF (SlateRoof top, SlattedOak vaulted cathedral underside!)
    ov_u, ov_v = 0.72, 0.44
    z_eave_ov = roof_z_at_v(HALF_V + ov_v)
    th = 0.30
    # +v (Parking/Entry) main roof slope — continuous along entire 41.9 m length!
    b_shell.slab_slope_uvz([
        (-HALF_U - ov_u, 0.02, Z_RIDGE),
        (HALF_U + ov_u, 0.02, Z_RIDGE),
        (HALF_U + ov_u, HALF_V + ov_v, z_eave_ov),
        (-HALF_U - ov_u, HALF_V + ov_v, z_eave_ov),
    ], th, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    # -v (Course) main roof slope split cleanly around recessed NW mechanical well (`u in [-16.0..-9.2], v in [-5.6..-1.6]`)!
    v_w0, v_w1 = -5.60, -1.60
    z_w0, z_w1 = roof_z_at_v(v_w0), roof_z_at_v(v_w1)
    # Left of well (`-20.95..-16.02`)
    b_shell.slab_slope_uvz([
        (-HALF_U - ov_u, -HALF_V - ov_v, z_eave_ov), (-16.02, -HALF_V - ov_v, z_eave_ov),
        (-16.02, -0.02, Z_RIDGE), (-HALF_U - ov_u, -0.02, Z_RIDGE),
    ], th, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    # Right of well (`-9.18..+20.95`)
    b_shell.slab_slope_uvz([
        (-9.18, -HALF_V - ov_v, z_eave_ov), (HALF_U + ov_u, -HALF_V - ov_v, z_eave_ov),
        (HALF_U + ov_u, -0.02, Z_RIDGE), (-9.18, -0.02, Z_RIDGE),
    ], th, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    # Above & below mechanical well (`u in [-16.00..-9.20]`)
    b_shell.slab_slope_uvz([
        (-16.00, v_w1 + 0.02, z_w1), (-9.20, v_w1 + 0.02, z_w1),
        (-9.20, -0.02, Z_RIDGE), (-16.00, -0.02, Z_RIDGE),
    ], th, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    b_shell.slab_slope_uvz([
        (-16.00, -HALF_V - ov_v, z_eave_ov), (-9.20, -HALF_V - ov_v, z_eave_ov),
        (-9.20, v_w0 - 0.02, z_w0), (-16.00, v_w0 - 0.02, z_w0),
    ], th, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    # Fully-enclosed dark watertight recessed NW rooftop mechanical well (`exterior_37.webp` — ZERO interior peek!)
    z_well_fl = z_w0 - 0.22
    b_shell.box_uvz(-15.98, -9.22, v_w0 + 0.01, v_w1 - 0.01, z_well_fl - 0.24, z_well_fl, "BlackMetal", mat_bot="SlattedOak")
    # 4 watertight interior perimeter well parapet walls sealing completely up to the sloped slate roof!
    b_shell.box_uvz(-15.98, -9.22, v_w1 - 0.14, v_w1 - 0.01, z_well_fl + 0.01, z_w1 - 0.02, "BlackMetal")
    b_shell.box_uvz(-15.98, -9.22, v_w0 + 0.01, v_w0 + 0.14, z_well_fl + 0.01, z_w0 - 0.02, "BlackMetal")
    for wu0, wu1 in ((-15.98, -15.84), (-9.36, -9.22)):
        p = [
            uvz(wu0, v_w0 + 0.15, z_well_fl + 0.01), uvz(wu1, v_w0 + 0.15, z_well_fl + 0.01),
            uvz(wu1, v_w1 - 0.15, z_well_fl + 0.01), uvz(wu0, v_w1 - 0.15, z_well_fl + 0.01),
            uvz(wu0, v_w0 + 0.15, z_w0 - 0.02),      uvz(wu1, v_w0 + 0.15, z_w0 - 0.02),
            uvz(wu1, v_w1 - 0.15, z_w1 - 0.02),      uvz(wu0, v_w1 - 0.15, z_w1 - 0.02),
        ]
        vs = [b_shell.bm.verts.new(pt) for pt in p]
        m_bm = b_shell._mid("BlackMetal")
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = b_shell.bm.faces.new([vs[i] for i in idxs])
            f.material_index = m_bm
    for mu in (-14.2, -11.0):
        b_shell.box_uvz(mu - 0.92, mu + 0.92, -4.45, -2.75, z_well_fl + 0.01, z_well_fl + 1.15, "SteelDark")
        b_shell.cyl_uvz(mu, -3.6, z_well_fl + 1.16, z_well_fl + 1.24, 0.54, "BronzeFrame", segs=12)

    # Opposing Central Cross-Gable Roofs (`+v` Entry & `-v` Course, projecting cleanly past stone gables!)
    cg_hw = 5.65
    z_cg_eave = cross_gable_z_at_u(cg_hw, 5.20)
    for sign_v, v_ext in ((+1.0, HALF_V + 2.42 + 0.58), (-1.0, -HALF_V - 1.80 - 0.58)):
        va_r, vb_r = (0.04, v_ext) if sign_v > 0 else (v_ext, -0.04)
        # +u slope of cross-gable
        b_shell.slab_slope_uvz([
            (0.02, va_r, Z_CROSS_RIDGE), (cg_hw, va_r, z_cg_eave),
            (cg_hw, vb_r, z_cg_eave), (0.02, vb_r, Z_CROSS_RIDGE),
        ], 0.30, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
        # -u slope of cross-gable
        b_shell.slab_slope_uvz([
            (-cg_hw, va_r, z_cg_eave), (-0.02, va_r, Z_CROSS_RIDGE),
            (-0.02, vb_r, Z_CROSS_RIDGE), (-cg_hw, vb_r, z_cg_eave),
        ], 0.30, "SlateRoof", mat_bot="SlattedOak", mat_edge="BlackMetal")
    # Sleek matte-black ridge cap along full 41.9 m main roof ridge
    b_shell.box_uvz(-HALF_U - ov_u, HALF_U + ov_u, -0.14, 0.14, Z_RIDGE + 0.01, Z_RIDGE + 0.14, "BlackMetal")
