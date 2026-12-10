"""Reusable articulated interior furniture, smooth 24-seg floral vases, recessed hollow sinks & F1 baseboards for Joyful Journey."""
import math
from jj_core import (
    U_W, U_NW, U_CW, U_NE, U_CE, U_E,
    V_CS, V_ES, V_WS, V_WN, V_CN, V_NN,
    add_beveled_box,
)
from jj_exterior import TW


def _add_curved_chair(mb, cu, cv, z0, facing="+v", mat="JJ_SofaSage"):
    """Grounded oak-leg dining/activity chair w/ beveled cushion, curved backrest & flush rear backrest posts (0 SAT!)."""
    ang = {"+v": 0.0, "-v": math.pi, "+u": -math.pi * 0.5, "-u": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lu, lv, lz): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            p = pt(lu, lv, 0.0)
            mb.add_cyl(p[0], p[1], 0.018, z0, z0 + 0.44, "JJ_OakWood", segs=6)
    add_beveled_box(mb, cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, z0 + 0.44, z0 + 0.50, 0.018, mat)
    # Flush-mounted rear backrest posts tucked cleanly BEHIND backrest (zero posts poking inside cushion!)
    for lu in (-0.14, 0.14):
        p = pt(lu, -0.242, 0.0)
        mb.add_cyl(p[0], p[1], 0.013, z0 + 0.45, z0 + 0.78, "JJ_OakWood", segs=6)
    for k in range(5):
        a0, a1 = -0.64 + 1.28 * (k / 5.0), -0.64 + 1.28 * ((k + 1) / 5.0)
        x0, y0 = 0.30 * math.sin(a0), -0.20 + 0.30 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.30 * math.sin(a1), -0.20 + 0.30 * (1 - math.cos(a1)) * 0.35
        t = 0.032
        mb.add_quad(pt(x0, y0, 0.60), pt(x1, y1, 0.60), pt(x1, y1, 0.90), pt(x0, y0, 0.90), mat)
        mb.add_quad(pt(x1, y1 - t, 0.60), pt(x0, y0 - t, 0.60), pt(x0, y0 - t, 0.90), pt(x1, y1 - t, 0.90), mat)
        mb.add_quad(pt(x0, y0, 0.90), pt(x1, y1, 0.90), pt(x1, y1 - t, 0.90), pt(x0, y0 - t, 0.90), mat)


def _add_plush_sofa(mb, cu, cv, z0, length=2.0, facing="+v", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold"):
    """Plush smooth-beveled residential sofa/armchair on oak bun feet w/ backrest, rolled arms & throw pillows (0 SAT!)."""
    hl = length * 0.5
    if facing in ("+v", "-v"):
        sgn = 1.0 if facing == "+v" else -1.0
        for lu in (-hl + 0.12, hl - 0.12):
            for lv in (-0.34, 0.34): mb.add_cyl(cu + lu, cv + lv, 0.035, z0, z0 + 0.10, "JJ_Walnut", segs=8)
        add_beveled_box(mb, cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.10, z0 + 0.28, 0.025, mat)
        add_beveled_box(mb, cu - hl, cu - hl + 0.22, cv - 0.42, cv + 0.42, z0 + 0.285, z0 + 0.66, 0.04, mat)
        add_beveled_box(mb, cu + hl - 0.22, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.285, z0 + 0.66, 0.04, mat)
        vb0, vb1 = (cv - 0.42, cv - 0.18) if sgn > 0 else (cv + 0.18, cv + 0.42)
        vs0, vs1 = (cv - 0.17, cv + 0.41) if sgn > 0 else (cv - 0.41, cv + 0.17)
        add_beveled_box(mb, cu - hl + 0.225, cu + hl - 0.225, vb0, vb1, z0 + 0.285, z0 + 0.92, 0.055, mat)
        nc = 3 if length > 1.7 else 1
        cw = (length - 0.46) / nc
        for i in range(nc):
            ca0 = cu - hl + 0.23 + i * cw
            add_beveled_box(mb, ca0 + 0.01, ca0 + cw - 0.01, vs0, vs1, z0 + 0.285, z0 + 0.46, 0.04, mat)
        vp = cv - 0.07 * sgn
        for pu in ([cu - hl + 0.44, cu + hl - 0.44] if length > 1.6 else [cu + 0.18]):
            add_beveled_box(mb, pu - 0.14, pu + 0.14, vp - 0.08, vp + 0.08, z0 + 0.465, z0 + 0.74, 0.045, pillow_mat)
    else:
        sgn = 1.0 if facing == "+u" else -1.0
        for lv in (-hl + 0.12, hl - 0.12):
            for lu in (-0.34, 0.34): mb.add_cyl(cu + lu, cv + lv, 0.035, z0, z0 + 0.10, "JJ_Walnut", segs=8)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv + hl, z0 + 0.10, z0 + 0.28, 0.025, mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv - hl + 0.22, z0 + 0.285, z0 + 0.66, 0.04, mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv + hl - 0.22, cv + hl, z0 + 0.285, z0 + 0.66, 0.04, mat)
        ub0, ub1 = (cu - 0.42, cu - 0.18) if sgn > 0 else (cu + 0.18, cu + 0.42)
        us0, us1 = (cu - 0.17, cu + 0.41) if sgn > 0 else (cu - 0.41, cu + 0.17)
        add_beveled_box(mb, ub0, ub1, cv - hl + 0.225, cv + hl - 0.225, z0 + 0.285, z0 + 0.92, 0.055, mat)
        add_beveled_box(mb, us0, us1, cv - hl + 0.23, cv + hl - 0.23, z0 + 0.285, z0 + 0.46, 0.04, mat)
        up = cu - 0.07 * sgn
        add_beveled_box(mb, up - 0.08, up + 0.08, cv - 0.14, cv + 0.14, z0 + 0.465, z0 + 0.74, 0.045, pillow_mat)


def _add_easel(mb, cu, cv, z0, tex_mat, facing="+u"):
    """Wooden A-frame artist easel showcasing framed OMA participant watercolor artwork (0 SAT!)."""
    if facing == "+u":
        for dv in (-0.30, 0.30):
            mb.add_cyl(cu, cv + dv, 0.018, z0, z0 + 1.56, "JJ_OakWood", segs=6)
        mb.add_cyl(cu - 0.36, cv, 0.018, z0, z0 + 1.38, "JJ_OakWood", segs=6)
        mb.add_box(cu - 0.02, cu + 0.09, cv - 0.38, cv + 0.38, z0 + 0.88, z0 + 0.915, "JJ_OakWood")
        mb.add_box(cu + 0.02, cu + 0.06, cv - 0.35, cv + 0.35, z0 + 0.918, z0 + 1.62, "JJ_Walnut")
        mb.add_quad((cu + 0.064, cv - 0.33, z0 + 0.94), (cu + 0.064, cv + 0.33, z0 + 0.94),
                    (cu + 0.064, cv + 0.33, z0 + 1.60), (cu + 0.064, cv - 0.33, z0 + 1.60), tex_mat)
    else:
        for du in (-0.30, 0.30):
            mb.add_cyl(cu + du, cv, 0.018, z0, z0 + 1.56, "JJ_OakWood", segs=6)
        mb.add_cyl(cu, cv + 0.36, 0.018, z0, z0 + 1.38, "JJ_OakWood", segs=6)
        mb.add_box(cu - 0.38, cu + 0.38, cv - 0.09, cv + 0.02, z0 + 0.88, z0 + 0.915, "JJ_OakWood")
        mb.add_box(cu - 0.35, cu + 0.35, cv - 0.06, cv - 0.02, z0 + 0.918, z0 + 1.62, "JJ_Walnut")
        mb.add_quad((cu - 0.33, cv - 0.065, z0 + 0.94), (cu + 0.33, cv - 0.065, z0 + 0.94),
                    (cu + 0.33, cv - 0.065, z0 + 1.60), (cu - 0.33, cv - 0.065, z0 + 1.60), tex_mat)


def _add_floral_vase(mb, cu, cv, z_base, mat="JJ_PillowCoral", bud_mat="JJ_PaintYellow", scale=1.0):
    """Smooth 24-segment glazed ceramic vase w/ multi-leaf emerald greenery sprigs & flower buds (INT-R1-3!)."""
    mb.add_lathe(cu, cv, [
        (z_base, 0.052 * scale), (z_base + 0.055 * scale, 0.078 * scale),
        (z_base + 0.125 * scale, 0.072 * scale), (z_base + 0.185 * scale, 0.042 * scale),
        (z_base + 0.215 * scale, 0.048 * scale),
    ], mat, segs=24, smooth=True)
    zt = z_base + 0.20 * scale
    for k in range(6):
        a = k * (math.pi / 3.0) + 0.3
        ca, sa = math.cos(a), math.sin(a)
        lm = "JJ_FoliageMid" if k % 2 == 0 else "JJ_FoliageDark"
        r1 = 0.085 * scale
        mb.add_quad((cu, cv, zt), (cu + ca * r1 * 0.55 - sa * 0.025, cv + sa * r1 * 0.55 + ca * 0.025, zt + 0.06 * scale),
                    (cu + ca * r1, cv + sa * r1, zt + 0.11 * scale),
                    (cu + ca * r1 * 0.55 + sa * 0.025, cv + sa * r1 * 0.55 - ca * 0.025, zt + 0.05 * scale), lm)
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + 0.6
        bx, by, bz = cu + 0.045 * scale * math.cos(a), cv + 0.045 * scale * math.sin(a), zt + (0.09 + 0.025 * (k % 2)) * scale
        mb.add_lathe(bx, by, [(bz - 0.018 * scale, 0.008 * scale), (bz, 0.024 * scale), (bz + 0.018 * scale, 0.006 * scale)],
                     bud_mat if k != 1 else "JJ_Porcelain", segs=12, smooth=True)


def _add_recessed_sink(mb, cu, cv, z_top, facing="-v", mat="JJ_Porcelain", hu=0.26, hv=0.17, depth=0.14):
    """Genuine recessed hollow undermount sink basin w/ 4 inner walls, dark drain & chrome gooseneck faucet (0 SAT, 0 pancakes!)."""
    du, dv = {"+u": (1, 0), "-u": (-1, 0), "+v": (0, 1), "-v": (0, -1)}[facing]
    t = 0.014
    zb = z_top - depth
    # Hollow undermount basin walls & sunken floor strictly inside granite cutout (hu x hv)
    mb.add_box(cu - hu, cu + hu, cv - hv, cv + hv, zb, zb + t, mat)                         # Basin floor
    mb.add_box(cu - hu, cu - hu + t, cv - hv, cv + hv, zb + t + 0.001, z_top - 0.002, mat) # West inner wall
    mb.add_box(cu + hu - t, cu + hu, cv - hv, cv + hv, zb + t + 0.001, z_top - 0.002, mat) # East inner wall
    mb.add_box(cu - hu + t + 0.001, cu + hu - t - 0.001, cv - hv, cv - hv + t, zb + t + 0.001, z_top - 0.002, mat)
    mb.add_box(cu - hu + t + 0.001, cu + hu - t - 0.001, cv + hv - t, cv + hv, zb + t + 0.001, z_top - 0.002, mat)
    # Recessed dark chrome drain strainer centered on basin bottom!
    mb.add_cyl(cu, cv, 0.036, zb + t + 0.001, zb + t + 0.006, "JJ_Chrome", segs=16)
    mb.add_cyl(cu, cv, 0.022, zb + t + 0.006, zb + t + 0.009, "JJ_Charcoal", segs=14)
    # Curved chrome gooseneck faucet & twin handles mounted strictly on granite deck behind cutout!
    fu, fv = cu - du * (hv + 0.065), cv - dv * (hv + 0.065)
    mb.add_cyl(fu, fv, 0.014, z_top + 0.001, z_top + 0.17, "JJ_Chrome", segs=10)
    for hs in (-0.075, 0.075):
        hu_p = fu + (0.0 if abs(du) > 0.5 else hs)
        hv_p = fv + (hs if abs(du) > 0.5 else 0.0)
        mb.add_cyl(hu_p, hv_p, 0.014, z_top + 0.001, z_top + 0.048, "JJ_Chrome", segs=8)
    if abs(du) > 0.5:
        u0, u1 = (fu - 0.012, fu + du * 0.17) if du > 0 else (fu + du * 0.17, fu + 0.012)
        mb.add_box(u0, u1, fv - 0.012, fv + 0.012, z_top + 0.171, z_top + 0.195, "JJ_Chrome")
    else:
        v0, v1 = (fv - 0.012, fv + dv * 0.17) if dv > 0 else (fv + dv * 0.17, fv + 0.012)
        mb.add_box(fu - 0.012, fu + 0.012, v0, v1, z_top + 0.171, z_top + 0.195, "JJ_Chrome")
    mb.add_cyl(fu + du * 0.155, fv + dv * 0.155, 0.011, z_top + 0.115, z_top + 0.17, "JJ_Chrome", segs=10)


def _add_toilet(mb, cu, cv, z0, facing="+u"):
    du, dv = {"+u": (1, 0), "-u": (-1, 0), "+v": (0, 1), "-v": (0, -1)}[facing]
    bu, bv = cu + du * 0.28, cv + dv * 0.28
    mb.add_lathe(bu, bv, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.34, 0.175), (z0 + 0.40, 0.185)], "JJ_Porcelain", segs=18, smooth=True)
    mb.add_lathe(bu, bv, [(z0 + 0.40, 0.19), (z0 + 0.43, 0.18)], "JJ_Porcelain", segs=18, smooth=True)
    tu, tv = cu + du * 0.09, cv + dv * 0.09
    hu, hv = (0.09, 0.21) if abs(du) > 0.5 else (0.21, 0.09)
    mb.add_box(tu - hu, tu + hu, tv - hv, tv + hv, z0 + 0.40, z0 + 0.80, "JJ_Porcelain")
    mb.add_box(tu - hu - 0.01, tu + hu + 0.01, tv - hv - 0.01, tv + hv + 0.01, z0 + 0.802, z0 + 0.835, "JJ_Porcelain")


def _add_baseboards_f1(mb, z0, tl):
    """Continuous crisp white baseboards along all F1 drywall perimeter & partition walls (0 SAT, INT-R1-3!)."""
    zh = z0 + 0.11
    t = 0.022
    # West OMA Studio & North OMA Gallery
    mb.add_box(U_W + TW + tl + 0.002, U_W + TW + tl + t, V_WS + TW + tl + 0.026, V_WN - TW - tl - 0.026, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_W + TW + tl + 0.002, U_CW - 0.02, V_WS + TW + tl + 0.002, V_WS + TW + tl + t, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_W + TW + tl + 0.002, U_NW + TW + tl - 0.002, V_WN - TW - tl - t, V_WN - TW - tl - 0.002, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_NW + TW + tl + 0.002, U_NW + TW + tl + t, V_WN - TW - tl, V_NN - TW - tl - 0.026, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_NW + TW + tl + 0.002, U_NE - TW - tl - 0.002, V_NN - TW - tl - t, V_NN - TW - tl - 0.002, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_NE - TW - tl - t, U_NE - TW - tl - 0.002, V_CN - TW - tl, V_NN - TW - tl - 0.026, z0, zh, "JJ_WhiteTrim")
    # Center Hall: Hearth South, West Step, Restroom outer South, Dining South & East Step
    mb.add_box(U_CW + TW + tl + 0.026, -1.20 - tl - 0.026, V_CS + TW + tl + 0.002, V_CS + TW + tl + t, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_CW + TW + tl + 0.002, U_CW + TW + tl + t, V_CS + TW + tl + 0.026, -4.58, z0, zh, "JJ_WhiteTrim")
    mb.add_box(-3.06, 1.33, 1.80 - t, 1.798, z0, zh, "JJ_WhiteTrim")  # Restroom South outer wall (clear of doorway!)
    mb.add_box(4.10 + tl + 0.026, U_CE - TW - tl - 0.026, V_CS + TW + tl + 0.002, V_CS + TW + tl + t, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_CE - TW - tl - t, U_CE - TW - tl - 0.002, V_CS + TW + tl + 0.026, V_ES + TW + tl, z0, zh, "JJ_WhiteTrim")
    # Archway divider walls (OMA/Hearth at U=-7.90, Dining/Games at U=9.45)
    mb.add_box(-7.838, -7.838 + t, -2.14, -1.81, z0, zh, "JJ_WhiteTrim")
    mb.add_box(-7.838, -7.838 + t, 1.61, 4.78, z0, zh, "JJ_WhiteTrim")
    mb.add_box(-7.98 - t, -7.982, -4.48, -1.81, z0, zh, "JJ_WhiteTrim")
    mb.add_box(-7.98 - t, -7.982, 1.61, 4.78, z0, zh, "JJ_WhiteTrim")
    mb.add_box(9.522, 9.522 + t, -6.08, -2.61, z0, zh, "JJ_WhiteTrim")
    mb.add_box(9.38 - t, 9.378, -6.08, -2.61, z0, zh, "JJ_WhiteTrim")
    mb.add_box(9.38 - t, 9.378, 1.41, V_CN - TW - tl - 0.02, z0, zh, "JJ_WhiteTrim")
    # East 1F Games/Bingo Parlor South, East & North (clear of staircase & bookcase!)
    mb.add_box(9.55, U_E - TW - tl - 0.026, V_ES + TW + tl + 0.002, V_ES + TW + tl + t, z0, zh, "JJ_WhiteTrim")
    mb.add_box(U_E - TW - tl - t, U_E - TW - tl - 0.002, V_ES + TW + tl + 0.026, V_CN - TW - tl - 0.026, z0, zh, "JJ_WhiteTrim")
    mb.add_box(15.26, U_E - TW - tl - 0.026, V_CN - TW - tl - t, V_CN - TW - tl - 0.002, z0, zh, "JJ_WhiteTrim")
