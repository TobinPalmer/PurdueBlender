# Ross-Ade Stadium (`ross_ade`) — Second-Pass Exterior Research Dossier

- **Building ID / Rank / Mode:** `ross_ade` | Rank `140` | Mode: **`exterior_only`**
- **Official Name & Purdue Code:** **Ross-Ade Stadium** (`STDM`, Purdue Bldg `1207`; playing surface **Rohrman Field**; west press/club/suite superstructure **Ross-Ade Pavilion**)
- **Street Address:** 850 Steven C. Beering Drive, West Lafayette, IN 47907
- **Target Reference Era:** **Contemporary post-Phase-1 Renovation (`Autumn 2023 – 2026`)** — incorporating the 2001–2003 HNTB West Pavilion, 2017 Musco 15-pole + catwalk permanent LED lighting, 2019 375-ft North LED ribbon board, 2020 `150'4" × 56'9"` Rohrman Video Board, and 2023 Populous $45.4M South End Zone bowl enclosure, `Tyler Trent Student Gate`, Northeast `Tiller Tunnel`, and `The Rail Yard` (`61,441` capacity).

---

## 1. Identity, Chronology, Coordinate Frame & Ownership Boundaries

### 1.1 Architectural Chronology & Era Separation
| Year(s) | Architect / Contractor | Key Exterior Additions & Modifications | Source Verification |
| :--- | :--- | :--- | :--- |
| **1924** | Osborn Engineering / A.E. Kemmer | Original 13,500-seat sunken concrete sideline stands dedicated Nov 22, 1924 (named for David E. Ross & George Ade) + **4 brick/limestone South Gate ticket booths (`STDM1–4`)**. | `S07`, `S20` |
| **1930** | Osborn Engineering | North semicircular concrete bowl curve enclosing the classic horseshoe (`R_inner = 33.69 m`). | `S01`, `S04`, `S20` |
| **1949–1964** | Purdue Physical Plant | Incremental sideline & upper steel-frame bowl expansions raising outer rim to `Z ≈ +17.25 m` seats / `+18.50 m` parapet (`30` horseshoe sections `101–130`). | `S04`, `S06`, `S07` |
| **2001–2003** | **HNTB Architecture** / Smoot Construction ($70M) | Raised outer `+9.50 m` concourse with **9 red-brick restroom/concession pavilions** & **4 North tensile canopies**, plus the 6-level **Ross-Ade West Pavilion** (`Shively Media Center`, `34` luxury suites on `F04–F05`, indoor/outdoor club seating, `Gate K` VIP tower). | `S01`, `S04`, `S10`–`S13`, `S16`, `S19`, `S20` |
| **2017** | **Musco Lighting** ($5.6M) | First permanent stadium lights: **11-column East horizontal box-truss light bridge (`360 ft` long)**, matching **`360 ft` West Pavilion roof catwalk**, and **4 standalone corner monopoles** (`320` LED fixtures total). | `S01`, `S04`, `S06`, `S08`, `S16A` |
| **2019** | Daktronics | **`375 ft × 10 ft` (`114.3 × 3.05 m`)** curved North Bowl interior fascia LED ribbon board. | `S06`, `S08`, `S16B` |
| **2020** | Daktronics ($10M) | **`150 ft 4 in × 56 ft 9 in` (`45.82 × 17.30 m`)** South End Zone **Rohrman Video Board** on 4 dark steel columns (`PURDUE` crown letters; rear dark metal cladding with giant `Motion P`). Replaced smaller pre-2020 south scoreboard (`S07`). | `S06`, `S08`, `S15A–B` |
| **2023** | **Populous** ($45.4M Phase 1) | Enclosed **South End Zone** (`Sections 31–34` Marching Band, `132–137` student safe-standing/patio, `138`, SW `Junction Terrace`, `+9.5 m` south concourse bridge, SE `Tyler Trent Student Gate`) and excavated **`~400 ft` (`122 m`) NE `Tiller Tunnel`** + **`The Rail Yard`** + giant gold `TILLER` parapet letters between `Sections 112 & 113`. *(Note: Feb 2023 orthophoto `S01` shows active construction trenches; Sept 2023 photos `S08, S09, S14, S15` show finished state.)* | `S01`, `S05`, `S08`, `S09`, `S14`–`S16`, `S18` |
| **2024 (Adjacent)** | Populous | Separate building **Gelov Family Purdue Athlete Dining (`RAD`, Bldg `2178`, FID `216`)** opened June 2024 on NNE plaza (`UV[+32..+74, +100..+138]`). Documented for strict boundary exclusion. | `S18C`, `S20` |

### 1.2 Campus Placement & Critical `15.19°` CCW Stadium Frame `(U, V)`
In `modular/manifest.json`, `ross_ade` is a `detailed` local-coordinate asset (`Asset_ross_ade`) placed at:
- **`placement_origin_xy_m`:** `[-403.20001220703125, 805.2000122070312]` m (east, north of campus origin `40.4274° N, 86.9137° W`)
- **Local `(X, Y, Z)` axes:** `+X` = due East, `+Y` = due North, `+Z` = Up (`metres`).

Purdue Facilities CAD GIS (`FID 212`, 400 vertices, `[S20](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S20_purdue_gis_ross_ade_features.json)`) and 2023 Indiana GIO 3-inch orthophotos (`[S01b](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S01b_indianamap_2023_gis_cad_overlay.jpg)`) establish that **Ross-Ade Stadium is NOT aligned due North–South**: its longitudinal up-field axis is rotated **`15.19°` counter-clockwise from due North** (azimuth `344.81°` NNW).

Define right-handed **Stadium Coordinates `(U, V, Z)`** (`+U` cross-field toward ENE `74.81°`, `+V` up-field toward NNW `344.81°`), using `cos(15.19°) = 0.965062` and `sin(15.19°) = 0.262021`:
- **Local `(X, Y)` to Stadium `(U, V)`:**
  - `U = +0.965062 * X + 0.262021 * Y`
  - `V = -0.262021 * X + 0.965062 * Y`
- **Stadium `(U, V)` to Local `(X, Y)` (use when placing all stadium geometry into `Asset_ross_ade`):**
  - `X = +0.965062 * U - 0.262021 * V`
  - `Y = +0.262021 * U + 0.965062 * V`

**Exact CAD Symmetry Anchors in `(U, V)` (zero rotational drift across 122.6 m Pavilion walls):**
- **Playing Field Longitudinal Centerline (`U_0`):** **`U_0 = -4.75 m`** (`West inner bowl wall U = -38.44 m`, `East inner bowl wall U = +28.94 m`, clear width `67.38 m = 2 × 33.69 m`).
- **50-Yard Line & West Pavilion `Gate K` Center (`V_50`):** **`V_50 = -22.22 m`** (`Gate K` projection spans `V = -28.92 to -15.51 m`, width `13.41 m = 44.0 ft`).
- **North Bowl Semicircular Arc Center (`U_0, V_arc`):** **`(-4.75 m, +19.86 m)`** with inner retaining-wall radius **`R_inner = 33.69 m`** (`110.5 ft`), placing the North inner bowl apex at `V = +53.55 m` (`75.77 m` north of `V_50`: `45.72 m` half-field + `9.14 m` north endzone + `20.91 m` north D-zone apron).

### 1.3 Asset Ownership Boundaries & Overlapping Master Massing Flags
1. **Included in `ross_ade` (`FID 212 STDM` + `FID 435–441 STDM1–4`):**
   - Full sunken horseshoe bowl (`Sections 101–130`), 2023 South End Zone (`Sections 31–34, 132–138, Junction Terrace`), NE `Tiller Tunnel` & `Rail Yard` (up to the NE outer concourse rim `R_outer ≈ 98 m`, before crossing Wooden/Kozuch lawn), 6-level West Pavilion, all **9 perimeter red-brick concourse pavilions**, **4 North tensile canopies**, **2020 Rohrman Video Board**, **Tyler Trent Student Gate**, **15 Musco light poles + catwalk**, sculpted perimeter embankment skirt, and the **4 small 1924 South Gate brick ticket booths (`STDM1–4`, each `~4.6 × 4.6 m` at `V ≈ -133 to -138 m`)** which belong visually to Ross-Ade's South Gate plaza and have no separate detailed asset.
2. **Excluded Separate Campus Buildings (Do NOT model inside `ross_ade.blend`):**
   - **`FID 216` (`RAD` — Gelov Family Purdue Athlete Dining, 2024):** Separate building at NNE rim `UV[+32.1..+73.9, +100.1..+138.1]` (`local X[-4.0..+46.0], Y[+105.0..+152.6]`). Stop `ross_ade` NNE concourse paving cleanly south of `V = +100.0 m` in that quadrant.
   - **`FID 231` (`RALR` — Ross-Ade Locker Room, 938 Beering Dr):** Separate 1-story SW building at `UV[-92.0..-69.1, -135.4..-109.7]` (`local X[-60.1..-30.5], Y[-148.8..-124.2]`).
   - **Kozuch (`KFPC`) & Mollenkopf (`MOLL`):** Separate athletics buildings east of John R. Wooden Drive (`U > +115 m`).
3. **Master Integration Flag (12 Un-Excluded `massing_house_*` Assets Overlapping Ross-Ade):**
   - Inspection of `modular/manifest.json` shows **12 active OSM sub-footprint massing assets** (`in excluded_assets = False`) sitting directly inside Ross-Ade's concourse, Pavilion, South End Zone, and `RALR` footprints: `massing_house_1095763307_9bc177c`, `1095763308_1207499`, `1095763309_5a378e2`, `1095763310_0819a80`, `1095763311_e597f1c`, `1095763312_0b46f63`, `1095763313_928099c`, `1095763314_3ae3005`, `1095763315_77ff7a6`, `1122575972_943bd44`, `1193765873_b32830c`, and `301840194_9aa9f0c` (`RALR`). *Do not touch `manifest.json` during Rossen passes; document in `HANDOFF.md` for Tobin's master exclusion step.*

### 1.4 Mode (`exterior_only`) — Interior Evidence Summary for Glazing Backing
Per `SESSION_2026-12-08.md` §C, `interior_layout.md` is omitted (`mode: exterior_only`). Published Smoot Construction interior photographs (`[S19](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S19_smoot_interior_glazing_backing_composite.jpg)`) and dusk view `[S16C](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S16_purdue_night_lights_and_pavilion_views.jpg)` establish the exact shallow interior backing (`2.5–4.0 m` depth) needed behind West Pavilion glass so windows read with realistic depth rather than opaque mirror or empty void:
- **East Field Glass (`F03` Club, `F04–F05` Luxury Suites, `F06` Press/VIP):** Off-white acoustic ceiling planes (`albedo ~0.82`) at each floor soffit with warm `~3200 K` recessed downlight glow strips, tan/champagne interior partition dividers every `6.1 m` (`1` suite width) and warm medium cherry-wood structural column wraps every `12.2 m`, plus `2` stepped rows of tan suite armchairs immediately inside the `F04/F05` glass.
- **West Beering Dr `Gate K` Curtainwall & North/South Colonnades (`F01–F02`):** Double-height cream plaster lobby wall behind `Gate K` (`Motion P` emblem on back wall, stainless elevator bank on south return) and double-height club dining ceiling/columns behind the two 3-bay colonnade curtainwalls.

---

## 2. Footprint, Sunken Bowl Topography & Measured Elevation Schedule

### 2.1 Vertical Datum & `sp_render.py` `Z >= 0.000 m` Ground Rule
2018 USGS 3DEP QL2 LiDAR (`tile in2018_29951885_12`, `337,239` returns in `[S04](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S04_lidar_2018_heightmap_and_sections.jpg)`) measures Rohrman Field's turf crown at **`194.76 m` NAVD88 (`639.0 ftUS`)** and sidelines at **`194.68–194.73 m` NAVD88**.
Because `sp_render.py` places its infinite ground plane `SP_Ground` at `bbox.z_min`, **setting the playing field below `Z = 0` would submerge the field under `SP_Ground`, whereas leaving negative foundation vertices (`Z = -0.02 m` in the current asset) floats the paving slab**.
- **Mandatory Local Vertical Datum (`Z = 0.000 m`):** Rohrman Field sideline turf edge = **`Z = 0.000 m`** (`194.70 m` NAVD88), rising gently to **`Z = +0.06 m`** along the field centerline crown (`U_0 = -4.75 m`). **Zero vertices anywhere in `ross_ade.blend` may have `Z < 0.000 m`.**

### 2.2 Sunken Hillside Bowl vs Surrounding Street Grade
Ross-Ade's lower seating bowl (`Z = +0.95 m` to `+9.50 m`) is excavated into a natural glacial hillside rising from South to Northwest (`[S04](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ross_ade/second_pass/sources/S04_lidar_2018_heightmap_and_sections.jpg)`):
| Perimeter Sector | `(U, V)` Sector Approx. | NAVD88 (m) | Local `Z` Above Field | Architectural Interface |
| :--- | :--- | :---: | :---: | :--- |
| **South Gate Plaza & Ticket Booths (`STDM1–4`)** | `U[-45..+35], V[-142..-125]` | `195.89–196.29` | **`+1.19 to +1.59 m`** | Near field grade; GIS `STDM Elevation = 642.2 ft (+1.04 m)`, `STDM1–4 = 644 ft (+1.59 m)`. Grand stairs/ramps rise from here to `+9.50 m` concourse. |
| **West Steven C. Beering Dr (`Gate K` Street Curb)** | `U[-118..-105], V[-82..+40]` | `203.62–204.20` | **`+8.92 to +9.50 m`** | Flush with West Pavilion ground entry (`Gates K, H, I, L, M`) and `+9.50 m` mid-bowl concourse! |
| **NW Hilltop (`Gate H` / Beering Dr Crest)** | `U[-115..-85], V[+40..+85]` | `208.00–209.17` | **`+13.30 to +14.41 m`** | Grassy berm slopes down `~4.5 m` from Beering Dr sidewalk into NW concourse (`+9.50 m`, visible in `S11`). |
| **North Gate Plaza (`Ross-Ade Dr`, `Gates F & G`)** | `U[-55..+45], V[+98..+120]` | `204.14` | **`+9.38 m`** | Flush with `+9.50 m` North outer concourse (`GIS RAD = 670 ft / +9.46 m`). |
| **NE Berm & Tiller Tunnel Cut (`Gates D, E`)** | `U[+45..+95], V[+45..+100]` | `203.99` | **`+9.23 m`** | Grassy berm (`S17`) pierced by diagonal Tiller Tunnel ramp sloping down toward field (`Z = 0.0 m`). |
| **East John R. Wooden Dr (`Gates C -> B -> A`)** | `U[+90..+108], V[+35..-115]` | `203.89 -> 196.24` | **`+9.19 -> +1.54 m`** | Slopes steadily down southward along East outer concourse wall to SE `Tyler Trent Student Gate` (`+1.6 to +3.2 m`). |

> **Standalone Sculpted Skirt Rule:** Do **not** build a giant `225 × 305 m` rectangular paving slab. Instead, wrap the stadium's rotated horseshoe + SEZ + Pavilion footprint (`max outer offset ~12–18 m` beyond concourse pavilions/Beering apron) with a clean, stadium-aligned sculpted turf/concrete embankment skirt that meets the concourse wall at the exact local `Z` profile above (`+9.5 m` W/N/NE tapering smoothly to `+1.2 m` S/SE) and bevels cleanly down to `Z = 0.000 m` at its tight outer curb boundary.

### 2.3 Master Elevation Schedule (LiDAR `S04` + Purdue GIS `FID 212` `S20`)
*(Purdue GIS `FID 212` stores floor offsets `F02..R` in feet above `Elevation = 642.2 ft` [`+1.04 m` local]; both GIS conversions and direct 2018 3DEP QL2 LiDAR point-cloud percentiles are tabulated below — agreement is within `0.15–0.35 m`!)*

| Level / Element | GIS Offset (`ft` above `642.2'`) | GIS Local `Z` (`m`) | 2018 LiDAR Local `Z` (`m`) | Adopted Build `Z` (`m`) | Notes & Sources |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Rohrman Field Sidelines / Crown** | — | — | `0.00 / +0.06` | **`0.000 / +0.060`** | Mandatory `Z_min = 0.000 m` (`194.70 m` NAVD88). |
| **Inner Bowl Padded Field Wall Top** | — | — | `+0.92–1.05` | **`+0.95`** | Brick-faced/black-padded concrete wall (`R_inner = 33.69 m`). |
| **South Gate Plaza & `STDM1–4` Base / Eave / Peak** | `+1.8'` | `+1.59` | `+1.20 / +4.25 / +5.40` | **`+1.20 / +4.25 / +5.40`** | 4 historic 1924 brick booths with hipped roofs (`S07, S20`). |
| **Mid-Bowl Cross-Aisle & Main Outer Concourse (`F01`)** | `~+28.0'` | `+9.57` | `+9.35–+9.65` | **`+9.50`** | Continuous 360° concourse & Beering/Ross-Ade street entry datum. |
| **9 Brick Concourse Pavilions Roof Deck / Coping** | — | — | `+13.25 / +13.68` | **`+13.30 / +13.70`** | `3.80 m` wall height + `0.40 m` buff limestone parapet coping (`S04, S06, S17`). |
| **4 North Tensile Canopies (`Gates F & G`) Apex** | — | — | `+14.60–+15.20` | **`+14.90`** | Arched white steel-and-PTFE membrane canopies (`S01, S06`). |
| **Main Bowl Top Seating Row (`Sections 101–130`)** | — | — | `+17.15–+17.35` | **`+17.25`** | Single continuous lower+upper bowl (`NO` cantilevered `23.5 m` upper deck!). |
| **Main Bowl Upper Rim Parapet & North Fascia Top** | — | — | `+18.40–+18.65` | **`+18.50`** | Carries North `375' × 10'` interior ribbon board & exterior signage (`S06`). |
| **North Rim Auxiliary Play-Clock / Camera Mast** | — | — | `+24.82` | **`+24.80`** | Centered at North apex `(U = -4.75, V = +98.5)` (`S04, S06`). |
| **Pavilion `F02` — Outdoor Gold Club Terrace** | `63.5'` | `+20.39` | `+20.25` | **`+20.35`** | Covered 5-row gold armchair terrace above West bowl rim (`S12, S16C`). |
| **Pavilion `F03` — Indoor Shively/Buchanan Club** | `78.0'` | `+24.81` | — (recessed) | **`+24.80`** | Recessed continuous East club ribbon; ceiling of West colonnades (`S12`). |
| **Pavilion `F04` — Lower Luxury Suites (18 bays)** | `91.0'` | `+28.77` | — | **`+28.75`** | Silver Alucobond spandrel + 3-pane suite glazing (`S12, S16D`). |
| **Pavilion `F05` — Upper Luxury Suites (18 bays)** | `105.8'` | `+33.29` | — | **`+33.25`** | Silver Alucobond spandrel + 3-pane suite glazing; W lower ribbon (`S10, S12`). |
| **Pavilion `F06` — Shively Media Center & VIP Boxes** | `119.3'` | `+37.40` | — | **`+37.35`** | Central 4-bay press strip + N/S 2-bay tall VIP glass; W upper ribbon (`S12`). |
| **Pavilion Cambered Main Roof Deck / Fascia Top** | `138.3'` (`R`) | `+43.19` | `+41.53 / +43.13` | **`+41.55 / +43.15`** | Gently arched silver standing-seam roof (`+41.55 m` eaves, `+42.6 m` crown) + `+43.15 m` East `360-ft` Musco light catwalk (`S04, S09`). |
| **Pavilion Central `Gate K` Elevator/VIP Penthouse** | — | — | `+45.14` | **`+45.14`** | `U[-102.6..-86.7], V[-32.3..-11.3]` (`15.9 × 21.0 m`) silver metal overrun (`S01, S04, S09`). |
| **2017 East 11-Pole Horizontal Light Truss Bridge** | — | — | `+41.79` | **`+41.80`** | `11` black columns along `U = +74.6 m` supporting `109.7 m` silver box truss (`S04, S08, S16A`). |
| **2017 North Corner Light Monopoles (`NW`, `NE`)** | — | — | `+41.88 / +41.85` | **`+41.86`** | Tapered galvanized/dark poles + rectangular LED head racks (`S04, S06`). |
| **2017 South Corner Light Monopoles (`SW`, `SE`)** | — | — | `+46.54 / +46.54` | **`+46.54`** | Taller south monopoles clearing Rohrman Board & SEZ (`S04, S08`). |
| **2020 Rohrman Video Board Screen Bottom / Top / Crown** | — | — | *(post-2018)* | **`+11.20 / +28.50 / +31.20`** | `45.82 m` wide × `17.30 m` tall screen above `+9.5 m` concourse + `2.7 m` crown & `PURDUE` letters (`S08, S15A–B`). |
---

## 3. Per-Zone, Per-Face & Per-Floor Opening and Structural Schedules

### 3.1 Zone A — Rohrman Field, Turf Graphics & Inner Retaining Wall (`Z = 0.00 to +0.95 m`)
- **Playing Field Bounds in `(U, V)`** (`centered on U_0 = -4.75 m, V_50 = -22.22 m`):
  - **100-Yard Playing Field (`300 ft × 160 ft` = `91.44 m × 48.77 m`):** `U = -29.13 to +19.63 m`, `V = -67.94 to +23.50 m`.
  - **North & South End Zones (`30 ft` = `9.14 m` deep each):** North end zone `V = +23.50 to +32.64 m`; South end zone `V = -77.08 to -67.94 m` (`total 120-yd turf grid: 109.73 m × 48.77 m`).
  - **Turf Surface & Mowing Bands (`S06, S08, S15D`):** Prescription Athletic Turf (natural Bermuda grass, vibrant deep green alternating `5-yard` [`4.57 m`] light/dark mowing stripes across full `100` yards).
  - **Field Markings (`S06, S08, S15D, S18D`):**
    - **Midfield (`U_0 = -4.75, V_50 = -22.22`):** Purdue **`Motion P`** (`~13.5 m` wide, Old Gold `#CEB888` fill with black & white outlines).
    - **25-Yard Lines (`V = -45.08` & `V = +0.64`):** Two **`B1G`** conference logos (`black/gold`).
    - **North End Zone (`V = +23.50..+32.64`):** Black-painted turf rectangle (`or green turf with black-filled gold-outlined block letters` in early Sept; gameday standard in `S15D, S16B, S18D` is **black-painted endzone box with bold Old Gold `PURDUE` reading from West/South**).
    - **South End Zone (`V = -77.08..-67.94`):** Matching **black-painted endzone box with bold Old Gold `BOILERMAKERS`**.
    - **Goalposts (`V = +32.64` & `V = -77.08`, `U = -4.75`):** NCAA standard yellow (`#F5C400`) gooseneck single-post slingshot uprights (`crossbar +3.05 m`, `5.64 m` wide, uprights to `+12.2 m`, black base pad).
  - **Sideline & Endzone Apron (`Z = 0.00 m`):** Green synthetic turf collar extending to the inner bowl wall (`U = -38.44` W, `U = +28.94` E, semicircular North `R_inner = 33.69 m` to `V = +53.55 m`, straight South wall at `V = -83.50 m` in front of Section `31–34` band benches), bordered by a `1.8 m` white team-box border and dark grey concrete perimeter drain track.
  - **Inner Bowl Field Wall (`Z = 0.00 to +0.95 m`):** `0.95 m` high (`+1.8 m` at vomitory cheek portals), clad on the field side with black protective vinyl padding (`gold Purdue/Boiler graphics every ~15 m`) below a `0.12 m` buff concrete coping.

### 3.2 Zone B — Main Horseshoe Bowl (`Sections 101–130`), Cross-Aisle & North Rim (`Z = +0.95 to +18.50 m`)
- **Plan Geometry (`S01b, S04, S05, S20`):** Continuous **single-tier U-shaped bowl** (NO overhanging upper deck) divided horizontally only by the **`+9.50 m` mid-bowl cross-aisle (`width 2.6 m`)**:
  - **West Sideline (`Sections 101` [S] to `110` [N], `V = -78.0 to +19.86 m`):**
    - Lower bowl (`~32` rows): `U = -38.44 m` (`Z = +0.95 m`) rising at `~23.5°` (`~0.79 m` tread, `0.34 m` riser) to cross-aisle at `U = -57.5 m` (`Z = +9.50 m`).
    - Upper bowl (`~28` rows): `U = -60.1 m` (`Z = +9.80 m`) rising at `~27.5°` to `U = -75.8 m` (`Z = +17.25 m` top row / `+18.50 m` rear wall directly beneath West Pavilion `F02` terrace).
  - **East Sideline (`Sections 122` [N] to `130` [S], `V = +19.86 to -78.0 m`):**
    - Mirror symmetric across `U_0 = -4.75 m`: Lower bowl `U = +28.94 m` (`+0.95 m`) to `+48.0 m` (`+9.50 m`); Upper bowl `U = +50.6 m` (`+9.80 m`) to outer rim `U = +66.3 to +71.5 m` (`+17.25 m` top row / `+18.50 m` rear parapet; outer upper corners chamfer inward slightly at N/S ends per `S01, S08`).
  - **North Semicircular Curve (`Sections 111` [NW] to `121` [NE], centered at `U_0 = -4.75, V_arc = +19.86 m`):**
    - Lower bowl: `R = 33.69 m` (`+0.95 m`) to cross-aisle `R = 52.8 m` (`+9.50 m`).
    - Upper bowl: `R = 55.4 m` (`+9.80 m`) to outer steel rim **`R_outer = 74.0 m`** (`+17.25 m` top seats / `+18.50 m` parapet, putting North rim apex at `V = +93.86 m`), **interrupted in the NE curve (`azimuth 35°–52°` in UV, between `Sections 112 & 113`) by the `15.5 m` wide `Tiller Tunnel & Rail Yard` cut** (`§3.6`).
- **Vomitories & Radial Aisles (`S05, S06, S07, S12`):**
  - `30` radial stepped concrete aisles (`1.5 m` wide with black central handrails) separating `Sections 101–130`.
  - **Mid-Bowl Concourse Vomitory Portals (`Z = +9.50 m`):** `22` rectangular concrete tunnel portals (`2.8 m` wide × `2.6 m` high) piercing the lower-to-upper transition wall so fans enter from the `+9.50 m` outer concourse directly onto the mid-bowl cross-aisle (`8` West, `6` North curve, `8` East).
- **Seating Color & Graphic Block Map (`S06, S08, S12, S16C`):**
  - **Lower Bowl (`Sections 101–130`, `Z = +0.95..+9.50 m`):** Brushed silver anodized aluminum bench bleachers, with **bold black block letters `P U R D U E`** painted across `6` adjacent North-end lower sections (`Sections 114–119`, visible in `S06, S07, S16C`).
  - **Upper Bowl West Central (`Sections 104–107` below Pavilion):** **Purdue Old Gold (`#CFB56B`)** chairback/bench block matching the `F02` gold club terrace above (`S12, S16C`).
  - **Upper Bowl Flanking West (`101–103, 108–110`), North Curve (`111–121`), & All East (`122–130`):** Dark slate-charcoal/weathered dark blue-grey bleachers (`#343A42` in `S06, S08, S16C`), creating a crisp two-tone contrast against the silver lower bowl!
- **Exterior Under-Bowl Structural Steel & North Rim Signage (`S06, S14, S17`):**
  - Because natural/concourse grade around W, N, NE, and N-half of E sits at `Z = +9.50 m`, only the **upper bowl (`Z = +9.50 to +18.50 m`)** rises above the outer concourse! It is an **open-frame black painted steel structure** (`radial raking I-beams, vertical wide-flange columns every ~6.5 m at R ≈ 64 m & 74 m, and X-braced bays`, clearly visible in `S06` and `S17`) — NOT a solid concrete drum! Along the south half of East Wooden Dr (`V = -20 to -80 m`), where street grade drops from `+9.2 m` to `+1.6 m`, red-brick/concrete concourse retaining walls enclose the under-concourse level.
  - **North Exterior Rim Fascia (`S06`):** Curved horizontal corrugated dark-charcoal/black steel fascia panel (`Z = +15.8 to +18.5 m`, spanning `~55 m` arc centered at `U = -4.75, V = +94.0 m`) displaying stacked 3D Old Gold channel letters **`ROHRMAN FIELD`** (`~0.8 m` tall) above **`ROSS-ADE STADIUM`** (`~1.5 m` tall), flanked on left and right by two `2.2 m` gold **`Motion P`** logos!
  - **North Interior Bowl Rim (`S06, S08, S16B`):** Continuous **`375 ft × 10 ft` (`114.3 m × 3.05 m`) Daktronics LED Ribbon Board** mounted on the inside face of the North upper parapet (`Z = +17.5 to +20.55 m`, wrapping from `Section 110` around to `Section 112` and continuing across `113–122`), topped at `(U = -4.75, V = +94.5 m)` by a `+24.80 m` steel auxiliary game-clock/camera frame.

### 3.3 Zone C — Outer Concourse Brick Pavilions, Tensile Canopies & Gate Schedule (`Z = +9.50 to +14.90 m`)
Around the `+9.50 m` outer concourse ring stand **9 single-story HNTB red-brick restroom/concession/merchandise buildings** (`Z = +9.50 m` base to `+13.30 m` white TPO roof deck, `+13.70 m` precast buff Indiana limestone coping, recessed dark roll-up concession shutters facing the bowl concourse and punched service doors/louvers facing outward; exact footprints from `S01, S04, S05` & OSM sub-ways):

| ID | Sector & Adjacent Gates (`S05`) | `(U, V)` Center (m) | Plan `W_U × L_V` (m) | Yaw in `(U,V)` | Key Features & Sources |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`PAV-NW1`** | NW Concourse (`Gates H & I`) | `(-83.4, +59.1)` | `13.5 × 37.0` | `+12°` (tangent) | Red brick + limestone coping + white TPO roof (`S01, S06, S11`). |
| **`PAV-NNW`** | NNW Concourse (`Gate G` West) | `(-54.2, +93.5)` | `14.0 × 38.0` | `+48°` (tangent) | Flanks **2 white arched tensile canopies** over `Gate G` (`S01, S06`). |
| **`PAV-N`** | North Apex (`between Gates F & G`) | `(-4.0, +108.9)` | `20.5 × 15.0` | `0°` | Central North plaza brick pavilion (`S01, S06`). |
| **`PAV-NNE`** | NNE Concourse (`Gate F` East / `EE`) | `(+44.0, +96.0)` | `14.5 × 34.0` | `-45°` (tangent) | Flanks **2 white arched tensile canopies** over `Gate F` (`S01, S06, S17`). *(Trimmed south of 2024 `RAD` FID 216.)* |
| **`PAV-NE`** | NE Concourse (`Gates D & E`) | `(+76.0, +60.3)` | `14.0 × 30.0` | `-18°` (tangent) | Immediately south of NE Tiller Tunnel berm cut (`S01, S08, S17`). |
| **`PAV-E1`** | East North-Mid (`north of Gate C`) | `(+84.1, +11.7)` | `14.5 × 34.0` | `0°` | Parallel to East sideline & Wooden Dr (`S01, S07, S08`). |
| **`PAV-E2`** | East 50-Yd (`Gate C` ticket/entry) | `(+81.6, -22.7)` | `11.5 × 20.0` | `0°` | Flanks East central `Gate C` (`S01, S05, S08`). |
| **`PAV-E3`** | East South-Mid (`south of Gate C`) | `(+83.8, -59.9)` | `14.5 × 37.0` | `0°` | Steps down on East Wooden Dr brick retaining base (`S01, S07, S08`). |
| **`PAV-SE`** | SE Corner (`Gate B` / Student Entry) | `(+80.5, -96.6)` | `12.5 × 22.0` | `0°` | Connects SE concourse stair & `Tyler Trent Gate` (`S01, S05, S15B`). |

- **4 North Arched Tensile Canopies (`Gates F & G`, `S01, S06`):** Two paired white PTFE membrane barrel-vault canopies (`each ~9.5 m × 9.5 m` in plan, supported on bowed white steel pipe arches rising from `+12.5 m` to `+14.90 m`) at **`Gate G`** (`UV ≈ (-30, +105)`) and two matching canopies at **`Gate F`** (`UV ≈ (+22, +105)`).
- **4 Historic 1924 South Gate Ticket Booths (`STDM1–4`, `S01b, S07, S20`):** Four square red-brick kiosks (`4.6 × 4.6 m` plan, `Z = +1.20 m` base, `+4.25 m` limestone cornice, `+5.40 m` dark slate/shingle pyramidal hipped roof) arranged along the South Plaza entry curve (`V ≈ -133 to -138 m`, `U ≈ -36, -15, +6, +27 m`).
- **Official 2025/2026 Gate Locations (`S05`):**
  - **South / SE Student:** `Gate A` (`SE corner plaza, UV(+58, -118)`), `Gate B` (`SE Wooden Dr, UV(+78, -85)`), plus `Tyler Trent Student Gate` (`UV(+64, -124)`).
  - **East Wooden Dr:** `Gate C` (`50-yd East, UV(+84, -22)`), `Gate D` (`NE south of tunnel, UV(+80, +42)`), `Gate E` (`NE north of tunnel, UV(+62, +82)`), `Gate EE` (`NNE, UV(+36, +102)`).
  - **North Ross-Ade Dr:** `Gate F` (`NNE tensile canopies, UV(+22, +106)`), `Gate G` (`NNW tensile canopies, UV(-30, +106)`), `Gate GG` (`NW, UV(-68, +82)`).
  - **West Steven C. Beering Dr (`Pavilion & West Bowl`):** `Gate H` (`NW bowl entry, UV(-88, +44)`), `Gate I` (`Pavilion N entry, UV(-104, +34)`), `Gate J` (`Pavilion N-mid, UV(-104, +8)`), **`Gate K`** (`Pavilion VIP Central Tower at 50-yd line, UV(-109, -22.2)`), `Gate L` (`Pavilion S-mid, UV(-104, -52)`), `Gate M` (`SW bowl entry, UV(-88, -86)`).

---

### 3.4 Zone D — Ross-Ade West Pavilion (`2001–2003 HNTB`, `U = -104.47 to -74.05 m`, `V = -81.85 to +40.73 m`)
CAD GIS `FID 212` (`S20`), LiDAR (`S04`), and Smoot/Commons architectural photographs (`S10–S13, S16C–D`) fully constrain all 4 faces and roof tiers:

#### Plan Envelope in `(U, V)`
- **Main Rectangular Superstructure (`F01–F06`):** `U = -104.47 to -74.05 m` (`30.42 m` deep = `100.0 ft`), `V = -81.85 to +40.73 m` (`122.58 m` total length = `402.2 ft`, symmetric about `V_50 = -22.22 m` within `1.8 m`; `8` primary structural bays of `~12.2 m / 40 ft` spanning `~97.6 m` core + `2` cantilevered/brick end-stair bays of `~12.5 m`).
- **West Central `Gate K` VIP Projection (`U = -109.10 to -104.47 m`, `V = -28.92 to -15.51 m`):** Projects **`4.63 m` (`15.2 ft`) west** toward Beering Dr across **`13.41 m` (`44.0 ft`)** width.
- **North & South Concourse Brick Entry Aprons (`Z = +9.0 to +14.0 m`):** Extend slightly at N (`V = +40.73 to +48.5 m`) and S (`V = -89.5 to -81.85 m`) for `Gates I` and `M`.

#### West Elevation (Steven C. Beering Drive Street Facade — `S10, S11`)
Divided horizontally at **`Z ≈ +27.5 m`** into a **3-story red-brick & colonnade lower base (`Z = +9.0 to +27.5 m`)** and a **2-story silver Alucobond metal-panel upper mass (`Z = +27.5 to +41.55 m`)**, and divided longitudinally (`N-to-S`) into **5 symmetric zones**:
1. **Central `Gate K` Projecting VIP Tower (`V = -28.92 to -15.51 m`, `U = -109.10 m`, `Z = +9.0 to +45.14 m`):**
   - Flanked by **twin monumental red-brick piers** (`each ~3.2 m wide`, rising from `+9.0 m` to `+27.5 m` with horizontal charcoal-brick accent bands & buff limestone caps) that continue upward (`+27.5 to +43.5 m`) as **silver Alucobond piers** framing the `+45.14 m` central penthouse!
   - Between the piers (`~7.0 m` clear width): flat cantilevered silver metal entry canopy (`Z = +13.2 m`) over `4` glazed anodized aluminum VIP doors (`Z = +9.0..+12.8 m`), surmounted by a **recessed multi-story dark-mullion glass curtainwall (`4 columns × 8 rows`, `Z = +13.2 to +37.5 m`)**, topped by a silver spandrel carrying a gold **`Motion P`** (`Z ≈ +39.5 m`).
2. **South Double-Height Colonnade Wing (`V = -68.5 to -28.92 m`, `39.6 m` long) & North Double-Height Colonnade Wing (`V = -15.51 to +24.1 m`, `39.6 m` long) — Symmetric:**
   - **Lower Half (`Z = +9.0 to +27.5 m`):** Recessed **`2.4 m` deep loggia (`3` wide bays of `~11.5 m`)** supported at the street plane (`U = -104.47 m`) by **2 freestanding cylindrical silver-clad columns (`Ø 0.85 m`, `Z = +9.0 to +24.8 m`)** carrying a continuous red-brick spandrel beam (`Z = +24.8 to +27.5 m`) trimmed with a bottom limestone lintel, middle dark-brick stripe, and top limestone sill course (`S10, S11`). Inside the loggia sits a full-height **`4-tier` clear/grey curtainwall** (`12` vertical panes per bay, `36` panes per wing; ground doors for `Gates J & L`).
   - **Upper Half (`Z = +27.5 to +41.55 m`):** Flush silver Alucobond horizontal cassette cladding (`U = -104.47 m`) pierced by **2 continuous horizontal ribbon windows** (`F05` ribbon at `Z = +34.2..+36.4 m` and `F06` ribbon at `Z = +38.2..+40.4 m`, each `~36 m` long, `18` panes per ribbon, recessed `0.20 m` in dark bronze/black mullions).
3. **South End Stair/Service Pier (`V = -81.85 to -68.5 m`) & North End Stair/Service Pier (`V = +24.1 to +40.73 m`) — Symmetric:**
   - Solid red-brick lower mass (`Z = +9.0 to +27.5 m`) articulated with **2 horizontal dark-charcoal brick bands** and **2 buff Indiana limestone stringcourses**, ground-level double steel/glass exit doors, and flush silver Alucobond upper wall (`Z = +27.5 to +41.55 m`) with **2 recessed horizontal dark reveal channels** (no ribbon glass on outer `11 m` of end piers).

#### North End (`V = +40.73 m`) & South End (`V = -81.85 m`) Elevations (`S10, S11, S16D`)
Mirror-symmetric `30.42 m` wide side elevations (`U = -104.47 m` W to `-74.05 m` E):
- **West `24.0 m` (`U = -104.47 to -80.5 m`):** Red-brick lower base (`Z = +9.0 to +27.5 m` on N; steps up bowl profile on E half) with matching dark-brick & limestone bands, surmounted by silver Alucobond metal panels (`Z = +27.5 to +41.55 m`) split centrally by **1 narrow vertical dark-glazed stair/corridor slot (`width 1.8 m`, `Z = +24.8 to +40.2 m`)** carrying a dimensional gold **`Motion P`** at `Z ≈ +35.0 m` (`S10, S11, S16D`).
- **East Field-Side `6.4 m` (`U = -80.5 to -74.05 m`):** Cantilevers over the upper bowl (`Z = +20.35 to +41.55 m`) with a **1-bay (`3-pane` wide) corner glass return** wrapping continuously from the East field facade across **`F03`, `F04`, `F05`, and `F06`** (`verified in S16D`!).

#### East Elevation (Field-Facing Superstructure — `S12, S13, S16C–D`)
Spans `V = -79.5 to +35.1 m` (`~114.6 m` glazed length = **8 main `12.2 m` structural bays + `2` `8.5 m` end bays**; `18` luxury-suite modules of `~6.1 m` across `F04` & `F05`):
- **`F02` (`Z = +20.35 to +24.80 m`):** Deeply recessed (`4.5 m` deep) open-air **Gold Club Seating Terrace** (`5` stepped rows of Purdue Gold armchairs behind a black glass/rail parapet at `U = -74.05 m`, sheltered under the cantilevered `F03` soffit with `9` dark structural columns set back behind the seats; `S12, S16C`).
- **`F03` (`Z = +24.80 to +28.75 m`):** Continuous silver Alucobond fascia balcony (`1.1 m` tall) + recessed (`1.4 m`) **Indoor Club (`Buchanan/Shively`) ribbon glazing** (`54` vertical panes, `2.6 m` glass height).
- **`F04` (`Z = +28.75 to +33.25 m` — Lower Luxury Suites):** `1.35 m` silver Alucobond spandrel band + **`2.95 m` tall slightly-inclined/flush operable suite curtainwall** (`18` suites × `3` panes = `54` panes across facade; thin silver vertical structural mullions every `6.1 m`, dark sub-mullions every `2.0 m`).
- **`F05` (`Z = +33.25 to +37.35 m` — Upper Luxury Suites):** `1.25 m` silver Alucobond spandrel band + **`2.85 m` tall suite curtainwall** (`18` suites × `3` panes = `54` panes).
- **`F06` (`Z = +37.35 to +41.55 m` — Top Press & VIP Level, 3 Longitudinal Zones in `S12, S13, S16D`):**
  1. **South VIP / Broadcast Wing (`2` bays, `V = -79.5 to -52.0 m`):** Extra-tall **`3.4 m` floor-to-soffit VIP curtainwall** (`12` wide panes) directly beneath dimensional white-lit/gold-trimmed **`PURDUE UNIVERSITY`** roof fascia letters (`Z = +41.2..+42.4 m`).
  2. **Central Shively Media Center (`4` bays, `V = -52.0 to -2.5 m`):** Higher `1.65 m` silver metal spandrel + recessed **`2.15 m` press-box sightline ribbon** (`24` panes) under unadorned silver fascia.
  3. **North VIP / Coaches Wing (`2` bays, `V = -2.5 to +35.1 m`):** Matching extra-tall **`3.4 m` VIP curtainwall** (`12` wide panes) directly beneath **`ROSS-ADE STADIUM`** roof fascia letters (`Z = +41.2..+42.4 m`).
- **Cambered Roof, Catwalk & Penthouse (`S01, S04, S09, S10`):**
  - Gently barrel-cambered silver standing-seam metal roof (`eaves +41.55 m` at `U = -104.5` & `-74.0`, cresting at `+42.60 m` along `U = -89.2 m`, overhanging `1.5 m` with angled silver soffits on all 4 sides).
  - **`360 ft` (`109.7 m`) Musco LED Light Catwalk (`Z = +43.15 to +44.20 m`):** Continuous steel catwalk & linear array of `~112` Musco LED floodlights mounted along the East roof edge (`U = -77.5 m, V = -77.0 to +32.7 m`; plus `2` legacy compact center floodlight clusters on the upper penthouse roof in `S09`).
  - **Central `Gate K` Penthouse (`Z = +42.4 to +45.14 m`):** Rectangular silver corrugated/Alucobond mechanical & elevator overrun (`U = -102.6 to -86.7 m`, `V = -32.3 to -11.3 m`, `15.9 × 21.0 m`) with louvered east/west side screens.
---

### 3.5 Zone E — 2023 Phase 1 South End Zone Bowl, Concourse Bridge & `Tyler Trent Student Gate` (`Populous, 2023`)
Verified across Sept 1–2, 2023 aerial/ground photos (`S08, S09, S15B–D, S16B`), official 2026 map (`S05`), April 2022 BoT Capital Request PDF, and Populous diagram (`S18D`):
- **Plan Bounds (`V = -83.5 to -122.0 m`, `U = -68.0 to +58.5 m`):** Replaces the pre-2023 open grass hill/temporary bleachers (`S06, S07`) with a permanent dark-steel & concrete bowl completing the lower/mid stadium ring while staying below the `+11.20 m` bottom screen edge of the 2020 Rohrman Board!
- **Seating & Terrace Sub-Zones (`N-to-S` from `V = -83.5 m` field wall up to `+9.50 m` South Concourse Bridge):**
  1. **Lower Marching Band Bench Wedge (`Sections 31–34`, `V = -83.5 to -92.5 m`, `U = -28.0 to +18.5 m`, `Z = +0.95 to +3.80 m`):** `4` flat-arc sections of silver/black metal band benches directly behind the south endzone (`Section 31` label verified on aisle rail in `S16B`), split centrally (`U = -4.75 m`) by a `3.2 m` field-access vomitory ramp.
  2. **Student Safe-Standing / Rail-Seating Sections (`132, 133` [SE] & `136, 137` [SW], `V = -92.5 to -108.5 m`, `Z = +3.80 to +9.50 m`):** `4` angled bowl wedges (`connecting smoothly into East Section 130 and West Section 101`) fitted with black steel continuous drink/lean rails and dark charcoal benches (`S08, S09, S18D`).
  3. **Central Terraced Patio Decks (`Sections 134 & 135`, `U = -18.5 to +9.0 m`, `V = -93.0 to -108.5 m`, `Z = +4.20 to +9.50 m`):** `5` wide stepped concrete social terraces directly beneath the north face of the Rohrman Video Board, equipped with white-topped continuous drink-rail counters (`verified in S15D`) and black picket guardrails.
  4. **SW `Junction Terrace` (`U = -66.0 to -38.0 m, V = -82.0 to -104.0 m, Z = +9.50 m`) & SE `Section 138` (`U = +28.5 to +56.0 m`):** Elevated corner social decks (`high-top black tables & chairs, black steel railings` in `S16B`) bridging the main sideline bowls to the South concourse.
- **South Wraparound Concourse Bridge & Exterior (`V = -108.5 to -120.0 m`, `Z = +9.50 m`, `S09, S15B, S18A`):**
  - Elevated `9.0 m` wide concrete-on-steel concourse deck (`Z = +9.50 m`, `1.1 m` black steel picket guardrail, `0.9 m` buff/dark-steel edge fascia) threading directly around/beneath the **4 columns of the Rohrman Video Board** to provide 360° concourse circulation!
  - Supported over the lower South Plaza (`Z = +1.20 to +2.00 m`) by dark-painted wide-flange steel columns and **red-brick gate/stair piers** (`Gate A & B` at SE corner `UV(+52..+72, -118..-98)` with wide exterior concrete stair rising `+1.6 m -> +9.5 m`; visible in `S15B–C` & `S18A`).
- **`Tyler Trent Student Gate` (`SE Approach`, `UV ≈ (+60.0, -122.0)`, `Z = +2.20 to +6.40 m`, `S15B–C`):**
  - Iconic black-painted structural steel / wrought-iron double-chord arch (`span ~9.2 m`, `crown height ~4.1 m` above `0.9 m` cylindrical cast-concrete end pedestals atop a stepped architectural concrete retaining wall along Wooden Dr), featuring laser-cut Old Gold metal letters **`TYLER TRENT`** — oversized script **`T²`** — **`STUDENT GATE`** (`S15B–C`)!

### 3.6 Zone F — 2023 Northeast `Tiller Tunnel` & `The Rail Yard` (`Between Sections 112 & 113`, `S05, S08, S14A–D, S18B/D`)
- **Exact Location (Correcting Current Asset's SE Error):** Cuts diagonally through the **Northeast curve** (`centered at radial angle +43° from +V toward +U`, i.e., `UV ≈ (+20.5, +44.5)` at field edge out to `UV ≈ (+66.0, +90.0)` at NE berm toward Kozuch; `clear cut width = 15.2 m` between radial concrete cheek walls of `Section 112` and `Section 113`).
- **Field-Level Arched Concrete Portal (`UV ≈ (+26.5, +50.5)`, `Z = 0.00 to +6.20 m`, `S14A–D`):**
  - Recessed `~8.5 m` back from the inner field curve between two sloped board-formed grey concrete wing walls (`Z = +0.95 to +6.20 m` with gridded form-tie dimples and black pipe handrails).
  - Vertical architectural dark-grey concrete portal headwall (`width 9.8 m`, `Z = 0.00 to +6.20 m`) pierced by a **segmental-arch tunnel opening (`width 6.4 m`, `springline +2.9 m`, `crown +4.6 m`, dark double steel gates inside)**, surmounted at `Z = +4.8..+5.9 m` by a `1.8 m` dimensional Old Gold & black **`Motion P`** (`S14C`).
- **`The Rail Yard` Terraced Deck (`Z = +6.20 to +12.80 m`, `S14A–B`):**
  - Directly atop the concrete tunnel barrel between `Sections 112 & 113` sit **`6` horizontal stepped standing/drink-rail terraces** (`width 12.0 m` clear between two `1.6 m` stepped concrete aisles; black steel drink-rail counters & barstools).
- **Upper Concourse Bridge, Boilermaker Special Pad & `TILLER` Signage (`Z = +13.50 to +20.90 m`, `S08, S14A–B`):**
  - At `R ≈ 66–74 m` (`Z = +13.8 m`), an upper concourse deck holds the parked **Boilermaker Special** locomotive pad (`S14B`), spanned overhead at the outer rim (`R = 74.0 m, Z = +16.8 to +18.5 m`) by a black horizontal steel box beam displaying gold **`T U N N E L`** letters (`0.75 m` tall) below **giant freestanding 3D Old Gold block letters `T I L L E R` (`2.40 m` tall × `13.5 m` span, `Z = +18.50 to +20.90 m`)**!
  - Beyond `R = 76 m` (`UV(+54..+74, +78..+98)`), the `7.0 m` wide concrete tunnel ramp emerges through an arched dark-concrete NE berm portal (`S01, S18B`) angled toward Kozuch (`KFPC`).

### 3.7 Zone G — 2020 Rohrman South Video Board (`U_0 = -4.75 m, V = -112.5 m`, `S06, S08, S15A–C`)
- **Screen Dimensions (Official Daktronics Spec):** **`150 ft 4 in` wide × `56 ft 9 in` high (`45.82 m × 17.30 m`)**, `U = -27.66 to +18.16 m`, `V = -112.5 m` (`depth 2.80 m` steel cabinet box), `Z = +11.20 to +28.50 m`.
- **Stepped Upper Crown (`Z = +28.50 to +31.20 m`, `S15A–B`):** Central **`28.5 m` wide × `2.70 m` tall** upper cabinet step (`U = -19.0 to +9.5 m`) topped by **freestanding 3D Old Gold channel letters `P U R D U E` (`2.3 m` tall, `Z = +31.20 to +33.50 m`)** + `2` slender lightning/wind masts.
- **4 Dark Steel Support Columns (`Z = +1.30 to +28.50 m`, `S15A–B`):** Supported on **4 rectangular dark-charcoal steel box columns (`1.6 m × 2.2 m` section)** at **`U = -25.8, -11.2, +1.7, +16.3 m`** (`outer pair aligned near screen edges, inner pair flanking the central concourse stair/vomitory`), connected by a horizontal box girder at `Z = +10.2 to +11.2 m`.
- **Rear South Cladding (`V = -115.3 m`, `S15B`):** Full-height warm dark-charcoal/taupe composite metal rain-screen (`6 × 10` panel grid) featuring stacked metallic silver/gold **`ROHRMAN FIELD`** (`0.9 m`) / **`ROSS-ADE STADIUM`** (`1.6 m`) above a **giant `11.5 m` tall gold-and-white `Motion P`**!

### 3.8 Zone H — 2017 Permanent Musco LED Stadium Lighting (`15 Poles + Catwalk`, `S01, S04, S08, S16A`)
1. **East 11-Column Horizontal Light Truss Bridge (`S04, S08, S16A`):**
   - **11 vertical black-painted round steel columns (`Ø 0.75 m`)** along **`U = +74.6 m`** (immediately behind the East upper bowl parapet, in front of `PAV-E1..E3`), spaced every **`9.80 m`** from **`V = -73.0 m` to `V = +25.0 m`** (`Z = +9.50 m` concourse/grade up to **`Z = +41.80 m`**), braced back to the East bowl rim at `Z = +18.5 m` and carrying a continuous **`109.7 m` (`360 ft`) × `1.8 m` silver/galvanized horizontal triangular/box truss** lined with `~112` Musco LED fixtures aimed SW/W onto Rohrman Field!
2. **West Pavilion `360 ft` Roof Catwalk (`S04, S09, S16A`):**
   - Matching **`109.7 m` (`360 ft`)** linear Musco LED fixture bar along `U = -77.5 m, V = -77.0 to +32.7 m, Z = +43.15..+44.20 m`.
3. **4 Standalone Tapered Corner Monopoles (Exact 2018 LiDAR Coordinates `S04`):**
   - **`POLE-NW`:** `local (-83.5, +39.5)` / `UV (-70.4, +60.0)`, base `Z = +9.5 m`, top **`Z = +41.88 m`** (`2-tier LED crossarm rack`).
   - **`POLE-NE`:** `local (+44.3, +74.2)` / `UV (+62.2, +60.0)`, base `Z = +9.5 m`, top **`Z = +41.85 m`**.
   - **`POLE-SW`:** `local (-44.5, -123.3)` / `UV (-75.2, -107.2)`, base `Z = +3.5 m`, top **`Z = +46.54 m`** (`3-tier LED rack`).
   - **`POLE-SE`:** `local (+96.6, -85.6)` / `UV (+70.8, -108.0)`, base `Z = +2.2 m`, top **`Z = +46.54 m`**.

---

## 4. Defining Architectural Profiles & Depths

| Element | Measured Depth / Profile | Sources |
| :--- | :--- | :--- |
| **West Pavilion `Gate K` Tower Projection** | **`4.63 m`** west of main `U = -104.47 m` wall (`twin 3.2 m piers, 1.1 m curtainwall recess`) | `S01b, S10, S20` |
| **West Pavilion N/S Street Colonnade Recess** | **`2.40 m`** deep loggia behind `2 × Ø 0.85 m` silver columns (`Z = +9.0..+24.8 m`) | `S10, S11` |
| **West Pavilion East `F02` Club Terrace Recess** | **`4.50 m`** open covered seating recess beneath `F03` floor slab (`Z = +20.35..+24.80 m`) | `S12, S16C–D` |
| **West Pavilion `F03` Club & `F06` Press Setback** | **`1.20–1.40 m`** glass setback behind silver Alucobond spandrel plane (`F04/F05` recessed `0.25 m`) | `S12, S16D` |
| **West Pavilion Cambered Roof Overhang** | **`1.50 m`** perimeter eave overhang (`0.45 m` fascia + sloped silver metal soffit) | `S10, S11, S16D` |
| **Brick Wall Limestone Stringcourses & Coping** | **`0.06 m`** proud (`0.35–0.45 m` tall precast buff limestone bands & concourse pavilion copings) | `S10, S11, S17` |
| **Pavilion Curtainwall & Suite Mullions** | **`0.075 m` wide × `0.12 m` deep** (`silver structural verticals at 6.1 m; dark bronze/black sub-grid`) | `S10, S12, S16D` |
| **Tiller Tunnel Concrete Portal & Wing Walls** | **`0.65 m`** thick board-formed concrete walls; arch recessed `8.5 m` from inner field curb | `S14A–D` |
| **Rohrman Video Board Cabinet & Columns** | **`2.80 m`** cabinet depth; `4` columns `1.6 m (U) × 2.2 m (V)` rising through `+9.5 m` concourse | `S15A–B` |

---

## 5. Multi-View Material & Color Palette

Cross-referenced across sunlit nadir orthophotos (`S01, S03`), daylight aerials (`S06, S08`), overcast/clear Smoot architectural photos (`S10–S12`), dusk (`S16C`), and night LED illumination (`S16A`):

| Material Zone | Visual Appearance Across Lighting | Base Hex (sRGB) | Roughness | Metallic | Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Purdue Red Brick (`Pavilion F01–F03, 9 Pavilions, STDM1–4`)** | Warm medium-red wirecut/modular brick (NOT orange or pink) | `#8E4337` | `0.82` | `0.00` | Subtle course variation (`±6%` value). |
| **Dark Charcoal Accent Brick (`Pavilion bands`)** | Deep manganese/charcoal brick bands (`2` courses groups on N/S/W piers) | `#383536` | `0.85` | `0.00` | Framed by buff limestone (`S10, S11`). |
| **Indiana Buff Limestone (`Copings, sills, lintels`)** | Pale warm cream-grey precast/cut stone | `#CFC8BA` | `0.72` | `0.00` | Caps all 9 concourse brick pavilions & Pavilion brick zones. |
| **Silver Alucobond Metal Panels (`Pavilion F04–Roof, Penthouse`)** | Crisp satin anodized silver-grey aluminum composite cassettes (`cool blue-silver in shade, bright silver in sun`) | `#B4B9C0` | `0.34` | `0.65` | `0.03 m` dark reveal joints (`1.5 × 3.0 m` module). |
| **Bowl Concrete (`Treads, risers, vomitories, Tiller Tunnel`)** | Weathered medium warm grey cast concrete (`darker `#56585C` architectural board-formed concrete on Tiller Tunnel portal` `S14C`) | `#9B9993` / `#56585C` | `0.86` | `0.00` | Avoid pure white `#E8E8E8` (caused current asset washout!). |
| **Structural Steel & Rohrman Rear Cladding** | Matte charcoal-black painted steel (`#232528`) for upper-bowl bents, 11 East light poles, & Tyler Trent Gate; warm dark bronze-taupe (`#363432`) for Rohrman Board rear panels (`S15B`) | `#232528` / `#363432` | `0.48` | `0.45` | |
| **Purdue Old Gold (`Signage, Motion P, W Club/Upper Seats`)** | Rich metallic/satin Boilermaker Gold (`NOT neon yellow`; yellow `#F5C400` is used ONLY on the 2 goalposts!) | `#CEB888` / `#C4A462` | `0.38` | `0.55` | Dimensional 3D channel letters on Pavilion, N rim, Rohrman, & `TILLER`. |
| **Bowl Seating (`Lower Silver vs Upper Slate/Gold`)** | Lower bowl brushed aluminum (`#B8BDC2`, roughness `0.42`, metallic `0.60`) + black `PURDUE` north blocks (`#222426`); Upper bowl dark slate-blue/charcoal (`#363D47`, roughness `0.58`) + West central gold (`#C8AE6A`) | See left | `0.42–0.58` | `0.0–0.6` | Instant aerial realism (`S06, S08, S16C`). |
| **Pavilion Architectural Glazing (`East & West`)** | Medium neutral grey-green low-E glass (`transmission ~0.35`, `IOR 1.52`, subtle reflection over `+3200 K` lit cream interior ceilings/columns `S16C, S19`) | `#3B4A4E` | `0.08` | `0.10` | Dark bronze-black mullions (`#26282B`). |
| **Tensile Canopy PTFE Membrane (`Gates F & G`)** | Bright architectural off-white tensioned fabric | `#ECEBE6` | `0.55` | `0.00` | `4` vaulted cones at North Gates (`S06`). |
| **Rohrman Field Bermuda Turf** | Alternating `5-yd` deep/medium athletic turf (`#2E5E24` / `#386E2B`) + black endzones (`#1E2022`) + crisp white lines (`#F0F0EC`) | `#336628` | `0.88` | `0.00` | |

---

## 6. Construction Brief for Builder Agent

1. **Build Everything in `(U, V)` Then Transform by `-15.19°` into `(X, Y)`:** Construct the field (`centered at U_0 = -4.75, V_50 = -22.22`), radial/sideline horseshoe bowl (`R_inner = 33.69 m` around `(-4.75, +19.86)`), West Pavilion (`U[-104.47..-74.05], V[-81.85..+40.73]`), 2023 South End Zone, NE `Tiller Tunnel` (`+43°` cut between `Sections 112–113`), Rohrman Board, 9 concourse brick pavilions, and 15 Musco light poles in clean orthogonal/polar `(U, V)` coordinates, and apply the single rigid rotation `(X, Y) = (U cos 15.19° - V sin 15.19°, U sin 15.19° + V cos 15.19°)` into `Asset_ross_ade`.
2. **Enforce `Z >= 0.000 m` & Tight Rotated Embankment Skirt:** Set field sidelines at `Z = 0.000 m` (`crown +0.06 m`), clamp all column/wall bases to `>= 0.000 m`, and sculpt a stadium-aligned grass/concrete hillside berm around the sunken lower bowl (`+9.5 m` W/N/NE tapering to `+1.2 m` S/SE, feathering cleanly down to `Z = 0.000 m` within `12–16 m` of the outer concourse/Beering curb — deleting the old `225 × 305 m` unrotated pink slab!).
3. **Single Continuous Bowl + Exposed Black Steel Under-Framing:** Model the `30` horseshoe sections as one continuous profile split only by the `+9.50 m` cross-aisle (`22` vomitory portals), with open black steel radial bents & X-bracing under the upper bowl (`+9.50 to +18.50 m`) visible from W, N, NE, and E (`S06, S17`).
4. **Object-Count & Mesh Discipline:** Keep object count compact (`~120–250` well-organized mesh objects inside `Asset_ross_ade` rather than `2,118` tiny loose strips!) by batching stepped seating rows, mullions, railings, and 320 light fixtures per zone via clean array/bmesh builders with proper normals and bevels.

---

## 7. Explicit Gap & Era-Conflict Register

1. **Gap G1 — Close Eye-Level Street Photos Beneath 2023 South Concourse Bridge (`Gates A & B`) & Lower East Wooden Dr Retaining Wall:**
   - *Status:* Post-Sept-2023 aerials (`S08, S09`) and ground shots (`S15B–C`) verify the Rohrman Board's 4 columns, rear `Motion P` cladding, `+9.50 m` concourse bridge, red-brick corner gate piers, and `Tyler Trent Student Gate`, while Populous's design study (`S18A`, explicitly labeled `[DESIGN STUDY]`) shows the exact SE brick-cheek grand stair and Gate A/B ticket portals. However, fine ground-level door/turnstile counts and roll-up shutter spacing directly underneath the `+9.50 m` south bridge and along the lower East Wooden Dr wall (`PAV-E2/E3` street base) are partially shadowed/foreshortened in aerials (`confidence: medium-high on massing/materials, medium on exact ground door count`).
2. **Gap G2 — Exterior NE Portal Mouth of `Tiller Tunnel` at Kozuch Berm (`UV ≈ (+66, +90)`):**
   - *Status:* The Feb 2023 orthophoto (`S01`) captures the exact trench alignment and width (`7.0 m`), `S14A–D` fully verify the field-side portal & `Rail Yard`, and `S18B` (`[DESIGN STUDY]`) shows the arched dark-concrete exterior portal & wing walls in the NE berm; no post-Sept-2023 close ground photo from the restricted team-only Kozuch lawn into that outer tunnel mouth was publicly posted (`massing & alignment verified; decorative gold stripes inside outer wing walls remain design-study level`).
3. **Era-Conflict Resolution Summary:**
   - `S04` (2018 LiDAR) and `S06` (2021 Commons aerial) pre-date the 2023 South End Zone & Tiller Tunnel; use them for unchanged main horseshoe bowl, West Pavilion, concourse pavilions, and 15 Musco light poles, and use `S05, S08, S09, S14, S15, S16B` (2023–2026) for the South End Zone, Rohrman Board, Tyler Trent Gate, and Tiller Tunnel. Do **not** include the neighboring June 2024 `RAD` building (`FID 216`, `S18C/S20`) inside `ross_ade.blend`.
