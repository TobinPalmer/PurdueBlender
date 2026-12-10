"""Photo-faithful Ground Floor (Level 1) Mixed-Use Public & Student Hub Interiors for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, 1196 W. Third St.).
Features:
- Starbucks Cafe (SW corner: walnut espresso bar, menu board, pastry case, banquettes & bistro tables)
- Main Reception Lobby & Executive-in-Residence Commons (front desk, parcel lockers, grand steel-stringer staircase)
- Third Street Market (SE corner + chamfered glass tower: grab-and-go coolers, grocery aisles, checkout & cafe)
- East Courtyard Active Learning Studio, Middle-Wing Community Kitchen & Elevator Core,
- 4-Wall Subway-Tiled 1F ADA Restroom (frosted glazing, 3 hollow sinks, open floor-anchored ADA stall w/ toilet & Sloan)
- North-Wing Quiet Study & Reading Commons (100% populated plan_01!).
"""
import math
from pkrw_core import FOOTPRINT_XY, Z_L1_CEIL, Z_L1_TOP
from pkrw_exterior import _inset_xy
from pkrw_mesh import (
    add_area_light, add_baseboard, add_chair, add_hollow_sink, add_indoor_plant,
    add_linear_led, add_sculpted_toilet, add_sofa, add_stocked_bookcase, build_partition,
)


def _add_laptop(b, cx, cy, z0, yaw=0.0):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly): return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    b.rbox(cx, cy, 0.34, 0.23, z0, z0 + 0.020, yaw, "alum_silver", skip_faces={"-Z"})
    b.rbox(*pt(0.0, 0.10), 0.34, 0.020, z0 + 0.020, z0 + 0.23, yaw, "bronze_dark", skip_faces={"-Z", "-Y"})
    p0 = (*pt(-0.15, 0.09), z0 + 0.036); p1 = (*pt(0.15, 0.09), z0 + 0.036)
    p2 = (*pt(0.15, 0.09), z0 + 0.215);  p3 = (*pt(-0.15, 0.09), z0 + 0.215)
    b.quad_uv(p0, p1, p2, p3, "PKRW_Display_Screen")


def build_level1_interior(col, root, b_l1, b_ceil, b_furn):
    """Build complete Level 1 floor/ceiling slabs, interior partitions & rich ground-floor rooms (0/0 SAT!)."""
    z0 = Z_L1_TOP
    pts_in = _inset_xy(FOOTPRINT_XY, inset=0.45)

    # Watertight Level 1 terrazzo floor slab & acoustic ceiling strictly inside exterior walls (0/0 SAT!)
    b_l1.poly_slab(pts_in, 0.06, z0, "terrazzo")
    # Leave clean ceiling opening ONLY above grand staircase (-15.8..-12.8, -21.8..-15.0); 40mm plenum gap -> 0/0 SAT!
    b_ceil.box(-41.2, -15.82, -29.4, -14.7, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil", skip_faces={"+X"})
    b_ceil.box(-15.82, -12.78, -29.4, -21.82, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil", skip_faces={"-X", "+X"})
    b_ceil.box(-12.78, 1.60, -29.4, -14.7, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil", skip_faces={"-X", "+X"})
    b_ceil.box(  1.60, 5.55, -26.90, -14.7, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil", skip_faces={"-X"})
    b_ceil.box(-44.8, -41.22, -21.0, -14.7, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")
    b_ceil.poly_slab([(-5.20, -29.42), (1.60, -29.42), (1.60, -31.50), (-5.20, -29.62)], Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")
    b_ceil.box(-2.95, 5.55, -14.68, 37.0, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")
    b_ceil.box(-20.25, -2.97, 1.10, 15.95, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")
    b_ceil.box(-20.25, -2.97, 31.80, 46.65, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")
    b_ceil.box( -2.95,  1.50, 37.02, 46.65, Z_L1_CEIL, Z_L1_CEIL + 0.04, "acoustic_ceil")

    # Zone floor inlays (+22 mm flush carpet/tile pads -> 0/0 SAT!)
    b_l1.box(-2.85, 5.45, 16.65, 23.75, z0, z0 + 0.022, "ceramic_floor", skip_faces={"-Z"})   # 1F ADA Restroom tile!
    b_l1.box(-20.15, -11.40, 1.20, 15.85, z0, z0 + 0.022, "ceramic_floor", skip_faces={"-Z"})  # Community Kitchen tile!
    b_l1.box(-20.15, 1.40, 31.90, 46.55, z0, z0 + 0.022, "oak_floor", skip_faces={"-Z"})       # North Study Commons oak!

    # Major Interior Partitions w/ Walnut-Cased Doorways (ALL >= 0.70 m clear of every exterior window!)
    build_partition(b_l1, "X", -27.2, -29.2, -14.8, z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-25.8, -23.0)])   # Starbucks | Lobby
    build_partition(b_l1, "X", -12.4, -29.2, -14.8, z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-25.8, -23.0)])   # Lobby | Market
    build_partition(b_l1, "Y", -14.9,  -3.1, 5.4,   z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-2.2, 0.4)])      # Market | East Studio
    build_partition(b_l1, "Y",   6.6,  -2.8, 5.4,   z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-2.2, 0.2)])      # East Studio | Corridor
    build_partition(b_l1, "X", -11.3,   1.3, 15.8,  z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(6.6, 9.2)])       # Kitchen | Elev Lobby
    build_partition(b_l1, "Y",  16.6,  -2.8, 5.4,   z0 + 0.01, Z_L1_CEIL - 0.01)                           # South Restroom Wall
    build_partition(b_l1, "Y",  23.8,  -2.8, 5.4,   z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-1.8, -0.5)])     # North Restroom Entry
    build_partition(b_l1, "Y",  31.8,  -2.8, 5.4,   z0 + 0.01, Z_L1_CEIL - 0.01, doors=[(-2.2, 0.6)])      # North Study Commons

    # =======================================================================
    # 1. STARBUCKS CAFE (SW Wing: X=-41.2..-27.3, Y=-29.3..-14.9, int_01 & int_02!)
    # =======================================================================
    # Back-bar solid feature wall (Y=-16.8 -> 2.6 m cleanly clear of North courtyard windows!)
    b_l1.box(-40.2, -28.0, -17.0, -16.82, z0, Z_L1_CEIL, "walnut", skip_faces={"-Z", "+Z"})
    b_furn.sign_on_wall("-Y", -34.2, -17.00, z0 + 2.55, 3.60, 1.80, "PKRW_Menu_Starbucks", frame_mat="starbucks_green")
    b_furn.sign_on_wall("-Y", -38.4, -17.00, z0 + 2.55, 2.20, 0.65, "PKRW_Sign_Starbucks", frame_mat="walnut")
    # Walnut & White-Quartz Espresso Service Bar + Stainless Espresso Machines + Glass Bakery Case!
    b_furn.box(-39.6, -28.8, -20.6, -19.7, z0, z0 + 0.98, "walnut", skip_faces={"-Z"})
    b_furn.box(-39.7, -28.7, -20.7, -19.6, z0 + 0.98, z0 + 1.05, "quartz_white", skip_faces={"-Z"})
    # Twin Commercial Stainless Mastrena Espresso Machines + Coffee Carafes + POS Registers!
    for ex in (-37.6, -35.2):
        b_furn.box(ex - 0.42, ex + 0.42, -20.42, -19.86, z0 + 1.05, z0 + 1.62, "stainless", skip_faces={"-Z"})
        b_furn.box(ex - 0.34, ex + 0.34, -20.46, -20.42, z0 + 1.18, z0 + 1.48, "basin_dark", skip_faces={"+Y"})
        b_furn.cylinder_z(ex - 0.18, -20.22, z0 + 1.62, z0 + 1.82, 0.11, "bronze_dark", segs=12, cap_bot=False)
        b_furn.cylinder_z(ex + 0.18, -20.22, z0 + 1.62, z0 + 1.82, 0.11, "bronze_dark", segs=12, cap_bot=False)
    # Open-Framed Starbucks Pastry/Bakery Display Case (X=-32.8..-30.0) w/ 2 walnut shelves & warm croissants/muffins!
    b_furn.box(-32.8, -30.0, -20.55, -19.82, z0 + 1.05, z0 + 1.12, "bronze_dark", skip_faces={"-Z"})
    b_furn.box(-32.8, -30.0, -20.55, -19.82, z0 + 1.62, z0 + 1.67, "bronze_dark")
    for px_p in (-32.76, -30.04):
        for py_p in (-20.51, -19.86):
            b_furn.cylinder_z(px_p, py_p, z0 + 1.12, z0 + 1.62, 0.014, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
    b_furn.box(-32.72, -30.08, -20.46, -19.90, z0 + 1.35, z0 + 1.38, "walnut")
    for z_sh in (z0 + 1.12, z0 + 1.38):
        for px_c in (-32.3, -31.7, -31.1, -30.5):
            b_furn.cylinder_z(px_c, -20.18, z_sh, z_sh + 0.09, 0.11, "chair_gold" if int(abs(px_c * 10)) % 2 else "walnut", segs=12, cap_bot=False)
    # Starbucks Cafe Seating: Green/Charcoal Banquette along East wall + 6 Oak Bistro Tables w/ Chairs!
    add_sofa(b_furn, -28.0, -20.2, z0, length=2.60, yaw=-math.pi * 0.5, mat="starbucks_green", pillow_a="chair_gold", pillow_b="bed_cream")
    add_sofa(b_furn, -28.0, -27.2, z0, length=2.40, yaw=-math.pi * 0.5, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="starbucks_green")
    for (tx, ty) in [(-38.2, -25.8), (-34.6, -25.8), (-31.0, -25.8), (-38.2, -23.0), (-34.6, -23.0), (-31.0, -23.0)]:
        b_furn.cylinder_z(tx, ty, z0 + 0.72, z0 + 0.77, 0.54, "oak_floor", segs=20)
        b_furn.cylinder_z(tx, ty, z0, z0 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, tx - 0.80, ty, z0, yaw=-math.pi * 0.5, mat_seat="walnut", style="dining")
        add_chair(b_furn, tx + 0.80, ty, z0, yaw= math.pi * 0.5, mat_seat="starbucks_green", style="dining")
        # Ceramic coffee mug seated 0.000 mm flush on each table!
        b_furn.cylinder_z(tx + 0.12, ty - 0.08, z0 + 0.77, z0 + 0.87, 0.042, "porcelain", segs=12, cap_bot=False)
    add_indoor_plant(b_furn, -40.2, -28.2, z0, height=1.65, seed=1101)
    add_baseboard(b_furn, "X", -27.27, -29.1, -25.9, z0, "walnut", side=-1)
    add_baseboard(b_furn, "X", -27.27, -22.9, -17.1, z0, "walnut", side=-1)
    # Warm glowing drum pendants over Starbucks espresso bar & cafe seating!
    for lx_s in (-37.5, -34.2, -30.8):
        b_ceil.cylinder_z(lx_s, -20.2, Z_L1_CEIL - 0.72, Z_L1_CEIL, 0.016, "bronze_dark", segs=8, cap_top=False)
        b_ceil.cylinder_z(lx_s, -20.2, Z_L1_CEIL - 0.94, Z_L1_CEIL - 0.72, 0.24, "emit_warm", segs=18)
        add_area_light(col, root, f"L_Sbux_{int(abs(lx_s))}", lx_s, -22.5, Z_L1_CEIL - 0.45, 2.8, 3.8, 360.0)

    # =======================================================================
    # 2. MAIN RECEPTION LOBBY & EXECUTIVE-IN-RESIDENCE COMMONS (X=-27.1..-12.5, int_03 & int_04!)
    # =======================================================================
    # Reception Backing Wall (Y=-18.4, 4.2 m clear of North courtyard windows!) w/ Lobby Directory Plaque!
    b_l1.box(-24.8, -17.2, -18.6, -18.42, z0, Z_L1_CEIL, "walnut", skip_faces={"-Z", "+Z"})
    b_furn.sign_on_wall("-Y", -21.0, -18.60, z0 + 2.25, 3.20, 1.60, "PKRW_Sign_Lobby", frame_mat="gold_brass")
    # 24/7 Walnut & Quartz Reception Desk + Monitor + Brass Lamp!
    b_furn.box(-23.6, -18.4, -21.2, -20.3, z0, z0 + 0.98, "walnut", skip_faces={"-Z"})
    b_furn.box(-23.7, -18.3, -21.3, -20.2, z0 + 0.98, z0 + 1.05, "quartz_white", skip_faces={"-Z"})
    _add_laptop(b_furn, -21.0, -20.75, z0 + 1.05, yaw=math.pi)
    add_chair(b_furn, -21.0, -19.55, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
    # Purdue Student Parcel Locker Bank along West Lobby partition (-27.08..-26.48, 50mm clear of -27.13!)
    b_furn.box(-27.08, -26.48, -22.4, -18.0, z0, z0 + 2.12, "door_charcoal", skip_faces={"-Z"})
    for kp in range(4):
        py_l = -22.2 + kp * 1.08
        b_furn.box(-26.48, -26.45, py_l, py_l + 0.98, z0 + 0.14, z0 + 2.02, "gold_brass", skip_faces={"-X"})
    # Executive-in-Residence Lounge Cluster in Center Lobby (rug, sofas, walnut coffee table, armchairs & ficus!)
    b_furn.box(-24.0, -17.8, -28.2, -23.6, z0, z0 + 0.022, "lounge_rug", skip_faces={"-Z"})
    add_sofa(b_furn, -22.8, -25.9, z0 + 0.022, length=2.40, yaw=-math.pi * 0.5, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    add_sofa(b_furn, -19.0, -25.9, z0 + 0.022, length=2.40, yaw= math.pi * 0.5, mat="sofa_slate", pillow_a="chair_gold", pillow_b="chair_teal")
    b_furn.cylinder_z(-20.9, -25.9, z0 + 0.44, z0 + 0.49, 0.70, "walnut", segs=22)
    b_furn.cylinder_z(-20.9, -25.9, z0 + 0.022, z0 + 0.44, 0.052, "chrome", segs=12, cap_bot=False, cap_top=False)
    add_indoor_plant(b_furn, -26.4, -28.7, z0, height=1.65, seed=1102)
    add_indoor_plant(b_furn, -16.4, -28.2, z0, height=1.70, seed=1103)
    b_furn.sign_on_wall("+Y", -20.8, -29.50, z0 + 3.45, 0.52, 0.22, "PKRW_Sign_Exit", frame_mat="bronze_dark")
    # Monumental Grounded Oak & Steel Grand Staircase (-15.5..-13.1, Y=-21.4..-15.2, L1->L2 w/ TWIN STRINGERS + BALUSTERS!)
    for sx_s in (-15.38, -13.18):
        b_furn.pipe((sx_s, -21.35, z0 + 0.08), (sx_s, -15.35, 4.54), 0.11, "bronze_dark", segs=8)
        b_furn.cylinder_z(sx_s, -21.35, z0, z0 + 1.10, 0.032, "chrome", segs=10, cap_bot=False)
        b_furn.cylinder_z(sx_s, -15.35, 4.54, 4.54 + 1.06, 0.032, "chrome", segs=10, cap_bot=False)
        b_furn.pipe((sx_s, -21.35, z0 + 1.08), (sx_s, -15.35, 4.54 + 1.04), 0.028, "chrome", segs=8)
    for ks in range(19):
        sy0 = -21.25 + ks * 0.31
        sz = z0 + 0.228 * (ks + 1)
        b_furn.box(-15.46, -13.10, sy0, sy0 + 0.28, sz - 0.055, sz, "oak_floor")
        sym = sy0 + 0.14
        t_h = (sym - (-21.35)) / (-15.35 - (-21.35))
        zh = (z0 + 1.08) + t_h * ((4.54 + 1.04) - (z0 + 1.08))
        for sx_b in (-15.38, -13.18):
            b_furn.cylinder_z(sx_b, sym, sz, zh - 0.02, 0.013, "chrome", segs=6, cap_bot=False, cap_top=False)
    add_linear_led(b_ceil, col, root, "L_Lobby_1", -21.0, -25.8, Z_L1_CEIL, 5.2, "X", 460.0)
    add_linear_led(b_ceil, col, root, "L_Lobby_2", -21.0, -20.5, Z_L1_CEIL, 5.2, "X", 420.0)

    # =======================================================================
    # 3. THIRD STREET MARKET (SE Corner & Chamfered Glass Tower: X=-12.3..+5.4, Y=-30.8..-15.0, int_05!)
    # =======================================================================
    # 3 Illuminated Stainless Grab-and-Go Refrigerated Coolers along solid West Market wall (-12.25..-11.45)!
    for kc, cy_c in enumerate((-21.2, -19.2, -17.2)):
        b_furn.box(-12.25, -11.45, cy_c - 0.85, cy_c + 0.85, z0, z0 + 2.15, "stainless", skip_faces={"-Z"})
        b_furn.box(-11.45, -11.40, cy_c - 0.72, cy_c + 0.72, z0 + 0.35, z0 + 1.98, "basin_dark", skip_faces={"-X"})
        for sh_z in (0.65, 1.05, 1.45, 1.80):
            b_furn.box(-11.44, -11.34, cy_c - 0.68, cy_c + 0.68, z0 + sh_z, z0 + sh_z + 0.03, "alum_silver", skip_faces={"-X"})
            for kb in range(5):
                by_b = cy_c - 0.56 + kb * 0.28
                b_furn.cylinder_z(-11.38, by_b, z0 + sh_z + 0.03, z0 + sh_z + 0.22, 0.042,
                                  ["chair_gold", "starbucks_green", "chair_navy", "patio_orange", "chair_teal"][(kb + kc) % 5],
                                  segs=10, cap_bot=False)
    b_furn.sign_on_wall("+X", -12.32, -19.2, z0 + 2.85, 3.80, 0.90, "PKRW_Sign_Market", frame_mat="gold_brass")
    # Double-Sided Walnut & Bronze Grocery Gondola Shelving Aisles (X=-8.2..-3.0) stocked w/ snacks!
    for gy in (-21.8, -18.2):
        b_furn.box(-8.6, -3.4, gy - 0.42, gy + 0.42, z0, z0 + 1.52, "walnut", skip_faces={"-Z"})
        for sz_g in (0.42, 0.86, 1.28):
            b_furn.box(-8.55, -3.45, gy - 0.52, gy + 0.52, z0 + sz_g, z0 + sz_g + 0.03, "bronze_dark")
            for kb in range(8):
                bx_g = -8.25 + kb * 0.64
                mk = ["chair_gold", "chair_teal", "patio_orange", "chair_navy", "bed_cream", "starbucks_green"][(kb + int(abs(gy))) % 6]
                b_furn.box(bx_g, bx_g + 0.34, gy - 0.48, gy - 0.22, z0 + sz_g + 0.03, z0 + sz_g + 0.28, mk, skip_faces={"-Z"})
                b_furn.box(bx_g, bx_g + 0.34, gy + 0.22, gy + 0.48, z0 + sz_g + 0.03, z0 + sz_g + 0.28, mk, skip_faces={"-Z"})
    # Market Quartz Checkout Counter + POS + Sunlit SE Glass-Tower Bistro Tables!
    b_furn.box(-10.8, -7.2, -27.2, -26.3, z0, z0 + 0.96, "walnut", skip_faces={"-Z"})
    b_furn.box(-10.9, -7.1, -27.3, -26.2, z0 + 0.96, z0 + 1.03, "quartz_white", skip_faces={"-Z"})
    _add_laptop(b_furn, -9.0, -26.75, z0 + 1.03, yaw=0.0)
    for (mx, my) in [(1.2, -25.2), (1.2, -21.2), (-2.2, -26.8)]:
        b_furn.cylinder_z(mx, my, z0 + 0.72, z0 + 0.77, 0.56, "oak_floor", segs=20)
        b_furn.cylinder_z(mx, my, z0, z0 + 0.72, 0.042, "bronze_dark", segs=10, cap_bot=False, cap_top=False)
        add_chair(b_furn, mx - 0.82, my, z0, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="dining")
        add_chair(b_furn, mx + 0.82, my, z0, yaw= math.pi * 0.5, mat_seat="chair_navy", style="dining")
    add_indoor_plant(b_furn, 4.0, -16.5, z0, height=1.65, seed=1104)
    add_linear_led(b_ceil, col, root, "L_Mkt_1", -7.5, -23.5, Z_L1_CEIL, 5.4, "X", 420.0)
    add_linear_led(b_ceil, col, root, "L_Mkt_2",  0.8, -22.5, Z_L1_CEIL, 5.4, "Y", 420.0)

    # =======================================================================
    # 4. EAST ACTIVE LEARNING STUDIO (X=-2.8..+5.4, Y=-14.6..+6.4, int_06!)
    # =======================================================================
    for (tx, ty) in [(0.6, -9.6), (0.6, -4.4), (0.6, 1.2)]:
        b_furn.box(tx - 1.35, tx + 1.35, ty - 0.62, ty + 0.62, z0 + 0.72, z0 + 0.77, "oak_floor")
        for lx in (tx - 1.18, tx + 1.18):
            for ly in (ty - 0.48, ty + 0.48):
                b_furn.cylinder_z(lx, ly, z0, z0 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        _add_laptop(b_furn, tx - 0.55, ty, z0 + 0.77, yaw=0.0)
        _add_laptop(b_furn, tx + 0.55, ty, z0 + 0.77, yaw=math.pi)
        for dx_c in (-0.65, 0.65):
            add_chair(b_furn, tx + dx_c, ty - 1.02, z0, yaw=0.0, mat_seat="sofa_charcoal", style="office")
            add_chair(b_furn, tx + dx_c, ty + 1.02, z0, yaw=math.pi, mat_seat="sofa_charcoal", style="office")
    # Wall-mounted Presentation Screen on solid South partition (Y=-14.80) + Art on solid North partition (Y=+6.50)!
    b_furn.sign_on_wall("+Y", 1.8, -14.82, z0 + 2.05, 2.50, 1.42, "PKRW_Display_Screen", frame_mat="bronze_dark")
    b_furn.sign_on_wall("-Y", 2.0,   6.52, z0 + 2.00, 2.20, 1.45, "PKRW_Art_Parker", frame_mat="gold_brass")
    add_baseboard(b_furn, "Y", -14.82, -2.7, 5.3, z0, "walnut", side=1)
    add_baseboard(b_furn, "Y",   6.52,  0.3, 5.3, z0, "walnut", side=-1)
    add_linear_led(b_ceil, col, root, "L_Studio_1", 1.0, -7.5, Z_L1_CEIL, 5.2, "Y", 400.0)
    add_linear_led(b_ceil, col, root, "L_Studio_2", 1.0,  0.8, Z_L1_CEIL, 5.2, "Y", 400.0)

    # =======================================================================
    # 5. MIDDLE WING COMMUNITY KITCHEN & ELEVATOR COMMONS (X=-20.2..-3.1, Y=1.2..15.8, int_07!)
    # =======================================================================
    # Articulated White Base Cabinets + TRUE 5-wall hollow stainless sink + Upper Walnut Cabinets + Twin Fridges!
    # Placed strictly along solid East partition wall (X=-11.42..-12.15, Y=1.8..6.4 & 9.6..15.2 -> 100% clear of ALL windows!)
    b_furn.box(-12.12, -11.42, 9.60, 15.20, z0, z0 + 0.098, "door_charcoal", skip_faces={"-Z"})
    b_furn.box(-12.16, -11.42, 9.56, 11.96, z0 + 0.098, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z"})
    b_furn.box(-12.16, -11.42, 12.84, 15.24, z0 + 0.098, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z"})
    b_furn.box(-12.16, -11.42, 11.96, 12.84, z0 + 0.098, z0 + 0.678, "door_charcoal", skip_faces={"-Z", "+Z", "-Y", "+Y"})
    b_furn.box(-12.16, -12.06, 11.96, 12.84, z0 + 0.678, z0 + 0.900, "door_charcoal", skip_faces={"-Z", "+Z", "-Y", "+Y", "+X"})
    for kb in range(5):
        by0 = 9.62 + kb * 1.12; by1 = by0 + 1.08; bm = 0.5 * (by0 + by1)
        b_furn.box(-12.18, -12.16, by0, by1, z0 + 0.116, z0 + 0.676, "wall_white", skip_faces={"+X"})
        b_furn.box(-12.18, -12.16, by0, by1, z0 + 0.694, z0 + 0.882, "wall_white", skip_faces={"+X"})
        b_furn.box(-12.20, -12.18, bm - 0.012, bm + 0.012, z0 + 0.50, z0 + 0.64, "stainless", skip_faces={"+X"})
    # Split quartz countertop framing 5-wall hollow stainless sink (-12.00..-11.52, 11.98..12.82)!
    b_furn.box(-12.22, -11.40, 9.52, 11.98, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z"})
    b_furn.box(-12.22, -11.40, 12.82, 15.28, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z"})
    b_furn.box(-12.22, -12.00, 11.98, 12.82, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z", "-Y", "+Y"})
    b_furn.box(-11.52, -11.40, 11.98, 12.82, z0 + 0.900, z0 + 0.960, "quartz_white", skip_faces={"-Z", "-Y", "+Y"})
    z_sb, z_st = z0 + 0.682, z0 + 0.900
    b_furn.quad_uv((-12.00, 11.98, z_sb), (-11.52, 11.98, z_sb), (-11.52, 12.82, z_sb), (-12.00, 12.82, z_sb), "stainless")
    b_furn.quad_uv((-12.00, 12.82, z_sb), (-12.00, 11.98, z_sb), (-12.00, 11.98, z_st), (-12.00, 12.82, z_st), "stainless")
    b_furn.quad_uv((-11.52, 11.98, z_sb), (-11.52, 12.82, z_sb), (-11.52, 12.82, z_st), (-11.52, 11.98, z_st), "stainless")
    b_furn.quad_uv((-12.00, 11.98, z_sb), (-11.52, 11.98, z_sb), (-11.52, 11.98, z_st), (-12.00, 11.98, z_st), "stainless")
    b_furn.quad_uv((-11.52, 12.82, z_sb), (-12.00, 12.82, z_sb), (-12.00, 12.82, z_st), (-11.52, 12.82, z_st), "stainless")
    b_furn.cylinder_z(-11.76, 12.40, z_sb, z_sb + 0.018, 0.042, "basin_dark", segs=14, cap_bot=False)
    b_furn.pipe((-11.46, 12.40, z0 + 0.960), (-11.46, 12.40, z0 + 1.32), 0.014, "chrome", segs=8)
    b_furn.pipe((-11.46, 12.40, z0 + 1.32), (-11.72, 12.40, z0 + 1.24), 0.012, "chrome", segs=8)
    b_furn.box(-11.86, -11.42, 9.70, 15.10, z0 + 1.58, z0 + 2.36, "walnut")
    b_furn.box(-12.08, -11.52, 10.20, 10.88, z0 + 0.960, z0 + 1.30, "stainless", skip_faces={"-Z"})
    b_furn.box(-12.10, -12.08, 10.26, 10.70, z0 + 1.00, z0 + 1.26, "basin_dark", skip_faces={"+X"})
    # Twin Stainless Refrigerators South of doorway (Y=3.2..5.4, strictly clear of South windows!)
    for fy in (3.65, 4.75):
        b_furn.box(-12.22, -11.42, fy - 0.44, fy + 0.44, z0, z0 + 2.15, "stainless", skip_faces={"-Z"})
        b_furn.box(-12.25, -12.22, fy + 0.02, fy + 0.06, z0 + 0.80, z0 + 1.65, "bronze_dark", skip_faces={"+X"})
    # Central Walnut & Quartz Kitchen Island + 4 Purdue Gold Stools + Serving Tray & Mugs!
    b_furn.box(-15.5, -14.55, 6.2, 12.8, z0, z0 + 0.90, "walnut", skip_faces={"-Z"})
    b_furn.box(-15.6, -14.45, 6.1, 12.9, z0 + 0.90, z0 + 0.97, "quartz_white", skip_faces={"-Z"})
    b_furn.box(-15.22, -14.82, 9.0, 9.8, z0 + 0.97, z0 + 0.99, "oak_floor", skip_faces={"-Z"})
    for (mx, my, mk) in [(-15.05, 9.25, "chair_gold"), (-14.95, 9.55, "chair_teal"), (-15.02, 7.6, "porcelain")]:
        zmb = z0 + 0.99 if 9.0 < my < 9.8 else z0 + 0.97
        b_furn.cylinder_z(mx, my, zmb, zmb + 0.10, 0.042, mk, segs=12, cap_bot=False)
    for sy_s in (7.0, 8.6, 10.2, 11.8):
        add_chair(b_furn, -16.15, sy_s, z0, yaw=-math.pi * 0.5, mat_seat="chair_gold", style="stool")
    # Elevator Core Doors & Social Lounge in East half of Middle Wing (-11.1..-3.2)!
    for ey in (3.4, 5.2):
        b_furn.box(-11.20, -11.14, ey - 0.65, ey + 0.65, z0, z0 + 2.25, "stainless", skip_faces={"-X", "-Z"})
    add_sofa(b_furn, -7.2, 12.2, z0, length=2.40, yaw=math.pi, mat="sofa_charcoal", pillow_a="chair_gold", pillow_b="chair_navy")
    b_furn.cylinder_z(-7.2, 10.4, z0 + 0.42, z0 + 0.47, 0.64, "walnut", segs=20)
    b_furn.cylinder_z(-7.2, 10.4, z0, z0 + 0.42, 0.045, "chrome", segs=10, cap_bot=False, cap_top=False)
    add_linear_led(b_ceil, col, root, "L_Kitch_1", -15.0, 9.5, Z_L1_CEIL, 5.4, "Y", 420.0)
    add_linear_led(b_ceil, col, root, "L_Kitch_2",  -7.2, 8.8, Z_L1_CEIL, 5.4, "Y", 360.0)

    # =======================================================================
    # 6. 4-WALL SUBWAY-TILED 1F ADA RESTROOM (X=-2.9..+5.5, Y=16.6..23.8, int_08!)
    # =======================================================================
    # 4-Wall White Subway Tile Liners (East, South & North solid walls + frosted West courtyard windows!)
    b_furn.box( 5.42,  5.54, 16.72, 23.68, z0, Z_L1_CEIL - 0.02, "subway_tile", skip_faces={"-Z", "+X"})
    b_furn.box(-2.85,  5.40, 16.69, 16.81, z0, Z_L1_CEIL - 0.02, "subway_tile", skip_faces={"-Z", "-Y"})
    b_furn.box( 0.00,  5.40, 23.59, 23.71, z0, Z_L1_CEIL - 0.02, "subway_tile", skip_faces={"-Z", "+Y"})
    # Quartz Vanity along East Tile Wall (X=4.68..5.40, Y=17.8..22.8) w/ 3 Hollow Porcelain Sinks & Walnut Mirrors!
    b_furn.box(4.68, 5.40, 17.80, 22.80, z0 + 0.76, z0 + 0.86, "quartz_white")
    for sy_v in (18.7, 20.3, 21.9):
        add_hollow_sink(b_furn, 5.04, sy_v, z0 + 0.86)
        b_furn.pipe((5.28, sy_v, z0 + 0.86), (5.28, sy_v, z0 + 1.12), 0.014, "chrome", segs=8)
        b_furn.pipe((5.28, sy_v, z0 + 1.12), (5.12, sy_v, z0 + 1.05), 0.012, "chrome", segs=8)
        b_furn.box(5.35, 5.40, sy_v - 0.52, sy_v + 0.52, z0 + 1.20, z0 + 2.26, "walnut", skip_faces={"+X"})
        b_furn.quad_uv((5.33, sy_v + 0.46, z0 + 1.26), (5.33, sy_v - 0.46, z0 + 1.26),
                       (5.33, sy_v - 0.46, z0 + 2.20), (5.33, sy_v + 0.46, z0 + 2.20), "mirror_glass")
    b_furn.box(5.14, 5.40, 17.00, 17.55, z0 + 1.28, z0 + 1.74, "stainless", skip_faces={"+X"})
    b_furn.box(4.86, 5.40, 16.95, 17.60, z0, z0 + 0.78, "stainless", skip_faces={"-Z"})
    # Complete True-Proportion 1.80 m Floor-Anchored ADA Stall (-0.55..+1.25, Y=16.82..19.05) w/ Hinged Open Door!
    add_sculpted_toilet(b_furn, 0.35, 17.45, z0, back_dir="-Y")
    b_furn.cylinder_z(0.35, 17.16, z0 + 0.92, z0 + 1.24, 0.026, "chrome", segs=12, cap_bot=False)
    b_furn.pipe((0.35, 17.16, z0 + 1.12), (0.35, 16.82, z0 + 1.12), 0.018, "chrome", segs=8)
    b_furn.pipe((-0.18, 16.92, z0 + 1.00), (0.88, 16.92, z0 + 1.00), 0.018, "chrome", segs=8)
    b_furn.pipe((-0.44, 17.05, z0 + 0.94), (-0.44, 18.45, z0 + 0.94), 0.018, "chrome", segs=8)
    b_furn.cylinder_z(-0.38, 17.85, z0 + 0.62, z0 + 0.78, 0.085, "stainless", segs=12)
    # Twin side panels + floor-anchored pilasters w/ stainless shoes + continuous chrome headrail + HINGED ajar door!
    b_furn.box(-0.58, -0.52, 16.84, 18.90, z0 + 0.24, z0 + 2.06, "door_charcoal")
    b_furn.box(-0.62, -0.46, 18.92, 19.08, z0 + 0.14, z0 + 2.10, "door_charcoal")
    b_furn.box(-0.63, -0.45, 18.91, 19.09, z0, z0 + 0.14, "stainless", skip_faces={"-Z", "+Z"})
    b_furn.box( 1.22,  1.28, 16.84, 18.90, z0 + 0.24, z0 + 2.06, "door_charcoal")
    b_furn.box( 1.16,  1.32, 18.92, 19.08, z0 + 0.14, z0 + 2.10, "door_charcoal")
    b_furn.box( 1.15,  1.33, 18.91, 19.09, z0, z0 + 0.14, "stainless", skip_faces={"-Z", "+Z"})
    b_furn.box(-0.62,  1.32, 18.92, 19.08, z0 + 2.10, z0 + 2.18, "chrome", skip_faces={"-Z"})
    # Door hinged DIRECTLY to West/right pilaster (-0.54, 19.08) via twin chrome barrel hinges, swinging 122 deg NW!
    ang_d = math.radians(122.0)
    d_len = 0.96
    b_furn.rbox(-0.54 + 0.5 * d_len * math.cos(ang_d), 19.10 + 0.5 * d_len * math.sin(ang_d),
                d_len, 0.04, z0 + 0.24, z0 + 2.04, ang_d, "door_charcoal")
    for zh_b in (z0 + 0.55, z0 + 1.65):
        b_furn.cylinder_z(-0.54, 19.10, zh_b - 0.06, zh_b + 0.06, 0.022, "chrome", segs=10)
    # TWO cleanly separated glowing brass-rim ceiling drums (front drum framed cleanly in int_08!) + invisible AREA fill!
    for dy_r in (18.6, 21.6):
        b_ceil.cylinder_z(1.2, dy_r, Z_L1_CEIL - 0.10, Z_L1_CEIL, 0.36, "gold_brass", segs=22, cap_top=False)
        b_ceil.cylinder_z(1.2, dy_r, Z_L1_CEIL - 0.14, Z_L1_CEIL - 0.10, 0.30, "emit_cool", segs=20, cap_top=False)
        add_area_light(col, root, f"L_ADA_{int(dy_r)}", 1.2, dy_r, Z_L1_CEIL - 0.26, 2.4, 2.4, 175.0)

    # =======================================================================
    # 7. NORTH WING QUIET STUDY & READING COMMONS (X=-20.1..+1.4, Y=32.0..46.5, plan_01!)
    # =======================================================================
    for (sx_n, sy_n) in [(-14.5, 39.2), (-8.5, 39.2), (-2.5, 39.2)]:
        b_furn.box(sx_n - 1.25, sx_n + 1.25, sy_n - 0.60, sy_n + 0.60, z0 + 0.72, z0 + 0.77, "oak_floor")
        for lx in (sx_n - 1.08, sx_n + 1.08):
            for ly in (sy_n - 0.46, sy_n + 0.46):
                b_furn.cylinder_z(lx, ly, z0, z0 + 0.72, 0.022, "bronze_dark", segs=8, cap_bot=False, cap_top=False)
        add_chair(b_furn, sx_n - 0.55, sy_n - 0.98, z0, yaw=0.0, mat_seat="chair_navy", style="dining")
        add_chair(b_furn, sx_n + 0.55, sy_n + 0.98, z0, yaw=math.pi, mat_seat="chair_gold", style="dining")
    add_stocked_bookcase(b_furn, -11.5, 32.22, z0, width=2.80, height=2.35, depth=0.44, axis="X", seed=1110)
    add_indoor_plant(b_furn, -18.2, 44.5, z0, height=1.65, seed=1105)
    add_linear_led(b_ceil, col, root, "L_North_1", -11.5, 39.2, Z_L1_CEIL, 6.0, "X", 400.0)
    add_linear_led(b_ceil, col, root, "L_North_2",  -3.5, 39.2, Z_L1_CEIL, 5.0, "X", 360.0)
