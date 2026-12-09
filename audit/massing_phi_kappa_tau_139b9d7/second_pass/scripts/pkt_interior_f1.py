"""Level 1 Interior (Grand Foyer, Fireplace Parlor, Dining, Commercial Kitchen, Billiards Rec, 1F ADA Bath)."""
import math
from pkt_core import (
    MeshBuilder, add_invisible_area_light, add_chair, add_plush_sofa,
    add_recessed_sink_vanity, add_grounded_toilet, add_ceiling_fixture, add_bookshelf,
    X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Y_MID, Z_F1, Z_F2, WALL_T,
)
from pkt_exterior import (
    WEST_WINS, EAST_MAIN_WINS, SOUTH_WINS, NORTH_WINS, SE_RET_WINS,
    PAV_BAYS, EAST_PROJ_BAYS, X_PAV, X_EBAY, _punched_wall_x, _punched_wall_y,
)


def _add_chandelier(mb, cx, cy, z_ceil):
    mb.cyl(cx, cy, z_ceil - 0.38, z_ceil - 0.004, 0.018, "brass_metal", 10)
    mb.cyl(cx, cy, z_ceil - 0.04, z_ceil - 0.004, 0.09, "brass_metal", 14)
    for k in range(4):
        a = k * math.pi * 0.5 + 0.4
        px, py = cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a)
        mb.cyl_axis((cx, cy, z_ceil - 0.36), (px, py, z_ceil - 0.32), 0.01, 0.01, "brass_metal", 8)
        mb.sphere((px, py, z_ceil - 0.24), 0.068, "warm_led", segs=12, rings=8)


def _add_armchair(mb, cx, cy, z0, yaw=0.0, fab="upholstery_crimson"):
    c_cos, c_sin = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return (cx + lx * c_cos - ly * c_sin, cy + lx * c_sin + ly * c_cos, z0 + lz)
    for sx in (-0.32, 0.32):
        for sy in (-0.30, 0.30):
            mb.cyl(*pt(sx, sy, 0.0)[:2], z0, z0 + 0.14, 0.022, "mahogany_wood", 8)
    mb.obox(pt(0, 0, 0.28), (0.76, 0.74, 0.26), fab, rot_z=yaw)
    mb.obox(pt(0, 0.05, 0.45), (0.58, 0.58, 0.12), fab, rot_z=yaw)
    mb.obox(pt(0, -0.30, 0.64), (0.74, 0.16, 0.58), fab, rot_z=yaw)
    for sx in (-0.33, 0.33):
        mb.obox(pt(sx, 0.02, 0.52), (0.12, 0.68, 0.24), fab, rot_z=yaw)


def _add_door_casing_y(mb, y_mid, x0, x1, z0, z1, th=0.12):
    """Crisp white architectural doorway casing strictly proud outside Y-normal partition faces (0 SAT)."""
    for (ya, yb) in ((y_mid - th * 0.5 - 0.024, y_mid - th * 0.5 - 0.005), (y_mid + th * 0.5 + 0.005, y_mid + th * 0.5 + 0.024)):
        mb.box(x0 - 0.075, x0 - 0.005, ya, yb, z0 + 0.006, z1 - 0.004, "white_trim")
        mb.box(x1 + 0.005, x1 + 0.075, ya, yb, z0 + 0.006, z1 - 0.004, "white_trim")
        mb.box(x0 - 0.075, x1 + 0.075, ya, yb, z1 + 0.004, z1 + 0.075, "white_trim")


def _add_door_casing_x(mb, x_mid, y0, y1, z0, z1, th=0.12):
    """Crisp white architectural doorway casing strictly proud outside X-normal partition faces (0 SAT)."""
    for (xa, xb) in ((x_mid - th * 0.5 - 0.024, x_mid - th * 0.5 - 0.005), (x_mid + th * 0.5 + 0.005, x_mid + th * 0.5 + 0.024)):
        mb.box(xa, xb, y0 - 0.075, y0 - 0.005, z0 + 0.006, z1 - 0.004, "white_trim")
        mb.box(xa, xb, y1 + 0.005, y1 + 0.075, z0 + 0.006, z1 - 0.004, "white_trim")
        mb.box(xa, xb, y0 - 0.075, y1 + 0.075, z1 + 0.004, z1 + 0.075, "white_trim")


def build_interior_f1(col, root, mats):
    mb_arch = MeshBuilder("PKT_Int_F1_Arch", mats)
    mb_furn = MeshBuilder("PKT_Int_F1_Furn", mats)
    z0, zc = Z_F1, Z_F2 - 0.14  # Floor 1.30, ceiling 4.16 (2.86 m clear!)

    # 1. Room-Specific Floors (Seamless — ZERO Parlor SE sliver, ZERO pavilion gaps!)
    mb_arch.box(X_W + WALL_T, 594.72, Y_S + WALL_T, Y_N - WALL_T, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T + 0.02, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, X_E - WALL_T, Y_STEP + WALL_T + 0.02, 91.50, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, 596.32, 91.50, 96.85, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(596.32, X_E - WALL_T, 94.72, 96.85, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(596.32, X_E - WALL_T, 91.50, 94.72, z0 - 0.04, z0, "ceramic_floor", uv_scale=0.75)  # 1F ADA Bath
    mb_arch.box(594.72, X_E - WALL_T, 96.85, Y_N - WALL_T, z0 - 0.04, z0, "kitchen_tile", uv_scale=0.75)  # Kitchen
    for (py0, py1, _) in PAV_BAYS:
        mb_arch.box(X_PAV + WALL_T, X_W + WALL_T, py0 + WALL_T, py1 - WALL_T, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        fmat = "kitchen_tile" if ey0 > 96.0 else "oak_floor"
        mb_arch.box(X_E - WALL_T, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z0 - 0.04, z0, fmat, uv_scale=0.6)

    # 1F Ceiling Slab (strictly ends at Z_F2 - 0.045; stairwell cutout cleanly in East Stair Bay X in [595.75, 599.25], Y in [94.80, 96.76]!)
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T),
        (X_W + WALL_T, 595.75, Y_STEP + WALL_T, Y_N - WALL_T),
        (595.75, X_E - WALL_T, Y_STEP + WALL_T, 94.80),
        (599.25, X_E - WALL_T, 94.80, 96.76),
        (595.75, X_E - WALL_T, 96.76, Y_N - WALL_T),
    ):
        mb_arch.box(xa, xb, ya, yb, zc, Z_F2 - 0.045, "ceiling_white")
    # Extend ceiling cleanly into West Pavilions & East Bays (SEALS Dining upper-left & Billiards right bay ceiling gaps!)
    for (py0, py1, _) in PAV_BAYS:
        mb_arch.box(X_PAV + WALL_T, X_W + WALL_T, py0 + WALL_T, py1 - WALL_T, zc, Z_F2 - 0.045, "ceiling_white")
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        mb_arch.box(X_E - WALL_T, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, zc, Z_F2 - 0.045, "ceiling_white")
    # Sealed white drywall collar strictly inside stairwell ceiling cutout (0 SAT!)
    mb_arch.box(595.755, 595.80, 94.805, 96.755, zc + 0.005, Z_F2 - 0.005, "plaster_warm")
    mb_arch.box(599.20, 599.245, 94.805, 96.755, zc + 0.005, Z_F2 - 0.005, "plaster_warm")

    # 2. Interior Wall Liners (ZERO raw exterior brick/clapboard indoors! Exact punched window openings!)
    w_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in WEST_WINS if oz0 < Z_F2]
    w_ops.append((Y_MID - 0.60, Y_MID + 0.60, z0, z0 + 2.25))
    for (py0, py1, _) in PAV_BAYS:
        w_ops.append((py0, py1, z0, zc))
    _punched_wall_x(mb_arch, X_W + WALL_T + 0.008, X_W + WALL_T + 0.04, Y_S + WALL_T + 0.04, Y_N - WALL_T - 0.04, z0, zc, w_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb_arch, X_PAV + WALL_T + 0.008, X_PAV + WALL_T + 0.04, py0 + WALL_T + 0.04, py1 - WALL_T - 0.04, z0, zc, [(pmid - 0.90, pmid + 0.90, z0 + 0.72, z0 + 2.38)], "plaster_warm")
        # Full-depth plaster return covering inner brick jamb cleanly (ZERO tan brick peeking inside Dining/Parlor!)
        mb_arch.box(X_PAV + WALL_T + 0.008, X_W + WALL_T + 0.04, py0 + WALL_T + 0.008, py0 + WALL_T + 0.04, z0, zc, "plaster_warm")
        mb_arch.box(X_PAV + WALL_T + 0.008, X_W + WALL_T + 0.04, py1 - WALL_T - 0.04, py1 - WALL_T - 0.008, z0, zc, "plaster_warm")
        mb_arch.box(X_W + WALL_T + 0.008, X_W + WALL_T + 0.04, py0, py0 + WALL_T + 0.008, z0, zc, "plaster_warm")
        mb_arch.box(X_W + WALL_T + 0.008, X_W + WALL_T + 0.04, py1 - WALL_T - 0.008, py1, z0, zc, "plaster_warm")

    s_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in SOUTH_WINS if oz0 < Z_F2]
    _punched_wall_y(mb_arch, Y_S + WALL_T + 0.008, Y_S + WALL_T + 0.04, X_W + WALL_T + 0.04, X_SE - WALL_T - 0.04, z0, zc, s_ops, "plaster_warm")
    n_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in NORTH_WINS if oz0 < Z_F2]
    _punched_wall_y(mb_arch, Y_N - WALL_T - 0.04, Y_N - WALL_T - 0.008, X_W + WALL_T + 0.04, 594.66, z0, zc, n_ops, "plaster_warm")
    _punched_wall_y(mb_arch, Y_N - WALL_T - 0.04, Y_N - WALL_T - 0.008, 594.82, X_E - WALL_T - 0.04, z0, zc, n_ops, "subway_tile", uv_scale=0.8)

    e_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if oz0 < Z_F2]
    e_ops.append((95.30, 96.30, z0, z0 + 2.18))
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e_ops.append((ey0, ey1, z0, zc))
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, Y_STEP + WALL_T + 0.04, 91.42, z0, zc, e_ops, "plaster_warm")
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, 91.56, 94.64, z0, zc, e_ops, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, 94.76, 96.79, z0, zc, e_ops, "plaster_warm")
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, 96.91, Y_N - WALL_T - 0.04, z0, zc, e_ops, "subway_tile", uv_scale=0.8)
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        lm = "subway_tile" if ey0 > 96.0 else "plaster_warm"
        _punched_wall_x(mb_arch, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey0 + WALL_T + 0.04, ey1 - WALL_T - 0.04, z0, zc, [(emid - 0.625, emid + 0.625, z0 + 0.85, z0 + 2.30)], lm, uv_scale=0.8)
        mb_arch.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey0 + WALL_T + 0.008, ey0 + WALL_T + 0.04, z0, zc, lm)
        mb_arch.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T - 0.008, ey1 - WALL_T - 0.04, ey1 - WALL_T - 0.008, z0, zc, lm)
        mb_arch.box(X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, ey0, ey0 + WALL_T + 0.008, z0, zc, lm)
        mb_arch.box(X_E - WALL_T - 0.04, X_E - WALL_T - 0.008, ey1 - WALL_T - 0.008, ey1, z0, zc, lm)
    se_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in SE_RET_WINS if oz0 < Z_F2]
    _punched_wall_x(mb_arch, X_SE - WALL_T - 0.04, X_SE - WALL_T - 0.008, Y_S + WALL_T + 0.04, Y_STEP + WALL_T + 0.04, z0, zc, se_ops, "plaster_warm")
    mb_arch.box(X_SE - WALL_T, X_E - WALL_T - 0.04, Y_STEP + WALL_T + 0.008, Y_STEP + WALL_T + 0.04, z0, zc, "plaster_warm")

    # 3. Interior Partitions + Crisp White Doorway Casings + Continuous Oak Baseboards!
    _punched_wall_y(mb_arch, 89.99, 90.11, X_W + WALL_T + 0.04, 594.16, z0, zc, [(589.60, 591.60, z0, z0 + 2.35)], "plaster_warm")
    _add_door_casing_y(mb_arch, 90.05, 589.60, 591.60, z0, z0 + 2.35)
    # Foyer / Dining + Kitchen partition: ALWAYS plaster_warm on South/stairwell face, subway_tile ONLY on North Kitchen face!
    _punched_wall_y(mb_arch, 96.79, 96.91, X_W + WALL_T + 0.04, 594.66, z0, zc, [(589.60, 591.60, z0, z0 + 2.35)], "plaster_warm")
    _add_door_casing_y(mb_arch, 96.85, 589.60, 591.60, z0, z0 + 2.35)
    _punched_wall_y(mb_arch, 96.79, 96.87, 594.66, X_E - WALL_T - 0.04, z0, zc, [(596.60, 597.60, z0, z0 + 2.18)], "plaster_warm")
    _punched_wall_y(mb_arch, 96.87, 96.91, 594.82, X_E - WALL_T - 0.04, z0, zc, [(596.60, 597.60, z0, z0 + 2.18)], "subway_tile", uv_scale=0.8)
    _add_door_casing_y(mb_arch, 96.85, 596.60, 597.60, z0, z0 + 2.18)
    # Dining / Kitchen divider
    _punched_wall_x(mb_arch, 594.66, 594.77, 96.91, Y_N - WALL_T - 0.04, z0, zc, [(98.20, 99.40, z0, z0 + 2.18)], "plaster_warm")
    _punched_wall_x(mb_arch, 594.78, 594.82, 96.91, Y_N - WALL_T - 0.04, z0, zc, [(98.20, 99.40, z0, z0 + 2.18)], "subway_tile", uv_scale=0.8)
    _add_door_casing_x(mb_arch, 594.74, 98.20, 99.40, z0, z0 + 2.18)
    # Parlor / Billiards divider
    _punched_wall_x(mb_arch, 594.16, 594.28, Y_STEP + WALL_T + 0.04, 89.99, z0, zc, [(88.50, 89.65, z0, z0 + 2.25)], "plaster_warm")
    _add_door_casing_x(mb_arch, 594.22, 88.50, 89.65, z0, z0 + 2.25)
    # Foyer East feature wall
    _punched_wall_x(mb_arch, 594.16, 594.28, 90.11, 94.72, z0, zc, [(93.45, 94.55, z0, z0 + 2.25)], "plaster_warm")
    _add_door_casing_x(mb_arch, 594.22, 93.45, 94.55, z0, z0 + 2.25)
    # 1F ADA Bath enclosure (4-wall subway tile inside, plaster outside!)
    mb_arch.box(594.28, X_E - WALL_T - 0.04, 91.42, 91.52, z0, zc, "plaster_warm")
    mb_arch.box(596.40, X_E - WALL_T - 0.04, 91.52, 91.56, z0, zc, "subway_tile", uv_scale=0.8)
    mb_arch.box(596.32, X_E - WALL_T - 0.04, 94.68, 94.76, z0, zc, "plaster_warm")
    mb_arch.box(596.40, X_E - WALL_T - 0.04, 94.64, 94.68, z0, zc, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb_arch, 596.26, 596.36, 91.52, 94.68, z0, zc, [(92.65, 93.55, z0, z0 + 2.15)], "plaster_warm")
    _punched_wall_x(mb_arch, 596.36, 596.40, 91.52, 94.68, z0, zc, [(92.65, 93.55, z0, z0 + 2.15)], "subway_tile", uv_scale=0.8)
    _add_door_casing_x(mb_arch, 596.33, 92.65, 93.55, z0, z0 + 2.15)
    mb_furn.obox((596.52, 92.78, z0 + 1.076), (0.045, 0.88, 2.13), "mahogany_wood", rot_z=0.62)
    # Continuous oak baseboards in Foyer, Parlor, Dining & Billiards!
    for (x0b, x1b, y0b, y1b) in (
        (594.14, 594.16, 90.12, 93.42), (591.64, 594.14, 90.11, 90.13), (591.64, 594.14, 89.97, 89.99),
        (594.64, 594.66, 99.44, Y_N - WALL_T - 0.04), (594.28, X_E - WALL_T - 0.04, 91.40, 91.42),
    ):
        mb_arch.box(x0b, x1b, y0b, y1b, z0, z0 + 0.11, "white_trim")

    # 4. GRAND ENTRY FOYER & OAK STAIRCASE (w/ Closed Stringer + Drywall Stairwell!)
    mb_furn.box(588.90, 593.60, 92.45, 94.45, z0 + 0.002, z0 + 0.016, "rug_persian")
    mb_furn.sign_quad(594.14, 92.45, z0 + 1.48, z0 + 2.34, 1.54, "-X", "sign_crest_foyer")
    mb_furn.box(594.145, 594.158, 91.64, 93.26, z0 + 1.44, z0 + 2.38, "mahogany_wood")
    mb_furn.sign_quad(594.14, 90.85, z0 + 1.38, z0 + 2.28, 1.20, "-X", "sign_composites")
    mb_furn.box(594.145, 594.158, 90.22, 91.48, z0 + 1.34, z0 + 2.32, "mahogany_wood")
    mb_furn.sign_quad(592.75, 90.13, z0 + 1.35, z0 + 2.25, 1.40, "+Y", "sign_flag_banner")
    mb_furn.box(593.52, 594.10, 91.85, 93.05, z0 + 0.78, z0 + 0.84, "mahogany_wood")
    for lx in (593.58, 594.04):
        for ly in (91.92, 92.98):
            mb_furn.cyl(lx, ly, z0, z0 + 0.78, 0.025, "mahogany_wood", 8)
    mb_furn.cyl(593.80, 92.45, z0 + 0.84, z0 + 1.12, 0.06, "brass_metal", 14, r_top=0.10)
    _add_chandelier(mb_furn, 591.35, 93.45, zc)
    # Grand Oak Staircase ascending East from Foyer (X = 593.20) into East Stair Bay (X = 597.80) w/ closed oak stringer!
    n_steps = 15
    for s in range(n_steps):
        sx0 = 593.25 + s * 0.285
        sz = z0 + (s + 1) * ((Z_F2 - Z_F1) / n_steps)
        mb_arch.box(sx0, sx0 + 0.295, 95.02, 96.70, sz - 0.19, sz, "oak_wood")
    # Closed sloped oak stringer fascia along South stair edge!
    mb_arch.prism_xz([(593.20, z0), (597.60, Z_F2), (597.60, Z_F2 - 0.34), (593.20, z0)], 94.96, 95.02, "mahogany_wood")
    mb_furn.cyl_axis((593.22, 95.00, z0 + 0.94), (597.55, 95.00, Z_F2 + 0.94), 0.032, 0.032, "mahogany_wood", 10)
    for s in range(0, n_steps, 2):
        bx = 593.35 + s * 0.285
        bz = z0 + (s + 1) * ((Z_F2 - Z_F1) / n_steps)
        mb_furn.cyl(bx, 95.00, bz, bz + 0.90, 0.015, "oak_wood", 8)
    mb_furn.box(593.14, 593.28, 94.93, 95.07, z0, z0 + 1.05, "mahogany_wood")

    # 5. FORMAL LIVING / FIREPLACE PARLOR (SW Wing + Reading Nook!, 0 SAT!)
    mb_furn.box(593.55, 594.14, 85.35, 87.45, z0 + 0.005, z0 + 0.14, "limestone_hearth")
    mb_furn.box(593.62, 594.14, 85.45, 85.945, z0 + 0.145, zc - 0.005, "limestone_hearth")
    mb_furn.box(593.62, 594.14, 86.855, 87.35, z0 + 0.145, zc - 0.005, "limestone_hearth")
    mb_furn.box(593.62, 594.14, 85.955, 86.845, z0 + 1.02, zc - 0.005, "limestone_hearth")
    mb_furn.box(594.04, 594.14, 85.955, 86.845, z0 + 0.145, z0 + 1.015, "firebox_dark")
    mb_furn.box(593.42, 593.615, 85.35, 87.45, z0 + 1.18, z0 + 1.28, "oak_wood")
    mb_furn.sign_quad(593.59, 86.40, z0 + 1.42, z0 + 2.46, 0.78, "-X", "art_purdue")
    mb_furn.box(593.595, 593.61, 85.98, 86.82, z0 + 1.38, z0 + 2.50, "mahogany_wood")
    mb_furn.box(593.78, 594.00, 86.10, 86.70, z0 + 0.16, z0 + 0.24, "fireplace_glow")
    for ly, lz, ang in ((86.24, 0.28, 0.15), (86.42, 0.28, -0.10), (86.56, 0.27, 0.20), (86.38, 0.38, 0.35)):
        mb_furn.cyl_axis((593.86, ly - 0.18, z0 + lz), (593.92, ly + 0.18, z0 + lz + 0.04 * ang), 0.045, 0.042, "charred_log", 10)
    mb_furn.box(593.64, 593.67, 85.98, 86.82, z0 + 0.14, z0 + 0.18, "wrought_iron")
    mb_furn.box(593.64, 593.67, 85.98, 86.82, z0 + 0.84, z0 + 0.88, "wrought_iron")
    for bi in range(11):
        mb_furn.cyl(593.655, 86.00 + bi * 0.08, z0 + 0.18, z0 + 0.84, 0.007, "wrought_iron", 6)
    # Flanking open-front stocked bookcases (left bookcase cleanly clear of fireplace mantle!)
    add_bookshelf(mb_furn, 593.94, 88.08, z0, facing="-X", w=0.84)
    add_bookshelf(mb_furn, 595.62, 83.75, z0, facing="-X", w=1.05)
    mb_furn.box(589.65, 593.10, 83.60, 88.60, z0 + 0.002, z0 + 0.016, "rug_persian")
    add_plush_sofa(mb_furn, 590.55, 86.40, z0, length=2.20, yaw=-math.pi * 0.5, fab="upholstery_crimson", pillow="upholstery_gold")
    add_plush_sofa(mb_furn, 591.75, 84.05, z0, length=2.05, yaw=0.0, fab="upholstery_navy", pillow="upholstery_gold")
    # Dressed Parlor Coffee Table (hardcover book, brass tray & ceramic mug!)
    mb_furn.box(591.50, 592.55, 85.75, 87.05, z0 + 0.42, z0 + 0.47, "oak_wood")
    for lx in (591.56, 592.49):
        for ly in (85.82, 86.98):
            mb_furn.cyl(lx, ly, z0, z0 + 0.42, 0.025, "oak_wood", 8)
    mb_furn.box(591.75, 592.18, 86.42, 86.82, z0 + 0.47, z0 + 0.505, "brass_metal")
    mb_furn.box(591.84, 592.10, 86.02, 86.32, z0 + 0.47, z0 + 0.505, "book_red")
    mb_furn.cyl(592.00, 86.62, z0 + 0.505, z0 + 0.60, 0.042, "porcelain_white", 12)
    # SW Parlor Reading Nook (fills SW corner cleanly in plan_01!)
    mb_furn.cyl(591.80, 81.10, z0 + 0.002, z0 + 0.016, 1.35, "upholstery_navy", 24)
    _add_armchair(mb_furn, 590.50, 81.10, z0, yaw=-math.pi * 0.5, fab="upholstery_crimson")
    _add_armchair(mb_furn, 593.05, 81.10, z0, yaw=math.pi * 0.5, fab="upholstery_crimson")
    mb_furn.cyl(591.80, 81.10, z0 + 0.54, z0 + 0.58, 0.34, "oak_wood", 18)
    mb_furn.cyl(591.80, 81.10, z0, z0 + 0.54, 0.045, "oak_wood", 12)
    mb_furn.cyl(591.80, 81.10, z0 + 0.58, z0 + 0.86, 0.04, "brass_metal", 12)
    mb_furn.cyl(591.80, 81.10, z0 + 0.84, z0 + 1.06, 0.16, "warm_led", 16, r_top=0.11)
    # Upright Mahogany Piano + Black Sharp Keys + Brass Pedals + Bench
    mb_furn.box(592.05, 593.45, 89.34, 89.94, z0, z0 + 1.24, "mahogany_wood")
    mb_furn.box(592.10, 593.40, 89.10, 89.36, z0 + 0.72, z0 + 0.78, "linen_white")
    for ki in range(26):
        if (ki % 7) not in (2, 6):
            kx = 592.15 + ki * 0.047
            mb_furn.box(kx, kx + 0.022, 89.20, 89.35, z0 + 0.78, z0 + 0.805, "wrought_iron")
    for px in (592.64, 592.75, 592.86):
        mb_furn.box(px - 0.016, px + 0.016, 89.28, 89.38, z0 + 0.04, z0 + 0.07, "brass_metal")
    mb_furn.sign_quad(592.75, 89.32, z0 + 0.86, z0 + 1.16, 0.44, "-Y", "art_sheet_music")
    mb_furn.box(592.35, 593.15, 88.58, 88.94, z0 + 0.46, z0 + 0.52, "mahogany_wood")
    for lx in (592.42, 593.08):
        for ly in (88.64, 88.88):
            mb_furn.cyl(lx, ly, z0, z0 + 0.46, 0.02, "mahogany_wood", 8)
    _add_chandelier(mb_furn, 591.60, 86.40, zc)
    add_ceiling_fixture(mb_furn, 591.80, 81.10, zc, "drum")

    # 6. BROTHERHOOD DINING HALL (NW Wing — unique Heritage Bell Tower Print!)
    for ty in (100.00, 104.70):
        mb_furn.box(589.90, 592.50, ty - 0.56, ty + 0.56, z0 + 0.74, z0 + 0.79, "oak_wood")
        mb_furn.box(590.05, 592.35, ty - 0.16, ty + 0.16, z0 + 0.79, z0 + 0.80, "upholstery_crimson")
        for lx in (590.10, 592.30):
            for ly in (ty - 0.46, ty + 0.46):
                mb_furn.cyl(lx, ly, z0, z0 + 0.74, 0.032, "oak_wood", 10)
        for cx in (590.35, 591.20, 592.05):
            add_chair(mb_furn, cx, ty - 0.80, z0, yaw=0.0)
            add_chair(mb_furn, cx, ty + 0.80, z0, yaw=math.pi)
            for py in (ty - 0.34, ty + 0.34):
                mb_furn.cyl(cx, py, z0 + 0.79, z0 + 0.815, 0.13, "porcelain_white", 14)
        _add_chandelier(mb_furn, 591.20, ty, zc)
    mb_furn.box(594.08, 594.62, 101.20, 103.40, z0, z0 + 0.88, "oak_wood")
    for dy in (101.48, 102.02, 102.58, 103.12):
        mb_furn.box(594.05, 594.09, dy - 0.22, dy + 0.22, z0 + 0.12, z0 + 0.76, "mahogany_wood")
        mb_furn.cyl(594.03, dy, z0 + 0.46, z0 + 0.56, 0.012, "brass_metal", 8)
    for cy in (101.85, 102.75):
        mb_furn.box(594.18, 594.52, cy - 0.24, cy + 0.24, z0 + 0.88, z0 + 1.02, "stainless")
    mb_furn.sign_quad(594.64, 102.30, z0 + 1.32, z0 + 2.26, 1.38, "-X", "art_dining")
    mb_furn.box(594.645, 594.658, 101.58, 103.02, z0 + 1.28, z0 + 2.30, "mahogany_wood")

    # 7. COMMERCIAL CHAPTER KITCHEN (NE Wing — Exhaust Hood Duct to Ceiling + 3-Bay Sink + LED Troffers!)
    mb_furn.box(594.88, 595.72, 100.60, 103.40, z0, z0 + 0.88, "stainless")
    mb_furn.box(594.90, 595.88, 100.45, 103.55, z0 + 2.02, z0 + 2.48, "stainless")
    mb_furn.box(594.92, 595.48, 101.35, 102.65, z0 + 2.48, zc - 0.002, "stainless")  # Hood duct up to ceiling!
    for by in (100.98, 101.65, 102.35, 103.02):
        mb_furn.box(595.02, 595.62, by - 0.24, by + 0.24, z0 + 0.88, z0 + 0.91, "wrought_iron")
        mb_furn.cyl(595.32, by, z0 + 0.91, z0 + 1.14, 0.14, "stainless", 14)
        mb_furn.cyl_axis((595.72, by, z0 + 0.78), (595.78, by, z0 + 0.78), 0.026, 0.022, "wrought_iron", 12)
    for oy in (101.30, 102.70):
        mb_furn.box(595.71, 595.75, oy - 0.56, oy + 0.56, z0 + 0.16, z0 + 0.68, "galv_metal")
        mb_furn.cyl_axis((595.80, oy - 0.42, z0 + 0.62), (595.80, oy + 0.42, z0 + 0.62), 0.016, 0.016, "chrome_metal", 10)
    # Commercial Stainless 3-Bay Wash Sink + Gooseneck Sprayer along North-West counter!
    mb_furn.box(594.88, 595.66, 97.10, 98.10, z0 + 0.82, z0 + 0.88, "stainless")
    mb_furn.box(594.88, 594.94, 97.10, 98.10, z0 + 0.88, z0 + 1.06, "stainless")
    for lx in (594.94, 595.60):
        for ly in (97.16, 98.04):
            mb_furn.cyl(lx, ly, z0, z0 + 0.82, 0.022, "stainless", 10)
    mb_furn.cyl_axis((595.02, 97.60, z0 + 0.88), (595.02, 97.60, z0 + 1.32), 0.016, 0.014, "chrome_metal", 10)
    mb_furn.cyl_axis((595.02, 97.60, z0 + 1.32), (595.28, 97.60, z0 + 1.24), 0.014, 0.012, "chrome_metal", 10)
    # Dual Reach-In Fridge + Center Prep Island + 2 Recessed Ceiling LED Troffers
    mb_furn.box(594.88, 595.76, 104.00, 106.20, z0, z0 + 2.12, "stainless")
    mb_furn.box(595.75, 595.78, 105.08, 105.12, z0 + 0.08, z0 + 2.08, "wrought_iron")
    mb_furn.box(595.76, 595.81, 104.88, 104.96, z0 + 0.90, z0 + 1.55, "chrome_metal")
    mb_furn.box(595.76, 595.81, 105.24, 105.32, z0 + 0.90, z0 + 1.55, "chrome_metal")
    mb_furn.box(597.20, 598.40, 100.60, 104.20, z0 + 0.84, z0 + 0.90, "stainless")
    mb_furn.box(597.28, 598.32, 100.70, 104.10, z0 + 0.24, z0 + 0.28, "stainless")
    for lx in (597.28, 598.32):
        for ly in (100.70, 104.10):
            mb_furn.cyl(lx, ly, z0, z0 + 0.84, 0.025, "stainless", 10)
    mb_furn.box(597.45, 598.15, 101.60, 102.50, z0 + 0.90, z0 + 0.95, "oak_wood")
    mb_furn.cyl(597.80, 103.20, z0 + 0.90, z0 + 1.06, 0.12, "stainless", 16, r_top=0.17)
    add_ceiling_fixture(mb_furn, 597.60, 100.50, zc, "troffer")
    add_ceiling_fixture(mb_furn, 597.60, 104.80, zc, "troffer")

    # 8. BILLIARDS & REC LOUNGE (Rotated Navy Sofa Facing TV + Articulated Console + Cue Rack!)
    bx0, bx1, by0, by1 = 597.40, 598.90, 86.50, 89.10
    mb_furn.box(bx0, bx1, by0, by1, z0 + 0.72, z0 + 0.818, "oak_wood")
    mb_furn.box(bx0 + 0.10, bx1 - 0.10, by0 + 0.10, by1 - 0.10, z0 + 0.822, z0 + 0.845, "billiards_felt")
    for (rx0, rx1, ry0, ry1) in ((bx0, bx0 + 0.09, by0, by1), (bx1 - 0.09, bx1, by0, by1), (bx0 + 0.095, bx1 - 0.095, by0, by0 + 0.09), (bx0 + 0.095, bx1 - 0.095, by1 - 0.09, by1)):
        mb_furn.box(rx0, rx1, ry0, ry1, z0 + 0.822, z0 + 0.875, "oak_wood")
    for px in (bx0 + 0.08, bx1 - 0.08):
        for py in (by0 + 0.08, 0.5 * (by0 + by1), by1 - 0.08):
            mb_furn.cyl(px, py, z0 + 0.83, z0 + 0.88, 0.055, "wrought_iron", 12)
    for lx in (bx0 + 0.14, bx1 - 0.14):
        for ly in (by0 + 0.16, by1 - 0.16):
            mb_furn.cyl(lx, ly, z0, z0 + 0.72, 0.055, "oak_wood", 12)
    b_mats = ("ball_red", "ball_yellow", "ball_black", "ball_red", "ball_yellow", "ball_red", "ball_yellow", "ball_red", "ball_yellow", "ball_red")
    k = 0
    for row in range(4):
        for col_i in range(row + 1):
            mb_furn.sphere((598.15 + (col_i - row * 0.5) * 0.068, 88.25 + row * 0.060, z0 + 0.875), 0.030, b_mats[k], segs=16, rings=10)
            k += 1
    mb_furn.sphere((598.15, 87.15, z0 + 0.875), 0.030, "porcelain_white", segs=16, rings=10)
    # Wall-mounted Oak Billiards Cue Rack w/ 6 Tapered Pool Cues (North wall right of TV!)
    mb_furn.box(597.45, 598.55, 91.32, 91.39, z0 + 0.55, z0 + 0.62, "oak_wood")
    mb_furn.box(597.45, 598.55, 91.32, 91.39, z0 + 1.85, z0 + 1.92, "oak_wood")
    for ci in range(6):
        cx_c = 597.58 + ci * 0.165
        mb_furn.cyl(cx_c, 91.35, z0 + 0.62, z0 + 2.02, 0.015, "mahogany_wood" if ci % 2 == 0 else "oak_wood", 10, r_top=0.008)
    for py in (87.30, 88.30):
        mb_furn.cyl(598.15, py, zc - 0.85, zc - 0.004, 0.012, "brass_metal", 8)
        mb_furn.cyl(598.15, py, zc - 1.02, zc - 0.85, 0.22, "billiards_felt", 16, r_top=0.06)
    # Wall-mounted 65" Mackey Arena TV + Articulated Shaker Media Console + Soundbar + Sofa Facing +Y (AT THE TV!)
    mb_furn.box(595.10, 596.70, 91.32, 91.39, z0 + 1.25, z0 + 2.15, "wrought_iron")
    mb_furn.sign_quad(595.90, 91.31, z0 + 1.29, z0 + 2.11, 1.52, "-Y", "screen_tv_mackey")
    mb_furn.box(595.00, 596.80, 90.85, 91.38, z0 + 0.08, z0 + 0.56, "dark_wood")
    for dx in (595.32, 595.90, 596.48):
        mb_furn.box(dx - 0.25, dx + 0.25, 90.82, 90.86, z0 + 0.14, z0 + 0.50, "mahogany_wood")
        mb_furn.cyl(dx, 90.81, z0 + 0.30, z0 + 0.38, 0.01, "brass_metal", 8)
    mb_furn.box(595.42, 596.38, 90.96, 91.08, z0 + 0.56, z0 + 0.64, "wrought_iron")  # Soundbar
    add_plush_sofa(mb_furn, 595.90, 88.05, z0, length=2.05, yaw=0.0, fab="upholstery_navy", pillow="upholstery_gold")

    # 9. 1F ADA POWDER / GUEST RESTROOM (Articulated Shaker Vanity + Sculpted Toilet + ADA Grab Bar + TP + Towel/Bin!)
    add_recessed_sink_vanity(mb_furn, 598.25, 94.34, z0, width=1.24, facing="-Y", n_sinks=1)
    add_grounded_toilet(mb_furn, 598.40, 91.88, z0, facing="+Y")
    mb_furn.box(597.10, 597.45, 94.52, 94.62, z0 + 1.15, z0 + 1.62, "stainless")
    mb_furn.cyl(597.28, 94.34, z0, z0 + 0.52, 0.16, "stainless", 14)
    add_ceiling_fixture(mb_furn, 598.35, 93.10, zc, "drum")

    # 10. Invisible Native Cycles Ceiling Lights
    for (nm, loc, en, sx, sy) in (
        ("PKT_Light_F1_Foyer", (591.4, 93.4, zc - 0.08), 260, 2.2, 2.6),
        ("PKT_Light_F1_Parlor", (591.6, 85.4, zc - 0.08), 320, 2.8, 3.6),
        ("PKT_Light_F1_ParlorS", (591.8, 81.1, zc - 0.08), 220, 2.2, 2.4),
        ("PKT_Light_F1_Dining", (591.2, 102.3, zc - 0.08), 340, 2.6, 4.4),
        ("PKT_Light_F1_Kitchen", (597.5, 102.3, zc - 0.08), 320, 2.4, 4.0),
        ("PKT_Light_F1_Billiards", (597.3, 88.2, zc - 0.08), 300, 2.6, 3.2),
        ("PKT_Light_F1_Bath", (598.2, 93.1, zc - 0.08), 180, 1.4, 1.6),
    ):
        add_invisible_area_light(col, root, nm, loc, en, sx, sy)

    return [mb_arch.finalize(col, root), mb_furn.finalize(col, root)]
