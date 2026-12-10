"""Georgian Revival Exterior Shell, 4-Column Portico, LiDAR-Measured Gabled Standing-Seam Metal Roof,
Single-Sheet Backfacing Glazing & Foundation Landscaping for Rank 108: Pi Kappa Alpha (629 N. University St.).
"""
import math
import random
import bmesh
from pike_config import (
    X_WEST, X_OUTER_E, X_MID_E, X_PORTICO_E,
    Y_S0, Y_S1, Y_P0, Y_P1, Y_N1, Y_N0, Y_CTR, EXT_T,
    Z_BASE, Z_F1, Z_F2, Z_F3, Z_EAVE, Z_RIDGE_MAIN, Z_RIDGE_WING, Z_PORTICO_PEAK, Z_CHIMNEY_TOP,
    EAST_OUTER_S_YS, EAST_MID_YS, EAST_OUTER_N_YS, WEST_YS, END_XS, WIN_W, WIN_ZS,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh,
)


def _add_tri_prism_y(bm, x0, x1, x_peak, z_base, z_peak, y0, y1, mat_idx):
    """Triangular gable prism extruded along Y from y0 to y1."""
    v0 = bm.verts.new((x0, y0, z_base))
    v1 = bm.verts.new((x1, y0, z_base))
    v2 = bm.verts.new((x_peak, y0, z_peak))
    v3 = bm.verts.new((x0, y1, z_base))
    v4 = bm.verts.new((x1, y1, z_base))
    v5 = bm.verts.new((x_peak, y1, z_peak))
    for face_vs in [(v0, v2, v1), (v3, v4, v5), (v0, v1, v4, v3), (v1, v2, v5, v4), (v2, v0, v3, v5)]:
        bm.faces.new(face_vs).material_index = mat_idx


def _add_roof_slope(bm, x_eave, z_eave, x_ridge, z_ridge, y0, y1, th, mat_idx):
    """Sloped standing-seam metal roof deck extruded along Y."""
    dx = x_ridge - x_eave
    dz = z_ridge - z_eave
    ln = math.hypot(dx, dz)
    # Upward normal perpendicular to slope
    nx, nz = -dz / ln, dx / ln
    if nz < 0:
        nx, nz = -nx, -nz
    pts = [
        (x_eave, y0, z_eave), (x_ridge, y0, z_ridge), (x_ridge, y1, z_ridge), (x_eave, y1, z_eave),
        (x_eave + nx * th, y0, z_eave + nz * th), (x_ridge + nx * th, y0, z_ridge + nz * th),
        (x_ridge + nx * th, y1, z_ridge + nz * th), (x_eave + nx * th, y1, z_eave + nz * th),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for ids in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in ids]).material_index = mat_idx


def _add_window(bm_trim, bm_glass, axis, x_or_y, sign, u_ctr, z0, z1, w,
                mt_trim, mt_shut, mt_lime, mg_idx, add_shutters=True):
    """Punched Georgian 6-over-6 window trim, limestone sill, louvered shutters & Backfacing single-sheet glass."""
    hw = 0.5 * w
    u0, u1 = u_ctr - hw, u_ctr + hw
    zm = 0.5 * (z0 + z1)
    # Trim depth: sits in front of glazing (offset 0.08..0.13 inward), glass cleanly at 0.175 inward (0 BVH overlap!)
    if axis == "y":  # Wall along Y (East sign=+1, West sign=-1); x_or_y is outer face X
        xf = x_or_y
        # Outer white brickmold casing + projecting limestone sill
        xo0, xo1 = (xf - 0.04, xf + 0.045) if sign > 0 else (xf - 0.045, xf + 0.04)
        xs0, xs1 = (xf - 0.04, xf + 0.075) if sign > 0 else (xf - 0.075, xf + 0.04)
        bm_box(bm_trim, xs0, xs1, u0 - 0.07, u1 + 0.07, z0 - 0.08, z0 + 0.01, mt_lime)
        bm_box(bm_trim, xo0, xo1, u0 - 0.06, u1 + 0.06, z1 - 0.01, z1 + 0.07, mt_trim)
        bm_box(bm_trim, xo0, xo1, u0 - 0.06, u0 + 0.02, z0, z1, mt_trim)
        bm_box(bm_trim, xo0, xo1, u1 - 0.02, u1 + 0.06, z0, z1, mt_trim)
        # White interior window reveal/jamb casing lining all 4 inner edges (ZERO raw exterior brick visible indoors!)
        xi0, xi1 = (xf - EXT_T - 0.008, xf - 0.03) if sign > 0 else (xf + 0.03, xf + EXT_T + 0.008)
        bm_box(bm_trim, xi0, xi1, u0, u0 + 0.018, z0, z1, mt_trim)
        bm_box(bm_trim, xi0, xi1, u1 - 0.018, u1, z0, z1, mt_trim)
        bm_box(bm_trim, xi0, xi1, u0, u1, z0, z0 + 0.018, mt_trim)
        bm_box(bm_trim, xi0, xi1, u0, u1, z1 - 0.018, z1, mt_trim)
        # Inner 1-over-1 double-hung sash meeting rail (matches pike_chapter_house_2023.jpg!) strictly at inward 0.07..0.12
        xm0, xm1 = (xf - 0.12, xf - 0.07) if sign > 0 else (xf + 0.07, xf + 0.12)
        bm_box(bm_trim, xm0, xm1, u0 + 0.018, u1 - 0.018, zm - 0.022, zm + 0.022, mt_trim)
        # White louvered shutters flanking East facade windows!
        if add_shutters:
            sh0, sh1 = (xf + 0.006, xf + 0.046) if sign > 0 else (xf - 0.046, xf - 0.006)
            sw = 0.42
            for su0, su1 in [(u0 - 0.07 - sw, u0 - 0.07), (u1 + 0.07, u1 + 0.07 + sw)]:
                bm_box(bm_trim, sh0, sh1, su0, su1, z0 + 0.02, z1 - 0.01, mt_shut)
                sl0, sl1 = (sh1, sh1 + 0.012) if sign > 0 else (sh0 - 0.012, sh0)
                for k in range(8):
                    sz = z0 + 0.14 + k * ((z1 - z0 - 0.26) / 7.0)
                    bm_box(bm_trim, sl0, sl1, su0 + 0.05, su1 - 0.05, sz, sz + 0.025, mt_trim)
        # Separate upper & lower Backfacing glazing panes strictly clear of meeting rail & jambs (0 BVH overlaps, 0 blocked!)
        xg = xf - 0.175 * sign
        for za, zb in [(z0 + 0.03, zm - 0.032), (zm + 0.032, z1 - 0.03)]:
            gpts = ([(xg, u0 + 0.03, za), (xg, u1 - 0.03, za), (xg, u1 - 0.03, zb), (xg, u0 + 0.03, zb)]
                    if sign > 0 else
                    [(xg, u1 - 0.03, za), (xg, u0 + 0.03, za), (xg, u0 + 0.03, zb), (xg, u1 - 0.03, zb)])
            bm_glass.faces.new([bm_glass.verts.new(p) for p in gpts]).material_index = mg_idx
    else:  # Wall along X (North sign=+1, South sign=-1); x_or_y is outer face Y
        yf = x_or_y
        yo0, yo1 = (yf - 0.04, yf + 0.045) if sign > 0 else (yf - 0.045, yf + 0.04)
        ys0, ys1 = (yf - 0.04, yf + 0.075) if sign > 0 else (yf - 0.075, yf + 0.04)
        bm_box(bm_trim, u0 - 0.07, u1 + 0.07, ys0, ys1, z0 - 0.08, z0 + 0.01, mt_lime)
        bm_box(bm_trim, u0 - 0.06, u1 + 0.06, yo0, yo1, z1 - 0.01, z1 + 0.07, mt_trim)
        bm_box(bm_trim, u0 - 0.06, u0 + 0.02, yo0, yo1, z0, z1, mt_trim)
        bm_box(bm_trim, u1 - 0.02, u1 + 0.06, yo0, yo1, z0, z1, mt_trim)
        # White interior window reveal/jamb casing lining all 4 inner edges (ZERO raw exterior brick indoors!)
        yi0, yi1 = (yf - EXT_T - 0.008, yf - 0.03) if sign > 0 else (yf + 0.03, yf + EXT_T + 0.008)
        bm_box(bm_trim, u0, u0 + 0.018, yi0, yi1, z0, z1, mt_trim)
        bm_box(bm_trim, u1 - 0.018, u1, yi0, yi1, z0, z1, mt_trim)
        bm_box(bm_trim, u0, u1, yi0, yi1, z0, z0 + 0.018, mt_trim)
        bm_box(bm_trim, u0, u1, yi0, yi1, z1 - 0.018, z1, mt_trim)
        ym0, ym1 = (yf - 0.12, yf - 0.07) if sign > 0 else (yf + 0.07, yf + 0.12)
        bm_box(bm_trim, u0 + 0.018, u1 - 0.018, ym0, ym1, zm - 0.022, zm + 0.022, mt_trim)
        if add_shutters:
            sh0, sh1 = (yf + 0.006, yf + 0.046) if sign > 0 else (yf - 0.046, yf - 0.006)
            sw = 0.42
            for su0, su1 in [(u0 - 0.07 - sw, u0 - 0.07), (u1 + 0.07, u1 + 0.07 + sw)]:
                bm_box(bm_trim, su0, su1, sh0, sh1, z0 + 0.02, z1 - 0.01, mt_shut)
        yg = yf - 0.175 * sign
        for za, zb in [(z0 + 0.03, zm - 0.032), (zm + 0.032, z1 - 0.03)]:
            gpts = ([(u1 - 0.03, yg, za), (u0 + 0.03, yg, za), (u0 + 0.03, yg, zb), (u1 - 0.03, yg, zb)]
                    if sign > 0 else
                    [(u0 + 0.03, yg, za), (u1 - 0.03, yg, za), (u1 - 0.03, yg, zb), (u0 + 0.03, yg, zb)])
            bm_glass.faces.new([bm_glass.verts.new(p) for p in gpts]).material_index = mg_idx


def _add_organic_shrub(bm, cx, cy, z0, rx, ry, h, mat_leaf, seed=1):
    """Lush dense multi-frond diamond-leaf boxwood hedge/shrub (matching pike_chapter_house_2023.jpg!)."""
    rng = random.Random(seed)
    n_fronds = 165
    for _ in range(n_fronds):
        ang = rng.uniform(0, 2 * math.pi)
        rad = rng.uniform(0.05, 1.0) ** 0.65
        z_f = z0 + rng.uniform(0.08, 0.96) * h
        fx = cx + math.cos(ang) * rx * rad
        fy = cy + math.sin(ang) * ry * rad
        s = rng.uniform(0.18, 0.30)
        ca, sa = math.cos(ang), math.sin(ang)
        tilt = rng.uniform(0.06, 0.16)
        p0 = (fx - ca * s * 0.45, fy - sa * s * 0.45, z_f - tilt * 0.4)
        p1 = (fx - sa * s * 0.60, fy + ca * s * 0.60, z_f + tilt * 0.3)
        p2 = (fx + ca * s * 0.90, fy + sa * s * 0.90, z_f + tilt)
        p3 = (fx + sa * s * 0.60, fy - ca * s * 0.60, z_f + tilt * 0.3)
        bm.faces.new([bm.verts.new(p) for p in (p0, p1, p2, p3)]).material_index = mat_leaf


def _add_ornamental_tree(bm, cx, cy, z0, h, crown_r, mat_bark, mat_leaf, seed=10):
    """Lush multi-branch burgundy ornamental crabapple tree matching pike_chapter_house_2023.jpg."""
    rng = random.Random(seed)
    bm_cyl(bm, cx, cy, z0, z0 + h * 0.52, 0.07, 0.036, 10, mat_bark)
    for b in range(6):
        ang = b * (2 * math.pi / 6.0) + rng.uniform(-0.2, 0.2)
        bx, by = cx + math.cos(ang) * crown_r * 0.48, cy + math.sin(ang) * crown_r * 0.48
        bz0 = z0 + h * 0.36
        for _ in range(28):
            a2 = rng.uniform(0, 2 * math.pi)
            r2 = rng.uniform(0.04, crown_r * 0.68)
            lx = bx + math.cos(a2) * r2
            ly = by + math.sin(a2) * r2
            lz = bz0 + rng.uniform(0.0, h * 0.62)
            s = rng.uniform(0.16, 0.28)
            ca, sa = math.cos(a2), math.sin(a2)
            pts = [
                (lx - ca * s * 0.45, ly - sa * s * 0.45, lz - 0.05),
                (lx - sa * s * 0.55, ly + ca * s * 0.55, lz + 0.05),
                (lx + ca * s * 0.92, ly + sa * s * 0.92, lz + 0.12),
                (lx + sa * s * 0.55, ly - ca * s * 0.55, lz + 0.05),
            ]
            bm.faces.new([bm.verts.new(p) for p in pts]).material_index = mat_leaf


def _add_picnic_bench(bm, cx, cy, z0, mat_wood, mat_iron):
    """Classic wooden fraternity porch bench tucked beneath outer portico bays (pike_chapter_house_2023.jpg)."""
    bm_box(bm, cx - 0.28, cx + 0.28, cy - 0.72, cy + 0.72, z0 + 0.42, z0 + 0.47, mat_wood)
    bm_box(bm, cx - 0.26, cx - 0.20, cy - 0.72, cy + 0.72, z0 + 0.47, z0 + 0.88, mat_wood)
    for dy in (-0.58, 0.58):
        bm_box(bm, cx - 0.24, cx + 0.24, cy + dy - 0.03, cy + dy + 0.03, z0, z0 + 0.42, mat_iron)


def build_exterior(M, coll, root):
    """Build complete Georgian Revival exterior masonry, roof, 4-column portico, glazing, plaza & landscaping."""
    bm_wall = bmesh.new()
    bm_roof = bmesh.new()
    bm_trim = bmesh.new()
    bm_glass = bmesh.new()
    bm_site = bmesh.new()

    wall_mats = [M["brick"], M["brick_dark"], M["limestone"], M["plaster_cream"]]
    MW_BRICK, MW_BASE, MW_LIME, MW_PLAS = range(4)

    roof_mats = [M["metal_roof"], M["trim_white"], M["siding_white"], M["brick"], M["limestone"], M["wrought_iron"]]
    MR_METAL, MR_WHITE, MR_SIDING, MR_BRICK, MR_LIME, MR_IRON = range(6)

    trim_mats = [M["trim_white"], M["shutter_white"], M["limestone"], M["gold_3d"],
                 M["wrought_iron"], M["warm_glow"], M["tex_frieze"], M["tex_crest"], M["bench_wood"]]
    MT_WHITE, MT_SHUT, MT_LIME, MT_GOLD, MT_IRON, MT_GLOW, MT_FRIEZE, MT_CREST, MT_BENCH = range(9)

    glass_mats = [M["glass_ext"], M["glass_frosted"]]
    MG_CLEAR, MG_FROST = 0, 1

    site_mats = [M["concrete"], M["limestone"], M["tex_patio"], M["mulch"], M["bark"],
                 M["foliage_box"], M["foliage_pine"], M["foliage_red"]]
    MS_CONC, MS_LIME, MS_PATIO, MS_MULCH, MS_BARK, MS_BOX, MS_PINE, MS_RED = range(8)

    uv_t = bm_trim.loops.layers.uv.verify()
    uv_s = bm_site.loops.layers.uv.verify()

    # 1. Raised Foundation Brick Water-Table (strictly <= Z_F1 - 0.035 so 1F marble/oak floors shine 100% cleanly!)
    for x0, x1, y0, y1 in [
        (X_WEST, X_OUTER_E, Y_S0, Y_S1),
        (X_WEST, X_MID_E, Y_S1, Y_N1),
        (X_WEST, X_OUTER_E, Y_N1, Y_N0),
    ]:
        bm_box(bm_wall, x0, x1, y0, y1, -0.18, Z_F1 - 0.035, MW_BASE)
    # Perimeter-only exterior limestone water-table cap band (strictly outside interior floor footprint!)
    bm_box(bm_wall, X_WEST - 0.03, X_WEST + 0.04, Y_S0 - 0.03, Y_N0 + 0.03, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)
    bm_box(bm_wall, X_OUTER_E - 0.04, X_OUTER_E + 0.03, Y_S0 - 0.03, Y_S1 + 0.03, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)
    bm_box(bm_wall, X_MID_E - 0.04, X_MID_E + 0.03, Y_S1 - 0.03, Y_N1 + 0.03, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)
    bm_box(bm_wall, X_OUTER_E - 0.04, X_OUTER_E + 0.03, Y_N1 - 0.03, Y_N0 + 0.03, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)
    bm_box(bm_wall, X_WEST - 0.03, X_OUTER_E + 0.03, Y_S0 - 0.03, Y_S0 + 0.04, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)
    bm_box(bm_wall, X_WEST - 0.03, X_OUTER_E + 0.03, Y_N0 - 0.04, Y_N0 + 0.03, Z_F1 - 0.04, Z_F1 + 0.02, MW_LIME)

    # 2. Punched Two-Layer Exterior Masonry Walls (Outer Brick 0.24 m + Inner Cream Plaster 0.10 m -> ZERO raw brick indoors!)
    def add_punched_ext_wall(axis, outer_coord, sign, u_min, u_max, openings):
        # sign = +1 means outer face is at +coord (East/North), wall goes inward (-sign * EXT_T)
        if sign > 0:
            bm_wall_with_openings(bm_wall, axis, outer_coord, -0.24, 0.0, u_min, u_max, Z_F1, Z_EAVE, openings, MW_BRICK)
            bm_wall_with_openings(bm_wall, axis, outer_coord, -EXT_T, -0.24, u_min, u_max, Z_F1, Z_EAVE, openings, MW_PLAS)
        else:
            bm_wall_with_openings(bm_wall, axis, outer_coord, 0.0, 0.24, u_min, u_max, Z_F1, Z_EAVE, openings, MW_BRICK)
            bm_wall_with_openings(bm_wall, axis, outer_coord, 0.24, EXT_T, u_min, u_max, Z_F1, Z_EAVE, openings, MW_PLAS)

    # (a) East Outer South Wing (X = X_OUTER_E, Y = Y_S0..Y_S1)
    ops_es = [(yc - 0.5 * WIN_W, yc + 0.5 * WIN_W, z0, z1) for yc in EAST_OUTER_S_YS for (z0, z1) in WIN_ZS]
    add_punched_ext_wall("y", X_OUTER_E, +1, Y_S0, Y_S1, ops_es)
    for yc in EAST_OUTER_S_YS:
        for z0, z1 in WIN_ZS:
            _add_window(bm_trim, bm_glass, "y", X_OUTER_E, +1, yc, z0, z1, WIN_W, MT_WHITE, MT_SHUT, MT_LIME, MG_CLEAR, True)

    # (b) East Central + Intermediate Continuous Brick Wall (X = X_MID_E, Y = Y_S1..Y_N1)
    ops_em = [(Y_CTR - 0.92, Y_CTR + 0.92, Z_F1, Z_F1 + 2.35)]  # Grand centered front Georgian entry door + sidelights!
    for yc in EAST_MID_YS:
        for fl_i, (z0, z1) in enumerate(WIN_ZS):
            if fl_i == 0 and abs(yc - Y_CTR) < 0.1:
                continue  # Front entry door occupies 1F center bay!
            ops_em.append((yc - 0.5 * WIN_W, yc + 0.5 * WIN_W, z0, z1))
    add_punched_ext_wall("y", X_MID_E, +1, Y_S1, Y_N1, ops_em)
    for yc in EAST_MID_YS:
        for fl_i, (z0, z1) in enumerate(WIN_ZS):
            if fl_i == 0 and abs(yc - Y_CTR) < 0.1:
                continue
            _add_window(bm_trim, bm_glass, "y", X_MID_E, +1, yc, z0, z1, WIN_W, MT_WHITE, MT_SHUT, MT_LIME, MG_CLEAR, True)

    # (c) East Outer North Wing (X = X_OUTER_E, Y = Y_N1..Y_N0)
    ops_en = [(yc - 0.5 * WIN_W, yc + 0.5 * WIN_W, z0, z1) for yc in EAST_OUTER_N_YS for (z0, z1) in WIN_ZS]
    add_punched_ext_wall("y", X_OUTER_E, +1, Y_N1, Y_N0, ops_en)
    for yc in EAST_OUTER_N_YS:
        for z0, z1 in WIN_ZS:
            _add_window(bm_trim, bm_glass, "y", X_OUTER_E, +1, yc, z0, z1, WIN_W, MT_WHITE, MT_SHUT, MT_LIME, MG_CLEAR, True)

    # (d) East Step-Back Return Walls at Y_S1 and Y_N1 (X = X_OUTER_E..X_MID_E)
    add_punched_ext_wall("x", Y_S1, -1, X_OUTER_E - EXT_T, X_MID_E, [])
    add_punched_ext_wall("x", Y_N1, +1, X_OUTER_E - EXT_T, X_MID_E, [])

    # (e) West Parking-Lot Elevation (X = X_WEST, Y = Y_S0..Y_N0) w/ Rear Vestibule Entry Door (Y=402.45) & Frosted Restroom Glazing!
    ops_w = [(402.45 - 0.62, 402.45 + 0.62, Z_F1, Z_F1 + 2.25)]  # Grounded West rear entry door!
    for yc in WEST_YS:
        for fl_i, (z0, z1) in enumerate(WIN_ZS):
            if fl_i == 0 and abs(yc - 402.45) < 0.1:
                continue
            ops_w.append((yc - 0.5 * WIN_W, yc + 0.5 * WIN_W, z0, z1))
    add_punched_ext_wall("y", X_WEST, -1, Y_S0, Y_N0, ops_w)
    for yc in WEST_YS:
        for fl_i, (z0, z1) in enumerate(WIN_ZS):
            if fl_i == 0 and abs(yc - 402.45) < 0.1:
                continue
            is_bath = (406.5 <= yc <= 413.5)
            _add_window(bm_trim, bm_glass, "y", X_WEST, -1, yc, z0, z1, WIN_W,
                        MT_WHITE, MT_SHUT, MT_LIME, MG_FROST if is_bath else MG_CLEAR, add_shutters=False)

    # (f) South & North Gable End Walls (Y = Y_S0 and Y = Y_N0, X = X_WEST..X_OUTER_E)
    ops_end = [(xc - 0.5 * WIN_W, xc + 0.5 * WIN_W, z0, z1) for xc in END_XS for (z0, z1) in WIN_ZS]
    add_punched_ext_wall("x", Y_S0, -1, X_WEST, X_OUTER_E, ops_end)
    add_punched_ext_wall("x", Y_N0, +1, X_WEST, X_OUTER_E, ops_end)
    for y_end, sgn in [(Y_S0, -1), (Y_N0, +1)]:
        for xc in END_XS:
            for z0, z1 in WIN_ZS:
                _add_window(bm_trim, bm_glass, "x", y_end, sgn, xc, z0, z1, WIN_W, MT_WHITE, MT_SHUT, MT_LIME, MG_CLEAR, True)

    # 3. Grand Georgian Front Entry Portal (X = X_MID_E, Y = Y_CTR = 403.65) + Rear West Entry Door!
    # White paneled front door + flanked sidelights + pilasters + triangular pediment hood + twin carriage lanterns
    bm_box(bm_trim, X_MID_E - 0.22, X_MID_E - 0.14, Y_CTR - 0.52, Y_CTR + 0.52, Z_F1, Z_F1 + 2.28, MT_WHITE)
    bm_box(bm_trim, X_MID_E - 0.14, X_MID_E - 0.10, Y_CTR - 0.36, Y_CTR + 0.36, Z_F1 + 0.18, Z_F1 + 0.96, MT_SHUT)
    bm_box(bm_trim, X_MID_E - 0.14, X_MID_E - 0.10, Y_CTR - 0.36, Y_CTR + 0.36, Z_F1 + 1.18, Z_F1 + 2.08, MT_SHUT)
    bm_cyl(bm_trim, X_MID_E - 0.10, Y_CTR + 0.40, Z_F1 + 0.96, Z_F1 + 1.04, 0.032, 0.032, 10, MT_GOLD)  # Brass knob
    # Sidelight glazing + mullions (strictly clear of frame!)
    for sy0, sy1 in [(Y_CTR - 0.86, Y_CTR - 0.56), (Y_CTR + 0.56, Y_CTR + 0.86)]:
        bm_box(bm_trim, X_MID_E - 0.18, X_MID_E - 0.12, sy0, sy1, Z_F1, Z_F1 + 0.55, MT_WHITE)
        gpts = [(X_MID_E - 0.175, sy0 + 0.03, Z_F1 + 0.58), (X_MID_E - 0.175, sy1 - 0.03, Z_F1 + 0.58),
                (X_MID_E - 0.175, sy1 - 0.03, Z_F1 + 2.24), (X_MID_E - 0.175, sy0 + 0.03, Z_F1 + 2.24)]
        bm_glass.faces.new([bm_glass.verts.new(p) for p in gpts]).material_index = MG_CLEAR
    # Flanking fluted white pilasters & classical triangular gabled door hood (Z = 2.75..3.38 m)
    for py in (Y_CTR - 1.02, Y_CTR + 1.02):
        bm_box(bm_trim, X_MID_E - 0.04, X_MID_E + 0.14, py - 0.11, py + 0.11, Z_F1, Z_F1 + 2.40, MT_WHITE)
    bm_box(bm_trim, X_MID_E - 0.04, X_MID_E + 0.24, Y_CTR - 1.16, Y_CTR + 1.16, Z_F1 + 2.34, Z_F1 + 2.52, MT_WHITE)
    # Triangular pediment over front door
    d_pts = [
        (X_MID_E - 0.02, Y_CTR - 1.16, Z_F1 + 2.52), (X_MID_E - 0.02, Y_CTR + 1.16, Z_F1 + 2.52), (X_MID_E - 0.02, Y_CTR, Z_F1 + 3.04),
        (X_MID_E + 0.22, Y_CTR - 1.16, Z_F1 + 2.52), (X_MID_E + 0.22, Y_CTR + 1.16, Z_F1 + 2.52), (X_MID_E + 0.22, Y_CTR, Z_F1 + 3.04),
    ]
    dvs = [bm_trim.verts.new(p) for p in d_pts]
    for ids in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]:
        bm_trim.faces.new([dvs[i] for i in ids]).material_index = MT_WHITE
    # Twin black wrought-iron carriage lanterns flanking the front door
    for ly in (Y_CTR - 1.38, Y_CTR + 1.38):
        bm_box(bm_trim, X_MID_E, X_MID_E + 0.18, ly - 0.07, ly + 0.07, Z_F1 + 1.88, Z_F1 + 1.94, MT_IRON)
        bm_box(bm_trim, X_MID_E + 0.04, X_MID_E + 0.17, ly - 0.06, ly + 0.06, Z_F1 + 1.56, Z_F1 + 1.88, MT_GLOW)
        bm_box(bm_trim, X_MID_E + 0.02, X_MID_E + 0.19, ly - 0.08, ly + 0.08, Z_F1 + 1.52, Z_F1 + 1.56, MT_IRON)

    # Rear West Parking-Lot Entry Door (X = X_WEST, Y = 402.45) w/ Upper Glazed Lite, Brass Handle, Sconce & Stoop!
    bm_box(bm_trim, X_WEST + 0.14, X_WEST + 0.22, 402.45 - 0.58, 402.45 + 0.58, Z_F1, Z_F1 + 2.22, MT_WHITE)
    bm_box(bm_trim, X_WEST + 0.11, X_WEST + 0.15, 402.45 - 0.34, 402.45 + 0.34, Z_F1 + 1.24, Z_F1 + 1.98, MT_IRON)  # Dark upper window sash
    bm_cyl(bm_trim, X_WEST + 0.12, 402.45 - 0.42, Z_F1 + 0.96, Z_F1 + 1.03, 0.028, 0.028, 8, MT_GOLD)
    bm_box(bm_trim, X_WEST - 0.05, X_WEST + 0.05, 402.45 - 0.66, 402.45 + 0.66, Z_F1 + 2.22, Z_F1 + 2.34, MT_WHITE)
    bm_box(bm_trim, X_WEST - 0.16, X_WEST, 402.45 - 0.07, 402.45 + 0.07, Z_F1 + 2.40, Z_F1 + 2.62, MT_GLOW)
    bm_box(bm_trim, X_WEST - 0.18, X_WEST, 402.45 - 0.09, 402.45 + 0.09, Z_F1 + 2.62, Z_F1 + 2.68, MT_IRON)
    bm_box(bm_site, X_WEST - 0.30, X_WEST + 0.02, 402.45 - 0.85, 402.45 + 0.85, 0.0, Z_F1, MS_CONC)

    # 4. Monumental 4-Column White Classical Portico (Y = Y_P0..Y_P1, X = X_MID_E..X_PORTICO_E, matching pike_chapter_house_2023.jpg!)
    col_x = X_PORTICO_E - 0.28  # -271.86 m
    col_ys = [398.90, 402.07, 405.23, 408.40]
    # Raised porch platform (Z = 0.00..0.46 m) + 3 concrete steps down to inlaid Π Κ Α brick terrace plaza!
    bm_box(bm_site, X_MID_E, X_PORTICO_E + 0.08, Y_P0 - 0.08, Y_P1 + 0.08, -0.04, Z_F1 + 0.01, MS_CONC)
    bm_box(bm_site, X_MID_E, X_PORTICO_E + 0.10, Y_P0 - 0.10, Y_P1 + 0.10, Z_F1 - 0.03, Z_F1 + 0.02, MS_LIME)
    for st in range(3):
        bm_box(bm_site, X_PORTICO_E + 0.08 + st * 0.32, X_PORTICO_E + 0.42 + st * 0.32,
               Y_P0 + 0.35, Y_P1 - 0.35, 0.0, Z_F1 - (st + 1) * 0.125, MS_CONC)
    # Brick-bordered concrete front terrace plaza w/ inlaid Π Κ Α letters (strictly inside X <= -269.35!)
    bm_box(bm_site, X_PORTICO_E + 1.04, -269.40, Y_P0 + 0.30, Y_P1 - 0.30, 0.0, 0.06, MS_CONC)
    bm_uv_quad(bm_site,
               (X_PORTICO_E + 1.06, Y_P0 + 0.32, 0.064), (X_PORTICO_E + 1.06, Y_P1 - 0.32, 0.064),
               (-269.42, Y_P1 - 0.32, 0.064), (-269.42, Y_P0 + 0.32, 0.064), MS_PATIO, uv_s)
    # 4 Colossal White Tuscan Columns
    for cy in col_ys:
        bm_box(bm_trim, col_x - 0.30, col_x + 0.30, cy - 0.30, cy + 0.30, Z_F1 + 0.02, Z_F1 + 0.30, MT_LIME)
        bm_cyl(bm_trim, col_x, cy, Z_F1 + 0.30, Z_F1 + 0.44, 0.27, 0.23, 18, MT_WHITE)
        bm_cyl(bm_trim, col_x, cy, Z_F1 + 0.44, 8.70, 0.225, 0.19, 20, MT_WHITE)
        bm_cyl(bm_trim, col_x, cy, 8.70, 8.86, 0.195, 0.275, 18, MT_WHITE)
        bm_box(bm_trim, col_x - 0.29, col_x + 0.29, cy - 0.29, cy + 0.29, 8.86, 8.96, MT_WHITE)
    # Classical Portico Entablature & Frieze reading PI KAPPA ALPHA!
    bm_box(bm_trim, X_MID_E, X_PORTICO_E + 0.06, Y_P0 - 0.10, Y_P1 + 0.10, 8.96, 9.65, MT_WHITE)
    bm_box(bm_trim, X_MID_E, X_PORTICO_E + 0.14, Y_P0 - 0.16, Y_P1 + 0.16, 9.56, 9.68, MT_WHITE)
    bm_uv_quad(bm_trim,
               (X_PORTICO_E + 0.066, Y_P0 - 0.04, 9.00), (X_PORTICO_E + 0.066, Y_P1 + 0.04, 9.00),
               (X_PORTICO_E + 0.066, Y_P1 + 0.04, 9.55), (X_PORTICO_E + 0.066, Y_P0 - 0.04, 9.55),
               MT_FRIEZE, uv_t)
    # 3D Gold Greek Letters Π Κ Α w/ true diagonal strokes for Κ & Α! + ΦΦΚΑ Crest Shield (between 2F & 3F!)
    gx = X_MID_E + 0.005
    def _gold_diag(ya, za, yb, zb, w_bar=0.052):
        dy, dz = yb - ya, zb - za
        ln = max(1e-4, math.hypot(dy, dz))
        py, pz = -dz / ln * (0.5 * w_bar), dy / ln * (0.5 * w_bar)
        pts = [(gx, ya - py, za - pz), (gx, ya + py, za + pz), (gx, yb + py, zb + pz), (gx, yb - py, zb - pz),
               (gx + 0.048, ya - py, za - pz), (gx + 0.048, ya + py, za + pz), (gx + 0.048, yb + py, zb + pz), (gx + 0.048, yb - py, zb - pz)]
        vs = [bm_trim.verts.new(p) for p in pts]
        for ids in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm_trim.faces.new([vs[i] for i in ids]).material_index = MT_GOLD
    # Π (at Y = Y_CTR - 0.52)
    bm_box(bm_trim, gx, gx + 0.048, Y_CTR - 0.68, Y_CTR - 0.62, 3.68, 4.18, MT_GOLD)
    bm_box(bm_trim, gx, gx + 0.048, Y_CTR - 0.40, Y_CTR - 0.34, 3.68, 4.18, MT_GOLD)
    bm_box(bm_trim, gx, gx + 0.048, Y_CTR - 0.70, Y_CTR - 0.32, 4.12, 4.19, MT_GOLD)
    # Κ (true diagonal upper & lower arms at Y = Y_CTR!)
    bm_box(bm_trim, gx, gx + 0.048, Y_CTR - 0.15, Y_CTR - 0.09, 3.68, 4.18, MT_GOLD)
    _gold_diag(Y_CTR - 0.10, 3.93, Y_CTR + 0.14, 4.16, 0.056)
    _gold_diag(Y_CTR - 0.04, 3.96, Y_CTR + 0.16, 3.69, 0.056)
    # Α (true diagonal A-frame legs + crossbar at Y = Y_CTR + 0.52!)
    _gold_diag(Y_CTR + 0.34, 3.69, Y_CTR + 0.52, 4.17, 0.056)
    _gold_diag(Y_CTR + 0.70, 3.69, Y_CTR + 0.52, 4.17, 0.056)
    bm_box(bm_trim, gx, gx + 0.048, Y_CTR + 0.40, Y_CTR + 0.64, 3.84, 3.90, MT_GOLD)
    # Shield & Diamond Crest (between 2F & 3F center windows, Z = 6.32..7.18 m)
    bm_uv_quad(bm_trim,
               (X_MID_E + 0.025, Y_CTR - 0.34, 6.32), (X_MID_E + 0.025, Y_CTR + 0.34, 6.32),
               (X_MID_E + 0.025, Y_CTR + 0.34, 7.18), (X_MID_E + 0.025, Y_CTR - 0.34, 7.18),
               MT_CREST, uv_t)
    # Twin wooden fraternity porch benches under the outer portico bays!
    _add_picnic_bench(bm_trim, X_MID_E + 0.55, 399.90, Z_F1 + 0.02, MT_BENCH, MT_IRON)
    _add_picnic_bench(bm_trim, X_MID_E + 0.55, 407.40, Z_F1 + 0.02, MT_BENCH, MT_IRON)

    # 5. LiDAR-Measured Gabled Standing-Seam Light-Gray Metal Roof (Z_EAVE=9.65, MAIN=12.25, WINGS=11.85, PORTICO=11.70!)
    ov = 0.42
    # Continuous white horizontal eave cornice / frieze band wrapping the entire stepped perimeter
    bm_box(bm_roof, X_WEST - ov, X_OUTER_E + ov, Y_S0 - ov, Y_S1 + 0.10, Z_EAVE - 0.24, Z_EAVE + 0.02, MR_WHITE)
    bm_box(bm_roof, X_WEST - ov, X_MID_E + ov, Y_S1 - 0.10, Y_N1 + 0.10, Z_EAVE - 0.24, Z_EAVE + 0.02, MR_WHITE)
    bm_box(bm_roof, X_WEST - ov, X_OUTER_E + ov, Y_N1 - 0.10, Y_N0 + ov, Z_EAVE - 0.24, Z_EAVE + 0.02, MR_WHITE)

    # Central + Intermediate Main Gable Roof (Y = Y_S1..Y_N1, Ridge X = -279.375, Z = 12.25 m)
    x_rm = 0.5 * (X_WEST + X_MID_E)
    _add_roof_slope(bm_roof, X_WEST - ov, Z_EAVE - 0.12, x_rm, Z_RIDGE_MAIN, Y_S1 - 0.10, Y_N1 + 0.10, 0.18, MR_METAL)
    _add_roof_slope(bm_roof, X_MID_E + ov, Z_EAVE - 0.12, x_rm, Z_RIDGE_MAIN, Y_S1 - 0.10, Y_N1 + 0.10, 0.18, MR_METAL)
    # Clean white stepped gable closures at Y_S1 and Y_N1 between Main Ridge (12.25) and Outer Wing Ridges (11.85)!
    _add_tri_prism_y(bm_roof, X_WEST, X_MID_E, x_rm, Z_EAVE, Z_RIDGE_MAIN, Y_S1 - 0.05, Y_S1 + 0.22, MR_SIDING)
    _add_tri_prism_y(bm_roof, X_WEST, X_MID_E, x_rm, Z_EAVE, Z_RIDGE_MAIN, Y_N1 - 0.22, Y_N1 + 0.05, MR_SIDING)

    # Outer South & North Wing Gabled Roofs (Ridge X = -279.99, Z = 11.85 m) + Red-Brick End Gable Triangles!
    x_rw = 0.5 * (X_WEST + X_OUTER_E)
    for ya, yb, yg_a, yg_b in [(Y_S0 - ov, Y_S1 + 0.10, Y_S0, Y_S0 + 0.30), (Y_N1 - 0.10, Y_N0 + ov, Y_N0 - 0.30, Y_N0)]:
        _add_roof_slope(bm_roof, X_WEST - ov, Z_EAVE - 0.12, x_rw, Z_RIDGE_WING, ya, yb, 0.18, MR_METAL)
        _add_roof_slope(bm_roof, X_OUTER_E + ov, Z_EAVE - 0.12, x_rw, Z_RIDGE_WING, ya, yb, 0.18, MR_METAL)
        _add_tri_prism_y(bm_roof, X_WEST, X_OUTER_E, x_rw, Z_EAVE - 0.05, Z_RIDGE_WING, yg_a, yg_b, MR_BRICK)
        # Articulated louvered white attic gable vent on each end gable!
        yv = yg_a - 0.04 if yg_a == Y_S0 else yg_b + 0.04
        bm_box(bm_roof, x_rw - 0.42, x_rw + 0.42, min(yv, 0.5 * (yg_a + yg_b)), max(yv, 0.5 * (yg_a + yg_b)),
               Z_EAVE + 0.58, Z_EAVE + 1.38, MR_WHITE)
        for lk in range(6):
            lz = Z_EAVE + 0.66 + lk * 0.115
            bm_box(bm_roof, x_rw - 0.34, x_rw + 0.34, yv - 0.02, yv + 0.02, lz, lz + 0.035, MR_IRON)

    # Projecting Central Portico Triangular Pediment & Standing-Seam Cross-Gable Roof (Z = 9.65 .. 11.70 m!)
    p_x0, p_x1 = X_PORTICO_E + 0.08, x_rm + 0.25  # runs East -> West right into main ridge!
    # Horizontal white lap-siding triangular tympanum on East front face of portico
    pv = [
        bm_roof.verts.new((p_x0, Y_P0 - 0.10, Z_EAVE)), bm_roof.verts.new((p_x0, Y_P1 + 0.10, Z_EAVE)),
        bm_roof.verts.new((p_x0, Y_CTR, Z_PORTICO_PEAK)),
        bm_roof.verts.new((X_MID_E, Y_P0 - 0.10, Z_EAVE)), bm_roof.verts.new((X_MID_E, Y_P1 + 0.10, Z_EAVE)),
        bm_roof.verts.new((X_MID_E, Y_CTR, Z_PORTICO_PEAK)),
    ]
    for ids in [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]:
        bm_roof.faces.new([pv[i] for i in ids]).material_index = MR_SIDING
    # Cross-gable light-gray standing-seam metal roof slopes running from portico peak back into main roof!
    for y_side in (Y_P0 - 0.26, Y_P1 + 0.26):
        dy = Y_CTR - y_side
        dz = Z_PORTICO_PEAK - Z_EAVE
        ln = math.hypot(dy, dz)
        ny, nz = (-dz / ln, dy / ln)
        if nz < 0:
            ny, nz = -ny, -nz
        th = 0.18
        pts = [
            (p_x0 + 0.18, y_side, Z_EAVE - 0.06), (p_x0 + 0.18, Y_CTR, Z_PORTICO_PEAK),
            (p_x1, Y_CTR, Z_PORTICO_PEAK), (p_x1, y_side, Z_EAVE - 0.06),
            (p_x0 + 0.18, y_side + ny * th, Z_EAVE - 0.06 + nz * th),
            (p_x0 + 0.18, Y_CTR + ny * th, Z_PORTICO_PEAK + nz * th),
            (p_x1, Y_CTR + ny * th, Z_PORTICO_PEAK + nz * th),
            (p_x1, y_side + ny * th, Z_EAVE - 0.06 + nz * th),
        ]
        vs = [bm_roof.verts.new(p) for p in pts]
        for ids in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm_roof.faces.new([vs[i] for i in ids]).material_index = MR_METAL
        # Crisp white raking cornice trim along front portico gable edges!
        rpts = [
            (p_x0 + 0.04, y_side, Z_EAVE - 0.08), (p_x0 + 0.04, Y_CTR, Z_PORTICO_PEAK - 0.02),
            (p_x0 + 0.24, Y_CTR, Z_PORTICO_PEAK - 0.02), (p_x0 + 0.24, y_side, Z_EAVE - 0.08),
            (p_x0 + 0.04, y_side + ny * 0.22, Z_EAVE - 0.08 + nz * 0.22),
            (p_x0 + 0.04, Y_CTR + ny * 0.22, Z_PORTICO_PEAK - 0.02 + nz * 0.22),
            (p_x0 + 0.24, Y_CTR + ny * 0.22, Z_PORTICO_PEAK - 0.02 + nz * 0.22),
            (p_x0 + 0.24, y_side + ny * 0.22, Z_EAVE - 0.08 + nz * 0.22),
        ]
        rvs = [bm_roof.verts.new(p) for p in rpts]
        for ids in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            bm_roof.faces.new([rvs[i] for i in ids]).material_index = MR_WHITE

    # West-Edge Rooftop Brick Exhaust Chimney (LiDAR exact 13.05 m!) + 2 Small White Plumbing Vents (esri_z19_aerial.jpg!)
    bm_box(bm_roof, -285.55, -284.15, 406.50, 408.30, Z_EAVE - 0.20, Z_CHIMNEY_TOP - 0.14, MR_BRICK)
    bm_box(bm_roof, -285.65, -284.05, 406.40, 408.40, Z_CHIMNEY_TOP - 0.14, Z_CHIMNEY_TOP, MR_LIME)
    bm_box(bm_roof, -285.20, -284.50, 406.95, 407.85, Z_CHIMNEY_TOP, Z_CHIMNEY_TOP + 0.28, MR_IRON)
    for vy in (395.5, 413.2):
        bm_cyl(bm_roof, -281.40, vy, 11.20, 12.15, 0.09, 0.09, 10, MR_WHITE)

    # Crisp White Vertical Aluminum Downspouts at Wing Step-Backs & Corners (pike_chapter_house_2023.jpg!)
    for dx, dy in [(X_MID_E + 0.04, Y_N1 - 0.10), (X_MID_E + 0.04, Y_S1 + 0.10),
                   (X_OUTER_E + 0.04, Y_N0 - 0.14), (X_OUTER_E + 0.04, Y_S0 + 0.14),
                   (X_WEST - 0.04, Y_S0 + 0.14), (X_WEST - 0.04, Y_N0 - 0.14)]:
        bm_box(bm_trim, dx - 0.045, dx + 0.045, dy - 0.045, dy + 0.045, 0.05, Z_EAVE - 0.15, MT_WHITE)

    # 6. Foundation Mulch Beds, Organic Branching Boxwood Hedges & Ornamental Trees (Strictly Inside Manifest XY Bounds!)
    bm_box(bm_site, X_MID_E + 0.02, -270.60, Y_S1 + 0.10, Y_P0 - 0.15, 0.0, 0.05, MS_MULCH)
    bm_box(bm_site, X_MID_E + 0.02, -270.60, Y_P1 + 0.15, Y_N1 - 0.10, 0.0, 0.05, MS_MULCH)
    bm_box(bm_site, X_OUTER_E + 0.02, -271.50, Y_S0 + 0.30, Y_S1 - 0.10, 0.0, 0.05, MS_MULCH)
    bm_box(bm_site, X_OUTER_E + 0.02, -271.50, Y_N1 + 0.10, Y_N0 - 0.30, 0.0, 0.05, MS_MULCH)
    # Lush trimmed boxwood hedges & foundation shrubs matching pike_chapter_house_2023.jpg
    for idx, (sx, sy, rx, ry, sh) in enumerate([
        (-272.10, 393.40, 0.65, 1.35, 1.05), (-271.60, 396.40, 0.55, 1.15, 0.85),
        (-271.60, 410.90, 0.55, 1.15, 0.85), (-272.10, 413.80, 0.65, 1.35, 1.05),
        (-273.10, 385.60, 0.60, 1.25, 0.95), (-273.10, 389.20, 0.55, 1.05, 0.80),
        (-273.10, 418.20, 0.55, 1.05, 0.80), (-273.10, 422.10, 0.60, 1.25, 0.95),
    ]):
        _add_organic_shrub(bm_site, sx, sy, 0.05, rx, ry, sh, MS_BOX, seed=100 + idx)
    # Twin slender burgundy ornamental crabapple trees flanking the front plaza (pike_chapter_house_2023.jpg!)
    _add_ornamental_tree(bm_site, -270.65, 397.80, 0.05, 3.15, 0.95, MS_BARK, MS_RED, seed=201)
    _add_ornamental_tree(bm_site, -270.65, 416.80, 0.05, 3.35, 1.00, MS_BARK, MS_RED, seed=202)
    # Conical foundation evergreen at SE corner (visible in esri_z19_aerial.jpg!)
    _add_organic_shrub(bm_site, -272.60, 383.40, 0.05, 0.95, 0.95, 2.25, MS_PINE, seed=203)

    finish_mesh(bm_wall, "PKA_Exterior_Masonry", wall_mats, coll, root)
    finish_mesh(bm_roof, "PKA_Exterior_Roof", roof_mats, coll, root)
    finish_mesh(bm_trim, "PKA_Exterior_Trim_Portico", trim_mats, coll, root)
    finish_mesh(bm_glass, "PKA_Exterior_Glazing", glass_mats, coll, root)
    finish_mesh(bm_site, "PKA_Site_Plaza_Landscape", site_mats, coll, root)
