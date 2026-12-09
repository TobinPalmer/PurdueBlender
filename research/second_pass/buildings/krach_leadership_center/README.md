# Krach Leadership Center (`krach_leadership_center`) — Second-Pass Exterior Research Dossier

- **Stable Building ID:** `krach_leadership_center` (Queue Rank **128**, Owner **Rossen**, Mode **`exterior_only`**)
- **Official Name & Abbreviations:** Krach Leadership Center (`KRCH`; facility code `4000-WADM-1658`; pre-dedication project name *Center for Student Excellence and Leadership* / `CSEL`)
- **Street Address:** 1198 Third Street, West Lafayette, IN 47907-2109
- **Asset & Collection:** `modular/buildings/krach_leadership_center.blend` → `Asset_krach_leadership_center` (`AssetRoot` at identity; `kind: "detailed"`, local coordinates translated to `placement_origin_xy_m = [-639.864181, 22.387328]`)
- **Dossier Status:** Construction-ready exterior brief (compiled 2026-12-09)

---

## 1. Identity, Reference Condition, Boundaries, and Interior Scope Note

### 1.1 Architectural Identity & Chronology
Designed by **Sasaki Associates** (Design Architect, following Sasaki's 2008 Purdue Master Plan) in collaboration with **Scholer Corporation** (Architect of Record) and **Fink Roberts & Petrie** (Structural Engineer), the Krach Leadership Center is a **four-story + partial-basement + mechanical-penthouse** LEED Gold student leadership and academic support hub anchoring Purdue's Third Street Student Success Corridor. Structural engineering records (`frp_krach_project.html`) list structural completion in 2013; Sasaki (`sasaki_project.html`) records building completion in **July 2014**, and Purdue officially opened and dedicated the facility on **September 27, 2014** in honor of alumnus Keith Krach. Published gross floor area varies slightly by accounting standard: **81,502 GSF** (Scholer Corp / Purdue Newsroom) vs **85,000 GSF** (Sasaki / FRP); Purdue Emergency Preparedness (`S18`) records the exact First Floor exterior gross footprint area as **16,185 sq ft** (`1,503.6 m²`), matching Purdue GIS `FID 902` (`1,503.22 m²` = `16,180 sq ft`) to within `0.03%`.

### 1.2 Target Reference Condition (Contemporary 2023–2026)
All primary architectural massing, masonry, limestone curtainwall frames, punched fenestration, canopies, and the 2-tier rooftop penthouse remain unchanged since 2014 (`S05`–`S09` vs `S01`, `S10`–`S13`). Two minor post-2014 changes are reconciled:
1. **Interior retail tenant behind East ground-floor glazing:** Originally open retail/study space (2014), Room `169` hosted the staffed *Amazon@Purdue* pickup store (2015, `S18`/`S19`) and subsequently transitioned to Amazon Hub Lockers. Exterior storefront mullions on `E04` and `E00` were **not** altered (`S01`, `S10`, `S12`).
2. **Third Street Promenade (c. 2020–2021) & Temporary Banners:** Third Street along the south frontage was converted into a cycle track / pedestrian promenade with black bollards and concrete planters (`S01`, `S12`, `S15`), which belong to shared precinct `precinct_third_street_promenade` (`README.md` L655), **not** this building asset. In April 2025 (`S10`, `S11`), a removable vinyl promotional banner (*"Building a Better World Together"*) hung on the blank brick core of `E00`; as a non-permanent banner, it must **not** be modeled as architecture. Similarly, the red/bronze abstract sculpture on the SW corner plaza (`S05`, `S12`, `S14`) is freestanding campus art outside the structural shell.

### 1.3 Asset Boundaries & Neighbor Separation
- **East (`+11.4 m` clear pedestrian mall gap across `X = +35.2 m` to `+46.6 m`):** *Third Street Suites* (now *Griffin Residence Hall North*, 5 stories, U-shaped, also by Sasaki/Scholer, `S02`, `S08`, `S17`). Never merge Third Street Suites photographs (`3rd St. Market` / `Starbucks` / 5–6 story glass stair tower) into Krach.
- **North (`Y > +14.2 m`):** *Krach Lawn* open campus green (`S02`, `S09`–`S11`, `S17`), bounded north by Meredith South / Shreve.
- **South (`Y < -14.2 m`, across Third Street):** *Windsor Halls* (`Vawter` and `Wood`, `S02`, `S07`).
- **West (`X < -35.2 m`, across N. Martin Jischke Drive):** *France A. Córdova Recreational Sports Center* (`Co-Rec`, `S02`).

### 1.4 Exterior-Only Mode & Available Interior Evidence
Per `AGENT_BRIEF.md` §1.6 (`mode: "exterior_only"`), interior room build-out is out of scope except what reads through exterior glazing:
- **Documented interior sources retained for future work:** Official CAD floor plans for Floors 1–4 (`S18`, `S19`; raw `1920×960` files `plan_krach_first..fourth_full.jpg` in cache), atrium stair & Room 260 interior photographs (`S20`, plus `sasaki_03_main_lobby.jpg`, `sasaki_05_img2090.jpg`, `sasaki_10_img2262.jpg`, and PMU `Chill-Zone.jpg`, `Int-1.jpg`, `Int-2.jpg` in cache). A partial basement is documented in `purdue_emergency_plan.html` and GIS (`B = -17.4 ft`), has zero above-grade windows or areaways, and **must not** be modeled below `Z = 0.000 m` due to the `sp_render.py` ground-plane rule.
- **Glazing-visible interior elements required for exterior fidelity:** (a) the **4-story open switchback stair** with white terrazzo treads and translucent etched-glass guards (`McGrory Glass`, `S06`, `S20`) directly behind the central South 5-bay curtainwall (`E07` + `E08` Bay 1, `X = -16.0` to `-1.5 m`, `Y = -13.9` to `-7.5 m`), (b) the **double-height Room 260 space** (`F2–F3`, `X = +1.8` to `+9.2 m`, `Y = -14.1` to `-6.5 m`) so no 3rd-floor slab bisects the 2-story window on `E04` (`S06`, `S20`), and (c) clean floor slabs, ceilings, and neutral interior backing partitions behind all other windows so no sky light-leaks or black voids appear.

---

## 2. Coordinate Frame, CAD GIS Footprint (`FID 902`), and CW Edge Index (`E00`–`E15`)

### 2.1 Local Coordinate Frame
- **Origin:** `placement_origin_xy_m = [-639.8641814, 22.3873284]` in campus world metres (`+X` East, `+Y` North, `+Z` Up; geographic origin `40.4274° N, -86.9137° W`).
- **Envelope (`FID 902` ground-floor wall ring, `S21`):** `X ∈ [-35.200, +35.200] m` (`70.400 m` E–W), `Y ∈ [-14.181, +14.181] m` (`28.363 m` N–S), area `1,503.22 m²`.

### 2.2 Architectural Discovery in the 136-Vertex Raw GIS Ring (`S21`)
Unlike coarse roof-traced GIS polygons, Purdue's `FID 902` ring (`4000-WADM-1658`) was exported directly from the first-floor architectural CAD wall plan (`S18`) and encodes exact structural bay geometry:
- **Standard masonry bay module (`14'-0" = 4.265 m`):** Repeated `3.046 m` (`10'-0"`) recessed window/storefront bays (`0.038 m = 1.5"` masonry recess) alternating with `1.219 m` (`4'-0"`) projecting brick piers along `E04` (7 bays), `E10` (3 bays), and `E14` (4 bays).
- **Central atrium curtainwall module (`E07`):** Four `3.021 m` (`9'-11"`) projecting pale-limestone box frames (`+0.305 m = 1'-0"` projection beyond adjacent recessed mullions) alternating with `0.584 m` (`1'-11"`) recessed vertical glazed reveal slots.
- **Paired entrance door clear openings:** `1.929 m` (`6'-4"`) with `1.015–1.054 m` (`3'-4"` to `3'-5.5"`) sidelight bays at `1H03` (`E08`), `1H04` (`E03`), and `1H02` (`E12`).

### 2.3 Clockwise Perimeter Edge Table (`E00`–`E15`, 0.25 m Simplified Wall Planes, `S01b`)

| Edge | Start `(X, Y)` m | End `(X, Y)` m | Length (m) | Outward Normal | Architectural Zone |
| :--- | :--- | :--- | ---: | :--- | :--- |
| **`E00`** | `(-6.078, +6.041)` | `(+35.200, +5.965)` | `41.278` | North (`+Y`) | North Long Wing (Krach Lawn frontage, 15.41 m recessed F1 storefront `X=+12.25..+28.70` at `Y=+5.74`, N brick service court) |
| **`E01`** | `(+35.200, +5.965)` | `(+35.183, -3.381)` | `9.346` | East (`+X`) | East Stair Tower outer face |
| **`E02`** | `(+35.183, -3.381)` | `(+31.377, -3.374)` | `3.806` | South (`-Y`) | East Stair Tower south step-in into SE canopy notch |
| **`E03`** | `(+31.377, -3.374)` | `(+31.354, -14.145)` | `10.771` | East (`+X`) | SE Recessed East Face (`1H04` entrance under SE canopy + F2–F4 3-story corner box window) |
| **`E04`** | `(+31.354, -14.145)` | `(+1.882, -14.129)` | `29.472` | South (`-Y`) | SE Main Street Wing (`3-story` brick face at `Y=-14.14`; **F4 sets back `0.98 m` to `Y=-13.16`**) |
| **`E05`** | `(+1.882, -14.129)` | `(+0.993, -14.089)` | `0.889` | South (`-Y`) | West corner brick pier of 3-story SE projection |
| **`E06`** | `(+0.993, -14.089)` | `(+0.995, -13.160)` | `0.929` | West (`-X`) | 3-story brick step-back return to central curtainwall & F4 clerestory plane |
| **`E07`** | `(+0.995, -13.160)` | `(-15.375, -14.059)` | `16.395` | SSW (`-87.0°`) | Central Angled Atrium Curtainwall (`3.0°` plan angle; Bays 2–5 of 5-bay limestone curtainwall) |
| **`E08`** | `(-15.375, -14.059)` | `(-35.131, -13.896)` | `19.756` | South (`-Y`) | SW Wing South Face (Bay 1 of curtainwall on F2–F4 over `1H03` doors + SW canopy + 6 punched windows/floor) |
| **`E09`** | `(-35.131, -13.896)` | `(-35.195, -6.883)` | `7.013` | West (`-X`) | SW West-Facing Corner Facet (solid F1 brick + F2–F4 3-story limestone box curtainwall) |
| **`E10`** | `(-35.195, -6.883)` | `(-30.449, +6.088)` | `13.812` | WNW (`159.9°`) | Angled Martin Jischke Drive Facade (`20.1°` bend from `E09`) |
| **`E11`** | `(-30.449, +6.088)` | `(-30.443, +9.745)` | `3.657` | West (`-X`) | NW Solid Brick West Return |
| **`E12`** | `(-30.443, +9.745)` | `(-24.654, +9.734)` | `5.788` | North (`+Y`) | NW Entrance Vestibule (`1H02`) & F2–F4 3-story limestone box window |
| **`E13`** | `(-24.654, +9.734)` | `(-24.646, +14.153)` | `4.419` | West (`-X`) | NW Pavilion West Return (solid brick S + 1-bay limestone curtainwall W return at N corner) |
| **`E14`** | `(-24.646, +14.153)` | `(-6.063, +14.117)` | `18.583` | North (`+Y`) | NW Pavilion North Face (4-bay projecting limestone F2–F4 curtainwall over 1F brick/storefront) |
| **`E15`** | `(-6.063, +14.117)` | `(-6.078, +6.041)` | `8.077` | East (`+X`) | Re-entrant East Return onto Krach Lawn (1-bay limestone return + F2–F4 window stack + F1 `1S01` exit) |

---

## 3. Roof, Massing, Level Constraints, and 2018 3DEP LiDAR Analysis (`S01`, `S04`, `S21`)

### 3.1 Dataset Provenance, CRS, and Ground Datum (`Z = 0.000 m`)
- **LiDAR Source (`S04`):** USGS 3DEP / Indiana Statewide LiDAR 2017–2018 QL2, tile `in2018_29951885_12.copc.laz`, native CRS `NAD83(HARN) / Indiana West (ftUS) + NAVD88 height - Geoid12B (ftUS)`, vertical scale `0.30480061 m/ftUS`. Cropped point cloud (`39,328` pts: `24,556` class-2 ground, `14,707` class-1 unclassified/building) archived in cache. Note a `-0.10 m X, -0.65 m Y` projection offset between Purdue's linear geographic formula and rigorous `NAD83(HARN)` when overlaying raw points (`S04`).
- **Perimeter Bare-Earth Datum (`g_ref`):** Median of `5,339` class-2 ground returns in the `1–15 m` exterior ring = **`189.321 m` NAVD88 (`621.13 ft`)**. Site grade is nearly flat: South sidewalk `189.312 m` (`-0.01 m`), SW plaza `189.229 m` (`-0.09 m`), North Krach Lawn `189.309 m` (`-0.01 m`), NW entry plaza `189.342 m` (`+0.02 m`), North patio `189.513 m` (`+0.19 m`), East pedestrian mall `189.589 m` (`+0.27 m`), West Jischke sidewalk `189.022 m` (`-0.30 m`).
- **Critical `sp_render.py` Ground Constraint:** **Zero geometry in `Asset_krach_leadership_center` may sit below `Z = 0.000 m`.** Set local `Z = 0.000 m` at `g_ref` (`189.321 m` NAVD88), with a `+0.26 m` dark granite/precast base plinth and two-riser SW concrete entry landing (`S14`) up to Finished First Floor **`F1 = +0.265 m`** (`622.0 ft = 189.586 m` in Purdue GIS `Elevation`).

### 3.2 Reconciled Floor-to-Floor & Roof Elevation Schedule (Measured GIS + LiDAR)
Purdue GIS (`S21`) supplies exact CAD story elevations in feet above `F01`: `F01 = 0`, `F02 = 15.3 ft` (`4.663 m`), `F03 = 30.6 ft` (`9.327 m`), `F04 = 46.0 ft` (`14.021 m`), `F05 = 61.3 ft` (`18.684 m` structural main roof), `R = 76.0 ft` (`23.165 m` structural penthouse roof). Adding `F1 = +0.265 m` matches the 2018 3DEP LiDAR roof planes to within `0.06–0.24 m` (insulation + membrane thickness):

| Level / Roof Tier | Plan Extent (Local `X, Y` m) | GIS Structural Z (m) | LiDAR Measured Surface Z (m above `g_ref`) | Basis & Notes |
| :--- | :--- | ---: | ---: | :--- |
| **Surrounding Grade (`g_ref`)** | Exterior perimeter | — | **`0.00 m`** (`189.321 m` NAVD88) | Measured LiDAR class-2 median (`n=5,339`); hard lower bound `Z >= 0.000 m` |
| **Finished Floor 1 (`F1`)** | Full `E00`–`E15` footprint | `+0.265 m` | `+0.20` to `+0.27 m` (N/E patios) | Measured GIS `Elevation = 622 ft` & 2 risers at SW plaza (`S14`) |
| **North Service Screen Wall** | `X ∈ [-4.8, +0.2], Y ∈ [+6.04, +11.6]` | — | **`+2.65 m`** (coping top) | Measured LiDAR (`+2.6–2.7 m`) + `S09` brick enclosure + `S18` plan |
| **1F Canopies (`SW`, `SE`, `NW`)** | SW: `X[-35.5..-16.0], Y[-16.4..-13.9]` (wraps W `0.6 m` to `Y=-10.8`); SE: `X[+31.36..+35.18], Y[-14.15..-3.38]`; NW: `X[-29.2..-25.6], Y[+9.74..+12.0]` | — | **`+4.70` to `+4.76 m`** (top of fascia; soffit `~+4.32 m`) | Measured LiDAR (`+4.76 m` SW, `+4.75 m` SE `n=68`, `+4.70 m` NW) + F2 plan canopy outlines (`S19`) |
| **Finished Floor 2 (`F2`)** | Full footprint (minus stair void) | **`+4.93 m`** (`+4.66 m` above F1) | — | Purdue GIS `F02 = 15.3 ft` (`4.663 m` floor-to-floor) |
| **Finished Floor 3 (`F3`)** | Full footprint (minus stair & Rm 260 voids) | **`+9.59 m`** (`+9.33 m` above F1) | — | Purdue GIS `F03 = 30.6 ft` (`4.663 m` F2→F3) |
| **Finished Floor 4 (`F4`)** | Footprint with `E04` set back `0.98 m` to `Y = -13.16 m` | **`+14.29 m`** (`+14.02 m` above F1) | — | Purdue GIS `F04 = 46.0 ft` (`4.694 m` F3→F4) |
| **3F SE South Brick Coping Ledge** | `X ∈ [+0.99, +31.35], Y ∈ [-14.14, -13.16]` | — | **`+15.22 m`** (coping top) | Measured LiDAR (`125` pts at `+15.0–15.5 m`, grid `+15.2 m`) + `S06`/`S07` (`~0.93 m` parapet above F4 slab) |
| **Main 4F Flat Roof Deck (TPO)** | All 4-story wings (inside `0.45 m` parapets) | `+18.95 m` (`F05 = 61.3 ft`) | **`+19.01 m`** (`p10=18.95, p90=19.08`) | Measured LiDAR (`n=2,396` pts); white TPO membrane with shallow drain sumps (`S01`). Note: circular white mark at `(X=+7.5, Y=+0.5)` in `S01` is a flat `+19.1 m` membrane patch, **not** a dome/skylight (`S04`, `S19`). |
| **Main 4F Limestone Parapet Coping** | Full 4-story roof perimeter | — | **`+19.58 m`** (`0.57 m` above TPO deck) | Measured LiDAR (`n=333` rim pts at `+19.50–19.64 m`) + `S05`–`S09` |
| **NW Mechanical Penthouse (Main)** | `X ∈ [-21.48, -6.07], Y ∈ [-4.94, +14.12]` (`15.41 × 19.06 m`; flush with `E14` N & `E15` E, set back `3.17 m` E of `E13`) | `+23.43 m` (`R = 76.0 ft`) | **`+23.67 m`** deck / **`+23.90 m`** parapet (`+4.32 m` above 4F coping) | Measured LiDAR (`n=679` pts) + `S01` ortho + `S09`–`S11`, `S15` |
| **SE Elevator / Stair Overrun Bulkhead** | `X ∈ [-7.13, -2.08], Y ∈ [-4.95, +2.07]` (`5.05 × 7.02 m` over `1S01/1E01` core, projecting `3.99 m` E of `E15`) | — | **`+24.92 m`** deck / **`+25.10 m`** parapet (`+1.20 m` above main penthouse) | Measured LiDAR (`n=88` pts, max `+25.18 m`) + `S01` + `S07`, `S09`–`S11` |

---

## 4. Per-Face, Per-Floor Opening Schedules (`E00`–`E15`)

### 4.1 Standard Vertical Opening Elevations (Estimated from Calibrated `4.663 m` Floor Rhythm + `S05`–`S15`)
- **Ground-Floor Storefront (`F1`, finished slab `+0.265 m`):** Dark granite/precast sill curb to `+0.35 m`; clear vision glass `+0.35 m` to `+2.75 m` (`2.40 m` tall, matching `2.15 m` paired entrance doors + transom bar); upper transom glass `+2.82 m` to **`+3.95 m`**; flush pale limestone lintel band (`+3.95 m` to `+4.32 m` on brick bays `E04`, `E10`, `E00`, `E14`).
- **Standard Punched Masonry Windows (`F2`, `F3`, `F4`):** Clear opening **`1.18 m` wide × `2.85 m` tall** (`~3'-10.5" × 9'-4"`, 1-over-1 or fixed vision pane with dark bronze/charcoal aluminum perimeter frame recessed `0.10 m` into brick, topped by a `0.24 m` tall flush pale limestone lintel with `0.08 m` bearing ears and a `0.12 m` tall × `0.05 m` projecting pale limestone sill):
  - **`F2`:** Sill `+5.75 m`, Head `+8.60 m` (`0.82 m` above `F2 = +4.93 m`)
  - **`F3`:** Sill `+10.41 m`, Head `+13.26 m` (`0.82 m` above `F3 = +9.59 m`)
  - **`F4`:** Sill `+15.11 m`, Head `+17.96 m` (`0.82 m` above `F4 = +14.29 m`; `1.62 m` brick + coping spandrel to `+19.58 m`)
- **Projecting Pale-Limestone Curtainwall Box Modules (`E07`, `E08` Bay 1, `E09`, `E03`, `E12`, `E14`, `E15`, `E04` F4):** Outer pale limestone surround (`0.26–0.30 m` face width, projecting `+0.305 m` proud of recessed wall/slot plane, `S21`, `S05`–`S09`), spanning continuously from `+0.27 m` (on `E07`) or `+4.76 m` (on `F2`–`F4` upper boxes) up to `+18.95 m`, with `0.42 m` pale limestone horizontal spandrel bars at floor lines (`+4.55..+4.97 m`, `+9.25..+9.67 m`, `+13.95..+14.37 m`). Each `3.02 m` box is split vertically by a `0.22 m` limestone intermediate mullion in an **asymmetric ~`2:1` (`1.85 m` wide + `0.75 m` narrow) rhythm**, plus a thin dark aluminum horizontal muntin `~0.95 m` below each head (`S05`, `S06`).

### 4.2 Edge-by-Edge Opening Schedule (Clockwise `E00` → `E15`)

#### `E00` — North Long Wing (`X = -6.078 → +35.200 m, Y = +6.00 m`, `L = 41.28 m`; Sources: `S09`–`S11`, `S18`, `S19`, `S21`)
- **Floor 1 (`+0.27` to `+4.32 m`):**
  - `X = -6.08 → +12.25 m` (`18.33 m` West core): Solid red brick behind the **North Brick Service Enclosure** (`X = -4.8 → +0.2 m, Y = +6.04 → +11.6 m`, `+2.65 m` brick screen wall with pale limestone cap, gray painted double service gates on its east return protected by 3 yellow pipe bollards, `S09`, `S18`), with `1` double hollow-metal receiving door (`Room 154`) at `X ≈ -1.8 m` inside the court and `1` single flush hollow-metal exit door at `X ≈ +10.2 m` (`S18`).
  - `X = +12.25 → +28.70 m` (`16.45 m` Recessed Patio Storefront at `Y = +5.74 m`, `0.25 m` masonry recess `S21`): Continuous full-height dark-mullioned storefront (`11` vertical bays, including paired glass exit doors at `X ≈ +12.8..+14.6 m` and single/paired exit door at `X ≈ +27.0..+28.5 m`, `S09`, `S18`) beneath a continuous flush pale limestone lintel band (`+3.95..+4.32 m`). Fronted by concrete terrace and wide 5-riser steps down to Krach Lawn (`S09`, `S17`).
  - `X = +28.70 → +35.20 m` (`6.50 m` East stair/corner): Solid red brick (`0` openings, `S09`, `S18`).
- **Floors 2, 3, and 4 (identical across all 3 upper floors: `10` punched windows/floor = `30` total; `S09`, `S10`, `S19`):**
  - `X = -6.08 → +9.6 m` (`15.7 m` Restroom/MEP core): **Solid red brick (`0` windows)**. *(Ignore April 2025 temporary vinyl banner in `S10`/`S11`.)*
  - `X = +10.4 m`: **1 single** vertical punched window (`1.18 × 2.85 m`, east end of `252` / west of `273/365/492`).
  - `X = +11.0 → +13.6 m`: Wide brick pier (`2.6 m`).
  - `X = +13.6 → +28.4 m` (aligned over the `16.45 m` F1 storefront): **8 vertical punched windows** arranged as **`1` single + `3` pairs + `1` single** (`centers X ≈ +14.2, [+16.6, +18.3], [+20.8, +22.5], [+25.0, +26.7], +28.1 m`; `0.52 m` narrow brick mullion within pairs, `1.30 m` brick pier between groups, `S09`, `S19`).
  - `X = +28.7 → +31.1 m`: Wide brick pier (`2.4 m`).
  - `X = +31.8 m` (east end of `283/365D/480`): **1 slightly wider single** vertical punched window (`~1.35 × 2.85 m`, `S09`, `S19`), followed by `2.7 m` corner brick pier to `X = +35.20 m`.

#### `E01` — East Stair Tower Outer Face (`X = +35.19 m, Y = +5.97 → -3.38 m`, `L = 9.35 m`; Sources: `S08`–`S10`, `S18`, `S19`)
- **Floor 1:** Solid red brick (`0` openings, `S09`, `S18`).
- **Floors 2, 3, and 4:** **1 vertical stack of stairwell windows** (`1` window/floor = `3` total, `1.35 × 2.85 m` with flush limestone lintel & projecting sill, centered at stair landing `Y ≈ +1.30 m`, leaving `~4.0 m` solid brick piers north and south, `S09`, `S10`, `S19`).

#### `E02` — East Stair South Step-In (`X = +35.18 → +31.38 m, Y = -3.38 m`, `L = 3.81 m`; Sources: `S07`, `S08`, `S18`, `S19`)
- **Floor 1:** Sheltered under SE canopy (`+4.75 m`); **1 single exit door** (`0.98 m` wide at `X ≈ +33.2..+34.2 m`, `Seg 009`, `S18` yellow exit) discharging south from East Stair.
- **Floors 2, 3, and 4:** Solid red brick (`0` openings, `S08`, `S19`).

#### `E03` — Southeast Recessed East Face (`X = +31.36 m, Y = -3.37 → -14.15 m`, `L = 10.77 m`; Sources: `S07`, `S08`, `S10`, `S18`, `S19`, `S21`)
- **1-Story SE Canopy:** Cantilevers east from `X = +31.36` to `+35.18 m` across `Y = -3.38` to `-14.15 m`, pale stone/metal fascia top at **`+4.75 m`**, enclosing 2 open louver/trellis bays north and 1 solid vestibule roof bay south (`S01`, `S07`, `S19`).
- **Floor 1:** `Y = -3.37 → -9.17 m` (`5.80 m`) solid brick; `Y = -9.17 → -12.15 m` (`2.98 m`, `1H04 Southeast Entrance Vestibule`, `Seg 015–016`): glazed storefront entrance with `1.05 m` north sidelight + `1.93 m` paired aluminum-and-glass doors; `Y = -12.15 → -14.15 m` (`2.00 m`) solid SE corner brick pier (`S18`, `S21`).
- **Floors 2, 3, and 4:** `Y = -3.37 → -9.17 m` solid brick; `Y = -9.17 → -12.15 m` (`2.98 m`): **1 projecting 3-story pale-limestone curtainwall box** (`1.05 m` narrow north lite + `1.93 m` wide south lite per floor across `F2, F3, F4`, `S07`, `S08`, `S10`, `S19`); south of `Y = -12.15 m`: solid brick corner pier (`2.00 m` wide on `F2–F3` to `Y = -14.15 m`; steps in `0.98 m` on `F4` to `Y = -13.16 m`).

#### `E04 + E05` — South-East Main Street Wing (`X = +31.35 → +0.99 m`, `L = 30.36 m`; Sources: `S05`–`S07`, `S12`, `S16`, `S18`–`S21`)
Organized on **7 exact CAD bays** (`3.046 m = 10'-0"` recessed `0.038 m`, separated by six `1.219 m = 4'-0"` brick piers, `S21`):
- `B7` (eastmost): `X = +27.50..+30.54` | `B6`: `+23.23..+26.28` | `B5`: `+18.94..+21.99` | `B4`: `+14.68..+17.72` | `B3`: `+10.41..+13.46` | `B2`: `+6.15..+9.19` | `B1` (westmost): `+1.88..+4.93` (flanked by `0.81 m` east pier & `0.89 m` west pier `E05`).
- **Floor 1 (`Y = -14.14 m`):** All **7 bays (`B1`–`B7`)** hold recessed 2-lite×2-tier ground-floor storefront windows (`3.05 m` wide × `3.60 m` tall, `14` vision lites + `14` transoms total, `0` doors on `E04`, `S06`, `S18`), united by a continuous flush pale-limestone lintel course (`+3.95..+4.32 m`) spanning `X = +1.88 → +30.54 m`.
- **Floors 2 & 3 (`Y = -14.14 m`, 3-story brick projection rising to `+15.22 m` limestone coping):**
  - **West Bays `B1 + B2` (`X = +2.10 → +8.95 m`, Room 260 double-height seminar room):** Merged into **1 monumental 2-story curtainwall picture window** (`6.85 m` wide × `7.50 m` tall, sill `+5.75 m` to head `+13.26 m` with flush limestone lintel), subdivided by dark mullions into **4 vertical columns** (`~1.25 + 2.15 + 2.15 + 1.25 m`) × **4 horizontal rows** (`16` lites, `S06`, `S20`). **No `F3` slab behind this window (`S19`).**
  - **East Bays `B3`–`B7` (`X = +10.41 → +30.54 m`):** Each `3.046 m` bay contains **1 pair of narrow vertical punched windows** (`2 × 1.15 m` wide separated by a `0.75 m` brick mullion = **`5` pairs = `10` punched windows on `F2` and `10` on `F3`**, each with individual flush limestone lintel and projecting sill, `S05`, `S07`, `S19`).
- **Floor 4 Clerestory Setback (`Y = -13.16 m`, set back `0.98 m` north behind `+15.22 m` brick coping):** Continuous **7-bay projecting pale-limestone clerestory ribbon** aligned with `B1`–`B7` (`S06`, `S07`, `S19`): each `3.05 m` limestone box holds a `wide west + narrow east` (`1.85 + 0.75 m`) 2-lite window (`+15.22` to `+18.85 m`), separated by six `1.22 m` recessed dark-framed spandrel/glazed slots, capped by the `+19.58 m` limestone roof coping.

#### `E06` — Central South 3-Story Step-Back Return (`X = +0.99 m, Y = -14.09 → -13.16 m`, `L = 0.93 m`; Source: `S06`)
- **Floors 1–3 (`0.00` to `+15.22 m`):** Solid red brick west-facing corner return (`0.93 m` deep) stepping back to meet the east glazed reveal slot of `E07` (`S06`).

#### `E07` (+ `E08` East Bay 1) — Central 5-Bay Atrium & Switchback Stair Curtainwall (`X = +1.00 → -19.30 m`; Sources: `S05`–`S07`, `S18`–`S21`)
- **Geometry & Plan Kink (`3.0°`):** Five identical `3.021 m`-wide (`+0.305 m` projecting) pale-limestone 4-story curtainwall box frames separated by `0.584 m` recessed vertical glass reveal slots (`S06`, `S21`):
  - **Bays 5, 4, 3, 2 (`E07`, angled `-176.9°` from `(0.99, -13.16)` to `(-16.00, -14.06)`):** Span **all 4 stories (`+0.27` to `+18.95 m`)**. Exact GIS box spans: `Bay 5 [X=+0.74..-2.28]`, slot `[-2.61..-3.19]`, `Bay 4 [-3.52..-6.54]`, slot `[-6.87..-7.45]`, `Bay 3 [-7.78..-10.79]`, slot `[-11.13..-11.71]`, `Bay 2 [-12.04..-15.05]`, kink slot `[-15.42..-16.00]`.
  - **Bay 1 (`E08` east end, straight E–W at `Y = -13.98 m`, `X = -16.32 → -19.34 m`):** Spans **Floors 2–4 (`+4.76` to `+18.95 m`)** directly above the `1H03` entrance vestibule doors and the east end of the SW canopy (`S06`, `S19`). Flanked on its west edge (`X = -19.34..-19.90 m`) by a `0.56 m` recessed glazed reveal slot abutting the SW brick facade (`S06`).
  - **Subdivision per Box:** Each `3.02 m` limestone box has a **`1.85 m` wide west lite + `0.75 m` narrow east lite** (`2:1` split) on each of `F1, F2, F3, F4`, with a thin dark horizontal transom bar `~0.95 m` below each head (`S06`). All `0.584 m` vertical reveal slots are continuous clear vision glass from grade to `+18.85 m`, revealing the illuminated 4-story white-terrazzo & frosted-glass switchback stair (`S06`, `S20`).

#### `E08` — Southwest Wing South Face & Main Canopy Entrance (`X = -19.90 → -35.13 m` brick; `X = -16.00 → -35.13 m` F1; Sources: `S05`, `S06`, `S12`–`S14`, `S18`, `S19`)
- **SW Cantilevered Entrance Canopy (`+4.32 m` soffit, `+4.76 m` fascia top):** Spans `X = -35.5 → -16.0 m` (`19.5 m` E–W), projecting **`2.45 m` south** (`Y = -16.4 m`) and wrapping `~0.6 m` west of `E09` (`Y = -13.9 → -10.8 m`, `S12`, `S14`, `S19`). Pale warm-limestone/precast-toned metal fascia (`0.44 m` tall) carries pinned dimensional brushed-aluminum letters **`KRACH LEADERSHIP CENTER`** centered at `X ≈ -26.5 → -19.5 m` (`S06`, `S12`, `S13`). Underside has white metal soffit panels with recessed downlights on the west half and an **open silver aluminum louver grille** over the east entrance bays (`S14`, `S19`).
- **Floor 1 Storefront (`X = -34.0 → -16.0 m`, inset `~1.1 m` east of `E09` at SW corner to form a covered corner plaza with `2`west-facing glass return bays):** **9 south-facing storefront bays** (`7` vision+transom bays from `X = -34.0 → -19.3 m`, followed by `1.93 m` paired clear-anodized aluminum entrance doors `1H03` at `X = -19.27 → -17.34 m` and `1.02 m` east sidelight `X = -17.34 → -16.32 m`, `S12`, `S13`, `S18`, `S21`).
- **Floors 2, 3, and 4 (`X = -35.13 → -19.90 m`, `15.23 m` brick expanse):** **6 vertical punched windows per floor** (`3` pairs = `18` total across `F2–F4`; pair centers `X ≈ [-32.9, -31.1], [-28.2, -26.4], [-23.5, -21.7] m`, `1.18 × 2.85 m` each with flush limestone lintels & projecting sills, `S05`, `S12`, `S13`, `S19`). *(Note: Bay 1 of the 5-bay limestone curtainwall occupies `X = -19.34 → -16.32 m` on `F2–F4`, covered above.)*

#### `E09` — Southwest Outer West-Facing Facet (`X = -35.16 m, Y = -13.90 → -6.88 m`, `L = 7.01 m`; Sources: `S05`, `S12`, `S14`, `S15`, `S19`, `S21`)
- **Floor 1:** **100% solid red brick** across the full `7.01 m` length (`S05`, `S14`, `S15`, `S18`; the lobby glass return sits tucked east behind the SW brick corner pier under the canopy).
- **Floors 2, 3, and 4:** At `Y = -12.90 → -9.86 m` (`3.04 m` wide, `0.96 m` north of SW corner, `Seg 092–093`): **1 projecting 3-story pale-limestone curtainwall box** (`0.85 m` narrow south lite + `1.75 m` wide north lite per floor across `F2, F3, F4`, `S05`, `S14`, `S15`); north portion `Y = -9.86 → -6.88 m` (`2.98 m`) is solid red brick.

#### `E10` — Angled Martin Jischke Drive Facade (`(-35.20, -6.88) → (-30.45, +6.09) m`, `L = 13.81 m`, normal `159.9°` WNW; Sources: `S05`, `S14`, `S15`, `S18`, `S19`, `S21`)
Organized on **3 exact CAD bays** (`Seg 097, 101, 105`: three `3.048 m = 10'-0"` bays recessed `0.038 m`, separated by two `1.219 m = 4'-0"` brick piers, with `1.93 m` south corner pier & `0.30 m` north corner transition, `S21`):
- **Floor 1:** **3 recessed `3.05 m` storefront window bays** (`2` vision lites + `2` transoms per bay = `6` vision lites total, `0` doors, each bay capped by a flush pale limestone lintel, `S05`, `S15`, `S18`).
- **Floors 2, 3, and 4:** Directly above the 3 storefront bays: **3 pairs = 6 vertical punched windows per floor** (`18` punched windows total across `F2–F4`, `1.15 × 2.85 m` with `0.75 m` brick mullion inside each pair and `1.22 m` brick pier between pairs, `S05`, `S15`, `S19`).

#### `E11` — Northwest Solid Brick West Return (`X = -30.45 m, Y = +6.09 → +9.75 m`, `L = 3.66 m`; Sources: `S05`, `S15`, `S18`, `S19`)
- **Floors 1–4:** **100% solid red brick (`0` openings on any floor)** — directly verified in both WSW street photographs (`S05`, `S15` far left) and all 4 CAD floor plans (`S18`, `S19`).

#### `E12` — Northwest Entrance Vestibule (`X = -30.44 → -24.65 m, Y = +9.74 m`, `L = 5.79 m`; Sources: `S04`, `S09`–`S11`, `S18`, `S19`, `S21`)
- **1F NW Canopy:** Cantilevers `~2.2 m` north (`Y = +9.74 → +12.0 m`) across `X = -29.2 → -25.6 m` (`3.6 m` wide) at **`+4.70 m`** fascia top (`S04` LiDAR `+4.7 m`, `S18`, `S19` F2 roof line).
- **Floor 1 (`1H02 Northwest Entrance Vestibule`):** `1.22 m` west brick pier (`Seg 109`), then `3.05 m` limestone-framed entrance (`+0.305 m` jamb projections `notch 110/116`: `1.05 m` west sidelight `Seg 112` + `1.93 m` paired aluminum entrance doors `Seg 113`), then `0.91 m` east brick pier (`Seg 117`, `S18`, `S21`).
- **Floors 2, 3, and 4 (`OWL 230B / CELD 336H / SPAN PLAN`):** Directly above the `3.05 m` entrance (`X = -28.92 → -25.87 m`): **1 projecting 3-story pale-limestone curtainwall box** (`1.05 m` narrow west lite + `1.93 m` wide east lite per floor across `F2, F3, F4`, matching `E09` and `E03`, `S19`, `S21`).

#### `E13` — Northwest Pavilion West Return (`X = -24.65 m, Y = +9.73 → +14.15 m`, `L = 4.42 m`; Sources: `S09`, `S11`, `S18`, `S19`)
- **Floor 1 (`Room 129B`):** `Y = +9.73 → +12.6 m` (`2.9 m`) solid brick; `Y = +12.6 → +13.8 m`: **1 single ground-floor window** (`~1.2 m` wide, `S18`, `S19`).
- **Floors 2, 3, and 4 (`229B / 329B / 431D`):** `Y = +9.73 → +11.2 m` (`~1.5 m`) solid red brick; `Y = +11.2 → +14.15 m` (`~2.95 m`): **1-bay west return of the projecting pale-limestone NW curtainwall pavilion** (`1` wide vision pane + transom per floor on `F2, F3, F4`, mirroring the east return on `E15`, `S09`, `S19`).

#### `E14` — Northwest Pavilion North Face (`X = -24.65 → -6.06 m, Y = +14.14 m`, `L = 18.58 m`; Sources: `S09`–`S11`, `S18`, `S19`, `S21`)
- **Floor 1 (`129B / 129 / 129C`, red brick base below `+4.65 m`):** Framed by `~2.2 m` west and `~2.0 m` east brick corner piers, containing **3 recessed storefront window bays** (`X ≈ -20.2..-17.1`, `-15.9..-11.6`, `-10.4..-7.4 m`, matching GIS `0.038 m` notches `Seg 122, 126, 130`; `2–3` vertical lites per bay, `0` doors, `S09`, `S18`, `S21`).
- **Floors 2, 3, and 4 (`FSCL / HORIZONS / ORIENTATION PROGRAMS`):** Dramatic **4-bay projecting pale-limestone curtainwall box** (`X = -24.65 → -6.06 m`, spanning `+4.65` to `+19.58 m`, flush with roof parapet, `S09`, `S10`, `S19`):
  - **4 major vertical limestone bays** from West to East (`Bay W1`: `~3.2 m` wide, `2` lites; `Bay W2`: `~4.8 m` wide, `3` lites; `Bay E2`: `~4.8 m` wide, `3` lites; `Bay E1`: `~3.2 m` wide, `2` lites — `10` glass columns × `3` upper floors, subdivided by dark aluminum vertical mullions and horizontal limestone spandrel bands at `F2, F3, F4, Roof`, `S09`, `S10`, `S19`).

#### `E15` — Re-entrant East Return onto Krach Lawn (`X = -6.07 m, Y = +14.12 → +6.04 m`, `L = 8.08 m`; Sources: `S09`, `S10`, `S18`, `S19`)
- **Floor 1:** `Y = +14.12 → +7.4 m` (`6.7 m`) solid red brick (`S09`); `Y = +7.4 → +6.2 m` (at inner corner): **1 single hollow-metal exit door** from `1S01` central stair (`S18` yellow exit).
- **Floors 2, 3, and 4:**
  - Northern `~3.0 m` (`Y = +14.12 → +11.1 m`): **1-bay east return of the projecting pale-limestone NW curtainwall** (`1` wide vision pane + upper transom per floor across `F2, F3, F4`, `S09`, `S19`).
  - Middle `~1.8 m` (`Y = +11.1 → +9.3 m`): Solid red brick pier.
  - Southern office stack (`Y = +9.2 → +8.0 m`, `229D / 329D / 431F`): **1 vertical stack of single punched windows** (`1` window/floor across `F2, F3, F4` = `3` windows, clearly visible in `S09` and `S10`), followed by `2.0 m` solid brick to the `Y = +6.04 m` inner corner.

---

## 5. Signature Architectural Details, Profiles, and Depths

1. **Projecting Indiana Limestone Curtainwall Surrounds (`S05`, `S06`, `S09`, `S21`):** Smooth-dressed buff Indiana limestone piers (`0.26–0.30 m` wide × **`0.305 m` deep** proud of the recessed dark-aluminum mullion/glass plane) and `0.42 m` tall horizontal floor spandrels create crisp rectangular shadow-casting "egg-crate" frames on `E07`, `E08` Bay 1, `E09`, `E03`, `E12`, `E14`/`E13`/`E15`, and `E04` F4. Never flatten these into flush textures.
2. **Recessed Vertical Glass Reveal Slots (`0.584 m` wide, `S06`, `S21`):** Between adjacent limestone boxes on `E07` (and at brick-to-curtainwall transitions), the glass steps back `0.305 m` behind the limestone face, creating deep vertical shadow slots.
3. **Punched Masonry Window Trim (`S05`, `S12`, `S13`):** Brick reveals are `0.10–0.12 m` deep. Lintels are smooth pale limestone (`0.24 m` tall, flush with brick face, extending `~0.08 m` wider than the opening on each side); sills are `0.12 m` tall pale limestone projecting `0.05 m` with a drip edge.
4. **Parapet Coping (`S05`–`S09`):** Continuous smooth pale limestone coping (`~0.38 m` vertical fascia × `0.05 m` projection over brick) topping the `+19.58 m` main parapet and the `+15.22 m` 3-story SE brick projection.
5. **Entrance Canopies & Signage (`S06`, `S12`–`S14`):** `0.44 m` tall pale stone-toned metal fascia (`+4.32` to `+4.76 m`); SW canopy features open aluminum louver grille blades over the east entrance bays (`S14`) and individual brushed-silver dimensional block letters `KRACH LEADERSHIP CENTER` (`~0.24 m` tall) mounted on top/front of the fascia (`S13`).

---

## 6. Multi-View Material and Color Map (Uncalibrated Photographic sRGB Estimates)

| Material Zone | Sampled Photographic sRGB Across Views | True Material & Procedural Target Guidance |
| :--- | :--- | :--- |
| **Primary Red-Brown Campus Brick** | `S05` sunlit SW: `#754A3D` (`117,74,61`); `S09` sunlit E: `#51403C` (`81,64,60`), shaded N: `#4E4442`; `S12` diffuse 2025: `#946F59` (`148,111,89`); `S06` dusk: `#412C39` | Running-bond modular red-brown Wirecut/velour clay brick (`~203 × 57 mm` course scale) with subtle warm-brown/terracotta brick-to-brick tonal variation and recessed light buff-gray mortar joints (`roughness ~0.78–0.85`). Avoid uniform plastic orange-red. |
| **Indiana Limestone Trim, Coping & Curtainwall Frames** | `S12` diffuse fascia: `#CDC4B9` (`205,196,185`); `S05` warm sun: `#B09684`; `S09` sky-lit N: `#929FAB`; `S06` dusk: `#74809C` | Smooth-honed pale warm buff-ivory Indiana limestone (`albedo ~#CFC7BA` under neutral D65 daylight, fine panel joint lines every `~1.2–1.5 m`, `roughness ~0.60`). |
| **2-Tier Rooftop Penthouse Metal Panels** | `S09` sunlit E face: `#868A8D` (`134,138,141`), shaded N bulkhead: `#84878C` (`132,135,140`); `S07` bright sun appears near-ivory | Large-format flat-lock / composite architectural metal panels (`~1.2 × 2.4 m` grid) in pale warm light-gray / off-white (`albedo ~#CECFD0`, satin `roughness ~0.42`, low metallic `~0.15` painted Kynar finish, `S09`, `S10`). |
| **Curtainwall & Storefront Mullions / Doors** | Medium-dark anodized bronze-gray / pewter on upper windows (`#3E3E40`); clear-silver anodized aluminum on `1H03`/`1H04` entrance doors & canopy louver soffits (`#B8BDC2`, `S13`, `S14`) | Use dark charcoal/bronze-gray aluminum (`roughness ~0.35`, `metallic ~0.75`) for window/curtainwall mullions and brushed silver aluminum for entrance door stiles, pulls, plaza rails, and canopy louvers. |
| **Vision Glazing & Interior Stair Backing** | Cool sky-reflective low-E neutral blue-green tint in daylight (`S05`, `S09`); clear view to warm `3000–3500K` interior at dusk (`S06`) | Low-E architectural glass (`IOR 1.52`, low roughness `~0.04`, subtle neutral-cool tint, moderate transmission so the white terrazzo / frosted-glass switchback stair and floor slabs read faintly without blowing out). |
| **Base Plinth & Flat Roof Membrane** | Base plinth (`+0.00..+0.30 m`): dark charcoal granite/precast (`#2E3033`, `S12`, `S14`); Main 4F roof (`S01`): white TPO (`#DDDDE2`, `221,221,226`) | Dark charcoal masonry/granite water-table base (`Z=0.00..+0.28 m`); bright matte off-white TPO roof membrane (`roughness ~0.75`) with subtle drainage cricket seams. |

---

## 7. Evidence-Led Construction Brief for the Modeler

1. **Preserve Exact Footprint & Fix `Z_min` Ground Bug First:** Extrude from the exact `FID 902` CAD polygon (`S21`) in local metres (`placement_origin_xy_m = [-639.864181, 22.387328]` unchanged). **Eliminate all geometry below `Z = 0.000 m`** (current asset extends to `Z = -1.10 m`, breaking `sp_render.py`). Base plinth runs `Z = 0.000 → +0.265 m`.
2. **Correct Building Height & Massing Steps (`+19.58 m`, NOT `15.60 m`):** Build the main 4-story volume to **`+19.01 m` TPO deck / `+19.58 m` limestone coping** (`F1=+0.265, F2=+4.93, F3=+9.59, F4=+14.29 m`). Step `E04` (`X=+0.99..+31.35 m`) forward to `Y=-14.14 m` for **Floors 1–3 only** (`+15.22 m` brick coping), setting Floor 4 back `0.98 m` to `Y=-13.16 m` as the 7-bay limestone clerestory ribbon.
3. **Model the True 2-Tier NW Mechanical Penthouse:** Replace the guessed `9.2×4.8×1.92 m` box with the LiDAR/photo-verified pale-metal penthouse (`X=[-21.48, -6.07], Y=[-4.94, +14.12], Z=+19.01..+23.90 m`) plus its SE elevator/stair overrun (`X=[-7.13, -2.08], Y=[-4.95, +2.07], Z=+19.01..+25.10 m`).
4. **Relocate the Atrium Curtainwall & Switchback Stair to the Center (`E07`):** Move the 4-story open switchback stair out of the SW corner (where Round 7 erroneously put it!) back behind the **5-bay projecting limestone central curtainwall** (`X = -19.34 → +0.74 m`), and put the proper **1-bay 3-story limestone box window** on `E09` (`Y=-12.90..-9.86 m` above solid F1 brick) and the **19.5 m cantilevered SW canopy** (`+4.76 m`) wrapping `E08`!
5. **Build All Four Elevations (`E00`–`E15`):** Do not leave North (`E00, E14, E15`), East (`E01, E02, E03`), or WNW (`E10, E11, E12, E13`) blank! Implement every opening in §4.2, plus the SE (`+4.75 m`) and NW (`+4.70 m`) canopies and the `+2.65 m` North brick service enclosure.

---

## 8. Explicit Gap and Conflict Register

| ID | Feature / Face | Limitation / Source Conflict | Resolution & Modeling Impact |
| :--- | :--- | :--- | :--- |
| **G1** | **NW Entrance Pocket (`E12`, `E13` lower wall)** | No close street-level photo looking due South directly into the `5.79 m` NW entrance pocket (`1H02`) was found across Sasaki, Scholer, FRP, Purdue, or Wikimedia Commons. | **Low impact:** Plan geometry, `0.305 m` limestone jamb projections, `1.05 + 1.93 m` door/sidelight widths, upper `F2–F4` 2-lite box window, and `+4.70 m` canopy extent are **measured** in CAD GIS (`S21`), official floor plans (`S18`, `S19`), and 2018 LiDAR (`S04`), and upper massing shows in `S09`–`S11`, `S15`. |
| **G2** | **South & West Faces of Rooftop Penthouse** | Street-level views (`S05`, `S07`, `S15`) show only the upper rim of the south/west penthouse faces due to perspective foreshortening; ortho (`S01`) shows roof/east/south sliver without close louver detail. | **Minor impact:** Overall footprint and heights (`+23.90 m` / `+25.10 m`) are LiDAR-measured (`S04`); model clean pale architectural metal panel cladding matching visible North/East penthouse walls (`S09`, `S10`) without inventing unverified oversized louvers. |
| **G3** | **Exact Gross Floor Area & Completion Year** | Sources list `81,502` vs `85,000` sq ft and `2013` (FRP structural) vs `July/Sept 2014` (Sasaki/Purdue architectural completion). | **Zero geometric impact:** Footprint is controlled by `FID 902` (`1,503.22 m²` = `16,180 sq ft`, matching `S18`'s `16,185 sq ft`), and heights are controlled by `2018` 3DEP LiDAR (`S04`). |
| **G4** | **Partial Basement (`B = -17.4 ft`)** | Below-grade partial basement extent is not publicly mapped and has zero above-grade windows or lightwells. | **Excluded by rule (`AGENT_BRIEF.md` §1.5–1.6):** Must not be modeled below `Z = 0.000 m` so `sp_render.py` places `SP_Ground` at grade. |
