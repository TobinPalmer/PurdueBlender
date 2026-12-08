# Windsor Halls (`massing_windsor_halls_80aeb51`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 102 · **Stable ID:** `massing_windsor_halls_80aeb51` · **Second-pass owner:** Rossen
- **Mode:** `exterior_only` (`AGENT_BRIEF.md` §1.6 & `SESSION_2026-12-08.md` §A/§C)
- **Official Purdue GIS identity (`BuildingShapesZip4`, `FIDs 63–66`):**
  - **`FID 63` (`WARN`):** **Martha E. & Eugene K. Warren Residence Hall** (`Bldg #1271`, `4000-WHFS-1271`), **203 N. Russell Street**, West Lafayette, IN 47906-4240.
  - **`FID 64` (`WOOD`):** **Elizabeth G. & William R. Wood Residence Hall** (`Bldg #1279`, `4000-WHFS-1279`), **205 N. Russell Street**, West Lafayette, IN 47906-4241 (houses the Windsor Halls Main Office, Room 147 / 131).
  - **`FID 65` (`VAWT`):** **Everett B. Vawter Residence Hall** (`Bldg #1257`, `4000-WHFS-1257`), **211 N. Russell Street**, West Lafayette, IN 47906-4238.
  - **`FID 66` (`WDC`):** **Windsor Dining Court** (`Bldg #1271`, `WDC`), **203 / 205 N. Russell Street**, West Lafayette, IN 47906.
- **Dossier date:** 2026-12-08 · **Status:** Construction-ready exterior dossier with explicit `Measured` vs. `Photo-calibrated` vs. `Estimated` classifications and a bounded gap register (§8).
- **Companion files:** [coverage_matrix.md](coverage_matrix.md), [viewpoint_log.json](viewpoint_log.json), [discrepancy_checklist.md](discrepancy_checklist.md), [research_report.md](research_report.md), and [reference_index.json](../../../../audit/massing_windsor_halls_80aeb51/second_pass/reference_index.json) (`S01`–`S18`).

---

## 1. Identity, Multi-Era Chronology, Asset Boundaries, and Coordinate Frame

### 1.1 Architectural & Renovation Chronology (`S01–S18`)
Windsor Residence Halls (originally the **Women's Residence Halls**) was designed in a cohesive **English Tudor Revival / Collegiate Gothic** idiom by Lafayette architect **Walter Scholer Sr. (Scholer Corporation)** in warm red-brown wire-cut brick, carved Bedford Indiana limestone, diamond-leaded casement windows, and steep **`48.05°` (`13.35:12`)** weathered charcoal-brown slate roofs (`S04–S14, S18`):

1. **1934 & 1937 Southern Predecessors (Excluded Separate Assets — `S01, S02b, S18`):**
   - **Ophelia Duhme Hall (`FID 278`, `DUHM`, 209 N. Russell St):** Opened **1934** as *Women's Residence Hall South* (`massing_duhme_ophelia_residence_hall_1bb4e9c`).
   - **Frances M. Shealy Hall (`FID 277`, `SHLY`, 207 N. Russell St):** Opened **1937** as *Women's Residence Hall North / Unit B* (`massing_shealy_frances_m_residence_hall_a210e50`).
   - **Boundary Rule:** Both `FID 277` and `FID 278` are separate manifest assets and **must NEVER be duplicated inside `massing_windsor_halls_80aeb51`**.

2. **1939 Construction of Wood Hall (`FID 64`, `WOOD` — `S04, S07–S09, S14, S18`):**
   - Opened **1939** as *Women's Residence Hall West* ("C" Hall; renamed **1969** for Elizabeth G. & William R. Wood).
   - **Plan & Form:** An asymmetric C-shaped chevron on the west side of the complex (`50,000 sq ft`), opening **East** onto the central circular fountain plaza (`Tired Boy` bronze fountain sculpture). Its central N–S spine (`D08–D12` West / `D34–D40` East) is flanked by a **`45°` NE arm** (`D01–D07` / `D43–D61`) connecting to `FID 66`, a **`45°` SE arm** (`D13` / `D24–D33`), and an attached **1-story flat-roofed SW lower wing** (`D14–D20`, dark EPDM membrane at `Z = +2.01 m` with white-coped parapet `+2.57 m` and SE vestibule `D16–D18`).

3. **1951 Construction of Warren Hall (`FID 63`, `WARN`), Vawter Hall (`FID 65`, `VAWT`), & Original Dining Connector (`S10–S15, S18`):**
   - Opened **1951** as *Women's Residence Halls D and E* (later named for Martha E. & Eugene K. Warren and Everett B. Vawter), completing the five-hall ensemble (`S14` 1952 aerial).
   - **Opposing Courtyard Chevrons & Straight Lobby Axis:** `WARN` (`40,100 sq ft`, opening **North**) and `VAWT` (opening **South**, with a **1-story NW accessible vestibule/bay `VAWT7` at `V48–V50`**) face each other across an enclosed inner courtyard (`curved brick east garden wall with wrought-iron scroll gate & lantern` between `V18` and `W41`, `S14–S15`). As documented by Purdue Archives (`S18`), the main N–S lobby doors of **Duhme, Shealy, Warren (`W19` South / `W50` North), and Vawter (`V10` South / `V36` North)** align along a single straight N–S axis (`local X ≈ +21.8 to +22.5 m`).

4. **2005 Windsor Dining Court Transformation (`FID 66`, `WDC` — `S01–S03, S14, S16, S18`):**
   - **Architect:** **Scholer Corporation** (foodservice design by Ricca Newmark; `$10,000,000`, `38,000 sq ft`, `500` seats, completed **August 2005**, *American School & University* Outstanding Design Award).
   - **Exterior Transformation (Reconciling `1952 S14` vs. `2023 S01–S03` & `2005 S16`):** Replaced/expanded the 1951 1-story west service bar (`S14`) eastward into the Vawter–Warren courtyard (`to X = +20.4 m`) and added three distinct exterior elements:
     1. **North, South & West Flat Concrete/Paver Terrace Roof Decks** over the expanded dining hall at **`Z = +2.12 m`** (`parapet coping +2.45 m`), abutting the lower inner walls of Vawter (`V01–V09`) and Warren (`W51–W59`) while leaving their Floors 2–4 fully exposed above the deck.
     2. **Central Steep `48.0°` E–W Slate Gable Pavilion (`X = [-9.94, +20.08] m`, `Y = [19.72, 35.58] m`):** Matches the historic halls' `48.0°` slate pitch, peaking along `Y = +27.85 m` at **`Z = +9.83 to +11.09 m`** on its East and West ends, with a **recessed flat rooftop HVAC well (`Z = +5.72 m`)** concealed inside the center of the ridge (`X = [-10.0, +9.0] m`, `Y = [24.5, 31.2] m`).
     3. **1-Story Slate-Gabled NW Public Entrance Vestibule (`C44–C47`) & `'WINDSOR DINING'` Wrought-Iron Brick-Pier Archway (`S16`):** Faces north toward the Russell/Third St parking walk alongside Vawter's `VAWT7` vestibule, while the **East Courtyard Glazed Dining Wall (`C15–C29`, doors `WDC1` & `WDC3`)** opens onto the sunken oval courtyard between Warren and Vawter.

5. **2008–2013 Historic Residence Hall Renovations (`S04–S07, S18`):**
   - Five-phase preservation campaign (Phase 1 Wood Hall `$10.5M` by **RGCollaborative**, c. 2008–2009; Phase 4 Warren Hall `$6.8M` by **A2SO4 Architecture / Scholer**, completed **08/2011**; infrastructure upgrades on Vawter) meticulously preserved all historic exterior brickwork, limestone oriels/trim, diamond-leaded casement divisions, copper bay roofs, and slate silhouettes, while converting the central asphalt turnaround drive (`S08, S10`) into a decorative **pedestrian paver plaza** (`S01, S04, S05`).

### 1.2 Campus Context, Coordinate Frame & `sp_render.py` Ground Datum Rule
- **Neighbors (`S01, S02b, S17, S18`):**
  - **North** across W. Third Street (`local Y > +78 m`): Krach Leadership Center (`KRCH`).
  - **East** across the N–S walkway (`local X > +65 m`): Duhme/Windsor East Lawn & Honors College and Residences North (`HCRN`).
  - **South** (`local Y < -37.7 m`): Excluded Windsor sisters Shealy Hall (`FID 277`) and Duhme Hall (`FID 278`).
  - **West** across N. Russell Street (`local X < -75 m`): Windsor surface parking lots and Meredith / First Street Towers corridor.
- **Local Coordinate Frame (`modular/manifest.json` & `AGENT_BRIEF.md` §5):**
  - `kind = "detailed"`, `collection = "Asset_massing_windsor_halls_80aeb51"`, `scene = "Building_massing_windsor_halls_80aeb51"`, `placement_origin_xy_m = [-617.8, -96.6]`.
  - Conversion from WGS84 `(lon, lat)`: `campus_X = (lon + 86.9137) * 111412.84 * cos(radians(40.4274))`, `campus_Y = (lat - 40.4274) * 111040.0`; **`local_X = campus_X + 617.8`**, **`local_Y = campus_Y + 96.6`**.
  - Parent **every** object in `Asset_massing_windsor_halls_80aeb51` under a single identity-transform empty named **`AssetRoot`**.
- **CRITICAL `sp_render.py` Ground Rule (`AGENT_BRIEF.md` §1.5/§1.6):**
  - `sp_render.py` places `SP_Ground` at `min_z` of all geometry in the collection. Baseline R4 put `FID 66` at `z = -2.80 m`, dropping `SP_Ground` by `2.80 m` and floating `FIDs 63–65` on tall plinths.
  - **Rule for Second-Pass Model:** Set **`Z = 0.000 m`** to the measured 15 m-perimeter bare-earth LiDAR median **`g_ref = 190.324 m` NAVD88 (`624.42 ft`)**, and **terminate all exterior brick/stone plinths, stairs, and `FID 66` walls cleanly at `Z = 0.000 m`** (`min_z >= 0.000 m`; never model subgrade basement walls or sunken courtyard pits below `Z = 0.000 m`).

---

## 2. Exterior Walk-Around & Viewpoint Summary (`VP-01`–`VP-14`)

Fourteen distinct camera/sensor positions ([viewpoint_log.json](viewpoint_log.json), excluding 6 catalog/crop duplicates) establish multi-angle exterior geometry:
- **Wood Hall (`FID 64`) East Courtyard & Central Bay (`VP-01 / S04`, `VP-03 / S06`, `VP-04 / S07`, `VP-05 / S08–S09`):** Five views ranging from `22 m` architectural close-up (`S07`) to `68 m` overcast panorama (`S06`) resolve every stone molding of Wood's `2+3+2` 7-light central bay and the **asymmetric inner wings** (`SE arm D25–D33` exterior-shoulder chimney turret vs. `NE arm D43–D58` 1-story faceted limestone bay + circular-oculus cross-gable).
- **Warren Hall (`FID 63`) Outer SW, South & SE Elevations (`VP-02 / S05`, `VP-06 / S10`, `VP-07 / S11`, `VP-08 / S12`):** `S10` + `S11` (looking NNE) and `S12` (leaf-off winter looking NW — *archival metadata mislabel corrected from Vawter to Warren via the South Gable 2F–3F stone oriel and SW copper bay edge*) + `S05` (`W41` SE gable end) provide **100% bay-by-bay ground photo coverage** of Warren's outer perimeter from `W03` through `W41`.
- **Vawter Hall (`FID 65`) North Gable, NW `VAWT7` Vestibule & SE Gate (`VP-09 / S13`, `VP-11 / S15`, `VP-12 / S16`, `VP-13 / S17`):** `S13` (`3008×1990` frontal) + `S17` (`2025` check) resolve `V36` North Gable; `S16` resolves the 1-story `VAWT7` (`V48–V50`) brick plinth and bay window; `S15` resolves `V18` SE gable end and the curved east courtyard gate.
- **Inner Courtyards & NE Outer Wing Aerial (`VP-10 / S14`):** The `1952` elevated East oblique aerial resolves **every bay** of Vawter's inner South courtyard (`V01–V17`), Warren's inner North courtyard (`W42–W59`), Vawter's NE outer wing (`V19–V35` including `V28` 2-story oriel), and Wood's NE gable end (`D59`).
- **2023 Leaf-Off 3-Inch Orthophotos & 2018 3DEP QL2 LiDAR (`VP-14 / S01–S03`):** Lock exact horizontal vertices, `48.05°` roof planes, all 13 brick chimneys, Wood's 1F SW flat wing (`D14–D20`), and Windsor Dining Court's 2005 E–W slate gable, HVAC well, and `+2.12 m` terrace decks.

---

## 3. GIS Footprint Decomposition & 2018 3DEP LiDAR Massing Constraints

### 3.1 Component Summary & Measured LiDAR Elevations (`Measured — S01, S02, S03, S18`)
All local XY in meters relative to `placement_origin_xy_m = (-617.8, -96.6)`; all `Z` in meters relative to **`Z = 0.000 m` = `g_ref = 190.324 m` NAVD88 (`624.42 ft`)** (with natural local terrain offsets noted for reference, while keeping model `min_z = 0.000 m`):

| Component | GIS `FID` & Vertices | Local XY Bounds (m) & Planar Area | Wing Widths (m) | Natural Grade vs `g_ref` | Measured Roof / Deck / Ridge `Z` above `Z = 0.000 m` (`190.324 m` NAVD88) |
|---|:---:|---|---|:---:|---|
| **Warren Hall (`WARN`, 1951)** | `FID 63` (`63` CCW verts `W00..W62`) | `X=[-11.483, +55.730]`, `Y=[-13.619, +21.412]` (`1,049.87 m²`) | NW & NE arms: **`11.28 m`** (`37.0'`); S–N spine (`W19–W50`): **`13.31 m`** | `-0.01 m` (`190.32` NAVD; S plaza `+0.12 m`) | **Main Eave:** `Z = +11.45 m` (`parapets +12.08–+12.62 m`). **`48.05°` Slate Ridges:** **`Z = +17.69..+17.75 m`**. **3 Brick Chimneys:** `(44.35, 3.84)` **`+18.36 m`**, `(2.29, 4.46)` **`+18.24 m`**, `(29.40, -11.51)` **`+18.03 m`**. |
| **Vawter Hall (`VAWT`, 1951)** | `FID 65` (`57` CCW verts `V00..V56`) | `X=[-11.640, +55.628]`, `Y=[+36.103, +71.134]` (`1,077.01 m²`) | NW & NE arms: **`11.27 m`** (`37.0'`); N–S spine (`V10–V36`): **`13.32 m`** | `-0.46 m` (`189.86` NAVD; N Third St `-0.43 m`) | **Main Eave:** `Z = +11.45 m` (`parapets +12.13–+12.93 m`). **`48.02°` Slate Ridges:** **`Z = +17.70..+17.76 m`**. **`VAWT7` 1F NW Vestibule (`V48–V50`):** flat/parapet top **`Z = +4.28 m`**. **4 Chimneys/Peaks:** `(22.66, 70.35)` `+19.06 m`, `(44.38, 52.73)` **`+18.55 m`**, `(2.18, 51.35)` **`+18.17 m`**, `(28.96, 67.52)` **`+18.10 m`**. |
| **Wood Hall (`WOOD`, 1939)** | `FID 64` (`62` CCW verts `D00..D61`) | `X=[-55.728, -20.084]`, `Y=[-71.774, +15.564]` (`1,352.55 m²`) | SE arm: **`11.27 m`**; NE arm: **`13.31 m`**; Central W–E spine: **`13.64 m`** (`+1.69 m` E bay) | `+0.39 m` E (`190.71` NAVD), `+0.26 m` W | **Main Eave:** `Z = +11.46 m` (`parapets +12.31 m`). **`48.10°` Slate Ridges:** **`Z = +17.70..+17.78 m`**. **1F SW Flat Wing (`D14–D20`):** dark EPDM deck **`Z = +2.01 m`**, white coping & SE vestibule **`Z = +2.57 m`**. **5 Brick Chimneys:** `(-33.35, -42.29)` **`+19.14 m`**, `(-28.03, 1.13)` **`+18.43 m`**, `(-32.34, -3.24)` **`+18.37 m`**, `(-43.72, -18.65)` **`+18.35 m`**, `(-41.33, -24.35)` finial `+19.21 m`. |
| **Windsor Dining Court (`WDC`, 2005)** | `FID 66` (`51` CCW verts `C00..C50`) | `X=[-32.410, +20.414]`, `Y=[+4.490, +51.336]` (`1,427.19 m²`) | E–W Gable Pavilion: `X=[-9.94, +20.08]` (`30.0 m`), `Y=[19.72, 35.58]` (`15.9 m` span) | E court `-0.58 m` (`p10 -1.24 m`), SW ramp `-1.81 m` | **N, S & W Flat Concrete Plaza Decks (`2,409` pts):** **`Z = +2.12 m`** (`coping +2.45 m`). **Central `48.0°` E–W Slate Gable:** ridge along `Y = +27.85 m` peaking at **`Z = +9.83 m`** (`+11.09 m` W finial), with **recessed central HVAC well** (`X=[-10.0, +9.0], Y=[24.5, 31.2]`) at **`Z = +5.72 m`**. **NW 1F Slate Vestibule (`C44–C47`):** eave `Z = +2.55 m`, hip/gable peak `Z ≈ +4.6 m`. |

### 3.2 Fitted 3D LiDAR Roof Plane Parameters (`Measured — S03`)
Across all `13,273` non-ground elevated returns inside `FIDs 63–66`, RANSAC + least-squares fitting confirms Walter Scholer's **single canonical roof pitch of `48.0°–48.2°` (`13.35 : 12`, `tan θ = 1.112`)** (`RMSE = 0.051–0.080 m`):
- **Vawter (`FID 65`):** `NW outer slope` (`dip 314.7°`, `48.11°`, `n=429`, `RMSE=0.061 m`); `NE outer slope` (`dip 44.7°`, `48.07°`, `n=385`, `RMSE=0.053 m`); `SW inner slope` (`dip 224.7°`, `48.01°`, `n=332`, `RMSE=0.063 m`); `SE inner slope` (`dip 134.6°`, `47.87°`, `n=257`, `RMSE=0.072 m`). Ridge centerline runs continuously from `SW gable V00 mid (-7.59, +40.03)` → `NW/Central knuckle (+17.2, +64.4)` → `NE/Central knuckle (+26.5, +64.4)` → `SE gable V18 mid (+51.64, +40.34)` at **`Z = +17.73 m`**.
- **Warren (`FID 63`):** Mirror-twin across `Y ≈ +28.8 m`: `SW outer slope` (`dip 224.7°`, `48.10°`, `n=352`, `RMSE=0.060 m`); `SE outer slope` (`dip 134.8°`, `48.19°`, `n=267`, `RMSE=0.068 m`); `NE inner slope` (`dip 44.7°`, `48.02°`, `n=332`, `RMSE=0.058 m`); `NW inner slope` (`dip 314.7°`, `47.94°`, `n=373`, `RMSE=0.063 m`). Ridge centerline runs from `NW gable W60 mid (-7.52, +17.14)` → `(+17.5, -6.9)` → `(+26.8, -6.9)` → `SE gable W41 mid (+51.73, +17.45)` at **`Z = +17.72 m`**.
- **Wood (`FID 64`):** `NE arm slopes` (`dip 314.7° / 134.7°`, `47.95° / 48.13°`, `RMSE=0.065–0.080 m`); `Central W–E spine slopes` (`dip 269.8° W / 89.8° E`, `48.12° / 49.6°`, `RMSE=0.053–0.075 m`); `SE arm slopes` (`dip 224.7° / 44.6°`, `48.29° / 48.07°`, `RMSE=0.057–0.066 m`). Ridge centerline runs from `NE gable D59 mid (-25.36, +10.65)` → `(-48.6, -12.6)` → `(-48.6, -35.8)` → `SE gable D24 mid (-24.05, -58.18)` at **`Z = +17.74 m`**.
- **Windsor Dining Court (`FID 66`):** Flat terrace deck plane (`slope 0.36°`, `n=2,409`, `RMSE=0.051 m`, **`Z = +2.12 m`**); Central E–W gable **North slope** (`dip 359.7°`, **`47.91°`**, `n=373`, `RMSE=0.069 m`) and **South slope** (`dip 179.8°`, **`48.25°`**, `n=183`, `RMSE=0.064 m`) meeting along `Y = +27.85 m` (`Z = +9.83 m`), truncated over `X = [-10.0, +9.0] m` at **`Z = +5.72 m`** (`slope 1.04°`, `n=124`, `RMSE=0.060 m`) for the rooftop mechanical well.

### 3.3 Calibrated Vertical Floor & Fenestration Elevation Schedule (`Measured + Photo-Calibrated — S03, S04, S07, S10, S13, S18`)
Cross-checked between Purdue GIS floor attributes (`F01 = +4.0 ft` above grade on `SHLY/DUHM`, `F01→F02 = 11.9 ft = 3.63 m`, `F02→F03 = 10.1 ft = 3.08 m`, `F03→F04 = 10.1 ft = 3.08 m`, `R = 53.0 ft = 16.15 m` above `F01`), LiDAR eaves/ridges (`S03`), and pixel-calibrated elevations (`S04, S07, S10, S13`):

| Architectural Datum (`FIDs 63, 64, 65`) | Model `Z` (m above `Z=0.000 m`) | Basis & Construction Notes |
|---|:---:|---|
| **Model Ground / Plinth Termination (`sp_render` datum)** | **`0.00 m`** | `190.324 m` NAVD88 (`min_z >= 0.00 m` strictly enforced across all 4 components) |
| **Basement Window Sill → Head** (in brick plinth) | **`+0.18 m` → `+0.92 m`** | `0.74 m` H rectangular openings in flush `0.12 m` limestone surrounds (`S08, S10, S11, S13`) |
| **Continuous Limestone Water-Table Sill Band** | **`+1.00 m` → `+1.12 m`** | **Sole** continuous horizontal stone belt wrapping the halls (`S04, S07, S10, S13`; **no upper floor belts!**) |
| **Floor 1 Slab (`F01`)** | **`+1.22 m`** (`+4.0 ft`) | Raised main lobby/lounge floor (`3–6` exterior steps at main portals) |
| **Floor 1 Window Sill → Transom Bar → Head** | **`+1.85` → `+3.55` → `+4.25 m`** | **`2.40 m` tall** transomed openings (`1.58 m` lower casement + `0.12 m` stone transom bar + `0.70 m` transom) |
| **Wood 1F SW Wing Deck (`+2.01m`) / `WDC` Plaza Deck (`+2.12m`)** | **`+2.01 m` / `+2.12 m`** | Measured `S03` LiDAR (`parapet copings +2.57 m` on Wood SW, `+2.45 m` on `WDC`) |
| **Vawter `VAWT7` 1F NW Vestibule Roof (`V48–V50`)** | **`+4.28 m`** | Measured `S03` LiDAR (`n=108`) + `S16` brick plinth & stone bay top |
| **Floor 2 Slab (`F02`, `+11.9 ft` above `F01`)** | **`+4.85 m`** | GIS `F02 = 11.9 ft` (`3.63 m` story height for tall F1 public lounges) |
| **Floor 2 Window Sill → Head** (no transom) | **`+5.55 m` → `+7.30 m`** | **`1.75 m` tall** paired casements in eared limestone surrounds (`S04, S07, S10, S13`) |
| **Floor 3 Slab (`F03`, `+10.1 ft` above `F02`)** | **`+7.93 m`** | GIS `F03 = 22.0 ft` above `F01` (`3.08 m` typical residential story) |
| **Floor 3 Window Sill → Head** (eave / dormer / parapet bays) | **`+8.63 m` → `+10.38 m`** | **`1.75 m` tall** paired casements; wall-dormer gable peaks rise to **`+11.95 m`** |
| **Floor 4 Attic Slab (`F04`) & Sloped Gutter Eave** | **`+11.01 m` / `+11.45 m`** | GIS `F04 = 32.1 ft` above `F01`; crenellated stone parapets reach **`+12.10–+12.62 m`** |
| **Floor 4 Gable-End / Cross-Gable Window Sill → Head** | **`+11.70 m` → `+13.35 m`** | **`1.65 m` tall** casements (or `Ø 0.85 m` stone oculus on Wood NE cross-gable, `S04`) |
| **Main `48.05°` Slate Roof Ridges (`FIDs 63, 64, 65`)** | **`+17.70 m` – `+17.76 m`** | Measured `S03` LiDAR; gable stone finials `+18.1–+18.4 m`; brick chimneys **`+18.03–+19.14 m`** |

---

## 4. Per-Face & Per-Floor Opening Schedules (`FIDs 63, 65, 64, 66`)

### 4.1 Standardized Walter Scholer Tudor Window & Opening Types (`Photo-Calibrated — S04, S07, S08, S10, S12, S13, S14`)
All masonry openings recess **`0.13–0.16 m`** into the brick plane and are framed by **stepped/eared Bedford Indiana limestone surrounds** (`0.14 m` jamb/head width, `+0.035 m` proud of brick, `0.11 m` × `+0.07 m` projecting limestone sill; eared quoin tabs extend `0.10 m` horizontally at top/mid-height). Frames/sashes are dark charcoal-bronze (`#171713`), subdivided by fine diamond-leaded or `2×3` dark muntins:

- **`T1` — Standard Floor 1 Paired Transomed Casement (`1.52 m` W × `2.40 m` H, `Z = +1.85..+4.25 m`):** Divided by a `0.13 m` central vertical limestone mullion and a `0.12 m` horizontal limestone transom bar (`Z = +3.55 m`) into **2 tall lower casements** (`0.63 × 1.58 m` each) + **2 upper square transom lights** (`0.63 × 0.58 m` each).
- **`T1-3` / `T1-4` — Wide Floor 1 Lounge Transomed Casement (`2.25 m` W [3-light] or `2.95 m` W [4-light] × `2.40 m` H):** Same sill/transom/head datums as `T1`, with `2` or `3` vertical stone mullions (`S12, S13`).
- **`T1-1` — Single Narrow Floor 1 Transomed Casement (`0.82 m` W × `2.40 m` H):** Single casement + single transom (`flanking portals & knuckle corners`, `S07, S10`).
- **`T2` — Standard Floor 2 / Floor 3 Paired Casement (`1.52 m` W × `1.75 m` H; F2 `Z = +5.55..+7.30 m`, F3 `Z = +8.63..+10.38 m`):** 2 casement lights (`0.63 × 1.63 m` each) separated by a `0.13 m` central stone mullion (`no transom`).
- **`T2-1` — Single Narrow Floor 2 / Floor 3 Casement (`0.80 m` W × `1.75 m` H):** Single light in stone surround (`knuckle corners & wing tips`, `S10, S12`).
- **`T3` — Wall-Dormer Floor 3 Paired Casement (`1.52 m` W × `1.75 m` H, `Z = +8.63..+10.38 m`):** `T2` set inside a flush brick wall-dormer breaking upward through the `+11.45 m` eave to a `48°` stone-coped gablet peaking at **`Z = +11.95 m`** (`width 2.35 m`, slate cheeks returning into main roof, `S04, S10, S12`).
- **`T4` — Attic Gable-Peak Casement (`Z = +11.70..+13.35 m`):** Either **`T4-2`** (`1.38 m` W × `1.65 m` H paired 2-light, `S07, S10, S13`) or **`T4-1`** (`0.72 m` W × `1.45 m` H single attic casement in secondary cross-gables, `S04, S12, S14`).
- **`TB` — Basement Plinth Window (`Z = +0.18..+0.92 m`):** Paired (`1.45 × 0.74 m`, `TB-2`) or single (`0.76 × 0.74 m`, `TB-1`) dark sash in flush `0.11 m` limestone surround below the `+1.05 m` water table.

---

### 4.2 `FID 63` — Martha E. & Eugene K. Warren Residence Hall (`CCW Edges W00..W62`)

1. **South Central Plaza Gable (`W19`, `L = 11.68 m`, `(+15.76, -13.62) → (+27.44, -13.56)`, outward South `az = 179.7°`) — `Verified (S06, S10, S11, S12)`:**
   - **3-bay symmetrical composition** (`u` measured Eastward `0 → 11.68 m` from West corner `(+15.76, -13.62)`), crowned by a steep `48°` brick gable rising across the full `11.68 m` width to **`Z = +17.72 m`** (`stepped limestone coping, kneelers & pinnacle finial +18.2 m`):
     - **West Flanking Bay (`u = 2.15 m`):** `TB-2` basement well; `T1-1` (`0.85 m` W) on F1; `T2` on F2; `T2` on F3.
     - **Center Portal & 2-Story Limestone Oriel (`u = 5.84 m`, campus/complex N–S lobby axis `X = +21.60 m`):**
       - **F1 (`Z = +0.40..+4.15 m`):** Recessed **Tudor-arched Indiana limestone portal** (`outer surround 2.65 m W × 3.75 m H`, dark double glazed doors + arched transom, flanked by curved limestone cheek steps + black iron handrails rising from South and East, `OSM 8680003862`).
       - **F2 & F3 (`Z = +4.45..+11.20 m`):** **2-story projecting rectangular Indiana limestone oriel bay** (`width 2.95 m`, `projection +0.72 m` South), supported on a molded stone corbel hood over the arch; fenestration per floor is **`[1-west | 2-south | 1-east]`** (`4` lights/floor), with carved Gothic tracery stone spandrel panels between F2 and F3 and a carved Tudor-flower parapet cresting at `Z = +11.20 m`.
       - **F4 Gable Peak (`Z = +11.70..+13.35 m`):** Twin **`T4-2`** casements (`u = 4.65 m` & `7.03 m`) flanking a central carved limestone shield/corbel boss (`S10`).
     - **East Flanking Bay (`u = 9.53 m`):** `TB-2` basement; `T1-1` on F1; `T2` on F2; `T2` on F3; small square stone-framed attic vent (`0.55 × 0.55 m`) at `u = 9.9 m, Z = +11.2 m`.

2. **Southwest Outer Wing (`W01–W18`, total run `~32.8 m` from NW corner `(-9.06, +9.52)` SE to `(+15.76, -13.62)`, outward SW `az = 224.7°`) — `Verified (S01, S03, S10, S11)`:**
   - Ordered **Northwest → Southeast** (`7` architectural bays matching the GIS step vertices):
     - **Bay SW-1 (`W01`, `L = 3.05 m`, recessed NW end bay):** `TB-1`; `T1` on F1; `T2` on F2; `T2` on F3 under eave (`S14` mirror).
     - **Bays SW-2 & SW-3 (`W03`, `L = 8.07 m`, `+0.85 m` projecting 2-bay steep Cross-Gable Pavilion):** `2 × TB-2`; `T1-4` lounge window + `T1` on F1; `2 × T2` on F2; `2 × T2` on F3; single **`T4-1`** in `48°` stone-coped cross-gable peak (`Z = +15.8 m`, `S01, S10` left edge).
     - **Bay SW-4 (`W05` NW half, `~3.8 m`, Crenellated Shield Parapet + Chimney):** `TB-2`; `T1` on F1; `T2` on F2; `T2` on F3 topped by a **crenellated limestone parapet (`Z = +12.45 m`) with central carved limestone shield panel**, backed immediately by **Brick Chimney `WC-1`** at `(2.29, 4.46)`, `Z = +18.24 m` (`S03, S10`).
     - **Bays SW-5, SW-6, SW-7 (`W05` SE half + `W08–W10` NW part, `~10.2 m`, 3 Regular Wall-Dormer Bays):** `3 × TB-2` in areaways; `3 × T1` on F1; `3 × T2` on F2; **`3 × T3` brick/stone wall-dormer gables** on F3 (`S10`).
     - **Bay SW-8 (`W10` SE part, `~4.2 m`, Signature 1-Story Patinated-Copper Polygonal Bay):** Basement has `TB-2` inside the projecting **5-sided Indiana limestone plinth**; **Floor 1** has a **5-sided projecting limestone bay window** (`width 3.65 m`, `projection +1.15 m`, `[1 | 2-transomed | 1]` lights) capped by a **mint-green patinated standing-seam copper polygonal hip roof (`Z = +4.45..+5.10 m`)**; F2 has `T2`; F3 has **`T3` wall dormer** (`S10`).
     - **Bay SW-9 (`W12–W18`, `~2.6 m` angled re-entrant knuckle to `W19`):** Narrow **`T1-1`** on F1, **`T2-1`** on F2 & F3, and small square `0.55 m` window at F4 eave (`S10`).

3. **Southeast Outer Wing (`W20–W40`, total run `~39.6 m` from `(+27.44, -13.56)` NE to `(+55.73, +13.48)`, outward SE `az = 134.7°`) — `Verified (S01, S03, S05, S12, S14)`:**
   - Ordered **Southwest → Northeast** from `W19`:
     - **Bay SE-1 (`W20–W23` knuckle, `~2.6 m`):** `T1-1` on F1, `T2-1` on F2 & F3, small square attic light (`S10, S12`).
     - **Bays SE-2, SE-3, SE-4 (`W24–W25`, `L = 15.22 m`, 3 Wall-Dormer Bays):** `3 × TB-2`; `3 × T1` on F1; `3 × T2` on F2; on F3, outer bays SE-2 & SE-4 have **`T3` brick wall dormers**, while center **Bay SE-3** features a **projecting limestone-corbeled F3 dormer oriel window** (`+0.45 m` projection, gabled stone hood, `S12`)! **Chimney `WC-3`** rises behind SE-2 at `(29.40, -11.51)`, `Z = +18.03 m`.
     - **Bays SE-5 & SE-6 (`W30`, `+0.85 m` projecting 2-Bay Crenellated Parapet Pavilion):** F2 & F3 have `2 × T2` beneath a flat **crenellated limestone parapet (`Z = +12.50 m`)**; **Floor 1** carries a **1-story projecting rectangular Indiana limestone bay window** (`width 3.8 m`, `projection +0.95 m`, carved stone balustrade cresting at `Z = +4.65 m`, `S12`).
     - **Bays SE-7 & SE-8 (`W35–W36`, `L = 8.08 m`, 2-Bay Steep Cross-Gable Pavilion):** **Chimney `WC-2`** at `(44.35, 3.84)`, `Z = +18.36 m` on SW shoulder; F1 has wide **`T1-4` 4-light lounge window** + `T1`; F2 & F3 have `2 × T2`; F4 gable peak (`Z = +15.8 m`) has single **`T4-1`** (`S12, S14`).
     - **Bay SE-9 (`W38–W40`, `L = 4.27 m` recessed NE end bay):** `T1-3` on F1 (`S05`), `T2` on F2 & F3, small horizontal `2-pane` attic frieze window at eave (`S05, S12`).

4. **Northeast Gable End (`W41`, `L = 11.28 m`, outward NE `az = 44.7°`) & Northwest Gable End (`W60`, `L = 11.28 m`, outward NW `az = 314.7°`):**
   - **`W41` (`Verified — S05, S14, S15`):** Steep `48.05°` brick gable peaking at **`Z = +17.72 m`** (`stepped limestone coping & finial`). Center carries a **2-story projecting faceted Indiana limestone oriel bay on F2–F3** (`[1 | 2 | 1]` lights, matching `W19`, over a secondary NE entry/ground bay, `OSM 8680003894`), crowned by twin **`T4-2`** casements in the F4 gable peak (`S05, S14`).
   - **`W60` (`Mirrored/Constrained — S01, S03, S14`):** `48.05°` gable end peaking at `Z = +17.69 m`; lower L1 (`Z < +2.12 m`) abuts `FID 66` (`C05`), with **2 symmetrical columns of `T2` casements on F2 & F3 + `2 × T4-2` on F4** (`matching Vawter V18 & Wood D59`, `S14`).

5. **Inner North Courtyard (`W42–W59`, facing NW/N/NE into Dining Courtyard) — `Verified (S01, S03, S14, S18)`:**
   - **Central North Knuckle (`W50`, `L = 5.77 m`, outward North `az = 359.7°`, N–S Lobby Axis `X = +22.20 m`):** Arched limestone courtyard entrance (`OSM 8680003862` / twin steps `Way 936763617–18` down to sunken oval courtyard), `T2` stairwell windows on F2 & F3, small roof gablet (`S14`).
   - **Symmetric NE Inner Arm (`W42–W49`, `~29.5 m`) & NW Inner Arm (`W51–W59`, `~29.5 m`):** Each arm has **7 bays** moving outward from `W50`: **`3` regular bays** (`T1` on F1, `T2` on F2, `T2/T3` on F3) → **`2-bay` projecting `48°` Cross-Gable Pavilion** (`W46` on NE arm, `W54–W55` on NW arm: `2 × T1` on F1, `2 × T2` on F2 & F3, `T4-1` in peak) → **`2` outer bays** (`T1` on F1, `T2` on F2 & F3) (`S14`). *2005 reconciliation:* On `W51–W59` (NW inner arm), Floor 1 (`Z = 0..+2.12 m`) is enclosed inside `FID 66`'s south dining expansion (`C06–C14`), while **Floors 2, 3, and the `W54–W55` cross-gable remain 100% visible above the `+2.12 m` plaza deck** (`S01, S03`).

---

### 4.3 `FID 65` — Everett B. Vawter Residence Hall (`CCW Edges V00..V56`)

Vawter (`1951`) is the **architectural mirror-twin of Warren (`FID 63`) reflected across `Y ≈ +28.8 m`**, with three documented hall-specific distinctions (`V36` North Gable portal vs `W19` oriel; `V28` NE 2-story oriel; and `V48–V50` `VAWT7` 1-story NW vestibule):

1. **North Central Third Street Gable (`V36`, `L = 13.00 m`, `(+28.33, +71.13) → (+15.33, +71.07)`, outward North `az = 359.7°`) — `Verified (S01, S13, S17, S18)`:**
   - **3-bay symmetrical gable** (`u` East→West `0 → 13.00 m`; `48.0°` brick gable with **two horizontal limestone bands** in upper peak, stepped kneelers w/ ball finials, and gothic pinnacle finial at `Z = +18.3 m`, plus **Chimney `VC-1`** behind peak at `(22.66, 70.35)`, `Z = +19.06 m`):
     - **Center Bay (`u = 6.50 m`, N–S Lobby Axis `X = +21.83 m`):**
       - **Ground / F1:** Split-flight concrete entrance stair (`east & west side flights with black iron railings`, `OSM 936763588–89`) rising to a **stepped/eared Indiana limestone portal** (`width 2.45 m`, `top Z = +4.65 m`, central bronze wall lantern, dark paneled door + `6-pane` rectangular transom, `OSM 3066608241`).
       - **F2 & F3:** Flush **`T2`** paired casement (`1.52 × 1.75 m`) centered above portal (`no projecting oriel on V36!`, `S13`).
       - **F4 Gable Peak:** Twin **`T4-2`** casements (`1.38 × 1.65 m` each) flanking a central **vertical carved 3-shield limestone relief panel** (`0.58 × 1.65 m`, `S13`).
     - **East (`u = 2.55 m`) & West (`u = 10.45 m`) Flanking Bays:** `TB-1` square basement window (`0.75 × 0.75 m`) in plinth; wide **`T1-3` 3-part transomed lounge window** (`2.28 × 2.40 m`) on F1; **`T2`** on F2; **`T2`** on F3 (`S13`).
     - **Flanking Crenellated Knuckle Returns (`V34–V35` East & `V37–V44` West, `S13` right):** `1 bay` (`T1-3` on F1, `T2` on F2 & F3) topped by a **crenellated limestone parapet (`Z = +12.45 m`)** and small flat-roofed lead/copper roof dormer above (`S13`).

2. **Northeast Outer Wing (`V19–V33`, `~38.5 m`, outward NE `az = 44.7°`) — `Verified (S01, S03, S14)`:**
   - Ordered **Northwest (`V33`) → Southeast (`V19`)** from `S14` (`1952` aerial) + `S01/S03`:
     - **3 Regular Wall-Dormer Bays (`V33`, `L = 15.23 m`):** `3 × TB-2`; `3 × T1` on F1; `3 × T2` on F2; `3 × T3` wall dormers on F3 (`Chimney VC-4` at `(28.96, 67.52)`, `Z = +18.10 m`).
     - **Projecting NE Secondary Portal & 2-Story Limestone Oriel (`V28`, `L = 2.70 m` + shoulders):** Arched secondary NE entrance on F1 (`OSM 8680003901` + steps `936763624`) surmounted on **F2–F3 by a 2-story projecting faceted Indiana limestone oriel bay** (`[1 | 2 | 1]`) under a **crenellated limestone parapet** (`S14`).
     - **2-Bay Steep Cross-Gable Pavilion (`V23`, `L = 8.07 m`):** **Chimney `VC-2`** at `(44.38, 52.73)`, `Z = +18.55 m`; `2 × T1` on F1, `2 × T2` on F2 & F3, **`T4-1`** in `48°` cross-gable peak (`S14`).
     - **Recessed SE End Bay (`V19–V21`, `L = 4.34 m`):** `T1` on F1, `T2` on F2 & F3 (`S14`).

3. **Southeast Gable End (`V18`, `L = 11.27 m`, outward SE `az = 135.1°`) & Southwest Gable End (`V00`, `L = 11.16 m`, outward SW `az = 224.7°`):**
   - **`V18` (`Verified — S14, S15`):** Steep `48.0°` limestone-coped brick gable (`Z = +17.72 m`) with **2 symmetrical columns of `T2` paired casements on F1, F2, and F3 + `2 × T4-2` in F4 peak**, plus sloped basement stair bulkhead at south corner (`S14, S15a`). Connects at grade via the **curved brick garden wall & wrought-iron lantern gate** (`X ≈ +52.8, Y ≈ +21..+36 m`) to Warren `W41` (`S15b`).
   - **`V00` (`Partially Verified — S01, S03, S16`):** Steep `48.0°` limestone-coped gable (`Z = +17.70 m`); L1 (`Z < +2.12 m`) joins `FID 66` (`C39`), with **2 symmetrical columns of `T2` on F2–F3 + `2 × T4-2` on F4** (`visible at upper left background of S16`).

4. **Northwest Outer Wing (`V45–V55`, `~36.5 m`, outward NW `az = 314.7°`) & 1-Story `VAWT7` Vestibule (`V48–V50`) — `Partially Verified (S01, S03, S13, S16, S18; Gap G3)`:**
   - **`V45` (`L = 17.00 m`, NE half of NW wing):** Mirrors `V33` / `W05–W10` with **3 regular bays** (`T1` F1, `T2` F2, `T3` wall dormers F3; `OSM door 8680003910` at `(-1.58, +61.62)`).
   - **`V48–V50` (`4.70 m` projection × `5.49 m` width, `VAWT7` Accessible Vestibule at `(-8.91, +53.17)` — `Measured S03 + Observed S16`):** **1-story red-brick vestibule plinth (`roof Z = +4.28 m`)** with accessible entry door (`VAWT7` / `OSM 8680003945`) and black iron railing, supporting a **Floor-2 faceted Indiana limestone bay window** (`[1 | 2 | 1]` transomed lights, directly photographed at left of `S16`!), with `T2` on F3 + crenellated parapet and **Chimney `VC-3`** at `(2.18, 51.35)`, `Z = +18.17 m`.
   - **`V53–V55` (`SW outer bays`, `L = 3.05 + 4.27 m`):** **2-bay `48°` Cross-Gable** + **1 recessed SW end bay** (`T1` F1, `T2` F2 & F3, `T4-1` peak — visible along left perspective recession in `S16` and roof shadow in `S01/S02`).

5. **Inner South Courtyard (`V01–V17`, facing SW/S/SE) — `Verified (S01, S02, S03, S14, S18)`:**
   - Exact mirror of Warren's inner courtyard (`W42–W59`): **Central South Knuckle (`V10`, `L = 5.77 m`, `az = 179.7°`, `X = +21.90 m`)** has an arched limestone lobby entrance (`OSM 8680003861`) opening onto a **semicircular concrete terrace + twin curved steps (`OSM 936763615–16`)** (`S01, S02`), flanked on **SE arm (`V11–V17`)** and **SW arm (`V01–V09`)** by **`3` regular bays → `2-bay` Cross-Gable (`V12–V13` & `V05–V06`) → `2` outer bays** (`S01` sunlit roof/walls + `S14`). On `V01–V09` (SW inner arm), Floor 1 (`Z < +2.12 m`) connects into `FID 66` (`C30–C39`), leaving **Floors 2–4 fully exposed above the `+2.12 m` deck**.

---

### 4.4 `FID 64` — Elizabeth G. & William R. Wood Residence Hall (`CCW Edges D00..D61`)

1. **East Courtyard Central Gable & 7-Light Faceted Limestone Bay (`D34–D40`, `Y = -30.92..-17.76 m`, `X = -41.75..-40.05 m`, outward East `az = 89.7°`) — `Verified (S04, S06, S07, S08, S09)`:**
   - **Symmetrical 3-part Tudor focal composition** centered at `(-40.05, -24.32)` (`E–W mall axis`), rising to a steep `48.1°` brick gable (`double upper limestone stringcourses + two vertical stone slit-panels, stepped stone kneelers, carved apex finial at Z = +19.21 m`):
     - **Central Faceted Indiana Limestone Pavilion (`D36–D38`, total width `~5.85 m`, `45°` splays `D36` & `D38` `L = 2.19 m` each + East front `D37` `L = 2.93 m`, projection `+1.69 m` East of `D34/D40`):**
       - **Floor 1 (`Z = 0.00..+4.45 m`):** Ashlar Indiana limestone base; center (`D37`) has a deeply molded **4-centered Tudor arch** (`clear opening 1.95 m W × 2.85 m H`, `OSM 3060866469`), crowned by a **high-relief carved Purdue shield & foliate crest** (`S07`). Inside sit **dark-brown oak double doors** (`each leaf with a 2×3 = 6-pane rectangular glass window`, curved top matching arch). Each `45°` splay (`D36, D38`) carries a **verdigris-patinated bronze hexagonal wall lantern** at `Z = +2.45 m`. Three broad limestone steps lead up from the east walk.
       - **Floors 2 & 3 (`Z = +4.45..+11.35 m`):** Faceted **7-light-per-floor (`2-south-splay + 3-east-front + 2-north-splay`)** diamond-leaded casements (`each light ~0.58 × 1.72 m` separated by `0.15 m` carved stone mullions), banded between F2 and F3 by **carved Gothic shield-and-quatrefoil limestone spandrel friezes**, and crowned at `Z = +11.35 m` by a **carved foliate & crenellated limestone parapet cresting** (`S07`).
       - **Floor 4 Gable Peak (`Z = +11.75..+13.45 m`):** Twin **`T4-2`** diamond-leaded casements flanking a **projecting Gothic canopied limestone statue niche on a molded corbel** (`S07`).
     - **South (`D34`, `L = 3.58 m`) & North (`D40`, `L = 3.56 m`) Recessed Brick Flanking Bays:**
       - **Terrace Railings:** Enclosed at the front (`X = -40.05 m`) by **carved Indiana limestone 5-baluster urn railings** (`Z = 0.00..+1.18 m`) terminating in square stone piers with **spherical limestone ball finials** (`Z = +1.55 m`, `S07`).
       - **Floor 1:** Tiny **wrought-iron-grilled slit window** (`0.28 × 0.85 m`) adjacent to the stone bay + **`T1-1` single transomed casement** (`0.84 × 2.40 m`, `6-pane` sash + `2-pane` transom) + bronze dedication plaque on North pier (`S07`).
       - **Floors 2 & 3:** Standard **`T2`** paired diamond-leaded casements (`1.52 × 1.75 m`) below stepped stone gable kneelers (`S07`).

2. **Southeast Inner Courtyard Wing (`D25–D33`, `~31.7 m` from `D34` SE to `D24`, outward NE `az = 44.7°`) — `Verified (S01, S03, S04, S06, S08)`:**
   - **Asymmetric relative to NE inner wing** — ordered **Northwest (`D33` re-entrant corner) → Southeast (`D25` tip)**:
     - **Bays SE-In-1, 2, 3 (`D31`, `L = 16.02 m`):** `3 × TB-2` basement windows; `3 × T1` transomed casements on F1; `3 × T2` on F2; on F3, `Bay 1` (nearest corner) is a flush `T2` under the eave, while `Bays 2 & 3` carry **`T3` brick/limestone wall-dormer gables** (`S04, S08`).
     - **Bay SE-In-4 (`D29` NW part, Crenellated Chimney-Turret Projection):** Projects `+0.42 m` NE; F1 has `T1` beneath a **projecting molded limestone hood cornice**; F2 & F3 have `T2` separated by a **carved Gothic tracery stone panel**, framed on the right (NW) corner by an **octagonal stone turret shaft & domed finial**, and topped on the left (SE) shoulder by **massive Tudor Brick Chimney `DC-1`** at `(-33.35, -42.29)`, **`Z = +19.14 m`** (`triple-flue stepped brick shaft with limestone cap`, `S04, S08`)!
     - **Bay SE-In-5 (`D29` SE part, Steep 1-Bay Cross-Gable):** `T1` on F1, `T2` on F2 & F3, single **`T4-1`** in `48.1°` stone-coped cross-gable (`Z = +15.9 m`, `S04`).
     - **Bays SE-In-6 & 7 (`D25–D27`, `L = 3.38 + 4.27 m` outer bays):** `2 × T1` on F1, `2 × T2` on F2 & F3 (`S01, S04` left edge; secondary court door `OSM` near SE end).

3. **Northeast Inner Courtyard Wing (`D43–D58`, `~31.5 m` from `D40` NE to `D59`, outward SE `az = 134.7°`) — `Verified (S01, S02, S03, S04, S06)`:**
   - Ordered **Southwest (`D43` re-entrant corner) → Northeast (`D57` tip)**:
     - **Bays NE-In-1 & 2 (`D43`, `L = 9.93 m`):** `2 × TB-2`; `2 × T1` on F1; `2 × T2` on F2 & F3 under a straight stone-coped eave (`no wall dormers here!`, `S04`). **Chimney `DC-4`** rises behind at `(-43.72, -18.65)`, `Z = +18.35 m`.
     - **Bays NE-In-3 & 4 (`D48`, `+0.85 m` projecting 2-Bay Crenellated Parapet + 1F Stone Bay):** F2 & F3 carry `2 × T2` under a **crenellated limestone parapet (`Z = +12.45 m`) with 3 carved stone shields**; on **Floor 1**, left Bay 3 has `T1-1` while right Bay 4 carries a **1-story projecting faceted Indiana limestone bay window** (`width 3.65 m`, `projection +1.05 m`, `[1 | 3-transomed | 1]` lights + carved shield spandrel cresting at `Z = +4.65 m`, `S04`)!
     - **Bays NE-In-5 & 6 (`D53`, `L = 7.55 m`, 2-Bay Oculus Cross-Gable Pavilion):** F1 has `2 × T1`; F2 & F3 have `2 × T2`; the steep `48.1°` stone-coped gable peak (`Z = +16.2 m`) contains a **circular Indiana limestone oculus window (`Ø 0.88 m`, 4-keyed stone surround, `S04`)**, flanked on its NE shoulder by **Chimney `DC-3`** at `(-32.34, -3.24)`, `Z = +18.37 m` (and **Chimney `DC-2`** at `(-28.03, +1.13)`, `Z = +18.43 m`).
     - **Bays NE-In-7 & 8 (`D55–D57`, `L = 3.38 + 3.95 m` outer bays):** `2 × T1` on F1, `2 × T2` on F2 & F3 (`S01, S02, S04` right edge).

4. **Northeast (`D59`, `L = 13.98 m`, `az = 44.7°`) & Southeast (`D24`, `L = 11.27 m`, `az = 134.7°`) Gable Ends:**
   - **`D59` (`Verified — S01, S14`):** Steep `48.1°` limestone-coped gable (`Z = +17.75 m`); lower L1 (`Z < +2.12 m`) joins `FID 66` (`C00`), with **2 symmetrical columns of `T2` casements on F2 & F3 + `2 × T4-2` on F4** (`directly visible at top-left of S14`).
   - **`D24` (`Verified Silhouette S01/S02 + Scholer Gable Standard`):** Steep `48.1°` limestone-coped gable (`Z = +17.74 m`) with **2 symmetrical columns of `T1` (F1), `T2` (F2, F3), and `2 × T4-2` (F4)**.

5. **West / NW / SW Outer N. Russell Street Facades (`D01–D13`) & 1-Story Flat-Roofed SW Wing (`D14–D20`) — `Measured Massing S01–S03, S07b, S18; Estimated Close Bay Spacing (Gap G1)`:**
   - **West Central Russell St Spine (`D08–D12`, total N–S `23.93 m` at `X = -55.73..-55.32 m`, outward West `az = 269.7°`):** `D10` (`L = 13.01 m`, projecting `0.35 m` West) carries the **West Russell Street secondary entrance** at `(-55.10, -24.07)` (`OSM 3060866480`) flanked by symmetric exterior paved steps (`OSM 936763591` & `936763593`), with a steep central west cross-gable/hip (`S01, S02`) and estimated `3-bay` (`D10`) + `1-bay` (`D08, D12`) Scholer `T1/T2` rhythm.
   - **NW Outer Arm (`D01–D06`, `~31.7 m`, `az = 314.7°`) & SW Outer Arm (`D13` + upper wall above `D14–D20`, `~31.6 m`, `az = 224.7°`):** Follow the GIS step breaks (`D03` `8.61 m`, `D05` `14.96 m`, `D13` `21.32 m`) at `~4.1 m` Scholer bay pitch (`7–8` bays per arm: `T1` on exposed F1, `T2` on F2 & F3, roof dormers/cross-gable matching `S01/S02` shadow profile).
   - **1-Story Flat-Roofed SW Lower Wing (`D14–D20`: `10.01 m` NW × `18.89 m` SW × `6.21 m` SE):**
     - **Massing (`Measured — S01, S02, S03`):** Brick wall rising from `Z = 0.00 m` to a **flat dark charcoal EPDM membrane deck at `Z = +2.01 m`** surrounded by a **limestone/precast-coped parapet at `Z = +2.57 m`**, plus a **white-roofed SE corner exit vestibule (`D16–D18`, `~6.2 × 3.4 m`, `Z = +2.57 m`)**.
     - **Fenestration (`Observed Interior S07b + Estimated Spacing`):** `4` tall `2×2` transomed dark-framed casement bays along `D15` (`18.89 m` SW face; sill `Z = +0.45 m`, head `Z = +2.15 m`, proven from inside the renovated lower study lounge in `S07b`!), plus exit door on `D17–D18`.

---

### 4.5 `FID 66` — Windsor Dining Court (`CCW Edges C00..C50`)

1. **Flat Concrete/Paver Terrace Roof Decks (`C00–C50` outside central gable, `1,427.2 m²` total plan) — `Verified (S01, S02, S03)`:**
   - **North Deck (`Y = +35.58..+51.34 m`), South Deck (`Y = +4.49..+19.72 m`), & West Terrace Strip (`X = -32.41..-9.94 m`):** Planar light-grey architectural concrete/paver roof deck at **`Z = +2.12 m`** (`2,409` LiDAR pts, `RMSE 0.051 m`), bordered along exposed West (`C41–C49`) and East (`C14–C30`) edges by a **red-brick wall (`Z = 0.00..+2.45 m`) with Indiana limestone parapet coping (`Z = +2.45 m`)** (`S01, S02, S16`).

2. **Central Steep `48.0°` E–W Slate Gable Pavilion & Recessed HVAC Court (`X = [-9.94, +20.08] m`, `Y = [19.72, 35.58] m`) — `Verified (S01, S02, S03)`:**
   - **Footprint & Walls:** `30.02 m` E–W × `15.86 m` N–S brick & limestone clerestory/monitor rising out of the `+2.12 m` deck (`north & south eave lines at Y = +35.58 m` and `Y = +19.72 m`, `Z = +2.12..+3.25 m`), with **limestone-coped East (`X = +20.08 m`) and West (`X = -9.94 m`) Tudor gable end walls**.
   - **Roof & Mechanical Well:** Symmetrical **`48.0°` (`13.3:12`)** charcoal-brown slate slopes (`North P2 = 47.91°`, `South P3 = 48.25°`) converging toward the E–W ridge at **`Y = +27.85 m`, `Z = +9.83 m`** (`west finial peak +11.09 m`). Over the central `19.0 m` (`X = [-10.0, +9.0] m`, `Y = [24.5, 31.2] m`), the ridge is **truncated into a recessed flat mechanical equipment well at `Z = +5.72 m`** (`housing 6 white rooftop condensers/exhaust units clearly visible in S01/S02`), screened from ground view by the surrounding slate slopes and West/East gable peaks (`S03` Section A)!

3. **Northwest Public Entrance Vestibule (`C43–C47`) & `'WINDSOR DINING'` Iron Archway — `Verified (S01, S02, S03, S16, S18)`:**
   - **Vestibule (`X = [-27.8, -23.9] m`, `Y = [+23.9, +34.5] m`):** 1-story red-brick & limestone Tudor Revival entrance pavilion (`eave Z = +2.55 m`, `48°` slate gable/hip roof to `Z ≈ +4.6 m`) facing **North** (`az = 0°`), with deeply recessed dark-bronze multi-pane glazed double doors under a flat limestone lintel/frieze (`S16`).
   - **Approach Ramp & Archway (`Y = +34.5..+44.0 m` along `X ≈ -25.0 m`):** Gently sloped concrete walk flanked by **stepped red-brick cheek walls with bush-hammered Indiana limestone coping**, entered at the north end through **two square red-brick piers (`0.75 × 0.75 × 2.55 m`) with stone caps, wall lanterns, and a curved black wrought-iron overhead arch lettered `'WINDSOR DINING'`** (`S16`).

4. **East Sunken Courtyard Glazed Dining Facade (`C15–C29`, `X = +18.70..+20.41 m`, `Y = +12.13..+45.35 m`, outward East `az = 89.7°`) — `Partially Verified (S01, S03, S18, Interior Views; Gap G2)`:**
   - **Stepped symmetrical East wall** (`C15` → `C17` → `C19` → `C22` center projection at `X = +20.41 m` under the East Gable peak → `C25` → `C27` → `C29`), punctuated by official accessible doors **`WDC1` at `(+19.14, +32.18)`** and **`WDC3` at `(+20.30, +39.55)`** (`S18`) and tall dark-bronze multi-pane Tudor dining windows (`seen from inside in SchoolDesigns 808asu075b & e-Archives pbuildings/3037`, `Z = 0.00..+2.10 m`, rising into a glazed/stone-trimmed Tudor gable feature on `C19–C25` up to `Z = +9.83 m`).

---

## 5. Signature Architectural Details, Profiles & Depths (`S04–S16`)

1. **2-Story Projecting Indiana Limestone Oriel Bays (`Wood D36–D38`, `Warren W19 & W41`, `Vawter V28`):**
   - **Wood `D36–D38` (`S07`):** `5.85 m` wide, `+1.69 m` projection, `45°` splays, `7` diamond-leaded casements/floor (`2 + 3 + 2`), `0.15 m` stone mullions, `0.95 m` tall carved Gothic shield spandrel belt (`Z = +7.35..+8.55 m`), `0.85 m` foliate/crenellated top parapet (`Z = +10.45..+11.35 m`), over a `4-centered` Tudor entrance arch (`0.38 m` recessed molded orders).
   - **Warren `W19` & `W41`, Vawter `V28` (`S05, S10, S14`):** `2.95 m` wide, `+0.72 m` rectangular/faceted projection on F2–F3 (`Z = +4.45..+11.20 m`), corbeled above F1 arched portal; `4` casements/floor (`1-side + 2-front + 1-side`), Gothic tracery spandrel, crenellated cresting (`0.18 m` relief).
2. **1-Story Bay Windows (`Warren W10` Copper Polygonal Bay; `Warren W30`, `Wood D48` & `Vawter VAWT7` Stone Bays):**
   - **`Warren W10` (`S10`):** `5-sided` Indiana limestone bay (`3.65 m` W × `+1.15 m` deep), `TB-2` in plinth, `4` transomed lights on F1, **patinated mint-green standing-seam copper polygonal hip roof (`Z = +4.45..+5.10 m`)**.
   - **`Wood D48` (`S04`) & `Warren W30` (`S12`):** `3.65–3.80 m` W × `+0.95–1.05 m` deep faceted/rectangular stone bays with flat roof and **carved limestone shield/balustrade parapet (`Z = +4.25..+4.68 m`)**.
3. **Gable Copings, Wall Dormers, Crenellated Parapets & Tudor Brick Chimneys:**
   - **Gable Copings (`S07, S10, S13`):** Every gable end and cross-gable has `0.32 m` wide × `0.16 m` thick **stepped Bedford limestone raking coping** (`+0.08 m` proud of brick), horizontal stone **kneeler blocks** at the `+11.45 m` eaves, **two horizontal limestone stringcourses** across the upper gable triangle (`V36`, `D37`), and a **carved gothic pinnacle/ball finial (`+0.55–0.75 m` tall)** at the apex.
   - **Tudor Chimneys (`12` major shafts measured in `S03`):** Rectangular/stepped red-brick shafts (`~1.15 × 2.10 m` base, vertical pilaster ribs on `Wood DC-1`, `0.22 m` projecting **Bedford limestone cap cornice** at **`Z = +18.03 to +19.14 m`**).
4. **East Courtyard Gate (`S15`) & `'WINDSOR DINING'` NW Arch (`S16`):**
   - Between `V18` and `W41` (`X ≈ +52.8 m, Y = +21.4..+36.4 m`): `2.1 m` high red-brick garden wall with curved scroll-coped limestone piers, double ornamental wrought-iron gates, and an overarching black iron scroll bracket suspending a hexagonal lantern at `Z ≈ +4.1 m` (`S15b`).

---

## 6. Multi-View Facade Material & Color Map (`S01, S02, S04, S06, S07, S10, S13`)

Cross-checked across neutral daylight (`S04`, `S06`), direct afternoon sun (`S07`, `S08`, `S10`, `S13`), and nadir orthophotos (`S01`, `S02`) — separating intrinsic surface albedo from sky reflection and direct warm sunlight (photographic estimates, never uncalibrated lab measurements):

| Material Zone | Visual Texture & Scale | Sunlit sRGB (`S10 / S13`) | Neutral Daylight sRGB (`S04 / S06`) | Recommended Procedural Linear RGB & Roughness |
|---|---|:---:|:---:|---|
| **Primary Facade Brick** (`FIDs 63–66`) | English/running-bond wire-cut red-brown & russet-plum brick (`course H ~0.068 m`, `brick L ~0.205 m`) with recessed warm cream-buff mortar (`0.011 m`) | `#886a5d` – `#908073` | `#584445` – `#6e4b47` | Variegated brick mix **`(0.16, 0.065, 0.050)`** to **`(0.24, 0.095, 0.072)`**, mortar **`(0.42, 0.37, 0.30)`**, `roughness = 0.82` |
| **Bedford Indiana Limestone** (plinth, surrounds, oriels, copings, balustrades) | Smooth ashlar blocks (`0.30–0.45 m` courses) with carved Gothic reliefs; subtle pale buff-grey weathering | `#cbc3b6` – `#dad3c7` | `#93979d` (cool sky shade) | **`(0.54, 0.50, 0.43)`** (`subtle noise 0.46–0.60`), `roughness = 0.72` |
| **Pitched Slate Roofs** (`48.05°` on `FIDs 63–66`) | Graduated dark charcoal-brown / weathered slate courses (`~0.22 m` exposure; *avoid R4's bright blue tint!*) | `#504b49` – `#524c4b` | `#34404c` (sky reflection) | Charcoal-taupe slate **`(0.068, 0.062, 0.060)`** to **`(0.105, 0.098, 0.094)`**, `roughness = 0.68` |
| **Window Frames, Mullions & Oak Doors** | Dark bronze-black painted metal casement frames (`#171713`), fine dark diamond/rectangular lead cames, dark stained oak entry doors | `#171713` | `#1e2022` | Frames **`(0.015, 0.014, 0.013)`** (`roughness = 0.42`); Oak doors **`(0.045, 0.028, 0.018)`** (`roughness = 0.48`) |
| **Verdigris Copper Accents** (`Warren W10` 1F bay roof, gutters/downspouts, lanterns) | Aged mint-turquoise patinated standing-seam copper on `W10` bay (`S10`) and weathered dark bronze-green downspouts (`S07, S10`) | `#d1e0de` (bright sun) | `#6fa397` | Patina **`(0.28, 0.44, 0.39)`** (`roughness = 0.55`); Downspouts **`(0.05, 0.08, 0.07)`** |
| **Flat Roof Decks** (`WDC +2.12m` & `Wood SW +2.01m`) | **`WDC`:** Light-grey architectural concrete/paver slabs with expansion joints (`S02`). **`Wood SW`:** Dark charcoal EPDM membrane (`S02`) + off-white SE vestibule roof. | `#c5bcac` (`WDC`), `#353e43` (`EPDM`) | — | `WDC` concrete **`(0.48, 0.46, 0.43)`** (`roughness = 0.80`); `Wood SW` EPDM **`(0.055, 0.060, 0.065)`** (`roughness = 0.85`) |

---

## 7. Exterior-Only Interior Note & Glazing-Backing Requirements (`AGENT_BRIEF.md` §1.6)

- **Mode:** `exterior_only` — **do NOT author `interior_layout.md` or expand interior room modeling**.
- **Existing First-Pass Interior Status (`build_windsor_halls.py` L323–371):** The baseline asset contains small low-wall schematic cutaway slices (`"SCHEMATIC INTERIOR (not a surveyed floor plan)"` in Warren, Wood, and Vawter at `floor_z = zbase + 3.2 m`, plus `"SCHEMATIC DINING INTERIOR"` in `FID 66` at **`z = -2.65 m`**), corresponding to provisional level **`placeholder`** (generic isolated vignette boxes, not full-building floor slabs).
  - **CRITICAL Subgrade Fix Allowed by `AGENT_BRIEF.md` §1.5 & §1.6:** Baseline's `"SCHEMATIC DINING INTERIOR"` sits at **`z = -2.65 m`**, which drops `SP_Ground` below grade and causes a visible exterior plinth defect! When carrying existing interior objects forward (`§1.6`), raise/clamp the dining interior slice to **`Z >= +0.05 m`** so `min_z >= 0.000 m`, and ensure none of the schematic slices clip through exterior walls or windows.
- **What Must Show Through Glazing (`§1.6` Exterior Rubric Rule):** Add continuous horizontal dark-neutral **floor slabs** (`Z = +1.22, +4.85, +7.93, +11.01 m`) and **recessed interior backing planes / subtle warm-taupe drapery/blind planes** (`~0.35 m` behind glass — matching the pale curtains visible inside casements in `S04, S07, S10, S13`!) with semi-reflective architectural glass (`IOR 1.50`, low transmission/dark interior backing) so exterior renders show zero hollow black voids, sky see-throughs, or slab-cuts across windows.
- **Catalog of Public Interior Evidence Found (for future interior pass reference only):**
  1. **Wood Hall (`FID 64`):** `RGCollaborative` (`Image1–Image3` cached in `cache/.../refs/photos/`, `S07b`): lower-level blue/orange study lounge (`2×2` transomed casements), purple/green main living room with ornamental plaster ceiling, stone fireplace & oak bookcases.
  2. **Warren Hall (`FID 63`):** `SchoolDesigns` (`1208asu064a–066a`, `1208asu065a–e` cached): restored ornamental/coffered lounge with limestone mantel & quarter-sawn oak wainscot, polychrome lobby tile, basement laundry/lounge supergraphics.
  3. **Windsor Dining Court (`FID 66`):** `Purdue e-Archives` (`pbuildings/2836, 2995, 3037`) & `SchoolDesigns` (`611asu027b–d`, `808asu075b–e`): earth-toned clay tile, oak-paneled dining rooms, gas fireplace lounge, and open-kitchen curved wood-slat servery stations.
  4. **Generic Room Diagrams:** `Purdue Housing` (`windsor_rmlayout_1.svg`, `windsor_rmlayout_2.svg` — generic `14 × 16 ft` single/double room furniture illustrations).

---

## 8. Explicit Gap & Conflict Register (`research_standard.md` §8)

| Gap ID | Affected Component & Face | Why Evidence is Incomplete & Sources Exhausted | Modeling Constraint & Effect on Accuracy |
|---|---|---|---|
| **`G1`** | **`FID 64` Wood Hall — West / NW / SW Outer N. Russell St Facades (`D01–D13`) & 1F SW Flat Wing Exterior (`D14–D20`)** | No close public ground-level street photograph along N. Russell Street was found in Wikimedia Commons (`geosearch` + text), Purdue e-Archives (`323` records checked under *Windsor*, *Wood*, *West Hall*, *Russell St*), RGCollaborative, or Purdue Housing. | **Low–Moderate impact:** Exact 62-vertex plan steps (`D01–D20`), `48.1°` roof slopes (`+17.74 m`), 1F SW flat EPDM deck (`+2.01/+2.57 m`), OSM West entrance/steps (`(-55.1, -24.1)`), and lower-wing `2×2` transomed window geometry (`S07b`) are all **Measured/Observed**; only exact West/SW bay-by-bay dormer vs. flush eave grouping is estimated from Scholer's `~4.1 m` module. |
| **`G2`** | **`FID 66` Windsor Dining Court — Sunken East Courtyard Glazed Wall (`C15–C29`) & SW Service Apron (`C47–C05`)** | Public exterior photography covers the NW `'WINDSOR DINING'` arch & vestibule (`S16`) and overhead 3-inch orthophotos (`S01/S02`), while `e-Archives` and `SchoolDesigns` publish 11 interior photos (`showing multi-pane Tudor windows from inside`) rather than a close exterior shot from the sunken courtyard. | **Low–Moderate impact:** Exact stepped East footprint (`C15–C29`), accessible door positions (`WDC1`, `WDC3`), `+2.12 m` deck coping, and `+9.83 m` E–W slate gable above `C19–C25` are **Measured** (`S01–S03, S18`); multi-pane brick/limestone storefront divisions between `WDC1/WDC3` are constrained estimates. |
| **`G3`** | **`FID 65` Vawter Hall — Mid-Section of NW Outer Wing (`V45`, `L = 17.0 m`)** | Summer tree canopy screens `V45` in `S13`, while `S16` captures the SW half (`VAWT7` 1F plinth `V48–V50` + `V53–V55`). | **Minor impact:** Roof plane (`48.11°`), chimney `VC-3`, `VAWT7` (`+4.28 m`), `V37` corner bay (`S13`), and OSM door `8680003910` are verified; the `3` regular bays along `V45` follow Vawter's verified NE twin arm (`V33` in `S14`) and Warren's `W05–W10` (`S10`). |
| **`G4`** | **Purdue ArchivesSpace Agent Pages (`corporate_entities/671, 779, 989`) & Archival Mislabels (`pb/1413`, `pb/2006`)** | `archives.lib.purdue.edu` returned HTTP `403` to automated requests on 2026-12-08 (not bypassed per hard rules). Separately, e-Archives `pbuildings/1413` ("Wood") and `pbuildings/2006` ("Vawter") carry mislabeled catalog titles. | **Zero visual blocker:** Historical dates and straight-lobby-axis facts from ArchivesSpace are preserved in `audit/windsor_halls/evidence.md` and independently verified by `S02b, S14, S18`; `pb/1413` and `pb/2006` are geometrically proven to depict **Warren Hall (`FID 63`)** via the Tired Boy fountain loop, `W10` polygonal bay, and `W19` 2-story stone oriel. |
