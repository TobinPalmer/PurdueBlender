"""Exterior shell builder for Hillenbrand Hall (R185): Twin 8-story L-Towers,
4 Verdigris Octagonal Pavilions w/ Cupola Lanterns, NE Connector, SW 45-deg Diagonal Bar.
Strictly engineered for 0/0 SAT overlaps, 0 blocked exterior glazing, and 0 raw brick indoors."""
import math
from hill_core import (
    H_F1, H_FLOOR, NUM_FLOORS, Z_TOWER_ROOF, Z_TOWER_PARAPET, Z_TOWER_PENTHOUSE,
    OCT_APOTHEM, OCT_NW, OCT_NE, OCT_SE, OCT_SW,
    diag_to_world, oct_verts_2d,
)


def _add_punched_wall_axis(mb, fixed_coord, axis, t0, t1, z0, z1, thick, outward_sign,
                           n_bays, win_w, z_sill, z_head, add_bands=True, is_1f=False,
                           frosted_bays=()):
    """Punched masonry (0.20m) + inner drywall (0.10m) wall along X (axis='y') or Y (axis='x')."""
    span = t1 - t0
    if span < 0.4 or z1 <= z0:
        return
    if outward_sign > 0:
        eb0, eb1 = fixed_coord - 0.20, fixed_coord
        id0, id1 = fixed_coord - thick, fixed_coord - 0.212
        gl_c = fixed_coord - 0.14
        pil_0, pil_1 = fixed_coord + 0.008, fixed_coord + 0.06
        sill0, sill1 = fixed_coord - 0.198, fixed_coord + 0.04
    else:
        eb0, eb1 = fixed_coord, fixed_coord + 0.20
        id0, id1 = fixed_coord + 0.212, fixed_coord + thick
        gl_c = fixed_coord + 0.14
        pil_0, pil_1 = fixed_coord - 0.06, fixed_coord - 0.008
        sill0, sill1 = fixed_coord - 0.04, fixed_coord + 0.198

    def _seg(a0, a1, za, zb, mat, c0, c1):
        if a1 - a0 < 0.01 or zb - za < 0.01:
            return
        if axis == "y":
            mb.box(a0, a1, c0, c1, za, zb, mat)
        else:
            mb.box(c0, c1, a0, a1, za, zb, mat)

    if n_bays <= 0:
        _seg(t0, t1, z0, z1, "brick_main", eb0, eb1)
        _seg(t0, t1, z0, z1, "int_wall", id0, id1)
        return

    z_sill_top = z_sill - 0.065
    if is_1f:
        _seg(t0, t1, z0, min(z0 + 0.44, z_sill_top), "limestone", eb0, eb1)
        _seg(t0, t1, min(z0 + 0.44, z_sill_top), z_sill_top, "brick_main", eb0, eb1)
    elif add_bands and (z_sill_top - z0) >= 0.40:
        _seg(t0, t1, z0, z_sill_top - 0.26, "brick_main", eb0, eb1)
        _seg(t0, t1, z_sill_top - 0.26, z_sill_top - 0.13, "brick_charcoal", eb0, eb1)
        _seg(t0, t1, z_sill_top - 0.13, z_sill_top, "brick_terracotta", eb0, eb1)
    else:
        _seg(t0, t1, z0, z_sill_top, "brick_main", eb0, eb1)
    _seg(t0, t1, z0, z_sill, "int_wall", id0, id1)

    _seg(t0, t1, z_head, z1, "brick_main", eb0, eb1)
    _seg(t0, t1, z_head, z1, "int_wall", id0, id1)

    bay_len = span / n_bays
    w_eff = min(win_w, bay_len - 0.72)
    cur = t0
    for bi in range(n_bays):
        bc = t0 + (bi + 0.5) * bay_len
        wa, wb = bc - 0.5 * w_eff, bc + 0.5 * w_eff
        _seg(cur, wa, z_sill_top, z_head, "brick_main", eb0, eb1)
        _seg(cur, wa, z_sill, z_head, "int_wall", id0, id1)
        if not is_1f and add_bands and (wa - cur) > 0.50:
            pc = 0.5 * (cur + wa)
            _seg(pc - 0.13, pc + 0.13, z0 + 0.012, z1 - 0.012, "brick_main", pil_0, pil_1)
        _seg(wa + 0.008, wb - 0.008, z_sill_top + 0.004, z_sill - 0.004, "limestone", sill0, sill1)
        m_c0, m_c1 = gl_c - 0.036, gl_c + 0.036
        _seg(wa + 0.004, wa + 0.06, z_sill, z_head, "bronze_metal", m_c0, m_c1)
        _seg(wb - 0.06, wb - 0.004, z_sill, z_head, "bronze_metal", m_c0, m_c1)
        _seg(wa + 0.064, wb - 0.064, z_sill, z_sill + 0.056, "bronze_metal", m_c0, m_c1)
        _seg(wa + 0.064, wb - 0.064, z_head - 0.056, z_head, "bronze_metal", m_c0, m_c1)
        zt = z_head - 0.42
        _seg(wa + 0.064, wb - 0.064, zt - 0.022, zt + 0.022, "bronze_metal", m_c0, m_c1)
        _seg(bc - 0.03, bc + 0.03, z_sill + 0.06, zt - 0.026, "bronze_metal", m_c0, m_c1)
        _seg(bc - 0.03, bc + 0.03, zt + 0.026, z_head - 0.06, "bronze_metal", m_c0, m_c1)
        # Emit 2 crisp individual single-sheet glass panes cleanly flanking central mullion!
        gmat = "glass_frosted" if bi in frosted_bays else "glass_arch"
        za, zb = z_sill + 0.062, zt - 0.028
        for ga, gb in ((wa + 0.064, bc - 0.034), (bc + 0.034, wb - 0.064)):
            if axis == "y":
                if outward_sign > 0:
                    mb.glass_sheet((ga, gl_c, za), (gb, gl_c, za), (gb, gl_c, zb), (ga, gl_c, zb), gmat)
                else:
                    mb.glass_sheet((gb, gl_c, za), (ga, gl_c, za), (ga, gl_c, zb), (gb, gl_c, zb), gmat)
            else:
                if outward_sign > 0:
                    mb.glass_sheet((gl_c, gb, za), (gl_c, ga, za), (gl_c, ga, zb), (gl_c, gb, zb), gmat)
                else:
                    mb.glass_sheet((gl_c, ga, za), (gl_c, gb, za), (gl_c, gb, zb), (gl_c, ga, zb), gmat)
        cur = wb
    _seg(cur, t1, z_sill_top, z_head, "brick_main", eb0, eb1)
    _seg(cur, t1, z_sill, z_head, "int_wall", id0, id1)


def build_tower_wing(mb, x0, x1, y0, y1, open_sides=(), end_stair_box=None, corner_penthouse=False):
    """Build an 8-story Hillenbrand residential tower block with punched facades, flat roof & parapet."""
    thick = 0.34
    stair_face = end_stair_box[4] if end_stair_box is not None else None
    for fl in range(NUM_FLOORS):
        z0 = 0.0 if fl == 0 else H_F1 + (fl - 1) * H_FLOOR
        z1 = H_F1 if fl == 0 else z0 + H_FLOOR
        is_1f = (fl == 0)
        z_sill = z0 + (0.64 if is_1f else 0.98)
        z_head = z1 - (0.55 if is_1f else 0.44)
        xa = x0 + (thick + 0.008 if "W" not in open_sides else 0.0)
        xb = x1 - (thick + 0.008 if "E" not in open_sides else 0.0)
        if "S" not in open_sides:
            nb = 0 if stair_face == "S" else max(1, int((xb - xa - 1.2) // 3.8))
            _add_punched_wall_axis(mb, y0, "y", xa, xb, z0, z1, thick, -1, nb, 1.95 if not is_1f else 2.25, z_sill, z_head, add_bands=(stair_face != "S"), is_1f=is_1f)
        if "N" not in open_sides:
            nb = 0 if stair_face == "N" else max(1, int((xb - xa - 1.2) // 3.8))
            _add_punched_wall_axis(mb, y1, "y", xa, xb, z0, z1, thick, +1, nb, 1.95 if not is_1f else 2.25, z_sill, z_head, add_bands=(stair_face != "N"), is_1f=is_1f)
        if "W" not in open_sides:
            nb = 0 if stair_face == "W" else max(1, int((y1 - y0 - 1.2) // 3.8))
            # Acid-etched frosted privacy glass on 2F Showcase Suite Bathroom window (NW North Wing West bay 1)
            fb = (1,) if (fl == 1 and abs(x0 - (-1130.06)) < 0.1 and abs(y0 - (-50.456)) < 0.1) else ()
            _add_punched_wall_axis(mb, x0, "x", y0, y1, z0, z1, thick, -1, nb, 1.95 if not is_1f else 2.25, z_sill, z_head, add_bands=(stair_face != "W"), is_1f=is_1f, frosted_bays=fb)
        if "E" not in open_sides:
            nb = 0 if stair_face == "E" else max(1, int((y1 - y0 - 1.2) // 3.8))
            _add_punched_wall_axis(mb, x1, "x", y0, y1, z0, z1, thick, +1, nb, 1.95 if not is_1f else 2.25, z_sill, z_head, add_bands=(stair_face != "E"), is_1f=is_1f)

    # Inset flat EPDM roof strictly inside exterior wall thickness (0 overlap with wall tops!)
    rx0 = x0 + (thick + 0.012 if "W" not in open_sides else 0.012)
    rx1 = x1 - (thick + 0.012 if "E" not in open_sides else 0.012)
    ry0 = y0 + (thick + 0.012 if "S" not in open_sides else 0.012)
    ry1 = y1 - (thick + 0.012 if "N" not in open_sides else 0.012)
    mb.box(rx0, rx1, ry0, ry1, Z_TOWER_ROOF - 0.24, Z_TOWER_ROOF - 0.012, "epdm_roof")
    pt = 0.28
    pxa = x0 + (pt + 0.012 if "W" not in open_sides else 0.0)
    pxb = x1 - (pt + 0.012 if "E" not in open_sides else 0.0)
    if "S" not in open_sides:
        mb.box(pxa, pxb, y0, y0 + pt, Z_TOWER_ROOF + 0.008, Z_TOWER_PARAPET - 0.084, "brick_main")
        mb.box(pxa + 0.025, pxb - 0.025, y0 - 0.02, y0 + pt + 0.02, Z_TOWER_PARAPET - 0.076, Z_TOWER_PARAPET, "limestone")
    if "N" not in open_sides:
        mb.box(pxa, pxb, y1 - pt, y1, Z_TOWER_ROOF + 0.008, Z_TOWER_PARAPET - 0.084, "brick_main")
        mb.box(pxa + 0.025, pxb - 0.025, y1 - pt - 0.02, y1 + 0.02, Z_TOWER_PARAPET - 0.076, Z_TOWER_PARAPET, "limestone")
    c_y0 = y0 - (0.02 if "S" not in open_sides else -0.008)
    c_y1 = y1 + (0.02 if "N" not in open_sides else -0.008)
    if "W" not in open_sides:
        mb.box(x0, x0 + pt, y0, y1, Z_TOWER_ROOF + 0.008, Z_TOWER_PARAPET - 0.084, "brick_main")
        mb.box(x0 - 0.02, x0 + pt + 0.02, c_y0, c_y1, Z_TOWER_PARAPET - 0.076, Z_TOWER_PARAPET, "limestone")
    if "E" not in open_sides:
        mb.box(x1 - pt, x1, y0, y1, Z_TOWER_ROOF + 0.008, Z_TOWER_PARAPET - 0.084, "brick_main")
        mb.box(x1 - pt - 0.02, x1 + 0.02, c_y0, c_y1, Z_TOWER_PARAPET - 0.076, Z_TOWER_PARAPET, "limestone")

    if corner_penthouse:
        px0, px1 = x0 + 1.8, x1 - 1.8
        py0, py1 = y0 + 1.8, y1 - 1.8
        mb.box(px0, px1, py0, py1, Z_TOWER_ROOF + 0.005, Z_TOWER_ROOF + 3.40, "brick_main")
        mb.box(px0, px1, py0, py1, Z_TOWER_ROOF + 3.404, Z_TOWER_ROOF + 3.68, "brick_terracotta")
        mb.box(px0, px1, py0, py1, Z_TOWER_ROOF + 3.684, Z_TOWER_PENTHOUSE - 0.14, "brick_main")
        mb.box(px0 - 0.04, px1 + 0.04, py0 - 0.04, py1 + 0.04, Z_TOWER_PENTHOUSE - 0.136, Z_TOWER_PENTHOUSE, "limestone")
        # Slatted 3D dark-bronze louver bank (frame + 6 angled blades) on penthouse North/South faces
        for vy in (py0 - 0.06, py1 + 0.01):
            mb.box(px0 + 1.4, px1 - 1.4, vy, vy + 0.05, Z_TOWER_ROOF + 1.05, Z_TOWER_ROOF + 1.15, "bronze_metal")
            mb.box(px0 + 1.4, px1 - 1.4, vy, vy + 0.05, Z_TOWER_ROOF + 2.65, Z_TOWER_ROOF + 2.75, "bronze_metal")
            for bi in range(6):
                zb = Z_TOWER_ROOF + 1.24 + bi * 0.24
                mb.box(px0 + 1.45, px1 - 1.45, vy, vy + 0.045, zb, zb + 0.11, "bronze_metal")

    if end_stair_box is not None:
        sx0, sx1, sy0, sy1, _ = end_stair_box
        mb.box(sx0, sx1, sy0, sy1, 0.0, 0.45, "limestone")
        z_cur = 0.454
        for fl in range(1, NUM_FLOORS + 1):
            zb = H_F1 + (fl - 1) * H_FLOOR
            mb.box(sx0, sx1, sy0, sy1, z_cur, zb - 0.24, "brick_main")
            mb.box(sx0, sx1, sy0, sy1, zb - 0.236, zb - 0.12, "brick_charcoal")
            mb.box(sx0, sx1, sy0, sy1, zb - 0.116, zb, "brick_terracotta")
            z_cur = zb + 0.004
        mb.box(sx0, sx1, sy0, sy1, z_cur, Z_TOWER_PENTHOUSE - 0.14, "brick_main")
        mb.box(sx0 - 0.04, sx1 + 0.04, sy0 - 0.04, sy1 + 0.04, Z_TOWER_PENTHOUSE - 0.136, Z_TOWER_PENTHOUSE, "limestone")


def build_octagonal_pavilion(mb, cx, cy, open_edges, z_peak=9.85):
    """Iconic Hillenbrand verdigris octagonal pavilion (polychrome brick base, diamond-lattice
    sidelights, standing-seam verdigris fascia & pyramid, glazed 8-sided cupola lantern)."""
    pts_out = oct_verts_2d(cx, cy, OCT_APOTHEM)
    z_eave = 4.70
    z_fascia = 5.65
    z_cup_bot = z_peak - 1.50
    z_cup_top = z_peak - 0.70

    for k in range(8):
        p0, p1 = pts_out[k], pts_out[(k + 1) % 8]
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx / L, dy / L
        nx, ny = -dy / L, dx / L
        L_trim = L - 0.30

        if k in open_edges:
            mb.obox(mx + nx * 0.18, my + ny * 0.18, 4.20, L_trim - 0.10, 0.30, 0.98, yaw, "int_wall")
            continue

        e_cx, e_cy = mx + nx * 0.11, my + ny * 0.11
        i_cx, i_cy = mx + nx * 0.28, my + ny * 0.28
        g_cx, g_cy = mx + nx * 0.18, my + ny * 0.18

        mb.obox(e_cx, e_cy, 0.21, L_trim, 0.20, 0.42, yaw, "limestone")
        mb.obox(e_cx, e_cy, 0.625, L_trim, 0.20, 0.40, yaw, "brick_main")
        mb.obox(e_cx, e_cy, 0.90, L_trim, 0.20, 0.14, yaw, "brick_charcoal")
        mb.obox(e_cx, e_cy, 1.055, L_trim, 0.20, 0.16, yaw, "brick_terracotta")
        mb.obox(e_cx, e_cy, 1.17, L_trim, 0.24, 0.06, yaw, "limestone")
        mb.obox(e_cx, e_cy, 3.805, L_trim, 0.20, 0.16, yaw, "brick_terracotta")
        mb.obox(e_cx, e_cy, 4.295, L_trim, 0.20, 0.80, yaw, "brick_main")
        L_in = L - 0.58
        mb.obox(i_cx, i_cy, 0.625, L_in, 0.09, 1.14, yaw, "int_wall")
        mb.obox(i_cx, i_cy, 4.21, L_in, 0.09, 0.97, yaw, "int_wall")
        pier_w = 0.88
        win_w = L_trim - 2.0 * pier_w
        for sgn in (-1.0, 1.0):
            off = sgn * (0.5 * L_trim - 0.5 * pier_w)
            mb.obox(e_cx + tx * off, e_cy + ty * off, 2.46, pier_w, 0.20, 2.50, yaw, "brick_main")
            mb.obox(i_cx + tx * (sgn * (0.5 * L_in - 0.36)), i_cy + ty * (sgn * (0.5 * L_in - 0.36)),
                    2.46, 0.72, 0.09, 2.50, yaw, "int_wall")
        mb.obox(g_cx, g_cy, 1.23, win_w - 0.02, 0.08, 0.055, yaw, "bronze_metal")
        mb.obox(g_cx, g_cy, 3.69, win_w - 0.02, 0.08, 0.055, yaw, "bronze_metal")
        mb.obox(g_cx, g_cy, 3.16, win_w - 0.12, 0.07, 0.045, yaw, "bronze_metal")
        for u_off in (-0.5 * win_w + 0.03, -0.26 * win_w, 0.26 * win_w, 0.5 * win_w - 0.03):
            mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 2.20, 0.055, 0.08, 1.86, yaw, "bronze_metal")
            mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 3.42, 0.055, 0.08, 0.45, yaw, "bronze_metal")
        for sgn in (-1.0, 1.0):
            sl_c = sgn * 0.38 * win_w
            for dz in (1.78, 2.54):
                mb.obox(g_cx + tx * sl_c, g_cy + ty * sl_c, dz, 0.66, 0.03, 0.028, yaw, "bronze_metal")
        hw = 0.5 * win_w - 0.06
        for ua, ub in ((-0.5 * win_w + 0.065, -0.26 * win_w - 0.035),
                       (-0.26 * win_w + 0.035, 0.26 * win_w - 0.035),
                       (0.26 * win_w + 0.035, 0.5 * win_w - 0.065)):
            mb.glass_sheet((g_cx + tx * ua, g_cy + ty * ua, 1.265), (g_cx + tx * ub, g_cy + ty * ub, 1.265),
                           (g_cx + tx * ub, g_cy + ty * ub, 3.125), (g_cx + tx * ua, g_cy + ty * ua, 3.125), "glass_arch")

    # Watertight octagonal brick corner quoins + interior drywall corner seal (0 brick indoors!)
    for k in range(8):
        if (k in open_edges) and (((k - 1) % 8) in open_edges):
            continue
        vx, vy = pts_out[k]
        rvx, rvy = cx - vx, cy - vy
        rl = math.hypot(rvx, rvy)
        qx, qy = vx + (rvx / rl) * 0.10, vy + (rvy / rl) * 0.10
        mb.cyl(qx, qy, 0.020, 0.408, 0.125, 0.125, 8, "limestone")
        mb.cyl(qx, qy, 0.432, 4.680, 0.120, 0.120, 8, "brick_main")
        iqx, iqy = vx + (rvx / rl) * 0.28, vy + (rvy / rl) * 0.28
        mb.cyl(iqx, iqy, 0.056, 4.680, 0.095, 0.095, 8, "int_wall")

    # Hollow 8-sided cornice & standing-seam verdigris fascia ring walls (OPEN center exposing soaring timber dome!)
    pts_corn = oct_verts_2d(cx, cy, OCT_APOTHEM + 0.20)
    pts_fasc = oct_verts_2d(cx, cy, OCT_APOTHEM + 0.24)
    for k in range(8):
        p0, p1 = pts_fasc[k], pts_fasc[(k + 1) % 8]
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        nx_in, ny_in = -dy / L, dx / L
        nx_out, ny_out = dy / L, -dx / L
        mb.obox(mx + nx_in * 0.18, my + ny_in * 0.18, z_eave + 0.074, L - 0.34, 0.34, 0.132, yaw, "limestone")
        mb.obox(mx + nx_in * 0.16, my + ny_in * 0.16, 0.5 * (z_eave + 0.15 + z_fascia), L - 0.34, 0.28, z_fascia - z_eave - 0.15, yaw, "verdigris_metal")
        for s in range(1, 6):
            frac = s / 6.0
            rx = p0[0] + dx * frac + nx_out * 0.035
            ry = p0[1] + dy * frac + ny_out * 0.035
            mb.obox(rx, ry, 0.5 * (z_eave + 0.15 + z_fascia), 0.045, 0.055, z_fascia - z_eave - 0.16, yaw, "verdigris_metal")

    pts_r_bot = oct_verts_2d(cx, cy, OCT_APOTHEM + 0.24)
    pts_r_top = oct_verts_2d(cx, cy, 2.25)
    mb.frustum_poly(pts_r_bot, z_fascia + 0.004, pts_r_top, z_cup_bot, "verdigris_metal", cap_top=False, cap_bot=False)
    pts_i_bot = oct_verts_2d(cx, cy, OCT_APOTHEM - 0.36)
    pts_i_top = oct_verts_2d(cx, cy, 2.02)
    mb.frustum_poly(list(reversed(pts_i_bot)), z_eave + 0.12, list(reversed(pts_i_top)), z_cup_bot - 0.12,
                    "oak_wood", cap_top=False, cap_bot=False)

    pts_c = oct_verts_2d(cx, cy, 2.18)
    for k in range(8):
        p0, p1 = pts_c[k], pts_c[(k + 1) % 8]
        mb.cyl(p0[0], p0[1], z_cup_bot + 0.004, z_cup_top - 0.004, 0.075, 0.075, 8, "bronze_metal")
        mb.glass_sheet((p0[0], p0[1], z_cup_bot + 0.06), (p1[0], p1[1], z_cup_bot + 0.06),
                       (p1[0], p1[1], z_cup_top - 0.06), (p0[0], p0[1], z_cup_top - 0.06), "glass_arch")
    pts_cap_bot = oct_verts_2d(cx, cy, 2.48)
    pts_cap_top = oct_verts_2d(cx, cy, 0.18)
    mb.prism_poly(pts_cap_bot, z_cup_top + 0.004, z_cup_top + 0.12, "verdigris_metal")
    mb.frustum_poly(pts_cap_bot, z_cup_top + 0.124, pts_cap_top, z_peak - 0.12, "verdigris_metal", cap_top=True)
    mb.cyl(cx, cy, z_peak - 0.116, z_peak + 0.30, 0.065, 0.02, 8, "verdigris_metal")


def build_exterior_architecture(mb):
    """Build complete Hillenbrand Hall exterior with exact GIS FID 210 bounds & 0/0 SAT."""
    # === 1. NW 8-STORY L-SHAPED RESIDENTIAL TOWER ===
    build_tower_wing(mb, -1130.06, -1115.52, -65.23, -50.46, open_sides=("N", "W"), corner_penthouse=True)
    build_tower_wing(mb, -1130.06, -1115.52, -50.456, -22.78, open_sides=("S",),
                     end_stair_box=(-1130.06, -1119.51, -22.776, -19.594, "N"))
    build_tower_wing(mb, -1158.56, -1130.064, -65.23, -50.46, open_sides=("E",),
                     end_stair_box=(-1161.398, -1158.564, -65.23, -54.46, "W"))

    # === 2. SE 8-STORY L-SHAPED RESIDENTIAL TOWER ===
    build_tower_wing(mb, -1089.53, -1075.31, -105.85, -91.30, open_sides=("S", "E"), corner_penthouse=True)
    build_tower_wing(mb, -1089.53, -1075.31, -134.11, -105.854, open_sides=("N",),
                     end_stair_box=(-1089.53, -1079.08, -137.015, -134.114, "S"))
    build_tower_wing(mb, -1075.306, -1046.80, -105.85, -91.30, open_sides=("W",),
                     end_stair_box=(-1046.796, -1043.969, -105.85, -95.35, "E"))

    # === 3. FOUR ICONIC VERDIGRIS OCTAGONAL PAVILIONS ===
    build_octagonal_pavilion(mb, OCT_NW[0], OCT_NW[1], open_edges=(5, 6, 7), z_peak=9.85)
    build_octagonal_pavilion(mb, OCT_NE[0], OCT_NE[1], open_edges=(3, 4, 5), z_peak=9.85)
    build_octagonal_pavilion(mb, OCT_SE[0], OCT_SE[1], open_edges=(1, 2, 3), z_peak=9.85)
    build_octagonal_pavilion(mb, OCT_SW[0], OCT_SW[1], open_edges=(1, 2, 3), z_peak=10.25)

    # === 4. NE DINING CONNECTOR, NORTH & EAST ENTRANCE FACADES (Z = 0 -> 4.72m) ===
    mb.box(-1096.0, -1079.75, -78.10, -55.55, 4.44, 4.71, "epdm_roof")
    mb.box(-1102.24, -1096.02, -65.08, -55.55, 4.44, 4.71, "epdm_roof")
    mb.box(-1086.58, -1079.75, -55.50, -42.48, 4.44, 4.71, "epdm_roof")
    mb.box(-1079.70, -1066.48, -62.45, -55.55, 4.44, 4.71, "epdm_roof")
    # Fill triangular roof/ceiling spandrels between octagons & North/East entrance walls (0 sky leaks!)
    mb.prism_poly([(-1088.3, -42.46), (-1086.60, -42.46), (-1086.60, -44.20)], 4.44, 4.71, "epdm_roof")
    mb.prism_poly([(-1079.72, -42.46), (-1077.9, -42.46), (-1079.72, -44.20)], 4.44, 4.71, "epdm_roof")
    mb.prism_poly([(-1066.46, -55.52), (-1066.46, -53.9), (-1068.20, -55.52)], 4.44, 4.71, "epdm_roof")
    mb.prism_poly([(-1066.46, -64.3), (-1066.46, -62.48), (-1068.20, -62.48)], 4.44, 4.71, "epdm_roof")
    mb.box(-1088.6, -1077.6, -42.42, -42.12, 4.728, 5.02, "brick_main")
    mb.box(-1088.62, -1077.58, -42.44, -42.10, 5.028, 5.10, "limestone")
    mb.box(-1066.42, -1066.12, -64.6, -53.6, 4.728, 5.02, "brick_main")
    mb.box(-1066.44, -1066.10, -64.6, -53.6, 5.028, 5.10, "limestone")
    _add_punched_wall_axis(mb, -1102.60, "x", -65.10, -55.55, 0.0, 4.72, 0.34, -1, 2, 2.4, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -78.50, "y", -1089.30, -1079.65, 0.0, 4.72, 0.34, -1, 2, 2.4, 0.72, 3.45, is_1f=True)
    # Full-width North Entrance Wall closing completely to Oct_NW & Oct_NE diagonal faces!
    _add_punched_wall_axis(mb, -42.10, "y", -1088.3, -1077.9, 0.0, 4.72, 0.34, +1, 3, 2.55, 0.14, 3.22, is_1f=True)
    mb.box(-1087.2, -1079.0, -42.06, -40.25, 3.30, 4.42, "brick_main")
    mb.box(-1087.25, -1078.95, -42.06, -40.20, 4.424, 4.52, "limestone")
    mb.box(-1087.15, -1079.05, -42.06, -40.28, 3.25, 3.296, "ceiling_white")
    for cx_col in (-1086.90, -1079.30):
        mb.box(cx_col - 0.28, cx_col + 0.28, -40.82, -40.26, 0.0, 0.48, "limestone")
        mb.box(cx_col - 0.24, cx_col + 0.24, -40.78, -40.30, 0.484, 3.246, "brick_main")
    # Full-width East Courtyard Entrance Wall closing completely to Oct_NE & Oct_SE diagonal faces!
    _add_punched_wall_axis(mb, -1066.10, "x", -64.30, -53.90, 0.0, 4.72, 0.34, +1, 3, 2.55, 0.14, 3.22, is_1f=True)

    # === 4B. WATERTIGHT 1F CENTRAL CROSSING CONCOURSE (EXACT NON-OVERLAPPING POLYGON LINKING ALL 4 ZONES!) ===
    # Traces exact boundary between NW Tower, NE Dining Court, SE Tower, and SW Diagonal Bar (u=8.45)!
    p_nw_sw = diag_to_world(8.46, -18.70)
    p_se_sw = diag_to_world(8.46, 18.20)
    cross_poly = [
        (-1115.48, -59.18),
        (-1109.45, -59.18),
        (-1102.62, -65.12),
        (-1096.05, -65.12),
        (-1096.05, -78.14),
        (-1089.40, -78.54),
        (-1083.58, -85.20),
        (-1083.58, -91.26),
        (-1089.56, -91.26),
        (-1089.56, -97.35),
        p_se_sw,
        p_nw_sw,
        (-1121.65, -65.28),
        (-1115.48, -65.28),
    ]
    mb.prism_poly(cross_poly, 4.46, 4.71, "epdm_roof")
    mb.prism_poly(cross_poly, 4.30, 4.43, "ceiling_white")
    # Punched exterior walls along the 2 outer diagonal crossing links & 2 tower bridges:
    _add_punched_wall_axis(mb, -59.15, "y", -1115.45, -1109.45, 0.0, 4.72, 0.34, +1, 2, 2.0, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -1083.55, "x", -91.25, -85.20, 0.0, 4.72, 0.34, +1, 2, 2.0, 0.72, 3.45, is_1f=True)
    # Two 45-deg exterior glass/brick connector walls closing V49-V50 (NW) & V27-V28 (SE)
    for (ax, ay), (bx, by) in (
        ((-1109.45, -59.18), (-1102.62, -65.12)),
        ((-1089.40, -78.54), (-1083.58, -85.20)),
    ):
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx / L, dy / L
        nx, ny = -dy / L, dx / L  # inward
        mb.obox(mx + nx * 0.11, my + ny * 0.11, 0.456, L - 0.38, 0.22, 0.888, yaw, "brick_main")
        mb.obox(mx + nx * 0.11, my + ny * 0.11, 4.10, L - 0.38, 0.22, 1.24, yaw, "brick_main")
        mb.obox(mx + nx * 0.28, my + ny * 0.28, 0.48, L - 0.44, 0.10, 0.86, yaw, "int_wall")
        mb.obox(mx + nx * 0.28, my + ny * 0.28, 4.10, L - 0.44, 0.10, 1.24, yaw, "int_wall")
        mb.glass_sheet((mx - tx * (0.45 * L) + nx * 0.16, my - ty * (0.45 * L) + ny * 0.16, 0.92),
                       (mx + tx * (0.45 * L) + nx * 0.16, my + ty * (0.45 * L) + ny * 0.16, 0.92),
                       (mx + tx * (0.45 * L) + nx * 0.16, my + ty * (0.45 * L) + ny * 0.16, 3.46),
                       (mx - tx * (0.45 * L) + nx * 0.16, my - ty * (0.45 * L) + ny * 0.16, 3.46), "glass_arch")
    # Close West gap between NW Tower (-1121.68, -65.28) & V01 (-1121.84, -71.20) + South gap V14-V15!
    _add_punched_wall_axis(mb, -1121.70, "x", -71.10, -65.30, 0.0, 4.72, 0.34, -1, 1, 2.2, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -97.35, "y", -1095.10, -1089.58, 0.0, 4.72, 0.34, -1, 1, 2.2, 0.72, 3.45, is_1f=True)

    # === 5. SW 45-DEG DIAGONAL CENTRAL BAR (u in [8.5, 53.6], v in [-18.8, +18.3]) ===
    # Cut out central clerestory skylight well (v in [-5.45, +5.45], u in [10.0, 50.0]) so sunlight floods Data Mine!
    mb.obox_diag(8.5, 53.6, -18.8, -5.50, 4.46, 4.76, "epdm_roof")
    mb.obox_diag(8.5, 53.6, 5.50, 18.3, 4.46, 4.76, "epdm_roof")
    mb.obox_diag(8.5, 9.98, -5.48, 5.48, 4.46, 4.76, "epdm_roof")
    mb.obox_diag(50.02, 53.6, -5.48, 5.48, 4.46, 4.76, "epdm_roof")
    mb.obox_diag(53.605, 61.9, -18.8, -6.8, 4.46, 4.76, "epdm_roof")
    mb.obox_diag(8.5, 61.9, -18.8, -18.48, 4.764, 5.04, "brick_main")
    mb.obox_diag(8.5, 36.2, 17.98, 18.30, 4.764, 5.04, "brick_main")
    for v_sgn, v_wall, u_end, nb in ((-1.0, -18.68, 61.8, 10), (1.0, 18.18, 36.2, 5)):
        vi = v_wall - v_sgn * 0.21
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 0.0, 0.44, "limestone")
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 0.444, 0.96, "brick_main")
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 3.45, 4.455, "brick_main")
        mb.obox_diag(8.7, u_end - 0.2, vi - 0.045, vi + 0.045, 0.05, 0.96, "int_wall")
        mb.obox_diag(8.7, u_end - 0.2, vi - 0.045, vi + 0.045, 3.45, 4.455, "int_wall")
        bay_l = (u_end - 8.5) / nb
        for bi in range(nb):
            ua = 8.5 + bi * bay_l
            ub = ua + bay_l
            pw = 1.45
            mb.obox_diag(ua, ua + pw, v_wall - 0.10, v_wall + 0.10, 0.964, 3.446, "brick_main")
            mb.obox_diag(ua + 0.05, ua + pw - 0.05, vi - 0.045, vi + 0.045, 0.964, 3.446, "int_wall")
            wa, wb = ua + pw + 0.01, ub - 0.01
            mb.obox_diag(wa, wa + 0.055, v_wall - 0.035, v_wall + 0.035, 0.964, 3.446, "bronze_metal")
            mb.obox_diag(wb - 0.055, wb, v_wall - 0.035, v_wall + 0.035, 0.964, 3.446, "bronze_metal")
            mc = 0.5 * (wa + wb)
            mb.obox_diag(mc - 0.025, mc + 0.025, v_wall - 0.035, v_wall + 0.035, 0.964, 3.446, "bronze_metal")
            # Acid-etched frosted privacy glass for ADA Restroom bays (u in 26.6..38.0 -> bi in 3,4,5 on NW flank!)
            gmat = "glass_frosted" if (v_sgn < 0 and bi in (3, 4, 5)) else "glass_arch"
            for ga, gb in ((wa + 0.06, mc - 0.03), (mc + 0.03, wb - 0.06)):
                mb.glass_sheet(diag_to_world(ga, v_wall) + (0.98,), diag_to_world(gb, v_wall) + (0.98,),
                               diag_to_world(gb, v_wall) + (3.42,), diag_to_world(ga, v_wall) + (3.42,), gmat)
    mb.obox_diag(61.78, 61.98, -18.55, -6.90, 0.0, 4.455, "brick_main")
    mb.obox_diag(61.56, 61.66, -18.40, -7.05, 0.05, 4.455, "int_wall")
    # Close SW wall segment between SW Entrance Gable (v=+6.15) and Oct_SW South Rotunda (v=+10.4) at u=53.5!
    mb.obox_diag(53.40, 53.60, 6.18, 10.60, 0.0, 4.29, "brick_main")
    mb.obox_diag(53.24, 53.34, 6.20, 10.50, 0.05, 4.29, "int_wall")

    # Iconic Diagonal Verdigris Clerestory Monitor Ridge (Z=4.764 -> 8.95m, open punched clerestory + bright vaulted ceiling!)
    for sgn in (-1.0, 1.0):
        v0, v1 = (sgn * 5.50, sgn * 5.80) if sgn > 0 else (-5.80, -5.50)
        vc = sgn * 5.65
        mb.obox_diag(10.0, 50.0, v0, v1, 4.768, 4.88, "bronze_metal")
        mb.obox_diag(10.0, 50.0, v0, v1, 5.96, 6.08, "bronze_metal")
        for bi in range(8):
            ua = 10.0 + bi * 5.0
            ub = ua + 5.0
            mb.obox_diag(ua, ua + 0.14, v0, v1, 4.884, 5.956, "bronze_metal")
            mb.glass_sheet(diag_to_world(ua + 0.15, vc) + (4.89,), diag_to_world(ub - 0.02, vc) + (4.89,),
                           diag_to_world(ub - 0.02, vc) + (5.95,), diag_to_world(ua + 0.15, vc) + (5.95,), "glass_arch")
        mb.obox_diag(49.86, 50.0, v0, v1, 4.884, 5.956, "bronze_metal")
    # End gable triangles closing monitor ridge at u=10.0 & u=50.0
    mb.obox_diag(9.96, 10.12, -5.50, 5.50, 4.77, 6.08, "int_wall")
    mb.obox_diag(49.88, 50.04, -5.50, 5.50, 4.77, 6.08, "int_wall")
    m_bot = [diag_to_world(9.6, -6.1), diag_to_world(50.4, -6.1), diag_to_world(50.4, 6.1), diag_to_world(9.6, 6.1)]
    m_top = [diag_to_world(11.2, -0.22), diag_to_world(48.8, -0.22), diag_to_world(48.8, 0.22), diag_to_world(11.2, 0.22)]
    mb.frustum_poly(m_bot, 6.084, m_top, 8.95, "verdigris_metal", cap_top=True)
    # Bright vaulted white interior ceiling soffit directly beneath monitor roof!
    mi_bot = [diag_to_world(10.1, -5.5), diag_to_world(49.9, -5.5), diag_to_world(49.9, 5.5), diag_to_world(10.1, 5.5)]
    mi_top = [diag_to_world(11.4, -0.20), diag_to_world(48.6, -0.20), diag_to_world(48.6, 0.20), diag_to_world(11.4, 0.20)]
    mb.frustum_poly(list(reversed(mi_bot)), 6.02, list(reversed(mi_top)), 8.75, "ceiling_white", cap_top=True)

    # Rooftop Mechanical Well & 3 White Commercial AHUs (verified in esri_z19_hill_aerial.jpg!)
    for ahu_u in (16.5, 26.5, 36.5):
        mb.obox_diag(ahu_u - 2.4, ahu_u + 2.4, -14.2, -9.4, 4.765, 6.50, "hvac_white")
        mb.obox_diag(ahu_u - 2.0, ahu_u + 2.0, -13.8, -9.8, 6.504, 6.68, "bronze_metal")
    mb.obox_diag(12.0, 41.0, -15.4, -15.15, 4.765, 6.72, "bronze_metal")

    # SW Pitched Verdigris Entrance Gable (V04..V06: u in [53.62, 62.95], v in [-6.75, +6.15], peak 9.55m!)
    mb.obox_diag(53.62, 62.95, -6.75, -6.50, 0.0, 4.82, "brick_main")
    mb.obox_diag(53.62, 62.95, 5.90, 6.15, 0.0, 4.82, "brick_main")
    mb.obox_diag(53.65, 62.70, -6.48, -6.38, 0.05, 4.45, "int_wall")
    mb.obox_diag(53.65, 62.70, 5.78, 5.88, 0.05, 4.45, "int_wall")
    mb.obox_diag(62.72, 62.95, -6.48, -2.60, 0.0, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, 2.60, 5.88, 0.0, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, -2.60, 2.60, 3.25, 4.82, "brick_main")
    mb.obox_diag(62.78, 62.86, -2.58, -2.50, 0.0, 3.24, "bronze_metal")
    mb.obox_diag(62.78, 62.86, 2.50, 2.58, 0.0, 3.24, "bronze_metal")
    mb.obox_diag(62.78, 62.86, -0.04, 0.04, 0.0, 3.24, "bronze_metal")
    for va, vb in ((-2.48, -0.06), (0.06, 2.48)):
        mb.glass_sheet(diag_to_world(62.82, va) + (0.04,), diag_to_world(62.82, vb) + (0.04,),
                       diag_to_world(62.82, vb) + (3.20,), diag_to_world(62.82, va) + (3.20,), "glass_arch")
    g_bot = [diag_to_world(53.62, -7.0), diag_to_world(63.2, -7.0), diag_to_world(63.2, 6.4), diag_to_world(53.62, 6.4)]
    g_top = [diag_to_world(54.0, -0.22), diag_to_world(62.8, -0.22), diag_to_world(62.8, 0.22), diag_to_world(54.0, 0.22)]
    mb.frustum_poly(g_bot, 4.824, g_top, 9.55, "verdigris_metal", cap_top=True)
