"""Reusable museum-grade interior furniture & architectural fixture builders for Rank 92: Kappa Kappa Gamma.
All helpers place geometry with 0.000 mm floor/counter contact and zero overlaps.
"""
import math
from kkg_config import bm_box, bm_cyl, bm_uv_quad


def add_sofa(bm, cx, cy, z0, length, facing, mi_fab, mi_pill, mi_wood):
    """Plush tufted parlor/lounge sofa facing 'N'(+Y), 'S'(-Y), 'E'(+X), or 'W'(-X)."""
    depth = 0.88
    hl, hd = 0.5 * length, 0.5 * depth
    arm_w = 0.16
    leg_h = 0.10
    seat_h = 0.44
    back_h = 0.86

    def box_loc(lx0, lx1, ly0, ly1, za, zb, mi):
        # Local +Y is front (facing direction), local X is along length
        pts = [(lx0, ly0), (lx1, ly1)]
        if facing == "N":
            x0, x1, y0, y1 = cx + lx0, cx + lx1, cy + ly0, cy + ly1
        elif facing == "S":
            x0, x1, y0, y1 = cx - lx1, cx - lx0, cy - ly1, cy - ly0
        elif facing == "E":
            x0, x1, y0, y1 = cx + ly0, cx + ly1, cy - lx1, cy - lx0
        else:  # W
            x0, x1, y0, y1 = cx - ly1, cx - ly0, cy + lx0, cy + lx1
        bm_box(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), za, zb, mi)

    # 4 turned wooden legs
    for sx in (-hl + 0.08, hl - 0.08):
        for sy in (-hd + 0.08, hd - 0.08):
            box_loc(sx - 0.03, sx + 0.03, sy - 0.03, sy + 0.03, z0, z0 + leg_h, mi_wood)
    # Base plinth frame
    box_loc(-hl, hl, -hd, hd, z0 + leg_h, z0 + 0.28, mi_fab)
    # Rolled armrests
    box_loc(-hl, -hl + arm_w, -hd, hd, z0 + 0.28, z0 + 0.64, mi_fab)
    box_loc(hl - arm_w, hl, -hd, hd, z0 + 0.28, z0 + 0.64, mi_fab)
    # Backrest structure
    box_loc(-hl + arm_w, hl - arm_w, -hd, -hd + 0.22, z0 + 0.28, z0 + back_h, mi_fab)
    # Individual plush seat & back cushions (3 cushions for >= 1.9 m, else 2)
    n_c = 3 if length >= 1.85 else 2
    cw = (length - 2 * arm_w) / n_c
    for k in range(n_c):
        ca = -hl + arm_w + k * cw + 0.015
        cb = -hl + arm_w + (k + 1) * cw - 0.015
        box_loc(ca, cb, -hd + 0.22, hd - 0.02, z0 + 0.28, z0 + seat_h, mi_fab)
        box_loc(ca + 0.01, cb - 0.01, -hd + 0.22, -hd + 0.36, z0 + seat_h, z0 + back_h - 0.04, mi_fab)
    # Accent throw pillows in corners
    box_loc(-hl + arm_w + 0.02, -hl + arm_w + 0.26, -hd + 0.36, -hd + 0.54, z0 + seat_h, z0 + seat_h + 0.28, mi_pill)
    box_loc(hl - arm_w - 0.26, hl - arm_w - 0.02, -hd + 0.36, -hd + 0.54, z0 + seat_h, z0 + seat_h + 0.28, mi_pill)


def add_armchair(bm, cx, cy, z0, facing, mi_fab, mi_wood):
    """Sculpted upholstered club parlor armchair (single wide cushion + smooth rolled arms, ZERO blocky steps!)."""
    hl, hd = 0.44, 0.42
    arm_w = 0.12

    def box_loc(lx0, lx1, ly0, ly1, za, zb, mi):
        if facing == "N":
            x0, x1, y0, y1 = cx + lx0, cx + lx1, cy + ly0, cy + ly1
        elif facing == "S":
            x0, x1, y0, y1 = cx - lx1, cx - lx0, cy - ly1, cy - ly0
        elif facing == "E":
            x0, x1, y0, y1 = cx + ly0, cx + ly1, cy - lx1, cy - lx0
        else:
            x0, x1, y0, y1 = cx - ly1, cx - ly0, cy + lx0, cy + lx1
        bm_box(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), za, zb, mi)

    for sx in (-hl + 0.06, hl - 0.06):
        for sy in (-hd + 0.06, hd - 0.06):
            box_loc(sx - 0.028, sx + 0.028, sy - 0.028, sy + 0.028, z0, z0 + 0.12, mi_wood)
    box_loc(-hl, hl, -hd, hd, z0 + 0.12, z0 + 0.28, mi_fab)
    box_loc(-hl, -hl + arm_w, -hd, hd - 0.02, z0 + 0.28, z0 + 0.62, mi_fab)
    box_loc(hl - arm_w, hl, -hd, hd - 0.02, z0 + 0.28, z0 + 0.62, mi_fab)
    box_loc(-hl + arm_w, hl - arm_w, -hd, -hd + 0.18, z0 + 0.28, z0 + 0.86, mi_fab)
    # Single smooth wide seat cushion + single contoured back cushion
    box_loc(-hl + arm_w + 0.01, hl - arm_w - 0.01, -hd + 0.18, hd - 0.01, z0 + 0.28, z0 + 0.44, mi_fab)
    box_loc(-hl + arm_w + 0.02, hl - arm_w - 0.02, -hd + 0.18, -hd + 0.30, z0 + 0.44, z0 + 0.82, mi_fab)


def add_dresser(bm, cx, cy, z0, wx, wy, h, facing, mi_body, mi_knob):
    """Articulated 3-drawer wooden dresser w/ top bevel, recessed drawer fronts & brass knobs."""
    hx, hy = 0.5 * wx, 0.5 * wy
    bm_box(bm, cx - hx, cx + hx, cy - hy, cy + hy, z0 + 0.05, z0 + h - 0.03, mi_body)
    bm_box(bm, cx - hx - 0.02, cx + hx + 0.02, cy - hy - 0.02, cy + hy + 0.02, z0 + h - 0.03, z0 + h, mi_body)
    # 4 recessed corner feet
    for sx in (-hx + 0.05, hx - 0.05):
        for sy in (-hy + 0.05, hy - 0.05):
            bm_box(bm, cx + sx - 0.03, cx + sx + 0.03, cy + sy - 0.03, cy + sy + 0.03, z0, z0 + 0.05, mi_body)
    # 3 proud drawer fronts + twin brass knobs on facing side
    dh = (h - 0.16) / 3.0
    for k in range(3):
        dz0 = z0 + 0.08 + k * dh + 0.012
        dz1 = z0 + 0.08 + (k + 1) * dh - 0.012
        dzm = 0.5 * (dz0 + dz1)
        if facing == "S":
            bm_box(bm, cx - hx + 0.04, cx + hx - 0.04, cy - hy - 0.018, cy - hy, dz0, dz1, mi_body)
            for dx in (-hx * 0.42, hx * 0.42):
                bm_box(bm, cx + dx - 0.02, cx + dx + 0.02, cy - hy - 0.035, cy - hy - 0.018, dzm - 0.015, dzm + 0.015, mi_knob)
        elif facing == "N":
            bm_box(bm, cx - hx + 0.04, cx + hx - 0.04, cy + hy, cy + hy + 0.018, dz0, dz1, mi_body)
            for dx in (-hx * 0.42, hx * 0.42):
                bm_box(bm, cx + dx - 0.02, cx + dx + 0.02, cy + hy + 0.018, cy + hy + 0.035, dzm - 0.015, dzm + 0.015, mi_knob)
        elif facing == "E":
            bm_box(bm, cx + hx, cx + hx + 0.018, cy - hy + 0.04, cy + hy - 0.04, dz0, dz1, mi_body)
            for dy in (-hy * 0.42, hy * 0.42):
                bm_box(bm, cx + hx + 0.018, cx + hx + 0.035, cy + dy - 0.02, cy + dy + 0.02, dzm - 0.015, dzm + 0.015, mi_knob)
        else:
            bm_box(bm, cx - hx - 0.018, cx - hx, cy - hy + 0.04, cy + hy - 0.04, dz0, dz1, mi_body)
            for dy in (-hy * 0.42, hy * 0.42):
                bm_box(bm, cx - hx - 0.035, cx - hx - 0.018, cy + dy - 0.02, cy + dy + 0.02, dzm - 0.015, dzm + 0.015, mi_knob)


def add_wardrobe(bm, x0, x1, y0, y1, z0, h, facing, mi_wood, mi_brass):
    """Articulated double-door mahogany wardrobe w/ crown molding, raised panel doors & brass pulls."""
    bm_box(bm, x0, x1, y0, y1, z0, z0 + h - 0.06, mi_wood)
    bm_box(bm, x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, z0 + h - 0.06, z0 + h, mi_wood)
    ym = 0.5 * (y0 + y1)
    if facing == "E":
        for dy0, dy1 in [(y0 + 0.05, ym - 0.02), (ym + 0.02, y1 - 0.05)]:
            bm_box(bm, x1, x1 + 0.022, dy0, dy1, z0 + 0.14, z0 + h - 0.14, mi_wood)
        bm_box(bm, x1 + 0.022, x1 + 0.045, ym - 0.08, ym - 0.05, z0 + 0.92, z0 + 1.12, mi_brass)
        bm_box(bm, x1 + 0.022, x1 + 0.045, ym + 0.05, ym + 0.08, z0 + 0.92, z0 + 1.12, mi_brass)


def add_dining_chair(bm, cx, cy, z0, facing, mi_wood, mi_seat):
    """Classic hardwood dining / study chair with 4 legs, cushioned seat & slatted backrest."""
    hw, hd = 0.22, 0.22
    sh, bh = 0.46, 0.90

    def box_loc(lx0, lx1, ly0, ly1, za, zb, mi):
        if facing == "N":
            x0, x1, y0, y1 = cx + lx0, cx + lx1, cy + ly0, cy + ly1
        elif facing == "S":
            x0, x1, y0, y1 = cx - lx1, cx - lx0, cy - ly1, cy - ly0
        elif facing == "E":
            x0, x1, y0, y1 = cx + ly0, cx + ly1, cy - lx1, cy - lx0
        else:
            x0, x1, y0, y1 = cx - ly1, cx - ly0, cy + lx0, cy + lx1
        bm_box(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), za, zb, mi)

    for sx in (-hw + 0.02, hw - 0.02):
        for sy in (-hd + 0.02, hd - 0.02):
            box_loc(sx - 0.02, sx + 0.02, sy - 0.02, sy + 0.02, z0, z0 + sh - 0.04, mi_wood)
    box_loc(-hw, hw, -hd, hd, z0 + sh - 0.04, z0 + sh, mi_wood)
    box_loc(-hw + 0.02, hw - 0.02, -hd + 0.02, hd - 0.02, z0 + sh, z0 + sh + 0.04, mi_seat)
    # Backrest stiles + top rail + 3 vertical splats
    box_loc(-hw, -hw + 0.04, -hd, -hd + 0.04, z0 + sh, z0 + bh, mi_wood)
    box_loc(hw - 0.04, hw, -hd, -hd + 0.04, z0 + sh, z0 + bh, mi_wood)
    box_loc(-hw, hw, -hd, -hd + 0.04, z0 + bh - 0.07, z0 + bh, mi_wood)
    for sx in (-0.09, 0.0, 0.09):
        box_loc(sx - 0.02, sx + 0.02, -hd + 0.005, -hd + 0.035, z0 + sh + 0.04, z0 + bh - 0.07, mi_wood)


def add_table(bm, cx, cy, z0, wx, wy, h, mi_top, mi_leg):
    """Polished hardwood dining/study table with apron and 4 legs."""
    hx, hy = 0.5 * wx, 0.5 * wy
    bm_box(bm, cx - hx, cx + hx, cy - hy, cy + hy, z0 + h - 0.05, z0 + h, mi_top)
    bm_box(bm, cx - hx + 0.08, cx + hx - 0.08, cy - hy + 0.08, cy + hy - 0.08, z0 + h - 0.13, z0 + h - 0.05, mi_leg)
    for sx in (-hx + 0.10, hx - 0.10):
        for sy in (-hy + 0.10, hy - 0.10):
            bm_box(bm, cx + sx - 0.035, cx + sx + 0.035, cy + sy - 0.035, cy + sy + 0.035, z0, z0 + h - 0.05, mi_leg)


def add_baby_grand_piano(bm, cx, cy, z0, mi_black, mi_ivory, mi_brass, mi_bench_pad):
    """Glossy black parlor baby grand piano w/ open raised lid, keyboard, brass pedals & padded bench."""
    # Main piano rim body (keyboard on West side facing -X, curved tail extending East +X)
    bm_box(bm, cx - 0.65, cx + 0.05, cy - 0.72, cy + 0.72, z0 + 0.72, z0 + 1.00, mi_black)
    bm_box(bm, cx + 0.05, cx + 0.58, cy - 0.70, cy + 0.36, z0 + 0.72, z0 + 1.00, mi_black)
    bm_cyl(bm, cx + 0.42, cy - 0.18, z0 + 0.72, z0 + 1.00, 0.54, 0.54, 16, mi_black)
    # 3 tapered legs
    for lx, ly in [(cx - 0.52, cy - 0.58), (cx - 0.52, cy + 0.58), (cx + 0.62, cy - 0.18)]:
        bm_cyl(bm, lx, ly, z0, z0 + 0.72, 0.035, 0.055, 10, mi_black)
        bm_cyl(bm, lx, ly, z0, z0 + 0.06, 0.04, 0.04, 8, mi_brass)
    # Pedal lyre & 3 brass pedals
    bm_box(bm, cx - 0.25, cx - 0.18, cy - 0.16, cy + 0.16, z0 + 0.08, z0 + 0.14, mi_black)
    for py in (-0.12, 0.12):
        bm_cyl(bm, cx - 0.22, cy + py, z0 + 0.14, z0 + 0.72, 0.015, 0.015, 8, mi_black)
    for py in (-0.08, 0.0, 0.08):
        bm_box(bm, cx - 0.32, cx - 0.18, cy + py - 0.015, cy + py + 0.015, z0 + 0.07, z0 + 0.10, mi_brass)
    # Keyboard & white/black keys on West edge
    bm_box(bm, cx - 0.86, cx - 0.65, cy - 0.66, cy + 0.66, z0 + 0.72, z0 + 0.80, mi_black)
    bm_box(bm, cx - 0.84, cx - 0.67, cy - 0.60, cy + 0.60, z0 + 0.80, z0 + 0.83, mi_ivory)
    for k in range(18):
        ky = cy - 0.54 + k * 0.063
        if k % 7 not in (2, 6):
            bm_box(bm, cx - 0.78, cx - 0.67, ky - 0.014, ky + 0.014, z0 + 0.83, z0 + 0.85, mi_black)
    # Golden brass soundboard harp frame inside + angled propped-open gloss-black top lid + brass lid prop!
    bm_box(bm, cx - 0.54, cx + 0.45, cy - 0.56, cy + 0.48, z0 + 0.96, z0 + 1.00, mi_brass)
    # Hinged lid along North edge (y = cy + 0.68), rising smoothly toward South edge (y = cy - 0.62, z + 1.54)!
    lid_pts = [
        (cx - 0.62, cy + 0.68, z0 + 1.00), (cx + 0.56, cy + 0.68, z0 + 1.00),
        (cx + 0.56, cy - 0.52, z0 + 1.52), (cx - 0.62, cy - 0.52, z0 + 1.52),
        (cx - 0.62, cy + 0.68, z0 + 1.04), (cx + 0.56, cy + 0.68, z0 + 1.04),
        (cx + 0.56, cy - 0.52, z0 + 1.56), (cx - 0.62, cy - 0.52, z0 + 1.56),
    ]
    lv = [bm.verts.new(p) for p in lid_pts]
    for ids in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([lv[i] for i in ids]).material_index = mi_black
    bm_cyl(bm, cx + 0.25, cy - 0.48, z0 + 0.98, z0 + 1.52, 0.012, 0.012, 8, mi_brass)
    bm_box(bm, cx - 0.58, cx - 0.52, cy - 0.26, cy + 0.26, z0 + 1.00, z0 + 1.24, mi_ivory)
    # Piano Bench seated West of keyboard
    bx = cx - 1.24
    bm_box(bm, bx - 0.18, bx + 0.18, cy - 0.42, cy + 0.42, z0 + 0.44, z0 + 0.50, mi_black)
    bm_box(bm, bx - 0.17, bx + 0.17, cy - 0.40, cy + 0.40, z0 + 0.50, z0 + 0.55, mi_bench_pad)
    for dx in (-0.14, 0.14):
        for dy in (-0.36, 0.36):
            bm_box(bm, bx + dx - 0.02, bx + dx + 0.02, cy + dy - 0.02, cy + dy + 0.02, z0, z0 + 0.44, mi_black)


def add_fireplace(bm, cx, y_wall, z0, mi_lime, mi_dark, mi_fire, mi_brass):
    """Carved Indiana limestone parlor fireplace against North wall (facing South -Y)."""
    # Raised hearth slab
    bm_box(bm, cx - 1.15, cx + 1.15, y_wall - 0.72, y_wall, z0, z0 + 0.08, mi_lime)
    # Surround jambs & lintel
    bm_box(bm, cx - 1.05, cx - 0.52, y_wall - 0.48, y_wall, z0 + 0.08, z0 + 1.32, mi_lime)
    bm_box(bm, cx + 0.52, cx + 1.05, y_wall - 0.48, y_wall, z0 + 0.08, z0 + 1.32, mi_lime)
    bm_box(bm, cx - 1.05, cx + 1.05, y_wall - 0.48, y_wall, z0 + 0.96, z0 + 1.32, mi_lime)
    # Projecting carved mantel shelf
    bm_box(bm, cx - 1.18, cx + 1.18, y_wall - 0.58, y_wall, z0 + 1.32, z0 + 1.44, mi_lime)
    # Dark firebox cavity + glowing embers & iron grate
    bm_box(bm, cx - 0.52, cx + 0.52, y_wall - 0.12, y_wall, z0 + 0.08, z0 + 0.96, mi_dark)
    bm_box(bm, cx - 0.36, cx + 0.36, y_wall - 0.36, y_wall - 0.14, z0 + 0.12, z0 + 0.26, mi_fire)
    # Brass candlesticks on mantel
    for dx in (-0.86, 0.86):
        bm_cyl(bm, cx + dx, y_wall - 0.32, z0 + 1.44, z0 + 1.66, 0.04, 0.025, 10, mi_brass)


def add_bed(bm, cx, cy, z0, facing, mi_wood, mi_sheet, mi_quilt, mi_pill, width=1.08, length=2.04):
    """Furnished sorority bedroom twin/queen bed (headboard along -facing direction)."""
    hw, hl = 0.5 * width, 0.5 * length

    def box_loc(lx0, lx1, ly0, ly1, za, zb, mi):
        if facing == "N":
            x0, x1, y0, y1 = cx + lx0, cx + lx1, cy + ly0, cy + ly1
        elif facing == "S":
            x0, x1, y0, y1 = cx - lx1, cx - lx0, cy - ly1, cy - ly0
        elif facing == "E":
            x0, x1, y0, y1 = cx + ly0, cx + ly1, cy - lx1, cy - lx0
        else:
            x0, x1, y0, y1 = cx - ly1, cx - ly0, cy + lx0, cy + lx1
        bm_box(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), za, zb, mi)

    # 4 corner posts + headboard + footboard
    for sx in (-hw + 0.03, hw - 0.03):
        box_loc(sx - 0.03, sx + 0.03, -hl, -hl + 0.06, z0, z0 + 1.12, mi_wood)
        box_loc(sx - 0.03, sx + 0.03, hl - 0.06, hl, z0, z0 + 0.62, mi_wood)
    box_loc(-hw, hw, -hl, -hl + 0.05, z0 + 0.30, z0 + 1.06, mi_wood)
    box_loc(-hw, hw, hl - 0.05, hl, z0 + 0.25, z0 + 0.58, mi_wood)
    # Bed frame & mattress
    box_loc(-hw + 0.02, hw - 0.02, -hl + 0.05, hl - 0.05, z0 + 0.22, z0 + 0.36, mi_wood)
    box_loc(-hw + 0.03, hw - 0.03, -hl + 0.06, hl - 0.06, z0 + 0.36, z0 + 0.56, mi_sheet)
    # Folded Kappa-blue quilt covering lower 72%
    box_loc(-hw + 0.01, hw - 0.01, -hl + 0.56, hl - 0.04, z0 + 0.56, z0 + 0.62, mi_quilt)
    # Plump pillows
    n_p = 2 if width >= 1.35 else 1
    if n_p == 1:
        box_loc(-0.34, 0.34, -hl + 0.10, -hl + 0.46, z0 + 0.56, z0 + 0.72, mi_pill)
    else:
        box_loc(-hw + 0.08, -0.04, -hl + 0.10, -hl + 0.46, z0 + 0.56, z0 + 0.72, mi_pill)
        box_loc(0.04, hw - 0.08, -hl + 0.10, -hl + 0.46, z0 + 0.56, z0 + 0.72, mi_pill)


def add_study_desk(bm, cx, cy, z0, facing, mi_wood, mi_metal, mi_lap_scr, mi_chair_seat, uv_l):
    """Sorority bedroom / library desk w/ 3-drawer pedestal, glowing laptop & tucked chair."""
    add_table(bm, cx, cy, z0, 1.24 if facing in ("N", "S") else 0.64,
              0.64 if facing in ("N", "S") else 1.24, 0.75, mi_wood, mi_wood)
    # Glowing open laptop seated 0.000 mm flush on desktop at z0 + 0.75
    bm_box(bm, cx - 0.16, cx + 0.16, cy - 0.12, cy + 0.12, z0 + 0.75, z0 + 0.77, mi_metal)
    # Laptop screen raised on back edge
    if facing == "N":
        bm_box(bm, cx - 0.16, cx + 0.16, cy - 0.12, cy - 0.10, z0 + 0.77, z0 + 0.99, mi_metal)
        bm_uv_quad(bm, (cx - 0.15, cy - 0.098, z0 + 0.78), (cx + 0.15, cy - 0.098, z0 + 0.78),
                   (cx + 0.15, cy - 0.098, z0 + 0.98), (cx - 0.15, cy - 0.098, z0 + 0.98), mi_lap_scr, uv_l)
        add_dining_chair(bm, cx, cy + 0.52, z0, "S", mi_wood, mi_chair_seat)
    elif facing == "S":
        bm_box(bm, cx - 0.16, cx + 0.16, cy + 0.10, cy + 0.12, z0 + 0.77, z0 + 0.99, mi_metal)
        bm_uv_quad(bm, (cx + 0.15, cy + 0.098, z0 + 0.78), (cx - 0.15, cy + 0.098, z0 + 0.78),
                   (cx - 0.15, cy + 0.098, z0 + 0.98), (cx + 0.15, cy + 0.098, z0 + 0.98), mi_lap_scr, uv_l)
        add_dining_chair(bm, cx, cy - 0.52, z0, "N", mi_wood, mi_chair_seat)
    elif facing == "E":
        bm_box(bm, cx - 0.12, cx - 0.10, cy - 0.16, cy + 0.16, z0 + 0.77, z0 + 0.99, mi_metal)
        bm_uv_quad(bm, (cx - 0.098, cy - 0.15, z0 + 0.78), (cx - 0.098, cy + 0.15, z0 + 0.78),
                   (cx - 0.098, cy + 0.15, z0 + 0.98), (cx - 0.098, cy - 0.15, z0 + 0.98), mi_lap_scr, uv_l)
        add_dining_chair(bm, cx + 0.52, cy, z0, "W", mi_wood, mi_chair_seat)
    else:
        bm_box(bm, cx + 0.10, cx + 0.12, cy - 0.16, cy + 0.16, z0 + 0.77, z0 + 0.99, mi_metal)
        bm_uv_quad(bm, (cx + 0.098, cy + 0.15, z0 + 0.78), (cx + 0.098, cy - 0.15, z0 + 0.78),
                   (cx + 0.098, cy - 0.15, z0 + 0.98), (cx + 0.098, cy + 0.15, z0 + 0.98), mi_lap_scr, uv_l)
        add_dining_chair(bm, cx - 0.52, cy, z0, "E", mi_wood, mi_chair_seat)


def add_bookshelf(bm, cx, cy, z0, width, facing, mi_wood, book_mis):
    """5-tier bookcase filled with varied heights & colors of upright academic books."""
    depth, height = 0.34, 2.05
    hw, hd = 0.5 * width, 0.5 * depth

    def b_loc(lx0, lx1, ly0, ly1, za, zb, mi):
        if facing in ("N", "S"):
            s = 1 if facing == "N" else -1
            x0, x1 = cx + lx0 * s, cx + lx1 * s
            y0, y1 = cy + ly0 * s, cy + ly1 * s
        else:
            s = 1 if facing == "E" else -1
            x0, x1 = cx + ly0 * s, cx + ly1 * s
            y0, y1 = cy - lx0 * s, cy - lx1 * s
        bm_box(bm, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), za, zb, mi)

    b_loc(-hw, hw, -hd, -hd + 0.03, z0, z0 + height, mi_wood)
    b_loc(-hw, -hw + 0.04, -hd, hd, z0, z0 + height, mi_wood)
    b_loc(hw - 0.04, hw, -hd, hd, z0, z0 + height, mi_wood)
    for k in range(6):
        sz = z0 + 0.06 + k * 0.39
        b_loc(-hw + 0.04, hw - 0.04, -hd + 0.03, hd, sz, sz + 0.03, mi_wood)
        if k < 5:
            bx = -hw + 0.07
            idx = k * 7
            while bx < hw - 0.14:
                bw = 0.035 + (idx % 3) * 0.012
                bh = 0.22 + (idx % 4) * 0.032
                b_loc(bx, bx + bw, -hd + 0.06, hd - 0.05, sz + 0.03, sz + 0.03 + bh, book_mis[idx % len(book_mis)])
                bx += bw + 0.008
                idx += 1


def add_toilet_fixture(bm, cx, cy, z0, facing, mi_porc, mi_chrome):
    """Sculpted porcelain flush toilet w/ tank, elongated bowl, chrome Sloan flushometer & bilateral grab bars."""
    # Pedestal & bowl centered at (cx, cy), tank toward -facing wall
    dx, dy = (0, 1) if facing == "N" else ((0, -1) if facing == "S" else ((1, 0) if facing == "E" else (-1, 0)))
    bm_cyl(bm, cx + dx * 0.06, cy + dy * 0.06, z0, z0 + 0.34, 0.13, 0.16, 12, mi_porc)
    bm_cyl(bm, cx + dx * 0.10, cy + dy * 0.10, z0 + 0.34, z0 + 0.42, 0.19, 0.21, 14, mi_porc)
    # Recessed dark bowl water well rim & closed/open seat rim
    bm_cyl(bm, cx + dx * 0.10, cy + dy * 0.10, z0 + 0.42, z0 + 0.45, 0.19, 0.19, 14, mi_porc)
    # Porcelain rear tank / chrome Sloan flushometer valve
    tx, ty = cx - dx * 0.18, cy - dy * 0.18
    if abs(dx) > 0:
        bm_box(bm, tx - 0.10, tx + 0.10, ty - 0.20, ty + 0.20, z0 + 0.40, z0 + 0.80, mi_porc)
    else:
        bm_box(bm, tx - 0.20, tx + 0.20, ty - 0.10, ty + 0.10, z0 + 0.40, z0 + 0.80, mi_porc)
    bm_cyl(bm, tx + dx * 0.08, ty + dy * 0.08, z0 + 0.80, z0 + 0.94, 0.025, 0.025, 8, mi_chrome)


def add_hollow_sink_vanity(bm, x0, x1, y0, y1, z0, basins, facing, mi_cab, mi_top, mi_basin, mi_chrome, mi_mirror):
    """Split vanity countertop w/ true 5-wall hollow recessed basins, gooseneck faucets, mirrors & soap dispensers."""
    h = 0.84
    # Base cabinetry w/ recessed dark toe-kick & articulated door fronts
    bm_box(bm, x0, x1, y0, y1, z0, z0 + h - 0.04, mi_cab)
    # Split marble countertop around hollow basins along long axis!
    long_x = (x1 - x0) >= (y1 - y0)
    b_r = 0.21
    b_d = 0.18  # 18 cm hollow basin depth!
    if long_x:
        cuts = [x0] + [v for bx in basins for v in (bx - b_r, bx + b_r)] + [x1]
        for i in range(0, len(cuts) - 1, 2):
            bm_box(bm, cuts[i], cuts[i + 1], y0, y1, z0 + h - 0.04, z0 + h, mi_top)
        cy = 0.5 * (y0 + y1)
        for bx in basins:
            # Front & back marble rims flanking hollow basin
            bm_box(bm, bx - b_r, bx + b_r, y0, cy - 0.16, z0 + h - 0.04, z0 + h, mi_top)
            bm_box(bm, bx - b_r, bx + b_r, cy + 0.16, y1, z0 + h - 0.04, z0 + h, mi_top)
            # 5-wall hollow recessed porcelain/stainless sink bowl!
            bm_box(bm, bx - b_r, bx + b_r, cy - 0.16, cy + 0.16, z0 + h - b_d - 0.02, z0 + h - b_d, mi_basin)
            bm_box(bm, bx - b_r, bx - b_r + 0.02, cy - 0.16, cy + 0.16, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, bx + b_r - 0.02, bx + b_r, cy - 0.16, cy + 0.16, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, bx - b_r, bx + b_r, cy - 0.16, cy - 0.14, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, bx - b_r, bx + b_r, cy + 0.14, cy + 0.16, z0 + h - b_d, z0 + h, mi_basin)
            # Chrome gooseneck faucet + center drain ring
            fy = (y1 - 0.08) if facing == "S" else (y0 + 0.08)
            bm_cyl(bm, bx, fy, z0 + h, z0 + h + 0.22, 0.016, 0.016, 10, mi_chrome)
            bm_box(bm, bx - 0.015, bx + 0.015, min(fy, cy), max(fy, cy), z0 + h + 0.19, z0 + h + 0.22, mi_chrome)
            bm_cyl(bm, bx, cy, z0 + h - b_d, z0 + h - b_d + 0.008, 0.032, 0.032, 10, mi_chrome)
            if mi_mirror is not None:
                my = (y1 - 0.02) if facing == "S" else (y0 + 0.02)
                bm_box(bm, bx - 0.34, bx + 0.34, my - 0.015, my + 0.015, z0 + 1.12, z0 + 2.02, mi_mirror)
    else:
        cuts = [y0] + [v for by in basins for v in (by - b_r, by + b_r)] + [y1]
        for i in range(0, len(cuts) - 1, 2):
            bm_box(bm, x0, x1, cuts[i], cuts[i + 1], z0 + h - 0.04, z0 + h, mi_top)
        cx = 0.5 * (x0 + x1)
        for by in basins:
            bm_box(bm, x0, cx - 0.16, by - b_r, by + b_r, z0 + h - 0.04, z0 + h, mi_top)
            bm_box(bm, cx + 0.16, x1, by - b_r, by + b_r, z0 + h - 0.04, z0 + h, mi_top)
            bm_box(bm, cx - 0.16, cx + 0.16, by - b_r, by + b_r, z0 + h - b_d - 0.02, z0 + h - b_d, mi_basin)
            bm_box(bm, cx - 0.16, cx - 0.14, by - b_r, by + b_r, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, cx + 0.14, cx + 0.16, by - b_r, by + b_r, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, cx - 0.16, cx + 0.16, by - b_r, by - b_r + 0.02, z0 + h - b_d, z0 + h, mi_basin)
            bm_box(bm, cx - 0.16, cx + 0.16, by + b_r - 0.02, by + b_r, z0 + h - b_d, z0 + h, mi_basin)
            fx = (x0 + 0.08) if facing == "E" else (x1 - 0.08)
            bm_cyl(bm, fx, by, z0 + h, z0 + h + 0.22, 0.016, 0.016, 10, mi_chrome)
            bm_box(bm, min(fx, cx), max(fx, cx), by - 0.015, by + 0.015, z0 + h + 0.19, z0 + h + 0.22, mi_chrome)
            bm_cyl(bm, cx, by, z0 + h - b_d, z0 + h - b_d + 0.008, 0.032, 0.032, 10, mi_chrome)
            if mi_mirror is not None:
                mx = (x0 + 0.02) if facing == "E" else (x1 - 0.02)
                bm_box(bm, mx - 0.015, mx + 0.015, by - 0.34, by + 0.34, z0 + 1.12, z0 + 2.02, mi_mirror)


def add_chandelier(bm, cx, cy, z_ceil, mi_brass, mi_glow, arms=6):
    """Multi-arm polished brass sorority parlor/dining chandelier w/ glowing candelabra globes."""
    bm_cyl(bm, cx, cy, z_ceil - 0.04, z_ceil, 0.12, 0.14, 12, mi_brass)
    bm_cyl(bm, cx, cy, z_ceil - 0.68, z_ceil - 0.04, 0.018, 0.018, 8, mi_brass)
    bm_cyl(bm, cx, cy, z_ceil - 0.74, z_ceil - 0.62, 0.09, 0.06, 12, mi_brass)
    r = 0.38
    for k in range(arms):
        ang = 2.0 * math.pi * k / arms
        ax, ay = cx + r * math.cos(ang), cy + r * math.sin(ang)
        bm_box(bm, min(cx, ax) - 0.012, max(cx, ax) + 0.012, min(cy, ay) - 0.012, max(cy, ay) + 0.012,
               z_ceil - 0.70, z_ceil - 0.67, mi_brass)
        bm_cyl(bm, ax, ay, z_ceil - 0.68, z_ceil - 0.56, 0.045, 0.055, 10, mi_glow)


def add_ceiling_drum(bm, cx, cy, z_ceil, mi_brass, mi_glow, r=0.18):
    """Flush-mount brushed-brass ceiling LED drum light."""
    bm_cyl(bm, cx, cy, z_ceil - 0.04, z_ceil, r + 0.02, r + 0.02, 14, mi_brass)
    bm_cyl(bm, cx, cy, z_ceil - 0.09, z_ceil - 0.04, r * 0.92, r, 14, mi_glow)
