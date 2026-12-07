# Stewart Center: interior layout (second pass, 2026-12-07)

Building `stewart_center`, asset `modular/buildings/stewart_center.blend`, collection `Asset_stewart_center`. Local frame as in the dossier (`README.md` §1): metres, +X east, +Y north, z = 0 at the surrounding ground.

Labels:

- **(PLAN)**: read from the posted Purdue Memorial Union floor plans (`pmu_plan_basement`, `pmu_plan_ground`, `pmu_plan_first`, `pmu_plan_second`, `pmu_plan_third`; plans dated 02/2023) plus the 04/2026 Office of Emergency Preparedness vector CAD plans (`oep_stew_130a_aed_plan`, `oep_stew_1f_se_aed_plan`) and HSSE 3D floor map (`hsse_3d_map_2021`). All three main PMU plans register isotropically (~10.0 px/m on the 1440×960 originals; `X = (px − 60)/9.85 − 74.15`, `Y = 42.06 − (py − 22)/9.81` on the 1600 px 1F snapshot), ±0.5–1 m.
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
- **Double-height and full-height rooms:** the Loeb house, the stage house (fly tower), the West Foyer and Fowler Hall have no intermediate slab (PLAN: marked "open to below" on `pmu_plan_second`), while `Meeting Room 278` (over the 1F Theatre) and `Meeting Room 279` (over the 1F Bursar) are double-height across 2F–3F (`pmu_plan_third` marks them "OPEN"). Note that the **Loeb lobby has a 2F upper balcony lobby slab (`2H10`) at +5.2**, and both south pavilions carry +5.2 second-floor slabs behind their stone spandrels (`226 Work Room` in the SW pavilion; `206 Meeting Room` in the SE pavilion, `pmu_plan_second`) rather than open 1F→3F halls.
- **West wing and Fowler block (9.5 m roofs):** single tall storey above the first floor (Fowler Hall, the West Foyer, the projection/back rooms). The Loeb house block rises to the 13.0 eave.
- **NE block (1913 library) & 4F Archives:** the 1933 central stacks have five stack tiers (`1st–5th Level Periodicals`, `ea_1946`, `hsse_3d_map_2021`); the model uses the main-block levels (+1.1, +5.2, +9.0) for the 1913 wings, intermediate stack levels in the central stacks, and `Room 462` (Virginia Kelly Karnes Archives & Special Collections) at the +12.6 fourth/attic level (`hsse_3d_map_2021`, `libblog_hsse_asc_sheet`).

## 2. First floor (+1.1) (PLAN unless marked)

| Space | X extent | Y extent | Notes and evidence |
| --- | --- | --- | --- |
| Loeb lobby (`1H05`) & side corridors (`1H06`/`1H07`) | −74.15..−64.5 | 7.2..37.25 | Main floor **`z = +1.1`** (single storey under the `+5.2` `2H10` slab, entered from the **south** through the West Foyer's north wall at `Y ≈ +7.2`). Symmetrical enclosed **dog-leg stairs** at the NW (`1S07`, `X −73.8..−69.0, Y 30.8..36.8`) and SW (`1S06`, `X −73.8..−69.0, Y 8.2..14.2`) corners; flanking E–W exit corridors `1H06` (`Y 14.2..17.6`) and `1H07` (`Y 27.6..30.8`) lead to **glazed west exterior double doors (`X = −74.15`, `Y ≈ 15.0..17.0` and `Y ≈ 27.6..29.6`)** at the ends of the ~15 m limestone frame (`pmu_plan_first`, `ea_1336`, `pced_stew_clean`). Central west zone (`X −73.5..−68.0, Y 17.6..27.6`) sits behind the 3 central west window bays (`OPEN TO BELOW` to the ground-floor restroom lounge on `pmu_plan_ground`; kept ≥ 0 per §6). Curved house rear wall (`X ≈ −68.0..−64.5`) holds `181/182` sound/light booths (`Y 19..26`) and 4 house entry doors. |
| Loeb Playhouse house | −66.0..−40.1 | 8.0..37.2 | `STEW 183`: fan-shaped orchestra, 25 curved rows A–Z without I in three blocks with two aisles (MAP `conv_loeb_seating_map`, PLAN `ea_2806_2807_loeb_plans`, PHOTO `ea_1357`, `conv_loeb_house`); red plush upholstered seats with wood armrests (`conv_loeb_front_seats_2015`). Official capacity 1,011–1,046 seats across orchestra + balcony. |
| Proscenium | −40.1..−38.6 | about 13.5..31.5 | Proscenium opening ~15 m wide × 7.5 m high (`P` from `ea_1358`, `pced_loeb_IMG_9719`), side and top acoustic grilles (PHOTO `ea_1359`, `ea_1358`), red main curtain (PHOTO `pced_loeb_IMG_9719`). |
| Stage house (fly tower) | −38.8..−24.5 | 8.0..42.06 | Official working stage **34 ft wide × 38 ft deep (10.36 × 11.58 m)** (Hall of Music specs) at +1.1 inside the 13.6 × 33.5 m brick stage house; side fly/pin-rail gallery at z ≈ +6.5–7.5 (`P` from PHOTO `ea_1356`); roof smoke skylight above; exact gridiron height (~+21) is `(E)` (private tech rider). |
| Scene shop | −24.5..−14.1 | 7.5..37.2 | Single tall space to the 9.5 roof (`PLAN`, LiDAR); north egress door via `1S08` (`X ≈ −17.8`) and wide east shipping/dock bay (`X = −14.1, Y 21.0..24.5`). |
| West Foyer | −71.0..−57.5 | −27.0..7.2 | Main entrance hall behind the three west bays; **full height (`z = +1.1` to `+9.5`, `OPEN TO BELOW` on 2F)**. Ticket booths at X −71..−67 (PLAN). Savage *Land Grant* mural (~17.7 m long) on the east wall above a ~3 m light marble lower wall; stepped ceiling with square downlights (PHOTO `ea_1350`, `ea_1352`). **North wall (`Y ≈ +7.2, X ≈ −65.5..−59.5`)** is full-height vertical wood panelling with **two pairs of glazed double doors** into `1H05` Loeb Lobby under the stainless/metal **"LOEB PLAYHOUSE" canopy** (`z ≈ +3.2`) and **wall clock** (`centre z ≈ +5.7`, rising uninterrupted because the West Foyer has no +5.2 slab; PHOTO `ea_1355`, `conv_loeb_front_seats_2015`, PLAN `pmu_plan_first`). |
| HSSE Library | −57.4..4.0 | −27.0..7.1 | `STEW 135`: west `iDesk` canted reception counter, two rectangular study/carrel zones flanking the central circular/oval Rotunda (`X −27.4, Y −10.5`, ~10.5 m dia., 4 radial piers), angled N/S study alcoves, SE Cornerstone Reading Room & DH Lab, east link to `1st Level Periodicals` (main open book stacks are on 2F/3F; PLAN `pmu_plan_first`, `hsse_3d_map_2021`). Modern finishes: grey/taupe carpet tiles, 2×2 white acoustic ceiling with 2×4 troffers, cream drywall with teal/wood accents (PHOTO `libblog_hsse_asc_sheet`; historic wood room in `ea_1340`). |
| Ringel Gallery | −43.7..−29.5 | −27.06..−18.4 | `STEW 134`: diamond-shaped gallery off the main corridor (PLAN). Light natural oak/maple narrow-strip hardwood floor, smooth matte white drywall walls with white baseboards, white display pedestals, white ceiling with gallery lighting (PHOTO `ringel_gallery_pyp6`). |
| Main E–W corridor | −57.5..60.4 | −32.2..−27.6 | Terrazzo with dark grid strips, light marble wainscot, acoustic tile ceiling with fluorescent/LED troffers (PHOTO `ea_1344`, `ea_1345`, `ea_1325`, `pmu_workshop_20`). |
| Fowler Hall | −64.5..−43.7 (house), stage −71.0..−64.5 | −48.0..−32.7 | `STEW 130`: 388–400 seats in 20 straight rows A–U without I with a centre aisle (MAP `conv_fowler_seating_map`, PLAN `oep_stew_130a_aed_plan`). Stage (`130C`) at the west with south double service door (`X ≈ −67.5`), black proscenium, pink plaster walls, maroon ceiling with round diffusers, wood-slat wainscot (PHOTO `pced_fowler_IMG_0953`). |
| Admissions (visitor lounge and desk) | −30.0..11.1 | −47.0..−32.7 | Terrazzo with red and green inlay lines, stone-clad columns with dark bases, lounge seating along the south windows (PHOTO `wa_admissions_desk`, `wa_admissions_lounge`, `pmu_admissions_01`). |
| Team Store | 11.1..26.4 | −47.0..−32.7 | `STEW 110`: full-height dark-framed clear glass corridor storefront (`"OFFICIAL STORE OF PURDUE UNIVERSITY"` black/gold header & kick-band), NW storage room `110A`, west merchandising wall, light grey/wood-look floor, white ceiling with recessed linear/can lights, apparel racks and mannequins (PLAN `oep_stew_1f_se_aed_plan`, PHOTO `pmu_workshop_20`). |
| South entrance lobby | 26.4..38.5 | −49.6..−32.7 | `1H21` + vestibule `1H16` (3 pairs of exterior/interior double doors): **four freestanding square columns** clad in warm beige veined marble with dark reddish-brown marble bases (`X ≈ 30.8, 39.2 × Y ≈ −44.2, −35.2`), cream terrazzo floor with dark green-grey grid strips and terracotta-red accent bands, dark reddish-brown marble portal frames, white acoustic ceiling with flush linear LEDs (PLAN `oep_stew_1f_se_aed_plan`, PHOTO `pmu_workshop_20`). |
| Boilermaker Station Welcome Center | 38.5..60.4 | −47.0..−34.5 | `STEW 102`: wood-slat walls, gold graphic walls, black/gold/grey chevron carpet, linear LED ceiling lights, Boilermaker Station desk, touchscreen wall, replica Gateway arch (PLAN `oep_stew_1f_se_aed_plan`, PHOTO `pt_welcome_5114`, `pt_welcome_5070`, `pt_welcome_5128`, `pmu_boilermaker_station_21`). |
| Theatre (renovated lecture theatre) | 12.35..29.9 | −19.1..−4.0 | **Faces WEST (not north):** audience enters from the **east** pre-event lobby (`X ≈ 29.9`, herringbone stone floor, `wa_theater_preevent`) and faces **west** toward the wide 16:9 projection screen on the **west wall (`X ≈ 12.8`)** (PLAN `pmu_plan_first`, PHOTO `wa_theater`). **Nine curved/straight tiered rows** stepping down E→W (`+1.1 → ~+0.2`), ~18–20 seats/row = **~165–185 dark taupe/brown upholstered seats**, with a sloped **accessible ramp along the north wall** bounded by a black steel pipe handrail (audience's right in `wa_theater`). Single storey under `Meeting Room 278` (+5.2 slab): **matte black open-plenum ceiling** with suspended faceted diamond/trapezoid warm-wood acoustic clouds and round white downlight cans; warm-oak angled acoustic side panels with 5 vertical LED coves; matte black front screen wall over a ~1.1 m oak wainscot (`wa_theater`). |
| Lounges | along the corridor | | Stone-clad square columns, saucer ceiling fixtures (PHOTO `ea_1346`, `ea_1347`, `pmu_workshop_13`, `pmu_workshop_20`). |
| NE block (1913 library) | 12.7..50.2 | −4.6..31.1 | Stacks (central), Registrar and Bursar offices in the wings (PLAN). |

## 3. Upper floors

### Second floor (+5.2) (PLAN `pmu_plan_second`, `hsse_3d_map_2021`, PMU capacity schedule)

All three main PMU floor plans (`first`, `second`, `third`) are 1440×960 CAD exports at ~10.0 px/m, fixing room partitions to ±0.5 m:

- **Loeb upper lobby (`2H10`, `z = +5.2`, `Y 8.0..37.0`) and balcony:** continuous full-length N–S slab at **`+5.2`** (one standard dog-leg stair run above `+1.1` via `2S07` NW and `2S06` SW; `+9.0` 3F above it holds enclosed `330` Projection Booth & `328/331` Mech Rooms lit by the 6 exterior square windows at `10.6–11.5`). Reaches east to the curved balcony/vomitory rear wall (`X ≈ −66.5` at centre `Y = 22.5`, `−65.0` at N/S ends), feeding 4 vomitory entrances that step up to the mid-balcony (`13 rows AA–NN without II`, rising ~`+5.8 → +9.4`, `ea_2806_2807_loeb_plans`). Between the corner stairs (`Y 13.8..31.2`), `2H10`'s west edge steps back from the `X = −73.8` inner wall face around **two `~1.0×1.8 m` X-marked open shafts/voids** at `(X −73.8..−72.8, Y 15.3..17.3)` and `(X −73.8..−72.8, Y 27.3..29.3)` — each wrapped on the east by a **semicircular curved balcony edge (`radius ≈ 1.2 m`, reaching `X ≈ −72.6`, centres `Y ≈ 16.3, 28.3`)** — linked across `Y 17.5..27.1` by a **long shallow concave-westward arc** (`X ≈ −72.6` at ends curving to `X ≈ −73.6` at `Y = 22.3`, leaving a `0.2–1.2 m` narrow west void slot; structural columns sit at `(−72.5, 14.3)` and `(−72.5, 30.1)`).
- **Open to below:** Loeb house, stage house, scene shop, West Foyer and Fowler Hall (`226 Work Room/Storage` occupies the SW pavilion at +5.2 south of stair cores `2S04/2S05`, and Fowler's projection booth sits east of the hall, `PLAN`).
- **E–W corridor (`2H01`)** between the south meeting-room wall at Y ≈ −31.6 and the library wall at Y −27.55 (PLAN).
- **South-face meeting rooms (with published PMU Classroom / Hollow Sq / Theater capacities):** eight 1-bay rooms across the 8 main bays — `218A–D` (`X −28.95..−1.5`, 3 operable partitions, 42/34/64 each; 168/76/288 combined) and `214A–D` (`X −1.5..25.1`, 3 operable partitions, 42/34/64 each) — plus `206` in the SE pavilion (`X 25.1..40.0`, 84/42/178), `204` (`X 40.0..46.8`, 42/30/64), and `202` (`X 46.8..60.0`, 84/42/128) (PLAN). White horizontal window blinds appear behind the 2F/3F south glass (`pmu_stewart_1_se_drone`); generic table/chair layouts `(E)`.
- **HSSE 2nd Floor (`X −57.05..11.9, Y −27.55..6.79`, `hsse_3d_map_2021`):** west Microforms/Media zone, perimeter group-study rooms `241–247` along the W and N walls (`Y 1.3..6.8`), small study rooms along the south (`Y −27.55..−20.5`), central `A–Z` & Oversized LC open book stacks on the ~5.6 m column grid, NE Interlibrary Loan, and east doorway to `3rd Level Periodicals`.
- **Double-height meeting rooms over the Theatre and Bursar:** `278` (`X 12.35..29.75, Y −19.1..−4.0`, cap. 60/50/108) and `279` (`X 30.05..50.85, Y −19.1..−4.0`, cap. 72/56/128); `pmu_plan_third` marks both "OPEN", rising to the NE-block ceiling at ~+10.2 (PLAN). Interfaith prayer room `232` near X 10–14.
- East of the library, north of the corridor (`X 11.9..59.95, Y −27.55..−19.55`): lounge (`2H03`), restrooms and stairs (`2S01/2S02`). NE block north wings: `3rd Level Periodicals` (central stacks) and offices.

### Third floor (+9.0) (PLAN `pmu_plan_third`, `hsse_3d_map_2021`, PHOTO `bot_stew326_trustees_2024`)

- Loeb projection/control room (`330`) and ceiling cove bridge over the rear of the house.
- E–W corridor (`3H01`) between Y ≈ −32.2 and Y −27.55 (PLAN).
- **Board of Trustees Room `STEW 326` (not 322) in the SW pavilion** (`X −42.95..−28.95, Y −49.51..−38.2`), entered via vestibule `326A` between stair cores `3S04/3S05` (PLAN): **grey/taupe linear-textured carpet tile, smooth off-white painted walls** (not full wood panelling), and **medium-brown cherry/walnut wood podium & cabinetry** with the Purdue seal (PHOTO `bot_stew326_trustees_2024`).
- **South-face classrooms & meeting rooms:** `320` (`X −28.95..−9.5`) and `314` (`X −9.5..11.1`) joined by an operable partition (3 bays each), `310` (`X 11.1..25.1`, cap. 84/42/128), `306` in the SE pavilion (`X 25.1..39.8`, cap. 98/48/200), and `302` across the east bays (`X 39.8..60.0`, cap. 126/64/260) (PLAN + PMU capacities; furniture `E`).
- North of the corridor: study rooms, department commons, canted Conference Room `333` (`X −31..−22`), elevators and stair along the library's south side; meeting rooms `313` (cap. 42/30/64), `311` (cap. 36/34/64), `307` (cap. 24/20/48), lounge and restrooms east of the library (PLAN).
- **HSSE 3rd Floor (`hsse_3d_map_2021`):** north offices/study (`341–349`, along the solid `Y ≈ 7.5` firewall against the fly tower and scene shop), 3 west reading-room windows on `X = −57.5` (`Y ≈ −2.6, −9.8, −17.2`), central `400–956` book stacks on the 5.6 m column grid, east Oversized Books, and connection to `5th Level Periodicals`.
- NE block: `278` and `279` open from 2F; offices and `5th Level Periodicals` in the north wings.

### Fourth floor / Attic (+12.6) (`ea_1945`, `hsse_3d_map_2021`, PHOTO `libblog_hsse_asc_sheet`)

- **`STEW 462` Virginia Kelly Karnes Archives & Special Collections** occupies the 4th-floor central HSSE zone (`hsse_3d_map_2021`): striped olive/grey carpet, dark wood display cases, cream walls and 2×2 acoustic tile ceiling with recessed troffers (`libblog_hsse_asc_sheet`). Mechanical attic surrounds it under the 13.0→16.0 tile hip roof (`ea_1945`), with the brick mechanical penthouse (`X −24..8, Y −29..−19`) rising above to 20.0–20.8.

## 4. Below grade (not modelled: sp_render ground constraint)

Brief §1.5 "Below grade" rule (coordinator ruling 2026-12-07): fully below-grade levels are documented here, not modelled, because `scripts/second_pass/sp_render.py` `add_ground()` puts `SP_Ground` at the lowest z of `Asset_stewart_center`. Stewart Center has no walk-out level, areaway or light well visible in the exterior photographs (`pced_stew_clean`, `ea_1324`, `ea_1326`), so nothing below grade is in scope as exterior evidence. The asset keeps every object at z ≥ 0 (§6).

| Level | Finished floor (local z) | Depth below the surrounding grade | Rooms and uses | Evidence |
| --- | --- | --- | --- | --- |
| Ground | about −3.0 | about 3 m (one storey; the main floor is +1.1, six to seven risers above the plaza) | PCED offices, Disability Resource Center testing, Purdue Testing Center, Conference Services, Financial Aid, Admissions offices, Student Organizations; light-less cores; the Loeb house, the Loeb lobby strip and Fowler Hall are marked "open to below" here, so both auditoria reach down into this storey | PLAN `pmu_plan_ground`; storey count from the 1958 section `ea_1946` (E for the exact depth) |
| Basement | about −7.0 | about 7 m | Envision Center, production support under the Loeb stage, mechanical rooms, tunnels to the north and east | PLAN `pmu_plan_basement`; `ea_1946` (E for the exact depth) |

CAMPUSDB room numbers are not publicly posted for these levels, so rooms are named as on the PMU plans.

## 5. What is evidence and what is estimate

- **Evidence (PLAN/PHOTO/MAP):** room positions, numbers and extents across 1F–4F (±0.5–1 m), published PMU room capacities, Loeb (`183`) and Fowler (`130`) seating/finishes, Loeb working stage footprint (`34×38 ft`) and `2H10` upper balcony lobby + dog-leg stairs, West Foyer mural and marble lower wall, corridor/lounge finishes, Welcome Center (`102`), Admissions, Team Store (`110` glass storefront) and South Lobby (`1H21` 4 marble columns + red/green terrazzo), Ringel Gallery (`134` light hardwood + white walls), HSSE (`135` 1F–3F zones + `462` 4F Archives finishes), renovated 1F Theatre (**west-facing**, 9 rows, ~165–185 seats, north pipe-rail ramp, black open plenum + diamond wood clouds), and Trustees Room (`326` carpet, white walls, wood podium).
- **Estimates (E):**
  - compressed house rakes (+1.1 → +0.1 to stay ≥ 0) and exact per-row seat splits
  - generic table/chair furniture inside 2xx/3xx meeting rooms/classrooms (interior photos of generic 2xx/3xx rooms are not publicly posted), HSSE rotunda balustrade detail, and NE-block administrative office interiors
  - Loeb gridiron height (~+21; touring tech rider is not public) and lobby stair handrail details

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
