"""Academic wings (Grades 4-6, 36 classrooms), Showcase Grade 5 Homeroom, Showcase STEM/Science Lab, Central Clerestory Spine, Main Office & 4-Wall ADA Student Restroom for Rank 229: WLIS."""
from wlis_config import MeshBuilder, Z_WING_CEIL, add_invisible_area_light_uvz
from wlis_furniture import (
    add_birch_cubby_bank, add_cantilever_chair, add_student_desk_pod,
    add_stem_lab_table, add_stem_casework_wall, add_restroom_fixtures
)


def _int_wall(mb, axis, c0, c1, a0, a1, z0, z1, door=None, mat="wall_white", mat_pos=None, mat_neg=None):
    """Clean 0/0-SAT interior drywall partition with optional dual-face materials & birch-cased doorway."""
    kw = {}
    if axis == "u":
        if mat_pos:
            kw["mat_pos_v"] = mat_pos
        if mat_neg:
            kw["mat_neg_v"] = mat_neg
    else:
        if mat_pos:
            kw["mat_pos_u"] = mat_pos
        if mat_neg:
            kw["mat_neg_u"] = mat_neg
    if door is None:
        mb.box_uvz(a0, a1, c0, c1, z0, z1, mat, **kw) if axis == "u" else mb.box_uvz(c0, c1, a0, a1, z0, z1, mat, **kw)
        return
    da0, da1, dz1 = door
    if axis == "u":
        if da0 > a0 + 0.02:
            mb.box_uvz(a0, da0, c0, c1, z0, z1, mat, **kw)
        if a1 > da1 + 0.02:
            mb.box_uvz(da1, a1, c0, c1, z0, z1, mat, **kw)
        if z1 > dz1 + 0.02:
            mb.box_uvz(da0, da1, c0, c1, dz1, z1, mat, **kw)
        mb.box_uvz(da0 + 0.004, da0 + 0.05, c0 - 0.01, c1 + 0.01, z0, dz1 - 0.004, "birch_wood")
        mb.box_uvz(da1 - 0.05, da1 - 0.004, c0 - 0.01, c1 + 0.01, z0, dz1 - 0.004, "birch_wood")
        mb.box_uvz(da0 + 0.004, da1 - 0.004, c0 - 0.01, c1 + 0.01, dz1 - 0.055, dz1 - 0.004, "birch_wood")
    else:
        if da0 > a0 + 0.02:
            mb.box_uvz(c0, c1, a0, da0, z0, z1, mat, **kw)
        if a1 > da1 + 0.02:
            mb.box_uvz(c0, c1, da1, a1, z0, z1, mat, **kw)
        if z1 > dz1 + 0.02:
            mb.box_uvz(c0, c1, da0, da1, dz1, z1, mat, **kw)
        mb.box_uvz(c0 - 0.01, c1 + 0.01, da0 + 0.004, da0 + 0.05, z0, dz1 - 0.004, "birch_wood")
        mb.box_uvz(c0 - 0.01, c1 + 0.01, da1 - 0.05, da1 - 0.004, z0, dz1 - 0.004, "birch_wood")
        mb.box_uvz(c0 - 0.01, c1 + 0.01, da0 + 0.004, da1 - 0.004, dz1 - 0.055, dz1 - 0.004, "birch_wood")


def _add_troffer(mb, cu, cv, z_ceil, du=1.18, dv=0.58):
    mb.box_uvz(cu - du * 0.5, cu + du * 0.5, cv - dv * 0.5, cv + dv * 0.5, z_ceil - 0.04, z_ceil - 0.006, "light_panel")


def build_interior_wings(coll, mats):
    mb = MeshBuilder("WLIS_Interior_Wings", mats)
    zh = 4.28  # Seals 100% flush to Z_WING_ROOF - 0.35 (4.30 m) ceiling soffit!

    # 1. ACADEMIC WING FLOORS (cleanly at Z = 0.008 .. 0.020 above structural slab Z = 0.0)
    # NW Wing (Grade 4)
    mb.box_uvz(-77.8, -12.82, -2.0, 2.0, 0.008, 0.020, "terrazzo")
    mb.box_uvz(-77.8, -12.82, -11.6, -2.02, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(-77.8, -12.82, 2.02, 11.6, 0.008, 0.020, "carpet_charcoal")
    # SW Wing (Grade 5 — Showcase Classroom & Showcase STEM Lab!)
    mb.box_uvz(-2.2, 1.8, -73.9, -12.05, 0.008, 0.020, "terrazzo")
    mb.box_uvz(-12.4, -2.22, -73.9, -12.05, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(1.82, 11.2, -73.9, -31.82, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(1.82, 11.2, -31.78, -22.02, 0.008, 0.020, "tex_stem_vct")  # Showcase STEM Lab geometric VCT!
    mb.box_uvz(1.82, 11.2, -21.98, -12.05, 0.008, 0.020, "carpet_charcoal")
    # NE Wing (Grade 6)
    mb.box_uvz(-2.2, 1.8, 12.05, 75.0, 0.008, 0.020, "terrazzo")
    mb.box_uvz(-12.0, -2.22, 12.05, 75.0, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(1.82, 11.4, 12.05, 75.0, 0.008, 0.020, "carpet_charcoal")

    # 2. NW ACADEMIC WING (12 Furnished Classrooms)
    for idx in range(6):
        ua, ub = -77.6 + idx * 10.6, -67.2 + idx * 10.6
        if idx > 0:
            _int_wall(mb, "v", ua - 0.16, ua, -11.55, -2.18, 0.022, zh)
            _int_wall(mb, "v", ua - 0.16, ua, 2.18, 11.55, 0.022, zh)
        _int_wall(mb, "u", -2.16, -2.00, ua, ub - 0.18, 0.022, zh, door=(ua + 1.2, ua + 2.25, 2.20))
        _int_wall(mb, "u", 2.00, 2.16, ua, ub - 0.18, 0.022, zh, door=(ua + 1.2, ua + 2.25, 2.20))
        for side_v in (-6.8, 6.8):
            add_student_desk_pod(mb, ua + 3.4, side_v, with_chromebooks=False)
            add_student_desk_pod(mb, ua + 7.2, side_v, with_chromebooks=False)
        _add_troffer(mb, ua + 5.2, 0.0, zh)

    # 3. SW ACADEMIC WING (12 Classrooms + SHOWCASE GRADE 5 HOMEROOM & SHOWCASE STEM LAB!)
    for idx in range(6):
        va, vb = -73.6 + idx * 9.8, -63.96 + idx * 9.8
        if idx > 0:
            _int_wall(mb, "u", va - 0.16, va, -12.35, -2.38, 0.022, zh)
            _int_wall(mb, "u", va - 0.16, va, 1.98, 11.15, 0.022, zh)
        _int_wall(mb, "v", -2.36, -2.20, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        _int_wall(mb, "v", 1.80, 1.96, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        # West row standard classrooms
        add_student_desk_pod(mb, -7.2, va + 3.2, with_chromebooks=False)
        add_student_desk_pod(mb, -7.2, va + 6.6, with_chromebooks=False)
        # East row: idx=3 is Showcase Grade 5 Homeroom, idx=4 is Showcase STEM Lab!
        if idx == 3:
            # SHOWCASE GRADE 5 HOMEROOM (u in [1.98, 11.15], v in [-44.2, -34.56], window on u=11.24!)
            # Continuous dark baseboards on all 3 solid walls
            mb.box_uvz(2.00, 11.12, va + 0.01, va + 0.04, 0.022, 0.13, "wall_charcoal")
            mb.box_uvz(2.00, 11.12, vb - 0.04, vb - 0.01, 0.022, 0.13, "wall_charcoal")
            # Full-wall birch cubbies/coat lockers along vb (north) AND visible birch lockers along u=2.02 corridor wall!
            add_birch_cubby_bank(mb, 2.40, 9.60, vb - 0.06, 0.48, -1)
            # Visible birch storage/cubby credenza along u=2.02 right of doorway (v in [va+2.8 .. va+7.6])
            mb.box_uvz(2.02, 2.48, va + 2.8, va + 7.6, 0.022, 0.12, "dark_metal")
            mb.box_uvz(2.02, 2.50, va + 2.8, va + 7.6, 0.125, 2.18, "birch_wood")
            for ci in range(7):
                cv0 = va + 2.86 + ci * 0.66
                mb.box_uvz(2.51, 2.54, cv0, cv0 + 0.60, 1.50, 2.14, "birch_wood")
                mb.cyl_uvz(2.56, cv0 + 0.30, 1.62, 1.76, 0.009, "chrome", segs=6)
                mb.box_uvz(2.44, 2.51, cv0, cv0 + 0.60, 0.48, 1.44, "wall_charcoal")
            # Crisp forward-reading teaching whiteboard & colorful world map on va (south wall of room)
            mb.box_uvz(3.30, 7.30, va + 0.04, va + 0.08, 1.02, 2.45, "alum_frame")
            mb.sign_uvz((3.36, va + 0.09, 1.08), (7.24, va + 0.09, 1.08),
                        (7.24, va + 0.09, 2.39), (3.36, va + 0.09, 2.39), "tex_class_board", flip_u=True)
            mb.box_uvz(7.80, 10.30, va + 0.04, va + 0.07, 1.12, 2.35, "birch_wood")
            mb.sign_uvz((7.85, va + 0.08, 1.17), (10.25, va + 0.08, 1.17),
                        (10.25, va + 0.08, 2.30), (7.85, va + 0.08, 2.30), "tex_world_map", flip_u=True)
            # 3 Collaborative 4-desk maple pods w/ open Chromebooks + teacher desk!
            add_student_desk_pod(mb, 4.4, va + 3.4, with_chromebooks=True)
            add_student_desk_pod(mb, 8.2, va + 3.4, with_chromebooks=True)
            add_student_desk_pod(mb, 6.2, va + 6.5, with_chromebooks=True)
            # Teacher desk & task chair near front-left corner
            mb.box_uvz(2.45, 3.85, va + 0.85, va + 1.55, 0.72, 0.76, "birch_wood")
            mb.box_uvz(2.48, 2.95, va + 0.88, va + 1.52, 0.022, 0.715, "birch_wood")
            mb.cyl_uvz(3.75, va + 0.94, 0.022, 0.715, 0.022, "dark_metal", segs=6)
            mb.cyl_uvz(3.75, va + 1.46, 0.022, 0.715, 0.022, "dark_metal", segs=6)
            add_cantilever_chair(mb, 3.25, va + 1.95, yaw_deg=180.0, seat_mat="fabric_red")
            # 4 Recessed LED Ceiling Troffers + native invisible AREA lights
            for tu in (4.5, 8.2):
                for tv in (va + 3.0, va + 6.6):
                    _add_troffer(mb, tu, tv, zh)
            add_invisible_area_light_uvz(coll, "Light_Class_Grade5", 6.5, va + 4.8, zh - 0.12, 4.5, 4.5, 360.0)
        elif idx == 4:
            # SHOWCASE STEM / SCIENCE LAB (u in [1.98, 11.15], v in [-34.4, -24.76], window on u=11.24!)
            # Birch base cabinets w/ dark epoxy counter & twin hollow stainless lab sinks along vb!
            add_stem_casework_wall(mb, 2.50, 9.80, vb - 0.06, 0.64, -1)
            # Tall birch storage wardrobes along corridor wall (u = 2.04)
            mb.box_uvz(2.04, 2.66, va + 3.4, va + 6.8, 0.022, 2.25, "birch_wood")
            for wi in range(3):
                wv0 = va + 3.46 + wi * 1.10
                mb.box_uvz(2.67, 2.70, wv0, wv0 + 1.04, 0.10, 2.20, "birch_wood")
                mb.cyl_uvz(2.73, wv0 + 0.52, 1.08, 1.24, 0.010, "chrome", segs=6)
            # Crisp forward-reading STEM / Science whiteboard mounted proudly above the lab counter on vb wall!
            mb.box_uvz(3.60, 8.20, vb - 0.08, vb - 0.04, 1.32, 2.78, "alum_frame")
            mb.sign_uvz((3.66, vb - 0.09, 1.38), (8.14, vb - 0.09, 1.38),
                        (8.14, vb - 0.09, 2.72), (3.66, vb - 0.09, 2.72), "tex_stem_board")
            # 4 Mobile Maple STEM Lab Tables w/ 16 round birch/steel lab stools + microscopes & beakers!
            for lu in (4.8, 8.3):
                for lv in (va + 3.2, va + 6.3):
                    add_stem_lab_table(mb, lu, lv)
                    mb.box_uvz(lu - 0.25, lu - 0.11, lv - 0.08, lv + 0.08, 0.835, 0.87, "dark_metal")
                    mb.cyl_uvz(lu - 0.18, lv, 0.872, 1.10, 0.022, "dark_metal", segs=8)
                    mb.cyl_uvz(lu + 0.22, lv + 0.06, 0.835, 0.99, 0.042, "fabric_blue", segs=10)
                    mb.cyl_uvz(lu + 0.34, lv - 0.05, 0.835, 0.96, 0.036, "book_green", segs=10)
            for tu in (4.6, 8.2):
                for tv in (va + 3.0, va + 6.5):
                    _add_troffer(mb, tu, tv, zh)
            add_invisible_area_light_uvz(coll, "Light_STEM_Lab", 6.5, va + 4.8, zh - 0.12, 4.5, 4.5, 380.0)
        else:
            add_student_desk_pod(mb, 6.4, va + 3.2, with_chromebooks=False)
            add_student_desk_pod(mb, 6.4, va + 6.6, with_chromebooks=False)
        _add_troffer(mb, -0.2, va + 4.8, zh)

    # 4. NE ACADEMIC WING (12 Furnished Classrooms)
    for idx in range(6):
        va, vb = 12.2 + idx * 10.2, 22.24 + idx * 10.2
        if idx > 0:
            _int_wall(mb, "u", va - 0.16, va, -11.95, -2.38, 0.022, zh)
            _int_wall(mb, "u", va - 0.16, va, 1.98, 11.35, 0.022, zh)
        _int_wall(mb, "v", -2.36, -2.20, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        _int_wall(mb, "v", 1.80, 1.96, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        add_student_desk_pod(mb, -7.0, va + 3.4, with_chromebooks=False)
        add_student_desk_pod(mb, -7.0, va + 6.8, with_chromebooks=False)
        add_student_desk_pod(mb, 6.5, va + 3.4, with_chromebooks=False)
        add_student_desk_pod(mb, 6.5, va + 6.8, with_chromebooks=False)
        _add_troffer(mb, -0.2, va + 5.0, zh)

    # 5. CENTRAL X-HUB & SOARING CRIMSON-STEEL CLERESTORY SPINE CORRIDOR (u in [-12.6, 50.5], v in [-11.8, +11.8])
    mb.box_uvz(-12.6, 50.48, -4.18, 4.18, 0.008, 0.020, "terrazzo")
    # Bold inlaid crimson terrazzo wayfinding floor stripes along the soaring spine!
    mb.box_uvz(-4.0, 50.2, -3.15, -2.85, 0.021, 0.024, "wall_crimson")
    mb.box_uvz(-4.0, 50.2, 2.85, 3.15, 0.021, 0.024, "wall_crimson")
    # Crimson steel columns cleanly inset inside the clerestory spine supporting the soaring red trusses!
    for cu in (4.0, 14.0, 24.0, 34.0, 44.0):
        for sv in (-3.62, 3.62):
            mb.cyl_uvz(cu, sv, 0.022, 6.92, 0.14, "crimson_steel", segs=10, smooth=True)
    # Birch acoustic wall panels & built-in red/birch student collaboration benches along spine sides
    for bu in (8.0, 28.0, 38.0):
        mb.box_uvz(bu - 1.6, bu + 1.6, 3.25, 3.85, 0.022, 0.44, "birch_wood")
        mb.box_uvz(bu - 1.5, bu + 1.5, 3.30, 3.80, 0.445, 0.50, "fabric_red")
    # Suspended linear LED light bars & red EXIT signs along the soaring spine!
    for lu in (4.0, 14.0, 24.0, 34.0, 44.0):
        mb.box_uvz(lu - 1.4, lu + 1.4, -0.18, 0.18, 5.45, 5.56, "light_panel")
        mb.cyl_uvz(lu - 1.1, 0.0, 5.57, 6.94, 0.015, "silver_metal", segs=6)
        mb.cyl_uvz(lu + 1.1, 0.0, 5.57, 6.94, 0.015, "silver_metal", segs=6)
    mb.box_uvz(-3.4, -3.32, -0.42, 0.42, 3.35, 3.72, "dark_metal")
    mb.sign_uvz((-3.30, -0.38, 3.38), (-3.30, 0.38, 3.38), (-3.30, 0.38, 3.68), (-3.30, -0.38, 3.68), "tex_exit_sign")
    add_invisible_area_light_uvz(coll, "Light_Spine_West", 12.0, 0.0, 6.2, 12.0, 4.5, 950.0)
    add_invisible_area_light_uvz(coll, "Light_Spine_East", 36.0, 0.0, 6.2, 12.0, 4.5, 950.0)

    # 6. MAIN ENTRY VESTIBULE, MAIN OFFICE RECEPTION & 4-WALL SUBWAY-TILED ADA STUDENT RESTROOM
    # Admin zone floor
    mb.box_uvz(19.9, 50.48, -19.7, -4.22, 0.008, 0.020, "terrazzo")
    # Walk-off mat in Main Entry Vestibule (u in [46.4, 54.2], v in [-19.5, -13.6])
    mb.box_uvz(46.8, 53.8, -19.3, -14.2, 0.021, 0.028, "carpet_charcoal")
    # Main Office Reception enclosure (u in [33.0, 46.2], v in [-19.7, -4.4])
    _int_wall(mb, "v", 32.8, 32.96, -19.65, -4.40, 0.022, zh, door=(-8.5, -7.2, 2.25))
    _int_wall(mb, "u", -4.40, -4.24, 33.0, 46.2, 0.022, zh, door=(41.5, 44.5, 2.35))
    # Birch & limestone reception counter facing entry lobby + dual monitor workstation & visitor binder!
    mb.box_uvz(38.0, 45.0, -14.6, -13.8, 0.022, 1.06, "birch_wood")
    mb.box_uvz(37.9, 45.1, -14.7, -13.7, 1.065, 1.12, "limestone")
    mb.box_uvz(38.0, 38.7, -14.6, -11.5, 0.022, 0.78, "birch_wood")
    for mu in (40.8, 41.6):
        mb.cyl_uvz(mu, -14.05, 1.125, 1.24, 0.022, "dark_metal", segs=6)
        mb.box_uvz(mu - 0.28, mu + 0.28, -14.08, -14.02, 1.245, 1.56, "dark_metal")
        mb.sign_uvz((mu - 0.25, -14.09, 1.27), (mu + 0.25, -14.09, 1.27), (mu + 0.25, -14.09, 1.53), (mu - 0.25, -14.09, 1.53), "tex_chromebook")
    mb.box_uvz(38.6, 39.2, -14.45, -14.05, 1.125, 1.155, "fabric_red")  # Visitor sign-in binder
    mb.cyl_uvz(39.6, -14.15, 1.125, 1.24, 0.042, "pad_red", segs=10)    # Red ceramic mug
    add_cantilever_chair(mb, 41.5, -12.6, yaw_deg=180.0, seat_mat="fabric_red")
    # Continuous dark baseboards on Main Office interior walls
    mb.box_uvz(33.0, 41.48, -4.46, -4.41, 0.022, 0.13, "wall_charcoal")
    mb.box_uvz(32.97, 33.02, -19.6, -8.52, 0.022, 0.13, "wall_charcoal")
    # Crisp Main Office crimson/gold plaque on rear birch feature wall (v = -4.55)
    mb.box_uvz(36.0, 41.2, -4.58, -4.44, 0.022, 3.65, "birch_wood")
    mb.sign_uvz((36.6, -4.60, 1.65), (40.6, -4.60, 1.65), (40.6, -4.60, 2.75), (36.6, -4.60, 2.75), "tex_office_plaque")
    # Visitor waiting lounge chairs & maple coffee table (v = -17.2)
    add_cantilever_chair(mb, 35.2, -16.8, yaw_deg=0.0, seat_mat="fabric_red")
    add_cantilever_chair(mb, 36.6, -16.8, yaw_deg=0.0, seat_mat="fabric_charcoal")
    add_cantilever_chair(mb, 38.0, -16.8, yaw_deg=0.0, seat_mat="fabric_red")
    mb.box_uvz(35.8, 37.6, -15.6, -14.9, 0.42, 0.46, "birch_wood")
    for lu in (35.9, 37.5):
        for lv in (-15.5, -15.0):
            mb.cyl_uvz(lu, lv, 0.022, 0.415, 0.018, "dark_metal", segs=6)
    for tu in (36.5, 42.0):
        for tv in (-16.0, -9.5):
            _add_troffer(mb, tu, tv, zh)
    add_invisible_area_light_uvz(coll, "Light_Main_Office", 40.5, -13.5, zh - 0.14, 5.5, 5.5, 420.0)

    # 7. 4-WALL SUBWAY-TILED STUDENT ADA RESTROOM (u in [21.0, 27.2], v in [-11.6, -5.2])
    # Smooth painted wall_white outside facing corridor (full-height to zh=4.28!), crisp white subway_tile inside!
    ru0, ru1, rv0, rv1, rzh = 21.0, 27.2, -11.6, -5.2, 3.25
    mb.box_uvz(ru0, ru1, rv0, rv1, 0.021, 0.032, "restroom_floor")
    mb.box_uvz(ru0 + 0.01, ru1 - 0.01, rv0 + 0.01, rv1 - 0.01, rzh, rzh + 0.08, "act_ceiling")
    _int_wall(mb, "v", ru0 - 0.16, ru0, rv0, rv1, 0.033, zh, door=(rv0 + 0.55, rv0 + 1.60, 2.20), mat="wall_white", mat_pos="subway_tile", mat_neg="wall_white")
    _int_wall(mb, "v", ru1, ru1 + 0.16, rv0, rv1, 0.033, zh, mat="wall_white", mat_neg="subway_tile", mat_pos="wall_white")
    _int_wall(mb, "u", rv0 - 0.16, rv0, ru0 - 0.16, ru1 + 0.16, 0.033, zh, mat="wall_white", mat_pos="subway_tile", mat_neg="wall_white")
    _int_wall(mb, "u", rv1, rv1 + 0.16, ru0 - 0.16, ru1 + 0.16, 0.033, zh, mat="wall_white", mat_neg="subway_tile", mat_pos="wall_white")
    add_restroom_fixtures(mb, ru0, ru1, rv0, rv1, z0=0.033)
    _add_troffer(mb, 24.1, -8.4, rzh, du=1.4, dv=0.7)
    add_invisible_area_light_uvz(coll, "Light_Student_Restroom", 24.1, -8.4, rzh - 0.10, 3.0, 3.0, 240.0)

    return mb.finalize(coll)
