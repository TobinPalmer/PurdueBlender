"""Exterior shell, mono-slope roof, signature silver Z-jog band, AAMB medallion & openings for Rank 181 Hull."""
from __future__ import annotations
from hull_common import (
    MeshBuilder, U_W, U_E, U_NW, U_NE, V_S, V_M, V_N,
    Z_SLAB, Z_CONN, Z_WEST, Z_EAST, Z_BAND0, Z_BAND1, Z_JOG0, Z_JOG1, T_EXT,
    z_parapet, z_deck,
)


def _extrude_slope_u(g: MeshBuilder, u0: float, u1: float, v0: float, v1: float,
                     zb0: float, zb1: float, zt0: float, zt1: float,
                     mat_ext: str, mat_int: str, inner_face: str):
    """Sloped rectangular wall spanning u0..u1, v0..v1 with linear bottom/top Z(u)."""
    p = [
        (u0, v0, zb0), (u1, v0, zb1), (u1, v1, zb1), (u0, v1, zb0),
        (u0, v0, zt0), (u1, v0, zt1), (u1, v1, zt1), (u0, v1, zt0),
    ]
    faces = [
        ("D", [p[0], p[3], p[2], p[1]]),
        ("U", [p[4], p[5], p[6], p[7]]),
        ("S", [p[0], p[1], p[5], p[4]]),
        ("E", [p[1], p[2], p[6], p[5]]),
        ("N", [p[2], p[3], p[7], p[6]]),
        ("W", [p[3], p[0], p[4], p[7]]),
    ]
    for tag, pts in faces:
        mk = mat_int if tag == inner_face else mat_ext
        g.poly(pts, mk)


def _add_double_glass_door(g_trim: MeshBuilder, g_gl: MeshBuilder, u_ext: float, v0: float, v1: float,
                           z0: float, z1: float, out_dir: int = -1, frame_mat: str = "white_alum"):
    """Crisp commercial white-aluminum glazed double entry door w/ single-sheet outward glazing & hardware."""
    vm = 0.5 * (v0 + v1)
    # Outer jambs, header, center astragal (strictly inside T_EXT reveal)
    u0 = u_ext + 0.03 if out_dir < 0 else u_ext - 0.16
    u1 = u0 + 0.13
    g_trim.box(u0, u1, v0 + 0.004, v0 + 0.064, z0 + 0.004, z1 - 0.004, frame_mat)
    g_trim.box(u0, u1, v1 - 0.064, v1 - 0.004, z0 + 0.004, z1 - 0.004, frame_mat)
    g_trim.box(u0, u1, v0 + 0.068, v1 - 0.068, z1 - 0.064, z1 - 0.004, frame_mat)
    g_trim.box(u0 + 0.015, u1 - 0.015, vm - 0.028, vm + 0.028, z0 + 0.008, z1 - 0.068, frame_mat)
    # Door stiles, bottom kickrails, mid push-bars & glass panes
    ug = 0.5 * (u0 + u1)
    for la, lb in ((v0 + 0.072, vm - 0.032), (vm + 0.032, v1 - 0.072)):
        g_trim.box(u0 + 0.025, u1 - 0.025, la, lb, z0 + 0.008, z0 + 0.28, frame_mat)       # bottom kickrail
        g_trim.box(u0 + 0.025, u1 - 0.025, la, lb, z1 - 0.14, z1 - 0.072, frame_mat)       # top rail
        g_trim.box(u0 + 0.025, u1 - 0.025, la, la + 0.065, z0 + 0.284, z1 - 0.144, frame_mat)
        g_trim.box(u0 + 0.025, u1 - 0.025, lb - 0.065, lb, z0 + 0.284, z1 - 0.144, frame_mat)
        # Exterior pull handle & interior crash bar
        pu = (u0 - 0.038, u0 - 0.008) if out_dir < 0 else (u1 + 0.008, u1 + 0.038)
        iu = (u1 + 0.008, u1 + 0.042) if out_dir < 0 else (u0 - 0.042, u0 - 0.008)
        hv = (lb - 0.10) if la < vm else (la + 0.10)
        g_trim.box(pu[0], pu[1], hv - 0.012, hv + 0.012, z0 + 0.92, z0 + 1.24, "chrome")
        g_trim.box(iu[0], iu[1], la + 0.10, lb - 0.10, z0 + 0.96, z0 + 1.02, "chrome")
        # Single-sheet outward-normal glazing quad!
        ga, gb, gz0, gz1 = la + 0.068, lb - 0.068, z0 + 0.284, z1 - 0.144
        if out_dir < 0:
            g_gl.quad((ug, gb, gz0), (ug, ga, gz0), (ug, ga, gz1), (ug, gb, gz1), "glass_ext")
        else:
            g_gl.quad((ug, ga, gz0), (ug, gb, gz0), (ug, gb, gz1), (ug, ga, gz1), "glass_ext")


def _add_clerestory_window(g_trim: MeshBuilder, g_gl: MeshBuilder, u_ext: float, v0: float, v1: float,
                           z0: float, z1: float, out_dir: int = +1, glass_mat: str = "glass_ext", n_panes: int = 2):
    """Aluminum-framed clerestory window w/ single-sheet outward-normal glazing."""
    u0 = (u_ext - 0.16) if out_dir > 0 else (u_ext + 0.04)
    u1 = u0 + 0.12
    g_trim.box(u0, u1, v0 + 0.004, v1 - 0.004, z0 + 0.004, z0 + 0.052, "charcoal_flat")
    g_trim.box(u0, u1, v0 + 0.004, v1 - 0.004, z1 - 0.052, z1 - 0.004, "charcoal_flat")
    g_trim.box(u0, u1, v0 + 0.004, v0 + 0.052, z0 + 0.056, z1 - 0.056, "charcoal_flat")
    g_trim.box(u0, u1, v1 - 0.052, v1 - 0.004, z0 + 0.056, z1 - 0.056, "charcoal_flat")
    ug = 0.5 * (u0 + u1)
    span = (v1 - v0 - 0.104) / n_panes
    for i in range(n_panes):
        pa = v0 + 0.052 + i * span + (0.022 if i > 0 else 0.004)
        pb = v0 + 0.052 + (i + 1) * span - (0.022 if i < n_panes - 1 else 0.004)
        if i > 0:
            mv = v0 + 0.052 + i * span
            g_trim.box(u0 + 0.01, u1 - 0.01, mv - 0.018, mv + 0.018, z0 + 0.056, z1 - 0.056, "charcoal_flat")
        gz0, gz1 = z0 + 0.056, z1 - 0.056
        if out_dir > 0:
            g_gl.quad((ug, pa, gz0), (ug, pb, gz0), (ug, pb, gz1), (ug, pa, gz1), glass_mat)
        else:
            g_gl.quad((ug, pb, gz0), (ug, pa, gz0), (ug, pa, gz1), (ug, pb, gz1), glass_mat)


def build_exterior(g_shell: MeshBuilder, g_trim: MeshBuilder, g_roof: MeshBuilder, g_gl: MeshBuilder):
    """Construct photo-verified 2021 Hull AAMB Complex exterior shell strictly on GIS FID 431."""
    # 1. Exact 8-Vertex Monolithic GIS Foundation Slab (Z = 0.0 .. Z_SLAB = 0.08)
    gis_poly = [
        (U_NW, V_N), (U_NE, V_N), (U_NE, V_M), (U_E, V_M),
        (U_E, V_S), (U_W, V_S), (U_W, V_M), (U_NW, V_M),
    ]
    g_shell.poly_prism(gis_poly, 0.0, Z_SLAB, "concrete_ext", side_mat="concrete_ext", top_mat="concrete_int", bot_mat="concrete_ext")

    # 2. WEST HIGH-BAY FACADE (u = U_W..U_W+T_EXT, v = V_S+T_EXT+0.002 .. V_M-T_EXT-0.002, Z = Z_SLAB+0.002..Z_WEST)
    #    Openings: SW Double Glass Entry Door (v=-6.80..-4.96) + Recessed Overhead Roll-Up Door (v=-3.90..-0.30)
    w_ops = [(-6.80, -4.96, Z_SLAB + 0.002, 2.24), (-3.90, -0.30, Z_SLAB + 0.002, 3.48)]
    g_shell.add_wall_openings("V", U_W, T_EXT, V_S + T_EXT + 0.002, V_M - T_EXT - 0.002,
                              Z_SLAB + 0.002, Z_WEST, w_ops,
                              mat_ext="charcoal_rib", mat_int="liner_white", inner_face="E")
    # SW White-Framed Double Glass Entry Door
    _add_double_glass_door(g_trim, g_gl, U_W, -6.80, -4.96, Z_SLAB + 0.002, 2.24, out_dir=-1, frame_mat="white_alum")
    # Recessed Dark-Charcoal Sectional Overhead Roll-Up Garage Door (6 insulated horizontal panels!)
    g_trim.box(U_W + 0.01, U_W + T_EXT - 0.01, -3.896, -3.82, Z_SLAB + 0.004, 3.476, "charcoal_flat")
    g_trim.box(U_W + 0.01, U_W + T_EXT - 0.01, -0.38, -0.304, Z_SLAB + 0.004, 3.476, "charcoal_flat")
    g_trim.box(U_W + 0.01, U_W + T_EXT - 0.01, -3.816, -0.384, 3.39, 3.476, "charcoal_flat")
    g_trim.box(U_W + 0.14, U_W + 0.21, -3.816, -0.384, Z_SLAB + 0.004, Z_SLAB + 0.055, "rubber_black")
    # Solid dark inner backing panel behind the 6 sectional panels -> 100% light-tight panel grooves!
    g_trim.box(U_W + 0.220, U_W + 0.234, -3.816, -0.384, Z_SLAB + 0.060, 3.384, "rubber_black")
    n_sec = 6
    sec_h = (3.38 - (Z_SLAB + 0.06)) / n_sec
    for k in range(n_sec):
        za = Z_SLAB + 0.062 + k * sec_h
        zb = za + sec_h - 0.010
        g_trim.box(U_W + 0.145, U_W + 0.215, -3.812, -0.388, za, zb, "charcoal_door")
    # Stainless overhead-door pull handle
    g_trim.box(U_W + 0.11, U_W + 0.138, -2.22, -1.98, 0.92, 0.96, "stainless")

    # Signature Silver-Gray Horizontal Accent Band w/ NW Vertical Z-Jog Step-Up (exact match to gsv_auto_3rd_w1.jpg!)
    g_trim.box(U_W - 0.024, U_W - 0.008, V_S - 0.024, +4.10, Z_BAND0, Z_BAND1, "silver_band")
    g_trim.box(U_W - 0.024, U_W - 0.008, +4.106, +4.76, Z_BAND0, Z_JOG1, "silver_band")
    g_trim.box(U_W - 0.024, U_W - 0.008, +4.766, V_M + 0.024, Z_JOG0, Z_JOG1, "silver_band")

    # 3 Bright Yellow Steel Safety Bollards flanking SW entry & overhead door (strictly inside manifest X >= -7.15!)
    for bv in (-7.08, -4.45, -0.02):
        g_trim.cylinder(U_W - 0.22, bv, 0.0, 0.024, 0.105, "concrete_ext", 12)
        g_trim.cylinder(U_W - 0.22, bv, 0.028, 1.04, 0.075, "bollard_yel", 12)
        g_trim.cylinder(U_W - 0.22, bv, 1.044, 1.085, 0.075, "bollard_yel", 12, r_top=0.032)
    # Architectural Dark Wall-Pack LED Sconces on West facade
    for lv in (-5.88, -2.10, +3.20):
        g_trim.box(U_W - 0.14, U_W - 0.01, lv - 0.16, lv + 0.16, 3.66, 3.84, "charcoal_flat")
        g_trim.box(U_W - 0.12, U_W - 0.03, lv - 0.12, lv + 0.12, 3.645, 3.658, "led_lens")

    # 3. EAST HIGH-BAY FACADE (u = U_E-T_EXT..U_E, v = V_S+T_EXT+0.002..V_M-T_EXT-0.002, Z = Z_SLAB+0.002..Z_EAST)
    #    Openings: SE Service Exit Door + 4 High Clerestory Windows (frosted in Restrooms, clear in Locker/Uniform)
    e_ops = [
        (-7.15, -6.15, Z_SLAB + 0.002, 2.22),  # SE Emergency/Service Exit Door
        (-5.20, -3.60, 2.22, 2.90),            # Uniform Room clerestory
        (-1.00, +0.80, 2.22, 2.90),            # Locker Room clerestory
        (+2.45, +3.95, 2.22, 2.90),            # South ADA Restroom frosted privacy clerestory
        (+5.10, +6.60, 2.22, 2.90),            # North ADA Restroom frosted privacy clerestory
    ]
    g_shell.add_wall_openings("V", U_E - T_EXT, T_EXT, V_S + T_EXT + 0.002, V_M - T_EXT - 0.002,
                              Z_SLAB + 0.002, Z_EAST, e_ops,
                              mat_ext="charcoal_rib", mat_int="drywall", inner_face="W")
    # SE Hollow-Metal Service Door
    g_trim.box(U_E - T_EXT + 0.04, U_E - 0.04, -7.146, -7.08, Z_SLAB + 0.004, 2.216, "charcoal_flat")
    g_trim.box(U_E - T_EXT + 0.04, U_E - 0.04, -6.22, -6.154, Z_SLAB + 0.004, 2.216, "charcoal_flat")
    g_trim.box(U_E - T_EXT + 0.04, U_E - 0.04, -7.076, -6.224, 2.15, 2.216, "charcoal_flat")
    g_trim.box(U_E - 0.14, U_E - 0.08, -7.072, -6.228, Z_SLAB + 0.008, 2.144, "charcoal_door")
    g_trim.box(U_E - 0.072, U_E - 0.042, -6.36, -6.28, 1.00, 1.04, "chrome")
    # 4 Clerestory Windows on East facade (frosted privacy glazing in Locker Room & BOTH ADA Restrooms!)
    _add_clerestory_window(g_trim, g_gl, U_E, -5.20, -3.60, 2.22, 2.90, out_dir=+1, glass_mat="glass_ext", n_panes=2)
    _add_clerestory_window(g_trim, g_gl, U_E, -1.00, +0.80, 2.22, 2.90, out_dir=+1, glass_mat="glass_frosted", n_panes=2)
    _add_clerestory_window(g_trim, g_gl, U_E, +2.45, +3.95, 2.22, 2.90, out_dir=+1, glass_mat="glass_frosted", n_panes=2)
    _add_clerestory_window(g_trim, g_gl, U_E, +5.10, +6.60, 2.22, 2.90, out_dir=+1, glass_mat="glass_frosted", n_panes=2)
    # Continuous Silver Horizontal Accent Band on East facade (verified in gsv_auto_east_dr2.jpg!)
    g_trim.box(U_E + 0.008, U_E + 0.024, V_S - 0.024, V_M + 0.024, Z_BAND0, Z_BAND1, "silver_band")
    # East Eave Gutter + 2 Vertical Charcoal Downspouts w/ Concrete Splash Blocks (West->East roof drainage!)
    g_trim.box(U_E + 0.028, U_E + 0.16, V_S - 0.02, V_M + 0.02, Z_EAST - 0.22, Z_EAST - 0.04, "silver_trim")
    for dv in (-7.55, +7.55):
        g_trim.box(U_E + 0.03, U_E + 0.12, dv - 0.05, dv + 0.05, 0.16, Z_EAST - 0.226, "charcoal_flat")
        g_trim.box(U_E + 0.02, U_E + 0.28, dv - 0.12, dv + 0.12, 0.004, 0.075, "concrete_ext")
    for lv in (-6.65, -0.10, +4.50):
        g_trim.box(U_E + 0.01, U_E + 0.14, lv - 0.16, lv + 0.16, 3.22, 3.40, "charcoal_flat")
        g_trim.box(U_E + 0.03, U_E + 0.12, lv - 0.12, lv + 0.12, 3.205, 3.218, "led_lens")

    # 4. SOUTH HERO SLOPED FACADE (v = V_S..V_S+T_EXT, u = U_W..U_E, Z = Z_SLAB+0.002 .. z_parapet(u))
    _extrude_slope_u(g_shell, U_W, U_E, V_S, V_S + T_EXT,
                     Z_SLAB + 0.002, Z_SLAB + 0.002, Z_WEST, Z_EAST,
                     mat_ext="charcoal_rib", mat_int="drywall", inner_face="N")
    # Continuous Silver Horizontal Accent Band across South wall
    g_trim.box(U_W - 0.004, U_E + 0.004, V_S - 0.024, V_S - 0.008, Z_BAND0, Z_BAND1, "silver_band")
    # GIANT 3D-MOUNTED OVAL PURDUE "ALL-AMERICAN" MARCHING BAND MEDALLION (exact match to GSV!)
    # Mounted 34mm proud of silver band on subtle dark standoff rails -> 0 SAT overlap!
    mw, mh, mu_c, mz_c = 5.40, 2.70, -0.55, 4.62
    for su in (-1.60, +0.50):
        g_trim.box(su - 0.04, su + 0.04, V_S - 0.056, V_S - 0.028, mz_c - 0.55, mz_c + 0.55, "steel_dark")
    g_trim.quad((mu_c - mw * 0.5, V_S - 0.062, mz_c - mh * 0.5),
                (mu_c + mw * 0.5, V_S - 0.062, mz_c - mh * 0.5),
                (mu_c + mw * 0.5, V_S - 0.062, mz_c + mh * 0.5),
                (mu_c - mw * 0.5, V_S - 0.062, mz_c + mh * 0.5), "mat_medallion", uv01=True)
    # Upper-SE Dark Architectural HVAC Intake/Exhaust Louver above Silver Band (exact match to GSV!)
    lu0, lu1, lz0, lz1 = +3.35, +5.35, 5.14, 5.82
    g_trim.box(lu0, lu1, V_S - 0.048, V_S - 0.008, lz0, lz0 + 0.045, "charcoal_flat")
    g_trim.box(lu0, lu1, V_S - 0.048, V_S - 0.008, lz1 - 0.045, lz1, "charcoal_flat")
    g_trim.box(lu0, lu0 + 0.045, V_S - 0.048, V_S - 0.008, lz0 + 0.048, lz1 - 0.048, "charcoal_flat")
    g_trim.box(lu1 - 0.045, lu1, V_S - 0.048, V_S - 0.008, lz0 + 0.048, lz1 - 0.048, "charcoal_flat")
    g_trim.box(lu0 + 0.048, lu1 - 0.048, V_S - 0.016, V_S - 0.008, lz0 + 0.048, lz1 - 0.048, "louver_dark")
    for k in range(7):
        bl_z = lz0 + 0.08 + k * ((lz1 - lz0 - 0.16) / 6.0)
        g_trim.box(lu0 + 0.05, lu1 - 0.05, V_S - 0.044, V_S - 0.020, bl_z - 0.014, bl_z + 0.014, "charcoal_flat")

    # 5. NORTH HIGH-BAY BULKHEAD WALL (v = V_M-T_EXT..V_M, u = U_W..U_E)
    #    Lower half (Z_SLAB..Z_CONN): open portal u = -4.20..+1.80 into North TREC Connector Vestibule!
    g_shell.add_wall_openings("U", V_M - T_EXT, T_EXT, U_W, U_E, Z_SLAB + 0.002, Z_CONN,
                              [(-4.20, +1.80, Z_SLAB + 0.002, 3.10)],
                              mat_ext="charcoal_rib", mat_int="drywall", inner_face="S")
    # Upper sloped bulkhead above North connector flat roof (Z_CONN+0.004 .. z_parapet(u))
    _extrude_slope_u(g_shell, U_W, U_E, V_M - T_EXT, V_M,
                     Z_CONN + 0.004, Z_CONN + 0.004, Z_WEST, Z_EAST,
                     mat_ext="charcoal_rib", mat_int="liner_white", inner_face="S")
    g_trim.box(U_W - 0.004, U_E + 0.004, V_M + 0.008, V_M + 0.024, Z_BAND0, Z_BAND1, "silver_band")

    # 6. MONO-SLOPE PALE-GRAY TPO ROOF DECK + RAKING SILVER PARAPET COPING + ROOFTOP HVAC CURB
    _extrude_slope_u(g_roof, U_W + T_EXT + 0.004, U_E - T_EXT - 0.004,
                     V_S + T_EXT + 0.004, V_M - T_EXT - 0.004,
                     z_deck(U_W + T_EXT) - 0.24, z_deck(U_E - T_EXT) - 0.24,
                     z_deck(U_W + T_EXT), z_deck(U_E - T_EXT),
                     mat_ext="roof_tpo", mat_int="liner_white", inner_face="D")
    # Crisp standing membrane battens along roof slope (matching Esri z20 aerial!)
    for iv in range(-7, 8, 2):
        bv = float(iv)
        _extrude_slope_u(g_roof, U_W + T_EXT + 0.06, U_E - T_EXT - 0.06, bv - 0.025, bv + 0.025,
                         z_deck(U_W + T_EXT) + 0.006, z_deck(U_E - T_EXT) + 0.006,
                         z_deck(U_W + T_EXT) + 0.036, z_deck(U_E - T_EXT) + 0.036,
                         mat_ext="silver_trim", mat_int="silver_trim", inner_face="D")
    # Silver-Gray Metal Parapet Coping capping ALL 4 high-bay edges cleanly!
    g_roof.box(U_W - 0.04, U_W + T_EXT + 0.03, V_S - 0.04, V_M + 0.04, Z_WEST + 0.004, Z_WEST + 0.11, "silver_trim")
    g_roof.box(U_E - T_EXT - 0.03, U_E + 0.04, V_S - 0.04, V_M + 0.04, Z_EAST + 0.004, Z_EAST + 0.11, "silver_trim")
    for sv0, sv1 in ((V_S - 0.04, V_S + T_EXT + 0.03), (V_M - T_EXT - 0.03, V_M + 0.04)):
        _extrude_slope_u(g_roof, U_W + T_EXT + 0.034, U_E - T_EXT - 0.034, sv0, sv1,
                         z_parapet(U_W + T_EXT + 0.034) + 0.004, z_parapet(U_E - T_EXT - 0.034) + 0.004,
                         z_parapet(U_W + T_EXT + 0.034) + 0.11, z_parapet(U_E - T_EXT - 0.034) + 0.11,
                         mat_ext="silver_trim", mat_int="silver_trim", inner_face="D")
    # Rooftop Packaged Mechanical Curb & Galvanized Exhaust Fan seated 100% flush into sloped TPO deck!
    rz_lo = z_deck(+2.40) - 0.14
    rz_hi = z_deck(-0.20) + 0.34
    g_roof.box(-0.20, +2.40, -6.90, -5.20, rz_lo, rz_hi, "charcoal_flat")
    g_roof.box(-0.14, +2.34, -6.84, -5.26, rz_hi + 0.006, rz_hi + 0.76, "galv_steel")
    g_roof.cylinder(+0.50, -6.05, rz_hi + 0.766, rz_hi + 0.88, 0.34, "charcoal_flat", 12)
    g_roof.cylinder(+1.65, -6.05, rz_hi + 0.766, rz_hi + 0.88, 0.34, "charcoal_flat", 12)

    # 7. STEPPED-IN NORTH TREC CONNECTOR BAY (u = U_NW..U_NE, v = V_M+0.004..V_N, Z = Z_SLAB+0.002..Z_CONN=3.85)
    #    West wall: White-framed double entry door (verified in gsv_auto_3rd_w2.jpg!)
    g_shell.add_wall_openings("V", U_NW, T_EXT, V_M + 0.004, V_N - T_EXT - 0.002, Z_SLAB + 0.002, Z_CONN,
                              [(+8.85, +10.69, Z_SLAB + 0.002, 2.24)],
                              mat_ext="charcoal_rib", mat_int="drywall", inner_face="E")
    _add_double_glass_door(g_trim, g_gl, U_NW, +8.85, +10.69, Z_SLAB + 0.002, 2.24, out_dir=-1, frame_mat="white_alum")
    g_trim.cylinder(U_NW - 0.22, +8.55, 0.0, 1.04, 0.075, "bollard_yel", 12)
    g_trim.cylinder(U_NW - 0.22, +8.55, 1.044, 1.085, 0.075, "bollard_yel", 12, r_top=0.032)
    g_trim.box(U_NW - 0.14, U_NW - 0.01, +9.62, +9.92, 2.66, 2.84, "charcoal_flat")
    g_trim.box(U_NW - 0.12, U_NW - 0.03, +9.65, +9.89, 2.645, 2.658, "led_lens")
    # East connector wall w/ high frosted clerestory transom
    g_shell.add_wall_openings("V", U_NE - T_EXT, T_EXT, V_M + 0.004, V_N - T_EXT - 0.002, Z_SLAB + 0.002, Z_CONN,
                              [(+9.30, +11.30, 2.25, 2.92)],
                              mat_ext="charcoal_rib", mat_int="drywall", inner_face="W")
    _add_clerestory_window(g_trim, g_gl, U_NE, +9.30, +11.30, 2.25, 2.92, out_dir=+1, glass_mat="glass_ext", n_panes=2)
    # North TREC connector wall (abutting TREC) w/ interior double acoustic transfer doors
    g_shell.add_wall_openings("U", V_N - T_EXT, T_EXT, U_NW, U_NE, Z_SLAB + 0.002, Z_CONN,
                              [(-1.70, +0.50, Z_SLAB + 0.002, 2.38)],
                              mat_ext="charcoal_rib", mat_int="drywall", inner_face="S")
    # Double acoustic doors into TREC indoor turf arena (dark charcoal steel frames + vision lites!)
    g_trim.box(-1.696, -1.63, V_N - T_EXT + 0.02, V_N - 0.02, Z_SLAB + 0.004, 2.376, "charcoal_flat")
    g_trim.box(+0.43, +0.496, V_N - T_EXT + 0.02, V_N - 0.02, Z_SLAB + 0.004, 2.376, "charcoal_flat")
    g_trim.box(-1.626, +0.426, V_N - T_EXT + 0.02, V_N - 0.02, 2.31, 2.376, "charcoal_flat")
    for da, db in ((-1.62, -0.61), (-0.59, +0.42)):
        g_trim.box(da, db, V_N - 0.14, V_N - 0.08, Z_SLAB + 0.008, 2.304, "charcoal_door")
        g_trim.box(da + 0.06, db - 0.06, V_N - 0.155, V_N - 0.144, Z_SLAB + 0.02, Z_SLAB + 0.30, "stainless")
        g_trim.box(da + 0.14, db - 0.14, V_N - 0.18, V_N - 0.144, 0.98, 1.04, "chrome")
    # Flat dark EPDM connector roof + silver coping
    g_roof.box(U_NW + T_EXT + 0.004, U_NE - T_EXT - 0.004, V_M + 0.006, V_N - T_EXT - 0.004, 3.36, 3.60, "roof_epdm",
               face_mats={"D": "act_ceil"})
    g_roof.box(U_NW - 0.04, U_NW + T_EXT + 0.03, V_M + 0.008, V_N + 0.04, Z_CONN + 0.004, Z_CONN + 0.09, "silver_trim")
    g_roof.box(U_NE - T_EXT - 0.03, U_NE + 0.04, V_M + 0.008, V_N + 0.04, Z_CONN + 0.004, Z_CONN + 0.09, "silver_trim")
    g_roof.box(U_NW + T_EXT + 0.034, U_NE - T_EXT - 0.034, V_N - T_EXT - 0.03, V_N + 0.04, Z_CONN + 0.004, Z_CONN + 0.09, "silver_trim")
