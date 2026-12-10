"""1:1 KJG IDEA Award Clerestory Spine, Main Office, Showcase Grade 5 Homeroom, Showcase STEM Lab, Enclosed ADA Restroom & 36 Academic Wing Classrooms for Rank 229: WLIS r02."""
from wlis_config import MeshBuilder, add_invisible_area_light_uvz
from wlis_furniture import (
    add_birch_cubby_bank, add_cantilever_chair, add_student_desk_pod,
    add_stem_lab_table, add_stem_casework_wall, add_restroom_fixtures
)


def _int_wall(mb, axis, c0, c1, a0, a1, z0, z1, door=None, mat="wall_white", mat_pos=None, mat_neg=None, frame_mat="dark_metal"):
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
        mb.box_uvz(da0 + 0.004, da0 + 0.055, c0 - 0.015, c1 + 0.015, z0, dz1 - 0.004, frame_mat)
        mb.box_uvz(da1 - 0.055, da1 - 0.004, c0 - 0.015, c1 + 0.015, z0, dz1 - 0.004, frame_mat)
        mb.box_uvz(da0 + 0.004, da1 - 0.004, c0 - 0.015, c1 + 0.015, dz1 - 0.055, dz1 - 0.004, frame_mat)
    else:
        if da0 > a0 + 0.02:
            mb.box_uvz(c0, c1, a0, da0, z0, z1, mat, **kw)
        if a1 > da1 + 0.02:
            mb.box_uvz(c0, c1, da1, a1, z0, z1, mat, **kw)
        if z1 > dz1 + 0.02:
            mb.box_uvz(c0, c1, da0, da1, dz1, z1, mat, **kw)
        mb.box_uvz(c0 - 0.015, c1 + 0.015, da0 + 0.004, da0 + 0.055, z0, dz1 - 0.004, frame_mat)
        mb.box_uvz(c0 - 0.015, c1 + 0.015, da1 - 0.055, da1 - 0.004, z0, dz1 - 0.004, frame_mat)
        mb.box_uvz(c0 - 0.015, c1 + 0.015, da0 + 0.004, da1 - 0.004, dz1 - 0.055, dz1 - 0.004, frame_mat)


def _add_troffer(mb, cu, cv, z_ceil, du=1.18, dv=0.58):
    mb.box_uvz(cu - du * 0.5, cu + du * 0.5, cv - dv * 0.5, cv + dv * 0.5, z_ceil - 0.04, z_ceil - 0.006, "light_panel")


def _add_framed_wood_door(mb, axis, c_mid, a0, a1, z0, z1):
    """Dark-metal-framed warm birch/oak classroom or corridor door w/ glass vision lite & chrome lever."""
    ft = 0.055
    if axis == "u":
        mb.box_uvz(a0, a0 + ft, c_mid - 0.08, c_mid + 0.08, z0, z1, "dark_metal")
        mb.box_uvz(a1 - ft, a1, c_mid - 0.08, c_mid + 0.08, z0, z1, "dark_metal")
        mb.box_uvz(a0, a1, c_mid - 0.08, c_mid + 0.08, z1 - ft, z1, "dark_metal")
        mb.box_uvz(a0 + ft + 0.006, a1 - ft - 0.006, c_mid - 0.025, c_mid + 0.025, z0 + 0.006, z1 - ft - 0.006, "oak_wood")
        mb.box_uvz(a0 + 0.16, a0 + 0.34, c_mid - 0.032, c_mid + 0.032, z0 + 1.15, z1 - 0.22, "glass_clear")
        mb.box_uvz(a1 - 0.22, a1 - 0.10, c_mid - 0.06, c_mid + 0.06, z0 + 0.96, z0 + 1.00, "chrome")
    else:
        mb.box_uvz(c_mid - 0.08, c_mid + 0.08, a0, a0 + ft, z0, z1, "dark_metal")
        mb.box_uvz(c_mid - 0.08, c_mid + 0.08, a1 - ft, a1, z0, z1, "dark_metal")
        mb.box_uvz(c_mid - 0.08, c_mid + 0.08, a0, a1, z1 - ft, z1, "dark_metal")
        mb.box_uvz(c_mid - 0.025, c_mid + 0.025, a0 + ft + 0.006, a1 - ft - 0.006, z0 + 0.006, z1 - ft - 0.006, "oak_wood")
        mb.box_uvz(c_mid - 0.032, c_mid + 0.032, a0 + 0.16, a0 + 0.34, z0 + 1.15, z1 - 0.22, "glass_clear")
        mb.box_uvz(c_mid - 0.06, c_mid + 0.06, a1 - 0.22, a1 - 0.10, z0 + 0.96, z0 + 1.00, "chrome")


def build_interior_wings(coll, mats):
    mb = MeshBuilder("WLIS_Interior_Wings", mats)
    zh = 4.28  # Seals 100% flush to Z_WING_ROOF - 0.35 (4.30 m) ceiling soffit!

    # 1. ACADEMIC WING FLOORS
    mb.box_uvz(-77.8, -12.82, -2.0, 2.0, 0.008, 0.020, "terrazzo")
    mb.box_uvz(-77.8, -12.82, -11.6, -2.02, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(-77.8, -12.82, 2.02, 11.6, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(-2.2, 1.8, -73.9, -12.05, 0.008, 0.020, "terrazzo")
    mb.box_uvz(-12.4, -2.22, -73.9, -12.05, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(1.82, 11.2, -73.9, -31.82, 0.008, 0.020, "carpet_charcoal")
    mb.box_uvz(1.82, 11.2, -31.78, -22.02, 0.008, 0.020, "tex_stem_vct")
    mb.box_uvz(1.82, 11.2, -21.98, -12.05, 0.008, 0.020, "carpet_charcoal")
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
            if idx == 5:
                # Cut real interior borrowed-light observation window opening between STEM Lab (idx=4) & north classroom!
                mb.box_uvz(1.98, 7.62, va - 0.16, va, 0.022, zh, "wall_white")
                mb.box_uvz(9.78, 11.15, va - 0.16, va, 0.022, zh, "wall_white")
                mb.box_uvz(7.62, 9.78, va - 0.16, va, 0.022, 1.38, "wall_white")
                mb.box_uvz(7.62, 9.78, va - 0.16, va, 2.66, zh, "wall_white")
            else:
                _int_wall(mb, "u", va - 0.16, va, 1.98, 11.15, 0.022, zh)
        _int_wall(mb, "v", -2.36, -2.20, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        _int_wall(mb, "v", 1.80, 1.96, va, vb, 0.022, zh, door=(va + 1.1, va + 2.15, 2.20))
        add_student_desk_pod(mb, -7.2, va + 3.2, with_chromebooks=False)
        add_student_desk_pod(mb, -7.2, va + 6.6, with_chromebooks=False)
        if idx == 3:
            # SHOWCASE GRADE 5 HOMEROOM (20_int: real world map, open 3D birch cubbies w/ items, sink counter & 2x3 troffers!)
            mb.box_uvz(2.00, 11.12, va + 0.01, va + 0.04, 0.022, 0.13, "wall_charcoal")
            mb.box_uvz(2.00, 11.12, vb - 0.04, vb - 0.01, 0.022, 0.13, "wall_charcoal")
            # Open 3D recessed birch cubby compartments along corridor wall (u = 2.02) stocked w/ colorful bins & books!
            add_birch_cubby_bank(mb, va + 2.8, vb - 0.5, 2.02, 0.48, +1, axis="v")
            # Classroom sink & project counter along vb (north wall)
            add_stem_casework_wall(mb, 3.2, 8.8, vb - 0.06, 0.56, -1)
            # Crisp forward-reading whiteboard & realistic continent World Geography Map on va wall!
            mb.box_uvz(3.30, 7.30, va + 0.04, va + 0.08, 1.02, 2.45, "alum_frame")
            mb.sign_uvz((3.36, va + 0.09, 1.08), (7.24, va + 0.09, 1.08),
                        (7.24, va + 0.09, 2.39), (3.36, va + 0.09, 2.39), "tex_class_board", flip_u=True)
            mb.box_uvz(7.80, 10.30, va + 0.04, va + 0.07, 1.12, 2.35, "birch_wood")
            mb.sign_uvz((7.85, va + 0.08, 1.17), (10.25, va + 0.08, 1.17),
                        (10.25, va + 0.08, 2.30), (7.85, va + 0.08, 2.30), "tex_world_map", flip_u=True)
            mb.sign_uvz((2.40, va + 0.08, 2.65), (2.95, va + 0.08, 2.65), (2.95, va + 0.08, 3.20), (2.40, va + 0.08, 3.20), "tex_wall_clock")
            add_student_desk_pod(mb, 4.6, va + 3.4, with_chromebooks=True)
            add_student_desk_pod(mb, 8.3, va + 3.4, with_chromebooks=True)
            add_student_desk_pod(mb, 6.4, va + 6.4, with_chromebooks=True)
            mb.box_uvz(2.45, 3.85, va + 0.85, va + 1.55, 0.72, 0.76, "birch_wood")
            mb.box_uvz(2.48, 2.95, va + 0.88, va + 1.52, 0.022, 0.715, "birch_wood")
            mb.cyl_uvz(3.75, va + 0.94, 0.022, 0.715, 0.022, "dark_metal", segs=6)
            mb.cyl_uvz(3.75, va + 1.46, 0.022, 0.715, 0.022, "dark_metal", segs=6)
            add_cantilever_chair(mb, 3.25, va + 1.95, yaw_deg=180.0, seat_mat="fabric_red")
            # Full 2x3 acoustic ceiling troffer grid cleanly visible in frame!
            for tu in (3.8, 6.6, 9.4):
                for tv in (va + 2.4, va + 5.2, va + 7.8):
                    _add_troffer(mb, tu, tv, zh)
            add_invisible_area_light_uvz(coll, "Light_Class_Grade5", 6.5, va + 4.8, zh - 0.12, 4.5, 4.5, 360.0)
        elif idx == 4:
            # SHOWCASE STEM / SCIENCE LAB (21_int: Element-symbol Periodic Table, microscopes/flasks, borrowed-light window & 2x3 troffers!)
            add_stem_casework_wall(mb, 2.50, 9.80, vb - 0.06, 0.64, -1)
            mb.box_uvz(2.04, 2.66, va + 3.4, va + 6.8, 0.022, 2.25, "birch_wood")
            for wi in range(3):
                wv0 = va + 3.46 + wi * 1.10
                mb.box_uvz(2.67, 2.70, wv0, wv0 + 1.04, 0.10, 2.20, "birch_wood")
                mb.cyl_uvz(2.73, wv0 + 0.52, 1.08, 1.24, 0.010, "chrome", segs=6)
            # Crisp Element-Symbol Periodic Table + interior borrowed-light observation window (1:1 schmidt_interior_science_classroom.jpg!)
            mb.box_uvz(3.00, 7.20, vb - 0.08, vb - 0.04, 1.32, 2.76, "alum_frame")
            mb.sign_uvz((3.06, vb - 0.09, 1.38), (7.14, vb - 0.09, 1.38),
                        (7.14, vb - 0.09, 2.70), (3.06, vb - 0.09, 2.70), "tex_stem_board")
            # Real see-through interior borrowed-light observation window framed cleanly right of Periodic Table!
            mb.box_uvz(7.62, 9.78, vb - 0.01, vb + 0.15, 1.38, 1.44, "alum_frame")
            mb.box_uvz(7.62, 9.78, vb - 0.01, vb + 0.15, 2.60, 2.66, "alum_frame")
            mb.box_uvz(7.62, 7.68, vb - 0.01, vb + 0.15, 1.44, 2.60, "alum_frame")
            mb.box_uvz(9.72, 9.78, vb - 0.01, vb + 0.15, 1.44, 2.60, "alum_frame")
            mb.box_uvz(8.68, 8.72, vb - 0.01, vb + 0.15, 1.44, 2.60, "alum_frame")
            mb.quad_uvz((7.68, vb + 0.07, 1.44), (9.72, vb + 0.07, 1.44), (9.72, vb + 0.07, 2.60), (7.68, vb + 0.07, 2.60), "glass_clear")
            for lu in (4.8, 8.3):
                for lv in (va + 3.2, va + 6.3):
                    add_stem_lab_table(mb, lu, lv, with_props=True)
            for tu in (3.8, 6.6, 9.4):
                for tv in (va + 2.4, va + 5.2, va + 7.8):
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

    # 5. 1:1 KJG IDEA AWARD CLERESTORY SPINE CORRIDOR (11_int: paired brick/limestone piers, charcoal acoustic panels, framed glazing & wood doors, patterned terrazzo!)
    mb.box_uvz(-12.6, 50.48, -4.18, 4.18, 0.008, 0.020, "terrazzo")
    # Patterned black, slate-gray & crimson terrazzo wayfinding bands along the spine (1:1 idea_award_p61.png!)
    mb.box_uvz(-4.0, 50.2, -3.15, -2.85, 0.021, 0.024, "terrazzo_dark")
    mb.box_uvz(-4.0, 50.2, 2.85, 3.15, 0.021, 0.024, "terrazzo_dark")
    for bu in (4.0, 10.0, 16.0, 22.0, 28.0, 34.0, 40.0, 46.0):
        mb.box_uvz(bu - 0.65, bu + 0.65, -2.65, 2.65, 0.021, 0.024, "terrazzo_dark" if int(bu) % 12 == 4 else "wall_crimson")
    # Paired Warm Brick-and-Limestone Structural Piers supporting the Crimson Open-Web Trusses!
    for cu in (4.0, 12.2, 20.4, 28.6, 36.8, 45.0):
        for sv in (-3.62, 3.62):
            mb.box_uvz(cu - 0.30, cu + 0.30, sv - 0.28, sv + 0.28, 0.022, 3.55, "brick_ext")
            mb.box_uvz(cu - 0.32, cu + 0.32, sv - 0.30, sv + 0.30, 0.022, 0.22, "cast_stone")
            for bz in (1.15, 2.35):
                mb.box_uvz(cu - 0.32, cu + 0.32, sv - 0.30, sv + 0.30, bz, bz + 0.14, "limestone")
            mb.box_uvz(cu - 0.34, cu + 0.34, sv - 0.32, sv + 0.32, 3.555, 3.70, "limestone")
            mb.cyl_uvz(cu, sv, 3.71, 6.92, 0.11, "crimson_steel", segs=10, smooth=True)
    # Sealed spine side soffit bulkheads + upper charcoal acoustic wall panels (strictly inset inside v=±3.82 -> 0/0 SAT!)
    mb.box_uvz(-3.8, 50.2, -4.16, -3.86, 3.92, 4.62, "wall_white")
    mb.box_uvz(-3.8, 50.2, 3.86, 4.16, 3.92, 4.62, "wall_white")
    for au in (0.0, 8.2, 16.4, 24.6, 32.8, 41.0):
        for sv_in, sv_out in ((-3.81, -3.75), (3.75, 3.81)):
            mb.box_uvz(au + 0.4, au + 6.8, sv_in, sv_out, 4.12, 5.05, "acoustic_charcoal")
    # Interior framed storefront windows & oak doors in dark metal frames along spine south wall (v = -4.22, u = 12..32)!
    _int_wall(mb, "u", -4.34, -4.18, 12.2, 14.2, 0.022, zh, mat="wall_white")
    _int_wall(mb, "u", -4.34, -4.18, 18.6, 23.0, 0.022, zh, mat="wall_white")
    _int_wall(mb, "u", -4.34, -4.18, 27.4, 32.8, 0.022, zh, mat="wall_white")
    for wu in (14.2, 23.0):
        mb.box_uvz(wu, wu + 4.4, -4.34, -4.18, 0.022, 0.90, "wall_white")
        mb.box_uvz(wu, wu + 4.4, -4.34, -4.18, 2.85, zh, "wall_white")
        mb.box_uvz(wu, wu + 4.4, -4.32, -4.16, 0.90, 0.98, "dark_metal")
        mb.box_uvz(wu, wu + 4.4, -4.32, -4.16, 2.77, 2.85, "dark_metal")
        mb.box_uvz(wu, wu + 0.08, -4.32, -4.16, 0.98, 2.77, "dark_metal")
        mb.box_uvz(wu + 4.32, wu + 4.4, -4.32, -4.16, 0.98, 2.77, "dark_metal")
        mb.box_uvz(wu + 2.18, wu + 2.22, -4.32, -4.16, 0.98, 2.77, "dark_metal")
        mb.quad_uvz((wu + 0.08, -4.24, 0.98), (wu + 4.32, -4.24, 0.98), (wu + 4.32, -4.24, 2.77), (wu + 0.08, -4.24, 2.77), "glass_clear")
    _add_framed_wood_door(mb, "u", -4.18, 19.6, 21.0, 0.022, 2.24)
    _add_framed_wood_door(mb, "u", -4.18, 29.8, 31.2, 0.022, 2.24)
    # Built-in oak & red student collaboration benches + suspended linear LED light bars + EXIT sign
    for bu in (8.0, 24.5, 41.0):
        mb.box_uvz(bu - 1.5, bu + 1.5, 3.10, 3.68, 0.022, 0.44, "birch_wood")
        mb.box_uvz(bu - 1.4, bu + 1.4, 3.16, 3.62, 0.445, 0.50, "fabric_red")
    for lu in (4.0, 14.0, 24.0, 34.0, 44.0):
        mb.box_uvz(lu - 1.4, lu + 1.4, -0.18, 0.18, 5.45, 5.56, "light_panel")
        mb.cyl_uvz(lu - 1.1, 0.0, 5.57, 6.92, 0.015, "silver_metal", segs=6)
        mb.cyl_uvz(lu + 1.1, 0.0, 5.57, 6.92, 0.015, "silver_metal", segs=6)
    mb.box_uvz(-3.4, -3.32, -0.42, 0.42, 3.35, 3.72, "dark_metal")
    mb.sign_uvz((-3.30, -0.38, 3.38), (-3.30, 0.38, 3.38), (-3.30, 0.38, 3.68), (-3.30, -0.38, 3.68), "tex_exit_sign")
    add_invisible_area_light_uvz(coll, "Light_Spine_West", 12.0, 0.0, 6.2, 12.0, 4.5, 950.0)
    add_invisible_area_light_uvz(coll, "Light_Spine_East", 36.0, 0.0, 6.2, 12.0, 4.5, 950.0)

    # 6. MAIN ENTRY VESTIBULE & MAIN OFFICE RECEPTION (13_int: sealed west wall, dark-framed glazed corridor door & plush seating!)
    mb.box_uvz(19.9, 50.48, -19.7, -4.22, 0.008, 0.020, "terrazzo")
    mb.box_uvz(46.8, 53.8, -19.3, -14.2, 0.021, 0.028, "carpet_charcoal")
    # Extend west Main Office partition cleanly to v = -19.73 (1 cm clear of -19.74 interior wall face -> 0/0 SAT & ZERO daylight slit!)
    _int_wall(mb, "v", 32.8, 32.96, -19.73, -4.22, 0.022, zh, door=(-8.5, -7.2, 2.25))
    _int_wall(mb, "u", -4.40, -4.24, 32.96, 46.2, 0.022, zh, door=(41.5, 44.5, 2.35))
    # Dark-metal-framed glazed oak corridor door & TRUE see-through glass sidelight in Main Office doorway (41.5..44.5)!
    _add_framed_wood_door(mb, "u", -4.32, 41.56, 42.68, 0.022, 2.30)
    mb.box_uvz(42.70, 44.44, -4.38, -4.26, 0.022, 0.12, "dark_metal")
    mb.box_uvz(42.70, 44.44, -4.38, -4.26, 2.22, 2.30, "dark_metal")
    mb.box_uvz(42.70, 42.78, -4.38, -4.26, 0.12, 2.22, "dark_metal")
    mb.box_uvz(44.36, 44.44, -4.38, -4.26, 0.12, 2.22, "dark_metal")
    mb.box_uvz(43.55, 43.60, -4.38, -4.26, 0.12, 2.22, "dark_metal")
    mb.quad_uvz((42.78, -4.32, 0.12), (44.36, -4.32, 0.12), (44.36, -4.32, 2.22), (42.78, -4.32, 2.22), "glass_clear")
    # Reception counter + dual monitors + binder + mug + visitor lounge sofa & chairs!
    mb.box_uvz(38.0, 45.0, -14.6, -13.8, 0.022, 1.06, "birch_wood")
    mb.box_uvz(37.9, 45.1, -14.7, -13.7, 1.065, 1.12, "limestone")
    mb.box_uvz(38.0, 38.7, -14.6, -11.5, 0.022, 0.78, "birch_wood")
    for mu in (40.8, 41.6):
        mb.cyl_uvz(mu, -14.05, 1.125, 1.24, 0.022, "dark_metal", segs=6)
        mb.box_uvz(mu - 0.28, mu + 0.28, -14.08, -14.02, 1.245, 1.56, "dark_metal")
        mb.sign_uvz((mu - 0.25, -14.09, 1.27), (mu + 0.25, -14.09, 1.27), (mu + 0.25, -14.09, 1.53), (mu - 0.25, -14.09, 1.53), "tex_chromebook")
    mb.box_uvz(38.6, 39.2, -14.45, -14.05, 1.125, 1.155, "fabric_red")
    mb.cyl_uvz(39.6, -14.15, 1.125, 1.24, 0.042, "pad_red", segs=10)
    add_cantilever_chair(mb, 41.5, -12.6, yaw_deg=180.0, seat_mat="fabric_red")
    mb.box_uvz(33.0, 41.48, -4.46, -4.41, 0.022, 0.13, "wall_charcoal")
    mb.box_uvz(32.97, 33.02, -19.70, -8.52, 0.022, 0.13, "wall_charcoal")
    mb.box_uvz(36.0, 41.2, -4.58, -4.44, 0.022, 3.65, "birch_wood")
    mb.sign_uvz((36.6, -4.60, 1.65), (40.6, -4.60, 1.65), (40.6, -4.60, 2.75), (36.6, -4.60, 2.75), "tex_office_plaque")
    # Plush crimson visitor sofa & side lounge chairs cleanly framed in 13_int!
    mb.box_uvz(33.2, 34.1, -13.6, -10.8, 0.022, 0.44, "fabric_charcoal")
    mb.box_uvz(33.2, 33.42, -13.6, -10.8, 0.445, 0.86, "fabric_charcoal")
    mb.box_uvz(35.0, 36.2, -13.0, -11.4, 0.42, 0.46, "birch_wood")
    for lu in (35.1, 36.1):
        for lv in (-12.9, -11.5):
            mb.cyl_uvz(lu, lv, 0.022, 0.415, 0.018, "dark_metal", segs=6)
    add_cantilever_chair(mb, 35.2, -16.8, yaw_deg=0.0, seat_mat="fabric_red")
    add_cantilever_chair(mb, 36.6, -16.8, yaw_deg=0.0, seat_mat="fabric_charcoal")
    for tu in (36.5, 42.0):
        for tv in (-16.0, -9.5):
            _add_troffer(mb, tu, tv, zh)
    add_invisible_area_light_uvz(coll, "Light_Main_Office", 40.5, -13.5, zh - 0.14, 5.5, 5.5, 420.0)

    # 7. 4-WALL SUBWAY-TILED STUDENT ADA RESTROOM (22_int: enclosed stall, flushometer toilet, hollow sinks & drain!)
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
