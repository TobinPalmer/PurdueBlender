# Triangle Fraternity House — Second-Pass Exterior Research Dossier

- **Queue / README Rank:** 46 · **Stable ID:** `massing_triangle_fraternity_8477ad9` · **Model Owner:** Rossen
- **Mode:** `exterior_only` (addendum section C; brief sections 1.6, 1.7, 6)
- **Official Identity:** Beta Chapter of Triangle Fraternity (`SOTRI`), Purdue Building #6980, ArcGIS `BuildingShapesZip4` **FID 777**, **103 N. University Street**, West Lafayette, IN 47906
- **Updated:** 2026-12-08 · **Status:** **Construction-ready exterior brief** (major prior gaps resolved: SE courtyard registration proved from 2023 ortho + 2024 drone context; 1963/1968/1990s/2023 phasing solved via 1969–1972 *Purdue Debris* archives and pre/post-2023 Summer Refresh photography; 4 distinct roof tiers, NW 1-story workshop garage, at-grade West pad, terrace, and sunken walkout measured to `0.03–0.10 m` RMSE from 2018 3DEP QL2 LiDAR; `Edge E09`, `Edge E13`, and `Edge E10` opening schedules calibrated to sub-pixel accuracy; remaining rear North/SW ground-level occlusion documented explicitly in Section 8).

---

## 1. Identity, Chronology, Phasing Resolution & Site Boundaries

### 1.1 Architectural Chronology & Resolved Phasing (`S03–S10`, `S12–S15`, `T1–T3`)
Purdue's Beta Chapter of Triangle Fraternity (founded 1909 for engineering, architecture, and physical science students) built and expanded its permanent chapter house at the **northwest corner of N. University Street and W. 1st Street** (`103 N. University St`, housing up to 72 brothers) in four documented stages:

1. **1963 Original Chapter House — South/West Social, Dining & Lounge Wing (`Edges E13–E19, E03`):**
   - Two-story-plus-basement buff-brick Mid-Century Modern pavilion (`Z_roof = 8.67 m`, fascia top `8.95 m`) containing the main living room/piano lounge (`S15`), dining hall, chapter room, and kitchen/service spaces.
   - Defined on its **East Courtyard facade (`Edge E13`)** by **9 slender full-height projecting brick pilasters framing 8 tall narrow vertical `2×2` window-and-spandrel bays** under a deep overhanging flat roof fascia, on its **West Parking-Lot facade (`Edge E03`)** by matching buff-brick pilasters and `2×2` windows (`S09, S10`), and on its **South street-facing projection (`Edge E16`)** by a solid windowless buff-brick feature wall (`S03, S06, S13, S15`).
2. **1968 Major Addition — 3-Story North Residential Wing (`Edges E07–E10`) & NW 1-Story Garage (`Edges E04–E06`):**
   - Proved directly by the **1969 *Purdue Debris* architectural perspective (`S13`, p. 356)** and **1967 *Debris* construction photo (p. 460)**: added the taller **3-story-plus-basement E–W residential bar (`Z_roof = 10.55 m`, fascia top `10.80 m`, `+1.88 m` higher than the 1963 wing)** extending east to N. University Street (`Edge E09`), connected via a 2-story recessed hyphen (`Edges E11–E12`, `Z_roof = 7.85 m`).
   - Its **East end wall (`Edge E09`, `12.37 m`)** and **West end wall (`Edge E07`, `9.61 m`)** were built as **solid windowless buff-brick shear/end walls**, with the large **Triangle Delta/T-square emblem** mounted high on `E09` facing N. University Street (`S04, S13`), while its **South courtyard wall (`Edge E10`)** was organized into **4 full-height vertical window/spandrel channels** (`S03, S07, S13`).
3. **1990s Major Renovation — Steep A-Frame Entrance Canopy, Raised Split-Face CMU Terrace, Sunken Walkout & ADA Ramp (`S04, S07, S08` vs `S13, S14`):**
   - Replaced the original 1968 flat glazed corner entry (`S13`) with the signature **steep gabled timber-truss A-frame entrance canopy** and recessed vestibule (`Edges E11–E12`), expanded the **`+1.20 m` raised outdoor terrace** enclosed by split-face CMU retaining walls and metal picket guardrails, excavated/formalized the **`-2.27 m` sunken basement walkout patio** with double multi-pane French doors in front of `E13` Bays 1–4 (`S02, S07`), and added the **East concrete approach stair + sloped ADA ramp** along the base of `E10` (`S04`).
   - Between **Spring 2013 and September 2015** (`S10, S12`), the South/West Wing roof was re-roofed in **dark charcoal/black EPDM**, while the North Wing retained its **light off-white TPO membrane**.
4. **Summer 2023 "Summer Refresh" ($275,070 Alumni Campaign) — Exact Exterior Repaint Scope (`S03–S06` vs `S07–S08`):**
   - Direct side-by-side comparison of pre-2023 photos (`S07, S08`) against post-2023 photos (`S03, S04, S05, S06`) resolves the exact exterior finish changes:
     - **South Wing East pilasters (`E13`, Pilasters 1–9):** repainted from buff brick to **matte charcoal-black (`#262730`)**, while keeping the `1.19 m` outer SE corner pier (`V14`) and South wall (`E16`) **unpainted buff brick** and keeping the 8 recessed spandrel panels **warm cream (`#D1C0AB`)**.
     - **Rear West pilasters (`E03`) & NW 1-story garage (`E04–E06`):** **NOT painted black** — remain **unpainted buff brick** with white window frames and white garage door (`S09`).
     - **North Wing vertical window-channel spandrels (`E10`):** repainted from cream to **matte black/dark slate (`#343C4D`)** with dark window frames.
     - **A-frame entrance canopy & vestibule (`E11–E12`):** standing-seam canopy roof and timber truss repainted from forest green/brown (`S07`) to **matte black**, and vestibule walls clad in **warm vertical natural cedar tongue-and-groove** (`S03, S04, S05`).
     - **Roof fascias (`North` & `SW` wings) and split-face CMU base/terrace/ramp walls:** repainted **matte charcoal-black**, leaving the **light-gray precast concrete coping caps (`Z = 1.04..1.20 m`)** unpainted for crisp horizontal contrast.
   - **Target modeling condition:** **Current post-2023 exterior** (`S01, S03, S04, S05, S06, S09`). Omit the temporary white fabric recruitment banner hung across Bays 5–7 in `S03/S06` (`S04` and `S05` show the permanent unobstructed facade).

### 1.2 Site Context & Shell Ownership Boundaries (`S01, S03, S04, S11`)
- **Surrounding streets & neighbors:**
  - **East (`X > -260 m`):** N. University Street (one-way southbound + bike lane), directly opposite Steven C. Beering Hall (`BRNG`, 3-story red-hipped auditorium & 6-story tower).
  - **South (`Y < -239 m`):** W. 1st Street, north of the University Street Parking Garage (`PGU`).
  - **West (`X < -302 m`):** Private paved N–S parking drive shared with **Alpha Tau Omega (`314 N. Russell St`, `massing_house_301840870_c45a5f4`)**.
  - **North (`Y > -204 m`):** Private Triangle Fraternity asphalt parking lot.
- **Included in building shell (`Asset_massing_triangle_fraternity_8477ad9`):** Main 3-story North Wing, 2-story South/West Wing, 2-story recessed hyphen, 1-story NW garage, steep A-frame entrance canopy + vestibule, attached `+1.20 m` raised SE terrace + black split-face CMU retaining walls + guardrails + attached 5-riser East stair + attached East ADA ramp, and low at-grade concrete pad `E00–E02`.
- **Excluded site context (do NOT model as part of the building shell):** The freestanding angled brick/limestone `"TRIANGLE FRATERNITY"` street-corner monument sign at `(-262.5, -239.0)`, freestanding flagpoles, lawn bollards, wooden patio swing, dumpster enclosure on West alley, sidewalks, hedges, and street trees.

---

## 2. Coordinate Frame, GIS Footprint (`FID 777`) & Sub-Volume Plan Decomposition

- **Coordinate system (`modular/manifest.json`):** `kind = "massing"`, `placement_origin_xy_m = null`. All geometry is stored **directly in campus world coordinates** (metres, `+X` east, `+Y` north, `+Z` up above `Z = 0.00 m` reference grade `188.784 m NAVD88`), parented to an `AssetRoot` empty at `(0.0, 0.0, 0.0)` identity transform inside collection `Asset_massing_triangle_fraternity_8477ad9`.
- **WGS84 conversion:** `X = (lon + 86.9137) * 111412.84 * cos(radians(40.4274))`, `Y = (lat - 40.4274) * 111040.0`. Building orthogonal axes are rotated **`-1.45°` clockwise** from true East/North (`E08` bearing `358.5° / -1.5°` E–W; `E09` bearing `-91.5°` N–S).
- **Purdue GIS `FID 777` footprint (`S16`, Measured):** Closed 20-vertex clockwise ring, campus bounds **`X = [-301.557, -264.678] m` (`36.880 m` E–W)**, **`Y = [-235.574, -204.052] m` (`31.522 m` N–S)**, plan area **`719.34 m²`**. Corroborated by independent 2018 Indiana LiDAR-derived footprint `410069` (`758.91 m²`, `IoU = 0.856`, centroid offset `1.42 m`; cyan outline in `S01` traces the `0.55 m` roof overhang on the North Wing while omitting the 1-story NW garage `E04–E06` and at-grade West pad `E00–E02`).

### 2.1 Complete 20-Edge Perimeter & Sub-Volume Assignment (`FID 777` + `S01` + `S02` + `S09`, Measured)

| Edge(s) | Start `->` End Vertex (Campus `X, Y` m) | Length (m) | Outward Normal | Assigned Architectural Sub-Volume & Roof Tier |
| :--- | :--- | ---: | :---: | :--- |
| **`E00, E01, E02`** | `V00(-299.95, -229.80) -> V01(-301.56, -229.77) -> V02(-301.45, -224.41) -> V03(-299.68, -224.45)` | `1.61 × 5.35 × 1.77` | S / W / N | **At-Grade West Service Pad (`Z = 0.00..0.08 m`):** LiDAR (`n=29`, `med = +0.03 m`, `max = +0.11 m`) & `S01` prove this `1.65 × 5.35 m` tab is an unroofed ground-level concrete pad/apron, **NOT** an extruded wall! Main West brick wall runs collinearly from `V19(-300.01, -232.47)` through `V00` and `V03` to `V04(-299.55, -217.55)`. |
| **`E03`** (+ `E19` collinear) | `V19(-300.01, -232.47) -> [V00..V03] -> V04(-299.55, -217.55)` | `14.92` total (`2.67 + 5.35 + 6.90`) | **West** (`178.9°`) | **1963 South/West Wing — West Parking-Lot Wall (`Z_fascia = 8.95 m`):** Unpainted buff-brick pilasters + white-framed `2×2` windows (`S09, S10`). |
| **`E04, E05, E06`** | `V04(-299.55, -217.55) -> V05(-298.31, -217.57) -> V06(-298.24, -213.59) -> V07(-293.72, -213.66)` | `1.24` (S), `3.98` (W), `4.53` (N) | S / **West** / **North** | **NW 1-Story Go-Kart / Workshop Garage (`Z_roof = 3.55–4.12 m`):** Unpainted buff brick, `2.44 × 2.13 m` white overhead garage door on `E05`, recessed service door, `12.5°` NNW-sloping dark-green standing-seam shed roof (`S02, S09, S10`). |
| **`E07`** | `V07(-293.72, -213.66) -> V08(-293.49, -204.05)` | `9.61` (`12.37` full wing W) | **West** (`178.7°`) | **1968 North Wing — West End Wall (`Z_fascia = 10.80 m`):** Solid windowless buff brick above the 1-story NW garage junction (`S10`). |
| **`E08`** | `V08(-293.49, -204.05) -> V09(-264.68, -204.82)` | **`28.83`** | **North** (`88.5°`) | **1968 North Wing — North Parking-Lot Facade (`Z_fascia = 10.80 m`):** 3-story buff brick with repeated full-height vertical window/spandrel channels (`S10`; see Section 4). |
| **`E09`** | `V09(-264.68, -204.82) -> V10(-265.01, -217.18)` | **`12.37`** | **East** (`-1.5°`) | **1968 North Wing — East University St End Wall (`Z_fascia = 10.80 m`):** Solid windowless buff brick with `2.07 × 1.84 m` illuminated Triangle Delta/T-square crest (`S04, S13`). |
| **`E10`** | `V10(-265.01, -217.18) -> V11(-282.35, -216.73)` | **`17.35`** | **South** (`-91.5°`) | **1968 North Wing — South Courtyard Facade (`Z_fascia = 10.80 m`):** 4 vertical 3-story window/black-spandrel channels (`S03–S08, S13`). *(North Wing continues west `11.36 m` to `X ≈ -293.7` behind the SW Wing!)* |
| **`E11, E12`** | `V11(-282.35, -216.73) -> V12(-282.38, -217.96) -> V13(-279.72, -218.03)` | `1.24` (E), `2.66` (S) | **East** / **South** | **2-Story Re-Entrant Hyphen (`Z_parapet = 7.90 m`) & Steep A-Frame Entrance Canopy (`Z_ridge = 5.25 m`):** Recessed entry vestibule in inner courtyard corner (`S03–S08`). |
| **`E13`** | `V13(-279.72, -218.03) -> V14(-280.08, -232.99)` | **`14.97`** | **East** (`-1.3°`) | **1963 South/West Wing — East Courtyard Facade (`Z_fascia = 8.95 m`):** 9 matte-black pilasters + 8 vertical `2×2` window/cream-spandrel bays (`S03–S08, S13, S14`). |
| **`E14, E15`** | `V14(-280.08, -232.99) -> V15(-282.38, -232.94) -> V16(-282.44, -235.57)` | `2.30` (S), `2.63` (E) | **South** / **East** | **SE Re-Entrant Corner Notch of SW Wing (`Z_fascia = 8.95 m`):** Unpainted buff-brick corner step (`S01, S03, S06, S07`). |
| **`E16`** | `V16(-282.44, -235.57) -> V17(-291.80, -235.36)` | **`9.36`** | **South** (`-91.3°`) | **1963 South/West Wing — South Projecting Feature Wall (`Z_fascia = 8.95 m`):** Solid windowless buff brick with diagonal `T R I A N G L E` 3D block letters (`S03, S06, S13, S15`). |
| **`E17, E18`** | `V17(-291.80, -235.36) -> V18(-291.74, -232.65) -> V19(-300.01, -232.47)` | `2.72` (W), `8.27` (S) | **West** / **South** | **SW Stepped-Back South Wall of SW Wing (`Z_fascia = 8.95 m`):** Buff brick stepped `2.72 m` north of `E16` (`S01, S02, S10`). |

---

## 3. Measured LiDAR Heights, Roof Tiers, Equipment & Master Vertical Datums

### 3.1 Surrounding Grade & `SP_Ground` Constraint (`S02`, Measured)
- **Dataset & CRS:** USGS / Indiana Statewide 3DEP QL2 LiDAR tile `in2018_29951885_12.laz`, acquired **2018-04-20**, native compound CRS `NAD83(HARN) / Indiana West (ftUS) + NAVD88 height - Geoid12B (ftUS)` (`1 ftUS = 0.3048006096 m`), `36,904` cropped points (`S02`).
- **Reference Perimeter Ground Datum (`Z = 0.00 m`):** **`188.784 m` NAVD88 (`619.37 ftUS`)** (median of `n = 7,231` Class-2 bare-earth returns in the `2–15 m` perimeter ring).
  - **Directional street/lot grades relative to `188.784 m`:** North parking lot (`n=5,745`) = **`+0.01 m`**; East N. University St sidewalk (`n=6,838`) = **`+0.19 m`**; South W. 1st St sidewalk (`n=7,920`) = **`+0.13 m`**; West parking alley (`n=5,929`) = **`-0.12 m`**. Terrain around the house is remarkably flat (`±0.16 m`).
  - **Critical `sp_render.py` Ground Constraint (`AGENT_BRIEF.md` sections 1.5 & 1.6):** In reality, the SE sunken basement walkout patio (`X = -280.15..-273.03, Y = -233.30..-226.03`) excavates down to **`Z = -2.27 m` (`186.51 m` NAVD88)** (`S02` `n=177` + `S07` photogrammetric cross-check `-2.27 m`). Because `scripts/second_pass/sp_render.py` places `SP_Ground` at the lowest `Z` of all geometry in `Asset_<id>`, **do NOT model any geometry below `Z = 0.00 m`**. Model the visible black split-face CMU foundation/retaining wall from `Z = 0.00 m` up to its light-gray precast coping cap (`Z = 1.04..1.20 m`) so `SP_Ground` sits flush at `Z = 0.00 m`.

### 3.2 Complete Roof, Terrace & Rooftop Mechanical Schedule (`S01`, `S02`, `S04`, `S09`, Measured)

| Mass / Tier / Equipment | Campus XY Span (`X`, `Y` m) | Deck `Z` (`m`) | Rim / Top `Z` (`m`) | Slope & Membrane / Material | Basis & Uncertainty |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **1. North Wing Main Roof (`1968`, 3F)** | `X = -293.72..-264.68`, `Y = -217.18..-204.05` (`+0.55 m` eave overhang on N, E, S, W) | **`10.55`** (`p10=10.50, p90=10.60`) | **`10.80`** (fascia top; soffit **`9.99`**) | `0.46°` N drain (`+10.60` S to `+10.50` N); **light off-white TPO (`#D8D8D4`)** + matte dark-charcoal `0.81 m` fascia | **Measured** (`S02` `n=1,295`, `RMSE = 0.026 m` + `S04` `48.3 px/m` frontal; `±0.04 m`). |
| **2. South/West Wing Main Roof (`1963`, 2F)** | `X = -300.01..-279.72`, `Y = -235.57..-217.55` (`+0.55 m` eave overhang on E, S, W) | **`8.67`** (`p10=8.58, p90=8.76`) | **`8.95`** (fascia top; soffit **`8.33`**) | `0.52°` W drain (`+8.76` E to `+8.58` W); **dark charcoal/black EPDM (`#232426`)** + matte dark-charcoal `0.62 m` fascia | **Measured** (`S02` `n=1,191`, `RMSE = 0.045 m`, **`-1.88 m` below North Wing**; `±0.05 m`). |
| **3. Re-Entrant 2F Hyphen Roof (`E11–E12`)** | `X = -282.38..-279.72`, `Y = -218.03..-216.73` | **`7.81`** | **`7.95`** (dark fascia) | Flat dark membrane, flush dark metal fascia (`0.35 m` H), recessed behind `E13` & `E10` | **Measured** (`S02` `7.77..7.95 m` + `S04, S08`; `±0.08 m`). |
| **4. Steep A-Frame Entrance Canopy** | `X = -279.72..-276.40`, `Y = -221.30..-217.90` | Eave **`3.85`** | Ridge **`5.25`** | **`~42°` symmetrical N–S gable** (ridge runs E–W at `Y ≈ -219.6`), matte-black standing-seam metal roof (`5` ribs/slope) | **Measured** (`S02` + `S04, S07, S08`; `±0.10 m`). |
| **5. NW 1-Story Workshop / Garage (`E04–E06`)** | `X = -299.55..-293.72`, `Y = -217.57..-213.59` (`+0.40 m` white soffit overhang on W & N) | **`3.85`** (`3.55` N to `4.12` S) | **`4.12`** (high S junction) | **`12.5°` (`~2.7:12`) shed roof** sloping down NNW (`az 339°`); **dark forest-green standing-seam metal** (`#243B2C`) | **Measured** (`S02` `n=46`, `RMSE = 0.10 m` + `S09` close-up; `±0.10 m`). |
| **6. SE Raised Outdoor Terrace Deck** | `X = -279.94..-272.03`, `Y = -225.22..-218.25` | **`1.20`** (`p25=1.18, p75=1.24`) | Rail **`2.25`** (`+1.05 m` picket rail) | Concrete patio deck inside matte-black split-face CMU walls (`0.00..1.04 m`) + precast coping (`1.04..1.20 m`) | **Measured** (`S02` `n=153` + `S03, S04, S07`; `±0.05 m`). |
| **7. SW Wing Rooftop HVAC Spine & Units** | • **N–S Linear Duct/RTU Spine:** `X = -292.3..-291.1, Y = -229.6..-222.7`<br>• **Spun Exhaust Hood:** `(-289.9, -226.5)`, `Ø ~1.1 m`<br>• **East Curb Unit:** `(-288.1, -225.7)`, `1.0×1.0 m`<br>• **2 North Square Fans:** `(-290.8, -219.8)` & `(-289.2, -219.9)` | Base `8.67` | Spine **`10.45`**<br>Hood **`9.94`**<br>Curb **`9.80`**<br>Fans **`9.65`** | Light gray/galvanized sheet-metal rectangular N–S trunk (`~1.2 m` W × `6.9 m` L × `1.78 m` H) + 4 rooftop exhaust units | **Measured** (`S01` `7.6 cm/px` ortho + `S02` `76` single-return LiDAR hits; `±0.10 m`). |
| **8. North Wing Rooftop Hatches & Vent** | • **Central Vent:** `(-281.7, -209.2)`, `~1.0×1.0 m`<br>• **2 West Curb Hatches:** `(-291.2, -210.7)` & `(-289.1, -214.2)`, `~1.1×1.1 m` | Base `10.55` | **`11.35–11.49`** (`+0.85 m`) | Low galvanized/gray metal curb hatches & central ventilator on white TPO deck | **Measured** (`S01` + `S02` `9` single-return hits; `±0.12 m`). |

*(Note: Resolves Purdue GIS `NUM_LEVELS=1, Extrution=12, Elevation=614` as undocumented legacy massing attributes that do not reflect the real 3-story / 2-story building.)*

---

## 4. Per-Face & Per-Floor Opening Schedules

### 4.1 South/West Wing — East Courtyard Elevation (`Edge E13`, `14.972 m`, `V14 -> V13`, Facing East) — **Verified (`0.69 px` RMSE)**
- **Horizontal coordinate `s`:** Measured **South-to-North** along `Edge E13` from outer SE brick corner `V14(-280.075, -232.994)` (`s = 0.000 m`) to inner hyphen corner `V13(-279.724, -218.025)` (`s = 14.972 m`).
- **Bay & pilaster layout (`S03, S04, S05, S07, S08, S13, S14`):**
  - **`s = 0.00 .. 1.19 m` (`1.19 m` W):** Unpainted warm buff-brick SE corner wall pier (`#C6AE8C`, continuous with `E14`).
  - **`s = 1.19 .. 14.97 m`:** **9 projecting matte-black painted brick pilasters (`Pilasters P1–P9`, each `0.54 m` W × `0.14 m` proud of the recessed window/spandrel plane, `#262730`)** alternating with **8 identical recessed vertical window/spandrel bays (`Bays B1–B8`, each `1.12 m` W, center-to-center pitch `1.663 m`)**:
    - **Bay centers `s_k` (`k = 1..8`, South-to-North):** **`2.27, 3.93, 5.60, 7.26, 8.92, 10.58, 12.25, 13.91 m`** (corresponding campus `Y ≈ -230.73, -229.07, -227.40, -225.74, -224.08, -222.42, -220.75, -219.09 m` along `X ≈ -280.02 .. -279.75 m`).
    - North terminal pilaster `P9` (`s = 14.47 .. 14.97 m`, `0.50–0.58 m` W) abuts the recessed hyphen wall `E12`.
- **Vertical schedule inside every bay `B1–B8` (`S05, S07, S08`, Measured):**
  - **`Z = 0.00 .. 1.04 m`:** Matte-black painted split-face CMU base wall (stepped pilaster buttresses under `B1–B4` in reality continue down into the `-2.27 m` walkout pit with 2 double black multi-pane French doors under `B1–B2` and `B3–B4` in `S07`; keep model `Z >= 0.00 m`, behind the `+1.20 m` terrace along `B5–B8`).
  - **`Z = 1.04 .. 1.20 m`:** Continuous light-gray precast concrete coping cap (`0.16 m` H, projecting `0.05 m` proud).
  - **`Z = 1.20 .. 1.45 m`:** Buff/black brick sill apron + precast window sill (`1.38..1.45 m`).
  - **`Z = 1.45 .. 4.65 m` (`3.20 m` H × `1.12 m` W) — Main Floor Lounge Window:** **`2 columns × 2 rows`** dark-charcoal/black aluminum frame (`0.055 m` perimeter frame, `0.05 m` center vertical mullion, **`0.06 m` horizontal transom bar at `Z = 3.77 m`** dividing `2.32 m` tall lower casement/fixed panes from `0.88 m` upper transom panes).
  - **`Z = 4.65 .. 6.41 m` (`1.76 m` H × `1.12 m` W) — Recessed Spandrel Panel:** Smooth matte **warm cream/off-white architectural panel (`#D1C0AB`)**, recessed `0.14 m` behind the black brick pilasters. *(Cylindrical matte-black up/down exterior wall sconces `0.10 m Ø × 0.28 m H` are centered on pilasters `P2, P4, P6, P8` at `Z ≈ 4.80 m`, `S07, S08`.)*
  - **`Z = 6.41 .. 8.33 m` (`1.92 m` H × `1.12 m` W) — Upper Floor Window:** **`2 columns × 2 rows`** dark-charcoal aluminum frame (`0.05 m` center vertical mullion, **horizontal transom bar at `Z = 7.71 m`** dividing `1.30 m` lower panes from `0.62 m` upper transom panes).
  - **`Z = 8.33 .. 8.95 m` (`0.62 m` H):** Projecting flat dark-charcoal soffit (`0.55 m` east overhang) and matte dark-charcoal metal fascia.

### 4.2 North Wing — South Courtyard Elevation (`Edge E10`, `17.354 m`, `V11 -> V10`, Facing South) — **Verified (`0.80 px` RMSE)**
- **Horizontal coordinate `s`:** Measured **West-to-East** from re-entrant inner corner `V11(-282.354, -216.725)` (`s = 0.000 m`) to SE brick corner `V10(-265.006, -217.184)` (`s = 17.354 m`).
- **Pier & vertical-channel sequence (`S03, S05, S06, S07, S08, S13`):**
  - **`s = 0.00 .. 1.44 m` (`1.44 m` W):** West corner unpainted buff-brick pier.
  - **4 continuous full-height vertical window/spandrel channels (`Strips S1–S4`, each `1.36 m` W, recessed `0.08 m` inside the brick face from `Z = 1.20 m` to `Z = 9.99 m`, pitch `4.170 m`):**
    - **`Strip S1`:** `s = 1.44 .. 2.80 m` (center `s = 2.12 m`, `X ≈ -280.23 m`; `1F` partly behind A-frame canopy eave).
    - **Buff-brick Pier 1–2:** `s = 2.80 .. 5.61 m` (`2.81 m` W).
    - **`Strip S2`:** `s = 5.61 .. 6.97 m` (center `s = 6.29 m`, `X ≈ -276.07 m`).
    - **Buff-brick Pier 2–3:** `s = 6.97 .. 9.78 m` (`2.81 m` W; black cylinder sconce at `Z ≈ 3.9 m`).
    - **`Strip S3`:** `s = 9.78 .. 11.14 m` (center `s = 10.46 m`, `X ≈ -271.90 m`).
    - **Buff-brick Pier 3–4:** `s = 11.14 .. 13.95 m` (`2.81 m` W).
    - **`Strip S4`:** `s = 13.95 .. 15.31 m` (center `s = 14.63 m`, `X ≈ -267.73 m`).
    - **East corner buff-brick pier:** `s = 15.31 .. 17.35 m` (`2.04 m` W to `V10`).
- **Vertical schedule inside every channel `S1–S4` (`S03, S07, S08`, Measured):**
  - **`Z = 0.00 .. 1.20 m`:** Matte-black split-face CMU base + precast cap (behind terrace at `S1–S2` and behind sloped ADA ramp at `S3–S4`).
  - **`Z = 2.26 .. 3.83 m` (`1.57 m` H; extends down to `~1.45 m` at `S4` east of terrace) — Floor 1 Window:** Dark-charcoal aluminum frame, single wide upper pane over lower hopper/vent bar (`bar at Z ≈ 2.75 m`).
  - **`Z = 3.83 .. 4.89 m` (`1.06 m` H) — Spandrel 1–2:** Smooth flush **matte-black painted metal panel (`#343C4D`)** framed by continuous `0.05 m` dark vertical side rails along the brick jambs.
  - **`Z = 4.89 .. 6.64 m` (`1.75 m` H) — Floor 2 Window:** Dark-framed picture window over lower horizontal mullion/hopper bar at **`Z = 5.39 m`** *(optional removable window A/C sleeve in lower left half of some units in `S03`; omit or model cleanly as operable vent pane per Section 1)*.
  - **`Z = 6.64 .. 7.95 m` (`1.31 m` H) — Spandrel 2–3:** Smooth matte-black painted metal panel (`#343C4D`).
  - **`Z = 7.95 .. 9.99 m` (`2.04 m` H) — Floor 3 Window:** Dark-framed picture window over lower horizontal mullion/hopper bar at **`Z = 8.40 m`**.
  - **`Z = 9.99 .. 10.80 m` (`0.81 m` H):** Projecting dark-charcoal soffit (`0.55 m` overhang) and matte dark-charcoal fascia.

### 4.3 Re-Entrant Hyphen & Steep A-Frame Main Entrance (`Edges E11–E12`, `S03–S08`)
- **Hyphen walls (`E11` `1.24 m` E-facing, `E12` `2.66 m` S-facing; buff brick up to `Z = 7.95 m` dark parapet):**
  - **Level 1 (`Z = 1.20 .. 3.85 m`):** Recessed main entrance vestibule at the corner junction, clad in **vertical natural cedar/redwood tongue-and-groove boards** (`#6E472B` warm wood), housing a dark-framed glazed entrance door (`~1.10 m` W × `2.20 m` H, plus sidelight) with a prominent **wooden/lit inverted/upright Triangle Delta emblem** centered on the glass (`S03, S04, S05`).
  - **Level 2 (`Z = 5.15 .. 6.75 m`):** Single dark-framed rectangular window (`~1.05 m` W × `1.60 m` H) visible above the left slope of the A-frame canopy (`S08`).

### 4.4 North Wing — East & West End Walls (`Edge E09` `12.37 m` & `Edge E07` `9.61 m`)
- **`Edge E09` (East University St End Wall, `V09 -> V10`, `12.37 m` W × `10.80 m` H) — Verified (`S04, S13`):**
  - **0 windows / 0 doors.** Continuous running-bond warm buff brick from grade (`Z = 0.00 m` at north end; `Z = 0.55 m` black CMU return at SE ADA ramp corner) to the `Z = 9.99 m` soffit, with `0.55 m` roof overhang on East, North, and South.
  - **Illuminated Triangle Delta/T-Square Crest (`S04`, Measured at `48.27 px/m`):** Mounted **`3.25 m` north of SE brick corner `V10`** (center at `Y = -213.93 m`, `X = -264.92 m`, protruding `0.12 m` east of brick), **`2.07 m` base width × `1.84 m` height (`Z = 6.47 .. 8.31 m`)** — silver/white metallic equilateral delta frame, horizontal T-square crossbar at `Z ≈ 7.70 m`, central vertical `T` stem, and warm halo/perimeter light accents.
- **`Edge E07` (West End Wall above NW Garage, `V07 -> V08`, `9.61 m` exposed N of garage, `12.37 m` total wing width) — Constrained (`S10`):**
  - **0 multi-story window strips** visible on sunlit `S10` — solid running-bond buff-brick end wall mirroring `E09` under the `0.55 m` overhanging `10.80 m` fascia.

### 4.5 South/West Wing — South Elevations (`Edges E14–E18`, Facing W. 1st St)
- **`Edge E16` (`9.36 m` W, `V16 -> V17`, projecting South feature wall) — Verified (`S03, S06, S13, S15`):**
  - **0 windows / 0 doors** (verified from both exterior `S03, S06, S13` and interior living-room view `S15`).
  - **Diagonal `T R I A N G L E` 3D Block Letters (`S03, S06`):** 8 individual matte-black standoff metal capital letters (`~0.32 m` H × `0.05 m` deep) arranged diagonally from upper-left (`W`, `Z ≈ 5.8 m`) down to lower-right (`E`, `Z ≈ 3.2 m`) across the eastern `~5.5 m` of `E16`.
- **`Edges E14–E15` (`2.30 m` S-facing × `2.63 m` E-facing SE corner step):** Solid buff brick over matte-black CMU base (`S03, S06, S07`).
- **`Edges E17–E18` (`2.72 m` W-facing step, `8.27 m` S-facing recessed wall, `V17 -> V19`):** Stepped `2.72 m` north of `E16` behind street trees (`S01, S10`); carries the same `Z = 8.33..8.95 m` overhanging charcoal fascia and buff-brick wall. Ground-level openings on `E18` are tree-occluded (explicit gap; keep clean buff brick or restrained upper windows consistent with `E03` without inventing doors).

### 4.6 NW 1-Story Garage (`Edges E04–E06`), West Parking-Lot Wall (`Edge E03/E19`) & North Parking-Lot Wall (`Edge E08`)
- **NW 1-Story Workshop / Go-Kart Garage (`Edges E04–E06`, `4.53 m` E–W × `3.98 m` N–S, `Z = 3.55–4.12 m`) — Verified (`S02, S09, S10`):**
  - **`Edge E05` (`3.98 m` W-facing):** Unpainted buff brick with centered **white sectional overhead garage door (`2.44 m` W × `2.13 m` H, `Z = 0.05..2.18 m`, 4 horizontal ribbed panels)** under a soldier-brick lintel course, small utility access door (`0.55 × 0.90 m`) to the south, white-painted `0.40 m` overhanging soffit/fascia, and **`12.5°` NNW-sloping dark-green standing-seam metal shed roof** (`S09`). A recessed pedestrian service door sits under the north/west soffit return (`S09` left edge).
- **South/West Wing — West Parking-Lot Elevation (`Edge E03 + colinear span to V19`, `14.92 m` N–S, `Z_fascia = 8.95 m`) — Verified on `E03` & `E19` (`S09, S10, S15, S19, S23`):**
  - `S09` and `S23` (`photo_west_wall_e03_pilasters_and_windows.jpg`) prove the exact 1963 architectural system along **`Edge E03` (`Y = -224.45 .. -217.55 m`, northern `6.90 m` serving the Dining/Kitchen wing)**: **3 consecutive `1.663 m`-module bays** of **white-framed `2×2` casement+transom windows** (`Main tier Z ≈ 1.45..4.65 m`) between **unpainted buff-brick projecting pilasters (`0.54 m` W × `0.14 m` proud)** with 2-course recessed horizontal brick reveal bands and precast sills. Above, `S10` (2015 NW oblique aerial) shows **4 sunlit upper `2×2` window bays (`Z ≈ 6.41..8.33 m`)** along `E03/E19`. At the southern SW Lounge corner **`Edge E19` (`Y = -232.47 .. -229.80 m`)**, `S15` and `S19` prove **2 narrow vertical `1×2` matte-black-framed windows (`Z ≈ 2.05..4.45 m`)**, while the middle `5.35 m` behind pad `E00–E02` (`Y = -229.80 .. -224.45 m`) is solid windowless masonry backing the interior bookcase and fireplace.
- **North Wing — North Parking-Lot Elevation (`Edge E08`, `28.83 m` E–W, `Z_fascia = 10.80 m`) — Constrained Estimate (`S01, S02, S10`):**
  - `S10` (2015 NW aerial) confirms the North elevation of the 1968 double-loaded residential corridor bar carries **repeated vertical 3-story window/spandrel channels** matching the `4.17 m` structural room module of `Edge E10` (`28.83 m / 4.17 m = 6.91` -> **6 vertical 3-story window/spandrel channels**, `1.36 m` W at `4.17 m` spacing centered across `28.83 m`: `s = 3.99, 8.16, 12.33, 16.50, 20.67, 24.84 m` from `V08`). Label the exact channel count (`6` at the `4.17 m` `E10` module) and whether rear `E08` spandrels were painted matte black in 2023 or left cream as a **module-constrained estimate** (explicit gap, Section 8).

---

## 5. Signature Architectural Details, Profiles & Depths

1. **Steep A-Frame Timber-Truss Entrance Canopy (`Edges E11–E12`, `S03–S08`):**
   - Open heavy-timber king-post / collar-tie front gable (`~0.16 × 0.16 m` square matte-black posts at outer corners `X ≈ -276.6, Y ≈ -221.1` & `-218.1` resting on the `+1.20 m` terrace; eaves `Z = 3.85 m`, apex `Z = 5.25 m`, `~42°` roof pitch, `0.22 m` deep bargeboards, matte-black standing-seam metal roof). Warm pendant light hangs inside the open truss (`S04, S05, S08`).
2. **SE Courtyard Raised Terrace, Stairs & East ADA Ramp (`S01–S08`):**
   - **Terrace Deck (`Z = +1.20 m`):** `~7.9 m` E–W (`X = -279.94..-272.03`) × `~7.0 m` N–S (`Y = -225.22..-218.25`), enclosed on South and East by **matte-black painted split-face CMU walls (`Z = 0.00..1.04 m`)** with **`0.16 m` thick light-gray precast concrete coping caps (`Z = 1.04..1.20 m`)** and **`1.05 m` tall matte-black steel picket guardrails** (`top rail Z = 2.25 m`, vertical square pickets `@ ~0.11 m` o.c.).
   - **East Central Entry Stair (`S03, S04, S07`):** Centered on the re-entrant entry axis (`Y ≈ -221.2..-219.2`, `X ≈ -272.0..-270.2`), **`2.0 m` clear width**, **5–6 concrete treads (`#B2A797`)** rising from `Z = +0.15 m` walk to `+1.20 m` terrace, flanked by **two stepped matte-black split-face CMU cheek piers (`0.85 × 0.85 m`, `Z = 0.00..1.95 m` with light-gray precast pier caps)** and black pipe handrails (`Z = +0.90 m` above nosings).
   - **East-to-West Sloped ADA Ramp (`S03, S04`):** Runs along the base of `Edge E10` from near `X = -265.5` (`Z ≈ +0.20 m`) westward `~8.5 m` (`1:12` slope, `~1.3 m` wide) to join the `+1.20 m` terrace landing just north of the East stair, retained on its south edge by a sloped matte-black CMU cheek wall + black steel pipe handrail.
3. **Pilaster & Window Reveal Depths (`S07, S08, S09, S14`):**
   - **`Edge E13` & `Edge E03` pilasters:** `0.54 m` wide, projecting **`0.14 m` proud** of the recessed spandrel/window plane; glazing recessed a further `0.04 m` inside `0.055 m` aluminum frames (`0.18 m` total shadow reveal!).
   - **`Edge E10` vertical window channels:** Recessed **`0.08 m` inward** from the running-bond buff-brick face, with flush vertical side trim rails and `0.04 m` window frame setback (`0.12 m` total reveal).

---

## 6. Multi-View Material & Color Comparison (Photographic Estimates — Post-2023 Target)

Cross-checked across overcast neutral daylight (`S03`), late-afternoon direct sun (`S06`), pre-2023 clear daylight (`S07, S08`), West close-up (`S09`), dusk (`S04, S05`), and leaf-off orthophotos (`S01, S12`). *(All RGB values are photographic estimates for procedural PBR shaders, not colorimetric measurements.)*

| Architectural Element | Post-2023 Material & Texture Scale | Est. sRGB Hex | Blender Linear RGB | Roughness / Metallic | Supporting Sources & Lighting Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Primary Wall Brick (All Wings)** | Warm tan / buff modular running-bond face brick (`0.203 × 0.068 m` + `0.010 m` light buff-gray mortar = `0.0762 m` course height), subtle course-to-course tonal variation (`var ~0.12`) | `#C6AE8C` | `(0.56, 0.42, 0.26)` | `R = 0.84, M = 0.00` | Overcast neutral `S03` (`#C6AE8C` on `E10`); reads warmer golden `#D4A97A` in direct sun (`S06, S07`) and cooler `#99846B` in tree shade. |
| **`Edge E13` Painted Pilasters (9×)** | Matte charcoal-black painted running-bond brick (brick mortar texture still visible through matte paint in `S03`!) | `#262730` | `(0.020, 0.021, 0.028)` | `R = 0.78, M = 0.00` | `S03, S04, S05, S06` (post-2023); contrast against unpainted buff rear pilasters on `E03` (`S09`). |
| **`Edge E13` Recessed Spandrels (8×)** | Smooth matte warm cream / off-white architectural panel | `#D1C0AB` | `(0.64, 0.53, 0.41)` | `R = 0.65, M = 0.00` | `S03, S05, S07, S08` (`#C7B9A7–#D1C0AB` in neutral sky). |
| **`Edge E10` Vertical Spandrel Panels** | Smooth matte charcoal-black painted metal spandrel panel | `#2B3038` | `(0.024, 0.030, 0.039)` | `R = 0.50, M = 0.15` | `S03, S04, S05, S06` (reflects slight sky blue `#343C4D` at grazing angle). |
| **Roof Fascias, Soffits & A-Frame Canopy** | Matte dark charcoal / near-black painted metal fascia & timber truss; standing-seam black canopy roof | `#222528` | `(0.016, 0.019, 0.021)` | `R = 0.55, M = 0.15` | `S03, S04, S05, S06` *(Note: NW garage soffit on `E05` is off-white `#E5E2DA` with dark-green `#243B2C` standing-seam shed roof, `S09`).* |
| **Vestibule Wood Cladding (`E11–E12`)** | Warm natural stained vertical cedar / redwood tongue-and-groove boards (`~0.10 m` board pitch) | `#6E472B` | `(0.155, 0.063, 0.024)` | `R = 0.62, M = 0.00` | `S03, S04, S05` (rich warm amber-cedar under canopy). |
| **Base / Terrace Split-Face CMU** | Matte-black painted split-face concrete masonry units (`0.406 × 0.203 m` courses) | `#1E2024` | `(0.013, 0.014, 0.018)` | `R = 0.86, M = 0.00` | `S03, S04, S06` (heavy rock-faced block relief). |
| **Wall Coping Caps, Sills & Steps** | Unpainted weathered light-gray precast concrete / Indiana limestone capstones | `#B2A99B` | `(0.45, 0.39, 0.33)` | `R = 0.78, M = 0.00` | `S03, S04, S07, S08, S09`. |
| **Window Frames (`Courtyard` vs `West`)** | Courtyard (`E13, E10`): dark charcoal-black anodized/painted aluminum (`#1F2226`); Rear West (`E03`): white vinyl/aluminum (`#EAECEF`); Glazing: dark neutral reflective glass with subtle transmission + interior blinds | `#1F2226` / `#EAECEF` | `(0.014, 0.016, 0.019)` | Frame `R=0.42, M=0.30`; Glass `R=0.06` | `S03, S05, S07, S09`. |
| **Roof Membranes (`North` vs `SW` Wing)** | **North Wing:** weathered light off-white TPO (`#D8D8D4`, `R=0.72`); **SW Wing:** matte dark charcoal-black EPDM (`#232426`, `R=0.82`); **HVAC units:** galvanized gray (`#A8ACB0`, `M=0.45, R=0.45`) | `#D8D8D4` / `#232426` | `(0.69, 0.69, 0.66)` / `(0.017, 0.018, 0.019)` | `R = 0.72–0.82` | `S01, S10, S12`. |

---

## 7. Evidence-Led Construction Brief for Second-Pass Modeler

1. **Preserve coordinate frame & `AssetRoot` (`AGENT_BRIEF.md` section 5):**
   - Keep `Asset_massing_triangle_fraternity_8477ad9` in **campus world coordinates** (`placement_origin_xy_m = null`), add an `AssetRoot` empty at `(0, 0, 0)` identity transform parenting every mesh, and keep **`min_z >= 0.00 m`** across all objects so `sp_render.py` places `SP_Ground` flush at `Z = 0.00 m`.
2. **Decompose `FID 777` into its 4 true roof-height volumes + 1 at-grade pad (never a single `10.65 m` extrusion):**
   - **1968 North Wing (`X = -293.72..-264.68, Y = -217.18..-204.05`):** 3 stories, soffit `9.99 m`, dark-charcoal `0.55 m`-overhanging fascia `9.99..10.80 m`, light off-white TPO roof deck `10.55 m` + 3 low hatches/ventilator (`11.4 m`).
   - **1963 South/West Wing (`X = -300.01..-279.72, Y = -235.57..-217.55`):** 2 tall stories, soffit `8.33 m`, dark-charcoal `0.55 m`-overhanging fascia `8.33..8.95 m`, matte-black EPDM roof deck `8.67 m` + N–S galvanized HVAC spine (`10.45 m`) + 4 exhaust units (`9.65–9.94 m`).
   - **Re-Entrant Hyphen (`E11–E12`):** 2 stories (`Z = 7.95 m` dark parapet), single `2F` window (`5.15..6.75 m`), recessed vertical-cedar vestibule (`1.20..3.85 m`), and open-truss matte-black steep A-frame canopy (`eaves 3.85 m, ridge 5.25 m`).
   - **NW 1-Story Garage (`E04–E06`):** unpainted buff brick, `2.44 × 2.13 m` white overhead garage door on `E05`, white `0.40 m` soffit, `12.5°` dark-green standing-seam shed roof (`3.55..4.12 m`).
   - **At-Grade West Pad (`E00–E02`):** concrete apron `Z = 0.00..0.08 m` (remove the erroneous first-pass West portico and `-305.39 m` X-bound overhang).
3. **Differentiate every facade family accurately (never apply a uniform window grid):**
   - **`E13` (SW Wing E Courtyard):** `1.19 m` buff SE corner pier + 9 matte-black brick pilasters (`0.54 m` W × `0.14 m` proud) + 8 recessed `1.12 m` bays (`2×2` windows `1.45..4.65 m` & `6.41..8.33 m` separated by smooth warm-cream spandrels `4.65..6.41 m`).
   - **`E10` (North Wing S Courtyard):** 4 recessed `1.36 m` vertical channels (`s = 2.12, 6.29, 10.46, 14.63 m` from `V11`) with matte-black metal spandrels and `1-over-hopper` windows on all 3 floors.
   - **`E09` (North Wing E End Wall) & `E07` (North Wing W End Wall):** 0 windows; mount the `2.07 × 1.84 m` Triangle Delta/T-square crest on `E09` (`3.25 m` north of `V10`, `Z = 6.47..8.31 m`).
   - **`E16` (SW Wing S Feature Wall):** 0 windows; mount 8 diagonal matte-black 3D letters `T R I A N G L E` (`Z ≈ 5.8 -> 3.2 m`).
   - **`E03/E19` (SW Wing W Wall):** unpainted buff-brick pilasters + white-framed `2×2` windows (`4` bays matching `S09, S10, S15`).
   - **`E08` (North Wing N Wall):** 6 vertical 3-story window/spandrel channels on the `4.17 m` residential module (`S10`, labelled estimate).
   - **SE Terrace & Glazing:** `+1.20 m` terrace deck (`X = -279.9..-272.0, Y = -225.2..-218.2`), matte-black split-face CMU walls (`0.00..1.04 m`), light-gray precast coping (`1.04..1.20 m`), black picket guardrails (`to 2.25 m`), 5-riser East stair + cheek piers, East-to-West sloped ADA ramp along `E10`, and interior floor slabs strictly hidden behind spandrels (`Z ≈ 5.20 m` in SW Wing; `Z ≈ 4.20 m` & `7.10 m` in North Wing) with varied window blinds.

---

## 8. Explicit Gap & Conflict Register

| Gap / Affected Area | Why Current Evidence Is Incomplete & Sources Exhausted | What Would Resolve It | Modeling Guidance / Impact |
| :--- | :--- | :--- | :--- |
| **1. North Parking-Lot Facade (`Edge E08`, `28.83 m`) Exact Channel Count & 2023 Spandrel Color** | Consulted all 7 subpages of `purduetriangle.com`, GoFundMe campaign, 1,092 Wikimedia Commons Purdue files, 146 *Purdue Debris* records (`1911–2007`), Purdue `pbuildings` archive (`2612–2623`), BCR 2024 Beering drone set (`0527–0561`), and multi-year IndianaMap orthos (`2005–2023`). Only 2015 NW Flickr aerial `S10` (`~2.5 px/m` in grazing light) shows `E08` directly, confirming vertical dorm window channels but not resolving exact count (`6` vs `7`), ground-floor rear egress doors, or whether rear `E08` spandrels were painted black in 2023 (note rear `E03` pilasters were left unpainted in `S09`). | Close ground-level leaf-off photo from the North private parking lot (`Y ≈ -190 m` looking South). | **Moderate impact on `north` / `northwest` / `eye_north` views:** lay out 6 vertical 3-story channels on the verified `4.17 m` `E10` module (`s = 3.99..24.84 m`) + 1 plausible centered rear exit door if needed, and record as a **module-constrained estimate**. |
| **2. Recessed SW South Wall (`Edge E18`, `8.27 m`) & Lower Southern West Wall (`Edge E03/E19`)** | Mature street trees along W. 1st St screen `E18` in `S03, S06, S10`, and parked cars/trees screen the southern ground level of `E03/E19` in `S10` (`S09` covers only the northern bay of `E03` + NW garage `E05`). | Leaf-off pedestrian photos from W. 1st St sidewalk (`X ≈ -296, Y ≈ -244`) and from the southern end of the ATO/Triangle parking alley. | **Low–moderate impact on `southwest` / `west` views:** use the verified `S09` unpainted buff-pilaster + white `2×2` window detail across the 4 upper bays observed in `S10`, without inventing unverified loading docks or ornaments. |
| **3. Sunken SE Basement Walkout (`Z = -2.27 m`) vs. `sp_render.py` Ground Plane** | Real building has a `-2.27 m` sunken patio with 2 double multi-pane walkout doors under `E13` Bays 1–4 (`S02, S07`), but `sp_render.py` drops `SP_Ground` to `min_z`, creating a `2.27 m` artificial plinth around the entire house if modeled below `Z = 0.00 m`. | Shared harness constraint (cannot edit `sp_render.py`). | **Known harness exclusion:** keep all geometry `Z >= 0.00 m` and document the omitted `-2.27 m` walkout well in `change_log.md` and review notes. |
| **4. Original 1963/1968 Architect of Record** | Not named on chapter website, GoFundMe, Purdue GIS, or 1964–1975 *Debris* pages; Tippecanoe County / private chapter blueprints are not publicly posted online. | Physical chapter housing corporation blueprints or 1963/1968 municipal building permits. | **Zero geometric impact** (masses, roof planes, and bay schedules are directly measured from LiDAR, orthos, and photos). |

---

## 9. Interior Layout & Glazing Evidence Summary (`interior_layout.md`)

- **Current saved asset (`04ea9d4626d5...`):** **`none`** — 1 hollow exterior mesh object (`"Triangle Fraternity"`), zero interior floor slabs, zero partitions, zero furniture.
- **Full second-pass interior dossier (`interior_layout.md`, added 2026-12-09):**
  - **Split-level floor elevations:** Level 1 shared datum at **`Z = +1.20 m`** across both wings + hyphen (`NW 1-story garage` at `Z = +0.05 m`); **North Wing `2F` at `Z = +4.25 m` & `3F` at `Z = +7.15 m`** (inside `E10` black spandrels `3.83..4.89 m` & `6.64..7.95 m`) vs. **South/West Wing `2F` at `Z = +5.35 m`** (inside `E13` cream spandrel `4.65..6.41 m`, `+1.10 m` split-level transition in the hyphen); full `-2.27 m` basement documented and excluded below `Z = 0.00 m` per the `sp_render.py` ground rule.
  - **Calibrated signature spaces (`S15, S17–S22`):** Full 360° layout and PBR finishes for the **L-shaped `1F` Main Living Room / Piano & Fireplace Lounge (`~215 m²`, all 8 `E13` bays)**, **Re-Entrant Main Entrance Delta Foyer (`1F-H`, backlit wooden Δ wall & wood T&G frieze)**, **NW Dining Hall & Commercial Kitchen (`3` West `E03` bays in `S23`)**, **Enclosed South Egress Stair (`E15–E17`)**, **NW Grand Prix Workshop Garage (`E04–E06`)**, and **Module-Constrained `1F–3F` Residential/Study Suites** (`72`-brother capacity; `S13`).

---

## 10. Preserved Earlier Research Record & Provenance (`2026-10-30`)

All earlier source snapshots and provenance files in `research/second_pass/buildings/massing_triangle_fraternity_8477ad9/sources/` (`source_register.json`, `triangle_lidar_height_screen_2018.json`, `indiana_2023_ortho_triangle.jpg`, `indiana_2023_ortho_triangle_footprint_overlay.png`, `purdue_triangle_home_2026-10-30.html`, `purdue_triangle_about_2026-10-30.html`, `triangle_alumni_summer_refresh_2023.html`, `triangle_post_sri_exterior_homepage.jpg`, `triangle_chapter_house_dusk.png`) and `audit/triangle/` are preserved intact. Key advances in this `2026-12-08` pass over the `2026-10-30` provisional checkpoint:
1. Upgraded the street-side orientation from a provisional inference to exact 3D survey registration at the **NW corner of N. University St & W. 1st St** (`S01, S04, S11`).
2. Replaced the coarse 25-point unclassified DSM screen with full 36,904-point **2018 3DEP QL2 point-cloud segmentation** (`S02`, `NAVD88 - Geoid12B`), isolating the `+10.55 m` North Wing, `+8.67 m` South/West Wing, `+7.85 m` hyphen, `+3.85 m` `12.5°` NW 1-story garage, `+1.20 m` SE terrace, `-2.27 m` sunken walkout patio, and `+0.03 m` at-grade West pad `E00–E02`.
3. Added **frontal East elevation `S04`**, **pre-2023 courtyard walkout close-ups `S07–S08`**, **West/NW garage close-up `S09`**, **2015 NW oblique aerial `S10`**, **multi-year 2005–2023 orthophotos `S12`**, **1969 & 1972 *Purdue Debris* archives `S13–S14`**, and **2026 interior West-window verification `S15`**, resolving the 1963/1968/1990s/2023 phasing, exact `E13` (8-bay) and `E10` (4-strip) opening schedules, `E09` Delta crest, and `E16` diagonal `TRIANGLE` lettering.
