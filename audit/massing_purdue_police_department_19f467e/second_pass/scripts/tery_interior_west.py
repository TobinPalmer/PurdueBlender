"""West & Core Wing rooms (911 Dispatch Center Rm 173, Detectives Rm 158 + Dedicated
Interrogation Room, Patrol Bullpen & Officer Locker Room, Hardened Records Vault
& Evidence Intake, Officer Break Room & Kitchenette, Central Utility Basement w/
monolithic concrete switchback stairwell, boilers & 911 UPS racks) + ALL ceiling
troffers & invisible Cycles AREA lights for R159 TERY.
"""

import math
from tery_core import Z_B1, Z_B1_CEIL, Z_F1, Z_FLOOR_TOP, Z_F1_CEIL
from tery_furniture import (
    add_cafe_chair,
    add_ergonomic_chair,
    add_locker_unit,
    add_monitor_set,
    add_workstation_desk,
)
from tery_interior_east import build_interior_partition
from tery_mech_props import (
    add_bankers_box,
    add_detailed_boiler,
    add_detailed_switchgear,
    add_detailed_ups_rack,
    add_dispatch_radio_turret,
    add_evidence_intake_props,
)
from tery_mesh import add_area_light, add_troffer_and_light


def build_west_core_and_basement(fr, col, root, b_wall, b_ceil, b_furn, b_iglass, b_base):
    z0 = Z_FLOOR_TOP

    # -----------------------------------------------------------------------
    # ROOM 2: 911 PUBLIC SAFETY DISPATCH CENTER (Rm 173, u=-6.6..2.3, v=-14.4..-3.9)
    # -----------------------------------------------------------------------
    b_furn.sign_on_wall("+U", 2.48, -7.7, 1.56, 0.68, 0.24, "TERY_Sign_Dispatch", frame_mat="bronze")
    for av in (-12.5, -10.5, -8.5, -6.5):
        b_furn.box(-6.59, -6.52, av - 0.72, av + 0.72, 1.15, 2.55, "accent_navy")
    # Giant Dual 911 Video Status Wall on South reinforced wall (v = -14.36)
    b_furn.sign_on_wall("+V", -4.1, -14.36, 1.98, 2.80, 1.40, "TERY_CAD_Screen", frame_mat="steel_dark")
    b_furn.sign_on_wall("+V", -0.6, -14.36, 1.98, 2.80, 1.40, "TERY_EOC_Map", frame_mat="steel_dark")
    # 4 Multi-Screen 911 CAD Dispatch Consoles
    for cu, cv in [(-4.3, -10.8), (-0.4, -10.8), (-4.3, -7.2), (-0.4, -7.2)]:
        b_furn.box(cu - 1.25, cu + 1.25, cv - 0.46, cv + 0.46, z0 + 0.72, z0 + 0.77, "granite")
        b_furn.box(cu - 1.18, cu + 1.18, cv - 0.40, cv + 0.40, z0 + 0.01, z0 + 0.715, "steel_dark")
        add_monitor_set(b_furn, cu, cv - 0.14, z0 + 0.77, yaw=0.0, count=3, screen_mat="TERY_CAD_Screen")
        add_dispatch_radio_turret(b_furn, cu - 0.92, cv + 0.02, z0 + 0.77)
        add_ergonomic_chair(b_furn, cu, cv + 0.78, z0, yaw=math.pi)
    # Sergeant Supervisor Podium
    b_furn.box(0.8, 1.9, -5.6, -4.6, z0 + 0.01, z0 + 1.08, "walnut")
    add_monitor_set(b_furn, 1.35, -5.1, z0 + 1.08, yaw=math.pi, count=1, screen_mat="TERY_CAD_Screen")

    # -----------------------------------------------------------------------
    # ROOM 5: SPECIAL SERVICES, DETECTIVES & INTERROGATION ROOM (Rm 158)
    # -----------------------------------------------------------------------
    # Detectives open investigator suite (v = 19.2..29.8)
    for du, dv, dyaw in [
        (-4.6, 26.8, math.pi), (-0.8, 26.8, math.pi),
        (-4.6, 22.4, 0.0), (-0.8, 22.4, 0.0),
    ]:
        add_workstation_desk(b_furn, du, dv, z0, w=1.65, d=0.78, yaw=dyaw, monitors=2, chair=True)
    # Lateral steel case-file cabinets w/ 4 drawer reveals & chrome pulls along West wall
    for fv in (20.4, 24.4, 28.0):
        b_furn.box(-6.54, -6.02, fv - 0.60, fv + 0.60, z0 + 0.01, z0 + 1.38, "steel_locker")
        for dz in (0.08, 0.40, 0.72, 1.04):
            b_furn.box(-6.01, -5.985, fv - 0.54, fv + 0.54, z0 + dz, z0 + dz + 0.27, "steel_locker")
            b_furn.box(-5.975, -5.955, fv - 0.14, fv + 0.14, z0 + dz + 0.16, z0 + dz + 0.19, "chrome")
    b_furn.sign_on_wall("-U", 2.31, 25.4, 1.76, 2.60, 1.30, "TERY_Whiteboard_Briefing", frame_mat="chrome")
    # Populate South-East Detectives nook (left background of int_05!) w/ EOC sector map & case file cabinet!
    b_furn.sign_on_wall("+V", 0.55, 14.90, 1.76, 2.20, 1.12, "TERY_EOC_Map", frame_mat="walnut")
    b_furn.box(1.50, 2.26, 16.0, 17.3, z0 + 0.01, z0 + 1.38, "steel_locker")
    for dz in (0.08, 0.40, 0.72, 1.04):
        b_furn.box(1.465, 1.490, 16.06, 17.24, z0 + dz, z0 + dz + 0.27, "steel_locker")
        b_furn.box(1.440, 1.460, 16.50, 16.80, z0 + dz + 0.16, z0 + dz + 0.19, "chrome")

    # Dedicated Enclosed Interrogation Room (u = -6.6..-1.4, v = 14.9..19.0) w/ One-Way Observation Window!
    build_interior_partition(b_wall, "U", -1.4, 14.92, 19.02, doors=[(16.2, 17.3, "ajar")])
    # North partition w/ fully framed 4-sided bronze recessed observation window (ZERO edge daylight slit!)
    b_wall.box(-6.58, -5.22, 18.93, 19.07, z0 + 0.008, Z_F1_CEIL - 0.008, "plaster")
    b_wall.box(-2.58, -1.48, 18.93, 19.07, z0 + 0.008, Z_F1_CEIL - 0.008, "plaster")
    b_wall.box(-5.22, -2.58, 18.93, 19.07, z0 + 0.008, 1.04, "plaster")
    b_wall.box(-5.22, -2.58, 18.93, 19.07, 2.26, Z_F1_CEIL - 0.008, "plaster")
    b_furn.box(-5.22, -2.58, 18.90, 19.10, 1.045, 1.09, "bronze")
    b_furn.box(-5.22, -2.58, 18.90, 19.10, 2.21, 2.255, "bronze")
    b_furn.box(-5.22, -5.16, 18.90, 19.10, 1.095, 2.205, "bronze")  # Left vertical jamb mullion
    b_furn.box(-2.64, -2.58, 18.90, 19.10, 1.095, 2.205, "bronze")  # Right vertical jamb mullion
    # Wound so normal faces +V (Detectives=clear front, Interrogation -V=dark smoked one-way mirror!)
    b_iglass.quad_uv((-2.62, 19.00, 1.08), (-5.18, 19.00, 1.08),
                     (-5.18, 19.00, 2.22), (-2.62, 19.00, 2.22), "glass_oneway")
    # Acoustic baffles, bolted steel interview table, 3 chairs, visible ceiling CCTV dome & REC light!
    for au in (-5.4, -3.9, -2.4):
        b_furn.box(au - 0.55, au + 0.55, 14.90, 14.96, 1.10, 2.40, "accent_navy")
    b_furn.box(-4.8, -3.0, 16.4, 17.5, z0 + 0.72, z0 + 0.77, "oak_light")
    b_furn.box(-4.15, -3.65, 16.75, 17.15, z0 + 0.01, z0 + 0.715, "steel_dark")  # Bolted steel pedestal
    # Case folder, digital voice recorder & stainless water cup on interview table
    b_furn.box(-3.80, -3.45, 17.02, 17.30, z0 + 0.778, z0 + 0.80, "accent_navy")
    b_furn.box(-4.25, -4.12, 16.86, 17.04, z0 + 0.778, z0 + 0.805, "steel_dark")
    b_furn.cylinder_z(-4.45, 16.65, z0 + 0.778, z0 + 0.89, 0.042, "chrome", segs=12)
    add_ergonomic_chair(b_furn, -3.9, 15.95, z0, yaw=0.0, mat_seat="steel_dark")
    add_ergonomic_chair(b_furn, -4.3, 17.95, z0, yaw=math.pi, mat_seat="fabric_navy")
    add_ergonomic_chair(b_furn, -3.4, 17.95, z0, yaw=math.pi, mat_seat="fabric_navy")
    # Prominent NW ceiling CCTV dome camera + chrome collar + glowing red RECORDING indicator above mirror!
    b_furn.cylinder_z(-5.85, 18.45, Z_F1_CEIL - 0.08, Z_F1_CEIL - 0.018, 0.14, "chrome", segs=16)
    b_furn.cylinder_z(-5.85, 18.45, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.085, 0.11, "steel_dark", segs=16)
    b_furn.box(-4.15, -3.65, 18.88, 18.92, 2.38, 2.50, "steel_dark")
    b_furn.box(-4.08, -3.72, 18.85, 18.875, 2.41, 2.47, "emit_red")

    # -----------------------------------------------------------------------
    # ROOM 6: PATROL SQUAD BULLPEN & OFFICER LOCKER ROOM (u=-15.5..-6.8, v=-1.1..14.7)
    # -----------------------------------------------------------------------
    for row_v, dyaw in [(2.6, 0.0), (8.2, math.pi)]:
        for du in (-13.6, -11.4, -9.2):
            add_workstation_desk(b_furn, du, row_v, z0, w=1.55, d=0.76,
                                 yaw=dyaw, top_mat="oak_light", monitors=2, chair=True)
    # 12 Detailed Vented Blue-Steel Officer Gear Lockers along East wall (u = -6.82)
    for idx in range(12):
        lv = 0.4 + idx * 0.62
        add_locker_unit(b_furn, -6.82, lv, lv + 0.59, z0, facing="-U")
    # Solid Oak Officer Gear Bench in front of lockers + tactical gear bags
    b_furn.box(-8.12, -7.68, 0.8, 7.2, z0 + 0.42, z0 + 0.47, "oak_light")
    for bv in (1.2, 3.1, 5.0, 6.8):
        b_furn.box(-8.06, -7.74, bv - 0.04, bv + 0.04, z0 + 0.01, z0 + 0.415, "steel_dark")
    b_furn.box(-8.04, -7.76, 2.0, 2.55, z0 + 0.478, z0 + 0.72, "accent_navy")  # Duty gear bag
    b_furn.box(-8.04, -7.76, 5.4, 5.95, z0 + 0.478, z0 + 0.72, "leather_dark")
    # Desktop 6-slot Police Radio Charger Bank + Roll-Call Briefing Whiteboard
    b_furn.box(-14.8, -11.8, 13.8, 14.58, z0 + 0.01, z0 + 0.86, "steel_dark")
    b_furn.box(-14.4, -12.6, 13.95, 14.35, z0 + 0.865, z0 + 0.96, "bronze")
    for r in range(6):
        ru = -14.25 + r * 0.28
        b_furn.box(ru - 0.04, ru + 0.04, 14.08, 14.22, z0 + 0.965, z0 + 1.16, "steel_dark")
        b_furn.cylinder_z(ru + 0.02, 14.15, z0 + 1.165, z0 + 1.32, 0.008, "steel_dark", segs=8)
    b_furn.sign_on_wall("-V", -10.2, 14.70, 1.76, 2.60, 1.28, "TERY_Whiteboard_Briefing", frame_mat="chrome")

    # -----------------------------------------------------------------------
    # ROOM 7: HARDENED RECORDS VAULT & EVIDENCE INTAKE (u=-6.6..2.3, v=3.2..14.7)
    # -----------------------------------------------------------------------
    b_furn.sign_on_wall("+U", 2.48, 10.6, 1.56, 0.72, 0.24, "TERY_Sign_Vault", frame_mat="bronze")
    b_furn.sign_on_wall("-V", 0.75, 14.70, 1.82, 2.10, 0.68, "TERY_Sign_Vault", frame_mat="bronze")
    for su in (-5.4, -3.2, -1.0):
        b_furn.box(su - 0.42, su + 0.42, 4.6, 13.2, z0 + 0.01, z0 + 0.08, "steel_dark")
        for sz in (0.58, 1.12, 1.66, 2.20):
            b_furn.box(su - 0.40, su + 0.40, 4.6, 13.2, z0 + sz, z0 + sz + 0.03, "galv")
            for bv in range(5, 13):
                bcol = "paper_white" if (bv + int(sz * 3)) % 2 == 0 else "kraft_tan"
                add_bankers_box(b_furn, su, bv, z0 + sz + 0.03, body_mat=bcol)
        for pv in (4.65, 7.5, 10.35, 13.15):
            for side in (-0.38, 0.38):
                b_furn.box(su + side - 0.025, su + side + 0.025, pv - 0.025, pv + 0.025,
                           z0 + 0.085, z0 + 2.30, "steel_dark")
    # Stainless Chain-of-Custody Evidence Intake Table w/ Digital Scale, Sealed Evidence Bag, Clipboard & Logbook!
    b_furn.box(0.4, 1.9, 5.0, 7.4, z0 + 0.84, z0 + 0.89, "chrome")
    for tu, tv in [(0.5, 5.1), (1.8, 5.1), (0.5, 7.3), (1.8, 7.3)]:
        b_furn.cylinder_z(tu, tv, z0 + 0.01, z0 + 0.835, 0.028, "chrome", segs=10)
    add_evidence_intake_props(b_furn, z0 + 0.89)

    # -----------------------------------------------------------------------
    # ROOM 8: OFFICER BREAK ROOM & KITCHENETTE (u=-15.5..-6.8, v=14.9..29.8)
    # -----------------------------------------------------------------------
    # Grounded kitchenette base cabinet w/ recessed dark toe-kick, door panels & pulls!
    b_furn.box(-14.55, -8.85, 14.96, 15.58, z0 + 0.008, z0 + 0.12, "steel_dark")
    b_furn.box(-14.6, -8.8, 14.94, 15.66, z0 + 0.125, z0 + 0.87, "walnut")
    for k in range(6):
        ku0 = -14.5 + k * 0.92
        b_furn.box(ku0 + 0.04, ku0 + 0.86, 15.668, 15.685, z0 + 0.16, z0 + 0.82, "walnut")
        b_furn.box(ku0 + 0.72, ku0 + 0.76, 15.692, 15.712, z0 + 0.64, z0 + 0.78, "chrome")
    b_furn.box(-14.64, -8.76, 14.92, 15.72, z0 + 0.875, z0 + 0.92, "granite")
    # Tiled backsplash & recessed stainless sink bowl + curved chrome gooseneck faucet
    b_furn.box(-14.60, -8.80, 14.92, 14.96, z0 + 0.925, z0 + 1.46, "tile_restroom")
    b_furn.box(-12.60, -11.80, 15.08, 15.54, z0 + 0.924, z0 + 0.938, "basin_dark")
    b_furn.cylinder_z(-12.2, 15.02, z0 + 0.925, z0 + 1.24, 0.016, "chrome", segs=10)
    b_furn.pipe((-12.2, 15.02, z0 + 1.24), (-12.2, 15.26, z0 + 1.18), 0.014, "chrome", segs=10)
    # Upper cabinets w/ door panels & pulls
    b_furn.box(-14.6, -10.2, 14.94, 15.32, z0 + 1.48, z0 + 2.24, "walnut")
    for k in range(4):
        ku0 = -14.5 + k * 1.06
        b_furn.box(ku0 + 0.04, ku0 + 0.98, 15.328, 15.345, z0 + 1.52, z0 + 2.20, "walnut")
        b_furn.box(ku0 + 0.84, ku0 + 0.88, 15.352, 15.370, z0 + 1.58, z0 + 1.72, "chrome")
    # Detailed split-door stainless refrigerator w/ vertical handles & detailed microwave!
    b_furn.box(-8.60, -7.45, 14.94, 15.78, z0 + 0.01, z0 + 1.98, "chrome")
    b_furn.box(-8.56, -8.04, 15.788, 15.815, z0 + 0.06, z0 + 1.94, "chrome")
    b_furn.box(-8.00, -7.49, 15.788, 15.815, z0 + 0.06, z0 + 1.94, "chrome")
    b_furn.box(-8.12, -8.08, 15.825, 15.855, z0 + 0.85, z0 + 1.45, "steel_dark")
    b_furn.box(-7.96, -7.92, 15.825, 15.855, z0 + 0.85, z0 + 1.45, "steel_dark")
    b_furn.box(-10.1, -9.25, 15.04, 15.52, z0 + 0.928, z0 + 1.28, "steel_dark")
    b_furn.box(-10.02, -9.52, 15.528, 15.542, z0 + 0.98, z0 + 1.22, "bronze")
    b_furn.box(-9.45, -9.32, 15.528, 15.542, z0 + 0.98, z0 + 1.22, "chrome")
    # Commercial stainless coffee maker, glass carafe & ceramic mugs on counter + East wall bulletin board!
    b_furn.box(-14.25, -13.75, 15.05, 15.48, z0 + 0.928, z0 + 1.38, "steel_dark")
    b_furn.cylinder_z(-14.00, 15.36, z0 + 0.94, z0 + 1.14, 0.085, "bronze", segs=12)
    for mu_m, mcol in [(-13.45, "paper_white"), (-13.22, "accent_navy"), (-12.99, "fascia_red")]:
        b_furn.cylinder_z(mu_m, 15.42, z0 + 0.928, z0 + 1.04, 0.042, mcol, segs=10)
    b_furn.sign_on_wall("-U", -6.78, 18.8, 1.72, 2.10, 1.10, "TERY_Whiteboard_Briefing", frame_mat="walnut")
    # 3 Cafe Dining Tables w/ 4 slender 4-leg curved Cafe Chairs each!
    for tv in (19.0, 23.2, 27.0):
        b_furn.box(-12.4, -9.8, tv - 0.55, tv + 0.55, z0 + 0.72, z0 + 0.76, "oak_light")
        for lu in (-12.1, -10.1):
            b_furn.cylinder_z(lu, tv, z0 + 0.01, z0 + 0.715, 0.036, "steel_dark", segs=12)
        for cu in (-11.7, -10.5):
            add_cafe_chair(b_furn, cu, tv - 0.92, z0, yaw=0.0, mat_seat="fabric_navy")
            add_cafe_chair(b_furn, cu, tv + 0.92, z0, yaw=math.pi, mat_seat="fabric_navy")

    # -----------------------------------------------------------------------
    # ROOM 9B: SW PATROL EQUIPMENT / ARMORY & BOOKING PROCESSING ROOMS (plan_01!)
    # -----------------------------------------------------------------------
    # SW Patrol Equipment & Vehicle Prep Bay (u = -15.4..-6.9, v = -14.6..-4.0)
    b_furn.box(-14.6, -9.6, -14.2, -13.3, z0 + 0.01, z0 + 0.88, "steel_dark")
    b_furn.box(-14.65, -9.55, -14.25, -13.25, z0 + 0.888, z0 + 0.94, "oak_light")  # Gear workbench
    for cu in (-13.8, -12.6, -11.4, -10.2):
        b_furn.box(cu - 0.18, cu + 0.18, -11.8, -11.44, z0 + 0.01, z0 + 0.04, "safety_yellow")
        b_furn.cylinder_z(cu, -11.62, z0 + 0.045, z0 + 0.68, 0.11, "safety_yellow", segs=10)
    # Equipment storage rack along East wall of SW Prep Bay (u = -7.8..-7.0)
    b_furn.box(-7.8, -7.0, -13.2, -5.8, z0 + 0.01, z0 + 0.08, "steel_dark")
    for sz in (0.65, 1.30, 1.95):
        b_furn.box(-7.76, -7.04, -13.2, -5.8, z0 + sz, z0 + sz + 0.03, "galv")
        for bv in (-12.4, -10.8, -9.2, -7.6, -6.4):
            b_furn.box(-7.68, -7.12, bv - 0.34, bv + 0.34, z0 + sz + 0.038, z0 + sz + 0.42, "accent_navy")
    # South-Central Booking & Processing Room (u = -6.5..2.2, v = -24.1..-14.7)
    add_workstation_desk(b_furn, -2.4, -17.4, z0, w=2.20, d=0.82, yaw=math.pi, top_mat="granite", monitors=2, chair=True)
    # Detention stainless holding bench along West wall + Fingerprint Live-Scan Kiosk
    b_furn.box(-6.40, -5.82, -21.8, -17.4, z0 + 0.44, z0 + 0.50, "chrome")
    for bv in (-21.4, -19.6, -17.8):
        b_furn.box(-6.34, -5.88, bv - 0.05, bv + 0.05, z0 + 0.01, z0 + 0.435, "steel_dark")
    b_furn.box(0.6, 1.6, -21.8, -20.8, z0 + 0.01, z0 + 1.04, "steel_dark")  # Live-scan kiosk
    b_furn.box(0.7, 1.5, -21.7, -20.9, z0 + 1.048, z0 + 1.10, "chrome")
    b_furn.box(-4.2, -0.8, -24.16, -24.08, z0 + 0.20, z0 + 2.25, "paper_white")  # Mugshot height backdrop

    # -----------------------------------------------------------------------
    # ROOM 10: CENTRAL UTILITY BASEMENT & MONOLITHIC SWITCHBACK STAIRWELL
    # -----------------------------------------------------------------------
    b_base.box(-6.8, 5.1, -3.8, 3.2, Z_B1 - 0.22, Z_B1, "concrete_raw")
    b_base.box(-6.8, -6.5, -3.5, 2.9, Z_B1 + 0.008, -0.18, "concrete_raw")
    b_base.box(4.8, 5.1, -3.5, 2.9, Z_B1 + 0.008, -0.18, "concrete_raw")
    b_base.box(-6.8, 5.1, -3.8, -3.51, Z_B1 + 0.008, -0.18, "concrete_raw")
    b_base.box(-6.8, 5.1, 2.91, 3.2, Z_B1 + 0.008, -0.18, "concrete_raw")
    # Solid monolithic concrete steps (full depth down to landing/slab -> ZERO sunlight slits!)
    n_steps = 8
    for i in range(n_steps):
        z_t = Z_F1 - (i + 1) * ((Z_F1 - (-1.46)) / n_steps)
        va = -0.90 + i * (2.50 / n_steps)
        vb = va + (2.50 / n_steps) - 0.008
        b_base.box(-4.60, -2.92, va, vb, z_t - 0.34, z_t, "concrete_raw")
        b_base.box(-4.58, -2.94, va + 0.008, va + 0.055, z_t + 0.006, z_t + 0.018, "safety_yellow")
    b_base.box(-6.45, -2.92, 1.61, 2.88, -1.66, -1.46, "concrete_raw")
    for i in range(n_steps):
        z_t = -1.46 - (i + 1) * (1.50 / n_steps)
        vb = 1.60 - i * (2.50 / n_steps)
        va = vb - (2.50 / n_steps) + 0.008
        b_base.box(-6.45, -4.72, va, vb, Z_B1 + 0.008, z_t, "concrete_raw")
        b_base.box(-6.43, -4.74, vb - 0.055, vb - 0.008, z_t + 0.006, z_t + 0.018, "safety_yellow")
    # Sloped dark-steel handrails & 1F stairwell safety guardrails
    b_base.pipe((-4.66, -0.88, Z_F1 + 0.92), (-4.66, 1.60, -1.46 + 0.92), 0.026, "steel_dark", segs=10)
    b_base.pipe((-4.66, 1.60, -1.46 + 0.92), (-4.66, -0.88, Z_B1 + 0.92), 0.026, "steel_dark", segs=10)
    b_base.pipe((-6.38, 1.60, -1.46 + 0.92), (-6.38, -0.88, Z_B1 + 0.92), 0.026, "steel_dark", segs=10)
    b_furn.pipe((-6.50, -1.00, z0 + 1.02), (-4.66, -1.00, z0 + 1.02), 0.028, "steel_dark", segs=10)
    b_furn.pipe((-6.50, -1.00, z0 + 0.02), (-6.50, -1.00, z0 + 1.02), 0.028, "steel_dark", segs=10)
    b_furn.pipe((-4.66, -1.00, z0 + 0.02), (-4.66, -1.00, z0 + 1.02), 0.028, "steel_dark", segs=10)
    # Detailed Commercial Mechanical Plant: Twin Boilers, Switchgear Cabinet, 911 UPS Racks & Overhead Duct!
    for bu in (1.2, 3.2):
        add_detailed_boiler(b_base, bu, Z_B1)
    b_base.pipe((-2.2, 1.55, -0.45), (4.4, 1.55, -0.45), 0.055, "pipe_copper", segs=12)
    b_base.box(-2.4, 4.4, -0.2, 0.4, -0.68, -0.34, "galv")
    for ru in (-1.2, 0.2, 1.6):
        add_detailed_ups_rack(b_base, ru, Z_B1)
    add_detailed_switchgear(b_base, 4.80, -2.6, -0.3, Z_B1)
    # Wall-mounted industrial stairwell bulkhead sconce on North landing wall (ZERO floating shaft fixture!)
    b_base.box(-5.0, -4.2, 2.80, 2.89, -0.58, -0.42, "steel_dark")
    b_base.box(-4.94, -4.26, 2.74, 2.79, -0.55, -0.45, "emit_warm")

    # -----------------------------------------------------------------------
    # ALL 1F & BASEMENT CEILING TROFFERS + INVISIBLE NATIVE CYCLES AREA LIGHTS
    # -----------------------------------------------------------------------
    troffer_specs = [
        ("Lobby_1", 8.5, -5.2, 130.0), ("Lobby_2", 12.6, -5.2, 130.0), ("Lobby_Desk", 8.0, 1.2, 110.0),
        ("Dispatch_1", -4.2, -10.8, 115.0), ("Dispatch_2", -0.4, -10.8, 115.0),
        ("Dispatch_3", -4.2, -7.0, 115.0), ("Dispatch_4", -0.4, -7.0, 115.0),
        ("EOC_1", 10.1, 6.2, 130.0), ("EOC_2", 10.1, 11.2, 130.0),
        ("Admin_1", 10.5, 17.0, 120.0), ("Chief_1", 10.5, 22.4, 130.0),
        ("Detect_1", -2.2, 22.4, 155.0), ("Detect_2", -2.2, 26.8, 155.0), ("Detect_West", -5.0, 24.4, 150.0),
        ("Interrog_1", -3.9, 17.0, 115.0),
        ("Patrol_1", -11.6, 3.2, 170.0), ("Patrol_2", -11.6, 9.6, 170.0), ("Patrol_Lockers", -8.4, 6.0, 150.0),
        ("Vault_1", -3.2, 8.8, 125.0), ("Vault_2", 0.6, 8.8, 125.0),
        ("Break_1", -11.2, 18.5, 125.0), ("Break_2", -11.2, 25.0, 125.0),
        ("Train_1", 10.2, -14.2, 120.0),
        ("Restroom_1", 9.6, -21.2, 125.0), ("Restroom_2", 13.0, -21.2, 120.0),
        ("Corr_N", 3.7, 16.0, 155.0), ("Corr_M", 3.7, 4.0, 165.0),
        ("Corr_LobbyArch", 3.7, -2.5, 175.0), ("Corr_S", 3.7, -14.0, 155.0),
        ("Corr_SV", 0.2, -27.0, 115.0), ("Corr_W", -10.0, -2.5, 145.0),
        ("Stair_Top", -4.6, 1.0, 70.0),
        ("Prep_SW", -2.2, -19.5, 110.0),
    ]
    for tname, tu, tv, te in troffer_specs:
        add_troffer_and_light(b_ceil, col, root, fr, f"Light_{tname}", tu, tv, Z_F1_CEIL, energy=te)

    # Basement Mechanical Room ceiling troffers (strictly outside stairwell shaft -> ZERO mid-shaft hanging light!)
    for bname, bu, bv, be in [
        ("Base_Boilers", 1.8, 0.8, 220.0),
        ("Base_Servers", -0.2, -1.6, 220.0),
        ("Base_Mid", -1.4, 0.8, 160.0),
    ]:
        add_troffer_and_light(b_base, col, root, fr, f"Light_{bname}", bu, bv, Z_B1_CEIL,
                              sx=0.35, sy=1.10, energy=be)
    # Gentle invisible stairwell landing bounce light (no floating housing in shaft, zero whiteout!)
    add_area_light(col, root, fr, "Light_Base_StairLanding", -4.6, 2.25, -0.45, 0.80, 0.40, 65.0)
