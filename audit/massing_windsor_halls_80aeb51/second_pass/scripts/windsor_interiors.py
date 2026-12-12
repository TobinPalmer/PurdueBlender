"""Multi-Hall Furnished Tudor Interiors for Wood (FID 64), Warren (FID 63) & Vawter (FID 65) Residence Halls (r03)."""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_spined_chair, add_dining_chair,
    add_sofa, add_invisible_area_light,
)

WT = 0.34
W_SHELL = 11.27   # wing width used by the chevron shell (interior liners sit at -W_SHELL + WT + 0.026)


def _add_fireplace(mb_fu, u, v, zf, yaw_deg, mats, fr_parent, art_key="tex_art_campus", z_ceil_h=3.26):
    """Carved Indiana limestone Tudor fireplace w/ full-height cream-plaster chimney breast, forged iron grate & glowing embers!"""
    fr = fr_parent.child(u, v, yaw_deg)
    # Full-height cream-plaster chimney breast wall anchoring hearth & framed art cleanly floor-to-ceiling!
    mb_fu.add_box(-1.46, +1.46, -0.34, +0.01, zf + 0.018, zf + z_ceil_h, mats["drywall"], fr=fr)
    mb_fu.add_box(-1.48, +1.48, -0.34, +0.03, zf + z_ceil_h - 0.14, zf + z_ceil_h, mats["wood_walnut"], fr=fr)
    # Hearth slab, limestone jambs, lintel & carved oak mantel shelf
    mb_fu.add_box(-1.35, +1.35, -0.10, +0.62, zf + 0.018, zf + 0.08, mats["slate_tile"], fr=fr)
    mb_fu.add_box(-1.22, -0.68, 0.0, +0.46, zf + 0.084, zf + 1.48, mats["limestone"], fr=fr)
    mb_fu.add_box(+0.68, +1.22, 0.0, +0.46, zf + 0.084, zf + 1.48, mats["limestone"], fr=fr)
    mb_fu.add_box(-1.26, +1.26, 0.0, +0.50, zf + 1.484, zf + 1.88, mats["limestone"], fr=fr)
    mb_fu.add_box(-1.34, +1.34, -0.02, +0.58, zf + 1.884, zf + 1.98, mats["wood_walnut"], fr=fr)
    # Dark brick firebox back + forged iron grate + glowing orange ember cluster + crossed charred firewood logs!
    mb_fu.add_box(-0.67, +0.67, 0.0, +0.08, zf + 0.084, zf + 1.48, mats["brick_tudor"], fr=fr)
    for gx in (-0.42, -0.21, 0.0, +0.21, +0.42):
        mb_fu.add_box(gx - 0.015, gx + 0.015, +0.12, +0.42, zf + 0.14, zf + 0.17, mats["metal_dark"], fr=fr)
    for lx in (-0.44, +0.44):
        mb_fu.add_box(lx - 0.02, lx + 0.02, +0.14, +0.40, zf + 0.084, zf + 0.24, mats["metal_dark"], fr=fr)
        mb_fu.add_sphere(lx, +0.44, zf + 0.34, 0.045, mats["brass_gold"], subdivs=2, fr=fr)
    for ex, ey, er in ((-0.22, 0.26, 0.09), (0.0, 0.24, 0.11), (+0.20, 0.27, 0.09), (-0.08, 0.31, 0.08), (+0.11, 0.21, 0.08)):
        mb_fu.add_sphere(ex, ey, zf + 0.18, er, mats["fire_glow"], subdivs=2, fr=fr)
    mb_fu.add_beam((-0.38, 0.24, zf + 0.24), (+0.36, 0.30, zf + 0.38), 0.08, 0.08, mats["wood_ebony"], fr=fr)
    mb_fu.add_beam((+0.36, 0.22, zf + 0.24), (-0.34, 0.32, zf + 0.39), 0.08, 0.08, mats["wood_ebony"], fr=fr)
    if art_key == "tex_art_windsor":
        return
    # Framed Purdue campus oil painting & brass candlesticks on mantel!
    mb_fu.add_box(-0.78, +0.78, +0.02, +0.07, zf + 2.12, zf + 3.06, mats["brass_gold"], fr=fr)
    mb_fu.add_quad((-0.72, +0.078, zf + 2.18), (+0.72, +0.078, zf + 2.18),
                   (+0.72, +0.078, zf + 3.00), (-0.72, +0.078, zf + 3.00), mats[art_key], fr=fr)
    for cx in (-1.05, +1.05):
        mb_fu.add_cyl_z(cx, +0.30, zf + 1.984, zf + 2.24, 0.032, mats["brass_gold"], segs=16, fr=fr)


def _add_upright_piano(mb_fu, u, v, zf, yaw_deg, mats, fr_parent):
    """Glossy ebony upright piano w/ ivory & ebony keyboard, music rack, brass pedals & matching bench!"""
    fr = fr_parent.child(u, v, yaw_deg)
    mb_fu.add_box(-0.76, +0.76, -0.32, +0.05, zf + 0.018, zf + 1.24, mats["wood_ebony"], fr=fr)
    mb_fu.add_box(-0.78, +0.78, -0.34, +0.08, zf + 1.244, zf + 1.29, mats["wood_ebony"], fr=fr)
    mb_fu.add_box(-0.74, +0.74, +0.054, +0.34, zf + 0.68, zf + 0.76, mats["wood_ebony"], fr=fr)
    # Ivory white keybed + ebony sharp keys + brass pedals
    mb_fu.add_box(-0.66, +0.66, +0.07, +0.31, zf + 0.764, zf + 0.795, mats["porcelain"], fr=fr)
    for k in range(-9, 10):
        if k % 7 in (0, 3):
            continue
        kx = k * 0.066
        mb_fu.add_box(kx - 0.014, kx + 0.014, +0.08, +0.21, zf + 0.798, zf + 0.818, mats["wood_ebony"], fr=fr)
    for px in (-0.12, 0.0, +0.12):
        mb_fu.add_box(px - 0.018, px + 0.018, +0.06, +0.14, zf + 0.04, zf + 0.08, mats["brass_gold"], fr=fr)
    # Matching ebony piano bench
    mb_fu.add_box(-0.42, +0.42, +0.52, +0.86, zf + 0.44, zf + 0.50, mats["wood_ebony"], fr=fr)
    for lx in (-0.36, +0.36):
        for ly in (+0.56, +0.82):
            mb_fu.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, zf + 0.018, zf + 0.436, mats["wood_ebony"], fr=fr)


def _add_woven_rug(mb_fu, u0, u1, v0, v1, z_bot, z_top, mat_rug, fr_parent):
    """Add a bordered Persian-Tudor woven wool area rug with exact (0..1) UV mapping so borders frame cleanly!"""
    mb_fu.add_box(u0, u1, v0, v1, z_bot, z_top - 0.002, mat_rug, fr=fr_parent)
    mb_fu.add_quad((u0, v0, z_top), (u1, v0, z_top), (u1, v1, z_top), (u0, v1, z_top),
                   mat_rug, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), fr=fr_parent)


def _add_bookcase(mb_fu, u, v, zf, yaw_deg, mats, fr_parent, width=1.60, height=2.15):
    """Stocked walnut Tudor library bookcase w/ multi-colored hardcover book rows on ALL shelves (incl. top shelf!)."""
    fr = fr_parent.child(u, v, yaw_deg)
    hw = width * 0.5
    mb_fu.add_box(-hw, +hw, 0.0, +0.04, zf + 0.018, zf + height, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(-hw, -hw + 0.05, 0.044, +0.34, zf + 0.018, zf + height, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(+hw - 0.05, +hw, 0.044, +0.34, zf + 0.018, zf + height, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(-hw - 0.03, +hw + 0.03, 0.0, +0.37, zf + height + 0.003, zf + height + 0.06, mats["wood_walnut"], fr=fr)
    book_mats = [mats["fabric_burg"], mats["fabric_green"], mats["fabric_gold"], mats["wood_oak"], mats["fabric_cream"]]
    for si in range(5):
        sz = zf + 0.14 + si * 0.39
        mb_fu.add_box(-hw + 0.054, +hw - 0.054, 0.044, +0.33, sz, sz + 0.03, mats["wood_walnut"], fr=fr)
        bx = -hw + 0.10
        bi = 0
        while bx < hw - 0.18:
            bw = 0.065 + ((si + bi) % 3) * 0.025
            bh = 0.23 + ((si * 3 + bi) % 4) * 0.026
            mb_fu.add_box(bx, bx + bw, 0.08, +0.28, sz + 0.034, sz + 0.034 + bh, book_mats[(si + bi) % len(book_mats)], fr=fr)
            bx += bw + 0.012
            bi += 1


def _add_oak_staircase(mb_fu, u, v, z_bot, z_top, yaw_deg, mats, fr_parent):
    """Grand Tudor Oak Staircase w/ EXACT sloped handrail formula (0 floating balusters, 0 overshooting rails!)."""
    fr = fr_parent.child(u, v, yaw_deg)
    n_steps = 16
    run_tot = 4.32
    w = 1.28
    step_d = run_tot / n_steps
    step_h = (z_top - z_bot) / n_steps
    for i in range(n_steps):
        x0 = i * step_d
        x1 = x0 + step_d - 0.002
        zb = z_bot + i * step_h + 0.018
        zt = z_bot + (i + 1) * step_h
        mb_fu.add_box(x0, x1, -w * 0.5, +w * 0.5, z_bot + 0.018, zt - 0.035, mats["wood_walnut"], fr=fr)
        mb_fu.add_box(x0 - 0.02, x1 + 0.01, -w * 0.5 - 0.02, +w * 0.5 + 0.02, zt - 0.032, zt, mats["wood_oak"], fr=fr)
    # Exact sloped handrails + vertical balusters stopping cleanly at z_rail(x) - 0.050 + Lower & Upper Newel Posts!
    for sy in (-w * 0.5 + 0.05, +w * 0.5 - 0.05):
        # Lower & Upper square carved oak newel posts cleanly receiving the sloped handrail!
        mb_fu.add_box(-0.08, +0.06, sy - 0.06, sy + 0.06, z_bot + 0.018, z_bot + 1.06, mats["wood_walnut"], fr=fr)
        mb_fu.add_sphere(-0.01, sy, z_bot + 1.11, 0.065, mats["brass_gold"], subdivs=2, fr=fr)
        mb_fu.add_box(run_tot - 0.06, run_tot + 0.08, sy - 0.06, sy + 0.06, z_top - 0.25, z_top + 0.96, mats["wood_walnut"], fr=fr)
        mb_fu.add_sphere(run_tot + 0.01, sy, z_top + 1.01, 0.065, mats["brass_gold"], subdivs=2, fr=fr)
        z_r0 = z_bot + 0.92
        z_r1 = z_top + 0.88
        mb_fu.add_beam((+0.06, sy, z_r0), (run_tot - 0.06, sy, z_r1), 0.065, 0.055, mats["wood_oak"], fr=fr)
        for i in range(1, n_steps):
            bx = (i + 0.45) * step_d
            t = (bx - 0.06) / (run_tot - 0.12)
            z_tread = z_bot + (i + 1) * step_h + 0.004
            z_rail_b = z_r0 + t * (z_r1 - z_r0) - 0.050
            if z_rail_b > z_tread + 0.08:
                mb_fu.add_box(bx - 0.016, bx + 0.016, sy - 0.016, sy + 0.016, z_tread, z_rail_b, mats["wood_walnut"], fr=fr)


def _add_ceiling_drum(mb_fu, u, v, z_ceil, mats, fr_parent, rad=0.28):
    """Brushed-brass rimmed opal LED ceiling drum (32 segments -> no visible facets)."""
    mb_fu.add_cyl_z(u, v, z_ceil - 0.035, z_ceil, rad + 0.03, mats["brass_gold"], segs=32, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, z_ceil - 0.095, z_ceil - 0.035, rad, mats["lamp_glow"], segs=32, fr=fr_parent)


def _add_pendant_drum(mb_fu, u, v, z_ceil, drop, mats, fr_parent, rad=0.36):
    """Hanging opal drum pendant on a bronze rod with a brass ceiling canopy and brass bottom rim (32 segs)."""
    zc = z_ceil
    mb_fu.add_cyl_z(u, v, zc - 0.04, zc, 0.09, mats["brass_gold"], segs=32, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zc - drop, zc - 0.04, 0.012, mats["bronze_frame"], segs=12, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zc - drop - 0.03, zc - drop, rad + 0.015, mats["brass_gold"], segs=32, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zc - drop - 0.27, zc - drop - 0.03, rad, mats["lamp_glow"], segs=32, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zc - drop - 0.31, zc - drop - 0.27, rad + 0.04, mats["brass_gold"], segs=32, fr=fr_parent)


def _add_ring_chandelier(mb_fu, u, v, z_ceil, mats, fr_parent, rad=0.62, n_arms=8):
    """Warren/Vawter lobby: brass ring chandelier with candle sleeves and warm bulbs (distinct from the Wood drum)."""
    z_ring = z_ceil - 1.05
    mb_fu.add_cyl_z(u, v, z_ceil - 0.05, z_ceil, 0.12, mats["brass_gold"], segs=32, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, z_ring + 0.10, z_ceil - 0.05, 0.016, mats["bronze_frame"], segs=12, fr=fr_parent)
    mb_fu.add_sphere(u, v, z_ring + 0.06, 0.10, mats["brass_gold"], subdivs=2, fr=fr_parent)
    n_seg = 32
    for k in range(n_seg):
        a0 = 2 * math.pi * k / n_seg
        a1 = 2 * math.pi * (k + 1) / n_seg
        mb_fu.add_beam((u + rad * math.cos(a0), v + rad * math.sin(a0), z_ring),
                       (u + rad * math.cos(a1), v + rad * math.sin(a1), z_ring), 0.035, 0.035, mats["brass_gold"], fr=fr_parent)
    for k in range(n_arms):
        a = 2 * math.pi * (k + 0.5) / n_arms
        cu, cv = u + rad * math.cos(a), v + rad * math.sin(a)
        mb_fu.add_beam((u, v, z_ring + 0.06), (cu, cv, z_ring), 0.022, 0.022, mats["brass_gold"], fr=fr_parent)
        mb_fu.add_cyl_z(cu, cv, z_ring + 0.0175, z_ring + 0.04, 0.045, mats["brass_gold"], segs=16, fr=fr_parent)
        mb_fu.add_cyl_z(cu, cv, z_ring + 0.04, z_ring + 0.17, 0.020, mats["fabric_cream"], segs=16, fr=fr_parent)
        mb_fu.add_sphere(cu, cv, z_ring + 0.21, 0.035, mats["lamp_glow"], subdivs=2, fr=fr_parent)


def _add_mailbox_wall(mb_fu, u, v, zf, yaw_deg, mats, fr_parent, plaque_key, z_ceil_h=3.26):
    """Full-height plastered mail wall: 5x10 brass-faced resident mailboxes with dark view windows and dial knobs,
    a marble ledge, 2x4 walnut parcel lockers below, and the hall's bronze dedication plaque above."""
    fr = fr_parent.child(u, v, yaw_deg)
    mb_fu.add_box(-1.46, +1.46, -0.34, +0.01, zf + 0.018, zf + z_ceil_h, mats["drywall"], fr=fr)
    mb_fu.add_box(-1.48, +1.48, -0.34, +0.03, zf + z_ceil_h - 0.14, zf + z_ceil_h, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(-1.48, +1.48, -0.34, +0.03, zf + 0.018, zf + 0.14, mats["wood_walnut"], fr=fr)
    # walnut casework around the mailbox bank
    mb_fu.add_box(-1.38, +1.38, 0.01, 0.07, zf + 0.14, zf + 2.10, mats["wood_walnut"], fr=fr)
    n_c, n_r = 10, 5
    x0, x1, z0, z1 = -1.30, +1.30, zf + 0.98, zf + 2.02
    pw, ph = (x1 - x0) / n_c, (z1 - z0) / n_r
    for c in range(n_c):
        for r in range(n_r):
            bx0 = x0 + c * pw + 0.008
            bx1 = bx0 + pw - 0.016
            bz0 = z0 + r * ph + 0.008
            bz1 = bz0 + ph - 0.016
            mb_fu.add_box(bx0, bx1, 0.07, 0.085, bz0, bz1, mats["brass_gold"], fr=fr)
            # small dark glass view window (upper half) + combination dial knob (lower half)
            mb_fu.add_quad((bx0 + 0.035, 0.0865, bz0 + ph * 0.52), (bx1 - 0.035, 0.0865, bz0 + ph * 0.52),
                           (bx1 - 0.035, 0.0865, bz1 - 0.035), (bx0 + 0.035, 0.0865, bz1 - 0.035), mats["metal_dark"], fr=fr)
            mb_fu.add_cyl_v(0.5 * (bx0 + bx1), 0.085, 0.10, bz0 + ph * 0.26, 0.018, mats["bronze_frame"], segs=12, fr=fr)
    # marble mail ledge
    mb_fu.add_box(-1.40, +1.40, 0.01, 0.34, zf + 0.90, zf + 0.95, mats["marble_top"], fr=fr)
    # walnut parcel lockers with raised panels and brass pulls
    for c in range(4):
        for r in range(2):
            lx0 = -1.30 + c * 0.65 + 0.012
            lx1 = lx0 + 0.65 - 0.024
            lz0 = zf + 0.18 + r * 0.35 + 0.01
            lz1 = lz0 + 0.35 - 0.02
            mb_fu.add_box(lx0, lx1, 0.07, 0.09, lz0, lz1, mats["wood_oak"], fr=fr)
            mb_fu.add_box(lx1 - 0.08, lx1 - 0.05, 0.09, 0.11, lz0 + 0.10, lz1 - 0.10, mats["brass_gold"], fr=fr)
    # bronze-framed hall dedication plaque above
    mb_fu.add_box(-0.70, +0.70, 0.01, 0.05, zf + 2.20, zf + 2.98, mats["bronze_frame"], fr=fr)
    mb_fu.add_quad((-0.64, 0.052, zf + 2.24), (+0.64, 0.052, zf + 2.24), (+0.64, 0.052, zf + 2.94), (-0.64, 0.052, zf + 2.94),
                   mats[plaque_key], uvs=((1, 0), (0, 0), (0, 1), (1, 1)), fr=fr)


def _add_reception_counter(mb_fu, cu, cv, zf, yaw_deg, mats, fr_parent):
    """L-shaped walnut hall front desk (front faces local +v): raised oak panels, marble transaction top,
    staff work surface, monitor, brass bell, banker's lamp and staff chair."""
    fr = fr_parent.child(cu, cv, yaw_deg)
    # main run (u -1.5..1.5, v -0.42..0) + return (u 1.08..1.5, v -1.55..-0.42)
    mb_fu.add_box(-1.46, +1.46, -0.38, -0.04, zf + 0.018, zf + 0.11, mats["metal_dark"], fr=fr)
    mb_fu.add_box(-1.50, +1.50, -0.42, 0.0, zf + 0.11, zf + 1.06, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(+1.08, +1.50, -1.55, -0.42, zf + 0.018, zf + 1.06, mats["wood_walnut"], fr=fr)
    n_p = 4
    for k in range(n_p):
        pa = -1.38 + k * (2.76 / n_p) + 0.04
        pb = pa + 2.76 / n_p - 0.08
        mb_fu.add_box(pa, pb, 0.0, 0.03, zf + 0.20, zf + 0.96, mats["wood_oak"], fr=fr)
    mb_fu.add_box(+1.50, +1.53, -1.45, -0.10, zf + 0.20, zf + 0.96, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-1.56, +1.56, -0.46, +0.10, zf + 1.064, zf + 1.12, mats["marble_top"], fr=fr)
    mb_fu.add_box(+1.04, +1.56, -1.60, -0.46, zf + 1.064, zf + 1.12, mats["marble_top"], fr=fr)
    # staff-side work surface behind the transaction ledge
    mb_fu.add_box(-1.46, +1.04, -0.95, -0.42, zf + 0.72, zf + 0.76, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-1.46, -1.40, -0.95, -0.42, zf + 0.018, zf + 0.72, mats["wood_walnut"], fr=fr)
    mb_fu.add_box(-0.35, +0.25, -0.70, -0.66, zf + 0.84, zf + 1.20, mats["monitor_scr"], fr=fr)
    mb_fu.add_box(-0.08, -0.02, -0.74, -0.66, zf + 0.76, zf + 0.84, mats["metal_dark"], fr=fr)
    add_spined_chair(mb_fu, -0.05, -1.30, zf + 0.018, 0.0, mats["leather"], mats["metal_dark"], fr=fr)
    # brass service bell + banker's lamp on the marble ledge
    mb_fu.add_cyl_z(0.75, -0.18, zf + 1.124, zf + 1.14, 0.06, mats["wood_walnut"], segs=24, fr=fr)
    mb_fu.add_sphere(0.75, -0.18, zf + 1.15, 0.045, mats["brass_gold"], subdivs=2, fr=fr)
    mb_fu.add_cyl_z(-1.10, -0.20, zf + 1.124, zf + 1.42, 0.02, mats["brass_gold"], segs=12, fr=fr)
    mb_fu.add_box(-1.25, -0.95, -0.29, -0.11, zf + 1.42, zf + 1.53, mats["fabric_green"], fr=fr)
    mb_fu.add_box(-1.22, -0.98, -0.26, -0.14, zf + 1.39, zf + 1.42, mats["lamp_glow"], fr=fr)


def _add_club_chair(mb_fu, cu, cv, zf, yaw_deg, mat_fab, mats, fr_parent):
    """Leather club armchair (faces local +v)."""
    fr = fr_parent.child(cu, cv, yaw_deg)
    add_sofa(mb_fu, -0.46, +0.46, -0.42, +0.42, zf, "+v", mat_fab, mats["wood_walnut"], fr=fr)


def _add_rug_bordered(mb_fu, u0, u1, v0, v1, zf, mat_field, mat_border, fr_parent, bw=0.22):
    """Plain wool field rug with a contrasting woven border band (Warren/Vawter lobby)."""
    mb_fu.add_box(u0, u1, v0, v1, zf + 0.018, zf + 0.028, mat_border, fr=fr_parent)
    mb_fu.add_box(u0 + bw, u1 - bw, v0 + bw, v1 - bw, zf + 0.028, zf + 0.031, mat_field, fr=fr_parent)


def _add_floor_lamp(mb_fu, u, v, zf, mats, fr_parent):
    mb_fu.add_cyl_z(u, v, zf + 0.018, zf + 0.04, 0.16, mats["brass_gold"], segs=24, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zf + 0.04, zf + 1.38, 0.016, mats["brass_gold"], segs=12, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, zf + 1.30, zf + 1.62, 0.22, mats["fabric_cream"], segs=32, r_top=0.15, fr=fr_parent)


def _add_coffee_table(mb_fu, u0, u1, v0, v1, zf, mats, fr_parent, books=True):
    mb_fu.add_box(u0, u1, v0, v1, zf + 0.42, zf + 0.47, mats["wood_walnut"], fr=fr_parent)
    for lx in (u0 + 0.08, u1 - 0.08):
        for ly in (v0 + 0.08, v1 - 0.08):
            mb_fu.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, zf + 0.030, zf + 0.416, mats["wood_walnut"], fr=fr_parent)
    if books:
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        mb_fu.add_box(cu - 0.30, cu + 0.02, cv - 0.16, cv + 0.12, zf + 0.474, zf + 0.51, mats["fabric_navy"], fr=fr_parent)
        mb_fu.add_box(cu - 0.27, cu - 0.01, cv - 0.13, cv + 0.09, zf + 0.512, zf + 0.54, mats["fabric_gold"], fr=fr_parent)
        mb_fu.add_cyl_z(cu + 0.22, cv, zf + 0.474, zf + 0.49, 0.13, mats["brass_gold"], segs=32, fr=fr_parent)


def _populate_hall_lobby_and_core(mb_in, mb_fu, fr_core, z_f1, z_f2, z_f3, z_eave, hall_name, plaque_key,
                                  mats, root_obj, col, is_wood=False):
    """1F lobby (Wood: fireside parlor + reception + piano; Warren/Vawter: front desk + brass mail wall + oak stair),
    2F lounge opening into the oriel / portal bay, 3F study lounge."""
    mb_in.add_box(-5.90, +5.90, -0.40, -0.37, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"], fr=fr_core)
    mb_in.add_box(-2.60, +2.60, -12.95, -12.92, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"], fr=fr_core)
    z_c1 = z_f2 - 0.182
    if is_wood:
        # ---- WOOD 1F GRAND TUDOR FIRESIDE PARLOR ----
        # Renovation photograph in review_r03/sources/wood_living_room.jpg.
        # Projected grid dimensions and finish colours are estimates.
        mb_fu.add_box(-5.88, 5.88, -12.70, -.44, z_f1+.011, z_f1+.026,
                      mats["carpet_warm"], fr=fr_core)
        for i in range(-5, 6):
            for j in range(-5, 6):
                cx, cy = i*1.04, -6.6 + j*1.04
                ring = [(-.215,-.52),(.215,-.52),(.52,-.215),(.52,.215),
                        (.215,.52),(-.215,.52),(-.52,.215),(-.52,-.215)]
                for k, (u,v) in enumerate(ring):
                    if (k==4 and j<5) or (k==2 and i<5):
                        continue
                    x,y = ring[(k+1)%8]
                    mb_fu.add_beam((cx+u,cy+v,z_c1-.043),(cx+x,cy+y,z_c1-.043),
                                   .064,.081,mats["drywall"],fr=fr_core)
        for sign in (-1,1):
            _add_bookcase(mb_fu,-5.83,-6.6+sign*2.71,z_f1,-90,mats,fr_core,
                          width=1.72,height=2.30)
            v = -6.60+sign*1.59
            mb_fu.add_box(-5.90,-5.80,v-.08,v+.08,z_f1+2.03,z_f1+2.36,
                          mats["brass_gold"],fr=fr_core)
            for arm in (-.13,.13):
                mb_fu.add_beam((-5.81,v,z_f1+2.11),(-5.57,v+arm,z_f1+2.20),
                               .025,.025,mats["brass_gold"],fr=fr_core)
                mb_fu.add_cyl_z(-5.57,v+arm,z_f1+2.19,z_f1+2.26,.06,
                                mats["brass_gold"],r_top=.045,fr=fr_core)
                mb_fu.add_cyl_z(-5.57,v+arm,z_f1+2.26,z_f1+2.42,.032,
                                mats["led_warm"],r_top=.014,fr=fr_core)
        _add_fireplace(mb_fu, -5.85, -6.60, z_f1, -90.0, mats, fr_core, art_key="tex_art_windsor")
        add_sofa(mb_fu, -1.90, -6.60, z_f1 + 0.030, +90.0, mats["fabric_green"], mats["wood_walnut"],
                 mat_pillow=mats["fabric_gold"], fr=fr_core)
        add_sofa(mb_fu, -3.70, -4.55, z_f1 + 0.030, 180.0, mats["fabric_green"], mats["wood_walnut"],
                 mat_pillow=mats["fabric_cream"], fr=fr_core)
        _add_coffee_table(mb_fu, -4.20, -3.10, -7.25, -5.95, z_f1, mats, fr_core)
        # reception desk (+2.3..+4.9) with raised oak panels
        mb_fu.add_box(+2.34, +4.86, -4.26, -3.48, z_f1 + 0.018, z_f1 + 0.12, mats["metal_dark"], fr=fr_core)
        mb_fu.add_box(+2.30, +4.90, -4.30, -3.45, z_f1 + 0.124, z_f1 + 1.06, mats["wood_walnut"], fr=fr_core)
        for px0, px1 in ((2.48, 3.16), (3.26, 3.94), (4.04, 4.72)):
            mb_fu.add_box(px0, px1, -4.33, -4.30, z_f1 + 0.20, z_f1 + 0.96, mats["wood_oak"], fr=fr_core)
        mb_fu.add_box(+2.26, +2.30, -4.16, -3.58, z_f1 + 0.20, z_f1 + 0.96, mats["wood_oak"], fr=fr_core)
        mb_fu.add_box(+2.24, +4.96, -4.36, -3.39, z_f1 + 1.064, z_f1 + 1.12, mats["marble_top"], fr=fr_core)
        mb_fu.add_box(+3.30, +3.90, -3.85, -3.78, z_f1 + 1.19, z_f1 + 1.54, mats["monitor_scr"], fr=fr_core)
        add_spined_chair(mb_fu, +3.60, -2.85, z_f1 + 0.018, -90.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_core)
        _add_bookcase(mb_fu, +5.80, -6.60, z_f1, +90.0, mats, fr_core, width=2.00, height=2.25)
        _add_upright_piano(mb_fu, 0.0, -10.80, z_f1, 0.0, mats, fr_core)
        _add_oak_staircase(mb_fu, +1.80, -9.60, z_f1, z_f2, 0.0, mats, fr_core)
        # heritage plaque / directory screen behind the vestibule
        mb_fu.add_box(-0.95, +0.95, -2.40, -2.30, z_f1 + 0.018, z_f1 + 2.30, mats["wood_walnut"], fr=fr_core)
        mb_fu.add_quad((-0.82, -2.408, z_f1 + 1.48), (+0.82, -2.408, z_f1 + 1.48),
                       (+0.82, -2.408, z_f1 + 2.18), (-0.82, -2.408, z_f1 + 2.18), mats[plaque_key], fr=fr_core)
        mb_fu.add_quad((-0.82, -2.292, z_f1 + 1.25), (+0.82, -2.292, z_f1 + 1.25),
                       (+0.82, -2.292, z_f1 + 2.18), (-0.82, -2.292, z_f1 + 2.18), mats["tex_directory"], fr=fr_core)

    else:
        # ---- WARREN / VAWTER 1F ENTRANCE LOBBY: front desk, brass mail wall, oak stair, dedication plaque ----
        _add_mailbox_wall(mb_fu, -5.85, -6.60, z_f1, -90.0, mats, fr_core, plaque_key)
        _add_reception_counter(mb_fu, -2.40, -2.60, z_f1, -90.0, mats, fr_core)
        _add_oak_staircase(mb_fu, +1.60, -9.80, z_f1, z_f2, 0.0, mats, fr_core)
        _add_bookcase(mb_fu, -1.60, -11.40, z_f1, 0.0, mats, fr_core, width=1.80, height=2.15)
        _add_bookcase(mb_fu, +5.80, -6.60, z_f1, +90.0, mats, fr_core, width=2.00, height=2.25)
        # navy bordered rug + leather club-chair conversation group + round pedestal table
        _add_rug_bordered(mb_fu, -3.50, +0.30, -10.30, -7.30, z_f1, mats["fabric_navy"], mats["fabric_gold"], fr_core)
        _add_club_chair(mb_fu, -2.75, -8.80, z_f1 + 0.031, -90.0, mats["leather"], mats, fr_core)
        _add_club_chair(mb_fu, -0.45, -8.80, z_f1 + 0.031, +90.0, mats["leather"], mats, fr_core)
        mb_fu.add_cyl_z(-1.60, -8.80, z_f1 + 0.031, z_f1 + 0.06, 0.26, mats["wood_walnut"], segs=32, fr=fr_core)
        mb_fu.add_cyl_z(-1.60, -8.80, z_f1 + 0.06, z_f1 + 0.56, 0.05, mats["wood_walnut"], segs=24, fr=fr_core)
        mb_fu.add_cyl_z(-1.60, -8.80, z_f1 + 0.56, z_f1 + 0.60, 0.42, mats["wood_walnut"], segs=32, fr=fr_core)
        mb_fu.add_cyl_z(-1.60, -8.80, z_f1 + 0.60, z_f1 + 0.88, 0.07, mats["porcelain"], segs=24, r_top=0.05, fr=fr_core)
        _add_floor_lamp(mb_fu, -3.35, -10.05, z_f1, mats, fr_core)
        # walnut bench along the vestibule screen + directory screen (directory faces the entrance)
        mb_fu.add_box(-0.95, +0.95, -2.40, -2.30, z_f1 + 0.018, z_f1 + 2.30, mats["wood_walnut"], fr=fr_core)
        mb_fu.add_quad((-0.82, -2.292, z_f1 + 1.25), (+0.82, -2.292, z_f1 + 1.25),
                       (+0.82, -2.292, z_f1 + 2.18), (-0.82, -2.292, z_f1 + 2.18), mats["tex_directory"], fr=fr_core)
        mb_fu.add_quad((-0.62, -2.408, z_f1 + 1.30), (+0.62, -2.408, z_f1 + 1.30),
                       (+0.62, -2.408, z_f1 + 2.10), (-0.62, -2.408, z_f1 + 2.10), mats["tex_purdue_crest"], fr=fr_core)
        mb_fu.add_box(-0.90, +0.90, -2.86, -2.42, z_f1 + 0.42, z_f1 + 0.48, mats["wood_oak"], fr=fr_core)
        for bx in (-0.82, +0.82):
            mb_fu.add_box(bx - 0.04, bx + 0.04, -2.82, -2.46, z_f1 + 0.018, z_f1 + 0.42, mats["wood_walnut"], fr=fr_core)
        _add_ring_chandelier(mb_fu, -1.20, -6.40, z_c1, mats, fr_core)

    # ---- 2F LOUNGE (stairwell guard as before) ----
    for gx, gy in ((+1.52, -8.64), (+1.52, -10.52), (+4.95, -8.64)):
        mb_fu.add_box(gx - 0.055, gx + 0.055, gy - 0.055, gy + 0.055, z_f2 + 0.015, z_f2 + 0.98, mats["wood_walnut"], fr=fr_core)
        mb_fu.add_sphere(gx, gy, z_f2 + 1.03, 0.058, mats["brass_gold"], subdivs=2, fr=fr_core)
    mb_fu.add_box(+1.52, +4.95, -8.68, -8.60, z_f2 + 0.90, z_f2 + 0.96, mats["wood_oak"], fr=fr_core)
    mb_fu.add_box(+1.48, +1.56, -10.52, -8.64, z_f2 + 0.90, z_f2 + 0.96, mats["wood_oak"], fr=fr_core)
    for bi in range(1, 14):
        bu = 1.52 + bi * (3.43 / 14.0)
        mb_fu.add_box(bu - 0.015, bu + 0.015, -8.655, -8.625, z_f2 + 0.018, z_f2 + 0.90, mats["wood_walnut"], fr=fr_core)
    for bi in range(1, 8):
        bv = -10.52 + bi * (1.88 / 8.0)
        mb_fu.add_box(+1.505, +1.535, bv - 0.015, bv + 0.015, z_f2 + 0.018, z_f2 + 0.90, mats["wood_walnut"], fr=fr_core)
    _add_bookcase(mb_fu, -5.20, -4.60, z_f2, -90.0, mats, fr_core, width=1.80, height=2.10)
    _add_bookcase(mb_fu, +5.20, -4.60, z_f2, +90.0, mats, fr_core, width=1.80, height=2.10)
    z_c2 = z_f3 - 0.182

    def _round_table(cu, cv, zf, mat_seat):
        mb_fu.add_cyl_z(cu, cv, zf + 0.73, zf + 0.78, 0.85, mats["wood_oak"], segs=40, fr=fr_core)
        mb_fu.add_cyl_z(cu, cv, zf + 0.030, zf + 0.726, 0.12, mats["wood_walnut"], segs=24, fr=fr_core)
        mb_fu.add_cyl_z(cu, cv, zf + 0.018, zf + 0.06, 0.42, mats["wood_walnut"], segs=32, fr=fr_core)
        for ang_c in (45.0, 135.0, 225.0, 315.0):
            ra = math.radians(ang_c)
            add_spined_chair(mb_fu, cu + 1.18 * math.cos(ra), cv + 1.18 * math.sin(ra), zf + 0.030,
                             ang_c + 90.0, mats["wood_oak"], mat_seat, fr=fr_core)

    if is_wood:
        # Wood: the lounge opens east into the canted portal-pavilion bay (window seats inside the bay).
        _add_woven_rug(mb_fu, -2.60, +1.30, -12.20, -6.20, z_f2 + 0.018, z_f2 + 0.030, mats["tex_rug_tudor"], fr_core)
        add_sofa(mb_fu, -3.30, -9.40, z_f2 + 0.030, -90.0, mats["fabric_green"], mats["wood_walnut"],
                 mat_pillow=mats["fabric_gold"], fr=fr_core)
        _add_coffee_table(mb_fu, -2.45, -1.75, -9.95, -8.85, z_f2, mats, fr_core)
        _add_floor_lamp(mb_fu, -3.35, -11.00, z_f2, mats, fr_core)
        _round_table(3.30, -4.60, z_f2, mats["fabric_gold"])
        _add_ceiling_drum(mb_fu, -0.60, -9.20, z_c2, mats, fr_core, rad=0.34)
        _add_ceiling_drum(mb_fu, 3.30, -4.60, z_c2, mats, fr_core, rad=0.30)
    else:
        # Warren/Vawter: the lounge faces the street oriel; sofa + coffee table set back from the oriel seats.
        _add_woven_rug(mb_fu, -2.20, +2.20, -4.40, -1.00, z_f2 + 0.018, z_f2 + 0.030, mats["tex_rug_tudor"], fr_core)
        add_sofa(mb_fu, 0.0, -3.30, z_f2 + 0.030, 0.0, mats["fabric_burg"], mats["wood_walnut"],
                 mat_pillow=mats["fabric_gold"], fr=fr_core)
        _add_coffee_table(mb_fu, -0.60, +0.60, -2.35, -1.80, z_f2, mats, fr_core)
        for fx in (-1.55, +1.55):
            _add_floor_lamp(mb_fu, fx, -3.45, z_f2, mats, fr_core)
        _round_table(0.0, -8.30, z_f2, mats["fabric_gold"])
        _add_ceiling_drum(mb_fu, 0.0, -2.60, z_c2, mats, fr_core, rad=0.30)
        _add_ceiling_drum(mb_fu, 0.0, -8.30, z_c2, mats, fr_core, rad=0.34)

    # ---- 3F study lounge ----
    add_sofa(mb_fu, 0.0, -6.50, z_f3 + 0.018, 0.0, mats["fabric_burg"], mats["wood_walnut"], fr=fr_core)
    mb_fu.add_box(-1.20, +1.20, -9.20, -8.00, z_f3 + 0.73, z_f3 + 0.78, mats["wood_oak"], fr=fr_core)
    for lx in (-1.05, +1.05):
        for ly in (-9.05, -8.15):
            mb_fu.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_f3 + 0.018, z_f3 + 0.726, mats["metal_dark"], fr=fr_core)

    for fl_idx, (zf, zc, pwr) in enumerate(((z_f1, z_f2 - 0.25, 340.0), (z_f2, z_f3 - 0.25, 290.0), (z_f3, z_eave - 0.25, 250.0)), 1):
        lx, ly, lz = fr_core.pt(0.0, -6.60, zc)
        add_invisible_area_light(f"L_{hall_name}_Core_F{fl_idx}", (lx, ly, lz), 5.0, 5.0, pwr, (1.0, 0.93, 0.82), root_obj, col)


def _add_student_suite(mb_fu, u_c, v_c, zf, yaw_deg, mats, fr_parent, deluxe=True, z_ceil_h=2.86):
    """Furnished double student room: twin XL beds, nightstand + lamp, twin desks, TWO side-wall wardrobes
    (solid partition, clear of every window), campus print + pennant, ceiling drum."""
    fr = fr_parent.child(u_c, v_c, yaw_deg)
    _add_woven_rug(mb_fu, -1.35, +1.35, -1.00, +0.95, zf + 0.018, zf + 0.028, mats["tex_rug_tudor"], fr)
    mb_fu.add_box(-3.65, +3.65, -1.96, -1.92, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-3.65, -3.61, -1.92, +1.85, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    mb_fu.add_box(+3.61, +3.65, -1.92, +1.85, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    for sx in (-2.05, +2.05):
        mb_fu.add_box(sx - 0.56, sx + 0.56, -1.55, +0.50, zf + 0.018, zf + 0.36, mats["wood_oak"], fr=fr)
        mb_fu.add_box(sx - 0.58, sx + 0.58, -1.60, -1.54, zf + 0.018, zf + 0.98, mats["wood_oak"], fr=fr)
        mb_fu.add_bevel_box(sx - 0.52, sx + 0.52, -1.50, +0.46, zf + 0.364, zf + 0.58, mats["fabric_cream"], bevel=0.04, fr=fr)
        mb_fu.add_bevel_box(sx - 0.53, sx + 0.53, -0.35, +0.47, zf + 0.42, zf + 0.60,
                            mats["fabric_burg"] if sx < 0 else mats["fabric_gold"], bevel=0.03, fr=fr)
        mb_fu.add_bevel_box(sx - 0.36, sx + 0.36, -1.44, -1.02, zf + 0.584, zf + 0.72, mats["porcelain"], bevel=0.04, fr=fr)
    mb_fu.add_box(-0.34, +0.34, -1.56, -1.02, zf + 0.018, zf + 0.62, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-0.37, +0.37, -1.58, -0.99, zf + 0.624, zf + 0.66, mats["wood_walnut"], fr=fr)
    for dz in (zf + 0.14, zf + 0.38):
        mb_fu.add_box(-0.28, +0.28, -1.016, -0.995, dz, dz + 0.18, mats["wood_oak"], fr=fr)
        mb_fu.add_box(-0.07, +0.07, -0.992, -0.972, dz + 0.07, dz + 0.10, mats["brass_gold"], fr=fr)
    mb_fu.add_cyl_z(0.0, -1.28, zf + 0.664, zf + 0.92, 0.075, mats["brass_gold"], segs=24, r_top=0.035, fr=fr)
    mb_fu.add_cyl_z(0.0, -1.28, zf + 0.88, zf + 1.16, 0.17, mats["lamp_glow"], segs=32, r_top=0.11, fr=fr)
    if deluxe:
        for sx in (-1.45, +1.45):
            mb_fu.add_box(sx - 0.66, sx + 0.66, +0.92, +1.48, zf + 0.73, zf + 0.78, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx - 0.64, sx - 0.28, +0.94, +1.46, zf + 0.018, zf + 0.726, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx + 0.54, sx + 0.62, +0.94, +1.46, zf + 0.018, zf + 0.726, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx - 0.24, sx + 0.24, +1.28, +1.33, zf + 0.86, zf + 1.18, mats["monitor_scr"], fr=fr)
            mb_fu.add_box(sx - 0.05, sx + 0.05, +1.29, +1.37, zf + 0.784, zf + 0.856, mats["metal_dark"], fr=fr)
            add_spined_chair(mb_fu, sx + 0.12, +0.58, zf + 0.018, 0.0, mats["wood_oak"], mats["fabric_burg"], fr=fr)
        # TWO double-door oak wardrobes side by side on the solid -u partition (one per resident)
        for (wv0, wv1) in ((-1.20, -0.06), (-0.02, +1.12)):
            mb_fu.add_box(-3.60, -3.04, wv0, wv1, zf + 0.018, zf + 0.10, mats["wood_walnut"], fr=fr)
            mb_fu.add_box(-3.60, -3.02, wv0, wv1, zf + 0.10, zf + 2.05, mats["wood_oak"], fr=fr)
            mb_fu.add_box(-3.62, -3.00, wv0 - 0.01, wv1 + 0.01, zf + 2.05, zf + 2.11, mats["wood_walnut"], fr=fr)
            wm = 0.5 * (wv0 + wv1)
            mb_fu.add_box(-3.02, -3.006, wm - 0.004, wm + 0.004, zf + 0.14, zf + 2.01, mats["wood_walnut"], fr=fr)
            for dv0, dv1 in ((wv0 + 0.05, wm - 0.04), (wm + 0.04, wv1 - 0.05)):
                mb_fu.add_box(-3.02, -3.008, dv0, dv1, zf + 1.20, zf + 1.92, mats["wood_walnut"], fr=fr)
                mb_fu.add_box(-3.02, -3.008, dv0, dv1, zf + 0.22, zf + 1.08, mats["wood_walnut"], fr=fr)
            for py in (wm - 0.07, wm + 0.07):
                mb_fu.add_box(-3.006, -2.986, py - 0.012, py + 0.012, zf + 0.98, zf + 1.20, mats["brass_gold"], fr=fr)
        # campus print + pennant on the solid +u partition
        mb_fu.add_box(+3.55, +3.60, -0.85, +0.55, zf + 1.35, zf + 2.15, mats["wood_walnut"], fr=fr)
        mb_fu.add_quad((+3.542, +0.49, zf + 1.41), (+3.542, -0.79, zf + 1.41),
                       (+3.542, -0.79, zf + 2.09), (+3.542, +0.49, zf + 2.09), mats["tex_art_windsor"], fr=fr)
        mb_fu.add_quad((+3.545, -1.80, zf + 1.48), (+3.545, -0.92, zf + 1.48),
                       (+3.545, -0.92, zf + 1.98), (+3.545, -1.80, zf + 1.98), mats["tex_pennant"], fr=fr)
        _add_ceiling_drum(mb_fu, 0.0, -0.10, zf + z_ceil_h, mats, fr, rad=0.26)


def _add_toilet_stall(mb_fu, ua, ub, v_back, v_front, zf, mats, fr, door_open_deg=0.0, left_wall=False):
    """Floor-mounted phenolic toilet stall against the back wall (v_back), front at v_front (v_front > v_back):
    side panels raised 0.30 m, front pilasters, chrome head-rail, a door hinged at the -u pilaster (opened outward
    by door_open_deg), wall-hung flushometer toilet with seat, chrome valve + handle, and a toilet-paper holder."""
    zp0, zp1 = zf + 0.30, zf + 2.02
    if not left_wall:
        mb_fu.add_box(ua, ua + 0.025, v_back + 0.01, v_front, zp0, zp1, mats["stall_slate"], fr=fr)
        mb_fu.add_box(ua, ua + 0.025, v_front - 0.05, v_front, zf + 0.032, zp0, mats["chrome"], fr=fr)
    mb_fu.add_box(ub - 0.025, ub, v_back + 0.01, v_front, zp0, zp1, mats["stall_slate"], fr=fr)
    mb_fu.add_box(ub - 0.025, ub, v_front - 0.05, v_front, zf + 0.032, zp0, mats["chrome"], fr=fr)
    # front pilasters (floor to head-rail)
    pa1, pb0 = ua + 0.16, ub - 0.16
    mb_fu.add_box(ua, pa1, v_front - 0.025, v_front, zf + 0.032, zp1, mats["stall_slate"], fr=fr)
    mb_fu.add_box(pb0, ub, v_front - 0.025, v_front, zf + 0.032, zp1, mats["stall_slate"], fr=fr)
    mb_fu.add_box(ua, ub, v_front - 0.035, v_front + 0.01, zp1 + 0.004, zp1 + 0.05, mats["chrome"], fr=fr)
    # door (hinge at pa1, swings outward = +v)
    dw = (pb0 - pa1) - 0.02
    fd = fr.child(pa1 + 0.005, v_front - 0.0125, door_open_deg)
    mb_fu.add_box(0.0, dw, -0.0125, 0.0125, zf + 0.30, zf + 1.98, mats["stall_slate"], fr=fd)
    mb_fu.add_box(dw - 0.10, dw - 0.04, 0.0125, 0.03, zf + 1.00, zf + 1.06, mats["chrome"], fr=fd)
    for hz in (zf + 0.45, zf + 1.80):
        mb_fu.add_box(-0.01, 0.06, -0.02, 0.02, hz, hz + 0.10, mats["chrome"], fr=fd)
    # wall-hung toilet + seat + flushometer
    tu = 0.5 * (ua + ub)
    mb_fu.add_box(tu - 0.17, tu + 0.17, v_back, v_back + 0.20, zf + 0.20, zf + 0.42, mats["porcelain"], fr=fr)
    mb_fu.add_cyl_z(tu, v_back + 0.40, zf + 0.20, zf + 0.40, 0.19, mats["porcelain"], segs=32, r_top=0.20, fr=fr)
    mb_fu.add_cyl_z(tu, v_back + 0.40, zf + 0.40, zf + 0.43, 0.20, mats["fabric_cream"], segs=32, fr=fr)
    mb_fu.add_cyl_z(tu, v_back + 0.40, zf + 0.405, zf + 0.435, 0.12, mats["metal_dark"], segs=32, fr=fr)
    mb_fu.add_cyl_z(tu, v_back + 0.06, zf + 0.42, zf + 0.92, 0.018, mats["chrome"], segs=16, fr=fr)
    mb_fu.add_cyl_z(tu, v_back + 0.06, zf + 0.92, zf + 1.06, 0.035, mats["chrome"], segs=16, fr=fr)
    mb_fu.add_cyl_v(tu, v_back + 0.06, v_back + 0.16, zf + 0.99, 0.012, mats["chrome"], segs=12, fr=fr)
    mb_fu.add_cyl_u(tu - 0.18, tu, v_back + 0.05, zf + 1.06, 0.012, mats["chrome"], segs=12, fr=fr)
    # toilet-paper holder on the +u side panel
    mb_fu.add_box(ub - 0.12, ub - 0.025, v_back + 0.55, v_back + 0.75, zf + 0.62, zf + 0.82, mats["chrome"], fr=fr)


def _populate_wing_interiors(mb_in, mb_fu, fr_w, u0, u1, w_wing, z_f1, z_f2, z_f3, z_eave,
                             hall_name, side_tag, mats, root_obj, col, is_study_hall=False, is_showcase_suites=False):
    """Corridor-loaded residential floors (8-bay rhythm), Wood 1F study hall, Wood 2F showcase suite + community bath."""
    v_c0, v_c1 = -w_wing * 0.5 - 1.15, -w_wing * 0.5 + 1.15
    L = u1 - u0
    n_rooms = 4
    r_step = (L - 1.2) / n_rooms
    u_start = u0 + 0.6
    n_bays, margin = 8, 1.8
    b_step = (L - 2 * margin) / n_bays
    bay_bound = [u0 + margin + k * b_step for k in range(n_bays + 1)]      # pier centres between window bays
    is_right = u0 >= 0.0

    for fl_idx, (zf, zc) in enumerate(((z_f1, z_f2 - 0.165), (z_f2, z_f3 - 0.165), (z_f3, z_eave - 0.165)), 1):
        if is_study_hall and fl_idx == 1:
            # ---- WOOD 1F STUDY HALL / LIBRARY ----
            for bi in range(4):
                uc = u_start + (bi + 0.5) * r_step
                mb_in.add_box(uc - 0.12, uc + 0.12, -w_wing + WT + 0.04, -WT - 0.04, zc - 0.22, zc - 0.025, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(uc - 1.65, uc + 1.65, -w_wing * 0.5 - 0.65, -w_wing * 0.5 + 0.65, zf + 0.74, zf + 0.79, mats["wood_oak"], fr=fr_w)
                for lx in (uc - 1.45, uc + 1.45):
                    for ly in (-w_wing * 0.5 - 0.50, -w_wing * 0.5 + 0.50):
                        mb_fu.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, zf + 0.018, zf + 0.736, mats["wood_walnut"], fr=fr_w)
                for lx in (uc - 0.75, uc + 0.75):
                    mb_fu.add_cyl_z(lx, -w_wing * 0.5, zf + 0.794, zf + 1.12, 0.04, mats["brass_gold"], segs=16, fr=fr_w)
                    mb_fu.add_box(lx - 0.15, lx + 0.15, -w_wing * 0.5 - 0.09, -w_wing * 0.5 + 0.09, zf + 1.12, zf + 1.23, mats["fabric_green"], fr=fr_w)
                    mb_fu.add_box(lx - 0.12, lx + 0.12, -w_wing * 0.5 - 0.06, -w_wing * 0.5 + 0.06, zf + 1.09, zf + 1.12, mats["lamp_glow"], fr=fr_w)
                    add_spined_chair(mb_fu, lx, -w_wing * 0.5 - 1.05, zf + 0.018, 0.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_w)
                    add_spined_chair(mb_fu, lx, -w_wing * 0.5 + 1.05, zf + 0.018, 180.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_w)
                _add_ceiling_drum(mb_fu, uc, -w_wing * 0.5, zc - 0.025, mats, fr_w, rad=0.30)
            # bookcases on the solid brick piers between the 8 window bays (outer wall k=1,3,5,7; courtyard k=1,3)
            for k in (1, 3, 5, 7):
                _add_bookcase(mb_fu, bay_bound[k], -WT - 0.03, zf, 180.0, mats, fr_w, width=1.40, height=2.25)
            for k in (1, 3):
                _add_bookcase(mb_fu, bay_bound[k], -W_SHELL + WT + 0.03, zf, 0.0, mats, fr_w, width=1.40, height=2.25)
            # academic board on the courtyard pier between bays 5 and 6 (bay window is bay 4)
            ub = bay_bound[6]
            mb_fu.add_box(ub - 0.80, ub + 0.80, -W_SHELL + WT + 0.03, -W_SHELL + WT + 0.10, zf + 0.85, zf + 2.15, mats["wood_walnut"], fr=fr_w)
            mb_fu.add_quad((ub + 0.72, -W_SHELL + WT + 0.105, zf + 0.92), (ub - 0.72, -W_SHELL + WT + 0.105, zf + 0.92),
                           (ub - 0.72, -W_SHELL + WT + 0.105, zf + 2.08), (ub + 0.72, -W_SHELL + WT + 0.105, zf + 2.08),
                           mats["tex_study_board"], uvs=((1, 0), (0, 0), (0, 1), (1, 1)), fr=fr_w)
            # outer end wall: bookcase + oak door (to the Dining Court connector) with EXIT sign
            if is_right:
                ue_in = u1 - WT - 0.026
                _add_bookcase(mb_fu, ue_in - 0.005, -6.40, zf, 90.0, mats, fr_w, width=1.40, height=2.25)
                dv0, dv1 = -9.60, -8.60
                mb_fu.add_box(ue_in - 0.06, ue_in, dv0 - 0.12, dv1 + 0.12, zf + 0.018, zf + 2.40, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(ue_in - 0.075, ue_in - 0.06, dv0, dv1, zf + 0.018, zf + 2.25, mats["door_oak_dk"], fr=fr_w)
                for pz0, pz1 in ((zf + 0.25, zf + 1.00), (zf + 1.25, zf + 2.10)):
                    mb_fu.add_box(ue_in - 0.085, ue_in - 0.075, dv0 + 0.12, dv1 - 0.12, pz0, pz1, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(ue_in - 0.10, ue_in - 0.075, dv0 + 0.10, dv0 + 0.16, zf + 0.95, zf + 1.25, mats["brass_gold"], fr=fr_w)
                mb_fu.add_box(ue_in - 0.10, ue_in - 0.005, 0.5 * (dv0 + dv1) - 0.20, 0.5 * (dv0 + dv1) + 0.20,
                              zf + 2.48, zf + 2.70, mats["exit_green"], fr=fr_w)
            lx, ly, lz = fr_w.pt(u0 + L * 0.5, -w_wing * 0.5, zc - 0.15)
            add_invisible_area_light(f"L_{hall_name}_{side_tag}_Study", (lx, ly, lz), L * 0.65, 5.0, 480.0, (1.0, 0.94, 0.84), root_obj, col)
            continue

        # ---- STANDARD RESIDENTIAL CORRIDOR ----
        ops_c = []
        for ri in range(n_rooms):
            rc = u_start + (ri + 0.5) * r_step
            ops_c.append((rc - 0.50, rc + 0.50, zf, zf + 2.15))
        add_wall_u(mb_in, v_c1, v_c1 + 0.14, u0 + 0.50, u1 - 0.50, zf + 0.018, zc - 0.025, mats["drywall"], openings=ops_c, fr=fr_w)
        add_wall_u(mb_in, v_c0 - 0.14, v_c0, u0 + 0.50, u1 - 0.50, zf + 0.018, zc - 0.025, mats["drywall"], openings=ops_c, fr=fr_w)
        mb_in.add_box(u0 + 0.50, u1 - 0.50, v_c1 - 0.02, v_c1, zf + 0.018, zf + 0.14, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u0 + 0.50, u1 - 0.50, v_c0, v_c0 + 0.02, zf + 0.018, zf + 0.14, mats["wood_walnut"], fr=fr_w)
        for (da, db, _, dz1) in ops_c:
            for vc in (v_c1 + 0.07, v_c0 - 0.07):
                mb_in.add_box(da - 0.05, da, vc - 0.085, vc + 0.085, zf + 0.018, dz1 + 0.05, mats["wood_walnut"], fr=fr_w)
                mb_in.add_box(db, db + 0.05, vc - 0.085, vc + 0.085, zf + 0.018, dz1 + 0.05, mats["wood_walnut"], fr=fr_w)
                mb_in.add_box(da - 0.05, db + 0.05, vc - 0.085, vc + 0.085, dz1, dz1 + 0.06, mats["wood_walnut"], fr=fr_w)
        u_ex = u0 + L * 0.5
        mb_fu.add_box(u_ex - 0.04, u_ex + 0.04, -w_wing * 0.5 - 0.24, -w_wing * 0.5 + 0.24, zc - 0.28, zc - 0.06, mats["exit_green"], fr=fr_w)
        for k in range(3):
            _add_ceiling_drum(mb_fu, u0 + L * (k + 0.5) / 3.0 + (0.9 if k == 1 else 0.0), -w_wing * 0.5, zc - 0.025, mats, fr_w, rad=0.20)

        u_entry = (u0 + 0.50) if u0 >= 0.0 else (u1 - 0.50)
        add_wall_v(mb_in, u_entry - 0.07, u_entry + 0.07, v_c1 + 0.145, -WT - 0.04, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
        add_wall_v(mb_in, u_entry - 0.07, u_entry + 0.07, -w_wing + WT + 0.04, v_c0 - 0.145, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c0 - 0.05, v_c0 + 0.04, zf + 0.018, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c1 - 0.04, v_c1 + 0.05, zf + 0.018, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c0 - 0.05, v_c1 + 0.05, zf + 2.38, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        for ri in range(1, n_rooms):
            up = u_start + ri * r_step
            add_wall_v(mb_in, up - 0.07, up + 0.07, v_c1 + 0.145, -WT - 0.04, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
            add_wall_v(mb_in, up - 0.07, up + 0.07, -w_wing + WT + 0.04, v_c0 - 0.145, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)

        for ri in range(n_rooms):
            rc = u_start + (ri + 0.5) * r_step
            _add_student_suite(mb_fu, rc, -2.35, zf, 0.0, mats, fr_w, deluxe=(is_showcase_suites or fl_idx == 2))
            if is_showcase_suites and fl_idx == 2 and ri == 1:
                # ---- 3-SINK COMMUNITY BATH (courtyard side; frosted bays 2/3 kept clear) ----
                u_a, u_b = u_start + ri * r_step + 0.08, u_start + (ri + 1) * r_step - 0.08
                v_bk = -W_SHELL + WT + 0.03         # courtyard wall plaster face (shell wing width 11.27)
                v_cw = v_c0 - 0.18                  # corridor-side tile face
                mb_in.add_box(u_a, u_b, v_bk, v_c0 - 0.15, zf + 0.018, zf + 0.032, mats["mosaic_tile"], fr=fr_w)
                mb_in.add_box(u_a, u_b, v_c0 - 0.18, v_c0 - 0.15, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                mb_in.add_box(u_a, u_a + 0.03, v_bk, v_c0 - 0.18, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                mb_in.add_box(u_b - 0.03, u_b, v_bk, v_c0 - 0.18, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                # 3-basin marble vanity on the corridor wall, one mirror + light bar per basin
                va0, va1 = u_b - 5.10, u_b - 0.60
                mb_fu.add_box(va0, va1, v_cw - 0.56, v_cw, zf + 0.20, zf + 0.80, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(va0 - 0.04, va1 + 0.04, v_cw - 0.62, v_cw, zf + 0.804, zf + 0.86, mats["marble_top"], fr=fr_w)
                mb_fu.add_box(va0 - 0.04, va1 + 0.04, v_cw - 0.02, v_cw, zf + 0.86, zf + 1.02, mats["marble_top"], fr=fr_w)
                for sk in range(3):
                    su = va0 + 0.75 + sk * ((va1 - va0 - 1.50) / 2.0)
                    mb_fu.add_cyl_z(su, v_cw - 0.32, zf + 0.864, zf + 0.90, 0.21, mats["porcelain"], segs=32, fr=fr_w)
                    mb_fu.add_cyl_z(su, v_cw - 0.32, zf + 0.900, zf + 0.902, 0.17, mats["metal_dark"], segs=32, fr=fr_w)
                    mb_fu.add_cyl_z(su, v_cw - 0.08, zf + 0.864, zf + 1.12, 0.018, mats["chrome"], segs=16, fr=fr_w)
                    mb_fu.add_cyl_v(su, v_cw - 0.20, v_cw - 0.08, zf + 1.12, 0.016, mats["chrome"], segs=12, fr=fr_w)
                    mb_fu.add_box(su - 0.42, su + 0.42, v_cw - 0.035, v_cw - 0.005, zf + 1.18, zf + 1.98, mats["mirror"], fr=fr_w)
                    mb_fu.add_box(su - 0.30, su + 0.30, v_cw - 0.06, v_cw - 0.005, zf + 2.04, zf + 2.12, mats["lamp_glow"], fr=fr_w)
                # paper-towel dispenser + bin at the vanity end
                mb_fu.add_box(va1 + 0.15, va1 + 0.45, v_cw - 0.12, v_cw - 0.005, zf + 1.20, zf + 1.60, mats["chrome"], fr=fr_w)
                mb_fu.add_cyl_z(va1 + 0.30, v_cw - 0.25, zf + 0.032, zf + 0.62, 0.17, mats["chrome"], segs=32, fr=fr_w)
                # two toilet stalls on the solid courtyard piers either side of frosted bay 2 (one door ajar)
                bb = bay_bound
                st_front = v_bk + 1.62
                _add_toilet_stall(mb_fu, u_a + 0.03, u_a + 1.33, v_bk, st_front, zf, mats, fr_w, door_open_deg=0.0, left_wall=True)
                cB = bb[3]                                  # solid pier between frosted bays 2 and 3
                _add_toilet_stall(mb_fu, cB - 0.65, cB + 0.65, v_bk, st_front, zf, mats, fr_w, door_open_deg=95.0)
                _add_ceiling_drum(mb_fu, u_a + 1.9, -w_wing * 0.5 - 3.0, zc - 0.025, mats, fr_w, rad=0.26)
                _add_ceiling_drum(mb_fu, u_b - 1.9, -w_wing * 0.5 - 3.0, zc - 0.025, mats, fr_w, rad=0.26)
                sx_l, sy_l, sz_l = fr_w.pt(u_start + 3.5 * r_step, -2.35, zc - 0.15)
                add_invisible_area_light(f"L_{hall_name}_ShowcaseSuite_F2", (sx_l, sy_l, sz_l), 3.6, 2.8, 210.0, (1.0, 0.94, 0.84), root_obj, col)
                bx_l, by_l, bz_l = fr_w.pt(0.5 * (u_a + u_b), -9.0, zc - 0.15)
                add_invisible_area_light(f"L_{hall_name}_CommBath_F2", (bx_l, by_l, bz_l), 4.0, 2.2, 240.0, (1.0, 0.96, 0.90), root_obj, col)
            else:
                _add_student_suite(mb_fu, rc, -8.95, zf, 180.0, mats, fr_w, deluxe=(is_showcase_suites and fl_idx == 2))

        lx, ly, lz = fr_w.pt(u0 + L * 0.5, -w_wing * 0.5, zc - 0.15)
        add_invisible_area_light(f"L_{hall_name}_{side_tag}_F{fl_idx}", (lx, ly, lz), L * 0.60, 4.5, 320.0, (1.0, 0.93, 0.82), root_obj, col)
        # r03: dedicated double-loaded-corridor strip (fits inside the 2.3 m corridor, v -6.80..-4.50) so corridors read lit
        add_invisible_area_light(f"L_{hall_name}_{side_tag}_Corr_F{fl_idx}", col, root_obj, u0 + L * 0.5, -5.65, zc - 0.12,
                                 L * 0.85, 1.6, 420.0, (1.0, 0.94, 0.85), fr_w)


def build_all_residence_interiors(mb_in, mb_fu, hall_frames, hall_cfgs, mats, root_obj, col):
    """Furnish Wood, Warren & Vawter 1F Grand Lobbies, Study Hall, 2F Oriel Lounge, Double Student Suites & Community Bath!"""
    for key in ("wood", "warren", "vawter"):
        cfg = hall_cfgs[key]
        frs = hall_frames[key]
        _populate_hall_lobby_and_core(
            mb_in, mb_fu, frs["core"], cfg["z_f1"], cfg["z_f2"], cfg["z_f3"], cfg["z_eave"],
            key.capitalize(), cfg["plaque_key"], mats, root_obj, col, is_wood=(key == "wood")
        )
        # Right Wing (u in [+0.02, L_right])
        _populate_wing_interiors(
            mb_in, mb_fu, frs["right"], +0.02, cfg["L_right"], cfg["w_wing"],
            cfg["z_f1"], cfg["z_f2"], cfg["z_f3"], cfg["z_eave"],
            key.capitalize(), "R", mats, root_obj, col,
            is_study_hall=(key == "wood"), is_showcase_suites=False
        )
        # Left Wing (u in [-L_left, -0.02])
        _populate_wing_interiors(
            mb_in, mb_fu, frs["left"], -cfg["L_left"], -0.02, cfg["w_wing"],
            cfg["z_f1"], cfg["z_f2"], cfg["z_f3"], cfg["z_eave"],
            key.capitalize(), "L", mats, root_obj, col,
            is_study_hall=False, is_showcase_suites=(key == "wood")
        )
