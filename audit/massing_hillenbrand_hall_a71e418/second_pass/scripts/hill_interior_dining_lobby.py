"""1F Interior Builder for Hillenbrand Hall (R185, r02):
- Watertight floors/ceilings (0 green grass, 0 sky leaks, 0 chandelier clipping, 0 raw brick indoors)
- Continuous structural walnut octagon rafters & brass chandeliers
- Detailed 4-Station Marketplace Servery w/ food wells, sneeze guards, plates & beverage island
- Open Commercial Kitchen (exhaust hood, grill, combi ovens, prep island, walk-in cooler)
- Illuminated & Furnished 1F Central Crossing Concourse + South Rotunda Main Desk & Mailroom
- SW 45-deg Diagonal Gallery: Data Mine Hub, Music Room, Central Laundry (24-seg circular portholes),
  Right-Sized 4-Wall-Tiled ADA Restrooms & Furnished SW Storage/Mechanical Room."""
import math
from hill_core import (
    OCT_APOTHEM, OCT_NW, OCT_NE, OCT_SE, OCT_SW,
    diag_to_world, oct_verts_2d,
    add_curved_chair, add_plush_sofa, add_recessed_sink_vanity,
    add_grounded_toilet, add_dining_table_set, add_invisible_area_light,
)


def _add_oct_vault_trusses_and_chandelier(mb, cx, cy, z_eave=4.72, z_cup=8.15):
    """Continuous pitched structural walnut hip rafters, cupola ring beam & brass chandelier."""
    pts_outer = oct_verts_2d(cx, cy, OCT_APOTHEM - 0.36)
    pts_inner = oct_verts_2d(cx, cy, 2.08)
    for k in range(8):
        x0, y0 = pts_outer[k]
        x1, y1 = pts_inner[k]
        p_next = pts_inner[(k + 1) % 8]
        rmx, rmy = 0.5 * (x1 + p_next[0]), 0.5 * (y1 + p_next[1])
        rl = math.hypot(p_next[0] - x1, p_next[1] - y1)
        ryaw = math.atan2(p_next[1] - y1, p_next[0] - x1)
        mb.obox(rmx, rmy, z_cup - 0.14, rl - 0.04, 0.22, 0.26, ryaw, "walnut_wood")
        # ONE SINGLE CONTINUOUS structural walnut hip beam from wall plate straight into cupola ring!
        mb.cyl_axis((x0, y0, z_eave + 0.06), (x1, y1, z_cup - 0.18), 0.11, 0.10, 8, "walnut_wood")
    # Suspended brass pendant chandelier
    mb.cyl(cx, cy, 4.18, z_cup - 0.24, 0.032, 0.032, 8, "bronze_metal")
    mb.cyl(cx, cy, 4.10, 4.20, 0.18, 0.14, 12, "purdue_gold")
    for k in range(8):
        ang = math.radians(k * 45.0)
        lx = cx + 1.55 * math.cos(ang)
        ly = cy + 1.55 * math.sin(ang)
        mb.cyl(lx, ly, 3.82, 4.08, 0.14, 0.16, 12, "light_fixture")
        mb.cyl(lx, ly, 4.084, 4.14, 0.04, 0.04, 8, "bronze_metal")
        sx, sy = cx + 0.80 * math.cos(ang), cy + 0.80 * math.sin(ang)
        mb.obox(sx, sy, 4.155, 1.40, 0.035, 0.035, ang, "bronze_metal")


def _add_servery_station(mb, cx, cy, z0, yaw_rad, tex_mat, accent_mat="walnut_wood", length=4.6):
    """Detailed marketplace servery station: granite counter, 3D stainless chafing wells filled
    with colorful dishes, plate stacks, tongs, angled clear glass sneeze guard & illuminated menu board."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    mb.obox(cx, cy, z0 + 0.045, length - 0.08, 0.84, 0.09, yaw_rad, "bronze_metal")
    mb.obox(cx, cy, z0 + 0.475, length, 0.92, 0.77, yaw_rad, accent_mat)
    # Stainless customer tray-slide rail along front (+y = +0.54)
    rx, ry = pt(0.0, 0.54)
    mb.obox(rx, ry, z0 + 0.84, length - 0.10, 0.05, 0.03, yaw_rad, "stainless")
    mb.obox(cx, cy, z0 + 0.892, length + 0.08, 1.02, 0.056, yaw_rad, "counter_granite")
    # 4 Stainless Chafing Food Wells filled with appetizing prepared dishes + serving tongs!
    food_mats = ("food_mac", "food_roast", "food_greens", "food_tomato")
    for i in range(4):
        lx = -0.32 * length + i * (0.21 * length)
        px, py = pt(lx, 0.04)
        mb.obox(px, py, z0 + 0.935, 0.68, 0.48, 0.024, yaw_rad, "stainless")
        # Raised rim frame + colorful culinary dish nestled inside pan
        mb.obox(px, py, z0 + 0.958, 0.58, 0.38, 0.018, yaw_rad, food_mats[i % 4])
        tx, ty = pt(lx + 0.18, 0.14)
        mb.obox(tx, ty, z0 + 0.976, 0.22, 0.025, 0.012, yaw_rad + 0.4, "stainless")
    # Stacked white porcelain dinner plates at both station ends!
    for end_s in (-0.45 * length, 0.45 * length):
        plx, ply = pt(end_s, 0.12)
        mb.cyl(plx, ply, z0 + 0.924, z0 + 1.14, 0.14, 0.14, 16, "porcelain_white")
    # Chrome sneeze-guard posts + angled clear glass sneeze-guard canopy
    for lx in (-0.43 * length, 0.0, 0.43 * length):
        px, py = pt(lx, 0.36)
        mb.cyl(px, py, z0 + 0.924, z0 + 1.44, 0.018, 0.018, 8, "stainless")
        ax, ay = pt(lx, 0.18)
        mb.cyl_axis((px, py, z0 + 1.42), (ax, ay, z0 + 1.48), 0.014, 0.014, 8, "stainless")
    p0 = pt(-0.43 * length, 0.36) + (z0 + 1.10,)
    p1 = pt(0.43 * length, 0.36) + (z0 + 1.10,)
    p2 = pt(0.43 * length, 0.16) + (z0 + 1.48,)
    p3 = pt(-0.43 * length, 0.16) + (z0 + 1.48,)
    mb.glass_sheet(p0, p1, p2, p3, "glass_arch")
    # Suspended menu canopy + dual ceiling rods + warm downlight strip
    bx, by = pt(0.0, -0.30)
    mb.obox(bx, by, z0 + 2.86, length, 0.24, 0.98, yaw_rad, "bronze_metal")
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


def _add_indoor_planter(mb, cx, cy, z0=0.046):
    """Walnut architectural indoor planter w/ organic multi-frond ficus foliage."""
    mb.cyl(cx, cy, z0, z0 + 0.56, 0.32, 0.36, 12, "walnut_wood")
    mb.cyl(cx, cy, z0 + 0.562, z0 + 0.585, 0.31, 0.31, 12, "mulch_soil")
    mb.cyl(cx, cy, z0 + 0.586, z0 + 1.18, 0.032, 0.018, 8, "bark_wood")
    for k in range(18):
        a = k * 2.39996
        r = 0.12 + 0.24 * ((k % 3) / 2.0)
        pz = z0 + 0.96 + 0.52 * ((k + 0.5) / 18.0)
        mb.leaf_frond(cx + r * math.cos(a), cy + r * math.sin(a), pz, 0.24, 0.16, 0.04, a + 0.4, 0.35, 0.3,
                      "foliage_mid" if k % 2 == 0 else "foliage_dark")


def build_interior_dining_and_lobby(mb, collection, root_obj):
    """Build complete watertight 1F Hillenbrand Dining Court + Commercial Kitchen + Central Crossing
    + South Rotunda + 45-deg Diagonal Gallery."""
    # === 1. HILLENBRAND DINING COURT (WATERTIGHT FLOORS & SEALED CEILINGS!) ===
    for cx, cy in (OCT_NW, OCT_NE, OCT_SE):
        mb.prism_poly(oct_verts_2d(cx, cy, OCT_APOTHEM - 0.20), 0.008, 0.044, "terrazzo_floor")
        _add_oct_vault_trusses_and_chandelier(mb, cx, cy, z_eave=4.72, z_cup=8.15)
        add_invisible_area_light(f"Light_Oct_{int(abs(cx))}_{int(abs(cy))}", collection, root_obj,
                                 (cx, cy, 4.10), (0.0, 0.0, 0.0), 4.2, 4.2, 1650.0, (1.0, 0.94, 0.84))
    # Main dining connector slabs + ALL 9 perimeter octagon corner spandrel triangles (ZERO grass or sky!)
    for bx0, bx1, by0, by1 in [
        (-1096.0, -1079.75, -78.40, -55.55),
        (-1102.45, -1096.02, -65.08, -55.55),
        (-1086.58, -1079.75, -55.50, -42.38),
        (-1079.70, -1066.38, -62.45, -55.55),
    ]:
        mb.box(bx0, bx1, by0, by1, 0.008, 0.044, "terrazzo_floor")
        mb.box(bx0, bx1, by0, by1, 4.30, 4.43, "ceiling_white")
    for tri in [
        [(-1088.35, -42.38), (-1086.60, -42.38), (-1086.60, -44.22)],
        [(-1079.72, -42.38), (-1077.85, -42.38), (-1079.72, -44.22)],
        [(-1091.42, -55.52), (-1086.60, -55.52), (-1086.60, -50.74)],
        [(-1079.72, -55.52), (-1074.90, -55.52), (-1079.72, -50.74)],
        [(-1079.72, -62.48), (-1074.90, -62.48), (-1079.72, -67.32)],
        [(-1066.38, -55.52), (-1066.38, -53.85), (-1068.25, -55.52)],
        [(-1066.38, -64.35), (-1066.38, -62.48), (-1068.25, -62.48)],
        [(-1102.45, -55.52), (-1097.95, -55.52), (-1102.45, -50.74)],
        [(-1079.72, -78.40), (-1074.98, -78.40), (-1079.72, -73.84)],
    ]:
        mb.prism_poly(tri, 0.008, 0.044, "terrazzo_floor")
        mb.prism_poly(tri, 4.30, 4.43, "ceiling_white")
    # Continuous watertight terrazzo subfloor under NE Dining octagon-to-connector joints (Z=-0.014..-0.002 -> 0 SAT, 0 grass slivers!)
    mb.box(-1095.5, -1071.0, -71.5, -47.0, -0.014, -0.002, "terrazzo_floor")
    # Recessed LED ceiling downlights across Dining Entry & Servery ceiling soffits!
    for lx in (-1092.0, -1086.0, -1083.0, -1080.0, -1073.0):
        for ly in (-48.0, -58.5, -65.5):
            mb.cyl(lx, ly, 4.26, 4.296, 0.17, 0.17, 12, "light_fixture")

    # Dining tables in all 3 octagonal pavilions
    for idx_o, (ocx, ocy) in enumerate((OCT_NW, OCT_NE, OCT_SE)):
        add_dining_table_set(mb, ocx, ocy, 0.046, math.radians(45 * idx_o), seats=6)
        for k in range(6):
            a = math.radians(k * 60.0 + 15.0)
            tx, ty = ocx + 4.35 * math.cos(a), ocy + 4.35 * math.sin(a)
            add_dining_table_set(mb, tx, ty, 0.046, a + math.pi * 0.5, seats=4)

    # North Dining Header Sign (framed cleanly in full view in int_02!) + Upgraded Host Check-In Podium
    mb.box(-1085.4, -1080.8, -46.80, -46.52, 2.86, 3.84, "walnut_wood")
    mb.cyl(-1084.9, -46.66, 3.844, 4.296, 0.025, 0.025, 8, "bronze_metal")
    mb.cyl(-1081.3, -46.66, 3.844, 4.296, 0.025, 0.025, 8, "bronze_metal")
    mb.quad_uv((-1081.0, -46.50, 2.92), (-1085.2, -46.50, 2.92),
               (-1085.2, -46.50, 3.78), (-1081.0, -46.50, 3.78), "tex_dining_sign")
    mb.box(-1083.85, -1082.35, -46.20, -45.48, 0.046, 0.14, "bronze_metal")
    mb.box(-1083.80, -1082.40, -46.18, -45.50, 0.144, 1.10, "walnut_wood")
    mb.box(-1083.90, -1082.30, -46.26, -45.42, 1.104, 1.16, "counter_granite")
    mb.obox(-1083.10, -45.78, 1.32, 0.42, 0.06, 0.28, 0.0, "bronze_metal")
    mb.quad_uv((-1082.92, -45.74, 1.20), (-1083.28, -45.74, 1.20),
               (-1083.28, -45.74, 1.44), (-1082.92, -45.74, 1.44), "tex_monitor_desk")
    mb.box(-1082.65, -1082.45, -45.70, -45.52, 1.164, 1.26, "bronze_metal")  # BoilerExpress swiper
    _add_indoor_planter(mb, -1085.6, -45.4, 0.046)
    _add_indoor_planter(mb, -1080.6, -45.4, 0.046)
    add_invisible_area_light("Light_Dining_Entry", collection, root_obj,
                             (-1083.1, -48.5, 4.15), (0.0, 0.0, 0.0), 3.6, 3.6, 1300.0)

    # 4 Detailed Marketplace Culinary Servery Stations + Beverage & Soft-Serve Island
    _add_servery_station(mb, -1091.2, -60.5, 0.046, math.radians(-90.0), "tex_menu_safebytes", "int_wall_accent", 5.2)
    _add_servery_station(mb, -1085.0, -68.8, 0.046, 0.0, "tex_menu_comfort", "walnut_wood", 5.2)
    _add_servery_station(mb, -1080.4, -60.5, 0.046, math.radians(90.0), "tex_menu_grill", "walnut_wood", 4.8)
    _add_servery_station(mb, -1085.6, -61.0, 0.046, 0.0, "tex_menu_salad", "oak_wood", 4.2)
    # Beverage & Soft-Serve Dispenser Bar (X=-1085.6, Y=-53.8)
    mb.box(-1087.6, -1083.6, -54.2, -53.2, 0.046, 0.90, "walnut_wood")
    mb.box(-1087.7, -1083.5, -54.25, -53.15, 0.904, 0.96, "counter_granite")
    for dx in (-1086.8, -1085.6, -1084.4):
        mb.box(dx - 0.34, dx + 0.34, -54.05, -53.45, 0.964, 1.72, "stainless")
        mb.box(dx - 0.28, dx + 0.28, -53.44, -53.40, 1.18, 1.56, "bronze_metal")
    add_invisible_area_light("Light_Dining_Servery", collection, root_obj,
                             (-1085.8, -62.0, 4.15), (0.0, 0.0, 0.0), 5.5, 5.5, 2000.0)

    # OPEN COMMERCIAL KITCHEN & GRILL LINE (X=-1095.6..-1084.5, Y=-78.1..-71.2, framed in int_04!)
    mb.box(-1095.8, -1083.0, -78.15, -70.95, 0.048, 0.068, "kitchen_tile")
    # Subway tile back wall along Y=-78.12 + open pass-through partition w/ header at Y=-70.92
    mb.box(-1095.8, -1083.0, -78.12, -78.06, 0.070, 3.20, "subway_tile")
    mb.box(-1095.8, -1093.8, -70.95, -70.78, 0.070, 4.28, "int_wall")
    mb.box(-1084.2, -1083.0, -70.95, -70.78, 0.070, 4.28, "int_wall")
    mb.box(-1093.8, -1084.2, -70.95, -70.78, 2.55, 4.28, "int_wall")
    # Pass-through stainless pickup counter (Y=-71.10..-70.50)
    mb.box(-1093.6, -1084.4, -71.12, -70.48, 0.070, 0.94, "stainless")
    mb.box(-1093.4, -1084.6, -71.00, -70.60, 1.48, 1.54, "stainless")  # heat-lamp shelf
    mb.box(-1093.2, -1084.8, -70.92, -70.68, 1.44, 1.476, "light_fixture")
    # Commercial Stainless Exhaust Hood w/ angled baffle filters + Flattop Grill & 6-Burner Range (Y=-77.9..-76.5)!
    mb.box(-1094.8, -1086.2, -77.95, -76.55, 0.070, 0.94, "stainless")
    mb.box(-1094.5, -1090.6, -77.80, -76.70, 0.944, 1.02, "bronze_metal")  # flattop griddle
    for bx in (-1089.8, -1088.6, -1087.4):
        mb.box(bx - 0.42, bx + 0.42, -77.75, -76.75, 0.944, 1.00, "bronze_metal")  # range burners
        mb.cyl(bx, -77.25, 1.004, 1.32, 0.20, 0.22, 12, "stainless")  # stainless stockpots!
    mb.box(-1095.0, -1086.0, -78.00, -76.35, 2.22, 2.95, "stainless")  # exhaust hood canopy
    mb.box(-1094.6, -1086.4, -77.85, -77.75, 2.28, 2.86, "bronze_metal")  # baffle filter bank
    mb.box(-1094.6, -1086.4, -76.90, -76.70, 2.18, 2.216, "light_fixture")
    # Dual Stacked Commercial Combi Ovens (West end X=-1095.5..-1094.2, Y=-75.4..-72.6)
    for oy in (-74.8, -73.4):
        mb.box(-1095.5, -1094.3, oy - 0.56, oy + 0.56, 0.070, 2.10, "stainless")
        mb.box(-1094.29, -1094.25, oy - 0.42, oy + 0.42, 1.15, 1.85, "ebony_piano")
        mb.box(-1094.29, -1094.25, oy - 0.42, oy + 0.42, 0.30, 0.96, "ebony_piano")
    # Center Stainless Prep Table w/ cutting boards & bowls (X=-1092.4..-1087.8, Y=-74.6..-73.4)
    mb.box(-1092.4, -1087.8, -74.6, -73.4, 0.88, 0.94, "stainless")
    mb.box(-1092.3, -1087.9, -74.5, -73.5, 0.22, 0.26, "stainless")
    for lx in (-1092.2, -1088.0):
        for ly in (-74.45, -73.55):
            mb.cyl(lx, ly, 0.070, 0.876, 0.025, 0.025, 8, "stainless")
    mb.box(-1091.6, -1090.4, -74.3, -73.7, 0.944, 0.98, "oak_wood")  # butcher block cutting board
    mb.cyl(-1089.2, -74.0, 0.944, 1.12, 0.14, 0.22, 14, "stainless")  # mixing bowl
    # Walk-in Cooler/Freezer Stainless Doors on East Kitchen Wall (X=-1084.6..-1083.3)
    mb.box(-1084.6, -1083.3, -77.6, -73.4, 0.070, 2.65, "stainless")
    for dy in (-76.4, -74.5):
        mb.box(-1084.64, -1084.60, dy - 0.62, dy + 0.62, 0.08, 2.28, "hvac_white")
        mb.box(-1084.69, -1084.64, dy + 0.44, dy + 0.50, 1.02, 1.38, "bronze_metal")
    for kx in (-1093.0, -1088.5):
        for ky in (-76.0, -72.8):
            mb.cyl(kx, ky, 4.26, 4.296, 0.18, 0.18, 12, "light_fixture")
    add_invisible_area_light("Light_Commercial_Kitchen", collection, root_obj,
                             (-1090.0, -74.5, 4.10), (0.0, 0.0, 0.0), 5.0, 4.0, 2100.0, (1.0, 0.97, 0.92))

    # === 1B. ILLUMINATED & FURNISHED 1F CENTRAL CROSSING CONCOURSE (ZERO PITCH-BLACK CAVE!) ===
    p_nw_sw = diag_to_world(8.46, -18.70)
    p_se_sw = diag_to_world(8.46, 18.20)
    cross_floor = [
        (-1115.48, -59.18), (-1109.45, -59.18), (-1102.62, -65.12), (-1096.05, -65.12),
        (-1096.05, -78.50), (-1089.40, -78.54), (-1083.58, -85.20), (-1083.58, -91.26),
        (-1089.56, -91.26), (-1089.56, -97.35), p_se_sw, p_nw_sw, (-1121.65, -65.28), (-1115.48, -65.28),
    ]
    mb.prism_poly(cross_floor, 0.008, 0.044, "lobby_tile")
    # Furnished concourse lounge seating, planters, tables & recessed ceiling downlights
    for lx, ly in [(-1110.0, -70.0), (-1102.0, -76.0), (-1096.0, -86.0), (-1106.0, -82.0)]:
        mb.cyl(lx, ly, 4.26, 4.296, 0.18, 0.18, 12, "light_fixture")
    add_plush_sofa(mb, -1104.5, -74.0, 0.046, math.radians(-45.0), 2.1, "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, -1100.5, -78.0, 0.046, math.radians(135.0), 2.1, "upholstery_gold", "walnut_wood")
    add_dining_table_set(mb, -1096.5, -86.5, 0.046, math.radians(-45.0), seats=4)
    _add_indoor_planter(mb, -1109.5, -68.5, 0.046)
    _add_indoor_planter(mb, -1092.5, -83.5, 0.046)
    add_invisible_area_light("Light_Central_Crossing_1", collection, root_obj,
                             (-1105.0, -74.0, 4.10), (0.0, 0.0, 0.0), 5.5, 5.5, 1950.0)
    add_invisible_area_light("Light_Central_Crossing_2", collection, root_obj,
                             (-1096.5, -84.0, 4.10), (0.0, 0.0, 0.0), 5.5, 5.5, 1950.0)

    # === 2. SOUTH ROTUNDA GRAND FOYER, ARTICULATED 24-HOUR MAIN DESK & MAILROOM (OCT_SW) ===
    mb.prism_poly(oct_verts_2d(OCT_SW[0], OCT_SW[1], OCT_APOTHEM - 0.20), 0.008, 0.044, "lobby_tile")
    _add_oct_vault_trusses_and_chandelier(mb, OCT_SW[0], OCT_SW[1], z_eave=4.72, z_cup=8.55)
    add_invisible_area_light("Light_South_Rotunda", collection, root_obj,
                             (OCT_SW[0], OCT_SW[1], 4.20), (0.0, 0.0, 0.0), 4.5, 4.5, 1850.0)
    # Articulated 24-Hour Main Desk (recessed bronze toe-kick, walnut shaker panels, gold crest bar, keyboards & chairs!)
    dcx, dcy = OCT_SW[0] - 1.2, OCT_SW[1] + 1.4
    dyaw = math.radians(-45.0)
    mb.obox(dcx, dcy, 0.098, 4.30, 0.80, 0.080, dyaw, "bronze_metal")
    mb.obox(dcx, dcy, 0.576, 4.44, 0.88, 0.86, dyaw, "oak_wood")
    # 3 recessed walnut shaker front panels + gold emblem plaque facing South Rotunda entry (-0.45*0.707, SW!)
    for off in (-1.35, 0.0, 1.35):
        px, py = dcx + off * 0.707 - 0.45 * 0.707, dcy - off * 0.707 - 0.45 * 0.707
        mb.obox(px, py, 0.56, 1.10, 0.03, 0.62, dyaw, "walnut_wood")
    mb.obox(dcx - 0.468 * 0.707, dcy - 0.468 * 0.707, 0.66, 0.76, 0.02, 0.16, dyaw, "purdue_gold")
    mb.obox(dcx, dcy, 1.032, 4.58, 0.98, 0.056, dyaw, "counter_granite")
    for dm in (-1.0, 1.0):
        mx = dcx + dm * 0.707
        my = dcy - dm * 0.707
        mb.cyl(mx, my, 1.064, 1.23, 0.025, 0.025, 8, "bronze_metal")
        mb.obox(mx, my, 1.42, 0.62, 0.05, 0.37, dyaw, "bronze_metal")
        sx, sy = mx - 0.032, my - 0.032
        mb.quad_uv((sx - 0.20, sy + 0.20, 1.25), (sx + 0.20, sy - 0.20, 1.25),
                   (sx + 0.20, sy - 0.20, 1.58), (sx - 0.20, sy + 0.20, 1.58), "tex_monitor_desk")
        # Keyboard & mouse in front of monitor + staff chair behind desk
        mb.obox(mx + 0.20, my + 0.20, 1.072, 0.44, 0.15, 0.016, dyaw, "bronze_metal")
        add_curved_chair(mb, mx + 0.78, my + 0.78, 0.046, math.radians(45.0), "upholstery_navy", "walnut_wood")
    # Built-in Mailroom & Smart Package Locker Wall directly behind Main Desk (cubbies facing SW into South Rotunda!)
    mcx, mcy = OCT_SW[0] + 0.2, OCT_SW[1] + 3.2
    mb.obox(mcx, mcy, 1.19, 4.20, 0.48, 2.24, dyaw, "walnut_wood")
    for mi in range(-2, 3):
        for mz in (0.55, 1.10, 1.65):
            bx = mcx + mi * 0.78 * 0.707 - 0.255 * 0.707
            by = mcy - mi * 0.78 * 0.707 - 0.255 * 0.707
            mb.obox(bx, by, mz, 0.68, 0.025, 0.44, dyaw, "purdue_gold" if (mi + int(mz)) % 2 == 0 else "stainless")
    # Lounge sofas + LEGGED Oak Coffee Table w/ lower shelf & books (zero solid block!)
    add_plush_sofa(mb, OCT_SW[0] + 2.6, OCT_SW[1] - 2.2, 0.046, math.radians(135.0), 2.1, "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, OCT_SW[0] - 2.2, OCT_SW[1] - 3.6, 0.046, math.radians(45.0), 2.0, "upholstery_gold", "walnut_wood")
    tcx, tcy = OCT_SW[0] + 0.4, OCT_SW[1] - 2.6
    for sx in (-0.52, 0.52):
        for sy in (-0.28, 0.28):
            lx = tcx + sx * 0.707 + sy * 0.707
            ly = tcy - sx * 0.707 + sy * 0.707
            mb.cyl(lx, ly, 0.046, 0.41, 0.024, 0.020, 8, "bronze_metal")
    mb.obox(tcx, tcy, 0.16, 1.16, 0.62, 0.036, dyaw, "oak_wood")
    mb.obox(tcx, tcy, 0.435, 1.28, 0.74, 0.045, dyaw, "oak_wood")
    mb.obox(tcx - 0.15, tcy + 0.10, 0.476, 0.34, 0.24, 0.034, dyaw + 0.18, "upholstery_navy")
    # Framed Building Directory Kiosk
    mb.obox(OCT_SW[0] + 4.4, OCT_SW[1] + 0.5, 1.35, 1.25, 0.12, 2.20, dyaw, "walnut_wood")
    k0 = (OCT_SW[0] + 4.4 - 0.40, OCT_SW[1] + 0.5 + 0.40, 0.65)
    k1 = (OCT_SW[0] + 4.4 + 0.40, OCT_SW[1] + 0.5 - 0.40, 0.65)
    mb.quad_uv((k0[0] - 0.085, k0[1] - 0.085, 0.65), (k1[0] - 0.085, k1[1] - 0.085, 0.65),
               (k1[0] - 0.085, k1[1] - 0.085, 2.25), (k0[0] - 0.085, k0[1] - 0.085, 2.25), "tex_directory")

    # === 3. SW 45-DEG DIAGONAL GALLERY (WATERTIGHT FLOORS + TRIMMED CEILINGS CLEAR OF OCT_SW!) ===
    mb.obox_diag(8.46, 36.2, -18.48, 17.95, 0.008, 0.044, "lobby_tile")
    mb.obox_diag(36.22, 53.5, -18.48, 10.12, 0.008, 0.044, "lobby_tile")
    mb.obox_diag(53.52, 62.6, -6.38, 5.78, 0.008, 0.044, "lobby_tile")
    # SW Wing back room behind Music Practice (u=53.52..61.50, v=-18.42..-6.78) -> 0 SAT, 0 green grass!
    mb.obox_diag(53.52, 61.50, -18.42, -6.78, 0.008, 0.044, "bath_tile")
    # Corner floor & ceiling triangle seamlessly joining SW bar to OCT_SW v1/v2 (0 overhang into chandelier!)
    mb.prism_poly([diag_to_world(36.22, 10.14), diag_to_world(41.02, 10.14), diag_to_world(36.22, 14.78)], 0.008, 0.044, "lobby_tile")
    mb.prism_poly([diag_to_world(36.22, 10.14), diag_to_world(41.02, 10.14), diag_to_world(36.22, 14.78)], 4.30, 4.44, "ceiling_white")
    mb.obox_diag(8.46, 53.5, -18.42, -5.45, 4.30, 4.44, "ceiling_white")
    mb.obox_diag(53.52, 61.50, -18.42, -6.78, 4.30, 4.44, "ceiling_white")
    mb.obox_diag(8.46, 36.2, 5.45, 17.95, 4.30, 4.44, "ceiling_white")
    mb.obox_diag(36.22, 53.5, 5.45, 10.12, 4.30, 4.44, "ceiling_white")

    # 3A. THE DATA MINE COLLABORATIVE HUB (keyboards, mice, whiteboards & soft seating pod!)
    mb.obox_diag(14.08, 37.92, -4.5, 15.5, 0.048, 0.062, "carpet_datamine")
    mb.obox_diag(13.85, 14.05, -4.5, 15.5, 0.048, 4.28, "int_wall_slate")
    mb.quad_uv(diag_to_world(14.08, -2.6) + (1.05,), diag_to_world(14.08, 3.8) + (1.05,),
               diag_to_world(14.08, 3.8) + (3.85,), diag_to_world(14.08, -2.6) + (3.85,), "tex_datamine_mural")
    mb.obox_diag(37.95, 38.15, -4.5, 5.2, 0.048, 4.28, "int_wall")
    mb.quad_uv(diag_to_world(37.92, 3.4) + (1.20,), diag_to_world(37.92, -1.6) + (1.20,),
               diag_to_world(37.92, -1.6) + (3.55,), diag_to_world(37.92, 3.4) + (3.55,), "tex_phoenix_board")
    # Wall-mounted Data Mine Sprint Whiteboard on u=14.08 SE section!
    mb.quad_uv(diag_to_world(14.08, 5.8) + (1.25,), diag_to_world(14.08, 10.4) + (1.25,),
               diag_to_world(14.08, 10.4) + (3.15,), diag_to_world(14.08, 5.8) + (3.15,), "tex_whiteboard_datamine")
    yaw_d = math.radians(-135.0)
    for tu, tv in ((19.5, 0.5), (26.5, 0.5), (33.0, 0.5), (20.0, 8.5), (26.5, 9.5), (33.0, 8.5)):
        tcx, tcy = diag_to_world(tu, tv)
        mb.obox(tcx, tcy, 0.74, 2.40, 1.15, 0.05, yaw_d, "oak_wood")
        for lu in (-1.0, 1.0):
            for lv in (-0.45, 0.45):
                lx, ly = diag_to_world(tu + lu, tv + lv)
                mb.cyl(lx, ly, 0.064, 0.712, 0.03, 0.03, 8, "bronze_metal")
        for du in (-0.55, 0.55):
            mcx, mcy = diag_to_world(tu + du, tv)
            mb.cyl(mcx, mcy, 0.768, 0.936, 0.02, 0.02, 8, "bronze_metal")
            mb.obox(mcx, mcy, 1.12, 0.64, 0.05, 0.36, yaw_d, "bronze_metal")
            mb.quad_uv(diag_to_world(tu + du - 0.28, tv - 0.040) + (0.95,),
                       diag_to_world(tu + du + 0.28, tv - 0.040) + (0.95,),
                       diag_to_world(tu + du + 0.28, tv - 0.040) + (1.28,),
                       diag_to_world(tu + du - 0.28, tv - 0.040) + (1.28,), "tex_monitor_datamine")
            mb.quad_uv(diag_to_world(tu + du + 0.28, tv + 0.040) + (0.95,),
                       diag_to_world(tu + du - 0.28, tv + 0.040) + (0.95,),
                       diag_to_world(tu + du - 0.28, tv + 0.040) + (1.28,),
                       diag_to_world(tu + du + 0.28, tv + 0.040) + (1.28,), "tex_monitor_datamine")
            # Wireless keyboards & mice on BOTH sides of every workstation!
            for s_v in (-0.34, 0.34):
                kx, ky = diag_to_world(tu + du, tv + s_v)
                mb.obox(kx, ky, 0.774, 0.36, 0.13, 0.014, yaw_d, "bronze_metal")
                msx, msy = diag_to_world(tu + du + 0.26, tv + s_v)
                mb.obox(msx, msy, 0.774, 0.06, 0.10, 0.018, yaw_d, "bronze_metal")
        for du in (-0.62, 0.62):
            for dv, ch_y in ((-0.88, yaw_d), (0.88, yaw_d + math.pi)):
                ccx, ccy = diag_to_world(tu + du, tv + dv)
                add_curved_chair(mb, ccx, ccy, 0.064, ch_y, "upholstery_navy", "oak_wood")
    # Collaborative Soft-Seating Pod along SE windows (u=26.5, v=14.2)
    scx, scy = diag_to_world(26.5, 14.5)
    add_plush_sofa(mb, scx, scy, 0.064, yaw_d + math.pi, 2.1, "upholstery_gold", "walnut_wood")
    for lu in (19.5, 26.5, 33.0):
        mb.obox_diag(lu - 0.14, lu + 0.14, -4.2, 4.2, 4.18, 4.28, "light_fixture")
        for lv in (-3.6, 3.6):
            rx, ry = diag_to_world(lu, lv)
            mb.cyl(rx, ry, 4.284, 5.95, 0.015, 0.015, 6, "stainless")
    px, py = diag_to_world(19.5, 13.8)
    mb.obox(px, py, 0.52, 1.45, 0.72, 0.92, yaw_d, "walnut_wood")
    mb.obox(px, py, 1.24, 0.85, 0.62, 0.51, yaw_d, "hvac_white")
    add_invisible_area_light("Light_DataMine_1", collection, root_obj,
                             diag_to_world(21.0, 2.5) + (4.20,), (0.0, 0.0, 0.0), 4.5, 4.5, 1800.0)
    add_invisible_area_light("Light_DataMine_2", collection, root_obj,
                             diag_to_world(31.5, 2.5) + (4.20,), (0.0, 0.0, 0.0), 4.5, 4.5, 1800.0)

    # 3B. DEDICATED MUSIC PRACTICE ROOM (oak plank floor, printed sheet music, Purdue poster & plush armchairs!)
    mb.obox_diag(38.32, 48.32, -18.35, -6.34, 0.048, 0.066, "oak_floor", uv_scale=0.35)
    mb.obox_diag(38.15, 38.30, -18.35, -6.2, 0.048, 4.28, "int_wall")
    mb.obox_diag(48.35, 48.50, -18.35, -6.2, 0.048, 4.28, "int_wall")
    mb.obox_diag(38.32, 42.5, -6.32, -6.18, 0.048, 4.28, "int_wall")
    mb.obox_diag(44.5, 48.32, -6.32, -6.18, 0.048, 4.28, "int_wall")
    # Walnut doorway casing + transom header (clean >=8mm clearance from int_wall -> 0 SAT!)
    mb.obox_diag(42.5, 44.5, -6.32, -6.18, 2.40, 4.28, "int_wall")
    mb.obox_diag(42.52, 42.62, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(44.38, 44.48, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(42.52, 44.48, -6.36, -6.14, 2.388, 2.47, "walnut_wood")
    for sv in range(-17, -7):
        mb.obox_diag(48.24, 48.32, sv - 0.14, sv + 0.14, 0.30, 3.60, "oak_wood")
    mb.obox_diag(40.8, 46.4, -15.0, -9.4, 0.070, 0.082, "carpet_datamine")
    pcx, pcy = diag_to_world(43.6, -12.2)
    _add_baby_grand_piano(mb, pcx, pcy, 0.084, yaw_d + math.radians(25.0))
    # Music stand with PRINTED grand-staff sheet music cleanly aligned onto the stand plate!
    msx, msy = diag_to_world(41.8, -10.8)
    mb.cyl(msx, msy, 0.084, 1.15, 0.016, 0.014, 8, "bronze_metal")
    mb.cyl(msx, msy, 0.084, 0.12, 0.18, 0.04, 8, "bronze_metal")
    # Stand plate facing NE (+u=-1, +v=+1 -> yaw=math.radians(45)) toward camera at (39.4, -7.8)!
    mb.obox(msx, msy, 1.21, 0.48, 0.024, 0.34, math.radians(-45.0), "bronze_metal")
    mb.quad_uv((msx - 0.15 + 0.016, msy + 0.15 + 0.016, 1.07), (msx + 0.15 + 0.016, msy - 0.15 + 0.016, 1.07),
               (msx + 0.15 + 0.016, msy - 0.15 + 0.016, 1.35), (msx - 0.15 + 0.016, msy + 0.15 + 0.016, 1.35), "tex_sheet_music")
    # Plush contoured listening armchairs (zero tiny toaster chairs!)
    for lv in (-14.2, -10.2):
        lcx, lcy = diag_to_world(46.2, lv)
        add_plush_sofa(mb, lcx, lcy, 0.084, yaw_d - math.radians(90.0), length=1.05, fabric_mat="upholstery_gold", wood_mat="walnut_wood")
    for lu in (41.2, 45.8):
        for lv in (-14.5, -9.8):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    mb.quad_uv(diag_to_world(38.36, -13.2) + (1.15,), diag_to_world(38.36, -11.4) + (1.15,),
               diag_to_world(38.36, -11.4) + (3.25,), diag_to_world(38.36, -13.2) + (3.25,), "tex_music_poster")
    mb.quad_uv(diag_to_world(45.8, -6.38) + (1.25,), diag_to_world(47.4, -6.38) + (1.25,),
               diag_to_world(47.4, -6.38) + (3.15,), diag_to_world(45.8, -6.38) + (3.15,), "tex_campus_art")
    add_invisible_area_light("Light_Music_Room", collection, root_obj,
                             diag_to_world(43.5, -12.0) + (4.10,), (0.0, 0.0, 0.0), 3.4, 3.4, 1350.0)

    # 3C. CENTRAL LAUNDRY ROOM (24-seg SMOOTH CIRCULAR PORTHOLES, signage, vending, rolling cart & walnut doorframe!)
    mb.obox_diag(14.18, 26.32, -18.35, -6.34, 0.048, 0.066, "bath_tile", uv_scale=0.55)
    mb.obox_diag(14.0, 14.15, -18.35, -6.2, 0.048, 4.28, "int_wall")
    mb.obox_diag(26.35, 26.50, -18.35, -6.2, 0.048, 4.28, "int_wall")
    mb.obox_diag(14.18, 19.0, -6.32, -6.18, 0.048, 4.28, "int_wall")
    mb.obox_diag(21.2, 26.32, -6.32, -6.18, 0.048, 4.28, "int_wall")
    mb.obox_diag(19.0, 21.2, -6.32, -6.18, 2.40, 4.28, "int_wall")
    # Walnut-cased Laundry Doorway Frame (clean >=8mm clearance -> 0 SAT!)
    mb.obox_diag(19.02, 19.12, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(21.08, 21.18, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(19.02, 21.18, -6.36, -6.14, 2.388, 2.47, "walnut_wood")
    # 6 Stacked Commercial Washers/Dryers w/ TRUE 24-SEG SMOOTH CIRCULAR PORTHOLES (ZERO 8-point stars!)
    for i in range(6):
        lv = -16.4 + i * 1.48
        mb.obox_diag(14.24, 15.16, lv - 0.42, lv + 0.42, 0.068, 1.06, "stainless")
        mb.obox_diag(14.24, 15.16, lv - 0.42, lv + 0.42, 1.10, 2.08, "hvac_white")
        for z_drum in (0.56, 1.56):
            p0_b = diag_to_world(15.164, lv) + (z_drum,)
            p1_b = diag_to_world(15.204, lv) + (z_drum,)
            p1_g = diag_to_world(15.220, lv) + (z_drum,)
            mb.cyl_axis(p0_b, p1_b, 0.26, 0.26, 24, "bronze_metal")
            mb.cyl_axis(p1_b, p1_g, 0.19, 0.19, 24, "ebony_piano")
            # Chrome door handle latch + rotary control dial on upper control panel
            mb.obox_diag(15.20, 15.24, lv + 0.20, lv + 0.25, z_drum - 0.07, z_drum + 0.07, "stainless")
            mb.obox_diag(15.17, 15.21, lv - 0.36, lv + 0.36, z_drum + 0.34, z_drum + 0.44, "bronze_metal")
            mb.cyl_axis(diag_to_world(15.212, lv + 0.20) + (z_drum + 0.39,),
                        diag_to_world(15.245, lv + 0.20) + (z_drum + 0.39,), 0.032, 0.030, 12, "stainless")
    # Crisp Wall Plaque 'HILLENBRAND CENTRAL LAUNDRY' centered above the washer/dryer bank!
    mb.quad_uv(diag_to_world(14.22, -14.8) + (2.42,), diag_to_world(14.22, -10.0) + (2.42,),
               diag_to_world(14.22, -10.0) + (3.65,), diag_to_world(14.22, -14.8) + (3.65,), "tex_laundry_sign")
    # BoilerExpress Soap Vending Machine on right wall (u=16.5..18.0, v=-6.5) + Rolling Laundry Cart!
    mb.obox_diag(16.2, 17.6, -7.2, -6.42, 0.068, 1.95, "int_wall_slate")
    mb.obox_diag(16.35, 17.45, -7.24, -7.21, 0.72, 1.72, "glass_arch")
    # Rolling stainless wire laundry cart on casters (u=17.4, v=-14.2)
    mb.obox_diag(16.9, 17.9, -14.8, -13.9, 0.32, 0.36, "stainless")
    mb.obox_diag(16.9, 17.9, -14.8, -13.9, 0.76, 0.80, "stainless")
    for cu in (16.95, 17.85):
        for cv in (-14.75, -13.95):
            cx_w, cy_w = diag_to_world(cu, cv)
            mb.cyl(cx_w, cy_w, 0.068, 0.80, 0.018, 0.018, 8, "stainless")
    # Oak folding counter + 2 hollow laundry baskets
    mb.obox_diag(19.0, 23.6, -12.2, -10.8, 0.068, 0.14, "bronze_metal")
    mb.obox_diag(18.9, 23.7, -12.3, -10.7, 0.144, 0.90, "oak_wood")
    mb.obox_diag(18.85, 23.75, -12.35, -10.65, 0.904, 0.96, "counter_granite")
    for bu in (20.2, 22.4):
        mb.obox_diag(bu - 0.32, bu + 0.32, -11.75, -11.25, 0.964, 1.00, "upholstery_navy")
        mb.obox_diag(bu - 0.32, bu - 0.28, -11.75, -11.25, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu + 0.28, bu + 0.32, -11.75, -11.25, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu - 0.27, bu + 0.27, -11.75, -11.71, 1.004, 1.24, "upholstery_navy")
        mb.obox_diag(bu - 0.27, bu + 0.27, -11.29, -11.25, 1.004, 1.24, "upholstery_navy")
    for lu in (17.5, 22.8):
        for lv in (-14.5, -9.8):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    add_invisible_area_light("Light_Laundry", collection, root_obj,
                             diag_to_world(20.2, -12.0) + (4.10,), (0.0, 0.0, 0.0), 4.0, 3.6, 1450.0)

    # 3D. RIGHT-SIZED 4-WALL SUBWAY-TILED ADA RESTROOMS (u=29.8..38.12) + VENDING ALCOVE (u=26.5..29.8)
    # Vending & Study Alcove between Laundry & ADA Restroom (u=26.55..29.75)
    mb.obox_diag(29.75, 29.90, -18.35, -6.2, 0.048, 4.28, "int_wall")
    for vv in (-14.5, -12.5):
        mb.obox_diag(26.62, 27.60, vv - 0.55, vv + 0.55, 0.048, 1.98, "int_wall_slate")
    # Right-Sized ADA Restroom (u=29.92..38.12) w/ 12" square ceramic floor tile + 4-wall subway tile!
    mb.obox_diag(29.92, 38.12, -18.35, -6.34, 0.048, 0.066, "bath_tile", uv_scale=0.55)
    mb.obox_diag(29.92, 32.8, -6.32, -6.18, 0.048, 4.28, "int_wall")
    mb.obox_diag(34.3, 38.12, -6.32, -6.18, 0.048, 4.28, "int_wall")
    mb.obox_diag(32.8, 34.3, -6.32, -6.18, 2.40, 4.28, "int_wall")
    # Walnut-cased Privacy Entry Door (clean >=8mm clearance -> 0 SAT!)
    mb.obox_diag(32.82, 32.92, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(34.18, 34.28, -6.36, -6.14, 0.068, 2.38, "walnut_wood")
    mb.obox_diag(32.82, 34.28, -6.36, -6.14, 2.388, 2.47, "walnut_wood")
    drx, dry = diag_to_world(33.42, -6.78)
    mb.obox(drx, dry, 1.20, 1.18, 0.055, 2.24, yaw_d + math.radians(32.0), "oak_wood")
    # Full 4-wall Subway Tile Wainscot (including wet exterior window wall below sill!)
    mb.obox_diag(29.92, 30.00, -18.30, -6.36, 0.068, 2.22, "subway_tile")
    mb.obox_diag(38.02, 38.12, -18.30, -6.36, 0.068, 2.22, "subway_tile")
    mb.obox_diag(30.02, 38.00, -18.35, -18.27, 0.068, 0.96, "subway_tile")
    mb.obox_diag(30.02, 32.74, -6.40, -6.34, 0.068, 2.22, "subway_tile")
    mb.obox_diag(34.36, 38.00, -6.40, -6.34, 0.068, 2.22, "subway_tile")
    # Grounded 2-bowl Granite Vanity w/ chrome soap pumps + Bronze-Framed Mirror + Linear LED Vanity Light Bar!
    vcx, vcy = diag_to_world(30.36, -12.6)
    add_recessed_sink_vanity(mb, vcx, vcy, 0.068, yaw_d + math.radians(-90.0), width=2.60, bowls=2)
    mb.obox_diag(30.02, 30.06, -13.98, -11.22, 1.10, 2.18, "bronze_metal")
    mb.obox_diag(30.062, 30.09, -13.92, -11.28, 1.15, 2.13, "mirror_glass")
    mb.obox_diag(30.02, 30.14, -13.60, -11.60, 2.24, 2.34, "light_fixture")  # vanity light bar!
    # Visible Brushed-Stainless Paper-Towel Dispenser + Grounded Waste Bin right beside vanity (v=-10.3)!
    mb.obox_diag(30.02, 30.22, -10.55, -10.05, 1.14, 1.84, "stainless")
    mb.obox_diag(30.04, 30.42, -10.52, -10.08, 0.068, 0.76, "stainless")
    for lu in (32.0, 35.4):
        for lv in (-15.0, -10.2):
            dx, dy = diag_to_world(lu, lv)
            mb.cyl(dx, dy, 4.26, 4.296, 0.16, 0.16, 12, "light_fixture")
    # 3 Grounded Slate Stalls w/ Sculpted Toilets + Chrome Rear & Side ADA Grab Bars (middle door wide open!)
    for idx_s, sv in enumerate((-15.4, -13.2, -11.0)):
        mb.obox_diag(35.16, 35.32, sv - 1.10, sv - 0.94, 0.068, 2.12, "int_wall_slate")
        mb.obox_diag(35.34, 37.98, sv - 1.05, sv - 0.98, 0.30, 2.04, "int_wall_slate")
        tcx, tcy = diag_to_world(37.2, sv)
        add_grounded_toilet(mb, tcx, tcy, 0.068, yaw_d + math.radians(90.0))
        # Chrome ADA rear & side grab bars clearly visible inside open middle stall!
        mb.cyl_axis(diag_to_world(37.92, sv - 0.45) + (0.86,), diag_to_world(37.92, sv + 0.45) + (0.86,), 0.020, 0.020, 8, "stainless")
        mb.cyl_axis(diag_to_world(36.30, sv - 0.90) + (0.86,), diag_to_world(37.60, sv - 0.90) + (0.86,), 0.020, 0.020, 8, "stainless")
        dcx, dcy = diag_to_world(35.24, sv)
        door_yaw = yaw_d + math.radians(22.0 if idx_s == 1 else 90.0)
        mb.obox(dcx, dcy, 1.18, 0.86, 0.045, 1.72, door_yaw, "int_wall_slate")
    mb.obox_diag(35.16, 35.32, -9.96, -9.80, 0.068, 2.12, "int_wall_slate")
    mb.obox_diag(35.20, 35.28, -16.50, -9.80, 2.128, 2.18, "stainless")
    add_invisible_area_light("Light_Restroom", collection, root_obj,
                             diag_to_world(33.6, -12.6) + (4.10,), (0.0, 0.0, 0.0), 3.4, 3.6, 1350.0)

    # 3E. FURNISHED SW STORAGE / MECHANICAL ROOM BEHIND MUSIC PRACTICE (u=48.5..61.4, v=-18.2..-6.8)
    for su in (51.5, 55.5, 59.5):
        mb.obox_diag(su - 0.45, su + 0.45, -17.0, -14.5, 0.058, 2.15, "bronze_metal")
        mb.obox_diag(su - 0.38, su + 0.38, -16.8, -14.7, 0.55, 0.92, "oak_wood")
        mb.obox_diag(su - 0.38, su + 0.38, -16.8, -14.7, 1.25, 1.62, "oak_wood")
    for tu in (52.0, 54.5):
        tx, ty = diag_to_world(tu, -9.5)
        mb.cyl(tx, ty, 0.058, 2.10, 0.55, 0.55, 14, "hvac_white")
