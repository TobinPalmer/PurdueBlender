"""Upper Floors F2–F5 slabs, Showcase Suite 204 (Kitchen/Living, Bedroom, En-Suite Bath), 5-Story NE Glass Study Column & Complete F2 Residential Plan."""
from w3_config import FOOTPRINT_CCW, FLOOR_Z, WALL_T, inset_ring_ccw, add_invisible_area_light
from w3_furniture import (
    add_barrel_chair, add_curved_chair, add_fluted_table_set, add_black_dome_pendant,
    add_toilet_and_grab_bars, add_double_vanity, add_bunk_bed_and_desk,
)


def _add_part(b, x0, x1, y0, y1, z0, z1, mat="Drywall"):
    b.box_xy(x0, x1, y0, y1, z0 + 0.014, z0 + 0.106, "CharcoalWall")
    b.box_xy(x0, x1, y0, y1, z0 + 0.114, z1 - 0.010, mat)


def _build_showcase_suite_204(b_arch, b_furn, coll):
    """Floor 2 Showcase Apartment Suite 204 matching dpd_int_unit_kitchen.jpg & dpd_int_unit_beds.jpg 1-to-1!
    Located in East Central Bar F2: X=[-1337.5..-1321.5], Y=[-63.5..-50.8], Z=[4.20..7.38].
    """
    z0 = FLOOR_Z[1]   # 4.20 m
    zc = 7.36
    # Suite floor (warm light-oak wood-plank LVT, strictly 10mm above slab!)
    b_arch.box_xy(-1337.4, -1321.6, -63.4, -50.8, z0 + 0.008, z0 + 0.016, "ParquetOak")
    z0 = z0 + 0.018

    # Suite boundary partitions + Bedroom/Bath dividers (clean doorways, zero blocked windows!)
    _add_part(b_arch, -1337.55, -1337.40, -63.4, -50.8, z0, zc)   # West demising wall
    _add_part(b_arch, -1321.65, -1321.50, -63.4, -50.8, z0, zc)   # East demising wall
    # Divider between Living & Bedroom w/ framed doorway at Y=-55.4
    _add_part(b_arch, -1330.35, -1330.20, -63.4, -56.01, z0, zc)
    _add_part(b_arch, -1330.35, -1330.20, -54.79, -50.8, z0, zc)
    b_arch.box_xy(-1330.35, -1330.20, -56.00, -54.80, z0 + 2.25, zc - 0.010, "Drywall")
    # Divider between Bedroom & En-Suite Bath w/ doorway at X=-1332.2
    _add_part(b_arch, -1337.38, -1332.81, -57.75, -57.60, z0, zc)
    _add_part(b_arch, -1331.59, -1330.37, -57.75, -57.60, z0, zc)
    b_arch.box_xy(-1332.80, -1331.60, -57.75, -57.60, z0 + 2.25, zc - 0.010, "Drywall")

    # --- 1. TWO-TONE APARTMENT KITCHEN (South/West wall of Living: matches dpd_int_unit_kitchen.jpg!) ---
    b_furn.box_xy(-1330.15, -1329.48, -62.4, -60.15, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    b_furn.box_xy(-1330.15, -1329.48, -59.21, -56.5, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    # Crisp white Shaker upper wall cabinets (`Z = 1.48..2.38`) + stainless hood chimney
    b_furn.box_xy(-1330.15, -1329.75, -62.4, -60.15, z0 + 1.48, z0 + 2.38, "WhiteShaker")
    b_furn.box_xy(-1330.15, -1329.75, -59.21, -56.5, z0 + 1.48, z0 + 2.38, "WhiteShaker")
    b_furn.box_xy(-1330.15, -1329.75, -60.12, -59.24, z0 + 1.94, z0 + 2.38, "WhiteShaker")
    b_furn.box_xy(-1330.15, -1329.85, -60.10, -59.26, z0 + 2.390, zc - 0.010, "Stainless")
    # Stainless Whirlpool electric range (glass-top burners + oven window) & over-range microwave!
    b_furn.box_xy(-1330.12, -1329.42, -60.10, -59.26, z0 + 0.010, z0 + 0.896, "Stainless")
    b_furn.box_xy(-1329.41, -1329.38, -60.00, -59.36, z0 + 0.24, z0 + 0.70, "BoothBlack")
    b_furn.box_xy(-1330.10, -1329.46, -60.06, -59.30, z0 + 0.906, z0 + 0.924, "BoothBlack")
    b_furn.box_xy(-1330.12, -1329.66, -60.10, -59.26, z0 + 1.50, z0 + 1.92, "Stainless")
    b_furn.box_xy(-1329.65, -1329.62, -60.02, -59.48, z0 + 1.56, z0 + 1.86, "BoothBlack")
    # Stainless Fridge at South end of run (`Y = -63.3..-62.45`)
    b_furn.box_xy(-1330.15, -1329.35, -63.32, -62.46, z0 + 0.010, z0 + 2.08, "Stainless")
    # Dark Charcoal Quartz Kitchen Peninsula extending East (`X = -1329.45..-1326.15`, `Y = -57.32..-56.45`)
    b_furn.box_xy(-1329.45, -1328.26, -57.32, -56.45, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    b_furn.box_xy(-1327.44, -1326.15, -57.32, -56.45, z0 + 0.010, z0 + 0.88, "OakWeathered", mat_top="QuartzCharcoal")
    # Front/back quartz rails + hollow recessed stainless undermount sink (`X = -1328.25..-1327.45`)
    b_furn.box_xy(-1328.24, -1327.46, -57.32, -57.16, z0 + 0.82, z0 + 0.88, "QuartzCharcoal")
    b_furn.box_xy(-1328.24, -1327.46, -56.60, -56.45, z0 + 0.82, z0 + 0.88, "QuartzCharcoal")
    b_furn.box_xy(-1328.24, -1327.46, -57.15, -56.61, z0 + 0.010, z0 + 0.674, "OakWeathered")
    b_furn.box_xy(-1328.22, -1327.48, -57.14, -56.62, z0 + 0.684, z0 + 0.72, "Stainless")
    # Matte-black curved gooseneck faucet
    b_furn.cyl_z(-1327.85, -56.55, z0 + 0.890, z0 + 1.24, 0.016, "BoothBlack", segs=8)
    b_furn.cyl_axis((-1327.85, -56.55, z0 + 1.24), (-1327.85, -56.82, z0 + 1.18), 0.014, "BoothBlack", segs=8)
    # Stainless Whirlpool Dishwasher front panel on peninsula (-Y kitchen side, 10mm proud!)
    b_furn.box_xy(-1327.25, -1326.55, -57.35, -57.33, z0 + 0.06, z0 + 0.84, "Stainless")
    # Twin glowing white cylinder pendant lights over peninsula (`dpd_int_unit_kitchen.jpg`!)
    for px in (-1328.2, -1326.9):
        b_furn.cyl_z(px, -56.88, z0 + 2.190, zc - 0.010, 0.008, "SteelDark", segs=6)
        b_furn.cyl_z(px, -56.88, z0 + 1.88, z0 + 2.180, 0.095, "LightWarm", segs=14)
    # 3 White & Oak Peninsula Barstools on +Y side
    for sx in (-1328.8, -1327.8, -1326.8):
        add_curved_chair(b_furn, sx, -56.02, z0 + 0.002, yaw_deg=-90.0, mat="WhiteShaker", swivel=False)

    # --- 2. LIVING ROOM (Cognac-Leather L-Sectional Sofa + Light-Oak Coffee Table + Smart TV!) ---
    b_furn.box_xy(-1326.2, -1323.02, -52.2, -51.35, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_furn.box_xy(-1326.2, -1323.02, -51.34, -51.18, z0 + 0.460, z0 + 0.84, "CognacLeather")
    b_furn.box_xy(-1322.95, -1322.15, -54.8, -51.35, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_furn.box_xy(-1322.14, -1321.98, -54.8, -51.35, z0 + 0.460, z0 + 0.84, "CognacLeather")
    # Silver-steel & light-oak coffee table (`dpd_int_unit_kitchen.jpg`)
    b_furn.box_xy(-1325.0, -1323.7, -54.0, -53.0, z0 + 0.440, z0 + 0.48, "OakLight")
    for lx in (-1324.95, -1323.75):
        for ly in (-53.95, -53.05):
            b_furn.box_xy(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, z0 + 0.010, z0 + 0.430, "SteelSilver")
    # Media console & forward-reading wall-mounted Purdue Smart TV on SOLID East Living wall (`X = -1321.70`)!
    b_furn.box_xy(-1322.25, -1321.72, -58.6, -56.0, z0 + 0.010, z0 + 0.56, "OakWeathered")
    b_arch.sign_quad((-1321.70, -56.3, z0 + 0.92), (-1321.70, -58.3, z0 + 0.92),
                     (-1321.70, -58.3, z0 + 2.05), (-1321.70, -56.3, z0 + 2.05), "TexTV")

    # --- 3. FURNISHED DOUBLE BEDROOM (West North: matches dpd_int_unit_beds.jpg!) ---
    add_bunk_bed_and_desk(b_furn, -1334.8, -52.2, z0 + 0.002, yaw_deg=0.0)
    # Soft cream pillows on lower & upper bunk mattresses
    b_furn.box_xy(-1335.55, -1335.12, -52.58, -51.82, z0 + 0.730, z0 + 0.84, "BeddingCream")
    b_furn.box_xy(-1335.55, -1335.12, -52.58, -51.82, z0 + 1.730, z0 + 1.84, "BeddingCream")
    # Cozy woven bedroom area rug + oak 3-drawer dresser + framed Purdue prints on West wall!
    b_arch.box_xy(-1336.4, -1332.0, -56.0, -53.4, z0 + 0.004, z0 + 0.012, "CarpetWoven")
    b_furn.box_xy(-1337.30, -1336.70, -56.4, -54.4, z0 + 0.018, z0 + 0.84, "OakLight")
    b_arch.sign_quad((-1337.36, -56.0, z0 + 1.25), (-1337.36, -54.6, z0 + 1.25),
                     (-1337.36, -54.6, z0 + 2.35), (-1337.36, -56.0, z0 + 2.35), "TexArtCampus")
    b_arch.sign_quad((-1337.36, -54.0, z0 + 1.25), (-1337.36, -53.0, z0 + 1.25),
                     (-1337.36, -53.0, z0 + 2.45), (-1337.36, -54.0, z0 + 2.45), "TexArtBball")
    # Ceiling fan w/ central glowing dome light (`dpd_int_unit_beds.jpg`, non-overlapping radial blades!)
    b_furn.cyl_z(-1333.8, -54.2, zc - 0.24, zc - 0.010, 0.04, "SteelSilver", segs=8)
    b_furn.cyl_z(-1333.8, -54.2, zc - 0.33, zc - 0.250, 0.14, "LightWarm", segs=12)
    import math
    for k in range(4):
        ang = k * (math.pi * 0.5)
        bx = -1333.8 + math.cos(ang) * 0.38
        by = -54.2 + math.sin(ang) * 0.38
        b_furn.rot_box_xy(bx, by, zc - 0.23, zc - 0.21, 0.44, 0.13, k * 90.0, "SteelSilver")

    # --- 4. EN-SUITE PRIVATE APARTMENT BATHROOM (West South: X=[-1337.4..-1330.4], Y=[-63.3..-57.8]) ---
    b_arch.box_xy(-1337.35, -1330.42, -63.3, -57.8, z0 + 0.024, z0 + 0.032, "TileFloorBath")
    b_arch.box_xy(-1337.35, -1330.42, -57.88, -57.81, z0 + 0.040, z0 + 1.55, "TileSubway")
    add_double_vanity(b_furn, -1334.6, -58.20, z0 + 0.034, yaw_deg=-90.0, width=2.20)
    add_toilet_and_grab_bars(b_furn, -1331.8, -61.8, z0 + 0.034, yaw_deg=90.0)

    # Invisible Cycles AREA lights for Showcase Suite 204
    add_invisible_area_light(coll, "L_F2_SuiteKitchen", (-1327.0, -58.8, zc - 0.25), 3.6, 3.6, 750.0, (1.0, 0.95, 0.86))
    add_invisible_area_light(coll, "L_F2_SuiteLiving",  (-1324.2, -53.8, zc - 0.25), 3.6, 3.2, 650.0, (1.0, 0.94, 0.84))
    add_invisible_area_light(coll, "L_F2_SuiteBed",     (-1333.8, -54.2, zc - 0.25), 3.2, 3.2, 600.0, (1.0, 0.95, 0.86))
    add_invisible_area_light(coll, "L_F2_SuiteBath",    (-1333.8, -60.4, zc - 0.25), 2.5, 2.5, 450.0, (0.98, 0.98, 1.0))


def build_interior_upper(b_f2_arch, b_f2_furn, b_upper_arch, coll):
    """Build Floor 2 complete residential wings + Floors 3–5 slabs, partitions & 5-story NE Glass Study Column."""
    inner = inset_ring_ccw(FOOTPRINT_CCW, WALL_T + 0.02)

    # 1. Floor 2 slab & full residential partitioning + Showcase Suite 204 (separated into b_f2_* so F2 cutaway is crystal clean!)
    z2 = FLOOR_Z[1]
    z2c = 7.36
    b_f2_arch.poly_prism(inner, z2 - 0.28, z2, "ParquetOak", mat_top="ParquetOak", mat_bot="CeilingWhite")
    _build_showcase_suite_204(b_f2_arch, b_f2_furn, coll)

    # Populate ALL remaining F2 wings so `14_cutaway_f2_residential_plan.png` is 100% furnished corner-to-corner!
    # North Wing F2 corridor & 10 apartments (strictly clear of exterior walls & glazing!)
    for yc in (-22.0, -19.6):
        _add_part(b_f2_arch, -1400.0, -1326.0, yc - 0.07, yc + 0.07, z2, z2c)
    for ux in range(-1396, -1328, 8):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -28.0, -22.1, z2, z2c)
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -19.5, -14.7, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -25.4, z2, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -16.8, z2, yaw_deg=180.0)
    # South Wing F2 corridor & 9 apartments
    for yc in (-98.0, -95.6):
        _add_part(b_f2_arch, -1400.0, -1326.0, yc - 0.07, yc + 0.07, z2, z2c)
    for ux in range(-1396, -1328, 8):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -103.0, -98.1, z2, z2c)
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -95.5, -90.6, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -100.8, z2, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_f2_furn, ux + 3.4, -92.8, z2, yaw_deg=180.0)
    # West Wing F2 corridor & 8 apartments
    for xc in (-1410.2, -1407.8):
        _add_part(b_f2_arch, xc - 0.07, xc + 0.07, -89.0, -31.0, z2, z2c)
    for uy in range(-86, -34, 8):
        _add_part(b_f2_arch, -1415.9, -1410.3, uy - 0.07, uy + 0.07, z2, z2c)
        _add_part(b_f2_arch, -1407.7, -1402.6, uy - 0.07, uy + 0.07, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, -1413.2, uy + 3.4, z2, yaw_deg=90.0)
        add_bunk_bed_and_desk(b_f2_furn, -1404.8, uy + 3.4, z2, yaw_deg=-90.0)
    # East Wing F2 corridor & 6 apartments
    for xc in (-1318.2, -1315.8):
        _add_part(b_f2_arch, xc - 0.07, xc + 0.07, -96.0, -64.5, z2, z2c)
    for uy in range(-94, -66, 8):
        _add_part(b_f2_arch, -1324.2, -1318.3, uy - 0.07, uy + 0.07, z2, z2c)
        _add_part(b_f2_arch, -1315.7, -1310.1, uy - 0.07, uy + 0.07, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, -1321.4, uy + 3.4, z2, yaw_deg=90.0)
        add_bunk_bed_and_desk(b_f2_furn, -1312.6, uy + 3.4, z2, yaw_deg=-90.0)
    # Central Bar West F2 suites (X=[-1378..-1342], strictly West of Showcase Suite 204!)
    for ux in (-1370.0, -1360.0, -1350.0):
        _add_part(b_f2_arch, ux - 0.07, ux + 0.07, -64.4, -55.8, z2, z2c)
        add_bunk_bed_and_desk(b_f2_furn, ux + 4.2, -60.2, z2, yaw_deg=0.0)

    # 2. Floors 3, 4 & 5 Structural Slabs + Opaque Corridor Backing Partitions (ZERO sky/grass pass-through on ANY floor!)
    for fl in (2, 3, 4):
        zf = FLOOR_Z[fl]
        zfc = FLOOR_Z[fl + 1] - 0.28
        b_upper_arch.poly_prism(inner, zf - 0.28, zf, "ParquetOak", mat_top="ParquetOak", mat_bot="CeilingWhite")
        # Continuous opaque center corridor spines in all 5 wings (strict 10mm vertical clearance!)
        b_upper_arch.box_xy(-1400.0, -1326.0, -21.0, -20.6, zf + 0.010, zfc - 0.010, "Drywall")   # North Wing spine
        b_upper_arch.box_xy(-1400.0, -1326.0, -97.0, -96.6, zf + 0.010, zfc - 0.010, "Drywall")   # South Wing spine
        b_upper_arch.box_xy(-1409.2, -1408.8, -89.0, -31.0, zf + 0.010, zfc - 0.010, "Drywall")   # West Wing spine
        b_upper_arch.box_xy(-1317.2, -1316.8, -96.0, -64.5, zf + 0.010, zfc - 0.010, "Drywall")   # East Wing spine
        b_upper_arch.box_xy(-1374.0, -1318.0, -59.2, -58.8, zf + 0.010, zfc - 0.010, "Drywall")   # Central Bar spine
        # Cross room demising walls every 12 m for rich interior depth visible through exterior glass (strictly clear of windows!)
        for ux in range(-1392, -1326, 12):
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -27.6, -21.05, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -20.55, -14.8, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -102.6, -97.05, zf + 0.010, zfc - 0.010, "Drywall")
            b_upper_arch.box_xy(ux - 0.08, ux + 0.08, -96.55, -90.8, zf + 0.010, zfc - 0.010, "Drywall")

    # 3. ICONIC 5-STORY NE CORNER GLASS STUDY COLUMN (V13: F2, F3, F4 & F5 Top Study Loft — visible straight through NE glass tower!)
    for fl in (1, 2, 3, 4):
        zf = FLOOR_Z[fl]
        zfc = FLOOR_Z[fl + 1] - 0.28
        tgt = b_f2_furn if fl == 1 else b_upper_arch
        add_fluted_table_set(tgt, -1321.2, -16.8, zf, rad=1.02, n_chairs=6, chair_mat="CognacLeather", swivel=True)
        add_barrel_chair(tgt, -1319.2, -20.0, zf, yaw_deg=135.0, mat="CaramelBoucle")
        add_black_dome_pendant(tgt, -1321.2, -16.8, zfc, drop=0.72, rad=0.52)
        if fl == 4:
            # F5 panoramic corner glazed study loft extending South across V12-V13 (`dpd_ext_exterior.jpg`!)
            add_fluted_table_set(tgt, -1321.2, -23.8, zf, rad=1.10, n_chairs=6, chair_mat="Houndstooth", swivel=True)
            add_black_dome_pendant(tgt, -1321.2, -23.8, zfc, drop=0.72, rad=0.55)
            add_invisible_area_light(coll, "L_F5_CornerLoft", (-1321.2, -20.5, zfc - 0.25), 5.0, 9.0, 950.0, (1.0, 0.94, 0.84))
        elif fl == 1:
            add_invisible_area_light(coll, "L_F2_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 650.0, (1.0, 0.94, 0.84))
        elif fl == 2:
            add_invisible_area_light(coll, "L_F3_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 550.0, (1.0, 0.94, 0.84))
        elif fl == 3:
            add_invisible_area_light(coll, "L_F4_NE_Study", (-1321.2, -16.8, zfc - 0.25), 3.6, 3.6, 550.0, (1.0, 0.94, 0.84))
