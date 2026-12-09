"""Upper Floors F2–F5 slabs, Showcase Suite 204 (Articulated Shaker Kitchen/Living, Bedroom, En-Suite Bath), 5-Story NE Glass Study Column & Complete F2 Plan w/ 4 Vertical Cores."""
import math
from w3_config import FOOTPRINT_CCW, FLOOR_Z, WALL_T, inset_ring_ccw, add_invisible_area_light
from w3_furniture import (
    add_barrel_chair, add_curved_chair, add_fluted_table_set, add_black_dome_pendant,
    add_toilet_and_grab_bars, add_double_vanity, add_bunk_bed_and_desk, add_table_props,
)
from w3_interior_f1 import _add_vertical_core


def _add_part(b, x0, x1, y0, y1, z0, z1, mat="Drywall"):
    b.box_xy(x0, x1, y0, y1, z0 + 0.014, z0 + 0.106, "CharcoalWall")
    b.box_xy(x0, x1, y0, y1, z0 + 0.114, z1 - 0.010, mat)


def _add_shaker_run_xface(b, x_face, y0, y1, z0, z1, n_cols, mat_panel, is_lower=True):
    """Articulated 3D Shaker cabinet doors/drawers + matte-black bar pulls facing +X (zero flat blank boxes!)."""
    span = y1 - y0
    cw = span / n_cols
    for k in range(n_cols):
        ya = y0 + k * cw + 0.014
        yb = y0 + (k + 1) * cw - 0.014
        yc = 0.5 * (ya + yb)
        if is_lower:
            # Top drawer front + lower Shaker door panel w/ matte-black horizontal/vertical bar pulls!
            b.box_xy(x_face + 0.008, x_face + 0.028, ya, yb, z1 - 0.21, z1 - 0.03, mat_panel)
            b.box_xy(x_face + 0.036, x_face + 0.056, yc - 0.09, yc + 0.09, z1 - 0.13, z1 - 0.11, "BoothBlack")
            b.box_xy(x_face + 0.008, x_face + 0.028, ya, yb, z0 + 0.10, z1 - 0.23, mat_panel)
            # Subtle Shaker center recess outline via slim raised border rails
            py = ya + 0.06 if (k % 2 == 1) else yb - 0.06
            b.box_xy(x_face + 0.036, x_face + 0.056, py - 0.010, py + 0.010, z1 - 0.42, z1 - 0.26, "BoothBlack")
        else:
            # Full-height White Shaker upper cabinet door + matte-black vertical pull near bottom edge!
            b.box_xy(x_face + 0.008, x_face + 0.028, ya, yb, z0 + 0.02, z1 - 0.02, mat_panel)
            py = ya + 0.06 if (k % 2 == 1) else yb - 0.06
            b.box_xy(x_face + 0.036, x_face + 0.056, py - 0.010, py + 0.010, z0 + 0.08, z0 + 0.24, "BoothBlack")


def _build_showcase_suite_204(b_arch, b_furn, coll):
    """Floor 2 Showcase Apartment Suite 204 matching dpd_int_unit_kitchen.jpg & dpd_int_unit_beds.jpg 1-to-1!"""
    z0 = FLOOR_Z[1]   # 4.20 m
    zc = 7.36
    b_arch.box_xy(-1337.4, -1321.6, -63.4, -50.8, z0 + 0.008, z0 + 0.016, "ParquetOak")
    z0 = z0 + 0.018

    # Suite boundary partitions + Bedroom/Bath dividers
    _add_part(b_arch, -1337.55, -1337.40, -63.4, -50.8, z0, zc)
    _add_part(b_arch, -1321.65, -1321.50, -63.4, -50.8, z0, zc)
    _add_part(b_arch, -1330.35, -1330.20, -63.4, -56.01, z0, zc)
    _add_part(b_arch, -1330.35, -1330.20, -54.79, -50.8, z0, zc)
    b_arch.box_xy(-1330.35, -1330.20, -56.00, -54.80, z0 + 2.25, zc - 0.010, "Drywall")
    _add_part(b_arch, -1337.38, -1332.81, -57.75, -57.60, z0, zc)
    _add_part(b_arch, -1331.59, -1330.37, -57.75, -57.60, z0, zc)
    b_arch.box_xy(-1332.80, -1331.60, -57.75, -57.60, z0 + 2.25, zc - 0.010, "Drywall")

    # --- 1. ARTICULATED TWO-TONE APARTMENT KITCHEN (`dpd_int_unit_kitchen.jpg`) ---
    # Weathered-oak lower base cabinets w/ recessed toe-kick & 3D Shaker doors/drawers + matte-black pulls!
    b_furn.box_xy(-1330.15, -1329.48, -62.4, -60.15, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    _add_shaker_run_xface(b_furn, -1329.48, -62.38, -60.17, z0 + 0.010, z0 + 0.86, 4, "OakWeathered", is_lower=True)
    b_furn.box_xy(-1330.15, -1329.48, -59.21, -56.5, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    _add_shaker_run_xface(b_furn, -1329.48, -59.19, -57.36, z0 + 0.010, z0 + 0.86, 3, "OakWeathered", is_lower=True)
    # Crisp White Shaker upper wall cabinets w/ articulated 3D doors & matte-black vertical pulls!
    b_furn.box_xy(-1330.15, -1329.75, -62.4, -60.15, z0 + 1.48, z0 + 2.38, "WhiteShaker")
    _add_shaker_run_xface(b_furn, -1329.75, -62.38, -60.17, z0 + 1.48, z0 + 2.38, 4, "WhiteShaker", is_lower=False)
    b_furn.box_xy(-1330.15, -1329.75, -59.21, -56.5, z0 + 1.48, z0 + 2.38, "WhiteShaker")
    _add_shaker_run_xface(b_furn, -1329.75, -59.19, -56.52, z0 + 1.48, z0 + 2.38, 4, "WhiteShaker", is_lower=False)
    b_furn.box_xy(-1330.15, -1329.75, -60.12, -59.24, z0 + 1.94, z0 + 2.38, "WhiteShaker")
    _add_shaker_run_xface(b_furn, -1329.75, -60.10, -59.26, z0 + 1.94, z0 + 2.38, 2, "WhiteShaker", is_lower=False)
    b_furn.box_xy(-1330.15, -1329.85, -60.10, -59.26, z0 + 2.390, zc - 0.010, "Stainless")
    # Detailed Stainless Whirlpool Range (4 glass-top burners, rear control panel w/ 5 knobs, black oven glass & stainless bar handles!)
    b_furn.box_xy(-1330.12, -1329.42, -60.10, -59.26, z0 + 0.010, z0 + 0.896, "Stainless")
    b_furn.box_xy(-1329.41, -1329.38, -59.98, -59.38, z0 + 0.28, z0 + 0.68, "BoothBlack")  # Oven viewing glass
    b_furn.cyl_axis((-1329.34, -60.00, z0 + 0.74), (-1329.34, -59.36, z0 + 0.74), 0.016, "Stainless", segs=8)  # Oven bar handle
    b_furn.cyl_axis((-1329.35, -59.96, z0 + 0.16), (-1329.35, -59.40, z0 + 0.16), 0.013, "Stainless", segs=8)  # Warming drawer handle
    b_furn.box_xy(-1330.10, -1329.46, -60.06, -59.30, z0 + 0.906, z0 + 0.924, "BoothBlack")  # Radiant glass cooktop
    for bdx, bdy, br in ((-1329.88, -59.86, 0.11), (-1329.62, -59.86, 0.09), (-1329.88, -59.50, 0.09), (-1329.62, -59.50, 0.12)):
        b_furn.cyl_z(bdx, bdy, z0 + 0.930, z0 + 0.938, br, "SteelDark", segs=14)
    # Rear range control backsplash + 5 metallic control knobs
    b_furn.box_xy(-1330.12, -1330.02, -60.10, -59.26, z0 + 0.932, z0 + 1.12, "Stainless")
    for ky in (-59.98, -59.83, -59.68, -59.53, -59.38):
        b_furn.cyl_axis((-1330.01, ky, z0 + 1.03), (-1329.97, ky, z0 + 1.03), 0.024, "BoothBlack", segs=10)
    # Detailed Over-Range Microwave (dark window, right black touch keypad & vertical stainless handle!)
    b_furn.box_xy(-1330.12, -1329.66, -60.10, -59.26, z0 + 1.50, z0 + 1.92, "Stainless")
    b_furn.box_xy(-1329.65, -1329.62, -60.04, -59.50, z0 + 1.56, z0 + 1.86, "BoothBlack")  # Glass door
    b_furn.box_xy(-1329.65, -1329.62, -59.44, -59.30, z0 + 1.56, z0 + 1.86, "CharcoalWall")  # Touch keypad
    b_furn.cyl_z(-1329.59, -59.54, z0 + 1.58, z0 + 1.84, 0.014, "Stainless", segs=8)  # Vertical handle
    # Detailed Stainless French-Door Fridge (twin doors, center split + 2 long vertical handles + ice dispenser!)
    b_furn.box_xy(-1330.15, -1329.35, -63.32, -62.46, z0 + 0.010, z0 + 2.08, "Stainless")
    b_furn.box_xy(-1329.34, -1329.32, -62.90, -62.88, z0 + 0.78, z0 + 2.06, "BoothBlack")
    b_furn.box_xy(-1329.34, -1329.32, -63.30, -62.48, z0 + 0.74, z0 + 0.77, "BoothBlack")
    b_furn.cyl_z(-1329.29, -62.95, z0 + 1.05, z0 + 1.75, 0.016, "Chrome", segs=8)
    b_furn.cyl_z(-1329.29, -62.83, z0 + 1.05, z0 + 1.75, 0.016, "Chrome", segs=8)
    b_furn.cyl_axis((-1329.29, -63.15, z0 + 0.64), (-1329.29, -62.63, z0 + 0.64), 0.016, "Chrome", segs=8)
    # Dark Charcoal Quartz Kitchen Peninsula w/ articulated Shaker doors on BOTH sides + detailed Dishwasher!
    b_furn.box_xy(-1329.45, -1328.26, -57.32, -56.45, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    b_furn.box_xy(-1327.44, -1326.15, -57.32, -56.45, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    # Shaker panels on +Y living-room side & -Y kitchen side of peninsula
    for k in range(4):
        xa = -1329.38 + k * 0.79
        xb = xa + 0.76
        b_furn.box_xy(xa, xb, -56.44, -56.42, z0 + 0.10, z0 + 0.84, "OakWeathered")
    # Shaker panels under sink & left side on -Y kitchen face
    for xa, xb in ((-1329.38, -1328.84), (-1328.80, -1328.28), (-1328.22, -1327.86), (-1327.82, -1327.48)):
        b_furn.box_xy(xa, xb, -57.35, -57.33, z0 + 0.12, z0 + 0.82, "OakWeathered")
        b_furn.box_xy(0.5 * (xa + xb) - 0.01, 0.5 * (xa + xb) + 0.01, -57.38, -57.36, z0 + 0.62, z0 + 0.76, "BoothBlack")
    # Hollow recessed stainless undermount sink & matte-black gooseneck faucet
    b_furn.box_xy(-1328.24, -1327.46, -57.32, -57.16, z0 + 0.82, z0 + 0.88, "QuartzCharcoal")
    b_furn.box_xy(-1328.24, -1327.46, -56.60, -56.45, z0 + 0.82, z0 + 0.88, "QuartzCharcoal")
    b_furn.box_xy(-1328.24, -1327.46, -57.15, -56.61, z0 + 0.010, z0 + 0.674, "OakWeathered")
    b_furn.box_xy(-1328.22, -1327.48, -57.14, -56.62, z0 + 0.684, z0 + 0.72, "Stainless")
    b_furn.cyl_z(-1327.85, -56.55, z0 + 0.890, z0 + 1.24, 0.016, "BoothBlack", segs=8)
    b_furn.cyl_axis((-1327.85, -56.55, z0 + 1.24), (-1327.85, -56.82, z0 + 1.18), 0.014, "BoothBlack", segs=8)
    # Detailed Stainless Whirlpool Dishwasher (stainless door + black top control strip + horizontal bar handle!)
    b_furn.box_xy(-1327.28, -1326.52, -57.35, -57.33, z0 + 0.08, z0 + 0.74, "Stainless")
    b_furn.box_xy(-1327.28, -1326.52, -57.35, -57.33, z0 + 0.75, z0 + 0.84, "BoothBlack")
    b_furn.cyl_axis((-1327.20, -57.39, z0 + 0.70), (-1326.60, -57.39, z0 + 0.70), 0.014, "Stainless", segs=8)
    # Twin glowing white cylinder pendant lights over peninsula + 3 barstools
    for px in (-1328.2, -1326.9):
        b_furn.cyl_z(px, -56.88, z0 + 2.190, zc - 0.010, 0.008, "SteelDark", segs=6)
        b_furn.cyl_z(px, -56.88, z0 + 1.88, z0 + 2.180, 0.095, "LightWarm", segs=14)
    for sx in (-1328.8, -1327.8, -1326.8):
        add_curved_chair(b_furn, sx, -56.02, z0 + 0.002, yaw_deg=-90.0, mat="WhiteShaker", swivel=False)

    # --- 2. LIVING ROOM (Articulated Tufted Cognac L-Sectional + Throw Pillows + Coffee Table + Smart TV!) ---
    # Recessed walnut plinth base + feet under sectional (strict 10mm vertical clearance!)
    b_furn.box_xy(-1326.15, -1322.25, -52.15, -51.25, z0 + 0.062, z0 + 0.22, "WalnutDark")
    b_furn.box_xy(-1322.92, -1322.02, -54.75, -52.18, z0 + 0.062, z0 + 0.22, "WalnutDark")
    for fx, fy in ((-1326.05, -52.05), (-1326.05, -51.35), (-1322.15, -51.35), (-1322.15, -54.65), (-1322.85, -54.65)):
        b_furn.cyl_z(fx, fy, z0 + 0.008, z0 + 0.050, 0.025, "WalnutDark", segs=8)
    # Individual segmented Cognac seat cushions & angled back cushions (3 along North + 3 along East!)
    for i in range(3):
        xa = -1326.10 + i * 1.04
        b_furn.box_xy(xa, xa + 1.01, -52.20, -51.36, z0 + 0.23, z0 + 0.46, "CognacLeather")
        b_furn.box_xy(xa, xa + 1.01, -51.34, -51.16, z0 + 0.47, z0 + 0.85, "CognacLeather")
    for j in range(3):
        ya = -54.76 + j * 1.12
        b_furn.box_xy(-1322.95, -1322.14, ya, ya + 1.09, z0 + 0.23, z0 + 0.46, "CognacLeather")
        b_furn.box_xy(-1322.12, -1321.94, ya, ya + 1.09, z0 + 0.47, z0 + 0.85, "CognacLeather")
    # Rounded side armrests + plush contrasting throw pillows
    b_furn.box_xy(-1326.28, -1326.12, -52.20, -51.18, z0 + 0.23, z0 + 0.66, "CognacLeather")
    b_furn.box_xy(-1322.95, -1321.96, -54.94, -54.78, z0 + 0.23, z0 + 0.66, "CognacLeather")
    b_furn.sphere_cluster(-1325.65, -51.55, z0 + 0.60, 0.20, 0.09, 0.19, "BeddingCream", subdivs=2, smooth=True, yaw_deg=18.0)
    b_furn.sphere_cluster(-1323.25, -51.55, z0 + 0.60, 0.20, 0.09, 0.19, "MustardVelvet", subdivs=2, smooth=True, yaw_deg=-22.0)
    b_furn.sphere_cluster(-1322.35, -53.85, z0 + 0.60, 0.09, 0.20, 0.19, "BeddingCream", subdivs=2, smooth=True, yaw_deg=15.0)
    # Silver-steel & light-oak coffee table + Media console & Smart TV
    b_furn.box_xy(-1325.0, -1323.7, -54.0, -53.0, z0 + 0.440, z0 + 0.48, "OakLight")
    for lx in (-1324.95, -1323.75):
        for ly in (-53.95, -53.05):
            b_furn.box_xy(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, z0 + 0.010, z0 + 0.430, "SteelSilver")
    b_furn.box_xy(-1322.25, -1321.72, -58.6, -56.0, z0 + 0.010, z0 + 0.56, "OakWeathered")
    b_arch.sign_quad((-1321.70, -56.3, z0 + 0.92), (-1321.70, -58.3, z0 + 0.92),
                     (-1321.70, -58.3, z0 + 2.05), (-1321.70, -56.3, z0 + 2.05), "TexTV")

    # --- 3. FURNISHED DOUBLE BEDROOM (Detailed Bunk w/ Guardrail/Drawers/Blankets/Desk Laptop + Articulated 3-Drawer Dresser!) ---
    add_bunk_bed_and_desk(b_furn, -1334.8, -52.2, z0 + 0.002, yaw_deg=0.0, detailed=True)
    b_arch.box_xy(-1336.4, -1332.0, -56.0, -53.4, z0 + 0.004, z0 + 0.012, "CarpetWoven")
    # Articulated 3-Drawer Oak Dresser w/ crisp shadow reveals, dark cutout pulls & bedside lamp/books!
    b_furn.box_xy(-1337.30, -1336.70, -56.4, -54.4, z0 + 0.018, z0 + 0.84, "OakLight")
    for dz_idx in range(3):
        dz0 = z0 + 0.06 + dz_idx * 0.255
        dz1 = dz0 + 0.235
        for dy0, dy1 in ((-56.35, -55.42), (-55.38, -54.45)):
            b_furn.box_xy(-1336.692, -1336.670, dy0, dy1, dz0, dz1, "OakLight")
            yc = 0.5 * (dy0 + dy1)
            b_furn.box_xy(-1336.662, -1336.648, yc - 0.11, yc + 0.11, dz1 - 0.065, dz1 - 0.032, "WalnutDark")
    # Books & small warm bedside lamp on top of dresser
    b_furn.cyl_z(-1336.98, -54.85, z0 + 0.848, z0 + 1.08, 0.055, "BrassGold", segs=12, r_top=0.032)
    b_furn.cyl_z(-1336.98, -54.85, z0 + 1.088, z0 + 1.28, 0.14, "LightWarm", segs=14, r_top=0.10)
    b_furn.box_xy(-1337.14, -1336.84, -55.90, -55.62, z0 + 0.848, z0 + 0.884, "NavyMattress")
    b_furn.box_xy(-1337.12, -1336.86, -55.88, -55.64, z0 + 0.892, z0 + 0.924, "PurdueGoldPaint")
    b_arch.sign_quad((-1337.36, -56.0, z0 + 1.25), (-1337.36, -54.6, z0 + 1.25),
                     (-1337.36, -54.6, z0 + 2.35), (-1337.36, -56.0, z0 + 2.35), "TexArtCampus")
    b_arch.sign_quad((-1337.36, -54.0, z0 + 1.25), (-1337.36, -53.0, z0 + 1.25),
                     (-1337.36, -53.0, z0 + 2.45), (-1337.36, -54.0, z0 + 2.45), "TexArtBball")
    b_furn.cyl_z(-1333.8, -54.2, zc - 0.24, zc - 0.010, 0.04, "SteelSilver", segs=8)
    b_furn.cyl_z(-1333.8, -54.2, zc - 0.33, zc - 0.250, 0.14, "LightWarm", segs=12)
    for k in range(4):
        ang = k * (math.pi * 0.5)
        b_furn.rot_box_xy(-1333.8 + math.cos(ang) * 0.38, -54.2 + math.sin(ang) * 0.38, zc - 0.23, zc - 0.21, 0.44, 0.13, k * 90.0, "SteelSilver")

    # --- 4. EN-SUITE PRIVATE APARTMENT BATHROOM ---
    b_arch.box_xy(-1337.35, -1330.42, -63.3, -57.8, z0 + 0.024, z0 + 0.032, "TileFloorBath")
    b_arch.box_xy(-1337.35, -1330.42, -57.88, -57.81, z0 + 0.040, z0 + 1.55, "TileSubway")
    add_double_vanity(b_furn, -1334.6, -58.20, z0 + 0.034, yaw_deg=-90.0, width=2.20)
    add_toilet_and_grab_bars(b_furn, -1331.8, -61.8, z0 + 0.034, yaw_deg=90.0)

    add_invisible_area_light(coll, "L_F2_SuiteKitchen", (-1327.0, -58.8, zc - 0.25), 3.6, 3.6, 780.0, (1.0, 0.95, 0.86))
    add_invisible_area_light(coll, "L_F2_SuiteLiving",  (-1324.2, -53.8, zc - 0.25), 3.6, 3.2, 680.0, (1.0, 0.94, 0.84))
    add_invisible_area_light(coll, "L_F2_SuiteBed",     (-1333.8, -54.2, zc - 0.25), 3.2, 3.2, 620.0, (1.0, 0.95, 0.86))
    add_invisible_area_light(coll, "L_F2_SuiteBath",    (-1333.8, -60.4, zc - 0.25), 2.5, 2.5, 450.0, (0.98, 0.98, 1.0))


def build_interior_upper(b_f2_arch, b_f2_furn, b_upper_arch, coll):
    """Build Floor 2 complete residential wings + 4 Vertical Cores + Floors 3–5 slabs & 5-Story NE Glass Study Column."""
    inner = inset_ring_ccw(FOOTPRINT_CCW, WALL_T + 0.02)

    z2 = FLOOR_Z[1]
    z2c = 7.36
    b_f2_arch.poly_prism(inner, z2 - 0.28, z2, "ParquetOak", mat_top="ParquetOak", mat_bot="CeilingWhite")
    _build_showcase_suite_204(b_f2_arch, b_f2_furn, coll)

    # 4 Enclosed Vertical Stair/Elevator Core Shafts on F2 aligned 100% to F1 & Rooftop Bulkheads!
    _add_vertical_core(b_f2_arch, -1409.5, -23.0, 5.4, 3.8, z2, z2c, door_side="E")
    _add_vertical_core(b_f2_arch, -1409.5, -96.5, 5.4, 3.8, z2, z2c, door_side="E")
    _add_vertical_core(b_f2_arch, -1328.8, -96.7, 5.4, 3.8, z2, z2c, door_side="W")
    _add_vertical_core(b_f2_arch, -1339.4, -62.0, 3.4, 3.2, z2, z2c, door_side="N")

    # Populate ALL remaining F2 wings cleanly around the 4 cores!
    for yc in (-22.0, -19.6):
        _add_part(b_f2_arch, -1400.0, -1326.0, yc - 0.07, yc + 0.07, z2, z2c)
    for ux in range(-1396, -1328, 8):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -28.0, -22.1, z2, z2c)
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -19.5, -14.7, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -25.4, z2, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -16.8, z2, yaw_deg=180.0)
    for yc in (-98.0, -95.6):
        _add_part(b_f2_arch, -1400.0, -1332.0, yc - 0.07, yc + 0.07, z2, z2c)
    for ux in range(-1396, -1336, 8):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -103.0, -98.1, z2, z2c)
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -95.5, -90.6, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -100.8, z2, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -92.8, z2, yaw_deg=180.0)
    for xc in (-1410.2, -1407.8):
        _add_part(b_f2_arch, xc - 0.07, xc + 0.07, -89.0, -31.0, z2, z2c)
    for uy in range(-86, -34, 8):
        _add_part(b_f2_arch, -1415.9, -1410.3, uy - 0.07, uy + 0.07, z2, z2c)
        _add_part(b_f2_arch, -1407.7, -1402.6, uy - 0.07, uy + 0.07, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, -1413.2, uy + 3.4, z2, yaw_deg=90.0)
        add_bunk_bed_and_desk(b_f2_furn, -1404.8, uy + 3.4, z2, yaw_deg=-90.0)
    for xc in (-1318.2, -1315.8):
        _add_part(b_f2_arch, xc - 0.07, xc + 0.07, -96.0, -64.5, z2, z2c)
    for uy in range(-94, -66, 8):
        _add_part(b_f2_arch, -1324.2, -1318.3, uy - 0.07, uy + 0.07, z2, z2c)
        _add_part(b_f2_arch, -1315.7, -1310.1, uy - 0.07, uy + 0.07, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, -1321.4, uy + 3.4, z2, yaw_deg=90.0)
        add_bunk_bed_and_desk(b_f2_furn, -1312.6, uy + 3.4, z2, yaw_deg=-90.0)
    for ux in (-1370.0, -1360.0, -1350.0):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -64.4, -55.8, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 4.2, -60.2, z2, yaw_deg=0.0)

    # 2. Floors 3, 4 & 5 Structural Slabs + Opaque Corridor Backing Partitions
    for fl in (2, 3, 4):
        zf = FLOOR_Z[fl]
        zfc = FLOOR_Z[fl + 1] - 0.28
        b_upper_arch.poly_prism(inner, zf - 0.28, zf, "ParquetOak", mat_top="ParquetOak", mat_bot="CeilingWhite")
        b_upper_arch.box_xy(-1400.0, -1326.0, -21.0, -20.6, zf + 0.010, zfc - 0.010, "Drywall")
        b_upper_arch.box_xy(-1400.0, -1326.0, -97.0, -96.6, zf + 0.010, zfc - 0.010, "Drywall")
        b_upper_arch.box_xy(-1409.2, -1408.8, -89.0, -31.0, zf + 0.010, zfc - 0.010, "Drywall")
        b_upper_arch.box_xy(-1317.2, -1316.8, -96.0, -64.5, zf + 0.010, zfc - 0.010, "Drywall")
        b_upper_arch.box_xy(-1374.0, -1318.0, -59.2, -58.8, zf + 0.010, zfc - 0.010, "Drywall")
        for ux in range(-1392, -1326, 12):
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -27.6, -21.05, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -20.55, -14.8, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -102.6, -97.05, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -96.55, -90.8, zf + 0.010, zfc - 0.010, "Drywall")

    # 3. ICONIC 5-STORY NE CORNER GLASS STUDY COLUMN (F2–F5 w/ matte-black dome pendants, curved barrel chairs & study props!)
    for fl in (1, 2, 3, 4):
        zf = FLOOR_Z[fl]
        zfc = FLOOR_Z[fl + 1] - 0.28
        tgt = b_f2_furn if fl == 1 else b_upper_arch
        add_fluted_table_set(tgt, -1321.2, -16.8, zf, rad=1.02, n_chairs=6, chair_mat="CognacLeather", swivel=True, props=(fl == 4))
        add_barrel_chair(tgt, -1319.2, -20.0, zf, yaw_deg=135.0, mat="CaramelBoucle")
        add_black_dome_pendant(tgt, -1321.2, -16.8, zfc, drop=0.72, rad=0.52)
        if fl == 4:
            add_fluted_table_set(tgt, -1321.2, -23.8, zf, rad=1.10, n_chairs=6, chair_mat="Houndstooth", swivel=True, props=True)
            add_barrel_chair(tgt, -1323.0, -20.0, zf, yaw_deg=45.0, mat="CaramelBoucle")
            tgt.cyl_z(-1321.1, -20.0, zf + 0.010, zf + 0.50, 0.24, "OakLight", segs=14)
            add_black_dome_pendant(tgt, -1321.2, -23.8, zfc, drop=0.72, rad=0.55)
            add_invisible_area_light(coll, "L_F5_CornerLoft", (-1321.2, -20.5, zfc - 0.25), 5.0, 9.0, 950.0, (1.0, 0.94, 0.84))
        elif fl == 1:
            add_invisible_area_light(coll, "L_F2_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 650.0, (1.0, 0.94, 0.84))
        elif fl == 2:
            add_invisible_area_light(coll, "L_F3_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 550.0, (1.0, 0.94, 0.84))
        elif fl == 3:
            add_invisible_area_light(coll, "L_F4_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 550.0, (1.0, 0.94, 0.84))
