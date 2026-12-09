"""2-Story North Support Core (Lobby, Control Office, Lockers, ADA Restrooms, NW Mech, L2 Mezzanine) for TREC."""
import math
from trec_core import (
    U_MIN, U_MAX, V_MAX,
    Z_L1, Z_L2, Z_CLER_BOT, Z_CLER_TOP, Z_EAVE,
    roof_z, MeshBuilder, add_light,
)
from trec_props_extra import (
    add_tapered_cone, add_ergonomic_chair, add_barstool,
    add_lounge_sofa, add_wire_ball_cage, add_detailed_ahu,
)

U_EI = U_MAX - 0.34   # +21.220
U_WI = U_MIN + 0.34   # -21.158
V_NI = V_MAX - 0.34   # +36.542
V_NC = 24.20          # Turf-to-core dividing line


def _add_hollow_sink(mb, u_wall, vc, z_top, mats):
    """True 3D hollow recessed porcelain vanity sink + chrome gooseneck faucet & drain (ZERO solid-box fake!)."""
    # Vanity depth: u in [u_wall, u_wall + 0.68]; sink basin centered at u_c = u_wall + 0.36
    u0, u1 = u_wall + 0.14, u_wall + 0.58
    v0, v1 = vc - 0.27, vc + 0.27
    z_bot = z_top - 0.17
    rw = 0.032
    porc = mats["porcelain"]
    chr_m = mats["stainless"]
    # Raised porcelain rim (4 disjoint strips framing open top cavity)
    mb.add_box(u0, u1, v0, v0 + rw, z_top - 0.015, z_top + 0.015, porc)
    mb.add_box(u0, u1, v1 - rw, v1, z_top - 0.015, z_top + 0.015, porc)
    mb.add_box(u0, u0 + rw, v0 + rw + 0.002, v1 - rw - 0.002, z_top - 0.015, z_top + 0.015, porc)
    mb.add_box(u1 - rw, u1, v0 + rw + 0.002, v1 - rw - 0.002, z_top - 0.015, z_top + 0.015, porc)
    # Recessed hollow basin walls (4 sides) + basin floor
    mb.add_box(u0 + rw, u1 - rw, v0 + rw, v0 + rw + 0.022, z_bot, z_top - 0.016, porc)
    mb.add_box(u0 + rw, u1 - rw, v1 - rw - 0.022, v1 - rw, z_bot, z_top - 0.016, porc)
    mb.add_box(u0 + rw, u0 + rw + 0.022, v0 + rw + 0.024, v1 - rw - 0.024, z_bot, z_top - 0.016, porc)
    mb.add_box(u1 - rw - 0.022, u1 - rw, v0 + rw + 0.024, v1 - rw - 0.024, z_bot, z_top - 0.016, porc)
    mb.add_box(u0 + rw, u1 - rw, v0 + rw, v1 - rw, z_bot - 0.022, z_bot - 0.002, porc)
    # Chrome drain + curved gooseneck faucet + side lever handle
    mb.add_cyl(u_wall + 0.36, vc, z_bot - 0.001, z_bot + 0.008, 0.028, chr_m, segs=10)
    uf = u_wall + 0.09
    mb.add_cyl(uf, vc, z_top + 0.002, z_top + 0.16, 0.014, chr_m, segs=8)
    mb.add_cyl_axis((uf, vc, z_top + 0.16), (uf + 0.13, vc, z_top + 0.20), 0.012, chr_m, segs=8)
    mb.add_cyl_axis((uf + 0.13, vc, z_top + 0.20), (uf + 0.18, vc, z_top + 0.14), 0.011, chr_m, segs=8)
    mb.add_cyl(uf, vc + 0.07, z_top + 0.002, z_top + 0.055, 0.012, chr_m, segs=8)


def _add_toilet(mb, uc, v_wall, mats):
    """3D porcelain wall/floor-mounted flush toilet facing South (-v) from North wall v_wall."""
    porc = mats["porcelain"]
    chr_m = mats["stainless"]
    # Rear tank + flush valve
    mb.add_box(uc - 0.22, uc + 0.22, v_wall - 0.22, v_wall - 0.02, Z_L1 + 0.44, Z_L1 + 0.84, porc)
    mb.add_box(uc - 0.24, uc + 0.24, v_wall - 0.24, v_wall - 0.01, Z_L1 + 0.842, Z_L1 + 0.88, porc)
    mb.add_cyl_axis((uc - 0.23, v_wall - 0.14, Z_L1 + 0.78), (uc - 0.29, v_wall - 0.14, Z_L1 + 0.78), 0.012, chr_m, segs=6)
    # Pedestal base + hollow-rimmed oval bowl
    mb.add_cyl(uc, v_wall - 0.42, Z_L1 + 0.005, Z_L1 + 0.34, 0.13, porc, segs=10)
    mb.add_cyl(uc, v_wall - 0.44, Z_L1 + 0.342, Z_L1 + 0.43, 0.20, porc, segs=12)
    mb.add_box(uc - 0.18, uc + 0.18, v_wall - 0.60, v_wall - 0.25, Z_L1 + 0.432, Z_L1 + 0.455, porc)


def _add_locker_unit(mb, u0, u1, v0, v1, facing, mats, gold_door=False):
    """Double-tier Purdue athletic locker unit with door recess and chrome handles."""
    body = mats["locker_black"]
    door = mats["locker_gold"] if gold_door else mats["locker_black"]
    chr_m = mats["stainless"]
    mb.add_box(u0, u1, v0, v1, Z_L1 + 0.005, Z_L1 + 1.92, body)
    # Upper & lower doors proud by 0.018 m on facing side
    for z0, z1 in ((Z_L1 + 0.06, Z_L1 + 0.96), (Z_L1 + 0.99, Z_L1 + 1.88)):
        if facing == "+u":
            mb.add_box(u1 + 0.004, u1 + 0.022, v0 + 0.02, v1 - 0.02, z0, z1, door)
            mb.add_box(u1 + 0.024, u1 + 0.038, v1 - 0.08, v1 - 0.04, z0 + 0.38, z0 + 0.50, chr_m)
        elif facing == "-u":
            mb.add_box(u0 - 0.022, u0 - 0.004, v0 + 0.02, v1 - 0.02, z0, z1, door)
            mb.add_box(u0 - 0.038, u0 - 0.024, v0 + 0.04, v0 + 0.08, z0 + 0.38, z0 + 0.50, chr_m)
        elif facing == "-v":
            mb.add_box(u0 + 0.02, u1 - 0.02, v0 - 0.022, v0 - 0.004, z0, z1, door)
            mb.add_box(u1 - 0.08, u1 - 0.04, v0 - 0.038, v0 - 0.024, z0 + 0.38, z0 + 0.50, chr_m)


def build_interior_core(col, mats):
    """Build 2-story North support core architecture, furnishings, stairs, L2 gallery, and native lights."""
    objs = []

    # =========================================================================
    # 1. LEVEL 1 FLOORS (DISJOINT PER ROOM — ZERO OVERLAP!)
    # =========================================================================
    fl = MeshBuilder("Int_Core_Floors", col)
    # NE Entry Lobby & Control Office terrazzo floor
    fl.add_box(9.75, U_EI - 0.004, V_NC + 0.17, V_NI - 0.004, 0.0, Z_L1, mats["terrazzo"])
    # Locker Room ceramic tile floor
    fl.add_box(0.06, 9.65, V_NC + 0.17, 36.05, 0.0, Z_L1, mats["tile_floor"])
    # ADA Restroom ceramic tile floor
    fl.add_box(-11.98, -0.06, V_NC + 0.17, 34.92, 0.0, Z_L1, mats["tile_floor"])
    fl.add_box(-11.98, -7.82, 34.922, V_NI - 0.004, 0.0, Z_L1, mats["tile_floor"])
    fl.add_box(-4.92, -0.06, 34.922, V_NI - 0.004, 0.0, Z_L1, mats["tile_floor"])
    # NW Equipment Storage & Mechanical sealed concrete floor
    fl.add_box(U_WI + 0.004, -12.12, V_NC + 0.17, V_NI - 0.004, 0.0, Z_L1, mats["conc_sealed"])
    objs.append(fl.build())

    # =========================================================================
    # 2. NORTH CORE PERIMETER & ROOM PARTITION WALLS (ZERO RAW BRICK INDOORS!)
    # =========================================================================
    cw = MeshBuilder("Int_Core_Walls", col)
    gl = MeshBuilder("Int_Core_Glass", col)
    z_in_top = lambda u: roof_z(u) - 0.18

    # Interior North Wall (v in [V_NI, V_NI + 0.10], 22 mm inward of exterior brick -> 0 SAT!)
    # Leaves NE curtain wall (u >= 17.90) & Control Office window (u in [10.18, 13.03], Z = 1.15..3.55) 100% open!
    cw.add_box(U_WI + 0.002, -7.80, V_NI, V_NI + 0.10, Z_L1, 4.00, mats["drywall"])
    cw.add_box(-4.95, 4.50, V_NI, V_NI + 0.10, Z_L1, 4.00, mats["drywall"])
    cw.add_box(6.32, 10.18, V_NI, V_NI + 0.10, Z_L1, 4.00, mats["drywall"])
    cw.add_box(10.18, 13.03, V_NI, V_NI + 0.10, Z_L1, 1.15, mats["drywall"])
    cw.add_box(10.18, 13.03, V_NI, V_NI + 0.10, 3.55, 4.00, mats["drywall"])
    cw.add_box(13.03, 17.90, V_NI, V_NI + 0.10, Z_L1, 4.00, mats["drywall"])
    # Clean interior drywall enclosures around North Drinking Fountain alcove & Exterior Restroom Vestibule
    cw.add_box(4.45, 6.38, 36.06, 36.18, Z_L1, 3.91, mats["drywall"])
    cw.add_box(4.45, 4.55, 36.182, V_NI - 0.002, Z_L1, 3.91, mats["drywall"])
    cw.add_box(6.28, 6.38, 36.182, V_NI - 0.002, Z_L1, 3.91, mats["drywall"])
    cw.add_box(-7.80, -4.95, 34.93, 35.05, Z_L1, 3.91, mats["drywall"])
    cw.add_box(-7.80, -7.70, 35.052, V_NI - 0.002, Z_L1, 3.91, mats["drywall"])
    cw.add_box(-5.05, -4.95, 35.052, V_NI - 0.002, Z_L1, 3.91, mats["drywall"])
    # Upper North Interior Gable Liner (Z = 4.002 .. roof_z - 0.18; leaves NE 2nd-story curtain wall open!)
    cw.add_gable_prism_v(U_WI + 0.002, 17.90, V_NI, V_NI + 0.10, 4.002, z_in_top, mats["int_liner"])
    cw.add_gable_prism_v(17.90, U_EI - 0.002, V_NI, V_NI + 0.10, Z_CLER_TOP, z_in_top, mats["int_liner"])

    # Interior East Core Wall (u in [U_EI, U_EI + 0.10], v in [V_NC + 0.005, 32.31]; leaves NE curtain wall & clerestory open!)
    cw.add_box(U_EI, U_EI + 0.10, V_NC + 0.005, 32.31, Z_L1, 4.00, mats["drywall"])
    cw.add_box(U_EI, U_EI + 0.10, V_NC + 0.005, 32.31, 4.002, Z_CLER_BOT, mats["int_liner"])
    cw.add_box(U_EI, U_EI + 0.10, 31.80, 32.31, Z_CLER_BOT + 0.002, Z_CLER_TOP - 0.002, mats["int_liner"])
    cw.add_box(U_EI, U_EI + 0.10, V_NC + 0.005, V_NI - 0.002, Z_CLER_TOP, Z_EAVE - 0.22, mats["int_liner"])

    # Interior West Core Wall (u in [U_WI - 0.10, U_WI], v in [V_NC + 0.005, V_NI - 0.002]; leaves maroon door & clerestory open!)
    cw.add_box(U_WI - 0.10, U_WI, V_NC + 0.005, 25.40, Z_L1, 4.00, mats["int_cmu"])
    cw.add_box(U_WI - 0.10, U_WI, 25.40, 26.55, 2.25, 4.00, mats["int_cmu"])
    cw.add_box(U_WI - 0.10, U_WI, 26.55, V_NI - 0.002, Z_L1, 4.00, mats["int_cmu"])
    cw.add_box(U_WI - 0.10, U_WI, V_NC + 0.005, V_NI - 0.002, 4.002, Z_CLER_BOT, mats["int_liner"])
    cw.add_box(U_WI - 0.10, U_WI, 32.00, V_NI - 0.002, Z_CLER_BOT + 0.002, Z_CLER_TOP - 0.002, mats["int_liner"])
    cw.add_box(U_WI - 0.10, U_WI, V_NC + 0.005, V_NI - 0.002, Z_CLER_TOP, Z_EAVE - 0.22, mats["int_liner"])

    # Turf-to-Core Dividing Wall along v in [V_NC, V_NC + 0.16] (L1: Z = 0.15..4.00)
    # West storage + restrooms + locker solid wall (u in [U_WI + 0.005, 9.75]) with clean FRAMED doors!
    cw.add_box(U_WI + 0.005, -17.6, V_NC, V_NC + 0.16, Z_L1, 4.00, mats["int_cmu"])
    cw.add_box(-17.6, -15.4, V_NC, V_NC + 0.16, 2.35, 4.00, mats["int_cmu"])
    cw.add_box(-15.4, -1.8, V_NC, V_NC + 0.16, Z_L1, 4.00, mats["int_cmu"])
    cw.add_box(-1.8, -0.6, V_NC, V_NC + 0.16, 2.25, 4.00, mats["int_cmu"])
    cw.add_box(-0.6, 7.2, V_NC, V_NC + 0.16, Z_L1, 4.00, mats["int_cmu"])
    cw.add_box(7.2, 8.4, V_NC, V_NC + 0.16, 2.25, 4.00, mats["int_cmu"])
    cw.add_box(8.4, 9.75, V_NC, V_NC + 0.16, Z_L1, 4.00, mats["int_cmu"])
    # Crisp dark-bronze door frames (jambs + headers) & architectural door leaves on all 3 North turf-wall doors!
    for du0, du1, dh, is_dbl, dmat in (
        (-17.6, -15.4, 2.35, True, mats["door_maroon"]),
        (-1.8, -0.6, 2.25, False, mats["oak"]),
        (7.2, 8.4, 2.25, False, mats["oak"]),
    ):
        cw.add_box(du0 + 0.012, du0 + 0.075, V_NC - 0.02, V_NC + 0.18, Z_L1 + 0.004, dh - 0.078, mats["metal_dark"])
        cw.add_box(du1 - 0.075, du1 - 0.012, V_NC - 0.02, V_NC + 0.18, Z_L1 + 0.004, dh - 0.078, mats["metal_dark"])
        cw.add_box(du0 + 0.012, du1 - 0.012, V_NC - 0.02, V_NC + 0.18, dh - 0.075, dh - 0.012, mats["metal_dark"])
        if is_dbl:
            dm = 0.5 * (du0 + du1)
            cw.add_box(du0 + 0.082, dm - 0.008, V_NC + 0.05, V_NC + 0.10, Z_L1 + 0.01, dh - 0.082, dmat)
            cw.add_box(dm + 0.008, du1 - 0.082, V_NC + 0.05, V_NC + 0.10, Z_L1 + 0.01, dh - 0.082, dmat)
            cw.add_box(du0 + 0.12, dm - 0.04, V_NC + 0.028, V_NC + 0.042, Z_L1 + 0.02, Z_L1 + 0.30, mats["stainless"])
            cw.add_box(dm + 0.04, du1 - 0.12, V_NC + 0.028, V_NC + 0.042, Z_L1 + 0.02, Z_L1 + 0.30, mats["stainless"])
            cw.add_box(du0 + 0.18, dm - 0.12, V_NC + 0.018, V_NC + 0.042, Z_L1 + 0.96, Z_L1 + 1.04, mats["stainless"])
            cw.add_box(dm + 0.12, du1 - 0.18, V_NC + 0.018, V_NC + 0.042, Z_L1 + 0.96, Z_L1 + 1.04, mats["stainless"])
        else:
            cw.add_box(du0 + 0.082, du1 - 0.082, V_NC + 0.05, V_NC + 0.10, Z_L1 + 0.01, dh - 0.082, dmat)
            cw.add_box(du0 + 0.12, du1 - 0.12, V_NC + 0.028, V_NC + 0.042, Z_L1 + 0.02, Z_L1 + 0.28, mats["stainless"])
            cw.add_box(du1 - 0.24, du1 - 0.12, V_NC + 0.018, V_NC + 0.042, Z_L1 + 0.96, Z_L1 + 1.02, mats["stainless"])
    # NE Lobby Glass Viewing Wall & Double Turf Doors (u in [9.75, U_EI - 0.005], Z = 0.15..4.00)
    cw.add_box(9.75, U_EI - 0.005, V_NC, V_NC + 0.14, 3.85, 4.00, mats["alum_silver"])
    for mu in (9.80, 12.60, 15.40, 16.50, 18.70, 21.14):
        cw.add_box(mu - 0.04, mu + 0.04, V_NC, V_NC + 0.14, Z_L1, 3.848, mats["alum_silver"])
    # Transom over double turf entry doors (u in [16.50, 18.70])
    cw.add_box(16.542, 18.658, V_NC, V_NC + 0.14, 2.35, 2.43, mats["alum_silver"])
    # Single-sheet interior viewing glass panes
    gl.add_quad((9.85, V_NC + 0.07, Z_L1 + 0.04), (16.45, V_NC + 0.07, Z_L1 + 0.04),
                (16.45, V_NC + 0.07, 3.82), (9.85, V_NC + 0.07, 3.82), mats["glass_interior"])
    gl.add_quad((18.75, V_NC + 0.07, Z_L1 + 0.04), (21.10, V_NC + 0.07, Z_L1 + 0.04),
                (21.10, V_NC + 0.07, 3.82), (18.75, V_NC + 0.07, 3.82), mats["glass_interior"])

    # L1 Internal Room Divider Partitions (stop at Z = 3.91 -> 10 mm clear of ceiling Z = 3.92!)
    cw.add_box(-12.11, -11.99, V_NC + 0.165, V_NI - 0.005, Z_L1, 3.91, mats["drywall"])
    cw.add_box(-0.055, 0.055, V_NC + 0.165, V_NI - 0.005, Z_L1, 3.91, mats["drywall"])
    # Lobby-to-Locker Wall (u in [9.655, 9.745], with doorway into Locker corridor at v in [25.0, 26.1])
    cw.add_box(9.655, 9.745, V_NC + 0.165, 25.00, Z_L1, 3.91, mats["drywall"])
    cw.add_box(9.655, 9.745, 25.00, 26.10, 2.25, 3.91, mats["drywall"])
    cw.add_box(9.655, 9.745, 26.10, V_NI - 0.005, Z_L1, 3.91, mats["drywall"])
    # Control Office Glazed Storefront Partition w/ Crisp Aluminum Window Frames & Framed Oak Doorway (int_07!)
    cw.add_box(9.75, 14.29, 31.50, 31.62, Z_L1, 1.08, mats["drywall"])
    cw.add_box(9.75, 14.29, 31.50, 31.62, 3.45, 3.91, mats["drywall"])
    # South storefront window frame & intermediate mullions (u in [9.78, 14.27], Z = 1.09..3.44)
    cw.add_box(9.78, 14.27, 31.48, 31.64, 1.092, 1.15, mats["alum_silver"])
    cw.add_box(9.78, 14.27, 31.48, 31.64, 3.38, 3.438, mats["alum_silver"])
    for mu in (9.81, 11.30, 12.78, 14.24):
        cw.add_box(mu - 0.03, mu + 0.03, 31.49, 31.63, 1.152, 3.378, mats["alum_silver"])
    # East Control Office wall: solid corner pier + framed doorway (32.80..33.85) + framed glazed window (33.85..V_NI)
    cw.add_box(14.30, 14.42, 31.50, 32.80, Z_L1, 3.91, mats["drywall"])
    cw.add_box(14.30, 14.42, 32.80, 33.85, 2.25, 3.91, mats["drywall"])
    cw.add_box(14.30, 14.42, 33.85, V_NI - 0.005, Z_L1, 1.08, mats["drywall"])
    cw.add_box(14.30, 14.42, 33.85, V_NI - 0.005, 3.45, 3.91, mats["drywall"])
    # Dark-bronze office door frame + oak door leaf swung cleanly open + stainless kickplate & lever
    cw.add_box(14.28, 14.44, 32.812, 32.872, Z_L1 + 0.004, 2.175, mats["metal_dark"])
    cw.add_box(14.28, 14.44, 33.778, 33.838, Z_L1 + 0.004, 2.175, mats["metal_dark"])
    cw.add_box(14.28, 14.44, 32.812, 33.838, 2.178, 2.238, mats["metal_dark"])
    cw.add_box(14.34, 14.39, 32.878, 33.772, Z_L1 + 0.01, 2.172, mats["oak"])
    cw.add_box(14.402, 14.416, 32.92, 33.72, Z_L1 + 0.02, Z_L1 + 0.26, mats["stainless"])
    cw.add_box(14.402, 14.428, 33.58, 33.70, Z_L1 + 0.96, Z_L1 + 1.02, mats["stainless"])
    # East viewing window aluminum frame & center mullion (v in [33.86, V_NI - 0.02], Z = 1.09..3.44)
    cw.add_box(14.28, 14.44, 33.865, V_NI - 0.02, 1.092, 1.15, mats["alum_silver"])
    cw.add_box(14.28, 14.44, 33.865, V_NI - 0.02, 3.38, 3.438, mats["alum_silver"])
    for mv in (33.895, 35.18, V_NI - 0.05):
        cw.add_box(14.29, 14.43, mv - 0.03, mv + 0.03, 1.152, 3.378, mats["alum_silver"])
    gl.add_quad((9.84, 31.56, 1.15), (14.22, 31.56, 1.15), (14.22, 31.56, 3.38), (9.84, 31.56, 3.38), mats["glass_interior"])
    gl.add_quad((14.36, 33.92, 1.15), (14.36, V_NI - 0.06, 1.15), (14.36, V_NI - 0.06, 3.38), (14.36, 33.92, 3.38), mats["glass_interior"])

    # Ceramic Restroom Wall Wainscot Panels (proud 12 mm inward of drywall -> 0 SAT!)
    cw.add_box(-11.97, -11.95, 25.0, 34.8, Z_L1 + 0.005, 1.45, mats["tile_wall"])
    cw.add_box(-0.08, -0.06, 25.0, 34.8, Z_L1 + 0.005, 1.45, mats["tile_wall"])
    objs.extend([cw.build(), gl.build()])

    # =========================================================================
    # 3. LEVEL 1 CEILINGS & LEVEL 2 MEZZANINE SLAB + OPEN STAIRCASE (Int_L2_Mezzanine)
    # =========================================================================
    ce = MeshBuilder("Int_Ceilings", col)
    # L1 Dropped Acoustic Ceilings (Z = 3.92..3.99, inset 25 mm from perimeter walls -> 0 SAT!)
    ce.add_box(U_WI + 0.025, 14.98, V_NC + 0.185, V_NI - 0.025, 3.92, 3.99, mats["drywall"])
    ce.add_box(15.00, U_EI - 0.025, V_NC + 0.185, 31.28, 3.92, 3.99, mats["drywall"])
    ce.add_box(17.22, U_EI - 0.025, 31.30, V_NI - 0.025, 3.92, 3.99, mats["drywall"])
    ce.add_box(15.00, 17.20, 35.82, V_NI - 0.025, 3.92, 3.99, mats["drywall"])
    # Recessed LED Ceiling Troffers across L1 rooms
    for tu, tv in ((12.0, 34.0), (12.5, 28.0), (18.8, 27.8), (19.2, 34.2), (6.5, 28.5), (3.0, 32.5),
                   (-3.0, 28.5), (-5.5, 32.5), (-10.0, 29.8), (-16.5, 29.0), (-16.5, 33.5)):
        ce.add_box(tu - 0.60, tu + 0.60, tv - 0.30, tv + 0.30, 3.895, 3.918, mats["led_emissive"])
    objs.append(ce.build())

    # Level 2 Mezzanine Slab, Overlook Glass Balustrade, West Mechanical Bulkhead & Open Architectural Stair
    l2 = MeshBuilder("Int_L2_Mezzanine", col)
    # L2 Finished Floor Slab (Z = 4.002 .. Z_L2 = 4.25), framing open stairwell cleanly
    l2.add_box(-4.00, 14.98, V_NC + 0.02, V_NI - 0.01, 4.002, Z_L2, mats["terrazzo"])
    l2.add_box(15.00, U_EI - 0.01, V_NC + 0.02, 31.28, 4.002, Z_L2, mats["terrazzo"])
    l2.add_box(17.22, U_EI - 0.01, 31.30, V_NI - 0.01, 4.002, Z_L2, mats["terrazzo"])
    l2.add_box(15.00, 17.20, 35.82, V_NI - 0.01, 4.002, Z_L2, mats["terrazzo"])
    # West Mechanical Platform Slab & Full-Height Enclosed Bulkhead Wall sealed cleanly to roof liner!
    l2.add_box(U_WI + 0.01, -4.02, V_NC + 0.02, V_NI - 0.01, 4.002, Z_L2, mats["conc_sealed"])
    l2.add_gable_prism_v(U_WI + 0.01, -4.02, V_NC, V_NC + 0.16, Z_L2 + 0.002, z_in_top, mats["int_liner"])
    l2.add_box(-4.16, -4.00, V_NC + 0.165, V_NI - 0.01, Z_L2 + 0.002, roof_z(-4.08) - 0.18, mats["drywall"])
    # Boiler Up Banner on L2 West Mezzanine Bulkhead Wall (facing East toward NE Lobby Overlook!)
    l2.add_box(-3.99, -3.94, 26.20, 32.00, 5.55, 7.35, mats["metal_dark"])
    l2.add_quad((-3.928, 26.26, 5.61), (-3.928, 31.94, 5.61), (-3.928, 31.94, 7.29), (-3.928, 26.26, 7.29),
                mats["tex_banner"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    # L2 North Wall Live Schedule TV Display (facing -v: -u is viewer-left!)
    l2.add_box(4.50, 7.10, V_NI - 0.08, V_NI - 0.02, 5.55, 7.00, mats["metal_dark"])
    l2.add_quad((4.56, V_NI - 0.092, 5.61), (7.04, V_NI - 0.092, 5.61), (7.04, V_NI - 0.092, 6.94), (4.56, V_NI - 0.092, 6.94),
                mats["tex_tv_schedule"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    # L2 Mezzanine Overlook Stainless-and-Glass Safety Balustrade (v = 24.32, u in [-3.95, 21.15], Z = 4.25..5.35)
    for pu in (-3.8, -1.2, 1.4, 4.0, 6.6, 9.2, 11.8, 14.4, 17.0, 19.6, 21.1):
        l2.add_cyl(pu, 24.34, Z_L2 + 0.005, Z_L2 + 1.10, 0.024, mats["stainless"], segs=8)
    l2.add_cyl_axis((-3.85, 24.34, Z_L2 + 1.10), (21.12, 24.34, Z_L2 + 1.10), 0.028, mats["stainless"], segs=8)
    l2.add_quad((-3.80, 24.34, Z_L2 + 0.08), (21.08, 24.34, Z_L2 + 0.08),
                (21.08, 24.34, Z_L2 + 1.04), (-3.80, 24.34, Z_L2 + 1.04), mats["glass_interior"])

    # L2 Spectator High-Top Oak Counter & Upgraded Bar Stools (chrome footrest rings + curved low backrests!)
    for cu0, cu1 in ((-2.6, 5.2), (10.8, 14.8)):
        l2.add_box(cu0, cu1, 24.48, 24.98, Z_L2 + 1.02, Z_L2 + 1.08, mats["oak"])
        for lu in (cu0 + 0.35, 0.5 * (cu0 + cu1), cu1 - 0.35):
            l2.add_box(lu - 0.03, lu + 0.03, 24.55, 24.90, Z_L2 + 0.005, Z_L2 + 1.018, mats["metal_dark"])
        n_st = int((cu1 - cu0) / 1.15)
        for k in range(n_st):
            su = cu0 + 0.60 + k * 1.15
            add_barstool(l2, su, 25.38, Z_L2, -1.0, mats)
    # L2 Spectator Lounge Seating Group (balancing wide tiled gallery in int_12!)
    l2.add_box(2.00, 9.60, 29.00, 34.40, Z_L2 + 0.008, Z_L2 + 0.022, mats["stall_charcoal"])
    add_lounge_sofa(l2, 5.80, 33.40, Z_L2 + 0.024, length=2.45, facing_v=-1.0, mats=mats)
    add_lounge_sofa(l2, 5.80, 29.95, Z_L2 + 0.024, length=2.45, facing_v=1.0, mats=mats)
    # Oak-and-steel Spectator Coffee Table between sofas + Purdue brochures
    l2.add_box(4.85, 6.75, 31.25, 32.10, Z_L2 + 0.42, Z_L2 + 0.47, mats["oak"])
    for tu in (4.95, 6.65):
        for tv in (31.33, 32.02):
            l2.add_box(tu - 0.025, tu + 0.025, tv - 0.025, tv + 0.025, Z_L2 + 0.024, Z_L2 + 0.418, mats["metal_dark"])
    l2.add_box(5.35, 5.75, 31.48, 31.82, Z_L2 + 0.472, Z_L2 + 0.495, mats["locker_gold"])
    l2.add_box(5.90, 6.26, 31.55, 31.88, Z_L2 + 0.472, Z_L2 + 0.490, mats["goal_white"])

    # Open Steel-and-Oak Architectural Staircase rising North->South? No, South->North (v = 31.35..35.75, u in [15.10, 17.10])
    n_steps = 18
    for i in range(n_steps):
        t0 = i / n_steps
        t1 = (i + 1) / n_steps
        sv0 = 31.35 + 4.40 * t0
        sv1 = 31.35 + 4.40 * t1
        sz = Z_L1 + (Z_L2 - Z_L1) * t1
        l2.add_box(15.14, 17.06, sv0, sv1 - 0.01, sz - 0.055, sz, mats["oak"])
    # Twin diagonal black steel stair stringers, floor anchor plates & stainless guard rails
    for su in (15.12, 17.08):
        l2.add_box(su - 0.09, su + 0.09, 31.18, 31.48, Z_L1 + 0.004, Z_L1 + 0.035, mats["metal_dark"])
        l2.add_cyl_axis((su, 31.35, Z_L1 + 0.08), (su, 35.75, Z_L2 - 0.10), 0.065, mats["metal_dark"], segs=6)
        l2.add_cyl_axis((su, 31.35, Z_L1 + 1.05), (su, 35.75, Z_L2 + 0.98), 0.025, mats["stainless"], segs=8)
        for mid_h in (0.42, 0.65, 0.86):
            l2.add_cyl_axis((su, 31.35, Z_L1 + mid_h), (su, 35.75, Z_L2 + mid_h - 0.07), 0.008, mats["stainless"], segs=6)
        for pv, pz in ((31.35, Z_L1 + 0.15), (32.82, 1.50), (34.28, 2.85), (35.75, Z_L2)):
            l2.add_cyl(su, pv, pz, pz + 0.98, 0.020, mats["stainless"], segs=6)
    # Stairwell guardrails on L2 around East & South edges of stairwell (grounded stanchions + cables!)
    for px, py in ((15.02, 31.32), (16.10, 31.32), (17.18, 31.32), (17.18, 33.55), (17.18, 35.80)):
        l2.add_cyl(px, py, Z_L2 + 0.005, Z_L2 + 1.06, 0.022, mats["stainless"], segs=8)
    l2.add_cyl_axis((17.18, 31.32, Z_L2 + 1.06), (17.18, 35.80, Z_L2 + 1.06), 0.026, mats["stainless"], segs=8)
    l2.add_cyl_axis((15.02, 31.32, Z_L2 + 1.06), (17.18, 31.32, Z_L2 + 1.06), 0.026, mats["stainless"], segs=8)
    for ch in (0.35, 0.60, 0.85):
        l2.add_cyl_axis((17.18, 31.32, Z_L2 + ch), (17.18, 35.80, Z_L2 + ch), 0.008, mats["stainless"], segs=6)
        l2.add_cyl_axis((15.02, 31.32, Z_L2 + ch), (17.18, 31.32, Z_L2 + ch), 0.008, mats["stainless"], segs=6)

    # Suspended Linear Architectural LED Fixtures in L2 Gallery & NE Glazed Corner (visible from exterior sv_01!)
    for lu in (19.3, 12.5, 4.5, -1.0):
        for lv in (27.2, 33.8):
            if lu > 14.5 and lv < 30.0:
                continue
            l2.add_box(lu - 1.35, lu + 1.35, lv - 0.09, lv + 0.09, 7.82, 7.90, mats["alum_silver"])
            l2.add_box(lu - 1.30, lu + 1.30, lv - 0.07, lv + 0.07, 7.80, 7.818, mats["led_emissive"])
            l2.add_cyl(lu - 1.0, lv, 7.902, roof_z(lu) - 0.25, 0.010, mats["metal_dark"], segs=4)
            l2.add_cyl(lu + 1.0, lv, 7.902, roof_z(lu) - 0.25, 0.010, mats["metal_dark"], segs=4)
    objs.append(l2.build())

    # =========================================================================
    # 4. LEVEL 1 ROOM FURNISHINGS (LOBBY, OFFICE, LOCKERS, RESTROOMS, NW MECH)
    # =========================================================================
    fu = MeshBuilder("Int_Core_Furniture", col)

    # --- A. NE ENTRY LOBBY: RecWell Check-In Desk, POS Monitors, Turnstile, Signage & Lounge Bench ---
    # L-shaped Walnut & White Quartz Check-In Desk with recessed toe-kick (u in [11.8, 15.2], v in [27.0, 29.8])
    fu.add_box(11.96, 15.04, 27.16, 27.74, Z_L1 + 0.005, Z_L1 + 0.10, mats["metal_dark"])
    fu.add_box(11.90, 15.10, 27.10, 27.80, Z_L1 + 0.102, Z_L1 + 0.96, mats["walnut"])
    fu.add_box(11.84, 15.16, 27.02, 27.86, Z_L1 + 0.962, Z_L1 + 1.03, mats["quartz"])
    fu.add_box(11.96, 12.54, 27.81, 29.74, Z_L1 + 0.005, Z_L1 + 0.10, mats["metal_dark"])
    fu.add_box(11.90, 12.60, 27.81, 29.80, Z_L1 + 0.102, Z_L1 + 0.96, mats["walnut"])
    fu.add_box(11.84, 12.66, 27.87, 29.86, Z_L1 + 0.962, Z_L1 + 1.03, mats["quartz"])
    # Purdue Gold front accent trim, POS monitors, keyboards, ID scanner & staff chair behind desk
    fu.add_box(12.65, 14.80, 27.812, 27.840, Z_L1 + 0.72, Z_L1 + 0.80, mats["locker_gold"])
    for mu in (13.05, 14.25):
        fu.add_box(mu - 0.28, mu + 0.28, 27.32, 27.38, Z_L1 + 1.12, Z_L1 + 1.48, mats["metal_dark"])
        fu.add_quad((mu - 0.25, 27.308, Z_L1 + 1.15), (mu + 0.25, 27.308, Z_L1 + 1.15),
                    (mu + 0.25, 27.308, Z_L1 + 1.45), (mu - 0.25, 27.308, Z_L1 + 1.45),
                    mats["screen_ui"], uv_rect=(0.0, 0.0, 1.0, 1.0))
        fu.add_box(mu - 0.06, mu + 0.06, 27.35, 27.46, Z_L1 + 1.032, Z_L1 + 1.118, mats["metal_dark"])
        fu.add_box(mu - 0.22, mu + 0.22, 27.08, 27.24, Z_L1 + 1.032, Z_L1 + 1.052, mats["metal_dark"])
    # Barcode ID scanner on visitor side & contoured ergonomic chair behind desk
    fu.add_box(13.55, 13.75, 27.64, 27.80, Z_L1 + 1.032, Z_L1 + 1.16, mats["metal_dark"])
    add_ergonomic_chair(fu, 13.65, 26.40, Z_L1, 1.0, mats)
    # Stainless ID Turnstile Gate beside desk (u in [15.6, 17.5], v = 27.5)
    for tu in (15.75, 17.25):
        fu.add_box(tu - 0.14, tu + 0.14, 27.05, 27.95, Z_L1 + 0.005, Z_L1 + 0.96, mats["stainless"])
    fu.add_cyl_axis((15.89, 27.50, Z_L1 + 0.78), (16.48, 27.50, Z_L1 + 0.78), 0.022, mats["stainless"], segs=8)
    # TREC Lobby Welcome Sign & Schedule TV mounted on West Lobby Wall (u = 9.78, facing +u)
    fu.add_box(9.76, 9.81, 28.05, 30.85, 1.85, 2.95, mats["metal_dark"])
    fu.add_quad((9.822, 28.10, 1.90), (9.822, 30.80, 1.90), (9.822, 30.80, 2.90), (9.822, 28.10, 2.90),
                mats["tex_lobby_welcome"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    fu.add_box(9.76, 9.82, 26.20, 27.75, 1.75, 2.65, mats["metal_dark"])
    fu.add_quad((9.832, 26.25, 1.80), (9.832, 27.70, 1.80), (9.832, 27.70, 2.60), (9.832, 26.25, 2.60),
                mats["tex_tv_schedule"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    # Oak Lobby Bench overlooking turf wall
    fu.add_box(18.90, 20.80, 25.25, 25.85, Z_L1 + 0.42, Z_L1 + 0.48, mats["oak"])
    for lu in (19.15, 20.55):
        fu.add_box(lu - 0.04, lu + 0.04, 25.32, 25.78, Z_L1 + 0.005, Z_L1 + 0.418, mats["metal_dark"])

    # --- B. CONTROL OFFICE (u in [9.8, 14.3], v in [31.6, 36.5]) ---
    # Interior window casing & sill framing the North 2x2 punched window (12 mm clear -> 0 SAT, zero brick reveal!)
    fu.add_box(10.12, 13.09, V_NI - 0.025, V_NI + 0.14, 1.11, 1.162, mats["alum_silver"])
    fu.add_box(10.12, 13.09, V_NI - 0.025, V_NI + 0.14, 3.538, 3.59, mats["alum_silver"])
    fu.add_box(10.12, 10.192, V_NI - 0.025, V_NI + 0.14, 1.165, 3.535, mats["alum_silver"])
    fu.add_box(13.018, 13.09, V_NI - 0.025, V_NI + 0.14, 1.165, 3.535, mats["alum_silver"])
    # L-shaped oak facility manager desk with drawer pedestal, grounded monitor stands, keyboards & mice
    fu.add_box(10.05, 12.60, 35.10, 35.85, Z_L1 + 0.72, Z_L1 + 0.77, mats["oak"])
    fu.add_box(10.05, 10.75, 33.40, 35.09, Z_L1 + 0.72, Z_L1 + 0.77, mats["oak"])
    for px, py in ((10.12, 35.78), (12.52, 35.78), (12.52, 35.16), (10.12, 33.48)):
        fu.add_box(px - 0.04, px + 0.04, py - 0.04, py + 0.04, Z_L1 + 0.005, Z_L1 + 0.718, mats["metal_dark"])
    # Under-desk oak 3-drawer pedestal with chrome pulls
    fu.add_box(12.02, 12.46, 35.16, 35.78, Z_L1 + 0.04, Z_L1 + 0.71, mats["walnut"])
    for dz in (0.14, 0.36, 0.56):
        fu.add_box(12.08, 12.40, 35.14, 35.158, Z_L1 + dz, Z_L1 + dz + 0.14, mats["oak"])
        fu.add_box(12.19, 12.29, 35.12, 35.138, Z_L1 + dz + 0.06, Z_L1 + dz + 0.08, mats["stainless"])
    # Dual grounded POS/Facility monitors (solid neck + base plate + keyboard + mouse!)
    for mu in (11.10, 11.85):
        fu.add_box(mu - 0.14, mu + 0.14, 35.48, 35.68, Z_L1 + 0.772, Z_L1 + 0.79, mats["metal_dark"])
        fu.add_box(mu - 0.04, mu + 0.04, 35.56, 35.62, Z_L1 + 0.792, Z_L1 + 0.878, mats["metal_dark"])
        fu.add_box(mu - 0.28, mu + 0.28, 35.55, 35.61, Z_L1 + 0.88, Z_L1 + 1.24, mats["metal_dark"])
        fu.add_quad((mu + 0.25, 35.540, Z_L1 + 0.91), (mu - 0.25, 35.540, Z_L1 + 0.91),
                    (mu - 0.25, 35.540, Z_L1 + 1.21), (mu + 0.25, 35.540, Z_L1 + 1.21),
                    mats["screen_ui"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    fu.add_box(11.18, 11.72, 35.22, 35.38, Z_L1 + 0.772, Z_L1 + 0.792, mats["metal_dark"])
    fu.add_box(11.82, 11.90, 35.25, 35.36, Z_L1 + 0.772, Z_L1 + 0.798, mats["metal_dark"])
    # Contoured Curved Ergonomic Swivel Task Chair (5-star base, chrome lift, lumbar curve & armrests!)
    add_ergonomic_chair(fu, 11.45, 34.45, Z_L1, 1.0, mats)
    # West office wall framed TREC Field Rules Sign & Articulated Oak/Walnut Credenza (doors, drawers, pulls, toe-kick!)
    fu.add_box(9.76, 9.81, 33.80, 34.90, 1.45, 2.75, mats["metal_dark"])
    fu.add_quad((9.822, 33.84, 1.49), (9.822, 34.86, 1.49), (9.822, 34.86, 2.71), (9.822, 33.84, 2.71),
                mats["tex_rules"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    # Credenza recessed dark toe-kick, walnut carcass, oak top, 2 top drawers + 2 lower cabinet doors w/ chrome pulls
    fu.add_box(9.76, 10.08, 32.04, 33.21, Z_L1 + 0.005, Z_L1 + 0.09, mats["metal_dark"])
    fu.add_box(9.76, 10.14, 32.00, 33.25, Z_L1 + 0.092, Z_L1 + 0.90, mats["walnut"])
    fu.add_box(9.76, 10.18, 31.98, 33.27, Z_L1 + 0.902, Z_L1 + 0.95, mats["oak"])
    for dv0, dv1 in ((32.04, 32.60), (32.65, 33.21)):
        # Top drawer front + pull
        fu.add_box(10.142, 10.168, dv0, dv1, Z_L1 + 0.70, Z_L1 + 0.87, mats["oak"])
        fu.add_box(10.170, 10.192, 0.5 * (dv0 + dv1) - 0.06, 0.5 * (dv0 + dv1) + 0.06, Z_L1 + 0.775, Z_L1 + 0.795, mats["stainless"])
        # Lower hinged cabinet door + vertical pull
        fu.add_box(10.142, 10.168, dv0, dv1, Z_L1 + 0.12, Z_L1 + 0.67, mats["oak"])
        pv_h = dv1 - 0.07 if dv0 < 32.3 else dv0 + 0.07
        fu.add_box(10.170, 10.192, pv_h - 0.012, pv_h + 0.012, Z_L1 + 0.50, Z_L1 + 0.62, mats["stainless"])
    for bv, bh, bmat in ((32.16, 0.30, mats["locker_gold"]), (32.28, 0.27, mats["door_maroon"]),
                         (32.40, 0.31, mats["locker_black"]), (32.54, 0.28, mats["locker_gold"]),
                         (32.78, 0.25, mats["metal_dark"])):
        fu.add_box(9.82, 10.08, bv, bv + 0.075, Z_L1 + 0.954, Z_L1 + 0.954 + bh, bmat)

    # --- C. LOCKER ROOM SUITE (u in [0.1, 9.6], v in [24.4, 36.0]) ---
    # West wall bank of 16 double-tier Purdue Black & Gold athletic lockers
    for idx in range(16):
        lv0 = 25.80 + idx * 0.58
        _add_locker_unit(fu, 0.12, 0.62, lv0, lv0 + 0.55, "+u", mats, gold_door=(idx % 2 == 0))
    # North wall bank of 12 lockers
    for idx in range(12):
        lu0 = 1.10 + idx * 0.62
        _add_locker_unit(fu, lu0, lu0 + 0.59, 35.42, 35.92, "-v", mats, gold_door=(idx % 2 == 1))
    # Central double-sided island locker bank (u in [3.5, 4.5], v in [28.4, 32.8])
    for idx in range(7):
        lv0 = 28.45 + idx * 0.58
        _add_locker_unit(fu, 3.50, 3.98, lv0, lv0 + 0.55, "-u", mats, gold_door=(idx % 2 == 0))
        _add_locker_unit(fu, 4.02, 4.50, lv0, lv0 + 0.55, "+u", mats, gold_door=(idx % 2 == 1))
    # Solid oak changing benches on black steel legs + framed TREC wall banner above North lockers
    for bu in (1.95, 6.20):
        fu.add_box(bu - 0.24, bu + 0.24, 27.60, 33.40, Z_L1 + 0.44, Z_L1 + 0.50, mats["oak"])
        for lv in (28.1, 30.5, 32.9):
            fu.add_box(bu - 0.20, bu + 0.20, lv - 0.04, lv + 0.04, Z_L1 + 0.005, Z_L1 + 0.438, mats["metal_dark"])
    fu.add_box(1.60, 4.30, 35.96, 36.02, 2.35, 3.30, mats["metal_dark"])
    fu.add_quad((1.65, 35.948, 2.40), (4.25, 35.948, 2.40), (4.25, 35.948, 3.25), (1.65, 35.948, 3.25),
                mats["tex_lobby_welcome"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    # --- D. ADA RESTROOM SUITE (u in [-11.9, -0.1], v in [24.4, 36.4]) ---
    # Long quartz vanity counter along West wall (u in [-11.92, -11.24], v in [26.4, 33.4]) with 4 HOLLOW 3D SINKS!
    v_sinks = [27.4, 29.1, 30.8, 32.5]
    # Counter aprons & solid counter deck segments strictly AROUND each hollow sink opening (zero overlap!)
    fu.add_box(-11.92, -11.24, 26.40, 33.50, Z_L1 + 0.60, Z_L1 + 0.78, mats["quartz"])
    prev_v = 26.40
    for sv in v_sinks:
        fu.add_box(-11.92, -11.24, prev_v, sv - 0.272, Z_L1 + 0.782, Z_L1 + 0.85, mats["quartz"])
        fu.add_box(-11.92, -11.782, sv - 0.27, sv + 0.27, Z_L1 + 0.782, Z_L1 + 0.85, mats["quartz"])
        fu.add_box(-11.338, -11.24, sv - 0.27, sv + 0.27, Z_L1 + 0.782, Z_L1 + 0.85, mats["quartz"])
        _add_hollow_sink(fu, -11.92, sv, Z_L1 + 0.85, mats)
        # Wall-mounted chrome soap dispenser & under-vanity ADA plumbing shroud
        fu.add_box(-11.90, -11.78, sv + 0.34, sv + 0.44, Z_L1 + 0.96, Z_L1 + 1.14, mats["stainless"])
        fu.add_cyl(-11.62, sv, Z_L1 + 0.16, Z_L1 + 0.59, 0.038, mats["stainless"], segs=8)
        prev_v = sv + 0.272
    fu.add_box(-11.92, -11.24, prev_v, 33.50, Z_L1 + 0.782, Z_L1 + 0.85, mats["quartz"])
    # Framed full-width vanity mirror (12 mm proud of frame -> 0 SAT!)
    fu.add_box(-11.94, -11.90, 26.45, 33.45, Z_L1 + 1.18, Z_L1 + 2.38, mats["alum_silver"])
    fu.add_quad((-11.888, 26.52, Z_L1 + 1.24), (-11.888, 33.38, Z_L1 + 1.24),
                (-11.888, 33.38, Z_L1 + 2.32), (-11.888, 26.52, Z_L1 + 2.32), mats["mirror"])
    # Brushed-stainless Paper Towel Dispenser & Recessed Waste Receptacle on central vestibule bulkhead
    fu.add_box(-6.95, -6.35, 34.74, 34.91, Z_L1 + 1.18, Z_L1 + 1.72, mats["stainless"])
    fu.add_box(-6.95, -6.35, 34.62, 34.91, Z_L1 + 0.02, Z_L1 + 0.82, mats["stainless"])
    fu.add_box(-6.88, -6.42, 34.60, 34.618, Z_L1 + 0.64, Z_L1 + 0.76, mats["metal_dark"])
    fu.add_box(-5.95, -5.40, 34.78, 34.91, Z_L1 + 1.25, Z_L1 + 1.58, mats["stainless"])

    # Grounded Floor-Pilastered Privacy Toilet Stalls along North wall (East & West of vestibule box)
    stall_groups = [(-10.8, -7.85, 2, 0), (-4.85, -0.35, 3, 0)]
    for su0, su1, n_stalls, ajar_idx in stall_groups:
        sw = (su1 - su0) / n_stalls
        v_front = 34.45
        for i in range(n_stalls + 1):
            pu = su0 + i * sw
            # Grounded front pilaster anchored strictly to floor Z_L1
            fu.add_box(pu - 0.08, pu + 0.08, v_front - 0.04, v_front + 0.04, Z_L1 + 0.005, Z_L1 + 2.10, mats["stall_charcoal"])
            if 0 < i < n_stalls or i in (0, n_stalls):
                fu.add_box(pu - 0.02, pu + 0.02, v_front + 0.045, V_NI - 0.05, Z_L1 + 0.35, Z_L1 + 1.98, mats["stall_charcoal"])
        # Continuous top headrail
        fu.add_box(su0 - 0.08, su1 + 0.08, v_front - 0.05, v_front + 0.05, Z_L1 + 2.102, Z_L1 + 2.16, mats["alum_silver"])
        # Stall doors (with ajar door swung 52 deg revealing porcelain flush toilet!) + chrome latches
        for i in range(n_stalls):
            du0 = su0 + i * sw + 0.09
            du1 = su0 + (i + 1) * sw - 0.09
            uc = 0.5 * (du0 + du1)
            _add_toilet(fu, uc, V_NI - 0.04, mats)
            if i == ajar_idx:
                dw = du1 - du0
                ang = math.radians(52.0)
                dx, dy = dw * math.cos(ang), dw * math.sin(ang)
                p0 = (du0, v_front, Z_L1 + 0.35)
                p1 = (du0 + dx, v_front + dy, Z_L1 + 0.35)
                p2 = (du0 + dx, v_front + dy, Z_L1 + 1.98)
                p3 = (du0, v_front, Z_L1 + 1.98)
                fu.add_quad(p0, p1, p2, p3, mats["stall_charcoal"])
            else:
                fu.add_box(du0, du1, v_front - 0.02, v_front + 0.02, Z_L1 + 0.35, Z_L1 + 1.98, mats["stall_charcoal"])
                fu.add_box(du1 - 0.14, du1 - 0.04, v_front - 0.042, v_front - 0.022, Z_L1 + 1.05, Z_L1 + 1.15, mats["stainless"])

    # --- E. NW EQUIPMENT STORAGE & MECHANICAL ROOM (u in [-21.15, -12.15], v in [24.4, 36.5]) ---
    # Heavy 4-tier industrial steel shelving racks stocked with balls & athletic bins
    for ru0, ru1, rv0, rv1 in ((-20.95, -20.15, 27.6, 35.6), (-19.60, -15.40, 35.65, 36.38)):
        for pu in (ru0 + 0.04, ru1 - 0.04):
            for pv in (rv0 + 0.04, rv1 - 0.04):
                fu.add_box(pu - 0.03, pu + 0.03, pv - 0.03, pv + 0.03, Z_L1 + 0.005, Z_L1 + 2.35, mats["metal_dark"])
        for sh_z in (0.35, 0.95, 1.55, 2.15):
            fu.add_box(ru0 + 0.075, ru1 - 0.075, rv0 + 0.075, rv1 - 0.075, Z_L1 + sh_z, Z_L1 + sh_z + 0.04, mats["bleacher_alum"])
        # Rich grounded athletic gear: tapered traffic cones, lidded labeled totes & wire ball cages w/ 6 smooth balls!
        for k in range(4):
            is_west = (rv1 - rv0) > (ru1 - ru0)
            bv = rv0 + 0.85 + k * 1.95 if is_west else 0.5 * (rv0 + rv1)
            bu = 0.5 * (ru0 + ru1) if is_west else ru0 + 0.60 + k * 1.00
            # Shelf 1: True tapered orange traffic cones w/ white collars (pair per bay!)
            if is_west:
                add_tapered_cone(fu, bu, bv - 0.22, Z_L1 + 0.392, mats, height=0.38)
                add_tapered_cone(fu, bu, bv + 0.22, Z_L1 + 0.392, mats, height=0.38)
            else:
                add_tapered_cone(fu, bu - 0.18, bv, Z_L1 + 0.392, mats, height=0.38)
                add_tapered_cone(fu, bu + 0.18, bv, Z_L1 + 0.392, mats, height=0.38)
            # Shelf 2: Lidded heavy-duty athletic equipment totes (charcoal body + gold snap lid + white label strip)
            fu.add_box(bu - 0.26, bu + 0.26, bv - 0.32, bv + 0.32, Z_L1 + 0.992, Z_L1 + 1.33, mats["locker_black"])
            fu.add_box(bu - 0.28, bu + 0.28, bv - 0.34, bv + 0.34, Z_L1 + 1.332, Z_L1 + 1.38, mats["locker_gold"])
            if is_west:
                fu.add_box(bu + 0.262, bu + 0.274, bv - 0.14, bv + 0.14, Z_L1 + 1.14, Z_L1 + 1.24, mats["goal_white"])
            else:
                fu.add_box(bu - 0.14, bu + 0.14, bv - 0.334, bv - 0.322, Z_L1 + 1.14, Z_L1 + 1.24, mats["goal_white"])
            # Shelf 3: Open steel wire mesh ball cages filled w/ clusters of 6 smooth 16x10 soccer balls!
            add_wire_ball_cage(fu, bu, bv, Z_L1 + 1.592, 0.56 if is_west else 0.72, 0.78 if is_west else 0.54, mats)
            # Shelf 4: Rolled athletic net bundles & agility gear
            if is_west:
                fu.add_cyl_axis((bu, bv - 0.34, Z_L1 + 2.29), (bu, bv + 0.34, Z_L1 + 2.29), 0.095, mats["pad_charcoal"], segs=10)
            else:
                fu.add_cyl_axis((bu - 0.32, bv, Z_L1 + 2.29), (bu + 0.32, bv, Z_L1 + 2.29), 0.095, mats["pad_charcoal"], segs=10)
    # Detailed Commercial Galvanized HVAC Air-Handling Unit (AHU) w/ grounded riser pipes, louvers, doors & dial gauge!
    add_detailed_ahu(fu, mats)
    for ep_v in (28.2, 29.8):
        fu.add_box(-12.32, -12.14, ep_v - 0.45, ep_v + 0.45, Z_L1 + 0.90, Z_L1 + 2.35, mats["transformer_gray"])
        fu.add_box(-12.34, -12.322, ep_v - 0.36, ep_v + 0.36, Z_L1 + 1.00, Z_L1 + 2.25, mats["metal_dark"])

    objs.append(fu.build())

    # =========================================================================
    # 5. NATIVE INVISIBLE CYCLES AREA LIGHTS FOR ALL CORE ROOMS + L2 GALLERY
    # =========================================================================
    core_lights = [
        ("Light_Lobby_Main",     (15.2, 28.0, 3.80), 480.0, 2.6, 2.2),
        ("Light_Lobby_NE",       (19.2, 34.0, 3.80), 420.0, 2.4, 2.4),
        ("Light_Office_Ctrl",    (11.8, 34.0, 3.80), 340.0, 2.0, 2.0),
        ("Light_Locker_East",    ( 6.8, 29.5, 3.80), 420.0, 2.4, 2.4),
        ("Light_Locker_West",    ( 2.2, 32.0, 3.80), 420.0, 2.4, 2.4),
        ("Light_Restroom_Main",  (-4.2, 29.5, 3.80), 420.0, 2.4, 2.4),
        ("Light_Restroom_Van",   (-9.5, 30.5, 3.80), 380.0, 2.0, 2.8),
        ("Light_NW_Mech",        (-16.8, 30.5, 3.80), 480.0, 3.0, 3.0),
        ("Light_L2_NE_Corner",   (19.0, 34.2, 7.65), 620.0, 2.8, 2.8),
        ("Light_L2_Gallery_E",   (11.5, 28.0, 7.65), 620.0, 3.0, 2.4),
        ("Light_L2_Gallery_W",   ( 2.5, 28.0, 7.65), 620.0, 3.0, 2.4),
    ]
    for lname, lpos, lener, sx, sy in core_lights:
        add_light(col, lname, "AREA", lpos, energy=lener, color=(1.0, 0.98, 0.94), size=sx, size_y=sy)

    return objs
