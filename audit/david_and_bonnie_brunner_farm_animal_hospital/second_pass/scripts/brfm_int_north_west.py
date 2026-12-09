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

    # Demising partitions along North Corridor 1H03 (v = 17.25 & v = 14.52) w/ realistic propped-open oak & clinical doors!
    add_partition(mg, obj, "v", 17.25, U_NW_STEP + 0.38, U_E_SET - 0.38, zf, zo, [
        (-13.0, -1, False, "door_oak", True, "tex_suite"),  # 192 Records/Intake
        (-5.2, -1, 1, "door_oak", True, None),              # Propped-open oak door into Reception 1H01!
        (1.6, -1, 1, "door_oak", True, None),               # Propped-open oak door East of Reception Desk!
        (6.0, -1, 1, "door_oak", True, "tex_suite"),        # 107 Client Conference (ajar oak door)
        (12.2, -1, 1, "door_oak", True, "tex_suite"),       # 109 Clinician Office (ajar oak door)
        (18.6, -1, 1, "door_oak", False, "tex_suite"),      # 113 ADA Restroom (ajar oak door)
        (23.4, -1, False, "door_oak", False, "tex_suite"),  # 117 Staff Restroom
    ], wall_mat="wall_office")
    add_partition(mg, obj, "v", 14.52, U_NW_STEP + 0.38, U_E_SET - 0.38, zf, zo, [
        (-13.0, 1, -1, "stainless_brushed", True, "tex_suite"),  # Isolation 130 entry
        (-2.2, 1, -1, "stainless_brushed", True, "tex_rm187"),   # Small Farm Animal Treatment 187!
        (7.5, 1, False, "stainless_brushed", True, "tex_suite"), # Clinical Pharmacy/Lab
        (18.0, 1, -1, "stainless_brushed", True, "tex_suite"),   # Large-Animal Surgery 120 entry!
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
        mg.box(obj, "bronze_dark", mu - 0.38, mu + 0.38, 19.34, 19.39, zf + 0.96, zf + 1.44)
        mg.quad_uv(obj, "tex_screen", (mu - 0.35, 19.328, zf + 0.99), (mu + 0.35, 19.328, zf + 0.99),
                   (mu + 0.35, 19.328, zf + 1.41), (mu - 0.35, 19.328, zf + 1.41))
        mg.cyl(obj, "chrome", mu, 19.365, zf + 0.788, zf + 0.96, 0.022, segs=8)
    # Reception desk props matching pvm_int_reception_01.jpg: open-slotted 4-tier wooden mail/chart cubby organizer, pen cup, angled kiosk & binder!
    mg.box(obj, "bronze_dark", -1.80, -1.25, 19.04, 19.20, zf + 0.790, zf + 0.812)
    # Open-slotted 4-tier wooden mail/chart cubby organizer (sides, back, 5 thin shelves & crisp white paper stacks inside!)
    mg.box(obj, "tex_barnwood", -3.46, -3.41, 20.02, 20.42, zf + 1.104, zf + 1.42, uv_box_scale=1.2)
    mg.box(obj, "tex_barnwood", -2.87, -2.82, 20.02, 20.42, zf + 1.104, zf + 1.42, uv_box_scale=1.2)
    mg.box(obj, "wood_walnut", -3.405, -2.875, 20.02, 20.05, zf + 1.104, zf + 1.42)
    for si, sz_s in enumerate((1.104, 1.182, 1.260, 1.338, 1.404)):
        mg.box(obj, "door_oak", -3.405, -2.875, 20.055, 20.42, zf + sz_s, zf + sz_s + 0.016)
        if si < 4:
            mg.box(obj, "hdpe_white", -3.37, -2.91, 20.08, 20.39, zf + sz_s + 0.020, zf + sz_s + 0.044)
    # Wooden pen cup w/ pens + angled white check-in kiosk tablet + clinical binder
    mg.box(obj, "tex_barnwood", -2.72, -2.60, 20.12, 20.24, zf + 1.104, zf + 1.23, uv_box_scale=1.4)
    for pu_p, pv_p, pm_p in [(-2.68, 20.16, "book_navy"), (-2.64, 20.19, "safety_red"), (-2.66, 20.21, "bronze_dark")]:
        mg.pipe(obj, pm_p, (pu_p, pv_p, zf + 1.20), (pu_p + 0.02, pv_p + 0.02, zf + 1.31), 0.006, segs=6)
    mg.box(obj, "hdpe_white", -2.38, -2.02, 20.08, 20.26, zf + 1.106, zf + 1.132)
    mg.box_rot(obj, "hdpe_white", -2.20, 20.16, zf + 1.134, zf + 1.27, 0.0, -0.17, 0.17, -0.025, 0.025)
    mg.box_rot(obj, "bronze_dark", -2.20, 20.19, zf + 1.15, zf + 1.255, 0.0, -0.145, 0.145, -0.008, 0.008)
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
    # Recessed Stainless Fire Extinguisher Cabinets on West & East Reception Slate Walls (matching pvm_int_reception_01.jpg!)
    mg.box(obj, "stainless_brushed", -6.86, -6.80, 18.20, 18.68, zf + 1.10, zf + 1.82)
    mg.cyl(obj, "safety_red", -6.78, 18.44, zf + 1.16, zf + 1.66, 0.065, segs=10)
    # Visible hero fire-extinguisher cabinet on East slate wall right next to facility directory & open oak door!
    mg.box(obj, "stainless_brushed", 2.70, 2.77, 19.20, 19.68, zf + 1.08, zf + 1.84)
    mg.box(obj, "steel_dark", 2.685, 2.70, 19.26, 19.62, zf + 1.14, zf + 1.78)
    mg.cyl(obj, "safety_red", 2.66, 19.44, zf + 1.17, zf + 1.64, 0.058, segs=10)
    mg.cyl(obj, "chrome", 2.66, 19.44, zf + 1.645, zf + 1.73, 0.024, segs=8)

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
    # Articulated drawer fronts w/ dark reveals & chrome bar pulls on BOTH visible East & North/South faces of pedestals!
    for dz0, dz1 in [(0.06, 0.25), (0.27, 0.47), (0.49, 0.68)]:
        zc_d = 0.5 * (dz0 + dz1)
        mg.box(obj, "door_oak", 12.952, 12.972, 21.89, 22.57, zf + dz0, zf + dz1)
        mg.box(obj, "chrome", 12.974, 12.996, 22.14, 22.32, zf + zc_d - 0.012, zf + zc_d + 0.012)
        mg.box(obj, "door_oak", 12.43, 12.92, 21.838, 21.858, zf + dz0, zf + dz1)
        mg.box(obj, "chrome", 12.58, 12.76, 21.814, 21.836, zf + zc_d - 0.012, zf + zc_d + 0.012)
        mg.box(obj, "door_oak", 11.352, 11.372, 20.09, 20.67, zf + dz0, zf + dz1)
        mg.box(obj, "chrome", 11.374, 11.396, 20.29, 20.47, zf + zc_d - 0.012, zf + zc_d + 0.012)
    # Recessed walnut trim frame on North visitor face of pedestal
    mg.box(obj, "bronze_dark", 12.44, 12.91, 22.602, 22.616, zf + 0.06, zf + 0.68)
    mg.box(obj, "door_oak", 12.47, 12.88, 22.618, 22.630, zf + 0.09, zf + 0.65)
    # Full corner support legs under L-desk corner!
    for lx, ly in [(10.68, 22.56), (11.32, 22.56)]:
        mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.020), (lx, ly, zf + 0.72), 0.022, segs=8)
    # Dual Angled Workstation Monitors w/ Chrome Dual-Arm Stand, Desk Pad, Keyboard, Mouse, Notepad, Lamp & Mug!
    mg.cyl(obj, "chrome", 11.88, 22.52, zf + 0.768, zf + 1.18, 0.022, segs=10)
    for mu, m_ang in [(11.42, 10.0), (12.34, -10.0)]:
        mg.pipe(obj, "chrome", (11.88, 22.52, zf + 1.10), (mu, 22.42, zf + 1.10), 0.015, segs=8)
        mg.box_rot(obj, "bronze_dark", mu, 22.38, zf + 0.88, zf + 1.32, m_ang, -0.35, 0.35, -0.025, 0.025)
        mg.box_rot(obj, "steel_dark", mu, 22.412, zf + 1.03, zf + 1.17, m_ang, -0.09, 0.09, -0.012, 0.012)
        mg.quad_uv(obj, "tex_screen", (mu - 0.31, 22.338, zf + 0.91), (mu + 0.31, 22.338, zf + 0.91),
                   (mu + 0.31, 22.338, zf + 1.29), (mu - 0.31, 22.338, zf + 1.29))
    # Desk pad, wireless keyboard, mouse, clinical chart notepad, pen & articulated desk lamp!
    mg.box(obj, "chair_charcoal", 11.45, 12.35, 21.86, 22.28, zf + 0.768, zf + 0.774)
    mg.box(obj, "bronze_dark", 11.58, 12.12, 21.96, 22.12, zf + 0.776, zf + 0.794)
    mg.oval_cyl(obj, "bronze_dark", 12.24, 22.04, zf + 0.776, zf + 0.798, 0.036, 0.056, segs=12)
    mg.box(obj, "hdpe_white", 10.76, 11.16, 20.85, 21.25, zf + 0.768, zf + 0.784)
    mg.box(obj, "book_navy", 10.78, 11.22, 21.38, 21.70, zf + 0.768, zf + 0.806)
    mg.cyl(obj, "bronze_dark", 12.80, 22.46, zf + 0.768, zf + 0.792, 0.085, segs=12)
    mg.pipe(obj, "chrome", (12.80, 22.46, zf + 0.79), (12.78, 22.36, zf + 1.20), 0.012, segs=6)
    mg.pipe(obj, "chrome", (12.78, 22.36, zf + 1.20), (12.64, 22.24, zf + 1.16), 0.012, segs=6)
    mg.cyl(obj, "bronze_dark", 12.64, 22.24, zf + 1.10, zf + 1.18, 0.075, segs=12, r_top=0.045)
    mg.cyl(obj, "porcelain", 12.74, 22.02, zf + 0.770, zf + 0.88, 0.042, segs=12)
    add_swivel_chair(mg, obj, 11.95, 21.20, zf + 0.020, ang_deg=0.0)
    add_swivel_chair(mg, obj, 11.40, 23.35, zf + 0.020, ang_deg=180.0)
    add_swivel_chair(mg, obj, 12.50, 23.35, zf + 0.020, ang_deg=180.0)
    # Framed Bookcase w/ Side Gables & Varied Clinical Veterinary Textbooks, Ring Binders & Reference Boxes!
    mg.box(obj, "wood_walnut", 9.56, 9.62, 18.80, 22.60, zf + 0.020, zf + 2.15)
    mg.box(obj, "wood_walnut", 9.63, 10.00, 18.78, 18.84, zf + 0.020, zf + 2.15)
    mg.box(obj, "wood_walnut", 9.63, 10.00, 22.56, 22.62, zf + 0.020, zf + 2.15)
    mg.box(obj, "wood_walnut", 9.63, 10.00, 18.85, 22.55, zf + 2.11, zf + 2.15)
    book_mats = ["book_navy", "book_burg", "book_gold", "hdpe_white", "chair_charcoal", "locker_blue"]
    for si in range(5):
        sz = zf + 0.08 + si * 0.41
        mg.box(obj, "door_oak", 9.63, 9.98, 18.85, 22.55, sz, sz + 0.030)
        if si < 4:
            cur_v = 18.92
            bi = 0
            while cur_v < 22.38:
                # Natural clusters of varied-thickness textbooks & binders separated by realistic gaps!
                if (bi + si * 3) % 7 == 5:
                    cur_v += 0.16
                    bi += 1
                    continue
                bw = 0.042 + 0.018 * ((bi * 5 + si * 2) % 4)
                bh = 0.22 + 0.032 * ((bi * 3 + si) % 4)
                bd = 0.18 + 0.025 * ((bi + si) % 3)
                if cur_v + bw > 22.48:
                    break
                mg.box(obj, book_mats[(bi * 3 + si * 2) % len(book_mats)],
                       9.66, 9.66 + bd, cur_v, cur_v + bw, sz + 0.034, sz + 0.034 + bh)
                cur_v += bw + 0.012
                bi += 1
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

    # Crisp NW Restroom 113 corner drywall seal (closes 3cm liner-to-partition gap between Office 109 & Restroom 113 -> 0 sliver, 0 SAT!)
    mg.box(obj, "wall_office", 15.694, 15.716, 21.954, 22.082, zf + 0.022, zo)
    mg.box(obj, "wall_office", 15.694, 15.758, 21.930, 21.952, zf + 0.022, zo)
    # --- 1e. STAFF ADA RESTROOMS 113 & 117 (u = 15.72..25.84, v = 17.34..21.92) ---
    # Complete 4-wall ceramic tile wainscot + frosted North daylight window + full West vanity + wide-open NE ADA stall!
    mg.box(obj, "tile_floor", 15.74, 20.70, 17.36, 21.90, zf + 0.010, zf + 0.018)
    mg.box(obj, "tile_floor", 20.90, 25.82, 17.36, 21.90, zf + 0.010, zf + 0.018)
    for rx0, rx1, wu0, wu1, du_dr in [(15.76, 20.68, 17.70, 18.88, 18.60), (20.92, 25.80, 22.80, 23.98, 23.40)]:
        # Continuous 4-wall ceramic tile wainscot (z = 0.022..1.52) w/ dark slate bullnose cap (1.526..1.565) — 0 SAT!
        mg.box(obj, "tile_bath", rx0, rx0 + 0.055, 17.42, 21.86, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", rx0, rx0 + 0.068, 17.42, 21.86, zf + 1.526, zf + 1.565)
        mg.box(obj, "tile_bath", rx1 - 0.055, rx1, 17.42, 21.86, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", rx1 - 0.068, rx1, 17.42, 21.86, zf + 1.526, zf + 1.565)
        # North window wall tile wainscot cleanly split around frosted window (0 blocked glazing, 0 SAT!)
        mg.box(obj, "tile_bath", rx0 + 0.06, wu0 - 0.01, 21.87, 21.925, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", rx0 + 0.06, wu0 - 0.01, 21.86, 21.925, zf + 1.526, zf + 1.565)
        mg.box(obj, "tile_bath", wu0, wu1, 21.87, 21.925, zf + 0.022, 1.09)
        mg.box(obj, "counter_quartz", wu0, wu1, 21.86, 21.925, 1.094, 1.128)
        mg.box(obj, "tile_bath", wu1 + 0.01, rx1 - 0.06, 21.87, 21.925, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", wu1 + 0.01, rx1 - 0.06, 21.86, 21.925, zf + 1.526, zf + 1.565)
        # South entry wall tile wainscot split cleanly around restroom doorway
        mg.box(obj, "tile_bath", rx0 + 0.06, du_dr - 0.62, 17.345, 17.405, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", rx0 + 0.06, du_dr - 0.62, 17.345, 17.415, zf + 1.526, zf + 1.565)
        mg.box(obj, "tile_bath", du_dr + 0.62, rx1 - 0.06, 17.345, 17.405, zf + 0.022, zf + 1.52)
        mg.box(obj, "counter_quartz", du_dr + 0.62, rx1 - 0.06, 17.345, 17.415, zf + 1.526, zf + 1.565)
        # Floating Twin-Basin Quartz Vanity along West Wall w/ Exposed Chrome P-Traps, Soap Dispensers & Backlit Mirrors!
        mg.box(obj, "counter_quartz", rx0 + 0.065, rx0 + 0.66, 18.50, 21.10, zf + 0.78, zf + 0.85)
        mg.box(obj, "counter_quartz", rx0 + 0.065, rx0 + 0.11, 18.50, 21.10, zf + 0.854, zf + 0.98)  # Quartz backsplash
        for sv in (19.20, 20.40):
            mg.oval_cyl(obj, "porcelain", rx0 + 0.36, sv, zf + 0.66, zf + 0.776, 0.19, 0.23, segs=14, ru_top=0.21, rv_top=0.25)
            mg.oval_cyl(obj, "porcelain", rx0 + 0.36, sv, zf + 0.854, zf + 0.875, 0.20, 0.24, segs=14)
            mg.pipe(obj, "chrome", (rx0 + 0.36, sv, zf + 0.44), (rx0 + 0.36, sv, zf + 0.658), 0.020, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.36, sv, zf + 0.44), (rx0 + 0.07, sv, zf + 0.50), 0.020, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.15, sv, zf + 0.855), (rx0 + 0.15, sv, zf + 1.04), 0.013, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.15, sv, zf + 1.04), (rx0 + 0.29, sv, zf + 1.02), 0.012, segs=8)
            # Counter-mounted chrome soap dispenser
            mg.cyl(obj, "chrome", rx0 + 0.18, sv + 0.24, zf + 0.854, zf + 0.96, 0.014, segs=8)
            mg.pipe(obj, "chrome", (rx0 + 0.18, sv + 0.24, zf + 0.96), (rx0 + 0.26, sv + 0.24, zf + 0.95), 0.008, segs=6)
            mg.box(obj, "bronze_dark", rx0 + 0.065, rx0 + 0.11, sv - 0.46, sv + 0.46, zf + 1.16, zf + 2.00)
            mg.box(obj, "mirror", rx0 + 0.112, rx0 + 0.128, sv - 0.42, sv + 0.42, zf + 1.20, zf + 1.96)
            mg.box(obj, "led_warm", rx0 + 0.075, rx0 + 0.14, sv - 0.36, sv + 0.36, zf + 2.02, zf + 2.08)
        mg.box(obj, "stainless_brushed", rx0 + 0.065, rx0 + 0.22, 21.25, 21.60, zf + 1.18, zf + 1.62)  # Paper towel dispenser
        mg.box(obj, "hdpe_white", rx0 + 0.10, rx0 + 0.18, 21.33, 21.52, zf + 1.12, zf + 1.178)  # Hanging paper towel
        mg.box(obj, "stainless_brushed", rx0 + 0.065, rx0 + 0.44, 21.25, 21.62, zf + 0.022, zf + 0.58)  # Waste bin
        # Floor-Anchored ADA Toilet Stall in NE Corner w/ Door Swung INWARD (+78 deg) cleanly exposing Toilet, Grab Bars & TP Dispenser!
        mg.box(obj, "locker_blue", rx1 - 1.56, rx1 - 1.50, 19.86, 21.84, zf + 0.26, zf + 1.92)
        mg.box(obj, "locker_blue", rx1 - 1.58, rx1 - 1.48, 19.76, 19.86, zf + 0.022, zf + 2.02)
        mg.box(obj, "locker_blue", rx1 - 0.24, rx1 - 0.08, 19.76, 19.86, zf + 0.022, zf + 2.02)
        mg.box(obj, "chrome", rx1 - 1.58, rx1 - 0.08, 19.76, 19.86, zf + 2.026, zf + 2.075)
        mg.box(obj, "chrome", rx1 - 1.56, rx1 - 1.50, 19.87, 21.84, zf + 2.026, zf + 2.075)
        # Inward-swung stall door (+78 deg) tucked neatly beside left stall partition -> 100% open view of toilet & grab bars!
        mg.box_rot(obj, "locker_blue", rx1 - 1.45, 19.88, zf + 0.26, zf + 1.92, 78.0, 0.02, 0.88, -0.024, 0.024)
        mg.box_rot(obj, "chrome", rx1 - 1.45, 19.88, zf + 1.02, zf + 1.08, 78.0, 0.74, 0.84, -0.045, 0.045)
        add_sculpted_toilet(mg, obj, rx1 - 0.82, 21.38, zf + 0.022, face_dir="-V")
        mg.pipe(obj, "chrome", (rx1 - 0.14, 20.55, zf + 0.86), (rx1 - 0.14, 21.65, zf + 0.86), 0.020, segs=8)
        mg.pipe(obj, "chrome", (rx1 - 1.30, 21.76, zf + 0.86), (rx1 - 0.35, 21.76, zf + 0.86), 0.020, segs=8)
        mg.box(obj, "stainless_brushed", rx1 - 0.24, rx1 - 0.10, 20.85, 21.12, zf + 0.56, zf + 0.72)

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
    # Full-height CMU closure sealing NW corner step (u = -17.30, v = 14.60..18.92 + corner return -> 0 brick sliver in int_07!)
    mg.box(obj_iso, "wall_cmu", -17.624, -17.374, 18.926, 19.042, zf + 0.004, zb)
    add_partition(mg, obj_iso, "u", -17.30, 14.60, 18.92, zf, zb, [
        (16.0, -1, -1, "stainless_brushed", True, None, 0.72),
    ], wall_mat="wall_cmu", cove_sides=(-1,))
    add_partition(mg, obj_iso, "u", -17.30, 2.53, 14.44, zf, zb, [
        (5.5, -1, -1, "stainless_brushed", True, None, 0.85),
        (11.4, -1, -1, "stainless_brushed", True, None, 0.85),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "u", -8.50, 2.53, 14.44, zf, zb, [
        (8.4, 1, False, "stainless_brushed", True, "tex_suite"),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "v", 8.50, -17.19, -8.61, zf, zb, [], wall_mat="wall_cmu")
    add_partition(mg, obj_iso, "v", 2.60, -17.19, -8.61, zf, zb, [
        (-12.9, -1, -1, "stainless_brushed", True, "tex_suite", 0.85),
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
        # Red washdown hose reel shifted cleanly clear of headgate crossbeam!
        add_red_hose_reel(mg, obj_iso, -8.62, iv - 1.85, zf, wall_dir="+U", z_mount=2.45)
        for lu in (-14.8, -11.0):
            mg.cyl(obj_iso, "stainless", lu, iv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_iso, "led_white", lu, iv, zb - 0.095, zb - 0.082, 0.20, segs=14)
    # Biosecurity caution placard in Isolation Vestibule 130C
    mg.box(obj_iso, "bronze_dark", -8.62, -8.58, 12.60, 13.85, zf + 1.38, zf + 2.18)
    mg.quad_uv(obj_iso, "tex_bio", (-8.635, 13.81, zf + 1.42), (-8.635, 12.64, zf + 1.42),
               (-8.635, 12.64, zf + 2.14), (-8.635, 13.81, zf + 2.14))
