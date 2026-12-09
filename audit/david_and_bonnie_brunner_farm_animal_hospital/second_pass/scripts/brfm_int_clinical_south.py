"""
Interior Zones 5–9 for Rank 175: David and Bonnie Brunner Farm Animal Hospital (BRFM):
  Zone 5: Small Farm Animal Treatment (187), Small Ruminant/Swine Pens (1210-1220/1H09), Lab/Pharmacy (184/108/110)
  Zone 6: Central Cattle Treatment Arena (142) — Hydraulic Squeeze Chute & Vertical Tilt-Table w/ Orange Straps!
  Zone 7: Anesthesia & Large-Animal Surgery Complex (120) + Padded Induction/Recovery Stall (124)
  Zone 8: South-Central Calf Stalls (141-149/1H06) & South Curved-Wall Cattle Hospital Stalls (158-168/1H07)
  Zone 9: East Support, Feed/Hay Storage & Mechanical Wing (119/1S01/121/123/127/131)
"""
import math
from brfm_core import Z_FLR, Z_SURG_CEIL, Z_BARN_CEIL, U_SW_STEP, U_E_SET, U_E_OUT, V_E_S, V_E_N, V_S_OUT
from brfm_fixtures import (
    add_partition, add_cattle_fence_seg, add_headgate_stanchion, add_trench_grate,
    add_red_hose_reel, add_unit_heater, add_surgical_lamp, add_stainless_sink, add_transport_cart,
)


def build_interior_clinical_south(mg):
    zf = Z_FLR
    zb = Z_BARN_CEIL
    zs = Z_SURG_CEIL

    # =========================================================================
    # ZONE 5: SMALL FARM ANIMAL TREATMENT (187), SMALL RUMINANT PENS (1210-20), PHARMACY/LAB (184/108/110)
    # =========================================================================
    obj_sf = "BRFM_Int_SmallFarm"
    mg.box(obj_sf, "floor_clinical", -8.40, 12.04, 4.50, 14.42, zf + 0.010, zf + 0.018)
    # Partition dividing Room 187 (v = 8.9..14.4) from Small Ruminant Corridor 1H09 (v = 4.5..8.8)
    add_partition(mg, obj_sf, "v", 8.85, -8.42, 12.10, zf, zb, [
        (-4.5, -1, True, "stainless", False, "tex_rm187", 0.72),  # Iconic wide stainless door w/ 'FARM ANIMAL TREATMENT 187'!
        (5.5, -1, True, "stainless", True, "tex_suite", 0.56),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_sf, "u", 3.10, 8.95, 14.42, zf, zb, [(11.5, 1, True, "stainless", True, None)], wall_mat="wall_cmu")
    add_partition(mg, obj_sf, "u", 12.15, 4.50, 14.42, zf, zb, [(7.2, -1, True, "stainless", True, "tex_suite")], wall_mat="wall_cmu")

    # 6 Goat/Sheep/Swine Pens (1210..1220) along South side of Corridor 1H09 (exact match to pvm_int_small_farm_treatment_01.jpg!)
    for pi in range(6):
        pu0 = -8.20 + pi * 2.15
        pu1 = pu0 + 2.08
        # Painted white CMU half-wall pen dividers (height = 1.85 m)
        mg.box(obj_sf, "wall_cmu", pu0, pu0 + 0.14, 4.52, 6.45, zf + 0.016, zf + 1.88)
        if pi == 5:
            mg.box(obj_sf, "wall_cmu", pu1 - 0.14, pu1, 4.52, 6.45, zf + 0.016, zf + 1.88)
        # Galvanized solid-kick & welded-wire pen gate facing North into 1H09
        add_cattle_fence_seg(mg, obj_sf, (pu0 + 0.16, 6.42), (pu1 - 0.16, 6.42), zf + 0.016, height=1.36, solid_kick=0.52)
        for vi in range(7):
            gx = pu0 + 0.34 + vi * ((pu1 - pu0 - 0.68) / 6.0)
            mg.pipe(obj_sf, "galvanized", (gx, 6.42, zf + 0.54), (gx, 6.42, zf + 1.36), 0.010, segs=6)
        mg.box(obj_sf, "bedding", pu0 + 0.18, pu1 - 0.18, 4.62, 6.26, zf + 0.018, zf + 0.055)
    add_trench_grate(mg, obj_sf, -7.80, 4.60, 7.20, 7.52, zf + 0.020)
    add_red_hose_reel(mg, obj_sf, -1.60, 8.76, zf, wall_dir="+V", z_mount=2.45)

    # Inside Room 187 (FARM ANIMAL TREATMENT): Twin Hydraulic Exam Tables, Surgical Lamp & Clinical Cabinets!
    for tu in (-5.20, -1.60):
        mg.box(obj_sf, "stainless", tu - 0.85, tu + 0.85, 11.20, 12.15, zf + 0.84, zf + 0.90)
        mg.cyl(obj_sf, "stainless", tu, 11.68, zf + 0.05, zf + 0.835, 0.14, segs=14)
        mg.cyl(obj_sf, "stainless", tu, 11.68, zf + 0.018, zf + 0.048, 0.34, segs=16)
        add_surgical_lamp(mg, obj_sf, tu, 11.68, zb, z_head=2.42, arm_du=0.35, arm_dv=-0.20)
    mg.box(obj_sf, "stainless", -8.30, -7.62, 9.60, 14.00, zf + 0.018, zf + 0.88)
    mg.box(obj_sf, "stainless", -8.30, -7.86, 9.60, 14.00, zf + 1.56, zf + 2.38)
    add_red_hose_reel(mg, obj_sf, 2.98, 12.60, zf, wall_dir="+U", z_mount=2.45)
    add_transport_cart(mg, obj_sf, 0.60, 11.60, zf + 0.016, ang_deg=90.0)

    # Clinical Pharmacy & Lab (184/108/110, u = 3.20..12.05, v = 8.95..14.40)
    mg.box(obj_sf, "locker_blue", 3.40, 11.60, 13.55, 14.32, zf + 0.018, zf + 0.88)
    mg.box(obj_sf, "counter_quartz", 3.36, 11.64, 13.50, 14.34, zf + 0.886, zf + 0.93)
    mg.box(obj_sf, "locker_blue", 3.40, 11.60, 13.86, 14.32, zf + 1.58, zf + 2.38)
    mg.oval_cyl(obj_sf, "hdpe_white", 5.20, 13.90, zf + 0.935, zf + 1.18, 0.22, 0.22, segs=14)
    mg.box(obj_sf, "stainless", 10.60, 11.80, 9.20, 10.10, zf + 0.018, zf + 2.08)  # Vaccine/drug refrigerator
    for su in (4.8, 7.6):
        mg.box(obj_sf, "locker_blue", su - 0.90, su + 0.90, 9.05, 9.60, zf + 0.018, zf + 1.96)
    for lu in (-6.5, -2.5, 1.5, 5.5, 9.5):
        for lv in (7.4, 11.6):
            mg.cyl(obj_sf, "stainless", lu, lv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_sf, "led_white", lu, lv, zb - 0.095, zb - 0.082, 0.20, segs=14)

    # =========================================================================
    # ZONE 6: CENTRAL CATTLE TREATMENT ARENA (142) — SQUEEZE CHUTE & HYDRAULIC TILT-TABLE!
    # =========================================================================
    obj_ct = "BRFM_Int_CattleTreatment"
    # Open-plan galvanized perimeter holding pens framing the central treatment arena (u = -12.0..+12.0, v = -8.4..+4.4)
    add_trench_grate(mg, obj_ct, -10.50, 11.20, -4.60, -4.24, zf)
    add_trench_grate(mg, obj_ct, -10.50, 11.20, 1.40, 1.76, zf)
    for p0, p1 in [((-11.8, 4.30), (-5.0, 4.30)), ((-5.0, 4.30), (-5.0, 1.80)),
                   ((1.8, 4.30), (11.6, 4.30)), ((11.6, 4.30), (11.6, -4.20)),
                   ((-11.8, -8.20), (-5.2, -8.20)), ((1.8, -8.20), (11.6, -8.20))]:
        add_cattle_fence_seg(mg, obj_ct, p0, p1, zf, height=1.78, solid_kick=0.58)

    # HERO CENTERPIECE 1 (West Arena, u = -2.4, v = -1.6): Recessed Silencer Hydraulic Cattle Squeeze Chute!
    # Exact match to pvm_int_cattle_treatment_01.jpg!
    su_c, sv_c = -2.40, -1.60
    add_trench_grate(mg, obj_ct, su_c - 1.90, su_c + 1.90, sv_c - 0.90, sv_c + 0.90, zf)
    # Heavy outer galvanized hydraulic squeeze cage + dark-steel side squeeze gates + hydraulic cylinder arms
    for sx in (su_c - 1.72, su_c + 1.72):
        for sy in (sv_c - 0.72, sv_c + 0.72):
            mg.pipe(obj_ct, "galvanized", (sx, sy, zf + 0.024), (sx, sy, zf + 2.38), 0.056, segs=10)
    mg.box(obj_ct, "steel_dark", su_c - 1.78, su_c + 1.78, sv_c - 0.78, sv_c + 0.78, zf + 2.32, zf + 2.48)
    for sy in (sv_c - 0.62, sv_c + 0.62):
        mg.box(obj_ct, "steel_dark", su_c - 1.55, su_c + 1.55, sy - 0.05, sy + 0.05, zf + 0.24, zf + 0.82)
        for rz in (1.02, 1.32, 1.62, 1.92):
            mg.pipe(obj_ct, "galvanized", (su_c - 1.58, sy, zf + rz), (su_c + 1.58, sy, zf + rz), 0.030, segs=8)
    add_headgate_stanchion(mg, obj_ct, su_c + 1.72, sv_c, zf + 0.024, ang_deg=90.0)
    # Twin Articulated White Ceiling Surgical Lamps framing the Squeeze Chute!
    add_surgical_lamp(mg, obj_ct, su_c - 0.65, sv_c - 1.35, zb, z_head=2.55, arm_du=0.35, arm_dv=0.55)
    add_surgical_lamp(mg, obj_ct, su_c + 0.85, sv_c - 1.35, zb, z_head=2.55, arm_du=-0.35, arm_dv=0.55)

    # HERO CENTERPIECE 2 (East Arena, u = +5.6, v = -1.6): Grounded Vertical Brushed-Stainless Hydraulic Tilt-Table!
    # Exact match to pepper_farm_1.jpg & pvm_int_cattle_treatment_area_02.jpg!
    tu_c, tv_c = 5.60, -1.60
    # Heavy floor-anchored dark-steel hydraulic pedestal base + rear hydraulic lift rams (0 floating!)
    mg.box(obj_ct, "steel_dark", tu_c - 1.54, tu_c + 1.54, tv_c + 0.16, tv_c + 0.72, zf + 0.004, zf + 0.135)
    for du_r in (-1.05, 1.05):
        mg.pipe(obj_ct, "steel_dark", (tu_c + du_r, tv_c + 0.65, zf + 0.135), (tu_c + du_r, tv_c + 0.45, zf + 1.35), 0.052, segs=10)
        mg.pipe(obj_ct, "chrome", (tu_c + du_r, tv_c + 0.60, zf + 0.45), (tu_c + du_r, tv_c + 0.45, zf + 1.48), 0.028, segs=8)
    mg.box(obj_ct, "stainless", tu_c - 1.48, tu_c + 1.48, tv_c + 0.28, tv_c + 0.44, zf + 0.14, zf + 1.72)
    # Twin bold vertical bright-orange leather belly restraint straps hanging on the stainless tilt-table!
    for du_s in (-0.52, 0.52):
        mg.box(obj_ct, "strap_orange", tu_c + du_s - 0.09, tu_c + du_s + 0.09, tv_c + 0.24, tv_c + 0.275, zf + 0.92, zf + 1.64)
    # Heavy overhead tubular gantry arch + grounded floor-anchored steel flanking stanchions + overhead reels & yellow pendants!
    for sx in (tu_c - 1.85, tu_c + 1.85):
        mg.cyl(obj_ct, "rubber_black", sx, tv_c - 0.35, zf + 0.004, zf + 0.12, 0.075, segs=12)
        mg.cyl(obj_ct, "galvanized", sx, tv_c - 0.35, zf + 0.124, zf + 3.25, 0.062, segs=12)
        # Floor-anchored steel stanchion side frame supporting each black-capped stanchion head (0 floating!)
        mg.cyl(obj_ct, "rubber_black", sx, tv_c + 0.04, zf + 0.004, zf + 0.10, 0.056, segs=10)
        mg.cyl(obj_ct, "galvanized", sx, tv_c + 0.04, zf + 0.104, zf + 1.74, 0.046, segs=10)
        mg.box(obj_ct, "galvanized", sx - 0.28, sx + 0.28, tv_c - 0.22, tv_c + 0.04, zf + 0.10, zf + 1.74)
        mg.box(obj_ct, "steel_dark", sx - 0.36, sx + 0.36, tv_c - 0.48, tv_c + 0.10, zf + 1.75, zf + 1.96)
        # Yellow push-button hydraulic pendant control hanging cleanly from overhead reel
        mg.pipe(obj_ct, "rubber_black", (sx, tv_c - 0.58, zf + 1.72), (sx, tv_c - 0.58, zb - 0.18), 0.012, segs=6)
        mg.box(obj_ct, "safety_yellow", sx - 0.065, sx + 0.065, tv_c - 0.64, tv_c - 0.52, zf + 1.54, zf + 1.72)
    mg.pipe(obj_ct, "galvanized", (tu_c - 1.85, tv_c - 0.35, zf + 3.20), (tu_c + 1.85, tv_c - 0.35, zf + 3.20), 0.064, segs=10)
    for rz in (2.25, 2.55, 2.85):
        mg.pipe(obj_ct, "galvanized", (tu_c - 1.85, tv_c - 0.35, zf + rz), (tu_c + 1.85, tv_c - 0.35, zf + rz), 0.024, segs=8)
    add_surgical_lamp(mg, obj_ct, tu_c - 0.85, tv_c + 1.15, zb, z_head=2.50, arm_du=0.35, arm_dv=-0.50)
    add_surgical_lamp(mg, obj_ct, tu_c + 0.85, tv_c + 1.15, zb, z_head=2.50, arm_du=-0.35, arm_dv=-0.50)
    # Caution Hoist/Chute Sign + Red Hose Reels + Corrugated Ceiling Saucer LEDs
    mg.box(obj_ct, "bronze_dark", 12.02, 12.06, -0.50, 0.70, zf + 1.48, zf + 2.22)
    mg.quad_uv(obj_ct, "tex_hoist_sign", (12.005, 0.66, zf + 1.52), (12.005, -0.46, zf + 1.52),
               (12.005, -0.46, zf + 2.18), (12.005, 0.66, zf + 2.18))
    add_red_hose_reel(mg, obj_ct, 12.06, 2.80, zf, wall_dir="+U", z_mount=2.50)
    add_red_hose_reel(mg, obj_ct, 12.06, -5.80, zf, wall_dir="+U", z_mount=2.50)
    for lu in (-8.5, -3.5, 1.5, 6.5, 10.5):
        for lv in (-6.2, -1.6, 2.8):
            mg.cyl(obj_ct, "stainless", lu, lv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_ct, "led_white", lu, lv, zb - 0.095, zb - 0.082, 0.20, segs=14)

    # =========================================================================
    # ZONE 7: ANESTHESIA & LARGE-ANIMAL SURGERY COMPLEX (120) + RECOVERY STALL (124)
    # Exact Match to pvm_int_surgery_01.jpg!
    # =========================================================================
    obj_sg = "BRFM_Int_Surgery"
    mg.box(obj_sg, "floor_clinical", 12.26, 25.80, -8.30, 14.42, zf + 0.010, zf + 0.018)
    # Lowered cleanroom surgical ceiling soffit over Surgery 120 (Z_SURG_CEIL = 4.05) w/ curved hoist slot!
    mg.box(obj_sg, "ceiling", 12.26, 25.80, -1.40, 14.40, Z_SURG_CEIL, Z_SURG_CEIL + 0.14)
    add_partition(mg, obj_sg, "u", 12.15, -8.40, 4.48, zf, zb, [
        (-2.2, -1, True, "stainless", True, "tex_suite", 0.85),
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_sg, "v", -1.45, 12.24, 25.80, zf, zs, [
        (19.0, 1, True, "stainless", False, None, 1.05),  # Wide recovery stall portal into 124!
    ], wall_mat="wall_cmu")
    add_partition(mg, obj_sg, "v", -8.40, 12.24, 25.80, zf, zb, [
        (22.6, -1, True, "stainless", True, "tex_suite", 0.72),
    ], wall_mat="wall_cmu")

    # Heavy Galvanized Cattle Surgical Restraint Pen/Stocks right in center of Surgery 120 (pvm_int_surgery_01.jpg!)
    add_cattle_fence_seg(mg, obj_sg, (16.40, 5.20), (20.40, 5.20), zf + 0.016, height=1.78, solid_kick=0.64)
    add_cattle_fence_seg(mg, obj_sg, (16.40, 7.60), (20.40, 7.60), zf + 0.016, height=1.78, solid_kick=0.64)
    add_cattle_fence_seg(mg, obj_sg, (16.40, 5.20), (16.40, 7.60), zf + 0.016, height=1.78, solid_kick=0.64)
    add_headgate_stanchion(mg, obj_sg, 20.40, 6.40, zf + 0.016, ang_deg=90.0)
    # Twin Articulated Ceiling Multi-LED Surgical Domes over the surgical restraint pen!
    add_surgical_lamp(mg, obj_sg, 17.60, 6.40, zs, z_head=2.52, arm_du=0.45, arm_dv=-0.20)
    add_surgical_lamp(mg, obj_sg, 19.60, 6.40, zs, z_head=2.52, arm_du=-0.45, arm_dv=0.20)
    # Split Brushed Stainless Wall & Base Surgical Cabinets flanking North Surgery Door (u = 18.0 100% clear!)
    for ca, cb in [(13.00, 16.80), (19.20, 23.20)]:
        mg.box(obj_sg, "stainless", ca, cb, 13.50, 14.32, zf + 0.022, zf + 0.90)
        mg.box(obj_sg, "stainless", ca, cb, 13.86, 14.32, zf + 1.56, zf + 2.48)
        n_c = max(3, int((cb - ca) / 1.0))
        for ci in range(n_c):
            cu_c = ca + 0.10 + ci * ((cb - ca - 0.20) / n_c)
            mg.box(obj_sg, "chrome", cu_c + 0.40, cu_c + 0.44, 13.825, 13.855, zf + 1.66, zf + 1.90)
            mg.box(obj_sg, "chrome", cu_c + 0.40, cu_c + 0.44, 13.465, 13.495, zf + 0.56, zf + 0.78)
    add_stainless_sink(mg, obj_sg, 24.40, 14.00, zf + 0.020, wall_dir="+V")
    # Large Glowing Wall-Mounted Veterinary Radiology / PACS Flat-Screen TV on East Wall (clear of v=4.5 door frame!)
    mg.box(obj_sg, "bronze_dark", 25.66, 25.76, 5.60, 8.40, zf + 1.25, zf + 2.75)
    mg.quad_uv(obj_sg, "tex_rad_tv", (25.645, 8.34, zf + 1.30), (25.645, 5.66, zf + 1.30),
               (25.645, 5.66, zf + 2.70), (25.645, 8.34, zf + 2.70))
    # Mobile Large-Animal Anesthesia Machine w/ Grounded Casters, Monitor Post, Drawers, ECG & Green O2 Cylinders!
    mg.box(obj_sg, "stainless", 14.60, 15.40, 8.20, 9.10, zf + 0.14, zf + 0.96)
    mg.box(obj_sg, "counter_quartz", 14.56, 15.44, 8.16, 9.14, zf + 0.964, zf + 1.00)
    for cx in (14.68, 15.32):
        for cy in (8.28, 9.02):
            mg.pipe(obj_sg, "chrome", (cx, cy, zf + 0.08), (cx, cy, zf + 0.14), 0.018, segs=8)
            mg.cyl(obj_sg, "bronze_dark", cx, cy, zf + 0.020, zf + 0.08, 0.038, segs=10)
    for dz_a in (0.32, 0.56, 0.80):
        mg.box(obj_sg, "chrome", 14.84, 15.16, 8.175, 8.195, zf + dz_a, zf + dz_a + 0.024)
    mg.cyl(obj_sg, "chrome", 15.00, 8.44, zf + 1.002, zf + 1.14, 0.024, segs=10)
    mg.box(obj_sg, "bronze_dark", 14.70, 15.30, 8.40, 8.48, zf + 1.14, zf + 1.66)
    mg.quad_uv(obj_sg, "tex_ecg", (14.73, 8.388, zf + 1.17), (15.27, 8.388, zf + 1.17),
               (15.27, 8.388, zf + 1.63), (14.73, 8.388, zf + 1.63))
    for cy_o2 in (8.62, 8.90):
        mg.cyl(obj_sg, "pipe_green", 15.28, cy_o2, zf + 0.20, zf + 1.14, 0.082, segs=12)
        mg.cyl(obj_sg, "chrome", 15.28, cy_o2, zf + 1.145, zf + 1.24, 0.028, segs=10)
    add_red_hose_reel(mg, obj_sg, 25.74, 11.40, zf, wall_dir="+U", z_mount=2.45)
    # Recessed Surgical Rectangular LED Troffers + Stainless HEPA Laminar Diffusers!
    for lu in (14.8, 18.6, 22.4):
        for lv in (1.6, 6.4, 11.2):
            mg.box(obj_sg, "led_white", lu - 0.65, lu + 0.65, lv - 0.30, lv + 0.30, zs - 0.030, zs - 0.004)
            mg.box(obj_sg, "stainless", lu - 0.55, lu + 0.55, lv + 0.55, lv + 1.25, zs - 0.020, zs - 0.004)

    # Padded Induction & Recovery Stall 124 (u = 12.24..25.80, v = -8.30..-1.55)
    mg.box(obj_sg, "rubber_black", 12.40, 21.80, -8.20, -1.65, zf + 0.018, zf + 0.042)
    mg.box(obj_sg, "pad_recovery", 12.32, 12.46, -8.15, -1.65, zf + 0.046, zf + 2.25)
    mg.box(obj_sg, "pad_recovery", 12.50, 21.60, -8.28, -8.14, zf + 0.046, zf + 2.25)

    # =========================================================================
    # ZONE 8: SOUTH CALF STALLS (141-149 / 1H06) & ICONIC CURVED-WALL CATTLE HOSPITAL STALLS (158-168 / 1H07)
    # Exact Match to pvm_int_cattle_stalls_01.jpg!
    # =========================================================================
    obj_st = "BRFM_Int_CattleStalls"
    # 5 South-Central Calf / Medium Ruminant Holding Stalls (141, 143, 145, 147, 149: u = -7.6..+12.4, v = -14.2..-10.6)
    for si in range(5):
        su0 = -7.60 + si * 4.00
        su1 = su0 + 3.86
        mg.box(obj_st, "wall_cmu", su0, su0 + 0.16, -14.20, -10.60, zf + 0.006, zf + 2.20)
        if si == 4:
            mg.box(obj_st, "wall_cmu", su1 - 0.16, su1, -14.20, -10.60, zf + 0.006, zf + 2.20)
        mg.box(obj_st, "wall_cmu", su0 + 0.16, su1 - 0.16, -14.20, -14.04, zf + 0.006, zf + 2.20)
        add_cattle_fence_seg(mg, obj_st, (su0 + 0.20, -10.65), (su1 - 0.20, -10.65), zf, height=1.68, solid_kick=0.58)
        mg.box(obj_st, "bedding", su0 + 0.22, su1 - 0.22, -13.96, -10.80, zf + 0.008, zf + 0.065)

    # 6 Iconic Curved-Wall Cattle Hospital Stalls (158..168, u = -12.0..+18.0, v = -19.2..-14.5) opening onto South Alley 1H07!
    for ci in range(6):
        cu0 = -12.00 + ci * 5.00
        cu1 = cu0 + 4.82
        # Straight rear wall + seamless monolithic curved white-painted concrete stall divider (0 SAT, smooth sweep!)
        mg.box(obj_st, "wall_stall_white", cu0 + 0.19, cu1, -14.58, -14.42, zf + 0.004, zf + 2.28)
        outer_pts = [(cu0, -14.42), (cu0, -17.40)]
        inner_pts = [(cu0 + 0.18, -14.42), (cu0 + 0.18, -17.40)]
        r_out, r_in = 1.68, 1.50
        for ks in range(1, 7):
            a = math.radians(ks * 12.0)
            outer_pts.append((cu0 + r_out - r_out * math.cos(a), -17.40 - r_out * math.sin(a)))
            inner_pts.append((cu0 + r_out - r_in * math.cos(a), -17.40 - r_in * math.sin(a)))
        curved_poly = outer_pts + list(reversed(inner_pts))
        mg.prism_z(obj_st, "wall_stall_white", curved_poly, zf + 0.004, zf + 2.28)
        # Heavy Galvanized Black-Capped Cattle Headgate Stanchion + Stall Gate facing South Barn Alley 1H07!
        add_headgate_stanchion(mg, obj_st, cu0 + 1.85, -19.05, zf, ang_deg=0.0)
        add_cattle_fence_seg(mg, obj_st, (cu0 + 2.50, -19.05), (cu1 - 0.10, -19.05), zf, height=1.78, solid_kick=0.62)
        mg.box(obj_st, "bedding", cu0 + 1.65, cu1 - 0.24, -18.75, -14.70, zf + 0.014, zf + 0.065)
        mg.cushion_box(obj_st, "hay_gold", cu0 + 0.45, cu0 + 1.45, -15.40, -14.75, zf + 0.016, zf + 0.65, bevel=0.06)

    # Overhead Yellow Chain Hoist & Steel Monorail I-Beam + Hanging Unit Heaters + Trench Grates along South Alley 1H07!
    mg.box(obj_st, "steel_dark", -14.00, 21.00, -21.25, -21.05, zb - 0.24, zb - 0.02)
    mg.box(obj_st, "safety_yellow", 4.60, 5.45, -21.38, -20.92, zb - 0.66, zb - 0.26)
    mg.pipe(obj_st, "steel_dark", (5.02, -21.15, zb - 1.65), (5.02, -21.15, zb - 0.66), 0.016, segs=6)
    mg.box(obj_st, "safety_yellow", 4.94, 5.10, -21.22, -21.08, zb - 1.82, zb - 1.65)
    add_trench_grate(mg, obj_st, -14.00, 20.50, -21.30, -20.98, zf)
    for hu in (-8.5, 4.0, 16.5):
        add_unit_heater(mg, obj_st, hu, -22.25, zb, ang_deg=0.0)
    # Motorized galvanized interior louver backs on ALL 5 South Cattle Alley louvers (0 black voids, photo match!)
    for k in range(5):
        lu0 = U_SW_STEP + 0.248 + 8.0 + k * 6.4
        lu1 = lu0 + 3.40
        mg.box(obj_st, "galvanized", lu0, lu1, V_S_OUT + 0.37, V_S_OUT + 0.50, 1.30, 3.30)
        for bi in range(6):
            bz = 1.46 + bi * 0.34
            mg.box(obj_st, "stainless", lu0 + 0.08, lu1 - 0.08, V_S_OUT + 0.505, V_S_OUT + 0.56, bz, bz + 0.06)
    add_red_hose_reel(mg, obj_st, -15.60, -22.96, zf, wall_dir="-V", z_mount=2.45)
    add_red_hose_reel(mg, obj_st, 22.00, -22.96, zf, wall_dir="-V", z_mount=2.45)
    for lu in (-12.5, -6.5, -0.5, 5.5, 11.5, 17.5, 23.0):
        for lv in (-22.15, -9.60):
            mg.cyl(obj_st, "stainless", lu, lv, zb - 0.08, zb - 0.008, 0.24, segs=14)
            mg.cyl(obj_st, "led_white", lu, lv, zb - 0.095, zb - 0.082, 0.20, segs=14)

    # =========================================================================
    # ZONE 9: EAST SUPPORT, FEED/HAY STORAGE & MECHANICAL WING (119/1S01/121/123/127/131)
    # =========================================================================
    obj_es = "BRFM_Int_EastSupport"
    add_partition(mg, obj_es, "u", 25.92, V_E_S + 0.08, V_E_N + 0.04, zf, zb, [
        (-11.0, -1, False, "stainless", False, "tex_suite"),
        (-3.5, -1, False, "stainless", False, "tex_suite"),
        (4.5, -1, True, "stainless", False, "tex_suite"),
        (11.8, -1, False, "stainless", False, "tex_suite"),
    ], wall_mat="wall_cmu")
    for pv in (-8.2, 0.0, 8.8):
        add_partition(mg, obj_es, "v", pv, 26.02, U_E_OUT - 0.38, zf, zb, [], wall_mat="wall_cmu")
    # Stacked Golden Hay Bales & Bedding Pallets in 121 & 123 (u = 26.2..30.2, v = -8.0..+8.6)
    for bv in (-6.4, -3.6, 1.8, 4.6):
        mg.box(obj_es, "door_oak", 26.80, 29.60, bv - 0.80, bv + 0.80, zf + 0.006, zf + 0.14)
        mg.cushion_box(obj_es, "hay_gold", 26.90, 29.50, bv - 0.72, bv + 0.72, zf + 0.148, zf + 0.92, bevel=0.06)
        mg.cushion_box(obj_es, "hay_gold", 26.95, 29.45, bv - 0.68, bv + 0.68, zf + 0.928, zf + 1.66, bevel=0.06)
    # NEMA Electrical/HVAC Switchgear in South Utility Room 127/131 (clear of East door!) + Interior Steel Stair 1S01!
    for nv in (-13.6, -9.2):
        mg.box(obj_es, "nema_gray", 29.65, 30.28, nv - 0.65, nv + 0.65, zf + 0.006, zf + 2.18)
        mg.box(obj_es, "bronze_dark", 29.62, 29.645, nv - 0.56, nv + 0.56, zf + 0.18, zf + 2.04)
    # Galvanized interior louver backs on BOTH East Wing louvers (v = -9.2..-7.2 & +7.1..+8.9)
    for lv0, lv1 in [(-9.25, -7.15), (7.05, 8.95)]:
        mg.box(obj_es, "galvanized", U_E_OUT - 0.50, U_E_OUT - 0.37, lv0, lv1, 1.10, 3.00)
    # Steel Stair 1S01 (u = 26.4..29.8, v = 9.4..13.4)
    for st_i in range(16):
        su_s = 26.50 + st_i * 0.21
        sz_s = zf + 0.22 + st_i * 0.20
        mg.box(obj_es, "galvanized", su_s, su_s + 0.20, 10.60, 12.10, sz_s - 0.05, sz_s)
    for lv in (-11.5, -4.0, 4.0, 11.5):
        mg.box(obj_es, "led_white", 27.60, 28.60, lv - 0.55, lv + 0.55, zb - 0.030, zb - 0.004)
