STATUS: DONE_WITH_CONCERNS

Changed:
- audit/stewart_center/second_pass/sources/* (89 total snapshots: added `pulibraries_150_pavilions_crop.jpg` 1:1 native-resolution crop of SW & SE pavilions and `pced_academy_park_stew_ne.jpg` modern color ground view + 1:1 inset of Stewart's NE north entrance from Academy Park; removed misoriented `academy_park_north_2017.jpg` after verifying its Google Maps `120h` heading faced PMU's NW entrance rather than Stewart)
- audit/stewart_center/second_pass/reference_index.json: updated to 89 verified entries
- research/second_pass/buildings/stewart_center/viewpoint_log.json: updated to 89 verified entries
- research/second_pass/buildings/stewart_center/README.md: refined §§3, 4.1–4.4, 6–8 for Modeler Requests 9–14 (including the ~15 m 5-bay Loeb west limestone frame `Y ≈ 14.8..29.8` with `1H06`/`1H07` glazed end double doors + 6-riser stairs flanking 3 central window bays)
- research/second_pass/buildings/stewart_center/interior_layout.md: aligned §2–3 for Request 14 (`ea_1355` LOEB PLAYHOUSE canopy + clock located on the double-height West Foyer north wall `Y ≈ +7.2, X ≈ -65.5..-59.5`; `1H05` at `+1.1`; `2H10` full-length slab at `+5.2` with exact west-edge arcs/shafts; `+9.0` 3F `330` projection booth) and Request 9 (`Y ≈ 7.5` solid firewall)
- research/second_pass/buildings/stewart_center/coverage_matrix.md: updated south, west, north and NE source strengths and notes
- research/second_pass/buildings/stewart_center/discrepancy_checklist.md: updated `E1, E5, E6, E7, E11, E14, I8`
- research/second_pass/buildings/stewart_center/research_report.md: recorded verification of Requests 1–13 and Gaps G1–G11

Verified:
- Pixel-level 3x–5x zoom checks (`cache/stewart_center/refs/precision/`) across `lidar_in2017.npz` (0.5 m / 1.0 m DSM grids), 1440×960 CAD floor plans (`pmu_plan_first/second/third`), 4114×2958 `pulibraries_150.jpg`, 1920×1080 `pmu_stewart_1.jpg`, 1536×1024 `pced_stew_clean.png`, `ea_1335.jpg`, `ea_1328_facade_1958.jpg`, `indiana_ortho_2018/2023_leafoff`, and 1920×1280 `pced_academy_park_gg.jpg`
- Caught and purged a cross-building misidentification in `academy_park_north_2017` (`pmu_maps_northwest_2017.txt` metadata proved camera `(61.1, 73.8)` had heading `120° ESE` toward PMU's red-awning NW entrance, whereas Stewart NE entrance lies at bearing `213.3° SSW` and is directly shown on the right half of `pced_academy_park_stew_ne.jpg` with pale limestone ground storey, white double doors, concrete steps & ramp, and no porch block or awning)

Unverified:
- Frontal ground or low-drone photograph of the western/central north service yard (`X -74..+12`, behind Loeb/fly tower/scene shop/dock): **unobtainable publicly** (`X 12.75..51.0` is now covered by `pced_academy_park_stew_ne`; all X/Y door/window positions on `X -74..+12` are fixed by 2023 CAD plans, 3-inch leaf-off orthos, and 0.5 m LiDAR, with only service-door/window head heights `E`)
- Interior photographs of generic 2F/3F south-bay meeting rooms/classrooms (`202–218D`, `278–279`, `302–320`) and modern eye-level interior photo of the 1F HSSE Rotunda balustrade: **unobtainable publicly**
- Exact Loeb Playhouse gridiron height (`~+21 m E`) and counterweight line-set schedule: **unobtainable publicly** (private touring tech rider)

Skipped (out of scope):
- Blender inspection or edits to `.blend`, builder scripts, `status.json`, `HANDOFF.md`, or `change_log.md`
- Geometry below `z = 0` (`Ground` and `Basement` documented in `interior_layout.md` §4 per brief §1.5)

Concerns:
- None open; all 14 modeler requests (`RESEARCH REQUEST 1`–`14`) and all 11 gaps (`G1`–`G11`) are answered and committed (`review_r01/window_counts.md` also inspected and confirmed 100% aligned with the refined dossier).

---

# Stewart Center (`stewart_center`): Ranked Evidence Gap & Request Resolution

Mode: **exterior and interior** (rank 16, wave 1).

| Rank | Gap ID & Modeler Reqs | Face / Feature (local m, +X east, +Y north) | Resolution & Verified Evidence | Status |
| --- | --- | --- | --- | --- |
| 1 | **G1** (Reqs 1, 9) | **North face openings & fly-tower south wall** (`X -74.15..+12.3, Y 7.2..42.06`) | **Settled** (`pmu_plan_first/second/third` 3x zoom, `indiana_ortho_2023_leafoff`, `indiana_ortho_2018_leafoff`, `lidar2017` 1 m grid): Fly tower (`X -38.83..-24.46, Y 7.2..42.06`, `23.3–23.8 m`) reaches `Y ≈ 7.2` with **0 exterior doors/windows** + `4×12.5 m` skylight; main 3F wall above scene shop (`X -24.46..-14.10, Y ≈ 7.5`) is **solid blank brick with 0 windows** (marks on `pmu_plan_third` are 5.6 m column squares); Loeb north (`Y=37.25`) = **0 windows, 3 double egress doors** (`X ≈ -63.2, -59.5, -41.5`); Scene shop = **1 north double door (`X ≈ -17.8`), wide east dock bay (`X=-14.1, Y 21.0..24.5`)**; `Y=14.2` dock/link = 5.1 m dock roof + **6 2F & 6 3F windows** (`X ≈ -12.5, -8.5` and `-0.5, +2.8, +6.2, +9.5`). | **Closed (head heights `E`)** |
| 2 | **G2** (Reqs 2, 13) | **NE block east face, north ends, porch vs ADA ramp** (`X 12.3..51.66, Y -19..36.35`) | **Settled** (`pced_academy_park_stew_ne`, `lidar2017`, `indiana_ortho_2018/2023_leafoff`, `pmu_plan_first/second/third`, `ea_lib_780_plan_1913`, `ea_lib_1904`): **13 clay-tile dormers** intact; **GIS L-bump (`X 30.14..41.83, Y 30.23..36.35`) has `z ≤ 1.2 m` in LiDAR — NO 6.3 m porch block and NO protruding vestibule/red awning** (`Y = 30.23` pale limestone ground storey has **2 pairs of white glazed double doors + multi-light transom at `X ≈ 30.5..34.2`**, open `+1.1 m` concrete landing, north steps `Y 33.0..34.37`, and **west-climbing E–W ADA ramp `X 41.83 → 34.27` at `Y 33.86..36.35`**); north wings have **3+3 bays**; east face has **5 north-wing + 2–3 neck + 1913 east gable pavilion**. | **Closed** |
| 3 | **G3** (Reqs 4, 10, 11) | **South face mullions, spandrels & SW/SE pavilion portals** (`Y -46.3..-49.96`) | **Settled** (`pmu_stewart_1_se_drone`, `pulibraries_150_pavilions_crop`, `ea_1328`, `oep_stew_*_aed_plan`): Main (8 bays) & East (3 bays) have **continuous off-white vertical mullions (`1.7–8.1`)**, undivided 1F/2F panes (white 2F shades inside), **warm reddish-brown vertically ribbed 4-panel spandrels (`4.1–6.0`, matching brick)**, and 3-light 3F; **BOTH SW (`1H17`) and SE (`1H16`) pavilions are identical twins** with **`2–2–2` 3F windows**, off-white framed **double doors `1.1–3.1` (6 leaves)**, **2-light transom `3.2–4.4`**, **light-grey vertically ribbed spandrel `~4.4–6.0`** (hiding `+5.2` slab), and **2-light upper glass `6.0–8.1`** with white blinds (+ SE east ADA ramp; Fowler `130C` double door at `X ≈ -67.5`). | **Closed** |
| 4 | **G4** (Reqs 3, 12) | **West setback 3F walls (`X = -57.5` & `X = -43.4`) & West-wing relief** | **Settled** (`pced_stew_clean.png` native zoom, `pmu_plan_third` 5x zoom, `ea_1335`, `lidar2017`): **`X = -57.5` (`Y +7.2..-27.2`) has 3 three-light windows (`z 9.8–11.4`) at `Y ≈ -2.6, -9.8, -17.2`** (between blank N/S stair cores); at `Y ≈ -27.2..-28.0` wall steps east to **`X = -43.4` (`Y -27.2..-48.3`), which has 1 three-light window at `Y ≈ -29.8`**. Relief panel at `X = -70.6, Y ≈ -37.5 ± 1.0 m`. | **Closed** |
| 5 | **G5** | **South-wing east face & East entrance `1H15`** (`X 60.1..64.3, Y -34.2..-19.1`) | **Settled** (`oep_stew_1f_se_aed_plan`, `indiana_ortho_2023_leafoff`, `lidar2017`): `1H15` (`Y ≈ -29.2`) has **2 pairs of double doors (4 leaves)** onto at-grade landing/steps (`X 60.1..64.3`), blank `1S01` wall, and **1 window bay at `Y ≈ -21.7`**. | **Closed (head height `E`)** |
| 6 | **G6** (Req 8) | **1F Ringel Gallery, HSSE Library, Team Store & South Lobby** | **Settled** (`ringel_gallery_pyp6`, `hsse_3d_map_2021`, `libblog_hsse_asc_sheet`, `pmu_workshop_20`, `oep_stew_1f_se_aed_plan`). | **Closed (rotunda balustrade `E`)** |
| 7 | **G7** (Req 5) | **1F Renovated Lecture Theatre** (`X 12.35..29.9, Y -19.1..-4.0`) | **Settled** (`wa_theater`, `wa_theater_preevent`, `pmu_plan_first/second`): **faces WEST (`X ≈ 12.8`)**, 9 rows (~165–185 seats), north pipe-rail ramp, black open plenum + diamond wood clouds under `278`. | **Closed** |
| 8 | **G8** (Req 6) | **2F & 3F rooms, `STEW 326` Trustees Room & HSSE upper levels** | **Settled** (`pmu_plan_second/third`, PMU capacities, `bot_stew326_trustees_2024`, `hsse_3d_map_2021`, `libblog_hsse_asc_sheet`). | **Closed (generic 2xx/3xx furniture `E`)** |
| 9 | **G9** (Reqs 7, 14) | **Loeb stage house, lobby section & `2H10` balcony slab** | **Settled** (Hall of Music `34×38 ft` stage; `ea_1355` canopy + clock proven to sit on the double-height West Foyer's north wall `Y ≈ +7.2, X ≈ -65.5..-59.5`; `1H05` at `+1.1`; `2H10` full-length N–S slab at `+5.2` feeding 4 balcony vomitories, with 2 semicircular west bays around X-shafts at `Y ≈ 16.3, 28.3` + shallow arc `Y 17.5..27.1`; `1H06`/`1H07` glazed west double doors at `Y ≈ 16.0, 28.6`). | **Closed (grid height `E`)** |
| 10 | **G10** | **Roof penthouse, `X 12.5..14.5` valley & rooftop units** | **Settled** (`pulibraries_150_south_1982`, `indiana_ortho_2023_leafoff`, `wm_hawkins_se_oblique`). | **Closed** |
| 11 | **G11** | **Below-grade Ground & Basement documentation** | **Settled** (`pmu_plan_ground/basement`, `ea_1946`, `wa_stair_studorgs`, `wa_studorgs_lgbtq_sheet`; excluded below `z = 0` per brief §1.5). | **Closed** |
