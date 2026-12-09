"""Level 2 (8 Suites, Study Library, 3-Sink/2-Shower Bath) & Level 3 (6 Suites, Chapter Room, Laundry)."""
import math
from pkt_core import (
    MeshBuilder, add_invisible_area_light, add_chair, add_recessed_sink_vanity,
    add_grounded_toilet, add_ceiling_fixture, add_bookshelf,
    X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Z_F2, Z_F3, WALL_T,
)
from pkt_exterior import (
    WEST_WINS, EAST_MAIN_WINS, SOUTH_WINS, NORTH_WINS, SE_RET_WINS,
    PAV_BAYS, DORMER_BAYS, EAST_PROJ_BAYS, X_PAV, X_EBAY, _punched_wall_x, _punched_wall_y,
)


def _add_dorm_bed(mb, cx, cy, z0, yaw=0.0, duvet="upholstery_crimson"):
    """Oak 3-rail slatted brother bed w/ mattress, crisp white pillow & colorful duvet."""
    c_cos, c_sin = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return (cx + lx * c_cos - ly * c_sin, cy + lx * c_sin + ly * c_cos, z0 + lz)
    for sx in (-0.98, 0.98):
        for sy in (-0.48, 0.48):
            h = 1.05 if sx < 0 else 0.68
            mb.obox(pt(sx, sy, h * 0.5), (0.06, 0.06, h), "oak_wood", rot_z=yaw)
    for rz in (0.62, 0.80, 0.96):
        mb.obox(pt(-0.98, 0.0, rz), (0.04, 0.92, 0.055), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, 0.0, 0.34), (1.96, 0.96, 0.14), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, 0.0, 0.49), (1.90, 0.90, 0.18), "linen_white", rot_z=yaw)
    mb.obox(pt(0.24, 0.0, 0.53), (1.38, 0.93, 0.14), duvet, rot_z=yaw)
    mb.obox(pt(-0.68, 0.0, 0.63), (0.36, 0.64, 0.12), "linen_white", rot_z=yaw)


def _add_study_desk(mb, cx, cy, z0, yaw=0.0):
    """Oak student desk + open silver laptop + curved chair."""
    c_cos, c_sin = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return (cx + lx * c_cos - ly * c_sin, cy + lx * c_sin + ly * c_cos, z0 + lz)
    mb.obox(pt(0.0, 0.0, 0.74), (0.62, 1.18, 0.045), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, 0.38, 0.37), (0.56, 0.38, 0.72), "oak_wood", rot_z=yaw)
    for lx in (-0.26, 0.26):
        mb.cyl(*pt(lx, -0.52, 0.0)[:2], z0, z0 + 0.72, 0.022, "oak_wood", 8)
    mb.obox(pt(-0.02, -0.08, 0.775), (0.24, 0.34, 0.014), "stainless", rot_z=yaw)
    mb.obox(pt(-0.14, -0.08, 0.89), (0.012, 0.34, 0.22), "stainless", rot_z=yaw, rot_y=-0.22)
    ch = pt(0.56, -0.10, 0.0)
    add_chair(mb, ch[0], ch[1], z0, yaw=yaw + math.pi * 0.5, seat_mat="upholstery_navy")


def _add_nightstand_lamp(mb, cx, cy, z0):
    mb.box(cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, z0, z0 + 0.56, "oak_wood")
    mb.cyl(cx, cy, z0 + 0.56, z0 + 0.80, 0.032, "brass_metal", 10)
    mb.cyl(cx, cy, z0 + 0.78, z0 + 0.98, 0.13, "warm_led", 14, r_top=0.09)


def _furnish_suite(mb, x0, x1, y0, y1, z0, zc, side="W", door_y=None, seed=0):
    """Furnish brother suite with 100% UNOBSTRUCTED entry doorway, nightstand + lamp, dresser & ceiling drum!"""
    xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    duvets = ("upholstery_crimson", "upholstery_navy", "upholstery_gold")
    mb.box(xm - 0.82, xm + 0.82, ym - 0.82, ym + 0.82, z0 + 0.002, z0 + 0.014, "rug_persian" if seed % 2 == 0 else "upholstery_navy")
    add_ceiling_fixture(mb, xm, ym, zc, "drum")
    # Put desk cleanly against SOLID South or North partition wall (100% CLEAR of corridor doorway & exterior window!)
    if side == "W":
        _add_dorm_bed(mb, xm + 0.45, y0 + 0.68, z0, yaw=math.pi, duvet=duvets[seed % 3])
        _add_nightstand_lamp(mb, x1 - 0.34, y0 + 1.48, z0)
        if (y1 - y0) > 4.4:
            _add_dorm_bed(mb, xm + 0.45, y1 - 0.68, z0, yaw=math.pi, duvet=duvets[(seed + 1) % 3])
            _add_study_desk(mb, x0 + 1.35, y1 - 1.72, z0, yaw=-math.pi * 0.5)
        else:
            _add_study_desk(mb, xm - 0.10, y1 - 0.40, z0, yaw=-math.pi * 0.5)
        # Place 3-drawer dresser along corridor wall strictly CLEAR of door_y!
        dr_y = (y0 + 2.25) if (door_y is None or door_y > ym) else (y1 - 1.65)
        mb.box(x1 - 0.52, x1 - 0.08, dr_y - 0.42, dr_y + 0.42, z0, z0 + 0.92, "oak_wood")
        for dz in (0.16, 0.44, 0.72):
            mb.box(x1 - 0.54, x1 - 0.51, dr_y - 0.35, dr_y + 0.35, z0 + dz, z0 + dz + 0.21, "mahogany_wood")
            mb.cyl(x1 - 0.55, dr_y, z0 + dz + 0.09, z0 + dz + 0.12, 0.015, "brass_metal", 8)
        mb.sign_quad(x1 - 0.04, dr_y, z0 + 1.25, z0 + 2.15, 0.68, "-X", "art_purdue")
    else:
        _add_dorm_bed(mb, xm - 0.35, y0 + 0.68, z0, yaw=0.0, duvet=duvets[seed % 3])
        _add_nightstand_lamp(mb, x0 + 0.34, y0 + 1.48, z0)
        if (y1 - y0) > 4.2:
            _add_dorm_bed(mb, xm - 0.35, y1 - 0.68, z0, yaw=0.0, duvet=duvets[(seed + 1) % 3])
            _add_study_desk(mb, x1 - 1.30, y1 - 1.72, z0, yaw=-math.pi * 0.5)
        else:
            _add_study_desk(mb, xm + 0.10, y1 - 0.40, z0, yaw=-math.pi * 0.5)
        dr_y = (y1 - 0.75) if (door_y is None or door_y < ym) else (y0 + 2.15)
        mb.box(x0 + 0.08, x0 + 0.52, dr_y - 0.42, dr_y + 0.42, z0, z0 + 0.92, "oak_wood")
        for dz in (0.16, 0.44, 0.72):
            mb.box(x0 + 0.51, x0 + 0.54, dr_y - 0.35, dr_y + 0.35, z0 + dz, z0 + dz + 0.21, "mahogany_wood")
            mb.cyl(x0 + 0.55, dr_y, z0 + dz + 0.09, z0 + dz + 0.12, 0.015, "brass_metal", 8)


def _add_front_load_washer(mb, cx, cy, z0, facing="-Y", stacked=False):
    for tier in ((0.0, 0.92) if stacked else (0.0,)):
        tz = z0 + tier
        mb.box(cx - 0.34, cx + 0.34, cy - 0.36, cy + 0.36, tz, tz + 0.88, "appliance_white")
        dy = -0.36 if facing == "-Y" else 0.36
        mb.cyl_axis((cx, cy + dy, tz + 0.42), (cx, cy + dy + (-0.04 if facing == "-Y" else 0.04), tz + 0.42), 0.23, 0.23, "chrome_metal", 24)
        mb.cyl_axis((cx, cy + dy + (-0.03 if facing == "-Y" else 0.03), tz + 0.42), (cx, cy + dy + (-0.05 if facing == "-Y" else 0.05), tz + 0.42), 0.175, 0.175, "firebox_dark", 24)
        mb.box(cx - 0.32, cx + 0.32, cy + dy - 0.02, cy + dy + 0.02, tz + 0.72, tz + 0.84, "stainless")
        mb.cyl_axis((cx + 0.16, cy + dy, tz + 0.78), (cx + 0.16, cy + dy + (-0.04 if facing == "-Y" else 0.04), tz + 0.78), 0.032, 0.032, "chrome_metal", 16)


def build_interior_upper(col, root, mats):
    mb2 = MeshBuilder("PKT_Int_F2_All", mats)
    mb3 = MeshBuilder("PKT_Int_F3_All", mats)

    # ==================== LEVEL 2 (Z = 4.30..7.16) ====================
    z2, z2c = Z_F2, Z_F3 - 0.14
    # 100% CONTINUOUS UNOBSTRUCTED CENTRAL CRIMSON CORRIDOR (Y_S+WALL_T .. Y_N-WALL_T)!
    mb2.box(593.55, 595.65, Y_S + WALL_T, Y_N - WALL_T, z2 - 0.04, z2, "carpet_corr")
    mb2.box(X_W + WALL_T, 593.55, 90.05, 96.85, z2 - 0.04, z2, "oak_floor", uv_scale=0.6)
    mb2.box(595.65, X_E - WALL_T, 90.05, 94.75, z2 - 0.04, z2, "ceramic_floor", uv_scale=0.75)
    # East stair landing slab strictly around 1F->2F stair arrival (X in [599.25, X_E-WALL_T] sunlit landing!)
    mb2.box(599.25, X_E - WALL_T, 94.75, 96.85, z2 - 0.04, z2, "oak_floor", uv_scale=0.6)
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, 593.55, Y_S + WALL_T, 90.05), (X_W + WALL_T, 593.55, 96.85, Y_N - WALL_T),
        (595.65, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T), (595.65, X_E - WALL_T, Y_STEP + WALL_T, 90.05),
        (595.65, X_E - WALL_T, 96.85, Y_N - WALL_T),
    ):
        mb2.box(xa, xb, ya, yb, z2 - 0.04, z2, "carpet_dorm")
    for (py0, py1, _) in PAV_BAYS:
        mb2.box(X_PAV + WALL_T, X_W + WALL_T, py0 + WALL_T, py1 - WALL_T, z2 - 0.04, z2, "carpet_dorm")
        mb2.box(X_PAV + WALL_T, X_W + WALL_T, py0 + WALL_T, py1 - WALL_T, z2c, Z_F3 - 0.045, "ceiling_white")
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        mb2.box(X_E - WALL_T, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z2 - 0.04, z2, "carpet_dorm")
        mb2.box(X_E - WALL_T, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z2c, Z_F3 - 0.045, "ceiling_white")
    # 2F Ceiling / 3F Structural Slab (cutout ONLY in East Stair Bay X in [595.75, 599.25], Y in [94.80, 96.76]!)
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T),
        (X_W + WALL_T, 595.75, Y_STEP + WALL_T, Y_N - WALL_T),
        (595.75, X_E - WALL_T, Y_STEP + WALL_T, 94.80),
        (599.25, X_E - WALL_T, 94.80, 96.76),
        (595.75, X_E - WALL_T, 96.76, Y_N - WALL_T),
    ):
        mb2.box(xa, xb, ya, yb, z2c, Z_F3 - 0.045, "ceiling_white")

    # 2F Interior Wall Liners
    w2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in WEST_WINS if Z_F2 <= oz0 < Z_F3]
    for (py0, py1, _) in PAV_BAYS:
        w2_ops.append((py0, py1, z2, z2c))
    _punched_wall_x(mb2, X_W + WALL_T + 0.008, X_W + WALL_T + 0.04, Y_S + WALL_T + 0.04, Y_N - WALL_T - 0.04, z2, z2c, w2_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb2, X_PAV + WALL_T + 0.008, X_PAV + WALL_T + 0.04, py0 + WALL_T + 0.04, py1 - WALL_T - 0.04, z2, z2c, [(pmid - 0.90, pmid + 0.90, z2 + 0.72, z2 + 2.32)], "plaster_warm")
        mb2.box(X_PAV + WALL_T + 0.008, X_W + WALL_T + 0.04, py0 + WALL_T + 0.008, py0 + WALL_T + 0.04, z2, z2c, "plaster_warm")
        mb2.box(X_PAV + WALL_T + 0.008, X_W + WALL_T + 0.04, py1 - WALL_T - 0.04, py1 - WALL_T - 0.008, z2, z2c, "plaster_warm")
    s2_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in SOUTH_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_y(mb2, Y_S + WALL_T + 0.008, Y_S + WALL_T + 0.04, X_W + WALL_T + 0.04, X_SE - WALL_T - 0.04, z2, z2c, s2_ops, "plaster_warm")
    n2_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in NORTH_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_y(mb2, Y_N - WALL_T - 0.04, Y_N - WALL_T - 0.008, X_W + WALL_T + 0.04, X_E - WALL_T - 0.04, z2, z2c, n2_ops, "plaster_warm")
    e2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if Z_F2 <= oz0 < Z_F3]
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e2_ops.append((ey0, ey1, z2, z2c))
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, Y_STEP + WALL_T + 0.04, 90.05, z2, z2c, e2_ops, "plaster_warm")
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, 90.10, 94.70, z2, z2c, e2_ops, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, 94.76, Y_N - WALL_T - 0.04, z2, z2c, e2_ops, "plaster_warm")
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        _punched_wall_x(mb2, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey0 + WALL_T + 0.04, ey1 - WALL_T - 0.04, z2, z2c, [(emid - 0.625, emid + 0.625, z2 + 0.75, z2 + 2.28)], "plaster_warm")
        mb2.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey0 + WALL_T + 0.008, ey0 + WALL_T + 0.04, z2, z2c, "plaster_warm")
        mb2.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey1 - WALL_T - 0.04, ey1 - WALL_T - 0.008, z2, z2c, "plaster_warm")
    se2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in SE_RET_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_x(mb2, X_SE - WALL_T - 0.04, X_SE - WALL_T - 0.008, Y_S + WALL_T + 0.04, Y_STEP + WALL_T + 0.04, z2, z2c, se2_ops, "plaster_warm")

    # 2F Corridor Walls, Casings & Suite Dividers
    w_doors = [(81.5, 82.4, z2, z2 + 2.12), (88.4, 89.3, z2, z2 + 2.12), (92.6, 94.2, z2, z2 + 2.25), (97.5, 98.4, z2, z2 + 2.12), (104.2, 105.1, z2, z2 + 2.12)]
    _punched_wall_x(mb2, 593.49, 593.59, Y_S + WALL_T + 0.04, Y_N - WALL_T - 0.04, z2, z2c, w_doors, "plaster_warm")
    e_doors = [(88.4, 89.3, z2, z2 + 2.12), (92.8, 93.7, z2, z2 + 2.12), (94.9, 96.6, z2, z2 + 2.28), (97.4, 98.3, z2, z2 + 2.12), (101.0, 101.9, z2, z2 + 2.12), (104.8, 105.7, z2, z2 + 2.12)]
    _punched_wall_x(mb2, 595.61, 595.71, Y_STEP + WALL_T + 0.04, Y_N - WALL_T - 0.04, z2, z2c, e_doors, "plaster_warm")
    for py in (83.30, 90.05, 96.85, 103.60):
        mb2.box(X_W + WALL_T + 0.04, 593.49, py - 0.05, py + 0.05, z2, z2c, "plaster_warm")
    for py in (90.05, 94.75, 96.85, 100.45, 104.20):
        mb2.box(595.71, X_E - WALL_T - 0.04, py - 0.05, py + 0.05, z2, z2c, "plaster_warm")
    # 4-Wall Subway Tile inside 2F Communal Brother Bathroom (0 SAT!)
    mb2.box(595.755, X_E - WALL_T - 0.045, 90.10, 90.14, z2 + 0.004, z2c - 0.004, "subway_tile", uv_scale=0.8)
    mb2.box(595.755, X_E - WALL_T - 0.045, 94.66, 94.70, z2 + 0.004, z2c - 0.004, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb2, 595.71, 595.75, 90.145, 94.655, z2 + 0.004, z2c - 0.004, [(92.8, 93.7, z2, z2 + 2.12)], "subway_tile", uv_scale=0.8)
    mb2.sign_quad(593.60, 103.85, z2 + 1.48, z2 + 1.72, 0.48, "+X", "sign_door_plaque")
    for cy_c in (85.0, 92.5, 101.0):
        add_ceiling_fixture(mb2, 594.60, cy_c, z2c, "drum")

    # 2F CHAPTER STUDY LIBRARY (Tables + Open Laptops + Brass Lamps + 2 Stocked Bookcases + Ceiling Drums!)
    for ty in (92.15, 94.95):
        mb2.box(589.60, 591.90, ty - 0.52, ty + 0.52, z2 + 0.74, z2 + 0.79, "oak_wood")
        for lx in (589.72, 591.78):
            for ly in (ty - 0.42, ty + 0.42):
                mb2.cyl(lx, ly, z2, z2 + 0.74, 0.028, "oak_wood", 10)
        for cx in (590.15, 591.35):
            add_chair(mb2, cx, ty - 0.75, z2, yaw=0.0, seat_mat="upholstery_navy")
            add_chair(mb2, cx, ty + 0.75, z2, yaw=math.pi, seat_mat="upholstery_navy")
            mb2.obox((cx, ty - 0.15, z2 + 0.80), (0.24, 0.34, 0.014), "stainless")
            mb2.obox((cx, ty - 0.02, z2 + 0.91), (0.24, 0.012, 0.21), "stainless", rot_x=-0.22)
        mb2.cyl(590.75, ty, z2 + 0.79, z2 + 1.08, 0.025, "brass_metal", 10)
        mb2.cyl(590.75, ty, z2 + 1.06, z2 + 1.24, 0.13, "warm_led", 14, r_top=0.08)
        add_ceiling_fixture(mb2, 590.85, ty, z2c, "drum")
    mb2.sign_quad(593.47, 91.55, z2 + 1.08, z2 + 2.02, 1.66, "-X", "sign_whiteboard")
    mb2.sign_quad(590.85, 90.14, z2 + 1.38, z2 + 2.18, 1.35, "+Y", "sign_flag_banner")
    add_bookshelf(mb2, 589.30, 90.30, z2, facing="+Y", w=1.05)
    add_bookshelf(mb2, 592.35, 90.30, z2, facing="+Y", w=1.05)

    # 2F COMMUNAL BROTHER BATHROOM (Articulated 3-Sink Vanity + Wall-Mounted Showers + Grounded Stalls + Accessories!)
    add_recessed_sink_vanity(mb2, 597.80, 94.36, z2, width=2.45, facing="-Y", n_sinks=3)
    mb2.box(599.28, 599.64, 94.54, 94.64, z2 + 1.15, z2 + 1.62, "stainless")  # Towel dispenser
    mb2.cyl(599.46, 94.34, z2, z2 + 0.52, 0.16, "stainless", 14)  # Waste bin
    add_ceiling_fixture(mb2, 597.90, 92.60, z2c, "drum")
    for sx in (596.45, 597.85):
        add_grounded_toilet(mb2, sx, 90.52, z2, facing="+Y")
    for px in (597.15, 598.55):
        mb2.box(px - 0.025, px + 0.025, 90.15, 91.68, z2 + 0.18, z2 + 1.98, "stainless")
        mb2.cyl(px, 91.64, z2, z2 + 1.98, 0.022, "stainless", 10)
    mb2.box(595.82, 597.08, 91.64, 91.68, z2 + 0.18, z2 + 1.96, "stainless")
    mb2.obox((597.38, 91.36, z2 + 1.07), (0.76, 0.035, 1.78), "stainless", rot_z=-1.05)  # Open inward clear of camera!
    # 2 Walk-In Subway-Tiled Shower Alcoves — Showerheads mounted strictly on SOLID TILED DIVIDER WALL (ZERO on windows!)
    mb2.box(598.70, 598.80, 90.15, 93.90, z2 + 0.004, z2 + 0.12, "porcelain_white")
    mb2.box(598.805, 600.24, 92.21, 92.29, z2 + 0.004, z2 + 2.15, "subway_tile", uv_scale=0.8)
    # Chrome shower curtain rod spanning front of both showers!
    mb2.cyl_axis((598.76, 90.18, z2 + 2.04), (598.76, 93.88, z2 + 2.04), 0.014, 0.014, "chrome_metal", 10)
    for (wy, sgn) in ((92.21, -1.0), (92.29, 1.0)):
        # Chrome supply arm + showerhead + circular mixing valve mounted cleanly on the solid tiled divider wall!
        mb2.cyl_axis((599.42, wy, z2 + 2.00), (599.42, wy + sgn * 0.24, z2 + 1.92), 0.014, 0.014, "chrome_metal", 10)
        mb2.cyl_axis((599.42, wy + sgn * 0.24, z2 + 1.92), (599.42, wy + sgn * 0.30, z2 + 1.84), 0.015, 0.072, "chrome_metal", 16)
        mb2.cyl_axis((599.42, wy, z2 + 1.15), (599.42, wy + sgn * 0.06, z2 + 1.15), 0.065, 0.065, "chrome_metal", 16)

    # 8 Furnished 2F Suites (ALL doorways 100% UNOBSTRUCTED!)
    for idx, (x0, x1, y0, y1, sd, dy) in enumerate((
        (X_W + WALL_T + 0.05, 593.45, Y_S + WALL_T + 0.05, 83.25, "W", 81.95),
        (X_W + WALL_T + 0.05, 593.45, 83.35, 89.98, "W", 88.85),
        (X_W + WALL_T + 0.05, 593.45, 96.90, 103.55, "W", 97.95),
        (X_W + WALL_T + 0.05, 593.45, 103.65, Y_N - WALL_T - 0.05, "W", 104.65),
        (595.75, X_E - WALL_T - 0.05, Y_STEP + WALL_T + 0.05, 89.98, "E", 88.85),
        (595.75, X_E - WALL_T - 0.05, 96.90, 100.40, "E", 97.85),
        (595.75, X_E - WALL_T - 0.05, 100.50, 104.15, "E", 101.45),
        (595.75, X_E - WALL_T - 0.05, 104.25, Y_N - WALL_T - 0.05, "E", 105.25),
    )):
        _furnish_suite(mb2, x0, x1, y0, y1, z2, z2c, side=sd, door_y=dy, seed=idx)

    # 2F -> 3F Staircase strictly in East Stair Bay (X in [595.85, 599.15], 1.12 m CLEAR of 2F East Window!)
    for s in range(14):
        sx0 = 595.85 + s * 0.235
        sz = z2 + (s + 1) * ((Z_F3 - Z_F2) / 14.0)
        mb2.box(sx0, sx0 + 0.245, 95.02, 96.70, sz - 0.16, sz, "oak_wood")

    # ==================== LEVEL 3 (Z = 7.30..9.56, STRICTLY BELOW ROOF!) ====================
    z3, z3c = Z_F3, 9.56
    # 100% CONTINUOUS UNOBSTRUCTED 3F CENTRAL CRIMSON CORRIDOR!
    mb3.box(594.05, 595.65, Y_S + WALL_T, Y_N - WALL_T, z3 - 0.04, z3, "carpet_corr")
    mb3.box(591.25, 594.05, 89.80, 97.10, z3 - 0.04, z3, "oak_floor", uv_scale=0.6)
    mb3.box(595.65, X_E - WALL_T, 90.05, 94.75, z3 - 0.04, z3, "ceramic_floor", uv_scale=0.75)
    mb3.box(599.25, X_E - WALL_T, 94.75, 96.85, z3 - 0.04, z3, "oak_floor", uv_scale=0.6)
    for (xa, xb, ya, yb) in (
        (591.25, 594.05, 83.35, 89.80), (591.25, 594.05, 97.10, 103.55),
        (595.65, X_E - WALL_T, Y_STEP + WALL_T, 90.05), (595.65, X_E - WALL_T, 96.85, Y_N - WALL_T),
    ):
        mb3.box(xa, xb, ya, yb, z3 - 0.04, z3, "carpet_dorm")
    for (py0, py1, _) in PAV_BAYS:
        mb3.box(X_PAV + WALL_T, 591.245, py0 + WALL_T, py1 - WALL_T, z3 - 0.04, z3, "carpet_dorm")
        mb3.box(X_PAV + WALL_T, 591.215, py0 + WALL_T, py1 - WALL_T, 9.48, 9.515, "ceiling_white")
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        mb3.box(X_E - WALL_T, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z3 - 0.04, z3, "carpet_dorm")
    mb3.box(591.22, X_E - WALL_T, Y_STEP + WALL_T, Y_N - WALL_T, z3c, z3c + 0.04, "ceiling_white")
    mb3.box(591.22, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T, z3c, z3c + 0.04, "ceiling_white")

    k_ops = [(py0, py1, z3, z3c) for (py0, py1, _) in PAV_BAYS] + [(dy0, dy1, z3, z3c) for (dy0, dy1, _) in DORMER_BAYS]
    _punched_wall_x(mb3, 591.18, 591.26, Y_S + WALL_T + 0.04, Y_N - WALL_T - 0.04, z3, z3c, k_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb3, X_PAV + WALL_T + 0.008, X_PAV + WALL_T + 0.04, py0 + WALL_T + 0.04, py1 - WALL_T - 0.04, z3, z3c, [(pmid - 0.81, pmid + 0.81, z3 + 0.65, z3 + 2.05)], "plaster_warm")
        mb3.box(X_PAV + WALL_T + 0.008, 591.25, py0 + WALL_T + 0.008, py0 + WALL_T + 0.04, z3, z3c, "plaster_warm")
        mb3.box(X_PAV + WALL_T + 0.008, 591.25, py1 - WALL_T - 0.04, py1 - WALL_T - 0.008, z3, z3c, "plaster_warm")
    e3_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if oz0 >= Z_F3]
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e3_ops.append((ey0, ey1, z3, z3c))
    _punched_wall_x(mb3, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, Y_STEP + WALL_T + 0.04, Y_N - WALL_T - 0.04, z3, z3c, e3_ops, "plaster_warm")
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        _punched_wall_x(mb3, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey0 + WALL_T + 0.04, ey1 - WALL_T - 0.04, z3, z3c, [(emid - 0.625, emid + 0.625, z3 + 0.75, z3 + 2.15)], "plaster_warm")
    _punched_wall_x(mb3, 594.00, 594.10, 83.35, 103.55, z3, z3c, [(85.6, 86.5, z3, z3 + 2.05), (92.8, 94.1, z3, z3 + 2.10), (102.2, 103.1, z3, z3 + 2.05)], "plaster_warm")
    _punched_wall_x(mb3, 595.61, 595.71, Y_STEP + WALL_T + 0.04, Y_N - WALL_T - 0.04, z3, z3c, [(88.4, 89.3, z3, z3 + 2.05), (92.2, 93.2, z3, z3 + 2.05), (94.9, 96.6, z3, z3 + 2.15), (97.4, 98.3, z3, z3 + 2.05), (101.0, 101.9, z3, z3 + 2.05), (104.8, 105.7, z3, z3 + 2.05)], "plaster_warm")
    for py in (89.80, 97.10):
        mb3.box(591.26, 594.00, py - 0.05, py + 0.05, z3, z3c, "plaster_warm")
    for py in (90.05, 94.75, 96.85, 100.45, 104.20):
        mb3.box(595.71, X_E - WALL_T - 0.04, py - 0.05, py + 0.05, z3, z3c, "plaster_warm")
    for cy_c in (88.0, 93.5, 101.0):
        add_ceiling_fixture(mb3, 594.85, cy_c, z3c, "drum")

    # 3F FORMAL CHAPTER MEETING ROOM (Split Center Aisle + Articulated Crimson-Padded Pews + Lower Paneled Lectern + Drum Lights!)
    mb3.box(591.45, 593.80, 90.00, 91.15, z3, z3 + 0.14, "oak_wood")
    mb3.box(592.34, 592.92, 90.58, 91.02, z3 + 0.14, z3 + 1.04, "mahogany_wood")  # Lowered lectern strictly clear of banner!
    mb3.box(592.42, 592.84, 91.01, 91.04, z3 + 0.30, z3 + 0.90, "oak_wood")  # Recessed front panel
    mb3.obox((592.63, 90.80, z3 + 1.08), (0.64, 0.48, 0.04), "mahogany_wood", rot_x=-0.16)  # Sloped reading desk
    mb3.sign_quad(592.63, 89.88, z3 + 1.24, z3 + 2.06, 1.50, "+Y", "sign_flag_banner")
    mb3.sign_quad(591.30, 93.45, z3 + 1.08, z3 + 1.94, 1.50, "+X", "sign_crest_foyer")
    mb3.box(592.30, 592.96, 91.15, 96.75, z3 + 0.002, z3 + 0.014, "rug_persian")  # Center crimson aisle runner!
    for by in (92.15, 93.35, 94.55, 95.75):
        for (px0, px1) in ((591.40, 592.22), (593.04, 593.86)):
            mb3.box(px0, px1, by - 0.20, by + 0.20, z3 + 0.425, z3 + 0.47, "oak_wood")
            mb3.box(px0 + 0.03, px1 - 0.03, by - 0.17, by + 0.14, z3 + 0.475, z3 + 0.51, "upholstery_crimson")
            mb3.box(px0 + 0.09, px1 - 0.09, by + 0.15, by + 0.20, z3 + 0.64, z3 + 0.84, "oak_wood")
            for lx in (px0 + 0.06, px1 - 0.06):
                mb3.box(lx - 0.028, lx + 0.028, by - 0.18, by + 0.18, z3 + 0.005, z3 + 0.42, "oak_wood")
                mb3.box(lx - 0.024, lx + 0.024, by + 0.15, by + 0.20, z3 + 0.475, z3 + 0.86, "oak_wood")
    add_ceiling_fixture(mb3, 592.63, 91.80, z3c, "drum")
    add_ceiling_fixture(mb3, 592.63, 95.00, z3c, "drum")

    # 3F CENTRAL HOUSE LAUNDRY (4 Stacked 24-Seg Circular Porthole Machines + Sign + Folding Counter/Baskets + LED Troffers!)
    for wx in (596.35, 597.25, 598.15, 599.05):
        _add_front_load_washer(mb3, wx, 94.26, z3, facing="-Y", stacked=True)
    mb3.sign_quad(597.70, 94.66, z3 + 1.92, z3 + 2.22, 1.80, "-Y", "sign_laundry")
    mb3.box(596.95, 599.85, 90.20, 90.90, z3 + 0.84, z3 + 0.90, "oak_wood")
    for lx in (597.05, 598.40, 599.75):
        mb3.box(lx - 0.04, lx + 0.04, 90.24, 90.86, z3, z3 + 0.84, "oak_wood")
    for bx in (597.60, 599.10):
        mb3.box(bx - 0.24, bx + 0.24, 90.30, 90.78, z3 + 0.90, z3 + 0.93, "upholstery_navy")
        for sx in (-0.23, 0.23):
            mb3.box(bx + sx - 0.015, bx + sx + 0.015, 90.30, 90.78, z3 + 0.93, z3 + 1.18, "upholstery_navy")
        for sy in (90.30, 90.76):
            mb3.box(bx - 0.24, bx + 0.24, sy - 0.015, sy + 0.015, z3 + 0.93, z3 + 1.18, "upholstery_navy")
    add_ceiling_fixture(mb3, 597.90, 92.40, z3c, "troffer")

    # 6 Furnished 3F Suites (ALL doorways 100% UNOBSTRUCTED, pavilion ceiling strictly 9.48!)
    for idx, (x0, x1, y0, y1, sd, dy, cz) in enumerate((
        (X_PAV + WALL_T + 0.08, 593.95, 83.65, 86.65, "W", 86.05, 9.475),
        (X_PAV + WALL_T + 0.08, 593.95, 100.25, 103.25, "W", 102.65, 9.475),
        (595.75, X_E - WALL_T - 0.05, Y_STEP + WALL_T + 0.05, 89.98, "E", 88.85, z3c),
        (595.75, X_E - WALL_T - 0.05, 96.90, 100.40, "E", 97.85, z3c),
        (595.75, X_E - WALL_T - 0.05, 100.50, 104.15, "E", 101.45, z3c),
        (595.75, X_E - WALL_T - 0.05, 104.25, Y_N - WALL_T - 0.05, "E", 105.25, z3c),
    )):
        _furnish_suite(mb3, x0, x1, y0, y1, z3, cz, side=sd, door_y=dy, seed=idx + 5)

    # Invisible Native Cycles Ceiling Lights on Level 2 & Level 3 (including lit 3F corridor!)
    for (nm, loc, en, sx, sy) in (
        ("PKT_Light_F2_Study", (590.9, 93.4, z2c - 0.08), 300, 2.2, 3.0),
        ("PKT_Light_F2_Bath", (597.8, 92.4, z2c - 0.08), 260, 2.2, 2.2),
        ("PKT_Light_F2_CorrS", (594.6, 86.5, z2c - 0.08), 200, 1.2, 4.0),
        ("PKT_Light_F2_CorrN", (594.6, 101.5, z2c - 0.08), 200, 1.2, 4.0),
        ("PKT_Light_F2_SuiteSW", (591.0, 86.5, z2c - 0.08), 240, 2.0, 2.6),
        ("PKT_Light_F2_SuiteS1", (591.0, 81.0, z2c - 0.08), 220, 1.8, 2.2),
        ("PKT_Light_F2_SuiteNW", (591.0, 101.0, z2c - 0.08), 240, 2.0, 2.6),
        ("PKT_Light_F2_SuiteN4", (591.0, 105.8, z2c - 0.08), 220, 1.8, 2.2),
        ("PKT_Light_F2_SuiteNE", (598.0, 102.0, z2c - 0.08), 240, 2.0, 2.8),
        ("PKT_Light_F3_Chapter", (592.6, 93.4, z3c - 0.08), 280, 1.8, 3.4),
        ("PKT_Light_F3_Corr", (594.8, 93.4, z3c - 0.08), 220, 1.2, 5.0),
        ("PKT_Light_F3_Laundry", (597.8, 92.4, z3c - 0.08), 260, 2.2, 2.2),
        ("PKT_Light_F3_PavS", (591.0, 85.15, z3c - 0.08), 220, 2.0, 2.0),
        ("PKT_Light_F3_PavN", (591.0, 101.75, z3c - 0.08), 220, 2.0, 2.0),
        ("PKT_Light_F3_SuiteNE", (598.0, 102.0, z3c - 0.08), 240, 2.0, 2.8),
    ):
        add_invisible_area_light(col, root, nm, loc, en, sx, sy)

    return [mb2.finalize(col, root), mb3.finalize(col, root)]
