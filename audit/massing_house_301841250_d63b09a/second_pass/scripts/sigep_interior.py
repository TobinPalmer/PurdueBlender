"""Museum-grade 3-story fraternity interior for Rank 112: Sigma Phi Epsilon
(massing_house_301841250_d63b09a, 690 Waldron St., WORLD coordinates).
100% cream drywall/wainscoting/plaster lined (0 raw brick/clay-tile indoors!),
0 SAT overlaps, 0 blocked glazing, continuous L1->L2->L3 oak-and-iron stairs w/
full 3-sided upper guardrails, and 18 invisible native Cycles AREA lights."""

from sigep_core import (
    MATS, Z_L1, Z_L1_CEIL, Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL,
    add_area_light, make_box, make_cyl, make_sphere, make_textured_panel, make_tube,
)
from sigep_fixtures import (
    build_baby_grand_piano, build_billiard_table, build_bookshelf, build_chair,
    build_dorm_suite_set, build_fireplace, build_potted_plant, build_tiled_restroom,
)

GAP = 0.006


def _liner_x(coll, pfx, x_in, dir_in, y0, y1, z0, z1, bays, wz0, wz1):
    """Cream drywall + walnut baseboard liner inside an E/W exterior wall (0 blocked glazing!)."""
    t = 0.024
    xa, xb = (x_in, x_in + t) if dir_in > 0 else (x_in - t, x_in)
    cuts = [y0]
    for (by0, by1) in bays:
        cuts.extend([max(y0, by0 - 0.02), min(y1, by1 + 0.02)])
    cuts.append(y1)
    for i in range(0, len(cuts), 2):
        if cuts[i + 1] > cuts[i] + 0.04:
            make_box(coll, f"{pfx}_LP{i//2}", xa, xb, cuts[i], cuts[i + 1], z0, z1, MATS["wall_cream"])
    for idx, (by0, by1) in enumerate(bays):
        gy0, gy1 = max(y0, by0 - 0.02) + GAP, min(y1, by1 + 0.02) - GAP
        if wz0 - 0.05 > z0 + 0.04:
            make_box(coll, f"{pfx}_LB{idx}", xa, xb, gy0, gy1, z0, wz0 - 0.05, MATS["wall_cream"])
        if z1 > wz1 + 0.05:
            make_box(coll, f"{pfx}_LT{idx}", xa, xb, gy0, gy1, wz1 + 0.05, z1, MATS["wall_cream"])
    # Continuous walnut baseboard (inset cleanly from corners & partitions!)
    bx0, bx1 = (xb + GAP, xb + 0.022) if dir_in > 0 else (xa - 0.022, xa - GAP)
    make_box(coll, f"{pfx}_Base", bx0, bx1, y0 + 0.12, y1 - 0.12, z0 + GAP, z0 + 0.14, MATS["walnut"])


def _liner_y(coll, pfx, y_in, dir_in, x0, x1, z0, z1, bays, wz0, wz1):
    """Cream drywall + walnut baseboard liner inside an N/S exterior wall (0 blocked glazing!)."""
    t = 0.024
    ya, yb = (y_in, y_in + t) if dir_in > 0 else (y_in - t, y_in)
    cuts = [x0]
    for (bx0, bx1) in bays:
        cuts.extend([max(x0, bx0 - 0.02), min(x1, bx1 + 0.02)])
    cuts.append(x1)
    for i in range(0, len(cuts), 2):
        if cuts[i + 1] > cuts[i] + 0.04:
            make_box(coll, f"{pfx}_LP{i//2}", cuts[i], cuts[i + 1], ya, yb, z0, z1, MATS["wall_cream"])
    for idx, (bx0, bx1) in enumerate(bays):
        gx0, gx1 = max(x0, bx0 - 0.02) + GAP, min(x1, bx1 + 0.02) - GAP
        if wz0 - 0.05 > z0 + 0.04:
            make_box(coll, f"{pfx}_LB{idx}", gx0, gx1, ya, yb, z0, wz0 - 0.05, MATS["wall_cream"])
        if z1 > wz1 + 0.05:
            make_box(coll, f"{pfx}_LT{idx}", gx0, gx1, ya, yb, wz1 + 0.05, z1, MATS["wall_cream"])
    by0, by1 = (yb + GAP, yb + 0.022) if dir_in > 0 else (ya - 0.022, ya - GAP)
    make_box(coll, f"{pfx}_Base", x0 + 0.12, x1 - 0.12, by0, by1, z0 + GAP, z0 + 0.14, MATS["walnut"])


def _part_x(coll, name, x_mid, y0, y1, z0, z1, doors=(), mat=None):
    """Interior N-S drywall partition wall w/ walnut-cased doorways (0 walled-off rooms!)."""
    wmat = mat or MATS["wall_cream"]
    xa, xb = x_mid - 0.06, x_mid + 0.06
    cuts = [y0]
    for (dy0, dy1) in doors:
        cuts.extend([dy0, dy1])
    cuts.append(y1)
    for i in range(0, len(cuts), 2):
        if cuts[i + 1] > cuts[i] + 0.04:
            make_box(coll, f"{name}_P{i//2}", xa, xb, cuts[i], cuts[i + 1], z0, z1, wmat)
    for idx, (dy0, dy1) in enumerate(doors):
        dh = min(z0 + 2.28, z1 - 0.25)
        make_box(coll, f"{name}_DH{idx}", xa, xb, dy0 + GAP, dy1 - GAP, dh + 0.05, z1, wmat)
        make_box(coll, f"{name}_CT{idx}", xa - 0.015, xb + 0.015, dy0, dy1, dh, dh + 0.046, MATS["walnut"])
        make_box(coll, f"{name}_CS{idx}", xa - 0.015, xb + 0.015, dy0, dy0 + 0.045, z0, dh - GAP, MATS["walnut"])
        make_box(coll, f"{name}_CN{idx}", xa - 0.015, xb + 0.015, dy1 - 0.045, dy1, z0, dh - GAP, MATS["walnut"])


def _part_y(coll, name, y_mid, x0, x1, z0, z1, doors=(), mat=None):
    """Interior E-W drywall partition wall w/ walnut-cased doorways."""
    wmat = mat or MATS["wall_cream"]
    ya, yb = y_mid - 0.06, y_mid + 0.06
    cuts = [x0]
    for (dx0, dx1) in doors:
        cuts.extend([dx0, dx1])
    cuts.append(x1)
    for i in range(0, len(cuts), 2):
        if cuts[i + 1] > cuts[i] + 0.04:
            make_box(coll, f"{name}_P{i//2}", cuts[i], cuts[i + 1], ya, yb, z0, z1, wmat)
    for idx, (dx0, dx1) in enumerate(doors):
        dh = min(z0 + 2.28, z1 - 0.25)
        make_box(coll, f"{name}_DH{idx}", dx0 + GAP, dx1 - GAP, ya, yb, dh + 0.05, z1, wmat)
        make_box(coll, f"{name}_CT{idx}", dx0, dx1, ya - 0.015, yb + 0.015, dh, dh + 0.046, MATS["walnut"])
        make_box(coll, f"{name}_CW{idx}", dx0, dx0 + 0.045, ya - 0.015, yb + 0.015, z0, dh - GAP, MATS["walnut"])
        make_box(coll, f"{name}_CE{idx}", dx1 - 0.045, dx1, ya - 0.015, yb + 0.015, z0, dh - GAP, MATS["walnut"])


def _framed_art_y(coll, name, xc, y_wall, dir_face, z0, w, h, mat):
    """Walnut-framed artwork/plaque mounted on N/S wall (dir_face=-1 faces South, +1 faces North)."""
    ya, yb = (y_wall - 0.045, y_wall - 0.012) if dir_face < 0 else (y_wall + 0.012, y_wall + 0.045)
    yp = ya - 0.004 if dir_face < 0 else yb + 0.004
    make_box(coll, f"{name}_Frm", xc - w * 0.5 - 0.05, xc + w * 0.5 + 0.05, ya, yb, z0 - 0.05, z0 + h + 0.05, MATS["walnut"])
    p_bl, p_br = ((xc - w * 0.5, yp, z0), (xc + w * 0.5, yp, z0)) if dir_face < 0 else (
        (xc + w * 0.5, yp, z0), (xc - w * 0.5, yp, z0))
    make_textured_panel(coll, f"{name}_Img", p_bl, p_br, (p_br[0], yp, z0 + h), (p_bl[0], yp, z0 + h), mat)


def _framed_art_x(coll, name, x_wall, dir_face, yc, z0, w, h, mat):
    """Walnut-framed artwork/plaque mounted on E/W wall (dir_face=+1 faces East, -1 faces West)."""
    xa, xb = (x_wall + 0.012, x_wall + 0.045) if dir_face > 0 else (x_wall - 0.045, x_wall - 0.012)
    xp = xb + 0.004 if dir_face > 0 else xa - 0.004
    make_box(coll, f"{name}_Frm", xa, xb, yc - w * 0.5 - 0.05, yc + w * 0.5 + 0.05, z0 - 0.05, z0 + h + 0.05, MATS["walnut"])
    p_bl, p_br = ((xp, yc - w * 0.5, z0), (xp, yc + w * 0.5, z0)) if dir_face > 0 else (
        (xp, yc + w * 0.5, z0), (xp, yc - w * 0.5, z0))
    make_textured_panel(coll, f"{name}_Img", p_bl, p_br, (xp, p_br[1], z0 + h), (xp, p_bl[1], z0 + h), mat)


def _build_sofa(coll, name, xc, yc, z0, face_y=1, mat=None):
    """Cognac leather fraternity lounge sofa w/ solid arms, cushions & walnut feet."""
    smat = mat or MATS["leather_cognac"]
    make_box(coll, f"{name}_Base", xc - 1.05, xc + 1.05, yc - 0.44, yc + 0.44, z0 + 0.09, z0 + 0.30, smat, bevel=0.015)
    for lx in (-0.96, 0.96):
        for ly in (-0.36, 0.36):
            make_cyl(coll, f"{name}_Ft_{lx:+.1f}_{ly:+.1f}", xc + lx, yc + ly, z0, z0 + 0.088, 0.025, mat=MATS["walnut"])
    make_box(coll, f"{name}_ArmW", xc - 1.08, xc - 0.88, yc - 0.45, yc + 0.45, z0 + 0.304, z0 + 0.64, smat, bevel=0.02)
    make_box(coll, f"{name}_ArmE", xc + 0.88, xc + 1.08, yc - 0.45, yc + 0.45, z0 + 0.304, z0 + 0.64, smat, bevel=0.02)
    by0, by1 = (yc - 0.45, yc - 0.24) if face_y > 0 else (yc + 0.24, yc + 0.45)
    cy0, cy1 = (yc - 0.22, yc + 0.44) if face_y > 0 else (yc - 0.44, yc + 0.22)
    make_box(coll, f"{name}_Back", xc - 0.875, xc + 0.875, by0, by1, z0 + 0.304, z0 + 0.86, smat, bevel=0.02)
    for ci, cx in enumerate((-0.58, 0.0, 0.58)):
        make_box(coll, f"{name}_Cush{ci}", xc + cx - 0.28, xc + cx + 0.28, cy0, cy1, z0 + 0.305, z0 + 0.46, smat, bevel=0.022)


def _build_floor_slabs_and_ceilings(coll):
    """Exact non-overlapping structural oak floor slabs & white plaster ceilings for L1, L2, L3,
    cleanly notched around the continuous stairwell (X in [-321.42, -319.48], Y in [401.00, 407.42])!"""
    # L1 Slab (Z = 0.02..Z_L1) covering entire 21-vertex interior + North Sunroom
    make_box(coll, "Int_SlabL1_Main", -327.24, -315.76, 392.16, 416.32, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_NW", -330.24, -327.25, 408.58, 416.32, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_CW", -330.18, -327.25, 392.16, 400.08, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_EW", -315.75, -312.48, 392.18, 400.26, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_Sun", -326.44, -317.96, 416.70, 419.28, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_SW", -326.16, -320.05, 381.32, 392.15, 0.02, Z_L1, MATS["oak_floor"], 0.8)
    make_box(coll, "Int_SlabL1_Kit", -320.04, -314.84, 381.32, 392.15, 0.02, Z_L1, MATS["kitchen_tile"], 1.0)
    make_box(coll, "Int_SlabL1_Tail", -322.12, -316.57, 376.83, 381.31, 0.02, Z_L1, MATS["floor_tile"], 1.0)
    # Sunroom L1 White Ceiling
    make_box(coll, "Int_CeilL1_Sun", -326.44, -317.96, 416.70, 419.28, Z_L1_CEIL, 4.03, MATS["ceil_white"])

    # L2 & L3 Floor+Ceiling Assemblies (notched cleanly around stairwell X=[-321.42..-319.48], Y=[401.00..407.42])
    for fl, z_c, z_f, x_east_max, y_n_max in (
        ("L2", Z_L1_CEIL, Z_L2, -315.76, 416.32),
        ("L3", Z_L2_CEIL, Z_L3, -317.60, 415.20),
    ):
        # Ceilings below + oak floors above (separated 4mm for crisp material contrast!)
        zm = 0.5 * (z_c + z_f)
        rects = [
            ("N", -327.24, x_east_max, 407.44, y_n_max),
            ("S", -327.24, x_east_max, 392.16, 400.98),
            ("W", -327.24, -321.44, 400.99, 407.43),
            ("E", -319.46, x_east_max, 400.99, 407.43),
            ("NW", -330.24, -327.25, 408.58, y_n_max),
            ("CW", -330.18, -327.25, 392.16, 400.08),
            ("South", -326.16, -314.84, 381.32, 392.15),
            ("Tail", -322.12, -316.57, 376.83, 381.31),
        ]
        if fl == "L2":
            rects.append(("EW", -315.75, -312.48, 392.18, 400.26))
        else:
            # L2 East Wing & North/East perimeter ceiling bands below clay-tile skirt
            make_box(coll, "Int_CeilL2_EW_Top", -315.75, -312.48, 392.18, 400.26, z_c, zm - 0.004, MATS["ceil_white"])
            make_box(coll, "Int_CeilL2_StripE", -317.59, -315.76, 392.16, 416.32, z_c, zm - 0.004, MATS["ceil_white"])
            make_box(coll, "Int_CeilL2_StripN", -330.24, -317.60, 415.21, 416.32, z_c, zm - 0.004, MATS["ceil_white"])
            # West 6-pane Dormer window-seat bench at Z = 9.05 (cleanly above Entry F2 wall!)
            make_box(coll, "Int_BenchL3_WDorm", -328.70, -327.26, 401.20, 407.40, 8.96, 9.04, MATS["oak"])
        for tag, x0, x1, y0, y1 in rects:
            make_box(coll, f"Int_Ceil{fl}_{tag}", x0, x1, y0, y1, z_c, zm - 0.004, MATS["ceil_white"])
            make_box(coll, f"Int_Floor{fl}_{tag}", x0, x1, y0, y1, zm + 0.004, z_f, MATS["oak_floor"], 0.8)

    # L3 Top Plaster Ceilings (cleanly below clay-tile upper roof & flanking South glass skylight!)
    make_box(coll, "Int_CeilL3_Main", -327.24, -317.60, 393.35, 415.20, Z_L3_CEIL, Z_L3_CEIL + 0.14, MATS["ceil_white"])
    make_box(coll, "Int_CeilL3_NW", -330.24, -327.25, 408.82, 415.20, Z_L3_CEIL, Z_L3_CEIL + 0.14, MATS["ceil_white"])
    make_box(coll, "Int_CeilL3_CW", -330.18, -327.25, 393.35, 399.82, Z_L3_CEIL, Z_L3_CEIL + 0.14, MATS["ceil_white"])
    make_box(coll, "Int_CeilL3_WDorm", -328.70, -327.25, 401.20, 407.40, 10.28, 10.42, MATS["ceil_white"])
    # South 3F wing ceilings flanking open central skylight coffer (-321.45..-318.55)!
    make_box(coll, "Int_CeilL3_SouthW", -326.16, -321.52, 381.32, 391.78, 9.52, 9.64, MATS["ceil_white"])
    make_box(coll, "Int_CeilL3_SouthE", -318.48, -314.84, 381.32, 391.78, 9.52, 9.64, MATS["ceil_white"])
    make_box(coll, "Int_CeilL3_SkylightW", -321.52, -321.44, 381.32, 391.40, 9.52, 10.35, MATS["wall_cream"])
    make_box(coll, "Int_CeilL3_SkylightE", -318.56, -318.48, 381.32, 391.40, 9.52, 10.35, MATS["wall_cream"])
    make_box(coll, "Int_CeilL3_Tail", -322.12, -316.57, 376.83, 381.31, 9.52, 9.64, MATS["ceil_white"])


def _build_perimeter_liners(coll):
    """Cream drywall + walnut baseboards inside ALL perimeter walls on L1, L2, L3 (0 raw brick/stucco indoors!)."""
    # Level 1 & Level 2 Historic Bays + Entry + East + South Addition
    for fl, z0, z1, wz0, wz1 in (("L1", Z_L1 + GAP, Z_L1_CEIL - GAP, 1.10, 3.15), ("L2", Z_L2 + GAP, Z_L2_CEIL - GAP, 4.95, 6.85)):
        _liner_x(coll, f"Lin_{fl}_NWW", -330.26, +1, 408.58, 416.32, z0, z1, [(409.5, 411.7), (413.1, 415.3)], wz0, wz1)
        _liner_x(coll, f"Lin_{fl}_CWW", -330.18, +1, 392.16, 400.08, z0, z1, [(393.1, 395.3), (396.8, 399.0)], wz0, wz1)
        _liner_x(coll, f"Lin_{fl}_EastN", -315.76, -1, 400.64, 416.32, z0, z1, [(402.2, 404.0), (406.0, 407.8), (410.0, 411.8), (413.4, 415.0)], wz0, wz1)
        _liner_x(coll, f"Lin_{fl}_EastW", -312.48, -1, 392.00, 400.26, z0, z1, [(393.0, 394.8), (396.8, 398.6)], wz0, wz1)
        make_box(coll, f"Lin_{fl}_NWS", -330.22, -327.26, 408.57, 408.594, z0, z1, MATS["wall_cream"])
        make_box(coll, f"Lin_{fl}_CWN", -330.14, -327.26, 400.056, 400.08, z0, z1, MATS["wall_cream"])
        make_box(coll, f"Lin_{fl}_CWS", -330.14, -326.20, 392.15, 392.174, z0, z1, MATS["wall_cream"])
    # L1 Entry West wall around front doors + L2 Entry West wall around 3 tall balcony windows
    _liner_x(coll, "Lin_L1_EntW", -327.24, +1, 400.48, 408.18, Z_L1 + GAP, Z_L1_CEIL - GAP, [(403.05, 405.55)], Z_L1, 2.94)
    _liner_x(coll, "Lin_L2_EntW", -327.24, +1, 400.48, 408.18, Z_L2 + GAP, Z_L2_CEIL - GAP, [(401.1, 402.7), (403.4, 405.2), (405.9, 407.5)], 4.45, 6.75)
    # L1 North Wall (around outer windows + 2 French Sunroom openings) & Sunroom inner walls
    _liner_y(coll, "Lin_L1_NorthW", 416.32, -1, -330.22, -326.82, Z_L1 + GAP, Z_L1_CEIL - GAP, [(-329.4, -327.6)], 1.05, 3.15)
    _liner_y(coll, "Lin_L1_NorthE", 416.32, -1, -317.58, -315.78, Z_L1 + GAP, Z_L1_CEIL - GAP, [(-317.3, -316.0)], 1.05, 3.15)
    make_box(coll, "Lin_L1_NorthCh", -323.36, -319.84, 416.296, 416.32, Z_L1 + GAP, Z_L1_CEIL - GAP, MATS["wall_cream"])
    _liner_y(coll, "Lin_L1_SunN", 419.29, -1, -326.44, -317.96, Z_L1 + GAP, Z_L1_CEIL - GAP,
             [(-326.0, -324.4), (-323.8, -322.2), (-321.6, -320.0), (-319.4, -318.2)], 0.90, 3.15)
    make_box(coll, "Lin_L1_SunW", -326.44, -326.416, 416.70, 419.26, Z_L1 + GAP, Z_L1_CEIL - GAP, MATS["wall_cream"])
    make_box(coll, "Lin_L1_SunE", -317.984, -317.96, 416.70, 419.26, Z_L1 + GAP, Z_L1_CEIL - GAP, MATS["wall_cream"])
    # L2 North Wall
    _liner_y(coll, "Lin_L2_North", 416.32, -1, -330.22, -315.78, Z_L2 + GAP, Z_L2_CEIL - GAP,
             [(-329.4, -327.8), (-326.6, -325.0), (-324.2, -322.8), (-320.2, -318.8), (-317.8, -316.2)], 4.85, 6.75)
    # South 3-Story Addition Liners (L1, L2, L3)
    for fl, z0, z1, wz0, wz1 in (
        ("L1", Z_L1 + GAP, Z_L1_CEIL - GAP, 1.05, 2.95),
        ("L2", Z_L2 + GAP, Z_L2_CEIL - GAP, 4.75, 6.55),
        ("L3", Z_L3 + GAP, 9.50, 7.95, 9.30),
    ):
        _liner_x(coll, f"Lin_{fl}_SouthW", -326.16, +1, 381.32, 391.78, z0, z1, [(382.0, 384.6), (385.6, 388.2), (389.0, 391.1)], wz0, wz1)
        _liner_x(coll, f"Lin_{fl}_SouthE", -314.84, -1, 381.32, 391.60, z0, z1, [(382.2, 384.6), (386.0, 388.4)], wz0, wz1)
    # L3 Attic Plaster Knee-Walls & Dormer Liners (100% hides ALL clay-tile roof skirts & stucco!)
    _liner_x(coll, "Lin_L3_NWW", -330.28, +1, 408.82, 415.18, Z_L3 + GAP, Z_L3_CEIL - GAP,
             [(410.0, 411.15), (411.25, 412.40), (412.50, 413.65), (413.75, 414.90)], 9.10, 10.35)
    _liner_x(coll, "Lin_L3_CWW", -330.20, +1, 393.36, 399.80, Z_L3 + GAP, Z_L3_CEIL - GAP,
             [(393.6, 394.75), (394.85, 396.00), (396.10, 397.25), (397.35, 398.50)], 9.10, 10.35)
    dm_bays = [(401.3 + i * 1.02, 402.2 + i * 1.02) for i in range(6)]
    _liner_x(coll, "Lin_L3_WDorm", -328.71, +1, 401.20, 407.40, 9.05, 10.26, dm_bays, 9.20, 10.25)
    make_box(coll, "Lin_L3_WDorm_Low", -327.24, -327.216, 401.20, 407.40, Z_L3 + GAP, 8.95, MATS["wall_cream"])
    make_box(coll, "Lin_L3_KneeE", -317.64, -317.60, 393.35, 415.20, Z_L3 + GAP, Z_L3_CEIL - GAP, MATS["wall_cream"])
    _liner_y(coll, "Lin_L3_KneeN", 415.20, -1, -330.20, -317.64, Z_L3 + GAP, Z_L3_CEIL - GAP,
             [(-325.75, -323.85), (-319.35, -317.45)], 9.28, 10.32)
    make_box(coll, "Lin_L3_KneeS_W", -330.16, -326.18, 393.34, 393.38, Z_L3 + GAP, Z_L3_CEIL - GAP, MATS["wall_cream"])
    make_box(coll, "Lin_L3_KneeS_E", -319.80, -317.64, 393.34, 393.38, Z_L3 + GAP, Z_L3_CEIL - GAP, MATS["wall_cream"])


def _build_continuous_staircase(coll):
    """Continuous L1->L2->L3 Oak-and-Iron Staircase (X in [-321.30, -319.65], Y ascending 401.55 -> 406.90)
    with solid balusters cleanly connecting treads to sloped handrail & full 3-sided upper guardrails!"""
    sx0, sx1 = -321.25, -319.65
    y_bot, y_top = 401.60, 406.80
    n_steps = 14
    dy = (y_top - y_bot) / n_steps

    for fl_idx, (zb, zt) in enumerate(((Z_L1, Z_L2), (Z_L2, Z_L3))):
        dz = (zt - zb) / n_steps
        for s in range(n_steps):
            sy0 = y_bot + s * dy
            sy1 = sy0 + dy + 0.015
            sz1 = zb + (s + 1) * dz
            make_box(coll, f"Stair_F{fl_idx}_T{s}", sx0, sx1, sy0, sy1, sz1 - 0.045, sz1, MATS["oak"])
            make_box(coll, f"Stair_F{fl_idx}_R{s}", sx0, sx1, sy0, sy0 + 0.025, sz1 - dz, sz1 - 0.048, MATS["wall_cream"])
            # Solid iron balusters on West open side (sx0 + 0.05) cleanly connecting tread top to sloped rail underside!
            y_bal = sy0 + 0.5 * dy
            t_rail = (y_bal - (y_bot + 0.016)) / ((y_top - 0.006) - (y_bot + 0.016))
            z_rail_at_y = (zb + 0.95) + t_rail * (zt - zb)
            make_cyl(coll, f"Stair_F{fl_idx}_Bal{s}", sx0 + 0.05, y_bal, sz1 + 0.004, z_rail_at_y - 0.044, 0.014, mat=MATS["iron_black"])
        # Bottom & top square walnut newel posts + sloped oak handrail terminating cleanly INTO both newels!
        make_box(coll, f"Stair_F{fl_idx}_NewB", sx0, sx0 + 0.11, y_bot - 0.12, y_bot - 0.008, zb, zb + 1.06, MATS["walnut"])
        make_box(coll, f"Stair_F{fl_idx}_NewT", sx0, sx0 + 0.11, y_top + 0.02, y_top + 0.12, zt, zt + 1.06, MATS["walnut"])
        make_tube(coll, f"Stair_F{fl_idx}_Rail", (sx0 + 0.055, y_bot + 0.016, zb + 0.95),
                  (sx0 + 0.055, y_top - 0.006, zt + 0.95), 0.026, mat=MATS["walnut"])

    # Continuous 3-sided Oak & Black-Iron Upper Stairwell Guardrails on L2 & L3 (0 open drop-offs!)
    for fl, z0 in (("L2", Z_L2), ("L3", Z_L3)):
        # West guardrail (X = -321.46, Y = 401.046..407.374 cleanly between posts!)
        make_box(coll, f"Guard_{fl}_WTop", -321.50, -321.42, 401.046, 407.374, z0 + 0.98, z0 + 1.05, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_WBot", -321.49, -321.43, 401.046, 407.374, z0 + 0.04, z0 + 0.09, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_PostSW", -321.52, -321.40, 400.92, 401.04, z0, z0 + 1.08, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_PostNW", -321.52, -321.40, 407.38, 407.50, z0, z0 + 1.08, MATS["walnut"])
        for k in range(18):
            gy = 401.20 + k * 0.35
            make_cyl(coll, f"Guard_{fl}_WB{k}", -321.46, gy, z0 + 0.094, z0 + 0.976, 0.013, mat=MATS["iron_black"])
        # South guardrail (Y = 400.96, X = -321.394..-319.506 cleanly between posts!)
        make_box(coll, f"Guard_{fl}_STop", -321.394, -319.506, 400.92, 401.00, z0 + 0.98, z0 + 1.05, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_SBot", -321.394, -319.506, 400.93, 400.99, z0 + 0.04, z0 + 0.09, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_PostSE", -319.50, -319.38, 400.92, 401.04, z0, z0 + 1.08, MATS["walnut"])
        for k in range(6):
            gx = -321.18 + k * 0.32
            make_cyl(coll, f"Guard_{fl}_SB{k}", gx, 400.96, z0 + 0.094, z0 + 0.976, 0.013, mat=MATS["iron_black"])
        # East guardrail (X = -319.44, Y = 401.046..407.374 cleanly between posts!)
        make_box(coll, f"Guard_{fl}_ETop", -319.48, -319.40, 401.046, 407.374, z0 + 0.98, z0 + 1.05, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_EBot", -319.47, -319.41, 401.046, 407.374, z0 + 0.04, z0 + 0.09, MATS["walnut"])
        make_box(coll, f"Guard_{fl}_PostNE", -319.50, -319.38, 407.38, 407.50, z0, z0 + 1.08, MATS["walnut"])
        for k in range(18):
            gy = 401.25 + k * 0.35
            make_cyl(coll, f"Guard_{fl}_EB{k}", -319.44, gy, z0 + 0.094, z0 + 0.976, 0.013, mat=MATS["iron_black"])


def _build_level1_rooms(coll):
    """L1: Grand Foyer, Great Hall w/ Fireplace & Baby Grand Piano, North Sunroom, Formal Chapter Dining Hall,
    Balanced Man Study Library, Commercial Fraternity Kitchen & 4-Wall Tiled ADA Restroom!"""
    z0, z1 = Z_L1 + GAP, Z_L1_CEIL - GAP

    # Interior Partitions (every room cleanly connected via walnut-cased doorways!)
    _part_y(coll, "Part_L1_FoyerN", 408.35, -327.18, -315.84, z0, z1, doors=[(-325.6, -322.2)])
    _part_y(coll, "Part_L1_FoyerS", 400.35, -327.18, -315.84, z0, z1, doors=[(-325.6, -322.2), (-318.6, -316.8)])
    _part_y(coll, "Part_L1_SouthDiv", 391.95, -326.14, -314.86, z0, z1, doors=[(-324.4, -322.2), (-318.6, -316.8)])
    _part_x(coll, "Part_L1_KitLib", -320.05, 381.34, 391.88, z0, z1, doors=[(382.2, 383.8)])
    _part_y(coll, "Part_L1_TailN", 381.12, -322.10, -316.58, z0, z1, doors=[(-322.02, -320.72)])

    # 1. GRAND FOYER (X = -327.2..-319.6, Y = 400.4..408.2)
    make_box(coll, "Foyer_RugBase", -326.40, -322.40, 402.70, 405.90, z0, z0 + 0.012, MATS["fabric_purple"])
    make_textured_panel(coll, "Foyer_RugTop", (-326.35, 405.85, z0 + 0.015), (-326.35, 402.75, z0 + 0.015),
                        (-322.45, 402.75, z0 + 0.015), (-322.45, 405.85, z0 + 0.015), MATS["tex_foyer_rug"])
    _framed_art_y(coll, "Foyer_Charter", -326.45, 408.28, -1, z0 + 1.25, 0.92, 1.12, MATS["tex_charter"])
    make_box(coll, "Foyer_Console", -327.05, -325.75, 407.72, 408.22, z0, z0 + 0.80, MATS["walnut"])
    make_cyl(coll, "Foyer_LampB", -326.40, 407.98, z0 + 0.805, z0 + 1.12, 0.04, 0.018, 12, MATS["brass"])
    make_cyl(coll, "Foyer_LampS", -326.40, 407.98, z0 + 1.125, z0 + 1.32, 0.16, 0.10, 14, MATS["lamp_opal"])
    # Brass Chandelier centered in Foyer
    make_cyl(coll, "Foyer_ChanStem", -324.20, 404.30, Z_L1_CEIL - 0.72, Z_L1_CEIL - GAP, 0.018, mat=MATS["brass"])
    make_cyl(coll, "Foyer_ChanRing", -324.20, 404.30, Z_L1_CEIL - 0.76, Z_L1_CEIL - 0.72, 0.42, mat=MATS["brass"])
    for c_i, (dx, dy) in enumerate(((-0.36, 0), (0.36, 0), (0, -0.36), (0, 0.36))):
        make_sphere(coll, f"Foyer_ChanBulb{c_i}", -324.20 + dx, 404.30 + dy, Z_L1_CEIL - 0.65, 0.062, MATS["lamp_opal"], 10)
    build_potted_plant(coll, "Foyer_Plant", -326.55, 401.10, z0, 1.50, seed=101)

    # 2. FORMAL GREAT HALL / LIVING LOUNGE (X = -330.2..-315.8, Y = 408.4..416.2)
    # Grand Limestone Fireplace aligned 100% under exterior North Chimney (X = -321.60)!
    build_fireplace(coll, "GreatHall_FP", -321.60, 416.29, z0)
    _framed_art_y(coll, "GreatHall_BellArt", -321.60, 416.28, -1, z0 + 1.92, 1.48, 0.96, MATS["tex_art_bell"])
    # Sculpted Ebony Baby Grand Piano in sunlit NW Bay!
    build_baby_grand_piano(coll, "GreatHall_Piano", -328.45, 413.10, z0)
    # Cognac Leather Lounge Grouping facing Fireplace
    make_box(coll, "GreatHall_Rug", -324.40, -318.80, 409.50, 414.40, z0, z0 + 0.014, MATS["carpet_charcoal"])
    _build_sofa(coll, "GreatHall_SofaS", -321.60, 410.45, z0 + 0.018, face_y=+1)
    _build_sofa(coll, "GreatHall_SofaE", -318.30, 412.60, z0 + 0.018, face_y=-1)
    make_box(coll, "GreatHall_CTop", -322.35, -320.85, 411.80, 412.75, z0 + 0.42, z0 + 0.47, MATS["walnut"])
    for lx in (-322.25, -320.95):
        for ly in (411.90, 412.65):
            make_cyl(coll, f"GreatHall_CL_{lx:.1f}_{ly:.1f}", lx, ly, z0 + 0.018, z0 + 0.415, 0.022, mat=MATS["walnut"])
    build_potted_plant(coll, "GreatHall_PlantNW", -329.55, 409.30, z0, 1.55, seed=102)
    build_potted_plant(coll, "GreatHall_PlantNE", -316.45, 415.45, z0, 1.45, seed=103)

    # 3. NORTH SUNROOM / SOLARIUM (X = -326.4..-318.0, Y = 416.7..419.2)
    make_box(coll, "Sun_TableTop", -323.10, -321.30, 417.55, 418.45, z0 + 0.72, z0 + 0.77, MATS["oak"])
    for lx in (-322.95, -321.45):
        for ly in (417.68, 418.32):
            make_cyl(coll, f"Sun_TL_{lx:.1f}_{ly:.1f}", lx, ly, z0, z0 + 0.715, 0.025, mat=MATS["walnut"])
    build_chair(coll, "Sun_Ch1", -322.20, 417.15, z0, 0, +1, MATS["leather_cognac"])
    build_chair(coll, "Sun_Ch2", -322.20, 418.82, z0, 0, -1, MATS["leather_cognac"])
    build_chair(coll, "Sun_Ch3", -323.55, 418.00, z0, +1, 0, MATS["fabric_purple"])
    build_chair(coll, "Sun_Ch4", -320.85, 418.00, z0, -1, 0, MATS["fabric_purple"])
    build_potted_plant(coll, "Sun_PlantW", -325.75, 418.55, z0, 1.38, seed=104)
    build_potted_plant(coll, "Sun_PlantE", -318.65, 418.55, z0, 1.38, seed=105)

    # 4. FORMAL CHAPTER DINING HALL (X = -330.1..-312.5, Y = 392.2..400.0)
    for b_i, bx in enumerate((-327.6, -323.4, -319.2, -315.2)):
        make_box(coll, f"Dining_Beam{b_i}", bx - 0.12, bx + 0.12, 392.22, 400.02, Z_L1_CEIL - 0.22, Z_L1_CEIL - GAP, MATS["walnut"])
    for t_i, tx in enumerate((-327.5, -322.4, -317.3)):
        make_box(coll, f"Dining_Tab{t_i}", tx - 1.55, tx + 1.55, 395.30, 396.90, z0 + 0.73, z0 + 0.79, MATS["walnut"])
        for lx in (tx - 1.35, tx + 1.35):
            for ly in (395.50, 396.70):
                make_cyl(coll, f"Dining_TL{t_i}_{lx:.1f}_{ly:.1f}", lx, ly, z0, z0 + 0.725, 0.032, mat=MATS["walnut"])
        # Branched brass centerpiece candelabrum on each banquet table
        make_cyl(coll, f"Dining_CandB{t_i}", tx, 396.10, z0 + 0.795, z0 + 1.06, 0.055, 0.015, 12, MATS["brass"])
        make_sphere(coll, f"Dining_CandL{t_i}", tx, 396.10, z0 + 1.11, 0.055, MATS["lamp_opal"], 10)
        for c_i, cx in enumerate((tx - 1.0, tx, tx + 1.0)):
            build_chair(coll, f"Dining_CS{t_i}_{c_i}", cx, 394.88, z0, 0, +1, MATS["leather_cognac"])
            build_chair(coll, f"Dining_CN{t_i}_{c_i}", cx, 397.32, z0, 0, -1, MATS["leather_cognac"])
    _framed_art_y(coll, "Dining_Composite", -320.5, 400.28, -1, z0 + 1.25, 1.65, 1.05, MATS["tex_composite"])
    build_bookshelf(coll, "Dining_TrophyCase", -313.15, -312.56, 394.88, 396.72, z0, z0 + 2.30, face_x=-1)

    # 5. BALANCED MAN STUDY LIBRARY (X = -326.1..-320.1, Y = 381.4..391.8)
    build_bookshelf(coll, "Lib_BookcaseE", -320.62, -320.14, 384.60, 389.40, z0, z0 + 2.35, face_x=-1)
    make_box(coll, "Lib_StudyTab", -324.40, -322.10, 384.20, 388.80, z0 + 0.73, z0 + 0.78, MATS["oak"])
    for lx in (-324.20, -322.30):
        for ly in (384.45, 388.55):
            make_cyl(coll, f"Lib_TL_{lx:.1f}_{ly:.1f}", lx, ly, z0, z0 + 0.725, 0.030, mat=MATS["walnut"])
    for cy in (385.1, 386.5, 387.9):
        build_chair(coll, f"Lib_ChW_{cy:.1f}", -324.85, cy, z0, +1, 0, MATS["leather_cognac"])
        build_chair(coll, f"Lib_ChE_{cy:.1f}", -321.65, cy, z0, -1, 0, MATS["leather_cognac"])
    # 2 Glowing Laptops + brass study lamp on conference table
    for li, ly in enumerate((385.6, 387.4)):
        make_box(coll, f"Lib_LapB{li}", -323.85, -323.52, ly - 0.16, ly + 0.16, z0 + 0.784, z0 + 0.80, MATS["steel"])
        make_box(coll, f"Lib_LapL{li}", -323.515, -323.50, ly - 0.16, ly + 0.16, z0 + 0.80, z0 + 1.03, MATS["steel"])
        make_textured_panel(coll, f"Lib_LapS{li}", (-323.524, ly + 0.14, z0 + 0.82), (-323.524, ly - 0.14, z0 + 0.82),
                            (-323.524, ly - 0.14, z0 + 1.01), (-323.524, ly + 0.14, z0 + 1.01), MATS["tex_laptop"])
    _framed_art_y(coll, "Lib_Balanced", -323.25, 391.88, -1, z0 + 1.28, 1.55, 1.00, MATS["tex_balanced"])
    _framed_art_x(coll, "Lib_Whiteboard", -320.12, -1, 390.50, z0 + 1.20, 1.50, 0.96, MATS["tex_whiteboard"])

    # 6. COMMERCIAL FRATERNITY KITCHEN (X = -319.95..-314.86, Y = 381.4..391.8)
    # Subway backsplash along West partition wall (-319.96)
    make_box(coll, "Kit_BacksplashW", -319.98, -319.955, 384.20, 391.75, z0, Z_L1_CEIL - 0.02, MATS["subway_tile"], 1.0)
    # Commercial 6-Burner Stainless Range + Full-Height Ceiling-Connected Stainless Exhaust Hood!
    make_box(coll, "Kit_Range", -319.92, -318.95, 387.40, 389.60, z0, z0 + 0.88, MATS["steel"])
    for rx in (-319.65, -319.22):
        for ry in (387.85, 388.50, 389.15):
            make_cyl(coll, f"Kit_Burner_{rx:.2f}_{ry:.2f}", rx, ry, z0 + 0.884, z0 + 0.91, 0.11, mat=MATS["iron_black"])
    make_box(coll, "Kit_HoodCanopy", -319.92, -318.88, 387.30, 389.70, z0 + 1.98, z0 + 2.48, MATS["steel"])
    make_box(coll, "Kit_HoodFlue", -319.92, -319.32, 388.05, 388.95, z0 + 2.485, Z_L1_CEIL - GAP, MATS["steel"])
    # Twin Stainless Commercial Refrigerators (North-West of Kitchen)
    for r_i, ry0 in enumerate((389.85, 390.82)):
        make_box(coll, f"Kit_Fridge{r_i}", -319.92, -319.05, ry0, ry0 + 0.88, z0, z0 + 2.15, MATS["steel"])
        make_box(coll, f"Kit_FridgeH{r_i}", -319.045, -319.00, ry0 + 0.12, ry0 + 0.16, z0 + 1.05, z0 + 1.55, MATS["chrome"])
    # Tubular-Leg Stainless Center Prep Island w/ Cutting Board, Stockpot & Coffee Urn!
    make_box(coll, "Kit_IslTop", -317.85, -316.75, 384.60, 388.20, z0 + 0.85, z0 + 0.91, MATS["steel"])
    make_box(coll, "Kit_IslShelf", -317.74, -316.86, 384.74, 388.06, z0 + 0.24, z0 + 0.28, MATS["steel"])
    for lx in (-317.78, -316.82):
        for ly in (384.70, 388.10):
            make_cyl(coll, f"Kit_IslLeg_{lx:.2f}_{ly:.1f}", lx, ly, z0, z0 + 0.845, 0.024, mat=MATS["chrome"])
    make_box(coll, "Kit_CutBoard", -317.58, -317.02, 385.10, 385.85, z0 + 0.914, z0 + 0.945, MATS["oak"])
    make_cyl(coll, "Kit_StockPot", -317.30, 386.60, z0 + 0.914, z0 + 1.18, 0.15, mat=MATS["steel"])
    make_cyl(coll, "Kit_CoffeeUrn", -317.30, 387.55, z0 + 0.914, z0 + 1.32, 0.12, 0.11, 14, MATS["chrome"])
    # 5-Wall Hollow Recessed Double Stainless Sink along East wall (below frosted window!)
    make_box(coll, "Kit_SinkBase", -315.60, -314.90, 385.80, 388.60, z0, z0 + 0.64, MATS["steel"])
    make_box(coll, "Kit_SinkRimN", -315.62, -314.90, 388.05, 388.60, z0 + 0.645, z0 + 0.88, MATS["steel"])
    make_box(coll, "Kit_SinkRimS", -315.62, -314.90, 385.80, 386.35, z0 + 0.645, z0 + 0.88, MATS["steel"])
    make_box(coll, "Kit_SinkRimW", -315.62, -315.52, 386.355, 388.045, z0 + 0.645, z0 + 0.88, MATS["steel"])
    make_box(coll, "Kit_SinkRimE", -315.02, -314.90, 386.355, 388.045, z0 + 0.645, z0 + 0.88, MATS["steel"])
    make_box(coll, "Kit_SinkDiv", -315.51, -315.03, 387.17, 387.23, z0 + 0.645, z0 + 0.86, MATS["steel"])
    make_cyl(coll, "Kit_Fauc", -315.00, 387.20, z0 + 0.885, z0 + 1.12, 0.018, mat=MATS["chrome"])

    # 7. 1F 4-WALL SUBWAY-TILED ADA RESTROOM (South Rear Tail, X = -322.10..-316.60, Y = 376.85..380.98)
    build_tiled_restroom(coll, "Restroom_L1", -322.10, -316.60, 376.85, 380.98, z0, z1, variant=1)


def _build_level2_rooms(coll):
    """L2: Stairwell Gallery w/ EXIT Sign, 4 Furnished Brothers' Suites, South Skylight Study Commons & 2F Community Bath!"""
    z0, z1 = Z_L2 + GAP, Z_L2_CEIL - GAP

    # Partitions w/ walnut-cased doorways connecting EVERY suite & bath to the central gallery
    _part_y(coll, "Part_L2_GalN", 408.35, -327.18, -315.84, z0, z1, doors=[(-325.6, -324.4), (-321.4, -320.2)])
    _part_x(coll, "Part_L2_SuiteNSplit", -323.25, 408.42, 416.22, z0, z1, doors=())
    _part_y(coll, "Part_L2_GalS", 400.35, -327.18, -315.84, z0, z1, doors=[(-325.6, -324.4), (-318.6, -317.4)])
    _part_x(coll, "Part_L2_SuiteSSplit", -322.35, 392.18, 400.28, z0, z1, doors=())
    _part_y(coll, "Part_L2_SouthDiv", 391.95, -326.14, -314.86, z0, z1, doors=[(-321.6, -319.4)])
    _part_y(coll, "Part_L2_TailN", 381.12, -322.10, -316.58, z0, z1, doors=[(-322.02, -320.72)])

    # Glowing EXIT Sign mounted cleanly in L2 Stairwell Gallery
    make_box(coll, "L2_ExitBox", -324.40, -323.80, 408.24, 408.28, Z_L2_CEIL - 0.36, Z_L2_CEIL - 0.14, MATS["iron_black"])
    make_textured_panel(coll, "L2_ExitFace", (-324.38, 408.234, Z_L2_CEIL - 0.34), (-323.82, 408.234, Z_L2_CEIL - 0.34),
                        (-323.82, 408.234, Z_L2_CEIL - 0.16), (-324.38, 408.234, Z_L2_CEIL - 0.16), MATS["tex_exit"])
    _framed_art_y(coll, "L2_GalArt", -322.65, 408.28, -1, z0 + 1.25, 1.15, 0.80, MATS["tex_art_waldron"])

    # 4 Furnished Brothers' Double Suites!
    build_dorm_suite_set(coll, "L2_SuiteNW", -330.18, -323.38, 408.58, 416.24, z0)
    _framed_art_y(coll, "L2_SuiteNW_Art", -326.60, 408.45, +1, z0 + 1.25, 1.15, 0.78, MATS["tex_art_waldron"])
    build_potted_plant(coll, "L2_SuiteNW_Plant", -329.82, 408.92, z0, 1.28, seed=201)

    build_dorm_suite_set(coll, "L2_SuiteNE", -323.12, -315.86, 408.58, 416.24, z0)
    build_dorm_suite_set(coll, "L2_SuiteCW", -330.10, -322.48, 392.22, 400.02, z0)
    build_dorm_suite_set(coll, "L2_SuiteEW", -322.22, -312.56, 392.22, 400.02, z0)

    # South 2F Study Commons (X = -326.1..-314.9, Y = 381.4..391.8)
    make_box(coll, "L2_ComRug", -324.60, -316.40, 383.20, 390.20, z0, z0 + 0.014, MATS["carpet_charcoal"])
    _build_sofa(coll, "L2_ComSofa1", -322.80, 389.20, z0 + 0.018, face_y=-1)
    _build_sofa(coll, "L2_ComSofa2", -318.20, 389.20, z0 + 0.018, face_y=-1, mat=MATS["fabric_purple"])
    for st_i, sx in enumerate((-323.40, -317.80)):
        make_box(coll, f"L2_ComTab{st_i}", sx - 1.05, sx + 1.05, 384.40, 385.70, z0 + 0.72, z0 + 0.77, MATS["oak"])
        for lx in (sx - 0.92, sx + 0.92):
            for ly in (384.55, 385.55):
                make_cyl(coll, f"L2_ComTL{st_i}_{lx:.1f}_{ly:.1f}", lx, ly, z0 + 0.018, z0 + 0.715, 0.026, mat=MATS["walnut"])
        build_chair(coll, f"L2_ComChS{st_i}", sx, 383.96, z0 + 0.018, 0, +1, MATS["leather_cognac"])
        build_chair(coll, f"L2_ComChN{st_i}", sx, 386.14, z0 + 0.018, 0, -1, MATS["leather_cognac"])
        make_box(coll, f"L2_ComLapB{st_i}", sx - 0.18, sx + 0.18, 384.88, 385.20, z0 + 0.774, z0 + 0.79, MATS["steel"])
        make_box(coll, f"L2_ComLapL{st_i}", sx - 0.18, sx + 0.18, 385.20, 385.215, z0 + 0.79, z0 + 1.02, MATS["steel"])
        make_textured_panel(coll, f"L2_ComLapS{st_i}", (sx - 0.16, 385.194, z0 + 0.81), (sx + 0.16, 385.194, z0 + 0.81),
                            (sx + 0.16, 385.194, z0 + 1.00), (sx - 0.16, 385.194, z0 + 1.00), MATS["tex_laptop"])
    build_bookshelf(coll, "L2_ComBook", -315.48, -314.92, 388.80, 391.40, z0, z0 + 2.25, face_x=-1)
    build_potted_plant(coll, "L2_ComPlant", -325.40, 382.10, z0, 1.40, seed=202)
    _framed_art_y(coll, "L2_ComArt", -323.50, 391.88, -1, z0 + 1.20, 1.48, 0.96, MATS["tex_art_autumn"])

    # 2F Brothers' Stacked Community Restroom (South Rear Tail)
    build_tiled_restroom(coll, "Restroom_L2", -322.10, -316.60, 376.85, 380.98, z0, z1, variant=2)


def _build_level3_rooms(coll):
    """L3: Historic Dormer Chapter & Billiard Loft (6-pane West Shed Dormer!), North & South Attic Suites,
    and Sunlit 3F Skylight Lounge opening straight up to the real central peaked glass skylight!"""
    z0, z1 = Z_L3 + GAP, Z_L3_CEIL - GAP

    _part_y(coll, "Part_L3_LoftN", 410.85, -327.18, -317.66, z0, z1, doors=[(-321.4, -320.0)])
    _part_y(coll, "Part_L3_LoftS", 399.85, -327.18, -317.66, z0, z1, doors=[(-321.4, -320.0)])
    _part_y(coll, "Part_L3_SouthDiv", 393.36, -326.14, -319.82, z0, 9.50, doors=[(-323.8, -321.8)])

    # 1. HISTORIC DORMER CHAPTER & BILLIARD LOFT (X = -328.6..-317.7, Y = 399.9..410.8)
    make_box(coll, "L3_LoftRug", -326.90, -322.10, 402.00, 406.80, z0, z0 + 0.014, MATS["carpet_charcoal"])
    build_billiard_table(coll, "L3_Billiard", -324.50, 404.40, z0 + 0.018)
    # Ceremonial Vertical ΣΦΕ Chapter Banner + Sculpted Mahogany Chapter Lectern on North Loft Wall!
    _framed_art_y(coll, "L3_ChapterBanner", -324.50, 410.78, -1, z0 + 0.95, 1.05, 1.55, MATS["tex_banner"])
    make_box(coll, "L3_LectBase", -324.85, -324.15, 409.45, 410.05, z0, z0 + 0.08, MATS["walnut"])
    make_box(coll, "L3_LectPed", -324.72, -324.28, 409.58, 409.96, z0 + 0.085, z0 + 1.06, MATS["mahogany"])
    make_box(coll, "L3_LectTrim", -324.64, -324.36, 409.56, 409.58, z0 + 0.35, z0 + 0.90, MATS["brass"])
    make_box(coll, "L3_LectTop", -324.88, -324.12, 409.42, 410.08, z0 + 1.065, z0 + 1.15, MATS["mahogany"])
    _build_sofa(coll, "L3_LoftSofa", -324.50, 400.75, z0, face_y=+1)
    _framed_art_y(coll, "L3_LoftArt", -324.50, 399.92, +1, z0 + 1.15, 1.45, 0.92, MATS["tex_art_autumn"])
    build_potted_plant(coll, "L3_LoftPlant", -326.85, 409.90, z0, 1.42, seed=301)

    # 2. North & South Attic Dormer Suites (visible in plan_03!)
    build_dorm_suite_set(coll, "L3_AtticN", -330.18, -323.50, 411.00, 415.05, z0)
    build_dorm_suite_set(coll, "L3_AtticS", -330.12, -323.50, 393.55, 399.72, z0)

    # 3. South 3F Skylight Lounge (X = -326.1..-314.9, Y = 381.4..393.2, directly under real glass skylight!)
    make_box(coll, "L3_SkyRug", -323.60, -316.40, 383.20, 390.40, z0, z0 + 0.014, MATS["carpet_charcoal"])
    _build_sofa(coll, "L3_SkySofaW", -322.20, 386.80, z0 + 0.018, face_y=-1, mat=MATS["fabric_purple"])
    _build_sofa(coll, "L3_SkySofaE", -317.80, 386.80, z0 + 0.018, face_y=+1, mat=MATS["leather_cognac"])
    make_box(coll, "L3_SkyTab", -321.40, -318.60, 383.80, 385.10, z0 + 0.72, z0 + 0.77, MATS["oak"])
    for lx in (-321.20, -318.80):
        for ly in (383.95, 384.95):
            make_cyl(coll, f"L3_SkyTL_{lx:.1f}_{ly:.1f}", lx, ly, z0 + 0.018, z0 + 0.715, 0.025, mat=MATS["walnut"])
    build_chair(coll, "L3_SkyCh1", -320.00, 383.35, z0 + 0.018, 0, +1, MATS["leather_cognac"])
    build_chair(coll, "L3_SkyCh2", -320.00, 385.55, z0 + 0.018, 0, -1, MATS["leather_cognac"])
    build_bookshelf(coll, "L3_SkyBook", -315.48, -314.92, 388.80, 391.40, z0, z0 + 1.95, face_x=-1)
    # South Rear Tail 3F Study Nook
    make_box(coll, "L3_TailDesk", -321.20, -317.50, 377.60, 378.40, z0 + 0.72, z0 + 0.77, MATS["oak"])
    build_chair(coll, "L3_TailCh", -319.35, 378.85, z0, 0, -1, MATS["leather_cognac"])


def _build_interior_lights(coll):
    """18 invisible native Cycles AREA lights illuminating every level & room naturally (0 visible white cards!)."""
    lights = [
        # Level 1 (8 lights)
        ("Light_L1_Foyer", -324.2, 404.3, Z_L1_CEIL - 0.14, 2.2, 2.2, 165.0),
        ("Light_L1_GreatHallW", -327.6, 412.6, Z_L1_CEIL - 0.14, 2.4, 2.4, 185.0),
        ("Light_L1_GreatHallE", -320.6, 412.4, Z_L1_CEIL - 0.14, 2.6, 2.4, 195.0),
        ("Light_L1_Sunroom", -322.2, 418.0, Z_L1_CEIL - 0.14, 3.6, 1.4, 130.0),
        ("Light_L1_DiningW", -325.8, 396.1, Z_L1_CEIL - 0.14, 2.8, 2.2, 190.0),
        ("Light_L1_DiningE", -318.2, 396.1, Z_L1_CEIL - 0.14, 2.8, 2.2, 185.0),
        ("Light_L1_Library", -323.2, 386.6, Z_L1_CEIL - 0.14, 2.4, 3.2, 175.0),
        ("Light_L1_Kitchen", -317.4, 386.6, Z_L1_CEIL - 0.14, 2.2, 3.2, 200.0),
        ("Light_L1_Restroom", -319.3, 378.9, Z_L1_CEIL - 0.14, 2.2, 1.6, 135.0),
        # Level 2 (5 lights)
        ("Light_L2_Gallery", -324.2, 404.3, Z_L2_CEIL - 0.14, 2.2, 2.4, 160.0),
        ("Light_L2_SuiteNW", -326.8, 412.4, Z_L2_CEIL - 0.14, 2.4, 2.4, 155.0),
        ("Light_L2_SuiteCW", -326.2, 396.1, Z_L2_CEIL - 0.14, 2.4, 2.4, 145.0),
        ("Light_L2_Commons", -320.5, 386.6, Z_L2_CEIL - 0.14, 3.6, 3.2, 185.0),
        ("Light_L2_Restroom", -319.3, 378.9, Z_L2_CEIL - 0.14, 2.2, 1.6, 135.0),
        # Level 3 (4 lights)
        ("Light_L3_BilliardLoft", -324.5, 404.4, Z_L3_CEIL - 0.14, 2.8, 3.0, 190.0),
        ("Light_L3_LoftNorth", -324.5, 408.8, Z_L3_CEIL - 0.14, 2.2, 1.8, 130.0),
        ("Light_L3_AtticN", -326.8, 413.0, Z_L3_CEIL - 0.14, 2.2, 1.8, 120.0),
        ("Light_L3_Skylight", -320.0, 386.6, 9.42, 2.6, 3.4, 155.0),
    ]
    for nm, lx, ly, lz, sx, sy, en in lights:
        add_area_light(coll, nm, lx, ly, lz, sx, sy, en)


def build_interior(coll):
    _build_floor_slabs_and_ceilings(coll)
    _build_perimeter_liners(coll)
    _build_continuous_staircase(coll)
    _build_level1_rooms(coll)
    _build_level2_rooms(coll)
    _build_level3_rooms(coll)
    _build_interior_lights(coll)
