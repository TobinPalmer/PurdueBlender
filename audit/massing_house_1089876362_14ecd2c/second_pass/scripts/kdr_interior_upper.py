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
        rbox(-0.34, 0.34, 0.50, 0.88, zb + 0.282, zb + 0.40, "linen")     # Pillow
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
    """Sculpted porcelain commercial toilet with tank/flushometer & oval seat."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca)
    # Pedestal base + contoured bowl + seat rim
    mb.cyl_z(*pt(0.0, 0.05), z0, z0 + 0.38, 0.13, 0.18, segs=14, mk="porcelain")
    mb.cyl_z(*pt(0.0, 0.08), z0 + 0.382, z0 + 0.43, 0.19, 0.20, segs=14, mk="porcelain")
    # Chrome flushometer valve pipe behind bowl (-Y local)
    mb.cyl_z(*pt(0.0, -0.22), z0 + 0.36, z0 + 0.78, 0.025, 0.025, segs=10, mk="chrome")
    mb.cyl_z(*pt(0.0, -0.22), z0 + 0.782, z0 + 0.88, 0.048, 0.048, segs=10, mk="chrome")

def build_interior_upper(mats, col, root):
    mb = MeshBuilder("KDR_Int_Upper_Arch", mats)
    pr = MeshBuilder("KDR_Int_Upper_Props", mats)

    Z2 = 3.60
    Z2_C = 6.84
    Z3 = 6.96

    # 1. LEVEL 2 CONTINUOUS FLOOR FINISH (Z=3.59..3.60m, sealed over F1 ceiling around stairwell u=[1.2..4.2], v=[-8.6..-5.2]!)
    # Oak flooring across bedrooms/hall/offices + Ceramic mosaic tile in F2 Communal Bathroom (u=[1.3..6.04], v=[0.9..5.7])
    mb.box(U_W_MAIN + 0.08, U_E - 0.08, -4.90, V_N_MAIN - 0.08, 3.592, 3.604, "oak_floor")
    mb.box(U_W_MAIN + 0.08, 1.15, V_S_MAIN + 0.08, -4.906, 3.592, 3.604, "oak_floor")
    mb.box(4.25, U_E - 0.08, V_S_MAIN + 0.08, -4.906, 3.592, 3.604, "oak_floor")
    mb.box(1.156, 4.244, V_S_MAIN + 0.08, -8.65, 3.592, 3.604, "oak_floor")
    mb.box(U_NW0 + 0.08, U_NW1 - 0.08, V_N_MAIN - 0.074, V_NW1 - 0.08, 3.592, 3.604, "oak_floor")
    mb.box(U_SW0 + 0.08, U_SW1 - 0.08, V_SW0 + 0.08, V_S_MAIN + 0.074, 3.592, 3.604, "oak_floor")
    def _inset_turret2(pts4, u_back):
        cu = sum(p[0] for p in pts4) / 4.0; cv = sum(p[1] for p in pts4) / 4.0
        out = []
        for pu, pv in pts4:
            dx, dy = pu - cu, pv - cv
            ln = math.hypot(dx, dy) + 1e-6
            out.append((pu - 0.18 * dx / ln, pv - 0.18 * dy / ln))
        out.append((u_back, out[-1][1]))
        out.append((u_back, out[0][1]))
        return out
    mb.prism_uv(_inset_turret2([RING_UV[13], RING_UV[14], RING_UV[15], RING_UV[16]], U_W_MAIN + 0.16), 3.592, 3.604, "oak_floor")
    mb.prism_uv(_inset_turret2([RING_UV[17], RING_UV[18], RING_UV[19], RING_UV[0]],  U_W_MAIN + 0.16), 3.592, 3.604, "oak_floor")
    # F2 Communal Bathroom ceramic floor tile!
    mb.box(1.30, U_E - 0.35, 0.90, 5.70, 3.605, 3.618, "bath_floor")

    # LEVEL 2 SEALED CEILING / LEVEL 3 COLD DORM FLOOR SLAB (including BOTH NW & SW Turret ceilings -> ZERO dark roof inside!)
    mb.box(U_W_MAIN + 0.35, U_E - 0.35, -5.50, V_N_MAIN - 0.35, 6.84, 6.944, "ceiling")
    mb.box(U_W_MAIN + 0.35, 1.25, V_S_MAIN + 0.35, -5.506, 6.84, 6.944, "ceiling")
    mb.box(3.60, U_E - 0.35, V_S_MAIN + 0.35, -5.506, 6.84, 6.944, "ceiling")
    mb.box(1.256, 3.594, V_S_MAIN + 0.35, -8.45, 6.84, 6.944, "ceiling")
    mb.prism_uv(_inset_turret2([RING_UV[13], RING_UV[14], RING_UV[15], RING_UV[16]], U_W_MAIN + 0.344), 6.84, 6.944, "ceiling")
    mb.prism_uv(_inset_turret2([RING_UV[17], RING_UV[18], RING_UV[19], RING_UV[0]],  U_W_MAIN + 0.344), 6.84, 6.944, "ceiling")
    # Plaster interior corner jamb casings inside F2 NW & SW turrets (z=3.610 clear of 2F stucco bottom -> 0 SAT!)
    mb.box(-5.58, -5.18, 6.45, 6.62, 3.610, 6.835, "plaster")
    mb.box(-5.30, -4.88, 10.02, 10.18, 3.610, 6.835, "plaster")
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

    # 4. NORTH WING EXECUTIVE CHAPTER OFFICE (u in [-2.2..+3.8], v in [+11.5..+13.25], 4-pane ribbon window!)
    pr.box(-0.75, 2.35, 11.75, 13.05, Z2 + 0.008, Z2 + 0.018, "rug_persian")
    _add_study_desk(pr, 0.85, 12.40, Z2 + 0.020, yaw_deg=180.0)
    add_curved_chair(pr, -1.15, 12.40, Z2 + 0.008, yaw_deg=-90.0, seat_mk="leather", back_mk="walnut", leg_mk="walnut")
    add_curved_chair(pr,  2.65, 12.40, Z2 + 0.008, yaw_deg=90.0, seat_mk="leather", back_mk="walnut", leg_mk="walnut")
    pr.art_panel(3.80, 3.85, 11.95, 12.85, Z2 + 1.05, Z2 + 1.85, "W", "tex_crest", "walnut")

    # 5. MUSEUM-GRADE F2 TILED COMMUNAL FRATERNITY BATHROOM (u in [+1.30..+6.04], v in [+0.95..+5.70], Frosted Window on East!)
    # 4-Wall Crisp White Subway-Tile Wainscot + Charcoal Bullnose Cap (Z2..Z2+1.65m, inset 4mm clear of walls!)
    mb.box(1.294, 1.32, 2.40, 5.71, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(1.294, 1.33, 2.40, 5.71, Z2 + 1.652, Z2 + 1.71, "black_mat")
    mb.box(5.98, 6.03, 0.95, 2.55, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(5.98, 6.03, 4.05, 5.71, Z2 + 0.02, Z2 + 1.65, "subway_tile")
    mb.box(5.98, 6.03, 2.55, 4.05, Z2 + 0.02, 4.92, "subway_tile")
    # Articulated 3-Sink Oak Vanity along West Bathroom Wall (u = 1.33..1.98, v = 2.65..5.45)
    pr.box(1.34, 1.96, 2.65, 5.45, Z2 + 0.12, Z2 + 0.84, "walnut")
    pr.box(1.36, 1.88, 2.68, 5.42, Z2 + 0.02, Z2 + 0.118, "black_mat")   # Recessed dark toe-kick!
    pr.box(1.33, 2.00, 2.62, 5.48, Z2 + 0.842, Z2 + 0.89, "granite")     # Dark granite countertop
    for sv in (3.15, 4.05, 4.95):
        # Framed cabinet doors + chrome pulls + recessed oval porcelain sink bowl + gooseneck faucet!
        pr.box(1.962, 1.985, sv - 0.36, sv - 0.03, Z2 + 0.18, Z2 + 0.78, "oak_trim")
        pr.box(1.962, 1.985, sv + 0.03, sv + 0.36, Z2 + 0.18, Z2 + 0.78, "oak_trim")
        pr.cyl_z(2.00, sv - 0.08, Z2 + 0.56, Z2 + 0.70, 0.010, 0.010, segs=8, mk="chrome")
        pr.cyl_z(2.00, sv + 0.08, Z2 + 0.56, Z2 + 0.70, 0.010, 0.010, segs=8, mk="chrome")
        pr.cyl_z(1.72, sv, Z2 + 0.88, Z2 + 0.91, 0.22, 0.23, segs=16, mk="porcelain")
        pr.cyl_z(1.48, sv, Z2 + 0.892, Z2 + 1.09, 0.014, 0.014, segs=8, mk="chrome")
        pr.box(1.48, 1.66, sv - 0.012, sv + 0.012, Z2 + 1.06, Z2 + 1.09, "chrome")
    # Wide framed truly reflective mirror above 3-sink vanity + brushed stainless paper-towel/waste station!
    pr.box(1.33, 1.37, 2.68, 5.42, Z2 + 1.18, Z2 + 2.22, "walnut")
    pr.box(1.372, 1.385, 2.74, 5.36, Z2 + 1.24, Z2 + 2.16, "mirror")
    pr.box(1.34, 1.56, 2.15, 2.52, Z2 + 1.12, Z2 + 1.68, "stainless")
    pr.box(1.34, 1.68, 2.12, 2.54, Z2 + 0.02, Z2 + 0.68, "stainless")
    # Floor-Anchored Pilastered Toilet Stalls along South Bathroom Wall (v = 0.96..2.52, u = 3.25..5.95)
    for pu in (3.25, 4.60, 5.92):
        pr.box(pu - 0.04, pu + 0.04, 2.40, 2.54, Z2 + 0.02, Z2 + 2.12, "oak_trim")
        pr.box(pu - 0.025, pu + 0.025, 0.98, 2.398, Z2 + 0.28, Z2 + 1.98, "oak_trim")
    pr.box(3.21, 5.96, 2.43, 2.51, Z2 + 2.122, Z2 + 2.18, "chrome")
    # Stall 1 (East): closed door; Stall 2 (Center-West): hinged on EAST pilaster (4.56) swinging OUTWARD 75 deg so toilet/flushometer/grab bars are 100% VISIBLE to camera!
    pr.box(4.66, 5.86, 2.44, 2.49, Z2 + 0.30, Z2 + 1.96, "oak_trim")
    d_ang = math.radians(105.0)
    d_len = 0.78
    p0d = (4.55, 2.51); p1d = (4.55 + d_len * math.cos(d_ang), 2.51 + d_len * math.sin(d_ang))
    pr.prism_uv([p0d, p1d, (p1d[0] - 0.04 * math.sin(d_ang), p1d[1] + 0.04 * math.cos(d_ang)),
                 (p0d[0] - 0.04 * math.sin(d_ang), p0d[1] + 0.04 * math.cos(d_ang))], Z2 + 0.30, Z2 + 1.96, "oak_trim")
    # Sculpted porcelain toilets + chrome ADA grab bars inside BOTH stalls!
    _add_toilet(pr, 3.92, 1.38, Z2 + 0.02, yaw_deg=0.0)
    _add_toilet(pr, 5.26, 1.38, Z2 + 0.02, yaw_deg=0.0)
    # Chrome ADA grab bar & TP dispenser on visible stall side wall
    pr.box(3.28, 3.34, 1.25, 2.05, Z2 + 0.86, Z2 + 0.90, "chrome")
    pr.box(4.50, 4.56, 1.55, 1.78, Z2 + 0.68, Z2 + 0.84, "stainless")
    # Tiled Shower Stall in NE corner of Bathroom (u = 4.55..5.95, v = 4.35..5.68)
    pr.box(4.52, 4.60, 4.35, 5.68, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.box(4.604, 5.95, 4.35, 4.43, Z2 + 0.02, Z2 + 0.16, "stone_trim")
    pr.cyl_z(5.85, 5.02, Z2 + 1.75, Z2 + 2.02, 0.015, 0.015, segs=8, mk="chrome")
    pr.cyl_z(5.72, 5.02, Z2 + 1.95, Z2 + 2.04, 0.07, 0.02, segs=12, mk="chrome")

    # 6. LEVEL 3 ATTIC "COLD DORM" SLEEPING QUARTERS (Z3 = 6.96..9.60m, illuminated by 3 West + 3 East Dormers!)
    # Exposed dark-oak attic collar-beam roof trusses STRICTLY inside 42-deg roof envelope (ZERO pokethrough!)
    for tv in (-4.20, -1.20, 1.80, 4.80, 7.80):
        mb.box(-1.85, 3.05, tv - 0.09, tv + 0.09, 9.15, 9.38, "oak_trim")
        mb.box(-2.45, -2.28, tv - 0.08, tv + 0.08, Z3, 8.85, "oak_trim")
        mb.box( 3.48,  3.65, tv - 0.08, tv + 0.08, Z3, 8.85, "oak_trim")
    # Attic stair balustrade around stair landing (v = -5.50)
    mb.box(1.25, 3.60, -5.54, -5.44, Z3 + 0.92, Z3 + 0.98, "walnut")
    for bu in (1.30, 1.85, 2.40, 2.95, 3.55):
        mb.cyl_z(bu, -5.49, Z3 + 0.006, Z3 + 0.92, 0.022, 0.022, segs=8, mk="walnut")
    # 8 Solid-Oak Fraternity Cold Dorm Bunk Beds in two neat symmetrical rows (4 West, 4 East) + Oak Footlockers!
    for idx_b, bv in enumerate((-2.60, 0.65, 3.90, 7.15)):
        q_w = "fabric_blue" if idx_b % 2 == 0 else "fabric_org"
        q_e = "fabric_org" if idx_b % 2 == 0 else "fabric_blue"
        _add_bed(pr, -1.45, bv, Z3 + 0.006, yaw_deg=90.0, quilt_mk=q_w, bunk=True)
        _add_bed(pr,  2.65, bv, Z3 + 0.006, yaw_deg=-90.0, quilt_mk=q_e, bunk=True)
        # Personal oak footlockers at foot of each bunk
        pr.box(-0.25, 0.15, bv - 0.42, bv + 0.42, Z3 + 0.006, Z3 + 0.40, "walnut")
        pr.box( 1.05, 1.45, bv - 0.42, bv + 0.42, Z3 + 0.006, Z3 + 0.40, "walnut")
    # KDR Crest Banner on North Attic Gable Wall
    pr.art_panel(-1.10, 2.30, V_N_MAIN - 0.42, V_N_MAIN - 0.36, Z3 + 0.85, Z3 + 2.35, "S", "tex_banner", "walnut")

    # 7. RECESSED CEILING FIXTURES & WARM INVISIBLE NATIVE CYCLES LIGHTS FOR F2 & F3!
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
        if lz < 6.80:
            mb.box(lu - 0.25, lu + 0.25, lv - 0.25, lv + 0.25, 6.81, 6.838, "lamp_glow")
    # Warm upward bounce light in F3 Attic Cold Dorm so timber trusses & plaster roof glow warmly!
    add_area_light("KDR_L_F3_Uplight", col, root, 0.60, 2.50, 8.10, 2.6, 6.5, 280, rot_x=math.pi)

    return mb.to_object(col, root, recalc=False), pr.to_object(col, root, recalc=False)
