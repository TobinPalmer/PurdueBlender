# Lambertus Hall: interior layout (second pass, 2026-12-07)

Building: Lambertus Hall (`lambertus_hall`), Purdue Engineering and Polytechnic Gateway Complex, opened 2023. Architects: Ennead with BSA LifeStructures. It houses Polytechnic and Engineering teaching labs, the Bechtel "Build@Scale" high bay, active-learning classrooms, offices and Nuclear Engineering labs.

**Evidence.** The main source is the set of BSA project-story floor plans: PDF image objects 79–86, extracted in the cache, with downscaled copies in `audit/lambertus_hall/second_pass/sources/plan_*.jpg`. The plans give room outlines and colour-coded uses; they show no room numbers except the Nuclear Engineering suite 5281, which appears on the BEP list. Positions are scaled onto the GIS ring (calibration in the [dossier](README.md#plan-calibration-measured)) to ±0.3 m. Interior photos come from Ennead and BSA (`reference_index.json`).

**Confidence labels.**

| Label | Meaning |
| --- | --- |
| **plan** | measured from the BSA plans |
| **photo** | confirmed in an interior photo |
| **estimate** | inferred from building type, plan colour or convention |

All floor levels are anchored within ±0.15 m to the measured West facade spandrels, transoms and brick shelf-angle joints (`README.md` split-research section). Active asset documented below: **`r02`** (SHA-256 `74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334`, 153 room records in `audit/lambertus_hall/second_pass/r02/interior_rooms.json`).

## Levels and floor-to-floor heights (anchored to measured West elevation, ±0.15 m)

| Level | Floor z (m) | Floor-to-floor (m) | Notes |
| --- | --- | --- | --- |
| Basement | ≈ −4.5 | 4.5 | plan A (`LMBS B257` + mechanical/labs); below grade, not modelled (see "Below grade") |
| L1 | 0.0 | 4.4 | high-bay floor; double height to the L3 slab in the high bay, north lobby and east-notch alcoves |
| L2 | 4.4 | 4.0 | slab stops outside the high-bay, north lobby and east-notch alcove voids (`L2_VOIDS`) |
| L3 | 8.4 | 4.0 | behind the `6.70–8.52 m` West spandrel (`8.02 m` shelf angle) |
| L4 | 12.4 | 3.8 | behind the `10.76–13.03 m` West spandrel (`12.17 m` shelf angle) |
| L5 | 16.2 | 4.1 | behind the `15.01–16.56 m` brick spandrel band |
| Roof | 20.3 | | brick parapet top 21.12, metal coping top **21.44** |

The slab edges line up with the measured exterior transoms and spandrels: L1–L2 fascia `4.10–4.57 m`, West tall-bay spandrels `6.70–8.52 m` and `10.76–13.03 m`, and the brick band `15.01–16.56 m` in front of the L5 slab. The L2 slab stops short of the west glazing at the high bay and north lobby and stops short of the east-notch glazing at the two double-height alcoves. No slab crosses a window except behind the opaque spandrel bands of the tall curtain-wall bays, which is the real condition.

## Circulation (plan)

- **Corridor.** A north–south corridor along the east band of rooms (x 16.6..21.9) on every level. Its west side moves from level to level (plan):
  - L1: x 13.8..16.54 (glass high-bay and east-strip wall; breaks at the two service cores)
  - L2: x 14.45..16.54 (glass-fronted office-strip wall)
  - L3: x 14.0..16.54, open on its west side to a lounge strip x 10.74..14.0 in front of the classrooms
  - L4: a narrow corridor x 14.85..16.54, plus an inner corridor x 0.42..2.12 (y 2.19..27.73) and a cross corridor y 27.73..29.29 that runs from the west glazing (ending on one lite of the north bay) to the east corridor and the stair door
  - L5: west side at x 13.0 south of y 8.6, then 12.9 (y 8.6..13.5, door y 10.1..11.1), a jog at y 13.5 to 13.8 (y 13.5..19.75), 13.6 (19.75..26.17) and 14.15 at the north classroom, whose east wall meets the north slot glazing (x 12.6..15.75) on its mid mullion (x 14.15), as on plan F
- **Service cores (grey on the plans; `ELECTRICAL`, `IDF`, restrooms and shafts).** Modelled as hollow grey rooms (four walls, ceiling lid, closed door leaf on the east corridor face) with furniture kept ≥0.3 m clear:
  - L1 (`purdue_ie_l1_cad_plan.jpg`, `plan_B_cores_canopy_grid.jpg`): north `ELECTRICAL` core x 10.94..13.95, y 5.45..8.95 (NW recess, east door y 7.50..8.55); south `IDF` core x 10.85..13.95, y −9.65..−6.45 (east door y −7.85..−6.65) plus south closet/shaft y −10.55..−9.65
  - L2: one core in the strip at x 10.92..14.38, y 5.73..7.68
  - L3: x 10.74..13.84 at y 5.45..8.53 and −12.8..−9.77
  - L4: x 11.0..14.78 at y 4.6..8.5 and −10.5..−6.4 (corridor wall opening in front of each core door)
  - L5: x 10.6..12.93 at y 5.2..8.3 and −10.6..−7.6 (corridor wall opening in front of each core door)
- **NE stair.** An enclosed brick stair core at x 16.3..20.1, y 26.0..32.2 serves all levels (L1 exterior east egress door y 30.80..31.85; L2–L5 stair windows).
- **Shafts.** On L1 two hollow grey shafts sit at x 16.67..18.6, y −9.63..−8.6 and x 16.67..18.3, y 7.6..8.63 (plan B X-boxes); on upper levels vertical shafts sit at x 17.4..18.4, y 7.6..8.6 and y −10..−9. The west piers hold shafts too (y 14.3..19.5, −9.65..−4.2, −33.55..−27.6, x wall..−2.5); rooms stop at x −2.43 there.
- **Main feature stair.** The yellow SAFTI fire-rated glass stair and the open yellow feature stair (BSA N286/N288, Ennead 0004, SAFTI photos) lie in the **hinge**, inside Dudley Hall's GIS polygon (FID 432) south of the party line. They belong to Dudley's asset and are **not modelled** in Lambertus. Lambertus uses the NE stair plus the hinge connections at the south end.
- **Elevators.** In the hinge and in Dudley (plan). Not modelled.

## Level 1 (plan B + Purdue IE CAD plan, with photo checks)

| Space | Extent (local m) | Label | Modelled as (`r02`) |
| --- | --- | --- | --- |
| **Build@Scale high bay** (`LMBS 1263`) | x −3.7..10.6, y −27.6..26.17, double height to 8.4 | plan, photo (`bsa_n248/n266/n290`, `ennead_6866/6919`, `purdue_ie_lightsout/airobotics`) | polished concrete floor; yellow 5-ton bridge crane on runway beams; trolley; 4 machine cells with yellow safety bases; workbenches; south partition east door at x 7.6..8.6 |
| Open-office benching (in high bay) | under catwalk x 8.2..10.4 (5 clusters y 14.35..24.15, 2 at y −16.3 / −18.75) and south block x 8.4..13.73, y −27.3..−21.8 | plan (`B`, `purdue_ie_l1_cad_plan`) | four-seat bench-desk clusters with screens |
| East strip rooms | x 10.94..13.8: conference room y 21.2..26.17, office 13.64..21.2, office −21.7..−15.0, small offices y 3.05..5.45 and −6.45..−4.05 against the cores | plan (`B`, `purdue_ie_l1_cad_plan`) | solid x 10.94 walls, doors in x 13.8 glass corridor wall; sized conference table, desks |
| Service cores (`ELECTRICAL` & `IDF`) | north x 10.94..13.95, y 5.45..8.95 (NW recess, east door y 7.50..8.55); south x 10.85..13.95, y −9.65..−6.45 (east door −7.85..−6.65, closet/shaft −10.55..−9.65) | plan (`B`, `purdue_ie_l1_cad_plan`) | hollow grey rooms with east corridor doors |
| North lounge (orange) | x −3.83..2.7, y 26.2..32.35 (double height with L2) | plan, complex palette | lounge seating, wood-slat wall |
| North lobby | x 2.7..12.5, y 26.3..32.6, with 3 slatted benches, ramp & rail | plan, photo (`ennead_int0028`, `bsa_n290`) | benches, wood-slat volume; high-bay north glass wall (`y ≈ 26.45` on Plan B, `26.17` in model) has a measured `0.64 m` white knee-wall base and a `4.33..4.44 m` white transom bar (`ennead_int0028_lobby_scale`) |
| Vestibule and meeting room | NW projection (x −2.33..8.39, y 32.80..35.70, double height) | plan | glass vestibule with sidelite and 2 pairs of double doors; round table for four at (−0.85, 33.94) clear of door |
| **NANO-BIO LAB** & **LASER ADDITIVE LAB** | x −2.43..7.06 and 7.06..13.8, y −33.6..−27.6 | plan (`purdue_ie_l1_cad_plan`) | two research labs with lab benches |
| East band rooms & shafts | x 16.6..21.5, breaks −27.55, −21.6, −15.2, −9.7, −6.9, 2.475, 5.7, 8.7, 14.15, 18.65, 21.85, 25.88 | plan (`B`, `purdue_ie_l1_cad_plan`) | conference room, benching room, team room, office, loading room (behind 3.5 m overhead door & service door), store, office, three conference rooms; two hollow grey shafts |
| **Double-height east-notch alcoves** (`L1–L2`) | x 16.6..18.36, y −15.13..−9.77 (S) and x 16.6..18.27, y 8.77..14.08 (N) | plan (`B, C`), photo (`bsa_n292`) | double-height alcoves with teal accent wall, navy banquette, white table on pedestal, two white chairs, blue carpet, corridor doors y −12.9..−11.9 and 11.1..12.1 *(see "Known r02 vs evidence differences" below)* |
| Glass corridor wall into the high bay | x ≈ 13.8 (breaking at the two cores) | plan (`B`, `purdue_ie_l1_cad_plan`) | glass partition with wood-clad base and doors to east-strip rooms |

## Level 2 (plan C; `LMBS 2235, 2246`)

| Space | Extent | Label | Modelled as (`r02`) |
| --- | --- | --- | --- |
| High-bay void | x −3.7..10.6, y −27.6..26.4 | plan | no slab |
| Lobby and lounge void | x −3.8..7.8, y 26.4..32.6 | plan | no slab; white rail at the overlook |
| East-notch alcove voids | over S (`y −15.13..−9.77`) and N (`y 8.77..14.08`) alcoves | plan (`C`), photo (`bsa_n292`) | no slab (`L2_VOIDS`), behind L2 corridor glass wall *(see `r02` notes below)* |
| Catwalk | x 9.0..10.6 along the high bay, deck z 4.25..4.40 | plan, photo (`bsa_n248/n266`, `ennead_6866`) | green grating walkway with green rails |
| Glass-fronted strip | x 10.85..14.45, solid dividers at y −24.56, −18.27, −15.06, −9.95, −6.86, −0.51, 5.66, 7.75, 11.02, 17.19, 23.54 | plan | offices, four-seat benching rooms, 6-seat conference room, hollow service core (`y 5.73..7.68`); corridor wall at x 14.45 |
| North meeting room | x 7.86..12.4, y 27.6..32.36 | plan | two tables for four, display |
| Huddle room at NE stair | x 12.47..16.48, y 27.6..32.35 | plan | two round tables for four, stair door path kept clear |
| South collaboration room | x wall..7.86, y −33.6..−27.6, open to cross corridor y −29.62..−27.6 | plan, complex palette | tables for four |
| South offices and store | x 7.93..14.45, y −33.6..−29.62 | plan | two offices with desks, storage rack |
| East band | x 16.6..21.5, breaks −31.2, −24.8, −18.5, −6.6, −0.6, 5.6, 17.1, 23.3, 26.0 | plan | offices and five four-seat benching rooms |

## Level 3: active learning (plan D; `LMBS 3229, 3239, 3261, 3285`)

| Space | Extent | Label | Modelled as (`r02`) |
| --- | --- | --- | --- |
| Three large active-learning classrooms with operable partitions | corridor-side wall x 10.67; S y −33.6..−15.3 (track y −21.05), M y −9.7..8.6 (track −3.2), N y 14.15..32.4 (track 26.171); each track meets the west wall on a mullion or brick | plan | grids of table groups, teaching wall and display on the corridor side, operable-partition track and stack, two doors per room (door positions estimate) |
| Classrooms in the notches (dark blue) | x −2.3..13.84, y −15.3..−9.7 (teaching wall on south partition, south core takes its NE corner; second door y −11.79..−10.79) and 8.6..14.15 | plan | table groups, display |
| Lounge strip | x 10.74..14.0, open to corridor x 14.0..16.54 | plan, complex palette | alternating facing-sofa groups and round tables for four, pendants |
| Service cores | x 10.74..13.84, y 5.45..8.53 and −12.8..−9.77 | plan (use estimate) | hollow grey rooms, door leaf to the corridor |
| East band | y −33.6..−28.0 office; −28.0..−21.6 meeting room; −21.6..−15.2 office; single-height study alcoves in the notches (−15.2..−9.7, 8.7..14.15); large classroom y −9.7..8.7 (dark blue); conference room 14.15..20.4; meeting rooms 20.4..23.15 and 23.15..26.0 | plan | desks, meeting tables, 8-seat conference table, table groups and teaching wall, study benches |

## Level 4 (plan E; `LMBS 4247`)

| Space | Extent | Label | Modelled as (`r02`) |
| --- | --- | --- | --- |
| North office row | y 29.29..32.4, dividers x 0.773 / 5.307 (mullions), 8.33 (jamb), 11.35 (brick) | plan | desks |
| Open meeting area at the stair door | x 11.42..16.47, y 29.29..32.4 (behind the north slot glazing) | plan | commons table |
| West office column | x wall..0.42, breaks 2.19 / 5.24 / 8.6 / 14.15 / 17.2 / 20.2 / 23.06 / 27.73; the notch room is a meeting room | plan | desks, meeting table |
| Conference room | x 5.9..14.85, y 20.2..27.73 | plan, complex palette | 14-seat table, display |
| Two small offices | x 2.12..5.9, y 20.2..23.9 and 23.9..27.73 | plan | desks |
| Meeting room | x 11.0..14.85, y 16.6..20.2 | plan | sized meeting table |
| Open-office benching | x 2.12..11.0, y 14.37..20.2 and 2.19..10.0 (open to the inner corridor) | plan | four-seat bench-desk clusters |
| Lounge | y 10.0..14.37, open to the east corridor through a wide opening | plan | three sofa groups |
| Lab support room (blue) | x 11.0..14.85, y 2.19..4.6 | plan (use estimate) | storage rack |
| **West teaching / capstone labs** (`LMBS 4247`) | x wall..5.5, y −3.93..2.12 and x wall..7.2, y −15.23..−4.07 | plan, photo (`ennead_dsc6339`) | 9 butcher-block maple lab benches with shelf, instruments, dual monitors, overhead cord drops, and stools on the east side facing the west windows |
| Inner classroom & east lab | x 5.5..14.85, y −4..2.19 (classroom) and x 7.2..14.85, y −15.3..−4 (lab around south core) | plan | table groups in classroom; lab benches and fume hoods in east lab |
| Large classroom | x wall..14.85, y −27.3..−15.3 | plan | table groups, display |
| South-west classroom & south-east conference room | y −33.6..−27.3 split at x 9.45 | plan | table groups (west); sized 6/8-seat conference table (east) |
| East offices; single-height study alcoves in the notches | east band, breaks −31.1, −24.8, −18.5, −15.2, −9.7, −3.75, 2.475, 8.7, 14.15, 17.05, 20.4, 23.15, 26.0 (each on a pier between punched windows) | plan | desks, benches |

## Level 5 (plan F)

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| Two large classrooms | y −33.6..−16.81 and −16.81..2.19 (operable partition on the −16.81 mullion line; the core sits in the north room's east side) | plan | table groups, displays |
| Lab | y 2.19..8.6 | plan | benches, fume hoods |
| Nuclear Engineering lab (suite 5281) | y 8.6..19.75, taking in the west notch; corridor wall x 12.9 to y 13.5, then a jog to x 13.8 | plan, BEP listing | lab benches with fume hoods (estimate) |
| Shielded room (dark blue) | x −0.55..6.45, y 16.95..19.68 inside that lab, double door x 3.15..4.65 on its south wall | plan (use estimate) | enclosed room, one lab bench |
| Second Nuclear Engineering lab | y 19.75..26.17, corridor wall x 13.6 | plan | lab benches with fume hoods (estimate) |
| North classroom | y 26.17..32.4, x wall..14.15 (east wall on the slot-glazing mullion) | plan | table groups |
| Corridor | x 13.0..16.54 south of y 8.6, then 12.9 / 13.8 / 13.6 / 14.15..16.54 to the north; plan F shows no furniture in it | plan | lights only |
| East band | breaks −31.1, −24.8, −18.5, −15.2, −9.7, 5.7, 8.7, 14.15, 20.4, 23.15, 26.0: four offices, notch study alcove, a lab y −9.7..5.7, an office, notch study alcove, a meeting room y 14.15..20.4, two offices | plan | desks, benches, lab benches, meeting table |

## Below grade (not modelled: sp_render ground constraint)

Brief section 1.5: `sp_render.py` puts the ground plane at the asset's lowest z, so fully below-grade levels are documented here and not modelled. The asset's lowest geometry is the L1 floor at z 0 (grade).

| Level | Depth | Rooms and uses | Evidence |
| --- | --- | --- | --- |
| Basement | floor ≈ −4.5 m (estimate, ±0.5 m), fully below grade; no areaways, light wells or basement windows in any photo | North half (under the Build@Scale high bay): one large grey space with column dots and a hatched shaft (mechanical or unexcavated; use estimate), with the NE stair continuing down at its NE corner. South half: teaching and project labs (light blue) with furniture along the west wall, two small grey service rooms by the corridor, a dark-blue lab pair and grey cores, toilets and a stair near the Dudley hinge; the east corridor continues the full length. Plan A shows no room numbers, and no public room-number list (CAMPUSDB) was used for this level | BSA project-story plan A (PDF image object 79; `sources/plan_A_basement.jpg`); Purdue Building Emergency Plan page (confirms a basement level) |

## Signature interior spaces

1. **Build@Scale high bay** (`LMBS 1263`, L1–L2 double height, about 930 m²). Yellow bridge crane, runway beams, green catwalk with rails, glass walls to the corridor, polished concrete floor, exposed ceiling, linear LEDs, under-catwalk benching (photos, `purdue_ie_l1_cad_plan`).
2. **North double-height lobby and lounge.** Wood-slat L1 portal (`soffit ≈ 3.26 m`) with overhanging L2 maple-panel meeting box (`x ≈ 8.2..11.4`), 3 slatted wood benches, white ramp guardrail, and high-bay north glass partition (`1.50 m` lite module, `0.64 m` white knee-wall base, `4.33–4.44 m` white transom bar at L2 level) (`ennead_int0028`, `bsa_n290`, `Plan B/C`).
3. **Double-height L1–L2 east-notch study alcoves.** Teal accent wall, navy banquette with white table and chairs, blue carpet, double-height clear glazing (`bsa_n292`, `plan_BC_east_alcoves_grid`).
4. **L3 active-learning classrooms** (`LMBS 3229, 3239, 3261, 3285`). Large divisible rooms with group tables and open lounge strip (plan).
5. **L4 west teaching / capstone labs** (`LMBS 4247`) **and conference room.** Butcher-block benches with instruments, monitors and overhead cord reels facing the west windows (`ennead_dsc6339`); 14-seat conference room (plan).
6. **L5 Nuclear Engineering labs** (`LMBS 5281`, including enclosed shielded room) (plan, BEP).
7. **NE stair** (plan).

## Materials and lighting (photo-based where possible)

| Surface | Finish |
| --- | --- |
| Floors | polished grey concrete (high bay, corridors, labs); carpet tile in offices and classrooms; blue inset carpet in east-notch alcoves (`bsa_n292`) |
| Walls | white gypsum; wood-slat and wood panels at the lobby and corridor-to-high-bay walls (photo); teal accent wall in east-notch alcoves (`bsa_n292`); glass partitions with dark frames (photo) |
| Ceilings | exposed structure and services painted white or grey in the high bay and east-notch alcoves (photo); `2×2` acoustic panels in labs/classrooms (`ennead_dsc6339`) |
| Lights | linear LED pendants and recessed `2×4` panels (photo); emissive panels kept at moderate strength so exterior renders do not blow out |
| Steel & casework | yellow crane, green catwalk grating and rails, white rails at overlooks, butcher-block maple lab benchtops (`ennead_dsc6339`) |

## Estimates, uncertainties and known `r02` differences

- Furniture positions and counts (`spot()` door- and core-aware grid placement) are estimates following the plan room outlines and uses.
- Floor-to-floor heights are anchored within ±0.15 m to the measured West facade spandrels and brick shelf-angle joints (`README.md` split-research section).
- The basement (`LMBS B257` fabrication lab and mechanical/teaching rooms) is not modelled (see "Below grade" above).
- Room uses come from the BSA plan colours and the Purdue IE Level 1 CAD floor plan (`purdue_ie_l1_cad_plan.jpg`).
- **Known `r02` vs evidence differences in the L1–L2 east-notch alcoves (landed after the `r02` build; queued for `r03`):**
  1. Each L1 alcove in `r02` has a west corridor wall and door (`y −12.9..−11.9` and `11.1..12.1`) instead of opening directly across `x = 16.60` to the L1 corridor as on `Plan B` and `bsa_n292`.
  2. The `r02` alcove clear width is `1.67 m` (N, `x 16.60..18.27`) / `1.76 m` (S, `x 16.60..18.36`) instead of `2.10 m`, because the `r02` east-notch glazing sits ~`0.4 m` west of the `FID 433` notch line (`x = 18.76 / 18.85`).
  3. Both `r02` alcoves place the teal accent wall and banquette at the north end without the 4-chair lounge group; per `Plan B`, the south alcove mirrors north-to-south (teal wall and banquette on the south wall, plus a 4-chair group in the opposite half of each alcove).
  4. The `r02` L2 void walls at `x = 16.60` above the alcoves are glass instead of a solid corridor wall above a painted header/soffit at `z ≈ 3.4–4.1 m` (`Plan C`, `bsa_n292`).

---

## Split-research evidence record (2026-12-07)

### 1. Verified interior photo attribution across the Gateway Complex (REQ 3)

Cross-matching window mullions, exterior campus sightlines through glass, ceiling baffles, and column/atrium geometry against full-complex BSA Plans B–E (`audit/lambertus_hall/second_pass/reference_index.json`) resolves every ambiguous interior photo:

- **Confirmed inside Lambertus Hall (`LMBS`):**
  1. **Build@Scale High Bay (`LMBS 1263`, L1–L2) & North Double-Height Lobby:** **`ennead_int0028`** and **`bsa_n290`** (same exposure, `ennead_int0028_lobby_scale.jpg`) are taken **inside the Lambertus North Lobby (`local ≈ (6.3, 32.1, 1.50)`, heading `180°` due south, `~22–24 mm` rectilinear lens)** looking south through the **`y ≈ 26.45 m` high-bay north glass partition** along the yellow `5 TON` crane runways into `Build@Scale` (`purdue_ie_lightsout.jpg` shows the exact opposite view looking north inside `Build@Scale` toward this same glass wall; `ennead_int0001`, `ennead_dsc5014`, `purdue_ie_airobotics` also show `Build@Scale`). Using the `Plan B` `1.50 m` mullion spacing (`238.0 px = 158.7 px/m` at the glass plane; `x = 8.20, 6.70, 5.20, 3.70, 2.20 m`), the white knee-wall base under the glass measures **`0.64 ± 0.04 m`** (`0.09 m` white sill cap nose above `0.11 m` grey cove base), the white horizontal structural transom bar measures **`z = 4.33..4.44 m`** (aligned with the `4.40 m` L2 slab; upper glazing continues above `4.44 m` to the L3 slab), the 3 slatted wood benches (`Plan B` `x = 4.3..10.4, y = 27.9..28.3`) sit in front of a white `~0.88 m` ramp guardrail, and the wood-slat L1 portal (`x ≈ 8.2..11.4`, soffit `z ≈ 3.26 m`) carries the overhanging L2 maple-clad box above. *(Note: `bsa_n248`, `bsa_n266`, `ennead_6866`, `purdue_dedication_highbay_0067` and `ennead_6919` — which shows the yellow `abp` Au Bon Pain cafe sign — actually depict the sister east–west Construction Management high bay in Dudley Hall, used in `r01/r02` as complex high-bay typology context.)*
  2. **East-Notch Double-Height Study Alcove (`L1–L2`, North Alcove `y = 9.0..13.67 m`):** **`bsa_n292`** (`plan_BC_east_alcoves_grid.jpg`). Proven to be the **North** East-Alcove looking NNE (`~38°`) by three checks: (i) `8.5` modular brick stretchers (`1.73 m` + `~0.15 m` frame = `1.88 m`) on the exterior brick return match the North Notch's `1.92 m` GIS depth (`20.67 - 18.75`) rather than the South Notch's `3.14 m` depth (`21.98 - 18.84`); (ii) the glass-panel corridor door into a carpeted room at the far-left edge of `bsa_n292` sits in `x = 16.60` **north** of the alcove (`y ≈ 14.0..15.0`, entering the NE conference room), whereas north of the South Alcove (`y = -10.2..-8.6`) is a windowless solid X-shaft; and (iii) the NNE sightline hits Knoy Hall's concrete planter and 4-storey brick wall (`lmbs_x = 31.8..36.9, y = 20..27`). **Geometry & furniture details (`Plan B` & `Plan C`, `plan_BC_east_alcoves_grid.jpg`):**
     - **Open to L1 corridor (`no x = 16.60 wall or door on L1`):** Both `Plan B` and the continuous grey concrete floor in `bsa_n292` show **neither L1 east alcove has a west partition or door** — both open directly off the L1 east corridor (`x = 16.60`), while `Plan C` (`L2`) has a solid corridor wall at `x ≈ 16.60–17.0` closing the upper half of the double-height void (dropping to a painted header/soffit at `z ≈ 3.4–4.1 m`, visible top-left in `bsa_n292`).
     - **`2.10 m` clear width (`glazing on FID 433 line`):** `Plan B/C` and the `1.88 m` brick return in `bsa_n292` show the east-notch curtainwall sits directly on the `FID 433` notch vertices (`x = 18.76 m` North, `18.85 m` South — not recessed an extra `0.5 m` west), giving `18.70 - 16.60 = 2.10 m` clear teal-wall width matching human scale in `bsa_n292`.
     - **As-built furniture (`Plan B` north–south mirror):** `Plan B` draws the exact `bsa_n292` set in the **North Alcove** — banquette against the **north** teal wall (`y ≈ 13.6`) + rectangular table + 2 chairs facing north (`y ≈ 11.9..13.6`) plus a 4-chair lounge group in the south half (`y ≈ 9.5..11.0`) — and draws its **exact north–south mirror** in the **South Alcove** (`y = -15.0..-10.2`): banquette against the **south** teal wall (`y ≈ -14.9`) + rectangular table + 2 chairs facing south (`y ≈ -14.9..-13.2`), plus a 4-chair lounge group in the north half (`y ≈ -12.3..-10.8`).
  3. **Upper-Floor West Teaching / Capstone Lab (`L4` `LMBS 4247` or `L5` West bay):** **`ennead_dsc6339`**. Campus sightline (`~248° WSW`) through the west curtainwall aligns directly with Potter Engineering, WALC and the Purdue Bell Tower; confirms butcher-block lab tables with overhead power cord reels, `2×2` acoustic tile ceiling with `2×4` recessed LED troffers, and exposed concrete/painted perimeter columns.
- **Confirmed in Dudley Hall / Hinge (`FID 432` — NOT in Lambertus Hall; palette context only):**
  - `bsa_n277` (L1) & `ennead_4994` (L2): **Dudley Hall SW 2-storey atrium** (freestanding 2-storey wood-slat room box inside 4-sided L2 atrium bridge on `Plan B/C` SW Dudley; absent in Lambertus north lobby).
  - `bsa_n284` (L1) & `ennead_4872` (L1): **Dudley Hall East (N. Grant St) 2-storey entry lobby** (angled exterior vestibule, flush 2-storey curtainwall, pale-grey staggered portal cladding and Grant St van traffic outside window, cylindrical column before 1-storey wood/glass booth box under L-shaped L2 rail on `Plan B/C` far-east Dudley).
  - `bsa_n283` (L1) & `ennead_int0007` (L1): **Dudley Hall SW L1 lounge** looking NNW across the entry plaza at the underside of the cantilevered silver hinge box (`SH-BOX`).
  - `bsa_n298` (L2): **Dudley Hall L2 East Wing `2×2` glass collaboration pod** (`Plan C` far-east Dudley, double-sided sliding glass walls looking north across 4-table window strip toward Knoy Hall; distinct from Lambertus's solid-walled 14-seat L4 boardroom).
  - `bsa_n299` (L2/L3): **Dudley Hall upper-floor lounge** behind exterior horizontal terracotta sunshade louvers (`SH-SCREEN`, visible outside left window) with angled dark-blue ceiling baffles.
  - `bsa_n286`, `ennead_int0004`, `safti_2`, `safti_5`: **Hinge yellow stairs** (`FID 432`).

### 2. Verified Level 1 cores, doors and room identities (`Plan B` + Purdue IE CAD `purdue_ie_l1_cad_plan.jpg`; REQ 5)

High-resolution metric registration (`plan_B_cores_canopy_grid.jpg`, `±0.10 m`) and Purdue School of Industrial Engineering's architectural CAD plan (`purdue_ie_l1_cad_plan.jpg`) establish:

- **L1 North Core = `ELECTRICAL`:** outer wall extent **`x = 10.94..13.95 m, y = 5.45..8.95 m`** (with a small NW recess `x = 10.94..12.35, y = 8.15..8.95`), **single outward-swinging door on the EAST side into the corridor at `x = 13.95, y = 7.50..8.55 m`** (no north door). Immediately south of it (`x = 10.94..13.95, y = 2.05..5.45 m`) is `MATERIALS TESTING GAUGES` (west door `y = 3.35..4.35`).
- **L1 South Core = `IDF` (telecom/IT):** outer wall extent **`x = 10.85..13.95 m, y = -9.65..-6.45 m`**, **single outward-swinging door on the EAST side into the corridor at `x = 13.95, y = -7.85..-6.65 m`** (no south door on the main core; `y = -10.55..-9.65` holds a small south-opening closet `x = 11.4..12.6` and X-shaft `x = 12.6..13.95`). North of `IDF` (`y = -6.45..-3.30 m`) is a second small gauge/testing room (west door `y = -6.3..-5.4`).
- **L1 South Rooms (`y = -33.6..-27.6 m`):** explicitly named on the Purdue IE CAD plan as **`NANO-BIO LAB`** (`x = -3.4..7.06 m`, central lab island + north/south casework benches) and **`LASER ADDITIVE LAB`** (`x = 7.06..13.8 m`, central lab island + perimeter benches).

### 3. Public Purdue room numbers & L3–L5 fit-out search (REQ 7)

Public Purdue directories, School of Nuclear Engineering, School of Industrial Engineering, Office of Professional Practice and Engineering Success Center pages confirm Lambertus uses the `LMBS x2xx` numbering series (whereas Dudley uses `DUDL x3xx`, e.g. `DUDL B317` Nuclear Fusion & Plasma Lab):

- **Basement:** `LMBS B257` (fabrication lab; unmodelled below grade per brief 1.5).
- **Level 1:** `LMBS 1263` (Bechtel / First Build@Scale Manufacturing Lab), plus `NANO-BIO LAB`, `LASER ADDITIVE LAB`, `ELECTRICAL` and `IDF`.
- **Level 2:** `LMBS 2235` (Engineering Success Center), `LMBS 2246` (Office of Professional Practice).
- **Level 3:** `LMBS 3229`, `LMBS 3239`, `LMBS 3261`, `LMBS 3285` (active-learning classrooms; matches the three main divisible west classrooms + large east classroom on `Plan D`).
- **Level 4:** `LMBS 4247` (senior capstone design studio / teaching lab; matches `Plan E` teaching labs and `ennead_dsc6339`).
- **Level 5:** `LMBS 5281` (School of Nuclear Engineering administrative & lab suite).

No public interior photographs of `LMBS` L3 active-learning classrooms or L5 Nuclear Engineering labs are indexed (`itap.purdue.edu/learning/spaces` 404; NE dedication photo `Kim_Blattners.png` is outside `B317` in Dudley basement). Modelling L3/L5 furniture from the explicit table/bench symbols drawn on BSA Plans D and F with the complex's documented `2×2` acoustic/exposed ceilings, carpet/concrete floors and blue/wood accents is fully consistent with all available evidence.

### 4. North Lobby & L2 Maple Box detailed verification (`Plan B/C` + `bsa_n290` / `ennead_int0028` / `purdue_ie_lightsout`; REQ 11)

Measured on `plan_BC_north_lobby_grid.jpg` (`PLAN_CAL` model frame, `±0.15 m`) and high-res `bsa_n290` (`2560×1707`):

- **High-bay north glass wall (`y ≈ 26.45 m`, zero doors):** short solid west pier return `x = -3.83..-3.15 m`, then **8 equal glass lites (`~1.41 m` module; mullions at `x ≈ -1.75, -0.35, 1.05, 2.45, 3.85, 5.25, 6.65 m`)** to the **east jamb at `x ≈ 8.15 m`** (aligned with `FID 433 v12` `x = 8.403 m`; `r02`'s jamb at `9.0` and door at `7.6–8.8` are superseded — `Plan B`, `purdue_ie_l1_cad_plan` and `purdue_ie_lightsout` all confirm **no door** in this glass wall; refined `1.41 m = 238 px -> 168.8 px/m` gives white knee-wall sill `0.60 ± 0.03 m` and white transom bar `4.07..4.17 m`).
- **Open L1 lobby under the L2 box & wood-slat portal:** `Plan B` shows **no enclosed room on L1** under the L2 box (`x = 2.5..10.75, y = 27.8..31.85 m` is open lobby). The frontal (north-facing) fluted vertical wood-slat wall sits at **`y ≈ 26.65 m`** (`~0.20 m` north of the glass line) from **`x = 8.15 m` to `x = 11.50 m`** (with horizontal dark reveals at `z ≈ 1.02` and `2.38 m`), under a recessed slatted wood soffit (`z ≈ 3.10–3.25 m`, spanning `x = 8.15..11.35, y = 26.65..31.85 m`). On the east, `x = 10.75..11.35, y = 27.75..31.85 m` has 2–3 stair risers between the lobby and the NE stair landing (`x = 11.35..16.3 m`), while a solid wall along `y = 27.75 m` (`x = 10.75..13.85 m`) bounds the north side of the east-corridor passage.
- **Ramp & white guardrail:** ramp passage `y = 26.65..27.75 m` (`1.10 m` wide) is flush with the lobby floor at **`x = 3.95 m`** and slopes down ~`0.08–0.12 m` eastward across `x = 3.95..5.8 m` *(keep `min_z >= 0.0` in Blender per brief 1.5 `sp_render` constraint)*. The white square-tube guardrail runs along **`y ≈ 27.73 m` from `x = 3.95 m` to `x = 10.75 m`** (`6.80 m`), height **`0.88–0.90 m`** with a second horizontal bar `~0.10 m` below the top rail (open below) and **6 post bays at `~1.14 m` spacing** (`x ≈ 3.95, 5.10, 6.25, 7.40, 8.55, 9.70, 10.75 m`).
- **Slatted maple benches:** **3 Nelson-style slatted maple platform benches** on thin angled metal legs at **`y ≈ 27.82..28.29 m` (`0.47 m` deep, `0.39 m` high)**, each **`~1.93 m` long**, placed **end-to-end (touching / `<0.02 m` gap)** from **`x ≈ 4.05 m` to `9.85 m`**.
- **L2 maple-and-glass overlook box (`Plan C`):** spans **`x = 8.05..11.30 m, y = 26.45..32.30 m`**. Its west face (`x = 8.05 m`) is **both**: a solid smooth light-maple spandrel fascia from `z ≈ 3.15 m` to `z ≈ 4.85 m` carrying the two dark linear HVAC slot diffusers (`bsa_n290` top-left), topped by **interior storefront glazing above `z ≈ 4.85 m`** looking west over the lobby void (`Plan C` mullion line along `x = 8.05 m`, bottom frame edge visible at the top margin of `bsa_n290`).

