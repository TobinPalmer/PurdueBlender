"""Museum-Grade Articulated Furniture & Fixture Primitives for Rank 108: Pi Kappa Alpha (Beta Phi Chapter).
Zero blocky cubes: rolled-arm sofas, slatted chairs, billiards table, 3-arm brass candelabras, stocked bookshelves,
crossed-log fireplace, commercial kitchen equipment, hollow-basin vanities, and articulated toilets w/ grab bars.
"""
import math
from pike_config import bm_box, bm_cyl, bm_uv_quad


def _rot(dx, dy, facing):
    if facing == "N": return dx, dy
    if facing == "S": return -dx, -dy
    if facing == "E": return dy, -dx
    return -dy, dx  # "W"


def _rbox(bm, cx, cy, z0, x0, x1, y0, y1, zb, zt, facing, mi):
    pts = [_rot(x0, y0, facing), _rot(x1, y0, facing), _rot(x1, y1, facing), _rot(x0, y1, facing)]
    xs = [cx + p[0] for p in pts]; ys = [cy + p[1] for p in pts]
    bm_box(bm, min(xs), max(xs), min(ys), max(ys), z0 + zb, z0 + zt, mi)


def add_sofa(bm, cx, cy, z0, length, facing, m_uphol, m_pillow, m_wood):
    """Plush tufted rolled-arm sofa with turned wooden feet and throw pillows."""
    hl = 0.5 * length
    # Turned feet
    for sx in (-hl + 0.12, hl - 0.12):
        for sy in (-0.34, 0.34):
            rx, ry = _rot(sx, sy, facing)
            bm_cyl(bm, cx + rx, cy + ry, z0, z0 + 0.12, 0.032, 0.024, 8, m_wood)
    # Seat deck + plump cushions
    _rbox(bm, cx, cy, z0, -hl, hl, -0.42, 0.42, 0.12, 0.32, facing, m_uphol)
    n_c = 3 if length >= 2.0 else 2
    cw = (length - 0.28) / n_c
    for k in range(n_c):
        x0 = -hl + 0.14 + k * cw + 0.015
        x1 = x0 + cw - 0.03
        _rbox(bm, cx, cy, z0, x0, x1, -0.34, 0.41, 0.32, 0.45, facing, m_uphol)
    # Backrest + rolled armrests
    _rbox(bm, cx, cy, z0, -hl, hl, -0.44, -0.24, 0.32, 0.86, facing, m_uphol)
    for ax0, ax1 in [(-hl, -hl + 0.18), (hl - 0.18, hl)]:
        _rbox(bm, cx, cy, z0, ax0, ax1, -0.42, 0.38, 0.32, 0.62, facing, m_uphol)
        # Cylindrical rolled arm cap
        rx, ry = _rot(0.5 * (ax0 + ax1), 0.0, facing)
        _rbox(bm, cx, cy, z0, ax0 + 0.01, ax1 - 0.01, -0.40, 0.36, 0.62, 0.68, facing, m_uphol)
    # Throw pillows tucked in corners
    for px in (-hl + 0.30, hl - 0.30):
        _rbox(bm, cx, cy, z0, px - 0.14, px + 0.14, -0.23, -0.09, 0.45, 0.74, facing, m_pillow)


def add_armchair(bm, cx, cy, z0, facing, m_uphol, m_wood, m_pillow):
    """Club armchair w/ rolled arms, turned feet & accent pillow."""
    add_sofa(bm, cx, cy, z0, 0.94, facing, m_uphol, m_pillow, m_wood)


def add_slatted_chair(bm, cx, cy, z0, facing, m_wood, m_seat):
    """Articulated slatted-back collegiate dining/study chair (ZERO solid slab backs!)."""
    for sx in (-0.19, 0.19):
        for sy in (-0.19, 0.19):
            _rbox(bm, cx, cy, z0, sx - 0.022, sx + 0.022, sy - 0.022, sy + 0.022, 0.0, 0.44, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.22, 0.22, -0.21, 0.21, 0.43, 0.47, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.19, 0.19, -0.18, 0.19, 0.47, 0.50, facing, m_seat)
    # Open slatted back: twin stiles + top crest rail + 3 vertical spindles
    for sx in (-0.19, 0.19):
        _rbox(bm, cx, cy, z0, sx - 0.022, sx + 0.022, -0.21, -0.17, 0.47, 0.93, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.21, 0.21, -0.21, -0.17, 0.87, 0.94, facing, m_wood)
    for sp in (-0.10, 0.0, 0.10):
        _rbox(bm, cx, cy, z0, sp - 0.014, sp + 0.014, -0.205, -0.175, 0.48, 0.87, facing, m_wood)


def add_table(bm, cx, cy, z0, wx, wy, h, m_top, m_leg):
    bm_box(bm, cx - 0.5 * wx, cx + 0.5 * wx, cy - 0.5 * wy, cy + 0.5 * wy, z0 + h - 0.055, z0 + h, m_top)
    bm_box(bm, cx - 0.5 * wx + 0.06, cx + 0.5 * wx - 0.06, cy - 0.5 * wy + 0.06, cy + 0.5 * wy - 0.06,
           z0 + h - 0.13, z0 + h - 0.055, m_leg)
    for sx in (-0.5 * wx + 0.08, 0.5 * wx - 0.08):
        for sy in (-0.5 * wy + 0.08, 0.5 * wy - 0.08):
            bm_box(bm, cx + sx - 0.035, cx + sx + 0.035, cy + sy - 0.035, cy + sy + 0.035, z0, z0 + h - 0.055, m_leg)


def add_candelabra(bm, cx, cy, z0, m_brass, m_linen, m_glow):
    """3-arm branched brass candelabra w/ ivory taper candles & glowing flames (for Dining Hall!)."""
    bm_cyl(bm, cx, cy, z0, z0 + 0.03, 0.085, 0.065, 12, m_brass)
    bm_cyl(bm, cx, cy, z0 + 0.03, z0 + 0.24, 0.016, 0.014, 8, m_brass)
    bm_box(bm, cx - 0.14, cx + 0.14, cy - 0.012, cy + 0.012, z0 + 0.22, z0 + 0.24, m_brass)
    for dx, ch in [(-0.13, 0.14), (0.0, 0.18), (0.13, 0.14)]:
        bm_cyl(bm, cx + dx, cy, z0 + 0.24, z0 + 0.24 + ch, 0.012, 0.011, 8, m_linen)
        bm_cyl(bm, cx + dx, cy, z0 + 0.24 + ch, z0 + 0.275 + ch, 0.010, 0.002, 6, m_glow)


def add_billiards_table(bm, cx, cy, z0, m_wood, m_felt, m_brass, m_linen):
    """Custom Garnet-Felt Fraternity Billiards / Pool Table w/ mahogany rails, pockets & balls!"""
    hx, hy = 1.28, 0.72
    # 4 heavy turned mahogany legs
    for sx in (-hx + 0.18, hx - 0.18):
        for sy in (-hy + 0.16, hy - 0.16):
            bm_cyl(bm, cx + sx, cy + sy, z0, z0 + 0.66, 0.085, 0.068, 12, m_wood)
    # Apron & Garnet felt slate bed
    bm_box(bm, cx - hx, cx + hx, cy - hy, cy + hy, z0 + 0.64, z0 + 0.78, m_wood)
    bm_box(bm, cx - hx + 0.10, cx + hx - 0.10, cy - hy + 0.10, cy + hy - 0.10, z0 + 0.78, z0 + 0.805, m_felt)
    # Raised mahogany cushion rails around perimeter
    bm_box(bm, cx - hx, cx + hx, cy - hy, cy - hy + 0.10, z0 + 0.78, z0 + 0.84, m_wood)
    bm_box(bm, cx - hx, cx + hx, cy + hy - 0.10, cy + hy, z0 + 0.78, z0 + 0.84, m_wood)
    bm_box(bm, cx - hx, cx - hx + 0.10, cy - hy, cy + hy, z0 + 0.78, z0 + 0.84, m_wood)
    bm_box(bm, cx + hx - 0.10, cx + hx, cy - hy, cy + hy, z0 + 0.78, z0 + 0.84, m_wood)
    # 6 brass corner & side pockets
    for px in (-hx + 0.06, 0.0, hx - 0.06):
        for py in (-hy + 0.06, hy - 0.06):
            bm_cyl(bm, cx + px, cy + py, z0 + 0.80, z0 + 0.845, 0.055, 0.055, 10, m_brass)
    # Rack of billiard balls + cue stick resting on rail!
    for bx, by, bm_i in [(-0.48, 0.0, m_linen), (0.35, 0.0, m_brass), (0.43, -0.05, m_wood),
                         (0.43, 0.05, m_linen), (0.51, -0.09, m_brass), (0.51, 0.0, m_wood), (0.51, 0.09, m_linen)]:
        bm_cyl(bm, cx + bx, cy + by, z0 + 0.805, z0 + 0.855, 0.028, 0.028, 8, bm_i)
    bm_box(bm, cx - 1.12, cx + 0.18, cy - hy + 0.03, cy - hy + 0.055, z0 + 0.84, z0 + 0.865, m_linen)


def add_fireplace(bm, cx, cy, z0, facing, m_lime, m_iron, m_fire, m_brass, m_log):
    """Carved Indiana limestone Georgian fireplace w/ crossed charred logs, iron grate, brass andirons & embers."""
    _rbox(bm, cx, cy, z0, -1.18, 1.18, -0.02, 0.62, 0.0, 0.08, facing, m_lime)
    _rbox(bm, cx, cy, z0, -1.08, -0.58, -0.02, 0.44, 0.08, 1.32, facing, m_lime)
    _rbox(bm, cx, cy, z0, 0.58, 1.08, -0.02, 0.44, 0.08, 1.32, facing, m_lime)
    _rbox(bm, cx, cy, z0, -1.08, 1.08, -0.02, 0.44, 0.98, 1.32, facing, m_lime)
    _rbox(bm, cx, cy, z0, -1.24, 1.24, -0.02, 0.52, 1.32, 1.44, facing, m_lime)
    # Dark cast-iron firebox back & hearth grate
    _rbox(bm, cx, cy, z0, -0.58, 0.58, -0.02, 0.08, 0.08, 0.98, facing, m_iron)
    for gx in (-0.36, -0.18, 0.0, 0.18, 0.36):
        _rbox(bm, cx, cy, z0, gx - 0.02, gx + 0.02, 0.10, 0.34, 0.14, 0.22, facing, m_iron)
    # Glowing ember bed + crossed charred logs
    _rbox(bm, cx, cy, z0, -0.34, 0.34, 0.12, 0.32, 0.12, 0.20, facing, m_fire)
    _rbox(bm, cx, cy, z0, -0.38, 0.38, 0.15, 0.27, 0.20, 0.31, facing, m_log)
    _rbox(bm, cx, cy, z0, -0.26, 0.26, 0.18, 0.30, 0.31, 0.40, facing, m_log)
    # Twin brass andirons
    for ax in (-0.44, 0.44):
        rx, ry = _rot(ax, 0.36, facing)
        bm_cyl(bm, cx + rx, cy + ry, z0 + 0.08, z0 + 0.46, 0.024, 0.018, 8, m_brass)
        bm_cyl(bm, cx + rx, cy + ry, z0 + 0.46, z0 + 0.56, 0.048, 0.048, 10, m_brass)


def add_bookshelf(bm, cx, cy, z0, width, facing, m_wood, book_mis):
    """Stocked collegiate bookcase with varied vertical books & horizontal stacks."""
    hw = 0.5 * width
    _rbox(bm, cx, cy, z0, -hw, hw, -0.18, 0.18, 0.0, 0.09, facing, m_wood)
    _rbox(bm, cx, cy, z0, -hw, -hw + 0.05, -0.18, 0.18, 0.0, 2.15, facing, m_wood)
    _rbox(bm, cx, cy, z0, hw - 0.05, hw, -0.18, 0.18, 0.0, 2.15, facing, m_wood)
    _rbox(bm, cx, cy, z0, -hw, hw, -0.18, -0.14, 0.0, 2.15, facing, m_wood)
    _rbox(bm, cx, cy, z0, -hw - 0.03, hw + 0.03, -0.18, 0.21, 2.12, 2.20, facing, m_wood)
    for k, sz in enumerate([0.42, 0.78, 1.14, 1.50, 1.84]):
        _rbox(bm, cx, cy, z0, -hw + 0.04, hw - 0.04, -0.15, 0.17, sz - 0.03, sz, facing, m_wood)
        # Stock varied leather books along shelf
        x = -hw + 0.08
        idx = k * 7
        while x < hw - 0.14:
            bw = 0.045 + ((idx * 17) % 3) * 0.018
            bh = 0.20 + ((idx * 13) % 4) * 0.025
            _rbox(bm, cx, cy, z0, x, x + bw - 0.005, -0.12, 0.12, sz, sz + bh, facing, book_mis[idx % len(book_mis)])
            x += bw + 0.006
            idx += 1


def add_bed(bm, cx, cy, z0, facing, m_wood, m_linen, m_quilt, m_pillow):
    """Brother twin XL dorm bed with paneled oak headboard, footboard, crisp mattress, folded comforter & pillow."""
    _rbox(bm, cx, cy, z0, -0.52, 0.52, -1.04, -0.96, 0.0, 1.08, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.52, 0.52, 0.96, 1.04, 0.0, 0.64, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.50, 0.50, -0.98, 0.98, 0.24, 0.36, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.47, 0.47, -0.95, 0.95, 0.36, 0.56, facing, m_linen)
    _rbox(bm, cx, cy, z0, -0.49, 0.49, -0.25, 0.97, 0.52, 0.60, facing, m_quilt)
    _rbox(bm, cx, cy, z0, -0.36, 0.36, -0.88, -0.52, 0.56, 0.69, facing, m_pillow)


def add_study_desk(bm, cx, cy, z0, facing, m_wood, m_metal, m_lap, m_seat, uv_layer):
    """3-drawer pedestal brother study desk + open laptop + slatted study chair."""
    _rbox(bm, cx, cy, z0, -0.62, 0.62, -0.32, 0.32, 0.72, 0.76, facing, m_wood)
    _rbox(bm, cx, cy, z0, 0.24, 0.60, -0.30, 0.30, 0.0, 0.72, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.60, -0.54, -0.30, 0.30, 0.0, 0.72, facing, m_wood)
    # Open laptop on desk
    _rbox(bm, cx, cy, z0, -0.24, 0.14, -0.10, 0.14, 0.76, 0.775, facing, m_metal)
    _rbox(bm, cx, cy, z0, -0.24, 0.14, -0.14, -0.10, 0.775, 1.02, facing, m_metal)
    # Glowing UV screen quad facing user (+Y local)
    p0 = _rot(-0.22, -0.095, facing); p1 = _rot(0.12, -0.095, facing)
    bm_uv_quad(bm, (cx + p0[0], cy + p0[1], z0 + 0.79), (cx + p1[0], cy + p1[1], z0 + 0.79),
               (cx + p1[0], cy + p1[1], z0 + 1.00), (cx + p0[0], cy + p0[1], z0 + 1.00), m_lap, uv_layer)
    # Slatted study chair neatly tucked at desk
    chx, chy = _rot(-0.12, 0.56, facing)
    opp = {"N": "S", "S": "N", "E": "W", "W": "E"}[facing]
    add_slatted_chair(bm, cx + chx, cy + chy, z0, opp, m_wood, m_seat)


def add_wardrobe(bm, cx, cy, z0, facing, m_wood, m_brass):
    """Articulated brother wardrobe w/ toe-kick, twin raised-panel doors, crown & brass pulls."""
    _rbox(bm, cx, cy, z0, -0.46, 0.46, -0.26, 0.26, 0.0, 0.08, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.48, 0.48, -0.28, 0.28, 0.08, 1.92, facing, m_wood)
    _rbox(bm, cx, cy, z0, -0.51, 0.51, -0.30, 0.31, 1.92, 1.99, facing, m_wood)
    for dx in (-0.22, 0.22):
        _rbox(bm, cx, cy, z0, dx - 0.18, dx + 0.18, 0.28, 0.305, 0.14, 1.86, facing, m_wood)
        _rbox(bm, cx, cy, z0, dx + (0.14 if dx < 0 else -0.14) - 0.012, dx + (0.14 if dx < 0 else -0.14) + 0.012,
              0.305, 0.335, 0.96, 1.12, facing, m_brass)


def add_toilet_fixture(bm, cx, cy, z0, facing, m_porc, m_chrome):
    """Sculpted porcelain commercial toilet w/ chrome Sloan flushometer & ADA grab bar."""
    bm_cyl(bm, cx, cy, z0, z0 + 0.34, 0.14, 0.18, 12, m_porc)
    bm_cyl(bm, cx, cy, z0 + 0.34, z0 + 0.43, 0.19, 0.20, 14, m_porc)
    rx, ry = _rot(0.0, -0.26, facing)
    bm_cyl(bm, cx + rx, cy + ry, z0 + 0.42, z0 + 0.88, 0.025, 0.025, 8, m_chrome)
    _rbox(bm, cx, cy, z0, -0.14, 0.14, -0.34, -0.22, 0.72, 0.82, facing, m_chrome)
    # Horizontal stainless ADA grab bar on back wall
    _rbox(bm, cx, cy, z0, -0.48, 0.48, -0.38, -0.32, 0.86, 0.90, facing, m_chrome)


def add_hollow_sink_vanity(bm, x0, x1, y0, y1, z0, basin_ys, facing, m_cab, m_marble, m_porc, m_chrome, m_mirror):
    """Articulated marble vanity with recessed hollow porcelain basins, gooseneck chrome faucets, mirrors & soap pumps."""
    bm_box(bm, x0, x1, y0, y1, z0, z0 + 0.82, m_cab)
    bm_box(bm, x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z0 + 0.82, z0 + 0.88, m_marble)
    cx = 0.5 * (x0 + x1)
    back_x = x1 - 0.05 if facing == "W" else x0 + 0.05
    mir_x0, mir_x1 = (x1 - 0.03, x1 + 0.01) if facing == "W" else (x0 - 0.01, x0 + 0.03)
    bm_box(bm, mir_x0, mir_x1, y0 + 0.08, y1 - 0.08, z0 + 1.06, z0 + 2.02, m_mirror)
    for by in basin_ys:
        # Hollow rim basin + dark drain dot + curved chrome faucet
        bm_cyl(bm, cx, by, z0 + 0.87, z0 + 0.90, 0.21, 0.21, 14, m_porc)
        bm_cyl(bm, cx, by, z0 + 0.895, z0 + 0.904, 0.028, 0.028, 8, m_chrome)
        bm_cyl(bm, back_x, by, z0 + 0.88, z0 + 1.04, 0.018, 0.015, 8, m_chrome)
        fx0, fx1 = (cx, back_x) if facing == "W" else (back_x, cx)
        bm_box(bm, fx0, fx1, by - 0.015, by + 0.015, z0 + 1.02, z0 + 1.05, m_chrome)


def add_chandelier(bm, cx, cy, z_ceil, m_brass, m_glow, arms=6):
    """Classic brass Georgian fraternity chandelier with candle-style glowing glass shades."""
    bm_cyl(bm, cx, cy, z_ceil - 0.58, z_ceil, 0.024, 0.024, 8, m_brass)
    bm_cyl(bm, cx, cy, z_ceil - 0.64, z_ceil - 0.52, 0.09, 0.07, 12, m_brass)
    for i in range(arms):
        ang = 2 * math.pi * i / arms
        ax, ay = cx + math.cos(ang) * 0.42, cy + math.sin(ang) * 0.42
        bm_box(bm, min(cx, ax) - 0.015, max(cx, ax) + 0.015, min(cy, ay) - 0.015, max(cy, ay) + 0.015,
               z_ceil - 0.60, z_ceil - 0.57, m_brass)
        bm_cyl(bm, ax, ay, z_ceil - 0.57, z_ceil - 0.40, 0.055, 0.072, 10, m_glow)


def add_ceiling_drum(bm, cx, cy, z_ceil, m_brass, m_glow, r=0.20):
    bm_cyl(bm, cx, cy, z_ceil - 0.05, z_ceil, r + 0.02, r + 0.02, 16, m_brass)
    bm_cyl(bm, cx, cy, z_ceil - 0.13, z_ceil - 0.04, r, r * 0.96, 16, m_glow)
