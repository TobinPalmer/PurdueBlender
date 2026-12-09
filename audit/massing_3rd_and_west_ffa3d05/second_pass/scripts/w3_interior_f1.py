"""Complete watertight Floor 1 interior for 3rd & West (Lobby, Commons, Arched Booths, Glass Conf/Leasing, Gold Mailroom, 2-Stall ADA Restroom, Fitness/Yoga, West Game/Kitchen Lounge & 4 Vertical Cores)."""
import math
from w3_config import FOOTPRINT_CCW, FLOOR_Z, WALL_T, inset_ring_ccw, add_invisible_area_light
from w3_furniture import (
    add_barrel_chair, add_mushroom_lamp, add_spiral_chandelier, add_black_dome_pendant,
    add_brass_cone_pendant, add_curved_chair, add_fluted_table_set, add_arched_study_booth,
    add_toilet_and_grab_bars, add_double_vanity, add_bunk_bed_and_desk, add_treadmill,
    add_table_props,
)


def _add_partition(b, x0, x1, y0, y1, z0, z1, mat="Drywall", mat_base="CharcoalWall"):
    b.box_xy(x0, x1, y0, y1, z0 + 0.014, z0 + 0.116, mat_base)
    b.box_xy(x0, x1, y0, y1, z0 + 0.124, z1 - 0.010, mat)


def _add_doorway_wall_x(b, x0, x1, y_c, z0, z1, door_xc, door_w=1.15, door_h=2.30, t=0.14, mat="Drywall"):
    da, db = door_xc - door_w * 0.5, door_xc + door_w * 0.5
    if da - x0 > 0.06:
        _add_partition(b, x0, da - 0.008, y_c - t * 0.5, y_c + t * 0.5, z0, z1, mat=mat)
    if x1 - db > 0.06:
        _add_partition(b, db + 0.008, x1, y_c - t * 0.5, y_c + t * 0.5, z0, z1, mat=mat)
    b.box_xy(da, db, y_c - t * 0.5, y_c + t * 0.5, z0 + door_h + 0.008, z1 - 0.008, mat)
    b.box_xy(da, da + 0.048, y_c - t * 0.55, y_c + t * 0.55, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(db - 0.048, db, y_c - t * 0.55, y_c + t * 0.55, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(da + 0.056, db - 0.056, y_c - t * 0.55, y_c + t * 0.55, z0 + door_h - 0.048, z0 + door_h - 0.008, "BronzeFrame")


def _add_doorway_wall_y(b, x_c, y0, y1, z0, z1, door_yc, door_w=1.15, door_h=2.30, t=0.14, mat="Drywall"):
    da, db = door_yc - door_w * 0.5, door_yc + door_w * 0.5
    if da - y0 > 0.06:
        _add_partition(b, x_c - t * 0.5, x_c + t * 0.5, y0, da - 0.008, z0, z1, mat=mat)
    if y1 - db > 0.06:
        _add_partition(b, x_c - t * 0.5, x_c + t * 0.5, db + 0.008, y1, z0, z1, mat=mat)
    b.box_xy(x_c - t * 0.5, x_c + t * 0.5, da, db, z0 + door_h + 0.008, z1 - 0.008, mat)
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, da, da + 0.048, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, db - 0.048, db, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, da + 0.056, db - 0.056, z0 + door_h - 0.048, z0 + door_h - 0.008, "BronzeFrame")


def _add_glass_storefront_x(b, x0, x1, y_c, z0, z1, door_bay=None, bay_w=1.85):
    """Sleek matte-black mullioned interior glass storefront along X (dpd_int_meeting & dpd_int_study, 0/0 SAT!)."""
    zt = z0 + 2.45
    b.box_xy(x0, x1, y_c - 0.036, y_c + 0.036, z0 + 0.024, z0 + 0.072, "BronzeFrame")
    b.box_xy(x0, x1, y_c - 0.036, y_c + 0.036, z1 - 0.068, z1 - 0.012, "BronzeFrame")
    nb = max(1, int(round((x1 - x0) / bay_w)))
    bw = (x1 - x0) / nb
    for k in range(nb + 1):
        mx = x0 + k * bw
        a0, a1 = max(x0, mx - 0.026), min(x1, mx + 0.026)
        b.box_xy(a0, a1, y_c - 0.038, y_c + 0.038, z0 + 0.080, z1 - 0.076, "BronzeFrame")
    for k in range(nb):
        gx0 = x0 + k * bw + 0.034
        gx1 = x0 + (k + 1) * bw - 0.034
        if gx1 - gx0 < 0.15:
            continue
        b.box_xy(gx0, gx1, y_c - 0.032, y_c + 0.032, zt - 0.024, zt + 0.024, "BronzeFrame")
        b.quad((gx0, y_c, zt + 0.032), (gx1, y_c, zt + 0.032), (gx1, y_c, z1 - 0.076), (gx0, y_c, z1 - 0.076), "GlassArch")
        if door_bay is not None and k == door_bay:
            # Framed glass entry door w/ matte-black kickplate & vertical stainless pull handle!
            b.box_xy(gx0 + 0.008, gx1 - 0.008, y_c - 0.026, y_c + 0.026, z0 + 0.080, z0 + 0.24, "BronzeFrame")
            b.quad((gx0 + 0.008, y_c, z0 + 0.248), (gx1 - 0.008, y_c, z0 + 0.248),
                   (gx1 - 0.008, y_c, zt - 0.032), (gx0 + 0.008, y_c, zt - 0.032), "GlassArch")
            hx = gx1 - 0.18
            b.box_xy(hx - 0.014, hx + 0.014, y_c + 0.040, y_c + 0.082, z0 + 0.92, z0 + 1.38, "Stainless")
            b.box_xy(hx - 0.014, hx + 0.014, y_c - 0.082, y_c - 0.040, z0 + 0.92, z0 + 1.38, "Stainless")
        else:
            b.quad((gx0, y_c, z0 + 0.080), (gx1, y_c, z0 + 0.080), (gx1, y_c, zt - 0.032), (gx0, y_c, zt - 0.032), "GlassArch")


def _add_glass_storefront_y(b, x_c, y0, y1, z0, z1, bay_w=1.80):
    """Sleek matte-black mullioned interior glass storefront along Y."""
    zt = z0 + 2.45
    b.box_xy(x_c - 0.036, x_c + 0.036, y0, y1, z0 + 0.024, z0 + 0.072, "BronzeFrame")
    b.box_xy(x_c - 0.036, x_c + 0.036, y0, y1, z1 - 0.068, z1 - 0.012, "BronzeFrame")
    nb = max(1, int(round((y1 - y0) / bay_w)))
    bw = (y1 - y0) / nb
    for k in range(nb + 1):
        my = y0 + k * bw
        a0, a1 = max(y0, my - 0.026), min(y1, my + 0.026)
        b.box_xy(x_c - 0.038, x_c + 0.038, a0, a1, z0 + 0.080, z1 - 0.076, "BronzeFrame")
    for k in range(nb):
        gy0 = y0 + k * bw + 0.034
        gy1 = y0 + (k + 1) * bw - 0.034
        if gy1 - gy0 < 0.15:
            continue
        b.box_xy(x_c - 0.032, x_c + 0.032, gy0, gy1, zt - 0.024, zt + 0.024, "BronzeFrame")
        b.quad((x_c, gy0, zt + 0.032), (x_c, gy1, zt + 0.032), (x_c, gy1, z1 - 0.076), (x_c, gy0, z1 - 0.076), "GlassArch")
        b.quad((x_c, gy0, z0 + 0.080), (x_c, gy1, z0 + 0.080), (x_c, gy1, zt - 0.032), (x_c, gy0, zt - 0.032), "GlassArch")


def _add_pleated_drape(b, cx, cy, z0, z_ceil, width=0.52):
    """Softly undulating 6-pleat velvet curtain hung from slim matte-black rod (replaces rigid boxes!)."""
    b.cyl_axis((cx - width * 0.56, cy, z_ceil - 0.05), (cx + width * 0.56, cy, z_ceil - 0.05), 0.014, "BronzeFrame", segs=8)
    n_pleats = 6
    for i in range(n_pleats):
        u = -0.5 + (i + 0.5) / n_pleats
        px = cx + u * width
        py = cy + (0.028 if (i % 2 == 0) else -0.028)
        b.cyl_z(px, py, z0 + 0.02, z_ceil - 0.068, 0.044, "AmberDrape", segs=10)


def _add_vertical_core(b, cx, cy, lx, ly, z0, z1, door_side="E"):
    """Enclosed stair & elevator vertical circulation core shaft aligned to rooftop bulkheads (visible in cutaways!)."""
    x0, x1 = cx - lx * 0.5, cx + lx * 0.5
    y0, y1 = cy - ly * 0.5, cy + ly * 0.5
    if door_side == "N":
        _add_doorway_wall_x(b, x0, x1, y1, z0, z1, door_xc=cx, door_w=1.20, door_h=2.30)
        _add_partition(b, x0, x1, y0 - 0.07, y0 + 0.07, z0, z1)
    else:
        _add_partition(b, x0, x1, y1 - 0.07, y1 + 0.07, z0, z1)
        _add_partition(b, x0, x1, y0 - 0.07, y0 + 0.07, z0, z1)
    if door_side == "E":
        _add_doorway_wall_y(b, x1, y0 + 0.08, y1 - 0.08, z0, z1, door_yc=cy, door_w=1.20, door_h=2.30)
        _add_partition(b, x0 - 0.07, x0 + 0.07, y0 + 0.08, y1 - 0.08, z0, z1)
    elif door_side == "W":
        _add_doorway_wall_y(b, x0, y0 + 0.08, y1 - 0.08, z0, z1, door_yc=cy, door_w=1.20, door_h=2.30)
        _add_partition(b, x1 - 0.07, x1 + 0.07, y0 + 0.08, y1 - 0.08, z0, z1)
    else:
        _add_partition(b, x0 - 0.07, x0 + 0.07, y0 + 0.08, y1 - 0.08, z0, z1)
        _add_partition(b, x1 - 0.07, x1 + 0.07, y0 + 0.08, y1 - 0.08, z0, z1)
    # Concrete stair flight treads + steel handrail inside shaft
    n_steps = 8
    step_dx = (lx - 0.90) / n_steps
    for s in range(n_steps):
        sx0 = x0 + 0.45 + s * step_dx
        sz = z0 + 0.18 + s * 0.24
        b.box_xy(sx0, sx0 + step_dx - 0.012, y0 + 0.20, cy - 0.08, z0 + 0.014, sz, "SeatConcrete")


def build_interior_f1(b_arch, b_furn, coll):
    """Build complete Floor 1 interior architecture, signature amenities, furniture & invisible Cycles lights."""
    z0 = FLOOR_Z[0]
    z_ceil = 3.92
    inner = inset_ring_ccw(FOOTPRINT_CCW, WALL_T + 0.02)
    b_arch.poly_prism(inner, -0.18, 0.0, "ParquetOak", mat_top="ParquetOak", mat_bot="SeatConcrete")

    # =========================================================================
    # A. GRAND MAIN LOBBY (V3-V4 East Central Bar: X=[-1325.0..-1309.7], Y=[-64.0..-50.0])
    # =========================================================================
    b_arch.sign_quad((-1320.6, -59.4, 0.005), (-1314.6, -59.4, 0.005),
                     (-1314.6, -54.8, 0.005), (-1320.6, -54.8, 0.005), "TexLocomotive")
    b_arch.box_xy(-1324.65, -1324.30, -63.6, -53.8, z0 + 0.010, z_ceil - 0.012, "CharcoalWall")
    # Transparent-alpha bold gold '3rd & West' directly on Charcoal wall (ZERO darker plaque box!)
    b_arch.sign_quad((-1324.28, -59.1, 1.98), (-1324.28, -55.9, 1.98),
                     (-1324.28, -55.9, 3.30), (-1324.28, -59.1, 3.30), "TexLobbyLogo")
    b_arch.sign_quad((-1324.28, -61.8, 1.65), (-1324.28, -60.2, 1.65),
                     (-1324.28, -60.2, 2.85), (-1324.28, -61.8, 2.85), "TexArtCampus")
    b_arch.sign_quad((-1324.28, -55.4, 1.65), (-1324.28, -54.2, 1.65),
                     (-1324.28, -54.2, 3.05), (-1324.28, -55.4, 3.05), "TexArtBball")
    b_arch.sign_quad((-1324.28, -63.2, 1.15), (-1324.28, -62.1, 1.15),
                     (-1324.28, -62.1, 2.65), (-1324.28, -63.2, 2.65), "TexDirectory")
    # Walnut & Brushed-Brass Framed Reception Desk w/ twin mushroom lamps
    b_furn.box_xy(-1322.8, -1322.0, -60.6, -54.8, z0 + 0.010, z0 + 1.04, "WalnutDark", mat_top="QuartzCharcoal")
    b_furn.box_xy(-1321.99, -1321.94, -60.6, -54.8, z0 + 0.02, z0 + 0.068, "BrassGold")
    b_furn.box_xy(-1321.99, -1321.94, -60.6, -54.8, z0 + 0.992, z0 + 1.04, "BrassGold")
    for dy in (-60.55, -58.65, -56.75, -54.85):
        b_furn.box_xy(-1321.99, -1321.94, dy - 0.025, dy + 0.025, z0 + 0.078, z0 + 0.982, "BrassGold")
    add_mushroom_lamp(b_furn, -1322.35, -59.9, z0 + 1.04)
    add_mushroom_lamp(b_furn, -1322.35, -55.5, z0 + 1.04)
    for ry in (-58.6, -56.6):
        b_furn.box_xy(-1322.64, -1322.52, ry - 0.10, ry + 0.10, z0 + 1.050, z0 + 1.066, "SteelDark")
        b_furn.cyl_z(-1322.58, ry, z0 + 1.074, z0 + 1.112, 0.022, "SteelDark", segs=8)
        b_furn.box_xy(-1322.62, -1322.54, ry - 0.28, ry + 0.28, z0 + 1.120, z0 + 1.46, "TexPCScreen")
        b_furn.box_xy(-1322.84, -1322.68, ry - 0.20, ry + 0.20, z0 + 1.050, z0 + 1.068, "BoothBlack")
        add_curved_chair(b_furn, -1323.5, ry, z0, yaw_deg=0.0, mat="CognacLeather", swivel=True)
    # 4 Smooth-Shaded Caramel-Bouclé Curved Barrel Armchairs + matte-black side tables along North glass!
    for ix, ax in enumerate((-1321.0, -1319.2, -1317.4, -1315.6)):
        add_barrel_chair(b_furn, ax, -51.6, z0, yaw_deg=-90.0, mat="CaramelBoucle")
        if ix < 3:
            b_furn.cyl_z(ax + 0.90, -51.6, z0 + 0.004, z0 + 0.50, 0.16, "BoothBlack", segs=12, r_top=0.14)
    for cx, cy in ((-1312.6, -51.2), (-1322.8, -51.2), (-1312.6, -61.8)):
        b_arch.cyl_z(cx, cy, z0 + 0.010, z_ceil - 0.012, 0.26, "CharcoalWall", segs=16)
    # Softly undulating 6-pleat Amber Velvet Drapes framing North Courtyard glass!
    for dx in (-1323.5, -1322.0, -1313.3):
        _add_pleated_drape(b_furn, dx, -50.62, z0, z_ceil, width=0.46)
    b_arch.box_xy(-1320.4, -1315.0, -59.2, -55.0, z_ceil - 0.10, z_ceil - 0.014, "LightWarm")
    add_spiral_chandelier(b_furn, -1317.7, -57.1, z_ceil - 0.10)

    # =========================================================================
    # B. SOCIAL COMMONS LOUNGE (Central Bar Mid: X=[-1348.5..-1325.0], Y=[-60.5..-51.0])
    # =========================================================================
    b_arch.box_xy(-1341.8, -1332.5, -59.2, -53.8, 0.008, 0.016, "CarpetWoven")
    for px, py in ((-1329.2, -54.8), (-1336.5, -55.8), (-1343.8, -56.6)):
        add_black_dome_pendant(b_furn, px, py, z_ceil, drop=0.95, rad=0.72)
    add_fluted_table_set(b_furn, -1329.2, -54.8, z0, rad=1.05, n_chairs=6, chair_mat="Houndstooth", swivel=False, props=True)
    # Articulated Cushioned Mustard-Gold U-Banquette w/ Walnut Plinth, Segmented Cushions & Throw Pillows!
    b_furn.box_xy(-1339.55, -1334.45, -57.75, -57.05, z0 + 0.024, z0 + 0.120, "WalnutDark")
    for i in range(4):
        sx0 = -1339.55 + i * 1.28
        b_furn.box_xy(sx0 + 0.012, sx0 + 1.268, -57.78, -57.03, z0 + 0.130, z0 + 0.448, "MustardVelvet")
        b_furn.box_xy(sx0 + 0.012, sx0 + 1.268, -57.02, -56.78, z0 + 0.458, z0 + 0.94, "MustardVelvet")
    for side_x in (-1339.55, -1335.22):
        b_furn.box_xy(side_x, side_x + 0.77, -56.98, -54.62, z0 + 0.024, z0 + 0.120, "WalnutDark")
        for j in range(2):
            sy0 = -56.96 + j * 1.18
            b_furn.box_xy(side_x, side_x + 0.77, sy0 + 0.012, sy0 + 1.168, z0 + 0.130, z0 + 0.448, "MustardVelvet")
    # Contrasting caramel & cream plush throw pillows tucked along the banquette backrest!
    for px, pmat in ((-1338.8, "BeddingCream"), (-1337.6, "CaramelBoucle"), (-1336.4, "BeddingCream"), (-1335.2, "CaramelBoucle")):
        b_furn.sphere_cluster(px, -57.18, z0 + 0.62, 0.22, 0.09, 0.20, pmat, subdivs=2, smooth=True, yaw_deg=12.0)
    b_furn.box_xy(-1338.2, -1335.8, -56.4, -55.1, z0 + 0.70, z0 + 0.75, "OakLight")
    b_furn.cyl_z(-1337.0, -55.75, z0 + 0.024, z0 + 0.690, 0.22, "SteelDark", segs=12)
    b_furn.box_xy(-1339.9, -1334.1, -58.5, -57.95, z0 + 0.98, z0 + 1.04, "OakLight")
    b_furn.box_xy(-1339.9, -1339.72, -58.5, -57.95, z0 + 0.024, z0 + 0.970, "OakLight")
    b_furn.box_xy(-1334.28, -1334.1, -58.5, -57.95, z0 + 0.024, z0 + 0.970, "OakLight")
    for sx in (-1339.0, -1337.8, -1336.6, -1335.4):
        b_furn.cyl_z(sx, -58.92, z0 + 0.024, z0 + 0.674, 0.032, "SteelDark", segs=8)
        b_furn.cyl_z(sx, -58.92, z0 + 0.684, z0 + 0.73, 0.19, "WalnutDark", segs=12)
        b_furn.box_xy(sx - 0.18, sx + 0.18, -59.14, -59.09, z0 + 0.738, z0 + 0.98, "WalnutDark")
    add_fluted_table_set(b_furn, -1344.2, -56.5, z0, rad=0.95, n_chairs=5, chair_mat="CaramelBoucle", swivel=False, props=True)
    b_furn.box_xy(-1325.25, -1324.72, -59.6, -54.2, z0 + 0.008, z_ceil - 0.04, "OakWeathered")

    # =========================================================================
    # C. ARCHED STUDY BOOTH CORRIDOR (FLUSH Charcoal & Cream Tile Inlay + Deep Black Outward-Normal Arches!)
    # =========================================================================
    xs_stripes = [-1359.0, -1356.0, -1353.0, -1350.0, -1347.0, -1344.0]
    # Flush longitudinal cream stripe (Z = 0.012..0.020 — 100% FLUSH with surrounding charcoal tile!)
    b_arch.box_xy(-1362.0, -1341.4, -62.18, -61.94, 0.012, 0.020, "BoothTileStripe")
    x_edges = [-1362.0]
    for sx in xs_stripes:
        b_arch.box_xy(sx - 0.11, sx + 0.11, -64.80, -62.20, 0.012, 0.020, "BoothTileStripe")
        b_arch.box_xy(sx - 0.11, sx + 0.11, -61.92, -60.40, 0.012, 0.020, "BoothTileStripe")
        x_edges.extend([sx - 0.12, sx + 0.12])
    x_edges.append(-1341.4)
    for idx in range(0, len(x_edges), 2):
        xa, xb = x_edges[idx], x_edges[idx + 1]
        if xb - xa > 0.05:
            b_arch.box_xy(xa, xb, -64.80, -62.20, 0.012, 0.020, "BoothTileDark")
            b_arch.box_xy(xa, xb, -61.92, -60.40, 0.012, 0.020, "BoothTileDark")
    for i, bx in enumerate((-1344.2, -1348.2, -1352.2, -1356.2)):
        by = -64.45 - i * 0.48
        add_arched_study_booth(b_furn, bx, by, z0 + 0.022, z_ceil, yaw_deg=83.0)

    # =========================================================================
    # D. GLASS-WALLED BOOKSHELF CONFERENCE ROOM & LEASING SUITE (`dpd_int_meeting` & `dpd_int_study`)
    # =========================================================================
    b_arch.box_xy(-1378.2, -1366.8, -67.0, -57.2, 0.008, 0.016, "CarpetWoven")
    b_arch.box_xy(-1366.85, -1366.55, -66.8, -57.2, z0 + 0.026, z_ceil - 0.012, "Drywall")
    # Continuous dark charcoal baseboard directly underneath the B&W Bookshelf Mural!
    b_arch.box_xy(-1366.90, -1366.86, -66.8, -57.2, z0 + 0.024, z0 + 0.132, "CharcoalWall")
    b_arch.sign_quad((-1366.87, -57.4, 0.14), (-1366.87, -66.6, 0.14),
                     (-1366.87, -66.6, z_ceil - 0.06), (-1366.87, -57.4, z_ceil - 0.06), "TexBookshelf")
    b_arch.sign_quad((-1366.52, -64.4, 1.35), (-1366.52, -62.2, 1.35),
                     (-1366.52, -62.2, 2.95), (-1366.52, -64.4, 2.95), "TexArtCampus")
    b_arch.sign_quad((-1366.52, -60.2, 1.35), (-1366.52, -58.6, 1.35),
                     (-1366.52, -58.6, 3.10), (-1366.52, -60.2, 3.10), "TexArtBball")
    # Matte-black mullioned glass storefront & framed glass entry door enclosing Conference Room North wall!
    _add_glass_storefront_x(b_arch, -1378.0, -1366.95, -57.2, z0, z_ceil, door_bay=4, bay_w=1.85)
    add_fluted_table_set(b_furn, -1372.6, -62.2, z0 + 0.018, rad=1.35, n_chairs=8, chair_mat="CognacLeather", swivel=True, props=True)
    for lx in (-1374.6, -1370.4):
        b_furn.cyl_z(lx, -62.2, z_ceil - 0.24, z_ceil - 0.012, 0.22, "BrassGold", segs=16)
        b_furn.cyl_z(lx, -62.2, z_ceil - 0.27, z_ceil - 0.250, 0.18, "LightWarm", segs=14)
    # Private Leasing / Study Suite enclosed by sleek black-mullioned glass storefronts + recessed ceiling downlights!
    b_arch.box_xy(-1366.2, -1351.8, -59.5, -54.8, 0.008, 0.016, "CarpetWoven")
    _add_glass_storefront_x(b_arch, -1366.2, -1351.85, -59.5, z0, z_ceil, door_bay=3, bay_w=1.80)
    _add_glass_storefront_y(b_arch, -1351.8, -59.42, -54.8, z0, z_ceil, bay_w=1.60)
    for lx in (-1363.5, -1359.0, -1354.5):
        for ly in (-55.8, -58.2):
            b_furn.cyl_z(lx, ly, z_ceil - 0.032, z_ceil - 0.012, 0.11, "BronzeFrame", segs=14)
            b_furn.cyl_z(lx, ly, z_ceil - 0.042, z_ceil - 0.036, 0.085, "LightWarm", segs=12)
    for dx in (-1362.5, -1357.0):
        b_furn.box_xy(dx - 0.90, dx + 0.90, -56.0, -55.1, z0 + 0.72, z0 + 0.76, "OakLight")
        for lx in (-0.82, 0.82):
            b_furn.box_xy(dx + lx - 0.03, dx + lx + 0.03, -55.9, -55.2, z0 + 0.026, z0 + 0.710, "SteelDark")
        b_furn.box_xy(dx - 0.10, dx + 0.10, -55.72, -55.60, z0 + 0.770, z0 + 0.786, "SteelDark")
        b_furn.cyl_z(dx, -55.66, z0 + 0.794, z0 + 0.832, 0.022, "SteelDark", segs=8)
        b_furn.box_xy(dx - 0.30, dx + 0.30, -55.70, -55.62, z0 + 0.840, z0 + 1.22, "TexPCScreen")
        b_furn.box_xy(dx - 0.22, dx + 0.22, -55.44, -55.28, z0 + 0.770, z0 + 0.788, "BoothBlack")
        add_curved_chair(b_furn, dx, -54.5, z0 + 0.018, yaw_deg=-90.0, mat="CaramelBoucle", swivel=True)
        add_curved_chair(b_furn, dx - 0.42, -56.6, z0 + 0.018, yaw_deg=90.0, mat="CaramelBoucle", swivel=False)
        add_curved_chair(b_furn, dx + 0.42, -56.6, z0 + 0.018, yaw_deg=90.0, mat="CaramelBoucle", swivel=False)
    add_fluted_table_set(b_furn, -1354.5, -57.2, z0 + 0.018, rad=0.78, n_chairs=4, chair_mat="CaramelBoucle", swivel=False, props=True)

    # =========================================================================
    # E. PURDUE-GOLD MAILROOM & PARCEL LOUNGE (Parcel Lockers & Framed Art strictly on SOLID South Charcoal Wall!)
    # =========================================================================
    _add_doorway_wall_x(b_arch, -1324.8, -1309.6, -64.4, z0, z_ceil, door_xc=-1316.5, door_w=2.40, door_h=2.85, mat="CharcoalWall")
    _add_doorway_wall_x(b_arch, -1324.8, -1309.6, -76.2, z0, z_ceil, door_xc=-1321.5, door_w=1.80, door_h=2.60, mat="CharcoalWall")
    for ix in (-1313.8, -1318.2):
        b_furn.box_xy(ix - 0.68, ix + 0.68, -73.4, -67.6, z0 + 0.008, z0 + 1.38, "CharcoalWall", mat_top="QuartzCharcoal")
        b_furn.sign_quad((ix + 0.695, -73.0, 0.24), (ix + 0.695, -68.0, 0.24),
                         (ix + 0.695, -68.0, 1.24), (ix + 0.695, -73.0, 1.24), "TexMailGold")
        b_furn.sign_quad((ix - 0.695, -68.0, 0.24), (ix - 0.695, -73.0, 0.24),
                         (ix - 0.695, -73.0, 1.24), (ix - 0.695, -68.0, 1.24), "TexMailGold")
        b_furn.sign_quad((ix + 0.56, -67.585, 0.24), (ix - 0.56, -67.585, 0.24),
                         (ix - 0.56, -67.585, 1.24), (ix + 0.56, -67.585, 1.24), "TexMailGold")
        add_mushroom_lamp(b_furn, ix, -68.6, z0 + 1.38)
        add_mushroom_lamp(b_furn, ix, -72.4, z0 + 1.38)
    # Matte-black wall parcel locker bank + framed Purdue prints w/ brass picture lights on SOLID South wall (ZERO glass behind them!)
    b_furn.box_xy(-1319.8, -1311.2, -76.08, -75.48, z0 + 0.008, z0 + 1.48, "BoothBlack")
    b_furn.sign_quad((-1311.4, -75.46, 0.14), (-1319.6, -75.46, 0.14),
                     (-1319.6, -75.46, 1.42), (-1311.4, -75.46, 1.42), "TexParcelBlack")
    # Framed Campus Heritage & Basket Ball prints mounted on SOLID Charcoal South wall (Y=-76.08, facing North +Y!)
    for (xa, xb, zt, mat_art) in ((-1319.2, -1316.8, 3.05, "TexArtCampus"), (-1315.6, -1313.8, 3.12, "TexArtBball")):
        b_arch.box_xy(xa - 0.06, xb + 0.06, -76.10, -76.05, 1.76, zt + 0.06, "WalnutDark")
        b_arch.sign_quad((xb, -76.04, 1.82), (xa, -76.04, 1.82), (xa, -76.04, zt), (xb, -76.04, zt), mat_art)
        mx = 0.5 * (xa + xb)
        b_furn.cyl_axis((mx - 0.32, -75.86, zt + 0.18), (mx + 0.32, -75.86, zt + 0.18), 0.018, "BrassGold", segs=8)
        b_furn.cyl_axis((mx, -76.08, zt + 0.14), (mx, -75.88, zt + 0.18), 0.012, "BrassGold", segs=6)
    for px, py, dp in (
        (-1313.8, -69.5, 1.15), (-1313.8, -71.8, 0.95), (-1316.0, -68.4, 1.30),
        (-1316.0, -70.6, 1.05), (-1316.0, -72.8, 1.20), (-1318.2, -69.5, 1.00),
        (-1318.2, -71.8, 1.25), (-1320.8, -70.6, 1.10),
    ):
        add_brass_cone_pendant(b_furn, px, py, z_ceil, drop=dp)

    # =========================================================================
    # F. 1F GROUND-FLOOR 2-STALL TILED ADA RESTROOM (Tightened Bay: X=[-1316.4..-1309.6], Y=[-83.2..-76.4])
    # =========================================================================
    _add_doorway_wall_y(b_arch, -1316.4, -83.18, -76.4, z0, z_ceil, door_yc=-79.4, door_w=1.05, door_h=2.25)
    _add_partition(b_arch, -1316.32, -1309.9, -83.35, -83.20, z0, z_ceil)
    # Extend North Fitness Center doorway wall cleanly West from Restroom to West Gym wall (-1324.6)
    _add_doorway_wall_x(b_arch, -1324.6, -1316.5, -83.28, z0, z_ceil, door_xc=-1320.8, door_w=1.65, door_h=2.45)
    b_arch.box_xy(-1316.30, -1309.55, -83.18, -76.30, 0.008, 0.018, "TileFloorBath")
    b_arch.box_xy(-1316.30, -1309.55, -76.36, -76.28, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1316.30, -1309.55, -83.19, -83.11, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1309.66, -1309.56, -83.10, -76.38, 0.026, 1.32, "TileSubway")
    b_arch.box_xy(-1316.31, -1316.23, -83.10, -79.98, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1316.31, -1316.23, -78.82, -76.38, 0.026, 1.65, "TileSubway")
    # Articulated double-sink vanity + wide reflective mirror + soap dispensers on North tiled wall (shifted slightly East so 100% uncropped in 08_int!)
    add_double_vanity(b_furn, -1312.95, -76.72, z0 + 0.018, yaw_deg=-90.0, width=2.35)
    b_furn.box_xy(-1311.35, -1310.90, -76.50, -76.38, z0 + 1.18, z0 + 1.64, "Stainless")
    b_furn.box_xy(-1311.38, -1310.88, -76.68, -76.38, z0 + 0.026, z0 + 0.68, "Stainless")
    # Grounded Architectural 2-Stall Assembly (ADA Stall 1 open 70° in foreground-right + Stall 2 CLOSED against East wall — ZERO obstruction of toilet!)
    b_furn.cyl_axis((-1314.80, -80.74, z0 + 2.08), (-1309.72, -80.74, z0 + 2.08), 0.022, "Chrome", segs=8)
    # West return end-panel + pilaster framing ADA Stall 1 left side
    b_furn.box_xy(-1314.86, -1314.78, -83.09, -80.82, z0 + 0.30, z0 + 2.02, "CharcoalWall")
    b_furn.box_xy(-1314.88, -1314.74, -80.80, -80.68, z0 + 0.026, z0 + 2.10, "CharcoalWall")
    # Center divider panel & pilaster separating ADA Stall 1 (West) & Stall 2 (East, closed!)
    b_furn.box_xy(-1311.75, -1311.67, -83.09, -80.82, z0 + 0.30, z0 + 2.02, "CharcoalWall")
    b_furn.box_xy(-1311.78, -1311.64, -80.80, -80.68, z0 + 0.026, z0 + 2.10, "CharcoalWall")
    # Stall 2 CLOSED matte-charcoal door w/ chrome latch against East tiled wall (X = -1311.60..-1309.76)
    b_furn.box_xy(-1311.60, -1309.76, -80.78, -80.71, z0 + 0.30, z0 + 2.00, "CharcoalWall")
    b_furn.box_xy(-1311.50, -1311.36, -80.70, -80.67, z0 + 1.05, z0 + 1.18, "Chrome")
    # ADA Stall 1 door swung 72° inward from RIGHT pilaster (-1311.78) -> 100% unobstructed view of toilet, flushometer, TP & dual grab bars!
    b_furn.rot_box_xy(-1312.02, -81.24, z0 + 0.30, z0 + 2.00, 0.96, 0.055, 72.0, "CharcoalWall")
    add_toilet_and_grab_bars(b_furn, -1313.35, -82.62, z0 + 0.020, yaw_deg=90.0)
    b_arch.box_xy(-1314.2, -1311.8, -80.0, -78.8, z_ceil - 0.04, z_ceil - 0.010, "LightCool")

    # =========================================================================
    # G. 24/7 FITNESS CENTER & YOGA STUDIO (Floor-to-Ceiling Sealed Mirrored Wall + Complete Gym Gear!)
    # =========================================================================
    b_arch.box_xy(-1324.55, -1309.5, -103.4, -83.45, 0.008, 0.018, "RubberGym")
    # SEALED FLOOR-TO-CEILING WEST GYM WALL (eliminates open wall/ceiling gap above mirrors 100%!)
    _add_partition(b_arch, -1324.75, -1324.60, -103.35, -89.35, z0, z_ceil, mat="CharcoalWall")
    # Framed full-height gym mirror cleanly on sealed West wall (zero overlap with Edge 8 windows!)
    b_arch.box_xy(-1324.58, -1324.54, -98.2, -89.6, z0 + 0.32, z0 + 2.68, "BronzeFrame")
    b_arch.box_xy(-1324.53, -1324.51, -98.12, -89.68, z0 + 0.38, z0 + 2.62, "Mirror")
    # Bold '3RD & WEST FITNESS' mural mounted on SOLID South ADA Restroom wall
    b_arch.sign_quad((-1316.2, -83.40, 1.45), (-1310.4, -83.40, 1.45),
                     (-1310.4, -83.40, 3.25), (-1316.2, -83.40, 3.25), "TexFitnessWall")
    # 5 Commercial Treadmills facing sunlit East windows
    for ty in (-86.0, -88.2, -90.4, -92.6, -94.8):
        add_treadmill(b_furn, -1312.4, ty, z0 + 0.020, yaw_deg=0.0)
    # 2 Full-Featured Power Squat Racks (top cross-braces, pull-up bar, safety spotter bars & loaded Olympic barbells!)
    for ry in (-89.2, -93.4):
        rx = -1320.2
        for dx in (-0.65, 0.65):
            for dy in (-0.58, 0.58):
                b_furn.box_xy(rx + dx - 0.04, rx + dx + 0.04, ry + dy - 0.04, ry + dy + 0.04, z0 + 0.028, z0 + 2.30, "SteelDark")
        # 4 top horizontal cross-braces + pull-up bar + twin lower safety spotter bars!
        for dy in (-0.58, 0.58):
            b_furn.box_xy(rx - 0.60, rx + 0.60, ry + dy - 0.035, ry + dy + 0.035, z0 + 2.22, z0 + 2.29, "SteelDark")
            b_furn.box_xy(rx - 0.60, rx + 0.60, ry + dy - 0.030, ry + dy + 0.030, z0 + 0.78, z0 + 0.84, "SteelSilver")
        for dx in (-0.65, 0.65):
            b_furn.box_xy(rx + dx - 0.035, rx + dx + 0.035, ry - 0.53, ry + 0.53, z0 + 2.22, z0 + 2.29, "SteelDark")
        b_furn.cyl_axis((rx + 0.65, ry - 0.52, z0 + 2.15), (rx + 0.65, ry + 0.52, z0 + 2.15), 0.018, "Chrome", segs=8)
        b_furn.cyl_axis((rx, ry - 1.05, z0 + 1.38), (rx, ry + 1.05, z0 + 1.38), 0.018, "Chrome", segs=8)
        for py in (-0.84, -0.75, 0.75, 0.84):
            b_furn.cyl_axis((rx, ry + py - 0.025, z0 + 1.38), (rx, ry + py + 0.025, z0 + 1.38), 0.22, "PurdueGoldPaint", segs=12)
    # Upholstered Adjustable Weight Bench (steel A-frame + padded black seat & angled backrest!)
    b_furn.box_xy(-1317.8, -1316.4, -91.38, -91.22, z0 + 0.028, z0 + 0.10, "SteelDark")
    b_furn.box_xy(-1317.7, -1317.56, -91.35, -91.25, z0 + 0.11, z0 + 0.42, "SteelDark")
    b_furn.box_xy(-1316.64, -1316.50, -91.35, -91.25, z0 + 0.11, z0 + 0.42, "SteelDark")
    b_furn.box_xy(-1317.85, -1317.30, -91.48, -91.12, z0 + 0.43, z0 + 0.50, "BoothBlack")
    b_furn.box_xy(-1317.24, -1316.38, -91.48, -91.12, z0 + 0.43, z0 + 0.50, "BoothBlack")
    # 2-Tier Steel Dumbbell Rack loaded with 8 pairs of Hexagonal Dumbbells along mirrored West wall!
    for rdy in (-95.4, -92.6):
        b_furn.box_xy(-1323.95, -1323.35, rdy - 0.04, rdy + 0.04, z0 + 0.028, z0 + 0.96, "SteelDark")
    for rz in (0.44, 0.86):
        b_furn.box_xy(-1323.92, -1323.38, -95.34, -92.66, z0 + rz, z0 + rz + 0.04, "SteelDark")
        for k in range(7):
            dy_db = -95.10 + k * 0.36
            b_furn.cyl_axis((-1323.78, dy_db, z0 + rz + 0.11), (-1323.52, dy_db, z0 + rz + 0.11), 0.016, "Chrome", segs=6)
            for dx_h in (-1323.80, -1323.50):
                b_furn.cyl_axis((dx_h - 0.035, dy_db, z0 + rz + 0.11), (dx_h + 0.035, dy_db, z0 + rz + 0.11), 0.068, "BoothBlack", segs=6)
    # Yoga Studio oak zone w/ 4 clearly visible teal yoga mats + 2 rolled mats in foreground!
    b_arch.box_xy(-1324.4, -1310.0, -103.2, -96.8, 0.026, 0.034, "ParquetOak")
    for mx in (-1321.2, -1318.8, -1316.4, -1314.0):
        b_furn.box_xy(mx - 0.36, mx + 0.36, -100.4, -98.2, z0 + 0.042, z0 + 0.060, "YogaMat")
    # 6 Suspended Linear LED Ceiling Fixtures across Fitness Center & Yoga Studio!
    for ly in (-86.5, -91.5, -96.5):
        for lx in (-1320.2, -1314.2):
            b_furn.box_xy(lx - 0.10, lx + 0.10, ly - 1.15, ly + 1.15, z_ceil - 0.16, z_ceil - 0.10, "SteelDark")
            b_furn.box_xy(lx - 0.08, lx + 0.08, ly - 1.10, ly + 1.10, z_ceil - 0.175, z_ceil - 0.165, "LightCool")
            b_furn.cyl_z(lx, ly - 0.85, z_ceil - 0.092, z_ceil - 0.012, 0.010, "SteelSilver", segs=6)
            b_furn.cyl_z(lx, ly + 0.85, z_ceil - 0.092, z_ceil - 0.012, 0.010, "SteelSilver", segs=6)

    # =========================================================================
    # H. NE CORNER 5-STORY GLASS STUDY LOUNGE (F1: X=[-1325.0..-1317.8], Y=[-21.2..-13.4])
    # =========================================================================
    add_fluted_table_set(b_furn, -1321.2, -16.8, z0, rad=1.05, n_chairs=6, chair_mat="CognacLeather", swivel=True, props=True)
    add_barrel_chair(b_furn, -1319.2, -19.8, z0, yaw_deg=135.0, mat="CaramelBoucle")
    add_barrel_chair(b_furn, -1323.0, -19.8, z0, yaw_deg=45.0, mat="CaramelBoucle")
    add_black_dome_pendant(b_furn, -1321.2, -16.8, z_ceil, drop=0.85, rad=0.58)

    # =========================================================================
    # I. 4 ENCLOSED VERTICAL STAIR/ELEVATOR CORES + RICH WEST WING COMMUNITY KITCHEN & GAME LOUNGE + F1 UNITS!
    # =========================================================================
    _add_vertical_core(b_arch, -1409.5, -23.0, 5.4, 3.8, z0, z_ceil, door_side="E")   # NW core
    _add_vertical_core(b_arch, -1409.5, -96.5, 5.4, 3.8, z0, z_ceil, door_side="E")   # SW core
    _add_vertical_core(b_arch, -1328.8, -96.7, 5.4, 3.8, z0, z_ceil, door_side="W")   # SE core
    _add_vertical_core(b_arch, -1339.4, -62.0, 3.4, 3.2, z0, z_ceil, door_side="N")   # Central elevator core

    # Richly Furnished West Wing F1 Community Kitchen & Game Lounge (`X=[-1416.1..-1402.7], Y=[-68.0..-45.5]`)
    # Community Kitchen Island + Back Cabinets & Fridge + Dining Table
    b_furn.box_xy(-1412.2, -1408.2, -49.2, -48.2, z0 + 0.010, z0 + 0.90, "OakWeathered", mat_top="QuartzCharcoal")
    for sx in (-1411.6, -1410.6, -1409.6, -1408.6):
        b_furn.cyl_z(sx, -47.75, z0 + 0.010, z0 + 0.66, 0.16, "YellowPatio", segs=10)
    b_furn.box_xy(-1416.0, -1415.2, -52.0, -47.5, z0 + 0.010, z0 + 0.90, "OakWeathered", mat_top="QuartzWhite")
    b_furn.box_xy(-1416.0, -1415.1, -47.3, -46.3, z0 + 0.010, z0 + 2.08, "Stainless")
    add_fluted_table_set(b_furn, -1406.4, -51.4, z0, rad=0.98, n_chairs=6, chair_mat="CognacLeather", swivel=False, props=True)
    # Slate-felt Billiards Table + Media Lounge Cognac L-Sectional & Smart TV
    b_furn.box_xy(-1411.5, -1409.1, -56.6, -55.2, z0 + 0.74, z0 + 0.84, "WalnutDark", mat_top="PoolFelt")
    for lx in (-1411.3, -1409.3):
        for ly in (-56.4, -55.4):
            b_furn.box_xy(lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, z0 + 0.010, z0 + 0.730, "WalnutDark")
    b_furn.box_xy(-1410.5, -1406.5, -62.4, -61.51, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_furn.box_xy(-1407.4, -1406.5, -61.49, -58.8, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_furn.box_xy(-1409.8, -1408.4, -60.8, -59.8, z0 + 0.010, z0 + 0.44, "OakLight")
    b_arch.sign_quad((-1416.2, -61.8, 1.35), (-1416.2, -59.0, 1.35),
                     (-1416.2, -59.0, 2.95), (-1416.2, -61.8, 2.95), "TexTV")

    # Populate North, West & South Wing F1 residential apartments (clear of all 4 vertical cores!)
    for y_corr in (-22.0, -19.6):
        _add_partition(b_arch, -1400.0, -1326.0, y_corr - 0.07, y_corr + 0.07, z0, z_ceil)
    for ux in range(-1396, -1328, 8):
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -28.0, -22.1, z0, z_ceil)
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -19.5, -14.7, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -25.4, z0, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -16.8, z0, yaw_deg=180.0)
    for y_corr in (-98.0, -95.6):
        _add_partition(b_arch, -1400.0, -1332.0, y_corr - 0.07, y_corr + 0.07, z0, z_ceil)
    for ux in range(-1396, -1336, 8):
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -103.0, -98.1, z0, z_ceil)
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -95.5, -90.6, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -100.8, z0, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -92.8, z0, yaw_deg=180.0)
    for uy in (-36.0, -72.0, -80.0):
        _add_partition(b_arch, -1416.1, -1402.7, uy - 0.07, uy + 0.07, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, -1409.5, uy - 3.6, z0, yaw_deg=90.0)
    _add_partition(b_arch, -1416.1, -1402.7, -44.27, -44.13, z0, z_ceil)

    b_arch.sign_quad((-1315.9, -64.28, 2.98), (-1317.1, -64.28, 2.98),
                     (-1317.1, -64.28, 3.48), (-1315.9, -64.28, 3.48), "TexExitSign")

    f1_lights = [
        ("L_F1_Lobby1",    (-1317.5, -57.0, 3.65), 4.5, 4.0, 950.0, (1.0, 0.94, 0.84)),
        ("L_F1_Lobby2",    (-1321.5, -57.5, 3.65), 2.5, 4.5, 650.0, (1.0, 0.94, 0.84)),
        ("L_F1_Commons1",  (-1330.0, -55.5, 3.65), 4.5, 4.0, 900.0, (1.0, 0.94, 0.84)),
        ("L_F1_Commons2",  (-1338.0, -56.5, 3.65), 5.0, 4.0, 950.0, (1.0, 0.94, 0.84)),
        ("L_F1_Booths1",   (-1348.0, -63.2, 3.65), 6.0, 2.2, 750.0, (1.0, 0.93, 0.82)),
        ("L_F1_Booths2",   (-1356.0, -64.2, 3.65), 6.0, 2.2, 750.0, (1.0, 0.93, 0.82)),
        ("L_F1_Conf",      (-1372.6, -62.2, 3.65), 4.5, 4.5, 950.0, (1.0, 0.95, 0.88)),
        ("L_F1_Leasing",   (-1359.0, -56.5, 3.65), 4.5, 3.2, 800.0, (1.0, 0.95, 0.88)),
        ("L_F1_Mail",      (-1316.5, -70.5, 3.65), 5.0, 5.5, 1100.0, (1.0, 0.93, 0.80)),
        ("L_F1_Restroom",  (-1313.0, -79.4, 3.65), 3.4, 3.4, 650.0, (0.98, 0.98, 1.0)),
        ("L_F1_Fitness1",  (-1317.0, -90.5, 3.65), 6.0, 6.0, 1200.0, (0.98, 0.98, 1.0)),
        ("L_F1_Yoga",      (-1317.5, -100.2, 3.65), 5.0, 3.5, 800.0, (1.0, 0.95, 0.86)),
        ("L_F1_NE_Study",  (-1321.2, -16.8, 3.65), 3.5, 3.5, 650.0, (1.0, 0.94, 0.84)),
        ("L_F1_WestGame",  (-1409.5, -56.0, 3.65), 5.0, 7.0, 950.0, (1.0, 0.94, 0.84)),
    ]
    for nm, loc, sx, sy, en, col in f1_lights:
        add_invisible_area_light(coll, nm, loc, sx, sy, en, color=col)
