"""Level 2 Interiors (Research Corridor, Whistler Center Wet Biochem Lab, Analytical HPLC Lab, Colloquium Suite & 2F Restroom)."""
from wslr_core import (
    GAP, Z_L2_FLR, Z_L2_CEIL, Z_LINK_ROOF,
    MeshBuilder, add_wall_x, add_wall_y, add_swivel_chair, add_lab_stool, add_invisible_area_light,
)
from wslr_int_l1 import _add_drum, _add_troffer, add_ada_restroom


def _add_lab_base(mb: MeshBuilder, x0, x1, y0, y1, zf, mats, n_bays=6, face_south=True, face_north=True):
    """Articulated steel lab casework base w/ recessed dark toe-kick, paneled doors/drawers & brushed-stainless bar pulls!"""
    mb.add_box(x0 + 0.04, x1 - 0.04, y0 + 0.05, y1 - 0.05, zf + 0.018, zf + 0.09, mats["iron_black"])
    mb.add_box(x0, x1, y0, y1, zf + 0.094, zf + 0.88, mats["lab_slate"])
    span = (x1 - x0) - 0.12
    bw = span / max(1, n_bays)
    for k in range(n_bays):
        bx0 = x0 + 0.06 + k * bw + 0.02
        bx1 = x0 + 0.06 + (k + 1) * bw - 0.02
        bxm = 0.5 * (bx0 + bx1)
        if face_south:
            # Top drawer + lower cabinet door + brushed-stainless horizontal bar pulls!
            mb.add_box(bx0, bx1, y0 - 0.022, y0 - GAP, zf + 0.68, zf + 0.85, mats["lab_slate"])
            mb.add_box(bxm - 0.08, bxm + 0.08, y0 - 0.044, y0 - 0.026, zf + 0.755, zf + 0.780, mats["stainless"])
            mb.add_box(bx0, bx1, y0 - 0.022, y0 - GAP, zf + 0.12, zf + 0.65, mats["lab_slate"])
            mb.add_box(bxm - 0.08, bxm + 0.08, y0 - 0.044, y0 - 0.026, zf + 0.56, zf + 0.585, mats["stainless"])
        if face_north:
            mb.add_box(bx0, bx1, y1 + GAP, y1 + 0.022, zf + 0.68, zf + 0.85, mats["lab_slate"])
            mb.add_box(bxm - 0.08, bxm + 0.08, y1 + 0.026, y1 + 0.044, zf + 0.755, zf + 0.780, mats["stainless"])
            mb.add_box(bx0, bx1, y1 + GAP, y1 + 0.022, zf + 0.12, zf + 0.65, mats["lab_slate"])
            mb.add_box(bxm - 0.08, bxm + 0.08, y1 + 0.026, y1 + 0.044, zf + 0.56, zf + 0.585, mats["stainless"])


def _add_fume_hood(mb: MeshBuilder, x0, x1, y0, y1, zf, facing_west: bool, mats):
    """Articulated walk-in stainless/slate Chemical Fume Hood w/ recessed toe-kick, cabinet doors/pulls, glass sash & OSHA stripe!"""
    # Base flammable-storage cabinet w/ dark recessed toe-kick + articulated double doors & stainless pulls!
    mb.add_box(x0 + 0.04, x1 - 0.04, y0 + 0.03, y1 - 0.03, zf + GAP, zf + 0.09, mats["iron_black"])
    mb.add_box(x0, x1, y0, y1, zf + 0.094, zf + 0.88, mats["lab_slate"])
    ym = 0.5 * (y0 + y1)
    fx0, fx1 = (x0 - 0.022, x0 - GAP) if facing_west else (x1 + GAP, x1 + 0.022)
    px0, px1 = (x0 - 0.044, x0 - 0.026) if facing_west else (x1 + 0.026, x1 + 0.044)
    for dy0, dy1 in ((y0 + 0.06, ym - 0.03), (ym + 0.03, y1 - 0.06)):
        mb.add_box(fx0, fx1, dy0, dy1, zf + 0.12, zf + 0.84, mats["lab_slate"])
        mb.add_box(px0, px1, 0.5 * (dy0 + dy1) - 0.014, 0.5 * (dy0 + dy1) + 0.014, zf + 0.58, zf + 0.76, mats["stainless"])
    mb.add_box(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, zf + 0.884, zf + 0.94, mats["epoxy_black"])
    # Side cheeks, rear exhaust baffle & top exhaust canopy (leaving true hollow recessed work chamber!)
    mb.add_box(x0, x1, y0, y0 + 0.09, zf + 0.944, zf + 2.48, mats["stainless"])
    mb.add_box(x0, x1, y1 - 0.09, y1, zf + 0.944, zf + 2.48, mats["stainless"])
    mb.add_box(x0, x1, y0 + 0.094, y1 - 0.094, zf + 2.16, zf + 2.58, mats["lab_slate"])
    # Exhaust duct collar rising cleanly to ceiling plenum
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    mb.add_cyl_z(cx, cy, zf + 2.584, zf + 5.18, 0.16, mats["galv_steel"], segs=12)
    if facing_west:
        # Rear interior dark exhaust baffle along x1 & raised sash/OSHA safety bar along x0
        mb.add_box(x1 - 0.14, x1 - 0.04, y0 + 0.094, y1 - 0.094, zf + 1.06, zf + 2.15, mats["iron_black"])
        mb.add_box(x0, x0 + 0.04, y0 + 0.094, y1 - 0.094, zf + 1.62, zf + 1.67, mats["osha_yellow"])
        mb.add_box(x0 + 0.01, x0 + 0.03, y0 + 0.094, y1 - 0.094, zf + 1.674, zf + 2.14, mats["glass_gh"])
        # Lab flasks inside working chamber
        for fy, rm in ((y0 + 0.45, mats["reagent_blue"]), (y0 + 0.95, mats["reagent_amber"]), (y1 - 0.48, mats["reagent_blue"])):
            mb.add_cyl_z(cx, fy, zf + 0.944, zf + 1.18, 0.075, rm, segs=10, r_top=0.028)
    else:
        mb.add_box(x0 + 0.04, x0 + 0.14, y0 + 0.094, y1 - 0.094, zf + 1.06, zf + 2.15, mats["iron_black"])
        mb.add_box(x1 - 0.04, x1, y0 + 0.094, y1 - 0.094, zf + 1.62, zf + 1.67, mats["osha_yellow"])
        mb.add_box(x1 - 0.03, x1 - 0.01, y0 + 0.094, y1 - 0.094, zf + 1.674, zf + 2.14, mats["glass_gh"])
        for fy, rm in ((y0 + 0.45, mats["reagent_amber"]), (y1 - 0.48, mats["reagent_blue"])):
            mb.add_cyl_z(cx, fy, zf + 0.944, zf + 1.18, 0.075, rm, segs=10, r_top=0.028)


def _add_bookcase(mb: MeshBuilder, x0, x1, y0, y1, zf, mats, seed=1):
    """Stocked scientific journal oak bookcase w/ 5 shelves of colorful bound monographs!"""
    mb.add_box(x0, x1, y0, y1, zf + GAP, zf + 0.08, mats["walnut"])
    mb.add_box(x0, x1, y0, y1, zf + 2.12, zf + 2.18, mats["walnut"])
    mb.add_box(x0, x1, y0, y0 + 0.04, zf + 0.084, zf + 2.116, mats["oak"])
    mb.add_box(x0, x1, y1 - 0.04, y1, zf + 0.084, zf + 2.116, mats["oak"])
    bcols = [mats["seat_crimson"], mats["reagent_blue"], mats["brass"], mats["osha_green"], mats["walnut"]]
    for sh in range(5):
        zs = zf + 0.10 + sh * 0.40
        if sh > 0:
            mb.add_box(x0 + 0.02, x1 - 0.02, y0 + 0.044, y1 - 0.044, zs - 0.024, zs, mats["oak"])
        n_b = max(3, int((y1 - y0 - 0.14) / 0.14))
        for k in range(n_b):
            by0 = y0 + 0.07 + k * 0.13
            if by0 + 0.10 > y1 - 0.06: break
            bh = 0.24 + 0.06 * ((k + sh + seed) % 3)
            mb.add_box(x0 + 0.06, x1 - 0.06, by0, by0 + 0.10, zs + GAP, zs + bh, bcols[(k + sh + seed) % len(bcols)])


def _add_exec_desk(mb: MeshBuilder, cx, cy, zf, face_south: bool, mats):
    """Articulated Faculty Office Desk w/ 3-drawer walnut pedestals, dual glowing monitors & spined swivel chair!"""
    mb.add_box(cx - 1.15, cx + 1.15, cy - 0.45, cy + 0.45, zf + 0.72, zf + 0.77, mats["oak"])
    for px0, px1 in ((cx - 1.10, cx - 0.56), (cx + 0.56, cx + 1.10)):
        mb.add_box(px0, px1, cy - 0.40, cy + 0.40, zf + GAP, zf + 0.716, mats["walnut"])
    my = (cy + 0.18) if face_south else (cy - 0.18)
    for mx in (cx - 0.48, cx + 0.48):
        mb.add_cyl_z(mx, my, zf + 0.774, zf + 0.93, 0.028, mats["iron_black"], segs=8)
        mb.add_box(mx - 0.40, mx + 0.40, my - 0.025, my + 0.025, zf + 0.934, zf + 1.44, mats["iron_black"])
        if face_south:
            mb.add_quad((mx - 0.37, my - 0.030, zf + 0.96), (mx + 0.37, my - 0.030, zf + 0.96),
                        (mx + 0.37, my - 0.030, zf + 1.41), (mx - 0.37, my - 0.030, zf + 1.41), mats["tex_office_mon"])
        else:
            mb.add_quad((mx + 0.37, my + 0.030, zf + 0.96), (mx - 0.37, my + 0.030, zf + 0.96),
                        (mx - 0.37, my + 0.030, zf + 1.41), (mx + 0.37, my + 0.030, zf + 1.41), mats["tex_office_mon"])
    add_swivel_chair(mb, cx, cy - 0.85 if face_south else cy + 0.85, zf, 0.0 if face_south else 180.0, mats["seat_charcoal"], mats["chrome"])


def build_int_l2(coll, root_obj, mats):
    mb_w = MeshBuilder("WSLR_Int_L2_Walls")
    mb_f = MeshBuilder("WSLR_Int_L2_Furn")
    mb_l = MeshBuilder("WSLR_Int_L2_LabEquip")

    zf, zc = Z_L2_FLR, Z_L2_CEIL
    zc_link = Z_LINK_ROOF - 0.144  # Strictly below North Link roof (8.31 m)!

    # =========================================================================
    # 1. LEVEL 2 EXTERIOR DRYWALL LINERS (Exact-fit to ALL 2F ribbon windows -> ZERO raw brick indoors!)
    # =========================================================================
    add_wall_y(mb_w, -15.04, -15.018, +9.14, +33.68, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+10.20, +32.60, 6.75, 7.55)])
    add_wall_x(mb_w, +9.13, +9.152, -15.01, -9.60, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-14.4, -10.6, 6.75, 7.55)])
    add_wall_x(mb_w, +33.678, +33.70, -15.01, -10.20, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-14.4, -10.8, 6.75, 7.55)])
    add_wall_y(mb_w, -9.59, -9.568, -14.70, +9.12, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-13.8, +7.8, 6.75, 7.55)])
    add_wall_y(mb_w, -15.54, -15.518, -27.38, -15.01, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-26.4, -15.6, 6.75, 7.55)])
    add_wall_y(mb_w, +15.518, +15.54, -31.53, +33.68, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-27.0, -15.5, 6.75, 7.55), (-12.5, +12.0, 6.75, 7.55),
                         (+14.8, +20.8, 6.75, 7.55), (+22.5, +32.5, 6.75, 7.55)])
    add_wall_x(mb_w, -31.54, -31.518, -6.45, +15.51, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+0.80, +13.60, 6.95, 7.75)])
    # Level 2 Ceiling Plaster (Main Bar, NW Wing, SW Wing)
    mb_w.add_box(-9.56, +15.50, -31.50, +33.68, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-15.00, -9.56 - GAP, +9.16, +33.66, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-15.50, -9.56 - GAP, -27.38, -15.02, zc - 0.024, zc - GAP, mats["ceil_white"])
    # North Link L2 Liners & Lower Ceiling Plaster (Z=4.42..8.30 m)
    add_wall_y(mb_w, -9.89, -9.868, +34.02, +43.07, zf + GAP, zc_link - 0.026, mats["drywall"],
               openings=[(+35.5, +41.5, 6.10, 6.90)])
    add_wall_y(mb_w, +15.518, +15.54, +34.02, +43.07, zf + GAP, zc_link - 0.026, mats["drywall"],
               openings=[(+35.5, +41.5, 6.10, 6.90)])
    add_wall_x(mb_w, +43.058, +43.08, -9.86, +15.51, zf + GAP, zc_link - 0.026, mats["drywall"])
    mb_w.add_box(-9.86, +15.50, +34.04, +43.05, zc_link - 0.024, zc_link - GAP, mats["ceil_white"])

    # =========================================================================
    # 2. DOUBLE-LOADED RESEARCH CORRIDOR (X=+0.50..+3.50, Y=-31.48..+33.90, int_09!)
    # =========================================================================
    mb_w.add_box(+0.52, +3.48, -31.48, +33.68, zf + GAP, zf + 0.014, mats["terrazzo"])
    w_doors = [(-18.0, -16.0, zf, zf + 2.38), (-2.0, +0.0, zf, zf + 2.38),
               (+12.0, +14.0, zf, zf + 2.38), (+26.0, +28.0, zf, zf + 2.38)]
    e_doors = [(-22.0, -20.0, zf, zf + 2.38), (-4.0, -2.0, zf, zf + 2.38),
               (+18.4, +20.8, zf, zf + 2.38), (+26.0, +28.0, zf, zf + 2.38)]
    add_wall_y(mb_w, +0.32, +0.50, -31.48, +33.68, zf + GAP, zc - 0.026, mats["drywall"], openings=w_doors)
    add_wall_y(mb_w, +3.50, +3.68, -31.48, +33.68, zf + GAP, zc - 0.026, mats["drywall"], openings=e_doors)
    # Proud Walnut Corridor Door Casings & Continuous White Baseboards cut cleanly around doorways!
    for dy0, dy1, _, dz1 in w_doors:
        mb_w.add_box(+0.504, +0.535, dy0 - 0.07, dy0, zf + 0.018, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+0.504, +0.535, dy1, dy1 + 0.07, zf + 0.018, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+0.504, +0.535, dy0 - 0.07, dy1 + 0.07, dz1, dz1 + 0.07, mats["walnut"])
    for dy0, dy1, _, dz1 in e_doors:
        mb_w.add_box(+3.465, +3.496, dy0 - 0.07, dy0, zf + 0.018, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+3.465, +3.496, dy1, dy1 + 0.07, zf + 0.018, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+3.465, +3.496, dy0 - 0.07, dy1 + 0.07, dz1, dz1 + 0.07, mats["walnut"])
    for ya, yb in ((-31.40, -18.10), (-15.90, -2.10), (+0.10, +11.90), (+14.10, +25.90), (+28.10, +33.62)):
        mb_w.add_box(+0.504, +0.528, ya, yb, zf + 0.018, zf + 0.13, mats["trim_white"])
    for ya, yb in ((-31.40, -22.10), (-19.90, -4.10), (-1.90, +18.30), (+20.90, +25.90), (+28.10, +33.62)):
        mb_w.add_box(+3.472, +3.496, ya, yb, zf + 0.018, zf + 0.13, mats["trim_white"])
    # Framed L2 Research Wing Directory (East wall facing -X: +Y is LEFT!) & Carbohydrate Poster (West wall facing +X: -Y is LEFT!)
    mb_f.add_box(+3.42, +3.49, +8.40, +11.60, zf + 1.15, zf + 2.85, mats["brass"])
    mb_f.add_quad((+3.414, +11.52, zf + 1.22), (+3.414, +8.48, zf + 1.22),
                  (+3.414, +8.48, zf + 2.78), (+3.414, +11.52, zf + 2.78), mats["tex_dir_l2"])
    mb_f.add_box(+0.51, +0.58, +4.40, +6.90, zf + 1.10, zf + 2.85, mats["walnut"])
    mb_f.add_quad((+0.586, +4.48, zf + 1.17), (+0.586, +6.82, zf + 1.17),
                  (+0.586, +6.82, zf + 2.78), (+0.586, +4.48, zf + 2.78), mats["tex_poster_carb"])
    # Suspended Glowing Red EXIT Signs & Recessed Cool-White Corridor LED Troffers!
    for ey in (+14.2, -10.5):
        mb_f.add_box(+1.55, +2.45, ey - 0.04, ey + 0.04, zf + 3.05, zf + 3.42, mats["iron_black"])
        mb_f.add_quad((+1.60, ey - 0.045, zf + 3.10), (+2.40, ey - 0.045, zf + 3.10),
                      (+2.40, ey - 0.045, zf + 3.37), (+1.60, ey - 0.045, zf + 3.37), mats["tex_exit"])
        mb_f.add_quad((+2.40, ey + 0.045, zf + 3.10), (+1.60, ey + 0.045, zf + 3.10),
                      (+1.60, ey + 0.045, zf + 3.37), (+2.40, ey + 0.045, zf + 3.37), mats["tex_exit"])
        for rx in (+1.72, +2.28):
            mb_f.add_cyl_z(rx, ey, zf + 3.424, zc - 0.03, 0.010, mats["iron_black"], segs=6)
    for cy in range(-26, +32, 6):
        _add_troffer(mb_f, +2.00, float(cy), zc, mats, sx=0.70, sy=1.35)

    # =========================================================================
    # 3. WHISTLER CENTER WET BIOCHEMISTRY & CARBOHYDRATE LAB (X=-15.0..+0.30, Y=+8.5..+33.6, int_10!)
    # =========================================================================
    add_wall_x(mb_w, +8.32, +8.50, -9.56, +0.30, zf + GAP, zc - 0.026, mats["drywall"])
    # Lab VCT floor (respecting open NW Stairwell shaft X=-15.00..-10.16, Y=+24.16..+27.84!)
    mb_w.add_box(-9.54, +0.30, +8.52, +33.64, zf + GAP, zf + 0.014, mats["lab_vct"])
    mb_w.add_box(-15.00, -9.56, +9.18, +24.14, zf + GAP, zf + 0.014, mats["lab_vct"])
    mb_w.add_box(-15.00, -9.56, +27.86, +33.64, zf + GAP, zf + 0.014, mats["lab_vct"])
    # Grounded 1.05 m Oak & Black-Iron Safety Guardrail completely enclosing ALL 3 non-entry sides of L2 NW Stairwell Opening!
    for gx, gy in ((-10.14, +24.08), (-10.14, +27.92), (-14.94, +24.08), (-14.94, +27.92)):
        mb_f.add_box(gx - 0.045, gx + 0.045, gy - 0.045, gy + 0.045, zf + 0.018, zf + 1.08, mats["oak"])
    for gy in (+24.08, +27.92):
        mb_f.add_box(-14.89, -10.19, gy - 0.035, gy + 0.035, zf + 1.00, zf + 1.06, mats["oak"])
        for px in [-14.40 + k * 0.46 for k in range(9)]:
            mb_f.add_cyl_z(px, gy, zf + 0.018, zf + 0.996, 0.016, mats["iron_black"], segs=8)
    # West closing guardrail segment (X=-14.94) + East return tabs joining diagonal stair handrails cleanly (zero corner gap!)
    mb_f.add_box(-14.975, -14.905, +24.13, +27.87, zf + 1.00, zf + 1.06, mats["oak"])
    for py in [+24.60 + k * 0.54 for k in range(6)]:
        mb_f.add_cyl_z(-14.94, py, zf + 0.018, zf + 0.996, 0.016, mats["iron_black"], segs=8)
    mb_f.add_box(-10.175, -10.105, +24.13, +24.585, zf + 1.00, zf + 1.06, mats["oak"])
    mb_f.add_box(-10.175, -10.105, +27.415, +27.87, zf + 1.00, zf + 1.06, mats["oak"])
    # Continuous White Baseboards & Lab-side Walnut Door Casings in Wet Biochemistry Lab (int_10!)
    mb_w.add_box(-9.52, +0.30, +8.504, +8.528, zf + 0.018, zf + 0.13, mats["trim_white"])
    for ya, yb in ((+8.54, +11.90), (+14.10, +25.90), (+28.10, +33.62)):
        mb_w.add_box(+0.292, +0.316, ya, yb, zf + 0.018, zf + 0.13, mats["trim_white"])
    for dy0, dy1 in ((+12.0, +14.0), (+26.0, +28.0)):
        mb_w.add_box(+0.285, +0.316, dy0 - 0.07, dy0, zf + 0.018, zf + 2.38 - GAP, mats["walnut"])
        mb_w.add_box(+0.285, +0.316, dy1, dy1 + 0.07, zf + 0.018, zf + 2.38 - GAP, mats["walnut"])
        mb_w.add_box(+0.285, +0.316, dy0 - 0.07, dy1 + 0.07, zf + 2.38, zf + 2.45, mats["walnut"])
    # 3 Long Articulated Black-Epoxy Wet-Lab Island Benches w/ Doors, Stainless Pulls, Reagent Racks, Bottles & Lab Stools!
    for by in (+12.4, +17.6, +22.8):
        _add_lab_base(mb_l, -8.60, -2.40, by - 0.68, by + 0.68, zf, mats, n_bays=6)
        mb_l.add_box(-8.66, -2.34, by - 0.74, by + 0.74, zf + 0.884, zf + 0.94, mats["epoxy_black"])
        # Central overhead double-tier steel & epoxy reagent shelf rack (clean segmented posts!)
        for rx in (-8.20, -5.50, -2.80):
            mb_l.add_box(rx - 0.035, rx + 0.035, by - 0.04, by + 0.04, zf + 0.944, zf + 1.316, mats["iron_black"])
            mb_l.add_box(rx - 0.035, rx + 0.035, by - 0.04, by + 0.04, zf + 1.359, zf + 1.656, mats["iron_black"])
        for rz in (zf + 1.32, zf + 1.66):
            mb_l.add_box(-8.40, -2.60, by - 0.18, by + 0.18, rz, rz + 0.035, mats["epoxy_black"])
        # Cobalt-blue & amber glass reagent bottles + compound microscopes + analytical balances!
        for k in range(8):
            bx = -7.85 + k * 0.68
            if abs(bx - (-5.50)) < 0.16: bx += 0.22
            bm = mats["reagent_blue"] if k % 2 == 0 else mats["reagent_amber"]
            mb_l.add_cyl_z(bx, by, zf + 1.359, zf + 1.56, 0.055, bm, segs=10, r_top=0.022)
            mb_l.add_cyl_z(bx + 0.14, by, zf + 1.699, zf + 1.88, 0.048, mats["porcelain"] if k % 3 == 0 else bm, segs=10, r_top=0.020)
        for mx in (-7.40, -4.10):
            # Articulated compound optical microscope (base, stage, angled arm, binocular tube!)
            mb_l.add_box(mx - 0.14, mx + 0.14, by - 0.56, by - 0.34, zf + 0.944, zf + 0.99, mats["porcelain"])
            mb_l.add_box(mx - 0.04, mx + 0.04, by - 0.39, by - 0.34, zf + 0.994, zf + 1.24, mats["iron_black"])
            mb_l.add_cyl_z(mx, by - 0.46, zf + 1.12, zf + 1.34, 0.026, mats["chrome"], segs=10)
        for sx in (-7.50, -5.50, -3.50):
            add_lab_stool(mb_l, sx, by - 1.15, zf + 0.018, mats["seat_charcoal"], mats["chrome"])
            add_lab_stool(mb_l, sx, by + 1.15, zf + 0.018, mats["seat_charcoal"], mats["chrome"])
    # 4 Walk-In Articulated Chemical Fume Hoods along East Wet-Lab Wall (X=-0.85..+0.28, facing West!)
    for fy0 in (+14.8, +17.5, +20.2, +22.9):
        _add_fume_hood(mb_l, -0.85, +0.28, fy0, fy0 + 2.20, zf + 0.018, True, mats)
    # 100% Connected Green OSHA Emergency Safety Shower & Eyewash Station at (-1.55, +29.5)!
    mb_l.add_cyl_z(-1.55, +29.50, zf + 0.018, zc - 0.03, 0.032, mats["osha_green"], segs=10)
    mb_l.add_cyl_x(-2.05, -1.586, +29.50, zf + 2.38, 0.024, mats["osha_green"], segs=8)
    mb_l.add_cyl_z(-2.02, +29.50, zf + 2.21, zf + 2.352, 0.14, mats["osha_yellow"], segs=14, r_top=0.04)
    mb_l.add_cyl_z(-1.82, +29.50, zf + 1.02, zf + 1.12, 0.16, mats["osha_yellow"], segs=14, r_top=0.18)
    mb_l.add_cyl_x(-1.636, -1.586, +29.50, zf + 1.04, 0.020, mats["osha_green"], segs=8)
    # Framed BSL-2 Biosafety Chart & Periodic Table of Elements on South Wet-Lab Wall (Y=+8.52, facing +Y: +X is LEFT!)
    mb_f.add_box(-8.60, -5.60, +8.51, +8.58, zf + 1.35, zf + 3.05, mats["iron_black"])
    mb_f.add_quad((-5.68, +8.586, zf + 1.42), (-8.52, +8.586, zf + 1.42),
                  (-8.52, +8.586, zf + 2.98), (-5.68, +8.586, zf + 2.98), mats["tex_biosafety"])
    mb_f.add_box(-4.60, -1.00, +8.51, +8.58, zf + 1.35, zf + 3.15, mats["walnut"])
    mb_f.add_quad((-1.08, +8.586, zf + 1.42), (-4.52, +8.586, zf + 1.42),
                  (-4.52, +8.586, zf + 3.08), (-1.08, +8.586, zf + 3.08), mats["tex_periodic"])
    for lx in (-12.0, -5.5, -1.8):
        for ly in (+12.4, +18.0, +23.5, +30.0):
            _add_troffer(mb_f, lx, ly, zc, mats, sx=1.35, sy=0.60)

    # =========================================================================
    # 4. FOOD SCIENCE & AGRONOMY ANALYTICAL HPLC LAB (X=+3.70..+15.50, Y=-31.48..+13.86, int_11!)
    # =========================================================================
    add_wall_x(mb_w, +13.86, +14.04, +3.70, +15.50, zf + GAP, zc - 0.026, mats["drywall"])
    mb_w.add_box(+3.70, +15.48, -31.48, +13.84, zf + GAP, zf + 0.014, mats["lab_vct"])
    # Continuous White Baseboards & Lab-side Walnut Door Casings in Analytical HPLC Lab (int_11!)
    mb_w.add_box(+3.70, +15.48, +13.83, +13.855, zf + 0.018, zf + 0.13, mats["trim_white"])
    mb_w.add_box(+15.49, +15.514, -31.44, +13.82, zf + 0.018, zf + 0.13, mats["trim_white"])
    for ya, yb in ((-31.40, -22.10), (-19.90, -4.10), (-1.90, +4.50), (+10.0, +13.82)):
        mb_w.add_box(+3.684, +3.708, ya, yb, zf + 0.018, zf + 0.13, mats["trim_white"])
    for dy0, dy1 in ((-22.0, -20.0), (-4.0, -2.0)):
        mb_w.add_box(+3.684, +3.715, dy0 - 0.07, dy0, zf + 0.018, zf + 2.38 - GAP, mats["walnut"])
        mb_w.add_box(+3.684, +3.715, dy1, dy1 + 0.07, zf + 0.018, zf + 2.38 - GAP, mats["walnut"])
        mb_w.add_box(+3.684, +3.715, dy0 - 0.07, dy1 + 0.07, zf + 2.38, zf + 2.45, mats["walnut"])
    # 3 Articulated Analytical Instrument Benches w/ Doors, Pulls, Stacked Stainless HPLC/MS Towers & Glowing Monitors!
    for by in (-15.5, -7.2, +1.2):
        _add_lab_base(mb_l, +5.80, +13.40, by - 0.65, by + 0.65, zf, mats, n_bays=7)
        mb_l.add_box(+5.74, +13.46, by - 0.71, by + 0.71, zf + 0.884, zf + 0.94, mats["epoxy_black"])
        for hx in (+7.20, +11.60):
            # 3-Tier Modular Stainless HPLC / LC-MS Instrument Stack + Solvent Bottles on Top!
            for tier, (tz0, tz1, tm) in enumerate([(0.944, 1.18, mats["stainless"]), (1.186, 1.42, mats["porcelain"]), (1.426, 1.66, mats["stainless"])]):
                mb_l.add_box(hx - 0.36, hx + 0.36, by - 0.34, by + 0.34, zf + tz0, zf + tz1, tm)
                mb_l.add_box(hx - 0.28, hx + 0.28, by - 0.352, by - 0.342, zf + tz0 + 0.04, zf + tz1 - 0.04, mats["lab_slate"])
            for bx, rm in ((hx - 0.16, mats["reagent_blue"]), (hx + 0.16, mats["reagent_amber"])):
                mb_l.add_cyl_z(bx, by, zf + 1.664, zf + 1.88, 0.062, rm, segs=10, r_top=0.024)
            # Paired Glowing HPLC Chromatogram Monitor beside each instrument stack!
            mx = hx + 0.88
            mb_l.add_cyl_z(mx, by, zf + 0.944, zf + 1.12, 0.028, mats["iron_black"], segs=8)
            mb_l.add_box(mx - 0.42, mx + 0.42, by - 0.03, by + 0.03, zf + 1.124, zf + 1.66, mats["iron_black"])
            mb_l.add_quad((mx - 0.39, by - 0.036, zf + 1.15), (mx + 0.39, by - 0.036, zf + 1.15),
                          (mx + 0.39, by - 0.036, zf + 1.63), (mx - 0.39, by - 0.036, zf + 1.63), mats["tex_hplc"])
            add_lab_stool(mb_l, mx, by - 1.10, zf + 0.018, mats["seat_charcoal"], mats["chrome"])
    # 2 Chemical Fume Hoods along West HPLC Core Wall (X=+3.72..+4.82, facing East!)
    for fy0 in (+4.6, +7.6):
        _add_fume_hood(mb_l, +3.72, +4.82, fy0, fy0 + 2.20, zf + 0.018, False, mats)
    # TRUE HOLLOW RECESSED BLACK-EPOXY LAB SINK STATION w/ Gooseneck Faucet & Pegboard (North HPLC Wall Y=+12.90..+13.82!)
    mb_l.add_box(+7.60, +11.80, +12.90, +13.82, zf + 0.018, zf + 0.72, mats["lab_slate"])
    mb_l.add_box(+7.56, +9.18, +12.86, +13.84, zf + 0.884, zf + 0.94, mats["epoxy_black"])
    mb_l.add_box(+10.22, +11.84, +12.86, +13.84, zf + 0.884, zf + 0.94, mats["epoxy_black"])
    mb_l.add_box(+9.184, +10.216, +12.86, +13.08, zf + 0.884, zf + 0.94, mats["epoxy_black"])
    mb_l.add_box(+9.184, +10.216, +13.62, +13.84, zf + 0.884, zf + 0.94, mats["epoxy_black"])
    # True 14 cm hollow black-epoxy sink basin walls + chrome drain + tall gooseneck faucet!
    mb_l.add_box(+9.19, +10.21, +13.084, +13.616, zf + 0.74, zf + 0.76, mats["epoxy_black"])
    mb_l.add_box(+9.19, +9.22, +13.084, +13.616, zf + 0.764, zf + 0.88, mats["epoxy_black"])
    mb_l.add_box(+10.18, +10.21, +13.084, +13.616, zf + 0.764, zf + 0.88, mats["epoxy_black"])
    mb_l.add_box(+9.224, +10.176, +13.084, +13.114, zf + 0.764, zf + 0.88, mats["epoxy_black"])
    mb_l.add_box(+9.224, +10.176, +13.586, +13.616, zf + 0.764, zf + 0.88, mats["epoxy_black"])
    mb_l.add_cyl_z(+9.70, +13.35, zf + 0.764, zf + 0.772, 0.042, mats["chrome"], segs=12)
    mb_l.add_cyl_z(+9.70, +13.72, zf + 0.944, zf + 1.38, 0.016, mats["chrome"], segs=10)
    mb_l.add_cyl_y(+9.70, +13.40, +13.71, zf + 1.36, 0.014, mats["chrome"], segs=8)
    mb_l.add_box(+9.10, +10.30, +13.78, +13.83, zf + 1.50, zf + 2.30, mats["lab_slate"])  # Lab glassware drying pegboard!
    for hx in (+6.5, +12.2):
        for hy in (-22.0, -13.0, -4.0, +4.5, +11.0):
            _add_troffer(mb_f, hx, hy, zc, mats, sx=1.35, sy=0.60)

    # =========================================================================
    # 5. GRADUATE COLLOQUIUM SUITE & FACULTY OFFICES (X=-9.56..+0.30, Y=-31.48..+8.30, int_12!)
    # =========================================================================
    add_wall_x(mb_w, -4.36, -4.18, -9.56, +0.30, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-3.2, -1.4, zf, zf + 2.38)])
    mb_w.add_box(-9.54, +0.30, -31.48, -4.38, zf + GAP, zf + 0.014, mats["carpet_slate"])
    mb_w.add_box(-9.54, +0.30, -4.16, +8.30, zf + GAP, zf + 0.014, mats["carpet_slate"])
    # Sleek Rectangular Graduate Colloquium 10-Seat Walnut Conference Table (2.0 m x 4.6 m: X=-5.50..-3.50, Y=+0.40..+5.00)
    mb_f.add_box(-5.50, -3.50, +0.40, +5.00, zf + 0.72, zf + 0.78, mats["walnut"])
    for lx in (-5.10, -3.90):
        for ly in (+1.20, +4.20):
            mb_f.add_cyl_z(lx, ly, zf + 0.018, zf + 0.716, 0.060, mats["iron_black"], segs=10)
    for cy in (+1.20, +2.70, +4.20):
        add_swivel_chair(mb_f, -6.02, cy, zf + 0.018, -90.0, mats["seat_crimson"], mats["chrome"])
        add_swivel_chair(mb_f, -2.98, cy, zf + 0.018, +90.0, mats["seat_crimson"], mats["chrome"])
    add_swivel_chair(mb_f, -4.50, -0.14, zf + 0.018, 0.0, mats["seat_crimson"], mats["chrome"])
    add_swivel_chair(mb_f, -4.50, +5.54, zf + 0.018, 180.0, mats["seat_crimson"], mats["chrome"])
    # Dress Sleek Colloquium Conference Table w/ 3 Open Laptops, Notebooks & Brushed-Stainless Coffee Carafe!
    for lx, ly in ((-5.02, +1.50), (-3.98, +2.70), (-5.02, +3.90)):
        mb_f.add_box(lx - 0.16, lx + 0.16, ly - 0.12, ly + 0.12, zf + 0.784, zf + 0.802, mats["iron_black"])
        mb_f.add_box(lx - 0.16, lx + 0.16, ly + 0.10, ly + 0.12, zf + 0.806, zf + 1.00, mats["iron_black"])
        mb_f.add_box(lx + 0.24, lx + 0.44, ly - 0.13, ly + 0.13, zf + 0.784, zf + 0.804, mats["brass"])
    mb_f.add_cyl_z(-4.50, +2.70, zf + 0.784, zf + 1.06, 0.085, mats["stainless"], segs=12, r_top=0.068)
    mb_f.add_cyl_z(-4.50, +2.70, zf + 1.064, zf + 1.10, 0.072, mats["iron_black"], segs=12)
    # 4 Visible Recessed LED Troffers cleanly illuminating the Graduate Colloquium Suite ceiling (int_12!)
    for tx in (-6.2, -2.8):
        for ty in (+1.6, +4.8):
            _add_troffer(mb_f, tx, ty, zc, mats, sx=1.30, sy=0.60)
    # Continuous White Baseboards around Colloquium Room
    mb_w.add_box(-9.53, +0.30, +8.28, +8.305, zf + 0.018, zf + 0.13, mats["trim_white"])
    mb_w.add_box(-9.56, -9.535, -4.14, +8.26, zf + 0.018, zf + 0.13, mats["trim_white"])
    # Framed Colloquium Seminar Whiteboard on North Wall (Y=+8.24, facing -Y: -X is LEFT!) + Stocked Bookcases!
    mb_f.add_box(-7.20, -1.80, +8.23, +8.30, zf + 1.15, zf + 2.85, mats["walnut"])
    mb_f.add_quad((-7.12, +8.224, zf + 1.22), (-1.88, +8.224, zf + 1.22),
                  (-1.88, +8.224, zf + 2.78), (-7.12, +8.224, zf + 2.78), mats["tex_colloquium"])
    _add_bookcase(mb_f, -0.22, +0.28, +1.50, +5.50, zf + 0.018, mats, seed=3)
    _add_bookcase(mb_f, -0.22, +0.28, -2.80, +0.60, zf + 0.018, mats, seed=9)
    # Faculty Research Offices (South of Colloquium, SW Wing, NE Suite & North Link L2 -> 100% populated plan_02!)
    _add_exec_desk(mb_f, -5.20, -10.0, zf + 0.018, True, mats)
    _add_exec_desk(mb_f, -5.20, -19.5, zf + 0.018, True, mats)
    _add_exec_desk(mb_f, -12.6, -21.0, zf + 0.018, True, mats)
    _add_exec_desk(mb_f, +8.20, +27.5, zf + GAP,   True, mats)
    _add_exec_desk(mb_f, +12.4, +27.5, zf + GAP,   True, mats)
    _add_exec_desk(mb_f, -4.20, +38.2, zf + GAP,   False, mats)
    _add_exec_desk(mb_f, +4.20, +38.2, zf + GAP,   False, mats)
    _add_bookcase(mb_f, -0.22, +0.28, -14.50, -10.50, zf + 0.018, mats, seed=15)
    _add_bookcase(mb_f, +14.95, +15.45, +24.0, +30.5, zf + GAP, mats, seed=21)
    for fx, fy in ((-4.5, +2.7), (-4.5, -10.0), (-4.5, -19.5)):
        _add_drum(mb_f, fx, fy, zc - 0.026, mats, r=0.28)
    for fx in (-4.2, +4.2):
        _add_drum(mb_f, fx, +38.2, zc_link - 0.026, mats, r=0.26)

    # =========================================================================
    # 6. 2F 4-WALL SUBWAY-TILED HOLLOW-SINK ADA RESTROOM (X=+7.20..+15.50, Y=+14.06..+21.36)
    # =========================================================================
    add_wall_y(mb_w, +7.00, +7.18, +14.06, +21.36, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+19.85, +20.95, zf, zf + 2.26)])
    add_wall_x(mb_w, +21.38, +21.56, +3.70, +15.50, zf + GAP, zc - 0.026, mats["drywall"])
    add_ada_restroom(mb_w, mb_f, +7.20, +15.50, +14.06, +21.36, zf, zc, mats,
                     win_y0=+14.8, win_y1=+20.8, win_z0=6.75, win_z1=7.55)

    # Invisible Native Cycles AREA Lights for ALL Level 2 Spaces!
    for nm, x, y, z, sx, sy, en, col in [
        ("WSLR_Lt_L2_Corr_N", +2.0, +15.0, zc - 0.25, 2.2, 18.0, 440.0, (0.98, 0.99, 1.00)),
        ("WSLR_Lt_L2_Corr_S", +2.0, -14.0, zc - 0.25, 2.2, 18.0, 440.0, (0.98, 0.99, 1.00)),
        ("WSLR_Lt_L2_Wet_N",  -5.5, +22.0, zc - 0.25, 8.0, 9.0,  620.0, (0.97, 0.99, 1.00)),
        ("WSLR_Lt_L2_Wet_S",  -5.5, +13.0, zc - 0.25, 8.0, 7.0,  580.0, (0.97, 0.99, 1.00)),
        ("WSLR_Lt_L2_HPLC_N", +9.6, +3.0,  zc - 0.25, 8.5, 9.0,  600.0, (0.97, 0.99, 1.00)),
        ("WSLR_Lt_L2_HPLC_S", +9.6, -12.0, zc - 0.25, 8.5, 10.0, 580.0, (0.97, 0.99, 1.00)),
        ("WSLR_Lt_L2_Colloq", -4.5, +2.7,  zc - 0.25, 6.5, 7.5,  520.0, (1.00, 0.96, 0.90)),
        ("WSLR_Lt_L2_Off_S",  -4.8, -14.5, zc - 0.25, 6.0, 9.0,  460.0, (1.00, 0.96, 0.90)),
        ("WSLR_Lt_L2_Bath",  +11.4, +17.7, zc - 0.25, 3.6, 4.2,  360.0, (0.98, 0.98, 1.00)),
    ]:
        add_invisible_area_light(nm, coll, root_obj, x, y, z, sx, sy, en, col)

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f, mb_l)]
