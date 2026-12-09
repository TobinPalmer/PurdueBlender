"""Interior structural steel monopitch framing, partitions, ceilings, doors & invisible Cycles lights for Hull."""
from __future__ import annotations
from hull_common import (
    MeshBuilder, add_area_light,
    U_W, U_E, U_NW, U_NE, V_S, V_M, V_N,
    Z_SLAB, Z_INT_CLG, Z_CONN_CLG, T_EXT, T_INT,
    z_deck, z_soffit,
)


def _add_int_door(g_s: MeshBuilder, g_gl: MeshBuilder, axis: str, fixed: float, sc: float, z0: float,
                  w: float = 0.92, h: float = 2.12, t_wall: float = T_INT, door_mat: str = "oak",
                  open_deg: float = 0.0, vision: bool = True):
    """Crisp interior steel-framed door w/ kickplate, stainless lever & optional vision lite (0 SAT)."""
    hw = w * 0.5
    if axis == "V":
        # Wall runs along V at u = fixed..fixed+t_wall
        g_s.box(fixed - 0.012, fixed + t_wall + 0.012, sc - hw + 0.004, sc - hw + 0.052, z0 + 0.002, z0 + h - 0.004, "steel_dark")
        g_s.box(fixed - 0.012, fixed + t_wall + 0.012, sc + hw - 0.052, sc + hw - 0.004, z0 + 0.002, z0 + h - 0.004, "steel_dark")
        g_s.box(fixed - 0.012, fixed + t_wall + 0.012, sc - hw + 0.056, sc + hw - 0.056, z0 + h - 0.052, z0 + h - 0.004, "steel_dark")
        uc = fixed + 0.5 * t_wall
        if abs(open_deg) < 1.0:
            # Closed leaf centered inside jamb
            la, lb = sc - hw + 0.058, sc + hw - 0.058
            if vision:
                g_s.box(uc - 0.022, uc + 0.022, la, lb, z0 + 0.010, z0 + 1.18, door_mat)
                g_s.box(uc - 0.022, uc + 0.022, la, lb, z0 + 1.92, z0 + h - 0.056, door_mat)
                g_s.box(uc - 0.022, uc + 0.022, la, la + 0.16, z0 + 1.184, z0 + 1.916, door_mat)
                g_s.box(uc - 0.022, uc + 0.022, lb - 0.44, lb, z0 + 1.184, z0 + 1.916, door_mat)
                g_gl.quad((uc, la + 0.164, z0 + 1.188), (uc, lb - 0.444, z0 + 1.188),
                          (uc, lb - 0.444, z0 + 1.912), (uc, la + 0.164, z0 + 1.912), "glass_int")
            else:
                g_s.box(uc - 0.022, uc + 0.022, la, lb, z0 + 0.010, z0 + h - 0.056, door_mat)
            # Kickplates & levers on both faces
            for sgn in (-1, +1):
                g_s.box(uc + sgn * 0.024, uc + sgn * 0.030, la + 0.02, lb - 0.02, z0 + 0.016, z0 + 0.24, "stainless")
                g_s.box(uc + sgn * 0.024, uc + sgn * 0.058, lb - 0.14, lb - 0.04, z0 + 0.96, z0 + 0.99, "chrome")
        else:
            # Propped-open 90-deg leaf swinging strictly into +U (room side) cleanly clear of jamb!
            lw = w - 0.12
            g_s.box(fixed + t_wall + 0.022, fixed + t_wall + 0.022 + lw,
                    sc - hw + 0.054, sc - hw + 0.098, z0 + 0.010, z0 + h - 0.056, door_mat)
            g_s.box(fixed + t_wall + 0.04, fixed + t_wall + lw, sc - hw + 0.102, sc - hw + 0.108, z0 + 0.016, z0 + 0.24, "stainless")
            g_s.box(fixed + t_wall + lw - 0.12, fixed + t_wall + lw - 0.03, sc - hw + 0.102, sc - hw + 0.136, z0 + 0.96, z0 + 0.99, "chrome")
    else:
        # Wall runs along U at v = fixed..fixed+t_wall
        g_s.box(sc - hw + 0.004, sc - hw + 0.052, fixed - 0.012, fixed + t_wall + 0.012, z0 + 0.002, z0 + h - 0.004, "steel_dark")
        g_s.box(sc + hw - 0.052, sc + hw - 0.004, fixed - 0.012, fixed + t_wall + 0.012, z0 + 0.002, z0 + h - 0.004, "steel_dark")
        g_s.box(sc - hw + 0.056, sc + hw - 0.056, fixed - 0.012, fixed + t_wall + 0.012, z0 + h - 0.052, z0 + h - 0.004, "steel_dark")
        vc = fixed + 0.5 * t_wall
        la, lb = sc - hw + 0.058, sc + hw - 0.058
        if abs(open_deg) < 1.0:
            if vision:
                g_s.box(la, lb, vc - 0.022, vc + 0.022, z0 + 0.010, z0 + 1.18, door_mat)
                g_s.box(la, lb, vc - 0.022, vc + 0.022, z0 + 1.92, z0 + h - 0.056, door_mat)
                g_s.box(la, la + 0.16, vc - 0.022, vc + 0.022, z0 + 1.184, z0 + 1.916, door_mat)
                g_s.box(lb - 0.44, lb, vc - 0.022, vc + 0.022, z0 + 1.184, z0 + 1.916, door_mat)
                g_gl.quad((la + 0.164, vc, z0 + 1.188), (lb - 0.444, vc, z0 + 1.188),
                          (lb - 0.444, vc, z0 + 1.912), (la + 0.164, vc, z0 + 1.912), "glass_int")
            else:
                g_s.box(la, lb, vc - 0.022, vc + 0.022, z0 + 0.010, z0 + h - 0.056, door_mat)
            for sgn in (-1, +1):
                g_s.box(la + 0.02, lb - 0.02, vc + sgn * 0.024, vc + sgn * 0.030, z0 + 0.016, z0 + 0.24, "stainless")
                g_s.box(lb - 0.14, lb - 0.04, vc + sgn * 0.024, vc + sgn * 0.058, z0 + 0.96, z0 + 0.99, "chrome")
        else:
            lw = w - 0.12
            g_s.box(sc - hw + 0.054, sc - hw + 0.098, fixed - 0.022 - lw, fixed - 0.022, z0 + 0.010, z0 + h - 0.056, door_mat)


def _add_baseboard(g: MeshBuilder, axis: str, wall_face: float, out_dir: int, s0: float, s1: float,
                   z0: float = Z_SLAB, h: float = 0.11, mat: str = "steel_dark"):
    t = 0.014
    c0, c1 = (wall_face + 0.004, wall_face + 0.004 + t) if out_dir > 0 else (wall_face - 0.004 - t, wall_face - 0.004)
    if axis == "V":
        g.box(c0, c1, s0 + 0.004, s1 - 0.004, z0 + 0.004, z0 + h, mat)
    else:
        g.box(s0 + 0.004, s1 - 0.004, c0, c1, z0 + 0.004, z0 + h, mat)


def build_interior_shell(g_s: MeshBuilder, g_gl: MeshBuilder, col, root):
    """Build exposed monopitch steel rafters, partitions, drop ceilings, doors & invisible AREA lights."""
    u_in_w = U_W + T_EXT + 0.004      # -6.318
    u_in_e = U_E - T_EXT - 0.004      # +6.318
    v_in_s = V_S + T_EXT + 0.004      # -7.788
    v_in_m = V_M - T_EXT - 0.004      # +7.788
    u_nw_in = U_NW + T_EXT + 0.004    # -5.389
    u_ne_in = U_NE - T_EXT - 0.004    # +5.389
    v_in_n = V_N - T_EXT - 0.004      # +12.334

    # 1. EXPOSED MONOPITCH STRUCTURAL STEEL PORTAL RAFTERS, COLUMNS & Z-PURLINS IN HIGH-BAY HALL!
    #    5 structural bay frames strictly clear of SW entry (-6.80..-4.96) & overhead garage door (-3.90..-0.30)!
    bay_vs = (-7.45, -4.25, +0.05, +3.10, +6.15)
    for bv in bay_vs:
        # West & East perimeter steel I-columns (strictly inside exterior walls)
        g_s.box(u_in_w + 0.008, u_in_w + 0.22, bv - 0.09, bv + 0.09, Z_SLAB + 0.004, z_soffit(u_in_w) - 0.06, "steel_beam")
        g_s.box(u_in_e - 0.22, u_in_e - 0.008, bv - 0.09, bv + 0.09, Z_INT_CLG + 0.16, z_soffit(u_in_e) - 0.06, "steel_beam")
        # Sloping dark-steel main I-beam rafter (top flange + web + bottom flange)
        u0r, u1r = u_in_w + 0.224, u_in_e - 0.224
        z0t, z1t = z_soffit(u0r) - 0.04, z_soffit(u1r) - 0.04
        d_beam = 0.36
        for (bv0, bv1, dz0, dz1) in (
            (bv - 0.085, bv + 0.085, -0.025, 0.0),          # top flange
            (bv - 0.018, bv + 0.018, -d_beam + 0.028, -0.028),  # web
            (bv - 0.085, bv + 0.085, -d_beam, -d_beam + 0.025), # bottom flange
        ):
            p = [(u0r, bv0, z0t + dz0), (u1r, bv0, z1t + dz0), (u1r, bv1, z1t + dz0), (u0r, bv1, z0t + dz0),
                 (u0r, bv0, z0t + dz1), (u1r, bv0, z1t + dz1), (u1r, bv1, z1t + dz1), (u0r, bv1, z0t + dz1)]
            for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                g_s.poly([p[k] for k in idx], "steel_beam")
    # Longitudinal N-S Z-purlins between rafters (bright galvanized steel!)
    for pu in (-5.0, -3.2, -1.4, +0.4, +2.2, +4.0):
        zp = z_soffit(pu) - 0.02
        for bi in range(len(bay_vs) - 1):
            g_s.box(pu - 0.035, pu + 0.035, bay_vs[bi] + 0.095, bay_vs[bi + 1] - 0.095, zp - 0.12, zp, "galv_steel")
    # Exposed Overhead Roll-Up Door Interior Vertical Steel Tracks, Horizontal Ceiling Tracks & Torsion Shaft!
    for tv in (-3.92, -0.28):
        g_s.box(u_in_w + 0.02, u_in_w + 0.08, tv - 0.03, tv + 0.03, Z_SLAB + 0.02, 3.62, "galv_steel")
        g_s.box(u_in_w + 0.09, u_in_w + 3.45, tv - 0.03, tv + 0.03, 3.64, 3.70, "galv_steel")
        g_s.box(u_in_w + 3.38, u_in_w + 3.43, tv - 0.02, tv + 0.02, 3.706, z_soffit(u_in_w + 3.40) - 0.04, "steel_dark")
    g_s.cyl_axis((u_in_w + 0.14, -3.96, 3.60), (u_in_w + 0.14, -0.24, 3.60), 0.032, "steel_dark", 8)
    g_s.box(u_in_w + 0.04, u_in_w + 0.28, -4.22, -3.98, 3.42, 3.74, "steel_dark")  # jackshaft motor operator

    # 2. EAST SUPPORT SUITE ENCLOSURE (u = +1.90..+6.32, v = -7.79..+7.79, ceiling at Z_INT_CLG = 3.10)
    #    Spine wall u = +1.90..+2.04 w/ 4 doorways: Uniform (-3.50), Locker (-0.49), Women ADA (+3.26), Men ADA (+6.06)
    sp_ops = [
        (-4.20, -2.80, Z_SLAB + 0.002, 2.22),  # Wide double portal into Uniform Room
        (-0.95, -0.03, Z_SLAB + 0.002, 2.22),  # Locker Room door
        (+2.80, +3.72, Z_SLAB + 0.002, 2.22),  # South ADA Restroom door
        (+5.60, +6.52, Z_SLAB + 0.002, 2.22),  # North ADA Restroom door
    ]
    g_s.add_wall_openings("V", +1.90, T_INT, v_in_s, v_in_m, Z_SLAB + 0.002, Z_INT_CLG - 0.006, sp_ops, "drywall")
    # Crisp Old Gold horizontal stripe accent along High-Bay side of spine wall (strictly clear of Office wall!)
    for va, vb in ((-4.53, -4.22), (-2.78, -0.97), (-0.01, +2.78), (+3.74, +5.58), (+6.54, v_in_m)):
        g_s.box(+1.882, +1.894, va + 0.01, vb - 0.01, 2.48, 2.66, "purdue_gold")
        g_s.box(+1.882, +1.894, va + 0.01, vb - 0.01, 2.666, 2.74, "purdue_black")
    # Cross partitions dividing Uniform / Locker / Women ADA / Men ADA
    for pv in (-2.40, +1.70, +4.60):
        g_s.box(+2.044, u_in_e, pv, pv + T_INT, Z_SLAB + 0.002, Z_INT_CLG - 0.006, "drywall")
    # Drop acoustic ceiling & top structural deck over entire East Support Suite (visible cleanly from High-Bay!)
    g_s.box(+1.90, u_in_e, v_in_s, v_in_m, Z_INT_CLG, Z_INT_CLG + 0.14, "drywall",
            face_mats={"D": "act_ceil", "U": "concrete_int"})
    # Interior doors along East spine
    _add_int_door(g_s, g_gl, "V", +1.90, -3.50, Z_SLAB, w=1.40, h=2.18, open_deg=90.0, door_mat="oak", vision=False)
    _add_int_door(g_s, g_gl, "V", +1.90, -0.49, Z_SLAB, w=0.92, h=2.18, open_deg=90.0, door_mat="oak", vision=False)
    _add_int_door(g_s, g_gl, "V", +1.90, +3.26, Z_SLAB, w=0.92, h=2.18, open_deg=0.0, door_mat="oak", vision=False)
    _add_int_door(g_s, g_gl, "V", +1.90, +6.06, Z_SLAB, w=0.92, h=2.18, open_deg=0.0, door_mat="oak", vision=False)

    # 3. DIRECTOR'S FIELD OFFICE & AV HUB (u = -3.80..+1.894, v = -7.79..-4.55, ceiling Z_INT_CLG = 3.10)
    #    West wall u = -3.80..-3.66; North wall v = -4.69..-4.55 w/ wide observation glass window + glazed door!
    g_s.box(-3.80, -3.66, v_in_s, -4.696, Z_SLAB + 0.002, Z_INT_CLG - 0.006, "drywall")
    off_ops = [(-3.30, -0.60, 1.05, 2.38), (+0.15, +1.07, Z_SLAB + 0.002, 2.22)]
    g_s.add_wall_openings("U", -4.69, T_INT, -3.80, +1.892, Z_SLAB + 0.002, Z_INT_CLG - 0.006, off_ops, "drywall")
    # Aluminum-framed observation window between Director's Office & High-Bay Drum Hall!
    g_s.box(-3.294, -0.606, -4.68, -4.56, 1.054, 1.10, "steel_dark")
    g_s.box(-3.294, -0.606, -4.68, -4.56, 2.33, 2.376, "steel_dark")
    for mu in (-3.27, -1.95, -0.63):
        g_s.box(mu - 0.024, mu + 0.024, -4.68, -4.56, 1.104, 2.326, "steel_dark")
    for pa, pb in ((-3.24, -1.98), (-1.92, -0.66)):
        g_gl.quad((pa, -4.62, 1.104), (pb, -4.62, 1.104), (pb, -4.62, 2.326), (pa, -4.62, 2.326), "glass_int")
    _add_int_door(g_s, g_gl, "U", -4.69, +0.61, Z_SLAB, w=0.92, h=2.18, open_deg=0.0, door_mat="oak", vision=True)
    # Office drop ceiling & deck cap + charcoal carpet floor
    g_s.box(-3.80, +1.892, v_in_s, -4.55, Z_INT_CLG, Z_INT_CLG + 0.14, "drywall",
            face_mats={"D": "act_ceil", "U": "concrete_int"})
    g_s.box(-3.65, +1.89, v_in_s + 0.008, -4.70, Z_SLAB + 0.004, Z_SLAB + 0.014, "carpet_office")
    # Accent charcoal wall on South wall of Director's Office
    g_s.box(-3.65, +1.89, v_in_s + 0.004, v_in_s + 0.016, Z_SLAB + 0.13, Z_INT_CLG - 0.02, "accent_char")

    # 4. NORTH TREC CONNECTOR VESTIBULE & MEP CLOSET (u = -5.39..+5.39, v = +8.03..+12.34)
    #    MEP partition u = +2.10..+2.24 w/ double service door (v = +9.40..+10.80) + clean interior South drywall liner!
    g_s.add_wall_openings("V", +2.10, T_INT, V_M + 0.006, v_in_n, Z_SLAB + 0.002, 3.35,
                          [(+9.40, +10.80, Z_SLAB + 0.002, 2.22)], "drywall")
    g_s.box(+2.248, u_ne_in, V_M + 0.006, V_M + 0.022, Z_SLAB + 0.004, 3.35, "drywall")
    g_s.box(u_nw_in, -4.22, V_M + 0.006, V_M + 0.022, Z_SLAB + 0.018, 3.35, "drywall")
    g_s.box(+1.82, +2.092, V_M + 0.006, V_M + 0.022, Z_SLAB + 0.018, 3.35, "drywall")
    _add_int_door(g_s, g_gl, "V", +2.10, +10.10, Z_SLAB, w=1.40, h=2.18, open_deg=0.0, door_mat="charcoal_door", vision=False)
    # Terrazzo floor finish strictly inside North TREC Transfer Vestibule + portal threshold strip (0 SAT!)
    g_s.box(u_nw_in + 0.008, +2.092, V_M + 0.006, v_in_n - 0.008, Z_SLAB + 0.004, Z_SLAB + 0.014, "terrazzo")
    g_s.box(-4.19, +1.79, V_M - T_EXT + 0.004, V_M, Z_SLAB + 0.004, Z_SLAB + 0.014, "terrazzo")
    # Ceramic tile floors in Locker Room & Dual ADA Restrooms
    g_s.box(+2.048, u_in_e - 0.008, -2.252, +1.692, Z_SLAB + 0.004, Z_SLAB + 0.014, "bath_tile")
    g_s.box(+2.048, u_in_e - 0.008, +1.848, +4.592, Z_SLAB + 0.004, Z_SLAB + 0.014, "bath_tile")
    g_s.box(+2.048, u_in_e - 0.008, +4.748, v_in_m - 0.008, Z_SLAB + 0.004, Z_SLAB + 0.014, "bath_tile")
    # Continuous Ceramic Wall Tile Wainscot + Dark Slate Cap in BOTH ADA Restrooms (all 4 walls!)
    for (va, vb, d0, d1) in ((+1.84, +4.60, +2.80, +3.72), (+4.74, v_in_m, +5.60, +6.52)):
        for wy, od in ((va, +1), (vb, -1)):
            c0, c1 = (wy + 0.006, wy + 0.022) if od > 0 else (wy - 0.022, wy - 0.006)
            g_s.box(+2.06, u_in_e - 0.01, c0, c1, Z_SLAB + 0.018, 1.32, "bath_tile")
            g_s.box(+2.06, u_in_e - 0.01, c0, c1, 1.324, 1.37, "slate_cap")
        # East wall wainscot (below clerestory window at z=2.22 -> 0 blocked glazing!)
        g_s.box(u_in_e - 0.022, u_in_e - 0.006, va + 0.028, vb - 0.028, Z_SLAB + 0.018, 1.32, "bath_tile")
        g_s.box(u_in_e - 0.022, u_in_e - 0.006, va + 0.028, vb - 0.028, 1.324, 1.37, "slate_cap")
        # West wall wainscot cleanly split around entry door
        for sa, sb in ((va + 0.028, d0 - 0.02), (d1 + 0.02, vb - 0.028)):
            g_s.box(+2.048, +2.064, sa, sb, Z_SLAB + 0.018, 1.32, "bath_tile")
            g_s.box(+2.048, +2.064, sa, sb, 1.324, 1.37, "slate_cap")

    # Crisp baseboards in Office, Uniform Room, Vestibule & High-Bay (strictly above floor finishes -> 0 SAT!)
    _add_baseboard(g_s, "V", +1.90, -1, v_in_s, -4.70, z0=Z_SLAB + 0.016)
    _add_baseboard(g_s, "V", +1.90, -1, -4.54, -4.24, z0=Z_SLAB)
    _add_baseboard(g_s, "V", +1.90, -1, -2.76, -0.99, z0=Z_SLAB)
    _add_baseboard(g_s, "V", +1.90, -1, +0.01, +2.76, z0=Z_SLAB)
    _add_baseboard(g_s, "V", +1.90, -1, +3.76, +5.56, z0=Z_SLAB)
    _add_baseboard(g_s, "V", +1.90, -1, +6.56, v_in_m, z0=Z_SLAB)
    _add_baseboard(g_s, "U", v_in_s, +1, -3.65, +1.88, z0=Z_SLAB + 0.016)
    _add_baseboard(g_s, "V", -3.66, +1, v_in_s + 0.02, -4.70, z0=Z_SLAB + 0.016)
    # Crisp baseboards inside North TREC Connector Vestibule
    _add_baseboard(g_s, "U", v_in_n, -1, u_nw_in + 0.02, -1.72, z0=Z_SLAB + 0.016)
    _add_baseboard(g_s, "U", v_in_n, -1, +0.52, +2.08, z0=Z_SLAB + 0.016)
    _add_baseboard(g_s, "V", +2.10, -1, V_M + 0.02, +9.38, z0=Z_SLAB + 0.016)
    _add_baseboard(g_s, "V", +2.10, -1, +10.82, v_in_n - 0.02, z0=Z_SLAB + 0.016)

    # 5. PHYSICAL CEILING LIGHT FIXTURES + INVISIBLE NATIVE CYCLES AREA LIGHTS (0 bad visible lights!)
    # High-bay linear LED fixtures suspended cleanly below sloping steel rafters
    for hi, (lu, lv) in enumerate(((-4.0, -2.0), (-0.8, -2.0), (-4.0, +1.5), (-0.8, +1.5), (-4.0, +5.0), (-0.8, +5.0))):
        zl = z_soffit(lu) - 0.42
        g_s.box(lu - 0.16, lu + 0.16, lv - 0.65, lv + 0.65, zl, zl + 0.07, "white_alum")
        g_s.box(lu - 0.13, lu + 0.13, lv - 0.62, lv + 0.62, zl - 0.012, zl - 0.002, "led_lens")
        for hv in (lv - 0.48, lv + 0.48):
            g_s.cylinder(lu, hv, zl + 0.074, z_soffit(lu) - 0.02, 0.008, "steel_dark", 6)
        add_area_light(col, root, f"HULL_LT_HB_{hi}", lu, lv, zl - 0.05, 420.0, 0.45, 1.35)
    # Recessed LED troffers + invisible AREA lights in all drop-ceiling rooms
    room_lights = [
        ("HULL_LT_Off1", -2.10, -6.20, Z_INT_CLG, 240.0, 0.60, 1.20),
        ("HULL_LT_Off2", +0.50, -6.20, Z_INT_CLG, 240.0, 0.60, 1.20),
        ("HULL_LT_Uni1", +4.15, -6.00, Z_INT_CLG, 240.0, 0.60, 1.20),
        ("HULL_LT_Uni2", +4.15, -3.70, Z_INT_CLG, 240.0, 0.60, 1.20),
        ("HULL_LT_Lck1", +4.15, -0.30, Z_INT_CLG, 260.0, 0.60, 1.20),
        ("HULL_LT_ADA1", +4.15, +3.20, Z_INT_CLG, 220.0, 0.60, 1.20),
        ("HULL_LT_ADA2", +4.15, +6.25, Z_INT_CLG, 220.0, 0.60, 1.20),
        ("HULL_LT_Vst1", -2.80, +10.10, 3.35, 280.0, 0.60, 1.20),
        ("HULL_LT_Vst2", +0.10, +10.10, 3.35, 280.0, 0.60, 1.20),
        ("HULL_LT_MEP",  +3.80, +10.20, 3.35, 200.0, 0.60, 1.20),
    ]
    for nm, lu, lv, zc, pwr, sx, sy in room_lights:
        g_s.box(lu - sx * 0.5, lu + sx * 0.5, lv - sy * 0.5, lv + sy * 0.5, zc - 0.028, zc - 0.004, "white_alum")
        g_s.box(lu - sx * 0.44, lu + sx * 0.44, lv - sy * 0.44, lv + sy * 0.44, zc - 0.036, zc - 0.029, "led_lens")
        add_area_light(col, root, nm, lu, lv, zc - 0.08, pwr, sx, sy)
