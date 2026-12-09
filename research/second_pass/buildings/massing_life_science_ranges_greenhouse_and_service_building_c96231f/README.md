# Life Science Ranges Greenhouse & Service Building (`LSR` · `massing_life_science_ranges_greenhouse_and_service_building_c96231f`) — Second-Pass Exterior Research Dossier

- **Stable Asset ID:** `massing_life_science_ranges_greenhouse_and_service_building_c96231f` (Queue Rank `120`, Rossen second-pass `exterior_only` mode)
- **Official Names & Codes:** Life Science Ranges (`LSR`, Purdue Building `#1110`, Facility ID `4000-WADM-1110`); *Lilly Hall of Life Sciences Greenhouse Service Building* (plaque on West brick headhouse, `S05`); *Life Science Ranges and Plant Growth Facility / Lilly Greenhouses* (`ag.purdue.edu`)
- **Street & Mailing Addresses:** `180 S. Russell Street, West Lafayette, IN 47907-2043` (Purdue GIS); `915 Mitch Daniels Boulevard, West Lafayette, IN 47907` (shared complex address with Lilly Hall)
- **Purdue Enterprise GIS Identifiers:** `BuildingShapesZip4` `FID = 915` (`2026-10-26` snapshot `purdue_gis_fid915.geojson`; `FID = 914` in `2026-12-09` live query, `GlobalID = {732DC280-8A41-4649-A0CA-9AAAC2354385}`, last edited `2026-08-31T16:13:41Z`, `S13`)
- **Reference Index & Staged Snapshots:** [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_life_science_ranges_greenhouse_and_service_building_c96231f/second_pass/reference_index.json) (`S01–S14`) and `audit/massing_life_science_ranges_greenhouse_and_service_building_c96231f/second_pass/sources/*.jpg`
- **Coordinate Convention:** Detailed building-local coordinates (`metres`, `+X` East, `+Y` North, `+Z` up above reference perimeter Class-2 ground `Z0 = 188.870 m` NAVD88 / `619.65 ftUS`), centered on the `FID 915/914` bounding-box midpoint `placement_origin_xy_m = [-440.05172262549604, -545.2148990903459]` (`lat = 40.422490, lon = -86.918888`). Campus world coordinates equal `(X_local - 440.051723, Y_local - 545.214899, Z_local)`.

---

## 1. Executive Summary, Chronology & Ownership Boundaries

### 1.1 Key Second-Pass Forensic Findings vs. First-Pass Baseline (`SHA b90ada781e76...`)
Inspection of the current asset (`49` objects, graded `8.10/10` on first pass, `S12`) against `204,322` USGS/Indiana 3DEP QL2 LiDAR points (`S02`), 3-inch Esri/IGIO orthophotos (`S01, S03`), Purdue's elevated SSE aerial (`S04`), April 2026 Purdue Plant Sciences photography (`S05, S06`), Board of Trustees `Exhibit A` (`S07`), and `pbuildings:793` (`S08`) establishes six major geometric corrections needed for second-pass fidelity:

1. **South Block (`Ranges #13–#14`) Roof Orientation Rotated `90°`:** First-pass built `4` East–West gables; LiDAR (`S02`, Section A) and `S04` prove **7 North–South gutter-connected gables** (`4` West wide spans at `Z_ridge = +6.60 m` + `1` central corridor span at `+5.20 m` + `2` East wide spans at `+6.61 m`, all over `Z_eave = +4.20 m`).
2. **Classic E–W Ranges (`#1, #3, #5, #7–#12`) Are Single-Span Gables:** First-pass split each row into `2–3` E–W gables (`eave 3.65 m, peak 5.95 m`); LiDAR (`S02`, Section B), `S04`, and `S08` prove **each `10.96 m` (`36 ft`) row is ONE symmetrical single-span E–W gable** (`Z_stem = 0.85 m, Z_eave = +2.75 m, Z_ridge = +5.28..+5.50 m`, `25.6°` pitch).
3. **Completed Fall-2025 `18,654 sq ft` Phenotyping Greenhouse Omitted:** Purdue GIS `FID 915/914` (`edited 2026-08-31`) already encodes the exact post-2025 NW block (`V71..V76` + inner courtyard hole `H00..H11`, `X = -42.56..+13.88 m, Y = +17.68..+46.59 m`) that replaced demolished Ranges `#4` & `#6`. `S05` & `S06` establish its **7 North–South spans** (`Z_eave ≈ +6.35 m, Z_ridge ≈ +7.45 m`), `4.10 m` North vestibule (`E74`, `Z ≈ +5.35 m`), **clear single-pane glass roof**, and **diffused white polycarbonate/frosted upper walls (`1.95..6.35 m`) over a clear lower vision band (`0.85..1.95 m`)**.
4. **Central N–S Spine Corridor & E–W Service Link Omitted:** First-pass left open-air gaps with an outdoor conveyor; `S01, S02, S07, S08` prove a **continuous `98 m` enclosed Central N–S Spine Corridor** (`Y = -36.93..+61.09 m`) plus an enclosed **1-story E–W Connector** (`V58..V65`, `Y = +7.17..+12.23 m`) from the Service Building into `Range #8`.
5. **West Brick Service Building Is `3.89 m` (1 Story), Not `6.80 m` (2 Stories):** LiDAR (`S02`, `n = 1,285`) measures a flat dark roof deck at **`Z = +3.89 m`** (`±0.05 m`) and black metal fascia coping at **`Z = +4.15 m`**, with **zero East glass curtain wall** (`S03, S05, S10`) and the official Purdue plaque mounted on the **North brick wall (`E70`)** (`S05`).
6. **Contract Gate Fix (`AssetRoot`):** Baseline lacks `AssetRoot`; second-pass requires `AssetRoot` at `(0, 0, 0)` parenting all objects with `min_z >= 0.00 m`.

### 1.2 Verified Architectural Chronology (`S01–S10, S13, S14`)
| Epoch | Architect / Builder | Documented Scope & Exterior Form | Primary Evidence |
| :--- | :--- | :--- | :--- |
| **1950–1961** *(Original LSR & Headhouse)* | **Walter Scholer & Associates** *(Life Sciences complex)* · **Lord & Burnham** *(glasshouses)* | Built concurrently with `LSPS` (`1950`) and Lilly Hall (`1959`, GIS `OCCUPIED = 1950-07`, `BUILT = 1961-07`): 6 pairs of `36 ft`-wide (`10.96 m`) single-span E–W glass ranges (`Ranges #1–#12`) linked by a central N–S glass/concrete spine corridor (`X ≈ +8.5..+14.0 m`) and flanked along S. Russell St by the 1-story dark-red brick **Greenhouse Service Building** (`11.30 × 58.87 m`, `Z_deck = +3.89 m`). | `S02, S03, S08, S09, S13` |
| **ca. 1995–2004** *(South Multi-Gable Addition)* | Purdue Physical Facilities | Added the `61.37 × 23.96 m` gutter-connected **Ranges `#13` & `#14`** block at the south end of the spine (`V41..V46`): `6` wide (`9.3–9.5 m`) N–S research spans (`Z_eave = +4.20 m, Z_ridge = +6.60 m`) + `1` central `4.60 m` N–S corridor span (`Z_ridge = +5.20 m`) over a `0.95 m` tan CMU/concrete stem wall with `12` south hooded exhaust fans. | `S01–S04, S07` |
| **2016–2018** *(AAPF Replaces Range #2)* | Purdue College of Agriculture (`$7.3M` / `7,300 sq ft`) | Demolished NW `Range #2` (`Y = +48.5..+59.6 m, X < +8.5 m`) to build the separate **Ag Alumni Seed Controlled Environment Phenotyping Facility (`AAPF`, `160 S. Russell St`, live `FID 915`)** (`Z_deck = +7.42 m` W brick block + `+11.30 m` E white high-bay) and replaced the northernmost glass spine (`Y = +45.9..+61.1 m`) with an enclosed dark-charcoal/brick North Connector (`Z = +3.66..+6.46 m`). | `S01–S04, S07, S13`, `lsps/S02` |
| **2022–Fall 2025** *(`$20M` LSR Phenotyping Greenhouse)* | **Erdy McHenry Architecture** *(2022 Master Plan)* · **BSA LifeStructures** & **Greenhouse Design LLC** *(AoR)* · **Pepper Construction** *(CMc)* | Board approved `2022-02-04` (`S07`); construction `2023–Fall 2025`, opened Feb./April `2026` (`S05, S06, S14`). Demolished old West `Ranges #4` & `#6` (`Y = +18..+44 m`) to construct **`18,654 sq ft` (`~20,000 GSF`)** of tall (`Z_eave ≈ +6.35 m, Z_ridge ≈ +7.45 m`) N–S multi-span phenotyping greenhouses with an automated pot conveyor loop through a Rytec high-speed door into `AAPF`. | `S05–S07, S10, S13, S14` |

### 1.3 Site Boundaries, Neighboring Assets & Stale Massing Note (`S01, S07, S13`)
- **Northwest Exclusion — `AAPF` (`160 S. Russell St`, live `FID 915`):** `X_local = [-42.9, +8.5] m, Y_local = [+45.9, +65.4] m`. Separate Purdue GIS building outside `LSR`'s polygon (`V75 -> V76 -> V77`). Terminate `LSR`'s 2025 Phenotyping Greenhouse cleanly along `E75` (`Y = +46.59 -> +45.92 m`) and `E76` (`X = +8.29 -> +8.52 m`).
- **North Exclusion — `LSPS` (`150 S. Russell St`, live `FID 916`, `life_science_plant_and_soils_laboratory`):** Meets `LSR`'s North Connector cleanly along `E77` (`V77 (+8.52, +61.09) -> V78 (+14.47, +61.00)`). Note: `LSPS` already models a `4.23 × 4.88 m` South Connector stub down to `Y_campus ≈ -484.4 m` (`Y_local ≈ +60.8 m`); stop `LSR` cleanly at `E77` (`Y = +61.00..+61.09 m`) to avoid overlap.
- **Outside-Polygon Site Fixtures (Do Not Model as Building Footprint):** (a) Two dark-green pad-mounted electrical transformers in the gravel bed west of `E72–E74` (`X ≈ -46.5..-43.2 m, Y ≈ +34..+41 m`, `S05`); (b) Small `~4.2 × 4.5 m` detached gray gable shed in the lawn south of `Range #11`'s east end (`X ≈ +42..+46.5 m, Y ≈ -33..-29 m`, `S01, S04`).
- **Master-Manifest Overlap Note (For `TODO_handoff.md` Only — Never Touch):** Two unretired OSM blocks in `modular/manifest.json` (`massing_house_159752239_8e7a81a` over the Service Building and `massing_house_587549840_07f2e96` over the Ranges) overlap `LSR`; record them for Tobin's master cleanup without touching them.

---

## 2. Exact `FID 915 / 914` Footprint & Sub-Volume Coordinate Map (`S01, S02, S07, S13`)

`purdue_gis_fid915.geojson` (`S13`, plotted on `S01`) has **80 unique outer vertices (`V00..V79`)** enclosing `7,458.21 m²` minus **12 unique inner-courtyard vertices (`H00..H11`)** enclosing `152.55 m²` = **`7,305.66 m²` (`78,637 sq ft`) net footprint**, with local envelope `X in [-47.375, +47.375] m`, `Y in [-61.091, +61.091] m`.

### Table 2.1 — Sub-Volume Decomposition on Exact `FID 915` Vertices
| ID | Sub-Volume Name | GIS Vertices / Edges | Local `X` Span (`m`) | Local `Y` Span (`m`) | Plan Size (`m`) | Roof Form & Ridge Axis |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`M01`** | **West Brick Service Building** *(Headhouse)* | `V65..V71` (`E65–E70`) | `-47.38 .. -35.80` | `-26.78 .. +32.28` | `11.30 × 58.87` | **1-story flat black membrane** (`Z_deck = +3.89 m`, black fascia `+4.15 m`) |
| **`M02`** | **Service-to-Range #8 E–W Connector** | `V58..V65` *(around `4.4 × 5.0 m` S notch `V59–V64`)* | `-35.80 .. -25.27` | `+7.17 .. +12.23` | `10.53 × 5.01` *(N bar `2.9 m` over notch)* | **1-story flat/low-slope corridor** (`Z_deck = +3.78 m`, coping `+3.95 m`) |
| **`M03`** | **2025 Phenotyping Greenhouse** *(replaces `#4 & #6`)* | `V71..V76` (N/W), `H00..H11` (S courtyard), `X=+13.85` (E) | `-42.56 .. +13.88`<br>*(`-35.75..+13.85` for `Y < +32.26`)* | `+17.68 .. +46.59` | `56.44 × 28.91` (`~1,733 m²` / `18,654 sf`) | **`7` N–S gutter-connected gables** (`Z_eave ≈ +6.35 m, Z_ridge ≈ +7.45 m`) + `4.10 m` N vestibule (`E74`, `Z ≈ +5.35 m`) |
| **`M04`** | **North `LSPS / AAPF` Spine Connector** | `V76..V79` (`E76–E78`) | `+8.29 .. +14.47` | `+45.92 .. +61.09` | `5.94 × 15.17` | **1-story / step-up dark-charcoal box** (`Z = +3.85 m` N half, `+6.40 m` S junction) |
| **`M05`** | **Central N–S Glazed Spine Corridor** | `X = +8.17..+14.23` between ranges | `+8.25 .. +13.85` *(avg)* | `-36.93 .. +17.68` *(+ `+44.5..+48.9`)* | `~5.20 × 54.61` | **Single N–S pitched glass gable** (`Z_eave = +2.75 m, Z_ridge = +3.85 m`) |
| **`R01`** | **Range #1** *(NE East Row)* | `V79, V00, V01, V02` (`E79, E00, E01`) | `+14.23 .. +47.38` | `+48.42 .. +59.83` | `33.15 × 11.19` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.50 m`) |
| **`R03`** | **Range #3** *(East Row 2)* | `V07, V08, V09, V10` (`E07–E09`) | `+13.89 .. +46.66` | `+33.28 .. +44.51` | `32.77 × 10.96` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.48 m`; `0.71×1.42 m` vestibule `V13–V16`) |
| **`R05`** | **Range #5** *(East Row 3)* | `V21, V22, V23, V24` (`E21–E23`) | `+13.09 .. +46.37` | `+17.95 .. +29.14` | `33.28 × 10.96` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.42 m`) |
| **`R07`** | **Range #7** *(East Row 4)* | `V29, V30, V31, V32` (`E29–E31`) | `+12.46 .. +46.25` | `+2.52 .. +13.64` | `33.79 × 10.96` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.38 m`) |
| **`R08`** | **Range #8** *(West Row 4)* | `V55, V56, V57, V58` + `H00..H01` (`S` of hole) | `-25.31 .. +8.43` | `+2.69 .. +13.71` *(W step `+12.19`)* | `33.74 × 10.96` *(W end `9.34 m`)* | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.30 m`) |
| **`R09`** | **Range #9** *(East Row 5)* | `V33, V34, V35, V36` (`E33–E35`) | `+12.38 .. +46.65` | `-12.92 .. -1.70` | `34.27 × 10.88` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.30 m`) |
| **`R10`** | **Range #10** *(West Row 5)* | `V51, V52, V53, V54` (`E51–E53`) | `-25.38 .. +8.81` | `-12.48 .. -1.52` | `34.19 × 10.96` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.30 m`) |
| **`R11`** | **Range #11** *(SE East Row 6)* | `V37, V38, V39, V40` (`E37–E39`) | `+12.25 .. +46.38` | `-28.21 .. -16.88` | `34.13 × 10.92` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.28 m`) |
| **`R12`** | **Range #12** *(SW West Row 6)* | `V47, V48, V49, V50` (`E47–E49`) | `-25.84 .. +8.77` | `-27.79 .. -16.36` | `34.61 × 11.12` | **Single E–W glass gable** (`Z_eave = +2.75 m, Z_ridge = +5.28 m`) |
| **`R13_14`** | **Ranges #13 & #14** *(South Multi-Span Block)* | `V41..V46` (`E41–E45`) | `-30.28 .. +31.10` | `-61.09 .. -36.30` | `61.37 × 23.96` | **`7` N–S gables:** `4W` (`+6.60 m`) + `1` Spine (`+5.20 m`) + `2E` (`+6.61 m`), eaves **`+4.20 m`** |

---

## 3. Elevation Data, Ground Datum & Vertical Constraints (`S02, S05, S10, S13`)

### 3.1 2018 3DEP QL2 LiDAR Datum &GIS Field Reconciliation (`S02, S13`)
- **Dataset:** Indiana Statewide / USGS 3DEP QL2 COPC tiles `in2018_29951880_12.copc.laz` & `in2018_29951885_12.copc.laz` (`2018-04-20`, `EPSG:2968` NAD83(HARN) Indiana West `ftUS` + `NAVD88` Geoid12B `ftUS`; `204,322` cropped points, `S02`).
- **Perimeter Ground Datum `Z0`:** **`188.870 m` NAVD88 (`619.65 ftUS`, `n = 3,908` Class-2 bare-earth returns in 8 m outer collar)**. Gentle natural grade slope across the `122 m` site: North `LSPS` court `189.56 m` (`+0.69 m`), East Parking Lot 46 `188.98 m` (`+0.11 m`), West S. Russell St `188.82 m` (`-0.05 m`), South loop drive `188.69 m` (`-0.18 m`).
- **Mandatory `sp_render.py` Rule:** Every vertex in `Asset_massing_life_science_ranges_greenhouse_and_service_building_c96231f` **must satisfy `Z >= 0.00 m`** so `SP_Ground` sits flush at `Z = 0.00 m` without creating an artificial plinth.
- **GIS Vertical Attributes Explained (`S13`):** `FID 915` stores `Elevation = 620.1` (matching `619.65–620.49 ftUS` NAVD88 bare-earth elevation!), `R = 17` (`17 ft = 5.18 m`, matching the `5.28–5.50 m` classic range ridge height), `NUM_LEVELS = 2` (ground level + subterranean utility/steam tunnel or high-bay clearance), and undocumented integer `Extrution = 12`. Use the direct LiDAR measurements (`S02`) for pre-2023 structures and `S05/S06/S10` calibrated heights for the Fall-2025 Phenotyping Greenhouse.

### 3.2 Measured vs. Photogrammetrically Estimated Vertical Dimensions
| Zone / Structure | Stem / Base Top `Z` | Gutter / Eave `Z` | Ridge / Coping `Z` | Roof Pitch | Basis & Uncertainty |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **West Brick Service Building (`M01`)** | `0.00 m` *(brick to grade)* | `+3.89 m` *(flat deck)* | **`+4.15 m`** *(fascia cap)* | Flat (`0.5°` drain) | **Measured** (`S02` LiDAR `n = 1,285`, `med = +3.89 m`, `±0.05 m`; `0.26 m` parapet in `S05`). |
| **Service-to-Range #8 E–W Link (`M02`)** | `0.85 m` | `+3.78 m` *(deck)* | **`+3.95 m`** *(coping)* | Flat | **Measured** (`S02` LiDAR `n = 68`, `med = +3.78 m`, `±0.08 m`). |
| **Classic E–W Ranges `#1, #3, #5, #7–#12`** | **`+0.85 m`** *(concrete)* | **`+2.75 m`** | **`+5.28 .. +5.50 m`** *(single ridge)* | **`25.6°`** | **Measured** (`S02` LiDAR `n = 7,725` across 9 ranges, `±0.06 m`; `#1/#3` `+5.48–5.50 m`, `#7–#12` `+5.28–5.38 m`). |
| **Central N–S Glazed Spine (`M05`)** | **`+1.35 m`** *(concrete)* | **`+2.75 m`** | **`+3.85 m`** | `23.0°` | **Measured / Constrained** (`S02` LiDAR `med = +3.40 m, p85 = +4.69 m` + `S08` eave match at `+2.75 m`, `±0.12 m`). |
| **North `LSPS / AAPF` Connector (`M04`)** | `0.00 m` | `+3.85 m` *(N)* / `+6.35 m` *(S)* | **`+4.10 m` / `+6.46 m`** | Flat stepped | **Measured** (`S02` LiDAR `n = 217` + `lsps/S02` photo, `±0.10 m`). |
| **South Block `Ranges #13–#14` (`6` Wide Gables)** | **`+0.95 m`** *(tan CMU)* | **`+4.20 m`** | **`+6.60 m`** | **`26.8°`** | **Measured** (`S02` LiDAR `n = 3,393`, `6` peaks at `X = -25.4, -15.8, -6.3, +3.2, +17.1, +26.4 m`, `±0.05 m`). |
| **South Block Central Spine Gable (`5th` Gable)** | **`+0.95 m`** *(door `0.00`)* | **`+4.20 m`** | **`+5.20 m`** | **`23.5°`** | **Measured** (`S02` LiDAR peak at `X = +10.2 m`, width `4.60 m` from `X = +7.90..+12.50 m`, `±0.05 m`). |
| **2025 Phenotyping Greenhouse (`M03` Main `7` Spans)** | **`+0.85 m`** *(metal kick)* | **`+6.35 m`** *(est.)* | **`+7.45 m`** *(est.)* | `~23.0°` | **Estimated (Calibrated)** from `S05` against measured `+4.15 m` `M01` coping & `S10` `22 ft` (`6.71 m`) spec (`±0.25 m`). |
| **2025 Phenotyping North Vestibule (`E74`, `4.10 m`)** | `+0.85 m` | **`+5.35 m`** *(est.)* | **`+5.55 m`** *(est.)* | Low-slope | **Estimated (Calibrated)** from `S05` flush with `AAPF` SW `~5.3 m` brick parapet (`±0.20 m`). |


---

## 4. Per-Face & Sub-Volume Opening Schedules (`S01, S03–S11`)

### 4.1 2025 Phenotyping Greenhouse (`M03`, `X = -42.56..+13.88 m, Y = +17.68..+46.59 m`, `S05, S06, S07, S13`)
- **West S. Russell St Elevation (`E72–E74`, `V71/72 (-42.56, +32.26)` North to `V75 (-42.38, +46.59)` — `14.33 m` exposed N of Service Building `E70`, `S05`):**
  - **North Vestibule / Headhouse Bay (`E74`, `Y = +42.48..+46.59 m`, length `4.10 m`, eave `Z = +5.35 m`):** Divided into **4 vertical mullions** (`~1.02 m` c/c):
    - Northern 2 columns (`Y = +44.5..+46.5 m`): **Double painted-gray hollow-metal service door** (`1.85 m W × 2.15 m H`, `Z = 0.00..2.15 m`) with 2 tiers of translucent diffused panels above (`Z = 2.15..5.35 m`).
    - Southern 2 columns (`Y = +42.5..+44.5 m`): `2` silver-gray horizontal-blade intake louvers (`Z = 0.15..1.95 m`) below 2 tiers of translucent diffused panels (`Z = 1.95..5.35 m`).
  - **Step & Entry/Mechanical Bay (`E73` +北 end of `E72`, `Y = +40.1..+42.48 m`, `2.38 m` W, stepping `0.41 m` W to `X = -42.56 m`, eave `Z = +6.35 m`):** **2 vertical columns** (`~1.19 m` c/c):
    - `Z = 0.00..2.15 m`: **Double aluminum/glass personnel entry door** (`1.85 m W`).
    - `Z = 2.15..3.85 m`: **2-column silver-gray mechanical intake louver hood** (`protruding 0.12 m`), topped by translucent diffused panels (`Z = 3.85..6.35 m`) and an angled dark-charcoal speaker/floodlight housing at `Z = +5.55 m`.
  - **Main Tall West Phenotyping Wall (`E72` south run, `Y = +32.26..+40.1 m` visible N of `M01` = **8 columns × `~1.00–1.18 m`**, continuing east of `M01` along `X = -35.75 m` from `Y = +32.26` down to `+17.68 m` = **12 columns × `~1.21 m`**):**
    - `Z = 0.00..0.15 m`: Poured concrete curb; `Z = 0.15..0.85 m`: **Insulated brushed-silver aluminum base kick-panel** (`0.70 m` H).
    - `Z = 0.85..1.95 m`: **Clear transparent vision glass band** (`1.10 m` H, unobstructed view of galvanized steel posts, Argus white cabinets & pipe benches).
    - `Z = 1.95..4.15 m` & `Z = 4.15..6.35 m`: **Two equal `2.20 m`-tall tiers of milky-white diffused twin-wall polycarbonate / frosted horticultural glass** framed by `0.065 m` silver-anodized aluminum mullions, capped by a `0.18 m` silver fascia gutter at `Z = +6.35 m` and a heavy `0.22 × 0.22 m` galvanized corner column at `(-42.56, +32.26)`.
- **Roof & South / East Gable Returns (`Y = +32.26 m` behind `M01` & `H07..H11` courtyard wall at `Y = +17.68 m`, `S05, S06`):**
  - **7 North–South Gutter-Connected Gable Spans** across `X = -42.56..+13.88 m` (`6` research spans of `~8.40 m` E–W width covering `X = -42.56..+7.85 m`, plus `1` eastern conveyor-spine span `~6.0 m` wide at `X = +7.85..+13.88 m`):
    - **South Gable End Faces (`S05`):** Each `~8.4 m` gable end has **8 vertical mullions** (`~1.05 m` c/c), rising from `Z_eave = +6.35 m` to **`Z_ridge = +7.45 m`** in diffused white translucent glazing (visible above `M01`'s `+4.15 m` brick parapet on `Y = +32.26 m` for the westernmost partial span `X = -42.56..-35.75 m`, and full height down to a `0.85 m` metal base + clear vision band along `Y = +17.68 m`, `H07..H11`).
    - **Roof Glazing (`S06`):** **100% clear transparent single-pane horticultural glass** (`~1.20 m` N–S purlin/rafter grid) with continuous hinged double ridge vents (`0.60 m` flap width) along all 7 N–S peaks, exposing the interior galvanized steel Pratt portal trusses, retractable white horizontal shade curtains (`Z ≈ +5.9 m`), and linear LED grow-light bars!
  - **North Interface (`E75`, `Y = +46.59..+45.92 m`, `S06`):** Directly abuts `AAPF`'s windowless red-brick & carved-limestone south wall (`Rytec` high-speed roll-up conveyor door at `X ≈ +6.5..+8.2 m`).
  - **East Interface (`X = +13.85..+13.89 m`):** Meets the West ends of classic `Range #3` (`Y = +33.43..+44.51 m`) and `Range #5` (`Y = +18.04..+29.14 m`), exposing `~4.3 m` glazed courtyard walls (`Z = 0.85..6.35 m`) in the inter-range gaps (`Y = +44.5..+48.9 m` & `+29.1..+33.4 m`).

### 4.2 West 1-Story Brick Service Building (`M01`, `11.30 × 58.87 m`, `Z_deck = +3.89 m`, `Z_coping = +4.15 m`, `S01–S03, S05, S10`)
- **North Return Wall (`E70`, `V70 (-46.72, +32.28)` to `V71 (-42.56, +32.26)` exposed `4.16 m` W of `M03`, `S05`):**
  - Solid running/common-bond variegated red-brown Purdue brick (`0` windows/doors), capped by a **`0.32 m` matte charcoal-black sheet-metal fascia coping** (`Z = +3.83..+4.15 m`, `0.04 m` drip overhang).
  - **Official Purdue Building Plaque (`S05`):** Brushed warm-gray aluminum rectangle (`1.25 m W × 0.70 m H × 0.025 m D`) with Purdue gold diagonal accent bar at upper-left, reading `"Lilly Hall of Life Sciences / Greenhouse Service Building"`, mounted at `X = -46.20..-44.95 m, Z = +2.00..+2.70 m`.
- **West S. Russell St Facade (`E69`, `V70 (-46.72, +32.28)` South to `V69 (-47.38, -26.58)` = `58.87 m`, `S01, S03, S10`):**
  - **NW Recessed Entry / Receiving Alcove (`Y = +27.5..+32.28 m`, `4.78 m` W):** Recessed `~1.4 m` East in smooth medium-gray metal/stucco cladding (`#6C7075`) under a `Z = +3.45 m` flat canopy soffit housing a double hollow-metal service door (`S10`).
  - **Main Brick Wall (`Y = -26.58..+27.5 m`, `54.1 m` L):** Unbroken 1-story red-brown brick (`Z = 0.00..3.83 m`) + continuous black metal fascia (`Z = 3.83..4.15 m`), punctured by **6 white-framed vertical louver / frosted-glass slot openings** (`0.50 m W × 1.10 m H`, `Z = +1.75..+2.85 m`, recessed `0.10 m`) at `Y ≈ +16.0, +6.5, +1.5, -3.5, -8.5, -13.5 m`, plus 1 black wall-pack security luminaire at `Y ≈ +23.5 m, Z = +3.35 m` (`S10`).
- **South End Wall (`E68`, `V69 (-47.38, -26.58)` to `V68 (-36.08, -26.78)` = `11.30 m`):** 1-story red-brown brick + black metal fascia; 1 centered double gray hollow-metal utility door (`1.85 m W × 2.15 m H`, `G02` minor estimate).
- **East Courtyard Wall (`E65–E67`, `X = -35.80..-36.08 m`) & E–W Link (`M02`, `V58..V65`, `S01–S03`):**
  - `Y = +17.68..+32.26 m`: Internal boundary abutting `M03`.
  - `Y = +12.23..+17.68 m`: `5.45 m` brick wall facing `Inner Courtyard Hole H00..H11`.
  - `Y = +7.17..+12.23 m`: **Enclosed 1-story E–W Connector (`M02`, `Z_coping = +3.95 m`)** bridging to `Range #8`, stepping around the `4.4 × 5.0 m` mechanical pad notch (`V59–V64`).
  - `Y = -26.78..+7.17 m` (`33.95 m`): 1-story brick headhouse wall sheltered from `Y = -24.0..+6.0 m` by a **projecting `1.50 m`-deep white flat metal loading/potting canopy** (`Z = +3.25..+3.45 m`, `S01, S03`) over `2` overhead/double potting doors and `4` utility windows (`G02` minor estimate).

### 4.3 South Multi-Gable Block — `Ranges #13 & #14` (`R13_14`, `61.37 × 23.96 m`, `V41..V46`, `S01–S04, S07`)
- **South Principal Elevation (`E43`, `V44 (-30.28, -59.90)` East to `V43 (+31.08, -61.09)` = `61.37 m`, `S02, S04`):**
  - **Base:** Continuous **`0.95 m` warm tan/buff split-face CMU / architectural concrete stem wall** (`Z = 0.00..0.95 m`, `#A49A89`).
  - **7 North–South Gables (`W -> E`):**
    - **Gables 1–4 (`Range #14`, `X = -30.28 .. +7.90 m`, four `9.54 m` spans):** Each span has **8 vertical aluminum mullions** (`~1.19 m` pane width), `1` horizontal mid-transom (`Z = +2.55 m`), eave tie (`Z = +4.20 m`), triangular glazed peak (**`Z_ridge = +6.60 m`**), and **2 projecting silver-galvanized sloped exhaust fan hoods** (`1.10 m W × 0.75 m D × 1.25 m H` at `Z = +0.85..+2.10 m` in panes `2–3` & `6–7` over concrete/galvanized intake pedestals) = **`8` fan hoods West of door**.
    - **Gable 5 (`Central N–S Spine Corridor`, `X = +7.90 .. +12.50 m`, `4.60 m` span):** **4 vertical panes** (`1.15 m` W), eave `Z = +4.20 m`, lower peak **`Z_ridge = +5.20 m`**, centered **single/paired silver-aluminum glazed exit door** (`X ≈ +9.7..+10.7 m, Z = 0.00..2.15 m`) flanked by **2 dark-charcoal steel pipe bollards** (`Z = 0.00..1.05 m`), **0 exhaust fans**.
    - **Gables 6–7 (`Range #13`, `X = +12.50 .. +31.08 m`, two `9.29 m` spans):** Identical `8`-pane gables (`Z_eave = +4.20 m, Z_ridge = +6.61 m`), each with **2 galvanized exhaust fan hoods** = **`4` fan hoods East of door** (**`12` South exhaust fan hoods total**).
- **East Elevation (`E42`, `V43 (+31.08, -61.09)` North to `V42 (+31.10, -37.13)` = `23.96 m`, `S04`):**
  - `0.95 m` dark-gray/weathered concrete stem wall; **5 structural bays (`4.79 m` c/c) × 4 panes = `20` vertical glass panes (`1.20 m` W)** from `Z = 0.95..4.20 m` (mid-rail at `+2.55 m`); **centered silver-aluminum glazed personnel door** in `Bay 3` (`Y ≈ -49.6..-48.6 m, Z = 0.00..2.15 m`) serving the internal E–W corridor (`S04, S07`).
- **West Elevation (`E44`, `23.59 m`):** Mirrors `E42`'s `5`-bay / `20`-pane aluminum glazing over `0.95 m` stem wall (`S01, S10`; door omitted unless needed, `G03`).
- **North Courtyard Elevations (`E45` West `38.29 m` & `E41` East `18.92 m`, flanking the `4.08 m` Spine junction `V46–V41`):** Present the matching **6 outer N–S gable peaks (`+6.60 m`)** (`4` on `E45`, `2` on `E41`) while the `5th` central `+5.20 m` gable merges into `M05` (`S01, S03`).
- **Roof (`S01, S02, S04`):** Clear low-iron horticultural glass on `1.20 m` E–W rafters (`20` bays N–S) with continuous double-sided operable ridge vents along all 6 main N–S ridges.

### 4.4 Classic Single-Span E–W Ranges (`R01, R03, R05, R07, R08, R09, R10, R11, R12`) & Central Spine (`M04, M05`) (`S01–S04, S07, S08, S11`)
- **Standard Single-Span Range Cross-Section (`9` Ranges: `6` East `#1, #3, #5, #7, #9, #11` + `3` West `#8, #10, #12`):**
  - **Base:** `0.85 m` poured gray concrete stem wall (`Z = 0.00..0.85 m`, `0.20 m` thick).
  - **North & South Long Eave Walls (`~32.8–34.6 m` L):** Vertical aluminum-framed clear glass (`Z = +0.85..+2.75 m`) divided into **9 structural portal bays (`~3.75 m` c/c) × 4 sub-panes = `36` vertical glass panes (`~0.94 m` W)** with 1 horizontal mid-rail (`Z = +1.80 m`) and a continuous upper eave vent sash (`Z = +2.35..+2.75 m`). South eave walls carry **5 galvanized hooded exhaust fan boxes** (`0.95 m W × 0.60 m D × 1.05 m H` at `Z = +0.70..+1.75 m`, spaced every `~6.2 m`, verified on `Range #11` in `S04`).
  - **Single Symmetrical Pitched Glass Roof (`25.6°`):** Rises from **`Z_eave = +2.75 m`** (`with 0.18 m glass drip overhang`) to a **single central E–W ridge at `Z_ridge = +5.28..+5.50 m`** (`36` aluminum rafter bars `@ 0.94 m` c/c + `3` longitudinal purlins per slope + **continuous double-hinged ridge vent sashes** `0.65 m` wide along the peak, `S04, S08`). Internal glass transverse partition walls divide each row into `2` (`Range #1`) or `4` (`Ranges #3–#12`) research compartments (`S07`).
  - **Outer Gable Ends (`East Gables` of `#1, #3, #5, #7, #9, #11` at `X ≈ +46.2..+47.4 m`; `West Gables` of `#8, #10, #12` at `X ≈ -25.3..-25.8 m`):** Symmetrical `10.96 m`-wide single gable (`0.85 m` concrete base, `2.75 m` eaves, `5.35 m` peak) divided into **8 primary bays / 16 vertical glass sub-panes (`0.68 m` W)** with a **glazed aluminum personnel door** (`0.95 m W × 2.10 m H`) in the northernmost/right bay on East gables (`S04, S08`).
- **Central N–S Glazed Spine Corridor (`M05`, `X ≈ +8.25..+13.85 m`) & North Connector (`M04`, `V76..V79`):**
  - `M05` (`Y = -36.93..+17.68 m` & `+44.5..+48.9 m`): `1.35 m` concrete base wall (`Z = 0.00..1.35 m`), vertical clear glazing (`Z = 1.35..2.75 m`, `~1.10 m` mullion spacing) in every `~4.4 m` inter-range courtyard gap, and a `23°` N–S glass gable roof (`Z_ridge = +3.85 m`) intersecting the E–W range roofs (`S01, S08`).
  - `M04` (`Y = +45.92..+61.09 m`, `5.94 m` W): Enclosed dark-charcoal corrugated/insulated metal & brick connector (`Z = +3.85..+4.10 m` at North `LSPS` junction `E77`, stepping up to `+6.40 m` at the `AAPF` / `M03` junction, `S01, S02`, `lsps/S02`).

---

## 5. Defining Architectural Profiles & Geometric Depths (`S04–S06, S08, S10`)

1. **Greenhouse Extruded Aluminum Glazing Bars & Portal Frames (`Must Be 3D Geometry`):**
   - Primary portal columns/rafters (`@ ~3.75 m` on E–W ranges, `@ ~4.79 m` on `R13_14`, `@ ~4.0 m` on `M03`): `0.09 × 0.14 m` galvanized steel I/tube profiles inside the glass plane.
   - Exterior aluminum glazing cap bars (`@ 0.94–1.20 m` c/c): `0.045 m` wide × `0.055 m` proud of glass surface, casting crisp diagonal shadows across roof and wall panes.
   - Continuous double butterfly ridge vents: `0.60–0.65 m` flap width angled `12–18°` proud of ridge cap (`+0.12 m` relief).
2. **Projecting Sloped Galvanized Exhaust Fan Hoods (`S04`):** `1.10 × 0.75 × 1.25 m` (`R13_14`) and `0.95 × 0.60 × 1.05 m` (`R01–R12`) sheet-metal weather hoods with `30°` sloped top caps projecting `0.60–0.75 m` outward over concrete intake pedestals.
3. **Service Building Coping, NW Entry Recess & East Canopy (`S01, S03, S05, S10`):**
   - `0.32 m` tall × `0.04 m` overhanging matte-black metal fascia coping around `M01` (`Z = +3.83..+4.15 m`).
   - `1.40 m`-deep NW recessed entry bay on `E69` (`Y = +27.5..+32.28 m`).
   - `1.50 m`-projecting white metal loading canopy on East courtyard wall (`Y = -24.0..+6.0 m, Z = +3.25..+3.45 m`).

---

## 6. Multi-View Material & Color Comparison (`Photographic Estimates — Uncalibrated`, `S01, S04–S06, S10, S11`)

| Material Element | Neutral Overcast / Dusk (`S05, S11`) | Direct Midday / Spring Sun (`S01, S03, S04, S06`) | Recommended Procedural PBR Target (sRGB Hex, Roughness, Metallic, Trans.) |
| :--- | :--- | :--- | :--- |
| **Service Bldg Brick (`M01`)** | Deep russet-brown (`#5E332A`) with warm gray mortar (`#9C968E`) in `S05` | Warm variegated red-brown Purdue brick (`#7D4134`..`#633127`) in `S10` / `S06` | Base `#6E392E` (`var. #582B22..#824639`), mortar `#A29C92`, `Roughness = 0.86`, `Metallic = 0.0` (6-course Common/running bond) |
| **Service Bldg Fascia & Roof (`M01, M04`)** | Matte charcoal-black metal (`#25272A`) in `S05` | Weathered dark charcoal membrane (`#323438`) in `S01, S03` | Fascia `#26282B` (`Rough = 0.42, Met = 0.55`); EPDM roof `#2E3033` (`Rough = 0.82, Met = 0.0`) |
| **Classic Range Concrete Stem (`R01–R12, M05`)** | Medium cool gray (`#848682`) | Sunlit weathered gray concrete (`#9E9D96`) in `S04` | `#94938C`, `Roughness = 0.88`, `Metallic = 0.0` |
| **South Block Tan CMU Stem (`R13_14`)** | — | Distinctly warmer buff-tan split-face CMU (`#B3A692`) vs gray walk in `S04` | `#ACA08C`, `Roughness = 0.85`, `Metallic = 0.0` (subtle block texture) |
| **Aluminum Glazing Bars & Hoods** | Cool silver-gray (`#A6ACB0`) in `S05` | Bright anodized silver-white (`#C8CED2`) in `S04, S06`; galvanized steel (`#8E9498`) | Anodized aluminum `#C2C8CC` (`Rough = 0.30, Met = 0.78`); Galvanized steel `#8D9397` (`Rough = 0.42, Met = 0.70`) |
| **Clear Horticultural Glass (`R01–R14`, `M03` Roof & Vision Band)** | Crisp reflection + warm interior transmission (`S05, S11`) | High-clarity low-iron neutral glass (`#DCE6E8`) showing benches & trusses (`S04, S06`) | Tint `#E6F0F0`, `Roughness = 0.07`, `IOR = 1.51`, `Transmission = 0.88` (**avoid heavy teal tint!**) |
| **2025 Diffused Polycarbonate / Frosted Upper Walls (`M03`)** | Translucent milky-white glowing warm amber-white from LEDs (`#E5DFD5`, `S05`) | Bright frosted matte-white (`#E4E8EA`) in daylight (`S06`) | Base `#E6EAEB`, `Roughness = 0.52`, `Transmission = 0.62` (or translucent BSDF mix so trusses read softly without full transparency) |

---

## 7. `exterior_only` Interior Presence Note & Construction Brief (`AGENT_BRIEF.md` 1.6)

- **Existing Interior Evidence & Baseline Status (`partial` / `placeholder`):** First-pass asset (`49` objects) contains `8` interior objects (`Research benches and interior tables`, `Plant media and pots`, `Pots`, `Plant stems`, `Foliage variant 1–3`, `Full-spectrum LED strips`, `Central plant phenotyping conveyor`, `Greenhouse propagation trays`). Public interior evidence exists for the 2025 Phenotyping Greenhouse (`S06`: galvanized Pratt trusses, grated gray walkway, Argus cabinets, overhead fogging fans, LED bars, and Rytec conveyor loop) and classic ranges (`S04, S08, S11`: paired galvanized growing benches).
- **Mandatory `exterior_only` Handling:** Do **not** delete existing interior objects or model rooms inside the opaque brick Service Building (`M01`). Instead:
  1. Place a clean light-gray concrete floor slab (`Z = +0.02..+0.08 m`) inside every glazed range (`R01–R14`), the 2025 Phenotyping Greenhouse (`M03`), and the Central Spine (`M05`) so `SP_Ground` never shows bare turf inside glasshouses.
  2. Retain/reposition the galvanized growing benches, pots/foliage, subtle non-blowing-out LED bars, internal glass compartment dividers, and central spine conveyor cleanly inside the corrected `FID 915` volumes (and add exposed galvanized steel roof trusses under clear glass roofs, which are primary exterior-visible structure in `S04, S06`).

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Unresolved & Sources Checked | Modeling Constraint & Visual Impact |
| :---: | :--- | :--- | :--- |
| **`G01`** | **2025 Phenotyping Greenhouse (`M03`) Overhead Nadir Orthophoto & Exact Measured LiDAR Ridge Height** | `Esri Z20` (`2023-02-11`, `S01`) and `2018 3DEP LiDAR` (`S02`) predate the `2023–Fall 2025` build; `IGIO Indiana_2025_Imagery` is `2 ft` (`0.61 m/px`) statewide overview only. Checked `Purdue GIS` (`S13`, which **does** have the updated `2026-08-31` footprint!), `Purdue Ag News` (`S05, S06`), `Erdy McHenry` (`S10`), and `Pepper Construction` (`S14`). | **Low–Moderate impact:** Exact horizontal envelope is surveyed in `FID 915` (`V71..V76` + `H00..H11`); West facade & South N–S gables are photographed in `S05`; clear glass roof & trusses are photographed in `S06`; `Z_eave ≈ +6.35 m` / `Z_ridge ≈ +7.45 m` is photogrammetrically anchored against `M01`'s LiDAR-measured `+4.15 m` coping (`±0.25 m`). Note **Study vs. As-Built Conflict:** `S10` (`2022` concept) showed `9` E–W clear-glass Venlo bays, whereas `S05` (`2026` as-built) proves **N–S gable ridges + diffused white upper wall panels** (`S05` wins!). |
| **`G02`** | **West Brick Service Building (`M01`) Southern S. Russell St End, South Wall (`E68`) & Inner East Canopy Doors (`E65–E67`)** | No close public ground-level photograph looks North at `E68` or inside the narrow service courtyard under the East canopy (`Y = -24..+6 m`); unofficial Street View is prohibited. Checked `Purdue e-Archives`, `Wikimedia Commons`, `ECN WebCams`, `S01–S03`, `S05`, `S10`. | **Low impact:** LiDAR (`S02`) fixes exact `1S` height (`+3.89 m` deck / `+4.15 m` fascia); `S05` verifies brick, coping & `E70` plaque; `S10` confirms NW recessed entry & `6` West louver slots on `E69`; `S01/S03` fix the `1.5 m` East canopy overhang. Model clean understated hollow-metal utility doors on `E68` and under the East canopy, labeled as estimates. |
| **`G03`** | **Ground-Level Close-Ups of Inner West Courtyards (`Ranges #8, #10, #12` West Gables & `Ranges #13–#14` West Wall `E44`)** | Screened from S. Russell St by the `58.87 m` Brick Service Building (`M01`). Checked all aerials (`S01, S03, S04`) and LiDAR (`S02`). | **Very Low impact:** Modular prefabricated glasshouse systems (`Lord & Burnham` `36 ft` E–W gables on `#8, #10, #12`; `20`-pane aluminum side wall on `E44`) are verified by 3-inch orthophotos (`S01, S03`), LiDAR cross-sections (`S02`), and matching East counterparts (`S04, S08`). |
