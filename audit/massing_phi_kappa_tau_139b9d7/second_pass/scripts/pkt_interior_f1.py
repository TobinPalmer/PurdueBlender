"""Level 1 Interior (Grand Foyer, Fireplace Parlor, Dining, Commercial Kitchen, Billiards Rec, 1F ADA Bath)."""
import math
from pkt_core import (
    MeshBuilder, add_invisible_area_light, add_chair, add_plush_sofa,
    add_recessed_sink_vanity, add_grounded_toilet,
    X_W, X_E, X_SE, Y_S, Y_STEP, Y_N, Y_MID, Z_F1, Z_F2, WALL_T,
)
from pkt_exterior import (
    WEST_WINS, EAST_MAIN_WINS, SOUTH_WINS, NORTH_WINS, SE_RET_WINS,
    PAV_BAYS, EAST_PROJ_BAYS, X_PAV, X_EBAY, _punched_wall_x, _punched_wall_y,
)


def _add_chandelier(mb, cx, cy, z_ceil):
    mb.cyl(cx, cy, z_ceil - 0.38, z_ceil, 0.018, "brass_metal", 10)
    mb.cyl(cx, cy, z_ceil - 0.04, z_ceil, 0.09, "brass_metal", 14)
    for k in range(4):
        a = k * math.pi * 0.5 + 0.4
        px, py = cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a)
        mb.cyl_axis((cx, cy, z_ceil - 0.36), (px, py, z_ceil - 0.32), 0.01, 0.01, "brass_metal", 8)
        mb.sphere((px, py, z_ceil - 0.24), 0.068, "warm_led", segs=12, rings=8)


def _add_bookshelf(mb, cx, cy, z0, facing="-X", w=1.05):
    """Open-front stocked oak bookcase with visible shelves & colorful varied-height books!"""
    yaw = {"-X": 0.0, "+X": math.pi, "-Y": -math.pi * 0.5, "+Y": math.pi * 0.5}[facing]
    c_cos, c_sin = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return (cx + lx * c_cos - ly * c_sin, cy + lx * c_sin + ly * c_cos, z0 + lz)
    # Back panel (+X local), left/right side panels, top & base plinth (OPEN front at -X local!)
    mb.obox(pt(0.15, 0.0, 1.02), (0.03, w, 2.04), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, -w * 0.5 + 0.02, 1.02), (0.34, 0.04, 2.04), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, w * 0.5 - 0.02, 1.02), (0.34, 0.04, 2.04), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, 0.0, 2.02), (0.35, w, 0.04), "oak_wood", rot_z=yaw)
    mb.obox(pt(0.0, 0.0, 0.05), (0.34, w, 0.10), "oak_wood", rot_z=yaw)
    book_mats = ("book_red", "book_blue", "book_green", "book_gold", "upholstery_crimson", "upholstery_navy")
    for si, sz in enumerate((0.42, 0.82, 1.22, 1.62)):
        mb.obox(pt(0.0, 0.0, sz), (0.32, w - 0.06, 0.03), "oak_wood", rot_z=yaw)
        for bi in range(9):
            off = -w * 0.39 + bi * (w * 0.78 / 8.0)
            bh = 0.22 + 0.06 * ((bi * 3 + si) % 3)
            mb.obox(pt(0.02, off, sz + 0.015 + bh * 0.5), (0.21, 0.055, bh), book_mats[(bi + si * 2) % 6], rot_z=yaw)


def build_interior_f1(col, root, mats):
    mb_arch = MeshBuilder("PKT_Int_F1_Arch", mats)
    mb_furn = MeshBuilder("PKT_Int_F1_Furn", mats)
    z0, zc = Z_F1, Z_F2 - 0.14  # Floor 1.30, ceiling 4.16 (2.86 m clear!)

    # 1. Room-Specific Floors (Oak planks social rooms, quarry tile Kitchen, 12" ceramic tile 1F Bath!)
    mb_arch.box(X_W + WALL_T, 594.72, Y_S + WALL_T, Y_N - WALL_T, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + 0.10, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, X_E - WALL_T, Y_STEP + WALL_T, 91.50, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(594.72, 596.32, 91.50, 96.85, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(596.32, X_E - WALL_T, 94.72, 96.85, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    mb_arch.box(596.32, X_E - WALL_T, 91.50, 94.72, z0 - 0.04, z0, "ceramic_floor", uv_scale=0.75)  # 1F ADA Bath
    mb_arch.box(594.72, X_E - WALL_T, 96.85, Y_N - WALL_T, z0 - 0.04, z0, "kitchen_tile", uv_scale=0.75)  # Kitchen
    # Floor extensions into West pavilions & East bays
    for (py0, py1, _) in PAV_BAYS:
        mb_arch.box(X_PAV + WALL_T, X_W + WALL_T + 0.02, py0 + WALL_T, py1 - WALL_T, z0 - 0.04, z0, "oak_floor", uv_scale=0.6)
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        fmat = "kitchen_tile" if ey0 > 96.0 else "oak_floor"
        mb_arch.box(X_E - WALL_T - 0.02, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z0 - 0.04, z0, fmat, uv_scale=0.6)

    # Ceiling & 2F Structural Floor Slab (strictly ends at Z_F2 - 0.04 — ZERO coplanar Z-fighting w/ 2F carpet!)
    _punched_wall_y(mb_arch, Y_S + WALL_T, Y_STEP + WALL_T, X_W + WALL_T, X_SE - WALL_T, zc, Z_F2 - 0.04, [], "ceiling_white")
    # Split main ceiling around stairwell
    for (xa, xb, ya, yb) in (
        (X_W + WALL_T, 593.55, Y_STEP, Y_N - WALL_T),
        (593.55, X_E - WALL_T, Y_STEP, 94.78),
        (596.10, X_E - WALL_T, 94.78, 96.78),
        (593.55, X_E - WALL_T, 96.78, Y_N - WALL_T),
    ):
        mb_arch.box(xa, xb, ya, yb, zc, Z_F2 - 0.04, "ceiling_white")

    # 2. Interior Wall Liners (ZERO raw exterior brick/clapboard indoors! Exact punched window openings!)
    w_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in WEST_WINS if oz0 < Z_F2]
    w_ops.append((Y_MID - 0.60, Y_MID + 0.60, z0, z0 + 2.25))
    for (py0, py1, _) in PAV_BAYS:
        w_ops.append((py0, py1, z0, zc))
    _punched_wall_x(mb_arch, X_W + WALL_T, X_W + WALL_T + 0.04, Y_S + WALL_T, Y_N - WALL_T, z0, zc, w_ops, "plaster_warm")
    for (py0, py1, pmid) in PAV_BAYS:
        _punched_wall_x(mb_arch, X_PAV + WALL_T, X_PAV + WALL_T + 0.04, py0 + WALL_T, py1 - WALL_T, z0, zc, [(pmid - 0.90, pmid + 0.90, z0 + 0.72, z0 + 2.38)], "plaster_warm")
        mb_arch.box(X_PAV + WALL_T, X_W + WALL_T + 0.04, py0 + WALL_T, py0 + WALL_T + 0.04, z0, zc, "plaster_warm")
        mb_arch.box(X_PAV + WALL_T, X_W + WALL_T + 0.04, py1 - WALL_T - 0.04, py1 - WALL_T, z0, zc, "plaster_warm")

    s_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in SOUTH_WINS if oz0 < Z_F2]
    _punched_wall_y(mb_arch, Y_S + WALL_T, Y_S + WALL_T + 0.04, X_W + WALL_T, X_SE - WALL_T, z0, zc, s_ops, "plaster_warm")
    n_ops = [(cx - w * 0.5, cx + w * 0.5, oz0, oz1) for (cx, w, oz0, oz1, _, _) in NORTH_WINS if oz0 < Z_F2]
    _punched_wall_y(mb_arch, Y_N - WALL_T - 0.04, Y_N - WALL_T, X_W + WALL_T, 594.72, z0, zc, n_ops, "plaster_warm")
    _punched_wall_y(mb_arch, Y_N - WALL_T - 0.04, Y_N - WALL_T, 594.72, X_E - WALL_T, z0, zc, n_ops, "subway_tile", uv_scale=0.8)
    # East wall liners (plaster in Rec/Stairs, 4-wall subway tile in 1F ADA Bath & Kitchen!)
    e_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in EAST_MAIN_WINS if oz0 < Z_F2]
    e_ops.append((95.30, 96.30, z0, z0 + 2.18))
    for (ey0, ey1, _) in EAST_PROJ_BAYS:
        e_ops.append((ey0, ey1, z0, zc))
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T, Y_STEP + WALL_T, 91.50, z0, zc, e_ops, "plaster_warm")
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T, 91.50, 94.72, z0, zc, e_ops, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T, 94.72, 96.85, z0, zc, e_ops, "plaster_warm")
    _punched_wall_x(mb_arch, X_E - WALL_T - 0.04, X_E - WALL_T, 96.85, Y_N - WALL_T, z0, zc, e_ops, "subway_tile", uv_scale=0.8)
    for (ey0, ey1, emid) in EAST_PROJ_BAYS:
        lm = "subway_tile" if ey0 > 96.0 else "plaster_warm"
        _punched_wall_x(mb_arch, X_EBAY - WALL_T - 0.04, X_EBAY - WALL_T, ey0 + WALL_T, ey1 - WALL_T, z0, zc, [(emid - 0.625, emid + 0.625, z0 + 0.85, z0 + 2.30)], lm, uv_scale=0.8)
        mb_arch.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T, ey0, ey0 + WALL_T + 0.04, z0, zc, lm)
        mb_arch.box(X_E - WALL_T - 0.04, X_EBAY - WALL_T, ey1 - WALL_T - 0.04, ey1, z0, zc, lm)
    se_ops = [(cy - w * 0.5, cy + w * 0.5, oz0, oz1) for (cy, w, oz0, oz1, _, _) in SE_RET_WINS if oz0 < Z_F2]
    _punched_wall_x(mb_arch, X_SE - WALL_T - 0.04, X_SE - WALL_T, Y_S + WALL_T, Y_STEP + WALL_T, z0, zc, se_ops, "plaster_warm")
    mb_arch.box(X_SE - WALL_T, X_E - WALL_T, Y_STEP + WALL_T, Y_STEP + WALL_T + 0.04, z0, zc, "plaster_warm")

    # 3. Interior Partitions (strictly between windows, with wide cased openings!)
    # Foyer / Parlor partition at Y = 90.05 (wide archway X in [589.6, 591.6])
    _punched_wall_y(mb_arch, 89.99, 90.11, X_W + WALL_T + 0.04, 594.25, z0, zc, [(589.60, 591.60, z0, z0 + 2.35)], "plaster_warm")
    # Foyer / Dining + Kitchen partition at Y = 96.85 (archway to Dining X in [589.6, 591.6], door to Kitchen X in [596.6, 597.6])
    _punched_wall_y(mb_arch, 96.79, 96.91, X_W + WALL_T + 0.04, 594.72, z0, zc, [(589.60, 591.60, z0, z0 + 2.35)], "plaster_warm")
    _punched_wall_y(mb_arch, 96.79, 96.91, 594.72, X_E - WALL_T - 0.04, z0, zc, [(596.60, 597.60, z0, z0 + 2.18)], "subway_tile", uv_scale=0.8)
    # Dining / Kitchen divider at X = 594.72 (pass-through & service door Y in [98.2, 99.4])
    _punched_wall_x(mb_arch, 594.66, 594.78, 96.91, Y_N - WALL_T - 0.04, z0, zc, [(98.20, 99.40, z0, z0 + 2.18)], "plaster_warm")
    _punched_wall_x(mb_arch, 594.78, 594.82, 96.91, Y_N - WALL_T - 0.04, z0, zc, [(98.20, 99.40, z0, z0 + 2.18)], "subway_tile", uv_scale=0.8)
    # Parlor / Billiards divider at X = 594.22 (Y in [84.73, 90.05], doorway Y in [88.4, 89.6])
    _punched_wall_x(mb_arch, 594.16, 594.28, Y_STEP + WALL_T, 90.00, z0, zc, [(88.40, 89.60, z0, z0 + 2.25)], "plaster_warm")
    # Foyer East feature wall (X = 594.22, Y in [90.11, 94.68], doorway to Rec/Bath hall Y in [93.4, 94.5])
    _punched_wall_x(mb_arch, 594.16, 594.28, 90.11, 94.72, z0, zc, [(93.45, 94.55, z0, z0 + 2.25)], "plaster_warm")
    # 1F ADA Bath enclosure (X in [596.32, X_E], Y in [91.50, 94.72], 4-wall subway tile inside!)
    mb_arch.box(594.28, X_E - WALL_T - 0.04, 91.42, 91.52, z0, zc, "plaster_warm")
    mb_arch.box(596.32, X_E - WALL_T - 0.04, 91.52, 91.56, z0, zc, "subway_tile", uv_scale=0.8)
    mb_arch.box(596.32, X_E - WALL_T - 0.04, 94.68, 94.76, z0, zc, "plaster_warm")
    mb_arch.box(596.32, X_E - WALL_T - 0.04, 94.64, 94.68, z0, zc, "subway_tile", uv_scale=0.8)
    _punched_wall_x(mb_arch, 596.26, 596.36, 91.52, 94.68, z0, zc, [(92.65, 93.55, z0, z0 + 2.15)], "plaster_warm")
    _punched_wall_x(mb_arch, 596.36, 596.40, 91.52, 94.68, z0, zc, [(92.65, 93.55, z0, z0 + 2.15)], "subway_tile", uv_scale=0.8)
    # Framed mahogany restroom privacy door (slightly ajar so bathroom interior is inviting!)
    mb_furn.obox((596.52, 92.82, z0 + 1.07), (0.045, 0.88, 2.14), "mahogany_wood", rot_z=0.55)

    # 4. GRAND ENTRY FOYER & OAK STAIRCASE
    mb_furn.box(588.90, 593.60, 92.45, 94.45, z0, z0 + 0.015, "rug_persian")
    mb_furn.sign_quad(594.14, 92.45, z0 + 1.48, z0 + 2.34, 1.54, "-X", "sign_crest_foyer")
    mb_furn.box(594.145, 594.16, 91.64, 93.26, z0 + 1.44, z0 + 2.38, "mahogany_wood")
    mb_furn.sign_quad(594.14, 90.85, z0 + 1.38, z0 + 2.28, 1.20, "-X", "sign_composites")
    mb_furn.box(594.145, 594.16, 90.22, 91.48, z0 + 1.34, z0 + 2.32, "mahogany_wood")
    mb_furn.sign_quad(592.75, 90.14, z0 + 1.35, z0 + 2.25, 1.40, "+Y", "sign_flag_banner")
    # Foyer console table + brass trophy + chandelier
    mb_furn.box(593.52, 594.10, 91.85, 93.05, z0 + 0.78, z0 + 0.84, "mahogany_wood")
    for lx in (593.58, 594.04):
        for ly in (91.92, 92.98):
            mb_furn.cyl(lx, ly, z0, z0 + 0.78, 0.025, "mahogany_wood", 8)
    mb_furn.cyl(593.80, 92.45, z0 + 0.84, z0 + 1.12, 0.06, "brass_metal", 14, r_top=0.10)
    _add_chandelier(mb_furn, 591.35, 93.45, zc)
    # Grand Oak Staircase ascending East from X = 591.70 to X = 595.70 (Y in [95.05, 96.65])
    n_steps = 15
    for s in range(n_steps):
        sx0 = 591.75 + s * 0.255
        sz = z0 + (s + 1) * ((Z_F2 - Z_F1) / n_steps)
        mb_arch.box(sx0, sx0 + 0.27, 95.05, 96.65, sz - 0.18, sz, "oak_wood")
    mb_furn.cyl_axis((591.75, 95.08, z0 + 0.94), (595.65, 95.08, Z_F2 + 0.94), 0.032, 0.032, "mahogany_wood", 10)
    for s in range(0, n_steps, 2):
        bx = 591.85 + s * 0.255
        bz = z0 + (s + 1) * ((Z_F2 - Z_F1) / n_steps)
        mb_furn.cyl(bx, 95.08, bz, bz + 0.90, 0.015, "oak_wood", 8)
    mb_furn.box(591.68, 591.82, 95.00, 95.14, z0, z0 + 1.05, "mahogany_wood")

    # 5. FORMAL LIVING / FIREPLACE PARLOR (SW Wing)
    # Coursed Limestone Ashlar Hearth on X = 594.16 (Y in [85.30, 87.50], facing -X!)
    mb_furn.box(593.55, 594.16, 85.35, 87.45, z0, z0 + 0.14, "limestone_hearth")
    mb_furn.box(593.62, 594.16, 85.45, 85.95, z0 + 0.14, zc, "limestone_hearth")
    mb_furn.box(593.62, 594.16, 86.85, 87.35, z0 + 0.14, zc, "limestone_hearth")
    mb_furn.box(593.62, 594.16, 85.95, 86.85, z0 + 1.02, zc, "limestone_hearth")
    mb_furn.box(594.04, 594.16, 85.95, 86.85, z0 + 0.14, z0 + 1.02, "firebox_dark")
    # Oak mantle shelf + brass candlesticks + framed '416 N CHAUNCEY AVE' architectural art!
    mb_furn.box(593.42, 594.16, 85.35, 87.45, z0 + 1.18, z0 + 1.28, "oak_wood")
    mb_furn.sign_quad(593.60, 86.40, z0 + 1.42, z0 + 2.46, 0.78, "-X", "art_purdue")
    mb_furn.box(593.605, 593.62, 85.98, 86.82, z0 + 1.38, z0 + 2.50, "mahogany_wood")
    # Wrought-iron grate + 4 charred oak cylindrical logs + glowing embers!
    mb_furn.box(593.78, 594.00, 86.10, 86.70, z0 + 0.16, z0 + 0.24, "fireplace_glow")
    for ly, lz, ang in ((86.24, 0.28, 0.15), (86.42, 0.28, -0.10), (86.56, 0.27, 0.20), (86.38, 0.38, 0.35)):
        mb_furn.cyl_axis((593.86, ly - 0.18, z0 + lz), (593.92, ly + 0.18, z0 + lz + 0.04 * ang), 0.045, 0.042, "charred_log", 10)
    # Framed open wrought-iron firescreen (thin bars so roaring embers & charred logs glow right through!)
    mb_furn.box(593.64, 593.67, 85.98, 86.82, z0 + 0.14, z0 + 0.18, "wrought_iron")
    mb_furn.box(593.64, 593.67, 85.98, 86.82, z0 + 0.84, z0 + 0.88, "wrought_iron")
    for bi in range(11):
        fy = 86.00 + bi * 0.08
        mb_furn.cyl(593.655, fy, z0 + 0.18, z0 + 0.84, 0.007, "wrought_iron", 6)
    # Flanking stocked oak bookshelves
    _add_bookshelf(mb_furn, 593.95, 88.05, z0, facing="-X", w=0.95)
    _add_bookshelf(mb_furn, 595.62, 83.75, z0, facing="-X", w=1.05)
    # Parlor Persian rug + 2 plush rolled-arm sofas + legged oak coffee table
    mb_furn.box(589.65, 593.10, 83.60, 88.60, z0, z0 + 0.015, "rug_persian")
    add_plush_sofa(mb_furn, 590.55, 86.40, z0, length=2.20, yaw=-math.pi * 0.5, fab="upholstery_crimson", pillow="upholstery_gold")
    add_plush_sofa(mb_furn, 591.75, 84.05, z0, length=2.05, yaw=0.0, fab="upholstery_navy", pillow="upholstery_gold")
    mb_furn.box(591.50, 592.55, 85.75, 87.05, z0 + 0.42, z0 + 0.47, "oak_wood")
    for lx in (591.56, 592.49):
        for ly in (85.82, 86.98):
            mb_furn.cyl(lx, ly, z0, z0 + 0.42, 0.025, "oak_wood", 8)
    # Upright Mahogany Piano + Black Sharp Keys + Brass Pedals + Bench + 'HAIL PURDUE!' sheet music!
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

    # 6. BROTHERHOOD DINING HALL (NW Wing)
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
    # Dining Buffet Sideboard (paneled cabinet doors, brass pulls & stainless chafing dishes!) + Composite Portrait
    mb_furn.box(594.08, 594.62, 101.20, 103.40, z0, z0 + 0.88, "oak_wood")
    for dy in (101.48, 102.02, 102.58, 103.12):
        mb_furn.box(594.05, 594.09, dy - 0.22, dy + 0.22, z0 + 0.12, z0 + 0.76, "mahogany_wood")
        mb_furn.cyl(594.03, dy, z0 + 0.46, z0 + 0.56, 0.012, "brass_metal", 8)
    for cy in (101.85, 102.75):
        mb_furn.box(594.18, 594.52, cy - 0.24, cy + 0.24, z0 + 0.88, z0 + 1.02, "stainless")
    mb_furn.sign_quad(594.64, 102.30, z0 + 1.35, z0 + 2.25, 1.25, "-X", "sign_composites")

    # 7. COMMERCIAL CHAPTER KITCHEN (NE Wing)
    # 6-Burner Stainless Range + Cast-Iron Grates + Oven Handles + Knobs + Sloped Stainless Exhaust Hood!
    mb_furn.box(594.88, 595.72, 100.60, 103.40, z0, z0 + 0.88, "stainless")
    mb_furn.box(594.90, 595.88, 100.45, 103.55, z0 + 2.02, z0 + 2.60, "stainless")
    for by in (100.98, 101.65, 102.35, 103.02):
        mb_furn.box(595.02, 595.62, by - 0.24, by + 0.24, z0 + 0.88, z0 + 0.91, "wrought_iron")
        mb_furn.cyl(595.32, by, z0 + 0.91, z0 + 1.14, 0.14, "stainless", 14)
        mb_furn.cyl_axis((595.72, by, z0 + 0.78), (595.78, by, z0 + 0.78), 0.026, 0.022, "wrought_iron", 12)
    for oy in (101.30, 102.70):
        mb_furn.box(595.71, 595.75, oy - 0.56, oy + 0.56, z0 + 0.16, z0 + 0.68, "galv_metal")
        mb_furn.cyl_axis((595.80, oy - 0.42, z0 + 0.62), (595.80, oy + 0.42, z0 + 0.62), 0.016, 0.016, "chrome_metal", 10)
    # Dual Commercial Stainless Fridge & Freezer (Y = 104.0..106.2)
    mb_furn.box(594.88, 595.76, 104.00, 106.20, z0, z0 + 2.12, "stainless")
    mb_furn.box(595.75, 595.78, 105.08, 105.12, z0 + 0.08, z0 + 2.08, "wrought_iron")
    mb_furn.box(595.76, 595.81, 104.88, 104.96, z0 + 0.90, z0 + 1.55, "chrome_metal")
    mb_furn.box(595.76, 595.81, 105.24, 105.32, z0 + 0.90, z0 + 1.55, "chrome_metal")
    # Center Stainless Prep Island + Lower Shelf + Mixing Bowls
    mb_furn.box(597.20, 598.40, 100.60, 104.20, z0 + 0.84, z0 + 0.90, "stainless")
    mb_furn.box(597.28, 598.32, 100.70, 104.10, z0 + 0.24, z0 + 0.28, "stainless")
    for lx in (597.28, 598.32):
        for ly in (100.70, 104.10):
            mb_furn.cyl(lx, ly, z0, z0 + 0.84, 0.025, "stainless", 10)
    mb_furn.box(597.45, 598.15, 101.60, 102.50, z0 + 0.90, z0 + 0.95, "oak_wood")
    mb_furn.cyl(597.80, 103.20, z0 + 0.90, z0 + 1.06, 0.12, "stainless", 16, r_top=0.17)

    # 8. BILLIARDS & REC LOUNGE (East-South Wing, X in [594.3, 600.25], Y in [85.05, 91.40])
    # Regulation Green-Felt Billiards Table (X = 598.15, Y = 87.80) w/ raised oak rails & 6 pockets!
    bx0, bx1, by0, by1 = 597.40, 598.90, 86.50, 89.10
    mb_furn.box(bx0, bx1, by0, by1, z0 + 0.72, z0 + 0.82, "oak_wood")
    mb_furn.box(bx0 + 0.10, bx1 - 0.10, by0 + 0.10, by1 - 0.10, z0 + 0.82, z0 + 0.845, "billiards_felt")
    for (rx0, rx1, ry0, ry1) in ((bx0, bx0 + 0.09, by0, by1), (bx1 - 0.09, bx1, by0, by1), (bx0, bx1, by0, by0 + 0.09), (bx0, bx1, by1 - 0.09, by1)):
        mb_furn.box(rx0, rx1, ry0, ry1, z0 + 0.82, z0 + 0.875, "oak_wood")
    for px in (bx0 + 0.08, bx1 - 0.08):
        for py in (by0 + 0.08, 0.5 * (by0 + by1), by1 - 0.08):
            mb_furn.cyl(px, py, z0 + 0.83, z0 + 0.88, 0.055, "wrought_iron", 12)
    for lx in (bx0 + 0.14, bx1 - 0.14):
        for ly in (by0 + 0.16, by1 - 0.16):
            mb_furn.cyl(lx, ly, z0, z0 + 0.72, 0.055, "oak_wood", 12)
    # 16-segment spherical billiard balls racked in triangle + cue ball!
    b_mats = ("ball_red", "ball_yellow", "ball_black", "ball_red", "ball_yellow", "ball_red", "ball_yellow", "ball_red", "ball_yellow", "ball_red")
    k = 0
    for row in range(4):
        for col_i in range(row + 1):
            mb_furn.sphere((598.15 + (col_i - row * 0.5) * 0.068, 88.25 + row * 0.060, z0 + 0.875), 0.030, b_mats[k], segs=16, rings=10)
            k += 1
    mb_furn.sphere((598.15, 87.15, z0 + 0.875), 0.030, "porcelain_white", segs=16, rings=10)
    # Green-shaded billiards pendant lamp
    for py in (87.30, 88.30):
        mb_furn.cyl(598.15, py, zc - 0.85, zc, 0.012, "brass_metal", 8)
        mb_furn.cyl(598.15, py, zc - 1.02, zc - 0.85, 0.22, "billiards_felt", 16, r_top=0.06)
    # Wall-mounted 65" Smart TV ('PURDUE 84 - IU 66' Mackey Arena!) + Media Console + Navy Rec Sofa!
    mb_furn.box(595.10, 596.70, 91.32, 91.40, z0 + 1.25, z0 + 2.15, "wrought_iron")
    mb_furn.sign_quad(595.90, 91.31, z0 + 1.29, z0 + 2.11, 1.52, "-Y", "screen_tv_mackey")
    mb_furn.box(595.00, 596.80, 90.85, 91.38, z0, z0 + 0.56, "dark_wood")
    add_plush_sofa(mb_furn, 595.90, 88.25, z0, length=2.05, yaw=math.pi, fab="upholstery_navy", pillow="upholstery_gold")

    # 9. 1F ADA POWDER / GUEST RESTROOM (East-Center, 4-wall subway tile + 12" ceramic floor!)
    add_recessed_sink_vanity(mb_furn, 598.25, 94.34, z0, width=1.24, facing="-Y", n_sinks=1)
    add_grounded_toilet(mb_furn, 598.40, 91.88, z0, facing="+Y")
    # Stainless towel dispenser & trash bin
    mb_furn.box(597.10, 597.45, 94.52, 94.62, z0 + 1.15, z0 + 1.62, "stainless")
    mb_furn.cyl(597.28, 94.34, z0, z0 + 0.52, 0.16, "stainless", 14)

    # 10. Invisible Native Cycles Ceiling Lights (100% visible_camera=False, warm inviting lighting!)
    for (nm, loc, en, sx, sy) in (
        ("PKT_Light_F1_Foyer", (591.4, 93.4, zc - 0.08), 260, 2.2, 2.6),
        ("PKT_Light_F1_Parlor", (591.6, 85.4, zc - 0.08), 320, 2.8, 3.6),
        ("PKT_Light_F1_Dining", (591.2, 102.3, zc - 0.08), 340, 2.6, 4.4),
        ("PKT_Light_F1_Kitchen", (597.5, 102.3, zc - 0.08), 320, 2.4, 4.0),
        ("PKT_Light_F1_Billiards", (597.3, 88.2, zc - 0.08), 300, 2.6, 3.2),
        ("PKT_Light_F1_Bath", (598.2, 93.1, zc - 0.08), 180, 1.4, 1.6),
    ):
        add_invisible_area_light(col, root, nm, loc, en, sx, sy)

    return [mb_arch.finalize(col, root), mb_furn.finalize(col, root)]
