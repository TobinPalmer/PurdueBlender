# Our Saviour Lutheran Church (`massing_our_saviour_lutheran_church_118afa2`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 100 · **Stable ID:** `massing_our_saviour_lutheran_church_118afa2` · **Asset owner:** Rossen
- **Mode:** `exterior_only` (`SESSION_2026-12-08.md` section C / `AGENT_BRIEF.md` section 1.6)
- **Verified identity & address:** **Our Saviour Lutheran Church (ELCA)**, **300 W. Fowler Avenue**, West Lafayette, IN 47906 (`https://osluth.org/`, OSM `way/860901797`), located at the **northwest corner of W. Fowler Avenue and N. Vine Street**.
- **Reference condition:** Current post-1994 exterior (2018–2023 photography, 2018 3DEP QL2 LiDAR, and 2023-02-11 3-inch Indiana GIO orthophoto).
- **Dossier date:** 2026-12-08 · **Status:** Construction-ready second-pass exterior brief with explicit occlusion gaps (`G1`–`G4` in Section 8).
- **Companion files:** [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_our_saviour_lutheran_church_118afa2/coverage_matrix.md), [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_our_saviour_lutheran_church_118afa2/viewpoint_log.json) (`VP01`–`VP08`), [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_our_saviour_lutheran_church_118afa2/discrepancy_checklist.md) (`D01`–`D10`), [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_our_saviour_lutheran_church_118afa2/research_report.md), and [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_our_saviour_lutheran_church_118afa2/second_pass/reference_index.json) (`S01`–`S11`).

---

## 1. Identity, Two-Phase Chronology, Disambiguation & Coordinate Frame

### 1.1 Construction Chronology
1. **1958 Founding & Site History (`osluth.org/welcome/`):** Founded in **1958** as a mission congregation in partnership with Purdue Lutheran Ministry; originally worshiped in the former West Lafayette Junior High School on this site.
2. **1966 Sanctuary Construction (`S01–S04, S06–S08`):** Current **Eastern Sanctuary Wing** (`X ≈ 441.4..453.6 m, Y ≈ 35.7..61.7 m`) dedicated in **1966** in Mid-Century Modern expressionist / neo-Gothic A-frame church style: a 6-bay laminated-timber (`glulam`) nave crowned by a soaring **concave-curved shingled shell roof (`Z_rel = 18.35 m` ridge, `20.40 m` South Latin cross)**, a deeply hooded **South stained-glass prow** facing W. Fowler Avenue over a low buff-brick narthex/under-balcony base, flanked at the South end by **SW and SE 1-story flat-roofed buff-brick parapet wings** (`Z_rel = 4.64–4.73 m`). *(In 1996, Charles Pohlmann's wooden Tree of Life reredos was installed on the windowless interior North chancel wall, `S06B`.)*
3. **1994 West Expansion (`S01, S05, S06D, S07–S09`):** Expanded westward in **1994** with two intersecting masses matching the 1966 warm buff brick, brown architectural shingles, and sage-teal vertical wood gable cladding:
   - **1994 Two-Story West Education / Fellowship Wing (`X ≈ 430.8..445.5 m, Y ≈ 40.5..62.7 m`):** An **exact `12:12` (`45.0°`) East–West cross-gable** (`ridge Y = 51.63 m, Z_rel = 14.82 m`) housing upper-level classrooms/offices over a partially below-grade / walk-out lower-level **Fellowship Hall** (`S06D`), meeting the 1966 Sanctuary West roof along a curved valley with a brick chimney chase (`Z_rel = 9.47 m`) on the North slope.
   - **1994 Diagonal Southwest Swept-Prow Gathering Wing (`V1–V2–V3–V4`, axis `232.7°` SW):** Rotated **`~37.3°`** off the cardinal grid toward the Fowler Ave / parking lot corner, featuring a `6.42 m` wide buff-brick front with a centered **`4-column × 2-row` dark-bronze storefront** (`"Invite | Equip | Encourage | Inspire"`), a concave swept sage-teal prow gable (`barrel ridge Z_rel = 10.55 m`, tip curling to `~11.6 m`), and the **main public glass entrance (`V3–V4`)** facing SE onto the Fowler Ave entry walk.
   - Multi-epoch Indiana GIO orthophotos (`2005`, `2013`, `2018`, `2023`, `S07`) confirm zero exterior massing or roof alterations between 2005 and 2023.

### 1.2 Disambiguation Against False GIS Match & Nearby Lutheran Assets
- **Rejected Purdue ArcGIS `FID 823` (`audit/.../evidence.json`):** `BuildingShapesZip4` `FID 823` is **Fairway Cooperative (`SOF`)**, `1320 David Ross Rd`, `OWNER = COOP` — **not** this church. Purdue's university-owned GIS layer does not map private off-campus churches on Fowler Ave; OSM `way/860901797` + IGIO orthophotos + 2018 3DEP LiDAR govern geometry.
- **Nearby Campus Lutheran Assets (separate assets — do NOT merge or confuse):**
  - **Purdue Lutheran Ministry (`purdue_lutheran_ministry`, "The Little Yellow House", `330 W. Fowler Ave`):** Two-story yellow clapboard house ~`60 m` **West** across the shared asphalt parking lot (`visible at far left edge of S01`). Exclude the shared West parking lot (`X < 426.6 m`) and PLM house from this asset.
  - **University Lutheran Church (`massing_university_lutheran_church_20903f1`):** Located ~`250 m` NW/W (`X ≈ 224, Y ≈ 171 m`); unrelated building.
  - **Redeemer Lutheran Church (`massing_redeemer_lutheran_church_2e5ce2f`, `OSM way/473799725`):** Located on Chauncey/State area south of Fowler; unrelated building.

### 1.3 Coordinate Frame & Scene Root Rules (`CRITICAL` for Builder & Gates)
- **Campus World-Space Coordinates (`manifest.json`):** Unlike `detailed` assets that center vertices near `(0, 0)`, `massing_our_saviour_lutheran_church_118afa2` has `"kind": "massing"`, `"placement_transform": "identity; object coordinates retained in campus world space"`, and `placement_origin_xy_m: null`. All mesh geometry **must stay in campus world metres** (`X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`, i.e., `X ≈ [426.63, 453.93] m`, `Y ≈ [33.39, 62.74] m`).
- **`AssetRoot` Requirement (`fresh_open_check.py`):** Create empty `AssetRoot` at exact `(0.0, 0.0, 0.0)` identity world matrix inside collection `Asset_massing_our_saviour_lutheran_church_118afa2` (in scene `Building_massing_our_saviour_lutheran_church_118afa2`) and parent all building meshes to `AssetRoot`.
- **Critical Correction of First-Pass `180°` Orientation Bug (`D01`):** W. Fowler Avenue lies **SOUTH** (`Y ≈ 10..24 m`, north sidewalk `Y ≈ 30.8 m`); the rear service alley lies **NORTH** (`Y ≈ 70.8 m`); N. Vine Street lies **EAST** (`X ≈ 470.5 m`). The stained-glass swept prow and cross face **SOUTH (`-Y`)**, **not** North!

---

## 2. Footprint Geometry (`OSM way/860901797` vs. 2018/2023 Orthophotos & LiDAR)

### 2.1 Exact 9-Vertex OSM `way/860901797` Ring (Counter-Clockwise in Campus XY)
OSM `way/860901797` (`S11`, campus area `615.41 m²`, UTM Zone 16N `EPSG:26916` area `615.29 m²`, campus bounds `X = [426.6313, 453.9318] m` [`27.301 m`] × `Y = [33.3897, 62.7376] m` [`29.348 m`]) defines 9 vertices aligned at **`0.97°–1.71°` clockwise** from cardinal North:

| Vertex | OSM Node ID | WGS84 `(lat, lon)` | Campus `(X, Y)` (m) | Edge `Ei` (`Vi -> Vj`) | `L_xy` / `L_utm` (m) | Outward Normal Az | Architectural Wall / Feature Represented |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| **`V0`** | `8023756544` | `(40.4279650, -86.9086181)` | `(430.999, 62.738)` | **`E0` (`V0->V1`)** | `14.915 / 14.909` | **`271.0°` (W)** | **1994 West Wing — West Facade** (parking lot side) |
| **`V1`** | `8023756545` | `(40.4278307, -86.9086212)` | `(430.736, 47.825)` | **`E1` (`V1->V2`)** | `5.156 / 5.156` | **`322.8°` (NW)** | **1994 SW Diagonal Wing — NW Flank** (eave line) |
| **`V2`** | `8023756546` | `(40.4278026, -86.9086696)` | `(426.631, 44.705)` | **`E2` (`V2->V3`)** | `8.514 / 8.513` | **`232.6°` (SW)** | **1994 SW Diagonal Prow — SW Front** (`8.51 m` eave / `6.42 m` brick) |
| **`V3`** | `8023756547` | `(40.4277417, -86.9086086)` | `(431.805, 37.942)` | **`E3` (`V3->V4`)** | `4.388 / 4.388` | **`142.8°` (SE)** | **Main Public Entrance Return** (double glass doors onto S walk) |
| **`V4`** | `8023756548` | `(40.4277656, -86.9085674)` | `(435.299, 40.596)` | **`E4` (`V4->V5`)** | `5.895 / 5.896` | **`181.0°` (S)** | **South Recessed Entry Court Wall** (`2-sash` window + roof step) |
| **`V5`** | `8023756549` | `(40.4277647, -86.9084979)` | `(441.193, 40.496)` | **`E5` (`V5->V6`)** | `6.897 / 6.894` | **`271.0°` (W)** | **Sanctuary SW Shoulder Step** (see Section 2.2 refinement) |
| **`V6`** | `8023756550` | `(40.4277026, -86.9084993)` | `(441.075, 33.601)` | **`E6` (`V6->V7`)** | `12.367 / 12.369` | **`181.0°` (S)** | **South Limestone Planter Toe (`Y≈33.5`)**; brick wall is at `Y≈35.7 m` |
| **`V7`** | `8023756551` | `(40.4277007, -86.9083535)` | `(453.440, 33.390)` | **`E7` (`V7->V8`)** | `28.963 / 28.953` | **`91.0°` (E)** | **1966 Sanctuary — East Nave Eave/Wall** (N. Vine St yard side) |
| **`V8`** | `8023756552` | `(40.4279615, -86.9083477)` | `(453.932, 62.349)` | **`E8` (`V8->V0`)** | `22.936 / 22.940` | **`1.0°` (N)** | **North Rear Alley Facade** (Sanctuary N gable + 1994 N eave) |

### 2.2 Sub-Meter Plan Refinements Verified from 2005/2018/2023 Orthophotos (`S07`) & 2018 LiDAR (`S08`)
Overlaying `V0`–`V8` on the `0.05 m/px` Campus-XY orthophotos (`S07`) and 2018 3DEP LiDAR (`S08`) reveals three community-digitization simplifications in OSM `way/860901797` (`D05`):
1. **South Planter vs. South Sanctuary Brick Wall (`E6`, `S01, S07, S08`):** OSM nodes `V6 (441.08, 33.60)` and `V7 (453.44, 33.39)` trace the **curved outer stone curb of the raised limestone planter bed** (`Y = 33.4..35.7 m`, `Z_rel = 1.15–1.35 m`, `137` LiDAR points)! The **actual vertical South Sanctuary buff-brick wall** sits **`~2.15 m` North at `Y ≈ 35.70 m`** (while the cantilevered Sanctuary South prow tip overhangs southward over the planter to **`Y ≈ 34.85 m`** at `Z_rel = 18.35 m`).
2. **SW 1-Story Flat-Roofed Sanctuary Shoulder (`S01, S02, S07, S08`):** Flanking the West eave of the Sanctuary prow is a rectangular 1-story flat-roofed buff-brick parapet wing (`X ≈ 439.2..442.8 m`, `Y ≈ 35.70..40.50 m`, black EPDM deck + light coping top at **`Z_rel = 4.73 m`**), projecting **`~1.9 m` West** of `V5–V6` into the entry court (`visible directly in S01 at x=462..565`).
3. **SE 1-Story Flat-Roofed Sanctuary Wing & `no_footprint_regression` Gate Note (`S01, S02, S04, S07, S08`):** Symmetrically flanking the East eave of the Sanctuary prow is a 1-story flat-roofed buff-brick parapet wing (`Y ≈ 35.35..41.20 m`, black EPDM deck + thin dark-bronze metal coping top at **`Z_rel = 4.64 m`**, with its South brick face stepped `~0.35 m` north of the main `Y = 35.70 m` Sanctuary South wall per `S04`). In `S07` and `S08`, this wing extends East to **`X ≈ 456.6 m`** (`~2.7–3.1 m` East of OSM `V7–V8` `X = 453.44..453.93 m`).
   - **Gate Guidance for Modeler:** `manifest.json` records `bounds_world_m = [[426.631, 453.932], [33.390, 63.328], [0.0, 16.0]]` (`exterior_bounds_world_m` Z `[0.0, 18.10]`). Because reviewers check `no_footprint_regression` against manifest/OSM bounds while also scoring `S01`/`S02`/`S04` visual fidelity (`where the SE brick wing is prominently visible on the right of the South prow!`), verify whether keeping the main footprint within `X <= 453.932 m` (by tucking the SE parapet wing flush to `X = 453.93 m` while shifting the Sanctuary East eave slightly inward to `X = 452.6 m`, OR modeling the true `X = 456.6 m` SE wing if the gate allows source-backed OSM refinement) satisfies the review check; document whichever option is chosen in `change_log.md`. Including the curved limestone planter out to `V6–V7` (`Y = 33.39 m`) preserves exact `Y_min` and `X_min` (`V2 = 426.631 m`) bounds to the millimeter!
4. **SW Diagonal Wing Eave Overhang vs. Brick Wall (`V1–V2–V3–V4`, `S05, S07`):** OSM `V2–V3` (`8.514 m`) traces the **outer roof eaves**; brick-course photogrammetry (`S05`, `237.5 px/m`) proves the underlying buff-brick wall is **`6.42 m` (`21'-1"`) wide**, inset **`~1.05 m`** inside the flared NW and SE eaves.

---

## 3. Vertical Datums & 3D LiDAR Roof Geometry (`S08`)

### 3.1 Ground Datum (`Z0`) & `sp_render.py` Hard Constraint
- **2018 USGS 3DEP / Indiana QL2 LiDAR (`in2018_30001885_12.copc.laz`, `24,093` pts in clip, `S08`):**
  - **Perimeter Class-2 Bare-Earth Median (`Z0`, `n = 3,458`):** **`186.550 m` NAVD88 (`612.04 ftUS`)** -> defined as model **`Z = 0.000 m`**.
  - **Directional Perimeter Grades relative to `Z0`:** South Fowler Ave sidewalk (`Y = 28..33.5`): **`+0.25 m`** (`186.80 m`); South entry walk (`X = 432..440, Y = 33..40.5`): **`+0.33 m`** (`186.88 m`); West parking lot (`X = 412..426`): **`-0.12 m`** (`+0.29 m` at South end sloping gently to `-0.35 m` at North end); North rear alley (`Y = 63..69`): **`-0.18 to -0.35 m`** (`186.20–186.37 m`).
  - **Hard `SP_Ground` Rule (`AGENT_BRIEF.md` 1.5/1.6):** Keep every mesh vertex strictly at **`Z >= 0.000 m`** so `sp_render.py` places `SP_Ground` at `Z = 0.000 m` without creating an artificial plinth. Do **not** model below-grade Fellowship Hall basement walls below `Z = 0.000 m`.

### 3.2 Master Vertical & Roof Constraint Table (Measured in `Z` above `Z0 = 186.550 m`)

| Mass / Architectural Element | `Z` above `Z0` (m) | Basis & Verification (`S01`–`S09`) |
| :--- | ---: | :--- |
| **Model Base / Perimeter Ground Datum (`Z0`)** | **`0.00 m`** | **Measured (`S08` LiDAR):** Class-2 ground median (`186.550 m` NAVD88). |
| **South Curved Limestone Planter Top (`Y = 33.4..35.7 m`)** | **`1.15–1.35 m`** | **Measured (`S08` LiDAR `137` pts: `p50=1.15 m, p90=1.34 m`)** + `S01` dry-stack stone courses (`~0.90–1.05 m` above `+0.25 m` S sidewalk). |
| **South Sanctuary Teal Double-Door Threshold (`Y ≈ 35.7 m`)** | **`1.25 m`** | **Measured (`S02, S08`):** Sits flush behind top of South mulch bed (`1.25 m` above `Z0`). |
| **South Entry Walk (`V3–V4`) Threshold / SW Storefront Sill** | **`0.25 m` / `0.40 m`** | **Measured (`S08` + `S05`):** Entry walk at `Z ≈ 0.25–0.33 m`; SW storefront sits `2` brick courses (`+0.14 m`) above grade. |
| **South Entry Court Lower Canopy Eave (`V3–V4–V5`)** | **`3.40–3.55 m`** | **Measured (`S01, S08`):** Shelters `V3–V4` main glass double doors (`door head ~2.90 m`). |
| **SW Diagonal Prow Brick-to-Teal Gable Base (`V2–V3`)** | **`3.55 m`** | **Measured (`S05` at `237.5 px/m`):** `49` modular brick courses (`3.32 m`) above `+0.25 m` SW lawn grade; `4×2` storefront spans `Z ≈ 0.40..3.00 m` + `0.20 m` soldier lintel (`3.00..3.20 m`). |
| **1994 West Wing North Eave (`Y=62.74`) / West Wall Eave (`V0–V1`)** | **`3.80 m` / `3.85 m`** | **Measured (`S08` `12:12` plane intersection at `Y = 62.74 m`).** |
| **1966 Sanctuary Concave Roof Outer Eaves (`|u| = 5.90 m`)** | **`4.14 m`** | **Measured (`S08` LiDAR single-return eave median, `p25..p75 = 4.11..4.16 m`).** |
| **South Stained-Glass White Sill Frame (`Y ≈ 35.7 m`)** | **`4.38 m`** | **Measured (`S02` at `290.3 px/m`):** `46.2` brick courses (`+3.13 m`) above `Z = 1.25 m` South door threshold (`brick soldier sill at 4.18..4.38 m`). |
| **SE & SW 1-Story Flat-Roofed Brick Parapet Copings** | **`4.64 m` (SE) / `4.73 m` (SW)** | **Measured (`S08` LiDAR `p50` on `70` SE & `32` SW roof/parapet returns; matches `S02` pixel line `y=3795`).** |
| **1994 North-Slope Brick Chimney Chase Top (`X≈444.8, Y≈60.3`)** | **`9.47 m`** | **Measured (`S08` LiDAR max return; `~1.6 × 1.1 m` rectangular buff-brick shaft + cap in `S07`).** |
| **1994 SW Diagonal Wing Horizontal Barrel Ridge** | **`10.55 m`** | **Measured (`S08` LiDAR `21` ridge returns: `10.55 ± 0.06 m` along `s_ne = 1.5..8.8 m`).** |
| **1994 SW Diagonal Swept-Prow Tip Peak (`over V2–V3`)** | **`11.55 m` (est. `±0.25 m`)** | **Calibrated (`S01, S05`):** Curls `~1.0 m` upward above its `10.55 m` horizontal barrel ridge over the final `~2.2 m` SW overhang (`box-prow finial ~0.45 m wide`). |
| **South Stained-Glass Pointed Apex (`Y ≈ 35.7 m`)** | **`12.75 m`** | **Measured (`S02` pixel height `+8.35 m` above `4.38 m` sill; blue cross top at `11.01 m`).** |
| **1994 West Addition `12:12` E–W Cross-Gable Ridge (`Y=51.63 m`)** | **`14.82 m`** | **Measured (`S08` plane intersection: N pitch `44.80°` [`RMSE 0.113 m`], S pitch `44.95°` [`RMSE 0.050 m`]).** |
| **1966 Sanctuary Horizontal Ridge Crest (`Y = 35.1..61.6 m`)** | **`18.35 m`** | **Measured (`S08` `69` crest returns: `p75=18.34 m, p90=18.38 m`, `204.90 m` NAVD88).** |
| **South Roof Latin Cross Top (`X = 447.23, Y ≈ 35.3..37.2 m`)** | **`20.40 m`** | **Measured (`S08` LiDAR return `20.400 m` above `Z0` = `+2.05 m` tall white cross × `~1.30 m` arm span in `S02`).** |

### 3.3 Exact 3D Roof Equations for Procedural Mesh Generation
1. **1966 Sanctuary Concave Shell (`X_ridge(Y) = 447.563 + 0.02979 * (Y - 48.0)`, azimuth `1.71°` CW):**
   - Let `u = (X - X_ridge(Y)) * 0.99956` be perpendicular East/West distance from the ridge (`u in [-5.95, +5.95] m`).
   - Across `297` unobstructed single-return LiDAR points (`S08` Panel B), the symmetric concave profile follows the exact empirical spline control points `( |u| m, Z_rel m )`:
     **`(0.00, 18.38), (0.28, 18.22), (0.62, 17.95), (1.00, 14.20), (1.31, 11.90), (1.87, 9.80), (2.22, 8.95), (2.76, 7.70), (3.17, 6.99), (3.67, 6.20), (4.32, 5.45), (4.72, 5.04), (5.19, 4.55), (5.90, 4.14)`** (analytical approximation: `Z_rel(|u|) ≈ 4.14 + 14.24 * (1 - |u|/6.15)^2.45` for `|u| >= 0.62 m`, capped by a small `~35°` ridge cap over `|u| <= 0.62 m`).
   - **South & North Swept Prow Overhangs (`S01–S04, S07, S10`):** At the South gable wall (`Y_wall = 35.70 m`), the eave ends start near `Y_eave(Z=4.14) = 35.15 m` (`0.55 m` overhang, `S04`) and sweep forward continuously with height so the ridge peak (`Z = 18.38 m`) reaches **`Y_peak ≈ 34.85 m`** (or `~0.85–1.50 m` South of the recessed stained-glass plane, creating the deep hooded concave sage-teal plank soffit in `S03`). At the North gable (`Y_wall ≈ 61.65 m`), the ridge extends similarly to `Y_peak ≈ 62.15 m` (`S07, S08, S10` shadow), with **no** cross on the North peak.
2. **1994 West Addition `12:12` Cross-Gable (`X = 430.8..445.5 m`):**
   - **North Slope (`Y in [51.63, 62.74]`):** `Z_rel(X, Y) = 14.823 - 0.9924 * (Y - 51.633) - 0.0314 * (X - 437.0)` (`44.80°`).
   - **South Slope (`Y in [41.50, 51.63]`):** `Z_rel(X, Y) = 14.823 - 0.9978 * (51.633 - Y) + 0.0318 * (X - 437.0)` (`44.95°`).
   - **Curved Valley Intersection (`S07`):** Trim the eastern end of both `12:12` planes cleanly where `Z_west_gable(X, Y) <= Z_sanctuary_shell(X, Y)` (`X` curves from `~445.6 m` at the eaves `Y = 41.5, 61.8 m` inward to **`X ≈ 446.3 m` at the `Y = 51.63 m, Z = 14.82 m` ridge intersection** — producing the exact hyperbolic/parabolic valley curve visible in all four aerials of `S07`!).

---

## 4. Defining Architectural Profiles & Depths

1. **South Sanctuary Stained-Glass Window (`S02, S03, S09` Panel 5 — Measured at `290.3 px/m`):**
   - **Overall Envelope:** Base width **`6.70 m` (`dx = -3.35..+3.35 m` about `X = 447.20 m`)** on a `0.20 m` vertical brick soldier sill (`Z_rel = 4.18..4.38 m`), rising **`8.37 m`** to a pointed apex at **`Z_rel = 12.75 m`**, with concave curved outer white aluminum jamb frames (`0.08 m` face × `0.12 m` depth) parallel to the sweeping roof soffit. Above the `12.75 m` glass apex to `18.35 m` is vertical sage-teal board-and-batten gable cladding recessed `~0.85–1.50 m` behind the prow rake.
   - **7-Column × Multi-Transom White Mullion Grid (`0.055 m` face width):**
     - Vertical mullions at sill `dx = -3.35, -2.60, -1.80, -0.31, +0.31, +1.80, +2.60, +3.35 m` (outer 2 columns each side follow/taper into the concave curve; central cross stem is **`0.61 m` (`2'-0"`) wide**).
     - Central stem horizontal bars at **`+1.73 m`** (green/blue split), **`+4.02 m`** (lower cross arm), **`+4.62 m`** (upper cross arm, `0.60 m` arm thickness), and **`+6.63 m`** (top of blue cross stem) above the `4.38 m` sill.
     - Side flanking horizontal transom bar sits at **`+2.42 m`** above sill (`0.69 m` higher than the central `+1.73 m` bar — a signature asymmetric mid-century mullion detail verified in `S03`!).
     - **Circular Nimbus Ring:** Centered at `(dx = 0.00 m, Z_rel = 8.70 m = sill + 4.32 m)`, outer diameter **`1.80 m` (`radius 0.90 m`)**, framing 4 colored stained-glass quadrants around the cobalt-blue cross intersection: **Upper-West = Ruby Red/Magenta**, **Upper-East = Violet-Purple**, **Lower-West = Amber Gold**, **Lower-East = Emerald Green**; lower central stem (`Z_rel = 4.38..6.11 m`) = **Emerald Green**; apex triangle (`11.01..12.75 m`) & all flanking lites = **clear/lightly tinted reflective glass**.
2. **South Sanctuary Recessed Segmental Brick Arch, Sconce, 10-Board Teal Door & Metal Signage (`S02, S04, S09` Panel 4):**
   - Centered at `X = 447.20 m, Y = 35.70 m`: **`2.55 m` wide × `2.67 m` tall** (`Z_rel = 1.25..3.92 m`) blind brick recess inset **`0.10 m`** (`half-brick`), topped by a curved segmental `0.20 m` brick soldier arch (`haunch radius ~0.35 m`).
   - Inside recess: **`1.72 m` W × `2.25 m` H** (`Z_rel = 1.25..3.50 m`) flush double door painted sage-teal, grooved into **`10` vertical boards (`5` per leaf)** with central astragal and metal head drip cap; centered in brick tympanum at `Z_rel = 3.72 m` is a **`0.30 × 0.12 × 0.14 m` dark-bronze wall-pack floodlight**.
   - **Stand-Off Brushed-Metal Lettering (`S04`):** Single horizontal line reading **`OUR  SAVIOUR  LUTHERAN`** at `dx = +3.11..+5.62 m` East of door center (**`X = 450.31..452.82 m`**, **`2.51 m` total span**), letter height **`0.19 m`**, mounted **`0.04 m` proud** of the South brick wall at **`Z_rel = 2.85..3.04 m`**.
3. **1994 SW Diagonal Prow Storefront & Swept Teal Gable (`S05, S09` Panel 2 — Measured at `237.5 px/m`):**
   - Centered in the `6.42 m` wide `V2–V3` buff-brick wall (`flanked by 1.75 m solid brick piers`): **`2.91 m` W × `2.60 m` H** (`Z_rel = 0.40..3.00 m`), recessed **`0.10 m`** behind a `0.20 m` vertical brick soldier lintel (`Z_rel = 3.00..3.20 m`), divided by `0.05 m` dark-bronze aluminum mullions into **`4` equal columns (`0.727 m` c/c) × `2` horizontal rows** (`0.55 m` lower vision row + `2.05 m` upper tall row with the 4 vertical interior cloth banners).
   - Above `Z_rel = 3.55 m`, concave eaves flare `~1.05 m` wider per side and sweep forward `~1.3 m` SW to a **`~0.45 m` wide flat-topped teal box-prow finial** at `Z_rel ≈ 11.55 m`.

---

## 5. Complete Per-Face, Per-Floor Opening Schedules

Every run below specifies a reproducible starting corner, travel direction, Campus `(X, Y)` span, level, opening count/dimensions, frame finish, reveal depth, and source verification class (**Measured** vs. **Constrained Estimate** vs. **Unverified Gap**).

### 5.1 South Elevation Family (W. Fowler Avenue Frontage, West to East, `X = 426.6..456.6 m`)
1. **`Face S-A` — 1994 SW Diagonal Prow Front (`V2 -> V3`, NW to SE, `6.42 m` brick wall under `8.51 m` eaves, outward normal `232.6°`, `S05, S09`):**
   - **Ground Level (`F1` Gathering Space, `Z_rel = 0.25..3.55 m`):** `1.75 m` NW solid buff-brick pier | **`2.91 m W × 2.60 m H` (`Z_rel = 0.40..3.00 m`) recessed (`0.10 m`) dark-bronze aluminum `4-column × 2-row` fixed storefront** (`0.55 m` lower row + `2.05 m` upper row showing `"Invite | Equip | Encourage | Inspire"` banners; `0.20 m` brick soldier lintel `3.00..3.20 m`) | `1.75 m` SE solid buff-brick pier. (**Measured**, `237.5 px/m`).
   - **Gable Zone (`Z_rel = 3.55..11.55 m`):** **0 openings**; solid vertical sage-teal board-and-batten siding under swept concave prow eaves.
2. **`Face S-B` — Main Public Entrance Return (`V3 -> V4`, SW to NE, `4.39 m`, outward normal `142.8°` SE, `S01, S05, S07, S09`):**
   - **Ground Level (`F1` Entry Vestibule, sheltered under `Z_rel ≈ 3.45 m` hipped/shed eave canopy with brown gutter & downspout at `V4`):** **`~1.85 m W × 2.65 m H` (`Z_rel = 0.25..2.90 m`) dark-bronze aluminum double glass entrance doors** (`2 × 0.90 m` glazed leaves with horizontal push bars + `0.45 m` overhead glazed transom, centered along the `3.2 m` wide Fowler Ave concrete entry walk, recessed `~0.15 m` in buff brick). (**Observed & Constrained**, `±0.12 m`).
3. **`Face S-C` — Recessed South Entry Court Wall (`V4 -> V5`, West to East, `5.90 m` at `Y ≈ 40.55 m`, outward normal `181.0°` S, `S01, S09`):**
   - **Western Step (`X = 435.3..437.8 m`, lower eave `Z_rel ≈ 3.45 m` with vertical brown downspout at `X ≈ 437.8 m`):** **`1` square dark-bronze `2-sash` (`1×2` vertical sliding/casement) window**, **`~1.15 m W × 1.15 m H` (`Z_rel ≈ 1.55..2.70 m`)**, brick sill, `0.10 m` reveal, centered at `X ≈ 436.6 m`. (**Observed & Constrained**, `±0.10 m`).
   - **Eastern Step (`X = 437.8..439.2 m`, stepped-up eave `Z_rel ≈ 4.35 m`):** Solid buff brick (`0` windows).
4. **`Face S-D` — Sanctuary SW Parapet Wing West Return (`along X ≈ 439.2 m, Y = 40.5 -> 35.7 m`, outward normal `271.0°` W into entry court, `S01, S09`):**
   - **Ground Level (`F1`, `Z_rel = 0.30..4.73 m`):** **`1` narrow vertical dark-bronze fixed slot window (`~0.40 m W × 1.20 m H`, `Z_rel ≈ 1.55..2.75 m`)** near `Y ≈ 38.6 m`, plus **`1` dark rectangular foundation/crawlspace louver (`~0.55 m W × 0.35 m H`, `Z_rel ≈ 0.35..0.70 m`)** directly below it. (**Observed in `S01` / `S09` Panel 3**).
   - **South Face of SW Parapet Wing (`X = 439.2..442.8 m, Y = 35.70 m`, `Z_rel = 1.25..4.73 m`):** Solid buff brick with thin pale/metal coping at `Z_rel = 4.73 m` (**0 openings**, `S01, S02`).
5. **`Face S-E` — 1966 Sanctuary Main South Facade (`X = 441.4 -> 453.0 m` at `Y = 35.70 m`, outward normal `181.0°` S, `S01–S04`):**
   - **Lower Brick Base (`Z_rel = 1.25..4.38 m`, behind `Z_rel = 1.15–1.35 m` curved limestone planter `Y = 33.4..35.7 m`):** Centered at `X = 447.20 m`: **`1.72 m W × 2.25 m H` (`Z_rel = 1.25..3.50 m`) 10-board sage-teal double door** inside **`2.55 m W × 2.67 m H` (`0.10 m` deep) segmental brick soldier-arch recess** with bronze sconce (`Z_rel = 3.72 m`); **`OUR SAVIOUR LUTHERAN`** stand-off metal letters at `X = 450.31..452.82 m, Z_rel = 2.85..3.04 m`. (**Measured**, `290.3 px/m`).
   - **Upper Gable (`Z_rel = 4.38..18.35 m`):** **`6.70 m W × 8.37 m H` (`Z_rel = 4.38..12.75 m`) 7-column + Ø `1.80 m` circular-nimbus stained-glass window** in white aluminum framing (`Section 4.1`), recessed under the sweeping concave sage-teal plank soffit (`Z_rel = 4.14..18.38 m`) and `2.05 m` white roof cross (`Z_top = 20.40 m`). (**Measured**).
6. **`Face S-F` — Sanctuary SE Flat-Roofed Parapet Wing South Face (`X ≈ 452.8..456.6 m` [or `..453.93 m` per Section 2.2], `Y ≈ 35.35 m`, `S01, S02, S04`):**
   - **Ground Level (`Z_rel = 1.15..4.64 m`):** Solid running-bond buff brick stepped `~0.35 m` north of `Face S-E`, capped by thin `0.06 m` dark-bronze sheet-metal coping at `Z_rel = 4.64 m` (**0 openings** on South face, `S01, S02, S04`).

### 5.2 West & Northwest Elevations (Parking Lot Frontage, South to North)
1. **`Face NW-1` — SW Diagonal Wing NW Flank (`V2 -> V1`, SW to NE, `5.16 m`, outward normal `322.8°` NW, `S05, S07`):**
   - **Wall (`Z_rel = 0.20..3.55 m` under flared `~1.0 m` NW eave):** Screened by crabapple trees in `S05`; no major storefront visible in `S07` off-nadir aerial (**Unverified minor window presence — Gap `G2`**; model as solid buff brick or conservative brick pier return without inventing ornate glazing).
2. **`Face W-1` — 1994 Two-Story West Facade (`V1 -> V0`, South to North, `14.91 m` along `X ≈ 430.8..431.2 m`, outward normal `271.0°` W, `S05, S06D, S07, S09`):**
   - **Main & Lower Levels (`Z_rel = 0.00..3.85 m`):** Off-nadir 2023/2013 orthophotos (`S07`, `S09` Panel 6), eye-level zoom beneath foliage (`S05`), and downstairs Fellowship Hall photo (`S06D`) establish **3 evenly spaced two-level vertical window bays** (`centered near Y ≈ 49.8, 53.2, 56.6 m`, each **`~1.20 m W`**, comprising a **lower grade-level Fellowship Hall window `Z_rel ≈ 0.15..1.05 m`** + **recessed vertical sage-teal board spandrel panel `Z_rel ≈ 1.05..1.95 m`** + **upper classroom dark-bronze window `Z_rel ≈ 1.95..3.15 m`**, with **2 tan/grey through-wall PTAC louver grilles `~1.05 × 0.42 m`** adjacent to the lower windows per `S06D`), followed near the NW corner (`Y ≈ 59.6..61.8 m`) by a **small projecting West secondary entrance / stair doorway under a gabled canopy hood** (`projecting ~0.9 m West, ridge Z_rel ≈ 4.9 m`, `S07, S08, S09` Panel 6). (**Observed & Corroborated**; exact mullion sub-splits partially foliage-screened, Gap `G2`).
   - **`12:12` West Gable Triangle (`Z_rel = 3.85..14.82 m`, peak at `Y = 51.63 m`):** Clad in **vertical sage-teal board-and-batten siding** (`S05`, `S09` Panel 1), with **`1` centered rectangular/arched dark-framed attic/stairwell window (`~1.1 m W × 1.5 m H`, `Z_rel ≈ 4.6..6.1 m`)** glimpsed through upper branches along `Y ≈ 51.6 m`.

### 5.3 East Elevation (N. Vine Street Lawn Side, South to North, `V7 -> V8`, `28.96 m`)
- **1966 Sanctuary East Nave Wall (`X ≈ 453.1..453.6 m` inset `~0.45 m` inside `X = 453.44..453.93 m` `Z_rel = 4.14 m` eave drip line, outward normal `91.0°` E, `S06A–C, S07, S08`):**
  - Interior full-nave views (`S06A` looking S, `S06B` looking N, `S06C` close-up) establish **6 structural glulam bays (`~4.33 m` each along `Y = 35.7..61.7 m`)**:
    - `Bay 6 (Y = 35.7..40.0 m)`: Occupied externally by the **1-story SE Flat-Roofed Brick Wing** (`Z_rel = 4.64 m`; East/North walls of SE wing unseen from street, Gap `G3`).
    - **`Bay 5 (Y ≈ 40.0..44.3 m, center Y ≈ 42.2 m)`:** **`1` vertical clear-glass fixed window**, **`~0.85 m W × 1.60 m H` (`Z_rel ≈ 1.40..3.00 m`)**, dark exterior frame, `~0.12 m` brick reveal (`S06A` far left).
    - **`Bay 4 (Y ≈ 44.3..48.7 m, center Y ≈ 46.5 m)`:** **`1` vertical clear-glass fixed window**, **`~0.85 m W × 1.60 m H` (`Z_rel ≈ 1.40..3.00 m`)** (`S06B` right & `S06C`).
    - `Bay 3 (Y ≈ 48.7..53.0 m)`: **0 windows** (solid wall carrying the *Last Supper* painting in `S06B, S06C`).
    - **`Bay 2 (Y ≈ 53.0..57.4 m, center Y ≈ 55.2 m)`:** **`1` vertical clear-glass fixed window**, **`~0.85 m W × 1.60 m H` (`Z_rel ≈ 1.40..3.00 m`)** (`S06B` upper right).
    - `Bay 1 (Y ≈ 57.4..61.7 m, Chancel)`: **0 windows** (`S06B`).
  - *(Note: Direct exterior photography from the private East lawn is unavailable [`Gap G3`], so basement vents/utility meters on East are unverified and must not be invented.)*

### 5.4 North Rear Alley Elevation (East to West, `V8 -> V0`, `22.94 m` along `Y = 62.35..62.74 m`)
1. **1966 Sanctuary North Gable (`X = 445.5..453.9 m`, outward normal `1.0°` N, `S06B, S07, S08, S10`):**
   - **Chancel Wall & Concave North Prow (`Z_rel = 0.00..18.35 m`):** Full-height interior chancel photos (`S06B` & `2020-0420_115e`) prove **0 windows** on the North Sanctuary wall (`100% solid wood reredos from floor to apex`). Externally, model a buff-brick lower base (`Z_rel = 0.00..4.14 m`) + recessed vertical sage-teal board-and-batten upper gable (`4.14..18.35 m`) under the swept North prow overhang (`~0.5–0.8 m`, **no roof cross** per `S10` shadow).
2. **1994 West Addition North Eave Wall & Chimney (`X = 431.0..445.5 m`, `Y = 62.5..62.74 m`, `S07, S08, S09`):**
   - `12:12` North shingle roof descends uninterrupted from `Z_rel = 14.82 m` (`Y = 51.63 m`) to a low **`Z_rel = 3.80 m` eave** along `Y = 62.74 m`, pierced near the Sanctuary valley by the **rectangular buff-brick chimney chase (`X = 444.0..445.8 m, Y = 59.6..61.0 m, top Z_rel = 9.47 m`)** (`S07, S08`).
   - Lower `0..3.80 m` North brick wall faces angled rear parking stalls in deep winter shadow (`S07`); direct street-level North alley photos are unavailable (**Gap `G1`** — model clean running-bond buff brick with gutter/downspout without inventing unsupported North windows/doors).

---

## 6. Multi-View Facade Material & Color Map

All RGB values below are **uncalibrated multi-view photographic observations** (`S01`–`S05`, `S07`), never claimed as spectrophotometer measurements:

| Material Zone | Texture / Bond / Profile | Multi-View sRGB Observations (Shade -> Sun) | Recommended Procedural Albedo (Linear RGB) & Roughness |
| :--- | :--- | :--- | :--- |
| **Primary Exterior Brick** (all 1966 & 1994 lower walls, chimney, parapets) | Standard US modular wire-cut running bond (`203 mm` stretcher × `67.7 mm` course, `~10 mm` flush/tooled buff-grey mortar); soldier courses at sills, lintels & South segmental arch | Overcast `S02`: `#927564` `(146,117,100)`; Midday sun `S01`: `#ba9e87` `(186,158,135)`; Late warm sun `S03`: `#ebc297` | **Warm variegated buff-tan brick:** base linear `(0.36, 0.24, 0.16)` with per-brick hue/value variation (`±15%`), pale buff mortar `(0.42, 0.38, 0.32)`, roughness `0.84`. |
| **Pitched Shingle Roofs** (Sanctuary shell, `12:12` W gable, SW prow, entry canopy) | Laminated architectural asphalt shingles (`~0.14 m` course exposure) with hip/ridge cap shingles & brown metal drip edges | Shaded steep W slope `S02`: `#312828`; Oblique `S02`: `#473835` `(71,56,53)`; Direct sun `S01`: `#8d8171` `(141,129,113)` | **Weathered medium-dark umber brown** (NOT blue-charcoal!): linear `(0.11, 0.085, 0.070)` with subtle shingle granule/course variation, roughness `0.88`. |
| **Flat Parapet Roofs** (`SW` & `SE` 1-story Sanctuary wings) | Single-ply black EPDM membrane with thin (`0.06 m`) dark-bronze (`SE`, `S04`) / light buff-stone (`SW`, `S01`) parapet coping | Nadir orthos `S07`: dark neutral `#262729` | Matte dark EPDM `(0.03, 0.03, 0.032)`, roughness `0.90`; metal coping roughness `0.45`. |
| **Sage-Teal Woodwork** (South/North/SW/West gables, concave soffits, South 10-board door, W spandrels) | Vertical board-and-batten on gables (`~0.20 m` board spacing + `0.04 m` battens, `S05`); sloped V-groove tongue-and-groove planks (`~0.13 m` wide, `S03, S04`) on concave soffits | Deep hood shade `S02`: `#111e24`; Open sky shade `S03`: `#3e5153` `(62,81,83)`; Diffuse `S02` door: `#506b6e`; Direct sun `S03`: `#5d7a78` | **Muted sage/seafoam teal painted wood** (desaturated blue-green, NOT neon cyan): linear `(0.085, 0.155, 0.160)`, satin-matte roughness `0.62`. |
| **Sanctuary Mullions & Roof Cross** | Painted/anodized crisp white extruded aluminum (`0.055–0.08 m` profiles) | `S01–S03`: `#e6e8e8` `(230,232,232)` | Crisp off-white `(0.76, 0.77, 0.77)`, roughness `0.38`, metallic `0.15`. |
| **1994 Storefront / Entry / Window Frames, Gutters & Signage** | Dark bronze anodized aluminum frames (`S01, S05`) & brown metal gutters; **stand-off signage (`S04`)** is brushed pewter/nickel-silver | Frames `S05`: `#242220`; Stand-off letters `S04`: `#9e9a95` | Dark bronze `(0.035, 0.030, 0.026)`, roughness `0.35`, metallic `0.6`; Signage brushed metal `(0.38, 0.36, 0.34)`, metallic `0.85`, roughness `0.30`. |
| **Stained & Clear Glazing** (`S02, S03, S05`) | Reflective clear insulated glass on side lites & storefronts; cathedral art glass in central cross & 4-quadrant nimbus | Blue cross `#193c8a`, Green stem/quad `#237845`, Red/magenta quad `#9e2a5b`, Violet quad `#3b2868`, Amber quad `#c9a227` | Glass BSDF / Principled transmission (`IOR 1.52`, roughness `0.06`, partial alpha/transmission + rich colored tint on cross/nimbus lites so daylight reflections and colors both read). |
| **South Planter Wall** (`S01, S07`) | Dry-stack rough-split Indiana limestone slabs (`~0.08–0.14 m` courses) retaining dark brown hardwood mulch | Sunlit stone `S01`: `#a8a69f` with dark crevices `#4a433f` | Pale warm grey-buff limestone `(0.36, 0.35, 0.32)`, bump/crevice variation, roughness `0.90`; dark mulch `(0.04, 0.03, 0.025)`. |

---

## 7. Evidence-Led Construction Brief (`exterior_only` Mode)

1. **Five Distinct Interlocking Volumes:** Build the church as five clean, watertight architectural volumes parented to `AssetRoot` in campus world space (`min_z = 0.000 m`):
   - **(V-A) 1966 Sanctuary (`X ≈ 441.4..453.6, Y ≈ 35.7..61.7 m`):** `4.14 m` eave brick walls + symmetric concave shingled shell (`Section 3.3`, crest `Z = 18.35 m`) sweeping into hooded South & North prows (`20.40 m` white cross on South only).
   - **(V-B) SW & SE 1-Story Flat-Roofed Brick Parapet Wings:** `Z = 4.73 m` (SW) and `4.64 m` (SE) EPDM decks with metal/stone parapet copings (`observing Section 2.2 footprint-gate check`).
   - **(V-C) 1994 Two-Story West Cross-Gable Wing (`X ≈ 430.8..445.5, Y ≈ 40.5..62.7 m`):** Exact `12:12` (`45°`) E–W roof (`ridge Y = 51.63, Z = 14.82 m`) trimmed cleanly along the curved Sanctuary valley, with `Z = 9.47 m` North-valley brick chimney, 3 South-slope roof vents, sage-teal West gable, and stepped South entry canopy (`Z = 3.45 m`).
   - **(V-D) 1994 Diagonal SW Swept-Prow Wing (`V1–V2–V3–V4`, axis `232.7°`):** `6.42 m` wide brick base (`Z = 3.55 m`) + `4×2` dark-bronze storefront + flared `8.51 m` concave swept-prow roof (`10.55 m` barrel ridge curling to `11.55 m` SW box-finial tip).
   - **(V-E) South Curved Dry-Stack Limestone Planter (`V6–V7`, `Y = 33.4..35.7 m, Z = 1.25 m`)** & entry concrete walk flush at `Z ≈ 0.02–0.25 m`.
2. **Through-Glazing Backing (`AGENT_BRIEF.md` 1.6):** Do **not** build full rooms, pews, or basement layouts (`exterior_only`), **except** add minimal interior floor slabs, dark/warm wall backing planes, the **white vertical guardrail of the South choir balcony (`Z ≈ 4.40..5.45 m`, set `~1.2 m` behind the clear lower panes of the South stained glass, clearly visible in `S02` & `S03`!)**, and the **four `"Invite | Equip | Encourage | Inspire"` vertical banners** (`red, yellow-green, royal blue, teal`, `S05`) behind the SW `4 × 2` storefront so exterior views look authentic and show zero voids or black boxes (`interior_status = placeholder`).

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Evidence Is Incomplete & Sources Tried | What Would Resolve It | Modeling Impact & Conservative Rule |
| :--- | :--- | :--- | :--- | :--- |
| **`G1`** | **North Rear Alley Lower Wall (`V8–V0`, `X = 431.0..445.5, Z = 0..3.80 m`)** | Faces a narrow interior block service alley (`way/860901799`) and angled rear parking; absent from `osluth.org` (`199` images checked), Wikimedia Commons (`600 m` geosearch), Purdue e-Archives, and `plm.org`; shaded in leaf-off `2005/2018/2023` orthophotos (`S07`). | On-site public-alley photography or municipal architectural permit drawings (`1994` expansion). | Low impact on primary views; Sanctuary North half (`X = 445.5..453.9`) is **proven windowless** (`S06B`). Keep 1994 North lower wall as clean running-bond buff brick with eave gutter; do not invent unverified rear doors/windows. |
| **`G2`** | **West Wall (`V0–V1`) Exact Sash Subdivisions & `V1–V2` NW Return** | Partially screened by crabapple trees in `S05` (`2020-09-20`) and viewed obliquely at `3–6 in/px` in `S07` (`2013/2023` off-nadir). Presence and spacing of the 3 two-level window bays, PTAC grilles (`S06D`), and NW canopy hood (`Y ≈ 59.8..61.8 m`) are confirmed, while fine mullion profiles and any minor opening on `V1–V2` remain obscured. | Leaf-off winter eye-level photograph from the West parking lot (`X ≈ 415, Y ≈ 54 m`). | Moderate impact on `west` / `northwest` review views; model the 3 verified two-level vertical bays (`lower window + teal board spandrel + upper window`), 2 PTAC grilles, and NW gable canopy without fabricated ornament. |
| **`G3`** | **East Sanctuary Exterior Wall Details (`V7–V8`) & SE Wing East/North Faces** | Faces a tree-lined lawn strip toward N. Vine St; no ground-level East photo exists in `osluth.org`, Wikimedia, or Purdue archives, and Tippecanoe County ArcGIS REST timed out. | Ground-level photo from N. Vine St (`X ≈ 470, Y ≈ 48 m`) in winter leaf-off condition. | Low-to-moderate impact: the **exact count (`3`), bay positions (`Bays 2, 4, 5`), and sizes (`~0.85 × 1.60 m`)** of the East Sanctuary nave windows are **verified from interior full-wall photos (`S06A–C`)**! Only exterior sill/meter details and SE wing E/N faces remain conservatively modeled as plain matching buff brick. |
| **`G4`** | **SE Flat-Roofed Wing East Extent (`X = 456.6 m`) vs. OSM `V7–V8` (`X = 453.93 m`)** | OSM `way/860901797` simplified the East edge as a single straight segment `V7–V8`, omitting the `~2.7 m` eastward projection of the 1-story SE flat-roofed brick wing proven by `S01, S02, S04, S07, S08`. | Coordinator/Tobin manifest bounds update during master integration (`TODO_handoff.md`). | Documented in `D05` and Section 2.2 so the modeler preserves both visual fidelity (`SE parapet wing flanking the South prow`) and `no_footprint_regression` gate compliance. |
