"""Ground-truth 1:1 exterior shell, hipped/gabled shingle roofs, white rooftop cupola, porch, garden & site for Joyful Journey."""
import math
from jj_core import (
    U_W, U_NW, U_CW, U_NE, U_CE, U_E,
    V_CS, V_ES, V_WS, V_WN, V_CN, V_NN,
    Z_EAVE1, Z_F2, Z_EAVE2, Z_PEAK2,
    add_organic_tree, add_arborvitae, add_boxwood_shrub, add_framed_art,
)

TW = 0.24  # Exterior wall thickness (interior drywall liner sits strictly inside!)


def _add_window(mb, axis, w_out, w_in, sa, sb, za, zb, out_dir, shutters=False, frosted=False, nx=2, nz=2):
    """Punched residential-lodge window w/ full-depth dark-bronze casing, white outer trim, optional barn-red shutters & per-cell glass (0 SAT!)."""
    f = 0.048
    if axis == "v":
        v0, v1 = min(w_out, w_in), max(w_out, w_in)
        vc = 0.5 * (v0 + v1)
        # Full-depth dark-bronze perimeter jamb/head/sill frame (0 raw exterior stone/siding visible indoors!)
        mb.add_box(sa + 0.002, sa + f, v0, v1, za, zb, "JJ_DarkBronze")
        mb.add_box(sb - f, sb - 0.002, v0, v1, za, zb, "JJ_DarkBronze")
        mb.add_box(sa + f + 0.002, sb - f - 0.002, v0, v1, za, za + f, "JJ_DarkBronze")
        mb.add_box(sa + f + 0.002, sb - f - 0.002, v0, v1, zb - f, zb, "JJ_DarkBronze")
        # Crisp white outer casing trim strictly proud of wall_out (0 SAT!)
        vo0, vo1 = (w_out - 0.04, w_out - 0.003) if out_dir < 0 else (w_out + 0.003, w_out + 0.04)
        mb.add_box(sa - 0.07, sb + 0.07, vo0, vo1, zb - 0.01, zb + 0.09, "JJ_WhiteTrim")
        mb.add_box(sa - 0.07, sb + 0.07, vo0, vo1, za - 0.07, za + 0.01, "JJ_WhiteTrim")
        mb.add_box(sa - 0.07, sa - 0.003, vo0, vo1, za + 0.012, zb - 0.012, "JJ_WhiteTrim")
        mb.add_box(sb + 0.003, sb + 0.07, vo0, vo1, za + 0.012, zb - 0.012, "JJ_WhiteTrim")
        # Optional barn-red louvered shutters flanking window (sv_01, sv_05!)
        if shutters:
            sw = 0.34
            mb.add_box(sa - 0.075 - sw, sa - 0.075, vo0, vo1, za, zb, "JJ_BarnRedShutter")
            mb.add_box(sb + 0.075, sb + 0.075 + sw, vo0, vo1, za, zb, "JJ_BarnRedShutter")
        # Staggered interior muntin bars + per-cell glazing
        iw, ih = (sb - sa - 2 * f) / nx, (zb - za - 2 * f) / nz
        for i in range(1, nx):
            um = sa + f + i * iw
            mb.add_box(um - 0.014, um + 0.014, vc - 0.036, vc - 0.004, za + f + 0.004, zb - f - 0.004, "JJ_DarkBronze")
        for j in range(1, nz):
            zm = za + f + j * ih
            mb.add_box(sa + f + 0.004, sb - f - 0.004, vc + 0.004, vc + 0.036, zm - 0.014, zm + 0.014, "JJ_DarkBronze")
        vg = vc + (0.048 if out_dir > 0 else -0.048)
        gmat = "JJ_FrostedGlass" if frosted else "JJ_Glass"
        for i in range(nx):
            ua0, ua1 = sa + f + i * iw + 0.018, sa + f + (i + 1) * iw - 0.018
            for j in range(nz):
                za0, za1 = za + f + j * ih + 0.018, za + f + (j + 1) * ih - 0.018
                if out_dir > 0:
                    mb.add_quad((ua1, vg, za0), (ua0, vg, za0), (ua0, vg, za1), (ua1, vg, za1), gmat)
                else:
                    mb.add_quad((ua0, vg, za0), (ua1, vg, za0), (ua1, vg, za1), (ua0, vg, za1), gmat)
    else:  # axis == "u" (East/West walls)
        u0, u1 = min(w_out, w_in), max(w_out, w_in)
        uc = 0.5 * (u0 + u1)
        mb.add_box(u0, u1, sa + 0.002, sa + f, za, zb, "JJ_DarkBronze")
        mb.add_box(u0, u1, sb - f, sb - 0.002, za, zb, "JJ_DarkBronze")
        mb.add_box(u0, u1, sa + f + 0.002, sb - f - 0.002, za, za + f, "JJ_DarkBronze")
        mb.add_box(u0, u1, sa + f + 0.002, sb - f - 0.002, zb - f, zb, "JJ_DarkBronze")
        uo0, uo1 = (w_out - 0.04, w_out - 0.003) if out_dir < 0 else (w_out + 0.003, w_out + 0.04)
        mb.add_box(uo0, uo1, sa - 0.07, sb + 0.07, zb - 0.01, zb + 0.09, "JJ_WhiteTrim")
        mb.add_box(uo0, uo1, sa - 0.07, sb + 0.07, za - 0.07, za + 0.01, "JJ_WhiteTrim")
        mb.add_box(uo0, uo1, sa - 0.07, sa - 0.003, za + 0.012, zb - 0.012, "JJ_WhiteTrim")
        mb.add_box(uo0, uo1, sb + 0.003, sb + 0.07, za + 0.012, zb - 0.012, "JJ_WhiteTrim")
        iw, ih = (sb - sa - 2 * f) / nx, (zb - za - 2 * f) / nz
        for i in range(1, nx):
            vm = sa + f + i * iw
            mb.add_box(uc - 0.036, uc - 0.004, vm - 0.014, vm + 0.014, za + f + 0.004, zb - f - 0.004, "JJ_DarkBronze")
        for j in range(1, nz):
            zm = za + f + j * ih
            mb.add_box(uc + 0.004, uc + 0.036, sa + f + 0.004, sb - f - 0.004, zm - 0.014, zm + 0.014, "JJ_DarkBronze")
        ug = uc + (0.048 if out_dir > 0 else -0.048)
        gmat = "JJ_FrostedGlass" if frosted else "JJ_Glass"
        for i in range(nx):
            va0, va1 = sa + f + i * iw + 0.018, sa + f + (i + 1) * iw - 0.018
            for j in range(nz):
                za0, za1 = za + f + j * ih + 0.018, za + f + (j + 1) * ih - 0.018
                if out_dir > 0:
                    mb.add_quad((ug, va0, za0), (ug, va1, za0), (ug, va1, za1), (ug, va0, za1), gmat)
                else:
                    mb.add_quad((ug, va1, za0), (ug, va0, za0), (ug, va0, za1), (ug, va1, za1), gmat)


def _add_punched_wall_v(mb, v_out, v_in, ua, ub, z0, z1, wins, mat, out_dir):
    """Punched wall along U (South/North) cleanly split around [(wa, wb, za, zb, shut, frost, nx, nz), ...] -> 0 SAT!"""
    wins_s = sorted(wins, key=lambda w: w[0])
    cur = ua
    for (wa, wb, za, zb, shut, fr, nx, nz) in wins_s:
        if wa > cur + 0.01:
            mb.add_box(cur, wa, min(v_out, v_in), max(v_out, v_in), z0, z1, mat)
        if za > z0 + 0.01:
            mb.add_box(wa, wb, min(v_out, v_in), max(v_out, v_in), z0, za, mat)
        if z1 > zb + 0.01:
            mb.add_box(wa, wb, min(v_out, v_in), max(v_out, v_in), zb, z1, mat)
        _add_window(mb, "v", v_out, v_in, wa, wb, za, zb, out_dir, shutters=shut, frosted=fr, nx=nx, nz=nz)
        cur = wb
    if ub > cur + 0.01:
        mb.add_box(cur, ub, min(v_out, v_in), max(v_out, v_in), z0, z1, mat)


def _add_punched_wall_u(mb, u_out, u_in, va, vb, z0, z1, wins, mat, out_dir):
    """Punched wall along V (East/West) cleanly split around window openings -> 0 SAT!"""
    wins_s = sorted(wins, key=lambda w: w[0])
    cur = va
    for (wa, wb, za, zb, shut, fr, nx, nz) in wins_s:
        if wa > cur + 0.01:
            mb.add_box(min(u_out, u_in), max(u_out, u_in), cur, wa, z0, z1, mat)
        if za > z0 + 0.01:
            mb.add_box(min(u_out, u_in), max(u_out, u_in), wa, wb, z0, za, mat)
        if z1 > zb + 0.01:
            mb.add_box(min(u_out, u_in), max(u_out, u_in), wa, wb, zb, z1, mat)
        _add_window(mb, "u", u_out, u_in, wa, wb, za, zb, out_dir, shutters=shut, frosted=fr, nx=nx, nz=nz)
        cur = wb
    if vb > cur + 0.01:
        mb.add_box(min(u_out, u_in), max(u_out, u_in), cur, vb, z0, z1, mat)


def _add_gable_tri_v(mb, ua, ub, v0, v1, z_base, z_peak, mat):
    """Clean triangular gable tympanum along U (v0..v1) -> 5 outward faces, 0 SAT!"""
    um = 0.5 * (ua + ub)
    mb.add_poly([(ua, v0, z_base), (ub, v0, z_base), (um, v0, z_peak)], mat)
    mb.add_poly([(ub, v1, z_base), (ua, v1, z_base), (um, v1, z_peak)], mat)
    mb.add_quad((ua, v0, z_base), (um, v0, z_peak), (um, v1, z_peak), (ua, v1, z_base), mat)
    mb.add_quad((um, v0, z_peak), (ub, v0, z_base), (ub, v1, z_base), (um, v1, z_peak), mat)
    mb.add_quad((ua, v1, z_base), (ub, v1, z_base), (ub, v0, z_base), (ua, v0, z_base), mat)


def _add_hip_roof(mb, u0, u1, v0, v1, z0, z_peak, mat_roof="JJ_Shingles", mat_fascia="JJ_WhiteTrim", ov=0.42):
    """Watertight hipped architectural shingle roof w/ horizontal ridge, white fascia & white underside soffit (0 SAT!)."""
    xa, xb, ya, yb = u0 - ov, u1 + ov, v0 - ov, v1 + ov
    w, d = xb - xa, yb - ya
    # Ridge runs along longer axis
    if w >= d:
        inset = d * 0.45
        ra, rb = (xa + inset, 0.5 * (ya + yb), z_peak), (xb - inset, 0.5 * (ya + yb), z_peak)
        mb.add_quad((xa, ya, z0), (xb, ya, z0), rb, ra, mat_roof)          # South slope
        mb.add_quad((xb, yb, z0), (xa, yb, z0), ra, rb, mat_roof)          # North slope
        mb.add_poly([(xa, yb, z0), (xa, ya, z0), ra], mat_roof)            # West hip
        mb.add_poly([(xb, ya, z0), (xb, yb, z0), rb], mat_roof)            # East hip
    else:
        inset = w * 0.45
        ra, rb = (0.5 * (xa + xb), ya + inset, z_peak), (0.5 * (xa + xb), yb - inset, z_peak)
        mb.add_quad((xa, yb, z0), (xa, ya, z0), ra, rb, mat_roof)          # West slope
        mb.add_quad((xb, ya, z0), (xb, yb, z0), rb, ra, mat_roof)          # East slope
        mb.add_poly([(xa, ya, z0), (xb, ya, z0), ra], mat_roof)            # South hip
        mb.add_poly([(xb, yb, z0), (xa, yb, z0), rb], mat_roof)            # North hip
    # White eave fascia skirt (0.09m tall, zf > BOTH F1 zc=2.98m & F2 zc=5.87m -> ZERO roof penetration indoors!)
    zf = z0 - 0.09
    mb.add_quad((xa, ya, zf), (xb, ya, zf), (xb, ya, z0), (xa, ya, z0), mat_fascia)
    mb.add_quad((xb, yb, zf), (xa, yb, zf), (xa, yb, z0), (xb, yb, z0), mat_fascia)
    mb.add_quad((xa, yb, zf), (xa, ya, zf), (xa, ya, z0), (xa, yb, z0), mat_fascia)
    mb.add_quad((xb, ya, zf), (xb, yb, zf), (xb, yb, z0), (xb, ya, z0), mat_fascia)
    mb.add_quad((xa, ya, zf), (xa, yb, zf), (xb, yb, zf), (xb, ya, zf), mat_fascia)


def _add_gable_roof_v(mb, ua, ub, va, vb, z0, z_peak, mat_roof="JJ_Shingles", mat_fascia="JJ_WhiteTrim", ov=0.35):
    """Projecting front gable roof running South-North (va..vb), ridge along V at um = 0.5*(ua+ub)."""
    xa, xb, ya, yb = ua - ov, ub + ov, va - ov, vb
    um = 0.5 * (xa + xb)
    th = 0.11  # z0-th = 3.01m > F1 ceiling zc=2.98m -> ZERO roof penetration indoors!
    # West & East sloped shingle planes + thickness skirt + crisp white front gable rake fascia!
    mb.add_quad((xa, ya, z0), (xa, yb, z0), (um, yb, z_peak), (um, ya, z_peak), mat_roof)
    mb.add_quad((xb, yb, z0), (xb, ya, z0), (um, ya, z_peak), (um, yb, z_peak), mat_roof)
    mb.add_quad((xa, yb, z0 - th), (xa, ya, z0 - th), (um, ya, z_peak - th), (um, yb, z_peak - th), mat_fascia)
    mb.add_quad((xb, ya, z0 - th), (xb, yb, z0 - th), (um, yb, z_peak - th), (um, ya, z_peak - th), mat_fascia)
    mb.add_quad((xa, ya, z0 - th), (um, ya, z_peak - th), (um, ya, z_peak), (xa, ya, z0), mat_fascia)
    mb.add_quad((um, ya, z_peak - th), (xb, ya, z0 - th), (xb, ya, z0), (um, ya, z_peak), mat_fascia)
    mb.add_quad((xa, ya, z0 - th), (xa, yb, z0 - th), (xa, yb, z0), (xa, ya, z0), mat_fascia)
    mb.add_quad((xb, yb, z0 - th), (xb, ya, z0 - th), (xb, ya, z0), (xb, yb, z0), mat_fascia)


def build_exterior_shell(mb):
    """Build exact 12-vertex Joyful Journey exterior walls, fieldstone gable, covered porch, vinyl garden fence & site."""
    # =========================================================================
    # 1. EAST 2-STORY HIPPED PAVILION (U = U_CE..U_E = 9.45..17.98, V = V_ES..V_CN = -6.40..5.85, Z = 0..5.95m!)
    # =========================================================================
    # 1F Stacked Rustic Indiana Fieldstone (Z = 0.0..3.10m) + 2F Warm Taupe-Olive Lap Siding (Z = 3.10..5.95m)
    # South Wall (V_ES = -6.40): 1F twin barn-red shuttered windows + 2F twin barn-red shuttered windows (sv_05!)
    _add_punched_wall_v(mb, V_ES, V_ES + TW, U_CE, U_E, 0.0, Z_EAVE1,
                        [(11.10, 12.40, 0.90, 2.35, True, False, 2, 2), (14.80, 16.10, 0.90, 2.35, True, False, 2, 2)],
                        "JJ_Fieldstone", -1)
    _add_punched_wall_v(mb, V_ES, V_ES + TW, U_CE, U_E, Z_EAVE1, Z_EAVE2,
                        [(11.10, 12.40, 3.95, 5.35, True, False, 2, 2), (14.80, 16.10, 3.95, 5.35, True, False, 2, 2)],
                        "JJ_LapSiding", -1)
    # East Wall facing Salisbury St (U_E = 17.98): 1F wide paired picture window + 2F tall centered portrait window (sv_02, sv_04!)
    _add_punched_wall_u(mb, U_E, U_E - TW, V_ES + TW, V_CN - TW, 0.0, Z_EAVE1,
                        [(-3.40, -0.60, 0.85, 2.35, False, False, 2, 2), (1.40, 3.80, 0.85, 2.35, False, False, 2, 2)],
                        "JJ_Fieldstone", +1)
    _add_punched_wall_u(mb, U_E, U_E - TW, V_ES + TW, V_CN - TW, Z_EAVE1, Z_EAVE2,
                        [(-1.05, 0.45, 3.80, 5.55, False, False, 1, 2)], "JJ_LapSiding", +1)
    # North Wall of East 2F Pavilion (V_CN = 5.85)
    _add_punched_wall_v(mb, V_CN, V_CN - TW, U_CE, U_E, 0.0, Z_EAVE1,
                        [(12.20, 14.80, 0.95, 2.30, False, False, 2, 2)], "JJ_LapSiding", +1)
    _add_punched_wall_v(mb, V_CN, V_CN - TW, U_CE, U_E, Z_EAVE1, Z_EAVE2,
                        [(12.50, 14.90, 4.00, 5.30, False, False, 2, 2)], "JJ_LapSiding", +1)
    # West Wall of 2F Pavilion rising cleanly above Center 1F roof (U_CE = 9.45, Z = 3.10..5.95m)
    mb.add_box(U_CE, U_CE + TW, V_ES + TW, V_CN - TW, Z_EAVE1, Z_EAVE2, "JJ_LapSiding")
    # Crisp White 2F Cornerboards on East Pavilion (sv_02, sv_04!)
    for (cu, cv) in [(U_E + 0.01, V_ES - 0.01), (U_E + 0.01, V_CN + 0.01)]:
        mb.add_box(cu - 0.08, cu + 0.04, cv - 0.08, cv + 0.08, Z_EAVE1, Z_EAVE2, "JJ_WhiteTrim")

    # =========================================================================
    # 2. CENTER 1-STORY MAIN HALL: STONE FRONT GABLE + RECESSED COVERED PORCH + DINING BAY (U_CW..U_CE = -7.92..9.45!)
    # =========================================================================
    # South Wall — Stone Front Gable (U = -7.92 .. -1.20, V_CS = -8.75, sv_01 & sv_05!)
    _add_punched_wall_v(mb, V_CS, V_CS + TW, U_CW, -1.20, 0.0, Z_EAVE1,
                        [(-6.60, -5.35, 0.85, 2.35, True, False, 2, 2), (-3.85, -2.60, 0.85, 2.35, True, False, 2, 2)],
                        "JJ_Fieldstone", -1)
    _add_gable_tri_v(mb, U_CW, -1.20, V_CS, V_CS + TW, Z_EAVE1 + 0.005, 4.65, "JJ_Fieldstone")
    # Recessed Covered Front Entrance Porch (U = -1.20 .. +4.10, recessed back to V = -6.70, sv_01 & sv_05!)
    v_porch = -6.70
    # Porch slab, white square porch columns & white horizontal railing balustrade!
    mb.add_box(-1.20, 4.10, V_CS, v_porch - 0.005, 0.0, 0.14, "JJ_Concrete")
    for pu in (-1.05, 1.45, 3.95):
        mb.add_box(pu - 0.11, pu + 0.11, V_CS + 0.04, V_CS + 0.26, 0.145, Z_EAVE1 - 0.18, "JJ_WhiteTrim")
    # White porch beam + railing along East half of porch (between columns 1.45 and 3.95, leaving walk open at -1.05..1.45!)
    mb.add_box(-1.18, 4.08, V_CS + 0.04, V_CS + 0.26, Z_EAVE1 - 0.175, Z_EAVE1, "JJ_WhiteTrim")
    mb.add_box(1.57, 3.83, V_CS + 0.11, V_CS + 0.19, 0.96, 1.02, "JJ_WhiteTrim")
    mb.add_box(1.57, 3.83, V_CS + 0.11, V_CS + 0.19, 0.22, 0.27, "JJ_WhiteTrim")
    for b_i in range(9):
        bu = 1.72 + b_i * 0.24
        mb.add_box(bu - 0.02, bu + 0.02, V_CS + 0.13, V_CS + 0.17, 0.275, 0.955, "JJ_WhiteTrim")
    # Recessed Porch Back Wall (V = -6.70..-6.46) w/ warm wood-framed glazed front entrance door & sidelight + porch side return walls
    mb.add_box(-1.20, -1.20 + TW, V_CS + TW + 0.005, v_porch, 0.145, Z_EAVE1, "JJ_Fieldstone")
    mb.add_box(4.10 - TW, 4.10, V_CS + TW + 0.005, v_porch, 0.145, Z_EAVE1, "JJ_LapSiding")
    mb.add_box(-1.20 + TW, -0.25, v_porch, v_porch + TW, 0.0, Z_EAVE1, "JJ_LapSiding")
    mb.add_box(-0.25, 1.25, v_porch, v_porch + TW, 2.28, Z_EAVE1, "JJ_LapSiding")
    mb.add_box(1.25, 4.10 - TW, v_porch, v_porch + TW, 0.0, Z_EAVE1, "JJ_LapSiding")
    # Warm craftsman glazed entrance door w/ white outer casing, solid threshold sill, brass handle & real 2x2 glass panes!
    mb.add_box(-0.24, 1.24, v_porch, v_porch + TW, 0.0, 0.138, "JJ_DarkBronze")                  # Watertight threshold sill!
    mb.add_box(-0.30, 1.30, v_porch - 0.035, v_porch - 0.003, 2.26, 2.35, "JJ_WhiteTrim")
    mb.add_box(-0.30, -0.22, v_porch - 0.035, v_porch - 0.003, 0.14, 2.255, "JJ_WhiteTrim")
    mb.add_box(1.22, 1.30, v_porch - 0.035, v_porch - 0.003, 0.14, 2.255, "JJ_WhiteTrim")
    mb.add_box(-0.22, 1.22, v_porch + 0.06, v_porch + 0.16, 0.14, 1.06, "JJ_WarmWoodDoor")      # Lower wood panel
    mb.add_box(-0.22, -0.02, v_porch + 0.06, v_porch + 0.16, 1.062, 2.08, "JJ_WarmWoodDoor")    # Left wood stile
    mb.add_box(1.02, 1.22, v_porch + 0.06, v_porch + 0.16, 1.062, 2.08, "JJ_WarmWoodDoor")      # Right wood stile
    mb.add_box(-0.22, 1.22, v_porch + 0.06, v_porch + 0.16, 2.082, 2.26, "JJ_WarmWoodDoor")     # Top wood rail
    mb.add_box(0.485, 0.515, v_porch + 0.08, v_porch + 0.11, 1.065, 2.078, "JJ_WarmWoodDoor")   # Center vertical muntin
    mb.add_box(-0.015, 1.015, v_porch + 0.115, v_porch + 0.14, 1.56, 1.59, "JJ_WarmWoodDoor")   # Center horiz muntin
    for (ga, gb) in [(-0.015, 0.48), (0.52, 1.015)]:
        for (za, zb) in [(1.065, 1.555), (1.595, 2.078)]:
            mb.add_quad((ga, v_porch + 0.072, za), (gb, v_porch + 0.072, za), (gb, v_porch + 0.072, zb), (ga, v_porch + 0.072, zb), "JJ_Glass")
    mb.add_box(1.06, 1.12, v_porch + 0.01, v_porch + 0.055, 0.98, 1.14, "JJ_Brass")
    mb.add_box(-0.18, 1.18, v_porch + 0.052, v_porch + 0.058, 0.16, 0.34, "JJ_Brass")           # Brass kickplate
    # Center-East Dining South Wall (U = 4.10..9.45, V_CS = -8.75) w/ sunlit triple picture window (sv_05!)
    _add_punched_wall_v(mb, V_CS, V_CS + TW, 4.10, U_CE, 0.0, Z_EAVE1,
                        [(5.10, 8.40, 0.85, 2.35, False, False, 3, 2)], "JJ_LapSiding", -1)
    # East Return Step Wall from V_CS (-8.75) to V_ES (-6.40) at U_CE = 9.45
    mb.add_box(U_CE - TW, U_CE, V_CS + TW + 0.005, V_ES - 0.005, 0.0, Z_EAVE1, "JJ_LapSiding")
    # Center-West Return Step Wall from V_CS (-8.75) to V_WS (-4.82) at U_CW = -7.92
    mb.add_box(U_CW, U_CW + TW, V_CS + TW + 0.005, V_WS - 0.005, 0.0, Z_EAVE1, "JJ_Fieldstone")
    # Center North Wall (U = U_NE..U_CE = -3.28..9.45, V_CN = 5.85) — frosted privacy window for Senior ADA Restroom + Kitchen/Garden windows!
    _add_punched_wall_v(mb, V_CN, V_CN - TW, U_NE, U_CE, 0.0, Z_EAVE1,
                        [(-1.20, 0.40, 1.45, 2.35, False, True, 2, 1),   # Frosted ADA Restroom window!
                         (3.20, 5.40, 1.24, 2.35, False, False, 2, 2),   # Warming Kitchen garden window above backsplash!
                         (5.90, 7.20, 1.24, 2.35, False, False, 2, 2)],  # Kitchen prep garden window (clear of fridge!)
                        "JJ_LapSiding", +1)

    # =========================================================================
    # 3. WEST 1-STORY OMA ART STUDIO WING & NORTH REAR WING (U_W..U_CW = -18.42..-7.92!)
    # =========================================================================
    # South Wall (V_WS = -4.82, U = -18.42..-7.92) — Taupe lap siding w/ shuttered windows & art studio gable (sv_01, sv_03, sv_05!)
    _add_punched_wall_v(mb, V_WS, V_WS + TW, U_W, U_CW, 0.0, Z_EAVE1,
                        [(-16.60, -14.20, 0.85, 2.35, False, False, 2, 2),
                         (-11.80, -10.50, 0.85, 2.35, True, False, 2, 2)], "JJ_LapSiding", -1)
    # Taupe Lap-Siding Gable Tympanum immediately West of Stone Gable (seated flush below 4.65m roof!)
    _add_gable_tri_v(mb, -13.60, U_CW, V_WS, V_WS + TW, Z_EAVE1 + 0.005, 4.52, "JJ_LapSiding")
    # West Wall (U_W = -18.42, V = V_WS..V_WN = -4.82..4.90) w/ twin daylight Art Studio windows
    _add_punched_wall_u(mb, U_W, U_W + TW, V_WS + TW, V_WN - TW, 0.0, Z_EAVE1,
                        [(-2.40, -0.40, 0.85, 2.35, False, False, 2, 2), (1.20, 3.20, 0.85, 2.35, False, False, 2, 2)],
                        "JJ_LapSiding", -1)
    # West Wing North Step-In Wall (V_WN = 4.90, U = U_W..U_NW = -18.42..-13.91)
    mb.add_box(U_W, U_NW, V_WN - TW, V_WN, 0.0, Z_EAVE1, "JJ_LapSiding")
    # North Rear Wing (U = U_NW..U_NE = -13.91..-3.28, V = V_WN..V_NN = 4.90..9.60)
    mb.add_box(U_NW, U_NW + TW, V_WN + 0.005, V_NN - TW, 0.0, Z_EAVE1, "JJ_LapSiding")
    _add_punched_wall_v(mb, V_NN, V_NN - TW, U_NW, U_NE, 0.0, Z_EAVE1,
                        [(-11.80, -9.60, 0.90, 2.35, False, False, 2, 2), (-7.20, -5.00, 0.90, 2.35, False, False, 2, 2)],
                        "JJ_LapSiding", +1)
    mb.add_box(U_NE - TW, U_NE, V_CN + 0.005, V_NN - TW, 0.0, Z_EAVE1, "JJ_LapSiding")

    # =========================================================================
    # 4. SITE: LAWN, CURVED PARKING/DROP-OFF LOOP, NORTH FENCED GARDEN, FLAGPOLE, SIGNAGE & PURE-LEAF FOLIAGE!
    # =========================================================================
    # Site Lawn strictly within neighbor-safe parcel bounds (X > -106.5, Y < 2081.0 — zero neighbor overlap!)
    mb.add_box(-19.4, 21.8, -16.2, 6.80, -0.06, 0.0, "JJ_Lawn")
    mb.add_box(-15.2, 12.6, 6.805, 10.20, -0.06, 0.0, "JJ_Lawn")
    # Seamless Concrete Front Parking & Rounded SE Turnaround Bulb (ZERO coplanar overlap / ZERO black Z-fighting!)
    mb.add_box(-16.5, 14.5, -15.6, -9.80, 0.0, 0.06, "JJ_Concrete")
    # Seamless right-hand semicircular turnaround bulb flush against U=14.5 (center=(14.5, -12.70), R=2.90!)
    arc_pts = [(14.502, -15.60)] + [
        (14.502 + 2.90 * math.cos(a), -12.70 + 2.90 * math.sin(a))
        for a in (-math.pi*0.5 + math.pi * k / 16.0 for k in range(1, 16))
    ] + [(14.502, -9.80)]
    mb.add_poly([(u, v, 0.06) for u, v in arc_pts], "JJ_Concrete")
    mb.add_poly([(u, v, 0.0) for u, v in reversed(arc_pts)], "JJ_Concrete")
    for k in range(len(arc_pts) - 1):
        (u0, v0), (u1, v1) = arc_pts[k], arc_pts[k + 1]
        mb.add_quad((u0, v0, 0.0), (u1, v1, 0.0), (u1, v1, 0.06), (u0, v0, 0.06), "JJ_Concrete")
    mb.add_box(-1.20, 1.60, -9.79, V_CS - 0.01, 0.0, 0.06, "JJ_Concrete")  # Front porch walkway
    # North Therapeutic Sensory Garden Patio & Articulated Tan Vinyl Privacy Fence w/ Posts & Top Cap (sv_04, esri_z20!)
    mb.add_box(-3.20, 11.80, V_CN + 0.04, 9.55, 0.0, 0.06, "JJ_Concrete")
    mb.add_box(-3.20, 11.80, 9.45, 9.55, 0.065, 1.85, "JJ_VinylFence")      # North fence run
    mb.add_box(-3.20, 11.80, 9.44, 9.55, 1.855, 1.91, "JJ_WhiteTrim")       # North fence top rail cap (0 SAT w/ posts!)
    mb.add_box(11.70, 11.80, V_CN + 0.06, 9.44, 0.065, 1.85, "JJ_VinylFence") # East fence run
    mb.add_box(11.70, 11.80, V_CN + 0.06, 9.435, 1.855, 1.91, "JJ_WhiteTrim") # East fence top rail cap (0 SAT w/ posts!)
    for fp_u in (-3.12, -0.64, 1.84, 4.32, 6.80, 9.28, 11.74):
        mb.add_box(fp_u - 0.07, fp_u + 0.07, 9.555, 9.63, 0.065, 1.96, "JJ_WhiteTrim")  # North outer posts
    for fp_v in (6.80, 8.15):
        mb.add_box(11.805, 11.88, fp_v - 0.07, fp_v + 0.07, 0.065, 1.96, "JJ_WhiteTrim") # East outer posts
    # Raised cedar garden planter box + wooden garden bench inside North sensory patio!
    mb.add_box(1.20, 4.60, 7.60, 8.60, 0.065, 0.62, "JJ_OakWood")
    mb.add_box(1.30, 4.50, 7.70, 8.50, 0.622, 0.66, "JJ_Mulch")
    mb.add_box(6.20, 8.20, 7.80, 8.35, 0.44, 0.50, "JJ_OakWood")
    for bu in (6.40, 8.00): mb.add_box(bu - 0.05, bu + 0.05, 7.85, 8.30, 0.065, 0.435, "JJ_DarkBronze")
    # NE Lawn Silver American Flagpole shifted NE clear of North windows (U=16.6, V=6.55 -> NeighborClear!) w/ 50-Star US Flag!
    mb.add_cyl(16.6, 6.55, 0.048, 0.0, 6.20, "JJ_Chrome", segs=12)
    mb.add_cyl(16.6, 6.55, 0.08, 6.20, 6.34, "JJ_Brass", segs=12)
    mb.add_quad((16.66, 6.54, 5.26), (18.14, 6.54, 5.26), (18.14, 6.54, 6.10), (16.66, 6.54, 6.10), "JJ_Tex_USFlag",
                uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    mb.add_quad((18.14, 6.56, 5.26), (16.66, 6.56, 5.26), (16.66, 6.56, 6.10), (18.14, 6.56, 6.10), "JJ_Tex_USFlag",
                uvs=[(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)])
    # SE Corner Signage: Black twin-post "600 LINDBERG RD" + Cream/Green "Joyful Journey" Monument Sign (sv_05!)
    # 1. "600" Address Sign at (U=19.8, V=-12.8)
    for pu in (19.35, 20.25): mb.add_cyl(pu, -12.8, 0.032, 0.0, 1.85, "JJ_DarkBronze", segs=8)
    mb.add_box(19.32, 20.28, -12.84, -12.76, 1.25, 1.80, "JJ_WhiteTrim")
    mb.add_quad((19.34, -12.845, 1.27), (20.26, -12.845, 1.27), (20.26, -12.845, 1.78), (19.34, -12.845, 1.78), "JJ_Tex_Addr600")
    # 2. "Joyful Journey Adult Day Service" Vertical Welcome Sign at (U=21.2, V=-13.8)
    for pu in (20.75, 21.65): mb.add_cyl(pu, -13.8, 0.036, 0.0, 1.95, "JJ_DarkBronze", segs=8)
    mb.add_box(20.72, 21.68, -13.85, -13.75, 0.65, 1.92, "JJ_WhiteTrim")
    mb.add_quad((20.74, -13.855, 0.67), (21.66, -13.855, 0.67), (21.66, -13.855, 1.90), (20.74, -13.855, 1.90), "JJ_Tex_Monument")
    # Foundation Boxwood Shrubs, 3 SW Conical Arborvitaes (sv_03!) & Lush Pure-Leaf Deciduous Trees (sv_01, sv_02, sv_05!)
    for idx, (su, sv, sr, sh) in enumerate([
        (-8.6, -6.2, 0.65, 0.92), (-1.4, -9.2, 0.52, 0.85), (10.5, -7.2, 0.55, 0.72),
        (13.5, -7.2, 0.55, 0.72), (16.5, -7.2, 0.55, 0.72), (18.8, -5.0, 0.55, 0.76),
        (18.8, -1.8, 0.58, 0.82), (4.5, -15.9, 0.48, 0.62), (7.5, -15.9, 0.48, 0.62), (10.5, -15.9, 0.48, 0.62),
    ], 1):
        add_boxwood_shrub(mb, su, sv, 0.0, rad=sr, h=sh, seed=idx * 5)
    for idx, (au, av, ah) in enumerate([(-19.5, -7.2, 4.1), (-18.0, -7.6, 4.4), (-16.5, -7.4, 3.9)], 1):
        add_arborvitae(mb, au, av, 0.0, h=ah, rad=0.78, seed=idx * 11)
    for idx, (tu, tv, th, tr) in enumerate([
        (11.8, -8.8, 6.2, 2.3), (19.6, -8.6, 6.4, 2.4), (-14.2, -10.4, 5.8, 2.1), (20.4, 3.5, 6.0, 2.2),
    ], 1):
        add_organic_tree(mb, tu, tv, 0.0, height=th, crown_r=tr, seed=idx * 13)


def build_roofs_and_cupola(mb_roof):
    """Build ALL weathered brown-gray hipped & gabled roofs, white wall-dormers & signature white rooftop cupola (sv_01/02/05!)."""
    # 1. East 2-Story Hipped Roof (U=9.45..17.98, V=-6.40..5.85, eave=5.95 -> peak=7.95m!)
    _add_hip_roof(mb_roof, U_CE, U_E, V_ES, V_CN, Z_EAVE2 + 0.01, Z_PEAK2, ov=0.45)
    # South 2F White Gable Wall-Dormer w/ Crisp White Raking Fascia & Square Louvered Attic Vent (sv_05!)
    _add_gable_tri_v(mb_roof, 12.60, 14.80, V_ES - 0.35, V_ES + 0.15, Z_EAVE2 + 0.02, Z_EAVE2 + 1.02, "JJ_WhiteTrim")
    _add_gable_roof_v(mb_roof, 12.50, 14.90, V_ES - 0.40, V_ES + 0.85, Z_EAVE2 + 0.02, Z_EAVE2 + 1.10, ov=0.14)
    mb_roof.add_box(13.45, 13.95, V_ES - 0.39, V_ES - 0.355, Z_EAVE2 + 0.16, Z_EAVE2 + 0.62, "JJ_WhiteTrim")
    for dl_i in range(4):
        dz = Z_EAVE2 + 0.21 + dl_i * 0.10
        mb_roof.add_box(13.50, 13.90, V_ES - 0.405, V_ES - 0.392, dz, dz + 0.04, "JJ_DarkBronze")
    # East 2F White Gable Wall-Dormer facing Salisbury St w/ Crisp White Raking Fascia & Square Louver Vent (sv_02, sv_04!)
    vm_e = -0.30
    ze_d = Z_EAVE2 + 0.02
    zp_d = Z_EAVE2 + 1.08
    mb_roof.add_poly([(U_E + 0.36, vm_e - 1.05, ze_d), (U_E + 0.36, vm_e + 1.05, ze_d), (U_E + 0.36, vm_e, zp_d - 0.05)], "JJ_WhiteTrim")
    # Crisp white raking fascia trim framing East dormer gable V (replaces dark edge outline!)
    mb_roof.add_quad((U_E + 0.44, vm_e - 1.15, ze_d - 0.09), (U_E + 0.44, vm_e, zp_d - 0.09),
                     (U_E + 0.44, vm_e, zp_d + 0.01), (U_E + 0.44, vm_e - 1.15, ze_d + 0.01), "JJ_WhiteTrim")
    mb_roof.add_quad((U_E + 0.44, vm_e, zp_d - 0.09), (U_E + 0.44, vm_e + 1.15, ze_d - 0.09),
                     (U_E + 0.44, vm_e + 1.15, ze_d + 0.01), (U_E + 0.44, vm_e, zp_d + 0.01), "JJ_WhiteTrim")
    mb_roof.add_quad((U_E + 0.44, vm_e - 1.15, ze_d + 0.01), (U_E - 0.80, vm_e - 1.15, ze_d + 0.01),
                     (U_E - 0.80, vm_e, zp_d + 0.01), (U_E + 0.44, vm_e, zp_d + 0.01), "JJ_Shingles")
    mb_roof.add_quad((U_E - 0.80, vm_e + 1.15, ze_d + 0.01), (U_E + 0.44, vm_e + 1.15, ze_d + 0.01),
                     (U_E + 0.44, vm_e, zp_d + 0.01), (U_E - 0.80, vm_e, zp_d + 0.01), "JJ_Shingles")
    # Centered white square louvered attic vent on East 2F wall-dormer (sv_02!)
    mb_roof.add_box(U_E + 0.365, U_E + 0.40, vm_e - 0.24, vm_e + 0.24, ze_d + 0.14, ze_d + 0.58, "JJ_WhiteTrim")
    for dl_i in range(4):
        dz = ze_d + 0.19 + dl_i * 0.095
        mb_roof.add_box(U_E + 0.402, U_E + 0.415, vm_e - 0.19, vm_e + 0.19, dz, dz + 0.038, "JJ_DarkBronze")

    # 2. Center 1-Story Main Hipped Roof (U=-7.92..9.45, V=-8.75..5.85, eave=3.10 -> ridge=5.55m!)
    _add_hip_roof(mb_roof, U_CW, U_CE, V_CS, V_CN, Z_EAVE1 + 0.01, 5.55, ov=0.40)
    # Projecting Stone Front Gable Roof seated cleanly inside main hip roof (peak=4.78m, vb=-3.60 -> ZERO back poke!)
    _add_gable_roof_v(mb_roof, U_CW, -1.20, V_CS, -3.60, Z_EAVE1 + 0.02, 4.78, ov=0.32)
    # Recessed Front Entrance Porch Dormer Gable w/ White Louvered Square Attic Vent (U=0.10..2.80, sv_01!)
    mb_roof.add_box(0.25, 2.65, V_CS + 0.05, V_CS + 0.35, Z_EAVE1 + 0.02, Z_EAVE1 + 1.05, "JJ_LapSiding")
    mb_roof.add_box(1.12, 1.78, V_CS + 0.01, V_CS + 0.048, Z_EAVE1 + 0.25, Z_EAVE1 + 0.88, "JJ_WhiteTrim")
    for lv_i in range(5):
        lz = Z_EAVE1 + 0.32 + lv_i * 0.11
        mb_roof.add_box(1.19, 1.71, V_CS + 0.001, V_CS + 0.009, lz, lz + 0.04, "JJ_DarkBronze")
    _add_gable_tri_v(mb_roof, 0.25, 2.65, V_CS + 0.05, V_CS + 0.35, Z_EAVE1 + 1.052, Z_EAVE1 + 1.65, "JJ_LapSiding")
    _add_gable_roof_v(mb_roof, 0.20, 2.70, V_CS - 0.10, -4.10, Z_EAVE1 + 1.05, Z_EAVE1 + 1.72, ov=0.22)

    # 3. SIGNATURE WHITE SQUARE ROOFTOP CUPOLA w/ Concave Dark Bronze Bell Roof & Spire Finial (sv_01, sv_05!)
    cu, cv, zc = 1.45, -1.45, 5.45
    mb_roof.add_box(cu - 0.66, cu + 0.66, cv - 0.66, cv + 0.66, zc, zc + 0.38, "JJ_WhiteTrim")         # Base plinth
    mb_roof.add_box(cu - 0.56, cu + 0.56, cv - 0.56, cv + 0.56, zc + 0.382, zc + 1.18, "JJ_WhiteTrim") # Louvered turret
    # Recessed dark louvered openings + horizontal white louver slats on all 4 cupola faces
    for side in (-0.565, 0.565):
        mb_roof.add_box(cu - 0.36, cu + 0.36, cv + side - 0.01, cv + side + 0.01, zc + 0.50, zc + 1.04, "JJ_DarkBronze")
        mb_roof.add_box(cu + side - 0.01, cu + side + 0.01, cv - 0.36, cv + 0.36, zc + 0.50, zc + 1.04, "JJ_DarkBronze")
        sgn = -1.0 if side < 0 else 1.0
        for cl_i in range(4):
            cz_l = zc + 0.57 + cl_i * 0.12
            v_lo, v_hi = min(cv + side + sgn * 0.011, cv + side + sgn * 0.024), max(cv + side + sgn * 0.011, cv + side + sgn * 0.024)
            u_lo, u_hi = min(cu + side + sgn * 0.011, cu + side + sgn * 0.024), max(cu + side + sgn * 0.011, cu + side + sgn * 0.024)
            mb_roof.add_box(cu - 0.34, cu + 0.34, v_lo, v_hi, cz_l, cz_l + 0.036, "JJ_WhiteTrim")
            mb_roof.add_box(u_lo, u_hi, cv - 0.34, cv + 0.34, cz_l, cz_l + 0.036, "JJ_WhiteTrim")
    mb_roof.add_box(cu - 0.68, cu + 0.68, cv - 0.68, cv + 0.68, zc + 1.182, zc + 1.28, "JJ_WhiteTrim") # Cornice cap
    # Concave dark bronze bell-curve pagoda roof + spire finial rising to Z = 7.75m!
    mb_roof.add_lathe(cu, cv, [
        (zc + 1.282, 0.78), (zc + 1.45, 0.52), (zc + 1.68, 0.30), (zc + 1.95, 0.12), (zc + 2.15, 0.04), (zc + 2.48, 0.012)
    ], "JJ_DarkBronze", segs=8)

    # 4. West 1-Story Hipped Wing Roof (U_W..U_CW, V_WS..V_WN) + Taupe Front Gable Roof (seated flush inside hip!) + North Rear Wing Roof!
    _add_hip_roof(mb_roof, U_W, U_CW + 0.4, V_WS, V_WN, Z_EAVE1 + 0.01, 5.15, ov=0.40)
    _add_gable_roof_v(mb_roof, -13.60, U_CW, V_WS, -1.20, Z_EAVE1 + 0.02, 4.65, ov=0.28)
    _add_hip_roof(mb_roof, U_NW, U_NE, V_WN - 0.4, V_NN, Z_EAVE1 + 0.01, 4.75, ov=0.38)
