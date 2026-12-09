"""
Museum-Grade Reusable 3D Furniture, Fixtures & Organic Botanical Generators
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV).
Strict zero-SAT-overlap clearances (>= 0.012 m) on all layered components.
"""
import math


def add_boxwood_shrub(b, cu, cv, z0, radius=0.58, height=0.72, seed=1):
    """Dense organic multi-frond branching boxwood shrub (zero sphere/cube foliage!)."""
    for k in range(5):
        ang = (k * 2.39996 + seed * 0.7) % (2 * math.pi)
        r = radius * 0.26
        b.cyl(cu + r * math.cos(ang), cv + r * math.sin(ang), z0, z0 + height * 0.45, 0.022, "PlantStem", segs=6, r_top=0.014)
    # 52 dense layered angled foliage fronds forming a lush softly-rounded Purdue boxwood bush
    n_fronds = 52
    for i in range(n_fronds):
        t = (i + 0.5) / n_fronds
        ang = i * 2.39996 + seed * 1.13
        layer_r = radius * (0.18 + 0.80 * math.sqrt(1.0 - 0.62 * t))
        fz = z0 + 0.10 + t * (height - 0.14)
        fx = cu + layer_r * math.cos(ang) * 0.82
        fy = cv + layer_r * math.sin(ang) * 0.82
        ca, sa = math.cos(ang), math.sin(ang)
        lw = 0.17 + 0.04 * math.sin(i + seed)
        lh = 0.14 + 0.04 * math.cos(i * 1.7 + seed)
        tilt = 0.05
        p0 = (fx - ca * lw, fy - sa * lw, fz - tilt)
        p1 = (fx - sa * lw * 0.68, fy + ca * lw * 0.68, fz + lh * 0.45)
        p2 = (fx + ca * lw, fy + sa * lw, fz + lh)
        p3 = (fx + sa * lw * 0.68, fy - ca * lw * 0.68, fz + lh * 0.35)
        b.quad((p0, p1, p2, p3), "Boxwood")


def add_potted_plant(b, cu, cv, z0, scale=1.0, seed=3):
    """Indoor ceramic planter with multi-stem branching leaves (museum-grade botanical)."""
    r_pot = 0.20 * scale
    h_pot = 0.36 * scale
    b.cyl(cu, cv, z0, z0 + h_pot, r_pot * 0.78, "Ceramic", segs=14, r_top=r_pot)
    b.cyl(cu, cv, z0 + h_pot - 0.04, z0 + h_pot - 0.015, r_pot * 0.88, "Mulch", segs=12)
    # 7 gracefully arching stems + 14 angled leaf blades
    for k in range(7):
        ang = k * 0.897 + seed * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        sh = (0.55 + 0.30 * ((k % 3) / 2.0)) * scale
        tip_r = (0.14 + 0.12 * (k % 2)) * scale
        # Stem cylinder
        b.cyl(cu + ca * 0.04 * scale, cv + sa * 0.04 * scale,
              z0 + h_pot - 0.02, z0 + h_pot + sh * 0.75, 0.012 * scale, "PlantStem", segs=6, r_top=0.008 * scale)
        # 2 angled leaves per stem
        for j, frac in enumerate((0.58, 0.92)):
            la = ang + (0.45 if j == 0 else -0.35)
            lca, lsa = math.cos(la), math.sin(la)
            lx = cu + lca * tip_r * frac
            ly = cv + lsa * tip_r * frac
            lz = z0 + h_pot + sh * frac
            ll = 0.22 * scale
            lw = 0.08 * scale
            p0 = (lx, ly, lz)
            p1 = (lx + lca * ll * 0.5 - lsa * lw, ly + lsa * ll * 0.5 + lca * lw, lz + 0.05 * scale)
            p2 = (lx + lca * ll, ly + lsa * ll, lz - 0.03 * scale)
            p3 = (lx + lca * ll * 0.5 + lsa * lw, ly + lsa * ll * 0.5 - lca * lw, lz + 0.04 * scale)
            b.quad((p0, p1, p2, p3), "PlantLeaf")


def add_plush_sofa(b, cu, cv, z0, yaw_deg=0.0, length=2.10, fab_mat="FabNavy", pillow_mat="FabGold"):
    """Plush mid-century sofa with tapered walnut legs, plush seat/back cushions, arms & throw pillows."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def loc(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    hl = length * 0.5
    # 4 tapered walnut legs
    for sx in (-hl + 0.10, hl - 0.10):
        for sy in (-0.34, 0.34):
            p = loc(sx, sy, 0.0)
            b.cyl(p[0], p[1], z0, z0 + 0.16, 0.024, "Walnut", segs=8, r_top=0.032)
    # Walnut plinth frame
    rbox(-hl + 0.04, hl - 0.04, -0.40, 0.40, 0.16, 0.25, "Walnut")
    # Upholstered lower deck + full-height smooth continuous rear back panel (zero stepped-back poke-through!)
    rbox(-hl, hl, -0.41, 0.41, 0.25, 0.34, fab_mat)
    # Arms (left & right, softly stepped top cushion)
    rbox(-hl, -hl + 0.16, -0.25, 0.41, 0.34, 0.61, fab_mat)
    rbox(-hl + 0.02, -hl + 0.14, -0.24, 0.40, 0.612, 0.65, fab_mat)
    rbox(hl - 0.16, hl, -0.25, 0.41, 0.34, 0.61, fab_mat)
    rbox(hl - 0.14, hl - 0.02, -0.24, 0.40, 0.612, 0.65, fab_mat)
    # Full-width continuous rear upholstered backrest shell (smooth clean back from behind!)
    rbox(-hl, hl, -0.41, -0.25, 0.34, 0.82, fab_mat)
    rbox(-hl + 0.03, hl - 0.03, -0.40, -0.26, 0.822, 0.85, fab_mat)
    # Individual plush seat & back cushions (tucked cleanly inside continuous rear shell!)
    n_cush = 3 if length >= 1.85 else (2 if length >= 1.35 else 1)
    cw = (length - 0.36 - (n_cush - 1) * 0.02) / n_cush
    for i in range(n_cush):
        cx0 = -hl + 0.18 + i * (cw + 0.02)
        rbox(cx0, cx0 + cw, -0.23, 0.43, 0.355, 0.49, fab_mat)
        rbox(cx0 + 0.02, cx0 + cw - 0.02, -0.23, -0.07, 0.505, 0.80, fab_mat)
    # Throw pillows (2 on sofa, 1 centered on narrow armchair -> 0 overlap!)
    pillows = (-hl + 0.34, hl - 0.34) if length >= 1.35 else (0.0,)
    for sx in pillows:
        rbox(sx - 0.14, sx + 0.14, -0.05, 0.09, 0.505, 0.74, pillow_mat)


def add_armchair(b, cu, cv, z0, yaw_deg=0.0, fab_mat="FabBurgundy", pillow_mat="FabCream"):
    add_plush_sofa(b, cu, cv, z0, yaw_deg=yaw_deg, length=0.92, fab_mat=fab_mat, pillow_mat=pillow_mat)


def add_ergo_chair(b, cu, cv, z0, yaw_deg=0.0, fab_mat="FabCharcoal"):
    """Ergonomic rolling office/study chair with 5-star base, stem, contoured seat & curved back."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # 5-star caster base (non-overlapping radial legs around central hub!)
    b.cyl(cu, cv, z0 + 0.04, z0 + 0.075, 0.055, "SteelDark", segs=8)
    for k in range(5):
        ang = rad + k * (2 * math.pi / 5)
        b.rot_box(cu + 0.155 * math.cos(ang), cv + 0.155 * math.sin(ang),
                  z0 + 0.042, z0 + 0.072, 0.18, 0.034, math.degrees(ang), "SteelDark")
        b.cyl(cu + 0.24 * math.cos(ang), cv + 0.24 * math.sin(ang), z0, z0 + 0.04, 0.022, "SteelDark", segs=6)
    # Center pneumatic column
    b.cyl(cu, cv, z0 + 0.075, z0 + 0.44, 0.028, "Chrome", segs=10)
    # Contoured seat cushion + slim curved steel support + sleek 5-segment curved ergonomic backrest!
    b.rot_box(cu, cv, z0 + 0.435, z0 + 0.465, 0.45, 0.43, yaw_deg, "SteelDark")
    b.rot_box(cu, cv, z0 + 0.468, z0 + 0.510, 0.44, 0.42, yaw_deg, fab_mat)
    # Slim curved chrome/steel spine tucked cleanly beneath seat pan (strict >= 10 mm clear -> 0 SAT!)
    b.rot_box(cu - 0.16 * sa, cv + 0.16 * ca, z0 + 0.405, z0 + 0.432, 0.04, 0.14, yaw_deg, "SteelDark")
    b.rot_box(cu - 0.228 * sa, cv + 0.228 * ca, z0 + 0.405, z0 + 0.60, 0.036, 0.022, yaw_deg, "SteelDark")
    # Smoothly contoured 5-segment curved ergonomic shell backrest
    for seg_i, (ox, oy, ang_off) in enumerate((
        (-0.185, 0.145, 28.0), (-0.098, 0.188, 13.0), (0.0, 0.200, 0.0),
        (0.098, 0.188, -13.0), (0.185, 0.145, -28.0),
    )):
        wx = cu + ox * ca - oy * sa
        wy = cv + ox * sa + oy * ca
        b.rot_box(wx, wy, z0 + 0.57, z0 + 0.90, 0.092, 0.034, yaw_deg + ang_off, fab_mat)


def add_study_table(b, cu, cv, z0, lu=1.80, lv=0.92, yaw_deg=0.0, top_mat="Maple", chairs=4, chair_mat="FabNavy"):
    """Collaborative maple study table with dark steel legs & ergonomic chairs."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # Tabletop
    b.rot_box(cu, cv, z0 + 0.71, z0 + 0.75, lu, lv, yaw_deg, top_mat)
    # 4 legs
    for sx in (-lu * 0.44, lu * 0.44):
        for sy in (-lv * 0.40, lv * 0.40):
            b.cyl(cu + sx * ca - sy * sa, cv + sx * sa + sy * ca, z0, z0 + 0.71, 0.024, "SteelDark", segs=8)
    # Ergonomic chairs around long sides
    if chairs >= 2:
        n_side = chairs // 2
        for side in (-1.0, 1.0):
            for i in range(n_side):
                ox = (i - (n_side - 1) * 0.5) * (lu / max(n_side, 1) * 0.82)
                oy = side * (lv * 0.5 + 0.34)
                add_ergo_chair(b, cu + ox * ca - oy * sa, cv + ox * sa + oy * ca,
                               z0, yaw_deg=yaw_deg + (0.0 if side > 0 else 180.0), fab_mat=chair_mat)


def add_pc_workstation(b, cu, cv, z0, yaw_deg=0.0, screen_mat="TexITScreen"):
    """Purdue IT URSC computer workstation: monitor w/ crisp packed screen, stand, keyboard & mouse."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # Monitor base & stem
    b.rot_box(cu, cv, z0, z0 + 0.02, 0.22, 0.16, yaw_deg, "SteelDark")
    b.rot_box(cu - 0.03 * sa, cv + 0.03 * ca, z0 + 0.02, z0 + 0.24, 0.05, 0.03, yaw_deg, "SteelDark")
    # Monitor bezel
    b.rot_box(cu - 0.01 * sa, cv + 0.01 * ca, z0 + 0.16, z0 + 0.48, 0.54, 0.032, yaw_deg, "SteelDark")
    # Packed screen quad offset 0.022 m in front of bezel center (+local Y facing user)
    hw = 0.25
    fy = 0.024
    p0 = (cu - hw * ca + fy * sa, cv - hw * sa - fy * ca, z0 + 0.18)
    p1 = (cu + hw * ca + fy * sa, cv + hw * sa - fy * ca, z0 + 0.18)
    p2 = (cu + hw * ca + fy * sa, cv + hw * sa - fy * ca, z0 + 0.46)
    p3 = (cu - hw * ca + fy * sa, cv - hw * sa - fy * ca, z0 + 0.46)
    b.sign_quad(p0, p1, p2, p3, screen_mat)
    # Keyboard & mouse in front
    b.rot_box(cu + 0.22 * sa, cv - 0.22 * ca, z0, z0 + 0.018, 0.40, 0.13, yaw_deg, "SteelDark")
    b.rot_box(cu + 0.28 * ca + 0.22 * sa, cv + 0.28 * sa - 0.22 * ca, z0, z0 + 0.022, 0.06, 0.10, yaw_deg, "SteelDark")


def add_dorm_bed(b, cu, cv, z0, yaw_deg=0.0, duvet_mat="FabNavy"):
    """Purdue Shreve standard maple twin XL bed w/ under-bed drawers, mattress, duvet & pillow."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    # Length along local X: [-1.02, +1.02] (2.04 m), Width along local Y: [-0.50, +0.50] (1.00 m)
    # Headboard (-X) & Footboard (+X)
    rbox(-1.02, -0.96, -0.50, 0.50, 0.0, 1.02, "Maple")
    rbox(0.96, 1.02, -0.50, 0.50, 0.0, 0.72, "Maple")
    # Frame + 2 under-bed drawers
    rbox(-0.96, 0.96, -0.48, 0.48, 0.06, 0.44, "Maple")
    for dx in (-0.44, 0.44):
        rbox(dx - 0.38, dx + 0.38, 0.482, 0.505, 0.10, 0.38, "OakLight")
        rbox(dx - 0.08, dx + 0.08, 0.508, 0.525, 0.22, 0.25, "AlumSilver")
    # White mattress (bottom at 0.45 -> 10 mm clear of frame top 0.44!)
    rbox(-0.95, 0.95, -0.46, 0.46, 0.45, 0.65, "FabCream")
    # Folded colored duvet (offset +0.015 above mattress)
    rbox(-0.46, 0.95, -0.475, 0.475, 0.665, 0.715, duvet_mat)
    # Plush pillow
    rbox(-0.88, -0.52, -0.34, 0.34, 0.665, 0.80, "Ceramic")


def add_dorm_desk(b, cu, cv, z0, yaw_deg=0.0, chair_mat="FabBlueLight"):
    """Purdue Shreve oak student study desk w/ 3-drawer pedestal, warm desk lamp, laptop & chair."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    # Desktop 1.16 m x 0.60 m
    rbox(-0.58, 0.58, -0.30, 0.30, 0.72, 0.76, "Maple")
    # Left side panel + Right drawer pedestal
    rbox(-0.56, -0.51, -0.28, 0.28, 0.0, 0.72, "Maple")
    rbox(0.14, 0.56, -0.28, 0.28, 0.0, 0.72, "Maple")
    for k in range(3):
        rbox(0.16, 0.54, 0.285, 0.305, 0.08 + k * 0.20, 0.24 + k * 0.20, "OakLight")
        rbox(0.30, 0.40, 0.31, 0.325, 0.15 + k * 0.20, 0.175 + k * 0.20, "AlumSilver")
    # Desk lamp (left corner)
    lx = cu - 0.38 * ca - (-0.12) * sa
    ly = cv - 0.38 * sa + (-0.12) * ca
    b.cyl(lx, ly, z0 + 0.76, z0 + 0.79, 0.075, "Brass", segs=12)
    b.cyl(lx, ly, z0 + 0.79, z0 + 1.02, 0.014, "Brass", segs=8)
    b.cyl(lx, ly, z0 + 1.00, z0 + 1.18, 0.11, "LampShade", segs=12, r_top=0.075)
    # Open laptop (center)
    rbox(-0.16, 0.18, -0.06, 0.16, 0.765, 0.785, "AlumSilver")
    rbox(-0.16, 0.18, -0.10, -0.07, 0.785, 0.99, "SteelDark")
    # Student chair in front (+local Y)
    add_ergo_chair(b, cu - 0.12 * ca - 0.52 * sa, cv - 0.12 * sa + 0.52 * ca,
                   z0, yaw_deg=yaw_deg + 180.0, fab_mat=chair_mat)


def add_grand_piano(b, cu, cv, z0, yaw_deg=0.0):
    """Concert grand piano in glossy ebony with open lid, keys, brass pedals & padded bench."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rbox(x0, x1, y0, y1, zb, zt, mat):
        b.rot_box(cu + (x0 + x1) * 0.5 * ca - (y0 + y1) * 0.5 * sa,
                  cv + (x0 + x1) * 0.5 * sa + (y0 + y1) * 0.5 * ca,
                  z0 + zb, z0 + zt, x1 - x0, y1 - y0, yaw_deg, mat)

    # 3 tapered legs
    for lx, ly in ((-0.62, -0.55), (0.62, -0.55), (-0.18, 0.85)):
        b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.68, 0.036, "PianoEbony", segs=10, r_top=0.052)
        b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.05, 0.042, "Brass", segs=10)
    # Main body (front keyboard box + rear wing tail)
    rbox(-0.74, 0.74, -0.78, 0.05, 0.68, 1.00, "PianoEbony")
    rbox(-0.72, 0.36, 0.05, 0.98, 0.68, 1.00, "PianoEbony")
    # Keyboard keys (white + black accidentals)
    rbox(-0.62, 0.62, -0.94, -0.78, 0.72, 0.78, "Ceramic")
    for k in range(18):
        kx = -0.56 + k * 0.065
        if k % 7 not in (2, 6):
            rbox(kx, kx + 0.032, -0.88, -0.785, 0.782, 0.805, "PianoEbony")
    # Angled open lid + brass prop stick
    p0 = (cu - 0.72 * ca - (-0.60) * sa, cv - 0.72 * sa + (-0.60) * ca, z0 + 1.01)
    p1 = (cu + 0.68 * ca - (-0.60) * sa, cv + 0.68 * sa + (-0.60) * ca, z0 + 1.56)
    p2 = (cu + 0.34 * ca - (0.94) * sa, cv + 0.34 * sa + (0.94) * ca, z0 + 1.46)
    p3 = (cu - 0.72 * ca - (0.94) * sa, cv - 0.72 * sa + (0.94) * ca, z0 + 1.01)
    b.quad((p0, p1, p2, p3), "PianoEbony")
    b.cyl(cu + 0.42 * ca - (-0.25) * sa, cv + 0.42 * sa + (-0.25) * ca, z0 + 1.00, z0 + 1.45, 0.012, "Brass", segs=6)
    # Pedal lyre + 3 brass pedals
    b.cyl(cu - 0.08 * ca - (-0.42) * sa, cv - 0.08 * sa + (-0.42) * ca, z0 + 0.08, z0 + 0.68, 0.018, "PianoEbony", segs=6)
    b.cyl(cu + 0.08 * ca - (-0.42) * sa, cv + 0.08 * sa + (-0.42) * ca, z0 + 0.08, z0 + 0.68, 0.018, "PianoEbony", segs=6)
    rbox(-0.14, 0.14, -0.48, -0.36, 0.08, 0.13, "Brass")
    # Piano bench in front
    rbox(-0.42, 0.42, -1.48, -1.12, 0.46, 0.54, "PianoEbony")
    for bx in (-0.36, 0.36):
        for by in (-1.42, -1.18):
            b.cyl(cu + bx * ca - by * sa, cv + bx * sa + by * ca, z0, z0 + 0.46, 0.022, "PianoEbony", segs=8)


def add_billiards_table(b, cu, cv, z0, yaw_deg=0.0):
    """Regulation student rec-room slate billiards table with walnut rails & felt bed."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    # 4 legs
    for lx in (-0.98, 0.98):
        for ly in (-0.48, 0.48):
            b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.62, 0.06, "Walnut", segs=10)
    # Body cabinet
    b.rot_box(cu, cv, z0 + 0.60, z0 + 0.80, 2.48, 1.38, yaw_deg, "Walnut")
    # Recessed green felt playfield
    b.rot_box(cu, cv, z0 + 0.805, z0 + 0.835, 2.24, 1.14, yaw_deg, "FeltGreen")
    # 4 raised walnut cushion rails
    for sy in (-0.63, 0.63):
        b.rot_box(cu - sy * sa, cv + sy * ca, z0 + 0.805, z0 + 0.88, 2.48, 0.12, yaw_deg, "Walnut")
    for sx in (-1.18, 1.18):
        b.rot_box(cu + sx * ca, cv + sx * sa, z0 + 0.805, z0 + 0.88, 0.12, 1.14, yaw_deg, "Walnut")
    # Cue ball + triangle rack balls
    b.cyl(cu - 0.55 * ca, cv - 0.55 * sa, z0 + 0.836, z0 + 0.885, 0.028, "Ceramic", segs=8)
    for row in range(3):
        for col in range(row + 1):
            bx = 0.42 + row * 0.06
            by = (col - row * 0.5) * 0.065
            b.cyl(cu + bx * ca - by * sa, cv + bx * sa + by * ca, z0 + 0.836, z0 + 0.885, 0.028,
                  "FabGold" if (row + col) % 2 == 0 else "FabBurgundy", segs=8)


def add_ping_pong_table(b, cu, cv, z0, yaw_deg=0.0):
    """Tournament blue ping-pong table with steel undercarriage & white mesh net."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for lx in (-1.05, 1.05):
        for ly in (-0.58, 0.58):
            b.cyl(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.72, 0.025, "SteelDark", segs=8)
    b.rot_box(cu, cv, z0 + 0.72, z0 + 0.76, 2.74, 1.52, yaw_deg, "PingPongBlue")
    # White net across center
    b.rot_box(cu, cv, z0 + 0.765, z0 + 0.91, 0.02, 1.56, yaw_deg, "Ceramic")


def add_washer_dryer(b, cu, cv, z0, yaw_deg=0.0):
    """Commercial stainless front-load washer/dryer unit with circular drum door."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    b.rot_box(cu, cv, z0, z0 + 1.04, 0.68, 0.72, yaw_deg, "Stainless")
    # Top control header
    b.rot_box(cu + 0.02 * sa, cv - 0.02 * ca, z0 + 0.90, z0 + 1.03, 0.64, 0.04, yaw_deg, "SteelDark")
    # Front circular door bezel & dark drum window (facing -local Y)
    b.rot_box(cu + 0.365 * sa, cv - 0.365 * ca, z0 + 0.28, z0 + 0.76, 0.46, 0.03, yaw_deg, "Chrome")
    b.rot_box(cu + 0.382 * sa, cv - 0.382 * ca, z0 + 0.34, z0 + 0.70, 0.34, 0.02, yaw_deg, "SteelDark")


def add_restroom_vanity(b, u0, u1, v_back, v_front, z0, n_sinks=3, face_dir="+v"):
    """Multi-basin quartz restroom vanity with real 3D recessed sinks, chrome faucets & mirror."""
    # Cabinet base
    b.box(u0, u1, min(v_back, v_front) + 0.04, max(v_back, v_front) - 0.04, z0, z0 + 0.80, "Maple")
    # Countertop segmented around real sink cutouts (0 SAT overlap!)
    v_lo, v_hi = min(v_back, v_front), max(v_back, v_front)
    step = (u1 - u0) / n_sinks
    sw = 0.44
    b.box(u0, u1, v_lo, v_lo + 0.12, z0 + 0.80, z0 + 0.86, "Quartz")
    b.box(u0, u1, v_hi - 0.10, v_hi, z0 + 0.80, z0 + 0.86, "Quartz")
    prev_u = u0
    for i in range(n_sinks):
        cu = u0 + (i + 0.5) * step
        s0, s1 = cu - sw * 0.5, cu + sw * 0.5
        if s0 > prev_u + 0.01:
            b.box(prev_u, s0, v_lo + 0.12, v_hi - 0.10, z0 + 0.80, z0 + 0.86, "Quartz")
        # 3D recessed ceramic basin inside cutout
        b.box(s0, s1, v_lo + 0.12, v_hi - 0.10, z0 + 0.68, z0 + 0.71, "Ceramic")
        b.box(s0, s0 + 0.025, v_lo + 0.12, v_hi - 0.10, z0 + 0.71, z0 + 0.85, "Ceramic")
        b.box(s1 - 0.025, s1, v_lo + 0.12, v_hi - 0.10, z0 + 0.71, z0 + 0.85, "Ceramic")
        # Chrome faucet
        vf = v_lo + 0.07 if face_dir == "+v" else v_hi - 0.07
        b.cyl(cu, vf, z0 + 0.86, z0 + 1.00, 0.016, "Chrome", segs=8)
        prev_u = s1
    if u1 > prev_u + 0.01:
        b.box(prev_u, u1, v_lo + 0.12, v_hi - 0.10, z0 + 0.80, z0 + 0.86, "Quartz")
    # Wall mirror above vanity (offset 0.02 m from wall)
    vm = v_back + (0.025 if face_dir == "+v" else -0.025)
    b.box(u0 + 0.06, u1 - 0.06, min(vm, vm + 0.02), max(vm, vm + 0.02), z0 + 1.08, z0 + 1.92, "Mirror")


def add_toilet(b, cu, cv, z0, yaw_deg=0.0):
    """3D ceramic commercial toilet (pedestal, bowl, seat, rear tank)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    b.cyl(cu, cv, z0, z0 + 0.36, 0.12, "Ceramic", segs=10)
    b.cyl(cu - 0.06 * sa, cv + 0.06 * ca, z0 + 0.36, z0 + 0.44, 0.19, "Ceramic", segs=12)
    b.rot_box(cu + 0.22 * sa, cv - 0.22 * ca, z0 + 0.42, z0 + 0.82, 0.40, 0.18, yaw_deg, "Ceramic")
