# Stewart Center: interior layout (second pass, 2026-12-07)

Building `stewart_center`, asset `modular/buildings/stewart_center.blend`, collection `Asset_stewart_center`. Local frame as in the dossier (`README.md` §1): metres, +X east, +Y north, z = 0 at the surrounding ground.

Labels:

- **(PLAN)**: read from the posted Purdue Memorial Union floor plans (`pmu_plan_basement`, `pmu_plan_ground`, `pmu_plan_first`, `pmu_plan_second`, `pmu_plan_third`; plans dated 02/2023). The first-floor plan is registered to the GIS footprint with `X = (px − 60)/9.85 − 74.15`, `Y = 42.06 − (py − 22)/9.81` (pixels of the 1600 px snapshot), ±1 m.
- **(PHOTO)**: shown in an interior photograph (ids from `audit/stewart_center/second_pass/reference_index.json`).
- **(MAP)**: Purdue Convocations seating maps.
- **(E)**: estimate, plausible for a 1958 performing-arts and conference centre and consistent with the exterior. Not documented.

## 1. Levels and floor-to-floor heights

| Level (PMU name) | Local z of finished floor | Basis | Modelled? |
| --- | --- | --- | --- |
| Basement | −7.0 | (E) the 1958 section `ea_1946` shows two storeys below the main floor | No (see §6) |
| Ground | −3.0 | (E) fully below grade; `pmu_plan_ground` shows offices and testing rooms around light-less cores | No (see §6) |
| First (main) | +1.1 | (PHOTO/P) six to seven risers up from the west plaza (`pced_stew_clean`, `ea_1324`, `ea_1326`); first-floor glazing starts at 1.7 on the south face | Yes |
| Second | +5.2 | (P) hidden behind the dark spandrel band (4.1–6.0) of the tall south bays, so the slab edge never crosses glass | Yes |
| Third | +9.0 | (P) behind the limestone belt course (9.3–9.8); third-floor windows 9.8–11.6 | Yes |
| Attic / roof space | +12.6 | (P) behind the cornice band (12.6–13.0); `ea_1945` is the 1958 attic plan | Yes (ceiling/attic floor) |
| Eave / deck | 13.0 / 16.0 | (M) LiDAR | Roof |

- Floor-to-floor heights in the main block and south wing: 4.1 (first to second), 3.8 (second to third), 3.6 (third to attic). The second- and third-floor slabs are set so that every slab edge falls behind an opaque band (spandrel, belt course or cornice) on every face.
- **Double-height and full-height rooms:** the Loeb house, the Loeb lobby, the stage house (fly tower), the West Foyer and Fowler Hall have no intermediate slab (PLAN: these areas are marked "open to below" on the second-floor plan).
- **West wing and Fowler block (9.5 m roofs):** single tall storey above the first floor (Fowler Hall, the West Foyer, the projection/back rooms). The Loeb house block rises to the 13.0 eave.
- **NE block (1913 library):** the stacks have intermediate stack levels (`ea_1946` shows stack levels 1–5); the model uses the main-block levels (+1.1, +5.2, +9.0) for the 1913 wings and adds stack levels at +3.6, +6.4 and +9.0 in the central stacks (E).

## 2. First floor (+1.1) (PLAN unless marked)

| Space | X extent | Y extent | Notes and evidence |
| --- | --- | --- | --- |
| Loeb lobby | −74.15..−66.0 | 8.0..37.2 | Glazed west entrance at Y ≈ 22; stairs to the balcony at the NW and SW corners (PLAN), joined by a gallery at +5.35 along the house wall (E). Wood-panelled house wall with a clock and a metal "LOEB PLAYHOUSE" canopy over the house doors (PHOTO `ea_1355`). |
| Loeb Playhouse house | −66.0..−40.1 | 8.0..37.2 | Fan-shaped orchestra, 25 curved rows A–Z without I in three blocks with two aisles (MAP `conv_loeb_seating_map`, PHOTO `ea_1357`, `conv_loeb_house`). Stage at the east. About 1,011 seats in total with the balcony; the model has 743 in the orchestra and 268 in the balcony (1,011), with the orchestra rows widening from about 11.6 m (row A) to 25.8 m (row Z) between side aisles (split and per-row counts E). |
| Proscenium | −40.1..−38.6 | about 13.5..31.5 | Proscenium opening about 15 m wide and 7.5 m high (E from `ea_1358`, `pced_loeb_IMG_9719`), side grilles and a grille above (PHOTO `ea_1359`, `ea_1358`), red main curtain (PHOTO `pced_loeb_IMG_9719`). |
| Stage house (fly tower) | −38.8..−24.5 | 8.0..42.06 | Stage floor at +1.1 (E); brick side walls and a fly gallery (PHOTO `ea_1356`); grid near +21 (E). |
| Scene shop | −24.5..−14.1 | 7.5..37.2 | Single tall space to the 9.5 roof (PLAN, LiDAR). |
| West Foyer | −71.0..−57.5 | −27.0..6.6 | Main entrance hall behind the three west bays; full height to the 9.5 roof. Ticket booths at X −71..−67 (PLAN). The Savage *Land Grant* mural, about 17.7 m long, on the east wall above a light marble lower wall about 3 m high; stepped ceiling with square downlights (PHOTO `ea_1350`, `ea_1352`). |
| HSSE Library | −57.4..4.0 | −27.0..7.1 | Humanities, Social Science and Education Library. Oval rotunda centred at (−27.4, −10.5), about 10.2 m across (PLAN). Reading tables, stacks, lamps (first-pass furniture kept and moved here). Wood-panelled walls (PHOTO `ea_1340`, 1958 library room). |
| Ringel Gallery | −43.7..−29.5 | −27.06..−18.4 | Diamond-shaped gallery off the main corridor (PLAN). Paintings, pedestals, sculpture (first-pass objects kept). |
| Main E–W corridor | −57.5..60.4 | −32.2..−27.6 | Terrazzo with dark grid strips, light marble wainscot, acoustic tile ceiling with fluorescent troffers (PHOTO `ea_1344`, `ea_1345`, `ea_1325`). |
| Fowler Hall | −64.5..−43.7 (house), stage −71.0..−64.5 | −48.0..−32.7 | 388 seats in 20 straight rows A–U without I with a centre aisle (MAP `conv_fowler_seating_map`). Stage at the west, black proscenium, pink plaster walls, maroon ceiling with round diffusers, wood-slat wainscot (PHOTO `pced_fowler_IMG_0953`). |
| Admissions (visitor lounge and desk) | −30.0..11.1 | −47.0..−32.7 | Terrazzo with red and green inlay lines, stone-clad columns with dark bases, lounge seating along the south windows (PHOTO `wa_admissions_desk`, `wa_admissions_lounge`, `pmu_admissions_01`). |
| Team Store | 11.1..26.4 | −47.0..−32.7 | Retail space behind the south windows (PLAN); fit-out (E). |
| South entrance lobby | 26.4..38.5 | −49.6..−32.7 | Behind the three doors of the SE pavilion (PLAN). |
| Boilermaker Station Welcome Center | 38.5..60.4 | −47.0..−34.5 | Wood-slat walls, gold graphic walls, black/gold/grey chevron carpet, linear LED ceiling lights, Boilermaker Station desk, touchscreen wall, replica Gateway arch (PHOTO `pt_welcome_5114`, `pt_welcome_5070`, `pt_welcome_5128`, `pmu_boilermaker_station_21`). |
| Theatre (renovated lecture theatre) | 12.35..29.9 | −19.1..−4.0 | About 300 seats on 12 raked rows stepping down to a low stage and projection screen at the north wall; folded (faceted) wood ceiling with downlights in the folds (PHOTO `wa_theater`). Single storey: the second-floor plan shows a meeting room directly above it (PLAN `pmu_plan_second`), so its ceiling is under the +5.2 slab (folds at about +4.25..+4.8). Pre-event lobby with herringbone stone floor (PHOTO `wa_theater_preevent`). Seat count and rake are (E). |
| Lounges | along the corridor | | Stone-clad square columns, saucer ceiling fixtures (PHOTO `ea_1346`, `ea_1347`, `pmu_workshop_13`, `pmu_workshop_20`). |
| NE block (1913 library) | 12.7..50.2 | −4.6..31.1 | Stacks (central), Registrar and Bursar offices in the wings (PLAN). |

## 3. Upper floors

### Second floor (+5.2) (PLAN `pmu_plan_second`)

The upper-floor plans are not at one common scale; each was registered locally on known walls (south face Y −46.15, corridor north wall Y −27.55, the room lines at X −28.95 / 25.1), so the room lines below are ±0.5–1 m.

- Loeb balcony over the rear of the house: 13 rows AA–NN without II (MAP). Wood balcony fascia with a cove light about 10.5 m in front of the rear wall; the rows rise from +5.8 to +9.4 with a rear landing at +9.6, reached from the lobby gallery (E).
- Open to below: the Loeb lobby, the stage house, the West Foyer and Fowler Hall. Fowler's projection booth sits east of the hall (PLAN).
- E–W corridor between the meeting-room wall at Y ≈ −31.6 and the library wall at Y −27.55 (PLAN).
- **Meeting rooms along the south face:** eight rooms on the main section, one per 6.65 m window bay (X −28.95..25.1), and three larger rooms on the east section, X 25.1..35.8, 35.8..45.5 and 45.5..59.95 (PLAN). Furniture (E).
- **HSSE upper level** over the library (X −57.05..11.9, Y −27.55..6.79): stacks and study areas on a column grid (about 5.6 m: X ≈ −48.6, −43.0, −37.4, −31.8, −26.2, −20.6; Y ≈ −1.3, −6.9, −12.5, −18.1), offices / study rooms along the north wall (Y ≈ 1.3..6.79), small group-study rooms along the south (Y −27.55..−20.5), stacks and study in the centre (X −15.6..11.3) (PLAN; shelf rows, room partitions and furniture E).
- **Meeting rooms over the Theatre and the Bursar** (X 12.35..29.75 and 30.05..50.85, Y −19.1..−4.0). The third-floor plan marks this zone "OPEN", so both rooms rise to the NE-block ceiling at +10.2 (PLAN). Interfaith prayer room near X 10–14 (PLAN, not modelled separately).
- East of the library, north of the corridor (X 11.9..59.95, Y −27.55..−19.55): lounge seating (E).
- NE block: stack level 3, offices, two meeting rooms.

### Third floor (+9.0) (PLAN `pmu_plan_third`)

- Loeb projection room and the ceiling cove bridge over the rear of the house.
- Corridor between the room wall at Y ≈ −32.2 and the wall at Y −27.55 (PLAN).
- **Trustees Meeting Room in the SW pavilion** (X −42.95..−28.95, Y −49.51..−38.2), entered through a vestibule between two stair cores (Y −38.2..−32.2) (PLAN). Wood panelling, boardroom table and screen (E).
- **Two classrooms** (X −28.95..−9.7 and −9.7..11.1) joined by an operable partition, and **three meeting rooms** (X 11.1..25.1, 25.1..39.4, 39.4..59.95) along the south face (PLAN). Furniture (E).
- North of the corridor: three small group-study rooms, a department commons, a conference room with canted corners (about X −31..−22), storage, elevators and a stair along the library's south side (Y −27.55..−20.5); two meeting rooms (X 11.9..24.9 and 24.9..35.0), a lounge and restrooms / stairs east of the library (PLAN; partition positions ±1 m, E).
- **HSSE upper level:** a large open stacks / study room on the same column grid, a row of offices along the north wall, central stacks with study rooms to their north (PLAN; layout of shelves and desks E).
- NE block: the zone over the Theatre and Bursar is open to the second-floor rooms (PLAN); offices in the wings.

### Attic (+12.6)

- Mechanical attic under the tile hip roof (`ea_1945`); the penthouse (X −24..8, Y −28..−20) rises above the deck (LiDAR).

## 4. Below grade (not modelled: sp_render ground constraint)

Brief §1.5 "Below grade" rule (coordinator ruling 2026-12-07): fully below-grade levels are documented here, not modelled, because `scripts/second_pass/sp_render.py` `add_ground()` puts `SP_Ground` at the lowest z of `Asset_stewart_center`. Stewart Center has no walk-out level, areaway or light well visible in the exterior photographs (`pced_stew_clean`, `ea_1324`, `ea_1326`), so nothing below grade is in scope as exterior evidence. The asset keeps every object at z ≥ 0 (§6).

| Level | Finished floor (local z) | Depth below the surrounding grade | Rooms and uses | Evidence |
| --- | --- | --- | --- | --- |
| Ground | about −3.0 | about 3 m (one storey; the main floor is +1.1, six to seven risers above the plaza) | PCED offices, Disability Resource Center testing, Purdue Testing Center, Conference Services, Financial Aid, Admissions offices, Student Organizations; light-less cores; the Loeb house, the Loeb lobby strip and Fowler Hall are marked "open to below" here, so both auditoria reach down into this storey | PLAN `pmu_plan_ground`; storey count from the 1958 section `ea_1946` (E for the exact depth) |
| Basement | about −7.0 | about 7 m | Envision Center, production support under the Loeb stage, mechanical rooms, tunnels to the north and east | PLAN `pmu_plan_basement`; `ea_1946` (E for the exact depth) |

CAMPUSDB room numbers are not publicly posted for these levels, so rooms are named as on the PMU plans.

## 5. What is evidence and what is estimate

- **Evidence (PLAN/PHOTO/MAP):** the room positions and extents in §2 (±1 m), the Loeb and Fowler seating arrangement (row letters, blocks, aisles, stage side), the Loeb ceiling coves, balcony and proscenium grilles, the Fowler finishes, the West Foyer mural and marble lower wall, the corridor finishes, the Welcome Center and Admissions finishes, the Theatre ceiling, the double-height spaces.
- **Estimates (E):**
  - the house rakes and the stage heights
  - the exact seat counts per row (totals are tuned to the published capacities, 1,011 and 388)
  - the partitions between the per-bay meeting rooms, the office / study-room rows, the stacks layout and all upper-floor furniture
  - the Theatre seat count (about 300) and rake
  - the Team Store, South entrance lobby, NE-block office and stacks fit-out
  - colours and materials beyond those visible in the photographs
  - the stage-house gallery and grid heights

## 6. Modelling constraint: nothing below local z = 0

The review render harness (`scripts/second_pass/sp_render.py`) places its ground plane at the lowest point of the exported collection. Any geometry below z = 0 would lower that plane and show a false plinth under the building in every exterior review view. The model therefore keeps every object at z ≥ 0:

- The ground and basement storeys are documented above but not modelled.
- The Loeb and Fowler house floors rake down from the main floor (+1.1) at the rear to about +0.1 at the front, a compressed version of the real rake, which continues into the ground storey (PLAN "open to below").
- The stages sit at the main-floor level (+1.1) (E).

## 7. First-pass interior objects: what happened to them

All first-pass interior objects are kept (none deleted). They were placed for a wrong plan (the Loeb module sat in the NE block, the Welcome Center at the north, the concourse ran N–S), so they are moved to the evidenced rooms. Details per family are in `audit/stewart_center/second_pass/change_log.md`.

- `Loeb_*` (seats, terraces, stage, proscenium, curtain, footlights, spots, balcony, ceiling, aisle, walls): moved into the NW Loeb house and stage; the seat parts become linked duplicates arranged on the curved rows.
- `HSSE_*` (stacks, books, tables, chairs, lamps, laptops, rug, sconces, floor, ceiling, walls): moved into the central HSSE Library; furniture west of the rotunda, stacks east of it.
- `Ringel_*`: moved into the diamond gallery off the corridor.
- `STEW_Welcome_*`, `STEW_Desk_*`, `STEW_Directional_*`, `STEW_Lantern_*`: moved to the SE Welcome Center and the corridor.
- `STEW_Concourse_*`: re-fitted to the E–W corridor.
