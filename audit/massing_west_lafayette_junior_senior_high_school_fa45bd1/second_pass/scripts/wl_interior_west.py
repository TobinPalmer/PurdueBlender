"""Iconic Athletic, Aquatic, Dining Commons & Performing Arts Interiors for Rank 183 WLJSHS:
- Richard Wachs Aquatic Center / Natatorium (8-lane competition pool, diving well, trusses, WL wall)
- Bob Kelly Family Center for Performing Arts / Auditorium & Slate Lobby
- Red Devil Dining Commons / Cafeteria (crimson corrugated ceiling canopy, booths, RDP Skillet servery)
- Varsity Red Devils Gymnasium (maple court w/ WL center emblem, bleachers, backboards, scoreboard)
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


def build_west_athletic_pac_dining(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build Aquatic Center, Performing Arts Auditorium & Lobby, Cafeteria & Varsity Gym!"""
    z0 = Z_L1_TOP

    # -----------------------------------------------------------------------
    # ROOM 6: RICHARD WACHS AQUATIC CENTER / NATATORIUM (SW Wing, X=84..115, Y=895..945)
    # Exact match to KJG photo 51d7dd4ba5!
    # -----------------------------------------------------------------------
    # Interior separating walls cleanly enclosing Natatorium (white CMU walls!)
    build_seamless_partition(b_int, "X", 115.2, 895.0, 945.4, z0=0.09, z1=10.18, mat_key="cmu_white", thick=0.26)
    build_seamless_partition(b_int, "Y", 945.6, 84.0, 115.2, z0=0.09, z1=10.18, mat_key="cmu_white", thick=0.26)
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
    # 7 Floating Red & White Competition Lane Lines + 8 Starting Blocks + Twin Diving Boards!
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
    # Twin 1m & 3m Diving Boards on North deck overlooking diving well
    for dx, dh in [(96.0, 1.35), (102.5, 2.45)]:
        b_furn.box(dx - 0.28, dx + 0.28, 941.6, 943.6, 0.43, dh, "steel_white")
        b_furn.box(dx - 0.26, dx + 0.26, 938.8, 943.5, dh + 0.02, dh + 0.10, "porcelain")
    # Elevated East Spectator Gallery Deck w/ 3-tier seating benches & glass safety balustrade (51d7dd4ba5!)
    b_int.box(111.4, 114.9, 898.0, 942.0, 2.45, 2.75, "concrete")
    for bt in range(3):
        bx0 = 112.2 + bt * 0.78
        bz = 2.77 + (bt + 1) * 0.36
        b_furn.box(bx0, bx0 + 0.65, 901.0, 938.0, 2.77, bz - 0.04, "steel_white")
        b_furn.box(bx0, bx0 + 0.68, 901.0, 938.0, bz - 0.02, bz + 0.03, "crimson")
    b_iglass.quad_uv((111.42, 898.2, 2.78), (111.42, 941.8, 2.78),
                     (111.42, 941.8, 3.85), (111.42, 898.2, 3.85), "glass_int")
    b_furn.pipe((111.42, 898.2, 3.88), (111.42, 941.8, 3.88), 0.032, "chrome", segs=8)
    # Iconic Vertical Crimson Accent Stripes strictly BETWEEN West clerestory windows, US Flag & WL SWIMMING!
    for sy in (905.5, 913.0, 920.5, 927.5):
        b_furn.box(84.10, 84.16, sy - 0.45, sy + 0.45, 3.80, 7.20, "crimson")
    b_furn.sign_on_wall("+X", 84.12, 933.0, 5.40, 6.20, 3.30, "WL_Sign_USFlag", frame_mat=None)
    b_furn.sign_on_wall("-Y", 99.8, 945.42, 5.20, 8.20, 5.60, "WL_Sign_Swim", frame_mat=None)
    # Exposed White Long-Span Open-Web Steel Roof Trusses + Galvanized Round HVAC Ducts!
    for ty in (902.0, 910.0, 918.0, 926.0, 934.0, 941.0):
        _add_roof_truss_x(b_int, 84.2, 114.9, ty, 8.45, 9.85)
    for dx in (91.5, 107.5):
        b_int.pipe((dx, 896.5, 8.15), (dx, 944.0, 8.15), 0.42, "galv", segs=14)
    for lx in (94.0, 105.0):
        for ly in (906.0, 918.0, 934.0):
            add_area_light(col, root, f"L_Pool_{int(lx)}_{int(ly)}", lx, ly, 8.25, 4.5, 6.0, 950.0)

    # -----------------------------------------------------------------------
    # ROOM 7: BOB KELLY FAMILY CENTER FOR PERFORMING ARTS / AUDITORIUM & LOBBY
    # Exact match to KJG photos 2a004ed21b, e71043faab & f82d1c03f7!
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "Y", 946.0, 96.0, 185.0, z0=0.09, z1=9.80, mat_key="plaster", thick=0.24)
    build_seamless_partition(b_int, "Y", 976.0, 96.0, 185.0, z0=0.09, z1=9.80, mat_key="plaster", thick=0.24)
    build_seamless_partition(b_int, "X", 178.5, 946.2, 975.8, doors=[(954.0, 958.0, "open"), (964.0, 968.0, "open")],
                             z0=0.09, z1=9.80, mat_key="acoustic_dark", thick=0.24)
    # Auditorium House Floor (X=132..178, Y=946.4..975.6) + Raised Proscenium Stage (X=104..132)
    b_int.box(132.0, 178.2, 946.4, 975.6, 0.09, z0, "carpet")
    # Dark Proscenium Stage Apron & Curved Brick/Oak Orchestra Pit Wall (2a004ed21b! >=18 mm clear!)
    b_furn.box(106.0, 131.95, 949.0, 973.0, 0.14, 1.12, "steel_dark")
    b_furn.box(132.05, 133.2, 951.0, 971.0, 0.14, 1.04, "brick_red")
    b_furn.box(132.02, 133.3, 950.9, 971.1, 1.06, 1.16, "oak_light")
    # Deep Crimson Velvet Proscenium Header & Side Wing Curtains + White Acoustic Shell & Choral Risers!
    b_furn.box(128.5, 129.6, 948.0, 974.0, 6.20, 8.80, "crimson")
    b_furn.box(128.5, 129.6, 947.0, 952.5, 1.15, 6.18, "crimson")
    b_furn.box(128.5, 129.6, 969.5, 975.0, 1.15, 6.18, "crimson")
    b_furn.box(112.0, 112.6, 953.0, 969.0, 1.15, 6.80, "plaster")  # Cyclorama acoustic shell
    for r in range(4):
        b_furn.box(115.0 + r * 0.9, 115.8 + r * 0.9, 954.5, 967.5, 1.15, 1.38 + (3 - r) * 0.22, "steel_white")
    # Sweeping 3-Bank Tiered Theater Seating (12 rows ascending East X=137..171, oak shell backs & charcoal cushions!)
    for row in range(12):
        rx = 138.0 + row * 2.55
        rz = z0 + row * 0.18
        b_int.box(rx - 1.15, rx + 1.35, 947.2, 974.8, z0 + 0.018, rz + 0.08, "carpet")
        # 3 seating banks (South Y=948..955, Center Y=956.8..965.2, North Y=967..974)
        for by0, by1 in [(948.4, 954.6), (957.0, 965.0), (967.4, 973.6)]:
            n_s = int((by1 - by0) / 0.66)
            for s in range(n_s):
                sy = by0 + 0.33 + s * 0.66
                b_furn.box(rx - 0.06, rx + 0.14, sy - 0.08, sy + 0.08, rz + 0.098, rz + 0.40, "steel_dark")  # Grounded pedestal
                b_furn.box(rx - 0.18, rx + 0.20, sy - 0.24, sy + 0.24, rz + 0.42, rz + 0.52, "fabric_charcoal")
                b_furn.box(rx + 0.225, rx + 0.30, sy - 0.25, sy + 0.25, rz + 0.44, rz + 0.96, "oak_light")
        # Warm glowing aisle step lights along both center aisles (>=18 mm clear of carpet riser!)
        for ay in (955.8, 966.2):
            b_furn.box(rx - 1.12, rx - 1.02, ay - 0.12, ay + 0.12, rz + 0.098, rz + 0.125, "emit_warm")
    # Dark Upper Acoustic Side Panels + Full Acoustic Plenum Ceiling + Sweeping White Ceiling Clouds!
    b_ceil.box(106.0, 178.2, 946.36, 975.64, 9.30, 9.48, "acoustic_dark")
    for sy_w in (946.4, 975.5):
        b_furn.box(133.0, 177.5, sy_w - 0.08, sy_w + 0.08, 2.80, 9.25, "acoustic_dark")
        b_furn.box(133.0, 177.5, sy_w - 0.08, sy_w + 0.08, 0.14, 2.75, "brick_red")
    for cx_c in (137.0, 147.0, 157.0, 167.0):
        b_ceil.box(cx_c - 4.0, cx_c + 4.0, 948.5, 973.5, 8.20, 8.55, "act_ceil")
        add_area_light(col, root, f"L_Aud_{int(cx_c)}", cx_c, 961.0, 8.05, 4.0, 12.0, 560.0, (1.0, 0.94, 0.84))
    add_area_light(col, root, "L_Aud_Stage", 123.0, 961.0, 7.60, 4.0, 12.0, 780.0, (0.85, 0.84, 1.0))

    # Dark-Slate Kelly Family Performing Arts Center Lobby (X=178.8..185.2, Y=946.4..975.8, f82d1c03f7!)
    b_int.box(178.8, 185.2, 946.4, 975.6, 0.09, z0, "carpet")
    b_ceil.box(178.7, 185.3, 946.3, 975.8, 3.30, 3.42, "oak_light")
    b_furn.sign_on_wall("+X", 178.66, 954.0, 2.35, 3.60, 1.15, "WL_Sign_PAC", frame_mat="steel_dark")
    # Illuminated Playbill / Award Display Case + Crimson Velvet Lobby Bench (f82d1c03f7!)
    b_furn.box(178.72, 179.15, 960.0, 964.4, z0 + 0.85, z0 + 2.35, "steel_dark")
    b_furn.box(179.17, 179.22, 960.3, 964.1, z0 + 1.05, z0 + 2.15, "crimson")
    for py in (960.9, 962.2, 963.5):
        b_furn.box(179.24, 179.28, py - 0.36, py + 0.36, z0 + 1.25, z0 + 1.98, "porcelain")
    b_furn.box(181.4, 182.6, 959.0, 962.6, z0 + 0.018, z0 + 0.44, "fabric_red")
    add_area_light(col, root, "L_PAC_Lobby", 182.0, 954.0, 3.15, 2.0, 6.0, 260.0, (1.0, 0.95, 0.88))
    add_area_light(col, root, "L_PAC_Lobby2", 182.0, 963.0, 3.15, 2.0, 5.0, 240.0, (1.0, 0.95, 0.88))

    # -----------------------------------------------------------------------
    # ROOM 8: RED DEVIL DINING COMMONS / CAFETERIA (South-Central, X=149..194, Y=905..944)
    # -----------------------------------------------------------------------
    build_seamless_partition(b_int, "X", 148.6, 904.8, 945.2, z0=0.09, z1=7.40, mat_key="plaster", thick=0.22)
    # Full-height East wall separating Cafeteria from tall Varsity Gym (Z = 0.09..10.20 -> ZERO Gym sky gap!)
    build_seamless_partition(b_int, "X", 194.8, 901.6, 945.8, doors=[(922.0, 926.0, "open")],
                             z0=0.09, z1=10.20, mat_key="cmu_white", thick=0.26)
    # Clean North Cafeteria wall enclosing back-right corridor opening w/ framed double-door arch!
    build_seamless_partition(b_int, "Y", 945.6, 184.8, 194.6, doors=[(187.4, 192.2, "open")],
                             z0=0.09, z1=7.40, mat_key="plaster", thick=0.22)
    # Two-Tone Light & Charcoal Terrazzo Dining Floor (strictly non-overlapping strips -> 0 SAT!)
    b_int.box(149.0, 159.9, 905.2, 944.8, 0.09, z0, "terrazzo")
    b_int.box(183.1, 194.4, 905.2, 944.8, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 905.2, 911.9, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 932.1, 944.8, 0.09, z0, "terrazzo")
    b_int.box(160.0, 183.0, 912.0, 932.0, 0.09, z0, "terrazzo_dark")
    # Iconic CRIMSON CORRUGATED/SLATTED RECESSED CEILING CANOPY w/ Dual Continuous Glowing LED Strips!
    b_ceil.box(149.0, 194.4, 905.2, 944.8, 6.45, 6.60, "acoustic_dark")  # Exposed dark ceiling plenum
    b_ceil.box(163.2, 179.8, 908.0, 936.0, 4.98, 5.25, "plaster")
    for k in range(18):
        sx = 164.2 + k * 0.84
        b_ceil.box(sx, sx + 0.62, 908.4, 935.6, 4.86, 4.955, "crimson_wood")
    b_ceil.box(163.4, 163.8, 908.4, 935.6, 4.86, 4.955, "emit_cool")
    b_ceil.box(179.2, 179.6, 908.4, 935.6, 4.86, 4.955, "emit_cool")
    # Floating Circular White Acoustic Disc Clouds flanking the crimson canopy! (a676652c3b)
    for dx in (155.5, 187.0):
        for dy in (912.0, 918.5, 925.0, 931.5):
            b_ceil.cylinder_z(dx, dy, 4.75, 4.86, 1.35, "act_ceil", segs=18)
    # Red-Cabinetry Dining Servery Counter & "RDP SKILLET • EXPRESS • Pizzeria" Header along North wall (Y=942)!
    b_furn.box(156.0, 186.0, 940.5, 941.6, z0 + 0.018, z0 + 0.95, "crimson")
    b_furn.box(155.9, 186.1, 940.4, 941.8, z0 + 0.970, z0 + 1.03, "chrome")
    b_furn.sign_on_wall("-Y", 171.5, 944.6, 3.05, 14.0, 2.40, "WL_Sign_Servery", frame_mat="oak_light")
    # Blonde-Oak Dining Tables w/ Smooth Curved Black Cafe Chairs + Center Arched Oak Banquette Booths!
    for tx in (166.5, 171.5, 176.5):
        for ty in (914.0, 922.0, 930.0):
            b_furn.box(tx - 1.35, tx + 1.35, ty - 0.55, ty + 0.55, z0 + 0.72, z0 + 0.77, "oak_light")
            for lx_t in (-1.05, 1.05):
                b_furn.cylinder_z(tx + lx_t, ty, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark", segs=8)
            for cx_c in (-0.80, 0.0, 0.80):
                add_curved_chair(b_furn, tx + cx_c, ty - 0.86, z0 + 0.010, yaw=0.0, mat_seat="steel_dark", style="cafe")
                add_curved_chair(b_furn, tx + cx_c, ty + 0.86, z0 + 0.010, yaw=math.pi, mat_seat="steel_dark", style="cafe")
    # Oak banquette booths w/ charcoal upholstered bench seating on both sides (a676652c3b!)
    for ty in (918.0, 926.0):
        b_furn.box(168.5, 174.5, ty - 0.14, ty + 0.14, z0 + 0.018, z0 + 1.48, "oak_light")
        b_furn.box(168.5, 174.5, ty - 0.62, ty - 0.16, z0 + 0.018, z0 + 0.45, "fabric_charcoal")
        b_furn.box(168.5, 174.5, ty + 0.16, ty + 0.62, z0 + 0.018, z0 + 0.45, "fabric_charcoal")
    # White High-Top Communal Tables w/ Slender Barstools (2ea495fab0!)
    for hx in (156.0, 187.0):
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
    # ROOM 9: VARSITY RED DEVILS GYMNASIUM (SE Wing, X=195..220, Y=902..954)
    # -----------------------------------------------------------------------
    # Maple Hardwood Basketball Court w/ Crimson Keys & Bold Center WL Emblem!
    b_int.box(195.44, 220.4, 901.6, 954.4, 0.09, z0, "oak_light")
    b_furn.quad_uv((199.6, 910.0, z0 + 0.016), (216.2, 910.0, z0 + 0.016),
                   (216.2, 944.0, z0 + 0.016), (199.6, 944.0, z0 + 0.016), "gym_court")
    # Grounded 6-Tier Oak & Crimson Stadium Bleachers ascending AWAY from court toward BOTH side walls!
    for tier in range(6):
        zt = z0 + (tier + 1) * 0.36
        # West bleachers: tier 0 closest to court, tier 5 highest against West wall (>=30 mm inter-tier clear!)
        wx0 = 198.25 - tier * 0.55
        b_furn.box(wx0, wx0 + 0.49, 911.0, 943.0, z0 + 0.018, zt - 0.055, "crimson")
        b_furn.box(wx0 - 0.01, wx0 + 0.50, 911.0, 943.0, zt - 0.036, zt, "oak_light")
        # East bleachers: tier 0 closest to court, tier 5 highest against East wall
        ex0 = 217.15 + tier * 0.55
        b_furn.box(ex0, ex0 + 0.49, 911.0, 943.0, z0 + 0.018, zt - 0.055, "crimson")
        b_furn.box(ex0, ex0 + 0.51, 911.0, 943.0, zt - 0.036, zt, "oak_light")
    # Twin Suspended Transparent Framed Glass Backboards w/ Crimson Shooter's Square & Rims!
    for by, sgn in [(912.6, 1.0), (941.4, -1.0)]:
        b_furn.pipe((207.9, by, 4.10), (207.9, by, 8.60), 0.06, "steel_dark", segs=8)
        b_furn.pipe((207.9, by, 5.20), (207.9, by - sgn * 1.4, 8.60), 0.04, "steel_dark", segs=8)
        # 4-bar aluminum perimeter backboard frame (transparent single-sheet glass inside!)
        b_furn.box(206.95, 208.85, by - 0.03, by + 0.03, 2.95, 3.03, "alu_silver")
        b_furn.box(206.95, 208.85, by - 0.03, by + 0.03, 3.97, 4.05, "alu_silver")
        b_furn.box(206.95, 207.03, by - 0.03, by + 0.03, 3.05, 3.95, "alu_silver")
        b_furn.box(208.77, 208.85, by - 0.03, by + 0.03, 3.05, 3.95, "alu_silver")
        b_iglass.quad_uv((207.05, by, 3.05), (208.75, by, 3.05),
                         (208.75, by, 3.95), (207.05, by, 3.95), "glass_int")
        b_furn.cylinder_z(207.9, by + sgn * 0.36, 3.04, 3.09, 0.24, "crimson", segs=14)
        b_furn.cylinder_z(207.9, by + sgn * 0.36, 2.66, 3.02, 0.17, "porcelain", segs=10)  # Net sleeve
    # Populate Aux Gym (South-Center West X=116..148, Y=903..945) for complete L1 floorplan cutaway!
    b_int.box(115.8, 148.0, 903.2, 945.2, 0.09, z0, "oak_light")
    b_furn.quad_uv((121.0, 909.0, z0 + 0.018), (143.0, 909.0, z0 + 0.018),
                   (143.0, 940.0, z0 + 0.018), (121.0, 940.0, z0 + 0.018), "gym_court")
    # Glowing Red Devils LED Scoreboard on South Gym Wall + Championship Banners!
    b_furn.sign_on_wall("+Y", 207.9, 901.6, 6.20, 6.20, 2.35, "WL_Sign_Scoreboard", frame_mat="steel_dark")
    b_furn.sign_on_wall("-Y", 207.9, 954.3, 6.20, 4.40, 4.40, "WL_Sign_Pride", frame_mat="crimson")
    for k in range(5):
        bx = 199.5 + k * 4.2
        b_furn.box(bx - 0.9, bx + 0.9, 901.68, 901.76, 3.10, 4.85, "crimson" if k % 2 == 0 else "steel_dark")
    # Exposed White Long-Span Steel Roof Trusses + Invisible High-Bay Cycles AREA Lights!
    for ty in (906.0, 914.0, 922.0, 930.0, 938.0, 946.0):
        _add_roof_truss_x(b_int, 195.6, 220.2, ty, 8.55, 9.85)
    for lx in (203.0, 213.0):
        for ly in (912.0, 924.0, 936.0, 946.0):
            add_area_light(col, root, f"L_Gym_{int(lx)}_{int(ly)}", lx, ly, 8.30, 3.8, 5.2, 850.0)
