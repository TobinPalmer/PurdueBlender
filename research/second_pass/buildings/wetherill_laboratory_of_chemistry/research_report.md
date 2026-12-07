STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/README.md: added gap-closure schedules (5-col 1955 SW wing vs 7-col 1930 SE wing, all 14 scientist names, East 10+3 cols + 1S02/1H02 doors, NE 6 cols, NW brick vents, West louver/door, court/well window counts, opaque E court monitor, daylight colour & verdigris copper cornice calibration).
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/interior_layout.md: updated Floors B and 1-5 from official Purdue Chemistry CAD plans (`wthr-b..5.jpg`), reversed Main Entrance split-level stairs (`center DOWN, sides UP`), reconstructed Leighty Commons from 7 photos (`commons1..6.jpg` + south transom frame), added WTHR 200 18-row + 4-row 3rd-floor Balcony 300 (`z~10.0-10.4 m` ceiling), relocated WTHR 104/120/121/160/172, Mellon Library 301/482, NMR 365-369, and SW/SE stairs.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/coverage_matrix.md: canonical exterior + interior coverage matrix across 41 indexed sources.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/discrepancy_checklist.md: resolved discrepancies #1-#15 with CAD, Registrar, architect, and photo proof.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/viewpoint_log.json: added Sergeev June 1999 NW/W oblique, Leighty Commons plan-matched interior cameras, and CAD plans.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/research_report.md: updated gap audit closing Gaps 1-8 and 10, narrowing Gap 9, and recording answers for RESEARCH REQUESTs 1-9.
- audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json: expanded from 28 to 41 provenance-backed sources with SHA-256 hashes.
- audit/wetherill_laboratory_of_chemistry/second_pass/sources/* (24 downscaled JPEG files): added `wthr_floorplan_{b,1,2,3,4,5}.jpg`, `leighty_commons_{1..6}.jpg`, `leighty_commons_sheet.jpg`, `leighty_commons_molecule_south_thumb.jpg`, `registrar_seating_wthr_sheet.jpg`, `registrar_seating_wthr200.jpg`, `jwmcq_wthr104_wthr320_sheet.jpg`, `sergeev_1999_june_nw_west.jpg`, `sergeev_1999_jan_chem_lab.jpg`, `mcgs2023_south_front.jpg`, `south_west_wing_5_names_proof.jpg`, `east_and_ne_facade_zoom.jpg`, `wthr_plans_south_lobby_1_2_3_detail.jpg`, and `color_calibration_samples.jpg`.

Verified:
- Downloaded `https://www.chem.purdue.edu/images/building/wthr-{b,1,2,3,4,5}.jpg` (HTTP 200, 6 official Purdue Facilities `BiblePlan` CAD sheets) -> verified every floor's rooms, stairs, doors, and exterior/court window ticks.
- Downloaded `https://www.chem.purdue.edu/commons/images/Leighty%20Commons%20Photos/commons{1..6}.jpg` + `molecule.jpg` (HTTP 200) -> plan-matched `commons1.jpg` camera at `x ~ +5.8, y ~ -26.5` (west `201`) looking due West (`-X`) across `2S01` and the N-S-oriented 20-ft caffeine sculpture into `281` (proven by Periodic Table print match with `commons3.jpg` and south transom daylight match with `molecule.jpg`).
- Downloaded `https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/wthr-{200,172,160,104}/` diagrams (HTTP 200) -> verified WTHR 200 has 18 main-floor rows + 4-row 3rd-floor `Balcony 300` (486 seats), WTHR 172 has 12 rows (151 seats), WTHR 160 has 8 rows (61 seats), and WTHR 104 has 9 rows (138 seats).
- Downloaded `https://www.jwmcq.com/purduebrownwthr` (HTTP 200, 8 architect images/sections) -> verified `WTHR 104` under the East light court has a solid raised acoustic ceiling cloud (no skylight, proving the East court raised monitor `z=3.5-5.2 m` is opaque) and `WTHR 320` has 6/6 windows into the East court.
- Visually verified native/4x crops of `purdue_front.jpg`, `oep_wthr_png`, and `maps_south_names_ludomir_2022.png` -> proved South-West wing has **5 columns** (`WILLSTATTER, VAN'T HOFF, LEWIS, LAVOISIER, GOMBERG` W->E) and South-East wing has **7 columns** (`BUNSEN, CURIE, DALTON, FARADAY, GIBBS, PASTEUR, RAMSAY` W->E).

Unverified:
- Direct interior photograph inside **WTHR 200** lecture hall (unobtainable on public web: Registrar/Brightspace classroom photo portals require Purdue login; geometry is tightly constrained by `wthr_floorplan_1..3` + `registrar_seating_wthr200.jpg`).
- Direct interior photograph of a modern wet-bench synthetic lab or upper-floor corridor inside WTHR (`sergeev_1999_jan_chem_lab.jpg` shows a 1999 dry/theory lab room; wet-lab bench fit-out and upper corridor notice-board details remain plausible estimates within CAD room partitions).
- Post-2019 frontal orthophoto of the East facade (`wthr_floorplan_1..4` + `maps_southeast_andrew_2019` + `sv_northeast_2017` establish all 10+3 column counts and doors, but individual window AC unit changes since 2019 are unverified).

Skipped (out of scope):
- Blender asset, builders, renders, `status.json`, `HANDOFF.md`, and `change_log.md` (modeler write set).

Concerns:
- **High-impact exterior fix found during Request 3:** `r01` built 7 columns on the South-West wing (`~3.17 m` pitch), whereas `purdue_front.jpg`, `oep_wthr_png`, and `wthr_floorplan_1..4` all prove the 1955 South-West wing has **5 columns (`~4.6 m` pitch)** while only the 1930 South-East wing has **7 columns (`~3.17 m` pitch)**. Flagged prominently in `RESEARCH ANSWER 3`.
- **High-impact interior fixes found during Requests 4, 5, 6, 8:** (1) Main entrance split-level stairs in `185A / 1S01 / 2S01` have the **center flight going DOWN** to `1S01` and **two side flights going UP** to `2H01` (opposite of `r01` draft); (2) WTHR 200 has a **4-row 3rd-floor balcony (`Balcony 300`)** requiring a ceiling around `z ~ 10.0-10.4 m` instead of `8.8 m`; (3) East court raised monitor covers windowless tornado shelter `WTHR 104` and is **opaque**, not a laylight.

---

## Ranked Gap Status Summary (Updated)

1. **Gap 1 (East facade schedule & doors) — CLOSED:** 10 cols S of connector (`~3.17 m`, `1S02` lantern exit door at Bay 3 `y~-18.5`) + `1H02` wheelchair double door & 4 F1 windows under connector breezeway + 3 cols N of connector (`wthr_floorplan_1..4`, `east_and_ne_facade_zoom.jpg`).
2. **Gap 2 (Main lobby & Leighty Commons interior) — CLOSED:** 6 official Commons photos + video frame + Floors 1–2 CAD plans establish reversed split-level stairs, `commons1.jpg` camera looking due West (`-X`) from `201` across `2S01` into `281`, N–S 20-ft caffeine sculpture, marble piers, 2-step coffered ceiling, multimedia wall, 4 booths, Catalyst Café, and 1st-floor Nobel busts.
3. **Gap 3 (WTHR 200 lecture hall) — CLOSED (plan + seating chart; photo unobtainable):** 18 main rows (`A–R`, 3 sections, 2 radial aisles) + 4-row 3rd-floor `Balcony 300` (`S–V`, `FFL +6.6 m`), 486 seats, 35-ft north chalkboard, ceiling `~10.0–10.4 m`.
4. **Gap 4 (Floor plans B, 1, 3, 4, 5 & SW/SE stairs) — CLOSED:** All 6 official Purdue Chemistry CAD plans retrieved, georeferenced, and committed (`wthr_floorplan_b..5.jpg`); `WTHR 104` (E court), `120/121`, `160/172` (W court), `301/482` Mellon Library, `365-369` NMR, and both SW/SE stairs (B->4) verified.
5. **Gap 5 (NE block north & east faces) — CLOSED:** 6 N cols + 3 E cols (N of link), Row D grey panels, 0 exterior doors (`wthr_floorplan_1..4` + `sv_northeast_2017`).
6. **Gap 6 (South-wing scientist name panels & SW wing column count) — CLOSED:** SW wing = **5 cols** (`WILLSTATTER, VAN'T HOFF, LEWIS, LAVOISIER, GOMBERG` W->E); Pavilion = `BOYLE, BERZELIUS`; SE wing = **7 cols** (`BUNSEN, CURIE, DALTON, FARADAY, GIBBS, PASTEUR, RAMSAY` W->E).
7. **Gap 7 (Light courts, E monitor, penthouses, stacks) — CLOSED:** Exact CAD window counts for all court/well walls on Floors 2–5; East court monitor proven opaque over `WTHR 104`'s acoustic ceiling cloud (`jwmcq_wthr104_wthr320_sheet.jpg`).
8. **Gap 8 (West facade details & SW asymmetry) — CLOSED:** 1955 Phase II module explained (`mellon_buildings_history`); `s~8.9 m` SW stair bay has clear 6/6 glass in Rows C–A & grey panel in Row D; `s~18.1 m` Row B upper-sash louver; `s~35.5 m` Stair `1S05` grade exit door; NW block brick vents (`sergeev_1999_june_nw_west.jpg`).
9. **Gap 9 (Wet-lab/corridor photos & post-2019 AC changes) — PARTIALLY CLOSED / RESIDUAL UNOBTAINABLE:** Added `jwmcq` renovated classroom photos (`WTHR 104`) and 1999 dry-lab photo (`sergeev_1999_jan_chem_lab.jpg`); public wet-lab & upper-corridor photos inside WTHR were not found on `purdue.edu`, Wikimedia Commons, or search (tried `chem.purdue.edu/facilities/`, `/tour/`, `/xray/`, e-Archives, Flickr).
10. **Gap 10 (Daylight colour & copper cornice calibration) — CLOSED:** Box-verified swatch sheet (`color_calibration_samples.jpg`) across 4 daylight photos; cornice confirmed patinated verdigris sheet copper.
