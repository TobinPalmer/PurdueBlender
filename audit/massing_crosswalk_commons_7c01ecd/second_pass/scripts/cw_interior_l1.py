"""Photo-faithful Level 1 Showcase Interiors for Rank 205: Crosswalk Commons (925 Hilltop Dr):
- 2-Story Grand Great Room & Fireplace Lounge + Ping-Pong Bay (cw_web_08, 13, 15, 16, 17, 18!)
- South Game & Conversation Lounge w/ Billiards Table & Umbrella Patio View (cw_web_20!)
- Main Welcome Lobby w/ Curved Cherry Reception Desk, Teal Accent & Logo Wall (cw_web_14!)
- Terracotta Community Cafe / Bistro Lounge & Pass-Through Kitchenette (cw_web_11, 19!)
- International Seminar & Study Room, 4-Wall Subway-Tiled ADA Restroom, 1F Laundry & West Suites!
"""

import math
from cw_core import Z_L1_TOP, Z_L1_CEIL, Z_L2_CEIL
from cw_mesh import (
    add_area_light, add_baseboard, add_curved_chair, add_sofa, add_troffer, build_partition,
)


def _add_ping_pong_table(b, cu, cv, z0):
    """Regulation Ping-Pong table w/ navy top, white lines, open mesh net & 2 red paddles (cw_web_17!)."""
    b.box(cu - 1.37, cu + 1.37, cv - 0.76, cv + 0.76, z0 + 0.73, z0 + 0.77, "pingpong_blue")
    # Crisp white perimeter & center court lines strictly +18 mm above? No, flush side strips!
    b.box(cu - 1.39, cu + 1.39, cv - 0.795, cv - 0.775, z0 + 0.75, z0 + 0.785, "trim_white")
    b.box(cu - 1.39, cu + 1.39, cv + 0.775, cv + 0.795, z0 + 0.75, z0 + 0.785, "trim_white")
    for lu in (-0.95, 0.95):
        for lv in (-0.58, 0.58):
            b.cylinder_z(cu + lu, cv + lv, z0 + 0.018, z0 + 0.712, 0.025, "steel_dark", segs=8)
    # Net posts + top tape + slim net mesh bars
    for lv in (-0.82, 0.82):
        b.cylinder_z(cu, cv + lv, z0 + 0.77, z0 + 0.95, 0.014, "steel_dark", segs=8)
    b.pipe((cu, cv - 0.82, z0 + 0.94), (cu, cv + 0.82, z0 + 0.94), 0.012, "trim_white", segs=6)
    for nz in (0.82, 0.88):
        b.pipe((cu, cv - 0.80, z0 + nz), (cu, cv + 0.80, z0 + nz), 0.006, "steel_dark", segs=6)
    # 2 Red paddles + white ping-pong ball on table
    for du, dv in [(-0.85, 0.25), (0.85, -0.25)]:
        b.cylinder_z(cu + du, cv + dv, z0 + 0.79, z0 + 0.81, 0.085, "umbrella_red", segs=12)
        b.box(cu + du - 0.14, cu + du - 0.07, cv + dv - 0.018, cv + dv + 0.018, z0 + 0.79, z0 + 0.81, "oak_light")
    b.cylinder_z(cu + 0.30, cv + 0.10, z0 + 0.79, z0 + 0.83, 0.022, "trim_white", segs=10)


def _add_billiards_table(b, cu, cv, z0):
    """Walnut & green-felt billiards table w/ spherical balls & cue sticks (cw_web_20!)."""
    b.box(cu - 1.28, cu + 1.28, cv - 0.68, cv + 0.68, z0 + 0.68, z0 + 0.78, "walnut")
    b.box(cu - 1.12, cu + 1.12, cv - 0.54, cv + 0.54, z0 + 0.80, z0 + 0.83, "felt_green")
    b.box(cu - 1.28, cu + 1.28, cv - 0.72, cv - 0.58, z0 + 0.80, z0 + 0.88, "cherry_wood")
    b.box(cu - 1.28, cu + 1.28, cv + 0.58, cv + 0.72, z0 + 0.80, z0 + 0.88, "cherry_wood")
    b.box(cu - 1.28, cu - 1.14, cv - 0.56, cv + 0.56, z0 + 0.80, z0 + 0.88, "cherry_wood")
    b.box(cu + 1.14, cu + 1.28, cv - 0.56, cv + 0.56, z0 + 0.80, z0 + 0.88, "cherry_wood")
    for lu in (-1.05, 1.05):
        for lv in (-0.52, 0.52):
            b.cylinder_z(cu + lu, cv + lv, z0 + 0.018, z0 + 0.662, 0.065, "walnut", segs=10)
    # 6 Billiard balls + 2 cue sticks resting on rails
    for du, dv, mk in [(0.45, 0.0, "umbrella_red"), (0.55, 0.06, "fabric_teal"), (0.55, -0.06, "accent_rust"),
                       (0.65, 0.0, "steel_dark"), (-0.55, 0.08, "trim_white")]:
        b.cylinder_z(cu + du, cv + dv, z0 + 0.85, z0 + 0.91, 0.030, mk, segs=10)
    b.pipe((cu - 1.10, cv - 0.28, z0 + 0.87), (cu + 0.25, cv - 0.42, z0 + 0.87), 0.012, "oak_light", segs=6)


def _add_furn_bedroom_unit(b, u0, u1, v0, v1, z0, flip_v=False, bed_u=None):
    """Compact furnished 1F/2F residential bedroom w/ bed, articulated 2-drawer nightstand, laptop desk & chair."""
    bu = bed_u if bed_u is not None else (u0 + 1.25)
    bv = (v1 - 1.15) if flip_v else (v0 + 1.15)
    # Bed frame, walnut headboard, mattress, duvet, plump pillow & articulated 2-drawer nightstand w/ lamp!
    b.box(bu - 0.58, bu + 0.58, bv - 0.98, bv + 0.98, z0 + 0.02, z0 + 0.36, "walnut")
    hb_v = (bv + 1.005) if flip_v else (bv - 1.055)
    b.box(bu - 0.60, bu + 0.60, hb_v, hb_v + 0.05, z0 + 0.02, z0 + 1.12, "walnut")
    b.bevel_box(bu - 0.54, bu + 0.54, bv - 0.94, bv + 0.94, z0 + 0.38, z0 + 0.56, "fabric_cream", bev=0.04)
    b.bevel_box(bu - 0.56, bu + 0.56, bv - 0.50 if not flip_v else bv - 0.94, bv + 0.94 if not flip_v else bv + 0.50, z0 + 0.58, z0 + 0.65, "fabric_teal", bev=0.025)
    py = (bv - 0.70) if not flip_v else (bv + 0.70)
    b.bevel_box(bu - 0.36, bu + 0.36, py - 0.18, py + 0.18, z0 + 0.58, z0 + 0.72, "laminate_white", bev=0.045)
    # Articulated 2-drawer nightstand w/ toe-kick, recessed Shaker drawer fronts, chrome pulls & warm lamp!
    nu = bu + 0.92
    nv = (bv + 0.72) if flip_v else (bv - 0.72)
    b.box(nu - 0.23, nu + 0.23, nv - 0.23, nv + 0.23, z0 + 0.02, z0 + 0.08, "steel_dark")
    b.box(nu - 0.25, nu + 0.25, nv - 0.25, nv + 0.25, z0 + 0.10, z0 + 0.54, "walnut")
    b.box(nu - 0.27, nu + 0.27, nv - 0.27, nv + 0.27, z0 + 0.56, z0 + 0.59, "walnut")
    df_v0, df_v1 = (nv - 0.295, nv - 0.268) if flip_v else (nv + 0.268, nv + 0.295)
    dp_v0, dp_v1 = (nv - 0.325, nv - 0.312) if flip_v else (nv + 0.312, nv + 0.325)
    for dz0, dz1 in [(0.14, 0.30), (0.34, 0.50)]:
        b.box(nu - 0.20, nu + 0.20, df_v0, df_v1, z0 + dz0, z0 + dz1, "cherry_wood")
        b.box(nu - 0.06, nu + 0.06, dp_v0, dp_v1, z0 + 0.5 * (dz0 + dz1) - 0.012, z0 + 0.5 * (dz0 + dz1) + 0.012, "chrome")
    b.cylinder_z(nu, nv, z0 + 0.61, z0 + 0.79, 0.045, "chrome", segs=10)
    b.cylinder_z(nu, nv, z0 + 0.81, z0 + 1.03, 0.14, "emit_warm", segs=14)
    # Study desk w/ grounded laptop (lit screen!) & curved chair on opposite side
    du = (u0 + 1.05) if (bed_u is not None and bed_u > 0.5 * (u0 + u1)) else (u1 - 0.95)
    dv = (v0 + 0.95) if flip_v else (v1 - 0.95)
    b.box(du - 0.65, du + 0.65, dv - 0.35, dv + 0.35, z0 + 0.72, z0 + 0.77, "oak_light")
    for lu in (-0.58, 0.58):
        for lv in (-0.28, 0.28):
            b.cylinder_z(du + lu, dv + lv, z0 + 0.02, z0 + 0.70, 0.022, "steel_dark", segs=6)
    b.box(du - 0.18, du + 0.18, dv - 0.12, dv + 0.12, z0 + 0.79, z0 + 0.81, "steel_dark")
    b.box(du - 0.18, du + 0.18, dv + 0.10, dv + 0.12, z0 + 0.83, z0 + 1.04, "steel_dark")
    b.quad_uv((du - 0.16, dv + 0.08, z0 + 0.85), (du + 0.16, dv + 0.08, z0 + 0.85),
              (du + 0.16, dv + 0.08, z0 + 1.02), (du - 0.16, dv + 0.08, z0 + 1.02), "CW_Sign_Monitor")
    add_curved_chair(b, du, dv + (0.68 if flip_v else -0.68), z0 + 0.01, yaw=(math.pi if flip_v else 0.0), mat_seat="fabric_charcoal")


def build_level1_interiors(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build ALL Level 1 showcase & support rooms strictly inside the 14-vertex exterior walls."""
    z0 = Z_L1_TOP

    # -----------------------------------------------------------------------
    # 1. FLOOR SLABS & UNIFIED CEILINGS (strictly 0.16 m INSIDE exterior outer face -> ZERO exterior bars!)
    # Note: Great Room SE bay (u=16.0..28.4, v=-7.7..+1.8) is DOUBLE-HEIGHT (open up to Z_L2_CEIL=6.15!)
    # -----------------------------------------------------------------------
    # Main L1 floor finishes cleanly split by zone (zero overlap -> 0/0 SAT!)
    b_int.box(5.0, 28.4, -7.7, 1.85, 0.09, z0, "carpet_pat")        # Great Room + South Game Lounge (cw_web_08/17/20!)
    b_int.box(14.0, 28.4, 1.90, 8.5, 0.09, z0, "slate_floor")       # Welcome Lobby & East Stairwell (cw_web_14!)
    b_int.box(4.8, 13.95, 1.90, 8.5, 0.09, z0, "slate_floor")       # Terracotta Bistro / Cafe Lounge (cw_web_11/19!)
    b_int.box(-28.20, 4.75, -8.60, -1.2, 0.09, z0, "wood_plank")    # Seminar Room & West South Suites
    b_int.box(-28.20, 4.75, -1.15, 1.45, 0.09, z0, "carpet_pat")    # West Central Corridor
    b_int.box(0.45, 4.75, 1.50, 6.80, 0.09, z0, "tile_floor")       # 1F ADA Community Restroom!
    b_int.box(-28.20, 0.40, 1.50, 6.80, 0.09, z0, "wood_plank")     # 1F Laundry & West North Suites
    b_int.box(-31.75, -28.25, -5.05, 6.75, 0.09, z0, "concrete")    # West Stairwell
    b_int.box(28.45, 31.35, -2.70, 6.80, 0.09, z0, "concrete")      # East Stairwell Tower

    # Unified non-overlapping L1 Ceilings (strictly >=0.22 m inside 14-vertex exterior walls — ZERO SW corner specks!)
    b_ceil.box(-28.20, 4.82, -8.60, 6.82, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")    # West Wing L1 ceiling
    b_ceil.box(-31.75, -28.25, -5.05, 6.75, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")  # West Stairwell L1 ceiling
    b_ceil.box(4.86, 15.95, -7.75, 8.58, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")     # South Lounge + Bistro L1 ceiling
    b_ceil.box(16.00, 28.45, 1.90, 8.58, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")     # Welcome Lobby L1 ceiling
    # High 2-Story Great Room Ceiling at Z_L2_CEIL = 6.15 (strictly above Great Room void!)
    b_ceil.box(16.00, 28.45, -7.75, 1.86, Z_L2_CEIL, Z_L2_CEIL + 0.10, "plaster_cream")

    # -----------------------------------------------------------------------
    # 2. ROOM 1 & 2: SIGNATURE 2-STORY GRAND GREAT ROOM & FIREPLACE LOUNGE (u=16.0..28.4, v=-7.7..1.85!)
    # Matches cw_web_08, 13, 15, 16, 17, 18!
    # -----------------------------------------------------------------------
    # Exposed 2-Story Stacked Indiana Ledgestone Feature Wall on East Pier (u=28.05..28.42, v=-3.0..1.8, Z=0.16..6.18!)
    b_int.box(28.05, 28.42, -3.00, 1.80, z0 + 0.02, Z_L2_CEIL + 0.04, "ledgestone")
    # North Great Room Partition (v=1.88, u=16.0..28.4): Bold TEAL upper wall + Cherry Fireplace + Dark Slate Hearth!
    build_partition(b_int, "V", 1.88, 16.0, 28.4, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(18.0, 20.4)], mat="plaster_cream")
    b_int.box(23.5, 28.0, 1.78, 1.94, Z_L1_CEIL + 0.08, Z_L2_CEIL + 0.04, "accent_teal")  # Signature Teal Upper Wall!
    # Corner Dark-Slate & Cherry-Wood Framed Gas Fireplace w/ Glowing Logs & Embers (cw_web_16!)
    b_furn.box(25.2, 27.95, 0.88, 1.74, z0 + 0.02, z0 + 1.28, "slate_hearth")
    b_furn.box(25.1, 28.00, 0.80, 1.76, z0 + 1.30, z0 + 1.46, "cherry_wood")              # Bold cherry mantel shelf!
    b_furn.box(25.15, 27.95, 1.32, 1.74, z0 + 1.48, Z_L1_CEIL - 0.04, "slate_hearth")     # Slate chimney breast
    # Recessed firebox glow + charred oak logs (>=20 mm clear!)
    b_furn.box(25.65, 27.55, 0.84, 0.86, z0 + 0.34, z0 + 1.06, "steel_dark")
    b_furn.box(25.80, 27.40, 0.79, 0.81, z0 + 0.42, z0 + 0.64, "emit_fire")
    for lu in (26.0, 26.6, 27.1):
        b_furn.pipe((lu - 0.25, 0.74, z0 + 0.46), (lu + 0.25, 0.74, z0 + 0.56), 0.042, "walnut", segs=8)
    # Cherry-Wood Architectural Paneled Columns (cw_web_13, 15, 17!)
    for cu_c, cv_c in [(16.3, -2.5), (22.4, -2.5), (16.3, -7.2), (22.4, -7.2)]:
        b_furn.box(cu_c - 0.26, cu_c + 0.26, cv_c - 0.26, cv_c + 0.26, z0 + 0.02, z0 + 2.45, "cherry_wood")
        b_furn.box(cu_c - 0.29, cu_c + 0.29, cv_c - 0.29, cv_c + 0.29, z0 + 2.47, z0 + 2.58, "cherry_wood")
        b_furn.box(cu_c - 0.22, cu_c + 0.22, cv_c - 0.22, cv_c + 0.22, z0 + 2.60, Z_L2_CEIL - 0.02, "plaster_cream")
    # Large Glowing Circular White Drum Pendant Chandelier hanging in 2-Story Great Room (cw_web_13, 18!)
    b_ceil.cylinder_z(24.2, -3.2, 4.95, 5.45, 0.82, "emit_warm", segs=24)
    b_ceil.cylinder_z(24.2, -3.2, 5.47, Z_L2_CEIL - 0.02, 0.025, "chrome", segs=8)
    add_area_light(col, root, "L_GreatRoom_Drum", 24.2, -3.2, 4.75, 2.8, 2.8, 680.0, (1.0, 0.94, 0.84))
    add_area_light(col, root, "L_GreatRoom_South", 20.0, -5.2, 5.85, 3.4, 2.6, 480.0)
    # Fireplace Seating Group: Dark Leather Sofa, Rust & Charcoal Lounge Armchairs, Round Blonde-Oak Coffee Table (cw_web_16!)
    add_sofa(b_furn, 26.2, -3.8, z0, length=2.25, yaw=0.0, mat="leather_brown", pillow_mat="fabric_rust")
    add_sofa(b_furn, 23.6, -2.0, z0, length=1.05, yaw=-math.pi * 0.5, mat="fabric_charcoal", pillow_mat="fabric_cream")
    add_sofa(b_furn, 23.6, -3.8, z0, length=1.05, yaw=-math.pi * 0.5, mat="fabric_rust", pillow_mat="fabric_cream")
    b_furn.cylinder_z(25.4, -2.2, z0 + 0.42, z0 + 0.47, 0.56, "oak_light", segs=18)
    b_furn.cylinder_z(25.4, -2.2, z0 + 0.02, z0 + 0.40, 0.06, "walnut", segs=10)
    # Sunlit Ping-Pong Table in South Curtain-Wall Bay (cw_web_17!)
    _add_ping_pong_table(b_furn, 20.0, -5.6, z0)

    # -----------------------------------------------------------------------
    # 3. ROOM 3: SOUTH GAME & CONVERSATION LOUNGE (u=5.2..16.0, v=-7.6..1.8, cw_web_20!)
    # -----------------------------------------------------------------------
    _add_billiards_table(b_furn, 13.0, -5.4, z0)
    add_sofa(b_furn, 8.2, -5.8, z0, length=2.15, yaw=0.0, mat="leather_brown", pillow_mat="fabric_rust")
    add_sofa(b_furn, 8.2, -2.8, z0, length=2.15, yaw=math.pi, mat="fabric_cream", pillow_mat="fabric_rust")
    add_sofa(b_furn, 6.2, -4.3, z0, length=1.05, yaw=-math.pi * 0.5, mat="fabric_charcoal", pillow_mat="fabric_rust")
    b_furn.box(7.4, 9.0, -4.7, -3.9, z0 + 0.42, z0 + 0.47, "cherry_wood")
    for lu in (7.52, 8.88):
        for lv in (-4.58, -4.02):
            b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.40, 0.028, "walnut", segs=8)
    for lu in (8.2, 13.0):
        add_troffer(b_ceil, col, root, f"L_GameLng_{int(lu)}", lu, -4.5, Z_L1_CEIL, 0.65, 1.25, 240.0)
    b_furn.sign_on_wall("+U", 4.92, -4.2, 1.85, 1.65, 1.05, "CW_Sign_Art", frame_mat="cherry_wood")

    # -----------------------------------------------------------------------
    # 4. ROOM 4: MAIN WELCOME LOBBY & CURVED RECEPTION DESK (u=14.0..28.2, v=1.95..8.4, cw_web_14!)
    # -----------------------------------------------------------------------
    build_partition(b_int, "U", 14.0, 1.95, 8.50, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(3.5, 5.8)], mat="plaster_white")
    # Signature Teal Accent Wall & Transparent-Alpha "Crosswalk commons" Logo Wall behind curved desk (cw_web_14!)
    b_int.box(21.4, 21.56, 2.00, 8.45, z0 + 0.02, Z_L1_CEIL + 0.04, "accent_teal")
    b_int.box(21.30, 21.38, 2.20, 5.20, z0 + 0.02, Z_L1_CEIL - 0.02, "plaster_white")
    b_furn.sign_on_wall("-U", 21.28, 3.70, 1.92, 2.35, 0.78, "CW_Sign_LogoAlpha", frame_mat=None)
    # Smooth Single-Piece Curved Cherry-Wood & White-Laminate Reception Desk (cw_web_14, 0/0 SAT!)
    def _arc_ring(r_in, r_out, n_seg=7):
        angs = [-0.62 + 1.24 * (k / float(n_seg)) for k in range(n_seg + 1)]
        outer = [(20.6 - r_out * math.cos(a), 5.2 + r_out * math.sin(a)) for a in angs]
        inner = [(20.6 - r_in * math.cos(a), 5.2 + r_in * math.sin(a)) for a in reversed(angs)]
        return outer + inner
    b_furn.prism_poly(_arc_ring(2.05, 2.66), z0 + 0.02, z0 + 0.14, "steel_dark")
    b_furn.prism_poly(_arc_ring(2.02, 2.68), z0 + 0.16, z0 + 0.98, "cherry_wood")
    b_furn.prism_poly(_arc_ring(1.98, 2.74), z0 + 1.00, z0 + 1.06, "laminate_white")
    # Grounded Reception Monitor + Keyboard + Task Chair behind desk!
    b_furn.box(18.75, 19.05, 4.98, 5.42, z0 + 1.08, z0 + 1.104, "steel_dark")
    b_furn.box(18.86, 18.94, 5.16, 5.24, z0 + 1.092, z0 + 1.24, "steel_dark")
    b_furn.box(18.84, 18.96, 4.86, 5.54, z0 + 1.16, z0 + 1.56, "steel_dark")
    b_furn.quad_uv((18.82, 5.50, z0 + 1.19), (18.82, 4.90, z0 + 1.19), (18.82, 4.90, z0 + 1.53), (18.82, 5.50, z0 + 1.53), "CW_Sign_Monitor")
    b_furn.box(19.12, 19.32, 4.96, 5.44, z0 + 1.08, z0 + 1.10, "steel_dark")
    add_curved_chair(b_furn, 19.85, 5.20, z0 + 0.01, yaw=-math.pi * 0.5, mat_seat="fabric_charcoal")
    # Cherry-Wood Paneled Square Lobby Column (cw_web_14 left!)
    b_furn.box(16.2, 17.0, 2.8, 3.6, z0 + 0.02, z0 + 1.85, "cherry_wood")
    b_furn.box(16.16, 17.04, 2.76, 3.64, z0 + 1.87, z0 + 1.98, "cherry_wood")
    b_furn.box(16.25, 16.95, 2.85, 3.55, z0 + 2.00, Z_L1_CEIL - 0.02, "plaster_cream")
    for lu in (16.2, 19.5):
        add_troffer(b_ceil, col, root, f"L_Lobby_{int(lu)}", lu, 5.8, Z_L1_CEIL, 0.60, 1.25, 250.0)
    # East Elevator Bank strictly on solid North pier clear of North windows (u=22.0..24.2!) + Lounge waiting chairs!
    b_furn.box(22.0, 24.2, 8.20, 8.40, z0 + 0.02, z0 + 2.15, "chrome")
    b_furn.sign_on_wall("-V", 23.1, 8.16, 2.45, 0.52, 0.24, "CW_Sign_Exit", frame_mat="steel_dark")
    add_sofa(b_furn, 26.8, 3.6, z0, length=1.05, yaw=math.pi * 0.5, mat="fabric_charcoal", pillow_mat="fabric_rust")
    add_sofa(b_furn, 26.8, 5.4, z0, length=1.05, yaw=math.pi * 0.5, mat="fabric_teal", pillow_mat="fabric_cream")
    b_furn.cylinder_z(25.6, 4.5, z0 + 0.42, z0 + 0.46, 0.36, "oak_light", segs=18)
    b_furn.cylinder_z(25.6, 4.5, z0 + 0.02, z0 + 0.40, 0.04, "walnut", segs=8)
    # 3D Concrete Stair Treads inside West & East Stairwell Towers (zero empty shafts in plan_01!)
    for ks in range(8):
        b_furn.box(-31.5, -28.9, -4.4 + ks * 0.36, -4.08 + ks * 0.36, z0 + 0.02 + ks * 0.19, z0 + 0.19 + ks * 0.19, "concrete")
        b_furn.box(28.7, 31.1, -2.0 + ks * 0.36, -1.68 + ks * 0.36, z0 + 0.02 + ks * 0.19, z0 + 0.19 + ks * 0.19, "concrete")
    add_troffer(b_ceil, col, root, "L_ElevHall", 25.0, 5.2, Z_L1_CEIL, 0.60, 1.20, 200.0)

    # -----------------------------------------------------------------------
    # 5. ROOM 5: TERRACOTTA COMMUNITY CAFE / BISTRO LOUNGE & KITCHENETTE (u=4.8..13.9, v=1.9..8.4, cw_web_11/19!)
    # -----------------------------------------------------------------------
    build_partition(b_int, "V", 1.88, 4.92, 13.90, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(8.2, 10.6)], mat="accent_rust")
    build_partition(b_int, "U", 4.82, -7.7, 8.5, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(-0.8, 1.2)], mat="plaster_cream")
    # Terracotta-Rust Accent Walls + Glazed Subway-Tile Kitchenette Backsplash + Articulated Espresso Machine (cw_web_11/19!)
    b_furn.box(4.91, 4.97, 1.98, 6.85, z0 + 0.02, Z_L1_CEIL - 0.02, "accent_rust")     # Terracotta West Bistro Wall!
    b_furn.box(13.84, 13.90, 5.88, 8.38, z0 + 0.02, Z_L1_CEIL - 0.02, "accent_rust")   # Terracotta East Bistro Wall!
    b_furn.box(6.25, 11.40, 8.36, 8.42, z0 + 1.06, z0 + 1.70, "subway_tile")           # Warm Glazed Subway Backsplash!
    b_furn.box(6.25, 11.40, 8.36, 8.42, z0 + 2.50, Z_L1_CEIL - 0.02, "accent_rust")    # Terracotta Soffit Header!
    b_furn.box(6.25, 11.4, 7.20, 8.34, z0 + 0.02, z0 + 0.96, "cherry_wood")
    b_furn.box(6.20, 11.45, 7.14, 8.36, z0 + 0.98, z0 + 1.04, "granite")
    b_furn.box(10.05, 10.85, 7.45, 7.98, z0 + 1.06, z0 + 1.08, "basin_dark")
    b_furn.pipe((10.45, 8.08, z0 + 1.06), (10.45, 8.08, z0 + 1.34), 0.015, "chrome", segs=8)
    b_furn.pipe((10.45, 8.08, z0 + 1.34), (10.45, 7.86, z0 + 1.28), 0.013, "chrome", segs=8)
    for kc in range(3):
        cu0 = 6.45 + kc * 1.25
        b_furn.box(cu0, cu0 + 1.15, 7.82, 8.34, z0 + 1.72, z0 + 2.48, "laminate_white")
        b_furn.box(cu0 + 0.95, cu0 + 0.99, 7.77, 7.80, z0 + 1.80, z0 + 1.98, "chrome")
    # Stainless Commercial Fridge + Coffee Urns + Articulated 2-Group Commercial Espresso Machine!
    b_furn.box(5.05, 6.05, 6.95, 8.25, z0 + 0.02, z0 + 2.12, "chrome")
    b_furn.box(6.07, 6.10, 7.52, 7.62, z0 + 0.65, z0 + 1.45, "steel_dark")
    for ux in (6.8, 7.6):
        b_furn.cylinder_z(ux, 7.62, z0 + 1.06, z0 + 1.54, 0.16, "chrome", segs=16)
    # Articulated Espresso Machine: stainless body, recessed drip tray, 2 chrome groupheads + handles, steam wand & cup rail!
    b_furn.box(8.55, 9.65, 7.42, 7.98, z0 + 1.06, z0 + 1.13, "chrome")          # Slotted drip tray base
    b_furn.box(8.58, 9.62, 7.64, 7.98, z0 + 1.15, z0 + 1.52, "steel_dark")      # Main espresso chassis
    b_furn.box(8.58, 9.62, 7.44, 7.62, z0 + 1.38, z0 + 1.52, "chrome")          # Upper chrome grouphead hood
    for gu in (8.88, 9.32):
        b_furn.cylinder_z(gu, 7.52, z0 + 1.28, z0 + 1.36, 0.055, "chrome", segs=12)
        b_furn.pipe((gu, 7.52, z0 + 1.30), (gu, 7.30, z0 + 1.28), 0.016, "steel_dark", segs=8)
    b_furn.pipe((9.52, 7.54, z0 + 1.36), (9.56, 7.42, z0 + 1.18), 0.010, "chrome", segs=6)
    b_furn.pipe((8.62, 7.52, z0 + 1.56), (9.58, 7.52, z0 + 1.56), 0.010, "chrome", segs=6)
    # Continuous Bistro Baseboards (0/0 SAT!)
    add_baseboard(b_furn, "U", 13.84, 5.90, 8.34, z0, "walnut", side=-1)
    add_baseboard(b_furn, "U", 13.93, 2.00, 3.45, z0, "walnut", side=-1)
    add_baseboard(b_furn, "V", 8.46, 11.50, 13.80, z0, "walnut", side=-1)
    # 4 Round High-Top Oak Bistro Tables (28-seg silky round!) w/ Chrome Pedestals & Sleek White Barstools (cw_web_11 & 19!)
    for tu, tv in [(7.2, 4.2), (11.2, 4.2), (7.2, 6.0), (11.2, 6.0)]:
        b_furn.cylinder_z(tu, tv, z0 + 0.02, z0 + 0.05, 0.30, "chrome", segs=16)
        b_furn.cylinder_z(tu, tv, z0 + 0.07, z0 + 1.00, 0.036, "chrome", segs=10)
        b_furn.cylinder_z(tu, tv, z0 + 1.02, z0 + 1.07, 0.48, "oak_light", segs=28)
        for k in range(3):
            a = k * (2.0 * math.pi / 3.0) + 0.3
            add_curved_chair(b_furn, tu + 0.78 * math.cos(a), tv + 0.78 * math.sin(a), z0, yaw=a + math.pi * 0.5, mat_seat="laminate_white", style="stool")
    b_furn.sign_on_wall("+U", 4.99, 4.8, 1.92, 2.25, 1.12, "CW_Sign_Events", frame_mat="cherry_wood")
    for lu in (7.4, 11.4):
        add_troffer(b_ceil, col, root, f"L_Bistro_{int(lu)}", lu, 5.1, Z_L1_CEIL, 0.65, 1.30, 240.0)

    # -----------------------------------------------------------------------
    # 6. ROOM 6: INTERNATIONAL SEMINAR & STUDY ROOM (u=-6.5..4.7, v=-8.7..-1.2!)
    # -----------------------------------------------------------------------
    build_partition(b_int, "V", -1.20, -28.4, 4.7, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(-2.2, -0.4), (-12.0, -10.4), (-22.0, -20.4)], mat="plaster_cream")
    build_partition(b_int, "V", 1.48, -28.4, 4.7, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(1.8, 3.2), (-4.0, -2.4), (-14.0, -12.4), (-24.0, -22.4)], mat="plaster_cream")
    build_partition(b_int, "U", -6.5, -8.7, -1.28, z0 + 0.02, Z_L1_CEIL + 0.04, mat="plaster_cream")
    # Long Oak Seminar Table w/ 8 Ergonomic Swivel Chairs, Grounded Laptops & Events Board!
    b_furn.box(-4.2, 2.4, -5.7, -4.1, z0 + 0.72, z0 + 0.78, "oak_light")
    for lu in (-3.8, -0.9, 2.0):
        for lv in (-5.5, -4.3):
            b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.70, 0.032, "steel_dark", segs=8)
    for lu in (-3.2, -1.6, 0.0, 1.6):
        add_curved_chair(b_furn, lu, -3.55, z0 + 0.01, yaw=math.pi, mat_seat="fabric_teal")
        add_curved_chair(b_furn, lu, -6.25, z0 + 0.01, yaw=0.0, mat_seat="fabric_teal")
        b_furn.box(lu - 0.18, lu + 0.18, -4.65, -4.40, z0 + 0.80, z0 + 0.82, "steel_dark")
        b_furn.box(lu - 0.18, lu + 0.18, -4.42, -4.40, z0 + 0.84, z0 + 1.04, "steel_dark")
        b_furn.quad_uv((lu - 0.16, -4.438, z0 + 0.86), (lu + 0.16, -4.438, z0 + 0.86),
                       (lu + 0.16, -4.438, z0 + 1.02), (lu - 0.16, -4.438, z0 + 1.02), "CW_Sign_Monitor")
    b_furn.sign_on_wall("+U", -6.38, -4.9, 1.82, 2.80, 1.40, "CW_Sign_Events", frame_mat="cherry_wood")
    # Continuous Seminar Room Baseboards (0/0 SAT!)
    add_baseboard(b_furn, "U", -6.43, -8.50, -1.32, z0, "cherry_wood", side=1)
    add_baseboard(b_furn, "V", -1.27, -6.38, -2.25, z0, "cherry_wood", side=-1)
    add_baseboard(b_furn, "V", -1.27, -0.35, 4.68, z0, "cherry_wood", side=-1)
    add_baseboard(b_furn, "V", -8.55, -6.38, 4.68, z0, "cherry_wood", side=1)
    # Stocked Cherry Bookcase along East wall of Seminar Room
    b_furn.box(4.05, 4.65, -7.2, -3.0, z0 + 0.02, z0 + 2.08, "cherry_wood")
    for sz in (0.48, 0.96, 1.44, 1.90):
        b_furn.box(3.98, 4.03, -7.1, -3.1, z0 + sz, z0 + sz + 0.04, "oak_light")
    for lu in (-3.2, 1.2):
        add_troffer(b_ceil, col, root, f"L_Sem_{int(abs(lu))}", lu, -4.9, Z_L1_CEIL, 0.65, 1.25, 240.0)

    # -----------------------------------------------------------------------
    # 7. ROOM 7: 4-WALL SUBWAY-TILED 1F ADA COMMUNITY RESTROOM (u=0.45..4.75, v=1.55..6.85!)
    # Frosted North Privacy Window, Articulated Double-Sink Vanity, Pure Mirror & Open ADA Stall!
    # -----------------------------------------------------------------------
    build_partition(b_int, "U", 0.42, 1.56, 6.85, z0 + 0.02, Z_L1_CEIL + 0.04, mat="plaster_white")
    # 4-Wall Glossy White Subway Tile Wainscot + Dark Granite Bullnose Cap (>=20 mm clear of walls!)
    b_furn.box(0.55, 4.65, 6.62, 6.80, z0 + 0.02, z0 + 1.42, "subway_tile")
    b_furn.box(0.55, 4.65, 6.60, 6.82, z0 + 1.44, z0 + 1.50, "granite")
    b_furn.box(0.55, 0.72, 1.65, 6.56, z0 + 0.02, z0 + 1.42, "subway_tile")
    b_furn.box(0.53, 0.74, 1.65, 6.56, z0 + 1.44, z0 + 1.50, "granite")
    b_furn.box(4.52, 4.68, 1.65, 6.56, z0 + 0.02, z0 + 1.42, "subway_tile")
    b_furn.box(4.50, 4.70, 1.65, 6.56, z0 + 1.44, z0 + 1.50, "granite")
    # Closed Cherry Privacy Door w/ Stainless Kickplate & Lever at v=1.48 (u=1.8..3.2)!
    b_furn.box(1.86, 3.14, 1.44, 1.52, z0 + 0.02, z0 + 2.08, "cherry_wood")
    b_furn.box(1.92, 3.08, 1.54, 1.56, z0 + 0.04, z0 + 0.34, "chrome")
    b_furn.pipe((2.98, 1.54, z0 + 0.98), (2.98, 1.62, z0 + 0.98), 0.015, "chrome", segs=8)
    b_furn.pipe((2.98, 1.62, z0 + 0.98), (2.84, 1.62, z0 + 0.98), 0.013, "chrome", segs=8)
    # Articulated 2-Sink Cherry & Granite Vanity along West Wall (u=0.76..1.44, v=2.6..5.6) + Reflective Mirror + Linear LED!
    b_furn.box(0.76, 1.38, 2.65, 5.55, z0 + 0.02, z0 + 0.12, "steel_dark")
    b_furn.box(0.76, 1.42, 2.65, 5.55, z0 + 0.14, z0 + 0.79, "walnut")
    b_furn.box(0.74, 1.46, 2.60, 5.60, z0 + 0.81, z0 + 0.87, "granite")
    for k in range(4):
        dv0 = 2.72 + k * 0.70
        b_furn.box(1.438, 1.466, dv0, dv0 + 0.64, z0 + 0.18, z0 + 0.74, "cherry_wood")
        b_furn.box(1.484, 1.504, dv0 + 0.52, dv0 + 0.56, z0 + 0.56, z0 + 0.70, "chrome")
    b_furn.box(0.760, 0.812, 2.70, 5.50, z0 + 1.12, z0 + 2.22, "bronze_dark")
    b_furn.box(0.760, 0.880, 2.85, 5.35, z0 + 2.26, z0 + 2.34, "emit_cool")
    b_furn.quad_uv((0.830, 2.76, z0 + 1.18), (0.830, 5.44, z0 + 1.18), (0.830, 5.44, z0 + 2.16), (0.830, 2.76, z0 + 2.16), "mirror_glass")
    for sv in (3.42, 4.78):
        b_furn.cylinder_z(1.14, sv, z0 + 0.89, z0 + 0.93, 0.23, "porcelain", segs=18)
        b_furn.cylinder_z(1.14, sv, z0 + 0.948, z0 + 0.962, 0.16, "basin_dark", segs=18)
        b_furn.pipe((0.88, sv, z0 + 0.89), (0.88, sv, z0 + 1.09), 0.015, "chrome", segs=8)
        b_furn.pipe((0.88, sv, z0 + 1.09), (1.06, sv, z0 + 1.05), 0.013, "chrome", segs=8)
        b_furn.cylinder_z(0.92, sv + 0.26, z0 + 0.89, z0 + 0.98, 0.024, "chrome", segs=8)
    # Stainless Towel Dispenser + Waste Bin beside vanity (v=5.85..6.45)!
    b_furn.box(0.76, 1.02, 5.88, 6.42, z0 + 1.24, z0 + 1.72, "chrome")
    b_furn.box(0.76, 1.38, 5.82, 6.46, z0 + 0.02, z0 + 0.82, "chrome")
    # East Wall Wide-Open ADA Toilet Stall (v=2.2..4.6 open to South-West camera!) + Closed Stall 2 (v=4.6..6.4)!
    b_furn.box(2.74, 2.84, 2.15, 6.45, z0 + 2.08, z0 + 2.15, "chrome")
    for sv, vl, vr, is_ada in [(3.40, 2.20, 4.60, True), (5.50, 4.60, 6.40, False)]:
        b_furn.cylinder_z(3.96, sv, z0 + 0.02, z0 + 0.36, 0.15, "porcelain", segs=16)
        b_furn.cylinder_z(3.96, sv, z0 + 0.38, z0 + 0.45, 0.22, "porcelain", segs=16)
        b_furn.cylinder_z(3.96, sv, z0 + 0.468, z0 + 0.484, 0.145, "basin_dark", segs=16)
        b_furn.box(4.24, 4.48, sv - 0.17, sv + 0.17, z0 + 0.42, z0 + 0.82, "porcelain")
        b_furn.pipe((4.36, sv, z0 + 0.84), (4.36, sv, z0 + 1.08), 0.018, "chrome", segs=8)
        b_furn.pipe((4.40, sv - 0.44, z0 + 0.90), (4.40, sv + 0.44, z0 + 0.90), 0.020, "chrome", segs=8)
        b_furn.box(2.88, 4.48, vl - 0.03, vl + 0.03, z0 + 0.24, z0 + 2.04, "accent_teal")
        b_furn.box(2.72, 2.86, vl - 0.06, vl + 0.06, z0 + 0.02, z0 + 2.06, "accent_teal")
        if is_ada:
            b_furn.pipe((3.10, vr - 0.09, z0 + 0.90), (4.22, vr - 0.09, z0 + 0.90), 0.020, "chrome", segs=8)
            b_furn.cylinder_z(3.65, vr - 0.11, z0 + 0.62, z0 + 0.78, 0.09, "chrome", segs=12)
            # Stall 1 Door swung wide open (+80 deg) clearly showcasing ADA toilet & grab bars!
            b_furn.box(1.88, 2.70, vr - 0.12, vr - 0.06, z0 + 0.24, z0 + 2.02, "accent_teal")
        else:
            b_furn.box(2.75, 2.83, vl + 0.10, vr - 0.10, z0 + 0.24, z0 + 2.02, "accent_teal")
            b_furn.box(2.88, 4.48, vr - 0.03, vr + 0.03, z0 + 0.24, z0 + 2.04, "accent_teal")
            b_furn.box(2.72, 2.86, vr - 0.06, vr + 0.06, z0 + 0.02, z0 + 2.06, "accent_teal")
    add_troffer(b_ceil, col, root, "L_Rest_1", 2.5, 3.4, Z_L1_CEIL, 0.60, 1.20, 220.0)
    add_troffer(b_ceil, col, root, "L_Rest_2", 2.5, 5.4, Z_L1_CEIL, 0.60, 1.20, 220.0)

    # -----------------------------------------------------------------------
    # 8. ROOM 8: 1F RESIDENT LAUNDRY CENTER (u=-6.5..0.3, v=1.55..6.85!) & WEST 1F APARTMENTS!
    # -----------------------------------------------------------------------
    build_partition(b_int, "U", -6.5, 1.56, 6.85, z0 + 0.02, Z_L1_CEIL + 0.04, mat="plaster_cream")
    b_furn.sign_on_wall("-U", 0.32, 3.50, 2.32, 2.40, 0.62, "CW_Sign_Laundry", frame_mat="chrome")
    # 4 Commercial Front-Load Circular-Porthole Washers + 2 Stacked Double Dryers along East wall (u=-0.5..0.3)!
    for k, wv in enumerate([2.15, 3.05, 3.95, 4.85]):
        b_furn.box(-0.48, 0.30, wv - 0.38, wv + 0.38, z0 + 0.02, z0 + 1.02, "laminate_white")
        b_furn.box(-0.52, -0.50, wv - 0.34, wv + 0.34, z0 + 0.86, z0 + 0.98, "steel_dark")
        b_furn.pipe((-0.515, wv, z0 + 0.52), (-0.495, wv, z0 + 0.52), 0.24, "chrome", segs=18)
        b_furn.pipe((-0.550, wv, z0 + 0.52), (-0.532, wv, z0 + 0.52), 0.17, "basin_dark", segs=18)
    for dv in (5.65, 6.45):
        b_furn.box(-0.48, 0.30, dv - 0.36, dv + 0.36, z0 + 0.02, z0 + 1.92, "laminate_white")
        for dz in (0.50, 1.40):
            b_furn.pipe((-0.515, dv, z0 + dz), (-0.495, dv, z0 + dz), 0.22, "chrome", segs=18)
            b_furn.pipe((-0.550, dv, z0 + dz), (-0.532, dv, z0 + dz), 0.16, "basin_dark", segs=18)
    # Granite Folding Counter w/ Folded Laundry Baskets & Detergent Jugs along West wall + Baseboards (clearly framed in int_08!)
    b_furn.box(-6.35, -5.15, 2.5, 6.3, z0 + 0.02, z0 + 0.88, "oak_light")
    b_furn.box(-6.38, -5.12, 2.46, 6.34, z0 + 0.90, z0 + 0.96, "granite")
    for bv in (3.3, 4.9):
        b_furn.bevel_box(-6.10, -5.40, bv - 0.30, bv + 0.30, z0 + 0.98, z0 + 1.26, "fabric_cream", bev=0.04)
        b_furn.bevel_box(-6.02, -5.48, bv - 0.24, bv + 0.24, z0 + 1.28, z0 + 1.38, "fabric_teal", bev=0.03)
    b_furn.bevel_box(-5.88, -5.56, 4.00, 4.24, z0 + 0.98, z0 + 1.30, "umbrella_red", bev=0.03)
    # Center Oak & Granite Laundry Folding Island w/ Folded Laundry Baskets & Detergent Jug (heroically visible in int_08!)
    b_furn.box(-4.20, -2.70, 4.15, 5.05, z0 + 0.02, z0 + 0.88, "oak_light")
    b_furn.box(-4.26, -2.64, 4.09, 5.11, z0 + 0.90, z0 + 0.96, "granite")
    b_furn.bevel_box(-4.02, -3.48, 4.30, 4.86, z0 + 0.98, z0 + 1.24, "fabric_cream", bev=0.04)
    b_furn.bevel_box(-3.95, -3.55, 4.36, 4.80, z0 + 1.26, z0 + 1.35, "fabric_teal", bev=0.03)
    b_furn.bevel_box(-3.16, -2.84, 4.46, 4.72, z0 + 0.98, z0 + 1.30, "umbrella_red", bev=0.03)
    add_baseboard(b_furn, "V", 6.72, -5.08, -0.55, z0, "cherry_wood", side=-1)
    add_baseboard(b_furn, "U", -6.43, 1.62, 2.42, z0, "cherry_wood", side=1)
    add_troffer(b_ceil, col, root, "L_Laundry", -3.0, 4.2, Z_L1_CEIL, 0.65, 1.25, 220.0)

    # West 1F Corridor Lights + 4 Furnished Ground-Floor Student Suites (ensuring 100% populated L1 plan!)
    for cu in (-17.5, -28.2):
        build_partition(b_int, "U", cu, -8.7, -1.28, z0 + 0.02, Z_L1_CEIL + 0.04, mat="plaster_cream")
        build_partition(b_int, "U", cu, 1.56, 6.85, z0 + 0.02, Z_L1_CEIL + 0.04, mat="plaster_cream")
    for su0, su1 in [(-28.0, -17.7), (-17.3, -6.7)]:
        _add_furn_bedroom_unit(b_furn, su0 + 0.4, su0 + 5.0, -8.4, -1.5, z0, flip_v=False)
        _add_furn_bedroom_unit(b_furn, su0 + 5.4, su1 - 0.4, -8.4, -1.5, z0, flip_v=False)
        _add_furn_bedroom_unit(b_furn, su0 + 0.4, su0 + 5.0, 1.8, 6.6, z0, flip_v=True)
        _add_furn_bedroom_unit(b_furn, su0 + 5.4, su1 - 0.4, 1.8, 6.6, z0, flip_v=True)
    for lu in (-24.0, -14.0, -4.0):
        add_troffer(b_ceil, col, root, f"L_WCorr1_{int(abs(lu))}", lu, 0.14, Z_L1_CEIL, 0.60, 1.20, 180.0)
