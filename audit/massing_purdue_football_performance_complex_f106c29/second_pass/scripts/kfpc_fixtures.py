"""
Reusable museum-grade athletic, clinical, executive, and architectural interior fixtures
for Rank 179: Kozuch Football Performance Complex (KFPC). Strictly 0-SAT!
"""
import math


def add_ajar_door(mg, obj, axis, coord, pos, zf, side=1, open_leaf=False,
                  door_mat="wood_walnut", vision=True, plaque_mat="tex_suite", hw=0.50):
    """Cased interior door w/ optional propped-open 3D leaf, vision lite, stainless kickplates, chrome lever & room plaque."""
    h_dr = 2.18
    if axis == "u":
        mg.box(obj, "steel_black", coord - 0.088, coord + 0.088, pos - hw - 0.065, pos - hw, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "steel_black", coord - 0.088, coord + 0.088, pos + hw, pos + hw + 0.065, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "steel_black", coord - 0.088, coord + 0.088, pos - hw + 0.004, pos + hw - 0.004, zf + h_dr + 0.004, zf + h_dr + 0.065)
    else:
        mg.box(obj, "steel_black", pos - hw - 0.065, pos - hw, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "steel_black", pos + hw, pos + hw + 0.065, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "steel_black", pos - hw + 0.004, pos + hw - 0.004, coord - 0.088, coord + 0.088, zf + h_dr + 0.004, zf + h_dr + 0.065)

    if open_leaf is False:
        if axis == "u":
            mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.024, zf + h_dr - 0.006)
            mg.box(obj, "stainless_saf", coord + 0.034, coord + 0.042, pos - hw + 0.04, pos + hw - 0.04, zf + 0.032, zf + 0.28)
            mg.box(obj, "stainless_saf", coord - 0.042, coord - 0.034, pos - hw + 0.04, pos + hw - 0.04, zf + 0.032, zf + 0.28)
            hx = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", hx, hx + 0.036, pos + 0.24, pos + 0.36, zf + 0.98, zf + 1.02)
        else:
            mg.box(obj, door_mat, pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.024, zf + h_dr - 0.006)
            mg.box(obj, "stainless_saf", pos - hw + 0.04, pos + hw - 0.04, coord + 0.034, coord + 0.042, zf + 0.032, zf + 0.28)
            mg.box(obj, "stainless_saf", pos - hw + 0.04, pos + hw - 0.04, coord - 0.042, coord - 0.034, zf + 0.032, zf + 0.28)
            hy = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", pos + 0.24, pos + 0.36, hy, hy + 0.036, zf + 0.98, zf + 1.02)
    elif open_leaf != "none":
        s_sgn = (1 if open_leaf > 0 else -1) if isinstance(open_leaf, (int, float)) and not isinstance(open_leaf, bool) else (-1 if side > 0 else 1)
        lw = min(1.02, 2.0 * hw - 0.04)
        if axis == "u":
            uc, vc, ang = coord + s_sgn * 0.105, pos - hw + 0.03, 90.0 - s_sgn * 74.0
        else:
            uc, vc, ang = pos - hw + 0.03, coord + s_sgn * 0.105, s_sgn * 74.0
        ar = math.radians(ang)
        ca, sa = math.cos(ar), math.sin(ar)
        a0, a1 = 0.028, max(0.45, lw - 0.04)
        if vision and (a1 - a0) > 0.62:
            vw0, vw1 = a0 + 0.5 * (a1 - a0) - 0.18, a0 + 0.5 * (a1 - a0) + 0.18
            mg.box_rot(obj, door_mat, uc, vc, zf + 0.024, zf + 1.24, ang, a0, a1, -0.022, 0.022)
            mg.box_rot(obj, door_mat, uc, vc, zf + 1.94, zf + h_dr - 0.008, ang, a0, a1, -0.022, 0.022)
            mg.box_rot(obj, door_mat, uc, vc, zf + 1.246, zf + 1.934, ang, a0, vw0, -0.022, 0.022)
            mg.box_rot(obj, door_mat, uc, vc, zf + 1.246, zf + 1.934, ang, vw1, a1, -0.022, 0.022)
            def lpt(du, dv, dz):
                return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)
            mg.quad_glass_outward(obj, "glass_clear", lpt(vw0 + 0.008, 0.0, 1.254), lpt(vw1 - 0.008, 0.0, 1.254),
                                  lpt(vw1 - 0.008, 0.0, 1.926), lpt(vw0 + 0.008, 0.0, 1.926))
        else:
            mg.box_rot(obj, door_mat, uc, vc, zf + 0.024, zf + h_dr - 0.008, ang, a0, a1, -0.022, 0.022)
        mg.box_rot(obj, "stainless_saf", uc, vc, zf + 0.032, zf + 0.28, ang, a0 + 0.03, a1 - 0.03, 0.032, 0.040)
        mg.box_rot(obj, "stainless_saf", uc, vc, zf + 0.032, zf + 0.28, ang, a0 + 0.03, a1 - 0.03, -0.040, -0.032)
        mg.box_rot(obj, "chrome", uc, vc, zf + 0.98, zf + 1.02, ang, a1 - 0.16, a1 - 0.05, 0.032, 0.072)
        mg.box_rot(obj, "chrome", uc, vc, zf + 0.98, zf + 1.02, ang, a1 - 0.16, a1 - 0.05, -0.072, -0.032)

    if plaque_mat:
        if axis == "u":
            px = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "steel_black", px, px + 0.016, pos + hw + 0.14, pos + hw + 0.44, zf + 1.44, zf + 1.64)
            qx = coord + (0.118 if side > 0 else -0.118)
            p_a, p_b = (pos + hw + 0.15, pos + hw + 0.43) if side > 0 else (pos + hw + 0.43, pos + hw + 0.15)
            mg.quad_uv(obj, plaque_mat, (qx, p_a, zf + 1.45), (qx, p_b, zf + 1.45), (qx, p_b, zf + 1.63), (qx, p_a, zf + 1.63))
        else:
            py = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "steel_black", pos + hw + 0.14, pos + hw + 0.44, py, py + 0.016, zf + 1.44, zf + 1.64)
            qy = coord + (0.118 if side > 0 else -0.118)
            p_a, p_b = (pos + hw + 0.43, pos + hw + 0.15) if side > 0 else (pos + hw + 0.15, pos + hw + 0.43)
            mg.quad_uv(obj, plaque_mat, (p_a, qy, zf + 1.45), (p_b, qy, zf + 1.45), (p_b, qy, zf + 1.63), (p_a, qy, zf + 1.63))


def add_partition(mg, obj, axis, coord, a0, a1, zf, zc, doors=None, wall_mat="wall_light", cove_sides=(1, -1)):
    """Seamless single-mesh drywall partition cut around cased doors (ZERO vertical/horizontal wall seams, 0 SAT!)."""
    doors = sorted(doors or [], key=lambda d: d[0])
    h_dr = 2.18
    openings = []
    segs = []
    cur = a0
    for d in doors:
        dp, side, open_leaf, door_mat, vision, plaque_mat = d[:6]
        hw = d[6] if len(d) > 6 else 0.50
        da, db = dp - hw - 0.076, dp + hw + 0.076
        openings.append((da, db, zf + h_dr + 0.076))
        if da > cur + 0.02:
            segs.append((cur, da))
        add_ajar_door(mg, obj, axis, coord, dp, zf, side, open_leaf, door_mat, vision, plaque_mat, hw=hw)
        cur = db
    if a1 > cur + 0.02:
        segs.append((cur, a1))
    mg.seamless_wall_with_doors(obj, wall_mat, axis, coord, a0, a1, zf + 0.032, zc - 0.012, openings, half_t=0.07)
    for sa, sb in segs:
        if axis == "u":
            for cs in cove_sides:
                c0, c1 = (coord + 0.080, coord + 0.094) if cs > 0 else (coord - 0.094, coord - 0.080)
                mg.box(obj, "base_cove", c0, c1, sa + 0.01, sb - 0.01, zf + 0.032, zf + 0.13)
        else:
            for cs in cove_sides:
                c0, c1 = (coord + 0.080, coord + 0.094) if cs > 0 else (coord - 0.094, coord - 0.080)
                mg.box(obj, "base_cove", sa + 0.01, sb - 0.01, c0, c1, zf + 0.032, zf + 0.13)


def add_football_helmet(mg, obj, uc, vc, zf, ang_deg=0.0, with_stand=False):
    """Authentic rounded spherical metallic gold Purdue football helmet w/ black tubular steel facemask & center stripe!"""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    zb = 0.0
    if with_stand:
        mg.box_rot(obj, "wood_walnut", uc, vc, zf + 0.012, zf + 0.048, ang_deg, -0.13, 0.13, -0.15, 0.15)
        mg.cyl(obj, "gold_purdue", uc, vc, zf + 0.058, zf + 0.088, 0.022, segs=10)
        zb = 0.088
    # Smooth rounded metallic Purdue Old Gold helmet shell (sphere centered cleanly above shelf/stand!)
    zc_h = zf + zb + 0.145
    mg.sphere(obj, "gold_purdue", uc, vc, zc_h, 0.135, rx=0.125, ry=0.148, rz=0.132, segs=16, rings=10, ang_deg=ang_deg)
    # Matte-black top center stripe & lower chin trim
    mg.sphere(obj, "steel_black", uc, vc, zc_h + 0.012, 0.132, rx=0.018, ry=0.142, rz=0.128, segs=10, rings=8, ang_deg=ang_deg)
    # Curved black steel tubular facemask protruding cleanly in front (+V direction)!
    for dz_bar, r_arc in [(-0.045, 0.165), (-0.005, 0.172), (0.032, 0.162)]:
        pts = []
        for k in range(5):
            th = math.radians(-58.0 + k * 29.0)
            pts.append(lpt(r_arc * 0.72 * math.sin(th), r_arc * math.cos(th), zb + 0.145 + dz_bar))
        for k in range(4):
            mg.pipe(obj, "steel_black", pts[k], pts[k + 1], 0.006, segs=6)
    for du_v in (-0.048, 0.048):
        mg.pipe(obj, "steel_black", lpt(du_v, 0.152, zb + 0.095), lpt(du_v, 0.158, zb + 0.178), 0.006, segs=6)


def add_open_laptop(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Realistic open angled laptop computer (aluminum base + glowing screen tilted 108 deg, 0 SAT!)."""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    # Thin aluminum base & keyboard deck
    mg.box_rot(obj, "steel_black", uc, vc, zf + 0.012, zf + 0.026, ang_deg, -0.17, 0.17, -0.11, 0.11)
    # Angled open display lid (hinged at dv = +0.11, tilting gently back to dv = +0.17, dz = +0.23)
    p00, p10 = lpt(-0.17, 0.112, 0.030), lpt(0.17, 0.112, 0.030)
    p11, p01 = lpt(0.17, 0.175, 0.235), lpt(-0.17, 0.175, 0.235)
    t = 0.010
    b00, b10 = lpt(-0.17, 0.112 + t, 0.030), lpt(0.17, 0.112 + t, 0.030)
    b11, b01 = lpt(0.17, 0.175 + t, 0.235), lpt(-0.17, 0.175 + t, 0.235)
    mg.quad_3d(obj, "steel_black", [p00, p10, b10, b00, p01, p11, b11, b01])
    # Glowing inner display bezel panel facing sitter (-V)
    s00, s10 = lpt(-0.152, 0.104, 0.048), lpt(0.152, 0.104, 0.048)
    s11, s01 = lpt(0.152, 0.162, 0.220), lpt(-0.152, 0.162, 0.220)
    mg.quad_uv(obj, "led_white", s00, s10, s11, s01)


def add_football_locker(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Custom Populous/Purdue ventilated dark-walnut & charcoal illuminated football player locker!"""
    # Width = 0.88 m (du = -0.44..+0.44), Depth = 0.72 m (dv = -0.36..+0.36), Height = 2.28 m
    mg.box_rot(obj, "wood_walnut", uc, vc, zf + 0.026, zf + 2.150, ang_deg, -0.43, 0.43, -0.35, -0.30)  # Back panel
    mg.box_rot(obj, "wood_walnut", uc, vc, zf + 0.026, zf + 2.150, ang_deg, -0.43, -0.38, -0.295, 0.34)  # Left gable
    mg.box_rot(obj, "wood_walnut", uc, vc, zf + 0.026, zf + 2.150, ang_deg, 0.38, 0.43, -0.295, 0.34)    # Right gable
    mg.box_rot(obj, "charcoal", uc, vc, zf + 2.160, zf + 2.26, ang_deg, -0.43, 0.43, -0.35, 0.36)        # Top header valance
    mg.box_rot(obj, "gold_purdue", uc, vc, zf + 2.18, zf + 2.24, ang_deg, -0.36, 0.36, 0.370, 0.384)     # Gold player nameplate bar
    mg.box_rot(obj, "led_gold", uc, vc, zf + 2.130, zf + 2.150, ang_deg, -0.34, 0.34, 0.10, 0.24)        # Warm LED locker glow
    # Upper helmet & shoulder-pad cubby shelf + TRUE SPHERICAL GOLD PURDUE FOOTBALL HELMET w/ black facemask!
    mg.box_rot(obj, "wood_walnut", uc, vc, zf + 1.66, zf + 1.71, ang_deg, -0.370, 0.370, -0.285, 0.28)
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)
    hx, hy = uc - 0.02 * sa, vc + 0.02 * ca
    add_football_helmet(mg, obj, hx, hy, zf + 1.72, ang_deg=ang_deg, with_stand=False)
    # Lower bench seat w/ padded black leather cushion + shoe cubby underneath!
    mg.box_rot(obj, "charcoal", uc, vc, zf + 0.032, zf + 0.436, ang_deg, -0.370, 0.370, -0.285, 0.34)
    mg.box_rot(obj, "leather_black", uc, vc, zf + 0.448, zf + 0.51, ang_deg, -0.37, 0.37, -0.24, 0.35)
    mg.box_rot(obj, "gold_purdue", uc, vc, zf + 0.45, zf + 0.49, ang_deg, -0.36, 0.36, 0.362, 0.376)
    # Chrome jersey hanging rod + hung black-and-gold Purdue Boilermaker jersey!
    p0 = (uc - 0.36 * ca, vc - 0.36 * sa, zf + 1.56)
    p1 = (uc + 0.36 * ca, vc + 0.36 * sa, zf + 1.56)
    mg.pipe(obj, "chrome", p0, p1, 0.014, segs=8)
    mg.box_rot(obj, "steel_black", uc, vc, zf + 0.90, zf + 1.48, ang_deg, -0.22, 0.22, -0.06, 0.04)
    mg.box_rot(obj, "gold_purdue", uc, vc, zf + 1.32, zf + 1.44, ang_deg, -0.23, 0.23, 0.052, 0.066)


def add_squat_rack(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Heavy Sorinex black-and-gold double-sided power squat rack w/ inlaid oak Olympic platform & loaded barbell!"""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    # Flush inlaid oak + black rubber Olympic lifting platform (2.50 m x 2.10 m, 0 stacked SAT!)
    mg.box_rot(obj, "floor_gym", uc, vc, zf + 0.032, zf + 0.072, ang_deg, -1.25, -0.59, -1.05, 1.05)
    mg.box_rot(obj, "floor_gym", uc, vc, zf + 0.032, zf + 0.072, ang_deg, 0.59, 1.25, -1.05, 1.05)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.032, zf + 0.072, ang_deg, -0.578, 0.578, -1.05, 1.05)
    # 4 heavy matte-black steel vertical power-rack uprights + gold pull-up crossbeam!
    for sx in (-0.64, 0.64):
        for sy in (-0.52, 0.52):
            mg.box_rot(obj, "steel_black", *lpt(sx, sy, 0.0)[:2], zf + 0.084, zf + 2.348, ang_deg, -0.042, 0.042, -0.042, 0.042)
        mg.box_rot(obj, "steel_black", *lpt(sx, 0.0, 0.0)[:2], zf + 0.82, zf + 0.88, ang_deg, -0.035, 0.035, -0.465, 0.465)  # Safety spotter arm
        mg.box_rot(obj, "steel_black", *lpt(sx, 0.0, 0.0)[:2], zf + 2.25, zf + 2.33, ang_deg, -0.04, 0.04, -0.465, 0.465)
    mg.box_rot(obj, "gold_purdue", uc, vc, zf + 2.360, zf + 2.52, ang_deg, -0.68, 0.68, -0.56, -0.48)  # Front gold branding crossbeam
    mg.pipe(obj, "chrome", lpt(-0.58, 0.52, 2.30), lpt(0.58, 0.52, 2.30), 0.018, segs=8)
    # Loaded chrome Olympic barbell + black & gold 45lb bumper plates!
    mg.pipe(obj, "chrome", lpt(-1.08, -0.42, 1.46), lpt(1.08, -0.42, 1.46), 0.016, segs=8)
    for sgn in (-1, 1):
        for pi, (du_p, pm) in enumerate([(0.76, "steel_black"), (0.84, "gold_purdue"), (0.92, "steel_black")]):
            mg.pipe(obj, pm, lpt(sgn * (du_p - 0.025), -0.42, 1.46), lpt(sgn * (du_p + 0.025), -0.42, 1.46), 0.22 - pi * 0.02, segs=14)
    # Weight storage pegs w/ stacked plates on rear uprights
    for sgn in (-1, 1):
        for pz in (0.45, 0.92):
            mg.pipe(obj, "steel_black", lpt(sgn * 0.70, 0.52, pz), lpt(sgn * 0.88, 0.52, pz), 0.19, segs=12)
    # Adjustable incline weight bench centered on oak platform
    mg.box_rot(obj, "steel_black", uc, vc, zf + 0.084, zf + 0.396, ang_deg, -0.14, 0.14, -0.35, 0.42)
    mg.box_rot(obj, "leather_black", uc, vc, zf + 0.408, zf + 0.484, ang_deg, -0.17, 0.17, -0.48, 0.56)


def add_club_chair(mg, obj, uc, vc, zf, ang_deg=0.0, mat="fabric_cream"):
    """Sculpted smooth continuous curved U-shell modern Populous club chair on dark walnut legs (0 SAT!)."""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    for sx in (-0.26, 0.26):
        for sy in (-0.26, 0.26):
            lx, ly = lpt(sx, sy)
            mg.cyl(obj, "wood_walnut", lx, ly, zf + 0.012, zf + 0.140, 0.024, segs=8, r_top=0.032)
    mg.oval_cyl(obj, mat, uc, vc, zf + 0.152, zf + 0.436, 0.42, 0.40, segs=20, ru_top=0.41, rv_top=0.39, ang_deg=ang_deg)
    # Single continuous 12-segment curved U-shaped upholstered shell (-108 deg .. +108 deg) w/ smooth tapered arm slope!
    n_seg = 12
    r_in, r_out = 0.29, 0.41
    z_bot = zf + 0.448
    pts_in_b, pts_out_b, pts_in_t, pts_out_t = [], [], [], []
    for k in range(n_seg + 1):
        frac = -1.0 + 2.0 * (k / n_seg)  # -1 .. +1
        th = math.radians(frac * 108.0)
        ux, uy = math.sin(th), -math.cos(th)
        z_top = zf + 0.68 + 0.19 * (0.5 * (1.0 + math.cos(math.pi * frac)))
        pi = lpt(r_in * ux, r_in * uy)
        po = lpt(r_out * ux, r_out * uy)
        pts_in_b.append((pi[0], pi[1], z_bot))
        pts_out_b.append((po[0], po[1], z_bot))
        pts_in_t.append((pi[0], pi[1], z_top))
        pts_out_t.append((po[0], po[1], z_top))
    mg.curved_arc_shell(obj, mat, pts_in_b, pts_out_b, pts_in_t, pts_out_t)


def add_auditorium_chair(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Sleek central T-pedestal NCAA stadium theatre chair w/ smooth curved ergonomic shell & oak tablet arm (0 SAT!)."""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    # Sleek tapered central cast-aluminum T-pedestal + floor base plate
    mg.cyl(obj, "steel_black", uc, vc, zf + 0.012, zf + 0.036, 0.13, segs=12)
    mg.cyl(obj, "steel_black", uc, vc, zf + 0.048, zf + 0.396, 0.044, segs=12)
    # Contoured cushioned leather seat
    mg.oval_cyl(obj, "leather_black", uc, vc, zf + 0.408, zf + 0.486, 0.25, 0.23, segs=16, ru_top=0.24, rv_top=0.22, ang_deg=ang_deg)
    # Smooth 8-segment curved ergonomic contoured theatre backrest shell!
    n_s = 8
    ib, ob, it, ot = [], [], [], []
    for k in range(n_s + 1):
        fr = -1.0 + 2.0 * (k / n_s)
        x_w = 0.24 * fr
        y_c = -0.21 + 0.055 * (fr * fr)
        z_t = 0.99 + 0.05 * (1.0 - fr * fr)
        ib.append(lpt(x_w, y_c + 0.025, 0.500))
        ob.append(lpt(x_w, y_c - 0.030, 0.500))
        it.append(lpt(x_w * 0.90, y_c - 0.020, z_t))
        ot.append(lpt(x_w * 0.90, y_c - 0.072, z_t))
    mg.curved_arc_shell(obj, "leather_black", ib, ob, it, ot)
    mg.box_rot(obj, "gold_purdue", uc, vc, zf + 0.90, zf + 0.97, ang_deg, -0.14, 0.14, -0.215, -0.200)
    # Sleek chrome armrest post + sculpted oak swing-out writing tablet
    mg.pipe(obj, "chrome", lpt(0.24, 0.03, 0.43), lpt(0.24, 0.05, 0.628), 0.015, segs=8)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.640, zf + 0.672, ang_deg, 0.14, 0.32, -0.04, 0.26)


def add_swivel_chair(mg, obj, uc, vc, zf, ang_deg=0.0, mat="leather_black"):
    """Contoured ergonomic 5-star executive task chair w/ smooth curved lumbar shell (0 SAT!)."""
    ang = math.radians(ang_deg)
    ca0, sa0 = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca0 - dv * sa0, vc + du * sa0 + dv * ca0, zf + dz)

    mg.cyl(obj, "chrome", uc, vc, zf + 0.08, zf + 0.438, 0.024, segs=12)
    for k in range(5):
        a = math.radians(ang_deg + k * 72.0)
        ca, sa = math.cos(a), math.sin(a)
        mg.pipe(obj, "chrome", (uc + 0.032 * ca, vc + 0.032 * sa, zf + 0.085),
                (uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.056), 0.015, 0.012, segs=6)
        mg.cyl(obj, "steel_black", uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.004, zf + 0.044, 0.020, segs=8)
    mg.oval_cyl(obj, mat, uc, vc, zf + 0.450, zf + 0.515, 0.25, 0.24, segs=16, ru_top=0.23, rv_top=0.22, ang_deg=ang_deg)
    mg.pipe(obj, "chrome", lpt(0.0, -0.22, 0.47), lpt(0.0, -0.27, 0.58), 0.016, segs=8)
    # Smooth 8-segment curved ergonomic lumbar backrest shell!
    n_s = 8
    ib, ob, it, ot = [], [], [], []
    for k in range(n_s + 1):
        fr = -1.0 + 2.0 * (k / n_s)
        x_w = 0.225 * fr
        y_c = -0.225 + 0.060 * (fr * fr)
        z_t = 0.94 + 0.055 * (1.0 - fr * fr)
        ib.append(lpt(x_w, y_c + 0.022, 0.555))
        ob.append(lpt(x_w, y_c - 0.026, 0.555))
        it.append(lpt(x_w * 0.88, y_c - 0.032, z_t))
        ot.append(lpt(x_w * 0.88, y_c - 0.076, z_t))
    mg.curved_arc_shell(obj, mat, ib, ob, it, ot)
    for sx in (-0.265, 0.265):
        mg.pipe(obj, "chrome", lpt(sx, 0.0, 0.47), lpt(sx, 0.0, 0.642), 0.014, segs=8)
        mg.pipe(obj, "steel_black", lpt(sx, -0.11, 0.674), lpt(sx, 0.13, 0.674), 0.020, segs=8)


def add_sculpted_toilet(mg, obj, uc, vc, zf, face_dir="+V"):
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz=0.0):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    pb = lpt(0.0, 0.05)
    mg.oval_cyl(obj, "porcelain", pb[0], pb[1], zf + 0.005, zf + 0.238, 0.135, 0.175, segs=16, ru_top=0.115, rv_top=0.145, ang_deg=ang)
    pbowl = lpt(0.0, 0.10)
    mg.oval_cyl(obj, "porcelain", pbowl[0], pbowl[1], zf + 0.250, zf + 0.414, 0.130, 0.165, segs=16, ru_top=0.192, rv_top=0.250, ang_deg=ang)
    mg.oval_cyl(obj, "fabric_charcoal", pbowl[0], pbowl[1], zf + 0.426, zf + 0.454, 0.186, 0.240, segs=16, ru_top=0.180, rv_top=0.232, ang_deg=ang)
    mg.pipe(obj, "chrome", lpt(0.0, -0.15, 0.40), lpt(0.0, -0.15, 0.708), 0.022, segs=10)
    mg.cyl(obj, "chrome", *lpt(0.0, -0.15, 0.0)[:2], zf + 0.720, zf + 0.85, 0.044, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, -0.28, 0.78), lpt(0.0, -0.20, 0.78), 0.020, segs=8)
    mg.pipe(obj, "chrome", lpt(0.055, -0.15, 0.78), lpt(0.18, -0.15, 0.78), 0.013, segs=8)


def add_trophy_pedestal(mg, obj, uc, vc, zf, w=0.72, d=0.58):
    """Illuminated museum glass trophy display case w/ golden Purdue football bowl trophy inside!"""
    mg.box(obj, "charcoal", uc - w * 0.5, uc + w * 0.5, vc - d * 0.5, vc + d * 0.5, zf + 0.016, zf + 0.92)
    mg.box(obj, "gold_purdue", uc - w * 0.46, uc + w * 0.46, vc - d * 0.46, vc + d * 0.46, zf + 0.932, zf + 0.958)
    # Sculpted golden championship cup trophy inside
    mg.cyl(obj, "wood_walnut", uc, vc, zf + 0.970, zf + 1.08, 0.12, segs=12, r_top=0.10)
    mg.cyl(obj, "gold_purdue", uc, vc, zf + 1.092, zf + 1.24, 0.032, segs=10)
    mg.cyl(obj, "gold_purdue", uc, vc, zf + 1.252, zf + 1.56, 0.075, segs=14, r_top=0.145)
    # Crisp glass display vitrine corners & panels
    for sx in (-1, 1):
        for sy in (-1, 1):
            mg.pipe(obj, "chrome", (uc + sx * (w * 0.46), vc + sy * (d * 0.46), zf + 0.970),
                    (uc + sx * (w * 0.46), vc + sy * (d * 0.46), zf + 1.718), 0.010, segs=6)
    mg.box(obj, "steel_black", uc - w * 0.48, uc + w * 0.48, vc - d * 0.48, vc + d * 0.48, zf + 1.730, zf + 1.768)
