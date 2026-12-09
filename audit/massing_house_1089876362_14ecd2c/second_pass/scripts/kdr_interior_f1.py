import math, random
from kdr_common import MeshBuilder, RING_UV, add_area_light
from kdr_exterior_shell import (
    U_W_MAIN, U_W_END, U_E, V_S_MAIN, V_N_MAIN,
    U_NW0, U_NW1, V_NW1, U_SW0, U_SW1, V_SW0, T_WALL, Z_F1,
)

def add_curved_chair(mb, cu, cv, z0, yaw_deg=0.0, seat_mk="oak_trim", back_mk="oak_trim", leg_mk="oak_trim", swivel=False):
    """Smooth 8-segment curved ergonomic backrest chair (either 4-leg oak dining/study chair or 5-star swivel chair!)."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    # Smooth 16-segment rounded seat cushion (z=0.43..0.49)
    s_pts = []
    for k in range(16):
        th = (k + 0.5) * 2.0 * math.pi / 16.0
        lx, ly = 0.23 * math.cos(th), 0.22 * math.sin(th)
        s_pts.append((cu + lx * ca - ly * sa, cv + lx * sa + ly * ca))
    mb.prism_uv(s_pts, z0 + 0.43, z0 + 0.49, seat_mk)

    # Smooth 8-segment curved ergonomic backrest shell along rear arc (-Y local)
    n_seg = 8
    r_in, r_out = 0.20, 0.24
    za, zb = z0 + 0.52, z0 + 0.90
    for i in range(n_seg):
        t0 = -0.68 * math.pi + (0.36 * math.pi) * (i / n_seg)  # around -pi/2 (-Y local)
        t1 = -0.68 * math.pi + (0.36 * math.pi) * ((i + 1) / n_seg)
        p0i = pt(r_in * math.cos(t0), r_in * math.sin(t0) - 0.02, 0.52)
        p1i = pt(r_in * math.cos(t1), r_in * math.sin(t1) - 0.02, 0.52)
        p0o = pt(r_out * math.cos(t0), r_out * math.sin(t0) - 0.02, 0.52)
        p1o = pt(r_out * math.cos(t1), r_out * math.sin(t1) - 0.02, 0.52)
        q0i = (p0i[0], p0i[1], zb); q1i = (p1i[0], p1i[1], zb)
        q0o = (p0o[0], p0o[1], zb); q1o = (p1o[0], p1o[1], zb)
        mb.quad(p0i, p1i, q1i, q0i, back_mk)
        mb.quad(p1o, p0o, q0o, q1o, back_mk)
        mb.quad(q0i, q1i, q1o, q0o, back_mk)
        mb.quad(p1i, p0i, p0o, p1o, back_mk)
    # Two vertical backrest support uprights
    for lx in (-0.13, 0.13):
        p = pt(lx, -0.20, 0.0)
        mb.cyl_z(p[0], p[1], z0 + 0.46, z0 + 0.54, 0.018, 0.018, segs=8, mk=leg_mk)

    if swivel:
        mb.cyl_z(cu, cv, z0 + 0.08, z0 + 0.43, 0.030, 0.030, segs=12, mk="chrome")
        mb.cyl_z(cu, cv, z0 + 0.055, z0 + 0.11, 0.055, 0.048, segs=12, mk="black_mat")
        # 5 continuous solid radial caster legs connecting hub to wheels (ZERO floating blocks!)
        for k in range(5):
            a2 = ang + k * 2.0 * math.pi / 5.0
            ca2, sa2 = math.cos(a2), math.sin(a2)
            nx2, ny2 = -sa2 * 0.020, ca2 * 0.020
            r0, r1 = 0.045, 0.27
            arm_pts = [
                (cu + r0 * ca2 + nx2, cv + r0 * sa2 + ny2),
                (cu + r1 * ca2 + nx2, cv + r1 * sa2 + ny2),
                (cu + r1 * ca2 - nx2, cv + r1 * sa2 - ny2),
                (cu + r0 * ca2 - nx2, cv + r0 * sa2 - ny2),
            ]
            mb.prism_uv(arm_pts, z0 + 0.055, z0 + 0.095, "black_mat")
            wu, wv = cu + 0.255 * ca2, cv + 0.255 * sa2
            mb.cyl_z(wu, wv, z0, z0 + 0.054, 0.026, 0.026, segs=10, mk="black_mat")
    else:
        for lx, ly in [(-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)]:
            p = pt(lx, ly, 0.0)
            mb.cyl_z(p[0], p[1], z0, z0 + 0.43, 0.022, 0.026, segs=8, mk=leg_mk)

def add_open_laptop(mb, cu, cv, z0, yaw_deg=0.0):
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)
    # Base chassis
    pts_b = [(pt(lx, ly, 0)[0], pt(lx, ly, 0)[1]) for lx, ly in [(-0.17, -0.11), (0.17, -0.11), (0.17, 0.11), (-0.17, 0.11)]]
    mb.prism_uv(pts_b, z0, z0 + 0.015, "stainless")
    # Angled open lid + glowing display screen facing +Y local
    p0 = pt(-0.17, -0.10, 0.015); p1 = pt(0.17, -0.10, 0.015)
    p2 = pt(0.17, -0.17, 0.23);  p3 = pt(-0.17, -0.17, 0.23)
    mb.quad(p0, p1, p2, p3, "black_mat")
    mb.quad(p1, p0, p3, p2, "stainless")
    s0 = pt(-0.15, -0.095, 0.032); s1 = pt(0.15, -0.095, 0.032)
    s2 = pt(0.15, -0.158, 0.215);  s3 = pt(-0.15, -0.158, 0.215)
    mb.quad(s0, s1, s2, s3, "screen_glow")

def add_chesterfield_sofa(mb, cu, cv, z0, length=2.15, yaw_deg=0.0, mk="leather"):
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    def rbox(x0, x1, y0, y1, za, zb, mat):
        pts = [(cu + x * ca - y * sa, cv + x * sa + y * ca) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        mb.prism_uv(pts, z0 + za, z0 + zb, mat)
    hl = 0.5 * length
    # Grounded walnut bun legs
    for lx in (-hl + 0.10, hl - 0.10):
        for ly in (-0.34, 0.34):
            mb.cyl_z(cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0, z0 + 0.11, 0.036, 0.045, segs=10, mk="walnut")
    # Frame base + 3 tufted seat cushions + curved back + rolled arms
    rbox(-hl, hl, -0.42, 0.42, 0.11, 0.30, mk)
    n_c = 3 if length > 1.5 else 1
    cw = (length - 0.36) / n_c
    for i in range(n_c):
        xa = -hl + 0.18 + i * cw + 0.015
        xb = xa + cw - 0.030
        rbox(xa, xb, -0.22, 0.40, 0.302, 0.45, mk)
    rbox(-hl, hl, -0.44, -0.225, 0.302, 0.84, mk)
    # Plush backrest cushions & beveled rolled-top armrests
    for i in range(n_c):
        xa = -hl + 0.18 + i * cw + 0.02
        xb = xa + cw - 0.04
        rbox(xa, xb, -0.22, -0.10, 0.454, 0.82, mk)
    rbox(-hl, -hl + 0.176, -0.22, 0.40, 0.302, 0.64, mk)
    rbox(hl - 0.176, hl, -0.22, 0.40, 0.302, 0.64, mk)
    rbox(-hl + 0.02, -hl + 0.16, -0.20, 0.38, 0.642, 0.70, mk)
    rbox(hl - 0.16, hl - 0.02, -0.20, 0.38, 0.642, 0.70, mk)

def build_interior_f1(mats, col, root):
    mb = MeshBuilder("KDR_Int_F1_Arch", mats)
    pr = MeshBuilder("KDR_Int_F1_Props", mats)

    # 1. CONTINUOUS SEALED FULL-FOOTPRINT SUBFLOOR (inset 0.16m inside outer masonry skin -> 0 SAT, 0 turret edge peek!)
    sub_pts = [(pu + (0.16 if pu < 0 else -0.16), pv + (0.14 if pv < 0 else -0.14)) for pu, pv in RING_UV]
    mb.prism_uv(sub_pts, 0.005, 0.09, "oak_floor")
    # Build F1 ceiling slab around stairwell (Z = 3.46..3.58m, zero coplanar overlaps!)
    mb.box(U_W_MAIN + 0.08, U_E - 0.08, -4.90, V_N_MAIN - 0.08, 3.46, 3.58, "ceiling")
    mb.box(U_W_MAIN + 0.08, 1.15, V_S_MAIN + 0.08, -4.906, 3.46, 3.58, "ceiling")
    mb.box(4.25, U_E - 0.08, V_S_MAIN + 0.08, -4.906, 3.46, 3.58, "ceiling")
    mb.box(1.156, 4.244, V_S_MAIN + 0.08, -8.65, 3.46, 3.58, "ceiling")
    def _inset_turret(pts4, u_back):
        cu = sum(p[0] for p in pts4) / 4.0; cv = sum(p[1] for p in pts4) / 4.0
        out = []
        for pu, pv in pts4:
            dx, dy = pu - cu, pv - cv
            ln = math.hypot(dx, dy) + 1e-6
            out.append((pu - 0.18 * dx / ln, pv - 0.18 * dy / ln))
        out.append((u_back, out[-1][1]))
        out.append((u_back, out[0][1]))
        return out
    mb.prism_uv(_inset_turret([RING_UV[13], RING_UV[14], RING_UV[15], RING_UV[16]], U_W_MAIN + 0.072), 3.46, 3.58, "ceiling")
    mb.prism_uv(_inset_turret([RING_UV[17], RING_UV[18], RING_UV[19], RING_UV[0]],  U_W_MAIN + 0.072), 3.46, 3.58, "ceiling")
    mb.box(U_NW0 + 0.08, U_NW1 - 0.08, V_N_MAIN - 0.074, V_NW1 - 0.08, 3.46, 3.58, "ceiling")
    mb.box(U_SW0 + 0.08, U_SW1 - 0.08, V_SW0 + 0.08, V_S_MAIN + 0.074, 3.46, 3.58, "ceiling")

    # 2. ROOM FLOOR ACCENT ZONES (0.092..0.102m, zero overlap with subfloor!)
    # SW Foyer Checkerboard Slate & Cream Marble Floor (v in [-9.3..-4.9])
    for ix in range(11):
        for iy in range(6):
            ua = -5.15 + ix * 0.72; va = -9.25 + iy * 0.72
            mk = "marble_lt" if (ix + iy) % 2 == 0 else "marble_dk"
            mb.box(ua, ua + 0.716, va, va + 0.716, 0.092, 0.104, mk)
    # Commercial Kitchen Quarry Tile Floor (u in [0.9..6.05], v in [5.6..13.25])
    mb.box(0.90, U_E - 0.36, 5.60, V_N_MAIN - 0.36, 0.092, 0.104, "quarry_tile")
    mb.box(U_NW0 + 0.36, U_NW1 - 0.36, V_N_MAIN - 0.35, V_NW1 - 0.36, 0.092, 0.104, "quarry_tile")

    # 3. SEAMLESS INTERIOR PARTITION WALLS WITH FRAMED OAK ARCHWAYS/DOORS & BASEBOARDS
    # Divider between Foyer (South) and Great Room/Dining (v = -4.90) with wide twin cased archways!
    mb.wall_with_holes("V", -4.98, 0.16, U_W_MAIN + 0.34, U_E - 0.34, 0.105, 3.455,
                       [(-3.45, -1.25, 0.105, 2.65), (2.40, 4.40, 0.105, 2.65)], "plaster", "plaster", mk_jamb="oak_trim")
    # Divider between Great Room (West) and Formal Dining Hall (East) at u = +0.78 (v = -4.82..+5.50) w/ cased opening & fireplace pier!
    mb.wall_with_holes("U", 0.72, 0.24, -4.80, 5.50, 0.105, 3.455,
                       [(-4.35, -2.55, 0.105, 2.65), (3.15, 4.95, 0.105, 2.65)], "plaster", "plaster", mk_jamb="oak_trim")
    # Divider between Great Room/Billiards (v = +5.50) and Commercial Kitchen (North)
    mb.wall_with_holes("V", 5.52, 0.16, 0.96, U_E - 0.34, 0.105, 3.455, [(2.40, 3.70, 0.105, 2.35)], "plaster", "subway_tile", out_side="-", mk_jamb="oak_trim")
    # Divider between NW Turret Billiards Parlor (West) and North Kitchen/Pantry (u = +0.72, v = +5.68..+11.15)
    mb.wall_with_holes("U", 0.72, 0.18, 5.68, V_N_MAIN - 0.34, 0.105, 3.455, [(7.30, 8.60, 0.105, 2.35)], "plaster", "subway_tile", out_side="-", mk_jamb="oak_trim")
    # Grand Cased Opening into South Wing Library (v = V_S_MAIN = -9.67, u in [-3.65..+2.44])
    mb.wall_with_holes("V", V_S_MAIN, 0.34, U_SW0 + 0.34, U_SW1 - 0.34, 0.105, 3.455, [(-2.40, 1.20, 0.105, 2.68)], "plaster", "plaster", mk_jamb="oak_trim")

    # Dark Oak Tudor Coffered Ceiling Beams & Wainscot Baseboards in Great Room, Foyer & Dining!
    for bv in (-3.20, -1.00, 1.20, 3.40, 5.30):
        mb.box(U_W_MAIN + 0.35, 0.71, bv - 0.09, bv + 0.09, 3.24, 3.455, "oak_trim")
        mb.box(0.97, U_E - 0.35, bv - 0.09, bv + 0.09, 3.24, 3.455, "oak_trim")
    # Oak wainscot rail in Foyer & Great Room
    mb.box(0.68, 0.718, -2.54, 3.14, 0.105, 0.95, "oak_trim")

    # 4. SW FOYER: GRAND L-SHAPED OAK STAIRCASE (u=1.35..4.10, v=-8.50..-5.30) + COMPOSITE WALL + CREST PLAQUE!
    # 16 oak treads rising from Z=0.10 to Z=3.60m (Run 1: 10 steps going East along v=-8.4..-7.1; Landing; Run 2: 6 steps North!)
    for i in range(10):
        ua = 1.35 + i * 0.25
        zz = 0.105 + (i + 1) * 0.218
        mb.box(ua, ua + 0.27, -8.45, -7.10, zz - 0.215, zz, "oak_trim")
        # Baluster + handrail post on North edge
        mb.cyl_z(ua + 0.12, -7.14, zz, zz + 0.86, 0.022, 0.022, segs=8, mk="walnut")
    mb.box(3.85, 4.95, -8.50, -7.05, 2.15, 2.30, "oak_trim")  # Mid-landing
    # Run 2 balustrade + solid oak side stringer along West side of upper stair run (u=3.88)
    for j in range(6):
        va = -7.05 + j * 0.28
        zz = 2.30 + (j + 1) * 0.216
        mb.box(3.85, 4.95, va, va + 0.30, zz - 0.212, zz, "oak_trim")
        mb.cyl_z(3.89, va + 0.14, zz, zz + 0.88, 0.020, 0.020, segs=8, mk="walnut")
    mb.quad((3.85, -7.05, 3.16), (3.85, -5.37, 4.46), (3.93, -5.37, 4.46), (3.93, -7.05, 3.16), "walnut")
    # Grounded oak newel post at foot of stair + sloped oak handrail
    mb.box(1.22, 1.36, -7.22, -7.08, 0.105, 1.18, "walnut")
    mb.quad((1.29, -7.18, 1.12), (3.85, -7.18, 3.16), (3.85, -7.10, 3.16), (1.29, -7.10, 1.12), "walnut")
    mb.quad((1.29, -7.10, 1.12), (3.85, -7.10, 3.16), (3.85, -7.10, 3.22), (1.29, -7.10, 1.18), "walnut")
    # Framed KDR Theta Chapter Composite Wall & Honor Super Omnia Crest on Foyer North Wall (v = -5.00 facing South!)
    pr.art_panel(-1.05, 1.25, -5.02, -4.985, 1.25, 2.75, "S", "tex_comp", "walnut")
    # Oak foyer welcome console table + brass table lamp
    pr.box(-1.00, 1.20, -5.48, -5.04, 0.78, 0.84, "walnut")
    for lu in (-0.90, 1.10):
        for lv in (-5.42, -5.10):
            pr.cyl_z(lu, lv, 0.105, 0.78, 0.026, 0.032, segs=8, mk="walnut")
    pr.cyl_z(0.10, -5.26, 0.842, 1.15, 0.06, 0.035, segs=12, mk="brass")
    pr.cyl_z(0.10, -5.26, 1.152, 1.38, 0.18, 0.11, segs=16, mk="lamp_glow")

    # 5. CENTRAL GREAT ROOM / FIREPLACE CHAPTER LOUNGE (u=-5.15..+0.68, v=-4.80..+5.50)
    # Grand Carved Indiana Limestone Tudor Fireplace on East wall (u=+0.05..+0.68, v=-1.15..+1.75)
    pr.box(0.05, 0.678, -1.25, 1.85, 0.105, 0.24, "stone_trim")       # Raised limestone hearth
    pr.box(0.14, 0.678, -1.10, -0.52, 0.242, 1.55, "limestone")       # South fireplace jamb
    pr.box(0.14, 0.678,  1.12,  1.70, 0.242, 1.55, "limestone")       # North fireplace jamb
    pr.box(0.14, 0.678, -1.10,  1.70, 1.664, 2.05, "limestone")       # Over-mantel stone breast
    pr.box(0.24, 0.678, -0.95,  1.55, 2.054, 3.45, "limestone")       # Tapered upper chimney breast
    pr.box(0.04, 0.678, -1.22,  1.82, 1.554, 1.66, "walnut")          # Heavy carved walnut mantel shelf
    pr.box(0.56, 0.676, -0.50,  1.10, 0.242, 1.54, "black_mat")       # Dark firebox back
    # Sculpted wrought-iron grate, crossed oak firewood logs + multi-tiered glowing embers!
    pr.box(0.28, 0.56, -0.35, 0.95, 0.244, 0.31, "black_mat")
    pr.box(0.32, 0.52, -0.28, 0.88, 0.312, 0.40, "oak_door")
    pr.box(0.36, 0.50, -0.18, 0.78, 0.402, 0.48, "oak_door")
    for fv, fr, fh in [(0.05, 0.11, 0.30), (0.30, 0.14, 0.44), (0.55, 0.10, 0.28)]:
        pr.cyl_z(0.42, fv, 0.32, 0.32 + fh, fr, 0.03, segs=10, mk="fire_glow")
    # Heraldic KDR Crest Plaque cleanly ABOVE over-mantel stone breast (z=2.12..3.18 -> 100% unobstructed!)
    pr.art_panel(0.19, 0.238, -0.24, 0.84, 2.12, 3.18, "W", "tex_crest", "walnut")
    # Decorative Wooden Fraternity Paddles flanking the Crest (strictly proud of u=0.24 chimney breast -> 0 SAT!)
    for pv in (-0.64, 1.24):
        pr.box(0.20, 0.232, pv - 0.08, pv + 0.08, 2.38, 3.06, "oak_trim")
        pr.box(0.20, 0.232, pv - 0.025, pv + 0.025, 2.10, 2.38, "kdr_orange")
    # Persian Area Rug + 2 Tufted Cognac Chesterfield Sofas + Oak Coffee Table + Upright Mahogany Piano!
    pr.box(-4.20, -0.55, -2.20, 2.80, 0.092, 0.106, "rug_persian")
    add_chesterfield_sofa(pr, -3.55,  0.30, 0.106, length=2.30, yaw_deg=-90.0, mk="leather")
    add_chesterfield_sofa(pr, -2.15,  2.35, 0.106, length=2.10, yaw_deg=180.0, mk="fabric_blue")
    add_chesterfield_sofa(pr, -2.15, -1.75, 0.106, length=1.05, yaw_deg=0.0, mk="leather")
    # Solid oak coffee table w/ books & Purdue mug
    pr.box(-2.55, -1.55, -0.55, 1.15, 0.42, 0.48, "walnut")
    for lu in (-2.46, -1.64):
        for lv in (-0.46, 1.06):
            pr.cyl_z(lu, lv, 0.106, 0.42, 0.028, 0.028, segs=8, mk="walnut")
    pr.box(-2.22, -1.92, 0.05, 0.42, 0.482, 0.53, "book_red")
    pr.box(-2.18, -1.94, 0.08, 0.38, 0.532, 0.57, "book_gold")
    # Upright Mahogany Piano against North Great Room wall (v = 4.65..5.35, u = -3.8..-2.2)
    pr.box(-3.85, -2.25, 4.78, 5.42, 0.105, 1.32, "walnut")
    pr.box(-3.82, -2.28, 4.50, 4.774, 0.72, 0.80, "linen") # Piano ivory keyboard!
    pr.box(-3.45, -2.65, 3.88, 4.28, 0.44, 0.50, "walnut") # Piano bench
    for lu in (-3.40, -2.70):
        for lv in (3.92, 4.24):
            pr.cyl_z(lu, lv, 0.105, 0.44, 0.022, 0.022, segs=8, mk="walnut")

    # 6. SOUTH WING CHAPTER LIBRARY & STUDY (u in [-3.6..+2.4], v in [-13.2..-9.8])
    pr.box(-3.10, 1.90, -12.80, -10.30, 0.092, 0.106, "rug_persian")
    # Long walnut library table (center) + 6 curved oak study chairs + 2 open laptops + brass bankers lamps!
    pr.box(-1.85, 0.65, -12.05, -10.95, 0.74, 0.80, "walnut")
    for lu in (-1.65, 0.45):
        for lv in (-11.92, -11.08):
            pr.cyl_z(lu, lv, 0.106, 0.74, 0.036, 0.036, segs=10, mk="walnut")
    for cu_c in (-1.45, -0.60, 0.25):
        add_curved_chair(pr, cu_c, -10.60, 0.106, yaw_deg=180.0, seat_mk="fabric_blue", back_mk="walnut", leg_mk="walnut")
        add_curved_chair(pr, cu_c, -12.40, 0.106, yaw_deg=0.0, seat_mk="fabric_blue", back_mk="walnut", leg_mk="walnut")
    add_open_laptop(pr, -1.25, -11.35, 0.802, yaw_deg=180.0)
    add_open_laptop(pr,  0.10, -11.65, 0.802, yaw_deg=0.0)
    # Brass library bankers lamp
    pr.cyl_z(-0.60, -11.50, 0.802, 1.12, 0.07, 0.025, segs=12, mk="brass")
    pr.box(-0.74, -0.46, -11.58, -11.42, 1.122, 1.24, "book_green")
    # True open-shelf walnut bookcases on NW & NE library return walls (zero SAT overlap!)
    rng_bk = random.Random(1921)
    for bc_u0, bc_u1 in [(-3.55, -2.55), (1.35, 2.35)]:
        pr.box(bc_u0, bc_u1, -9.82, -9.70, 0.105, 2.85, "walnut")                    # Back board
        pr.box(bc_u0, bc_u0 + 0.04, -10.18, -9.824, 0.105, 2.85, "walnut")           # Left side
        pr.box(bc_u1 - 0.04, bc_u1, -10.18, -9.824, 0.105, 2.85, "walnut")           # Right side
        pr.box(bc_u0 + 0.044, bc_u1 - 0.044, -10.18, -9.824, 2.81, 2.85, "walnut")   # Top crown
        for sz in (0.55, 1.05, 1.55, 2.05, 2.50):
            pr.box(bc_u0 + 0.044, bc_u1 - 0.044, -10.17, -9.826, sz, sz + 0.03, "oak_trim")
            bx = bc_u0 + 0.08
            while bx < bc_u1 - 0.14:
                bw = rng_bk.uniform(0.05, 0.09); bh = rng_bk.uniform(0.24, 0.34)
                bmk = rng_bk.choice(["book_red", "fabric_blue", "book_gold", "book_green", "kdr_orange"])
                pr.box(bx, bx + bw - 0.008, -10.14, -9.86, sz + 0.034, sz + 0.034 + bh, bmk)
                bx += bw
    pr.art_panel(-3.52, -2.58, -10.22, -10.185, 1.45, 2.35, "S", "tex_purdue", "walnut")

    # 7. EAST FORMAL CHAPTER DINING HALL (u=+1.05..+6.02, v=-4.80..+5.48)
    # Two long solid-oak fraternity banquet tables seating 12 brothers + KDR Honor Super Omnia Satin Banner!
    for tu in (2.35, 4.55):
        pr.box(tu - 0.52, tu + 0.52, -2.40, 2.60, 0.74, 0.80, "oak_trim")
        for lv in (-2.15, 0.10, 2.35):
            pr.box(tu - 0.38, tu + 0.38, lv - 0.05, lv + 0.05, 0.105, 0.74, "walnut")
        for cv_c in (-1.75, -0.55, 0.65, 1.85):
            # Face chairs INTO the table (West chairs yaw=-90, East chairs yaw=+90!)
            add_curved_chair(pr, tu - 0.72, cv_c, 0.105, yaw_deg=-90.0, seat_mk="oak_trim", back_mk="oak_trim", leg_mk="walnut")
            add_curved_chair(pr, tu + 0.72, cv_c, 0.105, yaw_deg=90.0, seat_mk="oak_trim", back_mk="oak_trim", leg_mk="walnut")
            # Porcelain dinner plates on table
            pr.cyl_z(tu - 0.32, cv_c, 0.802, 0.822, 0.13, 0.14, segs=14, mk="porcelain")
            pr.cyl_z(tu + 0.32, cv_c, 0.802, 0.822, 0.13, 0.14, segs=14, mk="porcelain")
    # KDR Honor Super Omnia Dining Banner on West Dining Wall (u=+0.97 facing East!)
    pr.art_panel(0.97, 1.01, -1.65, 1.85, 1.35, 2.95, "E", "tex_banner", "walnut")
    # Oak buffet sideboard w/ silver chafing dishes along South Dining wall (v=-4.78)
    pr.box(1.25, 3.65, -4.78, -4.18, 0.105, 0.88, "walnut")
    for cu_ch in (1.75, 2.45, 3.15):
        pr.box(cu_ch - 0.22, cu_ch + 0.22, -4.64, -4.32, 0.882, 1.06, "stainless")

    # 8. COMMERCIAL FRATERNITY KITCHEN (u=+0.95..+6.02, v=+5.70..+13.25)
    # Stainless 6-burner commercial gas range + overhead exhaust hood on West kitchen wall (u=+0.95..+1.82, v=9.0..11.0)
    pr.box(0.94, 1.82, 8.95, 11.00, 0.105, 0.90, "stainless")
    for bv in (9.30, 9.95, 10.60):
        for bu in (1.18, 1.56):
            pr.cyl_z(bu, bv, 0.902, 0.94, 0.12, 0.12, segs=12, mk="black_mat")
    pr.box(0.94, 1.92, 8.85, 11.10, 2.05, 2.55, "stainless")  # Commercial exhaust hood
    pr.box(1.05, 1.65, 9.65, 10.30, 2.552, 3.45, "stainless") # Duct flue
    # Double-door commercial stainless refrigerator tucked against East wall (clear of North windows!)
    pr.box(4.85, 5.95, 10.10, 11.10, 0.105, 2.25, "stainless")
    pr.box(4.81, 4.848, 10.57, 10.63, 0.15, 2.20, "black_mat")
    for hv in (10.42, 10.78):
        pr.cyl_z(4.78, hv, 0.95, 1.75, 0.018, 0.018, segs=8, mk="chrome")
    # Commercial range oven doors, chrome handles & burner knobs!
    for ov in (9.45, 10.45):
        pr.box(1.822, 1.845, ov - 0.42, ov + 0.42, 0.18, 0.76, "stainless")
        pr.box(1.848, 1.875, ov - 0.34, ov + 0.34, 0.66, 0.70, "chrome")
    # Central stainless prep island (u=2.75..4.35, v=8.4..10.6) w/ cutting board & stainless stockpot
    pr.box(2.75, 4.35, 8.40, 10.60, 0.86, 0.92, "stainless")
    pr.box(2.85, 4.25, 8.50, 10.50, 0.24, 0.28, "stainless")
    for lu in (2.82, 4.28):
        for lv in (8.48, 10.52):
            pr.cyl_z(lu, lv, 0.105, 0.86, 0.03, 0.03, segs=8, mk="chrome")
    pr.box(3.15, 3.85, 9.10, 9.65, 0.922, 0.955, "oak_trim")
    pr.cyl_z(3.55, 10.15, 0.922, 1.18, 0.16, 0.16, segs=14, mk="stainless")
    # 3-bay stainless dish sink along South kitchen wall (v=5.72..6.45, u=3.8..5.8)
    pr.box(3.85, 5.85, 5.72, 6.42, 0.105, 0.90, "stainless")
    pr.cyl_z(4.85, 5.86, 0.902, 1.25, 0.018, 0.018, segs=8, mk="chrome")

    # 9. NW TURRET BILLIARDS & REC PARLOR (u=-6.1..+0.70, v=+5.70..+11.15)
    # Full-size Middlebury Blue felt billiard table (centered u=-2.65, v=8.35)
    pr.box(-3.45, -1.85, 7.05, 9.65, 0.72, 0.84, "walnut")
    pr.box(-3.29, -2.01, 7.21, 9.49, 0.842, 0.862, "billiard")
    # Cushioned rails + brass corner pockets
    pr.box(-3.45, -3.29, 7.18, 9.52, 0.842, 0.89, "walnut")
    pr.box(-2.01, -1.85, 7.18, 9.52, 0.842, 0.89, "walnut")
    pr.box(-3.32, -1.98, 7.05, 7.21, 0.842, 0.89, "walnut")
    pr.box(-3.32, -1.98, 9.49, 9.65, 0.842, 0.89, "walnut")
    for lu in (-3.32, -1.98):
        for lv in (7.18, 9.52):
            pr.cyl_z(lu, lv, 0.105, 0.72, 0.065, 0.08, segs=12, mk="walnut")
            pr.cyl_z(lu, lv, 0.862, 0.896, 0.055, 0.055, segs=10, mk="brass")
    # Overhead 3-shade brass billiard pendant lamp (Z=2.08..2.35)
    pr.box(-2.72, -2.58, 7.65, 9.05, 2.38, 2.44, "brass")
    for pv in (7.80, 8.35, 8.90):
        pr.cyl_z(-2.65, pv, 2.08, 2.38, 0.18, 0.06, segs=14, mk="fabric_blue")
        pr.cyl_z(-2.65, pv, 2.02, 2.08, 0.06, 0.06, segs=10, mk="lamp_glow")
    pr.cyl_z(-2.65, 7.80, 2.44, 3.45, 0.015, 0.015, segs=8, mk="brass")
    pr.cyl_z(-2.65, 8.90, 2.44, 3.45, 0.015, 0.015, segs=8, mk="brass")
    # Leather pub stools tucked inside the NW Octagonal Turret bay!
    for sv in (7.55, 8.35, 9.15):
        pr.cyl_z(-5.35, sv, 0.105, 0.68, 0.032, 0.032, segs=10, mk="black_mat")
        pr.cyl_z(-5.35, sv, 0.682, 0.76, 0.18, 0.18, segs=14, mk="leather")
    # Billiard balls & cue sticks on the Middlebury Blue felt!
    pr.cyl_z(-2.65, 7.80, 0.862, 0.916, 0.028, 0.028, segs=10, mk="porcelain")
    for bi, (bu, bv, bmk) in enumerate([
        (-2.65, 8.85, "book_gold"), (-2.70, 8.93, "kdr_orange"), (-2.60, 8.93, "book_red"),
        (-2.75, 9.01, "book_green"), (-2.65, 9.01, "black_mat"), (-2.55, 9.01, "fabric_blue"),
    ]):
        pr.cyl_z(bu, bv, 0.862, 0.916, 0.028, 0.028, segs=10, mk=bmk)
    # Interior white plaster corner jamb casings inside NW Turret return corners (ZERO raw limestone indoors!)
    mb.box(-5.58, -5.18, 6.45, 6.62, 0.095, 3.455, "plaster")
    mb.box(-5.30, -4.88, 10.02, 10.18, 0.095, 3.455, "plaster")
    mb.box(-2.60, -2.20, 11.14, 11.54, 0.095, 3.455, "plaster")
    mb.box( 3.85,  4.25, 11.14, 11.54, 0.095, 3.455, "plaster")
    pr.box(0.64, 0.71, 6.20, 7.10, 0.25, 0.34, "walnut")
    pr.box(0.64, 0.71, 6.20, 7.10, 1.55, 1.64, "walnut")
    for qc in (6.35, 6.55, 6.75, 6.95):
        pr.cyl_z(0.66, qc, 0.342, 1.82, 0.014, 0.008, segs=8, mk="oak_trim")

    # 10. WARM INVISIBLE NATIVE CYCLES INTERIOR AREA LIGHTS FOR F1 (0 visible!)
    lights_f1 = [
        ("KDR_L_F1_Foyer",     -1.50, -7.20, 3.36, 2.2, 2.2, 340),
        ("KDR_L_F1_Library",   -0.60, -11.5, 3.36, 2.6, 2.4, 360),
        ("KDR_L_F1_Great_S",   -2.40, -1.60, 3.36, 2.8, 2.6, 420),
        ("KDR_L_F1_Great_N",   -2.40,  2.20, 3.36, 2.8, 2.6, 420),
        ("KDR_L_F1_Dining_S",   3.45, -1.80, 3.36, 2.4, 2.8, 380),
        ("KDR_L_F1_Dining_N",   3.45,  2.20, 3.36, 2.4, 2.8, 380),
        ("KDR_L_F1_Kitchen",    3.40,  9.50, 3.36, 2.8, 3.2, 460),
        ("KDR_L_F1_Billiards", -2.70,  8.35, 3.36, 2.8, 3.0, 400),
    ]
    for nm, lu, lv, lz, sx, sy, en in lights_f1:
        add_area_light(nm, col, root, lu, lv, lz, sx, sy, en)

    return mb.to_object(col, root, recalc=False), pr.to_object(col, root, recalc=False)
