"""Ground-truth 1:1 3-material exterior shell, canted 2F curtain wall, LiDAR roof & urban streetscape for BIDC (Rank 84)."""
import math
from bidc_core import (
    Z_F1, Z_CANOPY, Z_F2, Z_ROOF, Z_PARAPET, Z_SKYLIGHT, Z_NE_MECH,
    X_W_MAIN, X_W_NW, X_E, Y_N, Y_S_VEST, Y_S_E,
    add_street_tree, add_shrub,
)

TW = 0.28  # Exterior wall thickness (interior liners sit strictly inside!)


def _add_window_x(mb, x_out, x_in, ya, yb, za, zb, out_dir, nx=2, nz=2, frosted=False):
    """Punched curtain/slot window on X-facing wall w/ full-depth anodized frame & per-cell glass (0 SAT, 0 blocked!)."""
    f = 0.055
    x0, x1 = min(x_out, x_in), max(x_out, x_in)
    xc = 0.5 * (x0 + x1)
    mb.add_box(x0, x1, ya + 0.002, ya + f, za, zb, "BIDC_AnodizedMullion")
    mb.add_box(x0, x1, yb - f, yb - 0.002, za, zb, "BIDC_AnodizedMullion")
    mb.add_box(x0, x1, ya + f + 0.002, yb - f - 0.002, za, za + f, "BIDC_AnodizedMullion")
    mb.add_box(x0, x1, ya + f + 0.002, yb - f - 0.002, zb - f, zb, "BIDC_AnodizedMullion")
    iw, ih = (yb - ya - 2 * f) / nx, (zb - za - 2 * f) / nz
    for i in range(1, nx):
        ym = ya + f + i * iw
        mb.add_box(xc - 0.04, xc - 0.005, ym - 0.018, ym + 0.018, za + f + 0.004, zb - f - 0.004, "BIDC_AnodizedMullion")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(xc + 0.005, xc + 0.04, ya + f + 0.004, yb - f - 0.004, zm - 0.018, zm + 0.018, "BIDC_AnodizedMullion")
    xg = xc + (0.055 if out_dir > 0 else -0.055)
    gmat = "BIDC_FrostedGlass" if frosted else "BIDC_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = ya + f + i * iw + 0.022, ya + f + (i + 1) * iw - 0.022
            h0, h1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir > 0:
                mb.add_quad((xg, g0, h0), (xg, g1, h0), (xg, g1, h1), (xg, g0, h1), gmat)
            else:
                mb.add_quad((xg, g1, h0), (xg, g0, h0), (xg, g0, h1), (xg, g1, h1), gmat)


def _add_window_y(mb, y_out, y_in, xa, xb, za, zb, out_dir, nx=2, nz=2, frosted=False):
    """Punched window on Y-facing wall w/ full-depth anodized frame & per-cell glass (0 SAT, 0 blocked!)."""
    f = 0.055
    y0, y1 = min(y_out, y_in), max(y_out, y_in)
    yc = 0.5 * (y0 + y1)
    mb.add_box(xa + 0.002, xa + f, y0, y1, za, zb, "BIDC_AnodizedMullion")
    mb.add_box(xb - f, xb - 0.002, y0, y1, za, zb, "BIDC_AnodizedMullion")
    mb.add_box(xa + f + 0.002, xb - f - 0.002, y0, y1, za, za + f, "BIDC_AnodizedMullion")
    mb.add_box(xa + f + 0.002, xb - f - 0.002, y0, y1, zb - f, zb, "BIDC_AnodizedMullion")
    iw, ih = (xb - xa - 2 * f) / nx, (zb - za - 2 * f) / nz
    for i in range(1, nx):
        xm = xa + f + i * iw
        mb.add_box(xm - 0.018, xm + 0.018, yc - 0.04, yc - 0.005, za + f + 0.004, zb - f - 0.004, "BIDC_AnodizedMullion")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(xa + f + 0.004, xb - f - 0.004, yc + 0.005, yc + 0.04, zm - 0.018, zm + 0.018, "BIDC_AnodizedMullion")
    yg = yc + (0.055 if out_dir > 0 else -0.055)
    gmat = "BIDC_FrostedGlass" if frosted else "BIDC_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = xa + f + i * iw + 0.022, xa + f + (i + 1) * iw - 0.022
            h0, h1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir < 0:
                mb.add_quad((g0, yg, h0), (g1, yg, h0), (g1, yg, h1), (g0, yg, h1), gmat)
            else:
                mb.add_quad((g1, yg, h0), (g0, yg, h0), (g0, yg, h1), (g1, yg, h1), gmat)


def _add_punched_wall_y(mb, y_out, y_in, xa, xb, z0, z1, wins, mat, out_dir):
    y0, y1 = min(y_out, y_in), max(y_out, y_in)
    cur = xa
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, y0, y1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, y0, y1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, y0, y1, zb, z1, mat)
        _add_window_y(mb, y_out, y_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr)
        cur = wb
    if xb > cur + 0.01: mb.add_box(cur, xb, y0, y1, z0, z1, mat)


def _add_punched_wall_x(mb, x_out, x_in, ya, yb, z0, z1, wins, mat, out_dir):
    x0, x1 = min(x_out, x_in), max(x_out, x_in)
    cur = ya
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(x0, x1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(x0, x1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(x0, x1, wa, wb, zb, z1, mat)
        _add_window_x(mb, x_out, x_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr)
        cur = wb
    if yb > cur + 0.01: mb.add_box(x0, x1, cur, yb, z0, z1, mat)


def _add_slanted_curtain_wall_south(mb, xa, xb, yb_s, yt_s, z0, z1, n_bays=12):
    """Iconic Shive-Hattery outward-cantilevered/slanted 2F glass curtain wall (architect_photo.jpg, sv_01..02!)."""
    def y_at(z): return yb_s + (yt_s - yb_s) * ((z - z0) / (z1 - z0))
    # Dark charcoal spandrel band at base (Z = z0..z0+0.68) matching architect_photo.jpg!
    zs = z0 + 0.68
    ys = y_at(zs)
    mb.add_quad((xa, yb_s, z0), (xb, yb_s, z0), (xb, ys, zs), (xa, ys, zs), "BIDC_CharcoalACM")
    mb.add_quad((xb, yb_s + 0.14, z0), (xa, yb_s + 0.14, z0), (xa, ys + 0.14, zs), (xb, ys + 0.14, zs), "BIDC_CharcoalACM")
    # Slanted vertical anodized mullions (3D depth-staggered behind glass -> 0 blocked glass!)
    bw = (xb - xa) / n_bays
    z_rows = [zs, zs + 1.55, zs + 3.10, z1]
    for i in range(n_bays + 1):
        xm = xa + i * bw
        w = 0.045
        for side in (-1, 1):
            xp = xm + side * w
            mb.add_quad((xp, ys + 0.04, zs), (xp, ys + 0.18, zs), (xp, yt_s + 0.18, z1), (xp, yt_s + 0.04, z1), "BIDC_AnodizedMullion")
        mb.add_quad((xm - w, ys + 0.04, zs), (xm + w, ys + 0.04, zs), (xm + w, yt_s + 0.04, z1), (xm - w, yt_s + 0.04, z1), "BIDC_AnodizedMullion")
        mb.add_quad((xm + w, ys + 0.18, zs), (xm - w, ys + 0.18, zs), (xm - w, yt_s + 0.18, z1), (xm + w, yt_s + 0.18, z1), "BIDC_AnodizedMullion")
    # Horizontal anodized transoms
    for zr in z_rows:
        yr = y_at(zr)
        mb.add_box(xa, xb, yr + 0.04, yr + 0.17, zr - 0.032, zr + 0.032, "BIDC_AnodizedMullion")
    # Per-cell crystal-clear outward-slanted single-sheet glazing panes strictly proud of mullions (0 blocked!)
    for i in range(n_bays):
        gx0, gx1 = xa + i * bw + 0.055, xa + (i + 1) * bw - 0.055
        for j in range(len(z_rows) - 1):
            gz0, gz1 = z_rows[j] + 0.04, z_rows[j + 1] - 0.04
            gy0, gy1 = y_at(gz0) - 0.015, y_at(gz1) - 0.015
            mb.add_quad((gx0, gy0, gz0), (gx1, gy0, gz0), (gx1, gy1, gz1), (gx0, gy1, gz1), "BIDC_Glass")
    # Horizontal SW silver sun-louver brise-soleil shades projecting cleanly from West 3 bays (0 corner overlap!)
    for zl in (zs + 0.95, zs + 2.05, zs + 3.15):
        yl = y_at(zl)
        for s_i in range(4):
            ys0 = yl - 0.18 - s_i * 0.16
            mb.add_box(xa, xa + 3.2 * bw, ys0 - 0.05, ys0, zl - 0.018, zl + 0.018, "BIDC_AnodizedMullion")


def build_exterior_shell(mb):
    """Build 1:1 3-material BIDC exterior shell + W. Third St & N. Russell St urban streetscape."""
    # =========================================================================
    # 1. SOUTH W. THIRD STREET HERO FACADE (Silver ACM Portal + Slanted 2F Glass + Charcoal Canopy!)
    # =========================================================================
    # Bold Silver-Gray ACM Portal Frame (Left West leg X=-17.75..-16.80, Right East leg X=12.10..13.35, Brow Z=9.55..10.25)
    mb.add_box(-17.75, -16.82, -17.38, -10.22, Z_ROOF - 0.20, Z_PARAPET, "BIDC_SilverACM")  # West brow return
    mb.add_box(-17.75, -16.82, -10.80, -10.22, 0.0, Z_ROOF - 0.205, "BIDC_SilverACM")       # West portal vertical pier
    mb.add_box(12.10, 13.35, -17.25, -15.60, 0.0, Z_PARAPET, "BIDC_SilverACM")              # East portal vertical pier (sv_06!)
    mb.add_box(-16.815, 12.095, -17.42, -15.60, Z_ROOF - 0.20, Z_PARAPET, "BIDC_SilverACM") # Cantilevered South roof brow!

    # Outward-Slanted 2F South Glass Curtain Wall (X=-16.80..12.10, Z=Z_CANOPY..Z_ROOF-0.24, slanting Y=-15.85 -> -17.22!)
    _add_slanted_curtain_wall_south(mb, -16.80, 12.10, -15.85, -17.22, Z_CANOPY, Z_ROOF - 0.24, n_bays=12)
    # Slanted West SW Corner Glass Return (X=-16.82, Y=-15.85..-10.82, Z=Z_CANOPY..Z_ROOF-0.24, architect_photo.jpg!)
    mb.add_box(-16.88, -16.72, -15.85, -10.82, Z_CANOPY, Z_CANOPY + 0.68, "BIDC_CharcoalACM")
    _add_window_x(mb, -16.86, -16.70, -15.82, -10.82, Z_CANOPY + 0.685, Z_ROOF - 0.24, -1, nx=3, nz=3)
    # Horizontal SW West-side aluminum brise-soleil sun louvers wrapping corner cleanly (0 corner overlap!)
    for zl in (Z_CANOPY + 1.63, Z_CANOPY + 2.73, Z_CANOPY + 3.83):
        for s_i in range(4):
            xs0 = -17.02 - s_i * 0.16
            mb.add_box(xs0 - 0.05, xs0, -16.35, -13.00, zl - 0.018, zl + 0.018, "BIDC_AnodizedMullion")

    # Deep Charcoal-Slate Entry Canopy & Corner Piers (sv_01, sv_02, sv_04!)
    mb.add_box(-17.42, -16.18, -17.02, -16.12, 0.0, Z_CANOPY - 0.005, "BIDC_CharcoalACM")   # SW corner charcoal pier
    mb.add_box(-16.175, 12.09, -17.02, -15.86, 3.56, Z_CANOPY - 0.005, "BIDC_CharcoalACM")  # South charcoal canopy fascia!
    mb.add_box(-17.42, -16.18, -16.115, -10.82, 3.56, Z_CANOPY - 0.005, "BIDC_CharcoalACM") # West SW vestibule canopy fascia!
    mb.add_box(11.35, 12.09, -16.68, -15.86, 0.0, 3.555, "BIDC_CharcoalACM")                # SE charcoal canopy leg
    # Brushed-Silver Transparent-Alpha Canopy Letters centered cleanly on dark charcoal fascia (Z=3.56..4.345, sv_01..02!)
    mb.add_quad((-15.60, -17.04, 3.72), (4.20, -17.04, 3.72), (4.20, -17.04, 4.24), (-15.60, -17.04, 4.24), "BIDC_Tex_CanopySign")

    # SW Glass Vestibule (1H02, X=-16.16..-12.60, Y=-16.90..-14.00) w/ Double Glazed Doors & Pier Vinyl Graphic!
    _add_window_y(mb, -16.92, -16.76, -16.16, -12.60, 0.10, 3.55, -1, nx=3, nz=2)           # Vestibule South storefront & doors
    mb.add_quad((-17.34, -17.04, 0.68), (-16.26, -17.04, 0.68), (-16.26, -17.04, 2.76), (-17.34, -17.04, 2.76), "BIDC_Tex_VestibuleVinyl")
    _add_window_x(mb, -16.84, -16.68, -16.10, -10.84, 0.10, 3.55, -1, nx=3, nz=2)           # Vestibule West Russell St double doors (sv_04!)
    mb.add_box(-12.59, -12.49, -16.90, -15.87, 0.0, 3.555, "BIDC_CharcoalACM")              # Vestibule East return pier
    # 1F Transparent South Storefront (X=-12.50..+11.35, Y=-15.80, Z=0.10..3.55) looking straight into 1H01 & 103!
    mb.add_box(-12.50, 11.35, -15.86, -15.66, 0.0, 0.24, "BIDC_AnodizedMullion")            # Aluminum storefront kick curb
    _add_window_y(mb, -15.86, -15.66, -12.48, 11.34, 0.245, 3.55, -1, nx=10, nz=1)

    # =========================================================================
    # 2. SE & EAST WARM PURDUE RED-BROWN BRICK FACADE + SE 2-STORY CORNER GLASS TOWER (sv_03, sv_06!)
    # =========================================================================
    # Tall Vertical Glass Reveal Slot between South silver ACM portal (X=13.35) and SE brick bay (X=14.15, sv_06!)
    mb.add_box(13.355, 14.145, -16.44, -16.16, 0.0, 0.195, "BIDC_CharcoalACM")
    _add_window_y(mb, -16.44, -16.16, 13.355, 14.145, 0.20, 4.55, -1, nx=1, nz=2)
    mb.add_box(13.355, 14.145, -16.44, -16.16, 4.555, 4.95, "BIDC_CharcoalACM")
    _add_window_y(mb, -16.44, -16.16, 13.355, 14.145, 4.955, Z_ROOF - 0.10, -1, nx=1, nz=2)
    mb.add_box(13.355, 14.145, -16.44, -16.16, Z_ROOF - 0.095, Z_PARAPET, "BIDC_SilverACM")
    # SE Brick Bay South Face (X=14.15..16.10, Y=-16.44) + Flush 2-Story Corner Glass Tower w/ crisp 2F spandrel (sv_06!)
    mb.add_box(14.15, 16.10, Y_S_E, Y_S_E + TW, 0.0, Z_PARAPET, "BIDC_Brick")
    mb.add_box(16.10, X_E, Y_S_E, Y_S_E + TW, 0.0, 0.35, "BIDC_Brick")
    _add_window_y(mb, Y_S_E, Y_S_E + TW, 16.10, X_E - 0.10, 0.355, 4.55, -1, nx=1, nz=2)
    mb.add_box(16.10, X_E, Y_S_E, Y_S_E + TW, 4.555, 4.95, "BIDC_CharcoalACM")
    _add_window_y(mb, Y_S_E, Y_S_E + TW, 16.10, X_E - 0.10, 4.955, Z_ROOF - 0.155, -1, nx=1, nz=2)
    mb.add_box(16.10, X_E, Y_S_E, Y_S_E + TW, Z_ROOF - 0.15, Z_PARAPET, "BIDC_Brick")
    mb.add_box(X_E - TW, X_E, Y_S_E + TW + 0.005, -14.80, 0.0, 0.35, "BIDC_Brick")
    _add_window_x(mb, X_E, X_E - TW, Y_S_E + TW + 0.01, -14.80, 0.355, 4.55, +1, nx=1, nz=2)
    mb.add_box(X_E - TW, X_E, Y_S_E + TW + 0.005, -14.80, 4.555, 4.95, "BIDC_CharcoalACM")
    _add_window_x(mb, X_E, X_E - TW, Y_S_E + TW + 0.01, -14.80, 4.955, Z_ROOF - 0.155, +1, nx=1, nz=2)
    mb.add_box(X_E - TW, X_E, Y_S_E + TW + 0.005, -14.80, Z_ROOF - 0.15, Z_PARAPET, "BIDC_Brick")
    # Main East Warm Purdue Red-Brick Wall (X=17.60, Y=-14.80..15.78) split cleanly into 1F & 2F bands (0 SAT, 0 blocked!)
    _add_punched_wall_x(mb, X_E, X_E - TW, -14.80, Y_N, 0.0, 4.85, [
        ( -6.80,  -4.60, 0.95, 3.25, 2, 2, False),  # 122 Conference Room East window
        (  0.40,   2.20, 1.45, 2.85, 2, 1, True),   # 130/132 1F Restroom frosted privacy window!
    ], "BIDC_Brick", +1)
    _add_punched_wall_x(mb, X_E, X_E - TW, -14.80, Y_N, 4.855, Z_PARAPET, [
        (-12.90, -12.00, 5.55, 8.85, 1, 2, False),  # 3 Signature tall 2F East portrait windows (sv_03!)
        (-11.40, -10.50, 5.55, 8.85, 1, 2, False),
        ( -9.90,  -9.00, 5.55, 8.85, 1, 2, False),
        ( -6.80,  -4.60, 5.55, 8.35, 2, 2, False),  # 222 Operations Office East window
        (  0.40,   2.20, 6.20, 7.60, 2, 1, True),   # 230/232 2F Restroom frosted privacy window!
    ], "BIDC_Brick", +1)

    # =========================================================================
    # 3. WEST N. RUSSELL STREET SILVER ACM WALL w/ STAGGERED VERTICAL SLOT WINDOWS & NW RED-BRICK CORNER (sv_04, sv_05!)
    # =========================================================================
    # Rhythmic staggered narrow vertical slot windows (alternating 1F & 2F) + continuous recessed 2F clerestory ribbon (Z=7.65..9.35)!
    west_wins = [
        (-9.40, -8.85, 0.45, 4.10, 1, 2, False),
        (-7.45, -6.90, 4.35, 7.35, 1, 2, False),
        (-5.50, -4.95, 0.45, 4.10, 1, 2, False),
        (-3.55, -3.00, 4.35, 7.35, 1, 2, False),
        (-1.60, -1.05, 0.45, 4.10, 1, 2, False),
        ( 0.35,  0.90, 4.35, 7.35, 1, 2, False),
        ( 2.30,  2.85, 0.45, 4.10, 1, 2, False),
        ( 4.25,  4.80, 4.35, 7.35, 1, 2, False),
        ( 6.20,  6.75, 0.45, 4.10, 1, 2, False),
        ( 8.15,  8.70, 4.35, 7.35, 1, 2, False),
    ]
    _add_punched_wall_x(mb, X_W_MAIN, X_W_MAIN + TW, -10.22, 10.15, 0.0, 7.55, west_wins, "BIDC_SilverACM", -1)
    # Recessed continuous 2F West clerestory ribbon window (Z=7.56..9.35, sv_05!) + silver parapet coping
    _add_window_x(mb, X_W_MAIN + 0.16, X_W_MAIN + TW + 0.16, -10.15, 10.10, 7.56, 9.35, -1, nx=9, nz=1)
    mb.add_box(X_W_MAIN, X_W_MAIN + TW + 0.16, -10.22, 10.15, 9.355, Z_PARAPET, "BIDC_SilverACM")
    # Vertical glass reveal slot at Y=10.15 stepping in to NW Red-Brick High-Bay corner (sv_05!)
    _add_window_y(mb, 10.15, 10.43, X_W_MAIN, X_W_NW, 0.20, 9.55, +1, nx=1, nz=5)
    mb.add_box(X_W_MAIN, X_W_NW, 10.15, 10.43, 9.555, Z_PARAPET, "BIDC_SilverACM")
    # NW Warm Purdue Red-Brick High-Bay Wing (X_W_NW=-16.89, Y=10.43..Y_N=15.78, sv_05!) + Corrugated Metal Clerestory!
    mb.add_box(X_W_NW, X_W_NW + TW, 10.43, Y_N, 0.0, 9.55, "BIDC_Brick")
    mb.add_box(X_W_NW, X_W_NW + TW, 10.43, Y_N, 9.555, 11.20, "BIDC_CorrugatedMetal")

    # =========================================================================
    # 4. NORTH HIGH-BAY & RECEIVING FACADE (Y_N = +15.78, first_floor_plan.png, sv_05!)
    # =========================================================================
    _add_punched_wall_y(mb, Y_N, Y_N - TW, X_W_NW + TW, X_E - TW, 0.0, 9.55, [
        (-13.80, -8.40, 5.45, 8.55, 3, 2, False),  # 137 Multipurpose 2-Story High-Bay North daylight windows!
        ( -5.20,  -1.20, 5.45, 8.55, 2, 2, False),  # High-Bay center clerestory
        (  8.80,  12.40, 5.45, 8.35, 2, 2, False),  # 241 PESC 2F North window
    ], "BIDC_Brick", +1)
    # Corrugated metal upper band strictly over NW High-Bay (X_W_NW..+4.40) + brick parapet on NE wing + continuous silver coping caps!
    mb.add_box(X_W_NW + TW, 4.40, Y_N - TW, Y_N, 9.555, 11.20, "BIDC_CorrugatedMetal")
    mb.add_box(4.405, X_E - TW, Y_N - TW, Y_N, 9.555, Z_PARAPET, "BIDC_Brick")
    # Continuous anodized silver parapet coping caps ON Exterior_Shell so zero raw brick top shows in ext_05/10 OR plan_03!
    mb.add_box(X_W_MAIN - 0.02, X_W_MAIN + TW + 0.02, -10.22, 10.15, Z_PARAPET + 0.002, Z_PARAPET + 0.062, "BIDC_AnodizedMullion")
    mb.add_box(X_E - TW - 0.02, X_E + 0.02, Y_S_E - 0.02, Y_N + 0.02, Z_PARAPET + 0.002, Z_PARAPET + 0.062, "BIDC_AnodizedMullion")
    mb.add_box(14.13, X_E - TW - 0.025, Y_S_E - 0.02, Y_S_E + TW + 0.02, Z_PARAPET + 0.002, Z_PARAPET + 0.062, "BIDC_AnodizedMullion")
    mb.add_box(X_W_NW - 0.02, X_W_NW + TW + 0.02, 10.43, Y_N + 0.02, 11.202, 11.262, "BIDC_AnodizedMullion")
    mb.add_box(X_W_NW + TW + 0.025, 4.42, Y_N - TW - 0.02, Y_N + 0.02, 11.202, 11.262, "BIDC_AnodizedMullion")
    mb.add_box(4.425, X_E - TW - 0.025, Y_N - TW - 0.02, Y_N + 0.02, Z_PARAPET + 0.002, Z_PARAPET + 0.062, "BIDC_AnodizedMullion")
    for (du0, du1) in [(-11.40, -7.80), (4.80, 8.40)]:
        mb.add_box(du0, du1, Y_N + 0.004, Y_N + 0.06, 0.0, 3.60, "BIDC_CorrugatedMetal")
        mb.add_box(du0 - 0.10, du1 + 0.10, Y_N + 0.004, Y_N + 0.09, 3.605, 3.78, "BIDC_CharcoalACM")

    # =========================================================================
    # 5. URBAN STREETSCAPE: SIDEWALKS, STREETLAMPS, SW PLANTERS, TREES IN GRATES, SE EMERGENCY KIOSK & NW BIKE SCREEN!
    # =========================================================================
    # Perimeter urban concrete sidewalks & North asphalt receiving apron (Z = -0.05..0.0)
    mb.add_box(-23.5, 22.0, -21.8, 16.0, -0.05, 0.0, "BIDC_Sidewalk")
    mb.add_box(-23.5, 22.0, 16.005, 21.8, -0.05, 0.0, "BIDC_Asphalt")
    # Landscaping mulch beds hugging South, East & West foundations (strictly outside walls!)
    mb.add_box(-11.5, 11.2, -17.4, -15.9, 0.002, 0.04, "BIDC_Mulch")
    mb.add_box(13.4, 18.8, -17.8, -16.46, 0.002, 0.04, "BIDC_Mulch")
    mb.add_box(17.62, 18.8, -16.45, -14.8, 0.002, 0.04, "BIDC_Mulch")
    mb.add_box(-19.8, -18.1, -9.8, 9.8, 0.002, 0.04, "BIDC_Mulch")
    # 5 Lush Ornamental Street Trees (shifted cleanly clear of BECHTEL INNOVATION DESIGN CENTER canopy lettering!)
    for idx, (tx, ty) in enumerate([(-10.6, -20.5), (7.6, -20.5), (16.2, -20.5), (-21.2, -4.0), (-21.2, 6.2)], 1):
        mb.add_box(tx - 0.72, tx + 0.72, ty - 0.72, ty + 0.72, 0.002, 0.025, "BIDC_CastIron")
        add_street_tree(mb, tx, ty, 0.026, height=5.8 + 0.3 * (idx % 2), crown_r=1.85, seed=idx * 17)
    # Foundation shrubs along West, South & SE mulch beds
    for idx, (sx, sy) in enumerate([
        (-19.0, -7.5), (-19.0, -3.5), (-19.0, 0.5), (-19.0, 4.5), (-19.0, 8.0),
        (-9.0, -16.6), (-3.0, -16.6), (3.5, -16.6), (9.0, -16.6), (14.8, -17.1), (18.2, -15.8),
    ], 1):
        add_shrub(mb, sx, sy, 0.042, rad=0.54, h=0.66, seed=idx * 7)
    # Two Cylindrical Cast-Stone SW Corner Street Planters w/ Evergreens (sv_02!)
    for idx, (px, py) in enumerate([(-19.6, -18.2), (-16.6, -19.8)], 1):
        mb.add_cyl(px, py, 0.62, 0.0, 0.76, "BIDC_Sidewalk", segs=20, smooth=True)
        mb.add_cyl(px, py, 0.54, 0.762, 0.80, "BIDC_Mulch", segs=18)
        add_shrub(mb, px, py, 0.802, rad=0.48, h=1.05, seed=idx * 23)
    # 5 Black Cast-Iron Ornamental Purdue Campus Streetlamps along Third St & Russell St (clear of canopy sign!)
    for (lx, ly) in [(-18.8, -15.2), (-13.4, -20.5), (11.8, -20.5), (-21.2, -10.5), (-21.2, 1.8)]:
        mb.add_cyl(lx, ly, 0.16, 0.0, 0.45, "BIDC_CastIron", segs=12)
        mb.add_cyl(lx, ly, 0.065, 0.455, 3.85, "BIDC_CastIron", segs=10)
        mb.add_box(lx - 0.14, lx + 0.14, ly - 0.14, ly + 0.14, 3.855, 4.25, "BIDC_LightEmit")
        mb.add_box(lx - 0.18, lx + 0.18, ly - 0.18, ly + 0.18, 4.255, 4.38, "BIDC_CastIron")
    # SE Corner Purdue Blue-Light EMERGENCY Kiosk, Yellow Fire Hydrant & Red Standpipe (sv_06!)
    mb.add_box(16.65, 17.05, -18.65, -18.25, 0.0, 0.16, "BIDC_Sidewalk")
    mb.add_box(16.72, 16.98, -18.58, -18.32, 0.165, 2.55, "BIDC_CastIron")
    mb.add_quad((16.75, -18.585, 0.90), (16.95, -18.585, 0.90), (16.95, -18.585, 2.35), (16.75, -18.585, 2.35), "BIDC_Tex_Emergency")
    mb.add_cyl(16.85, -18.45, 0.11, 2.555, 2.78, "BIDC_BlueLight", segs=12)
    mb.add_cyl(15.65, -17.35, 0.13, 0.0, 0.72, "BIDC_YellowHydrant", segs=12, smooth=True)  # Yellow fire hydrant!
    mb.add_cyl(14.55, -17.15, 0.055, 0.0, 0.92, "BIDC_RedPipe", segs=10)                    # Red FDC standpipe!
    # NW Corrugated Silver-Metal Utility & Bike-Rack Screen (sv_05!)
    mb.add_box(-20.4, -17.1, 14.2, 14.32, 0.0, 1.95, "BIDC_CorrugatedMetal")
    for bx in (-19.6, -18.9, -18.2):
        mb.add_cyl(bx, 13.4, 0.022, 0.0, 0.76, "BIDC_CastIron", segs=8)
        mb.add_cyl(bx, 12.8, 0.022, 0.0, 0.76, "BIDC_CastIron", segs=8)
        mb.add_box(bx - 0.022, bx + 0.022, 12.8, 13.4, 0.762, 0.80, "BIDC_CastIron")


def build_roof_assembly(mb_roof):
    """Build surveyed 2018 LiDAR white TPO roof, central trapezoidal atrium skylight monitor & NE mechanical plant (esri_z20!)."""
    # 1. Main Bright White Flat TPO Roof Slab (Z = 9.55..9.75m, sealing SE bay & strictly clear of parapets/NW step-in!)
    mb_roof.add_box(-16.81, X_E - TW, -15.59, -10.21, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")
    mb_roof.add_box(13.36, X_E - TW, Y_S_E + TW, -15.595, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")  # Seals SE corner roof!
    mb_roof.add_box(-17.59, X_E - TW, -10.205, -5.50, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")
    mb_roof.add_box(-17.59, X_E - TW, 1.50, 10.14, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")
    mb_roof.add_box(X_W_NW + TW, X_E - TW, 10.145, Y_N - TW, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")
    mb_roof.add_box(-17.59, -5.50, -5.495, 1.495, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")
    mb_roof.add_box(5.50, X_E - TW, -5.495, 1.495, Z_ROOF - 0.20, Z_ROOF, "BIDC_WhiteTPO")

    # 2. Central Raised Atrium Skylight Clerestory Monitor (X=-5.5..+5.5, Y=-5.5..+1.5, Z=9.75..11.40m, esri_z20 & LiDAR p90=11.41m!)
    mb_roof.add_box(-5.50, -5.22, -5.50, 1.50, Z_ROOF + 0.005, Z_SKYLIGHT - 0.16, "BIDC_SilverACM")
    mb_roof.add_box(5.22, 5.50, -5.50, 1.50, Z_ROOF + 0.005, Z_SKYLIGHT - 0.16, "BIDC_SilverACM")
    _add_window_y(mb_roof, -5.50, -5.22, -5.20, 5.20, Z_ROOF + 0.02, Z_SKYLIGHT - 0.16, -1, nx=5, nz=1)
    _add_window_y(mb_roof, 1.50, 1.22, -5.20, 5.20, Z_ROOF + 0.02, Z_SKYLIGHT - 0.16, +1, nx=5, nz=1)
    mb_roof.add_box(-5.65, 5.65, -5.65, 1.65, Z_SKYLIGHT - 0.155, Z_SKYLIGHT, "BIDC_WhiteTPO")

    # 3. NW Corrugated Metal High-Bay Penthouse Roof Box (X=-13.5..-3.0, Y=9.5..14.8, Z=9.75..11.20m, esri_z20!)
    mb_roof.add_box(-13.5, -3.0, 9.5, 14.8, Z_ROOF + 0.005, 11.15, "BIDC_CorrugatedMetal")
    mb_roof.add_box(-13.6, -2.9, 9.4, 14.9, 11.155, 11.24, "BIDC_WhiteTPO")

    # 4. NE Screened Rooftop AHU Mechanical Plant & Exhaust Stacks (X=5.5..13.5, Y=4.0..12.0, Z=9.75..12.35m, LiDAR max=12.51m!)
    mb_roof.add_box(5.5, 13.5, 4.0, 4.18, Z_ROOF + 0.005, 11.75, "BIDC_CorrugatedMetal")
    mb_roof.add_box(5.5, 13.5, 11.82, 12.0, Z_ROOF + 0.005, 11.75, "BIDC_CorrugatedMetal")
    mb_roof.add_box(5.5, 5.68, 4.185, 11.815, Z_ROOF + 0.005, 11.75, "BIDC_CorrugatedMetal")
    mb_roof.add_box(13.32, 13.5, 4.185, 11.815, Z_ROOF + 0.005, 11.75, "BIDC_CorrugatedMetal")
    mb_roof.add_box(6.2, 9.8, 5.2, 10.6, Z_ROOF + 0.01, 11.55, "BIDC_GalvDuct")             # Primary AHU-1 housing
    mb_roof.add_box(10.2, 12.8, 6.0, 10.8, Z_ROOF + 0.01, 11.35, "BIDC_GalvDuct")           # Secondary AHU-2 housing
    mb_roof.add_cyl(8.2, 9.6, 0.36, 11.56, Z_NE_MECH, "BIDC_GalvDuct", segs=14)             # Shop dust/fume exhaust stack!
    mb_roof.add_cyl(11.4, 9.2, 0.28, 11.36, 12.15, "BIDC_GalvDuct", segs=12)                # Paint booth exhaust stack!
