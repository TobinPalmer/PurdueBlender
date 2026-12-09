# Agricultural and Biological Engineering (`agricultural_and_biological_engineering_abe`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 80 · **Stable ID:** `agricultural_and_biological_engineering_abe` · **Asset owner:** Rossen
- **Mode:** `exterior_and_interior` (`AGENT.md` 10/10 exterior + interior target; second-pass interior extension added 2026-12-09)
- **Official Purdue GIS identity:** `BuildingShapesZip4` Feature `FID = 406` (`BuildingShapes_view` `FID = 8`), code **`ABE`**, building number **`1004`** (`4000-WADM-1004`), **Agricultural and Biological Engineering**, **225 S. University Street**, West Lafayette, IN 47907-2093.
- **Dossier date:** 2026-12-08 · **Status:** Construction-ready second-pass exterior dossier (all measured CAD/GIS/LiDAR/shift-lens values separated from constrained estimates on street-occluded sub-zones in Section 8).
- **Companion files:** [interior_layout.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/interior_layout.md), [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/coverage_matrix.md), [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/viewpoint_log.json) (`V01`–`V13`), [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/discrepancy_checklist.md), [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/research_report.md), and [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/agricultural_and_biological_engineering_abe/second_pass/reference_index.json) (`S01`–`S25`).

---

## 1. Identity, Three-Phase Construction Chronology, and Site Frame

### 1.1 Construction & Renewal Chronology
1. **1928 Original Construction (`S13: pbuildings/117`, `S11`):** Built in **1928** (`~11,000 NSF`, concrete frame with red-brown brick veneer, Indiana limestone base and classical trim, and red clay barrel-tile hipped roof) as the **Agricultural Engineering Building** (informally labeled *Farm Mechanics Building* in early archival prints). `pbuildings/117` proves the 1928 3-story headhouse occupied only the **eastern ~30 m** of the present North Wing (`Groups N1–N3` on `E02`: `3-window E group` + `limestone portal` + `3-window W group`, and `2-1-2` windows on East end `E03`), backed by a 1-story pitched-roof machinery bay extending south.
2. **1940 Westward & South High-Bay Expansion (`S10, S11, S12, S13: pbuildings/116`):** Expanded in **1940** (`~30,000 NSF` added), doubling the 3-story North Wing westward to its full **`61.056 m` (`200'-4"`)** length (`Edge E02`) with **complete bilateral symmetry**: a central 2-story Indiana limestone-framed `3 + 3` bay pavilion inscribed **`AGRICULTURAL   ENGINEERING`** across the F2–F3 stone frieze (`S10, S13`), a **second matching limestone entrance portal** on the West half (`Group N7` at `X ≈ -16.9 m`, `S10`), and an enlarged 1-story south high-bay wing (`Z = 5.47–7.99 m` in 2018 LiDAR `S02`). Renamed **Agricultural and Biological Engineering (`ABE`)** in 1993.
3. **2018–2021 Addition & Historic Renovation (`S01, S03–S10`):** Designed by **Flad Architects** (design architect, laboratory programming/planning, interior design) in collaboration with **MSKTD & Associates** (architect of record, MEP engineering) and built by **Pepper Construction** (`$63.8M`, LEED v4 Silver, opened **Spring 2021**, dedicated **September 2021**; **`162,000 GSF` total**):
   - **Retained & Renovated 1928+1940 North Wing (`~37,000 GSF`, `E01–E03`):** Retained its 3-story brick/limestone exterior shell, carved frieze, twin North portals, red clay barrel-tile hipped roof, raised south attic monitor, and 5 south roof dormers (`S12`), fitted with new **white-framed `1-over-1` insulated sash** (`S03, S10`).
   - **Demolished 1940 South High-Bay & Built 4-Story + Basement South Addition (`~125,000 GSF`, `E04–E75`):** Replaced the 1-story south hall (`S12`) with a **4-story above-grade + basement research/teaching facility** (`3` tall brick/curtain-wall stories to `Z = 17.83 m` parapet + **recessed 4th-floor glazed clerestory** under a cantilevered `Z = 20.00 m` overhang and **`~27°` red clay tile hipped roof collar** rising to `Z ≈ 23.15 m` around a central mechanical roof well), joined to the 1928 wing via a **1-story double-height Glazed Parker Grand Lobby / Mezzanine Connector** (`Z = 6.0–6.25 m`, `E04–E10` & `E75`).
   - **Critical Caution on `audit/abe/evidence/ABE_Final_Planning_Doc.pdf`:** That 2014 S/L/A/M Collaborative programming study predates the actual Flad/MSKTD design; **do NOT model its conceptual renderings** (`pp. 12–13, 36–37`), and note that its decorative background stationery (`pp. 3, 5, 15, 25`) is a 1908 blueprint of `AGAD` (*Agricultural Experiment Station*), **not** `ABE`! Only its pre-renovation site photos (`p. 21`, indexed as `S11`) depict real `ABE` fabric.

### 1.2 Campus Coordinate Frame, Orientation, and Neighboring Assets
- **Local coordinate system (measured, `S01`):** Metres, `+X` East, `+Y` North, `+Z` Up above local perimeter ground median (`188.912 m` NAVD88); `placement_origin_xy_m = [-246.71846085020562, -632.8773862787382]` (`WGS84 40.421700°N, 86.916609°W`).
- **Principal building rotation:** Exactly **`1.80°` clockwise** from cardinal (`North wall E02 outward normal = (+0.0315, +0.9995)`, azimuth `1.80°`; `East wall E11–E23 outward normal = (+0.9995, -0.0315)`, azimuth `91.80°`).
- **Surrounding context (separate assets — do NOT merge into `ABE`):**
  - **East (`X ≈ +33..+58 m`):** **S. University Street** (primary campus frontage), facing **Philip E. Nelson Hall of Food Science (`NLSN`)** across the street.
  - **South (`Y < -28 m`):** Service/pedestrian drive and crosswalks facing **Lyles-Porter Hall (`lyles_porter_hall`, `LYLE`, 85 m S)**. *(Note: the brick campus monument sign at the SW lawn corner in `S06` is outside `FID 406`.)*
  - **West (`X < -36 m`):** Concrete high-bay tractor apron and service lot facing **Purdue Drug Discovery (`DRUG`, 79.5 m W)**. Note the small fenced utility/chiller pad at `X = -53..-39, Y = +13..+24 m` (`S01`) is **outside** `FID 406` — exclude from asset (`no_footprint_regression` gate).
  - **North (`Y > +27 m`):** Landscaped lawn, twin entry walks, and drive facing **Hansen Life Sciences (`hansen_life_sciences`, `HANS`, 75 m NW)** and **Biochemistry (`biochemistry_building`, `BCHM`, 124 m N)**.

---

## 2. Exact 76-Vertex GIS Perimeter & CAD Module Breakdown (`FID 406`)

Purdue GIS `FID 406` (`S01`, **76 unique clockwise vertices**, local area **`3,277.10 m²`**, local bounds `X = [-36.0029, +33.0346] m` [`69.038 m`] × `Y = [-27.5969, +27.2042] m` [`54.801 m`]) was digitized directly from Flad/MSKTD's CAD exterior wall plan and encodes exact Imperial structural modules (`15'-0" = 4.572 m` glazing bays, `6'-0" = 1.829 m` intermediate brick piers, `7'-4" = 2.235 m` end piers, `2'-0" = 0.609 m` East pier steps, and `1'-4" = 0.406 m` South pier steps). **All 76 vertices must be preserved without simplification.**

| Edge(s) | Architectural Zone / Facade | Start `(X, Y)` -> End `(X, Y)` (m) | Span / Pattern (m) | Massing & Structural Role |
| :--- | :--- | :--- | :--- | :--- |
| **`E01`** | **1928+1940 North Wing — West End** | `(-28.428, +13.608) -> (-27.989, +27.204)` | **`13.604 m`** (`44'-8"`) | 3-story historic brick/limestone wall; `29.0°` W hip eave at `Z = 12.43 m` |
| **`E02`** | **1928+1940 North Wing — North Front** | `(-27.989, +27.204) -> (+33.035, +25.233)` | **`61.056 m`** (`200'-4"`) | Symmetrical 8-group (`3-P-3-[3+3]-3-P-3`) 3-story Classical Revival facade |
| **`E03`** | **1928 North Wing — East End** | `(+33.035, +25.233) -> (+32.598, +11.706)` | **`13.534 m`** (`44'-5"`) | 3-story historic East front (`2-1-2` bays); `23.5°` E hip eave at `Z = 12.43 m` |
| **`E04–E08`** | **East Glazed Main Lobby / Entry Hyphen** | `(+32.598, +11.706) .. (+31.228, +9.406)` | Recessed `X ≈ +30.0..+31.3` | **1-story (`Z = 5.95 m`)** glazed vestibule + `Z = 4.39 m` signed canopy |
| **`E09–E10`** | **2021 Addition — NE Lobby / Return** | `(+31.228, +9.406) -> (+31.026, +2.907) -> (+32.878, +2.849)` | `6.502 m` E-face + `1.853 m` N-step | `E09` carries southern glazed lobby bays (`F1`) + recessed 3-story brick/glass above; `E10` steps out `1.853 m` to East main brick pier |
| **`E11–E23`** | **2021 Addition — East Facade (S. Univ. St.)** | `(+32.878, +2.849) .. (+32.197, -18.985)` | **`21.844 m`** (`71'-8"`) total | **`4` brick piers** (`2.235, 1.829, 1.829, 2.235 m`) projecting **`0.609 m` (`2'-0"`)** proud of **`3 × 4.572 m` (`15'-0"`)** curtain-wall bays (`E13, E17, E21`) |
| **`E24–E34`** | **2021 Addition — SE Stepped Corner Portals** | `(+32.197, -18.985) .. (+19.985, -25.363)` | `12.22 m` X × `6.41 m` Y | **3-story (`Z = 17.83 m` flat TPO terrace)** L-stepped corner: brick wall `E24` (`4.62 m` w/ signage), E-facing `4.572 m` portal `E27` (`0.343 m` recess), corner pier `E29–E30` (`1.12×1.12 m`), S-facing `4.569 m` portal `E32` (`0.343 m` recess) |
| **`E35–E61`** | **2021 Addition — Main South Facade** | `(+19.985, -25.363) .. (-21.016, -24.082)` | **`41.025 m`** (`134'-7"`) W | `2.235 m` end steps (`E35, E61`) + **`7` brick piers** (`2.234, 5×1.828, 2.234 m`) projecting **`0.406 m` (`1'-4"`)** proud of **`6 × 4.569 m` (`15'-0"`)** bays (`E38, E42, E46, E50, E54, E58`) |
| **`E62–E71`** | **2021 Addition — SW Stepped Corner Portals** | `(-21.016, -24.082) .. (-28.188, -17.098)` | `7.18 m` X × `7.00 m` Y | **Exact mirror of SE (`E25–E34`):** **3-story (`Z = 17.83 m` flat TPO terrace)** with S-facing `4.569 m` portal `E64` + W-facing `4.572 m` portal `E69` (`0.343 m` recesses) |
| **`E72–E74`** | **2021 Addition — West High-Bay Projection** | `(-28.188, -17.098) .. (-27.507, +4.736)` | **`7.818 m`** deep × **`21.844 m`** N–S | `E72` (`7.818 m` S return), `E73` (`21.844 m` W front: `2.235 | 4.572 | 1.829 | 4.572 | 1.829 | 4.572 | 2.235 m`, flush piers), `E74` (`7.818 m` N return) |
| **`E75, E00`**| **West 1-Story Connector Wall** | `(-27.507, +4.736) -> (-27.232, +13.570) -> (-28.428, +13.608)` | `8.839 m` N–S + `1.197 m` step | **1-story (`Z = 6.25 m` parapet)** red-brick West closure wall of courtyard/connector (`S09`), stepping `1.197 m` W at `E00` to meet 1928 SW corner |

---

## 3. Reconciled Vertical Datums, Roof Geometry & Mechanical Constraints

Cross-calibrating Indiana 3DEP QL2 LiDAR (`S02`, `59,639` returns), Purdue GIS `FID 406` (`S01`), and two zero-tilt Brad Feinknopf shift-lens architectural photographs (`S09` at `49.121 px/m`; `S03` at `26.190 px/m`, **`RMSE = 1.00 px = ±0.038 m`**) resolves every vertical level of both buildings:

### 3.1 Master Vertical Datum Table (`Z` above Local Ground Median `188.912 m` NAVD88)
- **Site Flatness & `SP_Ground` Hard Constraint:** Perimeter Class-2 LiDAR ground (`S02`) is nearly flat within **`±0.15 m`** (`North +0.05 m`, `East -0.15 m`, `South -0.05 m`, `West +0.05 m`). Because `sp_render.py` places `SP_Ground` at the asset's `min_z`, **keep `min_z = 0.00 m` strictly** (do not model basement walls below `Z = 0.00 m`).

| Wing / Zone | Feature / Architectural Datum | `Z` (m) | Imperial / GIS Match | Source & Calibration Basis |
| :--- | :--- | ---: | :--- | :--- |
| **Both Wings** | **Exterior Ground / Threshold Datum (`Z = 0`)** | **`0.00 m`** | `619.79 ftUS` (`GIS 619.2`) | **Measured (`S02` LiDAR):** Class-2 ground median (`n = 10,748`). |
| **1928+1940 North Wing** | Limestone water-table top / `F1` window sill | **`1.17 m` / `1.29 m`** | `3'-10"` / `4'-3"` (`GIS F01=0`) | **Measured (`S03` at `34.92 px/m`, `±0.05 m`):** Smooth ashlar base + beveled cap. |
| **1928+1940 North Wing** | `F1` window head (springline) / Blind arch crown | **`3.01 m` / `4.01 m`** | `9'-10"` / `13'-2"` | **Measured (`S03`):** Recessed semicircular limestone tympanum (`3.01..4.01 m`). |
| **1928+1940 North Wing** | `F2` interior slab (`GIS F02`) / Stone sill band | **`3.96 m` / `4.73 m`** | `GIS F02 = 13.0 ft` / `15'-6"` | **Measured (`S01` GIS + `S03`):** Continuous limestone belt `4.52..4.73 m`. |
| **1928+1940 North Wing** | `F2` window head & stone lintel top | **`7.02 m`** | `23'-0"` | **Measured (`S03`, `±0.05 m`):** Clear `F2` sash height `2.29 m`. |
| **1928+1940 North Wing** | `F3` interior slab (`GIS F03`) / Carved frieze band | **`7.32 m` / `7.68..8.02 m`** | `GIS F03 = 24.0 ft` | **Measured (`S01` GIS + `S03, S10`):** Stone frieze (`7.68..8.02 m`) carries `AGRICULTURAL ENGINEERING` on `E02` (`7.02..7.68 m` frieze panel). |
| **1928+1940 North Wing** | `F3` window sill / `F3` window head | **`8.02 m` / `9.88 m`** | `26'-4"` / `32'-5"` | **Measured (`S03`, `±0.05 m`):** Clear `F3` sash height `1.86 m`; stone diamonds centered at `Z = 8.95 m`. |
| **1928+1940 North Wing** | Classical entablature soffit / Gutter eave top | **`11.40 m` / `12.43 m`** | `37'-5"` / `40'-9"` | **Measured (`S02` LiDAR `12.20–12.43 m` + `S03`):** Deep dark-bronze/brown overhang + cornice. |
| **1928+1940 North Wing** | **Main Hipped Tile Ridge** / **South Monitor Peak** | **`16.47 m` / `17.06 m`** | `54.03 ft` / `55.98 ft` | **Measured (`S02` LiDAR `3,789` pts):** Ridge along `Y = +19.51 m`, `X = -21.0..+23.5 m` (`N pitch 29.71°`, `S pitch 27.61°`, `W hip 28.98°`, `E hip 23.51°`); south monitor (`X = -7.5..+11.5 m`) rises to `16.74–17.06 m`. |
| **Glazed Connector** | East Main Entry Canopy (`E04–E09`) | **`4.20..4.45 m`** | `14'-5"` | **Measured (`S03, S05`, `±0.05 m`):** White `0.28 m` stand-off letters sit on top front edge (`4.45..4.73 m`). |
| **Glazed Connector** | Connector Flat Roof / West Brick Coping (`E75`) | **`5.95..6.25 m`** | `19'-6"..20'-6"` | **Measured (`S03` East lobby `5.95 m`; `S09` West brick wall `E75` silver coping `6.07..6.25 m`).** |
| **2021 South Addition** | **Indiana Limestone Base Plinth Top** | **`1.22 m`** | **`4'-0"`** (`1.40 m` bollards) | **Measured (`S09` `49.12 px/m` & `S03` `26.19 px/m`):** Continuous around all 2021 brick piers. |
| **2021 South Addition** | SE / SW Stepped Corner Entry Canopies (`E27,E32,E64,E69`) | **`3.46..3.62 m`** | `11'-4"..11'-10"` | **Measured (`S09` `3.46 m`, `S06, S07, S08`):** Cantilevered silver canopies above double doors (`0..2.45 m` door + transom to `3.46 m`). |
| **2021 South Addition** | **`F1` Storefront Head / High-Bay Overhead Door Head** | **`5.31..5.34 m`** | **`17'-6"`** | **Measured (`S09` `5.313 m`, `S03` `5.343 m`):** Steel lintel `5.31..5.50 m` + brick soldier course `5.50..5.84 m` (`0.34 m` H). |
| **2021 South Addition** | `F2` Structural Slab / Metal Sill Band / **`F2` Glass Sill** | **`6.40 m` / `6.82 m` / `7.43 m`** | `21'-0"` / `22'-4"` / `24'-4"` | **Measured (`S09, S03`, `±0.04 m`):** `0.61 m` tall anodized aluminum sill apron (`6.82..7.43 m`). |
| **2021 South Addition** | **`F2` Transom Bar** / **`F2` Glass Head** | **`10.61 m` / `11.55 m`** | `34'-10"` / `37'-11"` | **Measured (`S09` `11.563 m`, `S03` `11.529 m`):** Tall `4.12 m` (`13'-6"`) clear `F2` glazing. |
| **2021 South Addition** | `F3` Structural Slab + Metal Spandrel Band | **`11.55..12.35 m`** | `37'-11"..40'-6"` | **Measured (`S09, S03`):** `0.80 m` (`2'-7.5"`) silver aluminum spandrel hiding `F3` slab. |
| **2021 South Addition** | **`F3` Glass Sill / Transom / `F3` Glass Head** | **`12.35 / 15.42 / 16.35 m`** | `40'-6"` / `50'-7"` / `53'-8"` | **Measured (`S03, S08`):** `4.00 m` clear `F3` glazing + `0.64 m` top metal header (`16.35..16.99 m`). |
| **2021 South Addition** | **Main 3-Story Brick Parapet Coping & SE/SW Terraces** | **`17.83 m`** | **`58'-6"`** (`GIS Extrution=58`) | **Measured (`S03` `17.829 m`, `RMSE 1.00 px`):** Precast/metal parapet cap; flat white-TPO roof deck over SE (`E24–E34`) and SW (`E62–E71`) corners sits at `Z ≈ 17.4–17.8 m`. |
| **2021 South Addition** | **`F4` Setback Clerestory Glazing** (`inset 1.83 m`) | **`17.83..19.65 m`** | `58'-6"..64'-6"` (`GIS R=60.9`) | **Measured (`S01` `1.83 m` setback + `S03, S06, S08`):** Floor slab at `Z ≈ 16.95 m`; visible glass rises `1.82 m` above brick parapet to sloped soffit. |
| **2021 South Addition** | **Cantilevered Clerestory Roof Fascia / Gutter** | **`20.00 m`** | **`65'-7"`** | **Measured (`S03` `19.97 m`, `S08`):** Overhangs `~1.83 m` outward (aligning with main brick face below) on paired angled steel V-struts springing from `Z = 17.83 m` parapet piers. |
| **2021 South Addition** | **Red-Tile Hipped Collar Ridge** & **Mech Well** | **`23.15 m`** (`well ~19.5 m`) | `75'-11"` (`~27°` pitch) | **Measured (`S01` `6.2 m` collar width + `S08` pixel rise `+3.15 m`):** `~27°` hipped tile collar wraps a sunken white-TPO mechanical well (`X = -28..+24, Y = -18..+1 m`) containing **2 parallel louvered AHU penthouses (`top Z ≈ 22.8 m`)** and **4 white lab exhaust stacks (`top Z ≈ 24.5 m`)** (`S01, S08, S10`). |

---

## 4. Defining Facade Modules, Profiles, and Depths

### 4.1 2020–2021 South Addition Curtain-Wall, Oriel & Door Families
1. **`CW_2STORY_FLUSH` (East `E13,E17,E21`, NE `E09`, SE/SW `F2–F3`, West `E73`, North Courtyard):**
   - **Width:** **`4.572 m` (`15'-0"`)** exact masonry opening, recessed **`0.609 m` (`2'-0"`)** behind projecting brick piers on East (`E11–E23`), **`0.343 m`** on SE/SW corners, and **`0.08–0.12 m`** shallow reveal on flush West (`E73`) and North courtyard walls (`S01, S03, S05, S09`).
   - **Vertical composition (`Z = 6.82..17.00 m`, `10.18 m` total frame):** Silver-champagne anodized aluminum perimeter frame (`0.15 m` jambs), `0.61 m` bottom metal panel (`6.82..7.43 m`), `F2` glazing (`7.43..11.55 m` with transom bar at `10.61 m`), `0.80 m` spandrel panel (`11.55..12.35 m`), `F3` glazing (`12.35..16.35 m` with transom bar at `15.42 m`), and `0.64 m` top metal header (`16.35..17.00 m`).
   - **Horizontal mullion rhythm (`S03, S05, S09`):** Divided into **3 main structural columns** (`~1.52 m` each), where the **center column** is subdivided by a slender vertical mullion into **2 narrower lites** (`1 wide [~1.45 m] | 2 narrow [2 × ~0.72 m] | 1 wide [~1.45 m]` = **4 vertical glass panes per row**! Verified directly on `S03, S05, S09`!).
2. **`ORIEL_2STORY_SOUTH` (All 6 Main South Bays `E38, E42, E46, E50, E54, E58`):**
   - **Width & Projection (`S06, S07, S08`):** **`4.569 m` (`15'-0"`)** wide × **`10.18 m` tall (`Z = 6.82..17.00 m`)**, **cantilevering outward `~0.65 m`** from the recessed `F1` wall plane (extending **`~0.24 m` proud** of the `0.406 m` projecting South brick piers!), with a flat metallic underside soffit at `Z = 6.82 m` and **`0.65 m` deep glazed side return lites** on both East and West flanks (`S06, S07`)! Front face uses the same **`1 wide | 2 narrow | 1 wide` (`4-pane`)** mullion subdivision and `0.80 m` spandrel band as `CW_2STORY_FLUSH`.
3. **`STOREFRONT_F1` (East `E13,E17,E21` & South `E38..E58` Ground Floor):**
   - **`4.572 m` W × `5.34 m` H (`Z = 0.00..5.34 m`)**, recessed full pier depth (`0.609 m` on East, `0.406 m` on South), dark charcoal/anodized mullions in **`2` wide columns × `2` rows** (transom bar at `Z ≈ 3.85 m`), topped by a **`0.34 m` brick soldier course (`Z = 5.50..5.84 m`)**.
4. **`OVERHEAD_DOOR_HIGHBAY` (West `E73`, 3 Bays):**
   - **`4.572 m` W × `5.313 m` H (`Z = 0.00..5.313 m`)**, recessed `~0.20 m` behind flush brick face: clear/champagne anodized aluminum sectional overhead door in **`4` equal columns × `8` glazed rows** (`32` rectangular vision panels per door, `S09`), steel lintel (`5.31..5.50 m`) + brick soldier course (`5.50..5.84 m`), protected by **paired yellow steel bollards (`Ø 0.18 m × 1.40 m` H)** flanking each jamb (`6` bollards total).
5. **`PORTAL_CORNER_CANOPY` (SE `E27, E32` & SW `E64, E69`):**
   - **`4.57 m` W × `5.34 m` H** ground-floor storefront (`double glass doors` centered between sidelights + tall transom glazing above `Z = 2.40 m`), crossed at **`Z = 3.46..3.62 m`** by a **cantilevered silver-aluminum flat canopy (`~4.8 m` W × `1.8 m` projection × `0.18 m` fascia)** suspended by **2 diagonal steel tie-rods** anchored to the brick jambs (`S06, S07, S08, S09`).

### 4.2 1928+1940 Historic North Wing Classical Vocabulary (`S03, S10, S11, S13`)
- **`WIN_1928_F1_ARCH`:** Single window **`~1.22 m` W**, square white `1-over-1` sash (`Z = 1.29..3.01 m`) recessed `0.15 m`, topped by a **semicircular Indiana limestone arch surround + recessed smooth stone tympanum (`Z = 3.01..4.01 m`, keystone cap)**. On grouped bays (`2` or `3` windows), adjacent limestone arches spring from shared `0.38 m` brick/stone piers (`S03, S11`).
- **`WIN_1928_F2` & `WIN_1928_F3`:** White `1-over-1` sash (`~1.22 m` W; `F2` `Z = 4.73..7.02 m` framed in moulded limestone lug-architrave surrounds on East/Portal bays or continuous stone lintel/sill bands; `F3` `Z = 8.02..9.88 m` directly beneath the `11.40 m` entablature). Brick piers between `F3` window groups carry **inset vertical cream limestone diamonds (`~0.35 m` W × `0.65 m` H)** and rectangular coffered brick/stone frieze vents at `10.3..10.9 m` (`S03, S10`).
- **`PORTAL_1928_NORTH` (`Groups N2 & N7` on `E02`):** Full-height classical composition: **`~3.4 m` W × `4.4 m` H** projecting Indiana limestone door surround (pilasters, moulded entablature/cornice hood at `Z ≈ 4.4 m`, recessed double glass/metal doors + transom), `1` wide stone-architrave window on `F2`, and `2` windows on `F3` (`S03, S10, S11, S13`).


---

## 5. Complete Per-Face, Per-Floor Opening Schedules

Every schedule below specifies its exact starting corner, travel direction, local `(X, Y)` coordinate span, bay rhythm, and verification class (**Measured** vs. **Constrained / Estimated**).

### 5.1 1928+1940 North Wing — North Facade (`Edge E02`, East to West, `61.056 m`)
- **Span:** NE Corner `(+33.035, +25.233)` -> NW Corner `(-27.989, +27.204)` (`61.056 m` W, outward normal az `1.80°`).
- **Verification (`S03, S10, S11, S13`, Measured):** **100% bilaterally symmetrical 8-group Classical Revival composition** around centerline `X ≈ +2.52 m` (`Groups N1..N8`, East to West):
  1. **`Group N1` (East End Triple Bay, `s = 1.6..6.8 m` from NE corner, `X ≈ +31.4..+26.2 m`):** `F1`: `3 × WIN_1928_F1_ARCH`; `F2`: `3 × WIN_1928_F2`; `F3`: `3 × WIN_1928_F3`.
  2. **`Group N2` (East 1928 Limestone Portal, centered `s ≈ 9.8 m`, `X ≈ +23.2 m` — walk at `X ≈ +21..+23 m`):** `F1`: **`PORTAL_1928_NORTH`** (projecting limestone surround + double entrance doors); `F2`: `1` wide stone-framed `1-over-1` window; `F3`: `2 × WIN_1928_F3`. *(Copper downspout just west of `N2`/`N3` marks the original 1928 West wall line at `s ≈ 19.5 m`, `S10, S11, S13`.)*
  3. **`Group N3` (East-Inner Triple Bay, `s ≈ 12.8..18.0 m`, `X ≈ +20.2..+15.0 m`):** `F1`: `3 × WIN_1928_F1_ARCH`; `F2`: `3 × WIN_1928_F2`; `F3`: `3 × WIN_1928_F3`.
  4. **`Groups N4 + N5` (Central 2-Story Limestone-Framed Frieze Pavilion, `s ≈ 20.3..40.7 m`, `X ≈ +12.7..-7.7 m`):** Framed across `F2–F3` by rusticated/ashlar white Indiana limestone end pilasters + continuous carved stone frieze (`Z = 7.02..7.68 m`) reading **`AGRICULTURAL`** over `Group N4` (East `3` bays) and **`ENGINEERING`** over `Group N5` (West `3` bays), with `3`-square vertical recessed dark-brick pier panels between `F3` triples (`S10, S11, S13`):
     - `F1`: `3 × WIN_1928_F1_ARCH` (`N4`) + central brick/stone pier + `3 × WIN_1928_F1_ARCH` (`N5`).
     - `F2`: `3 × WIN_1928_F2` (`N4`) + stone pilaster + `3 × WIN_1928_F2` (`N5`).
     - `F3`: `3 × WIN_1928_F3` (`N4`) + dark-coffered pier + `3 × WIN_1928_F3` (`N5`).
  5. **`Group N6` (West-Inner Triple Bay, `s ≈ 43.0..48.2 m`, `X ≈ -10.0..-15.2 m`):** `F1`: `3 × WIN_1928_F1_ARCH`; `F2`: `3 × WIN_1928_F2`; `F3`: `3 × WIN_1928_F3`.
  6. **`Group N7` (West 1940 Limestone Portal, centered `s ≈ 51.2 m`, `X ≈ -18.2 m` — verified directly in `S10`!):** `F1`: **`PORTAL_1928_NORTH`** (identical limestone surround + double doors + concrete walk); `F2`: `1` wide stone-framed window; `F3`: `2 × WIN_1928_F3`.
  7. **`Group N8` (West End Triple Bay, `s ≈ 54.2..59.4 m`, `X ≈ -21.2..-26.4 m`):** `F1`: `3 × WIN_1928_F1_ARCH`; `F2`: `3 × WIN_1928_F2`; `F3`: `3 × WIN_1928_F3`.

### 5.2 1928 North Wing — East Facade (`Edge E03`, North to South, `13.534 m`)
- **Span:** NE Corner `(+33.035, +25.233)` -> SE Corner `(+32.598, +11.706)` (`13.534 m` W, facing S. University Street).
- **Verification (`S03, S04, S13`, Measured):** Symmetrical **`2 - 1 - 2` (`5` windows in `3` groups)** across all 3 stories:
  - **North Pair (`s = 1.6..4.5 m`, `Y ≈ +23.6..+20.7 m`):** `F1`: `2 × WIN_1928_F1_ARCH`; `F2`: `2 × WIN_1928_F2` (shared stone surround); `F3`: `2 × WIN_1928_F3`.
  - **Brick Pier (`s = 4.5..5.9 m`):** Cream limestone diamond inlay on `F3` (`Z = 8.95 m`).
  - **Center Single Bay (`s = 5.9..7.6 m`, `Y ≈ +18.5 m`):** `F1`: `1 × WIN_1928_F1_ARCH`; `F2`: `1 × WIN_1928_F2`; `F3`: `1 × WIN_1928_F3`.
  - **Brick Pier (`s = 7.6..9.0 m`):** Cream limestone diamond inlay on `F3`.
  - **South Pair (`s = 9.0..11.9 m`, `Y ≈ +16.2..+13.3 m`):** `F1`: `2 × WIN_1928_F1_ARCH`; `F2`: `2 × WIN_1928_F2`; `F3`: `2 × WIN_1928_F3`.

### 5.3 1928+1940 North Wing — West Facade (`Edge E01`, South to North, `13.604 m`)
- **Span:** SW Corner `(-28.428, +13.608)` -> NW Corner `(-27.989, +27.204)` (`13.604 m` W).
- **Verification (`S01, S02, S09, S12`, Constrained / Estimated):** `S02` LiDAR proves identical `12.43 m` eave and `28.98°` hipped roof; `S09` (far-left edge) directly shows the southernmost `F2` white `1-over-1` sash + stone band and `Z = 6.25 m` West connector abutment (`E00/E75`). No close frontal photo of the northern half of `E01` was found; model **`2 - 1 - 2`** matching `Edge E03` (`13.534 m`) on `F2` and `F3`, and on `F1` omit/brick-in the southernmost window behind the `Z = 6.25 m` connector abutment while placing `1` center + `2` north `WIN_1928_F1_ARCH` bays where exposed north of `Y = +15.0 m`.

### 5.4 1928+1940 North Wing — South Wall & 5 Roof Dormers (`Y ≈ +12.6..+13.6 m`, West to East)
- **Verification (`S01, S02, S10, S12`, Measured on `F2–F3` & Roof):**
  - **South Roof Slope (`Z = 12.43..17.06 m`):** Carries **5 south-facing hipped dormers** with small square single lites (`S12`): `1` West dormer (`X ≈ -20.5 m`), **central raised hipped monitor (`X = -7.5..+11.5 m`, ridge `Z = 17.06 m`)** carrying **3 hipped dormers** (`X ≈ -4.0, +2.0, +8.0 m`), and `1` East dormer (`X ≈ +19.5 m`, also crisp in `S01`), plus `4` small terracotta-colored mechanical exhaust hoods along the lower south roof edge (`S10`).
  - **`Floor 3` (`Z = 8.02..9.88 m`, visible above `Z = 6.25 m` connector roof):** From West (`X = -28.4`) to East (`X = +32.6`): West end (`2` paired bays `[2] - [2]` with stone diamonds) — Central run (`8` single/closely-spaced bays `[1]×8` across `X = -11..+13 m`) — East end (`[2]` + `[2]` paired bays) (`S12`). `Floor 2` has matching `1-over-1` sash; `Floor 1` opens internally into the Parker Grand Lobby / service corridor.

---

### 5.5 Glazed Connector — East Main Entrance (`E04–E10`) & West Closure Wall (`E75`)
1. **East Glazed Main Entrance (`Edges E04–E09`, North to South, `Y = +11.74 -> +2.91 m`, Measured `S03, S04, S05`):**
   - **Storefront Curtain Wall (`Z = 0.00..5.95 m`):** Recessed along `X ≈ +30.0..+31.2 m` between the 1928 SE brick corner (`Y = +11.71 m`) and the 2021 NE brick pier (`E10` at `Y = +2.85 m`). Divided into **double glass entrance doors** at the North bay (`Y ≈ +9.5..+11.4 m`, `E07`) + **5 full-height glazed curtain-wall bays** south along `E09` (`Y = +9.41 -> +2.91 m`, transom bar at `Z = 4.20 m` and clerestory band `4.45..5.95 m`).
   - **Signed Cantilevered Canopy (`Z = 4.20..4.45 m`):** Projects `~2.4 m` East across the full connector width (`Y = +2.9..+11.5 m`), carrying white dimensional letters **`AGRICULTURAL AND BIOLOGICAL ENGINEERING`** (`~0.28 m` tall) along its top front edge (`S05`), approached from the South via a concrete **ADA ramp with brushed stainless-steel handrails** (`X = +33..+37 m`).
2. **West 1-Story Connector Wall (`Edge E75`, South to North, `Y = +4.736 -> +13.570 m`, `8.839 m`, Measured `S09, S01`):**
   - **1-story red-brick wall (`Z = 0.00..6.07 m`)** capped by a **`0.18 m` silver metal coping (`Z = 6.07..6.25 m`)** and flat dark EPDM/TPO connector roof behind. Southern bay (`Y ≈ +5.5..+7.5 m`) contains a dark metal mechanical louver / service door (`Z = 0.00..2.4 m`, `S09`).

---

### 5.6 2021 South Addition — East Facade (`Edges E10–E23`, North to South, `21.844 m`)
- **Span:** NE Pier `(+32.878, +2.849)` -> SE Main Pier `(+32.197, -18.985)` (`21.844 m` = `71'-8"`).
- **Verification (`S01, S03, S04, S05, S06`, Measured `RMSE = 1.00 px`):**
  - **Horizontal Rhythm (N -> S):** North End Brick Pier `E11` (`2.235 m` W) — **Bay E1 (`E13`, `4.572 m` W, recessed `0.609 m`)** — Brick Pier `E15` (`1.829 m` W) — **Bay E2 (`E17`, `4.572 m` W, recessed `0.609 m`)** — Brick Pier `E19` (`1.829 m` W) — **Bay E3 (`E21`, `4.572 m` W, recessed `0.609 m`)** — South End Brick Pier `E23` (`2.235 m` W).
  - **`Floor 1` (`Z = 0.00..5.34 m`):** `3 × STOREFRONT_F1` (`E13, E17, E21`, `2` wide lites × `2` rows, revealing an open monumental stair behind `E21` in `S03/S04`); `1.22 m` Indiana limestone plinth wraps all 4 projecting brick piers.
  - **`Floors 2–3` (`Z = 6.82..17.00 m`):** `3 × CW_2STORY_FLUSH` (`4-pane` `1-2-1` column grid per bay, recessed `0.609 m` behind brick piers). *(Note: NE return `E09` above the `5.95 m` lobby roof carries **1 matching `4.57 m` `CW_2STORY_FLUSH` bay** on `F2–F3`, `S03, S05`!)*
  - **`Floor 4` Setback Clerestory (`Z = 17.83..19.65 m`, inset `1.83 m` West of brick piers):** Continuous 3-bay ribbon glazing (`5` lites per `6.40 m` structural module) under the `Z = 20.00 m` V-strut overhang and `~27°` red-tile hipped roof collar (`S03, S04, S06`).

### 5.7 2021 South Addition — SE Stepped Corner Portals (`Edges E24–E34`)
- **Verification (`S01, S06, S07, S08`, Measured):** **3-story (`Z = 17.83 m` flat white-TPO corner terrace, NO `F4` clerestory directly overhead; `F4` clerestory wraps an inner L-corner stepped `~6.5 m` NW behind the terrace, `S01, S06, S07`):**
  1. **`Edge E24` (`4.620 m` S-facing brick return, `X = +32.20 -> +27.58, Y ≈ -18.9 m`):** Solid red-brick pier over `1.22 m` limestone plinth, bearing silver dimensional wall letters **`AGRICULTURAL / AND BIOLOGICAL / ENGINEERING`** at `Z ≈ 2.8..3.8 m` (`S06, S07`).
  2. **`Edges E25–E29` (East-Facing SE Portal, `X ≈ +27.1..+27.5, Y = -18.84 -> -25.59 m`):** Central `4.572 m` opening `E27` (`0.343 m` recess): `F1` **`PORTAL_CORNER_CANOPY`** (double glass entrance doors + sidelights + `Z = 3.55 m` cantilevered tie-rod silver canopy); `F2–F3` **`CW_2STORY_FLUSH`** (`6.82..17.00 m`).
  3. **`Edges E30–E34` (South-Facing SE Portal, `X = +27.37 -> +19.99, Y ≈ -25.3 m`):** Central `4.569 m` opening `E32` (`0.343 m` recess): `F1` **`PORTAL_CORNER_CANOPY`** (identical double glass doors + `Z = 3.55 m` cantilevered tie-rod canopy); `F2–F3` **`CW_2STORY_FLUSH`** (`6.82..17.00 m`).

### 5.8 2021 South Addition — Main South Facade (`Edges E35–E61`, East to West, `41.025 m`)
- **Span:** East Step `E35–E36` `(+19.915, -27.597)` -> West Step `E60–E61` `(-21.085, -26.316)` (`41.025 m` = `134'-7"`).
- **Verification (`S01, S06, S07, S08`, Measured):**
  - **Horizontal Rhythm (E -> W):** `7` projecting red-brick piers (`E36 = 2.234 m`, `E40, E44, E48, E52, E56 = 1.828 m` each, `E60 = 2.234 m`, each stepping `0.406 m` proud of `F1` over a `1.22 m` limestone plinth) alternating with **`6 × 4.569 m` (`15'-0"`) bays** (`Bay S1 = E38`, `S2 = E42`, `S3 = E46`, `S4 = E50`, `S5 = E54`, `S6 = E58`).
  - **`Floor 1` (`Z = 0.00..5.34 m`):** `6 × STOREFRONT_F1` (`2 × 2` dark mullions, recessed `0.406 m` behind piers; no doors — doors are in the flanking SE `E32` and SW `E64` portals!).
  - **`Floors 2–3` (`Z = 6.82..17.00 m`):** **`6 × ORIEL_2STORY_SOUTH`** — **all 6 bays cantilever outward `~0.65 m`** (`~0.24 m` proud of the brick piers!) with silver aluminum soffits, top hoods, `0.80 m` spandrels, `4-pane` (`1-2-1`) front faces, and narrow glazed East/West side returns (`S06, S07, S08`).
  - **`Floor 4` Setback Clerestory (`Z = 17.83..19.65 m`, inset `1.83 m` North):** Continuous 6-bay glazed clerestory (`5` vertical panes per central `6.40 m` structural module, `4` panes on end modules, `S08`) sheltered by the `Z = 20.00 m` V-strut cantilevered overhang and `~27°` red-tile hipped roof collar (`ridge Z ≈ 23.15 m`).

### 5.9 2021 South Addition — SW Stepped Corner Portals (`Edges E62–E71`)
- **Verification (`S01, S06, S08, S09`, Measured):** Exact bilateral mirror of SE Corner (`E25–E34`), capped at **`Z = 17.83 m` by a flat white-TPO corner terrace** (`S01, S08`):
  1. **`Edges E62–E66` (South-Facing SW Portal, `X = -21.02 -> -28.40, Y ≈ -23.7 m`):** Central `4.569 m` opening `E64` (`0.343 m` recess): `F1` **`PORTAL_CORNER_CANOPY`** (`S08` left); `F2–F3` **`CW_2STORY_FLUSH`**.
  2. **`Edges E67–E71` (West-Facing SW Portal, `X ≈ -28.0, Y = -23.85 -> -17.10 m`):** Central `4.572 m` opening `E69` (`0.343 m` recess): `F1` **`PORTAL_CORNER_CANOPY`** (`Z = 3.46 m` canopy visible at right edge of `S09`!); `F2–F3` **`CW_2STORY_FLUSH`**.

### 5.10 2021 South Addition — West High-Bay Projection (`Edges E72, E73, E74`)
1. **`Edge E73` — West High-Bay Front (`South to North, Y = -16.854 -> +4.980 m, 21.844 m`, Measured `S09` at `49.121 px/m`):**
   - **Sequence (S -> N):** South Corner Pier (`2.235 m`) — **Bay W3 (`4.572 m`)** — Pier (`1.829 m`) — **Bay W2 (`4.572 m`)** — Pier (`1.829 m`) — **Bay W1 (`4.572 m`)** — North Corner Pier (`2.235 m`). Piers are flush with wall (`0.00 m` GIS step; `~0.12–0.20 m` window/door reveal) over a `1.22 m` limestone plinth.
   - **`Floor 1` (`Z = 0.00..5.313 m`):** **`3 × OVERHEAD_DOOR_HIGHBAY`** (`4` columns × `8` glazed rows sectional tractor doors, brick soldier course `5.50..5.84 m`, `6` yellow bollards `Z = 0..1.40 m`).
   - **`Floors 2–3` (`Z = 6.82..17.00 m`):** **`3 × CW_2STORY_FLUSH`** (`1-2-1` `4-pane` silver curtain walls).
   - **`Floor 4` (`Z = 17.83..19.65 m`):** Setback clerestory + `Z = 20.00 m` overhang + red-tile hipped West collar (`S01, S06, S10`).
2. **`Edge E74` (`7.818 m` North Return, `X = -35.32 -> -27.51, Y ≈ +4.86 m`, Measured `S10`):** Carries **`1 × CW_2STORY_FLUSH` (`4.57 m` W)** extending down toward `F1` (`S10` left-of-right? Right side of `S10`!) + `F4` clerestory return above.
3. **`Edge E72` (`7.818 m` South Return, `X = -28.19 -> -36.00, Y ≈ -16.98 m`, Constrained `S01, S06, S09`):** Solid red-brick return over `1.22 m` limestone plinth on `F1–F3` (`S09` right corner shows solid brick turning East along `E72` before `E71`!), with `F4` clerestory + tile hip wrapping above (`S01, S06`).

### 5.11 2021 South Addition — North Courtyard Facade (`Y ≈ +4.9 m`, East to West, Measured `S10`)
- Directly visible above the `Z = 6.0–6.25 m` connector roof in drone oblique `S10`:
  - **Main North Collar Bar (`X ≈ +22.0 -> -27.5 m`):** Continuous **`F4` glazed clerestory (`Z = 17.83..19.65 m`)** beneath the `Z = 20.00 m` overhang and `6.2 m` wide North red-tile hipped roof collar (`S01, S10`). Below (`Z = 6.82..17.00 m`), from East to West: `1` narrow `1.5 m` (`1-col`) `F2–F3` window bay at `X ≈ +19.5 m`, **`4 × CW_2STORY_FLUSH` (`4.57 m` bays)** separated by `1.83 m` brick piers across `X ≈ +17.0..-7.0 m`, a solid brick shear bay (`X ≈ -7..-13 m`), and `1` medium `2-col` (`~2.4 m` W) `F2–F3` stair/corridor window at `X ≈ -15.5 m` (`S10`).

---

## 6. Multi-View Material & Color Comparison

Cross-comparing sunny morning (`S06`), sunny midday/afternoon (`S03, S05, S09, S10`), dusk (`S04, S07`), and winter nadir ortho (`S01`) establishes consistent physically based material targets:

| Material Element | Sunlit Appearance (`S03, S05, S06, S09`) | Shaded / Dusk Appearance (`S03, S04, S07`) | Recommended PBR Base Color (`sRGB`), Roughness & Metallic | Mapping & Detail Notes |
| :--- | :--- | :--- | :--- | :--- |
| **2021 Addition Brick Veneer** | Warm medium terracotta-tan/red blend (`#B79576` mortar-averaged SE sun `S06`; `#9E5B47` pure red-orange brick units `S05, S09`) | Cool muted russet-brown (`#68524B` `S06` shade) | **`#9A5C49`** (brick face) with light buff-grey mortar (`#C8C0B4`), `roughness = 0.82`, `metallic = 0.0` | **Must use world-scale box UV projection** (`~0.20 m × 0.067 m` modular brick, strictly horizontal courses!). |
| **1928+1940 Historic Brick** | Slightly deeper, richer vintage red-brown (`#8E4E3E` pure brick, `#9C755C` w/ mortar `S03`) | Deep warm umber (`#54443E` `S03, S10`) | **`#864A3B`** with cream-buff mortar (`#CFC4B2`), `roughness = 0.85`, `metallic = 0.0` | Darker/warmer than 2021 addition by `~10–12%` value (`S03` direct side-by-side proof!). |
| **Indiana Limestone (Plinths, Arches, Frieze, Diamonds)** | Warm cream-buff ashlar (`#D1C7B7` on 2021 plinth `S09`; `#D5C7B7`–`#D9CAB5` on 1928 base/tympana `S03`) | Cool pale greige (`#9A9895` dusk `S04, S07`) | **`#D4C8B6`**, `roughness = 0.72`, `metallic = 0.0` | Smooth cut ashlar blocks (`~0.40 × 0.90 m`) with subtle joint lines. |
| **2021 Curtain-Wall / Oriel / Canopy Anodized Aluminum** | Bright silver-champagne satin metal (`#DCDDE1` sunlit `S09`; `#C8C9CE` oblique `S06`) | Cool pewter-silver (`#867E86`–`#9298A4` `S05, S07`) | **`#C9CDD2`**, `roughness = 0.36`, `metallic = 0.78` | Used on all `CW_2STORY_FLUSH`, `ORIEL_2STORY_SOUTH`, canopies, `F4` fascia, and V-struts. |
| **2021 `F1` Storefront & Lobby Mullions / 1928 Cornice** | Dark bronze-charcoal (`#3A3D42` on `F1` storefronts `S05, S06`; dark brown-bronze `#3E3531` on 1928 eave/cornice `S03`) | Near-charcoal (`#25282C`) | `F1` frames: **`#383B40`** (`rough 0.40, met 0.65`); `1928` cornice: **`#423732`** (`rough 0.55, met 0.25`) | Contrast against **crisp white (`#EDEFF2`)** `1-over-1` window sash on the 1928 wing (`S03, S10`)! |
| **Red Clay Barrel-Tile Roofs (Both 1928 & 2021 Collar)** | Warm terracotta-red (`#A56758`–`#B55642` `S03, S06, S08, S10`) | Muted earth-red (`#6E3431`–`#5C4A44` winter ortho `S01`) | **`#AC5843`**, `roughness = 0.62`, `metallic = 0.0` | **Matched red clay barrel-tile profile (`~0.30 m` roll pitch)** on both the 1928 roof and 2021 perimeter collar (`S10`)! |
| **Flat Roof Membranes & Rooftop MEP** | Bright white TPO (`#F4F4F2` `S01`) in central well & SE/SW terraces; dark charcoal EPDM (`#2D3035`) on `Z = 6.0 m` connector | — | TPO: **`#EEEEEB`** (`rough 0.75`); Connector EPDM: **`#2E3136`** (`rough 0.85`); AHU screens: **`#B8BEC4`** (`met 0.70`) | Yellow safety bollards at `E73`: **`#E5B822`** (`rough 0.35`, `S09`). |
| **Architectural Low-E Glazing** | Cool sky-reflecting teal-grey (`#5F89B0` `S03, S09`) with clear interior depth | Warm interior-lit amber-white (`S04, S07`) | Tint **`#B8CBD4`**, `IOR = 1.52`, `roughness = 0.06`, semi-transparent (`alpha/transmission`) over interior backing | Pair with interior slabs + warm ceiling/wall planes so glass never renders as solid black or opaque plastic. |

---

## 7. Footprint vs. Orthophoto & LiDAR Alignment Notes

1. **GIS `FID 406` vs. 2023-02-11 `7.62 cm` Orthophoto (`S01`):** Sub-decimetre (`<= 0.15 m`) agreement around the entire perimeter (`aerial_esri_2023_gis_overlay.jpg`, `gis_fid406_detailed_edge_map.jpg`). Notice slight southward roof-relief lean (~`0.4 m` northward shift of elevated roof ridges in `S01` due to slight camera off-nadir angle), whereas **ground-level masonry bases, pier steps, and entrance walks align directly with `FID 406`**.
2. **2018-04-20 3DEP LiDAR (`S02`) Temporal Split:** `in2018_29951880_12.copc.laz` is the newest public USGS/Indiana LiDAR over campus (verified via USGS TNM API). Because it was flown **6 months before** the old 1-story south wing was demolished (`S12` `2018-11-07`), **`S02` is authoritative for site ground datums (`188.912 m` NAVD88) and the retained 1928+1940 North Wing (`12.43 m` eave, `16.47 m` ridge, `17.06 m` south monitor)**, whereas all `Y < +12.5 m` LiDAR returns (`Z = 5.47–7.99 m`) belong to the demolished 1940 structure and must **not** be used for the 2021 South Addition!

---

## 8. Explicit Remaining Gaps & Controlled Modeling Rules

1. **1928+1940 West End Facade (`Edge E01`, `13.604 m`) Northern Half:** Only the roof hip (`S01, S02`), SW corner `F2` sash (`S09`), and upper corner (`S12`) are directly imaged in public sources. **Controlled rule:** Replicate the verified `2 - 1 - 2` bay layout and vertical datums of the opposite `13.534 m` East End (`Edge E03`, `S03`), omitting only the southernmost `F1` window where the `Z = 6.25 m` West connector wall (`E75/E00`) abuts `E01`.
2. **Enclosed Ground-Level Courtyard Gap (`Y = +4.9..+12.6 m`, `Z < 6.25 m`):** Completely enclosed between the `Z = 5.95 m` East Parker Grand Lobby and `Z = 6.25 m` West brick wall `E75` (invisible from all exterior ground cameras; upper `F2–F4` walls are fully verified in `S10` and `S12`).
3. **West High-Bay South Return (`Edge E72`, `7.818 m`):** Screened from South views by `DRUG`/trees and viewed edge-on in `S09` (`S09` confirms solid brick at its outer corner). **Controlled rule:** Model `E72` as solid running-bond brick over the `1.22 m` limestone plinth (`F1–F3`), matching the solid brick shear bays of the high-bay shop, with the verified `F4` clerestory + red-tile hip wrapping overhead (`S01, S06`).

---

## 9. Interior Layout & Evidence Cross-Reference (`interior_layout.md`)

Full second-pass interior layout, 6-story level reconciliation (`Basement + 1st–5th Floors`, proving Purdue `2nd Floor` at `Z = +3.96 m` is an interior Mezzanine `OPEN TO BELOW` at all Addition facades while `3rd`, `4th`, and `5th` Floors occupy the `Z = 6.40, 11.55, 16.95 m` Addition slabs), georegistered CAD floor plans (`S14`–`S17`), room-by-room `(U, V)` coordinates, interior PBR palette (`S18`–`S25`), and through-glazing specifications are documented in [interior_layout.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/agricultural_and_biological_engineering_abe/interior_layout.md):
- **Parker Grand Lobby & 2nd-Floor Mezzanine** (behind East glazed hyphen `E04–E09`): double-height collaborative atrium with board-formed concrete columns, warm horizontal wood-plank feature wall (`PARKER GRAND LOBBY`), Copper Moon Coffee kiosk, living green moss wall (`AGRICULTURAL AND BIOLOGICAL ENGINEERING`), and glass-railed mezzanine bridge connecting `1928 F2` (`3.96 m`) to the addition.
- **West High-Bay Machine Systems Lab** (behind `Edge E73` glazed tractor doors): double-height `5.8 m+` concrete-floored machinery bay with exposed white/grey steel trusses, linear high-bay LED fixtures, and an interior 2nd-floor observation window wall.
- **Scale-Up Teaching & Research Labs / Monumental Open Stairs** (visible through East `E21` and South `F1–F3` glazing): open steel-and-terrazzo/concrete stairs with glass guardrails along East Bay `E21`, bright lime-green accent walls (`#A4BD39`) in `F1` engines/hydraulics teaching labs (`S07`), and white acoustic ceiling grids (`2×4` linear LED troffers) across `F2–F4`.
