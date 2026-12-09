import math
from kdr_common import MeshBuilder, RING_UV, add_area_light
from kdr_exterior_shell import (
    U_W_MAIN, U_W_END, U_E, V_S_MAIN, V_N_MAIN,
    U_NW0, U_NW1, V_NW1, U_SW0, U_SW1, V_SW0, T_WALL, Z_F1, Z_F2,
)
from kdr_interior_f1 import add_curved_chair, add_open_laptop

def _add_bed(mb, cu, cv, z0, yaw_deg=0.0, quilt_mk="fabric_blue", bunk=False):
    """Grounded solid-oak fraternity bed (single or double bunk) with mattress, pillows & folded quilt."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mk):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mk)
    # 4 sturdy grounded oak corner posts (x in [-0.50, +0.50], y in [-1.02, +1.02])
    h_post = 1.98 if bunk else 0.96
    for lx in (-0.48, 0.48):
        for ly in (-0.98, 0.98):
            rbox(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, 0.0, h_post, "oak_trim")
    levels = [0.34, 1.38] if bunk else [0.34]
    for zb in levels:
        rbox(-0.46, 0.46, -0.96, 0.96, zb, zb + 0.09, "oak_trim")         # Bed frame rail
        rbox(-0.44, 0.44, -0.94, 0.94, zb + 0.092, zb + 0.28, "linen")    # Mattress
        rbox(-0.445, 0.445, -0.945, 0.36, zb + 0.282, zb + 0.34, quilt_mk)# Folded KDR quilt
        # Soft beveled bolster + pillow cushion
        rbox(-0.34, 0.34, 0.50, 0.88, zb + 0.282, zb + 0.36, "linen")
        rbox(-0.30, 0.30, 0.54, 0.84, zb + 0.362, zb + 0.41, "linen")
    # Headboard panel (strictly clear of frame rail at y=0.96 -> 0.964..1.015!)
    rbox(-0.44, 0.44, 0.964, 1.015, 0.34, h_post - 0.04, "oak_trim")
    if bunk:
        # Safety rail + ladder rungs on +X side
        rbox(-0.44, 0.44, -0.60, 0.60, 1.78, 1.84, "oak_trim")
        for rz in (0.42, 0.72, 1.02, 1.32):
            rbox(0.45, 0.51, -0.42, -0.05, rz, rz + 0.04, "oak_trim")

def _add_study_desk(mb, cu, cv, z0, yaw_deg=0.0):
    """Articulated solid-oak fraternity study desk with drawer pedestal, brass pulls, open laptop & swivel chair."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mk):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mk)
    # Desktop (1.28m W x 0.64m D at z=0.72..0.77)
    rbox(-0.64, 0.64, -0.32, 0.32, 0.72, 0.77, "walnut")
    # Left grounded panel leg + Right 3-drawer pedestal w/ recessed toe-kick & brass pulls!
    rbox(-0.60, -0.54, -0.28, 0.28, 0.0, 0.72, "walnut")
    rbox( 0.16,  0.60, -0.28, 0.28, 0.06, 0.72, "walnut")
    rbox( 0.18,  0.58, -0.24, 0.26, 0.0, 0.06, "black_mat")  # Toe-kick
    for dz in (0.14, 0.34, 0.54):
        rbox(0.20, 0.56, -0.302, -0.286, dz, dz + 0.14, "oak_trim")
        rbox(0.32, 0.44, -0.320, -0.304, dz + 0.055, dz + 0.082, "brass")
    # Open angled laptop + swivel ergonomic chair facing desk (+Y local -> chair at -Y local)
    p_lap = (cu - 0.14 * ca - 0.02 * sa, cv - 0.14 * sa + 0.02 * ca)
    add_open_laptop(mb, p_lap[0], p_lap[1], z0 + 0.772, yaw_deg=yaw_deg)
    p_ch = (cu - 0.16 * ca + 0.56 * sa, cv - 0.16 * sa - 0.56 * ca)
    add_curved_chair(mb, p_ch[0], p_ch[1], z0, yaw_deg=yaw_deg, seat_mk="fabric_blue", back_mk="black_mat", leg_mk="chrome", swivel=True)

def _add_toilet(mb, cu, cv, z0, yaw_deg=0.0):
    """Sculpted multi-part vitreous-china commercial toilet (flanged base, narrow waist, elongated oval recessed bowl, seat ring & Sloan flushometer!)."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def pt2(lx, ly):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    def pt3(lx, ly, lz):
        u, v = pt2(lx, ly)
        return (u, v, z0 + lz)
    def oval_pts(cy_off, rx, ry, n=16):
        return [pt2(rx * math.cos(2 * math.pi * k / n), cy_off + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
    # 1. Elongated flanged floor base + narrow sculpted pedestal waist + flared rear shroud
    mb.prism_uv(oval_pts(0.02, 0.135, 0.22, 16), z0, z0 + 0.055, "porcelain")
    mb.prism_uv(oval_pts(0.00, 0.095, 0.155, 14), z0 + 0.057, z0 + 0.235, "porcelain")
    mb.prism_uv(oval_pts(-0.14, 0.145, 0.12, 14), z0 + 0.242, z0 + 0.39, "porcelain")
    # 2. Elongated oval outer bowl shell + lowered recessed inner water-well (true 3D hollow rim!)
    mb.prism_uv(oval_pts(0.07, 0.178, 0.245, 18), z0 + 0.237, z0 + 0.335, "porcelain")
    # Ring rim (8-segment hollow oval lip from z=0.337..0.392)
    n_r = 16
    for k in range(n_r):
        a0, a1 = 2 * math.pi * k / n_r, 2 * math.pi * (k + 1) / n_r
        o0 = pt2(0.185 * math.cos(a0), 0.08 + 0.255 * math.sin(a0))
        o1 = pt2(0.185 * math.cos(a1), 0.08 + 0.255 * math.sin(a1))
        i0 = pt2(0.125 * math.cos(a0), 0.08 + 0.185 * math.sin(a0))
        i1 = pt2(0.125 * math.cos(a1), 0.08 + 0.185 * math.sin(a1))
        mb.prism_uv([o0, o1, i1, i0], z0 + 0.337, z0 + 0.392, "porcelain")
        # Contoured open-front toilet seat ring (skip front 2 segments at +Y!)
        if not (3 <= k <= 4):
            mb.prism_uv([o0, o1, i1, i0], z0 + 0.395, z0 + 0.422, "porcelain")
    # Recessed dark-blue water surface inside bowl
    mb.prism_uv(oval_pts(0.08, 0.11, 0.155, 14), z0 + 0.336, z0 + 0.342, "glass")
    # 3. Chrome Sloan flushometer: wall escutcheon, vertical vacuum-breaker tailpiece, valve head & angled lever handle!
    mb.cyl_z(*pt2(0.0, -0.22), z0 + 0.38, z0 + 0.74, 0.020, 0.020, segs=10, mk="chrome")
    mb.cyl_z(*pt2(0.0, -0.22), z0 + 0.742, z0 + 0.86, 0.044, 0.044, segs=12, mk="chrome")
    mb.cyl_axis(pt3(0.0, -0.22, 0.80), pt3(0.0, -0.36, 0.80), 0.024, "chrome", segs=10)
    mb.cyl_axis(pt3(0.0, -0.35, 0.80), pt3(0.0, -0.37, 0.80), 0.052, "chrome", segs=12)
    mb.cyl_axis(pt3(0.04, -0.22, 0.79), pt3(0.16, -0.18, 0.78), 0.011, "chrome", segs=8)

def build_interior_upper(mats, col, root):
    mb = MeshBuilder("KDR_Int_Upper_Arch", mats)
    pr = MeshBuilder("KDR_Int_Upper_Props", mats)

    Z2 = 3.60
    Z2_C = 6.84
    Z3 = 6.96

    # 1. LEVEL 2 CONTINUOUS SEALED FLOOR FINISH (strictly-convex SW & NW turret polygons -> ZERO slits, ZERO SAT!)
    SW_TURRET_MID = [(-5.10, -8.14), (-6.22, -7.42), (-6.15, -5.50), (-5.38, -4.86), (-4.884, -4.86), (-4.884, -8.14)]
    NW_TURRET_MID = [(-5.48,  6.56), (-6.32,  7.44), (-6.28,  9.24), (-5.11,  9.98), (-4.884,  9.98), (-4.884,  6.56)]
    mb.box(-5.35, U_E - 0.08, -4.85,  6.55, 3.592, 3.604, "oak_floor")
    mb.box(-4.88, U_E - 0.08,  6.556, V_N_MAIN - 0.08, 3.592, 3.604, "oak_floor")
    mb.box(-4.88, 1.15, V_S_MAIN + 0.08, -4.856, 3.592, 3.604, "oak_floor")
    mb.box( 4.25, U_E - 0.08, V_S_MAIN + 0.08, -4.856, 3.592, 3.604, "oak_floor")
    mb.box(1.156, 4.244, V_S_MAIN + 0.08, -8.65, 3.592, 3.604, "oak_floor")
    mb.box(U_NW0 + 0.08, U_NW1 - 0.08, V_N_MAIN - 0.074, V_NW1 - 0.08, 3.592, 3.604, "oak_floor")
    mb.box(U_SW0 + 0.08, U_SW1 - 0.08, V_SW0 + 0.08, V_S_MAIN + 0.074, 3.592, 3.604, "oak_floor")
    mb.prism_uv(SW_TURRET_MID, 3.592, 3.604, "oak_floor")
    mb.prism_uv(NW_TURRET_MID, 3.592, 3.604, "oak_floor")
    # F2 Communal Bathroom ceramic floor tile!
    mb.box(1.29, U_E - 0.35, 0.90, 5.71, 3.605, 3.618, "bath_floor")

    # LEVEL 2 SEALED CEILING / LEVEL 3 COLD DORM FLOOR SLAB (seamless NW & SW Turret ceilings -> ZERO dark gaps!)
    mb.box(-5.35, U_E - 0.35, -4.85,  6.55, 6.84, 6.944, "ceiling")
    mb.box(-4.88, U_E - 0.35,  6.556, V_N_MAIN - 0.35, 6.84, 6.944, "ceiling")
    mb.box(-4.88, 1.25, V_S_MAIN + 0.35, -4.856, 6.84, 6.944, "ceiling")
    mb.box( 3.60, U_E - 0.35, V_S_MAIN + 0.35, -4.856, 6.84, 6.944, "ceiling")
    mb.box(1.256, 3.594, V_S_MAIN + 0.35, -8.45, 6.84, 6.944, "ceiling")
    mb.prism_uv(SW_TURRET_MID, 6.84, 6.944, "ceiling")
    mb.prism_uv(NW_TURRET_MID, 6.84, 6.944, "ceiling")
    # ALL 4 watertight plaster miter corner pilasters inside F2 NW & SW Turrets (ZERO raw exterior stone or gaps!)
    for ua, ub, va, vb in [
        (-5.50, -5.195,  6.524,  6.78), (-6.34, -6.12,  7.35,  7.63),
        (-6.32, -6.08,  9.03,  9.34), (-5.14, -4.85,  9.80, 10.12),
        (-5.12, -4.85, -8.30, -7.99), (-6.24, -6.01, -7.54, -7.22),
        (-6.18, -5.94, -5.69, -5.41), (-5.42, -5.20, -5.01, -4.74),
    ]:
        mb.box(ua, ub, va, vb, 3.608, 6.835, "plaster")
    # Oak floor top on Level 3 Cold Dorm
    mb.box(U_W_MAIN + 0.45, U_E - 0.45, -5.45, V_N_MAIN - 0.45, 6.948, 6.964, "oak_floor")

    # 2. LEVEL 2 CENTRAL CORRIDOR & ROOM PARTITIONS (ZERO seams, framed walnut doorways!)
    # West corridor wall (u = -0.70, v = -4.90..+11.15) w/ 3 suite doorways
    mb.wall_with_holes("U", -0.78, 0.14, -4.90, V_N_MAIN - 0.34, Z2 + 0.006, Z2_C,
                       [(-3.45, -2.50, Z2 + 0.006, Z2 + 2.18), (1.30, 2.25, Z2 + 0.006, Z2 + 2.18), (7.40, 8.35, Z2 + 0.006, Z2 + 2.18)],
                       "plaster", "plaster", mk_jamb="oak_trim")
    # East corridor wall (u = +1.15, v = -4.90..+11.15) w/ SE suite, Communal Bath & NE suite doors!
    mb.wall_with_holes("U", 1.15, 0.14, -4.90, V_N_MAIN - 0.34, Z2 + 0.006, Z2_C,
                       [(-3.45, -2.50, Z2 + 0.006, Z2 + 2.18), (1.40, 2.35, Z2 + 0.006, Z2 + 2.18), (7.40, 8.35, Z2 + 0.006, Z2 + 2.18)],
                       "plaster", "plaster", mk_jamb="oak_trim")
    # Cross dividers on West side (v = +0.40, +5.80) and East side (v = +0.85, +5.75)
    mb.wall_with_holes("V",  0.40, 0.14, U_W_MAIN + 0.34, -0.782, Z2 + 0.006, Z2_C, [], "plaster", "plaster")
    mb.wall_with_holes("V",  5.80, 0.14, U_W_MAIN + 0.34, -0.782, Z2 + 0.006, Z2_C, [], "plaster", "plaster")
    mb.wall_with_holes("V",  0.80, 0.14, 1.292, U_E - 0.34, Z2 + 0.006, Z2_C, [], "plaster", "subway_tile", out_side="-")
    mb.wall_with_holes("V",  5.72, 0.14, 1.292, U_E - 0.34, Z2 + 0.006, Z2_C, [], "subway_tile", "plaster", out_side="-")
    # Staircase landing safety balustrade on F2 (along v = -5.05, u = 1.15..4.25)
    mb.box(1.15, 4.25, -5.12, -5.02, Z2 + 0.92, Z2 + 0.98, "walnut")
    for bu in [1.20, 1.65, 2.10, 2.55, 3.00, 3.45, 3.90, 4.20]:
        mb.cyl_z(bu, -5.07, Z2 + 0.006, Z2 + 0.92, 0.024, 0.024, segs=8, mk="walnut")

    # 3. F2 FOUR FURNISHED TWO-BROTHER RESIDENTIAL STUDY SUITES!
    # Suite 1: NW Turret Study Bedroom (u in [-6.1..-0.8], v in [+5.95..+11.1])
    _add_bed(pr, -4.05,  9.95, Z2 + 0.006, yaw_deg=90.0, quilt_mk="fabric_blue")
    _add_bed(pr, -2.10,  9.95, Z2 + 0.006, yaw_deg=180.0, quilt_mk="fabric_org")
    _add_study_desk(pr, -4.45, 6.75, Z2 + 0.006, yaw_deg=0.0)
    pr.box(-4.20, -2.75, 7.50, 8.80, Z2 + 0.008, Z2 + 0.018, "rug_persian")
    pr.box(-1.55, -0.82, 8.95, 10.65, Z2 + 0.006, Z2 + 2.05, "walnut")  # Oak wardrobe
    pr.art_panel(-0.84, -0.79, 6.80, 7.90, Z2 + 1.35, Z2 + 2.15, "W", "tex_purdue", "walnut")
    pr.art_panel(-3.65, -2.45, V_N_MAIN - 0.38, V_N_MAIN - 0.34, Z2 + 1.40, Z2 + 2.25, "S", "tex_crest", "walnut")

    # Suite 2: West Center Study Bedroom (u in [-5.15..-0.8], v in [+0.55..+5.75])
    _add_bed(pr, -3.95, 4.65, Z2 + 0.006, yaw_deg=90.0, quilt_mk="fabric_blue")
    _add_bed(pr, -3.95, 1.65, Z2 + 0.006, yaw_deg=90.0, quilt_mk="fabric_org")
    _add_study_desk(pr, -1.65, 4.95, Z2 + 0.006, yaw_deg=-90.0)
    pr.box(-4.20, -1.70, 2.20, 4.00, Z2 + 0.006, Z2 + 0.018, "rug_persian")
    pr.art_panel(-0.84, -0.79, 2.65, 3.85, Z2 + 1.35, Z2 + 2.25, "W", "tex_crest", "walnut")

    # Suite 3: West South Bedroom (u in [-5.15..-0.8], v in [-4.85..+0.35])
    _add_bed(pr, -3.95, -0.75, Z2 + 0.006, yaw_deg=90.0, quilt_mk="fabric_blue")
    _add_study_desk(pr, -2.85, -4.25, Z2 + 0.006, yaw_deg=180.0)
    pr.box(-1.55, -0.82, -1.80, -0.20, Z2 + 0.006, Z2 + 2.05, "walnut")

    # Suite 4: East NE Bedroom (u in [+1.3..+6.0], v in [+5.90..+11.1])
    _add_bed(pr, 4.85, 9.95, Z2 + 0.006, yaw_deg=-90.0, quilt_mk="fabric_org")
    _add_study_desk(pr, 4.20, 6.45, Z2 + 0.006, yaw_deg=0.0)
    pr.box(1.34, 2.05, 9.10, 10.75, Z2 + 0.006, Z2 + 2.05, "walnut")
    pr.art_panel(1.30, 1.35, 6.60, 7.80, Z2 + 1.35, Z2 + 2.15, "E", "tex_purdue", "walnut")

    # Suite 5: East SE Bedroom (u in [+1.3..+6.0], v in [-4.85..+0.75])
    _add_bed(pr, 4.85, -0.55, Z2 + 0.006, yaw_deg=-90.0, quilt_mk="fabric_blue")
    _add_study_desk(pr, 3.60, -4.25, Z2 + 0.006, yaw_deg=180.0)

    # Continuous 12cm dark-oak baseboards across F2 bedrooms & hallway
    for ua, ub, va, vb in [
        (-5.20, -0.785, 5.942, 5.965), (-0.805, -0.782, 5.96, 7.39), (-0.805, -0.782, 8.36, 11.14),
        (-5.20, -0.785, 0.542, 0.565), (-5.20, -0.785, 5.775, 5.798), (-0.805, -0.782, 0.56, 1.29), (-0.805, -0.782, 2.26, 5.79),
        (-5.20, -4.88, 11.135, 11.158), (-4.88, -0.80, 11.135, 11.158),
    ]:
        mb.box(ua, ub, va, vb, Z2 + 0.006, Z2 + 0.125, "walnut")

    # 4. NORTH WING EXECUTIVE CHAPTER OFFICE (u in [-2.2..+3.8], v in [+11.5..+13.25], 4-pane ribbon window!)
    # Clean warm interior plaster liner on South wall (stepped STRICTLY inside North Wing roof slopes -> ZERO roof pokes!)
    mb.box(-2.10, -1.506, V_N_MAIN + 0.004, V_N_MAIN + 0.028, Z2 + 0.006, Z2 + 1.15, "plaster")
    mb.box(-1.50, -0.46,  V_N_MAIN + 0.004, V_N_MAIN + 0.028, Z2 + 0.006, Z2 + 2.00, "plaster")
    mb.box( 0.96,  2.85,  V_N_MAIN + 0.004, V_N_MAIN + 0.028, Z2 + 0.006, Z2 + 2.00, "plaster")
    mb.box( 2.856, 3.60,  V_N_MAIN + 0.004, V_N_MAIN + 0.028, Z2 + 0.006, Z2 + 1.15, "plaster")
    mb.box(-0.46,  0.96,  V_N_MAIN + 0.004, V_N_MAIN + 0.028, Z2 + 2.285, Z2 + 3.10, "plaster")
    mb.box(-2.10, -0.46,  V_N_MAIN + 0.029, V_N_MAIN + 0.048, Z2 + 0.006, Z2 + 0.125, "walnut")
    mb.box( 0.96,  3.60,  V_N_MAIN + 0.029, V_N_MAIN + 0.048, Z2 + 0.006, Z2 + 0.125, "walnut")
    pr.box(-0.75, 2.35, 11.75, 13.05, Z2 + 0.008, Z2 + 0.018, "rug_persian")
    _add_study_desk(pr, 0.85, 12.40, Z2 + 0.020, yaw_deg=180.0)
    # Brass banker desk lamp on Executive desk
    pr.cyl_z(0.32, 12.50, Z2 + 0.792, Z2 + 1.08, 0.015, 0.015, segs=8, mk="brass")
    pr.cyl_axis((0.20, 12.50, Z2 + 1.11), (0.44, 12.50, Z2 + 1.11), 0.055, "banker_grn", segs=12)
    add_curved_chair(pr, -1.15, 12.40, Z2 + 0.008, yaw_deg=-90.0, seat_mk="leather", back_mk="walnut", leg_mk="walnut")
    add_curved_chair(pr,  2.20, 12.40, Z2 + 0.008, yaw_deg=90.0, seat_mk="leather", back_mk="walnut", leg_mk="walnut")
    # Crest art & Purdue print cleanly on interior South wall (ZERO North Wing roof pokethrough!)
    pr.art_panel( 1.32,  2.28, V_N_MAIN + 0.032, V_N_MAIN + 0.068, Z2 + 1.15, Z2 + 1.98, "N", "tex_crest", "walnut")
    pr.art_panel(-1.45, -0.60, V_N_MAIN + 0.032, V_N_MAIN + 0.068, Z2 + 1.15, Z2 + 1.90, "N", "tex_purdue", "walnut")

    # 5. MUSEUM-GRADE F2 TILED COMMUNAL FRATERNITY BATHROOM (u in [+1.29..+6.03], v in [+0.95..+5.71], Frosted Window on East!)
    # 4-Wall Crisp White Subway-Tile Wainscot + Charcoal Bullnose Cap (clear of entry door v=1.40..2.35!)
    mb.box(1.294, 1.32, 2.38, 5.71, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(1.294, 1.33, 2.38, 5.71, Z2 + 1.652, Z2 + 1.71, "black_mat")
    mb.box(1.294, 1.32, 0.95, 1.38, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(1.294, 1.33, 0.95, 1.38, Z2 + 1.652, Z2 + 1.71, "black_mat")
    mb.box(5.98, 6.03, 0.95, 2.55, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(5.98, 6.03, 4.05, 5.71, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(5.98, 6.03, 2.55, 4.05, Z2 + 0.02, 4.92, "subway_tile")
    # Framed ajar solid-oak bathroom privacy door hinged on South jamb (u=1.29, v=1.42) swinging inward clear of stalls!
    bd_ang = math.radians(-18.0)
    bd_len = 0.86
    bp0 = (1.30, 1.42); bp1 = (1.30 + bd_len * math.cos(bd_ang), 1.42 + bd_len * math.sin(bd_ang))
    pr.prism_uv([bp0, bp1, (bp1[0] - 0.04 * math.sin(bd_ang), bp1[1] + 0.04 * math.cos(bd_ang)),
                 (bp0[0] - 0.04 * math.sin(bd_ang), bp0[1] + 0.04 * math.cos(bd_ang))], Z2 + 0.02, Z2 + 2.16, "oak_door")
    pr.cyl_axis((1.30 + 0.74 * math.cos(bd_ang), 1.42 + 0.74 * math.sin(bd_ang) + 0.05, Z2 + 0.98),
                (1.30 + 0.82 * math.cos(bd_ang), 1.42 + 0.82 * math.sin(bd_ang) + 0.05, Z2 + 0.98), 0.014, "brass", segs=8)
    # Articulated 3-Sink Oak Vanity w/ TRUE 3D RECESSED HOLLOW PORCELAIN BOWLS, CURVED GOOSENECK FAUCETS & SOAP PUMPS!
    pr.box(1.34, 1.96, 2.65, 5.45, Z2 + 0.12, Z2 + 0.71, "walnut")
    pr.box(1.34, 1.50, 2.65, 5.45, Z2 + 0.712, Z2 + 0.84, "walnut")
    pr.box(1.90, 1.96, 2.65, 5.45, Z2 + 0.712, Z2 + 0.84, "walnut")
    pr.box(1.36, 1.88, 2.68, 5.42, Z2 + 0.02, Z2 + 0.118, "black_mat")   # Recessed dark toe-kick!
    # Cutout granite countertop (back rail, front rail & 4 divider decks leaving 3 real hollow sink openings!)
    pr.box(1.33, 1.52, 2.62, 5.48, Z2 + 0.842, Z2 + 0.89, "granite")
    pr.box(1.90, 2.00, 2.62, 5.48, Z2 + 0.842, Z2 + 0.89, "granite")
    for va_g, vb_g in [(2.62, 2.91), (3.39, 3.81), (4.29, 4.71), (5.19, 5.48)]:
        pr.box(1.522, 1.898, va_g, vb_g, Z2 + 0.842, Z2 + 0.89, "granite")
        pr.box(1.502, 1.898, va_g + 0.01, vb_g - 0.01, Z2 + 0.712, Z2 + 0.84, "walnut")
    for sv in (3.15, 4.05, 4.95):
        # Framed cabinet doors + chrome pulls
        pr.box(1.962, 1.985, sv - 0.36, sv - 0.03, Z2 + 0.18, Z2 + 0.78, "oak_trim")
        pr.box(1.962, 1.985, sv + 0.03, sv + 0.36, Z2 + 0.18, Z2 + 0.78, "oak_trim")
        pr.cyl_z(2.00, sv - 0.08, Z2 + 0.56, Z2 + 0.70, 0.010, 0.010, segs=8, mk="chrome")
        pr.cyl_z(2.00, sv + 0.08, Z2 + 0.56, Z2 + 0.70, 0.010, 0.010, segs=8, mk="chrome")
        # True 3D hollowed-out undermount porcelain basin (recessed floor + 4 walls + rim + chrome drain!)
        pr.box(1.53, 1.89, sv - 0.23, sv + 0.23, Z2 + 0.72, Z2 + 0.745, "porcelain")
        pr.box(1.53, 1.56, sv - 0.23, sv + 0.23, Z2 + 0.746, Z2 + 0.888, "porcelain")
        pr.box(1.86, 1.89, sv - 0.23, sv + 0.23, Z2 + 0.746, Z2 + 0.888, "porcelain")
        pr.box(1.562, 1.858, sv - 0.23, sv - 0.20, Z2 + 0.746, Z2 + 0.888, "porcelain")
        pr.box(1.562, 1.858, sv + 0.20, sv + 0.23, Z2 + 0.746, Z2 + 0.888, "porcelain")
        pr.cyl_z(1.71, sv, Z2 + 0.746, Z2 + 0.754, 0.028, 0.028, segs=12, mk="chrome")
        # Multi-segment curved chrome gooseneck faucet + hot/cold levers + chrome soap pump!
        pr.cyl_z(1.45, sv, Z2 + 0.892, Z2 + 1.04, 0.014, 0.014, segs=10, mk="chrome")
        pr.cyl_axis((1.45, sv, Z2 + 1.035), (1.51, sv, Z2 + 1.11), 0.012, "chrome", segs=8)
        pr.cyl_axis((1.51, sv, Z2 + 1.11),  (1.60, sv, Z2 + 1.11), 0.012, "chrome", segs=8)
        pr.cyl_axis((1.60, sv, Z2 + 1.11),  (1.64, sv, Z2 + 1.03), 0.012, "chrome", segs=8)
        pr.cyl_z(1.45, sv - 0.08, Z2 + 0.892, Z2 + 0.94, 0.016, 0.014, segs=8, mk="chrome")
        pr.cyl_z(1.45, sv + 0.08, Z2 + 0.892, Z2 + 0.94, 0.016, 0.014, segs=8, mk="chrome")
        pr.cyl_z(1.46, sv + 0.24, Z2 + 0.892, Z2 + 1.01, 0.026, 0.022, segs=10, mk="chrome")
    # Wide framed truly reflective mirror above 3-sink vanity
    pr.box(1.33, 1.37, 2.68, 5.42, Z2 + 1.18, Z2 + 2.22, "walnut")
    pr.box(1.372, 1.385, 2.74, 5.36, Z2 + 1.24, Z2 + 2.16, "mirror")
    # Paper-towel dispenser & grounded waste bin mounted cleanly on SOLID East tiled wall (100% clear of doorway & window!)
    pr.box(5.76, 5.97, 2.72, 3.12, Z2 + 0.74, Z2 + 1.24, "stainless")
    pr.box(5.68, 5.97, 2.70, 3.14, Z2 + 0.02, Z2 + 0.64, "stainless")
    # Floor-Anchored Pilastered Toilet Stalls along South Bathroom Wall (34cm bottom door clearance!)
    for pu in (3.25, 4.60, 5.92):
        pr.box(pu - 0.04, pu + 0.04, 2.40, 2.54, Z2 + 0.02, Z2 + 2.12, "oak_trim")
        pr.box(pu - 0.025, pu + 0.025, 0.98, 2.398, Z2 + 0.34, Z2 + 1.98, "oak_trim")
    pr.box(3.21, 5.96, 2.43, 2.51, Z2 + 2.122, Z2 + 2.18, "chrome")
    # Stall 1 (East): closed door w/ chrome pull; Stall 2 (Center-West): ajar 75 deg showing sculpted toilet & BOTH ADA grab bars!
    pr.box(4.66, 5.86, 2.44, 2.49, Z2 + 0.34, Z2 + 1.96, "oak_trim")
    pr.cyl_z(4.78, 2.52, Z2 + 1.02, Z2 + 1.18, 0.010, 0.010, segs=8, mk="chrome")
    d_ang = math.radians(105.0)
    d_len = 0.78
    p0d = (4.55, 2.51); p1d = (4.55 + d_len * math.cos(d_ang), 2.51 + d_len * math.sin(d_ang))
    pr.prism_uv([p0d, p1d, (p1d[0] - 0.04 * math.sin(d_ang), p1d[1] + 0.04 * math.cos(d_ang)),
                 (p0d[0] - 0.04 * math.sin(d_ang), p0d[1] + 0.04 * math.cos(d_ang))], Z2 + 0.34, Z2 + 1.96, "oak_trim")
    # Sculpted multi-part porcelain toilets + FULL side & rear tubular chrome ADA grab bars w/ wall flanges!
    _add_toilet(pr, 3.92, 1.38, Z2 + 0.02, yaw_deg=0.0)
    _add_toilet(pr, 5.26, 1.38, Z2 + 0.02, yaw_deg=0.0)
    pr.cyl_axis((3.34, 1.18, Z2 + 0.88), (3.34, 2.22, Z2 + 0.88), 0.018, "chrome", segs=10)
    for gv in (1.22, 2.18):
        pr.cyl_axis((3.275, gv, Z2 + 0.88), (3.34, gv, Z2 + 0.88), 0.016, "chrome", segs=8)
    pr.cyl_axis((3.46, 1.04, Z2 + 0.88), (4.38, 1.04, Z2 + 0.88), 0.018, "chrome", segs=10)
    for gu in (3.50, 4.34):
        pr.cyl_axis((gu, 0.955, Z2 + 0.88), (gu, 1.04, Z2 + 0.88), 0.016, "chrome", segs=8)
    pr.box(4.50, 4.56, 1.55, 1.78, Z2 + 0.68, Z2 + 0.84, "stainless")
    # Tiled Shower Stall in NE corner of Bathroom (curb, chrome rod, gathered linen curtain & rain showerhead!)
    pr.box(4.52, 4.60, 4.35, 5.68, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.box(4.604, 5.95, 4.35, 4.43, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.cyl_axis((4.56, 4.38, Z2 + 2.06), (4.56, 5.68, Z2 + 2.06), 0.016, "chrome", segs=10)
    for cv_s in (5.26, 5.38, 5.50, 5.62):
        pr.cyl_z(4.56, cv_s, Z2 + 0.18, Z2 + 2.04, 0.048, 0.042, segs=10, mk="linen")
    pr.cyl_z(5.85, 5.02, Z2 + 1.75, Z2 + 2.02, 0.015, 0.015, segs=8, mk="chrome")
    pr.cyl_z(5.72, 5.02, Z2 + 1.95, Z2 + 2.04, 0.07, 0.02, segs=12, mk="chrome")

    # 6. LEVEL 3 ATTIC "COLD DORM" SLEEPING QUARTERS (Z3 = 6.96..9.60m, illuminated by 3 West + 3 East Dormers!)
    # Exposed dark-oak attic collar-beam roof trusses spaced cleanly BETWEEN bunk bays & strictly clear of posts!
    for tv in (-4.20, -0.98, 2.28, 5.52, 8.75):
        mb.box(-1.82, 3.02, tv - 0.09, tv + 0.09, 9.22, 9.44, "oak_trim")
        mb.box(-2.58, -2.44, tv - 0.08, tv + 0.08, Z3, 8.78, "oak_trim")
        mb.box( 3.66,  3.80, tv - 0.08, tv + 0.08, Z3, 8.78, "oak_trim")
    # Attic stair balustrade around stair landing (v = -5.50)
    mb.box(1.25, 3.60, -5.54, -5.44, Z3 + 0.92, Z3 + 0.98, "walnut")
    for bu in (1.30, 1.85, 2.40, 2.95, 3.55):
        mb.cyl_z(bu, -5.49, Z3 + 0.006, Z3 + 0.92, 0.022, 0.022, segs=8, mk="walnut")
    # 8 Solid-Oak Fraternity Cold Dorm Bunk Beds + Detailed Brass-Clasped Fraternity Footlockers!
    for idx_b, bv in enumerate((-2.60, 0.65, 3.90, 7.15)):
        q_w = "fabric_blue" if idx_b % 2 == 0 else "fabric_org"
        q_e = "fabric_org" if idx_b % 2 == 0 else "fabric_blue"
        _add_bed(pr, -1.45, bv, Z3 + 0.006, yaw_deg=90.0, quilt_mk=q_w, bunk=True)
        _add_bed(pr,  2.65, bv, Z3 + 0.006, yaw_deg=-90.0, quilt_mk=q_e, bunk=True)
        # Articulated oak footlockers w/ beveled overhanging lid, dark corner brackets & twin brass clasps!
        for fu0, fu1, f_face in [(-0.25, 0.15, 0.156), (1.05, 1.45, 1.044)]:
            pr.box(fu0, fu1, bv - 0.41, bv + 0.41, Z3 + 0.006, Z3 + 0.33, "walnut")
            pr.box(fu0 - 0.012, fu1 + 0.012, bv - 0.425, bv + 0.425, Z3 + 0.338, Z3 + 0.405, "oak_trim")
            # Twin gleaming brass lid clasps on aisle face (strictly outside locker body -> 0 SAT!) + side handles
            cu_a, cu_b = (fu1 + 0.006, fu1 + 0.020) if f_face < 0.5 else (fu0 - 0.020, fu0 - 0.006)
            for cv_c in (bv - 0.20, bv + 0.20):
                pr.box(cu_a, cu_b, cv_c - 0.025, cv_c + 0.025, Z3 + 0.28, Z3 + 0.37, "brass")
            for sv_h in (bv - 0.425, bv + 0.425):
                pr.box(0.5 * (fu0 + fu1) - 0.06, 0.5 * (fu0 + fu1) + 0.06, sv_h - 0.010, sv_h + 0.010, Z3 + 0.18, Z3 + 0.24, "black_mat")
    # KDR Crest Banner on North Attic Gable Wall
    pr.art_panel(-1.10, 2.30, V_N_MAIN - 0.42, V_N_MAIN - 0.36, Z3 + 0.85, Z3 + 2.35, "S", "tex_banner", "walnut")

    # 7. CIRCULAR BRUSHED-BRASS CEILING DRUM FIXTURES & WARM INVISIBLE NATIVE CYCLES LIGHTS FOR F2 & F3!
    lights_up = [
        ("KDR_L_F2_Hall_S",   0.20, -2.00, 6.76, 1.4, 3.0, 240),
        ("KDR_L_F2_Hall_N",   0.20,  5.50, 6.76, 1.4, 3.0, 240),
        ("KDR_L_F2_Stair",    2.60, -7.00, 6.76, 2.2, 2.2, 280),
        ("KDR_L_F2_SuiteNW", -3.10,  8.40, 6.76, 2.4, 2.4, 320),
        ("KDR_L_F2_SuiteWC", -3.00,  3.10, 6.76, 2.4, 2.4, 320),
        ("KDR_L_F2_SuiteWS", -3.00, -2.20, 6.76, 2.4, 2.4, 300),
        ("KDR_L_F2_SuiteNE",  3.60,  8.40, 6.76, 2.4, 2.4, 320),
        ("KDR_L_F2_SuiteSE",  3.60, -2.20, 6.76, 2.4, 2.4, 300),
        ("KDR_L_F2_ExecOff",  0.80, 12.20, 6.45, 2.6, 1.4, 300),
        ("KDR_L_F2_Bath",     3.65,  3.30, 6.76, 2.6, 2.8, 420),
        ("KDR_L_F3_Dorm_S",   0.60, -1.00, 9.05, 2.4, 3.6, 460),
        ("KDR_L_F3_Dorm_N",   0.60,  5.50, 9.05, 2.4, 3.6, 460),
    ]
    for nm, lu, lv, lz, sx, sy, en in lights_up:
        add_area_light(nm, col, root, lu, lv, lz, sx, sy, en)
        if lz < 6.80 and "ExecOff" not in nm:
            mb.cyl_z(lu, lv, 6.80, 6.838, 0.22, 0.22, segs=16, mk="brass")
            mb.cyl_z(lu, lv, 6.785, 6.80, 0.185, 0.185, segs=16, mk="lamp_glow")
    # Warm upward bounce light in F3 Attic Cold Dorm so timber trusses & plaster roof glow warmly!
    add_area_light("KDR_L_F3_Uplight", col, root, 0.60, 2.50, 8.10, 2.6, 6.5, 280, rot_x=math.pi)

    return mb.to_object(col, root, recalc=False), pr.to_object(col, root, recalc=False)
