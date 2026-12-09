"""
Level 1 Museum-Grade Interior for Rank 179: Kozuch Football Performance Complex (KFPC):
  1. Blake Lobby 3-Story Grand Recruiting Atrium (exact match to populous_03_welcome_lobby.jpg!)
  2. Sports Medicine & Hydrotherapy Recovery Suite (exact match to populous_05_training_2.jpg!)
  3. Boilermaker Player Locker Room (44 custom walnut/black illuminated lockers) & ADA Restroom Core
  4. Dauch Strength & Conditioning Weight Room (2-story soaring volume, 16 power racks, indoor FieldTurf lane & nutrition bar!)
"""
import math
from kfpc_core import (
    U_W, U_MOLL_W, U_MOLL_E, U_EAST_W, U_EAST_ST, U_E,
    V_S_EAST, V_S_REC, V_S_MAIN, V_S_MOLL, V_N_MAIN, V_N_TOW,
    Z_L1, Z_L1_CEIL, Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL,
)
from kfpc_fixtures import (
    add_partition, add_football_locker, add_squat_rack,
    add_swivel_chair, add_sculpted_toilet, add_trophy_pedestal, add_club_chair,
)


def build_interior_l1(mg):
    zf = Z_L1
    zc1 = Z_L1_CEIL
    zc2 = Z_L2_CEIL

    # =========================================================================
    # 1. BLAKE LOBBY 3-STORY GRAND ATRIUM (u = -82.4..-54.0, v = -5.0..+21.6)
    # Exact match to populous_03_welcome_lobby.jpg!
    # =========================================================================
    obj_lb = "KFPC_Int_BlakeLobby"
    # Dramatic dark architectural paneled East Atrium Feature Wall (u = -54.08, full 3 stories z = 0.25..11.75!)
    add_partition(mg, obj_lb, "u", -54.08, V_S_MAIN + 0.30, 16.40, zf, Z_L3_CEIL, [
        (-1.2, -1, 1, "wood_walnut", True, "tex_suite", 0.72),
    ], wall_mat="wall_dark", cove_sides=(-1,))
    # Towering 'PURDUE FOOTBALL / BLAKE LOBBY' illuminated header wall graphic (facing West -U!)
    mg.box(obj_lb, "steel_black", -54.22, -54.16, 1.40, 13.40, zf + 4.40, zf + 9.40)
    mg.quad_uv(obj_lb, "tex_blake_hdr",
               (-54.235, 13.30, zf + 4.48), (-54.235, 1.50, zf + 4.48),
               (-54.235, 1.50, zf + 9.32), (-54.235, 13.30, zf + 9.32))
    # 4 Illuminated Championship Glass Trophy Display Cases lined cleanly along the Blake Lobby feature wall!
    mg.box(obj_lb, "charcoal", -55.30, -54.18, 2.20, 12.60, zf + 0.012, zf + 0.88)
    for tv in (3.5, 6.1, 8.7, 11.3):
        add_trophy_pedestal(mg, obj_lb, -54.74, tv, zf + 0.88, w=0.82, d=0.92)
    # Towering Vertical Firefly LED Season Schedule Monolith right beside feature wall (populous_03_welcome_lobby.jpg!)
    mg.box(obj_lb, "charcoal", -55.10, -54.20, 13.80, 16.30, zf + 0.012, zf + 9.80)
    mg.quad_uv(obj_lb, "tex_sched_led",
               (-55.118, 16.18, zf + 2.20), (-55.118, 13.92, zf + 2.20),
               (-55.118, 13.92, zf + 9.55), (-55.118, 16.18, zf + 9.55))

    # 2 Iconic Angled Black Museum Exhibit Monoliths ('CRADLE OF QUARTERBACKS' & 'HISTORY & TRADITION'!)
    # Placed cleanly on South-West side of Blake Lobby angled toward arriving guests & glass curtain wall!
    mg.box_rot(obj_lb, "charcoal", -68.20, 1.60, zf + 0.012, zf + 3.45, 22.0, -3.40, 3.40, -0.32, 0.32)
    # Crisp Cradle of Quarterbacks graphic panel on North-West face of monolith
    a1 = math.radians(22.0)
    ca1, sa1 = math.cos(a1), math.sin(a1)
    def mp1(du, dv, dz):
        return (-68.20 + du * ca1 - dv * sa1, 1.60 + du * sa1 + dv * ca1, zf + dz)
    mg.quad_uv(obj_lb, "tex_cradle_qb", mp1(3.15, 0.338, 0.45), mp1(-3.15, 0.338, 0.45),
               mp1(-3.15, 0.338, 3.25), mp1(3.15, 0.338, 3.25))
    mg.box_rot(obj_lb, "charcoal", -62.50, -1.80, zf + 0.012, zf + 3.35, -18.0, -2.40, 2.40, -0.28, 0.28)
    a2 = math.radians(-18.0)
    ca2, sa2 = math.cos(a2), math.sin(a2)
    def mp2(du, dv, dz):
        return (-62.50 + du * ca2 - dv * sa2, -1.80 + du * sa2 + dv * ca2, zf + dz)
    mg.quad_uv(obj_lb, "tex_history", mp2(2.20, 0.298, 0.45), mp2(-2.20, 0.298, 0.45),
               mp2(-2.20, 0.298, 3.15), mp2(2.20, 0.298, 3.15))

    # Blake Lobby Modern Recruiting Lounge on Black-and-Gold Geometric Grid Rug (exact match to populous_03_welcome_lobby.jpg!)
    mg.quad_uv(obj_lb, "tex_lobby_rug", (-71.50, 5.20, zf + 0.016), (-59.50, 5.20, zf + 0.016),
               (-59.50, 14.20, zf + 0.016), (-71.50, 14.20, zf + 0.016))
    # Double-sided Cream & Charcoal Modular Center Lounge Sofa (exact match to photo!)
    mg.box(obj_lb, "fabric_charcoal", -67.80, -63.00, 8.60, 10.60, zf + 0.08, zf + 0.436)
    for si in range(3):
        su0 = -67.65 + si * 1.56
        mg.cushion_box(obj_lb, "fabric_charcoal", su0, su0 + 1.48, 8.64, 9.52, zf + 0.450, zf + 0.56, bevel=0.04)
        mg.cushion_box(obj_lb, "fabric_charcoal", su0, su0 + 1.48, 9.68, 10.56, zf + 0.450, zf + 0.56, bevel=0.04)
        mg.cushion_box(obj_lb, "fabric_cream", su0 + 0.04, su0 + 1.44, 9.42, 9.78, zf + 0.572, zf + 1.08, bevel=0.05)
    # 2 Sculpted Curved U-Back Cream Populous Club Chairs + Low Matte-Black Coffee Tables + Black Ottomans!
    for cu, cv in [(-69.80, 11.40), (-69.80, 13.00)]:
        add_club_chair(mg, obj_lb, cu, cv, zf + 0.018, ang_deg=-90.0, mat="fabric_cream")
    for tu0, tu1, tv0, tv1 in [(-67.2, -64.4, 11.4, 12.8), (-66.8, -64.0, 6.4, 7.8)]:
        mg.box(obj_lb, "steel_black", tu0, tu1, tv0, tv1, zf + 0.38, zf + 0.43)
        for lx in (tu0 + 0.08, tu1 - 0.08):
            for ly in (tv0 + 0.08, tv1 - 0.08):
                mg.pipe(obj_lb, "steel_black", (lx, ly, zf + 0.028), (lx, ly, zf + 0.368), 0.022, segs=8)
    mg.cushion_box(obj_lb, "fabric_charcoal", -62.2, -60.6, 11.6, 12.6, zf + 0.10, zf + 0.46, bevel=0.04)
    mg.cushion_box(obj_lb, "fabric_charcoal", -62.2, -60.6, 6.6, 7.6, zf + 0.10, zf + 0.46, bevel=0.04)

    # Monumental Open Steel-and-Oak Atrium Staircase climbing from Blake Lobby L1 -> L2 North Overlook Balcony!
    n_st = 22
    for st in range(n_st):
        su0 = -74.50 + st * 0.42
        sz = zf + 0.18 + st * ((Z_L2 - zf - 0.18) / n_st)
        mg.box(obj_lb, "wood_oak", su0, su0 + 0.38, 17.60, 20.60, sz - 0.06, sz)
    for sv_s in (17.42, 20.78):
        mg.pipe(obj_lb, "steel_black", (-74.60, sv_s, zf + 0.08), (-65.20, sv_s, Z_L2 - 0.14), 0.12, segs=8)
        mg.pipe(obj_lb, "stainless_saf", (-74.60, sv_s, zf + 0.98), (-65.10, sv_s, Z_L2 + 1.04), 0.028, segs=8)
        # Grounded bottom newel post at tread 1 (u = -74.60) + 4 intermediate stanchions + top landing post!
        mg.cyl(obj_lb, "stainless_saf", -74.60, sv_s, zf + 0.024, zf + 0.96, 0.024, segs=10)
        for pi in range(1, 5):
            t_p = pi / 5.0
            pu = -74.60 + t_p * 9.50
            pz_b = zf + 0.22 + t_p * (Z_L2 - zf - 0.32)
            mg.cyl(obj_lb, "stainless_saf", pu, sv_s, pz_b + 0.06, pz_b + 0.86, 0.018, segs=8)
        mg.cyl(obj_lb, "stainless_saf", -65.10, sv_s, Z_L2 + 0.024, Z_L2 + 1.02, 0.022, segs=10)
    # 2F Atrium Overlook Glass Balustrade along v = 16.56 (u = -65.20..-54.20, aligned cleanly with stair landing!)
    mg.box(obj_lb, "stainless_saf", -65.20, -54.20, 16.52, 16.60, Z_L2 + 0.01, Z_L2 + 0.12)
    mg.pipe(obj_lb, "stainless_saf", (-65.20, 16.56, Z_L2 + 1.12), (-54.20, 16.56, Z_L2 + 1.12), 0.026, segs=8)
    mg.quad_glass_outward(obj_lb, "glass_clear", (-65.15, 16.56, Z_L2 + 0.13), (-54.25, 16.56, Z_L2 + 0.13),
                          (-54.25, 16.56, Z_L2 + 1.09), (-65.15, 16.56, Z_L2 + 1.09))
    # Linear LED ceiling light strips + recessed square downlights in Blake Lobby 3-story acoustic ceiling!
    for lu in (-78.0, -72.0, -66.0, -60.0):
        for lv in (0.0, 6.0, 12.0, 18.0):
            mg.box(obj_lb, "led_white", lu - 0.18, lu + 0.18, lv - 0.18, lv + 0.18, Z_L3_CEIL - 0.025, Z_L3_CEIL - 0.002)
    mg.box(obj_lb, "led_white", -57.20, -56.90, 0.50, 15.80, Z_L3_CEIL - 0.03, Z_L3_CEIL - 0.002)

    # =========================================================================
    # 2. SPORTS MEDICINE & HYDROTHERAPY RECOVERY SUITE (u = -54.0..-28.8, v = -5.0..+21.6)
    # Exact match to populous_05_training_2.jpg!
    # =========================================================================
    obj_hy = "KFPC_Int_Hydrotherapy"
    # Dark Slate Floor Deck across Hydrotherapy Pool Zone (u = -53.9..-38.5, v = -4.9..+16.0)
    mg.box(obj_hy, "floor_slate", -53.85, -38.60, -4.95, 16.00, zf + 0.010, zf + 0.020)
    add_partition(mg, obj_hy, "u", -38.50, -4.95, 16.00, zf, zc1, [
        (5.5, 1, 1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_dark")
    add_partition(mg, obj_hy, "v", 16.05, -53.95, -28.90, zf, zc1, [
        (-46.2, 1, 1, "wood_walnut", True, "tex_suite", 0.65),
        (-33.5, 1, -1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_dark")

    # Iconic North Hydrotherapy Feature Wall (v = 15.92, facing South -V — exact match to populous_05_training_2.jpg!):
    # Center 3D Faceted Charcoal Geometric Tile Pillar w/ Bold Gold-Rimmed Motion P!
    mg.box(obj_hy, "charcoal", -48.30, -44.10, 15.82, 15.96, zf + 0.022, zc1 - 0.02)
    mg.quad_uv(obj_hy, "tex_hydro_p",
               (-48.24, 15.805, zf + 0.04), (-44.16, 15.805, zf + 0.04),
               (-44.16, 15.805, zc1 - 0.04), (-48.24, 15.805, zc1 - 0.04))
    # Flanking Backlit Brushed-Gold Accent Bands ('PURDUE' left, 'FOOTBALL' right) + Twin Wall-Mounted Flat-Screen TVs!
    mg.box(obj_hy, "gold_purdue", -53.70, -48.34, 15.85, 15.95, zf + 1.48, zf + 2.78)
    mg.quad_uv(obj_hy, "tex_hydro_purdue",
               (-53.66, 15.838, zf + 1.50), (-48.38, 15.838, zf + 1.50),
               (-48.38, 15.838, zf + 2.76), (-53.66, 15.838, zf + 2.76))
    mg.box(obj_hy, "gold_purdue", -44.06, -38.70, 15.85, 15.95, zf + 1.48, zf + 2.78)
    mg.quad_uv(obj_hy, "tex_hydro_fb",
               (-44.02, 15.838, zf + 1.50), (-38.74, 15.838, zf + 1.50),
               (-38.74, 15.838, zf + 2.76), (-44.02, 15.838, zf + 2.76))
    for tv_u in (-52.72, -39.68):
        mg.box(obj_hy, "steel_black", tv_u - 0.80, tv_u + 0.80, 15.72, 15.82, zf + 1.66, zf + 2.60)
        mg.quad_uv(obj_hy, "tex_aud_screen", (tv_u - 0.74, 15.706, zf + 1.71), (tv_u + 0.74, 15.706, zf + 1.71),
                   (tv_u + 0.74, 15.706, zf + 2.55), (tv_u - 0.74, 15.706, zf + 2.55))
    # Twin Sunken Mosaic-Blue Hot & Cold Plunge Pools flanking the Central Slate Pier (u = -48.0..-44.4)!
    # Raised slate deck + curb framing sunken mosaic-blue tile basins w/ translucent turquoise water surface & stainless handrails!
    mg.box(obj_hy, "floor_slate", -48.00, -44.40, 3.816, 15.76, zf + 0.032, zf + 0.34)
    mg.box(obj_hy, "stainless_saf", -46.32, -46.08, 4.10, 15.50, zf + 0.352, zf + 0.368)  # Central stainless pier drain!
    mg.box(obj_hy, "floor_slate", -53.80, -38.65, 1.40, 3.80, zf + 0.032, zf + 0.34)
    mg.box(obj_hy, "stainless_saf", -53.40, -39.00, 2.50, 2.76, zf + 0.352, zf + 0.368)  # Front transverse trench drain!
    for pu0, pu1 in [(-53.60, -48.04), (-44.36, -38.80)]:
        mg.box(obj_hy, "pool_mosaic", pu0, pu1, 3.84, 15.74, zf + 0.032, zf + 0.14)  # Mosaic blue pool bed
        mg.quad_glass_outward(obj_hy, "pool_water", (pu0 + 0.04, 3.88, zf + 0.28), (pu1 - 0.04, 3.88, zf + 0.28),
                              (pu1 - 0.04, 15.70, zf + 0.28), (pu0 + 0.04, 15.70, zf + 0.28))
        # Curved brushed-stainless pool entry handrails flanking entry steps!
        ru_a = pu1 - 0.45 if pu0 < -46.0 else pu0 + 0.45
        ru_b = pu1 - 2.10 if pu0 < -46.0 else pu0 + 2.10
        for ru in (ru_a, ru_b):
            mg.pipe(obj_hy, "stainless_saf", (ru, 3.60, zf + 0.352), (ru, 3.60, zf + 1.24), 0.026, segs=10)
            mg.pipe(obj_hy, "stainless_saf", (ru, 3.60, zf + 1.24), (ru, 5.60, zf + 0.82), 0.026, segs=10)
            mg.pipe(obj_hy, "stainless_saf", (ru, 5.60, zf + 0.82), (ru, 5.60, zf + 0.152), 0.026, segs=10)
    # Recessed Glowing Cove Ceiling Soffit above the central hydrotherapy pier (populous_05_training_2.jpg!)
    mg.box(obj_hy, "led_gold", -48.10, -48.00, 3.80, 15.75, zc1 - 0.08, zc1 - 0.012)
    mg.box(obj_hy, "led_gold", -44.40, -44.30, 3.80, 15.75, zc1 - 0.08, zc1 - 0.012)
    # Adjacent Athletic Training & Taping Bay (u = -38.4..-29.15, v = -4.9..+16.0): Bright clinical suite w/ detailed taping tables, hydrocollators & cabinetry!
    mg.box(obj_hy, "floor_gym", -38.38, -29.15, -4.90, 15.95, zf + 0.010, zf + 0.020)
    for ti in range(6):
        tv_t = -2.20 + ti * 2.85
        mg.box(obj_hy, "charcoal", -36.72, -34.68, tv_t - 0.36, tv_t + 0.36, zf + 0.032, zf + 0.12)
        mg.box(obj_hy, "wood_walnut", -36.80, -34.60, tv_t - 0.42, tv_t + 0.42, zf + 0.132, zf + 0.776)
        for dv_d in (-0.20, 0.20):
            mg.box(obj_hy, "wood_oak", -34.588, -34.570, tv_t + dv_d - 0.16, tv_t + dv_d + 0.16, zf + 0.20, zf + 0.70)
            mg.box(obj_hy, "chrome", -34.558, -34.544, tv_t + dv_d - 0.06, tv_t + dv_d + 0.06, zf + 0.60, zf + 0.63)
        mg.cushion_box(obj_hy, "leather_black", -36.85, -34.55, tv_t - 0.45, tv_t + 0.45, zf + 0.788, zf + 0.90, bevel=0.04)
        # Detailed athletic taping caddy (organizer tray + 2 white tape rolls + gold pre-wrap roll!)
        mg.box(obj_hy, "steel_black", -36.74, -36.32, tv_t - 0.38, tv_t - 0.06, zf + 0.912, zf + 0.945)
        mg.cyl(obj_hy, "hdpe_white", -36.62, tv_t - 0.28, zf + 0.956, zf + 1.03, 0.052, segs=10)
        mg.cyl(obj_hy, "hdpe_white", -36.44, tv_t - 0.28, zf + 0.956, zf + 1.03, 0.052, segs=10)
        mg.cyl(obj_hy, "gold_purdue", -36.53, tv_t - 0.14, zf + 0.956, zf + 1.045, 0.045, segs=10)
    # East-wall Articulated Clinical Walnut/Quartz Rehab Credenza (recessed toe-kick, cabinet doors/drawers/pulls!) + Detailed Hydrocollators!
    mg.box(obj_hy, "charcoal", -29.96, -29.28, -1.16, 11.36, zf + 0.032, zf + 0.115)
    mg.box(obj_hy, "wood_walnut", -30.10, -29.28, -1.20, 11.40, zf + 0.128, zf + 0.88)
    mg.box(obj_hy, "counter_quartz", -30.18, -29.24, -1.28, 11.48, zf + 0.892, zf + 0.95)
    for di in range(8):
        dv_c = -0.40 + di * 1.50
        mg.box(obj_hy, "wood_oak", -30.128, -30.112, dv_c - 0.64, dv_c + 0.64, zf + 0.18, zf + 0.64)
        mg.box(obj_hy, "wood_oak", -30.128, -30.112, dv_c - 0.64, dv_c + 0.64, zf + 0.67, zf + 0.84)
        mg.box(obj_hy, "chrome", -30.148, -30.138, dv_c - 0.08, dv_c + 0.08, zf + 0.74, zf + 0.77)
        mg.box(obj_hy, "chrome", -30.148, -30.138, dv_c - 0.04, dv_c + 0.04, zf + 0.50, zf + 0.60)
    for ci in range(4):
        cv_c = 0.0 + ci * 2.80
        mg.box(obj_hy, "wood_walnut", -29.85, -29.28, cv_c - 1.15, cv_c + 1.15, zf + 1.65, zf + 2.40)
        mg.box(obj_hy, "chrome", -29.88, -29.862, cv_c - 0.06, cv_c + 0.06, zf + 1.78, zf + 1.94)
        # Detailed stainless steel hydrocollator heating unit (rubber feet, tank, hinged lid, black arched handle, dial gauge & switch!)
        for fx in (-29.90, -29.45):
            for fy in (cv_c - 0.28, cv_c + 0.28):
                mg.cyl(obj_hy, "steel_black", fx, fy, zf + 0.962, zf + 0.992, 0.024, segs=8)
        mg.box(obj_hy, "stainless_saf", -29.95, -29.40, cv_c - 0.34, cv_c + 0.34, zf + 1.004, zf + 1.32)
        mg.box(obj_hy, "chrome", -29.98, -29.38, cv_c - 0.36, cv_c + 0.36, zf + 1.332, zf + 1.362)
        mg.pipe(obj_hy, "steel_black", (-29.68, cv_c - 0.14, zf + 1.405), (-29.68, cv_c + 0.14, zf + 1.405), 0.014, segs=8)
        mg.box(obj_hy, "hdpe_white", -29.972, -29.962, cv_c - 0.055, cv_c + 0.055, zf + 1.16, zf + 1.27)
        mg.box(obj_hy, "safety_red", -29.972, -29.962, cv_c + 0.12, cv_c + 0.18, zf + 1.18, zf + 1.24)
    # Sports-medicine wall graphic, wall clock & stainless paper-towel dispenser on Training Bay walls
    mg.box(obj_hy, "steel_black", -38.36, -38.30, 8.20, 11.40, zf + 1.35, zf + 2.85)
    mg.quad_uv(obj_hy, "tex_history", (-38.285, 8.28, zf + 1.42), (-38.285, 11.32, zf + 1.42),
               (-38.285, 11.32, zf + 2.78), (-38.285, 8.28, zf + 2.78))
    mg.box(obj_hy, "steel_black", -33.85, -33.35, 15.88, 15.94, zf + 2.45, zf + 2.95)
    mg.box(obj_hy, "hdpe_white", -33.80, -33.40, 15.856, 15.868, zf + 2.50, zf + 2.90)
    mg.box(obj_hy, "stainless_saf", -29.42, -29.26, 11.80, 12.22, zf + 1.28, zf + 1.72)
    # Recessed bright ceiling LED troffers over Athletic Training Bay
    for lv_l in (-1.0, 4.0, 9.0, 13.5):
        for lu_l in (-36.0, -31.8):
            mg.box(obj_hy, "led_white", lu_l - 0.65, lu_l + 0.65, lv_l - 0.24, lv_l + 0.24, zc1 - 0.03, zc1 - 0.004)

    # =========================================================================
    # 3. BOILERMAKER PLAYER LOCKER ROOM (u = -28.6..+32.0) & L1 ADA RESTROOM CORE
    # =========================================================================
    obj_lk = "KFPC_Int_LockerRoom"
    mg.box(obj_lk, "floor_carpet", -28.60, 23.80, V_S_MOLL + 0.30, V_N_MAIN - 0.30, zf + 0.010, zf + 0.020)
    add_partition(mg, obj_lk, "u", -28.65, V_S_MOLL + 0.30, V_N_MAIN - 0.30, zf, zc1, [
        (12.5, 1, 1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_dark")
    add_partition(mg, obj_lk, "u", 24.00, V_S_MAIN + 0.30, V_N_MAIN - 0.30, zf, zc1, [
        (12.5, -1, 1, "wood_walnut", True, "tex_suite", 0.65),
        (-1.2, -1, 1, "wood_walnut", False, "tex_suite", 0.55),
    ], wall_mat="wall_dark")
    add_partition(mg, obj_lk, "u", 32.00, V_S_MAIN + 0.30, V_N_MAIN - 0.30, zf, zc1, [
        (12.5, 1, 1, "wood_walnut", True, "tex_suite", 0.75),
    ], wall_mat="wall_dark")
    # 48 Custom Illuminated Walnut & Charcoal Purdue Football Lockers FACING INWARD into all 4 open player lounge bays!
    for u_row, ang in [(-24.0, -90.0), (-16.0, 90.0), (-14.8, -90.0), (-6.8, 90.0),
                       (2.0, -90.0), (10.0, 90.0), (11.2, -90.0), (19.2, 90.0)]:
        for li in range(6):
            lv_l = 5.40 + li * 1.15
            add_football_locker(mg, obj_lk, u_row, lv_l, zf, ang_deg=ang)
    # Equipment Issue Counter & Gold Helmet Display in SE Locker Alcove (u = 8..20, v = -2.0..-1.1)
    mg.box(obj_lk, "wood_walnut", 9.0, 19.0, -2.00, -1.25, zf + 0.032, zf + 0.98)
    mg.box(obj_lk, "counter_quartz", 8.85, 19.15, -2.12, -1.12, zf + 0.992, zf + 1.05)
    for hu in (10.8, 12.6, 14.4, 16.2, 18.0):
        mg.oval_cyl(obj_lk, "gold_purdue", hu, -1.62, zf + 1.062, zf + 1.34, 0.14, 0.16, segs=12, ru_top=0.11, rv_top=0.12)
    # Central Player Lounge Tufted Leather Benches on Walnut Frames & Stainless Legs + Black-and-Gold Purdue Runner Rugs!
    for lu_i in (-20.0, -10.8, 6.0, 15.2):
        mg.quad_uv(obj_lk, "tex_lobby_rug", (lu_i - 2.60, 4.90, zf + 0.030), (lu_i + 2.60, 4.90, zf + 0.030),
                   (lu_i + 2.60, 12.10, zf + 0.030), (lu_i - 2.60, 12.10, zf + 0.030))
        for bx in (lu_i - 0.68, lu_i + 0.68):
            for by in (6.55, 8.50, 10.45):
                mg.cyl(obj_lk, "stainless_saf", bx, by, zf + 0.042, zf + 0.228, 0.028, segs=10)
        mg.box(obj_lk, "wood_walnut", lu_i - 0.80, lu_i + 0.80, 6.40, 10.60, zf + 0.240, zf + 0.335)
        mg.box(obj_lk, "gold_purdue", lu_i - 0.82, lu_i + 0.82, 6.38, 10.62, zf + 0.265, zf + 0.305)
        for ci_b in range(3):
            bv0 = 6.44 + ci_b * 1.38
            mg.cushion_box(obj_lk, "leather_black", lu_i - 0.78, lu_i + 0.78, bv0, bv0 + 1.32, zf + 0.348, zf + 0.50, bevel=0.05)
    # Illuminated Locker Room Header Banner raised cleanly ABOVE lockers on West Wall (u = -28.50, z = 2.68..3.94, 0 overlap!)
    mg.box(obj_lk, "steel_black", -28.56, -28.50, 5.40, 14.00, zf + 2.68, zf + 3.96)
    mg.quad_uv(obj_lk, "tex_locker_hdr", (-28.485, 5.50, zf + 2.74), (-28.485, 13.90, zf + 2.74),
               (-28.485, 13.90, zf + 3.90), (-28.485, 5.50, zf + 3.90))
    # Framed Purdue Football Heritage Wall Graphics along South Locker Wall (v = 3.28, facing North +V!)
    mg.box(obj_lk, "steel_black", -23.60, -16.40, 3.24, 3.30, zf + 0.90, zf + 3.20)
    mg.quad_uv(obj_lk, "tex_cradle_qb", (-16.52, 3.318, zf + 0.98), (-23.48, 3.318, zf + 0.98),
               (-23.48, 3.318, zf + 3.12), (-16.52, 3.318, zf + 3.12))
    mg.box(obj_lk, "steel_black", -13.60, -8.00, 3.24, 3.30, zf + 0.90, zf + 3.20)
    mg.quad_uv(obj_lk, "tex_history", (-8.12, 3.318, zf + 0.98), (-13.48, 3.318, zf + 0.98),
               (-13.48, 3.318, zf + 3.12), (-8.12, 3.318, zf + 3.12))
    # Overhead Gold & White Linear Locker Bay Ceiling Halo Strips (disjoint -> 0 SAT!)
    for lu in (-20.0, -10.8, -1.5, 6.0, 15.2):
        for lv in (5.00, 12.00, 15.20):
            mg.box(obj_lk, "led_gold", lu - 1.40, lu + 1.40, lv - 0.16, lv + 0.16, zc1 - 0.04, zc1 - 0.004)
        mg.box(obj_lk, "led_white", lu - 0.22, lu + 0.22, 5.50, 11.50, zc1 - 0.036, zc1 - 0.004)

    # Level 1 ADA Restroom Core (u = 24.10..31.90, v = -5.0..+4.2): Complete 4-wall tile wainscot, twin-basin vanity & open ADA stall!
    add_partition(mg, obj_lk, "v", 4.20, 24.12, 31.88, zf, zc1, [], wall_mat="wall_light")
    mg.box(obj_lk, "floor_slate", 24.12, 31.88, -4.96, 4.10, zf + 0.010, zf + 0.020)
    # Continuous 4-wall ceramic tile wainscot (z = 0.032..1.52) w/ dark slate cap!
    mg.box(obj_lk, "tile_bath", 24.12, 24.18, -4.88, 4.02, zf + 0.032, zf + 1.52)
    mg.box(obj_lk, "tile_bath", 31.82, 31.88, -4.88, 4.02, zf + 0.032, zf + 1.52)
    mg.box(obj_lk, "tile_bath", 24.20, 31.80, 4.04, 4.10, zf + 0.032, zf + 1.52)
    mg.box(obj_lk, "tile_bath", 24.20, 31.80, -4.96, -4.90, zf + 0.032, zf + 1.52)
    # Floating Twin-Basin Quartz Vanity along North Wall (v = 3.42..4.02) w/ Backlit Mirrors, P-Traps, Soap & Towel Dispenser!
    mg.box(obj_lk, "counter_quartz", 25.40, 29.80, 3.42, 4.02, zf + 0.78, zf + 0.85)
    for su in (26.40, 28.60):
        mg.oval_cyl(obj_lk, "porcelain", su, 3.72, zf + 0.66, zf + 0.768, 0.24, 0.19, segs=14, ru_top=0.26, rv_top=0.21)
        mg.oval_cyl(obj_lk, "porcelain", su, 3.72, zf + 0.862, zf + 0.884, 0.25, 0.20, segs=14)
        mg.pipe(obj_lk, "chrome", (su, 3.72, zf + 0.44), (su, 3.72, zf + 0.648), 0.020, segs=8)
        mg.pipe(obj_lk, "chrome", (su, 3.745, zf + 0.45), (su, 4.015, zf + 0.50), 0.020, segs=8)
        mg.pipe(obj_lk, "chrome", (su, 3.94, zf + 0.862), (su, 3.94, zf + 1.05), 0.013, segs=8)
        mg.pipe(obj_lk, "chrome", (su, 3.924, zf + 1.045), (su, 3.78, zf + 1.025), 0.012, segs=8)
        mg.box(obj_lk, "steel_black", su - 0.50, su + 0.50, 3.99, 4.025, zf + 1.16, zf + 2.02)
        mg.box(obj_lk, "mirror", su - 0.46, su + 0.46, 3.968, 3.978, zf + 1.20, zf + 1.98)
        mg.box(obj_lk, "led_white", su - 0.40, su + 0.40, 3.95, 4.02, zf + 2.04, zf + 2.10)
        mg.box(obj_lk, "chrome", su + 0.34, su + 0.44, 3.92, 4.02, zf + 1.02, zf + 1.18)  # Wall soap dispenser
    for lu_r in (26.2, 29.8):
        for lv_r in (-2.2, 1.8):
            mg.cyl(obj_lk, "led_white", lu_r, lv_r, zc1 - 0.03, zc1 - 0.004, 0.16, segs=12)
    mg.box(obj_lk, "stainless_saf", 30.10, 30.52, 3.88, 4.02, zf + 1.18, zf + 1.62)
    mg.box(obj_lk, "stainless_saf", 30.10, 30.52, 3.66, 4.02, zf + 0.032, zf + 0.58)
    # Wide-Open West-Facing ADA Toilet Stall in SE Corner (u = 29.6..31.8, v = -4.9..-1.95) clear & hero-visible!
    mg.box(obj_lk, "charcoal", 29.74, 31.80, -2.02, -1.94, zf + 0.26, zf + 1.92)  # North side partition
    mg.box(obj_lk, "charcoal", 29.58, 29.70, -2.04, -1.92, zf + 0.032, zf + 2.036)  # North pilaster
    mg.box(obj_lk, "charcoal", 29.58, 29.70, -4.88, -4.74, zf + 0.032, zf + 2.036)  # South pilaster
    mg.box(obj_lk, "charcoal", 29.58, 29.70, -4.72, -3.55, zf + 0.26, zf + 1.92)    # South front wing panel
    mg.box(obj_lk, "chrome", 29.58, 29.70, -4.88, -1.92, zf + 2.048, zf + 2.092)    # Continuous chrome headrail
    mg.box_rot(obj_lk, "charcoal", 29.54, -2.14, zf + 0.26, zf + 1.92, 152.0, 0.02, 0.90, -0.024, 0.024)  # Outward open door (-U/+V)!
    add_sculpted_toilet(mg, obj_lk, 31.32, -3.20, zf + 0.032, face_dir="-U")
    mg.pipe(obj_lk, "chrome", (30.40, -2.08, zf + 0.86), (31.60, -2.08, zf + 0.86), 0.020, segs=8)   # Side grab bar
    mg.pipe(obj_lk, "chrome", (31.74, -3.80, zf + 0.86), (31.74, -2.60, zf + 0.86), 0.020, segs=8)   # Rear grab bar
    mg.box(obj_lk, "stainless_saf", 30.85, 31.15, -2.12, -2.04, zf + 0.56, zf + 0.72)                # TP dispenser

    # =========================================================================
    # 4. DAUCH STRENGTH & CONDITIONING WEIGHT ROOM (u = +32.2..+83.2, v = -25.8..+21.6)
    # 20,900 sq ft Soaring 2-Story Double-Height Arena (Z = 0.25..8.45 m!)
    # =========================================================================
    obj_wt = "KFPC_Int_WeightRoom"
    mg.box(obj_wt, "floor_gym", 32.42, 78.48, -25.72, 21.52, zf + 0.010, zf + 0.020)
    mg.box(obj_wt, "floor_gym", 78.52, 83.25, -5.68, 21.52, zf + 0.010, zf + 0.020)
    # Full-Length Indoor Green FieldTurf Acceleration Lane along North Curtain Wall overlooking practice fields!
    mg.quad_uv(obj_wt, "tex_turf_lane", (34.50, 14.50, zf + 0.032), (80.50, 14.50, zf + 0.032),
               (80.50, 20.50, zf + 0.032), (34.50, 20.50, zf + 0.032))
    # 2 Black-and-Gold Prowler Push Sleds on the Indoor Turf Lane w/ crossbars & stacked weight plates!
    for su_sl in (44.0, 66.0):
        mg.box(obj_wt, "steel_black", su_sl - 0.55, su_sl + 0.55, 16.90, 18.10, zf + 0.044, zf + 0.15)
        for sv_p in (17.10, 17.90):
            mg.pipe(obj_wt, "gold_purdue", (su_sl - 0.45, sv_p, zf + 0.162), (su_sl - 0.45, sv_p, zf + 0.96), 0.026, segs=8)
            mg.pipe(obj_wt, "gold_purdue", (su_sl + 0.45, sv_p, zf + 0.162), (su_sl + 0.45, sv_p, zf + 0.96), 0.026, segs=8)
        mg.pipe(obj_wt, "steel_black", (su_sl - 0.45, 17.10, zf + 0.99), (su_sl - 0.45, 17.90, zf + 0.99), 0.024, segs=8)
        mg.pipe(obj_wt, "steel_black", (su_sl + 0.45, 17.10, zf + 0.99), (su_sl + 0.45, 17.90, zf + 0.99), 0.024, segs=8)
        mg.cyl(obj_wt, "steel_black", su_sl, 17.50, zf + 0.162, zf + 0.34, 0.22, segs=14)
        mg.cyl(obj_wt, "gold_purdue", su_sl, 17.50, zf + 0.352, zf + 0.42, 0.20, segs=14)
    # 4 Structural Matte-Black Steel Columns supporting the East Mezzanine Slab edge (v = -2.40, z = 0.27..4.34!)
    for cu_m in (38.0, 50.0, 62.0, 74.0):
        mg.box(obj_wt, "gold_purdue", cu_m - 0.22, cu_m + 0.22, -2.62, -2.18, zf + 0.032, zf + 0.14)
        mg.box(obj_wt, "steel_black", cu_m - 0.18, cu_m + 0.18, -2.58, -2.22, zf + 0.152, zc1 - 0.012)
    # SE Weight Room Cardio Treadmill Row (6 units) + 4 Stepped Plyometric Jump Boxes!
    for ti in range(6):
        tu_c = 50.0 + ti * 4.4
        mg.box(obj_wt, "steel_black", tu_c - 0.45, tu_c + 0.45, -20.8, -18.8, zf + 0.032, zf + 0.22)
        mg.box(obj_wt, "charcoal", tu_c - 0.34, tu_c + 0.34, -20.6, -19.0, zf + 0.232, zf + 0.26)
        mg.box(obj_wt, "steel_black", tu_c - 0.42, tu_c + 0.42, -18.78, -18.62, zf + 0.032, zf + 1.24)
        mg.box(obj_wt, "gold_purdue", tu_c - 0.36, tu_c + 0.36, -18.86, -18.79, zf + 1.02, zf + 1.26)
    for pi, ph in enumerate((0.45, 0.60, 0.75, 0.90)):
        pu_b = 53.0 + pi * 5.2
        mg.box(obj_wt, "steel_black", pu_b - 0.42, pu_b + 0.42, -12.4, -11.56, zf + 0.032, zf + ph)
        mg.box(obj_wt, "gold_purdue", pu_b - 0.40, pu_b + 0.40, -12.38, -11.58, zf + ph + 0.012, zf + ph + 0.04)
    # 16 Heavy Black-and-Gold Sorinex Double-Sided Power Squat Racks w/ Oak Olympic Platforms in 2 Grand Rows!
    for ri, rv in enumerate((9.40, 2.20)):
        for ci in range(8):
            ru_r = 37.50 + ci * 5.60
            add_squat_rack(mg, obj_wt, ru_r, rv, zf, ang_deg=0.0 if ri == 0 else 180.0)
    # Long 2-Tier Dumbbell & Kettlebell Racks along South Mezzanine Under-Wall (v = -5.5..-4.2)
    for du_b in (39.0, 48.0, 57.0, 66.0, 75.0):
        mg.box(obj_wt, "steel_black", du_b - 2.60, du_b + 2.60, -5.20, -4.55, zf + 0.032, zf + 0.86)
        for di in range(8):
            dx_d = du_b - 2.20 + di * 0.62
            mg.cyl(obj_wt, "chrome", dx_d, -4.88, zf + 0.872, zf + 1.00, 0.095, segs=10)
    # Athlete Nutrition & Fueling Smoothie Bar (South-West corner of Weight Room, u = 34..46, v = -22..-16)
    mg.box(obj_wt, "wood_walnut", 35.0, 45.0, -18.2, -17.3, zf + 0.032, zf + 1.056)
    mg.box(obj_wt, "counter_quartz", 34.8, 45.2, -18.4, -17.1, zf + 1.068, zf + 1.124)
    for bu in (36.8, 39.2, 41.6, 44.0):
        mg.cyl(obj_wt, "steel_black", bu, -16.4, zf + 0.032, zf + 0.756, 0.032, segs=10)
        mg.oval_cyl(obj_wt, "leather_black", bu, -16.4, zf + 0.768, zf + 0.844, 0.20, 0.20, segs=14)
    # Massive Hero Weight Room Wall Banner 'BOILER UP • HAMMER DOWN / DAUCH STRENGTH & CONDITIONING' on West Wall (u = 32.16)!
    mg.box(obj_wt, "steel_black", 32.12, 32.18, -0.50, 17.50, zf + 3.60, zf + 7.60)
    mg.quad_uv(obj_wt, "tex_wt_banner", (32.195, -0.35, zf + 3.70), (32.195, 17.35, zf + 3.70),
               (32.195, 17.35, zf + 7.50), (32.195, -0.35, zf + 7.50))
    # Soaring Linear High-Bay Architectural LED Pendants across the 8.45 m Weight Room Ceiling!
    for lu in (38.0, 48.0, 58.0, 68.0, 78.0):
        for lv in (3.0, 10.0, 17.0):
            mg.box(obj_wt, "steel_black", lu - 2.20, lu + 2.20, lv - 0.16, lv + 0.16, zc2 - 0.175, zc2 - 0.04)
            mg.box(obj_wt, "led_white", lu - 2.10, lu + 2.10, lv - 0.12, lv + 0.12, zc2 - 0.214, zc2 - 0.188)
