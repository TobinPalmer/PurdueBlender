"""Complete Walkable Floor 1 Interiors for Joyful Journey (600 Lindberg Rd): Foyer, Hearth/Piano, OMA Studio, Dining/Kitchen, Games & ADA Restroom."""
import math
from jj_core import (
    U_W, U_NW, U_CW, U_NE, U_CE, U_E,
    V_CS, V_ES, V_WS, V_WN, V_CN, V_NN,
    Z_EAVE1, Z_F2,
    add_beveled_box, add_framed_art,
)
from jj_exterior import TW


def _add_curved_chair(mb, cu, cv, z0, facing="+v", mat="JJ_SofaSage"):
    """Grounded oak-leg dining/activity chair w/ beveled cushion & 5-segment curved backrest (0 SAT!)."""
    ang = {"+v": 0.0, "-v": math.pi, "+u": -math.pi * 0.5, "-u": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lu, lv, lz): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)
    for lu in (-0.19, 0.19):
        for lv in (-0.19, 0.19):
            p = pt(lu, lv, 0.0)
            mb.add_cyl(p[0], p[1], 0.018, z0, z0 + 0.44, "JJ_OakWood", segs=6)
    add_beveled_box(mb, cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, z0 + 0.44, z0 + 0.50, 0.018, mat)
    for lu in (-0.14, 0.14):
        p = pt(lu, -0.19, 0.0)
        mb.add_cyl(p[0], p[1], 0.015, z0 + 0.50, z0 + 0.72, "JJ_OakWood", segs=6)
    for k in range(5):
        a0, a1 = -0.64 + 1.28 * (k / 5.0), -0.64 + 1.28 * ((k + 1) / 5.0)
        x0, y0 = 0.30 * math.sin(a0), -0.21 + 0.30 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.30 * math.sin(a1), -0.21 + 0.30 * (1 - math.cos(a1)) * 0.35
        t = 0.032
        mb.add_quad(pt(x0, y0, 0.60), pt(x1, y1, 0.60), pt(x1, y1, 0.90), pt(x0, y0, 0.90), mat)
        mb.add_quad(pt(x1, y1 - t, 0.60), pt(x0, y0 - t, 0.60), pt(x0, y0 - t, 0.90), pt(x1, y1 - t, 0.90), mat)
        mb.add_quad(pt(x0, y0, 0.90), pt(x1, y1, 0.90), pt(x1, y1 - t, 0.90), pt(x0, y0 - t, 0.90), mat)


def _add_plush_sofa(mb, cu, cv, z0, length=2.0, facing="+v", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold"):
    """Plush beveled residential sofa/armchair on oak bun feet w/ backrest, rolled arms & throw pillows (0 SAT!)."""
    hl = length * 0.5
    if facing in ("+v", "-v"):
        sgn = 1.0 if facing == "+v" else -1.0
        for lu in (-hl + 0.12, hl - 0.12):
            for lv in (-0.34, 0.34): mb.add_cyl(cu + lu, cv + lv, 0.035, z0, z0 + 0.10, "JJ_Walnut", segs=8)
        add_beveled_box(mb, cu - hl, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.10, z0 + 0.28, 0.025, mat)
        add_beveled_box(mb, cu - hl, cu - hl + 0.22, cv - 0.42, cv + 0.42, z0 + 0.285, z0 + 0.66, 0.04, mat)
        add_beveled_box(mb, cu + hl - 0.22, cu + hl, cv - 0.42, cv + 0.42, z0 + 0.285, z0 + 0.66, 0.04, mat)
        vb0, vb1 = (cv - 0.42, cv - 0.18) if sgn > 0 else (cv + 0.18, cv + 0.42)
        vs0, vs1 = (cv - 0.175, cv + 0.40) if sgn > 0 else (cv - 0.40, cv + 0.175)
        add_beveled_box(mb, cu - hl + 0.225, cu + hl - 0.225, vb0, vb1, z0 + 0.285, z0 + 0.90, 0.045, mat)
        n_c = 1 if length < 1.25 else (2 if length < 1.85 else 3)
        cw = (length - 0.46) / n_c
        for k in range(n_c):
            xa = cu - hl + 0.23 + k * cw + 0.01
            add_beveled_box(mb, xa, xa + cw - 0.02, vs0, vs1, z0 + 0.285, z0 + 0.46, 0.04, mat)
        vp = cv - 0.04 if sgn > 0 else cv + 0.04
        add_beveled_box(mb, cu - hl + 0.26, cu - hl + 0.54, vp - 0.08, vp + 0.08, z0 + 0.465, z0 + 0.74, 0.04, pillow_mat)
        if length >= 1.5:
            add_beveled_box(mb, cu + hl - 0.54, cu + hl - 0.26, vp - 0.08, vp + 0.08, z0 + 0.465, z0 + 0.74, 0.04, pillow_mat)
    else:
        sgn = 1.0 if facing == "+u" else -1.0
        for lv in (-hl + 0.12, hl - 0.12):
            for lu in (-0.34, 0.34): mb.add_cyl(cu + lu, cv + lv, 0.035, z0, z0 + 0.10, "JJ_Walnut", segs=8)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv + hl, z0 + 0.10, z0 + 0.28, 0.025, mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv - hl, cv - hl + 0.22, z0 + 0.285, z0 + 0.66, 0.04, mat)
        add_beveled_box(mb, cu - 0.42, cu + 0.42, cv + hl - 0.22, cv + hl, z0 + 0.285, z0 + 0.66, 0.04, mat)
        ub0, ub1 = (cu - 0.42, cu - 0.18) if sgn > 0 else (cu + 0.18, cu + 0.42)
        us0, us1 = (cu - 0.175, cu + 0.40) if sgn > 0 else (cu - 0.40, cu + 0.175)
        add_beveled_box(mb, ub0, ub1, cv - hl + 0.225, cv + hl - 0.225, z0 + 0.285, z0 + 0.90, 0.045, mat)
        n_c = 1 if length < 1.25 else (2 if length < 1.85 else 3)
        cw = (length - 0.46) / n_c
        for k in range(n_c):
            ya = cv - hl + 0.23 + k * cw + 0.01
            add_beveled_box(mb, us0, us1, ya, ya + cw - 0.02, z0 + 0.285, z0 + 0.46, 0.04, mat)
        up = cu - 0.04 if sgn > 0 else cu + 0.04
        add_beveled_box(mb, up - 0.08, up + 0.08, cv - hl + 0.26, cv - hl + 0.54, z0 + 0.465, z0 + 0.74, 0.04, pillow_mat)
        if length >= 1.5:
            add_beveled_box(mb, up - 0.08, up + 0.08, cv + hl - 0.54, cv + hl - 0.26, z0 + 0.465, z0 + 0.74, 0.04, pillow_mat)


def _add_easel(mb, cu, cv, z0, tex_mat, facing="+u"):
    """Freestanding wooden OMA studio A-frame art easel displaying a vibrant participant watercolor canvas!"""
    # 2 front angled legs + rear leg + horizontal paint ledge + framed painting canvas
    if facing == "+u":
        mb.add_cyl(cu, cv - 0.28, 0.022, z0, z0 + 1.55, "JJ_OakWood", segs=6)
        mb.add_cyl(cu, cv + 0.28, 0.022, z0, z0 + 1.55, "JJ_OakWood", segs=6)
        mb.add_cyl(cu - 0.45, cv, 0.022, z0, z0 + 1.48, "JJ_OakWood", segs=6)
        mb.add_box(cu + 0.025, cu + 0.14, cv - 0.40, cv + 0.40, z0 + 0.86, z0 + 0.90, "JJ_OakWood")
        mb.add_box(cu + 0.025, cu + 0.06, cv - 0.36, cv + 0.36, z0 + 0.905, z0 + 1.62, "JJ_Walnut")
        mb.add_quad((cu + 0.065, cv - 0.33, z0 + 0.93), (cu + 0.065, cv + 0.33, z0 + 0.93),
                    (cu + 0.065, cv + 0.33, z0 + 1.59), (cu + 0.065, cv - 0.33, z0 + 1.59), tex_mat)
    else:  # "-v"
        mb.add_cyl(cu - 0.28, cv, 0.022, z0, z0 + 1.55, "JJ_OakWood", segs=6)
        mb.add_cyl(cu + 0.28, cv, 0.022, z0, z0 + 1.55, "JJ_OakWood", segs=6)
        mb.add_cyl(cu, cv + 0.45, 0.022, z0, z0 + 1.48, "JJ_OakWood", segs=6)
        mb.add_box(cu - 0.40, cu + 0.40, cv - 0.14, cv - 0.025, z0 + 0.86, z0 + 0.90, "JJ_OakWood")
        mb.add_box(cu - 0.36, cu + 0.36, cv - 0.06, cv - 0.025, z0 + 0.905, z0 + 1.62, "JJ_Walnut")
        mb.add_quad((cu - 0.33, cv - 0.065, z0 + 0.93), (cu + 0.33, cv - 0.065, z0 + 0.93),
                    (cu + 0.33, cv - 0.065, z0 + 1.59), (cu - 0.33, cv - 0.065, z0 + 1.59), tex_mat)


def _add_faucet(mb, cu, cv, z_top, facing="-v"):
    """Curved chrome gooseneck faucet + sculpted oval porcelain basin rim (0 SAT!)."""
    du, dv = {"+u": (1, 0), "-u": (-1, 0), "+v": (0, 1), "-v": (0, -1)}[facing]
    mb.add_lathe(cu, cv, [(z_top, 0.18), (z_top + 0.024, 0.19)], "JJ_Porcelain", segs=14)
    fu, fv = cu - du * 0.225, cv - dv * 0.225
    mb.add_cyl(fu, fv, 0.014, z_top, z_top + 0.16, "JJ_Chrome", segs=8)
    if abs(du) > 0.5:
        u0, u1 = (fu - 0.012, fu + du * 0.15) if du > 0 else (fu + du * 0.15, fu + 0.012)
        mb.add_box(u0, u1, fv - 0.012, fv + 0.012, z_top + 0.16, z_top + 0.185, "JJ_Chrome")
    else:
        v0, v1 = (fv - 0.012, fv + dv * 0.15) if dv > 0 else (fv + dv * 0.15, fv + 0.012)
        mb.add_box(fu - 0.012, fu + 0.012, v0, v1, z_top + 0.16, z_top + 0.185, "JJ_Chrome")
    mb.add_cyl(fu + du * 0.14, fv + dv * 0.14, 0.012, z_top + 0.11, z_top + 0.16, "JJ_Chrome", segs=8)


def _add_toilet(mb, cu, cv, z0, facing="+u"):
    du, dv = {"+u": (1, 0), "-u": (-1, 0), "+v": (0, 1), "-v": (0, -1)}[facing]
    bu, bv = cu + du * 0.28, cv + dv * 0.28
    mb.add_lathe(bu, bv, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.34, 0.175), (z0 + 0.40, 0.185)], "JJ_Porcelain", segs=12)
    mb.add_lathe(bu, bv, [(z0 + 0.40, 0.19), (z0 + 0.43, 0.18)], "JJ_Porcelain", segs=12)
    tu, tv = cu + du * 0.09, cv + dv * 0.09
    hu, hv = (0.09, 0.21) if abs(du) > 0.5 else (0.21, 0.09)
    mb.add_box(tu - hu, tu + hu, tv - hv, tv + hv, z0 + 0.36, z0 + 0.78, "JJ_Porcelain")
    mb.add_box(tu - hu - 0.01, tu + hu + 0.01, tv - hv - 0.01, tv + hv + 0.01, z0 + 0.78, z0 + 0.82, "JJ_Porcelain")


def _add_lined_wall_v(mb, v_a, v_b, ua, ub, z0, z1, wins, mat="JJ_Drywall"):
    """Punched interior drywall liner strictly inside exterior shell (0 raw stone/siding indoors, 0 blocked glazing!)."""
    cur = ua
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v_a, v_b, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v_a, v_b, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v_a, v_b, zb, z1, mat)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v_a, v_b, z0, z1, mat)


def _add_lined_wall_u(mb, u_a, u_b, va, vb, z0, z1, wins, mat="JJ_Drywall"):
    cur = va
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u_a, u_b, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u_a, u_b, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u_a, u_b, wa, wb, zb, z1, mat)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u_a, u_b, cur, vb, z0, z1, mat)


def build_floor1_interiors(mb, mb_ceil):
    """Build all 6 walkable Floor 1 spaces + interior drywall liners + F1 dropped ceilings w/ warm flush LEDs!"""
    z0 = 0.08
    zc = 2.98  # Clean F1 interior ceiling height (0.12m below Z_EAVE1=3.10 -> 0 SAT w/ roof!)
    tl = 0.065

    # 1. FLOOR SLABS ACROSS ALL 12-VERTEX POLYGON ZONES (100% watertight — zero lawn gaps anywhere indoors!)
    mb.add_box(U_W + TW + tl, U_CW - 0.01, V_WS + TW + tl, V_WN - TW - tl, 0.0, z0, "JJ_OakPlank")    # West OMA Art Studio
    mb.add_box(U_NW + TW + tl, U_NE - TW - tl, V_WN - TW - tl + 0.002, V_NN - TW - tl, 0.0, z0, "JJ_OakPlank") # North OMA Gallery
    mb.add_box(U_CW + TW + tl, -3.235, 1.802, V_WN - TW - tl, 0.0, z0, "JJ_OakPlank")                 # Piano Nook / Gallery connector!
    mb.add_box(U_CW + TW + tl, -1.20, V_CS + TW + tl, 1.80, 0.0, z0, "JJ_OakPlank")                   # Hearth Living & Piano
    mb.add_box(-1.20, 4.10, -6.45, 1.80, 0.0, z0, "JJ_TileFloor")                                     # Welcome Foyer & Hall
    mb.add_box(4.10, U_CE - 0.01, V_CS + TW + tl, 1.80, 0.0, z0, "JJ_OakPlank")                       # Communal Dining
    mb.add_box(-3.23, 2.90, 1.80, V_CN - TW - tl, 0.0, z0, "JJ_TileFloor")                            # Senior ADA Restroom
    mb.add_box(2.90, U_CE - 0.01, 1.80, V_CN - TW - tl, 0.0, z0, "JJ_TileFloor")                      # Warming Kitchen
    mb.add_box(U_CE - 0.01, U_E - TW - tl, V_ES + TW + tl, V_CN - TW - tl, 0.0, z0, "JJ_OakPlank")    # East 1F Games Parlor & Stair

    # 2. FULL INTERIOR WARM-CREAM DRYWALL PERIMETER LINERS (0 raw exterior fieldstone/lap-siding indoors!)
    # South Center Stone Gable + Dining
    _add_lined_wall_v(mb, V_CS + TW + 0.005, V_CS + TW + tl, U_CW + TW + tl, -1.20, z0, zc, [(-6.60, -5.35, 0.85, 2.35), (-3.85, -2.60, 0.85, 2.35)])
    _add_lined_wall_v(mb, -6.455, -6.39, -1.20 + TW + tl, 4.10 - TW - tl, z0, zc, [(-0.25, 1.25, 0.08, 2.28)])  # Porch back wall
    _add_lined_wall_v(mb, V_CS + TW + 0.005, V_CS + TW + tl, 4.10, U_CE - TW - tl, z0, zc, [(5.10, 8.40, 0.85, 2.35)])
    # South West Wing & West Wall & North Rear Wing
    _add_lined_wall_v(mb, V_WS + TW + 0.005, V_WS + TW + tl, U_W + TW + tl, U_CW, z0, zc, [(-16.60, -14.20, 0.85, 2.35), (-11.80, -10.50, 0.85, 2.35)])
    _add_lined_wall_u(mb, U_W + TW + 0.005, U_W + TW + tl, V_WS + TW + tl, V_WN - TW - tl, z0, zc, [(-2.40, -0.40, 0.85, 2.35), (1.20, 3.20, 0.85, 2.35)])
    mb.add_box(U_W + TW + tl, U_NW + TW, V_WN - TW - tl, V_WN - TW - 0.005, z0, zc, "JJ_Drywall")
    mb.add_box(U_NW + TW + 0.005, U_NW + TW + tl, V_WN - TW, V_NN - TW - tl, z0, zc, "JJ_Drywall")
    _add_lined_wall_v(mb, V_NN - TW - tl, V_NN - TW - 0.005, U_NW + TW + tl, U_NE - TW - tl, z0, zc, [(-11.80, -9.60, 0.90, 2.35), (-7.20, -5.00, 0.90, 2.35)])
    mb.add_box(U_NE - TW - tl, U_NE - TW - 0.005, V_CN - TW, V_NN - TW - tl, z0, zc, "JJ_Drywall")
    # Center & East North Wall + East Pavilion South & East Walls
    _add_lined_wall_v(mb, V_CN - TW - tl, V_CN - TW - 0.005, U_NE - TW, U_CE, z0, zc, [(-1.20, 0.40, 1.45, 2.35), (3.20, 5.40, 1.24, 2.35), (5.90, 7.20, 1.24, 2.35)])
    _add_lined_wall_v(mb, V_CN - TW - tl, V_CN - TW - 0.005, U_CE, U_E - TW - tl, z0, zc, [(12.20, 14.80, 0.95, 2.30)])
    _add_lined_wall_v(mb, V_ES + TW + 0.005, V_ES + TW + tl, U_CE, U_E - TW - tl, z0, zc, [(11.10, 12.40, 0.90, 2.35), (14.80, 16.10, 0.90, 2.35)])
    _add_lined_wall_u(mb, U_E - TW - tl, U_E - TW - 0.005, V_ES + TW + tl, V_CN - TW - tl, z0, zc, [(-3.40, -0.60, 0.85, 2.35), (1.40, 3.80, 0.85, 2.35)])
    # Step return inner liners strictly INSIDE interior rooms (0 drywall poking into open front porch!)
    mb.add_box(U_CW + TW + 0.005, U_CW + TW + tl, V_CS + TW + tl, V_WS + TW + tl, z0, zc, "JJ_Drywall")
    mb.add_box(U_CE - TW - tl, U_CE - TW - 0.005, V_CS + TW + tl, V_ES + TW + tl, z0, zc, "JJ_Drywall")
    mb.add_box(-1.20 - tl, -1.20 - 0.005, V_CS + TW + tl, -6.45, z0, zc, "JJ_Drywall")
    mb.add_box(4.10 + 0.005, 4.10 + tl, V_CS + TW + tl, -6.45, z0, zc, "JJ_Drywall")

    # 3. INTERIOR PARTITIONS (Warm sage & cream drywall separating Foyer, OMA Studio, ADA Restroom, Kitchen & Games Parlor!)
    # Restroom enclosure (U = -3.15..+2.85, V = +1.85..+5.54, doorway at U = +1.35..+2.45 on South wall)
    mb.add_box(-3.23, -3.09, 1.80, V_CN - TW - tl, z0, zc, "JJ_Drywall")
    mb.add_box(2.80, 2.94, 1.80, V_CN - TW - tl, z0, zc, "JJ_Drywall")
    mb.add_box(-3.08, 1.35, 1.80, 1.94, z0, zc, "JJ_SageWall")
    mb.add_box(1.35, 2.45, 1.80, 1.94, 2.24, zc, "JJ_SageWall")
    mb.add_box(2.45, 2.79, 1.80, 1.94, z0, zc, "JJ_SageWall")
    # Partial wide-archway divider between OMA Art Studio (West) & Hearth Living Room (Center) at U = -7.90
    mb.add_box(-7.98, -7.84, -4.50, -1.80, z0, zc, "JJ_SageWall")
    mb.add_box(-7.98, -7.84, -1.80, 1.60, 2.42, zc, "JJ_SageWall")  # Wide 3.4m open gallery archway!
    mb.add_box(-7.98, -7.84, 1.60, 4.80, z0, zc, "JJ_SageWall")
    # Partial divider between Dining Room (Center-East) & Games Parlor (East 2F Pavilion) at U = +9.45
    mb.add_box(9.38, 9.52, -6.10, -2.60, z0, zc, "JJ_Drywall")
    mb.add_box(9.38, 9.52, -2.60, 1.40, 2.45, zc, "JJ_Drywall")     # Wide 4.0m arched opening!
    mb.add_box(9.38, 9.52, 1.40, V_CN - TW - tl, z0, zc, "JJ_Drywall")

    # 4. WATERTIGHT DROPPED F1 CEILINGS + FLUSH WARM LED LUMINAIRES (0 black ceiling bands, 0 SAT!)
    mb_ceil.add_box(U_W + TW, U_CW - 0.001, V_WS + TW, V_WN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_NW + TW, U_NE - TW, V_WN - TW + 0.001, V_NN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW + TW + 0.002, U_CE - TW - 0.002, V_CS + TW + 0.03, V_ES, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW + TW + 0.002, U_CE - 0.001, V_ES + 0.001, V_WS, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW, U_CE - 0.001, V_WS + 0.001, V_WN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_NE - TW + 0.001, U_CE - 0.001, V_WN - TW + 0.001, V_CN - TW, zc, zc + 0.08, "JJ_Drywall")
    # East 1F Pavilion ceiling (leaving clean rectangular stairwell cutout at U = 10.6..15.2, V = 3.2..5.5!)
    mb_ceil.add_box(U_CE, U_E - TW, V_ES + TW, 3.18, zc, Z_F2, "JJ_Drywall")
    mb_ceil.add_box(U_CE, 10.60, 3.18, V_CN - TW, zc, Z_F2, "JJ_Drywall")
    mb_ceil.add_box(15.20, U_E - TW, 3.18, V_CN - TW, zc, Z_F2, "JJ_Drywall")
    for (lu, lv) in [
        (-14.5, -1.2), (-10.8, -1.2), (-10.8, 3.2), (-8.5, 7.2), (-4.8, -4.5), (-4.8, -0.5),
        (1.2, -3.5), (1.2, -0.2), (6.6, -4.5), (6.6, -0.5), (5.8, 3.6), (-0.2, 3.6),
        (13.6, -3.2), (13.6, 0.8),
    ]:
        mb_ceil.add_cyl(lu, lv, 0.24, zc - 0.03, zc, "JJ_Brass", segs=12)
        mb_ceil.add_cyl(lu, lv, 0.20, zc - 0.04, zc - 0.03, "JJ_LightEmit", segs=12)

    # =========================================================================
    # ROOM 1: WELCOME FOYER & RECEPTION DESK (U = -1.0..+3.8, V = -6.3..+1.7)
    # =========================================================================
    add_framed_art(mb, "-v", 1.79, 0.20, 1.75, 1.95, 0.92, "JJ_Tex_FoyerWelcome", "JJ_OakWood")
    # Warm Oak Reception Desk facing South entrance (U = -0.7..+1.3, V = -1.8..-1.0)
    mb.add_box(-0.70, 1.30, -1.80, -1.08, z0, z0 + 0.96, "JJ_OakWood")
    mb.add_box(-0.75, 1.35, -1.85, -1.04, z0 + 0.96, z0 + 1.01, "JJ_Granite")
    # Grounded reception computer monitor + visitor sign-in binder
    mb.add_box(0.35, 0.55, -1.42, -1.28, z0 + 1.012, z0 + 1.028, "JJ_DarkBronze")
    mb.add_box(0.43, 0.47, -1.37, -1.33, z0 + 1.03, z0 + 1.13, "JJ_DarkBronze")
    mb.add_box(0.18, 0.72, -1.37, -1.33, z0 + 1.132, z0 + 1.46, "JJ_DarkBronze")
    mb.add_quad((0.20, -1.374, z0 + 1.15), (0.70, -1.374, z0 + 1.15), (0.70, -1.374, z0 + 1.44), (0.20, -1.374, z0 + 1.44), "JJ_Tex_CareMonitor")
    _add_curved_chair(mb, 0.35, -0.55, z0, facing="-v", mat="JJ_SofaSage")
    # Slatted Oak Welcome Waiting Bench on East Foyer wall (U=3.0..3.6, V=-5.4..-3.6)
    for bv in (-5.2, -3.8):
        mb.add_box(3.08, 3.56, bv - 0.03, bv + 0.03, z0, z0 + 0.42, "JJ_Walnut")
    mb.add_box(3.04, 3.60, -5.35, -3.65, z0 + 0.425, z0 + 0.48, "JJ_OakWood")

    # =========================================================================
    # ROOM 2: HEARTH LIVING ROOM & SING-ALONG PIANO LOUNGE (U = -7.6..-1.3, V = -8.4..+1.7)
    # =========================================================================
    # Stacked Rustic Fieldstone Fireplace Hearth & Oak Mantel on West divider wall (U = -7.8..-7.0, V = -4.2..-2.2)
    mb.add_box(-7.82, -7.02, -4.15, -2.15, z0, z0 + 0.16, "JJ_Fieldstone")
    mb.add_box(-7.82, -7.22, -4.05, -2.25, z0 + 0.162, zc - 0.01, "JJ_Fieldstone")
    mb.add_box(-7.22, -7.12, -3.55, -2.75, z0 + 0.165, z0 + 0.92, "JJ_DarkBronze")  # Firebox recess
    mb.add_cyl(-7.17, -3.15, 0.24, z0 + 0.22, z0 + 0.50, "JJ_FireGlow", segs=10)    # Warm glowing embers
    mb.add_box(-7.215, -6.96, -4.15, -2.15, z0 + 1.28, z0 + 1.38, "JJ_Walnut")      # Oak fireplace mantel (proud of stone!)
    add_framed_art(mb, "+u", -7.21, -3.15, z0 + 2.02, 1.35, 0.90, "JJ_Tex_ArtLandscape", "JJ_Walnut")
    # Woven Warm Area Rug + Social Circle of Plush Beveled Sage & Cream Sofas/Armchairs + Oak Coffee Table!
    mb.add_box(-6.60, -2.10, -6.40, -1.60, z0 + 0.002, z0 + 0.014, "JJ_RugBorder")
    mb.add_box(-6.35, -2.35, -6.15, -1.85, z0 + 0.015, z0 + 0.022, "JJ_RugWarm")
    _add_plush_sofa(mb, -4.35, -5.85, z0 + 0.024, length=2.2, facing="+v", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold")
    _add_plush_sofa(mb, -4.35, -2.25, z0 + 0.024, length=2.2, facing="-v", mat="JJ_SofaCream", pillow_mat="JJ_PillowCoral")
    _add_plush_sofa(mb, -2.45, -4.05, z0 + 0.024, length=1.1, facing="-u", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold")
    # Grounded Oak Coffee Table w/ floral vase
    mb.add_box(-5.05, -3.65, -4.55, -3.55, z0 + 0.44, z0 + 0.49, "JJ_OakWood")
    for tu in (-4.95, -3.75):
        for tv in (-4.45, -3.65): mb.add_box(tu - 0.035, tu + 0.035, tv - 0.035, tv + 0.035, z0 + 0.024, z0 + 0.438, "JJ_Walnut")
    mb.add_lathe(-4.35, -4.05, [(z0 + 0.492, 0.06), (z0 + 0.62, 0.09), (z0 + 0.70, 0.05)], "JJ_PaintBlue", segs=10)
    # Upright Oak Sing-Along Piano w/ White/Black Keys, Bench & "YOU ARE MY SUNSHINE" Sheet Music (North wall U=-5.8..-4.2, V=1.0..1.7)
    mb.add_box(-5.80, -4.20, 1.18, 1.72, z0, z0 + 1.24, "JJ_Walnut")
    mb.add_box(-5.76, -4.24, 0.90, 1.178, z0 + 0.68, z0 + 0.78, "JJ_Walnut")
    mb.add_box(-5.72, -4.28, 0.92, 1.12, z0 + 0.782, z0 + 0.815, "JJ_Porcelain")    # Ivory piano keys
    for bk in range(16):
        bu = -5.66 + bk * 0.088
        mb.add_box(bu, bu + 0.04, 1.02, 1.11, z0 + 0.817, z0 + 0.84, "JJ_DarkBronze")
    mb.add_quad((-5.32, 1.168, z0 + 0.92), (-4.68, 1.168, z0 + 0.92), (-4.68, 1.168, z0 + 1.22), (-5.32, 1.168, z0 + 1.22), "JJ_Tex_SheetMusic")
    mb.add_box(-5.45, -4.55, 0.36, 0.70, z0 + 0.45, z0 + 0.50, "JJ_Walnut")         # Piano bench
    for bu in (-5.38, -4.62): mb.add_box(bu - 0.03, bu + 0.03, 0.40, 0.66, z0, z0 + 0.448, "JJ_Walnut")

    # =========================================================================
    # ROOM 3: OPENING MINDS THROUGH ART (OMA) CREATIVE STUDIO & GALLERY (U = -18.0..-8.1, V = -4.4..+9.2)
    # =========================================================================
    add_framed_art(mb, "-v", V_NN - TW - tl, -8.40, 1.85, 1.98, 1.15, "JJ_Tex_OMAPoster", "JJ_OakWood")
    add_framed_art(mb, "-u", -7.99, 3.20, 1.72, 1.05, 1.28, "JJ_Tex_ArtSunflowers", "JJ_OakWood")
    # 2 Large Bright Daylight OMA Watercolor Tables w/ Paint Palettes, Paper Pads & 8 Curved Chairs!
    for tv_c in (-1.2, 2.4):
        mb.add_box(-15.2, -11.4, tv_c - 0.65, tv_c + 0.65, z0 + 0.72, z0 + 0.77, "JJ_OakWood")
        for lu in (-15.05, -11.55):
            for lv in (tv_c - 0.55, tv_c + 0.55): mb.add_box(lu - 0.035, lu + 0.035, lv - 0.035, lv + 0.035, z0, z0 + 0.718, "JJ_DarkBronze")
        for pu in (-14.4, -12.2):
            mb.add_box(pu - 0.24, pu + 0.24, tv_c - 0.20, tv_c + 0.20, z0 + 0.772, z0 + 0.785, "JJ_Porcelain")  # Watercolor pad
            mb.add_cyl(pu + 0.34, tv_c, 0.045, z0 + 0.772, z0 + 0.89, "JJ_PaintBlue" if pu < -13 else "JJ_PaintYellow", segs=8)
            _add_curved_chair(mb, pu, tv_c - 0.92, z0, facing="+v", mat="JJ_SofaSage")
            _add_curved_chair(mb, pu, tv_c + 0.92, z0, facing="-v", mat="JJ_SofaCream")
    # 3 Freestanding Wooden A-Frame Art Easels showcasing vibrant OMA participant paintings!
    _add_easel(mb, -16.8, 0.6, z0, "JJ_Tex_ArtSunflowers", facing="+u")
    _add_easel(mb, -12.4, 7.6, z0, "JJ_Tex_ArtLandscape", facing="-v")
    _add_easel(mb, -5.2, 7.6, z0, "JJ_Tex_ArtAbstract", facing="-v")

    # =========================================================================
    # ROOM 4: COMMUNAL FAMILY DINING ROOM & SHAKER WARMING KITCHEN (U = +3.0..+9.3, V = -8.4..+5.5)
    # =========================================================================
    # 4 Round Oak Family Dining Tables w/ Floral Centerpieces & 4 Curved Chairs each!
    for (du, dv) in [(5.4, -5.8), (7.9, -5.8), (5.4, -2.0), (7.9, -2.0)]:
        mb.add_cyl(du, dv, 0.74, z0 + 0.72, z0 + 0.77, "JJ_OakWood", segs=18)
        mb.add_cyl(du, dv, 0.08, z0, z0 + 0.718, "JJ_Walnut", segs=10)
        mb.add_cyl(du, dv, 0.32, z0, z0 + 0.04, "JJ_Walnut", segs=14)
        mb.add_lathe(du, dv, [(z0 + 0.772, 0.05), (z0 + 0.90, 0.08), (z0 + 0.96, 0.04)], "JJ_PillowCoral", segs=10)
        for (cu, cv, fc) in [(du - 0.95, dv, "+u"), (du + 0.95, dv, "-u"), (du, dv - 0.95, "+v"), (du, dv + 0.95, "-v")]:
            _add_curved_chair(mb, cu, cv, z0, facing=fc, mat="JJ_SofaSage")
    # Shaker Cream/Oak Family Warming Kitchen along North wall (U = +3.0..+9.2, V = +4.8..+5.5) + Center Granite Serving Island!
    mb.add_box(3.05, 7.235, 5.48, 5.53, z0 + 0.912, 1.22, "JJ_SubwayTile")           # Subway backsplash strictly below 1.24m window sill!
    mb.add_box(5.42, 5.88, 5.48, 5.53, 1.225, z0 + 1.65, "JJ_SubwayTile")            # Full-height subway pier between windows!
    mb.add_box(7.24, 8.95, 5.48, 5.53, z0 + 0.912, z0 + 1.65, "JJ_SubwayTile")       # Subway tile behind fridge bay!
    mb.add_box(3.10, 7.50, 4.82, 5.47, z0 + 0.08, z0 + 0.86, "JJ_CreamCab")          # Base cabinets
    mb.add_box(3.14, 7.46, 4.88, 5.45, z0, z0 + 0.08, "JJ_DarkBronze")               # Toe-kick
    for k in range(5):
        ku = 3.18 + k * 0.86
        mb.add_box(ku, ku + 0.80, 4.795, 4.818, z0 + 0.14, z0 + 0.80, "JJ_CreamCab")
        mb.add_box(ku + 0.36, ku + 0.44, 4.775, 4.793, z0 + 0.62, z0 + 0.74, "JJ_Brass")
    mb.add_box(3.06, 7.54, 4.76, 5.48, z0 + 0.86, z0 + 0.91, "JJ_Granite")
    # Twin Brushed-Chrome Coffee & Tea Urns + Stainless Double-Door Refrigerator (U=7.6..8.7)
    for cu_u in (4.20, 4.85):
        mb.add_cyl(cu_u, 5.15, 0.14, z0 + 0.912, z0 + 1.38, "JJ_Chrome", segs=12)
        mb.add_cyl(cu_u, 5.15, 0.15, z0 + 1.382, z0 + 1.42, "JJ_DarkBronze", segs=12)
    mb.add_box(7.65, 8.65, 4.78, 5.46, z0, z0 + 2.02, "JJ_Chrome")                   # Stainless fridge
    mb.add_box(8.13, 8.17, 4.76, 4.778, z0 + 0.06, z0 + 1.98, "JJ_DarkBronze")       # Fridge door seam
    # Center Kitchen Granite Serving Island w/ Undermount Porcelain Sink & Curved Chrome Gooseneck Faucet!
    mb.add_box(4.20, 7.60, 2.75, 3.65, z0 + 0.08, z0 + 0.86, "JJ_OakWood")
    mb.add_box(4.26, 7.54, 2.82, 3.58, z0, z0 + 0.08, "JJ_DarkBronze")
    mb.add_box(4.14, 7.66, 2.70, 3.70, z0 + 0.86, z0 + 0.91, "JJ_Granite")
    _add_faucet(mb, 5.90, 3.20, z0 + 0.912, facing="-v")

    # =========================================================================
    # ROOM 5: GAMES, TRIVIA & BINGO ACTIVITY PARLOR + ENCLOSED OAK STAIRCASE (U = +9.6..+17.6, V = -6.1..+5.5)
    # =========================================================================
    add_framed_art(mb, "+u", 9.53, -4.30, 1.72, 1.90, 1.24, "JJ_Tex_Schedule", "JJ_OakWood")
    # Large Games/Bingo Activity Table w/ Crisp BINGO Cards & 6 Padded Chairs!
    mb.add_box(12.2, 15.8, -3.6, -1.6, z0 + 0.72, z0 + 0.77, "JJ_OakWood")
    for lu in (12.35, 15.65):
        for lv in (-3.45, -1.75): mb.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, z0, z0 + 0.718, "JJ_Walnut")
    for bu in (12.85, 14.0, 15.15):
        mb.add_quad((bu - 0.24, -3.15, z0 + 0.775), (bu + 0.24, -3.15, z0 + 0.775), (bu + 0.24, -2.58, z0 + 0.775), (bu - 0.24, -2.58, z0 + 0.775), "JJ_Tex_Bingo")
        mb.add_quad((bu + 0.24, -2.05, z0 + 0.775), (bu - 0.24, -2.05, z0 + 0.775), (bu - 0.24, -2.62, z0 + 0.775), (bu + 0.24, -2.62, z0 + 0.775), "JJ_Tex_Bingo")
        _add_curved_chair(mb, bu, -3.92, z0, facing="+v", mat="JJ_SofaSage")
        _add_curved_chair(mb, bu, -1.28, z0, facing="-v", mat="JJ_SofaCream")
    # Open-Front Stocked Games & Bookcase on West-North wall of Games Parlor (U=9.6..10.1, V=1.8..3.8)
    mb.add_box(9.55, 9.60, 1.80, 3.80, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.605, 10.08, 1.80, 1.86, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.605, 10.08, 3.74, 3.80, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.55, 10.08, 1.80, 3.80, z0 + 1.882, z0 + 1.93, "JJ_OakWood")
    for sh in range(4):
        sz = z0 + 0.20 + sh * 0.42
        mb.add_box(9.605, 10.06, 1.865, 3.735, sz, sz + 0.03, "JJ_OakWood")
        for bk in range(8):
            by = 1.96 + bk * 0.21
            mb.add_box(9.65, 10.02, by, by + 0.15, sz + 0.035, sz + 0.28, "JJ_PaintBlue" if bk % 3 == 0 else ("JJ_PillowCoral" if bk % 3 == 1 else "JJ_PillowGold"))
    # 15-Step Oak Staircase w/ Twin Solid Walnut Stringers & White Balusters (U=15.0 -> 10.8, V = 3.4..5.2, Z = 0.08 -> 3.18m!)
    for st in range(15):
        su = 15.05 - st * 0.28
        sz = z0 + (st + 1) * ((Z_F2 - z0) / 15.0)
        mb.add_box(su - 0.26, su, 3.45, 5.15, sz - 0.05, sz, "JJ_OakWood")
        mb.add_box(su - 0.14, su - 0.10, 3.36, 3.40, sz + 0.002, sz + 0.88, "JJ_WhiteTrim")  # Vertical stair balusters
    # Twin angled solid walnut stringers supporting all 15 treads!
    for sv_s in (3.55, 5.02):
        mb.add_quad((15.05, sv_s, z0), (10.85, sv_s, Z_F2 - 0.22), (10.85, sv_s, Z_F2 - 0.04), (15.05, sv_s, z0 + 0.16), "JJ_Walnut")
        mb.add_quad((10.85, sv_s + 0.06, Z_F2 - 0.22), (15.05, sv_s + 0.06, z0), (15.05, sv_s + 0.06, z0 + 0.16), (10.85, sv_s + 0.06, Z_F2 - 0.04), "JJ_Walnut")
    # Grounded Walnut Bottom Newel + Continuous Sloped Walnut Handrail
    mb.add_box(15.10, 15.24, 3.32, 3.46, z0, z0 + 1.06, "JJ_Walnut")
    mb.add_quad((10.80, 3.38, Z_F2 + 0.94), (15.17, 3.38, z0 + 0.96), (15.17, 3.38, z0 + 1.03), (10.80, 3.38, Z_F2 + 1.01), "JJ_Walnut")

    # =========================================================================
    # ROOM 6: ACCESSIBLE SENIOR ADA RESTROOM (U = -3.08..+2.79, V = +1.95..+5.54, Frosted North Window!)
    # =========================================================================
    # Full 4-wall warm subway-tile wainscot (Z = z0..1.42m, strictly below frosted window at 1.45m!) + sage bullnose cap
    mb.add_box(-3.08, -3.05, 1.95, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.08, -3.04, 1.95, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(2.76, 2.79, 1.95, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(2.75, 2.79, 1.95, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(-3.04, 2.75, 5.50, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.04, 2.75, 5.49, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(-3.04, 1.34, 1.95, 1.98, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.04, 1.34, 1.95, 1.99, 1.402, 1.45, "JJ_WainscotCap")
    # Articulated 2-Sink Oak & Granite Accessible Vanity along South-West wall (U=-2.6..+0.4, V=2.00..2.65)
    mb.add_box(-2.56, 0.36, 2.02, 2.58, z0, z0 + 0.08, "JJ_DarkBronze")
    mb.add_box(-2.60, 0.40, 2.00, 2.65, z0 + 0.08, z0 + 0.76, "JJ_OakWood")
    for k in range(4):
        ku = -2.52 + k * 0.74
        mb.add_box(ku, ku + 0.68, 2.652, 2.675, z0 + 0.13, z0 + 0.70, "JJ_OakWood")
        hu = ku + 0.58 if k % 2 == 0 else ku + 0.10
        mb.add_box(hu - 0.012, hu + 0.012, 2.677, 2.70, z0 + 0.48, z0 + 0.64, "JJ_Chrome")
    mb.add_box(-2.64, 0.44, 1.99, 2.69, z0 + 0.76, z0 + 0.82, "JJ_Granite")
    for su in (-1.85, -0.35):
        _add_faucet(mb, su, 2.34, z0 + 0.822, facing="+v")
        mb.add_box(su - 0.42, su + 0.42, 1.992, 2.022, z0 + 1.12, z0 + 2.02, "JJ_OakWood")
        mb.add_quad((su + 0.37, 2.026, z0 + 1.17), (su - 0.37, 2.026, z0 + 1.17), (su - 0.37, 2.026, z0 + 1.97), (su + 0.37, 2.026, z0 + 1.97), "JJ_Mirror")
    # Brushed-Stainless Towel Dispenser (dark bottom slot) & Waste Bin (dark top chute) clearly visible on North wall (U=0.80..1.35)!
    mb.add_box(0.86, 1.24, 5.31, 5.49, z0 + 1.18, z0 + 1.56, "JJ_Chrome")
    mb.add_box(0.92, 1.18, 5.31, 5.41, z0 + 1.15, z0 + 1.178, "JJ_DarkBronze")
    mb.add_box(0.80, 1.30, 5.18, 5.49, z0, z0 + 0.56, "JJ_Chrome")
    mb.add_box(0.86, 1.24, 5.24, 5.44, z0 + 0.562, z0 + 0.585, "JJ_DarkBronze")
    # Pilastered Wide-Open ADA Stall 1 (door hinged on North pilaster so sculpted toilet & BOTH chrome grab bars are 100% unobstructed!)
    mb.add_box(-3.04, -1.24, 3.74, 3.80, z0 + 0.24, z0 + 1.96, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 3.70, 3.92, z0, z0 + 2.04, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 5.26, 5.48, z0, z0 + 2.04, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 3.70, 5.48, z0 + 2.045, z0 + 2.12, "JJ_StallTan")
    mb.add_box(-1.135, -0.22, 5.36, 5.42, z0 + 0.24, z0 + 1.94, "JJ_StallTan")  # Wide-open North-hinged ADA door!
    _add_toilet(mb, -3.00, 4.62, z0, facing="+u")
    mb.add_cyl(-2.98, 3.95, 0.022, 4.45, z0 + 0.86, "JJ_Chrome", segs=8, axis="v")
    mb.add_cyl(-2.95, -1.90, 0.022, 5.40, z0 + 0.86, "JJ_Chrome", segs=8, axis="u")
