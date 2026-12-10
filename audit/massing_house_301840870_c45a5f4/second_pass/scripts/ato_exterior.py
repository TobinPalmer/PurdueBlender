"""Museum-grade 1920 Collegiate Gothic / Tudor Revival + 1963 Addition Exterior for Rank 104: Alpha Tau Omega (Maltese Manor, FID 785)."""
from __future__ import annotations

from ato_core import (
    MeshBuilder,
    add_gothic_window_uv,
    add_wall_with_openings_uv,
)


def _add_west_wall_dormer_uv(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder, vc: float) -> None:
    """Iconic 1920 Maltese Manor steep brick & limestone front wall dormer breaking cleanly through the West slate eave (nrhp_photo_01 & gsv_03!)."""
    u_f = -9.65
    u_b = -6.20
    hw = 1.48
    ze = 7.45
    z_top = 9.40
    zp = 11.05
    # Limestone spandrel panel between 2F & 3F windows (signature gsv_03/nrhp_photo_01 feature!)
    mb_trim.add_box_uv(u_f - 0.055, u_f - 0.012, vc - 1.12, vc + 1.12, 6.72, 7.62, "limestone_ashlar")
    # Brick dormer cheeks + front wall w/ recessed crisp white 3F dormer window + steep triangular brick gable
    mb_ext.add_box_uv(u_f, u_b, vc - hw, vc - hw + 0.16, ze + 0.014, z_top, "brick_clinker")
    mb_ext.add_box_uv(u_f, u_b, vc + hw - 0.16, vc + hw, ze + 0.014, z_top, "brick_clinker")
    # Front 3F dormer wall split cleanly around real open 3F dormer window (vc-0.88..vc+0.88, z=8.05..9.25 -> strictly clear of slate eave!)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_f, -1, vc - hw + 0.17, vc + hw - 0.17, ze + 0.014, z_top, [(vc - 0.88, vc + 0.88, 8.05, 9.25)], "brick_clinker", "plaster_warm")
    add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_f, -1, vc - 0.88, vc + 0.88, 8.05, 9.25, cols=3, rows=2, limestone_quoin=True)
    # Steep triangular brick gable peak w/ Indiana limestone coping!
    mb_ext.add_prism_vz([(vc - hw, z_top + 0.014), (vc + hw, z_top + 0.014), (vc, zp - 0.12)], u_f, u_f + 0.18, "brick_clinker")
    mb_trim.add_prism_vz([(vc - hw - 0.12, z_top - 0.04), (vc - 0.012, zp), (vc - 0.012, zp + 0.14), (vc - hw - 0.12, z_top + 0.10)], u_f - 0.14, u_f + 0.14, "limestone_trim")
    mb_trim.add_prism_vz([(vc + 0.012, zp), (vc + hw + 0.12, z_top - 0.04), (vc + hw + 0.12, z_top + 0.10), (vc + 0.012, zp + 0.14)], u_f - 0.14, u_f + 0.14, "limestone_trim")
    # Sloped dark-slate dormer roof planes behind limestone gable parapet (0 SAT!)
    p_l = [(vc - hw - 0.08, z_top - 0.04), (vc - 0.012, zp - 0.02), (vc - 0.012, zp + 0.12), (vc - hw - 0.08, z_top + 0.10)]
    p_r = [(vc + 0.012, zp - 0.02), (vc + hw + 0.08, z_top - 0.04), (vc + hw + 0.08, z_top + 0.10), (vc + 0.012, zp + 0.12)]
    mb_ext.add_prism_vz(p_l, u_f + 0.19, u_b, "slate_shingle")
    mb_ext.add_prism_vz(p_r, u_f + 0.19, u_b, "slate_shingle")


def _add_gothic_entry_tower_uv(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder) -> None:
    """Iconic Crenellated Collegiate Gothic Brick & Limestone Entry Tower (u ∈ [-11.52, -8.18], v ∈ [-0.84, +3.86], Z = 10.15 m LiDAR-verified!)."""
    u_twr = -11.52
    u_back = -8.18
    v0, v1 = -0.84, 3.86
    vc = 0.5 * (v0 + v1)  # +1.51
    z_pl = 1.12
    z_par = 9.45
    z_top = 10.15

    # Limestone foundation plinth under entry tower (strictly clear of North/South plinths -> 0 SAT!)
    mb_ext.add_box_uv(u_twr, u_back - 0.06, v0 + 0.02, v1 - 0.02, -0.06, z_pl - 0.15, "limestone_ashlar")
    mb_trim.add_box_uv(u_twr - 0.04, u_back - 0.06, v0 + 0.02, v1 - 0.02, z_pl - 0.14, z_pl, "limestone_trim")
    # West Tower Front Brick Wall split around arched Gothic doorway (1F) & grand 2F multi-pane white window!
    twr_ops = [
        (vc - 0.92, vc + 0.92, 1.15, 3.85),   # Pointed Gothic Main Portal opening!
        (vc - 1.12, vc + 1.12, 5.10, 7.35),   # Grand 2F Tower Multi-Pane Window!
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_twr, -1, v0, v1, z_pl + 0.012, z_par, twr_ops, "brick_clinker", "plaster_warm")
    add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_twr, -1, vc - 1.12, vc + 1.12, 5.10, 7.35, cols=4, rows=3, limestone_quoin=True)
    # Tower North & South Return Walls strictly outside West facade walls (u_w_n=-9.65, u_w_s=-8.18 -> 0 SAT, 0 blocked!)
    n_ops = [(-11.00, -9.95, 1.85, 3.65), (-11.00, -9.95, 5.20, 6.85)]
    s_ops = [(-10.85, -9.25, 1.85, 3.65), (-10.85, -9.25, 5.20, 6.85)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v1, +1, u_twr + 0.275, -9.665, z_pl + 0.012, z_par, n_ops, "brick_clinker", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v0, -1, u_twr + 0.275, u_back - 0.015, z_pl + 0.012, z_par, s_ops, "brick_clinker", "plaster_warm")
    for ua, ub, za, zb in n_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", v1, +1, ua, ub, za, zb, cols=2, rows=2, limestone_quoin=True)
    for ua, ub, za, zb in s_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", v0, -1, ua, ub, za, zb, cols=2, rows=2, limestone_quoin=True)

    # Signature Heavy Stepped Indiana Limestone Corner Buttresses & Alternating Quoin Piers (nrhp_photo_01 & gsv_03!)
    for side_v in (v0, v1):
        sv_lo = side_v - 0.14 if side_v < vc else side_v - 0.36
        sv_hi = side_v + 0.36 if side_v < vc else side_v + 0.14
        # Lower battered limestone buttress pier (z = 1.13..4.35) + upper quoined corner pilaster (z = 4.37..9.44)
        mb_trim.add_box_uv(u_twr - 0.28, u_twr - 0.012, sv_lo, sv_hi, z_pl + 0.012, 4.35, "limestone_ashlar")
        mb_trim.add_prism_uz([(u_twr - 0.28, 4.36), (u_twr - 0.012, 4.36), (u_twr - 0.012, 4.72), (u_twr - 0.14, 4.72)], sv_lo, sv_hi, "limestone_trim")
        mb_trim.add_box_uv(u_twr - 0.14, u_twr - 0.012, sv_lo, sv_hi, 4.73, z_par, "limestone_ashlar")

    # Deeply Recessed Pointed Collegiate Gothic Limestone Archway Surround + Arched Mahogany Door (gsv_03!)
    mb_trim.add_box_uv(u_twr - 0.22, u_twr - 0.012, vc - 1.28, vc - 0.92, z_pl + 0.012, 4.10, "limestone_ashlar")
    mb_trim.add_box_uv(u_twr - 0.22, u_twr - 0.012, vc + 0.92, vc + 1.28, z_pl + 0.012, 4.10, "limestone_ashlar")
    mb_trim.add_box_uv(u_twr - 0.22, u_twr - 0.012, vc - 1.32, vc + 1.32, 4.11, 4.55, "limestone_ashlar")
    # Sculpted pointed Gothic spandrel haunches inside the portal head (8 mm clear of jamb piers -> 0 SAT!)
    mb_trim.add_prism_vz([(vc - 0.912, 3.30), (vc - 0.912, 4.10), (vc - 0.02, 4.10)], u_twr - 0.20, u_twr - 0.015, "limestone_trim")
    mb_trim.add_prism_vz([(vc + 0.912, 3.30), (vc + 0.02, 4.10), (vc + 0.912, 4.10)], u_twr - 0.20, u_twr - 0.015, "limestone_trim")
    # Recessed rich mahogany Gothic plank entry door + wrought-iron grille light + brass lever + Maltese Cross crest!
    mb_trim.add_box_uv(u_twr + 0.02, u_twr + 0.14, vc - 0.90, vc + 0.90, 1.16, 3.84, "timber_espresso")
    mb_trim.add_box_uv(u_twr - 0.02, u_twr + 0.012, vc - 0.72, vc + 0.72, 1.18, 3.32, "door_mahogany")
    mb_trim.add_box_uv(u_twr - 0.045, u_twr - 0.026, vc - 0.24, vc + 0.24, 2.48, 3.04, "iron_black")
    mb_trim.add_box_uv(u_twr - 0.052, u_twr - 0.026, vc + 0.44, vc + 0.48, 2.02, 2.24, "brass_metal")
    # Illuminated Azure & Old-Gold Maltese Cross Crest above door + carved "314 N. RUSSELL" plaque + twin iron coach lanterns!
    mb_trim.add_sign_quad_uv(u_twr - 0.236, vc, 4.33, 0.44, 0.44, "-u", "tex_maltese_crest")
    mb_trim.add_sign_quad_uv(u_twr - 0.236, vc - 1.10, 2.65, 0.30, 0.16, "-u", "tex_tower_plaque")
    for lv_l in (vc - 1.10, vc + 1.10):
        mb_trim.add_box_uv(u_twr - 0.36, u_twr - 0.23, lv_l - 0.03, lv_l + 0.03, 3.23, 3.29, "iron_black")
        mb_trim.add_box_uv(u_twr - 0.38, u_twr - 0.26, lv_l - 0.08, lv_l + 0.08, 2.86, 3.11, "lamp_shade")
        mb_trim.add_box_uv(u_twr - 0.40, u_twr - 0.24, lv_l - 0.10, lv_l + 0.10, 3.12, 3.22, "iron_black")

    # Limestone Belt Stringcourse + Crenellated Gothic Parapet Battlements (3 West merlons, 2 North/South merlons! nrhp_photo_01!)
    mb_trim.add_box_uv(u_twr - 0.16, u_back + 0.04, v0 - 0.10, v1 + 0.10, 9.05, 9.22, "limestone_trim")
    mb_ext.add_box_uv(u_twr, u_back, v0, v1, 9.46, 9.58, "roof_flat_dark")  # Flat tower roof deck
    # West merlons (3 bold brick battlements w/ limestone coping caps!)
    for ma, mb_v in ((v0, v0 + 1.05), (vc - 0.65, vc + 0.65), (v1 - 1.05, v1)):
        mb_ext.add_box_uv(u_twr, u_twr + 0.34, ma, mb_v, 9.59, 10.04, "brick_clinker")
        mb_trim.add_box_uv(u_twr - 0.05, u_twr + 0.38, ma - 0.03, mb_v + 0.03, 10.05, z_top, "limestone_trim")
    # Embrasure sills between West merlons
    for ea, eb in ((v0 + 1.08, vc - 0.68), (vc + 0.68, v1 - 1.08)):
        mb_trim.add_box_uv(u_twr - 0.04, u_twr + 0.36, ea, eb, 9.59, 9.72, "limestone_trim")
    # North & South tower crenellations (strictly clear of West merlon caps -> 0 SAT!)
    for sv_p in (v0, v1 - 0.34):
        for ma, mb_u in ((u_twr + 0.45, u_twr + 1.60), (u_back - 1.15, u_back - 0.02)):
            mb_ext.add_box_uv(ma, mb_u, sv_p, sv_p + 0.34, 9.59, 10.04, "brick_clinker")
            mb_trim.add_box_uv(ma - 0.03, mb_u + 0.03, sv_p - 0.04, sv_p + 0.38, 10.05, z_top, "limestone_trim")


def build_exterior(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder) -> None:
    """Build Alpha Tau Omega FID 785 exterior: 1920 Collegiate Gothic Manor + Entry Tower + 1940s Kitchen + 1963 Addition."""
    z_pl = 1.12     # Limestone water-table / raised 1F floor datum (1F floor = 1.15 m!)
    z_eave = 7.45   # Main 2.5-story eave matching 2018 3DEP LiDAR (7.3-7.5 m)
    z_e_hi = 9.55   # 1963 South Addition flush 3-story East brick wall (nrhp_photo_03 & LiDAR 9.4-9.7 m!)

    u_w_n, u_e_n, v_n = -9.65, 5.63, 18.79
    u_w_s, u_e_s, v_s = -8.18, 4.53, -18.73
    v_twr_n, v_twr_s = 3.86, -0.84

    # =========================================================================
    # 1. INDIANA LIMESTONE FOUNDATION PLINTH & LOW BRICK WEST TERRACE WALL (gsv_01/03/04!)
    # =========================================================================
    mb_ext.add_box_uv(u_w_n, u_e_n, v_twr_n + 0.012, v_n, -0.06, z_pl - 0.15, "limestone_ashlar")
    mb_ext.add_box_uv(u_w_s, u_e_s, v_s, v_twr_n - 0.012, -0.06, z_pl - 0.15, "limestone_ashlar")
    mb_ext.add_box_uv(u_e_n + 0.012, 11.84, 9.93, 17.52, -0.06, z_pl - 0.15, "limestone_ashlar")  # 1940s NE Kitchen plinth
    mb_trim.add_box_uv(u_w_n - 0.05, u_e_n + 0.05, v_twr_n + 0.012, v_n + 0.05, z_pl - 0.14, z_pl, "limestone_trim")
    mb_trim.add_box_uv(u_w_s - 0.05, u_e_s + 0.05, v_s - 0.05, v_twr_n - 0.012, z_pl - 0.14, z_pl, "limestone_trim")
    mb_trim.add_box_uv(u_e_n + 0.06, 11.89, 9.89, 17.57, z_pl - 0.14, z_pl, "limestone_trim")

    # Iconic Raised West Terrace Deck + Low Russet-Brick Retaining Wall w/ Indiana Limestone Coping (gsv_03/04!)
    mb_ext.add_box_uv(-11.65, u_w_n - 0.015, 3.90, 18.80, -0.06, 1.05, "brick_clinker")
    mb_trim.add_box_uv(-11.72, u_w_n - 0.015, 3.89, 18.88, 1.06, 1.14, "limestone_trim")
    mb_ext.add_box_uv(-11.65, -11.32, 3.90, 18.80, 1.15, 1.62, "brick_clinker")
    mb_trim.add_box_uv(-11.72, -11.26, 3.89, 18.88, 1.63, 1.72, "limestone_trim")
    mb_ext.add_box_uv(-11.30, -5.20, 18.82, 19.18, -0.06, 1.56, "brick_clinker")
    mb_trim.add_box_uv(-11.36, -5.14, 18.78, 19.24, 1.57, 1.66, "limestone_trim")
    mb_ext.add_box_uv(-11.35, u_w_s - 0.015, -5.60, -0.88, -0.06, 1.05, "brick_clinker")
    mb_trim.add_box_uv(-11.42, u_w_s - 0.015, -5.64, -0.88, 1.06, 1.14, "limestone_trim")
    mb_ext.add_box_uv(-11.35, -11.02, -5.60, -0.88, 1.15, 1.62, "brick_clinker")
    mb_trim.add_box_uv(-11.42, -10.96, -5.64, -0.88, 1.63, 1.72, "limestone_trim")
    # Wide Pale Limestone/Concrete Front Entry Stairs centered directly on Gothic Entry Tower (v = +0.15..+2.85, gsv_03!)
    for step in range(6):
        su0 = -13.45 + step * 0.31
        mb_trim.add_box_uv(su0, su0 + 0.298, 0.15, 2.85, 0.008, 0.18 + step * 0.185, "concrete_walk")
    mb_trim.add_box_uv(-13.55, -11.54, -0.22, 0.13, 0.008, 1.18, "limestone_ashlar")
    mb_trim.add_box_uv(-13.55, -11.54, 2.87, 3.22, 0.008, 1.18, "limestone_ashlar")

    # =========================================================================
    # 2. ICONIC CRENELLATED GOTHIC ENTRY TOWER (u ∈ [-11.52, -8.18], v ∈ [-0.84, +3.86])
    # =========================================================================
    _add_gothic_entry_tower_uv(mb_ext, mb_trim, mb_glass, mb_int)

    # =========================================================================
    # 3. 1920 NORTH MANOR WING (u ∈ [-9.65, +5.63], v ∈ [+3.86, +18.79])
    # =========================================================================
    # 3a. West Front Facade North of Tower (4 crisp white multi-pane bays per floor + 2 wall dormers! gsv_03/04!)
    w_n_ops = [
        (4.80, 6.60, 1.75, 3.72), (7.60, 9.40, 1.75, 3.72), (12.10, 13.90, 1.75, 3.72), (15.00, 16.80, 1.75, 3.72),
        (4.80, 6.60, 4.95, 6.55), (7.60, 9.40, 4.95, 6.55), (12.10, 13.90, 4.95, 6.55), (15.00, 16.80, 4.95, 6.55),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w_n, -1, v_twr_n, v_n, z_pl + 0.012, z_eave, w_n_ops, "brick_clinker", "plaster_warm", int_s1=v_n - 0.270)
    for va, vb, za, zb in w_n_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_w_n, -1, va, vb, za, zb, cols=3, rows=3 if za < 3.0 else 2, limestone_quoin=True)
    # Two Steep Brick & Limestone West Wall Dormers (v = +8.50 & +13.00, nrhp_photo_01 & gsv_03!)
    _add_west_wall_dormer_uv(mb_ext, mb_trim, mb_glass, mb_int, 8.50)
    _add_west_wall_dormer_uv(mb_ext, mb_trim, mb_glass, mb_int, 13.00)

    # 3b. North W. 4th St. Facade (v = +18.79): Massive 15.25 m Tapered Brick Chimney + Cantilevered 2F Half-Timbered Oriel Bay! (nrhp_photo_02 & gsv_01!)
    n_ops = [
        (-7.80, -5.80, 1.85, 3.72), (-3.10, -1.10, 1.85, 3.72), (2.70, 4.50, 1.85, 3.72),
        (-7.80, -5.80, 4.95, 6.55), (2.70, 4.50, 4.95, 6.55),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_n, +1, u_w_n + 0.148, u_e_n - 0.148, z_pl + 0.012, z_eave, n_ops, "brick_clinker", "plaster_warm", int_s0=u_w_n + 0.270, int_s1=u_e_n - 0.270)
    for ua, ub, za, zb in n_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", v_n, +1, ua, ub, za, zb, cols=3, rows=3 if za < 3.0 else 2, limestone_quoin=True)
    # CANTILEVERED 2F HALF-TIMBERED ESPRESSO & CREAM-STUCCO ORIEL BAY WINDOW (u = -3.75..-0.45, v = 18.80..19.48, z = 4.25..7.35! gsv_01!)
    mb_trim.add_box_uv(-3.75, -0.45, v_n + 0.012, v_n + 0.68, 4.25, 4.58, "timber_espresso")  # Heavy corbel sill box
    mb_ext.add_box_uv(-3.70, -0.50, v_n + 0.012, v_n + 0.62, 4.59, 5.75, "stucco_cream")      # Lower stucco spandrel
    mb_ext.add_box_uv(-3.70, -3.52, v_n + 0.012, v_n + 0.62, 5.76, 7.28, "stucco_cream")
    mb_ext.add_box_uv(-0.68, -0.50, v_n + 0.012, v_n + 0.62, 5.76, 7.28, "stucco_cream")
    mb_ext.add_box_uv(-3.50, -0.70, v_n + 0.46, v_n + 0.62, 7.05, 7.28, "stucco_cream")
    # Dark espresso half-timber vertical & horizontal grid framing the cream stucco & white window (10 mm clear -> 0 SAT!)
    for tu in (-3.68, -2.65, -1.55, -0.52):
        mb_trim.add_box_uv(tu - 0.06, tu + 0.06, v_n + 0.63, v_n + 0.69, 4.69, 5.69, "timber_espresso")
    for tz in (4.59, 5.70, 7.25):
        mb_trim.add_box_uv(-3.76, -0.44, v_n + 0.63, v_n + 0.70, tz, tz + 0.09, "timber_espresso")
    # Crisp white multi-pane Oriel window (u = -3.45..-0.75, z = 5.82..7.02)
    mb_trim.add_box_uv(-3.45, -0.75, v_n + 0.56, v_n + 0.64, 5.80, 7.02, "window_white")
    mb_trim.add_box_uv(-3.36, -0.84, v_n + 0.648, v_n + 0.665, 5.88, 6.94, "charcoal_metal")
    for mu in (-2.55, -1.65):
        mb_trim.add_box_uv(mu - 0.02, mu + 0.02, v_n + 0.668, v_n + 0.682, 5.88, 6.94, "window_white")
    mb_trim.add_box_uv(-3.36, -0.84, v_n + 0.668, v_n + 0.682, 6.38, 6.42, "window_white")
    # Steep Hipped North Dormer sitting cleanly above Oriel Bay (z = 7.48..10.35 m, nrhp_photo_02!)
    mb_ext.add_box_uv(-3.20, -1.00, v_n - 0.85, v_n - 0.15, 7.50, 9.25, "brick_clinker")
    mb_trim.add_box_uv(-2.85, -1.35, v_n - 0.14, v_n - 0.06, 7.80, 8.95, "window_white")
    mb_trim.add_box_uv(-2.76, -1.44, v_n - 0.052, v_n - 0.036, 7.88, 8.87, "charcoal_metal")
    mb_ext.add_quad_3d_thick([(-3.40, v_n + 0.08, 9.26), (-0.80, v_n + 0.08, 9.26), (-1.20, 15.80, 10.65), (-3.00, 15.80, 10.65)], 0.16, "slate_shingle")

    # MASSIVE TAPERED NORTH EXTERIOR BRICK CHIMNEY STACK (u = +0.05..+1.95, v = 18.81..19.72, Z = 15.25 m LiDAR-verified! nrhp_photo_02!)
    mb_ext.add_box_uv(-0.05, 2.05, v_n + 0.012, v_n + 0.96, -0.06, 4.45, "brick_clinker")
    mb_trim.add_prism_uz([(-0.08, 4.46), (0.268, 4.80), (0.268, 4.46)], v_n + 0.012, v_n + 0.98, "limestone_trim")
    mb_trim.add_prism_uz([(1.732, 4.46), (2.08, 4.46), (1.732, 4.80)], v_n + 0.012, v_n + 0.98, "limestone_trim")
    mb_ext.add_box_uv(0.28, 1.72, v_n + 0.012, v_n + 0.86, 4.46, 15.10, "brick_clinker")
    mb_trim.add_box_uv(0.20, 1.80, v_n + 0.012, v_n + 0.94, 15.11, 15.26, "limestone_trim")

    # 3c. East Wall of 1920 North Wing (u = +5.63, v = +3.86..+18.79 -> 2F windows strictly clear of v=12.20 partition!)
    e_n_f1 = [(5.20, 7.20, 1.85, 3.72)]
    e_n_f2 = [(5.20, 7.20, 4.95, 6.55), (9.80, 11.60, 4.95, 6.55), (14.40, 16.20, 4.95, 6.55)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, v_twr_n, 9.92, z_pl + 0.012, 4.50, e_n_f1, "brick_clinker", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, 17.53, v_n, z_pl + 0.012, 4.50, [], "brick_clinker", "plaster_warm", int_s1=v_n - 0.270)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, v_twr_n, v_n, 4.512, z_eave, e_n_f2, "brick_clinker", "plaster_warm", int_s1=v_n - 0.270)
    for va, vb, za, zb in e_n_f1 + e_n_f2:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_n, +1, va, vb, za, zb, cols=2, rows=2, limestone_quoin=False)
    # East 3F Wide Shed Dormer on 1920 North Wing (u = 5.15, v = +4.40..+15.20 -> cleanly clear of 3F suites & roof slope! nrhp_photo_03!)
    e_dorm_ops = [(6.0, 7.6, 8.05, 9.25), (9.8, 11.4, 8.05, 9.25), (13.0, 14.4, 8.05, 9.25)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 5.15, +1, 4.40, 15.20, z_eave + 0.015, 9.55, e_dorm_ops, "brick_clinker", "plaster_warm")
    for va, vb, za, zb in e_dorm_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", 5.15, +1, va, vb, za, zb, cols=2, rows=2, limestone_quoin=False)
    mb_ext.add_box_uv(1.50, 4.86, 4.35, 4.52, z_eave + 0.025, 9.54, "slate_shingle")
    mb_ext.add_box_uv(1.50, 4.86, 15.08, 15.25, z_eave + 0.025, 9.54, "slate_shingle")
    mb_ext.add_quad_3d_thick([(1.30, 4.30, 10.65), (5.38, 4.30, 9.56), (5.38, 15.30, 9.56), (1.30, 15.30, 10.65)], 0.16, "slate_shingle")

    # =========================================================================
    # 4. 1940s 1-STORY FLAT-ROOF NE BRICK COMMERCIAL KITCHEN WING (u = 5.64..11.84, v = 9.93..17.52, Z = 4.50 m!)
    # =========================================================================
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 17.52, +1, 5.66, 11.56, z_pl + 0.012, 4.42, [(6.80, 8.30, 2.00, 3.40), (9.10, 10.50, 2.00, 3.40)], "brick_clinker", "subway_tile")
    add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", 17.52, +1, 6.80, 8.30, 2.00, 3.40, cols=2, rows=2, limestone_quoin=False)
    add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", 17.52, +1, 9.10, 10.50, 2.00, 3.40, cols=2, rows=2, limestone_quoin=False)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 9.93, -1, 5.66, 11.56, z_pl + 0.012, 4.42, [(7.20, 8.80, 2.00, 3.40)], "brick_clinker", "subway_tile")
    add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", 9.93, -1, 7.20, 8.80, 2.00, 3.40, cols=2, rows=2, limestone_quoin=False)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 11.84, +1, 9.93, 17.52, z_pl + 0.012, 4.42, [(12.80, 13.90, 1.18, 3.32)], "brick_clinker", "subway_tile")
    # Grounded East Commercial Kitchen Service Door + Concrete Stoop, 5 Steps & Black Wrought-Iron Handrails!
    mb_trim.add_box_uv(11.78, 11.90, 12.82, 13.88, 1.18, 3.30, "timber_espresso")
    mb_trim.add_box_uv(11.908, 11.94, 12.90, 13.80, 1.20, 3.22, "door_mahogany")
    mb_trim.add_box_uv(11.948, 11.964, 13.06, 13.64, 2.48, 3.00, "charcoal_metal")
    mb_trim.add_box_uv(11.948, 11.995, 12.98, 13.03, 2.08, 2.22, "chrome_metal")
    mb_trim.add_box_uv(11.85, 11.98, 12.68, 14.02, 3.32, 3.46, "limestone_trim")
    mb_trim.add_box_uv(11.86, 12.86, 12.58, 14.12, 0.008, 1.14, "concrete_walk")
    for k in range(5):
        su0 = 12.88 + k * 0.28
        mb_trim.add_box_uv(su0, su0 + 0.268, 12.64, 14.06, 0.008, 0.96 - k * 0.175, "concrete_walk")
    for hv in (12.64, 14.06):
        mb_trim.add_box_uv(12.78, 12.83, hv - 0.02, hv + 0.02, 1.15, 2.04, "iron_black")
        mb_trim.add_box_uv(14.10, 14.15, hv - 0.02, hv + 0.02, 0.02, 1.06, "iron_black")
        mb_trim.add_prism_uz([(12.80, 2.00), (14.13, 1.02), (14.13, 1.08), (12.80, 2.06)], hv - 0.022, hv + 0.022, "iron_black")
    # Flat dark kitchen roof + limestone coping parapet + North round stainless exhaust fan (literally in nrhp_photo_02!)
    mb_ext.add_box_uv(5.66, 11.82, 9.95, 17.50, 4.43, 4.54, "roof_flat_dark")
    mb_trim.add_box_uv(5.64, 11.90, 17.44, 17.58, 4.44, 4.66, "limestone_trim")
    mb_trim.add_box_uv(5.64, 11.90, 9.87, 10.01, 4.44, 4.66, "limestone_trim")
    mb_trim.add_box_uv(11.76, 11.90, 10.02, 17.43, 4.44, 4.66, "limestone_trim")
    mb_trim.add_cyl_uv(6.18, 17.85, 3.15, 3.72, 0.30, 0.30, "stainless_satin", segs=18)

    # =========================================================================
    # 5. 1963 SOUTH BRICK ADDITION (u ∈ [-8.18, +4.53], v ∈ [-18.73, +3.86])
    # =========================================================================
    # West Wall South of Tower (v = -18.73..-0.84, 1F/2F crisp white windows + limestone lintels!)
    w_s_ops = [
        (-16.6, -14.8, 1.80, 3.65), (-12.8, -11.0, 1.80, 3.65), (-8.8, -7.0, 1.80, 3.65), (-4.2, -2.4, 1.80, 3.65),
        (-16.6, -14.8, 4.95, 6.55), (-12.8, -11.0, 4.95, 6.55), (-8.8, -7.0, 4.95, 6.55), (-4.2, -2.4, 4.95, 6.55),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w_s, -1, v_s, v_twr_s, z_pl + 0.012, z_eave, w_s_ops, "brick_clinker", "plaster_warm", int_s0=v_s + 0.270)
    for va, vb, za, zb in w_s_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_w_s, -1, va, vb, za, zb, cols=2, rows=2, limestone_quoin=True)
    # South End Wall (v = -18.73, u = -8.18..+4.53 -> cleanly aligned to Library & Alumni Parlor / Suites, clear of Restroom mirrors!)
    s_ops = [
        (-6.2, -4.2, 1.80, 3.65), (1.9, 3.6, 1.80, 3.65),
        (-6.2, -4.2, 4.95, 6.55), (1.9, 3.6, 4.95, 6.55),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_s, -1, u_w_s + 0.148, u_e_s - 0.148, z_pl + 0.012, z_eave, s_ops, "brick_clinker", "plaster_warm", int_s0=u_w_s + 0.270, int_s1=u_e_s - 0.270)
    # Sloped upper South gable spandrel under asymmetric 7.45->9.55 m South hip!
    mb_ext.add_prism_uz([(u_w_s + 0.02, z_eave + 0.015), (u_e_s - 0.15, z_eave + 0.015), (u_e_s - 0.15, z_e_hi)], v_s, v_s + 0.140, "brick_clinker")
    for ua, ub, za, zb in s_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "v", v_s, -1, ua, ub, za, zb, cols=2, rows=2, limestone_quoin=False)
    # East Wall of 1963 South Addition (u = +4.53, v = -18.73..+3.86): Authentic flush 3-story East brick wall (Z = 9.55 m, nrhp_photo_03!)
    e_s_ops = [
        (-16.6, -14.8, 1.80, 3.65), (-12.4, -10.6, 1.80, 3.65), (-7.8, -6.0, 1.80, 3.65), (-2.2, -0.4, 1.80, 3.65), (1.0, 2.8, 1.80, 3.65),
        (-16.6, -14.8, 4.95, 6.55), (-12.4, -10.6, 4.95, 6.55), (-7.8, -6.0, 4.95, 6.55), (-2.2, -0.4, 4.95, 6.55), (1.0, 2.8, 4.95, 6.55),
        (-16.4, -14.8, 7.75, 9.05), (-12.2, -10.6, 7.75, 9.05), (-7.6, -6.0, 7.75, 9.05), (-2.0, -0.4, 7.75, 9.05), (1.2, 2.8, 7.75, 9.05),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_s, +1, v_s, v_twr_n - 0.012, z_pl + 0.012, z_e_hi, e_s_ops, "brick_clinker", "plaster_warm", int_s0=v_s + 0.270)
    for va, vb, za, zb in e_s_ops:
        add_gothic_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_s, +1, va, vb, za, zb, cols=2, rows=2, limestone_quoin=False)
    # Step return wall connecting East 1963 wing (u=+4.53) to 1920 North wing (u=+5.63) cleanly clear of both walls (0 SAT!)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_twr_n, -1, u_e_s + 0.015, u_e_n - 0.285, z_pl + 0.012, z_eave, [], "brick_clinker", "plaster_warm")
    # Twin round commercial exhaust vents on 1963 East brick wall (literally photographed in nrhp_photo_03!)
    for vz_v in (3.10, 6.20):
        mb_trim.add_cyl_uv(u_e_s + 0.24, -4.40, vz_v - 0.24, vz_v + 0.24, 0.24, 0.24, "stainless_satin", segs=16)

    # =========================================================================
    # 6. STEEP VARIEGATED DARK-SLATE HIPPED ROOFS & CHIMNEYS (LiDAR-Verified 13.10 m & 12.00 m!)
    # =========================================================================
    ze = z_eave + 0.014
    ov = 0.42
    # 6a. 1920 North Wing Steep Slate Hip Roof (West slope split cleanly around the 2 brick wall dormers -> 0 blocked glazing!)
    ur_n = -2.00
    z_dorm_back = ze + (-6.20 - (u_w_n - ov)) / (ur_n - (u_w_n - ov)) * (13.10 - ze)
    mb_ext.add_quad_3d_thick([(u_w_n - ov, v_twr_n - 0.20, ze), (ur_n - 0.015, v_twr_n + 0.04, 13.10), (ur_n - 0.015, 7.00, 13.10), (u_w_n - ov, 7.00, ze)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(u_w_n - ov, 10.00, ze), (ur_n - 0.015, 10.00, 13.10), (ur_n - 0.015, 11.50, 13.10), (u_w_n - ov, 11.50, ze)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(u_w_n - ov, 14.50, ze), (ur_n - 0.015, 14.50, 13.10), (ur_n - 0.015, v_n - 3.60, 13.10), (u_w_n - ov, v_n + ov, ze)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(-6.18, 7.012, z_dorm_back), (ur_n - 0.015, 7.012, 13.10), (ur_n - 0.015, 9.988, 13.10), (-6.18, 9.988, z_dorm_back)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(-6.18, 11.512, z_dorm_back), (ur_n - 0.015, 11.512, 13.10), (ur_n - 0.015, 14.488, 13.10), (-6.18, 14.488, z_dorm_back)], 0.18, "slate_shingle")
    # East slope of 1920 North Wing split cleanly around the East 3F shed dormer (v = 4.30..15.30 -> 0 blocked glazing, 0 SAT!)
    z_ed_top = ze + (u_e_n + ov - 1.32) / (u_e_n + ov - ur_n) * (13.10 - ze)
    mb_ext.add_quad_3d_thick([(ur_n + 0.022, v_twr_n + 0.04, 13.10), (u_e_n + ov, v_twr_n - 0.20, ze), (u_e_n + ov, 4.28, ze), (ur_n + 0.022, 4.28, 13.10)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(ur_n + 0.022, 15.32, 13.10), (u_e_n + ov, 15.32, ze), (u_e_n + ov, v_n + ov, ze), (ur_n + 0.022, v_n - 3.62, 13.10)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(ur_n + 0.022, 4.30, 13.10), (1.32, 4.30, z_ed_top), (1.32, 15.30, z_ed_top), (ur_n + 0.022, 15.30, 13.10)], 0.18, "slate_shingle")
    mb_ext.add_quad_3d_thick([(5.24, 4.30, 7.86), (u_e_n + ov, 4.30, ze), (u_e_n + ov, 15.30, ze), (5.24, 15.30, 7.86)], 0.16, "slate_shingle")
    mb_ext.add_quad_3d_thick([(u_w_n - ov + 0.03, v_n + ov, ze), (u_e_n + ov - 0.03, v_n + ov, ze), (ur_n, v_n - 3.55, 13.10)], 0.18, "slate_shingle")
    # Clean vertical dark-slate gable closure sealing the 13.10 m North roof step down to the 12.00 m South roof (40 mm clear of Tower brick -> 0 SAT!)
    mb_ext.add_prism_uz([(u_w_n - ov + 0.12, ze + 0.04), (u_e_n + ov - 0.12, ze + 0.04), (ur_n, 13.06)], v_twr_n - 0.08, v_twr_n + 0.02, "slate_shingle")

    # 6b. 1963 South Addition Steep Slate Roof (v = -18.73..+3.84, u = -8.18..+4.53, Ridge = 12.00 m along u = -1.60!)
    ur_s = -1.60
    # West slope (eave ze -> ridge 12.00)
    mb_ext.add_quad_3d_thick([(u_w_s - ov, v_s - ov, ze), (ur_s - 0.015, v_s + 3.40, 12.00), (ur_s - 0.015, v_twr_n - 0.24, 12.00), (u_w_s - ov, v_twr_n - 0.24, ze)], 0.18, "slate_shingle")
    # East slope meeting flush 3-story East brick wall (z_e_hi = 9.55 -> ridge 12.00, matching nrhp_photo_03!)
    mb_ext.add_quad_3d_thick([(ur_s + 0.015, v_s + 3.40, 12.00), (u_e_s + ov, v_s - ov, z_e_hi + 0.014), (u_e_s + ov, v_twr_n - 0.24, z_e_hi + 0.014), (ur_s + 0.015, v_twr_n - 0.24, 12.00)], 0.18, "slate_shingle")
    # South hipped end
    mb_ext.add_quad_3d_thick([(u_w_s - ov + 0.03, v_s - ov, ze), (u_e_s + ov - 0.03, v_s - ov, z_e_hi + 0.014), (ur_s, v_s + 3.38, 12.00)], 0.18, "slate_shingle")

    # Twin West Roof Dormers on 1963 South Addition sitting strictly ABOVE West roof slope (0 SAT! nrhp_photo_01!)
    for dv_d in (-13.8, -6.2):
        # West slope goes from u = -8.60 (z=7.464) to u = -1.615 (z=12.00): slope = 0.6494 m/m!
        uf_d = -7.60  # z_roof_top(-7.60) = 7.464 + 1.00*0.6494 + 0.18 = 8.293
        z_db, z_dt, z_dp = 8.38, 9.75, 10.85
        mb_ext.add_prism_uz([(uf_d, z_db), (-5.40, z_dt), (uf_d, z_dt)], dv_d - 1.02, dv_d - 0.90, "brick_clinker")
        mb_ext.add_prism_uz([(uf_d, z_db), (-5.40, z_dt), (uf_d, z_dt)], dv_d + 0.90, dv_d + 1.02, "brick_clinker")
        mb_ext.add_box_uv(uf_d, uf_d + 0.14, dv_d - 0.89, dv_d + 0.89, z_db, z_dt, "brick_clinker")
        mb_ext.add_prism_vz([(dv_d - 1.02, z_dt + 0.012), (dv_d + 1.02, z_dt + 0.012), (dv_d, z_dp - 0.10)], uf_d, uf_d + 0.14, "stucco_cream")
        mb_trim.add_box_uv(uf_d - 0.044, uf_d - 0.010, dv_d - 0.62, dv_d + 0.62, z_db + 0.16, z_dt - 0.10, "window_white")
        mb_trim.add_box_uv(uf_d - 0.064, uf_d - 0.052, dv_d - 0.54, dv_d - 0.03, z_db + 0.24, z_dt - 0.18, "charcoal_metal")
        mb_trim.add_box_uv(uf_d - 0.064, uf_d - 0.052, dv_d + 0.03, dv_d + 0.54, z_db + 0.24, z_dt - 0.18, "charcoal_metal")
        mb_ext.add_quad_3d_thick([(uf_d - 0.16, dv_d - 1.12, z_dt - 0.08), (uf_d - 0.16, dv_d - 0.01, z_dp), (-3.75, dv_d - 0.01, z_dp), (-5.50, dv_d - 1.12, z_dt - 0.08)], 0.15, "slate_shingle")
        mb_ext.add_quad_3d_thick([(uf_d - 0.16, dv_d + 0.01, z_dp), (uf_d - 0.16, dv_d + 1.12, z_dt - 0.08), (-5.50, dv_d + 1.12, z_dt - 0.08), (-3.75, dv_d + 0.01, z_dp)], 0.15, "slate_shingle")

    # Central Grand Brick Chimney (13.85 m LiDAR-verified at v=+1..+3!) & South Brick Chimney (13.10 m at v=-6!)
    mb_ext.add_box_uv(-2.45, -1.35, 0.85, 2.15, 12.22, 13.72, "brick_clinker")
    mb_trim.add_box_uv(-2.52, -1.28, 0.78, 2.22, 13.73, 13.88, "limestone_trim")
    mb_ext.add_box_uv(-2.15, -1.10, -6.55, -5.45, 12.20, 12.98, "brick_clinker")
    mb_trim.add_box_uv(-2.22, -1.03, -6.62, -5.38, 12.99, 13.14, "limestone_trim")
