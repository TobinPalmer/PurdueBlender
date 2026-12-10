"""Museum-grade KTGY Boilerhouse Prime & Golf Clubhouse furniture library for The Pete Dye Clubhouse (R217)."""
import math
from pdc_config import uvz


def _ruv(cu, cv, du, dv, yaw_deg):
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    return cu + du * c - dv * s, cv + du * s + dv * c


def add_curved_barstool(b, cu, cv, z0, yaw_deg=0.0, mat="NavyVelvet"):
    """Plush curved navy-blue barstool w/ tapered black legs & brass footrest matching ktgy_bhp_01 & ces_web_03!"""
    for du in (-0.17, 0.17):
        for dv in (-0.17, 0.17):
            lu, lv = _ruv(cu, cv, du, dv, yaw_deg)
            b.cyl_uvz(lu, lv, z0 + 0.010, z0 + 0.720, 0.018, "SteelDark", segs=8)
    # Brass footrest rails (shortened 24mm at corners so zero coplanar endcap overlap!)
    for (ua, va, ub, vb) in (
        (-0.14, -0.17, 0.14, -0.17), (0.17, -0.14, 0.17, 0.14),
        (0.14, 0.17, -0.14, 0.17), (-0.17, 0.14, -0.17, -0.14),
    ):
        qa = _ruv(cu, cv, ua, va, yaw_deg)
        qb = _ruv(cu, cv, ub, vb, yaw_deg)
        b.cyl_axis_uvz((*qa, z0 + 0.28), (*qb, z0 + 0.28), 0.011, "BrassGold", segs=6)
    # Cushioned seat & smooth curved wraparound navy backrest
    b.cyl_uvz(cu, cv, z0 + 0.728, z0 + 0.785, 0.22, mat, segs=16, smooth=True)
    r_in, r_out = 0.19, 0.24
    segs = 8
    a0, a1 = math.radians(110.0), math.radians(250.0)
    zb, zt = z0 + 0.794, z0 + 1.12
    mid = b._mid(mat)
    in_b, in_t, out_b, out_t = [], [], [], []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * (i / segs)
        ca, sa = math.cos(a), math.sin(a)
        iu, iv = _ruv(cu, cv, ca * r_in, sa * r_in, yaw_deg)
        ou, ov = _ruv(cu, cv, ca * r_out, sa * r_out, yaw_deg)
        in_b.append(b.bm.verts.new(uvz(iu, iv, zb)))
        in_t.append(b.bm.verts.new(uvz(iu, iv, zt)))
        out_b.append(b.bm.verts.new(uvz(ou, ov, zb)))
        out_t.append(b.bm.verts.new(uvz(ou, ov, zt)))
    for i in range(segs):
        for q in (
            (out_b[i], out_b[i + 1], out_t[i + 1], out_t[i]),
            (in_b[i + 1], in_b[i], in_t[i], in_t[i + 1]),
            (in_t[i], out_t[i], out_t[i + 1], in_t[i + 1]),
            (out_b[i], in_b[i], in_b[i + 1], out_b[i + 1]),
        ):
            try:
                f = b.bm.faces.new(q)
                f.material_index = mid
                f.smooth = True
            except ValueError:
                pass
    for q in ((in_b[0], out_b[0], out_t[0], in_t[0]), (out_b[-1], in_b[-1], in_t[-1], out_t[-1])):
        try:
            f = b.bm.faces.new(q)
            f.material_index = mid
        except ValueError:
            pass


def add_velvet_dining_chair(b, cu, cv, z0, yaw_deg=0.0, mat="TealVelvet"):
    """Plush curved velvet dining armchair matching ktgy_bhp_02.jpg!"""
    for du in (-0.21, 0.21):
        for dv in (-0.21, 0.21):
            lu, lv = _ruv(cu, cv, du, dv, yaw_deg)
            b.cyl_uvz(lu, lv, z0 + 0.010, z0 + 0.440, 0.020, "SteelDark", segs=8)
    b.cyl_uvz(cu, cv, z0 + 0.448, z0 + 0.505, 0.25, mat, segs=16, smooth=True)
    r_in, r_out = 0.22, 0.28
    segs = 10
    a0, a1 = math.radians(95.0), math.radians(265.0)
    zb = z0 + 0.514
    mid = b._mid(mat)
    in_b, in_t, out_b, out_t = [], [], [], []
    for i in range(segs + 1):
        u = i / segs
        a = a0 + (a1 - a0) * u
        zt = z0 + 0.72 + 0.18 * (math.sin(math.pi * u) ** 0.7)
        ca, sa = math.cos(a), math.sin(a)
        iu, iv = _ruv(cu, cv, ca * r_in, sa * r_in, yaw_deg)
        ou, ov = _ruv(cu, cv, ca * r_out, sa * r_out, yaw_deg)
        in_b.append(b.bm.verts.new(uvz(iu, iv, zb)))
        in_t.append(b.bm.verts.new(uvz(iu, iv, zt)))
        out_b.append(b.bm.verts.new(uvz(ou, ov, zb)))
        out_t.append(b.bm.verts.new(uvz(ou, ov, zt)))
    for i in range(segs):
        for q in (
            (out_b[i], out_b[i + 1], out_t[i + 1], out_t[i]),
            (in_b[i + 1], in_b[i], in_t[i], in_t[i + 1]),
            (in_t[i], out_t[i], out_t[i + 1], in_t[i + 1]),
            (out_b[i], in_b[i], in_b[i + 1], out_b[i + 1]),
        ):
            try:
                f = b.bm.faces.new(q)
                f.material_index = mid
                f.smooth = True
            except ValueError:
                pass
    for q in ((in_b[0], out_b[0], out_t[0], in_t[0]), (out_b[-1], in_b[-1], in_t[-1], out_t[-1])):
        try:
            f = b.bm.faces.new(q)
            f.material_index = mid
        except ValueError:
            pass


def add_steakhouse_table_set(b, cu, cv, z0, size=1.12, n_chairs=4, chair_mat="TealVelvet"):
    """White-tablecloth steakhouse dining table w/ plates, stemmed wine glasses, warm table candle & velvet armchairs (ktgy_bhp_02.jpg!)."""
    b.cyl_uvz(cu, cv, z0 + 0.010, z0 + 0.040, 0.34, "SteelDark", segs=14)
    b.cyl_uvz(cu, cv, z0 + 0.048, z0 + 0.720, 0.08, "SteelDark", segs=10)
    # Crisp draped white linen tablecloth (recessed skirt + flat tabletop!)
    hs = size * 0.5
    b.box_uvz(cu - hs, cu + hs, cv - hs, cv + hs, z0 + 0.42, z0 + 0.76, "TableLinen")
    # Place settings: porcelain dinner plates + stemmed wine glasses + glowing center amber candle!
    b.cyl_uvz(cu, cv, z0 + 0.768, z0 + 0.85, 0.036, "LightAmber", segs=10)
    for k in range(n_chairs):
        a = 2.0 * math.pi * k / n_chairs
        pu, pv = cu + math.cos(a) * (hs - 0.18), cv + math.sin(a) * (hs - 0.18)
        b.cyl_uvz(pu, pv, z0 + 0.768, z0 + 0.784, 0.11, "Porcelain", segs=14)
        # Stemmed wine glass beside plate
        gu, gv = cu + math.cos(a + 0.35) * (hs - 0.18), cv + math.sin(a + 0.35) * (hs - 0.18)
        b.cyl_uvz(gu, gv, z0 + 0.768, z0 + 0.855, 0.008, "Chrome", segs=6)
        b.cyl_uvz(gu, gv, z0 + 0.862, z0 + 0.945, 0.034, "Porcelain", segs=10, r_top=0.028)
        # Velvet dining chair facing table
        chu, chv = cu + math.cos(a) * (hs + 0.36), cv + math.sin(a) * (hs + 0.36)
        add_velvet_dining_chair(b, chu, chv, z0, yaw_deg=math.degrees(a) + 180.0, mat=chair_mat)


def add_host_podium(b, cu, cv, z0, yaw_deg=0.0):
    """Iconic fluted charcoal & brushed-brass oval Host Stand w/ armillary sphere (ktgy_bhp_09.jpg!)."""
    # Fluted dark vertical ribbing base + warm under-lip LED glow + brushed brass upper fascia
    b.rot_box_uvz(cu, cv, z0 + 0.010, z0 + 0.74, 0.56, 1.32, yaw_deg, "SteelDark")
    for k in range(-6, 7):
        ru, rv = _ruv(cu, cv, 0.295, k * 0.095, yaw_deg)
        b.cyl_uvz(ru, rv, z0 + 0.02, z0 + 0.73, 0.022, "SteelDark", segs=8)
    b.rot_box_uvz(cu, cv, z0 + 0.748, z0 + 0.772, 0.58, 1.34, yaw_deg, "LightAmber")
    b.rot_box_uvz(cu, cv, z0 + 0.780, z0 + 1.08, 0.60, 1.38, yaw_deg, "BrassGold", mat_top="WalnutDark")
    # Sculpted OPEN 3-Ring Crossed Brass Armillary Sphere & Glass Vase w/ Multi-Leaf Greenery + White Roses (`ktgy_bhp_09.jpg`!)
    su, sv = _ruv(cu, cv, 0.0, -0.34, yaw_deg)
    b.cyl_uvz(su, sv, z0 + 1.088, z0 + 1.115, 0.075, "BrassGold", segs=14)
    b.cyl_uvz(su, sv, z0 + 1.122, z0 + 1.185, 0.016, "BrassGold", segs=8)
    zc_arm, r_arm = z0 + 1.32, 0.125
    n_h = 16
    for ring_mode in (0, 1, 2):
        for i in range(n_h):
            a0 = 2.0 * math.pi * i / n_h
            a1 = 2.0 * math.pi * (i + 1) / n_h
            if ring_mode == 0:    # Horizontal equatorial brass hoop
                p0 = (*_ruv(su, sv, math.cos(a0) * r_arm, math.sin(a0) * r_arm, yaw_deg), zc_arm)
                p1 = (*_ruv(su, sv, math.cos(a1) * r_arm, math.sin(a1) * r_arm, yaw_deg), zc_arm)
            elif ring_mode == 1:  # Vertical meridian brass hoop 1
                p0 = (*_ruv(su, sv, math.cos(a0) * r_arm, 0.0, yaw_deg), zc_arm + math.sin(a0) * r_arm)
                p1 = (*_ruv(su, sv, math.cos(a1) * r_arm, 0.0, yaw_deg), zc_arm + math.sin(a1) * r_arm)
            else:                 # Vertical meridian brass hoop 2 (90° crossed!)
                p0 = (*_ruv(su, sv, 0.0, math.cos(a0) * r_arm, yaw_deg), zc_arm + math.sin(a0) * r_arm)
                p1 = (*_ruv(su, sv, 0.0, math.cos(a1) * r_arm, yaw_deg), zc_arm + math.sin(a1) * r_arm)
            b.cyl_axis_uvz(p0, p1, 0.006, "BrassGold", segs=6)
    # Diagonal polar axis arrow piercing the armillary sphere
    pa0 = (*_ruv(su, sv, -0.10, -0.08, yaw_deg), zc_arm - 0.12)
    pa1 = (*_ruv(su, sv, 0.10, 0.08, yaw_deg), zc_arm + 0.12)
    b.cyl_axis_uvz(pa0, pa1, 0.005, "BrassGold", segs=6)
    # Sculpted dark-glass cylinder vase w/ organic multi-leaf emerald foliage sprigs & white rose blossoms!
    from pdc_site import _add_leaf_diamond
    import random as _rnd
    vu, vv = _ruv(cu, cv, 0.0, 0.36, yaw_deg)
    b.cyl_uvz(vu, vv, z0 + 1.088, z0 + 1.29, 0.062, "BottleClear", segs=14, r_top=0.052, smooth=True)
    b.cyl_uvz(vu, vv, z0 + 1.095, z0 + 1.28, 0.048, "LeafA", segs=10)
    rng_v = _rnd.Random(901)
    for k_l in range(18):
        ang = k_l * (2.0 * math.pi / 18.0) + rng_v.uniform(-0.2, 0.2)
        rr = rng_v.uniform(0.03, 0.14)
        lz = z0 + rng_v.uniform(1.31, 1.47)
        _add_leaf_diamond(b, vu + math.cos(ang) * rr, vv + math.sin(ang) * rr, lz,
                          0.032, 0.058, 0.018, math.degrees(ang), rng_v.uniform(-35, 35),
                          ("LeafA", "LeafB", "PineDark")[k_l % 3])
    for k_f in range(9):
        ang = k_f * (2.0 * math.pi / 9.0) + rng_v.uniform(-0.15, 0.15)
        rr = rng_v.uniform(0.02, 0.11)
        lz = z0 + rng_v.uniform(1.36, 1.49)
        _add_leaf_diamond(b, vu + math.cos(ang) * rr, vv + math.sin(ang) * rr, lz,
                          0.032, 0.034, 0.022, math.degrees(ang), rng_v.uniform(-20, 20), "FlowerWhite")


def add_wall_sconce(b, cu, cv, z_mid, face_dir="v_neg"):
    """Tall glowing vertical brass & frosted glass tube wall sconce (ktgy_bhp_09.jpg & ces_web_04.jpg!)."""
    du = 0.08 if face_dir == "u_pos" else (-0.08 if face_dir == "u_neg" else 0.0)
    dv = 0.08 if face_dir == "v_pos" else (-0.08 if face_dir == "v_neg" else 0.0)
    u, v = cu + du, cv + dv
    b.cyl_uvz(u, v, z_mid - 0.44, z_mid - 0.34, 0.012, "BrassGold", segs=8)
    b.cyl_uvz(u, v, z_mid - 0.33, z_mid + 0.33, 0.032, "LightWarm", segs=12)
    b.cyl_uvz(u, v, z_mid + 0.34, z_mid + 0.44, 0.012, "BrassGold", segs=8)


def add_pleated_drape_uvz(b, cu, cv, z0, z1, width=1.20, along="u", mat="EmeraldDrape"):
    """Soft undulating pleated velvet drapery panel."""
    n = max(6, int(width / 0.14))
    for i in range(n):
        off = -0.5 * width + (i + 0.5) * (width / n)
        wob = 0.032 if (i % 2 == 0) else -0.032
        if along == "u":
            b.cyl_uvz(cu + off, cv + wob, z0 + 0.02, z1 - 0.04, 0.055, mat, segs=10, smooth=True)
        else:
            b.cyl_uvz(cu + wob, cv + off, z0 + 0.02, z1 - 0.04, 0.055, mat, segs=10, smooth=True)


def add_toilet_and_grab_bars(b, cu, cv, z0, yaw_deg=0.0):
    """Sculpted porcelain ADA toilet w/ chrome Sloan flushometer, TP dispenser & dual chrome grab bars."""
    b.cyl_uvz(cu, cv, z0 + 0.010, z0 + 0.234, 0.15, "Porcelain", segs=14, r_top=0.12)
    pu, pv = _ruv(cu, cv, 0.04, 0.0, yaw_deg)
    b.cyl_uvz(pu, pv, z0 + 0.244, z0 + 0.414, 0.21, "Porcelain", segs=16, r_top=0.22)
    b.cyl_uvz(pu, pv, z0 + 0.424, z0 + 0.456, 0.21, "QuartzWhite", segs=16)
    fu, fv = _ruv(cu, cv, -0.22, 0.0, yaw_deg)
    b.cyl_uvz(fu, fv, z0 + 0.38, z0 + 0.790, 0.020, "Chrome", segs=10)
    b.cyl_uvz(fu, fv, z0 + 0.800, z0 + 0.88, 0.044, "Chrome", segs=10)
    g0 = _ruv(cu, cv, -0.34, -0.46, yaw_deg)
    g1 = _ruv(cu, cv, -0.34, 0.46, yaw_deg)
    b.cyl_axis_uvz((*g0, z0 + 0.88), (*g1, z0 + 0.88), 0.022, "Chrome", segs=10)
    s0 = _ruv(cu, cv, -0.28, -0.52, yaw_deg)
    s1 = _ruv(cu, cv, 0.56, -0.52, yaw_deg)
    b.cyl_axis_uvz((*s0, z0 + 0.88), (*s1, z0 + 0.88), 0.022, "Chrome", segs=10)
    tpu, tpv = _ruv(cu, cv, 0.24, -0.50, yaw_deg)
    b.rot_box_uvz(tpu, tpv, z0 + 0.52, z0 + 0.76, 0.26, 0.11, yaw_deg, "Stainless")


def add_double_vanity(b, cu, cv, z0, yaw_deg=0.0, width=2.40):
    """Articulated 3D Shaker walnut double-sink vanity w/ pulls, hollow porcelain sinks, faucets, soap & wide mirror."""
    b.rot_box_uvz(cu, cv, z0 + 0.010, z0 + 0.096, 0.50, width - 0.04, yaw_deg, "SteelDark")
    b.rot_box_uvz(cu, cv, z0 + 0.106, z0 + 0.834, 0.54, width, yaw_deg, "WalnutDark")
    dw = (width - 0.08) / 4.0
    for k in range(4):
        yc = -0.5 * (width - 0.08) + (k + 0.5) * dw
        du_p, dv_p = _ruv(cu, cv, 0.290, yc, yaw_deg)
        b.rot_box_uvz(du_p, dv_p, z0 + 0.13, z0 + 0.80, 0.020, dw - 0.026, yaw_deg, "WalnutDark")
        pull_off = (0.34 if (k % 2 == 0) else -0.34) * dw
        hu, hv = _ruv(cu, cv, 0.318, yc + pull_off, yaw_deg)
        b.rot_box_uvz(hu, hv, z0 + 0.56, z0 + 0.72, 0.018, 0.016, yaw_deg, "BrassGold")
    half = width * 0.5
    s1, s2, sw = -0.56, 0.56, 0.22
    for ya, yb in ((-half, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, half)):
        mu, mv = _ruv(cu, cv, 0.0, 0.5 * (ya + yb), yaw_deg)
        b.rot_box_uvz(mu, mv, z0 + 0.844, z0 + 0.90, 0.60, yb - ya - 0.016, yaw_deg, "QuartzWhite")
    for sy in (s1, s2):
        for dx, dd in ((-0.21, 0.16), (0.21, 0.16)):
            ru, rv = _ruv(cu, cv, dx, sy, yaw_deg)
            b.rot_box_uvz(ru, rv, z0 + 0.844, z0 + 0.90, dd, 2 * sw - 0.018, yaw_deg, "QuartzWhite")
        bu, bv = _ruv(cu, cv, 0.0, sy, yaw_deg)
        b.rot_box_uvz(bu, bv, z0 + 0.72, z0 + 0.76, 0.26, 0.40, yaw_deg, "Porcelain")
        b.cyl_uvz(bu, bv, z0 + 0.768, z0 + 0.782, 0.028, "Chrome", segs=10)
        fu, fv = _ruv(cu, cv, -0.22, sy, yaw_deg)
        b.cyl_uvz(fu, fv, z0 + 0.910, z0 + 1.09, 0.016, "Chrome", segs=8)
        fu2, fv2 = _ruv(cu, cv, -0.06, sy, yaw_deg)
        b.cyl_axis_uvz((fu, fv, z0 + 1.09), (fu2, fv2, z0 + 1.05), 0.014, "Chrome", segs=8)
        spu, spv = _ruv(cu, cv, -0.20, sy + 0.18, yaw_deg)
        b.cyl_uvz(spu, spv, z0 + 0.910, z0 + 1.02, 0.014, "Chrome", segs=8)
    bsu, bsv = _ruv(cu, cv, -0.28, 0.0, yaw_deg)
    b.rot_box_uvz(bsu, bsv, z0 + 0.910, z0 + 1.04, 0.03, width, yaw_deg, "QuartzWhite")
    mu, mv = _ruv(cu, cv, -0.285, 0.0, yaw_deg)
    b.rot_box_uvz(mu, mv, z0 + 1.12, z0 + 2.20, 0.03, width - 0.08, yaw_deg, "BronzeFrame")
    mfu, mfv = _ruv(cu, cv, -0.258, 0.0, yaw_deg)
    b.rot_box_uvz(mfu, mfv, z0 + 1.16, z0 + 2.16, 0.008, width - 0.16, yaw_deg, "Mirror")


def add_sculpted_bottle(b, cu, cv, z0, mat="BottleAmber", h=0.30, r=0.036):
    """Sculpted dark-glass spirits/wine bottle w/ shoulder taper, neck & brushed-gold cap (0/0 SAT!)."""
    z1 = z0 + h * 0.56
    z2 = z1 + 0.008
    z3 = z2 + h * 0.14
    z4 = z3 + 0.008
    z5 = z4 + h * 0.14
    z6 = z5 + 0.008
    b.cyl_uvz(cu, cv, z0, z1, r, mat, segs=10, smooth=True)
    b.cyl_uvz(cu, cv, z2, z3, r, mat, segs=10, r_top=r * 0.36, smooth=True)
    b.cyl_uvz(cu, cv, z4, z5, r * 0.35, mat, segs=8, smooth=True)
    b.cyl_uvz(cu, cv, z6, z6 + 0.022, r * 0.37, "BrassGold", segs=8)


def add_tufted_banquette_booth(b, cu, cv, z0, length=2.60, depth=0.84, double_sided=False, mat="TealVelvet"):
    """Plush channel-tufted velvet steakhouse banquette booth on recessed dark-walnut plinth (0/0 SAT!)."""
    hl = length * 0.5
    hd = depth * 0.5
    b.box_uvz(cu - hl + 0.06, cu + hl - 0.06, cv - hd + 0.06, cv + hd - 0.06, z0 + 0.012, z0 + 0.15, "WalnutDark")
    b.box_uvz(cu - hl, cu + hl, cv - hd + 0.05, cv + hd - 0.05, z0 + 0.158, z0 + 0.41, mat)
    n_ch = max(6, int(length / 0.28))
    cw = (length - 0.08) / n_ch
    for i in range(n_ch):
        xu = cu - (length - 0.08) * 0.5 + (i + 0.5) * cw
        if double_sided:
            b.cyl_axis_uvz((xu - cw * 0.42, cv - hd + 0.08, z0 + 0.43), (xu + cw * 0.42, cv - hd + 0.08, z0 + 0.43), 0.058, mat, segs=10)
            b.cyl_axis_uvz((xu - cw * 0.42, cv + hd - 0.08, z0 + 0.43), (xu + cw * 0.42, cv + hd - 0.08, z0 + 0.43), 0.058, mat, segs=10)
            b.cyl_uvz(xu, cv - 0.126, z0 + 0.45, z0 + 1.04, min(cw * 0.44, 0.116), mat, segs=12, smooth=True)
            b.cyl_uvz(xu, cv + 0.126, z0 + 0.45, z0 + 1.04, min(cw * 0.44, 0.116), mat, segs=12, smooth=True)
        else:
            b.cyl_axis_uvz((xu - cw * 0.42, cv - hd + 0.09, z0 + 0.43), (xu + cw * 0.42, cv - hd + 0.09, z0 + 0.43), 0.058, mat, segs=10)
            b.cyl_uvz(xu, cv + hd - 0.12, z0 + 0.45, z0 + 1.04, cw * 0.44, mat, segs=12, smooth=True)
    if double_sided:
        b.cyl_axis_uvz((cu - hl + 0.04, cv, z0 + 1.15), (cu + hl - 0.04, cv, z0 + 1.15), 0.095, mat, segs=12)
    else:
        b.cyl_axis_uvz((cu - hl + 0.04, cv + hd - 0.12, z0 + 1.15), (cu + hl - 0.04, cv + hd - 0.12, z0 + 1.15), 0.090, mat, segs=12)


def add_plush_club_sofa(b, cu, cv, z0, yaw_deg=0.0, length=2.10, mat="NavyVelvet"):
    """Tailored luxury 3-seat clubhouse lounge sofa w/ tapered walnut legs & sculpted beveled rectangular cushions (ZERO sphere balls!)."""
    hl = length * 0.5
    for du in (-0.34, 0.34):
        for dv in (-hl + 0.14, hl - 0.14):
            lu, lv = _ruv(cu, cv, du, dv, yaw_deg)
            b.cyl_uvz(lu, lv, z0 + 0.010, z0 + 0.155, 0.026, "WalnutDark", segs=8)
    # Upholstered lower deck frame & full-width tailored rear back frame
    b.rot_box_uvz(cu, cv, z0 + 0.163, z0 + 0.32, 0.80, length - 0.04, yaw_deg, mat)
    bu_f, bv_f = _ruv(cu, cv, -0.33, 0.0, yaw_deg)
    b.rot_box_uvz(bu_f, bv_f, z0 + 0.328, z0 + 0.84, 0.14, length - 0.04, yaw_deg, mat)
    # 3 tailored stepped/beveled rectangular seat cushions & rectangular backrest cushions (0/0 SAT!)
    cw = (length - 0.36) / 3.0
    for k in (-1, 0, 1):
        yc = k * cw
        su, sv = _ruv(cu, cv, 0.07, yc, yaw_deg)
        b.rot_box_uvz(su, sv, z0 + 0.328, z0 + 0.455, 0.58, cw - 0.025, yaw_deg, mat)
        b.rot_box_uvz(su, sv, z0 + 0.463, z0 + 0.495, 0.52, cw - 0.065, yaw_deg, mat)
        ru, rv = _ruv(cu, cv, -0.17, yc, yaw_deg)
        b.rot_box_uvz(ru, rv, z0 + 0.503, z0 + 0.825, 0.14, cw - 0.032, yaw_deg, mat)
        b.rot_box_uvz(ru, rv, z0 + 0.833, z0 + 0.865, 0.10, cw - 0.075, yaw_deg, mat)
    # Clean tailored rectangular armrests strictly clear of rear back frame!
    for side in (-1.0, 1.0):
        au, av = _ruv(cu, cv, 0.07, side * (hl - 0.09), yaw_deg)
        b.rot_box_uvz(au, av, z0 + 0.328, z0 + 0.62, 0.62, 0.14, yaw_deg, mat)
        a0 = _ruv(cu, cv, -0.23, side * (hl - 0.09), yaw_deg)
        a1 = _ruv(cu, cv, 0.37, side * (hl - 0.09), yaw_deg)
        b.cyl_axis_uvz((*a0, z0 + 0.635), (*a1, z0 + 0.635), 0.064, mat, segs=10)
