# Bill and Sally Hanley Hall (`massing_hanley_hall_c8a4551`) — Second-Pass Exterior Construction Dossier

- **Canonical Asset ID:** `massing_hanley_hall_c8a4551` (`modular/buildings/massing_hanley_hall_c8a4551.blend`, builder `modular/buildings/build_massing_hanley_hall_c8a4551.py`)
- **Official Building Name & Code:** Bill and Sally Hanley Hall (`HNLY`, Purdue Facility `#163`)
- **Street Address:** `1202 Mitch Daniels Blvd` (formerly `1202 W. State Street`), West Lafayette, IN `47907-2055`
- **Second-Pass Scope & Rank:** Rank `152` | Owner: `Rossen` | Mode: **`exterior_only`**
- **Reference State & Target Date:** **2023–2026 post-completion steady state** (exterior unchanged since October 2011 dedication; verified across 2017–2026 ground photography and 2018/2023 IGIO 3-inch leaf-off orthophotos).

---

## 1. Provenance, Program & Basement Verification

| Attribute | Verified Value | Primary Source |
| :--- | :--- | :--- |
| **Architect / Engineer** | **VOA Associates, Inc.** (Chicago, IL; project leader Michael Emerson, Purdue BS '88; firm later acquired by Stantec); civil/survey WBE **Schneider Corporation** | Purdue Board of Trustees Minutes (`bot:32190` 2008-07-11, `bot:34611` 2009-11-13) |
| **General Contractor** | **Pepper Construction Company of Indiana, LLC** (Indianapolis, IN) | Purdue BOT Minutes (`bot:34556` 2009-09-25; `$11.5M` project budget) |
| **Construction & Dedication** | Constructed `2009 – May 2011`; dedicated `October 7 / October 10, 2011` | Purdue News Archive (2011, 2016) & MFRI History (`SP-SRC-01`) |
| **Gross Area** | `32,770 GSF` (`22,500 ASF` per BOT approval; `34,064 sq ft` in Purdue GIS `BuildingShapesZip4` `FID 672`) | Purdue BOT `bot:34611`; Purdue GIS `OBJECTID 310` |
| **Program / Occupants** | Dept. of Human Development & Family Science (HDFS), Military Family Research Institute (MFRI), Center on Aging and the Life Course, Center for Families, Center for Early Learning (3F), and **Ben and Maxine Miller Child Development Laboratory School (MCDLS)** (1F + North Playground) | HHS News (`SP-SRC-03`), MCDLS 2026–2027 Parent Handbook (`DOC-02`) |
| **Stories & Basement** | **3 stories above grade (`1F, 2F, 3F`); ZERO basement** (MCDLS 2026–2027 Parent Handbook p. 40 explicitly states Hanley Hall has no basement and uses its reinforced 1F central corridor/restrooms as tornado shelter, whereas neighboring Fowler House has a basement) | `DOC-02` (`2026-2027-MCDLS_Parent_Handbook.pdf`, p. 40) |

---

## 2. Coordinate Contract, Datum & Neighbor Boundaries (`CRITICAL`)

1. **Direct Campus World-Coordinate Asset (`origin: null` in `manifest.json`):**
   - `manifest.json` registers `massing_hanley_hall_c8a4551` with `"kind": "massing"` and `"origin": null`, linked directly at world `(0, 0, 0)` in `purdue_campus_master.blend` without an `Origin_*` offset marker.
   - **Mandatory Builder Contract:** Create top-level collection `Asset_massing_hanley_hall_c8a4551` containing empty `AssetRoot` at world `(0.0, 0.0, 0.0)` (`rotation = (0,0,0)`, `scale = (1,1,1)`), and keep **all mesh vertices in direct campus world coordinates**:
     $$X = (\text{lon} + 86.9137) \times 111412.84 \times \cos(40.4274^\circ) = (\text{lon} + 86.9137) \times 84815.695\text{ m}$$
     $$Y = (\text{lat} - 40.4274) \times 111040.0\text{ m}$$
   - *(Note: The legacy first-pass asset omitted `AssetRoot` entirely; the second-pass rebuild MUST parent all Hanley objects under `AssetRoot` at `(0,0,0)` while keeping world-space XY positions intact so `no_footprint_regression` passes cleanly.)*

2. **Vertical Datum & `Z_min == 0.000 m` Rule (`sp_render.py` Compatibility):**
   - **2018 USGS 3DEP LiDAR Datum (`Tile 29951885_12`):** Perimeter Class-2 ground median = **`191.521 m` NAVD88 (`628.35 ftUS`)** $\equiv$ **`Z = 0.000 m`**.
   - **Site Grade Slope Note:** Natural terrain rises ~`1.46 m` from West to East: West Drop-Off Turnaround (`X ≈ -805 m`) is at `190.40 m` (`-1.12 m`), North Playground (`Y ≈ -280 m`) is at `191.57 m` (`+0.05 m`), South Bioswale walk is at `191.72 m` (`+0.20 m`), and East Courtyard is at `191.86 m` (`+0.34 m`). In reality, the West Turnaround grade drop is absorbed by a short exterior concrete stair flight with red-brick cheek walls (`SP-SRC-05`).
   - **Strict `Z >= 0.000 m` Constraint:** Because `tools/sp_render.py` places `SP_Ground` at `min(v.z)` across the asset, **NO geometry (foundation, plinth, or West stair base) may extend below `Z = 0.000 m`**. Set the building base/limestone water table bottom at `Z = 0.000 m`; represent the West Turnaround stair (`X = -801.5..-796.8 m`) with its bottom tread resting at `Z = 0.000 m` rising `+0.55 m` (`3–4` risers) to a raised West entry landing (`Z = +0.55 m`), so `SP_Ground` stays flush with the `Z = 0.000 m` building base on all four sides.

3. **East Boundary & 2nd-Floor Fowler Memorial House Skybridge (`OSM way/1072474689`):**
   - Neighboring **Fowler Memorial House (`massing_fowler_memorial_house_9970560`, `OSM way/283275001`)** begins at `X = -746.41 m` (and `X = -742.92 m` at `Y = -293.6..-290.1 m`). **Never place geometry east of `X = -752.78 m` that could overlap Fowler House or trigger `no_footprint_regression` (>2.0 m bbox shift).**
   - Spanning between Hanley's East Wing (`X = -755.82 m`) and Fowler House (`X = -742.92 m`) at `Y = -293.59..-290.07 m` (`width = 3.52 m`) is an **enclosed 2nd-floor composite-metal skybridge (`OSM way/1072474689`: `building=yes, bridge=yes, layer=1`)**, verified in `SP-SRC-01`, `SP-SRC-02`, `SP-SRC-08`, and 3DEP LiDAR (`roof top Z = 9.31 m`, `soffit Z = 4.85 m`, height `4.46 m`).
   - **Boundary Modeling Rule:** Hanley's existing verified footprint X-range is `[-805.811, -752.779]`. Model the **2nd-floor medium-gray metal skybridge root/collar** projecting east from Hanley's East brick wall (`X = -755.82 m`) out to Hanley's eastern eave/canopy boundary **`X = -752.80 m`** (`Y = -293.59..-290.07 m`, `Z = 4.85..9.31 m`, capped cleanly at `X = -752.80 m`), and record the remaining `9.88 m` inter-building span (`X = -752.80..-742.92 m`) in `TODO_handoff.md` so `no_footprint_regression` stays within `0.02 m` of baseline!

---

## 3. Dual-Grid Plan & 6-Volume Architectural Decomposition

First-pass failed (`r3 = 8.1`, with severe north/roof defects) because it extruded the union of the 1-story playground wing and 3-story spine to `14.80–16.08 m` with a single flat box roof. In reality (`SP-SRC-01` through `SP-SRC-12`), VOA Associates organized Hanley Hall on **two intersecting structural grids** separated by a **`15.00°` hinge (`13.86°` vs `-1.14°`)** at `X = -765.55 m`:

- **Grid A — Angled Spine Frame `(u_sp, v_sp)` (`+13.86°` CCW from +X):**
  - Origin `O_sp = (-801.410, -317.461)` (SW brick corner pier outer corner, `CAD V70`).
  - Unit axes: $\hat{u}_{sp} = (\cos 13.86^\circ, \sin 13.86^\circ) = (0.97088, 0.23955)$ (ENE along South facade); $\hat{v}_{sp} = (-0.23955, 0.97088)$ (NNW perpendicular across spine).
- **Grid B — Orthogonal East & North Frame (`-1.14°` CW from +X, i.e., `88.86°` N-S):**
  - Governs the 3-story East Wing (`X = -765.53..-755.52 m`) and the 1-story North Playground Classroom Wing (`X = -796.27..-765.53 m`, North wall along `Y = -284.57..-285.18 m`).

### Summary Table of the 6 Architectural Volumes (`Z0 = 191.521 m NAVD88`)

| Vol | Architectural Element | Plan Extent (World XY or Spine `u_sp, v_sp`) | Wall / Fascia Top `Z` | Roof / Ridge `Z` (3DEP LiDAR) | Roof Form & Material |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **V1a** | **3-Story Angled Main Spine** | `u_sp = 9.18..36.91 m` (merges into V2 at `X=-765.55`), `v_sp = 0.00..18.09 m` (`width = 18.09 m`) | 2F brick belt: `Z = 9.65 m`; Recessed 3F clerestory head / soffit: `Z = 13.45 m` (outer drip `Z = 12.80 m`) | Hipped ridge ring: **`Z = 15.55 m`** (`IQR 15.51–15.62 m`); `1.30 m` eave overhang on S & N | **`5:12` (`22.6°`)** standing-seam dark bronze metal hipped slopes framing **V1c** |
| **V1b** | **3-Story Narrower SW Nose** | `u_sp = 0.00..9.18 m`, `v_sp = 0.00..12.37 m` (`main west wall v_sp = 0.00..9.96 m`, north return `9.96..12.37 m`) | 2F brick belt: `Z = 9.65 m`; 3F clerestory head / soffit: `Z = 13.45 m` (drip `Z = 12.80 m`) | West hipped ridge: **`Z = 15.10–15.50 m`**; `1.30 m` S & W eave overhang (to `X = -805.81 m`) | **`5:12`** standing-seam dark bronze hipped roof (3-slope hip nose) |
| **V1c** | **Central Recessed Mechanical Roof Well** | Inside V1a roof: `u_sp ≈ 14.5..36.0 m`, `v_sp ≈ 6.5..13.0 m` (`~21.5 m × 6.5 m`) | Surrounded on all 4 sides by the `Z = 15.55 m` ridge ring (`0.35 m` inner curb) | Flat deck median: **`Z = 15.20 m`** (`n=243, IQR 15.18–15.23 m`); **2 white RTU curbs** at `Z = 15.55–15.70 m` | Light-gray / dark-weathered **flat EPDM membrane** + 2 low white rectangular RTU/skylight curbs (`SP-SRC-08, 09, 12`) |
| **V2** | **3-Story Orthogonal East Wing** | `X = -765.53..-755.52 m` (`width = 10.01 m`), `Y = -308.81..-280.37 m` (`length = 28.44 m`; projects **`4.81 m` N** of V3!) | 2F brick belt: `Z = 9.65 m`; 3F soffit: `Z = 13.45 m` (outer eave drip `Z = 12.80 m`, `1.85 m` E/N/S overhang) | N–S hipped ridge (`X = -760.5 m`): **`Z = 15.58 m`** (`max 15.63 m`) | **`4.9:12–5.0:12` (`22.2°`)** standing-seam dark bronze hipped roof (hipped at N end `Y=-278.5 m` and S end `Y=-311.3 m`) |
| **V3** | **1-Story North Playground Classroom Wing** | `X = -796.27..-765.53 m`, South joins V1a North wall (`v_sp = 18.09 m`), North wall `Y = -284.57..-285.18 m`; **Recessed Entry Alcove** at `X = -785.56..-780.00 m, Y = -286.88..-284.75 m` (`5.56 m × 2.13 m`) | Composite metal fascia/parapet cap: **`Z = 5.00 m`** (`bottom of fascia band Z = 4.10 m`); Alcove canopy projects `1.15 m` N (`Y = -283.73 m`) | Flat EPDM roof deck: **`Z = 4.79 m`** (`n=362, IQR 4.75–4.82 m`); parapet `Z = 5.00 m` | **Black EPDM membrane** inside `0.21 m` parapet rim, wrapped externally by smooth silver-champagne composite metal fascia (`SP-SRC-03, 04, 08, 12`) |
| **V4** | **East Courtyard Entrance Canopy** | Projects East from V2 (`X = -756.05..-752.80 m`, `depth = 3.25 m`), `Y = -307.90..-299.90 m` (`length = 8.00 m`) | Smooth champagne-silver metal box fascia: **`Z = 4.05..5.00 m`** (`0.95 m` deep fascia; flat soffit `Z = 4.05 m`) | Flat canopy top: **`Z = 5.00 m`** (`LiDAR p90 = 5.03 m`) | Champagne-silver composite aluminum rainscreen panels (`6` vertical bays on E face) + dark open-joint reveals (`SP-SRC-01c`) |
| **V5** | **West Turnaround Canopy & Exterior Stairs** | Recessed entry wall at `u_sp = 9.18 m, v_sp = 12.37..19.10 m`; Canopy projects WNW to `X = -800.1 m` (`~3.4 m` overhang); Stairs `X = -801.5..-796.8 m` | Entry canopy fascia: **`Z = 4.05..4.95 m`** (`soffit Z = 4.05 m`); Brick stair cheek walls w/ limestone coping `Z = 0.00..1.45 m` | Canopy top: **`Z = 4.95 m`** (plus upper 2F/clerestory overhang above recess at `Z ≈ 7.8 m` in LiDAR) | Champagne-silver composite metal canopy + black steel picket stair guardrail (`SP-SRC-05`) |
| **V6** | **2nd-Floor Fowler Skybridge Collar** | `X = -755.82..-752.80 m` (`3.02 m` stub within Hanley eave bbox), `Y = -293.59..-290.07 m` (`width = 3.52 m`) | Elevated box soffit: **`Z = 4.85 m`** (clears ground walk); top parapet: **`Z = 9.31 m`** | Flat bridge roof: **`Z = 9.31 m`** (`LiDAR med = 9.31 m, p90 = 9.35 m`) | **Medium cool-gray** composite metal panels (`4` vertical courses) + 2-pane South picture window (`SP-SRC-01c, 02`) |

---

## 4. Floor-to-Floor Vertical Schedule & Defining Architectural Profiles

Derived jointly from 2018 USGS 3DEP LiDAR (`Z0 = 191.521 m`), brick course counting in `SP-SRC-01b` / `SP-SRC-01c` (`modular brick course = 0.0677 m / 3 courses per 8 in = 0.2032 m`), and CAD pier proportions (`2.235 m = 7'-4"` bay width):

| Vertical Zone / Datum | Elevation `Z` (m) | Profile / Depth (`m` relative to main brick wall face `0.00 m`) | Visual Verification |
| :--- | :--- | :--- | :--- |
| **Building Base / Indiana Limestone Water Table** | `0.000 .. 0.360` | `+0.025 m` proud on S/E 3-story brick piers (`flush` brick to grade on N 1F playground shelter walls) | `SP-SRC-01c`, `SP-SRC-06` |
| **1F Storefront / Window Glazing Zone** | `0.360 .. 3.550` (`door head 2.20 m + transom 3.55 m`) | CAD brick pocket reveal `-0.038 m` (curtainwall groups) to `-0.114 m` (punched bays); aluminum frame `-0.14 m`; glass `-0.18 m` | `SP-SRC-01b`, `SP-SRC-01c`, `DOC-03` |
| **1F Slender-Pier Limestone Accent Blocks** | `1.350 .. 1.820` (`~7 brick courses = 0.47 m`) | `+0.015 m` proud smooth buff Indiana limestone block set exclusively in **`0.610 m (2'-0")` intermediate piers** (absent from `1.219 m` & `1.016 m` wide piers!) | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-04` |
| **Inter-Story Spandrel (`1F Head -> 2F Sill`)** | `3.550 .. 5.250` (`1.70 m` tall) | **SE Return (`S42`):** `-0.08 m` flush off-white/cream composite metal spandrels (`2` vertical panels per bay). **Main Spine & Wings:** `0.00 m` running-bond red brick spandrel + `-0.02/+0.03 m` cream limestone sill (`5.10..5.25 m`) | `SP-SRC-01`, `SP-SRC-01b` |
| **1F Wing & EntryCanopies (`V3, V4, V5`)** | `4.050 .. 5.000` (`EPDM deck 4.79 m`) | Cantilevered `+3.25 m` (East `V4`), `+3.40 m` (West `V5`), `+1.15 m` (North Alcove `V3`); crisp `0.95 m` composite metal fascia with `0.015 m` dark open-joint reveals | `SP-SRC-01c`, `SP-SRC-03`, `SP-SRC-05`, `SP-SRC-12` |
| **2F Window Glazing & Limestone Lintels** | `5.250 .. 8.150` (`lintel 8.15..8.42 m`) | Glass at `-0.18 m` (`2` equal vertical panes per `2.235 m` bay, central `0.06 m` silver-anodized mullion); buff limestone accent blocks in `0.610 m` piers at `Z = 6.75..7.22 m`; `0.27 m` cream limestone lintel header (`+0.02 m`) | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-03` |
| **2F Upper Brick Spandrel & Continuous Belt Course** | `8.420 .. 9.650` (`belt course 9.40..9.65 m`) | `1.00 m` continuous brick parapet/frieze capped by a **continuous `0.25 m` cream limestone coping/belt course (`+0.04 m` drip)** around all 3-story volumes (`V1a, V1b, V2`) | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-03` |
| **3F Recessed Clerestory Ribbon & Columns** | `9.650 .. 13.450` (`3.80 m` tall) | **Wall/glazing recessed `-0.55 m` behind 2F brick face!** Free-standing **cylindrical painted steel columns (`Ø 0.26 m`)** centered at `-0.22 m` in front of clerestory mullions (`2.845 m` / bay-module spacing) | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-03` |
| **Deep Projecting Soffit & Standing-Seam Eave** | Soffit `13.45 m` -> outer drip `12.80 m` | Projects **`+1.30 m` to `+1.85 m` outward** beyond 2F brick wall (`+1.85 m` to `+2.40 m` beyond recessed 3F clerestory!); paneled matte off-white metal soffit + dark bronze `0.28 m` multi-stepped metal fascia | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-11` |

---

## 5. Per-Face & Per-Floor Opening Schedule (VOA CAD + Photo Verified)

Purdue GIS `OBJECTID 310` (`purdue_campus_gis_hanley.json`, `95` segments `S01..S95`) directly preserves VOA Associates' CAD exterior masonry & curtainwall offsets:
- **Standard Bay Module:** `2.235 m (7'-4")` glazed window width + `0.610 m (2'-0")` slender brick pier (with limestone accent blocks).
- **Standard 3-Bay Curtainwall Group:** `3 × 2.235 m + 2 × 0.610 m = 7.920 m (26'-0")`.
- **Major Structural Brick Piers:** `1.219 m (4'-0")` interior structural piers and `1.016 m (3'-4")` corner piers (solid brick, NO mid-height limestone accent blocks).

### 5.1 South Elevation — SE Orthogonal Return (`V2 South`, `S40–S44`, length `9.49 m`, bearing `178.86°`)
- **Horizontal Layout (E to W, `X = -756.09 -> -765.58 m`):** `[1.016 m SE corner pier S40]` — **`[7.920 m 3-Bay Curtainwall Group S42: 2.235 m bay + 0.610 m slender brick pier + 2.235 m bay + 0.610 m slender brick pier + 2.235 m bay]`** — `[0.555 m kink pier S44]`.
- **1F & 2F:** Each `2.235 m` bay has `2` vertical silver-anodized panes (`1F Z = 0.36..3.55 m`, `2F Z = 5.25..8.15 m`) linked vertically by **off-white/cream flush composite metal spandrel panels (`Z = 3.55..5.25 m`)** and topped by a **continuous `7.920 m` limestone lintel (`Z = 8.15..8.42 m`)**. Slender `0.610 m` brick piers carry buff limestone blocks on both 1F and 2F (`SP-SRC-01b`, `SP-SRC-02`).
- **3F Clerestory (`Z = 9.65..13.45 m`, recessed `-0.55 m`):** Continuous `3` clerestory bay modules (`2` panes each = `6` lights) behind cylindrical columns under the deep white soffit (`kinks 15.0°` cleanly in the soffit & fascia at `X = -765.58 m`).

### 5.2 South Elevation — Angled Main Spine & SW Nose (`V1a + V1b South`, `S45–S69`, length `36.91 m`, bearing `-166.14°`)
- **Horizontal Layout (E to W, `u_sp = 36.91 -> 0.00 m`):** **Four identical `7.920 m` 3-bay groups (`12` window bays total!)** separated by `1.219 m (4'-0")` solid brick piers:
  1. `[0.557 m kink pier S45]` (`u_sp = 36.91..36.35`)
  2. **Group 1 (`S47 = 7.920 m`, `u_sp = 36.35..28.43`):** `3 × 2.235 m` 2-pane bays + `2 × 0.610 m` slender brick piers w/ limestone blocks.
  3. **Wide Pier 1 (`S49 = 1.219 m`, `u_sp = 28.43..27.21`):** Solid red brick.
  4. **Group 2 (`S51 = 7.920 m`, `u_sp = 27.21..19.29`):** `3 × 2.235 m` 2-pane bays + `2 × 0.610 m` slender brick piers w/ limestone blocks.
  5. **Wide Pier 2 (`S53 = 1.219 m`, `u_sp = 19.29..18.07`):** Solid red brick.
  6. **Group 3 (`S55 = 7.920 m`, `u_sp = 18.07..10.15`):** `3 × 2.235 m` 2-pane bays + `2 × 0.610 m` slender brick piers w/ limestone blocks.
  7. **Wide Pier 3 (`S57 = 1.219 m`, `u_sp = 10.15..8.94`):** Solid red brick at V1a/V1b nose junction.
  8. **Group 4 — SW Nose (`S59–S67 = 7.920 m`, `u_sp = 8.94..1.02`):** `3 × 2.234 m` punched 2-pane bays (`0.114 m` brick reveal) + `2 × 0.609 m` slender brick piers w/ limestone blocks.
  9. `[1.015 m SW corner pier S69]` (`u_sp = 1.02..0.00`).
- **1F & 2F Distinction from SE Return:** Unlike `S42`, all `12` angled-spine bays (`Groups 1–4`) have **running-bond red brick spandrels (`Z = 3.55..5.10 m`)** between 1F and 2F, individual cream limestone sills (`5.10..5.25 m`), and individual `2.235 m` cream limestone lintels (`8.15..8.42 m`) (`SP-SRC-01b`).
- **3F Clerestory (`Z = 9.65..13.45 m`, recessed `-0.55 m`):** Continuous glazed clerestory ribbon (`24` panes / `12` paired bays) behind **13 cylindrical painted steel columns** aligned with the piers/mullions beneath the `1.30 m` overhanging white soffit (`SP-SRC-01b`).

### 5.3 East Elevation — Courtyard Canopy, Blind Core Wall, Skybridge & NE Storefront (`V2 East`, `S15–S39`, length `28.44 m`, bearing `88.86°`)
- **South Zone — Main East Entrance (`S34–S39`, `Y = -308.81..-299.87 m`, length `8.94 m`):**
  - `[1.016 m SE corner pier S39]` (with black dome wall sconce at `Z = 2.55 m`) + **3 bays (`S37 = 2.235 m` + `0.610 m` slender pier + `2.235 m` bay + `0.610 m` slender pier + `2.235 m` bay = `7.925 m`)**.
  - **1F (`under V4 Canopy Z = 4.05..5.00 m`):** Southmost bay (`S37`) = **anodized champagne-silver double glazed entrance doors** (`"Hanley Hall"` lettering, overhead transom, stainless square bollard in plaza); middle & north bays = full-height 2-pane storefront windows (`SP-SRC-01c`).
  - **2F:** Three `2.235 m` 2-pane windows (`Z = 5.25..8.15 m`, upper halves visible above `Z = 5.00 m` canopy top) with limestone lintels (`SP-SRC-01c`).
  - **3F:** Two paired glazed clerestory bays over the south half (`Y = -307.8..-302.5 m`), transitioning northwards into **flush off-white/cream insulated metal blind panels** (`no glass`, protecting the elevator/stair core) while **cylindrical steel columns continue at regular spacing** in front of the blind panels (`SP-SRC-01c`)!
- **Middle Zone — Elevator/Stair Core Wall & Fowler Skybridge (`S20–S33`, `Y = -299.87..-288.88 m`, length `10.99 m`):**
  - **CRITICAL PHOTO FINDING (`SP-SRC-01c`):** CAD recesses `S23, S27, S31` (`three 2.235 m bays` separated by `1.219 m` & `0.610 m` piers) are **architectural recessed BLIND BRICK infill panels (`-0.076 m` reveal)** — **NOT glass windows!** They retain cream limestone base sills, square limestone pier blocks in the `0.610 m` piers, and horizontal `2.235 m` cream limestone lintel bands at 1F head (`Z = 3.55 m`) and 2F head (`Z = 8.15 m`), plus a **recessed single service door** (`Y ≈ -293.8..-292.7 m`) tucked directly beneath the **2F Fowler Skybridge (`V6`, `Y = -293.59..-290.07 m`, `Z = 4.85..9.31 m`)**.
- **North Zone — NE Projecting Wing Face (`S15–S19`, `Y = -288.88..-280.37 m`, length `8.51 m`):**
  - **`7.925 m` 3-Bay Glazed Group (`S17`)** + `1.016 m` NE corner pier (`S15`): Three `2.235 m` 2-pane glazed bays separated by `0.610 m` slender brick piers across **1F** (visible beneath skybridge behind black ornamental steel playground fence in `SP-SRC-01c`), **2F**, and **3F clerestory**.

### 5.4 North Elevation — Projecting 3F East Wing, 1F Classroom Wing & Set-Back 3F Spine (`SP-SRC-03, SP-SRC-04`)
- **East 3F Projecting Wing — North Face (`V2 North`, `S10–S14`, `X = -755.52..-765.53 m`, `Y = -280.37..-280.57 m`, width `10.01 m`):**
  - `[1.016 m NE pier S14]` — **`[7.920 m 3-Bay Group S12: 3 × 2.235 m 2-pane bays + 2 × 0.610 m slender brick piers w/ limestone blocks]`** — `[1.016 m NW pier S10]`.
  - **1F:** Full-height storefront glazing (`SP-SRC-04`). **2F:** Three `2.235 m` 2-pane windows w/ limestone sills & lintels (`SP-SRC-03`). **3F:** Recessed 3-bay glazed clerestory + `4` cylindrical columns under `1.85 m` hipped roof overhang (`SP-SRC-03`).
- **East 3F Projecting Wing — West Return (`V2 West`, `X = -765.53 m`, `Y = -280.57..-290.00 m`):**
  - Ground level (`Y = -280.57..-285.18 m`, `4.61 m` projection north of V3): `S08 = 2.240 m` recessed glazed bay between `1.016 m` & `1.36 m` brick piers.
  - Upper 2F (`above V3 Z = 5.00 m` roof, `Y = -280.57..-289.5 m`): **3 punched 2-pane windows** visible in `SP-SRC-03`!
- **1-Story North Playground Classroom Wing (`V3 North`, `S02–S06`, `X = -765.53..-796.27 m`, length `30.74 m`, parapet `Z = 5.00 m`):**
  - **East Classroom Curtainwall (`S06`, `X = -765.53..-780.00 m`, length `14.47 m`):** Continuous tall silver-anodized aluminum classroom storefront (`Z = 0.15..4.10 m`, **`7` structural window bays** with lower vision panes + upper transom lights visible in `SP-SRC-03` & `SP-SRC-04`) beneath a continuous `0.90 m` smooth silver-champagne composite metal fascia (`Z = 4.10..5.00 m`).
  - **Recessed Playground Entry Alcove (`S03–S05`, `X = -780.00..-785.56 m`, width `5.56 m`, recessed `2.13 m` south to `Y = -286.88 m`):** Clad in champagne-silver metal wall panels with glazed playground vestibule door + sidelights (`SP-SRC-04`), sheltered by a `5.56 m × 1.15 m` projecting metal canopy (`Y = -283.73 m`, `Z = 4.10..5.00 m`).
  - **West Classroom / Support Wall (`S02`, `X = -785.56..-796.27 m`, length `10.71 m`):** Running-bond red brick wall (`SP-SRC-06`) + western classroom glazing bays under the continuous `Z = 5.00 m` silver-champagne metal parapet fascia.
- **Set-Back 3-Story Main Spine — North Upper Face (`V1a North`, `v_sp = 18.09 m`, rising `Z = 5.00..13.45 m` behind V3 flat roof):**
  - Visible in `SP-SRC-03`: **2F red-brick wall** with punched `2.235 m` 2-pane windows + cream limestone lintels, continuous `Z = 9.65 m` limestone belt course, and **recessed 3F glazed clerestory ribbon** with cylindrical columns under the `1.30 m` overhanging white soffit.

### 5.5 West Elevation — SW 3-Story Nose, Turnaround Entry Canopy & 1F Mechanical Wall (`SP-SRC-05`, `DOC-03`)
- **SW 3-Story Nose — West Wall (`V1b West`, `S70–S82`, `u_sp = 0.00 m`, `v_sp = 0.00..9.96 m`, width `9.96 m`, bearing `+103.85°`):**
  - CAD-verified `3-bay` layout (`exact mirror of V2 North`): `[1.012 m SW pier S70]` — `[2.236 m bay S72]` — `[0.610 m slender pier S74]` — `[2.236 m bay S76]` — `[0.610 m slender pier S78]` — `[2.237 m bay S80]` — `[1.016 m NW pier S82]`. Model as 3-story brick pier & `2-pane` window bays (`1F, 2F`) + recessed 3F clerestory under the west `5:12` hipped eave (`note Gap G-01: ground foliage/angle means upper 2F/3F glass vs blind infill on S72–S80 is inferred from CAD + South/East precedent`).
- **SW Nose North Step-In (`S83–S86`, `v_sp = 9.96..12.37 m, u_sp = 0.00..9.18 m`):** Solid running-bond red brick return (`8.14 m` along `+13.86°`) framing the south side of the West Turnaround entry court.
- **West Turnaround Recessed Main Entry (`V5`, `S87–S95`, `u_sp = 9.18 m`, `v_sp = 12.37..19.10 m`, width `6.73 m`, directly verified in `SP-SRC-05`):**
  - `[0.636 m brick pier S87]` — **`[2.897 m (9'-6") anodized silver-champagne double glazed entry doors S89 with "Hanley Hall" transom + dark wall sconce]`** — `[0.508 m mullion/pier S91]` — **`[1.675 m glazed sidelight bay S93]`** — `[1.018 m corner pier S95]`.
  - Sheltered by the cantilevered champagne-silver composite metal canopy (`Z = 4.05..4.95 m`) and approached by the **concrete exterior stair flight (`3–4` risers in model keeping `Z >= 0.000 m`)** flanked by red-brick cheek walls with `0.12 m` cream Indiana limestone coping and a matte-black painted steel picket guardrail (`SP-SRC-05`).
- **1-Story Classroom Wing — West Wall (`V3 West`, `S01`, `X = -796.51..-796.27 m, Y = -296.74..-284.57 m`, length `12.16 m`, directly verified in `SP-SRC-05`):**
  - Running-bond red brick wall topped by the `Z = 4.10..5.00 m` champagne-silver composite metal parapet fascia. Contains **one tall paired terracotta/brick-red architectural mechanical intake louver** (`~1.6 m × 2.4 m` near south half, right next to the West canopy!) and **one punched aluminum window** (`~1.2 m × 1.8 m`) further north (`SP-SRC-05`).

---

## 6. Multi-View Material, Color & Finish Calibration

Cross-checked across sunny summer (`SP-SRC-01`, `SP-SRC-03`), overcast/shaded (`SP-SRC-04`, `SP-SRC-05`), close-up (`SP-SRC-06`), and leaf-off/leaf-on orthophotos (`SP-SRC-08..10`):

| Material Slot | Real-World Finish | Calibrated Linear / sRGB Base Hex & PBR Roughness | Multi-View Evidence |
| :--- | :--- | :--- | :--- |
| **`Brick_Hanley_RunningBond`** | Modular clay face brick in running bond: warm medium terracotta-red (`~85%`) blended with dark manganese-brown flashed stretchers (`~15%`) and light warm-buff mortar (`0.010 m` joints) | Base sRGB `#9E4B37` with `#52342C` flashed variation & `#C9BEA9` mortar (`Roughness 0.82`) | `SP-SRC-01b`, `SP-SRC-05`, `SP-SRC-06` (avoid flat procedural color — bake subtle course/variegation texture!) |
| **`Limestone_Indiana_Buff`** | Smooth-sawn warm cream/buff Indiana limestone water table, window sills, lintels, `0.610 m` pier accent blocks, stair coping, and continuous `Z = 9.65 m` belt course | sRGB `#DDD3BE` (`Roughness 0.68`) | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-04`, `SP-SRC-05` |
| **`Metal_Composite_Champagne`** | Smooth satin champagne-silver / warm light-gray aluminum composite rainscreen panels (`Alucobond`-style) with `15 mm` dark open-joint reveals on East Canopy (`V4`), West Canopy (`V5`), and 1F Wing Fascia/Alcove (`V3`) | sRGB `#CFCBC2` (`Metallic 0.35`, `Roughness 0.38`) | `SP-SRC-01c` (warm champagne cast in sun), `SP-SRC-03/05` (cool silver-beige in shade) |
| **`Metal_Spandrel_OffWhite`** | Matte cream/off-white insulated metal panels on SE Curtainwall spandrels (`S42`), East 3F blind bays (`S21–S33`), 3F cylindrical columns, and deep roof soffit panels | sRGB `#E6E3DA` (`Metallic 0.10`, `Roughness 0.45`) | `SP-SRC-01b`, `SP-SRC-01c` |
| **`Metal_Skybridge_MedGray`** | Medium cool-gray composite metal rainscreen panels (`4` courses high) on the 2F Fowler Skybridge (`V6`) — noticeably darker/cooler than the champagne East canopy! | sRGB `#8E9398` (`Metallic 0.40`, `Roughness 0.40`) | Direct side-by-side contrast in `SP-SRC-01c` & `SP-SRC-02` |
| **`Roof_StandingSeam_DarkBronze`** | Architectural standing-seam prefinished metal roof (`~0.45 m / 18 in` rib spacing, `0.04 m` standing ribs) + matching stepped eave fascia | sRGB `#4B4039` (`Metallic 0.45`, `Roughness 0.42`) | `SP-SRC-01b` (fascia), `SP-SRC-08`, `SP-SRC-09`, `SP-SRC-10` |
| **`Roof_EPDM_Black` / `Well_Gray`** | `V3` 1F flat roof: dark charcoal/black EPDM (`#2B2C2E`, `Roughness 0.85`). `V1c` central recessed roof well: weathered medium-light gray membrane (`#9A9B9E`) + white RTU curbs (`#E2E4E6`) | `#2B2C2E` / `#9A9B9E` | `SP-SRC-08`, `SP-SRC-09`, `SP-SRC-10` |
| **`Mullion_SilverAnodized` & `Glass`** | Clear satin silver-anodized aluminum curtainwall/window frames (`#BFC3C6`, `Metallic 0.75`, `Roughness 0.32`) + low-E neutral-green/blue architectural vision glass (`#2A3B3E`, `Roughness 0.08`, subtle interior blind/ceiling backing plane `0.4 m` behind glass so windows read with realistic depth rather than hollow black voids) | Frames `#BFC3C6`; Glass `#2A3B3E` | `SP-SRC-01b`, `SP-SRC-01c`, `SP-SRC-04` |

---

## 7. Interior Scope & Evidence Presence (`mode: exterior_only`)

- **Assigned Mode:** **`exterior_only`** (Rank `152`). Do **NOT** model full interior rooms, furniture, or multi-floor interior circulation.
- **Baseline Asset Check:** Legacy `massing_hanley_hall_c8a4551.blend` (`r3`) has `interior_status.level = "none"` (`0` interior rooms/meshes), so keeping `exterior_only` incurs **zero interior regression**.
- **Documented Interior Evidence Presence (for future passes):**
  1. `SP-SRC-07` (`https://www.purdue.edu/uns/images/2016/hanley-lobby.jpg`): Shows the 1F/2F East entrance lobby interior with warm wood-slat reception finishes, white drywall soffits, and daylight through the East/SE curtainwall.
  2. `SP-SRC-01b` (through 3F clerestory glass): Shows white acoustic tile ceilings with recessed `2×4 ft` parabolic troffer luminaires on 3F, and horizontal mini-blinds / warm office walls behind 2F South windows.
  3. `DOC-02` (`MCDLS 2026–2027 Parent Handbook`): Documents 1F layout conceptually (`4` child lab classrooms opening onto the North Playground, kitchen, observation booths, central reinforced tornado-shelter hallway/restrooms, and West keypad vestibule) and confirms **zero basement**.
- **Exterior Glazing Readability Tip:** Place a simple recessed dark-warm interior backing box (`-0.60 m` inset behind exterior glass, matte `#232528` with subtle `#D8D2C5` ceiling strips visible at upper clerestory angles) so glass reflections and mullions read cleanly without see-through backface artifacts.

---

## 8. Explicit Remaining Gaps

1. **`GAP-01` — SW 3-Story Nose West Wall (`S72–S80`) Upper 2F/3F Glazing Detail:** Purdue GIS CAD (`DOC-03`) explicitly surveys three `2.236 m` recessed window bays separated by `0.610 m` piers along `S72–S80`, matching the South SW nose (`S59–S67`) and North East-Wing face (`S12`). However, no unobstructed close-up ground photo looking ENE from the Mitch Daniels Blvd / MacArthur tree screen onto `S72–S80` was publicly available without Street View. *Builder action:* Model `S72–S80` using the exact CAD `3 × 2.236 m` 2-pane window + `0.610 m` limestone-block pier module matching `S59–S67`.
2. **`GAP-02` — Set-Back 3-Story North Spine (`V1a North`) Exact 2F Bay Count:** `SP-SRC-03` resolves the East end of `V1a North` above the `5.00 m` classroom roof (confirming 2F punched brick windows + 3F clerestory + overhanging white soffit), while the western half of `V1a North` is obscured by playground shade trees. *Builder action:* Mirror the Spine's `7.920 m / 1.219 m` structural grid along `v_sp = 18.09 m` from `Z = 5.00 m` upward.
3. **`GAP-03` — Inter-Building Fowler Skybridge Span (`X = -752.80..-742.92 m`):** Fully measured in LiDAR (`Z = 4.85..9.31 m`) and photography (`SP-SRC-01c, 02`), but extends beyond Hanley's `[-805.81, -752.78]` footprint bbox to `massing_fowler_memorial_house_9970560`. *Builder action:* Model the `3.02 m` skybridge collar (`X = -755.82..-752.80 m`) cleanly on Hanley and log the inter-building span in `TODO_handoff.md`.
