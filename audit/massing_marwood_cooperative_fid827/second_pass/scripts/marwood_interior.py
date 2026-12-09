"""Complete walkable 1F + 2F cooperative house interior, furnishings, stair, and Cycles lights for Marwood."""
import bpy
from mathutils import Euler
from marwood_core import to_world
from marwood_windows import add_wall_with_openings
from marwood_furniture import (
    add_plush_sofa,
    add_dining_chair,
    add_study_desk,
    add_bed,
    add_dresser,
    add_bookcase,
    add_pool_table,
    add_framed_art,
)


def add_interior(mg):
    z1 = 0.90
    zc1 = 3.85
    z2 = 4.05
    pt = 0.14

    # =========================================================================
    # 1. 1F CEILING / 2F FLOOR STRUCTURAL SANDWICH (Z = 3.85..4.05, open stairwell cutout u=3.60..6.13, v=7.50..10.50!)
    # =========================================================================
    # Note: North Addition (v=20.65..29.65) already has its own ceiling/roof slab in marwood_roof.py!
    # Main Core south of stairwell (u=1.29..11.11, v=0.69..7.50)
    mg.add_box(1.29, 11.11, 0.69, 7.50, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 3: None})
    # Main Core west of stairwell (u=1.29..3.60, v=7.50..10.50)
    mg.add_box(1.29, 3.60, 7.50, 10.50, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 2: None, 3: None})
    # Main Core east of stairwell (u=6.13..11.11, v=7.50..10.50)
    mg.add_box(6.13, 11.11, 7.50, 10.50, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 2: None, 3: None})
    # Main Core north of stairwell (u=1.29..11.11, v=10.50..20.65 — flush to North addition slab, zero ceiling sliver!)
    mg.add_box(1.29, 11.11, 10.50, 20.65, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 2: None, 3: None})
    # Projecting Front Gable 2F floor (u=0.24..1.29, v=11.64..17.36)
    mg.add_box(0.24, 1.29, 11.64, 17.36, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 1: None})
    # Left Transition Bay ceiling (u=1.04..1.29, v=17.60..20.65)
    mg.add_box(1.04, 1.29, 17.60, 20.65, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 1: None, 3: None})
    # Rear NE Wing 2F floor (u=11.11..14.66, v=14.94..20.41)
    mg.add_box(11.11, 14.66, 14.94, 20.41, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 0: None})
    # Rear SE Wing ceiling (u=11.11..14.14, v=2.09..6.78)
    mg.add_box(11.11, 14.14, 2.09, 6.78, zc1, z2, "MRW_OakFloor", face_mats={4: "MRW_CeilingWhite", 0: None})

    # =========================================================================
    # 2. 1F INTERIOR PARTITIONS (Z = 0.90..3.85, zero overlap, generous cased doorways!)
    # =========================================================================
    # South Rec/Study vs Foyer/Mudroom (v = 7.26..7.40, u = 1.29..11.11)
    add_wall_with_openings(mg, "+v", 7.40, pt, 1.29, 11.11, z1, zc1, [
        (1.80, 3.40, z1, z1 + 2.35),
        (6.40, 7.60, z1, z1 + 2.30),
    ], "MRW_PlasterInt", "MRW_PlasterInt")
    # Spine wall (Living/Foyer vs Rear East Wing: u = 6.13..6.27, v = 7.40..20.51)
    add_wall_with_openings(mg, "+u", 6.27, pt, 7.40, 20.51, z1, zc1, [
        (8.40, 9.70, z1, z1 + 2.30),
        (12.20, 13.15, z1, z1 + 2.20),
        (18.00, 19.05, z1, z1 + 2.25),
    ], "MRW_PlasterInt", "MRW_PlasterInt")
    # Mudroom vs 1F Communal Bathroom (v = 10.53..10.67, u = 6.27..11.11)
    add_wall_with_openings(mg, "+v", 10.67, pt, 6.27, 11.11, z1, zc1, [], "MRW_TileWall", "MRW_PlasterInt")
    # 1F Communal Bathroom vs NE Bedroom 101 (v = 14.63..14.77, u = 6.27..11.11)
    add_wall_with_openings(mg, "+v", 14.77, pt, 6.27, 11.11, z1, zc1, [], "MRW_PlasterInt", "MRW_TileWall")
    # Study Alcove vs SE Bedroom 102 (u = 8.40..8.54, v = 0.69..7.26)
    add_wall_with_openings(mg, "+u", 8.54, pt, 0.69, 7.26, z1, zc1, [
        (5.40, 6.45, z1, z1 + 2.25),
    ], "MRW_PlasterInt", "MRW_PlasterInt")
    # Main Core vs North Flat-Roof Addition (v = 20.51..20.65, u = 1.04..13.06)
    add_wall_with_openings(mg, "+v", 20.65, pt, 1.04, 13.06, z1, zc1, [
        (2.20, 4.80, z1, z1 + 2.40),
        (8.00, 9.20, z1, z1 + 2.30),
    ], "MRW_PlasterInt", "MRW_PlasterInt")
    # Grand Dining Hall vs Commercial Co-op Kitchen (u = 7.43..7.57, v = 20.65..29.41)
    add_wall_with_openings(mg, "+u", 7.57, pt, 20.65, 29.41, z1, zc1, [
        (21.60, 23.10, z1, z1 + 2.30),
        (24.60, 27.00, z1 + 0.96, z1 + 2.15),
    ], "MRW_TileWall", "MRW_PlasterInt")

    # =========================================================================
    # 3. ENTRY FOYER & CLOSED-RISER SOLID-OAK STAIRCASE (u = 1.29..6.13, v = 7.40..11.40)
    # =========================================================================
    # Entry coat bench & shoe cubby tucked neatly against the front foyer wall right inside the front door!
    mg.add_box(1.31, 1.76, 7.65, 8.85, z1, z1 + 0.46, "MRW_OakFurn")
    mg.add_box(1.31, 1.37, 7.65, 8.85, z1 + 0.46, z1 + 1.65, "MRW_OakFurn")
    mg.add_box(1.31, 1.56, 7.65, 8.85, z1 + 1.65, z1 + 1.72, "MRW_DarkWood")
    for kv in (7.88, 8.25, 8.62):
        mg.add_cyl(1.39, kv, 0.014, z1 + 1.38, z1 + 1.44, "MRW_Brass", segs=6)
    # Potted indoor ficus plant by front door foyer corner
    mg.add_indoor_plant(1.62, 10.95, z1, h=0.95, seed=31)
    # Framed Marwood Crest Banner on foyer east spine wall (facing -u into foyer!)
    add_framed_art(mg, "-u", 6.13, 10.60, z1 + 1.68, 0.72, 0.90, "MRW_Tex_CrestBanner")

    # Closed-riser solid-oak staircase rising from u=3.60..6.08, v=7.55..8.55?
    # Better: rises cleanly northward (+v) from v=7.55 (bottom at Foyer) to v=10.45 (landing at 2F!) along u=4.45..5.65!
    # Check: 15 closed risers over 2.90 m run (0.193 m tread depth, 0.21 m rise -> reaches z2=4.05 cleanly!)
    n_steps = 15
    v_st0, v_st1 = 7.55, 10.45
    u_st0, u_st1 = 4.55, 5.75
    step_d = (v_st1 - v_st0) / n_steps
    step_h = (z2 - z1) / n_steps
    for i in range(n_steps):
        vs0 = v_st0 + i * step_d
        vs1 = vs0 + step_d
        zt = z1 + (i + 1) * step_h
        # Closed riser block down to floor (solid oak enclosed stair underside -> zero open gaps!)
        mg.add_box(u_st0, u_st1, vs0, vs1, z1, zt - 0.03, "MRW_PlasterInt")
        # Solid oak nosing tread
        mg.add_box(u_st0 - 0.02, u_st1 + 0.02, vs0 - 0.02, vs1, zt - 0.03, zt, "MRW_OakFloor")
    # Staircase solid-oak newel post, balusters & continuous sloped solid-oak handrail!
    mg.add_box(u_st0 - 0.11, u_st0 - 0.02, v_st0 - 0.08, v_st0 + 0.02, z1, z1 + 1.04, "MRW_DarkWood")
    for i in range(0, n_steps, 2):
        vb = v_st0 + (i + 0.5) * step_d
        zb = z1 + (i + 1) * step_h
        mg.add_box(u_st0 - 0.04, u_st0, vb - 0.016, vb + 0.016, zb, zb + 0.88, "MRW_OakFurn")
    # Continuous sloped solid-oak top handrail connecting bottom newel to top landing (zero overhang!)
    hr_v0, hr_z0 = v_st0, z1 + 1.00
    hr_v1, hr_z1 = v_st1, z2 + 0.90
    hr_u0, hr_u1 = u_st0 - 0.055, u_st0 + 0.015
    hr_h = 0.065
    # 4 longitudinal faces + 2 end caps of sloped handrail prism
    mg.add_quad((hr_u0, hr_v0, hr_z0 + hr_h), (hr_u1, hr_v0, hr_z0 + hr_h),
                (hr_u1, hr_v1, hr_z1 + hr_h), (hr_u0, hr_v1, hr_z1 + hr_h), "MRW_DarkWood")
    mg.add_quad((hr_u1, hr_v0, hr_z0), (hr_u0, hr_v0, hr_z0),
                (hr_u0, hr_v1, hr_z1), (hr_u1, hr_v1, hr_z1), "MRW_DarkWood")
    mg.add_quad((hr_u0, hr_v1, hr_z1), (hr_u0, hr_v0, hr_z0),
                (hr_u0, hr_v0, hr_z0 + hr_h), (hr_u0, hr_v1, hr_z1 + hr_h), "MRW_DarkWood")
    mg.add_quad((hr_u1, hr_v0, hr_z0), (hr_u1, hr_v1, hr_z1),
                (hr_u1, hr_v1, hr_z1 + hr_h), (hr_u1, hr_v0, hr_z0 + hr_h), "MRW_DarkWood")
    mg.add_quad((hr_u0, hr_v0, hr_z0), (hr_u1, hr_v0, hr_z0),
                (hr_u1, hr_v0, hr_z0 + hr_h), (hr_u0, hr_v0, hr_z0 + hr_h), "MRW_DarkWood")
    mg.add_quad((hr_u1, hr_v1, hr_z1), (hr_u0, hr_v1, hr_z1),
                (hr_u0, hr_v1, hr_z1 + hr_h), (hr_u1, hr_v1, hr_z1 + hr_h), "MRW_DarkWood")

    # =========================================================================
    # 4. FORMAL TUDOR LIVING ROOM (u = 0.24..6.13, v = 11.64..17.60 — behind 4-unit Front Gable Window!)
    # =========================================================================
    # Textured running-bond brick fireplace hearth & chimney breast on spine wall (u = 5.45..6.13, v = 13.70..15.50!)
    mg.add_box(5.12, 6.13, 13.45, 15.75, z1, z1 + 0.14, "MRW_Limestone")  # raised stone hearth
    mg.add_box(5.45, 6.13, 13.70, 14.18, z1 + 0.14, zc1, "MRW_HearthBrick")  # south brick jamb
    mg.add_box(5.45, 6.13, 15.02, 15.50, z1 + 0.14, zc1, "MRW_HearthBrick")  # north brick jamb
    mg.add_box(5.45, 6.13, 14.18, 15.02, z1 + 1.05, zc1, "MRW_HearthBrick")  # upper brick breast
    mg.add_box(5.96, 6.13, 14.18, 15.02, z1 + 0.14, z1 + 1.05, "MRW_BlackMatte")  # firebox back
    # Glowing hearth logs + open wrought-iron fireplace screen frame & bars (warm fire shines cleanly through!)
    mg.add_box(5.64, 5.88, 14.34, 14.86, z1 + 0.15, z1 + 0.24, "MRW_FireGlow")
    mg.add_cyl(5.76, 14.48, 0.055, z1 + 0.22, z1 + 0.34, "MRW_Bark", segs=8)
    mg.add_cyl(5.76, 14.72, 0.055, z1 + 0.22, z1 + 0.36, "MRW_Bark", segs=8)
    # Open wrought-iron spark screen frame + slender vertical bars
    mg.add_box(5.40, 5.44, 14.16, 15.04, z1 + 0.14, z1 + 0.18, "MRW_DarkMetal")
    mg.add_box(5.40, 5.44, 14.16, 15.04, z1 + 0.90, z1 + 0.94, "MRW_DarkMetal")
    for kb in range(8):
        vb = 14.18 + kb * (0.84 / 7.0)
        mg.add_box(5.41, 5.43, vb - 0.008, vb + 0.008, z1 + 0.18, z1 + 0.90, "MRW_DarkMetal")
    # Heavy solid-oak mantel shelf + brass clock + 2 intramural Purdue trophies!
    mg.add_box(5.24, 5.45, 13.60, 15.60, z1 + 1.28, z1 + 1.38, "MRW_DarkWood")
    mg.add_box(5.28, 5.42, 14.48, 14.72, z1 + 1.38, z1 + 1.62, "MRW_Brass")  # mantel clock
    for vt in (13.85, 15.35):
        mg.add_lathe(5.35, vt, [(z1 + 1.38, 0.06), (z1 + 1.44, 0.025), (z1 + 1.64, 0.075), (z1 + 1.68, 0.055)], "MRW_Brass", segs=10)
    # Framed Purdue Bell Tower Print above fireplace mantel (facing -u!)
    add_framed_art(mg, "-u", 5.45, 14.60, z1 + 2.18, 1.15, 0.82, "MRW_Tex_PurdueArt")

    # Woven Craftsman/Tudor Area Rug (Z = z1 + 0.004..z1 + 0.012)
    mg.add_box(1.50, 4.65, 12.60, 16.50, z1 + 0.002, z1 + 0.012, "MRW_Tex_Rug")
    # Plush closed-back leather sofas & oak coffee table around fireplace!
    add_plush_sofa(mg, 2.15, 14.60, z1 + 0.012, facing="+u", length=2.15, mat="MRW_SofaLeather")
    add_plush_sofa(mg, 3.55, 16.45, z1 + 0.012, facing="-v", length=1.95, mat="MRW_SofaLeather")
    add_plush_sofa(mg, 3.55, 12.65, z1 + 0.012, facing="+v", length=1.02, mat="MRW_SofaFabric")  # club armchair
    # Solid oak coffee table + magazines & coasters
    mg.add_box(3.10, 3.85, 14.00, 15.20, z1 + 0.42, z1 + 0.46, "MRW_OakFurn")
    for du in (3.16, 3.79):
        for dv in (14.06, 15.14):
            mg.add_box(du - 0.03, du + 0.03, dv - 0.03, dv + 0.03, z1 + 0.012, z1 + 0.42, "MRW_DarkWood")
    mg.add_box(3.32, 3.58, 14.25, 14.52, z1 + 0.46, z1 + 0.485, "MRW_BookGold")
    mg.add_box(3.36, 3.60, 14.70, 14.94, z1 + 0.46, z1 + 0.485, "MRW_BookBlue")
    # Open oak bookcase on north spine wall + indoor plant by front window!
    add_bookcase(mg, 5.92, 16.90, z1, facing="-u", width=1.20)
    mg.add_indoor_plant(0.68, 16.85, z1, h=0.98, seed=32)

    # =========================================================================
    # 5. SOUTH BROTHERHOOD REC & ACADEMIC STUDY LOUNGE (u = 1.29..8.40, v = 0.69..7.26)
    # =========================================================================
    # Regulation green-felt billiards/pool table in west Rec Zone!
    add_pool_table(mg, 3.55, 3.15, z1)
    # Lounge sofa facing Wall-Mounted Smart TV on north partition (v = 7.26)!
    add_plush_sofa(mg, 5.10, 5.20, z1, facing="+v", length=2.05, mat="MRW_SofaFabric")
    # Articulated oak media console with 3 cabinet doors, brass pulls & TV (`PURDUE 84 - IU 68`) against v = 7.26!
    mg.add_box(4.30, 5.90, 6.82, 7.24, z1 + 0.06, z1 + 0.54, "MRW_OakFurn")
    mg.add_box(4.26, 5.94, 6.80, 7.25, z1 + 0.54, z1 + 0.58, "MRW_DarkWood")
    for um in (4.38, 5.82):
        mg.add_box(um - 0.03, um + 0.03, 6.86, 7.20, z1, z1 + 0.06, "MRW_DarkWood")
    for uc_d in (4.58, 5.10, 5.62):
        mg.add_box(uc_d - 0.22, uc_d + 0.22, 6.80, 6.82, z1 + 0.11, z1 + 0.49, "MRW_DarkWood")
        mg.add_box(uc_d - 0.05, uc_d + 0.05, 6.785, 6.80, z1 + 0.38, z1 + 0.41, "MRW_Brass")
    add_framed_art(mg, "-v", 7.26, 5.10, z1 + 1.48, 1.48, 0.84, "MRW_Tex_TV", frame_mat="MRW_BlackMatte")
    # Academic Study Alcove (east half u = 6.30..8.40, v = 0.69..6.80): 2 CAD student desks + Purdue Engineering Whiteboard!
    add_study_desk(mg, 8.04, 2.15, z1, facing="-u", with_cad=True)
    add_study_desk(mg, 8.04, 4.10, z1, facing="-u", with_cad=True)
    add_framed_art(mg, "-u", 8.40, 3.15, z1 + 1.72, 1.65, 0.96, "MRW_Tex_Whiteboard", frame_mat="MRW_Stainless")
    add_bookcase(mg, 1.50, 5.75, z1, facing="+u", width=1.15)
    mg.add_indoor_plant(1.68, 1.15, z1, h=0.92, seed=33)

    # =========================================================================
    # 6. GRAND CO-OP DINING HALL (u = 0.79..7.43, v = 20.65..29.41 — North Addition West!)
    # =========================================================================
    # Two long solid-oak communal brotherhood tables (seating 16 brothers!) with refined 4 legs, runners, plates & pitchers!
    for u_tbl in (2.65, 5.25):
        mg.add_box(u_tbl - 0.52, u_tbl + 0.52, 23.00, 27.20, z1 + 0.74, z1 + 0.79, "MRW_OakFurn")
        mg.add_box(u_tbl - 0.44, u_tbl + 0.44, 23.12, 27.08, z1 + 0.64, z1 + 0.74, "MRW_DarkWood")  # apron
        for du in (-0.42, 0.42):
            for dv in (23.16, 25.10, 27.04):
                mg.add_box(u_tbl + du - 0.04, u_tbl + du + 0.04, dv - 0.04, dv + 0.04, z1, z1 + 0.64, "MRW_DarkWood")
        # Burgundy woven runner + smooth 16-seg ceramic dinner plates + stainless water pitchers
        mg.add_box(u_tbl - 0.18, u_tbl + 0.18, 23.10, 27.10, z1 + 0.79, z1 + 0.80, "MRW_RunnerRed")
        for vp in (23.60, 24.60, 25.60, 26.60):
            mg.add_cyl(u_tbl - 0.34, vp, 0.125, z1 + 0.79, z1 + 0.81, "MRW_Porcelain", segs=16)
            mg.add_cyl(u_tbl + 0.34, vp, 0.125, z1 + 0.79, z1 + 0.81, "MRW_Porcelain", segs=16)
            add_dining_chair(mg, u_tbl - 0.78, vp, z1, facing="+u")
            add_dining_chair(mg, u_tbl + 0.78, vp, z1, facing="-u")
        mg.add_lathe(u_tbl, 24.15, [(z1 + 0.80, 0.065), (z1 + 0.96, 0.075), (z1 + 1.04, 0.055)], "MRW_Stainless", segs=12)
        mg.add_lathe(u_tbl, 26.10, [(z1 + 0.80, 0.065), (z1 + 0.96, 0.075), (z1 + 1.04, 0.055)], "MRW_Stainless", segs=12)
    # Quartz serving pass-through counter ledge & oak casing framing Dining-Kitchen window (v=24.60..27.00, 0 SAT!)
    mg.add_box(7.30, 7.70, 24.60, 27.00, z1 + 0.96, z1 + 1.01, "MRW_Quartz")
    mg.add_box(7.43, 7.57, 24.60, 24.66, z1 + 1.01, z1 + 2.15, "MRW_OakFurn")
    mg.add_box(7.43, 7.57, 26.94, 27.00, z1 + 1.01, z1 + 2.15, "MRW_OakFurn")
    mg.add_box(7.43, 7.57, 24.66, 26.94, z1 + 2.10, z1 + 2.15, "MRW_OakFurn")
    # Articulated oak buffet credenza along north dining wall (v = 28.88..29.39, u = 4.60..6.90)
    mg.add_box(4.60, 6.90, 28.88, 29.39, z1 + 0.08, z1 + 0.86, "MRW_OakFurn")
    mg.add_box(4.56, 6.94, 28.85, 29.40, z1 + 0.86, z1 + 0.90, "MRW_DarkWood")
    for ku in (4.95, 5.50, 6.05, 6.60):
        mg.add_box(ku - 0.24, ku + 0.24, 28.86, 28.88, z1 + 0.14, z1 + 0.80, "MRW_DarkWood")
        mg.add_box(ku - 0.04, ku + 0.04, 28.84, 28.86, z1 + 0.64, z1 + 0.68, "MRW_Brass")
    # Framed Marwood House Composite Board (facing -v on north dining wall!) & Brotherhood Crest Banner (facing +u on west wall!)
    add_framed_art(mg, "-v", 29.41, 5.75, z1 + 1.72, 1.56, 1.04, "MRW_Tex_Composite")
    add_framed_art(mg, "+u", 0.79, 27.30, z1 + 1.68, 0.92, 1.15, "MRW_Tex_CrestBanner")

    # =========================================================================
    # 7. COMMERCIAL CO-OP KITCHEN & PANTRY (u = 7.57..13.06, v = 20.65..29.41 — North Addition East!)
    # =========================================================================
    # North counter run west of range (u = 8.55..10.45, v = 28.65..29.39) with recessed toe-kick & oak cabinet doors!
    mg.add_box(8.55, 10.45, 28.72, 29.39, z1, z1 + 0.10, "MRW_DarkWood")
    mg.add_box(8.55, 10.45, 28.65, 29.39, z1 + 0.10, z1 + 0.86, "MRW_OakFurn")
    mg.add_box(8.55, 10.45, 28.63, 29.40, z1 + 0.86, z1 + 0.91, "MRW_Quartz")
    for ku in (8.90, 9.50, 10.10):
        mg.add_box(ku - 0.26, ku + 0.26, 28.63, 28.65, z1 + 0.14, z1 + 0.80, "MRW_DarkWood")
        mg.add_box(ku - 0.05, ku + 0.05, 28.615, 28.63, z1 + 0.66, z1 + 0.70, "MRW_Brass")

    # Commercial 6-burner stainless range + overhead stainless exhaust hood on SOLID NORTH WALL (u=10.50..12.25, 0 window clash!)
    mg.add_box(10.50, 12.25, 28.56, 29.39, z1, z1 + 0.90, "MRW_Stainless")
    mg.add_box(10.60, 12.15, 28.54, 28.56, z1 + 0.14, z1 + 0.68, "MRW_DarkMetal")  # oven doors
    mg.add_box(10.75, 12.00, 28.51, 28.54, z1 + 0.60, z1 + 0.63, "MRW_Chrome")  # oven pull bar
    for ur in (10.80, 11.38, 11.95):
        mg.add_cyl(ur, 28.80, 0.10, z1 + 0.90, z1 + 0.93, "MRW_BlackMatte", segs=10)
        mg.add_cyl(ur, 29.15, 0.10, z1 + 0.90, z1 + 0.93, "MRW_BlackMatte", segs=10)
    mg.add_box(10.42, 12.33, 28.48, 29.40, z1 + 1.95, z1 + 2.38, "MRW_Stainless")  # matching exhaust hood
    mg.add_box(11.02, 11.72, 28.82, 29.35, z1 + 2.38, zc1, "MRW_Stainless")  # vertical exhaust duct
    mg.add_box(10.55, 12.20, 29.35, 29.40, z1 + 1.48, z1 + 1.52, "MRW_Chrome")  # backsplash utensil rail

    # East sink counter run (u = 12.35..13.04, v = 26.00..29.39 — 100% intact closed front face + doors + toe-kick!)
    mg.add_box(12.42, 13.04, 26.00, 29.39, z1, z1 + 0.10, "MRW_DarkWood")
    mg.add_box(12.35, 13.04, 26.00, 29.39, z1 + 0.10, z1 + 0.86, "MRW_OakFurn")
    mg.add_box(12.33, 13.04, 26.00, 29.40, z1 + 0.86, z1 + 0.91, "MRW_Quartz")
    for kv in (26.42, 27.12, 27.82, 28.52):
        mg.add_box(12.33, 12.35, kv - 0.30, kv + 0.30, z1 + 0.14, z1 + 0.80, "MRW_DarkWood")
        mg.add_box(12.315, 12.33, kv - 0.05, kv + 0.05, z1 + 0.66, z1 + 0.70, "MRW_Brass")
    mg.add_box(12.46, 12.92, 26.40, 27.40, z1 + 0.91, z1 + 0.93, "MRW_Stainless")  # double sink rim
    mg.add_cyl(12.92, 26.90, 0.022, z1 + 0.93, z1 + 1.24, "MRW_Chrome", segs=8)
    mg.add_box(12.74, 12.92, 26.88, 26.92, z1 + 1.22, z1 + 1.26, "MRW_Chrome")

    # Twin-door commercial stainless refrigerator against west kitchen wall (u = 7.59..8.45, v = 27.35..28.62)
    mg.add_box(7.59, 8.45, 27.35, 28.62, z1, z1 + 2.10, "MRW_Stainless")
    mg.add_box(8.45, 8.49, 27.93, 27.97, z1 + 0.95, z1 + 1.65, "MRW_Chrome")
    mg.add_box(8.45, 8.49, 28.03, 28.07, z1 + 0.95, z1 + 1.65, "MRW_Chrome")
    # Central stainless commercial prep island with recessed toe-kick, articulated panels, crock & bowls!
    mg.add_box(9.68, 10.62, 23.80, 26.60, z1, z1 + 0.10, "MRW_DarkWood")
    mg.add_box(9.62, 10.68, 23.72, 26.68, z1 + 0.10, z1 + 0.86, "MRW_OakFurn")
    for kv in (24.25, 25.20, 26.15):
        mg.add_box(9.60, 9.62, kv - 0.36, kv + 0.36, z1 + 0.14, z1 + 0.80, "MRW_DarkWood")
        mg.add_box(10.68, 10.70, kv - 0.36, kv + 0.36, z1 + 0.14, z1 + 0.80, "MRW_DarkWood")
        mg.add_box(9.585, 9.60, kv - 0.05, kv + 0.05, z1 + 0.66, z1 + 0.70, "MRW_Brass")
        mg.add_box(10.70, 10.715, kv - 0.05, kv + 0.05, z1 + 0.66, z1 + 0.70, "MRW_Brass")
    mg.add_box(9.55, 10.75, 23.64, 26.76, z1 + 0.86, z1 + 0.92, "MRW_Stainless")
    mg.add_cyl(10.15, 24.35, 0.085, z1 + 0.92, z1 + 1.12, "MRW_Porcelain", segs=12)
    mg.add_lathe(10.15, 25.55, [(z1 + 0.92, 0.09), (z1 + 1.04, 0.16), (z1 + 1.07, 0.165)], "MRW_Stainless", segs=12)
    # Weekly Marwood Kitchen & House Duty Roster on East wall strictly clear of window & door + South wall!
    add_framed_art(mg, "-u", 13.06, 24.03, z1 + 1.72, 0.56, 0.44, "MRW_Tex_DutyRoster", frame_mat="MRW_Stainless")
    add_framed_art(mg, "+v", 20.65, 10.90, z1 + 1.65, 1.15, 0.88, "MRW_Tex_DutyRoster", frame_mat="MRW_Stainless")

    # =========================================================================
    # 8. 1F COMMUNAL MEN'S BATHROOM (u = 6.27..11.11, v = 10.67..14.63) & MUDROOM/LAUNDRY (v = 7.40..10.53)
    # =========================================================================
    # Seamless 3-sink quartz vanity along south bathroom wall with recessed toe-kick & articulated oak doors!
    mg.add_box(7.24, 10.36, 10.68, 11.18, z1, z1 + 0.10, "MRW_DarkWood")  # toe-kick
    mg.add_box(7.20, 10.40, 10.68, 11.24, z1 + 0.10, z1 + 0.82, "MRW_OakFurn")
    for us_d in (7.52, 8.05, 8.58, 9.11, 9.64, 10.12):
        mg.add_box(us_d - 0.22, us_d + 0.22, 11.24, 11.26, z1 + 0.15, z1 + 0.77, "MRW_DarkWood")
        mg.add_box(us_d - 0.04, us_d + 0.04, 11.26, 11.275, z1 + 0.64, z1 + 0.68, "MRW_Chrome")
    mg.add_box(7.18, 10.42, 10.67, 11.28, z1 + 0.82, z1 + 0.87, "MRW_Quartz")
    for us in (7.75, 8.80, 9.85):
        mg.add_cyl(us, 10.98, 0.18, z1 + 0.87, z1 + 0.89, "MRW_Porcelain", segs=14)
        mg.add_cyl(us, 10.78, 0.018, z1 + 0.87, z1 + 1.04, "MRW_Chrome", segs=8)
        mg.add_box(us - 0.018, us + 0.018, 10.78, 10.92, z1 + 1.02, z1 + 1.05, "MRW_Chrome")
        mg.add_cyl(us + 0.24, 10.80, 0.035, z1 + 0.87, z1 + 0.99, "MRW_Stainless", segs=8)
        mg.add_box(us - 0.36, us + 0.36, 10.67, 10.70, z1 + 1.16, z1 + 2.02, "MRW_DarkWood")
        mg.add_box(us - 0.32, us + 0.32, 10.70, 10.71, z1 + 1.20, z1 + 1.98, "MRW_Mirror")
    # Wall paper-towel dispenser & stainless waste bin
    mg.add_box(6.50, 6.90, 10.67, 10.86, z1 + 1.25, z1 + 1.62, "MRW_Stainless")
    mg.add_box(6.52, 6.88, 10.72, 11.02, z1, z1 + 0.62, "MRW_Stainless")
    # 2 privacy toilet stalls (with open fronts clearly showing porcelain toilets & chrome grab bars!) + walk-in shower
    for up in (7.50, 8.80, 10.10):
        mg.add_box(up, up + 0.05, 13.45, 14.62, z1 + 0.22, z1 + 1.92, "MRW_Limestone")
        mg.add_cyl(up + 0.025, 13.48, 0.022, z1, z1 + 0.22, "MRW_Chrome", segs=6)  # grounded pilaster foot
    for ut in (8.15, 9.45):
        mg.add_box(ut - 0.20, ut + 0.20, 14.35, 14.61, z1 + 0.38, z1 + 0.82, "MRW_Porcelain")
        mg.add_cyl(ut, 14.12, 0.19, z1, z1 + 0.42, "MRW_Porcelain", segs=12)
        mg.add_box(ut - 0.38, ut + 0.38, 14.56, 14.61, z1 + 0.90, z1 + 0.94, "MRW_Chrome")  # ADA rear grab bar
    # Walk-in shower pan + chrome showerhead (u = 10.15..11.10, v = 13.40..14.62)
    mg.add_box(10.15, 11.10, 13.40, 14.62, z1, z1 + 0.08, "MRW_Quartz")
    mg.add_cyl(10.62, 14.48, 0.055, z1 + 2.05, z1 + 2.12, "MRW_Chrome", segs=8)

    # Mudroom & Stacked Laundry alcove (u = 6.27..11.11, v = 7.40..10.53)
    for ul in (8.05, 8.85):
        mg.add_box(ul, ul + 0.72, 9.75, 10.50, z1, z1 + 0.92, "MRW_Porcelain")
        mg.add_cyl(ul + 0.36, 9.74, 0.22, z1 + 0.26, z1 + 0.70, "MRW_DarkMetal", segs=10)
    mg.add_box(9.62, 10.85, 9.85, 10.50, z1, z1 + 0.88, "MRW_OakFurn")  # folding bench/counter

    # =========================================================================
    # 9. 1F BROTHERHOOD BEDROOMS 101 (NE Wing) & 102 (SE Wing)
    # =========================================================================
    # Bedroom 101 (u = 7.80..14.66, v = 14.94..20.41): rug cleanly centered clear of bed posts!
    mg.add_box(9.60, 12.20, 16.50, 18.80, z1 + 0.002, z1 + 0.012, "MRW_Tex_Rug")
    add_bed(mg, 13.55, 19.65, z1, head_dir="+u", duvet="MRW_BeddingNavy", bunk=True)
    add_bed(mg, 13.55, 15.65, z1, head_dir="+u", duvet="MRW_BeddingBurgundy", bunk=False)
    add_study_desk(mg, 10.20, 19.95, z1, facing="-v", with_cad=True)
    add_dresser(mg, 8.35, 15.25, z1, facing="+v")
    add_framed_art(mg, "+v", 14.77, 10.60, z1 + 1.65, 0.96, 0.70, "MRW_Tex_PurdueArt")

    # Bedroom 102 (u = 8.54..14.14, v = 2.09..6.78): rug cleanly centered clear of bed posts!
    mg.add_box(10.40, 12.10, 3.80, 5.45, z1 + 0.002, z1 + 0.012, "MRW_Tex_Rug")
    add_bed(mg, 13.00, 2.80, z1, head_dir="+u", duvet="MRW_BeddingForest", bunk=True)
    add_bed(mg, 9.75, 2.80, z1, head_dir="-v", duvet="MRW_BeddingNavy", bunk=False)
    add_study_desk(mg, 13.70, 5.55, z1, facing="-u", with_cad=True)
    add_dresser(mg, 8.85, 4.10, z1, facing="+u")
    add_framed_art(mg, "+u", 8.54, 4.10, z1 + 1.72, 0.78, 0.98, "MRW_Tex_DormPoster")

    # =========================================================================
    # 10. 2F ATTIC BROTHERHOOD SUITES (Z = 4.05, strictly under watertight vaulted roof slopes!)
    # =========================================================================
    # Safe oak stairwell balustrade around open stairwell cutout (u = 3.60..6.13, v = 7.50..10.50)
    mg.add_box(3.54, 3.64, 7.46, 10.54, z2, z2 + 0.95, "MRW_OakFurn")  # west stair guard wall
    mg.add_box(3.64, 6.13, 7.44, 7.54, z2, z2 + 0.95, "MRW_OakFurn")  # south stair guard rail
    mg.add_box(6.09, 6.17, 7.54, 10.54, z2, z2 + 0.95, "MRW_OakFurn")  # east stair guard wall

    # Low knee-wall partitions along main attic spine (u = 3.25..3.39 and u = 9.01..9.15, Z = 4.05..5.45 < roof 5.60!)
    # Wait: keep open into Front Gable Suite 201 (v = 11.8..17.2) and Rear NE Suite 202 (v = 15.0..20.2)!
    mg.add_box(3.25, 3.39, 4.50, 11.80, z2, 5.45, "MRW_PlasterInt")
    mg.add_box(9.01, 9.15, 4.50, 15.00, z2, 5.45, "MRW_PlasterInt")
    # Partition separating 2F Front Gable Suite 201 from Upper Hallway (trimmed strictly under roof slope -> 0 poke-through!)
    add_wall_with_openings(mg, "+u", 4.84, pt, 13.00, 16.00, z2, 5.58, [
        (13.90, 15.05, z2, z2 + 1.45),
    ], "MRW_PlasterInt", "MRW_PlasterInt")
    # Partition separating 2F Rear NE Gable Suite 202 from Hallway (trimmed strictly under roof slope -> 0 poke-through!)
    add_wall_with_openings(mg, "+u", 7.84, pt, 16.15, 19.25, z2, 5.32, [
        (17.10, 18.25, z2, z2 + 1.20),
    ], "MRW_PlasterInt", "MRW_PlasterInt")

    # 2F Front Gable Suite 201: twin beds oriented along u neatly inside high vaulted ridge (80cm headroom -> 0 roof poke!)
    mg.add_box(1.90, 3.80, 14.10, 14.90, z2 + 0.002, z2 + 0.012, "MRW_Tex_Rug")
    add_study_desk(mg, 0.72, 14.50, z2, facing="+u", with_cad=True)  # desk right under 2F front attic window!
    add_bed(mg, 2.95, 13.45, z2, head_dir="+u", duvet="MRW_BeddingNavy", bunk=False)
    add_bed(mg, 2.95, 15.55, z2, head_dir="+u", duvet="MRW_BeddingBurgundy", bunk=False)
    add_dresser(mg, 4.35, 15.65, z2, facing="-u")
    add_framed_art(mg, "-u", 4.70, 13.45, z2 + 0.92, 0.62, 0.78, "MRW_Tex_DormPoster")

    # 2F Rear NE Gable Suite 202 (two twin beds strictly under tall center ridge -> ZERO roof poke-through!)
    mg.add_box(9.40, 12.20, 17.30, 18.10, z2 + 0.002, z2 + 0.012, "MRW_Tex_Rug")
    add_bed(mg, 11.10, 16.55, z2, head_dir="-u", duvet="MRW_BeddingForest", bunk=False)
    add_bed(mg, 11.10, 18.85, z2, head_dir="-u", duvet="MRW_BeddingNavy", bunk=False)
    add_study_desk(mg, 14.15, 17.70, z2, facing="-u", with_cad=True)
    add_dresser(mg, 9.10, 18.75, z2, facing="+u")

    # 2F South Attic Dorm & Quiet Study 203 (u = 3.39..9.01, v = 4.6..7.4 — under sealed south hipped roof!)
    add_bed(mg, 4.65, 5.75, z2, head_dir="-u", duvet="MRW_BeddingNavy", bunk=False)
    add_bed(mg, 7.75, 5.75, z2, head_dir="+u", duvet="MRW_BeddingBurgundy", bunk=False)
    add_dresser(mg, 6.20, 4.95, z2, facing="+v")

    # 2F Upper Washroom (u = 7.40..9.01, v = 10.6..14.0)
    mg.add_box(7.40, 8.95, 10.65, 11.20, z2, z2 + 0.84, "MRW_OakFurn")
    mg.add_box(7.38, 8.97, 10.64, 11.22, z2 + 0.84, z2 + 0.89, "MRW_Quartz")
    mg.add_cyl(8.18, 10.94, 0.17, z2 + 0.89, z2 + 0.91, "MRW_Porcelain", segs=10)
    mg.add_box(8.10, 8.50, 13.60, 13.90, z2 + 0.38, z2 + 0.82, "MRW_Porcelain")
    mg.add_cyl(8.30, 13.38, 0.18, z2, z2 + 0.42, "MRW_Porcelain", segs=10)


def add_interior_lights(collection, parent_obj):
    """Add invisible native Cycles AREA lights strictly inside sealed room ceilings (zero exterior light-bleed!)."""
    # (name, u, v, z, sx, sy, energy, warm_rgb)
    lights = [
        ("MRW_Light_Foyer",      3.40,  9.50, 3.68, 1.6, 1.6,  95.0, (1.00, 0.93, 0.82)),
        ("MRW_Light_Living",     3.20, 14.50, 3.68, 2.4, 2.6, 160.0, (1.00, 0.92, 0.80)),
        ("MRW_Light_RecPool",    3.80,  3.80, 3.68, 2.4, 2.4, 155.0, (1.00, 0.94, 0.84)),
        ("MRW_Light_Study",      7.40,  3.60, 3.68, 1.4, 2.4, 115.0, (1.00, 0.96, 0.89)),
        ("MRW_Light_Dining",     4.00, 25.00, 3.68, 3.2, 4.2, 230.0, (1.00, 0.93, 0.82)),
        ("MRW_Light_Kitchen",   10.20, 25.00, 3.68, 2.8, 4.2, 240.0, (1.00, 0.97, 0.92)),
        ("MRW_Light_Bath1F",     8.70, 12.60, 3.68, 2.2, 1.8, 135.0, (1.00, 0.97, 0.94)),
        ("MRW_Light_Mudroom",    8.70,  8.95, 3.68, 1.8, 1.4,  80.0, (1.00, 0.95, 0.88)),
        ("MRW_Light_Bed101",    11.40, 17.60, 3.68, 2.6, 2.4, 135.0, (1.00, 0.93, 0.82)),
        ("MRW_Light_Bed102",    11.40,  4.40, 3.68, 2.4, 2.2, 125.0, (1.00, 0.93, 0.82)),
        # 2F lights strictly inside vaulted roof envelope (Z = 5.85..6.10, well below roof underside!)
        ("MRW_Light_2F_Hall",    6.20, 11.80, 6.10, 1.6, 2.4, 110.0, (1.00, 0.94, 0.84)),
        ("MRW_Light_2F_Front",   2.60, 14.50, 5.85, 1.6, 1.6, 110.0, (1.00, 0.93, 0.82)),
        ("MRW_Light_2F_RearNE", 11.20, 17.70, 5.75, 1.8, 1.6, 110.0, (1.00, 0.93, 0.82)),
        ("MRW_Light_2F_South",   6.20,  6.00, 5.75, 1.8, 1.4,  95.0, (1.00, 0.93, 0.82)),
    ]
    for name, u, v, z, sx, sy, energy, col in lights:
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        obj = bpy.data.objects.new(name=name, object_data=ld)
        obj.location = to_world(u, v, z)
        obj.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        # Strictly invisible to camera, glossy, and transmission rays (zero white ceiling rectangles!)
        obj.visible_camera = False
        obj.visible_glossy = False
        obj.visible_transmission = False
        collection.objects.link(obj)
        obj.parent = parent_obj
