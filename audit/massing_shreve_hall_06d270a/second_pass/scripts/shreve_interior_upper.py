"""
Level 2 URSC Overlook, Academic Meeting Rooms & Complete 8-Story Twin Tower Interiors
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV).
- 2F URSC Overlook, 3 glass-walled private study rooms, 3 HDMI TV study booths, Conference Rooms A & B
- Both West & East 8-story towers (ALL 8 floors F1..F8 partitioned strictly on brick piers -> 0 blocked glass!)
- 4 enclosed switchback stairwells (aligned strictly to 4 exterior solid-brick stairwell shafts!)
- Twin central elevator lobbies + tiled community restrooms (3D recessed sinks, mirrors, toilet stalls)
- Fully furnished double dorm rooms (Purdue maple beds, desks, lamps, laptops, posters, closets, rugs)
"""
from shreve_config import (
    BMBuilder, add_invisible_area_light,
    U_W0, U_W1, U_E0, U_E1, V_T0, V_T1, WALL_T,
    N_BAYS, BAY_W, BAY_V, STAIR_BAYS,
    U_COL_W_BRK, U_COL_E_LIM, V_COL_GLASS, V_COM_N, V_COM_S,
    U_SPINE_W, U_SPINE_E, V_SPINE_S,
    Z_F_TOWER, H_F1_TOWER, H_FU_TOWER, Z_COL_F2,
)
from shreve_furniture import (
    add_plush_sofa, add_armchair, add_ergo_chair, add_study_table,
    add_dorm_bed, add_dorm_desk, add_potted_plant,
    add_restroom_vanity_v, add_toilet,
)

Z_F2 = Z_COL_F2          # 3.25 m
Z_F2_CEIL_COL = 5.95     # URSC 2F ceiling under 6.12 roof deck
Z_F2_CEIL_COM = 6.85     # Central 2F conference/lounge ceiling under 7.15 roof deck


def _troffer(b_arch, coll, name, u, v, z_ceil, energy=160.0, sx=1.20, sy=0.55):
    b_arch.box(u - sx * 0.5, u + sx * 0.5, v - sy * 0.5, v + sy * 0.5, z_ceil - 0.036, z_ceil - 0.008, "LightDiff")
    add_invisible_area_light(coll, name, u, v, z_ceil - 0.08, energy, sx, sy)


def _build_f2_commons(b_arch, b_furn, coll):
    """2F North URSC Overlook, Glass-Walled Study Rooms, HDMI Booths & Conference Rooms A & B."""
    # Ceilings (inset cleanly inside exterior brick perimeter -> 0 SAT!)
    b_arch.box(U_COL_W_BRK + WALL_T + 0.02, U_COL_E_LIM - WALL_T - 0.02, V_COM_N + 0.02, V_COL_GLASS - 0.21, Z_F2_CEIL_COL, 6.10, "Ceiling")
    b_arch.box(U_W1 + 0.02, U_E0 - 0.02, V_COM_S + WALL_T + 0.02, V_COM_N - WALL_T - 0.02, Z_F2_CEIL_COM, 7.12, "Ceiling")
    b_arch.box(U_SPINE_W + WALL_T + 0.02, U_SPINE_E - WALL_T - 0.02, V_SPINE_S + WALL_T + 0.02, V_COM_S - 0.02, Z_F2_CEIL_COM, 8.02, "Ceiling")

    # 1. 2F URSC OVERLOOK (v: 13.4..25.8) — seal far West & East return walls back to V_COM_N=13.30!
    b_arch.box(U_COL_W_BRK + WALL_T, U_COL_W_BRK + WALL_T + 0.14, 13.48, 18.80, Z_F2, Z_F2_CEIL_COL, "Drywall")
    b_arch.box(U_COL_E_LIM - WALL_T - 0.14, U_COL_E_LIM - WALL_T, 13.48, 18.80, Z_F2, Z_F2_CEIL_COL, "Drywall")
    for idx_u, tu in enumerate((-12.5, -6.2, 0.0, 6.2, 12.5)):
        add_study_table(b_furn, tu, 22.8, Z_F2, lu=2.30, lv=1.05, yaw_deg=0.0, chairs=4, chair_mat="FabNavy", props=(idx_u % 2 == 0))
    add_potted_plant(b_furn, -15.4, 24.4, Z_F2, scale=1.1, seed=31)
    add_potted_plant(b_furn, 15.2, 24.4, Z_F2, scale=1.1, seed=37)
    # 3 Glass-Walled Private Group Study Rooms w/ vertical mullions & visible side-wall HDMI displays (08_int!)
    for idx, (u0, u1) in enumerate(((-14.8, -6.2), (-4.2, 4.2), (6.2, 14.8))):
        um = 0.5 * (u0 + u1)
        b_arch.box(u0, u0 + 0.14, 13.45, 18.50, Z_F2, Z_F2_CEIL_COL, "Drywall")
        b_arch.box(u1 - 0.14, u1, 13.45, 18.50, Z_F2, Z_F2_CEIL_COL, "Drywall")
        b_arch.box(u0 + 0.14, u1 - 0.14, 18.42, 18.50, Z_F2 + 2.35, Z_F2_CEIL_COL, "AlumSilver")
        b_arch.box(u0 + 0.14, um - 0.65, 18.42, 18.50, Z_F2, Z_F2 + 0.10, "AlumSilver")
        b_arch.box(um + 0.65, u1 - 0.14, 18.42, 18.50, Z_F2, Z_F2 + 0.10, "AlumSilver")
        for mx in (um - 0.68, um + 0.68):  # Crisp aluminum doorway jamb mullions
            b_arch.box(mx - 0.03, mx + 0.03, 18.42, 18.50, Z_F2 + 0.10, Z_F2 + 2.35, "AlumSilver")
        for g0, g1 in ((u0 + 0.18, um - 0.72), (um + 0.72, u1 - 0.18)):
            b_arch.quad(((g1, 18.46, Z_F2 + 0.12), (g0, 18.46, Z_F2 + 0.12),
                         (g0, 18.46, Z_F2 + 2.34), (g1, 18.46, Z_F2 + 2.34)), "GlassInt")
        add_study_table(b_furn, um, 16.0, Z_F2, lu=2.80, lv=1.10, yaw_deg=0.0, chairs=6, chair_mat="FabCharcoal", props=True)
        # Exact 16:9 back-wall HDMI screen/whiteboard (2.40 m x 1.35 m) + East side-wall whiteboard visible in 08_int!
        b_furn.box(um - 1.24, um + 1.24, 13.46, 13.52, Z_F2 + 0.96, Z_F2 + 2.39, "SteelDark")
        b_furn.sign_quad((um + 1.20, 13.535, Z_F2 + 1.00), (um - 1.20, 13.535, Z_F2 + 1.00),
                         (um - 1.20, 13.535, Z_F2 + 2.35), (um + 1.20, 13.535, Z_F2 + 2.35),
                         "TexTVStudy" if idx != 1 else "TexWhiteboard")
        b_furn.box(u1 - 0.19, u1 - 0.15, 14.80, 17.20, Z_F2 + 0.96, Z_F2 + 2.39, "AlumSilver")
        b_furn.sign_quad((u1 - 0.205, 17.16, Z_F2 + 1.00), (u1 - 0.205, 14.84, Z_F2 + 1.00),
                         (u1 - 0.205, 14.84, Z_F2 + 2.35), (u1 - 0.205, 17.16, Z_F2 + 2.35),
                         "TexWhiteboard" if idx != 1 else "TexTVStudy")
        _troffer(b_arch, coll, f"L_F2_URSC_Rm_{idx}", um, 16.2, Z_F2_CEIL_COL, energy=240.0, sx=1.5, sy=0.75)
        _troffer(b_arch, coll, f"L_F2_URSC_Ov_{idx}", um, 22.8, Z_F2_CEIL_COL, energy=260.0, sx=1.6, sy=0.75)

    # 2. 2F ACADEMIC CONFERENCE / MEETING ROOMS A & B (West & East Central Core, v: -2.4..13.2)
    b_arch.box(U_COL_W_BRK + WALL_T + 0.02, U_COL_E_LIM - WALL_T - 0.02, 13.34, 13.48, Z_F2, Z_F2_CEIL_COL, "Drywall")
    for tag, u0, u1 in (("A", -26.5, -10.0), ("B", 10.0, 26.5)):
        um = 0.5 * (u0 + u1)
        b_arch.box(u0, u0 + 0.16, -2.4, 13.24, Z_F2, Z_F2_CEIL_COM, "Drywall")
        b_arch.box(u1 - 0.16, u1, -2.4, 13.24, Z_F2, Z_F2_CEIL_COM, "Drywall")
        # Long walnut conference table w/ laptops & notebooks + 8 smooth-curved chairs + credenza + rug + brighter lighting!
        b_furn.box(um - 4.4, um + 4.4, 1.4, 9.0, Z_F2 + 0.008, Z_F2 + 0.022, "CarpetSlate")
        add_study_table(b_furn, um, 5.2, Z_F2 + 0.022, lu=5.60, lv=1.50, yaw_deg=0.0, top_mat="Walnut", chairs=8, chair_mat="FabNavy", props=True)
        # Extra open laptop + notebooks & coffee mug along conference table
        b_furn.rot_box(um + 1.45, 5.05, Z_F2 + 0.78, Z_F2 + 0.796, 0.34, 0.24, -12.0, "AlumSilver")
        b_furn.rot_box(um + 1.42, 4.92, Z_F2 + 0.798, Z_F2 + 1.00, 0.34, 0.018, -12.0, "SteelDark")
        b_furn.cyl(um + 0.85, 5.45, Z_F2 + 0.78, Z_F2 + 0.88, 0.042, "Ceramic", segs=8)
        b_furn.box(um - 2.6, um + 2.6, -2.30, -1.72, Z_F2, Z_F2 + 0.78, "Walnut")
        b_furn.box(um - 2.64, um + 2.64, -2.32, -1.68, Z_F2 + 0.78, Z_F2 + 0.83, "Quartz")
        # Exact 16:9 Conference TV (2.66 m x 1.50 m)
        b_furn.box(um - 1.38, um + 1.38, -2.36, -2.30, Z_F2 + 1.00, Z_F2 + 2.58, "SteelDark")
        b_furn.sign_quad((um + 1.33, -2.285, Z_F2 + 1.04), (um - 1.33, -2.285, Z_F2 + 1.04),
                         (um - 1.33, -2.285, Z_F2 + 2.54), (um + 1.33, -2.285, Z_F2 + 2.54), "TexTVStudy")
        add_potted_plant(b_furn, u0 + 1.4, -1.0, Z_F2, scale=1.15, seed=21)
        add_potted_plant(b_furn, u1 - 1.4, -1.0, Z_F2, scale=1.15, seed=25)
        for ix_c, lu_c in enumerate((um - 3.6, um + 3.6)):
            for j, lv in enumerate((1.5, 8.8)):
                _troffer(b_arch, coll, f"L_F2_Conf_{tag}_{ix_c}_{j}", lu_c, lv, Z_F2_CEIL_COM, energy=310.0, sx=1.6, sy=0.80)

    # 3. 2F CENTRAL BRIDGE LOUNGE & SOUTH QUIET STUDY SPINE (u: -9.0..9.0, v: -23.4..13.2)
    add_plush_sofa(b_furn, -4.5, 5.5, Z_F2, yaw_deg=-90.0, length=2.40, fab_mat="FabNavy", pillow_mat="FabGold")
    add_plush_sofa(b_furn, 4.5, 5.5, Z_F2, yaw_deg=90.0, length=2.40, fab_mat="FabBurgundy", pillow_mat="FabCream")
    b_furn.box(-1.2, 1.2, 4.7, 6.3, Z_F2 + 0.40, Z_F2 + 0.45, "Walnut")
    for lx in (-1.05, 1.05):
        for ly in (4.85, 6.15):
            b_furn.cyl(lx, ly, Z_F2, Z_F2 + 0.40, 0.026, "Walnut", segs=8)
    for sv in (-6.5, -12.5, -18.5):
        add_study_table(b_furn, -4.0, sv, Z_F2, lu=2.10, lv=1.00, yaw_deg=0.0, chairs=4, chair_mat="FabCharcoal")
        add_study_table(b_furn, 4.0, sv, Z_F2, lu=2.10, lv=1.00, yaw_deg=0.0, chairs=4, chair_mat="FabCharcoal")
    for j, lv in enumerate((-18.5, -10.5, -2.0, 6.0)):
        _troffer(b_arch, coll, f"L_F2_Spine_{j}", 0.0, lv, Z_F2_CEIL_COM, energy=230.0, sx=1.6, sy=0.80)


def _furnish_dorm_room(b_furn, u0, u1, v0, v1, z_fl, is_outer_left: bool, room_idx: int):
    """
    Furnish one Purdue Shreve standard double student dorm room (3.25 m x 4.60 m).
    Window wall is at u0 (if is_outer_left) or u1 (if not); corridor door is opposite.
    All furniture stays >= 0.45 m clear of the exterior glazing plane -> 0 blocked glass!
    """
    um = 0.5 * (u0 + u1)
    vm = 0.5 * (v0 + v1)
    # Warm area rug in central walking aisle (Z + 0.008..0.020 -> > 6.2 mm clear of floor & furniture bottoms!)
    b_furn.box(um - 0.85, um + 0.85, vm - 0.48, vm + 0.48, z_fl + 0.008, z_fl + 0.020, "CarpetCream")
    # Twin XL maple beds along north & south partition walls (window half of room, 0.50 m clear of glass!)
    u_bed = (u0 + 1.56) if is_outer_left else (u1 - 1.56)
    bed_yaw = 0.0 if is_outer_left else 180.0
    add_dorm_bed(b_furn, u_bed, v0 + 0.58, z_fl, yaw_deg=bed_yaw, duvet_mat="FabNavy")
    add_dorm_bed(b_furn, u_bed, v1 - 0.58, z_fl, yaw_deg=bed_yaw, duvet_mat="FabGold")
    # Twin oak student study desks + chairs + lamps + laptops on corridor half of room (8 cm clear of wardrobe!)
    u_desk = (u1 - 1.24) if is_outer_left else (u0 + 1.24)
    add_dorm_desk(b_furn, u_desk, v0 + 0.38, z_fl, yaw_deg=0.0, chair_mat="FabBlueLight")
    add_dorm_desk(b_furn, u_desk, v1 - 0.38, z_fl, yaw_deg=180.0, chair_mat="FabCharcoal")
    # Built-in oak wardrobe closet alcove near corridor corner (strictly clear of south desk!)
    u_cl0 = (u1 - 0.56) if is_outer_left else (u0 + 0.04)
    b_furn.box(u_cl0, u_cl0 + 0.52, v0 + 0.06, v0 + 0.86, z_fl, z_fl + 2.04, "OakLight")
    # Framed Purdue Boilermakers wall poster on south wall + Shreve Cork Bulletin Board on north wall (10_int!)
    b_furn.box(um - 0.44, um + 0.44, v0 + 0.01, v0 + 0.04, z_fl + 1.08, z_fl + 2.08, "Maple")
    b_furn.sign_quad((um + 0.40, v0 + 0.052, z_fl + 1.12), (um - 0.40, v0 + 0.052, z_fl + 1.12),
                     (um - 0.40, v0 + 0.052, z_fl + 2.04), (um + 0.40, v0 + 0.052, z_fl + 2.04), "TexBoilerPoster")
    b_furn.box(um - 0.64, um + 0.64, v1 - 0.04, v1 - 0.01, z_fl + 1.14, z_fl + 2.02, "Maple")
    b_furn.sign_quad((um - 0.60, v1 - 0.052, z_fl + 1.18), (um + 0.60, v1 - 0.052, z_fl + 1.18),
                     (um + 0.60, v1 - 0.052, z_fl + 1.98), (um - 0.60, v1 - 0.052, z_fl + 1.98), "TexDormBoard")


def _build_tower_interiors(b_arch, b_furn, coll, u0, u1, tag: str, is_west: bool):
    """
    Build all 8 floors (F1..F8) of one residential tower:
    - Double-loaded central N-S corridor (2.00 m wide)
    - 2 enclosed switchback concrete/terrazzo stairwells aligned strictly to STAIR_BAYS (2-3 & 18-19)
    - Central elevator lobby + tiled community restroom (inside blank-brick mid-core, bays 10..13)
    - Every single bay partitioned cleanly on brick piers (v = V_T0 + bi*BAY_W -> ZERO blocked windows!)
    - Representative floors F1, F2, F5 fully furnished & natively lit (plus beds/desks in upper showcase rooms)
    """
    ui0 = u0 + WALL_T
    ui1 = u1 - WALL_T
    um = 0.5 * (ui0 + ui1)
    uc0, uc1 = um - 1.00, um + 1.00   # Central 2.00 m residential corridor

    for fi, zf in enumerate(Z_F_TOWER):
        hf = H_F1_TOWER if fi == 0 else H_FU_TOWER
        z_fl = zf + 0.08
        z_cl = zf + hf - 0.14
        # Floor slab (0.08 m finish slab; upper floors have Ceiling underside at zf-0.14..zf+0.08)
        if fi == 0:
            b_arch.box(ui0, ui1, V_T0 + WALL_T, V_T1 - WALL_T, 0.0, z_fl, "Terrazzo")
        else:
            # Segment floor slab around the 2 stairwell shafts (bays 2..3 and 18..19 on outer half) so stairs rise openly!
            vs_s0, vs_s1 = V_T0 + 2 * BAY_W, V_T0 + 4 * BAY_W
            vs_n0, vs_n1 = V_T0 + 18 * BAY_W, V_T0 + 20 * BAY_W
            # Full width where no stairwell cutout
            for va, vb in ((V_T0 + WALL_T, vs_s0), (vs_s1, vs_n0), (vs_n1, V_T1 - WALL_T)):
                b_arch.box(ui0, ui1, va, vb, zf - 0.14, z_fl, "CarpetSlate", {"-z": "Ceiling"})
            # Inner half + corridor next to stairwells
            u_keep0, u_keep1 = (uc0, ui1) if is_west else (ui0, uc1)
            for va, vb in ((vs_s0, vs_s1), (vs_n0, vs_n1)):
                b_arch.box(u_keep0, u_keep1, va, vb, zf - 0.14, z_fl, "CarpetSlate", {"-z": "Ceiling"})

        # Corridor side walls with 0.96 m doorways into each dorm room bay
        for bi in range(N_BAYS):
            bv0 = max(V_T0 + WALL_T, V_T0 + bi * BAY_W)
            bv1 = min(V_T1 - WALL_T, V_T0 + (bi + 1) * BAY_W)
            bm = 0.5 * (bv0 + bv1)
            # Transverse room partition walls strictly terminating at corridor wall outer face (0 SAT!)
            if bi > 0 and bi not in (3, 19):  # keep stairwell pairs open inside shaft
                if bi not in (11, 13):        # keep elevator lobby (10-11) AND community restroom (12-13) open!
                    b_arch.box(ui0, uc0 - 0.10, bv0 - 0.06, bv0 + 0.06, z_fl, z_cl, "Drywall")
                    b_arch.box(uc1 + 0.10, ui1, bv0 - 0.06, bv0 + 0.06, z_fl, z_cl, "Drywall")
            # Corridor walls (leave doorways cleanly centered at bm)
            for cu_a, cu_b in ((uc0 - 0.10, uc0), (uc1, uc1 + 0.10)):
                if bi in (10, 11) and ((is_west and cu_a > um) or (not is_west and cu_a < um)):
                    continue  # Open elevator lobby alcove on inner core side!
                b_arch.box(cu_a, cu_b, bv0, bm - 0.48, z_fl, z_cl, "Drywall")
                b_arch.box(cu_a, cu_b, bm + 0.48, bv1, z_fl, z_cl, "Drywall")
                b_arch.box(cu_a, cu_b, bm - 0.48, bm + 0.48, z_fl + 2.05, z_cl, "Drywall")

        # 2 Switchback Concrete/Terrazzo Stairwells (aligned strictly to STAIR_BAYS 2-3 & 18-19)
        u_st0, u_st1 = (ui0, uc0 - 0.10) if is_west else (uc1 + 0.10, ui1)
        u_stm = 0.5 * (u_st0 + u_st1)
        for vs0 in (V_T0 + 2 * BAY_W, V_T0 + 18 * BAY_W):
            vs1 = vs0 + 2 * BAY_W
            # Mid-flight landing at z_fl + hf*0.5
            b_arch.box(u_st0, u_st1, vs1 - 1.35, vs1 - 0.08, z_fl + hf * 0.46, z_fl + hf * 0.52, "ConcreteWalk")
            # Lower flight (7 risers going +V) & Upper flight (7 risers going -V)
            for st in range(7):
                zt1 = z_fl + (st + 1) * (hf * 0.50 / 7.0)
                va = vs0 + 1.25 + st * 0.52
                b_arch.box(u_st0 + 0.08, u_stm - 0.06, va, va + 0.52, zt1 - 0.14, zt1, "ConcreteWalk")
                zt2 = z_fl + hf * 0.50 + (st + 1) * (hf * 0.50 / 7.0)
                vb = vs1 - 1.35 - (st + 1) * 0.52
                b_arch.box(u_stm + 0.06, u_st1 - 0.08, vb, vb + 0.52, zt2 - 0.14, zt2, "ConcreteWalk")

        # Twin Elevator Shaft Doors (inner blank-core side, bays 10..11)
        u_el = (ui1 - 0.18) if is_west else (ui0 + 0.18)
        for ev in (BAY_V[10] - 0.30, BAY_V[11] + 0.30):
            b_arch.box(u_el - 0.05, u_el + 0.05, ev - 0.62, ev + 0.62, z_fl, z_fl + 2.12, "Stainless")
            b_arch.box(u_el - 0.07, u_el + 0.07, ev - 0.015, ev + 0.015, z_fl, z_fl + 2.10, "SteelDark")

        # Stacked Tiled Community Restroom (bays 12..13): 4-wall tile wainscot w/ slate bullnose cap (ZERO ceiling gap!),
        # L-shaped East-wall articulated vanity + North-wall stalls w/ wide-open ADA stall directly visible in 11_int!
        if fi in (0, 1, 2, 4):
            u_r0, u_r1 = (uc1 + 0.12, ui1 - 0.04) if is_west else (ui0 + 0.04, uc0 - 0.12)
            vr0, vr1 = V_T0 + 12 * BAY_W + 0.08, V_T0 + 14 * BAY_W - 0.08
            z_wain = z_fl + 1.48
            # Ceramic tile floor (visible grid) + 4-wall ceramic tile wainscot + dark slate bullnose cap -> ZERO ceiling gap!
            b_arch.box(u_r0, u_r1, vr0, vr1, z_fl + 0.008, z_fl + 0.022, "TileFloor")
            b_arch.box(u_r0, u_r1, vr0, vr0 + 0.03, z_fl + 0.022, z_wain, "TileWall")
            b_arch.box(u_r0, u_r1, vr0, vr0 + 0.04, z_wain, z_wain + 0.045, "SlateCap")
            b_arch.box(u_r0, u_r1, vr1 - 0.03, vr1, z_fl + 0.022, z_wain, "TileWall")
            b_arch.box(u_r0, u_r1, vr1 - 0.04, vr1, z_wain, z_wain + 0.045, "SlateCap")
            b_arch.box(u_r1 - 0.03, u_r1, vr0 + 0.03, vr1 - 0.03, z_fl + 0.022, z_wain, "TileWall")
            b_arch.box(u_r1 - 0.04, u_r1, vr0 + 0.03, vr1 - 0.03, z_wain, z_wain + 0.045, "SlateCap")
            # L-shaped East-wall articulated 3-sink quartz vanity (v: vr0+0.35 .. vr1-1.95) + brushed stainless towel/waste!
            if is_west:
                add_restroom_vanity_v(b_furn, u_r1 - 0.62, u_r1 - 0.04, vr0 + 0.35, vr1 - 2.00, z_fl + 0.022, n_sinks=3)
                # Brushed stainless recessed paper-towel dispenser w/ slot & paper lip + open-top chute waste bin!
                b_furn.box(u_r1 - 0.16, u_r1 - 0.04, vr1 - 1.94, vr1 - 1.60, z_fl + 1.15, z_fl + 1.62, "Stainless")
                b_furn.box(u_r1 - 0.17, u_r1 - 0.15, vr1 - 1.88, vr1 - 1.66, z_fl + 1.17, z_fl + 1.21, "SteelDark")
                b_furn.box(u_r1 - 0.165, u_r1 - 0.145, vr1 - 1.84, vr1 - 1.70, z_fl + 1.11, z_fl + 1.17, "Ceramic")
                b_furn.box(u_r1 - 0.36, u_r1 - 0.06, vr1 - 1.94, vr1 - 1.60, z_fl + 0.022, z_fl + 0.64, "Stainless")
                b_furn.box(u_r1 - 0.33, u_r1 - 0.10, vr1 - 1.90, vr1 - 1.64, z_fl + 0.642, z_fl + 0.66, "SteelDark")
            else:
                add_restroom_vanity_v(b_furn, u_r0 + 0.04, u_r0 + 0.62, vr0 + 0.35, vr1 - 2.00, z_fl + 0.022, n_sinks=3)
            # 3 Floor-pilastered toilet stalls along North wall w/ middle stall door wide open (+65 deg outward!)
            sw = (u_r1 - u_r0 - 0.24) / 3.0
            for k in range(3):
                su0 = u_r0 + 0.12 + k * sw
                b_furn.box(su0, su0 + 0.03, vr1 - 1.50, vr1 - 0.04, z_fl + 0.22, z_fl + 1.92, "StallPart")
                b_furn.box(su0, su0 + 0.03, vr1 - 1.50, vr1 - 1.42, z_fl + 0.022, z_fl + 0.22, "Chrome")
                if k == 1:
                    # Outward-swung stall door + chrome horizontal side/rear ADA grab bars + TP dispenser!
                    b_furn.rot_box(su0 + 0.24, vr1 - 1.84, z_fl + 0.22, z_fl + 1.92, sw - 0.12, 0.03, 62.0, "StallPart")
                    b_furn.box(su0 + 0.04, su0 + 0.08, vr1 - 1.12, vr1 - 0.18, z_fl + 0.84, z_fl + 0.88, "Chrome")
                    b_furn.box(su0 + 0.18, su0 + sw - 0.18, vr1 - 0.12, vr1 - 0.08, z_fl + 0.90, z_fl + 0.94, "Chrome")
                    b_furn.box(su0 + 0.04, su0 + 0.13, vr1 - 0.98, vr1 - 0.72, z_fl + 0.64, z_fl + 0.78, "Stainless")
                else:
                    b_furn.box(su0 + 0.03, su0 + sw - 0.03, vr1 - 1.50, vr1 - 1.46, z_fl + 0.22, z_fl + 1.92, "StallPart")
                add_toilet(b_furn, su0 + sw * 0.5, vr1 - 0.42, z_fl + 0.022, yaw_deg=180.0)
            _troffer(b_arch, coll, f"L_Twr_{tag}_F{fi+1}_RR1", 0.5 * (u_r0 + u_r1), vr0 + 2.0, z_cl, energy=190.0, sx=1.2, sy=0.55)
            _troffer(b_arch, coll, f"L_Twr_{tag}_F{fi+1}_RR2", 0.5 * (u_r0 + u_r1), vr1 - 1.8, z_cl, energy=190.0, sx=1.2, sy=0.55)
            # Illuminated green EXIT sign hanging in corridor near North & South stairwell doors (packs 12th texture!)
            for ev_s in (V_T0 + 3.0 * BAY_W, V_T0 + 19.0 * BAY_W):
                b_arch.box(um - 0.28, um + 0.28, ev_s - 0.03, ev_s + 0.03, z_cl - 0.26, z_cl - 0.04, "SteelDark")
                b_arch.sign_quad((um - 0.26, ev_s + 0.042, z_cl - 0.24), (um + 0.26, ev_s + 0.042, z_cl - 0.24),
                                 (um + 0.26, ev_s + 0.042, z_cl - 0.06), (um - 0.26, ev_s + 0.042, z_cl - 0.06), "TexExit")

        # Furnish Representative Dorm Rooms & Floor Study Lounges on F1, F2, F3, F5 (+ light lights in corridor)
        if fi in (0, 1, 2, 4):
            # Corridor troffers
            for cv_i, cv_l in enumerate((-26.0, -10.0, 6.0, 22.0)):
                _troffer(b_arch, coll, f"L_Twr_{tag}_F{fi+1}_Cor_{cv_i}", um, cv_l, z_cl, energy=110.0, sx=0.9, sy=0.45)
            # Furnish outer-wing dorm rooms across ALL non-stair bays on F1, F2, F5!
            for bi in range(N_BAYS):
                if bi in STAIR_BAYS:
                    continue
                bv0 = max(V_T0 + WALL_T + 0.08, V_T0 + bi * BAY_W + 0.08)
                bv1 = min(V_T1 - WALL_T - 0.08, V_T0 + (bi + 1) * BAY_W - 0.08)
                # Outer room
                u_o0, u_o1 = (ui0 + 0.04, uc0 - 0.12) if is_west else (uc1 + 0.12, ui1 - 0.04)
                _furnish_dorm_room(b_furn, u_o0, u_o1, bv0, bv1, z_fl, is_outer_left=is_west, room_idx=bi)
                # Inner wing room (North & South projecting wings)
                if bi in (0, 1, 2, 3, 4, 5, 17, 18, 19, 20, 21):
                    u_i0, u_i1 = (uc1 + 0.12, ui1 - 0.04) if is_west else (ui0 + 0.04, uc0 - 0.12)
                    _furnish_dorm_room(b_furn, u_i0, u_i1, bv0, bv1, z_fl, is_outer_left=(not is_west), room_idx=bi + 30)
                # Hero room native ceiling lights on representative rooms (bays 0, 5, 8, 14, 20)
                if bi in (0, 5, 8, 14, 20):
                    _troffer(b_arch, coll, f"L_Twr_{tag}_F{fi+1}_Rm_{bi}", 0.5 * (u_o0 + u_o1), 0.5 * (bv0 + bv1), z_cl, energy=145.0, sx=1.0, sy=0.5)
            # Floor Study Lounge at North End Core (bay 16 inner blank-core / bay 21)
            u_lg0, u_lg1 = (uc1 + 0.15, ui1 - 0.10) if is_west else (ui0 + 0.10, uc0 - 0.15)
            add_plush_sofa(b_furn, 0.5 * (u_lg0 + u_lg1), BAY_V[15], z_fl, yaw_deg=0.0, length=2.00, fab_mat="FabNavy")
            add_study_table(b_furn, 0.5 * (u_lg0 + u_lg1), BAY_V[16], z_fl, lu=1.70, lv=0.90, yaw_deg=0.0, chairs=2, chair_mat="FabGold")


def build_interior_upper(coll, mats):
    b_f2_arch = BMBuilder("SHRV_Int_F2_Architecture", mats)
    b_f2_furn = BMBuilder("SHRV_Int_F2_Furniture", mats)
    _build_f2_commons(b_f2_arch, b_f2_furn, coll)

    b_tw_arch = BMBuilder("SHRV_Int_Towers_Architecture", mats)
    b_tw_furn = BMBuilder("SHRV_Int_Towers_Furniture", mats)
    _build_tower_interiors(b_tw_arch, b_tw_furn, coll, U_W0, U_W1, "W", is_west=True)
    _build_tower_interiors(b_tw_arch, b_tw_furn, coll, U_E0, U_E1, "E", is_west=False)

    return [
        b_f2_arch.finalize(coll),
        b_f2_furn.finalize(coll),
        b_tw_arch.finalize(coll),
        b_tw_furn.finalize(coll),
    ]
