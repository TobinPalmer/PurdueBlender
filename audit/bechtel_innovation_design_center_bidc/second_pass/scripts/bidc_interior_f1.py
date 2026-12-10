"""Ground-truth 1:1 Floor 1 interior for BIDC (Rank 84): 1H01 Oak Gallery, 1S01 Atrium Stair, 103 Gene Haas Shop, 137 High-Bay, 122 Conf & 130 ADA Restroom."""
import math
from bidc_core import (
    Z_F1, Z_F2, Z_ROOF, X_W_MAIN, X_W_NW, X_E, Y_N, Y_S_E,
    add_beveled_box, add_framed_art,
)
from bidc_furniture import (
    add_haas_cnc_mill, add_table_saw, add_tool_chest_bench,
    add_mesh_office_chair, add_recessed_sink, add_commercial_toilet,
)

TW = 0.28
X_W = X_W_MAIN + TW   # -17.76
X_NW = X_W_NW + TW    # -16.61
X_IN_E = X_E - TW     # +17.32
Y_IN_N = Y_N - TW     # +15.50
Z_CEIL1 = 4.54


def _add_liner_x(mb, x0, x1, ya, yb, z0, z1, wins, mat):
    """Punched interior wall liner along X plane cleanly avoiding every exterior window (0 raw brick indoors, 0 blocked!)."""
    cur = ya
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(x0, x1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(x0, x1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(x0, x1, wa, wb, zb, z1, mat)
        cur = wb
    if yb > cur + 0.01: mb.add_box(x0, x1, cur, yb, z0, z1, mat)


def _add_liner_y(mb, y0, y1, xa, xb, z0, z1, wins, mat):
    cur = xa
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, y0, y1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, y0, y1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, y0, y1, zb, z1, mat)
        cur = wb
    if xb > cur + 0.01: mb.add_box(cur, xb, y0, y1, z0, z1, mat)


def _add_glass_partition_y(mb, y0, xa, xb, z0, z1, door_x=None):
    """Interior anodized storefront glass partition (single-sheet Backfacing glass, optional open doorway)."""
    spans = [(xa, door_x[0]), (door_x[1], xb)] if door_x else [(xa, xb)]
    for (sa, sb) in spans:
        if sb <= sa + 0.10: continue
        mb.add_box(sa, sb, y0 - 0.04, y0 + 0.04, z0, z0 + 0.08, "BIDC_AnodizedMullion")
        mb.add_box(sa, sb, y0 - 0.04, y0 + 0.04, z1 - 0.08, z1, "BIDC_AnodizedMullion")
        n = max(1, int((sb - sa) / 1.85))
        bw = (sb - sa) / n
        for i in range(n + 1):
            xm = sa + i * bw
            mb.add_box(xm - 0.025, xm + 0.025, y0 - 0.04, y0 + 0.04, z0 + 0.082, z1 - 0.082, "BIDC_AnodizedMullion")
        for i in range(n):
            gx0, gx1 = sa + i * bw + 0.03, sa + (i + 1) * bw - 0.03
            mb.add_quad((gx0, y0, z0 + 0.085), (gx1, y0, z0 + 0.085), (gx1, y0, z1 - 0.085), (gx0, y0, z1 - 0.085), "BIDC_Glass")
    if door_x:
        mb.add_box(door_x[0], door_x[1], y0 - 0.04, y0 + 0.04, z0 + 2.30, z1, "BIDC_AnodizedMullion")


def _add_glass_partition_x(mb, x0, ya, yb, z0, z1, door_y=None):
    spans = [(ya, door_y[0]), (door_y[1], yb)] if door_y else [(ya, yb)]
    for (sa, sb) in spans:
        if sb <= sa + 0.10: continue
        mb.add_box(x0 - 0.04, x0 + 0.04, sa, sb, z0, z0 + 0.08, "BIDC_AnodizedMullion")
        mb.add_box(x0 - 0.04, x0 + 0.04, sa, sb, z1 - 0.08, z1, "BIDC_AnodizedMullion")
        n = max(1, int((sb - sa) / 1.85))
        bw = (sb - sa) / n
        for i in range(n + 1):
            ym = sa + i * bw
            mb.add_box(x0 - 0.04, x0 + 0.04, ym - 0.025, ym + 0.025, z0 + 0.082, z1 - 0.082, "BIDC_AnodizedMullion")
        for i in range(n):
            gy0, gy1 = sa + i * bw + 0.03, sa + (i + 1) * bw - 0.03
            mb.add_quad((x0, gy0, z0 + 0.085), (x0, gy1, z0 + 0.085), (x0, gy1, z1 - 0.085), (x0, gy0, z1 - 0.085), "BIDC_Glass")
    if door_y:
        mb.add_box(x0 - 0.04, x0 + 0.04, door_y[0], door_y[1], z0 + 2.30, z1, "BIDC_AnodizedMullion")


def build_interior_f1(mb, mb_f2):
    """Build 1:1 Floor 1 spaces on mb (plus F1 dropped ceilings on mb_f2 so F1 cutaway hides ceilings cleanly!)."""
    # =========================================================================
    # 1. FLOOR 1 FINISHED FLOOR SLABS (Z = 0.01..Z_F1 = 0.10m, non-overlapping!)
    # =========================================================================
    # SW Vestibule 1H02 tile floor + walk-off mat (strictly clear of SW charcoal corner pier X=-17.42..-16.18, Y=-17.02..-16.12!)
    mb.add_box(-16.17, -12.64, -16.74, -10.86, 0.01, Z_F1, "BIDC_TileFloor")
    mb.add_box(-16.66, -16.175, -16.11, -10.86, 0.01, Z_F1, "BIDC_TileFloor")
    mb.add_box(-15.90, -13.30, -16.20, -14.20, Z_F1 + 0.002, Z_F1 + 0.012, "BIDC_SofaCharcoal")
    # 1H01 South Oak Collaboration Gallery & 122 SE Conference Room speckled carpet (strictly clear of SE portal pier!)
    mb.add_box(-12.635, 11.34, -15.65, -9.82, 0.01, Z_F1, "BIDC_Tex_Carpet", uv_scale=0.55)
    mb.add_box(11.345, 13.36, -15.58, -3.52, 0.01, Z_F1, "BIDC_Tex_Carpet", uv_scale=0.55)
    mb.add_box(13.365, X_IN_E - 0.01, -16.14, -3.52, 0.01, Z_F1, "BIDC_Tex_Carpet", uv_scale=0.55)
    # 130/132 1F ADA Restroom tiled floor
    mb.add_box(11.345, X_IN_E - 0.01, -3.515, 3.20, 0.01, Z_F1, "BIDC_TileFloor")
    # 103 Gene Haas Manufacturing Shop, 103B Hot Work, 137 High-Bay & 143 Receiving polished grey epoxy floor!
    mb.add_box(X_W + 0.01, 11.34, -9.815, 10.14, 0.01, Z_F1, "BIDC_EpoxyFloor")
    mb.add_box(X_NW + 0.01, X_IN_E - 0.01, 10.145, Y_IN_N - 0.01, 0.01, Z_F1, "BIDC_EpoxyFloor")
    mb.add_box(11.345, X_IN_E - 0.01, 3.205, 10.14, 0.01, Z_F1, "BIDC_EpoxyFloor")

    # =========================================================================
    # 2. FULL INTERIOR PERIMETER LINERS (0 raw exterior brick/metal indoors, 0 blocked glazing!)
    # =========================================================================
    # West shop wall (vibrant grey CMU along 103, plus upper 2F High-Bay West CMU liner Y=5.96..10.12 so ZERO raw ACM shows indoors!)
    _add_liner_x(mb, X_W + 0.015, X_W + 0.055, -10.20, 10.12, Z_F1 + 0.002, Z_CEIL1, [
        (-9.40, -8.85, 0.45, 4.10), (-5.50, -4.95, 0.45, 4.10), (-1.60, -1.05, 0.45, 4.10),
        ( 2.30,  2.85, 0.45, 4.10), ( 6.20,  6.75, 0.45, 4.10),
    ], "BIDC_GreyCMU")
    _add_liner_x(mb, X_W + 0.015, X_W + 0.055, 5.96, 10.12, Z_CEIL1 + 0.004, 7.54, [
        ( 8.15,  8.70, 4.55, 7.35),
    ], "BIDC_GreyCMU")
    # NW High-Bay 137 full 2-story grey CMU West, South-return (covering NW brick step-in!) & North liners!
    mb.add_box(X_NW + 0.015, X_NW + 0.055, 10.44, Y_IN_N - 0.06, Z_F1 + 0.002, Z_ROOF - 0.204, "BIDC_GreyCMU")
    mb.add_box(X_W_NW + 0.01, X_NW + 0.012, 10.38, 10.425, Z_F1 + 0.002, Z_ROOF - 0.204, "BIDC_GreyCMU")  # Covers NW raw brick strip in int_08!
    _add_liner_y(mb, Y_IN_N - 0.055, Y_IN_N - 0.015, X_NW + 0.06, 4.30, Z_F1 + 0.002, Z_ROOF - 0.204, [
        (-13.80, -8.40, 5.45, 8.55), (-5.20, -1.20, 5.45, 8.55),
    ], "BIDC_GreyCMU")
    mb.add_box(4.305, X_IN_E - 0.06, Y_IN_N - 0.055, Y_IN_N - 0.015, Z_F1 + 0.002, Z_CEIL1, "BIDC_GreyCMU")
    # East wall interior liners: 122 Conference drywall (punched around East window!), 130 Restroom subway tile (punched around frosted window!), NE Receiving CMU
    _add_liner_x(mb, X_IN_E - 0.055, X_IN_E - 0.015, -14.78, -3.52, Z_F1 + 0.002, Z_CEIL1, [
        (-6.80, -4.60, 0.95, 3.25),
    ], "BIDC_WhiteDrywall")
    mb.add_box(14.16, 16.08, Y_S_E + TW + 0.015, Y_S_E + TW + 0.055, Z_F1 + 0.002, Z_CEIL1, "BIDC_WhiteDrywall")
    _add_liner_x(mb, X_IN_E - 0.055, X_IN_E - 0.015, -3.51, 3.19, Z_F1 + 0.002, Z_CEIL1, [
        (0.40, 2.20, 1.45, 2.85),
    ], "BIDC_SubwayTile")
    mb.add_box(X_IN_E - 0.055, X_IN_E - 0.015, 3.21, Y_IN_N - 0.06, Z_F1 + 0.002, Z_CEIL1, "BIDC_GreyCMU")

    # =========================================================================
    # 3. 1H01 ICONIC SOUTH RECLAIMED-OAK PORTAL COLLABORATION GALLERY (shive_n29!)
    # =========================================================================
    # Inner vestibule glazed door screen (Y = -13.40) + interior storefront into 103 Gene Haas Shop (Y = -9.80)!
    _add_glass_partition_y(mb, -13.40, -16.64, -12.66, Z_F1 + 0.005, 3.55, door_x=(-15.30, -13.70))
    _add_glass_partition_y(mb, -9.80, -12.50, 11.20, Z_F1 + 0.005, Z_CEIL1, door_x=(-2.20, 0.20))
    # 5 Warm Reclaimed-Oak Architectural Portal Frames + Slanted White Linear LED Bars (shive_n29!)
    for px in (-10.2, -5.6, -1.0, 3.6, 8.2):
        mb.add_box(px - 0.22, px + 0.22, -15.42, -15.02, Z_F1 + 0.002, Z_CEIL1 - 0.02, "BIDC_ReclaimedOak")
        mb.add_box(px - 0.22, px + 0.22, -10.32, -9.92, Z_F1 + 0.002, Z_CEIL1 - 0.02, "BIDC_ReclaimedOak")
        mb.add_box(px - 0.22, px + 0.22, -15.015, -10.325, Z_CEIL1 - 0.42, Z_CEIL1 - 0.02, "BIDC_ReclaimedOak")
        # Suspended white LED light fixture beside each oak portal
        mb.add_box(px + 1.65, px + 2.65, -14.40, -14.24, Z_CEIL1 - 0.62, Z_CEIL1 - 0.54, "BIDC_LightEmit")
        mb.add_box(px + 1.65, px + 2.65, -11.40, -11.24, Z_CEIL1 - 0.62, Z_CEIL1 - 0.54, "BIDC_LightEmit")
    # 3 Modern High-Top Collaboration Pods along 1H01 South Gallery w/ Magenta & Lime Stools
    for gx, smat in [(-7.9, "BIDC_SofaMagenta"), (1.3, "BIDC_LimeAccent"), (5.9, "BIDC_SofaTurquoise")]:
        mb.add_cyl(gx, -12.80, 0.62, Z_F1 + 0.92, Z_F1 + 0.96, "BIDC_WhiteLaminate", segs=18)
        mb.add_cyl(gx, -12.80, 0.055, Z_F1 + 0.02, Z_F1 + 0.918, "BIDC_Chrome", segs=10)
        mb.add_cyl(gx, -12.80, 0.28, Z_F1 + 0.002, Z_F1 + 0.02, "BIDC_Charcoal", segs=14)
        for ang in (0.4, 2.5, 4.6):
            sx, sy = gx + 0.92 * math.cos(ang), -12.80 + 0.92 * math.sin(ang)
            mb.add_cyl(sx, sy, 0.025, Z_F1 + 0.02, Z_F1 + 0.66, "BIDC_Chrome", segs=8)
            mb.add_cyl(sx, sy, 0.18, Z_F1 + 0.002, Z_F1 + 0.02, "BIDC_Charcoal", segs=12)
            mb.add_cyl(sx, sy, 0.20, Z_F1 + 0.662, Z_F1 + 0.72, smat, segs=14)
    # Gallery display poster & East portal wall punched cleanly w/ framed doorway into 122 Conference Room (Y=-5.50..-4.25)!
    mb.add_box(11.30, 11.46, -15.56, -5.50, Z_F1 + 0.002, Z_CEIL1, "BIDC_WhiteDrywall")
    mb.add_box(11.30, 11.46, -4.25, -3.52, Z_F1 + 0.002, Z_CEIL1, "BIDC_WhiteDrywall")
    mb.add_box(11.30, 11.46, -5.495, -4.255, Z_F1 + 2.32, Z_CEIL1, "BIDC_WhiteDrywall")
    mb.add_box(11.29, 11.47, -5.50, -5.44, Z_F1 + 0.002, Z_F1 + 2.318, "BIDC_Charcoal")  # Framed 122 door jamb S
    mb.add_box(11.29, 11.47, -4.31, -4.25, Z_F1 + 0.002, Z_F1 + 2.318, "BIDC_Charcoal")  # Framed 122 door jamb N
    mb.add_box(11.29, 11.47, -5.435, -4.315, Z_F1 + 2.26, Z_F1 + 2.318, "BIDC_Charcoal") # Framed 122 door header!
    mb.add_box(11.28, 11.298, -15.54, -9.86, Z_F1 + 0.002, Z_F1 + 0.11, "BIDC_Charcoal")
    add_framed_art(mb, "-x", 11.29, -12.70, 2.05, 1.40, 1.85, "BIDC_Tex_Poster2")

    # =========================================================================
    # 4. 1S01 MONUMENTAL DIAGONAL ATRIUM STAIRCASE (Z_F1 = 0.10 -> Z_F2 = 4.85m!)
    # =========================================================================
    n_steps = 24
    x_s0, x_s1 = -3.80, 2.40
    ys0, ys1 = -6.80, -4.40
    dx_s = (x_s1 - x_s0) / n_steps
    dz_s = (Z_F2 - Z_F1) / n_steps
    for i in range(n_steps):
        tx0, tx1 = x_s0 + i * dx_s, x_s0 + (i + 1) * dx_s
        tz_top = Z_F1 + (i + 1) * dz_s
        mb.add_box(tx0, tx1 - 0.003, ys0, ys1, max(Z_F1 + 0.002, tz_top - 0.12), tz_top - 0.04, "BIDC_Charcoal")
        mb.add_box(tx0, tx1 - 0.003, ys0, ys1, tz_top - 0.038, tz_top, "BIDC_ReclaimedOak")
    # Twin sleek diagonal structural steel stringer beams supporting treads cleanly
    for sy_b in (ys0 + 0.14, ys1 - 0.14):
        for side in (-0.06, 0.06):
            mb.add_quad((x_s0, sy_b + side, Z_F1), (x_s1, sy_b + side, Z_F2 - 0.28), (x_s1, sy_b + side, Z_F2 - 0.08), (x_s0, sy_b + side, Z_F1 + 0.18), "BIDC_Charcoal")
        mb.add_quad((x_s0, sy_b - 0.06, Z_F1), (x_s1, sy_b - 0.06, Z_F2 - 0.28), (x_s1, sy_b + 0.06, Z_F2 - 0.28), (x_s0, sy_b + 0.06, Z_F1), "BIDC_Charcoal")
    # Sleek glass-and-chrome stair guardrails seated cleanly ON TOP of oak treads (ZERO underside protrusion!)
    for sy_r in (ys0 + 0.06, ys1 - 0.06):
        for i in range(0, n_steps, 6):
            px = x_s0 + (i + 0.5) * dx_s
            pz = Z_F1 + (i + 1) * dz_s
            mb.add_cyl(px, sy_r, 0.022, pz + 0.002, pz + 1.02, "BIDC_Chrome", segs=8)
        mb.add_cyl(x_s1 - 0.05, sy_r, 0.022, Z_F2 + 0.002, Z_F2 + 1.02, "BIDC_Chrome", segs=8)
        mb.add_quad((x_s0 + 0.10, sy_r, Z_F1 + 0.22), (x_s1 - 0.05, sy_r, Z_F2 + 0.12), (x_s1 - 0.05, sy_r, Z_F2 + 0.98), (x_s0 + 0.10, sy_r, Z_F1 + 1.08), "BIDC_Glass")
        mb.add_quad((x_s0 + 0.10, sy_r - 0.024, Z_F1 + 1.12), (x_s1 - 0.05, sy_r - 0.024, Z_F2 + 1.02), (x_s1 - 0.05, sy_r + 0.024, Z_F2 + 1.02), (x_s0 + 0.10, sy_r + 0.024, Z_F1 + 1.12), "BIDC_Chrome")

    # =========================================================================
    # 5. 103 GENE HAAS FOUNDATION MANUFACTURING SHOP & 103A OPERATIONS DESK (shive_n33!)
    # =========================================================================
    # Signature vibrant turquoise CMU accent wall & HAAS banner separating 103 Shop from 137 High-Bay (Y = +5.80)
    mb.add_box(X_W + 0.08, -6.40, 5.72, 5.96, Z_F1 + 0.002, Z_CEIL1, "BIDC_TurquoiseCMU")
    mb.add_box(-2.40, 4.20, 5.72, 5.96, Z_F1 + 0.002, Z_CEIL1, "BIDC_TurquoiseCMU")
    mb.add_box(-6.39, -2.41, 5.72, 5.96, 3.15, Z_CEIL1, "BIDC_TurquoiseCMU")  # Wide doorway into 137 High-Bay!
    add_framed_art(mb, "-y", 5.71, -11.60, 3.35, 3.80, 1.05, "BIDC_Tex_HaasLogo", frame_mat="BIDC_HaasRed")
    # 2 Iconic Haas VF-2 CNC Mills + Delta Unisaw Table Saw + 3 Blue Rolling Tool Chest Benches!
    add_haas_cnc_mill(mb, -13.80, 2.20, Z_F1 + 0.002, facing="-y")
    add_haas_cnc_mill(mb, -10.40, 2.20, Z_F1 + 0.002, facing="-y")
    add_table_saw(mb, -12.00, -3.20, Z_F1 + 0.002)
    add_tool_chest_bench(mb, -8.10, -3.20, Z_F1 + 0.002)
    add_tool_chest_bench(mb, -14.20, -6.40, Z_F1 + 0.002)
    add_tool_chest_bench(mb, -5.80, 2.20, Z_F1 + 0.002)
    # Yellow safety bollards framing machining aisle
    for bx in (-15.5, -12.1, -8.7):
        mb.add_cyl(bx, -0.45, 0.055, Z_F1 + 0.002, Z_F1 + 0.92, "BIDC_SafetyYellow", segs=10)
    # 103A Manufacturing Operations Check-In Desk backed by vibrant turquoise wall & glowing Safety Board (shive_n33!)
    mb.add_box(0.60, 4.15, 2.40, 2.58, Z_F1 + 0.002, Z_CEIL1, "BIDC_TurquoiseWall")
    add_framed_art(mb, "-y", 2.39, 2.35, 2.25, 2.10, 1.18, "BIDC_Tex_SafetyBoard")
    mb.add_box(0.85, 3.85, 0.55, 1.25, Z_F1 + 0.002, Z_F1 + 0.98, "BIDC_ReclaimedOak")
    mb.add_box(0.78, 3.92, 0.48, 1.32, Z_F1 + 0.982, Z_F1 + 1.04, "BIDC_WhiteLaminate")
    for mx in (1.70, 3.00):
        mb.add_box(mx - 0.28, mx + 0.28, 0.92, 0.98, Z_F1 + 1.08, Z_F1 + 1.44, "BIDC_Charcoal")
        mb.add_quad((mx - 0.26, 0.915, Z_F1 + 1.10), (mx + 0.26, 0.915, Z_F1 + 1.10), (mx + 0.26, 0.915, Z_F1 + 1.42), (mx - 0.26, 0.915, Z_F1 + 1.42), "BIDC_Tex_CADScreen")
        add_mesh_office_chair(mb, mx, 1.78, Z_F1 + 0.002, facing="-y", seat_mat="BIDC_SofaTurquoise")
    # Overhead aluminum power/air utility grid & suspended black shop dust collectors (shive_n33!)
    for uy in (-6.4, -3.2, 0.4, 3.6):
        mb.add_box(-16.6, -6.2, uy - 0.04, uy + 0.04, 3.92, 4.02, "BIDC_AnodizedMullion")
    for ux in (-14.2, -10.4, -7.2):
        mb.add_box(ux - 0.04, ux + 0.04, -7.8, 4.8, 4.025, 4.10, "BIDC_AnodizedMullion")
        # Articulated commercial air filtration units w/ brushed silver intake frame & chrome hanger rods!
        mb.add_box(ux - 0.36, ux + 0.36, -1.60, -0.80, 3.60, 4.00, "BIDC_Charcoal")
        mb.add_box(ux - 0.37, ux + 0.37, -1.62, -1.605, 3.64, 3.96, "BIDC_AnodizedMullion")
        mb.add_cyl(ux - 0.28, -1.20, 0.014, 4.002, Z_CEIL1 - 0.01, "BIDC_Chrome", segs=6)
        mb.add_cyl(ux + 0.28, -1.20, 0.014, 4.002, Z_CEIL1 - 0.01, "BIDC_Chrome", segs=6)
        # Glowing suspended shop LED linear light fixtures
        mb.add_box(ux - 1.10, ux + 1.10, 1.55, 1.71, 4.16, 4.24, "BIDC_LightEmit")
        mb.add_box(ux - 1.10, ux + 1.10, -4.65, -4.49, 4.16, 4.24, "BIDC_LightEmit")

    # =========================================================================
    # 6. 103B HOT WORK / WELDING BAY, 141 TOOL CRIB & 143 RECEIVING / MATERIAL STORAGE
    # =========================================================================
    mb.add_box(4.24, 4.42, -1.20, 9.55, Z_F1 + 0.002, Z_CEIL1, "BIDC_GreyCMU")
    mb.add_box(4.24, 11.30, 9.56, 9.74, Z_F1 + 0.002, Z_CEIL1, "BIDC_GreyCMU")
    _add_glass_partition_x(mb, 4.32, 9.78, Y_IN_N - 0.10, Z_F1 + 0.005, Z_CEIL1, door_y=(11.80, 13.40))
    add_framed_art(mb, "-y", 9.55, 7.80, 3.30, 2.20, 1.05, "BIDC_Tex_HotWorkSign", frame_mat="BIDC_SafetyYellow")
    # 2 Heavy steel welding tables w/ tiered red fume hoods, welding helmets & shielding-gas cylinders!
    for wx in (6.10, 9.40):
        mb.add_box(wx - 0.85, wx + 0.85, 6.20, 7.40, Z_F1 + 0.84, Z_F1 + 0.90, "BIDC_RawSteel")
        for lx in (-0.75, 0.75):
            for ly in (6.30, 7.30): mb.add_box(wx + lx - 0.03, wx + lx + 0.03, ly - 0.03, ly + 0.03, Z_F1 + 0.002, Z_F1 + 0.838, "BIDC_Charcoal")
        mb.add_box(wx - 0.65, wx + 0.65, 6.45, 7.15, 2.26, 2.38, "BIDC_HaasRed")   # Lower capture canopy
        mb.add_box(wx - 0.42, wx + 0.42, 6.58, 7.02, 2.385, 2.58, "BIDC_HaasRed")  # Upper tapered plenum
        mb.add_cyl(wx, 6.80, 0.14, 2.585, Z_CEIL1 - 0.02, "BIDC_GalvDuct", segs=12)
        # Articulated angled welding helmet w/ recessed tinted green-gold auto-darkening visor!
        hx, hy = wx - 0.35, 6.72
        mb.add_box(hx - 0.11, hx + 0.11, hy - 0.13, hy + 0.13, Z_F1 + 0.902, Z_F1 + 1.09, "BIDC_Charcoal")
        mb.add_box(hx - 0.10, hx + 0.10, hy - 0.10, hy + 0.11, Z_F1 + 1.092, Z_F1 + 1.18, "BIDC_Charcoal")
        mb.add_box(hx - 0.075, hx + 0.075, hy - 0.142, hy - 0.131, Z_F1 + 0.99, Z_F1 + 1.07, "BIDC_TurquoiseWall")  # Tinted visor!
        mb.add_cyl(hx + 0.115, hy, 0.022, Z_F1 + 0.97, Z_F1 + 1.03, "BIDC_SafetyYellow", segs=8)                     # Headband dial
    mb.add_box(7.72, 7.82, 5.40, 8.20, Z_F1 + 0.002, 2.25, "BIDC_Charcoal")  # Welding bay screen
    # Tall Argon/CO2 shielding-gas cylinders w/ smooth domed shoulders, brass collars & valve caps + safety rack!
    for gx, gmat in [(4.95, "BIDC_ToolBlue"), (5.32, "BIDC_HaasRed")]:
        mb.add_lathe(gx, 9.25, [(Z_F1 + 0.002, 0.12), (Z_F1 + 1.24, 0.12), (Z_F1 + 1.38, 0.095), (Z_F1 + 1.46, 0.045), (Z_F1 + 1.50, 0.04)], gmat, segs=16, smooth=True)
        mb.add_cyl(gx, 9.25, 0.048, Z_F1 + 1.502, Z_F1 + 1.56, "BIDC_GoldOttoman", segs=12)  # Brass neck collar
        mb.add_cyl(gx, 9.25, 0.026, Z_F1 + 1.562, Z_F1 + 1.66, "BIDC_GoldOttoman", segs=10)  # Brass valve stem
        mb.add_cyl(gx, 9.25, 0.046, Z_F1 + 1.662, Z_F1 + 1.69, "BIDC_Charcoal", segs=12)     # Valve handwheel!
    mb.add_box(4.78, 5.50, 9.08, 9.12, Z_F1 + 0.88, Z_F1 + 0.94, "BIDC_SafetyYellow")        # Cylinder restraint bar!
    # 141 Tooling Crib & Material Prep (X=11.5..17.2, Y=3.6..10.0 — zero empty rooms on F1!)
    add_tool_chest_bench(mb, 14.40, 5.40, Z_F1 + 0.002)
    add_tool_chest_bench(mb, 14.40, 8.20, Z_F1 + 0.002)
    # 143 Receiving steel pallet racking w/ timber & aluminum stock
    for rx in (12.4, 15.6):
        for sy in (11.2, 13.8):
            mb.add_box(rx - 0.04, rx + 0.04, sy - 0.04, sy + 0.04, Z_F1 + 0.002, 3.40, "BIDC_ToolBlue")
    for rz in (0.95, 2.05, 3.10):
        mb.add_box(12.45, 15.55, 11.25, 13.75, rz, rz + 0.08, "BIDC_HaasRed")
        mb.add_box(12.65, 15.35, 11.45, 13.55, rz + 0.085, rz + 0.44, "BIDC_ReclaimedOak")

    # =========================================================================
    # 7. 137 TWO-STORY HIGH-BAY MULTIPURPOSE ASSEMBLY (OPEN TO Z_ROOF = 9.50m!)
    # =========================================================================
    # Student Formula SAE / Autonomous Robotics Assembly Bay + Overhead Yellow Steel Bridge Crane!
    mb.add_box(-16.50, 4.20, 10.60, 11.05, 7.45, 7.95, "BIDC_SafetyYellow")  # Iconic overhead bridge crane girder!
    mb.add_box(-7.80, -6.20, 10.50, 11.15, 7.05, 7.44, "BIDC_Charcoal")      # Crane hoist trolley!
    add_framed_art(mb, "-y", Y_IN_N - 0.06, -6.40, 3.15, 2.00, 2.60, "BIDC_Tex_Poster3")
    # Articulated Open-Wheel Purdue Formula SAE Prototype Racecar on Heavy Steel Assembly Table!
    mb.add_box(-11.4, -6.6, 9.50, 12.30, Z_F1 + 0.72, Z_F1 + 0.78, "BIDC_RawSteel")
    for lx in (-11.2, -6.8):
        for ly in (9.70, 12.10): mb.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1 + 0.002, Z_F1 + 0.718, "BIDC_Charcoal")
    # Carbon chassis floor, sculpted tapered gold/black nosecone, sidepods, cockpit roll-hoop & front/rear aero wings!
    mb.add_box(-10.8, -7.2, 10.42, 11.38, Z_F1 + 0.84, Z_F1 + 0.92, "BIDC_Charcoal")       # Carbon floor
    mb.add_box(-10.7, -9.3, 10.62, 11.18, Z_F1 + 0.925, Z_F1 + 1.18, "BIDC_GoldOttoman")   # Tapered Purdue Gold nose!
    mb.add_box(-9.28, -7.4, 10.50, 11.30, Z_F1 + 0.925, Z_F1 + 1.32, "BIDC_HaasRed")       # Sculpted main monocoque
    mb.add_box(-8.65, -7.85, 10.66, 11.14, Z_F1 + 1.325, Z_F1 + 1.48, "BIDC_Charcoal")     # Cockpit fairing
    mb.add_cyl(-8.05, 10.90, 0.03, Z_F1 + 1.485, Z_F1 + 1.78, "BIDC_Chrome", segs=10)      # Steel roll hoop!
    mb.add_box(-11.14, -10.81, 10.18, 11.62, Z_F1 + 0.84, Z_F1 + 0.92, "BIDC_GoldOttoman") # Front aero wing
    mb.add_box(-7.25, -6.92, 10.22, 11.58, Z_F1 + 1.44, Z_F1 + 1.52, "BIDC_GoldOttoman")   # Rear aero wing!
    mb.add_box(-7.18, -7.02, 10.32, 10.38, Z_F1 + 0.925, Z_F1 + 1.438, "BIDC_Charcoal")    # Wing endplate S
    mb.add_box(-7.18, -7.02, 11.42, 11.48, Z_F1 + 0.925, Z_F1 + 1.438, "BIDC_Charcoal")    # Wing endplate N
    for wx in (-10.1, -7.8):
        for wy in (10.14, 11.66):
            mb.add_cyl(wx, wy - 0.11, 0.25, wy + 0.11, Z_F1 + 1.03, "BIDC_Charcoal", segs=16, axis="y")
            mb.add_cyl(wx, wy - 0.125, 0.13, wy + 0.125, Z_F1 + 1.03, "BIDC_GoldOttoman", segs=12, axis="y")
    add_tool_chest_bench(mb, -3.40, 11.40, Z_F1 + 0.002)
    add_tool_chest_bench(mb, -13.60, 11.40, Z_F1 + 0.002)

    # =========================================================================
    # 8. 122 SE GLASS CONFERENCE ROOM (X=11.46..17.26, Y=-16.10..-3.60)
    # =========================================================================
    mb.add_box(11.462, 11.478, -15.52, -5.52, Z_F1 + 0.002, Z_F1 + 0.11, "BIDC_Charcoal")
    mb.add_box(11.462, 11.478, -4.24, -3.65, Z_F1 + 0.002, Z_F1 + 0.11, "BIDC_Charcoal")
    mb.add_box(11.465, X_IN_E - 0.06, -3.62, -3.48, Z_F1 + 0.002, Z_CEIL1, "BIDC_WhiteDrywall")
    mb.add_box(11.482, X_IN_E - 0.07, -3.635, -3.622, Z_F1 + 0.002, Z_F1 + 0.11, "BIDC_Charcoal")
    mb.add_box(X_IN_E - 0.072, X_IN_E - 0.056, -14.76, -3.64, Z_F1 + 0.002, Z_F1 + 0.11, "BIDC_Charcoal")
    add_framed_art(mb, "+x", 11.46, -8.80, 2.05, 2.40, 1.38, "BIDC_Tex_ConfScreen")
    add_framed_art(mb, "-y", -3.62, 14.35, 2.05, 1.35, 1.75, "BIDC_Tex_Poster1")
    # 8-seat oak & chrome conference table dressed w/ laptops, carafe + paired glowing linear LED bars!
    mb.add_box(13.55, 15.05, -11.40, -6.40, Z_F1 + 0.72, Z_F1 + 0.77, "BIDC_ReclaimedOak")
    for ty in (-10.6, -8.9, -7.2):
        mb.add_cyl(14.30, ty, 0.09, Z_F1 + 0.002, Z_F1 + 0.718, "BIDC_Chrome", segs=12)
    for ly in (-10.1, -8.9, -7.7):
        mb.add_box(13.85, 14.15, ly - 0.16, ly + 0.16, Z_F1 + 0.772, Z_F1 + 0.79, "BIDC_SilverACM")
        mb.add_box(14.13, 14.16, ly - 0.16, ly + 0.16, Z_F1 + 0.792, Z_F1 + 1.00, "BIDC_Charcoal")
    mb.add_cyl(14.55, -8.90, 0.065, Z_F1 + 0.772, Z_F1 + 1.02, "BIDC_Chrome", segs=12)
    for lx_l in (13.45, 15.15):
        mb.add_box(lx_l - 0.09, lx_l + 0.09, -11.20, -6.60, Z_CEIL1 - 0.34, Z_CEIL1 - 0.26, "BIDC_LightEmit")
    for cy in (-10.6, -9.45, -8.35, -7.2):
        add_mesh_office_chair(mb, 13.05, cy, Z_F1 + 0.002, facing="+x", seat_mat="BIDC_SofaTurquoise")
        add_mesh_office_chair(mb, 15.55, cy, Z_F1 + 0.002, facing="-x", seat_mat="BIDC_SofaTurquoise")
    # Articulated 4-door conference credenza w/ recessed toe-kick, door panels & brushed-chrome pulls!
    mb.add_box(13.14, 15.56, -4.31, -3.72, Z_F1 + 0.002, Z_F1 + 0.09, "BIDC_Charcoal")
    mb.add_box(13.10, 15.60, -4.35, -3.72, Z_F1 + 0.092, Z_F1 + 0.78, "BIDC_WhiteLaminate")
    mb.add_box(13.08, 15.62, -4.37, -3.70, Z_F1 + 0.782, Z_F1 + 0.82, "BIDC_ReclaimedOak")
    for di in range(4):
        dx0 = 13.14 + di * 0.61
        mb.add_box(dx0 + 0.015, dx0 + 0.59, -4.365, -4.352, Z_F1 + 0.12, Z_F1 + 0.75, "BIDC_SilverACM")
        px = dx0 + 0.52 if di % 2 == 0 else dx0 + 0.08
        mb.add_box(px - 0.012, px + 0.012, -4.385, -4.367, Z_F1 + 0.42, Z_F1 + 0.64, "BIDC_Chrome")

    # =========================================================================
    # 9. 130/132 1F 4-WALL SUBWAY-TILED ADA RESTROOM (X=11.40..17.26, Y=-3.48..+3.20)
    # =========================================================================
    # West wall punched cleanly w/ framed corridor doorway (Y=1.85..2.98 -> connected to main F1 concourse!)
    mb.add_box(11.30, 11.46, -3.47, 1.85, Z_F1 + 0.002, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(11.30, 11.46, 2.98, 3.22, Z_F1 + 0.002, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(11.30, 11.46, 1.855, 2.975, Z_F1 + 2.32, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(11.29, 11.47, 1.85, 1.91, Z_F1 + 0.002, Z_F1 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.29, 11.47, 2.92, 2.98, Z_F1 + 0.002, Z_F1 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.29, 11.47, 1.915, 2.915, Z_F1 + 2.26, Z_F1 + 2.318, "BIDC_Charcoal")
    mb.add_box(11.46, X_IN_E - 0.06, -3.475, -3.435, Z_F1 + 0.002, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(11.46, 13.80, 3.16, 3.30, Z_F1 + 0.002, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(14.95, X_IN_E - 0.06, 3.16, 3.30, Z_F1 + 0.002, Z_CEIL1, "BIDC_SubwayTile")
    mb.add_box(13.80, 14.95, 3.16, 3.30, 2.35, Z_CEIL1, "BIDC_SubwayTile")  # Restroom open North doorway
    # West-wall Floating Granite Vanity cleanly split around TWO genuine hollow porcelain sinks + chrome soap dispensers!
    vz0, vz1 = Z_F1 + 0.72, Z_F1 + 0.86
    vx0, vx1 = 11.48, 12.16
    s1y, s2y, shx, shy = -1.75, -0.45, 0.165, 0.25
    sx_c = 11.84
    mb.add_box(vx0, vx1, -2.55, s1y - shy, vz0, vz1, "BIDC_Granite")
    mb.add_box(vx0, vx1, s1y + shy, s2y - shy, vz0, vz1, "BIDC_Granite")
    mb.add_box(vx0, vx1, s2y + shy, 0.45, vz0, vz1, "BIDC_Granite")
    for sy in (s1y, s2y):
        mb.add_box(vx0, sx_c - shx, sy - shy, sy + shy, vz0, vz1, "BIDC_Granite")
        mb.add_box(sx_c + shx, vx1, sy - shy, sy + shy, vz0, vz1, "BIDC_Granite")
        add_recessed_sink(mb, sx_c, sy, vz1, facing="+x", mat="BIDC_Porcelain", hx=shx, hy=shy, depth=0.14)
        mb.add_cyl(11.62, sy + 0.34, 0.032, vz1 + 0.002, vz1 + 0.14, "BIDC_Chrome", segs=12)  # Counter soap dispenser!
    # Full-width framed chrome mirror + glowing LED vanity bar + brushed-stainless towel dispenser & waste bin clearly in view!
    mb.add_box(11.465, 11.495, -2.50, 0.40, Z_F1 + 1.08, Z_F1 + 2.08, "BIDC_Chrome")
    mb.add_quad((11.498, -2.46, Z_F1 + 1.12), (11.498, 0.36, Z_F1 + 1.12), (11.498, 0.36, Z_F1 + 2.04), (11.498, -2.46, Z_F1 + 2.04), "BIDC_Mirror")
    mb.add_box(11.47, 11.55, -2.35, 0.25, Z_F1 + 2.14, Z_F1 + 2.22, "BIDC_LightEmit")
    mb.add_box(11.47, 11.65, -3.18, -2.76, Z_F1 + 1.16, Z_F1 + 1.66, "BIDC_Stainless")       # Paper towel dispenser (in frame!)
    mb.add_box(11.652, 11.662, -3.12, -2.82, Z_F1 + 1.18, Z_F1 + 1.24, "BIDC_Charcoal")       # Dispenser slot
    mb.add_box(11.48, 11.82, -3.20, -2.74, Z_F1 + 0.002, Z_F1 + 0.68, "BIDC_Stainless")       # Brushed-stainless waste bin!
    mb.add_box(11.52, 11.78, -3.16, -2.78, Z_F1 + 0.682, Z_F1 + 0.70, "BIDC_Charcoal")        # Waste bin open liner top
    # Complete Enclosed-Ajar SE ADA Stall facing North (+y) toward camera -> 100% unobstructed view of sculpted toilet, flushometer & grab bars!
    mb.add_box(14.94, 15.00, -3.40, -1.58, Z_F1 + 0.30, Z_F1 + 2.00, "BIDC_StallCharcoal")   # West stall divider
    mb.add_box(14.92, 15.04, -1.57, -1.47, Z_F1 + 0.142, Z_F1 + 2.06, "BIDC_StallCharcoal")  # Floor-anchored front pilaster!
    mb.add_box(14.90, 15.06, -1.59, -1.45, Z_F1 + 0.002, Z_F1 + 0.14, "BIDC_Stainless")      # Stainless pilaster floor shoe!
    mb.add_box(17.12, 17.24, -1.57, -1.47, Z_F1 + 0.142, Z_F1 + 2.06, "BIDC_StallCharcoal")  # East strike pilaster!
    mb.add_box(17.10, 17.24, -1.59, -1.45, Z_F1 + 0.002, Z_F1 + 0.14, "BIDC_Stainless")      # East pilaster floor shoe!
    # Ajar stall door hinged at West pilaster (14.98, -1.47) swung 70 deg outward toward NW (14.68, -0.68 -> clear of toilet!)
    d_p0, d_p1 = (14.98, -1.46), (14.68, -0.66)
    mb.add_quad((d_p0[0], d_p0[1], Z_F1 + 0.30), (d_p1[0], d_p1[1], Z_F1 + 0.30), (d_p1[0], d_p1[1], Z_F1 + 1.98), (d_p0[0], d_p0[1], Z_F1 + 1.98), "BIDC_StallCharcoal")
    mb.add_quad((d_p1[0] + 0.03, d_p1[1], Z_F1 + 0.30), (d_p0[0] + 0.03, d_p0[1], Z_F1 + 0.30), (d_p0[0] + 0.03, d_p0[1], Z_F1 + 1.98), (d_p1[0] + 0.03, d_p1[1], Z_F1 + 1.98), "BIDC_StallCharcoal")
    add_commercial_toilet(mb, 16.25, -3.41, Z_F1 + 0.002, facing="+y")
    mb.add_cyl(15.70, 16.80, 0.018, -3.35, Z_F1 + 0.88, "BIDC_Chrome", segs=10, axis="x")    # Rear grab bar cleanly above flushometer!
    mb.add_cyl(17.16, -3.28, 0.018, -1.95, Z_F1 + 0.88, "BIDC_Chrome", segs=10, axis="y")    # Side grab bar along East wall!
    mb.add_box(17.13, 17.22, -2.75, -2.55, Z_F1 + 0.62, Z_F1 + 0.74, "BIDC_Chrome")          # Chrome TP dispenser!
    # 2 Glowing Ceiling LED Drum Fixtures cleanly visible in int_07 frame!
    mb.add_cyl(13.65, -1.15, 0.28, Z_CEIL1 - 0.09, Z_CEIL1 - 0.01, "BIDC_LightEmit", segs=18)
    mb.add_cyl(15.10, -2.25, 0.28, Z_CEIL1 - 0.09, Z_CEIL1 - 0.01, "BIDC_LightEmit", segs=18)

    # =========================================================================
    # 10. F1 DROPPED ACOUSTIC CEILINGS ON mb_f2 (Hidden in F1 cutaway! Leaves BOTH Atriums OPEN!)
    # =========================================================================
    # 1H01 South Gallery ceiling (Y = -15.60..-9.80)
    mb_f2.add_box(-12.60, 11.30, -15.60, -9.80, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    # 122 Conference & 130 Restroom & East core ceiling (strictly clear of SE portal pier X=12.10..13.35, Y=-17.25..-15.60!)
    mb_f2.add_box(11.30, 13.36, -15.58, Y_IN_N - 0.02, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    mb_f2.add_box(13.365, X_IN_E - 0.02, -16.10, Y_IN_N - 0.02, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    # 103 West Shop ceiling (X = -17.74..-5.65, Y = -9.78..5.95)
    mb_f2.add_box(X_W + 0.02, -5.65, -9.78, 5.95, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    # 103A/103B & 143 North-East Shop ceiling (X = 4.25..11.29, Y = -9.78..15.48) + strip north of Atrium (X=-5.64..4.24, Y=-1.75..5.95)
    mb_f2.add_box(4.25, 11.29, -9.78, Y_IN_N - 0.02, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    mb_f2.add_box(-5.64, 4.24, -1.75, 5.95, Z_CEIL1 + 0.01, Z_CEIL1 + 0.12, "BIDC_AcousticGrey")
    # 1H02 Vestibule ceiling strictly below 3.56 canopy fascia!
    mb_f2.add_box(-16.17, -12.64, -15.84, -10.86, 3.47, 3.55, "BIDC_AcousticGrey")
