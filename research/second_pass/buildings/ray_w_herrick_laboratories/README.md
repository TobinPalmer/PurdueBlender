# Second-Pass Exterior Dossier — Ray W. Herrick Laboratories (`ray_w_herrick_laboratories`)

- **Queue Rank:** `138` · **Assigned Owner:** Rossen · **Mode:** `exterior_only` (`SESSION_2026-12-08.md` Section C & `AGENT_BRIEF.md` Section 1.6)
- **Official Building Name:** Ray W. Herrick Laboratories (Phase I Expansion / Center for High Performance Buildings Facility)
- **Purdue Campus Code & Number:** `HLAB` · Facility `#1675` (`Building_F = 4000-WADM-1675`)
- **Purdue GIS Feature ID:** `FID 878` in `audit/batch_b_buildings/ray_w_herrick_laboratories_gis_feature.json` (`FID 877` in live `2026-12-09` `BuildingShapesZip4` query)
- **Street Address:** `177 S. Russell Street, West Lafayette, IN 47907-2099`
- **Design & Construction Team:** **Flad Architects** (Design Architect) & **Affiliated Engineers, Inc. (AEI)** (MEP/Architect-Engineer of Record); **Kettelhut Construction, Inc.** / **Pepper Construction** (General Contractor)
- **Chronology & Target Reference Condition:** Groundbreaking `2011-04-01`; construction `Oct 2011 – Aug 2013`; occupied `Fall 2013`; formal dedication `2013-11-08`; `68,000 GSF`, **LEED Gold** certified; Center for High Performance Buildings (`CHPB`) launched `2016`. Multi-epoch Indiana GIO orthophotos (`2013`, `2018`, `2023-02-11`, `S03`) and `2026-11` Purdue photography (`S06A`, `S13B`) confirm **zero exterior structural changes** between `2013` completion and `2026`.
- **Current Saved Asset:** `modular/buildings/ray_w_herrick_laboratories.blend` (SHA-256 `5dfe15ad317dad3661fab756b312e2d0ce2de9b64b53bb3ecb0523a93525bbbf`, `80` objects in `Asset_ray_w_herrick_laboratories`, first-pass R2 grade `8.1/10`)
- **Reference Index & Staged Snapshots (`S01–S14`):** [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ray_w_herrick_laboratories/second_pass/reference_index.json) · **Viewpoints (`V01–V12`):** [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/ray_w_herrick_laboratories/viewpoint_log.json) · **Coverage:** [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/ray_w_herrick_laboratories/coverage_matrix.md) · **Discrepancies (`D01–D12`):** [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/ray_w_herrick_laboratories/discrepancy_checklist.md)

---

## 1. Identity Disambiguation & Site Boundaries

1. **`HLAB` (`ray_w_herrick_laboratories`, Rank 138 — THIS ASSET) vs. `HERL` (`massing_herrick_laboratories_2138103`, Rank 146 — SEPARATE ASSET):**
   - **This asset (`HLAB`, Bldg `#1675`, `177 S. Russell St`)** is strictly the standalone `2013` LEED-Gold contemporary brick, silver-metal, dark-zinc, and curtainwall research facility on the west side of S. Russell Street (`local X ∈ [-23.15, +23.15] m`, `Y ∈ [-39.02, +39.02] m`).
   - **`HERL` ("Herrick Laboratories / Herrick Acoustics", GIS `FID 246` / live `FID 566`, Bldg `#1077`, `140 S. Martin Jischke Drive`)** is the separate historic `1920s` horse-barn / `1958–1960` acoustics complex located `~41.5 m` WNW across the asphalt parking lot (`local X ∈ [-119.80, -41.52] m`, `Y ∈ [+32.83, +116.58] m`). There is **no above-grade bridge or physical connection** between `HLAB` and `HERL` (`S01, S03`). Never merge `HERL` into this asset.
2. **Immediate Campus Neighbors (All Separate Assets — Do Not Model Here):**
   - **East (`X ≥ +44.5 m`, across S. Russell Street):** `Life Science Ranges` (`LSR`, `FID 914`, 1-story brick Service Building & greenhouses, visible in `S05A, S09B`).
   - **West (`X ≤ -38.15 m`, across West landscaped courtyard):** `Martin C. Jischke Hall of Biomedical Engineering` (`MJIS`, `FID 10`, visible in `S04, S05A, S06B, S09A, S13`).
   - **North (`Y ≥ +46 m`, across North asphalt service apron):** Octagonal brown-roofed historic `Livestock Judging Pavilion` (`visible in S04, S05, S08B, S11A`) and `Darr-Chaney / Dauch Hall` (`DCDH`, `FID 150`, `Y ≥ +73.4 m`).
   - **South (`Y ≤ -79.8 m`, across Life Sciences Quad walk & lawn):** `USDA National Soil Erosion Research Laboratory` (`SOIL`, `FID 557`).
3. **Outside-Footprint West Plaza Monument (`Conflict C03`):**
   - On `2015-07-17`, Herrick Labs unveiled an aluminum horse-barn cupola sculpture by Jeff Laramore on a concrete plinth in the West plaza (`S03` 2023 ortho & `S08A`) at `local X ≈ -31.5 m, Y ≈ -10.5 m` — **`8.35 m` west of `HLAB`'s `[-23.15, +23.15] m` verified GIS wall bounds**. Per `modular/AGENTS.md` (*"keep adjacent monuments or landscaping within the existing ownership boundary"* and Gate `no_footprint_regression`), **do NOT add this distant plaza monument or wide site lawns inside `Asset_ray_w_herrick_laboratories`**. Keep all geometry tightly within/on the verified building footprint plus immediate attached thresholds/canopies.

---

## 2. Coordinate Frame, GIS Footprint (`FID 878`) & Architectural Column Grid

- **Campus-to-Local Transform (`modular/AGENTS.md`):**
  - Project geographic origin: `lat0 = 40.4274° N`, `lon0 = -86.9137° E` (`KX = 111412.84 * cos(40.4274°) = 84810.6042 m/deg`, `KY = 111040.0 m/deg`).
  - Manifest `placement_origin_xy_m`: `(-531.9590659304099, -569.0631943790936)` (`WGS84 40.422275° N, -86.919972° E`).
  - Local coordinates (`+X` East, `+Y` North, `+Z` Up): `X_local = X_world + 531.959066`, `Y_local = Y_world + 569.063194`.
  - **Building Azimuth:** Principal walls are almost exactly cardinal, rotated **`0.10°` clockwise** (East wall runs along azimuth `0.10°` N; South wall runs along azimuth `90.10°` E).
- **GIS Footprint Verification (`S01`, `FID 878`):**
  - Raw `FID 878` polygon (`126` vertices): `X_local ∈ [-23.147, +23.147] m` (`46.293 m = 151.88 ft`), `Y_local ∈ [-39.017, +39.017] m` (`78.034 m = 256.02 ft`), planar area = **`2,588.77 m²`** (`27,865 sq ft` ground footprint; `~68,000 GSF` total across basement + 3 above-grade levels). Note: GIS attribute `Shape__Area = 4474.66` is in unscaled `EPSG:3857` Web Mercator m² (`4474.66 / sec²(40.4223°) = 4474.66 / 1.7262 = 2,592.2 m²`, confirming exact consistency!).
  - Comparing `FID 878` against the `2023-02-11` `0.0762 m/px` (3-inch) IGIO orthophoto (`S01B`) proves the GIS ring was exported directly from Flad/AEI's CAD ground-floor wall and masonry-pier outline (agreement **`< 0.15 m`** on every corner, `0.813 m = 2'-8"` brick pier, and `0.152 m = 6"` North door recess).
- **Exact Reconciliation of Published Architectural Column Grids (`S12`, `1/16" = 1'-0"`) with Local XY (`m`):**

| Grid Axis & Labels (`S12`) | Published Imperial Spacing (`S12`) | Metric Span (`m`) | Corresponding Local Coordinate (`m`) & Architectural Zone |
| :--- | :--- | :---: | :--- |
| **North Wing E–W Grids `A → C → D`** | `A–C = 19'-5"`, `C–D = 2'-8"` | `5.918` + `0.813` | `X = -21.77` (South Wing W wall) → `X = -15.82` (`E70/E76` W brick outer face) → `X = -15.01` (`D`) |
| **North Wing E–W Bays `D–F–J–M–S`** | **`4 × 27'-0"`** (`N` at `M + 8'-0"`) | `4 × 8.230 = 32.918` | `X = -15.01` → `-6.78` (`F`) → `+1.45` (`J`) → `+9.68` (`M`) → `+17.91` (`S`, inside `E45/E53` E brick `X = +18.21..+18.41`) |
| **South Wing E–W Grids `A → B`** | `9'-1"` | `2.769` | `X = -21.77..+23.15` SW corner curtainwall zone (`E92–E97`, `X = -23.15..-15.88 m`) |
| **South Wing E–W Grids `B → E → H → K`** | `32'-5"` + `32'-5"` + `21'-3"` (`= 86'-1"`) | `9.881 + 9.881 + 6.477 = 26.238` | `3`-bay South 2F brick/metal frame (`E01–E05`, `X = -15.88..+6.10 m`) & West `3` Double-Skin Living-Lab bays |
| **South Entry E–W Grids `K → L → P`** | `26'-3"` (`3F: 11'-2" + 15'-1"`) | `8.001` (`3.404 + 4.597`) | Recessed South Main Entrance Vestibule (`E09`, `X = +5.52..+13.05 m`; `HLAB1` at `X = +7.41 m`) + `4th` Living-Lab bay |
| **South Blade Pier `P → Q`** | **`2'-8"`** | `0.813` | Tall South Red-Brown Brick Blade Pier (`E11–E13`, `X = +12.97..+13.78 m`, `len = 0.812 m` in GIS!) |
| **SE `PBE` Cube `Q → R → U → V`** | `23'-2"` + `8'-9"` + `5'-3"` | `7.061 + 2.667 + 1.600` | SE Dark-Zinc Cube (`E14–E18`, `X = +13.78..+22.25 m` main wall, `+23.15 m` NE pier `E17`) |
| **N–S Grids `1 → 2` (Engine Test Cells)** | **`24'-0"`** | `7.315` | `Y = +38.38` (`E56–E68` North wall) → `Y = +31.06 m` (`4` Engine Test Cells) |
| **N–S Grids `2 → 3` (Loading Corridor)** | **`18'-4"`** | `5.588` | `Y = +31.06` → `+25.48 m` (E–W service corridor between NW portal `E71–E75` & NE portal `E47–E52`) |
| **N–S Grids `3 → 4 → 5 → 6` (Thermal)** | **`3 × 24'-8"` (`= 74'-0"`)** | `3 × 7.518 = 22.555` | `Y = +25.48` → `+2.92 m` (`E45` East `21.95 m` 3-bay window wall & `E76` West `23.57 m` solid brick wall) |
| **N–S Grids `6 → 7.8` (High-Bay Lab)** | `2'-0" + 9'-6½" + 19'-10" + 8'-11½"` | `12.268` (`36'-0"` clear) | `Y = +1.60` → `-10.08 m` (`E37` East & `E78` West `11.66 m` recessed 2-story bi-fold curtainwalls) |
| **N–S Grids `8/9 → 10` (Stair/Elev Core)** | `2'-8"` + **`20'-9"`** | `0.813 + 6.325` | `Y = -10.08` → `-16.26 m` (West Stair `E80`, West Entry `E82`, Elevators, East Stair `E29–E35`) |
| **N–S Grids `10 → 11 → 14` (South Wing)** | **`24'-0"` + `29'-4"` (`= 53'-4"`)** | `7.315 + 8.941 = 16.256` | `Y = -16.26` → `-33.74 m` (`E03` South 2F brick wall; `SE` Cube extends south to `Grid 15`, `Y = -38.35..-39.02 m`) |

---

## 3. 2018 USGS / Indiana 3DEP QL2 LiDAR Vertical Datum & Roof Plane Analysis

- **Dataset & Provenance (`S02`):** `in2018_29951880_12.copc.laz` (Indiana Statewide 3DEP QL2 LiDAR, Tippecanoe County, leaf-off acquisition `2018-04-20`; native CRS `EPSG:2968` Indiana West `ftUS` + `NAVD88 ftUS`, `1 ftUS = 1200/3937 m = 0.30480061 m`; `54,133` cropped points over `HLAB` and perimeter).
- **Perimeter Ground Datum (`Class 2`, `n = 9,363`):**
  - Reference perimeter ground median **`G0 = 188.708 m` NAVD88 (`619.12 ftUS`)**.
  - Site relief is nearly dead-flat (`±0.15 m`): South Quad walk = `188.580 m` (`-0.13 m`), South Entry approach (`HLAB1`) = `188.754 m` (`+0.05 m`), East S. Russell St sidewalk = `188.707 m` (`0.00 m`), West courtyard/walk = `188.626 m` (`-0.08 m`), North asphalt apron = `188.854 m` (`+0.15 m`). Model `Z = 0.00 m` corresponds directly to `G0 = 188.708 m` NAVD88.
- **Measured Building Sub-Volume Elevations (`Z` above `G0`, Cross-Checked with Purdue GIS Floor Attributes `F01=0, F02=15 ft, F03=30 ft, F04=48 ft`):**

| Building Zone / Roof Plane (`S02`) | Local XY Filter (`m`) | Returns (`n`) | `p10` (`m`) | **Median `Z` (`m`)** | **Median (`ft`)** | `p90` (`m`) | `max` (`m`) | Structural Interpretation |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **South Main Entry Canopy (`E09`)** | `X=+5.0..+11.5, Y=-35.5..-32.2` | `19` | `3.847` | **`+3.956 m`** | `12.98 ft` | `4.005` | `4.030` | Flat silver-aluminum suspended canopy (`soffit ~+3.74 m`, `top +3.96 m`) |
| **North Engine/Thermal TPO Roof Deck** | `X=-14.5..+17.0, Y=+12.5..+37.0` | `1,592` | `9.467` | **`+9.501 m`** | `31.17 ft` | `9.540` | `10.098` | Matches GIS `F03 = 30.0 ft` (`9.144 m`) slab + `0.36 m` tapered insulation |
| **East & West High-Bay Side Roof Decks** | `|X|=10..17, Y=-10.0..+12.0` | `314` | `9.514` | **`+9.553 m`** | `31.34 ft` | `9.611` | `9.998` | 2-story flat white TPO roof decks flanking Central Penthouse |
| **SE Dark-Zinc Cube Inner Roof Deck** | `X=+13.5..+21.5, Y=-37.8..-25.0` | `113` | `9.583` | **`+9.693 m`** | `31.80 ft` | `9.711` | `9.751` | Sunken flat white TPO roof behind SE dark-zinc parapet |
| **South 2-Story Brick Parapet Coping** | `X=-15.5..+5.5, Y=-35.0..-32.8` | `87` | `9.666` | **`+10.659 m`** | `34.97 ft` | `10.691` | `10.750` | Top of 2-story South brick portal (`+1.10 m` parapet above `+9.56 m` terrace) |
| **North/East/West 2-Story Brick Parapet** | Perimeter rims `Y=+2..+39.2` | `172` | `10.565` | **`+10.686 m`** | `35.06 ft` | `10.720` | `10.824` | Continuous `35'-0"` (`+10.69 m`) 2-story masonry/metal coping line |
| **SE Dark-Zinc Cube Perimeter Parapet** | `X=+13.0..+23.2, Y=-39.1..-24.4` | `66` | `10.680` | **`+10.888 m`** | `35.72 ft` | `10.941` | `10.961` | Top of `8`-course dark-zinc cube (`+0.23 m` proud of South brick parapet!) |
| **North Roof `2×8`-Fan Chiller Arrays** | `X=-14.5..+17.0, Y=+30.0..+37.2` | `151` | `10.805` | **`+11.177 m`** | `36.67 ft` | `11.479` | `11.900` | `~1.68 m` (`+1.98 m` max) air-cooled condensers on `+9.50 m` deck |
| **Central 3F Mechanical Penthouse Deck** | `X=-11.8..+8.2, Y=-11.5..+10.5` | `886` | `15.012` | **`+15.045 m`** | `49.36 ft` | `15.082` | `15.341` | Matches GIS `F04 = 48.0 ft` (`14.630 m`) slab + `0.42 m` roof assembly |
| **South 3F `Living Labs` Roof Deck** | `X=-20.5..+18.0, Y=-29.8..-12.0` | `1,330` | `15.009` | **`+15.045 m`** | `49.36 ft` | `15.085` | `15.499` | Coplanar `+15.05 m` white TPO deck; perimeter coping at **`+15.65 m`** (`+16.35 m` curb units) |
| **Central `4×2` Glass Atrium Skylight** | `X=-5.0..+0.5, Y=-15.5..-11.5` | `20` | `15.376` | **`+15.812 m`** | `51.88 ft` | `15.929` | `15.944` | Low-pitched gabled glass skylight (`+0.90 m` ridge above `+15.05 m` deck) |
| **South Solar Trellis & Double-Skin Roof** | `X=-20.5..+18.2, Y=-33.0..-30.0` | `232` | `16.576` | **`+16.671 m`** | `54.70 ft` | `16.740` | `16.761` | Elevated south canopy/louver brise-soleil (`+1.62 m` above `+15.05 m` deck) |

- **Floor-to-Floor Structural Levels:**
  - **Level 1 (`F01`):** `Z = +0.05..+0.15 m` (at-grade accessible entry at `HLAB1`, High-Bay slab, Thermal/Engine labs, PBE lab, offices).
  - **Level 2 (`F02 = 15'-0"`):** `Z = +4.57 m` (`4.57 m` floor-to-floor; South/West/East window spandrel band spans `Z ≈ +3.65..+5.35 m`). *Note: High-Bay (`Y = -10.08..+1.60 m`) and South Entry Vestibule (`X = +5.52..+12.78, Y = -32.25..-25.0 m`) are double-height 2-story spaces with NO Level-2 slab across their exterior curtainwalls (`S07B, S09A, S10C`).*
  - **Level 3 (`F03 = 30'-0"` / `Living Laboratories`):** Structural slab at `Z = +9.60..+9.90 m` (`walkable 2nd-floor South terrace at Z ≈ +9.65 m` behind the `+10.66 m` 2F brick parapet, confirmed in `S10A` where the `1.07 m` tubular terrace guardrail stands slightly higher than the adjacent `+10.66 m` brick coping!). Floor-to-roof height on Level 3 is `~5.15 m` (`Z = +9.90 → +15.05 m` deck; `+16.67 m` south trellis).

---

## 4. Stepped Sub-Volume Massing Schedule (`M01–M06`)

| ID | Sub-Volume Name | Local `X` Range (`m`) | Local `Y` Range (`m`) | `Z_base` → `Z_deck` / `Z_parapet` (`m`) | Cladding Summary |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`M01`** | **North 2-Story Engine, Loading & Thermal Wing** | `-15.87 .. +18.42` | `+1.58 .. +39.02` | `0.00` → `+9.50` deck / **`+10.69` parapet** | Red-brown brick (`2'-8"` piers), silver-metal NW/NE loading portals, `3`-bay East L1 ribbon windows, `4` North Kalwall/door portals |
| **`M02`** | **Central 2-Story High-Bay Flexible Lab** | `-14.93 .. +12.31` (plus core transitions to `±18.7`) | `-10.08 .. +1.63` | `0.00` → `+9.55` side decks / **`+10.30` fascia** | Full-height `8×6` clear curtainwalls w/ `4×4` hydraulic bi-fold glass overhead doors on **both** East (`X=+12.29`) and West (`X=-14.92`) |
| **`M03`** | **South 2-Story Office Wing, SW Corner & Recessed Entry** | `-23.15 .. +13.05` | `-34.72 .. -10.03` | `0.00` → `+9.65` terrace / **`+10.66` parapet** (`Canopy +3.96`) | SW silver `3×4`/`2×4` corner glass; South `3`-bay & West `2`-bay brick-framed silver/glass curtainwalls; `5×5` South Entry `E09` |
| **`M04`** | **SE 2-Story `PBE` Dark-Zinc Cube & Tall Brick Blade Pier** | `+12.97 .. +23.15` | `-39.02 .. -24.40` | `0.00` → `+9.69` deck / **`+10.89` zinc rim** (`Blade pier +12.20`) | `0.81 m` brick blade pier `E11–E13`; L1 silver Alucobond w/ `5×2` S + `2×2` E corner window + white E door; cantilevered `8`-course dark-zinc upper cube |
| **`M05`** | **3rd-Floor `Living Laboratories` & Stair/Core Bar** | `-21.75 .. +20.77` (`stepped ears at Y=-16..-10`) | `-31.20 .. -10.08` (`Double-skin to Y=-32.5`) | `+9.65` → `+15.05` deck / **`+15.65` coping** (`Trellis +16.67`) | South: `3`-bay (`9×4`) projected double-skin + `1`-bay (`3×4`) single-skin w/ louver trellis; East/West/North: smooth silver Alucobond + `2`-col 3F stair windows |
| **`M06`** | **Central 3rd-Floor Corrugated Mechanical Penthouse** | `-11.80 .. +8.20` | `-10.08 .. +10.50` | `+9.55` → `+15.05` deck / **`+15.65` coping** | Horizontal-ribbed medium-silver corrugated metal panels w/ `2` narrow vertical `1×5` clerestory slots on both East & West + West roof door + pipe guardrails |

---

## 5. Per-Face & Per-Floor Exterior Opening Schedules

### 5A. South Principal Elevation (`Y = -39.02 .. -31.20 m`, West `X = -23.15 m` → East `X = +22.25 m`)

| Zone (West → East) | GIS Edge(s) & `X` Span (`m`) | Levels | Opening Type & Exact Glazing Grid (`Cols × Rows`) | Sill → Head `Z` (`m`) | Framing & Architectural Details (`Sources`) |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **1. SW Glazed Corner Bay** | `E95–E97` (`X = -23.15 .. -15.88`) | L1–L2 (2F) | **`3 cols × 4 rows`** curtainwall (`vision + spandrel + vision + transom`) | `+0.45 → +8.95 m` | Framed in smooth silver-gray Alucobond (`1.37 m` W return jamb, `+10.66 m` top fascia) (`S04, S07C`) |
| **2. South Brick Portal — Bay W** | `E03` west third (`X = -14.41 .. -8.25`) | L1 & L2 | L1: **`4 cols × 2 rows`** (`tall lower + upper transom`); L2: **`4 cols × 2 rows`** | L1: `+0.85 → +3.65 m`<br>L2: `+5.35 → +8.15 m` | Enclosed inside `19.09 m` red-brown brick portal (`1.46 m` W brick pier `E01`, `+10.66 m` brick frieze); silver Alucobond spandrels (`S04, S06`) |
| **3. South Brick Portal — Bay C** | `E03` mid third (`X = -7.65 .. -1.50`) | L1 & L2 | L1: **`4 cols × 2 rows`**; L2: **`4 cols × 2 rows`** | L1: `+0.85 → +3.65 m`<br>L2: `+5.35 → +8.15 m` | Separated from Bays W & E by `~0.60 m` silver-gray Alucobond vertical panel pilasters (`S04, S07C`) |
| **4. South Brick Portal — Bay E** | `E03` east third (`X = -0.90 .. +4.68`) | L1 & L2 | L1: **`4 cols × 2 rows`**; L2: **`4 cols × 2 rows`** | L1: `+0.85 → +3.65 m`<br>L2: `+5.35 → +8.15 m` | Flanked on East by `1.42 m` red-brown brick pier `E05` carrying a horizontal brushed-silver building plaque at `Z ≈ +2.1 m` (`S04, S07D`) |
| **5. 3rd-Floor `Living Labs` Double-Skin (Units 1–3)** | Set back at `Y ≈ -32.45` outer / `-31.20` inner (`X = -20.2 .. +4.7`) | L3 | **`9 cols × 4 rows`** (`3` structural bays × `3` cols/bay) outer clear single-glazed wall + matching inner curtainwall | `+10.66 → +16.10 m` (`canopy +16.67 m`) | Projects `~1.25 m` south of inner wall; internal steel-grating catwalk, horizontal shading blinds, glazed East end maintenance door (`S04, S05, S10A, S10B`) |
| **6. 3rd-Floor `Living Labs` Single-Skin (Unit 4)** | Set back at `Y ≈ -31.20` (`X = +4.7 .. +12.8`) | L3 | **`3 cols × 4 rows`** single-skin curtainwall behind open `Z = +16.67 m` louver trellis | `+10.66 → +15.80 m` | Shaded by horizontal aluminum louver brise-soleil on `3` round steel posts; `2`-rail pipe safety railing along 2F terrace edge (`S04, S05, S10A`) |
| **7. Recessed Main Entrance (`HLAB1`)** | `E09` (`X = +5.52 .. +12.78`, `Y = -32.25`) | L1–L2 atrium | **`5 cols × 5 rows`** clear curtainwall; **paired aluminum/glass swing doors** in **Cols `1–2` (West side)** (`HLAB1` at `X = +7.41`) | `+0.05 → +9.15 m` (`doors 0.05 → 2.35 m`) | Flat silver-aluminum canopy at **`Z = +3.96 m`** (`~6.2 m` wide × `2.45 m` deep) hung from **`3` diagonal tie rods**; silver panel strip at East jamb (`S07B, S10C`) |
| **8. Tall South Brick Blade Pier** | `E11–E13` (`X = +12.97 .. +13.78`, `Y = -39.02 .. -32.34`) | L1–L3 fin | **Windowless** (`0` openings) | `0.00 → +12.20 m` | `0.812 m` (`2'-8"`) wide × `6.68 m` deep projecting red-brown brick fin wall w/ light precast/aluminum cap (`S04, S05, S06`) |
| **9. SE `PBE` Cube — South Face** | `E14` (`X = +13.78 .. +22.23`, `Y = -38.35`) | L1 window / L2–3 solid | L1: **`5 cols × 2 rows`** (`tall lower vision + upper transom`, wrapping SE corner); Upper cube: **`0` openings** | L1: `+0.85 → +3.45 m`<br>Zinc: `+4.20 → +10.89 m` | L1 smooth silver Alucobond; upper `6.69 m` box cantilevers `~0.35 m` south in **`8` staggered horizontal courses of dark slate-zinc panels** (`S04, S06A`) |

### 5B. East S. Russell Street Elevation (`X = +12.29 .. +23.15 m`, South `Y = -38.35 m` → North `Y = +38.95 m`)

| Zone (South → North) | GIS Edge(s) & `Y` Span (`m`) | Levels | Opening Type & Exact Glazing Grid (`Cols × Rows`) | Sill → Head `Z` (`m`) | Framing & Architectural Details (`Sources`) |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **1. SE `PBE` Cube — East Return** | `E15` (`Y = -38.35 .. -25.22`, `X = +22.25`) | L1 + L2–3 overhang | South end L1: **`2 cols × 2 rows`** corner return window; North end L1 (`Y ≈ -28.2..-25.8`): **flush white double/coiling service door** (`~2.4 × 2.8 m`); Upper cube: **`0` windows** | Window: `+0.85 → +3.45`<br>Door: `0.05 → +2.85`<br>Zinc: `+4.20 → +10.89` | L1 silver Alucobond; upper `8`-course staggered horizontal dark-zinc box cantilevers `~0.35 m` east (`S04, S05B, S06A`) |
| **2. Stepped Brick Fin Piers & 3F Silver Wall** | `E16–E30` (`Y = -25.22 .. -14.56`, `X = +16.28 .. +23.15`) | L1–L3 | **`0` vision windows** on main silver/brick planes (small recessed ground utility/egress door inside niche per `S12`) | `0.00 → +15.65 m` | Two tall red-brown brick fin piers (`E17` to `Z ≈ +11.8 m`; `E23/E27` wide brick mass to `Z ≈ +10.9 m`) against smooth `4×4` silver Alucobond 3F wall (`S05B, S06`) |
| **3. East 3-Story Stairwell Slot** | `E31–E35` (`Y = -14.56 .. -10.09`, `X = +17.71`) | L1–L3 stair | **`2 cols × 8 rows`** full-height vertical stairwell curtainwall (`+ glazed ground exit door` at base) | `+0.10 → +14.80 m` | Framed in smooth silver-gray Alucobond rising to `Z = +15.9 m` (`glows warm amber at dusk in S06B`; `S05B`) |
| **4. Recessed East High-Bay Portal** | `E37` (`Y = -10.08 .. +1.58`, recessed at `X = +12.29`) | 2F High-Bay | **`8 cols × 6 rows`** clear aluminum curtainwall: Cols `1–2` fixed + **Cols `3–6` `4×4` hydraulic bi-fold glazed overhead door** (`+ 4×2` transoms) + Cols `7–8` (`N` col has glazed `EXIT` swing door) | `+0.05 → +8.45 m` (`spandrel to +9.95 m`) | Heavy silver aluminum bi-fold door frame (`S05B, S09A, S09B`); aligned directly opposite West High-Bay `E78` |
| **5. Central Corrugated Penthouse — East Face** | Set back at `X = +8.20` (`Y = -10.08 .. +10.50`) | L3 Mech | **`2` narrow vertical clerestory slots**, each **`1 col × 5 rows`**, dividing `3` wide corrugated metal bays | `+10.10 → +14.65 m` | Horizontal-ribbed medium-silver metal siding; galvanized pipe safety railing on `+15.65 m` coping (`S05B`) |
| **6. East Thermal Systems Brick Wing** | `E42–E45` (`Y = +1.16 .. +24.53`, `X = +18.19`) | L1 windows / L2 solid | L1: **`3` wide bays**, each **`4 cols × 2 rows`** (`12` cols total, separated by `2` narrow silver metal mullions); L2: **`0` windows** | L1: `+0.85 → +3.45 m`<br>Brick to `+10.69 m` | Red-brown running-bond brick w/ narrow vertical silver Alucobond joint strip at south corner `E43` & light metal coping (`S05B, S06A`) |
| **7. NE Service / Loading Portal** | `E46–E52` (`Y = +24.53 .. +29.81`, `X = +17.89`) | L1–L2 | South (`E49`, `1.41 m`): **`1-col` glazed exit swing door + `2` transoms**; North (`E51`, `2.86 m`): **`3 cols × 4 rows` glazed sectional overhead door** | `0.05 → +3.85 m` (`silver panels to +10.69 m`) | Full-height `5.28 m` wide smooth silver-gray Alucobond vertical bay recessed slightly between brick wings (`S05B, S12`) |
| **8. NE Engine Test Cell Brick Wall** | `E53` (`Y = +29.81 .. +38.95`, `X = +18.41`) | L1–L2 | **`0` windows** (solid acoustic/containment masonry) | `0.00 → +10.69 m` | `9.14 m` (`30'-0"`) solid red-brown running-bond brick w/ light metal coping (`S05B`) |

---

### 5C. West Courtyard Elevation (`X = -23.15 .. -14.91 m`, North `Y = +39.02 m` → South `Y = -34.71 m`)

| Zone (North → South) | GIS Edge(s) & `Y` Span (`m`) | Levels | Opening Type & Exact Glazing Grid (`Cols × Rows`) | Sill → Head `Z` (`m`) | Framing & Architectural Details (`Sources`) |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **1. NW Engine Test Cell Brick Wall** | `E70` (`Y = +39.02 .. +29.47`, `X = -15.81`) | L1–L2 | **`0` windows** (`1` cast-aluminum wall-pack sconce centered at `Z ≈ +4.6 m`) | `0.00 → +10.69 m` | `9.55 m` (`31'-4"`) solid red-brown running-bond brick (`S08B, S13B`) |
| **2. NW Service / Loading Portal** | `E71–E75` (`Y = +29.47 .. +25.20`, `X = -15.42`) | L1–L2 | North (`E72`, `2.86 m`): **overhead roll-up door + `2 cols × 1 row` wide glass transom**; South (`E74`, `1.41 m`): **`1-col` glazed aluminum swing door + `2` stacked transoms** | `0.05 → +4.15 m` (`silver panels to +10.69 m`) | Full-height `4.27 m` wide smooth silver-gray Alucobond bay w/ wall sconce centered above transom (`S08B`) |
| **3. West Thermal Systems Brick Wall** | `E76` (`Y = +25.20 .. +1.63`, `X = -15.85`) | L1–L2 | **`0` exterior windows as-built** (`2` wall sconces at `Z ≈ +4.6 m`; overrides `2012` schematic plan — see `Conflict C02`) | `0.00 → +10.69 m` | `23.57 m` (`77'-4"`) solid red-brown brick; low brick basement-areaway parapet (`Z ≈ +0.9 m`, `Y ≈ +1.6..+10.5 m`) at south base (`S01, S07A`) |
| **4. Recessed West High-Bay Portal** | `E78` (`Y = +1.63 .. -10.03`, `X = -14.92`) | 2F High-Bay | **`8 cols × 6 rows`** clear aluminum curtainwall: Cols `1–2` fixed + **Cols `3–6` `4×4` hydraulic bi-fold glazed overhead door** (`+ 4×2` transoms) + Cols `7–8` (`S` col `8` has glazed `EXIT` swing door) | `+0.05 → +8.45 m` (`spandrel to +9.95 m`) | Direct East–West see-through alignment with `E37` (`S07A, S08A, S09A`) |
| **5. Central Corrugated Penthouse — West Face** | Set back at `X = -11.80` (`Y = +10.50 .. -10.03`) | L3 Mech | **`2` narrow vertical `1 col × 5 row` clerestory slots** + **`1` hollow-metal roof maintenance door** (`at Y ≈ -7.5 m`) | `+9.55 → +15.05 m` | Horizontal-ribbed medium-silver corrugated metal panels (`S07A, S08A`) |
| **6. West 3-Story Stair Tower** | `E79–E80` (`Y = -10.03 .. -14.50`, `X = -19.00`) | L1–L3 stair | **`2 cols × 8 rows`** vertical stairwell curtainwall above `~0.85 m` brick sill wall | `+0.85 → +14.80 m` | `4.47 m` (`14'-8"`) projecting tower: red-brown brick piers on L1–L2, smooth silver Alucobond cap on L3 (`to Z = +15.9 m`) (`S07A, S08A`) |
| **7. Recessed West Secondary Entrance** | `E81–E82` (`Y = -14.50 .. -16.20`, `X = -17.53`) | L1–L3 slot | **`1-col` glazed entrance door** (`0.05 → 2.35 m`) + flat silver-metal canopy (`Z ≈ +3.4 m`) + **`1 col × 7 rows`** vertical glass slot above | `+0.05 → +15.20 m` | Deeply recessed `1.47 m` east of Stair Tower `E80` and `4.22 m` east of Office Wing `E88` (`S07A, S08A`) |
| **8. West Office Wing Brick Portal** | `E83–E91` (`Y = -16.20 .. -31.03`, `X = -21.76`) | L1 & L2 (`3F` solid) | **`2` wide bays**, each **`4 cols × 2 rows`** (`2+2` sub-grouped, `8` cols/floor total) on L1 AND L2; **L3 above (`Z = +10.66..+15.65 m`): `0` windows** | L1: `+0.85 → +3.65 m`<br>L2: `+5.35 → +8.15 m` | Framed by 2-story red-brown brick piers (`E86, E90`) & `+10.66 m` brick frieze; L3 is a `5-col × 3-row` smooth silver Alucobond wall (`S07A`) |
| **9. SW Glazed Corner — West Return** | `E92–E96` (`Y = -31.03 .. -34.71`, `X = -21.77 .. -23.15`) | L1–L2 | **`2 cols × 4 rows`** curtainwall wrapping around SW corner + **`1-col × 4-row` glazed West end of 3F Double-Skin cavity** above | L1–2: `+0.45 → +8.95`<br>3F cavity: `+10.66 → +16.10` | Smooth silver Alucobond corner surround; diagonal steel struts visible inside 3F double-skin West end (`S07A, S07C`) |

---

### 5D. North Service-Apron Elevation (`Y = +38.19 .. +39.02 m`, East `X = +18.42 m` → West `X = -15.80 m`)

- **Overall Composition (`S01, S02, S11A, S11B, S12`):** `34.22 m` (`112'-3"`) wide × **`10.69 m` (`35'-0"`)** tall `2`-story red-brown running-bond brick facade facing the north asphalt delivery/testing apron, organized strictly on the **`4 × 27'-0"` (`8.23 m`) structural column grid (`S → M → J → F → D`)** serving the `4` **Engine Test Cells**:
  - **5 Red-Brown Brick Structural Piers:** Corner piers `E54–E56` (`NE`, `X = +12.02..+18.42 m`) and `E67–E69` (`NW`, `X = -15.80..-9.51 m`), plus intermediate brick piers between cells (`E61`, `E65`, with `0.76 m` corner projections `E55/E68` at both ends).
  - **4 Recessed Engine Test Cell Portals (`0.152 m = 6"` GIS brick setbacks at `X ≈ +10.4, +4.2, -4.3, -12.2 m`):** Each portal (`~5.4 m` wide × `~6.2 m` tall below the 2nd-story brick spandrel) consists of an anodized aluminum grid filled with **translucent milky-white Kalwall insulated fiberglass daylighting panels** (`2 cols × 8 rows` left + `4 cols × 3 rows` upper transom + `2 cols × 8 rows` right) framing a centered **solid beige painted hollow-metal double equipment door (`~2.44 m × 2.44 m`)** (`S11A, S11B, S12`).
  - **Upper Wall & Parapet (`Z ≈ +6.4 → +10.69 m`):** Continuous red-brown brick spandrel capped by prefinished light-gray aluminum coping (`+10.69 m`), with the `2 × 8`-fan rooftop chillers (`+11.18 m`) and `4` white exhaust flues rising just behind the parapet (`S01, S02, S05`).

---

## 6. Defining Architectural Profiles, Projections & Depth Schedule

| Architectural Feature | Measured / Calibrated Dimensions & Profile | Source Basis |
| :--- | :--- | :--- |
| **3F Double-Skin Facade Cavity (Units 1–3)** | Projects **`1.25 m`** (`~4'-1"`) south of inner 3F curtainwall (`X = -20.2..+4.7 m`, `Z = +10.66..+16.67 m`); `9` outer aluminum mullions (`0.07 × 0.16 m`), internal galvanized bar-grating catwalk at `Z ≈ +10.75 m`, glazed East end door (`0.95 × 2.20 m`), corrugated metal soffit canopy | `S01, S02, S04, S10A, S10B` |
| **3F Louvered Solar Trellis (Unit 4)** | Cantilevers **`1.35 m`** south at **`Z = +16.67 m`** (`X = +4.7..+13.0 m`), supported on `3` slender round steel posts (`Ø ~0.11 m`) anchored behind 2F parapet; `~10` horizontal aluminum airfoil/blade louvers (`~0.12 m` pitch) inside `0.20 m` steel perimeter channel | `S02, S04, S05B, S10A` |
| **South Main Entrance Canopy (`E09`)** | **`6.20 m` wide × `2.45 m` projection × `0.22 m` fascia thickness** at **`Z_top = +3.96 m`** (`soffit +3.74 m`), clad in smooth silver Alucobond (`2` recessed downlights in soffit), hung from **`3` diagonal stainless-steel tie rods (`Ø 0.025 m`)** rising at `~52°` to mullions at `Z ≈ +6.8 m` | `S02, S04, S07B, S10C` |
| **Tall South Brick Blade Pier (`E11–E13`)** | **`0.812 m` (`2'-8"`) E–W thickness × `6.681 m` (`21'-11"`) N–S projection × `12.20 m` height**, red-brown brick on both faces, topped by `0.14 m` light precast/metal coping | `S01, S04, S05B, S06A` |
| **SE Dark-Zinc Cube Overhang (`E14–E15`)** | Upper `6.69 m` tall zinc box (`Z = +4.20..+10.89 m`) cantilevers **`0.32 m`** proud over Level-1 silver Alucobond wall on both South (`E14`) and East (`E15`), divided into **`8` horizontal courses (`~0.83 m` high each)** with staggered vertical flat-lock seams | `S01, S02, S04, S05B, S06A` |
| **Brick-to-Curtainwall & Panel Reveals** | Brick portals (`South E01–E05`, `West E86–E90`, `East piers E17/E27/E43`) project **`0.20–0.40 m`** proud of inset silver Alucobond spandrels; glass planes sit **`0.10–0.14 m`** behind outer aluminum mullion caps (`0.065 m` face × `0.14 m` depth) | `S01, S04, S07A, S09A` |
| **East & West High-Bay Bi-Fold Frames** | `4`-col × `4`-row center doorway (`~5.80 m` wide × `~5.40 m` clear height) has heavy **`0.14 × 0.18 m`** perimeter steel/aluminum portal frame & horizontal bi-fold hinge rail at mid-height (`Z ≈ +2.75 m`) | `S07A, S08A, S09A, S09B` |
| **Rooftop & Terrace Safety Guardrails** | `1.07 m` (`42"`) tall two-rail galvanized/painted aluminum tubular pipe guardrails (`Ø 0.045 m`, post spacing `~2.4 m`) on 2F South terrace (`X = +4.7..+12.8`) and 3F/Penthouse East, North, and West parapets | `S05B, S06A, S10A` |

---

## 7. Rooftop Architecture & Mechanical Equipment Schedule (`S01, S02, S03, S05`)

1. **Central `4×2` Pitched Glass Atrium Skylight:** Local `X = -4.50 .. +0.20 m`, `Y = -15.20 .. -12.20 m`; `0.35 m` curb on `+15.05 m` deck rising to **`Z_ridge = +15.81 m`** (`4` E–W lites × `2` N–S slopes in white/silver aluminum framing).
2. **Two `2×4` (`8`-Fan) Air-Cooled Chiller / Condenser Banks (North Roof `+9.50 m` Deck):**
   - **NW Chiller Bank:** `X = -11.6 .. -4.8 m`, `Y = +32.0 .. +35.6 m`, `Z = +9.50 → +11.18 m` (`8` circular dark fan grilles on top).
   - **NE Chiller Bank:** `X = +4.6 .. +11.4 m`, `Y = +32.0 .. +35.6 m`, `Z = +9.50 → +11.18 m` (`8` circular dark fan grilles on top).
3. **North Parapet Linear Exhaust Curbs & Goosenecks:** `4` low rectangular galvanized curbs along `Y ≈ +37.0 m` (`X ≈ -13, -3, +4, +14 m`, `Z ≈ +10.4 m`), `2` curved gooseneck hoods near `Y ≈ +19.5 m` (`X ≈ -1.5, +3.5 m`, `Z ≈ +10.8 m`), and **`4` slender white cylindrical lab/engine exhaust flues** (`Ø ~0.35 m`, rising to `Z ≈ +14.5..+16.8 m` per `S05A/B`).
4. **3rd-Floor `Living Labs` Roof Curbs:** `3` compact HVAC/exhaust curb boxes along the South 3F parapet (`Y ≈ -28.8 m`, `X ≈ -16.0, -7.5, +1.5 m`, `Z = +15.05 → +16.35 m`) plus `3–4` small exhaust hoods on the Central Penthouse (`X ≈ -5..+1 m, Y ≈ -4..+2 m`, `Z ≈ +15.8 m`).

---

## 8. Multi-View Facade Material & Color Map (Photographic Estimates — Uncalibrated)

> *Color values below are photographic visual estimates cross-checked across winter sun (`S01/S03`), summer/noon sun (`S04, S05`), autumn sun (`S06A`), overcast (`S07A`), and dusk (`S06B`); they are not calibrated physical reflectance measurements.*

| ID | Material Family | Where Used | Visual Character & Joint Scale | Estimated Linear Base Color `(R, G, B)` & Roughness |
| :--- | :--- | :--- | :--- | :--- |
| **`MAT01`** | **Purdue Red-Brown Running-Bond Brick** | `M01` N/E/W walls, South `E01–E05` portal, Blade Pier `E11–E13`, East fins, West stair/office | Modular brick (`~203 × 57 mm`) w/ warm medium-red/terracotta-brown range (NOT dark maroon and NOT bright orange) & light buff-gray mortar | `(0.26, 0.095, 0.065)` to `(0.34, 0.125, 0.080)`, `roughness = 0.78`, `metallic = 0.0` |
| **`MAT02`** | **Smooth Silver-Gray ACM (`Alucobond`)** | L1–L2 spandrels, SW corner, Entry canopy/fascias, SE L1 base, 3F East/West walls, NE/NW portals | Large flat cassette panels (`~1.2–1.5 m × 0.9–1.5 m`) w/ crisp dark `15 mm` reveal joints; cool light silver-metallic sheen | `(0.52, 0.55, 0.57)`, `roughness = 0.36`, `metallic = 0.45` |
| **`MAT03`** | **Dark Charcoal / Slate-Zinc Flat-Lock Panels** | Upper overhanging box of SE `PBE` Cube (`E14, E15`, `Z = +4.20..+10.89 m`) | **`8` horizontal courses (`~0.83 m` tall)** of staggered rectangular pre-weathered dark slate-charcoal zinc/metal panels (matte-satin, slightly cool green-slate cast in sun `S04/S06A`) | `(0.085, 0.098, 0.098)`, `roughness = 0.42`, `metallic = 0.55` |
| **`MAT04`** | **Corrugated Medium-Silver Penthouse Siding** | Central 3F Mechanical Penthouse (`M06` E, W, N walls) & Double-Skin canopy soffit | Horizontal sinusoidal/box-ribbed galvanized/silver-painted metal siding (`~100 mm` rib pitch) | `(0.42, 0.45, 0.47)`, `roughness = 0.40`, `metallic = 0.60` |
| **`MAT05`** | **Clear Anodized / Silver Curtainwall Mullions** | All curtainwalls, bi-fold doors, solar trellis louvers, parapet copings & guardrails | Crisp satin silver-aluminum extrusions | `(0.58, 0.60, 0.62)`, `roughness = 0.30`, `metallic = 0.75` |
| **`MAT06`** | **High-Performance Low-E Vision Glazing** | All vision windows, `E37/E78` High-Bay, `E09` South Entry, 3F Living Labs & Skylight | Subtle cool blue-green low-E reflection in daylight (`S04, S10A`) w/ clean partial interior transmission (`S06B, S09A`) | `(0.09, 0.17, 0.18)`, `roughness = 0.06`, `IOR = 1.52`, `transmission = 0.65–0.75` |
| **`MAT07`** | **Translucent Milky-White Kalwall Panels** | `4` North Engine Test Cell portals (`E56–E68`) | Diffused cellular fiberglass sandwich panels in `~0.6 × 1.2 m` aluminum shoji-like grid (`opaque-translucent milky white`, NOT clear glass) | `(0.68, 0.70, 0.69)`, `roughness = 0.45`, `subsurface/transmission` |
| **`MAT08`** | **White TPO Roof Membrane & Gray Walk Pads** | All flat roof decks (`+9.50, +9.69, +15.05 m`) | Bright off-white/light-gray weathered TPO (`S01, S03`) w/ darker neutral-gray (`0.22, 0.23, 0.24`) nonslip paver strips | `(0.70, 0.71, 0.70)`, `roughness = 0.72` |

---

## 9. Exterior-Only Mode Interior Evidence & Glazing-Readability Note (`Brief 1.6`)

- **Scope Rule (`AGENT_BRIEF.md` Section 1.6):** In `exterior_only` mode, do **not** perform an interior build/scoring pass or create `interior_layout.md`. However, **existing schematic interior objects in `5dfe15ad317d` (`Schematic_Interior`: `3` floor plates, corridor, `2` stairs, worktables, monitors, partitions, and `3` High-Bay rig frames) must be preserved** (not deleted to simplify), and **what shows through the glazing counts in the exterior rubric**.
- **Public Interior Evidence Noted (For Future Full-Interior Pass):** Published `1st, 2nd, 3rd` floor architectural plans (`S12`), Flad High-Bay & 2F collaboration lobby photos (`flad_01–05`, `S09, S10C`), Pepper Construction 3F Living-Lab open office photo (`pepper_9801_18`), and Herrick newsletter photos of psychometric chambers, engine cells, and basement mechanical corridor (`S11`, `nl_fall2012 p.5`).
- **Below-Grade Basement Constraint (`Brief 1.5/1.6`):** `HLAB` has a below-grade mechanical basement (`nl_fall2012 p.5`), which is **properly excluded (`Z ≥ 0.00 m`)** so `sp_render.py`'s `add_ground()` keeps `SP_Ground` flush at `Z = 0.00 m`.
- **Required Exterior Glazing-Support Fixes During Rebuild:**
  1. **Cut/omit Floor 2 (`+4.57 m`) and Floor 3 (`+9.75 m`) slabs inside the double-height High-Bay (`Y = -10.08..+1.60 m`) and double-height South Entry Vestibule (`X = +5.52..+12.78, Y = -32.25..-25.5 m`)** so `E37` and `E78` have a clean unobstructed 2-story East-to-West sightline (`S09A`) and `E09` reads as a 2-story glazed lobby (`S07B, S10C`).
  2. Raise Floor 3 slab to `Z ≈ +9.75..+10.50 m` (so no slab cuts across L2 windows) and confine Floor 3 geometry inside the `M05/M06` upper footprint (`never protruding into the +9.50 m 2-story roofs!`).
  3. Hide or tuck away the giant floor-mounted `FONT` zone-label objects (`HLAB schematic zone label | ...`) if visible through exterior curtainwalls.

---

## 10. Explicit Design-vs.-As-Built Conflicts (`C01–C03`) & Remaining Evidence Gaps (`G01–G03`)

### Reconciled Conflicts (Follow As-Built `2013–2026` Evidence)
- **`C01` — 2012 Design Rendering Rooftop PV Array & Open North Trellises (`S12`) vs. As-Built Roofs (`S01, S02, S03, S05`):** The `2012` SW aerial rendering (`S12`) depicted `3` rows of tilted solar PV racks on the `Living Labs` roof and `3` open trellis frames on the North roof. Post-completion `2013–2023` 3-inch orthophotos (`S01, S03`), `2018` LiDAR (`S02`), and the CHPB drone photo (`S05`) prove **neither was built**; instead, the North roof carries two `8`-fan chiller banks (`+11.18 m`) and the `Living Labs` roof is open white TPO with the `4×2` skylight (`+15.81 m`). **Model the as-built roof (`S01–S03, S05`).**
- **`C02` — 2012 Floor-1 Plan Schematic West Thermal Windows (`S12`) vs. As-Built Solid Brick Wall (`S07A`):** While the `2012` 1st-floor plan (`S12`) drew `3` ribbon windows on both East (`E45`) and West (`E76`) Thermal walls, the Summer `2013` frontal West photograph (`S07A`) proves **the West Thermal wall (`E76`) was built as solid windowless red-brown brick** (with `2` wall sconces and a low basement-areaway retaining wall), whereas the East Thermal wall (`E45`) retained its `3` `4×2` ribbon windows (`S05B`). **Model `E76` windowless per `S07A`.**
- **`C03` — 2015 West Plaza Cupola Sculpture Outside Building Footprint (`S03, S08A`):** Installed at `local X ≈ -31.5 m, Y ≈ -10.5 m` (`8.35 m` outside `FID 878`). **Omit from `Asset_ray_w_herrick_laboratories` to preserve verified bounds.**

### Remaining Minor Evidence Gaps
- **`G01` — External Ground-Level Frontal Photograph of Full North Service-Apron Wall (`E54–E69`):**
  - *Why absent:* The north service yard between `HLAB` and the `Livestock Judging Pavilion` is a restricted loading/engine-testing apron with no public street-view coverage or published post-2013 exterior wide shot.
  - *How constrained:* Horizontal bay & `0.152 m` (`6"`) door-recess positions are measured in `FID 878` + `3`-inch orthophotos (`S01`), parapet height (`+10.69 m`) is measured in `3DEP` LiDAR (`S02`), the `4`-cell door symmetry is drawn on `S12`, and the exact translucent `Kalwall` mullion grid + centered double hollow-metal doors are photographed from inside looking north to the Judging Pavilion (`S11A, S11B`). Residual uncertainty is limited to exact exterior wall-sconce/louver trim above the `4` Kalwall portals (`±0.25 m`).
- **`G02` — Exact Inscribed Text on Small Brushed-Silver Plaque on South Brick Pier `E05`:**
  - *Why absent:* Visible as a `~0.75 × 0.35 m` brushed-silver horizontal plaque at `Z ≈ +2.1 m` on `E05` (`S04, S07D`), but resolution is too coarse to read sub-line lettering.
  - *Modeling guidance:* Model the clean brushed-aluminum plaque plate (`~0.75 × 0.35 × 0.03 m`) at `E05` without inventing tiny illegible body text.
- **`G03` — Recessed Basement Areaway Stair Details Behind Low West Retaining Wall (`Y ≈ +1.6..+10.5 m`, `X ≈ -17.8..-15.8 m`):**
  - *Why absent:* Screened behind the `~0.9 m` low brick retaining wall in `S07A` and dark shadow in `S01/S03` (and below-grade geometry must not drop `Z < 0.00 m` due to `sp_render.py`).
  - *Modeling guidance:* Model the above-grade `~0.90 m` brick areaway parapet wall with dark grated/recessed cap at `Z ≥ +0.02 m` so `SP_Ground` remains flush at `Z = 0.00 m`.
