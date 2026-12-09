import math, random
from sn_common import MeshBuilder
from sn_exterior_shell import (
    U_W, U_CW, U_CE, U_E, V_S_W, V_S_C, V_S_E, V_N_M, V_N_E,
    T_WALL, Z_EAVE,
)

# LiDAR-verified roof datums (2018 NDHM p90 = 13.35..13.88m, chimney max = 15.04m):
Z_RIDGE = 13.65
OV = 0.42  # Crisp overhanging white eave cornice

def _add_wall_dormer_pediment(mb, axis, c_face, s_ctr, out_side="+", half_w=1.08, z_base=10.06, z_peak=11.24, depth=2.05):
    """Iconic 1301 Tower Dr white triangular gabled wall-dormer pediment flush with eave fascia (gsv_01..04!)."""
    sgn = 1.0 if out_side == "+" else -1.0
    c_f = c_face + sgn * 0.36
    c_b = c_face - sgn * depth
    s0, s1 = s_ctr - half_w, s_ctr + half_w

    def pt(c, s, z):
        return (c, s, z) if axis == "U" else (s, c, z)

    # Front white triangular pediment flush with eave overhang (0 soffit stub below Z_EAVE!)
    if (axis == "U" and out_side == "+") or (axis == "V" and out_side == "-"):
        mb.poly([pt(c_f, s0, z_base), pt(c_f, s1, z_base), pt(c_f, s_ctr, z_peak)], "white_trim")
        mb.poly([pt(c_b, s1, z_base), pt(c_b, s0, z_base), pt(c_b, s_ctr, z_peak)], "slate")
    else:
        mb.poly([pt(c_f, s1, z_base), pt(c_f, s0, z_base), pt(c_f, s_ctr, z_peak)], "white_trim")
        mb.poly([pt(c_b, s0, z_base), pt(c_b, s1, z_base), pt(c_b, s_ctr, z_peak)], "slate")
    c_fo = c_f + sgn * 0.12
    p_l0 = pt(c_fo, s0 - 0.12, z_base - 0.02); p_l1 = pt(c_b, s0 - 0.12, z_base - 0.02)
    p_r0 = pt(c_fo, s1 + 0.12, z_base - 0.02); p_r1 = pt(c_b, s1 + 0.12, z_base - 0.02)
    p_t0 = pt(c_fo, s_ctr, z_peak + 0.09);     p_t1 = pt(c_b, s_ctr, z_peak + 0.09)
    if (axis == "U" and out_side == "+") or (axis == "V" and out_side == "-"):
        mb.quad(p_l0, p_t0, p_t1, p_l1, "slate")
        mb.quad(p_t0, p_r0, p_r1, p_t1, "slate")
        mb.quad(pt(c_f, s0, z_base), pt(c_fo, s0 - 0.12, z_base - 0.02), pt(c_fo, s_ctr, z_peak + 0.09), pt(c_f, s_ctr, z_peak), "white_trim")
        mb.quad(pt(c_f, s_ctr, z_peak), pt(c_fo, s_ctr, z_peak + 0.09), pt(c_fo, s1 + 0.12, z_base - 0.02), pt(c_f, s1, z_base), "white_trim")
    else:
        mb.quad(p_l1, p_t1, p_t0, p_l0, "slate")
        mb.quad(p_t1, p_r1, p_r0, p_t0, "slate")
        mb.quad(pt(c_f, s_ctr, z_peak), pt(c_fo, s_ctr, z_peak + 0.09), pt(c_fo, s0 - 0.12, z_base - 0.02), pt(c_f, s0, z_base), "white_trim")
        mb.quad(pt(c_f, s1, z_base), pt(c_fo, s1 + 0.12, z_base - 0.02), pt(c_fo, s_ctr, z_peak + 0.09), pt(c_f, s_ctr, z_peak), "white_trim")

def _add_organic_shrub(mb, cu, cv, z0, rad=0.82, h=0.95, seed=1):
    """Lush dense multi-frond 3D evergreen foundation shrub mound (84 varied 3-hue fronds + mulch bed)."""
    rng = random.Random(seed)
    dz_m = (seed % 5) * 0.0035
    mb.cyl_z(cu, cv, z0 - 0.015 + dz_m, z0 + 0.030 + dz_m, rad * 0.56, rad * 0.46, segs=12, mk="walnut")
    mb.cyl_z(cu, cv, z0 + 0.032 + dz_m, z0 + h * 0.42, 0.065, 0.035, segs=6, mk="walnut")
    for i in range(84):
        ang = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(0.06, 0.94)
        rr = rad * (0.28 + 0.72 * math.sin(el * math.pi)) * rng.uniform(0.45, 1.04)
        zz = z0 + 0.06 + el * h * 0.90
        lu = cu + rr * math.cos(ang); lv = cv + rr * math.sin(ang)
        sz = rng.uniform(0.14, 0.25)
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

def build_exterior_roof_and_site(mats, col, root):
    mb = MeshBuilder("SN_Ext_Roof_Site", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]

    # 1. WHITE CORNICE EAVE FASCIA & SOFFIT AROUND ENTIRE 10-VERTEX PERIMETER (strictly clear of U_CE return walls -> 0 SAT!)
    mb.box(U_W - OV, U_CE - 0.06, V_S_C - OV, V_N_M + OV, Z_EAVE - 0.18, Z_EAVE + 0.02, "white_trim")
    mb.box(U_W - OV, U_CW + OV,   V_S_W - OV, V_S_C - OV - 0.012, Z_EAVE - 0.18, Z_EAVE + 0.02, "white_trim")
    mb.box(U_CE + 0.06, U_E + OV, V_S_E - OV, V_N_E + OV, Z_EAVE - 0.18, Z_EAVE + 0.02, "white_trim")
    mb.box(U_CE - OV, U_CE - 0.06, V_N_M + OV + 0.012, V_N_E + OV, Z_EAVE - 0.18, Z_EAVE + 0.02, "white_trim")
    mb.box(U_CE - OV, U_CE - 0.06, V_S_E - OV, V_S_C - OV - 0.012, Z_EAVE - 0.18, Z_EAVE + 0.02, "white_trim")

    # 2. STEEP CHARCOAL-SHINGLE HIPPED CROSS-ROOF (1:1 match to gis_footprint_overlay_z20.jpg & gsv_01..04!)
    z0 = Z_EAVE + 0.022
    zr = Z_RIDGE

    # A. EAST CROSS-WING ROOF: Full North Brick Gable (v = V_N_E) + N-S Ridge along u_er = +9.29 + South Hip to V_S_E!
    u_er = 0.5 * (U_CE + U_E)  # +9.29
    u_ew0, u_ew1 = U_CE - OV, U_E + OV
    v_en, v_es = V_N_E + OV, V_S_E - OV
    v_er_s = V_S_E + 4.95  # South hip ridge terminus (-3.39)
    # Brick triangular North Gable Wall (v = V_N_E - T_WALL .. V_N_E, Z = Z_EAVE..zr - 0.18)
    g_pts = [(U_CE + 0.04, Z_EAVE + 0.004), (U_E - 0.04, Z_EAVE + 0.004), (u_er, zr - 0.14)]
    mb.poly([(u, V_N_E, z) for u, z in reversed(g_pts)], "brick")
    mb.poly([(u, V_N_E - T_WALL, z) for u, z in g_pts], "plaster")
    # Crisp white raking cornice trim along North Gable slopes (gsv_01 & gsv_03!)
    for ua, ub in [(u_ew0, u_er), (u_er, u_ew1)]:
        za, zb = (z0, zr) if ua < ub and ua == u_ew0 else (zr, z0)
        mb.quad((ua, v_en, za - 0.18), (ub, v_en, zb - 0.18), (ub, v_en, zb + 0.04), (ua, v_en, za + 0.04), "white_trim")
    # East Wing roof faces: East slope, West slope, South hip triangle!
    mb.quad((u_ew1, v_es, z0), (u_ew1, v_en, z0), (u_er, v_en, zr), (u_er, v_er_s, zr), "slate")
    mb.quad((u_ew0, v_en, z0), (u_ew0, v_es, z0), (u_er, v_er_s, zr), (u_er, v_en, zr), "slate")
    mb.poly([(u_ew0, v_es, z0), (u_ew1, v_es, z0), (u_er, v_er_s, zr)], "slate")
    mb.box(u_er - 0.12, u_er + 0.12, v_er_s, v_en, zr - 0.06, zr + 0.08, "bronze")  # Ridge cap

    # B. MAIN E-W WING HIPPED ROOF (u in [U_W-OV .. u_er], v in [V_S_C-OV .. V_N_M+OV], ridge along v_mr = +1.52!)
    v_mr = 0.5 * (V_S_C + V_N_M)  # +1.515
    u_mw0 = U_W - OV
    u_mr_w = U_W + 5.10           # West hip ridge terminus (-11.31)
    v_mn, v_ms = V_N_M + OV, V_S_C - OV
    # North main slope (extending into East Cross-Wing cleanly at u = u_er!), South slope, West hip triangle!
    mb.quad((u_er, v_mn, z0), (u_mw0, v_mn, z0), (u_mr_w, v_mr, zr), (u_er, v_mr, zr), "slate")
    mb.quad((u_mw0, v_ms, z0), (u_er, v_ms, z0), (u_er, v_mr, zr), (u_mr_w, v_mr, zr), "slate")
    mb.poly([(u_mw0, v_mn, z0), (u_mw0, v_ms, z0), (u_mr_w, v_mr, zr)], "slate")
    mb.box(u_mr_w, u_er - 0.125, v_mr - 0.12, v_mr + 0.12, zr - 0.06, zr + 0.08, "bronze")

    # C. WEST WING SOUTH PROJECTING CROSS-HIP (u in [U_W-OV .. U_CW+OV], v in [V_S_W-OV .. v_mr], ridge along u_wr = -11.44!)
    u_wr = 0.5 * (U_W + U_CW)     # -11.435
    u_ww0, u_ww1 = U_W - OV, U_CW + OV
    v_ws = V_S_W - OV
    v_wr_s = V_S_W + 4.85         # South hip terminus (-3.38)
    mb.quad((u_ww0, v_mr, z0), (u_ww0, v_ws, z0), (u_wr, v_wr_s, zr), (u_wr, v_mr, zr), "slate")
    mb.quad((u_ww1, v_ws, z0), (u_ww1, v_mr, z0), (u_wr, v_mr, zr), (u_wr, v_wr_s, zr), "slate")
    mb.poly([(u_ww0, v_ws, z0), (u_ww1, v_ws, z0), (u_wr, v_wr_s, zr)], "slate")
    mb.box(u_wr - 0.12, u_wr + 0.12, v_wr_s, v_mr - 0.125, zr - 0.06, zr + 0.08, "bronze")

    # 3. 13 ICONIC WHITE TRIANGULAR GABLED WALL-DORMER PEDIMENTS FLUSH WITH EAVE FASCIA (gsv_01..04!)
    for bu in (-14.0, -10.3, -4.7, -1.7, 1.3):
        _add_wall_dormer_pediment(mb, "V", V_N_M, bu, out_side="+")
    for bv in (10.20, 5.20, 0.20, -4.80):
        _add_wall_dormer_pediment(mb, "U", U_E, bv, out_side="+")
    for bv in (3.20, -3.80):
        _add_wall_dormer_pediment(mb, "U", U_W, bv, out_side="-")
    for bu in (-11.4, 9.1):
        _add_wall_dormer_pediment(mb, "V", V_S_W if bu < 0 else V_S_E, bu, out_side="-")

    # 4. TALL PALE-STONE CHIMNEY STACK WITH METAL SPARK CAP (Z = 14.95m matching gsv_03 & 2018 LiDAR 15.04m!)
    mb.box(8.75, 9.75, 11.20, 12.25, 12.60, 14.48, "limestone")
    mb.box(8.68, 9.82, 11.13, 12.32, 14.482, 14.62, "stone_trim")
    mb.cyl_z(9.25, 11.72, 14.622, 14.88, 0.22, 0.22, segs=12, mk="stainless")
    mb.cyl_z(9.25, 11.72, 14.882, 14.96, 0.34, 0.08, segs=12, mk="stainless")

    # 5. SOUTH RECESSED COURTYARD CONCRETE PATIO DECK, RAILING, STEPS & SOUTH LAWN FIREPIT PAD (gis_footprint_overlay_z20.jpg!)
    mb.box(U_CW + 0.02, U_CE - 0.02, V_S_W + 0.05, V_S_C - 0.02, 0.0, 0.85, "concrete")
    for st in range(5):
        mb.box(-2.20, 0.00, V_S_W - (st + 1) * 0.34, V_S_W - st * 0.34, 0.0, max(0.06, 0.85 - (st + 1) * 0.16), "concrete")
    # Black iron courtyard terrace railing
    for ra, rb in [(U_CW + 0.10, -2.25), (0.05, U_CE - 0.10)]:
        mb.box(ra, rb, V_S_W + 0.08, V_S_W + 0.14, 1.65, 1.70, "iron")
        for k in range(9):
            ru = ra + (rb - ra) * (k + 0.5) / 9.0
            mb.cyl_z(ru, V_S_W + 0.11, 0.852, 1.65, 0.012, 0.012, segs=6, mk="iron")
    # South lawn square concrete firepit pad & HOLLOW stone fire ring w/ charred logs inside!
    mb.box(-3.20, 0.60, -16.80, -13.00, -0.01, 0.08, "concrete")
    for k in range(16):
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        o0 = (-1.30 + 0.88 * math.cos(a0), -14.90 + 0.88 * math.sin(a0))
        o1 = (-1.30 + 0.88 * math.cos(a1), -14.90 + 0.88 * math.sin(a1))
        i0 = (-1.30 + 0.60 * math.cos(a0), -14.90 + 0.60 * math.sin(a0))
        i1 = (-1.30 + 0.60 * math.cos(a1), -14.90 + 0.60 * math.sin(a1))
        mb.prism_uv([o0, o1, i1, i0], 0.082, 0.56, "limestone")
        mb.prism_uv([o0, o1, i1, i0], 0.562, 0.63, "stone_trim")
    mb.cyl_axis((-1.62, -15.10, 0.16), (-0.98, -14.70, 0.24), 0.065, "oak_door", segs=8)
    mb.cyl_axis((-1.60, -14.70, 0.16), (-1.00, -15.10, 0.26), 0.060, "oak_door", segs=8)

    # 6. NW RED-BRICK & LIMESTONE "SIGMA NU • BETA ZETA • 1301" MONUMENT SIGN + WALKWAYS & EAST HVAC PADS (gsv_04!)
    # Positioned cleanly at NW front lawn corner (u = -17.5..-14.6, v = +10.5..+11.15)
    mb.box(-17.30, -14.80, 10.60, 11.12, -0.01, 0.24, "limestone")
    mb.box(-17.20, -16.65, 10.64, 11.08, 0.242, 1.82, "brick")
    mb.box(-15.45, -14.90, 10.64, 11.08, 0.242, 1.82, "brick")
    mb.box(-17.26, -16.59, 10.58, 11.14, 1.822, 1.94, "stone_trim")
    mb.box(-15.51, -14.84, 10.58, 11.14, 1.822, 1.94, "stone_trim")
    mb.box(-16.64, -15.46, 10.72, 11.00, 0.42, 1.56, "limestone")
    mb.quad((-15.48, 11.006, 0.46), (-16.62, 11.006, 0.46),
            (-16.62, 11.006, 1.52), (-15.48, 11.006, 1.52), "tex_monument", uvs=uv01)
    mb.quad((-16.62, 10.714, 0.46), (-15.48, 10.714, 0.46),
            (-15.48, 10.714, 1.52), (-16.62, 10.714, 1.52), "tex_monument", uvs=uv01)
    # Concrete front entry walkway (top z=0.052 clear of bottom stair z=0.068 -> 0 SAT!) & East HVAC condenser pad
    mb.box(-3.60, 0.20, V_N_M + 4.92, V_N_M + 7.20, -0.01, 0.052, "concrete")
    mb.box(U_E + 0.15, U_E + 1.85, -7.80, -3.60, -0.01, 0.10, "concrete")
    for hv in (-7.10, -5.80, -4.50):
        mb.box(U_E + 0.45, U_E + 1.45, hv - 0.45, hv + 0.45, 0.102, 1.15, "bronze")
        mb.box(U_E + 0.52, U_E + 1.38, hv - 0.38, hv + 0.38, 1.152, 1.20, "black_mat")

    # 7. LUSH MATURE DARK-GREEN EVERGREEN FOUNDATION HEDGE MOUNDS (gsv_01..04!)
    shrub_locs = [
        # Front stairs East & West hedge clusters (thick mounds matching gsv_01..02!)
        (-5.60, V_N_M + 2.85, 0.96, 1.22, 11),
        (-4.30, V_N_M + 3.05, 0.92, 1.18, 12),
        (-7.10, V_N_M + 2.65, 0.88, 1.08, 13),
        ( 1.20, V_N_M + 2.95, 0.94, 1.18, 14),
        ( 2.60, V_N_M + 2.80, 0.92, 1.15, 15),
        ( 3.65, V_N_M + 3.55, 0.86, 1.05, 16),
        # East Gable front foundation hedge mound (gsv_01 left!)
        ( 6.20, V_N_E + 1.15, 0.95, 1.20, 17),
        ( 8.20, V_N_E + 1.20, 0.98, 1.24, 18),
        (10.20, V_N_E + 1.15, 0.95, 1.18, 19),
        (12.20, V_N_E + 1.15, 0.92, 1.14, 20),
        # West NW corner & South patio flanks
        (-11.2, V_N_M + 1.25, 0.78, 0.92, 21),
        (-13.8, V_N_M + 1.25, 0.76, 0.88, 22),
        (-17.4, -7.20,        0.82, 0.98, 23),
        ( 15.2, 12.20,        0.84, 1.02, 24),
        ( -4.8, -9.35,        0.80, 0.94, 25),
        (  2.6, -9.35,        0.80, 0.94, 26),
    ]
    for su, sv, sr, sh, sd in shrub_locs:
        _add_organic_shrub(mb, su, sv, 0.0, rad=sr, h=sh, seed=sd)

    return mb.to_object(col, root, recalc=False)
