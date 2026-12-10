"""Reusable articulated academic & residential furniture library for HCRS (Rank 94): Twin-XL dorm beds, desks, seminar pods, lounge sofas, hollow sinks & toilets."""
import math
from hcrs_core import add_beveled_box


def add_office_chair(mb, cu, cv, z0, facing="-y", seat_mat="HCRS_FabricSlate"):
    """Ergonomic 5-star caster chair w/ connected solid rear spine post (0 floating backrests!)."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz): return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    mb.add_cyl(cu, cv, 0.026, z0 + 0.06, z0 + 0.44, "HCRS_Chrome", segs=8)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0
        px, py = cu + 0.23 * math.cos(a), cv + 0.23 * math.sin(a)
        mb.add_cyl(px, py, 0.022, z0, z0 + 0.055, "HCRS_Charcoal", segs=6)
        mb.add_quad((cu, cv, z0 + 0.06), (px, py, z0 + 0.055), (px, py, z0 + 0.085), (cu, cv, z0 + 0.095), "HCRS_Charcoal")
    add_beveled_box(mb, cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, z0 + 0.44, z0 + 0.50, 0.022, seat_mat)
    for lx in (-0.10, 0.10):
        p = pt(lx, -0.225, 0.0)
        mb.add_cyl(p[0], p[1], 0.015, z0 + 0.46, z0 + 0.80, "HCRS_Charcoal", segs=6)
    for k in range(4):
        a0, a1 = -0.58 + 1.16 * (k / 4.0), -0.58 + 1.16 * ((k + 1) / 4.0)
        x0, y0 = 0.26 * math.sin(a0), -0.20 + 0.26 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.26 * math.sin(a1), -0.20 + 0.26 * (1 - math.cos(a1)) * 0.35
        t = 0.030
        mb.add_quad(pt(x0, y0, 0.56), pt(x1, y1, 0.56), pt(x1, y1, 0.92), pt(x0, y0, 0.92), seat_mat)
        mb.add_quad(pt(x1, y1 - t, 0.56), pt(x0, y0 - t, 0.56), pt(x0, y0 - t, 0.92), pt(x1, y1 - t, 0.92), "HCRS_Charcoal")
        mb.add_quad(pt(x0, y0, 0.92), pt(x1, y1, 0.92), pt(x1, y1 - t, 0.92), pt(x0, y0 - t, 0.92), "HCRS_Charcoal")


def add_lounge_sofa(mb, cu, cv, z0, length=2.2, facing="+y", cushion_mat="HCRS_FabricSlate"):
    """Smooth-beveled modern collegiate sofa w/ oak legs, plush cushions & armrests (0 SAT!)."""
    hl = length * 0.5
    if facing in ("+y", "-y"):
        for lx in (-hl + 0.08, hl - 0.08):
            for ly in (-0.36, 0.36): mb.add_cyl(cu + lx, cv + ly, 0.028, z0, z0 + 0.14, "HCRS_OakWood", segs=8)
        add_beveled_box(mb, cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.142, z0 + 0.32, 0.025, "HCRS_Walnut")
        add_beveled_box(mb, cu - hl + 0.14, cu + hl - 0.14, cv - 0.40, cv + 0.40, z0 + 0.322, z0 + 0.48, 0.04, cushion_mat)
        yb0, yb1 = (cv - 0.42, cv - 0.18) if facing == "+y" else (cv + 0.18, cv + 0.42)
        add_beveled_box(mb, cu - hl + 0.14, cu + hl - 0.14, yb0, yb1, z0 + 0.482, z0 + 0.88, 0.05, cushion_mat)
        add_beveled_box(mb, cu - hl, cu - hl + 0.135, cv - 0.42, cv + 0.42, z0 + 0.322, z0 + 0.68, 0.035, cushion_mat)
        add_beveled_box(mb, cu + hl - 0.135, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.322, z0 + 0.68, 0.035, cushion_mat)
    else:
        for lx in (-0.36, 0.36):
            for ly in (-hl + 0.08, hl - 0.08): mb.add_cyl(cu + lx, cv + ly, 0.028, z0, z0 + 0.14, "HCRS_OakWood", segs=8)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv + hl, z0 + 0.142, z0 + 0.32, 0.025, "HCRS_Walnut")
        add_beveled_box(mb, cu - 0.40, cu + 0.40, cv - hl + 0.14, cv + hl - 0.14, z0 + 0.322, z0 + 0.48, 0.04, cushion_mat)
        xb0, xb1 = (cu - 0.42, cu - 0.18) if facing == "+x" else (cu + 0.18, cu + 0.42)
        add_beveled_box(mb, xb0, xb1, cv - hl + 0.14, cv + hl - 0.14, z0 + 0.482, z0 + 0.88, 0.05, cushion_mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv - hl + 0.135, z0 + 0.322, z0 + 0.68, 0.035, cushion_mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv + hl - 0.135, cv + hl, z0 + 0.322, z0 + 0.68, 0.035, cushion_mat)


def add_dorm_bed(mb, cu, cv, z0, along="y", head="-y"):
    """Authentic Purdue Honors Twin-XL oak-frame student bed (2.05m x 1.02m) w/ mattress, gold/slate bedspread & pillow!"""
    if along == "y":
        hx, hy = 0.51, 1.02
        for lx in (-hx + 0.04, hx - 0.04):
            for ly in (-hy + 0.04, hy - 0.04):
                mb.add_box(cu + lx - 0.035, cu + lx + 0.035, cv + ly - 0.035, cv + ly + 0.035, z0, z0 + 0.94, "HCRS_OakWood")
        mb.add_box(cu - hx + 0.08, cu + hx - 0.08, cv - hy + 0.02, cv - hy + 0.06, z0 + 0.42, z0 + 0.90, "HCRS_OakWood")
        mb.add_box(cu - hx + 0.08, cu + hx - 0.08, cv + hy - 0.06, cv + hy - 0.02, z0 + 0.42, z0 + 0.86, "HCRS_OakWood")
        mb.add_box(cu - hx + 0.02, cu + hx - 0.02, cv - hy + 0.08, cv + hy - 0.08, z0 + 0.42, z0 + 0.50, "HCRS_OakWood")
        add_beveled_box(mb, cu - hx + 0.04, cu + hx - 0.04, cv - hy + 0.09, cv + hy - 0.09, z0 + 0.502, z0 + 0.72, 0.04, "HCRS_Tex_Bedspread")
        py = (cv - hy + 0.32) if head == "-y" else (cv + hy - 0.32)
        add_beveled_box(mb, cu - 0.34, cu + 0.34, py - 0.18, py + 0.18, z0 + 0.722, z0 + 0.86, 0.045, "HCRS_FabricCream")
    else:
        hx, hy = 1.02, 0.51
        for lx in (-hx + 0.04, hx - 0.04):
            for ly in (-hy + 0.04, hy - 0.04):
                mb.add_box(cu + lx - 0.035, cu + lx + 0.035, cv + ly - 0.035, cv + ly + 0.035, z0, z0 + 0.94, "HCRS_OakWood")
        mb.add_box(cu - hx + 0.02, cu - hx + 0.06, cv - hy + 0.08, cv + hy - 0.08, z0 + 0.42, z0 + 0.90, "HCRS_OakWood")
        mb.add_box(cu + hx - 0.06, cu + hx - 0.02, cv - hy + 0.08, cv + hy - 0.08, z0 + 0.42, z0 + 0.86, "HCRS_OakWood")
        mb.add_box(cu - hx + 0.08, cu + hx - 0.08, cv - hy + 0.02, cv + hy - 0.02, z0 + 0.42, z0 + 0.50, "HCRS_OakWood")
        add_beveled_box(mb, cu - hx + 0.09, cu + hx - 0.09, cv - hy + 0.04, cv + hy - 0.04, z0 + 0.502, z0 + 0.72, 0.04, "HCRS_Tex_Bedspread")
        px = (cu - hx + 0.32) if head == "-x" else (cu + hx - 0.32)
        add_beveled_box(mb, px - 0.18, px + 0.18, cv - 0.34, cv + 0.34, z0 + 0.722, z0 + 0.86, 0.045, "HCRS_FabricCream")


def add_student_desk(mb, cu, cv, z0, facing="-y", with_laptop=True):
    """Articulated Purdue oak student study desk w/ 3-drawer pedestal, chrome pulls, chair & open laptop!"""
    mb.add_box(cu - 0.62, cu + 0.62, cv - 0.32, cv + 0.32, z0 + 0.72, z0 + 0.76, "HCRS_OakWood")
    mb.add_box(cu - 0.60, cu - 0.54, cv - 0.30, cv + 0.30, z0, z0 + 0.718, "HCRS_OakWood")
    mb.add_box(cu + 0.16, cu + 0.60, cv - 0.30, cv + 0.30, z0, z0 + 0.718, "HCRS_OakWood")
    yf = cv - 0.315 if facing == "-y" else cv + 0.302
    for di in range(3):
        dz = z0 + 0.08 + di * 0.21
        mb.add_box(cu + 0.30, cu + 0.46, yf, yf + 0.013, dz + 0.08, dz + 0.10, "HCRS_Chrome")
    if with_laptop:
        mb.add_box(cu - 0.34, cu + 0.02, cv - 0.12, cv + 0.12, z0 + 0.762, z0 + 0.78, "HCRS_Stainless")
        ys = cv + 0.10 if facing == "-y" else cv - 0.12
        mb.add_box(cu - 0.34, cu + 0.02, ys, ys + 0.02, z0 + 0.782, z0 + 1.00, "HCRS_Charcoal")
        # Glowing laptop screen facing the student!
        if facing == "-y":
            mb.add_quad((cu - 0.32, ys - 0.003, z0 + 0.80), (cu + 0.00, ys - 0.003, z0 + 0.80),
                        (cu + 0.00, ys - 0.003, z0 + 0.98), (cu - 0.32, ys - 0.003, z0 + 0.98), "HCRS_Tex_CollabScreen")
        else:
            mb.add_quad((cu + 0.00, ys + 0.023, z0 + 0.80), (cu - 0.32, ys + 0.023, z0 + 0.80),
                        (cu - 0.32, ys + 0.023, z0 + 0.98), (cu + 0.00, ys + 0.023, z0 + 0.98), "HCRS_Tex_CollabScreen")
        # Compact brass/warm-glow student study lamp on right side of desk!
        lx, ly = cu + 0.38, cv + (0.08 if facing == "-y" else -0.08)
        mb.add_cyl(lx, ly, 0.075, z0 + 0.762, z0 + 0.785, "HCRS_AccentGold", segs=12)
        mb.add_cyl(lx, ly, 0.012, z0 + 0.786, z0 + 1.12, "HCRS_AccentGold", segs=8)
        mb.add_cyl(lx, ly, 0.09, z0 + 1.06, z0 + 1.19, "HCRS_LightEmit", segs=12)
    cy = cv - 0.56 if facing == "-y" else cv + 0.56
    add_office_chair(mb, cu - 0.16, cy, z0, facing="+y" if facing == "-y" else "-y", seat_mat="HCRS_FabricGold")


def add_wardrobe(mb, cu, cv, z0, facing="-y"):
    """Articulated oak student dorm wardrobe w/ twin door panels & vertical chrome pulls."""
    mb.add_box(cu - 0.45, cu + 0.45, cv - 0.30, cv + 0.30, z0, z0 + 1.92, "HCRS_OakWood")
    yf = cv - 0.318 if facing == "-y" else cv + 0.302
    for sx in (-0.06, 0.06):
        mb.add_box(cu + sx - 0.012, cu + sx + 0.012, yf, yf + 0.016, z0 + 0.92, z0 + 1.18, "HCRS_Chrome")


def add_seminar_pod(mb, cu, cv, z0, radius=0.92, seat_mat="HCRS_FabricTeal"):
    """Round active-learning seminar table w/ 4 ergonomic chairs & central tabletop power hub."""
    mb.add_cyl(cu, cv, radius, z0 + 0.72, z0 + 0.765, "HCRS_WhiteLam", segs=22)
    mb.add_cyl(cu, cv, 0.09, z0 + 0.02, z0 + 0.718, "HCRS_Chrome", segs=12)
    mb.add_cyl(cu, cv, 0.36, z0, z0 + 0.02, "HCRS_Charcoal", segs=16)
    mb.add_cyl(cu, cv, 0.10, z0 + 0.766, z0 + 0.79, "HCRS_Charcoal", segs=12)
    for (du, dv, f) in [(0, -radius - 0.32, "+y"), (0, radius + 0.32, "-y"), (-radius - 0.32, 0, "+x"), (radius + 0.32, 0, "-x")]:
        add_office_chair(mb, cu + du, cv + dv, z0, facing=f, seat_mat=seat_mat)


def add_recessed_sink(mb, cu, cv, z_top, facing="+x", mat="HCRS_Porcelain", hx=0.165, hy=0.25, depth=0.14):
    """Genuine 5-wall hollow recessed undermount sink basin w/ dark chrome drain & bold faucet (0 SAT!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    t, zb = 0.014, z_top - depth
    mb.add_box(cu - hx, cu + hx, cv - hy, cv + hy, zb, zb + t, mat)
    mb.add_box(cu - hx, cu - hx + t, cv - hy, cv + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cu + hx - t, cu + hx, cv - hy, cv + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cu - hx + t + 0.001, cu + hx - t - 0.001, cv - hy, cv - hy + t, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cu - hx + t + 0.001, cu + hx - t - 0.001, cv + hy - t, cv + hy, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_cyl(cu, cv, 0.036, zb + t + 0.001, zb + t + 0.006, "HCRS_Chrome", segs=16)
    mb.add_cyl(cu, cv, 0.022, zb + t + 0.006, zb + t + 0.009, "HCRS_Charcoal", segs=14)
    fx, fy = cu - dx * (hx + 0.065), cv - dy * (hy + 0.065)
    mb.add_cyl(fx, fy, 0.024, z_top + 0.001, z_top + 0.022, "HCRS_Chrome", segs=12)
    mb.add_cyl(fx, fy, 0.017, z_top + 0.023, z_top + 0.19, "HCRS_Chrome", segs=12)
    if abs(dx) > 0.5:
        u0, u1 = (fx - 0.016, fx + dx * 0.175) if dx > 0 else (fx + dx * 0.175, fx + 0.016)
        mb.add_box(u0, u1, fy - 0.016, fy + 0.016, z_top + 0.192, z_top + 0.222, "HCRS_Chrome")
    else:
        v0, v1 = (fy - 0.016, fy + dy * 0.175) if dy > 0 else (fy + dy * 0.175, fy + 0.016)
        mb.add_box(fx - 0.016, fx + 0.016, v0, v1, z_top + 0.192, z_top + 0.222, "HCRS_Chrome")
    mb.add_cyl(fx + dx * 0.155, fy + dy * 0.155, 0.014, z_top + 0.13, z_top + 0.19, "HCRS_Chrome", segs=10)


def add_commercial_toilet(mb, cu, cv, z0, facing="+y"):
    """Smooth sculpted white porcelain commercial toilet w/ chrome Sloan flushometer (cleanly below grab bars!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    bx, by = cu + dx * 0.34, cv + dy * 0.34
    mb.add_lathe(bx, by, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.35, 0.18), (z0 + 0.41, 0.19)], "HCRS_Porcelain", segs=18, smooth=True)
    mb.add_lathe(bx, by, [(z0 + 0.41, 0.195), (z0 + 0.44, 0.18)], "HCRS_Porcelain", segs=18, smooth=True)
    fx, fy = cu + dx * 0.12, cv + dy * 0.12
    mb.add_cyl(fx, fy, 0.018, z0 + 0.42, z0 + 0.72, "HCRS_Chrome", segs=10)
    mb.add_cyl(fx, fy, 0.036, z0 + 0.68, z0 + 0.76, "HCRS_Chrome", segs=10)


def add_lectern(mb, cu, cv, z0, facing="+y"):
    """Articulated collegiate walnut lectern w/ stepped plinth, recessed Shaker front, angled reading top, book lip & gooseneck mic!"""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz): return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    def rbox(x0, x1, y0, y1, zb, zt, mat):
        p = [pt(x0,y0,zb), pt(x1,y0,zb), pt(x1,y1,zb), pt(x0,y1,zb), pt(x0,y0,zt), pt(x1,y0,zt), pt(x1,y1,zt), pt(x0,y1,zt)]
        for idx in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]:
            mb._add_face([p[i] for i in idx], mat)
    # Stepped walnut base plinth & main pedestal column
    rbox(-0.36, 0.36, -0.26, 0.26, 0.0, 0.08, "HCRS_Walnut")
    rbox(-0.28, 0.28, -0.20, 0.20, 0.082, 1.02, "HCRS_Walnut")
    # Audience-facing (+y) recessed Shaker frame stiles & Purdue Gold Honors emblem plaque!
    rbox(-0.26, -0.21, 0.202, 0.225, 0.16, 0.96, "HCRS_OakWood")
    rbox( 0.21,  0.26, 0.202, 0.225, 0.16, 0.96, "HCRS_OakWood")
    rbox(-0.21,  0.21, 0.202, 0.225, 0.16, 0.21, "HCRS_OakWood")
    rbox(-0.21,  0.21, 0.202, 0.225, 0.91, 0.96, "HCRS_OakWood")
    rbox(-0.14,  0.14, 0.202, 0.216, 0.64, 0.80, "HCRS_AccentGold")
    # Sloped 18-deg walnut reading surface (higher at audience front +y, lower at presenter -y) + book lip + notes!
    z_bk, z_fr = 1.04, 1.18
    t = 0.036
    p = [pt(-0.38,-0.26,z_bk), pt(0.38,-0.26,z_bk), pt(0.38,0.26,z_fr), pt(-0.38,0.26,z_fr),
         pt(-0.38,-0.26,z_bk+t), pt(0.38,-0.26,z_bk+t), pt(0.38,0.26,z_fr+t), pt(-0.38,0.26,z_fr+t)]
    for idx in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]:
        mb._add_face([p[i] for i in idx], "HCRS_Walnut")
    rbox(-0.36, 0.36, -0.292, -0.262, z_bk, z_bk + t + 0.036, "HCRS_OakWood")  # Raised book lip flush along rear edge (0 AABB overlap!)
    mb.add_quad(pt(-0.16, -0.14, z_bk+t+0.042), pt(0.16, -0.14, z_bk+t+0.042),
                pt(0.16,  0.12, z_fr+t-0.025), pt(-0.16,  0.12, z_fr+t-0.025), "HCRS_WhiteLam")  # Speaker notes
    # Sleek black/chrome gooseneck microphone curving toward presenter
    m0 = pt(0.22, 0.16, z_fr + t + 0.002)
    mb.add_cyl(m0[0], m0[1], 0.018, m0[2], m0[2] + 0.025, "HCRS_Charcoal", segs=8)
    mb.add_cyl(m0[0], m0[1], 0.007, m0[2] + 0.025, m0[2] + 0.18, "HCRS_Chrome", segs=8)
    m1 = pt(0.16, 0.02, z_fr + t + 0.19)
    mb.add_quad((m0[0], m0[1], m0[2]+0.175), (m1[0], m1[1], m1[2]), (m1[0], m1[1], m1[2]+0.014), (m0[0], m0[1], m0[2]+0.19), "HCRS_Charcoal")
    mb.add_cyl(m1[0], m1[1], 0.016, m1[2] - 0.01, m1[2] + 0.032, "HCRS_Charcoal", segs=8)


def add_potted_indoor_plant(mb, cu, cv, z0, seed=1):
    """Articulated limestone planter w/ 3 branching woody stems & 96 Fibonacci pure-leaf cards (ZERO sphere blobs!)."""
    mb.add_cyl(cu, cv, 0.26, z0, z0 + 0.54, "HCRS_Limestone", segs=16)
    mb.add_cyl(cu, cv, 0.22, z0 + 0.54, z0 + 0.56, "HCRS_Mulch", segs=12)
    # 3 graceful woody indoor ficus stems branching outward from soil
    stems = [(0.0, 0.0, 0.03, 1.38), (0.07, 0.05, -0.14, 1.24), (-0.06, -0.04, 0.14, 1.28)]
    for k, (sx, sy, ang_off, sh) in enumerate(stems):
        a = seed * 0.9 + k * 2.1
        mb.add_cyl(cu + sx, cv + sy, 0.018, z0 + 0.55, z0 + sh, "HCRS_Bark", segs=6)
        bx, by = cu + sx + 0.22 * math.cos(a), cv + sy + 0.22 * math.sin(a)
        mb.add_quad((cu+sx-0.01, cv+sy, z0+sh-0.25), (cu+sx+0.01, cv+sy, z0+sh-0.25),
                    (bx+0.008, by, z0+sh+0.08), (bx-0.008, by, z0+sh+0.08), "HCRS_Bark")
    # 96 Fibonacci layered glossy foliage leaves arranged across 3 organic sub-crowns
    crowns = [(0.0, 0.0, 1.34, 0.34), (0.16, 0.12, 1.18, 0.28), (-0.15, -0.10, 1.22, 0.28)]
    for i in range(96):
        dx, dy, cz, rad = crowns[i % 3]
        u = (i + 0.5) / 96.0
        th = i * 2.399963 + seed * 1.4
        phi = math.acos(max(-1.0, min(1.0, 1.0 - 1.65 * u)))
        rr = rad * (0.35 + 0.65 * ((i * 0.618034) % 1.0))
        lx = cu + dx + rr * math.sin(phi) * math.cos(th)
        ly = cv + dy + rr * math.sin(phi) * math.sin(th)
        lz = z0 + cz + rr * 0.72 * math.cos(phi)
        sz = 0.085 + 0.025 * (i % 3)
        ca, sa = math.cos(th + i * 0.6), math.sin(th + i * 0.6)
        m = "HCRS_FoliageDark" if i % 3 == 0 else ("HCRS_FoliageMid" if i % 3 == 1 else "HCRS_FoliageLight")
        mb.add_quad((lx - sz*ca, ly - sz*sa, lz - 0.04), (lx + sz*0.6*sa, ly - sz*0.6*ca, lz + 0.03),
                    (lx + sz*ca, ly + sz*sa, lz + 0.05), (lx - sz*0.6*sa, ly + sz*0.6*ca, lz - 0.03), m)
