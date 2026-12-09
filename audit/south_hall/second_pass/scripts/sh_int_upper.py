"""Walkable Upper Residential Floors (L2..L8) for South Hall (Rank 191, r02):
100% full-footprint partitioned wings across all 7 upper stories, pier-aligned portrait windows,
official Purdue Single/Double/Triple rooms, unique L2 Corner Lounge media, Music Room & Pod Restrooms."""
import math
from sh_core import FLOOR_Z, H_TYP, SLAB_T, MeshGroup, sw_xy
from sh_fixtures import (
    add_ceiling_troffer, add_club_chair, add_curved_swivel_chair, add_dorm_bed,
    add_dorm_desk, add_flush_light, add_glass_storefront_wall, add_modular_sofa,
    add_open_laptop, add_partition, add_potted_plant, add_recessed_vanity,
    add_sculpted_toilet, add_upright_piano, add_wall_screen, add_wardrobe,
)


def _add_coffee_table(mg, cx, cy, z0, sx, sy, rz=0.0):
    ca, sa = math.cos(rz), math.sin(rz)
    mg.box(cx, cy, z0 + 0.40, sx, sy, 0.05, "oak", rz=rz)
    for lx in (-sx * 0.42, sx * 0.42):
        for ly in (-sy * 0.38, sy * 0.38):
            mg.cyl(cx + ca * lx - sa * ly, cy + sa * lx + ca * ly, z0 + 0.01, z0 + 0.38, 0.024, "black_metal", segs=8)


def _furnish_double_room(mg, x0, x1, y0, y1, z0, zc, door_on_north=True):
    """Official Purdue South Hall Double Room aligned strictly between masonry piers (ZERO sliced windows!)."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, min(1.30, (x1 - x0) - 1.50), 2.10, 0.010, "rug_gold")
    add_flush_light(mg, xc, yc, zc, r=0.22)
    if door_on_north:
        add_wardrobe(mg, x0 + 0.54, y1 - 0.52, z0, rz=math.pi)
        add_wardrobe(mg, x1 - 0.54, y1 - 0.52, z0, rz=math.pi)
        add_dorm_bed(mg, x0 + 0.62, y0 + 2.65, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_bed(mg, x1 - 0.62, y0 + 2.65, z0, rz=math.pi * 0.5, throw_mat="fabric_sage")
        add_dorm_desk(mg, x0 + 0.78, y0 + 0.72, z0, rz=0.0, chair_mat="fabric_char")
        add_dorm_desk(mg, x1 - 0.78, y0 + 0.72, z0, rz=0.0, chair_mat="fabric_char")
        add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.72, 0.72, -math.pi * 0.5, "tex_art", frame_mat="oak")
    else:
        add_wardrobe(mg, x0 + 0.54, y0 + 0.52, z0, rz=0.0)
        add_wardrobe(mg, x1 - 0.54, y0 + 0.52, z0, rz=0.0)
        add_dorm_bed(mg, x0 + 0.62, y1 - 2.65, z0, rz=-math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_bed(mg, x1 - 0.62, y1 - 2.65, z0, rz=-math.pi * 0.5, throw_mat="fabric_sage")
        add_dorm_desk(mg, x0 + 0.78, y1 - 0.72, z0, rz=math.pi, chair_mat="fabric_char")
        add_dorm_desk(mg, x1 - 0.78, y1 - 0.72, z0, rz=math.pi, chair_mat="fabric_char")
        add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.72, 0.72, -math.pi * 0.5, "tex_art", frame_mat="oak")


def _furnish_single_room(mg, x0, x1, y0, y1, z0, zc, door_on_south=True):
    """Official Purdue South Hall Single Room (8'6\" x 16'11\")."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, 1.15, 1.90, 0.010, "rug_gold")
    add_flush_light(mg, xc, yc, zc, r=0.20)
    if door_on_south:
        add_wardrobe(mg, x0 + 0.56, y0 + 0.52, z0, rz=0.0)
        add_dorm_bed(mg, x0 + 0.64, y1 - 2.35, z0, rz=-math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_desk(mg, x1 - 0.72, y1 - 0.74, z0, rz=math.pi, chair_mat="fabric_sage")
        add_wall_screen(mg, x1 - 0.11, yc, z0 + 1.65, 0.68, 0.68, math.pi * 0.5, "tex_art", frame_mat="oak")
    else:
        add_wardrobe(mg, x0 + 0.56, y1 - 0.52, z0, rz=math.pi)
        add_dorm_bed(mg, x0 + 0.64, y0 + 2.35, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
        add_dorm_desk(mg, x1 - 0.72, y0 + 0.74, z0, rz=0.0, chair_mat="fabric_sage")


def _furnish_triple_room(mg, x0, x1, y0, y1, z0, zc):
    """Official Purdue South Hall Triple Room (18'0\" x 18'1\") w/ ceiling flush lights & zero brick corners."""
    xc = 0.5 * (x0 + x1)
    yc = 0.5 * (y0 + y1)
    mg.box_mm(x0 + 0.12, y0 + 0.12, z0 + 0.002, x1 - 0.12, y1 - 0.12, z0 + 0.012, "carpet_room")
    mg.box(xc, yc, z0 + 0.016, 2.20, 2.20, 0.010, "rug_gold")
    add_flush_light(mg, xc - 1.2, yc, zc, r=0.22)
    add_flush_light(mg, xc + 1.2, yc, zc, r=0.22)
    add_dorm_bed(mg, x0 + 0.68, y0 + 2.80, z0, rz=math.pi * 0.5, throw_mat="fabric_navy")
    add_dorm_bed(mg, x1 - 0.68, y0 + 2.80, z0, rz=math.pi * 0.5, throw_mat="fabric_sage")
    add_dorm_bed(mg, xc, y0 + 0.72, z0, rz=0.0, throw_mat="fabric_char")
    add_dorm_desk(mg, x0 + 0.85, y1 - 0.75, z0, rz=math.pi, chair_mat="fabric_char")
    add_dorm_desk(mg, x1 - 0.85, y1 - 0.75, z0, rz=math.pi, chair_mat="fabric_char")
    add_dorm_desk(mg, xc, y0 + 1.98, z0, rz=0.0, chair_mat="fabric_sage")
    add_wardrobe(mg, x0 + 0.52, y1 - 2.30, z0, rz=-math.pi * 0.5)
    add_wardrobe(mg, x1 - 0.52, y1 - 2.30, z0, rz=math.pi * 0.5)
    add_wardrobe(mg, xc - 1.25, y1 - 0.45, z0, rz=math.pi)
    add_wall_screen(mg, x0 + 0.11, yc, z0 + 1.65, 0.82, 0.82, -math.pi * 0.5, "tex_art", frame_mat="oak")


def _furnish_corner_lounge(mg, z0, zc, full_detail=True):
    """Furnish all 5 stacked 7-story Limestone-Framed Corner Social Floor Lounges w/ unique Floor 2 TV!"""
    mg.box_mm(41.25, -52.6, z0 + 0.004, 47.2, -44.4, z0 + 0.015, "carpet_room")
    mg.box(44.2, -48.6, z0 + 0.018, 3.6, 3.2, 0.010, "rug_gold")
    add_modular_sofa(mg, 44.2, -50.8, z0, length=2.8, depth=0.88, rz=0.0, mat_key="fabric_sage")
    add_modular_sofa(mg, 42.2, -48.2, z0, length=2.4, depth=0.88, rz=-math.pi * 0.5, mat_key="fabric_char")
    _add_coffee_table(mg, 44.3, -48.5, z0, 1.35, 0.72, rz=0.0)
    add_club_chair(mg, 46.1, -48.2, z0, math.pi, mat_key="fabric_sage")
    if full_detail:
        # Curated coffee table props (open hardcover book, ceramic coffee mug & folded laptop -> lived-in lounge!)
        mg.box(44.05, -48.55, z0 + 0.44, 0.28, 0.22, 0.032, "fabric_navy", rz=0.18)
        mg.box(44.05, -48.55, z0 + 0.46, 0.25, 0.19, 0.012, "white_gloss", rz=0.18)
        mg.cyl(44.58, -48.42, z0 + 0.425, z0 + 0.52, 0.044, "white_gloss", segs=12)
        mg.cyl(44.58, -48.42, z0 + 0.515, z0 + 0.522, 0.036, "oak_dark", segs=10)
        add_open_laptop(mg, 44.55, -48.66, z0 + 0.425, 0.22)
        for yy in (-51.8, -50.8, -49.8, -48.8, -47.8, -46.8, -45.8):
            mg.box_mm(41.4, yy - 0.03, zc - 0.12, 47.0, yy + 0.03, zc, "oak")
        mg.cyl(44.3, -48.5, zc - 0.42, zc, 0.012, "black_metal", segs=8)
        mg.cyl(44.3, -48.5, zc - 0.62, zc - 0.42, 0.36, "white_gloss", segs=20)
        mg.cyl(44.3, -48.5, zc - 0.63, zc - 0.61, 0.32, "lamp_glow", segs=18)
        add_wall_screen(mg, 41.26, -48.4, z0 + 1.55, 1.78, 1.00, -math.pi * 0.5, "tex_lounge_tv")
        mg.box_mm(46.5, -47.2, z0 + 0.86, 47.1, -44.6, z0 + 0.90, "oak")
        for sy in (-46.6, -45.6):
            mg.cyl(46.0, sy, z0 + 0.01, z0 + 0.62, 0.025, "black_metal", segs=8)
            mg.cyl(46.0, sy, z0 + 0.62, z0 + 0.67, 0.17, "oak", segs=14)
        add_potted_plant(mg, 46.4, -52.0, z0, scale=1.05, seed=41)

    add_modular_sofa(mg, 44.2, -36.6, z0, length=2.6, depth=0.86, rz=math.pi, mat_key="fabric_sage")
    _add_coffee_table(mg, 44.2, -38.4, z0, 1.25, 0.68, rz=0.0)
    add_club_chair(mg, 42.2, -38.5, z0, 0.0, mat_key="fabric_char")

    add_modular_sofa(mg, 3.5, -17.2, z0, length=2.6, depth=0.86, rz=math.pi, mat_key="fabric_sage")
    _add_coffee_table(mg, 3.5, -19.2, z0, 1.30, 0.68, rz=0.0)
    add_club_chair(mg, 1.8, -19.4, z0, -0.4, mat_key="fabric_char")
    add_club_chair(mg, 5.2, -19.4, z0, math.pi + 0.4, mat_key="fabric_sage")

    ax, ay = sw_xy(20.6, 0.0)
    sw_rz = -math.pi * 0.25
    add_modular_sofa(mg, ax, ay, z0, length=2.8, depth=0.86, rz=sw_rz + math.pi * 0.5, mat_key="fabric_sage")
    tx, ty = sw_xy(18.6, 0.0)
    _add_coffee_table(mg, tx, ty, z0, 1.25, 0.68, rz=sw_rz + math.pi * 0.5)
    c1x, c1y = sw_xy(18.4, -2.6)
    c2x, c2y = sw_xy(18.4, 2.6)
    add_club_chair(mg, c1x, c1y, z0, sw_rz + math.pi * 0.25, mat_key="fabric_char")
    add_club_chair(mg, c2x, c2y, z0, sw_rz - math.pi * 0.25, mat_key="fabric_sage")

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

    PIER_XS = [4.09 + k * 3.3674 for k in range(12)]  # 11 pier-aligned bays: 4.09 .. 41.13

    for fi in range(1, 8):
        z0 = FLOOR_Z[fi]
        zc = z0 + H_TYP - SLAB_T + 0.005       # Partitions seal flush into slab underside (ZERO 4 cm ceiling daylight gap!)
        z_cl = z0 + H_TYP - SLAB_T - 0.005     # Flush ceiling lights & oak ceiling baffles sit right below slab underside
        is_hero = (fi in (1, 4))

        mg_arch.box_mm(4.1, -44.2, z0 + 0.002, 47.0, -41.4, z0 + 0.012, "carpet_corr")
        mg_arch.box_mm(-44.0, -29.8, z0 + 0.002, 15.6, -26.8, z0 + 0.012, "carpet_corr")
        mg_arch.box_mm(-18.2, -26.8, z0 + 0.002, -15.0, 4.4, z0 + 0.012, "carpet_corr")
        for cx in (8.0, 16.0, 24.0, 32.0, 40.0):
            add_flush_light(mg_arch, cx, -42.8, z_cl, r=0.18)
        for cx in (-38.0, -28.0, -18.0, -8.0, 4.0):
            add_flush_light(mg_arch, cx, -28.3, z_cl, r=0.18)

        mg_arch.box_mm(6.0, -36.5, z0, 11.4, -34.2, zc, "drywall")
        for ex in (7.4, 10.0):
            mg_arch.box(ex, -36.55, z0 + 1.12, 1.18, 0.08, 2.22, "steel")

        add_partition(mg_arch, (41.13, -53.2), (41.13, -44.2), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, (41.13, -41.4), (41.13, -33.6), z0, zc, doors=[], thickness=0.14)

        # North Residential Leg: West partitions on exact West piers (-14.17,-10.60,-7.03,-3.47,+0.08)
        # & East partitions on exact East piers (-14.57,-11.36,-8.16,-4.96,-1.76) -> ZERO blocked windows!
        nl_doors = [(4.0, 5.0, 2.15), (11.5, 12.5, 2.15)] if is_hero else []
        add_partition(mg_arch, (-18.2, -18.0), (-18.2, 0.08), z0, zc, doors=nl_doors, thickness=0.14, add_doors=False)
        add_partition(mg_arch, (-15.0, -18.0), (-15.0, -1.76), z0, zc, doors=nl_doors, thickness=0.14, add_doors=False)
        add_partition(mg_arch, (-25.9, 0.08), (-18.2, 0.08), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, (-15.0, -1.76), (-7.6, -1.76), z0, zc, doors=[], thickness=0.14)
        for ny in (-14.17, -10.60, -7.03, -3.47):
            add_partition(mg_arch, (-25.9, ny), (-18.2, ny), z0, zc, doors=[], thickness=0.12)
        for ny in (-14.57, -11.36, -8.16, -4.96):
            add_partition(mg_arch, (-15.0, ny), (-7.6, ny), z0, zc, doors=[], thickness=0.12)

        sw_doors = [(3.0, 4.0, 2.15), (9.0, 10.0, 2.15)] if is_hero else []
        add_partition(mg_arch, sw_xy(1.5, -1.5), sw_xy(16.0, -1.5), z0, zc, doors=sw_doors, thickness=0.14, add_doors=False)
        add_partition(mg_arch, sw_xy(1.5, 1.5), sw_xy(16.0, 1.5), z0, zc, doors=sw_doors, thickness=0.14, add_doors=False)
        add_partition(mg_arch, sw_xy(16.0, -8.8), sw_xy(16.0, -1.5), z0, zc, doors=[], thickness=0.14)
        add_partition(mg_arch, sw_xy(16.0, 1.5), sw_xy(16.0, 8.8), z0, zc, doors=[], thickness=0.14)
        for u in (5.2, 8.8, 12.4):
            add_partition(mg_arch, sw_xy(u, -8.8), sw_xy(u, -1.5), z0, zc, doors=[], thickness=0.12)
            add_partition(mg_arch, sw_xy(u, 1.5), sw_xy(u, 8.8), z0, zc, doors=[], thickness=0.12)

        _furnish_corner_lounge(mg_lounge, z0, z_cl, full_detail=is_hero)

        if not is_hero:
            # Non-hero floors (L3,L4,L6,L7,L8): continuous opaque corridor walls (ZERO grass/sky see-through sightlines!)
            add_partition(mg_arch, (4.09, -44.2), (41.13, -44.2), z0, zc, doors=[], thickness=0.14, add_doors=False)
            for rx in PIER_XS[1:-1]:
                add_partition(mg_arch, (rx, -53.2), (rx, -44.2), z0, zc, doors=[], thickness=0.12)
            add_partition(mg_arch, (11.4, -41.4), (41.13, -41.4), z0, zc, doors=[], thickness=0.14, add_doors=False)
            for rx in (16.2, 19.6, 23.2, 26.8, 30.4, 34.0, 37.6):
                add_partition(mg_arch, (rx, -41.4), (rx, -33.6), z0, zc, doors=[], thickness=0.12)
            add_partition(mg_arch, (-43.2, -29.8), (15.4, -29.8), z0, zc, doors=[], thickness=0.14, add_doors=False)
            add_partition(mg_arch, (-43.2, -26.8), (15.4, -26.8), z0, zc, doors=[], thickness=0.14, add_doors=False)
            for rx in (-38.0, -34.4, -30.8, -27.2, -23.6, -20.0, -16.4, -12.8, -9.2, -5.6, -2.0, 8.0, 11.8):
                add_partition(mg_arch, (rx, -38.2), (rx, -29.8), z0, zc, doors=[], thickness=0.12)
            for rx in (-39.81, -36.56, -33.31, -30.06, -26.81, -6.0, -2.0, 8.0, 11.8):
                add_partition(mg_arch, (rx, -26.8), (rx, -18.5), z0, zc, doors=[], thickness=0.12)
            continue

        # HERO WALKABLE FLOORS (L2 & L5): 100% FULL-FOOTPRINT FURNISHED SUITES
        s_doors = [(k * 3.3674 + 1.22, k * 3.3674 + 2.16, 2.15) for k in range(11)]
        add_partition(mg_arch, (4.09, -44.2), (41.13, -44.2), z0, zc, doors=s_doors, thickness=0.14)
        for k in range(11):
            rx0, rx1 = PIER_XS[k], PIER_XS[k + 1]
            if k > 0:
                add_partition(mg_arch, (rx0, -53.2), (rx0, -44.2), z0, zc, doors=[], thickness=0.12)
            _furnish_double_room(mg_hero, rx0, rx1, -53.0, -44.4, z0, z_cl, door_on_north=True)
            add_wall_screen(mg_hero, rx0 + 0.94, -44.10, z0 + 1.48, 0.24, 0.16, 0.0, "tex_plaque", frame_mat="bronze")

        sng_xs = [16.2 + k * 2.70 for k in range(5)]
        n_doors = [(k * 2.70 + 0.90, k * 2.70 + 1.85, 2.15) for k in range(4)]
        add_partition(mg_arch, (16.2, -41.4), (27.0, -41.4), z0, zc, doors=n_doors, thickness=0.14)
        for k in range(4):
            rx0, rx1 = sng_xs[k], sng_xs[k + 1]
            if k > 0:
                add_partition(mg_arch, (rx0, -41.4), (rx0, -33.6), z0, zc, doors=[], thickness=0.12)
            _furnish_single_room(mg_hero, rx0, rx1, -41.2, -33.8, z0, z_cl, door_on_south=True)
        add_partition(mg_arch, (27.0, -41.4), (27.0, -33.6), z0, zc, doors=[], thickness=0.14)

        add_glass_storefront_wall(mg_arch, mg_glass, (27.0, -41.4), (33.0, -41.4), z0, zc, door_spans=[(2.3, 3.5)])
        add_partition(mg_arch, (33.0, -41.4), (33.0, -33.6), z0, zc, doors=[], thickness=0.14)
        mg_hero.box_mm(27.2, -41.2, z0 + 0.002, 32.8, -33.8, z0 + 0.012, "carpet_room")
        add_ceiling_troffer(mg_arch, 30.0, -37.6, z_cl, sx=1.20, sy=0.60)
        mg_hero.box(30.0, -37.6, z0 + 0.74, 2.60, 1.15, 0.04, "oak")
        for sx in (29.2, 30.8):
            add_curved_swivel_chair(mg_hero, sx, -38.9, z0, math.pi * 0.5, mat_seat="fabric_sage")
            add_curved_swivel_chair(mg_hero, sx, -36.3, z0, -math.pi * 0.5, mat_seat="fabric_char")
            add_open_laptop(mg_hero, sx, -37.9, z0 + 0.76, 0.0)
            add_open_laptop(mg_hero, sx, -37.3, z0 + 0.76, math.pi)
        add_wall_screen(mg_hero, 27.14, -37.6, z0 + 1.50, 2.40, 1.20, -math.pi * 0.5, "tex_dm_wb", frame_mat="steel")

        # Floor Music Practice Room (visible acoustic oak slats on West & North walls + sheet music facing camera!)
        add_partition(mg_arch, (33.0, -41.4), (41.13, -41.4), z0, zc, doors=[(3.4, 4.4, 2.15)], thickness=0.14)
        mg_hero.box_mm(33.2, -41.2, z0 + 0.002, 40.95, -33.8, z0 + 0.012, "carpet_room")
        mg_hero.box(35.8, -37.2, z0 + 0.016, 3.2, 2.8, 0.010, "rug_gold")
        add_flush_light(mg_arch, 36.8, -37.2, z_cl, r=0.28)
        # Acoustic oak wall slats on East wall AND prominently visible West wall flanking the upright piano!
        for sy in [-40.6 + k * 0.44 for k in range(14)]:
            mg_hero.box_mm(40.92, sy - 0.035, z0 + 0.22, 41.00, sy + 0.035, z_cl - 0.18, "oak")
        for sy in (-40.6, -40.2, -38.7, -38.3, -36.1, -35.7, -35.3, -34.9, -34.5):
            mg_hero.box_mm(33.10, sy - 0.035, z0 + 0.18, 33.17, sy + 0.035, z_cl - 0.14, "oak")
        add_upright_piano(mg_hero, 33.42, -37.2, z0, rz=-math.pi * 0.5)
        mg_hero.cyl(36.2, -36.2, z0 + 0.06, z0 + 1.15, 0.015, "black_metal", segs=8)
        for ta in (0.0, 2.09, 4.19):
            mg_hero.box(36.2 + math.cos(ta) * 0.14, -36.2 + math.sin(ta) * 0.14, z0 + 0.03, 0.28, 0.024, 0.024, "black_metal", rz=ta)
        # Sheet music stand angled directly toward int_13 camera (39.4, -39.6) so 'HAIL PURDUE!' reads crisply!
        add_wall_screen(mg_hero, 36.2, -36.2, z0 + 1.18, 0.52, 0.36, -2.38, "tex_sheet_music", frame_mat="black_metal")
        add_wall_screen(mg_hero, 33.16, -39.45, z0 + 1.62, 0.85, 0.85, -math.pi * 0.5, "tex_art", frame_mat="oak")
        add_club_chair(mg_hero, 38.2, -38.6, z0, math.pi * 0.75, mat_key="fabric_sage")

        add_partition(mg_arch, (-43.2, -29.8), (3.5, -29.8), z0, zc,
                      doors=[(1.6, 2.55, 2.15), (9.2, 10.15, 2.15), (21.5, 22.5, 2.15), (30.5, 31.45, 2.15), (38.5, 39.45, 2.15)],
                      thickness=0.14)
        for rx in (-39.2, -35.2, -31.2, -27.7, -24.2, -18.2, -14.4, -10.6, -6.8, -3.0, 0.8):
            add_partition(mg_arch, (rx, -38.2), (rx, -29.8), z0, zc, doors=[], thickness=0.12)
        _furnish_triple_room(mg_hero, -24.2, -18.2, -38.0, -30.0, z0, z_cl)
        for a, b in ((-43.2, -39.2), (-39.2, -35.2), (-35.2, -31.2), (-31.2, -27.7), (-27.7, -24.2),
                     (-18.2, -14.4), (-14.4, -10.6), (-10.6, -6.8), (-6.8, -3.0)):
            _furnish_double_room(mg_hero, a, b, -38.0, -30.0, z0, z_cl, door_on_north=True)

        # Pod Restroom aligned strictly to exact Central Spine North brick piers (-36.56 .. -26.81 -> ZERO blocked windows!)
        mg_arch.box_mm(-36.56, -26.8, z0 + 0.002, -26.81, -18.5, z0 + 0.014, "tile_floor")
        add_partition(mg_arch, (-43.07, -26.8), (-26.81, -26.8), z0, zc, doors=[(2.0, 2.95, 2.15), (11.4, 12.5, 2.18)], thickness=0.14, mat_key="tile_bath")
        add_partition(mg_arch, (-36.56, -26.8), (-36.56, -18.5), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
        add_partition(mg_arch, (-26.81, -26.8), (-26.81, -18.5), z0, zc, doors=[], thickness=0.14, mat_key="tile_bath")
        add_recessed_vanity(mg_hero, -33.0, -26.40, z0, length=2.6, rz=0.0, n_sinks=3)
        add_sculpted_toilet(mg_hero, -35.6, -19.04, z0, rz=math.pi, ada=True, wall_side=+1)
        add_sculpted_toilet(mg_hero, -29.0, -19.04, z0, rz=math.pi, ada=False)
        mg_arch.box_mm(-32.0, -20.8, z0 + 0.28, -31.96, -18.6, z0 + 2.02, "bronze")
        for a, b in ((-43.07, -39.81), (-39.81, -36.56), (-6.8, -3.0), (-3.0, 0.8), (8.0, 11.8)):
            add_partition(mg_arch, (a, -26.8), (a, -18.5), z0, zc, doors=[], thickness=0.12)
            _furnish_double_room(mg_hero, a, b, -26.6, -18.6, z0, z_cl, door_on_north=False)
        # NE step corner room (11.8..15.6) stops strictly at y1 = -20.15 (>= 0.57 m inside Y = -19.58 exterior brick wall!)
        add_partition(mg_arch, (11.8, -26.8), (11.8, -18.6), z0, zc, doors=[], thickness=0.12)
        _furnish_double_room(mg_hero, 11.8, 15.6, -26.6, -20.15, z0, z_cl, door_on_north=False)
        for ny0, ny1 in ((-14.17, -10.60), (-10.60, -7.03), (-7.03, -3.47)):
            _furnish_single_room(mg_hero, -25.8, -18.3, ny0, ny1, z0, z_cl, door_on_south=False)
        for ny0, ny1 in ((-14.57, -11.36), (-11.36, -8.16), (-8.16, -4.96)):
            _furnish_single_room(mg_hero, -14.9, -7.7, ny0, ny1, z0, z_cl, door_on_south=False)

    return [mg_arch.finalize(), mg_glass.finalize(), mg_hero.finalize(), mg_lounge.finalize()]
