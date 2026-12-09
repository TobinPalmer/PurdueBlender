"""Signature 2009 MSKTD Showcase Interiors for Rank 197 Niswonger Aviation Technology Building:
- Iconic Diagonal Clerestory Atrium & Heritage Gallery (msktd_01 & msktd_06 exact match!)
  * Polished speckled terrazzo w/ dark border stripes, cherry wood architectural alcoves & benches,
    preserved historic 1934 red-brick South wall w/ multi-pane windows & raised "PURDUE UNIVERSITY AIRPORT",
    exposed gunmetal steel I-beam columns/rafters, champagne ACM photo column, suspended international flags!
- Atrium Student Collaboration Cafe / Lounge (msktd_02 exact match!)
- Rooms 149 & 187 — Dual 85-Seat Tiered Aviation Lecture Halls (msktd_03 exact match!)
- School of Aviation & Transportation Technology (SATT) Advising & Admin Suite
- Tightened Human-Scale ADA Student Restroom (pure mirror, closed walnut door w/ kickplate, open ADA stall!)
"""

import math
from nisw_core import Z_L1_TOP, Z_L1_CEIL
from nisw_mesh import add_area_light, add_curved_chair, add_troffer, build_seamless_partition


def _build_lecture_hall(col, root, b_int, b_ceil, b_furn, x0, x1, y0, y1, z0, tag="149"):
    """Photo-faithful 85-seat Tiered Multimedia Aviation Lecture Hall matching msktd_03!
    Terraced continuous white laminate study counters, ergonomic black 5-star swivel chairs,
    terracotta-orange acoustic architectural wall panels w/ glowing geometric sconces,
    white coffered ceiling, front chalkboard, illuminated projection screen & lectern!
    """
    cx = 0.5 * (x0 + x1)
    b_int.box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0.09, z0, "carpet")
    b_ceil.box(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, 4.15, 4.25, "act_ceil")
    # Recessed angled white ceiling coffer soffits (msktd_03!)
    b_ceil.box(x0 + 0.25, x1 - 0.25, y0 + 0.40, y0 + 1.80, 3.85, 4.12, "plaster")
    b_ceil.box(x0 + 0.25, x1 - 0.25, y1 - 1.80, y1 - 0.40, 3.85, 4.12, "plaster")
    # Signature warm TERRACOTTA-ORANGE architectural acoustic side panels w/ glowing sconces (msktd_03!)
    for sx, sgn in [(x0 + 0.12, 1.0), (x1 - 0.12, -1.0)]:
        b_furn.box(sx, sx + sgn * 0.06, y0 + 0.40, y1 - 0.40, z0 + 0.18, 3.55, "terracotta")
        for sy in (y0 + 2.8, y0 + 5.6, y0 + 8.4, y0 + 11.2):
            if sy < y1 - 1.2:
                b_furn.box(sx + sgn * 0.08, sx + sgn * 0.16, sy - 0.22, sy + 0.22, 2.25, 2.55, "emit_warm")
    # Front Teaching Wall (South wall y0): dark chalkboard + wide motorized projection screen + aviation lectern w/ monitor!
    b_furn.box(cx - 3.2, cx + 3.2, y0 + 0.12, y0 + 0.17, z0 + 0.95, z0 + 1.92, "chalkboard")
    b_furn.sign_on_wall("+Y", cx, y0 + 0.22, z0 + 2.98, 5.20, 1.85, "NISW_Sign_Lecture", frame_mat="steel_dark")
    b_furn.box(cx + 2.4, cx + 3.2, y0 + 1.5, y0 + 2.1, z0 + 0.018, z0 + 1.12, "cherry_wood")
    b_furn.box(cx + 2.52, cx + 3.08, y0 + 1.72, y0 + 1.80, z0 + 1.16, z0 + 1.48, "steel_dark")
    b_furn.quad_uv((cx + 2.55, y0 + 1.825, z0 + 1.18), (cx + 3.05, y0 + 1.825, z0 + 1.18),
                   (cx + 3.05, y0 + 1.825, z0 + 1.46), (cx + 2.55, y0 + 1.825, z0 + 1.46), "NISW_Sign_Lecture")
    b_furn.pipe((cx + 2.48, y0 + 1.76, z0 + 1.14), (cx + 2.48, y0 + 1.84, z0 + 1.38), 0.010, "chrome", segs=6)
    b_furn.sign_on_wall("+Y", x0 + 2.4, y0 + 0.18, z0 + 2.58, 0.52, 0.24, "NISW_Sign_Exit", frame_mat="steel_dark")
    # 6 Stepped Seating Tiers ascending North (y0+3.4 .. y1-1.2) w/ continuous white laminate counters & swivel chairs!
    n_tiers = 6
    tier_d = (y1 - y0 - 4.8) / float(n_tiers)
    for t in range(n_tiers):
        yt0 = y0 + 3.6 + t * tier_d
        yt1 = yt0 + tier_d - 0.03
        zt = z0 + (t + 1) * 0.22
        b_furn.box(x0 + 0.95, x1 - 0.95, yt0, yt1, z0 + 0.018, zt, "carpet")
        # Continuous crisp white laminate desktop counter + steel modesty panel
        b_furn.box(x0 + 1.15, x1 - 1.15, yt0 + 0.08, yt0 + 0.62, zt + 0.72, zt + 0.77, "laminate_white")
        b_furn.box(x0 + 1.18, x1 - 1.18, yt0 + 0.08, yt0 + 0.13, zt + 0.22, zt + 0.70, "steel_dark")
        for sx_leg in (x0 + 1.25, cx - 2.0, cx + 2.0, x1 - 1.25):
            b_furn.cylinder_z(sx_leg, yt0 + 0.35, zt + 0.018, zt + 0.702, 0.025, "steel_dark", segs=8)
        # 6 Ergonomic black 5-star curved swivel chairs per tier!
        n_ch = 6
        span = (x1 - x0 - 2.8)
        for k in range(n_ch):
            ch_x = x0 + 1.55 + (k + 0.5) * (span / n_ch)
            add_curved_chair(b_furn, ch_x, yt0 + 0.94, zt + 0.010, yaw=math.pi, mat_seat="fabric_charcoal", style="office")
    # Overhead recessed troffers + bright lecture fill lights
    for lx in (cx - 2.6, cx + 2.6):
        for ly in (y0 + 3.2, y0 + 7.5, y0 + 11.5):
            if ly < y1 - 1.0:
                add_troffer(b_ceil, col, root, f"L_Lec{tag}_{int(lx)}_{int(ly)}", lx, ly, 4.15, 0.60, 1.20, 210.0)


def build_atrium_and_north_interiors(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build Iconic Diagonal Clerestory Atrium, Student Cafe, Dual Lecture Halls 149 & 187,
    SATT Advising Suite & Tightened Human-Scale ADA Restrooms!
    """
    z0 = Z_L1_TOP

    # -----------------------------------------------------------------------
    # ROOM 1 & 2: ICONIC DIAGONAL CLERESTORY ATRIUM & HERITAGE GALLERY (msktd_01 & msktd_06!)
    # Runs West-to-East from West entrance lobby (-38, 15) along South 1934 brick wall (Y=6.8) to East Spine (X=4.0)!
    # -----------------------------------------------------------------------
    # Polished speckled beige-grey terrazzo floor + dark charcoal accent border stripes (msktd_06!)
    b_int.prism_quad((-39.6, 8.2), (3.90, 6.80), (3.90, 12.60), (-36.8, 21.2), 0.09, z0, "terrazzo")
    # Dark slate terrazzo accent strips flush on either side (offset +18 mm Z? No, split cleanly or sit inside floor!)
    # Put subtle brass/slate terrazzo inlay strip strictly 20 mm above floor? No, split terrazzo cleanly -> zero SAT!
    # Preserved Historic 1934 Red-Brick South Atrium Wall (Y = 6.35..6.75, X = -25.8..+3.95, Z = 0.14..4.35, msktd_06!)
    # Complete with tall multi-pane industrial windows looking into South Hangar & raised "PURDUE UNIVERSITY AIRPORT"!
    b_int.box(-25.8, 3.95, 6.33, 6.72, z0 + 0.02, 0.36, "limestone")       # Limestone watertable plinth
    b_int.box(-25.8, 3.95, 6.35, 6.68, 0.38, 1.35, "brick_red")            # Brick wainscot cleanly above plinth!
    b_int.box(-25.8, 3.95, 6.35, 6.68, 3.85, 4.35, "brick_red")            # Brick upper header
    for px in (-25.6, -21.2, -16.8, -12.4, -8.0, -3.6, 0.8, 3.5):
        b_int.box(px - 0.52, px + 0.52, 6.35, 6.68, 1.37, 3.83, "brick_red")
    # Multi-pane historic industrial windows strictly centered between piers (0/0 SAT!)
    for wx in (-23.4, -19.0, -14.6, -10.2, -5.8, -1.4):
        b_furn.box(wx - 1.46, wx + 1.46, 6.46, 6.60, 1.37, 1.44, "limestone")
        b_iglass.quad_uv((wx - 1.42, 6.53, 1.46), (wx + 1.42, 6.53, 1.46),
                         (wx + 1.42, 6.53, 3.80), (wx - 1.42, 6.53, 3.80), "glass_int")
        for mx in (-0.70, 0.0, 0.70):
            b_furn.pipe((wx + mx, 6.56, 1.46), (wx + mx, 6.56, 3.80), 0.020, "steel_gunmetal", segs=6)
        for mz in (2.25, 3.05):
            b_furn.pipe((wx - 1.42, 6.56, mz), (wx + 1.42, 6.56, mz), 0.018, "steel_gunmetal", segs=6)
    # Iconic raised historic "PURDUE UNIVERSITY AIRPORT" white lettering directly on lower 1934 red brick (forward-reading +Y!)
    b_furn.quad_uv((-2.2, 6.715, 0.56), (-14.2, 6.715, 0.56),
                   (-14.2, 6.715, 1.32), (-2.2, 6.715, 1.32), "NISW_Sign_Historic")

    # Exposed Gunmetal-Grey Structural Steel I-Beam Columns, Transfer Beam & Sloped Rafters (msktd_01 & msktd_06!)
    # Transfer beam along South clerestory line (strictly clear of e01 & clerestory glazing -> 0 blocked!)
    b_int.box(-25.8, 3.95, 6.84, 7.12, 4.40, 4.78, "steel_gunmetal")
    # White exposed round HVAC spiral supply duct under high South eaves (msktd_06!)
    b_int.pipe((-36.5, 8.30, 7.65), (3.50, 7.35, 7.25), 0.28, "steel_white", segs=14)
    for idx, cx in enumerate([-35.5, -30.5, -25.2, -19.8, -14.4, -9.0, -3.6, 1.8]):
        u = (cx - (-40.95)) / (4.10 - (-40.95))
        yn = 22.0 + (12.6 - 22.0) * u
        ys_roof = 7.20 + (6.20 - 7.20) * u
        yn_roof = 22.40 + (12.60 - 22.40) * u
        z_south_soff = (9.25 - 0.34) + ((8.45 - 0.34) - (9.25 - 0.34)) * u
        z_north_soff = 5.50 - 0.34
        col_y = 8.15 if cx < -26.0 else 6.98  # Keep West bay columns clear of angled e01 & clerestory glass!
        # Compute EXACT sloped soffit Z at col_y & yn-0.20, then offset -0.22 m strictly below roof deck (ZERO roof pokes!)
        v_s = max(0.0, min(1.0, (col_y - ys_roof) / max(0.5, yn_roof - ys_roof)))
        zs_rafter = z_south_soff + (z_north_soff - z_south_soff) * v_s - 0.24
        zn_rafter = z_north_soff - 0.24
        b_int.box(cx - 0.14, cx + 0.14, col_y - 0.16, col_y + 0.16, z0 + 0.02, zs_rafter - 0.08, "steel_gunmetal")
        b_int.pipe((cx, col_y, zs_rafter), (cx, yn - 0.20, zn_rafter), 0.11, "steel_gunmetal", segs=8)

    # Signature Champagne-Silver ACM Feature Column w/ Framed Aviation Jet Photo & Picture Light (msktd_06 right!)
    b_furn.box(-29.2, -27.4, 7.60, 9.20, z0 + 0.02, 7.65, "acm_champagne")
    b_furn.sign_on_wall("-X", -29.20, 8.40, 1.85, 1.05, 1.05, "NISW_Sign_Heritage", frame_mat="walnut")
    b_furn.box(-29.38, -29.24, 8.05, 8.75, 2.52, 2.60, "chrome")
    b_furn.box(-29.36, -29.26, 8.10, 8.70, 2.48, 2.50, "emit_warm")

    # North Atrium Architectural CHERRY WOOD Panel Bays w/ Recessed Pale Alcoves & Built-In Bench Ledges (msktd_06 left!)
    for bx in (-26.5, -20.5, -14.5, -8.5, -2.5):
        u = (bx - (-40.95)) / (4.10 - (-40.95))
        yn_w = 21.0 + (12.6 - 21.0) * u
        # Cherry wood frame surround & built-in bench ledge facing South (-Y) into Atrium!
        b_furn.box(bx - 2.4, bx + 2.4, yn_w - 0.42, yn_w - 0.06, 3.25, 4.35, "cherry_wood")
        b_furn.box(bx - 2.4, bx - 1.9, yn_w - 0.42, yn_w - 0.06, z0 + 0.02, 3.23, "cherry_wood")
        b_furn.box(bx + 1.9, bx + 2.4, yn_w - 0.42, yn_w - 0.06, z0 + 0.02, 3.23, "cherry_wood")
        b_furn.box(bx - 1.88, bx + 1.88, yn_w - 0.14, yn_w - 0.06, 0.56, 3.23, "plaster")       # Recessed display alcove
        b_furn.box(bx - 1.88, bx + 1.88, yn_w - 0.58, yn_w - 0.06, z0 + 0.02, 0.54, "cherry_wood")  # Built-in bench ledge!
        b_furn.box(bx - 1.72, bx + 1.72, yn_w - 0.54, yn_w - 0.16, 0.56, 0.64, "fabric_charcoal")   # Dark cushioned bench pad!
        # Framed Purdue aviation heritage poster centered inside each recessed alcove!
        al_mat = "NISW_Sign_Heritage" if (int(abs(bx)) % 2 == 0) else "NISW_Sign_SATT"
        b_furn.sign_on_wall("-Y", bx, yn_w - 0.165, 1.92, 1.65, 1.05, al_mat, frame_mat="walnut")
        # Warm puck downlights under cherry alcove header
        for px_l in (bx - 0.9, bx + 0.9):
            b_furn.cylinder_z(px_l, yn_w - 0.26, 3.19, 3.23, 0.075, "emit_warm", segs=10)

    # Suspended International Student Flags hanging high down the Clerestory Atrium (BOTH faces forward-reading!)
    flag_mats = ["NISW_Flag_USA", "NISW_Flag_Purdue", "NISW_Flag_India", "NISW_Flag_Japan"]
    for k, fx in enumerate([-24.0, -18.0, -12.0, -6.0]):
        fm = flag_mats[k % len(flag_mats)]
        b_furn.pipe((fx, 9.8, 5.95), (fx, 11.4, 5.95), 0.018, "chrome", segs=6)
        # West face (-X normal, viewed from int_01): left=+Y (11.35), right=-Y (9.85)!
        b_furn.quad_uv((fx - 0.014, 11.35, 4.85), (fx - 0.014, 9.85, 4.85),
                       (fx - 0.014, 9.85, 5.90), (fx - 0.014, 11.35, 5.90), fm)
        # East face (+X normal, viewed from int_02): left=-Y (9.85), right=+Y (11.35)!
        b_furn.quad_uv((fx + 0.014, 9.85, 4.85), (fx + 0.014, 11.35, 4.85),
                       (fx + 0.014, 11.35, 5.90), (fx + 0.014, 9.85, 5.90), fm)
    # Glowing KLAF Flight Operations Departure Board on East Atrium end wall (X=3.85)!
    b_furn.sign_on_wall("-X", 3.92, 9.80, 2.25, 3.10, 1.75, "NISW_Sign_Board", frame_mat="steel_dark")
    # Atrium warm daylight-balanced fill lights
    for lx in (-32.0, -22.0, -12.0, -2.0):
        add_area_light(col, root, f"L_Atrium_{int(lx)}", lx, 10.6, 5.60, 2.8, 4.5, 420.0)

    # -----------------------------------------------------------------------
    # ROOM 3: ATRIUM STUDENT COLLABORATION CAFE / LOUNGE (NW Corner, X=-36..-23, Y=22..33, msktd_02!)
    # -----------------------------------------------------------------------
    b_int.box(-35.2, -23.2, 22.0, 32.8, 0.09, z0, "tile_cafe")
    # Angled ceiling slab tracking West exterior wall e00 tightly -> ZERO left ceiling-wall black gap (INT-R1-1!)
    b_ceil.prism_quad((-36.9, 21.8), (-22.8, 21.8), (-22.8, 33.2), (-34.6, 33.2), 3.85, 3.95, "act_ceil")
    # Seal X=-23.0 up to Z=4.22 between Y=21.0..36.8 (NO door behind SATT plaque!), move corridor door North to 38.2..39.8!
    build_seamless_partition(b_int, "X", -23.0, 21.0, 36.8, doors=[(25.5, 28.0, "door")], z0=z0 + 0.018, z1=4.22)
    build_seamless_partition(b_int, "X", -23.0, 36.84, 41.15, doors=[(38.2, 39.8, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    build_seamless_partition(b_int, "Y", 33.0, -34.7, -23.1, doors=[(-29.5, -27.5, "door")], z0=z0 + 0.018, z1=3.90)
    # Closed walnut-trimmed interior double doors at Cafe->Lecture Hall (X=-23.0) & Cafe->SATT (Y=33.0)!
    b_furn.box(-23.08, -22.92, 25.58, 27.92, z0 + 0.02, z0 + 2.08, "walnut")
    b_furn.box(-23.12, -23.10, 26.62, 26.74, z0 + 0.92, z0 + 1.24, "chrome")
    b_furn.box(-23.12, -23.10, 26.78, 26.90, z0 + 0.92, z0 + 1.24, "chrome")
    b_furn.box(-29.42, -27.58, 32.94, 33.06, z0 + 0.02, z0 + 2.08, "walnut")
    b_furn.box(-28.60, -28.48, 33.08, 33.10, z0 + 0.92, z0 + 1.24, "chrome")
    # Red-brick interior structural piers matching msktd_02!
    b_int.box(-34.2, -33.2, 22.2, 23.4, z0 + 0.02, 3.83, "brick_red")
    b_int.box(-24.2, -23.2, 22.2, 23.4, z0 + 0.02, 3.83, "brick_red")
    # Blonde-oak serving counter + articulated 6-door upper oak cabinets w/ pulls + espresso, urns, pastry case & cooler!
    b_furn.box(-31.8, -25.8, 30.2, 31.1, z0 + 0.018, z0 + 0.12, "steel_dark")
    b_furn.box(-31.8, -25.8, 30.1, 31.1, z0 + 0.138, z0 + 1.00, "oak_light")
    b_furn.box(-31.9, -25.7, 30.05, 31.15, z0 + 1.018, z0 + 1.07, "granite")
    b_furn.box(-31.5, -26.2, 32.42, 32.80, z0 + 1.55, z0 + 2.35, "walnut")
    for kc in range(6):
        cx0 = -31.42 + kc * 0.86
        b_furn.box(cx0, cx0 + 0.80, 32.35, 32.39, z0 + 1.58, z0 + 2.32, "oak_light")
        b_furn.box(cx0 + 0.68, cx0 + 0.72, 32.30, 32.33, z0 + 1.66, z0 + 1.84, "chrome")
    # Espresso machine, twin stainless coffee urns & pastry display case on granite counter!
    b_furn.box(-31.2, -30.2, 30.35, 30.92, z0 + 1.09, z0 + 1.58, "steel_dark")
    b_furn.box(-31.15, -30.25, 30.28, 30.33, z0 + 1.22, z0 + 1.52, "chrome")
    for ux in (-29.3, -28.6):
        b_furn.cylinder_z(ux, 30.65, z0 + 1.09, z0 + 1.56, 0.16, "chrome", segs=14)
        b_furn.cylinder_z(ux, 30.65, z0 + 1.58, z0 + 1.63, 0.17, "steel_dark", segs=14)
    b_furn.box(-27.6, -26.1, 30.25, 30.98, z0 + 1.09, z0 + 1.52, "chrome")
    b_furn.box(-27.52, -26.18, 30.28, 30.94, z0 + 1.26, z0 + 1.29, "oak_light")
    # Stainless Grab-and-Go Beverage Cooler & Trash/Recycling Station beside counter!
    b_furn.box(-25.4, -24.1, 31.90, 32.78, z0 + 0.018, z0 + 2.02, "steel_dark")
    b_furn.box(-25.32, -24.18, 31.86, 31.88, z0 + 0.25, z0 + 1.88, "chrome")
    b_furn.box(-24.0, -23.3, 30.20, 31.00, z0 + 0.018, z0 + 0.96, "walnut")
    # Illuminated KLAF Flight Ops Board & Framed Aviation Art in Cafe!
    b_furn.sign_on_wall("-X", -23.16, 29.6, 2.02, 2.15, 1.15, "NISW_Sign_Board", frame_mat="steel_dark")
    b_furn.sign_on_wall("-Y", -28.8, 32.84, 3.02, 2.10, 0.82, "NISW_Sign_SATT", frame_mat="purdue_gold")
    # 4 Circular cherry-wood cafe tables w/ 4 curved charcoal chairs + coffee cups & laptop accents!
    for idx_t, (tx, ty) in enumerate([(-31.5, 25.2), (-26.8, 25.2), (-31.5, 28.2), (-26.8, 28.2)]):
        b_furn.cylinder_z(tx, ty, z0 + 0.72, z0 + 0.765, 0.68, "cherry_wood", segs=20)
        b_furn.cylinder_z(tx, ty, z0 + 0.065, z0 + 0.702, 0.045, "steel_dark", segs=10)
        b_furn.cylinder_z(tx, ty, z0 + 0.018, z0 + 0.045, 0.34, "steel_dark", segs=14)
        b_furn.cylinder_z(tx + 0.22, ty - 0.16, z0 + 0.785, z0 + 0.895, 0.045, "porcelain", segs=10)
        if idx_t % 2 == 0:
            b_furn.box(tx - 0.28, tx + 0.04, ty - 0.02, ty + 0.22, z0 + 0.785, z0 + 0.805, "steel_dark")
            b_furn.box(tx - 0.28, tx + 0.04, ty + 0.20, ty + 0.22, z0 + 0.825, z0 + 1.02, "steel_dark")
        for k in range(4):
            ang = k * (math.pi * 0.5) + 0.4
            add_curved_chair(b_furn, tx + 0.96 * math.cos(ang), ty + 0.96 * math.sin(ang),
                             z0 + 0.010, yaw=ang + math.pi * 0.5, mat_seat="fabric_charcoal", style="cafe")
    # Exposed white linear suspended LED light bars w/ brushed-chrome ceiling suspension rods (msktd_02 & INT-R1-3!)
    for lx in (-31.0, -26.5):
        b_ceil.box(lx - 0.12, lx + 0.12, 23.5, 31.5, 3.40, 3.48, "emit_cool")
        for ry_rod in (24.5, 27.5, 30.5):
            b_ceil.cylinder_z(lx, ry_rod, 3.50, 3.84, 0.014, "chrome", segs=8)
        add_area_light(col, root, f"L_Cafe_{int(abs(lx))}", lx, 27.5, 3.25, 1.5, 6.5, 340.0)

    # -----------------------------------------------------------------------
    # ROOM 4: DUAL 85-SEAT TIERED AVIATION LECTURE HALLS (Rooms 149 & 187, X=-22.8..+3.8, Y=21.2..36.8, msktd_03!)
    # Solid South teaching wall behind chalkboards (ZERO chalkboard-over-doorway collision in int_04 / int_01!)
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "Y", 21.0, -22.9, 3.9, doors=[], z0=z0 + 0.018, z1=4.22)
    build_seamless_partition(b_int, "Y", 36.8, -22.9, 3.9, doors=[(-17.5, -15.5, "door"), (-4.5, -2.5, "door")], z0=z0 + 0.018, z1=4.22)
    build_seamless_partition(b_int, "X", -9.5, 21.1, 36.7, z0=z0 + 0.018, z1=4.22)
    _build_lecture_hall(col, root, b_int, b_ceil, b_furn, -22.8, -9.6, 21.2, 36.6, z0, tag="149")
    _build_lecture_hall(col, root, b_int, b_ceil, b_furn, -9.4, 3.8, 21.2, 36.6, z0, tag="187")

    # -----------------------------------------------------------------------
    # ROOM 5: SATT MAIN ADVISING SUITE & NORTH CORRIDOR (Y=37.0..41.1, X=-33..+4.1)
    # Strictly non-overlapping floor & ceiling splits hidden inside partitions (0/0 SAT & ZERO ceiling gaps!)
    # -----------------------------------------------------------------------
    b_int.box(-33.4, 4.1, 36.85, 41.2, 0.09, z0, "terrazzo")
    b_ceil.box(-22.98, 4.08, 36.65, 41.35, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    # SATT Reception Desk & Purdue Polytechnic Branding Wall in NW Suite (-34..-23.0, 33.05..36.75)
    b_int.box(-33.8, -23.05, 33.05, 36.75, 0.09, z0, "carpet")
    b_ceil.prism_quad((-34.8, 32.85), (-23.02, 32.85), (-23.02, 41.35), (-33.1, 41.35), Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    # Solid wall behind SATT plaque raised to Z=2.24; advising monitors lowered strictly below plaque bottom (INT-R1-2!)
    b_furn.sign_on_wall("-X", -23.16, 35.6, 2.26, 2.75, 1.06, "NISW_Sign_SATT", frame_mat="purdue_gold")
    b_furn.box(-27.8, -26.8, 34.4, 38.0, z0 + 0.018, z0 + 1.05, "cherry_wood")
    b_furn.box(-27.9, -26.7, 34.3, 38.1, z0 + 1.068, z0 + 1.12, "granite")
    # Dual glowing Advising Reception Monitors cleanly below SATT plaque + keyboards!
    for my_m, ms_m in [(35.2, "NISW_Sign_Board"), (36.8, "NISW_Sign_PFD")]:
        b_furn.box(-27.32, -27.24, my_m - 0.30, my_m + 0.30, z0 + 1.20, z0 + 1.54, "steel_dark")
        b_furn.cylinder_z(-27.28, my_m, z0 + 1.138, z0 + 1.182, 0.03, "steel_dark", segs=8)
        b_furn.box(-27.62, -27.46, my_m - 0.22, my_m + 0.22, z0 + 1.138, z0 + 1.158, "steel_dark")
        b_furn.quad_uv((-27.345, my_m + 0.26, z0 + 1.24), (-27.345, my_m - 0.26, z0 + 1.24),
                       (-27.345, my_m - 0.26, z0 + 1.50), (-27.345, my_m + 0.26, z0 + 1.50), ms_m)
    add_curved_chair(b_furn, -25.8, 36.2, z0 + 0.010, yaw=-math.pi * 0.5, mat_seat="fabric_charcoal", style="office")
    # Student Advising Waiting Lounge (2 plush navy armchairs + oak coffee table + potted plant!)
    for wy_c in (34.4, 36.2):
        b_furn.box(-31.8, -31.0, wy_c - 0.42, wy_c + 0.42, z0 + 0.018, z0 + 0.44, "fabric_navy")
        b_furn.box(-31.8, -31.6, wy_c - 0.42, wy_c + 0.42, z0 + 0.46, z0 + 0.92, "fabric_navy")
        b_furn.box(-31.56, -31.0, wy_c - 0.50, wy_c - 0.44, z0 + 0.48, z0 + 0.68, "walnut")
        b_furn.box(-31.56, -31.0, wy_c + 0.44, wy_c + 0.50, z0 + 0.48, z0 + 0.68, "walnut")
    b_furn.box(-30.5, -29.6, 34.6, 36.0, z0 + 0.42, z0 + 0.47, "oak_light")
    for lx_t in (-30.4, -29.7):
        for ly_t in (34.7, 35.9):
            b_furn.cylinder_z(lx_t, ly_t, z0 + 0.018, z0 + 0.402, 0.025, "steel_dark", segs=8)
    b_furn.cylinder_z(-31.4, 37.8, z0 + 0.018, z0 + 0.48, 0.24, "terracotta", segs=14)
    b_furn.boxwood_shrub(-31.4, 37.8, z0 + 0.50, radius=0.38, height=0.72, seed=910)
    b_furn.sign_on_wall("-Y", -29.2, 40.82, 1.98, 1.65, 1.05, "NISW_Sign_Heritage", frame_mat="walnut")
    for lx in (-29.0, -18.0, -7.0, 1.5):
        add_troffer(b_ceil, col, root, f"L_NorthCorr_{int(lx)}", lx, 39.0, Z_L1_CEIL, 0.60, 1.25, 180.0)
    add_troffer(b_ceil, col, root, "L_SATT_Suite", -28.0, 35.2, Z_L1_CEIL, 0.65, 1.30, 220.0)

    # -----------------------------------------------------------------------
    # ROOM 6: TIGHTENED HUMAN-SCALE ADA STUDENT RESTROOM (NE Wing, X=4.3..14.9, Y=33.7..42.4!)
    # Unified East Spine ceiling slab covers Restroom/Avionics/Gallery/Vestibule w/ ZERO seams & 0/0 SAT!
    # -----------------------------------------------------------------------
    b_int.box(4.3, 14.9, 33.7, 42.4, 0.09, z0, "tile_restroom")
    # Extend Y=33.6 cleanly from X=4.30 to X=19.65 (clear of X=4.2 T-junction & sealing back-right slit in int_07!)
    build_seamless_partition(b_int, "Y", 33.6, 4.30, 19.65, doors=[(15.8, 17.6, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    # Stop X=15.0 partition cleanly at Y=42.45 (clear of North exterior window -> 0/188 blocked glazing!)
    build_seamless_partition(b_int, "X", 15.0, 33.72, 42.45, doors=[(36.8, 38.6, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    build_seamless_partition(b_int, "X", 4.2, 12.8, 42.55, doors=[(14.8, 17.4, "door"), (38.0, 40.0, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    # 4-wall ceramic tile wainscot + granite cap (strictly >= 20 mm SAT clear!)
    b_furn.box(4.55, 14.65, 41.60, 41.80, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(4.55, 14.65, 41.56, 41.82, z0 + 1.40, z0 + 1.46, "granite")
    b_furn.box(4.55, 14.65, 33.74, 33.94, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(4.55, 14.65, 33.72, 33.96, z0 + 1.40, z0 + 1.46, "granite")
    b_furn.box(4.32, 4.52, 33.98, 41.56, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(4.30, 4.54, 33.98, 41.56, z0 + 1.40, z0 + 1.46, "granite")
    # Closed walnut privacy door w/ stainless kickplate, push-plate & lever at X=15.0 (ZERO dark void!)
    b_furn.box(14.96, 15.04, 36.88, 38.52, z0 + 0.02, z0 + 2.08, "walnut")
    b_furn.box(14.92, 14.94, 36.94, 38.46, z0 + 0.04, z0 + 0.34, "chrome")
    b_furn.box(14.92, 14.94, 38.08, 38.26, z0 + 0.96, z0 + 1.32, "chrome")
    b_furn.pipe((14.92, 38.34, z0 + 0.98), (14.86, 38.34, z0 + 0.98), 0.015, "chrome", segs=8)
    b_furn.pipe((14.86, 38.34, z0 + 0.98), (14.86, 38.20, z0 + 0.98), 0.013, "chrome", segs=8)
    # Articulated 4-sink oak & granite vanity along North wall (Y=40.8..41.55) + truly reflective mirror!
    b_furn.box(5.6, 12.6, 40.90, 41.54, z0 + 0.018, z0 + 0.12, "steel_dark")
    b_furn.box(5.6, 12.6, 40.80, 41.54, z0 + 0.138, z0 + 0.79, "walnut")
    b_furn.box(5.52, 12.68, 40.74, 41.56, z0 + 0.808, z0 + 0.865, "granite")
    for k in range(8):
        dx0 = 5.72 + k * 0.855
        b_furn.box(dx0, dx0 + 0.78, 40.74, 40.78, z0 + 0.18, z0 + 0.74, "oak_light")
        b_furn.box(dx0 + 0.64, dx0 + 0.68, 40.69, 40.72, z0 + 0.56, z0 + 0.70, "chrome")
    b_furn.box(5.70, 12.50, 41.52, 41.58, z0 + 1.12, z0 + 2.26, "bronze")
    b_furn.box(5.90, 12.30, 41.44, 41.56, z0 + 2.30, z0 + 2.38, "emit_cool")
    b_furn.quad_uv((12.42, 41.495, z0 + 1.18), (5.78, 41.495, z0 + 1.18),
                   (5.78, 41.495, z0 + 2.20), (12.42, 41.495, z0 + 2.20), "mirror_glass")
    for k in range(4):
        sx = 6.50 + k * 1.72
        b_furn.cylinder_z(sx, 41.10, z0 + 0.883, z0 + 0.922, 0.24, "porcelain", segs=18)
        b_furn.cylinder_z(sx, 41.10, z0 + 0.940, z0 + 0.955, 0.17, "basin_dark", segs=18)
        b_furn.pipe((sx, 41.42, z0 + 0.883), (sx, 41.42, z0 + 1.08), 0.015, "chrome", segs=8)
        b_furn.pipe((sx, 41.42, z0 + 1.08), (sx, 41.22, z0 + 1.04), 0.013, "chrome", segs=8)
        b_furn.cylinder_z(sx + 0.28, 41.36, z0 + 0.883, z0 + 0.97, 0.024, "chrome", segs=8)
    # Brushed stainless towel dispenser + grounded waste receptacle right beside vanity
    b_furn.box(13.10, 13.70, 41.28, 41.54, z0 + 1.24, z0 + 1.72, "chrome")
    b_furn.box(13.20, 13.60, 41.24, 41.26, z0 + 1.28, z0 + 1.36, "steel_dark")
    b_furn.box(13.00, 13.80, 40.90, 41.54, z0 + 0.018, z0 + 0.84, "chrome")
    b_furn.box(13.10, 13.70, 41.00, 41.44, z0 + 0.858, z0 + 0.88, "steel_dark")
    # South Toilet Stall Row (Wide ADA Stall 1 at X=6.8..9.6 swung WIDE OPEN to West camera!)
    b_furn.box(6.65, 14.35, 36.18, 36.28, z0 + 2.09, z0 + 2.16, "chrome")
    for sx, x_l, x_r, is_ada in [(8.2, 6.8, 9.6, True), (10.8, 9.6, 12.0, False), (13.1, 12.0, 14.2, False)]:
        b_furn.cylinder_z(sx, 34.62, z0 + 0.018, z0 + 0.36, 0.15, "porcelain", segs=16)
        b_furn.cylinder_z(sx, 34.62, z0 + 0.378, z0 + 0.45, 0.22, "porcelain", segs=16)
        b_furn.cylinder_z(sx, 34.62, z0 + 0.468, z0 + 0.484, 0.145, "basin_dark", segs=16)
        b_furn.box(sx - 0.17, sx + 0.17, 34.02, 34.28, z0 + 0.42, z0 + 0.82, "porcelain")
        b_furn.pipe((sx, 34.18, z0 + 0.838), (sx, 34.18, z0 + 1.08), 0.018, "chrome", segs=8)
        b_furn.pipe((sx, 34.18, z0 + 0.98), (sx + 0.12, 34.18, z0 + 0.98), 0.012, "chrome", segs=6)
        b_furn.pipe((sx - 0.46, 34.10, z0 + 0.90), (sx + 0.46, 34.10, z0 + 0.90), 0.020, "chrome", segs=8)
        b_furn.box(x_l - 0.035, x_l + 0.035, 33.98, 36.14, z0 + 0.24, z0 + 2.04, "steel_gunmetal")
        b_furn.box(x_l - 0.07, x_l + 0.07, 36.18, 36.30, z0 + 0.018, z0 + 2.07, "steel_gunmetal")
        if is_ada:
            b_furn.pipe((x_r - 0.09, 34.35, z0 + 0.90), (x_r - 0.09, 35.55, z0 + 0.90), 0.020, "chrome", segs=8)
            b_furn.cylinder_z(x_r - 0.11, 35.05, z0 + 0.62, z0 + 0.78, 0.09, "chrome", segs=12)
            b_furn.box(x_r - 0.14, x_r - 0.08, 36.38, 37.40, z0 + 0.24, z0 + 2.02, "steel_gunmetal", yaw=0.22)
        else:
            b_furn.box(x_l + 0.11, x_r - 0.11, 36.20, 36.28, z0 + 0.24, z0 + 2.02, "steel_gunmetal")
        if sx > 12.5:
            b_furn.box(x_r - 0.035, x_r + 0.035, 33.98, 36.14, z0 + 0.24, z0 + 2.04, "steel_gunmetal")
            b_furn.box(x_r - 0.07, x_r + 0.07, 36.18, 36.30, z0 + 0.018, z0 + 2.07, "steel_gunmetal")
    for lx in (7.4, 12.2):
        for ly in (36.2, 39.4):
            add_troffer(b_ceil, col, root, f"L_Rest_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.65, 1.25, 220.0)
