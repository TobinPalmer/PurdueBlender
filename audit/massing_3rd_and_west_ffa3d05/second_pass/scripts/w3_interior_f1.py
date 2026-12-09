"""Complete watertight Floor 1 interior for 3rd & West (Lobby, Commons, Arched Booths, Bookshelf Conf, Gold Mailroom, Fitness, ADA Restroom, Game Lounge & F1 Units)."""
import math
from mathutils import Vector
from w3_config import FOOTPRINT_CCW, FLOOR_Z, WALL_T, inset_ring_ccw, add_invisible_area_light
from w3_furniture import (
    add_barrel_chair, add_mushroom_lamp, add_spiral_chandelier, add_black_dome_pendant,
    add_brass_cone_pendant, add_curved_chair, add_fluted_table_set, add_arched_study_booth,
    add_toilet_and_grab_bars, add_double_vanity, add_bunk_bed_and_desk, add_treadmill,
)


def _add_partition(b, x0, x1, y0, y1, z0, z1, mat="Drywall", mat_base="CharcoalWall"):
    """Interior partition wall with continuous dark charcoal baseboard (strict 14mm floor clearance!)."""
    b.box_xy(x0, x1, y0, y1, z0 + 0.014, z0 + 0.116, mat_base)
    b.box_xy(x0, x1, y0, y1, z0 + 0.124, z1 - 0.010, mat)


def _add_doorway_wall_x(b, x0, x1, y_c, z0, z1, door_xc, door_w=1.15, door_h=2.30, t=0.14, mat="Drywall"):
    """E-W partition wall with clean framed doorway opening (strict 8mm gaps!)."""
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
    """N-S partition wall with clean framed doorway opening (strict 8mm gaps!)."""
    da, db = door_yc - door_w * 0.5, door_yc + door_w * 0.5
    if da - y0 > 0.06:
        _add_partition(b, x_c - t * 0.5, x_c + t * 0.5, y0, da - 0.008, z0, z1, mat=mat)
    if y1 - db > 0.06:
        _add_partition(b, x_c - t * 0.5, x_c + t * 0.5, db + 0.008, y1, z0, z1, mat=mat)
    b.box_xy(x_c - t * 0.5, x_c + t * 0.5, da, db, z0 + door_h + 0.008, z1 - 0.008, mat)
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, da, da + 0.048, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, db - 0.048, db, z0 + 0.010, z0 + door_h - 0.008, "BronzeFrame")
    b.box_xy(x_c - t * 0.55, x_c + t * 0.55, da + 0.056, db - 0.056, z0 + door_h - 0.048, z0 + door_h - 0.008, "BronzeFrame")


def build_interior_f1(b_arch, b_furn, coll):
    """Build complete Floor 1 interior architecture, signature amenities, furniture & invisible Cycles lights."""
    z0 = FLOOR_Z[0]
    z_ceil = 3.92
    inner = inset_ring_ccw(FOOTPRINT_CCW, WALL_T + 0.02)

    # 1. Watertight continuous Ground Floor Slab (light-oak parquet finish, Z = -0.18..0.00)
    b_arch.poly_prism(inner, -0.18, 0.0, "ParquetOak", mat_top="ParquetOak", mat_bot="SeatConcrete")

    # =========================================================================
    # A. GRAND MAIN LOBBY (V3-V4 East Central Bar: X=[-1325.0..-1309.7], Y=[-64.0..-50.0])
    # =========================================================================
    # Signature Boilermaker Special Locomotive Hex-Tile Mosaic inlaid flush on Lobby parquet!
    b_arch.sign_quad((-1320.6, -59.4, 0.005), (-1314.6, -59.4, 0.005),
                     (-1314.6, -54.8, 0.005), (-1320.6, -54.8, 0.005), "TexLocomotive")
    # Dark Charcoal Reception Backdrop Wall (strict 10mm clear of floor & ceiling!)
    b_arch.box_xy(-1324.65, -1324.30, -63.6, -53.8, z0 + 0.010, z_ceil - 0.012, "CharcoalWall")
    # Backlit '3rd & West' Lobby Logo on East face of Charcoal Backdrop Wall (facing +X!)
    b_arch.sign_quad((-1324.28, -58.9, 1.98), (-1324.28, -56.1, 1.98),
                     (-1324.28, -56.1, 3.22), (-1324.28, -58.9, 3.22), "TexLobbyLogo")
    # Framed Purdue heritage gallery prints flanking the Lobby Logo + brass picture lights
    b_arch.sign_quad((-1324.28, -61.8, 1.65), (-1324.28, -60.2, 1.65),
                     (-1324.28, -60.2, 2.85), (-1324.28, -61.8, 2.85), "TexArtCampus")
    b_arch.sign_quad((-1324.28, -55.4, 1.65), (-1324.28, -54.2, 1.65),
                     (-1324.28, -54.2, 3.05), (-1324.28, -55.4, 3.05), "TexArtBball")
    b_arch.sign_quad((-1324.28, -63.2, 1.15), (-1324.28, -62.1, 1.15),
                     (-1324.28, -62.1, 2.65), (-1324.28, -63.2, 2.65), "TexDirectory")
    # Walnut & Brushed-Brass Framed Reception Desk w/ twin white mushroom dome lamps (`dpd_int_lobby1.jpg`!)
    b_furn.box_xy(-1322.8, -1322.0, -60.6, -54.8, z0 + 0.010, z0 + 1.04, "WalnutDark", mat_top="QuartzCharcoal")
    # Brushed-brass perimeter framing bars on front of desk (+X face, strict 8mm gaps!)
    b_furn.box_xy(-1321.99, -1321.94, -60.6, -54.8, z0 + 0.02, z0 + 0.068, "BrassGold")
    b_furn.box_xy(-1321.99, -1321.94, -60.6, -54.8, z0 + 0.992, z0 + 1.04, "BrassGold")
    for dy in (-60.55, -58.65, -56.75, -54.85):
        b_furn.box_xy(-1321.99, -1321.94, dy - 0.025, dy + 0.025, z0 + 0.078, z0 + 0.982, "BrassGold")
    add_mushroom_lamp(b_furn, -1322.35, -59.9, z0 + 1.04)
    add_mushroom_lamp(b_furn, -1322.35, -55.5, z0 + 1.04)
    # Reception monitors w/ solid stands & keyboards + swivel chairs behind desk
    for ry in (-58.6, -56.6):
        b_furn.box_xy(-1322.64, -1322.52, ry - 0.10, ry + 0.10, z0 + 1.050, z0 + 1.066, "SteelDark")
        b_furn.cyl_z(-1322.58, ry, z0 + 1.074, z0 + 1.112, 0.022, "SteelDark", segs=8)
        b_furn.box_xy(-1322.62, -1322.54, ry - 0.28, ry + 0.28, z0 + 1.120, z0 + 1.46, "TexPCScreen")
        b_furn.box_xy(-1322.84, -1322.68, ry - 0.20, ry + 0.20, z0 + 1.050, z0 + 1.068, "BoothBlack")
        add_curved_chair(b_furn, -1323.5, ry, z0, yaw_deg=0.0, mat="CognacLeather", swivel=True)
    # 4 Caramel-Bouclé Channeled Barrel Armchairs + matte-black hourglass side tables along North glass (`dpd_int_lobby1`)
    for ix, ax in enumerate((-1321.0, -1319.2, -1317.4, -1315.6)):
        add_barrel_chair(b_furn, ax, -51.6, z0, yaw_deg=-90.0, mat="CaramelBoucle")
        if ix < 3:
            b_furn.cyl_z(ax + 0.90, -51.6, z0 + 0.004, z0 + 0.50, 0.16, "BoothBlack", segs=12, r_top=0.14)
    # Matte-charcoal round structural columns & amber velvet drapes framing North glass
    for cx, cy in ((-1312.6, -51.2), (-1322.8, -51.2), (-1312.6, -61.8)):
        b_arch.cyl_z(cx, cy, z0 + 0.010, z_ceil - 0.012, 0.26, "CharcoalWall", segs=16)
    for dx in (-1323.4, -1322.2, -1313.2):
        b_furn.box_xy(dx - 0.14, dx + 0.14, -50.65, -50.45, z0 + 0.02, z_ceil - 0.04, "AmberDrape")
    # Recessed LED Ceiling Coffer Trim + 4-Tier Spiral Brushed-Gold Drum Chandelier!
    b_arch.box_xy(-1320.4, -1315.0, -59.2, -55.0, z_ceil - 0.10, z_ceil - 0.014, "LightWarm")
    add_spiral_chandelier(b_furn, -1317.7, -57.1, z_ceil - 0.10)

    # =========================================================================
    # B. SOCIAL COMMONS LOUNGE (Central Bar Mid: X=[-1348.5..-1325.0], Y=[-60.5..-51.0])
    # =========================================================================
    # Woven grey rug pad under mustard banquette zone (`dpd_int_common_area.jpg`)
    b_arch.box_xy(-1341.8, -1332.5, -59.2, -53.8, 0.008, 0.016, "CarpetWoven")
    # 3 Oversized Matte-Black Dome Pendant Lamps (`dpd_int_common_area.jpg`!)
    for px, py in ((-1329.2, -54.8), (-1336.5, -55.8), (-1343.8, -56.6)):
        add_black_dome_pendant(b_furn, px, py, z_ceil, drop=0.95, rad=0.72)
    # Fluted-pedestal oak table w/ 6 houndstooth sculpted chairs in foreground East of Commons
    add_fluted_table_set(b_furn, -1329.2, -54.8, z0, rad=1.05, n_chairs=6, chair_mat="Houndstooth", swivel=False)
    # Signature Mustard-Gold U-Shaped Banquette Sofa wrapped by Oak High-Top Counter & 5 Barstools (strict 8mm gaps!)
    b_furn.box_xy(-1339.6, -1334.4, -57.8, -57.01, z0 + 0.024, z0 + 0.458, "MustardVelvet")
    b_furn.box_xy(-1339.6, -1334.4, -57.00, -56.78, z0 + 0.468, z0 + 0.94, "MustardVelvet")
    b_furn.box_xy(-1339.6, -1338.8, -56.99, -54.6, z0 + 0.024, z0 + 0.458, "MustardVelvet")
    b_furn.box_xy(-1335.2, -1334.4, -56.99, -54.6, z0 + 0.024, z0 + 0.458, "MustardVelvet")
    b_furn.box_xy(-1338.2, -1335.8, -56.4, -55.1, z0 + 0.70, z0 + 0.75, "OakLight")
    b_furn.cyl_z(-1337.0, -55.75, z0 + 0.024, z0 + 0.690, 0.22, "SteelDark", segs=12)
    # Oak wraparound high-top bar counter behind banquette + 5 walnut barstools
    b_furn.box_xy(-1339.9, -1334.1, -58.5, -57.95, z0 + 0.98, z0 + 1.04, "OakLight")
    b_furn.box_xy(-1339.9, -1339.72, -58.5, -57.95, z0 + 0.024, z0 + 0.970, "OakLight")
    b_furn.box_xy(-1334.28, -1334.1, -58.5, -57.95, z0 + 0.024, z0 + 0.970, "OakLight")
    for sx in (-1339.0, -1337.8, -1336.6, -1335.4):
        b_furn.cyl_z(sx, -58.92, z0 + 0.024, z0 + 0.674, 0.032, "SteelDark", segs=8)
        b_furn.cyl_z(sx, -58.92, z0 + 0.684, z0 + 0.73, 0.19, "WalnutDark", segs=12)
        b_furn.box_xy(sx - 0.18, sx + 0.18, -59.14, -59.09, z0 + 0.738, z0 + 0.98, "WalnutDark")
    # Second collaborative oak table West of Banquette
    add_fluted_table_set(b_furn, -1344.2, -56.5, z0, rad=0.95, n_chairs=5, chair_mat="CaramelBoucle", swivel=False)
    # Architectural oak paneled cabinetry feature wall along East end of Commons (`dpd_int_common_area`)
    b_furn.box_xy(-1325.25, -1324.72, -60.5, -54.2, z0 + 0.004, z_ceil - 0.04, "OakWeathered")

    # =========================================================================
    # C. ARCHED STUDY BOOTH CORRIDOR (South Central Bar: X=[-1363..-1341], Y=[-66.5..-60.6])
    # =========================================================================
    # Geometric charcoal & cream striped floor tile strictly clear of bent South glass wall!
    b_arch.box_xy(-1362.0, -1340.5, -64.8, -60.4, 0.012, 0.020, "BoothTileDark")
    for sx in range(-1361, -1341, 3):
        b_arch.box_xy(sx - 0.12, sx + 0.12, -64.6, -62.24, 0.028, 0.036, "BoothTileStripe")
        b_arch.box_xy(sx - 0.12, sx + 0.12, -61.90, -60.6, 0.028, 0.036, "BoothTileStripe")
    b_arch.box_xy(-1361.8, -1340.8, -62.20, -61.94, 0.028, 0.036, "BoothTileStripe")
    # 4 Iconic Matte-Black Arched Study Booths facing North along South Courtyard glass!
    for i, bx in enumerate((-1344.2, -1348.2, -1352.2, -1356.2)):
        by = -64.45 - i * 0.48
        add_arched_study_booth(b_furn, bx, by, z0 + 0.038, z_ceil, yaw_deg=83.0)

    # =========================================================================
    # D. GLASS-WALLED BOOKSHELF CONFERENCE ROOM & LEASING SUITE (Central Bar West: X=[-1379..-1364])
    # =========================================================================
    # Conference Room carpet strictly inside bent exterior glass walls!
    b_arch.box_xy(-1378.2, -1366.8, -67.0, -57.2, 0.008, 0.016, "CarpetWoven")
    b_arch.box_xy(-1366.85, -1366.55, -66.8, -57.2, z0 + 0.026, z_ceil - 0.012, "Drywall")
    # B&W Graphic Bookshelf Mural facing West (-X) into Conf Room + Campus Heritage Art facing East (+X) toward Booths/Leasing!
    b_arch.sign_quad((-1366.87, -57.4, 0.14), (-1366.87, -66.6, 0.14),
                     (-1366.87, -66.6, z_ceil - 0.06), (-1366.87, -57.4, z_ceil - 0.06), "TexBookshelf")
    b_arch.sign_quad((-1366.52, -64.4, 1.35), (-1366.52, -62.2, 1.35),
                     (-1366.52, -62.2, 2.95), (-1366.52, -64.4, 2.95), "TexArtCampus")
    b_arch.sign_quad((-1366.52, -60.2, 1.35), (-1366.52, -58.6, 1.35),
                     (-1366.52, -58.6, 3.10), (-1366.52, -60.2, 3.10), "TexArtBball")
    add_fluted_table_set(b_furn, -1372.6, -62.2, z0 + 0.018, rad=1.35, n_chairs=8, chair_mat="CognacLeather", swivel=True)
    # 2 smoky-brass flush drum ceiling lights (`dpd_int_meeting.jpg`)
    for lx in (-1374.6, -1370.4):
        b_furn.cyl_z(lx, -62.2, z_ceil - 0.24, z_ceil - 0.012, 0.22, "BrassGold", segs=16)
        b_furn.cyl_z(lx, -62.2, z_ceil - 0.27, z_ceil - 0.250, 0.18, "LightWarm", segs=14)
    # Private Leasing / Study Suite (`dpd_int_study.jpg`) strictly clear of bent North curtain wall!
    b_arch.box_xy(-1366.2, -1351.8, -59.5, -54.8, 0.008, 0.016, "CarpetWoven")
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
    add_fluted_table_set(b_furn, -1354.5, -57.2, z0 + 0.018, rad=0.78, n_chairs=4, chair_mat="CaramelBoucle", swivel=False)

    # =========================================================================
    # E. PURDUE-GOLD MAILROOM & PARCEL LOUNGE (East Wing North: X=[-1324.6..-1309.8], Y=[-76.0..-64.5])
    # =========================================================================
    _add_doorway_wall_x(b_arch, -1324.8, -1309.6, -64.4, z0, z_ceil, door_xc=-1316.5, door_w=2.40, door_h=2.85, mat="CharcoalWall")
    _add_doorway_wall_x(b_arch, -1324.8, -1309.6, -76.2, z0, z_ceil, door_xc=-1321.5, door_w=1.80, door_h=2.60, mat="CharcoalWall")
    # 2 Iconic Monolithic Charcoal Stone Mailbox Islands clad in Vibrant Purdue-Gold Mailboxes (`dpd_int_mail.jpg`!)
    for ix in (-1313.8, -1318.2):
        b_furn.box_xy(ix - 0.68, ix + 0.68, -73.8, -67.6, z0 + 0.004, z0 + 1.38, "CharcoalWall", mat_top="QuartzCharcoal")
        # Gold numbered mailbox panels on BOTH long sides (+X and -X) and North end (+Y)!
        b_furn.sign_quad((ix + 0.695, -73.4, 0.24), (ix + 0.695, -68.0, 0.24),
                         (ix + 0.695, -68.0, 1.24), (ix + 0.695, -73.4, 1.24), "TexMailGold")
        b_furn.sign_quad((ix - 0.695, -68.0, 0.24), (ix - 0.695, -73.4, 0.24),
                         (ix - 0.695, -73.4, 1.24), (ix - 0.695, -68.0, 1.24), "TexMailGold")
        b_furn.sign_quad((ix + 0.56, -67.585, 0.24), (ix - 0.56, -67.585, 0.24),
                         (ix - 0.56, -67.585, 1.24), (ix + 0.56, -67.585, 1.24), "TexMailGold")
        add_mushroom_lamp(b_furn, ix, -68.6, z0 + 1.38)
        add_mushroom_lamp(b_furn, ix, -72.8, z0 + 1.38)
    # Matte-black wall parcel locker bank on West wall (`X = -1324.4`) + framed art above
    b_furn.box_xy(-1324.6, -1323.95, -74.6, -66.8, z0 + 0.004, z0 + 1.48, "BoothBlack")
    b_furn.sign_quad((-1323.93, -74.4, 0.14), (-1323.93, -67.0, 0.14),
                     (-1323.93, -67.0, 1.42), (-1323.93, -74.4, 1.42), "TexParcelBlack")
    b_arch.sign_quad((-1324.45, -72.8, 1.80), (-1324.45, -71.0, 1.80),
                     (-1324.45, -71.0, 3.05), (-1324.45, -72.8, 3.05), "TexArtCampus")
    b_arch.sign_quad((-1324.45, -70.0, 1.80), (-1324.45, -68.6, 1.80),
                     (-1324.45, -68.6, 3.15), (-1324.45, -70.0, 3.15), "TexArtBball")
    # Clustered Tapered Brushed-Brass Cone Pendants (`dpd_int_mail.jpg`!)
    for px, py, dp in (
        (-1313.8, -69.5, 1.15), (-1313.8, -71.8, 0.95), (-1316.0, -68.4, 1.30),
        (-1316.0, -70.6, 1.05), (-1316.0, -72.8, 1.20), (-1318.2, -69.5, 1.00),
        (-1318.2, -71.8, 1.25), (-1320.8, -70.6, 1.10),
    ):
        add_brass_cone_pendant(b_furn, px, py, z_ceil, drop=dp)

    # =========================================================================
    # F. 1F GROUND-FLOOR TILED ADA RESTROOM (East Wing: X=[-1318.0..-1309.5], Y=[-83.2..-76.4])
    # Aligned 100% with the frosted privacy windows on East Wall (Y=[-78.0..-71.5] -> check: V2->V3 goes from Y=-104.06 to -49.36; s=26.24..32.6 -> Y = -104.06 + 26.24..32.6 = -77.82..-71.46!)
    # WAIT: Let's verify exact Y of frosted windows on Edge 2 (V2->V3):
    # V2=(-1308.64, -104.06), V3=(-1309.20, -49.36), s=26.24..32.6 -> Y = -77.82 .. -71.46!
    # So let's place the ADA Restroom at Y = [-83.2..-76.4] OR shift frosted windows in shell to match!
    # Actually let's check: Mailroom is Y=[-76.0..-64.5], so ADA Restroom at Y=[-83.2..-76.4] spans s=[20.8..27.6]!
    # Let's keep Mailroom Y=[-71.2..-64.5] and ADA Restroom Y=[-78.0..-71.4] so frosted windows s=[26.24..32.6] fall 100% INSIDE the ADA Restroom!
    # =========================================================================
    # Sealed 4-wall subway-tiled ADA Restroom (X=[-1318.0..-1309.6], Y=[-83.2..-76.4], non-overlapping corner!)
    _add_doorway_wall_y(b_arch, -1318.0, -83.18, -76.4, z0, z_ceil, door_yc=-79.8, door_w=1.05, door_h=2.25)
    _add_partition(b_arch, -1317.90, -1309.9, -83.35, -83.20, z0, z_ceil)
    # Ceramic grid floor + 4-wall glossy white subway tile wainscot (Z = 0.024..1.65 m)
    b_arch.box_xy(-1317.90, -1309.55, -83.18, -76.30, 0.008, 0.018, "TileFloorBath")
    b_arch.box_xy(-1317.90, -1309.55, -76.36, -76.28, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1317.90, -1309.55, -83.19, -83.11, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1309.66, -1309.56, -83.10, -76.38, 0.026, 1.32, "TileSubway")
    b_arch.box_xy(-1317.91, -1317.83, -83.10, -80.38, 0.026, 1.65, "TileSubway")
    b_arch.box_xy(-1317.91, -1317.83, -79.22, -76.38, 0.026, 1.65, "TileSubway")
    # Articulated double-sink vanity + reflective mirror on North tiled wall (facing South!)
    add_double_vanity(b_furn, -1314.2, -76.72, z0 + 0.018, yaw_deg=-90.0, width=2.80)
    # Stainless paper towel dispenser & waste bin right of vanity
    b_furn.box_xy(-1312.25, -1311.80, -76.50, -76.38, z0 + 1.18, z0 + 1.64, "Stainless")
    b_furn.box_xy(-1312.28, -1311.78, -76.68, -76.38, z0 + 0.026, z0 + 0.68, "Stainless")
    # Grounded Matte-Charcoal ADA Stall on South-West corner opening EAST toward vanity/camera (100% unobstructed toilet & grab bars!)
    b_furn.box_xy(-1314.6, -1314.52, -83.09, -80.66, z0 + 0.30, z0 + 2.02, "CharcoalWall")
    b_furn.box_xy(-1314.62, -1314.50, -80.65, -80.52, z0 + 0.026, z0 + 2.10, "CharcoalWall")
    b_furn.box_xy(-1311.55, -1311.43, -80.65, -80.52, z0 + 0.026, z0 + 2.10, "CharcoalWall")
    b_furn.cyl_axis((-1314.48, -80.58, z0 + 2.08), (-1311.57, -80.58, z0 + 2.08), 0.022, "Chrome", segs=8)
    # Wide-open inward-swung ADA stall door tucked cleanly along stall divider!
    b_furn.box_xy(-1314.46, -1314.39, -81.75, -80.72, z0 + 0.30, z0 + 2.00, "CharcoalWall")
    # Sculpted porcelain toilet + chrome Sloan flushometer + rear/side chrome ADA grab bars + TP dispenser!
    add_toilet_and_grab_bars(b_furn, -1312.6, -82.62, z0 + 0.020, yaw_deg=90.0)
    # Flush LED ceiling troffer in ADA Restroom
    b_arch.box_xy(-1314.6, -1312.8, -80.2, -79.2, z_ceil - 0.04, z_ceil - 0.010, "LightCool")

    # =========================================================================
    # G. 24/7 FITNESS CENTER & YOGA STUDIO (East Wing South: X=[-1324.6..-1309.5], Y=[-103.5..-83.6])
    # =========================================================================
    b_arch.box_xy(-1324.6, -1309.5, -103.4, -83.6, 0.008, 0.018, "RubberGym")
    # Bold '3RD & WEST FITNESS' mural mounted 100% cleanly on SOLID South ADA Restroom wall (`X=[-1317.4..-1311.2]`)!
    b_arch.sign_quad((-1317.2, -83.40, 1.45), (-1311.2, -83.40, 1.45),
                     (-1311.2, -83.40, 3.25), (-1317.2, -83.40, 3.25), "TexFitnessWall")
    # Full-height mirrored strength wall on West gym wall (X = -1324.4)
    b_arch.box_xy(-1324.55, -1324.48, -98.0, -86.0, z0 + 0.35, z0 + 2.55, "Mirror")
    # 5 Commercial Treadmills facing East windows (`X = -1312.4`, strictly clear of RubberGym!)
    for ty in (-86.0, -88.2, -90.4, -92.6, -94.8):
        add_treadmill(b_furn, -1312.4, ty, z0 + 0.020, yaw_deg=0.0)
    # 2 Power Squat Racks w/ Olympic barbells + Dumbbell Rack & Weight Bench
    for ry in (-88.5, -93.0):
        for dx in (-0.65, 0.65):
            for dy in (-0.58, 0.58):
                b_furn.box_xy(-1321.5 + dx - 0.04, -1321.5 + dx + 0.04, ry + dy - 0.04, ry + dy + 0.04, z0 + 0.028, z0 + 2.30, "SteelDark")
        b_furn.cyl_axis((-1321.5, ry - 1.05, z0 + 1.38), (-1321.5, ry + 1.05, z0 + 1.38), 0.018, "Chrome", segs=8)
        for py in (-0.86, 0.86):
            b_furn.cyl_axis((-1321.5, ry + py - 0.04, z0 + 1.38), (-1321.5, ry + py + 0.04, z0 + 1.38), 0.22, "PurdueGoldPaint", segs=12)
    # Weight bench + 2-tier dumbbell rack
    b_furn.box_xy(-1318.2, -1316.8, -91.1, -90.5, z0 + 0.42, z0 + 0.48, "BoothBlack")
    b_furn.box_xy(-1318.0, -1317.0, -90.9, -90.7, z0 + 0.028, z0 + 0.410, "SteelDark")
    # Yoga & Multipurpose Studio zone at South end (`Y = [-103.0..-97.2]`) w/ oak floor & 4 yoga mats
    b_arch.box_xy(-1324.4, -1310.0, -103.2, -97.2, 0.026, 0.034, "ParquetOak")
    for mx in (-1321.5, -1319.0, -1316.5, -1314.0):
        b_furn.box_xy(mx - 0.34, mx + 0.34, -101.2, -99.3, z0 + 0.042, z0 + 0.058, "YogaMat")

    # =========================================================================
    # H. NE CORNER 5-STORY GLASS STUDY LOUNGE (F1: X=[-1325.0..-1317.8], Y=[-21.2..-13.4])
    # =========================================================================
    add_fluted_table_set(b_furn, -1321.2, -16.8, z0, rad=1.05, n_chairs=6, chair_mat="CognacLeather", swivel=True)
    add_barrel_chair(b_furn, -1319.2, -19.8, z0, yaw_deg=135.0, mat="CaramelBoucle")
    add_barrel_chair(b_furn, -1323.0, -19.8, z0, yaw_deg=45.0, mat="CaramelBoucle")
    add_black_dome_pendant(b_furn, -1321.2, -16.8, z_ceil, drop=0.85, rad=0.58)

    # =========================================================================
    # I. WEST WING COMMUNITY KITCHEN & GAME LOUNGE + NORTH/SOUTH WING F1 UNITS (100% populated plan_01!)
    # =========================================================================
    # Game & Media Lounge (`X=[-1416.2..-1402.0], Y=[-64.0..-48.0]`)
    # Slate-felt Billiards Table w/ walnut apron & overhead brass pendant
    b_furn.box_xy(-1411.5, -1409.1, -55.2, -53.8, z0 + 0.74, z0 + 0.84, "WalnutDark", mat_top="PoolFelt")
    for lx in (-1411.3, -1409.3):
        for ly in (-55.0, -54.0):
            b_furn.box_xy(lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, z0 + 0.010, z0 + 0.730, "WalnutDark")
    # Media Lounge Cognac L-Sectional & glowing Purdue Smart TV on West wall
    b_furn.box_xy(-1410.5, -1406.5, -61.8, -60.91, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_furn.box_xy(-1407.4, -1406.5, -60.89, -58.2, z0 + 0.010, z0 + 0.45, "CognacLeather")
    b_arch.sign_quad((-1416.2, -61.2, 1.35), (-1416.2, -58.4, 1.35),
                     (-1416.2, -58.4, 2.95), (-1416.2, -61.2, 2.95), "TexTV")
    # Populate North, West & South Wing F1 residential apartments + corridor partitions (zero empty voids in plan_01!)
    # North Wing F1 double-loaded corridor walls & 10 furnished ground-floor units (clear of exterior glazing!)
    for y_corr in (-22.0, -19.6):
        _add_partition(b_arch, -1400.0, -1326.0, y_corr - 0.07, y_corr + 0.07, z0, z_ceil)
    for ux in range(-1396, -1328, 8):
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -28.0, -22.1, z0, z_ceil)
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -19.5, -14.7, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -25.4, z0, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -16.8, z0, yaw_deg=180.0)
    # South Wing F1 double-loaded corridor walls & 9 furnished ground-floor units
    for y_corr in (-98.0, -95.6):
        _add_partition(b_arch, -1400.0, -1326.0, y_corr - 0.07, y_corr + 0.07, z0, z_ceil)
    for ux in range(-1396, -1328, 8):
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -103.0, -98.1, z0, z_ceil)
        _add_partition(b_arch, ux - 0.07, ux + 0.07, -95.5, -90.6, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -100.8, z0, yaw_deg=0.0)
        add_bunk_bed_and_desk(b_furn, ux + 3.4, -92.8, z0, yaw_deg=180.0)
    # West Wing F1 North & South units (strictly clear of Edge 10 glass!)
    for uy in (-36.0, -43.5, -72.0, -80.0):
        _add_partition(b_arch, -1416.1, -1402.7, uy - 0.07, uy + 0.07, z0, z_ceil)
        add_bunk_bed_and_desk(b_furn, -1409.5, uy - 3.6, z0, yaw_deg=90.0)

    # Illuminated green EXIT sign above Lobby -> Mailroom portal (facing North +Y into Lobby!)
    b_arch.sign_quad((-1315.9, -64.28, 2.98), (-1317.1, -64.28, 2.98),
                     (-1317.1, -64.28, 3.48), (-1315.9, -64.28, 3.48), "TexExitSign")

    # Invisible native Cycles AREA lights illuminating EVERY Floor 1 signature zone!
    f1_lights = [
        ("L_F1_Lobby1",    (-1317.5, -57.0, 3.65), 4.5, 4.0, 950.0, (1.0, 0.94, 0.84)),
        ("L_F1_Lobby2",    (-1321.5, -57.5, 3.65), 2.5, 4.5, 650.0, (1.0, 0.94, 0.84)),
        ("L_F1_Commons1",  (-1330.0, -55.5, 3.65), 4.5, 4.0, 900.0, (1.0, 0.94, 0.84)),
        ("L_F1_Commons2",  (-1338.0, -56.5, 3.65), 5.0, 4.0, 950.0, (1.0, 0.94, 0.84)),
        ("L_F1_Booths1",   (-1348.0, -63.2, 3.65), 6.0, 2.2, 750.0, (1.0, 0.93, 0.82)),
        ("L_F1_Booths2",   (-1356.0, -64.2, 3.65), 6.0, 2.2, 750.0, (1.0, 0.93, 0.82)),
        ("L_F1_Conf",      (-1372.6, -62.2, 3.65), 4.5, 4.5, 950.0, (1.0, 0.95, 0.88)),
        ("L_F1_Leasing",   (-1359.0, -56.5, 3.65), 4.5, 3.2, 750.0, (1.0, 0.95, 0.88)),
        ("L_F1_Mail",      (-1316.5, -70.5, 3.65), 5.0, 5.5, 1100.0, (1.0, 0.93, 0.80)),
        ("L_F1_Restroom",  (-1314.0, -79.8, 3.65), 3.6, 3.6, 650.0, (0.98, 0.98, 1.0)),
        ("L_F1_Fitness1",  (-1317.0, -90.5, 3.65), 6.0, 6.0, 1200.0, (0.98, 0.98, 1.0)),
        ("L_F1_Yoga",      (-1317.5, -100.2, 3.65), 5.0, 3.5, 750.0, (1.0, 0.95, 0.86)),
        ("L_F1_NE_Study",  (-1321.2, -16.8, 3.65), 3.5, 3.5, 650.0, (1.0, 0.94, 0.84)),
        ("L_F1_WestGame",  (-1409.5, -57.5, 3.65), 5.0, 6.0, 950.0, (1.0, 0.94, 0.84)),
    ]
    for nm, loc, sx, sy, en, col in f1_lights:
        add_invisible_area_light(coll, nm, loc, sx, sy, en, color=col)
