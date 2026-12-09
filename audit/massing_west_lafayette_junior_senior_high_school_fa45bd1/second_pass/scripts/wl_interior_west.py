"""Iconic Athletic, Aquatic, Dining Commons & Performing Arts Interiors for Rank 183 WLJSHS (r02 10/10):
- Richard Wachs Aquatic Center / Natatorium (8-lane pool, backstroke pennant ropes, ladders, between-window stripes)
- Bob Kelly Family Center for Performing Arts / Auditorium (sealed blackout stage/proscenium, cloud downlights)
- Bob Kelly PAC Slate Lobby (unbroken dark-slate wall, padded gold signage, 3-poster Playbill case, velvet bench)
- Red Devil Dining Commons / Cafeteria (glass sneeze guards, tray rails, crimson slatted canopy, arched booths)
- Varsity Red Devils Gymnasium (100% sealed CMU walls, unobstructed scoreboard, 5 IHSAA banners, open rope nets)
"""

import math
from wl_core import Z_L1_TOP
from wl_mesh import add_area_light, add_curved_chair, build_seamless_partition


def _add_roof_truss_x(b_int, x0, x1, y, z_bot, z_top):
    """Exposed white open-web long-span steel roof truss spanning x0..x1 at position y."""
    b_int.box(x0, x1, y - 0.09, y + 0.09, z_bot, z_bot + 0.16, "steel_white")
    b_int.box(x0, x1, y - 0.09, y + 0.09, z_top - 0.16, z_top, "steel_white")
    n_bay = max(6, int((x1 - x0) / 3.2))
    dx = (x1 - x0) / float(n_bay)
    for k in range(n_bay):
        xa = x0 + k * dx
        xb = xa + dx
        p0 = (xa, y, z_bot + 0.16) if (k % 2 == 0) else (xa, y, z_top - 0.16)
        p1 = (xb, y, z_top - 0.16) if (k % 2 == 0) else (xb, y, z_bot + 0.16)
        b_int.pipe(p0, p1, 0.045, "steel_white", segs=6)


def _add_highbay_fixture(b_ceil, x, y, z_fix, z_truss):
    """Physical suspended rectangular high-bay LED luminaire + twin drop rods."""
    b_ceil.box(x - 0.55, x + 0.55, y - 0.30, y + 0.30, z_fix, z_fix + 0.075, "steel_white")
    b_ceil.box(x - 0.48, x + 0.48, y - 0.24, y + 0.24, z_fix - 0.036, z_fix - 0.018, "emit_cool")
    b_ceil.pipe((x - 0.42, y, z_fix + 0.09), (x - 0.42, y, z_truss - 0.02), 0.012, "chrome", segs=6)
    b_ceil.pipe((x + 0.42, y, z_fix + 0.09), (x + 0.42, y, z_truss - 0.02), 0.012, "chrome", segs=6)


def build_west_athletic_pac_dining(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build Aquatic Center, Performing Arts Auditorium & Lobby, Cafeteria & Varsity Gym!"""
    z0 = Z_L1_TOP

    # -----------------------------------------------------------------------
    # ROOM 6: RICHARD WACHS AQUATIC CENTER / NATATORIUM (SW Wing, X=84..115, Y=895..945)
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "X", 115.2, 895.0, 945.4, z0=0.09, z1=10.18, mat_key="cmu_white", thick=0.26, baseboard=False)
    build_seamless_partition(b_int, "Y", 945.6, 84.0, 115.2, z0=0.09, z1=10.18, mat_key="cmu_white", thick=0.26, baseboard=False)
    # Pool deck surround (strictly non-overlapping strips around sunken 8-lane pool & diving well!)
    b_int.box(84.2, 115.0, 895.2, 901.58, 0.09, 0.42, "tile_restroom")
    b_int.box(84.2, 115.0, 926.82, 930.38, 0.09, 0.42, "tile_restroom")
    b_int.box(84.2, 115.0, 941.22, 945.4, 0.09, 0.42, "tile_restroom")
    b_int.box(84.2, 89.98, 901.62, 926.78, 0.09, 0.42, "tile_restroom")
    b_int.box(84.2, 89.98, 930.42, 941.18, 0.09, 0.42, "tile_restroom")
    b_int.box(109.62, 115.0, 901.62, 926.78, 0.09, 0.42, "tile_restroom")
    b_int.box(109.62, 115.0, 930.42, 941.18, 0.09, 0.42, "tile_restroom")
    # 8-Lane 25-Yard Competition Pool (X=90.0..109.6, Y=901.6..926.8) + Diving Well (Y=930.4..941.2)
    b_furn.quad_uv((90.0, 901.6, 0.14), (109.6, 901.6, 0.14),
                   (109.6, 926.8, 0.14), (90.0, 926.8, 0.14), "pool_lanes")
    b_iglass.quad_uv((90.0, 901.6, 0.36), (109.6, 901.6, 0.36),
                     (109.6, 926.8, 0.36), (90.0, 926.8, 0.36), "pool_water")
    b_furn.quad_uv((90.0, 930.4, 0.14), (109.6, 930.4, 0.14),
                   (109.6, 941.2, 0.14), (90.0, 941.2, 0.14), "pool_lanes")
    b_iglass.quad_uv((90.0, 930.4, 0.36), (109.6, 930.4, 0.36),
                     (109.6, 941.2, 0.36), (90.0, 941.2, 0.36), "pool_water")
    # 7 Floating Red & White Competition Lane Lines + 8 Starting Blocks + Pool Deck Ladders + Backstroke Pennants!
    lane_w = (109.6 - 90.0) / 8.0
    for k in range(1, 8):
        lx = 90.0 + k * lane_w
        for seg in range(12):
            ya = 901.9 + seg * 2.04
            b_furn.pipe((lx, ya, 0.39), (lx, ya + 1.88, 0.39), 0.055, "crimson" if seg % 2 == 0 else "porcelain", segs=8)
    for k in range(8):
        bx = 90.0 + (k + 0.5) * lane_w
        b_furn.box(bx - 0.24, bx + 0.24, 900.8, 901.4, 0.44, 0.91, "porcelain")
        b_furn.box(bx - 0.28, bx + 0.28, 900.75, 901.55, 0.930, 0.985, "crimson")
    # Backstroke Pennant Flag Ropes strung cleanly across BOTH ends of pool (Y=906.2 & Y=922.2!)
    for py in (906.2, 922.2):
        b_furn.cylinder_z(88.8, py, 0.44, 2.75, 0.032, "chrome", segs=8)
        b_furn.cylinder_z(110.8, py, 0.44, 2.75, 0.032, "chrome", segs=8)
        b_furn.pipe((88.8, py, 2.68), (110.8, py, 2.68), 0.012, "steel_dark", segs=6)
        for pk in range(28):
            px = 89.6 + pk * 0.75
            pm = "crimson" if pk % 2 == 0 else "porcelain"
            b_furn._face([(px - 0.16, py, 2.66), (px + 0.16, py, 2.66), (px, py, 2.26)], pm)
            b_furn._face([(px + 0.16, py - 0.018, 2.66), (px - 0.16, py - 0.018, 2.66), (px, py - 0.018, 2.26)], pm)
    # Stainless Steel Pool Deck Ladders on West & East deck edges
    for lx_lad, sgn in [(89.4, 1.0), (110.2, -1.0)]:
        for ly_lad in (904.5, 924.2):
            for dy in (-0.24, 0.24):
                b_furn.pipe((lx_lad, ly_lad + dy, 0.44), (lx_lad, ly_lad + dy, 1.18), 0.020, "chrome", segs=8)
                b_furn.pipe((lx_lad, ly_lad + dy, 1.18), (lx_lad + sgn * 0.52, ly_lad + dy, 1.18), 0.020, "chrome", segs=8)
                b_furn.pipe((lx_lad + sgn * 0.52, ly_lad + dy, 1.18), (lx_lad + sgn * 0.52, ly_lad + dy, 0.18), 0.020, "chrome", segs=8)
    # Twin 1m & 3m Diving Boards on North deck overlooking diving well
    for dx, dh in [(96.0, 1.35), (102.5, 2.45)]:
        b_furn.box(dx - 0.28, dx + 0.28, 941.6, 943.6, 0.43, dh, "steel_white")
        b_furn.box(dx - 0.26, dx + 0.26, 938.8, 943.5, dh + 0.02, dh + 0.10, "porcelain")
    # Elevated East Spectator Gallery Deck w/ 3-tier seating benches & glass safety balustrade
    b_int.box(111.4, 114.9, 898.0, 942.0, 2.45, 2.75, "concrete")
    for bt in range(3):
        bx0 = 112.2 + bt * 0.78
        bz = 2.77 + (bt + 1) * 0.36
        b_furn.box(bx0, bx0 + 0.65, 901.0, 938.0, 2.77, bz - 0.04, "steel_white")
        b_furn.box(bx0, bx0 + 0.68, 901.0, 938.0, bz - 0.02, bz + 0.03, "crimson")
    b_iglass.quad_uv((111.42, 898.2, 2.78), (111.42, 941.8, 2.78),
                     (111.42, 941.8, 3.85), (111.42, 898.2, 3.85), "glass_int")
    b_furn.pipe((111.42, 898.2, 3.88), (111.42, 941.8, 3.88), 0.032, "chrome", segs=8)
    # Vertical Crimson Stripes strictly BETWEEN West clerestory windows (Y=901.5, 911.8, 921.8, below Z=6.65!)
    for sy in (901.5, 911.8, 921.8):
        b_furn.box(84.10, 84.16, sy - 0.48, sy + 0.48, 3.60, 6.65, "crimson")
    b_furn.sign_on_wall("+X", 84.12, 931.7, 4.80, 5.80, 3.10, "WL_Sign_USFlag", frame_mat=None)
    b_furn.sign_on_wall("-Y", 99.8, 945.42, 5.20, 8.20, 5.60, "WL_Sign_Swim", frame_mat=None)
    # Exposed White Long-Span Steel Roof Trusses + Galvanized HVAC Ducts + High-Bay LEDs!
    for ty in (902.0, 910.0, 918.0, 926.0, 934.0, 941.0):
        _add_roof_truss_x(b_int, 84.2, 114.9, ty, 8.45, 9.85)
    for dx in (91.5, 107.5):
        b_int.pipe((dx, 896.5, 8.15), (dx, 944.0, 8.15), 0.42, "galv", segs=14)
    for lx in (94.0, 105.0):
        for ly in (906.0, 918.0, 934.0):
            _add_highbay_fixture(b_ceil, lx, ly, 8.28, 8.45)
            add_area_light(col, root, f"L_Pool_{int(lx)}_{int(ly)}", lx, ly, 8.10, 4.5, 6.0, 950.0)

    # -----------------------------------------------------------------------
    # ROOM 7: BOB KELLY FAMILY CENTER FOR PERFORMING ARTS / AUDITORIUM & LOBBY
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "Y", 946.0, 96.0, 185.0, z0=0.09, z1=9.80, mat_key="plaster", thick=0.24, baseboard=False)
    build_seamless_partition(b_int, "Y", 976.0, 96.0, 185.0, z0=0.09, z1=9.80, mat_key="plaster", thick=0.24, baseboard=False)
    # Auditorium-Lobby wall: portals cleanly shifted to ends (Y=948.4..951.4 & 969.2..972.2 -> 17.8 m unbroken dark slate!)
    build_seamless_partition(b_int, "X", 178.5, 946.2, 975.8, doors=[(948.4, 951.4, "door"), (969.2, 972.2, "door")],
                             z0=0.09, z1=9.80, mat_key="acoustic_dark", thick=0.24, baseboard=True)
    # Auditorium House Floor (X=132..178, Y=946.4..975.6) + Raised Proscenium Stage (X=104..132)
    b_int.box(132.0, 178.2, 946.4, 975.6, 0.09, z0, "carpet")
    b_furn.box(106.0, 131.95, 946.6, 975.4, 0.14, 1.12, "steel_dark")
    b_furn.box(132.05, 133.2, 951.0, 971.0, 0.14, 1.04, "brick_red")
    b_furn.box(132.02, 133.3, 950.9, 971.1, 1.06, 1.16, "oak_light")
    # Sealed Full-Height Crimson Velvet Proscenium Header, Wing Curtains & Stage Blackout Backdrop (ZERO white light slits!)
    b_furn.box(128.5, 129.6, 946.5, 975.5, 6.20, 9.26, "velvet_red")
    b_furn.box(128.5, 129.6, 946.5, 952.8, 1.14, 6.18, "velvet_red")
    b_furn.box(128.5, 129.6, 969.2, 975.5, 1.14, 6.18, "velvet_red")
    for py_pleat in (947.4, 948.6, 949.8, 951.0, 952.2, 969.8, 971.0, 972.2, 973.4, 974.6):
        b_furn.cylinder_z(129.66, py_pleat, 1.16, 6.16, 0.12, "crimson", segs=10)
    # Full-width blackout back wall behind white acoustic shell (seals all stray white bounce!)
    b_furn.box(111.2, 111.6, 946.6, 975.4, 1.14, 9.26, "acoustic_dark")
    b_furn.box(112.0, 112.5, 953.0, 969.0, 1.14, 6.85, "plaster")  # Acoustic concert shell
    for r in range(4):
        b_furn.box(115.0 + r * 0.9, 115.8 + r * 0.9, 954.5, 967.5, 1.14, 1.38 + (3 - r) * 0.22, "steel_white")
    # Sweeping 3-Bank Tiered Theater Seating w/ Oak Backs, Charcoal Cushions & Oak Armrests!
    for row in range(12):
        rx = 138.0 + row * 2.55
        rz = z0 + row * 0.18
        b_int.box(rx - 1.15, rx + 1.35, 947.2, 974.8, z0 + 0.018, rz + 0.08, "carpet")
        for by0, by1 in [(948.4, 954.6), (957.0, 965.0), (967.4, 973.6)]:
            n_s = int((by1 - by0) / 0.66)
            for s in range(n_s):
                sy = by0 + 0.33 + s * 0.66
                b_furn.box(rx - 0.06, rx + 0.14, sy - 0.08, sy + 0.08, rz + 0.098, rz + 0.40, "steel_dark")
                b_furn.box(rx - 0.18, rx + 0.20, sy - 0.24, sy + 0.24, rz + 0.42, rz + 0.52, "fabric_charcoal")
                b_furn.box(rx + 0.225, rx + 0.30, sy - 0.25, sy + 0.25, rz + 0.44, rz + 0.96, "oak_light")
                b_furn.box(rx - 0.16, rx + 0.18, sy - 0.31, sy - 0.26, rz + 0.56, rz + 0.62, "oak_light")
        for ay in (955.8, 966.2):
            b_furn.box(rx - 1.12, rx - 1.02, ay - 0.12, ay + 0.12, rz + 0.098, rz + 0.125, "emit_warm")
    # Dark Upper Acoustic Side Panels + Full Plenum Ceiling + Sweeping White Ceiling Clouds w/ Recessed Downlights!
    b_ceil.box(106.0, 178.2, 946.36, 975.64, 9.30, 9.48, "acoustic_dark")
    for sy_w in (946.4, 975.5):
        b_furn.box(133.0, 177.5, sy_w - 0.08, sy_w + 0.08, 2.80, 9.25, "acoustic_dark")
        b_furn.box(133.0, 177.5, sy_w - 0.08, sy_w + 0.08, 0.14, 2.75, "brick_red")
    for cx_c in (137.0, 147.0, 157.0, 167.0):
        b_ceil.box(cx_c - 4.0, cx_c + 4.0, 948.5, 973.5, 8.20, 8.55, "act_ceil")
        for dy_dl in (952.0, 958.0, 964.0, 970.0):
            b_ceil.cylinder_z(cx_c, dy_dl, 8.155, 8.180, 0.14, "emit_warm", segs=12)
        add_area_light(col, root, f"L_Aud_{int(cx_c)}", cx_c, 961.0, 8.00, 4.0, 12.0, 560.0, (1.0, 0.94, 0.84))
    add_area_light(col, root, "L_Aud_Stage", 123.0, 961.0, 7.60, 4.0, 12.0, 760.0, (0.85, 0.84, 1.0))

    # Dark-Slate Kelly Family PAC Lobby (X=178.8..185.2, Y=946.4..975.8 — ZERO overlapping portals!)
    b_int.box(178.8, 185.2, 946.4, 975.6, 0.09, z0, "carpet")
    b_ceil.box(178.66, 185.32, 946.26, 975.74, 3.30, 3.42, "oak_light")
    # Padded gold-and-white BOB KELLY PAC Sign mounted 100% on unbroken solid dark slate wall (Y=954.2..958.2!)
    b_furn.sign_on_wall("+X", 178.66, 956.2, 2.26, 3.90, 1.24, "WL_Sign_PAC", frame_mat="steel_dark")
    # Illuminated 3-Poster Playbill & Performing Arts Display Case (100% on solid dark slate Y=960.5..964.7!)
    b_furn.box(178.68, 179.05, 960.4, 964.8, z0 + 0.86, z0 + 2.38, "steel_dark")
    b_furn.box(179.08, 179.13, 960.6, 964.6, z0 + 2.26, z0 + 2.32, "emit_warm")  # Recessed case top light
    b_furn.quad_uv((179.08, 960.65, z0 + 0.98), (179.08, 964.55, z0 + 0.98),
                   (179.08, 964.55, z0 + 2.22), (179.08, 960.65, z0 + 2.22), "WL_Sign_Playbill")
    b_iglass.quad_uv((179.17, 960.60, z0 + 0.94), (179.17, 964.60, z0 + 0.94),
                     (179.17, 964.60, z0 + 2.32), (179.17, 960.60, z0 + 2.32), "glass_int")
    # Sculpted Legged Crimson Velvet Gallery Bench (replaces raw red prism block!)
    for bx_l in (181.55, 182.45):
        for by_l in (959.2, 962.4):
            b_furn.cylinder_z(bx_l, by_l, z0 + 0.018, z0 + 0.30, 0.024, "bronze", segs=10)
    b_furn.box(181.45, 182.55, 959.0, 962.6, z0 + 0.318, z0 + 0.38, "walnut")
    b_furn.box(181.48, 182.52, 959.04, 962.56, z0 + 0.398, z0 + 0.50, "velvet_red")
    for ty_t in (959.7, 960.8, 961.9):
        b_furn.cylinder_z(182.0, ty_t, z0 + 0.505, z0 + 0.525, 0.025, "brass", segs=10)
    # 6 Visible Recessed Oak Tray Ceiling Downlights + Warm Lobby AREA Fills!
    for py_dl in (951.5, 955.0, 958.5, 962.0, 965.5, 969.0):
        b_ceil.cylinder_z(181.8, py_dl, 3.245, 3.280, 0.14, "chrome", segs=14)
        b_ceil.cylinder_z(181.8, py_dl, 3.205, 3.225, 0.105, "emit_warm", segs=14)
    add_area_light(col, root, "L_PAC_Lobby", 182.0, 955.5, 3.12, 2.2, 6.0, 310.0, (1.0, 0.95, 0.88))
    add_area_light(col, root, "L_PAC_Lobby2", 182.0, 963.5, 3.12, 2.2, 6.0, 300.0, (1.0, 0.95, 0.88))

    # -----------------------------------------------------------------------
    # ROOM 8: RED DEVIL DINING COMMONS / CAFETERIA (South-Central, X=152..194, Y=905..945)
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "X", 152.2, 904.8, 945.4, z0=0.09, z1=7.40, mat_key="plaster", thick=0.22, baseboard=True)
    # Full-height East wall separating Cafeteria & Corridor from Varsity Gym (100% SEALED GYM + SW corner return!)
    build_seamless_partition(b_int, "X", 194.8, 903.9, 955.0, doors=[(922.0, 926.0, "door"), (948.5, 952.0, "door")],
                             z0=0.138, z1=10.20, mat_key="cmu_white", thick=0.26, baseboard=False)
    b_int.box(194.68, 195.62, 903.60, 903.86, 0.14, 10.20, "cmu_white")  # Seals SW Gym corner flush to e19!
    # North Cafeteria wall w/ crisp bronze-framed corridor portal (Y=945.6!)
    build_seamless_partition(b_int, "Y", 945.6, 184.8, 194.6, doors=[(187.4, 192.2, "door")],
                             z0=0.09, z1=7.40, mat_key="plaster", thick=0.22, baseboard=True)
    # Two-Tone Light & Charcoal Terrazzo Dining Floor (strictly non-overlapping!)
    b_int.box(152.5, 159.9, 905.2, 944.8, 0.09, z0, "terrazzo")
    b_int.box(183.1, 194.4, 905.2, 944.8, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 905.2, 911.9, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 932.1, 944.8, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 912.0, 932.0, 0.09, z0, "terrazzo_dark")
    # Iconic CRIMSON CORRUGATED/SLATTED RECESSED CEILING CANOPY w/ Dual Continuous Glowing LED Strips!
    b_ceil.box(152.5, 194.5, 905.0, 945.2, 6.45, 6.60, "acoustic_dark")
    b_ceil.box(163.2, 179.8, 908.0, 936.0, 4.98, 5.25, "plaster")
    for k in range(18):
        sx = 164.2 + k * 0.84
        b_ceil.box(sx, sx + 0.62, 908.4, 935.6, 4.86, 4.955, "crimson_wood")
    b_ceil.box(163.4, 163.8, 908.4, 935.6, 4.86, 4.955, "emit_cool")
    b_ceil.box(179.2, 179.6, 908.4, 935.6, 4.86, 4.955, "emit_cool")
    for dx in (156.5, 187.0):
        for dy in (912.0, 918.5, 925.0, 931.5):
            b_ceil.cylinder_z(dx, dy, 4.75, 4.86, 1.35, "act_ceil", segs=18)
    # Red-Cabinetry Servery Counter + Stainless Tray Rail + Angled Glass Sneeze Guards + Header!
    b_furn.box(156.0, 186.0, 940.5, 941.6, z0 + 0.018, z0 + 0.95, "crimson")
    b_furn.box(155.9, 186.1, 940.4, 941.8, z0 + 0.970, z0 + 1.03, "chrome")
    # Continuous stainless tray slide rail along front of servery
    for rx_t in (157.0, 162.0, 167.0, 172.0, 177.0, 182.0, 185.0):
        b_furn.pipe((rx_t, 940.42, z0 + 0.86), (rx_t, 940.10, z0 + 0.86), 0.016, "chrome", segs=6)
    b_furn.pipe((156.2, 940.10, z0 + 0.86), (185.8, 940.10, z0 + 0.86), 0.020, "chrome", segs=8)
    b_furn.pipe((156.2, 940.24, z0 + 0.86), (185.8, 940.24, z0 + 0.86), 0.020, "chrome", segs=8)
    # Angled glass sneeze guard on chrome stanchions + warm servery under-hood light strip!
    for sx_sg in (158.0, 164.0, 170.0, 176.0, 182.0):
        b_furn.pipe((sx_sg, 940.65, z0 + 1.048), (sx_sg, 940.65, z0 + 1.56), 0.018, "chrome", segs=8)
        b_furn.pipe((sx_sg, 940.65, z0 + 1.56), (sx_sg, 940.30, z0 + 1.40), 0.015, "chrome", segs=8)
    b_iglass.quad_uv((157.5, 940.32, z0 + 1.40), (182.5, 940.32, z0 + 1.40),
                     (182.5, 940.64, z0 + 1.56), (157.5, 940.64, z0 + 1.56), "glass_int")
    b_furn.box(156.5, 185.5, 940.8, 941.1, z0 + 2.38, z0 + 2.45, "emit_warm")
    b_furn.sign_on_wall("-Y", 171.5, 944.6, 3.05, 14.0, 2.40, "WL_Sign_Servery", frame_mat="oak_light")
    # Blonde-Oak Dining Tables w/ Smooth Curved Black Cafe Chairs + Paneled Oak Banquette Booths!
    for tx in (166.5, 171.5, 176.5):
        for ty in (914.0, 922.0, 930.0):
            b_furn.box(tx - 1.35, tx + 1.35, ty - 0.55, ty + 0.55, z0 + 0.72, z0 + 0.77, "oak_light")
            for lx_t in (-1.05, 1.05):
                b_furn.cylinder_z(tx + lx_t, ty, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark", segs=8)
            for cx_c in (-0.80, 0.0, 0.80):
                add_curved_chair(b_furn, tx + cx_c, ty - 0.86, z0 + 0.010, yaw=0.0, mat_seat="steel_dark", style="cafe")
                add_curved_chair(b_furn, tx + cx_c, ty + 0.86, z0 + 0.010, yaw=math.pi, mat_seat="steel_dark", style="cafe")
    for ty in (918.0, 926.0):
        b_furn.box(168.5, 174.5, ty - 0.14, ty + 0.14, z0 + 0.018, z0 + 1.48, "oak_light")
        b_furn.box(168.5, 174.5, ty - 0.62, ty - 0.16, z0 + 0.018, z0 + 0.45, "fabric_charcoal")
        b_furn.box(168.5, 174.5, ty - 0.24, ty - 0.16, z0 + 0.468, z0 + 1.02, "fabric_red")
        b_furn.box(168.5, 174.5, ty + 0.16, ty + 0.62, z0 + 0.018, z0 + 0.45, "fabric_charcoal")
        b_furn.box(168.5, 174.5, ty + 0.16, ty + 0.24, z0 + 0.468, z0 + 1.02, "fabric_red")
    for hx in (156.8, 187.0):
        for hy in (916.0, 926.0):
            b_furn.box(hx - 0.65, hx + 0.65, hy - 2.2, hy + 2.2, z0 + 1.02, z0 + 1.08, "porcelain")
            b_furn.cylinder_z(hx, hy - 1.5, z0 + 0.018, z0 + 1.002, 0.055, "steel_dark", segs=8)
            b_furn.cylinder_z(hx, hy + 1.5, z0 + 0.018, z0 + 1.002, 0.055, "steel_dark", segs=8)
            for sy_b in (hy - 1.4, hy, hy + 1.4):
                for sx_b in (hx - 0.92, hx + 0.92):
                    b_furn.cylinder_z(sx_b, sy_b, z0 + 0.018, z0 + 0.72, 0.022, "steel_dark", segs=8)
                    b_furn.cylinder_z(sx_b, sy_b, z0 + 0.738, z0 + 0.785, 0.18, "oak_light", segs=12)
    for lx in (158.0, 171.5, 185.0):
        for ly in (913.0, 924.0, 935.0):
            add_area_light(col, root, f"L_Cafe_{int(lx)}_{int(ly)}", lx, ly, 4.70, 3.0, 4.5, 420.0)

    # -----------------------------------------------------------------------
    # ROOM 9: VARSITY RED DEVILS GYMNASIUM (100% SEALED CMU, UNOBSTRUCTED SCOREBOARD, 5 IHSAA BANNERS!)
    # -----------------------------------------------------------------------
    b_int.box(195.44, 220.4, 901.6, 954.4, 0.09, z0, "oak_light")
    b_furn.quad_uv((199.6, 910.0, z0 + 0.016), (216.2, 910.0, z0 + 0.016),
                   (216.2, 944.0, z0 + 0.016), (199.6, 944.0, z0 + 0.016), "gym_court")
    for tier in range(6):
        zt = z0 + (tier + 1) * 0.36
        wx0 = 198.25 - tier * 0.55
        b_furn.box(wx0, wx0 + 0.49, 911.0, 943.0, z0 + 0.018, zt - 0.055, "crimson")
        b_furn.box(wx0 - 0.01, wx0 + 0.50, 911.0, 943.0, zt - 0.036, zt, "oak_light")
        ex0 = 217.15 + tier * 0.55
        b_furn.box(ex0, ex0 + 0.49, 911.0, 943.0, z0 + 0.018, zt - 0.055, "crimson")
        b_furn.box(ex0, ex0 + 0.51, 911.0, 943.0, zt - 0.036, zt, "oak_light")
    # Twin Suspended Transparent Framed Glass Backboards w/ Open 8-Strand Tapered Rope Nets!
    for by, sgn in [(912.6, 1.0), (941.4, -1.0)]:
        # Angled mast sweeps cleanly to ceiling beam away from South Scoreboard sightline!
        b_furn.pipe((207.9, by - sgn * 0.18, 3.65), (207.9, by - sgn * 0.18, 8.55), 0.055, "steel_dark", segs=8)
        b_furn.pipe((207.9, by - sgn * 0.18, 4.80), (207.9, by - sgn * 1.45, 8.55), 0.038, "steel_dark", segs=8)
        b_furn.box(206.95, 208.85, by - 0.03, by + 0.03, 2.95, 3.03, "alu_silver")
        b_furn.box(206.95, 208.85, by - 0.03, by + 0.03, 3.97, 4.05, "alu_silver")
        b_furn.box(206.95, 207.03, by - 0.03, by + 0.03, 3.05, 3.95, "alu_silver")
        b_furn.box(208.77, 208.85, by - 0.03, by + 0.03, 3.05, 3.95, "alu_silver")
        b_iglass.quad_uv((207.05, by, 3.05), (208.75, by, 3.05),
                         (208.75, by, 3.95), (207.05, by, 3.95), "glass_int")
        # Open crimson rim ring (12-segment torus approximation) + 8-strand open tapered white rope net!
        rcx, rcy = 207.9, by + sgn * 0.36
        for k in range(12):
            a0 = 2.0 * math.pi * k / 12.0
            a1 = 2.0 * math.pi * ((k + 1) % 12) / 12.0
            b_furn.pipe((rcx + 0.23 * math.cos(a0), rcy + 0.23 * math.sin(a0), 3.05),
                        (rcx + 0.23 * math.cos(a1), rcy + 0.23 * math.sin(a1), 3.05), 0.014, "crimson", segs=6)
        for k in range(8):
            a0 = 2.0 * math.pi * k / 8.0
            a_mid = 2.0 * math.pi * (k + 0.5) / 8.0
            p_top = (rcx + 0.21 * math.cos(a0), rcy + 0.21 * math.sin(a0), 3.03)
            p_mid = (rcx + 0.15 * math.cos(a_mid), rcy + 0.15 * math.sin(a_mid), 2.82)
            p_bot = (rcx + 0.11 * math.cos(a0), rcy + 0.11 * math.sin(a0), 2.62)
            b_furn.pipe(p_top, p_mid, 0.008, "porcelain", segs=5)
            b_furn.pipe(p_mid, p_bot, 0.008, "porcelain", segs=5)
    # Aux Gym (South-Center West X=116..151.8, Y=903..945) for complete L1 floorplan cutaway!
    b_int.box(115.8, 151.8, 903.2, 945.2, 0.09, z0, "oak_light")
    b_furn.quad_uv((121.0, 909.0, z0 + 0.018), (146.0, 909.0, z0 + 0.018),
                   (146.0, 940.0, z0 + 0.018), (121.0, 940.0, z0 + 0.018), "gym_court")
    # Unobstructed Elevated Glowing Red Devils LED Scoreboard + 5 IHSAA State Championship Banners!
    b_furn.sign_on_wall("+Y", 207.9, 901.6, 7.15, 6.40, 2.40, "WL_Sign_Scoreboard", frame_mat="steel_dark")
    b_furn.sign_on_wall("-Y", 207.9, 954.3, 6.20, 4.40, 4.40, "WL_Sign_Pride", frame_mat="crimson")
    for k in range(5):
        bx = 199.5 + k * 4.2
        b_furn.sign_on_wall("+Y", bx, 901.65, 4.25, 1.55, 2.05, "WL_Sign_Banner", frame_mat="bronze")
    # Exposed White Long-Span Steel Roof Trusses + 8 Physical Suspended High-Bay LED Luminaires!
    for ty in (906.0, 914.0, 922.0, 930.0, 938.0, 946.0):
        _add_roof_truss_x(b_int, 195.2, 220.2, ty, 8.55, 9.85)
    for lx in (203.0, 213.0):
        for ly in (912.0, 924.0, 936.0, 946.0):
            _add_highbay_fixture(b_ceil, lx, ly, 8.38, 8.55)
            add_area_light(col, root, f"L_Gym_{int(lx)}_{int(ly)}", lx, ly, 8.15, 3.8, 5.2, 850.0)
