import math
from sn_common import MeshBuilder

# Exact orthogonal Purdue GIS FID 758 coordinates (local UV frame, theta = +17.047 deg):
U_W   = -16.41   # v08/v09 West outer wall
U_CW  =  -6.46   # v06/v07 West Wing South-return East wall
U_CE  =   4.28   # v00/v01/v04/v05 East Cross-Wing West outer wall
U_E   =  14.30   # v02/v03 East outer wall

V_S_W =  -8.23   # v07/v08 West Wing South outer wall
V_S_C =  -3.70   # v05/v06 Center Recessed Courtyard South outer wall
V_S_E =  -8.34   # v03/v04 East Wing South outer wall
V_N_M =   6.73   # v09/v00 Main North Tower Drive front wall
V_N_E =  13.54   # v01/v02 East Cross-Wing North Gable outer wall

T_WALL   = 0.34
Z_PLINTH = 1.35
Z_F1     = 3.45
Z_F2     = 6.75
Z_EAVE   = 10.15

def _add_limestone_window(mb, gl, axis, coord_out, s0, s1, z0, z1, out_side="+", frosted=False):
    """Add authentic 1301 Tower Dr 1-over-1 white sash window framed by 4-sided rough-cut Indiana limestone surround."""
    sgn = 1.0 if out_side == "+" else -1.0
    c_frm = coord_out - sgn * 0.09
    c_gls = coord_out - sgn * 0.14
    fw = 0.055; fd = 0.055
    gmk = "glass_frost" if frosted else "glass"

    def bx(ca, cb, sa, sb, za, zb, mk):
        if axis == "U":
            mb.box(ca, cb, sa, sb, za, zb, mk)
        else:
            mb.box(sa, sb, ca, cb, za, zb, mk)

    # 4-sided rough-cut Indiana limestone exterior surround proud by 4.5cm (signature gsv_01..04 motif!)
    sw = 0.22; sh = 0.22
    c_s0 = coord_out + sgn * 0.004
    c_s1 = coord_out + sgn * 0.048
    bx(c_s0, c_s1, s0 - sw, s1 + sw, z0 - sh, z0 - 0.004, "limestone")       # Sill course
    bx(c_s0, c_s1, s0 - sw, s1 + sw, z1 + 0.004, z1 + sh, "limestone")       # Lintel header
    bx(c_s0, c_s1, s0 - sw, s0 - 0.004, z0 - 0.002, z1 + 0.002, "limestone") # Left quoin jamb
    bx(c_s0, c_s1, s1 + 0.004, s1 + sw, z0 - 0.002, z1 + 0.002, "limestone") # Right quoin jamb

    # White double-hung outer frame (inset 4mm clear of wall opening -> 0 SAT!)
    s0i, s1i, z0i, z1i = s0 + 0.004, s1 - 0.004, z0 + 0.004, z1 - 0.004
    bx(c_frm - fd, c_frm + fd, s0i, s1i, z0i, z0i + fw, "sash_white")
    bx(c_frm - fd, c_frm + fd, s0i, s1i, z1i - fw, z1i, "sash_white")
    bx(c_frm - fd, c_frm + fd, s0i, s0i + fw, z0i + fw + 0.002, z1i - fw - 0.002, "sash_white")
    bx(c_frm - fd, c_frm + fd, s1i - fw, s1i, z0i + fw + 0.002, z1i - fw - 0.002, "sash_white")
    # Center horizontal meeting rail (authentic 1-over-1 double-hung sash in gsv_01..04!)
    in_s0, in_s1 = s0 + fw + 0.005, s1 - fw - 0.005
    in_z0, in_z1 = z0 + fw + 0.005, z1 - fw - 0.005
    mz = 0.5 * (in_z0 + in_z1)
    bx(c_frm - 0.025, c_frm + 0.025, in_s0, in_s1, mz - 0.018, mz + 0.018, "sash_white")

    # Per-lite single-sheet outward-normal glazing quads (clear of meeting rail -> 0 blocked glazing!)
    for za, zb in [(in_z0, mz - 0.020), (mz + 0.020, in_z1)]:
        if axis == "U":
            if out_side == "-":
                gl.quad((c_gls, in_s1, za), (c_gls, in_s0, za), (c_gls, in_s0, zb), (c_gls, in_s1, zb), gmk)
            else:
                gl.quad((c_gls, in_s0, za), (c_gls, in_s1, za), (c_gls, in_s1, zb), (c_gls, in_s0, zb), gmk)
        else:
            if out_side == "-":
                gl.quad((in_s0, c_gls, za), (in_s1, c_gls, za), (in_s1, c_gls, zb), (in_s0, c_gls, zb), gmk)
            else:
                gl.quad((in_s1, c_gls, za), (in_s0, c_gls, za), (in_s0, c_gls, zb), (in_s1, c_gls, zb), gmk)

def _add_belt_courses(mb, axis, coord_out, s0, s1, skip_ranges, out_side="+"):
    """Add the 3 signature continuous horizontal pale Indiana limestone belt courses cleanly broken around windows."""
    sgn = 1.0 if out_side == "+" else -1.0
    ca = coord_out + sgn * 0.004
    cb = coord_out + sgn * 0.036
    for zb0, zb1 in [(2.28, 2.48), (5.28, 5.48), (8.38, 8.58)]:
        # Find skip intervals overlapping this belt height
        skips = sorted([(hs0 - 0.24, hs1 + 0.24) for hs0, hs1, hz0, hz1 in skip_ranges if hz0 - 0.24 <= zb1 and hz1 + 0.24 >= zb0])
        cur = s0 + 0.02
        for sa, sb in skips:
            if sa > cur + 0.04:
                if axis == "U":
                    mb.box(ca, cb, cur, min(sa, s1 - 0.02), zb0, zb1, "limestone")
                else:
                    mb.box(cur, min(sa, s1 - 0.02), ca, cb, zb0, zb1, "limestone")
            cur = max(cur, sb)
        if s1 - 0.02 > cur + 0.04:
            if axis == "U":
                mb.box(ca, cb, cur, s1 - 0.02, zb0, zb1, "limestone")
            else:
                mb.box(cur, s1 - 0.02, ca, cb, zb0, zb1, "limestone")

def _emit_3story_wall(mb, gl, axis, c_min, s0, s1, out_side, win_specs, z_plinth=Z_PLINTH, door_holes=()):
    """Build a watertight 3-story wall (coursed limestone plinth + 3 red-brick tiers + limestone windows & belt courses)."""
    coord_out = c_min + T_WALL if out_side == "+" else c_min
    # Plinth (Z = 0..z_plinth): inset split-door jambs 5mm so plinth & F1 jambs never coplanar-overlap!
    p_holes = [(a + 0.005, b - 0.005, za, min(zb, z_plinth)) for a, b, za, zb in door_holes if za < z_plinth]
    mb.wall_with_holes(axis, c_min, T_WALL, s0, s1, 0.0, z_plinth, p_holes, "limestone", "plaster", out_side=out_side, mk_jamb="stone_trim")
    # Brick upper stories split cleanly into 3 tiers so stacked windows on F1/F2/F3 NEVER collide in wall_with_holes!
    tiers = [
        (z_plinth + 0.004, Z_F1, [w for w in win_specs if w[2] < Z_F1] + [(a, b, max(za, z_plinth + 0.004), zb, False) for a, b, za, zb in door_holes if zb > z_plinth]),
        (Z_F1 + 0.004,     Z_F2, [w for w in win_specs if Z_F1 <= w[2] < Z_F2]),
        (Z_F2 + 0.004,   Z_EAVE, [w for w in win_specs if w[2] >= Z_F2]),
    ]
    all_holes = []
    for za, zb, ws in tiers:
        holes = [(w[0], w[1], w[2], w[3]) for w in ws]
        mb.wall_with_holes(axis, c_min, T_WALL, s0, s1, za, zb, holes, "brick", "plaster", out_side=out_side, mk_jamb="stone_trim")
        all_holes.extend(holes)
    for w0, w1, wz0, wz1, fr in win_specs:
        _add_limestone_window(mb, gl, axis, coord_out, w0, w1, wz0, wz1, out_side=out_side, frosted=fr)
    _add_belt_courses(mb, axis, coord_out, s0, s1, all_holes, out_side=out_side)

def build_exterior_shell(mats, col, root):
    mb = MeshBuilder("SN_Ext_Shell", mats)
    gl = MeshBuilder("SN_Ext_Glazing", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]

    # 1. NORTH MAIN FRONT FACADE (v = V_N_M = +6.73, u in [U_W..U_CE], 5 vertical bays matching gsv_01..02!)
    # Bay centers: 2 West bays (-14.0, -10.3) + 3 closely-spaced central portico bays (-4.7, -1.7, +1.3)!
    n_u_bays = [-14.0, -10.3, -4.7, -1.7, 1.3]
    n_wins = []
    for bu in n_u_bays:
        if abs(bu - (-1.7)) > 0.2:  # Center bay 1F is the grand double oak entry door!
            n_wins.append((bu - 0.56, bu + 0.56, 1.72, 3.18, False))
        n_wins.append((bu - 0.56, bu + 0.56, 4.68, 6.12, False))
        n_wins.append((bu - 0.56, bu + 0.56, 7.72, 9.18, False))
    n_doors = [(-2.65, -0.75, 1.38, 3.38)]  # Grand central double entry doorway!
    _emit_3story_wall(mb, gl, "V", V_N_M - T_WALL, U_W, U_CE, "+", n_wins, z_plinth=Z_PLINTH, door_holes=n_doors)

    # Signature 3-Bay Stone-Surrounded Recessed Entrance Portico + Concrete Stairs + Iron Railings + "1301" & "Σ Ν" Bench (gsv_01_zoom!)
    # Projecting brick & limestone portico cheeks framing the 3 central bays (u in [-6.10, +2.70], v = V_N_M..+7.35, Z = 1.35..3.95)
    for pu0, pu1 in [(-6.10, -5.65), (-3.55, -3.05), (-0.35, 0.15), (2.25, 2.70)]:
        mb.box(pu0, pu1, V_N_M + 0.004, V_N_M + 0.65, 1.35, 3.72, "brick")
    mb.box(-6.16, 2.76, V_N_M + 0.004, V_N_M + 0.72, 3.722, 3.96, "limestone")  # Portico limestone lintel frieze!
    # Double dark-oak & glass entry doors recessed at v = V_N_M - 0.16 + dark bronze transom + green "1301" plaque!
    mb.box(-2.63, -0.77, V_N_M - 0.18, V_N_M - 0.10, 3.12, 3.36, "bronze")      # Transom bar
    for du0, du1 in [(-2.60, -1.72), (-1.68, -0.80)]:
        mb.box(du0, du1, V_N_M - 0.18, V_N_M - 0.11, 1.39, 2.18, "oak_door")
        mb.box(du0, du1, V_N_M - 0.18, V_N_M - 0.11, 2.94, 3.11, "oak_door")
        mb.box(du0, du0 + 0.16, V_N_M - 0.18, V_N_M - 0.11, 2.18, 2.94, "oak_door")
        mb.box(du1 - 0.16, du1, V_N_M - 0.18, V_N_M - 0.11, 2.18, 2.94, "oak_door")
        mb.box(du0 + 0.04, du1 - 0.04, V_N_M - 0.108, V_N_M - 0.098, 1.41, 1.64, "brass")  # Brass kickplate
        gl.quad((du1 - 0.16, V_N_M - 0.145, 2.18), (du0 + 0.16, V_N_M - 0.145, 2.18),
                (du0 + 0.16, V_N_M - 0.145, 2.94), (du1 - 0.16, V_N_M - 0.145, 2.94), "glass")
    # Dark green "1301" Address Plaque strictly proud of portico lintel (8mm clear -> 0 SAT!)
    mb.box(-2.06, -1.34, V_N_M + 0.724, V_N_M + 0.750, 3.74, 3.94, "bronze")
    mb.quad((-1.36, V_N_M + 0.758, 3.75), (-2.04, V_N_M + 0.758, 3.75),
            (-2.04, V_N_M + 0.758, 3.93), (-1.36, V_N_M + 0.758, 3.93), "tex_1301", uvs=uv01)
    # Raised front porch terrace (bottom z=0.008 clear of cheek pier z=0.0 -> 0 SAT!) + 9 concrete steps + limestone cheek piers!
    mb.box(-6.35, 2.95, V_N_M + 0.004, V_N_M + 1.85, 0.008, 1.35, "concrete")
    for st in range(9):
        zt = 1.35 - (st + 1) * 0.145
        va = V_N_M + 1.85 + st * 0.34
        mb.box(-3.15, -0.25, va, va + 0.34, 0.008, max(0.068, zt), "concrete")
    # Rough-cut Indiana limestone cheek piers flanking the stairs & terrace corners (gsv_01_zoom!)
    for pu0, pu1 in [(-6.45, -5.85), (-3.70, -3.16), (-0.24, 0.30), (2.45, 3.05)]:
        mb.box(pu0, pu1, V_N_M + 1.35, V_N_M + 2.05, 0.0, 2.25, "limestone")
        mb.box(pu0 - 0.05, pu1 + 0.05, V_N_M + 1.30, V_N_M + 2.10, 2.252, 2.35, "stone_trim")
    # Sloped black wrought-iron center & side stair handrails + porch terrace guardrails!
    for ru in (-3.12, -1.70, -0.28):
        mb.cyl_axis((ru, V_N_M + 1.85, 2.22), (ru, V_N_M + 4.85, 0.92), 0.022, "iron", segs=8)
        for pv, pz in [(V_N_M + 1.95, 1.35), (V_N_M + 3.35, 0.75), (V_N_M + 4.75, 0.10)]:
            mb.cyl_z(ru, pv, pz, pz + 0.86, 0.016, 0.016, segs=8, mk="iron")
    for ga, gb in [(-5.84, -3.71), (0.31, 2.44)]:
        mb.box(ga, gb, V_N_M + 1.72, V_N_M + 1.78, 2.12, 2.16, "iron")
        n_bal = 8
        for k in range(n_bal):
            bu = ga + (gb - ga) * (k + 0.5) / n_bal
            mb.cyl_z(bu, V_N_M + 1.75, 1.352, 2.12, 0.010, 0.010, segs=6, mk="iron")
    # Iconic Black & Gold "Σ Ν" Wooden Porch Bench tucked on right portico bay (gsv_01_zoom!)
    mb.box(-5.60, -3.72, V_N_M + 0.78, V_N_M + 1.38, 1.78, 1.84, "iron")
    for lu in (-5.50, -4.66, -3.82):
        mb.box(lu - 0.04, lu + 0.04, V_N_M + 0.82, V_N_M + 1.34, 1.352, 1.78, "iron")
    mb.box(-5.58, -3.74, V_N_M + 0.78, V_N_M + 0.88, 1.842, 2.58, "black_mat")
    mb.quad((-3.76, V_N_M + 0.886, 1.86), (-5.56, V_N_M + 0.886, 1.86),
            (-5.56, V_N_M + 0.886, 2.56), (-3.76, V_N_M + 0.886, 2.56), "tex_bench", uvs=uv01)
    # Carved "Σ Ν / 1891 • 1990" Limestone Cornerstone Plaque at NW Corner (gsv_01 & gsv_04!)
    mb.box(-16.10, -15.30, V_N_M + 0.004, V_N_M + 0.048, 1.48, 2.12, "stone_trim")
    mb.quad((-15.32, V_N_M + 0.052, 1.50), (-16.08, V_N_M + 0.052, 1.50),
            (-16.08, V_N_M + 0.052, 2.10), (-15.32, V_N_M + 0.052, 2.10), "tex_corner", uvs=uv01)

    # 2. EAST CROSS-WING NORTH GABLE FACADE (v = V_N_E = +13.54, u in [U_CE..U_E], 2 symmetrical columns x 3 floors!)
    ne_wins = []
    for bu in (6.75, 11.85):
        ne_wins.append((bu - 0.58, bu + 0.58, 1.72, 3.18, False))
        ne_wins.append((bu - 0.58, bu + 0.58, 4.68, 6.12, False))
        ne_wins.append((bu - 0.58, bu + 0.58, 7.72, 9.18, False))
    _emit_3story_wall(mb, gl, "V", V_N_E - T_WALL, U_CE, U_E, "+", ne_wins, z_plinth=Z_PLINTH)
    # East Cross-Wing West Return Wall (u = U_CE, v in [V_N_M + 0.006..V_N_E - T_WALL - 0.006]) w/ 2 stacked windows!
    ew_ret_wins = [(10.10 - 0.52, 10.10 + 0.52, 4.68, 6.12, False), (10.10 - 0.52, 10.10 + 0.52, 7.72, 9.18, False)]
    _emit_3story_wall(mb, gl, "U", U_CE, V_N_M + 0.006, V_N_E - T_WALL - 0.006, "-", ew_ret_wins, z_plinth=Z_PLINTH)

    # 3. EAST LONG SIDE FACADE (u = U_E = +14.30, v in [V_S_E..V_N_E - T_WALL - 0.006], 4 bays matching gsv_03!)
    e_v_bays = [10.20, 5.20, 0.20, -4.80]
    e_wins = []
    for idx_b, bv in enumerate(e_v_bays):
        if idx_b != 1:  # Bay 1 1F has rear service door
            e_wins.append((bv - 0.56, bv + 0.56, 1.72, 3.18, False))
        # Bay 2 on 2F (v = +0.20) is F2 Communal Bathroom Frosted Privacy Window!
        e_wins.append((bv - 0.56, bv + 0.56, 4.68, 6.12, (idx_b == 2)))
        e_wins.append((bv - 0.56, bv + 0.56, 7.72, 9.18, (idx_b == 2)))
    e_doors = [(4.60, 5.80, 0.128, 2.38)]
    _emit_3story_wall(mb, gl, "U", U_E - T_WALL, V_S_E, V_N_E - T_WALL - 0.006, "+", e_wins, z_plinth=Z_PLINTH, door_holes=e_doors)
    # East service oak door & sculpted brushed-stainless commercial kitchen exhaust louver hood w/ wall collar (gsv_03!)
    mb.box(U_E - 0.18, U_E - 0.11, 4.62, 5.78, 0.13, 2.36, "oak_door")
    mb.box(U_E + 0.004, U_E + 0.075, 7.16, 8.04, 3.01, 3.89, "stainless")             # Wall flange collar
    mb.cyl_axis((U_E + 0.076, 7.60, 3.45), (U_E + 0.36, 7.60, 3.45), 0.35, "stainless", segs=18)
    mb.cyl_axis((U_E + 0.362, 7.60, 3.45), (U_E + 0.56, 7.60, 3.45), 0.30, "stainless", segs=18)
    mb.box(U_E + 0.50, U_E + 0.68, 7.26, 7.94, 3.68, 3.76, "stainless")               # Rain cowl hood top
    mb.box(U_E + 0.556, U_E + 0.576, 7.34, 7.86, 3.20, 3.67, "black_mat")             # Dark recessed exhaust plenum
    for lz in (3.24, 3.34, 3.44, 3.54, 3.64):                                         # 5 crisp angled stainless louver blades
        mb.box(U_E + 0.578, U_E + 0.635, 7.32, 7.88, lz, lz + 0.036, "stainless")

    # 4. WEST SIDE ELEVATION (u = U_W = -16.41, v in [V_S_W..V_N_M - T_WALL - 0.006], 2 bays + WHITE OCTAGONAL BAY WINDOW! gsv_04!)
    w_v_bays = [3.20, -3.80]
    w_wins = []
    for bv in w_v_bays:
        w_wins.append((bv - 0.56, bv + 0.56, 4.68, 6.12, False))
        w_wins.append((bv - 0.56, bv + 0.56, 7.72, 9.18, False))
    # 1F West: North bay regular window + Center-South White Octagonal Bay opening (v = -2.20..+0.40, Z = 1.68..3.25)
    w_wins.append((3.20 - 0.56, 3.20 + 0.56, 1.72, 3.18, False))
    w_doors = [(-2.20, 0.40, 1.86, 3.25)]  # Cutout into cantilevered West white bay window (clear of z_plinth=1.85!)
    _emit_3story_wall(mb, gl, "U", U_W, V_S_W, V_N_M - T_WALL - 0.006, "-", w_wins, z_plinth=1.85, door_holes=w_doors)
    # Iconic Projecting White-Painted Cantilevered Octagonal Bay Window on West Elevation (gsv_04 & Fall 2019 photo!)
    mb.box(U_W - 0.88, U_W - 0.005, -2.28, 0.48, 1.48, 1.72, "white_trim")   # Molded cantilevered base apron
    mb.box(U_W - 0.92, U_W - 0.005, -2.32, 0.52, 3.24, 3.48, "white_trim")   # Molded top cornice + mini rooflet
    mb.box(U_W - 0.86, U_W - 0.005, -2.26, 0.46, 3.482, 3.74, "slate")       # Bay roof cap
    # Front West face & N/S cheeks of bay window with crisp white mullions & single-sheet glass!
    mb.box(U_W - 0.86, U_W - 0.72, -2.26, -1.96, 1.722, 3.238, "white_trim")
    mb.box(U_W - 0.86, U_W - 0.72,  0.16,  0.46, 1.722, 3.238, "white_trim")
    for mu in (-1.30, -0.50):
        mb.box(U_W - 0.84, U_W - 0.74, mu - 0.04, mu + 0.04, 1.722, 3.238, "white_trim")
    for sa, sb in [(-1.95, -1.345), (-1.255, -0.545), (-0.455, 0.155)]:
        gl.quad((U_W - 0.79, sb, 1.74), (U_W - 0.79, sa, 1.74), (U_W - 0.79, sa, 3.22), (U_W - 0.79, sb, 3.22), "glass")
    mb.box(U_W - 0.72, U_W - 0.005, -2.26, -2.14, 1.722, 3.238, "white_trim")
    mb.box(U_W - 0.72, U_W - 0.005,  0.34,  0.46, 1.722, 3.238, "white_trim")

    # 5. SOUTH REAR ELEVATION (H-shaped recessed courtyard: West Wing S, Center S, East Wing S + inner courtyard returns!)
    # West Wing South wall (v = V_S_W, u in [U_W + T_WALL + 0.006 .. U_CW])
    sw_wins = []
    for bu in (-13.6, -9.2):
        for za, zb in [(1.72, 3.18), (4.68, 6.12), (7.72, 9.18)]:
            sw_wins.append((bu - 0.56, bu + 0.56, za, zb, False))
    _emit_3story_wall(mb, gl, "V", V_S_W, U_W + T_WALL + 0.006, U_CW, "-", sw_wins, z_plinth=Z_PLINTH)
    # Center Recessed Courtyard South wall (v = V_S_C = -3.70, u in [U_CW + 0.006 .. U_CE - 0.006]) w/ glazed patio doors + tall Pin Room windows!
    sc_wins = []
    for bu in (-4.4, -1.1, 2.2):
        for za, zb in [(4.68, 6.12), (7.72, 9.18)]:
            sc_wins.append((bu - 0.58, bu + 0.58, za, zb, False))
    sc_wins.append((-4.4 - 0.65, -4.4 + 0.65, 1.55, 3.20, False))
    sc_wins.append(( 2.2 - 0.65,  2.2 + 0.65, 1.55, 3.20, False))
    sc_doors = [(-2.05, -0.15, 0.85, 3.15)]  # Rear courtyard glass patio doors!
    _emit_3story_wall(mb, gl, "V", V_S_C, U_CW + 0.006, U_CE - 0.006, "-", sc_wins, z_plinth=Z_PLINTH, door_holes=sc_doors)
    # Rear glazed double patio door
    for du0, du1 in [(-2.02, -1.12), (-1.08, -0.18)]:
        mb.box(du0, du1, V_S_C + 0.11, V_S_C + 0.18, 0.86, 1.45, "oak_door")
        mb.box(du0, du0 + 0.14, V_S_C + 0.11, V_S_C + 0.18, 1.45, 3.13, "oak_door")
        mb.box(du1 - 0.14, du1, V_S_C + 0.11, V_S_C + 0.18, 1.45, 3.13, "oak_door")
        mb.box(du0 + 0.14, du1 - 0.14, V_S_C + 0.11, V_S_C + 0.18, 2.98, 3.13, "oak_door")
        gl.quad((du0 + 0.14, V_S_C + 0.145, 1.45), (du1 - 0.14, V_S_C + 0.145, 1.45),
                (du1 - 0.14, V_S_C + 0.145, 2.98), (du0 + 0.14, V_S_C + 0.145, 2.98), "glass")
    # East Wing South wall (v = V_S_E, u in [U_CE .. U_E - T_WALL - 0.006])
    se_wins = []
    for bu in (6.8, 11.4):
        for za, zb in [(1.72, 3.18), (4.68, 6.12), (7.72, 9.18)]:
            se_wins.append((bu - 0.56, bu + 0.56, za, zb, False))
    _emit_3story_wall(mb, gl, "V", V_S_E, U_CE, U_E - T_WALL - 0.006, "-", se_wins, z_plinth=Z_PLINTH)
    # Courtyard inner return walls (West return u = U_CW, East return u = U_CE, v in [-8.22..-3.71])
    _emit_3story_wall(mb, gl, "U", U_CW - T_WALL, V_S_W + T_WALL + 0.006, V_S_C - 0.006, "+", [], z_plinth=Z_PLINTH)
    _emit_3story_wall(mb, gl, "U", U_CE, V_S_E + T_WALL + 0.006, V_S_C - 0.006, "-", [], z_plinth=Z_PLINTH)

    # 6. VERTICAL WHITE RAINWATER DOWNSPOUTS matching gsv_01..04!
    for du in (-12.2, -7.2, -3.2, -0.2, 4.10):
        mb.cyl_z(du, V_N_M + 0.08, 0.05, Z_EAVE - 0.05, 0.048, 0.048, segs=10, mk="white_trim")
    for dv in (7.8, 2.6, -2.4, -7.8):
        mb.cyl_z(U_E + 0.08, dv, 0.05, Z_EAVE - 0.05, 0.048, 0.048, segs=10, mk="white_trim")
    for dv in (5.8, -5.6):
        mb.cyl_z(U_W - 0.08, dv, 0.05, Z_EAVE - 0.05, 0.048, 0.048, segs=10, mk="white_trim")

    return mb.to_object(col, root, recalc=False), gl.to_object(col, root, recalc=False)
