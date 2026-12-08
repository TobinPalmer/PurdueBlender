# Bechtel Innovation Design Center (`bechtel_innovation_design_center_bidc`) — Second-Pass Exterior Architectural Dossier

- **Building ID:** `bechtel_innovation_design_center_bidc`
- **Queue Rank / Mode:** Rank `84` · Mode `exterior_only` (exterior shell, roof/equipment, canopies, signage, and glazing-visible interior shell cues; `interior_layout.md` omitted per Brief §1.6)
- **Official Name & Abbreviation:** Bechtel Innovation Design Center (`BIDC`)
- **Street Address:** 1090 3rd Street, West Lafayette, IN 47907 (NE corner of 3rd Street & North Russell Street)
- **Authoritative Identifiers:** Purdue Campus GIS `FID = 912` (`BUILDING_1 = 1698`) · Purdue Historic Campus Buildings `OBJECTID = 767` (`buildingidlong = 321`) · OpenStreetMap `Way 693623661`
- **Placement Origin (Campus World Meters):** `placement_origin_xy_m = [-431.493128, 14.837793]` (relative to `40.4274° N, -86.9137° E`; `111,040.0 m/deg` lat, `84,743.51 m/deg` lon)
- **Local Vertical Datum (`Z = 0.00 m`):** `190.10 m NAVD88` (`623.69 ftUS`, 2018 Indiana 3DEP QL2 LiDAR surrounding finished concrete apron/sidewalk datum; all modeled geometry must satisfy `Z >= 0.00 m`)
- **Reference Index & Snapshots:** [`audit/bechtel_innovation_design_center_bidc/second_pass/reference_index.json`](../../../../audit/bechtel_innovation_design_center_bidc/second_pass/reference_index.json) (`26` local snapshots `P01..P13`, `R01`, `PLAN1..PLAN3`, `MAP1`, `A01..A04`, `D1..D4` + `7` GIS/LiDAR/OSM/HTML datasets)

---

## 1. Executive Summary, Provenance & Site Context

### 1.1 Architectural Identity & Project Chronology
The **Bechtel Innovation Design Center (`BIDC`)** is a purpose-built, 24/7 student prototyping, machining, and collaborative engineering design facility at the northeast corner of **3rd Street** and **North Russell Street** (`1090 3rd Street`).

| Attribute | Verified Value | Primary Sources |
| :--- | :--- | :--- |
| **Architect & Engineer of Record** | **Shive-Hattery Architecture and Engineering** (Project `7151300`) | `H1`, `P01`, `P08..P10` |
| **General Contractor** | **MacDougall Pierce Construction** | `G2` (Purdue Historic DB `#321`) |
| **Board of Trustees Approval** | **May 15, 2015** (originally planned as *Student Project Building*; named in honor of lead gift from the **S.D. Bechtel, Jr. Foundation**; `$18.5M` project budget) | `H1`, `H2` |
| **Construction & Occupancy** | Groundbreaking 2016 · Occupied **July 1, 2017** · Official Dedication **September 23, 2017** | `G2`, `H2`, `P03` |
| **Gross Area & Stories** | **34,465 GSF** (`3,202 m²`; Shive-Hattery cites `32,000+ SF`) across **2 above-grade stories + 1 full below-grade basement** (`1,112.12 m²` = `11,971 SF` footprint × ~2.88 gross factor) | `G1`, `G2`, `H1`, `PLAN1..PLAN3` |
| **Structural & Envelope Typology** | Structural steel frame (`HSS` / wide-flange columns, exposed round/tilted steel columns along South curtain wall) combining a **two-story contemporary silver/glass South & West public/studio front** with a **running-bond red-brick North & East industrial/office shell** | `P01..P04`, `P07..P11`, `A01`, `A03` |

> **Resolution of Legacy GIS Attribute Conflicts (`G1`):** Purdue Campus GIS `FID 912` carries legacy default attributes `NUM_LEVELS = 0` and `Extrution = 48`. Cross-checking 2018 3DEP QL2 LiDAR (`L1`), OSM `Way 693623661` (`building:levels = 2`), and Purdue's three official CAD floor plans (`PLAN1`, `PLAN2`, `PLAN3`) proves conclusively that BIDC has **2 above-grade stories** (`Main TPO Roof Z = +9.81 m`, `South Sloped Eyebrow Z = +10.42 m`, `Central Atrium Monitor Z = +11.61 m`) plus **1 completely subterranean basement** (`B003..B041`, zero exterior window wells). `Extrution = 48` (ft = `14.63 m`) is a non-physical GIS extrusion placeholder and must not be used.

### 1.2 Urban Boundaries & Immediate Site Context
- **South (`y < -17.7 m`):** Landscaped concrete entry plaza, bike racks, black ornamental campus streetlamps, and **3rd Street** pedestrian/bike corridor (`MAP1`, `P01`, `P02`, `A04`). Directly south across 3rd Street stands **Marc and Sharon Hagle Hall (`HAGL`)** (completed 2022).
- **West (`x < -18.6 m`):** **North Russell Street** sidewalk, tree lawn, and southbound street parking (`P01`, `A01`, `A03`). Directly southwest across the 3rd & Russell intersection stands the **Black Cultural Center (`BCC`, 1100 3rd St)**.
- **North (`y > +15.8 m`):** Concrete loading/service plaza (`North Plaza`) shared with **Frieda Parker Hall (`FPRK` / Honors / Meredith South corridor)** to the north (`P04`, `P05`, `P06`, `A01`, `A03`). From ~2020 onward (`A01`, `A03`, `P05`), a **white 40-ft steel shipping container** (`~12.2 m × 2.44 m`) sits east–west on the North Plaza north of `y ≈ +22 m` (`H3` *Shipping Container Policy*). **Exclusion rule:** The shipping container, yellow pipe bollards, dumpsters, and parked vehicles lie outside `FID 912` and are site props—do **not** merge them into the building asset.
- **East (`x > +17.6 m`):** Narrow north–south paved service/residential alley (`~4.5 m` clear to adjacent **Alpha Tau Omega** fraternity lot & parked cars, `A01`, `A04`).

---

## 2. Coordinate Frame, 24-Vertex Footprint (`FID 912`) & CAD Plan Registration

### 2.1 Local Coordinate Convention
All dimensions in this dossier use the repository's local centered metric frame (`+X` = East, `+Y` = North, `+Z` = Up):
- **Centroid Origin (`X = 0, Y = 0`):** `placement_origin_xy_m = [-431.493128, 14.837793]` m (`lon = -86.9187918°, lat = 40.4275336°`).
- **Footprint Bounding Box (`FID 912`):** `X ∈ [-18.612, +17.639] m` (span **`36.250 m`** E–W), `Y ∈ [-17.729, +15.810] m` (span **`33.539 m`** N–S), polygon area **`1,112.124 m²`** (`11,970.8 sq ft`).
- **Building Axis Azimuth:** BIDC is laid out parallel to the West Lafayette street grid with a slight **`-0.11°` clockwise** rotation relative to true East–North (`e04` North wall runs from `(-16.887, +15.810)` to `(+17.639, +15.745)`). Preserve exact `FID 912` vertex coordinates rather than snapping to axis-aligned rectangles.

### 2.2 Complete 24-Vertex / 24-Edge Footprint Schedule (`FID 912`)
Crucially, `FID 912` traces the **ground-level outer architectural perimeter**, including **projecting vertical portal fins/piers** (`e07..e09`, `e11..e13`, `e20..e22`), the **all-glass `1H02` entrance vestibule** (`e17..e19`), and the **`6.0°`-angled South ground-floor storefront** (`e14`). Treating all 24 edges as a uniform 2-story extrusion (as the first-pass builder did) destroys the building's entire South/SW architecture.

| Edge | Start → End | Local `(x1, y1)` → `(x2, y2)` (m) | Length (m) | Outward Az (°) | True Architectural Role (Ground vs Upper Story) |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `e00` | `v00 → v01` | `(-17.542, -8.802) → (-18.070, -8.801)` | `0.528` | `180.1°` (S) | South return jog of main West metal-panel wall `e01` behind SW portal pier |
| `e01` | `v01 → v02` | `(-18.070, -8.801) → (-18.035, +10.153)` | `18.954` | `270.1°` (W) | **Main West Wall:** 2-story flat silver-grey insulated metal panels (`Z = 0..+9.98 m`) with `14` F1 + `10` F2 barcode slot windows |
| `e02` | `v02 → v03` | `(-18.035, +10.153) → (-16.897, +10.151)` | `1.137` | `0.1°` (N) | `1.14 m` inward step from West silver metal wall (`x=-18.05`) to NW red-brick high-bay wall (`x=-16.89`) |
| `e03` | `v03 → v04` | `(-16.897, +10.151) → (-16.887, +15.810)` | `5.659` | `270.1°` (W) | **NW High-Bay West Wall:** Solid windowless red-brick wall (`Z = 0..+7.81 m`) + recessed silver rooftop louver screen (`Z = +7.32..+10.12 m`, `4` louver tiers) |
| `e04` | `v04 → v05` | `(-16.887, +15.810) → (+17.639, +15.745)` | `34.526` | `0.1°` (N) | **North Wall:** Running-bond red brick; West high-bay half (`x < +1.50 m`) tops at `Z = +7.81 m` parapet; East 2-story half (`x >= +1.50 m`) tops at `Z = +10.07 m` parapet |
| `e05` | `v05 → v06` | `(+17.639, +15.745) → (+17.579, -16.442)` | `32.187` | `90.1°` (E) | **East Wall:** 2-story running-bond red brick (`Z = 0..+10.07 m`) with `4` F1 + `7` F2 punched/stair/corner windows |
| `e06` | `v06 → v07` | `(+17.579, -16.442) → (+13.375, -16.434)` | `4.204` | `180.1°` (S) | **SE Recessed South Return:** 2-story red-brick wall (`Z = 0..+10.05 m`) framing SE corner windows (`Rm 122` F1 / `Rm 220` F2) |
| `e07` | `v07 → v08` | `(+13.375, -16.434) → (+13.372, -17.729)` | `1.295` | `90.1°` (E) | East face of **East Silver Portal Fin** (`Z = 0..+10.42 m`, silver composite metal blade framing East end of sloped South CW) |
| `e08` | `v08 → v09` | `(+13.372, -17.729) → (+12.915, -17.728)` | `0.457` | `180.1°` (S) | South nose (`0.46 m` wide) of **East Silver Portal Fin** (`y = -17.73 m` = exact top projection line of South sloped eyebrow!) |
| `e09` | `v09 → v10` | `(+12.915, -17.728) → (+12.919, -15.788)` | `1.941` | `270.1°` (W) | West cheek (`1.94 m` deep) of East Silver Portal Fin returning to recessed F1 storefront `e10` |
| `e10` | `v10 → v11` | `(+12.919, -15.788) → (+2.536, -15.769)` | `10.383` | `180.1°` (S) | **South-East F1 Storefront Wall:** Recessed under overhanging F2 sloped CW; `3` silver-framed 2×2 glazed bays separated by **red-brick piers** (`Z = 0..+3.65 m`) |
| `e11` | `v11 → v12` | `(+2.536, -15.769) → (+2.534, -17.039)` | `1.270` | `90.1°` (E) | East face of **Dark Charcoal Canopy Portal Pier** (`Z = 0..+3.85 m` only! F2 sloped CW passes *above* this pier!) |
| `e12` | `v12 → v13` | `(+2.534, -17.039) → (+2.011, -17.038)` | `0.523` | `180.1°` (S) | South nose (`0.52 m` wide at `y = -17.04 m`) of Dark Charcoal Canopy Portal Pier |
| `e13` | `v13 → v14` | `(+2.011, -17.038) → (+2.013, -15.742)` | `1.295` | `270.1°` (W) | West face of Dark Charcoal Canopy Portal Pier |
| `e14` | `v14 → v15` | `(+2.013, -15.742) → (-12.576, -14.181)` | `14.672` | `186.1°` (SSW) | **Angled Central F1 Storefront (`6.0°` cant):** `4` structural bays (`8` vision + `8` transom lites) recessed beneath dark charcoal canopy (`Z = 0..+3.35 m`) |
| `e15` | `v15 → v16` | `(-12.576, -14.181) → (-12.622, -14.597)` | `0.419` | `96.4°` (E) | East side of F1 structural column/mullion pier at junction with `1H02` vestibule |
| `e16` | `v16 → v17` | `(-12.622, -14.597) → (-13.013, -14.556)` | `0.393` | `186.0°` (SSW) | South face of F1 column pier (`0.39 m` wide) |
| `e17` | `v17 → v18` | `(-13.013, -14.556) → (-13.018, -17.010)` | `2.454` | `90.1°` (E) | **Vestibule `1H02` East Return (`Z = 0..+3.35 m`):** Glazed return with **East double entrance doors** under canopy |
| `e18` | `v18 → v19` | `(-13.018, -17.010) → (-17.384, -17.001)` | `4.366` | `180.1°` (S) | **Vestibule `1H02` South Face (`Z = 0..+3.35 m`):** `4` full-height fixed clear glass lites (NO doors on South face!) |
| `e19` | `v19 → v20` | `(-17.384, -17.001) → (-17.373, -10.682)` | `6.320` | `270.1°` (W) | **Vestibule `1H02` West Face & SW Lobby Wall:** Includes **West double entrance doors** (`y ∈ [-17.00, -14.55] m`) + SW dark pier inner face |
| `e20` | `v20 → v21` | `(-17.373, -10.682) → (-18.612, -10.680)` | `1.239` | `180.1°` (S) | South face of **SW Projecting Portal Pier** (dark charcoal F1 base + silver upper return frame) |
| `e21` | `v21 → v22` | `(-18.612, -10.680) → (-18.611, -10.222)` | `0.457` | `270.1°` (W) | West nose (`0.46 m` wide at `x = -18.61 m`) of SW Portal Fin marking North end of 4-column SW sloped curtain-wall return |
| `e22` | `v22 → v23` | `(-18.611, -10.222) → (-17.544, -10.224)` | `1.066` | `0.1°` (N) | North face of SW Portal Fin returning toward West wall |
| `e23` | `v23 → v00` | `(-17.544, -10.224) → (-17.542, -8.802)` | `1.422` | `270.1°` (W) | Recessed dark-charcoal/metal transition cheek (`1.42 m`) connecting SW Portal Fin to main West metal wall `e01` |

### 2.3 CAD Floor Plan Affine Registration (`PLAN1`, `PLAN2`, `PLAN3` → `FID 912`)
All three official Purdue CAD floor plans are North-Up orthographic vector exports (`D2`). Registering their outer structural wall centerlines/faces to `FID 912` yields isotropic pixel scales with **`±0.03–0.04 m` residual** across every corner step (`e02`, `e06`, `e08`, `e12`, `e18`):
- **`PLAN1` (`1534 × 1506 px`, Floor 1):** `x_local = -18.053 + (px - 50) / 40.688`, `y_local = +15.777 - (py - 108) / 40.447` (`NW` wall check: `-16.898 m` vs GIS `-16.892 m`, `Δ = 0.006 m`).
- **`PLAN2` (`1506 × 1515 px`, Floor 2):** `x_local = -18.053 + (px - 42) / 39.958`, `y_local = +15.777 - (py - 108) / 40.012` (`NW` wall check: `-16.877 m` vs GIS `-16.892 m`, `Δ = 0.015 m`).
- **`PLAN3` (`1496 × 1462 px`, Basement):** `x_local = -18.053 + (px - 47) / 39.958`, `y_local = +15.777 - (py - 49) / 40.012` (confirms subterranean foundation walls follow `e01..e06` with zero exterior window wells).

---

## 3. Site Grade (`Z = 0.00 m`) & 2018 3DEP QL2 LiDAR Roof / Canopy / Mechanical Constraints

### 3.1 Perimeter Ground Datum & `sp_render.py` Ground Plane Rule
From `25,353` clipped returns in `in2018_29951885_12.copc.laz` (`L1`, `EPSG:2968` / `NAVD88 ftUS` converted at `0.3048006096 m/ftUS`), Class-2 bare-earth returns immediately outside `FID 912` measure:
- **West Russell St Sidewalk (`x ∈ [-24, -18.5], y ∈ [-12, +14] m`):** `p50 = 190.21 m` (`+0.11 m`)
- **SW Plaza Corner (`x ∈ [-24, -14], y ∈ [-22, -17] m`):** `p50 = 190.21 m` (`+0.11 m`)
- **North Loading Plaza (`x ∈ [-16, +17], y ∈ [+17.5, +23] m`):** `p50 = 190.17 m` (`+0.07 m`)
- **East Service Alley (`x ∈ [+18, +23], y ∈ [-15, +15] m`):** `p50 = 190.10 m` (`0.00 m`)
- **South 3rd St Sidewalk (`x ∈ [-13, +17], y ∈ [-22, -17.8] m`):** gentle West-to-East slope from `190.19 m` (West) to `189.73 m` (SE corner), `p50 = 189.94 m` (`-0.16 m`).

Setting **`Z = 0.00 m = 190.10 m NAVD88`** centers the building cleanly at grade (`±0.15 m` total natural relief). Per Brief §1.5–1.6, because `sp_render.py` places an opaque ground plane at `Z = 0`, **keep all wall/pier/door sills at `Z >= 0.00 m` and do NOT model below-grade basement geometry**.

### 3.2 Complete LiDAR & Orthophoto Roof / Canopy / Equipment Schedule (`D1`)
Comparison of **2018 IGIO Ortho (`A02`)**, **2018 3DEP QL2 LiDAR (`L1`)**, **2023 3-inch Leaf-Off Ortho (`A01`)**, and **2025 6-inch Leaf-On COG (`A03`)** proves zero structural roof changes between 2018 and 2025. Every height below is **directly measured** from `L1`:

| Zone / Rooftop Element | Local Plan Bounds `(x, y)` (m) | Measured `Z` Above `190.10 m` (m) | LiDAR Pts (`n`) | Material, Geometry & Orthophoto Notes (`A01..A04`, `P01`, `P04`) |
| :--- | :--- | :--- | ---: | :--- |
| **Main 2-Story Roof Deck** | `x ∈ [-18.05, +17.61]`, `y ∈ [-16.44, +15.78]` (minus NW well & central monitor) | **`+9.81 m`** (`p10 = +9.77`, `p90 = +9.86`) | `1,403` | Bright **white TPO membrane** (`RGB ~235` in `A01/A03`, **NOT** dark charcoal!) with subtle tapered drainage crickets toward **3 dark cast-iron roof drains**: `(-10.83, -0.01)`, `(-11.05, -10.50)`, and `(+8.02, -10.66) m`, plus **2 East plumbing vents** at `(+12.21, -6.26)` & `(+15.33, -3.73) m`. |
| **West Metal Parapet Coping** | `x = -18.05 m`, `y ∈ [-8.80, +10.15] m` | **`+9.98 m`** (`0.17 m` curb above deck) | `38` | Silver-grey prefinished sheet-metal coping cap (`~0.40 m` wide). |
| **East & NE Brick Parapets** | `e05` (`x = +17.61`) & East half of `e04` (`x ∈ [+1.50, +17.64], y = +15.76`) | **`+10.07 m`** (`+10.05..+10.11 m`) | `94` | Red-brick parapet wall (`~0.42 m` thick) topped with warm grey/tan metal coping (`A01`, `P01`). |
| **South & SW Sloped Eyebrow Fascia** | South: `x ∈ [-18.77, +13.37], y = -17.73 m` (top edge); SW West return: `x = -18.77 m, y ∈ [-17.00, -10.22] m` | **`+10.39 m` median / `+10.42 m` outer lip** (`0.47 m` fascia depth -> soffit `+9.95 m`) | `219` | Brushed silver aluminum composite fascia framing the outward-tilted Floor 2 curtain wall and meeting the **East Silver Fin (`v07..v10`)** flush at `(+13.37, -17.73, +10.42) m`. |
| **Central 5-Sided Pentagonal Atrium Clerestory Monitor** | Irregular pentagon over `Open To Below` (`x ∈ [-8.0, +6.5], y ∈ [-6.2, +0.8] m`; exact 5 vertices below) | **`+11.61 m` (North ridge) sloping gently South to `+11.50 m`** (`~1.75 m` above main roof!) | `190` | Bright **white TPO low-slope shed roof** (`~1.0°` southward pitch) with silver metal fascia, **vertical clerestory glazing along its South and angled SW walls** admitting daylight into the central stair atrium (`P09`, `A01`, `A04`), and white/silver insulated metal North/East/NW walls. |
| **NW Sunken High-Bay Roof Well** | `x ∈ [-16.89, +1.42] m`, `y ∈ [+6.80, +15.78] m` (over `137 Multipurpose`) | **`+7.32 m`** (`p10 = +7.28`, `p90 = +7.36`; `2.49 m` below main roof!) | `144` | White/light-grey TPO sunken mechanical roof deck over the 1.5-story `137` High-Bay shop. |
| **NW Well Louvered Screen Walls (W, S, E)** | West (`x = -16.89, y ∈ [+6.80, +15.5]`), South (`y = +6.80, x ∈ [-16.89, +1.42]`), East (`x = +1.42, y ∈ [+6.80, +15.5]`) | **`+10.12 m`** (`2.80 m` tall above `+7.32 m` deck) | `42` | Clear-anodized **silver horizontal architectural louver screen** (`4` vertical louver bays along West side in `P01`, `4` horizontal louver blades/courses). |
| **NW Well Stepped-Down North Brick Parapet** | `x ∈ [-16.89, +1.50] m`, `y = +15.80 m` (`e04` west/central segment) | **`+7.81 m`** (`0.49 m` parapet above `+7.32 m` deck; **open above `+7.81 m`**!) | `19` | Red-brick North wall steps **down** from `+10.07 m` (East) to `+7.81 m` (West of `x = +1.50 m`), leaving the two RTUs visible from the North! |
| **NW RTU #1 (Large E–W Air Handler)** | `x ∈ [-10.28, -1.21] m` (`9.07 m`), `y ∈ [+9.51, +12.22] m` (`2.71 m`) | **`+10.11 m`** (`2.79 m` tall above `+7.32 m` well deck) | `61` | Light-grey painted sheet-metal packaged rooftop HVAC unit (`A01`, `A02`, `A03`). |
| **NW RTU #2 (West N–S Unit)** | `x ∈ [-14.71, -12.99] m` (`1.72 m`), `y ∈ [+9.50, +14.37] m` (`4.87 m`) | **`+8.51 m`** (`1.19 m` tall above `+7.32 m` well deck) | `23` | Light-grey sheet-metal exhaust/make-up air unit along west side of well (`A01..A03`). |
| **NE Square Mechanical Penthouse & Stacks** | Box: `x ∈ [+5.32, +8.03] m` (`2.71 m`), `y ∈ [+6.01, +9.35] m` (`3.34 m`) | Box **`+10.91 m`** (`1.10 m` above main roof); **2 Exhaust Stacks `+12.08..+12.64 m`** at `(+7.3, +7.2)` & `(+7.3, +12.6) m` | `25` | White/silver metal rooftop penthouse/doghouse over `M137` / `137B` shaft with galvanized vertical exhaust flues & guyed stacks (`A01`, `L1`). |
| **NW Cantilevered Steel Loading Canopy** | `x ∈ [-14.42, -1.21] m` (`13.21 m` w), `y ∈ [+15.78, +16.98] m` (`1.20 m` N proj) | **`+3.53 m` (wall) → `+3.45 m` (drip edge)**; soffit **`+3.35 m`** | `36` | Hot-dip **galvanized steel C-channel fascia** (`~0.18 m` deep) hung by **5 diagonal steel tie-rod/gusset brackets** anchored into North brick wall (`Z ≈ +4.4 m`), fitted with **grey cylindrical downlight cans** on underside (`P04`, `PLAN2`, `A01`). |
| **NE Cantilevered Steel Receiving Canopy** | `x ∈ [+10.83, +13.88] m` (`3.05 m` w), `y ∈ [+15.78, +16.58] m` (`0.80 m` N proj) | **`+3.47 m`** (soffit **`+3.30 m`**) | `8` | Matching galvanized steel C-channel canopy over `BIDC-5` (`143 Receiving` double doors, `PLAN2`, `A01`). |
| **North Exterior Paint-Booth (`137B`) Mechanical/Duct Assembly** | `x ∈ [-0.85, +5.82] m` (`6.67 m` w), `y ∈ [+15.85, +17.62] m` (`1.77 m` N proj) | West stack/riser (`x ∈ [-0.85, +2.25]`): **`+6.95 m`**; East housing (`x ∈ [+2.45, +5.82]`): **`+5.54 m`** (over `+3.35 m` base) | `28` | Exterior galvanized sheet-metal make-up air / paint-booth exhaust housing mounted against the windowless North brick wall outside `137B Paint Booth` (`L1`, `A01`, `A03`). |

#### Exact 5-Vertex Local Coordinates of the Central Pentagonal Atrium Monitor
Cross-registering the `PLAN2` `Open To Below` structural curb, relief-corrected `A01` (`2023 3-in`), nadir `A04` (`Esri z20`), and `190` LiDAR points (`Z > +11.0 m`) locks the 5 vertices of the `+11.50..+11.61 m` central clerestory monitor (`±0.15 m`):
1. **NW Vertex:** `(-5.30, +0.65) m` (`Z_roof = +11.61 m`)
2. **NE Vertex:** `(+5.85, +0.65) m` (`Z_roof = +11.61 m`)
3. **East Vertex:** `(+5.85, -6.10) m` (`Z_roof = +11.50 m`)
4. **South-Central Vertex:** `(-5.80, -6.10) m` (`Z_roof = +11.50 m`)
5. **West-Southwest Apex:** `(-8.00, -3.20) m` (`Z_roof = +11.55 m`, paralleling the angled monumental stair `1S01/2S01`!)
- **Monitor Clerestory Glazing Faces:** Clear aluminum-framed clerestory windows (`Z ≈ +10.10 to +11.25 m`, `1.15 m` tall beneath `+11.50 m` overhang) occupy the **South face** `(-5.80, -6.10) → (+5.85, -6.10)` and **angled SW face** `(-8.00, -3.20) → (-5.80, -6.10)` (`P09`, `A01` shadow, `A04`).

---

## 4. Per-Face, Per-Floor Opening & Curtain-Wall Schedules

> **Measurement Provenance Convention:** Horizontal local coordinates `(x, y)` and opening widths are **directly measured (`±0.04 m`)** from `FID 912` (`G1`) + CAD-registered `PLAN1/PLAN2` (`D2`), cross-checked against `P01..P07` and `A01..A04`. Roof, parapet, eyebrow, and canopy heights are **directly measured (`±0.05 m`)** from 2018 3DEP QL2 LiDAR (`L1`). Intermediate mullion, sill, and lintel elevations on South, West, and North are **photogrammetrically calibrated (`±0.08–0.12 m`)** from 2-point rectified `P01` (`D3`), brick-course ruler `P04` (`0.06773 m/course`, `D4`), and interior-to-exterior locks `P07..P13`. East/NE punched window sill/head `Z` values without direct street-level photos are explicitly marked **`[ESTIMATED from F1/F2 datum alignment]`**.

### 4.1 South Elevation & SW West Return (`3rd Street` Public Frontage — `P01..P03`, `P08`, `P10`, `P11`, `P13`, `PLAN1/2`, `D3`)

#### A. Floor 2 Outward-Sloping Silver Curtain Wall (`x ∈ [-18.05, +13.37] m`) & SW West Return (`y ∈ [-17.00, -10.22] m`)
- **Outward Tilt Profile (Measured from `PLAN2` + `L1` + `P01/P11`):**
  - At the **bottom of the Floor 2 spandrel (`Z = +3.65 m`)**, the curtain-wall glazing plane sits at **`y = -16.65 m`** along the South face (and **`x = -17.70 m`** along the SW West return).
  - As the curtain wall rises to the **eyebrow soffit (`Z = +9.95 m`)** and **eyebrow fascia lip (`Z = +10.42 m`)**, both the aluminum mullions and the interior round structural steel columns (`P08`, `P11`) **tilt outward at `~9.1°` from vertical** (`Δy = -1.08 m` over `ΔZ = 6.77 m`), reaching **`y = -17.73 m`** at `Z = +10.42 m` (flush with the South nose `e08` of the **East Silver Portal Fin** `x ∈ [+12.92, +13.37], y = -17.73 m`!) and **`x = -18.77 m`** along the SW West return!
- **Horizontal Mullion Grid (`16` South Columns + `4` SW West-Return Columns):**
  - **South Span (`x = -18.05 m` to `+12.92 m` = `30.97 m` clear glazing width inside silver border frames):** Divided into **`8` major structural bays** (`~3.87 m` center-to-center, aligned with interior tilted steel columns at `x ≈ -14.2, -10.3, -6.4, -2.5, +1.4, +5.2, +9.1 m`), each subdivided equally into **`2` vision lites (`~1.935 m` module)** = **`16` vertical curtain-wall columns** (`P01`, `P02`, `D3`).
  - **SW West Return (`y = -17.00 m` north to `y = -10.22 m` = `6.78 m` span, terminating against SW Portal Fin `e21`):** Divided into **`2` major bays = `4` vertical curtain-wall columns** (`~1.69 m` module), identically sloped outward toward Russell Street (`P01`, `P08`, `D3`).
- **Vertical Mullion Tiers (`5` Rows across all `16` South + `4` SW-Return Columns):**

| Row | Vertical Zone (`Z` m) | Height (m) | Infill & Exterior Attachment (`P01`, `P03`, `P08`, `P11`) |
| :--- | :--- | ---: | :--- |
| **Eyebrow** | `+9.95 → +10.42` | `0.47` | Brushed silver aluminum composite roof fascia (`0.47 m` tall) projecting `~0.25 m` proud of Row 5 glass. |
| **Row 5** | `+9.30 → +9.95` | `0.65` | Narrow top clerestory vision glass lite (clear low-iron double glazing, exposes interior wood/acoustic ceiling baffles). |
| **Row 4** | `+7.75 → +9.30` | `1.55` | Upper vision glass lite. **Upper Horizontal Sunshade Louver Rack** mounts at `Z ≈ +9.25 m` (`~0.75 m` horizontal projection, `5` silver tubular airfoil/pipe blades on steel outrigger brackets at every column mullion, wrapping all `16` South + `4` SW-return columns!). |
| **Row 3** | `+6.20 → +7.75` | `1.55` | Middle vision glass lite. **Lower Horizontal Sunshade Louver Rack** mounts at `Z ≈ +7.70 m` (`~0.75 m` horizontal projection, `5` silver tubular blades on outrigger brackets, wrapping all `16` South + `4` SW-return columns!). |
| **Row 2** | `+4.65 → +6.20` | `1.55` | Lower Floor 2 vision glass lite, starting flush at the **Floor 2 finished carpet slab (`Z ≈ +4.65 m`)** (`P08`, `P11`). |
| **Row 1** | `+3.65 → +4.65` | `1.00` | **Opaque Dark Charcoal/Black Spandrel Band** concealing F2 floor structure (`Z = +3.65..+4.65 m`). Across South Columns `1..7` (`x ∈ [-17.2, -4.5] m`, directly above the dark entrance canopy), carries **2-line pin-mounted brushed-silver dimensional letters** (`P01`, `P03`): Line 1 **`BECHTEL`** (`~0.34 m` cap height, `Z ≈ +4.16..+4.50 m`), Line 2 **`INNOVATION DESIGN CENTER`** (`~0.20 m` cap height, `Z ≈ +3.88..+4.08 m`). |

#### B. Floor 1 South Entrance Canopy, Vestibule `1H02`, Storefronts & SE Red-Brick Bay (`Z = 0.00..+3.85 m`)
Ordered **West → East** along the 3rd Street ground plane (`PLAN1`, `P01..P03`, `P10`, `P13`):
1. **SW Dark Charcoal Portal Corner & Entrance Canopy (`x ∈ [-18.05, +2.54] m`, South nose at `y = -17.04 m`):**
   - **Material:** Matte **dark charcoal / graphite composite metal panels** (`P01..P03`).
   - **Geometry:** Forms a bold inverted-U ground-floor portal: a `~1.2 m` wide SW vertical leg (`x ∈ [-18.61, -17.38] m` at `e20..e22`), a horizontal cantilevered canopy fascia (`Z_soffit = +3.35 m`, `Z_top = +3.85 m`, `0.50 m` fascia height, soffit fitted with recessed circular LED downlights), and the **East Canopy Portal Pier (`v11..v14`: `x ∈ [+2.011, +2.536] m`, projecting south to `y = -17.039 m`, `Z = 0.00..+3.85 m`)**.
2. **All-Glass Projecting Entrance Vestibule `1H02` (`x ∈ [-17.384, -13.018] m`, `y ∈ [-17.010, -14.556] m`, `Z = 0.00..+3.35 m`):**
   - **South Face (`e18`, `4.366 m` wide at `y = -17.005 m`):** **`4` equal fixed clear-anodized storefront lites** (`~1.09 m` wide each) over a `0.15 m` concrete curb (`Z = +0.15..+3.35 m`), with an intermediate horizontal transom bar at `Z ≈ +2.25 m`. **Zero doors on the South face** (`P01`, `PLAN1`).
   - **West Return (`e19` south segment, `y ∈ [-17.00, -14.55] m`, `2.45 m` deep at `x = -17.38 m`):** **Primary public double glass entrance doors (`BIDC-1`)** (`~1.83 m` pair width × `2.20 m` door height + `1.15 m` glazed transom above, opening west onto the Russell/3rd corner plaza, `PLAN1`, `P01`).
   - **East Return (`e17`, `y ∈ [-17.01, -14.56] m`, `2.45 m` deep at `x = -13.02 m`):** **Secondary public double glass entrance doors** (`~1.83 m × 2.20 m` + transom, opening east under the covered canopy walk alongside `e14`, `PLAN1`, `P01`, `P03`).
3. **Angled Central Storefront `e14` (`x = -12.576 → +2.013 m`, `y = -14.181 → -15.742 m`, length `14.672 m`, canted `6.0°` SSE):**
   - Sheltered beneath the dark charcoal canopy (`Z = 0.00..+3.35 m`).
   - Divided by **`3` dark-charcoal rectangular column covers** (`~0.38 m` wide) into **`4` equal structural storefront bays** (`~3.38 m` each); each bay is split by a central silver mullion into **`2` vision lites (`~1.69 m` wide)** with a horizontal transom bar at `Z ≈ +2.35 m` (`8` lower tall vision lites + `8` upper transom lites total, `P01`, `P03`, `P13`).
4. **Recessed South-East Storefront `e10` (`x = +2.536 → +12.919 m`, `y = -15.78 m`, length `10.383 m`, `Z = 0.00..+3.65 m`):**
   - Recessed `~1.95 m` north behind the overhanging Floor 2 sloped curtain wall (`P01`, `P02`).
   - **Critical Material Transition:** Between `x = +2.54 m` (East Canopy Pier) and `x = +12.92 m` (East Silver Fin), the ground-floor wall transitions to **running-bond red brick**! Divided by **`2` red-brick piers** (`~0.85 m` wide at `x ≈ +5.95 m` and `x ≈ +9.26 m`, matching `PLAN1`) into **`3` recessed silver-aluminum 2×2 storefront windows** (`~2.75 m` wide each, sill `Z ≈ +0.45 m`, mid-transom `Z ≈ +2.35 m`, head `Z ≈ +3.45 m`, `P01`, `P02`).
5. **East Silver Portal Fin (`v07..v10`, `x ∈ [+12.915, +13.375] m`, `y = -17.729 m`, `Z = 0.00..+10.42 m`):**
   - Full-height `0.46 m` wide × `1.94 m` deep brushed-silver composite vertical blade wall (`5` horizontal panel seams) terminating the South sloped curtain wall on the East (`P01`, `P02`).
6. **SE Recessed Red-Brick Return `e06` (`x = +13.375 → +17.579 m`, `y = -16.438 m`, length `4.204 m`, `Z = 0.00..+10.05 m`):**
   - Full 2-story **running-bond red-brick** bay set back `1.29 m` north of the East Silver Fin (`P01`, `P02`, `R01`, `PLAN1/2`).
   - **SE Corner Windows (wrapping `e06` South & `e05` East):**
     - **Floor 1 (`122 Conference`):** South window `x ∈ [+16.40, +17.58] m` (`1.18 m` w) meeting East window `y ∈ [-16.44, -14.76] m` (`1.68 m` w) at a slender corner mullion/pier (`Z ≈ +0.75..+3.15 m`, `PLAN1`, `P02`).
     - **Floor 2 (`220 Office/Lounge`):** South window `x ∈ [+16.46, +17.58] m` (`1.12 m` w) meeting East window `y ∈ [-16.44, -14.71] m` (`1.72 m` w) (`Z ≈ +5.40..+7.95 m`, `PLAN2`, `P02`).

---

### 4.2 West Elevation (`North Russell Street` — `e01` Silver Metal Barcode Wall & `e03` NW Red-Brick Wall)

#### A. Main West Wall `e01` (`x = -18.05 m`, `y ∈ [-8.801, +10.153] m`, length `18.954 m`, `Z = 0.00..+9.98 m`)
Clad in **light silver-grey flat insulated metal architectural wall panels** laid in **`5` equal horizontal courses** (`ΔZ ≈ 2.00 m` per course: horizontal reveal seams at `Z ≈ +2.00, +4.00, +6.00, +8.00 m`, parapet cap at `Z = +9.98 m`, `P01`, `A03`, `D3`). Punctured by **staggered narrow vertical "barcode" fixed aluminum slot windows** (`~0.18 m` exterior frame depth):
- **Floor 1 Barcode Slots (`14` openings, `Z_sill = +0.90 m → Z_head = +3.05 m`, height `2.15 m`, verified in `PLAN1`, `P01`, `P10`, `P12`):**

| Slot ID | `y_south → y_north` (m) | Center `y` (m) | Width (m) | Interior Space (`PLAN1`) |
| :--- | :--- | ---: | ---: | :--- |
| `F1-W01` | `+8.46 → +8.80` | `+8.63` | `0.35` | `103B Hot Work` (north) |
| `F1-W02` | `+7.12 → +7.47` | `+7.30` | `0.35` | `103B Hot Work` (center) |
| `F1-W03` | `+6.41 → +6.75` | `+6.58` | `0.35` | `103B Hot Work` (south) |
| `F1-W04` | `+5.29 → +5.57` | `+5.43` | `0.27` | `103 Gene Haas Manufacturing` |
| `F1-W05` | `+3.88 → +4.23` | `+4.06` | `0.35` | `103 Gene Haas Manufacturing` |
| `F1-W06` | `+2.45 → +2.99` | `+2.72` | `0.54` | `103 Gene Haas Manufacturing` (wider slot) |
| `F1-W07` | `+1.39 → +1.66` | `+1.52` | `0.27` | `103 Gene Haas Manufacturing` |
| `F1-W08` | `+0.32 → +0.62` | `+0.47` | `0.30` | `103 Gene Haas Manufacturing` |
| `F1-W09` | `-1.46 → -0.99` | `-1.22` | `0.47` | `103 Gene Haas Manufacturing` |
| `F1-W10` | `-2.37 → -2.10` | `-2.23` | `0.27` | `103 Gene Haas Manufacturing` |
| `F1-W11` | `-3.24 → -2.69` | `-2.96` | `0.54` | `103 Gene Haas Manufacturing` (wider slot) |
| `F1-W12` | `-4.62 → -4.35` | `-4.48` | `0.27` | `103` wood/lathe bay (`P12`) |
| `F1-W13` | `-6.52 → -6.05` | `-6.29` | `0.47` | `103` south-west shop (`P10`) |
| `F1-W14` | `-7.86 → -7.59` | `-7.72` | `0.27` | `103` south-west corner (`P10`) |

- **Floor 2 Barcode Slots (`10` openings, `Z_sill = +5.55 m → Z_head = +7.95 m`, height `2.40 m`, verified in `PLAN2`, `P01`, `P08`, `P09`, `A03`):**

| Slot ID | `y_south → y_north` (m) | Center `y` (m) | Width (m) | Interior Space (`PLAN2`) |
| :--- | :--- | ---: | ---: | :--- |
| `F2-W01` | `+7.53 → +8.08` | `+7.80` | `0.55` | `Open To Below` / NW high-bay gallery edge |
| `F2-W02` | `+6.40 → +6.68` | `+6.54` | `0.27` | `203E` / North edge of `203 Design Studio` |
| `F2-W03` | `+4.36 → +4.71` | `+4.53` | `0.35` | `203 Design Studio` |
| `F2-W04` | `+1.78 → +2.06` | `+1.92` | `0.27` | `203 Design Studio` |
| `F2-W05` | `+0.26 → +0.61` | `+0.43` | `0.35` | `203 Design Studio` |
| `F2-W06` | `-0.72 → -0.44` | `-0.58` | `0.27` | `203 Design Studio` (`P09`) |
| `F2-W07` | `-2.44 → -2.09` | `-2.27` | `0.35` | `203 Design Studio` (`P08`, `P09`) |
| `F2-W08` | `-4.17 → -3.62` | `-3.89` | `0.55` | `203 Design Studio` (`P08`, wider slot) |
| `F2-W09` | `-5.47 → -5.19` | `-5.33` | `0.27` | `203 Design Studio` (`P08`) |
| `F2-W10` | `-7.92 → -7.57` | `-7.74` | `0.35` | `2H01` SW collaboration lounge (`P08`) |

#### B. NW Stepped-In High-Bay West Wall `e03` (`x = -16.89 m`, `y ∈ [+10.151, +15.810] m`, length `5.659 m`)
- **Lower Wall (`Z = 0.00..+7.81 m`):** Solid, **windowless running-bond red-brick wall** (`PLAN1`, `PLAN2`, `P01`, `A03`), stepped `1.14 m` east of `e01` via North-facing return `e02`.
- **Upper Screen (`Z = +7.32..+10.12 m`):** **Silver horizontal-louvered rooftop mechanical screen** (`4` vertical bays × `4` louver blades, `P01`, `L1`, `A01`, `A03`) enclosing the West side of the NW sunken mechanical well.

---

### 4.3 North Elevation (`North Service & Loading Plaza` — `e04`, `y = +15.78 m`, length `34.526 m`)
Entire North wall is **running-bond red-brown modular face brick** (`0.06773 m/course` vertical, `0.2032 m` stretcher pitch, light grey mortar, `P04..P06`). Note the **parapet step** at **`x = +1.50 m`**: West half (`x ∈ [-16.89, +1.50] m`) tops out at **`Z = +7.81 m`** (exposing the NW mechanical well RTUs above `+7.81 m`), while East half (`x ∈ [+1.50, +17.64] m`) rises full 2-story height to **`Z = +10.07 m`** (`L1`, `A01`).

| ID | Tier / Story | `x_west → x_east` (m) | Width (m) | `Z_sill → Z_head` (m) | Type, Glazing & Hardware (`PLAN1/2`, `P04..P07`, `A01`, `D4`) |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `N-F1-D1` | Floor 1 (`137`) | `-13.90 → -10.83` | `3.07` | `0.00 → +3.20` | **Overhead Coiling Steel Door #1:** Light-grey horizontal-ribbed interlocking steel slats in galvanized jamb guides (`P04`, `P06`), beneath `+3.48 m` NW steel canopy. (`1.43 m` = `7-brick` red-brick pier separates `D1` & `D2`, carrying `LOADING ZONE` sign.) |
| `N-HB-W1` | High-Bay Upper (`137`) | `-13.90 → -10.83` | `3.07` | `+4.05 → +6.65` | **High-Bay Clerestory Transom #1:** Clear-anodized silver aluminum **`3-lite` vertical transom window** directly above `N-F1-D1` and above the `+3.48 m` canopy (`P07` interior proof!). |
| `N-F1-D2` | Floor 1 (`137`) | `-9.40 → -4.56` | `4.84` | `0.00 → +3.20` | **Wide Overhead Coiling Steel Door #2:** Wide `4.84 m` (`16 ft`) coiling steel overhead door (`P04`, `P05`, `P07`) beneath `+3.48 m` NW steel canopy. |
| `N-HB-W2` | High-Bay Upper (`137`) | `-9.40 → -4.56` | `4.84` | `+4.05 → +6.65` | **High-Bay Clerestory Transom #2:** Clear-anodized silver aluminum **`4–5 lite` vertical transom window** directly above `N-F1-D2` (`P07` interior proof showing Frieda Parker Hall brick outside!). |
| `N-F1-D3` | Floor 1 (`BIDC-4`) | `-3.11 → -1.71` | `1.40` | `0.00 → +2.20` `[+2.95 transom est.]` | **Egress Personnel Door `BIDC-4`:** Painted grey hollow-metal single/uneven-pair door at East end of NW canopy (`PLAN1`, `MAP1`). |
| `N-EXT-M1` | Exterior Mech (`137B`) | `-0.85 → +5.82` | `6.67` | `+3.35 → +6.95` (W) / `+5.54` (E) | **Exterior Paint-Booth Duct & Make-Up Air Unit:** Galvanized sheet-metal housing projecting `1.77 m` north (`y = +15.85..+17.62 m`) against solid windowless brick wall of `137B Paint Booth` (`L1`, `A01`, `A03`). |
| `N-F1-D4` | Floor 1 (`BIDC-5`) | `+11.15 → +13.53` | `2.38` | `0.00 → +2.25` `[est.]` | **Receiving Double Doors `BIDC-5` (`143 Receiving`):** Heavy-duty hollow-metal double service doors sheltered under `+3.47 m` NE galvanized steel canopy (`x ∈ [+10.83, +13.88] m`, `PLAN1/2`, `H3`, `A01`). |
| `N-F1-W3` | Floor 1 (`1S02` Stair) | `+15.79 → +17.04` | `1.25` | `+0.90 → +3.05` `[ESTIMATED]` | **NE Stairwell F1 North Window:** Silver aluminum fixed window (`PLAN1`), `0.60 m` west of NE brick corner `v05`. |
| `N-F2-W1` | Floor 2 (`241 PESC`) | `+9.50 → +10.70` | `1.20` | `+5.55 → +7.95` `[ESTIMATED]` | **Floor 2 `241 PESC` West Punched Window:** Silver aluminum punched window (`PLAN2`). |
| `N-F2-W2` | Floor 2 (`241 PESC`) | `+11.10 → +13.43` | `2.33` | `+5.55 → +7.95` `[ESTIMATED]` | **Floor 2 `241 PESC` East Paired Window:** `2-lite` silver aluminum window aligned vertically over `BIDC-5` & NE canopy (`PLAN2`). |
| `N-F2-W3` | Floor 2 (`2S02` Stair) | `+15.79 → +17.04` | `1.25` | `+5.55 → +7.95` `[ESTIMATED]` | **NE Stairwell F2 North Window:** Aligned vertically over `N-F1-W3` (`PLAN2`). |

---

### 4.4 East Elevation (`East Service Alley` — `e05`, `x = +17.61 m`, `y = -16.442 → +15.745 m`, length `32.187 m`)
Full-height 2-story **running-bond red-brown modular face brick** (`Z = 0.00..+10.07 m`, `P01`, `R01`, `A01`, `A03`). Because the narrow `~4.5 m` East alley has no public street-view imagery, horizontal positions and widths are **exact CAD measurements (`±0.04 m`) from `PLAN1` & `PLAN2` (`D2`)**, while sill/head `Z` values are **`[ESTIMATED from F1/F2 datum alignment]`**:

| ID | Story | `y_south → y_north` (m) | Width (m) | `Z_sill → Z_head` (m) | Interior Space & Configuration (`PLAN1`, `PLAN2`) |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `E-F1-W1` | Floor 1 | `+14.59 → +15.75` | `1.16` | `+0.90 → +3.05` `[EST.]` | `1S02` NE Stairwell corner-adjacent window (meets NE corner pier). |
| `E-F1-W2` | Floor 1 | `+9.13 → +9.92` | `0.79` | `+0.90 → +3.05` `[EST.]` | `1H01` North-East Elevator/Corridor Lobby narrow punched window (#1 of pair). |
| `E-F1-W3` | Floor 1 | `+7.99 → +8.80` | `0.82` | `+0.90 → +3.05` `[EST.]` | `1H01` North-East Lobby narrow punched window (#2 of pair; `0.33 m` brick mullion between `W2` & `W3`). *(Note: `y ∈ [-14.76, +7.99] m` = `22.75 m` along `1E01, 132, 130, 126, 124` is **solid windowless red brick** on F1!)* |
| `E-F1-W4` | Floor 1 | `-16.44 → -14.76` | `1.68` | `+0.75 → +3.15` `[EST.]` | `122 Conference` SE corner window (wraps around `v06` to `e06` South window). |
| `E-F2-W1` | Floor 2 | `+14.60 → +15.75` | `1.15` | `+5.55 → +7.95` `[EST.]` | `2S02` NE Stairwell F2 window (aligned over `E-F1-W1`). |
| `E-F2-W2` | Floor 2 | `+9.15 → +9.93` | `0.78` | `+5.55 → +7.95` `[EST.]` | `2H01` North-East Corridor narrow punched window (#1 of pair, over `E-F1-W2`). |
| `E-F2-W3` | Floor 2 | `+7.93 → +8.68` | `0.75` | `+5.55 → +7.95` `[EST.]` | `2H01` North-East Corridor narrow punched window (#2 of pair, over `E-F1-W3`). *(Note: `y ∈ [-7.04, +7.93] m` = `14.97 m` along `2E01, 232, 230, 226` is **solid windowless red brick** on F2!)* |
| `E-F2-W4` | Floor 2 | `-7.92 → -7.04` | `0.87` | `+5.55 → +7.95` `[EST.]` | `222 Operations Office` punched window #1 (north). |
| `E-F2-W5` | Floor 2 | `-9.04 → -8.24` | `0.80` | `+5.55 → +7.95` `[EST.]` | `222 Operations Office` punched window #2 (middle). |
| `E-F2-W6` | Floor 2 | `-10.09 → -9.37` | `0.72` | `+5.55 → +7.95` `[EST.]` | `222 Operations Office` punched window #3 (south). |
| `E-F2-W7` | Floor 2 | `-16.44 → -14.71` | `1.73` | `+5.40 → +7.95` `[EST.]` | `220` SE corner window (aligned over `E-F1-W4`, wraps around `v06` to `e06`). |

---

## 5. Defining Architectural Profiles, Depths & As-Built vs Design-Intent Audit

### 5.1 Signature Section Profiles & Relief Depths
1. **Outward-Sloping Floor 2 Curtain-Wall & Eyebrow Section (`South & SW Return`):**
   - **Section Profile:** Rises from `Z = +3.65 m` (`y = -16.65 m`) at `~9.1°` outward pitch (`tan θ = 1.08 / 6.77 = 0.160`) to `Z = +10.42 m` (`y = -17.73 m`).
   - **Mullion Relief:** Vertical aluminum mullions (`0.065 m` face width × `0.18 m` depth) stand proud of the glass by `~0.05 m` exteriorly; horizontal transoms (`0.065 m` face) sit flush with vertical caps (`P01`, `P03`).
   - **Eyebrow Fascia (`Z = +9.95..+10.42 m`):** `0.47 m` tall brushed-silver composite fascia projecting `~0.25 m` beyond the top glass plane and returning cleanly into the `0.46 m` wide **East Silver Portal Fin** (`v07..v10`, `Z = 0..+10.42 m`) and **SW Portal Fin** (`v20..v23`).
2. **Tubular Aluminum Sunshade Louver Racks (`2` Tiers on South + SW Return):**
   - Mounted at **`Z ≈ +7.70 m`** (between Rows 3 & 4) and **`Z ≈ +9.25 m`** (between Rows 4 & 5).
   - **Geometry:** Cantilevered **`0.75 m` horizontally** on laser-cut silver steel knife-plate outriggers bolted to every vertical curtain-wall mullion (`~1.935 m` spacing on South; `~1.69 m` on SW return), supporting **`5` parallel brushed-aluminum circular/elliptical louver tubes** (`~0.05 m` diameter at `~0.14 m` centers) with a `0.08 m` rectangular fascia bar along the leading edge (`P01`, `P03`, `P11`).
3. **Dark Charcoal Entrance Canopy, Portal Leg & Dimensional Signage (`P01`, `P03`, `D3`):**
   - **Canopy (`x ∈ [-18.05, +2.54] m`):** Projects up to `2.85 m` south of the angled storefront `e14` to a straight South drip line at `y = -17.04 m`; fascia height `0.50 m` (`Z = +3.35 → +3.85 m`), supported at its East end by the `0.52 m × 1.28 m` **Dark Charcoal Portal Pier** (`v11..v14`, `Z = 0.00..+3.85 m`).
   - **Pin-Mounted Dimensional Building Signage (`P01`, `P03`):** Mounted with `~0.04 m` stand-off pins onto the **Row 1 dark charcoal spandrel panels (`Z = +3.65..+4.65 m`)** across South curtain-wall columns `1..7` (`x ∈ [-17.2, -4.5] m`), left-aligned near `x = -17.0 m`:
     - **Top Line:** `BECHTEL` — bold geometric sans-serif caps (`~0.34 m` letter height, `~0.035 m` stroke depth, brushed satin aluminum, `Z ≈ +4.16..+4.50 m`).
     - **Bottom Line:** `INNOVATION DESIGN CENTER` — matching sans-serif caps (`~0.20 m` letter height, `Z ≈ +3.88..+4.08 m`).
4. **North Galvanized Steel Canopies (`NW` `13.21 m` & `NE` `3.05 m` — `P04`, `PLAN2`, `L1`, `D4`):**
   - Unpainted hot-dip galvanized structural steel **`C180 / C7` perimeter channel frame** (`0.18 m` fascia height, `Z = +3.35..+3.53 m`), corrugated metal deck soffit, **diagonal `25 mm` steel tie-rods with triangular gusset clevises** anchored into the red-brick wall `~0.95 m` above the canopy (`5` tie-rod bays across the `13.21 m` NW canopy), and surface-mounted **grey cylindrical exterior downlight cans** (`~0.16 m` dia × `0.24 m` h) centered over pier/door intervals (`P04`).

### 5.2 Design-Intent Rendering (`R01`) vs Built Reality (`P01`, `P03`, `L1`, `A01`)
Per the Research Standard, pre-completion rendering `R01` is flagged `design_intent_only: true`. Comparing `R01` against built photos and LiDAR exposes three concrete design-to-construction changes that builders must **not** copy from `R01`:
1. **Signage Location & Layout:** `R01` placed a single-line `"BECHTEL INNOVATION DESIGN CENTER"` directly on the `+3.35..+3.85 m` canopy fascia. **As built (`P01`, `P03`):** the canopy fascia is completely blank dark charcoal; the sign is a **2-line stack (`BECHTEL` / `INNOVATION DESIGN CENTER`)** mounted higher up on the **Row 1 dark spandrel band (`Z = +3.88..+4.50 m`)**.
2. **NW Rooftop Mechanical Screen Height:** `R01` depicted a much taller `5–6` blade louver box towering well above the West parapet. **As built (`P01`, `L1`):** the silver louver screen tops out at **`Z = +10.12 m`** (`4` horizontal louver blades, only `0.14 m` higher than the `+9.98 m` West metal parapet!).
3. **West Slot Window Count:** `R01` simplified the West barcode slots; **as built (`PLAN1`, `PLAN2`, `P01`, `P08..P10`, `A03`):** there are exactly **`14` Floor 1 slots** and **`10` Floor 2 slots** at the coordinates tabulated in §4.2.

---

## 6. Multi-View Material & Color Calibration Across Illumination Conditions

> **Calibration Note:** Raw camera sRGB samples vary strongly between blue-hour twilight (`P01`, `P02`), sunny autumn afternoon (`P03`), overcast plaza daylight (`P04`), and nadir spring/summer aerials (`A01`, `A03`). Physical PBR base-color targets below are reconciled across **at least two independent lighting conditions** and never derived from a single uncalibrated JPEG.

| Architectural Material | Building Locations | Daylight Appearance (`P03`, `P04`, `A01`, `A03`) | Twilight Appearance (`P01`, `P02`) | Recommended Linear/sRGB PBR Target & Roughness |
| :--- | :--- | :--- | :--- | :--- |
| **Red-Brown Modular Face Brick** (`203 × 57 × 92 mm` running bond, light-grey mortar) | North `e04`, East `e05`, NW `e03`, SE `e06`, South-East F1 piers on `e10` | Warm medium terracotta / red-brown (`sRGB ~158, 84, 68` in `P04`; `~152, 92, 78` on `A01` parapet) with crisp light-grey `10 mm` mortar joints (`sRGB ~188, 185, 178`) | Deep muted russet (`sRGB ~82, 48, 44` in shadow on `P01`/`P02`) | Brick albedo `sRGB (156, 84, 68)` (`#9C5444`) with subtle unit variation ±8%, mortar `(186, 184, 178)` (`#BAB8B2`), `roughness = 0.86` |
| **Light Silver-Grey Insulated Metal Wall Panels** (`5` horizontal courses) | Main West wall `e01`, East Silver Fin `v07..v10`, South/SW Eyebrow Fascia (`+10.42 m`) | Cool satin metallic silver-grey (`sRGB ~192, 196, 200` in `P03` & `A03`) | Reflects cool sky blue (`sRGB ~135, 148, 165` in `P01`) | Metallic fluoropolymer coat `sRGB (190, 194, 198)` (`#BEC2C6`), `metallic = 0.45`, `roughness = 0.38` |
| **Dark Charcoal Composite Metal Panels** | South Entrance Canopy (`+3.35..+3.85 m`), East Canopy Pier `v11..v14`, SW Portal Base, `e14` column covers | Matte deep graphite-charcoal (`sRGB ~58, 61, 65` in `P03`) | Near-anthracite (`sRGB ~44, 48, 54` in `P01`/`P02`) | Matte PVDF charcoal `sRGB (58, 61, 66)` (`#3A3D42`), `metallic = 0.15`, `roughness = 0.52` |
| **Clear-Anodized Aluminum Mullions, Sunshades & Louver Screens** | South/SW `16×5` CW frames, 2 sunshade racks, West/East/North window frames, NW `+10.12 m` louver screen | Bright satin anodized aluminum (`sRGB ~202, 205, 208` in `P03`, `P07`, `P12`) | Crisp cool silver (`sRGB ~150, 158, 168` in `P01`) | Clear anodized aluminum `sRGB (200, 204, 208)` (`#C8CCD0`), `metallic = 0.75`, `roughness = 0.32` |
| **Hot-Dip Galvanized Structural Steel** | NW (`13.21 m`) & NE (`3.05 m`) North Canopies, tie-rods, North coiling door guides & `137B` duct unit | Medium matte zinc-grey (`sRGB ~146, 150, 152` in `P04`, `P06`, `A01`) | N/A | Spangled/matte galvanized steel `sRGB (148, 152, 155)` (`#94989B`), `metallic = 0.65`, `roughness = 0.48` |
| **Clear Low-Iron Vision Glass vs Dark Spandrel Glass** | Vision: South/SW Rows 2–5, F1 storefronts, West slots, N clerestory; Spandrel: Row 1 (`Z=+3.65..+4.65 m`) | Vision glass has low exterior tint/reflectance (`P03`), revealing interior columns & ceilings; Row 1 spandrel is opaque near-black (`sRGB ~34, 38, 42`) | High transparency into warm `3500K`-lit studios (`P01`, `P02`); Row 1 spandrel stays opaque dark charcoal behind silver letters | Vision glass: pale neutral-green tint `sRGB (210, 224, 222)`, `alpha/transmission` per campus glass shader (`roughness = 0.06`); Row 1 spandrel: opaque dark glass/panel `sRGB (38, 42, 46)`, `roughness = 0.18` |
| **Bright White TPO Roof Membrane** | Main roof (`+9.81 m`), Central Atrium Monitor (`+11.61 m`), NW Sunken Well (`+7.32 m`), NE Penthouse (`+10.91 m`) | High-albedo chalky white (`sRGB ~234, 236, 235` across `A01`, `A02`, `A03`, `A04`) | Not visible from street | Matte weathered white TPO `sRGB (232, 234, 232)` (`#E8EAE8`), `roughness = 0.78` |

---

## 7. Interior Evidence Inventory & Glazing-Visible Shell Cues (`exterior_only` Mode — Brief §1.6)

Per Brief §1.6 and `SESSION_2026-12-08.md`, `bechtel_innovation_design_center_bidc` is scoped **`exterior_only`**, so a separate `interior_layout.md` is intentionally not created. However, BIDC has **exceptionally rich official interior documentation** already archived in this pass if an interior pass is ever scheduled later:
- **Floor Plans (`PLAN1`, `PLAN2`, `PLAN3`):** Full room numbers, door IDs, structural steel column grid, central 5-sided atrium (`Open To Below`) with angled monumental stair `1S01/2S01`, `137 Multipurpose` double-height high-bay void, `137B Paint Booth`, `103 Gene Haas Manufacturing`, `103B Hot Work`, `203 Design Studio`, `229 Prototyping`, `241 PESC`, and full basement (`B003..B041`).
- **Committed Interior / Threshold Photos (`P05..P13`):** 9 high-resolution photographs covering `137 Multipurpose`, `103 Gene Haas Manufacturing`, `1H01` South corridor, `203 Design Studio`, `2H01` South lounge, and the central atrium. (Over 45 additional shop/equipment media items were also indexed from `purdue.edu/bidc/wp-json/wp/v2/media` during research.)
- **Exterior-Glazing Support Cues (Relevant to `exterior_only` Visual Fidelity):** Because the `31 m × 6.3 m` South/SW curtain wall uses clear low-iron vision glass (`P01`, `P02`, `P03`), a simple floor slab at **`Z = +4.65 m`**, interior ceiling plane at **`Z = +9.60 m`** (warm wood/tan acoustic ceiling clouds), and the **`7` outward-tilted round grey structural columns** just inside the South glass dramatically improve exterior daylight/twilight realism without requiring full room partitioning.

---

## 8. Explicit Evidence Gaps, Uncertainties & Resolved Conflicts

| ID | Topic / Element | Status | Evidence Basis & Residual Uncertainty | Impact on Exterior Build |
| :--- | :--- | :--- | :--- | :--- |
| **GAP-1** | **East Alley Elevation (`e05`) Street-Level Photography** | Bounded (`±0.04 m` X/Y, `±0.20 m` Z) | Narrow `~4.5 m` private/fraternity alley (`x > +17.6 m`) has zero public street-level photos. **Mitigation:** Red-brick material and `+10.07 m` parapet are confirmed by `P01`, `P02`, `R01`, `A01`, and `L1`; all `4` F1 and `7` F2 window horizontal positions/widths are measured to `±0.04 m` from `PLAN1/PLAN2`; only vertical sill/head `Z` (`+0.90..+3.05 m` F1, `+5.55..+7.95 m` F2) is estimated by alignment with West/SE datums. | **Low** — Secondary alley elevation; horizontal rhythm and material are locked. |
| **GAP-2** | **East Half of North Wall (`e04`, `x ∈ [+1.5, +17.6] m`) Ground-Level View** | Bounded (`±0.04 m` X/Y, `±0.20 m` Z) | `P04..P07` document the West half (`x ∈ [-15, -4] m`) in 32-MP detail, while `x > -1 m` (`137B` exterior duct unit, `BIDC-5` receiving doors, `241 PESC` F2 windows, NE stair windows) is constrained by `PLAN1/2` (`±0.04 m` X), `L1` LiDAR (`+3.47 m` canopy, `+6.95/+5.54 m` `137B` duct unit, `+10.07 m` parapet), and `A01/A03` orthos. Window sill/head `Z` and door lite divisions on `BIDC-4`/`BIDC-5` are estimated. | **Low** — All masses, canopies, duct projections, and window widths are measured. |
| **GAP-3** | **Exact Manufacturer Codes for Brick Blend & Metal PVDF Coatings** | Unverified (spec book not public) | Shive-Hattery project manual (`7151300`) is not publicly posted. **Mitigation:** Multi-view daylight/twilight cross-calibration (`P01..P04`, `A01`, `A03`) constrains albedo, hue, mortar contrast, and roughness tightly (§6). | **Negligible** — Standard campus PBR calibration applies. |
| **CONF-1** | **GIS `NUM_LEVELS=0` & `Extrution=48` vs Reality** | **RESOLVED** | Proven legacy GIS schema placeholders; superseded by `L1` LiDAR (`+9.81 m` main roof, `+10.42 m` eyebrow, `+11.61 m` atrium monitor) and `PLAN1..PLAN3` (2 above-grade floors + 1 basement). | **Resolved** — Zero ambiguity. |
| **CONF-2** | **Design Rendering `R01` vs Built Canopy Signage & NW Louver Screen** | **RESOLVED** | Built `P01`, `P03`, and `L1` prove 2-line sign sits on Row 1 dark spandrel (`Z=+3.88..+4.50 m`)—not on the canopy fascia—and NW louver screen tops out at `Z=+10.12 m` (`4` louver blades), not higher. | **Resolved** — Follow `P01`/`P03`/`L1` exclusively. |
