"""Museum-grade watertight FID 820 exterior shell for Phi Kappa Tau (R213, 416 N Chauncey Ave)."""
from pkt_core import (
    MeshBuilder, X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Y_MID,
    Z_GROUND, Z_F1, Z_F2, Z_F3, Z_EAVE_W, Z_EAVE_E, Z_RIDGE, X_RIDGE, WALL_T, roof_z_at_x,
)

# Window & Door Opening Specifications: (center_along_wall, width, z0, z1, glass_mat, style)
# Styles: 'keystone' (flared limestone lintel), 'miniped' (portico triangular pediment), 'plain' (clapboard trim)
WEST_WINS = [
    # Bay 1 (South End)
    (81.00, 1.66, Z_F1 + 0.72, Z_F1 + 2.38, "glass_arch", "keystone"),
    (81.00, 1.66, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    # Bay 3 (South Flanking Red Brick)
    (88.50, 1.46, Z_F1 + 0.72, Z_F1 + 2.38, "glass_arch", "keystone"),
    (88.50, 1.46, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    # Bay 4 (Center Grand Portico: 4 1F mini-pedimented windows + 5 2F windows)
    (90.90, 0.80, Z_F1 + 0.62, Z_F1 + 2.38, "glass_arch", "miniped"),
    (92.05, 0.80, Z_F1 + 0.62, Z_F1 + 2.38, "glass_arch", "miniped"),
    (94.85, 0.80, Z_F1 + 0.62, Z_F1 + 2.38, "glass_arch", "miniped"),
    (96.00, 0.80, Z_F1 + 0.62, Z_F1 + 2.38, "glass_arch", "miniped"),
    (90.90, 0.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    (92.05, 0.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    (93.45, 0.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    (94.85, 0.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    (96.00, 0.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    # Bay 5 (North Flanking Red Brick)
    (98.40, 1.46, Z_F1 + 0.72, Z_F1 + 2.38, "glass_arch", "keystone"),
    (98.40, 1.46, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
    # Bay 7 (North End)
    (105.90, 1.66, Z_F1 + 0.72, Z_F1 + 2.38, "glass_arch", "keystone"),
    (105.90, 1.66, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
]

# Bays 2 & 6 Projecting Tan-Brick Pavilions (X_PAV = X_W - 0.35 = 587.70)
X_PAV = X_W - 0.35
PAV_BAYS = [(83.35, 86.95, 85.15), (99.95, 103.55, 101.75)]
DORMER_BAYS = [(87.35, 89.15, 88.25), (97.75, 99.55, 98.65)]

EAST_MAIN_WINS = [
    # Restroom / Laundry (frosted privacy glass on 1F & 2F restrooms!)
    (93.10, 0.96, Z_F1 + 0.90, Z_F1 + 2.25, "glass_frosted", "plain"),
    (91.50, 0.88, Z_F2 + 0.90, Z_F2 + 2.25, "glass_frosted", "plain"),
    (93.35, 0.88, Z_F2 + 0.90, Z_F2 + 2.25, "glass_frosted", "plain"),
    (92.40, 1.15, Z_F3 + 0.78, Z_F3 + 2.15, "glass_arch", "plain"),
    # Stairwell windows (2F & 3F)
    (95.80, 1.00, Z_F2 + 0.75, Z_F2 + 2.28, "glass_arch", "plain"),
    (95.80, 1.00, Z_F3 + 0.75, Z_F3 + 2.15, "glass_arch", "plain"),
    # North-East bays (Kitchen 1F, Suites 2F & 3F)
    (98.60, 1.15, Z_F1 + 0.95, Z_F1 + 2.30, "glass_arch", "plain"),
    (98.60, 1.15, Z_F2 + 0.75, Z_F2 + 2.28, "glass_arch", "plain"),
    (98.60, 1.15, Z_F3 + 0.75, Z_F3 + 2.15, "glass_arch", "plain"),
    (106.00, 1.15, Z_F1 + 0.95, Z_F1 + 2.30, "glass_arch", "plain"),
    (106.00, 1.15, Z_F2 + 0.75, Z_F2 + 2.28, "glass_arch", "plain"),
    (106.00, 1.15, Z_F3 + 0.75, Z_F3 + 2.15, "glass_arch", "plain"),
]
# Two Projecting 3-Story East Gabled Bays (gsv_06!)
X_EBAY = X_E + 0.44
EAST_PROJ_BAYS = [(86.30, 89.30, 87.80), (100.80, 103.80, 102.30)]

SOUTH_WINS = [
    (590.80, 1.18, Z_F1 + 0.75, Z_F1 + 2.35, "glass_arch", "keystone"),
    (590.80, 1.18, Z_F2 + 0.75, Z_F2 + 2.30, "glass_arch", "keystone"),
    (594.50, 1.12, Z_F1 + 0.75, Z_F1 + 2.35, "glass_arch", "keystone"),
    (594.50, 1.12, Z_F2 + 0.75, Z_F2 + 2.30, "glass_arch", "keystone"),
    (594.50, 1.06, Z_F3 + 0.72, Z_F3 + 2.10, "glass_arch", "keystone"),
]
NORTH_WINS = [
    (591.20, 1.18, Z_F1 + 0.75, Z_F1 + 2.35, "glass_arch", "keystone"),
    (591.20, 1.18, Z_F2 + 0.75, Z_F2 + 2.30, "glass_arch", "keystone"),
    (594.60, 0.96, Z_F2 + 0.75, Z_F2 + 2.30, "glass_arch", "keystone"),
    (594.60, 0.96, Z_F3 + 0.72, Z_F3 + 2.10, "glass_arch", "keystone"),
    (598.00, 1.18, Z_F1 + 0.95, Z_F1 + 2.35, "glass_arch", "keystone"),
    (598.00, 1.18, Z_F2 + 0.75, Z_F2 + 2.30, "glass_arch", "keystone"),
    (598.00, 1.12, Z_F3 + 0.72, Z_F3 + 2.10, "glass_arch", "keystone"),
]
SE_RET_WINS = [
    (81.70, 1.15, Z_F1 + 0.75, Z_F1 + 2.32, "glass_arch", "plain"),
    (81.70, 1.15, Z_F2 + 0.75, Z_F2 + 2.28, "glass_arch", "plain"),
]


def _punched_wall_x(mb, x0, x1, y_min, y_max, z_min, z_max, openings, mat, uv_scale=0.5):
    """Build wall spanning Y in [y_min, y_max], Z in [z_min, z_max] with true punched rectangular openings."""
    ys = sorted(set([y_min, y_max] + [v for (o0, o1, _, _) in openings for v in (o0, o1) if y_min < v < y_max]))
    zs = sorted(set([z_min, z_max] + [v for (_, _, oz0, oz1) in openings for v in (oz0, oz1) if z_min < v < z_max]))
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i + 1]
        ym = 0.5 * (ya + yb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if any(o0 <= ym <= o1 and oz0 <= zm <= oz1 for (o0, o1, oz0, oz1) in openings):
                continue
            mb.box(x0, x1, ya, yb, za, zb, mat, uv_scale=uv_scale)


def _punched_wall_y(mb, y0, y1, x_min, x_max, z_min, z_max, openings, mat, uv_scale=0.5):
    """Build wall spanning X in [x_min, x_max], Z in [z_min, z_max] with true punched rectangular openings."""
    xs = sorted(set([x_min, x_max] + [v for (o0, o1, _, _) in openings for v in (o0, o1) if x_min < v < x_max]))
    zs = sorted(set([z_min, z_max] + [v for (_, _, oz0, oz1) in openings for v in (oz0, oz1) if z_min < v < z_max]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        xm = 0.5 * (xa + xb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if any(o0 <= xm <= o1 and oz0 <= zm <= oz1 for (o0, o1, oz0, oz1) in openings):
                continue
            mb.box(xa, xb, y0, y1, za, zb, mat, uv_scale=uv_scale)


def _add_window_x(mb_frame, mb_glass, x_out, x_in, cy, w, z0, z1, glass_mat, style="keystone", outward=-1):
    """Detailed white 6/6 sash window on X-facing wall + sill + flared keystone or mini-pediment lintel (0 SAT)."""
    y0, y1 = cy - w * 0.5 + 0.005, cy + w * 0.5 - 0.005
    z0i, z1i = z0 + 0.005, z1 - 0.005
    xa, xb = min(x_out, x_in) + 0.010, max(x_out, x_in) - 0.010
    xm = 0.5 * (xa + xb)
    fw = 0.052
    mb_frame.box(xa, xb, y0, y0 + fw, z0i, z1i, "white_trim")
    mb_frame.box(xa, xb, y1 - fw, y1, z0i, z1i, "white_trim")
    mb_frame.box(xa, xb, y0 + fw + 0.004, y1 - fw - 0.004, z0i, z0i + fw, "white_trim")
    mb_frame.box(xa, xb, y0 + fw + 0.004, y1 - fw - 0.004, z1i - fw, z1i, "white_trim")
    zm = 0.5 * (z0i + z1i)
    mb_frame.box(xm - 0.018, xm + 0.018, y0 + fw + 0.004, y1 - fw - 0.004, zm - 0.016, zm + 0.016, "white_trim")
    n_cols = 2 if w > 1.35 else 1
    if n_cols == 2:
        mb_frame.box(xa + 0.018, xb - 0.018, cy - 0.026, cy + 0.026, z0i + fw + 0.004, z1i - fw - 0.004, "white_trim")
        for sub_c in (y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75):
            mb_frame.box(xm - 0.008, xm + 0.008, sub_c - 0.008, sub_c + 0.008, z0i + fw + 0.004, zm - 0.020, "white_trim")
            mb_frame.box(xm - 0.008, xm + 0.008, sub_c - 0.008, sub_c + 0.008, zm + 0.020, z1i - fw - 0.004, "white_trim")
    else:
        mb_frame.box(xm - 0.008, xm + 0.008, cy - 0.008, cy + 0.008, z0i + fw + 0.004, zm - 0.020, "white_trim")
        mb_frame.box(xm - 0.008, xm + 0.008, cy - 0.008, cy + 0.008, zm + 0.020, z1i - fw - 0.004, "white_trim")
    ox0, ox1 = (x_out - 0.065, x_out - 0.005) if outward < 0 else (x_out + 0.005, x_out + 0.065)
    if style == "keystone":
        mb_frame.box(ox0, ox1, y0 - 0.08, y1 + 0.08, z0 - 0.085, z0 - 0.005, "limestone_white")
        mb_frame.box(ox0, ox1, y0 - 0.09, y1 + 0.09, z1 + 0.005, z1 + 0.16, "limestone_white")
        kx0, kx1 = (ox0 - 0.024, ox0 - 0.004) if outward < 0 else (ox1 + 0.004, ox1 + 0.024)
        mb_frame.box(kx0, kx1, cy - 0.09, cy + 0.09, z1 - 0.015, z1 + 0.21, "limestone_white")
    elif style == "miniped":
        mb_frame.box(ox0, ox1, y0 - 0.06, y1 + 0.06, z0 - 0.075, z0 - 0.005, "white_trim")
        mb_frame.box(ox0, ox1, y0 - 0.08, y1 + 0.08, z1 + 0.005, z1 + 0.08, "white_trim")
        pts = [(y0 - 0.11, z1 + 0.085), (y1 + 0.11, z1 + 0.085), (cy, z1 + 0.34)]
        mb_frame.prism_yz(pts, ox0 - 0.015 if outward < 0 else ox0, ox1 if outward < 0 else ox1 + 0.015, "white_trim")
    else:
        mb_frame.box(ox0, ox1, y0 - 0.07, y1 + 0.07, z0 - 0.065, z0 - 0.005, "white_trim")
        mb_frame.box(ox0, ox1, y0 - 0.07, y1 + 0.07, z1 + 0.005, z1 + 0.10, "white_trim")
        mb_frame.box(ox0, ox1, y0 - 0.07, y0 - 0.005, z0, z1, "white_trim")
        mb_frame.box(ox0, ox1, y1 + 0.005, y1 + 0.07, z0, z1, "white_trim")
    mb_glass.glass_sheet(xm, xm, y0 + fw, y1 - fw, z0i + fw, z1i - fw, "X", glass_mat)


def _add_window_y(mb_frame, mb_glass, y_out, y_in, cx, w, z0, z1, glass_mat, style="keystone", outward=-1):
    """Detailed white 6/6 sash window on Y-facing wall + sill + flared keystone lintel (0 SAT)."""
    x0, x1 = cx - w * 0.5 + 0.005, cx + w * 0.5 - 0.005
    z0i, z1i = z0 + 0.005, z1 - 0.005
    ya, yb = min(y_out, y_in) + 0.010, max(y_out, y_in) - 0.010
    ym = 0.5 * (ya + yb)
    fw = 0.052
    mb_frame.box(x0, x0 + fw, ya, yb, z0i, z1i, "white_trim")
    mb_frame.box(x1 - fw, x1, ya, yb, z0i, z1i, "white_trim")
    mb_frame.box(x0 + fw + 0.004, x1 - fw - 0.004, ya, yb, z0i, z0i + fw, "white_trim")
    mb_frame.box(x0 + fw + 0.004, x1 - fw - 0.004, ya, yb, z1i - fw, z1i, "white_trim")
    zm = 0.5 * (z0i + z1i)
    mb_frame.box(x0 + fw + 0.004, x1 - fw - 0.004, ym - 0.018, ym + 0.018, zm - 0.016, zm + 0.016, "white_trim")
    mb_frame.box(cx - 0.008, cx + 0.008, ym - 0.008, ym + 0.008, z0i + fw + 0.004, zm - 0.020, "white_trim")
    mb_frame.box(cx - 0.008, cx + 0.008, ym - 0.008, ym + 0.008, zm + 0.020, z1i - fw - 0.004, "white_trim")
    oy0, oy1 = (y_out - 0.065, y_out - 0.005) if outward < 0 else (y_out + 0.005, y_out + 0.065)
    mb_frame.box(x0 - 0.08, x1 + 0.08, oy0, oy1, z0 - 0.085, z0 - 0.005, "limestone_white")
    mb_frame.box(x0 - 0.09, x1 + 0.09, oy0, oy1, z1 + 0.005, z1 + 0.16, "limestone_white")
    ky0, ky1 = (oy0 - 0.024, oy0 - 0.004) if outward < 0 else (oy1 + 0.004, oy1 + 0.024)
    mb_frame.box(cx - 0.09, cx + 0.09, ky0, ky1, z1 - 0.015, z1 + 0.21, "limestone_white")
    mb_glass.glass_sheet(x0 + fw, x1 - fw, ym, ym, z0i + fw, z1i - fw, "Y", glass_mat)


def _add_quoins_corner(mb, x, y, z0, z1, dx_sign, dy_sign):
    """Alternating Indiana white limestone corner quoins (0 SAT, 5mm proud outside corners)."""
    z = z0 + 0.06
    idx = 0
    while z + 0.24 <= z1:
        lx = 0.44 if (idx % 2 == 0) else 0.26
        ly = 0.26 if (idx % 2 == 0) else 0.44
        xa, xb = (x - 0.038, x - 0.005) if dx_sign > 0 else (x + 0.005, x + 0.038)
        ya_s, yb_s = (y - 0.038, y + ly) if dy_sign > 0 else (y - ly, y + 0.038)
        mb.box(xa, xb, ya_s, yb_s, z, z + 0.24, "limestone_white")
        xa2, xb2 = (x + 0.005, x + lx) if dx_sign > 0 else (x - lx, x - 0.005)
        ya2, yb2 = (y - 0.038, y - 0.005) if dy_sign > 0 else (y + 0.005, y + 0.038)
        mb.box(xa2, xb2, ya2, yb2, z, z + 0.24, "limestone_white")
        z += 0.30
        idx += 1


def build_exterior(col, root, mats):
    mb_shell = MeshBuilder("PKT_Exterior_Shell", mats)
    mb_trim = MeshBuilder("PKT_Exterior_Trim", mats)
    mb_roof = MeshBuilder("PKT_Exterior_Roof", mats)
    mb_glass = MeshBuilder("PKT_Exterior_Glass", mats)

    # 1. Split-Face Grey CMU Basement Plinth (Z = 0.00..1.16, strictly non-overlapping!) + Water-Table & Soldier Course
    mb_shell.box(X_W, X_E, Y_STEP + 0.004, Y_N, Z_GROUND, Z_F1 - 0.145, "cmu_plinth", uv_scale=0.6)
    mb_shell.box(X_W, X_SE, Y_S, Y_STEP, Z_GROUND, Z_F1 - 0.145, "cmu_plinth", uv_scale=0.6)
    mb_trim.box(X_W - 0.04, X_E + 0.04, Y_STEP + 0.004, Y_N + 0.04, Z_F1 - 0.14, Z_F1 - 0.02, "limestone_white")
    mb_trim.box(X_W - 0.04, X_SE + 0.04, Y_S - 0.04, Y_STEP, Z_F1 - 0.14, Z_F1 - 0.02, "limestone_white")
    for (ya, yb) in ((Y_S, 83.34), (86.96, 99.94), (103.56, Y_N)):
        mb_shell.box(X_W - 0.025, X_W - 0.004, ya, yb, Z_F1 - 0.015, Z_F1 + 0.14, "brick_tan", uv_scale=0.6)

    # 2. West Hero Brick Wall (X = X_W..X_W+WALL_T, Z = 1.30..Z_EAVE_W), punching windows, front door, & pavilion bays
    west_ops = [(cy - w * 0.5, cy + w * 0.5, z0, z1) for (cy, w, z0, z1, _, _) in WEST_WINS]
    west_ops.append((Y_MID - 0.60, Y_MID + 0.60, Z_F1, Z_F1 + 2.25))
    for (py0, py1, _) in PAV_BAYS:
        west_ops.append((py0, py1, Z_F1, Z_EAVE_W))
    _punched_wall_x(mb_shell, X_W, X_W + WALL_T, Y_S, Y_N, Z_F1, Z_EAVE_W, west_ops, "brick_red", uv_scale=0.6)
    for (ya, yb) in ((Y_S + 0.48, 83.30), (87.00, 90.10), (96.80, 99.90), (103.60, Y_N - 0.48)):
        mb_trim.box(X_W - 0.038, X_W - 0.005, ya, yb, Z_F2 - 0.16, Z_F2 + 0.06, "brick_tan")
    for (cy, w, z0, z1, gm, st) in WEST_WINS:
        _add_window_x(mb_trim, mb_glass, X_W, X_W + WALL_T, cy, w, z0, z1, gm, st, outward=-1)

    # 3. TWO Projecting 3-Story WARM TAN/BUFF BRICK PAVILION TOWERS (Bays 2 & 6, Z = 0..10.95!)
    for (py0, py1, pmid) in PAV_BAYS:
        mb_shell.box(X_PAV, X_W - 0.004, py0, py1, Z_GROUND, Z_F1 - 0.145, "cmu_plinth", uv_scale=0.6)
        mb_trim.box(X_PAV - 0.04, X_W - 0.045, py0 - 0.04, py1 + 0.04, Z_F1 - 0.14, Z_F1 - 0.02, "limestone_white")
        pav_wins = [
            (pmid, 1.80, Z_F1 + 0.72, Z_F1 + 2.38, "glass_arch", "keystone"),
            (pmid, 1.80, Z_F2 + 0.72, Z_F2 + 2.32, "glass_arch", "keystone"),
            (pmid, 1.62, Z_F3 + 0.65, Z_F3 + 2.05, "glass_arch", "keystone"),
        ]
        pops = [(cy - w * 0.5, cy + w * 0.5, z0, z1) for (cy, w, z0, z1, _, _) in pav_wins]
        _punched_wall_x(mb_shell, X_PAV, X_PAV + WALL_T, py0, py1, Z_F1, 9.48, pops, "brick_tan", uv_scale=0.6)
        mb_shell.box(X_PAV + WALL_T + 0.004, X_W - 0.004, py0, py0 + WALL_T, Z_F1, 9.48, "brick_tan", uv_scale=0.6)
        mb_shell.box(X_PAV + WALL_T + 0.004, X_W - 0.004, py1 - WALL_T, py1, Z_F1, 9.48, "brick_tan", uv_scale=0.6)
        mb_shell.box(X_W + WALL_T + 0.004, 590.35, py0, py0 + WALL_T, Z_EAVE_W, 9.48, "brick_tan", uv_scale=0.6)
        mb_shell.box(X_W + WALL_T + 0.004, 590.35, py1 - WALL_T, py1, Z_EAVE_W, 9.48, "brick_tan", uv_scale=0.6)
        mb_trim.box(X_PAV - 0.04, X_PAV - 0.005, py0 + 0.46, py1 - 0.46, Z_F2 - 0.12, Z_F2 + 0.04, "limestone_white")
        mb_trim.box(X_PAV - 0.04, X_PAV - 0.005, py0 + 0.46, py1 - 0.46, Z_F3 - 0.12, Z_F3 + 0.04, "limestone_white")
        _add_quoins_corner(mb_trim, X_PAV, py0, Z_F1, 9.44, +1, +1)
        _add_quoins_corner(mb_trim, X_PAV, py1, Z_F1, 9.44, +1, -1)
        mb_trim.box(X_PAV - 0.14, X_PAV + 0.22, py0 - 0.16, py1 + 0.16, 9.485, 9.62, "white_trim")
        mb_shell.prism_yz([(py0, 9.625), (py1, 9.625), (pmid, 10.90)], X_PAV + 0.02, X_PAV + WALL_T, "brick_tan", uv_scale=0.6)
        for side in (-1, 1):
            ye = py0 - 0.22 if side < 0 else py1 + 0.22
            pts = [(ye, 9.48), (pmid, 10.98), (pmid, 11.14), (ye, 9.64)] if side < 0 else [(pmid, 10.98), (ye, 9.48), (ye, 9.64), (pmid, 11.14)]
            mb_roof.prism_yz(pts, X_PAV - 0.09, X_RIDGE - 0.01, "shingle_roof", uv_scale=0.6)
            mb_trim.prism_yz(pts, X_PAV - 0.22, X_PAV - 0.10, "white_trim")
        for (cy, w, z0, z1, gm, st) in pav_wins:
            _add_window_x(mb_trim, mb_glass, X_PAV, X_PAV + WALL_T, cy, w, z0, z1, gm, st, outward=-1)

    # 4. TWO Compact Light-Grey Clapboard Attic Dormers (0 SAT!)
    for (dy0, dy1, dmid) in DORMER_BAYS:
        dx_f = X_W + 0.55
        dwin = [(dmid - 0.52, dmid + 0.52, Z_F3 + 0.65, Z_F3 + 1.95)]
        _punched_wall_x(mb_shell, dx_f, dx_f + 0.22, dy0, dy1, Z_EAVE_W + 0.15, 9.48, dwin, "clapboard_grey", uv_scale=0.8)
        mb_shell.box(dx_f + 0.225, 591.50, dy0, dy0 + 0.18, Z_EAVE_W + 0.15, 9.48, "clapboard_grey", uv_scale=0.8)
        mb_shell.box(dx_f + 0.225, 591.50, dy1 - 0.18, dy1, Z_EAVE_W + 0.15, 9.48, "clapboard_grey", uv_scale=0.8)
        mb_trim.box(dx_f - 0.035, dx_f - 0.005, dy0 - 0.02, dy0 + 0.12, Z_EAVE_W + 0.16, 9.475, "white_trim")
        mb_trim.box(dx_f - 0.035, dx_f - 0.005, dy1 - 0.12, dy1 + 0.02, Z_EAVE_W + 0.16, 9.475, "white_trim")
        mb_trim.prism_yz([(dy0 - 0.08, 9.485), (dy1 + 0.08, 9.485), (dmid, 10.22)], dx_f - 0.07, dx_f - 0.005, "white_trim")
        for side in (-1, 1):
            ye = dy0 - 0.14 if side < 0 else dy1 + 0.14
            pts = [(ye, 9.44), (dmid, 10.24), (dmid, 10.36), (ye, 9.56)] if side < 0 else [(dmid, 10.24), (ye, 9.44), (ye, 9.56), (dmid, 10.36)]
            mb_roof.prism_yz(pts, dx_f - 0.055, 592.30, "shingle_roof")
            mb_trim.prism_yz(pts, dx_f - 0.16, dx_f - 0.065, "white_trim")
        _add_window_x(mb_trim, mb_glass, dx_f, dx_f + 0.22, dmid, 1.04, Z_F3 + 0.65, Z_F3 + 1.95, "glass_arch", "plain", outward=-1)

    # 5. Center Grand 2-Story 4-Column Tuscan Portico + Crimson 'Φ Κ Τ' Pediment + '416' Mahogany Door
    px0, px1 = 585.20, X_W
    py_s, py_n = 90.15, 96.75
    # Elevated stone porch deck + CMU skirt + 6 front concrete steps (X = 583.75..585.20)
    mb_shell.box(px0, px1, py_s, py_n, Z_GROUND, Z_F1 - 0.12, "cmu_plinth", uv_scale=0.6)
    mb_trim.box(px0 - 0.05, px1 + 0.02, py_s - 0.05, py_n + 0.05, Z_F1 - 0.12, Z_F1, "concrete_walk")
    for s in range(6):
        sx0 = 585.20 - (s + 1) * 0.24
        sz1 = Z_F1 - (s + 1) * (Z_F1 / 7.0)
        mb_trim.box(sx0, sx0 + 0.25, Y_MID - 1.15, Y_MID + 1.15, Z_GROUND, sz1, "concrete_walk")
    # 4 Full-Height Slender White Tuscan Columns (plinth + shaft + neck + capital)
    for col_y in (90.48, 92.35, 94.55, 96.42):
        mb_trim.box(585.26, 585.64, col_y - 0.19, col_y + 0.19, Z_F1, Z_F1 + 0.22, "white_trim")
        mb_trim.cyl(585.45, col_y, Z_F1 + 0.22, 7.02, 0.145, "white_trim", segs=20, r_top=0.125)
        mb_trim.cyl(585.45, col_y, 7.02, 7.16, 0.155, "white_trim", segs=20, r_top=0.18)
        mb_trim.box(585.25, 585.65, col_y - 0.20, col_y + 0.20, 7.16, 7.26, "white_trim")
    # Black Wrought-Iron Porch Railings (between outer columns & sides) + Stair Handrails
    for (ry0, ry1) in ((90.62, 92.21), (94.69, 96.28)):
        mb_trim.box(585.42, 585.48, ry0, ry1, Z_F1 + 0.08, Z_F1 + 0.12, "wrought_iron")
        mb_trim.box(585.42, 585.48, ry0, ry1, Z_F1 + 0.86, Z_F1 + 0.91, "wrought_iron")
        for bi in range(11):
            by = ry0 + 0.08 + bi * ((ry1 - ry0 - 0.16) / 10.0)
            mb_trim.box(585.435, 585.465, by - 0.012, by + 0.012, Z_F1 + 0.12, Z_F1 + 0.86, "wrought_iron")
    for sy in (py_s + 0.12, py_n - 0.12):
        mb_trim.box(585.60, X_W, sy - 0.03, sy + 0.03, Z_F1 + 0.08, Z_F1 + 0.12, "wrought_iron")
        mb_trim.box(585.60, X_W, sy - 0.03, sy + 0.03, Z_F1 + 0.86, Z_F1 + 0.91, "wrought_iron")
        for bi in range(15):
            bx = 585.72 + bi * ((X_W - 585.84) / 14.0)
            mb_trim.box(bx - 0.012, bx + 0.012, sy - 0.012, sy + 0.012, Z_F1 + 0.12, Z_F1 + 0.86, "wrought_iron")
    for sy in (Y_MID - 1.08, Y_MID + 1.08):
        mb_trim.cyl_axis((585.30, sy, Z_F1 + 0.88), (583.76, sy, 0.92), 0.022, 0.022, "wrought_iron", 8)
        mb_trim.cyl_axis((583.76, sy, 0.0), (583.76, sy, 0.94), 0.022, 0.022, "wrought_iron", 8)
    # Portico Entablature, White Triangular Pediment, Ceiling & Roof
    mb_trim.box(585.18, X_W + 0.05, py_s - 0.10, py_n + 0.10, 7.26, 7.66, "white_trim")
    mb_trim.prism_yz([(py_s - 0.12, 7.66), (py_n + 0.12, 7.66), (Y_MID, 9.68)], 585.32, 585.56, "white_trim")
    # Crisp crimson serif 'Φ Κ Τ' Greek letters on transparent alpha (un-mirrored -X facing!)
    mb_trim.sign_quad(585.29, Y_MID, 7.78, 8.98, 3.05, "-X", "sign_pediment_pkt")
    for side in (-1, 1):
        ye = py_s - 0.24 if side < 0 else py_n + 0.24
        pts = [(ye, 7.56), (Y_MID, 9.76), (Y_MID, 9.94), (ye, 7.74)] if side < 0 else [(Y_MID, 9.76), (ye, 7.56), (ye, 7.74), (Y_MID, 9.94)]
        mb_roof.prism_yz(pts, 585.205, 591.20, "shingle_roof", uv_scale=0.6)
        mb_trim.prism_yz(pts, 585.02, 585.195, "white_trim")
    # Centered Mahogany Front Entry Door + White Pilasters + Engraved '416' Pediment (0 SAT!)
    mb_trim.box(X_W - 0.06, X_W - 0.005, Y_MID - 0.72, Y_MID - 0.58, Z_F1 + 0.005, Z_F1 + 2.25, "white_trim")
    mb_trim.box(X_W - 0.06, X_W - 0.005, Y_MID + 0.58, Y_MID + 0.72, Z_F1 + 0.005, Z_F1 + 2.25, "white_trim")
    mb_trim.box(X_W - 0.065, X_W - 0.005, Y_MID - 0.78, Y_MID + 0.78, Z_F1 + 2.255, Z_F1 + 2.375, "white_trim")
    mb_trim.prism_yz([(Y_MID - 0.84, Z_F1 + 2.38), (Y_MID + 0.84, Z_F1 + 2.38), (Y_MID, Z_F1 + 2.86)], X_W - 0.075, X_W - 0.005, "white_trim")
    mb_trim.sign_quad(X_W - 0.085, Y_MID, Z_F1 + 2.38, Z_F1 + 2.74, 0.72, "-X", "sign_416_alpha")
    mb_trim.box(X_W + 0.06, X_W + 0.14, Y_MID - 0.59, Y_MID + 0.59, Z_F1 + 0.005, Z_F1 + 2.245, "mahogany_wood")
    for (pz0, pz1) in ((Z_F1 + 0.20, Z_F1 + 0.72), (Z_F1 + 0.88, Z_F1 + 1.48), (Z_F1 + 1.62, Z_F1 + 2.08)):
        for (py0, py1) in ((Y_MID - 0.44, Y_MID - 0.08), (Y_MID + 0.08, Y_MID + 0.44)):
            mb_trim.box(X_W + 0.042, X_W + 0.056, py0, py1, pz0, pz1, "dark_wood")
            mb_trim.box(X_W + 0.025, X_W + 0.038, py0 + 0.04, py1 - 0.04, pz0 + 0.04, pz1 - 0.04, "mahogany_wood")
    mb_trim.cyl_axis((X_W + 0.01, Y_MID - 0.44, Z_F1 + 1.02), (X_W + 0.055, Y_MID - 0.44, Z_F1 + 1.02), 0.032, 0.032, "brass_metal", 12)
    mb_trim.box(X_W + 0.035, X_W + 0.055, Y_MID - 0.50, Y_MID + 0.50, Z_F1 + 0.02, Z_F1 + 0.14, "brass_metal")
    # Corner Quoins on NW & SW Corners + Authentic Red/White 'FDC' Sign on NW Brick Base!
    _add_quoins_corner(mb_trim, X_W, Y_S, Z_F1, Z_EAVE_W - 0.15, +1, +1)
    _add_quoins_corner(mb_trim, X_W, Y_N, Z_F1, Z_EAVE_W - 0.15, +1, -1)
    mb_trim.sign_quad(X_W - 0.025, Y_N - 0.78, Z_F1 + 0.35, Z_F1 + 0.60, 0.50, "-X", "sign_fdc")

    # 6. South & North Red-Brick Gable Walls (clean butt-joints strictly BETWEEN West & East walls — 0 corner SAT!)
    s_ops = [(cx - w * 0.5, cx + w * 0.5, z0, z1) for (cx, w, z0, z1, _, _) in SOUTH_WINS]
    _punched_wall_y(mb_shell, Y_S, Y_S + WALL_T, X_W + WALL_T + 0.004, X_SE - WALL_T - 0.004, Z_F1, Z_EAVE_W, s_ops, "brick_red", uv_scale=0.6)
    _punched_wall_y(mb_shell, Y_S, Y_S + WALL_T, 591.38, X_SE - WALL_T - 0.004, Z_EAVE_W + 0.004, Z_EAVE_E - 0.18, s_ops, "brick_red", uv_scale=0.6)
    mb_shell.prism_xz([(X_W + WALL_T + 0.004, Z_EAVE_W + 0.004), (591.376, Z_EAVE_W + 0.004), (591.376, Z_EAVE_E - 0.18)], Y_S, Y_S + WALL_T, "brick_red", uv_scale=0.6)
    mb_shell.prism_xz([(591.38, Z_EAVE_E - 0.176), (X_SE - WALL_T - 0.004, Z_EAVE_E - 0.176), (X_SE - WALL_T - 0.004, roof_z_at_x(X_SE - WALL_T) - 0.10), (X_RIDGE, Z_RIDGE - 0.08)], Y_S, Y_S + WALL_T, "brick_red", uv_scale=0.6)
    for bz in (Z_F2 - 0.14, Z_F3 - 0.14):
        mb_trim.box(X_W + 0.30, X_SE - 0.02, Y_S - 0.038, Y_S - 0.005, bz, bz + 0.18, "limestone_white")
    for (cx, w, z0, z1, gm, st) in SOUTH_WINS:
        _add_window_y(mb_trim, mb_glass, Y_S, Y_S + WALL_T, cx, w, z0, z1, gm, st, outward=-1)

    n_ops = [(cx - w * 0.5, cx + w * 0.5, z0, z1) for (cx, w, z0, z1, _, _) in NORTH_WINS]
    _punched_wall_y(mb_shell, Y_N - WALL_T, Y_N, X_W + WALL_T + 0.004, X_E - WALL_T - 0.004, Z_F1, Z_EAVE_W, n_ops, "brick_red", uv_scale=0.6)
    _punched_wall_y(mb_shell, Y_N - WALL_T, Y_N, 591.38, X_E - WALL_T - 0.004, Z_EAVE_W + 0.004, Z_EAVE_E - 0.18, n_ops, "brick_red", uv_scale=0.6)
    mb_shell.prism_xz([(X_W + WALL_T + 0.004, Z_EAVE_W + 0.004), (591.376, Z_EAVE_W + 0.004), (591.376, Z_EAVE_E - 0.18)], Y_N - WALL_T, Y_N, "brick_red", uv_scale=0.6)
    mb_shell.prism_xz([(591.38, Z_EAVE_E - 0.176), (X_E - WALL_T - 0.004, Z_EAVE_E - 0.176), (X_E - WALL_T - 0.004, roof_z_at_x(X_E - WALL_T) - 0.10), (X_RIDGE, Z_RIDGE - 0.08)], Y_N - WALL_T, Y_N, "brick_red", uv_scale=0.6)
    for bz in (Z_F2 - 0.14, Z_F3 - 0.14):
        mb_trim.box(X_W + 0.30, X_E - 0.02, Y_N + 0.005, Y_N + 0.038, bz, bz + 0.18, "limestone_white")
    for (cx, w, z0, z1, gm, st) in NORTH_WINS:
        _add_window_y(mb_trim, mb_glass, Y_N, Y_N - WALL_T, cx, w, z0, z1, gm, st, outward=+1)
    # Authentic North Basement Galvanized Circular Kitchen Exhaust Fan + Louver (gsv_01!)
    mb_trim.cyl_axis((597.8, Y_N - 0.02, 0.72), (597.8, Y_N + 0.24, 0.72), 0.36, 0.36, "galv_metal", 20)
    mb_trim.cyl_axis((596.6, Y_N - 0.02, 0.72), (596.6, Y_N + 0.14, 0.72), 0.18, 0.18, "galv_metal", 16)

    # 7. East 3-Story Light-Grey Clapboard Siding Facade + TWO Projecting 3F Gabled Bays + Rear Canopy (gsv_06!)
    e_ops = [(cy - w * 0.5, cy + w * 0.5, z0, z1) for (cy, w, z0, z1, _, _) in EAST_MAIN_WINS]
    e_ops.append((95.30, 96.30, Z_F1, Z_F1 + 2.18))  # Rear 1F entry door
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e_ops.append((ey0, ey1, Z_F1, Z_EAVE_E))
    _punched_wall_x(mb_shell, X_E - WALL_T, X_E, Y_STEP, Y_N, Z_F1, Z_EAVE_E, e_ops, "clapboard_grey", uv_scale=0.8)
    for (cy, w, z0, z1, gm, st) in EAST_MAIN_WINS:
        _add_window_x(mb_trim, mb_glass, X_E, X_E - WALL_T, cy, w, z0, z1, gm, st, outward=+1)
    # Rear 1F Door (6-panel molded door + upper 4-pane glazed vision lite + lever handle + brass kickplate!)
    mb_trim.box(X_E - 0.14, X_E - 0.06, 95.30, 96.30, Z_F1, Z_F1 + 1.18, "white_trim")
    mb_trim.box(X_E - 0.14, X_E - 0.06, 95.30, 95.44, Z_F1 + 1.18, Z_F1 + 2.18, "white_trim")
    mb_trim.box(X_E - 0.14, X_E - 0.06, 96.16, 96.30, Z_F1 + 1.18, Z_F1 + 2.18, "white_trim")
    mb_trim.box(X_E - 0.14, X_E - 0.06, 95.44, 96.16, Z_F1 + 2.04, Z_F1 + 2.18, "white_trim")
    mb_trim.box(X_E - 0.12, X_E - 0.08, 95.78, 95.82, Z_F1 + 1.18, Z_F1 + 2.04, "white_trim")
    mb_trim.box(X_E - 0.12, X_E - 0.08, 95.44, 96.16, Z_F1 + 1.59, Z_F1 + 1.63, "white_trim")
    mb_glass.glass_sheet(X_E - 0.10, X_E - 0.10, 95.44, 96.16, Z_F1 + 1.18, Z_F1 + 2.04, "X", "glass_arch")
    for py0, py1 in ((95.44, 95.74), (95.86, 96.16)):
        mb_trim.box(X_E - 0.06, X_E - 0.04, py0, py1, Z_F1 + 0.24, Z_F1 + 1.04, "limestone_white")
    mb_trim.box(X_E - 0.06, X_E - 0.035, 95.38, 96.22, Z_F1 + 0.02, Z_F1 + 0.16, "brass_metal")
    mb_trim.cyl_axis((X_E - 0.06, 95.40, Z_F1 + 0.98), (X_E + 0.02, 95.40, Z_F1 + 0.98), 0.015, 0.015, "chrome_metal", 10)
    mb_trim.cyl_axis((X_E + 0.01, 95.40, Z_F1 + 0.98), (X_E + 0.01, 95.52, Z_F1 + 0.98), 0.012, 0.012, "chrome_metal", 10)
    mb_trim.box(X_E, X_E + 1.35, 94.85, 96.75, Z_GROUND, Z_F1, "concrete_walk")
    for s in range(5):
        sy0 = 96.75 + s * 0.24
        sz1 = Z_F1 - (s + 1) * (Z_F1 / 6.0)
        mb_trim.box(X_E + 0.06, X_E + 1.25, sy0, sy0 + 0.25, Z_GROUND, sz1, "concrete_walk")
    mb_trim.cyl_axis((X_E + 1.20, 96.75, Z_F1 + 0.85), (X_E + 1.20, 97.95, 0.85), 0.02, 0.02, "wrought_iron", 8)
    mb_trim.cyl_axis((X_E + 1.20, 97.95, 0.0), (X_E + 1.20, 97.95, 0.88), 0.02, 0.02, "wrought_iron", 8)
    mb_trim.box(X_E - 0.02, X_E + 1.45, 94.75, 96.85, Z_F1 + 2.38, Z_F1 + 2.54, "white_trim")
    for cy_p in (94.92, 96.68):
        mb_trim.box(X_E + 1.18, X_E + 1.30, cy_p - 0.06, cy_p + 0.06, Z_F1, Z_F1 + 2.38, "white_trim")
    # TWO Projecting 3-Story East Clapboard Gabled Bays (gsv_06!, 0 SAT)
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        mb_shell.box(X_E + 0.004, X_EBAY, ey0, ey1, Z_GROUND, Z_F1 - 0.145, "cmu_plinth", uv_scale=0.6)
        ewins = [
            (emid, 1.25, Z_F1 + 0.85, Z_F1 + 2.30, "glass_arch", "plain"),
            (emid, 1.25, Z_F2 + 0.75, Z_F2 + 2.28, "glass_arch", "plain"),
            (emid, 1.25, Z_F3 + 0.75, Z_F3 + 2.15, "glass_arch", "plain"),
        ]
        eb_ops = [(cy - w * 0.5, cy + w * 0.5, z0, z1) for (cy, w, z0, z1, _, _) in ewins]
        _punched_wall_x(mb_shell, X_EBAY - WALL_T, X_EBAY, ey0, ey1, Z_F1, Z_EAVE_E, eb_ops, "clapboard_grey", uv_scale=0.8)
        mb_shell.box(X_E + 0.004, X_EBAY - WALL_T - 0.004, ey0, ey0 + WALL_T, Z_F1, Z_EAVE_E, "clapboard_grey", uv_scale=0.8)
        mb_shell.box(X_E + 0.004, X_EBAY - WALL_T - 0.004, ey1 - WALL_T, ey1, Z_F1, Z_EAVE_E, "clapboard_grey", uv_scale=0.8)
        mb_shell.prism_yz([(ey0, Z_EAVE_E + 0.004), (ey1, Z_EAVE_E + 0.004), (emid, 11.08)], X_EBAY - WALL_T, X_EBAY, "clapboard_grey", uv_scale=0.8)
        for side in (-1, 1):
            ye = ey0 - 0.18 if side < 0 else ey1 + 0.18
            pts = [(ye, Z_EAVE_E - 0.08), (emid, 11.12), (emid, 11.24), (ye, Z_EAVE_E + 0.04)] if side < 0 else [(emid, 11.12), (ye, Z_EAVE_E - 0.08), (ye, Z_EAVE_E + 0.04), (emid, 11.24)]
            mb_roof.prism_yz(pts, X_RIDGE + 0.40, X_EBAY + 0.11, "shingle_roof")
            mb_trim.prism_yz(pts, X_EBAY + 0.12, X_EBAY + 0.24, "white_trim")
        for (cy, w, z0, z1, gm, st) in ewins:
            _add_window_x(mb_trim, mb_glass, X_EBAY, X_EBAY - WALL_T, cy, w, z0, z1, gm, st, outward=+1)

    # SE Step-In Clapboard Walls (clean butt joints — 0 corner SAT!)
    mb_shell.box(X_SE + 0.004, X_E - WALL_T - 0.004, Y_STEP, Y_STEP + WALL_T, Z_F1, Z_EAVE_E, "clapboard_grey", uv_scale=0.8)
    mb_shell.prism_xz([(X_SE + 0.004, Z_EAVE_E + 0.004), (X_E - WALL_T - 0.004, Z_EAVE_E + 0.004), (X_E - WALL_T - 0.004, roof_z_at_x(X_E - WALL_T) - 0.06), (X_SE + 0.004, roof_z_at_x(X_SE) - 0.06)], Y_STEP, Y_STEP + WALL_T, "clapboard_grey", uv_scale=0.8)
    se_ops = [(cy - w * 0.5, cy + w * 0.5, z0, z1) for (cy, w, z0, z1, _, _) in SE_RET_WINS]
    _punched_wall_x(mb_shell, X_SE - WALL_T, X_SE, Y_S, Y_STEP, Z_F1, Z_EAVE_E, se_ops, "clapboard_grey", uv_scale=0.8)
    mb_shell.box(X_SE - WALL_T, X_SE, Y_S, Y_STEP, Z_EAVE_E + 0.004, roof_z_at_x(X_SE) - 0.06, "clapboard_grey", uv_scale=0.8)
    for (cy, w, z0, z1, gm, st) in SE_RET_WINS:
        _add_window_x(mb_trim, mb_glass, X_SE, X_SE - WALL_T, cy, w, z0, z1, gm, st, outward=+1)

    # 8. Main Charcoal-Shingle Pitched Roof (split cleanly around BOTH pavilions AND BOTH attic dormers — 0 blocked glazing!)
    w_pts = [(X_W - 0.35, Z_EAVE_W - 0.08), (X_RIDGE - 0.005, Z_RIDGE), (X_RIDGE - 0.005, Z_RIDGE + 0.18), (X_W - 0.35, Z_EAVE_W + 0.10)]
    for (ry0, ry1) in ((Y_S - 0.32, 83.34), (86.96, 87.34), (89.16, 97.74), (99.56, 99.94), (103.56, Y_N + 0.32)):
        mb_roof.prism_xz(w_pts, ry0, ry1, "shingle_roof", uv_scale=0.6)
    # Upper ridge fill behind pavilions (X >= 590.40) and behind attic dormers (X >= 591.30 — strictly behind dormer windows!)
    w_top = [(590.40, roof_z_at_x(590.40) - 0.08), (X_RIDGE - 0.005, Z_RIDGE), (X_RIDGE - 0.005, Z_RIDGE + 0.18), (590.40, roof_z_at_x(590.40) + 0.10)]
    for (ry0, ry1) in ((83.35, 86.95), (99.95, 103.55)):
        mb_roof.prism_xz(w_top, ry0, ry1, "shingle_roof", uv_scale=0.6)
    w_dorm = [(591.30, roof_z_at_x(591.30) - 0.08), (X_RIDGE - 0.005, Z_RIDGE), (X_RIDGE - 0.005, Z_RIDGE + 0.18), (591.30, roof_z_at_x(591.30) + 0.10)]
    for (ry0, ry1) in ((87.35, 89.15), (97.75, 99.55)):
        mb_roof.prism_xz(w_dorm, ry0, ry1, "shingle_roof", uv_scale=0.6)
    # East slopes (starting strictly at X_RIDGE + 0.005 so zero coplanar seam at X_RIDGE!)
    e_pts = [(X_RIDGE + 0.005, Z_RIDGE), (X_E + 0.35, Z_EAVE_E - 0.08), (X_E + 0.35, Z_EAVE_E + 0.10), (X_RIDGE + 0.005, Z_RIDGE + 0.18)]
    mb_roof.prism_xz(e_pts, Y_STEP + 0.005, Y_N + 0.32, "shingle_roof", uv_scale=0.6)
    se_z = roof_z_at_x(X_SE + 0.30)
    se_pts = [(X_RIDGE + 0.005, Z_RIDGE), (X_SE + 0.30, se_z - 0.08), (X_SE + 0.30, se_z + 0.10), (X_RIDGE + 0.005, Z_RIDGE + 0.18)]
    mb_roof.prism_xz(se_pts, Y_S - 0.32, Y_STEP - 0.005, "shingle_roof", uv_scale=0.6)
    mb_roof.box(X_RIDGE - 0.14, X_RIDGE + 0.14, Y_S - 0.34, Y_N + 0.34, Z_RIDGE + 0.185, Z_RIDGE + 0.28, "shingle_roof")
    mb_trim.box(X_W - 0.43, X_W - 0.356, Y_S - 0.32, Y_N + 0.32, Z_EAVE_W - 0.12, Z_EAVE_W + 0.10, "white_trim")
    mb_trim.box(X_E + 0.356, X_E + 0.43, Y_STEP - 0.25, Y_N + 0.32, Z_EAVE_E - 0.12, Z_EAVE_E + 0.10, "white_trim")
    # Brick chimney rising cleanly on South-East side of ridge (matches fireplace parlor!)
    mb_shell.box(594.85, 595.85, 84.05, 85.15, Z_EAVE_E, Z_RIDGE + 1.15, "brick_red", uv_scale=0.6)
    mb_trim.box(594.75, 595.95, 83.95, 85.25, Z_RIDGE + 1.15, Z_RIDGE + 1.30, "limestone_white")
    # Downspouts on corners (tan on brick front, white on East clapboard!)
    for (dx, dy, dz1, dm) in (
        (X_W - 0.06, Y_N - 0.18, Z_EAVE_W, "tan_gutter"),
        (X_W - 0.06, Y_S + 0.18, Z_EAVE_W, "tan_gutter"),
        (X_E + 0.06, Y_N - 0.18, Z_EAVE_E, "white_trim"),
        (X_E + 0.06, Y_STEP + 0.22, Z_EAVE_E, "white_trim"),
    ):
        mb_trim.box(dx - 0.04, dx + 0.04, dy - 0.04, dy + 0.04, Z_GROUND + 0.10, dz1 - 0.08, dm)

    return [
        mb_shell.finalize(col, root),
        mb_trim.finalize(col, root),
        mb_roof.finalize(col, root),
        mb_glass.finalize(col, root),
    ]
