import math, random
from kdr_common import MeshBuilder
from kdr_exterior_shell import (
    U_W_MAIN, U_W_END, U_E, V_S_MAIN, V_N_MAIN,
    U_NW0, U_NW1, V_NW1, U_SW0, U_SW1, V_SW0,
    T_WALL, Z_F1, Z_F2, _add_window_axis,
)

# LiDAR-verified roof datums:
Z_RIDGE = 9.85
U_CROWN0, U_CROWN1 = -1.75, 2.95  # Flat dark EPDM crown deck proven by LiDAR & 2023 orthophoto!
Z_NW_PEAK = 8.85
Z_SW_PEAK = 8.15

def _gable_prism(mb, v_out, v_in, u0, u1, z_base, z_peak, mk_out="stucco", mk_in="plaster", u_c0=None, u_c1=None):
    """Build a watertight gable/trapezoid wall thickness slab between v_out and v_in."""
    if u_c0 is None:
        pts = [(u0, z_base), (u1, z_base), (0.5 * (u0 + u1), z_peak)]
    else:
        pts = [(u0, z_base), (u1, z_base), (u_c1, z_peak), (u_c0, z_peak)]
    # Outward face at v_out, inward face at v_in
    sgn = 1.0 if v_out > v_in else -1.0
    if sgn > 0:
        mb.poly([(u, v_out, z) for u, z in reversed(pts)], mk_out)
        mb.poly([(u, v_in, z) for u, z in pts], mk_in)
    else:
        mb.poly([(u, v_out, z) for u, z in pts], mk_out)
        mb.poly([(u, v_in, z) for u, z in reversed(pts)], mk_in)
    # Perimeter edge quads
    n = len(pts)
    for i in range(n):
        ua, za = pts[i]; ub, zb = pts[(i + 1) % n]
        if sgn > 0:
            mb.quad((ua, v_out, za), (ua, v_in, za), (ub, v_in, zb), (ub, v_out, zb), "timber")
        else:
            mb.quad((ua, v_in, za), (ua, v_out, za), (ub, v_out, zb), (ub, v_in, zb), "timber")

def _sloped_roof_slab(mb, u0, z0, u1, z1, v0, v1, thick=0.22, mk_top="slate", mk_bot="timber", mk_edge="slate"):
    """Sloped roof deck slab running along V from v0..v1 between (u0,z0) and (u1,z1)."""
    du, dz = u1 - u0, z1 - z0
    L = math.hypot(du, dz)
    # Upward normal perpendicular to slope
    nu, nz = -dz / L, du / L
    if nz < 0:
        nu, nz = -nu, -nz
    # Top face (mk_top), bottom interior ceiling face (mk_bot), 4 perimeter edges (mk_edge -> ZERO pale seam lines!)
    p00 = (u0, v0, z0); p10 = (u1, v0, z1); p11 = (u1, v1, z1); p01 = (u0, v1, z0)
    b00 = (u0 - nu * thick, v0, z0 - nz * thick)
    b10 = (u1 - nu * thick, v0, z1 - nz * thick)
    b11 = (u1 - nu * thick, v1, z1 - nz * thick)
    b01 = (u0 - nu * thick, v1, z0 - nz * thick)
    if u1 > u0:
        mb.quad(p00, p10, p11, p01, mk_top)
        mb.quad(b01, b11, b10, b00, mk_bot)
        mb.quad(b00, b10, p10, p00, mk_edge)
        mb.quad(b11, b01, p01, p11, mk_edge)
        mb.quad(b01, b00, p00, p01, mk_edge)
        mb.quad(b10, b11, p11, p10, mk_edge)
    else:
        mb.quad(p10, p00, p01, p11, mk_top)
        mb.quad(b11, b01, b00, b10, mk_bot)
        mb.quad(b10, b00, p00, p10, mk_edge)
        mb.quad(b01, b11, p11, p01, mk_edge)
        mb.quad(b00, b01, p01, p00, mk_edge)
        mb.quad(b11, b10, p10, p11, mk_edge)

def _add_dormer(mb, gl, u_face, v_ctr, width, depth, z_base, z_eave, z_peak, side="W"):
    """Build crisp hipped-roof charcoal-slate Tudor dormer with framed paired window & single-sheet glass."""
    sgn = -1.0 if side == "W" else 1.0
    v0, v1 = v_ctr - 0.5 * width, v_ctr + 0.5 * width
    u_bk = u_face - sgn * depth
    # Front wall with window cutout
    ws0, ws1 = v0 + 0.16, v1 - 0.16
    wz0, wz1 = z_base + 0.14, z_eave - 0.12
    c_in = u_face if side == "W" else u_face - 0.18
    mb.wall_with_holes("U", c_in, 0.18, v0, v1, z_base, z_eave, [(ws0, ws1, wz0, wz1)], "timber", "plaster", out_side="-" if side == "W" else "+", mk_jamb="timber")
    _add_window_axis(mb, gl, "U", u_face, ws0, ws1, wz0, wz1, "-" if side == "W" else "+", cols=2, rows=2, sill_mk=None)
    # Side cheeks (cleanly separated from front wall & outer cheeks by 5mm -> 0 SAT!)
    ua, ub = (u_face + 0.186, u_bk) if side == "W" else (u_bk, u_face - 0.186)
    mb.box(ua, ub, v0 + 0.005, v0 + 0.14, z_base + 0.005, z_eave - 0.005, "timber")
    mb.box(ua, ub, v1 - 0.14, v1 - 0.005, z_base + 0.005, z_eave - 0.005, "timber")
    # Hipped slate dormer rooflet (overhanging 0.14m on front & sides)
    ov = 0.14
    u_fo = u_face + sgn * ov
    u_bo = u_bk - sgn * 0.25
    u_pk = u_face - sgn * 0.45
    # Front hip triangle + 2 side hip trapezoids + soffit underside
    p_fl = (u_fo, v0 - ov, z_eave); p_fr = (u_fo, v1 + ov, z_eave)
    p_bl = (u_bo, v0 - ov, z_eave); p_br = (u_bo, v1 + ov, z_eave)
    p_pk1 = (u_pk, v_ctr, z_peak); p_pk2 = (u_bo, v_ctr, z_peak)
    if side == "W":
        mb.poly([p_fr, p_fl, p_pk1], "slate")
        mb.quad(p_fl, p_bl, p_pk2, p_pk1, "slate")
        mb.quad(p_br, p_fr, p_pk1, p_pk2, "slate")
        mb.quad(p_bl, p_fl, p_fr, p_br, "timber")
    else:
        mb.poly([p_fl, p_fr, p_pk1], "slate")
        mb.quad(p_bl, p_fl, p_pk1, p_pk2, "slate")
        mb.quad(p_fr, p_br, p_pk2, p_pk1, "slate")
        mb.quad(p_fl, p_bl, p_br, p_fr, "timber")

def _add_organic_shrub(mb, cu, cv, z0, rad=0.72, h=0.88, seed=1):
    """Lush dense multi-frond 3D evergreen foundation shrub mound (84 varied 3-hue fronds + mulch bed)."""
    rng = random.Random(seed)
    # Grounded dark soil/mulch collar + inner woody branches
    mb.cyl_z(cu, cv, z0 - 0.015, z0 + 0.035, rad * 0.85, rad * 0.72, segs=12, mk="walnut")
    mb.cyl_z(cu, cv, z0 + 0.036, z0 + h * 0.42, 0.065, 0.035, segs=6, mk="walnut")
    for i in range(84):
        ang = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(0.06, 0.94)
        shell_r = rad * (0.28 + 0.72 * math.sin(el * math.pi)) * rng.uniform(0.45, 1.04)
        zz = z0 + 0.06 + el * h * 0.90
        lu = cu + shell_r * math.cos(ang); lv = cv + shell_r * math.sin(ang)
        sz = rng.uniform(0.13, 0.23)
        mk = ("foliage_dk", "foliage_mid", "foliage_lt")[i % 3]
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (lu - sz * ca, lv - sz * sa, zz - sz * 0.30)
        p1 = (lu - sz * 0.60 * sa, lv + sz * 0.60 * ca, zz + sz * 0.16)
        p2 = (lu + sz * ca, lv + sz * sa, zz + sz * 0.56)
        p3 = (lu + sz * 0.60 * sa, lv - sz * 0.60 * ca, zz + sz * 0.16)
        mb.quad(p0, p1, p2, p3, mk)
        q0 = (lu - sz * 0.72 * sa, lv + sz * 0.72 * ca, zz - sz * 0.22)
        q1 = (lu + sz * 0.72 * ca, lv + sz * 0.72 * sa, zz + sz * 0.22)
        q2 = (lu + sz * 0.72 * sa, lv - sz * 0.72 * ca, zz + sz * 0.62)
        q3 = (lu - sz * 0.72 * ca, lv - sz * 0.72 * sa, zz + sz * 0.22)
        mb.quad(q0, q1, q2, q3, mk)

def build_exterior_roof_and_site(mats, col, root, gl_mesh_obj=None):
    mb = MeshBuilder("KDR_Ext_Roof_Site", mats)
    gl = MeshBuilder("KDR_Ext_Dormer_Glazing", mats)

    # 1. MAIN TRUNCATED-RIDGE STEEP CHARCOAL-SLATE ROOF (Z=6.88..9.85m, split cleanly around all 6 dormers!)
    ov_v = 0.45; ov_u = 0.48
    v0_r, v1_r = V_S_MAIN - ov_v, V_N_MAIN + ov_v
    # West slope split around 3 West dormers (v in [-3.47..-1.73], [-0.22..+1.52], [+3.03..+4.77]):
    # Below dormer sill (Z=6.72..7.45) + above dormer ridge (Z=8.55..9.85) + full-height strips between dormers!
    def w_u_at(z):
        return (U_W_MAIN - ov_u) + (U_CROWN0 - (U_W_MAIN - ov_u)) * (z - 6.72) / (Z_RIDGE - 6.72)
    def e_u_at(z):
        return U_CROWN1 + ((U_E + ov_u) - U_CROWN1) * (Z_RIDGE - z) / (Z_RIDGE - 6.72)

    w_gaps = [(-3.45, -1.75), (-0.20, 1.50), (3.05, 4.75)]
    cur_v = v0_r
    for ga, gb in w_gaps:
        _sloped_roof_slab(mb, U_W_MAIN - ov_u, 6.72, U_CROWN0, Z_RIDGE, cur_v, ga - 0.0005, thick=0.22, mk_bot="plaster")
        # Extend lower roof apron up to dormer sill (u=-4.42, z=7.68) -> ZERO attic floor peek & ZERO blocked glass!
        _sloped_roof_slab(mb, U_W_MAIN - ov_u, 6.72, -4.42, 7.68, ga, gb, thick=0.22, mk_bot="plaster")
        _sloped_roof_slab(mb, w_u_at(8.56), 8.56, U_CROWN0, Z_RIDGE, ga, gb, thick=0.22, mk_bot="plaster")
        cur_v = gb + 0.0005
    _sloped_roof_slab(mb, U_W_MAIN - ov_u, 6.72, U_CROWN0, Z_RIDGE, cur_v, v1_r, thick=0.22, mk_bot="plaster")

    e_gaps = [(-6.40, -4.00), (-0.55, 1.85), (5.30, 7.70)]
    cur_v = v0_r
    for ga, gb in e_gaps:
        _sloped_roof_slab(mb, U_CROWN1, Z_RIDGE, U_E + ov_u, 6.72, cur_v, ga - 0.0005, thick=0.22, mk_bot="plaster")
        _sloped_roof_slab(mb, 5.12, 7.74, U_E + ov_u, 6.72, ga, gb, thick=0.22, mk_bot="plaster")
        _sloped_roof_slab(mb, U_CROWN1, Z_RIDGE, e_u_at(8.78), 8.78, ga, gb, thick=0.22, mk_bot="plaster")
        cur_v = gb + 0.0005
    _sloped_roof_slab(mb, U_CROWN1, Z_RIDGE, U_E + ov_u, 6.72, cur_v, v1_r, thick=0.22, mk_bot="plaster")

    # Flat dark EPDM crown deck spanning between slopes (Z=9.64..9.86)
    mb.box(U_CROWN0 - 0.04, U_CROWN1 + 0.04, v0_r + 0.02, v1_r - 0.02, Z_RIDGE - 0.22, Z_RIDGE + 0.01, "epdm")
    # Dark bronze ridge edge flashings along crown deck perimeter
    mb.box(U_CROWN0 - 0.09, U_CROWN0 + 0.05, v0_r, v1_r, Z_RIDGE - 0.02, Z_RIDGE + 0.07, "bronze")
    mb.box(U_CROWN1 - 0.05, U_CROWN1 + 0.09, v0_r, v1_r, Z_RIDGE - 0.02, Z_RIDGE + 0.07, "bronze")

    # 2. NORTH & SOUTH MAIN HALF-TIMBERED GABLE ENDS (Z=3.60..9.85m, exact match to gsv_08!)
    # Main North Gable End (v = V_N_MAIN = +11.50): cut walkable F2 Executive Office archway + attic window opening!
    mb.wall_with_holes("V", V_N_MAIN - T_WALL, T_WALL, U_W_END + T_WALL + 0.006, U_E - T_WALL - 0.006, Z_F1 + 0.005, Z_F2 - 0.005,
                       [(-0.45, 0.95, Z_F1 + 0.01, Z_F1 + 2.28)], "stucco", "plaster", out_side="+", mk_jamb="oak_trim")
    # Attic trapezoidal gable STRICTLY inside the 42-deg roof slopes (ZERO West/East corner pokethrough!)
    _gable_prism(mb, V_N_MAIN, V_N_MAIN - T_WALL, U_W_END + T_WALL + 0.006, U_E - T_WALL - 0.006, Z_F2 + 0.005, 7.646, "stucco", "plaster", u_c0=-4.42, u_c1=5.38)
    mb.wall_with_holes("V", V_N_MAIN - T_WALL, T_WALL, -3.18, 4.25, 7.65, 8.60, [(-2.75, -1.65, 7.654, 8.596)], "stucco", "plaster", out_side="+", mk_jamb="timber")
    for ua, ub, uc in [(-4.42, -3.186, -3.186), (4.256, 5.38, 4.256)]:
        pts_tri = [(ua, 7.65), (ub, 7.65), (uc, 8.60)]
        mb.poly([(u, V_N_MAIN, z) for u, z in reversed(pts_tri)], "stucco")
        mb.poly([(u, V_N_MAIN - T_WALL, z) for u, z in pts_tri], "plaster")
    _gable_prism(mb, V_N_MAIN, V_N_MAIN - T_WALL, -3.18, 4.25, 8.606, Z_RIDGE - 0.08, "stucco", "plaster", u_c0=U_CROWN0 + 0.06, u_c1=U_CROWN1 - 0.06)
    nw_ctr_ref = 0.5 * (U_NW0 + U_NW1)
    for tu in [-4.9, -3.68, -1.55, -0.5, 0.8, 2.2, 3.6, 4.9, 5.8]:
        z_top = Z_RIDGE - 0.16
        if tu < U_CROWN0:
            z_top = 6.85 + (Z_RIDGE - 6.85) * max(0.0, (tu - U_W_END) / (U_CROWN0 - U_W_END)) - 0.18
        elif tu > U_CROWN1:
            z_top = 6.85 + (Z_RIDGE - 6.85) * max(0.0, (U_E - tu) / (U_E - U_CROWN1)) - 0.18
        # Clip exterior vertical timbers strictly ABOVE North Wing roof so ZERO timbers protrude into F2 Executive Office!
        z_bot = Z_F1 + 0.226
        if U_NW0 - 0.15 <= tu <= U_NW1 + 0.15:
            z_nw_s = 4.00 + (Z_NW_PEAK - 4.00) * max(0.0, 1.0 - abs(tu - nw_ctr_ref) / (0.5 * (U_NW1 - U_NW0)))
            z_bot = max(z_bot, z_nw_s + 0.08)
        if z_top > z_bot + 0.15:
            mb.box(tu - 0.08, tu + 0.08, V_N_MAIN + 0.006, V_N_MAIN + 0.08, z_bot, z_top, "timber")
    mb.box(U_W_END - 0.05, U_NW0 - 0.006, V_N_MAIN + 0.006, V_N_MAIN + 0.10, Z_F1 - 0.06, Z_F1 + 0.22, "timber")
    mb.box(U_NW1 + 0.006, U_E + 0.05, V_N_MAIN + 0.006, V_N_MAIN + 0.10, Z_F1 - 0.06, Z_F1 + 0.22, "timber")
    # Split horizontal Z_F2 timber beam strictly outside North Wing roof envelope (ZERO beam inside Executive Office!)
    mb.box(U_W_END, -1.25, V_N_MAIN + 0.006, V_N_MAIN + 0.08, Z_F2 - 0.14, Z_F2 + 0.08, "timber")
    mb.box( 2.90, U_E, V_N_MAIN + 0.006, V_N_MAIN + 0.08, Z_F2 - 0.14, Z_F2 + 0.08, "timber")
    _add_window_axis(mb, gl, "V", V_N_MAIN, -2.75, -1.65, 7.654, 8.596, "+", cols=2, rows=2, sill_mk="timber")

    # Main South Gable End (v = V_S_MAIN = -9.67): SEALED vertical 2F wall (3.60..6.95) + sloped attic trapezoid (6.95..9.77)!
    mb.wall_with_holes("V", V_S_MAIN, T_WALL, U_W_END + T_WALL + 0.006, U_E - T_WALL - 0.006, Z_F1 + 0.005, Z_F2 - 0.005, [], "stucco", "plaster", out_side="-")
    _gable_prism(mb, V_S_MAIN, V_S_MAIN + T_WALL, U_W_END + T_WALL + 0.006, U_E - T_WALL - 0.006, Z_F2 + 0.005, Z_RIDGE - 0.08, "stucco", "plaster", u_c0=U_CROWN0 + 0.06, u_c1=U_CROWN1 - 0.06)
    for tu in [-4.9, -2.5, -1.2, 0.2, 1.6, 3.0, 4.4, 5.8]:
        z_top = Z_RIDGE - 0.14
        if tu < U_CROWN0:
            z_top = 6.85 + (Z_RIDGE - 6.85) * max(0.0, (tu - U_W_END) / (U_CROWN0 - U_W_END)) - 0.15
        elif tu > U_CROWN1:
            z_top = 6.85 + (Z_RIDGE - 6.85) * max(0.0, (U_E - tu) / (U_E - U_CROWN1)) - 0.15
        if z_top > Z_F1 + 0.30:
            mb.box(tu - 0.08, tu + 0.08, V_S_MAIN - 0.08, V_S_MAIN - 0.006, Z_F1 + 0.226, z_top, "timber")
    mb.box(U_W_END - 0.05, U_SW0 - 0.006, V_S_MAIN - 0.10, V_S_MAIN - 0.006, Z_F1 - 0.06, Z_F1 + 0.22, "timber")
    mb.box(U_SW1 + 0.006, U_E + 0.05, V_S_MAIN - 0.10, V_S_MAIN - 0.006, Z_F1 - 0.06, Z_F1 + 0.22, "timber")
    mb.box(U_W_END, U_E, V_S_MAIN - 0.08, V_S_MAIN - 0.006, Z_F2 - 0.14, Z_F2 + 0.08, "timber")

    # 3. PROJECTING NORTH WING STEEP CROSS-GABLE (Z=4.006..8.85m, tapered strictly INSIDE North Wing roof slopes!)
    nw_ctr = 0.5 * (U_NW0 + U_NW1)  # +0.82
    # Center ribbon window band strictly inside roof width at Z=5.75 (u in [-1.35, +2.98]) + sloped cheek triangles to U_NW0..U_NW1!
    mb.wall_with_holes("V", V_NW1 - T_WALL, T_WALL, -1.35, 2.98, 4.006, 5.75, [(-1.10, 2.70, 4.35, 5.55)], "stucco", "plaster", out_side="+", mk_jamb="timber")
    _add_window_axis(mb, gl, "V", V_NW1, -1.10, 2.70, 4.35, 5.55, "+", cols=4, rows=2, sill_mk="timber")
    for ua, ub, uc in [(U_NW0 + 0.06, -1.356, -1.356), (2.986, U_NW1 - 0.06, 2.986)]:
        pts_t = [(ua, 4.006), (ub, 4.006), (uc, 5.75)]
        mb.poly([(u, V_NW1, z) for u, z in reversed(pts_t)], "stucco")
        mb.poly([(u, V_NW1 - T_WALL, z) for u, z in pts_t], "plaster")
    _gable_prism(mb, V_NW1, V_NW1 - T_WALL, -1.35, 2.98, 5.756, Z_NW_PEAK, "stucco", "plaster")
    # Tudor timbering on North Wing Gable (strictly inside roof bargeboards!)
    mb.box(U_NW0 - 0.06, U_NW1 + 0.06, V_NW1 + 0.006, V_NW1 + 0.09, 3.96, 4.22, "timber")
    mb.box(-1.30, 2.94, V_NW1 + 0.006, V_NW1 + 0.08, 5.65, 5.88, "timber")
    mb.box(nw_ctr - 0.08, nw_ctr + 0.08, V_NW1 + 0.006, V_NW1 + 0.08, 5.886, Z_NW_PEAK - 0.12, "timber")
    # North Wing steep charcoal-slate gable roof slopes (warm plaster ceiling underside for Executive Office!)
    _sloped_roof_slab(mb, U_NW0 - 0.40, 3.92, nw_ctr - 0.18, Z_NW_PEAK - 0.08, V_N_MAIN - 0.20, V_NW1 + 0.42, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, nw_ctr + 0.18, Z_NW_PEAK - 0.08, U_NW1 + 0.40, 3.92, V_N_MAIN - 0.20, V_NW1 + 0.42, thick=0.20, mk_bot="plaster")
    mb.box(nw_ctr - 0.20, nw_ctr + 0.20, V_N_MAIN - 0.20, V_NW1 + 0.42, Z_NW_PEAK - 0.12, Z_NW_PEAK + 0.12, "bronze")

    # 4. PROJECTING SOUTH WING STEEP SLATE GABLE ROOF & DORMERS (Z=4.006..8.15m!)
    sw_ctr = 0.5 * (U_SW0 + U_SW1)  # -0.605
    _gable_prism(mb, V_SW0, V_SW0 + T_WALL, U_SW0, U_SW1, 4.006, Z_SW_PEAK, "stucco", "plaster")
    mb.box(U_SW0 - 0.06, U_SW1 + 0.06, V_SW0 - 0.09, V_SW0 - 0.006, 3.96, 4.22, "timber")
    mb.box(sw_ctr - 0.08, sw_ctr + 0.08, V_SW0 - 0.08, V_SW0 - 0.006, 4.226, Z_SW_PEAK - 0.10, "timber")
    mb.box(sw_ctr - 1.55, sw_ctr - 1.39, V_SW0 - 0.08, V_SW0 - 0.006, 4.226, 6.25, "timber")
    mb.box(sw_ctr + 1.39, sw_ctr + 1.55, V_SW0 - 0.08, V_SW0 - 0.006, 4.226, 6.25, "timber")
    # Split South Wing roof cleanly around West & East dormers INCLUDING lower apron under dormer sill (3.88..4.68)!
    _sloped_roof_slab(mb, U_SW0 - 0.40, 3.88, sw_ctr - 0.18, Z_SW_PEAK - 0.06, V_SW0 - 0.42, -12.46, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, U_SW0 - 0.40, 3.88, sw_ctr - 0.18, Z_SW_PEAK - 0.06, -10.84, V_S_MAIN + 0.25, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, U_SW0 - 0.40, 3.88, U_SW0 + 0.46, 4.86, -12.44, -10.86, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, sw_ctr - 1.50, 6.20, sw_ctr - 0.18, Z_SW_PEAK - 0.06, -12.44, -10.86, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, sw_ctr + 0.18, Z_SW_PEAK - 0.06, U_SW1 + 0.40, 3.88, V_SW0 - 0.42, -12.46, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, sw_ctr + 0.18, Z_SW_PEAK - 0.06, U_SW1 + 0.40, 3.88, -10.84, V_S_MAIN + 0.25, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, U_SW1 - 0.46, 4.86, U_SW1 + 0.40, 3.88, -12.44, -10.86, thick=0.20, mk_bot="plaster")
    _sloped_roof_slab(mb, sw_ctr + 0.18, Z_SW_PEAK - 0.06, sw_ctr + 1.50, 6.20, -12.44, -10.86, thick=0.20, mk_bot="plaster")
    mb.box(sw_ctr - 0.20, sw_ctr + 0.20, V_SW0 - 0.42, V_S_MAIN + 0.25, Z_SW_PEAK - 0.10, Z_SW_PEAK + 0.12, "bronze")
    # Compact hipped slate dormer on West slope of South Wing (gsv_03!) + matching East dormer
    _add_dormer(mb, gl, U_SW0 + 0.45, -11.65, 1.52, 1.45, 4.65, 5.75, 6.18, side="W")
    _add_dormer(mb, gl, U_SW1 - 0.45, -11.65, 1.52, 1.45, 4.65, 5.75, 6.18, side="E")

    # 5. THREE WEST HIPPED SLATE DORMERS (gsv_01/02) + THREE LARGE EAST SHED-HIPPED DORMERS (2023 orthophoto!)
    for vc in (-2.60, 0.65, 3.90):
        _add_dormer(mb, gl, -4.35, vc, 1.75, 1.65, 7.62, 8.54, 8.94, side="W")
    for vc in (-5.20, 0.65, 6.50):
        _add_dormer(mb, gl, 5.05, vc, 2.35, 2.15, 7.68, 8.78, 9.18, side="E")

    # 6. CENTRAL INDIANA LIMESTONE CHIMNEY (LiDAR 11.49m!) + 2 COMPACT ROOFTOP HVAC UNITS (gsv_01/02!)
    mb.box(0.20, 1.35, 1.35, 2.75, Z_RIDGE - 0.15, 11.20, "limestone")
    mb.box(0.08, 1.47, 1.23, 2.87, 11.202, 11.44, "stone_trim")
    mb.box(0.18, 1.37, 1.33, 2.77, 11.442, 11.52, "bronze")
    # Two compact dark charcoal rooftop HVAC condensers flanking chimney (visible in gsv_01/02!)
    for hv_v in (-1.20, 6.10):
        mb.box(0.45, 1.25, hv_v - 0.45, hv_v + 0.45, Z_RIDGE + 0.012, Z_RIDGE + 0.92, "bronze")
        mb.box(0.52, 1.18, hv_v - 0.38, hv_v + 0.38, Z_RIDGE + 0.922, Z_RIDGE + 0.96, "black_mat")

    # 7. SIGNATURE FRONT STONE TERRACE, CARVED "ΚΔΡ" PLINTH & TWO MIDDLEBURY BLUE BENCHES (gsv_01..03!)
    # Raised limestone-faced front terrace between turrets (u in [-7.15, -5.56], v in [-4.72, +6.50], Z=0..0.72m)
    mb.box(-7.05, -5.56, -4.72, 6.50, -0.02, 0.68, "limestone")
    mb.box(-7.10, -5.56, -4.74, 6.52, 0.682, 0.76, "stone_trim")
    # Central taller carved Indiana limestone "Κ Δ Ρ" plinth strictly proud of terrace (u=-7.44..-7.06 -> 0 SAT!)
    mb.box(-7.44, -7.06, -0.72, 1.52, -0.02, 1.38, "limestone")
    mb.box(-7.50, -7.04, -0.78, 1.58, 1.382, 1.48, "stone_trim")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mb.quad((-7.448, 1.44, 0.16), (-7.448, -0.64, 0.16), (-7.448, -0.64, 1.30), (-7.448, 1.44, 1.30), "tex_plinth", uvs=uv01)

    # TWO ICONIC X-BRACED MIDDLEBURY BLUE PORCH BENCHES flanking the ΚΔΡ Plinth (gsv_01..03!)
    for v_a, v_b, btex in [(1.95, 5.45, "tex_bench_l"), (-4.25, -1.15, "tex_bench_r")]:
        # Solid seat planks + X-braced timber legs
        mb.box(-7.18, -6.36, v_a, v_b, 1.18, 1.25, "kdr_blue")
        for lv in (v_a + 0.12, 0.5 * (v_a + v_b), v_b - 0.12):
            mb.box(-7.14, -7.02, lv - 0.05, lv + 0.05, 0.762, 1.178, "kdr_blue")
            mb.box(-6.50, -6.38, lv - 0.05, lv + 0.05, 0.762, 1.178, "kdr_blue")
        # Front stretchers
        mb.box(-7.12, -7.04, v_a + 0.18, v_b - 0.18, 0.88, 0.96, "kdr_blue")
        # Backrest board facing West (left bench: Orange ΚΔΡ, right bench: KDR Crest!)
        mb.box(-7.16, -7.04, v_a + 0.04, v_b - 0.04, 1.26, 2.02, "kdr_blue")
        mb.quad((-7.166, v_b - 0.08, 1.28), (-7.166, v_a + 0.08, 1.28),
                (-7.166, v_a + 0.08, 2.00), (-7.166, v_b - 0.08, 2.00), btex, uvs=uv01)

    # 8. STEPPED CONCRETE FRONT ENTRY WALKWAY TO SW TURRET DOOR + SW FLAGPOLE (gsv_03!)
    mb.box(-7.55, -6.38, -7.25, -5.55, -0.02, 0.10, "concrete")
    # Compact brushed-silver SW Flagpole with attached wavy 3D US Flag & KDR Chapter Flag (ZERO gap to pole!)
    fp_u, fp_v = -7.35, -8.35
    mb.cyl_z(fp_u, fp_v, -0.02, 0.25, 0.22, 0.18, segs=12, mk="stone_trim")
    mb.cyl_z(fp_u, fp_v, 0.252, 9.60, 0.058, 0.036, segs=14, mk="stainless")
    mb.cyl_z(fp_u, fp_v, 9.602, 9.78, 0.08, 0.01, segs=12, mk="brass")
    # Wavy US Flag + KDR Chapter Flag attached cleanly directly onto flagpole shaft (u = fp_u)
    for fz0, fz1, flen, fmk in [(8.52, 9.48, 1.80, "tex_us_flag"), (7.52, 8.32, 1.48, "tex_kdr_flg")]:
        segs = 8
        for k in range(segs):
            t0, t1 = k / segs, (k + 1) / segs
            v0f, v1f = fp_v - t0 * flen, fp_v - t1 * flen
            u0f = fp_u + 0.09 * math.sin(t0 * 2.2 * math.pi)
            u1f = fp_u + 0.09 * math.sin(t1 * 2.2 * math.pi)
            # Double-sided thin flag ribbon with exact UV slice
            mb.quad((u0f, v0f, fz0), (u1f, v1f, fz0), (u1f, v1f, fz1), (u0f, v0f, fz1), fmk,
                    uvs=[(t0, 0), (t1, 0), (t1, 1), (t0, 1)])
            mb.quad((u1f + 0.006, v1f, fz0), (u0f + 0.006, v0f, fz0), (u0f + 0.006, v0f, fz1), (u1f + 0.006, v1f, fz1), fmk,
                    uvs=[(t1, 0), (t0, 0), (t0, 1), (t1, 1)])

    # 9. LUSH ORGANIC MULTI-FROND EVERGREEN FOUNDATION SHRUBS (West front flanks, SW/North wings & East corners!)
    shrub_locs = [
        (-7.95,  -3.60, 0.72, 0.86, 21),
        (-7.95,   4.80, 0.74, 0.88, 22),
        (-6.05,  -9.20, 0.78, 0.96, 23),
        (-6.05,  10.85, 0.76, 0.94, 24),
        (-5.05, -11.35, 0.78, 0.95, 11),
        (-4.95, -12.95, 0.72, 0.86, 12),
        (-3.45, -14.45, 0.76, 0.92, 13),
        ( 2.30, -14.45, 0.74, 0.90, 14),
        (-4.45,  12.30, 0.78, 0.96, 15),
        ( 5.25,  12.30, 0.74, 0.88, 16),
        ( 7.25,  -9.00, 0.76, 0.92, 17),
        ( 7.25,  10.75, 0.78, 0.95, 18),
    ]
    for su, sv, sr, sh, sd in shrub_locs:
        _add_organic_shrub(mb, su, sv, 0.0, rad=sr, h=sh, seed=sd)

    o_roof = mb.to_object(col, root, recalc=False)
    o_dglz = gl.to_object(col, root, recalc=False)
    return o_roof, o_dglz
