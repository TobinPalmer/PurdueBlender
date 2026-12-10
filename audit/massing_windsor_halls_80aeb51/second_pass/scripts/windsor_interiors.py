"""Multi-Hall Furnished Tudor Interiors for Wood (FID 64), Warren (FID 63) & Vawter (FID 65) Residence Halls."""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_spined_chair, add_dining_chair,
    add_sofa, add_invisible_area_light,
)

WT = 0.34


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
        mb_fu.add_sphere(lx, +0.44, zf + 0.34, 0.045, mats["brass_gold"], segs=8, rings=6, fr=fr)
    for ex, ey, er in ((-0.22, 0.26, 0.09), (0.0, 0.24, 0.11), (+0.20, 0.27, 0.09), (-0.08, 0.31, 0.08), (+0.11, 0.21, 0.08)):
        mb_fu.add_sphere(ex, ey, zf + 0.18, er, mats["fire_glow"], segs=8, rings=6, fr=fr)
    mb_fu.add_beam((-0.38, 0.24, zf + 0.24), (+0.36, 0.30, zf + 0.38), 0.08, 0.08, mats["wood_ebony"], fr=fr)
    mb_fu.add_beam((+0.36, 0.22, zf + 0.24), (-0.34, 0.32, zf + 0.39), 0.08, 0.08, mats["wood_ebony"], fr=fr)
    # Framed Purdue campus oil painting & brass candlesticks on mantel!
    mb_fu.add_box(-0.78, +0.78, +0.02, +0.07, zf + 2.12, zf + 3.06, mats["brass_gold"], fr=fr)
    mb_fu.add_quad((-0.72, +0.078, zf + 2.18), (+0.72, +0.078, zf + 2.18),
                   (+0.72, +0.078, zf + 3.00), (-0.72, +0.078, zf + 3.00), mats[art_key], fr=fr)
    for cx in (-1.05, +1.05):
        mb_fu.add_cyl_z(cx, +0.30, zf + 1.984, zf + 2.24, 0.032, mats["brass_gold"], segs=8, fr=fr)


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


def _add_ceiling_drum(mb_fu, u, v, z_ceil, mats, fr_parent, rad=0.28):
    """Visible brushed-brass rimmed opal LED ceiling drum light fixture flush to ceiling!"""
    mb_fu.add_cyl_z(u, v, z_ceil - 0.035, z_ceil, rad + 0.03, mats["brass_gold"], segs=16, fr=fr_parent)
    mb_fu.add_cyl_z(u, v, z_ceil - 0.095, z_ceil - 0.035, rad, mats["lamp_glow"], segs=16, fr=fr_parent)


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
        mb_fu.add_sphere(-0.01, sy, z_bot + 1.11, 0.065, mats["brass_gold"], segs=8, rings=6, fr=fr)
        mb_fu.add_box(run_tot - 0.06, run_tot + 0.08, sy - 0.06, sy + 0.06, z_top - 0.25, z_top + 0.96, mats["wood_walnut"], fr=fr)
        mb_fu.add_sphere(run_tot + 0.01, sy, z_top + 1.01, 0.065, mats["brass_gold"], segs=8, rings=6, fr=fr)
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


def _add_student_suite(mb_fu, u_c, v_c, zf, yaw_deg, mats, fr_parent, deluxe=True, z_ceil_h=2.86):
    """Furnished Double Student Suite (XL Oak Beds, Nightstand, Desks, Side-Wall Wardrobe clear of windows, Art & Baseboards!)."""
    fr = fr_parent.child(u_c, v_c, yaw_deg)
    # Woven bordered crimson & gold Tudor area rug centered between twin beds
    _add_woven_rug(mb_fu, -1.35, +1.35, -1.00, +0.95, zf + 0.018, zf + 0.028, mats["tex_rug_tudor"], fr)
    # Continuous oak baseboards along interior suite walls!
    mb_fu.add_box(-3.65, +3.65, -1.96, -1.92, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-3.65, -3.61, -1.92, +1.85, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    mb_fu.add_box(+3.61, +3.65, -1.92, +1.85, zf + 0.018, zf + 0.14, mats["wood_oak"], fr=fr)
    # Twin XL Student Beds on Left (-2.10) & Right (+2.10) walls
    for sx in (-2.05, +2.05):
        mb_fu.add_box(sx - 0.56, sx + 0.56, -1.55, +0.50, zf + 0.018, zf + 0.36, mats["wood_oak"], fr=fr)
        mb_fu.add_box(sx - 0.58, sx + 0.58, -1.60, -1.54, zf + 0.018, zf + 0.98, mats["wood_oak"], fr=fr)  # Headboard
        mb_fu.add_bevel_box(sx - 0.52, sx + 0.52, -1.50, +0.46, zf + 0.364, zf + 0.58, mats["fabric_cream"], bevel=0.04, fr=fr)
        mb_fu.add_bevel_box(sx - 0.53, sx + 0.53, -0.35, +0.47, zf + 0.42, zf + 0.60,
                            mats["fabric_burg"] if sx < 0 else mats["fabric_gold"], bevel=0.03, fr=fr)
        mb_fu.add_bevel_box(sx - 0.36, sx + 0.36, -1.44, -1.02, zf + 0.584, zf + 0.72, mats["porcelain"], bevel=0.04, fr=fr)
    # Articulated 2-Drawer Oak Bedside Nightstand w/ Brass Pulls & Glowing Brass Lamp between beds!
    mb_fu.add_box(-0.34, +0.34, -1.56, -1.02, zf + 0.018, zf + 0.62, mats["wood_oak"], fr=fr)
    mb_fu.add_box(-0.37, +0.37, -1.58, -0.99, zf + 0.624, zf + 0.66, mats["wood_walnut"], fr=fr)
    for dz in (zf + 0.14, zf + 0.38):
        mb_fu.add_box(-0.28, +0.28, -1.016, -0.995, dz, dz + 0.18, mats["wood_oak"], fr=fr)
        mb_fu.add_box(-0.07, +0.07, -0.992, -0.972, dz + 0.07, dz + 0.10, mats["brass_gold"], fr=fr)
    mb_fu.add_cyl_z(0.0, -1.28, zf + 0.664, zf + 0.92, 0.075, mats["brass_gold"], segs=10, r_top=0.035, fr=fr)
    mb_fu.add_cyl_z(0.0, -1.28, zf + 0.88, zf + 1.16, 0.17, mats["lamp_glow"], segs=12, r_top=0.11, fr=fr)
    if deluxe:
        # Twin Study Desks w/ Monitors & Spined Chairs inset cleanly >=0.68 m clear of ALL exterior window panes!
        for sx in (-1.45, +1.45):
            mb_fu.add_box(sx - 0.66, sx + 0.66, +0.92, +1.48, zf + 0.73, zf + 0.78, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx - 0.64, sx - 0.28, +0.94, +1.46, zf + 0.018, zf + 0.726, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx + 0.54, sx + 0.62, +0.94, +1.46, zf + 0.018, zf + 0.726, mats["wood_oak"], fr=fr)
            mb_fu.add_box(sx - 0.24, sx + 0.24, +1.28, +1.33, zf + 0.86, zf + 1.18, mats["monitor_scr"], fr=fr)
            mb_fu.add_box(sx - 0.05, sx + 0.05, +1.29, +1.37, zf + 0.784, zf + 0.856, mats["metal_dark"], fr=fr)
            add_spined_chair(mb_fu, sx + 0.12, +0.58, zf + 0.018, +90.0, mats["wood_oak"], mats["fabric_burg"], fr=fr)
        # Double Oak Wardrobe placed strictly on SOLID side partition wall (-3.58..-3.02, v in [-0.55..+0.65] -> 0 window block!)
        mb_fu.add_box(-3.58, -3.02, -0.55, +0.65, zf + 0.018, zf + 2.05, mats["wood_walnut"], fr=fr)
        for py in (-0.06, +0.16):
            mb_fu.add_box(-3.016, -2.992, py - 0.015, py + 0.015, zf + 0.96, zf + 1.22, mats["brass_gold"], fr=fr)
        # Framed Photographic Purdue Campus Print + Boilermakers Pennant flush on solid suite wall (+3.60)!
        mb_fu.add_box(+3.55, +3.60, -0.85, +0.55, zf + 1.35, zf + 2.15, mats["wood_walnut"], fr=fr)
        mb_fu.add_quad((+3.542, +0.49, zf + 1.41), (+3.542, -0.79, zf + 1.41),
                       (+3.542, -0.79, zf + 2.09), (+3.542, +0.49, zf + 2.09), mats["tex_art_windsor"], fr=fr)
        mb_fu.add_quad((+3.545, -1.80, zf + 1.48), (+3.545, -0.92, zf + 1.48),
                       (+3.545, -0.92, zf + 1.98), (+3.545, -1.80, zf + 1.98), mats["tex_pennant"], fr=fr)
        _add_ceiling_drum(mb_fu, 0.0, -0.10, zf + z_ceil_h, mats, fr, rad=0.26)


def _populate_hall_lobby_and_core(mb_in, mb_fu, fr_core, z_f1, z_f2, z_f3, z_eave, hall_name, plaque_key,
                                  mats, root_obj, col, is_wood=False):
    """Furnish 1F Grand Tudor Lobby/Fireside Parlor, 2F Study/Oriel Lounge & 3F Lounge inside a chevron hall core!"""
    # Continuous walnut baseboards around core interior walls
    mb_in.add_box(-5.90, +5.90, -0.40, -0.37, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"], fr=fr_core)
    mb_in.add_box(-2.90, +2.90, -12.95, -12.92, z_f1 + GAP, z_f1 + 0.14, mats["wood_walnut"], fr=fr_core)

    # 1F GRAND TUDOR LOBBY & FIRESIDE PARLOR (Centered inside core: u in [-6, +6], v in [-12.5, -0.8])
    # Woven Bordered Persian-Tudor area rug + Carved Limestone Fireplace + Beveled Velvet Sofas + Walnut Coffee Table!
    _add_woven_rug(mb_fu, -3.10, +3.10, -8.80, -4.40, z_f1 + 0.018, z_f1 + 0.030, mats["tex_rug_tudor"], fr_core)
    # Fireplace on West/Side core pier (u = -5.60, v = -6.60 facing +u into parlor!)
    _add_fireplace(mb_fu, -5.85, -6.60, z_f1, -90.0, mats, fr_core,
                   art_key="tex_art_windsor" if is_wood else "tex_art_campus")
    # Tufted Velvet Sofas facing hearth & lounge center + Walnut Coffee Table w/ Books & Brass Tray!
    add_sofa(mb_fu, -1.90, -6.60, z_f1 + 0.030, +90.0, mats["fabric_burg"], mats["wood_walnut"],
             mat_pillow=mats["fabric_gold"], fr=fr_core)
    add_sofa(mb_fu, -3.70, -4.55, z_f1 + 0.030, 180.0, mats["fabric_green"], mats["wood_walnut"],
             mat_pillow=mats["fabric_cream"], fr=fr_core)
    mb_fu.add_box(-4.20, -3.10, -7.25, -5.95, z_f1 + 0.42, z_f1 + 0.47, mats["wood_walnut"], fr=fr_core)
    for lx in (-4.12, -3.18):
        for ly in (-7.17, -6.03):
            mb_fu.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_f1 + 0.030, z_f1 + 0.416, mats["wood_walnut"], fr=fr_core)
    mb_fu.add_box(-3.92, -3.56, -6.82, -6.46, z_f1 + 0.474, z_f1 + 0.515, mats["fabric_burg"], fr=fr_core)  # Art book
    mb_fu.add_cyl_z(-3.36, -6.42, z_f1 + 0.474, z_f1 + 0.50, 0.16, mats["brass_gold"], segs=12, fr=fr_core)  # Brass tray

    # Articulated Hall Reception Front Desk w/ Recessed Toe-Kick & 3 Raised Oak Shaker Panels (+2.3..+4.9, v in [-4.3..-3.45])!
    mb_fu.add_box(+2.34, +4.86, -4.26, -3.48, z_f1 + 0.018, z_f1 + 0.12, mats["metal_dark"], fr=fr_core)
    mb_fu.add_box(+2.30, +4.90, -4.30, -3.45, z_f1 + 0.124, z_f1 + 1.06, mats["wood_walnut"], fr=fr_core)
    for px0, px1 in ((2.48, 3.16), (3.26, 3.94), (4.04, 4.72)):
        mb_fu.add_box(px0, px1, -4.33, -4.30, z_f1 + 0.20, z_f1 + 0.96, mats["wood_oak"], fr=fr_core)
    mb_fu.add_box(+2.26, +2.30, -4.16, -3.58, z_f1 + 0.20, z_f1 + 0.96, mats["wood_oak"], fr=fr_core)
    mb_fu.add_box(+2.24, +4.96, -4.36, -3.39, z_f1 + 1.064, z_f1 + 1.12, mats["marble_top"], fr=fr_core)
    mb_fu.add_box(+3.30, +3.90, -3.85, -3.78, z_f1 + 1.19, z_f1 + 1.54, mats["monitor_scr"], fr=fr_core)
    add_spined_chair(mb_fu, +3.60, -2.85, z_f1 + 0.018, -90.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_core)
    # Bookcases flanking Reception & Piano!
    _add_bookcase(mb_fu, +5.80, -6.60, z_f1, +90.0, mats, fr_core, width=2.00, height=2.25)
    if is_wood:
        # Glossy Ebony Upright Piano in Wood Hall Grand Tudor Parlor!
        _add_upright_piano(mb_fu, 0.0, -10.80, z_f1, 0.0, mats, fr_core)
        # Grand Tudor Oak Staircase rising cleanly from 1F Lobby to 2F Gallery!
        _add_oak_staircase(mb_fu, +1.80, -9.60, z_f1, z_f2, 0.0, mats, fr_core)
    else:
        _add_oak_staircase(mb_fu, +1.60, -9.80, z_f1, z_f2, 0.0, mats, fr_core)
        _add_bookcase(mb_fu, -1.60, -11.40, z_f1, 0.0, mats, fr_core, width=1.80, height=2.15)
    # Heritage Plaque, Directory Board & Purdue Crest inside Lobby
    mb_fu.add_box(-0.95, +0.95, -2.40, -2.30, z_f1 + 0.018, z_f1 + 2.30, mats["wood_walnut"], fr=fr_core)
    mb_fu.add_quad((-0.82, -2.408, z_f1 + 1.48), (+0.82, -2.408, z_f1 + 1.48),
                   (+0.82, -2.408, z_f1 + 2.18), (-0.82, -2.408, z_f1 + 2.18), mats[plaque_key], fr=fr_core)
    mb_fu.add_quad((-0.82, -2.292, z_f1 + 1.25), (+0.82, -2.292, z_f1 + 1.25),
                   (+0.82, -2.292, z_f1 + 2.18), (-0.82, -2.292, z_f1 + 2.18), mats["tex_directory"], fr=fr_core)
    # Hanging Brass Chandelier in 1F Lobby Center
    z_c1 = z_f2 - 0.18
    mb_fu.add_cyl_z(0.0, -6.60, z_c1 - 0.72, z_c1, 0.025, mats["bronze_frame"], segs=8, fr=fr_core)
    mb_fu.add_cyl_z(0.0, -6.60, z_c1 - 0.96, z_c1 - 0.72, 0.36, mats["lamp_glow"], segs=12, fr=fr_core)
    mb_fu.add_cyl_z(0.0, -6.60, z_c1 - 1.00, z_c1 - 0.96, 0.40, mats["brass_gold"], segs=12, fr=fr_core)

    # 2F CENTRAL ORIEL STUDY LOUNGE (Woven Bordered Rug + Grounded Oak Stairwell Guardrail + Ceiling LED Drum!)
    _add_woven_rug(mb_fu, -2.80, +2.80, -10.80, -5.80, z_f2 + 0.018, z_f2 + 0.030, mats["tex_rug_tudor"], fr_core)
    _add_ceiling_drum(mb_fu, 0.0, -8.30, z_f3 - 0.185, mats, fr_core, rad=0.34)
    # Grounded 2F Oak Balustrade Guardrail enclosing open 2F stairwell floor cutout (u=[+1.48..+5.40], v=[-10.52..-8.68])!
    for gx, gy in ((+1.52, -8.64), (+1.52, -10.52), (+4.95, -8.64)):
        mb_fu.add_box(gx - 0.055, gx + 0.055, gy - 0.055, gy + 0.055, z_f2 + 0.015, z_f2 + 0.98, mats["wood_walnut"], fr=fr_core)
        mb_fu.add_sphere(gx, gy, z_f2 + 1.03, 0.058, mats["brass_gold"], segs=8, rings=6, fr=fr_core)
    mb_fu.add_box(+1.52, +4.95, -8.68, -8.60, z_f2 + 0.90, z_f2 + 0.96, mats["wood_oak"], fr=fr_core)
    mb_fu.add_box(+1.48, +1.56, -10.52, -8.64, z_f2 + 0.90, z_f2 + 0.96, mats["wood_oak"], fr=fr_core)
    for bi in range(1, 14):
        bu = 1.52 + bi * (3.43 / 14.0)
        mb_fu.add_box(bu - 0.015, bu + 0.015, -8.655, -8.625, z_f2 + 0.018, z_f2 + 0.90, mats["wood_walnut"], fr=fr_core)
    for bi in range(1, 8):
        bv = -10.52 + bi * (1.88 / 8.0)
        mb_fu.add_box(+1.505, +1.535, bv - 0.015, bv + 0.015, z_f2 + 0.018, z_f2 + 0.90, mats["wood_walnut"], fr=fr_core)
    add_sofa(mb_fu, -2.10, -8.30, z_f2 + 0.030, -90.0, mats["fabric_green"], mats["wood_walnut"],
             mat_pillow=mats["fabric_gold"], fr=fr_core)
    add_sofa(mb_fu, +2.10, -8.30, z_f2 + 0.030, +90.0, mats["fabric_burg"], mats["wood_walnut"],
             mat_pillow=mats["fabric_cream"], fr=fr_core)
    # Round oak study table + 4 spined chairs centered in front of the sunlit limestone oriel window!
    mb_fu.add_cyl_z(0.0, -8.30, z_f2 + 0.73, z_f2 + 0.78, 0.85, mats["wood_oak"], segs=18, fr=fr_core)
    mb_fu.add_cyl_z(0.0, -8.30, z_f2 + 0.030, z_f2 + 0.726, 0.12, mats["wood_walnut"], segs=12, fr=fr_core)
    for ang_c in (45.0, 135.0, 225.0, 315.0):
        ra = math.radians(ang_c)
        add_spined_chair(mb_fu, 1.18 * math.cos(ra), -8.30 + 1.18 * math.sin(ra), z_f2 + 0.030,
                         ang_c + 180.0, mats["wood_oak"], mats["fabric_gold"], fr=fr_core)
    _add_bookcase(mb_fu, -5.20, -4.60, z_f2, -90.0, mats, fr_core, width=1.80, height=2.10)
    _add_bookcase(mb_fu, +5.20, -4.60, z_f2, +90.0, mats, fr_core, width=1.80, height=2.10)
    # 3F Study Lounge table & sofas
    add_sofa(mb_fu, 0.0, -6.50, z_f3 + 0.018, 0.0, mats["fabric_burg"], mats["wood_walnut"], fr=fr_core)
    mb_fu.add_box(-1.20, +1.20, -9.20, -8.00, z_f3 + 0.73, z_f3 + 0.78, mats["wood_oak"], fr=fr_core)
    for lx in (-1.05, +1.05):
        for ly in (-9.05, -8.15):
            mb_fu.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_f3 + 0.018, z_f3 + 0.726, mats["metal_dark"], fr=fr_core)

    # Invisible Native Cycles AREA Lights for 1F, 2F & 3F Central Core
    for fl_idx, (zf, zc, pwr) in enumerate(((z_f1, z_f2 - 0.25, 340.0), (z_f2, z_f3 - 0.25, 290.0), (z_f3, z_eave - 0.25, 250.0)), 1):
        lx, ly, lz = fr_core.pt(0.0, -6.60, zc)
        add_invisible_area_light(f"L_{hall_name}_Core_F{fl_idx}", (lx, ly, lz), 5.0, 5.0, pwr, (1.0, 0.93, 0.82), root_obj, col)


def _populate_wing_interiors(mb_in, mb_fu, fr_w, u0, u1, w_wing, z_f1, z_f2, z_f3, z_eave,
                             hall_name, side_tag, mats, root_obj, col, is_study_hall=False, is_showcase_suites=False):
    """Add central residential corridors, drywall room dividers (strictly clear of windows!), Study Hall, Suites & Community Bath!"""
    v_c0, v_c1 = -w_wing * 0.5 - 1.15, -w_wing * 0.5 + 1.15  # 2.30 m wide central corridor (v in [-6.80, -4.50])
    L = u1 - u0
    n_rooms = 4
    r_step = (L - 1.2) / n_rooms
    u_start = u0 + 0.6

    for fl_idx, (zf, zc) in enumerate(((z_f1, z_f2 - 0.165), (z_f2, z_f3 - 0.165), (z_f3, z_eave - 0.165)), 1):
        # SPECIAL 1F WOOD RIGHT WING: OPEN COLONNADED TUDOR STUDY HALL & LIBRARY (no corridor walls blocking grand hall!)
        if is_study_hall and fl_idx == 1:
            # Dark oak ceiling beams + 4 Grand Oak Library Study Tables w/ Banker's Lamps & 16 Spined Chairs + Bookcases!
            for bi in range(4):
                uc = u_start + (bi + 0.5) * r_step
                mb_in.add_box(uc - 0.12, uc + 0.12, -w_wing + WT + 0.04, -WT - 0.04, zc - 0.22, zc - 0.025, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(uc - 1.65, uc + 1.65, -w_wing * 0.5 - 0.65, -w_wing * 0.5 + 0.65, zf + 0.74, zf + 0.79, mats["wood_oak"], fr=fr_w)
                for lx in (uc - 1.45, uc + 1.45):
                    for ly in (-w_wing * 0.5 - 0.50, -w_wing * 0.5 + 0.50):
                        mb_fu.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, zf + 0.018, zf + 0.736, mats["wood_walnut"], fr=fr_w)
                # Green-shaded brass banker's lamps w/ warm glowing underside diffuser centered on each study table!
                for lx in (uc - 0.75, uc + 0.75):
                    mb_fu.add_cyl_z(lx, -w_wing * 0.5, zf + 0.794, zf + 1.12, 0.04, mats["brass_gold"], segs=8, fr=fr_w)
                    mb_fu.add_box(lx - 0.15, lx + 0.15, -w_wing * 0.5 - 0.09, -w_wing * 0.5 + 0.09, zf + 1.12, zf + 1.23, mats["fabric_green"], fr=fr_w)
                    mb_fu.add_box(lx - 0.12, lx + 0.12, -w_wing * 0.5 - 0.06, -w_wing * 0.5 + 0.06, zf + 1.09, zf + 1.12, mats["lamp_glow"], fr=fr_w)
                    add_spined_chair(mb_fu, lx, -w_wing * 0.5 - 1.05, zf + 0.018, +90.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_w)
                    add_spined_chair(mb_fu, lx, -w_wing * 0.5 + 1.05, zf + 0.018, -90.0, mats["wood_oak"], mats["fabric_burg"], fr=fr_w)
                # Visible brushed-brass rimmed opal LED ceiling drum light above each study table!
                _add_ceiling_drum(mb_fu, uc, -w_wing * 0.5, zc - 0.025, mats, fr_w, rad=0.30)
                # Tall stocked walnut bookcases placed strictly on solid brick piers between window bays (0 window block!)
                u_pier = u0 + 2.60 + bi * 5.355
                _add_bookcase(mb_fu, u_pier, -WT - 0.04, zf, 180.0, mats, fr_w, width=1.40, height=2.25)
            # Study Hall Dry-Erase / Academic Board placed cleanly on solid courtyard pier midway between bays 2 & 3 (0 window block!)
            mb_fu.add_box(u0 + 17.65, u0 + 19.65, -w_wing + WT + 0.04, -w_wing + WT + 0.14, zf + 0.018, zf + 2.15, mats["wood_walnut"], fr=fr_w)
            mb_fu.add_quad((u0 + 17.73, -w_wing + WT + 0.148, zf + 0.92), (u0 + 19.57, -w_wing + WT + 0.148, zf + 0.92),
                           (u0 + 19.57, -w_wing + WT + 0.148, zf + 2.06), (u0 + 17.73, -w_wing + WT + 0.148, zf + 2.06), mats["tex_study_board"], fr=fr_w)
            lx, ly, lz = fr_w.pt(u0 + L * 0.5, -w_wing * 0.5, zc - 0.15)
            add_invisible_area_light(f"L_{hall_name}_{side_tag}_Study", (lx, ly, lz), L * 0.65, 5.0, 480.0, (1.0, 0.94, 0.84), root_obj, col)
            continue

        # STANDARD RESIDENTIAL CORRIDOR WALLS (with cased doorways into every student suite & restroom!)
        ops_c = []
        for ri in range(n_rooms):
            rc = u_start + (ri + 0.5) * r_step
            ops_c.append((rc - 0.50, rc + 0.50, zf, zf + 2.15))
        add_wall_u(mb_in, v_c1, v_c1 + 0.14, u0 + 0.50, u1 - 0.50, zf + 0.018, zc - 0.025, mats["drywall"], openings=ops_c, fr=fr_w)
        add_wall_u(mb_in, v_c0 - 0.14, v_c0, u0 + 0.50, u1 - 0.50, zf + 0.018, zc - 0.025, mats["drywall"], openings=ops_c, fr=fr_w)
        # Continuous corridor walnut baseboards + walnut door casings + ceiling EXIT sign!
        mb_in.add_box(u0 + 0.50, u1 - 0.50, v_c1 - 0.02, v_c1, zf + 0.018, zf + 0.14, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u0 + 0.50, u1 - 0.50, v_c0, v_c0 + 0.02, zf + 0.018, zf + 0.14, mats["wood_walnut"], fr=fr_w)
        for (da, db, _, dz1) in ops_c:
            for vc in (v_c1 + 0.07, v_c0 - 0.07):
                mb_in.add_box(da - 0.05, da, vc - 0.085, vc + 0.085, zf + 0.018, dz1 + 0.05, mats["wood_walnut"], fr=fr_w)
                mb_in.add_box(db, db + 0.05, vc - 0.085, vc + 0.085, zf + 0.018, dz1 + 0.05, mats["wood_walnut"], fr=fr_w)
                mb_in.add_box(da - 0.05, db + 0.05, vc - 0.085, vc + 0.085, dz1, dz1 + 0.06, mats["wood_walnut"], fr=fr_w)
        # Illuminated ceiling-mounted green EXIT sign in corridor!
        u_ex = u0 + L * 0.5
        mb_fu.add_box(u_ex - 0.04, u_ex + 0.04, -w_wing * 0.5 - 0.24, -w_wing * 0.5 + 0.24, zc - 0.28, zc - 0.06, mats["exit_green"], fr=fr_w)

        # Inter-suite drywall partitions (strictly clear of exterior window openings — placed between suites!)
        # PLUS wing-entry closing partitions at core junction closing off first suites from Central Parlor/Oriel Lounge!
        u_entry = (u0 + 0.50) if u0 >= 0.0 else (u1 - 0.50)
        add_wall_v(mb_in, u_entry - 0.07, u_entry + 0.07, v_c1 + 0.145, -WT - 0.04, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
        add_wall_v(mb_in, u_entry - 0.07, u_entry + 0.07, -w_wing + WT + 0.04, v_c0 - 0.145, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
        # Walnut cased corridor entrance archway jambs & header!
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c0 - 0.05, v_c0 + 0.04, zf + 0.018, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c1 - 0.04, v_c1 + 0.05, zf + 0.018, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        mb_in.add_box(u_entry - 0.09, u_entry + 0.09, v_c0 - 0.05, v_c1 + 0.05, zf + 2.38, zc - 0.025, mats["wood_walnut"], fr=fr_w)
        for ri in range(1, n_rooms):
            up = u_start + ri * r_step
            add_wall_v(mb_in, up - 0.07, up + 0.07, v_c1 + 0.145, -WT - 0.04, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)
            add_wall_v(mb_in, up - 0.07, up + 0.07, -w_wing + WT + 0.04, v_c0 - 0.145, zf + 0.018, zc - 0.025, mats["drywall"], fr=fr_w)

        # Populate Student Suites (+ 3-Sink Community Restroom on Wood 2F Left Wing ri=1 courtyard side!)
        for ri in range(n_rooms):
            rc = u_start + (ri + 0.5) * r_step
            _add_student_suite(mb_fu, rc, -2.35, zf, 0.0, mats, fr_w, deluxe=(is_showcase_suites or fl_idx == 2))
            if is_showcase_suites and fl_idx == 2 and ri == 1:
                # 4-WALL SUBWAY-TILED 3-SINK COMMUNITY RESTROOM (v in [-10.90, -6.96])!
                u_a, u_b = u_start + ri * r_step + 0.08, u_start + (ri + 1) * r_step - 0.08
                mb_in.add_box(u_a, u_b, -w_wing + WT + 0.04, v_c0 - 0.15, zf + 0.018, zf + 0.032, mats["mosaic_tile"], fr=fr_w)
                mb_in.add_box(u_a, u_b, v_c0 - 0.18, v_c0 - 0.15, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                mb_in.add_box(u_a, u_a + 0.03, -w_wing + WT + 0.04, v_c0 - 0.18, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                mb_in.add_box(u_b - 0.03, u_b, -w_wing + WT + 0.04, v_c0 - 0.18, zf + 0.032, zc - 0.03, mats["subway_tile"], fr=fr_w)
                # 3-Basin Marble Vanity along inner corridor wall (v = -7.60..-7.00)
                mb_fu.add_box(u_a + 0.40, u_b - 0.40, v_c0 - 0.78, v_c0 - 0.18, zf + 0.032, zf + 0.84, mats["wood_walnut"], fr=fr_w)
                mb_fu.add_box(u_a + 0.36, u_b - 0.36, v_c0 - 0.82, v_c0 - 0.18, zf + 0.844, zf + 0.90, mats["marble_top"], fr=fr_w)
                for sk in range(3):
                    su = u_a + 1.10 + sk * ((u_b - u_a - 2.20) / 2.0)
                    mb_fu.add_cyl_z(su, v_c0 - 0.50, zf + 0.904, zf + 0.96, 0.22, mats["porcelain"], segs=12, fr=fr_w)
                    mb_fu.add_cyl_z(su, v_c0 - 0.26, zf + 0.904, zf + 1.08, 0.02, mats["chrome"], segs=8, fr=fr_w)
                    mb_fu.add_box(su - 0.42, su + 0.42, v_c0 - 0.22, v_c0 - 0.19, zf + 1.18, zf + 1.98, mats["mirror"], fr=fr_w)
                    mb_fu.add_box(su - 0.26, su + 0.26, v_c0 - 0.24, v_c0 - 0.19, zf + 2.02, zf + 2.12, mats["lamp_glow"], fr=fr_w)
                # 2 Floor-Anchored Privacy Toilet Stalls strictly clear of frosted window bay (-21.37±0.78 -> ZERO window block!)
                for st_i, su in enumerate((u_a + 0.82, u_b - 0.85)):
                    mb_fu.add_box(su - 0.65, su - 0.60, -w_wing + WT + 0.06, -w_wing + WT + 1.65, zf + 0.032, zf + 2.05, mats["stall_slate"], fr=fr_w)
                    mb_fu.add_box(su + 0.60, su + 0.65, -w_wing + WT + 0.06, -w_wing + WT + 1.65, zf + 0.032, zf + 2.05, mats["stall_slate"], fr=fr_w)
                    mb_fu.add_box(su - 0.65, su + 0.65, -w_wing + WT + 1.60, -w_wing + WT + 1.66, zf + 2.054, zf + 2.11, mats["chrome"], fr=fr_w)
                    mb_fu.add_cyl_z(su, -w_wing + WT + 0.55, zf + 0.032, zf + 0.42, 0.20, mats["porcelain"], segs=14, fr=fr_w)
                    mb_fu.add_box(su - 0.22, su + 0.22, -w_wing + WT + 0.10, -w_wing + WT + 0.36, zf + 0.42, zf + 0.88, mats["porcelain"], fr=fr_w)
                    mb_fu.add_cyl_z(su, -w_wing + WT + 0.24, zf + 0.884, zf + 1.16, 0.022, mats["chrome"], segs=8, fr=fr_w)
                # Visible brushed-brass ceiling LED drums inside 2F Community Restroom!
                _add_ceiling_drum(mb_fu, u_a + 2.2, -w_wing * 0.5 - 3.2, zc - 0.025, mats, fr_w, rad=0.26)
                _add_ceiling_drum(mb_fu, u_b - 2.2, -w_wing * 0.5 - 3.2, zc - 0.025, mats, fr_w, rad=0.26)
                # Dedicated warm invisible native Cycles AREA lights inside 2F Showcase Suite & 2F Community Bath!
                sx_l, sy_l, sz_l = fr_w.pt(u_start + 3.5 * r_step, -2.35, zc - 0.15)
                add_invisible_area_light(f"L_{hall_name}_ShowcaseSuite_F2", (sx_l, sy_l, sz_l), 3.6, 2.8, 210.0, (1.0, 0.94, 0.84), root_obj, col)
                bx_l, by_l, bz_l = fr_w.pt(0.5 * (u_a + u_b), -9.0, zc - 0.15)
                add_invisible_area_light(f"L_{hall_name}_CommBath_F2", (bx_l, by_l, bz_l), 4.0, 2.2, 220.0, (1.0, 0.96, 0.90), root_obj, col)
            else:
                _add_student_suite(mb_fu, rc, -8.95, zf, 180.0, mats, fr_w, deluxe=(is_showcase_suites and fl_idx == 2))

        # Invisible Native Cycles AREA Light illuminating Wing Floor (warm residential glow through glazing!)
        lx, ly, lz = fr_w.pt(u0 + L * 0.5, -w_wing * 0.5, zc - 0.15)
        add_invisible_area_light(f"L_{hall_name}_{side_tag}_F{fl_idx}", (lx, ly, lz), L * 0.60, 4.5, 320.0, (1.0, 0.93, 0.82), root_obj, col)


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
