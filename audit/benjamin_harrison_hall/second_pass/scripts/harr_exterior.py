"""Photo-accurate exterior architecture & site builder for Rank 193: Benjamin Harrison Hall (HARR, FID 85)."""
import math
from harr_core import (
    add_wall_with_openings,
    add_organic_tree,
    add_hedge_row,
)

# Exact GIS FID 85 & 2018 3DEP LiDAR dimensions (local meters, X=East, Y=North, Z=Up)
TOWER_X0, TOWER_X1 = -30.45, 36.28
NT_Y0, NT_Y1 = 30.50, 43.22
ST_Y0, ST_Y1 = -43.15, -30.50
CEN_X0, CEN_X1 = -24.50, 28.45   # recessed brick/glass wall; breeze-block screen stands proud at X=29.05!
CEN_Y0, CEN_Y1 = -19.50, 19.50
SW_X0, SW_Y0, SW_Y1 = -32.20, -19.50, -3.50
DOCK_X0, DOCK_Y0, DOCK_Y1 = -33.87, -9.50, -5.00

Z_F1 = 3.15        # Indiana Bedford limestone ground plinth top
Z_WT = 3.25        # Projected limestone water-table sill top
FL_H = 2.50        # 7 brick residential floors (F2..F8 -> 3.25 + 7*2.50 = 20.75 m, 2018 LiDAR = 20.67 m!)
Z_TOWER_ROOF = Z_WT + 7 * FL_H  # 20.75 m
Z_CEN_ROOF = 6.20  # 2018 LiDAR Center Pavilion = 6.15-6.26 m
Z_SW_ROOF = 5.70   # 2018 LiDAR SW service wing = 5.55-5.70 m
Z_MON_TOP = 9.95   # 2018 LiDAR Central fluted monitor = 9.93-10.02 m

# 16 evenly spaced vertical window/sky-blue-spandrel ribbons along 66.73m tower length
BAY_CENTERS = [round(-27.40 + i * 4.09, 3) for i in range(16)]
BAY_W = 1.36


def _add_3d_letters_harrison_hall(mb, x_wall, y_center, z_base, char_h=0.52):
    """Crisp 3D brushed-aluminum raised strokes spelling 'HARRISON HALL' on North Tower East brick facade (+X)!"""
    # Stroke dictionary in normalized [0..1] x [0..1] box; mounted strictly proud of brick (+X, 0 SAT!)
    strokes = {
        "H": [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 0.5), (1, 0.5))],
        "A": [((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.2, 0.36), (0.8, 0.36))],
        "R": [((0, 0), (0, 1)), ((0, 1), (0.85, 1)), ((0.85, 1), (0.85, 0.55)), ((0.85, 0.55), (0, 0.55)), ((0.45, 0.55), (1, 0))],
        "I": [((0.5, 0), (0.5, 1)), ((0.15, 1), (0.85, 1)), ((0.15, 0), (0.85, 0))],
        "S": [((0.95, 0.92), (0.1, 0.92)), ((0.1, 0.92), (0.1, 0.52)), ((0.1, 0.52), (0.9, 0.52)), ((0.9, 0.52), (0.9, 0.08)), ((0.9, 0.08), (0.05, 0.08))],
        "O": [((0.1, 0.06), (0.9, 0.06)), ((0.9, 0.06), (0.9, 0.94)), ((0.9, 0.94), (0.1, 0.94)), ((0.1, 0.94), (0.1, 0.06))],
        "N": [((0, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (1, 1))],
        "L": [((0.1, 1), (0.1, 0)), ((0.1, 0), (0.95, 0))],
        " ": [],
    }
    text = "HARRISON HALL"
    cw = char_h * 0.66
    step = char_h * 0.92
    total_w = len(text) * step
    # Looking at +X face from East, left-to-right on screen is +Y -> -Y? Wait:
    # Camera at (+X, looking -X): right is +Y, left is -Y! So text reads left-to-right along +Y!
    y_start = y_center - total_w * 0.5
    thk = char_h * 0.13
    x0, x1 = x_wall + 0.015, x_wall + 0.075
    for idx, ch in enumerate(text):
        yo = y_start + idx * step
        for s_idx, ((u0, v0), (u1, v1)) in enumerate(strokes.get(ch, [])):
            # Unique non-overlapping depth slice per stroke (+11mm pitch -> 0 coplanar SAT inside letters!)
            sx0 = x0 + 0.011 * s_idx
            sx1 = sx0 + 0.019
            ya, za = yo + u0 * cw, z_base + v0 * char_h
            yb, zb = yo + u1 * cw, z_base + v1 * char_h
            dy, dz = yb - ya, zb - za
            L = math.hypot(dy, dz)
            if L < 1e-4:
                continue
            ny, nz = -dz / L * thk * 0.5, dy / L * thk * 0.5
            p0 = (ya - ny, za - nz)
            p1 = (yb - ny, zb - nz)
            p2 = (yb + ny, zb + nz)
            p3 = (ya + ny, za + nz)
            # Extruded 3D aluminum letter stroke prism
            mb.add_quad((sx1, p0[0], p0[1]), (sx1, p1[0], p1[1]), (sx1, p2[0], p2[1]), (sx1, p3[0], p3[1]), "HARR_AlumFrame")
            mb.add_quad((sx0, p3[0], p3[1]), (sx0, p2[0], p2[1]), (sx0, p1[0], p1[1]), (sx0, p0[0], p0[1]), "HARR_AlumFrame")
            for a, b in ((p0, p1), (p1, p2), (p2, p3), (p3, p0)):
                mb.add_quad((sx0, a[0], a[1]), (sx0, b[0], b[1]), (sx1, b[0], b[1]), (sx1, a[0], a[1]), "HARR_AlumFrame")


def _add_window_ribbon(mb, axis, face_coord, outward_sign, s0, s1, z_base_f1=True, skip_lower_f2=False):
    """Build one complete 8-story vertical ribbon: F1 limestone window + F2..F8 sky-blue spandrels & 3-pane awning windows."""
    # Wall occupies [face_coord, face_coord + 0.34] if outward_sign < 0 else [face_coord - 0.34, face_coord]
    # Glass plane sits recessed 0.14m from exterior face (center of 0.34m wall -> 0 SAT & 0 blocked glazing!)
    g_coord = face_coord - outward_sign * 0.14
    f_out = face_coord - outward_sign * 0.04
    f_in = face_coord - outward_sign * 0.24
    fa, fb = min(f_out, f_in), max(f_out, f_in)
    ft = 0.055

    def box_strip(sa, sb, za, zb, mat, c0=fa, c1=fb):
        if axis == "y":
            mb.add_box(sa, sb, c0, c1, za, zb, mat)
        else:
            mb.add_box(c0, c1, sa, sb, za, zb, mat)

    def glass_quad(sa, sb, za, zb, mat="HARR_ClearGlass"):
        if axis == "y":
            if outward_sign > 0:
                mb.add_quad((sb, g_coord, za), (sa, g_coord, za), (sa, g_coord, zb), (sb, g_coord, zb), mat)
            else:
                mb.add_quad((sa, g_coord, za), (sb, g_coord, za), (sb, g_coord, zb), (sa, g_coord, zb), mat)
        else:
            if outward_sign > 0:
                mb.add_quad((g_coord, sa, za), (g_coord, sb, za), (g_coord, sb, zb), (g_coord, sa, zb), mat)
            else:
                mb.add_quad((g_coord, sb, za), (g_coord, sa, za), (g_coord, sa, zb), (g_coord, sb, zb), mat)

    # F1 recessed aluminum window in limestone plinth (Z = 0.95..2.45)
    if z_base_f1:
        box_strip(s0, s0 + ft, 0.95, 2.45, "HARR_AlumFrame")
        box_strip(s1 - ft, s1, 0.95, 2.45, "HARR_AlumFrame")
        box_strip(s0 + ft, s1 - ft, 0.95, 0.95 + ft, "HARR_AlumFrame")
        box_strip(s0 + ft, s1 - ft, 2.45 - ft, 2.45, "HARR_AlumFrame")
        box_strip(s0 + ft, s1 - ft, 1.68, 1.72, "HARR_AlumFrame")
        glass_quad(s0 + ft, s1 - ft, 0.95 + ft, 1.68)
        glass_quad(s0 + ft, s1 - ft, 1.72, 2.45 - ft)

    # F2..F8 continuous ribbon: vertical aluminum side mullions + alternating sky-blue spandrel & 3-pane awning glass!
    start_fl = 1 if skip_lower_f2 else 0
    z_bot = Z_WT + start_fl * FL_H
    z_top = Z_TOWER_ROOF - 0.30
    box_strip(s0, s0 + ft, z_bot, z_top, "HARR_AlumFrame")
    box_strip(s1 - ft, s1, z_bot, z_top, "HARR_AlumFrame")
    sp_a = face_coord - outward_sign * 0.08
    sp_b = face_coord - outward_sign * 0.22
    sa0, sa1 = min(sp_a, sp_b), max(sp_a, sp_b)

    for fl in range(start_fl, 7):
        zf = Z_WT + fl * FL_H
        z_sp_top = zf + 0.86
        z_gl_top = min(zf + FL_H - 0.048, z_top - ft - 0.008)
        # Signature Harrison sky-blue porcelain enamel spandrel panel (strictly recessed 2cm from mullion planes -> 0 SAT!)
        box_strip(s0 + ft, s1 - ft, zf, z_sp_top, "HARR_BlueSpandrel", sa0, sa1)
        box_strip(s0 + ft, s1 - ft, z_sp_top, z_sp_top + 0.044, "HARR_AlumFrame")
        box_strip(s0 + ft, s1 - ft, z_gl_top, z_gl_top + 0.040, "HARR_AlumFrame")
        # 3-tier horizontal awning window transoms (matches purdue_harrison_facade_window_detail.jpg 1:1!)
        gh = z_gl_top - (z_sp_top + 0.044)
        zm1 = z_sp_top + 0.044 + gh * 0.33
        zm2 = z_sp_top + 0.044 + gh * 0.67
        box_strip(s0 + ft, s1 - ft, zm1 - 0.018, zm1 + 0.018, "HARR_AlumFrame")
        box_strip(s0 + ft, s1 - ft, zm2 - 0.018, zm2 + 0.018, "HARR_AlumFrame")
        # Clear single-sheet glass in each of the 3 awning panes (0 SAT with transoms!)
        glass_quad(s0 + ft, s1 - ft, z_sp_top + 0.044, zm1 - 0.018)
        glass_quad(s0 + ft, s1 - ft, zm1 + 0.018, zm2 - 0.018)
        glass_quad(s0 + ft, s1 - ft, zm2 + 0.018, z_gl_top)


def _build_tower(mb, is_north):
    """Build one complete 8-story residential tower with punched limestone/brick facades & dual LiDAR penthouses."""
    y0, y1 = (NT_Y0, NT_Y1) if is_north else (ST_Y0, ST_Y1)
    t_w = 0.34
    x0, x1 = TOWER_X0, TOWER_X1

    # 1. Long outer & inner facades (16 vertical window/blue-spandrel ribbons on BOTH faces!)
    for side in ("north", "south"):
        is_inner = (is_north and side == "south") or ((not is_north) and side == "north")
        pos = (y1 - t_w) if side == "north" else y0
        face = y1 if side == "north" else y0
        out_sgn = 1.0 if side == "north" else -1.0

        f1_ops, up_ops = [], []
        for bc in BAY_CENTERS:
            ba, bb = bc - BAY_W * 0.5, bc + BAY_W * 0.5
            # Keep lower bays clear where West Bridge (-8.5..-2.5) and East Glazed Entrance (+14.0..+24.2) join tower!
            in_bridge = is_inner and ((-9.0 <= bc <= -2.0) or (13.4 <= bc <= 24.8))
            if not in_bridge:
                f1_ops.append((ba, bb, 0.95, 2.45))
                up_ops.append((ba, bb, Z_WT, Z_TOWER_ROOF - 0.30))
                _add_window_ribbon(mb, "y", face, out_sgn, ba, bb, z_base_f1=True, skip_lower_f2=False)
            else:
                # Above bridge roof (Z >= 5.75), continue vertical ribbon cleanly on F3..F8!
                up_ops.append((ba, bb, Z_WT + FL_H, Z_TOWER_ROOF - 0.30))
                _add_window_ribbon(mb, "y", face, out_sgn, ba, bb, z_base_f1=False, skip_lower_f2=True)
        # Ground floor doorway openings into West & East connector bridges (so circulation is 100% walkable!)
        if is_inner:
            f1_ops.append((-7.2, -3.8, 0.0, 2.75))
            f1_ops.append((16.5, 21.8, 0.0, 3.00))

        # Indiana Bedford limestone ground plinth (F1) + water-table sill + variegated Purdue brick upper shaft (F2..F8)
        add_wall_with_openings(mb, "y", pos, t_w, x0, x1, 0.0, Z_F1, f1_ops, "HARR_Limestone")
        # Projecting limestone water-table sill course (strictly proud by 6cm, 0 SAT!)
        if out_sgn > 0:
            mb.add_box(x0 - 0.06, x1 + 0.06, y1 - t_w, y1 + 0.06, Z_F1, Z_WT, "HARR_Limestone")
        else:
            mb.add_box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y0 + t_w, Z_F1, Z_WT, "HARR_Limestone")
        add_wall_with_openings(mb, "y", pos, t_w, x0, x1, Z_WT, Z_TOWER_ROOF, up_ops, "HARR_Brick")

    # 2. Narrow East & West tower end walls (1 offset vertical window/spandrel ribbon per end wall, photo-accurate!)
    ry0, ry1 = (y1 - 5.10, y1 - 3.60) if is_north else (y0 + 3.60, y0 + 5.10)
    for side in ("east", "west"):
        pos = (x1 - t_w) if side == "east" else x0
        face = x1 if side == "east" else x0
        out_sgn = 1.0 if side == "east" else -1.0
        add_wall_with_openings(mb, "x", pos, t_w, y0 + t_w, y1 - t_w, 0.0, Z_F1, [(ry0, ry1, 0.95, 2.45)], "HARR_Limestone")
        if out_sgn > 0:
            mb.add_box(x1 - t_w, x1 + 0.06, y0 + t_w, y1 - t_w, Z_F1, Z_WT, "HARR_Limestone")
        else:
            mb.add_box(x0 - 0.06, x0 + t_w, y0 + t_w, y1 - t_w, Z_F1, Z_WT, "HARR_Limestone")
        add_wall_with_openings(mb, "x", pos, t_w, y0 + t_w, y1 - t_w, Z_WT, Z_TOWER_ROOF, [(ry0, ry1, Z_WT, Z_TOWER_ROOF - 0.30)], "HARR_Brick")
        _add_window_ribbon(mb, "x", face, out_sgn, ry0, ry1, z_base_f1=True, skip_lower_f2=False)

    # Signature 3D brushed-aluminum 'HARRISON HALL' lettering on North Tower East brick facade + red FDC standpipe!
    if is_north:
        _add_3d_letters_harrison_hall(mb, x1, y0 + 4.35, 6.45, char_h=0.46)
        # Red Fire Department Connection standpipe at base of North Tower East wall (visible in harrison_arch_photo.jpg!)
        mb.add_cyl(x1 + 0.35, y0 + 3.80, 0.09, 0.0, 0.72, "HARR_FireRed", segs=10)
        mb.add_cyl(x1 + 0.35, y0 + 3.80, 0.11, 0.72, 0.78, "HARR_FireRed", segs=10)

    # 3. Watertight White TPO Roof Deck + Limestone Parapet Coping (Z = 20.60..21.15)
    mb.add_box(x0 + t_w, x1 - t_w, y0 + t_w, y1 - t_w, Z_TOWER_ROOF - 0.16, Z_TOWER_ROOF, "HARR_RoofWhiteTPO")
    # 4 perimeter parapet walls + pale limestone coping caps
    mb.add_box(x0, x1, y0, y0 + t_w, Z_TOWER_ROOF, Z_TOWER_ROOF + 0.35, "HARR_Brick")
    mb.add_box(x0, x1, y1 - t_w, y1, Z_TOWER_ROOF, Z_TOWER_ROOF + 0.35, "HARR_Brick")
    mb.add_box(x0, x0 + t_w, y0 + t_w, y1 - t_w, Z_TOWER_ROOF, Z_TOWER_ROOF + 0.35, "HARR_Brick")
    mb.add_box(x1 - t_w, x1, y0 + t_w, y1 - t_w, Z_TOWER_ROOF, Z_TOWER_ROOF + 0.35, "HARR_Brick")
    mb.add_box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y0 + t_w + 0.05, Z_TOWER_ROOF + 0.35, Z_TOWER_ROOF + 0.45, "HARR_Limestone")
    mb.add_box(x0 - 0.05, x1 + 0.05, y1 - t_w - 0.05, y1 + 0.05, Z_TOWER_ROOF + 0.35, Z_TOWER_ROOF + 0.45, "HARR_Limestone")
    mb.add_box(x0 - 0.05, x0 + t_w + 0.05, y0 + t_w + 0.05, y1 - t_w - 0.05, Z_TOWER_ROOF + 0.35, Z_TOWER_ROOF + 0.45, "HARR_Limestone")
    mb.add_box(x1 - t_w - 0.05, x1 + 0.05, y0 + t_w + 0.05, y1 - t_w - 0.05, Z_TOWER_ROOF + 0.35, Z_TOWER_ROOF + 0.45, "HARR_Limestone")

    # 4. LiDAR & sv_08 Verified Dual Rooftop Penthouses (Z = 20.75..26.05 m!)
    py0, py1 = (y0 + 2.40, y1 - 2.40)
    # West enclosed elevator/stairhead pier (X = -5.50..+1.50, Z = 20.75..25.95)
    mb.add_box(-5.50, 1.50, py0, py1, Z_TOWER_ROOF, 25.95, "HARR_FlutedMetal")
    mb.add_box(-5.58, 1.58, py0 - 0.08, py1 + 0.08, 25.95, 26.08, "HARR_Limestone")
    # Central open structural cooling-tower pergola frame w/ recessed chillers (strictly clear of penthouse copings -> 0 SAT!)
    for xp in (1.70, 5.60, 9.50, 13.40, 17.00):
        mb.add_box(xp, xp + 0.30, py0, py0 + 0.30, Z_TOWER_ROOF, 25.85, "HARR_AlumFrame")
        mb.add_box(xp, xp + 0.30, py1 - 0.30, py1, Z_TOWER_ROOF, 25.85, "HARR_AlumFrame")
    mb.add_box(1.66, 17.34, py0, py0 + 0.32, 25.85, 26.08, "HARR_AlumFrame")
    mb.add_box(1.66, 17.34, py1 - 0.32, py1, 25.85, 26.08, "HARR_AlumFrame")
    for xp in (3.6, 7.6, 11.4, 15.3):
        mb.add_box(xp - 0.14, xp + 0.14, py0 + 0.32, py1 - 0.32, 25.87, 26.05, "HARR_AlumFrame")
    # Recessed louvered cooling towers inside structural frame
    for xch in (4.8, 9.6, 14.2):
        mb.add_box(xch - 1.6, xch + 1.6, py0 + 1.1, py1 - 1.1, Z_TOWER_ROOF, 23.85, "HARR_DarkSteel")
        mb.add_cyl(xch, (py0 + py1) * 0.5, 1.05, 23.85, 24.35, "HARR_AlumFrame", segs=12)
    # East enclosed mechanical penthouse (X = +17.50..+29.00, Z = 20.75..25.35, matches 2018 LiDAR 25.25-25.49m!)
    mb.add_box(17.50, 29.00, py0, py1, Z_TOWER_ROOF, 25.25, "HARR_FlutedMetal")
    mb.add_box(17.42, 29.08, py0 - 0.08, py1 + 0.08, 25.25, 25.38, "HARR_Limestone")
    # Slatted HVAC louvers on East mechanical house front/back faces
    for ly in (py0 - 0.04, py1 + 0.01):
        for kz in range(5):
            zl = 21.8 + kz * 0.42
            mb.add_box(19.2, 27.2, ly, ly + 0.03, zl, zl + 0.16, "HARR_DarkSteel")
    # Small exhaust curbs on West open roof deck (visible in Esri z19!)
    for xv in (-24.0, -17.5, -11.5):
        mb.add_box(xv - 0.9, xv + 0.9, (y0 + y1) * 0.5 - 0.9, (y0 + y1) * 0.5 + 0.9, Z_TOWER_ROOF, Z_TOWER_ROOF + 0.85, "HARR_AlumFrame")


def _build_breeze_block_screen(mb):
    """Build the iconic 8-bay 3D mid-century precast concrete breeze-block solar screen facing MacArthur Dr East!"""
    # Exact photo match to purdue_harrison_exterior_hero.jpg & sv_01_east_macarthur_center.jpg:
    # 8 vertical bays spanning Y = -18.80..+18.80 at X = 29.00..29.26 (0.55m proud of recessed glazed pavilion wall!)
    xs0, xs1 = 29.00, 29.26
    z_bot, z_top = 0.65, 5.95
    # North & South smooth Indiana limestone end wing piers framing the solar screen (capped cleanly below fascia -> 0 SAT!)
    mb.add_box(CEN_X1, 29.40, CEN_Y0, CEN_Y0 + 0.70, 0.0, 5.95, "HARR_Limestone")
    mb.add_box(CEN_X1, 29.40, CEN_Y1 - 0.70, CEN_Y1, 0.0, 5.95, "HARR_Limestone")
    # Continuous pale limestone overhang fascia beam crowning the entire 8-bay solar screen!
    mb.add_box(CEN_X1, 29.46, CEN_Y0 - 0.06, CEN_Y1 + 0.06, 5.95, 6.32, "HARR_Limestone")
    # Ground-level limestone curb plinth under screen
    mb.add_box(xs0 - 0.06, xs1 + 0.06, CEN_Y0 + 0.70, CEN_Y1 - 0.70, 0.0, z_bot, "HARR_Limestone")

    _build_screen_panels(mb)


def _build_screen_panels(mb):
    """8 separate perforated block panels with a blue window slot and a brick pier between each.

    Traced from purdue_harrison_exterior_hero.jpg: each panel is 4 blocks wide by 6 high, and the
    gap between panels is about 0.37 of a panel. Each block has a middle bar with a stub up on one
    side and down on the other.
    """
    xs0, xs1 = 29.00, 29.24
    z_bot, z_top = 0.65, 5.95
    n, gap = 8, 1.30
    y0 = -18.70
    width = (37.40 - (n - 1) * gap) / n
    mat = "HARR_BreezeConcrete"
    for i in range(n):
        a = y0 + i * (width + gap)
        cw, ch = width / 4.0, (z_top - z_bot) / 6.0
        for c in range(5):  # upright ribs, thinner at the panel edges
            yc = a + c * cw
            mb.add_box(xs0, xs1, max(a, yc - 0.07), min(a + width, yc + 0.07), z_bot, z_top, mat)
        for r in range(7):  # shelves, set back slightly from the ribs
            zc = z_bot + r * ch
            mb.add_box(xs0, xs1 - 0.012, a, a + width, max(z_bot, zc - 0.07), min(z_top, zc + 0.07), mat)
        for c in range(4):
            for r in range(6):
                left, right = a + c * cw + 0.07, a + (c + 1) * cw - 0.07
                bot, top = z_bot + r * ch + 0.07, z_bot + (r + 1) * ch - 0.07
                mid = 0.5 * (bot + top)
                mb.add_box(xs0 + 0.05, xs1 - 0.03, left, right, mid - 0.06, mid + 0.06, mat)
                up = left + 0.62 * (right - left)
                down = left + 0.38 * (right - left)
                mb.add_box(xs0 + 0.05, xs1 + 0.015, up - 0.065, up + 0.065, mid - 0.06, top, mat)
                mb.add_box(xs0 + 0.05, xs1 + 0.015, down - 0.065, down + 0.065, bot, mid + 0.06, mat)
    # what shows through each gap, on the face of the recessed wall (X = 28.45)
    for i in range(1, n):
        b = y0 + i * (width + gap)
        a = b - gap
        s = a + 0.55
        mb.add_box(28.45, 28.56, s, b, z_bot, z_top, "HARR_Brick")
        mb.add_box(28.45, 28.50, a, s, z_bot, 2.30, "HARR_SlotBlue")
        mb.add_box(28.45, 28.48, a, s, 2.30, z_top, "HARR_DarkGlass")
        for z in (2.30, 3.55, 4.75):
            mb.add_box(28.45, 28.52, a, s, z - 0.035, z + 0.035, "HARR_AlumFrame")


def _build_center_pavilion_and_connectors(mb):
    """Build 2-story Center Pavilion, central fluted rooftop monitor, SW service wing & dual N/S connector bridges."""
    t_w = 0.34
    # 1. East recessed curtain wall behind breeze-block screen (X = 28.11..28.45, 8 wide glazed bays!)
    e_ops = []
    for bi in range(8):
        ya = -18.40 + bi * 4.65 + 0.25
        yb = ya + 4.05
        e_ops.append((ya, yb, 0.72, 5.42))
        # Slim vertical & horizontal anodized aluminum mullions + single-sheet clear glass
        gx = 28.28
        mb.add_box(28.15, 28.41, ya, ya + 0.06, 0.72, 5.42, "HARR_DarkTealSteel")
        mb.add_box(28.15, 28.41, yb - 0.06, yb, 0.72, 5.42, "HARR_DarkTealSteel")
        mb.add_box(28.15, 28.41, ya + 0.06, yb - 0.06, 0.72, 0.78, "HARR_DarkTealSteel")
        mb.add_box(28.15, 28.41, ya + 0.06, yb - 0.06, 5.36, 5.42, "HARR_DarkTealSteel")
        mb.add_box(28.15, 28.41, ya + 0.06, yb - 0.06, 3.02, 3.10, "HARR_DarkTealSteel")
        ymid = 0.5 * (ya + yb)
        mb.add_box(28.15, 28.41, ymid - 0.03, ymid + 0.03, 0.78, 3.02, "HARR_DarkTealSteel")
        mb.add_box(28.15, 28.41, ymid - 0.03, ymid + 0.03, 3.10, 5.36, "HARR_DarkTealSteel")
        mb.add_quad((gx, ya + 0.06, 0.78), (gx, ymid - 0.03, 0.78), (gx, ymid - 0.03, 3.02), (gx, ya + 0.06, 3.02), "HARR_ClearGlass")
        mb.add_quad((gx, ymid + 0.03, 0.78), (gx, yb - 0.06, 0.78), (gx, yb - 0.06, 3.02), (gx, ymid + 0.03, 3.02), "HARR_ClearGlass")
        mb.add_quad((gx, ya + 0.06, 3.10), (gx, ymid - 0.03, 3.10), (gx, ymid - 0.03, 5.36), (gx, ya + 0.06, 5.36), "HARR_ClearGlass")
        mb.add_quad((gx, ymid + 0.03, 3.10), (gx, yb - 0.06, 3.10), (gx, yb - 0.06, 5.36), (gx, ymid + 0.03, 5.36), "HARR_ClearGlass")
    add_wall_with_openings(mb, "x", 28.11, t_w, CEN_Y0, CEN_Y1, 0.0, Z_CEN_ROOF, e_ops, "HARR_Brick")
    _build_breeze_block_screen(mb)

    # 2. North & South Center Pavilion walls (Y = ±19.50) w/ courtyard windows + connector openings!
    for sgn in (1, -1):
        py = (CEN_Y1 - t_w) if sgn > 0 else CEN_Y0
        gy = (CEN_Y1 - 0.17) if sgn > 0 else (CEN_Y0 + 0.17)
        ops = [
            (-7.2, -3.8, 0.0, 2.80),    # West bridge passage
            (15.2, 22.8, 0.0, 3.40),    # East glazed entrance passage
            (-0.5, 11.5, 0.90, 4.40),   # Panoramic courtyard overlook glazing!
        ]
        if sgn > 0:
            # Frosted ADA restroom privacy window on NW Center Pavilion (full 4-sided aluminum jambs -> 0 raw brick reveal!)
            ops.append((-21.0, -16.5, 1.55, 3.15))
            mb.add_box(-21.0, -16.5, py, py + t_w, 1.55, 1.61, "HARR_AlumFrame")
            mb.add_box(-21.0, -16.5, py, py + t_w, 3.09, 3.15, "HARR_AlumFrame")
            mb.add_box(-21.0, -20.92, py, py + t_w, 1.61, 3.09, "HARR_AlumFrame")
            mb.add_box(-16.58, -16.50, py, py + t_w, 1.61, 3.09, "HARR_AlumFrame")
            mb.add_quad((-16.58, gy, 1.61), (-20.92, gy, 1.61), (-20.92, gy, 3.09), (-16.58, gy, 3.09), "HARR_FrostedGlass")
        add_wall_with_openings(mb, "y", py, t_w, CEN_X0, 28.11, 0.0, Z_CEN_ROOF, ops, "HARR_Brick")
        # Courtyard panoramic glazing mullions + clear glass
        mb.add_box(-0.5, 11.5, py + 0.05, py + t_w - 0.05, 0.90, 0.96, "HARR_AlumFrame")
        mb.add_box(-0.5, 11.5, py + 0.05, py + t_w - 0.05, 4.34, 4.40, "HARR_AlumFrame")
        for k in range(5):
            xm = -0.5 + k * 3.0
            mb.add_box(xm - 0.035, xm + 0.035, py + 0.05, py + t_w - 0.05, 0.96, 4.34, "HARR_AlumFrame")
            if k < 4:
                xa, xb = xm + 0.035, xm + 3.0 - 0.035
                if sgn > 0:
                    mb.add_quad((xb, gy, 0.96), (xa, gy, 0.96), (xa, gy, 4.34), (xb, gy, 4.34), "HARR_ClearGlass")
                else:
                    mb.add_quad((xa, gy, 0.96), (xb, gy, 0.96), (xb, gy, 4.34), (xa, gy, 4.34), "HARR_ClearGlass")

    # 3. West Center Pavilion Wall (clerestory strictly inside Central Laundry Y=0.5..7.8 -> never enters 1F ADA Restroom!)
    add_wall_with_openings(mb, "x", CEN_X0, t_w, -3.50, CEN_Y1 - t_w, 0.0, Z_CEN_ROOF, [
        (0.5, 7.70, 2.20, 4.20),  # High laundry clerestory window
    ], "HARR_Brick")
    # Clerestory glazing on West wall (4-sided aluminum jambs + 3 bays)
    mb.add_box(CEN_X0 + 0.04, CEN_X0 + t_w - 0.04, 0.5, 7.70, 2.20, 2.26, "HARR_AlumFrame")
    mb.add_box(CEN_X0 + 0.04, CEN_X0 + t_w - 0.04, 0.5, 7.70, 4.14, 4.20, "HARR_AlumFrame")
    for k in range(4):
        ya = 0.5 + k * 2.40
        mb.add_box(CEN_X0 + 0.04, CEN_X0 + t_w - 0.04, ya - 0.03 if k == 3 else ya, ya + 0.03 if k == 3 else ya + 0.06, 2.26, 4.14, "HARR_AlumFrame")
        if k < 3:
            mb.add_quad((CEN_X0 + 0.17, ya + 2.34, 2.26), (CEN_X0 + 0.17, ya + 0.06, 2.26),
                        (CEN_X0 + 0.17, ya + 0.06, 4.14), (CEN_X0 + 0.17, ya + 2.34, 4.14), "HARR_ClearGlass")

    # SW Service Wing & West Loading Dock (GIS FID 85 exact stepped West profile!)
    mb.add_box(SW_X0, CEN_X0, SW_Y0, SW_Y0 + t_w, 0.0, Z_SW_ROOF, "HARR_Brick")
    mb.add_box(SW_X0, CEN_X0, SW_Y1 - t_w, SW_Y1, 0.0, Z_SW_ROOF, "HARR_Brick")
    add_wall_with_openings(mb, "x", SW_X0, t_w, SW_Y0 + t_w, SW_Y1 - t_w, 0.0, Z_SW_ROOF, [
        (-15.5, -11.5, 0.85, 3.65),  # Recessed overhead roll-up service delivery door!
    ], "HARR_Brick")
    mb.add_box(SW_X0 + 0.12, SW_X0 + 0.28, -15.5, -11.5, 0.85, 3.65, "HARR_FlutedMetal")
    mb.add_box(SW_X0 - 1.45, SW_X0, -16.2, -10.8, 0.025, 0.85, "HARR_Concrete")  # concrete loading dock platform ON apron
    mb.add_box(DOCK_X0, SW_X0, DOCK_Y0, DOCK_Y1, 0.025, 4.60, "HARR_Limestone")  # GIS stepped service vestibule bump
    mb.add_box(SW_X0 + t_w, CEN_X0, SW_Y0 + t_w, SW_Y1 - t_w, Z_SW_ROOF - 0.16, Z_SW_ROOF, "HARR_RoofEPDM")
    mb.add_box(SW_X0 - 0.05, CEN_X0, SW_Y0 - 0.05, SW_Y1 + 0.05, Z_SW_ROOF, Z_SW_ROOF + 0.12, "HARR_Limestone")

    # 4. Center Pavilion Dark EPDM Roof Deck + Limestone Coping + Central Fluted Silver-White Monitor (Z = 6.20..9.95 m!)
    mb.add_box(CEN_X0 + t_w, 28.11, CEN_Y0 + t_w, CEN_Y1 - t_w, Z_CEN_ROOF - 0.16, Z_CEN_ROOF, "HARR_RoofEPDM")
    mb.add_box(CEN_X0 - 0.05, 28.11, CEN_Y0 - 0.05, CEN_Y0 + t_w + 0.05, Z_CEN_ROOF, Z_CEN_ROOF + 0.14, "HARR_Limestone")
    mb.add_box(CEN_X0 - 0.05, 28.11, CEN_Y1 - t_w - 0.05, CEN_Y1 + 0.05, Z_CEN_ROOF, Z_CEN_ROOF + 0.14, "HARR_Limestone")
    mb.add_box(CEN_X0 - 0.05, CEN_X0 + t_w + 0.05, CEN_Y0 + t_w + 0.05, CEN_Y1 - t_w - 0.05, Z_CEN_ROOF, Z_CEN_ROOF + 0.14, "HARR_Limestone")
    # Prominent square fluted vertical-rib rooftop monitor (exact 2018 LiDAR 9.95 m + sv_01 & hero photo!)
    mx0, mx1, my0, my1 = -8.50, 9.50, -7.50, 10.50
    mb.add_box(mx0, mx1, my0, my1, Z_CEN_ROOF, Z_MON_TOP - 0.12, "HARR_FlutedMetal")
    mb.add_box(mx0 - 0.08, mx1 + 0.08, my0 - 0.08, my1 + 0.08, Z_MON_TOP - 0.12, Z_MON_TOP, "HARR_Limestone")
    # Vertical corrugated aluminum ribs around all 4 sides of the monitor!
    for yrib in [my0 + 0.4 + k * 0.65 for k in range(27)]:
        mb.add_box(mx1, mx1 + 0.05, yrib, yrib + 0.12, Z_CEN_ROOF + 0.05, Z_MON_TOP - 0.16, "HARR_AlumFrame")
        mb.add_box(mx0 - 0.05, mx0, yrib, yrib + 0.12, Z_CEN_ROOF + 0.05, Z_MON_TOP - 0.16, "HARR_AlumFrame")
    for xrib in [mx0 + 0.4 + k * 0.65 for k in range(27)]:
        mb.add_box(xrib, xrib + 0.12, my1, my1 + 0.05, Z_CEN_ROOF + 0.05, Z_MON_TOP - 0.16, "HARR_AlumFrame")
        mb.add_box(xrib, xrib + 0.12, my0 - 0.05, my0, Z_CEN_ROOF + 0.05, Z_MON_TOP - 0.16, "HARR_AlumFrame")

    # 5. Dual North & South Connector Bridges + Iconic NE & SE Glazed Entrance Pavilions!
    for sgn in (1, -1):
        by0, by1 = (CEN_Y1, NT_Y0) if sgn > 0 else (ST_Y1, CEN_Y0)
        # West enclosed brick/glazed bridge (X = -8.50..-2.50, Z = 0..5.45; roof EPDM strictly inside brick walls -> 0 SAT!)
        mb.add_box(-8.50, -8.16, by0, by1, 0.0, 5.45, "HARR_Brick")
        add_wall_with_openings(mb, "x", -2.84, 0.34, by0, by1, 0.0, 5.45, [(by0 + 1.4, by1 - 1.4, 0.90, 3.60)], "HARR_Brick")
        mb.add_quad((-2.67, by0 + 1.4, 0.90), (-2.67, by1 - 1.4, 0.90), (-2.67, by1 - 1.4, 3.60), (-2.67, by0 + 1.4, 3.60), "HARR_ClearGlass")
        mb.add_box(-8.16, -2.84, by0, by1, 5.25, 5.45, "HARR_RoofEPDM")
        mb.add_box(-8.55, -2.45, by0 + 0.02, by1 - 0.02, 5.45, 5.56, "HARR_Limestone")

        # EAST GLAZED ENTRANCE PAVILION (X = +14.00..+24.20, Z = 0..4.85 — 1:1 match to harrison_arch_photo.jpg!)
        ex0, ex1 = 14.00, 24.20
        # West courtyard glazed wall of entrance pavilion
        mb.add_box(ex0, ex0 + 0.14, by0, by1, 0.0, 0.70, "HARR_Limestone")
        mb.add_box(ex0, ex0 + 0.14, by0, by1, 4.20, 4.85, "HARR_Limestone")
        for km in range(5):
            ym = by0 + km * ((by1 - by0) / 4.0)
            mb.add_box(ex0 + 0.02, ex0 + 0.12, ym - 0.04, ym + 0.04, 0.70, 4.20, "HARR_AlumFrame")
            if km < 4:
                ya, yb = ym + 0.04, by0 + (km + 1) * ((by1 - by0) / 4.0) - 0.04
                mb.add_quad((ex0 + 0.07, yb, 0.70), (ex0 + 0.07, ya, 0.70), (ex0 + 0.07, ya, 4.20), (ex0 + 0.07, yb, 4.20), "HARR_ClearGlass")
        # East full-height white/silver aluminum curtain-wall entrance storefront + double doors!
        ey_c = 0.5 * (by0 + by1)
        mb.add_box(ex1 - 0.12, ex1, by0, by1, 4.15, 4.35, "HARR_Limestone")
        mb.add_box(ex1 - 0.12, ex1 + 1.35, by0, by1, 4.35, 4.85, "HARR_Limestone")  # projecting limestone entry overhang!
        # Roof deck strictly inside limestone fascia (0 SAT!)
        mb.add_box(ex0 + 0.14, ex1 - 0.12, by0 + 0.02, by1 - 0.02, 4.65, 4.85, "HARR_RoofEPDM")
        # Storefront framing & double glazed entry doors (transom inset 1cm from mullion planes -> 0 SAT!)
        mb.add_box(ex1 - 0.12, ex1, by0, by1, 0.0, 0.65, "HARR_Limestone")
        mb.add_box(ex1 - 0.09, ex1 - 0.03, by0, by1, 3.05, 3.13, "HARR_AlumFrame")  # door transom bar
        mull_ys = [by0 + 0.08, ey_c - 2.90, ey_c - 1.10, ey_c, ey_c + 1.10, ey_c + 2.90, by1 - 0.08]
        for mi, ym in enumerate(mull_ys):
            mb.add_box(ex1 - 0.10, ex1 - 0.02, ym - 0.045, ym + 0.045, 0.65, 4.15, "HARR_AlumFrame")
            if mi < len(mull_ys) - 1:
                ya, yb = ym + 0.045, mull_ys[mi + 1] - 0.045
                mb.add_quad((ex1 - 0.06, ya, 0.65), (ex1 - 0.06, yb, 0.65), (ex1 - 0.06, yb, 3.05), (ex1 - 0.06, ya, 3.05), "HARR_ClearGlass")
                mb.add_quad((ex1 - 0.06, ya, 3.13), (ex1 - 0.06, yb, 3.13), (ex1 - 0.06, yb, 4.15), (ex1 - 0.06, ya, 4.15), "HARR_ClearGlass")
        # Double glass door push-bars (center bays)
        mb.add_box(ex1 + 0.02, ex1 + 0.06, ey_c - 0.95, ey_c - 0.12, 1.55, 1.61, "HARR_Chrome")
        mb.add_box(ex1 + 0.02, ex1 + 0.06, ey_c + 0.12, ey_c + 0.95, 1.55, 1.61, "HARR_Chrome")
        # 5 wide concrete entry steps rising from East plaza + brushed-steel tubular handrails!
        mb.add_box(ex1, ex1 + 1.60, by0 + 0.60, by1 - 0.60, 0.0, 0.65, "HARR_Concrete")
        for si in range(5):
            sx0 = ex1 + 1.60 + si * 0.36
            sh = 0.65 - (si + 1) * 0.13
            if sh > 0.01:
                mb.add_box(sx0, sx0 + 0.36, by0 + 0.80, by1 - 0.80, 0.0, sh, "HARR_Concrete")
        # 3 brushed-steel handrail lines (left, center, right of steps!)
        for yr in (by0 + 1.15, ey_c, by1 - 1.15):
            mb.add_cyl(ex1 + 1.55, yr, 0.025, 0.65, 1.58, "HARR_Chrome", segs=8)
            mb.add_cyl(ex1 + 3.25, yr, 0.025, 0.0, 0.98, "HARR_Chrome", segs=8)
            mb.add_quad((ex1 + 1.55, yr - 0.02, 1.54), (ex1 + 3.25, yr - 0.02, 0.94),
                        (ex1 + 3.25, yr - 0.02, 0.99), (ex1 + 1.55, yr - 0.02, 1.59), "HARR_Chrome")
            mb.add_quad((ex1 + 3.25, yr + 0.02, 0.94), (ex1 + 1.55, yr + 0.02, 1.54),
                        (ex1 + 1.55, yr + 0.02, 1.59), (ex1 + 3.25, yr + 0.02, 0.99), "HARR_Chrome")


def _build_site_and_landscape(mb):
    """Build tight crisp site apron, East MacArthur entrance plazas, boxwood hedges, bike racks & shade trees."""
    # Tight grass site ground strictly below interior floor slab (-0.06..-0.015 -> zero grass leak indoors!)
    mb.add_box(-38.5, 44.5, -47.5, 47.5, -0.06, -0.015, "HARR_LawnGrass")
    # East MacArthur Entrance Plazas & Cross-Walkways (strictly outside building perimeter -> 0 SAT!)
    mb.add_box(24.25, 34.48, 19.55, 30.45, -0.015, 0.02, "HARR_Concrete")   # NE Main Entrance Plaza
    mb.add_box(24.25, 34.48, -30.45, -19.55, -0.015, 0.02, "HARR_Concrete") # SE Courtyard Entrance Plaza
    mb.add_box(34.50, 38.50, -30.45, 30.45, -0.015, 0.02, "HARR_Concrete")  # Central N-S Mall Walkway (clear of towers!)
    mb.add_box(36.32, 38.50, 30.52, 45.50, -0.015, 0.02, "HARR_Concrete")   # North Mall extension
    mb.add_box(36.32, 38.50, -45.50, -30.52, -0.015, 0.02, "HARR_Concrete") # South Mall extension
    mb.add_box(-37.80, -32.22, -22.50, 22.50, -0.015, 0.02, "HARR_Concrete")# West Service Apron (clear of SW wing!)
    # Sunlit Open-Air North & South Inner Courtyard walkways + slatted oak courtyard benches!
    for sgn in (1, -1):
        cy_c = 25.0 * sgn
        mb.add_box(-2.4, 13.9, cy_c - 1.2, cy_c + 1.2, -0.015, 0.02, "HARR_Concrete")
        for bx in (2.2, 9.2):
            mb.add_box(bx - 0.85, bx + 0.85, cy_c + 1.45, cy_c + 1.95, 0.42, 0.48, "HARR_OakWood")
            mb.add_box(bx - 0.75, bx - 0.65, cy_c + 1.50, cy_c + 1.90, 0.0, 0.42, "HARR_DarkSteel")
            mb.add_box(bx + 0.65, bx + 0.75, cy_c + 1.50, cy_c + 1.90, 0.0, 0.42, "HARR_DarkSteel")
        add_organic_tree(mb, 5.8, cy_c - 2.6 * sgn, 0.0, height=5.8, crown_r=2.4, seed=11 if sgn > 0 else 17)

    # Trimmed dark-green boxwood foundation hedges along East breeze-block screen & North/South towers!
    add_hedge_row(mb, 29.45, 30.85, -18.8, 18.8, 0.0, h=0.92, seed=3)
    add_hedge_row(mb, 36.45, 37.65, 31.2, 36.8, 0.0, h=0.88, seed=5)
    add_hedge_row(mb, 36.45, 37.65, -36.8, -31.2, 0.0, h=0.88, seed=7)

    # Black U-loop bike racks + realistic hollow-rim bicycles beside North Tower East wall (zero solid grey discs!)
    mb.add_box(38.55, 42.20, 31.50, 42.20, -0.015, 0.025, "HARR_Concrete")
    for k in range(6):
        yb = 32.5 + k * 1.65
        mb.add_cyl(39.2, yb, 0.024, 0.025, 0.80, "HARR_DarkSteel", segs=8)
        mb.add_cyl(40.0, yb, 0.024, 0.025, 0.80, "HARR_DarkSteel", segs=8)
        mb.add_box(39.18, 40.02, yb - 0.024, yb + 0.024, 0.80, 0.85, "HARR_DarkSteel")
        if k % 2 == 0:
            # Hollow 12-segment thin rubber tire/rim rings (r=0.31, tire thickness 0.032m!) + tubular frame & handlebars
            by_w = yb + 0.25
            for wx in (38.95, 40.15):
                r_o, r_i = 0.32, 0.275
                yc0, yc1 = by_w - 0.022, by_w + 0.022
                for si in range(12):
                    a0 = 2.0 * math.pi * si / 12.0
                    a1 = 2.0 * math.pi * ((si + 1) % 12) / 12.0
                    c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
                    # Outer tire face, inner rim face & left/right sidewalls
                    mb.add_quad((wx + r_o * c0, yc0, 0.345 + r_o * s0), (wx + r_o * c1, yc0, 0.345 + r_o * s1),
                                (wx + r_o * c1, yc1, 0.345 + r_o * s1), (wx + r_o * c0, yc1, 0.345 + r_o * s0), "HARR_DarkSteel")
                    mb.add_quad((wx + r_i * c1, yc0, 0.345 + r_i * s1), (wx + r_i * c0, yc0, 0.345 + r_i * s0),
                                (wx + r_i * c0, yc1, 0.345 + r_i * s0), (wx + r_i * c1, yc1, 0.345 + r_i * s1), "HARR_AlumFrame")
                    mb.add_quad((wx + r_i * c0, yc0, 0.345 + r_i * s0), (wx + r_o * c0, yc0, 0.345 + r_o * s0),
                                (wx + r_o * c1, yc0, 0.345 + r_o * s1), (wx + r_i * c1, yc0, 0.345 + r_i * s1), "HARR_DarkSteel")
                    mb.add_quad((wx + r_o * c0, yc1, 0.345 + r_o * s0), (wx + r_i * c0, yc1, 0.345 + r_i * s0),
                                (wx + r_i * c1, yc1, 0.345 + r_i * s1), (wx + r_o * c1, yc1, 0.345 + r_o * s1), "HARR_DarkSteel")
            # Slim bike frame top tube strictly between seat & head tubes (0 SAT!), seat post + saddle & handlebars
            fmat = "HARR_BlueSpandrel" if k == 0 else ("HARR_FireRed" if k == 2 else "HARR_BeddingGold")
            mb.add_box(39.37, 40.03, by_w - 0.015, by_w + 0.015, 0.68, 0.72, fmat)        # top tube (clear of posts!)
            mb.add_cyl(39.35, by_w, 0.016, 0.36, 0.88, fmat, segs=6)                       # seat tube
            mb.add_box(39.25, 39.46, by_w - 0.06, by_w + 0.06, 0.88, 0.92, "HARR_DarkSteel")  # saddle
            mb.add_cyl(40.05, by_w, 0.016, 0.36, 0.90, fmat, segs=6)                       # head/fork stem
            mb.add_box(40.02, 40.08, by_w - 0.24, by_w + 0.24, 0.90, 0.94, "HARR_Chrome")  # handlebars ON TOP of stem

    # Mature deciduous campus shade trees in mulched beds on East MacArthur Quad & South/North lawns
    tree_specs = [
        (40.4,  12.5, 8.8, 3.6, 1),
        (40.8, -10.5, 9.2, 3.8, 2),
        (40.4, -38.5, 7.8, 3.1, 4),
        (-22.0, -46.2, 8.2, 3.2, 6),
        ( 18.0,  46.2, 8.0, 3.2, 8),
    ]
    for tx, ty, th, tr, sd in tree_specs:
        mb.add_cyl(tx, ty, 1.35, -0.015, 0.03, "HARR_Mulch", segs=12)
        add_organic_tree(mb, tx, ty, 0.02, height=th, crown_r=tr, seed=sd)


def build_exterior(mb):
    """Build complete photo-accurate exterior of Benjamin Harrison Hall."""
    _build_tower(mb, is_north=True)
    _build_tower(mb, is_north=False)
    _build_center_pavilion_and_connectors(mb)
    _build_site_and_landscape(mb)
