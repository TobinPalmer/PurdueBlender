"""1F floor finishes, ACT ceiling, interior partition grid, and East Wing rooms
(Public Lobby & Front Desk, OEP/EOC Briefing Room, Chief & Admin Services,
Community Training Room, and ADA Restrooms) for R159 TERY.
"""

import math
from tery_core import Z_F1, Z_FLOOR_TOP, Z_F1_CEIL
from tery_furniture import (
    add_bookcase,
    add_ergonomic_chair,
    add_plush_armchair,
    add_sculpted_toilet,
    add_vanity_station,
    add_workstation_desk,
)


def _emit_wall_segment(b_int, ptype, coord, ht, a0, a1, z0, z1, mat_key, cap_top=True, cap_bot=True):
    """Emit a clean wall slab with optional omitted top/bottom caps so upper header & lower piers
    meet with ZERO gap (no horizontal hairline!) AND ZERO internal coplanar faces (0/0 SAT!).
    """
    if a1 <= a0 + 1e-5 or z1 <= z0 + 1e-5:
        return
    if ptype == "U":
        u0, u1, v0, v1 = coord - ht, coord + ht, a0, a1
    else:
        u0, u1, v0, v1 = a0, a1, coord - ht, coord + ht
    # Side faces (-V, +U, +V, -U) always outward CCW
    b_int.quad_uv((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1), mat_key)
    b_int.quad_uv((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1), mat_key)
    b_int.quad_uv((u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1), mat_key)
    b_int.quad_uv((u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1), mat_key)
    if cap_bot:
        b_int.quad_uv((u0, v0, z0), (u0, v1, z0), (u1, v1, z0), (u1, v0, z0), mat_key)
    if cap_top:
        b_int.quad_uv((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1), mat_key)


def build_interior_partition(b_int, ptype, coord, a0, a1, doors=None,
                             z0=Z_FLOOR_TOP + 0.008, z1=Z_F1_CEIL - 0.008,
                             mat_key="plaster", thick=0.14):
    """Interior partition wall along U or V w/ walnut cased doorways & raised baseboards.
    Solid runs emit ONE full-height box; walls with doors omit internal caps at dz_top ->
    ZERO horizontal hairline seam, ZERO vertical door-header seam, and 0/0 SAT!
    """
    doors = doors or []
    ht = 0.5 * thick
    dz_top = 2.18
    if not doors:
        if a1 > a0 + 0.02:
            if ptype == "U":
                b_int.box(coord - ht, coord + ht, a0, a1, z0, z1, mat_key)
                b_int.box(coord - ht - 0.022, coord - ht - 0.004, a0 + 0.015, a1 - 0.015,
                          z0 + 0.016, z0 + 0.115, "bronze")
                b_int.box(coord + ht + 0.004, coord + ht + 0.022, a0 + 0.015, a1 - 0.015,
                          z0 + 0.016, z0 + 0.115, "bronze")
            else:
                b_int.box(a0, a1, coord - ht, coord + ht, z0, z1, mat_key)
                b_int.box(a0 + 0.015, a1 - 0.015, coord - ht - 0.022, coord - ht - 0.004,
                          z0 + 0.016, z0 + 0.115, "bronze")
                b_int.box(a0 + 0.015, a1 - 0.015, coord + ht + 0.004, coord + ht + 0.022,
                          z0 + 0.016, z0 + 0.115, "bronze")
        return
    # Continuous header band flush at dz_top (cap_bot=False over piers; explicit soffit caps over openings!)
    if a1 > a0 + 0.02:
        _emit_wall_segment(b_int, ptype, coord, ht, a0, a1, dz_top, z1, mat_key, cap_top=True, cap_bot=False)
    cur = a0
    for da, db, dkind in sorted(doors, key=lambda x: x[0]):
        if da > cur + 0.02:
            _emit_wall_segment(b_int, ptype, coord, ht, cur, da, z0, dz_top, mat_key, cap_top=False, cap_bot=True)
            if ptype == "U":
                b_int.box(coord - ht - 0.022, coord - ht - 0.004, cur + 0.015, da - 0.015,
                          z0 + 0.016, z0 + 0.115, "bronze")
                b_int.box(coord + ht + 0.004, coord + ht + 0.022, cur + 0.015, da - 0.015,
                          z0 + 0.016, z0 + 0.115, "bronze")
            else:
                b_int.box(cur + 0.015, da - 0.015, coord - ht - 0.022, coord - ht - 0.004,
                          z0 + 0.016, z0 + 0.115, "bronze")
                b_int.box(cur + 0.015, da - 0.015, coord + ht + 0.004, coord + ht + 0.022,
                          z0 + 0.016, z0 + 0.115, "bronze")
        # Doorway underside soffit cap directly above opening [da..db]
        if ptype == "U":
            b_int.quad_uv((coord - ht, da, dz_top), (coord - ht, db, dz_top),
                          (coord + ht, db, dz_top), (coord + ht, da, dz_top), mat_key)
        else:
            b_int.quad_uv((da, coord - ht, dz_top), (da, coord + ht, dz_top),
                          (db, coord + ht, dz_top), (db, coord - ht, dz_top), mat_key)
        if ptype == "U":
            if dkind != "open":
                b_int.box(coord - ht - 0.014, coord + ht + 0.014, da + 0.008, da + 0.052, z0, dz_top - 0.006, "walnut")
                b_int.box(coord - ht - 0.014, coord + ht + 0.014, db - 0.052, db - 0.008, z0, dz_top - 0.006, "walnut")
                b_int.box(coord - ht - 0.014, coord + ht + 0.014, da + 0.055, db - 0.055,
                          dz_top - 0.050, dz_top - 0.006, "walnut")
                if dkind == "ajar":
                    w_leaf = min(0.88, db - da - 0.12)
                    lu0, lu1 = coord + 0.06, coord + 0.06 + w_leaf * 0.48
                    lv0, lv1 = da + 0.08, da + 0.10 + w_leaf * 0.84
                    b_int.box(lu0, lu1, lv0, lv1, z0 + 0.01, dz_top - 0.06, "walnut", yaw=0.52)
                    b_int.box(lu0 - 0.022, lu1 + 0.022, lv0 + 0.04, lv1 - 0.04, z0 + 0.022, z0 + 0.24, "chrome", yaw=0.52)
                    b_int.box(lu1 - 0.08, lu1 + 0.04, lv1 - 0.14, lv1 - 0.06, 0.98, 1.03, "chrome", yaw=0.52)
                elif dkind == "closed":
                    b_int.box(coord - 0.022, coord + 0.022, da + 0.06, db - 0.06,
                              z0 + 0.01, dz_top - 0.055, "walnut")
                    b_int.box(coord - 0.044, coord + 0.044, da + 0.09, db - 0.09,
                              z0 + 0.022, z0 + 0.24, "chrome")
                    b_int.box(coord - 0.06, coord + 0.06, db - 0.20, db - 0.10, 0.98, 1.03, "chrome")
        else:
            if dkind != "open":
                b_int.box(da + 0.008, da + 0.052, coord - ht - 0.014, coord + ht + 0.014, z0, dz_top - 0.006, "walnut")
                b_int.box(db - 0.052, db - 0.008, coord - ht - 0.014, coord + ht + 0.014, z0, dz_top - 0.006, "walnut")
                b_int.box(da + 0.055, db - 0.055, coord - ht - 0.014, coord + ht + 0.014,
                          dz_top - 0.050, dz_top - 0.006, "walnut")
                if dkind == "ajar":
                    w_leaf = min(0.88, db - da - 0.12)
                    lu0, lu1 = da + 0.08, da + 0.10 + w_leaf * 0.84
                    lv0, lv1 = coord + 0.06, coord + 0.06 + w_leaf * 0.48
                    b_int.box(lu0, lu1, lv0, lv1, z0 + 0.01, dz_top - 0.06, "walnut", yaw=-0.52)
                    b_int.box(lu0 + 0.04, lu1 - 0.04, lv0 - 0.022, lv1 + 0.022, z0 + 0.022, z0 + 0.24, "chrome", yaw=-0.52)
                    b_int.box(lu1 - 0.14, lu1 - 0.06, lv1 - 0.08, lv1 + 0.04, 0.98, 1.03, "chrome", yaw=-0.52)
                elif dkind == "closed":
                    b_int.box(da + 0.06, db - 0.06, coord - 0.022, coord + 0.022,
                              z0 + 0.01, dz_top - 0.055, "walnut")
                    b_int.box(da + 0.09, db - 0.09, coord - 0.044, coord + 0.044,
                              z0 + 0.022, z0 + 0.24, "chrome")
                    b_int.box(db - 0.20, db - 0.10, coord - 0.06, coord + 0.06, 0.98, 1.03, "chrome")
        cur = db
    if a1 > cur + 0.02:
        _emit_wall_segment(b_int, ptype, coord, ht, cur, a1, z0, dz_top, mat_key, cap_top=False, cap_bot=True)
        if ptype == "U":
            b_int.box(coord - ht - 0.022, coord - ht - 0.004, cur + 0.015, a1 - 0.015,
                      z0 + 0.016, z0 + 0.115, "bronze")
            b_int.box(coord + ht + 0.004, coord + ht + 0.022, cur + 0.015, a1 - 0.015,
                      z0 + 0.016, z0 + 0.115, "bronze")
        else:
            b_int.box(cur + 0.015, a1 - 0.015, coord - ht - 0.022, coord - ht - 0.004,
                      z0 + 0.016, z0 + 0.115, "bronze")
            b_int.box(cur + 0.015, a1 - 0.015, coord + ht + 0.004, coord + ht + 0.022,
                      z0 + 0.016, z0 + 0.115, "bronze")


def build_floor_ceiling_and_partitions(fr, b_wall, b_ceil):
    """Build all 1F floor finishes, ACT ceiling grid, and interior partition grid."""
    u_w, u_sw, u_ne, u_se, u_e = fr.u_w, fr.u_sw, fr.u_ne, fr.u_se, fr.u_e
    v_s, v_se, v_sw, v_ne, v_n = fr.v_s, fr.v_se, fr.v_sw, fr.v_ne, fr.v_n
    zf0, zf1 = Z_F1 + 0.006, Z_FLOOR_TOP

    # 1. Floor finish zones strictly separated by >= 12 mm at partition lines
    # Main N-S Terrazzo Corridor (extends to v_n-0.34 for North copy alcove) + Lobby + Cross Corridor + South Vestibule
    b_wall.box(2.49, 4.91, v_s + 0.34, v_n - 0.34, zf0, zf1, "terrazzo")
    b_wall.box(4.92, u_ne - 0.34, v_ne - 0.20, v_n - 0.34, zf0, zf1, "terrazzo")
    b_wall.box(5.09, u_e - 0.34, -9.82, 2.82, zf0, zf1, "terrazzo")
    # Seamless bronze doorway threshold strips across open corridor archways (zero subfloor gap in int_10!)
    b_wall.box(4.92, 5.08, -4.18, -1.02, zf0, zf1 + 0.002, "bronze")
    b_wall.box(2.32, 2.48, -3.58, -1.42, zf0, zf1 + 0.002, "bronze")
    b_wall.box(2.32, 2.48, 0.42, 1.78, zf0, zf1 + 0.002, "bronze")
    b_wall.box(2.32, 2.48, -28.38, -26.42, zf0, zf1 + 0.002, "bronze")
    b_wall.box(u_w + 0.34, 2.31, -3.72, -1.28, zf0, zf1, "terrazzo")
    b_wall.box(-2.60, 2.31, v_s + 0.34, -24.42, zf0, zf1, "terrazzo")
    # 911 Dispatch Center Anti-Static Slate Floor (Rm 173)
    b_wall.box(-6.58, 2.31, -14.40, -3.90, zf0, zf1, "dispatch_floor")
    # EOC, Admin, Chief, Detectives, Patrol & Training Charcoal Commercial Carpet
    b_wall.box(5.09, u_e - 0.34, 3.00, v_ne - 0.34, zf0, zf1, "carpet")
    b_wall.box(-6.58, 2.31, 14.90, v_n - 0.34, zf0, zf1, "carpet")
    b_wall.box(u_w + 0.34, -6.82, -1.10, 14.70, zf0, zf1, "carpet")
    b_wall.box(5.09, u_e - 0.34, -18.30, -10.00, zf0, zf1, "carpet")
    # Break Room, Records Vault, Restrooms & Sally-Port Prep Ceramic/Terrazzo Tile
    b_wall.box(u_w + 0.34, -6.82, 14.90, v_n - 0.34, zf0, zf1, "terrazzo")
    b_wall.box(-6.58, 2.31, 3.20, 14.70, zf0, zf1, "concrete_raw")
    b_wall.box(5.09, u_e - 0.34, v_se + 0.34, -18.50, zf0, zf1, "tile_restroom")
    b_wall.box(-6.58, 2.31, -24.20, -14.60, zf0, zf1, "concrete_raw")
    b_wall.box(u_w + 0.34, -6.82, v_sw + 0.34, -3.90, zf0, zf1, "terrazzo")

    # 2. Acoustic Ceiling Plane (4 clean convex rectangles -> zero concave artifacts!)
    pad = -0.32
    eps = 0.008
    b_ceil.box(u_w - pad, u_ne + pad, v_ne + pad + eps, v_n + pad, Z_F1_CEIL, Z_F1_CEIL + 0.08, "act_ceil")
    b_ceil.box(u_w - pad, u_e + pad, v_sw - pad, v_ne + pad, Z_F1_CEIL, Z_F1_CEIL + 0.08, "act_ceil")
    b_ceil.box(u_sw - pad, u_e + pad, v_se - pad, v_sw - pad - eps, Z_F1_CEIL, Z_F1_CEIL + 0.08, "act_ceil")
    b_ceil.box(u_sw - pad, u_se + pad, v_s - pad, v_se - pad - eps, Z_F1_CEIL, Z_F1_CEIL + 0.08, "act_ceil")

    # 3. Complete Interior Partition Grid (Zero blocking of exterior windows!)
    build_interior_partition(
        b_wall, "U", 5.0, v_se + 0.34, v_ne - 0.34,
        doors=[
            (-21.8, -20.6, "ajar"),    # ADA Restrooms entry
            (-15.0, -13.8, "ajar"),    # Community Training entry
            (-4.2, -1.0, "open"),      # Wide Public Lobby arch opening!
            (7.4, 9.0, "ajar"),        # EOC / OEP double entry
            (16.4, 17.6, "ajar"),      # Admin Services (Rm 149)
            (21.6, 22.8, "ajar"),      # Chief's Executive Office
        ],
    )
    build_interior_partition(
        b_wall, "U", 2.4, v_s + 0.34, v_n - 0.34,
        doors=[
            (-28.4, -26.4, "open"),    # South Vestibule opening
            (-19.5, -18.2, "closed"),  # Sally-Port prep room
            (-9.6, -8.4, "closed"),    # 911 Dispatch secure door
            (-3.6, -1.4, "open"),      # E-W Cross Corridor junction
            (0.4, 1.8, "open"),        # Basement Stairwell vestibule
            (8.2, 9.5, "closed"),      # Records Vault steel door
            (21.0, 22.4, "ajar"),      # Detectives Suite (Rm 158)
        ],
    )
    # E-W Cross Corridor (cleanly split at u = -6.7 so zero T-junction overlap!)
    build_interior_partition(b_wall, "V", -1.2, u_w + 0.34, -6.79, doors=[(-11.8, -10.2, "ajar")])
    build_interior_partition(b_wall, "V", -1.2, -6.61, 2.31, doors=[(-5.8, -3.6, "open")])
    build_interior_partition(b_wall, "V", -3.8, u_w + 0.34, -6.79, doors=[(-11.8, -10.4, "ajar")])
    build_interior_partition(b_wall, "V", -3.8, -6.61, 2.31)
    # East Wing cross partitions (u = 5.09..u_e - 0.34) + seal Chief's Office North wall cleanly!
    build_interior_partition(b_wall, "V", 2.90, 5.09, u_e - 0.34)
    build_interior_partition(b_wall, "V", -9.90, 5.09, u_e - 0.34)
    build_interior_partition(b_wall, "V", -18.40, 5.09, u_e - 0.34)
    build_interior_partition(b_wall, "V", 14.90, 5.09, u_e - 0.34)
    build_interior_partition(b_wall, "V", 19.10, 5.09, u_e - 0.34)
    build_interior_partition(b_wall, "V", v_ne - 0.34, 5.09, u_ne - 0.14)  # Closes NE step corner cleanly!
    # West / Core Wing partitions (removed unneeded door behind lockers & behind kitchenette!)
    build_interior_partition(b_wall, "U", -6.7, -14.5, v_n - 0.34,
                             doors=[(-3.5, -1.5, "open"), (21.5, 22.9, "ajar")])
    build_interior_partition(b_wall, "V", -14.5, -6.60, 2.31, mat_key="concrete_raw")
    build_interior_partition(b_wall, "V", 3.1, -6.60, 2.31, mat_key="concrete_raw")
    build_interior_partition(b_wall, "V", 14.8, u_w + 0.34, -6.79)
    build_interior_partition(b_wall, "V", 14.8, -6.61, 2.31)
    build_interior_partition(b_wall, "V", -24.3, u_sw + 0.34, 2.31, doors=[(-4.2, -2.8, "ajar")])


def build_east_wing_rooms(fr, b_furn, b_iglass):
    """Furnish Public Lobby (Rm 100), EOC Briefing Room (Rm 176), Chief & Admin (Rm 149),
    Community Training Room, and ADA Restrooms (stalls strictly on solid South wall!).
    """
    z0 = Z_FLOOR_TOP

    # -----------------------------------------------------------------------
    # ROOM 1: PUBLIC LOBBY & BULLET-RESISTANT FRONT DESK (u=5.1..15.4, v=-9.8..2.8)
    # -----------------------------------------------------------------------
    # Feature walnut paneling on North Lobby wall (v = 2.80)
    b_furn.box(5.6, 14.6, 2.74, 2.80, z0 + 0.12, Z_F1_CEIL - 0.08, "walnut")
    b_furn.sign_on_wall("-V", 11.4, 2.74, 1.90, 0.96, 1.18, "TERY_Crest_PUPD", frame_mat="brass")
    b_furn.sign_on_wall("-V", 13.4, 2.74, 1.90, 1.20, 0.82, "TERY_Art_Terry1957", frame_mat="bronze")
    # Bullet-Resistant Reception Front Desk Counter (u = 5.8..10.2, v = -0.3..+2.6) w/ fluted walnut base
    b_furn.box(5.84, 10.16, -0.30, 0.22, z0 + 0.008, z0 + 0.11, "steel_dark")  # Recessed toe-kick
    b_furn.box(5.8, 10.2, -0.35, 0.25, z0 + 0.115, 1.06, "walnut")
    for pu in (6.4, 7.2, 8.0, 8.8, 9.6):
        b_furn.box(pu - 0.018, pu + 0.018, -0.382, -0.362, z0 + 0.14, 1.03, "bronze")
    b_furn.box(5.74, 10.26, -0.42, 0.32, 1.065, 1.12, "granite")
    b_furn.box(5.8, 6.38, 0.26, 2.66, z0 + 0.01, 1.06, "walnut")
    b_furn.box(5.74, 6.44, 0.32, 2.68, 1.065, 1.12, "granite")
    # Bullet-resistant security glazing screen + bronze frame + speak-thru & deal tray
    b_furn.box(5.8, 10.2, -0.08, 0.00, 2.32, 2.40, "bronze")
    for gu in (5.84, 7.28, 8.72, 10.16):
        b_furn.box(gu - 0.03, gu + 0.03, -0.08, 0.00, 1.125, 2.315, "bronze")
    for ga, gb in [(5.90, 7.22), (7.34, 8.66), (8.78, 10.10)]:
        b_iglass.quad_uv((ga, -0.04, 1.18), (gb, -0.04, 1.18),
                         (gb, -0.04, 2.30), (ga, -0.04, 2.30), "glass_int")
    b_furn.box(7.68, 8.32, -0.28, 0.18, 1.125, 1.15, "chrome")  # Stainless deal tray
    b_furn.cylinder_z(8.00, -0.04, 1.56, 1.72, 0.06, "chrome", segs=12)  # Speak-thru ring
    b_furn.sign_on_wall("-V", 8.0, -0.08, 2.74, 2.80, 0.56, "TERY_Sign_Lobby_Desk", frame_mat="bronze")
    add_workstation_desk(b_furn, 8.0, 1.35, z0, w=1.80, d=0.72, yaw=math.pi, monitors=2, chair=True)
    # Plush Mid-Century Visitor Lounge Seating cleanly framed in sunlit South Lobby!
    for su in (7.0, 9.0, 11.0, 13.0):
        add_plush_armchair(b_furn, su, -8.15, z0, yaw=0.0, mat_fab="fabric_navy")
    # Walnut coffee table + safety brochures
    b_furn.box(8.4, 11.6, -6.55, -5.65, z0 + 0.40, z0 + 0.45, "walnut")
    for tu, tv in [(8.6, -6.38), (11.4, -6.38), (8.6, -5.82), (11.4, -5.82)]:
        b_furn.cylinder_z(tu, tv, z0 + 0.01, z0 + 0.395, 0.024, "bronze", segs=10)
    b_furn.box(9.1, 9.45, -6.22, -5.92, z0 + 0.458, z0 + 0.48, "paper_white")
    b_furn.box(10.3, 10.68, -6.22, -5.92, z0 + 0.458, z0 + 0.485, "accent_navy")
    # Graceful multi-stem potted indoor ficus beside East entry
    b_furn.cylinder_z(14.2, -1.2, z0 + 0.01, z0 + 0.50, 0.26, "bronze", segs=16)
    b_furn.cylinder_z(14.2, -1.2, z0 + 0.46, z0 + 0.51, 0.23, "mulch", segs=14)
    for du_t, dv_t, h_t in [(0.0, 0.0, 1.38), (0.07, 0.05, 1.22), (-0.06, -0.04, 1.14)]:
        b_furn.pipe((14.2 + du_t * 0.4, -1.2 + dv_t * 0.4, z0 + 0.50),
                    (14.2 + du_t, -1.2 + dv_t, z0 + h_t), 0.018, "bark", segs=8)
        b_furn.shrub_perennial(14.2 + du_t, -1.2 + dv_t, z0 + h_t - 0.28, 0.34, 0.46, "foliage", seed=77 + int(h_t * 10))
    # Corridor AED Cabinet (per official BEP!) + glowing EXIT signs
    b_furn.sign_on_wall("-U", 4.92, 4.2, 1.48, 0.46, 0.46, "TERY_Sign_AED", frame_mat="chrome", depth=0.11)
    for ev in (-22.0, -6.0, 6.0, 19.0):
        b_furn.sign_on_wall("-V", 3.7, ev, 2.86, 0.46, 0.18, "TERY_Sign_Exit", frame_mat="steel_dark", depth=0.04)

    # -----------------------------------------------------------------------
    # ROOM 3: OEP & EOC BRIEFING / ROLL-CALL ROOM (Rm 176/170, u=5.1..15.4, v=3.0..14.8)
    # -----------------------------------------------------------------------
    b_furn.box(8.4, 11.8, 5.2, 12.2, z0 + 0.72, z0 + 0.78, "walnut")
    b_furn.box(8.98, 11.22, 5.9, 11.5, z0 + 0.788, z0 + 0.802, "granite")
    for pv in (6.4, 8.7, 11.0):
        b_furn.box(9.6, 10.6, pv - 0.24, pv + 0.24, z0 + 0.01, z0 + 0.715, "steel_dark")
    for cv in (5.9, 7.3, 8.7, 10.1, 11.5):
        add_ergonomic_chair(b_furn, 7.82, cv, z0, yaw=-math.pi / 2, mat_seat="fabric_navy")
        add_ergonomic_chair(b_furn, 12.38, cv, z0, yaw=math.pi / 2, mat_seat="fabric_navy")
    add_ergonomic_chair(b_furn, 10.1, 4.55, z0, yaw=0.0, mat_seat="leather_dark")
    add_ergonomic_chair(b_furn, 10.1, 12.85, z0, yaw=math.pi, mat_seat="leather_dark")
    b_furn.cylinder_z(10.1, 8.7, z0 + 0.808, z0 + 0.865, 0.16, "steel_dark", segs=12)
    for fv in (6.6, 8.0, 9.4, 10.8):
        b_furn.box(8.62, 8.92, fv - 0.14, fv + 0.14, z0 + 0.798, z0 + 0.822, "paper_white")
        b_furn.box(11.28, 11.58, fv - 0.14, fv + 0.14, z0 + 0.798, z0 + 0.822, "accent_navy")
    b_furn.sign_on_wall("+U", 5.08, 11.2, 1.78, 3.20, 1.60, "TERY_EOC_Map", frame_mat="walnut")
    b_furn.sign_on_wall("-V", 10.1, 14.80, 1.76, 3.00, 1.42, "TERY_Whiteboard_Briefing", frame_mat="chrome")
    # South Hospitality Credenza + Coffee Station + Stocked Bookcase
    b_furn.box(7.2, 12.8, 3.02, 3.60, z0 + 0.01, z0 + 0.86, "walnut")
    b_furn.box(7.16, 12.84, 3.00, 3.64, z0 + 0.865, z0 + 0.905, "granite")
    b_furn.box(8.0, 8.55, 3.12, 3.50, z0 + 0.91, z0 + 1.34, "steel_dark")
    b_furn.cylinder_z(8.8, 3.30, z0 + 0.91, z0 + 1.12, 0.09, "chrome", segs=12)
    add_bookcase(b_furn, 5.42, 5.4, z0, w=1.80, d=0.38, yaw=-math.pi / 2)

    # -----------------------------------------------------------------------
    # ROOM 4: CHIEF OF POLICE & ADMIN SERVICES (Rm 149, u=5.1..15.4, v=15.0..25.4)
    # -----------------------------------------------------------------------
    b_furn.quad_uv((7.6, 20.0, z0 + 0.012), (13.4, 20.0, z0 + 0.012),
                   (13.4, 24.6, z0 + 0.012), (7.6, 24.6, z0 + 0.012), "TERY_Rug_Office")
    # Chief sits on North window side facing South toward guest chairs (yaw = 0.0!)
    add_workstation_desk(b_furn, 10.6, 22.8, z0 + 0.015, w=2.20, d=0.92, yaw=0.0, monitors=2, chair=True)
    # Warm raised walnut molding panels w/ subtle brass bead trim & nameplate on front (-V face) of Chief's executive desk!
    for mu0, mu1 in [(9.66, 10.22), (10.32, 10.88), (10.98, 11.54)]:
        b_furn.box(mu0, mu1, 22.30, 22.33, z0 + 0.14, z0 + 0.64, "walnut")
        b_furn.box(mu0 + 0.04, mu1 - 0.04, 22.275, 22.292, z0 + 0.18, z0 + 0.60, "brass")
        b_furn.box(mu0 + 0.06, mu1 - 0.06, 22.255, 22.270, z0 + 0.20, z0 + 0.58, "walnut")
    b_furn.box(10.36, 10.84, 22.40, 22.48, z0 + 0.785, z0 + 0.85, "brass")  # Brass executive nameplate
    add_ergonomic_chair(b_furn, 9.8, 21.1, z0 + 0.015, yaw=0.0, mat_seat="fabric_navy")
    add_ergonomic_chair(b_furn, 11.4, 21.1, z0 + 0.015, yaw=0.0, mat_seat="fabric_navy")
    add_bookcase(b_furn, 5.42, 23.6, z0, w=1.80, d=0.38, yaw=-math.pi / 2)
    # Framed PUPD Crest & 1957 Terry House art shifted cleanly South of ajar door leaf (int_04!)
    b_furn.sign_on_wall("+U", 5.08, 19.65, 1.78, 0.84, 1.02, "TERY_Crest_PUPD", frame_mat="brass")
    b_furn.sign_on_wall("+U", 5.08, 20.85, 1.78, 1.06, 0.72, "TERY_Art_Terry1957", frame_mat="walnut")
    # Twin brass ceremonial flagpoles w/ softly draped pleated multi-fold flags in NW corner of Chief's Office!
    for fu, fv, fcol in [(6.45, 24.85, "accent_navy"), (7.25, 24.85, "fascia_red")]:
        b_furn.cylinder_z(fu, fv, z0 + 0.01, z0 + 0.12, 0.16, "brass", segs=16)
        b_furn.cylinder_z(fu, fv, z0 + 0.125, z0 + 2.50, 0.022, "brass", segs=12)
        b_furn.cylinder_z(fu, fv, z0 + 2.505, z0 + 2.66, 0.042, "brass", segs=12)  # Brass spearhead finial
        # 5 naturally draped tapered pleated vertical flag folds around pole (non-boxy organic silhouette!)
        for fk in range(5):
            ang = 0.75 + fk * 1.18
            r_top = 0.055 + 0.018 * (fk % 2)
            r_bot = 0.135 + 0.028 * (fk % 2)
            p_top = (fu + r_top * math.cos(ang), fv + r_top * math.sin(ang), z0 + 2.38)
            p_bot = (fu + r_bot * math.cos(ang + 0.16), fv + r_bot * math.sin(ang + 0.16), z0 + 1.02 + 0.08 * (fk % 2))
            b_furn.pipe(p_top, p_bot, 0.042, fcol, segs=8)
    # North Corridor Copy / Print & Supply Alcove (u = 2.6..5.6, v = 25.8..29.6)
    b_furn.box(2.65, 3.65, 28.5, 29.4, z0 + 0.01, z0 + 1.06, "paper_white")
    b_furn.box(2.68, 3.62, 28.45, 29.42, z0 + 1.068, z0 + 1.14, "steel_dark")  # Copier scanner lid
    for tz in (0.18, 0.42, 0.66):
        b_furn.box(2.74, 3.56, 28.46, 28.49, z0 + tz, z0 + tz + 0.16, "steel_dark")  # Paper trays
    add_bookcase(b_furn, 5.20, 27.6, z0, w=1.80, d=0.38, yaw=math.pi / 2)
    # Admin Services Suite (v = 15.0..19.0)
    add_workstation_desk(b_furn, 8.8, 17.2, z0, w=1.70, d=0.78, yaw=math.pi, monitors=2, chair=True)
    add_workstation_desk(b_furn, 12.6, 17.2, z0, w=1.70, d=0.78, yaw=math.pi, monitors=2, chair=True)
    add_bookcase(b_furn, 10.6, 15.26, z0, w=2.20, d=0.36, yaw=0.0)

    # -----------------------------------------------------------------------
    # ROOM 9: COMMUNITY TRAINING ROOM & ADA RESTROOMS (SE Wing)
    # -----------------------------------------------------------------------
    # Community Training Room (u = 5.1..15.4, v = -18.3..-10.0)
    b_furn.sign_on_wall("-V", 10.2, -9.98, 1.76, 2.80, 1.38, "TERY_EOC_Map", frame_mat="walnut")
    for rv in (-12.8, -15.6):
        b_furn.box(7.2, 13.4, rv - 0.42, rv + 0.42, z0 + 0.72, z0 + 0.76, "oak_light")
        for lu in (7.45, 10.3, 13.15):
            b_furn.cylinder_z(lu, rv, z0 + 0.01, z0 + 0.715, 0.032, "steel_dark", segs=10)
        for cu in (8.0, 9.6, 11.2, 12.8):
            add_ergonomic_chair(b_furn, cu, rv - 0.78, z0, yaw=0.0, mat_seat="fabric_navy")
    # ADA Restrooms (u = 5.1..15.4, v = fr.v_se + 0.34..-18.5)
    # Continuous ceramic wall tile wainscot sitting cleanly above bronze cove base (z0+0.13..1.38) + granite bullnose cap!
    b_furn.box(5.12, fr.u_e - 0.38, -18.50, -18.46, z0 + 0.132, 1.38, "tile_restroom")
    b_furn.box(5.12, fr.u_e - 0.38, -18.52, -18.46, 1.388, 1.43, "granite")
    b_furn.box(5.09, 5.13, fr.v_se + 0.36, -21.84, z0 + 0.132, 1.38, "tile_restroom")
    b_furn.box(5.09, 5.15, fr.v_se + 0.36, -21.84, 1.388, 1.43, "granite")
    b_furn.box(5.09, 5.13, -20.56, -18.52, z0 + 0.132, 1.38, "tile_restroom")
    b_furn.box(5.09, 5.15, -20.56, -18.52, 1.388, 1.43, "granite")
    # Grounded 3-Station Granite Vanity along North Restroom wall (v = -18.52) w/ recessed toe-kick & hollow porcelain sinks!
    add_vanity_station(b_furn, 7.6, 13.4, -18.52, z0, n_sinks=3)
    # 3 Floor-Pilastered Toilet Stalls cleanly along SOUTH wall (Stall 3 wide ADA stall swung open -> toilet/grab bars/flushometer 100% visible!)
    v_back = fr.v_se + 0.36
    v_front = v_back + 1.85
    b_furn.box(7.5, 13.8, v_front - 0.04, v_front + 0.04, z0 + 2.10, z0 + 2.16, "chrome")
    for idx, su in enumerate([8.5, 10.5, 12.6]):
        add_sculpted_toilet(b_furn, su, v_back + 0.42, z0, facing="+V")
        # Toilet paper dispenser on right partition + ADA side grab bar on Stall 3 East divider!
        b_furn.box(su + 0.86, su + 0.94, v_back + 0.58, v_back + 0.82, z0 + 0.66, z0 + 0.84, "chrome")
        if idx == 2:
            b_furn.pipe((su + 0.92, v_back + 0.35, z0 + 0.92), (su + 0.92, v_back + 1.25, z0 + 0.92),
                        0.019, "chrome", segs=10)
        b_furn.box(su - 1.00, su - 0.95, v_back + 0.04, v_front - 0.06, z0 + 0.24, z0 + 2.04, "steel_locker")
        b_furn.box(su - 1.02, su - 0.92, v_front - 0.04, v_front + 0.04, z0 + 0.008, z0 + 2.09, "steel_locker")
        if idx == 2:
            b_furn.box(su + 1.05, su + 1.10, v_back + 0.04, v_front - 0.06, z0 + 0.24, z0 + 2.04, "steel_locker")
            b_furn.box(su + 1.02, su + 1.12, v_front - 0.04, v_front + 0.04, z0 + 0.008, z0 + 2.09, "steel_locker")
            # ADA Stall 3 door swung WIDE OPEN outward on West pilaster -> 100% unobstructed view of toilet, flushometer & grab bars!
            b_furn.box(su - 0.92, su - 0.86, v_front + 0.08, v_front + 1.08, z0 + 0.24, z0 + 2.02,
                       "steel_locker", yaw=-0.42)
        else:
            b_furn.box(su - 0.86, su + 0.86, v_front - 0.03, v_front + 0.03, z0 + 0.24, z0 + 2.02, "steel_locker")
            b_furn.box(su + 0.68, su + 0.78, v_front + 0.035, v_front + 0.065, z0 + 1.06, z0 + 1.16, "chrome")
