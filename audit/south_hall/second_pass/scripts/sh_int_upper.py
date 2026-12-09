"""Walkable Upper Residential Floors (L2..L8) for South Hall (Rank 191):
Official Purdue Housing Single/Double/Triple rooms, stacked 7-story Corner Social Floor Lounges,
Floor Study & Music Practice Rooms, and Centralized Pod Restrooms."""
import math
from sh_core import FLOOR_Z, H_TYP, SLAB_T, MeshGroup, sw_xy
from sh_fixtures import (
    add_club_chair, add_curved_swivel_chair, add_dorm_bed, add_dorm_desk,
    add_glass_storefront_wall, add_modular_sofa, add_open_laptop, add_partition,
    add_potted_plant, add_recessed_vanity, add_sculpted_toilet, add_upright_piano,
    add_wall_screen, add_wardrobe,
)


def _furnish_double_room(mg, x0, x1, y0, y1, z0, door_on_north=True):
    """Official Purdue South Hall Double Room (3.55 m x 5.2 m, matched to purdue_sh_room_double.png)."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    # Carpeted room floor + Purdue Gold center woven rug
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, 1.45, 2.20, 0.010, "rug_gold")
    if door_on_north:
        # Twin flanking wardrobes near North entry; beds & desks toward sunlit South window!
        add_wardrobe(mg, x0 + 0.54, y1 - 0.52, z0, rz=math.pi)
        add_wardrobe(mg, x1 - 0.54, y1 - 0.52, z0, rz=math.pi)
        add_dorm_bed(mg, x0 + 0.64, y0 + 2.55, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_bed(mg, x1 - 0.64, y0 + 2.55, z0, rz=math.pi * 0.5, throw_mat="fabric_sage")
        add_dorm_desk(mg, x0 + 0.80, y0 + 0.66, z0, rz=0.0, chair_mat="fabric_char")
        add_dorm_desk(mg, x1 - 0.80, y0 + 0.66, z0, rz=0.0, chair_mat="fabric_char")
        add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.72, 0.72, -math.pi * 0.5, "tex_art", frame_mat="oak")
    else:
        add_wardrobe(mg, x0 + 0.54, y0 + 0.52, z0, rz=0.0)
        add_wardrobe(mg, x1 - 0.54, y0 + 0.52, z0, rz=0.0)
        add_dorm_bed(mg, x0 + 0.64, y1 - 2.55, z0, rz=-math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_bed(mg, x1 - 0.64, y1 - 2.55, z0, rz=-math.pi * 0.5, throw_mat="fabric_sage")
        add_dorm_desk(mg, x0 + 0.80, y1 - 0.66, z0, rz=math.pi, chair_mat="fabric_char")
        add_dorm_desk(mg, x1 - 0.80, y1 - 0.66, z0, rz=math.pi, chair_mat="fabric_char")
        add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.72, 0.72, -math.pi * 0.5, "tex_art", frame_mat="oak")


def _furnish_single_room(mg, x0, x1, y0, y1, z0, door_on_south=True):
    """Official Purdue South Hall Single Room (2.65 m x 5.2 m, matched to purdue_sh_room_single.png)."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, 1.15, 1.90, 0.010, "rug_gold")
    if door_on_south:
        add_wardrobe(mg, x0 + 0.56, y0 + 0.52, z0, rz=0.0)
        add_dorm_bed(mg, x0 + 0.66, y1 - 2.35, z0, rz=-math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_desk(mg, x1 - 0.72, y1 - 0.72, z0, rz=math.pi, chair_mat="fabric_sage")
        add_wall_screen(mg, x1 - 0.11, yc, z0 + 1.65, 0.68, 0.68, math.pi * 0.5, "tex_art", frame_mat="oak")
    else:
        add_wardrobe(mg, x0 + 0.56, y1 - 0.52, z0, rz=math.pi)
        add_dorm_bed(mg, x0 + 0.66, y0 + 2.35, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_desk(mg, x1 - 0.72, y0 + 0.72, z0, rz=0.0, chair_mat="fabric_sage")


def _furnish_triple_room(mg, x0, x1, y0, y1, z0):
    """Official Purdue South Hall Triple Room (5.5 m x 5.5 m, matched to purdue_sh_room_triple.png)."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, 2.20, 2.20, 0.010, "rug_gold")
    # 3 beds, 3 desks, 3 wardrobes arranged neatly around perimeter leaving spacious walkable center!
    add_dorm_bed(mg, x0 + 0.68, y0 + 2.80, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
    add_dorm_bed(mg, x1 - 0.68, y0 + 2.80, z0, rz=math.pi * 0.5, throw_mat="fabric_sage")
    add_dorm_bed(mg, xc, y0 + 0.70, z0, rz=0.0, throw_mat="fabric_char")
    add_dorm_desk(mg, x0 + 0.85, y1 - 0.75, z0, rz=math.pi, chair_mat="fabric_char")
    add_dorm_desk(mg, x1 - 0.85, y1 - 0.75, z0, rz=math.pi, chair_mat="fabric_char")
    add_dorm_desk(mg, xc, y0 + 1.95, z0, rz=0.0, chair_mat="fabric_sage")
    add_wardrobe(mg, x0 + 0.52, y1 - 2.30, z0, rz=-math.pi * 0.5)
    add_wardrobe(mg, x1 - 0.52, y1 - 2.30, z0, rz=math.pi * 0.5)
    add_wardrobe(mg, xc - 1.25, y1 - 0.45, z0, rz=math.pi)
    add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.82, 0.82, -math.pi * 0.5, "tex_art", frame_mat="oak")


def _add_coffee_table(mg, cx, cy, z0, sx, sy, rz=0.0):
    ca, sa = math.cos(rz), math.sin(rz)
    mg.box(cx, cy, z0 + 0.40, sx, sy, 0.05, "oak", rz=rz)
    for lx in (-sx * 0.42, sx * 0.42):
        for ly in (-sy * 0.38, sy * 0.38):
            mg.cyl(cx + ca * lx - sa * ly, cy + sa * lx + ca * ly, z0 + 0.01, z0 + 0.38, 0.024, "black_metal", segs=8)


def _furnish_corner_lounge(mg, z0, zc, full_detail=True):
    """Furnish stacked 7-story Limestone-Framed Corner Social Floor Lounges visible from exterior & interior!"""
    # 1. SE Corner Social Lounge (X = 39.2 .. 47.0, Y = -52.6 .. -44.2) — Iconic corner glass bay!
    mg.box_mm(39.4, -52.4, z0 + 0.004, 46.8, -44.4, z0 + 0.015, "carpet_room")
    mg.box(43.2, -48.6, z0 + 0.018, 3.8, 3.2, 0.010, "rug_gold")
    add_modular_sofa(mg, 43.2, -50.6, z0, length=2.8, depth=0.88, rz=0.0, mat_key="fabric_sage")
    add_modular_sofa(mg, 41.2, -48.2, z0, length=2.4, depth=0.88, rz=-math.pi * 0.5, mat_key="fabric_char")
    _add_coffee_table(mg, 43.4, -48.4, z0, 1.35, 0.72, rz=0.0)
    add_club_chair(mg, 45.4, -48.2, z0, math.pi, mat_key="fabric_sage")
    if full_detail:
        # Slatted oak ceiling accent & drum pendant + 65" Smart TV on West lounge wall + window study bar!
        for yy in (-51.6, -50.6, -49.6, -48.6, -47.6, -46.6, -45.6):
            mg.box_mm(39.8, yy - 0.03, zc - 0.12, 46.6, yy + 0.03, zc, "oak")
        mg.cyl(43.4, -48.4, zc - 0.42, zc, 0.012, "black_metal", segs=6)
        mg.cyl(43.4, -48.4, zc - 0.62, zc - 0.42, 0.36, "white_gloss", segs=16)
        mg.cyl(43.4, -48.4, zc - 0.63, zc - 0.61, 0.32, "lamp_glow", segs=14)
        add_wall_screen(mg, 39.24, -48.4, z0 + 1.55, 1.75, 1.00, -math.pi * 0.5, "tex_lobby_tv")
        # Window-side study bar along East glass
        mg.box_mm(46.2, -47.2, z0 + 0.86, 46.8, -44.6, z0 + 0.90, "oak")
        for sy in (-46.6, -45.6):
            mg.cyl(45.7, sy, z0 + 0.01, z0 + 0.62, 0.025, "black_metal", segs=8)
            mg.cyl(45.7, sy, z0 + 0.62, z0 + 0.67, 0.17, "oak", segs=12)
        add_potted_plant(mg, 46.2, -51.8, z0, scale=1.05, seed=41)

    # 2. NE Corner Social Lounge (X = 39.6 .. 47.0, Y = -41.0 .. -35.2)
    add_modular_sofa(mg, 43.2, -36.6, z0, length=2.6, depth=0.86, rz=math.pi, mat_key="fabric_sage")
    _add_coffee_table(mg, 43.2, -38.4, z0, 1.25, 0.68, rz=0.0)
    add_club_chair(mg, 41.2, -38.5, z0, 0.0, mat_key="fabric_char")

    # 3. North Courtyard Atrium Bay Lounge (X = 0.8 .. 6.2, Y = -23.0 .. -16.0)
    add_modular_sofa(mg, 3.5, -17.2, z0, length=2.6, depth=0.86, rz=math.pi, mat_key="fabric_sage")
    _add_coffee_table(mg, 3.5, -19.2, z0, 1.30, 0.68, rz=0.0)
    add_club_chair(mg, 1.8, -19.4, z0, -0.4, mat_key="fabric_char")
    add_club_chair(mg, 5.2, -19.4, z0, math.pi + 0.4, mat_key="fabric_sage")

    # 4. SW Diagonal Wing Apex Lounge (visible through 45-deg end glass wall!)
    ax, ay = sw_xy(20.6, 0.0)
    sw_rz = -math.pi * 0.25
    add_modular_sofa(mg, ax, ay, z0, length=2.8, depth=0.86, rz=sw_rz + math.pi * 0.5, mat_key="fabric_sage")
    tx, ty = sw_xy(18.6, 0.0)
    _add_coffee_table(mg, tx, ty, z0, 1.25, 0.68, rz=sw_rz + math.pi * 0.5)
    c1x, c1y = sw_xy(18.4, -2.6)
    c2x, c2y = sw_xy(18.4, 2.6)
    add_club_chair(mg, c1x, c1y, z0, sw_rz + math.pi * 0.25, mat_key="fabric_char")
    add_club_chair(mg, c2x, c2y, z0, sw_rz - math.pi * 0.25, mat_key="fabric_sage")

    # 5. North Residential Leg North Apex Lounge (X = -20.0 .. -8.2, Y = 0.2 .. 4.4 — visible through North 7-story glass!)
    mg.box(-14.2, 2.4, z0 + 0.015, 7.6, 3.4, 0.010, "rug_gold")
    add_modular_sofa(mg, -14.2, 1.2, z0, length=3.2, depth=0.88, rz=0.0, mat_key="fabric_sage")
    _add_coffee_table(mg, -14.2, 2.8, z0, 1.45, 0.72, rz=0.0)
    add_club_chair(mg, -17.0, 2.6, z0, -0.35, mat_key="fabric_char")
    add_club_chair(mg, -11.4, 2.6, z0, math.pi + 0.35, mat_key="fabric_sage")


def build_upper_floors(M, coll, root):
    mg_arch = MeshGroup("SH_Int_Upper_Architecture", M, coll, root)
    mg_glass = MeshGroup("SH_Int_Upper_InteriorGlass", M, coll, root)
    mg_hero = MeshGroup("SH_Int_Upper_HeroFurnishings", M, coll, root)
    mg_lounge = MeshGroup("SH_Int_Upper_CornerLounges", M, coll, root)

    for fi in range(1, 8):  # L2 (fi=1) through L8 (fi=7)
        z0 = FLOOR_Z[fi]
        zc = z0 + H_TYP - SLAB_T - 0.04  # 2.728 m clear ceiling height (zero overlap with slab above!)
        is_hero = (fi in (1, 4))  # Hero full walkable interiors on L2 and L5!

        # Ceiling soffits & carpeted double-loaded corridors on ALL 7 upper floors
        mg_arch.box_mm(4.5, -44.2, z0 + 0.002, 46.8, -41.4, z0 + 0.012, "carpet_corr")
        mg_arch.box_mm(-43.2, -29.8, z0 + 0.002, 15.2, -26.8, z0 + 0.012, "carpet_corr")
        mg_arch.box_mm(-18.2, -26.8, z0 + 0.002, -15.2, 4.4, z0 + 0.012, "carpet_corr")

        # Elevator Lobby Core & Shaft Doors on every floor
        mg_arch.box_mm(6.0, -36.5, z0, 11.4, -34.2, zc, "drywall")
        for ex in (7.4, 10.0):
            mg_arch.box(ex, -36.55, z0 + 1.12, 1.18, 0.08, 2.22, "steel")

        # Corridor partition walls separating East Wing rooms & SE/NE Corner Lounges
        add_partition(mg_arch, (39.0, -52.8), (39.0, -44.2), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, (39.0, -41.4), (39.0, -34.0), z0, zc, doors=[], thickness=0.14)

        # North Residential Leg corridor & room partitions + North Apex Lounge backing wall (eliminates hollow see-through!)
        add_partition(mg_arch, (-18.2, -18.0), (-18.2, -0.2), z0, zc, doors=[(4.0, 5.0, 2.15), (11.5, 12.5, 2.15)], thickness=0.14, add_doors=False)
        add_partition(mg_arch, (-15.0, -18.0), (-15.0, -0.2), z0, zc, doors=[(4.0, 5.0, 2.15), (11.5, 12.5, 2.15)], thickness=0.14, add_doors=False)
        add_partition(mg_arch, (-25.6, -0.2), (-18.2, -0.2), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, (-15.0, -0.2), (-7.8, -0.2), z0, zc, doors=[], thickness=0.14)
        for ny in (-14.0, -10.0, -6.0):
            add_partition(mg_arch, (-25.6, ny), (-18.2, ny), z0, zc, doors=[], thickness=0.12)
            add_partition(mg_arch, (-15.0, ny), (-7.8, ny), z0, zc, doors=[], thickness=0.12)

        # Angled SW Diagonal Wing corridor & room partitions + SW Apex Lounge backing wall (eliminates hollow SW glass!)
        add_partition(mg_arch, sw_xy(2.0, -1.5), sw_xy(16.0, -1.5), z0, zc, doors=[(3.0, 4.0, 2.15), (9.0, 10.0, 2.15)], thickness=0.14, add_doors=False)
        add_partition(mg_arch, sw_xy(2.0, 1.5), sw_xy(16.0, 1.5), z0, zc, doors=[(3.0, 4.0, 2.15), (9.0, 10.0, 2.15)], thickness=0.14, add_doors=False)
        add_partition(mg_arch, sw_xy(16.0, -8.5), sw_xy(16.0, -1.5), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, sw_xy(16.0, 1.5), sw_xy(16.0, 8.5), z0, zc, doors=[], thickness=0.14)
        for u in (6.5, 11.2):
            add_partition(mg_arch, sw_xy(u, -8.5), sw_xy(u, -1.5), z0, zc, doors=[], thickness=0.12)
            add_partition(mg_arch, sw_xy(u, 1.5), sw_xy(u, 8.5), z0, zc, doors=[], thickness=0.12)

        # Furnish ALL 7 stacked Corner Social Lounges (hero detail on L2 & L5, full sofas/tables on all 7!)
        _furnish_corner_lounge(mg_lounge, z0, zc, full_detail=is_hero)

        if not is_hero:
            # Clean corridor & room demising walls on non-hero floors (L3, L4, L6, L7, L8)
            add_partition(mg_arch, (16.0, -44.2), (39.0, -44.2), z0, zc,
                          doors=[(1.4, 2.35, 2.15), (8.6, 9.55, 2.15), (15.8, 16.75, 2.15)], thickness=0.14, add_doors=False)
            add_partition(mg_arch, (16.0, -41.4), (39.0, -41.4), z0, zc,
                          doors=[(1.4, 2.35, 2.15), (8.6, 9.55, 2.15), (15.8, 16.75, 2.15)], thickness=0.14, add_doors=False)
            add_partition(mg_arch, (-42.0, -29.8), (-10.0, -29.8), z0, zc,
                          doors=[(2.0, 2.95, 2.15), (12.0, 12.95, 2.15), (22.0, 22.95, 2.15)], thickness=0.14, add_doors=False)
            add_partition(mg_arch, (-42.0, -26.8), (-10.0, -26.8), z0, zc,
                          doors=[(6.0, 7.0, 2.15), (18.0, 19.0, 2.15)], thickness=0.14, add_doors=False)
            for rx in (19.6, 23.2, 26.8, 30.4, 34.0):
                add_partition(mg_arch, (rx, -52.8), (rx, -44.2), z0, zc, doors=[], thickness=0.12)
            continue

        # =====================================================================
        # HERO WALKABLE FLOORS (L2 & L5): FULL ROOMS, STUDY, MUSIC & RESTROOMS
        # =====================================================================
        # 1. East Wing South Row: 6 Official Double Rooms (X = 16.2..39.0, 3.80 m each!)
        dbl_xs = [16.2 + k * 3.80 for k in range(7)]  # 6 bays: 16.2..39.0
        s_doors = [(k * 3.80 + 1.42, k * 3.80 + 2.38, 2.15) for k in range(6)]
        add_partition(mg_arch, (16.2, -44.2), (39.0, -44.2), z0, zc, doors=s_doors, thickness=0.14)
        for k in range(6):
            rx0, rx1 = dbl_xs[k], dbl_xs[k + 1]
            if k > 0:
                add_partition(mg_arch, (rx0, -52.8), (rx0, -44.2), z0, zc, doors=[], thickness=0.12)
            _furnish_double_room(mg_hero, rx0, rx1, -52.8, -44.4, z0, door_on_north=True)
            # Corridor room plaque next to each door
            add_wall_screen(mg_hero, rx0 + 1.12, -44.10, z0 + 1.48, 0.24, 0.16, 0.0, "tex_plaque", frame_mat="bronze")

        # 2. East Wing North Row: 4 Official Single Rooms (X = 16.2..27.0) + Study Room + Music Practice Room
        sng_xs = [16.2 + k * 2.70 for k in range(5)]  # 4 single rooms: 16.2..27.0
        n_doors = [(k * 2.70 + 0.90, k * 2.70 + 1.85, 2.15) for k in range(4)]
        add_partition(mg_arch, (16.2, -41.4), (27.0, -41.4), z0, zc, doors=n_doors, thickness=0.14)
        for k in range(4):
            rx0, rx1 = sng_xs[k], sng_xs[k + 1]
            if k > 0:
                add_partition(mg_arch, (rx0, -41.4), (rx0, -34.0), z0, zc, doors=[], thickness=0.12)
            _furnish_single_room(mg_hero, rx0, rx1, -41.2, -34.0, z0, door_on_south=True)
        add_partition(mg_arch, (27.0, -41.4), (27.0, -34.0), z0, zc, doors=[], thickness=0.14)

        # Floor Quiet Study Room (X = 27.0 .. 33.0, Y = -41.4 .. -34.0) w/ glass storefront front!
        add_glass_storefront_wall(mg_arch, mg_glass, (27.0, -41.4), (33.0, -41.4), z0, zc, door_spans=[(2.3, 3.5)])
        add_partition(mg_arch, (33.0, -41.4), (33.0, -34.0), z0, zc, doors=[], thickness=0.14)
        mg_hero.box_mm(27.2, -41.2, z0 + 0.002, 32.8, -34.2, z0 + 0.012, "carpet_room")
        mg_hero.box(30.0, -37.6, z0 + 0.74, 2.60, 1.15, 0.04, "oak")
        for sx in (29.2, 30.8):
            add_curved_swivel_chair(mg_hero, sx, -38.9, z0, math.pi * 0.5, mat_seat="fabric_sage")
            add_curved_swivel_chair(mg_hero, sx, -36.3, z0, -math.pi * 0.5, mat_seat="fabric_char")
            add_open_laptop(mg_hero, sx, -37.9, z0 + 0.76, 0.0)
            add_open_laptop(mg_hero, sx, -37.3, z0 + 0.76, math.pi)
        add_wall_screen(mg_hero, 27.14, -37.6, z0 + 1.50, 2.40, 1.20, -math.pi * 0.5, "tex_dm_wb", frame_mat="steel")

        # Floor Music Practice Room (X = 33.0 .. 39.0, Y = -41.4 .. -34.0) w/ Upright Piano & Dense Acoustic Wood Slats!
        add_partition(mg_arch, (33.0, -41.4), (39.0, -41.4), z0, zc, doors=[(2.4, 3.4, 2.15)], thickness=0.14)
        mg_hero.box_mm(33.2, -41.2, z0 + 0.002, 38.8, -34.2, z0 + 0.012, "carpet_room")
        mg_hero.box(36.0, -36.4, z0 + 0.016, 2.8, 2.4, 0.010, "rug_gold")
        # Dense architectural acoustic oak vertical wall slats on East wall
        for sy in [-40.6 + k * 0.42 for k in range(14)]:
            mg_hero.box_mm(38.78, sy - 0.035, z0 + 0.22, 38.86, sy + 0.035, zc - 0.18, "oak")
        add_upright_piano(mg_hero, 36.0, -35.2, z0, rz=math.pi)
        # Music stand w/ grounded 3-leg tripod base & sheet music + framed art + acoustic lounge chair
        mg_hero.cyl(34.4, -36.8, z0 + 0.06, z0 + 1.15, 0.015, "black_metal", segs=8)
        for ta in (0.0, 2.09, 4.19):
            mg_hero.box(34.4 + math.cos(ta) * 0.14, -36.8 + math.sin(ta) * 0.14, z0 + 0.03, 0.28, 0.024, 0.024, "black_metal", rz=ta)
        mg_hero.box(34.4, -36.8, z0 + 1.18, 0.48, 0.025, 0.34, "black_metal", rz=0.3)
        add_wall_screen(mg_hero, 33.14, -37.2, z0 + 1.62, 0.85, 0.85, -math.pi * 0.5, "tex_art", frame_mat="oak")
        add_club_chair(mg_hero, 34.4, -38.8, z0, math.pi * 0.35, mat_key="fabric_sage")

        # 3. Central Spine South Row: Official Hero Triple Room + Flanking Double Rooms
        # Hero Triple Room (X = -24.2 .. -18.2, Y = -37.6 .. -29.8, 6.0 m x 7.8 m!)
        add_partition(mg_arch, (-38.2, -29.8), (-10.6, -29.8), z0, zc,
                      doors=[(1.6, 2.55, 2.15), (9.2, 10.15, 2.15), (16.5, 17.5, 2.15), (23.6, 24.55, 2.15)],
                      thickness=0.14)
        for rx in (-31.2, -27.7, -24.2, -18.2, -14.4):
            add_partition(mg_arch, (rx, -37.8), (rx, -29.8), z0, zc, doors=[], thickness=0.12)
        _furnish_triple_room(mg_hero, -24.2, -18.2, -37.6, -30.0, z0)
        _furnish_double_room(mg_hero, -31.2, -27.7, -37.6, -30.0, z0, door_on_north=True)
        _furnish_double_room(mg_hero, -27.7, -24.2, -37.6, -30.0, z0, door_on_north=True)
        _furnish_double_room(mg_hero, -18.2, -14.4, -37.6, -30.0, z0, door_on_north=True)
        _furnish_double_room(mg_hero, -14.4, -10.6, -37.6, -30.0, z0, door_on_north=True)

        # 4. Central Spine North Row: Centralized Pod Community & Private Restrooms (X = -35.0 .. -27.2, Y = -26.8 .. -18.8)
        mg_arch.box_mm(-35.0, -26.8, z0 + 0.002, -27.2, -18.7, z0 + 0.014, "tile_floor")
        add_partition(mg_arch, (-35.0, -26.8), (-27.2, -26.8), z0, zc, doors=[(3.2, 4.3, 2.18)], thickness=0.14, mat_key="tile_bath")
        add_partition(mg_arch, (-35.0, -26.8), (-35.0, -18.6), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
        add_partition(mg_arch, (-27.2, -26.8), (-27.2, -18.6), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
        # Floating quartz vanity w/ 3D recessed sinks + wide-open unobstructed ADA stall & toilet!
        add_recessed_vanity(mg_hero, -33.2, -26.42, z0, length=2.6, rz=0.0, n_sinks=3)
        add_sculpted_toilet(mg_hero, -33.5, -19.6, z0, rz=math.pi, ada=True)
        add_sculpted_toilet(mg_hero, -29.0, -19.6, z0, rz=math.pi, ada=False)
        mg_arch.box_mm(-31.2, -21.0, z0 + 0.28, -31.16, -18.8, z0 + 2.02, "steel")

    return [mg_arch.finalize(), mg_glass.finalize(), mg_hero.finalize(), mg_lounge.finalize()]
