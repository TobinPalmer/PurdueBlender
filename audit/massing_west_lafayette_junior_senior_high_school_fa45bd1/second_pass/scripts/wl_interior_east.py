"""Iconic East & NE Academic Showcase Interiors for Rank 183 WLJSHS:
- James R. Guy 2-Story Learning Stair Atrium (behind NE curved glass curtain wall)
- Library / Media Center (blonde-oak stacks, black/white triangular LED ceiling, WL columns)
- Main Grant Street Entrance Lobby & Red Devil Trophy Commons
- Collaborative STEM & AP Physics Classrooms
- Main Student Locker Corridor Spine & Tiled ADA Student Restrooms (zero SAT overlaps!)
"""

import math
from wl_core import Z_L1_TOP, Z_L1_CEIL, Z_L2, Z_L2_TOP, Z_L2_CEIL
from wl_mesh import add_area_light, add_curved_chair, add_troffer, build_seamless_partition


def _add_bookstack(b_furn, x0, x1, y0, y1, z0):
    """Blonde-oak low double-sided Media Center bookstack stocked with colorful books (>=16 mm SAT clear!)."""
    b_furn.box(x0, x1, y0, y1, z0 + 0.018, z0 + 0.088, "steel_dark")
    b_furn.box(x0, x1, y0, y0 + 0.04, z0 + 0.106, z0 + 1.18, "oak_light")
    b_furn.box(x0, x1, y1 - 0.04, y1, z0 + 0.106, z0 + 1.18, "oak_light")
    b_furn.box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z0 + 1.198, z0 + 1.245, "oak_light")
    book_mats = ["book_blue", "crimson", "book_gold", "book_green", "fabric_navy", "walnut"]
    for sz in (0.11, 0.45, 0.79):
        b_furn.box(x0 + 0.02, x1 - 0.02, y0 + 0.058, y1 - 0.058, z0 + sz, z0 + sz + 0.030, "oak_light")
        n_b = max(4, int((y1 - y0 - 0.18) / 0.17))
        for k in range(n_b):
            by = y0 + 0.09 + k * ((y1 - y0 - 0.20) / n_b)
            bh = 0.20 + 0.05 * ((k * 3 + int(sz * 10)) % 3)
            bm = book_mats[(k + int(sz * 7)) % len(book_mats)]
            b_furn.box(x0 + 0.05, x1 - 0.05, by, by + 0.11, z0 + sz + 0.048, z0 + sz + 0.048 + bh, bm)


def _add_locker_bank(b_furn, x_wall, y0, count, z0, facing="+X"):
    """Crimson & charcoal double-tier high school lockers with vents & pulls (>=18 mm SAT clear!)."""
    w = 0.38
    for i in range(count):
        ya = y0 + i * (w + 0.018)
        yb = ya + w
        mat_door = "crimson" if (i % 4 != 0) else "steel_dark"
        if facing == "+X":
            b_furn.box(x_wall + 0.024, x_wall + 0.42, ya, yb, z0 + 0.018, z0 + 1.98, "steel_dark")
            b_furn.box(x_wall + 0.440, x_wall + 0.462, ya + 0.02, yb - 0.02, z0 + 0.06, z0 + 0.95, mat_door)
            b_furn.box(x_wall + 0.440, x_wall + 0.462, ya + 0.02, yb - 0.02, z0 + 1.00, z0 + 1.92, mat_door)
            b_furn.box(x_wall + 0.482, x_wall + 0.502, yb - 0.08, yb - 0.04, z0 + 1.38, z0 + 1.50, "chrome")
        else:
            b_furn.box(x_wall - 0.42, x_wall - 0.024, ya, yb, z0 + 0.018, z0 + 1.98, "steel_dark")
            b_furn.box(x_wall - 0.462, x_wall - 0.440, ya + 0.02, yb - 0.02, z0 + 0.06, z0 + 0.95, mat_door)
            b_furn.box(x_wall - 0.462, x_wall - 0.440, ya + 0.02, yb - 0.02, z0 + 1.00, z0 + 1.92, mat_door)
            b_furn.box(x_wall - 0.502, x_wall - 0.482, ya + 0.04, ya + 0.08, z0 + 1.38, z0 + 1.50, "chrome")


def build_east_academic_interiors(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build James R. Guy Learning Stair, Media Center, Main Lobby, STEM Labs,
    Locker Corridor & ADA Student Restrooms on L1 & L2!
    """
    z0 = Z_L1_TOP

    # 1. FLOOR FINISHES & PARTITIONS (STRICTLY NON-OVERLAPPING ZONES!)
    b_int.box(210.2, 221.6, 1003.2, 1030.0, 0.09, z0, "carpet")       # Learning Stair Atrium floor
    b_int.box(185.6, 209.8, 1003.2, 1030.0, 0.09, z0, "carpet")       # Library / Media Center floor
    b_int.box(195.8, 221.6, 976.2, 1002.6, 0.09, z0, "terrazzo")      # Main Grant St Entrance Lobby
    b_int.box(185.6, 195.4, 946.2, 1002.8, 0.09, z0, "terrazzo")      # Main N-S Locker Corridor Spine
    b_int.box(162.4, 185.2, 1003.2, 1025.0, 0.09, z0, "terrazzo")     # North STEM / AP Physics Classroom
    b_int.box(162.4, 185.2, 978.4, 1002.6, 0.09, z0, "carpet")        # South Collaborative Classroom
    b_int.box(138.4, 161.8, 978.4, 996.0, 0.09, z0, "tile_restroom")  # ADA Student Restrooms (north of Auditorium!)

    # L1 Ceilings (Learning Stair Atrium is full 2-story open to Z = 6.85 m!)
    b_ceil.box(210.0, 219.2, 1003.0, 1030.2, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")
    b_ceil.box(185.4, 209.8, 1003.0, 1030.2, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(195.6, 221.6, 976.2, 1002.8, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(185.4, 195.4, 946.2, 1002.8, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(162.2, 185.2, 978.2, 1025.2, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(138.2, 162.0, 978.2, 996.2, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")

    # Seamless Interior Partitions (ZERO drywall seams, full room enclosures & >= 18 mm SAT clear!)
    build_seamless_partition(b_int, "Y", 1003.0, 162.4, 185.2, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 1003.0, 185.6, 221.4, doors=[(187.5, 193.5, "open"), (213.0, 219.5, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 976.0, 195.8, 221.4, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)  # Solid South Lobby wall behind Trophy Cases!
    build_seamless_partition(b_int, "X", 195.6, 946.2, 1002.8, doors=[(954.0, 957.0, "open"), (984.0, 994.0, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "X", 185.4, 946.2, 1025.0, doors=[(951.5, 956.5, "open"), (988.0, 992.0, "open"), (1012.0, 1016.0, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "X", 162.1, 978.4, 1025.0, doors=[(986.0, 988.2, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 978.2, 138.4, 185.2, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 996.2, 138.4, 161.9, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "X", 138.2, 978.4, 996.0, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)

    # ROOM 1: JAMES R. GUY 2-STORY LEARNING STAIR ATRIUM (solid monolithic stepped tiers -> ZERO floating steps!)
    n_tiers, y_start, tier_d, tier_h = 8, 1008.2, 1.65, 0.44
    for t in range(n_tiers):
        yt0 = y_start + t * tier_d
        yt1 = yt0 + tier_d - 0.02
        zt = z0 + (t + 1) * tier_h
        b_furn.box(212.4, 219.6, yt0, yt1, z0 + 0.018, zt - 0.045, "oak_light")
        b_furn.box(212.44, 219.56, yt0 + 0.03, yt1 - 0.03, zt - 0.026, zt, "carpet")
        for s in range(2):
            sy0 = yt0 - 0.42 + s * 0.82
            sz = z0 + t * tier_h + (s + 1) * (0.5 * tier_h)
            b_furn.box(210.8, 212.34, sy0, sy0 + 0.78, z0 + 0.018, sz - 0.036, "oak_light")
            b_furn.box(210.84, 212.30, sy0 + 0.02, sy0 + 0.76, sz - 0.018, sz, "carpet")
        for cx_off in ([214.0, 216.2, 218.2] if t % 2 == 0 else [215.0, 217.5]):
            b_furn.cylinder_z(cx_off, yt0 + 0.65, zt + 0.018, zt + 0.105, 0.28, "fabric_red", segs=16)
    b_int.box(210.6, 219.6, y_start + n_tiers * tier_d + 0.02, 1029.6, z0 + 0.018, Z_L2_TOP, "carpet")
    b_int.box(210.14, 219.6, 1029.62, 1029.92, Z_L2_TOP + 0.02, Z_L2_CEIL - 0.02, "plaster")  # Seals top landing back wall!
    for k in range(5):
        ry = y_start + k * (n_tiers * tier_d / 4.0)
        rz = z0 + k * (n_tiers * tier_h / 4.0)
        b_furn.cylinder_z(210.85, ry, rz + 0.018, rz + 0.98, 0.022, "chrome", segs=8)
    b_furn.pipe((210.85, y_start, z0 + 1.00), (210.85, y_start + n_tiers * tier_d, z0 + n_tiers * tier_h + 1.00), 0.025, "chrome", segs=8)
    b_int.box(209.88, 210.08, 1004.0, 1029.8, Z_L1_CEIL + 0.02, Z_L2_CEIL - 0.02, "plaster")
    for k in range(3):
        b_furn.box(210.12, 210.16, 1007.0 + k * 4.2, 1008.8 + k * 4.2, 3.60, 6.45, "acoustic_dark")
    b_furn.sign_on_wall("+X", 210.10, 1020.2, 5.15, 2.60, 2.60, "WL_Sign_Pride", frame_mat="crimson")
    b_iglass.quad_uv((209.95, 1004.2, z0 + 0.08), (209.95, 1021.0, z0 + 0.08),
                     (209.95, 1021.0, Z_L1_CEIL - 0.06), (209.95, 1004.2, Z_L1_CEIL - 0.06), "glass_int")
    for ay in (1008.0, 1014.0, 1020.0, 1025.5):
        b_ceil.box(212.5, 218.5, ay - 0.25, ay + 0.25, Z_L2_CEIL - 0.08, Z_L2_CEIL - 0.024, "emit_cool")
        add_area_light(col, root, f"L_Atrium_{int(ay)}", 215.5, ay, Z_L2_CEIL - 0.22, 2.2, 3.6, 420.0)

    # ROOM 2: LIBRARY / MEDIA CENTER (d84814426e, 259dd00b7d!)
    for cx, cy in [(192.0, 1017.0), (198.0, 1017.0), (204.0, 1017.0)]:
        b_int.box(cx - 0.55, cx + 0.55, cy - 0.45, cy + 0.45, z0 + 0.018, Z_L1_CEIL - 0.022, "plaster")
        b_furn.sign_on_wall("-Y", cx, cy - 0.45, 2.15, 0.96, 0.96, "WL_Sign_Pride", frame_mat=None)
        b_furn.sign_on_wall("+Y", cx, cy + 0.45, 2.15, 0.96, 0.96, "WL_Sign_Pride", frame_mat=None)
    for sx in (189.0, 193.2, 197.4, 201.6, 205.8):
        _add_bookstack(b_furn, sx - 0.36, sx + 0.36, 1006.0, 1012.2, z0)
        _add_bookstack(b_furn, sx - 0.36, sx + 0.36, 1020.6, 1026.8, z0)
    for gx in (189.5, 195.0, 200.5, 206.0):
        for gy in (1008.5, 1015.0, 1022.5):
            b_ceil.box(gx - 1.75, gx + 1.75, gy - 0.72, gy + 0.72, Z_L1_CEIL - 0.065, Z_L1_CEIL - 0.024, "acoustic_dark", yaw=0.45)
            b_ceil.box(gx - 1.85, gx + 1.85, gy - 0.07, gy + 0.07, Z_L1_CEIL - 0.105, Z_L1_CEIL - 0.084, "emit_cool", yaw=0.45)
    for lx in (190.0, 198.0, 206.0):
        for ly in (1009.0, 1023.0):
            add_area_light(col, root, f"L_Lib_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL - 0.18, 2.4, 2.4, 220.0)
    for tx in (191.0, 198.0, 205.0):
        b_furn.box(tx - 1.15, tx + 1.15, 1013.6, 1015.0, z0 + 0.72, z0 + 0.77, "oak_light")
        b_furn.cylinder_z(tx - 0.85, 1014.3, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark")
        b_furn.cylinder_z(tx + 0.85, 1014.3, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark")
        add_curved_chair(b_furn, tx - 0.55, 1013.0, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
        add_curved_chair(b_furn, tx + 0.55, 1013.0, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")

    # ROOM 3: MAIN GRANT STREET LOBBY & RED DEVIL TROPHY COMMONS
    b_furn.box(201.5, 202.5, 991.0, 998.0, z0 + 0.018, z0 + 1.05, "walnut")
    b_furn.box(201.4, 202.6, 990.9, 998.1, z0 + 1.068, z0 + 1.12, "granite")
    b_furn.box(202.54, 202.60, 992.2, 996.8, z0 + 0.15, z0 + 0.98, "crimson")
    add_curved_chair(b_furn, 200.5, 993.2, z0 + 0.010, yaw=-math.pi / 2, mat_seat="fabric_charcoal", style="office")
    add_curved_chair(b_furn, 200.5, 995.8, z0 + 0.010, yaw=-math.pi / 2, mat_seat="fabric_charcoal", style="office")
    for tx in (202.0, 208.5, 215.0):
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.95, z0 + 0.018, z0 + 0.56, "walnut")
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.44, z0 + 0.58, z0 + 2.36, "crimson")
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.95, z0 + 2.38, z0 + 2.52, "walnut")
        for tz in (1.15, 1.75):
            b_furn.box(tx - 2.05, tx + 2.05, 976.48, 976.88, z0 + tz, z0 + tz + 0.032, "granite")
            for tk in (-1.3, -0.45, 0.45, 1.3):
                b_furn.cylinder_z(tx + tk, 976.68, z0 + tz + 0.050, z0 + tz + 0.34, 0.09, "brass", segs=10)
        b_iglass.quad_uv((tx - 2.12, 976.98, z0 + 0.60), (tx + 2.12, 976.98, z0 + 0.60),
                         (tx + 2.12, 976.98, z0 + 2.35), (tx - 2.12, 976.98, z0 + 2.35), "glass_int")
    # Visitor Lounge Seating Group & Walnut Coffee Table in Main Lobby Center (int_03!)
    for lx in (207.0, 210.5, 214.0):
        b_furn.box(lx - 0.75, lx + 0.75, 987.2, 988.2, z0 + 0.018, z0 + 0.44, "fabric_charcoal")
        b_furn.box(lx - 0.75, lx + 0.75, 988.22, 988.48, z0 + 0.018, z0 + 0.88, "fabric_charcoal")
        b_furn.box(lx - 0.25, lx + 0.25, 987.90, 988.18, z0 + 0.46, z0 + 0.74, "fabric_red")
    b_furn.box(208.2, 212.8, 984.4, 985.8, z0 + 0.40, z0 + 0.46, "walnut")
    for clx in (208.5, 212.5):
        for cly in (984.6, 985.6):
            b_furn.cylinder_z(clx, cly, z0 + 0.018, z0 + 0.382, 0.028, "steel_dark", segs=8)
    b_furn.sign_on_wall("+X", 195.70, 989.0, 2.05, 2.20, 2.20, "WL_Sign_Pride", frame_mat="walnut")
    for lx in (202.0, 210.0, 217.0):
        for ly in (983.0, 994.0):
            add_troffer(b_ceil, col, root, f"L_Lobby_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.70, 1.35, 210.0)

    # ROOM 4: COLLABORATIVE STEM & AP PHYSICS CLASSROOM (teaching wall on solid West wall X=162.2 -> ZERO window conflict!)
    b_furn.sign_on_wall("+X", 162.20, 1014.0, 1.75, 4.40, 1.65, "WL_Sign_Board", frame_mat="chrome")
    b_furn.box(162.22, 162.36, 1004.0, 1024.5, 2.75, 3.12, "crimson")
    # Teacher podium desk + storage cabinet along West wall
    b_furn.box(164.2, 165.1, 1012.2, 1015.8, z0 + 0.72, z0 + 0.77, "walnut")
    b_furn.box(164.3, 165.0, 1012.3, 1015.7, z0 + 0.018, z0 + 0.702, "steel_dark")
    b_furn.box(162.3, 163.0, 1004.5, 1009.5, z0 + 0.018, z0 + 0.90, "oak_light")
    b_furn.box(162.28, 163.05, 1004.45, 1009.55, z0 + 0.918, z0 + 0.97, "granite")
    for rx in (169.5, 175.0, 180.5):
        for ry in (1009.5, 1017.5):
            b_furn.box(rx - 1.10, rx + 1.10, ry - 0.60, ry + 0.60, z0 + 0.72, z0 + 0.765, "oak_light")
            for cx_l in (-0.95, 0.95):
                for cy_l in (-0.48, 0.48):
                    b_furn.cylinder_z(rx + cx_l, ry + cy_l, z0 + 0.018, z0 + 0.702, 0.024, "steel_dark", segs=8)
            add_curved_chair(b_furn, rx - 0.48, ry - 0.92, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
            add_curved_chair(b_furn, rx + 0.48, ry - 0.92, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
            b_furn.box(rx - 0.35, rx + 0.35, ry + 0.15, ry + 0.22, z0 + 0.86, z0 + 1.24, "steel_dark")
            b_furn.cylinder_z(rx, ry + 0.18, z0 + 0.783, z0 + 0.845, 0.025, "steel_dark", segs=8)
    for lx in (169.0, 178.0):
        for ly in (1009.0, 1019.0):
            add_troffer(b_ceil, col, root, f"L_STEM_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.60, 1.20, 220.0)

    # ROOM 5: STUDENT LOCKER CORRIDOR SPINE & ADA STUDENT RESTROOMS (CLEAN NON-OVERLAPPING!)
    _add_locker_bank(b_furn, 185.5, 972.0, 26, z0, facing="+X")
    _add_locker_bank(b_furn, 195.4, 954.0, 30, z0, facing="-X")
    for cy in (954.0, 966.0, 978.0, 990.0, 1000.0):
        add_troffer(b_ceil, col, root, f"L_Corr_{int(cy)}", 190.5, cy, Z_L1_CEIL, 0.65, 1.30, 190.0)
        if cy in (966.0, 990.0):
            b_furn.sign_on_wall("-Y", 190.5, cy, 2.88, 0.56, 0.22, "WL_Sign_Exit", frame_mat="steel_dark")

    # ADA Student Restroom (X=138.4..161.8, Y=978.4..996.0 — 4-wall ceramic wainscot + vanity + towel/bin!)
    b_furn.box(139.0, 161.2, 995.62, 995.82, z0 + 0.018, z0 + 1.40, "tile_restroom")
    b_furn.box(139.0, 161.2, 995.56, 995.84, z0 + 1.42, z0 + 1.48, "granite")
    b_furn.box(139.0, 161.2, 978.38, 978.58, z0 + 0.018, z0 + 1.40, "tile_restroom")
    b_furn.box(139.0, 161.2, 978.36, 978.60, z0 + 1.42, z0 + 1.48, "granite")
    b_furn.box(138.35, 138.55, 978.62, 995.58, z0 + 0.018, z0 + 1.40, "tile_restroom")
    b_furn.box(138.34, 138.58, 978.62, 995.58, z0 + 1.42, z0 + 1.48, "granite")
    # Stainless paper-towel dispenser & grounded waste bin right beside vanity (>=20 mm clear of granite cap!)
    b_furn.box(155.8, 156.4, 995.24, 995.50, z0 + 1.22, z0 + 1.66, "chrome")
    b_furn.box(155.7, 156.5, 994.92, 995.50, z0 + 0.018, z0 + 0.78, "chrome")
    b_furn.box(145.0, 155.0, 994.88, 995.55, z0 + 0.018, z0 + 0.13, "steel_dark")
    b_furn.box(145.0, 155.0, 994.78, 995.55, z0 + 0.148, z0 + 0.79, "walnut")
    b_furn.box(144.9, 155.1, 994.72, 995.58, z0 + 0.808, z0 + 0.86, "granite")
    b_furn.box(145.2, 154.8, 995.52, 995.58, z0 + 1.15, z0 + 2.25, "chrome")
    for k in range(4):
        sx = 146.5 + k * 2.30
        b_furn.cylinder_z(sx, 995.12, z0 + 0.878, z0 + 0.925, 0.26, "porcelain", segs=16)
        b_furn.cylinder_z(sx, 995.12, z0 + 0.943, z0 + 0.960, 0.19, "basin_dark", segs=16)
        b_furn.pipe((sx, 995.42, z0 + 0.878), (sx, 995.42, z0 + 1.05), 0.016, "chrome", segs=8)
        b_furn.pipe((sx, 995.42, z0 + 1.05), (sx, 995.24, z0 + 1.03), 0.014, "chrome", segs=8)
    b_furn.box(144.8, 155.4, 980.82, 980.92, z0 + 2.09, z0 + 2.16, "chrome")
    for idx, sx in enumerate([146.5, 149.2, 152.2]):
        b_furn.cylinder_z(sx, 979.25, z0 + 0.018, z0 + 0.35, 0.16, "porcelain", segs=14)
        b_furn.cylinder_z(sx, 979.25, z0 + 0.368, z0 + 0.44, 0.22, "porcelain", segs=14)
        b_furn.cylinder_z(sx, 979.25, z0 + 0.458, z0 + 0.474, 0.14, "basin_dark", segs=14)
        b_furn.box(sx - 0.18, sx + 0.18, 978.65, 978.90, z0 + 0.42, z0 + 0.82, "porcelain")
        b_furn.pipe((sx, 978.80, z0 + 0.838), (sx, 978.80, z0 + 1.08), 0.018, "chrome", segs=8)
        b_furn.pipe((sx - 0.45, 978.72, z0 + 0.90), (sx + 0.45, 978.72, z0 + 0.90), 0.018, "chrome", segs=8)
        b_furn.box(sx - 1.25, sx - 1.18, 978.62, 980.78, z0 + 0.24, z0 + 2.04, "crimson")
        b_furn.box(sx - 1.28, sx - 1.14, 980.82, 980.94, z0 + 0.018, z0 + 2.07, "crimson")
        if idx == 2:
            b_furn.box(sx + 1.35, sx + 1.42, 978.62, 980.78, z0 + 0.24, z0 + 2.04, "crimson")
            b_furn.box(sx + 1.32, sx + 1.46, 980.82, 980.94, z0 + 0.018, z0 + 2.07, "crimson")
            b_furn.box(sx - 1.12, sx - 1.06, 981.02, 982.12, z0 + 0.24, z0 + 2.02, "crimson", yaw=-0.45)
        else:
            b_furn.box(sx - 1.08, sx + 1.08, 980.84, 980.92, z0 + 0.24, z0 + 2.02, "crimson")
    for lx in (147.0, 154.0):
        add_troffer(b_ceil, col, root, f"L_Restroom_{int(lx)}", lx, 987.5, Z_L1_CEIL, 0.70, 1.35, 220.0)
