# Second-Pass Exterior Architectural Dossier — Sigma Phi Epsilon (`massing_house_301841250_d63b09a`)

## 1. Identity, Reference Date, Historical Evolution & Site Boundaries

### 1.1 Canonical Building Identity & Crosswalk

| Field | Value | Source / Verification |
|---|---|---|
| **Building ID** | `massing_house_301841250_d63b09a` | `modular/manifest.json`, `audit/second_pass_rossen_next30/buildings.json` (Rank 112) |
| **Canonical Name** | Sigma Phi Epsilon — Indiana Alpha Chapter House | Official chapter portal (`purdue.sigep.org`), Purdue Campus GIS `FID 699` |
| **Historic / Interim Names** | Sigma Phi Epsilon Chapter House (1917–2016, 2023–present); Kappa Delta Sorority interim leased residence (ca. 2020–May 2023) | `campaign_spring_2022.pdf` p. 1; `news_fall_2023.pdf` p. 6 (`S09`) |
| **Street Address** | **690 Waldron Street** (also indexed as 690 N Waldron St), West Lafayette, IN 47906 | Tippecanoe County Assessor Layer 68/80 (`PIN 164017000147`); OSM `addr:housenumber=690` |
| **True Corner Location** | **Southeast (SE) corner** of W Stadium Avenue (north) and N Waldron Street (west) | Verified on georeferenced IGIO orthophotos (`S12`–`S16`) and 1951 Sanborn Sheet 68 (`S17`). *(Note: `purdue.sigep.org/about/` contains a colloquial text typo stating "NE corner"; Cary Quadrangle South occupies the north side of W Stadium Ave.)* |
| **Research Mode** | `exterior_only` | `audit/second_pass_rossen_next30/buildings.json` |
| **Target Reference Date** | **December 30, 2025** (completed 2023–Jan 2026 *A New Beginning* renovation exterior state) | Anchored by leaf-off winter drone oblique `S01` (`2025-12-30`) and post-Phase III daylight view `S02` (`ca. Aug 2025`) |
| **OSM Footprint** | `way/301841250` (`building=school` generic tag; 21 unique vertices `v00`–`v20`, planar area `546.87 m²`, perimeter `125.35 m`) | `osm_way_301841250.json` (`EV1`) |
| **Purdue Campus GIS** | `FID 699`, `BLDG_ABBR = SOSFE`, `BUILDING_1 = 6970`, `Elevation = 622 ft`, planar area `538.13 m²` (`IoU = 0.9116` vs OSM) | Purdue ArcGIS `BuildingShapesZip4` FeatureServer |
| **County Assessor Parcel** | `79-07-19-126-004.000-026` (`PIN 164017000147`, Sketch `Record 92427567`), Lots 16, 17, 18 & 19, Block 2, University Park 3rd Addition; `Year_Built = 1917`, `ClassCode = 699`, `FinishLivingArea = 19,704 sq ft` (`22,339 sq ft` gross renovated area per CMr) | Tippecanoe County WFS MapServer Layers 37, 58, 68, 80; Larson-Danielson portfolio (`S05`) |
| **Asset Coordinate Frame** | Campus world metres (`+X` East, `+Y` North, `+Z` Up; `placement_transform = identity` in `modular/manifest.json`); local tangent conversion `x = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `y = (lat - 40.4274) * 111040.0` | `modular/manifest.json`, `build_massing_house_301841250_d63b09a.py` |
| **Vertical Reference Datum** | **`Z_REF = 191.620 m NAVD88` (`628.67 ftUS`)** = `Z_local = 0.00 m` (median Class 2 bare-earth ground across upper west lawn terrace, south slot, and east rear alley) | 2018 Indiana Statewide USGS 3DEP QL2 LiDAR (`LIDAR_JSON`, `EV1`) |

### 1.2 Architectural & Construction Chronology

1. **1916–1917 Original English-Revival Chapter House (`Mass A`, `Mass B`, `Mass C`):**
   Following the February 15, 1916 fire that destroyed Indiana Alpha's rented frame house at 102 Thornell Street, alumni incorporated on March 25, 1916 to build a permanent brick chapter house on Lots 17–19 at 690 Waldron Street, occupied in Autumn 1917 (`avc_history.html`). Brother W. W. Winslow donated **110,000 wire-cut clay tapestry bricks** from **Brazil, Indiana** (hand-loaded onto flatcars by undergraduate brothers during a clay-workers' strike). Designed in an imposing **English Revival / Tudor–Jacobethan** idiom, the 1917 house (`2.5 stories + full walkout/daylight basement`, labeled `FRAT HO / 2 1/2 B` with non-combustible tile roof symbol `o` on 1951 Sanborn Sheet 68, `S17`) comprises:
   - **`Mass A` (1917 Main H-/U-Court Block):** Symmetrical twin projecting West cross-gable wings (`NW Gable` and `SW Gable`) with **clipped jerkinhead peaks**, **half-timbered cream stucco aprons**, and **deep dark-umber bargeboards on curved timber brackets**, flanking a recessed central court containing a projecting **1-story brick Entrance Porch/Veranda** (crenellated/coped brick parapet with Indiana limestone lozenge inlays, stone ball finials, and carved `ΣΦΕ` tablet), a **2nd-floor recessed 3-bay Loggia** sheltered by a bracketed **clay-tile pent hood**, and a **3rd-floor 6-light shed dormer** on the steep (`45.4°`) West clay-tile roof slope.
   - **`Mass B` (1917 1-Story North Sunroom & 2F Balcony):** Original 1-story brick sunroom projecting north toward W Stadium Avenue (`labeled '1'` on 1951 Sanborn `S17`), topped by a flat roof deck with black wrought-iron balcony guardrail (`S06`, `S01`), opening north/west onto a **Walled North Patio**.
   - **`Mass C` (1917 East Rear Jerkinhead Gable Wing):** Projecting 2.5-story brick cross-gable wing extending `3.29 m` east toward the rear alley (`e16`–`e18`), mirroring the West cross-gables with a clipped jerkinhead clay-tile roof and heavy curved eaves brackets (`S10a`, `S14`).

2. **Post-1951 South Cruciform Addition (`Mass D`, ca. late 1950s–1960s):**
   1951 Sanborn Sheet 68 (`S17`) proves Lot 16 (`Y ≈ 372.1–388.6 m`) immediately south of the 1917 block was still **vacant** in 1951. Between 1952 and ca. 1968, the chapter erected **`Mass D`**, a 3-story brick dormitory and dining wing extending `15.32 m` south (`Y = 391.80 -> 376.47 m`). Built in a slightly warmer **buff-tan/light-brown wire-cut brick** (`M4`) with a lower main ridge (`+11.12 m` matching the 1917 cross-gable ridges rather than the `+13.05 m` 1917 main ridge), `Mass D` has a cruciform footprint: a flush West dormitory wing (`e07`) carrying a **2-bay low-slope West shed dormer**, a narrower **1-bay South Gable Stem** (`e09`–`e11`) with a central exterior buff-brick chimney (`+12.77 m`), and a 2-story low-slope **East Arm** (`e12`–`e14`). Through February 2023 (`S12`–`S15`), `Mass D`'s main slopes and shed dormer wore weathered **pale-green** roofing with an exposed central ladder/walkway, visually distinct from the 1917 red clay tile.

3. **2023–January 2026 Three-Phase Comprehensive Renovation (*"A New Beginning"*):**
   Designed by **Scholer Corporation** and project architect **Stephen Goffinet ’80** and built by **Larson-Danielson Construction Co.** (Tim Larson ’77 & Terry Larson ’80, CMr; `22,339 sq ft`, `$2.1M+` alumni campaign / `$2.7M` total, `65-bed` capacity), construction proceeded in three occupied phases that define the **December 30, 2025 target exterior state**:
   - **Summer 2023 – August 2024 (Phase I — Roof, Flashing, Sprinkler Main & 3F):** Repaired/restored the 1917 red clay barrel-tile roof and **completely reroofed `Mass D` (South Addition)**, replacing its green roof with **matching red clay barrel tile** on the pitched slopes, **dark-red standing-seam metal** (`M7`) on the 2-bay West shed dormer roof, and **4 rectangular metal ridge vents** along the `Mass D` spine (`S01`, `EV2`). Concurrently, the **obsolete 1917 central interior brick chimney** (`X = -323.5, Y = 392.8`, present in 2018 LiDAR and 2023 ortho `S12`) was **removed above the roofline** and tiled over (`S01`). A new municipal fire-sprinkler main was trenched south from W Stadium Avenue into the North elevation (`2024-07-02` City MOT memo `S11b`), adding a Fire Department Connection (FDC) on the north side.
   - **Summer 2024 – Spring 2025 (Phase II — 2F & Upper Fenestration):** Replaced all 2nd-floor, 3rd-floor, gable, and dormer windows with **matte dark architectural bronze (`#302F34`) aluminum-clad Pella multi-pane casement/mulled units** (`S05` Nov 2024 shows F2/F3 bronze while F1 was still white; `S08` Spring 2025 confirms F1 remained white through April 2025).
   - **Summer 2025 – January 2026 (Phase III — 1F, Basement & Elevator):** Replaced all remaining **1st-floor exterior windows** on both the 1917 Main Block and `Mass D` with matching **dark-bronze Pella units** (`verified complete in S02 Aug 2025 and S01 Dec 30, 2025`), leaving **only the two recessed basement walkout French door pairs** in the NW sunken terrace painted white (`S01`). Added an interior ground-level-entry elevator and completed interior modernization.

### 1.3 Parcel Boundaries & Strict Neighbor Exclusions

| Boundary | Coordinate Limit (Campus m) | Adjacent Feature & Mandatory Exclusion Rule |
|---|---|---|
| **North** | `Y ≤ 427.5 m` (Patio wall at `Y = 426.5 m`; Stadium sidewalk at `Y = 428–434 m`) | W Stadium Avenue roadway (`Y = 436–448 m`) and **Cary Quadrangle South** (`massing_cary_quadrangle_south_cqs_7ee2283`) across the street — **strictly exclude**. |
| **West** | Building + porch/sunken patio `X ≥ -334.6 m`; terraced front lawn & steps to `X = -353.0 m` | N Waldron Street curb/roadway (`X = -354 to -362 m`, grade `-1.52 m` below `Z_REF`) and Beta Upsilon Chi / Theta parking across Waldron — **do not extend past Waldron sidewalk edge**. |
| **South** | Parcel line `Y ≈ 373.4 m` (`South Stem wall e10` at `Y = 376.47 m`) | Narrow `~4.5 m` grassy/paved slot (`Z_rel = +0.01 m`) separating 690 Waldron from **Acacia Fraternity (`608 Waldron`, `massing_house_301841251_8a9a05b`)**, whose 3-story flat-roofed North Tower begins at `Y ≈ 372.0 m` (`S01`, `S11a`, `S12`) — **strictly exclude**. |
| **East** | Building `e17` at `X = -312.11 m`; rear parking apron to `X ≈ -307.5 m` | 12-ft public N–S alley (`X ≈ -307.5 to -303.5 m`, grade `-0.06 m`) and **Waldron Square Apartments (`629 University`) / `607 University`** parking stalls east of the alley (`S16`) — **strictly exclude**. |

### 1.4 Footprint Reconciliation: OSM `way/301841250` vs True As-Built Subvolumes (`EV1`)

Registration of the 21-vertex OSM polygon (`way/301841250`, cyan in `EV1` and `zoom_ortho_osm_registration.jpg`) against true-nadir 2018 IGIO orthophotography (`S13`), 3-inch 2013/2023 IGIO orthophotos (`S14`, `S12`), Tippecanoe County Assessor Sketch `Record 92427567` (`Layer 37`), and the 2018 3DEP QL2 LiDAR DSM (`EV1`) establishes two critical geometric facts:

1. **Where OSM `301841250` Is Accurate (`±0.25–0.45 m`):** All 21 vertices (`v00`–`v20`) faithfully trace the **2.5- to 3-story main masonry wall perimeter** of `Mass A` (`1917 Main Block`), `Mass C` (`East Jerkinhead Gable Wing`), and `Mass D` (`South Cruciform Addition`), including the recessed central loggia wall (`v02`–`v04` at `X = -327.60 m`), the stepped South Addition West wall (`v07`–`v08` at `X = -326.52 m` and `v09`–`v10` at `X = -322.49 m`), and the stepped East wall (`v11`–`v20`).
2. **Four Attached Lower Subvolumes OMITTED by OSM `301841250` (and therefore wrongly missing or mis-extruded in First Pass):**
   - **Subvolume `A-Porch` (1-Story Projecting West Brick Veranda & Stepped Terrace):** Spans `Y = 400.45 to 408.22 m` (matching `v04`–`v02`), projecting **west** from the recessed loggia wall `X = -327.60 m` out to `X = -331.50 m` (main porch parapet, `3.90 m` projection, `Assessor FID 160694 = 35.01 m²`), plus lower stepped brick cheek walls and 6 central brick risers extending west to `X = -334.2 m` (`EV1`, `S01`, `S07`).
   - **Subvolume `A-BsmtWalkout` (NW Sunken Walkout Basement Terrace & Retaining Wall):** Spans `Y = 408.5 to 416.6 m`, `X = -334.5 to -330.62 m` (`Assessor FID 160693 = 31.20 m²`), immediately west of `e00` (`v00`–`v01`), enclosed by a low brick parapet wall (`Z_rel ≈ +0.85 m`) with sunken paving at `Z_rel ≈ -1.65 m` serving the two white double French basement doors (`S01`).
   - **Subvolume `Mass B` (1-Story North Brick Sunroom & 2nd-Floor Balcony):** Projects **`3.87 m` north** of `e20` (`Y = 416.68 to 420.55 m`) across `X = -327.80 to -320.00 m` (`~7.80 m × 3.87 m = 30.2 m²`; documented on 1951 Sanborn `S17`, Assessor `FID 160697`, 2018 LiDAR `Z_deck = +4.20 m`, `S06`, `S01`).
   - **Subvolume `B-Patio` (Walled North Patio):** Encloses `Y = 416.68 to 426.50 m`, `X = -328.0 to -316.5 m` (`Assessor FID 160696 = 82.46 m²`) north and east of `Mass B`, paved at `Z_rel ≈ +0.80 m` and bounded by a red-brick and wrought-iron wall (`Z_rel = +1.95 m`) with west brick steps (`S06`, `S01`, `S14`).

#### Complete OSM `way/301841250` Clockwise Edge & Subvolume Schedule (`v00` = NW Main Corner)

| Edge | Start → End Vertex | Campus `(X1, Y1)` → `(X2, Y2)` (m) | Length (m) | Outward Normal | Architectural Subvolume & Wall Role |
|---|---|---|---:|---|---|
| `e00` | `v00 → v01` | `(-330.626, 416.678) → (-330.617, 408.216)` | `8.461` | West (`269.9°`) | `Mass A` NW Cross-Gable Wing — West principal face |
| `e01` | `v01 → v02` | `(-330.617, 408.216) → (-327.606, 408.227)` | `3.011` | South (`179.8°`) | `Mass A` NW Cross-Gable Wing — South return into central veranda/loggia |
| `e02` | `v02 → v03` | `(-327.606, 408.227) → (-327.598, 404.308)` | `3.920` | West (`269.9°`) | `Mass A` Recessed Central Court (north half) — rear wall of 1F Porch & 2F Loggia |
| `e03` | `v03 → v04` | `(-327.598, 404.308) → (-327.589, 400.455)` | `3.853` | West (`269.9°`) | `Mass A` Recessed Central Court (south half; `e02+e03 = 7.773 m` continuous wall) |
| `e04` | `v04 → v05` | `(-327.589, 400.455) → (-330.549, 400.444)` | `2.960` | North (`359.8°`) | `Mass A` SW Cross-Gable Wing — North return into central veranda/loggia |
| `e05` | `v05 → v06` | `(-330.549, 400.444) → (-330.524, 391.794)` | `8.650` | West (`269.8°`) | `Mass A` SW Cross-Gable Wing — West principal face |
| `e06` | `v06 → v07` | `(-330.524, 391.794) → (-326.529, 391.805)` | `3.995` | South (`179.8°`) | `Mass A` SW Cross-Gable Wing — South return (`3.995 m` step back to `Mass D`) |
| `e07` | `v07 → v08` | `(-326.529, 391.805) → (-326.504, 380.956)` | `10.849` | West (`269.9°`) | `Mass D` South Addition — Main West dormitory wall (N bay + 2-bay shed dormer) |
| `e08` | `v08 → v09` | `(-326.504, 380.956) → (-322.492, 380.967)` | `4.012` | South (`179.8°`) | `Mass D` South Addition — West Wing South return (`4.012 m` step back to Stem) |
| `e09` | `v09 → v10` | `(-322.492, 380.967) → (-322.484, 376.470)` | `4.497` | West (`269.9°`) | `Mass D` South Stem — Recessed West wall |
| `e10` | `v10 → v11` | `(-322.484, 376.470) → (-316.208, 376.481)` | `6.276` | South (`179.9°`) | `Mass D` South Stem — South Gable end facing 608 Waldron + central chimney |
| `e11` | `v11 → v12` | `(-316.208, 376.481) → (-316.225, 380.956)` | `4.475` | East (`89.8°`) | `Mass D` South Stem — East wall |
| `e12` | `v12 → v13` | `(-316.225, 380.956) → (-313.443, 380.967)` | `2.782` | South (`179.8°`) | `Mass D` East Low-Slope Arm — South return |
| `e13` | `v13 → v14` | `(-313.443, 380.967) → (-313.460, 385.542)` | `4.575` | East (`89.8°`) | `Mass D` East Low-Slope Arm — East alley face |
| `e14` | `v14 → v15` | `(-313.460, 385.542) → (-314.486, 385.542)` | `1.026` | North (`0.0°`) | `Mass D` East Low-Slope Arm — North jog (`1.026 m` step inward) |
| `e15` | `v15 → v16` | `(-314.486, 385.542) → (-314.503, 391.638)` | `6.096` | East (`89.8°`) | `Mass D` Northeast hyphen — Recessed East alley wall |
| `e16` | `v16 → v17` | `(-314.503, 391.638) → (-312.112, 391.638)` | `2.392` | South (`180.0°`) | `Mass C` 1917 East Gable Wing — South return (`projects 2.39 m east of e15`) |
| `e17` | `v17 → v18` | `(-312.112, 391.638) → (-312.128, 400.632)` | `8.994` | East (`89.9°`) | `Mass C` 1917 East Jerkinhead Gable Wing — East alley gable face |
| `e18` | `v18 → v19` | `(-312.128, 400.632) → (-315.402, 400.632)` | `3.274` | North (`0.0°`) | `Mass C` 1917 East Gable Wing — North return (`steps 3.274 m back to main E wall`) |
| `e19` | `v19 → v20` | `(-315.402, 400.632) → (-315.436, 416.700)` | `16.068` | East (`89.9°`) | `Mass A` 1917 Main Block — North-East rear alley wall |
| `e20` | `v20 → v00` | `(-315.436, 416.700) → (-330.626, 416.678)` | `15.190` | North (`359.9°`) | `Mass A` 1917 Main Block — North 3-story wall (partly behind `Mass B` Sunroom) |

---

## 2. Exterior Walk & Multi-Viewpoint Synthesis (`VP01`–`VP15`)

Fifteen genuinely distinct camera positions (`viewpoint_log.json`) surround the property across drone, terrestrial daylight/nighttime, neighbor-site telephoto, municipal oblique, and multi-epoch 3-inch/6-inch aerial orthophotography:

1. **West Principal Frontage along N Waldron Street (`VP01`/`S01`, `VP02`/`S02`, `VP03`/`S03`, `VP04`/`S04`, `VP05`/`S05`, `VP07`/`S07`, `VP08`/`S08`, `VP09`/`S09`):**
   - From N Waldron Street (`Z_rel = -1.52 m`), a continuous low brown-brick retaining wall runs along the sidewalk (`S01`). Opposite the central entrance (`Y ≈ 401 m`), **7 concrete sidewalk steps** flanked by square brick piers with limestone caps and post lanterns rise onto a gently curving red-brick walkway (`width ~2.4 m`) across the terraced lawn (`Z_rel = +0.01 m`), passing the **sand volleyball court** (`~16.5 m N–S × 9.2 m E–W`, `Z_rel = -0.02 m`) on the south lawn (`S01`, `S05`, `S12`).
   - `S01` (Dec 30, 2025 leaf-off drone) and `S02` (Aug 2025 clear-sky daylight) together resolve **100% of the West facade (`50 m` total N–S span from `Y = 426.5 m` to `376.5 m`)** in its completed post-Phase III state: the Walled North Patio and 1-story Sunroom (`Mass B`) at left; the NW Cross-Gable Wing (`e00`) with its sunken basement walkout terrace (`2 white double French doors`), `2×2` dark-bronze casement bays on F1/F2, and `4-unit` half-timbered clipped-gable ribbon on F3; the central 1F Brick Veranda (`A-Porch`), 2F 3-bay Loggia behind wrought-iron railings, curved-bracket clay-tile pent canopy, and 3F `6-light` shed dormer (`WD1`); the symmetrical SW Cross-Gable Wing (`e05`); and the 3-story South Addition (`Mass D`) with its northern `1×2` bay, central `2×3` mulled bays beneath the dark-red standing-seam shed dormer (`WD2`), and recessed South Stem (`e09`) `1×2` + `3F` attic bay (`confirmed lit in S03`).
   - Close-ups `S07`, `S08`, and `S09` resolve millimeter-scale masonry bond, limestone diamond inlays, stone ball finials, the `ΣΦΕ` limestone tablet, and the recessed **crimson-red 8-light double entrance doors** (`S09`).

2. **Northwest Corner & North W Stadium Avenue Frontage (`VP06`/`S06`, `VP01`/`S01`, `VP12`/`S11b`, `VP14`/`S13`, `VP15`/`S14`):**
   - `S06` looks SE from the Stadium/Waldron lawn corner, directly resolving the West wall of the **1-story North Sunroom (`Mass B`)** with its paired window, limestone parapet coping, 2F black iron balcony railing, 6 brick steps at the NW corner leading up to the **Walled North Patio**, the tall exterior **North red-brick chimney** (`Z = +12.02 m` with stone neck band and twin metal flue caps), two 2F windows and one 1F window on the western segment of `e20`, and the **1-bay North-facing side shed dormer (`NWD1`)** on the NW Gable's north roof slope.
   - Overhead 3-inch orthophoto `S14` and municipal oblique `S11b` resolve the full **Walled North Patio** (`X = -328.0 to -316.5 m, Y = 416.7 to 426.5 m`), the two **North hip-slope clay-tile dormers (`ND1`, `ND2`)** on `Mass A`, and the July 2024 fire-sprinkler main trench entering from W Stadium Avenue. Interior gallery view `DSC03170.JPG` (looking north out of `Mass B`) confirms the Sunroom's North wall carries a wide **3-unit mulled window bank** overlooking the patio.

3. **East Rear Alley Frontage (`VP10`/`S10a`, `VP13`/`S12`, `VP14`/`S13`, `VP15`/`S14`):**
   - Diagonal head-in asphalt/concrete parking lines the west side of the 12-ft public alley along `e11`–`e19` (`S12`, `S14`, `S16`).
   - Archival alley photograph `S10a` (looking NNW up the alley toward Cary Quad South, ca. 1948–1952) directly shows **`Mass C` (`e17` East Jerkinhead Gable Wing)** and the adjacent 1917 East wall (`e19`): `Mass C` duplicates the West cross-gables' clipped jerkinhead clay-tile roof, deep eaves with heavy curved brackets, 3F gable windows, and 2F/1F multi-pane windows, while an exterior iron fire-escape stair descended along the adjacent brick wall.
   - `S14` (2013 3-inch ortho) and `S12` (2023 3-inch ortho) confirm `Mass C`'s clipped gable roof, a small flat mechanical/skylight curb on `Mass C`'s south roof slope, a wide **East clay-tile shed dormer (`ED1`)** centered on `Mass A`'s east slope (`Y ≈ 402.5–411.0 m`), and `Mass D`'s low-slope **East Arm (`e12`–`e14`, `Z = +8.45 to +9.40 m`)**. Because no contemporary post-1951 public street-view car has traversed the private/service alley close enough without tree/vehicle occlusion, exact post-2024 1F/2F window counts on `e11`–`e19` are conservatively separated into observed vs unverified in Section 3 and Section 8.

4. **South Boundary & Return Faces toward 608 Waldron (`VP11`/`S11a`, `VP03`/`S03`, `VP13`/`S12`):**
   - Telephoto crop `S11a` (Summer 2024 daylight looking NNE past Acacia's North Tower) cleanly resolves `Mass A`'s **SW Gable South return (`e06 = v06–v07`, `3.995 m` wide)**: a **`2×2` grid of single casement windows** (two on F2, two on F1) beneath a heavy curved corner bracket and clipped gable bargeboard (`also confirmed lit in S03`).
   - Slight-oblique 3-inch leaf-off orthophoto `S12` (Feb 2023) resolves `Mass D`'s **South Gable end (`e10 = v10–v11`, `6.276 m` wide)**: a buff-tan brick gable wall split down its centerline by the projecting **exterior buff-brick South Chimney stack** (`X = -319.4, Y = 376.6, Z = +12.77 m` with limestone cap; upper stack also visible in `S01`, `S02`, `S05`).


---

## 3. Wing-by-Wing, Face-by-Face, Floor-by-Floor Opening Schedules

All bay positions `d` are measured horizontally along each wall from its stated reproducible starting corner. All elevations `Z` are in metres relative to **`Z_REF = 191.620 m NAVD88` (`Z = 0.00 m`)**. Every opening's epistemic status is explicitly labeled **`Observed`** (directly resolved in photography), **`Measured`** (plan/elevation coordinates from LiDAR + georeferenced 3-inch orthos), **`Estimated`** (photogrammetric proportion from brick courses / LiDAR tie points), or **`Unknown / Unverified`**.

### 3.1 `Mass B` — 1-Story North Brick Sunroom & 2F Balcony (Omitted from OSM `301841250`)
*Footprint:* `X = -327.80 to -320.00 m` (`7.80 m` E–W) × `Y = 416.68 to 420.55 m` (`3.87 m` N–S); flat roof deck `Z = +4.20 m`, limestone coping `Z = +4.45 m`, wrought-iron balcony guardrail top `Z = +5.15 m`.

| Face & Span | Level | Count & Type | Center Position `d` | Opening `W × H` (m) | Sill → Head `Z` (m) | Frame / Glazing / Trim (Dec 2025 State) | Evidence & Confidence |
|---|---|---|---|---|---|---|---|
| **West Wall** (`X = -327.80`, N→S from `Y = 420.55`, `3.87 m`) | `1F` | **1 paired mulled window** (`2-unit`) | `d ≈ 1.95 m` (`Y ≈ 418.6 m`) | `2.10 × 1.55` | `+1.25 → +2.80` | Matte dark-bronze Pella sash (`#302F34`, divided 6-light pattern), buff limestone sill, flat brick soldier lintel, `120 mm` reveal | **Observed** (`S06`, `S04`, interior `DSC03169`) |
| **North Wall** (`Y = 420.55`, E→W from `X = -320.00`, `7.80 m`) | `1F` | **1 triple mulled window bank** (`3-unit`) | Centered (`X ≈ -323.9 m`) | `3.05 × 1.55` | `+1.25 → +2.80` | Matte dark-bronze Pella 3-sash divided-light bank overlooking Walled North Patio | **Observed** (interior looking N `DSC03170`; exterior `S11b`, `S14`) |
| **East Wall** (`X = -320.00`, S→N from `Y = 416.68`, `3.87 m`) | `1F` | **Patio door / side opening** | `Unverified` | `Est. 1.0 × 2.1` | `+0.80 → +2.90` | Shaded in overhead orthos (`S12`, `S14`); opens onto Walled North Patio (`Z = +0.80 m`) | **Unknown / Unverified** (see Section 8 Gap `G2`) |

### 3.2 `Mass A` — 1917 Main Block (West Cross-Gables, Central Veranda/Loggia & North Wall)

| Face & Span | Level | Count & Type | Center Positions `d` from Start Corner | Opening `W × H` (m) | Sill → Head `Z` (m) | Frame / Glazing / Trim (Dec 2025 State) | Evidence & Confidence |
|---|---|---|---|---|---|---|---|
| **`e00` NW Gable West** (`v00→v01`, N→S, `8.461 m`, `X = -330.62`) | `Bsmt` (`Z_pave = -1.65`) | **2 double French door pairs** | `d = 2.45 m`, `6.00 m` | `1.75 × 2.05` each | `-1.65 → +0.40` | **Bright white** painted wood/clad 2-leaf French doors (`6-light` per leaf) inside NW sunken brick terrace | **Observed** (`S01` Dec 2025; interior `DSC03230`) |
| **`e00` NW Gable West** | `1F` | **2 paired casement/mulled windows** | `d = 2.45 m`, `6.00 m` | `1.85 × 1.75` each | `+1.15 → +2.90` | Matte **dark-bronze** Pella (`2 sash × 6 lights`), limestone lug sill (`100 mm`), vertical brick soldier lintel (`210 mm`), `120 mm` reveal | **Observed** (`S01`, `S02`) |
| **`e00` NW Gable West** | `2F` | **2 paired casement/mulled windows** | `d = 2.45 m`, `6.00 m` | `1.85 × 1.70` each | `+4.35 → +6.05` | Matte **dark-bronze** Pella (`2 sash × 6 lights`), limestone sill, brick soldier lintel | **Observed** (`S01`, `S02`, `S05`) |
| **`e00` NW Gable West** | `3F` Gable | **1 continuous 4-unit mulled ribbon** | `d = 4.23 m` (spans `2.43–6.03 m`) | `3.60 × 1.50` total (`4 × 0.78`) | `+7.55 → +9.05` | 4 dark-bronze 6-light casements separated by `140 mm` dark-umber/bronze mullions; flanked by cream stucco (`M8`) & dark-umber half-timber studs (`M9`) | **Observed** (`S01`, `S02`, `S06`) |
| **`e01` NW Gable South Return** (`v01→v02`, W→E, `3.011 m`, `Y = 408.22`) | `1F` | **0 openings** (solid brick) | — | — | — | Tapestry brick behind 1F porch cheek wall | **Observed** (`S02`, `S06`) |
| **`e01` NW Gable South Return** | `2F` | **1 single casement window** | `d = 1.65 m` E of `v01` | `0.95 × 1.65` | `+4.35 → +6.00` | Matte dark-bronze multi-pane casement overlooking 2F veranda | **Observed** (`S02`, `S05`, `S06`) |
| **`A-Porch` West Screen** (`X = -331.50`, N→S, `7.77 m`) | `1F` | **3 open rectilinear pier bays** | `d = 1.35, 3.89, 6.42 m` | `~1.85 × 2.15` open | `+0.80 → +2.15` | 4 square brick piers (`0.62 m`), timber soffit beam, brick parapet (`+2.85 m`), 2 limestone spheres (`+3.18 m`), `ΣΦΕ` plaque & 2 diamond stone inlays | **Observed & Measured** (`S01`, `S02`, `S07`, `LIDAR_JSON`) |
| **`e02+e03` Recessed Veranda Wall** (`v02→v04`, N→S, `7.773 m`, `X = -327.60`) | `1F` | **Center: Double crimson entry doors** + **2 flanking window/French bays** | Doors `d = 3.89 m`; flanking bays `d = 1.35 m`, `6.42 m` | Doors `1.72 × 2.25`; bays `1.55 × 1.75` | Doors `+0.82 → +3.07`; bays `+1.15 → +2.90` | **Satin crimson-red (`#7F1F1E`) double 8-light wood doors** (`NO sidelights, NO transom`) inside segmental brick arch (`240 mm` recess); dark-bronze multi-pane flanking bays | **Observed** (`S09`, `S04`, `S06`, `S07`, `S08`) |
| **`e02+e03` Recessed Loggia Wall** (`v02→v04`, N→S, `7.773 m`, `X = -327.60`) | `2F` | **3 symmetrical paired bays** (center bay = balcony French doors) | `d = 1.45, 3.89, 6.32 m` | `1.60 × 1.70` (center door `1.60 × 2.10`) | `+4.25 → +5.95` (door `+2.90 → +5.00`) | Dark-bronze multi-pane units behind `2F` wrought-iron balcony railing, sheltered under bracketed clay-tile pent hood (`eave +4.80 m`) | **Observed** (`S01`, `S02`, `S04`, `S06`, `S10b`) |
| **`WD1` West Shed Dormer** (`X ≈ -326.80`, N→S, `6.40 m` wide) | `3F` | **1 continuous 6-unit mulled ribbon** | Centered at `Y = 404.3 m` (`401.1–407.5 m`) | `5.80 × 1.05` (`6 × 0.92`) | `+8.95 → +10.00` (roof `+10.35`) | 6 dark-bronze 6-light casements side-by-side under clay barrel-tile shed roof | **Observed & Measured** (`S01`, `S02`, `S04`, `LIDAR_JSON`) |
| **`e04` SW Gable North Return** (`v04→v05`, E→W, `2.960 m`, `Y = 400.45`) | `1F` / `2F` | `1F`: **0**; `2F`: **1 single casement** | `2F`: `d = 1.35 m` W of `v04` | `0.95 × 1.65` | `+4.35 → +6.00` | Dark-bronze multi-pane casement opening onto 2F veranda (lit at night in `S04`) | **Observed** (`S04`) |
| **`e05` SW Gable West** (`v05→v06`, N→S, `8.650 m`, `X = -330.54`) | `1F`, `2F`, `3F` | **Exact mirror of `e00`** (`0` bsmt doors; `2` paired `1F`; `2` paired `2F`; `4-unit` `3F` gable ribbon) | `1F/2F`: `d = 2.50, 6.15 m`; `3F`: `d = 4.32 m` | `1F`: `1.85×1.75`; `2F`: `1.85×1.70`; `3F`: `3.60×1.50` | `1F`: `+1.15→+2.90`; `2F`: `+4.35→+6.05`; `3F`: `+7.55→+9.05` | Dark-bronze Pella multi-pane units; cream stucco & dark-umber half-timber in clipped gable; upper lawn at `Z = +0.01 m` (no sunken bsmt) | **Observed** (`S01`, `S02`, `S05`, `S08`) |
| **`e06` SW Gable South Return** (`v06→v07`, W→E, `3.995 m`, `Y = 391.80`) | `1F`, `2F` | **`2 × 2` grid of single casements** (`2` on `1F`, `2` on `2F`) | `d = 1.25 m`, `2.75 m` E of `v06` | `0.85 × 1.70` each | `1F`: `+1.15 → +2.85`; `2F`: `+4.35 → +6.00` | Dark-bronze single casements with limestone sills & brick soldier lintels; curved corner bracket above | **Observed** (`S11a`, `S03`, `S02`) |
| **`e20` North Main Wall** (`v20→v00`, E→W, `15.190 m`, `Y = 416.69`) | `1F`, `2F`, `3F` Dormers | **W of `Mass B`/Chimney:** `1` narrow `1F` win (`X≈-329.8`). **Above `Mass B` (`2F`):** `2` single wins (`X≈-326.8, -325.0`) + est. balcony door. **East `1F/2F` (`X=-315.4..-320.0`):** FDC + unverified bays. **`3F` Roof:** `NWD1` shed dormer (`X≈-327.5`) + `ND1, ND2` hip dormers (`X≈-324.2, -319.8`) | Measured in campus `X` | `2F` wins `0.95 × 1.65`; dormers `~1.6 × 1.1` | `2F`: `+4.35 → +6.00`; dormers `+8.4 → +9.8` | Western `1F/2F` & `NWD1` directly observed (`S06`, `S04`); `ND1/ND2` measured in 3-inch orthos (`S14`, `S12`); eastern `1F/2F` behind patio trees/shadow | **Mixed: Observed (W & roof) / Unverified (E lower wall)** |

### 3.3 `Mass C` (1917 East Rear Gable Wing) & `e19` (1917 NE Alley Wall)

| Face & Span | Level | Count & Type | Center Positions `d` | Opening `W × H` (m) | Sill → Head `Z` (m) | Basis & Epistemic Status |
|---|---|---|---|---|---|---|
| **`e16` East Wing South Return** (`v16→v17`, W→E, `2.392 m`) | `2F` | `1` narrow window (`archival S10a`) | `d ≈ 1.20 m` | `~0.85 × 1.60` | `+4.35 → +5.95` | **Observed (archival `S10a`)**; contemporary 1F occluded |
| **`e17` East Jerkinhead Gable Face** (`v17→v18`, S→N, `8.994 m`, `X = -312.12`) | `1F`, `2F`, `3F` Gable | Mirrors `e00`/`e05`: `3F` multi-unit gable window under clipped jerkinhead + curved brackets; `2` paired bays on `2F`; `1F` windows/rear service bays | `d ≈ 2.6, 6.4 m` (`1F/2F`); `d = 4.5 m` (`3F`) | `1F/2F`: `~1.8 × 1.7`; `3F`: `~3.4 × 1.4` | `1F`: `+1.15→+2.85`; `2F`: `+4.35→+6.05`; `3F`: `+7.55→+8.95` | **Observed in archival `S10a` + roof/brackets verified in `S14`/`S12`**; exact 2025 `1F` alley doors/windows **Unverified** (Gap `G1`) |
| **`e18` East Wing North Return** (`v18→v19`, E→W, `3.274 m`) | `1F–2F` | Unknown (shaded alley return) | — | — | — | **Unknown / Unverified** (Gap `G1`) |
| **`e19` Main East Alley Wall** (`v19→v20`, S→N, `16.068 m`, `X = -315.42`) & **`ED1` East Shed Dormer** | `1F`, `2F`, `3F` | `1F/2F`: Regular multi-pane bays visible in `S10a` (`est. 4 bays/floor`, contemporary exact layout unverified); `3F`: **East clay-tile shed dormer `ED1`** (`Y ≈ 402.5–411.0 m`, `~8.5 m` wide) | `ED1` centered at `Y ≈ 406.8 m` | `ED1`: `~7.8 × 1.05` | `ED1`: `+8.8 → +10.2` | `ED1` **Measured** in `S14`/`S12` & `EV1` LiDAR; `1F/2F` **Archival / Unverified** (Gap `G1`) |

### 3.4 `Mass D` — Post-1951 South Cruciform Addition (Buff-Brown Brick `M4`)

| Face & Span | Level | Count & Type | Center Positions `d` from Start Corner | Opening `W × H` (m) | Sill → Head `Z` (m) | Frame / Glazing / Trim (Dec 2025 State) | Evidence & Confidence |
|---|---|---|---|---|---|---|---|
| **`e07` South Addition Main West** (`v07→v08`, N→S, `10.849 m`, `X = -326.52`) | `1F` | **3 mulled dark-bronze windows** (`1` paired N + `2` wide 3-sash S) | `d = 1.95 m`, `5.55 m`, `8.95 m` | N: `1.65 × 1.40`; S two: `2.10 × 1.40` | `+1.15 → +2.55` | Matte dark-bronze Pella casements in buff-brown brick (`M4`), stone sills, flat brick lintels | **Observed** (`S01`, `S03`, `S05`) |
| **`e07` South Addition Main West** | `2F` | **3 mulled dark-bronze windows** aligned above `1F` | `d = 1.95 m`, `5.55 m`, `8.95 m` | N: `1.65 × 1.40`; S two: `2.10 × 1.40` | `+4.25 → +5.65` | Matte dark-bronze Pella casements | **Observed** (`S01`, `S03`, `S05`) |
| **`e07` / `WD2` Flush Wall-Dormer** (`Y = 388.0 → 381.0 m`, `X ≈ -326.4`) | `3F` | **2 wide mulled dark-bronze windows** (Cols 2 & 3 only; Col 1 is clay-tile slope) | `d = 5.55 m`, `8.95 m` S of `v07` | `2.10 × 1.40` each | `+7.35 → +8.75` (eave `+9.31`) | Flush buff-brown brick wall-dormer rising directly from `e07`, capped by dark-red standing-seam roof (`M7`, `21.7°` pitch) | **Observed & Measured** (`S01`, `S03`, `LIDAR_JSON`) |
| **`e08` South Return to Stem** (`v08→v09`, W→E, `4.012 m`, `Y = 380.96`) | `1F–2F` | **0 lit windows** observed (solid buff-brick return) | — | — | — | Solid buff-brown brick return wall | **Observed oblique** (`S01`, `S03`) |
| **`e09` Recessed South Stem West** (`v09→v10`, N→S, `4.497 m`, `X = -322.49`) | `1F`, `2F` | **`1 × 2` stack** (`1` wide mulled window on `1F`, `1` on `2F`; unbroken clay-tile roof above `2F` eave `+7.30 m`) | `d = 2.25 m` S of `v09` | `2.00 × 1.40` each | `1F`: `+1.15 → +2.55`; `2F`: `+4.25 → +5.65` | Matte dark-bronze Pella mulled units; unbroken red clay barrel-tile slope above `+7.30 m` (`S01`) | **Observed** (`S01`, `S03`) |
| **`e10` South Gable End** (`v10→v11`, W→E, `6.276 m`, `Y = 376.48`) | `1F–3F` | Central projecting **buff-brick South Chimney** (`d = 3.14 m`, `W ≈ 1.25 m`, `depth ≈ 0.60 m`, `cap Z = +12.77 m`); lower flanking walls unverified | Chimney at `X = -319.35` | Chimney `1.25 × 0.60` plan | `0.00 → +12.77` | Upper chimney & gable rake **Observed** (`S12`, `S01`, `S02`); lower 1F/2F behind 608 Waldron **Unverified** (Gap `G3`) | **Observed (upper) / Unverified (lower)** |
| **`e11–e15` SE Stem, East Low-Slope Arm & NE Hyphen** | `1F–2F` | East Arm (`e12–e14`) rises to `Z = +8.45..+9.40 m` (`2 stories`); exact alley fenestration unverified | — | — | Roof `+8.45 → +9.40` | Roof planes **Measured** in 2018 LiDAR (`EV1`) & `S12`/`S14`; wall openings **Unverified** (Gap `G1`) | **Measured (massing) / Unverified (openings)** |

---

## 4. Signature Architectural Details — Profiles, Dimensions & Depths

### 4.1 Projecting 1-Story West Brick Veranda, Stepped Terrace & Carved Limestone Trim (`S01`, `S02`, `S06`, `S07`, `S08`)
- **Plan & Elevation Envelope:** Projects **`3.90 m` west** from the recessed loggia wall (`X = -327.60 → -331.50 m`) across `Y = 400.45 → 408.22 m` (`width = 7.77 m`). Porch deck surface sits at **`Z = +0.80 m`** (`12` brick courses above upper lawn), reached by **6 wide red-brick risers** (`span ~2.85 m` N–S, extending west to `X ≈ -334.2 m`).
- **Four Square Brick Piers & Parapet Frieze:** Four `0.62 m × 0.62 m` tapestry-brick piers frame 3 rectangular openings (`clear height ~1.35 m` above side wing walls / `2.15 m` at center stair) supporting a solid running-bond brick spandrel/parapet (`Z = +2.15 → +2.76 m`) capped by a continuous buff Indiana limestone coping (`90 mm` thick, `35 mm` drip overhang per side, top `Z = +2.85 m`).
- **Carved Limestone Ornaments:**
  1. **`ΣΦΕ` Tablet:** Recessed rectangular Indiana limestone panel (`~1.15 m wide × 0.42 m tall`, recessed `~35 mm` into brick soldier-course border) centered over the middle entrance bay at `Z ≈ +2.32 → +2.74 m`, carved in relief with Greek **`Σ Φ Ε`**.
  2. **Two Spherical Limestone Finials:** Smooth carved Indiana limestone orbs (`Ø ~0.34 m` on `0.44 m × 0.44 m × 0.08 m` square plinths, top `Z = +3.18 m`) centered atop the two inner flanking piers (`Y ≈ 402.95 m` and `405.70 m`).
  3. **Diamond / Lozenge Limestone Inlays:** Square buff limestone blocks rotated `45°` (`~0.28 m × 0.28 m` diagonal = `~0.40 m` point-to-point, flush/recessed `15 mm` within header-brick frames) centered in the North and South porch parapet bays AND repeated in the stepped lower brick terrace cheek walls (`4 lozenges visible across front parapet & cheek walls in S06, S07, S08`).
- **Stepped Lower Cheek Walls & Red Benches:** Flanking the 6 porch steps, double-tiered red-brick retaining/cheek walls (`outer tier Z ≈ +0.55 m`, `inner tier Z ≈ +1.15 m`, capped with `80 mm` limestone slabs) frame planted beds and support two bright crimson-red painted wooden benches atop the porch deck (`S01`, `S07`, `S08`).

### 4.2 Recessed "Red Doors" Main Entrance Portal & Golden Heart (`S09`)
- Centered at `X = -327.60 m, Y = 404.34 m` inside the veranda ceiling:
  - **Segmental Brick Arch:** Double-row rowlock/header segmental arch (`rise ~0.18 m` across `1.76 m` span), with the wooden door frame recessed **`~0.24 m`** behind the outer brick plane.
  - **Double 8-Light Crimson Doors:** Two symmetrical wood French leaves painted satin **SigEp crimson red (`#7F1F1E`, `M12`)**, each `~0.84 m × 2.22 m` with **`2 × 4 = 8` rectangular glass lights** over a `~0.55 m` solid lower panel and brass lever hardware. **Zero sidelights and zero transom** (`correcting a common generic-Tudor assumption`).
  - **Illuminated Golden Heart Shield:** Mounted on the dark-umber porch soffit beam directly beneath the `ΣΦΕ` stone tablet (`Z ≈ +2.05 m`), displaying the gold-bordered white heart with `ΣΦΕ` above skull-and-crossbones (`S09`, `S01`), paired with a black-iron & frosted-glass pendant lantern suspended from the porch ceiling (`S09`).

### 4.3 Second-Floor Balcony/Loggia, Wrought-Iron Railing & Bracketed Clay-Tile Pent Hood (`S01`, `S02`, `S04`, `S06`)
- **2F Balcony Guardrail:** Above the `+2.85 m` limestone coping of the 1F veranda, black painted wrought-iron picket railings (`height ~0.78 m`, top rail `Z ≈ +3.63 m`) span between low brick pier pedestals behind the two stone spheres.
- **Clay-Tile Pent Canopy & Heavy Curved Brackets:** Above the 3-bay 2F loggia (`X = -327.60 m`), a steep **red clay barrel-tile pent roof** projects **`~2.10 m` west** (`X = -327.60 → -329.70 m`), descending from `Z = +6.70 m` (under the 3F dormer sill apron) to `Z = +4.80 m` at its eave (`pitch ~42°`). It is carried on **4 heavy curved dark-umber timber knee brackets** (`~0.18 m` wide × `0.85 m` drop × `0.95 m` projection, concave-curved soffit brace) seated on brick corbels between the 3 loggia bays (`S02`, `S04`, `S06`).

### 4.4 Clipped Jerkinhead Half-Timbered Cross-Gables (`NW`, `SW` & `East Mass C`)
- **Geometry:** Both West cross-gables (`e00`, `e05`) and the East alley cross-gable (`e17`) have **jerkinhead (clipped-gable / hipped-apex) roofs**: main cross-ridges at **`Z = +11.12 m`** clip downward into hipped front triangular facets (`eave/clip transition at Z ≈ +9.55 m`, projecting **`~0.65 m`** forward of the wall plane).
- **Bargeboards & Corner Brackets:** Deep dark-umber stained timber rake fascia/bargeboards (`~0.26 m` deep, `M9`) overhang `~0.65 m` and are supported at each lower eave corner (`Z = +7.45 m`) by **massive curved heavy-timber knee brackets** (`~0.20 m` thick × `1.05 m` vertical leg × `0.75 m` projection; `S02`, `S06`, `S11a`, `S10a`).
- **Half-Timbering Pattern (Zero Diagonal Braces):** Between the brick spandrel cutoff (`brick soldier course + dark-umber sill beam at Z = +7.45 m`) and the clipped rake soffit, only the two triangular side cheeks left and right of the `4-unit` window ribbon are stuccoed (`M8`, `#E7D7CC`), each divided by **1 vertical dark-umber timber stud** (`~140 mm` wide, `~30 mm` proud of stucco; **zero diagonal braces** — verified in `S01`, `S02`, `S06`).

### 4.5 Extant Chimneys vs Removed 1917 Stack & Roof Ridge Vents (`S01`, `S06`, `S12`, `LIDAR_JSON`)
1. **North Exterior Red-Brick Chimney (`Extant`):** Centered at `X = -329.0 m, Y = 416.2 m` against the North wall of the NW Gable (`S06`, `S01`). Built of 1917 dark red-brown tapestry brick (`~1.35 m E–W × 0.68 m N–S`), rising straight through the eaves to **`Z = +12.02 m`**, with a decorative corbeled brick neck, continuous buff limestone band near `+11.4 m`, limestone cap slab, and two rectangular stainless/galvanized flue shrouds (`S01`, `S06`).
2. **South Exterior Buff-Brick Chimney (`Extant`):** Centered at `X = -319.35 m, Y = 376.55 m` on the South Gable peak of `Mass D` (`S01`, `S02`, `S12`). Built of warmer buff-tan brick (`M4`, `~1.25 m E–W × 0.60 m N–S`), rising to **`Z = +12.77 m`** with a thick buff limestone cap slab.
3. **Former 1917 Central Chimney (`REMOVED Summer 2024 — DO NOT MODEL`):** Present in 2018 LiDAR (`Z = +12.80 m` at `X = -323.5, Y = 392.8`) and 2023 ortho `S12`, **demolished below the roofline** during the Summer 2024 reroofing (`verified completely absent in Dec 30, 2025 drone S01`).
4. **Four South Addition Ridge Vents (`Added Summer 2024`):** Four low-profile silver/galvanized rectangular box ridge vents (`each ~0.85 m × 0.45 m × 0.30 m high`) spaced evenly along the `+11.12 m` N–S ridge of `Mass D` (`Y ≈ 390.0, 386.8, 383.6, 380.4 m`; `S01`, `EV2`).


---

## 5. Roof, Massing & 2018 USGS 3DEP QL2 LiDAR Dimensional Constraints

### 5.1 LiDAR Dataset, Datum & Transformation Provenance (`LIDAR_JSON`, `EV1`)
- **Tile & URL:** Indiana Statewide 2018 USGS 3DEP QL2 COPC tile `in2018_29951885_12.copc.laz` (`https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_29951885_12.copc.laz`).
- **Native CRS & Units:** Horizontal `EPSG:2968` (`NAD83(HARN) / Indiana West`, US survey feet, `1 ftUS = 1200/3937 m`); Vertical `NAVD88 (Geoid12B, ftUS)`.
- **Clip Statistics:** `115,530` points across building + street/lawn context (`Class 1` unclassified structure/vegetation, `Class 2` bare-earth ground).
- **Reference Building Datum (`Z_REF = 0.00 m`):** **`191.620 m NAVD88` (`628.67 ftUS`)**, computed as the median of Class 2 bare-earth ground points immediately surrounding the foundation:
  - West upper lawn terrace (`X = -338..-332, Y = 384..406`): **`+0.01 m`** (`191.63 m NAVD88`)
  - SW sand volleyball court (`X = -346..-334, Y = 378..392`): **`-0.02 m`** (`191.60 m NAVD88`)
  - South slot vs 608 Waldron (`X = -326..-315, Y = 372..376.3`): **`+0.01 m`** (`191.63 m NAVD88`)
  - East rear alley & parking apron (`X = -311..-302, Y = 376..418`): **`-0.06 m`** (`191.56 m NAVD88`)
  - W Stadium Ave south sidewalk (`Y = 428..435`): **`-0.41 m`** (`191.21 m NAVD88`); roadway: **`-1.22 m`** (`190.40 m NAVD88`)
  - N Waldron St roadway (`X = -362..-353`): **`-1.52 m`** (`190.10 m NAVD88`; outside building shell, separated by front lawn terrace wall & 7 sidewalk steps)

### 5.2 Subvolume Elevation & Massing Constraint Schedule (Measured Above `Z_REF = 191.620 m`)

| Subvolume / Element | Plan Span `X` (m) | Plan Span `Y` (m) | Eave / Deck `Z` (m) | Ridge / Top `Z` (m) | Roof Form & 2025 Cladding |
|---|---|---|---:|---:|---|
| **`Mass A` Main N–S Spine** | `-330.63 → -315.42` (ridge `-321.8`) | `391.80 → 416.70` (ridge `398.0–411.5`) | `+7.45` | **`+13.05`** | Asymmetric steep hipped/gabled spine (`W 45.4°`, `E 33.6°`, `N hip 27.1°`); red clay barrel tile (`M5`/`M6`) |
| **`Mass A` NW Cross-Gable** | `-330.63 → -324.00` | `408.22 → 416.68` | `+7.45` | **`+11.12`** | E–W cross-gable with W **jerkinhead clip** at `+9.55 m`; red clay barrel tile |
| **`Mass A` SW Cross-Gable** | `-330.55 → -324.00` | `391.79 → 400.44` | `+7.45` | **`+11.12`** | E–W cross-gable (`43.2°` side slopes) with W **jerkinhead clip** at `+9.55 m`; red clay barrel tile |
| **`WD1` West 6-Light Shed Dormer** | `-326.80 → -324.20` | `401.10 → 407.50` | `+8.95` (sill) / `+10.00` (eave) | **`+10.35`** | Low-slope shed dormer set on `Mass A` West slope; red clay barrel tile |
| **`ED1` East Alley Shed Dormer** | `-319.50 → -317.20` | `402.50 → 411.00` | `~+8.80` | **`~+10.25`** | Shed dormer on `Mass A` East slope (`S14`, `S12`); red clay barrel tile |
| **`ND1, ND2` North Hip Dormers & `NWD1`** | `-328.0 → -319.0` | `412.5 → 416.5` | `~+8.40` | **`~+9.75`** | `NWD1` shed dormer on NW N-slope (`S06`) + `2` hipped/gabled dormers on N hip (`S14`) |
| **`A-Pent` 2F Veranda Canopy** | `-329.70 → -327.60` | `400.45 → 408.22` | **`+4.80`** | **`+6.70`** | Steep (`~42°`) clay barrel-tile pent hood on 4 curved timber brackets |
| **`A-Porch` 1F Brick Veranda** | `-331.50 → -327.60` (steps `-334.2`) | `400.45 → 408.22` | Deck **`+0.80`** | Coping **`+2.85`** / Orbs **`+3.18`** | Flat waterproofed 2F balcony deck (`+2.90 m`) + black iron rail (`+3.63 m`) |
| **`A-BsmtWalkout` NW Sunken Patio** | `-334.50 → -330.62` | `408.50 → 416.60` | Floor **`-1.65`** | Retaining wall **`+0.85`** | Sunken walkout well in front of `e00` white basement French doors (`S01`) |
| **`Mass B` 1F North Sunroom** | `-327.80 → -320.00` | `416.68 → 420.55` | Deck **`+4.20`** | Coping **`+4.45`** / Rail **`+5.15`** | Flat membrane roof deck (`+4.20 m`) used as 2F north balcony w/ iron picket rail (`S06`, `S01`) |
| **`B-Patio` Walled North Patio** | `-328.00 → -316.50` | `416.68 → 426.50` | Paving **`+0.80`** | Brick/iron wall **`+1.95`** | Raised paved terrace w/ red-brick piers, limestone caps & black iron fence (`S01`, `S14`) |
| **`Mass C` East Rear Gable Wing** | `-315.42 → -312.11` | `391.64 → 400.63` | `+7.45` | **`+11.12`** | E–W cross-gable (`44.3°` N slope) with E **jerkinhead clip** (`S10a`, `S14`); red clay tile |
| **`Mass D` South Cruciform Spine** | `-326.52 → -314.49` (ridge `-320.5`) | `376.47 → 391.80` | `+7.10` (E) / `+7.30` (W) | **`+11.12`** | N–S gable spine tying into `Mass A` at `+11.12 m`; Summer 2024 **red clay barrel tile** + `4` ridge vents (`S01`) |
| **`WD2` South Add. 2-Bay Wall-Dormer** | `-326.40 → -320.50` | `381.00 → 388.00` | **`+9.31`** | **`+11.12`** | Flush buff-brick 3F wall-dormer w/ `21.7°` **dark-red standing-seam metal** roof (`M7`, `S01`) |
| **`Mass D` East Low-Slope Arm** | `-316.22 → -313.44` | `380.96 → 385.54` | **`+8.45`** | **`+9.40`** | 2-story east projection w/ `21.6°` east-sloping shed/hipped roof (`EV1`, `S12`) |
| **North Chimney (`Extant`)** | `-329.7 → -328.3` | `415.9 → 416.6` | — | **`+12.02`** | 1917 red-brick exterior stack w/ stone band & 2 metal flue shrouds (`S01`, `S06`) |
| **South Chimney (`Extant`)** | `-320.0 → -318.7` | `376.2 → 376.8` | — | **`+12.77`** | Buff-tan brick exterior stack at `e10` gable peak w/ limestone cap (`S01`, `S02`, `S12`) |

### 5.3 Robust Least-Squares 2018 QL2 LiDAR Roof Plane Equations (`Z_rel = dz/dx · X + dz/dy · Y + c`)

| Roof Plane | Inlier Pts (`n`) | Pitch (`deg`) | Slope (`rise:12`) | `dz/dx` | `dz/dy` |RMSE (`m`) |
|---|---:|---:|---:|---:|---:|---:|
| `Mass A` 1917 Main West Upper Slope | 48 | **`45.44°`** | `12.19 : 12` | `+1.0156` | `-0.0078` | `0.054` |
| `Mass A` 1917 Main East Slope | 231 | **`33.56°`** | `7.96 : 12` | `-0.6634` | `-0.0066` | `0.207` |
| `Mass A` 1917 Main North Hip Slope | 92 | **`27.14°`** | `6.15 : 12` | `+0.0366` | `-0.5113` | `0.151` |
| `Mass A` NW Gable North / South Slopes | 60 / 37 | **`28.5° / 29.0°`** | `6.53–6.65 : 12` | `+0.10..+0.14` | `∓0.535` | `0.158` |
| `Mass A` SW Gable North / South Slopes | 65 / 70 | **`43.6° / 42.8°`** | `11.1–11.4 : 12` | `+0.05 / -0.00` | `∓0.938` | `0.109` |
| `Mass C` East Wing North Slope | 63 | **`44.29°`** | `11.71 : 12` | `-0.0062` | `-0.9756` | `0.103` |
| `Mass D` South Wing West Slope (N Bay) | 37 | **`41.57°`** | `10.64 : 12` | `+0.8281` | `-0.3177` | `0.167` |
| `WD2` South Wing West Shed Dormer | 143 | **`21.73°`** | `4.78 : 12` | `+0.3984` | `+0.0041` | `0.033` |
| `Mass D` East Low-Slope Arm | 61 | **`21.64°`** | `4.76 : 12` | `-0.3966` | `-0.0106` | `0.029` |
| `Mass D` South Stem East Slope | 52 | **`45.11°`** | `12.05 : 12` | `-1.0038` | `-0.0135` | `0.031` |

---

## 6. Multi-View Calibrated Material & Colour Map (`EV5`, `LIDAR_JSON`)

Empirical median sRGB and Blender scene-linear RGB values sampled from pure, unshadowed surface patches across clear-sky summer daylight (`S02`, `S05`, `S08`), winter overcast drone (`S01`), neutral overcast (`S06`), and axial close-up (`S09`):

| ID | Material & Architectural Zone | Median sRGB | Hex | Blender Linear RGB | Recommended Principled BSDF Target & Multi-View Notes |
|---|---|---|---|---|---|
| **`M1`** | **1917 Brazil Tapestry Brick** (close-up sunlit `S08`) | `[160, 115, 79]` | `#A0734F` | `(0.3515, 0.1714, 0.0782)` | Procedural variegated multi-tone wire-cut running bond (`~203 × 57 mm` brick, `67 mm` vertical pitch, `10–12 mm` warm-buff mortar, `Roughness 0.84`). Blend dark plum-brown (`linear ~0.10, 0.05, 0.04`), warm russet (`0.28, 0.13, 0.07`), and weathered tan bricks so sunlit facades read `#A0734F–#BA9C8C` (`M1/M2`) and overcast facades read `#75666F` (`M3`). |
| **`M2`** | **1917 Tapestry Brick + Mortar Blend** (daylight `S02`) | `[186, 156, 140]` | `#BA9C8C` | `(0.4910, 0.3325, 0.2623)` | Macro facade reflectance including `~16%` buff mortar area under high summer sun (`S02`). |
| **`M3`** | **1917 Tapestry Brick** (neutral overcast `S06`) | `[117, 102, 111]` | `#75666F` | `(0.1779, 0.1329, 0.1590)` | Proves cool plum-purple undertones in the dark-fired Brazil clay bricks under diffuse sky (`do NOT make brick bright orange-red!`). |
| **`M4`** | **Post-1951 South Addition Buff-Brown Brick** (`S02`, `S01`) | `[214, 183, 154]` | `#D6B79A` | `(0.6724, 0.4735, 0.3231)` | Distinctly lighter, warmer tan-buff/ochre-brown brick blend on `Mass D` (`e07–e15`) and South Chimney (`albedo ~1.35× brighter and yellower than 1917 brick`; `Roughness 0.82`). Essential two-epoch contrast visible in `S01`, `S02`, and `S05`! |
| **`M5`** | **Red Clay Barrel Tile Roof** (sunlit `S02`) | `[202, 124, 96]` | `#CA7C60` | `(0.5906, 0.2016, 0.1170)` | Spanish / Ludowici terra-cotta barrel clay tile across **both** 1917 `Mass A/C` and Summer-2024-reroofed `Mass D` (`target albedo linear ~(0.42, 0.16, 0.10)`, `Roughness 0.62`, ribbed barrel geometry or normal/bump pitch `~0.28 m` E–W). |
| **`M6`** | **Red Clay Barrel Tile Roof** (winter diffuse `S01`) | `[166, 108, 100]` | `#A66C64` | `(0.3813, 0.1500, 0.1274)` | Confirms uniform terra-cotta hue across 1917 and 2024 roof sections in diffuse winter light (`S01`). |
| **`M7`** | **Standing-Seam Metal Shed Dormer Roof** (`WD2`, `S01`) | `[193, 133, 136]` | `#C18588` | `(0.5333, 0.2346, 0.2462)` | Matte terra-cotta / barn-red Kynar-coated standing-seam metal panels (`seam spacing ~0.42 m`, `Metallic 0.25`, `Roughness 0.42`) on `WD2` only (`S01`). |
| **`M8`** | **Half-Timber Gable Stucco Infill** (`S02`, `S05`) | `[231, 215, 204]` | `#E7D7CC` | `(0.7991, 0.6795, 0.6038)` | Warm ivory-cream sand-float stucco (`linear ~(0.72, 0.62, 0.54)`, `Roughness 0.86`) restricted strictly to the clipped 3F gable side cheeks (`never as horizontal wall bands`). |
| **`M9`** | **Half-Timber Studs, Bargeboards & Curved Brackets** (`S02`, `S06`) | `[13, 7, 6]` | `#0D0706` | `(0.0040, 0.0021, 0.0018)` | Deep espresso / dark-umber stained heavy timber (`target albedo linear ~(0.018, 0.011, 0.008)`, `Roughness 0.68`). |
| **`M10`** | **Indiana Limestone Copings, Orbs, Lozenges & `ΣΦΕ` Plaque** (`S02`, `S07`) | `[212, 192, 178]` | `#D4C0B2` | `(0.6584, 0.5271, 0.4452)` | Smooth buff Indiana oolitic limestone (`linear ~(0.58, 0.48, 0.40)`, `Roughness 0.76`) on porch copings, 2 spheres, 4+ diamond inlays, window sills, chimney caps, and `ΣΦΕ` tablet. |
| **`M11`** | **2024–25 Pella Window Frames** (`S05`, `S02`, `S01`) | `[48, 47, 52]` | `#302F34` | `(0.0296, 0.0284, 0.0343)` | Matte dark architectural bronze / charcoal aluminum-clad sash & mullions (`Metallic 0.35`, `Roughness 0.45`) on **all** F1–F3 windows (`sole exception: 2 white #EAECEF basement French doors on e00`). |
| **`M12`** | **Signature SigEp Red Entry Doors & Porch Benches** (`S09`, `S01`) | `[127, 31, 30]` | `#7F1F1E` | `(0.2122, 0.0137, 0.0130)` | Satin crimson-red enamel (`Roughness 0.34`) on the double 8-light front doors (`S09`) and brighter scarlet-red (`~#C82828`) on the two front-porch wooden benches (`S01`, `S07`). |

---

## 7. Exterior-Only Interior Evidence Inventory & Builder Construction Brief

### 7.1 Full Second-Pass Interior Dossier (`interior_layout.md` — Added 2026-12-09)
> **Scope Update (2026-12-09):** Under `AGENT.md`, the 10/10 target covers **both exterior and interior**. Complete georegistered interior floor elevations (`1F +0.80 m`, `2F +3.98 m`, `3F +6.80 m`; `Basement -1.65 m` documented under the `sp_render.py` `Z >= 0.00 m` ground constraint), room-use zoning, circulation (`4-stop Elevator`, `North/South Stairwells`, `X = -321.4..-319.6 m` spine corridor, preserved interior `1917` central brick chimney stack), signature common rooms (`Foyer`, `Great Hall`, `North Sunroom`, `3F ED1 Study Lounge`), calibrated swatches (`IM1`–`IM10`), and glazing-visibility specifications are authored in [`interior_layout.md`](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_house_301841250_d63b09a/interior_layout.md) and indexed as `S18`–`S27` + `EV6` in [`reference_index.json`](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_house_301841250_d63b09a/second_pass/reference_index.json). *(Note two interior-verified exterior refinements from `S21–S23`: the `+12.02 m` North Brick Chimney sits at `X = -324.2 m, Y = 416.7 m` directly over the `1F` Great Hall fireplace per `EV1` DSM & `S21`; and `ED1` carries `5` paired [`10-sash`] dark-bronze casements while `NWD1` carries `1` paired [`2-sash`] casement per `S23a–b`, closing most of `Gap G4`.)*
- **Current Asset Interior State (`none`):** `modular/buildings/build_massing_house_301841250_d63b09a.py` builds `House_301841250` as an uncut extruded exterior shell (`z = 0..8.75 m`) with opaque reflective glass planes pasted proud of the exterior wall (`comment at line 161: "so we do not pretend to cut openings"`).
- **Cataloged Public Interior Sources (expanded in `interior_layout.md`):**
  1. `purdue.sigep.org/about/chapter-facility/` NextGEN gallery (`cached in contact_sigep_gallery.jpg` & `contact_archives_and_extras.jpg`): 15 post-renovation photographs showing the **1F Great Hall** (quarter-sawn oak trophy cabinets, beamed ceiling, brick fireplace, grand piano: `DSC03138`, `DSC03140`, `DSC03151`, `DSC03156`, `ch_DSC02363`, `ch_DSC02375`), **1F North Sunroom / Study Lounge** (`DSC03169`, `DSC03170`), **Basement Recreation Room** with ping-pong table & white walkout French doors (`DSC03222`, `DSC03230`), **renovated gang bathrooms/showers, laundry, night kitchen, residential corridor, and exposed-brick drinking-fountain vestibule** (`DSC03121`, `DSC03129`, `DSC03324`, `DSC03326`, `DSC03331`, `DSC03337`, `DSC03341`).
  2. **1928 Archival Photographs (`avc_history.html`):** R. W. Speidel photographs dated `4-5-28` of the original Great Hall and Dining Room.
  3. **Written Program (`sigep_chapter_facility.html`):** Documents 65-bed capacity across 1F–3F double/triple/quad rooms, study lounges, night kitchens, commercial kitchen & dining room, Foyer, History Room, House Director's Suite (*Mom Nonnie Suite*), and Phase III ground-level-entry elevator.
  *(For second-pass `exterior_only` modeling, cut true recessed window/door reveals into the exterior walls and place simple dark-interior backing planes or warm-lit room-box cards behind glazed panes so glass has realistic depth without building interior rooms.)*

### 7.2 Prioritized Second-Pass Construction Brief for Builder

1. **Preserve Exact Campus World Coordinate Registration (`placement_transform = identity`):**
   Keep all geometry in campus world metres (`X ≈ -335..-312, Y ≈ 376.5..426.5`, `Z = 0.00` at `Z_REF = 191.620 m NAVD88`) inside scene `Building_massing_house_301841250_d63b09a` and collection `Asset_massing_house_301841250_d63b09a`.
2. **Decompose the Building into Its Four True Architectural Subvolumes (Replacing the Uniform `z = 8.75 m` Extrusion):**
   - **`Mass A` (`1917 Main Block`, `Y = 391.79–416.70 m`):** Tapestry brick (`M1`–`M3`) walls rising to **`Z_eave = +7.45 m`** (not `8.75 m`!), **delete all 4 fake continuous white `StoneCourse` bands**, and carry masonry up into the clipped jerkinhead gable aprons (`+7.45 → +9.55 m` half-timbered cream stucco `M8` + dark-umber studs `M9`). Model the steep asymmetric clay-tile main hipped/gabled spine (`ridge Z = +13.05 m` at `X = -321.8 m`), twin West jerkinhead cross-gables (`ridge +11.12 m`, clip at `+9.55 m`, deep dark-umber bargeboards & heavy curved corner brackets), West `6-light` shed dormer `WD1` (`+8.95 → +10.35 m`), East shed dormer `ED1`, and North dormers `NWD1, ND1, ND2`.
   - **Add Missing `A-Porch`, `A-Pent` & `A-BsmtWalkout`:** Build the projecting **1-story West Brick Veranda** (`X = -331.50 → -327.60 m, Y = 400.45 → 408.22 m`, deck `+0.80 m`, parapet `+2.85 m`, 4 square brick piers, 2 carved limestone spheres at `+3.18 m`, carved `ΣΦΕ` stone tablet — **removing the wrong Latin `"SPE"` curve at `z = 6.58`!** — 4 diamond limestone inlays, 6 brick steps, tiered cheek walls, and 2 red porch benches), recessed **crimson-red double 8-light entry doors** inside a segmental brick arch (`S09`), 2F black iron balcony railing (`+3.63 m`), **4-bracket clay-tile pent hood** (`+4.80 → +6.70 m`), and the **NW sunken basement walkout well** (`X = -334.5 → -330.62 m`, floor `-1.65 m`) with **2 white double French doors** (`S01`).
   - **Add Missing `Mass B` (`1F North Sunroom`) & `B-Patio` (`Walled North Patio`):** Build the 1-story tapestry-brick Sunroom (`X = -327.80 → -320.00 m, Y = 416.68 → 420.55 m`, flat deck `+4.20 m`, limestone coping `+4.45 m`, black iron balcony rail `+5.15 m`, paired W window + triple N window) and the Walled North Patio (`Y = 416.68 → 426.50 m`, paving `+0.80 m`, brick/iron perimeter wall `+1.95 m`, NW brick steps).
   - **`Mass C` (`1917 East Jerkinhead Gable Wing`, `e16–e18`):** Build with `+7.45 m` eaves, `+11.12 m` clipped jerkinhead clay-tile roof, curved timber brackets (`S10a`), and tapestry brick (`M1`).
   - **`Mass D` (`Post-1951 South Cruciform Addition`, `Y = 376.47–391.80 m`):** Build in distinct **warmer buff-brown brick (`M4`)** with `+7.10–7.30 m` main eaves, `+11.12 m` N–S **red clay barrel-tile** spine + **4 galvanized ridge vents**, flush buff-brick **2-bay West wall-dormer `WD2`** (`eave +9.31 m`) topped by `21.7°` **dark-red standing-seam metal** (`M7`), recessed `1×2` South Stem (`e09`), and 2-story `21.6°` East Low-Slope Arm (`e12–e14`, `+8.45 → +9.40 m`).
3. **Model Both Extant Chimneys & Omit the Removed 1917 Central Stack:**
   Build the North red-brick chimney (`X = -329.0, Y = 416.2, Z = +12.02 m` w/ limestone band & 2 metal caps) and South buff-brick chimney (`X = -319.35, Y = 376.55, Z = +12.77 m` w/ limestone cap); do **not** model the demolished 2018 central stack.
4. **Cut Real Recessed Openings (`~120 mm` Reveal) with Dark-Bronze Pella Mullions (`#302F34`):**
   Replace all proud-pasted white `2×2` window boxes with true boolean/loop-cut wall openings following Section 3's exact per-face schedule, buff limestone sills, vertical soldier-brick lintels, and dark-bronze divided-light casement frames.
5. **Model Immediate Attached Site Apron Cleanly (Without Bloating Object Count):**
   Include the immediate porch/patio steps and curved red-brick front walk / NW sunken well within a clean, consolidated mesh hierarchy (target `<= 80–150` well-organized objects with shared materials rather than 639 separate window/trim primitives).

---

## 8. Explicit Gap & Source-Conflict Register

### 8.1 Resolved Source Conflicts (Do Not Re-Introduce)

| Conflict Topic | Conflicting Source A | Authoritative Source B (Adopted) | Resolution for Dec 30, 2025 Target |
|---|---|---|---|
| **Corner Direction** | `purdue.sigep.org/about/` text says *"NE corner of Waldron Street and Stadium Avenue"* | Georeferenced IGIO orthos (`S12–S16`), 1951 Sanborn (`S17`), OSM, Purdue GIS | House is on the **SE corner** of W Stadium Ave & N Waldron St (`"NE"` is a colloquial website text error). |
| **OSM Building Tag** | OSM `way/301841250` carries generic `building=school` | Purdue GIS `FID 699` (`Sigma Phi Epsilon`), Assessor `ClassCode 699`, `purdue.sigep.org` | Confirmed residential Greek chapter house (`690 Waldron St`). |
| **South Addition Roof Color** | 2005–2023 IGIO orthos (`S12–S15`) show pale **green** roof on `Mass D` | Dec 30, 2025 drone (`S01`), Aug 2025 (`S02`), Nov 2024 (`S05`), newsletters | Summer 2024 reroof replaced green roofing with **red clay barrel tile (`M5/M6`) + dark-red standing-seam metal on `WD2` (`M7`) + 4 ridge vents**. |
| **1F Window Frame Color** | Pre-2024 (`S06`), Nov 2024 (`S05`), and April 2025 (`S08`) show **white** `1F` sash | Aug 2025 (`S02`), Dec 30, 2025 (`S01`), `ldconstruction.com` Phase III | Summer 2025 Phase III replaced all `1F` windows with **dark architectural bronze (`#302F34`, `M11`)**; **only** the 2 `e00` basement French door pairs remain white (`S01`). |
| **Central Interior Chimney** | 2018 QL2 LiDAR (`+12.80 m`) & 2005–2023 orthos (`S12–S15`) show central stack at `(-323.5, 392.8)` | Dec 30, 2025 leaf-off drone (`S01`) | Demolished below roofline in Summer 2024 reroof — **omit**. |

### 8.2 Remaining Unresolved Exterior Gaps & Builder Fallback Rules

| Gap ID | Unresolved Exterior Area / Detail | Sources Checked | Modeling Impact & Conservative Builder Rule |
|---|---|---|---|
| **`G1`** | **Contemporary 1F/2F Opening Schedule on East Rear Alley Walls (`e11`–`e19`)** | IGIO 2005/2013/2018/2023 orthos (`S12–S16`), 1948–52 archival alley photo (`S10a`), neighbor alley probes (`301841253 sv_07/sv_08`), contractor/chapter galleries | Roofs, eaves, `Mass C` jerkinhead gable + brackets, `ED1` shed dormer, and `Mass D` East Arm heights are **measured** (`LiDAR + S14`), and `Mass C` / `e19` upper fenestration is **observed** in `S10a`, but parked cars/trees and lack of alley street-view prevent verifying exact 2025 `1F` service/elevator doors and `Mass D` east windows. **Rule:** Model `e17` (`Mass C`) with the `S10a` 2-bay + clipped-gable rhythm in dark-bronze Pella frames, `e19` with 4 regular 1F/2F bays + `ED1` dormer, and clean rhythmic dark-bronze windows + 1 rear service entry on `Mass D` (`e13`/`e15`) without inventing elaborate trim. |
| **`G2`** | **Lower East Half of North Main Wall (`e20`, `X = -315.4 to -320.0 m`) & `Mass B` East Patio Door** | `S06`, `S11b` (City MOT), `S12–S15`, `DSC03169/3170`, `sigep_chapter_facility.html` | Western `e20`, Chimney, `Mass B` W & N windows, `NWD1/ND1/ND2` dormers, and North Patio walls are **observed/measured**; eastern `e20` 1F/2F behind the patio trees and exact position of the 2024 Fire Department Connection (`FDC`) & Sunroom patio door are shaded/unseen. **Rule:** Place a single patio door on `Mass B`'s east return (`X = -320.0 m`), 2 aligned dark-bronze window bays per floor on eastern `e20`, and a compact brass wall-mounted Siamese FDC near the NE patio corner. |
| **`G3`** | **Lower 1F/2F Flanking Walls of South Stem Gable (`e10`, `v10→v11`) Behind 608 Waldron** | `S12` (2023 3-inch north-leaning ortho), `S11a` (608 Waldron groundbreaking), `S01`, `S03` | Central buff-brick chimney (`X = -319.35, Z = +12.77 m`) and upper gable rake are **observed**, but Acacia's 3-story North Tower (`~4.5 m` south) blocks ground views of lower `e10`. **Rule:** Keep `e10` flanks flanking the central chimney either blank buff-brown brick (`M4`) or at most single narrow restroom/stair windows, never inventing ornate trim. |
| **`G4`** | **Post-2024 Window Frame Detail on North Hip Dormers (`ND1, ND2`) & East Shed Dormer (`ED1`)** | `S12`, `S14` (pre-2024 3-inch orthos), `S01` (west drone) | `S14` proves exact dormer footprints/roofs (`clay barrel tile`), while `sigep_chapter_facility.html` confirms house-wide 3F remodel & window replacement. **Rule:** Retain `ND1`, `ND2`, and `ED1` at their 2013/2018 ortho/LiDAR dimensions with matching red clay barrel-tile roofs and dark-bronze Pella casements (`M11`). |
