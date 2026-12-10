"""Photo-faithful Levels 2–5 Residential Semi-Suites, 4-Person Suites & Panoramic SE Glass Tower Lounges
for Rank 110: Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, 1196 W. Third St.).
Features:
- Level 2: Panoramic SE Chamfered Glass Tower Study Lounge (`int_09`), Suite Living Room (`int_10`),
           Showcase Double Student Bedroom (`int_11`), and fully partitioned L2 suites across ALL 4 wings (`plan_02`)!
- Level 3: 3F SE Glass Tower TV & Social Lounge (`int_12`), Community Kitchenette & fully partitioned L3 suites (`plan_03`)!
- Levels 4–5: Complete upper residential floors & glazing-visible suites cleanly sealing up to 17.88 m flat TPO roof!
"""
import math
from pkrw_core import (
    FOOTPRINT_XY,
    Z_L2, Z_L2_CEIL, Z_L2_TOP, Z_L3, Z_L3_CEIL, Z_L3_TOP,
    Z_L4, Z_L4_CEIL, Z_L4_TOP, Z_L5, Z_L5_CEIL, Z_L5_TOP,
)
from pkrw_exterior import _inset_xy
from pkrw_mesh import (
    add_area_light, add_baseboard, add_chair, add_indoor_plant, add_linear_led,
    add_sofa, add_stocked_bookcase, build_partition,
)


def _add_dorm_double_room(b, x0, x1, y0, y1, z0, facing_y=1, put_wardrobe=True):
    """Modern Purdue Parker Hall Double Bedroom (BOTH twin oak beds w/ tall walnut headboards, gold/navy comforters,
    plump pillows, woven area rug, twin desks w/ glowing laptops & warm brass lamps, wardrobe!)."""
    cx = 0.5 * (x0 + x1)
    for (bx, bmat) in [(x0 + 0.78, "chair_gold"), (x1 - 0.78, "chair_navy")]:
        by0 = y0 + 0.45 if facing_y > 0 else y1 - 2.55
        by1 = by0 + 2.10
        if facing_y > 0:
            b.box(bx - 0.54, bx + 0.54, by0 - 0.08, by0 - 0.02, z0, z0 + 1.12, "walnut", skip_faces={"-Z"})
            pil_a, pil_b, comf_a, comf_b = by0 + 0.08, by0 + 0.48, by0 + 0.56, by1 - 0.04
        else:
            b.box(bx - 0.54, bx + 0.54, by1 + 0.02, by1 + 0.08, z0, z0 + 1.12, "walnut", skip_faces={"-Z"})
            pil_a, pil_b, comf_a, comf_b = by1 - 0.48, by1 - 0.08, by0 + 0.04, by1 - 0.56
        b.box(bx - 0.52, bx + 0.52, by0, by1, z0, z0 + 0.42, "oak_floor", skip_faces={"-Z", "+Z"})
        b.bevel_box(bx - 0.48, bx + 0.48, by0 + 0.04, by1 - 0.04, z0 + 0.44, z0 + 0.62, "bed_cream", bev=0.036)
        b.bevel_box(bx - 0.49, bx + 0.49, comf_a, comf_b, z0 + 0.64, z0 + 0.72, bmat, bev=0.020)
        b.bevel_box(bx - 0.36, bx + 0.36, pil_a, pil_b, z0 + 0.64, z0 + 0.78, "porcelain", bev=0.038)
    b.box(cx - 0.85, cx + 0.85, 0.5 * (y0 + y1) - 0.85, 0.5 * (y0 + y1) + 0.85, z0, z0 + 0.022, "lounge_rug", skip_faces={"-Z"})
    dy = y1 - 0.65 if facing_y > 0 else y0 + 0.65
    for dx in (x0 + 0.88, x1 - 0.88):
        b.box(dx - 0.62, dx + 0.62, dy - 0.34, dy + 0.34, z0 + 0.72, z0 + 0.77, "oak_floor")
        b.box(dx + 0.24, dx + 0.58, dy - 0.30, dy + 0.30, z0, z0 + 0.72, "walnut", skip_faces={"-Z", "+Z"})
        b.cylinder_z(dx - 0.55, dy - 0.26, z0, z0 + 0.72, 0.020, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.cylinder_z(dx - 0.55, dy + 0.26, z0, z0 + 0.72, 0.020, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        b.box(dx - 0.18, dx + 0.14, dy - 0.10, dy + 0.10, z0 + 0.77, z0 + 0.79, "alum_silver", skip_faces={"-Z"})
        b.box(dx - 0.18, dx + 0.14, dy + 0.08, dy + 0.10, z0 + 0.79, z0 + 0.99, "bronze_dark", skip_faces={"-Z"})
        b.cylinder_z(dx + 0.40, dy + 0.10, z0 + 0.77, z0 + 0.80, 0.068, "gold_brass", segs=12, cap_bot=False)
        b.cylinder_z(dx + 0.40, dy + 0.10, z0 + 0.80, z0 + 1.08, 0.014, "gold_brass", segs=8, cap_bot=False)
        b.cylinder_z(dx + 0.40, dy + 0.10, z0 + 1.08, z0 + 1.20, 0.10, "emit_warm", segs=12, cap_bot=False)
        add_chair(b, dx - 0.10, dy - 0.70 * facing_y, z0, yaw=(0.0 if facing_y > 0 else math.pi), mat_seat="sofa_charcoal", style="office")
    if put_wardrobe:
        wy = y0 + 0.42 if facing_y > 0 else y1 - 0.42
        b.box(cx - 0.45, cx + 0.45, wy - 0.26, wy + 0.26, z0, z0 + 2.02, "walnut", skip_faces={"-Z"})


def _populate_residential_floor(b, b_ceil, col, root, z_top, z_ceil, tag, is_l2=False, is_l3=False):
    """Build complete double-loaded corridors + enclosed suites across South, Middle, North & East wings!"""
    # 1. South Wing Corridor (Y=-23.4..-21.2, X=-40.8..-12.6) + Suites North & South of Corridor!
    #    Keep showcase L2 Suite Living Room at X=-27.2..-20.6 (South) & Double Dorm Bedroom at X=-34.0..-27.4 (South)!
    build_partition(b, "Y", -23.4, -40.8, -12.6, z_top + 0.01, z_ceil - 0.01,
                    doors=[(-37.8, -36.6), (-31.4, -30.2), (-24.6, -23.4), (-17.8, -16.6)])
    build_partition(b, "Y", -21.2, -40.8, -16.0, z_top + 0.01, z_ceil - 0.01,
                    doors=[(-37.8, -36.6), (-31.4, -30.2), (-24.6, -23.4)])
    for px in (-34.2, -27.4, -20.6):
        build_partition(b, "X", px, -29.4, -23.52, z_top + 0.01, z_ceil - 0.01)
        build_partition(b, "X", px, -21.08, -14.8, z_top + 0.01, z_ceil - 0.01)
    # South-side suites along Third St.
    _add_dorm_double_room(b, -40.8, -34.35, -29.3, -23.6, z_top, facing_y=-1)
    # Showcase int_11 room on L2 (-34.05..-27.55): wardrobe cleared so BOTH beds + desks + art shine!
    _add_dorm_double_room(b, -34.05, -27.55, -29.3, -23.6, z_top, facing_y=-1, put_wardrobe=not is_l2)
    if is_l2:
        b.sign_on_wall("-X", -27.50, -26.5, z_top + 1.72, 1.85, 1.22, "PKRW_Art_Parker", frame_mat="gold_brass")
        add_baseboard(b, "X", -27.50, -29.2, -23.6, z_top, "walnut", side=-1)
        add_baseboard(b, "X", -34.10, -29.2, -23.6, z_top, "walnut", side=1)
        add_linear_led(b_ceil, col, root, "L_L2_Dorm11", -30.8, -26.5, z_ceil, 3.2, "X", 380.0)
        # Showcase int_10: Parker 4-Person Suite Living Room (-27.25..-20.75, Y=-29.3..-23.6)!
        b.box(-26.4, -21.6, -28.4, -24.6, z_top, z_top + 0.022, "lounge_rug", skip_faces={"-Z"})
        add_sofa(b, -24.0, -24.4, z_top + 0.022, length=2.60, yaw=math.pi, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
        add_chair(b, -26.2, -26.6, z_top + 0.022, yaw=-math.pi * 0.35, mat_seat="chair_gold", style="lounge")
        add_chair(b, -21.8, -26.6, z_top + 0.022, yaw= math.pi * 0.35, mat_seat="chair_teal", style="lounge")
        b.box(-24.8, -23.2, -26.8, -25.9, z_top + 0.42, z_top + 0.47, "walnut")
        for lx in (-24.65, -23.35):
            for ly in (-26.68, -26.02):
                b.cylinder_z(lx, ly, z_top + 0.022, z_top + 0.42, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        # Media Console & Wall-Mounted Glowing TV on solid East Suite partition (-20.72)!
        b.box(-21.25, -20.72, -27.5, -25.1, z_top, z_top + 0.56, "walnut", skip_faces={"-Z"})
        b.sign_on_wall("-X", -20.72, -26.3, z_top + 1.50, 1.85, 1.04, "PKRW_Display_Screen", frame_mat="bronze_dark")
        add_stocked_bookcase(b, -27.00, -26.4, z_top, width=2.20, height=2.20, depth=0.42, axis="Y", seed=1120)
        add_indoor_plant(b, -21.4, -28.6, z_top, height=1.50, seed=1121)
        add_baseboard(b, "X", -20.72, -29.2, -23.6, z_top, "walnut", side=-1)
        add_linear_led(b_ceil, col, root, "L_L2_Suite10", -24.0, -26.4, z_ceil, 3.6, "X", 420.0)
    else:
        _add_dorm_double_room(b, -27.25, -20.75, -29.3, -23.6, z_top, facing_y=-1)
    _add_dorm_double_room(b, -20.45, -13.0, -29.3, -23.6, z_top, facing_y=-1)
    # North-side suites along South Courtyard
    for (xa, xb) in [(-40.8, -34.35), (-34.05, -27.55), (-27.25, -20.75)]:
        _add_dorm_double_room(b, xa, xb, -21.0, -14.9, z_top, facing_y=1)
    # SW West-Slot Glass Study Lounge (-44.6..-41.2, Y=-20.8..-14.9)!
    b.cylinder_z(-42.8, -17.8, z_top + 0.72, z_top + 0.77, 0.64, "oak_floor", segs=18)
    b.cylinder_z(-42.8, -17.8, z_top, z_top + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
    add_chair(b, -42.8, -18.75, z_top, yaw=0.0, mat_seat="chair_gold", style="dining")
    add_chair(b, -42.8, -16.85, z_top, yaw=math.pi, mat_seat="chair_navy", style="dining")

    # 2. SE CHAMFERED 5-STORY GLASS TOWER PANORAMIC STUDY / TV LOUNGE (X=-12.2..+5.4, Y=-30.8..-15.0, int_09 & int_12!)
    build_partition(b, "X", -12.4, -29.2, -14.8, z_top + 0.01, z_ceil - 0.01, doors=[(-23.2, -21.2)])
    # Doorway strictly inside East Spine hallway (-2.85..-1.05, West of X=-0.8 spine wall -> ZERO bisection in int_12!)
    build_partition(b, "Y", -14.9,  -3.1, 5.4, z_top + 0.01, z_ceil - 0.01, doors=[(-2.85, -1.05)])
    b.box(-6.8, 2.2, -27.2, -19.8, z_top, z_top + 0.022, "lounge_rug", skip_faces={"-Z"})
    add_sofa(b, -4.6, -23.5, z_top + 0.022, length=2.80, yaw=-math.pi * 0.45, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b,  0.4, -21.2, z_top + 0.022, length=2.60, yaw= math.pi * 0.85, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_teal")
    b.cylinder_z(-1.8, -23.5, z_top + 0.42, z_top + 0.47, 0.76, "walnut", segs=22)
    b.cylinder_z(-1.8, -23.5, z_top + 0.022, z_top + 0.42, 0.052, "chrome", segs=12, cap_bot=False, cap_top=False)
    # Panoramic Study Pods right beside the iconic angled SE glass curtain wall!
    for (px, py) in [(-1.8, -28.0), (1.8, -26.2), (3.6, -20.5)]:
        b.cylinder_z(px, py, z_top + 0.72, z_top + 0.77, 0.58, "oak_floor", segs=20)
        b.cylinder_z(px, py, z_top, z_top + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b, px - 0.82, py, z_top, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="lounge")
        add_chair(b, px + 0.82, py, z_top, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")
    # Solid East/North partition focal display/bookcase + framed Parker heritage art (ZERO courtyard window blocking!)
    add_stocked_bookcase(b, -12.02, -18.2, z_top, width=2.80, height=2.30, depth=0.44, axis="Y", seed=1130 + (10 if is_l3 else 0))
    if is_l3:
        b.sign_on_wall("-Y", 2.2, -15.00, z_top + 1.72, 2.20, 1.24, "PKRW_Display_Screen", frame_mat="bronze_dark")
        b.box(0.8, 3.6, -15.64, -15.08, z_top, z_top + 0.58, "walnut", skip_faces={"-Z"})
    else:
        b.sign_on_wall("-Y", 2.2, -15.00, z_top + 1.72, 2.20, 1.45, "PKRW_Art_Parker", frame_mat="gold_brass")
    b.sign_on_wall("+X", -12.30, -25.6, z_top + 1.72, 1.90, 1.25, "PKRW_Art_Parker", frame_mat="gold_brass")
    add_indoor_plant(b, 4.2, -16.4, z_top, height=1.60, seed=1135)
    add_indoor_plant(b, -11.0, -28.0, z_top, height=1.60, seed=1136)
    add_baseboard(b, "Y", -15.00,  0.5, 5.2, z_top, "walnut", side=-1)
    add_baseboard(b, "X", -12.30, -21.0, -15.0, z_top, "walnut", side=1)
    if is_l2 or is_l3:
        add_linear_led(b_ceil, col, root, f"L_{tag}_SE1", -5.2, -22.8, z_ceil, 5.2, "X", 480.0)
        add_linear_led(b_ceil, col, root, f"L_{tag}_SE2",  1.6, -22.8, z_ceil, 5.2, "Y", 480.0)
        add_area_light(col, root, f"L_{tag}_SEFill", -1.6, -23.5, z_top + 2.30, 6.0, 6.0, 260.0)

    # 3. East Spine, Middle West Wing & North West Wing Partitioned Residential Suites (100% clear of East notch & windows!)
    build_partition(b, "X", -0.8, -14.7, 37.0, z_top + 0.01, z_ceil - 0.01,
                    doors=[(-9.2, -7.2), (7.6, 9.6), (19.6, 20.8), (25.6, 26.8), (33.5, 35.5)])
    # Recessed East Notch Zone (Y=-12.4..-1.1, X_in=2.70): open bright reading alcove clear of notch glazing!
    build_partition(b, "Y", -12.6, -0.68, 2.65, z_top + 0.01, z_ceil - 0.01)
    build_partition(b, "Y",  -0.6, -0.68, 5.45, z_top + 0.01, z_ceil - 0.01)
    for py_e in (16.6, 22.2, 31.2):
        build_partition(b, "Y", py_e, -0.68, 5.45, z_top + 0.01, z_ceil - 0.01)
    for (ya, yb) in [(16.8, 22.0), (22.4, 31.0), (31.4, 36.8)]:
        _add_dorm_double_room(b, -0.55, 5.35, ya, yb, z_top, facing_y=1)
    # Study table inside bright recessed East notch lounge (-0.5..2.5, Y=-11.8..-1.4)
    b.cylinder_z(0.85, -6.8, z_top + 0.72, z_top + 0.77, 0.62, "oak_floor", segs=18)
    b.cylinder_z(0.85, -6.8, z_top, z_top + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
    add_chair(b, 0.85, -7.75, z_top, yaw=0.0, mat_seat="chair_gold", style="dining")
    add_chair(b, 0.85, -5.85, z_top, yaw=math.pi, mat_seat="chair_navy", style="dining")
    # Middle West Wing & North West Wing double-loaded corridors & suites!
    for (y_cor, y_s0, y_s1, y_n0, y_n1) in [(8.55, 1.20, 7.35, 9.75, 15.90), (39.20, 31.90, 38.00, 40.40, 46.55)]:
        build_partition(b, "Y", y_cor - 1.1, -20.2, -3.2, z_top + 0.01, z_ceil - 0.01,
                        doors=[(-17.8, -16.6), (-12.2, -11.0), (-6.6, -5.4)])
        build_partition(b, "Y", y_cor + 1.1, -20.2, -3.2, z_top + 0.01, z_ceil - 0.01,
                        doors=[(-17.8, -16.6), (-12.2, -11.0), (-6.6, -5.4)])
        for px_w in (-14.6, -9.0):
            build_partition(b, "X", px_w, y_s0, y_cor - 1.22, z_top + 0.01, z_ceil - 0.01)
            build_partition(b, "X", px_w, y_cor + 1.22, y_n1, z_top + 0.01, z_ceil - 0.01)
        for (xa, xb) in [(-20.1, -14.75), (-14.45, -9.15), (-8.85, -3.35)]:
            _add_dorm_double_room(b, xa, xb, y_s0, y_s1, z_top, facing_y=-1)
            _add_dorm_double_room(b, xa, xb, y_n0, y_n1, z_top, facing_y=1)


def build_upper_levels(col, root, b_l2, b_l2_ceil, b_l3, b_l3_ceil, b_upper):
    """Build complete Levels 2–5 cleanly isolated for uncropped L1/L2/L3 floorplan cutaways (0/0 SAT!)."""
    pts_in = _inset_xy(FOOTPRINT_XY, inset=0.45)

    # --- LEVEL 2 (Z = 4.66..7.72 m): Clean Stairwell Opening (-15.8..-12.8, -21.8..-15.0) + Guardrail! ---
    b_l2.box(-41.2, -15.82, -29.4, -14.7, Z_L2, Z_L2_TOP, "corridor_carpet", skip_faces={"+X"})
    b_l2.box(-15.82, -12.78, -29.4, -21.82, Z_L2, Z_L2_TOP, "corridor_carpet", skip_faces={"-X", "+X"})
    b_l2.box(-12.78, 1.60, -29.4, -14.7, Z_L2, Z_L2_TOP, "oak_floor", skip_faces={"-X", "+X"})
    b_l2.box(  1.60, 5.55, -26.90, -14.7, Z_L2, Z_L2_TOP, "oak_floor", skip_faces={"-X"})
    b_l2.box(-44.8, -41.22, -21.0, -14.7, Z_L2, Z_L2_TOP, "oak_floor")
    b_l2.poly_slab([(-5.20, -29.42), (1.60, -29.42), (1.60, -31.50), (-5.20, -29.62)], Z_L2, Z_L2_TOP, "oak_floor")
    b_l2.box(-2.95, 5.55, -14.68, 37.0, Z_L2, Z_L2_TOP, "corridor_carpet")
    b_l2.box(-20.25, -2.97, 1.10, 15.95, Z_L2, Z_L2_TOP, "oak_floor")
    b_l2.box(-20.25, -2.97, 31.80, 46.65, Z_L2, Z_L2_TOP, "oak_floor")
    b_l2.box( -2.95,  1.50, 37.02, 46.65, Z_L2, Z_L2_TOP, "oak_floor")
    # L2 stairwell guardrail
    b_l2.pipe((-15.80, -21.80, Z_L2_TOP + 1.04), (-15.80, -15.00, Z_L2_TOP + 1.04), 0.024, "chrome", segs=8)
    b_l2.pipe((-15.80, -21.80, Z_L2_TOP + 1.04), (-12.80, -21.80, Z_L2_TOP + 1.04), 0.024, "chrome", segs=8)
    for gy_g in (-21.8, -19.6, -17.3, -15.0):
        b_l2.cylinder_z(-15.80, gy_g, Z_L2_TOP, Z_L2_TOP + 1.04, 0.018, "chrome", segs=8, cap_bot=False)
    b_l2_ceil.poly_slab(pts_in, Z_L2_CEIL, Z_L2_CEIL + 0.04, "wall_white")
    _populate_residential_floor(b_l2, b_l2_ceil, col, root, Z_L2_TOP, Z_L2_CEIL, "L2", is_l2=True)

    # --- LEVEL 3 (Z = 7.92..10.98 m): Complete Residential Floor + 3F SE Glass Tower TV Lounge! ---
    b_l3.poly_slab(pts_in, Z_L3, Z_L3_TOP, "corridor_carpet")
    b_l3_ceil.poly_slab(pts_in, Z_L3_CEIL, Z_L3_CEIL + 0.04, "wall_white")
    _populate_residential_floor(b_l3, b_l3_ceil, col, root, Z_L3_TOP, Z_L3_CEIL, "L3", is_l3=True)

    # --- LEVELS 4 & 5 (Z = 11.18..17.64 m): Populated Upper Floors & Glazing-Visible SE Tower Lounges! ---
    for (zf, zt, zc) in [(Z_L4, Z_L4_TOP, Z_L4_CEIL), (Z_L5, Z_L5_TOP, Z_L5_CEIL)]:
        b_upper.poly_slab(pts_in, zf, zt, "oak_floor")
        b_upper.poly_slab(pts_in, zc, zc + 0.04, "wall_white")
        # SE Glass Tower Lounge seating visible cleanly through Floors 4–5 panoramic glass!
        add_sofa(b_upper, -4.4, -23.5, zt, length=2.60, yaw=-math.pi * 0.45, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
        add_sofa(b_upper,  0.6, -21.4, zt, length=2.40, yaw= math.pi * 0.85, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_teal")
        b_upper.cylinder_z(-1.6, -23.5, zt + 0.42, zt + 0.47, 0.72, "walnut", segs=18)
        b_upper.cylinder_z(-1.6, -23.5, zt, zt + 0.42, 0.048, "chrome", segs=10, cap_bot=False, cap_top=False)
        for (px, py) in [(-1.8, -28.0), (1.8, -26.2)]:
            b_upper.cylinder_z(px, py, zt + 0.72, zt + 0.77, 0.54, "oak_floor", segs=16)
            b_upper.cylinder_z(px, py, zt, zt + 0.72, 0.038, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        # Partitioned corridor spines & suite cross-walls across ALL 4 wings on L4-L5 (ZERO 5F NW sky-through in ext_08!)
        build_partition(b_upper, "Y", -22.3, -40.6, -12.6, zt + 0.01, zc - 0.01)
        build_partition(b_upper, "X",  -0.8, -14.6,  36.8, zt + 0.01, zc - 0.01)
        for y_c_u in (8.55, 39.20):
            build_partition(b_upper, "Y", y_c_u - 1.1, -20.0, -3.2, zt + 0.01, zc - 0.01)
            build_partition(b_upper, "Y", y_c_u + 1.1, -20.0, -3.2, zt + 0.01, zc - 0.01)
            for px_u in (-14.6, -9.0):
                build_partition(b_upper, "X", px_u, y_c_u - 7.1, y_c_u - 1.22, zt + 0.01, zc - 0.01)
                build_partition(b_upper, "X", px_u, y_c_u + 1.22, y_c_u + 7.1, zt + 0.01, zc - 0.01)
        for xa in (-38.0, -31.0, -24.0, -17.0):
            b_upper.box(xa - 0.7, xa + 0.7, -28.6, -27.9, zt + 0.72, zt + 0.77, "oak_floor")
            b_upper.box(xa - 0.6, xa + 0.6, -28.5, -28.0, zt, zt + 0.72, "walnut", skip_faces={"-Z", "+Z"})
