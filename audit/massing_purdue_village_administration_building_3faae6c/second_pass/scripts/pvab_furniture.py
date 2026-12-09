"""Museum-grade office, restroom, warehouse, shop & fleet furniture/equipment for R189 PVAB."""
import math


def _rot(cu, cv, du, dv, yaw_deg):
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    return cu + du * c - dv * s, cv + du * s + dv * c


def add_curved_chair(b, cu, cv, z0, yaw_deg=0.0, fab="FabNavy"):
    """Smooth 8-segment continuous curved ergonomic swivel chair on 5-star caster base."""
    z0 = z0 + 0.008
    # 5-star chrome/black caster base + pneumatic stem
    b.cyl_z(cu, cv, z0 + 0.08, z0 + 0.44, 0.026, "Chrome", segs=10)
    for k in range(5):
        a = math.radians(yaw_deg + k * 72.0)
        eu, ev = cu + 0.28 * math.cos(a), cv + 0.28 * math.sin(a)
        b.cyl_axis((cu, cv, z0 + 0.09), (eu, ev, z0 + 0.06), 0.016, "SteelDark", segs=8)
        b.cyl_z(eu, ev, z0 + 0.002, z0 + 0.055, 0.024, "TireRubber", segs=8)
    # Contoured seat pan + cushion
    b.rot_box(cu, cv, z0 + 0.44, z0 + 0.468, 0.48, 0.46, yaw_deg, "SteelDark")
    b.rot_box(cu, cv, z0 + 0.474, z0 + 0.52, 0.46, 0.44, yaw_deg, fab)
    # Spine bracket
    bu, bv = _rot(cu, cv, 0.0, -0.23, yaw_deg)
    b.rot_box(bu, bv, z0 + 0.45, z0 + 0.72, 0.06, 0.03, yaw_deg, "SteelDark")
    # Smooth 8-segment curved ergonomic backrest shell
    segs = 8
    rad = 0.34
    ang_span = math.radians(78.0)
    z_b0, z_b1 = z0 + 0.56, z0 + 0.94
    t_shell = 0.032
    pts_in, pts_out = [], []
    for i in range(segs + 1):
        th = -0.5 * ang_span + ang_span * i / segs
        du = rad * math.sin(th)
        dv_in = -0.21 + rad * (1.0 - math.cos(th)) * 0.45
        dv_out = dv_in - t_shell
        pts_in.append(_rot(cu, cv, du, dv_in, yaw_deg))
        pts_out.append(_rot(cu, cv, du, dv_out, yaw_deg))
    for i in range(segs):
        p0, p1 = pts_in[i], pts_in[i + 1]
        q0, q1 = pts_out[i], pts_out[i + 1]
        b.quad((*p0, z_b0), (*p1, z_b0), (*p1, z_b1), (*p0, z_b1), fab)
        b.quad((*q1, z_b0), (*q0, z_b0), (*q0, z_b1), (*q1, z_b1), fab)
        b.quad((*q0, z_b1), (*q1, z_b1), (*p1, z_b1), (*p0, z_b1), fab)
        b.quad((*p0, z_b0), (*p1, z_b0), (*q1, z_b0), (*q0, z_b0), fab)
    b.quad((*pts_out[0], z_b0), (*pts_in[0], z_b0), (*pts_in[0], z_b1), (*pts_out[0], z_b1), fab)
    b.quad((*pts_in[-1], z_b0), (*pts_out[-1], z_b0), (*pts_out[-1], z_b1), (*pts_in[-1], z_b1), fab)


def add_plush_sofa(b, cu, cv, z0, yaw_deg=0.0, length=2.0, fab="FabNavy"):
    """Plush 3-cushion lounge sofa with tapered oak legs, rolled arms & angled back cushions."""
    z0 = z0 + 0.008
    hl = 0.5 * length
    for su in (-hl + 0.12, hl - 0.12):
        for sv in (-0.34, 0.34):
            lu, lv = _rot(cu, cv, su, sv, yaw_deg)
            b.cyl_z(lu, lv, z0, z0 + 0.136, 0.025, "WoodWalnut", segs=8)
    b.rot_box(cu, cv, z0 + 0.142, z0 + 0.296, length, 0.84, yaw_deg, fab)
    # 3 distinct seat cushions
    cw = (length - 0.38) / 3.0
    for k in range(3):
        su = -hl + 0.19 + (k + 0.5) * cw
        pu, pv = _rot(cu, cv, su, 0.05, yaw_deg)
        b.rot_box(pu, pv, z0 + 0.304, z0 + 0.446, cw - 0.025, 0.66, yaw_deg, fab)
        bu, bv = _rot(cu, cv, su, -0.30, yaw_deg)
        b.rot_box(bu, bv, z0 + 0.454, z0 + 0.84, cw - 0.025, 0.20, yaw_deg, fab)
    # Arms
    for su in (-hl + 0.08, hl - 0.08):
        au, av = _rot(cu, cv, su, 0.0, yaw_deg)
        b.rot_box(au, av, z0 + 0.304, z0 + 0.64, 0.15, 0.84, yaw_deg, fab)


def add_open_laptop(b, cu, cv, z0, yaw_deg=0.0):
    z0 = z0 + 0.008
    b.rot_box(cu, cv, z0, z0 + 0.015, 0.34, 0.24, yaw_deg, "Stainless")
    bu, bv = _rot(cu, cv, 0.0, -0.11, yaw_deg)
    b.rot_box(bu, bv, z0 + 0.022, z0 + 0.23, 0.34, 0.016, yaw_deg, "SteelDark")
    su, sv = _rot(cu, cv, 0.0, -0.095, yaw_deg)
    p0 = _rot(su, sv, -0.15, 0.0, yaw_deg)
    p1 = _rot(su, sv, 0.15, 0.0, yaw_deg)
    b.sign_quad((*p0, z0 + 0.032), (*p1, z0 + 0.032), (*p1, z0 + 0.21), (*p0, z0 + 0.21), "TexPCScreen")


def add_articulated_desk(b, cu, cv, z0, yaw_deg=0.0, lu=1.65, lv=0.78, with_pc=True):
    """Articulated walnut office desk with recessed toe-kick, drawer pedestals, pulls & lit PC monitor."""
    z0 = z0 + 0.008
    # Desktop
    b.rot_box(cu, cv, z0 + 0.72, z0 + 0.76, lu, lv, yaw_deg, "WoodWalnut")
    # Modesty panel
    mu, mv = _rot(cu, cv, -0.22, 0.30, yaw_deg)
    b.rot_box(mu, mv, z0 + 0.16, z0 + 0.712, lu - 0.66, 0.03, yaw_deg, "WoodWalnut")
    # Right drawer pedestal (with dark toe-kick + 3 drawers + chrome pulls)
    pu, pv = _rot(cu, cv, 0.5 * lu - 0.24, -0.02, yaw_deg)
    b.rot_box(pu, pv, z0, z0 + 0.056, 0.42, lv - 0.10, yaw_deg, "SteelDark")
    b.rot_box(pu, pv, z0 + 0.064, z0 + 0.712, 0.44, lv - 0.06, yaw_deg, "WoodWalnut")
    for dk, dz in enumerate((0.18, 0.39, 0.58)):
        hu, hv = _rot(pu, pv, 0.0, -(lv * 0.5 - 0.005), yaw_deg)
        b.rot_box(hu, hv, z0 + dz, z0 + dz + 0.022, 0.14, 0.018, yaw_deg, "Chrome")
    # Left leg frame
    lu0, lv0 = _rot(cu, cv, -(0.5 * lu - 0.06), 0.0, yaw_deg)
    b.rot_box(lu0, lv0, z0, z0 + 0.712, 0.06, lv - 0.08, yaw_deg, "SteelDark")
    if with_pc:
        # Monitor stand + widescreen glowing monitor facing -v (toward chair!)
        su, sv = _rot(cu, cv, -0.10, 0.18, yaw_deg)
        b.rot_box(su, sv, z0 + 0.768, z0 + 0.786, 0.22, 0.18, yaw_deg, "SteelDark")
        b.rot_box(su, sv, z0 + 0.792, z0 + 0.874, 0.04, 0.04, yaw_deg, "SteelDark")
        b.rot_box(su, sv, z0 + 0.88, z0 + 1.24, 0.60, 0.032, yaw_deg, "SteelDark")
        p0 = _rot(su, sv, 0.28, -0.024, yaw_deg)
        p1 = _rot(su, sv, -0.28, -0.024, yaw_deg)
        b.sign_quad((*p0, z0 + 0.90), (*p1, z0 + 0.90), (*p1, z0 + 1.22), (*p0, z0 + 1.22), "TexPCScreen")
        ku, kv = _rot(cu, cv, -0.10, -0.12, yaw_deg)
        b.rot_box(ku, kv, z0 + 0.768, z0 + 0.786, 0.42, 0.14, yaw_deg, "SteelDark")


def add_toilet(b, cu, cv, z0, yaw_deg=0.0):
    """Sculpted porcelain flushometer toilet (oval bowl, seat ring, pedestal, chrome flush valve)."""
    z0 = z0 + 0.008
    b.cyl_z(cu, cv, z0, z0 + 0.252, 0.13, "Ceramic", segs=12)
    bu, bv = _rot(cu, cv, 0.0, 0.08, yaw_deg)
    b.cyl_z(bu, bv, z0 + 0.26, z0 + 0.414, 0.19, "Ceramic", segs=14)
    b.cyl_z(bu, bv, z0 + 0.422, z0 + 0.448, 0.185, "Quartz", segs=14)
    # Rear wall-pipe & chrome flushometer valve
    tu, tv = _rot(cu, cv, 0.0, -0.22, yaw_deg)
    b.cyl_z(tu, tv, z0 + 0.38, z0 + 0.712, 0.024, "Chrome", segs=10)
    b.rot_box(tu, tv, z0 + 0.72, z0 + 0.84, 0.10, 0.10, yaw_deg, "Chrome")
    hu, hv = _rot(tu, tv, 0.10, 0.0, yaw_deg)
    b.cyl_axis((tu, tv, z0 + 0.78), (hu, hv, z0 + 0.78), 0.012, "Chrome", segs=8)


def add_restroom_vanity(b, u0, u1, v0, v1, z0, n_sinks=2, face_dir="-v"):
    """Articulated maple & quartz restroom vanity with recessed bowls, faucets, mirror & towel/waste chute."""
    z0 = z0 + 0.008
    # Dark toe-kick + maple cabinet body + framed doors/pulls + quartz top
    b.box(u0 + 0.04, u1 - 0.04, v0 + 0.06 if face_dir == "-v" else v0, v1 if face_dir == "-v" else v1 - 0.06, z0, z0 + 0.094, "SteelDark")
    b.box(u0, u1, v0, v1, z0 + 0.102, z0 + 0.814, "WoodMaple")
    b.box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z0 + 0.822, z0 + 0.87, "Quartz")
    # Backsplash + framed mirror along back wall
    if face_dir == "-v":
        b.box(u0, u1, v1 - 0.03, v1, z0 + 0.878, z0 + 1.00, "Quartz")
        b.box(u0 + 0.08, u1 - 0.08, v1 - 0.03, v1, z0 + 1.06, z0 + 2.02, "Stainless")
        b.quad((u1 - 0.12, v1 - 0.042, z0 + 1.10), (u0 + 0.12, v1 - 0.042, z0 + 1.10),
               (u0 + 0.12, v1 - 0.042, z0 + 1.98), (u1 - 0.12, v1 - 0.042, z0 + 1.98), "Mirror")
    else:
        b.box(u0, u1, v0, v0 + 0.03, z0 + 0.878, z0 + 1.00, "Quartz")
        b.box(u0 + 0.08, u1 - 0.08, v0, v0 + 0.03, z0 + 1.06, z0 + 2.02, "Stainless")
        b.quad((u0 + 0.12, v0 + 0.042, z0 + 1.10), (u1 - 0.12, v0 + 0.042, z0 + 1.10),
               (u1 - 0.12, v0 + 0.042, z0 + 1.98), (u0 + 0.12, v0 + 0.042, z0 + 1.98), "Mirror")
    span = u1 - u0
    for k in range(n_sinks * 2):
        du0 = u0 + 0.04 + k * ((span - 0.08) / (n_sinks * 2))
        du1 = du0 + (span - 0.08) / (n_sinks * 2) - 0.03
        vy = v0 - 0.024 if face_dir == "-v" else v1 + 0.008
        b.box(du0, du1, vy, vy + 0.016, z0 + 0.14, z0 + 0.78, "WoodOak")
        hu = du1 - 0.06 if (k % 2 == 0) else du0 + 0.06
        hy = v0 - 0.046 if face_dir == "-v" else v1 + 0.030
        b.box(hu - 0.01, hu + 0.01, hy, hy + 0.016, z0 + 0.56, z0 + 0.70, "Chrome")
    vm = 0.5 * (v0 + v1)
    for k in range(n_sinks):
        su = u0 + (k + 0.5) * (span / n_sinks)
        # Oval porcelain sink rim + recessed bowl + chrome gooseneck faucet + wall soap dispenser
        b.cyl_z(su, vm, z0 + 0.878, z0 + 0.896, 0.21, "Ceramic", segs=14)
        b.cyl_z(su, vm, z0 + 0.902, z0 + 0.908, 0.16, "SteelDark", segs=14)
        fv = v1 - 0.10 if face_dir == "-v" else v0 + 0.10
        b.cyl_z(su, fv, z0 + 0.888, z0 + 1.05, 0.016, "Chrome", segs=10)
        b.cyl_axis((su, fv, z0 + 1.05), (su, vm + (0.04 if face_dir == "-v" else -0.04), z0 + 1.01), 0.014, "Chrome", segs=8)
        b.box(su + 0.24, su + 0.34, v1 - 0.14 if face_dir == "-v" else v0 + 0.052, v1 - 0.052 if face_dir == "-v" else v0 + 0.14, z0 + 1.02, z0 + 1.22, "Stainless")


def add_pallet_rack_bay(b, u0, v0, z0, lu=2.80, lv=1.05, h=3.80, stock_kind=0):
    """Heavy industrial teal/orange warehouse pallet rack bay stocked with Purdue dorm furniture & appliances."""
    z0 = z0 + 0.008
    u1, v1 = u0 + lu, v0 + lv
    # 4 Teal uprights + diagonal braces
    for uu in (u0, u1 - 0.09):
        for vv in (v0, v1 - 0.09):
            b.box(uu, uu + 0.09, vv, vv + 0.09, z0, z0 + h, "RackTeal")
        for zb in (0.6, 1.8, 3.0):
            b.cyl_axis((uu + 0.045, v0 + 0.10, z0 + zb), (uu + 0.045, v1 - 0.10, z0 + zb + 0.6), 0.018, "RackTeal", segs=6)
    # 3 Levels of bright Orange crossbeams + wooden pallets + realistic Purdue housing stock
    for lvl, zl in enumerate((z0 + 0.01, z0 + 1.35, z0 + 2.65)):
        if lvl > 0:
            b.box(u0 + 0.098, u1 - 0.098, v0 + 0.01, v0 + 0.07, zl - 0.11, zl - 0.008, "RackOrange")
            b.box(u0 + 0.098, u1 - 0.098, v1 - 0.07, v1 - 0.01, zl - 0.11, zl - 0.008, "RackOrange")
        # 2 wooden pallets per level (strictly inside uprights!)
        for pk in range(2):
            pu0 = u0 + 0.16 + pk * (0.5 * (lu - 0.32))
            pu1 = pu0 + 0.5 * (lu - 0.32) - 0.12
            b.box(pu0, pu1, v0 + 0.10, v1 - 0.10, zl, zl + 0.114, "WoodPallet")
            z_item = zl + 0.122
            kind = (stock_kind + lvl + pk) % 4
            if kind == 0:  # Stacked plastic-wrapped Twin XL mattresses
                for mk in range(3):
                    b.box(pu0 + 0.04, pu1 - 0.04, v0 + 0.12, v1 - 0.12, z_item + mk * 0.24, z_item + mk * 0.24 + 0.21, "MattressWrap")
            elif kind == 1:  # Boxed dorm mini-fridges / microwaves
                b.box(pu0 + 0.05, 0.5 * (pu0 + pu1) - 0.03, v0 + 0.12, v1 - 0.12, z_item, z_item + 0.85, "Cardboard")
                b.box(0.5 * (pu0 + pu1) + 0.03, pu1 - 0.05, v0 + 0.12, v1 - 0.12, z_item, z_item + 0.72, "Cardboard")
            elif kind == 2:  # Stainless apartment refrigerators / ranges staged for turnover
                b.box(pu0 + 0.06, 0.5 * (pu0 + pu1) - 0.04, v0 + 0.12, v1 - 0.12, z_item, z_item + 0.92, "Stainless")
                b.box(0.5 * (pu0 + pu1) + 0.04, pu1 - 0.06, v0 + 0.12, v1 - 0.12, z_item, z_item + 0.86, "TrimWhite")
            else:  # Stacked Purdue oak dorm dressers/desks
                b.box(pu0 + 0.06, pu1 - 0.06, v0 + 0.12, v1 - 0.12, z_item, z_item + 0.78, "WoodOak")


def add_forklift(b, cu, cv, z0, yaw_deg=0.0):
    """Detailed yellow sit-down electric warehouse forklift with ROPS cage, vertical mast & loaded forks."""
    z0 = z0 + 0.008
    # 4 heavy rubber tires (front larger, rear steer)
    for du, dv, r in ((0.72, -0.52, 0.28), (0.72, 0.52, 0.28), (-0.78, -0.46, 0.22), (-0.78, 0.46, 0.22)):
        wu, wv = _rot(cu, cv, du, dv, yaw_deg)
        w0 = _rot(wu, wv, 0.0, -0.09, yaw_deg)
        w1 = _rot(wu, wv, 0.0, 0.09, yaw_deg)
        b.cyl_axis((*w0, z0 + r), (*w1, z0 + r), r, "TireRubber", segs=14)
        w0h = _rot(wu, wv, 0.0, -0.10, yaw_deg)
        w1h = _rot(wu, wv, 0.0, 0.10, yaw_deg)
        b.cyl_axis((*w0h, z0 + r), (*w1h, z0 + r), r * 0.46, "SteelGalv", segs=10)
    # Counterweight chassis & hood
    b.rot_box(cu, cv, z0 + 0.22, z0 + 0.854, 1.50, 0.84, yaw_deg, "ForkYellow")
    ru, rv = _rot(cu, cv, -0.96, 0.0, yaw_deg)
    b.rot_box(ru, rv, z0 + 0.26, z0 + 1.04, 0.40, 0.84, yaw_deg, "SteelDark")
    # Operator seat & steering column
    su, sv = _rot(cu, cv, -0.18, 0.0, yaw_deg)
    b.rot_box(su, sv, z0 + 0.862, z0 + 0.996, 0.44, 0.44, yaw_deg, "FabCharcoal")
    sb_u, sb_v = _rot(cu, cv, -0.36, 0.0, yaw_deg)
    b.rot_box(sb_u, sb_v, z0 + 1.004, z0 + 1.44, 0.12, 0.42, yaw_deg, "FabCharcoal")
    # ROPS Overhead Safety Cage (4 posts + roof bars)
    for du, dv in ((0.46, -0.38), (0.46, 0.38), (-0.64, -0.38), (-0.64, 0.38)):
        pu, pv = _rot(cu, cv, du, dv, yaw_deg)
        b.cyl_z(pu, pv, z0 + 0.862, z0 + 2.094, 0.032, "SteelDark", segs=8)
    cu_r, cv_r = _rot(cu, cv, -0.09, 0.0, yaw_deg)
    b.rot_box(cu_r, cv_r, z0 + 2.102, z0 + 2.16, 1.18, 0.86, yaw_deg, "SteelDark")
    # Vertical twin steel mast + backrest + steel forks + loaded pallet
    for dv in (-0.34, 0.34):
        mu, mv = _rot(cu, cv, 0.96, dv, yaw_deg)
        b.rot_box(mu, mv, z0 + 0.18, z0 + 2.65, 0.12, 0.10, yaw_deg, "SteelDark")
        fu, fv = _rot(cu, cv, 1.62, dv * 0.72, yaw_deg)
        b.rot_box(fu, fv, z0 + 0.16, z0 + 0.204, 1.12, 0.11, yaw_deg, "SteelGalv")
    bu, bv = _rot(cu, cv, 1.05, 0.0, yaw_deg)
    b.rot_box(bu, bv, z0 + 0.212, z0 + 1.15, 0.05, 0.92, yaw_deg, "SteelDark")
    # Pallet + appliance boxes on the forks
    plu, plv = _rot(cu, cv, 1.66, 0.0, yaw_deg)
    b.rot_box(plu, plv, z0 + 0.212, z0 + 0.334, 1.04, 1.00, yaw_deg, "WoodPallet")
    b.rot_box(plu, plv, z0 + 0.342, z0 + 1.12, 0.92, 0.86, yaw_deg, "Cardboard")


def add_service_van(b, cu, cv, z0, yaw_deg=0.0):
    """Sculpted Purdue Housing white maintenance cargo van with painted cab pillars, recessed glass, grille & non-mirrored decals."""
    z0 = z0 + 0.008
    # 4 heavy tires w/ stainless wheel hubs
    for du, dv in ((1.65, -0.94), (1.65, 0.94), (-1.55, -0.94), (-1.55, 0.94)):
        wu, wv = _rot(cu, cv, du, dv, yaw_deg)
        w0, w1 = _rot(wu, wv, 0.0, -0.12, yaw_deg), _rot(wu, wv, 0.0, 0.12, yaw_deg)
        b.cyl_axis((*w0, z0 + 0.36), (*w1, z0 + 0.36), 0.36, "TireRubber", segs=16)
        w0h, w1h = _rot(wu, wv, 0.0, -0.132, yaw_deg), _rot(wu, wv, 0.0, 0.132, yaw_deg)
        b.cyl_axis((*w0h, z0 + 0.36), (*w1h, z0 + 0.36), 0.20, "Stainless", segs=12)
    # Main rear cargo van body + lower cab doors + front hood
    cu_b, cv_b = _rot(cu, cv, -0.58, 0.0, yaw_deg)
    b.rot_box(cu_b, cv_b, z0 + 0.38, z0 + 2.28, 3.80, 1.98, yaw_deg, "VanWhite")
    cu_c1, cv_c1 = _rot(cu, cv, 1.66, 0.0, yaw_deg)
    b.rot_box(cu_c1, cv_c1, z0 + 0.38, z0 + 1.24, 0.64, 1.96, yaw_deg, "VanWhite")
    cu_h, cv_h = _rot(cu, cv, 2.30, 0.0, yaw_deg)
    b.rot_box(cu_h, cv_h, z0 + 0.38, z0 + 1.18, 0.60, 1.92, yaw_deg, "VanWhite")
    # Painted white cab roof + A-pillars + recessed dark tinted cab greenhouse & windshield
    cu_cr, cv_cr = _rot(cu, cv, 1.64, 0.0, yaw_deg)
    b.rot_box(cu_cr, cv_cr, z0 + 2.08, z0 + 2.22, 0.66, 1.88, yaw_deg, "VanWhite")
    b.rot_box(cu_cr, cv_cr, z0 + 1.26, z0 + 2.06, 0.54, 1.74, yaw_deg, "BronzeFrame")
    for dv in (-0.91, 0.91):
        au, av = _rot(cu, cv, 1.95, dv, yaw_deg)
        b.rot_box(au, av, z0 + 1.244, z0 + 2.076, 0.07, 0.07, yaw_deg, "VanWhite")
        # Side rearview mirrors
        mu, mv = _rot(cu, cv, 1.88, dv * 1.15, yaw_deg)
        b.rot_box(mu, mv, z0 + 1.32, z0 + 1.54, 0.08, 0.14, yaw_deg, "SteelDark")
    # Bumpers, slatted chrome front grille & headlights + amber turn signals
    for du in (2.66, -2.56):
        bu, bv = _rot(cu, cv, du, 0.0, yaw_deg)
        b.rot_box(bu, bv, z0 + 0.30, z0 + 0.54, 0.11, 2.02, yaw_deg, "SteelDark")
    gu, gv = _rot(cu, cv, 2.63, 0.0, yaw_deg)
    b.rot_box(gu, gv, z0 + 0.62, z0 + 1.04, 0.04, 1.14, yaw_deg, "SteelDark")
    for gz in (0.70, 0.82, 0.94):
        gsu, gsv = _rot(cu, cv, 2.66, 0.0, yaw_deg)
        b.rot_box(gsu, gsv, z0 + gz, z0 + gz + 0.03, 0.02, 1.06, yaw_deg, "Chrome")
    for dv in (-0.74, 0.74):
        lu, lv = _rot(cu, cv, 2.63, dv, yaw_deg)
        b.rot_box(lu, lv, z0 + 0.78, z0 + 1.00, 0.05, 0.28, yaw_deg, "TrofferEmit")
        tu, tv = _rot(cu, cv, 2.63, dv, yaw_deg)
        b.rot_box(tu, tv, z0 + 0.64, z0 + 0.74, 0.05, 0.24, yaw_deg, "RackOrange")
    # Non-mirrored Purdue Maintenance Side Decals on BOTH sides of van!
    for side in (-1.0, 1.0):
        p0 = _rot(cu, cv, -0.58 + 0.90 * side, side * 1.012, yaw_deg)
        p1 = _rot(cu, cv, -0.58 - 0.90 * side, side * 1.012, yaw_deg)
        b.sign_quad((*p0, z0 + 1.05), (*p1, z0 + 1.05), (*p1, z0 + 1.65), (*p0, z0 + 1.65), "TexVanDecal")


def add_riding_mower(b, cu, cv, z0, yaw_deg=0.0):
    """Commercial Purdue Grounds zero-turn riding turf mower with contoured seat, dual lap bars, deck chute & ROPS."""
    z0 = z0 + 0.008
    for du, dv, r in ((0.64, -0.44, 0.16), (0.64, 0.44, 0.16), (-0.52, -0.52, 0.26), (-0.52, 0.52, 0.26)):
        wu, wv = _rot(cu, cv, du, dv, yaw_deg)
        w0, w1 = _rot(wu, wv, 0.0, -0.10, yaw_deg), _rot(wu, wv, 0.0, 0.10, yaw_deg)
        b.cyl_axis((*w0, z0 + r), (*w1, z0 + r), r, "TireRubber", segs=16)
        w0h, w1h = _rot(wu, wv, 0.0, -0.11, yaw_deg), _rot(wu, wv, 0.0, 0.11, yaw_deg)
        b.cyl_axis((*w0h, z0 + r), (*w1h, z0 + r), r * 0.48, "ForkYellow", segs=10)
    # Mowing deck + side discharge chute + footplate
    b.rot_box(cu, cv, z0 + 0.14, z0 + 0.30, 0.96, 1.38, yaw_deg, "MowerGreen")
    chu, chv = _rot(cu, cv, 0.0, -0.78, yaw_deg)
    b.rot_box(chu, chv, z0 + 0.16, z0 + 0.28, 0.46, 0.16, yaw_deg, "SteelDark")
    # Chassis & rear engine cowling w/ black radiator louver grill
    cu_m, cv_m = _rot(cu, cv, -0.18, 0.0, yaw_deg)
    b.rot_box(cu_m, cv_m, z0 + 0.31, z0 + 0.68, 1.18, 0.76, yaw_deg, "MowerGreen")
    cu_e, cv_e = _rot(cu, cv, -0.64, 0.0, yaw_deg)
    b.rot_box(cu_e, cv_e, z0 + 0.688, z0 + 0.92, 0.34, 0.66, yaw_deg, "SteelDark")
    # Sculpted operator seat cushion + angled backrest + armrests + dual zero-turn steering levers!
    su, sv = _rot(cu, cv, -0.10, 0.0, yaw_deg)
    b.rot_box(su, sv, z0 + 0.688, z0 + 0.79, 0.44, 0.46, yaw_deg, "FabCharcoal")
    sb_u, sb_v = _rot(cu, cv, -0.28, 0.0, yaw_deg)
    b.rot_box(sb_u, sb_v, z0 + 0.798, z0 + 1.18, 0.10, 0.44, yaw_deg, "FabCharcoal")
    for dv in (-0.25, 0.25):
        au, av = _rot(cu, cv, -0.06, dv, yaw_deg)
        b.rot_box(au, av, z0 + 0.88, z0 + 0.94, 0.32, 0.05, yaw_deg, "SteelDark")
        # Zero-turn steering control lap bars
        p_a = _rot(cu, cv, 0.18, dv * 1.35, yaw_deg)
        p_b = _rot(cu, cv, 0.24, dv * 0.55, yaw_deg)
        b.cyl_axis((*p_a, z0 + 0.68), (*p_b, z0 + 1.04), 0.016, "SteelDark", segs=8)
    # ROPS Rollbar
    for dv in (-0.36, 0.36):
        pu, pv = _rot(cu, cv, -0.62, dv, yaw_deg)
        b.cyl_z(pu, pv, z0 + 0.928, z0 + 1.72, 0.024, "SteelDark", segs=8)
    pa = _rot(cu, cv, -0.62, -0.36, yaw_deg)
    pb = _rot(cu, cv, -0.62, 0.36, yaw_deg)
    b.cyl_axis((*pa, z0 + 1.72), (*pb, z0 + 1.72), 0.024, "SteelDark", segs=8)


def add_organic_shrub(b, cu, cv, z0, rad=0.58, h=0.68, seed=0, with_flowers=False):
    """Organic multi-frond layered botanical boxwood/spirea shrub (zero faceted icospheres!)."""
    n_stems = 14
    for i in range(n_stems):
        a = (i * 2.39996 + seed * 1.17)
        frac = 0.25 + 0.72 * ((i + 0.5) / n_stems)
        du, dv = rad * frac * math.cos(a), rad * frac * math.sin(a)
        zh = h * (0.45 + 0.55 * (1.0 - frac * 0.65))
        b.cyl_axis((cu, cv, z0), (cu + du * 0.7, cv + dv * 0.7, z0 + zh * 0.75), 0.015, "PineBark", segs=5)
        # Angled leaf frond blade cluster (cross-layered quads for lush light-catching foliage!)
        mat = "FoliageMid" if (i % 2 == 0) else "FoliageDark"
        lw = 0.14 + 0.06 * (1.0 - frac)
        ll = 0.26 + 0.10 * (1.0 - frac)
        nx, ny = -math.sin(a) * lw, math.cos(a) * lw
        dx, dy = math.cos(a) * ll, math.sin(a) * ll
        p0 = (cu + du * 0.5 - nx, cv + dv * 0.5 - ny, z0 + zh * 0.58)
        p1 = (cu + du * 0.5 + nx, cv + dv * 0.5 + ny, z0 + zh * 0.58)
        p2 = (cu + du * 0.5 + dx + nx * 0.4, cv + dv * 0.5 + dy + ny * 0.4, z0 + zh)
        p3 = (cu + du * 0.5 + dx - nx * 0.4, cv + dv * 0.5 + dy - ny * 0.4, z0 + zh)
        b.quad(p0, p1, p2, p3, mat)
        if with_flowers and i % 3 == 0:
            fm = "FlowerPink" if (seed % 2 == 0) else "FlowerCream"
            b.rot_box(cu + du * 0.75, cv + dv * 0.75, z0 + zh * 0.86, z0 + zh * 1.02, 0.11, 0.11, math.degrees(a), fm)


def add_potted_ficus(b, cu, cv, z0, h=1.55):
    """Indoor planter with organic multi-branch ficus canopy."""
    b.cyl_z(cu, cv, z0, z0 + 0.36, 0.20, "Ceramic", segs=12)
    b.cyl_z(cu, cv, z0 + 0.34, z0 + 0.37, 0.18, "Mulch", segs=10)
    b.cyl_z(cu, cv, z0 + 0.36, z0 + h * 0.62, 0.03, "PineBark", segs=8)
    add_organic_shrub(b, cu, cv, z0 + h * 0.52, rad=0.44, h=h * 0.52, seed=7, with_flowers=False)
