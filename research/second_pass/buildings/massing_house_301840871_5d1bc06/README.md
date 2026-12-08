# Kappa Kappa Gamma (`massing_house_301840871_5d1bc06`) — Second-Pass Exterior Research Dossier

**Queue rank:** 92 · **Stable ID:** `massing_house_301840871_5d1bc06` · **Owner:** Rossen · **Mode:** `exterior_only` (brief 1.6)  
**Asset path:** `modular/buildings/massing_house_301840871_5d1bc06.blend` · **Collection:** `Asset_massing_house_301840871_5d1bc06` · **Scene:** `Building_massing_house_301840871_5d1bc06`  
**Purdue GIS:** `SOKKG` (`Kappa Kappa Gamma`, cached `FID 782` / live `FID 685`, `325 Waldron St, West Lafayette, IN 47906`) · **OSM:** `way/301840871`  
**Updated:** 2026-12-08 · **Status:** Construction-ready exterior dossier with explicit north-wall ground-level gap (`[G1]`) and side/alley muntin notes (`[G2]–[G3]`).

Companion files: [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/massing_house_301840871_5d1bc06/second_pass/reference_index.json`](../../../../audit/massing_house_301840871_5d1bc06/second_pass/reference_index.json).

---

## 1. Identity, Construction Chronology, Current Condition & Site Boundaries

### 1.1 Identity & Four-Phase Architectural History
- **Building identity:** **Gamma Delta Chapter House of Kappa Kappa Gamma Sorority** (`chartered January 24, 1919`), located on the **west side of Waldron Street** between 3rd Street and 4th Street (`325 Waldron St`), opening eastward across a planted U-shaped entry courtyard toward Waldron Street.
- **Documented construction phases:**
  1. **1935–1936 Original Rostone Chapter House (`KEY-1937-P08`, `SANBORN-1951` Sheet 61):** Built on Lots 69–70 ("back of the ATO house," purchased 1928–1929) with consulting fraternity architect **Margaret W. Read** and constructed of **Rostone** (`1¼-inch` precast shale-limestone-alkali synthetic ashlar developed through the Purdue Research Foundation in Lafayette; labeled `"FRAT. HO. (1¼" CONC. STONE VEN'D)"` on `SANBORN-1951`). In 1951, the house was strictly a **rectangular N–S block** (`u = 1.40..12.84 m, v = 11.10..39.12 m`) with **zero** east-projecting wings.
  2. **Summer–Fall 1958 South Wing Addition (`KEY-1959-P07`, *The Key* Spring 1959 pp. 6–7):**Gamma Delta and neighbor Delta Gamma (`303 Waldron`) split Lot 68 to the south. Fraternity Architect **Frances Schmitz** and husband **Herbert Schmitz** designed the **South Wing (`u = 0.00..19.06 m, v = 0.00..11.23 m`)** in matching French Provincial / Georgian Rostone ashlar, slate mansard, and blue shutters, housing the basement blue-tile chapter room, 1st-floor 100-seat dining room with an **east-facing dining bay window**, 11 upper bedrooms, and a 15-car south parking lot.
  3. **1990–1991 North Wing Addition (`KP-SE-OBLIQUE`, `KEY-2014-P11`, KappaPedia History):** Expanded capacity to 90–95 residents by adding the **North Wing (`u = 12.84..24.08 m, v = 28.09..39.12 m`)** projecting `11.24 m` east toward Waldron Street, creating the symmetrical U-shaped courtyard (`"Golden Key Garden"`), the **1st-floor bowed/curved East bay window**, the **NW recessed F1 courtyard loggia (`v04–v05–v06`)**, and the **SW corner turret dormer**.
  4. **2009–2014 Exterior Renewals (`KappaPedia 2009/2012/2014`):** Complete mansard roof replacement in variegated green-teal and purple-grey architectural slate (`Summer 2009`), rebuilt limestone front entrance steps (`2012`), and central air-conditioning installation (`Summer 2014`).
- **Modeling target:** Present-day (`2014–2026`) active chapter condition (`FLICKR-2017`, `KP-2020-ELEV`, `KP-2021-ENTRY`, `ORTHO-2023`), which exhibits 100% continuity across all recent photos and orthophotos.

### 1.2 Site Boundaries & Neighbor Separation
- **East (`u > 24.9 m`, `X > -378.8 m`):** Landscaped front courtyard (`engraved red-brick Golden Key Garden paths + standalone limestone chapter monument sign at u ≈ 25.5, v ≈ 21.8 m`) sloping gently `~0.65 m` down to Waldron Street (`318 Waldron`, GIS `FID 797`, opposite to SE). Keep the standalone lawn monument sign outside the building-only mesh unless campus convention includes apron signs (it lies `+1.4 m` east of `FID 782` `u_max = 24.08 m`, so omitting it protects `no_footprint_regression`).
- **West (`u < 0.0 m`, `X < -403.8 m`):** Public N–S alley and angled rear parking stalls separating `325 Waldron` from **`Alpha Tau Omega` (`314/330 Russell St`, live GIS `FID 690`)** (`5.5 m` west across the alley).
- **South (`v < 0.0 m`, `Y < 43.7 m`):** Private asphalt surface parking lot (`~12.5 m` N–S width), separating `325 Waldron` from **`Delta Gamma` (`303 Waldron St`, live GIS `FID 687`)**.
- **North (`v > 39.12 m`, `Y > 82.9 m`):** Enclosed brick patio with wooden pergola (`u = 0.5..10.5, v = 39.1..45.5 m`, built `1973` per chapter history) bordering the **4th Street** south sidewalk (`Alpha Kappa Lambda` at `417 Waldron`, `FID 688`, across 4th St to the north).

---

## 2. Coordinate Frame, Footprint Audit & 2018 QL2 LiDAR Constraints

### 2.1 Campus World Frame & Building-Aligned `(u, v, z)` Construction Frame
- **Asset coordinate contract:** Direct campus-coordinate library (`placement_origin_xy_m: null`); place `AssetRoot` at **identity `(0, 0, 0)`** inside `Asset_massing_house_301840871_5d1bc06` (`D10`) and parent `House_301840871` (and any sub-objects) under `AssetRoot` with vertices in **Campus World Metres** (`+X` east, `+Y` north, `+Z` up; origin `40.4274° N, -86.9137° E`).
- **Building-aligned orthogonal frame `(u, v, z)`** (fitted to `FID 782` `28.024 m` spine `v00→v01`, rotated `+0.1111°` CCW from Campus East/North; all 12 GIS edges are orthogonal within `0.02°`):
  - **Origin `(u = 0, v = 0)`:** `FID 782` vertex `v10` (SW outer corner) = **`(X₀, Y₀) = (-403.7707, 43.7159) m`**.
  - **Unit axes:** `û = (0.999998, 0.001940)` (`+u` east toward Waldron St); `v̂ = (-0.001940, 0.999998)` (`+v` north toward 4th St).
  - **Exact transform:** `X = -403.7707 + 0.999998·u - 0.001940·v`, `Y = 43.7159 + 0.001940·u + 0.999998·v`.
  - **Vertical datum `z = 0.00 m`:** Set at **`Z_ref = 190.50 m NAVD88`** (`LIDAR-2018-QL2` immediate perimeter median: West alley `190.46 m`, South parking `190.48 m`, Courtyard lawn `190.43 m`, North patio `190.55 m`). **Critical `sp_render.py` rule (`D1`):** Never place any basement slab or foundation vertex below `z = 0.00 m`.

### 2.2 Exact 12-Vertex `FID 782` / `FID 685` Ring & Multi-Source Footprint Reconciliation
- Live Purdue GIS `FID 685` matches cached `FID 782` (`12` vertices, world XY `[-403.7896..-379.7492] × [43.7159..82.8869] m`) to **`0.00000000 m`** and locks onto `EPSG:3857` 3-inch orthophotos (`ORTHO-2013`, `ORTHO-2023`) and `LIDAR-2018-QL2` within **`±0.10–0.15 m`** (`evidence_ortho_ruler_and_fid782.jpg`). (`OSM way/301840871` and `IGIO LiDAR 409948` are coarser 8-vertex roof envelopes omitting the `v04–v05–v06` and `v10–v11–v00` wall steps.)
- **Exact `(u, v)` wall coordinates of `FID 782`:**
  `v10 (0.000, 0.000)` → `v11 (0.003, 11.101)` → `v00 (1.395, 11.099)` → `v01 (1.395, 39.122)` → `v02 (24.075, 39.124)` → `v03 (24.076, 28.087)` → `v04 (14.986, 28.089)` → `v05 (14.983, 31.310)` → `v06 (12.838, 31.312)` → `v07 (12.838, 11.232)` → `v08 (19.055, 11.230)` → `v09 (19.055, 0.001)`.
- **Physical meaning of the two non-trivial steps (`proven in KP-2021-ENTRY & ORTHO-2013`):**
  1. **`v04–v05–v06` (`u = 12.84..14.99, v = 28.09..31.31 m`):** At **F1 (`z = 0..3.45 m`)**, `FID 782` traces the recessed back/side walls of the **open covered NW courtyard loggia**, while a square limestone corner pier stands at `(u = 14.99, v = 28.09)` supporting the North Wing's SW corner turret above!
  2. **`v10–v11–v00` (`u = 0.00..1.40, v = 0.00..11.10 m`):** Western stepped service/stair projection of the 1958 South Wing (`2-story outer strip u = 0.00..1.40 m at z ≈ 6.80 m` backing into a **`3-story flat-roofed parapet block u = 1.40..3.60 m at z = 9.26 m`**).
  3. **Two East 1st-floor projecting bay windows (`u = 24.08→24.93 m` on North Wing; `u = 19.06→19.81 m` on South Wing):** `FID 782` traces the main 2-story walls (`u = 24.08` & `19.06 m`). Note that `u = 19.81 m` stays strictly inside overall `X_max = -379.36 m`, while the North Wing curved bay (`u = 24.93 m`, `X ≈ -378.90 m`) extends `~0.46 m` east of the first-pass `X_max = -379.36 m` (`well within the ±1.0 m minor bay/trim footprint tolerance`).

### 2.3 Measured Massing & Roof Table (`LIDAR-2018-QL2` `in2018_29951885_12`, `26,441` pts, `Z_ref = 190.50 m NAVD88`, `±0.08 m`)

| Mass ID & Name | Wall `(u, v)` Plan Span (m) | Cornice / Eave `z` (m) | Upper Deck / Parapet `z` (m) | Measured Roof Geometry, Slopes & Intersections |
| :--- | :--- | :---: | :---: | :--- |
| **Mass A: Central N–S Spine** (`1936`) | `u = 1.40..12.84` (`11.44 m` wide), `v = 11.10..39.12` | Gutter `6.65` · Break **`6.75`** | Flat deck **`11.07`** (`u = 5.55..8.85`, `3.30 m` wide) | True **`46.5°` (`12.6:12`)** slate mansard (`4.32 m` rise over `4.12 m` run); merges seamlessly in L/T valleys into North & South Wing `11.07 m` flat decks. |
| **Mass B1: North Wing Main** (`1991`) | `u = 12.84..24.08`, `v = 28.09..39.12` (`11.04 m` N–S) | Gutter `6.65` · Break **`6.75`** | Flat deck **`11.05–11.07`** (`v = 32.2..35.0`, `u ≤ 19.9`) | `46.5°` hipped mansard on North (`v = 39.12`), East (`u = 24.08`), and eastern South (`v = 28.09, u = 17.5..24.08`) faces. |
| **Mass B2: North Wing SW Corner Turret & Loggia Link** | `u = 12.84..17.50`, `v = 28.09..31.31` | Break **`6.75`** (`loggia ceiling 3.45`) | Sub-deck / turret hip **`9.85`** | Stepped lower mansard/hipped turret (`~1.2 m` below `11.07 m` deck, proven in `LIDAR-2018-QL2` & `KP-SE-OBLIQUE`) framing a chamfered/square corner dormer at `(u = 15.0..17.0, v = 28.1..30.0)`. |
| **Mass C: South Wing Main** (`1958`) | `u = 3.60..19.06`, `v = 0.00..11.23` (`11.23 m` N–S) | Gutter `6.65` · Break **`6.75`** | Flat deck **`11.07`** (`v = 4.10..7.15`, `u = 5.55..14.90`) | `46.5°` hipped mansard on South (`v = 0.00`), East (`u = 19.06`), and North return (`v = 11.23`), continuous at `11.07 m` with Mass A. |
| **Mass D: SW Stepped Flat-Roof Service/Stair Wing** | Inner `u = 1.40..3.60, v = 0.00..11.10`; Outer `u = 0.00..1.40, v = 0.00..11.10` | Outer step **`6.80`** | Inner flat parapet **`9.26`** (`coping ~9.35`) | **No mansard roof!** Proven in `ORTHO-2013/2023` & `LIDAR-2018-QL2`: 3-story flat-roofed Rostone parapet block (`z = 9.26 m`) dying into the west hip of Mass C, with a 2-story `1.40 m` western step (`z = 6.80 m`) to `u = 0.00 m`. |
| **Chimneys & Deck Curbs** | South Chimney: `u = 6.2..8.3, v = 10.2..11.0`<br>North Chimney: `u = 5.4..8.4, v = 35.2..36.0` | Deck `11.07` | South **`11.95`**<br>North **`12.07`** | Two rectangular pale Rostone/limestone stacks on the Mass A flat deck, each with dark slate/metal cap and **2 dark square flue pots** (`FLICKR-2017`, `ORTHO-2013`), plus 2 small white round mushroom vents (`v = 17.6, 24.6 m, z ≈ 11.55 m`) & 1 low curb (`v = 20.8 m`). |

---

## 3. Walk-Around Viewpoint Summary

Twelve distinct camera and off-nadir aerial stations (`FLICKR-2017`, `KP-SE-OBLIQUE`, `KP-2020-ELEV`, `KP-2020-WALL`, `KP-2021-ENTRY`, `KP-2021-ASHLAR`, `KEY-2014-P11`, `KEY-1959-P07`, `ORTHO-2013`, `ORTHO-2023`, `ORTHO-2018`, `ORTHO-2005`) are documented with campus XYZ positions, compass headings, focal lengths, and occlusion limits in [`viewpoint_log.json`](viewpoint_log.json). Together they cover eye-level frontal, opposing SE/NE courtyard obliques, `3.6 m` elevated perspective, `3–5 m` close-ups of masonry/portal/loggia, historic winter leaf-off view of the 1958 South Wing, and four opposing 3-inch/6-inch off-nadir leaf-off aerials exposing the West alley and South parking-lot walls.

---

## 4. Per-Face, Per-Wing & Per-Floor Opening Schedules

**Standard Window Types & Vertical Modular Coursing (`[M]` = GIS/LiDAR `±0.10 m`, `[P]` = photogrammetric from `305 mm` Rostone courses `±0.08 m`, `[E]` = bay-aligned estimate):**
- **Rostone Ashlar Grid:** Continuous running-bond synthetic stone courses (`0.305 m` = `12 in` tall × `0.61–0.81 m` long) from plinth (`z = 0.00..0.35 m`) to classical dentil cornice (`z = 6.45..6.65 m`) & verdigris copper gutter (`z = 6.65..6.75 m`). **Zero mid-wall belt courses** (`D4`).
- **`W-F1` (1st-Floor Paired Twin Casement/Sash):** Overall masonry opening **`1.38 m` wide × `2.10 m` tall** (`z = 0.90 → 3.00 m`, `7` ashlar courses `[P]`), recessed `~0.12 m` with `0.10 m` projecting limestone sill (`z = 0.80..0.90 m`); **two vertical sashes separated by a `0.09 m` cream center mullion**, each sash **`1 wide × 4 high` (`2 × 4` = 8 rectangular panes total)**; flanked by `0.34 m`-wide **2-tier slate-blue louvered shutters** (`z = 0.90..3.00 m`).
- **`W-F2` (2nd-Floor Paired Twin Casement/Sash):** Overall masonry opening **`1.38 m` wide × `1.65 m` tall** (`z = 4.20 → 5.85 m`, `5.5` courses `[P]`), limestone sill (`z = 4.10..4.20 m`); **two vertical sashes**, each **`1 wide × 3 high` (`2 × 3` = 6 panes total)**; flanked by `0.34 m`-wide 2-tier slate-blue louvered shutters.
- **`DORM-ARCH` (Segmental-Arched Mansard Dormer):** Cream wood/stone cheek & pilaster casing **`1.42 m` outer width** (`projecting horizontally from mansard slope at z = 7.35 m` to curved segmental-arched metal/slate cornice cap at **`z = 9.20 m` `[M]`**), housing a single vertical multi-light (`1×3` or `2×3`) cream sash (`0.78 × 1.35 m`, `z = 7.50..8.85 m`).

### 4.1 East Courtyard & Waldron Street Elevations

| Elevation & Wall Plane | Level (`z` sill → head, m) | Count & `(u` or `v)` Center Coordinates (m) | Exact Opening Type, Symmetry & Supporting Sources |
| :--- | :--- | :--- | :--- |
| **Central Spine — East Courtyard Wall** (`u = 12.84 m`, `v = 11.23 → 31.31 m`) | **F3 Mansard**<br>**F2** (`4.20 → 5.85`)<br>**F1** (`0.90 → 3.00`; Portal `0.45 → 3.85`) | **5 `DORM-ARCH`** at `v = 15.60, 19.30, 23.00, 26.70, 30.40` `[M]`<br>**5 `W-F2`** (`2×3` + shutters) at `v = 15.60, 19.30, 23.00, 26.70, 30.40`<br>**4 `W-F1`** (`2×4` + shutters) at `v = 15.60, 19.30, 26.70, 30.40` + **Main Portal** at `v = 23.00` | Strict **`3.70 m` bay module** proven across `FLICKR-2017`, `KP-2020-WALL`, `KP-2021-ENTRY`, `ORTHO-2013`. Two verdigris copper collector-head downspouts at `v = 21.15` & `24.85 m`. |
| **NW Courtyard Loggia Back Wall** (`v = 31.31 m`, `u = 12.84 → 14.99 m`, facing South) | **F2** (`4.20 → 5.85`)<br>**F1 Open Porch** (`0.00 → 3.45`) | **1 single sash** (`0.72 × 1.65 m`) at `u = 14.15` (`left shutter only`)<br>**1 glazed entry door** at `u = 14.10` (`z = 0.45 → 2.65`) | Proven in `KP-2021-ENTRY`: open F1 porch (`square stone pier at u = 14.99, v = 28.09`, 3 steps, iron pipe handrail); enclosed F2 wall above. |
| **North Wing — West Courtyard Return** (`u = 14.99 m`, `v = 28.09 → 31.31 m`, facing West) | **F3 Corner Turret**<br>**F2** (`4.20 → 5.85`)<br>**F1** (`0.90 → 3.00`) | **1 Turret Dormer** (`u = 15.0..17.0, v = 28.1..30.0`, `z_top = 9.85` `[M]`)<br>**1 single/narrow shuttered window** at `v = 29.55`<br>**1 single/narrow shuttered window** at `v = 29.55` | Proven in `FLICKR-2017` (right edge), `KP-2021-ENTRY`, and `KP-SE-OBLIQUE`: hipped slate turret dormer with dark double casement facing west over courtyard. |
| **North Wing — South Courtyard Wall** (`v = 28.09 m`, `u = 14.99 → 24.08 m`, facing South) | **F3 Mansard**<br>**F2** (`4.20 → 5.85`)<br>**F1** (`0.90 → 3.00`) | **1 `DORM-ARCH`** at `u = 20.60` `[M]`<br>**1 blind shutter** (`u = 15.85`) + **1 `W-F2`** (`u = 20.60`)<br>**1 blind shutter** (`u = 15.85`) + **1 `W-F1`** (`u = 20.60`) | Proven in `KP-SE-OBLIQUE` & sunlit `ORTHO-2023`: single blue shutter panel near SW corner (`u = 15.85`), copper downspout at `u = 17.60`, and full paired shuttered bay + dormer at `u = 20.60 m`. |
| **North Wing — East Street Facade** (`u = 24.08 m`, `v = 28.09 → 39.12 m`, facing East) | **F3 Mansard**<br>**F2** (`4.20 → 5.85`)<br>**F1 Bay Window** (`0.65 → 3.35`) | **2 `DORM-ARCH`** at `v = 31.40, 35.60` `[M]`<br>**3 shuttered bays** at `v = 29.80, 33.50, 37.20` `[P]`<br>**1 Bowed Bay Window** centered `v = 33.50` (`v = 31.30..35.70`, `u → 24.93`) | Proven in `KP-SE-OBLIQUE` & `ORTHO-2013/2018`: F1 has **only** the `4.40 m`-wide curved/bowed **5-light mullioned Rostone bay window** (`+0.85 m` projection, stone cornice + copper cap) flanked by blank ashlar piers; F2 has 3 shuttered bays. |
| **South Wing — North Courtyard Return** (`v = 11.23 m`, `u = 12.84 → 19.06 m`, facing North) | **F3 Mansard**<br>**F2** (`4.20 → 5.85`)<br>**F1** (`0.90 → 3.00`) | **1 `DORM-ARCH`** at `u = 16.00` `[M]`<br>**1 `W-F2`** (`2×3` + shutters) at `u = 16.00`<br>**1 `W-F1`** (`2×4` + shutters) at `u = 16.00` | Proven in `FLICKR-2017` (left edge), `KP-2020-ELEV`, `KEY-1959-P07`, and `ORTHO-2013`. |
| **South Wing — East Street Facade** (`u = 19.06 m`, `v = 0.00 → 11.23 m`, facing East) | **F3 Mansard**<br>**F2** (`4.20 → 5.85`)<br>**F1** (`Bay 0.65 → 3.35`; `W-F1 0.90 → 3.00`) | **2 `DORM-ARCH`** at `v = 3.40, 7.80` `[M]`<br>**2 `W-F2`** (`2×3` + shutters) at `v = 3.40, 7.80`<br>**1 Dining Bay Window** (`v = 2.00..5.20`, `u → 19.81`) + **1 `W-F1`** at `v = 7.80` | Proven in unobscured winter `KEY-1959-P07` + `KP-2020-ELEV` + `ORTHO-2005/2013`: F1 left bay is the `3.20 m`-wide projecting multi-light dining bay window; F1 right bay is a standard shuttered `W-F1`. |

### 4.2 South Parking-Lot, West Alley & North Patio Elevations

- **South Parking-Lot Elevation (`v = 0.00 m`, `u = 0.00 → 19.06 m`, `ORTHO-2023` `zoom_south_wall_2023_1m_grid.jpg`):**
  - **F3 Long Continuous Shed Dormer (`u = 3.80..14.80 m`, `11.00 m` wide `[M]`):** White/cream fascia & cheeks rising from `v = 0.60 m` (`z_head = 9.28 m`) to mansard slope (`z = 9.95 m`), pierced by **4 paired windows** centered at **`u = 5.20, 8.00, 10.80, and 13.50 m` `[M]`**.
  - **F2 & F1 Main Rostone Wall (`u = 4.50..19.06 m`):** **3 shuttered paired window bays** per floor centered at **`u = 8.20, 12.90, and 16.60 m` `[M]`** (`W-F2` on F2, `W-F1` on F1 `[E]`).
  - **SW Stepped Service Zone (`u = 0.00..4.50 m`):** Service entrance / low canopy lintel (`z ≈ 2.6 m`) and 2 small functional windows (`u ≈ 2.2 m` on F2/F3 of the `z = 9.26 m` flat-roofed stair/service block `[E]`).
- **West Alley Elevation (`u = 1.40 m` main spine `v = 11.10 → 39.12 m` + `u = 0.00 m` SW step `v = 0.00 → 11.10 m`, `ORTHO-2013` `zoom_west_wall_2013_1m_grid.jpg`):**
  - **F3 Mansard (`v = 11.10..39.12 m`):** **5 `DORM-ARCH` dormers** centered at **`v = 15.60, 19.30, 23.00, 26.70, and 30.40 m` `[M]`** (exact E–W mirror of the 5 courtyard dormers!).
  - **F2 & F1 Main West Spine (`u = 1.40 m, v = 11.10..39.12 m`):** `ORTHO-2013` exposes **7 aligned window columns** along the `28.02 m` wall centered at **`v = 15.60, 19.30, 23.00, 26.70, 30.40, 33.80, and 37.00 m` `[M]`** (`5` columns under the 5 West dormers + `2` northern columns flanking the North Chimney/fire stair; model paired sash units `[E]`, with rear delivery/fire door in F1 at `v = 37.00 m` per `KEY-1959-P07` *"new entrance and fire stairs on the north end"*).
  - **SW Flat-Roofed Block West Wall (`u = 0.00 m` outer `z = 6.80 m` & `u = 1.40 m` inner `z = 9.26 m`, `v = 0.00..11.10 m`):** Solid utility/kitchen/stair masonry with `2` small service windows at `v ≈ 3.5, 7.8 m` (`[E]`).
- **North Elevation (`v = 39.12 m`, `u = 1.40 → 24.08 m`, `ORTHO-2013` `zoom_north_wing_2013_2023_1m_grid.jpg` + Gap `[G1]`):**
  - **F3 Mansard:** **1 long continuous North shed dormer (`u = 8.00..19.20 m`, `11.20 m` wide `[M]`, `4` paired windows at `u = 9.4, 12.2, 15.0, 17.8 m`)** + **1 `DORM-ARCH` dormer** near the NE corner at **`u = 22.00 m` `[M]`**.
  - **F2 & F1 Wall (`Gap [G1]`):** Shaded across all leaf-off orthophotos and unphotographed from the enclosed patio; model clean `305 mm` Rostone ashlar with **4 bay-aligned `W-F2` / `W-F1` openings** (`u = 9.8, 14.0, 18.0, 22.0 m`, aligned under the North dormers) plus the documented 1958 north fire-stair exit door at `u ≈ 4.5 m`, explicitly labelled `[E]`.

---

## 5. Signature Architectural Details, Profiles & Depths

1. **French Provincial Main Entrance Portal (`u = 12.84 m, v = 23.00 m`, `KP-2021-ENTRY`, `FLICKR-2017`):**
   - **Limestone Stoop & Scroll Railings:** `3.20 m` wide (`v = 21.40..24.60 m`), projecting `+1.35 m` east (`u = 12.84..14.19 m`), rising `0.45 m` in `3` dressed buff limestone treads, flanked by black/charcoal wrought-iron railings (`z = 0.45..1.35 m`) with decorative S-scroll frieze bands.
   - **Carved Blue-Grey Pilaster Frame & Oak Door:** `1.70 m` outer width (`z = 0.45..3.25 m`); two `0.24 m`-wide carved slate-blue-grey pilasters with sunken foliate panels framing a **warm stained 6-panel single/wide oak door** (`1.06 × 2.15 m`, brass lockset on right) beneath a **4-light rectangular glazed transom** (`z = 2.70..3.12 m`).
   - **Segmental-Arched Tympanum, Lantern & Greek `Κ Κ Γ`:** Above the flat carved lintel (`z = 3.25 m`), a shallow (`0.08 m` recessed) **segmental-arched Rostone tympanum** (`crown z = 3.82 m`) carries a centered black/bronze **hexagonal bracketed carriage lantern** (`z = 3.20..3.72 m`). Directly above the arch on the smooth Rostone spandrel (`z = 3.92..4.14 m`) sit three raised metallic blue-grey serif Greek letters **`Κ Κ Γ`** (`0.20 m` tall, true Greek Gamma `Γ` with horizontal top bar on right — **never** backwards `"GKK"` or Latin `G`!).
2. **East-Facing 1st-Floor Rostone Bay Windows (`North Wing u = 24.08→24.93 m`; `South Wing u = 19.06→19.81 m`):**
   - **North Wing Bowed Bay (`v = 31.30..35.70 m`):** Gentle segmental/5-facet arc projecting `+0.85 m`, solid Rostone ashlar apron (`z = 0.00..0.75 m`), **5 tall mullioned `1×4` casement lights** (`z = 0.75..2.95 m`), `0.28 m` molded stone entablature/cornice (`z = 2.95..3.23 m`), and low curved patinated copper roof (`z = 3.23..3.48 m`).
   - **South Wing Dining Bay (`v = 2.00..5.20 m`):** Shallow canted/rectangular 5-light stone bay projecting `+0.75 m` with matching apron, tall mullioned lights, molded cornice, and copper cap (`KEY-1959-P07`, `KP-2020-ELEV`).
3. **Classical Dentil Cornice & Verdigris Copper Rainwater Goods (`z = 6.45 → 6.75 m`):**
   - Projecting cream bed-mould + continuous row of `~0.08 m` wide × `0.10 m` high **dentil blocks** (`~0.14 m` pitch) + corona (`projecting +0.22 m` from wall) + verdigris green-teal copper eaves gutter (`z = 6.65..6.75 m`) feeding vertical `0.09 m` copper leaders with flared trapezoidal collector heads.

---

## 6. Multi-View Calibrated Material & Color Map

Uncalibrated photographic/nadir sRGB observations (`evidence_material_swatches_calibrated.jpg`); convert sRGB → linear in Blender Principled BSDF and verify under `sp_render.py` Cycles neutral daylight.

| Material | Texture & Joint Scale | Sunlit sRGB | Overcast / Shade / Nadir sRGB | Procedural Shader Guidance |
| :--- | :--- | :---: | :---: | :--- |
| **Rostone Synthetic Stone Ashlar** | Smooth machine-pressed composite stone blocks in **`0.305 m` (`12-in`) courses** × `0.68 m` running bond, `3 mm` flush mortar joints (`KP-2021-ASHLAR`). | `(204, 199, 163)` (`FLICKR-2017`); `(187, 183, 176)` (`KP-2020-WALL`) | Overcast `(247, 238, 234)` (`KP-2021-ENTRY`); shade `(121, 117, 93)` | Warm pale cream-buff stone (`sRGB ~216, 210, 192`, `roughness ~0.78`), subtle block-to-block `±4%` tonal variation and crisp `3 mm` recessed ashlar groove bump. |
| **Multicolored Architectural Slate** (mansard slopes) | Coursed rectangular slate tiles (`~0.25 m` exposure), random mix of weathered sea-green, blue-grey, and plum-slate (`FLICKR-2017`). | Green-teal `(129, 141, 126)` · Purple-slate `(108, 121, 115)` | Shadowed/steep tiles `(64, 76, 78)` | Procedural brick/tile grid mixing **muted blue-green slate (`sRGB ~96, 114, 108`)**, **weathered plum-grey (`sRGB ~92, 94, 100`)**, and **dark charcoal-slate (`sRGB ~68, 76, 80`)**, `roughness ~0.72`. |
| **Flat Upper Deck Membrane** | Smooth dark EPDM/modified-bitumen deck inside `z = 11.07 m` curb. | — | Nadir `(103, 106, 100)` (`ORTHO-2013`) | Dark weathered charcoal-olive membrane (`sRGB ~78, 80, 76`, `roughness ~0.85`). |
| **Slate-Blue Louvered Shutters & Portal Pilasters** | Painted wood 2-tier louvered shutters (`M5/M6`); slightly paler dusty blue-grey on carved portal pilasters (`M7`). | `(93, 118, 140)` (`M5`) | Overcast `(137, 150, 165)` (`M6`); pilasters `(191, 193, 200)` | Classic Kappa slate/French blue (`sRGB ~98, 122, 148`, `roughness ~0.52`) for shutters; dusty pale French blue-grey (`sRGB ~156, 166, 180`) for carved portal frame & `Κ Κ Γ` letters. |
| **Cream Sash, Dormer Cheeks & Dentil Cornice** | Painted wood window frames, mullions, dormer casings, and dentil cornice. | `(222, 224, 209)` (`M9`) | Overcast `(228, 224, 216)` | Warm architectural cream-ivory (`sRGB ~226, 223, 210`, `roughness ~0.48`). |
| **Verdigris Patinated Copper** | Box gutters, collector heads, downspouts, and bay-window caps. | `(76, 105, 92)` (`M13`) | Overcast `(112, 138, 126)` | Patinated teal-sage copper (`sRGB ~84, 116, 102`, `metallic ~0.35`, `roughness ~0.58`). |
| **Stained Oak Portal Door** | 6-panel hardwood front door (`KP-2021-ENTRY`). | — | `(144, 83, 55)` (`M8`) | Warm medium-chestnut oak (`sRGB ~138, 78, 48`, `roughness ~0.42`). |
| **Buff Indiana Limestone** | Stoop steps, sills, plinths, and chimney caps. | `(160, 138, 102)` (warm sun) | Overcast `(198, 192, 180)` | Pale buff limestone (`sRGB ~196, 188, 172`, `roughness ~0.74`). |
| **Glazing & Pale Venetian Blinds** | Clear glass (`IOR 1.50, roughness 0.05`) over horizontal white/cream blinds (`KP-2021-ENTRY`, `KP-2020-WALL`). | — | — | Back every window `0.15 m` behind glass with subtle slatted cream-grey blind/curtain planes + interior floor slabs (`z = 0.25, 3.55, 6.75 m`) so **no black voids or slab-across-window defects** appear (`brief 1.6`). |

---

## 7. Interior Evidence Note (`exterior_only` Mode) & Construction Brief

### 7.1 Interior Status & Public Evidence Inventory (Not Modelled — Brief 1.6)
- **Current first-pass asset interior (`audit/kappa_kappa_gamma_fid782/interior_cutaway.png`):** **`partial` / schematic with severe exterior clipping defects** (`1` joined mesh containing schematic partitions, 4 dining tables/16 chairs, 6 upstairs beds/wardrobes, AND an out-of-bounds `z = -2.80 m` basement slab + 16 courtyard benches + a protruding partition wall `D1, D2`).
- **Public interior evidence available for future passes:**
  1. *The Key* Vol. 54 No. 1 (Feb 1937, p. 8, `KEY-1937-P08`): Describes basement chapter & game rooms, 1st-floor paneled central hall, rear stair, living room, music room, dining room, kitchen, housemother suite, 2nd-floor studies, and 3rd-floor mansard dormitories.
  2. *The Key* Vol. 76 No. 2 (Spring 1959, pp. 6–7, `KEY-1959-P07`): Includes **3 black-and-white interior photographs** (*The new lounge, formerly the dining room*, *A typical bedroom in the new addition*, and *The new dining room*) plus descriptions of the green-slate front hall (`with KKG marble floor motif` per `KEY-2014-P11`), 100-seat dining room with east bay window, and basement blue-tile chapter room.
  3. KappaPedia `Gamma_Delta` (`Gamma_Delta_2020_1..20`): Informal 2020 snapshots inside study/bedroom corners; no measured floor-plan drawing is publicly posted (`Purdue GIS` `G:\GIS\web_pages\html_pages\SOKKG.html` is a non-public internal path).

### 7.2 Evidence-Led Construction Brief for the Modeler
1. **Fix `D1` & `D2` immediately (`brief 1.5/1.6`):** Remove the `z = -2.80 m` basement slab, exterior courtyard benches, concave fan triangles, protruding `x = -1.8` partition, and floating SE pipe so **`min(Z) >= 0.00 m`**, while keeping valid above-grade interior partitions/furniture strictly inside the closed wing footprints and parenting everything under `AssetRoot` at `(0,0,0)` (`D10`).
2. **Build the exact 4-part roof & massing system (`Section 2.3`, `D3`):** `305 mm`-coursed Rostone walls on the 12-vertex `FID 782` perimeter up to dentil cornice/gutter (`z = 6.45..6.75 m`); `46.5°` multicolored slate mansard rising to the `z = 11.07 m` flat membrane deck (`Masses A, B1, C`); `z = 9.85 m` stepped SW turret mansard (`Mass B2`); **`z = 9.26 m` flat-roofed 3-story SW parapet block (`Mass D`, `u = 1.40..3.60, v = 0..11.10` + `z = 6.80 m` outer west step `u = 0..1.40`)**; and **both 2-flue stone chimneys (`11.95 m` & `12.07 m`)**.
3. **Build all signature openings & details (`Section 4 & 5`, `D4–D8`):** All **17 `DORM-ARCH` dormers + 2 long `11 m` shed dormers (`South & North`) + 1 SW corner turret dormer**; exact `W-F1` (`2×4`) and `W-F2` (`2×3`) shuttered paired windows; **both East F1 stone bay windows**; the **open F1 NW recessed loggia (`v04–v05–v06`)**; and the **carved French Provincial Main Portal** with correctly oriented Greek **`Κ Κ Γ`**, lantern, 3 limestone steps, scroll railings, and verdigris copper collector-head downspouts.

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources Checked | Modeling Consequence & Required Handling |
| :--- | :--- | :--- | :--- | :--- |
| **`G1`** | **North Elevation (`v = 39.12 m`, `u = 1.40..24.08 m`) — F1 & F2 wall openings** | Faces an enclosed private walled patio (`pergola + dense trees`) along 4th Street; no public ground photo looks south into the walled patio, and north self-shadow + branches obscure the vertical wall below the eave in all leaf-off orthophotos (`ORTHO-2005/2013/2018/2023`). | `Flickr`, `Wikimedia Commons`, `KappaPedia` (54 files), `Purdue Panhellenic`, *The Key* (`1937/1959/2014`), `IGIO 2005–2023` orthos, `Esri World Imagery`. | The **`11.20 m` North continuous shed dormer (`u = 8.0..19.2 m`)** and **NE arched dormer (`u = 22.0 m`)** are **measured**; model F1/F2 wall windows by vertical bay alignment beneath those dormers + the documented 1958 north fire-stair door (`KEY-1959-P07`) and label `[E]`. |
| **`G2`** | **West Alley (`u = 1.40 m`) & South Parking (`v = 0.00 m`) fine muntin counts** | Exposed in `3-inch` leaf-off aerial obliques (`ORTHO-2013` for West, `ORTHO-2023` for South), which clearly resolve bay positions/counts (`7` West columns, `3` South shuttered bays + `4` shed-dormer bays) and shutter presence, but `0.076 m/px` resolution cannot resolve `25 mm` muntin bars. | `ORTHO-2013`, `ORTHO-2023`, `SANBORN-1951`, `KEY-1959-P07`, `Wikimedia` (`ATO 58m west` — faces Russell St away from alley). | Bay centers, widths, and dormers are **measured (`±0.20 m`)**; apply the building-wide `W-F1` (`2×4`) and `W-F2` (`2×3`) paired muntin standard (`[E]`). |
| **`G3`** | **SW Stepped Service Block (`u = 0.00..3.60, v = 0.00..11.10 m`) lower doorway/window detail** | Narrow `5.5 m` West alley shadow and steep aerial angle limit fine F1 utility-door detail under the measured `z = 9.26 m` / `6.80 m` flat roofs. | `ORTHO-2013`, `ORTHO-2023`, `LIDAR-2018-QL2`. | Roof/parapet heights (`9.26 m` & `6.80 m`) and plan steps (`v10–v11–v00`) are **measured**; model clean Rostone service bays/door (`[E]`). |
