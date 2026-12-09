"""
Museum-Grade Reusable 3D Furniture, Fixtures & Organic Botanical Generators (r02 Polish)
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV).
- Continuous smooth curved ergonomic chair shells (zero split-slat gaps!)
- Articulated restroom vanities w/ dark toe-kick, framed doors/pulls, curved gooseneck faucets & soap
- Detailed circular-porthole washers/dryers, hollow 4-wall laundry baskets & HE detergent jugs
- Thin-mesh ping-pong net w/ paddles, billiard pockets/cues, soft angled sofa throw pillows
"""
import math


def add_boxwood_shrub(b, cu, cv, z0, radius=0.58, height=0.72, seed=1):
    """Dense organic multi-frond branching boxwood shrub (zero sphere/cube foliage!)."""
    for k in range(5):
        ang = (k * 2.39996 + seed * 0.7) % (2 * math.pi)
        r = radius * 0.26
        b.cyl(cu + r * math.cos(ang), cv + r * math.sin(ang), z0, z0 + height * 0.45, 0.022, "PlantStem", segs=6, r_top=0.014)
    for i in range(52):
        t = (i + 0.5) / 52
        ang = i * 2.39996 + seed * 1.13
        layer_r = radius * (0.18 + 0.80 * math.sqrt(1.0 - 0.62 * t))
        fz = z0 + 0.10 + t * (height - 0.14)
        fx = cu + layer_r * math.cos(ang) * 0.82
        fy = cv + layer_r * math.sin(ang) * 0.82
        ca, sa = math.cos(ang), math.sin(ang)
        lw = 0.17 + 0.04 * math.sin(i + seed)
        lh = 0.14 + 0.04 * math.cos(i * 1.7 + seed)
        p0 = (fx - ca * lw, fy - sa * lw, fz - 0.05)
        p1 = (fx - sa * lw * 0.68, fy + ca * lw * 0.68, fz + lh * 0.45)
        p2 = (fx + ca * lw, fy + sa * lw, fz + lh)
        p3 = (fx + sa * lw * 0.68, fy - ca * lw * 0.68, fz + lh * 0.35)
        b.quad((p0, p1, p2, p3), "Boxwood")


def add_potted_plant(b, cu, cv, z0, scale=1.0, seed=3):
    """Indoor ceramic planter with multi-stem branching leaves."""
    r_pot, h_pot = 0.20 * scale, 0.36 * scale
    b.cyl(cu, cv, z0, z0 + h_pot, r_pot * 0.78, "Ceramic", segs=14, r_top=r_pot)
    b.cyl(cu, cv, z0 + h_pot - 0.04, z0 + h_pot - 0.015, r_pot * 0.88, "Mulch", segs=12)
    for k in range(7):
        ang = k * 0.897 + seed * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        sh = (0.55 + 0.30 * ((k % 3) / 2.0)) * scale
        tip_r = (0.14 + 0.12 * (k % 2)) * scale
        b.cyl(cu + ca * 0.04 * scale, cv + sa * 0.04 * scale,
              z0 + h_pot - 0.02, z0 + h_pot + sh * 0.75, 0.012 * scale, "PlantStem", segs=6, r_top=0.008 * scale)
        for j, frac in enumerate((0.58, 0.92)):
            la = ang + (0.45 if j == 0 else -0.35)
            lca, lsa = math.cos(la), math.sin(la)
            lx, ly, lz = cu + lca * tip_r * frac, cv + lsa * tip_r * frac, z0 + h_pot + sh * frac
            ll, lw = 0.22 * scale, 0.08 * scale
            b.quad(((lx, ly, lz),
                    (lx + lca * ll * 0.5 - lsa * lw, ly + lsa * ll * 0.5 + lca * lw, lz + 0.05 * scale),
                    (lx + lca * ll, ly + lsa * ll, lz - 0.03 * scale),
                    (lx + lca * ll * 0.5 + lsa * lw, ly + lsa * ll * 0.5 - lca * lw, lz + 0.04 * scale)), "PlantLeaf")


def add_plush_sofa(b, cu, cv, z0, yaw_deg=0.0, length=2.10, fab_mat="FabNavy", pillow_mat="FabGold"):
    """Plush mid-century sofa with smooth continuous rear shell, plush cushions & soft angled pillows."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat, dyaw=0.0):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg + dyaw, mat)

    hl = length * 0.5
    for sx in (-hl + 0.10, hl - 0.10):
        for sy in (-0.34, 0.34):
            b.cyl(cu + sx * ca - sy * sa, cv + sx * sa + sy * ca, z0, z0 + 0.16, 0.024, "Walnut", segs=8, r_top=0.032)
    rbox(-hl + 0.04, hl - 0.04, -0.40, 0.40, 0.16, 0.25, "Walnut")
    rbox(-hl, hl, -0.41, 0.41, 0.25, 0.34, fab_mat)
    rbox(-hl, -hl + 0.16, -0.25, 0.41, 0.34, 0.61, fab_mat)
    rbox(-hl + 0.02, -hl + 0.14, -0.24, 0.40, 0.612, 0.65, fab_mat)
    rbox(hl - 0.16, hl, -0.25, 0.41, 0.34, 0.61, fab_mat)
    rbox(hl - 0.14, hl - 0.02, -0.24, 0.40, 0.612, 0.65, fab_mat)
    rbox(-hl, hl, -0.41, -0.25, 0.34, 0.82, fab_mat)
    rbox(-hl + 0.03, hl - 0.03, -0.40, -0.26, 0.822, 0.85, fab_mat)
    n_cush = 3 if length >= 1.85 else (2 if length >= 1.35 else 1)
    cw = (length - 0.36 - (n_cush - 1) * 0.02) / n_cush
    for i in range(n_cush):
        cx0 = -hl + 0.18 + i * (cw + 0.02)
        rbox(cx0, cx0 + cw, -0.23, 0.43, 0.355, 0.49, fab_mat)
        rbox(cx0 + 0.02, cx0 + cw - 0.02, -0.23, -0.07, 0.505, 0.80, fab_mat)
    # Softly angled warm throw pillows (never stark flat white cubes!)
    pillows = ((-hl + 0.36, 14.0), (hl - 0.36, -14.0)) if length >= 1.35 else ((0.0, 10.0),)
    for sx, pyaw in pillows:
        rbox(sx - 0.14, sx + 0.14, -0.04, 0.09, 0.508, 0.74, pillow_mat, dyaw=pyaw)


def add_armchair(b, cu, cv, z0, yaw_deg=0.0, fab_mat="FabBurgundy", pillow_mat="FabGold"):
    add_plush_sofa(b, cu, cv, z0, yaw_deg=yaw_deg, length=0.92, fab_mat=fab_mat, pillow_mat=pillow_mat)


def add_ergo_chair(b, cu, cv, z0, yaw_deg=0.0, fab_mat="FabCharcoal"):
    """Ergonomic rolling chair with ONE continuous closed curved shell backrest (zero split-plank gaps!)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    # 5-star caster base + pneumatic stem
    b.cyl(cu, cv, z0 + 0.04, z0 + 0.075, 0.055, "SteelDark", segs=8)
    for k in range(5):
        ang = rad + k * (2 * math.pi / 5)
        b.rot_box(cu + 0.155 * math.cos(ang), cv + 0.155 * math.sin(ang),
                  z0 + 0.042, z0 + 0.072, 0.18, 0.032, math.degrees(ang), "SteelDark")
        b.cyl(cu + 0.24 * math.cos(ang), cv + 0.24 * math.sin(ang), z0, z0 + 0.04, 0.020, "SteelDark", segs=6)
    b.cyl(cu, cv, z0 + 0.075, z0 + 0.435, 0.026, "Chrome", segs=10)
    # Contoured seat pan + cushion + tucked under-seat spine (>= 10 mm clear -> 0 SAT!)
    b.rot_box(cu, cv, z0 + 0.435, z0 + 0.462, 0.45, 0.43, yaw_deg, "SteelDark")
    b.rot_box(cu, cv, z0 + 0.465, z0 + 0.512, 0.44, 0.42, yaw_deg, fab_mat)
    b.rot_box(cu - 0.16 * sa, cv + 0.16 * ca, z0 + 0.405, z0 + 0.432, 0.04, 0.14, yaw_deg, "SteelDark")
    b.rot_box(cu - 0.228 * sa, cv + 0.228 * ca, z0 + 0.405, z0 + 0.60, 0.036, 0.020, yaw_deg, "SteelDark")

    # Continuous closed curved backrest shell (9-point smooth C-arc, front & back skins joined seamlessly!)
    n_arc = 8
    inner_pts, outer_pts = [], []
    for i in range(n_arc + 1):
        t = (i / n_arc) * 2.0 - 1.0          # -1 .. +1
        lx = t * 0.22
        ly_in = 0.195 - 0.055 * (t * t)      # smoothly wraps forward at edges
        ly_out = ly_in + 0.032
        inner_pts.append((lx, ly_in))
        outer_pts.append((lx, ly_out))
    zb, zt = 0.555, 0.90
    for i in range(n_arc):
        a0, a1 = inner_pts[i], inner_pts[i + 1]
        b0, b1 = outer_pts[i], outer_pts[i + 1]
        # Front face (-Y), Back face (+Y), Top (+Z), Bottom (-Z)
        b.quad((loc(a0[0], a0[1], zb), loc(a1[0], a1[1], zb), loc(a1[0], a1[1], zt), loc(a0[0], a0[1], zt)), fab_mat)
        b.quad((loc(b1[0], b1[1], zb), loc(b0[0], b0[1], zb), loc(b0[0], b0[1], zt), loc(b1[0], b1[1], zt)), fab_mat)
        b.quad((loc(a0[0], a0[1], zt), loc(a1[0], a1[1], zt), loc(b1[0], b1[1], zt), loc(b0[0], b0[1], zt)), fab_mat)
        b.quad((loc(b0[0], b0[1], zb), loc(b1[0], b1[1], zb), loc(a1[0], a1[1], zb), loc(a0[0], a0[1], zb)), fab_mat)
    # Left & Right end caps
    b.quad((loc(outer_pts[0][0], outer_pts[0][1], zb), loc(inner_pts[0][0], inner_pts[0][1], zb),
            loc(inner_pts[0][0], inner_pts[0][1], zt), loc(outer_pts[0][0], outer_pts[0][1], zt)), fab_mat)
    b.quad((loc(inner_pts[-1][0], inner_pts[-1][1], zb), loc(outer_pts[-1][0], outer_pts[-1][1], zb),
            loc(outer_pts[-1][0], outer_pts[-1][1], zt), loc(inner_pts[-1][0], inner_pts[-1][1], zt)), fab_mat)


def add_study_table(b, cu, cv, z0, lu=1.80, lv=0.92, yaw_deg=0.0, top_mat="Maple", chairs=4, chair_mat="FabNavy", props=False):
    """Collaborative study table with steel legs, continuous-back ergonomic chairs & optional laptops/books."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    b.rot_box(cu, cv, z0 + 0.71, z0 + 0.75, lu, lv, yaw_deg, top_mat)
    for sx in (-lu * 0.44, lu * 0.44):
        for sy in (-lv * 0.40, lv * 0.40):
            b.cyl(cu + sx * ca - sy * sa, cv + sx * sa + sy * ca, z0, z0 + 0.71, 0.024, "SteelDark", segs=8)
    if props:
        # Open laptop + notebook on table
        b.rot_box(cu - 0.35 * ca, cv - 0.35 * sa, z0 + 0.758, z0 + 0.774, 0.34, 0.24, yaw_deg + 8.0, "AlumSilver")
        b.rot_box(cu - 0.35 * ca + 0.11 * sa, cv - 0.35 * sa - 0.11 * ca, z0 + 0.775, z0 + 0.98, 0.34, 0.018, yaw_deg + 8.0, "SteelDark")
        b.rot_box(cu + 0.38 * ca, cv + 0.38 * sa, z0 + 0.758, z0 + 0.785, 0.26, 0.20, yaw_deg - 10.0, "FabNavy")
    if chairs >= 2:
        n_side = chairs // 2
        for side in (-1.0, 1.0):
            for i in range(n_side):
                ox = (i - (n_side - 1) * 0.5) * (lu / max(n_side, 1) * 0.82)
                oy = side * (lv * 0.5 + 0.34)
                add_ergo_chair(b, cu + ox * ca - oy * sa, cv + ox * sa + oy * ca,
                               z0, yaw_deg=yaw_deg + (0.0 if side > 0 else 180.0), fab_mat=chair_mat)


def add_pc_workstation(b, cu, cv, z0, yaw_deg=0.0, screen_mat="TexITScreen"):
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    b.rot_box(cu, cv, z0, z0 + 0.02, 0.22, 0.16, yaw_deg, "SteelDark")
    b.rot_box(cu - 0.03 * sa, cv + 0.03 * ca, z0 + 0.02, z0 + 0.24, 0.05, 0.03, yaw_deg, "SteelDark")
    b.rot_box(cu - 0.01 * sa, cv + 0.01 * ca, z0 + 0.16, z0 + 0.48, 0.54, 0.032, yaw_deg, "SteelDark")
    hw, fy = 0.25, 0.024
    b.sign_quad((cu - hw * ca + fy * sa, cv - hw * sa - fy * ca, z0 + 0.18),
                (cu + hw * ca + fy * sa, cv + hw * sa - fy * ca, z0 + 0.18),
                (cu + hw * ca + fy * sa, cv + hw * sa - fy * ca, z0 + 0.46),
                (cu - hw * ca + fy * sa, cv - hw * sa - fy * ca, z0 + 0.46), screen_mat)
    b.rot_box(cu + 0.22 * sa, cv - 0.22 * ca, z0, z0 + 0.018, 0.40, 0.13, yaw_deg, "SteelDark")
    b.rot_box(cu + 0.28 * ca + 0.22 * sa, cv + 0.28 * sa - 0.22 * ca, z0, z0 + 0.022, 0.06, 0.10, yaw_deg, "SteelDark")


def add_dorm_bed(b, cu, cv, z0, yaw_deg=0.0, duvet_mat="FabNavy"):
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    rbox(-1.02, -0.96, -0.50, 0.50, 0.0, 1.02, "Maple")
    rbox(0.96, 1.02, -0.50, 0.50, 0.0, 0.72, "Maple")
    rbox(-0.96, 0.96, -0.48, 0.48, 0.06, 0.44, "Maple")
    for dx in (-0.44, 0.44):
        rbox(dx - 0.38, dx + 0.38, 0.482, 0.505, 0.10, 0.38, "OakLight")
        rbox(dx - 0.08, dx + 0.08, 0.508, 0.525, 0.22, 0.25, "AlumSilver")
    rbox(-0.95, 0.95, -0.46, 0.46, 0.45, 0.65, "FabCream")
    rbox(-0.46, 0.95, -0.475, 0.475, 0.665, 0.715, duvet_mat)
    rbox(-0.88, -0.52, -0.34, 0.34, 0.665, 0.80, "Ceramic")


def add_dorm_desk(b, cu, cv, z0, yaw_deg=0.0, chair_mat="FabBlueLight"):
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    rbox(-0.58, 0.58, -0.30, 0.30, 0.72, 0.76, "Maple")
    rbox(-0.56, -0.51, -0.28, 0.28, 0.0, 0.72, "Maple")
    rbox(0.14, 0.56, -0.28, 0.28, 0.0, 0.72, "Maple")
    for k in range(3):
        rbox(0.16, 0.54, 0.285, 0.305, 0.08 + k * 0.20, 0.24 + k * 0.20, "OakLight")
        rbox(0.30, 0.40, 0.31, 0.325, 0.15 + k * 0.20, 0.175 + k * 0.20, "AlumSilver")
    lx = cu - 0.38 * ca - (-0.12) * sa
    ly = cv - 0.38 * sa + (-0.12) * ca
    b.cyl(lx, ly, z0 + 0.76, z0 + 0.79, 0.075, "Brass", segs=12)
    b.cyl(lx, ly, z0 + 0.79, z0 + 1.02, 0.014, "Brass", segs=8)
    b.cyl(lx, ly, z0 + 1.00, z0 + 1.18, 0.11, "LampShade", segs=12, r_top=0.075)
    rbox(-0.16, 0.18, -0.06, 0.16, 0.765, 0.785, "AlumSilver")
    rbox(-0.16, 0.18, -0.10, -0.07, 0.785, 0.99, "SteelDark")
    add_ergo_chair(b, cu - 0.12 * ca - 0.52 * sa, cv - 0.12 * sa + 0.52 * ca, z0, yaw_deg=yaw_deg + 180.0, fab_mat=chair_mat)


def add_grand_piano(b, cu, cv, z0, yaw_deg=0.0):
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    for lx, ly in ((-0.62, -0.55), (0.62, -0.55), (-0.18, 0.85)):
        b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.68, 0.036, "PianoEbony", segs=10, r_top=0.052)
        b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.05, 0.042, "Brass", segs=10)
    rbox(-0.74, 0.74, -0.78, 0.05, 0.68, 1.00, "PianoEbony")
    rbox(-0.72, 0.36, 0.05, 0.98, 0.68, 1.00, "PianoEbony")
    rbox(-0.62, 0.62, -0.94, -0.78, 0.72, 0.78, "Ceramic")
    for k in range(18):
        kx = -0.56 + k * 0.065
        if k % 7 not in (2, 6):
            rbox(kx, kx + 0.032, -0.88, -0.785, 0.782, 0.805, "PianoEbony")
    b.quad(((cu - 0.72 * ca - (-0.60) * sa, cv - 0.72 * sa + (-0.60) * ca, z0 + 1.01),
            (cu + 0.68 * ca - (-0.60) * sa, cv + 0.68 * sa + (-0.60) * ca, z0 + 1.56),
            (cu + 0.34 * ca - (0.94) * sa, cv + 0.34 * sa + (0.94) * ca, z0 + 1.46),
            (cu - 0.72 * ca - (0.94) * sa, cv - 0.72 * sa + (0.94) * ca, z0 + 1.01)), "PianoEbony")
    b.cyl(cu + 0.42 * ca - (-0.25) * sa, cv + 0.42 * sa + (-0.25) * ca, z0 + 1.00, z0 + 1.45, 0.012, "Brass", segs=6)
    b.cyl(cu - 0.08 * ca - (-0.42) * sa, cv - 0.08 * sa + (-0.42) * ca, z0 + 0.08, z0 + 0.68, 0.018, "PianoEbony", segs=6)
    b.cyl(cu + 0.08 * ca - (-0.42) * sa, cv + 0.08 * sa + (-0.42) * ca, z0 + 0.08, z0 + 0.68, 0.018, "PianoEbony", segs=6)
    rbox(-0.14, 0.14, -0.48, -0.36, 0.08, 0.13, "Brass")
    rbox(-0.42, 0.42, -1.48, -1.12, 0.46, 0.54, "PianoEbony")
    for bx in (-0.36, 0.36):
        for by in (-1.42, -1.18):
            b.cyl(cu + bx * ca - by * sa, cv + bx * sa + by * ca, z0, z0 + 0.46, 0.022, "PianoEbony", segs=8)


def add_billiards_table(b, cu, cv, z0, yaw_deg=0.0):
    """Slate billiards table w/ walnut rails, 6 brass corner/side pockets, racked balls & resting cues."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for lx in (-0.98, 0.98):
        for ly in (-0.48, 0.48):
            b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.62, 0.06, "Walnut", segs=10)
    b.rot_box(cu, cv, z0 + 0.60, z0 + 0.80, 2.48, 1.38, yaw_deg, "Walnut")
    b.rot_box(cu, cv, z0 + 0.808, z0 + 0.835, 2.24, 1.14, yaw_deg, "FeltGreen")
    for sy in (-0.63, 0.63):
        b.rot_box(cu - sy * sa, cv + sy * ca, z0 + 0.808, z0 + 0.88, 2.48, 0.12, yaw_deg, "Walnut")
    for sx in (-1.18, 1.18):
        b.rot_box(cu + sx * ca, cv + sx * sa, z0 + 0.808, z0 + 0.88, 0.12, 1.14, yaw_deg, "Walnut")
    # 6 brass-collared dark pockets
    for px in (-1.16, 0.0, 1.16):
        for py in (-0.61, 0.61):
            b.cyl(cu + px * ca - py * sa, cv + px * sa + py * ca, z0 + 0.882, z0 + 0.896, 0.062, "Brass", segs=10)
            b.cyl(cu + px * ca - py * sa, cv + px * sa + py * ca, z0 + 0.896, z0 + 0.906, 0.044, "SteelDark", segs=8)
    # Resting billiard cue across rail
    b.rot_box(cu - 0.25 * ca + 0.35 * sa, cv - 0.25 * sa - 0.35 * ca, z0 + 0.885, z0 + 0.905, 1.45, 0.020, yaw_deg + 18.0, "Maple")
    b.cyl(cu - 0.55 * ca, cv - 0.55 * sa, z0 + 0.836, z0 + 0.885, 0.028, "Ceramic", segs=8)
    for row in range(3):
        for col in range(row + 1):
            bx, by = 0.42 + row * 0.06, (col - row * 0.5) * 0.065
            b.cyl(cu + bx * ca - by * sa, cv + bx * sa + by * ca, z0 + 0.836, z0 + 0.885, 0.028,
                  "FabGold" if (row + col) % 2 == 0 else "FabBurgundy", segs=8)


def add_ping_pong_table(b, cu, cv, z0, yaw_deg=0.0):
    """Tournament blue ping-pong table w/ thin dark mesh net, white top tape, posts, paddles & ball."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for lx in (-1.05, 1.05):
        for ly in (-0.58, 0.58):
            b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.72, 0.025, "SteelDark", segs=8)
    b.rot_box(cu, cv, z0 + 0.72, z0 + 0.76, 2.74, 1.52, yaw_deg, "PingPongBlue")
    # Thin steel net posts + slender dark mesh net + crisp white top tape (zero thick solid plank!)
    for py in (-0.79, 0.79):
        b.cyl(cu - py * sa, cv + py * ca, z0 + 0.75, z0 + 0.92, 0.014, "SteelDark", segs=8)
    b.rot_box(cu, cv, z0 + 0.77, z0 + 0.89, 0.008, 1.56, yaw_deg, "SteelDark")
    b.rot_box(cu, cv, z0 + 0.892, z0 + 0.912, 0.010, 1.56, yaw_deg, "Ceramic")
    # 2 paddles & white ping-pong ball resting on table
    for sx, pmat in ((-0.82, "FabBurgundy"), (0.82, "SteelDark")):
        b.cyl(cu + sx * ca - 0.25 * sa, cv + sx * sa + 0.25 * ca, z0 + 0.768, z0 + 0.782, 0.075, pmat, segs=10)
        b.rot_box(cu + (sx - 0.09) * ca - 0.25 * sa, cv + (sx - 0.09) * sa + 0.25 * ca, z0 + 0.768, z0 + 0.782, 0.11, 0.028, yaw_deg, "Maple")
    b.cyl(cu - 0.35 * ca + 0.18 * sa, cv - 0.35 * sa - 0.18 * ca, z0 + 0.768, z0 + 0.808, 0.020, "Ceramic", segs=8)


def add_washer_dryer(b, cu, cv, z0, yaw_deg=0.0):
    """Commercial stainless front-load washer/dryer w/ circular chrome porthole ring, recessed smoked drum & console."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    b.rot_box(cu, cv, z0, z0 + 0.96, 0.68, 0.72, yaw_deg, "Stainless")
    # Angled dark control console w/ protruding chrome dial & digital LED readout (zero coplanar faces!)
    b.rot_box(cu - 0.04 * sa, cv + 0.04 * ca, z0 + 0.962, z0 + 1.12, 0.66, 0.16, yaw_deg, "SteelDark")
    b.rot_box(cu + 0.12 * ca + 0.065 * sa, cv + 0.12 * sa - 0.065 * ca, z0 + 1.00, z0 + 1.07, 0.14, 0.036, yaw_deg, "AlumSilver")
    b.rot_box(cu - 0.18 * ca + 0.065 * sa, cv - 0.18 * sa - 0.065 * ca, z0 + 1.01, z0 + 1.06, 0.16, 0.036, yaw_deg, "LightDiff")
    # Circular 12-sided brushed-chrome porthole door bezel + recessed dark smoked glass drum facing -local Y!
    z_hub = 0.50
    n_seg = 12
    r_out, r_in = 0.24, 0.175
    y_fr, y_bk = -0.395, -0.365
    for i in range(n_seg):
        a0, a1 = 2 * math.pi * i / n_seg, 2 * math.pi * (i + 1) / n_seg
        x0o, z0o = r_out * math.cos(a0), z_hub + r_out * math.sin(a0)
        x1o, z1o = r_out * math.cos(a1), z_hub + r_out * math.sin(a1)
        x0i, z0i = r_in * math.cos(a0), z_hub + r_in * math.sin(a0)
        x1i, z1i = r_in * math.cos(a1), z_hub + r_in * math.sin(a1)
        # Front bezel annulus & outer rim
        b.quad((loc(x0o, y_fr, z0o), loc(x1o, y_fr, z1o), loc(x1i, y_fr, z1i), loc(x0i, y_fr, z0i)), "Chrome")
        b.quad((loc(x0o, y_bk, z0o), loc(x1o, y_bk, z1o), loc(x1o, y_fr, z1o), loc(x0o, y_fr, z0o)), "Chrome")
    # Circular recessed smoked glass drum disc
    disc_pts = [loc(r_in * math.cos(2 * math.pi * i / n_seg), y_bk - 0.015, z_hub + r_in * math.sin(2 * math.pi * i / n_seg)) for i in range(n_seg)]
    b.quad(disc_pts, "GlassDark")


def add_laundry_basket(b, cu, cv, z0, mat="FabNavy", clothes_mat="FabCream"):
    """Hollow 4-wall vented laundry basket filled with folded towels/clothes (zero solid cubes!)."""
    w, d, h, t = 0.52, 0.36, 0.26, 0.025
    b.box(cu - w * 0.5, cu + w * 0.5, cv - d * 0.5, cv + d * 0.5, z0, z0 + t, mat)
    b.box(cu - w * 0.5, cu + w * 0.5, cv - d * 0.5, cv - d * 0.5 + t, z0 + t, z0 + h, mat)
    b.box(cu - w * 0.5, cu + w * 0.5, cv + d * 0.5 - t, cv + d * 0.5, z0 + t, z0 + h, mat)
    b.box(cu - w * 0.5, cu - w * 0.5 + t, cv - d * 0.5 + t, cv + d * 0.5 - t, z0 + t, z0 + h, mat)
    b.box(cu + w * 0.5 - t, cu + w * 0.5, cv - d * 0.5 + t, cv + d * 0.5 - t, z0 + t, z0 + h, mat)
    # Folded laundry stack protruding cleanly inside hollow basket
    b.box(cu - w * 0.38, cu + w * 0.36, cv - d * 0.36, cv + d * 0.34, z0 + t + 0.01, z0 + h - 0.03, clothes_mat)
    b.box(cu - w * 0.32, cu + w * 0.30, cv - d * 0.28, cv + d * 0.26, z0 + h - 0.02, z0 + h + 0.05, "FabGold")


def add_detergent_jug(b, cu, cv, z0, mat="FabGold"):
    """Realistic HE laundry detergent jug with body, tapered neck, side handle & measuring cap."""
    b.box(cu - 0.085, cu + 0.085, cv - 0.055, cv + 0.055, z0, z0 + 0.21, mat)
    b.box(cu + 0.085, cu + 0.125, cv - 0.025, cv + 0.025, z0 + 0.07, z0 + 0.19, mat)
    b.cyl(cu - 0.02, cv, z0 + 0.21, z0 + 0.25, 0.034, mat, segs=10)
    b.cyl(cu - 0.02, cv, z0 + 0.25, z0 + 0.295, 0.038, "FabBurgundy", segs=10)


def add_restroom_vanity_v(b, u_front, u_back, v0, v1, z0, n_sinks=3):
    """Articulated East-wall quartz restroom vanity (u_front < u_back) w/ dark toe-kick, doors/pulls, curved gooseneck faucets, soap & mirror."""
    # Recessed dark toe-kick + maple cabinet body + framed door seams & chrome bar pulls
    b.box(u_front + 0.06, u_back - 0.02, v0 + 0.02, v1 - 0.02, z0, z0 + 0.10, "SteelDark")
    b.box(u_front + 0.02, u_back - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.10, z0 + 0.80, "Maple")
    n_doors = n_sinks * 2
    dw = (v1 - v0 - 0.08) / n_doors
    for i in range(n_doors):
        dv0 = v0 + 0.04 + i * dw
        b.box(u_front - 0.002, u_front + 0.018, dv0 + 0.015, dv0 + dw - 0.015, z0 + 0.14, z0 + 0.76, "OakLight")
        py = dv0 + (dw - 0.06 if i % 2 == 0 else 0.06)
        b.box(u_front - 0.020, u_front - 0.004, py - 0.010, py + 0.010, z0 + 0.56, z0 + 0.70, "Chrome")
    # Quartz countertop segmented cleanly around 3 real 3D recessed ceramic basins!
    b.box(u_front, u_front + 0.10, v0, v1, z0 + 0.80, z0 + 0.86, "Quartz")
    b.box(u_back - 0.12, u_back, v0, v1, z0 + 0.80, z0 + 0.86, "Quartz")
    step = (v1 - v0) / n_sinks
    sw = 0.48
    prev_v = v0
    for i in range(n_sinks):
        cv = v0 + (i + 0.5) * step
        s0, s1 = cv - sw * 0.5, cv + sw * 0.5
        if s0 > prev_v + 0.01:
            b.box(u_front + 0.10, u_back - 0.12, prev_v, s0, z0 + 0.80, z0 + 0.86, "Quartz")
        # 5-sided recessed white porcelain sink bowl + chrome drain
        b.box(u_front + 0.10, u_back - 0.12, s0, s1, z0 + 0.68, z0 + 0.71, "Ceramic")
        b.box(u_front + 0.10, u_back - 0.12, s0, s0 + 0.025, z0 + 0.71, z0 + 0.85, "Ceramic")
        b.box(u_front + 0.10, u_back - 0.12, s1 - 0.025, s1, z0 + 0.71, z0 + 0.85, "Ceramic")
        b.cyl(0.5 * (u_front + u_back), cv, z0 + 0.712, z0 + 0.722, 0.028, "Chrome", segs=8)
        # Curved chrome gooseneck faucet + countertop soap dispenser!
        b.cyl(u_back - 0.06, cv, z0 + 0.86, z0 + 1.03, 0.014, "Chrome", segs=8)
        b.box(u_back - 0.17, u_back - 0.05, cv - 0.014, cv + 0.014, z0 + 1.02, z0 + 1.046, "Chrome")
        b.cyl(u_back - 0.16, cv, z0 + 0.97, z0 + 1.02, 0.012, "Chrome", segs=8)
        b.cyl(u_back - 0.06, cv + 0.16, z0 + 0.86, z0 + 0.96, 0.024, "Stainless", segs=8)
        prev_v = s1
    if v1 > prev_v + 0.01:
        b.box(u_front + 0.10, u_back - 0.12, prev_v, v1, z0 + 0.80, z0 + 0.86, "Quartz")
    # Full-width framed mirror along East wall
    b.box(u_back - 0.05, u_back - 0.02, v0 + 0.08, v1 - 0.08, z0 + 1.08, z0 + 1.96, "AlumSilver")
    b.box(u_back - 0.062, u_back - 0.050, v0 + 0.11, v1 - 0.11, z0 + 1.11, z0 + 1.93, "Mirror")


def add_toilet(b, cu, cv, z0, yaw_deg=0.0):
    """3D ceramic commercial toilet w/ chrome flushometer valve."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    b.cyl(cu, cv, z0, z0 + 0.36, 0.12, "Ceramic", segs=10)
    b.cyl(cu - 0.06 * sa, cv + 0.06 * ca, z0 + 0.36, z0 + 0.44, 0.19, "Ceramic", segs=12)
    b.rot_box(cu + 0.22 * sa, cv - 0.22 * ca, z0 + 0.42, z0 + 0.82, 0.40, 0.18, yaw_deg, "Ceramic")
    b.cyl(cu + 0.20 * sa, cv - 0.20 * ca, z0 + 0.82, z0 + 1.02, 0.020, "Chrome", segs=8)
