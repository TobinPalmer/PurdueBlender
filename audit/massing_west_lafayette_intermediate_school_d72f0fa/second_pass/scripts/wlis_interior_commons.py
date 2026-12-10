"""Monumental signature interiors for Rank 229: WLIS — Sloped Commons, Sunlit Media Center (J.K. Rowling mural), Robert 'Lefty' Troyer Court Gym, Cafeteria & Performance Stage, and Orchestra Room."""
import math
from wlis_config import (
    MeshBuilder, Z_MEDIA_ROOF, Z_CAFE_ROOF, Z_GYM_ROOF,
    commons_roof_z, add_invisible_area_light_uvz
)
from wlis_furniture import (
    add_cantilever_chair, add_cafe_lunch_table, add_media_wave_bench,
    add_media_bookcase, add_cello_bass_rack, add_orchestra_chair_stand
)


def _add_gym_hoop(mb, cu, cv, dir_u, dir_v, z_roof):
    """Ceiling-hung glass basketball backboard with crimson lower padding, orange rim & steel drop-frame."""
    # Overhead steel support frame down from roof trusses
    mb.cyl_uvz(cu - dir_u * 0.45, cv - dir_v * 0.45, 3.55, z_roof - 0.45, 0.045, "truss_gray", segs=6)
    mb.cyl_axis_uvz((cu - dir_u * 0.45, cv - dir_v * 0.45, 3.55), (cu, cv, 3.55), 0.045, "truss_gray", segs=6)
    # Glass backboard (1.83 m wide x 1.07 m tall) + silver rim + bright crimson bottom pad!
    if abs(dir_v) > 0.5:
        mb.box_uvz(cu - 0.92, cu + 0.92, cv - 0.03, cv + 0.03, 2.92, 3.98, "glass_clear")
        mb.box_uvz(cu - 0.95, cu + 0.95, cv - 0.045, cv + 0.045, 2.86, 2.94, "pad_red")
        mb.box_uvz(cu - 0.95, cu + 0.95, cv - 0.04, cv + 0.04, 3.98, 4.03, "alum_frame")
        # Orange steel hoop rim & white net cone
        rc = cv + dir_v * 0.34
        mb.cyl_uvz(cu, rc, 3.03, 3.07, 0.23, "hoop_orange", segs=12)
        mb.cyl_uvz(cu, rc, 2.66, 3.02, 0.14, "white_paint", segs=10, r_top=0.22)
    else:
        mb.box_uvz(cu - 0.03, cu + 0.03, cv - 0.92, cv + 0.92, 2.92, 3.98, "glass_clear")
        mb.box_uvz(cu - 0.045, cu + 0.045, cv - 0.95, cv + 0.95, 2.86, 2.94, "pad_red")
        mb.box_uvz(cu - 0.04, cu + 0.04, cv - 0.95, cv + 0.95, 3.98, 4.03, "alum_frame")
        rc = cu + dir_u * 0.34
        mb.cyl_uvz(rc, cv, 3.03, 3.07, 0.23, "hoop_orange", segs=12)
        mb.cyl_uvz(rc, cv, 2.66, 3.02, 0.14, "white_paint", segs=10, r_top=0.22)


def build_interior_commons(coll, mats):
    mb = MeshBuilder("WLIS_Interior_Commons", mats)

    # =========================================================================
    # 1. SLOPED SILVER-METAL COMMONS & KALWALL ENTRY HALL (u in [50.5, 75.5], v in [-19.7, +11.6])
    # =========================================================================
    mb.box_uvz(50.52, 75.46, -19.7, 11.95, 0.008, 0.020, "terrazzo")
    mb.box_uvz(54.0, 74.5, -12.0, -11.6, 0.021, 0.024, "wall_crimson")
    # Sloped interior steel beams & structural crimson columns
    for bv in (-15.0, -7.0, 1.0, 9.0):
        mb.cyl_axis_uvz((50.9, bv, commons_roof_z(50.9) - 0.65), (75.0, bv, commons_roof_z(75.0) - 0.65), 0.12, "crimson_steel", segs=8)
    for cu in (58.0, 68.0):
        for cv in (-14.5, 4.0):
            mb.cyl_uvz(cu, cv, 0.022, commons_roof_z(cu) - 0.72, 0.14, "crimson_steel", segs=10, smooth=True)
    # Sunlit collaboration round tables & crimson chairs inside the storefront window bay
    for tu in (57.8, 63.4, 69.0):
        mb.cyl_uvz(tu, -17.0, 0.022, 0.72, 0.05, "dark_metal", segs=8)
        mb.cyl_uvz(tu, -17.0, 0.725, 0.76, 0.62, "birch_wood", segs=14)
        for a in (0, 90, 180, 270):
            r = math.radians(a)
            add_cantilever_chair(mb, tu + math.cos(r) * 0.92, -17.0 + math.sin(r) * 0.92, yaw_deg=a + 90, seat_mat="fabric_red")
    add_invisible_area_light_uvz(coll, "Light_Commons_Hall", 62.5, -6.0, 6.2, 12.0, 14.0, 900.0)

    # =========================================================================
    # 2. SUNLIT MEDIA CENTER / LIBRARY (u in [19.9, 47.4], v in [12.1, 33.6] — 1:1 Schmidt photo!)
    # =========================================================================
    mb.box_uvz(19.9, 47.4, 12.05, 33.6, 0.008, 0.020, "carpet_charcoal")
    # SE Feature Wall (u = 47.18..47.42) carrying the GIANT J.K. Rowling Glowing Open-Book Mural!
    mb.box_uvz(47.16, 47.46, 12.10, 33.55, 0.022, Z_MEDIA_ROOF - 0.34, "wall_charcoal")
    mb.sign_uvz((47.12, 31.4, 1.05), (47.12, 14.6, 1.05), (47.12, 14.6, 4.75), (47.12, 31.4, 4.75), "tex_media_mural")
    # Glowing skylight light-well diffusers on the Media Center ceiling matching the 3x3 roof monitors!
    for su in (25.0, 33.5, 42.0):
        for sv in (16.8, 23.0, 29.2):
            mb.box_uvz(su - 1.02, su + 1.02, sv - 1.02, sv + 1.02, Z_MEDIA_ROOF - 0.38, Z_MEDIA_ROOF - 0.33, "light_panel")
    # 3 Low Birch Bookcases packed with colorful books arranged in an inviting library arc!
    add_media_bookcase(mb, 28.5, 28.5, length=3.6, yaw_deg=-18.0)
    add_media_bookcase(mb, 24.5, 22.8, length=3.6, yaw_deg=72.0)
    add_media_bookcase(mb, 29.5, 16.5, length=3.6, yaw_deg=15.0)
    # 2 Sculptural Red & Charcoal Wave Lounge Benches facing the giant mural!
    add_media_wave_bench(mb, 38.0, 25.5, yaw_deg=-90.0)
    add_media_wave_bench(mb, 38.0, 19.5, yaw_deg=-90.0)
    # 6 Round Blue Pouf Ottomans scattered in the central reading lounge!
    for pu, pv in ((34.2, 23.0), (35.4, 21.6), (34.4, 20.0), (41.8, 24.5), (42.5, 22.0), (41.6, 19.2)):
        mb.cyl_uvz(pu, pv, 0.022, 0.42, 0.36, "fabric_blue", segs=14, smooth=True)
    # 3 Café Reading Tables w/ Red Chairs near the sunlit playground windows (v = 30.8)
    for tu in (33.5, 38.5, 43.2):
        mb.cyl_uvz(tu, 30.8, 0.022, 0.72, 0.045, "dark_metal", segs=8)
        mb.cyl_uvz(tu, 30.8, 0.725, 0.76, 0.56, "white_paint", segs=12)
        add_cantilever_chair(mb, tu - 0.76, 30.8, yaw_deg=-90.0, seat_mat="fabric_red")
        add_cantilever_chair(mb, tu + 0.76, 30.8, yaw_deg=90.0, seat_mat="fabric_red")
    # Birch Librarian Circulation Desk near south entry
    mb.box_uvz(35.0, 39.2, 13.0, 13.8, 0.022, 0.96, "birch_wood")
    mb.box_uvz(34.9, 39.3, 12.9, 13.9, 0.965, 1.02, "limestone")
    add_invisible_area_light_uvz(coll, "Light_Media_Center", 34.0, 23.0, Z_MEDIA_ROOF - 0.55, 16.0, 14.0, 1400.0)

    # =========================================================================
    # 3. ROBERT "LEFTY" TROYER COURT GYMNASIUM (u in [47.9, 79.1], v in [34.4, 62.8] — 1:1 Schmidt photo!)
    # =========================================================================
    # Gleaming maple hardwood basketball court + bold crimson painted border!
    mb.box_uvz(47.92, 79.08, 34.42, 62.78, 0.008, 0.020, "maple_court")
    # Crimson outer court border & painted keys (Z = 0.021..0.024)
    cu0, cu1, cv0, cv1 = 55.2, 75.8, 36.8, 60.4
    cmid_u, cmid_v = 0.5 * (cu0 + cu1), 0.5 * (cv0 + cv1)
    mb.box_uvz(cu0 - 0.9, cu1 + 0.9, cv0 - 0.9, cv0, 0.021, 0.024, "pad_red")
    mb.box_uvz(cu0 - 0.9, cu1 + 0.9, cv1, cv1 + 0.9, 0.021, 0.024, "pad_red")
    mb.box_uvz(cu0 - 0.9, cu0, cv0, cv1, 0.021, 0.024, "pad_red")
    mb.box_uvz(cu1, cu1 + 0.9, cv0, cv1, 0.021, 0.024, "pad_red")
    # White court perimeter lines, half-court line & painted crimson free-throw keys
    mb.box_uvz(cu0, cu1, cmid_v - 0.05, cmid_v + 0.05, 0.021, 0.025, "white_paint")
    mb.box_uvz(cmid_u - 1.85, cmid_u + 1.85, cv0 + 0.05, cv0 + 5.6, 0.021, 0.024, "pad_red")
    mb.box_uvz(cmid_u - 1.85, cmid_u + 1.85, cv1 - 5.6, cv1 - 0.05, 0.021, 0.024, "pad_red")
    # Iconic Center Court 'WL RED DEVILS' Medallion!
    mb.sign_uvz((cmid_u - 2.4, cmid_v - 2.4, 0.026), (cmid_u + 2.4, cmid_v - 2.4, 0.026),
                (cmid_u + 2.4, cmid_v + 2.4, 0.026), (cmid_u - 2.4, cmid_v + 2.4, 0.026), "tex_gym_logo")
    # 8-Tier Bright Crimson Telescopic Bleachers along west wall (u in [48.1, 53.5], v in [37.5, 59.5])!
    for tier in range(8):
        tu0 = 48.15 + (7 - tier) * 0.62
        tu1 = tu0 + 0.58
        tz = 0.40 * (tier + 1)
        mb.box_uvz(tu0, tu1, 37.5, 59.5, 0.022, tz - 0.06, "dark_metal")
        mb.box_uvz(tu0 - 0.02, tu1 + 0.02, 37.45, 59.55, tz - 0.055, tz, "pad_red")
    # Crimson Wall Safety Mats along north, south (sliced cleanly around gym entrance doors!) & east walls
    mb.box_uvz(54.5, 77.5, 62.66, 62.78, 0.05, 2.05, "pad_red")
    mb.box_uvz(54.5, 58.6, 34.42, 34.54, 0.05, 2.05, "pad_red")
    mb.box_uvz(63.0, 77.5, 34.42, 34.54, 0.05, 2.05, "pad_red")
    mb.box_uvz(78.96, 79.08, 36.5, 60.5, 0.05, 2.05, "pad_red")
    # Bold forward-reading 'ROBERT "LEFTY" TROYER COURT' crimson lettering on north wall (v = 62.65)!
    mb.sign_uvz((70.5, 62.65, 4.15), (56.5, 62.65, 4.15), (56.5, 62.65, 6.25), (70.5, 62.65, 6.25), "tex_gym_troyer", flip_u=True)
    # Glowing forward-reading LED Red Devils Scoreboard on east wall (u = 78.78)
    mb.box_uvz(78.80, 79.05, 46.2, 51.0, 4.40, 6.45, "dark_metal")
    mb.sign_uvz((78.78, 46.35, 4.50), (78.78, 50.85, 4.50), (78.78, 50.85, 6.35), (78.78, 46.35, 6.35), "tex_scoreboard", flip_u=True)
    # 6 Ceiling-Hung Glass Basketball Backboards (2 main ends + 4 side practice hoops!)
    _add_gym_hoop(mb, cmid_u, cv0 + 1.2, 0.0, +1.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cmid_u, cv1 - 1.2, 0.0, -1.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cu0 + 0.6, cmid_v - 5.2, +1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cu0 + 0.6, cmid_v + 5.2, +1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cu1 - 0.6, cmid_v - 5.2, -1.0, 0.0, Z_GYM_ROOF)
    _add_gym_hoop(mb, cu1 - 0.6, cmid_v + 5.2, -1.0, 0.0, Z_GYM_ROOF)
    # Exposed light-gray steel roof bar joists & 15 bright LED high-bay luminaires!
    for jv in (37.5, 41.2, 44.9, 48.6, 52.3, 56.0, 59.7):
        mb.box_uvz(48.0, 79.0, jv - 0.09, jv + 0.09, 9.25, 9.42, "truss_gray")
        mb.box_uvz(48.0, 79.0, jv - 0.09, jv + 0.09, 9.95, 10.12, "truss_gray")
        for ku in range(7):
            ua, ub = 49.0 + ku * 4.2, 49.0 + (ku + 1) * 4.2
            mb.cyl_axis_uvz((ua, jv, 9.44 if ku % 2 == 0 else 9.93), (ub, jv, 9.93 if ku % 2 == 0 else 9.44), 0.035, "truss_gray", segs=6)
    for lu in (55.5, 65.5, 74.5):
        for lv in (40.0, 46.0, 52.0, 58.0):
            mb.box_uvz(lu - 0.55, lu + 0.55, lv - 0.35, lv + 0.35, 8.92, 9.02, "light_panel")
    add_invisible_area_light_uvz(coll, "Light_Gym_Main", 64.5, 48.6, 8.5, 22.0, 20.0, 2600.0)

    # =========================================================================
    # 4. SE CAFETERIA & RAISED PERFORMANCE STAGE (u in [75.9, 99.1], v in [-26.6, +9.1] — 1:1 Schmidt photo!)
    # =========================================================================
    mb.box_uvz(75.92, 99.08, -26.58, 9.08, 0.008, 0.020, "tex_cafe_vct")
    # Kitchen separation wall along v = 9.08 with stainless serving line & forward-reading Cafe Menu + US Flag!
    mb.box_uvz(75.92, 99.08, 8.92, 9.10, 0.022, Z_CAFE_ROOF - 0.38, "wall_cmu")
    mb.box_uvz(79.5, 88.5, 8.15, 8.90, 0.022, 0.90, "silver_metal")  # Stainless serving counter
    mb.sign_uvz((86.5, 8.88, 2.35), (81.5, 8.88, 2.35), (81.5, 8.88, 3.85), (86.5, 8.88, 3.85), "tex_cafe_menu", flip_u=True)
    mb.sign_uvz((94.8, 8.88, 2.25), (90.6, 8.88, 2.25), (90.6, 8.88, 4.35), (94.8, 8.88, 4.35), "tex_us_flag", flip_u=True)
    # 12 Mobile Folding School Lunch Tables w/ 120 Black Red-Rimmed Round Stools!
    for tu in (79.8, 84.5, 89.2):
        for tv in (-21.0, -14.0, -7.0, 0.5):
            add_cafe_lunch_table(mb, tu, tv, length=3.2)
    # Wide Raised Maple Performance Stage (u in [92.8, 99.0], v in [-17.5, +2.5], Z = 0.02..0.88)!
    mb.box_uvz(92.8, 99.0, -17.5, 2.5, 0.022, 0.88, "maple_court", mat_neg_u="birch_wood")
    # Front wooden stage stairs at both ends
    for stv in (-16.2, 0.6):
        for step in range(4):
            mb.box_uvz(92.8 - (4 - step) * 0.28, 92.8 - (3 - step) * 0.28, stv, stv + 1.4, 0.022, 0.22 * (step + 1), "birch_wood")
    # Pleated Dark Charcoal Proscenium Stage Curtains + Overhead Valance & Lighting Pipe!
    for side_v0, side_v1 in ((-17.4, -14.2), (-0.7, 2.4)):
        for fold in range(6):
            fv0 = side_v0 + fold * ((side_v1 - side_v0) / 6.0)
            mb.box_uvz(93.1 + (fold % 2) * 0.08, 93.26 + (fold % 2) * 0.08, fv0, fv0 + 0.48, 0.89, 5.40, "stage_curtain")
    mb.box_uvz(92.95, 93.25, -17.4, 2.4, 4.65, 5.65, "stage_curtain")  # Upper valance curtain
    mb.box_uvz(98.55, 98.75, -17.2, 2.2, 0.89, 5.35, "stage_curtain")  # Rear stage backdrop curtain
    mb.cyl_axis_uvz((94.8, -15.5, 5.15), (94.8, 1.5, 5.15), 0.035, "dark_metal", segs=8)
    # Exposed gray steel bar trusses & twin silver spiral HVAC ducts overhead!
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
    # 5. ORCHESTRA / STRINGS SUITE, COMMERCIAL KITCHEN & CORE LINK CONCOURSE
    # =========================================================================
    # Core Link Concourse & Core-to-Gym Connector terrazzo floor + benches (100% populated cutaway!)
    mb.box_uvz(47.52, 75.46, 12.02, 33.94, 0.008, 0.020, "terrazzo")
    mb.box_uvz(75.52, 79.48, 28.54, 33.94, 0.008, 0.020, "terrazzo")
    for bu in (54.0, 62.0, 70.0):
        mb.box_uvz(bu - 1.5, bu + 1.5, 22.0, 22.8, 0.022, 0.46, "birch_wood")
        mb.box_uvz(bu - 1.4, bu + 1.4, 22.06, 22.74, 0.465, 0.52, "fabric_red")
    # Commercial Kitchen (u in [75.9, 99.0], v in [9.52, 28.1]) w/ tile floor, prep islands & walk-in cooler
    mb.box_uvz(75.92, 99.08, 9.54, 28.08, 0.008, 0.020, "restroom_floor")
    mb.box_uvz(77.5, 85.0, 14.0, 15.6, 0.022, 0.92, "silver_metal")
    mb.box_uvz(77.5, 85.0, 19.5, 21.1, 0.022, 0.92, "silver_metal")
    mb.box_uvz(88.5, 96.5, 14.5, 21.5, 0.022, 2.85, "silver_metal")  # Walk-in stainless cooler
    mb.box_uvz(79.92, 92.54, 36.0, 56.5, 0.008, 0.020, "tex_orch_carpet")
    # Partition closing Orchestra from south support rooms & full-height Gym east wall (strictly inside Gym u=79.16..79.48, Z=0.022..6.84!)
    mb.box_uvz(79.6, 92.54, 35.84, 36.00, 0.022, Z_MEDIA_ROOF - 0.34, "wall_cmu")
    mb.box_uvz(79.16, 79.48, 34.42, 56.80, 0.022, 6.84, "wall_cmu")
    # Colorful paper violin wall border running cleanly across the west & north walls!
    mb.sign_uvz((79.54, 40.0, 2.35), (79.54, 53.5, 2.35), (79.54, 53.5, 3.25), (79.54, 40.0, 3.25), "tex_violin_banner")
    mb.sign_uvz((90.5, 56.78, 2.35), (81.5, 56.78, 2.35), (81.5, 56.78, 3.25), (90.5, 56.78, 3.25), "tex_violin_banner")
    # 2 Tall Birch Cello & Upright Double-Bass Racks lined w/ 10 glossy sculpted mahogany instruments!
    add_cello_bass_rack(mb, 80.15, 45.0, n_inst=5, yaw_deg=-90.0)
    add_cello_bass_rack(mb, 80.15, 51.0, n_inst=5, yaw_deg=-90.0)
    # 14 Curved Musician Chairs & Sheet-Music Stands in 2 semicircular orchestra arcs!
    cu_p, cv_p = 86.2, 40.5
    for rad, n_seats in ((3.2, 6), (5.0, 8)):
        for k in range(n_seats):
            ang = math.radians(22.0 + k * (136.0 / max(1, n_seats - 1)))
            su = cu_p + math.cos(ang) * rad
            sv = cv_p + math.sin(ang) * rad
            add_orchestra_chair_stand(mb, su, sv, yaw_deg=math.degrees(ang) + 90.0)
    # Birch Conductor Podium & Music Stand
    mb.box_uvz(cu_p - 0.65, cu_p + 0.65, cv_p - 0.55, cv_p + 0.55, 0.022, 0.22, "birch_wood")
    mb.cyl_uvz(cu_p, cv_p + 0.42, 0.225, 1.25, 0.02, "dark_metal", segs=6)
    mb.box_uvz(cu_p - 0.30, cu_p + 0.30, cv_p + 0.38, cv_p + 0.46, 1.255, 1.56, "dark_metal")
    for lu in (83.5, 89.2):
        for lv in (40.5, 46.5, 52.5):
            mb.box_uvz(lu - 0.60, lu + 0.60, lv - 0.30, lv + 0.30, Z_MEDIA_ROOF - 0.38, Z_MEDIA_ROOF - 0.34, "light_panel")
    add_invisible_area_light_uvz(coll, "Light_Orchestra_Room", 86.2, 46.5, Z_MEDIA_ROOF - 0.55, 9.0, 14.0, 850.0)

    return mb.finalize(coll)
