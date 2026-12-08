# Agricultural Administration Building (`agricultural_administration_building`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 38 · **Stable ID:** `agricultural_administration_building` · **Asset owner:** Rossen
- **Mode:** Exterior-only (`AGENT_BRIEF.md` section 1.6) · **Split research mode** (`AGENT_BRIEF.md` section 1.7)
- **Official Purdue GIS identity:** `BuildingShapesZip4` Feature `FID = 267` (`BuildingShapes_view` `FID = 609`), code **`AGAD`**, building number `1003` (`4000-WADM-1003`), **Agricultural Administration Building**, **615 Mitch Daniels Boulevard** (formerly **615 West State Street**), West Lafayette, IN 47907-2053.
- **Dossier date:** 2026-12-07 · **Status:** Build-ready second-pass exterior dossier (with explicit measured vs. estimated classifications and remaining courtyard ground-level photo limits documented in Section 8).
- **Companion files:** `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `research_report.md`, and `audit/agricultural_administration_building/second_pass/reference_index.json` (`S01`–`S12`). Earlier 2026-10-30 stub research history (`source_register.json`) is preserved and superseded where new primary evidence resolved its open questions.

---

## 1. Identity, Construction Chronology, Orientation, and Boundaries

### 1.1 Historical & Renovation Chronology
1. **1907–1909 Original Construction (`S10`, `S12`):** Designed in **Beaux-Arts / Renaissance Revival** style by Indianapolis architects **R. P. Daggett & Co.** (approved by Purdue Board of Trustees Sept. 4, 1907, `bot/29957`) and erected by general contractor **William P. Jungclaus Construction Company** (`historic_db_96.json`) for `$109,639.63`, replacing the demolished 1880s Experiment Station. Dedicated **January 14, 1909** as the **Agricultural Experiment Station Building**. Built fireproof with reinforced concrete floors, iron-and-slate stairs, dark red-brown brick walls, Indiana limestone raised basement and crossette trimmings, projecting classical modillion cornice, and a steep hipped clay-tile roof.
   - **Original 1908 Plan:** Symmetrical U-shaped building with a `63.42 m` North main bar (`Edges 1–9`) and two equal `~25.8 m` south-projecting wings (`West Wing` and original `5-bay East Wing`), plus an original **1-story flat-roofed masonry terrace/vestibule (`Edges 20–22`)** on the south end of the West Wing (`S12: pbuildings/2046`).
2. **1965–1978 Updates (`S10`, `S12`):** Roof replacement approved June–Sept. 1965 (`bot/22245, 23251`, General Roofing & Siding Co.); officially renamed **Agricultural Administration Building (`AGAD`)** on August 27, 1969 (`bot/7996, 8022`). Oblique aerial `pbuildings/2088` (**1978-11-04**, `S12`) proves that as of late 1978, the East Wing still ended at its original 5-bay (`~25.2 m`) length and the roof still carried dark tiles, tiny rear attic dormers, and two tall brick chimneys.
3. **Post-1978 Sympathetic East Wing Extension & Modern Exterior Envelope (`S01, S02, S03–S09`):** Between 1979 and 2013:
   - **East Wing Southward Extension (`~14.9 m`, `Bays E5–E7`):** Extended south to `40.315 m` total (`Edge 10`, reaching `Y = -25.567 m`, `7` bays total `E1–E7`). Leaf-off March 2024 photography (`S08`) and 2018 LiDAR (`S02`) prove this 3-bay addition **replicates the 1908 R. P. Daggett vocabulary seamlessly**: identical raised limestone basement with segmental-arched windows, continuous limestone water-table belt, matching red-brown brick (running flush without intermediate pilasters south of `Y = +1.73 m` until the SE corner pilaster), crossette-eared stone window lintels, continuous entablature and modillion cornice, and uninterrupted `38.1°` hipped roof.
   - **Standing-Seam Terracotta Metal Roof:** Original clay tiles, two brick chimneys, and small rear attic dormers were replaced by a **terracotta-salmon standing-seam metal roof** (`~0.42 m` rib spacing, `S01, S03, S08, S09`) with 5 small modern exhaust vents/hatches (`S01, S02`).
   - **Thermal Sash & Accessible East Entrance (`AGAD3`):** Original multi-pane white wood sash were replaced throughout by **dark bronze/black anodized aluminum `1-over-1` sash** (`S03–S09`). On the East facade (`Edge 10`, `Bay E2` at `Y = +4.37 m`), the original grade-level doorway was enlarged into a sunken ADA-compliant **stacked-glass storefront portal (`AGAD3`)** approached via brick-walled walk and north switchback ramp (`S01, S07, S08, S11`). On the North central frieze, the 1908 stone panel (`AGRICULTURAL EXPERIMENT STATION`) was replaced with flush matching brick, while the tympanum inscription **`ERECTED / A.D. 1908.`** remains intact (`S09`).

### 1.2 Campus Frame, Street Frontages, and Asset Boundaries
- **Local coordinate system (measured, `S11`):** Metres, `+X` East, `+Y` North, `+Z` Up; `placement_origin_xy_m = [-57.69633181530767, -443.67338239975965]` (`WGS84 40.423404°N, 86.914380°W`). Building principal axes are rotated **`~1.1°–1.6°` clockwise** from cardinal (`North wall outward normal ≈ (+0.019, +1.000)`; `East wall outward normal ≈ (+1.000, -0.029)`).
- **Surrounding streets & separate neighboring assets (do NOT merge into AGAD):**
  - **North (`Y ≈ +74 m`):** **Mitch Daniels Boulevard** (formerly W. State Street) across a deep landscaped lawn (`The Entomologist` sculpture at `Y ≈ +48 m` is campus art, outside asset).
  - **East (`X ≈ +53 m`):** **Marsteller Street** running N–S parallel to `Edge 10`.
  - **South (`Y < -35 m`):** Courtyard surface parking lot (`X = -16 .. +10, Y = -28 .. -5`), bounded to the south by separate campus assets **Forestry Building (`FORS`, 195 Marsteller St, `FID 520` — the 1912 Seed House / Ag Annex I)**, **Entomology Environmental Lab (`EEL`, `FID 512`)**, and **Forest Products Building (`FPRD`, `FID 601`)**.
  - **West (`X < -45 m`):** Pedestrian walks and lawn toward **Pfendler Hall (`PFEN`, 715 Mitch Daniels Blvd)** to the WNW and **Whistler Hall (`WSLR`)** to the WSW. Note: the small concrete equipment pad/enclosure at `X = -37.5 .. -33.2, Y = -14.8 .. -10.0` (`S01, S02`) lies **outside** GIS `FID 267` and must **not** be added to `Asset_agricultural_administration_building` (`no_footprint_regression` gate).

---

## 2. Exact GIS Perimeter & Wing Breakdown (`FID 267`)

The 24-vertex clockwise GIS perimeter (`S11`, area `1,722.19 m²` in local ground metres; local XY bounds `[-34.164, 29.258] × [-25.567, 16.568] m`) defines every exterior wall plane:

| Edge(s) | Architectural Segment | Start `(X, Y)` -> End `(X, Y)` (m) | Length (m) | Massing Role |
| :--- | :--- | :--- | ---: | :--- |
| **`E00`** | **West Facade** (West Wing outer wall) | `(-34.164, -9.205) -> (-33.667, 16.568)` | **25.778** | 2-story + raised basement; hipped roof |
| **`E01`** | **North — West End Pavilion** | `(-33.667, 16.568) -> (-16.100, 16.230)` | **17.570** | Projects `1.73 m` N of hyphen; 3 paired bays |
| **`E02`** | West Pavilion East Return | `(-16.100, 16.230) -> (-16.131, 14.504)` | **1.726** | Blind masonry return with stone bands |
| **`E03`** | **North — West Recessed Hyphen** | `(-16.131, 14.504) -> (-7.791, 14.357)` | **8.341** | 2 paired bays |
| **`E04`** | Center Pavilion West Return | `(-7.791, 14.357) -> (-7.787, 14.711)` | **0.354** | Shallow frontispiece projection |
| **`E05`** | **North — Central Pedimented Pavilion** | `(-7.787, 14.711) -> (3.831, 14.591)` | **11.619** | Main formal stair, `1908` portal, `3×3` arch, pediment |
| **`E06`** | Center Pavilion East Return | `(3.831, 14.591) -> (3.824, 13.860)` | **0.731** | Frontispiece east return |
| **`E07`** | **North — East Recessed Hyphen** | `(3.824, 13.860) -> (11.734, 13.781)` | **7.910** | 2 paired bays |
| **`E08`** | East Pavilion West Return | `(11.734, 13.781) -> (11.750, 15.326)` | **1.545** | Blind masonry return with stone bands |
| **`E09`** | **North — East End Pavilion** | `(11.750, 15.326) -> (29.258, 14.731)` | **17.518** | Projects `1.55 m` N of hyphen; 3 paired bays |
| **`E10`** | **East Facade** (Marsteller St front) | `(29.258, 14.731) -> (28.102, -25.567)` | **40.315** | 7 bays (`4` 1908 N bays incl. `AGAD3` + `3` S ext. bays) |
| **`E11`** | **East Wing South End** | `(28.102, -25.567) -> (10.725, -25.071)` | **17.384** | 2-story + base; 3 bays + SE grade exit door |
| **`E12`** | **East Wing West Courtyard Wall** | `(10.725, -25.071) -> (11.319, -4.181)` | **20.898** | 2-story + base; courtyard elevation (`4` bays) |
| **`E13`** | **Main Bar South Courtyard — East Run** | `(11.319, -4.181) -> (-1.276, -3.824)` | **12.600** | 2-story + base; 3 courtyard bays |
| **`E14–E16`** | **South Courtyard 1-Story Porch** | `(-1.276, -3.824) .. (-5.047, -3.735)` | `3.769 × 1.586` | **1-story (`Z ≈ 3.4 m`)** vestibule; 2-story wall runs straight behind |
| **`E17`** | **Main Bar South Courtyard — West Run** | `(-5.047, -3.735) -> (-16.789, -3.441)` | **11.746** | 2-story + base; 3 courtyard bays |
| **`E18`** | **West Wing East Courtyard Return** | `(-16.789, -3.441) -> (-16.941, -9.628)` | **6.189** | 2-story + base; 1 bay |
| **`E19, E23`** | **West Wing 2-Story South Wall Line** | `(-16.941, -9.628) .. (-34.164, -9.205)` | **17.228** total | 2-story wall + south hipped eave terminates along `Y ≈ -9.4 m` (`4` single bays) |
| **`E20–E22`** | **West Wing 1-Story South Terrace** | `(-18.416, -9.595) .. (-32.945, -9.229)` | `14.533 × 3.86` | **1-story (`Z = 3.43 m` deck, `3.54 m` coping)** original 1908 terrace |

---

## 3. Vertical Datums, Roof Geometry, and LiDAR Measurements

### 3.1 Reconciled Vertical Datums & `SP_Ground` Constraint
Merging Indiana 3DEP QL2 LiDAR tiles `in2018_29951880_12` and `in2018_29951885_12` (**2018-04-20**, `EPSG:2968 + NAVD88 ftUS`, `92,264` returns, `S02`) with Purdue GIS `FID 267` (`S11`), Purdue BEP (`4 levels: Basement, 1st floor, 2nd floor, Storage Attic`, `S10`), and calibrated `2023` East-portal photogrammetry (`48.27 px/m` on `S07`) establishes that GIS vertical fields `Elevation=619.7`, `F01=8.2`, `F02=24.7`, `F03=40.95`, and `R=70` are **feet (`ftUS`)**:

| Level / Datum | Measured / Derived `Z` (m above local `Z=0` grade) | Basis, Method & Uncertainty |
| :--- | ---: | :--- |
| **Local ground datum (`Z = 0.00 m`)** | **`0.00 m`** (`188.909 m` NAVD88 = `619.78 ftUS`) | **Measured (`S02`):** Class 2 ground median around perimeter (`n = 8,858`). North lawn `+0.28 m`; East lawn `-0.21 m`; South courtyard `-0.23 m`; West walk `+0.15 m`. *(GIS `Elevation = 619.7 ft` = `188.88 m`.)* |
| **`sp_render.py` `min_z` floor rule** | **`>= 0.00 m`** (strict) | **Constraint (`AGENT_BRIEF` 1.5/1.6):** `sp_render.py` sets `SP_Ground` to asset `min_z`. Although the real East accessible walk (`AGAD3`) is recessed to `-1.13 m` between retaining walls (`S02, S07`), do **not** extend mesh geometry below `Z = 0.00 m`; set the East portal door threshold at `Z = 0.00 m` so the building sits flush on grade without floating! |
| **Basement window sills / heads** | Sill **`0.28 m`**, Spring **`1.48 m`**, Arch crown **`1.85 m`** | **Measured photogrammetrically (`S07` 27-pt walk-axis fit at `46.4 px/m`, `RMSE = 1.26 px`, `±0.06 m`):** Calibrated directly to `F1 = 3.36..6.68 m` and `F2 sill = 8.50 m`. Keystone tops reach the `2.70 m` water-table molding. |
| **Recessed dark-brick base panels** | **`1.35 m .. 2.41 m`** (`1.94 m` W × `1.06 m` H) | **Measured photogrammetrically (`S07`, `±0.04 m`):** Recessed `~0.06 m` into the Indiana limestone base ashlar (`±2.63 m` either side of `AGAD3` center on `E10`). |
| **Floor 1 interior slab (`F01`)** | **`2.50 m`** (`8.20 ft`) | **Measured (`S11` GIS `F01 = 8.2 ft` = `2.50 m`, corroborated by `S09` 8-riser North stair landing at `~1.85–2.20 m` + threshold):** Top of structural raised basement. |
| **Limestone water-table / F1 sill belt** | Molding **`2.70..3.02 m`**, F1 Window Sill **`3.36 m`** | **Measured photogrammetrically (`S03` at `21.18 px/m`, `S09` at `42.38 px/m`, `S07`, `±0.05 m`):** Projecting molded limestone cap (`+0.10 m` proud of brick) at `2.70–3.02 m`, topped by smooth limestone sill course (`3.02–3.36 m`). |
| **Floor 1 main window heads** | Opening head **`6.68 m`**, Crossette top **`7.12 m`** | **Measured on unbroken `S03` (`E03`) & `S06` (`±0.06 m`):** Piano-nobile F1 clear height **`3.32 m`** (`3.36..6.68 m`); crossette-eared stone lintel + keystone rises to `7.12 m`. |
| **West Wing S 1-story terrace (`E20–E22`)** | Deck **`3.43 m`**, Coping top **`3.54 m`** | **Measured (`S02` LiDAR, `n = 194`, `±0.05 m`):** Interior deck median `3.43 m`; perimeter limestone parapet coping `p90 = 3.54 m` (aligns cleanly with F1 sill belt!). |
| **South Courtyard 1-story porch (`E14–E16`)**| Eave **`~3.05 m`**, Ridge **`~3.55 m`** | **Measured (`S02` LiDAR `3.16–3.44 m` returns + `S01` ortho, `±0.12 m`):** Low-slope terracotta standing-seam hipped/gablet roof. |
| **Floor 2 interior slab (`F02`)** | **`7.53 m`** (`24.70 ft`) | **Measured (`S11` GIS `F02 = 24.7 ft` = `7.53 m`; `F02 - F01 = 5.03 m` story height).** |
| **Floor 2 main windows (`E01, E03, E07, E09, E10`)** | Sill band **`8.26..8.50 m`**, Opening head **`11.50 m`**, Keystone top **`12.48 m`** | **Measured directly on `S03` (`y = 395..327 px` at `21.18 px/m`) + `S08` (`±0.07 m`):** Flush limestone sill band `8.26..8.50 m`; F2 clear height **`3.00 m`** (`8.50..11.50 m`, slightly shorter than F1 `3.32 m`); F2 crossette ears + tall trapezoidal keystone (`11.50..12.48 m`) **butt directly against the `12.48 m` architrave bottom**! *(Note: in `S08`, `E10` F2 heads have a subtle segmental arch curve inside the crossette/keystone zone.)* |
| **Shifted Staircase Windows (`Bays E2, W2`)**| East `E2` portal **`0.00..4.44 m`** (real `-1.42..4.44 m`); Stair window **`6.26..11.65 m`** | **Measured & 27-pt walk-axis verified (`S07` `RMSE = 1.26 px`, `S08`, `±0.05 m`):** `E2` storefront frame (`2.31 m` W) head sits at **`Z = +4.44 m`** (`1.08 m` above `3.36 m` F1 sill), stone lintel `4.44..4.83 m`, keystone `4.83..5.16 m`; shifted **`2` columns × `6–7` glazing tiers** stair window (`2.20 m` W; `S07` shows 5 glazed tiers below `Z = 10.53 m` separated by a heavy transom bar at `8.85..9.02 m`, plus 1–2 upper tiers in `S08` up to `11.65 m` segmental arch + keystone touching `12.48 m`). On `W2` (`Edge 00`), grade doorway (`0.00..3.15 m`) + shifted stair window (`6.15..11.65 m`, `S10 pb 2862`). |
| **Pilaster Capitals, Architrave, Frieze & Cornice** | Capitals **`11.88..12.48 m`**; Architrave **`12.48..12.90 m`**; Brick frieze **`12.90..13.78 m`**; Modillion cornice **`13.78..14.66 m`** | **Measured across `S03` (`21.18 px/m`), `S09` (`42.38 px/m`, `RMSE = 5.20 px`), `S08`, and `S02` LiDAR (`14.66 m` eave):** Architrave bottom (`12.48 m`) **matches GIS `F03 = 40.95 ft = 12.481 m` exactly**! Architrave `0.42 m` H (`12.48..12.90 m`); brick frieze `0.88 m` H (`13` brick courses in `S09`, `12.90..13.78 m`); modillion cornice `0.88 m` H (`13.78..14.66 m`, modillions **`0.30 m` W at `0.60 m` spacing**). |
| **Attic slab (`F03`, interior/unseen)** | **`12.48 m`** (`40.95 ft`) | **Measured (`S11` GIS `F03 = 40.95 ft` = `12.48 m`):** Coincides with architrave bottom; unoccupied storage attic behind `12.90..13.78 m` brick frieze. |
| **North Central Pediment (`Edge 5`)** | Raking tips **`14.61 m`**, Corona apex **`17.08 m`**, Pedestal stone cap **`17.22 m`** | **Measured across `S03` (`23.9°` frontal slope, `54 / 122 px`), `S09` (`+114 px` rise), and XY-aligned `S02` LiDAR (`dx = +0.75..+0.88 m, dy = -0.62..-0.73 m` roof-edge shift removed -> `17.00–17.13 m` apex, `±0.05 m`):** Raking slope **`23.9°–24.0°`**; brick tympanum structural peak `~16.90 m` (`~16.66 m` visible below raking modillion soffit); **`1.55 m` W** apex brick pedestal (`16.70..17.13 m`) + limestone cap (`17.13..17.22 m`, standing `+0.08–0.14 m` proud of corona peak); flat limestone lozenge **`0.48–0.52 m` W × `0.24 m` H** centered at **`Z = 15.96–15.98 m`**. |
| **Main Hipped Roof Ridges** | Main E–W ridge **`21.22–21.28 m`**; East wing N–S ridge **`21.11 m`**; West wing N–S ridge **`21.05 m`** | **Measured (`S02` LiDAR single-return `p98 = 21.22 m`, fitted plane intersection `21.28 m`, `rmse = 0.058–0.075 m`; GIS `R = 70 ft = 21.336 m`).** Primary roof pitch is **`38.1° ± 0.3°` (`9.5 : 12`, `dz/dxy = 0.784`)** on all main slopes and north hips! |

### 3.2 Exact 3D Roof Topology & Ridge/Hip Coordinates (`S01`, `S02`)
- **Main Bar E–W Ridge (`Z = 21.28 m`):** Runs from West Wing hip/ridge junction **`(-24.66, +4.78, 21.15)`** to East Wing hip/ridge junction **`(+20.78, +3.55, 21.20)`** (`~0.784` rise/run from `Z = 14.66 m` eaves). Note how on the North front, the `1.73 m` / `1.55 m` projections of the West and East Pavilions (`Edges 1 & 9`) create clean step-hipped roof valleys (`S01, S03, S10 pb 121`)!
- **West Wing N–S Ridge (`Z = 21.05 m`):** Runs along `X ≈ -25.1 m` from **`(-25.1, +7.6, 21.05)`** south to south hip apex **`(-25.3, -0.8, 21.05)`**, hipping down (`~29°–38°`) to the 2-story south eave at `Y = -9.45 m, Z = 14.66 m`.
- **East Wing N–S Ridge (`Z = 21.11 m`):** Runs along `X ≈ +20.4 m` from **`(+20.7, +6.5, 21.11)`** south to south hip apex **`(+20.0, -14.3, 21.11)`**, hipping down (`S01, S02`) to the south eave at `Edge 11` (`Y = -25.32 m, Z = 14.66 m`).
- **North Central Pediment Roof (`Edge 5`, `X = -7.79 .. +3.83`):** Gable ridge along `X ≈ -1.98 m` at `Z = 17.08 m` running south from `Y = +14.65 m` until it intersects the `38.2°` main North roof slope at `Y ≈ +11.1 m` (`S01, S02, S09`).
- **5 Contemporary Rooftop Vents / Hatches (`S01` 2023 ortho + `S02` LiDAR; NO brick chimneys):**
  1. **East Wing cylindrical exhaust stack:** `(X = +18.0, Y = -10.5)`, dark metal cylinder `~0.75 m` dia., top `Z ≈ 21.8 m` (`~1.5 m` above west slope, casting oval shadow in `S01`).
  2. **Main south slope white roof hatch:** `(X = -13.5, Y = +0.5)`, `0.9 × 0.9 × 0.35 m` curb.
  3. **Main ridge small dark exhaust cap:** `(X = -7.0, Y = +3.5)`, `0.5 × 0.5 × 0.5 m`.
  4. **East junction small vent curb:** `(X = +18.2, Y = +3.0)`, `0.6 × 0.6 × 0.45 m`.
  5. **West wing west slope plumbing vent pipe:** `(X = -29.8, Y = +4.2)`, `0.25 m` dia. × `0.6 m` high.

---

## 4. Complete Per-Face, Per-Floor Opening Schedule

Every sequence below specifies its exact reproducible starting corner, travel direction, local `(X, Y)` span, bay count, window/door family, and supporting sources.

### 4.1 Opening & Trim Families (Calibrated on `S03, S04, S06, S07, S08, S09`)
- **`WIN_PAIR` (Standard Paired Main Window, F1 & F2):** Total rough brick-to-brick masonry opening **`2.72–2.75 m` W** (`±0.04 m`; **`3.32 m` H** on F1 `3.36..6.68 m`, **`3.00 m` H** on F2 `8.50..11.50 m`), recessed **`0.18 m`** into brick reveal *(note: at `12.5°` horizontal obliquity in `S07`, the `0.18 m` south brick reveal clips `~0.04 m` / `2 px` off the recessed south frame, reconciling `2.75 m` rough opening with `~2.67 m` oblique inner frame span)*. Framed by **`0.11 m` W outer jamb stiles** and divided by a wide **`0.36 m` W dark-bronze central weight-box mullion casing** (`~0.40 m` glass-to-glass, verified on `S03, S06, S07`) into two **`~1.08 m` W** clear glazed `1-over-1` sash (horizontal meeting rail at mid-height).
  - **Head Trim:** Indiana limestone **3-piece crossette-eared lintel** (`0.44 m` tall on F1, up to `12.48 m` architrave on F2, flush/proud `+0.03 m`): left L-shaped crossette ear (`0.48 m` W, stepping `0.18 m` past jamb and dropping `0.24 m` down), central trapezoidal keystone (`0.38 m` W), right L-shaped crossette ear (`0.48 m` W), with red-brick flat/segmental jack-arch segments between them (`S07, S08`).
  - **Sill Trim:** Continuous or lug Indiana limestone sill (`0.24 m` H, projecting `+0.06 m`, `8.26..8.50 m` continuous flush sill band on F2).
- **`WIN_SINGLE` (Single Main Window, West & South Courtyard Wings, F1 & F2):** **`1.38 m` W** (`±0.06 m`, rescaled half-pair opening verified on `S10 pb 2862`; `3.32 m` H on F1, `3.00 m` H on F2), `1-over-1` dark bronze sash (`0.11 m` stiles), recessed `0.18 m`, with 2-ear + central keystone limestone crossette head (`S10 pb 2862`). *(Courtyard narrow paired variant `NPAIR`, if used on `E13/E17`, scales proportionally to `1.72 ± 0.12 m` W.)*
- **`BSMT_ARCH_WIDE` (Wide Segmental-Arched Double Basement Window):** **`2.42 m` W × `1.57 m` H** outer limestone arch opening (`~2.24 m` inner dark frame, `Z = 0.28..1.85 m`, verified across `S06` & `S08` at `0.88 × WIN_PAIR`, `±0.05 m`), divided by a central dark mullion into 2 panes under a segmental arch cut into the limestone ashlar, crowned by a tall trapezoidal limestone keystone rising to the `2.70 m` water-table molding.
- **`BSMT_ARCH_NARROW` (Narrow Segmental-Arched Basement Window):** **`0.95 m` W × `1.57 m` H** (`Z = 0.28..1.85 m`, directly measured on `S07` at `46.4 px/m`, `±0.03 m` — do **not** rescale), single dark-framed sash under segmental stone arch + keystone. *(Note: in `S07`, the bay south of `AGAD3` at `s = -4.55 m` houses a circular white HVAC louver inside its upper pane.)*
- **`BASE_BRICK_PANEL` (Recessed Dark-Brick Base Spandrel Panel):** **`1.94 m` W × `1.06 m` H** (`Z = 1.35..2.41 m`, directly measured on `S07` `±0.04 m` — do **not** rescale; `~1.35 m` W on narrower corner/hyphen piers), recessed `0.06 m` into the limestone basement face between basement windows (`S03, S04, S07, S08`).
- **`PILASTER_GIANT` (Full-Height Brick Pilaster):** **`0.98–1.05 m` W**, projecting **`+0.10 m`** proud of the brick wall field from the `3.02 m` limestone water-table up to `11.88 m`, crowned by a **carved Indiana limestone capital (`11.88..12.48 m`, `0.60 m` H, Ionic/foliate scroll detail in `S08, S09`)** directly supporting the `12.48 m` limestone architrave. Corner pilasters are wider (`~1.45 m` W).

---

### 4.2 North Facade (`Edges E01–E09`, West to East, `X = -33.67 -> +29.26 m`, `11` Bays Total)
Verified across **6 independent photographs** (`S03, S04, S05, S06, S08, S09` + `S10 pb 120`): **100% symmetrical `3 + 2 + 1 + 2 + 3` Beaux-Arts elevation**.

1. **`Edge E01` — West Projecting Pavilion (`X = -33.667 -> -16.100 m`, `17.570 m` W, `Y ≈ +16.40 m`):**
   - **Sequence (W -> E):** Wide NW Corner Pilaster (`1.45 m`) — **Bay N1** (`X ≈ -30.15 m`) — Giant Pilaster (`1.00 m`) — **Bay N2** (`X ≈ -24.88 m`) — Giant Pilaster (`1.00 m`) — **Bay N3** (`X ≈ -19.61 m`) — Wide NE-of-Pavilion Corner Pilaster (`1.45 m`).
   - **Floor 2 (`Z = 8.15..11.22 m`):** `3 × WIN_PAIR` (`N1, N2, N3`).
   - **Floor 1 (`Z = 3.35..6.42 m`):** `3 × WIN_PAIR` (`N1, N2, N3`).
   - **Raised Basement (`Z = 0.00..3.15 m`):** `4 × BASE_BRICK_PANEL` (under the 4 pilasters) alternating with `3 × BSMT_ARCH_WIDE` centered under `N1, N2, N3`.
2. **`Edge E02` — West Pavilion East Return (`Y = +16.23 -> +14.50 m`, `1.726 m`):** Blind brick/limestone return (continuous stone base, water-table, architrave, and cornice wrapping the `1.73 m` jog; **0 openings**).
3. **`Edge E03` — West Recessed Hyphen (`X = -16.131 -> -7.791 m`, `8.341 m` W, `Y ≈ +14.43 m`, image-right `x = 885..1081` in `S03`):**
   - **Sequence (W -> E, verified on `S03` & `S06`, `±2.25 m` from center pilaster = `4.50 m` c-c):** **Bay N4** (`X = -14.21 m`) — Giant Pilaster (`1.00 m` W at `X = -11.96 m`) — **Bay N5** (`X = -9.71 m`).
   - **Floor 2 (`8.50..11.50 m`) & Floor 1 (`3.36..6.68 m`):** `2 × WIN_PAIR` (`N4, N5`). *(Note: in `S04`, one upper window in `N5` had a temporary window AC unit — do not bake movable clutter).*
   - **Raised Basement:** `2 × BSMT_ARCH_WIDE` (`2.42 m` W) under `N4, N5`, flanked by `BASE_BRICK_PANEL` under the central pilaster and ends (`S04, S06`).
4. **`Edge E04` (`0.354 m`) & `Edge E06` (`0.731 m`):** Shallow blind masonry steps framing the Central Frontispiece (`0` openings).
5. **`Edge E05` — Central Pedimented Entrance Pavilion (`X = -7.787 -> +3.831 m`, `11.619 m` W, `Y ≈ +14.65 m`, Center `c = u 5.809 m` / `X = -1.978 m`):**
   - **Flanking Giant Framing & Corner Console Pendants (`S03, S09`):** Flanking the continuous central limestone frame (`c ± 2.95 m`) are brick piers carrying giant brick pilasters (`c ± (3.00..4.15 m)`) with wide carved capitals (`11.88..12.48 m`). At both outer corners (`c ± (4.55..5.60 m)`), paired carved **limestone scroll console brackets** span the frieze (`12.48..13.78 m`) above a **4-block stepped stone guttae/pendant drop (`11.05..12.48 m`)**, with `BASE_BRICK_PANEL` in the limestone base below.
   - **Approach Stair (`S03, S04, S09`):** Centered at `c`, projecting north from `Y = +14.65 m` to `Y ≈ +16.85 m` (inside `local_bounds_m` `Y <= +16.887 m`): **7 limestone risers** rising from North walk (`Z = +0.28 m`) to **Landing `Z = +1.67 m`** (`~0.20 m` rise), **clear stair width `~5.30 m`**, flanked by **2-tier stepped Indiana limestone cheek walls (`~0.95 m` W**, rear block top `Z ≈ 1.92 m`, `+0.25 m` above landing; front block `Z ≈ 1.45 m`) and **3 brushed-aluminum pipe handrails**.
   - **ONE Continuous Limestone Frame (`c ± 2.95 m` outer = `5.90 m` W; `c ± 2.30 m` inner = `4.60 m` W; `0.65 m` jambs, `S03, S09`):**
     - Runs unbroken from the `1.67 m` landing/water-table all the way up into a **continuous segmental arch (`outer crown Z = 12.35 m`)** over the 2nd-floor window, with a **`~0.50 m` W stepped keystone touching the `12.48 m` architrave**! Each `0.65 m` stone jamb has a tall recessed vertical panel above the `3.02 m` water-table.
   - **Portal Zone Inside Frame (`c ± 2.30 m`, `Z = 1.67..6.63 m`, `S03, S04, S09`):**
     - **Left-to-right sequence:** `0.65 m` jamb | **`0.50 m` sidelight** (`c ± 1.80..2.30 m`, glazed `Z = 3.30..4.98 m` = `1.68 m` H, with recessed stone dado panel `1.67..3.30 m` below) | **round engaged Tuscan limestone column** (center **`c ± 1.53 m`**, shaft dia. `0.42–0.45 m`, `0.36 m` plinth on `1.67 m` landing, capital top `4.98 m`) | **recessed dark-bronze door & transom assembly** (`c ± 1.235 m` = **`2.47 m` W × `3.31 m` H**, `Z = 1.67..4.98 m`, transom bar at `Z = 3.80 m` / `1.18 m` below top, 3-part division with narrow center mullion strip + double doors) | column | sidelight | jamb.
     - **Portal Entablature & `ERECTED / A.D. 1908.` Hood (`Z = 4.98..6.63 m`):** `0.73 m` deep stone entablature (`4.98..5.71 m`) across `c ± 2.30 m` with projecting impost blocks (`~0.70 m` W) over the columns and impost cornice, supporting a **segmental limestone archivolt** (`outer span ~3.55–3.70 m`, `rise ~0.92–1.00 m` to **`Z = 6.63 m`**) enclosing the `~2.4 m` W recessed tympanum carved with **`ERECTED` / `A.D. 1908.`** and foliate crest.
   - **Monumental 2nd-Floor Arched Window (`c ± 2.30 m` = `4.60 m` W, `Z = 7.65..11.95 m` = `4.30 m` H, `S03, S09`):**
     - Above a **`~0.55 m` brick spandrel (`6.63..7.20 m`)** sits a **projecting stone sill band (`7.20..7.65 m`)** across `c ± 2.30 m` supported on **2 small stone corbel brackets** aligned under the mullions.
     - Glazing fills the full `4.60 m` inner width (`c ± 2.30 m`) and rises **`~4.30 m` (`7.65..11.95 m`)** at **1.000 true vertical scale** (thanks to the `12.48 m` architrave datum!), divided into **3 columns × 4 glazed rows** capped by a **dark-bronze segmental arch-head tympanum panel** (`inner rise ~0.58 m`).
   - **Triangular Pediment (`u = 0.25..11.37 m` = `11.12 m` base W, `Z = 13.78..17.22 m`, `S02, S03, S09`):**
     - Horizontal modillion cornice (`13.78..14.66 m`, **`0.30 m` W modillions at `0.60 m` spacing**) surmounted by **`23.9°–24.0°` raking modillion slopes** (outer corona rake tips at **`Z = 14.61 m`**, rising `2.47 m` over `5.56 m` half-span to **corona apex `Z = 17.08 m`**; structural brick tympanum peak `~16.90 m`, visible inner soffit apex `~16.66 m`), enclosing a recessed brick tympanum with a **flat horizontal limestone lozenge (`0.48–0.52 m` W × `0.24 m` H, ~2:1 aspect, centered at `Z = 15.96–15.98 m`**, `1.10 m` below corona apex), a **`1.55 m` W rectangular brick apex pedestal (`16.70..17.13 m`) capped by a limestone coping slab (`17.13..17.22 m`, standing `+0.08–0.14 m` above the corona apex in `S03/S09`)**, and **low flat-topped brick parapet wing blocks with stone coping (`to Z ≈ 15.85 m`)** behind both outer eaves (`u = 0.0..1.3 m` and `10.3..11.62 m`, verified on `S03` & `S09`).
6. **`Edge E07` — East Recessed Hyphen (`X = +3.824 -> +11.734 m`, `7.910 m` W, `Y ≈ +13.82 m`, image-left `x = 437..626` in `S03`):**
   - **Mirror of `E03` (`S03, S04, S08`, `±2.20 m` from center pilaster = `4.40 m` c-c so outer crossette ears stay cleanly inside GIS `E06/E08` corners):** **Bay N7** (`X = +5.58 m`) — Giant Pilaster (`1.00 m` W at `X = +7.78 m`) — **Bay N8** (`X = +9.98 m`). `2 × WIN_PAIR` on F2, `2 × WIN_PAIR` on F1, `2 × BSMT_ARCH_WIDE` (`2.42 m` W) + `BASE_BRICK_PANEL`s in limestone base. *(Note: GIS `E09` and `E01` vertices include `~0.55 m` cornice overhang at all 4 pavilion corners relative to the recessed brick shafts.)*
7. **`Edge E08` — East Pavilion West Return (`1.545 m`):** Blind brick/limestone return (`0` openings, `S08`).
8. **`Edge E09` — East Projecting Pavilion (`X = +11.750 -> +29.258 m`, `17.518 m` W, `Y ≈ +15.03 m`):**
   - **Mirror of `E01` (`S03, S08`):** Corner Pilaster — **Bay N9** (`X ≈ +15.25 m`) — Giant Pilaster — **Bay N10** (`X ≈ +20.50 m`) — Giant Pilaster — **Bay N11** (`X ≈ +25.75 m`) — NE Corner Pilaster. `3 × WIN_PAIR` on F2, `3 × WIN_PAIR` on F1, `3 × BSMT_ARCH_WIDE` + `4 × BASE_BRICK_PANEL` in limestone base.

---

### 4.3 East Facade (`Edge E10`, North to South, `Y = +14.731 -> -25.567 m`, `40.315 m` Long, `7` Bays Total `E1–E7`)
Directly verified via calibrated 1D projective homography on March 2024 leaf-off `S08`, 27-point walk-axis fit on `S07`, and 1909 `S10 pb 121/3054`: **pilasters exist ONLY on the northern portal framing (`NE corner`, `Y = +7.00 m`, and `Y = +1.73 m`) and at the `SE corner` (`Y = -24.12..-25.57 m`) — there are NO intermediate pilasters south of `Y = +1.73 m`** (mirroring `Edge E00`'s flush brick south run!):

- **Northern 1908 Section (`Y = +14.73 -> -10.65 m`, `25.38 m`, `4` Bays `E1–E4`, tangential offsets `s` relative to `AGAD3` portal `(28.961, 4.370)`):**
  1. **NE Corner Giant Pilaster** (`Y = +13.25..+14.73 m`, `~1.48 m` W), with `BASE_BRICK_PANEL` in limestone base.
  2. **Bay E1 (`s = +5.33 m` / `Y = +9.70 m`):** `WIN_PAIR` (`2.74 m` W) on F2 (`8.50..11.50 m`), `WIN_PAIR` on F1 (`3.36..6.68 m`); below in limestone base (`S07, S08`): **`2 × BSMT_ARCH_NARROW` (`0.95 m` W, `Z = 0.28..1.85 m`) at `s = +4.54 m` (`Y = +8.91 m`) and `s = +6.37 m` (`Y = +10.74 m`, `1.83 m` spacing)**.
  3. **Giant Brick Pilaster** (`s = +2.63 m` / `Y = +7.00 m`, `1.00 m` W), with `BASE_BRICK_PANEL` (`1.94 × 1.06 m`, `Z = 1.35..2.41 m`) centered below (`S07`).
  4. **Bay E2 — Accessible East Storefront Portal `AGAD3` (`s = 0.00 m` / `Y = +4.37 m`, `S07, S08, S11`):**
     - **Portal (`Z_real = -1.42..+4.44 m`; modeled above `Z = 0.00 m` as `Z = 0.00..4.44 m`, 27-point walk-axis verified on `S07`):** **`2.31 m` W** dark-bronze glazed storefront grid (**3 columns**: `0.55 m` left sidelight + `0.88 m` center ADA door/transom stack + `0.55 m` right sidelight), recessed `0.25 m` inside **`0.33 m` W Indiana limestone jambs** (`2.97 m` outer stone width) + **`0.39 m` stone lintel (`4.44..4.83 m`)** + **fluted/stepped limestone keystone (`0.50 m` W × `0.33 m` H reaching `Z = 5.16 m`)**. *(Do NOT bake temporary photo posters onto glass.)*
     - **Shifted Staircase Window (`Z = 6.26..11.65 m`, `S07, S08`):** **`2.20 m` W × `5.39 m` H** paired window divided into **`2` columns × `6–7` horizontal glazing tiers** (`S07` directly resolves **5 tiers** below `Z = 10.53 m` — 3 tall `~0.83 m` lower tiers + `0.17 m` heavy transom bar at `Z = 8.85..9.02 m` + 2 `~0.66 m` upper tiers — and `S08` shows 1–2 top tiers beneath the `11.65 m` segmental arch + tall keystone reaching `12.48 m`), with crossette/bracketed limestone sill surround (`Z = 6.02..6.26 m`).
  5. **Giant Brick Pilaster** (`s = -2.64 m` / `Y = +1.73 m`, `1.00 m` W — **last intermediate pilaster on `E10`!**), with `BASE_BRICK_PANEL` (`1.94 × 1.06 m`) centered below (`S07`).
  6. **Bay E3 (`s = -5.35 m` / `Y = -0.98 m`, `S07` left edge + `S08`):** `WIN_PAIR` on F2 & F1; below in limestone base: **`2 × BSMT_ARCH_NARROW`** at `s = -4.55 m` (`Y = -0.18 m`) and `s = -6.38 m` (`Y = -2.01 m`), followed by a `BASE_BRICK_PANEL` on the flush brick pier (`Y ≈ -3.5 m`, `pb 121` & `S08` — **NO pilaster above it!**).
  7. **Bay E4 (`Y = -5.98 m`, `5.00 m` S of `E3`, `S08`):** `WIN_PAIR` on F2 & F1 in the flush brick field (`2.26 m` clear brick piers between windows — **no intermediate pilasters**), with `BSMT_ARCH_WIDE` (`2.42 m` W) + flanking `BASE_BRICK_PANEL` in the limestone base. *(Original 1908 SE corner stood at `Y ≈ -10.65 m`, `4.67 m` south of `E4`, symmetrical with `NE corner` `+14.73 m` `5.03 m` north of `E1`!)*
- **Southern Post-1978 Extension (`Y = -10.65 -> -25.567 m`, `14.92 m`, `3` Bays `E5–E7` on Exact `5.00 m` Module, `S08`):**
  - **Bay E5 (`Y = -10.98 m`), Bay E6 (`Y = -15.98 m`), Bay E7 (`Y = -20.98 m`) -> SE Corner Giant Pilaster (`Y = -24.12..-25.57 m`, `~1.45 m` W):** `3 × WIN_PAIR` on F2 & F1 in a **continuous flush brick field** (`2.26 m` brick piers, **zero intermediate pilasters or capitals along the `12.48 m` architrave in `S08`**), with matching crossette-eared stone heads, `BSMT_ARCH_WIDE` under `E5` & `E6`, **`2 × BSMT_ARCH_NARROW` (`Y ≈ -20.1, -21.9 m`) under southernmost `Bay E7`** (mirroring `Bay E1`!), and `BASE_BRICK_PANEL`s between arches and under the SE corner pilaster (`S08`).

---

### 4.4 West Facade (`Edge E00`, North to South, `Y = +16.568 -> -9.205 m`, `25.778 m` Long, `5` Bays Total)
Directly verified in full unobstructed view `S10 (pbuildings/2862, 79, 1313)`, 2023 ortho `S01`, and OSM entrance node `(-33.76, +6.03)` (`S11`). *(No post-1978 extension occurred on the West Wing.)*

1. **NW Corner Pilaster** (`1.45 m` W at `Y = +16.57 m`).
2. **Bay W1 (`Y ≈ +12.30 m`):** `WIN_PAIR` (`2.59 m` W) on F2, `WIN_PAIR` on F1; `1 × BSMT_ARCH_WIDE` + flanking `BASE_BRICK_PANEL` in limestone base (`S10 pb 2862`).
3. **Giant Brick Pilaster** (`Y ≈ +9.20 m`).
4. **Bay W2 — West Entrance & Staircase Bay (`Y ≈ +6.03 m`, `S01, S10 pb 2862, S11`):**
   - **West Entrance Doorway (`Z = 0.00..3.45 m`):** Tall narrow Indiana limestone surround (`~1.95 m` outer W, recessed dark-bronze double/single door + glazed transom) cutting through the limestone base up to the water-table belt (with stepped stone lintel/keystone like the original 1908 side portals in `pb 121` & `pb 2862`, `S10`).
   - **Shifted Staircase Window (`Z = 5.85..11.22 m`):** **`2.20 m` W × `5.37 m` H** paired staircase window (`2 × 3` panes) with crossette-eared limestone head (`S10 pb 2862`).
5. **Giant Brick Pilaster** (`Y ≈ +3.00 m`).
6. **Bays W3 (`Y ≈ +0.40 m`), W4 (`Y ≈ -3.20 m`), W5 (`Y ≈ -6.80 m`) -> SW Corner Pilaster (`Y = -9.21 m`):**
   - **Verified `S10 (pb 2862)`:** **THREE OR FOUR SINGLE WINDOWS (`WIN_SINGLE`, `1.38 m` W)** on Floor 2 and Floor 1 (spaced evenly in a single brick panel between the `Y = +3.0 m` pilaster and SW corner pilaster — **no intermediate pilasters**; high-res ruler inspection of `pb 2862` resolves 4 narrow single bays `W3–W6` matching the 4 single bays on the West wing south wall, though 3–4 bays in that `~11.5 m` panel have identical visual character), and **`BSMT_ARCH_NARROW`** windows in the limestone basement below!

---

### 4.5 South Wing Ends & U-Shaped Courtyard Elevations (`Edges E11–E23`)
Verified by combining historical low-altitude South oblique aerials `S12 (pbuildings/2046, 2018, 2088)`, sunlit 3-inch 2023 ortho lintel/sill signatures (`S01`), 2018 LiDAR (`S02`), and OSM entrance data (`S11`):

1. **West Wing South End (`Edges E19–E23`, `X = -34.16 -> -16.94 m`):**
   - **2-Story Brick Wall along `Y ≈ -9.45 m` (`17.23 m` W):** **4 single-window bays (`4 × WIN_SINGLE` on F2, `4 × WIN_SINGLE` on F1, centered at `X ≈ -31.0, -27.3, -23.7, -20.0 m`)** with crossette-eared stone lintels, corner brick pilasters, and full entablature + modillion cornice (`S12 pb 2046`, `S01`).
   - **Original 1908 1-Story Flat-Roofed Terrace/Vestibule (`Edges E20–E22`, `X = -33.03 -> -18.42 m`, `Y = -13.43 -> -9.60 m`, `14.53 × 3.86 m`, `Z = 0.00..3.54 m`):** Built in Indiana limestone ashlar (matching the raised basement course, `S12 pb 2046`) with a **dark-gray EPDM/bitumen flat roof deck at `Z = 3.43 m`** inside a **`0.45 m` thick Indiana limestone parapet coping at `Z = 3.54 m`** (`S01, S02`). South face (`Edge E21`) has **3 openings** (`S12 pb 2046` + `S11` OSM entrance at `X = -25.64, Y = -13.36`): central recessed dark-bronze entrance door (`X = -25.64 m`) flanked by `1` basement/ground window on each side (`X ≈ -30.2 m` and `-21.1 m`); short `3.86 m` east/west returns (`E20, E22`) are solid limestone ashlar.
2. **West Wing East Courtyard Return (`Edge E18`, `Y = -9.63 -> -3.44 m`, `6.19 m`):** **Estimated `1 × WIN_SINGLE`** per floor (`Y ≈ -6.5 m`, `±1 bay` uncertainty; partly shaded in `S12 pb 2046`), continuous limestone base, water-table, and modillion cornice.
3. **Main Bar South Courtyard Wall (`Edges E17, E14–E16, E13`, West to East, `X = -16.79 -> +11.32 m`, `28.11 m` Total, `7` Bays):**
   - **Verified `7-bay` (`3 + 1 + 3`) sequence in `S12 (pb 2046 & 2088)` + `S01` sunlit stone dashes:**
     - **`Edge E17` (`X = -16.79 -> -5.05 m`, `11.75 m`):** **3 bays** (`X ≈ -14.3, -10.8, -7.3 m`) — `WIN_SINGLE` (or narrow `1.8 m` paired sash; in `pb 2046` they read as regular `~1.4–1.6 m` wide openings) on F2 and F1, plus `3` basement windows in the limestone base.
     - **Center Courtyard Porch Bay (`Edges E14–E16`, `X = -5.09 -> -1.28 m`, center `X = -3.18 m`):**
       - **1-Story Courtyard Vestibule (`3.77 m` W × `1.59 m` D, `Z = 0.00..3.55 m`, `S01, S02`):** Brick/limestone enclosure with south double doors (`Edge E15`), capped by a **low-pitched terracotta standing-seam metal hipped/gablet roof** (`eave Z ≈ 3.05 m, peak Z ≈ 3.55 m`, matching main roof terracotta in `S01`).
       - **Upper Wall at `Y = -3.78 m` above Porch:** Central staircase/corridor window bay (`WIN_PAIR` on F2 / shifted landing, `S12 pb 2046`).
     - **`Edge E13` (`X = -1.28 -> +11.32 m`, `12.60 m`):** **3 bays** (`X ≈ +1.4, +5.0, +8.6 m`) — symmetrical with `Edge E17` on F2, F1, and Basement (`S01, S12`).
4. **East Wing West Courtyard Wall (`Edge E12`, South to North, `Y = -25.07 -> -4.18 m`, `20.90 m`):**
   - **Estimated from `~4.8 m` East-Wing structural module + `S02` LiDAR wall/window returns (`±1 bay` uncertainty, no close courtyard photo):** **4 bays** (`Y ≈ -21.8, -17.0, -12.2, -7.4 m`) of `WIN_PAIR` (or `WIN_SINGLE` matching courtyard vocabulary) on F2 and F1 over limestone base with `BSMT_ARCH_NARROW` windows, continuous limestone water-table, architrave, and `14.66 m` modillion cornice.
5. **East Wing South End (`Edge E11`, West to East, `X = +10.72 -> +28.10 m`, `17.38 m`):**
   - **Constrained by `S01` (3 sunlit limestone lintel dashes!) + `S11` (OSM entrance node at `X = +25.87, Y = -25.5`):** **3 bays** across `17.38 m` (`X ≈ +13.9, +19.4, +24.9 m`, matching `17.52 m` 3-bay `Edge E09`!): `3 × WIN_PAIR` (or `WIN_SINGLE` outer + `WIN_PAIR` center) on F2 and F1 with crossette-eared stone lintels; in the eastern bay (`X ≈ +25.2 m`) at grade (`Z = 0.00..2.80 m`), a **secondary recessed dark-bronze exit door** in a limestone surround (`S01` walk + `S11` OSM `entrance=yes`), with segmental-arched basement windows under the central/western bays.

---

## 5. Signature Architectural Details & Profiles

1. **Deep Classical Modillion Cornice (`Z = 13.78..14.66 m`, all 2-story faces + North Pediment, `S03, S08, S09`):**
   - Projects **`0.33–0.55 m`** outward from the brick frieze *(keep outer perimeter drip edge within `±0.33 m` of GIS wall ring on outer N/E/S/W bounds if strict `local_bounds_m` parity is desired, or `0.50 m` with heavy shadow line)*.
   - **Profile from bottom to top (`2.18 m` total entablature `12.48..14.66 m`):** Limestone architrave (`12.48..12.90 m`, `0.42 m` H, `+0.08 m` proud) -> red-brick frieze (`12.90..13.78 m`, `0.88 m` H = `13` brick courses) -> lower bed-molding + **projecting square console modillions** (`13.78..14.08 m`, blocks **`0.30 m` W × `0.24 m` H × `0.32 m` D at `0.60 m` on-center**, verified in `S03` at `21.2 px/m` and `S09` at `42.4 px/m`) -> corona fascia + cyma gutter molding (`14.08..14.66 m`), painted/finished in warm pale limestone-gray (`S08, S09`).
2. **Crossette-Eared Limestone Window Heads (`S07, S08, S09`):**
   - Defining signature of AGAD! Do **not** use plain rectangular lintel bars: every F1 and F2 rectangular window has **two L-shaped Indiana limestone corner crossette blocks** (stepping outward `0.18 m` beyond jambs and dropping `0.24 m` down) plus a **projecting central trapezoidal limestone keystone** (`+0.05 m` proud), with dark-red brick flat-arch segments between the stone blocks!
3. **Raised Limestone Ashlar Basement & Water-Table (`Z = 0.00..3.15 m`, `S04, S07, S08, S09`):**
   - Coursed smooth Indiana limestone ashlar (`~0.35 m` course height, subtle horizontal rustication joints) projecting **`+0.08 m`** proud of the upper brick wall plane, punctuated by recessed dark-brick spandrel rectangles (`-0.06 m` inset) and deep-set (`-0.22 m`) segmental-arched basement windows with tall stone keystones, capped by a multi-stepped molded limestone water-table (`2.65..3.15 m`).

---

## 6. Facade-Specific Material & Color Map (Compared Across `S03–S09`)

*(Photographic color descriptions below compare sunlit `S03, S04, S08` against overcast neutral daylight `S06` and shaded `S07, S09`; values are uncalibrated visual target ranges for procedural shaders, not spectrometer measurements.)*

| Element | Material & Surface Structure | Daylight / Overcast Color Behavior & Procedural Shader Guidance | Supporting Sources |
| :--- | :--- | :--- | :--- |
| **Upper Wall Field & Pilasters** | Wire-cut / pressed **dark red-brown clay brick** in running bond with dark/weathered mortar joints (`~65 mm` course height). | Deeper, browner, and more muted than bright modern orange-red brick: reads **deep russet / dark maroon-brown** (`linear RGB ~0.14, 0.055, 0.042` / `sRGB #6B3A31`–`#7A4338`) with subtle brick-to-brick tonal variation (warm plum-brown to dark terracotta), roughness `~0.82`. Same brick tone on post-1978 East Wing extension (`S08`). | `S06` (overcast), `S07` (close), `S08` (2024 sun), `S09` |
| **Recessed Base Spandrel Panels** | Darker vitrified/header-toned **chocolate-maroon brick** inset panels in limestone base. | Visibly **15–20% darker** than main upper brick field (`sRGB #4E2B26`), creating crisp dark rectangles against the pale limestone ashlar (`S07, S08`). | `S04, S06, S07, S08` |
| **Raised Base, Portal, Crossettes & Bands** | **Indiana Oolitic Limestone** (smooth ashlar blocks, carved capitals, keystones, steps, coping). | **Warm pale buff-cream / light gray-beige** (`sRGB #CEC7B8` in sun, `#B5AEA0` overcast), with subtle horizontal soot/rain streaking below the `3.05 m` water-table drip edge and basement sills (`S07, S08`). Roughness `~0.72`. | `S04, S06, S07, S08, S09` |
| **Modillion Cornice & Pediment Trim** | **Painted galvanized/zinc sheet-metal** classical modillion cornice & raking pediment moldings (`S09` close-up shows sheet-metal seams and weathered gray paint patina — **not** carved limestone). | **Cool medium-light weathered zinc / slate-putty gray** (`sRGB #9C9FA6`–`#A6AAB0`, `metallic ~0.20`, `roughness ~0.42`): under neutral overcast light (`S06`, `RGB 88,95,110` vs architrave `150,142,143`) and north shade (`S03`, `RGB 58,61,62` vs architrave `88,92,86`) it reads **~30% darker and cooler/bluer** than warm buff limestone, while catching bright sky specular highlights (`RGB 178,190,203` in `S09`) on upward moldings. | `S03, S06, S08, S09` |
| **Hipped Roof & S Courtyard Porch** | **Standing-seam coated metal panels** (`~0.42 m` seam pitch, `~35 mm` raised vertical ribs, ridge/hip caps). | **Muted terracotta / salmon-clay red** (`sRGB #B86B58` sunlit in `S03, S09`; `#9E5A49` oblique `S08`), semi-matte architectural fluoropolymer finish (roughness `~0.48`, slight metallic/specular sheen — **not** rough clay tiles!). | `S01, S03, S08, S09` |
| **West Wing 1-Story Terrace Deck** | Flat **dark-gray single-ply / modified bitumen membrane** (`Edges E20–E22`). | Matte charcoal-gray (`sRGB #484A4D`, roughness `~0.88`) inside buff Indiana limestone coping (`S01`). | `S01` |
| **Window Sash, Mullions & Doors** | **Dark bronze / matte charcoal-black** anodized aluminum frames (`S07, S09`). | Very dark warm bronze-black (`sRGB #232120`, roughness `~0.38`, metallic `~0.6`). North handrails (`3` lines) are **brushed silver aluminum** (`sRGB #B8BCC0`, metallic `~0.85`, `S04, S09`). | `S04, S07, S08, S09` |
| **Glazing & Interior Backing** | Clear/low-E **blue-gray reflective insulated glass** (`IOR 1.52`, low roughness `~0.04`). | Reflects sky/trees at oblique angles (`S07, S08`) while transmitting faint interior room depth and **off-white / cream interior roller blinds** pulled to varied heights (`S04, S07, S08`). | `S04, S07, S08, S09` |

---

## 7. Evidence-Led Construction Brief for Modeler

1. **Preserve Exact GIS Footprint & Origin (`FID 267`):** Keep all 24 base wall vertices aligned to `ring_local_xy` at `Z = 0.00 m` (`min_z = 0.00 m` strict so `SP_Ground` never drops!). Keep cornice horizontal overhang conservative (`~0.32 m` on outer N/E/S/W faces, matching `buildings.json` `local_bounds_m` `[-34.49, 29.59] × [-28.78, 16.89]`, and keep North stair within `Y <= 16.88 m`).
2. **Split Massing into 3 Height Volumes:**
   - **Main 2-Story + Raised-Basement U-Building (`Z = 0.00..14.66 m` eave, `21.05–21.28 m` `38.1°` hipped standing-seam roof):** Covers North Bar (`E01–E09`), full `40.31 m` East Wing (`E10–E12`), and West Wing north of `Y = -9.45 m` (`E00, E01, E18, E19, E23`).
   - **West Wing 1-Story South Terrace (`E20–E22`, `Z = 0.00..3.54 m`):** Limestone ashlar walls, `3.43 m` dark membrane flat deck, `3.54 m` stone parapet coping, 3 south openings (center door at `X = -25.64 m`).
   - **South Courtyard 1-Story Central Porch (`E14–E16`, `Z = 0.00..3.55 m`):** Brick/stone vestibule with south double doors and `3.05..3.55 m` terracotta standing-seam hipped/gablet roof.
3. **Model Real 3D Depth & Signature Ornament:** Recessed window reveals (`0.18 m`), `1-over-1` dark bronze sash + meeting rails, 3-piece crossette-eared stone lintels, recessed dark-brick basement panels (`-0.06 m`), segmental-arched basement windows + keystones, giant brick pilasters (`+0.10 m`) + stone capitals, 3D modillion cornice brackets (`~0.45 m` spacing), North `1908` columned portal + `3×3` arched 2nd-floor window + `21.4°` raking pediment + 8-riser stone stair, and East `3×5` stacked-glass accessible storefront (`AGAD3`) + shifted stair window.
4. **Glazing Support Slabs (Exterior-Only Rule 1.6):** Place clean interior floor slabs + simple ceilings at `Z = 2.50 m` (`F01`), `Z = 7.53 m` (`F02`), and `Z = 12.48 m` (`Attic`), **cutting stairwell voids back (`~3.5 m` deep) behind North center (`X = -4.5..+0.5`), East `Bay E2` (`Y = +2.5..+6.2`), and West `Bay W2` (`Y = +4.2..+7.8`)** so no slab ever cuts across the tall `AGAD3` storefront or half-level staircase windows! Add varied cream/white roller blinds behind selected office windows.

---

## 8. Specific Gap and Conflict Register

| Gap / Feature | Affected Face / Level | Why Current Evidence Is Limited & Sources Tried | What Would Resolve It | Modeling Impact & Chosen Default |
| :--- | :--- | :--- | :--- | :--- |
| **Contemporary ground-level close-up of South Courtyard & East Wing W wall (`E12–E18`)** | `E12, E13–E17, E18` (Floors B, 1, 2) | Searched Purdue websites, Wikimedia Commons, Flickr, e-Archives (`2000–2024`), OEP/BEP, and drone blogs; courtyard parking lot is utilitarian and unphotographed in public press. Resolved overall bay counts (`3+1+3` on `E13–E17`, `4` single bays on W wing S wall, `3` bays on 1-story terrace) via `1925/1978` oblique aerials (`S12`), `2023` 3-inch ortho sunlit lintels (`S01`), and `2018` LiDAR (`S02`). | Contemporary courtyard ground photos or Purdue Facilities CAD elevations. | **Low–Moderate** (rear courtyard views): `E13–E17` (`7` bays) and W wing S (`4` bays) counts are photo-backed (`S12` + `S01`); `E12` (`4` bays) and `E18` (`1` bay) follow exact structural bay spacing and matching 1908/extension brick-and-crossette vocabulary. |
| **Contemporary ground-level close-up of West Facade (`E00`)** | `E00` (`Bays W1–W5`) | Full 5-bay layout (`W1` paired, `W2` W door + shifted stair window, `W3–W5` three single windows) is 100% clear in 4 historic photos (`S10 pb 2862, 79, 80, 1313`), and 2023 ortho + OSM confirm the `W2` entrance plaza remains active (`S01, S11`). No post-2000 close ground photo between Pfendler and AGAD was publicly posted. | Contemporary photo from Pfendler/Whistler walk looking east. | **Low:** Architecture on N and E faces (`S03–S09`) remained 100% faithful to 1908 masonry openings with dark-bronze `1-over-1` sash replacements; applying the verified `pb 2862` 5-bay masonry layout with modern dark-bronze sash is strongly supported. |
| **Exact construction year of post-1978 East Wing 3-bay south extension** | `E10` south (`Bays E6–E8`), `E11`, `E12` south | Bounded to **after Nov. 1978** (`S12 pb 2088`) and **before 2013/2018** (`S09, S02`); digitized BOT minutes in e-Archives end in 1978. | Post-1978 Purdue capital project records. | **Zero geometric impact:** 2024 photo `S08`, 2023 ortho `S01`, and 2018 LiDAR `S02` directly show its present-day built form, 3-bay count, matching cornice, and roof height. |

---

## 9. Interior Evidence Presence Note (Exterior-Only Scope, Brief 1.6)

Per `AGENT_BRIEF.md` section 1.6, interior research and modeling are **out of scope**. For campus inventory tracking, public interior evidence consists only of:
- **Purdue BEP text (`S10`, `purdue.edu/operations/emergency-preparedness/agad/`):** Documents 4 levels (**Basement**, **1st Floor**, **2nd Floor**, and restricted storage **Attic** with Rooms `304, 308`), **3 staircases** (east, middle, west — matching `Bay E2`, `North/South center`, and `Bay W2`!), 1 elevator, Room `213` restroom, and Basement Room `14` corridor. Official BEP evacuation floor plans require Purdue career-account login (not accessed).
- **Departmental directories & `pbuildings/128`:** Name Room `11` (Ground/Basement Employment Center), Room `105/109/114` (Dean's/Admin suites, 1st floor), Room `121` (Hageman Center / Office of Academic Programs, 1st floor), and historic `pbuildings/128` looking north through the 2nd-floor central `3×3` arched window. First-pass asset had **no interior** (`none`, hollow shell of 6 exterior objects).
