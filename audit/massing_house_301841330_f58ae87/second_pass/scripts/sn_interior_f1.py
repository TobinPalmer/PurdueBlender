import math, random
from sn_common import MeshBuilder, add_area_light
from sn_exterior_shell import (
    U_W, U_CW, U_CE, U_E, V_S_W, V_S_C, V_S_E, V_N_M, V_N_E,
    T_WALL, Z_F1,
)

def add_curved_chair(mb, cu, cv, z0, yaw_deg=0.0, seat_mk="oak_trim", back_mk="oak_trim", leg_mk="oak_trim", swivel=False):
    """Smooth 10-segment 137-deg wrap-around ergonomic backrest chair (4-leg oak or 5-star swivel!)."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    s_pts = [(cu + 0.23 * math.cos((k + 0.5) * 2 * math.pi / 16) * ca - 0.22 * math.sin((k + 0.5) * 2 * math.pi / 16) * sa,
              cv + 0.23 * math.cos((k + 0.5) * 2 * math.pi / 16) * sa + 0.22 * math.sin((k + 0.5) * 2 * math.pi / 16) * ca)
             for k in range(16)]
    mb.prism_uv(s_pts, z0 + 0.43, z0 + 0.49, seat_mk)
    n_seg = 10; r_in, r_out = 0.205, 0.242; zb = z0 + 0.90
    for i in range(n_seg):
        t0 = -0.88 * math.pi + (0.76 * math.pi) * (i / n_seg)
        t1 = -0.88 * math.pi + (0.76 * math.pi) * ((i + 1) / n_seg)
        p0i = pt(r_in * math.cos(t0), r_in * math.sin(t0) - 0.015, 0.50)
        p1i = pt(r_in * math.cos(t1), r_in * math.sin(t1) - 0.015, 0.50)
        p0o = pt(r_out * math.cos(t0), r_out * math.sin(t0) - 0.015, 0.50)
        p1o = pt(r_out * math.cos(t1), r_out * math.sin(t1) - 0.015, 0.50)
        q0i, q1i = (p0i[0], p0i[1], zb), (p1i[0], p1i[1], zb)
        q0o, q1o = (p0o[0], p0o[1], zb), (p1o[0], p1o[1], zb)
        mb.quad(p0i, p1i, q1i, q0i, back_mk); mb.quad(p1o, p0o, q0o, q1o, back_mk)
        mb.quad(q0i, q1i, q1o, q0o, back_mk); mb.quad(p1i, p0i, p0o, p1o, back_mk)
    if swivel:
        mb.cyl_z(cu, cv, z0 + 0.08, z0 + 0.43, 0.030, 0.030, segs=12, mk="chrome")
        mb.cyl_z(cu, cv, z0 + 0.055, z0 + 0.11, 0.055, 0.048, segs=12, mk="black_mat")
        # Solid ergonomic black steel L-spine connecting seat base cleanly up into curved backrest (0 floating gap!)
        mb.cyl_axis(pt(0.0, 0.0, 0.415), pt(0.0, -0.238, 0.415), 0.022, "black_mat", segs=8)
        mb.cyl_axis(pt(0.0, -0.238, 0.415), pt(0.0, -0.238, 0.72), 0.022, "black_mat", segs=8)
        for k in range(5):
            a2 = ang + k * 2.0 * math.pi / 5.0
            ca2, sa2 = math.cos(a2), math.sin(a2); nx2, ny2 = -sa2 * 0.020, ca2 * 0.020
            arm = [(cu + 0.045*ca2 + nx2, cv + 0.045*sa2 + ny2), (cu + 0.27*ca2 + nx2, cv + 0.27*sa2 + ny2),
                   (cu + 0.27*ca2 - nx2, cv + 0.27*sa2 - ny2), (cu + 0.045*ca2 - nx2, cv + 0.045*sa2 - ny2)]
            mb.prism_uv(arm, z0 + 0.055, z0 + 0.095, "black_mat")
            mb.cyl_z(cu + 0.255 * ca2, cv + 0.255 * sa2, z0, z0 + 0.054, 0.026, 0.026, segs=10, mk="black_mat")
    else:
        for lx in (-0.16, 0.16):
            p = pt(lx, -0.18, 0.0)
            mb.cyl_z(p[0], p[1], z0 + 0.46, z0 + 0.54, 0.018, 0.018, segs=8, mk=leg_mk)
        for lx, ly in [(-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)]:
            p = pt(lx, ly, 0.0)
            mb.cyl_z(p[0], p[1], z0, z0 + 0.43, 0.022, 0.026, segs=8, mk=leg_mk)

def add_open_laptop(mb, cu, cv, z0, yaw_deg=0.0):
    ang = math.radians(yaw_deg); ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    pts_b = [(pt(lx, ly, 0)[0], pt(lx, ly, 0)[1]) for lx, ly in [(-0.17, -0.11), (0.17, -0.11), (0.17, 0.11), (-0.17, 0.11)]]
    mb.prism_uv(pts_b, z0, z0 + 0.015, "stainless")
    p0, p1, p2, p3 = pt(-0.17, -0.10, 0.015), pt(0.17, -0.10, 0.015), pt(0.17, -0.17, 0.23), pt(-0.17, -0.17, 0.23)
    mb.quad(p0, p1, p2, p3, "black_mat"); mb.quad(p1, p0, p3, p2, "stainless")
    mb.quad(pt(-0.15, -0.095, 0.032), pt(0.15, -0.095, 0.032), pt(0.15, -0.158, 0.215), pt(-0.15, -0.158, 0.215),
            "tex_laptop", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

def add_chesterfield_sofa(mb, cu, cv, z0, length=2.25, yaw_deg=0.0, mk="sn_navy"):
    ang = math.radians(yaw_deg); ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mat):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mat)
    def pt_l(x, y, z):
        return (cu + x * ca - y * sa, cv + x * sa + y * ca, z0 + z)
    hl = 0.5 * length
    for lx in (-hl + 0.10, hl - 0.10):
        for ly in (-0.34, 0.34):
            mb.cyl_z(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.11, 0.036, 0.045, segs=10, mk="walnut")
    rbox(-hl, hl, -0.42, 0.42, 0.11, 0.30, mk)
    n_c = 3 if length > 1.5 else 1
    cw = (length - 0.36) / n_c
    for i in range(n_c):
        xa = -hl + 0.18 + i * cw + 0.015; xb = xa + cw - 0.030
        rbox(xa, xb, -0.22, 0.40, 0.302, 0.45, mk)
        rbox(xa + 0.005, xb - 0.005, -0.22, -0.10, 0.454, 0.80, mk)
        rbox(xa + 0.025, xb - 0.025, -0.20, -0.11, 0.802, 0.84, mk)
    rbox(-hl, hl, -0.44, -0.225, 0.302, 0.84, mk)
    rbox(-hl, -hl + 0.176, -0.200, 0.38, 0.302, 0.61, mk)
    rbox(hl - 0.176, hl, -0.200, 0.38, 0.302, 0.61, mk)
    mb.cyl_axis(pt_l(-hl + 0.088, -0.180, 0.635), pt_l(-hl + 0.088, 0.40, 0.635), 0.095, mk, segs=12)
    mb.cyl_axis(pt_l( hl - 0.088, -0.180, 0.635), pt_l( hl - 0.088, 0.40, 0.635), 0.095, mk, segs=12)
    if length > 1.5:
        pil = "book_gold" if mk == "sn_navy" else "sn_navy"
        rbox(-hl + 0.20, -hl + 0.46, -0.09, 0.12, 0.454, 0.72, pil)
        rbox( hl - 0.46,  hl - 0.20, -0.09, 0.12, 0.454, 0.72, "book_gold")

def _add_chandelier(pr, cu, cv, z_ceil, n_arms=6, rad=0.34):
    pr.cyl_z(cu, cv, z_ceil - 0.88, z_ceil - 0.005, 0.014, 0.014, segs=8, mk="brass")
    pr.cyl_z(cu, cv, z_ceil - 0.07, z_ceil - 0.005, 0.13, 0.13, segs=14, mk="brass")
    for k in range(n_arms):
        a = k * 2.0 * math.pi / n_arms
        bu, bv = cu + rad * math.cos(a), cv + rad * math.sin(a)
        pr.cyl_axis((cu, cv, z_ceil - 0.84), (bu, bv, z_ceil - 0.90), 0.011, "brass", segs=8)
        pr.cyl_z(bu, bv, z_ceil - 0.90, z_ceil - 0.76, 0.052, 0.040, segs=10, mk="lamp_glow")

def build_interior_f1(mats, col, root):
    mb = MeshBuilder("SN_Int_F1_Arch", mats)
    pr = MeshBuilder("SN_Int_F1_Props", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    ZF = 0.12

    # 1. CONTINUOUS SEALED F1 FLOOR SLABS (strictly inside outer masonry skin -> 0 ext sliver, 0 SAT!)
    mb.box(U_W + 0.20, U_CW - 0.006, V_S_W + 0.20, V_N_M - 0.20, 0.005, ZF, "lvt_floor")
    mb.box(U_CW, U_CE + 0.18, V_S_C + 0.20, V_N_M - 0.20, 0.005, ZF, "lvt_floor")
    # East Wing North = Commercial Kitchen Quarry Tile; East Wing South = Bum Room & Grand Prix Workshop (u >= U_CE + 0.20 -> 0 SAT!)
    mb.box(U_CE + 0.20, U_E - 0.20, 3.00, V_N_E - 0.20, 0.005, ZF, "quarry_tile")
    mb.box(U_CE + 0.20, U_E - 0.20, V_S_E + 0.20, 2.994, 0.005, ZF, "walnut_flr")

    # SEALED F1 CEILING / F2 SUBFLOOR SLABS (cut cleanly around grand stairwell u=[1.95..4.15], v=[1.25..5.85]!)
    mb.box(U_W + 0.20, U_CW - 0.006, V_S_W + 0.20, V_N_M - 0.20, Z_F1, Z_F1 + 0.12, "ceiling")
    mb.box(U_CW, 1.944, V_S_C + 0.20, V_N_M - 0.20, Z_F1, Z_F1 + 0.12, "ceiling")
    mb.box(1.95, U_CE + 0.18, V_S_C + 0.20, 1.244, Z_F1, Z_F1 + 0.12, "ceiling")
    mb.box(1.95, U_CE + 0.18, 5.856, V_N_M - 0.20, Z_F1, Z_F1 + 0.12, "ceiling")
    mb.box(U_CE + 0.20, U_E - 0.20, V_S_E + 0.20, V_N_E - 0.20, Z_F1, Z_F1 + 0.12, "ceiling")

    # 2. SEAMLESS F1 INTERIOR PARTITIONS (aligned strictly to masonry piers -> 0 blocked windows!)
    # Blue Room / Central Hall divider at u = -6.54 (twin grand archways into Blue Room!)
    mb.wall_with_holes("U", -6.62, 0.18, V_S_C + 0.34, V_N_M - 0.34, ZF + 0.004, Z_F1 - 0.004,
                       [(-2.70, -0.90, ZF + 0.004, 2.68), (2.70, 4.70, ZF + 0.004, 2.68)], "plaster", "plaster", mk_jamb="charcoal")
    # Central Block / East Wing divider at u = U_CE (4.28) w/ doorways into Kitchen (v=4.0..5.2) & Bum Room (v=-2.1..-0.9)!
    mb.wall_with_holes("U", U_CE, 0.20, V_S_C + 0.34, V_N_M - 0.34, ZF + 0.004, Z_F1 - 0.004,
                       [(-2.10, -0.90, ZF + 0.004, 2.42), (4.00, 5.20, ZF + 0.004, 2.42)], "plaster", "subway_tile", out_side="-", mk_jamb="oak_trim")
    # Kitchen / Bum Room divider at v = +2.92 across East Wing (u = 4.48..13.96) w/ service door
    mb.wall_with_holes("V", 2.92, 0.18, U_CE + 0.204, U_E - T_WALL, ZF + 0.004, Z_F1 - 0.004,
                       [(7.60, 8.80, ZF + 0.004, 2.40)], "navy_wall", "subway_tile", out_side="-", mk_jamb="oak_trim")
    # Foyer / Dining partial divider at v = +2.60 (u = -6.44..+1.94) w/ wide grand cased archway
    mb.wall_with_holes("V", 2.52, 0.16, -6.436, 1.94, ZF + 0.004, Z_F1 - 0.004,
                       [(-4.60, -0.40, ZF + 0.004, 2.75)], "plaster", "plaster", mk_jamb="charcoal")

    # Iconic 2022 Beta Zeta Dark Charcoal Wainscoting (Z=0.12..1.05m) continuous around Blue Room, Foyer & Dining!
    for ua, ub, va, vb in [
        (U_W + 0.342, U_W + 0.365, -7.88,  6.38),
        (-16.05, -6.82, -7.888, -7.865), (-16.05, -6.64, 6.365, 6.388),
        (-6.645, -6.622,  1.78, 2.68), (-6.438, -6.415, -0.88, 2.50),
        (-6.43, -4.62, 2.495, 2.518), (-0.38, 1.92, 2.495, 2.518),
        (-6.43, -4.62, 2.682, 2.705), (-0.38, 1.92, 2.682, 2.705),
        (-6.40, -2.76, 6.365, 6.388), (-0.64, 1.92, 6.365, 6.388),
    ]:
        mb.box(ua, ub, va, vb, ZF + 0.004, 1.05, "charcoal")
        mb.box(ua - 0.008, ub + 0.008, va, vb, 1.052, 1.11, "charcoal")
    # Warm Oak Wood Panel Wainscot in East Wing "Bum Room" (Spring 2022 page_2 top-right!)
    for ua, ub, va, vb in [
        (U_CE + 0.205, U_CE + 0.232, -7.98, -2.12), (U_CE + 0.205, U_CE + 0.232, -0.88, 2.90),
        (U_E - 0.368, U_E - 0.342, -7.98, 2.90), (U_CE + 0.24, U_E - 0.37, -7.995, -7.970),
        (U_CE + 0.24, 7.58, 2.895, 2.918), (8.82, U_E - 0.37, 2.895, 2.918),
    ]:
        mb.box(ua, ub, va, vb, ZF + 0.004, 1.12, "oak_trim")

    # 3. GRAND ENTRY FOYER, COMPOSITE HALL & SWITCHBACK OAK STAIRCASE (u=[-6.4..+4.2], v=[+2.7..+6.38])
    # Beta Zeta Composite Wall & Donor Plaque cleanly on SOLID South Foyer wall (clear of North windows & Blue Room archway!)
    pr.art_panel(-6.28, -4.72, 2.69, 2.74, 1.32, 2.52, "N", "tex_comp", "walnut")
    pr.art_panel(-0.15,  1.50, 2.69, 2.74, 1.32, 2.52, "N", "tex_donor", "walnut")
    pr.box(-6.20, -4.80, 2.78, 3.24, 0.80, 0.86, "walnut")                          # Foyer console table under composite!
    for lu in (-6.12, -4.88):
        for lv in (2.84, 3.18):
            pr.cyl_z(lu, lv, ZF + 0.004, 0.80, 0.025, 0.030, segs=8, mk="walnut")
    pr.cyl_z(-5.50, 3.01, 0.862, 1.18, 0.06, 0.032, segs=12, mk="brass")
    pr.cyl_z(-5.50, 3.01, 1.182, 1.42, 0.18, 0.11, segs=14, mk="lamp_glow")
    # Walkable Interior Split-Foyer Entry Vestibule Landing + 5 Oak Steps descending from raised front doors (z=1.38 -> 0.12)!
    mb.box(-2.72, -0.68, 5.58, 6.38, ZF + 0.004, 1.36, "oak_trim")
    for st in range(5):
        vs = 5.58 - (st + 1) * 0.26
        zs = 1.36 - (st + 1) * 0.21
        mb.box(-2.72, -0.68, vs, vs + 0.26, ZF + 0.004, max(ZF + 0.14, zs), "oak_trim")
    for ru in (-2.66, -0.74):
        mb.cyl_z(ru, 6.33, 1.364, 2.26, 0.032, 0.032, segs=10, mk="walnut")
        mb.cyl_z(ru, 5.62, 1.364, 2.26, 0.034, 0.034, segs=10, mk="walnut")
        mb.cyl_z(ru, 4.20, ZF + 0.004, 1.08, 0.034, 0.034, segs=10, mk="walnut")
        mb.cyl_axis((ru, 5.658, 2.23), (ru, 6.292, 2.23), 0.024, "walnut", segs=10)
        mb.cyl_axis((ru, 5.582, 2.20), (ru, 4.238, 1.06), 0.024, "walnut", segs=10)
        for lv in (5.86, 6.10):
            mb.cyl_z(ru, lv, 1.364, 2.202, 0.016, 0.016, segs=8, mk="walnut")
        for st in range(5):
            vb = 5.58 - (st + 0.5) * 0.26
            zb = max(ZF + 0.14, 1.36 - (st + 1) * 0.21) + 0.004
            zr = 1.06 + (2.20 - 1.06) * (vb - 4.238) / (5.582 - 4.238) - 0.036
            mb.cyl_z(ru, vb, zb, zr, 0.016, 0.016, segs=8, mk="walnut")
    _add_chandelier(pr, -1.70, 4.15, Z_F1, n_arms=6, rad=0.36)

    # Grand Oak Switchback Staircase (F1 -> F2) w/ solid sloped underside stringers/soffits & sealed West/South landing enclosure!
    for i in range(8):
        va = 4.65 - i * 0.28
        zz = ZF + (i + 1) * 0.215
        mb.box(2.05, 3.05, va - 0.30, va, zz - 0.212, zz, "oak_trim")
        mb.cyl_z(2.09, va - 0.14, zz, zz + 0.88, 0.020, 0.020, segs=8, mk="walnut")
    # Sloped structural underside stair soffit & carriage stringer beneath lower flight (zero floating steps!)
    for ua, ub, mk_s in [(2.05, 3.05, "plaster")]:
        mb.quad((ua, 4.65, ZF + 0.02), (ub, 4.65, ZF + 0.02), (ub, 2.38, 1.54), (ua, 2.38, 1.54), mk_s)
        mb.quad((ua, 2.38, 1.54), (ua, 4.65, ZF + 0.02), (ua, 4.65, ZF + 0.22), (ua, 2.38, 1.72), "oak_trim")
        mb.quad((ub, 4.65, ZF + 0.02), (ub, 2.38, 1.54), (ub, 2.38, 1.72), (ub, 4.65, ZF + 0.22), "oak_trim")
    mb.box(2.05, 4.12, 1.30, 2.38, ZF + 0.004, 1.72, "plaster")       # Enclosed plaster landing base!
    mb.box(2.05, 4.12, 1.30, 2.38, 1.722, 1.86, "oak_trim")           # Mid-landing oak platform
    mb.box(2.05, 4.26, 1.24, 1.295, ZF + 0.004, Z_F1 - 0.004, "plaster")  # Clean stairwell South wall facing Dining!
    mb.box(1.91, 2.044, 1.24, 2.40, ZF + 0.004, Z_F1 - 0.004, "plaster")  # Sealed West landing enclosure flush to Dining divider (0 slit in int_04!)
    for j in range(8):
        va = 2.38 + j * 0.28
        zz = 1.86 + (j + 1) * 0.215
        mb.box(3.10, 4.12, va, va + 0.30, zz - 0.212, zz, "oak_trim")
        mb.cyl_z(3.14, va + 0.14, zz, zz + 0.88, 0.020, 0.020, segs=8, mk="walnut")
    # Solid 3D sloped structural underside plaster soffit & oak carriage stringers beneath upper flight (outward downward normal in int_01!)
    mb.quad((4.12, 2.38, 1.66), (3.10, 2.38, 1.66), (3.10, 4.62, 3.26), (4.12, 4.62, 3.26), "plaster")
    mb.quad((3.10, 2.38, 1.66), (3.10, 4.62, 3.26), (3.10, 4.62, 3.45), (3.10, 2.38, 1.86), "oak_trim")
    mb.quad((4.12, 4.62, 3.26), (4.12, 2.38, 1.66), (4.12, 2.38, 1.86), (4.12, 4.62, 3.45), "oak_trim")
    mb.box(2.02, 2.16, 4.58, 4.72, ZF + 0.004, 1.24, "walnut")
    mb.uv_sphere(2.09, 4.65, 1.28, 0.055, "brass", segs=12, rings=8)
    mb.box(3.07, 3.21, 2.31, 2.45, 1.862, 2.78, "walnut")             # Landing corner newel anchoring upper handrail!
    mb.uv_sphere(3.14, 2.38, 2.82, 0.052, "brass", segs=12, rings=8)
    mb.cyl_axis((2.09, 4.65, 1.20), (2.09, 2.38, 2.74), 0.034, "walnut", segs=12)
    mb.cyl_axis((3.14, 2.38, 2.74), (3.14, 4.62, 4.46), 0.034, "walnut", segs=12)

    # 4. FIRST FLOOR "BLUE ROOM" — ICONIC CHAPTER LOUNGE (u=[-16.05..-6.62], v=[-7.88..+6.38], Spring 2022 photos!)
    # HUGE BLACK INLAID "Σ Ν" FLOOR MONOGRAM oriented upright left-to-right facing South/Foyer (alpha-mapped 4mm proud -> 0 SAT!)
    mb.quad((-13.40, 0.30, ZF + 0.004), (-10.00, 0.30, ZF + 0.004),
            (-10.00, 3.70, ZF + 0.004), (-13.40, 3.70, ZF + 0.004), "tex_mono", uvs=uv01)
    # Tall Red-Brick Central Fireplace on East Blue Room Wall (u=-7.28..-6.625, v=-1.65..+1.65, Spring 2022 page_2!)
    pr.box(-7.42, -6.625, -1.75,  1.75, ZF + 0.004, 0.28, "stone_trim")   # Limestone hearth
    pr.box(-7.26, -6.625, -1.55, -0.78, 0.282, 1.56, "brick")             # South brick jamb
    pr.box(-7.26, -6.625,  0.78,  1.55, 0.282, 1.56, "brick")             # North brick jamb
    pr.box(-7.26, -6.625, -1.55,  1.55, 1.664, 3.44, "brick")             # Full-height brick chimney breast!
    pr.box(-7.38, -6.625, -1.70,  1.70, 1.564, 1.66, "white_trim")        # Crisp white Georgian mantel shelf!
    pr.box(-6.78, -6.628, -0.76,  0.76, 0.282, 1.55, "black_mat")         # Firebox back
    # Wrought-iron grate, oak firewood logs, deep amber ember bed & 3-panel spark screen!
    pr.box(-7.12, -6.82, -0.52, 0.52, 0.284, 0.34, "black_mat")
    pr.cyl_axis((-6.98, -0.44, 0.40), (-6.94, 0.44, 0.40), 0.068, "oak_door", segs=10)
    pr.cyl_axis((-6.92, -0.34, 0.48), (-7.02, 0.34, 0.50), 0.056, "oak_door", segs=10)
    for fv in (-0.28, -0.08, 0.12, 0.32):
        pr.uv_sphere(-6.96, fv, 0.36, 0.075, "fire_glow", segs=10, rings=6)
    pr.box(-7.32, -7.29, -0.72, 0.72, 0.284, 0.315, "black_mat")
    pr.box(-7.32, -7.29, -0.72, 0.72, 1.04, 1.07, "black_mat")
    for sv in (-0.70, -0.22, 0.22, 0.70):
        pr.box(-7.32, -7.29, sv - 0.015, sv + 0.015, 0.316, 1.038, "black_mat")
    for sv in (-0.54, -0.38, -0.06, 0.06, 0.38, 0.54):
        pr.cyl_z(-7.305, sv, 0.316, 1.038, 0.004, 0.004, segs=6, mk="black_mat")
    # Heraldic Sigma Nu Coat of Arms & 5-Pointed White Star Crest above mantel!
    pr.art_panel(-7.32, -7.265, -0.64, 0.64, 1.88, 3.22, "W", "tex_crest", "walnut")

    # Blue Room Seating Group (Navy & Cognac rolled-arm Chesterfield sofas + walnut coffee table on rug!)
    pr.box(-13.80, -8.35, -5.80, -0.90, ZF + 0.004, ZF + 0.016, "rug_navy")
    add_chesterfield_sofa(pr, -12.60, -3.20, ZF + 0.018, length=2.45, yaw_deg=-90.0, mk="sn_navy")
    add_chesterfield_sofa(pr, -10.40, -5.20, ZF + 0.018, length=2.30, yaw_deg=0.0, mk="leather")
    add_chesterfield_sofa(pr,  -9.60, -1.25, ZF + 0.018, length=1.15, yaw_deg=180.0, mk="sn_navy")
    pr.box(-11.35, -9.85, -3.95, -2.55, 0.44, 0.50, "walnut")
    for lu in (-11.25, -9.95):
        for lv in (-3.85, -2.65):
            pr.cyl_z(lu, lv, ZF + 0.018, 0.44, 0.028, 0.028, segs=8, mk="walnut")
    pr.box(-10.85, -10.50, -3.45, -3.05, 0.502, 0.55, "book_gold")
    pr.box(-10.80, -10.54, -3.40, -3.10, 0.552, 0.59, "sn_navy")

    # Articulated Upright Mahogany Piano in NW Blue Room (matching Spring 2022 page_0 top-right!)
    pr.box(-15.35, -13.75, 5.72, 6.22, ZF + 0.004, 1.38, "walnut")
    pr.box(-15.37, -13.73, 5.66, 6.24, 1.382, 1.43, "walnut")
    pr.box(-15.35, -13.75, 5.30, 5.716, 0.72, 0.78, "walnut")
    pr.box(-15.26, -13.84, 5.32, 5.62, 0.782, 0.818, "porcelain")
    for ki in range(24):
        if ki % 7 in (0, 1, 3, 4, 5):
            ku = -15.22 + ki * 0.056
            pr.box(ku, ku + 0.026, 5.44, 5.62, 0.820, 0.842, "black_mat")
    # Printed two-page open grand-staff piano sheet music on rack ("The White Star / Hail Purdue!")
    pr.box(-14.90, -14.20, 5.68, 5.712, 0.91, 1.20, "walnut")
    pr.quad((-14.88, 5.672, 0.92), (-14.22, 5.672, 0.92), (-14.22, 5.672, 1.19), (-14.88, 5.672, 1.19), "tex_sheet", uvs=uv01)
    for pu in (-14.72, -14.55, -14.38):
        pr.box(pu - 0.02, pu + 0.02, 5.62, 5.716, 0.16, 0.21, "brass")
    pr.box(-14.95, -14.15, 4.65, 5.05, 0.45, 0.50, "walnut")
    pr.box(-14.93, -14.17, 4.67, 5.03, 0.502, 0.545, "leather")
    for lu in (-14.88, -14.22):
        for lv in (4.70, 5.00):
            pr.cyl_z(lu, lv, ZF + 0.004, 0.45, 0.022, 0.022, segs=8, mk="walnut")
    # Side accent table w/ glowing brass lamp beside piano + framed chapter art on blank North & West Blue Room piers!
    pr.cyl_z(-15.55, 5.05, 0.62, 0.66, 0.30, 0.30, segs=14, mk="walnut")
    pr.cyl_z(-15.55, 5.05, ZF + 0.004, 0.62, 0.045, 0.032, segs=10, mk="walnut")
    pr.cyl_z(-15.55, 5.05, 0.662, 0.96, 0.055, 0.028, segs=10, mk="brass")
    pr.cyl_z(-15.55, 5.05, 0.962, 1.18, 0.16, 0.10, segs=14, mk="lamp_glow")
    pr.art_panel(-12.90, -11.40, 6.32, 6.365, 1.48, 2.52, "S", "tex_purdue", "walnut")
    pr.art_panel(U_W + 0.35, U_W + 0.40, 0.72, 2.28, 1.48, 2.52, "E", "tex_comp", "walnut")
    # Cushioned Bay Window Banquette STRICTLY INSIDE West wall + 3 plush navy & Purdue-gold throw pillows!
    pr.box(U_W + 0.38, U_W + 1.05, -2.12, 0.32, ZF + 0.004, 0.50, "white_trim")
    pr.box(U_W + 0.40, U_W + 1.03, -2.08, 0.28, 0.502, 0.60, "sn_navy")
    for pv_p, pm_k in [(-1.68, "book_gold"), (-0.90, "linen"), (-0.12, "book_gold")]:
        pr.box(U_W + 0.42, U_W + 0.58, pv_p - 0.18, pv_p + 0.18, 0.604, 0.90, pm_k)
    _add_chandelier(pr, -11.40,  2.20, Z_F1, n_arms=6, rad=0.38)
    _add_chandelier(pr, -11.40, -3.50, Z_F1, n_arms=6, rad=0.38)

    # 5. FORMAL DINING ROOM & ICONIC "PIN ROOM" RAILING OVERLOOK (u=[-6.4..+4.2], v=[-3.35..+2.50], Spring 2022 page_2!)
    # Walkable 3-step oak interior stair rising to raised South Courtyard glass patio doors (z = 0.12 -> 0.85)!
    for st in range(3):
        vs = -3.35 + st * 0.28
        zs = 0.85 - st * 0.24
        mb.box(-2.08, -0.12, vs, vs + 0.28, ZF + 0.004, zs, "oak_trim")
    # Open dark-charcoal wooden balustrade separating Dining (West/North) from sunlit South Pin Room lounge!
    mb.box(-5.60, -1.60, -1.35, -1.26, 1.02, 1.09, "charcoal")
    mb.box(-5.60, -1.60, -1.35, -1.26, ZF + 0.004, 0.20, "charcoal")
    for bu in [-5.55, -5.05, -4.55, -4.05, -3.55, -3.05, -2.55, -2.05, -1.65]:
        mb.cyl_z(bu, -1.305, 0.202, 1.02, 0.022, 0.022, segs=8, mk="charcoal")
    # Two solid-oak chapter banquet tables well spaced (tv=-0.15 & +1.68 -> clear walking aisle, 0 chair overlap!)
    for tv in (-0.15, 1.68):
        pr.box(-4.85, -0.35, tv - 0.44, tv + 0.44, 0.74, 0.80, "oak_trim")
        for lu in (-4.55, -2.60, -0.65):
            pr.box(lu - 0.05, lu + 0.05, tv - 0.34, tv + 0.34, ZF + 0.004, 0.74, "walnut")
        for cu_c in (-4.10, -3.10, -2.10, -1.10):
            add_curved_chair(pr, cu_c, tv - 0.62, ZF + 0.004, yaw_deg=0.0, seat_mk="sn_navy", back_mk="oak_trim", leg_mk="walnut")
            add_curved_chair(pr, cu_c, tv + 0.62, ZF + 0.004, yaw_deg=180.0, seat_mk="sn_navy", back_mk="oak_trim", leg_mk="walnut")
            pr.cyl_z(cu_c, tv - 0.26, 0.802, 0.822, 0.125, 0.135, segs=14, mk="porcelain")
            pr.cyl_z(cu_c, tv + 0.26, 0.802, 0.822, 0.125, 0.135, segs=14, mk="porcelain")
    # Flush LED ceiling troffers in Dining Room (matching Spring 2022 page_2 top-middle!)
    for tu in (-4.20, -1.40, 1.40):
        mb.box(tu - 0.55, tu + 0.55, 0.45, 1.15, Z_F1 - 0.045, Z_F1 - 0.002, "white_trim")
        mb.box(tu - 0.50, tu + 0.50, 0.50, 1.10, Z_F1 - 0.052, Z_F1 - 0.046, "lamp_glow")
    # Pin Room brick corner fireplace & golden White Star crest on East Pin Room wall (u=3.65..4.27, v=-2.8..-1.3)
    pr.box(3.55, 4.27, -3.10, -1.90, ZF + 0.004, 3.44, "brick")
    pr.box(3.45, 4.27, -3.18, -1.82, 1.45, 1.54, "white_trim")
    pr.art_panel(3.50, 3.545, -2.95, -2.05, 1.72, 2.75, "W", "tex_crest", "brass")

    # 6. COMMERCIAL FRATERNITY KITCHEN (East Wing North: u=[+4.62..+13.95], v=[+3.12..+13.18])
    # Seamless white subway-tile wall across West cookline + corner return (closes vertical white strip in int_05!) + North backsplash!
    mb.box(4.622, 4.638, 6.38, 13.16, ZF + 0.004, Z_F1 - 0.004, "subway_tile")
    mb.box(4.482, 4.620, 6.38, 6.76, ZF + 0.004, Z_F1 - 0.004, "subway_tile")
    mb.box(4.64, 13.94, 13.162, 13.182, ZF + 0.004, 1.66, "subway_tile")
    mb.box(7.45, 11.15, 13.162, 13.182, 1.662, Z_F1 - 0.004, "subway_tile")
    # Stainless 6-burner range + knobs + dark oven windows + exhaust hood on West wall (clear of North & East windows!)
    pr.box(4.64, 5.54, 7.20, 9.60, ZF + 0.004, 0.92, "stainless")
    for bv in (7.60, 8.40, 9.20):
        for bu in (4.88, 5.28):
            pr.cyl_z(bu, bv, 0.922, 0.96, 0.125, 0.125, segs=12, mk="black_mat")
        pr.cyl_axis((5.542, bv - 0.14, 0.85), (5.58, bv - 0.14, 0.85), 0.022, "black_mat", segs=8)
        pr.cyl_axis((5.542, bv + 0.14, 0.85), (5.58, bv + 0.14, 0.85), 0.022, "black_mat", segs=8)
    for ov in (7.80, 9.00):
        pr.box(5.542, 5.565, ov - 0.46, ov + 0.46, 0.18, 0.76, "stainless")
        pr.box(5.566, 5.576, ov - 0.32, ov + 0.32, 0.36, 0.58, "black_mat")
        pr.box(5.568, 5.598, ov - 0.38, ov + 0.38, 0.67, 0.71, "chrome")
    pr.box(4.64, 5.65, 7.10, 9.70, 2.10, 2.58, "stainless")
    pr.box(4.78, 5.42, 8.00, 8.80, 2.582, Z_F1 - 0.004, "stainless")
    # Central stainless prep island + cutting board, chef's knife, mixing bowl, stockpot & dark wrought-iron hanging pot rack w/ 3D pots!
    pr.box(7.80, 10.60, 7.40, 9.80, 0.88, 0.94, "stainless")
    pr.box(7.90, 10.50, 7.50, 9.70, 0.26, 0.30, "stainless")
    for lu in (7.88, 10.52):
        for lv in (7.48, 9.72):
            pr.cyl_z(lu, lv, ZF + 0.004, 0.88, 0.032, 0.032, segs=8, mk="chrome")
    pr.box(8.40, 9.20, 8.10, 8.75, 0.942, 0.975, "oak_trim")
    pr.box(8.62, 8.98, 8.32, 8.36, 0.976, 0.988, "chrome")
    pr.box(8.48, 8.62, 8.31, 8.37, 0.976, 0.996, "black_mat")
    pr.cyl_z(9.80, 9.10, 0.942, 1.22, 0.17, 0.17, segs=14, mk="stainless")
    pr.cyl_z(9.60, 7.95, 0.942, 1.09, 0.09, 0.16, segs=14, mk="stainless")
    # Open dark wrought-iron hanging pot rack frame + substantial steel suspension rods + 3D copper/stainless saucepans w/ handles!
    pr.box(8.42, 9.98, 8.04, 8.08, 2.38, 2.45, "iron"); pr.box(8.42, 9.98, 9.12, 9.16, 2.38, 2.45, "iron")
    pr.box(8.42, 8.46, 8.082, 9.118, 2.38, 2.45, "iron"); pr.box(9.94, 9.98, 8.082, 9.118, 2.38, 2.45, "iron")
    for cb_v in (8.42, 8.78):
        pr.box(8.462, 9.938, cb_v - 0.015, cb_v + 0.015, 2.40, 2.43, "iron")
    for lu in (8.54, 9.86):
        for lv in (8.16, 9.04):
            pr.cyl_z(lu, lv, 2.452, Z_F1 - 0.004, 0.018, 0.018, segs=8, mk="iron")
    for pu, pv_p, pmk, r_p, d_p in [(8.78, 8.42, "brass", 0.14, 0.06), (9.22, 8.78, "stainless", 0.16, 0.11), (9.62, 8.42, "brass", 0.13, 0.06)]:
        pr.cyl_z(pu, pv_p, 2.18, 2.395, 0.010, 0.010, segs=6, mk="iron")              # Pot hook
        pr.cyl_z(pu, pv_p, 2.14, 2.28, 0.012, 0.012, segs=6, mk="iron")               # Long pan handle
        pr.cyl_axis((pu, pv_p - d_p * 0.5, 2.02), (pu, pv_p + d_p * 0.5, 2.02), r_p, pmk, segs=14)
        pr.cyl_axis((pu, pv_p - d_p * 0.52, 2.02), (pu, pv_p - d_p * 0.48, 2.02), r_p * 0.82, "black_mat", segs=14)
    # VISIBLY FRAMED North-Wall Double-Door Commercial Cooler (in blank pier u=8.10..9.90) & 3-Bay Stainless Sink w/ Pre-Rinse Sprayer!
    pr.box(8.10, 9.90, 12.28, 13.14, ZF + 0.004, 2.28, "stainless")
    pr.box(8.14, 9.86, 12.26, 12.278, 1.98, 2.24, "black_mat")                        # Top compressor grille
    pr.box(8.97, 9.03, 12.25, 12.278, 0.18, 1.96, "black_mat")                        # Center twin-door gasket seam
    for hu in (8.80, 9.20):
        pr.cyl_z(hu, 12.22, 0.92, 1.72, 0.018, 0.018, segs=8, mk="chrome")
    pr.box(10.15, 13.65, 12.34, 13.14, ZF + 0.004, 0.92, "stainless")                 # 3-bay stainless sink & counter
    pr.box(10.15, 13.65, 13.06, 13.14, 0.922, 1.12, "stainless")                      # Integrated backsplash lip
    for su_b in (10.75, 11.75, 12.75):
        pr.box(su_b - 0.36, su_b + 0.36, 12.44, 12.98, 0.922, 0.935, "black_mat")     # 3 recessed sink basins
    pr.cyl_z(10.85, 13.00, 0.922, 1.48, 0.018, 0.018, segs=8, mk="chrome")            # Tall gooseneck pre-rinse sprayer (clear of window!)
    pr.cyl_axis((10.85, 13.00, 1.48), (10.85, 12.68, 1.38), 0.016, "chrome", segs=8)
    for kv in (6.40, 10.60):
        mb.box(7.80, 10.60, kv - 0.30, kv + 0.30, Z_F1 - 0.045, Z_F1 - 0.002, "stainless")
        mb.box(7.86, 10.54, kv - 0.24, kv + 0.24, Z_F1 - 0.052, Z_F1 - 0.046, "lamp_glow")

    # 7. "BUM ROOM" REC LOUNGE & PURDUE GRAND PRIX WORKSHOP (East Wing South: u=[+4.62..+13.95], v=[-7.98..+2.90])
    # Iconic Sigma Nu White Star & Serpent Wall Mural on North Bum Room Wall (v = +2.89 facing South!)
    pr.art_panel(9.10, 13.10, 2.84, 2.89, 1.25, 2.95, "S", "tex_mural", "brass")
    # Green-felt billiard table w/ 3D spherical balls, 2 cues, brass pendant & flared-chrome pub stools!
    pr.box(6.40, 8.00, -3.40, -0.70, 0.72, 0.84, "walnut")
    pr.box(6.56, 7.84, -3.24, -0.86, 0.842, 0.862, "billiard")
    pr.box(6.40, 6.56, -3.26, -0.84, 0.842, 0.89, "walnut")
    pr.box(7.84, 8.00, -3.26, -0.84, 0.842, 0.89, "walnut")
    pr.box(6.54, 7.86, -3.40, -3.24, 0.842, 0.89, "walnut")
    pr.box(6.54, 7.86, -0.86, -0.70, 0.842, 0.89, "walnut")
    for lu in (6.54, 7.86):
        for lv in (-3.26, -0.84):
            pr.cyl_z(lu, lv, ZF + 0.004, 0.72, 0.065, 0.08, segs=12, mk="walnut")
            pr.cyl_z(lu, lv, 0.862, 0.896, 0.055, 0.055, segs=10, mk="brass")
    pr.uv_sphere(7.20, -2.55, 0.892, 0.029, "porcelain", segs=16, rings=10)
    for bu, bv, bmk in [(7.20, -1.55, "book_gold"), (7.15, -1.47, "book_red"), (7.25, -1.47, "sn_navy"),
                        (7.10, -1.39, "book_green"), (7.20, -1.39, "black_mat"), (7.30, -1.39, "kart_red")]:
        pr.uv_sphere(bu, bv, 0.892, 0.029, bmk, segs=16, rings=10)
    pr.cyl_axis((6.65, -3.20, 0.905), (7.72, -2.25, 0.880), 0.011, "oak_trim", segs=8)
    pr.cyl_axis((7.82, -0.86, 0.905), (6.92, -1.85, 0.880), 0.011, "walnut", segs=8)
    pr.box(7.13, 7.27, -2.75, -1.35, 2.38, 2.44, "brass")
    for pv in (-2.60, -2.05, -1.50):
        pr.cyl_z(7.20, pv, 2.08, 2.38, 0.18, 0.06, segs=14, mk="sn_navy")
        pr.cyl_z(7.20, pv, 2.02, 2.08, 0.06, 0.06, segs=10, mk="lamp_glow")
    pr.cyl_z(7.20, -2.60, 2.44, Z_F1 - 0.004, 0.015, 0.015, segs=8, mk="brass")
    pr.cyl_z(7.20, -1.50, 2.44, Z_F1 - 0.004, 0.015, 0.015, segs=8, mk="brass")
    for sv in (-2.80, -2.05, -1.30):
        pr.cyl_z(5.25, sv, ZF + 0.004, 0.16, 0.21, 0.06, segs=14, mk="chrome")
        pr.cyl_z(5.25, sv, 0.162, 0.70, 0.028, 0.028, segs=10, mk="chrome")
        for k in range(10):
            a0, a1 = k * 2 * math.pi / 10, (k + 1) * 2 * math.pi / 10
            pr.cyl_axis((5.25 + 0.18*math.cos(a0), sv + 0.18*math.sin(a0), 0.32),
                        (5.25 + 0.18*math.cos(a1), sv + 0.18*math.sin(a1), 0.32), 0.011, "chrome", segs=6)
        pr.cyl_z(5.25, sv, 0.702, 0.765, 0.185, 0.190, segs=16, mk="leather")
        pr.cyl_z(5.25, sv, 0.766, 0.795, 0.190, 0.165, segs=16, mk="leather")

    # Signature Beta Zeta Purdue Grand Prix Go-Kart Workshop Bay (SE East Wing: u=[+9.6..+13.8], v=[-7.6..-3.5], Fall 2019!)
    pr.box(12.85, 13.88, -7.20, -4.40, 0.86, 0.92, "oak_trim")    # Heavy oak workbench
    for lv in (-7.10, -5.80, -4.50):
        pr.box(12.90, 13.00, lv - 0.04, lv + 0.04, ZF + 0.004, 0.86, "iron")
        pr.box(13.75, 13.85, lv - 0.04, lv + 0.04, ZF + 0.004, 0.86, "iron")
    pr.box(12.85, 13.75, -4.15, -3.05, 0.22, 1.08, "kart_red")    # Red rolling mechanics tool chest!
    for dz in (0.30, 0.48, 0.66, 0.84):
        pr.box(12.82, 12.848, -4.08, -3.12, dz, dz + 0.13, "kart_red")
        pr.box(12.79, 12.818, -3.82, -3.38, dz + 0.05, dz + 0.08, "chrome")
    for lu in (12.95, 13.65):
        for lv in (-4.05, -3.15):
            pr.cyl_z(lu, lv, ZF + 0.004, 0.218, 0.045, 0.045, segs=10, mk="black_mat")
    # Sleek Sculpted 3D Tubular-Steel Purdue Grand Prix Racing Go-Kart #18 (tapered nose, spoked wheel, bucket seat, engine+exhaust!)
    ku, kv = 10.80, -5.60
    for dx in (-0.42, 0.42):
        pr.cyl_axis((ku + dx, kv - 0.84, 0.26), (ku + dx, kv + 0.88, 0.26), 0.022, "chrome", segs=8)
    for dy in (-0.75, 0.72):
        pr.cyl_axis((ku - 0.56, kv + dy, 0.26), (ku + 0.56, kv + dy, 0.26), 0.024, "chrome", segs=8)
        for dx in (-0.56, 0.56):
            pr.cyl_axis((ku + dx - 0.095, kv + dy, 0.26), (ku + dx + 0.095, kv + dy, 0.26), 0.145, "black_mat", segs=16)
            pr.cyl_axis((ku + dx - 0.100, kv + dy, 0.26), (ku + dx + 0.100, kv + dy, 0.26), 0.075, "sn_gold", segs=14)
    # Tapered aerodynamic red racing nose fairing + front bumper + side nerf pods!
    pr.prism_uv([(ku - 0.19, kv + 0.98), (ku + 0.19, kv + 0.98), (ku + 0.35, kv + 0.28), (ku - 0.35, kv + 0.28)], 0.27, 0.42, "kart_red")
    pr.prism_uv([(ku - 0.14, kv + 0.84), (ku + 0.14, kv + 0.84), (ku + 0.26, kv + 0.30), (ku - 0.26, kv + 0.30)], 0.422, 0.52, "kart_red")
    pr.cyl_axis((ku - 0.38, kv + 0.99, 0.28), (ku + 0.38, kv + 0.99, 0.28), 0.020, "chrome", segs=8)
    for sx in (-1, 1):
        pr.box(ku + sx * 0.44 - 0.07, ku + sx * 0.44 + 0.07, kv - 0.44, kv + 0.34, 0.26, 0.39, "kart_red")
    # Contoured racing bucket seat w/ bolsters + angled backrest!
    pr.box(ku - 0.24, ku + 0.24, kv - 0.38, kv + 0.12, 0.27, 0.35, "black_mat")
    pr.box(ku - 0.26, ku + 0.26, kv - 0.46, kv - 0.34, 0.352, 0.72, "black_mat")
    for sx in (-0.25, 0.25):
        pr.box(ku + sx - 0.035, ku + sx + 0.035, kv - 0.36, kv - 0.02, 0.352, 0.56, "black_mat")
    # Detailed rear racing engine (finned head, black air intake, brass fuel tank & curved chrome exhaust!)
    pr.box(ku - 0.19, ku + 0.19, kv - 0.80, kv - 0.48, 0.27, 0.54, "stainless")
    pr.cyl_z(ku, kv - 0.64, 0.542, 0.64, 0.11, 0.10, segs=12, mk="iron")
    pr.cyl_z(ku - 0.20, kv - 0.58, 0.44, 0.58, 0.08, 0.08, segs=10, mk="brass")
    pr.cyl_axis((ku + 0.16, kv - 0.62, 0.46), (ku + 0.45, kv - 0.82, 0.48), 0.032, "chrome", segs=10)
    pr.cyl_axis((ku + 0.45, kv - 0.82, 0.48), (ku + 0.45, kv - 0.94, 0.46), 0.048, "iron", segs=10)
    # Open 12-segment spoked rim steering wheel on angled chrome column (zero solid disc!)
    pr.cyl_axis((ku, kv + 0.52, 0.38), (ku, kv + 0.16, 0.65), 0.016, "chrome", segs=8)
    sw_c = (ku, kv + 0.16, 0.65); sw_r = 0.145
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        p0 = (sw_c[0] + sw_r * math.cos(a0), sw_c[1] + 0.04 * math.sin(a0), sw_c[2] + sw_r * math.sin(a0))
        p1 = (sw_c[0] + sw_r * math.cos(a1), sw_c[1] + 0.04 * math.sin(a1), sw_c[2] + sw_r * math.sin(a1))
        pr.cyl_axis(p0, p1, 0.014, "black_mat", segs=6)
    for sa in (0.0, 2.094, 4.188):
        pr.cyl_axis(sw_c, (sw_c[0] + sw_r * math.cos(sa), sw_c[1] + 0.04 * math.sin(sa), sw_c[2] + sw_r * math.sin(sa)), 0.011, "chrome", segs=6)
    # Wall tool pegboard w/ hanging tools (clear of East window!) + "BETA ZETA GRAND PRIX #18" banner (clear of South windows!) + 2 LED shop lights!
    pr.box(13.88, 13.94, -7.30, -5.65, 1.18, 2.08, "charcoal")
    for ti, tv_t in enumerate([-7.08, -6.82, -6.56, -6.30, -6.04, -5.82]):
        pr.box(13.84, 13.878, tv_t - 0.025, tv_t + 0.025, 1.38 + (ti % 2) * 0.08, 1.92, "chrome" if ti % 2 == 0 else "kart_red")
    pr.art_panel(8.15, 10.65, -7.98, -7.92, 1.52, 2.74, "N", "tex_gp", "walnut")
    for lu_s in (11.20, 12.85):
        pr.box(lu_s - 0.16, lu_s + 0.16, -6.40, -4.80, Z_F1 - 0.24, Z_F1 - 0.18, "stainless")
        pr.box(lu_s - 0.12, lu_s + 0.12, -6.34, -4.86, Z_F1 - 0.252, Z_F1 - 0.242, "lamp_glow")
        for lv_s in (-6.20, -5.00):
            pr.cyl_z(lu_s, lv_s, Z_F1 - 0.18, Z_F1 - 0.004, 0.012, 0.012, segs=6, mk="chrome")
    # Spare stacked rubber racing tires + bench vise + red toolbox on workbench!
    for tz in (ZF + 0.006, ZF + 0.19, ZF + 0.375):
        pr.cyl_z(13.25, -7.55, tz, tz + 0.175, 0.24, 0.24, segs=16, mk="black_mat")
        pr.cyl_z(13.25, -7.55, tz + 0.01, tz + 0.18, 0.11, 0.11, segs=12, mk="sn_gold")
    pr.box(13.05, 13.65, -6.55, -6.05, 0.922, 1.18, "kart_red")                 # Portable bench toolbox!
    pr.box(12.92, 13.20, -5.05, -4.82, 0.922, 1.06, "iron")                     # Steel bench vise!
    add_chesterfield_sofa(pr, 11.40, 0.40, ZF + 0.004, length=2.20, yaw_deg=90.0, mk="leather")  # Bum Room lounge sofa!

    # 8. WARM INVISIBLE NATIVE CYCLES INTERIOR LIGHTS FOR F1 (0 visible!)
    for nm, lu, lv, lz, sx, sy, en in [
        ("SN_L_F1_Foyer",      -2.20,  4.60, 3.35, 3.0, 2.4, 420),
        ("SN_L_F1_Blue_N",    -11.40,  2.20, 3.35, 4.2, 4.0, 560),
        ("SN_L_F1_Blue_S",    -11.40, -3.60, 3.35, 4.2, 4.0, 540),
        ("SN_L_F1_Dining",     -2.40,  0.40, 3.35, 4.0, 3.2, 480),
        ("SN_L_F1_Pin",         1.00, -1.80, 3.35, 3.2, 2.6, 380),
        ("SN_L_F1_Kitchen_S",   9.20,  6.20, 3.35, 3.8, 3.6, 520),
        ("SN_L_F1_Kitchen_N",   9.20, 10.60, 3.35, 3.8, 3.4, 480),
        ("SN_L_F1_BumRoom",     7.80, -1.50, 3.35, 4.0, 3.8, 480),
        ("SN_L_F1_GrandPrix",  11.00, -5.60, 3.35, 3.6, 3.4, 460),
    ]:
        add_area_light(nm, col, root, lu, lv, lz, sx, sy, en)

    return mb.to_object(col, root, recalc=False), pr.to_object(col, root, recalc=False)
