# Lambertus Hall: interior layout (second pass, 2026-12-07)

Building: Lambertus Hall (`lambertus_hall`), Purdue Engineering and Polytechnic Gateway Complex, opened 2023. Architects: Ennead with BSA LifeStructures. It houses Polytechnic and Engineering teaching labs, the Bechtel "Build@Scale" high bay, active-learning classrooms, offices and Nuclear Engineering labs.

**Evidence.** The main source is the set of BSA project-story floor plans: PDF image objects 79–86, extracted in the cache, with downscaled copies in `audit/lambertus_hall/second_pass/sources/plan_*.jpg`. The plans give room outlines and colour-coded uses; they show no room numbers except the Nuclear Engineering suite 5281, which appears on the BEP list. Positions are scaled onto the GIS ring (calibration in the [dossier](README.md#plan-calibration-measured)) to ±0.3 m. Interior photos come from Ennead and BSA (`reference_index.json`).

**Confidence labels.**

| Label | Meaning |
| --- | --- |
| **plan** | measured from the BSA plans |
| **photo** | confirmed in an interior photo |
| **estimate** | inferred from building type, plan colour or convention |

All heights are estimates (see the levels table).

## Levels and floor-to-floor heights (estimate, ±0.5 m)

| Level | Floor z (m) | Floor-to-floor (m) | Notes |
| --- | --- | --- | --- |
| Basement | ≈ −4.5 | 4.5 | plan A; below grade, not modelled (see "Below grade") |
| L1 | 0.0 | 4.4 | high-bay floor; double height to the L3 slab in the high bay |
| L2 | 4.4 | 4.0 | slab only outside the high-bay and lobby voids |
| L3 | 8.4 | 4.0 | |
| L4 | 12.4 | 3.8 | |
| L5 | 16.2 | 4.1 | |
| Roof | 20.3 | | parapet top 21.5 |

The slab edges line up with the exterior transoms and spandrels: west bay transoms at 8.4 and 12.4, and the brick band 15.1–16.7 in front of the L5 slab. The L2 slab stops short of the west glazing because the high bay and the lobby are double height behind it. No slab crosses a window except where the real building does so: the L3 and L4 slab edges sit behind the spandrel transoms of the tall west bay, which is the real condition (a tall curtain-wall bay spanning L2–L4).

## Circulation (plan)

- **Corridor.** A north–south corridor along the east band of rooms (x 16.6..21.9) on every level. Its west side moves from level to level (plan):
  - L1–L2: x ≈ 13.8..16.54 (glass high-bay wall on L1, office strip on L2)
  - L3: x 13.2..16.54, open on its west side to a lounge strip x 10.74..13.2 in front of the classrooms
  - L4: a narrow corridor x 14.85..16.54, plus an inner corridor x 0.42..2.12 (y 2.19..27.73) and a cross corridor y 27.73..29.29 that runs from the west glazing (it ends on exactly one lite of the north bay) to the east corridor and the stair door
  - L5: west side at x 13.0 south of y 8.6, then 12.9 (y 8.6..13.5, door y 10.1..11.1), a jog at y 13.5 to 13.8 (y 13.5..19.75), 13.6 (19.75..26.17) and 14.15 at the north classroom, whose east wall meets the north slot glazing (x 12.6..15.7) on its mid mullion (x 14.15), as on plan F
- **Service cores (grey on the plans; restrooms and shafts, estimate of use).** Two per level beside the corridor: L1 x 11.0..13.6 at y 4.5..8.0 and −9.0..−5.5; L3 x 10.74..13.13 at y 5.3..8.5 and −11.6..−9.0; L4 x 11.0..14.78 at y 4.6..8.5 and −10.5..−6.4; L5 x 10.6..12.93 at y 5.2..8.3 and −10.6..−7.6 (plan). Modelled as hollow grey rooms (four walls, a lid at the ceiling, a closed door leaf on the corridor face; on L1 on the north / south face), so section cuts show an enclosed room; furniture keeps clear of them. On L4 and L5 the corridor wall has a door opening in front of each core door.
- **NE stair.** An enclosed brick stair core at x 16.3..20.1, y 26.0..32.2 serves all levels.
- **Shafts.** Vertical shafts sit at x 17.4..18.4, y 7.6..8.6 and y −10..−9 (X-boxes on the plans). The west piers hold shafts too (y 14.3..19.5, −9.65..−4.2, −33.55..−27.6, x wall..−2.5); rooms stop at x −2.43 there.
- **Main feature stair.** The yellow SAFTI fire-rated glass stair and the open yellow feature stair (BSA N286/N288, Ennead 0004, SAFTI photos) lie in the **hinge**, inside Dudley Hall's GIS polygon (FID 432) south of the party line. They belong to Dudley's asset and are **not modelled** in Lambertus. Lambertus uses the NE stair plus the hinge connections at the south end.
- **Elevators.** In the hinge and in Dudley (estimate from the plans). Not modelled.

## Level 1 (plan, with photo checks)

| Space | Extent (local m) | Label | Modelled as |
| --- | --- | --- | --- |
| **Build@Scale high bay** | x −3.4..12.6, y −27.6..26.3, double height to 8.4 | plan, photo (BSA N248/N266/N290, Ennead DSC_6866/6919) | polished concrete floor; yellow 5-ton bridge crane on runway beams; trolley; 4 machine cells with yellow safety bases; workbenches |
| Lab support rooms and workstations | x 9.7..12.6 along the bay; grey cores at x 11.0..13.6, y 4.5..8 and −9..−5.5 | plan | low partitions and benches |
| North lounge (orange) | x −3.4..2.7, y 26.8..32.5 (double height with L2) | plan, photo (BSA N283/N284) | lounge seating, wood-slat wall |
| North lobby | x 2.7..12.5, y 26.3..32.6, with benches | plan, photo (N277) | benches, wood wall |
| Vestibule and meeting room | NW projection | plan | glass vestibule; meeting-room table |
| South labs | x −3.4..12.6, y −34..−27.6 | plan | lab benches |
| East rooms | orange meeting rooms y 12..26; service/loading room y −10..8 (east door, canopy); rooms y −34..−15 | plan | partitions and tables |
| Glass corridor wall into the high bay | x ≈ 12.6–13.8 | photo (Ennead 0028, BSA N290) | glass partition with a wood-clad base |

## Level 2

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| High-bay void | x −3.4..10.6, y −27.6..26.4 | plan | no slab |
| Lobby and lounge void | x −3.4..7.8, y 26.4..32.6 | plan | no slab; white rail at the overlook |
| Catwalk and mezzanine edge | along the east side of the high bay at L2 (x ≈ 10.6..12.6) | plan, photo (green grating and green rails in BSA N248/N266, Ennead DSC_6866) | green grating walkway with green rails |
| Offices | x 10.6..14 and the east band (partitions at y 23.3, 17.1, 5.2, −0.6, −6.6, −18.5, −24.8, −31.2) | plan | partitions, desks |
| Meeting rooms | x 7.8..16, y 26.5..32.6 | plan | tables |
| South lounge (orange) | x −2.6..10.6, y −34..−28 | plan, photo (BSA N299 lounge) | lounge chairs |

## Level 3: active learning (plan D)

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| Three large active-learning classrooms with operable partitions | corridor-side wall x 10.67; S y −33.6..−15.3 (track y −21.05), M y −9.7..8.6 (track −3.2), N y 14.15..32.4 (track 26.171); each track meets the west wall on a mullion or brick | plan | grids of table groups, teaching wall and display on the corridor side, operable-partition track and stack, two doors per room (door positions estimate) |
| Classrooms in the notches (dark blue) | x −2.3..13.2, y −15.3..−9.7 (teaching wall on the south partition, the core takes its NE corner) and 8.6..14.15 | plan | table groups, display |
| Lounge strip | x 10.74..13.2, open to the corridor; nine seating groups between the cores and doors | plan, photo (BSA N292 study nook) | facing sofas, low tables, pendants |
| Service cores | x 10.74..13.13, y 5.3..8.5 and −11.6..−9.0 | plan (use estimate) | hollow grey rooms, door leaf to the corridor |
| East band | y −33.6..−28.0 office; −28.0..−21.6 meeting room; −21.6..−15.2 office; study alcoves in the notches (−15.2..−9.7, 8.7..14.15); a large classroom y −9.7..8.7 (dark blue); conference room 14.15..20.4; meeting rooms 20.4..23.15 (dark blue) and 23.15..26.0 (orange) | plan | desks, meeting tables, an 8-seat conference table, table groups and teaching wall, study benches |

## Level 4 (plan E)

| Space | Extent | Label | Modelled as |
| --- | --- | --- | --- |
| North office row | y 29.29..32.4, dividers x 0.773 / 5.307 (mullions), 8.33 (jamb), 11.35 (brick) | plan | desks |
| Open meeting area at the stair door | x 11.42..16.47, y 29.29..32.4 (behind the north slot glazing) | plan | commons table |
| West office column | x wall..0.42, breaks 2.19 / 5.24 / 8.6 / 14.15 / 17.2 / 20.2 / 23.06 / 27.73; the notch room is a meeting room | plan | desks, meeting table |
| Conference room | x 5.9..14.85, y 20.2..27.73 | plan, photo (BSA N298 meeting room) | 14-seat table, display |
| Two small offices | x 2.12..5.9, y 20.2..23.9 and 23.9..27.73 | plan | desks |
| Meeting room | x 11.0..14.85, y 16.6..20.2 | plan | meeting table |
| Open workstations | x 2.12..11.0, y 14.37..20.2 and 2.19..10.0 (open to the inner corridor) | plan | desk grids |
| Lounge | y 10.0..14.37, open to the east corridor through a wide opening | plan | three sofa groups |
| Lab support room (blue) | x 11.0..14.85, y 2.19..4.6 | plan (use estimate) | storage rack |
| Teaching labs | y −4..2.19 split at x 5.5; y −15.3..−4 split at x 7.2 (connecting door; the core sits in the east lab) | plan | benches, fume hoods (estimate) |
| Large classroom | x wall..14.85, y −27.3..−15.3 | plan | table groups, display |
| Small labs | y −33.6..−27.3 split at x 9.45 | plan | benches, fume hoods |
| East offices; study alcoves in the notches | east band, breaks −31.1, −24.8, −18.5, −15.2, −9.7, −3.75, 2.475, 8.7, 14.15, 17.05, 20.4, 23.15, 26.0 (each on a pier between punched windows) | plan | desks, benches |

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

1. **Build@Scale high bay** (L1–L2 double height, about 930 m²). Yellow bridge crane, runway beams, green catwalk with rails, glass walls to the corridor, polished concrete floor, exposed ceiling, linear LEDs (photos).
2. **North double-height lobby and lounge.** Wood-slat volumes, benches, white overlook rail at L2 (BSA N277/N283/N284, Ennead DSC_4994).
3. **L3 active-learning classrooms.** Large rooms with group tables (plan).
4. **L4 conference room and offices** (plan, BSA N298).
5. **L5 Nuclear Engineering labs** (plan, BEP).
6. **NE stair** (plan).

## Materials and lighting (photo-based where possible)

| Surface | Finish |
| --- | --- |
| Floors | polished grey concrete (high bay, corridors, labs); carpet tile in offices and classrooms (estimate) |
| Walls | white gypsum; wood-slat and wood panels at the lobby and the corridor-to-high-bay walls (photo); glass partitions with dark frames (photo) |
| Ceilings | exposed structure and services painted white or grey in the high bay (photo); acoustic panels in classrooms (estimate) |
| Lights | linear LED pendants and recessed panels (photo); emissive panels kept at moderate strength so that exterior renders do not blow out |
| Steel | yellow crane, green catwalk grating and rails, white rails at overlooks (photo) |

## Estimates and uncertainties

- Furniture positions and counts are estimates following the plan room outlines and uses.
- Floor-to-floor heights are anchored within ±0.15 m to the measured West facade spandrels and brick shelf-angle joints (`README.md` split-research section).
- The basement (`LMBS B257` fabrication lab and mechanical/teaching rooms) is not modelled (see "Below grade" above).
- Room uses come from the BSA plan colours and the Purdue IE Level 1 CAD floor plan (`purdue_ie_l1_cad_plan.jpg`).

---

## Split-research evidence additions (2026-12-07; verified for r02+)

*(Note: the level tables above describe the `r01` asset as built so `review_r01` evaluates `r01` against its matching documentation. Once `r02` is built to its official SHA, the `"Modelled as"` rows will be updated per `REQ 6` alongside the verified evidence below.)*

### 1. Verified interior photo attribution across the Gateway Complex (REQ 3)

Cross-matching window mullions, exterior campus sightlines through glass, ceiling baffles, and column/atrium geometry against full-complex BSA Plans B–E (`audit/lambertus_hall/second_pass/reference_index.json`) resolves every ambiguous interior photo:

- **Confirmed inside Lambertus Hall (`LMBS`):**
  1. **Build@Scale High Bay (`LMBS 1263`, L1–L2) & L1 East Corridor:** `bsa_n248`, `bsa_n266`, `bsa_n290`, `ennead_6866`, `ennead_6919`, `ennead_dsc5014`, `ennead_int0001`, `ennead_int0028`, plus newly added `purdue_dedication_highbay_0067`, `purdue_ie_lightsout` and `purdue_ie_airobotics`.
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

