"""Ground-truth 1:1 exterior shell, curved barrel-vault standing-seam roofs, 24-bay clerestory, NE pad & site for NWCP."""
import math
from nwcp_core import (
    X_W, X_E, X_N, Y_S, Y_M, Y_N,
    z_south_roof, z_north_roof,
    add_organic_tree, add_framed_sign, add_beveled_box,
)

# Exact window & door opening coordinates (shared by exterior shell & interior CMU liners -> 0 blocked glazing!)
TW = 0.26  # Exterior brick shell thickness (interior CMU liner starts strictly inside at TW + 0.01)

SOUTH_WINS = [(-14.20, -7.40, 1.20, 5.80, 6, 5), (9.20, 16.00, 1.20, 5.80, 6, 5)]
SOUTH_OVERHEAD = (-4.20, 0.40, 0.02, 4.65)  # Brown sectional roll-up truck door
WEST_HIGH_WINS = [
    (-15.40, -11.80, 1.20, 5.80, 4, 5),
    (-7.80,  -4.20,  1.20, 5.80, 4, 5),
    (-0.60,   3.00,  1.20, 5.80, 4, 5),
]
WEST_NORTH_WIN = (11.60, 15.20, 1.20, 3.70, 4, 3)  # Control room square window (sv_06/09)
NW_DOOR_Y = (18.90, 20.00)  # Recessed NW staff entrance door on West wall (sv_06/09)
NW_RECESS_X = -15.20        # Recessed entry pocket X
NW_RECESS_Y = 18.20         # Recessed entry pocket South wall Y
CLERESTORY = (-16.10, 19.60, 7.25, 10.15, 24, 2)  # Full-width 24-bay North Clerestory (sv_06/09/10)


def _add_window_assembly(mb, axis, wall_out, wall_in, sa, sb, za, zb, nx, nz, glass_out_dir):
    """Punched multi-pane silver-mullioned industrial curtain wall + limestone lintel & per-cell glass (0 SAT, 0 blocked glazing!)."""
    if axis == "y":
        y0, y1 = min(wall_out, wall_in), max(wall_out, wall_in)
        yo = wall_out + (0.045 if glass_out_dir > 0 else -0.045)
        # Main lintel strictly inside opening width + proud outer limestone trim clear of brick piers (0 SAT!)
        mb.add_box(sa + 0.002, sb - 0.002, y0, y1, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        if glass_out_dir < 0:
            mb.add_box(sa - 0.14, sb + 0.14, yo, y0 - 0.002, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        else:
            mb.add_box(sa - 0.14, sb + 0.14, y1 + 0.002, yo, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        # Full-depth anodized aluminum jamb/head/sill casing (completely shields exterior brick returns from indoors — 0 raw brick jambs!)
        f = 0.055
        yc = 0.5 * (y0 + y1)
        mb.add_box(sa + 0.002, sa + f, y0, y1, za, zb, "NWCP_AlumFrame")
        mb.add_box(sb - f, sb - 0.002, y0, y1, za, zb, "NWCP_AlumFrame")
        mb.add_box(sa + f + 0.002, sb - f - 0.002, y0, y1, za, za + f, "NWCP_AlumFrame")
        mb.add_box(sa + f + 0.002, sb - f - 0.002, y0, y1, zb - f, zb, "NWCP_AlumFrame")
        # Vertical & horizontal muntin bars staggered strictly in depth (0 SAT!)
        iw, ih = (sb - sa - 2 * f) / nx, (zb - za - 2 * f) / nz
        for i in range(1, nx):
            xm = sa + f + i * iw
            mb.add_box(xm - 0.020, xm + 0.020, yc - 0.052, yc - 0.004, za + f + 0.004, zb - f - 0.004, "NWCP_AlumFrame")
        for j in range(1, nz):
            zm = za + f + j * ih
            mb.add_box(sa + f + 0.004, sb - f - 0.004, yc + 0.004, yc + 0.048, zm - 0.018, zm + 0.018, "NWCP_AlumFrame")
        # Individual per-cell single-sheet glazing panes strictly clear of all muntins (0 blocked glazing outward & inward!)
        yg = yc + (0.064 if glass_out_dir > 0 else -0.064)
        for i in range(nx):
            xa0, xa1 = sa + f + i * iw + 0.024, sa + f + (i + 1) * iw - 0.024
            for j in range(nz):
                za0, za1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
                if glass_out_dir > 0:
                    mb.add_quad((xa1, yg, za0), (xa0, yg, za0), (xa0, yg, za1), (xa1, yg, za1), "NWCP_Glass")
                else:
                    mb.add_quad((xa0, yg, za0), (xa1, yg, za0), (xa1, yg, za1), (xa0, yg, za1), "NWCP_Glass")
    else:  # axis == "x" (East/West walls)
        x0, x1 = min(wall_out, wall_in), max(wall_out, wall_in)
        xo = wall_out + (0.045 if glass_out_dir > 0 else -0.045)
        mb.add_box(x0, x1, sa + 0.002, sb - 0.002, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        if glass_out_dir < 0:
            mb.add_box(xo, x0 - 0.002, sa - 0.14, sb + 0.14, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        else:
            mb.add_box(x1 + 0.002, xo, sa - 0.14, sb + 0.14, zb + 0.004, zb + 0.336, "NWCP_Limestone")
        f = 0.055
        xc = 0.5 * (x0 + x1)
        mb.add_box(x0, x1, sa + 0.002, sa + f, za, zb, "NWCP_AlumFrame")
        mb.add_box(x0, x1, sb - f, sb - 0.002, za, zb, "NWCP_AlumFrame")
        mb.add_box(x0, x1, sa + f + 0.002, sb - f - 0.002, za, za + f, "NWCP_AlumFrame")
        mb.add_box(x0, x1, sa + f + 0.002, sb - f - 0.002, zb - f, zb, "NWCP_AlumFrame")
        iw, ih = (sb - sa - 2 * f) / nx, (zb - za - 2 * f) / nz
        for i in range(1, nx):
            ym = sa + f + i * iw
            mb.add_box(xc - 0.052, xc - 0.004, ym - 0.020, ym + 0.020, za + f + 0.004, zb - f - 0.004, "NWCP_AlumFrame")
        for j in range(1, nz):
            zm = za + f + j * ih
            mb.add_box(xc + 0.004, xc + 0.048, sa + f + 0.004, sb - f - 0.004, zm - 0.018, zm + 0.018, "NWCP_AlumFrame")
        xg = xc + (0.064 if glass_out_dir > 0 else -0.064)
        for i in range(nx):
            ya0, ya1 = sa + f + i * iw + 0.024, sa + f + (i + 1) * iw - 0.024
            for j in range(nz):
                za0, za1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
                if glass_out_dir > 0:
                    mb.add_quad((xg, ya0, za0), (xg, ya1, za0), (xg, ya1, za1), (xg, ya0, za1), "NWCP_Glass")
                else:
                    mb.add_quad((xg, ya1, za0), (xg, ya0, za0), (xg, ya0, za1), (xg, ya1, za1), "NWCP_Glass")


def _add_curved_brick_wall_x(mb, x0, x1, y_a, y_b, z_fn, z_bot, segs=16, mat="NWCP_Brick", z_off=-0.12):
    """Curved-top brick gable/end wall strip following z_fn(y) + z_off smoothly (0 SAT!)."""
    dy = (y_b - y_a) / segs
    for i in range(segs):
        ya = y_a + i * dy
        yb = y_a + (i + 1) * dy
        za = z_fn(ya) + z_off
        zb = z_fn(yb) + z_off
        if za <= z_bot + 0.02 and zb <= z_bot + 0.02:
            continue
        p = [
            (x0, ya, z_bot), (x1, ya, z_bot), (x1, yb, z_bot), (x0, yb, z_bot),
            (x0, ya, za),    (x1, ya, za),    (x1, yb, zb),    (x0, yb, zb),
        ]
        # 6 clean outward faces of the trapezoidal prism segment
        mb.add_quad(p[0], p[3], p[2], p[1], mat)  # bottom
        mb.add_quad(p[4], p[5], p[6], p[7], mat)  # sloped top
        mb.add_quad(p[3], p[0], p[4], p[7], mat)  # -X
        mb.add_quad(p[1], p[2], p[6], p[5], mat)  # +X
        if i == 0:
            mb.add_quad(p[0], p[1], p[5], p[4], mat)  # -Y cap
        if i == segs - 1:
            mb.add_quad(p[2], p[3], p[7], p[6], mat)  # +Y cap


def build_exterior_shell(mb):
    """Build all exterior Purdue red brick walls, limestone belt courses, punched windows, doors, NE pad & site."""
    y_s_in = Y_S + TW
    x_w_in = X_W + TW
    x_e_in = X_E - TW
    x_n_in = X_N - TW
    y_n_in = Y_N - TW
    y_m_s = Y_M - TW  # South face of Y_M step wall

    # 1. SOUTH FACADE (3rd Street, Y = Y_S .. y_s_in, X = X_W .. X_E, Z = 0.0 .. 7.33m)
    z_se = z_south_roof(Y_S) - 0.12  # 7.33 m
    # Lower brick plinth & limestone belt course split cleanly around overhead door (-4.20..+0.40)
    od_a, od_b, od_z0, od_z1 = SOUTH_OVERHEAD
    for xa, xb in [(X_W, od_a), (od_b, X_E)]:
        mb.add_box(xa, xb, Y_S, y_s_in, 0.0, 1.05, "NWCP_Brick")
        mb.add_box(xa - (0.04 if xa == X_W else 0.0), xb + (0.04 if xb == X_E else 0.0),
                   Y_S - 0.05, y_s_in, 1.05, 1.20, "NWCP_Limestone")
    # Middle brick piers between punched South windows (-14.2..-7.4), overhead door (-4.2..0.4), & SE window (9.2..16.0)
    for xa, xb in [(X_W, -14.20), (-7.40, od_a), (od_b, 9.20), (16.00, X_E)]:
        mb.add_box(xa, xb, Y_S, y_s_in, 1.20, 6.45, "NWCP_Brick")
    # Brick panel above overhead door (4.65..6.45) + soldier header lintel
    mb.add_box(od_a, od_b, Y_S, y_s_in, od_z1, 4.95, "NWCP_BrickSoldier")
    mb.add_box(od_a, od_b, Y_S, y_s_in, 4.95, 6.45, "NWCP_Brick")
    # Brick spandrels above South windows (6.14..6.45, strictly above 0.34m limestone lintel at 5.80..6.14!)
    for (wa, wb, za, zb, nx, nz) in SOUTH_WINS:
        mb.add_box(wa, wb, Y_S, y_s_in, zb + 0.34, 6.45, "NWCP_Brick")
        _add_window_assembly(mb, "y", Y_S, y_s_in, wa, wb, za, zb, nx, nz, -1)
    # Continuous upper vertical soldier-course brick frieze across entire South facade (6.45..7.33m, sv_01/04!)
    mb.add_box(X_W, X_E, Y_S, y_s_in, 6.45, z_se, "NWCP_BrickSoldier")
    # Recessed warm-brown sectional overhead truck door + cream concrete jambs + twin cream steel bollards + wall-pack light (sv_01!)
    mb.add_box(od_a + 0.005, od_a + 0.14, Y_S - 0.02, y_s_in, 0.0, od_z1, "NWCP_Limestone")
    mb.add_box(od_b - 0.14, od_b - 0.005, Y_S - 0.02, y_s_in, 0.0, od_z1, "NWCP_Limestone")
    # 6 crisp horizontal sectional brown steel door panels recessed cleanly inside opening
    for k in range(6):
        zp0 = 0.02 + k * ((od_z1 - 0.04) / 6.0)
        zp1 = zp0 + ((od_z1 - 0.04) / 6.0) - 0.018
        mb.add_box(od_a + 0.15, od_b - 0.15, Y_S + 0.14, Y_S + 0.23, zp0, zp1, "NWCP_BrownDoor")
    # Small white specification/warning placard on panel 3 (visible in sv_01!)
    mb.add_box(-2.22, -1.58, Y_S + 0.125, Y_S + 0.138, 1.72, 2.15, "NWCP_SteelWhite")
    # Twin cream steel protective pipe bollards flanking overhead door driveway (sv_01!)
    for bx in (od_a - 0.18, od_b + 0.18):
        mb.add_cyl(bx, Y_S - 0.24, 0.085, 0.0, 1.12, "NWCP_Limestone", segs=12)
        mb.add_cyl(bx, Y_S - 0.24, 0.092, 1.12, 1.16, "NWCP_SafetyYellow", segs=12)
    # Bronze wall-pack light fixture & vertical conduit on brick wall right of overhead door (sv_01!)
    mb.add_box(4.00, 4.38, Y_S - 0.18, Y_S - 0.005, 3.65, 3.85, "NWCP_RoofFascia")
    mb.add_cyl(4.19, Y_S - 0.04, 0.018, 1.20, 3.64, "NWCP_RoofFascia", segs=8)

    # 2. WEST FACADE — SOUTH HIGH BAY (McCormick Rd, X = X_W .. x_w_in, Y = y_s_in .. Y_M)
    mb.add_box(X_W, x_w_in, y_s_in, Y_M, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(X_W - 0.05, x_w_in, y_s_in, Y_M, 1.05, 1.20, "NWCP_Limestone")
    # Brick piers between 3 tall 4x5 industrial windows (-15.4..-11.8, -7.8..-4.2, -0.6..3.0)
    w_spans = [(y_s_in, -15.40), (-11.80, -7.80), (-4.20, -0.60), (3.00, Y_M)]
    for ya, yb in w_spans:
        mb.add_box(X_W, x_w_in, ya, yb, 1.20, 6.45, "NWCP_Brick")
    for (wa, wb, za, zb, nx, nz) in WEST_HIGH_WINS:
        mb.add_box(X_W, x_w_in, wa, wb, zb + 0.34, 6.45, "NWCP_Brick")
        _add_window_assembly(mb, "x", X_W, x_w_in, wa, wb, za, zb, nx, nz, -1)
    # Curved-top West brick gable above Z=6.45 rising smoothly to z_south_roof(y) - 0.12 (sv_04, sv_09!)
    mb.add_box(X_W, x_w_in, y_s_in, Y_M, 6.45, 7.15, "NWCP_BrickSoldier")
    _add_curved_brick_wall_x(mb, X_W, x_w_in, y_s_in, Y_M, z_south_roof, 7.15, segs=18, mat="NWCP_Brick", z_off=-0.12)

    # 3. EAST FACADE — SOUTH HIGH BAY (X = x_e_in .. X_E, Y = y_s_in .. Y_M, clean curved brick gable sv_05!)
    mb.add_box(x_e_in, X_E, y_s_in, Y_M, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(x_e_in, X_E + 0.05, y_s_in, Y_M, 1.05, 1.20, "NWCP_Limestone")
    mb.add_box(x_e_in, X_E, y_s_in, Y_M, 1.20, 6.45, "NWCP_Brick")
    mb.add_box(x_e_in, X_E, y_s_in, Y_M, 6.45, 7.15, "NWCP_BrickSoldier")
    _add_curved_brick_wall_x(mb, x_e_in, X_E, y_s_in, Y_M, z_south_roof, 7.15, segs=18, mat="NWCP_Brick", z_off=-0.12)
    # High dark-bronze louver near NE corner of South High Bay East wall (visible in sv_05!)
    mb.add_box(X_E + 0.005, X_E + 0.08, 2.30, 3.20, 8.20, 9.20, "NWCP_RoofFascia")

    # 4. NORTH CLERESTORY STEP WALL AT Y = Y_M (South High Bay North face, Z = 0..10.68m!)
    # East portion above NE outdoor pad (X = X_N .. x_e_in): full brick from 0.0..7.25m + limestone belt course!
    mb.add_box(X_N, x_e_in, y_m_s, Y_M, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(X_N + 0.055, x_e_in, y_m_s, Y_M + 0.05, 1.05, 1.20, "NWCP_Limestone")
    mb.add_box(X_N, x_e_in, y_m_s, Y_M, 1.20, 7.25, "NWCP_Brick")
    # Center-West portion above North Lower Curved Roof (X = x_w_in .. X_N): solid structural beam wall Z = 6.65..7.25m
    mb.add_box(x_w_in, X_N, y_m_s, Y_M, 6.65, 7.25, "NWCP_RoofFascia")
    # Full-width 24-bay x 2-row North Clerestory Window Ribbon (X = -16.10..19.60, Z = 7.25..10.15, sv_06/09/10!)
    ca, cb, cz0, cz1, cnx, cnz = CLERESTORY
    mb.add_box(x_w_in, ca, y_m_s, Y_M, cz0, z_south_roof(Y_M) - 0.12, "NWCP_Brick")
    mb.add_box(cb, x_e_in, y_m_s, Y_M, cz0, z_south_roof(Y_M) - 0.12, "NWCP_Brick")
    mb.add_box(ca, cb, y_m_s, Y_M, cz1, z_south_roof(Y_M) - 0.12, "NWCP_RoofFascia")
    # Custom clerestory mullion + per-cell glass grid (staggered muntins -> 0 SAT, 0 blocked glazing!)
    yc = 0.5 * (y_m_s + Y_M)
    f = 0.05
    mb.add_box(ca, ca + f, yc - 0.06, yc + 0.06, cz0, cz1, "NWCP_AlumFrame")
    mb.add_box(cb - f, cb, yc - 0.06, yc + 0.06, cz0, cz1, "NWCP_AlumFrame")
    mb.add_box(ca + f + 0.002, cb - f - 0.002, yc - 0.06, yc + 0.06, cz0, cz0 + f, "NWCP_AlumFrame")
    mb.add_box(ca + f + 0.002, cb - f - 0.002, yc - 0.06, yc + 0.06, cz1 - f, cz1, "NWCP_AlumFrame")
    iw = (cb - ca - 2 * f) / cnx
    ih = (cz1 - cz0 - 2 * f) / cnz
    for i in range(1, cnx):
        xm = ca + f + i * iw
        mb.add_box(xm - 0.020, xm + 0.020, yc - 0.052, yc - 0.004, cz0 + f + 0.004, cz1 - f - 0.004, "NWCP_AlumFrame")
    zm = 0.5 * (cz0 + cz1)
    mb.add_box(ca + f + 0.004, cb - f - 0.004, yc + 0.004, yc + 0.046, zm - 0.020, zm + 0.020, "NWCP_AlumFrame")
    yg = yc + 0.064
    for i in range(cnx):
        xa0, xa1 = ca + f + i * iw + 0.024, ca + f + (i + 1) * iw - 0.024
        for j in range(cnz):
            za0, za1 = cz0 + f + j * ih + 0.024, cz0 + f + (j + 1) * ih - 0.024
            mb.add_quad((xa1, yg, za0), (xa0, yg, za0), (xa0, yg, za1), (xa1, yg, za1), "NWCP_Glass")

    # 5. NORTH LOWER CURVED WING (X = X_W .. X_N, Y = Y_M .. Y_N, curved arch roof 6.95m -> 4.65m!)
    # West Wall (Y = Y_M .. NW_RECESS_Y = 18.20): curved-top brick wall w/ 4x3 Control Room window (11.60..15.20, sv_06/09!)
    mb.add_box(X_W, x_w_in, Y_M, NW_RECESS_Y, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(X_W - 0.05, x_w_in, Y_M, NW_RECESS_Y, 1.05, 1.20, "NWCP_Limestone")
    wa, wb, za, zb, nx, nz = WEST_NORTH_WIN
    mb.add_box(X_W, x_w_in, Y_M, wa, 1.20, 4.04, "NWCP_Brick")
    mb.add_box(X_W, x_w_in, wb, NW_RECESS_Y, 1.20, 4.04, "NWCP_Brick")
    _add_window_assembly(mb, "x", X_W, x_w_in, wa, wb, za, zb, nx, nz, -1)
    _add_curved_brick_wall_x(mb, X_W, x_w_in, Y_M, NW_RECESS_Y, z_north_roof, 4.04, segs=12, mat="NWCP_Brick", z_off=-0.12)
    # Recessed NW Staff Entrance Pocket (X = X_W .. NW_RECESS_X, Y = NW_RECESS_Y .. Y_N, sv_06/09!)
    mb.add_box(x_w_in, NW_RECESS_X, NW_RECESS_Y, NW_RECESS_Y + TW, 0.0, 3.45, "NWCP_Brick")
    mb.add_box(NW_RECESS_X, NW_RECESS_X + TW, NW_RECESS_Y, y_n_in, 0.0, 3.45, "NWCP_Brick")
    # Recessed entry pocket soffit + exposed white triangular steel roof-truss bracing visible in sv_06!
    mb.add_box(X_W, NW_RECESS_X + TW, NW_RECESS_Y, y_n_in, 3.455, 3.60, "NWCP_RoofFascia")
    for k in range(3):
        yt0 = NW_RECESS_Y + 0.15 + k * 0.95
        yt1 = yt0 + 0.85
        zt0 = z_north_roof(yt0) - 0.16
        mb.add_cyl(X_W + 0.14, yt0, 0.045, 3.61, max(3.68, zt0), "NWCP_SteelWhite", segs=8)
        mb.add_quad((X_W + 0.10, yt0, 3.63), (X_W + 0.10, yt1, max(3.68, z_north_roof(yt1) - 0.16)),
                    (X_W + 0.10, yt1, max(3.75, z_north_roof(yt1) - 0.09)), (X_W + 0.10, yt0, 3.70), "NWCP_SteelWhite")
    # Warm tan commercial staff door + vision lite + door plaque inside NW recess (sv_06!)
    da, db = NW_DOOR_Y
    mb.add_box(NW_RECESS_X - 0.055, NW_RECESS_X - 0.005, da, db, 0.065, 2.24, "NWCP_TanDoor")
    mb.add_box(NW_RECESS_X - 0.075, NW_RECESS_X - 0.058, da + 0.24, db - 0.24, 1.32, 1.98, "NWCP_DarkSteel")
    mb.add_box(NW_RECESS_X - 0.080, NW_RECESS_X - 0.058, da + 0.08, da + 0.14, 0.96, 1.14, "NWCP_Chrome")
    add_framed_sign(mb, "-x", NW_RECESS_X, 0.5 * (da + db), 2.66, 0.90, 0.56, "NWCP_Tex_DoorSign", "NWCP_DarkSteel", depth=0.025)
    # East Wall of North Wing (X = x_n_in .. X_N, Y = Y_M .. Y_N, facing NE outdoor pad)
    mb.add_box(x_n_in, X_N, Y_M, Y_N, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(x_n_in, X_N + 0.05, Y_M, Y_N, 1.05, 1.20, "NWCP_Limestone")
    mb.add_box(x_n_in, X_N, Y_M, Y_N, 1.20, 4.45, "NWCP_Brick")
    _add_curved_brick_wall_x(mb, x_n_in, X_N, Y_M, Y_N, z_north_roof, 4.45, segs=12, mat="NWCP_Brick", z_off=-0.12)
    # Steel maintenance double door on East wall of North Wing opening onto NE equipment pad
    mb.add_box(X_N + 0.055, X_N + 0.105, 15.80, 17.80, 0.125, 2.32, "NWCP_CabinetGray")
    mb.add_box(X_N + 0.108, X_N + 0.128, 16.78, 16.82, 0.125, 2.32, "NWCP_DarkSteel")
    # North Wall of North Wing (Y = y_n_in .. Y_N, X = NW_RECESS_X .. X_N, Z = 0..4.53m)
    z_ne = z_north_roof(Y_N) - 0.12
    mb.add_box(NW_RECESS_X, x_n_in, y_n_in, Y_N, 0.0, 1.05, "NWCP_Brick")
    mb.add_box(NW_RECESS_X, x_n_in, y_n_in, Y_N + 0.05, 1.05, 1.20, "NWCP_Limestone")
    mb.add_box(NW_RECESS_X, x_n_in, y_n_in, Y_N, 1.20, z_ne, "NWCP_Brick")

    # 6. NE OUTDOOR EQUIPMENT NOTCH PAD (X = X_N .. X_E, Y = Y_M .. Y_N, visible in esri_z20 & NDHM!)
    mb.add_box(X_N + 0.06, X_E + 2.8, Y_M + 0.06, Y_N + 0.6, 0.0, 0.12, "NWCP_Concrete")
    # Twin industrial outdoor auxiliary condenser/heat-exchanger pump skids w/ fans & insulated headers
    for sy in (8.2, 13.8):
        add_beveled_box(mb, 12.2, 18.8, sy - 2.1, sy + 2.1, 0.12, 0.34, 0.04, "NWCP_Concrete")
        mb.add_box(12.5, 18.5, sy - 1.8, sy + 1.8, 0.34, 2.95, "NWCP_CabinetGray")
        mb.add_box(12.42, 18.58, sy - 1.88, sy + 1.88, 2.95, 3.12, "NWCP_RoofFascia")
        # 2 rooftop condenser fan shrouds per skid
        for fx in (14.2, 16.8):
            mb.add_cyl(fx, sy, 0.92, 3.12, 3.65, "NWCP_GalvSteel", segs=14)
            mb.add_cyl(fx, sy, 0.78, 3.65, 3.68, "NWCP_DarkSteel", segs=14)
        # Insulated blue & green chilled/condenser pipe risers running into North Wing East brick wall!
        mb.add_cyl(X_N + 0.06, 12.48, 0.16, sy - 0.65, 1.65, "NWCP_PipeCHWS", segs=12, axis="x")
        mb.add_cyl(X_N + 0.06, 12.48, 0.16, sy + 0.65, 1.65, "NWCP_PipeCondGreen", segs=12, axis="x")
    # Clean galvanized chain-link boundary posts & top/mid/bottom rails along East perimeter (X=24.0, strictly clear of X>=28.4!)
    for fy in (-16.0, -11.0, -6.0, -1.0, 4.0, 9.0, 14.0, 19.0):
        mb.add_cyl(24.0, fy, 0.045, 0.0, 2.45, "NWCP_GalvSteel", segs=8)
    for fz in (0.12, 1.25, 2.40):
        mb.add_cyl(24.0, -16.0, 0.025, 19.0, fz, "NWCP_GalvSteel", segs=8, axis="y")

    # 7. SITE LAWN, CONCRETE DRIVEWAY, WALKS, PLANTER CURB, HYDRANT & 7 PURE-LEAF TREES (sv_01..10 & esri_z20!)
    mb.add_box(-22.5, 25.0, -23.5, 24.0, -0.06, 0.0, "NWCP_Lawn")
    # South 3rd St flared concrete truck driveway straight to brown overhead door (sv_01!)
    mb.add_box(-5.20, 1.40, -23.5, Y_S - 0.03, 0.0, 0.06, "NWCP_Concrete")
    # East service apron & pedestrian walk along East wall
    mb.add_box(X_E + 0.06, 24.5, -23.5, Y_M + 0.05, 0.0, 0.06, "NWCP_Concrete")
    # NW staff entrance concrete sidewalk & concrete planter curb running along West edge (sv_06/09!)
    mb.add_box(-22.0, NW_RECESS_X - 0.06, NW_RECESS_Y + TW + 0.02, 21.40, 0.0, 0.06, "NWCP_Concrete")
    mb.add_box(-18.2, -17.05, 21.45, 23.6, 0.0, 0.65, "NWCP_Concrete")  # NW planter curb stub (sv_06)
    # Red fire hydrant & gray utility standpipe on West McCormick Rd lawn (visible in sv_02!)
    mb.add_cyl(-19.2, -5.8, 0.11, 0.0, 0.72, "NWCP_PipeFireRed", segs=10)
    mb.add_cyl(-19.2, -5.8, 0.14, 0.72, 0.80, "NWCP_PipeFireRed", segs=10)
    mb.add_cyl(-17.35, -1.2, 0.06, 0.0, 0.95, "NWCP_GalvSteel", segs=8)
    # 3 lush pure-leaf deciduous trees on South 3rd St lawn + 4 along West McCormick Rd lawn (esri_z20 & sv_01..09!)
    for i, (tx, ty, th, tr) in enumerate([
        (-13.8, -21.5, 6.8, 2.4), (-8.2, -21.6, 6.4, 2.2), (7.6, -21.8, 6.9, 2.4),
        (-20.5, -13.5, 7.2, 2.5), (-20.5, -5.0, 7.4, 2.5), (-20.5, 3.2, 7.0, 2.4), (-20.5, 11.8, 6.8, 2.3),
    ], 1):
        add_organic_tree(mb, tx, ty, 0.0, height=th, crown_r=tr, seed=10 + i * 7)


def build_curved_roofs(mb_roof):
    """Build BOTH sweeping convex barrel-vault standing-seam bronze-taupe metal roofs + fascia + vents on dedicated NWCP_Roof mesh!"""
    def add_vault_roof(x0, x1, y_a, y_b, z_fn, segs, ov_x, ov_ys, ov_yn, add_ribs=True):
        xa, xb = x0 - ov_x, x1 + ov_x
        ya0, yb0 = y_a - ov_ys, y_b + ov_yn
        dy = (yb0 - ya0) / segs
        thick = 0.22
        # Curved standing-seam roof shell + white interior ceiling soffit underside
        for i in range(segs):
            y0 = ya0 + i * dy
            y1 = ya0 + (i + 1) * dy
            z0 = z_fn(y0)
            z1 = z_fn(y1)
            # Top bronze-taupe metal deck, underside white deck, East/West dark-bronze curved fascia edges
            p = [
                (xa, y0, z0 - thick), (xb, y0, z0 - thick), (xb, y1, z1 - thick), (xa, y1, z1 - thick),
                (xa, y0, z0),         (xb, y0, z0),         (xb, y1, z1),         (xa, y1, z1),
            ]
            mb_roof.add_quad(p[4], p[5], p[6], p[7], "NWCP_RoofMetal")
            mb_roof.add_quad(p[0], p[3], p[2], p[1], "NWCP_SteelWhite")
            mb_roof.add_quad(p[3], p[0], p[4], p[7], "NWCP_RoofFascia")
            mb_roof.add_quad(p[1], p[2], p[6], p[5], "NWCP_RoofFascia")
            if i == 0:
                mb_roof.add_quad(p[0], p[1], p[5], p[4], "NWCP_RoofFascia")
            if i == segs - 1:
                mb_roof.add_quad(p[2], p[3], p[7], p[6], "NWCP_RoofFascia")
        # Crisp longitudinal standing-seam raised metal ribs every 1.15m across roof width (sv_06, esri_z20!)
        if add_ribs:
            n_ribs = int((xb - xa) / 1.15)
            for r in range(1, n_ribs):
                rx = xa + r * ((xb - xa) / n_ribs)
                for i in range(segs):
                    y0, y1 = ya0 + i * dy, ya0 + (i + 1) * dy
                    z0, z1 = z_fn(y0) + 0.005, z_fn(y1) + 0.005
                    rh = 0.055
                    mb_roof.add_quad((rx - 0.02, y0, z0), (rx + 0.02, y0, z0), (rx + 0.02, y1, z1), (rx - 0.02, y1, z1), "NWCP_RoofFascia")
                    mb_roof.add_quad((rx - 0.02, y0, z0 + rh), (rx + 0.02, y0, z0 + rh), (rx + 0.02, y1, z1 + rh), (rx - 0.02, y1, z1 + rh), "NWCP_RoofMetal")
                    mb_roof.add_quad((rx - 0.02, y1, z1), (rx - 0.02, y0, z0), (rx - 0.02, y0, z0 + rh), (rx - 0.02, y1, z1 + rh), "NWCP_RoofFascia")
                    mb_roof.add_quad((rx + 0.02, y0, z0), (rx + 0.02, y1, z1), (rx + 0.02, y1, z1 + rh), (rx + 0.02, y0, z0 + rh), "NWCP_RoofFascia")

    # 1. South High Bay sweeping convex barrel-vault roof (7.45 -> 10.95 -> 10.80m)
    add_vault_roof(X_W, X_E, Y_S, Y_M, z_south_roof, segs=18, ov_x=0.35, ov_ys=0.45, ov_yn=0.35, add_ribs=True)
    # 2. North Lower Curved Wing roof tucked cleanly below North Clerestory (6.95 -> 4.65m, cantilevered over NW entry!)
    add_vault_roof(X_W, X_N, Y_M + 0.02, Y_N, z_north_roof, segs=14, ov_x=0.35, ov_ys=0.0, ov_yn=0.55, add_ribs=True)
    # Twin white curved gooseneck rooftop vent pipes + stainless central exhaust stack on North Lower Roof (sv_06/09!)
    for vx in (-11.8, -11.3):
        zv = z_north_roof(11.5)
        mb_roof.add_cyl(vx, 11.5, 0.065, zv + 0.01, zv + 1.15, "NWCP_SteelWhite", segs=10)
        mb_roof.add_box(vx - 0.06, vx + 0.06, 11.5, 11.82, zv + 1.15, zv + 1.28, "NWCP_SteelWhite")
    zs = z_north_roof(13.0)
    mb_roof.add_cyl(-2.0, 13.0, 0.24, zs + 0.01, zs + 1.45, "NWCP_GalvSteel", segs=12)
    mb_roof.add_cyl(-2.0, 13.0, 0.34, zs + 1.45, zs + 1.56, "NWCP_DarkSteel", segs=12)
