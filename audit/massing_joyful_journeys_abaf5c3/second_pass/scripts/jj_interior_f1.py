"""Complete Walkable Floor 1 Interiors for Joyful Journey (600 Lindberg Rd): Foyer, Hearth/Piano, OMA Studio, Dining/Kitchen, Games & ADA Restroom."""
import math
from jj_core import (
    U_W, U_NW, U_CW, U_NE, U_CE, U_E,
    V_CS, V_ES, V_WS, V_WN, V_CN, V_NN,
    Z_EAVE1, Z_F2,
    add_framed_art,
)
from jj_exterior import TW
from jj_furniture import (
    _add_curved_chair, _add_plush_sofa, _add_easel,
    _add_floral_vase, _add_recessed_sink, _add_toilet, _add_baseboards_f1,
)


def _add_lined_wall_v(mb, v_a, v_b, ua, ub, z0, z1, wins, mat="JJ_Drywall"):
    cur = ua
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v_a, v_b, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v_a, v_b, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v_a, v_b, zb, z1, mat)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v_a, v_b, z0, z1, mat)


def _add_lined_wall_u(mb, u_a, u_b, va, vb, z0, z1, wins, mat="JJ_Drywall"):
    cur = va
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u_a, u_b, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u_a, u_b, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u_a, u_b, wa, wb, zb, z1, mat)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u_a, u_b, cur, vb, z0, z1, mat)


def build_floor1_interiors(mb, mb_ceil):
    """Build all 6 walkable Floor 1 spaces + interior drywall liners + baseboards + watertight F1 ceilings."""
    z0 = 0.08
    zc = 2.98
    tl = 0.065

    # 1. FLOOR SLABS ACROSS ALL 12-VERTEX POLYGON ZONES (100% watertight — zero lawn gaps!)
    mb.add_box(U_W + TW + tl, U_CW - 0.01, V_WS + TW + tl, V_WN - TW - tl, 0.0, z0, "JJ_OakPlank")
    mb.add_box(U_NW + TW + tl, U_NE - TW - tl, V_WN - TW - tl + 0.002, V_NN - TW - tl, 0.0, z0, "JJ_OakPlank")
    mb.add_box(U_CW + TW + tl, -3.235, 1.802, V_WN - TW - tl, 0.0, z0, "JJ_OakPlank")
    mb.add_box(U_CW + TW + tl, -1.20, V_CS + TW + tl, 1.80, 0.0, z0, "JJ_OakPlank")
    mb.add_box(-1.20, 4.10, -6.45, 1.80, 0.0, z0, "JJ_TileFloor")
    mb.add_box(4.10, U_CE - 0.01, V_CS + TW + tl, 1.80, 0.0, z0, "JJ_OakPlank")
    mb.add_box(-3.23, 2.90, 1.80, V_CN - TW - tl, 0.0, z0, "JJ_TileFloor")
    mb.add_box(2.90, U_CE - 0.01, 1.80, V_CN - TW - tl, 0.0, z0, "JJ_TileFloor")
    mb.add_box(U_CE - 0.01, U_E - TW - tl, V_ES + TW + tl, V_CN - TW - tl, 0.0, z0, "JJ_OakPlank")

    # 2. FULL INTERIOR WARM-CREAM DRYWALL PERIMETER LINERS (0 raw exterior fieldstone/lap-siding indoors!)
    _add_lined_wall_v(mb, V_CS + TW + 0.005, V_CS + TW + tl, U_CW + TW + tl, -1.20, z0, zc, [(-6.60, -5.35, 0.85, 2.35), (-3.85, -2.60, 0.85, 2.35)])
    _add_lined_wall_v(mb, -6.455, -6.39, -1.20 + TW + tl, 4.10 - TW - tl, z0, zc, [(-0.25, 1.25, 0.08, 2.28)])
    _add_lined_wall_v(mb, V_CS + TW + 0.005, V_CS + TW + tl, 4.10, U_CE - TW - tl, z0, zc, [(5.10, 8.40, 0.85, 2.35)])
    _add_lined_wall_v(mb, V_WS + TW + 0.005, V_WS + TW + tl, U_W + TW + tl, U_CW, z0, zc, [(-16.60, -14.20, 0.85, 2.35), (-11.80, -10.50, 0.85, 2.35)])
    _add_lined_wall_u(mb, U_W + TW + 0.005, U_W + TW + tl, V_WS + TW + tl, V_WN - TW - tl, z0, zc, [(-2.40, -0.40, 0.85, 2.35), (1.20, 3.20, 0.85, 2.35)])
    # Flush corner-sealed North-West wing return (zero white lip in int_04!)
    mb.add_box(U_W + TW + tl, U_NW + TW + tl, V_WN - TW - tl, V_WN - TW - 0.005, z0, zc, "JJ_Drywall")
    mb.add_box(U_NW + TW + 0.005, U_NW + TW + tl, V_WN - TW, V_NN - TW - tl, z0, zc, "JJ_Drywall")
    _add_lined_wall_v(mb, V_NN - TW - tl, V_NN - TW - 0.005, U_NW + TW + tl, U_NE - TW - tl, z0, zc, [(-11.80, -9.60, 0.90, 2.35), (-7.20, -5.00, 0.90, 2.35)])
    mb.add_box(U_NE - TW - tl, U_NE - TW - 0.005, V_CN - TW, V_NN - TW - tl, z0, zc, "JJ_Drywall")
    _add_lined_wall_v(mb, V_CN - TW - tl, V_CN - TW - 0.005, U_NE - TW, U_CE, z0, zc, [(-1.20, 0.40, 1.45, 2.35), (3.20, 5.40, 1.24, 2.35), (5.90, 7.20, 1.24, 2.35)])
    _add_lined_wall_v(mb, V_CN - TW - tl, V_CN - TW - 0.005, U_CE, U_E - TW - tl, z0, zc, [(12.20, 14.80, 0.95, 2.30)])
    _add_lined_wall_v(mb, V_ES + TW + 0.005, V_ES + TW + tl, U_CE, U_E - TW - tl, z0, zc, [(11.10, 12.40, 0.90, 2.35), (14.80, 16.10, 0.90, 2.35)])
    _add_lined_wall_u(mb, U_E - TW - tl, U_E - TW - 0.005, V_ES + TW + tl, V_CN - TW - tl, z0, zc, [(-3.40, -0.60, 0.85, 2.35), (1.40, 3.80, 0.85, 2.35)])
    # Step return inner liners strictly inside rooms + sealed corner return left of Hearth fireplace (INT-R1-1!)
    mb.add_box(U_CW + TW + 0.005, U_CW + TW + tl, V_CS + TW + tl, V_WS + TW + tl, z0, zc, "JJ_Drywall")
    mb.add_box(-7.838, U_CW + TW + 0.002, V_WS + TW + 0.002, V_WS + TW + tl, z0, zc, "JJ_Drywall")  # Seals dark vertical crevice in int_02!
    mb.add_box(U_CE - TW - tl, U_CE - TW - 0.005, V_CS + TW + tl, V_ES + TW + tl, z0, zc, "JJ_Drywall")
    mb.add_box(-1.20 - tl, -1.20 - 0.005, V_CS + TW + tl, -6.45, z0, zc, "JJ_Drywall")
    mb.add_box(4.10 + 0.005, 4.10 + tl, V_CS + TW + tl, -6.45, z0, zc, "JJ_Drywall")

    # 3. INTERIOR PARTITIONS + CONTINUOUS WHITE BASEBOARDS!
    mb.add_box(-3.23, -3.09, 1.80, V_CN - TW - tl, z0, zc, "JJ_Drywall")
    mb.add_box(2.80, 2.94, 1.80, V_CN - TW - tl, z0, zc, "JJ_Drywall")
    mb.add_box(-3.08, 1.35, 1.80, 1.94, z0, zc, "JJ_SageWall")
    mb.add_box(1.35, 2.45, 1.80, 1.94, 2.24, zc, "JJ_SageWall")
    mb.add_box(2.45, 2.79, 1.80, 1.94, z0, zc, "JJ_SageWall")
    mb.add_box(-7.98, -7.84, -4.50, -1.80, z0, zc, "JJ_SageWall")
    mb.add_box(-7.98, -7.84, -1.80, 1.60, 2.42, zc, "JJ_SageWall")
    mb.add_box(-7.98, -7.84, 1.60, 4.80, z0, zc, "JJ_SageWall")
    mb.add_box(9.38, 9.52, -6.10, -2.60, z0, zc, "JJ_Drywall")
    mb.add_box(9.38, 9.52, -2.60, 1.40, 2.45, zc, "JJ_Drywall")
    mb.add_box(9.38, 9.52, 1.40, V_CN - TW - tl, z0, zc, "JJ_Drywall")
    _add_baseboards_f1(mb, z0, tl)

    # 4. WATERTIGHT DROPPED F1 CEILINGS + FLUSH WARM LED LUMINAIRES
    mb_ceil.add_box(U_W + TW, U_CW - 0.001, V_WS + TW, V_WN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_NW + TW, U_NE - TW, V_WN - TW + 0.001, V_NN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW + TW + 0.002, U_CE - TW - 0.002, V_CS + TW + 0.03, V_ES, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW + TW + 0.002, U_CE - 0.001, V_ES + 0.001, V_WS, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CW, U_CE - 0.001, V_WS + 0.001, V_WN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_NE - TW + 0.001, U_CE - 0.001, V_WN - TW + 0.001, V_CN - TW, zc, zc + 0.08, "JJ_Drywall")
    mb_ceil.add_box(U_CE, U_E - TW, V_ES + TW, 3.18, zc, Z_F2, "JJ_Drywall")
    mb_ceil.add_box(U_CE, 10.60, 3.18, V_CN - TW, zc, Z_F2, "JJ_Drywall")
    mb_ceil.add_box(15.20, U_E - TW, 3.18, V_CN - TW, zc, Z_F2, "JJ_Drywall")
    for (lu, lv) in [
        (-14.5, -1.2), (-10.8, -1.2), (-10.8, 3.2), (-8.5, 7.2), (-4.8, -4.5), (-4.8, -0.5),
        (1.2, -3.5), (1.2, -0.2), (6.6, -4.5), (6.6, -0.5), (5.8, 3.6), (-0.45, 3.70),
        (13.6, -3.2), (13.6, 0.8),
    ]:
        mb_ceil.add_cyl(lu, lv, 0.24, zc - 0.03, zc, "JJ_Brass", segs=16)
        mb_ceil.add_cyl(lu, lv, 0.20, zc - 0.04, zc - 0.03, "JJ_LightEmit", segs=16)

    # =========================================================================
    # ROOM 1: WELCOME FOYER & ARTICULATED RECEPTION DESK (INT-R1-1!)
    # =========================================================================
    add_framed_art(mb, "-v", 1.79, 0.20, 1.78, 1.95, 0.92, "JJ_Tex_FoyerWelcome", "JJ_OakWood")
    mb.add_box(-0.66, 1.26, -1.75, -1.12, z0, z0 + 0.08, "JJ_DarkBronze")                    # Recessed toe-kick
    mb.add_box(-0.70, 1.30, -1.80, -1.08, z0 + 0.08, z0 + 0.96, "JJ_OakWood")
    for rk in range(3):
        ru = -0.62 + rk * 0.63
        mb.add_box(ru, ru + 0.56, -1.824, -1.802, z0 + 0.14, z0 + 0.90, "JJ_Walnut")         # Articulated recessed front panels!
        mb.add_box(ru + 0.05, ru + 0.51, -1.832, -1.825, z0 + 0.20, z0 + 0.84, "JJ_OakWood")
    mb.add_box(-0.75, 1.35, -1.85, -1.04, z0 + 0.96, z0 + 1.01, "JJ_Granite")
    # Offset Care-Portal monitor to LEFT so "WELCOME TO JOYFUL JOURNEY" is 100% unobstructed!
    mb.add_box(-0.46, -0.26, -1.42, -1.28, z0 + 1.012, z0 + 1.028, "JJ_DarkBronze")
    mb.add_box(-0.38, -0.34, -1.37, -1.33, z0 + 1.03, z0 + 1.13, "JJ_DarkBronze")
    mb.add_box(-0.62, -0.10, -1.37, -1.33, z0 + 1.132, z0 + 1.44, "JJ_DarkBronze")
    mb.add_quad((-0.60, -1.374, z0 + 1.15), (-0.12, -1.374, z0 + 1.15), (-0.12, -1.374, z0 + 1.42), (-0.60, -1.374, z0 + 1.42), "JJ_Tex_CareMonitor")
    # Guest Sign-In Ledger + Smooth Floral Bud Vase on Right Reception Counter
    mb.add_box(0.28, 0.64, -1.68, -1.40, z0 + 1.012, z0 + 1.032, "JJ_Leather")
    mb.add_box(0.31, 0.61, -1.65, -1.43, z0 + 1.033, z0 + 1.042, "JJ_Porcelain")
    _add_floral_vase(mb, 0.98, -1.52, z0 + 1.012, mat="JJ_PaintBlue", bud_mat="JJ_PaintYellow", scale=0.88)
    _add_curved_chair(mb, 0.35, -0.55, z0, facing="-v", mat="JJ_SofaSage")
    for bv in (-5.2, -3.8):
        mb.add_box(3.08, 3.56, bv - 0.03, bv + 0.03, z0, z0 + 0.42, "JJ_Walnut")
    mb.add_box(3.04, 3.60, -5.35, -3.65, z0 + 0.425, z0 + 0.48, "JJ_OakWood")

    # =========================================================================
    # ROOM 2: HEARTH LIVING ROOM w/ RECESSED FIREBOX, CHARRED LOGS, GRATE & PIANO (INT-R1-1!)
    # =========================================================================
    mb.add_box(-7.82, -7.02, -4.15, -2.15, z0, z0 + 0.16, "JJ_Fieldstone")                    # Raised stone hearth
    # Split fieldstone chimney breast around genuine recessed dark-soot firebox (V=-3.56..-2.74, Z=z0+0.165..z0+0.94!)
    mb.add_box(-7.82, -7.22, -4.05, -3.56, z0 + 0.162, z0 + 0.94, "JJ_Fieldstone")            # South stone pier
    mb.add_box(-7.82, -7.22, -2.74, -2.25, z0 + 0.162, z0 + 0.94, "JJ_Fieldstone")            # North stone pier
    mb.add_box(-7.82, -7.54, -3.555, -2.745, z0 + 0.162, z0 + 0.94, "JJ_Charcoal")            # Deep soot firebox back!
    mb.add_box(-7.82, -7.22, -4.05, -2.25, z0 + 0.942, zc - 0.01, "JJ_Fieldstone")            # Upper stone chimney breast
    # Wrought-iron fire grate + glowing ember bed + 3 crossed charred oak logs + open-bar iron spark screen!
    mb.add_box(-7.50, -7.24, -3.48, -2.82, z0 + 0.165, z0 + 0.21, "JJ_Charcoal")
    mb.add_box(-7.48, -7.26, -3.42, -2.88, z0 + 0.212, z0 + 0.26, "JJ_FireGlow")              # Warm glowing ember coals!
    mb.add_cyl(-7.40, -3.44, 0.055, -2.86, z0 + 0.31, "JJ_Bark", segs=12, axis="v")               # Lower back log
    mb.add_cyl(-7.31, -3.40, 0.052, -2.90, z0 + 0.31, "JJ_Bark", segs=12, axis="v")               # Lower front log
    mb.add_cyl(-7.36, -3.34, 0.048, -2.96, z0 + 0.39, "JJ_Bark", segs=12, axis="v")               # Upper ember log
    # Open-bar wrought-iron spark grate frame (U=-7.21..-7.19)
    mb.add_box(-7.21, -7.19, -3.56, -2.74, z0 + 0.90, z0 + 0.935, "JJ_DarkBronze")
    for sb in range(7):
        sv = -3.54 + sb * 0.13
        mb.add_box(-7.21, -7.19, sv - 0.008, sv + 0.008, z0 + 0.165, z0 + 0.898, "JJ_DarkBronze")
    mb.add_box(-7.215, -6.96, -4.15, -2.15, z0 + 1.28, z0 + 1.38, "JJ_Walnut")
    add_framed_art(mb, "+u", -7.21, -3.15, z0 + 2.02, 1.35, 0.90, "JJ_Tex_ArtLandscape", "JJ_Walnut")
    mb.add_box(-6.60, -2.10, -6.40, -1.60, z0 + 0.002, z0 + 0.014, "JJ_RugBorder")
    mb.add_box(-6.35, -2.35, -6.15, -1.85, z0 + 0.015, z0 + 0.022, "JJ_RugWarm")
    _add_plush_sofa(mb, -4.35, -5.85, z0 + 0.024, length=2.2, facing="+v", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold")
    _add_plush_sofa(mb, -4.35, -2.25, z0 + 0.024, length=2.2, facing="-v", mat="JJ_SofaCream", pillow_mat="JJ_PillowCoral")
    _add_plush_sofa(mb, -2.45, -4.05, z0 + 0.024, length=1.1, facing="-u", mat="JJ_SofaSage", pillow_mat="JJ_PillowGold")
    mb.add_box(-5.05, -3.65, -4.55, -3.55, z0 + 0.44, z0 + 0.49, "JJ_OakWood")
    for tu in (-4.95, -3.75):
        for tv in (-4.45, -3.65): mb.add_box(tu - 0.035, tu + 0.035, tv - 0.035, tv + 0.035, z0 + 0.024, z0 + 0.438, "JJ_Walnut")
    _add_floral_vase(mb, -4.35, -4.05, z0 + 0.492, mat="JJ_PaintBlue", bud_mat="JJ_PillowCoral", scale=1.05)
    # Upright Mahogany Sing-Along Piano w/ Sheet Music ("YOU ARE MY SUNSHINE")
    mb.add_box(-5.80, -4.20, 1.18, 1.72, z0, z0 + 1.32, "JJ_Walnut")
    mb.add_box(-5.80, -4.20, 0.90, 1.178, z0 + 0.72, z0 + 0.79, "JJ_Walnut")
    mb.add_box(-5.74, -4.26, 0.92, 1.16, z0 + 0.792, z0 + 0.815, "JJ_Porcelain")
    for bk in range(16):
        bu = -5.66 + bk * 0.088
        mb.add_box(bu, bu + 0.04, 1.02, 1.11, z0 + 0.817, z0 + 0.84, "JJ_DarkBronze")
    mb.add_quad((-5.32, 1.168, z0 + 0.92), (-4.68, 1.168, z0 + 0.92), (-4.68, 1.168, z0 + 1.22), (-5.32, 1.168, z0 + 1.22), "JJ_Tex_SheetMusic")
    mb.add_box(-5.45, -4.55, 0.36, 0.70, z0 + 0.45, z0 + 0.50, "JJ_Walnut")
    for bu in (-5.38, -4.62): mb.add_box(bu - 0.03, bu + 0.03, 0.40, 0.66, z0, z0 + 0.448, "JJ_Walnut")

    # =========================================================================
    # ROOM 3: OPENING MINDS THROUGH ART (OMA) CREATIVE STUDIO & GALLERY (INT-R1-3!)
    # =========================================================================
    add_framed_art(mb, "-v", V_NN - TW - tl, -8.40, 1.85, 1.98, 1.15, "JJ_Tex_OMAPoster", "JJ_OakWood")
    add_framed_art(mb, "-u", -7.99, 3.20, 1.72, 1.05, 1.28, "JJ_Tex_ArtSunflowers", "JJ_OakWood")
    for tv_c in (-1.2, 2.4):
        mb.add_box(-15.2, -11.4, tv_c - 0.65, tv_c + 0.65, z0 + 0.72, z0 + 0.77, "JJ_OakWood")
        for lu in (-15.05, -11.55):
            for lv in (tv_c - 0.55, tv_c + 0.55): mb.add_box(lu - 0.035, lu + 0.035, lv - 0.035, lv + 0.035, z0, z0 + 0.718, "JJ_DarkBronze")
        # Wooden art supply caddy + colorful watercolor palettes centered on each OMA table!
        mb.add_box(-13.52, -13.08, tv_c - 0.14, tv_c + 0.14, z0 + 0.772, z0 + 0.87, "JJ_Walnut")
        mb.add_cyl(-13.40, tv_c, 0.04, z0 + 0.872, z0 + 0.99, "JJ_PaintBlue", segs=8)
        mb.add_cyl(-13.20, tv_c, 0.04, z0 + 0.872, z0 + 0.98, "JJ_PillowCoral", segs=8)
        for pu in (-14.4, -12.2):
            mb.add_box(pu - 0.24, pu + 0.24, tv_c - 0.20, tv_c + 0.20, z0 + 0.772, z0 + 0.785, "JJ_Porcelain")
            mb.add_cyl(pu + 0.34, tv_c + 0.12, 0.045, z0 + 0.772, z0 + 0.89, "JJ_PaintBlue" if pu < -13 else "JJ_PaintYellow", segs=10)
            mb.add_cyl(pu + 0.34, tv_c - 0.14, 0.095, z0 + 0.772, z0 + 0.784, "JJ_Walnut", segs=14)  # Watercolor palette!
            _add_curved_chair(mb, pu, tv_c - 0.92, z0, facing="+v", mat="JJ_SofaSage")
            _add_curved_chair(mb, pu, tv_c + 0.92, z0, facing="-v", mat="JJ_SofaCream")
    # 3 Freestanding Wooden A-Frame Easels w/ 100% UNIQUE Participant Paintings (ArtGarden replaces duplicate ArtLandscape!)
    _add_easel(mb, -16.8, 0.6, z0, "JJ_Tex_ArtSunflowers", facing="+u")
    _add_easel(mb, -12.4, 7.6, z0, "JJ_Tex_ArtGarden", facing="-v")
    _add_easel(mb, -5.2, 7.6, z0, "JJ_Tex_ArtAbstract", facing="-v")
    # Slatted Oak Gallery Viewing Bench in North OMA Gallery (U=-9.6..-7.2, V=6.1..6.7, INT-R1-3!)
    for bu in (-9.40, -7.40):
        mb.add_box(bu - 0.04, bu + 0.04, 6.18, 6.62, z0, z0 + 0.43, "JJ_Walnut")
    mb.add_box(-9.60, -7.20, 6.12, 6.68, z0 + 0.435, z0 + 0.49, "JJ_OakWood")

    # =========================================================================
    # ROOM 4: COMMUNAL FAMILY DINING ROOM & SHAKER WARMING KITCHEN (INT-R1-1!)
    # =========================================================================
    for (du, dv) in [(5.4, -5.8), (7.9, -5.8), (5.4, -2.0), (7.9, -2.0)]:
        mb.add_cyl(du, dv, 0.74, z0 + 0.72, z0 + 0.77, "JJ_OakWood", segs=28)
        mb.add_cyl(du, dv, 0.08, z0, z0 + 0.718, "JJ_Walnut", segs=14)
        mb.add_cyl(du, dv, 0.32, z0, z0 + 0.04, "JJ_Walnut", segs=20)
        _add_floral_vase(mb, du, dv, z0 + 0.772, mat="JJ_PillowCoral", bud_mat="JJ_PaintYellow", scale=0.92)
        for (cu, cv, fc) in [(du - 0.95, dv, "+u"), (du + 0.95, dv, "-u"), (du, dv - 0.95, "+v"), (du, dv + 0.95, "-v")]:
            _add_curved_chair(mb, cu, cv, z0, facing=fc, mat="JJ_SofaSage")
    # Shaker Cream/Oak Family Warming Kitchen along North wall
    mb.add_box(3.05, 7.235, 5.48, 5.53, z0 + 0.912, 1.22, "JJ_SubwayTile")
    mb.add_box(5.42, 5.88, 5.48, 5.53, 1.225, z0 + 1.65, "JJ_SubwayTile")
    mb.add_box(7.24, 8.95, 5.48, 5.53, z0 + 0.912, z0 + 1.65, "JJ_SubwayTile")
    mb.add_box(3.10, 7.50, 4.82, 5.47, z0 + 0.08, z0 + 0.86, "JJ_CreamCab")
    mb.add_box(3.14, 7.46, 4.88, 5.45, z0, z0 + 0.08, "JJ_DarkBronze")
    for k in range(5):
        ku = 3.18 + k * 0.86
        mb.add_box(ku, ku + 0.80, 4.795, 4.818, z0 + 0.14, z0 + 0.80, "JJ_CreamCab")
        mb.add_box(ku + 0.38, ku + 0.405, 4.772, 4.793, z0 + 0.58, z0 + 0.74, "JJ_Brass")     # Slim vertical brass bar pulls!
    mb.add_box(3.06, 7.54, 4.76, 5.48, z0 + 0.86, z0 + 0.91, "JJ_Granite")
    for cu_u in (4.20, 4.85):
        mb.add_cyl(cu_u, 5.15, 0.14, z0 + 0.912, z0 + 1.38, "JJ_Chrome", segs=16)
        mb.add_cyl(cu_u, 5.15, 0.15, z0 + 1.382, z0 + 1.42, "JJ_DarkBronze", segs=16)
    mb.add_box(7.65, 8.65, 4.78, 5.46, z0, z0 + 2.02, "JJ_Chrome")
    mb.add_box(8.13, 8.17, 4.76, 4.778, z0 + 0.06, z0 + 1.98, "JJ_DarkBronze")
    # Articulated Kitchen Serving Island w/ 4 Shaker Doors + Brass Pulls + Genuine Recessed Hollow Stainless Sink Basin!
    mb.add_box(4.26, 7.54, 2.82, 3.58, z0, z0 + 0.08, "JJ_DarkBronze")
    # Split island base cleanly below z0+0.70 under sink cutout (U=5.62..6.18, V=3.02..3.38)
    mb.add_box(4.20, 7.60, 2.75, 3.65, z0 + 0.08, z0 + 0.70, "JJ_OakWood")
    mb.add_box(4.20, 5.61, 2.75, 3.65, z0 + 0.702, z0 + 0.86, "JJ_OakWood")
    mb.add_box(6.19, 7.60, 2.75, 3.65, z0 + 0.702, z0 + 0.86, "JJ_OakWood")
    mb.add_box(5.615, 6.185, 2.75, 3.01, z0 + 0.702, z0 + 0.86, "JJ_OakWood")
    mb.add_box(5.615, 6.185, 3.39, 3.65, z0 + 0.702, z0 + 0.86, "JJ_OakWood")
    for k in range(4):
        ku = 4.28 + k * 0.82
        mb.add_box(ku, ku + 0.76, 2.725, 2.748, z0 + 0.14, z0 + 0.80, "JJ_Walnut")            # Articulated island Shaker doors!
        mb.add_box(ku + 0.06, ku + 0.70, 2.716, 2.724, z0 + 0.20, z0 + 0.74, "JJ_OakWood")
        mb.add_box(ku + 0.36, ku + 0.384, 2.70, 2.715, z0 + 0.58, z0 + 0.72, "JJ_Brass")
    # Split granite island countertop cleanly around recessed hollow stainless sink cutout (U=5.62..6.18, V=3.02..3.38)
    mb.add_box(4.14, 5.615, 2.70, 3.70, z0 + 0.862, z0 + 0.91, "JJ_Granite")
    mb.add_box(6.185, 7.66, 2.70, 3.70, z0 + 0.862, z0 + 0.91, "JJ_Granite")
    mb.add_box(5.62, 6.18, 2.70, 3.015, z0 + 0.862, z0 + 0.91, "JJ_Granite")
    mb.add_box(5.62, 6.18, 3.385, 3.70, z0 + 0.862, z0 + 0.91, "JJ_Granite")
    _add_recessed_sink(mb, 5.90, 3.20, z0 + 0.91, facing="-v", mat="JJ_Stainless", hu=0.275, hv=0.175, depth=0.16)

    # =========================================================================
    # ROOM 5: GAMES, TRIVIA & BINGO PARLOR + CLOSED-RISER OAK STAIRCASE (INT-R1-2!)
    # =========================================================================
    add_framed_art(mb, "+u", 9.53, -4.30, 1.72, 1.90, 1.24, "JJ_Tex_Schedule", "JJ_OakWood")
    mb.add_box(12.2, 15.8, -3.6, -1.6, z0 + 0.72, z0 + 0.77, "JJ_OakWood")
    for lu in (12.35, 15.65):
        for lv in (-3.45, -1.75): mb.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, z0, z0 + 0.718, "JJ_Walnut")
    for bu in (12.85, 14.0, 15.15):
        mb.add_quad((bu - 0.24, -3.15, z0 + 0.775), (bu + 0.24, -3.15, z0 + 0.775), (bu + 0.24, -2.58, z0 + 0.775), (bu - 0.24, -2.58, z0 + 0.775), "JJ_Tex_Bingo")
        mb.add_quad((bu + 0.24, -2.05, z0 + 0.775), (bu - 0.24, -2.05, z0 + 0.775), (bu - 0.24, -2.62, z0 + 0.775), (bu + 0.24, -2.62, z0 + 0.775), "JJ_Tex_Bingo")
        _add_curved_chair(mb, bu, -3.92, z0, facing="+v", mat="JJ_SofaSage")
        _add_curved_chair(mb, bu, -1.28, z0, facing="-v", mat="JJ_SofaCream")
    mb.add_box(9.55, 9.60, 1.80, 3.80, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.605, 10.08, 1.80, 1.86, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.605, 10.08, 3.74, 3.80, z0, z0 + 1.88, "JJ_OakWood")
    mb.add_box(9.55, 10.08, 1.80, 3.80, z0 + 1.882, z0 + 1.93, "JJ_OakWood")
    for sh in range(4):
        sz = z0 + 0.20 + sh * 0.42
        mb.add_box(9.605, 10.06, 1.865, 3.735, sz, sz + 0.03, "JJ_OakWood")
        for bk in range(8):
            by = 1.96 + bk * 0.21
            mb.add_box(9.65, 10.02, by, by + 0.15, sz + 0.035, sz + 0.28, "JJ_PaintBlue" if bk % 3 == 0 else ("JJ_PillowCoral" if bk % 3 == 1 else "JJ_PillowGold"))
    # 15-Step Closed-Riser Oak Staircase w/ Twin Solid Walnut Stringers & White Balusters
    step_h = (Z_F2 - z0) / 15.0
    for st in range(15):
        su = 15.05 - st * 0.28
        sz = z0 + (st + 1) * step_h
        mb.add_box(su - 0.28, su, 3.45, 5.15, sz - 0.05, sz, "JJ_OakWood")                     # Tread
        mb.add_box(su - 0.028, su - 0.002, 3.47, 5.13, sz - step_h, sz - 0.052, "JJ_WhiteTrim") # Closed riser!
        mb.add_box(su - 0.14, su - 0.10, 3.36, 3.40, sz + 0.002, sz + 0.88, "JJ_WhiteTrim")
    for sv_s in (3.55, 5.02):
        mb.add_quad((15.05, sv_s, z0), (10.85, sv_s, Z_F2 - 0.22), (10.85, sv_s, Z_F2 - 0.04), (15.05, sv_s, z0 + 0.16), "JJ_Walnut")
        mb.add_quad((10.85, sv_s + 0.06, Z_F2 - 0.22), (15.05, sv_s + 0.06, z0), (15.05, sv_s + 0.06, z0 + 0.16), (10.85, sv_s + 0.06, Z_F2 - 0.04), "JJ_Walnut")
    mb.add_box(15.10, 15.24, 3.32, 3.46, z0, z0 + 1.06, "JJ_Walnut")
    mb.add_quad((10.80, 3.38, Z_F2 + 0.94), (15.17, 3.38, z0 + 0.96), (15.17, 3.38, z0 + 1.03), (10.80, 3.38, Z_F2 + 1.01), "JJ_Walnut")

    # =========================================================================
    # ROOM 6: ACCESSIBLE SENIOR ADA RESTROOM w/ HOLLOW SINKS, LED VANITY BARS & UNCROPPED FRAMING (INT-R1-2!)
    # =========================================================================
    mb.add_box(-3.08, -3.05, 1.95, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.08, -3.04, 1.95, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(2.76, 2.79, 1.95, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(2.75, 2.79, 1.95, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(-3.04, 2.75, 5.50, 5.53, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.04, 2.75, 5.49, 5.53, 1.402, 1.45, "JJ_WainscotCap")
    mb.add_box(-3.04, 1.34, 1.95, 1.98, z0, 1.40, "JJ_SubwayTile")
    mb.add_box(-3.04, 1.34, 1.95, 1.99, 1.402, 1.45, "JJ_WainscotCap")
    # Articulated 2-Sink Oak & Granite Vanity w/ 2 GENUINE RECESSED HOLLOW PORCELAIN SINKS!
    mb.add_box(-2.56, 0.36, 2.02, 2.58, z0, z0 + 0.08, "JJ_DarkBronze")
    mb.add_box(-2.60, 0.40, 2.00, 2.65, z0 + 0.08, z0 + 0.62, "JJ_OakWood")                   # Lower vanity cabinet clear of basins!
    mb.add_box(-2.60, -2.12, 2.00, 2.65, z0 + 0.622, z0 + 0.76, "JJ_OakWood")
    mb.add_box(-1.58, -0.62, 2.00, 2.65, z0 + 0.622, z0 + 0.76, "JJ_OakWood")
    mb.add_box(-0.08, 0.40, 2.00, 2.65, z0 + 0.622, z0 + 0.76, "JJ_OakWood")
    for k in range(4):
        ku = -2.52 + k * 0.74
        mb.add_box(ku, ku + 0.68, 2.652, 2.675, z0 + 0.13, z0 + 0.70, "JJ_OakWood")
        hu = ku + 0.58 if k % 2 == 0 else ku + 0.10
        mb.add_box(hu - 0.012, hu + 0.012, 2.677, 2.70, z0 + 0.48, z0 + 0.64, "JJ_Chrome")
    # Split granite vanity countertop around BOTH recessed porcelain sink openings (su=-1.85 & su=-0.35, V=2.17..2.51!)
    mb.add_box(-2.64, -2.115, 1.99, 2.69, z0 + 0.762, z0 + 0.82, "JJ_Granite")
    mb.add_box(-1.585, -0.615, 1.99, 2.69, z0 + 0.762, z0 + 0.82, "JJ_Granite")
    mb.add_box(-0.085, 0.44, 1.99, 2.69, z0 + 0.762, z0 + 0.82, "JJ_Granite")
    for su in (-1.85, -0.35):
        mb.add_box(su - 0.26, su + 0.26, 1.99, 2.165, z0 + 0.762, z0 + 0.82, "JJ_Granite")
        mb.add_box(su - 0.26, su + 0.26, 2.515, 2.69, z0 + 0.762, z0 + 0.82, "JJ_Granite")
        _add_recessed_sink(mb, su, 2.34, z0 + 0.82, facing="+v", mat="JJ_Porcelain", hu=0.255, hv=0.168, depth=0.15)
        mb.add_box(su - 0.42, su + 0.42, 1.992, 2.022, z0 + 1.12, z0 + 2.02, "JJ_OakWood")
        mb.add_quad((su + 0.37, 2.026, z0 + 1.17), (su - 0.37, 2.026, z0 + 1.17), (su - 0.37, 2.026, z0 + 1.97), (su + 0.37, 2.026, z0 + 1.97), "JJ_Mirror")
        # Glowing Brushed-Chrome Linear LED Vanity Light Bar above each mirror!
        mb.add_box(su - 0.36, su + 0.36, 1.992, 2.06, z0 + 2.08, z0 + 2.13, "JJ_Chrome")
        mb.add_box(su - 0.32, su + 0.32, 2.062, 2.09, z0 + 2.09, z0 + 2.12, "JJ_LightEmit")
    # Brushed-Stainless Towel Dispenser & Waste Bin shifted cleanly inside int_09 frustum on North wall (U=0.52..0.96)!
    mb.add_box(0.54, 0.92, 5.31, 5.49, z0 + 1.18, z0 + 1.56, "JJ_Stainless")
    mb.add_box(0.60, 0.86, 5.31, 5.41, z0 + 1.15, z0 + 1.178, "JJ_DarkBronze")
    mb.add_box(0.48, 0.98, 5.18, 5.49, z0, z0 + 0.56, "JJ_Stainless")
    mb.add_box(0.54, 0.92, 5.24, 5.44, z0 + 0.562, z0 + 0.585, "JJ_DarkBronze")
    # Pilastered Wide-Open ADA Stall (door opened 90-deg INWARD along South stall partition -> 100% unobstructed toilet, grab bars & window!)
    mb.add_box(-3.04, -1.24, 3.74, 3.80, z0 + 0.24, z0 + 1.96, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 3.70, 3.92, z0, z0 + 2.04, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 5.26, 5.48, z0, z0 + 2.04, "JJ_StallTan")
    mb.add_box(-1.24, -1.14, 3.70, 5.48, z0 + 2.045, z0 + 2.12, "JJ_StallTan")
    mb.add_box(-2.06, -1.25, 3.81, 3.86, z0 + 0.24, z0 + 1.94, "JJ_StallTan")                 # Wide-open inward-folded ADA door!
    _add_toilet(mb, -3.00, 4.62, z0, facing="+u")
    mb.add_cyl(-2.98, 3.95, 0.022, 4.45, z0 + 0.86, "JJ_Chrome", segs=10, axis="v")
    mb.add_cyl(-2.95, -1.90, 0.022, 5.40, z0 + 0.86, "JJ_Chrome", segs=10, axis="u")
