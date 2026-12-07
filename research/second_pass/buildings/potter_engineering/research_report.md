STATUS: DONE

Changed:
- research/second_pass/buildings/potter_engineering/README.md: updated second-pass opening schedule, West/East/Penthouse/D-tower photo & CAD findings, East face line Discrepancy Item 19 resolution, south ramp registration, and rooftop exhaust fan schedule
- research/second_pass/buildings/potter_engineering/interior_layout.md: updated Malott Commons (`102` + `1H01`) from `[Est]` to `[E][M]`, added verified `POTR #141` SMART Lab photos & finishes, and added 30+ verified POTR interior lab/ceiling/door/stairwell finish specs
- audit/potter_engineering/second_pass/reference_index.json: registered `study_ramp` viewpoint and added 7 new verified multi-source entries (`ecn_cam18_west_2015`, `ecn_cam68_ne_2020`, `purdue_exterior_full`, `indianamap_ortho_2023`, `smart_lab_facilities` photos, `study_potr_interior_labs`, `study_cad_and_civil_evidence`)
- audit/potter_engineering/second_pass/sources/: saved 8 downscaled JPEG reference snapshots/sheets (`ecn_cam18_2015_potter_west_full.jpg`, `ecn_cam68_2020_potter_ne_tower_4kcrop.jpg`, `purdue_exterior_full_potr_dscf1157.jpg`, `indianamap_ortho_potter_2023.jpg`, `smartlab_potr141_interior_sheet.jpg`, `study2016_potr_labs_interior_sheet.jpg`, `study2016_cad_evidence_sheet.jpg`, `study2016_p067_civil_and_p271_minutes.jpg`, each `150-343 KB`)
- research/second_pass/buildings/potter_engineering/research_report.md: recorded closure of modeler `RESEARCH REQUEST 1..6` and ranked evidence gaps

Verified:
- Visually inspected every saved image and composite sheet in `audit/potter_engineering/second_pass/sources/` via `read_file`; excluded false-positive photos (`ennead_dudley_ext_0007.jpg` = Knoy Hall; `potter_study.pdf` p. 108 = Grissom Hall; pp. 86-104 = Young/Stewart/Schleman Halls; `lambertus_hall` `maps_northeast_context_2025.png` = Knoy Hall).
- Calibrated architectural CAD (`potter_study.pdf` pp. 121, 177, 179) against the `30 * 5'-4" = 160'-0" = 48.768 m` East precast span (`51.267 px/m`) and verified `49.68 m` West-brick-to-East-fin width against Purdue GIS (`49.60 m`, `0.08 m` agreement).

Unverified:
- Standalone interior photographs of Malott Commons (`102`/`1H01`) and K.S. Fu Room `234`: `https://engineering.purdue.edu/ECN/Resources/Tools/RAT/Entities/Potter` returned `HTTP 401 Unauthorized` (Purdue login required; skipped per brief section 6).
- Post-2017 ground-level photograph of the narrow West alley between WALC and Potter (no public Street View, Wikimedia Commons, Mapillary, or ECN cam enters the pedestrian canyon after WALC's 2017 completion; geometry is fully constrained by pre-WALC 2015 `cam18` + 2016 WALC/Potter civil site plan p. 67 + 2023 IndianaMap 3-inch leaf-off ortho).
- Post-2017 permanence of North F3 window AC units (modules 1 & ~6 from west): no post-2017 ground photo looks into Potter's north service court; `potter_study.pdf` p. 68 confirms northern F3 air handlers `ACP-7`/`ACP-8` ran near max capacity even in winter, explaining supplemental window AC units.
- Exact dimensioned exterior elevation sheet: none included in `potter_study.pdf` or `potter_supplemental_study.pdf`, so window sill/head heights remain perspective-rectified (`+/-0.25 m`) constrained by `14'-0"` floor-to-floor and `5.4 sf` window area.

Skipped (out of scope):
- Editing `audit/potter_engineering/second_pass/{coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md}` (outside research write set per brief 1.7 and handover `8f2946d5`; all findings delivered to the modeler via dossier + `reference_index.json` + `RESEARCH ANSWER 1..6`).

Concerns:
- None blocking modelling; waiting on modeler `r02` review / `r03` integration for any follow-up `RESEARCH REQUEST`s.

---

## Resolution Summary for Ranked Gaps & Modeler Requests 1-6

1. **Gap 1 / REQUEST 3, 7a,b,e, 8a & 9c (West Facade, `[3]+[3]` Brick Windows, West Plaza Deck & `1S05`) — CLOSED:**
   - Pre-WALC ECN `cam18` (`ecn_cam18_2015_potter_west_full.jpg`, Jan/Mar 2015) + registered plans (`0-based pp. 51, 53-55` + CAD `1-based pp. 133, 175, 177` in `study2016_cad_evidence_sheet.jpg`) + IndianaMap 3-inch ortho (`indianamap_ortho_potter_2023.jpg`) + p. 67 civil plan (`study2016_p067_civil_and_p271_minutes.jpg`) establish:
     - **West Brick Wing (`x = 8.7, y = 19.15..42`):** **Two vertically aligned triplets (`[3]+[3] = 6` windows/row)** on **all three floors F1-F3** at **`y = 23.6, 24.6, 25.5 m`** and **`y = 28.6, 29.5, 30.4 m`** (on F1 above the `x = 7.1..8.7, y = 22.8..31.0` **raised brick planter curb** over basement room `B049`, matching the study text's 6 windows for Room 141; solid blank brick north of `31.0`).
     - **West Precast (`x = 8.7, y = -4.62..19.15`):** Confirmed **14 modules** (`x = 8.70 m` = `px 1766` on `p. 175/177` is F1 brick wall outer face & F2/F3 precast spandrel wall line; **F1 brick piers project `~0.20 m` west to `x = 8.50 m`**, and **F2/F3 `0.406 m` fins/cornice project west to `x = 8.29 m`**); CAD `p. 175` resolves all **6 exterior F1 windows on the pier grid (`y = 17.20, 13.91, 10.64, 7.37, 4.07, -2.45 m`)**, `y = -7.5..-4.2` blank, and `y = -0.8..2.4` occupied by 1-storey internal stair `1S05` (with interior stair door at `y ~ 0.42 m`, **0 exterior doors/windows**).
     - **West Plaza Deck (`x = 0.42..8.7, y = 19.3..45.4`):** Bounded by a **red-brown brick perimeter parapet wall with pale precast coping** (`ecn_cam18_2015_potter_west_full.jpg`), 2-3 small deciduous trees in the raised south-west planter (`y = 19.3..26.6`, `ortho py = 650..720`, `p. 67` civil plan), dividing curb at `y ~ 26.6` (`py = 650`), and single white skylight/curb at `x ~ 4.5, y ~ 32.8` (`py = 590`).

2. **Gap 2 / REQUEST 4 & REQUEST 7c (East Facade Module Count, F1 Windows & Discrepancy Item 19) — CLOSED:**
   - Confirmed **30 precast modules** (`160'-0" = 48.768 m`).
   - **East F1 has 11 exterior openings (`p. 54` + CAD `p. 175` + `POTR-DSCF1157.jpg` `px 665..850`):** **3 wide/tall storefront bays** in Malott Commons `102` (`Bays 2-4: y ~ 6.6..8.9, 9.6..12.0, 12.8..15.3`) + **8 small `0.75 m` windows** (`Bays 6-13: y = 20.45, 23.74, 26.99, 30.26, 33.5, 36.8, 40.0, 43.3`); **Bays 1 (`1H02`), 5 (`y = 15.7..18.9`), 14 (`122` N), and 15 (`1H03`) are solid blank brick**.
   - **Discrepancy Item 19 solved:** CAD building width from West Brick (`x = 8.70 m`) to East Precast Fin / Corner Brick outer face is **`49.68 m` (`x = 58.38 m`)**, matching GIS (`58.30 m`) to `0.08 m`. F2-F3 precast fin tips/cornice sit flush with the `58.30..58.38 m` NE/SE corner brick bays while F1 brick piers (`~58.12 m`) and F1 brick window wall (`~57.92 m`) recess beneath the F2 spandrel (`purdue_exterior_full_potr_dscf1157.jpg`). Apparent LiDAR `p90` at `59.1 m` is unclassified class-1 tree branches overhanging the east parapet (`p50` median is `+0.33 m`).

3. **Gap 4 / REQUEST 1, 2 & 7d (POTR Interior Photos & Malott Commons Location) — CLOSED:**
   - **Malott Commons (`REQUEST 2`):** Proven via 2011 POTR Directory (`OPP: 110, 114, 118`) + `potter_study.pdf` p. 49 (2012 Malott gift to OPP) + p. 54 Existing F1 Plan (`110` replaced by **open pink `COE Flex Space` `102`, `732 SF`, `x = 50.3..58.3, y = 6.0..17.2` with ZERO west corridor wall into `1H01`**, 3 wide/tall east storefront windows) + p. 271 CoE Minutes item 16 (laptop/small-table teaming lounge, terrazzo + carpet tile). Note `1H01` west marks (`x = 48.0, y = 3.7..6.5`) confirmed interior partition/columns against Room `160`.
   - **Interior Photos (`REQUEST 1`):** Saved `smartlab_potr141_interior_sheet.jpg` (`POTR #141` SMART Lab: tan striped carpet tiles, beige walls, 2x4 ceiling/troffer rows, metal workbenches, 3D printers, cubicles, robot pool) and `study2016_potr_labs_interior_sheet.jpg` (`1E01` + POTR rooms `205, 231, 254, 256, 263, 277, 337, 337A`: 2x4 acoustic grid/troffers vs exposed concrete waffle slabs, speckled VCT, flush oak doors in dark frames, red-orange/blue-grey/olive metal lab cabinets) + stairwell exposed aggregate walls (`pp. 159, 188`).

4. **Gap 7 / REQUEST 6 & 8b (NE & SE D-Tower Slot Windows & Egress Doors) — CLOSED:**
   - 4K `ecn_cam68_2020_potter_ne_tower_4kcrop.jpg` + `purdue_exterior_full_potr_dscf1157.jpg` + CAD `p. 175` prove **both** NE (`1S02`) and SE (`1S01`) D-towers have **0 slots on their curved noses or west walls**, **1 single vertical stack of narrow slot windows (1 at F2, 1 at F3)**, and a **double-leaf (`~1.48 m` / `5'-0"`) F1 exterior egress door** on their **straight east wall (`x = 52.7`, facing `+X` east)** ~1.3 m from the re-entrant corner.

5. **Gaps 6, 8, 9, 10, 11, 12 / REQUEST 8c,d,e & 9a,b (Entrances/Canopies, North AC, NW Dock, Penthouse Fins, Roof Units) — CLOSED / BOUNDED:**
   - **Penthouse T & Roof Units (Gap 10 / REQUEST 9a,b):** `ecn_cam18_2015_potter_west_full.jpg` proves the tall N-S penthouse (`401`, `32.0 x 12.6 m`) has **cream/buff ribbed precast fins at `~1.80-1.83 m` (`6'-0"`) pitch** (`18` bays / `19` fins incl. corners on West `px 242..591.5`, with 3 fins hidden behind `4S04`; `7` bays / `8` fins incl. corners = `6` interior fins on South `px 591.5..662.5`), while the lower West Arm (`4S04`) is **windowless red-brown brick**; IndianaMap 3-inch ortho (`rms = 0.13 m`) confirms all **26** `r03` main-roof mechanical/exhaust units.
   - **Entrances & Canopies (Gap 6 / REQUEST 7f, 8c,d):** `study_2016_ramp.jpeg` registered to `[22, -13] m`, heading `65 deg` (`106 ft` west of SE entry per pp. 60, 64, 67); NE and SE canopies each have 3 recessed fascia panels on their main N/S face + 2 on their short E return, supported by a single outer brick pier at `x = 58.3` and bearing directly into the `x = 52.7` D-tower wall on the west (no west posts or SW/NW pier); NW dock canopy has 6 recessed panels on its north face (`2-3` `[Est]` on its `4.5 m` west return).
   - **North AC (`REQUEST 5` / Gap 8):** Unobtainable post-2017 photo; mechanical basis documented (`p. 68` `ACP-7`/`ACP-8`).
