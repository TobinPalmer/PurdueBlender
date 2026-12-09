"""
Interior Zones 1–4 for Rank 175: David and Bonnie Brunner Farm Animal Hospital (BRFM):
  Zone 1: North Client Reception Lobby (1H01/190), Conference (107), Office (109), Restrooms (113/117), Corridor (1H03)
  Zone 2: West Drive-Through Livestock Unloading Bay (1H11)
  Zone 3: Livestock Handling Chute Alley & Circular Crowding Tub (128/128A)
  Zone 4: NW Biosecurity Separation / Isolation Stalls (130A/130B/130C)
"""
import math
from brfm_core import Z_FLR, Z_OFF_CEIL, Z_BARN_CEIL, U_W, U_NW_STEP, U_REC_W, U_REC_E, U_E_SET, V_N_REC, V_N_MID, V_NW_BAY, V_S_SW
from brfm_fixtures import (
    add_partition, add_cattle_fence_seg, add_headgate_stanchion, add_trench_grate,
    add_red_hose_reel, add_unit_heater, add_swivel_chair, add_sculpted_toilet, add_stainless_sink,
)


def build_interior_north_west(mg):
    zf = Z_FLR
    zo = Z_OFF_CEIL
    zb = Z_BARN_CEIL

    # =========================================================================
    # ZONE 1: NORTH CLIENT RECEPTION LOBBY (1H01/190), CONFERENCE (107), OFFICE (109), RESTROOMS (113/117)
    # =========================================================================
    obj = "BRFM_Int_ReceptionAdmin"
    # Warm light oak-plank tile flooring across Reception, Offices & North Corridor 1H03 (strictly inset & raised -> 0 SAT!)
    mg.box(obj, "floor_lobby", U_REC_W + 0.40, U_REC_E - 0.40, 17.36, V_N_REC - 0.40, zf + 0.010, zf + 0.018)
    mg.box(obj, "floor_lobby", U_NW_STEP + 0.40, U_E_SET - 0.40, 14.62, 17.14, zf + 0.010, zf + 0.018)
    mg.box(obj, "floor_lobby", U_NW_STEP + 0.40, U_REC_W - 0.10, 17.36, V_N_MID - 0.40, zf + 0.010, zf + 0.018)

    # Demising partitions along North Corridor 1H03 (v = 17.25 & v = 14.52)
    add_partition(mg, obj, "v", 17.25, U_NW_STEP + 0.38, U_E_SET - 0.38, zf, zo, [
        (-13.0, -1, False, "door_oak", True, "tex_suite"),  # 192 Records/Intake
        (-5.2, -1, True, "door_oak", False, None),          # Open corridor portal into Reception 1H01!
        (1.6, -1, True, "door_oak", False, None),           # Open corridor portal East of Reception Desk!
        (6.0, -1, True, "door_oak", True, "tex_suite"),     # 107 Client Conference
        (12.2, -1, True, "door_oak", True, "tex_suite"),    # 109 Clinician Office
        (18.6, -1, True, "door_oak", False, "tex_suite"),   # 113 ADA Restroom
        (23.4, -1, False, "door_oak", False, "tex_suite"),  # 117 Staff Restroom
    ], wall_mat="wall_office")
    add_partition(mg, obj, "v", 14.52, U_NW_STEP + 0.38, U_E_SET - 0.38, zf, zo, [
        (-13.0, 1, True, "stainless", True, "tex_suite"),   # Isolation 130 entry
        (-2.2, 1, True, "stainless", True, "tex_rm187"),    # Small Farm Animal Treatment 187!
        (7.5, 1, False, "stainless", True, "tex_suite"),    # Clinical Pharmacy/Lab
        (18.0, 1, True, "stainless", True, "tex_suite"),    # Large-Animal Surgery 120 entry!
    ], wall_mat="wall_cmu")

    # Cross-partitions dividing 192 / Reception 1H01 / Conference 107 / Office 109 / Restrooms 113 & 117
    add_partition(mg, obj, "u", -6.96, 17.34, V_N_MID - 0.38, zf, zo, [
        (19.6, 1, False, "door_oak", False, None),
    ], wall_mat="wall_slate")
    add_partition(mg, obj, "u", 2.85, 17.34, V_N_REC - 0.38, zf, zo, [], wall_mat="wall_slate")
    add_partition(mg, obj, "u", 9.45, 17.34, V_N_REC - 0.38, zf, zo, [], wall_mat="wall_office")
    add_partition(mg, obj, "u", 15.62, 17.34, V_N_MID - 0.38, zf, zo, [], wall_mat="wall_office")
    add_partition(mg, obj, "u", 20.80, 17.34, V_N_MID - 0.38, zf, zo, [], wall_mat="wall_office")

    # --- 1a. CLIENT RECEPTION LOBBY (1H01/190): Exact Match to pvm_int_reception_01.jpg! ---
    # Cream Stacked Indiana Limestone Feature Wall behind Desk w/ bold 'FARM ANIMAL HOSPITAL' (facing +V -> un-mirrored!)
    mg.box(obj, "tex_limestone_wall", -4.30, 0.70, 17.35, 17.46, zf + 0.022, zo, uv_box_scale=0.35)
    mg.quad_uv(obj, "tex_lobby_title", (0.64, 17.474, zf + 1.05), (-4.24, 17.474, zf + 1.05),
               (-4.24, 17.474, zo - 0.06), (0.64, 17.474, zo - 0.06))
    # Iconic Reclaimed Barnwood Reception Desk w/ Stepped Slate-Gray Quartz Countertop & Dual Monitors!
    mg.box(obj, "tex_barnwood", -3.90, 0.30, 19.65, 20.52, zf + 0.018, zf + 1.04, uv_box_scale=0.45)
    mg.box(obj, "tex_barnwood", -3.90, -2.55, 20.525, 21.15, zf + 0.018, zf + 0.78, uv_box_scale=0.45)
    mg.box(obj, "counter_quartz", -3.94, 0.34, 19.60, 20.58, zf + 1.046, zf + 1.10)  # Raised transaction counter
    mg.box(obj, "counter_quartz", -3.94, -2.50, 20.585, 21.20, zf + 0.786, zf + 0.84)  # ADA lower check-in counter
    mg.box(obj, "counter_quartz", -3.86, 0.26, 18.88, 19.60, zf + 0.74, zf + 0.785)  # Rear staff work desk
    for mu in (-2.05, -1.05):
        mg.box(obj, "bronze_dark", mu - 0.36, mu + 0.36, 19.34, 19.39, zf + 0.89, zf + 1.34)
        mg.quad_uv(obj, "tex_screen", (mu - 0.33, 19.328, zf + 0.92), (mu + 0.33, 19.328, zf + 0.92),
                   (mu + 0.33, 19.328, zf + 1.31), (mu - 0.33, 19.328, zf + 1.31))
        mg.cyl(obj, "chrome", mu, 19.365, zf + 0.788, zf + 0.89, 0.020, segs=8)
    # Reception desk props: keyboard, check-in tablet, reclaimed wood mail caddy & binder (matching pvm_int_reception_01.jpg!)
    mg.box(obj, "bronze_dark", -1.80, -1.25, 19.04, 19.20, zf + 0.790, zf + 0.812)
    mg.box(obj, "wood_walnut", -3.45, -2.75, 20.02, 20.42, zf + 1.104, zf + 1.38)
    mg.box(obj, "hdpe_white", -2.30, -1.96, 19.95, 20.22, zf + 1.106, zf + 1.132)
    mg.box(obj, "book_navy", -0.45, -0.05, 19.95, 20.28, zf + 1.106, zf + 1.142)
    add_swivel_chair(mg, obj, -2.05, 18.40, zf + 0.018, ang_deg=0.0)
    add_swivel_chair(mg, obj, -0.90, 18.40, zf + 0.018, ang_deg=0.0)
    # Client Waiting Lounge Chairs, Oak Coffee Table, Potted Planter, Directory & Vet Med Poster!
    mg.quad_uv(obj, "tex_rug", (-5.50, 21.80, zf + 0.024), (-0.80, 21.80, zf + 0.024),
               (-0.80, 25.00, zf + 0.024), (-5.50, 25.00, zf + 0.024))
    for lu_c in (-4.40, -3.15, -1.90):
        mg.cushion_box(obj, "chair_blue", lu_c - 0.38, lu_c + 0.38, 24.10, 24.85, zf + 0.36, zf + 0.48, bevel=0.04)
        mg.cushion_box(obj, "chair_blue", lu_c - 0.38, lu_c + 0.38, 24.72, 24.90, zf + 0.48, zf + 0.94, bevel=0.04)
        for lx in (lu_c - 0.32, lu_c + 0.32):
            for ly in (24.16, 24.80):
                mg.pipe(obj, "door_oak", (lx, ly, zf + 0.026), (lx, ly, zf + 0.36), 0.020, segs=8)
    mg.box(obj, "door_oak", -4.10, -2.20, 22.85, 23.55, zf + 0.42, zf + 0.47)
    for lx in (-4.00, -2.30):
        for ly in (22.92, 23.48):
            mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.026), (lx, ly, zf + 0.42), 0.018, segs=8)
    # Framed BRFM Facility Directory & Purdue Vet Med Poster on East Reception Slate Wall (u = 2.74, facing -U!)
    mg.box(obj, "bronze_dark", 2.70, 2.76, 20.60, 22.80, zf + 1.15, zf + 2.42)
    mg.quad_uv(obj, "tex_dir", (2.685, 22.76, zf + 1.19), (2.685, 20.64, zf + 1.19),
               (2.685, 20.64, zf + 2.38), (2.685, 22.76, zf + 2.38))
    mg.box(obj, "wood_walnut", 2.70, 2.76, 23.30, 24.45, zf + 1.15, zf + 2.55)
    mg.quad_uv(obj, "tex_poster", (2.685, 24.40, zf + 1.20), (2.685, 23.35, zf + 1.20),
               (2.685, 23.35, zf + 2.50), (2.685, 24.40, zf + 2.50))
    mg.cyl(obj, "bronze_dark", 2.15, 24.90, zf + 0.018, zf + 0.50, 0.24, segs=14, r_top=0.28)
    mg.organic_shrub(obj, 2.15, 24.90, zf + 0.48, scale=0.80, seed=31)
    # Recessed Stainless Fire Extinguisher Cabinet on West Reception Wall (matching pvm_int_reception_01.jpg!)
    mg.box(obj, "stainless", -6.86, -6.80, 18.20, 18.68, zf + 1.10, zf + 1.82)
    mg.cyl(obj, "safety_red", -6.78, 18.44, zf + 1.16, zf + 1.66, 0.065, segs=10)

    # --- 1b. CLIENT CONSULTATION / CONFERENCE ROOM 107 (u = 2.95..9.35, v = 17.35..25.55) ---
    mg.quad_uv(obj, "tex_rug", (4.00, 19.20, zf + 0.024), (8.30, 19.20, zf + 0.024),
               (8.30, 23.80, zf + 0.024), (4.00, 23.80, zf + 0.024))
    mg.box(obj, "door_oak", 4.60, 7.70, 20.60, 22.30, zf + 0.72, zf + 0.77)
    # Tabletop conference props (open laptop, case folders & porcelain mugs!)
    mg.box(obj, "bronze_dark", 5.85, 6.28, 21.12, 21.40, zf + 0.774, zf + 0.794)
    mg.box(obj, "bronze_dark", 5.85, 6.28, 21.40, 21.425, zf + 0.794, zf + 1.04)
    mg.box(obj, "book_navy", 6.72, 7.05, 21.05, 21.35, zf + 0.774, zf + 0.802)
    mg.box(obj, "book_gold", 5.05, 5.38, 21.52, 21.82, zf + 0.774, zf + 0.802)
    mg.cyl(obj, "porcelain", 6.52, 21.65, zf + 0.774, zf + 0.88, 0.042, segs=12)
    mg.cyl(obj, "porcelain", 5.56, 21.15, zf + 0.774, zf + 0.88, 0.042, segs=12)
    for lx in (5.05, 7.25):
        mg.box(obj, "bronze_dark", lx - 0.06, lx + 0.06, 20.90, 22.00, zf + 0.026, zf + 0.714)
    for cu in (5.20, 6.15, 7.10):
        add_swivel_chair(mg, obj, cu, 20.05, zf + 0.026, ang_deg=0.0)
        add_swivel_chair(mg, obj, cu, 22.85, zf + 0.026, ang_deg=180.0)
    # Daily Clinical Rounds Whiteboard on West wall of Conference 107 (u = 2.96, facing +U!)
    mg.box(obj, "bronze_dark", 2.94, 3.00, 20.10, 22.80, zf + 1.10, zf + 2.52)
    mg.quad_uv(obj, "tex_wb", (3.015, 20.15, zf + 1.14), (3.015, 22.75, zf + 1.14),
               (3.015, 22.75, zf + 2.48), (3.015, 20.15, zf + 2.48))

    # --- 1c. CLINICIAN OFFICE 109 (u = 9.55..15.30, v = 17.35..25.55) ---
    mg.box(obj, "door_oak", 10.60, 13.00, 21.80, 22.65, zf + 0.72, zf + 0.765)
    mg.box(obj, "door_oak", 10.60, 11.40, 20.00, 21.79, zf + 0.72, zf + 0.765)
    mg.box(obj, "wood_walnut", 10.65, 11.35, 20.06, 20.70, zf + 0.020, zf + 0.714)
    mg.box(obj, "wood_walnut", 12.40, 12.95, 21.86, 22.60, zf + 0.020, zf + 0.714)
    # Full corner support legs under L-desk corner + chrome drawer pulls!
    for lx, ly in [(10.68, 22.56), (11.32, 22.56)]:
        mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.020), (lx, ly, zf + 0.72), 0.022, segs=8)
    for dz_d in (0.18, 0.40, 0.60):
        mg.box(obj, "chrome", 12.56, 12.78, 21.832, 21.852, zf + dz_d, zf + dz_d + 0.024)
        mg.box(obj, "chrome", 11.358, 11.378, 20.28, 20.48, zf + dz_d, zf + dz_d + 0.024)
    # Dual Glowing Workstation Monitors, Keyboard, Coffee Mug & Visitor Chairs!
    for mu in (11.40, 12.35):
        mg.box(obj, "bronze_dark", mu - 0.36, mu + 0.36, 22.38, 22.44, zf + 0.88, zf + 1.32)
        mg.quad_uv(obj, "tex_screen", (mu - 0.33, 22.368, zf + 0.91), (mu + 0.33, 22.368, zf + 0.91),
                   (mu + 0.33, 22.368, zf + 1.29), (mu - 0.33, 22.368, zf + 1.29))
        mg.cyl(obj, "chrome", mu, 22.41, zf + 0.768, zf + 0.88, 0.020, segs=8)
    mg.box(obj, "bronze_dark", 11.60, 12.15, 21.96, 22.12, zf + 0.770, zf + 0.792)
    mg.cyl(obj, "porcelain", 12.78, 22.05, zf + 0.770, zf + 0.88, 0.042, segs=12)
    add_swivel_chair(mg, obj, 11.95, 21.20, zf + 0.020, ang_deg=0.0)
    add_swivel_chair(mg, obj, 11.40, 23.35, zf + 0.020, ang_deg=180.0)
    add_swivel_chair(mg, obj, 12.50, 23.35, zf + 0.020, ang_deg=180.0)
    # Framed Bookcase w/ Side Gables along West wall of Office 109 (u = 9.56..10.00, v = 18.78..22.62)
    mg.box(obj, "wood_walnut", 9.56, 9.62, 18.80, 22.60, zf + 0.020, zf + 2.15)
    mg.box(obj, "wood_walnut", 9.63, 10.00, 18.78, 18.84, zf + 0.020, zf + 2.15)
    mg.box(obj, "wood_walnut", 9.63, 10.00, 22.56, 22.62, zf + 0.020, zf + 2.15)
    for si in range(5):
        sz = zf + 0.08 + si * 0.42
        mg.box(obj, "door_oak", 9.63, 9.98, 18.85, 22.55, sz, sz + 0.032)
        if si < 4:
            for bi in range(14):
                bv = 18.95 + bi * 0.25
                mg.box(obj, ["book_navy", "book_gold", "book_burg"][(bi + si) % 3],
                       9.68, 9.94, bv, bv + 0.16, sz + 0.036, sz + 0.28 + 0.06 * ((bi + si) % 2))
    # Framed Vet Med Poster on North-West Wall beside Bookcase
    mg.box(obj, "wood_walnut", 9.56, 9.62, 23.25, 24.35, zf + 1.15, zf + 2.55)
    mg.quad_uv(obj, "tex_poster", (9.635, 23.30, zf + 1.20), (9.635, 24.30, zf + 1.20),
               (9.635, 24.30, zf + 2.50), (9.635, 23.30, zf + 2.50))

    # --- 1d. RECORDS / STAFF INTAKE (192/196/198, u = -17.20..-7.06, v = 17.35..21.90) ---
    for su in (-15.4, -12.6, -9.8):
        mg.box(obj, "locker_blue", su - 1.10, su + 1.10, 21.25, 21.85, zf + 0.018, zf + 1.98)
    mg.box(obj, "door_oak", -14.80, -10.80, 18.60, 19.50, zf + 0.72, zf + 0.765)
    for lx in (-14.70, -10.90):
        for ly in (18.68, 19.42):
            mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.018), (lx, ly, zf + 0.72), 0.020, segs=8)

    # --- 1e. STAFF ADA RESTROOMS 113 & 117 (u = 15.72..25.84, v = 17.34..21.92) ---
    # Vanity on West solid interior wall (100% clear of North daylight window!) + Floor-anchored ADA Stall in NE corner!
    mg.box(obj, "tile_floor", 15.74, 20.70, 17.36, 21.90, zf + 0.010, zf + 0.018)
    mg.box(obj, "tile_floor", 20.90, 25.82, 17.36, 21.90, zf + 0.010, zf + 0.018)
    for rx0, rx1 in [(15.76, 20.68), (20.92, 25.80)]:
        mg.box(obj, "tile_bath", rx0, rx0 + 0.06, 17.40, 21.84, zf + 0.022, zf + 1.52)
        mg.box(obj, "tile_bath", rx1 - 0.06, rx1, 17.40, 21.84, zf + 0.022, zf + 1.52)
        # Floating Twin-Basin Quartz Vanity along West Wall w/ Exposed Chrome P-Traps & Backlit Mirrors!
        mg.box(obj, "counter_quartz", rx0 + 0.07, rx0 + 0.65, 18.50, 21.10, zf + 0.78, zf + 0.85)
        for sv in (19.20, 20.40):
            mg.oval_cyl(obj, "porcelain", rx0 + 0.36, sv, zf + 0.66, zf + 0.776, 0.19, 0.23, segs=14, ru_top=0.21, rv_top=0.25)
            mg.oval_cyl(obj, "porcelain", rx0 + 0.36, sv, zf + 0.854, zf + 0.875, 0.20, 0.24, segs=14)
            mg.pipe(obj, "chrome", (rx0 + 0.36, sv, zf + 0.44), (rx0 + 0.36, sv, zf + 0.658), 0.020, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.36, sv, zf + 0.44), (rx0 + 0.08, sv, zf + 0.50), 0.020, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.14, sv, zf + 0.855), (rx0 + 0.14, sv, zf + 1.04), 0.013, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.14, sv, zf + 1.04), (rx0 + 0.28, sv, zf + 1.02), 0.012, segs=8)
            mg.box(obj, "bronze_dark", rx0 + 0.07, rx0 + 0.11, sv - 0.46, sv + 0.46, zf + 1.16, zf + 2.00)
            mg.box(obj, "mirror", rx0 + 0.112, rx0 + 0.128, sv - 0.42, sv + 0.42, zf + 1.20, zf + 1.96)
            mg.box(obj, "led_warm", rx0 + 0.08, rx0 + 0.14, sv - 0.36, sv + 0.36, zf + 2.02, zf + 2.08)
        mg.box(obj, "stainless", rx0 + 0.07, rx0 + 0.22, 21.25, 21.60, zf + 1.18, zf + 1.62)  # Paper towel dispenser
        mg.box(obj, "stainless", rx0 + 0.07, rx0 + 0.44, 21.25, 21.62, zf + 0.022, zf + 0.58)  # Waste bin
        # Floor-Anchored ADA Toilet Stall in NE Corner w/ Wide-Open Door exposing Sculpted Toilet & Grab Bars!
        mg.box(obj, "locker_blue", rx1 - 1.56, rx1 - 1.50, 19.86, 21.84, zf + 0.26, zf + 1.92)
        mg.box(obj, "locker_blue", rx1 - 1.58, rx1 - 1.48, 19.76, 19.86, zf + 0.022, zf + 2.02)
        mg.box(obj, "locker_blue", rx1 - 0.24, rx1 - 0.08, 19.76, 19.86, zf + 0.022, zf + 2.02)
        mg.box(obj, "chrome", rx1 - 1.58, rx1 - 0.08, 19.76, 19.86, zf + 2.026, zf + 2.075)
        mg.box(obj, "chrome", rx1 - 1.56, rx1 - 1.50, 19.87, 21.84, zf + 2.026, zf + 2.075)
        mg.box_rot(obj, "locker_blue", rx1 - 1.48, 19.81, zf + 0.26, zf + 1.92, -75.0, 0.02, 0.88, -0.024, 0.024)
        add_sculpted_toilet(mg, obj, rx1 - 0.82, 21.38, zf + 0.022, face_dir="-V")
        mg.pipe(obj, "chrome", (rx1 - 0.14, 20.55, zf + 0.86), (rx1 - 0.14, 21.65, zf + 0.86), 0.020, segs=8)
        mg.pipe(obj, "chrome", (rx1 - 1.30, 21.76, zf + 0.86), (rx1 - 0.35, 21.76, zf + 0.86), 0.020, segs=8)
        mg.box(obj, "stainless", rx1 - 0.24, rx1 - 0.10, 20.85, 21.12, zf + 0.56, zf + 0.72)

    # Reception & Corridor Recessed Circular LED Downlights + Glowing '< EXIT >' Signs
    for lu in (-4.8, -1.6, 1.4, 5.2, 7.4, 11.4, 14.0):
        for lv in (19.6, 23.4):
            mg.cyl(obj, "led_white", lu, lv, zo - 0.025, zo - 0.004, 0.14, segs=12)
    for lu in (-14.5, -9.5, -4.5, 0.5, 5.5, 10.5, 15.5, 20.5, 24.5):
        mg.box(obj, "led_white", lu - 0.60, lu + 0.60, 15.65, 16.10, zo - 0.030, zo - 0.004)
    for eu, ev in [(-6.0, 15.88), (16.5, 15.88)]:
        mg.box(obj, "bronze_dark", eu - 0.022, eu + 0.022, ev - 0.28, ev + 0.28, zo - 0.26, zo - 0.04)
        mg.quad_uv(obj, "tex_exit", (eu - 0.030, ev + 0.26, zo - 0.245), (eu - 0.030, ev - 0.26, zo - 0.245),
                   (eu - 0.030, ev - 0.26, zo - 0.055), (eu - 0.030, ev + 0.26, zo - 0.055))
        mg.quad_uv(obj, "tex_exit", (eu + 0.030, ev - 0.26, zo - 0.245), (eu + 0.030, ev + 0.26, zo - 0.245),
                   (eu + 0.030, ev + 0.26, zo - 0.055), (eu + 0.030, ev - 0.26, zo - 0.055))

    # =========================================================================
    # ZONE 2: WEST DRIVE-THROUGH LIVESTOCK UNLOADING BAY (1H11)
    # & ZONE 3: CURVED HANDLING CHUTE ALLEY & CIRCULAR CROWDING TUB (128/128A)
    # =========================================================================
    obj_dt = "BRFM_Int_DriveThrough"
    # Safety-yellow trailer wheel-guide stripes running full length of 1H11
    mg.box(obj_dt, "safety_yellow", -29.20, -29.08, -21.80, 18.60, zf + 0.004, zf + 0.010)
    mg.box(obj_dt, "safety_yellow", -24.75, -24.63, -21.80, 18.60, zf + 0.004, zf + 0.010)
    # Heavy Galvanized 5-bar Cattle Barrier Fence separating Drive-Through 1H11 (West) from Handling Alley 128 (East)!
    for bi in range(11):
        bv0 = -20.60 + bi * 3.55
        add_cattle_fence_seg(mg, obj_dt, (-24.30, bv0), (-24.30, bv0 + 3.45), zf, height=1.78, solid_kick=0.62)
    # Double-sided Galvanized Cattle Handling Chute Alley 128 (u = -22.2 & u = -20.5)
    for bi in range(9):
        bv0 = -16.80 + bi * 3.40
        add_cattle_fence_seg(mg, obj_dt, (-22.20, bv0), (-22.20, bv0 + 3.30), zf, height=1.76, solid_kick=0.62)
        add_cattle_fence_seg(mg, obj_dt, (-20.40, bv0), (-20.40, bv0 + 3.30), zf, height=1.76, solid_kick=0.62)
    # Signature Circular Crowding Tub (u = -16.2, v = -2.0, r = 2.65 m — exact match to BRFM-01 floor plan!)
    tub_u, tub_v, tub_r = -16.20, -2.00, 2.65
    for si in range(10):
        a0 = math.radians(20.0 + si * 32.0)
        a1 = math.radians(20.0 + (si + 1) * 32.0)
        if si in (4, 9):  # Entry/exit sorting openings
            continue
        add_cattle_fence_seg(mg, obj_dt,
                             (tub_u + tub_r * math.cos(a0), tub_v + tub_r * math.sin(a0)),
                             (tub_u + tub_r * math.cos(a1), tub_v + tub_r * math.sin(a1)),
                             zf, height=1.78, solid_kick=0.72)
    # Central pivoting crowding sweep gate inside tub
    mg.cyl(obj_dt, "galvanized", tub_u, tub_v, zf + 0.01, zf + 2.15, 0.075, segs=12)
    add_cattle_fence_seg(mg, obj_dt, (tub_u, tub_v), (tub_u + 2.35, tub_v + 0.70), zf, height=1.72, solid_kick=0.58, posts=False)

    # Motorized silver/galvanized interior louver shutter assemblies backing ALL 6 West louvers (0 black voids, authentic photo match!)
    w_louv_vs = [(15.55, 17.65, 0.64, 2.90)] + [(19.04 - (10.6 + k * 6.8), 19.04 - (7.0 + k * 6.8), 1.30, 3.30) for k in range(5)]
    for lv0, lv1, lz0, lz1 in w_louv_vs:
        mg.box(obj_dt, "galvanized", U_W + 0.37, U_W + 0.50, lv0, lv1, lz0, lz1)
        for bi in range(6):
            bz = lz0 + 0.16 + bi * ((lz1 - lz0 - 0.32) / 5.0)
            mg.box(obj_dt, "stainless", U_W + 0.505, U_W + 0.56, lv0 + 0.08, lv1 - 0.08, bz, bz + 0.06)
    # Hanging Ceiling Unit Heaters, Round Saucer LED High-Bays & Red Hose Reels along Drive-Through 1H11!
    for hv in (-14.0, -1.0, 12.0):
        add_unit_heater(mg, obj_dt, -26.80, hv, zb, ang_deg=180.0)
    for lv in (-18.5, -12.0, -5.5, 1.0, 7.5, 14.0):
        for lu in (-28.0, -24.5, -21.2):
            mg.cyl(obj_dt, "stainless", lu, lv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_dt, "led_white", lu, lv, zb - 0.095, zb - 0.082, 0.20, segs=14)
    add_red_hose_reel(mg, obj_dt, -29.96, 6.2, zf, wall_dir="-U", z_mount=2.55)
    add_red_hose_reel(mg, obj_dt, -29.96, -7.2, zf, wall_dir="-U", z_mount=2.55)

    # =========================================================================
    # ZONE 4: NW BIOSECURITY SEPARATION / ISOLATION STALLS (130A / 130B / 130C)
    # =========================================================================
    obj_iso = "BRFM_Int_Isolation"
    # Full-height CMU closure sealing NW corner step (u = -17.30, v = 14.60..18.92 -> 0 black corner gap in int_06/07!)
    add_partition(mg, obj_iso, "u", -17.30, 14.60, 18.92, zf, zb, [
        (16.0, -1, True, "stainless", True, None, 0.72),
    ], wall_mat="wall_cmu", cove_sides=(-1,))
    add_partition(mg, obj_iso, "u", -17.30, 2.60, 14.42, zf, zb, [
        (5.5, -1, True, "stainless", False, None, 0.85),
        (11.4, -1, True, "stainless", False, None, 0.85),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "u", -8.50, 2.60, 14.42, zf, zb, [
        (8.4, 1, False, "stainless", True, "tex_suite"),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "v", 8.50, -17.20, -8.58, zf, zb, [], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "v", 2.60, -17.20, -8.58, zf, zb, [
        (-12.9, -1, True, "stainless", False, "tex_suite", 0.85),
    ], wall_mat="wall_cmu")
    # Twin Isolation Cattle Squeeze Chutes, Headgate Stanchions, Floor Trench Drains & Overhead Chain Operators!
    for iv in (5.60, 11.40):
        add_trench_grate(mg, obj_iso, -16.20, -9.40, iv - 2.15, iv - 1.85, zf)
        add_cattle_fence_seg(mg, obj_iso, (-14.80, iv - 0.55), (-11.60, iv - 0.55), zf, height=1.78, solid_kick=0.65)
        add_cattle_fence_seg(mg, obj_iso, (-14.80, iv + 0.55), (-11.60, iv + 0.55), zf, height=1.78, solid_kick=0.65)
        add_headgate_stanchion(mg, obj_iso, -11.55, iv, zf, ang_deg=90.0)
        # Overhead chain-drive isolation door operator (exact match to pvm_int_separation_stalls_01.jpg!)
        mg.box(obj_iso, "hdpe_white", -17.18, -16.55, iv + 0.80, iv + 1.55, zf + 2.85, zf + 3.45)
        mg.cyl(obj_iso, "steel_dark", -16.50, iv + 1.18, zf + 3.05, zf + 3.25, 0.11, segs=12)
        add_red_hose_reel(mg, obj_iso, -8.62, iv + 1.40, zf, wall_dir="+U", z_mount=2.45)
        for lu in (-15.0, -11.0):
            mg.cyl(obj_iso, "stainless", lu, iv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_iso, "led_white", lu, iv, zb - 0.095, zb - 0.082, 0.20, segs=14)
    # Biosecurity caution placard in Isolation Vestibule 130C
    mg.box(obj_iso, "bronze_dark", -8.62, -8.58, 12.60, 13.85, zf + 1.38, zf + 2.18)
    mg.quad_uv(obj_iso, "tex_bio", (-8.635, 13.81, zf + 1.42), (-8.635, 12.64, zf + 1.42),
               (-8.635, 12.64, zf + 2.14), (-8.635, 13.81, zf + 2.14))
