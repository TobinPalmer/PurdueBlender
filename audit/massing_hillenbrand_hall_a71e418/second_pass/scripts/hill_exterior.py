"""Exterior shell builder for Hillenbrand Hall (R185, r02): Twin 8-story L-Towers w/ paired
portrait windows & recessed penthouse/stairwell roofs, 4 Verdigris Octagonal Pavilions w/ solid
clerestory cupolas, standing-seam ribs & diamond-lattice sidelights, bright white TPO 1F roofs,
SE-screened AHU well, watertight perimeter & zero raw brick indoors."""
import math
from hill_core import (
    H_F1, H_FLOOR, NUM_FLOORS, Z_TOWER_ROOF, Z_TOWER_PARAPET, Z_TOWER_PENTHOUSE,
    OCT_APOTHEM, OCT_NW, OCT_NE, OCT_SE, OCT_SW,
    diag_to_world, oct_verts_2d,
)


def _add_punched_wall_axis(mb, fixed_coord, axis, t0, t1, z0, z1, thick, outward_sign,
                           n_bays, win_w, z_sill, z_head, add_bands=True, is_1f=False,
                           frosted_bays=(), is_entry_doors=False):
    """Punched masonry (0.20m) + inner drywall (0.10m) wall w/ drywall jamb returns (0 brick indoors!).
    Upper tower floors (not is_1f) use paired tall narrow portrait windows separated by brick piers
    matching purdue_hill_01_hillenbrand_exterior.jpg."""
    span = t1 - t0
    if span < 0.4 or z1 <= z0:
        return
    if outward_sign > 0:
        eb0, eb1 = fixed_coord - 0.20, fixed_coord
        id0, id1 = fixed_coord - thick, fixed_coord - 0.212
        gl_c = fixed_coord - 0.14
        pil_0, pil_1 = fixed_coord + 0.008, fixed_coord + 0.065
        sill0, sill1 = fixed_coord - 0.198, fixed_coord + 0.045
        jb0, jb1 = fixed_coord - thick + 0.008, fixed_coord - 0.214
    else:
        eb0, eb1 = fixed_coord, fixed_coord + 0.20
        id0, id1 = fixed_coord + 0.212, fixed_coord + thick
        gl_c = fixed_coord + 0.14
        pil_0, pil_1 = fixed_coord - 0.065, fixed_coord - 0.008
        sill0, sill1 = fixed_coord - 0.045, fixed_coord + 0.198
        jb0, jb1 = fixed_coord + 0.214, fixed_coord + thick - 0.008

    def _seg(a0, a1, za, zb, mat, c0, c1):
        if a1 - a0 < 0.008 or zb - za < 0.008:
            return
        if axis == "y":
            mb.box(a0, a1, c0, c1, za, zb, mat)
        else:
            mb.box(c0, c1, a0, a1, za, zb, mat)

    def _emit_glass(ga, gb, za, zb, gmat):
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

    if n_bays <= 0:
        _seg(t0, t1, z0, z1, "brick_main", eb0, eb1)
        _seg(t0, t1, z0, z1, "int_wall", id0, id1)
        return

    z_sill_top = z_sill - 0.065
    if is_1f:
        if z_sill_top > z0 + 0.06:
            _seg(t0, t1, z0, min(z0 + 0.44, z_sill_top), "limestone", eb0, eb1)
            if z_sill_top > z0 + 0.44:
                _seg(t0, t1, z0 + 0.444, z_sill_top, "brick_main", eb0, eb1)
            _seg(t0, t1, z0, z_sill, "int_wall", id0, id1)
    elif add_bands and (z_sill_top - z0) >= 0.40:
        _seg(t0, t1, z0, z_sill_top - 0.24, "brick_main", eb0, eb1)
        _seg(t0, t1, z_sill_top - 0.236, z_sill_top - 0.12, "brick_charcoal", eb0, eb1)
        _seg(t0, t1, z_sill_top - 0.116, z_sill_top, "brick_terracotta", eb0, eb1)
        _seg(t0, t1, z0, z_sill, "int_wall", id0, id1)
    else:
        _seg(t0, t1, z0, z_sill_top, "brick_main", eb0, eb1)
        _seg(t0, t1, z0, z_sill, "int_wall", id0, id1)

    _seg(t0, t1, z_head, z1, "brick_main", eb0, eb1)
    _seg(t0, t1, z_head, z1, "int_wall", id0, id1)

    bay_len = span / n_bays
    m_c0, m_c1 = gl_c - 0.036, gl_c + 0.036
    cur = t0
    for bi in range(n_bays):
        bc = t0 + (bi + 0.5) * bay_len
        gmat = "glass_frosted" if bi in frosted_bays else "glass_arch"
        if not is_1f:
            # PAIRED tall narrow portrait windows separated by solid brick pier (purdue_hill_01!)
            pw_mid = 0.42
            w_pane = min(0.76, 0.5 * (bay_len - 1.15 - pw_mid))
            wa1, wb1 = bc - 0.5 * pw_mid - w_pane, bc - 0.5 * pw_mid
            wa2, wb2 = bc + 0.5 * pw_mid, bc + 0.5 * pw_mid + w_pane
            # Outer brick pier before pair + proud vertical brick pilaster between suites
            _seg(cur, wa1, z_sill_top, z_head, "brick_main", eb0, eb1)
            _seg(cur, wa1, z_sill, z_head, "int_wall", id0, id1)
            if add_bands and (wa1 - cur) > 0.48:
                pc = 0.5 * (cur + wa1)
                _seg(pc - 0.14, pc + 0.14, z0 + 0.012, z1 - 0.012, "brick_main", pil_0, pil_1)
            # Center solid brick pier between the two paired portrait windows!
            _seg(wb1, wa2, z_sill_top, z_head, "brick_main", eb0, eb1)
            _seg(wb1, wa2, z_sill, z_head, "int_wall", id0, id1)
            for wa, wb in ((wa1, wb1), (wa2, wb2)):
                _seg(wa + 0.008, wb - 0.008, z_sill_top + 0.004, z_sill - 0.004, "limestone", sill0, sill1)
                # Interior bronze/drywall jamb return cleanly inside opening (0 coplanar overlap!)
                _seg(wa + 0.008, wa + 0.056, z_sill + 0.008, z_head - 0.008, "bronze_metal", m_c0, m_c1)
                _seg(wb - 0.056, wb - 0.008, z_sill + 0.008, z_head - 0.008, "bronze_metal", m_c0, m_c1)
                _seg(wa + 0.060, wb - 0.060, z_sill + 0.008, z_sill + 0.056, "bronze_metal", m_c0, m_c1)
                _seg(wa + 0.060, wb - 0.060, z_head - 0.056, z_head - 0.008, "bronze_metal", m_c0, m_c1)
                zm = 0.5 * (z_sill + z_head) + 0.10
                _seg(wa + 0.060, wb - 0.060, zm - 0.020, zm + 0.020, "bronze_metal", m_c0, m_c1)
                # Emit BOTH lower sash and upper transom glass (frosted on BOTH if frosted_bays!)
                _emit_glass(wa + 0.062, wb - 0.062, z_sill + 0.060, zm - 0.024, gmat)
                _emit_glass(wa + 0.062, wb - 0.062, zm + 0.024, z_head - 0.060, gmat)
            cur = wb2
        else:
            w_eff = min(win_w, bay_len - 0.72)
            wa, wb = bc - 0.5 * w_eff, bc + 0.5 * w_eff
            z_pier_bot = z0 if is_entry_doors else z_sill_top
            z_id_bot = z0 if is_entry_doors else z_sill
            _seg(cur, wa, z_pier_bot, z_head, "brick_main", eb0, eb1)
            _seg(cur, wa, z_id_bot, z_head, "int_wall", id0, id1)
            if not is_entry_doors:
                _seg(wa + 0.008, wb - 0.008, z_sill_top + 0.004, z_sill - 0.004, "limestone", sill0, sill1)
            _seg(wa + 0.008, wa + 0.06, z_sill + 0.008, z_head - 0.008, "bronze_metal", m_c0, m_c1)
            _seg(wb - 0.06, wb - 0.008, z_sill + 0.008, z_head - 0.008, "bronze_metal", m_c0, m_c1)
            _seg(wa + 0.064, wb - 0.064, z_sill + 0.008, z_sill + 0.060, "bronze_metal", m_c0, m_c1)
            _seg(wa + 0.064, wb - 0.064, z_head - 0.060, z_head - 0.008, "bronze_metal", m_c0, m_c1)
            zt = z_head - 0.52 if is_entry_doors else z_head - 0.42
            _seg(wa + 0.064, wb - 0.064, zt - 0.022, zt + 0.022, "bronze_metal", m_c0, m_c1)
            _seg(bc - 0.03, bc + 0.03, z_sill + 0.06, zt - 0.026, "bronze_metal", m_c0, m_c1)
            _seg(bc - 0.03, bc + 0.03, zt + 0.026, z_head - 0.06, "bronze_metal", m_c0, m_c1)
            if is_entry_doors:
                # Stainless commercial door push/pull handles on center door bay
                for side in (-1.0, 1.0):
                    hc = bc + side * 0.14
                    _seg(hc - 0.015, hc + 0.015, 1.02, 1.38, "brushed_silver", gl_c - 0.08, gl_c + 0.08)
            for ga, gb in ((wa + 0.064, bc - 0.034), (bc + 0.034, wb - 0.064)):
                _emit_glass(ga, gb, z_sill + 0.062, zt - 0.028, gmat)
                _emit_glass(ga, gb, zt + 0.028, z_head - 0.062, gmat)
            cur = wb
    z_pb = z0 if (is_1f and is_entry_doors) else z_sill_top
    z_ib = z0 if (is_1f and is_entry_doors) else z_sill
    _seg(cur, t1, z_pb, z_head, "brick_main", eb0, eb1)
    _seg(cur, t1, z_ib, z_head, "int_wall", id0, id1)


def _add_recessed_parapet_roof(mb, x0, x1, y0, y1, z_deck, z_parapet, pt=0.30, skip_cap_side=None):
    """Build hollow 4-sided brick parapet walls w/ limestone coping around recessed dark EPDM roof."""
    mb.box(x0 + pt + 0.01, x1 - pt - 0.01, y0 + pt + 0.01, y1 - pt - 0.01, z_deck - 0.16, z_deck, "epdm_roof")
    zc0, zc1 = z_parapet - 0.085, z_parapet
    # South & North parapets (trimmed between West & East)
    mb.box(x0 + pt + 0.008, x1 - pt - 0.008, y0, y0 + pt, z_deck + 0.004, zc0 - 0.004, "brick_main")
    mb.box(x0 + pt + 0.008, x1 - pt - 0.008, y1 - pt, y1, z_deck + 0.004, zc0 - 0.004, "brick_main")
    # West & East parapets (full Y span)
    mb.box(x0, x0 + pt, y0, y1, z_deck + 0.004, zc0 - 0.004, "brick_main")
    mb.box(x1 - pt, x1, y0, y1, z_deck + 0.004, zc0 - 0.004, "brick_main")
    # Limestone coping stones (flush on skip_cap_side to prevent vertical white seam lines!)
    ov_w = 0.0 if skip_cap_side == "W" else 0.025
    ov_e = 0.0 if skip_cap_side == "E" else 0.025
    ov_s = 0.0 if skip_cap_side == "S" else 0.025
    ov_n = 0.0 if skip_cap_side == "N" else 0.025
    mb.box(x0 + pt + 0.02, x1 - pt - 0.02, y0 - ov_s, y0 + pt + 0.02, zc0, zc1, "limestone")
    mb.box(x0 + pt + 0.02, x1 - pt - 0.02, y1 - pt - 0.02, y1 + ov_n, zc0, zc1, "limestone")
    mb.box(x0 - ov_w, x0 + pt + 0.02, y0 - ov_s, y1 + ov_n, zc0, zc1, "limestone")
    mb.box(x1 - pt - 0.02, x1 + ov_e, y0 - ov_s, y1 + ov_n, zc0, zc1, "limestone")


def build_tower_wing(mb, x0, x1, y0, y1, open_sides=(), end_stair_box=None, corner_penthouse=False):
    """Build an 8-story Hillenbrand residential tower block w/ paired portrait windows, recessed roofs & egress doors."""
    thick = 0.34
    stair_face = end_stair_box[4] if end_stair_box is not None else None
    for fl in range(NUM_FLOORS):
        z0 = 0.0 if fl == 0 else H_F1 + (fl - 1) * H_FLOOR
        z1 = H_F1 if fl == 0 else z0 + H_FLOOR
        is_1f = (fl == 0)
        z_sill = z0 + (0.64 if is_1f else 0.86)
        z_head = z1 - (0.55 if is_1f else 0.34)
        xa = x0 + (thick + 0.008 if "W" not in open_sides else 0.0)
        xb = x1 - (thick + 0.008 if "E" not in open_sides else 0.0)
        if "S" not in open_sides:
            nb = 0 if stair_face == "S" else max(1, int((xb - xa - 1.0) // 3.8))
            _add_punched_wall_axis(mb, y0, "y", xa, xb, z0, z1, thick, -1, nb, 2.25, z_sill, z_head, add_bands=(stair_face != "S"), is_1f=is_1f)
        if "N" not in open_sides:
            nb = 0 if stair_face == "N" else max(1, int((xb - xa - 1.0) // 3.8))
            _add_punched_wall_axis(mb, y1, "y", xa, xb, z0, z1, thick, +1, nb, 2.25, z_sill, z_head, add_bands=(stair_face != "N"), is_1f=is_1f)
        if "W" not in open_sides:
            nb = 0 if stair_face == "W" else max(1, int((y1 - y0 - 1.0) // 3.8))
            fb = (1,) if (fl == 1 and abs(x0 - (-1130.06)) < 0.1 and abs(y0 - (-50.456)) < 0.1) else ()
            _add_punched_wall_axis(mb, x0, "x", y0, y1, z0, z1, thick, -1, nb, 2.25, z_sill, z_head, add_bands=(stair_face != "W"), is_1f=is_1f, frosted_bays=fb)
        if "E" not in open_sides:
            nb = 0 if stair_face == "E" else max(1, int((y1 - y0 - 1.0) // 3.8))
            _add_punched_wall_axis(mb, x1, "x", y0, y1, z0, z1, thick, +1, nb, 2.25, z_sill, z_head, add_bands=(stair_face != "E"), is_1f=is_1f)

    # Inset dark EPDM roof & parapet coping
    rx0 = x0 + (thick + 0.012 if "W" not in open_sides else 0.012)
    rx1 = x1 - (thick + 0.012 if "E" not in open_sides else 0.012)
    ry0 = y0 + (thick + 0.012 if "S" not in open_sides else 0.012)
    ry1 = y1 - (thick + 0.012 if "N" not in open_sides else 0.012)
    mb.box(rx0, rx1, ry0, ry1, Z_TOWER_ROOF - 0.24, Z_TOWER_ROOF - 0.012, "epdm_roof")
    # Rooftop maintenance walkway pads & exhaust vents on main tower roof
    if not corner_penthouse:
        mb.box(0.5 * (rx0 + rx1) - 0.45, 0.5 * (rx0 + rx1) + 0.45, ry0 + 2.0, ry1 - 2.0, Z_TOWER_ROOF - 0.008, Z_TOWER_ROOF + 0.03, "paver_plaza")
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
        mb.box(px0, px1, py0, py1, Z_TOWER_ROOF + 3.684, Z_TOWER_PENTHOUSE - 0.56, "brick_main")
        # Recessed dark EPDM penthouse roof inside brick + limestone parapet walls (>=20mm clear -> 0 SAT!)
        _add_recessed_parapet_roof(mb, px0, px1, py0, py1, Z_TOWER_PENTHOUSE - 0.43, Z_TOWER_PENTHOUSE, pt=0.32)
        # Rooftop exhaust ducts inside penthouse parapet well
        mb.box(px0 + 1.4, px0 + 3.8, py0 + 2.0, py0 + 4.4, Z_TOWER_PENTHOUSE - 0.43, Z_TOWER_PENTHOUSE - 0.06, "hvac_white")
        mb.cyl(px1 - 2.4, py1 - 2.4, Z_TOWER_PENTHOUSE - 0.43, Z_TOWER_PENTHOUSE - 0.05, 0.55, 0.50, 12, "stainless")
        # Slatted 3D dark-bronze louver bank on penthouse North/South faces
        for vy in (py0 - 0.06, py1 + 0.01):
            mb.box(px0 + 1.4, px1 - 1.4, vy, vy + 0.05, Z_TOWER_ROOF + 1.05, Z_TOWER_ROOF + 1.15, "bronze_metal")
            mb.box(px0 + 1.4, px1 - 1.4, vy, vy + 0.05, Z_TOWER_ROOF + 2.65, Z_TOWER_ROOF + 2.75, "bronze_metal")
            for bi in range(6):
                zb = Z_TOWER_ROOF + 1.24 + bi * 0.24
                mb.box(px0 + 1.45, px1 - 1.45, vy, vy + 0.045, zb, zb + 0.11, "bronze_metal")

    if end_stair_box is not None:
        sx0, sx1, sy0, sy1, sf = end_stair_box
        opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[sf]
        mb.box(sx0, sx1, sy0, sy1, 0.0, 0.44, "limestone")
        z_cur = 0.444
        for fl in range(1, NUM_FLOORS + 1):
            zb = H_F1 + (fl - 1) * H_FLOOR
            mb.box(sx0, sx1, sy0, sy1, z_cur, zb - 0.24, "brick_main")
            mb.box(sx0, sx1, sy0, sy1, zb - 0.236, zb - 0.12, "brick_charcoal")
            mb.box(sx0, sx1, sy0, sy1, zb - 0.116, zb, "brick_terracotta")
            z_cur = zb + 0.004
        mb.box(sx0, sx1, sy0, sy1, z_cur, Z_TOWER_PENTHOUSE - 0.56, "brick_main")
        # Recessed dark EPDM stairwell roof inside parapet walls (>=20mm clear -> 0 SAT!)
        _add_recessed_parapet_roof(mb, sx0, sx1, sy0, sy1, Z_TOWER_PENTHOUSE - 0.41, Z_TOWER_PENTHOUSE, pt=0.28, skip_cap_side=opp)
        # Close outer stairwell-to-tower vertical seam w/ proud brick expansion pilaster (0 white line, 0 SAT!)
        if sf == "N":
            mb.box(sx0 - 0.012, sx0 + 0.04, sy0 - 0.04, sy0 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
            mb.box(sx1 - 0.04, sx1 + 0.012, sy0 - 0.04, sy0 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
        elif sf == "S":
            mb.box(sx0 - 0.012, sx0 + 0.04, sy1 - 0.04, sy1 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
            mb.box(sx1 - 0.04, sx1 + 0.012, sy1 - 0.04, sy1 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
        elif sf == "W":
            mb.box(sx1 - 0.04, sx1 + 0.04, sy0 - 0.012, sy0 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
            mb.box(sx1 - 0.04, sx1 + 0.04, sy1 - 0.04, sy1 + 0.012, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
        elif sf == "E":
            mb.box(sx0 - 0.04, sx0 + 0.04, sy0 - 0.012, sy0 + 0.04, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
            mb.box(sx0 - 0.04, sx0 + 0.04, sy1 - 0.04, sy1 + 0.012, 0.45, Z_TOWER_PARAPET - 0.09, "brick_main")
        # Grounded dark-bronze double egress door + stair-landing accent slits (0 SAT, exact GIS bounds!)
        scx, scy = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
        if sf in ("N", "S"):
            sgn = 1.0 if sf == "N" else -1.0
            ey = sy1 if sf == "N" else sy0
            mb.box(scx - 0.96, scx + 0.96, ey + min(0.008, sgn * 0.028), ey + max(-0.008, sgn * 0.028), 0.084, 2.38, "bronze_metal")
            mb.box(scx - 0.86, scx - 0.03, ey + min(0.036, sgn * 0.048), ey + max(-0.036, sgn * 0.048), 0.12, 2.28, "int_wall_slate")
            mb.box(scx + 0.03, scx + 0.86, ey + min(0.036, sgn * 0.048), ey + max(-0.036, sgn * 0.048), 0.12, 2.28, "int_wall_slate")
            for fl in range(1, NUM_FLOORS):
                zl = H_F1 + (fl - 1) * H_FLOOR + 0.80
                mb.box(scx - 0.34, scx + 0.34, ey + min(0.008, sgn * 0.032), ey + max(-0.008, sgn * 0.032), zl, zl + 1.35, "bronze_metal")
        else:
            sgn = 1.0 if sf == "E" else -1.0
            ex = sx1 if sf == "E" else sx0
            mb.box(ex + min(0.008, sgn * 0.028), ex + max(-0.008, sgn * 0.028), scy - 0.96, scy + 0.96, 0.084, 2.38, "bronze_metal")
            mb.box(ex + min(0.036, sgn * 0.048), ex + max(-0.036, sgn * 0.048), scy - 0.86, scy - 0.03, 0.12, 2.28, "int_wall_slate")
            mb.box(ex + min(0.036, sgn * 0.048), ex + max(-0.036, sgn * 0.048), scy + 0.03, scy + 0.86, 0.12, 2.28, "int_wall_slate")
            for fl in range(1, NUM_FLOORS):
                zl = H_F1 + (fl - 1) * H_FLOOR + 0.80
                mb.box(ex + min(0.008, sgn * 0.032), ex + max(-0.008, sgn * 0.032), scy - 0.34, scy + 0.34, zl, zl + 1.35, "bronze_metal")


def build_octagonal_pavilion(mb, cx, cy, open_edges, z_peak=9.85, door_edges=()):
    """Iconic Hillenbrand verdigris octagonal pavilion matching purdue_hill_01 1:1:
    polychrome charcoal+terracotta brick courses, diamond-lattice sidelights, raised standing-seam
    radial roof ribs, and solid verdigris octagonal cupola drum w/ recessed clerestory windows."""
    pts_out = oct_verts_2d(cx, cy, OCT_APOTHEM)
    z_eave = 4.70
    z_fascia = 5.65
    z_cup_bot = z_peak - 1.65
    z_cup_top = z_peak - 0.72

    for k in range(8):
        p0, p1 = pts_out[k], pts_out[(k + 1) % 8]
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx / L, dy / L
        nx, ny = -dy / L, dx / L  # inward
        nx_out, ny_out = -nx, -ny
        L_trim = L - 0.28

        if k in open_edges:
            # Clean ivory drywall beam & interior soffit wrap (0 raw exterior brick indoors!)
            mb.obox(mx + nx * 0.18, my + ny * 0.18, 4.22, L_trim - 0.06, 0.32, 0.96, yaw, "int_wall")
            continue

        e_cx, e_cy = mx + nx * 0.11, my + ny * 0.11
        i_cx, i_cy = mx + nx * 0.28, my + ny * 0.28
        g_cx, g_cy = mx + nx * 0.18, my + ny * 0.18
        L_in = L - 0.52
        pier_w = 0.88
        win_w = L_trim - 2.0 * pier_w

        if k in door_edges:
            # Real glazed commercial Double-Door Entrance Vestibule (South Rotunda Entry!)
            mb.obox(e_cx, e_cy, 3.805, L_trim, 0.20, 0.16, yaw, "brick_terracotta")
            mb.obox(e_cx, e_cy, 3.98, L_trim, 0.20, 0.16, yaw, "brick_charcoal")
            mb.obox(e_cx, e_cy, 4.38, L_trim, 0.20, 0.62, yaw, "brick_main")
            mb.obox(i_cx, i_cy, 4.21, L_in, 0.10, 0.97, yaw, "int_wall")
            for sgn in (-1.0, 1.0):
                off = sgn * (0.5 * L_trim - 0.5 * pier_w)
                mb.obox(e_cx + tx * off, e_cy + ty * off, 0.21, pier_w, 0.20, 0.42, yaw, "limestone")
                mb.obox(e_cx + tx * off, e_cy + ty * off, 2.07, pier_w, 0.20, 3.28, yaw, "brick_main")
                mb.obox(i_cx + tx * (sgn * (0.5 * L_in - 0.36)), i_cy + ty * (sgn * (0.5 * L_in - 0.36)),
                        1.87, 0.72, 0.10, 3.68, yaw, "int_wall")
            # Bronze commercial double-door storefront frame (z=0.05..3.72) + transom + stainless handles
            mb.obox(g_cx, g_cy, 0.08, win_w - 0.02, 0.09, 0.055, yaw, "bronze_metal")
            mb.obox(g_cx, g_cy, 2.48, win_w - 0.02, 0.09, 0.055, yaw, "bronze_metal")
            mb.obox(g_cx, g_cy, 3.69, win_w - 0.02, 0.09, 0.055, yaw, "bronze_metal")
            for u_off in (-0.5 * win_w + 0.03, -0.24 * win_w, 0.0, 0.24 * win_w, 0.5 * win_w - 0.03):
                mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 1.28, 0.055, 0.09, 2.34, yaw, "bronze_metal")
                mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 3.09, 0.055, 0.09, 1.14, yaw, "bronze_metal")
            for side in (-1.0, 1.0):
                mb.obox(g_cx + tx * (side * 0.14), g_cy + ty * (side * 0.14), 1.18, 0.03, 0.18, 0.36, yaw, "brushed_silver")
            # Projecting brick & limestone South Entry Canopy Hood!
            mb.obox(mx + nx_out * 0.85, my + ny_out * 0.85, 3.88, L_trim - 0.40, 1.65, 0.68, yaw, "brick_main")
            mb.obox(mx + nx_out * 0.85, my + ny_out * 0.85, 4.28, L_trim - 0.32, 1.72, 0.10, yaw, "limestone")
            mb.obox(mx + nx_out * 0.85, my + ny_out * 0.85, 3.51, L_trim - 0.44, 1.60, 0.05, yaw, "ceiling_white")
            # Glass sheets in door leaves, sidelights & transoms
            spans = ((-0.5 * win_w + 0.065, -0.24 * win_w - 0.035), (-0.24 * win_w + 0.035, -0.035),
                     (0.035, 0.24 * win_w - 0.035), (0.24 * win_w + 0.035, 0.5 * win_w - 0.065))
            for ua, ub in spans:
                for za, zb in ((0.115, 2.445), (2.515, 3.655)):
                    mb.glass_sheet((g_cx + tx * ua, g_cy + ty * ua, za), (g_cx + tx * ub, g_cy + ty * ub, za),
                                   (g_cx + tx * ub, g_cy + ty * ub, zb), (g_cx + tx * ua, g_cy + ty * ua, zb), "glass_arch")
            continue

        # Standard Polychrome Brick Octagon Bay (bold charcoal & terracotta horizontal accent courses!)
        mb.obox(e_cx, e_cy, 0.21, L_trim, 0.20, 0.42, yaw, "limestone")
        mb.obox(e_cx, e_cy, 0.615, L_trim, 0.20, 0.38, yaw, "brick_main")
        mb.obox(e_cx, e_cy, 0.89, L_trim, 0.20, 0.15, yaw, "brick_charcoal")
        mb.obox(e_cx, e_cy, 1.055, L_trim, 0.20, 0.16, yaw, "brick_terracotta")
        mb.obox(e_cx, e_cy, 1.17, L_trim, 0.24, 0.06, yaw, "limestone")
        # Bold polychrome courses ABOVE window head (purdue_hill_01!)
        mb.obox(e_cx, e_cy, 3.81, L_trim, 0.20, 0.18, yaw, "brick_terracotta")
        mb.obox(e_cx, e_cy, 4.00, L_trim, 0.20, 0.18, yaw, "brick_charcoal")
        mb.obox(e_cx, e_cy, 4.395, L_trim, 0.20, 0.59, yaw, "brick_main")
        mb.obox(i_cx, i_cy, 0.625, L_in, 0.10, 1.14, yaw, "int_wall")
        mb.obox(i_cx, i_cy, 4.21, L_in, 0.10, 0.97, yaw, "int_wall")
        # Outer brick piers with matching polychrome charcoal+terracotta accent bands + drywall jamb returns!
        for sgn in (-1.0, 1.0):
            off = sgn * (0.5 * L_trim - 0.5 * pier_w)
            px_e, py_e = e_cx + tx * off, e_cy + ty * off
            mb.obox(px_e, py_e, 1.38, pier_w, 0.20, 0.34, yaw, "brick_main")
            mb.obox(px_e, py_e, 1.64, pier_w, 0.20, 0.16, yaw, "brick_charcoal")
            mb.obox(px_e, py_e, 1.81, pier_w, 0.20, 0.16, yaw, "brick_terracotta")
            mb.obox(px_e, py_e, 2.48, pier_w, 0.20, 1.16, yaw, "brick_main")
            mb.obox(px_e, py_e, 3.16, pier_w, 0.20, 0.16, yaw, "brick_charcoal")
            mb.obox(px_e, py_e, 3.33, pier_w, 0.20, 0.16, yaw, "brick_terracotta")
            mb.obox(px_e, py_e, 3.56, pier_w, 0.20, 0.28, yaw, "brick_main")
            mb.obox(i_cx + tx * (sgn * (0.5 * L_in - 0.36)), i_cy + ty * (sgn * (0.5 * L_in - 0.36)),
                    2.46, 0.72, 0.10, 2.50, yaw, "int_wall")
            # Interior drywall jamb return cleanly inside opening (0 overlap w/ brick piers -> 0 SAT!)
            j_off = sgn * (0.5 * win_w - 0.014)
            mb.obox(mx + nx * 0.265 + tx * j_off, my + ny * 0.265 + ty * j_off, 2.46, 0.020, 0.08, 2.44, yaw, "int_wall")
        # Bronze window frame + authentic X/diamond-lattice leaded-glass sidelights (purdue_hill_01!)
        mb.obox(g_cx, g_cy, 1.23, win_w - 0.02, 0.08, 0.055, yaw, "bronze_metal")
        mb.obox(g_cx, g_cy, 3.69, win_w - 0.02, 0.08, 0.055, yaw, "bronze_metal")
        mb.obox(g_cx, g_cy, 3.16, win_w - 0.12, 0.07, 0.045, yaw, "bronze_metal")
        for u_off in (-0.5 * win_w + 0.03, -0.26 * win_w, 0.26 * win_w, 0.5 * win_w - 0.03):
            mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 2.20, 0.055, 0.08, 1.86, yaw, "bronze_metal")
            mb.obox(g_cx + tx * u_off, g_cy + ty * u_off, 3.42, 0.055, 0.08, 0.45, yaw, "bronze_metal")
        # Authentic diamond-lattice muntins in left & right sidelights (cleanly 22mm proud of glass -> 0 blocked!)
        sl_w = 0.24 * win_w - 0.08
        for sgn in (-1.0, 1.0):
            sl_c = sgn * 0.38 * win_w
            # Vertical centerline muntin offset +26mm outward from glass
            ox, oy = g_cx + nx_out * 0.028 + tx * sl_c, g_cy + ny_out * 0.028 + ty * sl_c
            mb.obox(ox, oy, 2.20, 0.024, 0.022, 1.84, yaw, "bronze_metal")
            # Two stacked X/diamond-lattice pairs per sidelight
            for zc in (1.72, 2.66):
                p_bl = (ox - tx * (0.44 * sl_w), oy - ty * (0.44 * sl_w), zc - 0.40)
                p_tr = (ox + tx * (0.44 * sl_w), oy + ty * (0.44 * sl_w), zc + 0.40)
                p_tl = (ox - tx * (0.44 * sl_w), oy - ty * (0.44 * sl_w), zc + 0.40)
                p_br = (ox + tx * (0.44 * sl_w), oy + ty * (0.44 * sl_w), zc - 0.40)
                mb.cyl_axis(p_bl, p_tr, 0.013, 0.013, 6, "bronze_metal")
                mb.cyl_axis(p_tl, p_br, 0.013, 0.013, 6, "bronze_metal")
        for ua, ub in ((-0.5 * win_w + 0.065, -0.26 * win_w - 0.035),
                       (-0.26 * win_w + 0.035, 0.26 * win_w - 0.035),
                       (0.26 * win_w + 0.035, 0.5 * win_w - 0.065)):
            mb.glass_sheet((g_cx + tx * ua, g_cy + ty * ua, 1.265), (g_cx + tx * ub, g_cy + ty * ub, 1.265),
                           (g_cx + tx * ub, g_cy + ty * ub, 3.125), (g_cx + tx * ua, g_cy + ty * ua, 3.125), "glass_arch")
            mb.glass_sheet((g_cx + tx * ua, g_cy + ty * ua, 3.195), (g_cx + tx * ub, g_cy + ty * ub, 3.195),
                           (g_cx + tx * ub, g_cy + ty * ub, 3.655), (g_cx + tx * ua, g_cy + ty * ua, 3.655), "glass_arch")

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
        mb.cyl(iqx, iqy, 0.056, 4.680, 0.105, 0.105, 8, "int_wall")

    # Hollow 8-sided cornice & standing-seam verdigris fascia ring walls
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

    # Main Verdigris Octagonal Roof + Physical Raised Radial Standing-Seam Ribs (purdue_hill_01!)
    pts_r_bot = oct_verts_2d(cx, cy, OCT_APOTHEM + 0.24)
    pts_r_top = oct_verts_2d(cx, cy, 2.38)
    mb.frustum_poly(pts_r_bot, z_fascia + 0.004, pts_r_top, z_cup_bot, "verdigris_metal", cap_top=False, cap_bot=False)
    for k in range(8):
        # 8 raised hip ribs + 3 intermediate standing-seam ribs per slope!
        pb0, pb1 = pts_r_bot[k], pts_r_bot[(k + 1) % 8]
        pt0, pt1 = pts_r_top[k], pts_r_top[(k + 1) % 8]
        mb.cyl_axis((pb0[0], pb0[1], z_fascia + 0.04), (pt0[0], pt0[1], z_cup_bot + 0.04), 0.048, 0.042, 6, "verdigris_metal")
        for s in (0.25, 0.50, 0.75):
            sb = (pb0[0] + (pb1[0] - pb0[0]) * s, pb0[1] + (pb1[1] - pb0[1]) * s, z_fascia + 0.03)
            st = (pt0[0] + (pt1[0] - pt0[0]) * s, pt0[1] + (pt1[1] - pt0[1]) * s, z_cup_bot + 0.03)
            mb.cyl_axis(sb, st, 0.032, 0.026, 6, "verdigris_metal")
    # Interior warm oak vaulted dome soffit
    pts_i_bot = oct_verts_2d(cx, cy, OCT_APOTHEM - 0.36)
    pts_i_top = oct_verts_2d(cx, cy, 2.02)
    mb.frustum_poly(list(reversed(pts_i_bot)), z_eave + 0.12, list(reversed(pts_i_top)), z_cup_bot - 0.12,
                    "oak_wood", cap_top=False, cap_bot=False)

    # AUTHENTIC SOLID VERDIGRIS OCTAGONAL CUPOLA DRUM w/ Recessed Dark-Bronze Clerestory Windows (purdue_hill_01!)
    pts_cd = oct_verts_2d(cx, cy, 2.40)
    z_cw0, z_cw1 = z_cup_bot + 0.22, z_cup_top - 0.20
    for k in range(8):
        p0, p1 = pts_cd[k], pts_cd[(k + 1) % 8]
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx / L, dy / L
        nx_in, ny_in = -dy / L, dx / L
        nx_out, ny_out = -nx_in, -ny_in
        # Lower solid verdigris drum apron + upper solid verdigris fascia band + corner verdigris pilasters (trimmed -0.24m -> 0 SAT!)
        Lc = L - 0.24
        mb.obox(mx + nx_in * 0.11, my + ny_in * 0.11, 0.5 * (z_cup_bot + z_cw0), Lc, 0.20, z_cw0 - z_cup_bot - 0.016, yaw, "verdigris_metal")
        mb.obox(mx + nx_in * 0.11, my + ny_in * 0.11, 0.5 * (z_cw1 + z_cup_top), Lc, 0.20, z_cup_top - z_cw1 - 0.016, yaw, "verdigris_metal")
        pw_c = 0.22
        for sgn in (-1.0, 1.0):
            off = sgn * (0.5 * Lc - 0.5 * pw_c)
            mb.obox(mx + nx_in * 0.11 + tx * off, my + ny_in * 0.11 + ty * off, 0.5 * (z_cw0 + z_cw1),
                    pw_c, 0.20, z_cw1 - z_cw0 - 0.016, yaw, "verdigris_metal")
        # Vertical standing-seam rib on corner
        mb.cyl(p0[0] + nx_out * 0.02, p0[1] + ny_out * 0.02, z_cup_bot + 0.01, z_cup_top - 0.01, 0.042, 0.042, 6, "verdigris_metal")
        # Recessed dark-bronze clerestory window frame + single-sheet glass!
        cw_w = Lc - 2.0 * pw_c - 0.02
        gcx, gcy = mx + nx_in * 0.14, my + ny_in * 0.14
        mb.obox(gcx, gcy, z_cw0 + 0.025, cw_w, 0.08, 0.045, yaw, "bronze_metal")
        mb.obox(gcx, gcy, z_cw1 - 0.025, cw_w, 0.08, 0.045, yaw, "bronze_metal")
        for sgn in (-1.0, 1.0):
            mb.obox(gcx + tx * (sgn * (0.5 * cw_w - 0.025)), gcy + ty * (sgn * (0.5 * cw_w - 0.025)),
                    0.5 * (z_cw0 + z_cw1), 0.045, 0.08, z_cw1 - z_cw0 - 0.10, yaw, "bronze_metal")
        hw_c = 0.5 * cw_w - 0.052
        mb.glass_sheet((gcx - tx * hw_c, gcy - ty * hw_c, z_cw0 + 0.052), (gcx + tx * hw_c, gcy + ty * hw_c, z_cw0 + 0.052),
                       (gcx + tx * hw_c, gcy + ty * hw_c, z_cw1 - 0.052), (gcx - tx * hw_c, gcy - ty * hw_c, z_cw1 - 0.052), "glass_arch")
    # Pitched standing-seam verdigris pyramidal cap + raised hip ribs
    pts_cap_bot = oct_verts_2d(cx, cy, 2.54)
    pts_cap_top = oct_verts_2d(cx, cy, 0.18)
    mb.frustum_poly(pts_cap_bot, z_cup_top + 0.004, pts_cap_top, z_peak, "verdigris_metal", cap_top=True, cap_bot=True)
    for k in range(8):
        mb.cyl_axis((pts_cap_bot[k][0], pts_cap_bot[k][1], z_cup_top + 0.03),
                    (pts_cap_top[k][0], pts_cap_top[k][1], z_peak + 0.02), 0.036, 0.028, 6, "verdigris_metal")


def build_exterior_architecture(mb):
    """Build complete watertight Hillenbrand Hall exterior with exact GIS FID 210 bounds & 0/0 SAT."""
    # === 1. NW 8-STORY L-SHAPED RESIDENTIAL TOWER ===
    build_tower_wing(mb, -1130.06, -1115.52, -65.23, -50.46, open_sides=("N", "W"), corner_penthouse=True)
    build_tower_wing(mb, -1130.06, -1115.52, -50.456, -22.78, open_sides=("S",),
                     end_stair_box=(-1130.06, -1119.51, -22.779, -19.594, "N"))
    build_tower_wing(mb, -1158.56, -1130.064, -65.23, -50.46, open_sides=("E",),
                     end_stair_box=(-1161.398, -1158.561, -65.23, -54.46, "W"))

    # === 2. SE 8-STORY L-SHAPED RESIDENTIAL TOWER ===
    build_tower_wing(mb, -1089.53, -1075.31, -105.85, -91.30, open_sides=("S", "E"), corner_penthouse=True)
    build_tower_wing(mb, -1089.53, -1075.31, -134.11, -105.854, open_sides=("N",),
                     end_stair_box=(-1089.53, -1079.08, -137.015, -134.111, "S"))
    build_tower_wing(mb, -1075.306, -1046.80, -105.85, -91.30, open_sides=("W",),
                     end_stair_box=(-1046.799, -1043.969, -105.85, -95.35, "E"))

    # === 3. FOUR ICONIC VERDIGRIS OCTAGONAL PAVILIONS ===
    build_octagonal_pavilion(mb, OCT_NW[0], OCT_NW[1], open_edges=(5, 6, 7), z_peak=9.85)
    build_octagonal_pavilion(mb, OCT_NE[0], OCT_NE[1], open_edges=(3, 4, 5), z_peak=9.85)
    build_octagonal_pavilion(mb, OCT_SE[0], OCT_SE[1], open_edges=(1, 2, 3), z_peak=9.85)
    # South Rotunda: ONLY edges (1, 2) open into diagonal bar (k=3 West CLOSED watertight!) & k=5 South Entry Doors!
    build_octagonal_pavilion(mb, OCT_SW[0], OCT_SW[1], open_edges=(1, 2), z_peak=10.25, door_edges=(5,))

    # === 4. NE DINING CONNECTOR, NORTH & EAST ENTRANCE FACADES (BRIGHT WHITE TPO ROOF!) ===
    mb.box(-1096.0, -1079.75, -78.48, -55.55, 4.44, 4.71, "tpo_roof_white")
    mb.box(-1102.58, -1096.02, -65.08, -55.55, 4.44, 4.71, "tpo_roof_white")
    mb.box(-1086.58, -1079.75, -55.50, -42.44, 4.44, 4.71, "tpo_roof_white")
    mb.box(-1079.70, -1066.44, -62.45, -55.55, 4.44, 4.71, "tpo_roof_white")
    # Seal ALL 9 triangular roof spandrels around the 3 NE Dining Octagons cleanly to exact octagon diagonal vertices!
    for tri in [
        [(-1088.35, -42.44), (-1086.60, -42.44), (-1086.60, -44.22)],
        [(-1079.72, -42.44), (-1077.85, -42.44), (-1079.72, -44.22)],
        [(-1091.42, -55.52), (-1086.60, -55.52), (-1086.60, -50.74)],
        [(-1079.72, -55.52), (-1074.90, -55.52), (-1079.72, -50.74)],
        [(-1079.72, -62.48), (-1074.90, -62.48), (-1079.72, -67.32)],
        [(-1066.44, -55.52), (-1066.44, -53.85), (-1068.25, -55.52)],
        [(-1066.44, -64.35), (-1066.44, -62.48), (-1068.25, -62.48)],
        [(-1102.58, -55.52), (-1097.95, -55.52), (-1102.58, -50.74)],
        [(-1079.72, -78.48), (-1074.98, -78.48), (-1079.72, -73.84)],
    ]:
        mb.prism_poly(tri, 4.44, 4.71, "tpo_roof_white")
    # Parapets & coping
    mb.box(-1088.6, -1077.6, -42.42, -42.12, 4.728, 5.02, "brick_main")
    mb.box(-1088.62, -1077.58, -42.44, -42.10, 5.028, 5.10, "limestone")
    mb.box(-1066.42, -1066.12, -64.6, -53.6, 4.728, 5.02, "brick_main")
    mb.box(-1066.44, -1066.10, -64.6, -53.6, 5.028, 5.10, "limestone")
    # WATERTIGHT West (-1102.60 up to OCT_NW v4=-51.05) & South (-78.50 across to OCT_SE v5=-1075.30) cleanly clear of octagon quoins!
    _add_punched_wall_axis(mb, -1102.60, "x", -64.76, -51.05, 0.0, 4.72, 0.34, -1, 3, 2.3, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -78.50, "y", -1096.05, -1089.62, 0.0, 4.72, 0.34, -1, 0, 2.0, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -78.50, "y", -1089.20, -1075.30, 0.0, 4.72, 0.34, -1, 3, 2.3, 0.72, 3.45, is_1f=True)
    # North & East Entrance Walls w/ full-height glass double entry doors + stainless handles
    _add_punched_wall_axis(mb, -42.10, "y", -1088.35, -1077.85, 0.0, 4.72, 0.34, +1, 3, 2.55, 0.06, 3.22, is_1f=True, is_entry_doors=True)
    mb.box(-1087.2, -1079.0, -42.06, -40.25, 3.30, 4.42, "brick_main")
    mb.box(-1087.25, -1078.95, -42.06, -40.20, 4.424, 4.52, "limestone")
    mb.box(-1087.15, -1079.05, -42.06, -40.28, 3.25, 3.296, "ceiling_white")
    for cx_col in (-1086.90, -1079.30):
        mb.box(cx_col - 0.28, cx_col + 0.28, -40.82, -40.26, 0.0, 0.48, "limestone")
        mb.box(cx_col - 0.24, cx_col + 0.24, -40.78, -40.30, 0.484, 3.246, "brick_main")
    _add_punched_wall_axis(mb, -1066.10, "x", -64.35, -53.85, 0.0, 4.72, 0.34, +1, 3, 2.55, 0.06, 3.22, is_1f=True, is_entry_doors=True)

    # === 4B. WATERTIGHT 1F CENTRAL CROSSING CONCOURSE (BRIGHT WHITE TPO ROOF!) ===
    p_nw_sw = diag_to_world(8.46, -18.70)
    p_se_sw = diag_to_world(8.46, 18.20)
    cross_poly = [
        (-1115.48, -59.18), (-1109.45, -59.18), (-1102.62, -65.12), (-1096.05, -65.12),
        (-1096.05, -78.50), (-1089.40, -78.54), (-1083.58, -85.20), (-1083.58, -91.26),
        (-1089.56, -91.26), (-1089.56, -97.35), p_se_sw, p_nw_sw, (-1121.65, -65.28), (-1115.48, -65.28),
    ]
    mb.prism_poly(cross_poly, 4.46, 4.71, "tpo_roof_white")
    mb.prism_poly(cross_poly, 4.30, 4.43, "ceiling_white")
    _add_punched_wall_axis(mb, -59.15, "y", -1115.50, -1109.42, 0.0, 4.72, 0.34, +1, 2, 2.0, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -1083.55, "x", -91.28, -85.18, 0.0, 4.72, 0.34, +1, 2, 2.0, 0.72, 3.45, is_1f=True)
    for (ax, ay), (bx, by) in (
        ((-1109.45, -59.18), (-1102.62, -65.12)),
        ((-1089.40, -78.54), (-1083.58, -85.20)),
    ):
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        tx, ty = dx / L, dy / L
        nx, ny = -dy / L, dx / L
        mb.obox(mx + nx * 0.11, my + ny * 0.11, 0.456, L - 0.38, 0.22, 0.888, yaw, "brick_main")
        mb.obox(mx + nx * 0.11, my + ny * 0.11, 4.10, L - 0.38, 0.22, 1.24, yaw, "brick_main")
        mb.obox(mx + nx * 0.28, my + ny * 0.28, 0.48, L - 0.44, 0.10, 0.86, yaw, "int_wall")
        mb.obox(mx + nx * 0.28, my + ny * 0.28, 4.10, L - 0.44, 0.10, 1.24, yaw, "int_wall")
        for sgn in (-1.0, 1.0):
            ex, ey = mx + tx * (sgn * (0.5 * L - 0.38)), my + ty * (sgn * (0.5 * L - 0.38))
            mb.obox(ex + nx * 0.11, ey + ny * 0.11, 2.18, 0.34, 0.22, 2.54, yaw, "brick_main")
            mb.obox(ex + nx * 0.28, ey + ny * 0.28, 2.18, 0.30, 0.10, 2.54, yaw, "int_wall")
        mb.glass_sheet((mx - tx * (0.5 * L - 0.56) + nx * 0.16, my - ty * (0.5 * L - 0.56) + ny * 0.16, 0.92),
                       (mx + tx * (0.5 * L - 0.56) + nx * 0.16, my + ty * (0.5 * L - 0.56) + ny * 0.16, 0.92),
                       (mx + tx * (0.5 * L - 0.56) + nx * 0.16, my + ty * (0.5 * L - 0.56) + ny * 0.16, 3.46),
                       (mx - tx * (0.5 * L - 0.56) + nx * 0.16, my - ty * (0.5 * L - 0.56) + ny * 0.16, 3.46), "glass_arch")
    _add_punched_wall_axis(mb, -1121.70, "x", -71.30, -65.24, 0.0, 4.72, 0.34, -1, 1, 2.2, 0.72, 3.45, is_1f=True)
    _add_punched_wall_axis(mb, -97.35, "y", -1095.65, -1089.52, 0.0, 4.72, 0.34, -1, 1, 2.2, 0.72, 3.45, is_1f=True)

    # === 5. SW 45-DEG DIAGONAL CENTRAL BAR (BRIGHT WHITE TPO ROOF + SE SCREENED AHU WELL!) ===
    mb.obox_diag(8.5, 53.6, -18.8, -5.50, 4.46, 4.76, "tpo_roof_white")
    mb.obox_diag(8.5, 36.2, 5.50, 18.3, 4.46, 4.76, "tpo_roof_white")
    mb.obox_diag(36.22, 53.6, 5.50, 10.12, 4.46, 4.76, "tpo_roof_white")
    mb.obox_diag(8.5, 9.98, -5.48, 5.48, 4.46, 4.76, "tpo_roof_white")
    mb.obox_diag(50.02, 53.6, -5.48, 5.48, 4.46, 4.76, "tpo_roof_white")
    mb.obox_diag(53.605, 61.9, -18.8, -6.8, 4.46, 4.76, "tpo_roof_white")
    # Seal corner roof triangle linking SW diagonal bar cleanly to OCT_SW v1/v2!
    mb.prism_poly([diag_to_world(36.22, 10.14), diag_to_world(41.02, 10.14), diag_to_world(36.22, 14.78)], 4.46, 4.76, "tpo_roof_white")
    # Parapets w/ limestone coping along SW Diagonal Bar
    mb.obox_diag(8.5, 61.9, -18.8, -18.48, 4.764, 5.04, "brick_main")
    mb.obox_diag(8.48, 61.92, -18.82, -18.46, 5.044, 5.12, "limestone")
    mb.obox_diag(8.5, 36.2, 17.98, 18.30, 4.764, 5.04, "brick_main")
    mb.obox_diag(8.48, 36.22, 17.96, 18.32, 5.044, 5.12, "limestone")
    for v_sgn, v_wall, u_end, nb in ((-1.0, -18.68, 61.8, 10), (1.0, 18.18, 36.2, 5)):
        vi = v_wall - v_sgn * 0.22
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 0.0, 0.44, "limestone")
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 0.444, 0.96, "brick_main")
        mb.obox_diag(8.5, u_end, v_wall - 0.10, v_wall + 0.10, 3.45, 4.455, "brick_main")
        mb.obox_diag(8.7, u_end - 0.2, vi - 0.05, vi + 0.05, 0.05, 0.96, "int_wall")
        mb.obox_diag(8.7, u_end - 0.2, vi - 0.05, vi + 0.05, 3.45, 4.455, "int_wall")
        bay_l = (u_end - 8.5) / nb
        for bi in range(nb):
            ua = 8.5 + bi * bay_l
            ub = ua + bay_l
            pw = 1.45
            mb.obox_diag(ua, ua + pw, v_wall - 0.10, v_wall + 0.10, 0.964, 3.446, "brick_main")
            mb.obox_diag(ua + 0.02, ua + pw - 0.02, vi - 0.05, vi + 0.05, 0.964, 3.446, "int_wall")
            wa, wb = ua + pw + 0.01, ub - 0.01
            # Clean bronze window frames + drywall piers (0 SAT, 0 raw exterior brick indoors!)
            mb.obox_diag(wa + 0.012, wa + 0.062, v_wall - 0.035, v_wall + 0.035, 0.968, 3.440, "bronze_metal")
            mb.obox_diag(wb - 0.062, wb - 0.012, v_wall - 0.035, v_wall + 0.035, 0.968, 3.440, "bronze_metal")
            mc = 0.5 * (wa + wb)
            mb.obox_diag(mc - 0.025, mc + 0.025, v_wall - 0.035, v_wall + 0.035, 0.968, 3.440, "bronze_metal")
            # Acid-etched frosted privacy glass on ALL ADA Restroom windows (bi in 3,4,5)
            gmat = "glass_frosted" if (v_sgn < 0 and bi in (3, 4, 5)) else "glass_arch"
            for ga, gb in ((wa + 0.066, mc - 0.03), (mc + 0.03, wb - 0.066)):
                mb.glass_sheet(diag_to_world(ga, v_wall) + (0.98,), diag_to_world(gb, v_wall) + (0.98,),
                               diag_to_world(gb, v_wall) + (3.42,), diag_to_world(ga, v_wall) + (3.42,), gmat)
    mb.obox_diag(61.78, 61.98, -18.55, -6.90, 0.0, 4.455, "brick_main")
    mb.obox_diag(61.56, 61.66, -18.40, -7.05, 0.05, 4.455, "int_wall")
    # WATERTIGHT closing wall between SW Service Gable (u=53.5, v=6.15) & OCT_SW v3 corner (u=47.61, v=10.16)!
    p_g1 = diag_to_world(53.52, 6.15)
    p_g2 = diag_to_world(47.65, 10.16)
    gdx, gdy = p_g2[0] - p_g1[0], p_g2[1] - p_g1[1]
    gL = math.hypot(gdx, gdy)
    gyaw = math.atan2(gdy, gdx)
    gnx, gny = -gdy / gL, gdx / gL  # inward
    gmx, gmy = 0.5 * (p_g1[0] + p_g2[0]), 0.5 * (p_g1[1] + p_g2[1])
    mb.obox(gmx + gnx * 0.11, gmy + gny * 0.11, 0.22, gL + 0.10, 0.22, 0.44, gyaw, "limestone")
    mb.obox(gmx + gnx * 0.11, gmy + gny * 0.11, 2.45, gL + 0.10, 0.22, 4.00, gyaw, "brick_main")
    mb.obox(gmx + gnx * 0.28, gmy + gny * 0.28, 2.25, gL - 0.10, 0.10, 4.40, gyaw, "int_wall")

    # Iconic Diagonal Verdigris Clerestory Monitor Ridge + Raised Standing-Seam Ribs!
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
    mb.obox_diag(9.96, 10.12, -5.50, 5.50, 4.77, 6.08, "int_wall")
    mb.obox_diag(49.88, 50.04, -5.50, 5.50, 4.77, 6.08, "int_wall")
    m_bot = [diag_to_world(9.6, -6.1), diag_to_world(50.4, -6.1), diag_to_world(50.4, 6.1), diag_to_world(9.6, 6.1)]
    m_top = [diag_to_world(11.2, -0.22), diag_to_world(48.8, -0.22), diag_to_world(48.8, 0.22), diag_to_world(11.2, 0.22)]
    mb.frustum_poly(m_bot, 6.084, m_top, 8.95, "verdigris_metal", cap_top=True)
    # Raised standing-seam ribs along monitor ridge & both pitched slopes!
    mb.cyl_axis(diag_to_world(11.2, 0.0) + (8.98,), diag_to_world(48.8, 0.0) + (8.98,), 0.055, 0.055, 6, "verdigris_metal")
    for ru in range(12, 50, 2):
        for sv in (-1.0, 1.0):
            mb.cyl_axis(diag_to_world(ru, sv * 6.05) + (6.12,), diag_to_world(ru, sv * 0.24) + (8.96,), 0.032, 0.028, 6, "verdigris_metal")
    mi_bot = [diag_to_world(10.1, -5.5), diag_to_world(49.9, -5.5), diag_to_world(49.9, 5.5), diag_to_world(10.1, 5.5)]
    mi_top = [diag_to_world(11.4, -0.20), diag_to_world(48.6, -0.20), diag_to_world(48.6, 0.20), diag_to_world(11.4, 0.20)]
    mb.frustum_poly(list(reversed(mi_bot)), 6.02, list(reversed(mi_top)), 8.75, "ceiling_white", cap_top=True)

    # Rooftop Mechanical Well & 3 White AHUs on the SE SIDE (v in [+6.4, +12.6]) — 1:1 match to esri_z19!
    for ahu_u in (16.5, 25.0, 33.5):
        mb.obox_diag(ahu_u - 2.3, ahu_u + 2.3, 7.2, 11.8, 4.765, 6.45, "hvac_white")
        mb.obox_diag(ahu_u - 1.9, ahu_u + 1.9, 7.6, 11.4, 6.454, 6.64, "bronze_metal")
        # Circular rooftop fan cowlings
        fx, fy = diag_to_world(ahu_u, 9.5)
        mb.cyl(fx, fy, 6.644, 6.82, 0.65, 0.62, 12, "stainless")
    # 4-sided louvered bronze mechanical screen well enclosing the 3 SE AHUs!
    mb.obox_diag(12.2, 37.8, 12.45, 12.68, 4.765, 6.76, "bronze_metal")
    mb.obox_diag(12.2, 37.8, 6.32, 6.55, 4.765, 6.76, "bronze_metal")
    mb.obox_diag(12.2, 12.44, 6.56, 12.44, 4.765, 6.76, "bronze_metal")
    mb.obox_diag(37.56, 37.80, 6.56, 12.44, 4.765, 6.76, "bronze_metal")

    # SW Pitched Verdigris Service & Entrance Gable (ribbed sectional overhead door + personnel door + canopy!)
    mb.obox_diag(53.62, 62.95, -6.75, -6.50, 0.0, 4.82, "brick_main")
    mb.obox_diag(53.62, 62.95, 5.90, 6.15, 0.0, 4.82, "brick_main")
    mb.obox_diag(53.65, 62.70, -6.48, -6.38, 0.05, 4.45, "int_wall")
    mb.obox_diag(53.65, 62.70, 5.78, 5.88, 0.05, 4.45, "int_wall")
    # Solid brick gable face framing sectional overhead loading door (v=-2.6..2.6) & personnel door (v=3.4..4.6)
    mb.obox_diag(62.72, 62.95, -6.48, -2.62, 0.0, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, 2.62, 3.38, 0.0, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, 4.62, 5.88, 0.0, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, -2.61, 2.61, 3.24, 4.82, "brick_main")
    mb.obox_diag(62.72, 62.95, 3.39, 4.61, 2.34, 4.82, "brick_main")
    # Ribbed Sectional Overhead Service Door (6 articulated insulated steel slats + 4 vision lites + bronze frame!)
    mb.obox_diag(62.74, 62.96, -2.61, -2.50, 0.0, 3.23, "bronze_metal")
    mb.obox_diag(62.74, 62.96, 2.50, 2.61, 0.0, 3.23, "bronze_metal")
    mb.obox_diag(62.74, 62.96, -2.50, 2.50, 3.14, 3.23, "bronze_metal")
    for si in range(6):
        sz0 = 0.04 + si * 0.51
        mb.obox_diag(62.76, 62.88, -2.48, 2.48, sz0, sz0 + 0.48, "hvac_white")
        mb.obox_diag(62.884, 62.91, -2.46, 2.46, sz0 + 0.45, sz0 + 0.48, "bronze_metal")
    # Vision lites in 4th sectional panel + steel service canopy hood
    for vl_v in (-1.65, -0.55, 0.55, 1.65):
        mb.obox_diag(62.884, 62.93, vl_v - 0.34, vl_v + 0.34, 1.72, 2.00, "bronze_metal")
    mb.obox_diag(62.96, 64.15, -3.10, 5.10, 3.36, 3.56, "bronze_metal")
    # Adjacent bronze personnel door w/ kickplate & stainless handle
    mb.obox_diag(62.76, 62.92, 3.40, 4.60, 0.04, 2.32, "bronze_metal")
    mb.obox_diag(62.924, 62.96, 3.52, 4.48, 0.08, 0.34, "stainless")
    mb.obox_diag(62.924, 62.98, 3.60, 3.66, 1.02, 1.24, "brushed_silver")
    # Pitched Verdigris Gable Roof + Raised Standing-Seam Ribs!
    g_bot = [diag_to_world(53.62, -7.0), diag_to_world(63.2, -7.0), diag_to_world(63.2, 6.4), diag_to_world(53.62, 6.4)]
    g_top = [diag_to_world(54.0, -0.22), diag_to_world(62.8, -0.22), diag_to_world(62.8, 0.22), diag_to_world(54.0, 0.22)]
    mb.frustum_poly(g_bot, 4.824, g_top, 9.55, "verdigris_metal", cap_top=True)
    for ru in (55.0, 57.0, 59.0, 61.0, 62.6):
        for sv in (-1.0, 1.0):
            mb.cyl_axis(diag_to_world(ru, sv * 6.65) + (4.86,), diag_to_world(ru, sv * 0.24) + (9.56,), 0.035, 0.030, 6, "verdigris_metal")
