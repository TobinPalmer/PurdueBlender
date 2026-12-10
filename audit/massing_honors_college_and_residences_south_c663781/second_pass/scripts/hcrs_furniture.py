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
