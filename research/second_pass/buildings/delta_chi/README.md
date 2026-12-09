# Delta Chi (`delta_chi`) — Second-Pass Exterior Research Dossier

- **Building Name:** Delta Chi Fraternity House (Purdue Chapter; originally built as Alpha Delta Pi Sorority House, Gamma Epsilon Chapter)
- **Street Address:** 501 N. Russell Street, West Lafayette, IN 47906
- **Stable ID / Queue Rank / Owner / Mode:** `delta_chi` | Rank `118` | `Rossen` | **`exterior_only`** (`AGENT_BRIEF.md` §1.6)
- **Asset & Collection:** `modular/buildings/delta_chi.blend` -> Collection `Asset_delta_chi`, root empty `AssetRoot` at `(0, 0, 0)`
- **Manifest Origin (`placement_origin_xy_m`):** `[-496.69663676022526, +238.53526084630937]` m in Purdue campus frame (`LAT0 = 40.4274`, `LON0 = -86.9137`; `X = (lon + 86.9137) * 84810.604165`, `Y = (lat - 40.4274) * 111040.0`)
- **Vertical Datum (`z = 0.000 m`):** Surrounding East (N. Russell St) and South sidewalk/lawn median grade = **`190.247 m` NAVD88 (`624.17 ftUS`)** (`2018 USGS 3DEP QL2 LiDAR`, `S14`)
- **Target Reference Condition:** **2020–2026 contemporary exterior** (dark charcoal architectural asphalt shingle roof, shutterless brick elevations, exposed South Georgian stoop & pediment, 1986 North Wing monitor & `"501"` East portico)
- **Source Index:** [`../../../../audit/delta_chi/second_pass/reference_index.json`](../../../../audit/delta_chi/second_pass/reference_index.json) (`S01–S15`)

---

## 1. Identity, Construction Chronology & Era Reconciliation

1. **Original Construction (Fall 1952 — Alpha Delta Pi, Gamma Epsilon Chapter):**
   - Tippecanoe County Assessor parcel records (`PIN 164018000124`, parcel `79-07-19-127-011.000-026`, `ASSESSOR-PIN-164018000124`) establish **`Year_Built = 1952`** and **`25,352 sq ft`** (`~2,355 m²`) of finished living area.
   - Primary archival proof in the *1953 Purdue Debris* (p. 388, `S06`) documents: *"The ADPis came back to school this fall [1952] and moved into a brand new house at 501 Russell."* Both `S06` (`1952`) and `S07` (`1960`) show that the 1952 building comprised **only the 2.5-story, 9-bay East–West Georgian/Colonial Revival South Cross-Wing** (`~24.6 m × 12.8 m`, capacity 40 residents), originally fitted with louvered window shutters, a 1-story 4-pier wrought-iron filigree front porch on the South central 3 bays, a low SE brick garden wall, and Greek letters `ΑΔΠ` on the East chimney breast.
2. **Major North Wing Addition & Exterior Modernization (Dedicated October 4, 1986):**
   - Primary archival reports in the *1987 Debris* (p. 131, `S09`: *"the official dedication on October 4 [1986]... The new addition cost an estimated $800,000"*) and *1988 Debris* (p. 135, `S08`: *"We have expanded our house capacity up to 80 when it used to be only 40"*) establish the exact date and program of the **`23.6 m × 12.7 m` North–South Stem (`North Wing`)**, forming the modern inverted-`T` plan.
   - Accompanying the 1986 addition:
     - A new **East Entrance (`"501"` portico)** facing N. Russell Street was built at the center of the North Wing (`S08`).
     - On the 1952 South Wing, the 1-story wrought-iron porch, balcony door, shutters, and low SE brick wall were removed; the 2nd-floor center door (`Bay S-5`) became a standard window, 2nd-floor `S-1..S-6` and dormer sashes were upgraded to `1-over-1` white sashes, and the concrete/stone stoop (`z = +0.80 m`) with 3 steps was left open below the original 1952 triangular pediment (`S01–S05`).
3. **Occupancy Transition to Delta Chi (1994–present) & Recent Re-Roofing:**
   - Following the closure of Alpha Delta Pi's Gamma Epsilon chapter in 1993, **Delta Chi** moved from Northwestern Avenue (`1994 Debris` p. 284) into **501 N. Russell Street** (`2001 Debris` p. 184, `S09`: *"Delta Chi House Facts: Located at 501 Russell Street"*), establishing Purdue Campus GIS `FID 813` (`BLDG_ABBR = "SODC"` = *Student Organization: Delta Chi*; `ADDRESS = "501 Russell St."`).
   - During a chapter hiatus prior to 2024, the house corporation operated 34 single/double student rooms with meal service (`501russell.com`; a transient May 2024 city listing also briefly referenced displaced ATO tenants). Delta Chi officially returned to 501 N. Russell Street in **2024** (`deltachipurdue.org`, `deltachi.org`), sharing the exact exterior photograph `S03` (`IMG_4032`, captured `2021-08-06`).
   - **Roof Shingle Era Check:** In `2005` IndianaMap orthophoto (`cache/delta_chi/refs/indiana_2005_imagery_tight.png`), the roof had warm weathered-wood brown shingles; by `2013`, `2018`, and `2023` (`S10–S12`, plus `2020–2021` `S01`/`S03`), it was re-roofed in **dark charcoal-grey architectural asphalt shingles**. Model the **2013–2026 dark charcoal shingle condition**.
4. **Site Boundaries & Neighbors (Ownership Check):**
   - Bounded East by **N. Russell Street** (`curb at X ≈ +21.5 m`), North by the house's asphalt parking lot (`Y = +21..+35 m`, bordering `523 N. Russell St` `FID 548` at `Y = +51 m`), West by the property's half-court basketball pad (`X = -15..-7 m`, `Y = +3..+19 m`) and a N–S public parking/alley drive toward `Wiley Hall` (`FID 445`), and South by a public E–W concrete sidewalk (`Y ≈ -24 m`) separating 501 N. Russell from **`427 N. Russell St` (`Sigma Kappa`, `FID 680`)**. No bridges, tunnels, or shared party walls exist.

---

## 2. Coordinate Frame, Verified Footprint Crosswalk & Site Grading

### 2.1 Footprint Reconciliation (`GIS-IND-409891` vs. `GIS-PURDUE-813` vs. `OSM-301840867` vs. `S14` LiDAR)
Keep the manifest origin **`[-496.696637, +238.535261]`** and overall footprint alignment **100% locked** (`no_footprint_regression` gate). All three public footprints represent the same inverted-`T` building rotated **`+0.6°` CCW** (`N–S axis az = 359.4°`, `E–W axis az = 89.4°`), differing only in whether sub-metre architectural projections and porches are generalized:

| Dataset | Vertices | Area (`m²`) | Local X Bounds (`m`) | Local Y Bounds (`m`) | What It Captures / Simplifies |
| --- | ---: | ---: | :---: | :---: | --- |
| `GIS-IND-409891` (2018 LiDAR shell, first-pass) | 8 | 646.10 | `[-13.35, +12.14]` | `[-15.73, +21.28]` | Generalized outer roof-drip `T` box; omits porches, chimneys, rear vestibule, and pavilion steps (`~+0.6 m` E roof-eave offset). |
| `GIS-PURDUE-813` (`SODC`, `BuildingShapesZip4`) | 21 | 651.65 | `[-13.15, +11.42]` | `[-17.65, +21.07]` | Exact structural brick walls (`IoU = 0.906` w/ OSM) **plus** the `+0.88 m` East Pavilion (`Y = +4.30..+13.47`), East `"501"` Portico (`X` to `+9.07`), and South Stoop (`Y` to `-17.65`). |
| `OSM-301840867` (`way/301840867`) | 20 | 642.79 | `[-14.18, +11.63]` | `[-15.72, +22.76]` | Structural brick walls **plus** the West Chimney breast (`X = -13.31..-14.18`, `Y = -6.55..-8.49`), East Pavilion step, and 1-story North Rear Vestibule (`X = -3.79..+0.89`, `Y = +20.83..+22.76`). |

### 2.2 Construction-Ready Structural Wall Coordinates (Local Metres, Verified Against `S14` LiDAR & `GIS-PURDUE-813`/`OSM-301840867`)
Using the primary `0.6°` CCW building axes (or exact vertex coordinates from `GIS-PURDUE-813` + `OSM-301840867`, reconciled with zero-parallax `S14` LiDAR wall/eave edges):
1. **1952 South Cross-Wing (`Main Brick Shell`):**
   - **East Gable Wall:** `X = +11.55 m` (`Y = -15.45 m` to `-2.75 m`, length **`12.70 m`**); `CH-E` chimney breast (`width 1.85 m`, `Y = -10.42..-8.57 m`) projects East to `X = +12.00 m`.
   - **West Gable Wall:** `X = -13.15 m` (`Y = -15.51 m` to `-2.75 m`, length **`12.76 m`**); `CH-W` chimney stack (`width 1.94 m`, `Y = -8.49..-6.55 m`) projects `0.87 m` West to `X = -14.02 m`.
   - **South Principal Facade (`24.70 m` total length, 2 wall planes — proven by `S01`, `S04`, `S05` Panel A & D):**
     - **West 3-Bay Section (`Bays S-1..S-3`, `X = -13.15 m` to `-4.85 m`, length `8.30 m`):** Brick face at **`Y = -15.50 m`** (`projects +0.30 m South`).
     - **Center + East 6-Bay Section (`Bays S-4..S-9`, `X = -4.85 m` to `+11.55 m`, length `16.40 m`):** Brick face steps `0.30 m` North to **`Y = -15.20 m`** (with the central triangular pediment `P-S` spanning `X = -4.85..+1.35 m` and projecting `0.30 m` South at the cornice to `Y = -15.50 m`, and the 1F SE Colonial Box Bay `X = +4.65..+8.30 m` projecting `0.38 m` South to `Y = -15.58 m`).
   - **North Return Walls (into NW & NE Courtyards):** **`Y = -2.75 m`** (`NW return: X = -13.15..-6.85 m`, length `6.30 m`; `NE return: X = +5.55..+11.55 m`, length `6.00 m`).
2. **1986 North Stem (`Main Brick Shell + Pavilion + Rear Vestibule`):**
   - **West Brick Wall:** **`X = -6.85 m`** (`Y = -2.75 m` to `+20.90 m`, length **`23.65 m`**).
   - **East Brick Wall (Flanking Recesses & Central Pavilion, `GIS-PURDUE-813` `P02..P11`):**
     - South recess (`Y = -2.75 m` to `+4.30 m`, length `7.05 m`): **`X = +5.55 m`**.
     - **Central Projecting Brick Pavilion (`Y = +4.30 m` to `+13.47 m`, length `9.17 m`):** Steps **`+0.88 m` East** to **`X = +6.43 m`** (`S08`, `GIS-PURDUE-813`, `S14`).
     - North recess (`Y = +13.47 m` to `+20.90 m`, length `7.43 m`): **`X = +5.55 m`**.
   - **North End Wall:** **`Y = +20.90 m`** (`X = -6.85 m` to `+5.55 m`, width **`12.40 m`**), with `CH-N` chimney (`width 1.45 m`, `X = -2.55..-1.10 m`) projecting North to `Y = +21.35 m`.
   - **1-Story North Rear Service Vestibule (`OSM-301840867` `V16..V19`, `S11`, `S14`):** `X = -3.79 m` to `+0.89 m` (**`4.68 m` wide**) × `Y = +20.90 m` to `+22.85 m` (**`1.95 m` deep**), shed/flat roof at **`z = +2.31 m`**.
3. **Attached Porches / Stoops & Grading (`sp_render` Constraint):**
   - **South Stoop (`GIS-PURDUE-813` `P14..P17`, `S03`, `S04`, `S14`):** Concrete/limestone terrace deck (`X = -4.90..+1.40 m` main landing — or wider `9.8 m` lower walk apron — deck at **`z = +0.80 m`**, `Y = -15.20..-17.55 m`), descending via **3 full-width south steps** (`tread 0.36 m`, `riser 0.20 m`) to the South walkway at `z = +0.15..0.00 m`.
   - **East `"501"` Portico & Cheek Walls (`GIS-PURDUE-813` `P05..P08`, `S08`, `S11`, `S14`):** Centered at `Y = +8.88 m`; brick cheek walls (`each 1.90 m N–S × 2.60 m E–W`, `X = +6.43..+9.03 m`, `Y = +4.30..+11.55 m` overall assembly, capped with concrete coping at **`z = +0.77 m`**) flank 4 concrete risers (`width 3.40 m`, 3 white pipe handrails), covered by the white shallow-pedimented `"501"` canopy (`X = +6.43..+9.05 m`, `Y = +6.32..+10.10 m`, soffit `z = +3.35 m`, top `z = +3.85 m`).
   - **Surrounding LiDAR Grade Slope (`S14`):** Grade is virtually flat across the principal East (`190.21 m`, `z = -0.04 m`) and South (`190.39 m`, `z = +0.14 m`) frontages, sloping gently down by `-0.34 m` to `-0.59 m` toward the West alley (`189.65–189.91 m`) and `-0.45 m` toward the North parking lot (`189.79 m`). **Hard rule (`AGENT_BRIEF.md` §1.5/1.6):** Keep all asset geometry at **`z >= 0.000 m`** so `sp_render.py` never drops `SP_Ground` below the facade base.

---

## 3. Roof, Massing & 3D LiDAR Dimensional Constraints

All elevations below are **measured** from the 2018 USGS 3DEP QL2 LiDAR point cloud (`in2018_29951885_12`, `NAD83(HARN) / Indiana West ftUS + NAVD88 Geoid12B ftUS`, single/last returns filtered to exclude tree canopy, `S14`) relative to `z = 0.000 m` (`190.247 m NAVD88`):

| Wing / Roof Plane or Feature | Measured Plan Extent (Local `m`) | Pitch / Slope | Base / Eave `z` (`m`) | Ridge / Peak `z` (`m`) | RANSAC RMSE / Basis |
| --- | --- | --- | ---: | ---: | --- |
| **1952 South Wing — South Roof Slope** | `X = -13.45..+11.85`, `Y = -15.50..-9.75` | **`8.22:12` (`34.4°`)** | `+7.25 m` (boxed cornice) | **`+11.26 m`** (`201.51 m` NAVD88) | `0.054 m` (`179` inliers, `S14`) |
| **1952 South Wing — North Roof Slope (W & E)** | `X = -13.45..-6.85` & `+5.55..+11.85`, `Y = -9.75..-2.75` | **`8.50:12` (`35.3°`)** | **`+6.33 m`** (catslide N eave) | **`+11.26 m`** (`Y = -9.75 m`) | `0.032–0.044 m` (`96` inliers, `S14`) |
| **South Central Gable Pediment (`P-S`)** | `X = -4.85..+1.35` (`6.20 m` wide), `Y = -15.50` | **`~7.5:12` (`32.0°`)** | `+7.25 m` (cornice base) | **`+9.18 m`** (raking apex) | Direct photo `S01`/`S05` + `S14` |
| **6 South Gable Dormers (`D-S1..D-S6`)** | Centers `X = -9.65, -5.74, -2.05, +1.91, +5.79, +9.33`; `W = 1.40 m`, `Y = -14.85..-12.85` | `~8.5:12` (`35°`) | `+7.70 m` (sill/apron intersect) | **`+9.45 m`** (`±0.03 m`) | Measured per dormer in `S13` + `S14` |
| **2 South-Wing North Dormers (`D-SN-W`, `D-SN-E`)** | Centers `X = -9.40` & `+9.30`; `W = 1.40 m`, `Y = -5.05..-7.00` | `~8.5:12` (`35°`) | `+7.85 m` | **`+9.36 m`** (`±0.03 m`) | Measured in `S11`, `S13`, `S14` |
| **1986 North Stem — Lower Eave Skirts (W, E, N)** | `1.60–1.85 m` horizontal band outside `X = ±5.00 m` & `Y = +19.50 m` | **`~8.5:12` (`35.3°`)** | **`+6.58 m`** (main W/E/N eave; `+6.15 m` on `+0.88 m` E pavilion) | **`+7.55 m`** (base of 3F monitor) | Cross-section `A1`/`A2` in `S14` |
| **1986 North Stem — 3F Monitor Walls (W & E)** | Vertical knee-walls at `X = -5.00 m` & `X = +5.05 m`, `Y = -2.00..+19.50 m` | `90°` vertical (`1.65 m` tall) | `+7.55 m` | **`+9.20 m`** (upper eave) | `S11` white band + `S14` step |
| **1986 North Stem — Upper Gable Roof (W & E)** | `X = -5.00..+5.05 m` (`10.05 m` span), `Y = -9.75..+19.50 m` | **`4.75:12` (`21.6°`)** | `+9.20 m` (monitor eave) | **`+11.16 m`** (`X = 0.00 m`) | `0.023 m` (`395` inliers, `S14`) |
| **6 North-Stem East Monitor Dormers (`D-NE1..6`)** | Centers `Y = +2.20, +5.10, +8.00, +10.90, +13.80, +16.70` (`2.90 m` o.c.); `W = 1.35 m` | `~6:12` gable wall-dormer | `+7.55 m` (monitor base) | **`+9.48 m`** (`+0.28 m` above monitor eave) | `S11`, `S13`, `S14` Section B |
| **Chimney `CH-E` (East Gable End, 2-flue)** | `X = +11.45..+12.00`, `Y = -10.42..-8.57` (`1.85 m -> 1.25 m` above `z = +6.8 m`) | Vertical w/ sloped shoulders | `0.00 m` | **`+12.59 m`** (limestone cap) | `S06` + `S11` + `S14` |
| **Chimney `CH-W` (West Gable End, 2-flue)** | `X = -13.15..-14.02`, `Y = -8.49..-6.55` (`0.87 × 1.94 m`) | Vertical brick stack | `0.00 m` | **`+12.14 m`** (limestone cap) | `OSM-301840867` + `S11` + `S14` |
| **Chimney `CH-N` (North End, 2-flue)** | `X = -2.55..-1.10`, `Y = +20.40..+21.35` (`1.45 × 0.95 m`) | Vertical brick stack | `0.00 m` | **`+12.07 m`** (limestone cap) | `S11` + `S14` |
| **North 1-Story Rear Service Vestibule** | `X = -3.79..+0.89` (`4.68 m`), `Y = +20.90..+22.85` (`1.95 m`) | Low shed/flat (`~1:12` N) | `0.00 m` | **`+2.31 m`** | `OSM-301840867` + `S11` + `S14` |
| **Rooftop & Courtyard MEP Equipment** | 2 exhaust curbs in NW valley (`X = -8.6, -7.0`, `Y = -4.1`, `0.7×0.7 m`); 5 ground HVAC condensers along W stem (`X = -7.6`, `Y = -4.5..+2.5`) | Box units | Roof / Grade | Curbs `+8.40 m`; Condensers `+0.95 m` | `S11`, `S13`, `S14` |

---

## 4. Per-Face & Per-Floor Opening Schedules

**Brick Course Calibration (`S01–S05` 1:1 pixel count):** Standard modular running bond (`row height ~0.0677 m = 2.67 in`, `stretcher length ~0.203 m = 8.0 in`, `mortar joint ~0.010 m`). On the 1952 South Facade (`S05` Panel D), first-floor masonry window openings span **25 brick courses (`1.69 m`)** above a **1.5-course (`0.105 m`)** projecting rock-faced Indiana limestone lug sill; brick piers between 1F heads and 2F sills span **20 brick courses (`1.35 m`)**; second-floor masonry window openings span **22 brick courses (`1.49 m`)**; and 4–5 brick courses (`~0.30 m`) separate 2F heads from the molded white eave frieze (`z = +6.95..+7.25 m`).

### 4.1 1952 South Cross-Wing — South Principal Elevation (`Y = -15.50 m` / `-15.20 m`, West -> East, `X = -13.15..+11.55 m`)
Reproducible starting corner: **SW corner (`X = -13.15 m, Y = -15.50 m`)** moving **East (`+X`)** across **9 structural bays (`3 West + 3 Center + 3 East`)**:

| Level | Bay ID | Center `X` (`m`) | Opening Type & Glazing Division | Masonry `W × H` (`m`) | Sill / Head `z` (`m`) | Evidence & Notes |
| --- | --- | ---: | --- | :---: | :---: | --- |
| **1F** | `S1-1` | `-11.45` | Double-hung, **`6-over-6`** white wood sash, limestone sill | `1.04 × 1.69` | `+1.42 / +3.11` | **Verified** (`S06`, `S07` leaf-off + `S10` sunlit wall) |
| **1F** | `S1-2` | `-8.85` | Double-hung, **`6-over-6`** white wood sash, limestone sill | `1.04 × 1.69` | `+1.42 / +3.11` | **Verified** (`S01–S07`; 6/6 muntins + interior mini-blinds) |
| **1F** | `S1-3` | `-6.35` | Double-hung, **`6-over-6`** white wood sash, limestone sill | `1.04 × 1.69` | `+1.42 / +3.11` | **Verified** (`S01–S07`; gas meter below left jamb at `X = -7.2 m`) |
| *Wall Step* | — | **`-4.85`** | **`0.30 m` (`1.5-brick`) wall setback** (`Y = -15.50 -> -15.20 m`) | — | `0.00..+7.25` | **Verified** (`S01`, `S05` Panel A & D) |
| **1F** | `S1-4` | `-3.55` | **Tripartite Colonial (`2/2 | 6/6 | 2/2` = 20 lites)**, `0.09 m` white mullions, continuous limestone sill | `2.05 × 1.69` | `+1.42 / +3.11` | **Verified** (`S01–S05` Panel D) |
| **1F** | `S1-5` | **`-1.75`** | **Recessed Georgian Main Entrance Portal:** white pilasters (`0.16 m`) & flat entablature, `0.42 m` white paneled reveal, matte black single door (`0.98 × 2.15 m` above `+0.80 m` stoop), flanked by **2 black coach lanterns** at `X = -2.55, -0.95`, `z = +2.45 m` | `1.46 × 2.51` (outer casing above `+0.80 m` deck) | `+0.80 / +3.31` | **Verified** (`S01–S05` Panel B & D) |
| **1F** | `S1-6` | `+0.10` | **Tripartite Colonial (`2/2 | 6/6 | 2/2` = 20 lites)**, matching `S1-4`, limestone sill | `2.05 × 1.69` | `+1.42 / +3.11` | **Verified** (`S01–S05` Panel B & C) |
| **1F** | `S1-6b` | `+2.35` | **`2 × 4` Recessed Decorative Brick Pier Grille** (8 shadow niches, `0.10 m` deep, over limestone sill) | `0.42 × 0.88` | `+1.42 / +2.30` | **Verified** (`S05` Panel C, `S06`) |
| **1F** | `S1-7..9` | **`+6.50`** | **Projecting White Colonial Box Bay Window** (`+0.38 m` projection, paneled apron `z = +0.35..+1.15 m`, molded pent cornice `z = +3.18..+3.38 m`): **`6/6` left | `20-lite (5×4)` center | `6/6` right** + interior white shutters | `3.65 × 2.03` (overall box `3.85 × 3.03`) | `+1.15 / +3.18` (glazing) | **Verified** (`S01–S06`, `S05` Panel C, `S15`) |
| **2F** | `S2-1..3` | `-11.45, -8.85, -6.35` | 3 × Double-hung, **`1-over-1`** white sash, limestone sill | `1.04 × 1.49` | `+4.46 / +5.95` | **Verified** (`S01–S07`, `S05` Panel D) |
| **2F** | `S2-4..6` | `-3.55, -1.75, +0.10` | 3 × Double-hung, **`1-over-1`** white sash, limestone sill (aligned under central pediment `P-S`) | `1.00 × 1.49` | `+4.46 / +5.95` | **Verified** (`S01–S05` Panel A; `S2-5` converted from 1952 balcony door) |
| **2F** | `S2-7..9` | `+4.35, +6.85, +9.35` | 3 × Double-hung, **`6-over-6`** white muntin sash, limestone sill | `1.00 × 1.49` | `+4.46 / +5.95` | **Verified** (`S01`, `S05` Panel A & B — note 6/6 retained on East 3 bays!) |
| **3F** | `D-S1..6` | `-9.65, -5.74, -2.05, +1.91, +5.79, +9.33` | 6 × Gable Dormers: **`1-over-1`** white sash (`0.84 × 1.18 m`), white lap-sided cheeks | `1.40` dormer `W` (`0.84 × 1.18` sash) | `+7.85 / +9.03` (`ridge +9.45`) | **Verified** (`S01`, `S05` Panel A, `S06–S07`, `S11`, `S14`) |

### 4.2 1952 South Cross-Wing — East Gable End (`X = +11.55 m`, Facing N. Russell St., South -> North, `Y = -15.20..-2.75 m`)
Directly proved by high-resolution archival oblique `S06` (`1953 Debris` p. 388), interior Living Room view `S15`, and 2018 LiDAR `S14` (with 1952 shutters and `ΑΔΠ` letters removed per post-1986 state):
- **Central Exterior Brick Chimney (`CH-E`, centered at `Y = -9.50 m`):** Lower breast `1.85 m` wide (`Y = -10.42..-8.57 m`, projection `+0.45 m` to `X = +12.00 m`) from `z = 0.00 m` to `+6.40 m`, stepping via `45°` sloped limestone-capped brick shoulders (`z = +6.40..+6.95 m`) to a `1.25 m` wide upper 2-flue stack rising through the gable apex (`z = +11.26 m`) to a white limestone cap at **`z = +12.59 m`**.
- **1st Floor (`z = +1.42..+3.11 m`):** **2 double-hung windows** (`1.04 × 1.69 m`, limestone sills): `E1-1` South of chimney at `Y = -12.75 m` (confirmed from inside SE Living Room in `S15`!) and `E1-2` North of chimney at `Y = -5.75 m` (`6/6` or `1/1` white sash; match `6/6` of adjacent SE 2F bays).
- **2nd Floor (`z = +4.46..+5.95 m`):** **3 double-hung windows** (`S06`): `E2-1` full-size (`1.00 × 1.49 m`) at `Y = -12.75 m`; `E2-2` **narrow bathroom/hall window** (`0.68 × 1.18 m`, sill `z = +4.77 m`) immediately North of chimney at `Y = -7.65 m`; and `E2-3` full-size (`1.00 × 1.49 m`) at `Y = -5.45 m`.
- **3rd / Attic Gable (`z = +7.55..+8.75 m`):** **2 attic windows + 1 louver** (`S06`): `E3-1` (`0.84 × 1.18 m`) South of stack at `Y = -11.35 m`, **plus a small white right-triangle wood louver vent** (`0.55 × 0.45 m`) tucked above the south chimney shoulder beneath the raking cornice (`Y = -10.45 m, z = +9.60 m`); and `E3-2` narrow attic sash (`0.62 × 1.05 m`) North of stack at `Y = -7.95 m`.

### 4.3 1952 South Cross-Wing — West Gable End (`X = -13.15 m`) & North Slope/Returns (`Y = -2.75 m`)
- **West Gable End (`X = -13.15 m`, `Y = -15.50..-2.75 m`):**
  - **Measured (`OSM-301840867`, `S11`, `S14`):** Projecting 2-flue brick chimney `CH-W` (`0.87 m` projection to `X = -14.02 m`, `1.94 m` width at `Y = -8.49..-6.55 m`, positioned slightly North of the `Y = -9.75 m` ridge; limestone cap at `z = +12.14 m`) and boxed Greek Revival cornice returns matching East Gable.
  - **Estimated Fenestration (`E` — unseen at ground level):** Mirror the Colonial gable rhythm around `CH-W`: 1F & 2F double-hung windows (`1.00 × 1.69 m` / `1.00 × 1.49 m`, `1/1` white sash, limestone sills) centered in the broad South-of-chimney wall (`Y = -12.60 m` and `Y = -10.20 m`) and North-of-chimney wall (`Y = -4.80 m`), plus 1 attic gable window (`0.84 × 1.18 m`) South of `CH-W` at `Y = -10.60 m, z = +7.65 m`.
- **North Roof Slope & Courtyard Return Walls (`Y = -2.75 m`):**
  - **Measured (`S10`, `S11`, `S14`):** **2 gable dormers** (`D-SN-W` at `X = -9.40 m`, `D-SN-E` at `X = +9.30 m`, identical `1.40 m` white lap-sided profile, ridge `z = +9.36 m`), plus 2 grey square exhaust curbs (`0.70 × 0.70 m`, `z = +8.40 m`) in the NW valley (`X = -8.6, -7.0 m, Y = -4.1 m`).
  - **Estimated Return Wall Openings (`E`):** On both the `6.30 m` NW return (`X = -13.15..-6.85 m`) and `6.00 m` NE return (`X = +5.55..+11.55 m`), place 1 vertical stack of `1/1` windows (`X = -10.0 m` and `X = +9.30 m`, aligned under `D-SN-W` and `D-SN-E`) on 1F (`z = +1.42..+3.11 m`) and 2F (`z = +4.25..+5.65 m`, lowered 0.25 m to clear the `+6.33 m` catslide eave).

### 4.4 1986 North Stem (`N–S Wing`, `Y = -2.75..+20.90 m`) — East, West & North Elevations
1. **East Elevation (Facing N. Russell St., `X = +5.55 m` recesses / `X = +6.43 m` central pavilion):**
   - **Verified Structure & Roof (`S08`, `S10–S14`, `GIS-PURDUE-813`):** **6 evenly spaced gable wall-dormers (`D-NE1..D-NE6`)** along the `X = +5.05 m` 3rd-floor monitor wall at **`Y = +2.20, +5.10, +8.00, +10.90, +13.80, +16.70 m`** (`2.90 m` o.c., `1/1` windows `z = +7.75..+8.90 m`, ridge peaks `z = +9.48 m`). Central 3-bay brick pavilion (`Y = +4.30..+13.47 m`, `X = +6.43 m`) carries the **`"501"` East Entrance Portico** centered at `Y = +8.88 m` (`S08`: white shallow-pedimented fascia with dark serif `"501"` numerals, `z = +3.35..+3.85 m` canopy, recessed double glass/panel doors + sidelights/transom at `X = +5.60 m` above `+0.77 m` porch deck, 4 concrete risers with 3 white pipe handrails, and flanking `1.90 m` concrete-capped brick cheek walls).
   - **Constrained Estimate for 1F & 2F Window Bays (`E`):** Align 1F (`z = +1.42..+2.95 m`) and 2F (`z = +4.15..+5.60 m`) `1-over-1` white double-hung windows (`0.98 × 1.48 m`, precast/limestone sills; continuous `+0.77 m` precast water-table band on the central pavilion piers per `S08`) to the verified 6-dormer bay centers:
     - South recessed wall (`X = +5.55 m`, `Y = -2.75..+4.30 m`): 2 bays (`Y = -0.50 m`, `+2.20 m`) on 1F & 2F.
     - Central pavilion (`X = +6.43 m`, `Y = +4.30..+13.47 m`): 1F has `"501"` entrance in center (`Y = +8.88 m`) flanked by 1 window on each brick pier (`Y = +5.55 m`, `+12.20 m`); 2F has 3 windows (`Y = +5.55, +8.88, +12.20 m`).
     - North recessed wall (`X = +5.55 m`, `Y = +13.47..+20.90 m`): 2 bays (`Y = +15.30 m`, `+18.20 m`) on 1F & 2F.
2. **West Elevation (Facing Basketball Court & Service Alley, `X = -6.85 m`, `Y = -2.75..+20.90 m`):**
   - **Verified (`S10`, `S11`, `S13`, `S14`):** Straight brick wall (`X = -6.85 m`, lower eave `z = +6.57 m`), **0 roof dormers** on the `8.5:12` lower skirt, vertical white-clad 3rd-floor monitor wall at `X = -5.00 m` (`z = +7.65..+9.18 m`), concrete service pad & secondary side door at `Y = +1.5..+3.5 m`, and **5 grey ground HVAC condensers** (`0.85 × 0.85 × 0.90 m`) along `X = -7.55 m` (`Y = -4.2, -3.2, -1.2, +0.2, +1.6 m`).
   - **Constrained Estimate (`E`):** 7-bay `2.90 m` o.c. residential rhythm (`Y = -0.5, +2.4, +5.3, +8.2, +11.1, +14.0, +16.9 m`): `1/1` windows on 1F (`with service door at Y = +2.4 m`), 2F (`z = +4.15..+5.60 m`), and smaller 3F monitor casement/slider windows (`0.90 × 0.95 m`, `z = +7.90..+8.85 m`) set in the vertical white monitor wall along `X = -5.00 m`.
3. **North End (`Y = +20.90 m`) & 1-Story Rear Service Vestibule (`Y = +20.90..+22.85 m`):**
   - **Verified (`OSM-301840867`, `S10`, `S11`, `S14`):** Hipped North roof skirt (`Y = +19.50..+20.90 m`, `z = +9.18 -> +6.58 m`), 2-flue brick chimney `CH-N` at `X = -2.55..-1.10 m` (`cap z = +12.07 m`), and 1-story brick/trim rear vestibule (`X = -3.79..+0.89 m`, `Y = +20.90..+22.85 m`, low shed roof `z = +2.31 m` facing parking lot).
   - **Constrained Estimate (`E`):** Single metal/glass egress door (`0.95 × 2.05 m`) on the North or East face of the rear vestibule (`X = +0.89 m` facing the striped walkway in `S10`/`S11`!), plus 2 flanking 1F & 2F `1/1` windows on the main North wall east of the vestibule (`X = +3.20 m`) and west of `CH-N` (`X = -4.85 m`).

---

## 5. Defining Architectural Profiles & Depths (Must Be Modeled in 3D Geometry)

1. **Boxed Colonial Cornice & South Front Pediment (`P-S`, `S01`, `S05` Panel A):**
   - Continuous white wood **boxed eave cornice** (`total height ~0.32 m`, overhang `+0.28 m` past brick face) with lower frieze board (`0.14 m`), subtle bed molding, soffit, and crown fascia/gutter.
   - On East & West gable ends of the 1952 wing (`S06`), wrap the horizontal cornice `~0.45 m` onto the gable wall as **Greek Revival boxed cornice returns**, with a `0.22 m` molded white raking cornice ascending the `35°` gable slopes.
   - `P-S` (`X = -4.85..+1.35 m`): Flush white horizontal-board/smooth tympanum recessed `0.10 m` behind `0.24 m` deep molded raking & horizontal cornices.
2. **South Recessed Georgian Portal & Coach Lanterns (`S05` Panel B & D):**
   - Outer white pilaster casings (`0.16 m` wide, `+0.04 m` proud of brick) supporting a `0.24 m` tall molded lintel/entablature (`+0.08 m` projection); **`0.42 m` deep** white-paneled jamb/head recess to the matte charcoal-black front door; two black hexagonal metal coach lanterns (`0.22 × 0.22 × 0.42 m`) on scroll brackets at `z = +2.45 m`.
3. **SE 5-Section Colonial Box Bay Window (`S05` Panel C) & `2×4` Brick Grille:**
   - Box bay projects **`+0.38 m`** South (`X = +4.65..+8.30 m`), with recessed white paneled apron (`z = +0.35..+1.15 m`), four fluted `0.12 m` white mullions dividing `6/6 | 20-lite | 6/6` sashes, and a stepped molded white pent cornice hood (`+0.48 m` projection, `z = +3.18..+3.38 m`). Model the `2×4` recessed brick grille (`X = +2.14..+2.56 m`) as 8 actual `0.10 m` deep rectangular shadow pockets above a `0.105 m` limestone sill.
4. **Window Reveals & Rock-Faced Limestone Sills (`S05` Panel D):**
   - Recess window sashes **`0.10–0.12 m`** behind the brick plane with `0.06 m` white brickmould casings and `0.022 m` muntin bars; project **rock-faced Indiana limestone sills** `+0.05 m` proud of brick (`height 0.105 m`, lug ends flush with masonry opening).
5. **East `"501"` Portico (`S08`, `S11`, `S14`):**
   - White fascia canopy (`0.50 m` tall at sides rising to a subtle `+0.18 m` central gable peak directly above black `"501"` numerals), projecting `2.62 m` East over `1.90 m` wide concrete-capped brick cheek walls (`z = +0.77 m`) and 4 concrete steps with 3 `0.04 m` diameter white pipe handrails (`z = +0.85 m` rail height above nosings).

---

## 6. Multi-View Material & Color Comparison Map

All values below are **photographic color estimates** sampled from diffuse overcast (`S03`, primary neutral reference) vs. direct afternoon sunlight (`S01`, `S02`) and nadir orthophotos (`S10`), converted to linear RGB for Cycles Principled BSDF authoring (never presented as calibrated spectrophotometer measurements):

| Material / Surface | Diffuse Overcast (`S03`) | Direct Sunlight (`S01` / `S10`) | Recommended Procedural Base Color (Linear RGB) | Roughness / Surface Scale & Notes |
| --- | :---: | :---: | :---: | --- |
| **Primary Red-Tan Colonial Brick** (1952 & 1986 wings match closely; `S08`) | `#b47d65` – `#b7826b` | `#a67257` (sunlit warm contrast) | **`(0.42, 0.19, 0.12)`** w/ ±12% per-brick variation & buff-grey mortar `(0.48, 0.44, 0.38)` | `Roughness ~0.86`; modular running bond `0.203 × 0.0677 m`, `0.010 m` raked mortar joints. **No dark brick foundation band.** |
| **Painted Off-White Wood Trim, Pediment, Dormers & `"501"` Frieze** | `#dae2e9` (sky-lit) | `#f0efe9` (lit) / `#929da6` (sky-shaded) | **`(0.78, 0.77, 0.73)`** | `Roughness ~0.42`; semi-gloss exterior alkyd/acrylic paint; horizontal lap siding (`0.11 m` exposure) on dormer cheeks & 3F monitor walls. |
| **Indiana Limestone Window Sills, Chimney Caps & Concrete Stoops** | `#e8ecec` – `#f1f6f7` | `#e1d7c3` (warm sunlit deck) | **`(0.62, 0.59, 0.52)`** (sills/caps) & **`(0.55, 0.52, 0.46)`** (concrete walks/steps) | `Roughness ~0.82`; subtle rock-faced bump on `0.105 m` window sills. |
| **Charcoal Architectural Asphalt Shingles** (post-2005 roof) | `#5d6064` (`S03` D-S4) | `#646669` – `#787a7c` (`S10`) | **`(0.13, 0.135, 0.142)`** | `Roughness ~0.88`; subtle architectural shingle tab noise (`~0.30 × 0.14 m`). |
| **Front Door & Coach Lanterns** | `#535a5b` (door w/ sky sheen) | `#2b2e30` (`S01`/`S02`) | **`(0.045, 0.048, 0.050)`** | Door `Roughness ~0.35`; black powder-coated lanterns `Metallic ~0.6, Roughness ~0.35`. |
| **Window Glazing & Interior Backing** | Dark sky reflection w/ faint horizontal white blinds (`S03`, `S05`) | Crisp white blind slats behind glass (`S01`, `S15`) | Glass tint **`(0.06, 0.08, 0.09)`**, `Roughness ~0.06`, partial transmission/reflection | Back windows with recessed pale warm-white venetian blind / curtain planes + aligned dark-lit rooms so **zero voids or slabs** show through glass. |

---

## 7. Interior Evidence Inventory & `exterior_only` Glazing Constraints

Per `AGENT_BRIEF.md` §1.6 (`mode: exterior_only`), interior research and modeling are **out of scope**, except for recording available public evidence and preventing exterior defects visible through glazing:
- **Existing First-Pass Interior (`build_delta_chi.py` lines 172–189):** `partial` / `placeholder` schematic geometry (3 full-footprint extruded slabs at `z = 0.45, 4.00, 7.50 m`, 2 first-floor cross partitions, schematic dining/study/pool tables, and 6 bedroom bed/desk boxes). **Preserve/carry over** existing interior objects per §1.6, **except** adjust slab heights (`z = 0.45 -> +0.80 m` 1F, `z = 4.00 -> +3.95 m` 2F, `z = 7.50 -> +6.85 m` 3F) so the `7.50 m` slab no longer cuts across 3rd-floor monitor/attic windows (`+7.55..+9.03 m`), and keep all geometry `z >= 0.000 m`.
- **Available Public Interior Evidence (Noted for Future Full-Interior Pass):** `501russell.com/gallery/` (`501russell_all_wp_media.json` in cache, ~45 interior photos uploaded May–Nov 2025) documents the SE Living Room with fireplace & grand piano (`S15`), ground/basement pool-table lounge, commercial dining/night kitchen, networked study rooms, tile shower rooms, 2025 laundry room, and 34 furnished single/double bedrooms (including 3rd-floor rooms such as `room303`) with built-in oak dressers and 3–4 closets. No public architectural floor plan or fire-evacuation map is posted online.

---

## 8. Evidence-Led Construction Brief (Builder Priorities)

1. **Parenting & Portability Gate:** Export collection `Asset_delta_chi` with **`AssetRoot` at `(0, 0, 0)`** parenting all objects; `0` linked libraries, `0` external images, procedural materials only, all geometry `z >= 0.000 m`, verified footprint preserved (`no_footprint_regression`).
2. **Two-Wing Massing & Roof Geometry:** Build the **1952 South Cross-Wing** (`8.5:12` E–W gable, ridge `z = +11.26 m` at `Y = -9.75 m`, South cornice `+7.25 m`, North catslide eave `+6.33 m`, `0.30 m` South wall step at `X = -4.85 m`) intersecting the **1986 North Stem** (`+6.58 m` lower `8.5:12` skirts, vertical white 3rd-floor monitor walls `z = +7.55..+9.20 m` at `X = ±5.00 m`, `4.75:12` upper gable to `z = +11.16 m`, hipped North end skirt, `+0.88 m` East pavilion step, and `4.68 × 1.95 m` `z = +2.31 m` North rear vestibule).
3. **14 Dormers, Pediment & 3 Chimneys:** Model `P-S` (`South pediment`), `6` South dormers (`D-S1..6`), `2` South-Wing North dormers (`D-SN-W/E`), `6` North-Stem East monitor dormers (`D-NE1..6`, **0** on West), and all `3` two-flue brick chimneys (`CH-E` `+12.59 m` w/ sloped shoulders, `CH-W` `+12.14 m`, `CH-N` `+12.07 m`).
4. **Both Entrances & Exact South/East Fenestration:** Model the South Georgian recessed portal + `+0.80 m` 3-step stoop + `4-12-4` flanking tripartites + `2×4` brick grille + `6/6|20|6/6` SE box bay + `6/6` vs `1/1` sash split (`§4.1`), the East Gable 7-window + louver arrangement (`§4.2`), and the East `"501"` portico + cheek walls + 3 pipe handrails (`§4.4`).

---

## 9. Explicit Gap & Blocked-Source Register

| ID | Affected Face / Feature | Why Current Evidence Is Incomplete | Sources / Approaches Tried | What Would Resolve It & Model Impact |
| --- | --- | --- | --- | --- |
| **G1** | **1986 North Stem — East (non-portico), West & North 1F/2F Window Counts** | Overhead 3-inch orthophotos (`S10`, `S11`) and 2018 LiDAR (`S14`) fix exact wall planes, eaves, monitor walls, the 6 East dormers (`2.90 m` o.c.), `"501"` portico (`S08`), and 5 West HVAC units, but no public street-level photo shows the flanking East, West, or North vertical brick walls of the 1986 wing. | Queried `501russell.com` WP API (all 178 media items), `deltachipurdue.org`, `deltachi.org`, Purdue e-Archives *Debris* (`1953–2008`), `pbuildings`/`mss`, Wikimedia Commons (`500 m` geosearch + text), Indiana SHAARD (`IDNR_Historic_Structures`), and Tippecanoe County WFS Layer 49 (`Cyclical Photos` metadata exists at `R0021987–R0022009.JPG`, but `beacon.schneidercorp.com` returned HTTP `403` access control and `gis.tippecanoe.in.gov` timed out — respected per hard rules). | Ground-level photos from N. Russell St (`looking WNW`) and the West basketball/parking alley (`looking E`). Impact: Moderate — constrained by the verified `2.90 m` o.c. 6-dormer structural bay grid and `S08` pavilion piers; labeled as `Estimate (E)`. |
| **G2** | **1952 South Wing — West Gable End & NW/NE Courtyard Return Fenestration** | `CH-W` (`0.87 × 1.94 m`, `z = +12.14 m`) and `D-SN-W` / `D-SN-E` dormers are measured in `S11`/`S14` and `S07`, and `CH-E` on the opposite East Gable is fully shown in `S06`, but the West brick wall (`X = -13.15 m`) and short `6 m` NW/NE courtyard returns (`Y = -2.75 m`) lack direct ground photos. | Checked all archival *Debris* issues (`1953–2008`), `501russell.com` gallery, Wikimedia Commons, and leaf-off orthophotos. | West alley ground photo (`looking E` from Wiley Hall drive) and NW/NE courtyard views. Impact: Low–Moderate — constrained by `CH-W` chimney position, `D-SN-W/E` dormer axes, and Colonial symmetry with `S06`. |
| **G3** | **Post-2024 Delta Chi Exterior Greek Letters / Monument Signage Text** | `S03` (`2021-08-06`, reused on `deltachipurdue.org` in 2024–2026) shows no Greek letters on the South facade, and `S10`/`S11` show the diagonal brick/stone monument sign base in the NE lawn (`X = +12.2, Y = +15.8 m`) from overhead, but post-2024 lettering on the East `"501"` portico or NE monument sign is unseen at street level. | Checked `deltachipurdue.org` (`/`, `/involvement`, `/executive-board`, `/donate`) and `deltachi.org`. | Current street-level photo from N. Russell St. Impact: Minor — retain `"501"` numerals on the East portico frieze (`S08`) and do not invent unverified Greek letter plaques. |
