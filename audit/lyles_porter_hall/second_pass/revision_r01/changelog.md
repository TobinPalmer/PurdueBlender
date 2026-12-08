# Lyles-Porter Hall (`LYLE`, 715 Clinic Dr.) — Second-Pass `revision_r01` Changelog

- **Building ID:** `lyles_porter_hall`
- **Asset Path:** `modular/buildings/lyles_porter_hall.blend`
- **Asset SHA-256:** `5030d17a2fb4fd7349fa1e8b2e73c57aa4ee86ee3aa72f62b06d866d449f561f`
- **Builder Script:** `modular/buildings/build_lyles_porter_hall_second_pass.py`
- **Review Script:** `audit/lyles_porter_hall/second_pass/render_lyle_review.py`
- **Manifest Contract Preserved:** `Scene` / `Asset_lyles_porter_hall`, `local_coordinates: true`, centered at `(0, 0, 0)`, `placement_origin_xy_m = [-257.675, -717.457]`, exact Purdue GIS FID 891 footprint axis (`THETA = -0.9549°`), `Z_min = 0.000 m`.

## Reopened Strict Technical Audit (`inspection.json`)
- **Objects:** `56` (`6` portable procedural PBR meshes [`59,736` verts / `40,166` faces] + `50` native invisible Cycles `AREA` lights)
- **Hygiene:** `0` stray objects, `0` preview stage objects, `0` cameras, `0` font objects, **`0 / 50` bad visible/glossy/transmission lights**, `46` procedural PBR materials, **`6` self-contained packed RGBA textures** (`LYLE_Packed_Atrium_Sign`, `LYLE_Packed_Audiogram_Art`, `LYLE_Packed_Campus_Art`, `LYLE_Packed_Clinic_Sign`, `LYLE_Packed_IUSM_Sign`, `LYLE_Packed_Monument_Sign`), `0` external images/libraries.
- **Exact Polygon-Level 2D-Clipped SAT (`<= 6.2 mm`, `>= 0.005 m²`):**
  - `sat_diff_material_overlaps: 0`
  - `sat_same_material_overlaps: 0`
- **Exact 4-Quadrant Raycast Exterior Glazing Gate:**
  - `ext_glass_faces_checked: 316`
  - `blocked_ext_glass_count: 0`
- **Bounds:** `[-45.7010, -35.3555, 0.0000]` to `[46.2656, 34.7135, 16.4500]` (`91.9666 × 70.0690 × 16.4500 m`).

## Exterior Architecture (1:1 Matched to 16 Verified Primary Sources: `indiana_current_ortho_lyle.jpg`, `official_02_iu_medicine_2014.jpg`, `sv_01..sv_14`)
1. **Terracotta Clay-Tile Hipped Roof Complex & Recessed HVAC Wells:** Closed 4-sided terracotta clay-tile perimeter hipped roofs with wide dark-bronze bracketed overhangs (`1.25 m`) surrounding recessed white-membrane rooftop mechanical wells (w/ galvanized AHU chillers & ductwork) over both West and East wings; sharp-ridged N–S pitched terracotta hipped spine roof over the Central Atrium; and sharp-ridged 1-story hipped terracotta porch canopy overlooking the SW Pediatric Playground.
2. **All 8 Interlocking GIS FID 891 Volumes:**
   - West 1-Story Garage Connector w/ recessed oxblood-red double service doors (true punched vision lites), steel overhang canopy, 4 safety bollards & glazed South pedestrian entry (`sv_01`, `sv_10`).
   - West 3-Story Main Clinical Wing w/ 8-bay rhythmic North Clinic Dr. punched brick wall, buff Indiana limestone plinth/belts/window lintels/wide upper frieze, dark-bronze downspouts & East return cheek (`sv_01`, `sv_02`, `sv_13`).
   - SW 2-Story Pediatric Clinic Block w/ flat terrace roof, 1-story hipped terracotta porch canopy on brick/limestone piers, and fenced SW Pediatric Speech-Language Playground (low brick knee wall w/ limestone coping, wrought-iron fence pickets & twin slate-navy shade canopies, `sv_09`, `sv_10`, ortho).
   - West-Center 3-Story Glazed Connector Bridge w/ 2-story vertical champagne-fin curtain walls (N & S) AND the East return brick-and-curtain-wall window projecting North of the Central Atrium Portal (`sv_02`, `sv_03`).
   - Central Monumental 3-Story Limestone Atrium Spine w/ North & South buff Indiana limestone portals, **3 carved square limestone filigree lattice frieze panels** above tall vertical-fin curtain walls, North Clinic Dr. covered drop-off canopy on limestone piers, and South Courtyard brick gate piers (`sv_02`, `sv_03`, `sv_09`, `sv_14`).
   - East-Center Courtyard Curtain-Wall Wing w/ continuous 2-story projecting vertical-fin glass curtain walls wrapping West Courtyard, South Harrison & North Clinic Dr. elevations (`official_02`, `sv_08`, `sv_09`, `sv_14`).
   - East Tall 3-Story S. University St. Wing w/ 9-bay rhythmic East punched brick wall, stepped 2.4 m 2-story NE corner projection & recessed 3F North wall (`v = 23.68`, `sv_03`, `sv_04`), projecting East Entry & Vertical-Fin Stairwell Curtain-Wall Tower (`sv_05`), South Harrison St. vertical-fin glass bay + 3 brick bays (`sv_08`), freestanding Purdue dark-bronze-on-brick monument signs at NE & SE corners (`sv_04`, `sv_07`), and grounded dark-forest-green organic evergreen boxwood shrubs seated in dark mulch planter beds.

## Complete 3-Story Walkable Interior (`L1 / L2 / L3`, 100% Native Illumination, Zero Raw Exterior Brick Indoors)
- **Central Triple-Height Sunlit Atrium Spine (`int_01`, `int_02`):** Honed cream terrazzo w/ dark-bronze & Purdue Old Gold inlays, sculpted walnut/limestone/brass check-in reception desk w/ dual monitors, prominent `LYLES-PORTER HALL / COLLEGE OF HEALTH & HUMAN SCIENCES` brushed-bronze wall plaque, monumental open walnut/steel/glass feature staircase (`L1 -> L2 -> L3`) w/ mid-landing & glass balcony overlook sky-bridges, linear oak acoustic ceiling baffles & glowing pendant bars, and sculpted South lounge sofas on dark-bronze sled legs.
- **Level 1 Clinical Suites (`int_03`..`int_06`, `plan_01`):**
  - Purdue Audiology Clinic: 4 lit double-wall steel acoustic sound booths w/ trimmed observation windows, ajar oak doors w/ chrome levers, interior patient chairs & acoustic panels, exterior audiometer control desks + monitors, framed clinical audiogram chart & `PURDUE HEALTH CLINICS` corridor plaque.
  - SLHS Speech-Language Therapy Consultation Rooms, West Clinical Waiting Lounge & SW Pediatric Speech-Language Clinic (play rug, round therapy tables, ergonomic chairs, low oak storage bench).
  - East-Center Student Commons, partitioned Nursing Family Health Clinic Examination Bays & Nurse Station, A.H. Ismail Preventive Medicine Fitness Clinic (4 commercial treadmills, 3 upright cardiac bikes, dumbbell rack), West Garage Receiving Shelving, and Multi-Fixture Tiled ADA Restroom (dark slate tile, subway wainscot w/ Purdue Gold mosaic stripe, 6-door Shaker oak vanity w/ 3 hollow-rim porcelain sinks, chrome faucets, framed mirror, 3 wall-hung urinals w/ privacy dividers & 3 partitioned toilet stalls).
- **Level 2 Research, Lounge & Academic Suites (`int_07`, `int_08`, `plan_02`):** Sunlit Courtyard Student Collaboration Lounge behind the long vertical-fin West curtain wall (trestle tables, laptops, walnut credenza, framed `PURDUE HEALTH SCIENCES PARK` campus art), Clinical Seminar Classroom (3 rows of 4-leg trestle tables, contoured chairs, framed whiteboard w/ plotted bar chart, AV lectern, ceiling projector), West SLHS Research Labs (6 dual-monitor workstations), SW Graduate SLP Seminar Room, West-Center Bridge Study Bar, and East HHS Faculty Offices + Interdisciplinary Conference Room.
- **Level 3 IU School of Medicine — West Lafayette (`int_09`, `plan_03`):** Clinical Simulation Suite w/ 3 grounded articulated hospital simulation beds (4 caster legs, hydraulic pedestal, pillows, side guardrails), glowing green ECG/vitals monitors, 5-drawer red medical crash carts w/ defibrillators, simulation instructor control console, crimson `IU SCHOOL OF MEDICINE — WEST LAFAYETTE` plaque, 4 Standardized Patient Exam Rooms, enclosed Executive Medical Debriefing Conference Room (walnut table w/ gold inlay, wall display, credenza & campus art), West Medical Faculty Offices & Bridge Study Lounge.
- **Dual Enclosed Code-Compliant Switchback Stairwells (`int_10`):** West & East cores (`L1 -> L2 -> L3`) w/ speckled terrazzo treads, non-slip bronze nosings, smooth sloped plaster soffits, dense code-compliant balusters, and wall-mounted bronze handrails.
