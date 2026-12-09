"""Detailed, zero-SAT cooperative house furniture library for Marwood Cooperative (FID 827)."""
import math
from marwood_core import to_world


def _add_rounded_pillow_box(mg, uc, vc, z0, facing, f0, f1, s0, s1, za, zb, mat, bevel=0.045):
    """Emit a smoothly beveled/chamfered plush cushion prism (no razor-sharp 90-degree LEGO edges!)."""
    def pt(f, s, z):
        if facing == "+u":
            return (uc + f, vc + s, z0 + z)
        elif facing == "-u":
            return (uc - f, vc - s, z0 + z)
        elif facing == "+v":
            return (uc - s, vc + f, z0 + z)
        else:
            return (uc + s, vc - f, z0 + z)

    b = min(bevel, (f1 - f0) * 0.28, (s1 - s0) * 0.28, (zb - za) * 0.35)
    # 3 stacked bevel slices (bottom chamfer -> full waist -> top chamfer) using clean outward quads!
    rings = [
        (f0 + b, f1 - b, s0 + b, s1 - b, za),
        (f0,     f1,     s0,     s1,     za + b),
        (f0,     f1,     s0,     s1,     zb - b),
        (f0 + b, f1 - b, s0 + b, s1 - b, zb),
    ]
    # Note: local (f, s, z) is ALWAYS right-handed (f x s = +z) for all 4 facing directions!
    # Verify: +u -> (u,v,z); -u -> (-u,-v,z); +v -> (-u_is_s, +v_is_f => f=(0,1), s=(-1,0), f x s = +z!); -v -> (s=+u, f=-v => f=(0,-1), s=(1,0), f x s = +z!)
    def ring_pts(r):
        fa, fb, sa, sb, z = r
        return [pt(fa, sa, z), pt(fb, sa, z), pt(fb, sb, z), pt(fa, sb, z)]

    rp = [ring_pts(r) for r in rings]
    for k in range(3):
        a, b_r = rp[k], rp[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            mg.add_quad(a[i], a[j], b_r[j], b_r[i], mat)
    # Bottom & top caps
    mg.add_quad(rp[0][0], rp[0][3], rp[0][2], rp[0][1], mat)
    mg.add_quad(rp[3][0], rp[3][1], rp[3][2], rp[3][3], mat)


def add_plush_sofa(mg, uc, vc, z0, facing="+u", length=2.05, depth=0.88, mat="MRW_SofaLeather"):
    """Plush softly-beveled sofa with rolled rounded armrests, contoured cushions, FULL-HEIGHT closed rear panel & plump tilted throw pillows!"""
    hl = length * 0.5
    hd = depth * 0.5
    arm_w = 0.16

    def loc(f0, f1, s0, s1, za, zb, m):
        if facing == "+u":
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "+v":
            mg.add_box(uc + s0, uc + s1, vc + f0, vc + f1, z0 + za, z0 + zb, m)
        elif facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, m)

    # 4 tapered dark-oak legs (Z = 0.00..0.11)
    for sf in (-hd + 0.08, hd - 0.08):
        for ss in (-hl + 0.09, hl - 0.09):
            loc(sf - 0.032, sf + 0.032, ss - 0.032, ss + 0.032, 0.00, 0.11, "MRW_DarkWood")
    # Solid lower base deck (Z = 0.11..0.28)
    _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd, hd, -hl, hl, 0.11, 0.28, mat, bevel=0.025)
    # Full-height closed rear back panel (softly rounded top edge, inset cleanly between armrests!)
    _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd, -hd + 0.15, -hl + arm_w, hl - arm_w, 0.28, 0.85, mat, bevel=0.04)
    # Softly rolled rounded armrests on left & right (full depth -hd..hd, Z = 0.28..0.68)
    _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd, hd, -hl, -hl + arm_w, 0.28, 0.68, mat, bevel=0.055)
    _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd, hd, hl - arm_w, hl, 0.28, 0.68, mat, bevel=0.055)

    # Smoothly beveled plush seat & backrest cushions (zero sharp boxy steps!)
    n_cush = 3 if length > 1.55 else (2 if length > 1.05 else 1)
    cw = (length - 2 * arm_w - 0.024 * (n_cush + 1)) / n_cush
    for i in range(n_cush):
        sa = -hl + arm_w + 0.024 + i * (cw + 0.024)
        sb = sa + cw
        _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd + 0.155, hd - 0.015, sa, sb, 0.282, 0.455, mat, bevel=0.048)
        _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd + 0.155, -hd + 0.34, sa + 0.01, sb - 0.01, 0.458, 0.82, mat, bevel=0.055)

    # Plump softly-rounded diamond-contoured throw pillows tucked cleanly at sofa corners (zero stiff brick blocks!)
    if length > 1.55:
        _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd + 0.345, -hd + 0.47, -hl + arm_w + 0.04, -hl + arm_w + 0.36, 0.46, 0.72, "MRW_BeddingCream", bevel=0.055)
        _add_rounded_pillow_box(mg, uc, vc, z0, facing, -hd + 0.345, -hd + 0.47, hl - arm_w - 0.36, hl - arm_w - 0.04, 0.46, 0.72, "MRW_BeddingBurgundy", bevel=0.055)


def add_dining_chair(mg, uc, vc, z0, facing="+u", wood="MRW_OakFurn", seat_mat="MRW_SofaLeather"):
    """Curved-back solid-oak co-op dining chair with upholstered seat & ladder-slat backrest."""
    def loc(f0, f1, s0, s1, za, zb, m):
        if facing == "+u":
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "+v":
            mg.add_box(uc + s0, uc + s1, vc + f0, vc + f1, z0 + za, z0 + zb, m)
        elif facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, m)

    # 4 legs (Z = 0.00..0.44)
    for sf in (-0.19, 0.19):
        for ss in (-0.19, 0.19):
            loc(sf - 0.022, sf + 0.022, ss - 0.022, ss + 0.022, 0.00, 0.44, wood)
    # Seat frame & upholstered pad (pad starts cleanly in front of rear stiles at -0.175 -> 0 SAT!)
    loc(-0.22, 0.22, -0.22, 0.22, 0.44, 0.47, wood)
    loc(-0.175, 0.20, -0.20, 0.20, 0.47, 0.50, seat_mat)
    # Two rear stiles rising to Z = 0.90 + 3 horizontal curved backrest slats
    loc(-0.22, -0.18, -0.21, -0.17, 0.47, 0.90, wood)
    loc(-0.22, -0.18, 0.17, 0.21, 0.47, 0.90, wood)
    for zs in (0.58, 0.70, 0.82):
        loc(-0.215, -0.185, -0.17, 0.17, zs, zs + 0.065, wood)


def add_study_desk(mg, uc, vc, z0, facing="+u", with_cad=True):
    """Student oak study desk with 3-drawer pedestal, monitor, keyboard, desk lamp & ergonomic chair."""
    def loc(f0, f1, s0, s1, za, zb, m):
        if facing == "+u":
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "+v":
            mg.add_box(uc + s0, uc + s1, vc + f0, vc + f1, z0 + za, z0 + zb, m)
        elif facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, m)

    # Tabletop (1.28 m x 0.64 m, Z = 0.72..0.76)
    loc(-0.32, 0.32, -0.64, 0.64, 0.72, 0.76, "MRW_OakFurn")
    # Right 3-drawer pedestal (s = 0.24..0.60, Z = 0.00..0.72) + brass pulls
    loc(-0.29, 0.29, 0.24, 0.60, 0.00, 0.72, "MRW_OakFurn")
    for dz in (0.12, 0.34, 0.56):
        loc(0.29, 0.31, 0.27, 0.57, dz - 0.08, dz + 0.08, "MRW_DarkWood")
        loc(0.31, 0.325, 0.38, 0.46, dz - 0.01, dz + 0.015, "MRW_Brass")
    # Left end panel (s = -0.60..-0.55) & modesty back panel (f = -0.30..-0.27)
    loc(-0.29, 0.29, -0.60, -0.55, 0.00, 0.72, "MRW_OakFurn")
    loc(-0.30, -0.27, -0.55, 0.24, 0.24, 0.72, "MRW_OakFurn")
    # Monitor + keyboard + mouse on desk top (screen texture applied directly to bezel front face -> 0 SAT!)
    loc(-0.22, -0.10, -0.12, 0.12, 0.76, 0.78, "MRW_BlackMatte")
    loc(-0.18, -0.14, -0.03, 0.03, 0.78, 0.88, "MRW_BlackMatte")
    screen_face = {"+u": 1, "-u": 0, "+v": 3, "-v": 2}[facing]
    fm_mon = {screen_face: "MRW_Tex_CAD"} if with_cad else None
    if facing == "+u":
        mg.add_box(uc - 0.17, uc - 0.13, vc - 0.28, vc + 0.28, z0 + 0.88, z0 + 1.22, "MRW_BlackMatte", fm_mon)
    elif facing == "-u":
        mg.add_box(uc + 0.13, uc + 0.17, vc - 0.28, vc + 0.28, z0 + 0.88, z0 + 1.22, "MRW_BlackMatte", fm_mon)
    elif facing == "+v":
        mg.add_box(uc - 0.28, uc + 0.28, vc - 0.17, vc - 0.13, z0 + 0.88, z0 + 1.22, "MRW_BlackMatte", fm_mon)
    elif facing == "-v":
        mg.add_box(uc - 0.28, uc + 0.28, vc + 0.13, vc + 0.17, z0 + 0.88, z0 + 1.22, "MRW_BlackMatte", fm_mon)
    # Keyboard & mouse + desk lamp on left
    loc(0.04, 0.18, -0.22, 0.12, 0.76, 0.785, "MRW_BlackMatte")
    loc(0.07, 0.16, 0.18, 0.24, 0.76, 0.785, "MRW_BlackMatte")
    loc(-0.22, -0.08, -0.54, -0.40, 0.76, 0.79, "MRW_Brass")
    loc(-0.17, -0.13, -0.49, -0.45, 0.79, 1.12, "MRW_Brass")
    loc(-0.23, -0.07, -0.55, -0.39, 1.12, 1.24, "MRW_BeddingCream")
    # Pulled-in study chair facing the desk (opposite facing dir!)
    opp = {"+u": "-u", "-u": "+u", "+v": "-v", "-v": "+v"}[facing]
    du = 0.56 if facing == "+u" else (-0.56 if facing == "-u" else 0.0)
    dv = 0.56 if facing == "+v" else (-0.56 if facing == "-v" else 0.0)
    add_dining_chair(mg, uc + du, vc + dv, z0, facing=opp, wood="MRW_DarkWood", seat_mat="MRW_SofaFabric")


def add_bed(mg, uc, vc, z0, head_dir="-u", duvet="MRW_BeddingNavy", bunk=False):
    """Brotherhood twin bed (or stacked bunk bed with wooden ladder!), slatted oak headboard & plush pillow.
    head_dir: direction from foot toward headboard ('+u', '-u', '+v', '-v').
    """
    hl = 0.98  # 1.96 m length
    hw = 0.52  # 1.04 m width

    def loc(h0, h1, s0, s1, za, zb, m):
        """h in [-hl, +hl] (+hl = headboard end, -hl = footboard end); s in [-hw, +hw]."""
        if head_dir == "+u":
            mg.add_box(uc + h0, uc + h1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif head_dir == "-u":
            mg.add_box(uc - h1, uc - h0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif head_dir == "+v":
            mg.add_box(uc + s0, uc + s1, vc + h0, vc + h1, z0 + za, z0 + zb, m)
        elif head_dir == "-v":
            mg.add_box(uc + s0, uc + s1, vc - h1, vc - h0, z0 + za, z0 + zb, m)

    post_h = 1.92 if bunk else 1.08
    foot_h = 1.92 if bunk else 0.68
    # 4 sturdy corner oak posts
    for sh in (-hl, hl - 0.07):
        ph = post_h if sh > 0 else foot_h
        for ss in (-hw, hw - 0.07):
            loc(sh, sh + 0.07, ss, ss + 0.07, 0.00, ph, "MRW_OakFurn")
    # Slatted headboard & footboard rails
    loc(hl - 0.06, hl - 0.01, -hw + 0.07, hw - 0.07, 0.45, 1.04, "MRW_OakFurn")
    loc(-hl + 0.01, -hl + 0.06, -hw + 0.07, hw - 0.07, 0.30, 0.64, "MRW_OakFurn")

    levels = [0.28, 1.32] if bunk else [0.28]
    for zb in levels:
        # Side rails + mattress + crisp folded duvet + plump pillow
        loc(-hl + 0.07, hl - 0.07, -hw + 0.01, -hw + 0.06, zb, zb + 0.14, "MRW_OakFurn")
        loc(-hl + 0.07, hl - 0.07, hw - 0.06, hw - 0.01, zb, zb + 0.14, "MRW_OakFurn")
        loc(-hl + 0.07, hl - 0.07, -hw + 0.06, hw - 0.06, zb + 0.04, zb + 0.24, "MRW_BeddingCream")
        loc(-hl + 0.07, hl - 0.56, -hw + 0.05, hw - 0.05, zb + 0.24, zb + 0.29, duvet)
        loc(hl - 0.50, hl - 0.12, -hw + 0.12, hw - 0.12, zb + 0.24, zb + 0.36, "MRW_BeddingCream")
    if bunk:
        # Safety guardrail + 4-rung oak ladder on side s = +hw!
        loc(-hl + 0.07, hl - 0.52, hw - 0.06, hw - 0.01, 1.66, 1.84, "MRW_OakFurn")
        loc(hl - 0.52, hl - 0.46, hw, hw + 0.05, 0.00, 1.84, "MRW_OakFurn")
        loc(hl - 0.16, hl - 0.10, hw, hw + 0.05, 0.00, 1.84, "MRW_OakFurn")
        for zr in (0.34, 0.72, 1.10, 1.48):
            loc(hl - 0.46, hl - 0.16, hw + 0.005, hw + 0.045, zr, zr + 0.04, "MRW_OakFurn")


def add_dresser(mg, uc, vc, z0, facing="+u", width=0.92, depth=0.46, height=1.06):
    """4-drawer solid-oak brotherhood dresser with raised drawer fronts & brass pulls."""
    hw, hd = width * 0.5, depth * 0.5

    def loc(f0, f1, s0, s1, za, zb, m):
        if facing == "+u":
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "+v":
            mg.add_box(uc + s0, uc + s1, vc + f0, vc + f1, z0 + za, z0 + zb, m)
        elif facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, m)

    loc(-hd, hd, -hw, hw, 0.06, height - 0.04, "MRW_OakFurn")
    loc(-hd - 0.02, hd + 0.02, -hw - 0.02, hw + 0.02, height - 0.04, height, "MRW_DarkWood")
    for sf in (-hd + 0.05, hd - 0.05):
        for ss in (-hw + 0.05, hw - 0.05):
            loc(sf - 0.03, sf + 0.03, ss - 0.03, ss + 0.03, 0.00, 0.06, "MRW_DarkWood")
    # 4 recessed drawer faces + twin brass pulls
    dh = (height - 0.16) / 4.0
    for k in range(4):
        za = 0.09 + k * dh
        zb = za + dh - 0.022
        loc(hd, hd + 0.018, -hw + 0.05, hw - 0.05, za, zb, "MRW_DarkWood")
        zm = 0.5 * (za + zb)
        loc(hd + 0.018, hd + 0.032, -0.22, -0.14, zm - 0.012, zm + 0.012, "MRW_Brass")
        loc(hd + 0.018, hd + 0.032, 0.14, 0.22, zm - 0.012, zm + 0.012, "MRW_Brass")


def add_bookcase(mg, uc, vc, z0, facing="+u", width=1.15, depth=0.34, height=1.78):
    """Open solid-oak Tudor bookcase with 4 shelves stocked with colorful Purdue textbooks & trophies."""
    hw, hd = width * 0.5, depth * 0.5

    def loc(f0, f1, s0, s1, za, zb, m):
        if facing == "+u":
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc + s0, vc + s1, z0 + za, z0 + zb, m)
        elif facing == "+v":
            mg.add_box(uc + s0, uc + s1, vc + f0, vc + f1, z0 + za, z0 + zb, m)
        elif facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, m)

    # Back, sides, crown & 4 shelves (zero overlap!)
    loc(-hd, -hd + 0.03, -hw, hw, 0.00, height, "MRW_OakFurn")
    loc(-hd + 0.03, hd, -hw, -hw + 0.04, 0.00, height, "MRW_OakFurn")
    loc(-hd + 0.03, hd, hw - 0.04, hw, 0.00, height, "MRW_OakFurn")
    loc(-hd + 0.03, hd, -hw + 0.04, hw - 0.04, 0.00, 0.08, "MRW_OakFurn")
    loc(-hd - 0.02, hd + 0.03, -hw - 0.03, hw + 0.03, height, height + 0.05, "MRW_DarkWood")
    bmats = ["MRW_BookBlue", "MRW_BookRed", "MRW_BookGold", "MRW_BeddingForest", "MRW_DarkWood"]
    for idx, sz in enumerate((0.46, 0.86, 1.26, 1.66)):
        loc(-hd + 0.03, hd - 0.01, -hw + 0.04, hw - 0.04, sz - 0.03, sz, "MRW_OakFurn")
        # Row of books on shelf below
        z_bk = sz - 0.38 if idx == 0 else (sz - 0.40)
        for k in range(7):
            sb = -hw + 0.08 + k * 0.13
            if sb + 0.09 < hw - 0.06:
                bh = 0.22 + ((k + idx) % 3) * 0.035
                loc(-hd + 0.06, hd - 0.06, sb, sb + 0.085, z_bk, z_bk + bh, bmats[(k + idx) % len(bmats)])


def add_pool_table(mg, uc, vc, z0):
    """Regulation green-felt cooperative billiards table oriented along u (2.28m x 1.26m)."""
    # 4 carved dark-oak legs + lower stretcher
    for du in (-0.88, 0.88):
        for dv in (-0.44, 0.44):
            mg.add_box(uc + du - 0.07, uc + du + 0.07, vc + dv - 0.07, vc + dv + 0.07, z0, z0 + 0.62, "MRW_DarkWood")
    # Main slate cabinet apron
    mg.add_box(uc - 1.12, uc + 1.12, vc - 0.62, vc + 0.62, z0 + 0.62, z0 + 0.78, "MRW_OakFurn")
    # Green baize playing felt surface (strictly inside oak cushion rails -> 0 SAT!)
    mg.add_box(uc - 1.00, uc + 1.00, vc - 0.50, vc + 0.50, z0 + 0.78, z0 + 0.805, "MRW_PoolFelt")
    # 4 perimeter oak cushion rails
    mg.add_box(uc - 1.14, uc + 1.14, vc - 0.64, vc - 0.50, z0 + 0.78, z0 + 0.85, "MRW_DarkWood")
    mg.add_box(uc - 1.14, uc + 1.14, vc + 0.50, vc + 0.64, z0 + 0.78, z0 + 0.85, "MRW_DarkWood")
    mg.add_box(uc - 1.14, uc - 1.00, vc - 0.50, vc + 0.50, z0 + 0.78, z0 + 0.85, "MRW_DarkWood")
    mg.add_box(uc + 1.00, uc + 1.14, vc - 0.50, vc + 0.50, z0 + 0.78, z0 + 0.85, "MRW_DarkWood")
    # 6 brass corner/side pocket collars + cue sticks resting on felt + racked billiard balls!
    for du in (-1.03, 0.0, 1.03):
        for dv in (-0.53, 0.53):
            mg.add_cyl(uc + du, vc + dv, 0.055, z0 + 0.85, z0 + 0.865, "MRW_BlackMatte", segs=8)
    # Racked smooth 12-segment billiard balls triangle at uc + 0.45 + cue ball at uc - 0.52
    bcols = ["MRW_BookGold", "MRW_BookRed", "MRW_BookBlue", "MRW_BlackMatte", "MRW_RedBench"]
    for row in range(3):
        for col in range(row + 1):
            bu = uc + 0.38 + row * 0.066
            bv = vc + (col - row * 0.5) * 0.066
            mg.add_lathe(bu, bv, [(z0 + 0.805, 0.012), (z0 + 0.818, 0.025), (z0 + 0.834, 0.029),
                                  (z0 + 0.850, 0.024), (z0 + 0.862, 0.010)], bcols[(row + col) % 5], segs=12)
    mg.add_lathe(uc - 0.52, vc, [(z0 + 0.805, 0.012), (z0 + 0.818, 0.025), (z0 + 0.834, 0.029),
                                 (z0 + 0.850, 0.024), (z0 + 0.862, 0.010)], "MRW_Porcelain", segs=12)
    # Cue stick resting neatly across rail clear of side pocket!
    mg.add_box(uc - 0.88, uc - 0.10, vc - 0.615, vc - 0.592, z0 + 0.852, z0 + 0.874, "MRW_OakFurn")


def add_framed_art(mg, face, wall_face_pos, s_center, z_center, width, height, tex_mat, frame_mat="MRW_DarkWood"):
    """Mount framed artwork / whiteboard / composite / TV strictly proud of wall (4-piece frame + recessed canvas -> 0 SAT!)."""
    hw, hh = width * 0.5, height * 0.5
    ft = 0.032
    d = 0.022
    if face == "+u":
        mg.add_box(wall_face_pos, wall_face_pos + d, s_center - hw - ft, s_center + hw + ft, z_center - hh - ft, z_center - hh, frame_mat)
        mg.add_box(wall_face_pos, wall_face_pos + d, s_center - hw - ft, s_center + hw + ft, z_center + hh, z_center + hh + ft, frame_mat)
        mg.add_box(wall_face_pos, wall_face_pos + d, s_center - hw - ft, s_center - hw, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(wall_face_pos, wall_face_pos + d, s_center + hw, s_center + hw + ft, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(wall_face_pos, wall_face_pos + 0.012, s_center - hw, s_center + hw, z_center - hh, z_center + hh, frame_mat, face_mats={1: tex_mat})
    elif face == "-u":
        mg.add_box(wall_face_pos - d, wall_face_pos, s_center - hw - ft, s_center + hw + ft, z_center - hh - ft, z_center - hh, frame_mat)
        mg.add_box(wall_face_pos - d, wall_face_pos, s_center - hw - ft, s_center + hw + ft, z_center + hh, z_center + hh + ft, frame_mat)
        mg.add_box(wall_face_pos - d, wall_face_pos, s_center - hw - ft, s_center - hw, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(wall_face_pos - d, wall_face_pos, s_center + hw, s_center + hw + ft, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(wall_face_pos - 0.012, wall_face_pos, s_center - hw, s_center + hw, z_center - hh, z_center + hh, frame_mat, face_mats={0: tex_mat})
    elif face == "+v":
        mg.add_box(s_center - hw - ft, s_center + hw + ft, wall_face_pos, wall_face_pos + d, z_center - hh - ft, z_center - hh, frame_mat)
        mg.add_box(s_center - hw - ft, s_center + hw + ft, wall_face_pos, wall_face_pos + d, z_center + hh, z_center + hh + ft, frame_mat)
        mg.add_box(s_center - hw - ft, s_center - hw, wall_face_pos, wall_face_pos + d, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(s_center + hw, s_center + hw + ft, wall_face_pos, wall_face_pos + d, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(s_center - hw, s_center + hw, wall_face_pos, wall_face_pos + 0.012, z_center - hh, z_center + hh, frame_mat, face_mats={3: tex_mat})
    elif face == "-v":
        mg.add_box(s_center - hw - ft, s_center + hw + ft, wall_face_pos - d, wall_face_pos, z_center - hh - ft, z_center - hh, frame_mat)
        mg.add_box(s_center - hw - ft, s_center + hw + ft, wall_face_pos - d, wall_face_pos, z_center + hh, z_center + hh + ft, frame_mat)
        mg.add_box(s_center - hw - ft, s_center - hw, wall_face_pos - d, wall_face_pos, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(s_center + hw, s_center + hw + ft, wall_face_pos - d, wall_face_pos, z_center - hh, z_center + hh, frame_mat)
        mg.add_box(s_center - hw, s_center + hw, wall_face_pos - 0.012, wall_face_pos, z_center - hh, z_center + hh, frame_mat, face_mats={2: tex_mat})
