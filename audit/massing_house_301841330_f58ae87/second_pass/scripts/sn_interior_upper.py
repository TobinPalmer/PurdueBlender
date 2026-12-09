import math, random
from sn_common import MeshBuilder, add_area_light
from sn_exterior_shell import (
    U_W, U_CW, U_CE, U_E, V_S_W, V_S_C, V_S_E, V_N_M, V_N_E,
    T_WALL, Z_F1, Z_F2, Z_EAVE,
)
from sn_interior_f1 import add_curved_chair, add_open_laptop

def _add_bed(mb, cu, cv, z0, yaw_deg=0.0, quilt_mk="sn_navy"):
    """Grounded solid-oak fraternity bed with beveled pillow cushion & folded Sigma Nu quilt."""
    ang = math.radians(yaw_deg); ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mk):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mk)
    for lx in (-0.48, 0.48):
        for ly in (-0.98, 0.98):
            rbox(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, 0.0, 0.96, "oak_trim")
    rbox(-0.46, 0.46, -0.96, 0.96, 0.34, 0.43, "oak_trim")
    rbox(-0.44, 0.44, -0.94, 0.94, 0.432, 0.62, "linen")
    rbox(-0.445, 0.445, -0.945, 0.36, 0.622, 0.68, quilt_mk)
    rbox(-0.34, 0.34, 0.50, 0.88, 0.622, 0.70, "linen")
    rbox(-0.30, 0.30, 0.54, 0.84, 0.702, 0.75, "linen")
    rbox(-0.44, 0.44, 0.964, 1.015, 0.34, 0.92, "oak_trim")

def _add_study_desk(mb, cu, cv, z0, yaw_deg=0.0):
    ang = math.radians(yaw_deg); ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mk):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mk)
    rbox(-0.64, 0.64, -0.32, 0.32, 0.72, 0.77, "walnut")
    rbox(-0.60, -0.54, -0.28, 0.28, 0.0, 0.72, "walnut")
    rbox( 0.16,  0.60, -0.28, 0.28, 0.06, 0.72, "walnut")
    rbox( 0.18,  0.58, -0.24, 0.26, 0.0, 0.06, "black_mat")
    for dz in (0.14, 0.34, 0.54):
        rbox(0.20, 0.56, -0.302, -0.286, dz, dz + 0.14, "oak_trim")
        rbox(0.32, 0.44, -0.320, -0.304, dz + 0.055, dz + 0.082, "brass")
    add_open_laptop(mb, cu - 0.14 * ca - 0.02 * sa, cv - 0.14 * sa + 0.02 * ca, z0 + 0.772, yaw_deg=yaw_deg)
    add_curved_chair(mb, cu - 0.16 * ca + 0.56 * sa, cv - 0.16 * sa - 0.56 * ca, z0, yaw_deg=yaw_deg, seat_mk="sn_navy", back_mk="black_mat", leg_mk="chrome", swivel=True)

def _add_toilet(mb, cu, cv, z0, yaw_deg=0.0):
    """Sculpted multi-part vitreous-china elongated oval commercial toilet + Sloan flushometer (0 SAT!)."""
    ang = math.radians(yaw_deg); ca, sa = math.cos(ang), math.sin(ang)
    def pt2(lx, ly): return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    def pt3(lx, ly, lz): u, v = pt2(lx, ly); return (u, v, z0 + lz)
    def oval_pts(cy_off, rx, ry, n=16):
        return [pt2(rx * math.cos(2 * math.pi * k / n), cy_off + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
    mb.prism_uv(oval_pts(0.02, 0.135, 0.22, 16), z0, z0 + 0.055, "porcelain")
    mb.prism_uv(oval_pts(0.00, 0.095, 0.155, 14), z0 + 0.057, z0 + 0.235, "porcelain")
    mb.prism_uv(oval_pts(-0.14, 0.145, 0.12, 14), z0 + 0.242, z0 + 0.39, "porcelain")
    mb.prism_uv(oval_pts(0.07, 0.178, 0.245, 18), z0 + 0.237, z0 + 0.335, "porcelain")
    n_r = 16
    for k in range(n_r):
        a0, a1 = 2 * math.pi * k / n_r, 2 * math.pi * (k + 1) / n_r
        o0, o1 = pt2(0.185*math.cos(a0), 0.08+0.255*math.sin(a0)), pt2(0.185*math.cos(a1), 0.08+0.255*math.sin(a1))
        i0, i1 = pt2(0.125*math.cos(a0), 0.08+0.185*math.sin(a0)), pt2(0.125*math.cos(a1), 0.08+0.185*math.sin(a1))
        mb.prism_uv([o0, o1, i1, i0], z0 + 0.337, z0 + 0.392, "porcelain")
        if not (3 <= k <= 4):
            mb.prism_uv([o0, o1, i1, i0], z0 + 0.395, z0 + 0.422, "porcelain")
    mb.prism_uv(oval_pts(0.08, 0.11, 0.155, 14), z0 + 0.336, z0 + 0.342, "glass")
    mb.cyl_z(*pt2(0.0, -0.22), z0 + 0.38, z0 + 0.74, 0.020, 0.020, segs=10, mk="chrome")
    mb.cyl_z(*pt2(0.0, -0.22), z0 + 0.742, z0 + 0.86, 0.044, 0.044, segs=12, mk="chrome")
    mb.cyl_axis(pt3(0.0, -0.22, 0.80), pt3(0.0, -0.36, 0.80), 0.024, "chrome", segs=10)
    mb.cyl_axis(pt3(0.0, -0.35, 0.80), pt3(0.0, -0.37, 0.80), 0.052, "chrome", segs=12)
    mb.cyl_axis(pt3(0.04, -0.22, 0.79), pt3(0.16, -0.18, 0.78), 0.011, "chrome", segs=8)

def _add_trough_sink(pr, u_wall, v_ctr, z0):
    """2022 Renovated Beta Zeta Wall-Mounted Sleek White Double-Faucet Trough Sink (Spring 2022 page_0 middle-right!)."""
    # Hollow 3D recessed porcelain rectangular trough basin (0.50m D x 1.48m W, mounted at z0+0.78..0.90!)
    pr.box(u_wall, u_wall + 0.50, v_ctr - 0.74, v_ctr + 0.74, z0 + 0.76, z0 + 0.795, "porcelain")       # Basin bottom
    pr.box(u_wall, u_wall + 0.09, v_ctr - 0.74, v_ctr + 0.74, z0 + 0.796, z0 + 0.90, "porcelain")       # Back deck ledge
    pr.box(u_wall + 0.44, u_wall + 0.50, v_ctr - 0.74, v_ctr + 0.74, z0 + 0.796, z0 + 0.90, "porcelain")# Front lip
    pr.box(u_wall + 0.092, u_wall + 0.438, v_ctr - 0.74, v_ctr - 0.68, z0 + 0.796, z0 + 0.90, "porcelain")
    pr.box(u_wall + 0.092, u_wall + 0.438, v_ctr + 0.68, v_ctr + 0.74, z0 + 0.796, z0 + 0.90, "porcelain")
    # Twin curved chrome gooseneck faucets, chrome drains, under-sink P-traps & soap pumps!
    for dv in (-0.36, 0.36):
        sv = v_ctr + dv
        pr.cyl_z(u_wall + 0.26, sv, z0 + 0.796, z0 + 0.804, 0.026, 0.026, segs=12, mk="chrome")  # Drain
        pr.cyl_z(u_wall + 0.24, sv, z0 + 0.52, z0 + 0.758, 0.018, 0.018, segs=10, mk="chrome")   # Tailpipe
        pr.cyl_axis((u_wall + 0.24, sv, z0 + 0.54), (u_wall, sv, z0 + 0.54), 0.018, "chrome", segs=8)
        pr.cyl_z(u_wall + 0.05, sv, z0 + 0.902, z0 + 1.04, 0.014, 0.014, segs=10, mk="chrome")
        pr.cyl_axis((u_wall + 0.05, sv, z0 + 1.035), (u_wall + 0.12, sv, z0 + 1.10), 0.012, "chrome", segs=8)
        pr.cyl_axis((u_wall + 0.12, sv, z0 + 1.10),  (u_wall + 0.20, sv, z0 + 1.10), 0.012, "chrome", segs=8)
        pr.cyl_axis((u_wall + 0.20, sv, z0 + 1.10),  (u_wall + 0.23, sv, z0 + 1.03), 0.012, "chrome", segs=8)
        pr.cyl_z(u_wall + 0.05, sv + 0.14, z0 + 0.902, z0 + 1.01, 0.024, 0.020, segs=10, mk="chrome")
    # Wide dark-framed reflective mirror directly above trough sink (Spring 2022 page_0!)
    pr.box(u_wall, u_wall + 0.04, v_ctr - 0.72, v_ctr + 0.72, z0 + 1.18, z0 + 2.24, "charcoal")
    pr.box(u_wall + 0.042, u_wall + 0.056, v_ctr - 0.67, v_ctr + 0.67, z0 + 1.23, z0 + 2.19, "mirror")

def build_interior_upper(mats, col, root):
    mb = MeshBuilder("SN_Int_Upper_Arch", mats)
    pr = MeshBuilder("SN_Int_Upper_Props", mats)
    Z2 = Z_F1 + 0.13   # 3.58m
    Z2C = Z_F2         # 6.75m
    Z3 = Z_F2 + 0.13   # 6.88m
    Z3C = Z_EAVE - 0.20# 9.95m (cleanly 2cm below exterior eave cornice 9.97m -> 0 seam, 100% visible 3F ceiling troffers!)

    # 1. LEVEL 2 & LEVEL 3 SEALED FLOOR FINISHES & CEILING SLABS (aligned around stairwell u=[1.95..4.15], v=[1.25..5.85]!)
    # F2 Dark Walnut Plank Flooring (matching Spring 2022 page_2 2F Hallway!) + Geometric Bath Tile in 2F Bath!
    for z_flr, z_top, is_f3 in [(Z2 - 0.008, Z2 + 0.004, False), (Z3 - 0.008, Z3 + 0.004, True)]:
        mb.box(U_W + 0.20, U_CW - 0.006, V_S_W + 0.20, V_N_M - 0.20, z_flr, z_top, "walnut_flr")
        mb.box(U_CW, 1.944, V_S_C + 0.20, V_N_M - 0.20, z_flr, z_top, "walnut_flr")
        mb.box(1.95, U_CE + 0.18, V_S_C + 0.20, 1.244, z_flr, z_top, "walnut_flr")
        mb.box(1.95, U_CE + 0.18, 5.856, V_N_M - 0.20, z_flr, z_top, "walnut_flr")
        mb.box(U_CE + 0.20, U_E - 0.20, V_S_E + 0.20, V_N_E - 0.20, z_flr, z_top, "walnut_flr")
    # F2 Ceiling (= F3 subfloor) & F3 Ceiling (sealed insulated ceiling cleanly below eave cornice 9.97m -> 0 SAT!)
    for z_c0, z_c1 in [(Z2C, Z2C + 0.12), (Z3C - 0.01, Z3C + 0.015)]:
        mb.box(U_W + 0.20, U_CW - 0.006, V_S_W + 0.20, V_N_M - 0.20, z_c0, z_c1, "ceiling")
        mb.box(U_CW, 1.944, V_S_C + 0.20, V_N_M - 0.20, z_c0, z_c1, "ceiling")
        mb.box(1.95, U_CE + 0.18, V_S_C + 0.20, 1.244, z_c0, z_c1, "ceiling")
        mb.box(1.95, U_CE + 0.18, 5.856, V_N_M - 0.20, z_c0, z_c1, "ceiling")
        mb.box(U_CE + 0.20, U_E - 0.20, V_S_E + 0.20, V_N_E - 0.20, z_c0, z_c1, "ceiling")
    # F2 & F3 Bathroom Geometric Grey-and-White Patterned Tile Floor (u=[9.20..13.95], v=[-2.30..+2.70]!)
    mb.box(9.20, U_E - 0.35, -2.30, 2.70, Z2 + 0.006, Z2 + 0.018, "bath_floor")
    mb.box(9.20, U_E - 0.35, -2.30, 2.70, Z3 + 0.006, Z3 + 0.018, "bath_floor")

    # Staircase Run F2 -> F3 w/ solid sloped soffits + continuous 4-sided stairwell fascia/bulkhead from F1 ceiling Z_F1 -> Z2C (0 joist cavity/sky sliver in int_01!)
    mb.box(1.952, 2.025, 1.256, 5.844, Z_F1 + 0.002, Z2 + 0.004, "plaster")   # West F1-F2 slab edge fascia rim (walkable F2 exit above!)
    mb.box(1.952, 2.035, 1.256, 4.55,  Z2 + 0.006,   Z2C - 0.004, "plaster")  # F2 West stairwell enclosure wall
    mb.box(2.046, 4.165, 1.256, 1.320, Z_F1 + 0.002, Z2C - 0.004, "plaster")  # Continuous South fascia + F2 stairwell wall
    mb.box(2.046, 4.165, 5.790, 5.844, Z_F1 + 0.002, Z2C - 0.004, "plaster")  # Continuous North fascia + F2 stairwell wall (100% seals int_01!)
    mb.box(4.175, 4.240, 1.256, 5.844, Z_F1 + 0.002, Z2C - 0.004, "plaster")  # Continuous East fascia + F2 stairwell wall (100% seals East light!)
    for i in range(8):
        va = 4.65 - i * 0.28; zz = Z2 + (i + 1) * 0.205
        mb.box(2.05, 3.05, va - 0.30, va, zz - 0.20, zz, "oak_trim")
        mb.cyl_z(2.09, va - 0.14, zz, zz + 0.86, 0.020, 0.020, segs=8, mk="walnut")
    mb.quad((2.05, 4.65, Z2 + 0.02), (3.05, 4.65, Z2 + 0.02), (3.05, 2.38, Z2 + 1.50), (2.05, 2.38, Z2 + 1.50), "plaster")
    mb.box(2.05, 4.12, 1.30, 2.38, Z2 + 1.56, Z2 + 1.68, "oak_trim")
    for j in range(8):
        va = 2.38 + j * 0.28; zz = Z2 + 1.68 + (j + 1) * 0.202
        mb.box(3.10, 4.12, va, va + 0.30, zz - 0.198, zz, "oak_trim")
        mb.cyl_z(3.14, va + 0.14, zz, zz + 0.86, 0.020, 0.020, segs=8, mk="walnut")
    mb.quad((3.10, 2.38, Z2 + 1.52), (4.12, 2.38, Z2 + 1.52), (4.12, 4.62, Z3 - 0.16), (3.10, 4.62, Z3 - 0.16), "plaster")
    mb.cyl_axis((2.09, 4.65, Z2 + 1.06), (2.09, 2.38, Z2 + 2.54), 0.032, "walnut", segs=10)
    mb.cyl_axis((3.14, 2.38, Z2 + 2.54), (3.14, 4.62, Z3 + 0.90), 0.032, "walnut", segs=10)
    mb.box(1.94, 4.12, 1.18, 1.26, Z3 + 0.92, Z3 + 0.98, "walnut")
    for bu in (2.00, 2.45, 2.90, 3.35, 3.80, 4.08):
        mb.cyl_z(bu, 1.22, Z3 + 0.006, Z3 + 0.92, 0.020, 0.020, segs=8, mk="walnut")

    # 2. LEVEL 2 CENTRAL CORRIDOR & SUITE PARTITIONS (matching Spring 2022 page_2 2F Hallway w/ charcoal chair rail!)
    # Main E-W corridor walls along v = +1.15 (North side) and v = -0.85 (South side) across u = [-11.5..+9.1]
    mb.wall_with_holes("V",  1.15, 0.14, -11.40, 1.94, Z2 + 0.006, Z2C - 0.004,
                       [(-10.10, -9.15, Z2 + 0.006, Z2 + 2.18), (-3.80, -2.85, Z2 + 0.006, Z2 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("V", -0.85, 0.14, -11.40, 7.20, Z2 + 0.006, Z2C - 0.004,
                       [(-10.10, -9.15, Z2 + 0.006, Z2 + 2.18), (-2.20, -1.25, Z2 + 0.006, Z2 + 2.18), (5.50, 6.45, Z2 + 0.006, Z2 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    # East Wing N-S Corridor walls at u = +7.20 (West) and u = +9.10 (East) running v = -2.30..+8.00!
    mb.wall_with_holes("U", 7.20, 0.14, 1.20, 7.75, Z2 + 0.006, Z2C - 0.004,
                       [(4.50, 5.45, Z2 + 0.006, Z2 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("U", 9.08, 0.14, -2.30, 7.75, Z2 + 0.006, Z2C - 0.004,
                       [(1.35, 2.28, Z2 + 0.006, Z2 + 2.18), (4.50, 5.45, Z2 + 0.006, Z2 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    # Suite cross-dividers aligned strictly to masonry piers (8mm clear of corridor walls -> 0 SAT, 0 blocked windows!)
    mb.wall_with_holes("U", -6.54, 0.14,  1.298, V_N_M - 0.34, Z2 + 0.006, Z2C - 0.004, [], "plaster", "plaster")
    mb.wall_with_holes("U", -6.54, 0.14, V_S_C + 0.34, -0.858, Z2 + 0.006, Z2C - 0.004, [], "plaster", "plaster")
    mb.wall_with_holes("V",  7.75, 0.14,  U_CE + 0.34, U_E - 0.34, Z2 + 0.006, Z2C - 0.004, [(7.55, 8.55, Z2 + 0.006, Z2 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("V",  2.70, 0.14,  9.224, U_E - 0.34, Z2 + 0.006, Z2C - 0.004, [], "bath_wall", "plaster", out_side="-")
    mb.wall_with_holes("V", -2.32, 0.14,  U_CE + 0.34, U_E - 0.34, Z2 + 0.006, Z2C - 0.004, [(7.55, 8.55, Z2 + 0.006, Z2 + 2.18)], "plaster", "bath_wall", out_side="-", mk_jamb="charcoal")
    # Signature 2022 2F Hallway Bold Charcoal Chair Rail & Baseboard (Spring 2022 page_2 middle-left!)
    for ua, ub, va, vb in [
        (-9.12, -3.82,  1.125,  1.148), (-2.82, 1.90,  1.125,  1.148),
        (-9.12, -2.22, -0.708, -0.685), (-1.22, 5.48, -0.708, -0.685),
        ( 7.342, 7.365, 1.22, 4.48), (7.342, 7.365, 5.48, 7.72),
        ( 9.055, 9.078, -2.28, 1.32), (9.055, 9.078, 2.30, 4.48),
    ]:
        mb.box(ua, ub, va, vb, Z2 + 0.006, Z2 + 0.14, "charcoal")
        mb.box(ua, ub, va, vb, Z2 + 1.06, Z2 + 1.14, "charcoal")
    pr.art_panel(-6.80, -5.20, 1.08, 1.12, Z2 + 1.28, Z2 + 2.12, "S", "tex_purdue", "walnut")

    # 3. RENOVATED 2F COMMUNAL BATHROOM (u=[+9.22..+13.95], v=[-2.18..+2.68], Frosted East Window v=+0.20, Spring 2022 page_0!)
    # Large-format horizontal white & warm-grey tile walls on all 4 sides (clear of entry door v=1.35..2.28 & frosted window!)
    mb.box(9.224, 9.255, -2.18, 1.33, Z2 + 0.02, Z2C - 0.02, "bath_wall")
    mb.box(9.224, 9.255,  2.30, 2.68, Z2 + 0.02, Z2C - 0.02, "bath_wall")
    mb.box(13.91, 13.95, -2.18, -0.38, Z2 + 0.02, Z2C - 0.02, "bath_wall")
    mb.box(13.91, 13.95,  0.78,  2.68, Z2 + 0.02, Z2C - 0.02, "bath_wall")
    mb.box(13.91, 13.95, -0.38,  0.78, Z2 + 0.02, 4.66, "bath_wall")
    # TWO Sleek Wall-Mounted White Double-Faucet Trough Sinks w/ Wide Dark-Framed Mirrors + Linear Vanity LED Light Bar (Spring 2022 page_0!)
    _add_trough_sink(pr, 9.26, -1.25, Z2 + 0.02)
    _add_trough_sink(pr, 9.26,  0.48, Z2 + 0.02)
    pr.box(9.26, 9.35, -1.98, 1.22, Z2 + 2.30, Z2 + 2.38, "chrome")                   # Continuous brushed-chrome linear vanity light bar!
    pr.box(9.352, 9.385, -1.94, 1.18, Z2 + 2.312, Z2 + 2.368, "lamp_glow")            # Glowing LED diffuser bar above mirrors!
    mb.cyl_z(11.40, -1.15, Z2C - 0.042, Z2C - 0.004, 0.22, 0.22, segs=16, mk="chrome")
    mb.cyl_z(11.40, -1.15, Z2C - 0.056, Z2C - 0.043, 0.185, 0.185, segs=16, mk="lamp_glow")
    # Framed Ajar Solid-Oak Privacy Entry Door hinged on North jamb (u=9.22, v=2.26) swinging cleanly inward/North!
    bd_a = math.radians(15.0)
    bp0 = (9.24, 2.26); bp1 = (9.24 + 0.84 * math.cos(bd_a), 2.26 + 0.84 * math.sin(bd_a))
    pr.prism_uv([bp0, bp1, (bp1[0] - 0.04*math.sin(bd_a), bp1[1] + 0.04*math.cos(bd_a)),
                 (bp0[0] - 0.04*math.sin(bd_a), bp0[1] + 0.04*math.cos(bd_a))], Z2 + 0.02, Z2 + 2.16, "oak_door")
    pr.cyl_axis((9.24 + 0.72*math.cos(bd_a), 2.26 + 0.72*math.sin(bd_a) - 0.03, Z2 + 0.98),
                (9.24 + 0.80*math.cos(bd_a), 2.26 + 0.80*math.sin(bd_a) - 0.03, Z2 + 0.98), 0.014, "brass", segs=8)
    # Wooden Linen Cubby Shelf Alcove on North Bathroom Wall (Spring 2022 page_0 middle-right!) + Towel Dispenser & Waste Bin!
    pr.box(10.55, 11.45, 2.25, 2.68, Z2 + 0.02, Z2 + 2.15, "walnut")
    for sz in (0.45, 0.90, 1.35, 1.80):
        pr.box(10.58, 11.42, 2.20, 2.64, Z2 + sz, Z2 + sz + 0.035, "oak_trim")
        pr.box(10.75, 11.25, 2.26, 2.58, Z2 + sz + 0.038, Z2 + sz + 0.22, "linen")  # Folded bath towels!
    pr.box(11.65, 12.05, 2.46, 2.68, Z2 + 1.15, Z2 + 1.65, "stainless")             # North wall dispenser
    pr.box(11.62, 12.08, 2.38, 2.68, Z2 + 0.02, Z2 + 0.65, "stainless")             # North wall waste bin
    # Brushed-stainless towel dispenser w/ dark paper slot & open-chute waste bin on South tiled wall between sinks & open stall!
    pr.box(10.18, 10.58, -2.16, -1.94, Z2 + 1.15, Z2 + 1.65, "stainless")
    pr.box(10.22, 10.54, -1.930, -1.918, Z2 + 1.19, Z2 + 1.26, "black_mat")           # Paper towel dispensing slot (10mm proud -> 0 SAT!)
    pr.box(10.22, 10.54, -1.930, -1.920, Z2 + 1.56, Z2 + 1.60, "chrome")              # Brushed-chrome dispenser accent
    pr.box(10.14, 10.62, -2.16, -1.86, Z2 + 0.02, Z2 + 0.64, "stainless")
    pr.box(10.19, 10.57, -2.11, -1.91, Z2 + 0.652, Z2 + 0.665, "black_mat")           # Dark recessed open trash chute
    pr.box(10.13, 10.63, -2.16, -1.85, Z2 + 0.642, Z2 + 0.668, "chrome", skip=("+Z", "-Z")) # Crisp top stainless bezel
    # Dark-Navy Pilastered Toilet Stalls along South Bathroom Wall (v = -2.18..-0.62, u = 11.15..13.88, 34cm door clearance!)
    for pu in (11.15, 12.50, 13.86):
        pr.box(pu - 0.04, pu + 0.04, -0.76, -0.62, Z2 + 0.02, Z2 + 2.12, "navy_wall")
        pr.box(pu - 0.025, pu + 0.025, -2.16, -0.764, Z2 + 0.34, Z2 + 1.98, "navy_wall")
    pr.box(11.11, 13.90, -0.73, -0.65, Z2 + 2.122, Z2 + 2.18, "chrome")
    # Stall 1 (East): closed door w/ chrome pull; Stall 2 (Center-West): ajar 100 deg hinged FLUSH to center pilaster w/ barrel hinges!
    pr.box(12.56, 13.80, -0.72, -0.67, Z2 + 0.34, Z2 + 1.96, "navy_wall")
    pr.cyl_z(12.68, -0.64, Z2 + 1.02, Z2 + 1.18, 0.010, 0.010, segs=8, mk="chrome")
    da = math.radians(102.0); dl = 0.78
    p0d = (12.456, -0.68); p1d = (12.456 + dl * math.cos(da), -0.68 + dl * math.sin(da))
    pr.prism_uv([p0d, p1d, (p1d[0] - 0.036*math.sin(da), p1d[1] + 0.036*math.cos(da)),
                 (p0d[0] - 0.036*math.sin(da), p0d[1] + 0.036*math.cos(da))], Z2 + 0.34, Z2 + 1.96, "navy_wall")
    for hz in (Z2 + 0.56, Z2 + 1.72):
        pr.cyl_z(12.456, -0.68, hz, hz + 0.08, 0.014, 0.014, segs=8, mk="chrome")
    _add_toilet(pr, 11.82, -1.78, Z2 + 0.02, yaw_deg=0.0)
    _add_toilet(pr, 13.18, -1.78, Z2 + 0.02, yaw_deg=0.0)
    # Full Side & Rear Tubular Chrome ADA Grab Bars w/ Wall Flanges + TP Dispenser!
    pr.cyl_axis((11.24, -1.96, Z2 + 0.88), (11.24, -0.92, Z2 + 0.88), 0.018, "chrome", segs=10)
    for gv in (-1.92, -0.96):
        pr.cyl_axis((11.175, gv, Z2 + 0.88), (11.24, gv, Z2 + 0.88), 0.016, "chrome", segs=8)
    pr.cyl_axis((11.36, -2.10, Z2 + 0.88), (12.28, -2.10, Z2 + 0.88), 0.018, "chrome", segs=10)
    for gu in (11.40, 12.24):
        pr.cyl_axis((gu, -2.178, Z2 + 0.88), (gu, -2.10, Z2 + 0.88), 0.016, "chrome", segs=8)
    pr.box(12.40, 12.46, -1.58, -1.36, Z2 + 0.68, Z2 + 0.84, "stainless")
    # Tiled Shower Stall in NE corner of Bathroom (u = 12.50..13.90, v = 1.35..2.66)
    pr.box(12.48, 12.56, 1.35, 2.66, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.box(12.564, 13.90, 1.35, 1.43, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.cyl_axis((12.52, 1.38, Z2 + 2.06), (12.52, 2.66, Z2 + 2.06), 0.016, "chrome", segs=10)
    for cv_s in (2.22, 2.34, 2.46, 2.58):
        pr.cyl_z(12.52, cv_s, Z2 + 0.18, Z2 + 2.04, 0.046, 0.040, segs=10, mk="linen")
    pr.cyl_z(13.80, 2.00, Z2 + 1.75, Z2 + 2.02, 0.015, 0.015, segs=8, mk="chrome")
    pr.cyl_z(13.68, 2.00, Z2 + 1.95, Z2 + 2.04, 0.07, 0.02, segs=12, mk="chrome")

    # 4. SIX FURNISHED TWO-BROTHER RESIDENTIAL SUITES ON LEVEL 2!
    # Suite 201 (NW West Wing: u=[-16.0..-6.6], v=[+1.3..+6.35])
    _add_bed(pr, -14.80,  5.25, Z2 + 0.006, yaw_deg=90.0, quilt_mk="sn_navy")
    _add_bed(pr, -14.80,  2.45, Z2 + 0.006, yaw_deg=90.0, quilt_mk="book_gold")
    _add_study_desk(pr, -8.40, 5.95, Z2 + 0.006, yaw_deg=0.0)
    _add_study_desk(pr, -8.40, 1.65, Z2 + 0.006, yaw_deg=180.0)
    pr.box(-13.20, -10.20, 2.40, 5.20, Z2 + 0.006, Z2 + 0.018, "rug_navy")
    pr.box(-7.35, -6.60, 3.00, 4.70, Z2 + 0.006, Z2 + 2.08, "walnut")
    pr.art_panel(-6.60, -6.55, 1.65, 2.65, Z2 + 1.32, Z2 + 2.18, "W", "tex_crest", "walnut")
    # Nightstand w/ brass lamp between beds (below West sill z=4.68!) + North-pier walnut dresser & Purdue print!
    pr.box(-15.95, -15.42, 3.55, 4.15, Z2 + 0.006, Z2 + 0.58, "oak_trim")
    pr.cyl_z(-15.68, 3.85, Z2 + 0.582, Z2 + 0.80, 0.055, 0.028, segs=10, mk="brass")
    pr.cyl_z(-15.68, 3.85, Z2 + 0.802, Z2 + 1.00, 0.14, 0.09, segs=12, mk="lamp_glow")
    pr.box(-12.85, -11.45, 5.79, 6.32, Z2 + 0.006, Z2 + 0.96, "walnut")
    for dz in (0.14, 0.36, 0.58, 0.78):
        pr.box(-12.78, -11.52, 5.772, 5.788, Z2 + dz, Z2 + dz + 0.16, "oak_trim")
    pr.art_panel(-12.75, -11.55, 6.30, 6.35, Z2 + 1.24, Z2 + 2.12, "S", "tex_purdue", "walnut")

    # Suite 201 NW baseboards (white trim 12mm proud of West & North inner walls -> 0 SAT, crisp finish in int_10!)
    mb.box(U_W + 0.352, U_W + 0.372, 1.32, 6.34, Z2 + 0.006, Z2 + 0.14, "white_trim")
    mb.box(U_W + 0.378, -6.56, 6.348, 6.368, Z2 + 0.006, Z2 + 0.14, "white_trim")

    # Suite 202 (SW West Wing: u=[-16.0..-6.6], v=[-7.8..-0.95])
    _add_bed(pr, -14.80, -2.35, Z2 + 0.006, yaw_deg=90.0, quilt_mk="book_gold")
    _add_bed(pr, -14.80, -6.45, Z2 + 0.006, yaw_deg=90.0, quilt_mk="sn_navy")
    _add_study_desk(pr, -8.60, -7.45, Z2 + 0.006, yaw_deg=180.0)
    pr.box(-12.90, -10.10, -5.60, -3.10, Z2 + 0.006, Z2 + 0.012, "rug_gold")

    # Suite 203 (Center North: u=[-6.4..+1.8], v=[+1.3..+6.35]) & Suite 204 (Center South: u=[-6.4..+4.2], v=[-3.3..-0.95])
    _add_bed(pr, -5.30, 5.20, Z2 + 0.006, yaw_deg=90.0, quilt_mk="sn_navy")
    _add_study_desk(pr, -0.20, 5.95, Z2 + 0.006, yaw_deg=0.0)
    _add_bed(pr, -5.00, -2.25, Z2 + 0.006, yaw_deg=90.0, quilt_mk="book_gold")
    _add_study_desk(pr,  1.20, -2.95, Z2 + 0.006, yaw_deg=180.0)

    # Suite 205 (NE East Wing: u=[+4.6..+13.9], v=[+7.9..+13.15]) & Suite 206 (SE East Wing: u=[+4.6..+13.9], v=[-7.9..-2.45])
    _add_bed(pr, 12.60, 12.00, Z2 + 0.006, yaw_deg=-90.0, quilt_mk="sn_navy")
    _add_bed(pr,  6.00, 12.00, Z2 + 0.006, yaw_deg=90.0, quilt_mk="book_gold")
    _add_study_desk(pr, 11.40, 8.28, Z2 + 0.006, yaw_deg=180.0)
    pr.box(7.80, 10.80, 9.60, 12.10, Z2 + 0.006, Z2 + 0.018, "rug_navy")
    # North-pier walnut dresser + lamp + Sigma Nu Crest (between windows u=6.75 & 11.85!) + bedside nightstand!
    pr.box(8.55, 10.05, 12.59, 13.13, Z2 + 0.006, Z2 + 0.96, "walnut")
    for dz in (0.14, 0.36, 0.58, 0.78):
        pr.box(8.62, 9.98, 12.572, 12.588, Z2 + dz, Z2 + dz + 0.16, "oak_trim")
    pr.art_panel(8.80, 9.80, 13.10, 13.15, Z2 + 1.24, Z2 + 2.24, "S", "tex_crest", "walnut")
    pr.box(13.32, 13.86, 10.55, 11.15, Z2 + 0.006, Z2 + 0.58, "oak_trim")
    pr.cyl_z(13.59, 10.85, Z2 + 0.582, Z2 + 0.80, 0.055, 0.028, segs=10, mk="brass")
    pr.cyl_z(13.59, 10.85, Z2 + 0.802, Z2 + 1.00, 0.14, 0.09, segs=12, mk="lamp_glow")
    # Suite 205 NE crisp baseboards along North, East & South walls (12mm proud -> 0 SAT, visible in int_11!)
    mb.box(4.65, U_E - 0.378, 13.158, 13.178, Z2 + 0.006, Z2 + 0.14, "white_trim")
    mb.box(U_E - 0.372, U_E - 0.352, 7.92, 13.15, Z2 + 0.006, Z2 + 0.14, "white_trim")
    mb.box(8.60, U_E - 0.378, 7.902, 7.922, Z2 + 0.006, Z2 + 0.14, "white_trim")
    _add_bed(pr, 12.60, -6.70, Z2 + 0.006, yaw_deg=-90.0, quilt_mk="book_gold")
    _add_bed(pr,  6.00, -6.70, Z2 + 0.006, yaw_deg=90.0, quilt_mk="sn_navy")
    _add_study_desk(pr, 10.60, -2.85, Z2 + 0.006, yaw_deg=0.0)

    # 5. LEVEL 3 "THIRD FLOOR STUDY ROOM" (West Wing u=[-16.0..-6.6], v=[-7.88..+6.35], Spring 2022 page_0 bottom-right!)
    # Iconic horizontal recessed white shiplap accent wall on East Study Room wall (u = -6.62) + Study Room partition!
    mb.wall_with_holes("U", -6.62, 0.14, V_S_C + 0.34, V_N_M - 0.34, Z3 + 0.006, Z3C - 0.004,
                       [(0.10, 1.35, Z3 + 0.006, Z3 + 2.25)], "plaster", "plaster", mk_jamb="charcoal")
    # Horizontal architectural shiplap reveal ribs on Study Room East wall (matching Spring 2022 page_0 bottom-right!)
    for sz_r in [0.45, 0.85, 1.25, 1.65, 2.05, 2.45, 2.85]:
        mb.box(-6.645, -6.622, -3.20, 0.06, Z3 + sz_r, Z3 + sz_r + 0.025, "white_trim")
        mb.box(-6.645, -6.622,  1.38, 6.30, Z3 + sz_r, Z3 + sz_r + 0.025, "white_trim")
    # 3 Collaborative Walnut Study Tables + 12 Wide-Back Ergonomic Study Chairs + Laptops + Emerald Bankers Lamps + Bookcases + Whiteboard!
    pr.art_panel(-6.68, -6.63, 2.30, 4.90, Z3 + 1.15, Z3 + 2.45, "W", "tex_wb", "chrome")  # Exam Review Whiteboard!
    for tv_s in (-4.40, -0.60, 3.20):
        pr.box(-13.80, -9.80, tv_s - 0.52, tv_s + 0.52, Z3 + 0.74, Z3 + 0.80, "walnut")
        for lu in (-13.50, -10.10):
            for lv in (tv_s - 0.42, tv_s + 0.42):
                pr.cyl_z(lu, lv, Z3 + 0.006, Z3 + 0.74, 0.032, 0.032, segs=10, mk="walnut")
        for cu_s in (-13.00, -11.80, -10.60):
            add_curved_chair(pr, cu_s, tv_s - 0.72, Z3 + 0.006, yaw_deg=0.0, seat_mk="sn_navy", back_mk="walnut", leg_mk="walnut")
            add_curved_chair(pr, cu_s, tv_s + 0.72, Z3 + 0.006, yaw_deg=180.0, seat_mk="sn_navy", back_mk="walnut", leg_mk="walnut")
        add_open_laptop(pr, -12.90, tv_s - 0.14, Z3 + 0.802, yaw_deg=0.0)
        add_open_laptop(pr, -10.70, tv_s + 0.14, Z3 + 0.802, yaw_deg=180.0)
        # Weighted stepped-brass deep-emerald glass bankers lamp centered on each study table!
        pr.cyl_z(-11.80, tv_s, Z3 + 0.802, Z3 + 0.835, 0.095, 0.082, segs=14, mk="brass")
        pr.cyl_z(-11.80, tv_s, Z3 + 0.836, Z3 + 0.865, 0.055, 0.032, segs=12, mk="brass")
        pr.cyl_z(-11.80, tv_s, Z3 + 0.866, Z3 + 1.12, 0.015, 0.015, segs=8, mk="brass")
        pr.cyl_axis((-11.94, tv_s, Z3 + 1.15), (-11.66, tv_s, Z3 + 1.15), 0.062, "banker_grn", segs=14)
        pr.cyl_axis((-11.96, tv_s, Z3 + 1.15), (-11.942, tv_s, Z3 + 1.15), 0.065, "brass", segs=14)
        pr.cyl_axis((-11.658, tv_s, Z3 + 1.15), (-11.64, tv_s, Z3 + 1.15), 0.065, "brass", segs=14)
        # Architectural recessed ceiling LED troffer panel centered above each collaborative study table (visible in int_12!)
        mb.box(-12.75, -10.85, tv_s - 0.28, tv_s + 0.28, Z3C - 0.045, Z3C - 0.002, "white_trim")
        mb.box(-12.68, -10.92, tv_s - 0.22, tv_s + 0.22, Z3C - 0.052, Z3C - 0.046, "lamp_glow")
    # Crisp charcoal architectural baseboards around 3F Study Room perimeter (12mm proud -> 0 SAT, visible in int_12!)
    mb.box(U_W + 0.352, U_W + 0.372, -7.86, 6.34, Z3 + 0.006, Z3 + 0.14, "charcoal")
    mb.box(U_W + 0.378, -6.65, 6.348, 6.368, Z3 + 0.006, Z3 + 0.14, "charcoal")
    mb.box(-6.658, -6.634, -3.20, 0.08, Z3 + 0.006, Z3 + 0.14, "charcoal")
    mb.box(-6.658, -6.634,  1.38, 6.34, Z3 + 0.006, Z3 + 0.14, "charcoal")
    # Open-shelf walnut study bookcases centered strictly in blank pier between South windows (-12.50..-10.20 -> 0 blocked glass!)
    rng_bk = random.Random(1891)
    for bc_u0, bc_u1 in [(-12.55, -11.40), (-11.30, -10.15)]:
        pr.box(bc_u0, bc_u1, V_S_W + 0.35, V_S_W + 0.48, Z3 + 0.006, Z3 + 2.45, "walnut")
        for sz in (0.48, 0.96, 1.44, 1.92):
            pr.box(bc_u0 + 0.04, bc_u1 - 0.04, V_S_W + 0.482, V_S_W + 0.78, Z3 + sz, Z3 + sz + 0.03, "oak_trim")
            bx = bc_u0 + 0.08
            while bx < bc_u1 - 0.14:
                bw = rng_bk.uniform(0.06, 0.10); bh = rng_bk.uniform(0.24, 0.34)
                pr.box(bx, bx + bw - 0.008, V_S_W + 0.50, V_S_W + 0.75, Z3 + sz + 0.034, Z3 + sz + 0.034 + bh,
                       rng_bk.choice(["book_red", "sn_navy", "book_gold", "book_green"]))
                bx += bw

    # Level 3 Upper Residential Suites & Renovated 3F Communal Bathroom (100% populated floorplan!)
    mb.wall_with_holes("V",  1.15, 0.14, -6.48, 1.94, Z3 + 0.006, Z3C - 0.004, [(-3.80, -2.85, Z3 + 0.006, Z3 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("V", -0.85, 0.14, -6.48, 7.20, Z3 + 0.006, Z3C - 0.004, [(-2.20, -1.25, Z3 + 0.006, Z3 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("V",  7.75, 0.14, U_CE + 0.34, U_E - 0.34, Z3 + 0.006, Z3C - 0.004, [(7.55, 8.55, Z3 + 0.006, Z3 + 2.18)], "plaster", "plaster", mk_jamb="charcoal")
    mb.wall_with_holes("V", -2.32, 0.14, U_CE + 0.34, U_E - 0.34, Z3 + 0.006, Z3C - 0.004, [(7.55, 8.55, Z3 + 0.006, Z3 + 2.18)], "plaster", "bath_wall", out_side="-", mk_jamb="charcoal")
    mb.wall_with_holes("U",  9.08, 0.14, -2.30, 2.70, Z3 + 0.006, Z3C - 0.004, [(1.35, 2.28, Z3 + 0.006, Z3 + 2.18)], "plaster", "bath_wall", out_side="-", mk_jamb="charcoal")
    mb.wall_with_holes("V",  2.70, 0.14, 9.224, U_E - 0.34, Z3 + 0.006, Z3C - 0.004, [], "bath_wall", "plaster", out_side="-")
    _add_trough_sink(pr, 9.26, -1.25, Z3 + 0.02)
    _add_trough_sink(pr, 9.26,  0.48, Z3 + 0.02)
    for pu in (11.15, 12.50, 13.86):
        pr.box(pu - 0.04, pu + 0.04, -0.76, -0.62, Z3 + 0.02, Z3 + 2.12, "navy_wall")
        pr.box(pu - 0.025, pu + 0.025, -2.16, -0.764, Z3 + 0.34, Z3 + 1.98, "navy_wall")
    pr.box(11.11, 13.90, -0.73, -0.65, Z3 + 2.122, Z3 + 2.18, "chrome")
    _add_toilet(pr, 11.82, -1.78, Z3 + 0.02, yaw_deg=0.0)
    _add_toilet(pr, 13.18, -1.78, Z3 + 0.02, yaw_deg=0.0)
    pr.box(10.55, 11.45, 2.25, 2.68, Z3 + 0.02, Z3 + 2.15, "walnut")
    for cu_b, cv_b, yw, qm in [
        (-5.20,  5.20,  90.0, "book_gold"), (-5.00, -2.25,  90.0, "sn_navy"),
        (12.60, 12.00, -90.0, "sn_navy"),   ( 6.00, 12.00,  90.0, "book_gold"),
        (12.60, -6.70, -90.0, "book_gold"), ( 6.00, -6.70,  90.0, "sn_navy"),
    ]:
        _add_bed(pr, cu_b, cv_b, Z3 + 0.006, yaw_deg=yw, quilt_mk=qm)
    for cu_d, cv_d, yw in [(-0.40, 5.95, 0.0), (11.40, 8.28, 180.0), (10.60, -2.85, 0.0)]:
        _add_study_desk(pr, cu_d, cv_d, Z3 + 0.006, yaw_deg=yw)

    # 6. CIRCULAR BRUSHED-BRASS CEILING DRUM LIGHTS & INVISIBLE NATIVE CYCLES LIGHTS FOR F2 & F3!
    lights_up = [
        ("SN_L_F2_Hall_W",   -5.50,  0.15, Z2C - 0.12, 4.5, 1.4, 340),
        ("SN_L_F2_Hall_E",    8.15,  3.20, Z2C - 0.12, 1.4, 4.5, 320),
        ("SN_L_F2_SuiteNW", -11.50,  3.80, Z2C - 0.12, 3.4, 3.2, 440),
        ("SN_L_F2_SuiteSW", -11.50, -4.40, Z2C - 0.12, 3.4, 3.2, 420),
        ("SN_L_F2_SuiteCN",  -2.40,  4.00, Z2C - 0.12, 3.0, 2.8, 360),
        ("SN_L_F2_SuiteNE",  10.80, 11.20, Z2C - 0.12, 3.6, 3.2, 420),
        ("SN_L_F2_SuiteSE",   9.20, -5.20, Z2C - 0.12, 3.6, 3.2, 420),
        ("SN_L_F2_Bath",     11.40,  0.25, Z2C - 0.12, 3.2, 3.2, 520),
        ("SN_L_F3_Study_N", -11.50,  2.40, Z3C - 0.12, 4.2, 4.0, 520),
        ("SN_L_F3_Study_S", -11.50, -3.60, Z3C - 0.12, 4.2, 4.0, 520),
        ("SN_L_F3_Center",   -2.00,  1.20, Z3C - 0.12, 3.6, 3.6, 400),
        ("SN_L_F3_East_N",    9.20, 10.40, Z3C - 0.12, 3.6, 3.2, 400),
        ("SN_L_F3_East_S",    9.20, -5.20, Z3C - 0.12, 3.6, 3.2, 400),
    ]
    for nm, lu, lv, lz, sx, sy, en in lights_up:
        add_area_light(nm, col, root, lu, lv, lz, sx, sy, en)
        zc_f = Z2C if lz < 7.0 else Z3C
        mb.cyl_z(lu, lv, zc_f - 0.042, zc_f - 0.004, 0.22, 0.22, segs=16, mk="brass")
        mb.cyl_z(lu, lv, zc_f - 0.056, zc_f - 0.043, 0.185, 0.185, segs=16, mk="lamp_glow")

    return mb.to_object(col, root, recalc=False), pr.to_object(col, root, recalc=False)
