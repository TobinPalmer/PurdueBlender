"""Walkable museum-grade Level 1 Community Hub & Data Mine Podium for South Hall (Rank 191, r02)."""
import math
from sh_core import H_L1, MeshGroup, sw_xy
from sh_fixtures import (
    add_billiards_table, add_ceiling_troffer, add_club_chair, add_curved_swivel_chair,
    add_front_load_washer, add_glass_storefront_wall, add_modular_sofa, add_open_laptop,
    add_partition, add_ping_pong_table, add_potted_plant, add_recessed_vanity,
    add_sculpted_toilet, add_wall_screen,
)


def _add_cafe_table(mg, cx, cy, z0, r=0.45, chair_mat="fabric_sage"):
    mg.cyl(cx, cy, z0 + 0.01, z0 + 0.04, 0.24, "black_metal", segs=16)
    mg.cyl(cx, cy, z0 + 0.04, z0 + 0.72, 0.032, "black_metal", segs=12)
    mg.cyl(cx, cy, z0 + 0.72, z0 + 0.755, r, "oak", segs=22)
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
        for side, ang in ((-1, rz + math.pi * 0.5), (1, rz - math.pi * 0.5)):
            px = cx + ca * sx + nx * (side * 0.84)
            py = cy + sa * sx + ny * (side * 0.84)
            add_curved_swivel_chair(mg, px, py, z0, ang, mat_seat="fabric_char")
            if laptops:
                lx = cx + ca * sx + nx * (side * 0.24)
                ly = cy + sa * sx + ny * (side * 0.24)
                add_open_laptop(mg, lx, ly, z0 + 0.76, rz + (0.0 if side > 0 else math.pi))


def _add_coffered_slat_ceiling(mg, x0, y0, x1, y1, z_ceil, along_x=True, pitch=0.40, led_strips=True):
    """Architectural oak slats framed inside recessed white 2x2 ACT ceiling coffers w/ linear LEDs (MSKTD match!)."""
    mg.box_mm(x0, y0, z_ceil + 0.02, x1, y1, z_ceil + 0.08, "ceiling")
    # Crisp white perimeter coffer frame soffit
    bw = 0.42
    mg.box_mm(x0, y0, z_ceil - 0.16, x1, y0 + bw, z_ceil + 0.02, "drywall")
    mg.box_mm(x0, y1 - bw, z_ceil - 0.16, x1, y1, z_ceil + 0.02, "drywall")
    mg.box_mm(x0, y0 + bw, z_ceil - 0.16, x0 + bw, y1 - bw, z_ceil + 0.02, "drywall")
    mg.box_mm(x1 - bw, y0 + bw, z_ceil - 0.16, x1, y1 - bw, z_ceil + 0.02, "drywall")
    if along_x:
        y = y0 + bw + 0.18
        idx = 0
        while y <= y1 - bw - 0.14:
            mg.box_mm(x0 + bw + 0.04, y - 0.024, z_ceil - 0.14, x1 - bw - 0.04, y + 0.024, z_ceil + 0.02, "oak")
            if led_strips and idx % 5 == 2:
                mg.box_mm(x0 + bw + 0.40, y + pitch * 0.5 - 0.03, z_ceil - 0.02, x1 - bw - 0.40, y + pitch * 0.5 + 0.03, z_ceil + 0.015, "lamp_glow")
            y += pitch
            idx += 1
    else:
        x = x0 + bw + 0.18
        idx = 0
        while x <= x1 - bw - 0.14:
            mg.box_mm(x - 0.024, y0 + bw + 0.04, z_ceil - 0.14, x + 0.024, y1 - bw - 0.04, z_ceil + 0.02, "oak")
            if led_strips and idx % 5 == 2:
                mg.box_mm(x + pitch * 0.5 - 0.03, y0 + bw + 0.40, z_ceil - 0.02, x + pitch * 0.5 + 0.03, y1 - bw - 0.40, z_ceil + 0.015, "lamp_glow")
            x += pitch
            idx += 1


def _add_drum_pendant(mg, cx, cy, z_ceil, r=0.40):
    mg.cyl(cx, cy, z_ceil - 0.58, z_ceil + 0.02, 0.012, "black_metal", segs=8)
    mg.cyl(cx, cy, z_ceil - 0.82, z_ceil - 0.58, r, "white_gloss", segs=22)
    mg.cyl(cx, cy, z_ceil - 0.83, z_ceil - 0.81, r - 0.04, "lamp_glow", segs=20)


def build_level1(M, coll, root):
    z0 = 0.000
    zc = 3.90
    mg_arch = MeshGroup("SH_Int_L1_Architecture", M, coll, root)
    mg_glass = MeshGroup("SH_Int_L1_InteriorGlass", M, coll, root)
    mg_furn = MeshGroup("SH_Int_L1_Furnishings", M, coll, root)

    # =========================================================================
    # 1. MAIN TERRAZZO LOBBY, 24-HR FRONT DESK & SMART PARCEL ALCOVE (East Wing)
    # =========================================================================
    # White structural columns w/ clean honed dark charcoal stone plinths (ZERO cow-spot blotches!)
    for colx, coly in ((32.2, -49.2), (41.2, -49.2), (32.2, -39.2), (41.2, -39.2), (23.2, -44.2)):
        mg_arch.box(colx, coly, z0 + 0.28, 0.64, 0.64, 0.56, "plinth_stone")
        mg_arch.box(colx, coly, (z0 + 0.56 + zc) * 0.5, 0.56, 0.56, zc - 0.56, "drywall")

    # Recessed coffered oak-slat ceiling bays + linear LEDs + white drum pendants
    _add_coffered_slat_ceiling(mg_arch, 24.4, -52.4, 46.8, -35.6, zc, along_x=True, pitch=0.42, led_strips=True)
    for px, py in ((36.5, -44.2), (43.5, -44.2), (28.5, -49.2), (43.5, -49.2), (36.5, -38.8), (28.5, -41.0)):
        _add_drum_pendant(mg_arch, px, py, zc, r=0.40)

    # Coffered Oak Feature Wall behind 24-Hr Front Desk (X = 31.2, Y = -46.8 .. -41.4)
    mg_arch.box_mm(30.95, -46.8, z0, 31.35, -41.4, zc, "oak_dark")
    for yy in (-46.5, -45.2, -43.9, -42.6, -41.5):
        mg_arch.box_mm(31.35, yy - 0.04, z0 + 0.15, 31.42, yy + 0.04, zc - 0.15, "oak")
    for zz in (0.8, 1.8, 2.8, 3.6):
        mg_arch.box_mm(31.35, -46.7, zz - 0.04, 31.42, -41.5, zz + 0.04, "oak")
    add_wall_screen(mg_furn, 31.46, -44.1, z0 + 2.25, 2.20, 1.24, -math.pi * 0.5, "tex_lobby_tv")

    # 24-Hr Front Desk: 3D Faceted Sage-Green Tile base + Deep Charcoal White-Veined Marble Waterfall Counter!
    mg_furn.box_mm(34.35, -46.2, z0 + 0.01, 35.85, -42.0, z0 + 0.96, "oak_dark")
    mg_furn.quad_uv((35.86, -46.15, z0 + 0.08), (35.86, -42.05, z0 + 0.08),
                    (35.86, -42.05, z0 + 0.95), (35.86, -46.15, z0 + 0.95), "tex_sage_tile")
    mg_furn.quad_uv((34.40, -46.21, z0 + 0.08), (35.85, -46.21, z0 + 0.08),
                    (35.85, -46.21, z0 + 0.95), (34.40, -46.21, z0 + 0.95), "tex_sage_tile")
    mg_furn.quad_uv((35.85, -41.99, z0 + 0.08), (34.40, -41.99, z0 + 0.08),
                    (34.40, -41.99, z0 + 0.95), (35.85, -41.99, z0 + 0.95), "tex_sage_tile")
    mg_furn.box_mm(34.25, -45.2, z0 + 0.96, 36.02, -41.92, z0 + 1.06, "marble_dark")
    mg_furn.box_mm(34.25, -46.30, z0 + 0.78, 36.02, -45.20, z0 + 0.86, "marble_dark")
    mg_furn.box_mm(34.25, -41.98, z0 + 0.01, 36.02, -41.90, z0 + 1.06, "marble_dark")
    mg_furn.box_mm(34.25, -46.30, z0 + 0.01, 36.02, -46.22, z0 + 0.86, "marble_dark")
    for ry in (-44.7, -43.0):
        add_open_laptop(mg_furn, 34.72, ry, z0 + 1.06, -math.pi * 0.5)
        add_curved_swivel_chair(mg_furn, 33.45, ry, z0, 0.0, mat_seat="fabric_char")

    # Main Lobby Sage Modular Lounges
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

    # 24/7 Smart Parcel Locker Alcove (MOVED OFF NORTH WINDOWS ONTO SOLID WEST WALL X = 24.4!)
    add_partition(mg_arch, (24.4, -39.8), (24.4, -34.0), z0, zc, doors=[], thickness=0.14)
    add_partition(mg_arch, (30.8, -39.8), (30.8, -35.6), z0, zc, doors=[], thickness=0.14)
    add_ceiling_troffer(mg_arch, 27.6, -37.2, zc, sx=1.20, sy=0.60)
    for bi in range(5):
        ly = -39.2 + bi * 0.94
        mg_furn.box(24.84, ly, z0 + 1.05, 0.56, 0.88, 2.08, "black_metal")
        for lz in (0.40, 0.85, 1.30, 1.75):
            mg_furn.box(25.135, ly, z0 + lz, 0.015, 0.80, 0.018, "gold")
    # Illuminated Parcel Kiosk Screen on center locker bay facing East (+X -> rz = -pi/2)
    add_wall_screen(mg_furn, 25.16, -37.32, z0 + 1.38, 0.56, 0.40, -math.pi * 0.5, "tex_parcel", frame_mat="gold")
    # Oak parcel-sorting bench & potted plant near sunlit unobstructed North curtain wall
    mg_furn.box(28.4, -36.8, z0 + 0.46, 0.56, 1.80, 0.06, "oak")
    for sy in (-37.5, -36.1):
        mg_furn.box(28.4, sy, z0 + 0.22, 0.48, 0.06, 0.44, "black_metal")
    add_potted_plant(mg_furn, 29.6, -35.4, z0, scale=1.05, seed=25)

    # =========================================================================
    # 2. SUSHI BOSS GROUND-FLOOR RETAIL DINING (X = 4.5 .. 23.8, Y = -52.8 .. -44.0)
    # =========================================================================
    _add_coffered_slat_ceiling(mg_arch, 5.0, -52.6, 23.6, -44.4, zc, along_x=True, pitch=0.45, led_strips=True)
    # Full deep forest-green glossy subway-tile back wall + dark-green ceiling fascia soffit (MSKTD match!)
    add_partition(mg_arch, (4.5, -44.2), (23.2, -44.2), z0, zc, doors=[(1.2, 2.3, 2.25)], thickness=0.16, mat_key="tile_forest")
    mg_arch.box_mm(6.6, -47.15, zc - 0.54, 21.2, -46.05, zc, "tile_forest")  # dark forest-green overhead counter fascia!
    for lx in (9.5, 13.8, 18.0):
        mg_arch.box(lx, -46.60, zc - 0.555, 2.4, 0.14, 0.02, "lamp_glow")
    add_wall_screen(mg_furn, 13.8, -44.32, z0 + 2.35, 3.00, 2.30, math.pi, "tex_sushi_sign", frame_mat="bronze")
    add_wall_screen(mg_furn, 18.6, -44.32, z0 + 2.65, 3.40, 1.15, math.pi, "tex_sushi_menu", frame_mat="black_metal")
    add_wall_screen(mg_furn, 9.0, -44.32, z0 + 2.65, 3.40, 1.15, math.pi, "tex_sushi_menu", frame_mat="black_metal")
    # Slatted Oak & White Quartz Service Counter
    mg_furn.box_mm(6.8, -47.0, z0 + 0.01, 21.0, -46.15, z0 + 0.94, "oak")
    for sx in [7.2 + k * 0.42 for k in range(33)]:
        mg_furn.box(sx, -47.015, z0 + 0.47, 0.05, 0.03, 0.88, "oak_dark")
    mg_furn.box_mm(6.75, -47.06, z0 + 0.94, 21.06, -46.10, z0 + 1.00, "quartz_white")
    # Chilled Glass Sneeze-Guard Sushi & Poke Display Case w/ stainless posts & detailed sushi/poke bowls!
    mg_furn.box_mm(9.0, -46.92, z0 + 1.01, 16.5, -46.30, z0 + 1.10, "steel")
    for px in (9.02, 11.5, 14.0, 16.48):
        mg_furn.cyl(px, -46.93, z0 + 1.01, z0 + 1.50, 0.016, "steel", segs=10)
        mg_furn.cyl(px, -46.34, z0 + 1.01, z0 + 1.50, 0.016, "steel", segs=10)
        mg_furn.box(px, -46.64, z0 + 1.49, 0.03, 0.62, 0.025, "steel")
    mg_furn.box_mm(9.0, -46.95, z0 + 1.48, 16.5, -46.91, z0 + 1.51, "steel")
    for ti in range(9):
        tx = 9.45 + ti * 0.78
        mg_furn.box(tx, -46.60, z0 + 1.125, 0.56, 0.42, 0.03, "white_gloss")
        mk = "sushi_orange" if ti % 3 == 0 else ("sushi_green" if ti % 3 == 1 else "sushi_red")
        for rj in (-0.16, 0.0, 0.16):
            mg_furn.cyl(tx + rj, -46.60, z0 + 1.14, z0 + 1.185, 0.055, "white_gloss", segs=10)
            mg_furn.cyl(tx + rj, -46.60, z0 + 1.185, z0 + 1.205, 0.042, mk, segs=10)
    mg_glass.quad_uv((16.5, -46.95, z0 + 1.01), (9.0, -46.95, z0 + 1.01),
                     (9.0, -46.95, z0 + 1.48), (16.5, -46.95, z0 + 1.48), "glass_int")
    mg_glass.quad_uv((9.0, -46.95, z0 + 1.48), (16.5, -46.95, z0 + 1.48),
                     (16.5, -46.35, z0 + 1.48), (9.0, -46.35, z0 + 1.48), "glass_int")
    # Sleek angled touchscreen POS register w/ dedicated Sushi Boss checkout UI + receipt printer + boba dispenser
    mg_furn.box(18.6, -46.55, z0 + 1.02, 0.34, 0.32, 0.04, "black_metal")
    mg_furn.cyl(18.6, -46.55, z0 + 1.04, z0 + 1.22, 0.025, "steel", segs=10)
    add_wall_screen(mg_furn, 18.6, -46.58, z0 + 1.28, 0.38, 0.26, math.pi, "tex_sushi_pos", frame_mat="black_metal")
    mg_furn.box(19.1, -46.55, z0 + 1.07, 0.16, 0.18, 0.12, "black_metal")  # receipt printer
    mg_furn.cyl(20.0, -46.55, z0 + 1.01, z0 + 1.56, 0.16, "steel", segs=14)
    for ci, cx in enumerate((6.8, 9.8, 12.8, 15.8, 18.8, 21.8)):
        _add_cafe_table(mg_furn, cx, -50.6, z0, r=0.45, chair_mat="fabric_sage" if ci % 2 == 0 else "fabric_char")

    # =========================================================================
    # 3. ELEVATOR LOBBY, STAIR & NE ATRIUM LOUNGE (Populates NE L1 Podium!)
    # =========================================================================
    add_partition(mg_arch, (4.5, -34.2), (16.0, -34.2), z0, zc, doors=[], thickness=0.16)
    add_partition(mg_arch, (4.5, -44.2), (4.5, -34.2), z0, zc, doors=[(4.0, 6.2, 2.40)], thickness=0.16, add_doors=False)
    mg_arch.box_mm(6.0, -36.5, z0, 11.4, -34.3, zc, "drywall")
    for ex in (7.4, 10.0):
        mg_arch.box(ex, -36.55, z0 + 1.15, 1.18, 0.08, 2.28, "steel")
        mg_arch.box(ex, -36.60, z0 + 1.15, 0.02, 0.02, 2.24, "black_metal")
        mg_arch.box(ex, -36.56, z0 + 2.42, 0.36, 0.04, 0.14, "black_metal")
    for s in range(20):
        sz = z0 + (s + 1) * (H_L1 / 20)
        mg_arch.box(13.6, -42.6 + s * 0.31, sz - 0.04, 2.30, 0.30, 0.07, "oak")
    mg_arch.box(12.38, -39.6, z0 + 2.15, 0.08, 6.6, 0.22, "black_metal")
    mg_arch.box(14.82, -39.6, z0 + 2.15, 0.08, 6.6, 0.22, "black_metal")
    # Furnish NE Atrium Lounge (X = -4..+14, Y = -24..-15.8) so cut_01 has ZERO empty NE podium zones!
    mg_furn.box(3.5, -19.2, z0 + 0.015, 4.8, 3.6, 0.010, "rug_gold")
    add_modular_sofa(mg_furn, 3.5, -17.2, z0, length=3.0, depth=0.88, rz=math.pi, mat_key="fabric_sage")
    mg_furn.box(3.5, -19.2, z0 + 0.40, 1.40, 0.72, 0.05, "oak")
    for lx in (2.9, 4.1):
        for ly in (-19.45, -18.95):
            mg_furn.cyl(lx, ly, z0 + 0.01, z0 + 0.38, 0.025, "black_metal", segs=8)
    add_club_chair(mg_furn, 1.4, -19.5, z0, -0.35, mat_key="fabric_char")
    add_club_chair(mg_furn, 5.6, -19.5, z0, math.pi + 0.35, mat_key="fabric_sage")
    _add_collab_pod(mg_furn, 10.6, -22.2, z0, rz=0.0, laptops=True)
    _add_collab_pod(mg_furn, 10.6, -28.2, z0, rz=0.0, laptops=True)
    add_potted_plant(mg_furn, 14.2, -20.5, z0, scale=1.15, seed=28)

    # =========================================================================
    # 4. THE DATA MINE LABS 104 & 102 + CENTRAL GALLERY CORRIDOR (int_04, int_05)
    # =========================================================================
    add_glass_storefront_wall(mg_arch, mg_glass, (-43.2, -25.2), (-9.8, -25.2), z0, zc,
                              door_spans=[(8.0, 9.8), (24.0, 25.8)])
    # Door shifted cleanly to far North end (11.1..12.2) so ajar door NEVER touches or blocks the left JupyterLab screen!
    add_partition(mg_arch, (-25.4, -37.8), (-25.4, -25.2), z0, zc, doors=[(11.1, 12.2, 2.25)], thickness=0.14)
    add_partition(mg_arch, (-10.0, -37.8), (-10.0, -25.2), z0, zc, doors=[(11.1, 12.2, 2.25)], thickness=0.14)
    # Recessed LED ceiling troffers along Central Gallery Corridor (int_05)
    for cx in (-38.0, -31.0, -24.0, -17.0, -10.0, -3.0, 4.0):
        add_ceiling_troffer(mg_arch, cx, -24.0, zc, sx=1.50, sy=0.36)

    _add_coffered_slat_ceiling(mg_arch, -25.0, -37.4, -10.4, -25.6, zc, along_x=False, pitch=0.52, led_strips=True)
    add_wall_screen(mg_furn, -10.14, -31.5, z0 + 2.85, 3.60, 1.15, math.pi * 0.5, "tex_dm_banner", frame_mat="gold")
    add_wall_screen(mg_furn, -10.14, -31.5, z0 + 1.50, 3.20, 1.35, math.pi * 0.5, "tex_dm_wb", frame_mat="steel")
    add_wall_screen(mg_furn, -10.14, -35.2, z0 + 1.95, 2.10, 1.18, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    add_wall_screen(mg_furn, -10.14, -28.4, z0 + 1.95, 2.10, 1.18, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    mg_furn.box(-12.2, -31.5, z0 + 0.54, 0.68, 1.10, 1.06, "oak")
    add_open_laptop(mg_furn, -12.2, -31.5, z0 + 1.07, -math.pi * 0.5)
    for gx in (-22.4, -18.6, -14.8):
        for gy in (-34.6, -28.6):
            _add_collab_pod(mg_furn, gx, gy, z0, rz=0.0, laptops=True)

    add_wall_screen(mg_furn, -25.54, -31.5, z0 + 2.05, 3.00, 1.65, math.pi * 0.5, "tex_dm_screen", frame_mat="black_metal")
    for gx in (-39.2, -34.2, -29.2):
        for gy in (-34.4, -28.6):
            _add_collab_pod(mg_furn, gx, gy, z0, rz=0.0, laptops=True)

    # =========================================================================
    # 5. GAME & ESPORTS LOUNGE (int_06: mesh ping-pong net, pool cues, RGB PCs & troffers!)
    # =========================================================================
    add_glass_storefront_wall(mg_arch, mg_glass, (-9.8, -25.2), (3.8, -25.2), z0, zc, door_spans=[(5.4, 7.6)])
    for tx in (-7.2, -2.8, 1.4):
        for ty in (-34.8, -28.6):
            add_ceiling_troffer(mg_arch, tx, ty, zc, sx=1.20, sy=0.60)
    add_billiards_table(mg_furn, -5.6, -32.2, z0, rz=0.0)
    add_ping_pong_table(mg_furn, 0.2, -32.2, z0, rz=0.0)
    # 4-Station Esports Gaming Desk w/ grounded steel legs, RGB PC towers, keyboards & mice
    mg_furn.box_mm(-9.75, -36.4, z0 + 0.72, -8.95, -27.2, z0 + 0.76, "black_metal")
    for ly in (-36.2, -33.2, -30.2, -27.4):
        mg_furn.cyl(-9.05, ly, z0 + 0.01, z0 + 0.72, 0.026, "black_metal", segs=8)
        mg_furn.cyl(-9.65, ly, z0 + 0.01, z0 + 0.72, 0.026, "black_metal", segs=8)
    for ey in (-35.2, -33.0, -30.8, -28.6):
        add_wall_screen(mg_furn, -9.66, ey, z0 + 1.18, 0.78, 0.44, -math.pi * 0.5, "tex_esports")
        mg_furn.box(-9.25, ey, z0 + 0.775, 0.16, 0.42, 0.018, "black_metal")
        mg_furn.box(-9.25, ey - 0.30, z0 + 0.775, 0.11, 0.07, 0.022, "steel")
        # Gaming PC tower w/ subtle gold LED accent strip
        mg_furn.box(-9.42, ey + 0.52, z0 + 1.00, 0.42, 0.21, 0.46, "black_metal")
        mg_furn.box(-9.20, ey + 0.52, z0 + 1.00, 0.012, 0.025, 0.38, "gold")
        add_curved_swivel_chair(mg_furn, -8.30, ey, z0, math.pi, mat_seat="fabric_navy")
    add_modular_sofa(mg_furn, -2.8, -36.6, z0, length=3.2, depth=0.88, rz=0.0, mat_key="fabric_char")

    # =========================================================================
    # 6. COMMUNITY KITCHEN (int_07: subway tile, recessed sink, appliances, pendants & footrest stools!)
    # =========================================================================
    mg_arch.box_mm(-25.2, -22.8, zc + 0.01, -10.4, -18.5, zc + 0.06, "ceiling")
    add_ceiling_troffer(mg_arch, -22.5, -20.6, zc, sx=1.20, sy=0.60)
    add_ceiling_troffer(mg_arch, -13.2, -20.6, zc, sx=1.20, sy=0.60)
    add_partition(mg_arch, (-25.2, -22.8), (-10.4, -22.8), z0, zc, doors=[(5.6, 7.8, 2.30)], thickness=0.14, add_doors=False)
    add_partition(mg_arch, (-25.2, -22.8), (-25.2, -18.5), z0, zc, doors=[], thickness=0.14)
    add_partition(mg_arch, (-10.4, -22.8), (-10.4, -18.5), z0, zc, doors=[], thickness=0.14)
    for x_a, x_b in ((-24.8, -20.2), (-15.8, -13.9)):
        mg_furn.box_mm(x_a + 0.04, -22.64, z0 + 0.01, x_b - 0.04, -22.10, z0 + 0.10, "black_metal")
        mg_furn.box_mm(x_a, -22.65, z0 + 0.10, x_b, -22.02, z0 + 0.88, "oak")
        mg_furn.box_mm(x_a, -22.66, z0 + 0.88, x_b, -21.98, z0 + 0.93, "quartz_white")
        mg_furn.box_mm(x_a, -22.66, z0 + 0.93, x_b, -22.60, z0 + 1.56, "tile_bath")
        mg_furn.box_mm(x_a, -22.65, z0 + 1.56, x_b, -22.25, z0 + 2.38, "white_gloss")
        n_d = max(2, int(round((x_b - x_a) / 0.65)))
        dw = (x_b - x_a) / n_d
        for k in range(n_d):
            dx = x_a + (k + 0.5) * dw
            mg_furn.box(dx, -22.00, z0 + 0.49, dw - 0.05, 0.025, 0.70, "white_gloss")
            mg_furn.cyl(dx + dw * 0.34, -21.97, z0 + 0.62, z0 + 0.78, 0.009, "steel", segs=8)
            mg_furn.box(dx, -22.23, z0 + 1.97, dw - 0.05, 0.025, 0.76, "oak")
            mg_furn.cyl(dx + dw * 0.34, -22.20, z0 + 1.66, z0 + 1.82, 0.009, "steel", segs=8)
    # Prominently visible recessed stainless kitchen sink + tall curved gooseneck faucet in East-center bay (int_07!)
    mg_furn.box_mm(-15.52, -22.52, z0 + 0.928, -14.62, -22.06, z0 + 0.946, "steel")
    mg_furn.box_mm(-15.44, -22.46, z0 + 0.942, -14.70, -22.12, z0 + 0.950, "black_metal")
    mg_furn.cyl(-15.07, -22.56, z0 + 0.93, z0 + 1.30, 0.018, "steel", segs=10)
    mg_furn.box(-15.07, -22.42, z0 + 1.29, 0.028, 0.28, 0.028, "steel")
    mg_furn.cyl(-15.07, -22.29, z0 + 1.21, z0 + 1.29, 0.015, "steel", segs=10)
    mg_furn.cyl(-14.82, -22.56, z0 + 0.93, z0 + 1.06, 0.020, "steel", segs=10)  # stainless soap dispenser
    # Countertop stainless microwave + coffee maker neatly on West-side counter
    mg_furn.box(-21.8, -22.34, z0 + 1.11, 0.56, 0.38, 0.34, "steel")         # stainless microwave
    mg_furn.box(-21.85, -22.14, z0 + 1.11, 0.36, 0.02, 0.24, "black_metal")  # microwave door glass
    mg_furn.box(-20.8, -22.34, z0 + 1.10, 0.24, 0.28, 0.34, "black_metal")   # coffee maker
    mg_furn.cyl(-20.8, -22.24, z0 + 0.94, z0 + 1.09, 0.07, "glass_int", segs=12)
    # Stainless range + chimney hood + French-door fridge
    mg_furn.box_mm(-13.8, -22.65, z0 + 0.01, -12.8, -21.96, z0 + 0.94, "steel")
    mg_furn.box_mm(-13.72, -22.56, z0 + 0.94, -12.88, -22.04, z0 + 0.96, "black_metal")
    for bx in (-13.52, -13.08):
        for by in (-22.42, -22.18):
            mg_furn.cyl(bx, by, z0 + 0.96, z0 + 0.98, 0.09, "bronze", segs=12)
    mg_furn.box(-13.30, -21.94, z0 + 0.50, 0.76, 0.025, 0.44, "black_metal")
    mg_furn.box(-13.30, -21.90, z0 + 0.78, 0.76, 0.025, 0.025, "steel")
    mg_furn.box_mm(-13.9, -22.65, z0 + 1.85, -12.7, -22.00, z0 + 2.15, "steel")
    mg_furn.box_mm(-13.55, -22.65, z0 + 2.15, -13.05, -22.25, zc, "steel")
    mg_furn.box_mm(-12.4, -22.65, z0 + 0.01, -11.35, -21.90, z0 + 1.98, "steel")
    mg_furn.box(-11.88, -21.89, z0 + 1.32, 0.018, 0.02, 1.18, "black_metal")
    mg_furn.cyl(-11.96, -21.85, z0 + 1.05, z0 + 1.65, 0.012, "steel", segs=8)
    mg_furn.cyl(-11.80, -21.85, z0 + 1.05, z0 + 1.65, 0.012, "steel", segs=8)
    mg_furn.box(-11.88, -21.89, z0 + 0.68, 0.96, 0.02, 0.02, "black_metal")
    mg_furn.box(-11.88, -21.85, z0 + 0.58, 0.70, 0.025, 0.025, "steel")
    # Central Quartz Baking Island + 4 Footrest Barstools + 3 Suspended Warm Glass Globe Pendants!
    mg_furn.box_mm(-20.2, -20.6, z0 + 0.01, -15.6, -19.6, z0 + 0.90, "oak")
    for ix in [-20.0 + k * 0.38 for k in range(12)]:
        mg_furn.box(ix, -19.59, z0 + 0.45, 0.05, 0.025, 0.84, "oak_dark")
        mg_furn.box(ix, -20.61, z0 + 0.45, 0.05, 0.025, 0.84, "oak_dark")
    mg_furn.box_mm(-20.3, -20.7, z0 + 0.90, -15.5, -19.5, z0 + 0.96, "quartz_white")
    for bx in (-19.4, -18.2, -17.0, -15.8):
        mg_furn.cyl(bx, -19.15, z0 + 0.01, z0 + 0.035, 0.16, "black_metal", segs=12)
        mg_furn.cyl(bx, -19.15, z0 + 0.035, z0 + 0.64, 0.024, "black_metal", segs=10)
        mg_furn.curved_arc_shell(bx, -19.15, z0 + 0.24, z0 + 0.27, 0.13, 0.16, 0.0, 2.0 * math.pi, "steel", segs=16)
        mg_furn.cyl(bx, -19.15, z0 + 0.64, z0 + 0.69, 0.18, "oak", segs=16)
    for px in (-19.4, -17.9, -16.4):
        mg_arch.cyl(px, -20.1, z0 + 2.55, zc, 0.010, "black_metal", segs=8)
        mg_arch.sphere(px, -20.1, z0 + 2.45, 0.13, 0.13, 0.13, "lamp_glow", segs=14, rings=10)

    # =========================================================================
    # 7. L1 CENTRAL ADA RESTROOMS (int_10 — WATERTIGHT 4-WALL SUBWAY TILE, RECESSED SINKS & OPEN ADA STALL!)
    # =========================================================================
    mg_arch.box_mm(-42.9, -22.8, z0 + 0.002, -25.8, -18.2, z0 + 0.014, "tile_floor")
    mg_arch.box_mm(-42.9, -22.8, zc + 0.01, -25.8, -18.2, zc + 0.06, "ceiling")
    for tx in (-40.6, -37.2, -31.8, -28.0):
        add_ceiling_troffer(mg_arch, tx, -20.6, zc, sx=1.20, sy=0.60)
    # Watertight perimeter walls closing 100% into exterior masonry (ZERO corner slit!)
    add_partition(mg_arch, (-42.9, -22.8), (-25.8, -22.8), z0, zc,
                  doors=[(0.7, 1.7, 2.25), (14.8, 15.8, 2.25)], thickness=0.14, mat_key="tile_bath")
    add_partition(mg_arch, (-34.4, -22.8), (-34.4, -18.2), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
    add_partition(mg_arch, (-42.9, -22.8), (-42.9, -18.2), z0, zc, doors=[], thickness=0.18, mat_key="tile_bath")
    # Solid tiled backing pier behind NE ADA toilet (X = -36.8..-34.4, Y = -18.65..-18.20) -> anchors rear grab bar cleanly!
    mg_arch.box_mm(-36.9, -18.65, z0, -34.4, -18.20, zc, "tile_bath")
    mg_arch.box_mm(-34.4, -18.65, z0, -31.8, -18.20, zc, "tile_bath")
    # Articulated shaker oak/quartz 3-sink vanities (ZERO Z-fighting!) + paper towel dispenser & waste bin!
    add_recessed_vanity(mg_furn, -38.9, -22.40, z0, length=2.6, rz=0.0, n_sinks=3)
    add_recessed_vanity(mg_furn, -30.2, -22.40, z0, length=2.6, rz=0.0, n_sinks=3)
    # Brushed stainless wall paper-towel dispensers & grounded stainless waste bins (BOTH ends -> visible in int_10!)
    mg_furn.box(-40.65, -22.64, z0 + 1.48, 0.34, 0.14, 0.44, "steel")
    mg_furn.box(-40.65, -22.48, z0 + 0.34, 0.36, 0.28, 0.66, "steel")
    mg_furn.box(-40.65, -22.48, z0 + 0.675, 0.30, 0.22, 0.015, "black_metal")
    # Prominently visible East-wall towel dispenser + grounded stainless waste bin right inside int_10 frame!
    mg_furn.box(-34.58, -21.82, z0 + 1.46, 0.14, 0.36, 0.46, "steel")
    mg_furn.box(-34.65, -21.82, z0 + 1.25, 0.02, 0.24, 0.03, "black_metal")  # towel slot
    mg_furn.box(-34.68, -21.82, z0 + 0.36, 0.30, 0.38, 0.70, "steel")
    mg_furn.box(-34.68, -21.82, z0 + 0.715, 0.24, 0.32, 0.018, "black_metal")
    # Floor-Pilastered Wide-Open ADA Toilet Stall (East side X = -36.8..-34.4, opening West toward camera for unobstructed view!)
    mg_arch.box_mm(-36.80, -20.84, z0 + 0.26, -34.48, -20.80, z0 + 2.02, "bronze")  # South stall privacy panel
    for py in (-20.82, -18.72):
        mg_arch.box(-36.82, py, z0 + 1.08, 0.06, 0.12, 2.16, "bronze")
        mg_arch.box(-36.82, py, z0 + 0.06, 0.08, 0.14, 0.12, "steel")                # stainless floor shoe
    mg_arch.box(-36.82, -19.77, z0 + 2.16, 0.05, 2.22, 0.05, "steel")                # continuous chrome headrail
    # Wide-open ADA stall door (swung 80 deg inward-South cleanly clear of toilet & grab bars!)
    mg_arch.box(-36.32, -20.68, z0 + 1.14, 0.92, 0.04, 1.72, "bronze", rz=0.14)
    # Sculpted hollow porcelain ADA toilet facing South (rz = pi -> wall_side=-1 mounts grab bar & TP cleanly onto solid tiled East wall X = -34.48!)
    add_sculpted_toilet(mg_furn, -35.02, -19.04, z0, rz=math.pi, ada=True, wall_side=-1)
    add_sculpted_toilet(mg_furn, -33.76, -19.04, z0, rz=math.pi, ada=True, wall_side=+1)
    add_sculpted_toilet(mg_furn, -27.5, -19.04, z0, rz=math.pi, ada=False)

    # =========================================================================
    # 8. CENTRAL 1F LAUNDRY ROOM (int_08 — ALL 12 MACHINES OFF WINDOWS!) & NORTH DINING LINK (int_09)
    # =========================================================================
    mg_arch.box_mm(-25.8, -17.8, zc + 0.01, -16.8, -3.5, zc + 0.06, "ceiling")
    for ly in (-14.8, -11.4, -8.0, -5.0):
        add_ceiling_troffer(mg_arch, -21.4, ly, zc, sx=1.20, sy=0.60)
    add_partition(mg_arch, (-16.8, -17.8), (-16.8, -3.5), z0, zc, doors=[(4.0, 5.8, 2.30)], thickness=0.14, add_doors=False)
    add_partition(mg_arch, (-25.8, -3.5), (-16.8, -3.5), z0, zc, doors=[], thickness=0.14)
    # Low utility bulkhead at X = -22.10 (leaves entire West window wall X = -26.4 100% open & sunlit!)
    mg_arch.box_mm(-22.22, -15.4, z0, -22.02, -5.6, z0 + 1.18, "drywall")
    mg_arch.box_mm(-22.26, -15.44, z0 + 1.18, -21.98, -5.56, z0 + 1.22, "quartz_white")
    for i in range(6):
        wy = -14.8 + i * 1.65
        add_front_load_washer(mg_furn, -17.25, wy, z0, rz=math.pi * 0.5)    # 6 washers on solid East wall facing West
        add_front_load_washer(mg_furn, -21.65, wy, z0, rz=-math.pi * 0.5)   # 6 dryers on utility bulkhead facing East
    # Central oak & quartz folding island between washer/dryer banks + woven laundry baskets + BoilerExpress wall kiosk!
    mg_furn.box_mm(-19.90, -14.8, z0 + 0.01, -19.00, -6.2, z0 + 0.88, "oak")
    mg_furn.box_mm(-19.94, -14.85, z0 + 0.88, -18.96, -6.15, z0 + 0.93, "quartz_white")
    for by in (-13.0, -10.4, -7.8):
        mg_furn.box(-19.45, by, z0 + 0.95, 0.50, 0.38, 0.02, "fabric_linen")
        mg_furn.box(-19.45, by - 0.18, z0 + 1.09, 0.50, 0.025, 0.26, "fabric_linen")
        mg_furn.box(-19.45, by + 0.18, z0 + 1.09, 0.50, 0.025, 0.26, "fabric_linen")
        mg_furn.box(-19.69, by, z0 + 1.09, 0.025, 0.36, 0.26, "fabric_linen")
        mg_furn.box(-19.21, by, z0 + 1.09, 0.025, 0.36, 0.26, "fabric_linen")
    add_wall_screen(mg_furn, -19.6, -3.64, z0 + 2.45, 3.20, 0.96, math.pi, "tex_laundry", frame_mat="gold")
    add_wall_screen(mg_furn, -21.8, -3.64, z0 + 1.48, 0.62, 0.44, math.pi, "tex_parcel", frame_mat="steel")

    # 1-Story Glazed North Dining Link to Hillenbrand Hall (graphical gold arrow + North glass doors!)
    _add_coffered_slat_ceiling(mg_arch, -19.8, 5.4, -5.2, 16.4, zc, along_x=False, pitch=0.45, led_strips=True)
    add_wall_screen(mg_furn, -12.8, 6.2, z0 + 3.05, 3.40, 0.85, math.pi, "tex_hlink", frame_mat="bronze")
    mg_arch.cyl(-14.2, 6.2, z0 + 3.48, zc, 0.015, "black_metal", segs=6)
    mg_arch.cyl(-11.4, 6.2, z0 + 3.48, zc, 0.015, "black_metal", segs=6)
    for ly in (8.8, 12.2, 15.6):
        _add_cafe_table(mg_furn, -17.6, ly, z0, r=0.44, chair_mat="fabric_sage")
        _add_cafe_table(mg_furn, -8.2, ly, z0, r=0.44, chair_mat="fabric_char")
    add_potted_plant(mg_furn, -18.8, 11.2, z0, scale=1.15, seed=31)
    add_potted_plant(mg_furn, -6.2, 14.5, z0, scale=1.15, seed=32)

    # =========================================================================
    # 9. ANGLED SW DIAGONAL WING: DATA MINE WEST CAPSTONE HALL (Fully populated!)
    # =========================================================================
    sw_rz = -math.pi * 0.25
    for u in (1.5, 6.0, 11.0, 16.0):
        for v in (-4.4, 4.4):
            sx, sy = sw_xy(u, v)
            _add_collab_pod(mg_furn, sx, sy, z0, rz=sw_rz, laptops=True)
    ax, ay = sw_xy(21.2, 0.0)
    add_modular_sofa(mg_furn, ax, ay, z0, length=3.0, depth=0.88, rz=sw_rz + math.pi * 0.5, mat_key="fabric_sage")
    for ex, ey, erz in ((46.6, -44.2, math.pi * 0.5), (-12.8, 16.8, math.pi), (-38.0, -18.6, math.pi)):
        add_wall_screen(mg_furn, ex, ey, z0 + 3.20, 0.52, 0.20, erz, "tex_exit", frame_mat="black_metal")

    return [mg_arch.finalize(), mg_glass.finalize(), mg_furn.finalize()]
