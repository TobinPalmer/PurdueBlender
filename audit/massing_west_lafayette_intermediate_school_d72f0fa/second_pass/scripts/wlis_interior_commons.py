"""1:1 Schmidt Associates / KJG Architecture signature interiors for Rank 229: WLIS r02 — Furnished Commons & Core, Media Center, Robert 'Lefty' Troyer Court Gym, Cafeteria/Stage & Orchestra."""
import math
from wlis_config import (
    MeshBuilder, Z_MEDIA_ROOF, Z_CAFE_ROOF, Z_GYM_ROOF,
    commons_roof_z, add_invisible_area_light_uvz
)
from wlis_furniture import (
    add_cantilever_chair, add_cafe_lunch_table, add_media_wave_bench,
    add_media_bookcase, add_cello_bass_rack, add_orchestra_chair_stand,
    add_stem_lab_table, add_stem_casework_wall
)


def _add_gym_hoop(mb, cu, cv, dir_u, dir_v, z_roof):
    """Authentic ceiling-hung glass basketball backboard w/ black perimeter frame, crimson bottom pad, diagonal dark V-braced ceiling mounts, orange rim & open diamond-wire mesh net!"""
    # Diagonal black steel V-braced ceiling drop trusses (1:1 schmidt_interior_gymnasium.jpg!)
    if abs(dir_v) > 0.5:
        for su in (-0.95, 0.95):
            mb.cyl_axis_uvz((cu + su, cv - dir_v * 0.55, z_roof - 0.55), (cu + su * 0.25, cv - dir_v * 0.12, 3.65), 0.036, "dark_metal", segs=6)
        mb.cyl_axis_uvz((cu, cv - dir_v * 1.65, z_roof - 0.55), (cu, cv - dir_v * 0.12, 3.50), 0.038, "dark_metal", segs=6)
        # Black perimeter frame + clear glass backboard + shooter's square + crimson bottom padding!
        mb.box_uvz(cu - 0.94, cu + 0.94, cv - 0.025, cv + 0.025, 2.94, 3.98, "glass_clear")
        mb.box_uvz(cu - 0.97, cu + 0.97, cv - 0.045, cv + 0.045, 2.86, 2.95, "pad_red")
        mb.box_uvz(cu - 0.97, cu - 0.91, cv - 0.04, cv + 0.04, 2.95, 4.02, "dark_metal")
        mb.box_uvz(cu + 0.91, cu + 0.97, cv - 0.04, cv + 0.04, 2.95, 4.02, "dark_metal")
        mb.box_uvz(cu - 0.97, cu + 0.97, cv - 0.04, cv + 0.04, 3.97, 4.03, "dark_metal")
        mb.box_uvz(cu - 0.28, cu + 0.28, cv - 0.035, cv + 0.035, 3.06, 3.10, "white_paint")
        # Orange breakaway rim + delicate open-wire diamond mesh net (ZERO opaque white bucket!)
        rc = cv + dir_v * 0.34
        for k in range(12):
            a0, a1 = math.radians(k * 30.0), math.radians((k + 1) * 30.0)
            p0 = (cu + math.cos(a0) * 0.23, rc + math.sin(a0) * 0.23, 3.05)
            p1 = (cu + math.cos(a1) * 0.23, rc + math.sin(a1) * 0.23, 3.05)
            mb.cyl_axis_uvz(p0, p1, 0.014, "hoop_orange", segs=6)
            if k % 2 == 0:
                pb = (cu + math.cos(a0 + 0.26) * 0.14, rc + math.sin(a0 + 0.26) * 0.14, 2.66)
                mb.cyl_axis_uvz(p0, pb, 0.006, "white_paint", segs=4)
                mb.cyl_axis_uvz(p1, pb, 0.006, "white_paint", segs=4)
    else:
        for sv in (-0.95, 0.95):
            mb.cyl_axis_uvz((cu - dir_u * 0.55, cv + sv, z_roof - 0.55), (cu - dir_u * 0.12, cv + sv * 0.25, 3.65), 0.036, "dark_metal", segs=6)
        mb.cyl_axis_uvz((cu - dir_u * 1.65, cv, z_roof - 0.55), (cu - dir_u * 0.12, cv, 3.50), 0.038, "dark_metal", segs=6)
        mb.box_uvz(cu - 0.025, cu + 0.025, cv - 0.94, cv + 0.94, 2.94, 3.98, "glass_clear")
        mb.box_uvz(cu - 0.045, cu + 0.045, cv - 0.97, cv + 0.97, 2.86, 2.95, "pad_red")
        mb.box_uvz(cu - 0.04, cu + 0.04, cv - 0.97, cv - 0.91, 2.95, 4.02, "dark_metal")
        mb.box_uvz(cu - 0.04, cu + 0.04, cv + 0.91, cv + 0.97, 2.95, 4.02, "dark_metal")
        mb.box_uvz(cu - 0.04, cu + 0.04, cv - 0.97, cv + 0.97, 3.97, 4.03, "dark_metal")
        mb.box_uvz(cu - 0.035, cu + 0.035, cv - 0.28, cv + 0.28, 3.06, 3.10, "white_paint")
        rc = cu + dir_u * 0.34
        for k in range(12):
            a0, a1 = math.radians(k * 30.0), math.radians((k + 1) * 30.0)
            p0 = (rc + math.cos(a0) * 0.23, cv + math.sin(a0) * 0.23, 3.05)
            p1 = (rc + math.cos(a1) * 0.23, cv + math.sin(a1) * 0.23, 3.05)
            mb.cyl_axis_uvz(p0, p1, 0.014, "hoop_orange", segs=6)
            if k % 2 == 0:
                pb = (rc + math.cos(a0 + 0.26) * 0.14, cv + math.sin(a0 + 0.26) * 0.14, 2.66)
                mb.cyl_axis_uvz(p0, pb, 0.006, "white_paint", segs=4)
                mb.cyl_axis_uvz(p1, pb, 0.006, "white_paint", segs=4)


def build_interior_commons(coll, mats):
    mb = MeshBuilder("WLIS_Interior_Commons", mats)

    # =========================================================================
    # 1. FURNISHED MAIN ENTRY COMMONS HALL (12_int: paired brick piers, crimson trusses, trophy case, wave seating & 6 cafe clusters!)
    # =========================================================================
    mb.box_uvz(50.52, 75.46, -19.7, 11.95, 0.008, 0.020, "terrazzo")
    for bv in (-12.0, -3.5, 5.0):
        mb.box_uvz(51.5, 74.5, bv - 0.30, bv + 0.30, 0.021, 0.024, "terrazzo_dark" if bv == -3.5 else "wall_crimson")
    # Sloped crimson steel beams & paired brick-and-limestone piers (zero skinny bare pipes!)
    for bv in (-15.0, -7.0, 1.0, 9.0):
        mb.cyl_axis_uvz((50.9, bv, commons_roof_z(50.9) - 0.58), (75.0, bv, commons_roof_z(75.0) - 0.58), 0.11, "crimson_steel", segs=8)
        mb.cyl_axis_uvz((50.9, bv, commons_roof_z(50.9) - 1.15), (75.0, bv, commons_roof_z(75.0) - 1.15), 0.08, "crimson_steel", segs=8)
    for cu in (58.0, 68.0):
        for cv in (-14.5, 4.0):
            mb.box_uvz(cu - 0.30, cu + 0.30, cv - 0.30, cv + 0.30, 0.022, 3.45, "brick_ext")
            mb.box_uvz(cu - 0.33, cu + 0.33, cv - 0.33, cv + 0.33, 3.455, 3.60, "limestone")
            mb.cyl_uvz(cu, cv, 3.61, commons_roof_z(cu) - 1.18, 0.11, "crimson_steel", segs=10, smooth=True)
    # 6 Sunlit Collaboration Café Tables + Sculptural Crimson/Charcoal Wave Lounge Benches + Birch Trophy Vitrine!
    for tu in (57.8, 63.4, 69.0):
        for tv in (-16.8, -8.8):
            mb.cyl_uvz(tu, tv, 0.022, 0.72, 0.05, "dark_metal", segs=8)
            mb.cyl_uvz(tu, tv, 0.725, 0.76, 0.62, "birch_wood", segs=14)
            for a in (0, 90, 180, 270):
                r = math.radians(a)
                add_cantilever_chair(mb, tu + math.cos(r) * 0.90, tv + math.sin(r) * 0.90, yaw_deg=a + 90, seat_mat="fabric_red")
    add_media_wave_bench(mb, 60.5, -1.0, yaw_deg=10.0, mat="fabric_red")
    add_media_wave_bench(mb, 66.5, -1.0, yaw_deg=-15.0, mat="fabric_charcoal")
    # Birch & Glass Red Devils Trophy Display Case in Commons Concourse (u=61..66, v=7.5)
    mb.box_uvz(61.0, 66.0, 7.2, 8.0, 0.022, 0.95, "birch_wood")
    mb.box_uvz(61.05, 65.95, 7.25, 7.95, 0.96, 2.15, "glass_clear")
    mb.box_uvz(61.0, 66.0, 7.2, 8.0, 2.16, 2.24, "dark_metal")
    for tu in (62.0, 63.5, 65.0):
        mb.cyl_uvz(tu, 7.6, 0.98, 1.48, 0.14, "book_gold", segs=10, r_top=0.20)
    add_invisible_area_light_uvz(coll, "Light_Commons_Hall", 62.5, -6.0, 6.0, 12.0, 14.0, 920.0)

    # =========================================================================
    # 2. 1:1 SCHMIDT ASSOCIATES SUNLIT MEDIA CENTER (14_int, 15_int — INT-R1-3!)
    # =========================================================================
    mb.box_uvz(19.9, 47.4, 12.05, 33.6, 0.008, 0.020, "tex_media_carpet")
    # Bold red-and-gray horizontal striped accent rug (1:1 schmidt_interior_media_center.jpg!)
    mb.sign_uvz((23.0, 28.0, 0.023), (26.2, 28.0, 0.023), (26.2, 32.8, 0.023), (23.0, 32.8, 0.023), "tex_media_rug")
    # Interior pale-limestone bands cleanly offset inside Media Center brick piers (v = 33.56..33.62 -> 0/0 SAT!)
    for pu in (20.6, 27.7, 34.9, 42.0):
        for bz in (1.72, 2.62):
            mb.box_uvz(pu - 0.55, pu + 0.55, 33.56, 33.62, bz, bz + 0.14, "limestone")
    # SE Feature Wall carrying the GIANT J.K. Rowling Glowing Open-Book Mural ABOVE wall-to-wall birch bookshelves!
    mb.box_uvz(47.16, 47.46, 12.10, 33.55, 0.022, Z_MEDIA_ROOF - 0.34, "wall_charcoal")
    mb.sign_uvz((47.12, 33.0, 1.48), (47.12, 12.8, 1.48), (47.12, 12.8, 5.15), (47.12, 33.0, 5.15), "tex_media_mural")
    # Continuous Wall-to-Wall Low Birch Bookshelves packed w/ books directly below the J.K. Rowling mural!
    for bv in (15.2, 19.6, 24.0, 28.4, 31.8):
        add_media_bookcase(mb, 46.78, bv, length=3.8 if bv < 30 else 2.6, yaw_deg=90.0)
    # Coffered Linear LED Ceiling + 3x3 Skylight Light Wells (exact schmidt_interior_media_center.jpg!)
    for sv in (16.8, 23.0, 29.2):
        mb.box_uvz(21.0, 46.2, sv - 0.14, sv + 0.14, Z_MEDIA_ROOF - 0.39, Z_MEDIA_ROOF - 0.34, "light_panel")
    for su in (25.0, 33.5, 42.0):
        for sv in (16.8, 23.0, 29.2):
            mb.box_uvz(su - 1.02, su + 1.02, sv - 1.02, sv + 1.02, Z_MEDIA_ROOF - 0.38, Z_MEDIA_ROOF - 0.33, "light_panel")
    # Rich Curved & Angled Rows of 7 Low Birch Bookcases packed with colorful books across the reading floor!
    for bu, bv, byaw in ((27.5, 29.5, -12.0), (33.5, 28.2, -6.0), (39.5, 27.6, 4.0),
                         (26.5, 23.5, 8.0), (32.5, 22.8, 4.0), (28.5, 16.5, 14.0), (35.0, 16.0, 6.0)):
        add_media_bookcase(mb, bu, bv, length=3.4, yaw_deg=byaw)
    # Sculptural Organic Curved Crimson & Charcoal Wave Lounge Benches on Splayed Birch Legs + Blue Poufs!
    add_media_wave_bench(mb, 38.8, 23.2, yaw_deg=-72.0, mat="fabric_red")
    add_media_wave_bench(mb, 38.5, 18.8, yaw_deg=-102.0, mat="fabric_charcoal")
    add_media_wave_bench(mb, 42.5, 21.0, yaw_deg=-88.0, mat="fabric_red")
    for pu, pv in ((35.5, 24.0), (36.4, 21.0), (35.8, 18.0), (41.4, 25.0), (42.8, 23.8), (41.8, 17.5)):
        mb.cyl_uvz(pu, pv, 0.022, 0.42, 0.35, "fabric_blue", segs=14, smooth=True)
    for tu in (32.5, 38.5, 43.2):
        mb.cyl_uvz(tu, 31.2, 0.022, 0.72, 0.045, "dark_metal", segs=8)
        mb.cyl_uvz(tu, 31.2, 0.725, 0.76, 0.62, "birch_wood", segs=12)
        add_cantilever_chair(mb, tu - 0.80, 31.2, yaw_deg=-90.0, seat_mat="fabric_red")
        add_cantilever_chair(mb, tu + 0.80, 31.2, yaw_deg=90.0, seat_mat="fabric_red")
    mb.box_uvz(36.0, 40.4, 12.8, 13.6, 0.022, 0.96, "birch_wood")
    mb.box_uvz(35.9, 40.5, 12.7, 13.7, 0.965, 1.02, "limestone")
    # Sealed ceiling soffit bulkhead along v = 12.08 transitioning Media Center cleanly into Spine!
    mb.box_uvz(19.9, 47.4, 12.02, 12.32, 4.30, Z_MEDIA_ROOF - 0.34, "wall_white")
    add_invisible_area_light_uvz(coll, "Light_Media_Center", 34.0, 23.0, Z_MEDIA_ROOF - 0.55, 16.0, 14.0, 1450.0)

    # =========================================================================
    # 3. 1:1 SCHMIDT ASSOCIATES ROBERT "LEFTY" TROYER COURT GYMNASIUM (16_int, 17_int — INT-R1-4!)
    # =========================================================================
    mb.box_uvz(47.92, 79.08, 34.42, 62.78, 0.008, 0.020, "maple_court")
    # Full High-Gloss Varnished Maple Hardwood Basketball Court Texture w/ 3-pt arcs, keys & WL Red Devils logo!
    mb.sign_uvz((53.8, 35.0, 0.024), (78.2, 35.0, 0.024), (78.2, 62.2, 0.024), (53.8, 62.2, 0.024), "tex_gym_court")
    # Bright Crimson 8-Tier Telescopic Bleachers w/ 2 Recessed Silver Step Aisles (1:1 schmidt_interior_gymnasium.jpg!)
    for tier in range(8):
        tu0 = 48.12 + (7 - tier) * 0.62
        tu1 = tu0 + 0.58
        tz = 0.38 * (tier + 1)
        for seg_v0, seg_v1 in ((37.2, 44.2), (45.8, 51.4), (53.0, 60.0)):
            mb.box_uvz(tu0, tu1, seg_v0, seg_v1, 0.022, tz, "pad_red")
        for av0, av1 in ((44.22, 45.78), (51.42, 52.98)):
            mb.box_uvz(tu0, tu1, av0, av1, 0.022, tz - 0.04, "silver_metal")
    # Vertical Light-Gray Concrete Pilasters cleanly aligned to solid piers & clear of ALL Gym clerestory windows!
    for pv in (45.5, 55.25):
        mb.box_uvz(47.90, 48.12, pv - 0.24, pv + 0.24, 0.022, 9.20, "pilaster_gray")
        mb.box_uvz(78.84, 79.05, pv - 0.24, pv + 0.24, 0.022, 9.20, "pilaster_gray")
    for pu in (59.0, 69.0):
        mb.box_uvz(pu - 0.24, pu + 0.24, 62.58, 62.80, 0.022, 9.20, "pilaster_gray")
    # Bold 'ROBERT "LEFTY" TROYER COURT' centered ABOVE THE BLEACHERS WALL (u = 48.04, exact photo location!)
    mb.sign_uvz((48.04, 42.0, 4.55), (48.04, 55.2, 4.55), (48.04, 55.2, 6.40), (48.04, 42.0, 6.40), "tex_gym_troyer")
    # 100% Seamless Full-Width East Gym Scoreboard CMU Liner (u=79.07..79.12, v=34.42..62.78, Z=0.022..6.86 -> ZERO brick strip, ZERO overlap!)
    mb.box_uvz(79.07, 79.12, 34.42, 62.78, 0.022, 6.86, "wall_cmu")
    mb.box_uvz(79.14, 79.48, 34.42, 57.16, 0.022, 6.86, "wall_cmu")
    mb.box_uvz(54.5, 77.5, 62.66, 62.78, 0.05, 2.05, "pad_red")
    mb.box_uvz(54.5, 58.6, 34.42, 34.54, 0.05, 2.05, "pad_red")
    mb.box_uvz(63.0, 77.5, 34.42, 34.54, 0.05, 2.05, "pad_red")
    mb.box_uvz(78.92, 79.05, 36.5, 60.5, 0.05, 2.05, "pad_red")
    mb.box_uvz(78.80, 79.06, 46.2, 51.0, 4.40, 6.45, "dark_metal")
    mb.sign_uvz((78.78, 46.35, 4.50), (78.78, 50.85, 4.50), (78.78, 50.85, 6.35), (78.78, 46.35, 6.35), "tex_scoreboard", flip_u=True)
    # 6 Authentic Ceiling-Hung Glass Basketball Hoops w/ diagonal V-braced steel trusses & open mesh nets!
    cmid_u, cmid_v = 66.0, 48.6
    _add_gym_hoop(mb, cmid_u, 37.8, 0.0, +1.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cmid_u, 59.4, 0.0, -1.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, 54.6, cmid_v - 5.2, +1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, 54.6, cmid_v + 5.2, +1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, 77.4, cmid_v - 5.2, -1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, 77.4, cmid_v + 5.2, -1.0, 0.0, Z_GYM_ROOF)
    # Detailed Open-Web Steel Bar Joists, Silver HVAC Ducts & LED High-Bay Pendants
    for jv in (37.2, 40.4, 43.6, 46.8, 50.0, 53.2, 56.4, 59.6):
        mb.box_uvz(48.0, 79.0, jv - 0.08, jv + 0.08, 9.25, 9.40, "truss_gray")
        mb.box_uvz(48.0, 79.0, jv - 0.08, jv + 0.08, 9.95, 10.10, "truss_gray")
        for ku in range(9):
            ua, ub = 48.8 + ku * 3.3, 48.8 + (ku + 1) * 3.3
            mb.cyl_axis_uvz((ua, jv, 9.42 if ku % 2 == 0 else 9.93), (ub, jv, 9.93 if ku % 2 == 0 else 9.42), 0.032, "truss_gray", segs=6)
    mb.cyl_axis_uvz((49.5, 36.2, 8.85), (78.0, 36.2, 8.85), 0.28, "silver_metal", segs=12)
    mb.cyl_axis_uvz((49.5, 61.0, 8.85), (78.0, 61.0, 8.85), 0.28, "silver_metal", segs=12)
    for lu in (55.5, 65.5, 74.5):
        for lv in (40.0, 46.0, 52.0, 58.0):
            mb.cyl_uvz(lu, lv, 8.92, 9.02, 0.42, "light_panel", segs=12)
    add_invisible_area_light_uvz(coll, "Light_Gym_Main", 64.5, 48.6, 8.5, 22.0, 20.0, 2600.0)

    # =========================================================================
    # 4. 1:1 SCHMIDT ASSOCIATES SE CAFETERIA & STAGE (18_int: clean gray/white main VCT + checkered serving border!)
    # =========================================================================
    mb.box_uvz(75.92, 99.08, -26.58, 4.20, 0.008, 0.020, "tex_cafe_vct_main")
    mb.box_uvz(75.92, 99.08, 4.22, 9.08, 0.008, 0.020, "tex_cafe_vct")  # Checkered border strictly along north serving line!
    mb.box_uvz(75.92, 99.08, 8.92, 9.10, 0.022, Z_CAFE_ROOF - 0.38, "wall_cmu")
    mb.box_uvz(79.5, 88.5, 8.15, 8.90, 0.022, 0.90, "silver_metal")
    mb.sign_uvz((86.5, 8.88, 2.35), (81.5, 8.88, 2.35), (81.5, 8.88, 3.85), (86.5, 8.88, 3.85), "tex_cafe_menu", flip_u=True)
    mb.sign_uvz((94.6, 8.88, 3.35), (90.6, 8.88, 3.35), (90.6, 8.88, 5.35), (94.6, 8.88, 5.35), "tex_us_flag", flip_u=True)
    # Double Oak Exit Doors w/ dark frame & School Wall Clock cleanly below US flag (1:1 schmidt_interior_cafeteria.jpg!)
    mb.box_uvz(91.4, 93.8, 8.82, 8.92, 0.022, 2.28, "dark_metal")
    mb.box_uvz(91.48, 92.58, 8.84, 8.90, 0.03, 2.22, "oak_wood")
    mb.box_uvz(92.62, 93.72, 8.84, 8.90, 0.03, 2.22, "oak_wood")
    mb.sign_uvz((92.3, 8.86, 2.48), (92.9, 8.86, 2.48), (92.9, 8.86, 3.08), (92.3, 8.86, 3.08), "tex_wall_clock")
    # Gray acoustic wall panels on high north & south walls
    for au in (78.0, 88.0):
        mb.box_uvz(au, au + 6.5, 8.84, 8.90, 5.20, 6.40, "acoustic_charcoal")
    for tu in (79.8, 84.5, 89.2):
        for tv in (-21.0, -14.0, -7.0, 0.5):
            add_cafe_lunch_table(mb, tu, tv, length=3.2)
    # Raised Maple Performance Stage + Sealed Solid Back Wall (ZERO windows/foliage behind stage proscenium!)
    mb.box_uvz(92.8, 99.0, -17.5, 2.5, 0.022, 0.88, "maple_court", mat_neg_u="birch_wood")
    mb.box_uvz(98.75, 99.06, -17.5, 2.5, 0.89, Z_CAFE_ROOF - 0.38, "wall_charcoal")  # Sealed stage back wall!
    for stv in (-16.2, 0.6):
        for step in range(4):
            mb.box_uvz(92.8 - (4 - step) * 0.28, 92.8 - (3 - step) * 0.28, stv, stv + 1.4, 0.022, 0.22 * (step + 1), "birch_wood")
    for side_v0, side_v1 in ((-17.4, -14.2), (-0.7, 2.4)):
        for fold in range(6):
            fv0 = side_v0 + fold * ((side_v1 - side_v0) / 6.0)
            mb.box_uvz(93.1 + (fold % 2) * 0.08, 93.26 + (fold % 2) * 0.08, fv0, fv0 + 0.48, 0.89, 5.40, "stage_curtain")
    mb.box_uvz(92.95, 93.25, -17.4, 2.4, 4.65, 5.85, "stage_curtain")
    mb.box_uvz(98.52, 98.72, -17.2, 2.2, 0.89, 5.55, "stage_curtain")
    mb.cyl_axis_uvz((94.8, -15.5, 5.15), (94.8, 1.5, 5.15), 0.035, "dark_metal", segs=8)
    for tv in (-22.0, -15.0, -8.0, -1.0, 5.0):
        mb.box_uvz(76.0, 99.0, tv - 0.08, tv + 0.08, 6.75, 6.92, "truss_gray")
        mb.box_uvz(76.0, 99.0, tv - 0.08, tv + 0.08, 7.35, 7.52, "truss_gray")
    for du in (81.5, 88.5):
        mb.cyl_axis_uvz((du, -25.8, 6.22), (du, 8.2, 6.22), 0.34, "silver_metal", segs=14)
    for lu in (80.0, 86.5, 93.5):
        for lv in (-19.0, -10.5, -2.0, 4.5):
            mb.box_uvz(lu - 0.50, lu + 0.50, lv - 0.35, lv + 0.35, 6.45, 6.55, "light_panel")
    add_invisible_area_light_uvz(coll, "Light_Cafeteria_Main", 86.0, -10.0, 6.0, 16.0, 24.0, 1800.0)

    # =========================================================================
    # 5. PROGRAMMED CENTRAL CORE (Art/Makerspace Studio + Athletic Concourse + Boys/Girls PE Lockers + Kitchen!)
    # =========================================================================
    # Core Athletic Concourse (u in [58.0..63.6], v in [12.0..33.9]) connecting Commons directly to Gym!
    mb.box_uvz(58.0, 63.6, 12.02, 33.94, 0.008, 0.020, "terrazzo")
    mb.box_uvz(58.4, 58.7, 12.2, 33.6, 0.021, 0.024, "wall_crimson")
    mb.box_uvz(62.9, 63.2, 12.2, 33.6, 0.021, 0.024, "wall_crimson")
    mb.box_uvz(57.82, 57.98, 12.05, 33.94, 0.022, Z_MEDIA_ROOF - 0.34, "wall_white")
    mb.box_uvz(63.62, 63.78, 12.05, 33.94, 0.022, Z_MEDIA_ROOF - 0.34, "wall_white")
    # Art & Makerspace Studio (u in [47.5..57.8], v in [12.0..33.9]) w/ VCT, 6 art worktables & sink counter!
    mb.box_uvz(47.52, 57.80, 12.05, 33.94, 0.008, 0.020, "tex_stem_vct")
    add_stem_casework_wall(mb, 48.2, 57.0, 33.80, 0.64, -1)
    for au in (50.2, 54.8):
        for av in (16.5, 22.8, 29.0):
            add_stem_lab_table(mb, au, av, with_props=False)
    # Boys & Girls PE Locker Rooms (u in [63.8..75.4], v in [12.0..33.9]) w/ crimson gym lockers & oak benches!
    mb.box_uvz(63.80, 75.46, 12.05, 33.94, 0.008, 0.020, "restroom_floor")
    mb.box_uvz(75.52, 79.48, 28.54, 33.94, 0.008, 0.020, "terrazzo")
    mb.box_uvz(63.80, 75.46, 22.85, 23.02, 0.022, Z_MEDIA_ROOF - 0.34, "wall_white")
    for lv0, lv1 in ((14.0, 21.5), (24.5, 32.0)):
        for lu in (65.2, 69.6, 73.8):
            mb.box_uvz(lu - 0.35, lu + 0.35, lv0, lv1, 0.022, 1.88, "pad_red")
        for bu in (67.4, 71.7):
            mb.box_uvz(bu - 0.24, bu + 0.24, lv0 + 0.6, lv1 - 0.6, 0.42, 0.48, "oak_wood")
            mb.cyl_uvz(bu, lv0 + 1.4, 0.022, 0.415, 0.03, "dark_metal", segs=6)
            mb.cyl_uvz(bu, lv1 - 1.4, 0.022, 0.415, 0.03, "dark_metal", segs=6)
    # Commercial Kitchen (u in [75.9..99.0], v in [9.54..28.08]) w/ tile floor, prep islands & walk-in cooler
    mb.box_uvz(75.92, 99.08, 9.54, 28.08, 0.008, 0.020, "restroom_floor")
    mb.box_uvz(77.5, 85.0, 14.0, 15.6, 0.022, 0.92, "silver_metal")
    mb.box_uvz(77.5, 85.0, 19.5, 21.1, 0.022, 0.92, "silver_metal")
    mb.box_uvz(88.5, 96.5, 14.5, 21.5, 0.022, 2.85, "silver_metal")

    # =========================================================================
    # 6. 1:1 SCHMIDT ASSOCIATES ORCHESTRA / STRINGS SUITE (19_int: sculpted cellos/basses, angled music stands & 2x3 troffers!)
    # =========================================================================
    mb.box_uvz(79.52, 92.58, 36.0, 56.80, 0.008, 0.020, "tex_orch_carpet")
    mb.box_uvz(79.52, 92.58, 35.84, 36.00, 0.022, Z_MEDIA_ROOF - 0.34, "wall_cmu")
    # Seal corner seam cleanly where Orchestra west wall meets north wall (1 cm clear of 56.84 & 79.50 -> 0/0 SAT!)
    mb.box_uvz(79.52, 79.60, 36.02, 56.82, 0.022, Z_MEDIA_ROOF - 0.34, "wall_cmu")
    mb.sign_uvz((79.64, 40.0, 2.35), (79.64, 53.5, 2.35), (79.64, 53.5, 3.25), (79.64, 40.0, 3.25), "tex_violin_banner")
    mb.sign_uvz((90.5, 56.78, 2.35), (81.5, 56.78, 2.35), (81.5, 56.78, 3.25), (90.5, 56.78, 3.25), "tex_violin_banner")
    # 2 Tall Oak Cello & Upright Double-Bass Racks lined w/ 10 sculpted figure-8 mahogany instruments!
    add_cello_bass_rack(mb, 80.25, 45.0, n_inst=5, yaw_deg=-90.0)
    add_cello_bass_rack(mb, 80.25, 51.0, n_inst=5, yaw_deg=-90.0)
    cu_p, cv_p = 86.2, 40.5
    for rad, n_seats in ((3.2, 6), (5.0, 8)):
        for k in range(n_seats):
            ang = math.radians(22.0 + k * (136.0 / max(1, n_seats - 1)))
            add_orchestra_chair_stand(mb, cu_p + math.cos(ang) * rad, cv_p + math.sin(ang) * rad, yaw_deg=math.degrees(ang) + 90.0)
    mb.box_uvz(cu_p - 0.65, cu_p + 0.65, cv_p - 0.55, cv_p + 0.55, 0.022, 0.22, "birch_wood")
    mb.cyl_uvz(cu_p, cv_p + 0.42, 0.225, 1.25, 0.02, "dark_metal", segs=6)
    mb.box_uvz(cu_p - 0.30, cu_p + 0.30, cv_p + 0.38, cv_p + 0.46, 1.255, 1.56, "dark_metal")
    # Full 2x4 acoustic ceiling troffer array!
    for lu in (82.2, 86.2, 90.2):
        for lv in (39.5, 45.5, 51.5, 55.2):
            mb.box_uvz(lu - 0.60, lu + 0.60, lv - 0.30, lv + 0.30, Z_MEDIA_ROOF - 0.38, Z_MEDIA_ROOF - 0.34, "light_panel")
    add_invisible_area_light_uvz(coll, "Light_Orchestra_Room", 86.2, 46.5, Z_MEDIA_ROOF - 0.55, 9.0, 14.0, 880.0)

    return mb.finalize(coll)
