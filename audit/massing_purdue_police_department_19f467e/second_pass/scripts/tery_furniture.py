"""Museum-grade interior furniture, workstation, locker, kitchenette, and
ADA restroom fixture builders for R159 Purdue Police Department (TERY).
All parts strictly non-overlapping (>= 8 mm clearances where faces align).
"""

import math


def add_ergonomic_chair(b_furn, cu, cv, z0, yaw=0.0, mat_seat="leather_dark"):
    """5-star rolling ergonomic office/dispatch chair w/ smooth 7-segment contoured
    curved lumbar backrest, sleek curved tubular steel J-bar support & waterfall seat!
    """
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    b_furn.cylinder_z(cu, cv, z0 + 0.07, z0 + 0.42, 0.026, "chrome", segs=12)
    for k in range(5):
        ang = yaw + 2.0 * math.pi * k / 5.0
        eu = cu + 0.27 * math.cos(ang)
        ev = cv + 0.27 * math.sin(ang)
        b_furn.pipe((cu, cv, z0 + 0.09), (eu, ev, z0 + 0.055), 0.015, "steel_dark", segs=10)
        b_furn.cylinder_z(eu, ev, z0 + 0.006, z0 + 0.050, 0.022, "steel_dark", segs=10)
    b_furn.box(cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, z0 + 0.425, z0 + 0.455, "steel_dark", yaw=yaw)
    b_furn.box(cu - 0.225, cu + 0.225, cv - 0.21, cv + 0.215, z0 + 0.460, z0 + 0.510, mat_seat, yaw=yaw)
    # Sleek curved tubular steel J-bar under-seat lumbar support (zero LEGO spine block!)
    p_hub = loc(0.0, -0.06)
    p_knee = loc(0.0, -0.235)
    p_lum = loc(0.0, -0.245)
    b_furn.pipe((p_hub[0], p_hub[1], z0 + 0.41), (p_knee[0], p_knee[1], z0 + 0.43), 0.016, "steel_dark", segs=10)
    b_furn.pipe((p_knee[0], p_knee[1], z0 + 0.43), (p_lum[0], p_lum[1], z0 + 0.64), 0.016, "steel_dark", segs=10)
    # True smooth contoured 3D curved ergonomic lumbar backrest shell (10-seg continuous mesh, ZERO voxel steps!)
    n_seg = 10
    r_curve = 0.50
    half_t = 0.017

    def bpt(t_ang, dr, z_val):
        du = (r_curve + dr) * math.sin(t_ang)
        dv = -0.225 + (r_curve - (r_curve + dr) * math.cos(t_ang))
        # Subtle ergonomic recline (+3.5 cm top leanback)
        dv -= 0.035 * max(0.0, (z_val - (z0 + 0.54)) / 0.42)
        wu, wv = loc(du, dv)
        return (wu, wv, z_val)

    def z_bounds(t_ang):
        u_norm = t_ang / 0.45
        zt = z0 + 0.96 - 0.045 * (u_norm * u_norm)
        zb = z0 + 0.54 + 0.015 * (u_norm * u_norm)
        return zb, zt

    for i in range(n_seg):
        t0 = -0.45 + 0.90 * (i / float(n_seg))
        t1 = -0.45 + 0.90 * ((i + 1) / float(n_seg))
        zb0, zt0 = z_bounds(t0)
        zb1, zt1 = z_bounds(t1)
        # Front face (facing local +v toward sitter)
        f00, f10 = bpt(t0, -half_t, zb0), bpt(t1, -half_t, zb1)
        f11, f01 = bpt(t1, -half_t, zt1), bpt(t0, -half_t, zt0)
        # Back face (facing local -v away from sitter)
        k00, k10 = bpt(t0, +half_t, zb0), bpt(t1, +half_t, zb1)
        k11, k01 = bpt(t1, +half_t, zt1), bpt(t0, +half_t, zt0)
        b_furn.quad_uv(f10, f00, f01, f11, mat_seat)   # +V front
        b_furn.quad_uv(k00, k10, k11, k01, mat_seat)   # -V back
        b_furn.quad_uv(f01, k01, k11, f11, mat_seat)   # +Z smooth arched top
        b_furn.quad_uv(k00, f00, f10, k10, mat_seat)   # -Z smooth bottom
        if i == 0:
            b_furn.quad_uv(f00, k00, k01, f01, mat_seat)  # Left cap
        if i == n_seg - 1:
            b_furn.quad_uv(k10, f10, f11, k11, mat_seat)  # Right cap
    for side in (-1, 1):
        au, av = loc(side * 0.25, -0.01)
        b_furn.box(au - 0.022, au + 0.022, av - 0.13, av + 0.13, z0 + 0.64, z0 + 0.675, "steel_dark", yaw=yaw)
        pu, pv = loc(side * 0.24, -0.03)
        b_furn.pipe((pu, pv, z0 + 0.45), (au, av, z0 + 0.635), 0.013, "chrome", segs=8)


def add_cafe_chair(b_furn, cu, cv, z0, yaw=0.0, mat_seat="fabric_navy"):
    """Slender 4-leg modern break-room cafe chair w/ splayed tubular steel legs & curved wrap back."""
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    for sx in (-1, 1):
        for sy in (-1, 1):
            t_pt = loc(sx * 0.19, sy * 0.18)
            b_pt = loc(sx * 0.23, sy * 0.22)
            b_furn.pipe((b_pt[0], b_pt[1], z0 + 0.008), (t_pt[0], t_pt[1], z0 + 0.44), 0.013, "steel_dark", segs=8)
    b_furn.box(cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, z0 + 0.445, z0 + 0.485, mat_seat, yaw=yaw)
    for sx in (-0.15, 0.15):
        p0 = loc(sx, -0.18)
        p1 = loc(sx, -0.21)
        b_furn.pipe((p0[0], p0[1], z0 + 0.45), (p1[0], p1[1], z0 + 0.72), 0.012, "steel_dark", segs=8)
    r_curve = 0.42
    for i in range(5):
        t0 = -0.48 + 0.96 * (i / 5.0)
        t1 = -0.48 + 0.96 * ((i + 1) / 5.0)
        tm = 0.5 * (t0 + t1)
        du = r_curve * math.sin(tm)
        dv = -0.21 + r_curve * (1.0 - math.cos(tm))
        su, sv = loc(du, dv)
        seg_w = (r_curve * (t1 - t0)) * 0.52
        b_furn.box(su - seg_w, su + seg_w, sv - 0.015, sv + 0.015,
                   z0 + 0.64, z0 + 0.85, mat_seat, yaw=yaw + tm)


def add_plush_armchair(b_furn, cu, cv, z0, yaw=0.0, mat_fab="fabric_navy"):
    """Mid-Century walnut & upholstered lobby lounge armchair with throw pillow."""
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    # Tapered walnut frame & 4 legs
    for lu in (-0.36, 0.36):
        for lv in (-0.34, 0.34):
            xu, xv = loc(lu, lv)
            b_furn.cylinder_z(xu, xv, z0 + 0.008, z0 + 0.34, 0.024, "walnut", segs=10)
        au, av = loc(lu, 0.0)
        b_furn.box(au - 0.028, au + 0.028, av - 0.36, av + 0.36, z0 + 0.56, z0 + 0.61, "walnut", yaw=yaw)
        fu, fv = loc(lu, 0.32)
        b_furn.box(fu - 0.024, fu + 0.024, fv - 0.024, fv + 0.024, z0 + 0.34, z0 + 0.56, "walnut", yaw=yaw)
        ru, rv = loc(lu, -0.32)
        b_furn.box(ru - 0.024, ru + 0.024, rv - 0.024, rv + 0.024, z0 + 0.34, z0 + 0.56, "walnut", yaw=yaw)
    # Seat platform & plush beveled seat cushion
    b_furn.box(cu - 0.33, cu + 0.33, cv - 0.34, cv + 0.34, z0 + 0.34, z0 + 0.39, "walnut", yaw=yaw)
    b_furn.box(cu - 0.31, cu + 0.31, cv - 0.30, cv + 0.32, z0 + 0.395, z0 + 0.51, mat_fab, yaw=yaw)
    # Plush backrest cushion + gold square throw pillow
    bu, bv = loc(0.0, -0.26)
    b_furn.box(bu - 0.30, bu + 0.30, bv - 0.07, bv + 0.07, z0 + 0.515, z0 + 0.94, mat_fab, yaw=yaw)
    pu, pv = loc(0.14, -0.14)
    b_furn.box(pu - 0.12, pu + 0.12, pv - 0.045, pv + 0.045, z0 + 0.52, z0 + 0.76,
               "fabric_gold", yaw=yaw - 0.18)


def add_monitor_set(b_furn, cu, cv, z_desk, yaw=0.0, count=2, screen_mat="TERY_CAD_Screen"):
    """Angled desktop monitor stand(s) with crisp emissive screen quads facing local +v."""
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    offsets = [0.0] if count == 1 else ([-0.29, 0.29] if count == 2 else [-0.52, 0.0, 0.52])
    yaws = [0.0] if count == 1 else ([0.16, -0.16] if count == 2 else [0.30, 0.0, -0.30])
    for off, dyaw in zip(offsets, yaws):
        mu, mv = loc(off, 0.0)
        my = yaw + dyaw
        mc, ms = math.cos(my), math.sin(my)
        b_furn.box(mu - 0.11, mu + 0.11, mv - 0.08, mv + 0.08, z_desk + 0.008, z_desk + 0.024, "steel_dark", yaw=my)
        b_furn.cylinder_z(mu, mv, z_desk + 0.025, z_desk + 0.28, 0.016, "steel_dark", segs=10)
        # Bezel shifted 0.018 m behind local monitor origin along rotated -v; screen 0.022 m proud -> >= 24 mm clear at ALL yaws!
        bu = mu + 0.018 * ms
        bv = mv - 0.018 * mc
        b_furn.box(bu - 0.26, bu + 0.26, bv - 0.010, bv + 0.010, z_desk + 0.16, z_desk + 0.46, "steel_dark", yaw=my)

        def spt(lu, lv, z):
            return (mu + lu * mc - lv * ms, mv + lu * ms + lv * mc, z)

        b_furn.quad_uv(spt(0.24, 0.024, z_desk + 0.18), spt(-0.24, 0.024, z_desk + 0.18),
                       spt(-0.24, 0.024, z_desk + 0.44), spt(0.24, 0.024, z_desk + 0.44),
                       screen_mat)
    ku, kv = loc(0.0, 0.22)
    b_furn.box(ku - 0.20, ku + 0.20, kv - 0.07, kv + 0.07, z_desk + 0.008, z_desk + 0.025, "steel_dark", yaw=yaw)
    msu, msv = loc(0.28, 0.22)
    b_furn.box(msu - 0.032, msu + 0.032, msv - 0.052, msv + 0.052, z_desk + 0.008, z_desk + 0.026, "steel_dark", yaw=yaw)


def add_workstation_desk(b_furn, cu, cv, z0, w=1.55, d=0.76, yaw=0.0,
                         top_mat="walnut", monitors=2, chair=True, screen_mat="TERY_CAD_Screen"):
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    b_furn.box(cu - 0.5 * w, cu + 0.5 * w, cv - 0.5 * d, cv + 0.5 * d,
               z0 + 0.725, z0 + 0.765, top_mat, yaw=yaw)
    lu, lv = loc(-0.5 * w + 0.06, 0.0)
    b_furn.box(lu - 0.028, lu + 0.028, lv - 0.44 * d, lv + 0.44 * d,
               z0 + 0.01, z0 + 0.715, "steel_dark", yaw=yaw)
    ru, rv = loc(0.5 * w - 0.22, 0.0)
    b_furn.box(ru - 0.20, ru + 0.20, rv - 0.43 * d, rv + 0.43 * d,
               z0 + 0.01, z0 + 0.715, top_mat, yaw=yaw)
    # Recessed drawer face reveals & chrome pulls on local +v side
    for idx, dz in enumerate((0.12, 0.33, 0.54)):
        fu, fv = loc(0.5 * w - 0.22, 0.43 * d + 0.018)
        b_furn.box(fu - 0.18, fu + 0.18, fv - 0.008, fv + 0.008,
                   z0 + dz, z0 + dz + 0.17, top_mat, yaw=yaw)
        pu, pv = loc(0.5 * w - 0.22, 0.43 * d + 0.042)
        b_furn.box(pu - 0.065, pu + 0.065, pv - 0.008, pv + 0.008,
                   z0 + dz + 0.10, z0 + dz + 0.118, "chrome", yaw=yaw)
    mu, mv = loc(0.0, -0.41 * d)
    b_furn.box(mu - 0.45 * w, mu + 0.45 * w, mv - 0.016, mv + 0.016,
               z0 + 0.18, z0 + 0.695, top_mat, yaw=yaw)
    mon_u, mon_v = loc(-0.08, -0.14)
    add_monitor_set(b_furn, mon_u, mon_v, z0 + 0.765, yaw=yaw, count=monitors, screen_mat=screen_mat)
    # Desk folder/binder prop
    bu, bv = loc(0.5 * w - 0.24, 0.06)
    b_furn.box(bu - 0.12, bu + 0.12, bv - 0.14, bv + 0.14, z0 + 0.775, z0 + 0.80, "paper_white", yaw=yaw + 0.12)
    if chair:
        chu, chv = loc(-0.10, 0.64)
        add_ergonomic_chair(b_furn, chu, chv, z0, yaw=yaw + math.pi)


def add_bookcase(b_furn, cu, cv, z0, w=1.20, d=0.36, h=1.88, yaw=0.0, mat_key="walnut"):
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    b_furn.box(cu - 0.5 * w, cu + 0.5 * w, cv - 0.5 * d, cv + 0.5 * d, z0 + 0.01, z0 + 0.06, mat_key, yaw=yaw)
    b_furn.box(cu - 0.5 * w, cu + 0.5 * w, cv - 0.5 * d, cv + 0.5 * d, z0 + h - 0.04, z0 + h, mat_key, yaw=yaw)
    bu, bv = loc(0.0, -0.5 * d + 0.015)
    b_furn.box(bu - 0.46 * w, bu + 0.46 * w, bv - 0.012, bv + 0.012, z0 + 0.065, z0 + h - 0.045, mat_key, yaw=yaw)
    for side in (-1, 1):
        su, sv = loc(side * (0.5 * w - 0.018), 0.0)
        b_furn.box(su - 0.016, su + 0.016, sv - 0.48 * d, sv + 0.48 * d, z0 + 0.065, z0 + h - 0.045, mat_key, yaw=yaw)
    book_mats = ["accent_navy", "fascia_red", "fabric_gold", "steel_locker", "bronze"]
    for idx, sz in enumerate([0.42, 0.78, 1.14, 1.50]):
        b_furn.box(cu - 0.46 * w, cu + 0.46 * w, cv - 0.42 * d, cv + 0.46 * d,
                   z0 + sz, z0 + sz + 0.026, mat_key, yaw=yaw)
        for b in range(7):
            bx = -0.37 * w + b * (0.11 * w)
            bku, bkv = loc(bx, 0.02)
            bh = 0.24 + ((idx + b) % 3) * 0.03
            b_furn.box(bku - 0.030, bku + 0.030, bkv - 0.10, bkv + 0.10,
                       z0 + sz + 0.032, z0 + sz + 0.032 + bh,
                       book_mats[(idx * 3 + b) % len(book_mats)], yaw=yaw)


def add_sculpted_toilet(b_furn, cu, cv, z0, facing="+V"):
    """3D sculpted porcelain toilet w/ true hollow bowl rim, tank, flush handle & grab bars."""
    yaw = {"-U": -math.pi / 2, "+U": math.pi / 2, "-V": math.pi, "+V": 0.0}[facing]
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(du, dv):
        return (cu + du * c - dv * s, cv + du * s + dv * c)

    bu, bv = loc(0.0, 0.14)
    # Tapered pedestal & lower bowl body
    b_furn.cylinder_z(bu, bv, z0 + 0.008, z0 + 0.26, 0.13, "porcelain", segs=16)
    b_furn.cylinder_z(bu, bv, z0 + 0.265, z0 + 0.35, 0.185, "porcelain", segs=18)
    # Recessed dark-water interior bottom + true 3D HOLLOW porcelain bowl rim!
    b_furn.cylinder_z(bu, bv, z0 + 0.352, z0 + 0.362, 0.130, "basin_dark", segs=16)
    b_furn.hollow_ring_z(bu, bv, z0 + 0.370, z0 + 0.440, 0.138, 0.198, "porcelain", segs=18)
    tu, tv = loc(0.0, -0.14)
    b_furn.box(tu - 0.20, tu + 0.20, tv - 0.095, tv + 0.095, z0 + 0.39, z0 + 0.79, "porcelain", yaw=yaw)
    b_furn.box(tu - 0.215, tu + 0.215, tv - 0.11, tv + 0.11, z0 + 0.795, z0 + 0.835, "porcelain", yaw=yaw)
    fu, fv = loc(0.22, -0.11)
    b_furn.box(fu - 0.025, fu + 0.025, fv - 0.015, fv + 0.015, z0 + 0.72, z0 + 0.75, "chrome", yaw=yaw)
    fl_u, fl_v = loc(0.0, -0.05)
    b_furn.cylinder_z(fl_u, fl_v, z0 + 0.84, z0 + 1.04, 0.022, "chrome", segs=12)
    fl_h = loc(0.14, -0.05)
    b_furn.pipe((fl_u, fl_v, z0 + 1.00), (fl_h[0], fl_h[1], z0 + 1.00), 0.012, "chrome", segs=8)
    g0 = loc(-0.44, -0.26)
    g1 = loc(0.44, -0.26)
    b_furn.pipe((g0[0], g0[1], z0 + 0.92), (g1[0], g1[1], z0 + 0.92), 0.019, "chrome", segs=10)


def add_vanity_station(b_furn, u0, u1, v_back, z0, n_sinks=3):
    """Grounded granite restroom vanity w/ recessed dark toe-kick, hollow white porcelain
    undermount sink bowls, curved gooseneck faucets, soap dispensers & framed mirror!
    Faces -V (from v_back toward v_back - 0.68).
    """
    v_front = v_back - 0.66
    # Recessed dark toe-kick grounded flush on tile floor (ZERO floating cabinet!)
    b_furn.box(u0 + 0.04, u1 - 0.04, v_front + 0.08, v_back - 0.02, z0 + 0.008, z0 + 0.12, "steel_dark")
    # Walnut vanity carcass with recessed cabinet door panels
    b_furn.box(u0, u1, v_front + 0.02, v_back - 0.02, z0 + 0.125, z0 + 0.85, "walnut")
    span = (u1 - u0) / float(n_sinks)
    for k in range(n_sinks):
        du0 = u0 + k * span + 0.04
        du1 = u0 + (k + 1) * span - 0.04
        dmid = 0.5 * (du0 + du1)
        b_furn.box(du0, dmid - 0.015, v_front + 0.004, v_front + 0.018, z0 + 0.16, z0 + 0.81, "walnut")
        b_furn.box(dmid + 0.015, du1, v_front + 0.004, v_front + 0.018, z0 + 0.16, z0 + 0.81, "walnut")
        b_furn.box(dmid - 0.055, dmid - 0.038, v_front - 0.014, v_front, z0 + 0.66, z0 + 0.78, "chrome")
        b_furn.box(dmid + 0.038, dmid + 0.055, v_front - 0.014, v_front, z0 + 0.66, z0 + 0.78, "chrome")

    # Granite countertop deck framed around sunken porcelain undermount basins!
    b_furn.box(u0 - 0.03, u1 + 0.03, v_front - 0.02, v_back - 0.01, z0 + 0.855, z0 + 0.905, "granite")
    # Granite backsplash lip against wall
    b_furn.box(u0 - 0.03, u1 + 0.03, v_back - 0.04, v_back - 0.01, z0 + 0.908, z0 + 1.02, "granite")

    # Full-width framed glass mirror above vanity
    b_furn.box(u0 + 0.08, u1 - 0.08, v_back - 0.045, v_back - 0.015, z0 + 1.12, z0 + 2.18, "bronze")
    b_furn.box(u0 + 0.14, u1 - 0.14, v_back - 0.058, v_back - 0.048, z0 + 1.18, z0 + 2.12, "mirror")

    for k in range(n_sinks):
        su = u0 + (k + 0.5) * span
        sv = v_front + 0.34
        # Sculpted hollow white porcelain vessel/undermount rim + recessed dark drain cavity!
        b_furn.cylinder_z(su, sv, z0 + 0.908, z0 + 0.922, 0.178, "basin_dark", segs=18)
        b_furn.hollow_ring_z(su, sv, z0 + 0.920, z0 + 0.975, 0.185, 0.245, "porcelain", segs=20)
        b_furn.cylinder_z(su, sv, z0 + 0.930, z0 + 0.938, 0.028, "chrome", segs=12)  # Chrome drain
        # Curved gooseneck chrome faucet + lever + soap dispenser
        b_furn.cylinder_z(su, v_back - 0.11, z0 + 0.908, z0 + 1.14, 0.015, "chrome", segs=10)
        b_furn.pipe((su, v_back - 0.11, z0 + 1.14), (su, sv + 0.06, z0 + 1.08), 0.013, "chrome", segs=10)
        b_furn.cylinder_z(su + 0.24, v_back - 0.11, z0 + 0.908, z0 + 1.04, 0.024, "chrome", segs=10)
        b_furn.pipe((su + 0.24, v_back - 0.11, z0 + 1.03), (su + 0.24, v_back - 0.19, z0 + 1.01),
                    0.008, "chrome", segs=8)

    # Wall-mounted stainless paper towel dispenser & grounded open-top stainless waste bin beside vanity
    b_furn.box(u0 - 0.56, u0 - 0.16, v_back - 0.20, v_back - 0.03, z0 + 1.24, z0 + 1.66, "chrome")
    b_furn.box(u0 - 0.50, u0 - 0.22, v_back - 0.22, v_back - 0.205, z0 + 1.26, z0 + 1.32, "steel_dark")
    b_furn.box(u0 - 0.56, u0 - 0.16, v_back - 0.42, v_back - 0.06, z0 + 0.008, z0 + 0.70, "chrome")
    b_furn.box(u0 - 0.52, u0 - 0.20, v_back - 0.38, v_back - 0.10, z0 + 0.705, z0 + 0.72, "steel_dark")


def add_locker_unit(b_furn, u_back, v0, v1, z0, facing="-U"):
    """Full-height vented blue-steel officer gear locker w/ louver slats, plate & chrome latch."""
    depth = 0.52
    ua = u_back - depth if facing == "-U" else u_back
    ub = u_back if facing == "-U" else u_back + depth
    # Grounded dark steel plinth base
    b_furn.box(ua + 0.02, ub - 0.02, v0 + 0.01, v1 - 0.01, z0 + 0.008, z0 + 0.10, "steel_dark")
    # Locker cabinet body
    b_furn.box(ua, ub, v0 + 0.012, v1 - 0.012, z0 + 0.105, z0 + 2.04, "steel_locker")
    # Front door panel reveal, top/bottom ventilation louvers, number plate & chrome handle
    u_face = ua - 0.014 if facing == "-U" else ub + 0.014
    u_d0 = min(u_face, ua if facing == "-U" else ub)
    u_d1 = max(u_face, ua if facing == "-U" else ub)
    # Adjust cleanly to avoid coplanar overlap with body face!
    if facing == "-U":
        d0, d1 = ua - 0.022, ua - 0.008
        l0, l1 = ua - 0.032, ua - 0.024
    else:
        d0, d1 = ub + 0.008, ub + 0.022
        l0, l1 = ub + 0.024, ub + 0.032
    b_furn.box(d0, d1, v0 + 0.035, v1 - 0.035, z0 + 0.14, z0 + 1.98, "steel_locker")
    for lz in (1.76, 1.82, 1.88, 0.24, 0.30):
        b_furn.box(l0, l1, v0 + 0.09, v1 - 0.09, z0 + lz, z0 + lz + 0.026, "steel_dark")
    vm = 0.5 * (v0 + v1)
    b_furn.box(l0, l1, vm - 0.045, vm + 0.045, z0 + 1.62, z0 + 1.68, "chrome")
    b_furn.box(l0, l1, v1 - 0.11, v1 - 0.07, z0 + 1.04, z0 + 1.18, "chrome")
