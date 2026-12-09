"""1F Interior Builder for Hillenbrand Hall (R185):
- Hillenbrand Dining Court (3 Vaulted Octagonal Pavilions + 4-Station Marketplace Servery + Commercial Kitchen)
- South Rotunda Grand Foyer & 24-Hour Main Desk
- SW 45-deg Diagonal Gallery: The Data Mine Hub, Music Room w/ Baby Grand Piano, Central Laundry & ADA Restrooms."""
import math
from hill_core import (
    OCT_APOTHEM, OCT_NW, OCT_NE, OCT_SE, OCT_SW,
    diag_to_world, oct_verts_2d,
    add_curved_chair, add_plush_sofa, add_recessed_sink_vanity,
    add_grounded_toilet, add_dining_table_set, add_invisible_area_light,
)


def _add_oct_vault_trusses_and_chandelier(mb, cx, cy, z_eave=4.72, z_cup=8.25):
    """Exposed octagonal timber/steel roof trusses, ring beam & suspended brass pendant chandelier."""
    pts_outer = oct_verts_2d(cx, cy, OCT_APOTHEM - 0.42)
    pts_inner = oct_verts_2d(cx, cy, 2.08)
    for k in range(8):
        x0, y0 = pts_outer[k]
        x1, y1 = pts_inner[k]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        p_next = pts_inner[(k + 1) % 8]
        rmx, rmy = 0.5 * (x1 + p_next[0]), 0.5 * (y1 + p_next[1])
        rl = math.hypot(p_next[0] - x1, p_next[1] - y1)
        ryaw = math.atan2(p_next[1] - y1, p_next[0] - x1)
        mb.obox(rmx, rmy, z_cup - 0.12, rl - 0.08, 0.20, 0.24, ryaw, "walnut_wood")
        for s in range(3):
            fm = (s + 0.5) / 3.0
            bx = x0 + dx * fm
            by = y0 + dy * fm
            bz = z_eave + (z_cup - 0.25 - z_eave) * fm
            mb.obox(bx, by, bz, L / 3.0 - 0.08, 0.16, 0.22, yaw, "walnut_wood")
    mb.cyl(cx, cy, 4.18, z_cup - 0.26, 0.03, 0.03, 8, "bronze_metal")
    for k in range(8):
        ang = math.radians(k * 45.0)
        lx = cx + 1.55 * math.cos(ang)
        ly = cy + 1.55 * math.sin(ang)
        mb.cyl(lx, ly, 3.82, 4.08, 0.14, 0.16, 12, "light_fixture")
        mb.cyl(lx, ly, 4.084, 4.14, 0.04, 0.04, 8, "bronze_metal")
        sx, sy = cx + 0.80 * math.cos(ang), cy + 0.80 * math.sin(ang)
        mb.obox(sx, sy, 4.155, 1.40, 0.035, 0.035, ang, "bronze_metal")


def _add_servery_station(mb, cx, cy, z0, yaw_rad, tex_mat, accent_mat="walnut_wood", length=4.6):
    """Marketplace culinary servery station: granite counter, food wells, glass sneeze guard & menu board."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Recessed toe-kick + slatted base (0.0 -> 0.86m) + granite top + stainless tray rail
    mb.obox(cx, cy, z0 + 0.045, length - 0.08, 0.84, 0.09, yaw_rad, "bronze_metal")
    mb.obox(cx, cy, z0 + 0.475, length, 0.92, 0.77, yaw_rad, accent_mat)
    # Stainless customer tray-slide rail along front (+y = +0.52)
    rx, ry = pt(0.0, 0.54)
    mb.obox(rx, ry, z0 + 0.84, length - 0.10, 0.05, 0.03, yaw_rad, "stainless")
    mb.obox(cx, cy, z0 + 0.892, length + 0.08, 1.02, 0.056, yaw_rad, "counter_granite")
    for i in range(4):
        lx = -0.36 * length + i * (0.24 * length)
        px, py = pt(lx, 0.04)
        mb.obox(px, py, z0 + 0.945, 0.74, 0.50, 0.04, yaw_rad, "stainless")
    for lx in (-0.44 * length, 0.0, 0.44 * length):
        px, py = pt(lx, 0.34)
        mb.cyl(px, py, z0 + 0.924, z0 + 1.42, 0.018, 0.018, 8, "stainless")
    p0 = pt(-0.44 * length, 0.34) + (z0 + 1.12,)
    p1 = pt(0.44 * length, 0.34) + (z0 + 1.12,)
    p2 = pt(0.44 * length, 0.20) + (z0 + 1.42,)
    p3 = pt(-0.44 * length, 0.20) + (z0 + 1.42,)
    mb.glass_sheet(p0, p1, p2, p3, "glass_arch")
    bx, by = pt(0.0, -0.30)
    mb.obox(bx, by, z0 + 2.86, length, 0.24, 0.98, yaw_rad, "bronze_metal")
    # 2 dark-bronze ceiling suspension rods anchoring menu canopy cleanly to z=4.30 ceiling!
    for sgn in (-0.38, 0.38):
        rodx, rody = pt(sgn * length, -0.30)
        mb.cyl(rodx, rody, z0 + 3.354, 4.296, 0.024, 0.024, 8, "bronze_metal")
    q0 = pt(0.46 * length, -0.165) + (z0 + 2.40,)
    q1 = pt(-0.46 * length, -0.165) + (z0 + 2.40,)
    q2 = pt(-0.46 * length, -0.165) + (z0 + 3.32,)
    q3 = pt(0.46 * length, -0.165) + (z0 + 3.32,)
    mb.quad_uv(q0, q1, q2, q3, tex_mat)
    hx, hy = pt(0.0, 0.06)
    mb.obox(hx, hy, z0 + 2.34, length - 0.4, 0.10, 0.05, yaw_rad, "light_fixture")


def _add_baby_grand_piano(mb, cx, cy, z0, yaw_rad):
    """Authentic Hillenbrand Music Room centerpiece: sculpted polished ebony Baby Grand Piano."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    for lx, ly in ((-0.64, 0.62), (0.64, 0.62), (0.0, -0.82)):
        px, py = pt(lx, ly)
        mb.cyl(px, py, z0, z0 + 0.05, 0.025, 0.025, 8, "purdue_gold")
        mb.cyl(px, py, z0 + 0.054, z0 + 0.72, 0.045, 0.062, 10, "ebony_piano")
    mb.obox(cx, cy, z0 + 0.85, 1.48, 1.05, 0.26, yaw_rad, "ebony_piano")
    tx, ty = pt(-0.18, -0.80)
    mb.cyl(tx, ty, z0 + 0.728, z0 + 0.972, 0.48, 0.48, 18, "ebony_piano")
    kx, ky = pt(0.0, 0.66)
    mb.obox(kx, ky, z0 + 0.76, 1.38, 0.26, 0.08, yaw_rad, "ebony_piano")
    mb.obox(kx, ky, z0 + 0.818, 1.24, 0.16, 0.03, yaw_rad, "ivory_keys")
    for k in range(-9, 10, 2):
        bkx, bky = pt(k * 0.062, 0.61)
        mb.obox(bkx, bky, z0 + 0.844, 0.022, 0.09, 0.018, yaw_rad, "ebony_piano")
    # Hinged open concert lid angled 26 deg from left rim (-x=-0.68) up to brass prop stick (+x=+0.56)!
    lx, ly = pt(-0.04, -0.12)
    mb.leaf_frond(lx, ly, z0 + 1.24, 1.38, 1.38, 0.032, yaw_rad, -math.radians(24.0), 0.0, "ebony_piano")
    px, py = pt(0.56, 0.04)
    mb.cyl(px, py, z0 + 0.984, z0 + 1.49, 0.012, 0.012, 8, "purdue_gold")
    plx, ply = pt(0.0, 0.34)
    mb.obox(plx, ply, z0 + 0.36, 0.22, 0.05, 0.70, yaw_rad, "ebony_piano")
    for dp in (-0.07, 0.0, 0.07):
        ppx, ppy = pt(dp, 0.44)
        mb.obox(ppx, ppy, z0 + 0.08, 0.028, 0.14, 0.018, yaw_rad, "purdue_gold")
    bx, by = pt(0.0, 1.18)
    for sx in (-0.32, 0.32):
        for sy in (-0.14, 0.14):
            fx, fy = pt(sx, 1.18 + sy)
            mb.cyl(fx, fy, z0, z0 + 0.44, 0.02, 0.024, 8, "ebony_piano")
    mb.obox(bx, by, z0 + 0.474, 0.78, 0.38, 0.06, yaw_rad, "ebony_piano")


def build_interior_dining_and_lobby(mb, collection, root_obj):
    """Build complete 1F Hillenbrand Dining Court + South Rotunda + 45-deg Diagonal Gallery."""
    # === 1. HILLENBRAND DINING COURT ===
    for cx, cy in (OCT_NW, OCT_NE, OCT_SE):
        mb.prism_poly(oct_verts_2d(cx, cy, OCT_APOTHEM - 0.22), 0.008, 0.044, "terrazzo_floor")
        _add_oct_vault_trusses_and_chandelier(mb, cx, cy, z_eave=4.72, z_cup=8.25)
        add_invisible_area_light(f"Light_Oct_{int(abs(cx))}_{int(abs(cy))}", collection, root_obj,
                                 (cx, cy, 4.10), (0.0, 0.0, 0.0), 4.2, 4.2, 1650.0, (1.0, 0.94, 0.84))
    mb.box(-1096.0, -1079.75, -78.1, -55.55, 0.008, 0.044, "terrazzo_floor")
    mb.box(-1102.24, -1096.02, -65.08, -55.55, 0.008, 0.044, "terrazzo_floor")
    mb.box(-1086.58, -1079.75, -55.50, -42.45, 0.008, 0.044, "terrazzo_floor")
    mb.box(-1079.70, -1066.45, -62.45, -55.55, 0.008, 0.044, "terrazzo_floor")
    # Fill diagonal corner triangles around NE octagons (ZERO green grass indoors!)
    for tri in [
        [(-1088.3, -42.46), (-1086.60, -42.46), (-1086.60, -44.20)],
        [(-1079.72, -42.46), (-1077.9, -42.46), (-1079.72, -44.20)],
        [(-1089.40, -55.52), (-1086.60, -55.52), (-1086.60, -52.70)],
        [(-1079.72, -55.52), (-1076.90, -55.52), (-1079.72, -52.70)],
        [(-1079.72, -62.48), (-1076.90, -62.48), (-1079.72, -65.30)],
        [(-1066.46, -55.52), (-1066.46, -53.9), (-1068.20, -55.52)],
        [(-1066.46, -64.3), (-1066.46, -62.48), (-1068.20, -62.48)],
    ]:
        mb.prism_poly(tri, 0.008, 0.044, "terrazzo_floor")
        mb.prism_poly(tri, 4.30, 4.43, "ceiling_white")
    mb.box(-1096.0, -1079.75, -78.1, -55.55, 4.30, 4.43, "ceiling_white")
    mb.box(-1102.24, -1096.02, -65.08, -55.55, 4.30, 4.43, "ceiling_white")
    mb.box(-1086.58, -1079.75, -55.50, -42.45, 4.30, 4.43, "ceiling_white")
    mb.box(-1079.70, -1066.45, -62.45, -55.55, 4.30, 4.43, "ceiling_white")
    # Matching watertight floor slab for Central Crossing Concourse (links NE Dining -> SW Bar -> Towers!)
    p_nw_sw = diag_to_world(8.46, -18.70)
    p_se_sw = diag_to_world(8.46, 18.20)
    cross_floor = [
        (-1115.48, -59.18), (-1109.45, -59.18), (-1102.62, -65.12), (-1096.05, -65.12),
        (-1096.05, -78.14), (-1089.40, -78.54), (-1083.58, -85.20), (-1083.58, -91.26),
        (-1089.56, -91.26), (-1089.56, -97.35), p_se_sw, p_nw_sw, (-1121.65, -65.28), (-1115.48, -65.28),
    ]
    mb.prism_poly(cross_floor, 0.008, 0.044, "lobby_tile")

    for idx_o, (ocx, ocy) in enumerate((OCT_NW, OCT_NE, OCT_SE)):
        add_dining_table_set(mb, ocx, ocy, 0.042, math.radians(45 * idx_o), seats=6)
        for k in range(6):
            a = math.radians(k * 60.0 + 15.0)
            tx, ty = ocx + 4.35 * math.cos(a), ocy + 4.35 * math.sin(a)
            add_dining_table_set(mb, tx, ty, 0.042, a + math.pi * 0.5, seats=4)

    mb.box(-1085.4, -1080.8, -46.80, -46.52, 3.15, 4.28, "walnut_wood")
    mb.quad_uv((-1081.0, -46.50, 3.22), (-1085.2, -46.50, 3.22),
               (-1085.2, -46.50, 4.24), (-1081.0, -46.50, 4.24), "tex_dining_sign")
    mb.box(-1083.8, -1082.4, -46.2, -45.5, 0.042, 1.12, "walnut_wood")
    mb.box(-1083.85, -1082.35, -46.25, -45.45, 1.124, 1.18, "counter_granite")
    add_invisible_area_light("Light_Dining_Entry", collection, root_obj,
                             (-1083.1, -48.5, 4.15), (0.0, 0.0, 0.0), 3.6, 3.6, 1100.0)

    _add_servery_station(mb, -1091.2, -60.5, 0.042, math.radians(-90.0), "tex_menu_safebytes", "int_wall_accent", 5.2)
    _add_servery_station(mb, -1085.0, -69.8, 0.042, 0.0, "tex_menu_comfort", "walnut_wood", 5.2)
    _add_servery_station(mb, -1080.4, -60.5, 0.042, math.radians(90.0), "tex_menu_grill", "walnut_wood", 4.8)
    _add_servery_station(mb, -1085.6, -61.5, 0.042, 0.0, "tex_menu_salad", "oak_wood", 4.2)
    add_invisible_area_light("Light_Dining_Servery", collection, root_obj,
                             (-1085.8, -62.5, 4.15), (0.0, 0.0, 0.0), 5.5, 5.5, 1850.0)

    mb.box(-1095.8, -1088.2, -77.8, -70.75, 0.042, 0.06, "kitchen_tile")
    mb.box(-1095.8, -1088.2, -70.72, -70.55, 0.042, 4.28, "int_wall")
    mb.box(-1095.2, -1090.4, -77.2, -76.2, 0.062, 0.94, "stainless")
    mb.box(-1095.2, -1090.4, -77.3, -76.1, 2.25, 2.85, "stainless")
    mb.box(-1094.6, -1090.8, -74.2, -73.0, 0.062, 0.92, "stainless")
    mb.box(-1089.6, -1088.4, -77.2, -73.2, 0.062, 2.45, "stainless")

    # === 2. SOUTH ROTUNDA GRAND FOYER & 24-HOUR MAIN DESK (OCT_SW) ===
    mb.prism_poly(oct_verts_2d(OCT_SW[0], OCT_SW[1], OCT_APOTHEM - 0.34), 0.008, 0.044, "lobby_tile")
    _add_oct_vault_trusses_and_chandelier(mb, OCT_SW[0], OCT_SW[1], z_eave=4.72, z_cup=8.65)
    add_invisible_area_light("Light_South_Rotunda", collection, root_obj,
                             (OCT_SW[0], OCT_SW[1], 4.20), (0.0, 0.0, 0.0), 4.5, 4.5, 1700.0)
    dcx, dcy = OCT_SW[0] - 1.2, OCT_SW[1] + 1.4
    mb.obox(dcx, dcy, 0.522, 4.4, 0.86, 0.96, math.radians(-45.0), "oak_wood")
    mb.obox(dcx, dcy, 1.032, 4.55, 0.96, 0.056, math.radians(-45.0), "counter_granite")
    for dm in (-1.0, 1.0):
        mx = dcx + dm * 0.707
        my = dcy - dm * 0.707
        mb.cyl(mx, my, 1.064, 1.23, 0.025, 0.025, 8, "bronze_metal")
        mb.obox(mx, my, 1.42, 0.62, 0.05, 0.37, math.radians(-45.0), "bronze_metal")
        sx, sy = mx - 0.032, my - 0.032
        mb.quad_uv((sx - 0.20, sy + 0.20, 1.25), (sx + 0.20, sy - 0.20, 1.25),
                   (sx + 0.20, sy - 0.20, 1.58), (sx - 0.20, sy + 0.20, 1.58), "tex_monitor_desk")
        add_curved_chair(mb, mx - 0.78, my + 0.78, 0.042, math.radians(-135.0), "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, OCT_SW[0] + 2.6, OCT_SW[1] - 2.2, 0.042, math.radians(135.0), 2.1, "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, OCT_SW[0] - 2.2, OCT_SW[1] - 3.6, 0.042, math.radians(45.0), 2.0, "upholstery_gold", "walnut_wood")
    mb.obox(OCT_SW[0] + 0.4, OCT_SW[1] - 2.6, 0.242, 1.25, 0.72, 0.40, math.radians(-45.0), "oak_wood")
    mb.obox(OCT_SW[0] + 4.4, OCT_SW[1] + 0.5, 1.35, 1.25, 0.12, 2.20, math.radians(-45.0), "walnut_wood")
    k0 = (OCT_SW[0] + 4.4 - 0.40, OCT_SW[1] + 0.5 + 0.40, 0.65)
    k1 = (OCT_SW[0] + 4.4 + 0.40, OCT_SW[1] + 0.5 - 0.40, 0.65)
    mb.quad_uv((k0[0] - 0.085, k0[1] - 0.085, 0.65), (k1[0] - 0.085, k1[1] - 0.085, 0.65),
               (k1[0] - 0.085, k1[1] - 0.085, 2.25), (k0[0] - 0.085, k0[1] - 0.085, 2.25), "tex_directory")

    # === 3. SW 45-DEG DIAGONAL GALLERY ===
    # Non-overlapping lobby tile floor + 2 corner fill triangles sealing Oct_SW junction (0 green grass!)
    mb.obox_diag(8.8, 36.0, -18.4, 17.9, 0.008, 0.044, "lobby_tile")
    mb.obox_diag(36.02, 53.5, -18.4, 9.4, 0.008, 0.044, "lobby_tile")
    mb.obox_diag(53.52, 62.6, -6.35, 5.75, 0.008, 0.044, "lobby_tile")
    mb.prism_poly([diag_to_world(36.02, 9.42), diag_to_world(39.2, 9.42), diag_to_world(36.02, 13.0)], 0.008, 0.044, "lobby_tile")
    mb.prism_poly([diag_to_world(49.8, 9.42), diag_to_world(53.4, 9.42), diag_to_world(53.4, 13.0)], 0.008, 0.044, "lobby_tile")
    mb.obox_diag(8.8, 53.5, -18.4, -5.45, 4.30, 4.45, "ceiling_white")
    mb.obox_diag(8.8, 53.5, 5.45, 17.9, 4.30, 4.45, "ceiling_white")

    # 3A. THE DATA MINE COLLABORATIVE HUB
    mb.obox_diag(14.08, 37.92, -4.5, 15.5, 0.042, 0.058, "carpet_datamine")
    mb.obox_diag(13.85, 14.05, -4.5, 15.5, 0.042, 4.28, "int_wall_slate")
    mb.quad_uv(diag_to_world(14.08, -2.6) + (1.05,), diag_to_world(14.08, 3.8) + (1.05,),
               diag_to_world(14.08, 3.8) + (3.85,), diag_to_world(14.08, -2.6) + (3.85,), "tex_datamine_mural")
    mb.obox_diag(37.95, 38.15, -4.5, 5.2, 0.042, 4.28, "int_wall")
    mb.quad_uv(diag_to_world(37.92, 3.4) + (1.20,), diag_to_world(37.92, -1.6) + (1.20,),
               diag_to_world(37.92, -1.6) + (3.55,), diag_to_world(37.92, 3.4) + (3.55,), "tex_phoenix_board")
    yaw_d = math.radians(-135.0)
    for tu, tv in ((19.5, 0.5), (26.5, 0.5), (33.0, 0.5), (20.0, 8.5), (26.5, 9.5), (33.0, 8.5)):
        tcx, tcy = diag_to_world(tu, tv)
        mb.obox(tcx, tcy, 0.74, 2.40, 1.15, 0.05, yaw_d, "oak_wood")
        for lu in (-1.0, 1.0):
            for lv in (-0.45, 0.45):
                lx, ly = diag_to_world(tu + lu, tv + lv)
                mb.cyl(lx, ly, 0.06, 0.712, 0.03, 0.03, 8, "bronze_metal")
        for du in (-0.55, 0.55):
            mcx, mcy = diag_to_world(tu + du, tv)
            mb.cyl(mcx, mcy, 0.768, 0.936, 0.02, 0.02, 8, "bronze_metal")
            mb.obox(mcx, mcy, 1.12, 0.64, 0.05, 0.36, yaw_d, "bronze_metal")
            # Show glowing JupyterLab dashboard screen on BOTH sides of monitor pair!
            mb.quad_uv(diag_to_world(tu + du - 0.28, tv - 0.040) + (0.95,),
                       diag_to_world(tu + du + 0.28, tv - 0.040) + (0.95,),
                       diag_to_world(tu + du + 0.28, tv - 0.040) + (1.28,),
                       diag_to_world(tu + du - 0.28, tv - 0.040) + (1.28,), "tex_monitor_datamine")
            mb.quad_uv(diag_to_world(tu + du + 0.28, tv + 0.040) + (0.95,),
                       diag_to_world(tu + du - 0.28, tv + 0.040) + (0.95,),
                       diag_to_world(tu + du - 0.28, tv + 0.040) + (1.28,),
                       diag_to_world(tu + du + 0.28, tv + 0.040) + (1.28,), "tex_monitor_datamine")
        for du in (-0.62, 0.62):
            for dv, ch_y in ((-0.88, yaw_d), (0.88, yaw_d + math.pi)):
                ccx, ccy = diag_to_world(tu + du, tv + dv)
                add_curved_chair(mb, ccx, ccy, 0.06, ch_y, "upholstery_navy", "oak_wood")
    # Suspended white architectural linear LED light bars in Data Mine Clerestory Nave
    for lu in (19.5, 26.5, 33.0):
        mb.obox_diag(lu - 0.14, lu + 0.14, -4.2, 4.2, 4.18, 4.28, "light_fixture")
        for lv in (-3.6, 3.6):
            rx, ry = diag_to_world(lu, lv)
            mb.cyl(rx, ry, 4.284, 5.95, 0.015, 0.015, 6, "stainless")
    px, py = diag_to_world(19.5, 11.5)
    mb.obox(px, py, 0.52, 1.45, 0.72, 0.92, yaw_d, "walnut_wood")
    mb.obox(px, py, 1.24, 0.85, 0.62, 0.51, yaw_d, "hvac_white")
    add_invisible_area_light("Light_DataMine_1", collection, root_obj,
                             diag_to_world(21.0, 2.5) + (4.20,), (0.0, 0.0, 0.0), 4.5, 4.5, 1800.0)
    add_invisible_area_light("Light_DataMine_2", collection, root_obj,
                             diag_to_world(31.5, 2.5) + (4.20,), (0.0, 0.0, 0.0), 4.5, 4.5, 1800.0)

    # 3B. DEDICATED MUSIC PRACTICE ROOM WITH BABY GRAND PIANO
    mb.obox_diag(38.32, 48.32, -17.6, -6.34, 0.042, 0.06, "oak_wood")
    mb.obox_diag(38.15, 38.30, -17.6, -6.2, 0.042, 4.28, "int_wall")
    mb.obox_diag(48.35, 48.50, -17.6, -6.2, 0.042, 4.28, "int_wall")
    mb.obox_diag(38.32, 42.5, -6.32, -6.18, 0.042, 4.28, "int_wall")
    mb.obox_diag(44.5, 48.32, -6.32, -6.18, 0.042, 4.28, "int_wall")
    for sv in range(-16, -7):
        mb.obox_diag(48.24, 48.32, sv - 0.14, sv + 0.14, 0.30, 3.60, "oak_wood")
    # Warm woven rug beneath Baby Grand Piano + music stand + listening chairs
    mb.obox_diag(40.8, 46.4, -15.0, -9.4, 0.062, 0.074, "carpet_datamine")
    pcx, pcy = diag_to_world(43.6, -12.2)
    _add_baby_grand_piano(mb, pcx, pcy, 0.076, yaw_d + math.radians(25.0))
    # Music stand with white sheet music beside piano + 2 listening chairs
    msx, msy = diag_to_world(41.8, -10.8)
    mb.cyl(msx, msy, 0.076, 1.15, 0.016, 0.014, 8, "bronze_metal")
    mb.cyl(msx, msy, 0.076, 0.11, 0.18, 0.04, 8, "bronze_metal")
    mb.leaf_frond(msx, msy, 1.20, 0.44, 0.022, 0.32, yaw_d + 0.5, 0.0, 0.35, "bronze_metal")
    mb.leaf_frond(msx + 0.02, msy + 0.02, 1.235, 0.34, 0.010, 0.24, yaw_d + 0.5, 0.0, 0.35, "bed_linen")
    for lv in (-14.2, -10.2):
        lcx, lcy = diag_to_world(46.2, lv)
        add_curved_chair(mb, lcx, lcy, 0.076, yaw_d - math.radians(90.0), "upholstery_gold", "walnut_wood")
    # Recessed ceiling LED downlights in Music Room
    for lu in (41.2, 45.8):
        for lv in (-14.5, -9.8):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    mb.quad_uv(diag_to_world(38.36, -13.2) + (1.15,), diag_to_world(38.36, -11.4) + (1.15,),
               diag_to_world(38.36, -11.4) + (3.25,), diag_to_world(38.36, -13.2) + (3.25,), "tex_campus_art")
    add_invisible_area_light("Light_Music_Room", collection, root_obj,
                             diag_to_world(43.5, -12.0) + (4.10,), (0.0, 0.0, 0.0), 3.4, 3.4, 1300.0)

    # 3C. CENTRAL LAUNDRY ROOM
    mb.obox_diag(14.18, 26.32, -17.6, -6.34, 0.042, 0.06, "bath_tile")
    mb.obox_diag(14.0, 14.15, -17.6, -6.2, 0.042, 4.28, "int_wall")
    mb.obox_diag(26.35, 26.50, -17.6, -6.2, 0.042, 4.28, "int_wall")
    mb.obox_diag(14.18, 19.0, -6.32, -6.18, 0.042, 4.28, "int_wall")
    mb.obox_diag(21.2, 26.32, -6.32, -6.18, 0.042, 4.28, "int_wall")
    # 6 Stacked Commercial Front-Load Washers/Dryers along SOLID interior u=14.2 wall (CLEAR of windows!)
    # Sculpted with true circular stainless porthole bezels + dark circular glass drums + control dials!
    for i in range(6):
        lv = -16.2 + i * 1.48
        mb.obox_diag(14.24, 15.16, lv - 0.42, lv + 0.42, 0.062, 1.06, "stainless")
        mb.obox_diag(14.24, 15.16, lv - 0.42, lv + 0.42, 1.10, 2.08, "hvac_white")
        # Circular porthole bezel + dark glass drum (8-sided ring rotated to face +u!)
        for z_drum in (0.56, 1.56):
            dcx, dcy = diag_to_world(15.195, lv)
            mb.leaf_frond(dcx, dcy, z_drum, 0.025, 0.50, 0.50, yaw_d, 0.0, math.radians(45.0), "bronze_metal")
            d2x, d2y = diag_to_world(15.225, lv)
            mb.leaf_frond(d2x, d2y, z_drum, 0.025, 0.50, 0.50, yaw_d, 0.0, 0.0, "bronze_metal")
            gcx, gcy = diag_to_world(15.255, lv)
            mb.leaf_frond(gcx, gcy, z_drum, 0.022, 0.36, 0.36, yaw_d, 0.0, math.radians(22.5), "ebony_piano")
            # Control strip above drum
            mb.obox_diag(15.17, 15.21, lv - 0.36, lv + 0.36, z_drum + 0.34, z_drum + 0.44, "bronze_metal")
    # Articulated Oak Folding Counter w/ toe-kick + 2 hollow laundry baskets & detergent jugs
    mb.obox_diag(19.0, 23.6, -12.2, -10.8, 0.062, 0.14, "bronze_metal")
    mb.obox_diag(18.9, 23.7, -12.3, -10.7, 0.144, 0.90, "oak_wood")
    mb.obox_diag(18.85, 23.75, -12.35, -10.65, 0.904, 0.96, "counter_granite")
    for bu in (20.2, 22.4):
        mb.obox_diag(bu - 0.32, bu + 0.32, -11.75, -11.25, 0.964, 1.00, "upholstery_navy")
        mb.obox_diag(bu - 0.32, bu - 0.28, -11.75, -11.25, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu + 0.28, bu + 0.32, -11.75, -11.25, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu - 0.27, bu + 0.27, -11.75, -11.71, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu - 0.27, bu + 0.27, -11.29, -11.25, 1.004, 1.24, "upholstery_navy")
    mb.obox_diag(21.2, 21.42, -11.6, -11.4, 0.964, 1.24, "upholstery_gold")  # HE detergent jug
    for lu in (17.5, 22.8):
        for lv in (-14.5, -9.8):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    add_invisible_area_light("Light_Laundry", collection, root_obj,
                             diag_to_world(20.2, -12.0) + (4.10,), (0.0, 0.0, 0.0), 4.0, 3.6, 1350.0)

    # 3D. SUBWAY-TILED ADA RESTROOMS
    mb.obox_diag(26.55, 38.12, -17.6, -6.34, 0.042, 0.06, "bath_tile")
    mb.obox_diag(26.65, 31.2, -6.32, -6.18, 0.042, 4.28, "int_wall")
    mb.obox_diag(33.2, 37.95, -6.32, -6.18, 0.042, 4.28, "int_wall")
    # Subway tile wainscot + recessed stainless paper-towel dispenser & waste bin + downlights
    mb.obox_diag(26.52, 26.60, -17.5, -6.35, 0.062, 2.15, "subway_tile")
    mb.obox_diag(37.98, 38.08, -17.5, -6.35, 0.062, 2.15, "subway_tile")
    vcx, vcy = diag_to_world(27.00, -12.0)
    add_recessed_sink_vanity(mb, vcx, vcy, 0.062, yaw_d + math.radians(-90.0), width=2.60, bowls=2)
    mb.obox_diag(26.62, 26.68, -13.35, -10.65, 1.12, 2.18, "mirror_glass")
    # Recessed brushed-stainless paper-towel dispenser + grounded waste bin beside vanity!
    mb.obox_diag(26.62, 26.78, -9.85, -9.35, 1.12, 1.82, "stainless")
    mb.obox_diag(26.64, 26.98, -9.82, -9.38, 0.062, 0.74, "stainless")
    for lu in (29.5, 34.5):
        for lv in (-14.5, -10.2):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    for idx_s, sv in enumerate((-15.4, -13.2, -11.0)):
        # Grounded floor-anchored front pilaster + divider panel (ZERO floating stalls!)
        mb.obox_diag(34.76, 34.92, sv - 1.10, sv - 0.94, 0.062, 2.12, "int_wall_slate")
        mb.obox_diag(34.94, 37.80, sv - 1.05, sv - 0.98, 0.30, 2.04, "int_wall_slate")
        tcx, tcy = diag_to_world(37.1, sv)
        add_grounded_toilet(mb, tcx, tcy, 0.062, yaw_d + math.radians(90.0))
        dcx, dcy = diag_to_world(34.84, sv)
        door_yaw = yaw_d + math.radians(50.0 if idx_s == 1 else 90.0)
        mb.obox(dcx, dcy, 1.18, 0.86, 0.045, 1.72, door_yaw, "int_wall_slate")
    # Closing end pilaster + continuous chrome headrail above all 3 stalls
    mb.obox_diag(34.76, 34.92, -9.96, -9.80, 0.062, 2.12, "int_wall_slate")
    mb.obox_diag(34.80, 34.88, -16.50, -9.80, 2.128, 2.18, "stainless")
    add_invisible_area_light("Light_Restroom", collection, root_obj,
                             diag_to_world(32.2, -12.0) + (4.10,), (0.0, 0.0, 0.0), 3.6, 3.6, 1300.0)
