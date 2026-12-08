# Stewart Center (`stewart_center`): second-pass review r01

Independent second-pass visual review, **primary**, exterior and interior. This report is generated from `result.json` (written by `evaluator.py`) plus the reviewer's notes; `result.json` in this folder is the authoritative record.

| Field | Value |
| --- | --- |
| Building | Stewart Center (`stewart_center`), README second-pass rank 16 |
| Revision | r01 |
| Review type / mode | primary / exterior_and_interior |
| Asset | `modular/buildings/stewart_center.blend` (collection `Asset_stewart_center`, root `AssetRoot_stewart_center`, scene `Building_stewart_center`) |
| Expected SHA-256 | `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436` |
| SHA-256 in result.json | `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436` |
| SHA-256 re-checked when this report was written | `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436` (2026-12-08T02:05:03Z) - unchanged |
| Reviewer | Independent second-pass visual review agent (Stewart Center independent reviewer r01, conversation 17d1c53d-bc51-40a4-a6a5-b2c4ae098a39) |
| Reviewed at | 2026-12-08T02:00:03Z |
| Acceptance threshold | 9.5 (threshold_approval copied verbatim from buildings.json into result.json) |

## Verdict

- **Exterior (official score): 6.60 / 10 - not accepted.** Below the 9.5 threshold; failed gate: `no_unresolved_material_discrepancy`.
- **Interior: 7.30 / 10 - not accepted** (below 9.5).
- `accepted`: false; `interior.accepted`: false; `overall_accepted`: false; `valid`: true (the asset SHA did not change during the review).

## Scores

| Rubric | Criterion | Max | Awarded | Deducted | Deductions |
| --- | --- | ---: | ---: | ---: | ---: |
| Exterior | Windows and openings | 3.0 | 1.60 | 1.40 | 11 |
| Exterior | Signature architecture | 2.5 | 1.85 | 0.65 | 4 |
| Exterior | Proportions, massing and roof | 2.0 | 1.55 | 0.45 | 5 |
| Exterior | Materials and colour | 1.5 | 0.85 | 0.65 | 4 |
| Exterior | Consistency across views | 1.0 | 0.75 | 0.25 | 1 |
| Exterior | **Total** | **10.0** | **6.60** | **3.40** | |
| Interior | Floor levels and slabs agree with openings and floor counts | 3.0 | 2.35 | 0.65 | 2 |
| Interior | Layout follows evidence (estimates plausible, consistent and labelled) | 3.0 | 2.35 | 0.65 | 5 |
| Interior | Signature interior spaces | 2.0 | 1.35 | 0.65 | 4 |
| Interior | Interior materials, ceilings and lighting; nothing wrong through glazing | 2.0 | 1.25 | 0.75 | 8 |
| Interior | **Total** | **10.0** | **7.30** | **2.70** | |

Scores are unrounded sums of the awarded points (stored to 6 decimals in `result.json`); each criterion's award equals its maximum minus its listed deductions.

## Findings and required corrections (most visible first)

### Exterior

1. **[high] All faces and roof: junction seams.** Solid black vertical stripes at wall junctions (both pavilions, West Foyer block and piers, east-side junctions, black squares at pavilion pier tops) and a ~52 x 4.4 m black band plus two black squares on the roof deck; caused by coplanar duplicate faces (wall end caps coinciding with adjacent outer faces; overlapping STW2_RoofDeck_Membrane slabs at z 16.0).
   - *Required correction:* Remove every coplanar twin: stop each side/return wall box 5-10 mm short of the adjacent outer face (or boolean-union the boxes and delete the interior faces) at the probe locations listed under consistency; merge or offset the overlapping deck slabs (X -38..14, Y -23.6..-19.2; pavilion decks Y -42.3..-40.2) so one top face remains. Re-render south, eye_south, northeast and roof to prove no black stripes remain.
2. **[high] South face: both pavilions (1H17 SW, 1H16 SE).** Each of the 6 bays has a 3-light lower grid with no door articulation or transom, a limestone band and a 3-light upper grid; 3F windows are 3-light.
   - *Required correction:* Per bay: a pair of light-framed glazed double doors z 1.1-3.1 under a 2-light transom 3.2-4.4, a light-grey ribbed spandrel 4.4-6.0 and 2-light upper glazing 6.0-8.1; 3F windows 2-light (2-2-2), per pulibraries_150_pavilions_crop and pmu_stewart_1_se_drone.
3. **[high] All glazing: frames and spandrels.** Frames and mullions are dark bronze (Stewart2_Bronze #4d463f, metallic) and spandrels a charcoal metallic wave texture.
   - *Required correction:* Off-white/silver frames and mullions (about #d8d8d2, low metallic) on the post-1958 glazing; reddish-brown vertically ribbed spandrels (about RGB 166,118,92) on the main and east bays; light-grey ribbed spandrels on the pavilions.
4. **[high] North face: NE entrance (north end of the NE block).** Invented enclosed limestone porch with a tile hip roof (X 30.15..41.8, to Y ~37.7, z to 8.4) hiding the real entrance and the X 39.2 bay.
   - *Required correction:* Delete the porch block and its roof; model the open +1.1 landing, steps and the E-W ADA ramp with dark pipe rails in front of the limestone ground storey, 2 pairs of white glazed double doors with transoms at X 30.5..34.2, narrow windows at X 28.5 and 35.5, and the X 39.2 bay (pced_academy_park_stew_ne, LiDAR <= 1.2 m).
5. **[medium] West face: West Foyer entrance.** One continuous limestone portal with narrow piers, a 4 x 3 upper grid, a plain grey transom strip and one flight of steps.
   - *Required correction:* Three separate deep limestone frames set in brick with brick between, each with a 4 x 2 upper grid, an ornamental grille band at transom level and its own flight of steps (ea_1324, ea_1331, pced_stew_clean).
6. **[medium] West face: third-floor setback windows.** X -57.5 setback has 5 narrow windows at a 6 m pitch; the X -43.4 window is missing.
   - *Required correction:* Exactly 3 wide (~3.2 m) 3-light windows at Y -2.6, -9.8, -17.2 with blank brick at both ends; add the 3-light window on X -43.4 at Y ~-29.8 (pced_stew_clean, pmu_plan_third).
7. **[medium] North face: service-yard walls.** Loeb north wall has 3 blind 3F windows and 2 doors; fly-tower north wall has a 3.8 m door, 2 windows and a pad; scene-shop door 3.8 m; main north wall 3 of 6 windows per floor.
   - *Required correction:* Loeb north wall: 3 double egress doors at X -63.2, -59.5, -41.5 and no windows; fly-tower north wall blank brick; scene-shop door ~1.8 m at X ~-17.8; main north wall (Y ~14.2) 6 windows on 2F and 3F at X -12.5, -8.5, -0.5, 2.8, 6.2, 9.5 (pmu_plan_first/second/third).
8. **[medium] Roof: NE block, fly tower and decks.** No dormers on the NE block; no fly-tower skylight; NE court ~5 m too far north; north-centre tile roof is a ring round a flat top; west-wing and scene-shop decks light instead of dark; tile flat and too light.
   - *Required correction:* Add the 13 dormers on the NE block hips and the ~4 x 12.5 m six-panel fly-tower skylight; move the NE court south and narrow the south hip; make the north-centre tile roof a narrow E-W hip band; dark ballast on the west-wing and scene-shop decks; darker reddish-brown barrel tile with visible relief (indiana_ortho_2023_leafoff, wm_hawkins_se_oblique).
9. **[medium] South face: Welcome Center video wall seen through glazing.** STEW_Welcome_Screen (Stewart_Screen_Emissive, emission 4.0 white) blows out to a white panel in the east section's 1F middle bay.
   - *Required correction:* Lower the emission to 0.3-0.6 or use a dark image texture (the real wall reads dark from outside); check the HSSE laptop screens that share the material.
10. **[low] East face: 1H15 entrance, 1913 south end pavilion, NE sashes.** 1 pair of doors at 1H15; 4 plain openings without gable trim or arched window on the 1913 south end pavilion; dark single-light NE sashes.
   - *Required correction:* 2 pairs of doors at 1H15 (oep_stew_1f_se_aed_plan); 3 openings at Y -4.2, -10.2, -16.2 with the limestone gable trim (Y -14.6..-5.8) and the tall arched 2F/3F window (ea_lib_1904, ea_lib_780_plan_1913); white multi-pane sashes.
11. **[low] South face: Fowler service door.** Single 1.0 m glazed door at X -67.5.
   - *Required correction:* Out-swinging solid double service door ~1.8 m wide (oep_stew_130a_aed_plan, ea_1332).

### Interior

1. **[high] Interior: Loeb lobby upper floor.** No +5.2 2H10 upper balcony lobby slab and no +9.0 rooms 330/328/331; the lobby is a full-height atrium behind the 6 square third-floor windows; leftover Loeb_Balcony_Seats_1-3 boxes stand on the lobby floor.
   - *Required correction:* Build the continuous 2H10 slab at +5.2 (Y 8.0..37.0) with its curved west edge and the NW/SW dog-leg stairs (1S07/2S07, 2S06), and enclosed +9.0 rooms 330/328/331 behind the 6 square windows (pmu_plan_second/third, interior_layout.md lines 33, 57). Delete Loeb_Balcony_Seats_1-3.
2. **[high] Interior: Theatre.** 300 burgundy seats in 12 E-W rows facing a white board on the north wall; flat wood ceiling bands, white walls.
   - *Required correction:* Turn the room to face west: wide 16:9 screen on a matte black front wall over an oak wainscot at X ~12.8, 9 tiered rows of ~165-185 dark taupe seats stepping down E to W, an accessible ramp with a black pipe rail along the north wall, entry from the east pre-event lobby; a matte black open plenum with faceted diamond/trapezoid warm-wood clouds and round downlights, oak angled side panels with 5 vertical LED coves (wa_theater, interior_layout.md line 47).
3. **[high] Interior: West Foyer.** Mural is a blank dark panel; one perimeter soffit instead of the stepped coffers; plain grey north wall with one small doorway; grey tile floor and plain lower wall.
   - *Required correction:* Give the ~17.7 m east-wall mural a muted multi-colour figure field (procedural or packed texture), build the deep stepped coffered ceiling, and model the north wall as full-height vertical wood panelling with two pairs of glazed double doors under the stainless 'LOEB PLAYHOUSE' canopy (z ~3.2) and the wall clock (z ~5.7); light terrazzo floor with dark square inserts and a ~3 m light marble lower wall (ea_1350, ea_1352, ea_1355).
4. **[medium] Interior: fourth/attic level (STEW 462).** No 4th-floor level or room above the third floor; the attic under the hip roof is empty.
   - *Required correction:* Model Room 462 (Archives and Special Collections) at +12.6 in the central HSSE zone with striped olive/grey carpet, dark wood display cases, cream walls and a 2x2 ceiling (hsse_3d_map_2021, libblog_hsse_asc_sheet, interior_layout.md line 77), or correct the dossier if it is dropped.
5. **[medium] Interior: Welcome Center (STEW 102).** Open room without offices 102A-E and the conference room; beige striped floor, plain walls, dark desk, blown-out white video wall.
   - *Required correction:* Add offices 102A-E and the conference room (pmu_plan_first, oep_stew_1f_se_aed_plan); black/gold/grey chevron carpet, light-maple wood-slat walls with gold graphics, light-maple Boilermaker Station desk with a white top, video wall emission 0.3-0.6 or a dark texture (pt_welcome_5114/5070/5128).
6. **[medium] Interior: HSSE Library.** Legacy navy rug, light-brown floor and banker's lamps; iDesk and angled study alcoves missing.
   - *Required correction:* Grey/taupe carpet tiles, 2x2 white acoustic ceiling with 2x4 troffers, cream drywall with teal/wood accents; add the canted iDesk at the west and the angled N/S study alcoves (libblog_hsse_asc_sheet, hsse_3d_map_2021, interior_layout.md line 39).
7. **[medium] Interior: Loeb Playhouse house.** Rear rows read as continuous bands and front rows as jumbled cubes; plain balcony fascia; unlit coves; flat grey proscenium side panels.
   - *Required correction:* Regular individual seats with visible gaps on every curved row and clear radial aisles; detailed balcony fascia; lit ceiling coves; tall perforated grilles beside the proscenium (pced_loeb_IMG_9719, ea_1359, conv_loeb_house).
8. **[medium] Interior: South entrance lobby 1H21.** The four freestanding columns are missing.
   - *Required correction:* Add four square columns clad in warm beige veined marble with dark reddish-brown bases at X ~30.8 / 39.2 x Y ~-44.2 / -35.2 (pmu_plan_first, interior_layout.md line 45).
9. **[medium] Interior: Main corridor.** Plain grey floor and plain white wainscot.
   - *Required correction:* Terrazzo with dark grid strips and a light marble wainscot (ea_1344, interior_layout.md line 41).
10. **[low] Interior: Ringel Gallery and Trustees Room 326.** Ringel: pinkish floor, yellow panels, invented stepped stub walls. Trustees: brick and dark wood walls, cube stools.
   - *Required correction:* Ringel: one open white drywall gallery with light oak/maple strip floor and white pedestals (ringel_gallery_pyp6). Trustees: smooth off-white painted walls, grey/taupe carpet tile, boardroom chairs, cherry/walnut podium and cabinets (bot_stew326_trustees_2024, interior_layout.md line 69).
11. **[low] Interior: finishes on exterior walls, Admissions, Fowler.** Exterior brick on the inner faces of exterior walls in finished rooms; Admissions columns plain white; Fowler small downlights and plain wainscot.
   - *Required correction:* Plaster/drywall inner lining on exterior walls in finished rooms; stone-clad Admissions columns with dark marble bases; large round Fowler ceiling diffusers and a wood-slat wainscot (wa_admissions_desk, pced_fowler_IMG_0953).
12. **[low] Interior: NE (1913) block first floor.** Generic round tables and central stacks.
   - *Required correction:* Central corridor and vestibule, NW stacks and partitioned Registrar/Bursar offices per pmu_plan_first.

## What still separates each score from 10

### Exterior: 6.60 / 10 (3.40 points short; acceptance needs 9.5)

Grouped by defect, largest and most visible first. Each group adds up deductions taken under several criteria.

| # | Defect group | Points | Criteria (points) |
| --- | --- | ---: | --- |
| 1 | Window frames dark bronze and spandrels charcoal on every face; the photographs show off-white/silver frames, reddish-brown ribbed main/east spandrels and light-grey ribbed pavilion spandrels | 0.55 | materials 0.40 + 0.15 |
| 2 | South pavilions (1H17, 1H16): wrong bay subdivision (3 lights over a door panel and no transom, 3-light uppers, limestone band instead of the light-grey ribbed spandrel, 3-light 3F windows instead of 2-2-2) | 0.50 | windows 0.30 + 0.10, signature 0.10 |
| 3 | Invented enclosed porch with a tile roof at the NE entrance (north end of the NE block); the evidence shows an open landing, steps and an E-W ramp in front of the limestone ground storey with 2 pairs of white doors | 0.50 | windows 0.15, signature 0.25, massing 0.10 |
| 4 | West face: one continuous limestone portal at the West Foyer instead of three separate deep frames set in brick; 5 narrow third-floor setback windows instead of exactly 3 wide ones; missing X -43.4 window | 0.45 | signature 0.20, windows 0.20 + 0.05 |
| 5 | Black junction stripes on the walls (coplanar duplicate faces) and a ~52 x 4.4 m black band plus two black squares on the roof deck (overlapping coplanar deck slabs) | 0.35 | consistency 0.25, massing 0.10 |
| 6 | Roof: 13 NE-block dormers missing, fly-tower skylight missing, NE court misplaced, flat light tile, light membrane where the decks are dark ballast | 0.35 | massing 0.15 + 0.05 + 0.05, materials 0.05 + 0.05 |
| 7 | North service-yard walls: invented Loeb and fly-tower openings, 3 of 6 windows per floor on the main north wall (half weight: plans, orthophotos and LiDAR only) | 0.30 | windows 0.30 |
| 8 | East face: 1913 south end pavilion (4 plain openings, no gable trim or arched window), 1H15 with 1 of 2 door pairs, dark single-light NE sashes | 0.30 | windows 0.10 + 0.05 + 0.05, signature 0.10 |
| 9 | Fowler service door (single glazed door instead of a solid double door); Welcome Center video wall blown out white through the south glazing | 0.10 | windows 0.05 + 0.05 |
| | **Total** | **3.40** | |

Fixing groups 1-5 (2.35 points) would bring the exterior to 8.95. Reaching 9.5 also needs at least 0.55 of the 1.05 points in groups 6-9. Groups 1, 2 and 5 show in every south and oblique view, and those are the faces the references cover best.

### Interior: 7.30 / 10 (2.70 points short; acceptance needs 9.5)

| # | Defect group | Points | Criteria (points) |
| --- | --- | ---: | --- |
| 1 | Legacy finishes in documented rooms: HSSE, Welcome Center, main corridor, Ringel Gallery, Trustees Room 326, Admissions columns and floor, exterior brick on the inner faces of exterior walls | 0.70 | materials 0.15 + 0.15 + 0.10 + 0.10 + 0.10 + 0.05 + 0.05 |
| 2 | Theatre faces north with 300 seats in 12 rows and white finishes; the plan and photograph show it facing west with 9 rows of ~165-185 dark taupe seats, a black open plenum with wood clouds and oak side panels | 0.50 | layout 0.30, signature 0.20 |
| 3 | Loeb lobby: no +5.2 upper lobby slab (2H10) and no +9.0 rooms 330/328/331; three leftover crimson boxes on the lobby floor | 0.45 | levels 0.40, layout 0.05 |
| 4 | West Foyer: blank mural, single soffit instead of the stepped coffered ceiling, plain grey north wall (no wood panelling, double doors, LOEB PLAYHOUSE canopy or clock), grey tile floor and plain lower wall | 0.30 | signature 0.25, materials 0.05 |
| 5 | Fourth/attic level: Room 462 (Archives and Special Collections) not modelled although the dossier says it is | 0.25 | levels 0.25 |
| 6 | Partitions missing in documented rooms (Welcome 102A-E, Admissions offices, HSSE iDesk and alcoves, invented Ringel stub walls); 1H21 columns missing; generic NE-block layout | 0.30 | layout 0.15 + 0.10 + 0.05 |
| 7 | Loeb house simplified (seat rows, balcony fascia, unlit coves, flat grilles); Fowler diffusers and wainscot | 0.20 | signature 0.15 + 0.05 |
| | **Total** | **2.70** | |

Fixing groups 1-5 (2.20 points) would bring the interior to exactly 9.50. Groups 6 and 7 (0.50 points) would give it a margin.

## Window and opening counts

Full table: `audit/stewart_center/second_pass/review_r01/window_counts.md` (and `window_counts.json`). 36 facade/floor rows, 16 match outright.

- **South:** bay counts match on all 17 bays per storey (8 main + 3 + 3 pavilion + 3 east). Both pavilions have the wrong subdivision on every floor (see group 2 above). The main section's 1F, 3F and the east section match; the main 2F matches by count but not by spandrel colour.
- **West:** the Loeb lobby entrance (7 lights), the 6 square 3F Loeb windows, the 3 West Foyer bays and the 3 + 2 pier windows match. The main-block setback has 5 narrow windows at a 6 m pitch where the evidence has exactly 3 wide ones; the X -43.4 window is missing.
- **East:** the south wing (3 per floor), the storage window, the NE neck and the NE north wing (5 per floor) match. 1H15 has half the door leaves; the 1913 south end pavilion has 4 plain openings where the evidence has 3 with a gable trim and an arched window.
- **North:** the stacks-wing north end (3 bays), the blank 3F wall over the scene shop, the loading bay and the dock match. The Loeb and fly-tower walls carry invented openings, the main north wall has 3 of 6 windows per floor, and the porch block replaces the NE entrance and hides one of the 3 bays of the NE wing north end.

## Reference coverage

Full record: `audit/stewart_center/second_pass/review_r01/viewpoint_coverage.json`.

- South, west and roof: fully covered (modern colour drone and ground photographs, near-orthographic historic photographs, AED and PMU plans, two leaf-off orthophotos, LiDAR). No point reduction.
- North: partial. The NE entrance is covered by a modern colour ground photograph (`pced_academy_park_stew_ne`), but the west and central service yard has no frontal photograph, so those wall deductions are taken at about half weight.
- East: partial. No modern frontal photograph of the NE (1913) block east face; those deductions are moderated.
- Interior: every signature space has at least one photograph or plan (Loeb house and stage, Loeb lobby, Fowler, West Foyer, HSSE, Room 462, Ringel, corridor, Admissions/1H21, Welcome Center, Theatre, Trustees 326). The upper-floor meeting rooms are plan-only; plausible labelled estimates there were not deducted.
- My own searches (two queries, listed in the coverage file) found nothing usable beyond the indexed references.

## Method

1. Checked the asset SHA-256 against the expected value before starting; copied the `.blend` to my cache folder and did every render and probe on that copy through `run_blender.py --building stewart_center` (Cycles CPU). No `.blend` was saved.
2. Fresh open of the copy (`inspect_r01.json`): collection, root transform, bounds, linked libraries, image datablocks, materials and the full object list (1121 objects).
3. Rendered the shared 13-view `sp_render` set on the copy, plus my own views: orthographic elevations (N, E, W and the south face in two halves), obliques, a roof orthographic, approximate matches to the key photographs (`match_*`), glazing close-ups, X and Y cutaway sections, first/second/third-floor plan cuts and interior views in every signature space.
4. BVH facade scan of the copy (`probe_out.json`): rays at 22 heights in 0.05 m steps along every face, with glass identified by material, to count windows and doors; checked against the renders.
5. Seam probe (`seam_probe_out.json`): located the coplanar duplicate faces behind each black junction stripe. Roof probe (`analyze_roof_out.txt`): identified the top surface in the black roof band (overlapping `STW2_RoofDeck_Membrane` slabs at z 16.0).
6. Material probe (`mat_probe_out.json`, `mat_table.txt`): base colours, metallic and emission of the frame, spandrel, tile, deck and screen materials.
7. Built reference | render comparison sheets for every face, the roof, the plans and each interior space, and checked every dossier and change-log claim I relied on against the model (object list, sections, plan cuts) rather than taking it on trust.

Probe and render files are in `C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/`.

## Dossier and change-log statements contradicted by the model or the photographs

- `viewpoint_log.json` describes `pmu_stewart_1_se_drone` with "dark charcoal" spandrels, "dark" doors and "3-3-3 / 2-3-2" pavilion windows. The photograph (and the refined README 4.1 and 6) show reddish-brown ribbed main/east spandrels, light-grey ribbed pavilion spandrels, light-framed doors and 2-2-2 pavilion third-floor windows. The model's charcoal spandrels and 3-light pavilion windows match the outdated description, not the photograph.
- `interior_layout.md` lines 27 and 77 say Room 462 is modelled at +12.6. My sections (`sec_rv_y-10`, `sec_hsse_x-27`, `sec_rv_x-52`) and the object list show an empty attic.
- `interior_layout.md` lines 25, 57 and 92 record the +5.2 `2H10` upper lobby, its NW/SW stairs and the +9.0 rooms 330/328/331 as plan evidence. r01 builds none of them; there is only a ~2.7 m ledge along the house rear wall.
- Theatre: `change_log.md` line 45 (about 300 seats, 12 rows, screen on the north wall) contradicts `interior_layout.md` line 47 (faces west, 9 rows, ~165-185 seats). The change log itself (line 62) marks its version as superseded; the model follows the superseded version.
- `change_log.md` line 39 lists a "lobby with wood-panelled house wall, clock and canopy". The photograph `ea_1355` and `interior_layout.md` line 38 put that panelled wall, the LOEB PLAYHOUSE canopy and the clock on the West Foyer north wall, which my view `int_rv_foyer_north` shows as a plain grey wall with one small doorway.
- `change_log.md` line 64 leaves two artefacts undiagnosed. My probes diagnose both. The blown white rectangle in the east section's first-floor middle bay is `STEW_Welcome_Screen` (material `Stewart_Screen_Emissive`, white emission strength 4.0). The black roof rectangles are overlapping coplanar `STW2_RoofDeck_Membrane` slabs at z 16.0.

## Checked and found correct

These items were checked directly and need no change:

- South bay counts (17 per storey) and the main and east sections' window counts.
- West Loeb face, West Foyer bay count, pier windows, windowless west wing.
- East south wing, storage window, NE neck and north wing counts; north stacks-wing end, loading bay and dock.
- The +5.2 second-floor slabs in both south pavilions are present.
- No roof holes and no voids at the east neck or west Y 0 junctions; the suspected slot gaps were not confirmed.
- The theatre floor is raked (carpet steps from +1.1 down to 0).
- The Loeb house plan cut shows the 3 seat blocks and 2 aisles of the seating map. The aisles are hard to read from the stage; that is covered by a signature deduction.
- Fowler Hall: pink walls, maroon ceiling, centre aisle and west stage.
- The Admissions red/green terrazzo inlay lines.
- Bounds, collection and root identity, portability (no libraries, no images). The Z maximum of 24.0 is above the registry's 22.5 but matches LiDAR (23.3-23.6), so it is not a regression.

## Exterior deductions in full (official rubric)

### Windows and openings: 1.60 / 3.0

- **-0.30** Both south pavilions (SW 1H17 X -40.5..-31.4, SE 1H16 X 28.5..37.1), all 6 bays: the photographs show per bay a pair of light-framed glazed double doors (z 1.1-3.1) under a 2-light transom (3.2-4.4) and 2-light upper glazing (6.0-8.1); the model has 3 lights over a door panel with a dark band at 3-4 and no transom on 1F and a 3-light upper grid on 2F, so the six entrance door pairs (3 per pavilion on the AED plans) cannot be read on the principal facade.
  - Evidence: audit/stewart_center/second_pass/sources/pulibraries_150_pavilions_crop.jpg; audit/stewart_center/second_pass/sources/pulibraries_150_south_1982.jpg; audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/oep_stew_130a_aed_plan.jpg; audit/stewart_center/second_pass/sources/oep_stew_1f_se_aed_plan.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 45 (1H16: 3 pairs of double doors); research/second_pass/buildings/stewart_center/README.md 4.1
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_pavilions.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_se_drone.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_south_1982.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_w.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/match_pmu_stewart_1_se_drone.png
- **-0.10** Pavilion third-floor windows (3 per pavilion) are 3-light 2.0 m units; the photographs show 2-light windows (2-2-2).
  - Evidence: audit/stewart_center/second_pass/sources/pulibraries_150_pavilions_crop.jpg; audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/ea_1328_facade_1958.jpg; research/second_pass/buildings/stewart_center/README.md 4.1
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_pavilions.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_w.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png
- **-0.20** West main-block setback (X -57.5) third floor: 5 narrow (2.0 m) 3-light windows at a 6 m pitch (Y 0, -6, -12, -18, -24); the evidence has exactly 3 wide (~3.2 m) 3-light windows at Y -2.6, -9.8, -17.2 with blank brick at both ends.
  - Evidence: audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/pmu_plan_third.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 72; research/second_pass/buildings/stewart_center/README.md 4.3
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_west_pced.jpg; audit/stewart_center/second_pass/review_r01/sheet_elevations.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_w.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/match_pced_stew_clean.png
- **-0.05** South-wing west setback (X -43.4): the third-floor 3-light window at Y ~-29.8 is missing.
  - Evidence: audit/stewart_center/second_pass/sources/ea_1335.jpg; audit/stewart_center/second_pass/sources/pmu_plan_third.jpg; research/second_pass/buildings/stewart_center/README.md 4.3
  - Render: C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_w.png
- **-0.30** North service-yard walls (half weight: plans, leaf-off orthophotos and LiDAR only, no frontal photograph): the Loeb north wall has 3 blind third-floor windows and 2 doors where the plans show 3 double egress doors and no windows; the fly-tower north wall has an invented 3.8 m service door, 2 windows and a concrete pad where the evidence shows blank brick; the scene-shop egress door is 3.8 m wide instead of ~1.8 m; the main north wall (Y ~14.2) has 3 instead of 6 windows on each of 2F and 3F.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; audit/stewart_center/second_pass/sources/pmu_plan_second.jpg; audit/stewart_center/second_pass/sources/pmu_plan_third.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2018_leafoff.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; research/second_pass/buildings/stewart_center/README.md 4.4; audit/stewart_center/second_pass/review_r01/window_counts.md rows N
  - Render: audit/stewart_center/second_pass/review_r01/sheet_elevations.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_n.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/north.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/northwest.png
- **-0.15** NE entrance (north end of the NE block, Y 30.23): the limestone ground storey with 2 pairs of white glazed double doors and transoms (X 30.5..34.2) and narrow windows at X 28.5 and 35.5 is replaced by an enclosed porch with 1 glazed double door and 3 windows; the porch also hides the X 39.2 bay of the NE wing north end (2 of 3 bays visible).
  - Evidence: audit/stewart_center/second_pass/sources/pced_academy_park_stew_ne.jpg; audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; research/second_pass/buildings/stewart_center/README.md 4.4
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_ne_academy.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_match_ne_academy.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_ne_north.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_n.png
- **-0.10** NE (1913) block east face, south end pavilion (Y -19..-2.6): 4 plain openings per floor (Y -16.8, -12.4, -8.0, -4.2) where the 1913 plan and photographs give 3 (Y -4.2, -10.2, -16.2). Moderated: historic and plan evidence only.
  - Evidence: audit/stewart_center/second_pass/sources/ea_lib_780_plan_1913.jpg; audit/stewart_center/second_pass/sources/ea_lib_1904.jpg; audit/stewart_center/second_pass/sources/ea_lib_1932.jpg; research/second_pass/buildings/stewart_center/README.md 4.2
  - Render: audit/stewart_center/second_pass/review_r01/sheet_elevations.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_e.png
- **-0.05** East entrance 1H15 (Y ~-29.2): 1 pair of doors where the AED plan shows 2 pairs (4 leaves).
  - Evidence: audit/stewart_center/second_pass/sources/oep_stew_1f_se_aed_plan.jpg; research/second_pass/buildings/stewart_center/README.md 4.2
  - Render: C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_e.png
- **-0.05** NE block sashes are dark single-light units; the photographs show white multi-pane sashes.
  - Evidence: audit/stewart_center/second_pass/sources/pced_academy_park_stew_ne.jpg; audit/stewart_center/second_pass/sources/ea_lib_1932.jpg; research/second_pass/buildings/stewart_center/README.md 6
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_ne_academy.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_match_ne_academy.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_e.png
- **-0.05** Fowler block south wall: a single 1.0 m glazed door at X -67.5 where the evidence shows an out-swinging solid double service door (~1.8 m).
  - Evidence: audit/stewart_center/second_pass/sources/oep_stew_130a_aed_plan.jpg; audit/stewart_center/second_pass/sources/ea_1332.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 42; research/second_pass/buildings/stewart_center/README.md 4.1
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_south_ea_1332.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_w.png
- **-0.05** Interior visible through glazing: the Welcome Center video wall (STEW_Welcome_Screen, X 49-55, Y -33.2, material Stewart_Screen_Emissive, emission strength 4.0 white) reads as a blown-out white panel in the east section's first-floor middle bay (also noted, undiagnosed, in change_log line 64).
  - Evidence: audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/pt_welcome_5114.jpg; audit/stewart_center/second_pass/change_log.md line 64
  - Render: C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png; audit/stewart_center/second_pass/r01/south.png

### Signature architecture: 1.85 / 2.5

- **-0.25** Invented enclosed limestone porch with a tile hip roof (X 30.15..41.8, out to Y ~36.4-37.7, up to z ~8.4) at the NE entrance; the evidence shows an open +1.1 landing with steps, an E-W ADA ramp with dark pipe rails and the limestone ground storey with white double doors (LiDAR <= 1.2 m there).
  - Evidence: audit/stewart_center/second_pass/sources/pced_academy_park_stew_ne.jpg; audit/stewart_center/second_pass/sources/lidar2017_zoom.jpg; audit/stewart_center/second_pass/sources/lidar2017_zones.json; audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2018_leafoff.jpg; audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; research/second_pass/buildings/stewart_center/README.md 4.4
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_ne_academy.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_match_ne_academy.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_ne_north.png
- **-0.20** West Foyer main entrance: the photographs show three separate deep limestone frames set in brick (brick between the frames), each with a 4 x 2 upper grid, an ornamental grille band at transom level and its own flight of steps; the model has one continuous limestone portal with narrow piers, a 4 x 3 upper grid, the transom band (STW2_Glazing_Grille) reading as a plain grey strip and one continuous flight of steps.
  - Evidence: audit/stewart_center/second_pass/sources/ea_1324.jpg; audit/stewart_center/second_pass/sources/ea_1331.jpg; audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/ea_1326.jpg; research/second_pass/buildings/stewart_center/README.md 4.3
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_west_entrance_ea_1324.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_west_pced.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/match_ea_1324.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_w.png
- **-0.10** South pavilion faces: the light-grey ribbed spandrel panels (z 4.4-6.0) that define the pavilion bays are replaced by a limestone band (4.0-4.6) and glazing.
  - Evidence: audit/stewart_center/second_pass/sources/pulibraries_150_pavilions_crop.jpg; audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; research/second_pass/buildings/stewart_center/README.md 4.1, 6
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_pavilions.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_se_drone.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_w.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png
- **-0.10** NE (1913) block south end pavilion: no limestone gable trim (Y -14.6..-5.8) and no tall arched 2F/3F window. Moderated: historic and plan evidence only.
  - Evidence: audit/stewart_center/second_pass/sources/ea_lib_1904.jpg; audit/stewart_center/second_pass/sources/ea_lib_1932.jpg; audit/stewart_center/second_pass/sources/ea_lib_780_plan_1913.jpg; research/second_pass/buildings/stewart_center/README.md 4.2
  - Render: C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_e.png

### Proportions, massing and roof: 1.55 / 2.0

- **-0.10** Extra porch volume (about 11.7 x 6-7 m, 8.4 m high) on the north end of the NE block where LiDAR shows only the landing and steps (<= 1.2 m) and the orthophotos show open paving.
  - Evidence: audit/stewart_center/second_pass/sources/lidar2017_zoom.jpg; audit/stewart_center/second_pass/sources/lidar2017_zones.json; audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/pced_academy_park_stew_ne.jpg
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_ne_academy.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/rv_ne_north.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/northeast.png
- **-0.15** The 13 dormers on the NE (1913) block hip roofs are missing.
  - Evidence: audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/wm_hawkins_se_oblique.jpg; audit/stewart_center/second_pass/sources/pced_academy_park_stew_ne.jpg; research/second_pass/buildings/stewart_center/README.md 5
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/northeast.png
- **-0.10** Roof plan: a ~52 x 4.4 m solid black band across the main deck north of the penthouse (X -38..14, Y -23.6..-19.2) and two black squares on the pavilion decks (Y -42.3..-40.2). The top surface there is STW2_RoofDeck_Membrane at z 16.0, i.e. overlapping coplanar deck faces (same mechanism as the wall seams), so the roof reads as having a black trench.
  - Evidence: audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2018_leafoff.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/analyze_roof_out.txt; audit/stewart_center/second_pass/change_log.md line 64 (black rectangles noted, undiagnosed)
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png; audit/stewart_center/second_pass/r01/roof.png
- **-0.05** Fly-tower roof: the ~4 x 12.5 m six-panel smoke-vent skylight is missing (an L-shaped curb instead).
  - Evidence: audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 36; research/second_pass/buildings/stewart_center/README.md 5
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png
- **-0.05** NE block and north-centre roof form: the NE court sits ~5 m too far north inside its hip ring (narrow north hip, very deep south hip) and the north-centre tile roof is a hip ring round a flat top instead of a narrow E-W hip band.
  - Evidence: audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/wm_hawkins_se_oblique.jpg; research/second_pass/buildings/stewart_center/README.md 5
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png

### Materials and colour: 0.85 / 1.5

- **-0.40** Window frames and mullions on every face are dark bronze (Stewart2_Bronze #4d463f, metallic 0.6); the modern colour photographs show off-white/silver frames on the south main bays, both pavilions and the east section, so the glazing bands read as dark voids instead of a white grid (change_log line 62 lists the light silver frames as not applied).
  - Evidence: audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/pulibraries_150_south_1982.jpg; research/second_pass/buildings/stewart_center/README.md 6; audit/stewart_center/second_pass/change_log.md line 62
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_se_drone.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_south_1982.jpg; audit/stewart_center/second_pass/review_r01/sheet_sp_render_13.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/south.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/southeast.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/eye_south.png
- **-0.15** Spandrels are a charcoal metallic wave texture (Stewart2_Spandrel, #454548-#656569); the photographs show reddish-brown ribbed panels on the main and east bays (about RGB 166,118,92) and light-grey ribbed panels on the pavilions.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/pulibraries_150_pavilions_crop.jpg; research/second_pass/buildings/stewart_center/README.md 6
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_se_drone.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/south.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/southeast.png
- **-0.05** Clay tile roofs read as a flat, lighter salmon texture with no barrel/ridge relief; the photographs and orthophoto show a darker reddish-brown barrel tile.
  - Evidence: audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/wm_hawkins_se_oblique.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_hawkins_se.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/southeast.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png
- **-0.05** Flat roofs of the west wing (Fowler, West Foyer, HSSE west) and the scene shop are light membrane; the orthophotos show dark ballast/gravel decks there.
  - Evidence: audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/indiana_ortho_2018_leafoff.jpg
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_roof_ortho.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/roof.png

### Consistency across views: 0.75 / 1.0

- **-0.25** Solid black vertical stripes (and black squares at pavilion pier tops) at wall junctions in every view, including the modeler's own sp_render set. The reviewer's seam probe shows coplanar duplicate end faces 0.45-0.55 m wide (= wall thickness) inside the merged STW2_Walls_Brick and limestone objects: SE pavilion X 25.1-25.55 and 39.7-40.1 (Y -49.6), SW pavilion X -28.95..-28.55 (Y -49.96), West Foyer brick Y -12.4..-12.0, -8.15..-7.75, 2.7..3.15 (X -73.1) and limestone piers Y -4.4..-4.2, -0.8..-0.6 (X -72.4), east side Y -3.05..-2.65 (X 51.3) and Y 9.45..9.95 (X 51.0). Cycles self-shadows these twins to black.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/ea_1324.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/seam_probe_out.json; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/q_seam_an.txt
  - Render: audit/stewart_center/second_pass/review_r01/cmp_ext_seam_se_pavilion_zoom.jpg; audit/stewart_center/second_pass/review_r01/cmp_ext_west_entrance_ea_1324.jpg; audit/stewart_center/second_pass/review_r01/sheet_elevations.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_w.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/match_ea_1324.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/eye_north.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/eye_west.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/eye_south.png; audit/stewart_center/second_pass/r01/eye_south.png; audit/stewart_center/second_pass/r01/northeast.png

## Interior deductions in full

### Floor levels and slabs agree with openings and floor counts: 2.35 / 3.0

- **-0.40** Loeb lobby (1H05 / 2H10): the +5.2 upper balcony lobby slab is not built. Only a ~2.7 m deep ledge runs along the house rear wall (X ~-69..-66.4), so the lobby is one full-height volume from +1.1 to the +12.4 ceiling. The +9.0 rooms above it (330 projection booth, 328/331 mechanical rooms) are also missing. As a result the 6 square third-floor windows of the Loeb block west wall (10.6-11.5) and the upper west glazing look into a void instead of the documented floors, and the dog-leg stairs up to 2H10 are missing.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_second.jpg; audit/stewart_center/second_pass/sources/pmu_plan_third.jpg; audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; research/second_pass/buildings/stewart_center/interior_layout.md lines 25, 33, 57; audit/stewart_center/second_pass/change_log.md line 62 (Loeb lobby stairs and upper lobby listed as superseded, not applied); audit/stewart_center/second_pass/review_r01/window_counts.md line 19
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_loeb_lobby.jpg; audit/stewart_center/second_pass/review_r01/cmp_plan_f2.jpg; audit/stewart_center/second_pass/review_r01/cmp_plan_f3.jpg; audit/stewart_center/second_pass/review_r01/sheet_sections.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/sec_loeb_y22.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f2.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f3.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_loeb_lobby.png
- **-0.25** Fourth/attic level: STEW 462 (Virginia Kelly Karnes Archives and Special Collections, +12.6, central HSSE zone) is not modelled. The reviewer's Y -10 section and the X -27 and X -52 sections show an empty dark attic above the third-floor ceiling (~12.3) under the hip roof, with no floor, walls or room anywhere along the HSSE block. interior_layout.md says the room is modelled.
  - Evidence: audit/stewart_center/second_pass/sources/hsse_3d_map_2021.pdf; audit/stewart_center/second_pass/sources/libblog_hsse_asc_sheet.jpg; research/second_pass/buildings/stewart_center/interior_layout.md lines 27, 77
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_462_attic.jpg; audit/stewart_center/second_pass/review_r01/sheet_sections.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/sec_rv_y-10.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/sec_hsse_x-27.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/sec_rv_x-52.png

### Layout follows evidence (estimates plausible, consistent and labelled): 2.35 / 3.0

- **-0.30** Theatre (X 12.35..29.9, Y -19.1..-4.0) has the wrong orientation and seat count. The model has 300 burgundy seats (STW2_TheatreSeats_SeatBurgundy = 300 seat units) in 12 E-W rows facing a white board on the north wall (change_log line 45). The plan and photographs show the room facing west to a wide screen on the west wall (X ~12.8), entered from the east pre-event lobby, with 9 tiered rows of ~165-185 seats and an accessible ramp along the north wall. The raked floor itself is built (STW2_Theatre_CarpetGrey steps from 1.1 to 0) and was not deducted.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; audit/stewart_center/second_pass/sources/wa_theater.jpg; audit/stewart_center/second_pass/sources/wa_theater_preevent.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 47; audit/stewart_center/second_pass/change_log.md lines 45, 62
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_theatre_plan.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_theatre.jpg; audit/stewart_center/second_pass/review_r01/cmp_plan_f1.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f1.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_theatre.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/sec_rv_y-10.png
- **-0.15** Partitions do not match the plans in documented rooms. The Welcome Center (STEW 102) is one open room, without offices 102A-E and the conference room. Admissions is an open strip of six cells without the plan's offices. The HSSE iDesk canted counter and the angled study alcoves are missing. The Ringel Gallery has invented white stepped stub walls instead of one open white room.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; audit/stewart_center/second_pass/sources/oep_stew_1f_se_aed_plan.jpg; audit/stewart_center/second_pass/sources/hsse_3d_map_2021.pdf; audit/stewart_center/second_pass/sources/ringel_gallery_pyp6.jpg; research/second_pass/buildings/stewart_center/interior_layout.md lines 39, 40, 43, 46
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_south_lobby_plan.jpg; audit/stewart_center/second_pass/review_r01/cmp_plan_f1.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_ringel.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_hsse.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f1.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_welcome.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_admissions.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_ringel.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_hsse.png
- **-0.10** South entrance lobby 1H21: the four freestanding square columns (X ~30.8 / 39.2, Y ~-44.2 / -35.2) are missing. The model has an open lobby with two small green planters and two benches.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; audit/stewart_center/second_pass/sources/oep_stew_1f_se_aed_plan.jpg; audit/stewart_center/second_pass/sources/pmu_workshop_20.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 45
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_south_lobby_plan.jpg; audit/stewart_center/second_pass/review_r01/cmp_plan_f1.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f1.png
- **-0.05** NE (1913) block first floor has a generic layout: round tables and central stacks. The plan shows a central corridor and vestibule, stacks to the NW and partitioned Registrar/Bursar offices. The dossier labels the offices as estimates, so this is moderated.
  - Evidence: audit/stewart_center/second_pass/sources/pmu_plan_first.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 49
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_ne_block_plan.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/plan_f1.png
- **-0.05** Three crimson-velvet boxes (Loeb_Balcony_Seats_1-3, the first-pass balcony seats; X -67.25..-66.6, z 1.1-1.55) are left on the Loeb lobby floor along the house rear wall.
  - Evidence: research/second_pass/buildings/stewart_center/interior_layout.md lines 33, 110; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_loeb_lobby.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_loeb_lobby.png

### Signature interior spaces: 1.35 / 2.0

- **-0.25** West Foyer (main entrance hall): (1) The Savage 'Land Grant' mural (~17.7 m on the east wall) is a blank dark panel. (2) The deep stepped coffered ceiling is reduced to one perimeter soffit. (3) The north wall (Y ~7.2) is plain grey with one small dark doorway. It should have full-height vertical wood panelling, two pairs of glazed double doors under the 'LOEB PLAYHOUSE' canopy, and the wall clock.
  - Evidence: audit/stewart_center/second_pass/sources/ea_1350.jpg; audit/stewart_center/second_pass/sources/ea_1352.jpg; audit/stewart_center/second_pass/sources/ea_1355.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 38
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_foyer.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_foyer_north.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_foyer.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_rv_foyer_north.png
- **-0.20** Theatre finishes: (1) Ceiling: flat wood bands with downlights, not the matte black open plenum with suspended faceted diamond/trapezoid warm-wood clouds. (2) Side walls: plain white over a wainscot, not warm-oak angled acoustic panels with 5 vertical LED coves. (3) Front wall: white, not the matte black screen wall with the wide screen over an oak wainscot. (4) Seats: blocky burgundy, not dark taupe upholstered.
  - Evidence: audit/stewart_center/second_pass/sources/wa_theater.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 47
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_theatre.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_theatre.png
- **-0.15** Loeb Playhouse house is simplified: (1) The rear orchestra rows read as continuous red bands and the front rows as jumbled single cubes; the aisles are barely legible from the stage. (2) The balcony fascia is plain and the ceiling coves are unlit. (3) The tall perforated grilles beside the proscenium are flat grey panels.
  - Evidence: audit/stewart_center/second_pass/sources/pced_loeb_IMG_9719.jpg; audit/stewart_center/second_pass/sources/ea_1359.jpg; audit/stewart_center/second_pass/sources/conv_loeb_house.jpg; audit/stewart_center/second_pass/sources/conv_loeb_seating_map.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 34; audit/stewart_center/second_pass/change_log.md line 39
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_loeb_house.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_loeb_stage.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_loeb_house.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_loeb_stage.png
- **-0.05** Fowler Hall: small downlights instead of the large round ceiling diffusers, and the wainscot has no wood slats. The pink walls, maroon ceiling, centre aisle and west stage match.
  - Evidence: audit/stewart_center/second_pass/sources/pced_fowler_IMG_0953.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 42; audit/stewart_center/second_pass/change_log.md line 40
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_fowler.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_fowler.png

### Interior materials, ceilings and lighting; nothing wrong through glazing: 1.25 / 2.0

- **-0.15** HSSE Library (STEW 135) has legacy finishes (navy rug, light-brown floor, green banker's lamps). The dossier and photograph show modern grey/taupe carpet tiles, a 2x2 white acoustic ceiling with troffers, and cream drywall with teal/wood accents.
  - Evidence: audit/stewart_center/second_pass/sources/libblog_hsse_asc_sheet.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 39
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_hsse.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_hsse.png
- **-0.15** Boilermaker Station Welcome Center (STEW 102): (1) Beige striped floor instead of the black/gold/grey chevron carpet. (2) Plain beige walls with a flat gold band instead of light-maple wood-slat walls with gold graphics. (3) Dark brown desk instead of the light-maple Boilermaker Station desk with a white top. (4) The touchscreen/video wall (Stewart_Screen_Emissive, emission 4.0) is a blown-out white panel, which also shows through the south glazing. The linear LED ceiling lights match.
  - Evidence: audit/stewart_center/second_pass/sources/pt_welcome_5114.jpg; audit/stewart_center/second_pass/sources/pt_welcome_5070.jpg; audit/stewart_center/second_pass/sources/pt_welcome_5128.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 46; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/mat_table.txt
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_welcome.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_welcome.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/elev_s_e.png
- **-0.10** Main E-W corridor: plain grey floor without the terrazzo and its dark grid strips, and a plain white wainscot band instead of light marble.
  - Evidence: audit/stewart_center/second_pass/sources/ea_1344.jpg; audit/stewart_center/second_pass/sources/pmu_workshop_20.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 41
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_corridor.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_corridor.png
- **-0.10** Ringel Gallery: plain pinkish-tan floor instead of light oak/maple narrow-strip hardwood, plus yellow wall panels that are not in the reference (a white drywall gallery).
  - Evidence: audit/stewart_center/second_pass/sources/ringel_gallery_pyp6.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 40
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_ringel.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_ringel.png
- **-0.10** Board of Trustees Room 326: brick and dark wood-panelled walls instead of smooth off-white painted walls (the dossier says 'not full wood panelling'), and cube stools instead of boardroom chairs.
  - Evidence: audit/stewart_center/second_pass/sources/bot_stew326_trustees_2024.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 69; audit/stewart_center/second_pass/change_log.md line 62
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_trustees.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_trustees.png
- **-0.05** West Foyer floor and lower wall: large grey tiles with dark joints instead of light terrazzo with small dark square inserts, and a plain lower wall instead of the ~3 m light marble lower wall.
  - Evidence: audit/stewart_center/second_pass/sources/ea_1350.jpg; audit/stewart_center/second_pass/sources/ea_1355.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 38
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_foyer.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_foyer_north.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_foyer.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_rv_foyer_north.png
- **-0.05** Admissions: plain white columns without the cladding and dark marble bases, white tile instead of speckled cream terrazzo (the red/green inlay lines match), and blocky lounge chairs.
  - Evidence: audit/stewart_center/second_pass/sources/wa_admissions_desk.jpg; audit/stewart_center/second_pass/sources/wa_admissions_lounge.jpg; research/second_pass/buildings/stewart_center/interior_layout.md line 43
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_admissions.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_admissions.png
- **-0.05** In finished rooms (Loeb lobby, Welcome Center, Admissions, West Foyer window jambs) the inner faces of the exterior walls show the exterior brick. The references show plaster/drywall or stone.
  - Evidence: audit/stewart_center/second_pass/sources/pt_welcome_5114.jpg; audit/stewart_center/second_pass/sources/wa_admissions_desk.jpg; audit/stewart_center/second_pass/sources/ea_1350.jpg; research/second_pass/buildings/stewart_center/interior_layout.md lines 38, 43, 46
  - Render: audit/stewart_center/second_pass/review_r01/cmp_int_loeb_lobby.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_welcome.jpg; audit/stewart_center/second_pass/review_r01/cmp_int_admissions.jpg; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_loeb_lobby.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_welcome.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_admissions.png; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/views/int_rv_foyer_north.png

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| `identity` | **pass** | File modular/buildings/stewart_center.blend, scene Building_stewart_center, collection Asset_stewart_center, root AssetRoot_stewart_center (reviewer fresh open, C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json). The massing (Loeb block with fly tower and scene shop at the NW, West Foyer and Fowler wing on the west, 17-bay south wing with two projecting pavilions, 1913 library block at the NE, penthouse) matches Stewart Center in audit/stewart_center/second_pass/sources/indiana_ortho_2023_leafoff.jpg; audit/stewart_center/second_pass/sources/pced_stew_clean.jpg; audit/stewart_center/second_pass/sources/pmu_stewart_1_se_drone.jpg; asset SHA-256 329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436. |
| `reference_coverage` | **pass** | 91 downloaded sources (audit/stewart_center/second_pass/sources/); south, west and roof covered by modern colour photographs, near-orthographic historic photographs, plans and orthophotos; north and east partial (no frontal photograph of the north service yard, historic/plan evidence only for the NE block east face), and the deductions there are moderated. See audit/stewart_center/second_pass/review_r01/viewpoint_coverage.json. |
| `no_unresolved_material_discrepancy` | **fail** | Unresolved material discrepancies against the references: invented enclosed porch at the NE entrance (pced_academy_park_stew_ne, LiDAR); south pavilion bay composition (doors, transoms, ribbed spandrels, 2-light units); dark bronze frames and charcoal spandrels instead of off-white frames and reddish-brown/light-grey ribbed spandrels; west setback 5 windows instead of 3; invented openings on the Loeb and fly-tower north walls and 3 of 6 main north windows; black junction stripes and black roof band from coplanar duplicate faces; Loeb lobby atrium instead of the +5.2 2H10 slab and +9.0 rooms; theatre facing north with 300 seats instead of west with ~165-185 (interior_layout.md line 47); STEW 462 fourth-floor level absent although interior_layout.md lines 27/77 say it is modelled; West Foyer mural and north wall (Loeb entrance) are placeholders. Details in criteria and findings. |
| `reopen` | **pass** | Reviewer's own fresh open of the cache copy (SHA 329aa63f...) through run_blender.py: C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json (1121 objects, Blender 5.2.3, no load errors); the same copy was reopened for the seam probe (C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/seam_probe_out.json, sha256 recorded) and for every reviewer render job. |
| `collection` | **pass** | Asset_stewart_center contains all 1121 objects; AssetRoot_stewart_center is an EMPTY at identity (location 0, rotation 0, scale 1); 0 objects outside the root hierarchy (C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json). |
| `portability` | **pass** | 0 linked libraries, 0 image datablocks, no linked or external data (C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json; r01/build_report.json libraries 0). |
| `no_footprint_regression` | **pass** | Collection bounds X -74.30..64.25, Y -51.79..44.20, Z 0..24.0 (C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/inspect_r01.json) lie inside the registry local_bounds X -74.335..74.65, Y -60.375..60.375 (buildings.json); the footprint matches the 2023 orthophoto outline. Z max 24.0 (fly-tower vent) exceeds the registry Z 22.5 but agrees with the LiDAR fly-tower top 23.3-23.6 (README 2), so it is not a regression. Object count 1121 vs manifest 2764: the r01 build_report deletes 1565 first-pass GIS fragments and other superseded exterior groups and creates 194 objects; no part of the footprint was lost. |

## Uncertainties

- North service yard (Loeb and fly-tower north walls, main north walls, scene shop, dock): no frontal ground photograph; opening counts rest on pmu_plan_first/second/third, two leaf-off orthophotos and LiDAR, so those deductions are taken at about half weight.
- NE (1913) block east face: no modern frontal photograph; the south end pavilion bays, gable trim and arched window rest on the 1913 plan, historic photographs and the dossier's symmetry argument; deductions moderated.
- Matched cameras are approximate (no camera data in the sources): match_ea_1332 is closer than the photograph, match_pced_stew_clean is farther and at a different heading, match_pulibraries_150_south_1982 is closer and match_pmu_stewart_1_se_drone lower than the drone. Opening counts were therefore taken from the orthographic elevations (elev_*) and the reviewer's facade scan, not from the matched views.
- Colour judgement: the reviewer's interior/elevation renderer (review_render.py, 10 samples, denoised, flat world light) washes out brick and tile hues; exterior colours were judged from the sp_render sets (the reviewer's and the modeler's r01 set of the same SHA) against the modern colour photographs.
- Low-sample interior renders (10 samples + denoise): blotches and the green ceiling streaks in int_hsse are sampling noise and were not deducted.
- Tall exhaust stack: shown in historic photographs but not clearly in wm_hawkins_se_oblique (2019); neither presence nor absence was deducted.
- Historic black-and-white photographs cannot give the frame colour; the frame colour deduction rests on the modern colour photographs (pmu_stewart_1_se_drone, pced_stew_clean, pulibraries_150_south_1982).
- viewpoint_log.json still describes 'dark charcoal' spandrels, 'dark' doors and '3-3-3 / 2-3-2' pavilion windows; the photographs and the refined README (4.1, 6) disagree with it and were used.
- Loeb upper lobby (2H10) overlook shapes rest on plans only (no modern photograph of the upper lobby).
- West Foyer lamp pylon (ea_1331, 1958): its present-day existence is not shown in the modern photographs; not deducted.
- interior_layout.md (lines 27, 77) states that Room 462 is modelled at +12.6. The reviewer's sections (sec_rv_y-10, sec_hsse_x-27, sec_rv_x-52) and the object list show an empty attic, so the dossier note is wrong for r01.
- Interior cameras for the photographs are approximate (no camera data in the sources), and the interior renders use 10 samples with denoising. Finishes were judged on colour and pattern families, not exact tones.
- Theatre rake: the Y -10 section cuts along one E-W row, so it cannot show the rake. The carpet object steps from 1.1 to 0 (14 boxes) and the seats span z 0.54-2.0, so the rake is treated as built and not deducted.
- Team Store, corridor lounges, south-wing 2F/3F rooms and HSSE 2F/3F stacks were checked only in plans and sections (no close-up interior view). No deductions were taken there.
- The Loeb stage view and the house plan show the 3 blocks and 2 aisles from the seating map. The orchestra and balcony seat counts were not recounted (change_log line 35: 504 Loeb seat objects as linked duplicates).

## Interior scope exclusions

- Ground storey (about -3.0) and Basement (about -7.0) are fully below grade. Under the brief section 1.5 below-grade rule (sp_render ground constraint) they are documented but not modelled (interior_layout.md section 4, line 79 onward), so they are not deducted.

## Render settings

- **reviewer_views:** Cycles CPU via audit/second_pass_rossen_next30/tools/run_blender.py on the cache copy; C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/review_render.py; 10 samples with denoising; elevations orthographic at 0.85 scale, matched views 0.6, interiors and sections 0.5 of 1600 x 900; render_meta_interiors*.json in the views folder records SHA and settings.
- **reviewer_sp_render:** scripts/second_pass/sp_render.py, 13 views, --res 800 --samples 8 --collection Asset_stewart_center, absolute output path C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/sp_render/.
- **modeler_r01_set:** audit/stewart_center/second_pass/r01/ (sp_render 1100 x 682, 24 samples, same SHA) used as supplementary evidence only.

## Files in this folder

- `result.json` (authoritative scores, deductions, gates, findings), `evaluator.py` (sums the unrounded awards and writes `result.json`), `review.md` (this report).
- `window_counts.md` / `window_counts.json`, `viewpoint_coverage.json`.
- Comparison sheets (`cmp_*`, reference | render) and contact sheets (`sheet_*`), JPEG, each under 0.5 MB: `cmp_ext_hawkins_se.jpg`, `cmp_ext_ne_academy.jpg`, `cmp_ext_pavilions.jpg`, `cmp_ext_roof_north_centre.jpg`, `cmp_ext_roof_ortho.jpg`, `cmp_ext_se_aerial_ea_1348.jpg`, `cmp_ext_se_drone.jpg`, `cmp_ext_se_pavilion_detail.jpg`, `cmp_ext_seam_se_pavilion_zoom.jpg`, `cmp_ext_south_1982.jpg`, `cmp_ext_south_ea_1332.jpg`, `cmp_ext_sw_pavilion_1982_detail.jpg`, `cmp_ext_west_entrance_ea_1324.jpg`, `cmp_ext_west_pced.jpg`, `cmp_int_462_attic.jpg`, `cmp_int_admissions.jpg`, `cmp_int_corridor.jpg`, `cmp_int_fowler.jpg`, `cmp_int_foyer.jpg`, `cmp_int_foyer_north.jpg`, `cmp_int_hsse.jpg`, `cmp_int_loeb_house.jpg`, `cmp_int_loeb_lobby.jpg`, `cmp_int_loeb_stage.jpg`, `cmp_int_ne_block_plan.jpg`, `cmp_int_ringel.jpg`, `cmp_int_south_lobby_plan.jpg`, `cmp_int_theatre.jpg`, `cmp_int_theatre_plan.jpg`, `cmp_int_trustees.jpg`, `cmp_int_welcome.jpg`, `cmp_plan_f1.jpg`, `cmp_plan_f2.jpg`, `cmp_plan_f3.jpg`, `sheet_elevations.jpg`, `sheet_glazing_closeups.jpg`, `sheet_interiors.jpg`, `sheet_sections.jpg`, `sheet_sp_render_13.jpg`.
- Reviewer renders and probe outputs: `C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/stewart_center/review_r01/` (`views/`, `sp_render/`, `inspect_r01.json`, `probe_out.json`, `seam_probe_out.json`, `analyze_roof_out.txt`, `mat_probe_out.json`, `mat_table.txt`).

