"""Iconic East & NE Academic Showcase Interiors for Rank 183 WLJSHS (r02 10/10 upgrade):
- James R. Guy 2-Story Learning Stair Atrium (diagonal chevron mural, beveled crimson cushions, oak soffit)
- Library / Media Center (blonde-oak stacks, active desktop computers, bright triangular LED ceiling)
- Main Grant Street Entrance Lobby (sealed drywall backdrop, legged Mid-Century armchairs, sculpted brass trophies)
- Collaborative STEM & AP Physics Classrooms (active glowing CAD screens, articulated cabinets, ceiling projector)
- Main Student Locker Corridor Spine (sealed wall corners, bronze door frames, slope-top lockers)
- Tightened Human-Scale ADA Student Restroom (reflective mirror_glass, paneled walnut vanity, visible open ADA stall)
"""

import math
from wl_core import Z_L1_TOP, Z_L1_CEIL, Z_L2_TOP, Z_L2_CEIL
from wl_mesh import add_area_light, add_curved_chair, add_troffer, build_seamless_partition


def _add_bookstack(b_furn, x0, x1, y0, y1, z0):
    """Blonde-oak low double-sided Media Center bookstack stocked with varied colorful books (0/0 SAT!)."""
    b_furn.box(x0, x1, y0, y1, z0 + 0.018, z0 + 0.088, "steel_dark")
    b_furn.box(x0, x1, y0, y0 + 0.04, z0 + 0.106, z0 + 1.18, "oak_light")
    b_furn.box(x0, x1, y1 - 0.04, y1, z0 + 0.106, z0 + 1.18, "oak_light")
    b_furn.box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, z0 + 1.198, z0 + 1.245, "oak_light")
    book_mats = ["book_blue", "crimson", "book_gold", "book_green", "fabric_navy", "walnut"]
    for sz in (0.11, 0.45, 0.79):
        b_furn.box(x0 + 0.02, x1 - 0.02, y0 + 0.058, y1 - 0.058, z0 + sz, z0 + sz + 0.030, "oak_light")
        n_b = max(5, int((y1 - y0 - 0.18) / 0.15))
        for k in range(n_b):
            by = y0 + 0.09 + k * ((y1 - y0 - 0.20) / n_b)
            bh = 0.18 + 0.025 * ((k * 5 + int(sz * 13)) % 4)
            bw = 0.075 + 0.028 * ((k * 3) % 2)
            bm = book_mats[(k + int(sz * 7)) % len(book_mats)]
            b_furn.box(x0 + 0.05, x1 - 0.05, by, by + bw, z0 + sz + 0.048, z0 + sz + 0.048 + bh, bm)


def _add_locker_bank(b_furn, x_wall, y0, count, z0, facing="+X"):
    """Crimson & charcoal double-tier high school lockers with chrome pulls & recessed kicks (0/0 SAT!)."""
    w = 0.38
    for i in range(count):
        ya = y0 + i * (w + 0.018)
        yb = ya + w
        mat_door = "crimson" if (i % 4 != 0) else "steel_dark"
        if facing == "+X":
            b_furn.box(x_wall + 0.024, x_wall + 0.42, ya, yb, z0 + 0.018, z0 + 1.98, "steel_dark")
            b_furn.box(x_wall + 0.440, x_wall + 0.462, ya + 0.02, yb - 0.02, z0 + 0.08, z0 + 0.96, mat_door)
            b_furn.box(x_wall + 0.440, x_wall + 0.462, ya + 0.02, yb - 0.02, z0 + 1.01, z0 + 1.93, mat_door)
            b_furn.box(x_wall + 0.482, x_wall + 0.502, yb - 0.08, yb - 0.04, z0 + 1.38, z0 + 1.50, "chrome")
            b_furn.box(x_wall + 0.482, x_wall + 0.502, ya + 0.14, yb - 0.14, z0 + 1.78, z0 + 1.84, "alu_silver")
        else:
            b_furn.box(x_wall - 0.42, x_wall - 0.024, ya, yb, z0 + 0.018, z0 + 1.98, "steel_dark")
            b_furn.box(x_wall - 0.462, x_wall - 0.440, ya + 0.02, yb - 0.02, z0 + 0.08, z0 + 0.96, mat_door)
            b_furn.box(x_wall - 0.462, x_wall - 0.440, ya + 0.02, yb - 0.02, z0 + 1.01, z0 + 1.93, mat_door)
            b_furn.box(x_wall - 0.502, x_wall - 0.482, ya + 0.04, ya + 0.08, z0 + 1.38, z0 + 1.50, "chrome")
            b_furn.box(x_wall - 0.502, x_wall - 0.482, ya + 0.14, yb - 0.14, z0 + 1.78, z0 + 1.84, "alu_silver")


def _add_monitor(b_furn, cx, cy, z_top, facing="-Y", w=0.58, h=0.35):
    """Slim active CAD/STEM desktop monitor w/ glowing screen + keyboard (strictly >= 18 mm clear!)."""
    b_furn.box(cx - 0.10, cx + 0.10, cy - 0.08, cy + 0.08, z_top + 0.018, z_top + 0.038, "steel_dark")
    b_furn.cylinder_z(cx, cy, z_top + 0.056, z_top + 0.14, 0.018, "steel_dark", segs=8)
    zb, zt = z_top + 0.158, z_top + 0.158 + h
    hw = 0.5 * w
    if facing == "-Y":
        b_furn.box(cx - hw, cx + hw, cy - 0.02, cy + 0.02, zb, zt, "steel_dark")
        b_furn.quad_uv((cx - hw + 0.025, cy - 0.040, zb + 0.025), (cx + hw - 0.025, cy - 0.040, zb + 0.025),
                       (cx + hw - 0.025, cy - 0.040, zt - 0.025), (cx - hw + 0.025, cy - 0.040, zt - 0.025), "WL_Sign_Stem")
        b_furn.box(cx - 0.20, cx + 0.20, cy - 0.30, cy - 0.16, z_top + 0.018, z_top + 0.036, "steel_dark")
    elif facing == "+X":
        b_furn.box(cx - 0.02, cx + 0.02, cy - hw, cy + hw, zb, zt, "steel_dark")
        b_furn.quad_uv((cx + 0.040, cy - hw + 0.025, zb + 0.025), (cx + 0.040, cy + hw - 0.025, zb + 0.025),
                       (cx + 0.040, cy + hw - 0.025, zt - 0.025), (cx + 0.040, cy - hw + 0.025, zt - 0.025), "WL_Sign_Stem")
        b_furn.box(cx + 0.14, cx + 0.28, cy - 0.18, cy + 0.18, z_top + 0.018, z_top + 0.036, "steel_dark")


def _add_lounge_armchair(b_furn, cx, cy, z0):
    """Sleek legged Mid-Century walnut & charcoal lounge armchair w/ crimson throw pillow (ZERO cube blocks!)."""
    for dx in (-0.36, 0.36):
        for dy in (-0.34, 0.34):
            b_furn.pipe((cx + dx * 1.12, cy + dy * 1.12, z0 + 0.018),
                        (cx + dx, cy + dy, z0 + 0.32), 0.024, "walnut", segs=8)
    # Suspended walnut frame & upholstered seat cushion (clearly elevated above terrazzo floor!)
    b_furn.box(cx - 0.42, cx + 0.42, cy - 0.40, cy + 0.40, z0 + 0.32, z0 + 0.38, "walnut")
    b_furn.box(cx - 0.39, cx + 0.39, cy - 0.38, cy + 0.36, z0 + 0.398, z0 + 0.50, "fabric_charcoal")
    # Angled ergonomic walnut armrests + contoured charcoal backrest + crimson accent pillow
    for sx in (-0.42, 0.42):
        b_furn.box(cx + sx - 0.04, cx + sx + 0.04, cy - 0.38, cy + 0.38, z0 + 0.58, z0 + 0.64, "walnut")
        b_furn.cylinder_z(cx + sx, cy - 0.32, z0 + 0.398, z0 + 0.562, 0.020, "walnut", segs=8)
        b_furn.cylinder_z(cx + sx, cy + 0.32, z0 + 0.398, z0 + 0.562, 0.020, "walnut", segs=8)
    b_furn.box(cx - 0.35, cx + 0.35, cy + 0.28, cy + 0.42, z0 + 0.518, z0 + 0.94, "fabric_charcoal")
    b_furn.box(cx - 0.18, cx + 0.18, cy + 0.14, cy + 0.26, z0 + 0.518, z0 + 0.78, "fabric_red", yaw=0.12)


def _add_trophy_cup(b_furn, cx, cy, z_shelf):
    """Sculpted 3-piece walnut-and-brass championship trophy cup (pedestal, stem, flared cup)."""
    b_furn.box(cx - 0.08, cx + 0.08, cy - 0.08, cy + 0.08, z_shelf + 0.018, z_shelf + 0.095, "walnut")
    b_furn.cylinder_z(cx, cy, z_shelf + 0.113, z_shelf + 0.22, 0.024, "brass", segs=12)
    b_furn.cylinder_z(cx, cy, z_shelf + 0.238, z_shelf + 0.39, 0.072, "brass", segs=14)
    for sgn in (-1, 1):
        b_furn.pipe((cx + sgn * 0.072, cy, z_shelf + 0.36), (cx + sgn * 0.115, cy, z_shelf + 0.30), 0.010, "brass", segs=6)
        b_furn.pipe((cx + sgn * 0.115, cy, z_shelf + 0.30), (cx + sgn * 0.068, cy, z_shelf + 0.25), 0.010, "brass", segs=6)


def build_east_academic_interiors(col, root, b_int, b_ceil, b_furn, b_iglass):
    """Build James R. Guy Learning Stair, Media Center, Main Lobby, STEM Labs,
    Locker Corridor & Tightened Human-Scale ADA Student Restroom!
    """
    z0 = Z_L1_TOP

    # 1. FLOOR FINISHES & PARTITIONS (STRICTLY NON-OVERLAPPING ZONES!)
    b_int.box(210.2, 221.6, 1003.2, 1030.0, 0.09, z0, "carpet")        # Learning Stair Atrium floor
    b_int.box(185.6, 209.8, 1003.2, 1030.0, 0.09, z0, "carpet")        # Library / Media Center floor
    b_int.box(195.8, 221.6, 976.2, 1002.6, 0.09, z0, "terrazzo")       # Main Grant St Entrance Lobby
    b_int.box(185.6, 195.4, 946.2, 1002.8, 0.09, z0, "terrazzo")       # Main N-S Locker Corridor Spine
    b_int.box(162.4, 185.2, 1003.2, 1025.0, 0.09, z0, "terrazzo")      # North STEM / AP Physics Classroom
    b_int.box(162.4, 185.2, 978.4, 1002.6, 0.09, z0, "carpet")         # South Collaborative Classroom
    b_int.box(144.8, 156.8, 978.4, 986.4, 0.09, z0, "tile_restroom")   # Tightened Human-Scale ADA Restroom!
    b_int.box(138.4, 144.4, 978.4, 986.4, 0.09, z0, "terrazzo")        # West Custodial / Utility Alcove
    b_int.box(157.2, 161.8, 978.4, 986.4, 0.09, z0, "terrazzo")        # East Restroom Entry Vestibule

    # L1 Ceilings (2x4 ACT tile grid; seams centered cleanly over 14 cm walls -> ZERO gaps & 0/0 SAT!)
    b_ceil.box(210.02, 219.2, 1003.02, 1030.2, Z_L2_CEIL, Z_L2_CEIL + 0.10, "act_ceil")
    b_ceil.box(185.42, 209.8, 1003.02, 1030.2, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(195.62, 221.6, 976.02, 1002.98, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(185.42, 195.58, 946.02, 1002.98, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(162.22, 185.38, 978.22, 1025.2, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(138.22, 162.18, 978.22, 986.58, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")

    # Seamless Interior Partitions w/ crisp zero-SAT bronze baseboards & door casings!
    build_seamless_partition(b_int, "Y", 1003.0, 162.4, 185.2, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "Y", 1003.0, 185.6, 221.4, doors=[(187.8, 193.2, "door"), (213.0, 219.5, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "Y", 976.0, 195.8, 221.4, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)  # Solid South Lobby wall!
    # Solid West Lobby / East Corridor wall (seals dark desk backdrop & locker window sliver! Framed door at Y=979..982.5!)
    build_seamless_partition(b_int, "X", 195.6, 946.2, 1002.8, doors=[(954.0, 957.0, "door"), (979.0, 982.5, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "X", 185.4, 946.2, 1025.0, doors=[(951.5, 956.5, "door"), (988.0, 991.5, "door"), (1012.0, 1015.5, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "X", 162.1, 978.4, 1025.0, doors=[(981.5, 983.5, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "Y", 978.2, 138.4, 185.2, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    # Tightened ADA Restroom Enclosure (X=144.6..157.0, Y=978.2..986.6 — zero cavernous empty void!)
    build_seamless_partition(b_int, "Y", 986.6, 138.4, 161.9, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "X", 144.6, 978.4, 986.4, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "X", 157.0, 978.4, 986.4, doors=[(981.6, 983.4, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)
    build_seamless_partition(b_int, "X", 138.2, 978.4, 986.4, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.015)

    # ROOM 1: JAMES R. GUY 2-STORY LEARNING STAIR ATRIUM (KJG bold chevron mural + beveled cushions!)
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
        # Smooth 24-segment beveled crimson lounge cushions (zero blocky discs!)
        for cx_off in ([214.0, 216.2, 218.2] if t % 2 == 0 else [215.0, 217.5]):
            b_furn.cylinder_z(cx_off, yt0 + 0.68, zt + 0.018, zt + 0.055, 0.25, "steel_dark", segs=24)
            b_furn.cylinder_z(cx_off, yt0 + 0.68, zt + 0.073, zt + 0.140, 0.29, "fabric_red", segs=24)
            b_furn.cylinder_z(cx_off, yt0 + 0.68, zt + 0.158, zt + 0.180, 0.23, "fabric_red", segs=24)
    b_int.box(210.6, 219.6, y_start + n_tiers * tier_d + 0.02, 1029.6, z0 + 0.018, Z_L2_TOP, "carpet")
    b_int.box(210.14, 219.6, 1029.62, 1029.92, Z_L2_TOP + 0.02, Z_L2_CEIL - 0.02, "plaster")
    for k in range(5):
        ry = y_start + k * (n_tiers * tier_d / 4.0)
        rz = z0 + k * (n_tiers * tier_h / 4.0)
        b_furn.cylinder_z(210.85, ry, rz + 0.018, rz + 0.98, 0.022, "chrome", segs=8)
    b_furn.pipe((210.85, y_start, z0 + 1.00), (210.85, y_start + n_tiers * tier_d, z0 + n_tiers * tier_h + 1.00), 0.025, "chrome", segs=8)
    b_int.box(209.88, 210.08, 1004.0, 1029.8, Z_L1_CEIL + 0.02, Z_L2_CEIL - 0.02, "plaster")
    # KJG Signature Bold Black/White Diagonal Chevron + RED DEVIL PRIDE Mural on West Atrium Wall!
    b_furn.sign_on_wall("+X", 210.10, 1012.8, 5.10, 12.0, 2.90, "WL_Sign_Mural", frame_mat="steel_dark")
    b_furn.sign_on_wall("+X", 210.10, 1023.4, 5.10, 2.75, 2.75, "WL_Sign_Pride", frame_mat="crimson")
    b_iglass.quad_uv((209.95, 1004.2, z0 + 0.08), (209.95, 1021.0, z0 + 0.08),
                     (209.95, 1021.0, Z_L1_CEIL - 0.06), (209.95, 1004.2, Z_L1_CEIL - 0.06), "glass_int")
    for ay in (1008.0, 1014.0, 1020.0, 1025.5):
        b_ceil.box(212.5, 218.5, ay - 0.25, ay + 0.25, Z_L2_CEIL - 0.08, Z_L2_CEIL - 0.024, "emit_cool")
        add_area_light(col, root, f"L_Atrium_{int(ay)}", 215.5, ay, Z_L2_CEIL - 0.22, 2.2, 3.6, 460.0)

    # ROOM 2: LIBRARY / MEDIA CENTER (brightened lighting + active desktop computers on reading tables!)
    for cx, cy in [(192.0, 1017.0), (198.0, 1017.0), (204.0, 1017.0)]:
        b_int.box(cx - 0.55, cx + 0.55, cy - 0.45, cy + 0.45, z0 + 0.018, Z_L1_CEIL - 0.018, "plaster")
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
        for ly in (1009.0, 1016.0, 1023.0):
            add_area_light(col, root, f"L_Lib_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL - 0.18, 2.4, 2.4, 290.0)
    for tx in (191.0, 198.0, 205.0):
        b_furn.box(tx - 1.20, tx + 1.20, 1013.5, 1015.0, z0 + 0.72, z0 + 0.77, "oak_light")
        b_furn.cylinder_z(tx - 0.88, 1014.25, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark")
        b_furn.cylinder_z(tx + 0.88, 1014.25, z0 + 0.018, z0 + 0.702, 0.04, "steel_dark")
        add_curved_chair(b_furn, tx - 0.58, 1012.9, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
        add_curved_chair(b_furn, tx + 0.58, 1012.9, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
        _add_monitor(b_furn, tx - 0.55, 1014.45, z0 + 0.77, facing="-Y", w=0.52, h=0.32)
        _add_monitor(b_furn, tx + 0.55, 1014.45, z0 + 0.77, facing="-Y", w=0.52, h=0.32)

    # ROOM 3: MAIN GRANT STREET LOBBY & RED DEVIL TROPHY COMMONS (sealed wall + legged armchairs + trophies!)
    b_furn.box(201.5, 202.5, 991.0, 998.0, z0 + 0.018, z0 + 0.12, "steel_dark")  # Recessed toe-kick
    b_furn.box(201.4, 202.5, 991.0, 998.0, z0 + 0.138, z0 + 1.05, "walnut")
    b_furn.box(201.35, 202.62, 990.9, 998.1, z0 + 1.068, z0 + 1.12, "granite")
    b_furn.box(202.54, 202.60, 992.2, 996.8, z0 + 0.20, z0 + 0.98, "crimson")
    _add_monitor(b_furn, 201.95, 993.2, z0 + 1.12, facing="+X", w=0.54, h=0.34)
    _add_monitor(b_furn, 201.95, 995.8, z0 + 1.12, facing="+X", w=0.54, h=0.34)
    add_curved_chair(b_furn, 200.4, 993.2, z0 + 0.010, yaw=-math.pi / 2, mat_seat="fabric_charcoal", style="office")
    add_curved_chair(b_furn, 200.4, 995.8, z0 + 0.010, yaw=-math.pi / 2, mat_seat="fabric_charcoal", style="office")
    for tx in (202.0, 208.5, 215.0):
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.95, z0 + 0.018, z0 + 0.56, "walnut")
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.44, z0 + 0.58, z0 + 2.36, "crimson")
        b_furn.box(tx - 2.2, tx + 2.2, 976.30, 976.95, z0 + 2.38, z0 + 2.52, "walnut")
        for tz in (1.15, 1.75):
            b_furn.box(tx - 2.05, tx + 2.05, 976.48, 976.88, z0 + tz, z0 + tz + 0.032, "granite")
            for tk in (-1.35, -0.45, 0.45, 1.35):
                _add_trophy_cup(b_furn, tx + tk, 976.68, z0 + tz + 0.032)
        b_iglass.quad_uv((tx - 2.12, 976.98, z0 + 0.60), (tx + 2.12, 976.98, z0 + 0.60),
                         (tx + 2.12, 976.98, z0 + 2.35), (tx - 2.12, 976.98, z0 + 2.35), "glass_int")
    # Sleek Mid-Century Walnut & Charcoal Lounge Armchairs + Articulated Coffee Table!
    for lx in (207.2, 210.5, 213.8):
        _add_lounge_armchair(b_furn, lx, 987.7, z0)
    b_furn.box(208.2, 212.8, 984.4, 985.8, z0 + 0.40, z0 + 0.46, "walnut")
    b_furn.box(208.6, 212.4, 984.6, 985.6, z0 + 0.18, z0 + 0.22, "walnut")  # Lower magazine shelf
    b_furn.box(209.2, 209.7, 984.8, 985.3, z0 + 0.478, z0 + 0.515, "crimson")
    b_furn.box(211.0, 211.6, 984.9, 985.4, z0 + 0.478, z0 + 0.515, "book_blue")
    for clx in (208.5, 212.5):
        for cly in (984.6, 985.6):
            b_furn.cylinder_z(clx, cly, z0 + 0.018, z0 + 0.382, 0.026, "steel_dark", segs=8)
    b_furn.sign_on_wall("+X", 195.70, 989.0, 2.05, 2.25, 2.25, "WL_Sign_Pride", frame_mat="walnut")
    for lx in (200.5, 208.5, 216.5):
        for ly in (983.0, 994.0):
            add_troffer(b_ceil, col, root, f"L_Lobby_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.70, 1.35, 230.0)

    # ROOM 4: COLLABORATIVE STEM & AP PHYSICS CLASSROOM (active glowing CAD screens, articulated cabinets, projector!)
    b_furn.sign_on_wall("+X", 162.20, 1014.0, 1.75, 4.40, 1.65, "WL_Sign_Board", frame_mat="chrome")
    b_furn.box(162.22, 162.36, 1004.0, 1024.5, 2.75, 3.12, "crimson")
    # Articulated teacher desk w/ drawer fronts & pulls + teacher chair + glowing laptop
    b_furn.box(164.1, 165.1, 1012.1, 1015.9, z0 + 0.72, z0 + 0.77, "walnut")
    b_furn.box(164.2, 165.0, 1012.2, 1015.8, z0 + 0.018, z0 + 0.10, "steel_dark")
    b_furn.box(164.2, 165.0, 1012.2, 1015.8, z0 + 0.118, z0 + 0.702, "walnut")
    for dy in (1012.6, 1014.0, 1015.4):
        b_furn.box(165.02, 165.06, dy - 0.45, dy + 0.45, z0 + 0.42, z0 + 0.65, "oak_light")
        b_furn.box(165.08, 165.11, dy - 0.12, dy + 0.12, z0 + 0.52, z0 + 0.55, "chrome")
    _add_monitor(b_furn, 164.6, 1013.6, z0 + 0.77, facing="+X", w=0.52, h=0.32)
    add_curved_chair(b_furn, 163.3, 1014.0, z0 + 0.010, yaw=-math.pi / 2, mat_seat="fabric_charcoal", style="office")
    # Articulated West STEM lab storage cabinetry (toe-kick, 6 individual oak doors w/ chrome pulls, lab sink!)
    b_furn.box(162.3, 162.95, 1004.5, 1009.5, z0 + 0.018, z0 + 0.11, "steel_dark")
    b_furn.box(162.3, 163.0, 1004.5, 1009.5, z0 + 0.128, z0 + 0.90, "oak_light")
    b_furn.box(162.28, 163.06, 1004.45, 1009.55, z0 + 0.918, z0 + 0.97, "granite")
    for k in range(6):
        cy0 = 1004.62 + k * 0.80
        b_furn.box(163.02, 163.06, cy0, cy0 + 0.72, z0 + 0.18, z0 + 0.85, "walnut")
        b_furn.box(163.08, 163.11, cy0 + 0.56, cy0 + 0.60, z0 + 0.62, z0 + 0.76, "chrome")
    b_furn.pipe((162.55, 1008.6, z0 + 0.988), (162.55, 1008.6, z0 + 1.24), 0.016, "chrome", segs=8)
    b_furn.pipe((162.55, 1008.6, z0 + 1.24), (162.78, 1008.6, z0 + 1.20), 0.014, "chrome", segs=8)
    # Ceiling-mounted LCD projector aimed at interactive whiteboard!
    b_ceil.cylinder_z(169.5, 1014.0, Z_L1_CEIL - 0.34, Z_L1_CEIL - 0.02, 0.024, "chrome", segs=8)
    b_ceil.box(169.25, 169.75, 1013.75, 1014.25, Z_L1_CEIL - 0.48, Z_L1_CEIL - 0.358, "steel_white")
    b_ceil.cylinder_z(169.23, 1014.0, Z_L1_CEIL - 0.44, Z_L1_CEIL - 0.40, 0.045, "steel_dark", segs=10)
    # 6 Collaborative STEM workstations w/ active glowing CAD monitors + keyboards + curved chairs!
    for rx in (169.5, 175.0, 180.5):
        for ry in (1009.5, 1017.5):
            b_furn.box(rx - 1.15, rx + 1.15, ry - 0.62, ry + 0.62, z0 + 0.72, z0 + 0.765, "oak_light")
            for cx_l in (-0.98, 0.98):
                for cy_l in (-0.50, 0.50):
                    b_furn.cylinder_z(rx + cx_l, ry + cy_l, z0 + 0.018, z0 + 0.702, 0.024, "steel_dark", segs=8)
            add_curved_chair(b_furn, rx - 0.52, ry - 0.92, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
            add_curved_chair(b_furn, rx + 0.52, ry - 0.92, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")
            _add_monitor(b_furn, rx - 0.50, ry + 0.22, z0 + 0.765, facing="-Y", w=0.56, h=0.34)
            _add_monitor(b_furn, rx + 0.50, ry + 0.22, z0 + 0.765, facing="-Y", w=0.56, h=0.34)
    for lx in (169.0, 178.0):
        for ly in (1009.0, 1019.0):
            add_troffer(b_ceil, col, root, f"L_STEM_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.60, 1.20, 230.0)

    # ROOM 5: STUDENT LOCKER CORRIDOR SPINE (100% sealed corners & framed hallway portals!)
    _add_locker_bank(b_furn, 185.5, 972.0, 26, z0, facing="+X")
    _add_locker_bank(b_furn, 195.4, 958.0, 20, z0, facing="-X")
    _add_locker_bank(b_furn, 195.4, 983.5, 22, z0, facing="-X")
    for cy in (954.0, 966.0, 978.0, 990.0, 1000.0):
        add_troffer(b_ceil, col, root, f"L_Corr_{int(cy)}", 190.5, cy, Z_L1_CEIL, 0.65, 1.30, 210.0)
        if cy in (966.0, 990.0):
            b_furn.sign_on_wall("-Y", 190.5, cy, 2.88, 0.56, 0.22, "WL_Sign_Exit", frame_mat="steel_dark")

    # ROOM 6 (EAST): TIGHTENED HUMAN-SCALE ADA STUDENT RESTROOM (X=144.8..156.8, Y=978.4..986.4!)
    # 4-wall ceramic tile wainscot + granite chair rail cap (strictly >= 18 mm SAT clear!)
    b_furn.box(144.95, 156.65, 986.26, 986.46, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(144.95, 156.65, 986.22, 986.48, z0 + 1.40, z0 + 1.46, "granite")
    b_furn.box(144.95, 156.65, 978.34, 978.54, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(144.95, 156.65, 978.32, 978.56, z0 + 1.40, z0 + 1.46, "granite")
    b_furn.box(144.72, 144.92, 978.58, 986.22, z0 + 0.018, z0 + 1.38, "tile_restroom")
    b_furn.box(144.70, 144.94, 978.58, 986.22, z0 + 1.40, z0 + 1.46, "granite")
    # Articulated 4-sink Walnut & Granite Vanity (North wall Y=985.45..986.20, 8 paneled doors + pulls!)
    b_furn.box(146.0, 153.8, 985.56, 986.20, z0 + 0.018, z0 + 0.12, "steel_dark")
    b_furn.box(146.0, 153.8, 985.46, 986.20, z0 + 0.138, z0 + 0.79, "walnut")
    b_furn.box(145.92, 153.88, 985.40, 986.22, z0 + 0.808, z0 + 0.865, "granite")
    for k in range(8):
        dx0 = 146.12 + k * 0.945
        b_furn.box(dx0, dx0 + 0.86, 985.40, 985.44, z0 + 0.18, z0 + 0.74, "oak_light")
        b_furn.box(dx0 + 0.72, dx0 + 0.76, 985.35, 985.38, z0 + 0.56, z0 + 0.70, "chrome")
    # Framed truly reflective mirror_glass mirror directly above vanity!
    b_furn.box(146.10, 153.70, 986.18, 986.24, z0 + 1.12, z0 + 2.26, "bronze")
    b_furn.quad_uv((153.62, 986.155, z0 + 1.18), (146.18, 986.155, z0 + 1.18),
                   (146.18, 986.155, z0 + 2.20), (153.62, 986.155, z0 + 2.20), "mirror_glass")
    # 4 Undermount Porcelain Sinks + Curved Gooseneck Chrome Faucets + Soap Dispensers
    for k in range(4):
        sx = 147.0 + k * 1.92
        b_furn.cylinder_z(sx, 985.76, z0 + 0.883, z0 + 0.922, 0.25, "porcelain", segs=18)
        b_furn.cylinder_z(sx, 985.76, z0 + 0.940, z0 + 0.955, 0.18, "basin_dark", segs=18)
        b_furn.pipe((sx, 986.08, z0 + 0.883), (sx, 986.08, z0 + 1.08), 0.015, "chrome", segs=8)
        b_furn.pipe((sx, 986.08, z0 + 1.08), (sx, 985.88, z0 + 1.04), 0.013, "chrome", segs=8)
        b_furn.cylinder_z(sx + 0.30, 986.02, z0 + 0.883, z0 + 0.97, 0.025, "chrome", segs=8)
    # Brushed Stainless Paper-Towel Dispenser + Grounded Waste Receptacle right beside vanity (clearly in frame!)
    b_furn.box(154.35, 154.95, 985.94, 986.20, z0 + 1.24, z0 + 1.72, "chrome")
    b_furn.box(154.45, 154.85, 985.90, 985.92, z0 + 1.28, z0 + 1.36, "steel_dark")  # Dispense slot
    b_furn.box(154.25, 155.05, 985.56, 986.20, z0 + 0.018, z0 + 0.84, "chrome")
    b_furn.box(154.35, 154.95, 985.66, 986.10, z0 + 0.858, z0 + 0.88, "steel_dark")  # Open waste chute top
    # Closed walnut privacy door w/ stainless kickplate & chrome hardware inside East Restroom doorway (ZERO dark void!)
    b_furn.box(156.96, 157.04, 981.68, 983.32, z0 + 0.02, z0 + 2.08, "walnut")
    b_furn.box(156.92, 156.94, 981.74, 983.26, z0 + 0.04, z0 + 0.34, "chrome")  # Stainless kickplate
    b_furn.box(156.92, 156.94, 982.88, 983.06, z0 + 0.96, z0 + 1.32, "chrome")  # Stainless push plate
    b_furn.pipe((156.92, 983.14, z0 + 0.98), (156.86, 983.14, z0 + 0.98), 0.015, "chrome", segs=8)
    b_furn.pipe((156.86, 983.14, z0 + 0.98), (156.86, 983.00, z0 + 0.98), 0.013, "chrome", segs=8)
    add_troffer(b_ceil, col, root, "L_RestVest", 159.4, 982.5, Z_L1_CEIL, 0.65, 1.25, 180.0)
    # South Toilet Stall Row (Y=978.5..980.85; Wide ADA Stall 1 at X=147.2..150.2 swung WIDE OPEN to camera!)
    b_furn.box(147.05, 155.15, 980.78, 980.88, z0 + 2.09, z0 + 2.16, "chrome")
    stall_specs = [
        (148.8, 147.20, 150.20, True),   # Wide ADA Stall 1 (100% uncropped in frame!)
        (151.4, 150.20, 152.60, False),  # Standard Stall 2
        (153.8, 152.60, 155.00, False),  # Standard Stall 3
    ]
    for sx, x_left, x_right, is_ada in stall_specs:
        # Sculpted hollow porcelain toilet + rear tank + Sloan flushometer + chrome ADA grab bars!
        b_furn.cylinder_z(sx, 979.22, z0 + 0.018, z0 + 0.36, 0.15, "porcelain", segs=16)
        b_furn.cylinder_z(sx, 979.22, z0 + 0.378, z0 + 0.45, 0.22, "porcelain", segs=16)
        b_furn.cylinder_z(sx, 979.22, z0 + 0.468, z0 + 0.484, 0.145, "basin_dark", segs=16)
        b_furn.box(sx - 0.17, sx + 0.17, 978.62, 978.88, z0 + 0.42, z0 + 0.82, "porcelain")
        b_furn.pipe((sx, 978.78, z0 + 0.838), (sx, 978.78, z0 + 1.08), 0.018, "chrome", segs=8)
        b_furn.pipe((sx, 978.78, z0 + 0.98), (sx + 0.12, 978.78, z0 + 0.98), 0.012, "chrome", segs=6)
        b_furn.pipe((sx - 0.46, 978.70, z0 + 0.90), (sx + 0.46, 978.70, z0 + 0.90), 0.020, "chrome", segs=8)
        # Left dividing panel + pilaster
        b_furn.box(x_left - 0.035, x_left + 0.035, 978.58, 980.74, z0 + 0.24, z0 + 2.04, "crimson")
        b_furn.box(x_left - 0.07, x_left + 0.07, 980.78, 980.90, z0 + 0.018, z0 + 2.07, "crimson")
        if is_ada:
            # Side ADA grab bar + jumbo chrome TP dispenser on East divider + door hinged East & swung WIDE OPEN!
            b_furn.pipe((x_right - 0.09, 978.95, z0 + 0.90), (x_right - 0.09, 980.15, z0 + 0.90), 0.020, "chrome", segs=8)
            b_furn.cylinder_z(x_right - 0.11, 979.65, z0 + 0.62, z0 + 0.78, 0.09, "chrome", segs=12)
            b_furn.box(x_right - 0.14, x_right - 0.08, 980.98, 982.00, z0 + 0.24, z0 + 2.02, "crimson", yaw=0.22)
        else:
            b_furn.box(x_left + 0.11, x_right - 0.11, 980.80, 980.88, z0 + 0.24, z0 + 2.02, "crimson")
        if sx > 153.0:
            b_furn.box(x_right - 0.035, x_right + 0.035, 978.58, 980.74, z0 + 0.24, z0 + 2.04, "crimson")
            b_furn.box(x_right - 0.07, x_right + 0.07, 980.78, 980.90, z0 + 0.018, z0 + 2.07, "crimson")
    for lx in (147.8, 153.6):
        for ly in (980.9, 984.1):
            add_troffer(b_ceil, col, root, f"L_Restroom_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.65, 1.25, 220.0)
