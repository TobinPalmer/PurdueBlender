"""
Levels 2 & 3 Museum-Grade Interior for Rank 179: Kozuch Football Performance Complex (KFPC):
  Level 2:
    1. Full-Squad Tiered Team Auditorium (4 stepped risers, 40 custom black-and-gold seats, triple cinema screen!)
    2. Player Development Lounge (championship billiard table, cinema lounge, oak hydration bar & study tables!)
    3. Offense / Defense Position Meeting Rooms & Team Lab (conference tables, tactical playbooks & glass overlooks!)
  Level 3:
    4. Head Coach Executive Suite (panoramic practice-field views, walnut executive L-desk, conference table & trophies!)
    5. Football Operations Recruiting War Room (12-seat walnut boardroom & illuminated magnetic depth-chart board!)
    6. Coordinators' Glass-Fronted Offices & NFL Scout Video Suite!
"""
import math
from kfpc_core import (
    U_MOLL_W, U_MOLL_E, U_EAST_W, U_EAST_ST, U_E,
    V_S_REC, V_S_MAIN, V_S_MOLL, V_N_MAIN,
    Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL,
)
from kfpc_fixtures import (
    add_partition, add_auditorium_chair, add_swivel_chair, add_trophy_pedestal,
    add_club_chair, add_football_helmet, add_open_laptop,
)


def build_interior_l2_l3(mg):
    # =========================================================================
    # LEVEL 2 (z = 4.65..8.45 m): STRATEGY, FILM & PLAYER LIFE
    # =========================================================================
    zf2 = Z_L2
    zc2 = Z_L2_CEIL

    # --- 2a. FULL-SQUAD TIERED TEAM AUDITORIUM (u = -53.9..-29.1, v = -4.9..+21.5) ---
    obj_au = "KFPC_Int_L2_Auditorium"
    add_partition(mg, obj_au, "u", -29.12, V_S_MAIN + 0.30, V_N_MAIN - 0.30, zf2, zc2, [
        (16.0, 1, 1, "wood_walnut", True, "tex_suite", 0.65),
        (-1.2, 1, -1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_dark")
    # 4 Dramatic Stepped Carpeted Auditorium Tiers (0.32 m crisp risers w/ gold step nosings + 56 sculpted central-pedestal chairs!)
    for ti in range(4):
        tu0 = -50.80 + ti * 3.40
        tu1 = tu0 + 3.30
        tz_top = zf2 + (4 - ti) * 0.32
        mg.box(obj_au, "floor_carpet", tu0, tu1, -2.60, 14.80, zf2 + 0.012, tz_top)
        mg.box(obj_au, "charcoal", tu1 + 0.012, tu1 + 0.036, -2.60, 14.80, zf2 + 0.012, tz_top - 0.048)
        mg.box(obj_au, "gold_purdue", tu1 + 0.012, tu1 + 0.046, -2.60, 14.80, tz_top - 0.036, tz_top - 0.002)
        for ci in range(7):
            add_auditorium_chair(mg, obj_au, tu0 + 1.50, -1.85 + ci * 1.02, tz_top, ang_deg=-90.0)
            add_auditorium_chair(mg, obj_au, tu0 + 1.50, 7.65 + ci * 1.02, tz_top, ang_deg=-90.0)
        # Warm gold LED aisle step guide strips flanking the center aisle (v = 5.0..6.8)
        mg.box(obj_au, "led_gold", tu1 + 0.048, tu1 + 0.068, 5.05, 6.75, tz_top - 0.14, tz_top - 0.09)
    # Massive Triple-Panel Glowing Game-Film Breakdown Cinema Screen on East Wall (u = -29.22, facing West -U!)
    mg.box(obj_au, "steel_black", -29.36, -29.22, -1.20, 13.60, zf2 + 0.72, zf2 + 3.52)
    mg.quad_uv(obj_au, "tex_aud_screen",
               (-29.375, 13.45, zf2 + 0.80), (-29.375, -1.05, zf2 + 0.80),
               (-29.375, -1.05, zf2 + 3.44), (-29.375, 13.45, zf2 + 3.44))
    # Head Coach Walnut Presentation Podium + Laptop on Front Stage!
    mg.box(obj_au, "wood_walnut", -34.20, -33.40, 5.60, 6.80, zf2 + 0.012, zf2 + 1.116)
    mg.box(obj_au, "gold_purdue", -34.24, -34.212, 5.75, 6.65, zf2 + 0.65, zf2 + 0.92)
    mg.box(obj_au, "steel_black", -34.05, -33.65, 5.95, 6.45, zf2 + 1.128, zf2 + 1.152)
    for lu in (-49.0, -43.0, -37.0, -32.0):
        for lv in (1.0, 6.2, 11.4, 17.5):
            mg.cyl(obj_au, "led_white", lu, lv, zc2 - 0.03, zc2 - 0.004, 0.16, segs=12)

    # --- 2b. PLAYER DEVELOPMENT LOUNGE (u = -28.8..+5.8, v = +3.3..+21.5) ---
    obj_lg = "KFPC_Int_L2_Lounge"
    add_partition(mg, obj_lg, "u", 5.80, V_S_MOLL + 0.30, V_N_MAIN - 0.30, zf2, zc2, [
        (14.5, 1, 1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_light")
    mg.box(obj_lg, "floor_oak", -28.60, 5.60, 4.00, 21.30, zf2 + 0.006, zf2 + 0.016)
    # Championship Black-and-Gold Purdue Billiard Table (centered at u = -19.5, v = 13.5)!
    bu, bv = -19.50, 13.50
    mg.box(obj_lg, "wood_walnut", bu - 1.38, bu + 1.38, bv - 0.78, bv + 0.78, zf2 + 0.64, zf2 + 0.82)
    mg.box(obj_lg, "felt_green", bu - 1.22, bu + 1.22, bv - 0.62, bv + 0.62, zf2 + 0.832, zf2 + 0.855)
    for lx in (bu - 1.15, bu + 1.15):
        for ly in (bv - 0.56, bv + 0.56):
            mg.box(obj_lg, "wood_walnut", lx - 0.09, lx + 0.09, ly - 0.09, ly + 0.09, zf2 + 0.028, zf2 + 0.628)
    # 6 brass corner/side pockets on walnut rail + racked billiard balls + resting cue stick!
    for px in (bu - 1.31, bu, bu + 1.31):
        for py in (bv - 0.71, bv + 0.71):
            mg.cyl(obj_lg, "gold_purdue", px, py, zf2 + 0.832, zf2 + 0.862, 0.052, segs=10)
    for row in range(4):
        for col in range(row + 1):
            bx = bu + 0.45 + row * 0.068
            by = bv + (col - row * 0.5) * 0.068
            mg.cyl(obj_lg, ["gold_purdue", "safety_red", "book_navy", "hdpe_white"][(row + col) % 4], bx, by, zf2 + 0.868, zf2 + 0.922, 0.028, segs=8)
    mg.pipe(obj_lg, "wood_oak", (bu - 1.10, bv - 0.32, zf2 + 0.878), (bu + 0.15, bv - 0.18, zf2 + 0.878), 0.012, 0.008, segs=6)
    # Suspended Gold Billiard Pendant Bar above billiard table
    mg.box(obj_lg, "gold_purdue", bu - 0.95, bu + 0.95, bv - 0.14, bv + 0.14, zc2 - 1.12, zc2 - 0.94)
    mg.box(obj_lg, "led_white", bu - 0.88, bu + 0.88, bv - 0.10, bv + 0.10, zc2 - 1.15, zc2 - 1.13)
    for pu in (bu - 0.70, bu + 0.70):
        mg.pipe(obj_lg, "steel_black", (pu, bv, zc2 - 0.928), (pu, bv, zc2 - 0.02), 0.014, segs=8)
    # Championship Table-Tennis (Ping-Pong) Table w/ Slim Mesh Net, Posts, Red/Black Paddles & Ball at (-19.5, 7.6)!
    pu, pv = -19.50, 7.60
    mg.box(obj_lg, "book_navy", pu - 1.37, pu + 1.37, pv - 0.76, pv + 0.76, zf2 + 0.72, zf2 + 0.77)
    # Slim steel end posts + thin dark mesh net + crisp white top tape
    for py_n in (pv - 0.80, pv + 0.80):
        mg.cyl(obj_lg, "steel_black", pu, py_n, zf2 + 0.774, zf2 + 0.925, 0.010, segs=8)
    mg.box(obj_lg, "charcoal", pu - 0.004, pu + 0.004, pv - 0.785, pv + 0.785, zf2 + 0.782, zf2 + 0.900)
    mg.box(obj_lg, "hdpe_white", pu - 0.005, pu + 0.005, pv - 0.785, pv + 0.785, zf2 + 0.910, zf2 + 0.924)
    # 2 resting paddles + white ping-pong ball on table
    for p_u, p_v, p_m in [(pu - 0.85, pv - 0.25, "safety_red"), (pu + 0.82, pv + 0.28, "steel_black")]:
        mg.oval_cyl(obj_lg, p_m, p_u, p_v, zf2 + 0.782, zf2 + 0.796, 0.085, 0.075, segs=12)
        mg.box(obj_lg, "wood_oak", p_u - 0.16, p_u - 0.085, p_v - 0.018, p_v + 0.018, zf2 + 0.782, zf2 + 0.796)
    mg.sphere(obj_lg, "hdpe_white", pu + 0.24, pv - 0.18, zf2 + 0.800, 0.020, segs=10, rings=6)
    for lx in (pu - 1.05, pu + 1.05):
        for ly in (pv - 0.56, pv + 0.56):
            mg.box(obj_lg, "steel_black", lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, zf2 + 0.028, zf2 + 0.708)
    # Wall-mounted Walnut Billiard Cue Rack w/ 4 Vertical Oak Cues + Framed Purdue Heritage Art on Lounge Walls!
    mg.box(obj_lg, "wood_walnut", -13.40, -11.80, 3.46, 3.56, zf2 + 0.82, zf2 + 2.18)
    for cu_r in (-13.05, -12.75, -12.45, -12.15):
        mg.pipe(obj_lg, "wood_oak", (cu_r, 3.59, zf2 + 0.88), (cu_r, 3.59, zf2 + 2.12), 0.014, 0.008, segs=8)
    mg.box(obj_lg, "steel_black", -23.50, -16.80, 3.45, 3.56, zf2 + 1.05, zf2 + 3.15)
    mg.quad_uv(obj_lg, "tex_cradle_qb", (-16.92, 3.578, zf2 + 1.12), (-23.38, 3.578, zf2 + 1.12),
               (-23.38, 3.578, zf2 + 3.08), (-16.92, 3.578, zf2 + 3.08))
    mg.box(obj_lg, "steel_black", 5.64, 5.70, 15.80, 19.60, zf2 + 1.15, zf2 + 3.10)
    mg.quad_uv(obj_lg, "tex_history", (5.622, 19.50, zf2 + 1.22), (5.622, 15.90, zf2 + 1.22),
               (5.622, 15.90, zf2 + 3.03), (5.622, 19.50, zf2 + 3.03))
    # Leather Sectional Gaming/Media Lounge + CORRECTLY ORIENTED Giant Wall Screen + Area Rug + Club Chairs + Oak Hydration Bar!
    mg.quad_uv(obj_lg, "tex_lobby_rug", (-11.60, 5.40, zf2 + 0.028), (-2.40, 5.40, zf2 + 0.028),
               (-2.40, 11.40, zf2 + 0.028), (-11.60, 11.40, zf2 + 0.028))
    mg.box(obj_lg, "steel_black", -10.50, -3.50, 3.45, 3.58, zf2 + 1.05, zf2 + 3.20)
    mg.quad_uv(obj_lg, "tex_aud_screen", (-3.62, 3.60, zf2 + 1.12), (-10.38, 3.60, zf2 + 1.12),
               (-10.38, 3.60, zf2 + 3.12), (-3.62, 3.60, zf2 + 3.12))
    mg.cushion_box(obj_lg, "leather_black", -10.40, -3.60, 8.80, 9.85, zf2 + 0.10, zf2 + 0.476, bevel=0.05)
    mg.cushion_box(obj_lg, "leather_black", -10.40, -3.60, 9.75, 10.10, zf2 + 0.490, zf2 + 0.96, bevel=0.05)
    add_club_chair(mg, obj_lg, -11.10, 7.60, zf2 + 0.040, ang_deg=-70.0, mat="fabric_cream")
    add_club_chair(mg, obj_lg, -2.90, 7.60, zf2 + 0.040, ang_deg=70.0, mat="fabric_cream")
    mg.box(obj_lg, "wood_walnut", -8.60, -5.40, 6.80, 7.90, zf2 + 0.40, zf2 + 0.46)
    for lx in (-8.45, -5.55):
        for ly in (6.92, 7.78):
            mg.pipe(obj_lg, "steel_black", (lx, ly, zf2 + 0.040), (lx, ly, zf2 + 0.388), 0.022, segs=8)
    # 4 Sunlit Oak Study/Cafe Tables along North Practice-Field Window Bay (v = 18.6)
    for cu_t in (-25.0, -17.0, -9.0, -1.0):
        mg.cyl(obj_lg, "steel_black", cu_t, 18.60, zf2 + 0.028, zf2 + 0.718, 0.045, segs=10)
        mg.cyl(obj_lg, "wood_oak", cu_t, 18.60, zf2 + 0.730, zf2 + 0.775, 0.62, segs=16)
        add_swivel_chair(mg, obj_lg, cu_t - 0.92, 18.60, zf2 + 0.028, ang_deg=-90.0)
        add_swivel_chair(mg, obj_lg, cu_t + 0.92, 18.60, zf2 + 0.028, ang_deg=90.0)
    # Oak Hydration & Fueling Bar along East Wall of Lounge (u = 3.2..5.2, v = 6.0..12.2) w/ Appliances & Footrest Barstools!
    mg.box(obj_lg, "wood_walnut", 4.10, 4.95, 6.20, 12.00, zf2 + 0.028, zf2 + 1.036)
    mg.box(obj_lg, "counter_quartz", 3.95, 5.10, 6.05, 12.15, zf2 + 1.048, zf2 + 1.104)
    mg.box(obj_lg, "stainless_saf", 4.30, 4.88, 6.80, 7.60, zf2 + 1.116, zf2 + 1.62)  # Commercial espresso/smoothie station
    for b_v in (8.6, 9.4, 10.2):
        mg.cyl(obj_lg, "stainless_saf", 4.55, b_v, zf2 + 1.116, zf2 + 1.44, 0.12, segs=10)
    for bv_s in (7.0, 8.4, 9.8, 11.2):
        mg.cyl(obj_lg, "chrome", 3.30, bv_s, zf2 + 0.028, zf2 + 0.736, 0.028, segs=10)
        mg.cyl(obj_lg, "chrome", 3.30, bv_s, zf2 + 0.28, zf2 + 0.305, 0.17, segs=14)
        mg.oval_cyl(obj_lg, "fabric_cream", 3.30, bv_s, zf2 + 0.748, zf2 + 0.824, 0.20, 0.20, segs=14)
        mg.oval_cyl(obj_lg, "fabric_cream", 3.12, bv_s, zf2 + 0.836, zf2 + 1.02, 0.045, 0.18, segs=10)
    for lu in (-24.0, -16.0, -8.0, 0.0):
        for lv in (7.5, 15.0):
            mg.box(obj_lg, "led_white", lu - 0.65, lu + 0.65, lv - 0.30, lv + 0.30, zc2 - 0.03, zc2 - 0.004)

    # --- 2c. POSITION MEETING ROOMS (u = +5.9..+32.0) & EAST MEZZANINE DINING/STUDY OVERLOOK ---
    obj_pm = "KFPC_Int_L2_PositionRooms"
    add_partition(mg, obj_pm, "v", 12.80, 5.92, 31.88, zf2, zc2, [
        (7.4, 1, 1, "wood_walnut", True, "tex_suite", 0.55),
        (20.6, 1, 1, "wood_walnut", True, "tex_suite", 0.55),
    ], wall_mat="wall_light")
    add_partition(mg, obj_pm, "u", 19.00, -4.90, 12.70, zf2, zc2, [], wall_mat="wall_light")
    add_partition(mg, obj_pm, "u", 32.00, -4.90, 21.50, zf2, zc2, [
        (16.5, -1, 1, "wood_walnut", True, "tex_suite", 0.65),
    ], wall_mat="wall_light")
    # Seamless carpet floor finish across Position Meeting Rooms (bridges slab joint cleanly!)
    mg.box(obj_pm, "floor_carpet", 6.00, 18.88, -4.90, 12.66, zf2 + 0.010, zf2 + 0.018)
    mg.box(obj_pm, "floor_carpet", 19.12, 31.86, -4.90, 12.66, zf2 + 0.010, zf2 + 0.018)
    # 2 Detailed Position Meeting Rooms (doorways at 7.4 & 20.6 -> 100% clear of whiteboards at 10.5..16.1 & 23.5..29.1!)
    for ru_c in (13.30, 26.30):
        mg.box(obj_pm, "wood_oak", ru_c - 3.60, ru_c + 3.60, 2.60, 5.40, zf2 + 0.72, zf2 + 0.77)
        for lx in (ru_c - 2.60, ru_c + 2.60):
            mg.box(obj_pm, "steel_black", lx - 0.08, lx + 0.08, 3.10, 4.90, zf2 + 0.030, zf2 + 0.708)
        for cu in (ru_c - 2.60, ru_c - 1.30, ru_c, ru_c + 1.30, ru_c + 2.60):
            add_swivel_chair(mg, obj_pm, cu, 1.90, zf2 + 0.030, ang_deg=0.0)
            add_swivel_chair(mg, obj_pm, cu, 6.10, zf2 + 0.030, ang_deg=180.0)
            add_open_laptop(mg, obj_pm, cu, 3.08, zf2 + 0.77, ang_deg=0.0)
            mg.box(obj_pm, "book_gold", cu - 0.14, cu + 0.14, 4.78, 5.04, zf2 + 0.782, zf2 + 0.818)    # Playbook binder
            mg.cyl(obj_pm, "stainless_saf", cu + 0.28, 3.05, zf2 + 0.782, zf2 + 0.97, 0.032, segs=10)  # Water bottle
        # Tactical Pro Spread Playbook Dry-Erase Whiteboard + Aluminum Marker Tray w/ Markers & Wall Game-Film TV!
        mg.box(obj_pm, "steel_black", ru_c - 2.80, ru_c + 2.80, 12.66, 12.71, zf2 + 1.05, zf2 + 2.85)
        mg.quad_uv(obj_pm, "tex_playbook", (ru_c - 2.74, 12.648, zf2 + 1.10), (ru_c + 2.74, 12.648, zf2 + 1.10),
                   (ru_c + 2.74, 12.648, zf2 + 2.80), (ru_c - 2.74, 12.648, zf2 + 2.80))
        mg.box(obj_pm, "mullion_silver", ru_c - 1.80, ru_c + 1.80, 12.56, 12.68, zf2 + 0.99, zf2 + 1.032)
        for mx, mm in [(ru_c - 0.45, "safety_red"), (ru_c - 0.15, "book_navy"), (ru_c + 0.15, "steel_black")]:
            mg.box(obj_pm, mm, mx - 0.08, mx + 0.08, 12.58, 12.62, zf2 + 1.044, zf2 + 1.064)
        # Wall-mounted game-film monitor on East partition wall
        eu_tv = 18.88 if ru_c < 19.0 else 31.88
        mg.box(obj_pm, "steel_black", eu_tv - 0.06, eu_tv, 4.40, 8.60, zf2 + 1.15, zf2 + 2.75)
        mg.quad_uv(obj_pm, "tex_aud_screen", (eu_tv - 0.075, 8.50, zf2 + 1.22), (eu_tv - 0.075, 4.50, zf2 + 1.22),
                   (eu_tv - 0.075, 4.50, zf2 + 2.68), (eu_tv - 0.075, 8.50, zf2 + 2.68))
        # South-wall walnut credenza + ceiling LED troffers
        mg.box(obj_pm, "wood_walnut", ru_c - 2.40, ru_c + 2.40, -4.65, -4.05, zf2 + 0.030, zf2 + 0.82)
        mg.box(obj_pm, "counter_quartz", ru_c - 2.46, ru_c + 2.46, -4.70, -4.00, zf2 + 0.832, zf2 + 0.88)
        for lu_p in (ru_c - 2.40, ru_c + 2.40):
            for lv_p in (1.20, 7.60):
                mg.box(obj_pm, "led_white", lu_p - 0.65, lu_p + 0.65, lv_p - 0.26, lv_p + 0.26, zc2 - 0.03, zc2 - 0.004)
    # Glass Safety Balustrade + Athlete Nutrition/Study Tables on L2 East Mezzanine overlooking Dauch Weight Room!
    mg.box(obj_pm, "stainless_saf", 32.45, 78.40, -2.10, -2.02, zf2 + 0.01, zf2 + 0.12)
    mg.pipe(obj_pm, "stainless_saf", (32.45, -2.06, zf2 + 1.12), (78.40, -2.06, zf2 + 1.12), 0.026, segs=8)
    mg.quad_glass_outward(obj_pm, "glass_clear", (32.50, -2.06, zf2 + 0.13), (78.35, -2.06, zf2 + 0.13),
                          (78.35, -2.06, zf2 + 1.09), (32.50, -2.06, zf2 + 1.09))
    for mu in (39.0, 50.0, 61.0, 72.0):
        for mv in (-10.0, -18.5):
            mg.box(obj_pm, "wood_oak", mu - 1.80, mu + 1.80, mv - 0.65, mv + 0.65, zf2 + 0.72, zf2 + 0.77)
            mg.box(obj_pm, "steel_black", mu - 1.30, mu - 1.18, mv - 0.45, mv + 0.45, zf2 + 0.012, zf2 + 0.708)
            mg.box(obj_pm, "steel_black", mu + 1.18, mu + 1.30, mv - 0.45, mv + 0.45, zf2 + 0.012, zf2 + 0.708)
            for cu_m in (mu - 0.90, mu + 0.90):
                add_swivel_chair(mg, obj_pm, cu_m, mv - 1.25, zf2 + 0.012, ang_deg=0.0)
                add_swivel_chair(mg, obj_pm, cu_m, mv + 1.25, zf2 + 0.012, ang_deg=180.0)
            mg.box(obj_pm, "led_white", mu - 0.90, mu + 0.90, mv - 0.24, mv + 0.24, zc2 - 0.03, zc2 - 0.004)

    # =========================================================================
    # LEVEL 3 (z = 8.75..11.75 m): HEAD COACH SUITE, WAR ROOM & COORDINATOR OFFICES
    # =========================================================================
    zf3 = Z_L3
    zc3 = Z_L3_CEIL
    obj_l3 = "KFPC_Int_L3_ExecSuites"
    # Main Level 3 East-West Executive Corridor Partition (v = 11.20, u = -53.9..+82.8)
    add_partition(mg, obj_l3, "v", 11.20, -53.90, 82.80, zf3, zc3, [
        (-42.0, -1, 1, "wood_walnut", True, "tex_suite", 0.58),  # Head Coach Executive Suite
        (-27.5, -1, 1, "wood_walnut", True, "tex_suite", 0.65),  # Football Ops Recruiting War Room (100% clear of Depth Chart board!)
        (16.0, -1, 1, "wood_walnut", True, "tex_suite", 0.52),   # Offensive Coordinator Office
        (36.0, -1, 1, "wood_walnut", True, "tex_suite", 0.52),   # Defensive Coordinator Office
        (58.0, -1, 1, "wood_walnut", True, "tex_suite", 0.58),   # NFL Scout & Video Suite
    ], wall_mat="wall_light")
    for cu_w in (-30.0, 4.0, 26.0, 46.0):
        add_partition(mg, obj_l3, "u", cu_w, 11.30, V_N_MAIN - 0.30, zf3, zc3, [], wall_mat="wall_light")

    # --- 3a. HEAD COACH EXECUTIVE SUITE (u = -53.8..-30.1, v = 11.3..21.5, overlooking practice fields!) ---
    mg.box(obj_l3, "floor_oak", -53.70, -30.20, 11.34, 21.45, zf3 + 0.006, zf3 + 0.016)
    mg.quad_uv(obj_l3, "tex_lobby_rug", (-49.50, 13.00, zf3 + 0.028), (-36.50, 13.00, zf3 + 0.028),
               (-36.50, 20.00, zf3 + 0.028), (-49.50, 20.00, zf3 + 0.028))
    # Custom Executive Walnut L-Desk w/ Recessed Toe-Kicks, Articulated Drawers, Gold Pulls, Dual Monitors, Lamp & Spherical Helmet!
    mg.box(obj_l3, "wood_walnut", -48.20, -45.20, 16.40, 17.50, zf3 + 0.73, zf3 + 0.78)
    mg.box(obj_l3, "wood_walnut", -48.20, -47.20, 14.40, 16.388, zf3 + 0.73, zf3 + 0.78)
    mg.box(obj_l3, "charcoal", -48.04, -47.36, 14.54, 15.16, zf3 + 0.040, zf3 + 0.112)
    mg.box(obj_l3, "wood_walnut", -48.10, -47.30, 14.48, 15.20, zf3 + 0.124, zf3 + 0.718)
    mg.box(obj_l3, "charcoal", -45.94, -45.34, 16.52, 17.38, zf3 + 0.040, zf3 + 0.112)
    mg.box(obj_l3, "wood_walnut", -46.00, -45.28, 16.46, 17.44, zf3 + 0.124, zf3 + 0.718)
    # Articulated oak/walnut drawer fronts & gold pulls on BOTH visible pedestal faces (facing camera & corridor!)
    for dz0, dz1 in [(0.16, 0.33), (0.35, 0.51), (0.53, 0.69)]:
        zc_d = 0.5 * (dz0 + dz1)
        mg.box(obj_l3, "wood_oak", -45.268, -45.248, 16.50, 17.40, zf3 + dz0, zf3 + dz1)
        mg.box(obj_l3, "gold_purdue", -45.236, -45.216, 16.86, 17.04, zf3 + zc_d - 0.012, zf3 + zc_d + 0.012)
        mg.box(obj_l3, "wood_oak", -48.128, -48.112, 14.52, 15.16, zf3 + dz0, zf3 + dz1)
        mg.box(obj_l3, "gold_purdue", -48.148, -48.138, 14.76, 14.92, zf3 + zc_d - 0.012, zf3 + zc_d + 0.012)
    for mu in (-47.00, -46.15):
        mg.box(obj_l3, "steel_black", mu - 0.34, mu + 0.34, 17.18, 17.24, zf3 + 0.90, zf3 + 1.32)
        mg.cyl(obj_l3, "chrome", mu, 17.21, zf3 + 0.792, zf3 + 0.888, 0.020, segs=8)
    mg.box(obj_l3, "steel_black", -46.90, -46.25, 16.72, 16.88, zf3 + 0.792, zf3 + 0.814)
    add_swivel_chair(mg, obj_l3, -46.55, 15.70, zf3 + 0.040, ang_deg=0.0)
    add_swivel_chair(mg, obj_l3, -47.10, 18.20, zf3 + 0.040, ang_deg=180.0)
    add_swivel_chair(mg, obj_l3, -45.90, 18.20, zf3 + 0.040, ang_deg=180.0)
    # Executive 8-Seat Conference Table + Trophy Pedestal (shifted clear of plaque!) + Articulated Credenza!
    mg.box(obj_l3, "wood_walnut", -41.40, -36.80, 15.40, 17.40, zf3 + 0.73, zf3 + 0.78)
    for lx in (-40.60, -37.60):
        mg.box(obj_l3, "steel_black", lx - 0.08, lx + 0.08, 15.80, 17.00, zf3 + 0.040, zf3 + 0.718)
    for cu in (-40.6, -39.1, -37.6):
        add_swivel_chair(mg, obj_l3, cu, 14.70, zf3 + 0.040, ang_deg=0.0)
        add_swivel_chair(mg, obj_l3, cu, 18.10, zf3 + 0.040, ang_deg=180.0)
    add_trophy_pedestal(mg, obj_l3, -32.20, 13.30, zf3 + 0.028, w=0.86, d=0.86)
    # Gold desk lamp & TRUE SPHERICAL GOLD PURDUE HELMET w/ black facemask on walnut trophy stand!
    mg.cyl(obj_l3, "gold_purdue", -47.70, 15.10, zf3 + 0.792, zf3 + 0.82, 0.11, segs=12)
    mg.pipe(obj_l3, "gold_purdue", (-47.70, 15.10, zf3 + 0.832), (-47.70, 15.10, zf3 + 1.24), 0.014, segs=8)
    mg.cyl(obj_l3, "fabric_cream", -47.70, 15.10, zf3 + 1.252, zf3 + 1.44, 0.15, segs=14, r_top=0.11)
    add_football_helmet(mg, obj_l3, -47.70, 16.95, zf3 + 0.784, ang_deg=-50.0, with_stand=True)
    # Articulated South-wall walnut credenza w/ recessed dark toe-kick, 6 framed oak cabinet doors & gold handles!
    mg.box(obj_l3, "charcoal", -39.44, -33.56, 11.46, 11.96, zf3 + 0.028, zf3 + 0.110)
    mg.box(obj_l3, "wood_walnut", -39.50, -33.50, 11.42, 12.02, zf3 + 0.122, zf3 + 0.82)
    mg.box(obj_l3, "counter_quartz", -39.58, -33.42, 11.38, 12.06, zf3 + 0.832, zf3 + 0.88)
    for ci_c in range(6):
        cu_c = -38.95 + ci_c * 0.98
        mg.box(obj_l3, "wood_oak", cu_c - 0.44, cu_c + 0.44, 12.032, 12.048, zf3 + 0.18, zf3 + 0.76)
        mg.box(obj_l3, "gold_purdue", cu_c - 0.03, cu_c + 0.03, 12.058, 12.070, zf3 + 0.56, zf3 + 0.70)
    # Framed 'HISTORY & TRADITION' Purdue Heritage Graphic on East Wall (100% clear of trophy stand!)
    mg.box(obj_l3, "steel_black", -30.18, -30.12, 14.80, 18.00, zf3 + 0.90, zf3 + 2.75)
    mg.quad_uv(obj_l3, "tex_history", (-30.195, 17.92, zf3 + 0.96), (-30.195, 14.88, zf3 + 0.96),
               (-30.195, 14.88, zf3 + 2.69), (-30.195, 17.92, zf3 + 2.69))

    # --- 3b. FOOTBALL OPERATIONS RECRUITING WAR ROOM (u = -29.9..+3.9, v = 11.3..21.5) ---
    mg.box(obj_l3, "wood_walnut", -22.50, -6.50, 15.20, 17.80, zf3 + 0.73, zf3 + 0.78)
    for lx in (-20.5, -14.5, -8.5):
        mg.box(obj_l3, "steel_black", lx - 0.10, lx + 0.10, 15.65, 17.35, zf3 + 0.012, zf3 + 0.718)
    for ci in range(7):
        cu = -21.20 + ci * 2.20
        add_swivel_chair(mg, obj_l3, cu, 14.45, zf3 + 0.012, ang_deg=0.0)
        add_swivel_chair(mg, obj_l3, cu, 18.55, zf3 + 0.012, ang_deg=180.0)
        add_open_laptop(mg, obj_l3, cu, 15.62, zf3 + 0.78, ang_deg=0.0)
        mg.box(obj_l3, "book_gold", cu - 0.14, cu + 0.14, 17.24, 17.50, zf3 + 0.792, zf3 + 0.826)
        mg.cyl(obj_l3, "stainless_saf", cu + 0.28, 17.35, zf3 + 0.792, zf3 + 0.98, 0.032, segs=10)
    # East-wall walnut credenza in War Room
    mg.box(obj_l3, "charcoal", 3.22, 3.82, 13.60, 19.40, zf3 + 0.012, zf3 + 0.105)
    mg.box(obj_l3, "wood_walnut", 3.16, 3.86, 13.55, 19.45, zf3 + 0.118, zf3 + 0.82)
    mg.box(obj_l3, "counter_quartz", 3.10, 3.88, 13.48, 19.52, zf3 + 0.832, zf3 + 0.88)
    # Massive Illuminated Magnetic Recruiting & Depth Chart Board on South Partition (v = 11.32, 100% unobstructed!)
    mg.box(obj_l3, "steel_black", -21.50, -7.50, 11.29, 11.36, zf3 + 0.85, zf3 + 2.82)
    mg.quad_uv(obj_l3, "tex_depthchart", (-7.62, 11.375, zf3 + 0.92), (-21.38, 11.375, zf3 + 0.92),
               (-21.38, 11.375, zf3 + 2.75), (-7.62, 11.375, zf3 + 2.75))

    # --- 3c. OFFENSIVE / DEFENSIVE COORDINATORS' OFFICES & L3 SE COACHES' FILM WING (u = +4.1..+82.8) ---
    for ou in (15.0, 36.0, 58.0, 72.0):
        mg.box(obj_l3, "wood_walnut", ou - 1.50, ou + 1.50, 16.60, 17.50, zf3 + 0.72, zf3 + 0.77)
        mg.box(obj_l3, "steel_black", ou - 1.42, ou - 0.82, 16.66, 17.44, zf3 + 0.012, zf3 + 0.708)
        mg.box(obj_l3, "steel_black", ou + 0.82, ou + 1.42, 16.66, 17.44, zf3 + 0.012, zf3 + 0.708)
        add_swivel_chair(mg, obj_l3, ou, 15.85, zf3 + 0.012, ang_deg=0.0)
        add_swivel_chair(mg, obj_l3, ou - 0.65, 18.25, zf3 + 0.012, ang_deg=180.0)
        add_swivel_chair(mg, obj_l3, ou + 0.65, 18.25, zf3 + 0.012, ang_deg=180.0)
        mg.box(obj_l3, "steel_black", ou - 0.45, ou + 0.45, 17.20, 17.26, zf3 + 0.88, zf3 + 1.32)
        mg.cyl(obj_l3, "chrome", ou, 17.23, zf3 + 0.782, zf3 + 0.868, 0.020, segs=8)
    # L3 SE Wing Coaches' Recruiting Hospitality & Strategy Tables (u = 36..74, v = -22..+4)
    for su in (42.0, 56.0, 70.0):
        for sv in (-6.0, -17.0):
            mg.box(obj_l3, "wood_walnut", su - 2.20, su + 2.20, sv - 0.90, sv + 0.90, zf3 + 0.72, zf3 + 0.77)
            mg.box(obj_l3, "steel_black", su - 1.50, su - 1.36, sv - 0.60, sv + 0.60, zf3 + 0.012, zf3 + 0.708)
            mg.box(obj_l3, "steel_black", su + 1.36, su + 1.50, sv - 0.60, sv + 0.60, zf3 + 0.012, zf3 + 0.708)
            for cu_s in (su - 1.20, su, su + 1.20):
                add_swivel_chair(mg, obj_l3, cu_s, sv - 1.45, zf3 + 0.012, ang_deg=0.0)
                add_swivel_chair(mg, obj_l3, cu_s, sv + 1.45, zf3 + 0.012, ang_deg=180.0)
            mg.box(obj_l3, "led_white", su - 0.90, su + 0.90, sv - 0.25, sv + 0.25, zc3 - 0.03, zc3 - 0.004)
    # Level 3 Ceiling Linear LED Luminaires & Corridor '< EXIT >' Signs
    for lu in range(-48, 80, 10):
        for lv in (7.0, 16.4):
            mg.box(obj_l3, "led_white", lu - 0.65, lu + 0.65, lv - 0.25, lv + 0.25, zc3 - 0.03, zc3 - 0.004)
    for eu, ev, ez in [(-42.0, 8.0, zc3), (12.0, 8.0, zc3), (52.0, 8.0, zc3), (-16.0, 16.5, zc2), (24.0, 16.5, zc2)]:
        mg.box(obj_l3, "steel_black", eu - 0.024, eu + 0.024, ev - 0.28, ev + 0.28, ez - 0.26, ez - 0.04)
        mg.quad_uv(obj_l3, "tex_exit", (eu - 0.036, ev + 0.26, ez - 0.245), (eu - 0.036, ev - 0.26, ez - 0.245),
                   (eu - 0.036, ev - 0.26, ez - 0.055), (eu - 0.036, ev + 0.26, ez - 0.055))
        mg.quad_uv(obj_l3, "tex_exit", (eu + 0.036, ev - 0.26, ez - 0.245), (eu + 0.036, ev + 0.26, ez - 0.245),
                   (eu + 0.036, ev + 0.26, ez - 0.055), (eu + 0.036, ev - 0.26, ez - 0.055))
