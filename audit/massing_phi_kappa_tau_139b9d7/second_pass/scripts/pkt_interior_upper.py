"""Level 2 (8 Suites, Study Library, 3-Sink/2-Shower Bath) & Level 3 (6 Suites, Chapter Room, Laundry)."""
import math
from pkt_core import (
    MeshBuilder, add_invisible_area_light, add_chair, add_plush_sofa,
    add_recessed_sink_vanity, add_grounded_toilet,
    X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Y_MID, Z_F2, Z_F3, WALL_T,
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
    # 4 corner posts + headboard rails
    for sx in (-0.98, 0.98):
        for sy in (-0.48, 0.48):
            h = 1.05 if sx < 0 else 0.68
            mb.obox(pt(sx, sy, h * 0.5), (0.06, 0.06, h), "oak_wood", rot_z=yaw)
    for rz in (0.62, 0.80, 0.96):
        mb.obox(pt(-0.98, 0.0, rz), (0.04, 0.92, 0.055), "oak_wood", rot_z=yaw)
    # Frame, mattress, duvet, white pillow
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
    # Open silver laptop
    mb.obox(pt(-0.02, -0.08, 0.775), (0.24, 0.34, 0.014), "stainless", rot_z=yaw)
    mb.obox(pt(-0.14, -0.08, 0.89), (0.012, 0.34, 0.22), "stainless", rot_z=yaw, rot_y=-0.22)
    ch = pt(0.56, -0.10, 0.0)
    add_chair(mb, ch[0], ch[1], z0, yaw=yaw + math.pi * 0.5, seat_mat="upholstery_navy")


def _furnish_suite(mb, x0, x1, y0, y1, z0, side="W", seed=0):
    """Furnish a residential brother bedroom cleanly without touching any exterior window."""
    xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    duvets = ("upholstery_crimson", "upholstery_navy", "upholstery_gold")
    # Woven rug center
    mb.box(xm - 0.85, xm + 0.85, ym - 0.85, ym + 0.85, z0, z0 + 0.012, "rug_persian" if seed % 2 == 0 else "upholstery_navy")
    if side == "W":
        # Bed along South or North interior partition (headboard against interior wall, clear of West windows!)
        _add_dorm_bed(mb, xm + 0.55, y0 + 0.68, z0, yaw=math.pi, duvet=duvets[seed % 3])
        if (y1 - y0) > 4.4:
            _add_dorm_bed(mb, xm + 0.55, y1 - 0.68, z0, yaw=math.pi, duvet=duvets[(seed + 1) % 3])
        _add_study_desk(mb, x1 - 0.44, ym, z0, yaw=math.pi)
        mb.box(x1 - 0.52, x1 - 0.08, y0 + 1.35, y0 + 2.20, z0, z0 + 0.92, "oak_wood")
        for dz in (0.16, 0.44, 0.72):
            mb.box(x1 - 0.54, x1 - 0.51, y0 + 1.42, y0 + 2.13, z0 + dz, z0 + dz + 0.21, "mahogany_wood")
            mb.cyl(x1 - 0.55, y0 + 1.78, z0 + dz + 0.09, z0 + dz + 0.12, 0.015, "brass_metal", 8)
        mb.sign_quad(x1 - 0.04, y0 + 1.78, z0 + 1.25, z0 + 2.15, 0.68, "-X", "art_purdue")
    else:
        _add_dorm_bed(mb, xm - 0.45, y0 + 0.68, z0, yaw=0.0, duvet=duvets[seed % 3])
        if (y1 - y0) > 4.2:
            _add_dorm_bed(mb, xm - 0.45, y1 - 0.68, z0, yaw=0.0, duvet=duvets[(seed + 1) % 3])
        _add_study_desk(mb, x0 + 0.44, ym, z0, yaw=0.0)
        mb.box(x0 + 0.08, x0 + 0.52, y1 - 1.50, y1 - 0.65, z0, z0 + 0.92, "oak_wood")
        for dz in (0.16, 0.44, 0.72):
            mb.box(x0 + 0.51, x0 + 0.54, y1 - 1.43, y1 - 0.72, z0 + dz, z0 + dz + 0.21, "mahogany_wood")
            mb.cyl(x0 + 0.55, y1 - 1.08, z0 + dz + 0.09, z0 + dz + 0.12, 0.015, "brass_metal", 8)


def _add_front_load_washer(mb, cx, cy, z0, facing="-Y", stacked=False):
    """Commercial front-load washer/dryer with smooth 24-segment circular porthole door & control dials!"""
    for tier in ((0.0, 0.92) if stacked else (0.0,)):
        tz = z0 + tier
        mb.box(cx - 0.34, cx + 0.34, cy - 0.36, cy + 0.36, tz, tz + 0.88, "appliance_white")
        # Smooth 24-segment circular chrome porthole bezel + dark glass drum window!
        dy = -0.36 if facing == "-Y" else 0.36
        mb.cyl_axis((cx, cy + dy, tz + 0.42), (cx, cy + dy + (-0.04 if facing == "-Y" else 0.04), tz + 0.42), 0.23, 0.23, "chrome_metal", 24)
        mb.cyl_axis((cx, cy + dy + (-0.03 if facing == "-Y" else 0.03), tz + 0.42), (cx, cy + dy + (-0.05 if facing == "-Y" else 0.05), tz + 0.42), 0.175, 0.175, "firebox_dark", 24)
        # Control panel strip & rotary dial
        mb.box(cx - 0.32, cx + 0.32, cy + dy - 0.02, cy + dy + 0.02, tz + 0.72, tz + 0.84, "stainless")
        mb.cyl_axis((cx + 0.16, cy + dy, tz + 0.78), (cx + 0.16, cy + dy + (-0.04 if facing == "-Y" else 0.04), tz + 0.78), 0.032, 0.032, "chrome_metal", 16)


def build_interior_upper(col, root, mats):
    mb2 = MeshBuilder("PKT_Int_F2_All", mats)
    mb3 = MeshBuilder("PKT_Int_F3_All", mats)

    # ==================== LEVEL 2 (Z = 4.30..7.16) ====================
    z2, z2c = Z_F2, Z_F3 - 0.14
    # Floors (Corridor crimson carpet, Study Library oak, 2F Communal Bath ceramic tile, Suites dorm carpet!)
    mb2.box(593.55, 595.65, Y_S + WALL_T, 94.78, z2 - 0.04, z2, "carpet_corr")
    mb2.box(593.55, 595.65, 96.78, Y_N - WALL_T, z2 - 0.04, z2, "carpet_corr")
    mb2.box(X_W + WALL_T, 593.55, 90.05, 96.85, z2 - 0.04, z2, "oak_floor", uv_scale=0.6)  # 2F Study Library!
    mb2.box(595.65, X_E - WALL_T, 90.05, 94.75, z2 - 0.04, z2, "ceramic_floor", uv_scale=0.75)  # 2F Bath!
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, 593.55, Y_S + WALL_T, 90.05), (X_W + WALL_T, 593.55, 96.85, Y_N - WALL_T),
        (595.65, X_SE - WALL_T, Y_S + WALL_T, Y_STEP), (595.65, X_E - WALL_T, Y_STEP, 90.05),
        (595.65, X_E - WALL_T, 96.85, Y_N - WALL_T),
    ):
        mb2.box(xa, xb, ya, yb, z2 - 0.04, z2, "carpet_dorm")
    for (py0, py1, _) in PAV_BAYS:
        mb2.box(X_PAV + WALL_T, X_W + WALL_T + 0.02, py0 + WALL_T, py1 - WALL_T, z2 - 0.04, z2, "carpet_dorm")
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        mb2.box(X_E - WALL_T - 0.02, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z2 - 0.04, z2, "carpet_dorm")
    # 2F Ceiling / 3F Structural Slab (with stairwell cutout X in [593.55, 596.10], Y in [94.78, 96.78]!)
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, 593.55, Y_S + WALL_T, Y_N - WALL_T),
        (593.55, X_SE - WALL_T, Y_S + WALL_T, Y_STEP),
        (593.55, X_E - WALL_T, Y_STEP, 94.78),
        (596.10, X_E - WALL_T, 94.78, 96.78),
        (593.55, X_E - WALL_T, 96.78, Y_N - WALL_T),
    ):
        mb2.box(xa, xb, ya, yb, z2c, Z_F3 - 0.04, "ceiling_white")

    # 2F Interior Wall Liners (exact punched windows, 4-wall subway tile in 2F Communal Bath!)
    w2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in WEST_WINS if Z_F2 <= oz0 < Z_F3]
    for (py0, py1, _) in PAV_BAYS:
        w2_ops.append((py0, py1, z2, z2c))
    _punched_wall_x(mb2, X_W + WALL_T, X_W + WALL_T + 0.04, Y_S + WALL_T, Y_N - WALL_T, z2, z2c, w2_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb2, X_PAV + WALL_T, X_PAV + WALL_T + 0.04, py0 + WALL_T, py1 - WALL_T, z2, z2c, [(pmid - 0.90, pmid + 0.90, z2 + 0.72, z2 + 2.32)], "plaster_warm")
        mb2.box(X_PAV + WALL_T, X_W + WALL_T + 0.04, py0 + WALL_T, py0 + WALL_T + 0.04, z2, z2c, "plaster_warm")
        mb2.box(X_PAV + WALL_T, X_W + WALL_T + 0.04, py1 - WALL_T - 0.04, py1 - WALL_T, z2, z2c, "plaster_warm")
    s2_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in SOUTH_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_y(mb2, Y_S + WALL_T, Y_S + WALL_T + 0.04, X_W + WALL_T, X_SE - WALL_T, z2, z2c, s2_ops, "plaster_warm")
    n2_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in NORTH_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_y(mb2, Y_N - WALL_T - 0.04, Y_N - WALL_T, X_W + WALL_T, X_E - WALL_T, z2, z2c, n2_ops, "plaster_warm")
    e2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if Z_F2 <= oz0 < Z_F3]
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e2_ops.append((ey0, ey1, z2, z2c))
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T, Y_STEP + WALL_T, 90.05, z2, z2c, e2_ops, "plaster_warm")
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T, 90.05, 94.75, z2, z2c, e2_ops, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb2, X_E - WALL_T - 0.04, X_E - WALL_T, 94.75, Y_N - WALL_T, z2, z2c, e2_ops, "plaster_warm")
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        _punched_wall_x(mb2, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z2, z2c, [(emid - 0.625, emid + 0.625, z2 + 0.75, z2 + 2.28)], "plaster_warm")
        mb2.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T, ey0 + WALL_T, ey0 + WALL_T + 0.04, z2, z2c, "plaster_warm")
        mb2.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T, ey1 - WALL_T - 0.04, ey1 - WALL_T, z2, z2c, "plaster_warm")
    se2_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in SE_RET_WINS if Z_F2 <= oz0 < Z_F3]
    _punched_wall_x(mb2, X_SE - WALL_T - 0.04, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T, z2, z2c, se2_ops, "plaster_warm")

    # 2F Corridor Walls & Suite Dividers
    w_doors = [(80.8, 81.7, z2, z2 + 2.12), (86.2, 87.1, z2, z2 + 2.12), (92.6, 94.2, z2, z2 + 2.25), (99.8, 100.7, z2, z2 + 2.12), (105.0, 105.9, z2, z2 + 2.12)]
    _punched_wall_x(mb2, 593.49, 593.59, Y_S + WALL_T + 0.04, Y_N - WALL_T - 0.04, z2, z2c, w_doors, "plaster_warm")
    e_doors = [(86.8, 87.7, z2, z2 + 2.12), (92.8, 93.7, z2, z2 + 2.12), (94.8, 96.7, z2, z2c), (98.0, 98.9, z2, z2 + 2.12), (101.8, 102.7, z2, z2 + 2.12), (105.4, 106.3, z2, z2 + 2.12)]
    _punched_wall_x(mb2, 595.61, 595.71, Y_STEP + WALL_T, Y_N - WALL_T - 0.04, z2, z2c, e_doors, "plaster_warm")
    # 2F Suite Cross-Partitions
    for py in (83.30, 90.05, 96.85, 103.60):
        mb2.box(X_W + WALL_T + 0.04, 593.49, py - 0.05, py + 0.05, z2, z2c, "plaster_warm")
    for py in (90.05, 94.75, 96.85, 100.45, 104.20):
        mb2.box(595.71, X_E - WALL_T - 0.04, py - 0.05, py + 0.05, z2, z2c, "plaster_warm")
    # 4-Wall Subway Tile Liners inside 2F Communal Brother Bathroom!
    mb2.box(595.71, X_E - WALL_T - 0.04, 90.10, 90.14, z2, z2c, "subway_tile", uv_scale=0.8)
    mb2.box(595.71, X_E - WALL_T - 0.04, 94.66, 94.70, z2, z2c, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb2, 595.71, 595.75, 90.10, 94.70, z2, z2c, [(92.8, 93.7, z2, z2 + 2.12)], "subway_tile", uv_scale=0.8)
    # Corridor 'SUITE 204' plaque!
    mb2.sign_quad(593.60, 104.35, z2 + 1.48, z2 + 1.72, 0.48, "+X", "sign_door_plaque")

    # 2F CHAPTER STUDY LIBRARY (West-Center, X in [588.37, 593.49], Y in [90.10, 96.80])
    for ty in (91.95, 94.95):
        mb2.box(589.60, 591.90, ty - 0.52, ty + 0.52, z2 + 0.74, z2 + 0.79, "oak_wood")
        for lx in (589.72, 591.78):
            for ly in (ty - 0.42, ty + 0.42):
                mb2.cyl(lx, ly, z2, z2 + 0.74, 0.028, "oak_wood", 10)
        for cx in (590.15, 591.35):
            add_chair(mb2, cx, ty - 0.75, z2, yaw=0.0, seat_mat="upholstery_navy")
            add_chair(mb2, cx, ty + 0.75, z2, yaw=math.pi, seat_mat="upholstery_navy")
            mb2.obox((cx, ty - 0.15, z2 + 0.80), (0.24, 0.34, 0.014), "stainless")
            mb2.obox((cx, ty - 0.02, z2 + 0.91), (0.24, 0.012, 0.21), "stainless", rot_x=-0.22)
    mb2.sign_quad(593.47, 91.55, z2 + 1.08, z2 + 2.02, 1.66, "-X", "sign_whiteboard")
    mb2.sign_quad(590.85, 90.14, z2 + 1.32, z2 + 2.15, 1.35, "+Y", "sign_flag_banner")

    # 2F COMMUNAL BROTHER BATHROOM (East-Center, 3-sink granite vanity + 2 grounded stalls + 2 walk-in showers!)
    add_recessed_sink_vanity(mb2, 597.80, 94.36, z2, width=2.45, facing="-Y", n_sinks=3)
    # 2 Grounded Toilet Stalls along South wall (Y = 90.15..91.75) — one open showing sculpted toilet + ADA bar!
    for sx in (596.45, 597.85):
        add_grounded_toilet(mb2, sx, 90.52, z2, facing="+Y")
    for px in (597.15, 598.55):
        mb2.box(px - 0.025, px + 0.025, 90.15, 91.68, z2 + 0.18, z2 + 1.98, "stainless")
        mb2.cyl(px, 91.64, z2, z2 + 1.98, 0.022, "stainless", 10)
    mb2.box(595.82, 597.08, 91.64, 91.68, z2 + 0.18, z2 + 1.96, "stainless")  # Closed stall 1
    mb2.obox((597.50, 91.96, z2 + 1.07), (0.76, 0.035, 1.78), "stainless", rot_z=0.78)  # Open stall 2!
    # 2 Walk-In Subway-Tiled Shower Alcoves (SE corner X in [598.75, 600.25], Y in [90.15, 93.90] — divider at 92.25 strictly between East windows!)
    mb2.box(598.70, 598.80, 90.15, 93.90, z2, z2 + 0.12, "porcelain_white")
    mb2.box(598.72, 600.24, 92.21, 92.29, z2, z2 + 2.15, "subway_tile", uv_scale=0.8)
    for sy in (91.15, 93.10):
        mb2.cyl_axis((599.25, sy, z2 + 2.08), (599.25, sy, z2 + 1.96), 0.014, 0.08, "chrome_metal", 14)

    # 8 Furnished 2F Suites
    for idx, (x0, x1, y0, y1, sd) in enumerate((
        (X_W + WALL_T + 0.05, 593.45, Y_S + WALL_T + 0.05, 83.25, "W"),
        (X_W + WALL_T + 0.05, 593.45, 83.35, 89.98, "W"),
        (X_W + WALL_T + 0.05, 593.45, 96.90, 103.55, "W"),
        (X_W + WALL_T + 0.05, 593.45, 103.65, Y_N - WALL_T - 0.05, "W"),
        (595.75, X_E - WALL_T - 0.05, Y_STEP + WALL_T + 0.05, 89.98, "E"),
        (595.75, X_E - WALL_T - 0.05, 96.90, 100.40, "E"),
        (595.75, X_E - WALL_T - 0.05, 100.50, 104.15, "E"),
        (595.75, X_E - WALL_T - 0.05, 104.25, Y_N - WALL_T - 0.05, "E"),
    )):
        _furnish_suite(mb2, x0, x1, y0, y1, z2, side=sd, seed=idx)

    # Staircase ascending 2F -> 3F (X in [593.60, 596.05], Y in [94.85, 96.65])
    for s in range(14):
        sx0 = 593.65 + s * 0.175
        sz = z2 + (s + 1) * ((Z_F3 - Z_F2) / 14.0)
        mb2.box(sx0, sx0 + 0.19, 95.05, 96.65, sz - 0.16, sz, "oak_wood")

    # ==================== LEVEL 3 (Z = 7.30..9.60, STRICTLY BELOW ROOF!) ====================
    z3, z3c = Z_F3, 9.56
    # Floors (3F corridor carpet, Chapter Room oak, 3F Laundry ceramic tile, 6 Suites carpet!)
    mb3.box(594.05, 595.65, Y_S + WALL_T, 94.78, z3 - 0.04, z3, "carpet_corr")
    mb3.box(594.05, 595.65, 96.78, Y_N - WALL_T, z3 - 0.04, z3, "carpet_corr")
    mb3.box(591.25, 594.05, 89.80, 97.10, z3 - 0.04, z3, "oak_floor", uv_scale=0.6)  # Chapter Room!
    mb3.box(595.65, X_E - WALL_T, 90.05, 94.75, z3 - 0.04, z3, "ceramic_floor", uv_scale=0.75)  # 3F Laundry!
    for (xa, xb, ya, yb) in (
        (591.25, 594.05, 83.35, 89.80), (591.25, 594.05, 97.10, 103.55),
        (595.65, X_E - WALL_T, Y_STEP, 90.05), (595.65, X_E - WALL_T, 96.85, Y_N - WALL_T),
    ):
        mb3.box(xa, xb, ya, yb, z3 - 0.04, z3, "carpet_dorm")
    # Pavilion 3F sunlit floor extensions right out to X_PAV + WALL_T!
    for (py0, py1, _) in PAV_BAYS:
        mb3.box(X_PAV + WALL_T, 591.28, py0 + WALL_T, py1 - WALL_T, z3 - 0.04, z3, "carpet_dorm")
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        mb3.box(X_E - WALL_T - 0.02, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z3 - 0.04, z3, "carpet_dorm")

    # 3F Ceiling strictly underneath pitched roof (Z = 9.56..9.60)
    mb3.box(591.22, X_E - WALL_T, Y_STEP + WALL_T, Y_N - WALL_T, z3c, z3c + 0.04, "ceiling_white")
    mb3.box(591.22, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T, z3c, z3c + 0.04, "ceiling_white")
    for (py0, py1, _) in PAV_BAYS:
        mb3.box(X_PAV + WALL_T, 591.25, py0 + WALL_T, py1 - WALL_T, 9.48, 9.52, "ceiling_white")

    # 3F Kneewall (X = 591.25) punched cleanly at Pavilions & Dormers + East/North/South liners!
    k_ops = [(py0, py1, z3, z3c) for (py0, py1, _) in PAV_BAYS] + [(dy0, dy1, z3, z3c) for (dy0, dy1, _) in DORMER_BAYS]
    _punched_wall_x(mb3, 591.18, 591.26, Y_S + WALL_T, Y_N - WALL_T, z3, z3c, k_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb3, X_PAV + WALL_T, X_PAV + WALL_T + 0.04, py0 + WALL_T, py1 - WALL_T, z3, z3c, [(pmid - 0.81, pmid + 0.81, z3 + 0.65, z3 + 2.05)], "plaster_warm")
        mb3.box(X_PAV + WALL_T, 591.25, py0 + WALL_T, py0 + WALL_T + 0.04, z3, z3c, "plaster_warm")
        mb3.box(X_PAV + WALL_T, 591.25, py1 - WALL_T - 0.04, py1 - WALL_T, z3, z3c, "plaster_warm")
    e3_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if oz0 >= Z_F3]
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e3_ops.append((ey0, ey1, z3, z3c))
    _punched_wall_x(mb3, X_E - WALL_T - 0.04, X_E - WALL_T, Y_STEP + WALL_T, Y_N - WALL_T, z3, z3c, e3_ops, "plaster_warm")
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        _punched_wall_x(mb3, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z3, z3c, [(emid - 0.625, emid + 0.625, z3 + 0.75, z3 + 2.15)], "plaster_warm")
    # 3F Corridor & Room Partitions
    _punched_wall_x(mb3, 594.00, 594.10, 83.35, 103.55, z3, z3c, [(85.0, 85.9, z3, z3 + 2.05), (92.8, 94.1, z3, z3 + 2.10), (101.2, 102.1, z3, z3 + 2.05)], "plaster_warm")
    _punched_wall_x(mb3, 595.61, 595.71, Y_STEP + WALL_T, Y_N - WALL_T - 0.04, z3, z3c, [(87.2, 88.1, z3, z3 + 2.05), (92.2, 93.2, z3, z3 + 2.05), (94.8, 96.7, z3, z3c), (98.0, 98.9, z3, z3 + 2.05), (101.8, 102.7, z3, z3 + 2.05), (105.4, 106.3, z3, z3 + 2.05)], "plaster_warm")
    for py in (89.80, 97.10):
        mb3.box(591.26, 594.00, py - 0.05, py + 0.05, z3, z3c, "plaster_warm")
    for py in (90.05, 94.75, 96.85, 100.45, 104.20):
        mb3.box(595.71, X_E - WALL_T - 0.04, py - 0.05, py + 0.05, z3, z3c, "plaster_warm")

    # 3F FORMAL CHAPTER MEETING ROOM (West-Center, X in [591.26, 594.00], Y in [89.85, 97.05])
    mb3.box(591.45, 593.80, 90.00, 91.25, z3, z3 + 0.16, "oak_wood")  # Officer dais
    mb3.box(592.32, 592.94, 90.65, 91.10, z3 + 0.16, z3 + 1.24, "mahogany_wood")  # Officer lectern
    mb3.sign_quad(592.63, 89.88, z3 + 1.15, z3 + 2.05, 1.55, "+Y", "sign_flag_banner")
    mb3.sign_quad(591.30, 93.45, z3 + 1.10, z3 + 1.98, 1.55, "+X", "sign_crest_foyer")
    for by in (92.20, 93.35, 94.50, 95.65):
        mb3.box(591.55, 593.70, by - 0.22, by + 0.22, z3 + 0.44, z3 + 0.49, "oak_wood")
        mb3.box(591.55, 593.70, by + 0.16, by + 0.22, z3 + 0.49, z3 + 0.88, "oak_wood")
        for lx in (591.68, 593.56):
            mb3.box(lx - 0.04, lx + 0.04, by - 0.20, by + 0.20, z3, z3 + 0.44, "oak_wood")

    # 3F CENTRAL HOUSE LAUNDRY (East-Center, 4 stacked circular-porthole machines + sign + folding counter!)
    for wx in (596.35, 597.25, 598.15, 599.05):
        _add_front_load_washer(mb3, wx, 94.26, z3, facing="-Y", stacked=True)
    mb3.sign_quad(597.70, 94.66, z3 + 1.94, z3 + 2.26, 1.85, "-Y", "sign_laundry")
    # Oak folding counter along South wall + 2 hollow-cavity laundry baskets!
    mb3.box(596.20, 599.40, 90.18, 90.88, z3 + 0.84, z3 + 0.90, "oak_wood")
    for lx in (596.32, 597.80, 599.28):
        mb3.box(lx - 0.04, lx + 0.04, 90.22, 90.84, z3, z3 + 0.84, "oak_wood")
    for bx in (596.90, 598.55):
        mb3.box(bx - 0.24, bx + 0.24, 90.28, 90.76, z3 + 0.90, z3 + 0.93, "upholstery_navy")
        for sx in (-0.23, 0.23):
            mb3.box(bx + sx - 0.015, bx + sx + 0.015, 90.28, 90.76, z3 + 0.93, z3 + 1.18, "upholstery_navy")
        for sy in (90.28, 90.74):
            mb3.box(bx - 0.24, bx + 0.24, sy - 0.015, sy + 0.015, z3 + 0.93, z3 + 1.18, "upholstery_navy")

    # 6 Furnished 3F Residential Suites (2 sunlit West Pavilion Suites + 4 East Clapboard Suites!)
    for idx, (x0, x1, y0, y1, sd) in enumerate((
        (X_PAV + WALL_T + 0.08, 593.95, 83.65, 86.65, "W"),
        (X_PAV + WALL_T + 0.08, 593.95, 100.25, 103.25, "W"),
        (595.75, X_E - WALL_T - 0.05, Y_STEP + WALL_T + 0.05, 89.98, "E"),
        (595.75, X_E - WALL_T - 0.05, 96.90, 100.40, "E"),
        (595.75, X_E - WALL_T - 0.05, 100.50, 104.15, "E"),
        (595.75, X_E - WALL_T - 0.05, 104.25, Y_N - WALL_T - 0.05, "E"),
    )):
        _furnish_suite(mb3, x0, x1, y0, y1, z3, side=sd, seed=idx + 5)

    # Invisible Native Cycles Ceiling Lights on Level 2 & Level 3
    for (nm, loc, en, sx, sy) in (
        ("PKT_Light_F2_Study", (590.9, 93.4, z2c - 0.08), 300, 2.2, 3.0),
        ("PKT_Light_F2_Bath", (597.8, 92.4, z2c - 0.08), 260, 2.2, 2.2),
        ("PKT_Light_F2_CorrS", (594.6, 86.5, z2c - 0.08), 180, 1.2, 4.0),
        ("PKT_Light_F2_CorrN", (594.6, 101.5, z2c - 0.08), 180, 1.2, 4.0),
        ("PKT_Light_F2_SuiteSW", (591.0, 86.5, z2c - 0.08), 240, 2.0, 2.6),
        ("PKT_Light_F2_SuiteS1", (591.0, 81.0, z2c - 0.08), 220, 1.8, 2.2),
        ("PKT_Light_F2_SuiteNW", (591.0, 101.0, z2c - 0.08), 240, 2.0, 2.6),
        ("PKT_Light_F2_SuiteN4", (591.0, 105.8, z2c - 0.08), 220, 1.8, 2.2),
        ("PKT_Light_F2_SuiteNE", (598.0, 102.0, z2c - 0.08), 240, 2.0, 2.8),
        ("PKT_Light_F3_Chapter", (592.6, 93.4, z3c - 0.08), 280, 1.8, 3.4),
        ("PKT_Light_F3_Laundry", (597.8, 92.4, z3c - 0.08), 260, 2.2, 2.2),
        ("PKT_Light_F3_PavS", (591.0, 85.15, z3c - 0.08), 220, 2.0, 2.0),
        ("PKT_Light_F3_PavN", (591.0, 101.75, z3c - 0.08), 220, 2.0, 2.0),
        ("PKT_Light_F3_SuiteNE", (598.0, 102.0, z3c - 0.08), 240, 2.0, 2.8),
    ):
        add_invisible_area_light(col, root, nm, loc, en, sx, sy)

    return [mb2.finalize(col, root), mb3.finalize(col, root)]
