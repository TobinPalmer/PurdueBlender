"""Reusable museum-grade furniture library matching 3rd & West 2025 interior photos 1-to-1."""
import math
from mathutils import Vector


def _rxy(cx, cy, dx, dy, yaw_deg):
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    return cx + dx * c - dy * s, cy + dx * s + dy * c


def add_barrel_chair(b, cx, cy, z0, yaw_deg=0.0, mat="CaramelBoucle"):
    """Plush channeled caramel-bouclé barrel armchair matching dpd_int_lobby1.jpg."""
    b.rot_box_xy(cx, cy, z0 + 0.012, z0 + 0.42, 0.78, 0.78, yaw_deg, mat)
    # Thick channeled backrest & curved left/right armrests (strictly non-overlapping!)
    bx, by = _rxy(cx, cy, -0.31, 0.0, yaw_deg)
    b.rot_box_xy(bx, by, z0 + 0.428, z0 + 0.78, 0.18, 0.78, yaw_deg, mat)
    for dy in (-0.31, 0.31):
        ax, ay = _rxy(cx, cy, 0.08, dy, yaw_deg)
        b.rot_box_xy(ax, ay, z0 + 0.428, z0 + 0.70, 0.50, 0.16, yaw_deg, mat)


def add_mushroom_lamp(b, cx, cy, z0):
    """Iconic white mushroom dome table lamp matching dpd_int_lobby1.jpg & dpd_int_mail.jpg."""
    b.cyl_z(cx, cy, z0 + 0.010, z0 + 0.272, 0.055, "WhiteShaker", segs=12, r_top=0.036)
    b.cyl_z(cx, cy, z0 + 0.282, z0 + 0.338, 0.22, "LightWarm", segs=16, r_top=0.19)
    b.cyl_z(cx, cy, z0 + 0.348, z0 + 0.44, 0.22, "WhiteShaker", segs=16, r_top=0.08)


def add_spiral_chandelier(b, cx, cy, z_ceil):
    """4-tier spiral brushed-gold drum chandelier matching dpd_int_lobby1.jpg!"""
    b.cyl_z(cx, cy, z_ceil - 0.16, z_ceil - 0.012, 0.08, "BrassGold", segs=10)
    b.cyl_z(cx, cy, z_ceil - 0.35, z_ceil - 0.17, 0.018, "BrassGold", segs=8)
    tiers = [(0.68, 0.17, 0.36), (0.54, 0.15, 0.56), (0.40, 0.13, 0.74), (0.26, 0.11, 0.90)]
    for rad, h, drop in tiers:
        b.cyl_z(cx, cy, z_ceil - drop - h, z_ceil - drop, rad, "BrassGold", segs=22)
        b.cyl_z(cx, cy, z_ceil - drop - h - 0.020, z_ceil - drop - h - 0.008, rad * 0.86, "LightWarm", segs=18)


def add_black_dome_pendant(b, cx, cy, z_ceil, drop=1.15, rad=0.68):
    """Oversized matte-black dome pendant w/ white glowing interior matching dpd_int_common_area.jpg!"""
    b.cyl_z(cx, cy, z_ceil - drop + 0.008, z_ceil - 0.012, 0.016, "SteelDark", segs=8)
    b.cyl_z(cx, cy, z_ceil - drop - 0.45, z_ceil - drop, rad, "BoothBlack", segs=22, r_top=rad * 0.42)
    b.cyl_z(cx, cy, z_ceil - drop - 0.474, z_ceil - drop - 0.460, rad * 0.92, "LightWarm", segs=18)


def add_brass_cone_pendant(b, cx, cy, z_ceil, drop=1.05):
    """Tapered brushed-brass cone pendant matching dpd_int_mail.jpg!"""
    b.cyl_z(cx, cy, z_ceil - drop + 0.008, z_ceil - 0.012, 0.010, "BrassGold", segs=6)
    b.cyl_z(cx, cy, z_ceil - drop - 0.51, z_ceil - drop, 0.078, "BrassGold", segs=14, r_top=0.022)
    b.cyl_z(cx, cy, z_ceil - drop - 0.55, z_ceil - drop - 0.520, 0.072, "LightWarm", segs=12)


def add_curved_chair(b, cx, cy, z0, yaw_deg=0.0, mat="CognacLeather", swivel=True):
    """Ergonomic curved-back chair (swivel base or 4-leg oak base)."""
    if swivel:
        b.cyl_z(cx, cy, z0 + 0.05, z0 + 0.44, 0.026, "SteelDark", segs=8)
        for k in range(5):
            a = math.radians(yaw_deg + k * 72.0)
            b.cyl_axis((cx, cy, z0 + 0.07), (cx + math.cos(a) * 0.28, cy + math.sin(a) * 0.28, z0 + 0.025), 0.016, "SteelDark", segs=6)
    else:
        for dx in (-0.19, 0.19):
            for dy in (-0.19, 0.19):
                lx, ly = _rxy(cx, cy, dx, dy, yaw_deg)
                b.cyl_z(lx, ly, z0 + 0.010, z0 + 0.438, 0.022, "OakLight", segs=8)
    b.rot_box_xy(cx, cy, z0 + 0.448, z0 + 0.50, 0.46, 0.46, yaw_deg, mat)
    # Smooth continuous curved ergonomic backrest shell (zero vertical plank gaps!)
    r_arc = 0.23
    segs = 7
    a0, a1 = math.radians(118.0), math.radians(242.0)
    z_bot, z_top = z0 + 0.508, z0 + 0.88
    mid = b._mid(mat)
    # Build continuous curved strip (inner & outer walls + top/bot/end caps)
    in_b, in_t, out_b, out_t = [], [], [], []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * (i / segs)
        c, s = math.cos(a), math.sin(a)
        pi_x, pi_y = _rxy(cx, cy, c * (r_arc - 0.024), s * (r_arc - 0.024), yaw_deg)
        po_x, po_y = _rxy(cx, cy, c * (r_arc + 0.024), s * (r_arc + 0.024), yaw_deg)
        in_b.append(b.bm.verts.new(Vector((pi_x, pi_y, z_bot))))
        in_t.append(b.bm.verts.new(Vector((pi_x, pi_y, z_top))))
        out_b.append(b.bm.verts.new(Vector((po_x, po_y, z_bot))))
        out_t.append(b.bm.verts.new(Vector((po_x, po_y, z_top))))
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
            except ValueError:
                pass
    for q in ((in_b[0], out_b[0], out_t[0], in_t[0]), (out_b[-1], in_b[-1], in_t[-1], out_t[-1])):
        try:
            f = b.bm.faces.new(q)
            f.material_index = mid
        except ValueError:
            pass


def add_fluted_table_set(b, cx, cy, z0, rad=0.92, n_chairs=6, chair_mat="CognacLeather", swivel=True):
    """Round oak fluted-pedestal meeting/study table + surrounding chairs (dpd_int_meeting & common_area)."""
    b.cyl_z(cx, cy, z0 + 0.010, z0 + 0.716, rad * 0.36, "OakLight", segs=20)
    b.cyl_z(cx, cy, z0 + 0.724, z0 + 0.77, rad, "OakLight", segs=24)
    for i in range(n_chairs):
        ang = 2.0 * math.pi * i / n_chairs
        px = cx + math.cos(ang) * (rad + 0.34)
        py = cy + math.sin(ang) * (rad + 0.34)
        yaw = math.degrees(ang) + 180.0
        add_curved_chair(b, px, py, z0, yaw_deg=yaw, mat=chair_mat, swivel=swivel)


def add_arched_study_booth(b, cx, cy, z0, z_ceil, yaw_deg=0.0):
    """Iconic matte-black arched timber study booth portal w/ houndstooth & cognac benches & globe pendant (dpd_int_booths.jpg!)."""
    w = 2.30
    d = 1.65
    h_arch = 2.55
    # Left & right matte-black side divider walls (strict 10mm clear of ceiling & smooth arch spandrel!)
    for dy in (-w * 0.5, w * 0.5):
        px, py = _rxy(cx, cy, 0.0, dy, yaw_deg)
        b.rot_box_xy(px, py, z0 + 0.010, z_ceil - 0.02, d, 0.10, yaw_deg, "BoothBlack")
    # Smooth 16-segment continuous semicircular black arch portal (zero stair-steps!)
    arch_r = w * 0.5 - 0.058
    z_spr = z0 + h_arch - arch_r
    z_top = z_ceil - 0.02
    x_f0, x_f1 = d * 0.5 - 0.12, d * 0.5
    mid = b._mid("BoothBlack")
    asegs = 16
    for i in range(asegs):
        a0 = math.pi * (i / asegs)
        a1 = math.pi * ((i + 1) / asegs)
        y0, z0a = math.cos(a0) * arch_r, z_spr + math.sin(a0) * arch_r
        y1, z1a = math.cos(a1) * arch_r, z_spr + math.sin(a1) * arch_r
        # Trapezoidal vertical wedge from curve up to z_top (front, back, top, soffit)
        p0_f = Vector((*_rxy(cx, cy, x_f1, y0, yaw_deg), z0a))
        p1_f = Vector((*_rxy(cx, cy, x_f1, y1, yaw_deg), z1a))
        p2_f = Vector((*_rxy(cx, cy, x_f1, y1, yaw_deg), z_top))
        p3_f = Vector((*_rxy(cx, cy, x_f1, y0, yaw_deg), z_top))
        p0_b = Vector((*_rxy(cx, cy, x_f0, y0, yaw_deg), z0a))
        p1_b = Vector((*_rxy(cx, cy, x_f0, y1, yaw_deg), z1a))
        p2_b = Vector((*_rxy(cx, cy, x_f0, y1, yaw_deg), z_top))
        p3_b = Vector((*_rxy(cx, cy, x_f0, y0, yaw_deg), z_top))
        vs = [b.bm.verts.new(p) for p in (p0_f, p1_f, p2_f, p3_f, p0_b, p1_b, p2_b, p3_b)]
        for q in (
            (vs[0], vs[1], vs[2], vs[3]),
            (vs[5], vs[4], vs[7], vs[6]),
            (vs[3], vs[2], vs[6], vs[7]),
            (vs[4], vs[5], vs[1], vs[0]),
        ):
            try:
                f = b.bm.faces.new(q)
                f.material_index = mid
            except ValueError:
                pass
    # Twin facing high-back houndstooth + cognac leather booth benches!
    for sign in (-1.0, 1.0):
        # Cognac leather seat + walnut base (strict 8mm gaps!)
        sx, sy = _rxy(cx, cy, -0.04, sign * 0.72, yaw_deg)
        b.rot_box_xy(sx, sy, z0 + 0.010, z0 + 0.334, 1.16, 0.52, yaw_deg, "WalnutDark")
        b.rot_box_xy(sx, sy, z0 + 0.344, z0 + 0.474, 1.16, 0.52, yaw_deg, "CognacLeather")
        # High-back houndstooth tufted backrest
        bx, by = _rxy(cx, cy, -0.04, sign * 0.96, yaw_deg)
        b.rot_box_xy(bx, by, z0 + 0.484, z0 + 1.62, 1.16, 0.16, yaw_deg, "Houndstooth")
    # Center round oak study table + warm suspended glass globe pendant!
    tx, ty = _rxy(cx, cy, -0.04, 0.0, yaw_deg)
    b.cyl_z(tx, ty, z0 + 0.010, z0 + 0.714, 0.045, "SteelDark", segs=10)
    b.cyl_z(tx, ty, z0 + 0.724, z0 + 0.76, 0.44, "OakLight", segs=18)
    b.cyl_z(tx, ty, z0 + 2.090, z_ceil - 0.02, 0.014, "BrassGold", segs=8)
    b.cyl_z(tx, ty, z0 + 1.82, z0 + 2.080, 0.14, "LightWarm", segs=14, r_top=0.14)


def add_toilet_and_grab_bars(b, cx, cy, z0, yaw_deg=0.0):
    """Sculpted hollow-rim porcelain ADA toilet w/ chrome Sloan flushometer & stainless grab bars."""
    # Flanged pedestal base + sculpted oval bowl + seat ring + rear flush valve (strict 8mm gaps!)
    b.cyl_z(cx, cy, z0 + 0.010, z0 + 0.234, 0.15, "Porcelain", segs=14, r_top=0.12)
    px, py = _rxy(cx, cy, 0.04, 0.0, yaw_deg)
    b.cyl_z(px, py, z0 + 0.244, z0 + 0.414, 0.21, "Porcelain", segs=16, r_top=0.22)
    b.cyl_z(px, py, z0 + 0.424, z0 + 0.456, 0.21, "WhiteShaker", segs=16)
    # Chrome Sloan flushometer pipe & valve
    fx, fy = _rxy(cx, cy, -0.22, 0.0, yaw_deg)
    b.cyl_z(fx, fy, z0 + 0.38, z0 + 0.790, 0.020, "Chrome", segs=10)
    b.cyl_z(fx, fy, z0 + 0.800, z0 + 0.88, 0.044, "Chrome", segs=10)
    # Rear horizontal chrome ADA grab bar
    g0 = _rxy(cx, cy, -0.34, -0.46, yaw_deg)
    g1 = _rxy(cx, cy, -0.34, 0.46, yaw_deg)
    b.cyl_axis((*g0, z0 + 0.88), (*g1, z0 + 0.88), 0.022, "Chrome", segs=10)
    # Side horizontal chrome ADA grab bar + jumbo stainless TP dispenser
    s0 = _rxy(cx, cy, -0.28, -0.52, yaw_deg)
    s1 = _rxy(cx, cy, 0.56, -0.52, yaw_deg)
    b.cyl_axis((*s0, z0 + 0.88), (*s1, z0 + 0.88), 0.022, "Chrome", segs=10)
    tpx, tpy = _rxy(cx, cy, 0.24, -0.50, yaw_deg)
    b.rot_box_xy(tpx, tpy, z0 + 0.52, z0 + 0.76, 0.26, 0.11, yaw_deg, "Stainless")


def add_double_vanity(b, cx, cy, z0, yaw_deg=0.0, width=2.45):
    """Articulated Shaker double-sink vanity w/ true recessed hollow porcelain bowls, gooseneck faucets & mirror."""
    # Toe-kick + cabinet carcass (strictly 8mm vertical gaps!)
    b.rot_box_xy(cx, cy, z0 + 0.010, z0 + 0.096, 0.50, width - 0.04, yaw_deg, "CharcoalWall")
    b.rot_box_xy(cx, cy, z0 + 0.106, z0 + 0.834, 0.56, width, yaw_deg, "OakWeathered")
    # Countertop split cleanly around 2 hollow sink cutouts (0/0 SAT!)
    half = width * 0.5
    s1, s2 = -0.58, 0.58
    sw = 0.23
    segs = [(-half, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, half)]
    for ya, yb in segs:
        mx, my = _rxy(cx, cy, 0.0, 0.5 * (ya + yb), yaw_deg)
        b.rot_box_xy(mx, my, z0 + 0.844, z0 + 0.90, 0.60, yb - ya - 0.016, yaw_deg, "QuartzWhite")
    # Front/back narrow quartz rails + hollow white porcelain bowls + chrome drains + gooseneck faucets
    for sy in (s1, s2):
        for dx, dd in ((-0.21, 0.16), (0.21, 0.16)):
            rx, ry = _rxy(cx, cy, dx, sy, yaw_deg)
            b.rot_box_xy(rx, ry, z0 + 0.844, z0 + 0.90, dd, 2 * sw - 0.018, yaw_deg, "QuartzWhite")
        bx, by = _rxy(cx, cy, 0.0, sy, yaw_deg)
        b.rot_box_xy(bx, by, z0 + 0.72, z0 + 0.76, 0.26, 0.42, yaw_deg, "Porcelain")
        b.cyl_z(bx, by, z0 + 0.768, z0 + 0.782, 0.028, "Chrome", segs=10)
        # Gooseneck faucet
        fx, fy = _rxy(cx, cy, -0.22, sy, yaw_deg)
        b.cyl_z(fx, fy, z0 + 0.910, z0 + 1.09, 0.016, "Chrome", segs=8)
        fx2, fy2 = _rxy(cx, cy, -0.06, sy, yaw_deg)
        b.cyl_axis((fx, fy, z0 + 1.09), (fx2, fy2, z0 + 1.05), 0.014, "Chrome", segs=8)
    # Backsplash + large reflective mirror w/ bronze frame
    bsx, bsy = _rxy(cx, cy, -0.28, 0.0, yaw_deg)
    b.rot_box_xy(bsx, bsy, z0 + 0.910, z0 + 1.04, 0.03, width, yaw_deg, "QuartzWhite")
    mx, my = _rxy(cx, cy, -0.285, 0.0, yaw_deg)
    b.rot_box_xy(mx, my, z0 + 1.12, z0 + 2.18, 0.03, width - 0.08, yaw_deg, "BronzeFrame")
    mfx, mfy = _rxy(cx, cy, -0.258, 0.0, yaw_deg)
    b.rot_box_xy(mfx, mfy, z0 + 1.16, z0 + 2.14, 0.008, width - 0.16, yaw_deg, "Mirror")


def add_bunk_bed_and_desk(b, cx, cy, z0, yaw_deg=0.0):
    """3rd & West silver-steel loftable bunk bed w/ navy mattresses, oak drawers & desk (dpd_int_unit_beds.jpg!)."""
    # 4 silver-steel vertical corner posts strictly outside rail/mattress footprints (0/0 SAT!)
    for dx in (-1.00, 1.00):
        for dy in (-0.54, 0.54):
            px, py = _rxy(cx, cy, dx, dy, yaw_deg)
            b.rot_box_xy(px, py, z0 + 0.012, z0 + 1.92, 0.062, 0.062, yaw_deg, "SteelSilver")
    # Lower & upper navy mattresses + oak under-bed drawers (strictly 8mm vertical gaps!)
    b.rot_box_xy(cx, cy, z0 + 0.012, z0 + 0.428, 1.82, 0.94, yaw_deg, "OakLight")
    b.rot_box_xy(cx, cy, z0 + 0.438, z0 + 0.496, 1.90, 0.98, yaw_deg, "SteelSilver")
    b.rot_box_xy(cx, cy, z0 + 0.506, z0 + 0.72, 1.84, 0.94, yaw_deg, "NavyMattress")
    b.rot_box_xy(cx, cy, z0 + 1.438, z0 + 1.496, 1.90, 0.98, yaw_deg, "SteelSilver")
    b.rot_box_xy(cx, cy, z0 + 1.506, z0 + 1.72, 1.84, 0.94, yaw_deg, "NavyMattress")
    # Upper safety guardrail + ladder
    gx, gy = _rxy(cx, cy, -0.35, 0.54, yaw_deg)
    b.rot_box_xy(gx, gy, z0 + 1.74, z0 + 1.91, 1.16, 0.032, yaw_deg, "SteelSilver")
    for dx in (0.18, 0.58):
        l0 = _rxy(cx, cy, dx, 0.58, yaw_deg)
        l1 = _rxy(cx, cy, dx, 0.75, yaw_deg)
        b.cyl_axis((*l1, z0 + 0.02), (*l0, z0 + 1.62), 0.018, "SteelSilver", segs=8)
    for rz in (0.34, 0.66, 0.98, 1.30):
        frac = (rz - 0.02) / 1.60
        r0 = _rxy(cx, cy, 0.21, 0.75 - 0.17 * frac, yaw_deg)
        r1 = _rxy(cx, cy, 0.55, 0.75 - 0.17 * frac, yaw_deg)
        b.cyl_axis((*r0, z0 + rz), (*r1, z0 + rz), 0.014, "SteelSilver", segs=8)
    # Matching oak & silver-frame study desk beside bunk + black mesh swivel chair
    dx_d, dy_d = _rxy(cx, cy, 1.64, 0.08, yaw_deg)
    b.rot_box_xy(dx_d, dy_d, z0 + 0.72, z0 + 0.76, 1.12, 0.62, yaw_deg, "OakLight")
    for lx in (-0.50, 0.50):
        for ly in (-0.26, 0.26):
            px, py = _rxy(dx_d, dy_d, lx, ly, yaw_deg)
            b.rot_box_xy(px, py, z0 + 0.012, z0 + 0.710, 0.04, 0.04, yaw_deg, "SteelSilver")
    chx, chy = _rxy(dx_d, dy_d, 0.0, 0.58, yaw_deg)
    add_curved_chair(b, chx, chy, z0, yaw_deg=yaw_deg - 90.0, mat="SteelDark", swivel=True)


def add_treadmill(b, cx, cy, z0, yaw_deg=0.0):
    """Commercial 24/7 Fitness Center treadmill (strict 8mm gaps!)."""
    b.rot_box_xy(cx, cy, z0 + 0.010, z0 + 0.16, 1.95, 0.82, yaw_deg, "SteelDark")
    b.rot_box_xy(cx, cy, z0 + 0.170, z0 + 0.188, 1.56, 0.60, yaw_deg, "RubberGym")
    # Front upright console & handlebars
    ux, uy = _rxy(cx, cy, 0.82, 0.0, yaw_deg)
    for dy in (-0.36, 0.36):
        px, py = _rxy(cx, cy, 0.82, dy, yaw_deg)
        b.rot_box_xy(px, py, z0 + 0.170, z0 + 1.150, 0.08, 0.06, yaw_deg, "SteelSilver")
    b.rot_box_xy(ux, uy, z0 + 1.160, z0 + 1.38, 0.24, 0.78, yaw_deg, "SteelDark")
    scx, scy = _rxy(cx, cy, 0.68, 0.0, yaw_deg)
    b.rot_box_xy(scx, scy, z0 + 1.22, z0 + 1.36, 0.02, 0.42, yaw_deg, "TexPCScreen")
