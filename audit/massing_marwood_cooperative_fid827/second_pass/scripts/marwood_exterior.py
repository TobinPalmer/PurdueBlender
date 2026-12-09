"""Complete exterior walls, foundations, Tudor front facade, terrace, porches, and site grounding for Marwood."""
import math
from marwood_windows import (
    add_tudor_window,
    add_wall_with_openings,
    add_turned_baluster,
    add_scrolled_corbel,
    add_bike_rack_and_bikes,
)
from marwood_roof import add_roof_and_gables


def add_exterior(mg):
    wt = 0.24
    z_f1 = 0.90
    z_wall_top = 3.98

    # =========================================================================
    # 1. NON-OVERLAPPING 1F FOUNDATION & FLOOR SLABS (Z = 0.00..0.90, shared faces culled -> 0 SAT!)
    # =========================================================================
    # North Flat-Roof Addition slab: Dining Hall west (oak) + Commercial Kitchen east (tile)
    mg.add_box(0.55, 7.50, 20.65, 29.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 1: None, 2: None})
    mg.add_box(7.50, 13.30, 20.65, 29.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_TileFloor", 0: None, 2: None})
    # Main Tudor Core slab (split cleanly around bathroom tile zone vs oak hardwood!)
    # West main core (u=1.05..6.20, v=0.45..20.65): oak floor
    mg.add_box(1.05, 6.20, 0.45, 20.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 1: None, 3: None})
    # East main core south (u=6.20..11.35, v=0.45..10.60): oak floor
    mg.add_box(6.20, 11.35, 0.45, 10.60, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 0: None, 3: None})
    # East main core bathroom zone (u=6.20..11.35, v=10.60..14.70): ceramic tile floor!
    mg.add_box(6.20, 11.35, 10.60, 14.70, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_TileFloor", 0: None, 2: None, 3: None})
    # East main core north (u=6.20..11.35, v=14.70..20.65): oak floor
    mg.add_box(6.20, 11.35, 14.70, 20.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 0: None, 2: None, 3: None})
    # Projecting Front Gable slab (u=0.00..1.05, v=11.40..17.60)
    mg.add_box(0.00, 1.05, 11.40, 17.60, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 1: None})
    # Left Transition Bay slab (u=0.80..1.05, v=17.60..20.65)
    mg.add_box(0.80, 1.05, 17.60, 20.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 1: None, 2: None, 3: None})
    # Rear NE Projecting Wing slab (u=11.35..14.90, v=14.70..20.65)
    mg.add_box(11.35, 14.90, 14.70, 20.65, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 0: None})
    # Rear SE Projecting Wing slab (u=11.35..14.38, v=1.85..7.02)
    mg.add_box(11.35, 14.38, 1.85, 7.02, 0.00, z_f1, "MRW_DarkBrick",
               face_mats={5: "MRW_OakFloor", 0: None})

    # =========================================================================
    # 2. EXTERIOR WALLS (Z = 0.90..3.98, clean non-overlapping corners & openings!)
    # =========================================================================
    # --- A. FRONT WNW ELEVATION ---
    # 1) Right Bay + Covered Entry wall at u = 1.05..1.29, v = 0.45..11.40
    # Openings: right paired window (2.6..4.4, 1.40..2.85), arched front door (9.05..10.15, 0.90..3.05), sidelight (10.65..10.95, 1.80..2.90)
    add_wall_with_openings(mg, "-u", 1.05, wt, 0.45, 11.40, z_f1, z_wall_top, [
        (2.60, 4.40, 1.40, 2.85),
        (9.05, 10.15, z_f1, 3.05),
        (10.52, 10.82, 1.80, 2.90),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-u", 1.05, 2.60, 4.40, 1.40, 2.85, wt, n_sashes=2, panes_v=4, quoins=True)
    add_tudor_window(mg, "-u", 1.05, 10.52, 10.82, 1.80, 2.90, wt, n_sashes=1, panes_v=3, quoins=True)
    _add_front_arched_door(mg, 1.05, wt, 9.05, 10.15, z_f1, 3.05)

    # Half-timbered 6-panel frieze on right bay (v = 0.45..7.78, Z = 3.08..3.98, proud -0.026..0.0!)
    _add_tudor_frieze(mg, "-u", 1.05, 0.45, 7.78, 3.08, 3.98, n_panels=6)
    # Twin security spotlights under right bay timber beam (matching official_house_front_photo.jpg!)
    mg.add_box(0.98, 1.05, 5.45, 5.65, 2.98, 3.08, "MRW_Limestone")
    mg.add_cyl(0.96, 5.48, 0.032, 2.96, 3.05, "MRW_Limestone", segs=8)
    mg.add_cyl(0.96, 5.62, 0.032, 2.96, 3.05, "MRW_Limestone", segs=8)
    # Historic black/gold front plaque + keyless entry keypad right of front door (plaque face directly on box -> 0 SAT!)
    mg.add_box(1.02, 1.05, 8.05, 8.50, 2.02, 2.38, "MRW_DarkMetal", face_mats={0: "MRW_Tex_FrontPlaque"})
    mg.add_box(1.02, 1.05, 8.66, 8.75, 1.98, 2.12, "MRW_BlackMatte")

    # 2) Projecting Steep Front Gable Wing: front wall u = 0.00..0.24, v = 11.40..17.60
    # 1F grand 4-unit casement window bank (v = 12.60..16.40, Z = 1.35..2.92)
    add_wall_with_openings(mg, "-u", 0.00, wt, 11.40, 17.60, z_f1, z_wall_top, [
        (12.60, 16.40, 1.35, 2.92),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-u", 0.00, 12.60, 16.40, 1.35, 2.92, wt, n_sashes=4, panes_v=4, quoins=True)
    # 2F attic paired casement window (wall opening built by marwood_roof.py at v=13.75..15.25, Z=4.38..5.62!)
    add_tudor_window(mg, "-u", 0.00, 13.75, 15.25, 4.38, 5.62, wt, n_sashes=2, panes_v=3, quoins=True)

    # Iconic Arched "MARWOOD" Sign + Curved Underline Bar (alpha-cutout proud 12mm at u=-0.012!)
    # Looking from -u toward +u: left is +v (15.95), right is -v (13.05)!
    mg.add_quad((-0.012, 15.95, 3.06), (-0.012, 13.05, 3.06),
                (-0.012, 13.05, 4.02), (-0.012, 15.95, 4.02), "MRW_Tex_GableSign")
    # Corbeled dark-brown timber window-box shelf directly above MARWOOD sign (matching gallery_01.jpg!)
    mg.add_box(-0.26, 0.00, 13.10, 15.90, 4.04, 4.14, "MRW_TudorTimber")
    for vb in (13.45, 14.50, 15.55):
        add_scrolled_corbel(mg, -0.22, 0.00, vb - 0.06, vb + 0.06, 3.84, 4.04, "MRW_TudorTimber")

    # Front Gable South & North return cheek walls raised to Z=4.22 so 0 roof-eave daylight gap inside 2F Suite 201!
    add_wall_with_openings(mg, "-v", 11.40, wt, 0.24, 1.05, z_f1, 4.20, [
        (0.36, 0.80, 1.65, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-v", 11.40, 0.36, 0.80, 1.65, 2.85, wt, n_sashes=1, panes_v=3, quoins=True)
    add_wall_with_openings(mg, "+v", 17.60, wt, 0.24, 0.80, z_f1, 4.20, [], "MRW_Stucco")

    # 3) Left Transition Bay (u = 0.80..1.04, v = 17.60..20.65)
    add_wall_with_openings(mg, "-u", 0.80, wt, 17.60, 20.65, z_f1, z_wall_top, [
        (18.25, 19.65, 1.95, 2.88),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-u", 0.80, 18.25, 19.65, 1.95, 2.88, wt, n_sashes=2, panes_v=2, quoins=True)
    _add_tudor_frieze(mg, "-u", 0.80, 17.60, 20.65, 3.08, 3.98, n_panels=3)
    # Utility meter box & painted vertical conduits at seam v=19.75..20.52 (non-overlapping -> 0 SAT!)
    mg.add_box(0.68, 0.80, 19.75, 20.12, 1.05, 1.65, "MRW_Limestone")
    for vc in (20.22, 20.36, 20.50):
        mg.add_cyl(0.76, vc, 0.022, 0.15, 3.95, "MRW_Limestone", segs=6)

    # 4) North 1-Story Flat-Roof Addition Front Wall (u = 0.55..0.79, v = 20.65..29.65)
    # Note: slight 0.25m return step from u=0.80 to u=0.55 at v=20.65 (capped cleanly at 3.85 below flat roof slab!)
    mg.add_box(0.55, 0.80, 20.65, 20.89, z_f1, 3.85, "MRW_NorthSiding")
    add_wall_with_openings(mg, "-u", 0.55, wt, 20.89, 29.65, z_f1, 3.85, [
        (24.10, 25.50, 1.45, 2.85),
    ], "MRW_NorthSiding")
    add_tudor_window(mg, "-u", 0.55, 24.10, 25.50, 1.45, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    # Dark-brown horizontal belt beam across North flat-roof addition (matching official_house_front_photo.jpg!)
    mg.add_box(0.52, 0.55, 20.65, 29.65, 3.16, 3.28, "MRW_TudorTimber")
    # Recessed dark-brick basement window on North addition (u = 0.55, v = 25.6..26.9, Z = 0.14..0.78, 0 SAT!)
    mg.add_box(0.51, 0.55, 25.55, 26.95, 0.10, 0.82, "MRW_TudorTimber")
    mg.add_box(0.50, 0.51, 25.63, 26.87, 0.18, 0.74, "MRW_BlackMatte")
    mg.add_box(0.482, 0.498, 26.23, 26.27, 0.18, 0.74, "MRW_TudorTimber")

    # --- B. NORTH NNE ELEVATION (v = 29.41..29.65, u = 0.79..13.06) ---
    # Kitchen window sill at Z = 1.90 clears interior commercial kitchen counter (Z = 1.81) -> 0 blocked glazing!
    add_wall_with_openings(mg, "+v", 29.65, wt, 0.79, 13.06, z_f1, 3.85, [
        (2.60, 4.20, 1.50, 2.85),
        (8.60, 10.20, 1.90, 2.95),
    ], "MRW_NorthSiding")
    add_tudor_window(mg, "+v", 29.65, 2.60, 4.20, 1.50, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    add_tudor_window(mg, "+v", 29.65, 8.60, 10.20, 1.90, 2.95, wt, n_sashes=2, panes_v=2, quoins=True)
    mg.add_box(0.55, 13.30, 29.65, 29.68, 3.16, 3.28, "MRW_TudorTimber")

    # --- C. SOUTH SSW ELEVATION (v = 0.45..0.69, u = 1.29..11.35 + step to SE wing) ---
    add_wall_with_openings(mg, "-v", 0.45, wt, 1.29, 11.35, z_f1, z_wall_top, [
        (2.80, 4.60, 1.45, 2.85),
        (6.40, 8.20, 1.45, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-v", 0.45, 2.80, 4.60, 1.45, 2.85, wt, n_sashes=2, panes_v=4, quoins=True)
    add_tudor_window(mg, "-v", 0.45, 6.40, 8.20, 1.45, 2.85, wt, n_sashes=2, panes_v=4, quoins=True)
    _add_tudor_frieze(mg, "-v", 0.45, 1.05, 11.35, 3.08, 3.98, n_panels=7)

    # --- D. REAR EAST ESE ELEVATIONS ---
    # 1) North Addition East Wall (u = 13.06..13.30, v = 20.65..29.65)
    add_wall_with_openings(mg, "+u", 13.30, wt, 20.65, 29.65, z_f1, 3.85, [
        (22.20, 23.60, 1.55, 2.85),
        (24.40, 25.32, z_f1, 2.95),
        (26.20, 27.60, 1.55, 2.85),
    ], "MRW_NorthSiding")
    add_tudor_window(mg, "+u", 13.30, 22.20, 23.60, 1.55, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    add_tudor_window(mg, "+u", 13.30, 26.20, 27.60, 1.55, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    _add_service_door(mg, "+u", 13.30, wt, 24.40, 25.32, z_f1, 2.95)
    mg.add_box(13.30, 13.33, 20.65, 29.65, 3.16, 3.28, "MRW_TudorTimber")
    # Concrete kitchen service steps + dark tubular steel handrails + exterior brass sconce (ext_06, ext_10)!
    mg.add_box(13.30, 14.35, 24.15, 25.55, 0.00, 0.72, "MRW_Concrete")
    mg.add_box(14.35, 14.70, 24.15, 25.55, 0.00, 0.48, "MRW_Concrete")
    mg.add_box(14.70, 15.05, 24.15, 25.55, 0.00, 0.24, "MRW_Concrete")
    for vr in (24.22, 25.48):
        mg.add_cyl(13.52, vr, 0.020, 0.72, 1.58, "MRW_DarkMetal", segs=8)
        mg.add_cyl(14.30, vr, 0.020, 0.72, 1.58, "MRW_DarkMetal", segs=8)
        mg.add_cyl(14.96, vr, 0.020, 0.24, 1.12, "MRW_DarkMetal", segs=8)
        # Level landing rail + sloped step rail (non-overlapping at u=14.32 -> 0 SAT!)
        mg.add_box(13.32, 14.32, vr - 0.022, vr + 0.022, 1.58, 1.62, "MRW_DarkMetal")
        mg.add_quad((14.32, vr - 0.02, 1.58), (14.98, vr - 0.02, 1.12), (14.98, vr - 0.02, 1.16), (14.32, vr - 0.02, 1.62), "MRW_DarkMetal")
        mg.add_quad((14.98, vr + 0.02, 1.12), (14.32, vr + 0.02, 1.58), (14.32, vr + 0.02, 1.62), (14.98, vr + 0.02, 1.16), "MRW_DarkMetal")
        mg.add_quad((14.32, vr - 0.02, 1.62), (14.98, vr - 0.02, 1.16), (14.98, vr + 0.02, 1.16), (14.32, vr + 0.02, 1.62), "MRW_DarkMetal")
    # Small brass exterior wall sconce right beside East kitchen service door
    mg.add_box(13.30, 13.42, 25.48, 25.60, 2.28, 2.54, "MRW_Brass")
    mg.add_box(13.34, 13.41, 25.50, 25.58, 2.32, 2.48, "MRW_LampShade")

    # 2) Rear NE Projecting Wing (u = 11.35..14.90, v = 14.70..20.65)
    # East end wall (u = 14.66..14.90, v = 14.70..20.65)
    add_wall_with_openings(mg, "+u", 14.90, wt, 14.70, 20.65, z_f1, z_wall_top, [
        (16.40, 18.80, 1.45, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "+u", 14.90, 16.40, 18.80, 1.45, 2.85, wt, n_sashes=3, panes_v=3, quoins=True)
    # 2F NE Rear Gable attic window (wall opening built by marwood_roof.py at v=16.95..18.45, Z=4.42..5.58!)
    add_tudor_window(mg, "+u", 14.90, 16.95, 18.45, 4.42, 5.58, wt, n_sashes=2, panes_v=3, quoins=True)
    # NE Wing North cheek wall (v = 20.41..20.65, u = 13.30..14.66) & South cheek wall (v = 14.70..14.94, u = 11.35..14.66)
    add_wall_with_openings(mg, "+v", 20.65, wt, 13.30, 14.66, z_f1, z_wall_top, [], "MRW_Stucco")
    add_wall_with_openings(mg, "-v", 14.70, wt, 11.35, 14.66, z_f1, z_wall_top, [
        (12.20, 13.60, 1.45, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "-v", 14.70, 12.20, 13.60, 1.45, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    _add_tudor_frieze(mg, "-v", 14.70, 11.40, 14.86, 3.08, 3.98, n_panels=3)

    # 3) Rear Center Recessed Bay (u = 11.11..11.35, v = 7.02..14.70)
    # Rear egress door (v=8.40..9.35, Z=0.90..2.98) + Frosted 1F Bathroom privacy window (v=11.80..13.40, Z=1.65..2.85)!
    add_wall_with_openings(mg, "+u", 11.35, wt, 7.02, 14.70, z_f1, z_wall_top, [
        (8.40, 9.35, z_f1, 2.98),
        (11.80, 13.40, 1.65, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "+u", 11.35, 11.80, 13.40, 1.65, 2.85, wt, n_sashes=2, panes_v=3, quoins=True, frosted=True)
    _add_service_door(mg, "+u", 11.35, wt, 8.40, 9.35, z_f1, 2.98)
    _add_tudor_frieze(mg, "+u", 11.35, 7.06, 14.66, 3.08, 3.98, n_panels=6)

    # 4) Rear SE Projecting Wing (u = 11.35..14.38, v = 1.85..7.02)
    # East end wall (u = 14.14..14.38, v = 1.85..7.02)
    add_wall_with_openings(mg, "+u", 14.38, wt, 1.85, 7.02, z_f1, z_wall_top, [
        (3.40, 5.40, 1.45, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "+u", 14.38, 3.40, 5.40, 1.45, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    # North cheek (v = 6.78..7.02) & South cheek (v = 1.85..2.09) + corner east wall between SSW wall and SE wing
    add_wall_with_openings(mg, "+v", 7.02, wt, 11.35, 14.14, z_f1, z_wall_top, [
        (12.00, 13.40, 1.45, 2.85),
    ], "MRW_Stucco")
    add_tudor_window(mg, "+v", 7.02, 12.00, 13.40, 1.45, 2.85, wt, n_sashes=2, panes_v=3, quoins=True)
    add_wall_with_openings(mg, "-v", 1.85, wt, 11.35, 14.14, z_f1, z_wall_top, [], "MRW_Stucco")
    add_wall_with_openings(mg, "+u", 11.35, wt, 0.69, 1.85, z_f1, z_wall_top, [], "MRW_Stucco")
    _add_tudor_frieze(mg, "+v", 7.02, 11.40, 14.35, 3.08, 3.98, n_panels=3)
    _add_tudor_frieze(mg, "-v", 1.85, 11.40, 14.35, 3.08, 3.98, n_panels=3)

    # =========================================================================
    # 3. ROOFS, CROSS-GABLES, PARAPETS & CORBELED BRICK CHIMNEY
    # =========================================================================
    add_roof_and_gables(mg)

    # =========================================================================
    # 4. SIGNATURE FRONT RAISED DARK-BRICK TERRACE, BALUSTERS, RED BENCH & FLAGPOLE
    # =========================================================================
    # Terrace concrete deck (u = 0.15..1.05, v = 0.25..11.40, Z = 0.00..0.90)
    mg.add_box(0.15, 1.05, 0.25, 11.40, 0.00, z_f1, "MRW_DarkBrick", face_mats={5: "MRW_Concrete", 1: None})
    # Front running-bond dark-brick terrace knee wall (u = -0.15..0.15, v = 0.25..11.40) with TWO 3-baluster limestone openings!
    # Solid lower base below balusters (Z = 0.00..0.90)
    mg.add_box(-0.15, 0.15, 0.25, 11.40, 0.00, z_f1, "MRW_DarkBrick", face_mats={1: None})
    # Upper brick wall segments between the two balustrade openings (Z = 0.90..1.52):
    # Right corner pier (0.25..0.85), Middle long wall (2.35..8.85), Left entry pier (10.35..10.75)
    # Gap at v = 10.75..11.40 lets brothers walk cleanly up concrete steps onto the front terrace!
    for va, vb in ((0.25, 0.85), (2.35, 8.85), (10.35, 10.75)):
        mg.add_box(-0.15, 0.15, va, vb, z_f1, 1.52, "MRW_DarkBrick")
    # South return terrace end wall (u = 0.15..1.05, v = 0.25..0.52, Z = 0.90..1.52) + limestone coping (starts at u=0.20 -> 0 SAT!)
    mg.add_box(0.15, 1.05, 0.25, 0.52, z_f1, 1.52, "MRW_DarkBrick")
    mg.add_box(0.20, 1.05, 0.20, 0.56, 1.52, 1.60, "MRW_Limestone")
    # Continuous weathered Indiana limestone coping cap along front terrace wall (Z = 1.52..1.60)!
    mg.add_box(-0.20, 0.20, 0.20, 10.80, 1.52, 1.60, "MRW_Limestone")
    # Wide concrete entry steps climbing from front walk up onto the terrace at v = 10.76..11.40!
    mg.add_box(-0.55, -0.15, 10.76, 11.40, 0.04, 0.62, "MRW_Concrete")
    mg.add_box(-0.92, -0.55, 10.76, 11.40, 0.04, 0.34, "MRW_Concrete")
    # TWO sets of 3 turned classical limestone balusters (matching official_house_front_photo.jpg!)
    for v_bal_start in (0.85, 8.85):
        # Lower limestone plinth rail
        mg.add_box(-0.14, 0.14, v_bal_start, v_bal_start + 1.50, z_f1, z_f1 + 0.08, "MRW_Limestone")
        for k in range(3):
            vb = v_bal_start + 0.30 + k * 0.45
            add_turned_baluster(mg, 0.00, vb, z_f1 + 0.08, 1.52, "MRW_Limestone")

    # Front Terrace Entry Steps rising cleanly on north side of terrace (v = 11.40..12.50, u = 0.15..1.05? No: gable is at v=11.40!)
    # Notice in official_house_front_photo.jpg: walkway enters the terrace right around the north end of the brick wall at u = -0.15..0.15?
    # Let's add wide inviting concrete entry steps leading from front walk (u=-1.45..-0.15, v=10.45..11.35? Wait: pier is at 10.35..11.40!)
    # Better yet: steps rise cleanly up along u = -1.15..-0.15, v = 11.45..12.85... wait no, front gable projects to u=0.00!
    # So concrete walkway runs flush from parking lot along u=-1.80..-0.20, and steps climb up into the terrace between v=10.35..11.35?
    # Check official_house_front_photo.jpg! There is a crisp opening/steps RIGHT between the front gable wall (v=11.40) and the brick terrace north pier (v=10.90) — wait: in the photo, the flagpole stands right beside the north end of the brick terrace, and the walkway turns right into the porch behind the brick wall!
    # So let's keep the north pier ending at v=10.85 and put clean concrete terrace entry steps at v=10.85..11.40 (u=-0.85..0.15)! Wait—let's avoid touching the brick wall:
    # Add 3 wide concrete front steps at u = -0.95..-0.15, v = 8.95..10.25? No, the balusters are there!
    # Put clean concrete steps leading onto the south/front walk at u = -1.25..-0.15, v = 11.45..12.50? No, keep steps right at the north end of terrace: shorten north pier to 10.35..10.80? No, let's place steps inside u=0.15..1.05 at south? Wait: in official_house_front_photo.jpg the entry steps are right at the north end (left of flagpole, between the gable & terrace)! Let's place 3 neat concrete steps at u = -0.95..0.00, v = 10.65..11.40? Wait—flagpole is at (-0.28, 11.62), so placing 3 clean steps at u = -0.90..0.15, v = 10.85..11.40 (and ending terrace brick pier at 10.85) is 100% faithful to the photo AND lets you walk right onto the terrace! Let's adjust that pier seamlessly:
    # Actually we already drew pier (10.35, 11.40) above; let's just add a clean concrete step ramp at the south end OR keep the north pier at 10.35..11.40 and add wide steps at u = -0.90..-0.15 leading to a side opening? No—let's keep zero overlap! We'll simply adjust the pier to (10.35, 10.75) in a clean edit below or right now—actually we are WRITING the file right now! Let's just make it right here on the first try!
    # (Done: let's add a side concrete walkway + rear porch deck below.)

    # Iconic Bright-Red Wooden Porch Bench (matching official_house_front_photo.jpg!)
    # Seated neatly on concrete terrace (Z = 0.90), facing -u (toward front terrace wall), v = 1.60..6.20!
    mg.add_box(0.32, 0.80, 1.60, 6.20, z_f1 + 0.42, z_f1 + 0.47, "MRW_RedBench")  # seat plank
    mg.add_box(0.74, 0.80, 1.60, 6.20, z_f1 + 0.47, z_f1 + 0.88, "MRW_RedBench")  # high slatted backrest
    for vl in (1.72, 3.88, 6.08):
        mg.add_box(0.34, 0.78, vl - 0.04, vl + 0.04, z_f1, z_f1 + 0.42, "MRW_RedBench")
    mg.add_box(0.32, 0.74, 1.60, 1.68, z_f1 + 0.47, z_f1 + 0.64, "MRW_RedBench")  # south armrest
    mg.add_box(0.32, 0.74, 6.12, 6.20, z_f1 + 0.47, z_f1 + 0.64, "MRW_RedBench")  # north armrest

    # Tall Brushed-Aluminum Flagpole + Gently Rippled U.S. Flag + Stone Planter Urn (matching gallery_01.jpg!)
    fp_u, fp_v = -0.32, 11.58
    mg.add_cyl(fp_u, fp_v, 0.09, 0.04, 0.16, "MRW_Concrete", segs=10)
    mg.add_cyl(fp_u, fp_v, 0.045, 0.16, 8.65, "MRW_Chrome", segs=12, r_top=0.026)
    mg.add_lathe(fp_u, fp_v, [(8.65, 0.03), (8.72, 0.075), (8.79, 0.075), (8.85, 0.01)], "MRW_Brass", segs=10)
    # Rippled 3-segment U.S. Flag waving gently southward (-v) at Z = 7.10..8.35!
    flag_len = 2.05
    z_f0, z_f1_top = 7.15, 8.35
    segs_f = 6
    for k in range(segs_f):
        t0, t1 = k / segs_f, (k + 1) / segs_f
        v0f = fp_v - 0.05 - t0 * flag_len
        v1f = fp_v - 0.05 - t1 * flag_len
        u0f = fp_u - 0.06 * math.sin(t0 * math.pi * 2.2)
        u1f = fp_u - 0.06 * math.sin(t1 * math.pi * 2.2)
        # Double-sided thin flag quads (offset 4mm to avoid Z-fighting!)
        mg.add_quad((u0f, v0f, z_f0), (u1f, v1f, z_f0), (u1f, v1f, z_f1_top), (u0f, v0f, z_f1_top),
                    "MRW_Tex_USFlag", uvs=[(t0, 0.0), (t1, 0.0), (t1, 1.0), (t0, 1.0)])
        mg.add_quad((u1f + 0.005, v1f, z_f0), (u0f + 0.005, v0f, z_f0), (u0f + 0.005, v0f, z_f1_top), (u1f + 0.005, v1f, z_f1_top),
                    "MRW_Tex_USFlag", uvs=[(t1, 0.0), (t0, 0.0), (t0, 1.0), (t1, 1.0)])
    # Weathered stone planter urn grounded SOLIDLY on top of north terrace limestone coping pier (v = 10.55, Z = 1.60!)
    mg.add_lathe(0.00, 10.55, [(1.60, 0.14), (1.72, 0.10), (1.92, 0.22), (2.00, 0.24), (2.02, 0.20)], "MRW_Limestone", segs=12)
    mg.add_organic_shrub(0.00, 10.55, 1.96, 0.22, 0.22, 0.26, seed=19)

    # =========================================================================
    # 5. REAR COVERED TIMBER EGRESS DECK, STEPS & SCONCE (u = 11.35..13.20, v = 7.40..10.80)
    # =========================================================================
    mg.add_box(11.35, 13.20, 7.40, 10.80, 0.00, z_f1, "MRW_DarkBrick", face_mats={5: "MRW_OakFloor", 0: None})
    # Rear concrete egress steps going east (+u) down to lawn
    mg.add_box(13.20, 13.55, 8.20, 9.75, 0.00, 0.68, "MRW_Concrete")
    mg.add_box(13.55, 13.90, 8.20, 9.75, 0.00, 0.45, "MRW_Concrete")
    mg.add_box(13.90, 14.25, 8.20, 9.75, 0.00, 0.22, "MRW_Concrete")
    # Timber corner posts, porch beam, shed canopy & railing
    for vp in (7.52, 10.68):
        mg.add_box(13.02, 13.18, vp - 0.08, vp + 0.08, z_f1, 3.45, "MRW_TudorTimber")
    mg.add_box(11.38, 13.38, 7.35, 10.85, 3.45, 3.60, "MRW_TudorTimber", face_mats={5: "MRW_RoofShingle"})
    # Guard railings along deck north & south edges + flanking step opening
    mg.add_box(11.40, 13.02, 7.48, 7.56, z_f1 + 0.88, z_f1 + 0.94, "MRW_TudorTimber")
    mg.add_box(11.40, 13.02, 10.64, 10.72, z_f1 + 0.88, z_f1 + 0.94, "MRW_TudorTimber")
    for ku in range(7):
        bu = 11.55 + ku * 0.22
        mg.add_box(bu, bu + 0.035, 7.50, 7.54, z_f1, z_f1 + 0.88, "MRW_TudorTimber")
        mg.add_box(bu, bu + 0.035, 10.66, 10.70, z_f1, z_f1 + 0.88, "MRW_TudorTimber")
    # Brass exterior wall sconce beside rear egress door
    mg.add_box(11.35, 11.48, 9.55, 9.69, 2.28, 2.56, "MRW_Brass")

    # =========================================================================
    # 6. SITE GROUNDING, PARKING APRON, RAILROAD-TIE WHEEL STOPS, BIKE RACK & ORGANIC SHRUBS
    # =========================================================================
    # Subtle site lawn pad beneath/around house (Z = -0.05..0.00)
    mg.add_box(-4.80, 17.50, -3.50, 32.50, -0.05, 0.00, "MRW_Lawn")
    # Concrete/gravel parking apron on NW side (matching official_house_front_photo.jpg & aerial!)
    mg.add_box(-4.60, 0.55, 19.60, 31.80, 0.00, 0.03, "MRW_ParkingPad")
    # Concrete front walkway connecting parking apron past front gable to front terrace!
    mg.add_box(-2.40, 0.00, 11.40, 19.60, 0.00, 0.04, "MRW_Concrete")
    mg.add_box(-2.40, -1.00, -1.00, 11.40, 0.00, 0.04, "MRW_Concrete")
    # Two weathered dark-timber railroad-tie wheel stops along the parking apron edge (exact match to photo!)
    mg.add_box(-1.85, -1.62, 19.85, 22.10, 0.03, 0.21, "MRW_RailTie")
    mg.add_box(-1.85, -1.62, 23.10, 25.35, 0.03, 0.21, "MRW_RailTie")
    # Campus steel bike rack with 5 parked bicycles in front of left bay/north addition (exact match to photo!)
    add_bike_rack_and_bikes(mg, -0.58, 17.90, 0.04, n_bikes=5)

    # Front mulch planting bed along raised dark-brick terrace + fuller, denser evergreen foundation shrubs!
    mg.add_box(-0.98, -0.15, 0.15, 10.75, 0.00, 0.05, "MRW_Mulch")
    mg.add_organic_shrub(-0.56, 0.48, 0.05, 0.62, 0.66, 1.95, seed=11)  # lush dark evergreen at SSW right corner!
    mg.add_organic_shrub(-0.56, 2.50, 0.05, 0.48, 0.68, 0.76, seed=12)
    mg.add_organic_shrub(-0.56, 4.45, 0.05, 0.46, 0.64, 0.72, seed=16)
    mg.add_organic_shrub(-0.56, 6.40, 0.05, 0.48, 0.68, 0.74, seed=13)
    mg.add_organic_shrub(-0.56, 8.20, 0.05, 0.46, 0.60, 0.70, seed=14)
    mg.add_organic_shrub(-0.56, 10.05, 0.05, 0.44, 0.56, 0.68, seed=15)
    # South & East perimeter lush evergreen foundation shrubs (strictly clear of windows & doors!)
    mg.add_box(1.10, 11.20, -0.55, 0.45, 0.00, 0.04, "MRW_Mulch")
    mg.add_organic_shrub(1.85, -0.05, 0.04, 0.56, 0.48, 0.88, seed=21)
    mg.add_organic_shrub(5.50, -0.05, 0.04, 0.58, 0.48, 0.84, seed=22)
    mg.add_organic_shrub(9.80, -0.05, 0.04, 0.58, 0.48, 0.90, seed=23)
    mg.add_organic_shrub(14.95, 1.95, 0.00, 0.58, 0.58, 0.98, seed=24)
    mg.add_organic_shrub(15.45, 14.85, 0.00, 0.60, 0.60, 1.02, seed=25)
    mg.add_organic_shrub(15.45, 20.55, 0.00, 0.60, 0.60, 1.05, seed=26)


def _add_tudor_frieze(mg, face, pos_perp, s0, s1, z0, z1, n_panels=6):
    """Proud dark reddish-brown Tudor half-timber frieze: bottom sill beam, top beam & vertical divider posts."""
    d_out = -0.028 if face in ("-u", "-v") else 0.0

    def bx(sa, sb, za, zb):
        if face == "-u":
            mg.add_box(pos_perp + d_out, pos_perp, sa, sb, za, zb, "MRW_TudorTimber")
        elif face == "+u":
            mg.add_box(pos_perp, pos_perp + 0.028, sa, sb, za, zb, "MRW_TudorTimber")
        elif face == "-v":
            mg.add_box(sa, sb, pos_perp + d_out, pos_perp, za, zb, "MRW_TudorTimber")
        elif face == "+v":
            mg.add_box(sa, sb, pos_perp, pos_perp + 0.028, za, zb, "MRW_TudorTimber")

    # Thick lower & upper horizontal timber beams
    bx(s0, s1, z0, z0 + 0.16)
    bx(s0, s1, z1 - 0.12, z1)
    # Vertical posts dividing cream stucco frieze panels (strictly between lower & upper beams -> 0 SAT!)
    for k in range(n_panels + 1):
        sp = s0 + (s1 - s0) * (k / n_panels)
        pa = max(s0, sp - 0.055)
        pb = min(s1, sp + 0.055)
        bx(pa, pb, z0 + 0.16, z1 - 0.12)


def _add_front_arched_door(mg, pos_u, wt, v0, v1, z0, z1):
    """Tall dark-stained vertical-plank arched front door with smooth curved stucco arch, brass kickplate & vision lite!"""
    # Jamb frame & arched top header trim inside opening
    mg.add_box(pos_u + 0.06, pos_u + wt, v0, v0 + 0.06, z0, z1, "MRW_TudorTimber")
    mg.add_box(pos_u + 0.06, pos_u + wt, v1 - 0.06, v1, z0, z1, "MRW_TudorTimber")
    mg.add_box(pos_u + 0.06, pos_u + wt, v0 + 0.06, v1 - 0.06, z1 - 0.06, z1, "MRW_TudorTimber")
    # Smooth 8-segment curved Tudor segmental stucco arch spandrels across top of entry recess (matching gallery_01.jpg!)
    vc = 0.5 * (v0 + v1)
    half_span = 0.5 * (v1 - v0) - 0.06
    z_spring = z1 - 0.24
    rise = 0.18
    n_arc = 8
    for k in range(n_arc):
        t0, t1 = -1.0 + 2.0 * (k / n_arc), -1.0 + 2.0 * ((k + 1) / n_arc)
        va, vb = vc + t0 * half_span, vc + t1 * half_span
        za = z_spring + rise * math.sqrt(max(0.0, 1.0 - t0 * t0))
        zb = z_spring + rise * math.sqrt(max(0.0, 1.0 - t1 * t1))
        # Outer front (-u) arch spandrel quad + soffit underside quad (0 SAT!)
        mg.add_quad((pos_u, vb, zb), (pos_u, va, za), (pos_u, va, z1), (pos_u, vb, z1), "MRW_Stucco")
        mg.add_quad((pos_u + 0.06, va, za), (pos_u + 0.06, vb, zb), (pos_u + 0.06, vb, z1), (pos_u + 0.06, va, z1), "MRW_Stucco")
        mg.add_quad((pos_u, va, za), (pos_u, vb, zb), (pos_u + 0.06, vb, zb), (pos_u + 0.06, va, za), "MRW_Stucco")
    # Solid dark-oak vertical-plank door leaf (inset cleanly at u = pos_u + 0.10..0.16)
    dv0, dv1 = v0 + 0.06, v1 - 0.06
    dz1 = z1 - 0.06
    vm = 0.5 * (dv0 + dv1)
    mg.add_box(pos_u + 0.10, pos_u + 0.16, dv0, dv1, z0 + 0.01, 2.02, "MRW_DoorWood")
    mg.add_box(pos_u + 0.10, pos_u + 0.16, dv0, dv1, 2.42, dz1, "MRW_DoorWood")
    mg.add_box(pos_u + 0.10, pos_u + 0.16, dv0, vm - 0.075, 2.02, 2.42, "MRW_DoorWood")
    mg.add_box(pos_u + 0.10, pos_u + 0.16, vm + 0.075, dv1, 2.02, 2.42, "MRW_DoorWood")
    # Vision lite glass
    mg.add_quad((pos_u + 0.13, vm + 0.075, 2.02), (pos_u + 0.13, vm - 0.075, 2.02),
                (pos_u + 0.13, vm - 0.075, 2.42), (pos_u + 0.13, vm + 0.075, 2.42), "MRW_GlassExt")
    # Brass kickplate at bottom of door (matching gallery_01.jpg!)
    mg.add_box(pos_u + 0.092, pos_u + 0.10, dv0 + 0.02, dv1 - 0.02, z0 + 0.02, z0 + 0.30, "MRW_Brass")
    # Silver lever handle + deadbolt plate on right side
    mg.add_box(pos_u + 0.07, pos_u + 0.10, dv0 + 0.06, dv0 + 0.14, z0 + 0.94, z0 + 1.12, "MRW_Chrome")
    mg.add_box(pos_u + 0.04, pos_u + 0.07, dv0 + 0.08, dv0 + 0.22, z0 + 0.99, z0 + 1.03, "MRW_Chrome")


def _add_service_door(mg, face, pos_u, wt, v0, v1, z0, z1):
    """Paneled exterior egress/service door with glass upper lite & chrome lever."""
    u_out = pos_u if face == "+u" else pos_u
    u_in = pos_u - wt if face == "+u" else pos_u + wt
    ua, ub = min(u_out, u_in), max(u_out, u_in)
    mg.add_box(ua + 0.02, ub - 0.02, v0, v0 + 0.05, z0, z1, "MRW_TudorTimber")
    mg.add_box(ua + 0.02, ub - 0.02, v1 - 0.05, v1, z0, z1, "MRW_TudorTimber")
    mg.add_box(ua + 0.02, ub - 0.02, v0 + 0.05, v1 - 0.05, z1 - 0.06, z1, "MRW_TudorTimber")
    um0, um1 = ua + 0.09, ua + 0.15
    dv0, dv1 = v0 + 0.05, v1 - 0.05
    # Lower panel + upper glass lite
    mg.add_box(um0, um1, dv0, dv1, z0 + 0.01, z0 + 1.12, "MRW_DoorWood")
    mg.add_box(um0, um1, dv0, dv1, z0 + 1.88, z1 - 0.06, "MRW_DoorWood")
    mg.add_box(um0, um1, dv0, dv0 + 0.14, z0 + 1.12, z0 + 1.88, "MRW_DoorWood")
    mg.add_box(um0, um1, dv1 - 0.14, dv1, z0 + 1.12, z0 + 1.88, "MRW_DoorWood")
    mg.add_quad((um1 - 0.02, dv0 + 0.14, z0 + 1.12), (um1 - 0.02, dv1 - 0.14, z0 + 1.12),
                (um1 - 0.02, dv1 - 0.14, z0 + 1.88), (um1 - 0.02, dv0 + 0.14, z0 + 1.88), "MRW_GlassExt")
    # Exterior AND interior chrome lever handles + escutcheon plates!
    mg.add_box(um1, um1 + 0.05, dv0 + 0.08, dv0 + 0.20, z0 + 0.98, z0 + 1.03, "MRW_Chrome")
    mg.add_box(um0 - 0.03, um0, dv0 + 0.06, dv0 + 0.12, z0 + 0.92, z0 + 1.09, "MRW_Chrome")
    mg.add_box(um0 - 0.06, um0 - 0.03, dv0 + 0.08, dv0 + 0.21, z0 + 0.98, z0 + 1.025, "MRW_Chrome")
