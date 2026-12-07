# Stewart Center — second-pass research dossier

**Queue rank:** 16 · **Stable building ID:** stewart_center · **Owner:** Rossen · **Asset:** `modular/buildings/stewart_center.blend` (collection `Asset_stewart_center`)

**Second-pass research (Rossen next30 batch, 2026-12-07).** This section supersedes the 2026-10-30 pass (kept below as "Earlier research pass") wherever they conflict. The earlier pass had no oriented south, north or east views, no roof data and an unregistered portico photo. This pass adds:

- **Archival photographs (1955–1982, Purdue e-Archives).** A near-orthographic south elevation (ea_1332), an aerial of the south and SE faces (ea_1348), close views of the south face (ea_1328, ea_1321, ea_1339), an elevated 1982 south view across State Street showing the SW/SE pavilions and penthouse (pulibraries_150_south_1982, plus 1:1 crop pulibraries_150_pavilions_crop), and a 2005 SW aerial oblique (ea_2770_aerial_2005).
- **West-face photographs.** Eleven archival views of the west face and entrance (ea_1323–1338) and a recent drone photograph of the NW/west faces (pced_stew_clean).
- **Modern south, north-east and roof views.** A 2020s SE drone oblique showing present-day south mullions, reddish-brown and light-grey ribbed spandrels, and SE pavilion doors/ramp (pmu_stewart_1_se_drone), a modern color ground photo from Academy Park Clapping Circle showing the NE block north entrance, pale limestone ground storey, white double doors and steps/ramp (pced_academy_park_stew_ne), a 2019 SE oblique from Hawkins Hall (wm_hawkins_se_oblique), and 2018 & 2023 3-inch leaf-off IndianaMap orthophotos (indiana_ortho_2018_leafoff, indiana_ortho_2023_leafoff).
- **1958 & 2008 drawings.** Attic plan, second-floor plan and longitudinal section (ea_1945–1947), plus Loeb main/balcony plans (ea_2806_2807_loeb_plans).
- **The 1913 University Library & 1933 stacks.** Ten archival photos and plans (ea_lib_*); it survives as the NE block.
- **Measured roof and heights.** 2017 Indiana statewide LiDAR (USGS 3DEP EPT).
- **Floor plans.** The five posted 02/2023 Purdue Memorial Union CAD floor plans (basement to third floor) plus two 2026 vector CAD AED plans of the SW and SE wings (oep_stew_130a_aed_plan, oep_stew_1f_se_aed_plan).
- **Interior photographs & 3D library map.** Loeb Playhouse, Fowler Hall, West Foyer mural, corridors and lounges, Welcome Center, Admissions, renovated 1F Theatre, Ringel Gallery (ringel_gallery_pyp6), HSSE Library & 4F Archives (hsse_3d_map_2021, libblog_hsse_asc_sheet), and Trustees Room STEW 326 (bot_stew326_trustees_2024).

Every source is listed in `audit/stewart_center/second_pass/reference_index.json` (89 entries), with snapshots in `audit/stewart_center/second_pass/sources/`. The interior is covered in `interior_layout.md` in this folder. Coverage is in `coverage_matrix.md`, viewpoints in `viewpoint_log.json`, conflicts with the first-pass asset in `discrepancy_checklist.md`, and gap-closing status in `research_report.md`.

Values marked **(M)** are measured: LiDAR, footprint, leaf-off orthophotos, or a CAD plan registered to the footprint (`PLAN`). Values marked **(P)** are read from photographs by proportion against measured spans (about ±0.3 m on the south face, ±0.5–1 m elsewhere). Values marked **(E)** are estimates.

## 1. Frame, footprint, identity

- **Local frame:** metres, +X east, +Y north. The origin is the manifest placement origin, campus XY (91.04999828338623, −253.375). Local z = 0 is the 2017 LiDAR ground median around the building, 188.52 m NAVD88 **(M)**.
- **Footprint:** Purdue campus GIS OBJECTID 615 (54 vertices; same complex as FID 262, IoU 0.985 from the earlier pass). In local coordinates, anticlockwise from the NE block's NW corner:

  (12.33,20.5) (12.75,31.66) (26.9,31.68) (26.9,30.25) (30.14,30.23) (30.14,34.37) (34.27,34.36) (34.27,36.35) (41.83,36.33) (41.83,33.86) (35.01,33.87) (34.95,30.23) (36.8,30.34) (36.8,31.78) (51.0,31.76) (50.96,9.44) (49.63,9.45) (49.6,−2.64) (51.28,−2.64) (51.27,−5.82) (51.66,−5.79) (51.65,−14.58) (51.1,−14.69) (51.3,−19.04) (60.11,−19.06) (60.12,−24.27) (64.01,−24.27) (64.27,−34.18) (60.37,−34.18) (60.39,−46.24) (40.15,−46.37) (40.16,−49.53) (25.12,−49.62) (25.11,−46.46) (−28.51,−46.71) (−28.49,−49.9) (−43.4,−49.96) (−43.41,−48.27) (−70.54,−48.36) (−70.66,−12.27) (−73.11,−12.42) (−73.09,−7.73) (−72.09,−7.74) (−72.11,2.7) (−73.08,2.7) (−74.07,6.79) (−74.15,37.24) (−38.82,37.33) (−38.83,42.03) (−24.46,42.06) (−24.45,37.18) (−14.1,37.2) (−14.07,20.59)

- **Orientation:** the ring's long walls run within 0.3° of the local axes. The ring is the wall line at grade **(M, ±0.5 m GIS digitising)**.
- **Identity:** Stewart Center was built 1954–58 as the Memorial Center. It wrapped the 1913 University Library (the NE block) and rebuilt Fowler Hall, and was renamed in 1972.
- **There is no columned portico on any face.** The six-column pedimented portico photo ("P1" in the earlier pass) does not match any face. The evidence against it:
  - the orthographic south elevation ea_1332
  - the 1958 aerial ea_1348
  - all eleven west views
  - the LiDAR roof plan
  - the GIS ring, which has no projection that could hold a portico

  The first-pass "south portico" is therefore removed (see `discrepancy_checklist.md`).

## 2. Massing zones and heights (2017 LiDAR, first-return 0.5 m DSM, 85th percentile, ±0.3 m) (M)

| Zone | Plan extent (local m) | Walls / roof |
| --- | --- | --- |
| A Loeb house block | X −74.15..−38.8, Y 7.2..37.3 | Brick walls to the eave at 13.0, limestone cornice. Red clay-tile hip band rising to a flat deck at 16.0. Hips on the W, N and S sides; on the S side the deck merges with the main block for X −53..−38.8. |
| B Fly tower (Loeb stage house) | X −38.8..−24.5, Y 7.5..42.06 | Plain brick box, flat roof at 23.3–23.6. Roof hatches, a mast and a vent pipe. |
| C Scene shop | X −24.5..−14.1, Y 7.5..37.2 | Flat roof at 9.5 with limestone coping. |
| D North strip and dock | X −14.1..12.3, Y 15.3..20.5 | Flat roof at 5.0. Loading yard at grade to the north. |
| E Main block and south wing | Main block X −57.5..12.3, Y −28..15. South wing X −43.4..60.4, Y −49.96..−19.1. | Brick to the eave at 13.0 with a limestone cornice band (12.6–13.0). Tile hip band about 4 m wide rising to a flat membrane deck at 16.0 (slope about 37°). Two south pavilions with their own hips meeting the deck. Domed roof ventilators on the deck (ea_1348). Penthouse at X −24..8, Y −29..−19, top 20–21. The east edge of the main block (X ≈ 12.5) rises sheer to 16 beside a 1.5–2 m light slot at X 13–14.5. |
| F West wing (Fowler block), West Foyer | X −70.6..−57.5, Y −48.4..7.0; widens to X −44 for Y −48.4..−28 (Fowler Hall) | Flat roofs at 9.5 with a deep limestone coping. The main entrance projection is at X −73.1/−72.1, Y −12.4..6.8. |
| G NE block (1913 University Library, 1933 stacks) | X 12.3..51.0, Y −19.0..31.8 | South range (Y −19..−4.6): eave about 11.5–12, hip band to a deck at 14–15. Two N–S wings (centres X ≈ 19.6 and 43.5, about 9 m wide): eaves 12.5–13, ridges at 16.5–17, hipped north ends with small dormers. Stacks between the wings with a flat roof at 11. Low porch/steps at X 30–42, Y 31.7–36.4 (below 3 m in LiDAR). |
| East vestibule (ring bump) | X 60.1..64.3, Y −34.2..−24.3 | Nothing above 1.5 m in LiDAR. Read as an at-grade entrance landing with steps and rails in front of an east door (E). |

The fly tower top (23.3–23.6 m) exceeds the manifest Z max of 22.5 m. The manifest bound was a first-pass estimate; see the handoff for the manifest update. Plan bounds stay inside the manifest's XY bounds.

## 3. Levels (section ea_1946, PMU plans, photos, LiDAR)

| Level | Local z (m) | Basis |
| --- | --- | --- |
| Basement (PMU "basement") | −7.0 | E; 1958 section shows two levels below the main floor |
| Ground (PMU "ground") | −3.0 | E; fully below grade on all faces (LiDAR ground is flat ±0.5 m; south street side +0.9) |
| First / main (PMU "first") | +1.1 | P; about 6–7 risers up from the west plaza at the entrance (pced_stew_clean, ea_1324, ea_1326); first-floor sills 1.7 on the south face |
| Second | +5.2 | P; hidden behind the vertically ribbed spandrel band (~4.1–6.0 on the tall south/east bays; ~4.4–6.0 on the SW/SE pavilion portals) |
| Third | +9.0 | P; behind the limestone belt course (9.3–9.8); third-floor windows 9.8–11.6 |
| Attic / roof space | +12.6 | P; behind the cornice band; ea_1946 shows the attic under the roof |
| Eave / deck | 13.0 / 16.0 | M |
| West wing, Fowler and scene-shop roofs | 9.5 | M |
| Fly tower roof | 23.3–23.6 | M |

All main-block floors are 3.8–4.1 m apart (section ea_1946 shows roughly equal storeys). The Loeb house and Fowler Hall are full-height rooms. The Loeb house floor rakes from about +1.1 at the rear to about −1.9 at the orchestra pit rail (E; the PMU ground plan marks the house "open to below"). Fowler Hall rakes about 1.2 m towards its west stage (E).

## 4. Opening schedules by face (P unless marked)

### 4.1 South face (ea_1332 near-orthographic, pmu_stewart_1_se_drone 2020s SE drone, pulibraries_150_south_1982, ea_1348 aerial, ea_1328, ea_1321, ea_1339, oep_stew_130a_aed_plan, oep_stew_1f_se_aed_plan), west to east

1. **Fowler block**, X −70.54..−43.4, wall at Y −48.36. 9.5 m high.
   - Plain brick in three panels between four flat limestone pilasters, about 0.9 m wide, at X ≈ −70.1, −63.4, −49.7 and −43.9.
   - Limestone coping 8.9–9.5, limestone base course 0–0.6.
   - **Out-swinging double service door** (`130C`, 2 leaves, ~1.8 × 2.4 m) near the west end at **X ≈ −67.5** (`oep_stew_130a_aed_plan`, `PLAN`).
   - **No windows.**
2. **SW pavilion**, X −43.4..−28.5, projecting to Y −49.96. Eave 13.0, own hip roof (`pulibraries_150_pavilions_crop`, `ea_1328`, `ea_1332`, `oep_stew_130a_aed_plan`).
   - Limestone cornice band 12.6–13.0; third-floor group of **three equal 2-light windows (`2–2–2`)** (each ~2.2 m wide, 9.8–11.6 m, aligned over the 2-column portal bays) at X ≈ −39.0, −36.0, −33.0 (`pulibraries_150_pavilions_crop`, `ea_1328`).
   - Belt course 9.3–9.8.
   - **Three tall limestone-framed entrance bays (`1H17`)** in a shared surround, X −40.5..−31.4 (each ~2.6 m wide with 0.45 m stone piers; all metalwork in light-grey/off-white frames):
     - Glazed out-swinging **double doors (1 pair/bay = 6 leaves total)** at **1.1–3.1** (`oep_stew_130a_aed_plan`, `pulibraries_150_pavilions_crop`).
     - **2-light glazed transom** at **3.2–4.4** (approx. 3.15–4.1/4.4).
     - **Full-bay-width light-grey vertically ribbed spandrel panel** at **~4.4–6.0** (top flush with the 6.0 m main-bay spandrel top; central vertical mullion stops at the spandrel bars), completely hiding the +5.2 second-floor slab of `Room 226`.
     - **2-light upper glazing (`2 columns × 1 row`, no transom bar)** at **6.0–8.1**, with interior white roller shades/blinds partially drawn (`pulibraries_150_pavilions_crop`).
     - Limestone steps across the front up to the +1.1 landing.
3. **Main section**, X −28.5..25.1, wall at Y −46.6. **Eight bays at 6.65 m centres:** X −24.8, −18.15, −11.5, −4.85, 1.8, 8.45, 15.1, 21.75 (`ea_1348`, `pulibraries_150_south_1982`).
   - **Tall window per bay (`pmu_stewart_1_se_drone` + `pulibraries_150_pavilions_crop`):** 4.4 m wide, **four vertical columns** framed by **continuous off-white / light silver-grey vertical mullions running unbroken from 1.7 to 8.1**, limestone surround 0.35 m:
     - First-floor glazing **1.7–4.1**: 4 tall undivided vertical lights (`4 columns × 1 row`).
     - **Warm reddish-brown / terra-cotta vertically ribbed metal spandrel panels** (`RGB ≈ 166,118,92` in sun / `144,102,77` angled, closely matching the brick colour; split into 4 panels by the continuous off-white vertical mullions) at **4.1–6.0**, concealing the +5.2 second-floor slab (`pmu_stewart_1_se_drone`). (In 1958/1982 B&W photos they register the same medium-dark grey as the red brick.)
     - Second-floor glazing **6.0–8.1**: 4 tall undivided vertical lights (`4 columns × 1 row`, no exterior transom bar; partially drawn white interior shades/blinds create horizontal lines inside each pane).
     - Limestone sill.
   - **Third-floor window per bay:** 3.2 m wide, **three vertical lights** in off-white/silver-grey frames, 9.8–11.6, limestone surround, aligned over each bay (`pmu_stewart_1_se_drone`).
   - Belt course 9.3–9.8, cornice band 12.6–13.0, limestone base course 0–0.7; brick between the bays.
4. **SE pavilion**, X 25.1..40.15, projecting to Y −49.6. Eave 13.0, own hip — **identical architectural twin of the SW pavilion** (`pmu_stewart_1_se_drone`, `pulibraries_150_pavilions_crop`, `oep_stew_1f_se_aed_plan`).
   - **Third-floor windows are three equal 2-light units (`2–2–2`)** at 9.8–11.6 (`pmu_stewart_1_se_drone`, `pulibraries_150_pavilions_crop`; a bare tree branch across the middle window in `pmu_stewart_1_se_drone` mimicked a third mullion at low resolution).
   - **Three tall entrance bays (`1H16`)** in a shared limestone surround, X ≈ 28.5..37.1, identical bottom-to-top to `1H17`: off-white/light-grey framed glazed **double doors (3 pairs = 6 leaves)** at **1.1–3.1**, **2-light glazed transom** at **3.2–4.4**, **light-grey vertically ribbed spandrel panel** at **~4.4–6.0** (hiding the +5.2 slab of `Room 206`), and **2-light upper glazing** at **6.0–8.1** with white interior blinds; wide front steps to the walk plus an **east-side L-shaped concrete/brick ADA ramp** with handrails.
5. **East section**, X 40.15..60.4, wall at Y −46.3.
   - Three tall 4-column bays (identical off-white continuous mullions and reddish-brown vertically ribbed 4.1–6.0 spandrels as the main section) at X ≈ 43.4, 50.0, 56.6, with three 3-light third-floor windows above (`pmu_stewart_1_se_drone`, `ea_1348`).

### 4.2 East face (ea_1348, oep_stew_1f_se_aed_plan, pmu_plan_first/second/third, ea_lib_777/774/776/780/1902/1904/1932)

1. **South wing east face**, X 60.4, Y −46.24..−34.18.
   - Three tall bays (3 lights, ~2.8 m wide, 1.7–8.1, same spandrel band) at Y ≈ −43.6, −39.9, −36.2, with three third-floor 3-light windows above (`ea_1348`). Belt course and cornice continue around the corner.
2. **East entrance (`1H15`)**, Y −34.2..−24.3, in the X 60.4 wall (`oep_stew_1f_se_aed_plan`, `indiana_ortho_2023_leafoff`).
   - **Two pairs of out-swinging double doors (4 leaves total)** centred at **Y ≈ −29.2** opening onto the at-grade concrete landing/steps inside the GIS bump (X 60.1..64.3; nothing above 1.5 m in LiDAR). Immediately north (`Y −27.5..−24.3`, stair `1S01`) the east wall is solid brick (`PLAN`).
3. **South wing north-east end**, X 60.4, Y −24.3..−19.1.
   - Room `101` storage has **one tall east window bay at Y ≈ −21.7** (`oep_stew_1f_se_aed_plan`, `pmu_plan_second/third`), continuing the 2F/3F bay rhythm above.
4. **NE block east face** (1913 University Library), X ≈ 49.6..51.66, Y −19.04..31.78 (`pmu_plan_first/second/third`, `ea_lib_780_plan_1913`, `ea_lib_1904`, `pced_academy_park_stew_ne`).
   - 1913 style: red brick, high pale limestone base, limestone belt course and sills, white-painted multi-pane sashes (`pced_academy_park_stew_ne`), hipped red clay-tile roof with dormers (`indiana_ortho_2023_leafoff`).
   - **Window bays across three plan segments (`PLAN` + `ea_lib_780_plan_1913` + `ea_lib_1904` symmetry):**
     - *North wing east wall* (`X = 51.0, Y 9.44..31.76`): **5 window bays** (`Y ≈ 12.0, 16.2, 20.5, 24.8, 29.0`) on two main storeys.
     - *Recessed neck* (`X = 49.6, Y −2.64..9.45`): **2–3 window bays** (`Y ≈ +0.8, +5.8`) on two storeys, no exterior door.
     - *South 1913 east end pavilion* (`X = 51.1..51.66, Y −19.04..−2.64`, `Bursar` 1F + double-height `Meeting Room 279` 2F/3F): mirror twin of the 1913 west gable pavilion (`ea_lib_1904`, `ea_lib_780_plan_1913`), with classical limestone gable trim at `Y −14.6..−5.8`, wide multi-pane 1F window group below the belt course and tall arched/multi-pane 2F/3F window above (`PLAN` shows 3 window openings across `Y ≈ −4.2, −10.2, −16.2` and no exterior door).

### 4.3 West face (pced_stew_clean drone photo; ea_2770_aerial_2005; pmu_plan_third; ea_1323–1338)

1. **Loeb block west face**, X −74.15, Y 6.8..37.24. Brick to 13.0.
   - Limestone string course at ~8.0; **six small square windows (~0.9 m) at 10.6–11.5**, centred at ~3.0 m centres (lighting the +9.0 3F projection/mech strip); cornice band 12.6–13.0, tile hip band above.
   - At grade (`z 1.1–4.0`): a shared **~15.0 m wide Bedford limestone surround (`Y ≈ 14.8..29.8`)** divided into **5 structural bays** (`ea_1336`, `ea_1323`, `pced_stew_clean`, `pmu_plan_first`):
     - **South end bay (`1H06`, `Y ≈ 15.0..17.0`):** out-swinging **glazed metal double doors (`1.1–3.1`) with transom (`3.1–4.0`)**, approached by a 6-riser exterior limestone stair with metal handrails.
     - **Three central bays (`Y ≈ 17.2..27.4`):** 2-light glazed windows over opaque lower sill/spandrel panels behind a low exterior planter/cheek wall.
     - **North end bay (`1H07`, `Y ≈ 27.6..29.6`):** matching out-swinging **glazed metal double doors (`1.1–3.1`) with transom (`3.1–4.0`)** and 6-riser exterior limestone stair.
2. **Main entrance projection (West Foyer)**, Y −12.42..6.79. End piers at X −73.1; central recess at X −72.1 (Y −7.74..2.7). Flat roof at 9.5 with deep limestone coping.
   - **Three very tall limestone-framed bays** (3.0 m outer width, 0.7 m gaps, centres Y −6.1, −2.5, 1.1; frames 0.4 m wide × 0.3 m deep, z 1.1–7.7), each holding a `4×3` upper glazing grid (4.4–7.3), decorative metal grille band (3.7–4.4) and double doors with sidelights (1.1–3.7).
   - Six-riser limestone stair across the recess to +1.1 with metal handrails and cheek walls carrying lamp pylons (`ea_1331`); small windows in end piers (**3 in south pier, 2 in north pier**).
3. **West wing**, X −70.6, Y −48.36..−12.27.
   - Long blank brick wall, 9.5 m high, deep limestone coping (8.9–9.5) and base course; **no windows**.
   - **One carved limestone relief panel** ~3.0 m wide × 4.2 m tall, centred at **Y ≈ −37.5 (±1.0 m)**, z 2.7–6.9 (`ea_2770_aerial_2005`, `ea_1327`, `ea_1338`).
4. **Main block and south-wing west setback walls** above the 9.5 m West Foyer, West Wing and Fowler roofs (`pced_stew_clean`, `pmu_plan_third`, `ea_1335`, `lidar2017`):
   - **Main block west wall at `X = −57.5`, `Y = +7.2..−27.2`:** **Exactly THREE 3-light third-floor windows (`z 9.8–11.4`, ~3.2 m wide, off-white frames in limestone surrounds)** centred at **`Y ≈ −2.6, −9.8, −17.2`** (each ~7.3 m centre-to-centre, lighting the HSSE 3F reading room; `Y +7.2..+0.4` at the north stair/restroom core and `Y −19.8..−27.2` at the SW stair/restroom core are solid blank brick). At `Y ≈ −27.2..−28.0` (`lidar2017` `M`), the 3F wall and clay-tile hip step 14.1 m east to `X = −43.4`.
   - **South-wing west wall at `X = −43.4`, `Y = −27.2..−48.3` (above Fowler Hall's 9.5 m roof):** **ONE 3-light third-floor window (`z 9.8–11.4`)** centred at **`Y ≈ −29.8`** (west end of the 3F main corridor `3H01`, visible on the right in `ea_1335`); south of `Y = −31.8` (`stair 3S04` and `STEW 326`) is solid blank brick.
5. **Fly tower west face** above the Loeb deck. Plain brick, vent pipe, parapet coping (`pced_stew_clean`, `ea_1335`).

### 4.4 North face (pmu_plan_first/second/third, indiana_ortho_2023_leafoff, indiana_ortho_2018_leafoff, lidar2017, pced_academy_park_stew_ne)

No frontal ground/drone photograph exists for the western/central north service yard (`X −74..+12`), while `pced_academy_park_stew_ne` shows the NE block north end directly from Academy Park (`PLAN` + 3-inch leaf-off orthophotos `M` + LiDAR `M` fix all door/window plan positions):

1. **Loeb block north wall**, X −74.15..−38.82, Y = 37.25 (brick to 13.0 `M`, cornice and tile hip band).
   - **Zero windows** on 1F, 2F and 3F (`PLAN`).
   - **Three out-swinging 1F double egress doors** (~1.8 m wide, ~2.3 m high `E`, with concrete exterior pads/steps visible on `indiana_ortho_2023_leafoff`): a pair at **X ≈ −63.2** and **X ≈ −59.5** (NW house/corridor exits) and one at **X ≈ −41.5** (side-stage exit).
2. **Fly tower** (`X −38.83..−24.46, Y = 7.2..42.06`, 23.3–23.6 m `M`).
   - Footprint reaches south to `Y ≈ 7.2` (`lidar2017` `M` + `indiana_ortho_2023_leafoff`, interrupting the main-block north clay-tile hip band across `X −38.83..−24.46`). North wall (`Y = 42.06`) and E/W returns (`Y 37.2..42.06`) are **completely blank brick — zero doors and zero windows** (`PLAN`, `indiana_ortho_2018_leafoff`).
3. **Scene shop** (`X −24.45..−14.10, Y = 7.5..37.20`, flat roof 9.5 m `M`) **and main-block wall above it (`Y ≈ 7.5`)**.
   - North wall (`Y = 37.20`): **one out-swinging double egress door at X ≈ −17.8** (stair `1S08`) and **no scenery door or windows** (`PLAN`, `indiana_ortho_2023_leafoff`).
   - East wall (`X = −14.10`, facing the asphalt loading apron): blank brick from `Y 25..37.2`, with the **wide scene-shop/shipping loading bay opening at Y ≈ 21.0..24.5** (`PLAN`).
   - Main-block 3F north wall above the 9.5 m scene-shop roof (`X −24.46..−14.10, Y ≈ 7.5`, under the 13.0 m tile hip eave): **solid blank brick — zero windows** (`pmu_plan_third` 3× zoom confirms the marks along `Y ≈ 7.5` are structural column squares on the 5.6 m grid, not windows).
4. **North strip, loading dock and main-block north wall** (`X −14.10..+12.33`).
   - Enclosed 3-storey main north wall runs along **Y ≈ 14.2** (`X −14.1..+12.3`). Projecting north of it (`Y 14.2..20.5, X −14.1..+8.5`) is the **5.1 m high** (`lidar2017` `M`) covered dock/platform structure; north of `Y = 20.5` is open at-grade asphalt truck court (`lidar2017` median −0.04 m; three box trucks backed into `X −14..0` in `indiana_ortho_2018_leafoff`).
   - Along `Y = 14.2`: 1F has a receiving door (`X ≈ −11.5`), freight-elevator/dock doors (`X ≈ −5.5..−3.0`), and east link `RAMP UP` (`X +5.0..+12.3`, exit door near `X ≈ +7.5`); above the 5.1 m dock roof, **both 2F (`z +5.2`) and 3F (`z +9.0`) have 6 windows** (`2` west of the elevator core at `X ≈ −12.5, −8.5`, and `4` east of the core at `X ≈ −0.5, +2.8, +6.2, +9.5`) (`pmu_plan_second`, `pmu_plan_third`).
5. **NE block north end**, X 12.75..51.0, Y 30.23..36.35 (`pced_academy_park_stew_ne`, `pmu_plan_first`, `indiana_ortho_2018_leafoff`, `indiana_ortho_2023_leafoff`, `lidar2017`, `ea_lib_1904`).
   - **No protruding porch block or awning (`lidar2017` max height across the entire GIS L-bump `X 30.14..41.83, Y 30.5..36.35` is `≤ 1.2 m` `M`):** the GIS L-polygon is the **open exterior concrete landing + north steps + east-west ADA ramp**:
     - Recessed north wall at **`Y = 30.23` (`X 26.9..36.8`, flat roof `11.5–12.1 m` `M`):** pale Bedford limestone ground-storey facade (`z ≈ 0.0–4.0 m`) under red-brick upper stack walls, holding **two pairs of white-framed glazed double doors (4 leaves total) with a white-mullioned multi-light transom** at **`X ≈ 30.5..34.2`** (`doors z ≈ +1.1–3.1, transom ~3.1–3.8`), flanked by narrow 1F windows at `X ≈ 28.5, 35.5` (`pced_academy_park_stew_ne`, `pmu_plan_first`).
     - **Entrance landing & north steps:** concrete landing at `z = +1.1 m` (`X ≈ 30.14..34.95, Y ≈ 30.23..33.0`), with **concrete steps descending north** (`X ≈ 30.14..34.27, Y ≈ 33.0..34.37`, `z = +1.1 → 0.0 m`) and black metal pipe handrails (`pced_academy_park_stew_ne`, `lidar2017`).
     - **Concrete ADA ramp (`X ≈ 34.27..41.83, Y ≈ 33.86..36.35`):** starts at grade at the **east end (`X = 41.83, z ≈ 0.1 m`)** and **climbs west (`−X`, ~7.6 m run)** to a turning platform (`X ≈ 34.27..35.01, z = +1.1 m`) that joins the entrance landing, bounded by dark metal pipe rails (`indiana_ortho_2018_leafoff`, `indiana_ortho_2023_leafoff`, `pced_academy_park_stew_ne`, GIS ring).
   - **NE wing north end** (`X 36.8..51.0, Y = 31.78`): **3 window bays per storey on two main storeys** (`X ≈ 39.2, 44.0, 48.5`), white multi-pane sashes, high pale limestone base (`z 0–4.0`) and belt course (`pced_academy_park_stew_ne`, `PLAN`).
   - **NW stacks wing north end** (`X 12.75..26.9, Y = 31.68`): **3 stack window bays** (`X ≈ 15.5, 20.0, 24.5`) across stack tiers, pale limestone belt course (`pced_academy_park_stew_ne`, `PLAN`, `ea_lib_1904`).

## 5. Roof (M: LiDAR, indiana_ortho_2023_leafoff, Esri; P: ea_1348, pulibraries_150_south_1982, wm_hawkins_se_oblique)

- **Main block, south wing and Loeb block:** red clay-tile hip bands from the eave at 13.0 to the deck at 16.0, ~4 m wide (slope ~37°). Light grey membrane decks with domed ventilators (`ea_1348`), valleys at the south pavilions, and merged Loeb/main deck across X −53..−38.8.
- **Fly tower:** flat light membrane (23.3–23.6 `M`), parapet coping, a **4.0 × 12.5 m rectangular 6-panel smoke-vent skylight** at **X ≈ −33.5..−29.5, Y ≈ 21.0..33.5** (`indiana_ortho_2023_leafoff`), circular vent/equipment near X ≈ −26.0, Y ≈ 40.5, and west vent pipe.
- **Penthouse:** brick box at X −24..8, Y −29..−19, top 20.0–20.8 (`M`), limestone coping, rectangular mechanical louvers near the west and east ends of the south wall, and a tall vertical exhaust stack rising behind the east-central roof (`pulibraries_150_south_1982`, `wm_hawkins_se_oblique`).
- **Flat roofs & light slot:** West Foyer, west wing, Fowler block and scene shop (9.5 `M`) and north dock roof (5.1 `M`) have flat membranes and limestone coping. Between the main block (`X ≈ 12.5`) and NE block (`X ≈ 14.5`) runs a narrow N–S roof valley/slot (`indiana_ortho_2023_leafoff`).
- **NE block:** red clay-tile hipped roofs with **13 small hipped dormers confirmed present today** (`indiana_ortho_2023_leafoff`, `wm_hawkins_se_oblique`: east N–S wing has 1 north, 2 east, 2 west-court; west N–S wing has 1 north, 2 east-court; south range has 3 south, 2 east); flat roof at 11.3–11.5 `M` over the central 1933 stacks with 4 small RTUs/skylights.

## 6. Materials and colours (P from modern colour photos pmu_stewart_1_se_drone, pced_stew_clean, pced_academy_park_stew_ne)

- **Walls:** red-brown face brick in running bond; 1958 brick closely matches the 1913 library brick.
- **Trim:** warm pale-grey Bedford limestone (base course, belt course, cornice band, copings, pilasters, window/door surrounds, NE `Y = 30.23` ground-storey facade, west relief panel, steps and cheek walls).
- **Roofs:** red-orange clay tile on all hip bands and 1913 wings; light grey/white membrane on flat decks (darker grey ballast on Loeb deck).
- **Windows & spandrels:** **off-white / light silver-grey painted/anodised metal window and south-portal frames** (`pmu_stewart_1_se_drone`, `pced_stew_clean`), **white multi-pane sashes and white north-entrance double doors** on the 1913 NE block (`pced_academy_park_stew_ne`); **warm reddish-brown vertically ribbed 4-panel metal spandrels** (`RGB ≈ 166,118,92` sunlit / `144,102,77` angled, matching the brick tone, with continuous off-white vertical mullions running through) in the tall south/east main bays (`4.1–6.0`), and **light-grey vertically ribbed spandrels** (`~4.4–6.0`) in the SW and SE pavilion portals (`pmu_stewart_1_se_drone`, `pulibraries_150_pavilions_crop`).
- **West entrance:** dark/anodised doors with decorative light metal grille band on West Foyer.
- **Plaza & ramps:** concrete paving panels, limestone steps, and concrete/brick ADA ramps with dark metal pipe rails at the SE (`1H16`) and NE north (`Y = 30.23`) entrances.

## 7. Measured vs estimated summary

- **Measured (M / PLAN):**
  - footprint, all roof/eave/dock/ramp heights (`lidar2017`), leaf-off roof features/ramps/walks (`indiana_ortho_2023_leafoff`)
  - CAD floor-plan registrations (`pmu_plan_first/second/third`, `oep_stew_*_aed_plan`, ±0.5–1 m), fixing door/window X/Y positions on all four faces including the north service wall, west setback walls (`3` on `X = −57.5`, `1` on `X = −43.4`), and NE block
  - south-face bay rhythm (8 + 3 + 3 + 3 bays)
- **Photo proportion (P):**
  - window/door heights, mullion subdivisions (`4-col` undivided 1F/2F lights with continuous off-white mullions through reddish-brown ribbed spandrels; `2–2–2` 3F windows and `~4.4–6.0` light-grey ribbed spandrels on both SW and SE pavilions) (`pmu_stewart_1_se_drone`, `pulibraries_150_pavilions_crop`, `pced_stew_clean`, `pced_academy_park_stew_ne`)
  - West Foyer portal, Loeb west window row, West-wing relief panel (`Y ≈ −37.5 ± 1 m`), and `X = −57.5` / `X = −43.4` west setback windows
- **Estimated (E):**
  - sill/head heights of doors and windows on the unphotographed western/central north service walls (`X −74..+12`) and tree-screened lower Grant St east bays
  - below-grade floor elevations (`−3.0`, `−7.0`, not modelled)

## 8. Remaining uncertainties

- **North service yard frontal elevation (`X −74..+12`):** plan X/Y positions and counts are fixed by CAD plans and leaf-off orthos (`§4.4`), while `pced_academy_park_stew_ne` covers `X 12.75..51.0`; north service door/window vertical dimensions on `X −74..+12` remain `(E)`.
- **NE block Grant Street lower elevation:** bay positions (`5 + 2–3 + 1913 east gable`) and 1913 trim/sash style are fixed by `PLAN` + `ea_lib_780_plan_1913` + `ea_lib_1904` + `pced_academy_park_stew_ne`, though trees screen a modern frontal Grant St ground shot.
- **Below-grade levels & full auditorium rakes:** documented from plans/sections in `interior_layout.md` §4 but omitted below `z = 0` per the render-harness ground constraint.

## Earlier research pass (2026-10-30; superseded where it conflicts with the sections above)

**Queue rank:** 16

**Stable building ID:** stewart_center

**Queue GIS reference:** Purdue campus BuildingShapesZip4 layer 0, FID 262 (STEW, Stewart Center)

**Modeling owner:** Rossen (preserved)

**Research pass:** 2026-10-30; prepared with major gaps

**Scope:** Exterior evidence and building brief only. No geometry, asset, placement, grade or master changes.

### Identity, date and footprint

The subject is the named Stewart Center complex at 128 Memorial Mall. Use the current Purdue campus map's FID 262 as the ranking and location reference. The historic Purdue campus buildings service's OBJECTID 615 also identifies STEW, Stewart Center, and has the same general footprint. These are separate GIS layers and are not surveys.

I projected both saved EPSG:4326 rings to EPSG:26916 (UTM zone 16N; metres) using pyproj, built planar polygons, then compared intersection, union and Hausdorff distance. FID 262 has 49 ring vertices, a 138.52 × 92.01 m bounding envelope and 10,150.20 m² polygon area. OBJECTID 615 has 54 vertices, almost the same envelope, and 10,195.76 m² area. Their intersection is 10,098.42 m²; intersection-over-union is 0.98545; symmetric difference is 149.12 m²; maximum boundary separation is 3.11 m. This strongly supports that both records describe the same mapped complex outline with small digitizing/version differences. Use the current FID 262 ring for this research identity; the existing R4 asset audit traces its shell to historic OBJECTID 615. Neither outline establishes surveyed wall offsets, facade heights, wings, roof shape or entrance position.

The GIS inventory fields NUM_LEVELS=8, CountOfFLO=8, and Extrution=84 are not validated against a vertical datum or units. Purdue Archives' building history calls out three floors in the central part, rather than giving a whole-complex floor schedule. Do not turn those GIS fields into an eight-storey elevation or 84-unit height. The old service also has a 484,279-square-foot inventory value; its scope and measurement method are not stated in the record inspected here. No building-wide measured height, eave, parapet, ridge, roof plan or dimensioned elevation was found in this pass.

Reference condition is the documented occupied complex around 2024–2026. The exterior photos are contemporary but undated at capture; the Purdue Agriculture page was published in November 2024. Street View provides a dated August 2019 west-side record. Construction history and the mural's 1961 dedication are historical context, not proof that every original finish is unchanged today.

### Current massing and connections

Treat the footprint as a large, irregular complex containing the historic central three-floor zone and adjoining wings, rather than as one simple rectangular hall. Purdue Archives says the 1954–1958 Memorial Center addition incorporated the existing University Library and reconstructed Fowler Hall; the building was renamed Stewart Center in 1972. The 2024 Road School maps identify Fowler Hall, Loeb Theater, HSSE Library, Ringel Gallery, Welcome Center, main entrance and a loading dock in the complex, with a route toward Purdue Memorial Union. Those maps are schematic and unscaled, so they confirm uses and connections but do not locate those rooms or doorways precisely on the GIS ring. The evidence does not establish which visible courtyard walls, stairs, ramps, terraces, loading structures or possible shared edges belong to independent adjacent assets.

The mural, The Spirit of the Land Grant College, is documented above the HSSE Library entrance and dedicated in 1961. Purdue's 2025 tour calls it a feature of the West Foyer Lobby. Place it as an interior feature unless an exterior view specifically demonstrates its outside face; available records do not geolocate an exterior mural panel.

### Exterior walkaround and face schedules

Directions below are geographic, north-up. The camera-to-wall location is calculated from the published panorama coordinates, not guessed from the model. Observed counts are minimums in the visible frame and never whole-facade totals.

| Face / view ID | Evidence-backed observation | Coverage limit |
| --- | --- | --- |
| **West — W1** | Google Street View, panorama 1oCxnoDPRMA9xs5nUJzouw, captured Aug 2019, camera 40.4248712, -86.9136961, heading 81.53° (east-northeast). Camera is 19.9 m west of FID 262 in EPSG:26916. A west-facing run shows at least three tall, deeply recessed pale-stone frames with large multi-level glazing; lower glazed door sections and horizontal transoms/mullions; red-brown brick fields between frames; a continuous light stone coping/parapet band; smaller low-level windows farther along; a raised landing, broad stairs and metal handrails at one bay. A tree and panorama crop obscure the rightward continuation; perspective prevents reliable widths or floor heights. | One low, oblique position only. Does not show the full north/south run, corners, roof, or service side. Capture predates current condition by seven years. No precise opening total is established. |
| **West — W2** | Purdue Archives COVID Stories, “Protect Purdue signage on Stewart Center,” July 2, 2021; caption explicitly says “View from Memorial Mall.” This independently dates and orients a west-side entrance/campus-facing view and records movable COVID banners as a temporary condition. | Archive image endpoint currently returns 410 Gone; page text was accessible but pixels were not. It is not counted as a newly inspected view. Do not model the banners. |
| **West-side framed entrance — W3** | Purdue Agriculture's November 2024 article photo (local 1200×800 snapshot) shows the same distinctive family of three tall limestone surrounds, divided multi-level glazing and lower glazed doors as W1. Because of that distinctive match and its article context, assign it to the west elevation as a strong visual match to W1. It shows reddish brick, deep stone reveals, vertical banner fixtures, entry doors, steps and metal rails. | Photo itself carries no compass label, capture timestamp, scale or calibrated lens; face assignment is visual inference, not georeferencing. People and banner fixtures are not permanent architecture. |
| **Other entrance / portico — orientation unregistered (P1)** | Purdue University Events' Stewart Center photo shows a second entrance composition: six pale round columns, capitals, entablature and pediment, recessed multi-bay glazing, broad stone stairs and flanking low stone/landscape walls. This is a separate documented entrance composition from the three deep frames seen in W1. | Single oblique with no compass, scale, date or camera coordinates. It cannot yet be assigned to a face or registered to a ring segment. Existing R4 audit calls its modeled portico the south entrance, but that label is not independently cross-checked against a georeferenced photo. |
| **North** | No inspected exterior photograph or dimensioned elevation in this pass establishes its opening run, corners, materials or roof edge. 2024 room map has no north arrow/orientation. | Unknown; do not mirror the west openings. |
| **East / Grant Street side** | No inspected current exterior view establishes this face. Road School plan labels a loading dock on a right-hand side of a schematic plan, but the drawing has no north arrow or registration points, so that label cannot be assigned to the geographic east wall. | Unknown, including exact loading-bay count, doors, ramps, service screens and PMU connection/hinge ownership. |
| **South** | No inspected, oriented exterior photo establishes the whole south elevation or its transitions to west and east. | Unknown; the model's local “south” designation is not external orientation evidence. |
| **Roof / overhead** | GIS gives a plan envelope only. No readable measured roof plan, close elevated oblique or inspected point cloud is registered to the complex in this dossier. | Roof divisions, slopes, internal lightwells, rooftop plant, parapet heights and transitions remain unknown. |

### Opening and detail brief for the observed west elevation

Start at the visible southern end only after a future registered image establishes that end; W1 does not show a trustworthy endpoint, so its reproducible schedule is frame-local rather than a full north-to-south count. In the W1 crop, record three visible tall portal/window groups as a minimum. Each has a strong limestone outer surround/reveal and tall rectangular divided glazing; lower zones transition to door-height glazing at the seen entry bay. Brick spans between surrounds. Smaller low-level window openings occur to the right of a tall group in the cropped scene, but foliage and image edge hide their total and exact sequence. Visible stairs meet a raised landing; straight metal rails follow the stair edges. There is not enough resolution to count every mullion consistently or characterize sash operation, fasteners, coping joints or masonry bond at construction-detail scale.

Across the inspected photos, the reliable material palette is red-brown brick, pale warm gray limestone or cast-stone surrounds/coping, clear reflective glazing with light-colored mullions, stone or concrete stairs, and painted metal rails. W1 is sunlit and W3 is overcast; their differing exposures confirm contrast between brick and pale trim, but neither is color-calibrated. Stone identity, brick bond, mortar color, glazing coatings, frame alloy and surface weathering are not analytically verified. No reliable roof color or roof covering is visible.

The portico in P1 has six round shafts in one frontal row, capitals and a broad horizontal entablature beneath a triangular pediment. Entry glazing is behind/between the columns; steps lead to its landing. These are silhouette-critical depth features. Dimensions, shaft fluting, exact spacing, capital profile, pediment pitch, handrail arrangement and relationship to the irregular shell are not measurable from this unscaled photo. Landscape hedges, retaining walls and paving are site elements and must be separated from the building envelope.

### Interior plan source and archive findings

The 2024 Purdue Road School PDF contains first-, second- and third-floor diagrams. The first-floor map places named destinations and adjacencies but has no scale, north arrow, CRS, survey points or dimension strings. It supports room-program/connection context only. Do not derive a georeferenced facade opening schedule or exact interior offsets from the diagram.

Purdue Archives identifies Stewart Center records UA 110 (1955–1980) as containing construction materials and floor plans. This is the strongest unresolved primary-source lead for dimensioned plans/elevations, but individual sheets were not inspected in this pass. Archives corporate-entity record and 2017 Libraries history support construction/addition, Fowler Hall/library and mural chronology. A saved archive image previously named source_archives_entrance_bw.jpg was inspected and is an interior room, so it is excluded from exterior evidence.

### Existing asset discrepancy checklist

The R4 remediation record says the shell was built from historic OBJECTID 615 and has a 16.5 m wall-top estimate and 22.5 m maximum assembly estimate; it also says the central three-floor history is known but no dimensioned elevation/roof plan was found. Current FID 262 almost matches that legacy footprint, as quantified above, so registered complex identity is consistent. However, R4's six-column portico is named as a south entrance while P1 has no geolocation and W1 independently confirms a distinct three-frame west face. This is an entrance-orientation/registration question, not proof the portico is on the wrong wall. Asset wall/roof heights, window cadence, roof equipment, trim sizes, stairs and interior-module offsets remain estimates or schematic placements according to the existing audit. No asset was opened or edited in this pass.

### Source register and provenance

1. **Current queue footprint:** Purdue University, [BuildingShapesZip4 FeatureServer layer 0](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0), saved feature FID 262 in [official_purdue_buildings_wgs84_snapshot.json](../../shared/official_purdue_buildings_wgs84_snapshot.json). Repository provenance says the snapshot was carried from an earlier audit and retrieved into this project on 2026-10-28; it is not a live 2026 survey. CRS EPSG:4326. Snapshot SHA-256 845eb4a349a2f5626e42a907fe6b00cf0b1c0ca328abb385dd387b9ea0f69f08.
2. **Historic footprint and attributes:** Purdue campus GIS, [MapServer layer 0](https://mapsweb.lib.purdue.edu/arcgis/rest/services/Purdue/campus/MapServer/0), OBJECTID 615, retrieved 2026-10-25 and saved as [purdue_gis_feature_615.json](../../../../audit/stewart_center_independent_grade/purdue_gis_feature_615.json). It records STEW, construction 1954–1958, dedication in 1958 and archive-history text. SHA-256 564cca80e3642434ddb7df4ff1a7f116c71b3b3057f2fea8279981d9458d0748.
3. **W1 dated street panorama:** [Google Street View at 128 Memorial Mall Dr](https://www.google.com/maps/@40.4248712,-86.9136961,190a,75y,81.5305717089517h,90t/data=!3m7!1e1!3m5!1s1oCxnoDPRMA9xs5nUJzouw!2e0!6shttps:%2F%2Fstreetviewpixels-pa.clients6.google.com%2Fv1%2Fthumbnail%3Fcb_client%3Dmaps_sv.tactile%26w%3D900%26h%3D600%26pitch%3D0%26panoid%3D1oCxnoDPRMA9xs5nUJzouw%26yaw%3D81.5305717089517!7i16384!8i8192). Google identifies capture as Aug 2019. Panorama image dimensions reported as 16,384×8,192; observed yaw 81.53°, pitch 0°, camera position is shown in URL. Panorama remains remote; no copyrighted copy is added to this repository.
4. **W2 archive photo record:** Purdue University Archives and Special Collections, [“Protect Purdue signage on Stewart Center”](https://webapps.lib.purdue.edu/covid-stories/submissions/23), July 2, 2021, submitted by Libraries staff Katey Watson; caption says “View from Memorial Mall.” Page accessed 2026-10-30. Image link currently returns HTTP 410; only caption/date/orientation are retained, not visual detail.
5. **W3 contemporary photo:** Purdue Agriculture, [“Moving at the speed of technology: Purdue to host the 2025 Pest Management Conference”](https://ag.purdue.edu/news/2024/11/moving-at-the-speed-of-technology-purdue-to-host-the-2025-pest-management-conference.html), published Nov 2024; local saved photo in [source_purdue_ag_entrance_2024.jpeg](../../../../audit/stewart_center_independent_grade/source_purdue_ag_entrance_2024.jpeg), 1200×800, SHA-256 d5c996cace436ec89365642dd1577201a3f81ca048a4c4ed448495172f175e35. Face registration to west is a visual match with W1 and remains inferred.
6. **P1 unregistered portico photo:** Purdue University Events, [Stewart Center](https://events.purdue.edu/stewart_center), retrieved 2026-10-25; local saved photo [source_purdue_entrance.jpg](../../../../audit/stewart_center_independent_grade/source_purdue_entrance.jpg), 956×620, SHA-256 65836b119a9c8e04a756b3761d1d4713ecabb5ee34d9870371cd3756bef31e87. Capture date, compass and scale are not given by the inspected record.
7. **Floor maps:** Purdue Road School, [2024 Stewart Center maps](https://www.roadschool.purdue.edu/maps/2024%20Stewart%20Center%20Maps.pdf), local snapshot [roadschool_maps_2024.pdf](../../../../audit/stewart_center_independent_grade/roadschool_maps_2024.pdf), 285,913 bytes, SHA-256 db30a1554938ac5cb9cda45fc0b8ccdc4e3a978be10224d83cc0afa1c6d1e972. Diagrams are schematic, not dimensioned or north-registered.
8. **History and archive leads:** Purdue Archives, [Stewart Center corporate-entity record](https://archives.lib.purdue.edu/agents/corporate_entities/548); Purdue Libraries, [“From the Archives: A Beginning”](https://blogs.lib.purdue.edu/news/2017/08/27/from-the-archives-a-beginning/); Purdue Archives, [UA 110 Stewart Center records description](https://archives.lib.purdue.edu/agents/corporate_entities/177?filter_fields%5B%5D=subjects&filter_values%5B%5D=Photographs) (collection listing includes floor plans and construction records). These support historical/program claims but are not exterior measurements.
9. **Mural location context:** Purdue Admissions, 2025 self-guided walking tour PDF, search-indexed copy accessed 2026-10-30; it locates the mural at the West Foyer Lobby. PDF URL currently returned 404 on direct open, so use Archives/Libraries records as primary historical source and treat this tour as supporting context only.

### Explicit gap and conflict register

| Gap | Why unresolved / work done | Evidence needed | Modeling impact |
| --- | --- | --- | --- |
| North, east, south and inner/courtyard elevations | Current-source searches, GIS review, floor-map inspection and one west-side Street View pass did not produce registered opposing elevations. Archive descriptions are leads, not inspected pictures. | Inspect UA 110 plans/construction records; obtain permissioned high-resolution archive photos; register dated Purdue facilities, aerial or street views to GIS corners. | Major: wing lengths, blank/open runs, entrances and corners cannot be completed from a mirrored west face. |
| Entrance identity and cardinal placement | West-side three-frame entry family is geolocated by W1; six-column pediment in P1 has no camera position. Existing R4 calls its portico south-facing, unverified. | Dated panorama at P1, site plan with north arrow, or georeferenced aerial/architectural plan matching portico to footprint. | Major: signature entrance could be placed on the wrong facade or modeled twice. |
| Whole-building floor/wing levels and dimensions | GIS footprint bounds constrain only plan; inventory count/extrusion fields lack validated units; archive says central three floors only. | Dimensioned as-built floor plans and elevations/sections; surveyed level data or documented vertical control. | Major: total height, floor changes and relative massing remain estimates. |
| Roof, parapets and rooftop equipment | No registered roof plan, high oblique or verified point data was inspected. | UA 110 roof/as-built plan, current aerial at adequate resolution, or source-classified point cloud with CRS, date and vertical datum. | Major silhouette, setbacks and plant are unknown; no fabricated equipment/layout. |
| East/service/loading face and connections | Schematic Road School map labels loading dock but lacks north arrow; cannot assign it to geographic east or separate Stewart/PMU ownership. | Georeferenced service photo plus facilities/site plan or dimensioned loading plan. | Major openings, doors, ramps and shared-edge treatment unresolved. |
| West opening totals and detail profiles | W1 is a single 2019 low panorama; crop/trees obscure run; W3 is uncalibrated; archive W2 pixels unavailable (410 Gone). | Full-length elevated oblique and close perpendicular photos, preferably recent; calibrated survey/dimensioned elevation for mullions/reveals. | Brief provides minimum visible opening counts only; do not extrapolate unseen run. |
| Portico dimensions/material specification | P1 shows form only, without scale, surface close-ups, orientation or construction documentation. | Registered approach and side oblique, dimensional drawing, project/specification record. | Column/entablature/pediment proportions and rail/stair geometry remain estimated. |
| Historic versus present condition | Main reliable dated exterior view is 2019; article publication is 2024, but local photo capture date is unknown. | Recent full walkaround photographs and accessible facilities renovation/as-built documentation. | Current substitutions, repairs, infills or entrance changes may be missed. |

### Builder-facing brief and pass status

Preserve the two verified entrance/facade families as separate pieces of evidence: a west-facing brick wall with repeated deep stone-framed glazed groups and lower door zones; and an unregistered six-column pedimented portal. Build the current GIS ring as a complex envelope constraint only. Keep the central-three-floor historical statement separate from unverified whole-building GIS level counts. Distinguish exterior walls, entrance stairs/rails and attached stone frames from trees, hedges, banners, paving and plaza furniture. Do not infer unseen openings by symmetry, assign the portico to a compass face from the current file, or treat the roof/wall estimates in R4 as real-building measurements.

**Pass status: prepared with substantial gaps; not ready for an evidence-complete exterior build.** This closes the bounded rank-16 research iteration only. Research remains active on the later queue; rank 17 is Armory. No model or grade was changed.
