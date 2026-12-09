"""NW Wing, Central Academic Core & L2 Classrooms for Rank 183 WLJSHS:
Populates 100% of the previously blank NW & Central floorplan quadrants (`plan_01`, `plan_02`)
and furnishes rooms directly behind the West elevation (`ext_09`) windows:
- Band & Orchestra Rehearsal Room (risers, music stands, chairs, percussion)
- 3 West Academic Classrooms (L1 & L2 desks, chairs, whiteboards, ceilings & partitions)
- Commercial Kitchen & Culinary Prep Suite (stainless islands, range hoods, coolers)
- Central Student Commons & Guidance / Counseling Suite (north of tightened ADA Restroom)
- North Academic Wing General Classrooms (X=130..161, Y=1004..1025)
"""

import math
from wl_core import Z_L1_TOP, Z_L1_CEIL, Z_L2_TOP, Z_L2_CEIL
from wl_mesh import add_area_light, add_curved_chair, add_troffer, build_seamless_partition


def _furnish_classroom(b_furn, x0, x1, y0, y1, z0, board_wall="+X"):
    """Compact high-school classroom suite (teacher desk, whiteboard, 6 student tables & chairs)."""
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    if board_wall == "+X":
        b_furn.sign_on_wall("+X", x0 + 0.14, cy, z0 + 1.65, min(3.4, (y1 - y0) * 0.55), 1.35, "WL_Sign_Board", frame_mat="chrome")
        b_furn.box(x0 + 1.1, x0 + 1.85, cy - 1.1, cy + 1.1, z0 + 0.72, z0 + 0.77, "walnut")
        b_furn.box(x0 + 1.15, x0 + 1.80, cy - 1.05, cy + 1.05, z0 + 0.018, z0 + 0.702, "steel_dark")
    elif board_wall == "-X":
        b_furn.sign_on_wall("-X", x1 - 0.14, cy, z0 + 1.65, min(3.4, (y1 - y0) * 0.55), 1.35, "WL_Sign_Board", frame_mat="chrome")
        b_furn.box(x1 - 1.85, x1 - 1.1, cy - 1.1, cy + 1.1, z0 + 0.72, z0 + 0.77, "walnut")
        b_furn.box(x1 - 1.80, x1 - 1.15, cy - 1.05, cy + 1.05, z0 + 0.018, z0 + 0.702, "steel_dark")
    else:
        b_furn.sign_on_wall("-Y", cx, y1 - 0.14, z0 + 1.65, min(3.4, (x1 - x0) * 0.55), 1.35, "WL_Sign_Board", frame_mat="chrome")
    # 2x3 collaborative classroom desks
    xs = [x0 + (x1 - x0) * f for f in (0.34, 0.58, 0.80)]
    ys = [y0 + (y1 - y0) * f for f in (0.32, 0.68)]
    for rx in xs:
        for ry in ys:
            b_furn.box(rx - 0.72, rx + 0.72, ry - 0.42, ry + 0.42, z0 + 0.72, z0 + 0.76, "oak_light")
            for dx in (-0.60, 0.60):
                for dy in (-0.32, 0.32):
                    b_furn.cylinder_z(rx + dx, ry + dy, z0 + 0.018, z0 + 0.702, 0.02, "steel_dark", segs=6)
            add_curved_chair(b_furn, rx, ry - 0.72, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="cafe")


def build_nw_and_central_interiors(col, root, b_int, b_ceil, b_furn, b_l2):
    """Populate NW 2-story wing, Central Commons/Guidance & North classrooms (0/0 SAT!).
    All L2 structure & furnishings go cleanly into `b_l2` so L1 cutaway plans (`plan_01`, `plan_02`)
    hide L2 completely without casting overhead dark shadows on L1 rooms!
    """
    z0 = Z_L1_TOP
    z2 = Z_L2_TOP

    # -----------------------------------------------------------------------
    # 1. FLOOR FINISHES & CEILINGS (STRICTLY NON-OVERLAPPING W/ EAST & WEST!)
    # -----------------------------------------------------------------------
    # NW West Wing L1 (strictly disjoint floor zones -> 0/0 SAT!)
    b_int.box(92.5, 114.6, 978.4, 1005.4, 0.09, z0, "carpet")          # West Classrooms 1-3 (L1)
    b_int.box(88.6, 114.6, 1005.8, 1020.8, 0.09, z0, "terrazzo")       # Band & Orchestra Rehearsal Suite
    b_int.box(115.0, 117.4, 1015.0, 1020.8, 0.09, z0, "terrazzo")      # Band Room East Alcove
    b_int.box(115.0, 128.0, 978.4, 1014.6, 0.09, z0, "terrazzo")       # Commercial Culinary Kitchen
    b_int.box(128.4, 137.8, 978.4, 1002.8, 0.09, z0, "terrazzo")       # West-Central Connector Corridor
    # Central Core L1 (X=138.4..161.8, Y=986.8..1025.0 — North of tightened ADA Restroom!)
    b_int.box(138.4, 161.8, 986.8, 1002.6, 0.09, z0, "carpet")         # Student Commons & Guidance Suite
    b_int.box(128.6, 161.8, 1003.2, 1025.0, 0.09, z0, "terrazzo")      # North Academic Classrooms & Corridor

    # L1 Ceilings across NW & Central suites (strictly disjoint -> 0/0 SAT!)
    b_ceil.box(92.5, 114.6, 978.4, 1005.4, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(88.6, 114.6, 1005.8, 1020.8, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(115.0, 117.4, 1015.0, 1020.8, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(115.0, 137.8, 978.4, 1002.8, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(115.0, 128.2, 1003.2, 1014.6, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(138.4, 161.8, 986.8, 1002.6, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    b_ceil.box(128.6, 161.8, 1003.2, 1025.0, Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")

    # -----------------------------------------------------------------------
    # 2. SEAMLESS L1 PARTITIONS (Band Room, 3 West Classrooms, Kitchen, Guidance)
    # -----------------------------------------------------------------------
    # Corridor spine separating West classrooms from Kitchen/Central (dividers strictly on West brick piers!)
    build_seamless_partition(b_int, "X", 114.8, 978.4, 1005.4, doors=[(982.5, 984.2, "door"), (992.5, 994.2, "door"), (1001.0, 1002.8, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 986.8, 92.6, 114.6, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 998.4, 92.6, 114.6, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 1005.6, 88.8, 117.2, doors=[(111.0, 113.5, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    # Commercial Kitchen / Prep enclosure & North Corridor partitions
    build_seamless_partition(b_int, "X", 128.2, 978.4, 1014.8, doors=[(989.0, 992.0, "open"), (1004.0, 1007.0, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 996.0, 115.0, 128.0, z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    # Central Student Commons / Guidance Suite & North Classrooms (clean T-junctions -> ZERO crossing SAT!)
    build_seamless_partition(b_int, "Y", 1003.0, 128.6, 149.6, doors=[(143.0, 146.0, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "Y", 1003.0, 150.0, 161.8, doors=[(154.0, 157.0, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    build_seamless_partition(b_int, "X", 149.8, 986.8, 1025.0, doors=[(993.0, 995.5, "door"), (1012.0, 1014.5, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)
    # East wall of NW classrooms against Central Restroom/Commons (X=138.0, Y=986.8..1002.6)
    build_seamless_partition(b_int, "X", 138.0, 986.8, 1002.6, doors=[(992.0, 994.8, "open")], z0=z0 + 0.018, z1=Z_L1_CEIL - 0.018)

    # -----------------------------------------------------------------------
    # 3. ROOM FURNISHINGS (BAND ROOM, WEST CLASSROOMS, KITCHEN, GUIDANCE!)
    # -----------------------------------------------------------------------
    # Band & Orchestra Rehearsal Room (X=88.6..117.2, Y=1005.8..1020.8)
    for r in range(3):
        ry0 = 1014.0 + r * 1.95
        rz = z0 + (r + 1) * 0.24
        b_furn.box(92.0, 113.0, ry0, ry0 + 1.80, z0 + 0.018, rz, "oak_light")
        for mx in (95.0, 99.0, 103.0, 107.0, 111.0):
            add_curved_chair(b_furn, mx, ry0 + 1.15, rz + 0.010, yaw=math.pi, mat_seat="steel_dark", style="cafe")
            # Music stand
            b_furn.cylinder_z(mx, ry0 + 0.45, rz + 0.018, rz + 1.05, 0.014, "steel_dark", segs=6)
            b_furn.box(mx - 0.24, mx + 0.24, ry0 + 0.40, ry0 + 0.46, rz + 1.06, rz + 1.36, "steel_dark")
    # Conductor podium & upright rehearsal piano
    b_furn.box(101.2, 103.8, 1008.2, 1010.2, z0 + 0.018, z0 + 0.28, "walnut")
    b_furn.box(91.0, 93.2, 1008.0, 1009.4, z0 + 0.018, z0 + 1.25, "walnut")
    add_area_light(col, root, "L_Band_1", 98.0, 1013.5, Z_L1_CEIL - 0.20, 3.0, 4.0, 260.0)
    add_area_light(col, root, "L_Band_2", 108.0, 1013.5, Z_L1_CEIL - 0.20, 3.0, 4.0, 260.0)

    # 3 West Academic Classrooms (L1) directly behind West windows (boards on East corridor wall!)
    _furnish_classroom(b_furn, 93.0, 114.2, 978.8, 986.4, z0, "-X")
    _furnish_classroom(b_furn, 93.0, 114.2, 987.2, 998.0, z0, "-X")
    _furnish_classroom(b_furn, 93.0, 114.2, 998.8, 1005.2, z0, "-X")
    for cy_w in (982.5, 992.5, 1002.0):
        add_area_light(col, root, f"L_WestCls_{int(cy_w)}", 103.5, cy_w, Z_L1_CEIL - 0.20, 3.0, 4.0, 260.0)

    # Commercial Kitchen Stainless Prep Islands & Coolers (X=115.2..127.8, Y=978.8..995.6)
    for ky in (982.5, 987.5, 992.5):
        b_furn.box(117.2, 125.6, ky - 0.65, ky + 0.65, z0 + 0.84, z0 + 0.90, "chrome")
        for kx_l in (117.6, 121.4, 125.2):
            for ky_l in (-0.52, 0.52):
                b_furn.cylinder_z(kx_l, ky + ky_l, z0 + 0.018, z0 + 0.822, 0.025, "chrome", segs=6)
    b_furn.box(115.4, 116.6, 980.0, 994.0, z0 + 0.018, z0 + 2.25, "galv")  # Walk-in stainless coolers
    add_area_light(col, root, "L_Kitchen_1", 121.5, 987.5, Z_L1_CEIL - 0.20, 3.0, 5.0, 260.0)

    # Central Student Commons & Guidance Suite (X=138.6..161.6, Y=987.0..1002.6)
    for tx in (142.2, 146.8, 153.5, 158.2):
        for ty in (991.0, 998.0):
            b_furn.box(tx - 1.0, tx + 1.0, ty - 0.60, ty + 0.60, z0 + 0.72, z0 + 0.77, "oak_light")
            b_furn.cylinder_z(tx - 0.75, ty, z0 + 0.018, z0 + 0.702, 0.03, "steel_dark", segs=6)
            b_furn.cylinder_z(tx + 0.75, ty, z0 + 0.018, z0 + 0.702, 0.03, "steel_dark", segs=6)
            add_curved_chair(b_furn, tx - 0.45, ty - 0.92, z0 + 0.010, yaw=0.0, mat_seat="fabric_navy", style="cafe")
            add_curved_chair(b_furn, tx + 0.45, ty + 0.92, z0 + 0.010, yaw=math.pi, mat_seat="fabric_navy", style="cafe")
    add_troffer(b_ceil, col, root, "L_Commons_1", 144.0, 994.5, Z_L1_CEIL, 0.65, 1.30, 220.0)
    add_troffer(b_ceil, col, root, "L_Commons_2", 156.0, 994.5, Z_L1_CEIL, 0.65, 1.30, 220.0)

    # North Academic Classrooms (X=129.0..161.6, Y=1003.4..1024.8) + South Collab Classroom (X=162.4..185.2, Y=978.4..1002.6)
    _furnish_classroom(b_furn, 129.2, 149.4, 1003.6, 1024.4, z0, "+X")
    _furnish_classroom(b_furn, 150.2, 161.6, 1003.6, 1024.4, z0, "-Y")
    _furnish_classroom(b_furn, 163.0, 184.6, 979.0, 1002.0, z0, "+X")
    add_area_light(col, root, "L_NorthCls_1", 139.0, 1014.0, Z_L1_CEIL - 0.20, 3.5, 5.0, 260.0)
    add_area_light(col, root, "L_NorthCls_2", 156.0, 1014.0, Z_L1_CEIL - 0.20, 3.0, 5.0, 260.0)
    add_area_light(col, root, "L_SouthCollab", 173.8, 990.5, Z_L1_CEIL - 0.20, 4.0, 5.0, 280.0)

    # -----------------------------------------------------------------------
    # 4. L2 WEST & NORTH ACADEMIC CLASSROOMS (STRICTLY IN `b_l2` -> ZERO L1 PLAN SHADOWS!)
    # -----------------------------------------------------------------------
    b_l2.box(92.6, 134.2, 977.8, 1014.8, 3.710, 3.735, "carpet")
    b_l2.box(135.2, 209.4, 1003.4, 1025.0, 3.710, 3.735, "carpet")
    b_l2.box(135.2, 221.0, 976.8, 1002.6, 3.710, 3.735, "terrazzo")
    build_seamless_partition(b_l2, "X", 114.8, 978.0, 1014.6, doors=[(983.0, 984.6, "door"), (993.0, 994.6, "door"), (1003.0, 1004.6, "door")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "Y", 986.8, 92.8, 114.6, z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "Y", 998.4, 92.8, 114.6, z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "Y", 1003.0, 135.4, 161.8, doors=[(150.0, 153.0, "open")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "Y", 1003.0, 162.2, 187.8, doors=[(174.0, 177.0, "open")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "Y", 1003.0, 188.2, 209.2, doors=[(196.0, 199.0, "open")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "X", 162.0, 977.0, 1024.8, doors=[(990.0, 992.5, "open"), (1012.0, 1014.5, "open")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    build_seamless_partition(b_l2, "X", 188.0, 977.0, 1024.8, doors=[(990.0, 992.5, "open"), (1012.0, 1014.5, "open")], z0=3.755, z1=Z_L2_CEIL - 0.02)
    _furnish_classroom(b_l2, 93.2, 114.2, 978.4, 986.4, 3.745, "-X")
    _furnish_classroom(b_l2, 93.2, 114.2, 987.2, 998.0, 3.745, "-X")
    _furnish_classroom(b_l2, 93.2, 114.2, 998.8, 1014.2, 3.745, "-X")
    _furnish_classroom(b_l2, 136.0, 161.4, 1003.6, 1024.4, 3.745, "-Y")
    _furnish_classroom(b_l2, 162.6, 187.4, 1003.6, 1024.4, 3.745, "-Y")
    _furnish_classroom(b_l2, 188.6, 209.0, 1003.6, 1024.4, 3.745, "-Y")
    _furnish_classroom(b_l2, 188.6, 220.4, 977.4, 1002.2, 3.745, "+X")
