"""Walkable museum-grade Level 1 Community Hub & Data Mine Podium for South Hall (Rank 191)."""
import math
from sh_core import H_L1, MeshGroup, sw_xy
from sh_fixtures import (
    add_billiards_table, add_club_chair, add_curved_swivel_chair, add_front_load_washer,
    add_glass_storefront_wall, add_modular_sofa, add_open_laptop, add_partition,
    add_ping_pong_table, add_potted_plant, add_recessed_vanity, add_sculpted_toilet,
    add_wall_screen,
)


def _add_cafe_table(mg, cx, cy, z0, r=0.45, chair_mat="fabric_sage"):
    mg.cyl(cx, cy, z0 + 0.01, z0 + 0.04, 0.24, "black_metal", segs=12)
    mg.cyl(cx, cy, z0 + 0.04, z0 + 0.72, 0.032, "black_metal", segs=10)
    mg.cyl(cx, cy, z0 + 0.72, z0 + 0.755, r, "oak", segs=18)
    add_club_chair(mg, cx - r - 0.36, cy, z0, 0.0, mat_key=chair_mat)
    add_club_chair(mg, cx + r + 0.36, cy, z0, math.pi, mat_key=chair_mat)


def _add_collab_pod(mg, cx, cy, z0, rz=0.0, laptops=True):
    """Data Mine 4-student collaborative worktable with curved swivel chairs & open laptops."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx, cy, z0 + 0.74, 1.84, 0.96, 0.04, "oak", rz=rz)
    for sx in (-0.80, 0.80):
        for sy in (-0.38, 0.38):
            mg.cyl(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.01, z0 + 0.72, 0.025, "black_metal", segs=8)
    for sx in (-0.46, 0.46):
        # North & South side students
        for side, ang in ((-1, rz + math.pi * 0.5), (1, rz - math.pi * 0.5)):
            px = cx + ca * sx + nx * (side * 0.84)
            py = cy + sa * sx + ny * (side * 0.84)
            add_curved_swivel_chair(mg, px, py, z0, ang, mat_seat="fabric_char")
            if laptops:
                lx = cx + ca * sx + nx * (side * 0.24)
                ly = cy + sa * sx + ny * (side * 0.24)
                add_open_laptop(mg, lx, ly, z0 + 0.76, rz + (0.0 if side > 0 else math.pi))


def _add_slatted_ceiling(mg, x0, y0, x1, y1, z_ceil, along_x=True, pitch=0.38):
    """Architectural natural oak slatted ceiling bay matching MSKTD rendering."""
    mg.box_mm(x0, y0, z_ceil + 0.04, x1, y1, z_ceil + 0.10, "ceiling")
    if along_x:
        y = y0 + 0.16
        while y <= y1 - 0.12:
            mg.box_mm(x0 + 0.08, y - 0.025, z_ceil - 0.14, x1 - 0.08, y + 0.025, z_ceil + 0.03, "oak")
            y += pitch
    else:
        x = x0 + 0.16
        while x <= x1 - 0.12:
            mg.box_mm(x - 0.025, y0 + 0.08, z_ceil - 0.14, x + 0.025, y1 - 0.08, z_ceil + 0.03, "oak")
            x += pitch


def _add_drum_pendant(mg, cx, cy, z_ceil, r=0.38):
    mg.cyl(cx, cy, z_ceil - 0.58, z_ceil + 0.02, 0.012, "black_metal", segs=6)
    mg.cyl(cx, cy, z_ceil - 0.82, z_ceil - 0.58, r, "white_gloss", segs=18)
    mg.cyl(cx, cy, z_ceil - 0.83, z_ceil - 0.81, r - 0.04, "lamp_glow", segs=16)


def build_level1(M, coll, root):
    z0 = 0.000
    zc = 3.90  # cleanly below L2 slab bottom (3.987 m)
    mg_arch = MeshGroup("SH_Int_L1_Architecture", M, coll, root)
    mg_glass = MeshGroup("SH_Int_L1_InteriorGlass", M, coll, root)
    mg_furn = MeshGroup("SH_Int_L1_Furnishings", M, coll, root)

    # =========================================================================
    # 1. MAIN TERRAZZO LOBBY, 24-HR FRONT DESK & SMART PARCEL ALCOVE (East Wing)
    # =========================================================================
    # White structural columns w/ dark marble plinths (purdue_southhall_mainfloor_2026.jpg)
    for colx, coly in ((32.2, -49.2), (41.2, -49.2), (32.2, -39.2), (41.2, -39.2), (23.2, -44.2)):
        mg_arch.box(colx, coly, z0 + 0.28, 0.64, 0.64, 0.56, "marble_dark")
        mg_arch.box(colx, coly, (z0 + 0.56 + zc) * 0.5, 0.56, 0.56, zc - 0.56, "drywall")

    # Slatted natural oak ceiling bays & suspended white architectural drum pendants
    _add_slatted_ceiling(mg_arch, 24.5, -52.4, 46.8, -35.6, zc, along_x=True, pitch=0.42)
    for px, py in ((36.5, -44.2), (43.5, -44.2), (28.5, -49.2), (43.5, -49.2), (36.5, -38.8), (28.5, -41.0)):
        _add_drum_pendant(mg_arch, px, py, zc, r=0.40)

    # Coffered Oak Feature Wall behind 24-Hr Front Desk (X = 31.2, Y = -46.8 .. -41.4)
    mg_arch.box_mm(30.95, -46.8, z0, 31.35, -41.4, zc, "oak_dark")
    for yy in (-46.5, -45.2, -43.9, -42.6, -41.5):
        mg_arch.box_mm(31.35, yy - 0.04, z0 + 0.15, 31.42, yy + 0.04, zc - 0.15, "oak")
    for zz in (0.8, 1.8, 2.8, 3.6):
        mg_arch.box_mm(31.35, -46.7, zz - 0.04, 31.42, -41.5, zz + 0.04, "oak")
    # Mounted Welcome TV on Coffered Oak Wall facing East (+X -> rz = -pi/2)
    add_wall_screen(mg_furn, 31.46, -44.1, z0 + 2.25, 2.20, 1.24, -math.pi * 0.5, "tex_lobby_tv")

    # Iconic 24-Hr Front Desk (X = 34.0 .. 36.2, Y = -46.4 .. -41.8, facing East +X)
    # 3D Faceted Sage-Green Tile lower base + Dark White-Veined Marble Waterfall Countertop!
    mg_furn.box_mm(34.35, -46.2, z0 + 0.01, 35.85, -42.0, z0 + 0.96, "oak_dark")
    # Sage tile UV wrap on East face (X = 35.86), South face (Y = -46.21), North face (Y = -41.99)
    mg_furn.quad_uv((35.86, -46.15, z0 + 0.08), (35.86, -42.05, z0 + 0.08),
                    (35.86, -42.05, z0 + 0.95), (35.86, -46.15, z0 + 0.95), "tex_sage_tile")
    mg_furn.quad_uv((34.40, -46.21, z0 + 0.08), (35.85, -46.21, z0 + 0.08),
                    (35.85, -46.21, z0 + 0.95), (34.40, -46.21, z0 + 0.95), "tex_sage_tile")
    mg_furn.quad_uv((35.85, -41.99, z0 + 0.08), (34.40, -41.99, z0 + 0.08),
                    (34.40, -41.99, z0 + 0.95), (35.85, -41.99, z0 + 0.95), "tex_sage_tile")
    # Dark white-veined marble waterfall countertop + side drops (ADA lower transaction ledge on South!)
    mg_furn.box_mm(34.25, -45.2, z0 + 0.96, 36.02, -41.92, z0 + 1.06, "marble_dark")
    mg_furn.box_mm(34.25, -46.30, z0 + 0.78, 36.02, -45.20, z0 + 0.86, "marble_dark")  # ADA section
    mg_furn.box_mm(34.25, -41.98, z0 + 0.01, 36.02, -41.90, z0 + 1.06, "marble_dark")  # North waterfall leg
    mg_furn.box_mm(34.25, -46.30, z0 + 0.01, 36.02, -46.22, z0 + 0.86, "marble_dark")  # South waterfall leg
    # Reception monitors & staff swivel chairs behind front desk
    for ry in (-44.7, -43.0):
        add_open_laptop(mg_furn, 34.72, ry, z0 + 1.06, -math.pi * 0.5)
        add_curved_swivel_chair(mg_furn, 33.45, ry, z0, 0.0, mat_seat="fabric_char")

    # Main Lobby Sage Modular Lounges (SE & SW Lobby Seating Groups)
    mg_furn.box_mm(39.4, -52.2, z0 + 0.004, 46.2, -47.2, z0 + 0.018, "rug_gold")
    add_modular_sofa(mg_furn, 42.8, -51.4, z0, length=3.2, depth=0.90, rz=0.0, mat_key="fabric_sage")
    mg_furn.box(42.8, -49.5, z0 + 0.40, 1.50, 0.75, 0.05, "oak")
    for lx in (42.2, 43.4):
        for ly in (-49.8, -49.2):
            mg_furn.cyl(lx, ly, z0 + 0.01, z0 + 0.38, 0.025, "black_metal", segs=8)
    add_club_chair(mg_furn, 40.3, -49.3, z0, -0.35, mat_key="fabric_sage")
    add_club_chair(mg_furn, 45.3, -49.3, z0, math.pi + 0.35, mat_key="fabric_char")
    add_potted_plant(mg_furn, 46.2, -51.8, z0, scale=1.25, seed=21)
    add_potted_plant(mg_furn, 46.2, -37.2, z0, scale=1.20, seed=22)

    mg_furn.box_mm(25.2, -52.0, z0 + 0.004, 30.8, -47.2, z0 + 0.018, "rug_gold")
    add_modular_sofa(mg_furn, 28.0, -51.2, z0, length=2.8, depth=0.88, rz=0.0, mat_key="fabric_sage")
    mg_furn.box(28.0, -49.5, z0 + 0.40, 1.30, 0.68, 0.05, "oak")
    for lx in (27.45, 28.55):
        for ly in (-49.76, -49.24):
            mg_furn.cyl(lx, ly, z0 + 0.01, z0 + 0.38, 0.025, "black_metal", segs=8)
    add_club_chair(mg_furn, 26.2, -48.2, z0, -math.pi * 0.35, mat_key="fabric_char")
    add_club_chair(mg_furn, 29.8, -48.2, z0, -math.pi * 0.65, mat_key="fabric_sage")

    # 24/7 Smart Parcel Locker Alcove (X = 24.4 .. 30.8, Y = -39.8 .. -34.2)
    add_partition(mg_arch, (24.4, -39.8), (24.4, -34.0), z0, zc, doors=[], thickness=0.14)
    add_partition(mg_arch, (30.8, -39.8), (30.8, -35.6), z0, zc, doors=[], thickness=0.14)
    for bi in range(6):
        lx = 25.1 + bi * 0.92
        mg_furn.box(lx, -34.9, z0 + 1.05, 0.86, 0.56, 2.08, "black_metal")
        # Gold locker door trim lines
        for lz in (0.40, 0.85, 1.30, 1.75):
            mg_furn.box(lx, -35.195, z0 + lz, 0.78, 0.015, 0.018, "gold")
    # Illuminated Parcel Kiosk Screen on center locker bay (facing South -Y -> rz = pi)
    add_wall_screen(mg_furn, 27.4, -35.22, z0 + 1.38, 0.56, 0.40, math.pi, "tex_parcel", frame_mat="gold")

    # =========================================================================
    # 2. SUSHI BOSS GROUND-FLOOR RETAIL DINING (X = 4.5 .. 23.8, Y = -52.8 .. -44.0)
    # =========================================================================
    _add_slatted_ceiling(mg_arch, 5.0, -52.6, 23.6, -44.4, zc, along_x=True, pitch=0.45)
    # Back kitchen partition wall separating Sushi Boss from Elevator Core (Y = -44.2)
    add_partition(mg_arch, (4.5, -44.2), (23.2, -44.2), z0, zc, doors=[(1.2, 2.3, 2.25)], thickness=0.16, mat_key="tile_forest")
    # Iconic Deep Forest-Green Glossy Subway Tile Sushi Boss Logo Wall & Overhead Menu Board!
    add_wall_screen(mg_furn, 13.8, -44.32, z0 + 2.35, 3.00, 2.30, math.pi, "tex_sushi_sign", frame_mat="bronze")
    add_wall_screen(mg_furn, 18.6, -44.32, z0 + 2.65, 3.40, 1.15, math.pi, "tex_sushi_menu", frame_mat="black_metal")
    add_wall_screen(mg_furn, 9.0, -44.32, z0 + 2.65, 3.40, 1.15, math.pi, "tex_sushi_menu", frame_mat="black_metal")
    # L-Shaped Oak & White Quartz Service Counter (Y = -46.6, X = 6.8 .. 21.0) w/ vertical oak slats
    mg_furn.box_mm(6.8, -47.0, z0 + 0.01, 21.0, -46.15, z0 + 0.94, "oak")
    for sx in [7.2 + k * 0.42 for k in range(33)]:
        mg_furn.box(sx, -47.015, z0 + 0.47, 0.05, 0.03, 0.88, "oak_dark")
    mg_furn.box_mm(6.75, -47.06, z0 + 0.94, 21.06, -46.10, z0 + 1.00, "quartz_white")
    # Chilled Glass Sneeze-Guard Sushi & Poke Display Case w/ stainless posts & colorful sushi trays inside!
    mg_furn.box_mm(9.0, -46.92, z0 + 1.01, 16.5, -46.30, z0 + 1.10, "steel")
    for px in (9.02, 11.5, 14.0, 16.48):
        mg_furn.cyl(px, -46.93, z0 + 1.01, z0 + 1.50, 0.016, "steel", segs=8)
        mg_furn.cyl(px, -46.34, z0 + 1.01, z0 + 1.50, 0.016, "steel", segs=8)
        mg_furn.box(px, -46.64, z0 + 1.49, 0.03, 0.62, 0.025, "steel")
    mg_furn.box_mm(9.0, -46.95, z0 + 1.48, 16.5, -46.91, z0 + 1.51, "steel")
    for ti in range(9):
        tx = 9.45 + ti * 0.78
        mg_furn.box(tx, -46.60, z0 + 1.13, 0.56, 0.42, 0.04, "white_gloss")
        mk = "sushi_orange" if ti % 3 == 0 else ("sushi_green" if ti % 3 == 1 else "gold")
        mg_furn.box(tx, -46.60, z0 + 1.165, 0.42, 0.28, 0.035, mk)
    # Glass sneeze guard front & top
    mg_glass.quad_uv((16.5, -46.95, z0 + 1.01), (9.0, -46.95, z0 + 1.01),
                     (9.0, -46.95, z0 + 1.48), (16.5, -46.95, z0 + 1.48), "glass_int")
    mg_glass.quad_uv((9.0, -46.95, z0 + 1.48), (16.5, -46.95, z0 + 1.48),
                     (16.5, -46.35, z0 + 1.48), (9.0, -46.35, z0 + 1.48), "glass_int")
    # POS terminal & boba dispenser at East end of counter
    mg_furn.box(18.8, -46.55, z0 + 1.22, 0.42, 0.34, 0.40, "black_metal")
    mg_furn.cyl(20.0, -46.55, z0 + 1.01, z0 + 1.56, 0.16, "steel", segs=12)
    # 6 Sunlit Bistro Café Tables along South Glazed Window Wall
    for ci, cx in enumerate((6.8, 9.8, 12.8, 15.8, 18.8, 21.8)):
        _add_cafe_table(mg_furn, cx, -50.6, z0, r=0.45, chair_mat="fabric_sage" if ci % 2 == 0 else "fabric_char")

    # =========================================================================
    # 3. ELEVATOR LOBBY & MAIN MONUMENTAL STAIR (X = 4.5 .. 15.8, Y = -43.5 .. -33.8)
    # =========================================================================
    add_partition(mg_arch, (4.5, -34.2), (16.0, -34.2), z0, zc, doors=[], thickness=0.16)
    add_partition(mg_arch, (4.5, -44.2), (4.5, -34.2), z0, zc, doors=[(4.0, 6.2, 2.40)], thickness=0.16, add_doors=False)
    # Dual Brushed-Steel Elevator Shaft Doors on North Core Wall (Y = -36.5)
    mg_arch.box_mm(6.0, -36.5, z0, 11.4, -34.3, zc, "drywall")
    for ex in (7.4, 10.0):
        mg_arch.box(ex, -36.55, z0 + 1.15, 1.18, 0.08, 2.28, "steel")
        mg_arch.box(ex, -36.60, z0 + 1.15, 0.02, 0.02, 2.24, "black_metal")
        mg_arch.box(ex, -36.56, z0 + 2.42, 0.36, 0.04, 0.14, "black_metal")
    # Monumental Open Oak/Steel Stair Flight (X = 12.2 .. 15.0, rising South -> North to L2)
    n_steps = 20
    for s in range(n_steps):
        sz = z0 + (s + 1) * (H_L1 / n_steps)
        sy = -42.6 + s * 0.31
        mg_arch.box(13.6, sy, sz - 0.04, 2.30, 0.30, 0.07, "oak")
    mg_arch.box(12.38, -39.6, z0 + 2.15, 0.08, 6.6, 0.22, "black_metal")
    mg_arch.box(14.82, -39.6, z0 + 2.15, 0.08, 6.6, 0.22, "black_metal")

    # =========================================================================
    # 4. THE DATA MINE CORPORATE PARTNER LABS 104 & 102 (Central Spine South)
    # =========================================================================
    # Iconic Black-Framed Interior Glass Storefront Wall along Central Gallery Corridor (Y = -25.2)!
    add_glass_storefront_wall(mg_arch, mg_glass, (-43.2, -25.2), (-9.8, -25.2), z0, zc,
                              door_spans=[(8.0, 9.8), (24.0, 25.8)])
    # Divider between Lab 102 & Lab 104 (X = -25.4) and Lab 104 & Game Lounge (X = -10.0, door at North end clear of whiteboard & Esports desk!)
    add_partition(mg_arch, (-25.4, -37.8), (-25.4, -25.2), z0, zc, doors=[(10.2, 11.4, 2.25)], thickness=0.14)
    add_partition(mg_arch, (-10.0, -37.8), (-10.0, -25.2), z0, zc, doors=[(10.2, 11.4, 2.25)], thickness=0.14)

    # Data Mine Lab 104 Hero Classroom (X = -25.2 .. -10.2, Y = -37.6 .. -25.4)
    _add_slatted_ceiling(mg_arch, -25.0, -37.4, -10.4, -25.6, zc, along_x=False, pitch=0.52)
    # East Teaching Wall: THE DATA MINE Banner + TDM 201 Sprint Whiteboard + Dual Display
    add_wall_screen(mg_furn, -10.14, -31.5, z0 + 2.85, 3.60, 1.15, math.pi * 0.5, "tex_dm_banner", frame_mat="gold")
    add_wall_screen(mg_furn, -10.14, -31.5, z0 + 1.50, 3.20, 1.35, math.pi * 0.5, "tex_dm_wb", frame_mat="steel")
    add_wall_screen(mg_furn, -10.14, -35.2, z0 + 1.95, 2.10, 1.18, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    add_wall_screen(mg_furn, -10.14, -27.8, z0 + 1.95, 2.10, 1.18, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    # Instructor Podium w/ JupyterLab Laptop
    mg_furn.box(-12.2, -31.5, z0 + 0.54, 0.68, 1.10, 1.06, "oak")
    add_open_laptop(mg_furn, -12.2, -31.5, z0 + 1.07, -math.pi * 0.5)
    # 6 Collaborative 4-Seat Student Pods (3 x 2 grid)
    for gx in (-22.4, -18.6, -14.8):
        for gy in (-34.6, -28.6):
            _add_collab_pod(mg_furn, gx, gy, z0, rz=0.0, laptops=True)

    # Data Mine Lab 102 Corporate Partner War Room (X = -42.6 .. -25.6, Y = -37.6 .. -25.4)
    add_wall_screen(mg_furn, -25.54, -31.5, z0 + 2.05, 3.00, 1.65, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    for gx in (-39.2, -34.2, -29.2):
        for gy in (-34.4, -28.6):
            _add_collab_pod(mg_furn, gx, gy, z0, rz=0.0, laptops=True)

    # =========================================================================
    # 5. GAME & ESPORTS LOUNGE (X = -9.8 .. +3.6, Y = -37.6 .. -25.4)
    # =========================================================================
    add_glass_storefront_wall(mg_arch, mg_glass, (-9.8, -25.2), (3.8, -25.2), z0, zc, door_spans=[(5.4, 7.6)])
    add_billiards_table(mg_furn, -5.6, -32.2, z0, rz=0.0)
    add_ping_pong_table(mg_furn, 0.2, -32.2, z0, rz=0.0)
    # 4-Station Esports Gaming Desk along West wall (X = -9.2) w/ grounded steel legs & keyboards
    mg_furn.box_mm(-9.75, -36.4, z0 + 0.72, -8.95, -27.2, z0 + 0.76, "black_metal")
    for ly in (-36.2, -33.2, -30.2, -27.4):
        mg_furn.cyl(-9.05, ly, z0 + 0.01, z0 + 0.72, 0.026, "black_metal", segs=8)
        mg_furn.cyl(-9.65, ly, z0 + 0.01, z0 + 0.72, 0.026, "black_metal", segs=8)
    for ey in (-35.2, -33.0, -30.8, -28.6):
        add_wall_screen(mg_furn, -9.66, ey, z0 + 1.18, 0.78, 0.44, -math.pi * 0.5, "tex_esports")
        mg_furn.box(-9.25, ey, z0 + 0.775, 0.16, 0.42, 0.018, "black_metal")  # gaming keyboard
        mg_furn.box(-9.25, ey - 0.30, z0 + 0.775, 0.11, 0.07, 0.022, "steel")  # gaming mouse
        add_curved_swivel_chair(mg_furn, -8.30, ey, z0, math.pi, mat_seat="fabric_navy")
    # Esports Spectator Sofa & Wall TV on South side
    add_modular_sofa(mg_furn, -2.8, -36.6, z0, length=3.2, depth=0.88, rz=0.0, mat_key="fabric_char")

    # =========================================================================
    # 6. COMMUNITY KITCHEN (X = -25.2 .. -10.4, Y = -22.8 .. -18.8)
    # =========================================================================
    add_partition(mg_arch, (-25.2, -22.8), (-10.4, -22.8), z0, zc, doors=[(5.6, 7.8, 2.30)], thickness=0.14, add_doors=False)
    add_partition(mg_arch, (-25.2, -22.8), (-25.2, -18.6), z0, zc, doors=[], thickness=0.14)
    add_partition(mg_arch, (-10.4, -22.8), (-10.4, -18.6), z0, zc, doors=[], thickness=0.14)
    # Articulated Shaker Base & Upper Cabinets w/ toe-kicks, pulls, tile backsplash, range burners & French-door fridge!
    for x_a, x_b in ((-24.8, -20.2), (-15.8, -13.9)):
        mg_furn.box_mm(x_a + 0.04, -22.64, z0 + 0.01, x_b - 0.04, -22.10, z0 + 0.10, "black_metal")  # recessed toe-kick
        mg_furn.box_mm(x_a, -22.65, z0 + 0.10, x_b, -22.02, z0 + 0.88, "oak")
        mg_furn.box_mm(x_a, -22.66, z0 + 0.88, x_b, -21.98, z0 + 0.93, "quartz_white")
        mg_furn.box_mm(x_a, -22.66, z0 + 0.93, x_b, -22.61, z0 + 1.55, "tile_bath")  # tile backsplash
        mg_furn.box_mm(x_a, -22.65, z0 + 1.55, x_b, -22.25, z0 + 2.38, "white_gloss")  # upper wall cabinets
        n_d = max(2, int(round((x_b - x_a) / 0.65)))
        dw = (x_b - x_a) / n_d
        for k in range(n_d):
            dx = x_a + (k + 0.5) * dw
            mg_furn.box(dx, -22.00, z0 + 0.49, dw - 0.05, 0.025, 0.70, "white_gloss")
            mg_furn.cyl(dx + dw * 0.34, -21.97, z0 + 0.62, z0 + 0.78, 0.009, "steel", segs=8)
            mg_furn.box(dx, -22.23, z0 + 1.96, dw - 0.05, 0.025, 0.76, "oak")
            mg_furn.cyl(dx + dw * 0.34, -22.20, z0 + 1.66, z0 + 1.82, 0.009, "steel", segs=8)
    # Stainless range w/ dark cooktop burners, oven glass window, handle & chimney vent hood
    mg_furn.box_mm(-13.8, -22.65, z0 + 0.01, -12.8, -21.96, z0 + 0.94, "steel")
    mg_furn.box_mm(-13.72, -22.56, z0 + 0.94, -12.88, -22.04, z0 + 0.96, "black_metal")
    for bx in (-13.52, -13.08):
        for by in (-22.42, -22.18):
            mg_furn.cyl(bx, by, z0 + 0.96, z0 + 0.98, 0.09, "bronze", segs=12)
    mg_furn.box(-13.30, -21.94, z0 + 0.50, 0.76, 0.025, 0.44, "black_metal")  # oven glass window
    mg_furn.box(-13.30, -21.90, z0 + 0.78, 0.76, 0.025, 0.025, "steel")       # oven bar handle
    mg_furn.box_mm(-13.9, -22.65, z0 + 1.85, -12.7, -22.00, z0 + 2.15, "steel")
    mg_furn.box_mm(-13.55, -22.65, z0 + 2.15, -13.05, -22.25, zc, "steel")    # hood chimney duct
    # French-door stainless refrigerator w/ vertical split & twin handles
    mg_furn.box_mm(-12.4, -22.65, z0 + 0.01, -11.35, -21.90, z0 + 1.98, "steel")
    mg_furn.box(-11.88, -21.89, z0 + 1.32, 0.018, 0.02, 1.18, "black_metal")
    mg_furn.cyl(-11.96, -21.85, z0 + 1.05, z0 + 1.65, 0.012, "steel", segs=8)
    mg_furn.cyl(-11.80, -21.85, z0 + 1.05, z0 + 1.65, 0.012, "steel", segs=8)
    mg_furn.box(-11.88, -21.89, z0 + 0.68, 0.96, 0.02, 0.02, "black_metal")
    mg_furn.box(-11.88, -21.85, z0 + 0.58, 0.70, 0.025, 0.025, "steel")
    # Central Quartz Baking Island + oak vertical slat cladding + 4 Barstools
    mg_furn.box_mm(-20.2, -20.6, z0 + 0.01, -15.6, -19.6, z0 + 0.90, "oak")
    for ix in [-20.0 + k * 0.38 for k in range(12)]:
        mg_furn.box(ix, -19.59, z0 + 0.45, 0.05, 0.025, 0.84, "oak_dark")
        mg_furn.box(ix, -20.61, z0 + 0.45, 0.05, 0.025, 0.84, "oak_dark")
    mg_furn.box_mm(-20.3, -20.7, z0 + 0.90, -15.5, -19.5, z0 + 0.96, "quartz_white")
    for bx in (-19.4, -18.2, -17.0, -15.8):
        mg_furn.cyl(bx, -19.15, z0 + 0.01, z0 + 0.64, 0.025, "black_metal", segs=8)
        mg_furn.cyl(bx, -19.15, z0 + 0.64, z0 + 0.69, 0.17, "oak", segs=12)

    # =========================================================================
    # 7. L1 CENTRAL ADA RESTROOMS (X = -42.8 .. -25.8, Y = -22.8 .. -18.6)
    # =========================================================================
    mg_arch.box_mm(-42.8, -22.8, z0 + 0.002, -25.8, -18.5, z0 + 0.014, "tile_floor")
    add_partition(mg_arch, (-42.8, -22.8), (-25.8, -22.8), z0, zc,
                  doors=[(0.6, 1.7, 2.25), (14.8, 15.9, 2.25)], thickness=0.14, mat_key="tile_bath")
    add_partition(mg_arch, (-34.4, -22.8), (-34.4, -18.5), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
    add_partition(mg_arch, (-42.8, -22.8), (-42.8, -18.5), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
    # 4-Wall Ceramic Tile Wainscot + Recessed Vanities (clear of doors!) + Wide-Open Unobstructed ADA Stalls!
    add_recessed_vanity(mg_furn, -39.4, -22.42, z0, length=2.6, rz=0.0, n_sinks=3)
    add_recessed_vanity(mg_furn, -31.2, -22.42, z0, length=2.6, rz=0.0, n_sinks=3)
    # Wide-open ADA toilet stalls on West/East ends (unobstructed front clearance!)
    add_sculpted_toilet(mg_furn, -41.6, -19.5, z0, rz=math.pi, ada=True)
    add_sculpted_toilet(mg_furn, -36.2, -19.5, z0, rz=math.pi, ada=False)
    add_sculpted_toilet(mg_furn, -32.8, -19.5, z0, rz=math.pi, ada=True)
    add_sculpted_toilet(mg_furn, -27.2, -19.5, z0, rz=math.pi, ada=False)
    # Crisp stainless privacy stall dividers between toilets (leaving ADA stall open & visible!)
    for dx in (-38.2, -30.2):
        mg_arch.box_mm(dx, -20.6, z0 + 0.30, dx + 0.04, -18.6, z0 + 2.05, "steel")

    # =========================================================================
    # 8. CENTRAL 1F LAUNDRY ROOM (X = -25.6 .. -16.8, Y = -17.5 .. -3.5) & NORTH DINING LINK
    # =========================================================================
    add_partition(mg_arch, (-16.8, -17.8), (-16.8, -3.5), z0, zc, doors=[(4.0, 5.8, 2.30)], thickness=0.14, add_doors=False)
    add_partition(mg_arch, (-25.8, -3.5), (-16.8, -3.5), z0, zc, doors=[], thickness=0.14)
    # 12 Commercial Stainless Front-Load Washers & Dryers w/ circular glass portholes!
    for i in range(6):
        wy = -15.6 + i * 1.85
        add_front_load_washer(mg_furn, -25.2, wy, z0, rz=-math.pi * 0.5)
        add_front_load_washer(mg_furn, -17.5, wy, z0, rz=math.pi * 0.5)
    # Central oak folding island & woven laundry baskets + Laundry Sign
    mg_furn.box_mm(-22.0, -14.2, z0 + 0.01, -20.6, -6.2, z0 + 0.88, "oak")
    mg_furn.box_mm(-22.06, -14.26, z0 + 0.88, -20.54, -6.14, z0 + 0.93, "quartz_white")
    for by in (-12.5, -9.8, -7.2):
        # Hollow woven laundry basket (4 walls + base, open top!)
        mg_furn.box(-21.3, by, z0 + 0.95, 0.54, 0.38, 0.02, "fabric_linen")
        mg_furn.box(-21.3, by - 0.18, z0 + 1.09, 0.54, 0.025, 0.26, "fabric_linen")
        mg_furn.box(-21.3, by + 0.18, z0 + 1.09, 0.54, 0.025, 0.26, "fabric_linen")
        mg_furn.box(-21.56, by, z0 + 1.09, 0.025, 0.36, 0.26, "fabric_linen")
        mg_furn.box(-21.04, by, z0 + 1.09, 0.025, 0.36, 0.26, "fabric_linen")
    add_wall_screen(mg_furn, -21.3, -3.64, z0 + 2.35, 3.20, 0.96, math.pi, "tex_laundry", frame_mat="gold")

    # 1-Story Glazed North Dining Link to Hillenbrand Hall (X = -20.5 .. -4.8, Y = +5.2 .. +21.5)
    _add_slatted_ceiling(mg_arch, -19.8, 5.4, -5.2, 16.4, zc, along_x=False, pitch=0.45)
    # Hanging illuminated wayfinding sign: HILLENBRAND DINING COURT ->
    add_wall_screen(mg_furn, -12.8, 6.2, z0 + 3.05, 3.40, 0.85, math.pi, "tex_hlink", frame_mat="bronze")
    mg_arch.cyl(-14.2, 6.2, z0 + 3.48, zc, 0.015, "black_metal", segs=6)
    mg_arch.cyl(-11.4, 6.2, z0 + 3.48, zc, 0.015, "black_metal", segs=6)
    # Sunlit café tables & potted plants along the Hillenbrand Dining Link promenade
    for ly in (8.8, 12.2, 15.6):
        _add_cafe_table(mg_furn, -17.6, ly, z0, r=0.44, chair_mat="fabric_sage")
        _add_cafe_table(mg_furn, -8.2, ly, z0, r=0.44, chair_mat="fabric_char")
    add_potted_plant(mg_furn, -18.8, 11.2, z0, scale=1.15, seed=31)
    add_potted_plant(mg_furn, -6.2, 14.5, z0, scale=1.15, seed=32)

    # =========================================================================
    # 9. ANGLED SW DIAGONAL WING: DATA MINE WEST CAPSTONE HALL (45-deg wing!)
    # =========================================================================
    sw_rz = -math.pi * 0.25
    for u in (6.0, 11.0, 16.0):
        for v in (-4.4, 4.4):
            sx, sy = sw_xy(u, v)
            _add_collab_pod(mg_furn, sx, sy, z0, rz=sw_rz, laptops=True)
    # SW Apex Corner Lounge Sofa overlooking West Quad
    ax, ay = sw_xy(21.2, 0.0)
    add_modular_sofa(mg_furn, ax, ay, z0, length=3.0, depth=0.88, rz=sw_rz + math.pi * 0.5, mat_key="fabric_sage")
    # Exit signs above major gallery doors
    for ex, ey, erz in ((46.6, -44.2, math.pi * 0.5), (-12.8, 16.8, math.pi), (-38.0, -18.6, math.pi)):
        add_wall_screen(mg_furn, ex, ey, z0 + 3.20, 0.52, 0.20, erz, "tex_exit", frame_mat="black_metal")

    return [mg_arch.finalize(), mg_glass.finalize(), mg_furn.finalize()]
