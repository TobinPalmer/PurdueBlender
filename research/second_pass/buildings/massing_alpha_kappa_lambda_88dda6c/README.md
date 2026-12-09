# Alpha Kappa Lambda (Kappa Chapter House) — Second-Pass Exterior Research Dossier

- **Queue rank:** 74 · **Stable asset ID:** `massing_alpha_kappa_lambda_88dda6c` · **Second-pass owner:** Rossen · **Scope:** Full Exterior + Second-Pass Interior Evidence (`AGENT.md` 10/10 exterior + interior target; see [interior_layout.md](interior_layout.md))
- **Official identity:** Alpha Kappa Lambda (`Kappa Chapter`, `BLDG_ABBR = SOAKL`, `BUILDING_1 = 6910`), **417 Waldron Street, West Lafayette, IN 47906**; Purdue GIS `BuildingShapesZip4` **`FID 784`** (live service re-indexed as **`FID 688`**, `G1`); OpenStreetMap **`way/301841244`** (`G2`); Tippecanoe County Parcels **`79-07-19-127-027.000-026`** & **`79-07-19-127-066.000-026`** (`University Park 2nd Addition`, Wabash Township, `FinishLivingArea = 16,406 sq ft`, `Year_Built = 1968`, `G3`).
- **Reference condition:** Current post-2018 / 2022–2026 exterior condition verified across **2022 *InsideAKL* native embedded photographs** (`P1–P3`), **2023 & 2013 3-inch leaf-off IGIO state orthophotos** (`A1, A2`), **2005 & 2018 IGIO orthophotos** (`A3`), **2018 USGS 3DEP / Indiana QL2 3D LiDAR** (`D1`), **2001 Purdue *Debris* portico photograph** (`H1`), and **1977–1979 Purdue *Debris* NE courtyard photographs** (`H2`, used only for unchanged courtyard/dormitory architecture).
- **Updated:** `2026-12-09` · **Status:** Construction-ready exterior + interior specification ([interior_layout.md](interior_layout.md)) with explicit gap register. Research only; no `.blend` asset or builder script modified.

---

## 1. Identity, Parcel Boundaries, Neighbor Exclusions, and Architectural Chronology

1. **Building Identity & Historical Lineage (`417 Waldron St`):**
   - Around `1902`, the original wood-frame house on this site served briefly as the first chapter house of Purdue's Phi Gamma Delta chapter before they relocated to Russell Street in `1926`. **Kappa Chapter of Alpha Kappa Lambda** (chartered May 20, 1934) subsequently acquired `417 Waldron St` (`1950 The Logos` documents basement dining/kitchen remodeling; `1964 Debris` `H3a` shows the pre-1968 white clapboard house). After going inactive in `2018`, AKL's Kappa Chapter returned to `417 Waldron St` in `2022` (`InsideAKL` March–April 2022, `P1–P3`).
2. **Strict Neighbor & Parcel Exclusions (`Resolved Footprint Conflict`):**
   - **North Neighbor — `421 Waldron St` (`Parcel 79-07-19-127-028.000-026`, `A3, D1, G3`):** A `1923` green-roofed house stood immediately north of AKL's parking lot in `2005`, `2013`, and `2018` (`A1, A3`) and was **demolished between 2018 and 2022**, leaving an open grass lawn in `2022–2023` (`P1, A2`). However, **`421 Waldron St`'s detached green-roofed NW garage (`X ∈ [-406.7, -398.5] m, Y ∈ [170.4, 178.4] m`, ridge `Z ≈ +5.0 m`) remained standing**. Indiana's automated 2018 LiDAR polygon (`objectid 409920`) erroneously bridged across the narrow corner gap onto `421 Waldron`'s garage! Tippecanoe County Parcel `79-07-19-127-028` (`orange line in A3`), Purdue GIS `FID 784` (`G1`), OSM `way/301841244` (`G2`), and Assessor Sketch `Record 1110036736` (`G3`) prove `100%` that this garage belongs to `421 Waldron St`. **Exclude it completely.**
   - **Farther North — `425 Waldron St` (`FID 561`, `Parcel 79-07-19-127-029`):** The 2-dormer pitched-roof building visible on the far right of `P1` across the parking lot and `421` lawn is `425 Waldron St` (`Y ∈ [186, 198] m`). **Exclude completely.**
   - **East across Waldron St:** `402 Waldron St` (`Chi Omega`, `FID 683`, seen across Waldron St in `P3a` and `R1`) and `426 Waldron St` (`Latino Cultural Center`, `FID 924`). **Exclude.**
   - **West across alley:** `412 N Russell St` (`FID 552`, garage `FID 556`) and `414 N Russell St` (`FID 932`). **Exclude.**
3. **Reconciled Construction & Remodel Chronology (`Never Mix Eras`):**
   - **1967–1968 Major Addition (`H3b, H2, G3`):** In `1967–1968` (`Assessor Year_Built = 1968`), AKL constructed the **3-story red-brown brick Neo-Mansard L-shaped dormitory/chapter addition (`Volumes 2 & 3`, `312.5 m²` footprint)** onto the northwest side of the original `Volume 1` house (`H3b`).
   - **ca. 1999–2000 Exterior Harmonization Remodel (`H1, P1–P3, A3`):** Between `1999` (`1999 Debris` still showed clapboard on `Vol 1` and an older flat sign) and `2000–2001` (`2001 Debris` `H1` & `2005` ortho `A3`), **`Volume 1` was clad in matching variegated red-brown brick**, reroofed with its current `4:12` hip + East/South cross-gables, and given its **4-column fluted white classical portico**, **`+1.78 m` split-face CMU terrace**, **`AKL 1934` step plaque**, and **diagonal arched Indiana limestone monument sign**. Simultaneously, **`Volume 2`'s East facade** gained its **1st-floor shingle mansard pent canopy** and **centered 3rd-floor blind white-tympanum gable pediment** above relocated white `ΑΚΛ` wall letters (`compare H2a/b 1977–79 vs P1 2022`).
   - **2013 → 2018 Roof Membrane Upgrade (`A1 vs A2/A3`):** `Volume 2`'s flat roof deck was dark grey EPDM in `2005–2013` (`A1`) and reroofed in **bright white TPO/PVC single-ply membrane** by `2018–2023` (`A2, A3`), matching `Volume 3`. **Target the current 2022–2026 condition (`white TPO on both flat decks, brick-clad Vol 1 + portico, updated Vol 2 East wall & monument sign`).**

---

## 2. Coordinate Contract, Footprint Reconciliation, and 3-Volume Plan Layout

- **Campus-World Coordinate Contract (`modular/AGENTS.md` & `manifest.json`):**
  - `manifest.json` registers `massing_alpha_kappa_lambda_88dda6c` with `"kind": "massing"` and `"placement_transform": "identity; object coordinates retained in campus world space"`.
  - Geographic origin: `40.4274° N, -86.9137° W`; `X = (lon + 86.9137) * 84812.6335` m (`+X` East), `Y = (lat - 40.4274) * 111040.0` m (`+Y` North), `+Z` Up in metres.
  - **Required Collection & Root Hierarchy (`Reviewer Gate 9`):** Inside `Asset_massing_alpha_kappa_lambda_88dda6c`, create `AssetRoot` at campus-world `(0.0, 0.0, 0.0)` identity transform and parent all mesh objects to it while keeping vertex coordinates in campus world space.
  - **Vertical Datum (`Z = 0.00 m`) & `sp_render.py` Ground Constraint:** `Z = 0.00 m` is defined as **`189.450 m NAVD88`** (East front sidewalk / porch walk apron grade). Because `sp_render.py` places `SP_Ground` at the minimum `Z` of all geometry in `Asset_<id>`, **every vertex must satisfy `Z >= 0.00 m`**.
- **Footprint Reconciliation & `no_footprint_regression` Gate Note (`A3, G1–G3`):**
  - **Purdue GIS `FID 784` (`G1`, 20 verts):** `475.96 m²` (`X ∈ [-403.55, -379.73] m, Y ∈ [131.33, 169.28] m`) — traces structural brick walls + stepped East portico & terrace!
  - **OpenStreetMap `way/301841244` (`G2`, 18 verts):** `527.21 m²` (`X ∈ [-404.072, -380.011] m, Y ∈ [131.460, 170.591] m`; `IoU = 0.8776` with `FID 784`) — **matches `manifest.json` `source_bounds_world_m` to `0.001 m`!**
  - **Tippecanoe Assessor `Layer 37` Sketches (`G3`, Record `1110036736`):** Decomposes `417 Waldron` into `Vol 1` (`136.78 m²`), `Portico` (`17.18 m²`), `North Terrace` (`3.90 m²`), `1968 Addition` (`312.46 m²`), and `NE Re-entrant Entry` (`6.50 m²`).
  - **Building Grid Rotation:** Walls are rotated **`~1.8°` counter-clockwise** from cardinal axes (`East walls face azimuth ~88.2°`, `North walls face ~358.2°`; follow exact `FID 784` / `OSM way/301841244` vertex bearings so roof/wall corners stay orthogonal!).

| Structural Volume / Component | Campus-World `X` Span (m) | Campus-World `Y` Span (m) | Plan `W_EW × L_NS` (m) | Stories & Roof Type | Key Measured `Z` Heights (m above `189.45 m`) | Sources |
|---|---|---|---|---|---|---|
| **Vol. 1 — SE Chapter Parlor Block** | `[-396.10, -383.85]` | `[131.50, 143.80]` | `12.25 × 12.30 m` | **2 stories** + raised base; `4:12` N–S hip + E & S cross-gables | Terrace/1F FFE **`+1.78`**; 2F FFE `+4.55`; Eave **`+6.75`**; Main ridge **`+9.00`**; S gable `+7.95` | `P1–P3, H1, A1–A3, D1, G1–G3` |
| **Vol. 1A — East Portico & Terrace** | `[-383.85, -379.80]` (`steps to -377.6`) | `[133.35, 143.80]` (`portico [135.2, 140.7]`) | `4.05 × 10.45 m` terrace (`4.05 × 5.50 m` portico) | **1.5-story classical portico** over split-face CMU terrace | Walk apron `+0.48`; Terrace **`+1.78`**; Railing `+2.75`; Entablature `+6.45..+6.80`; Portico ridge **`+8.22`** | `P1–P3, H1, A1, A2, D1, G1` |
| **Vol. 2 — Middle L-Shaped 3F Wing** | West stem `[-403.65, -393.00]`; East arm `[-393.00, -385.65]` | West stem `[142.70, 158.00]`; East arm `[143.80, 152.85]` | `18.00 m` E–W max (`10.65 m` W stem + `7.35 m` E arm) | **3 stories**; flat white TPO deck + 3F Neo-Mansard skirt | 1F FFE `+1.05` (`E pent +2.85..+4.15`); 2F `+4.35`; 3F `+7.45`; Mansard eave **`+8.35`**; Deck **`+10.65`**; Rim **`+10.80`**; Chimney **`+12.86`** | `P1, H2, A1–A3, D1, G1–G3` |
| **Vol. 2B — NE Re-Entrant Entry** | `[-393.00, -391.75]` | `[151.00, 155.20]` | `1.25 × 4.20 m` | **3-story stairwell/entry** projection in courtyard corner | Entry grade **`+0.10`**; Storefront head `+2.95`; Mansard tie-in `+10.55` | `H2a, H2b, D1, G3` |
| **Vol. 3 — North 3-Story Dorm Wing** | `[-401.55, -392.75]` | `[158.00, 170.40]` | `8.80 × 12.40 m` (`steps ~2.1 m E of Vol 2 W wall`) | **3 stories**; flat white TPO deck (`-0.71 m` step) + E mansard rim | 1F FFE `+1.05`; 2F `+4.25`; 3F `+7.35`; Mansard eave `+8.25`; Flat deck **`+9.94`**; E mansard rim **`+10.55`**; N hatch curb **`+11.68`** | `H2a, A1–A3, D1, G1, G2` |
| **Ancillary — S Patio, HVAC & E Sign** | Patio `[-396.2, -382.2]`; Sign `[-378.2, -376.6]` | Patio `[128.6, 131.5]`; Sign `[140.0, 141.6]` | Low brick patio wall + 2 AC units; diagonal monument sign + pole | Site architecture within `417 Waldron` parcel | S patio wall `+1.35`; AC units `+1.55`; Monument sign piers **`+2.05`**; Flagpole **`+9.50`** | `P1, P3a, A1–A3, D1` |

---

## 3. 2018 USGS 3DEP / Indiana QL2 LiDAR & Multi-Vintage Orthophoto Measurements

- **LiDAR Provenance (`D1`):** Purdue iDiF / USGS 3DEP Indiana Statewide QL2 LiDAR, tile `in2018_29951885_12.copc.laz` (`acquired April 2018`), native horizontal CRS `EPSG:2968` (`NAD83(HARN) / Indiana West ftUS`), vertical datum `NAVD88 (Geoid12B ftUS)`, converted with exact `1 ftUS = 1200/3937 m = 0.3048006096 m`. Cropped scene: `65,845` points (`1,734` single-return building points).
- **Measured Surrounding Bare-Earth Grades (`cls == 2` medians):**
  - East Waldron sidewalk & front lawn (`X ∈ [-380.0, -372.0]`): **`189.41–189.45 m NAVD88`** → **defined as `Z = 0.00 m`**.
  - NE Parking court (`X ∈ [-392.0, -376.0], Y ∈ [146.5, 169.5]`): `189.53 m NAVD88` (`Z = +0.08 m`).
  - South & West parking/alley aprons (`Y < 130.5` & `X < -404.2`): `190.10 m NAVD88` (`Z = +0.65 m` gentle natural rise to West; keep building wall bases cleanly grounded to `Z = 0.00 m` so `sp_render.py` shows zero floating gaps, and model the low `+0.65..+1.35 m` South brick retaining/patio curb where visible).
- **Least-Squares 3D Roof Plane Fits (`D1`):**
  1. **Vol. 1 Main Roof (`4.0:12` / `18.3°` pitch):**
     - West slope (`n = 39`, **RMSE `0.020 m`**): `18.43°` (`4.00:12`, downward azimuth `270.9°`).
     - East slope north of portico (`n = 35`, **RMSE `0.012 m`**): `18.24°` (`3.96:12`, downward azimuth `92.9°`).
     - South hip slope (`n = 48`, RMSE `0.082 m`): `16.71°` (`3.60:12`), intersected on the SE half (`X ∈ [-390.8, -384.2] m`) by the **South Cross-Gable** (`centered at X = -387.5 m`, ridge `Z ≈ +7.95 m`, `A2, D1`).
     - Main N–S ridge along `X = -391.4 m, Y ∈ [136.8, 143.8] m`: **`Z = +9.00 m`** (`median +8.96 m, max +9.08 m`); boxed eave overhang `~0.38 m` at **`Z = +6.75 m`**.
  2. **Vol. 1A East Classical Portico Gable (`n = 57`):**
     - Horizontal E–W ridge along `Y = 138.0 m, X ∈ [-387.8, -379.8] m`: **`Z = +8.22 m`** (`±0.03 m`); steep `~35°–38°` (`8.5:12`) North & South gable slopes descending to entablature cornice at **`Z = +6.65..+6.80 m`**.
  3. **Vol. 2 Flat Deck, Mansard Rim & Chimney:**
     - Interior white TPO deck (`n = 327`, **RMSE `0.025 m`**): **`Z = +10.65 m`** (`pitch 0.21°`, dead flat).
     - Perimeter 3rd-floor Neo-Mansard shingle skirt (`~68°` steep slope, `~0.45 m` horizontal run from lower boxed soffit at `Z = +8.35 m` up to upper coping rim): **`Z_rim = +10.80 m`** (`p90 = +10.92 m`; centered East blind gable pediment apex **`Z ≈ +11.25 m`** in `P1`).
     - **East Brick Chimney (`n = 4` direct top returns at `X ∈ [-385.5, -384.9], Y ∈ [146.4, 147.6] m`):** **`Z_top = +12.86 m`** (`2.06 m` above `+10.80 m` mansard rim!).
     - **Vol. 2 Rooftop Exhaust Curbs (`A1, A2, D1`):** Spun-aluminum/sheet-metal exhaust curbs (`0.65×0.65 m`, `0.45–0.85 m` tall above deck) at `(-398.6, 144.8)`, `(-396.4, 150.8, Z=+11.11 m)`, twin vents `(-399.6, 152.6)` & `(-398.6, 153.2)`, north fan `(-398.6, 155.4, Z=+11.78 m)`, and NW corner curb `(-402.2, 158.8, Z=+11.10 m)`. *(Note: the old Yagi TV antenna boom seen in 2013 `A1` at `(-402.5, 145.8)` is absent in 2023 `A2`; omit or model only its small `0.4 m` mounting post).*
  4. **Vol. 3 Flat Deck, East Mansard Screen & North Hatch Curb:**
     - Interior white TPO deck (`n = 146`, **RMSE `0.017 m`**): **`Z = +9.94 m`** (`exact 0.71 m step down from Vol. 2!`).
     - East Neo-Mansard shingle cornice screen along `X = -392.8 m`: peaks at **`Z_rim = +10.55 m`** (`+0.61 m` parapet screen above the `+9.94 m` rear deck, `H2a, D1`), while West/North gravel-stop metal coping sits at **`Z ≈ +10.12 m`**.
     - Rooftop curbs (`A1, A2, D1`): Two small `0.55×0.55 m` exhaust curbs near SE corner at `(-394.2, 161.4)` & `(-394.2, 162.8)`, plus a **`1.8 m × 1.1 m` rectangular roof-access hatch / mechanical curb** centered at the North parapet `(-396.8, 169.3 m, Z_top = +11.65 m)`.

---

## 4. Per-Face, Per-Volume & Per-Floor Opening Schedules

All coordinates below are in **campus-world metres** (`+X` East, `+Y` North, `Z = 0.00 m` = `189.45 m NAVD88` East walk grade). Scan directions are stated explicitly per elevation.

### 4.1 East Principal Frontage — Volume 1 (`X = -383.85 m` Brick Wall behind `X = -379.80 m` Portico; scanning South `Y=131.5` → North `Y=143.8 m`)

| ID | Floor / Zone | `Y` Span (m) | `Z` Sill → Head (m) | Size (`W × H`) | Architectural Specification (`P1, P2, P3, H1, A1, A2`) | Status |
|---|---|---|---|---|---|---|
| `V1_E1_W0` | 1F South of Portico | `[132.8, 134.0]` | `+2.35 → +3.95` | `1.20 × 1.60 m` | `1/1` rectangular window in red-brown brick (`white casing, dark bronze sash, cream interior blinds`) `[EST symmetric w/ V1_E1_W3]`. | **Estimated (`[EST]`)** |
| `V1_E1_W1` | 1F Portico S Bay | `[135.55, 136.65]` | `+2.35 → +4.15` | `1.10 × 1.80 m` | Tall **`1/1` sash window** between `Col 1` (`Y=135.3`) and `Col 2` (`Y=136.9`): `0.09 m` white exterior casing, `0.10 m` brick reveal, dark bronze/brown sash, horizontal cream venetian blinds (`confirmed from exterior H1 & interior foyer P3b right window!`). | **Verified (`H1, P3b`)** |
| `V1_E1_ENT` | 1F Portico Center Recessed Entry | `[136.95, 138.95]` (recessed `~0.65 m` W to `X = -384.50`) | `+1.78 → +4.45` | `2.00 × 2.67 m` alcove | **Recessed Main Chapter Entrance (`P2, P3b, H1`):**<br>• Center dark stained paneled wood entrance door (`0.98 × 2.10 m`, `Z = +2.05..+4.15 m` above 3 interior marble foyer risers) flanked by **two full-height vertical clear/frosted sidelights** (`0.38 × 2.10 m` each, `P3b`).<br>• Topped across the outer alcove plane (`Z = +3.55..+4.45 m` in `P2, H1`) by a **wide white-framed 2-pane rectangular transom/picture window** (`1.90 × 0.90 m`, vertical center mullion). | **Verified (`P2, P3b, H1`)** |
| `V1_E1_W2` | 1F Portico N Bay | `[139.25, 140.35]` | `+2.35 → +4.15` | `1.10 × 1.80 m` | Tall **`1/1` sash window** between `Col 3` (`Y=139.0`) and `Col 4` (`Y=140.6`), matching `V1_E1_W1` (`visible in P2 right bay, H1 right bay, and P3b left foyer window!`). | **Verified (`P2, P3b, H1`)** |
| `V1_E1_W3` | 1F North Terrace Bay | `[141.40, 142.65]` | `+2.45 → +3.85` | `1.25 × 1.40 m` | Silver-anodized `2-light` horizontal sliding window above the open North extension of the `+1.78 m` terrace (`visible on left side of P1 behind white corner pilaster!`). | **Verified (`P1`)** |
| `V1_E2_W1..W3` | 2F Wall Flanking Portico Roof | `S: [132.8, 134.0]`; `N: [141.4, 142.65]` | `+4.95 → +6.25` | `1.25 × 1.30 m` | Upper 2nd-floor windows in brick bays south and north of the intersecting `+8.22 m` portico gable roof (`north bay tucked below +6.75 m white soffit; keep clean 2-light / 1-over-1 sash `[EST]`). | **Estimated (`[EST]`)** |

### 4.2 East Principal Frontage — Volume 2 (`X = -385.65 m`, `Y ∈ [143.80, 152.85] m`; scanning South → North)

| ID | Floor / Zone | `Y` Span (m) | `Z` Span (m) | Size (`W × H`) | Architectural Specification (`P1, H2a, H2b, D1`) | Status |
|---|---|---|---|---|---|---|
| `V2_E2_W1` | 2F South of Chimney | `[144.45, 145.85]` | `+4.90 → +6.15` | `1.40 × 1.25 m` | **2-light horizontal sliding window** (`natural silver-anodized mill-finish aluminum perimeter & center vertical interlock rail`, `0.09 m` brick reveal, no shutters, pale curtain backing; `P1`). | **Verified (`P1`)** |
| `V2_E3_W1` | 3F South of Chimney | `[144.45, 145.85]` | `+7.00 → +8.20` | `1.40 × 1.20 m` | **2-light horizontal sliding silver-aluminum window** vertically aligned above `V2_E2_W1`, head tucked `0.15 m` below the `+8.35 m` Neo-Mansard soffit (`P1`). | **Verified (`P1`)** |
| `V2_E_CHIM` | Full-Height Engaged Brick Chimney | `[146.15, 147.85]` (`1F base`); `[146.45, 147.75]` (`shaft`) | `0.00 → +12.86` | `1.70 → 1.30 m` N–S × `0.60 m` E proj | **Stepped-Shoulder Multi-Tone Brick Chimney (`P1, H2b, D1`):** Projects `0.60 m` East (`to X = -385.05 m`). At `Z = +3.55 → +4.25 m`, the south side steps inward `0.40 m` via a **`~42°` sloped pale Indiana limestone weather-table cap** (`P1, H2b`), continuing as a `1.30 × 0.60 m` brick shaft through the Neo-Mansard cornice up to **`Z_top = +12.86 m`** (`thin precast stone flue cap`). | **Verified & Measured (`P1, H2b, D1`)** |
| `V2_E1_PENT` | 1F North of Chimney | `[147.85, 152.85]` | `+2.80 → +4.15` (`pent`) | `5.00 × 1.35 m` | **1st-Floor Dark-Charcoal Shingle Mansard Pent Canopy** (`~68°` slope projecting `0.55 m` East at `Z = +2.80 m` over solid brick ground wall, capped by a `0.14 m` tan/bronze horizontal flashing fascia at `Z = +4.15 m`, `P1`). | **Verified (`P1`)** |
| `V2_E2_AKL` | 2F–3F Brick Sign Wall | `[148.20, 152.50]` | `+5.85 → +6.95` (`letters`) | `~3.20 × 1.05 m` span | **Windowless red-brown running-bond brick wall** bearing **three raised 3D white serif Greek letters `Α Κ Λ`** (`~1.05 m` tall, `0.08 m` relief depth, centered horizontally under the blind pediment; `P1`). | **Verified (`P1`)** |
| `V2_E3_PED` | 3F Neo-Mansard & Blind Pediment | `[143.80, 152.85]` (`pediment [149.1, 151.6]`) | `+8.35 → +10.80` (`apex +11.25`) | `9.05 m` run (`2.50 m` pediment) | Steep (`~68°`) **dark-charcoal architectural-shingle Neo-Mansard cornice** with a **centered triangular pedimented blind dormer** (`recessed smooth white tympanum panel framed by dark bronze-brown rake fascia boards, apex Z ≈ +11.25 m`; `P1`). | **Verified (`P1, D1`)** |

### 4.3 North-East Parking-Court Elevations — Volume 2 North, Re-Entrant Entry & Volume 3 East (`H2a, H2b, A1, D1, G3`)

1. **Volume 2 North Wall (`Y = 152.85 m`, scanning East `X = -385.65 m` → West `X = -391.75 m`):**
   - **East Curtain-Wall Spandrel Bay (`X ∈ [-388.35, -386.15] m`, `2.20 m` wide, `Z = +0.90 → +8.30 m`, `H2a`):** Full **3-story vertical glazed & white-spandrel curtain bay** divided by dark-bronze vertical mullions into **3 equal columns (`~0.70 m` each)**:
     - `1F` glazing (`Z = +1.05..+2.95 m`) → **white insulated spandrel panels** (`Z = +2.95..+4.25 m`) → `2F` glazing (`Z = +4.25..+5.75 m`) → **white insulated spandrel panels** (`Z = +5.75..+7.00 m`) → `3F` glazing (`Z = +7.00..+8.30 m`, right up to mansard soffit).
   - **Middle Brick Pier (`X ∈ [-391.75, -388.35] m`):** Solid red-brown brick wall beneath the continuous `+8.35 → +10.80 m` shingle mansard skirt (`H2a, H2b`).
2. **NE Re-Entrant Corner Stairwell & Entrance (`Vol. 2B`, `X ∈ [-393.00, -391.75] m, Y ∈ [151.00, 155.20] m`, `H2b, G3`):**
   - **1st-Floor East-Facing Storefront Entrance (`X = -391.75 m, Y ∈ [152.85, 154.95] m, Z = +0.10 → +2.95 m`, `H2b`):** Dark-bronze aluminum frame containing a **left full-height dark-tinted glass sidelight panel (`0.95 m` wide)** and a **right 6-panel Colonial wood/metal door (`1.00 m` wide)** beneath a **2-lite horizontal glass transom (`Z = +2.20..+2.95 m`)**, topped above `+2.95 m` by a steep charcoal-shingle wall cladding (`H2b`).
   - **Vertical Stairwell Strip Window (`Y = 152.85 m` crease, `Z = +3.50 → +8.30 m`, `0.55 m` wide, `H2b`):** Narrow vertical white-spandrel-and-glass slot lighting the interior stair tower.
3. **Volume 3 East Parking-Court Wall (`X = -392.75 m`, scanning Re-Entrant `Y = 155.20 m` → North Corner `Y = 170.40 m`, `H2a, D1`):**
   - **Continuous 3F Steep Shingle Neo-Mansard Cornice (`Z = +8.25 → +10.55 m`):** Runs uninterrupted across the entire `15.2 m` East face of Volume 3 (`H2a, D1`).
   - **Northern 3-Story Dormitory Window/Spandrel/PTAC Stack (`Y ∈ [166.30, 168.10] m`, `1.80 m` wide, `H2a`):**
     - **3F (recessed Dormer Cutout in Mansard, `Z = +7.35 → +9.65 m`):** `2-light` silver-aluminum horizontal slider (`Z = +8.45..+9.65 m`) directly over a **white spandrel panel** (`Z = +7.35..+8.45 m`).
     - **2F (`Z = +4.45 → +6.45 m`, narrower `0.85 m` centered slot):** Single fixed/casement window over a **3-cell vertical PTAC louver grille** (`white frame, H2a`).
     - **1F (`Z = +0.20 → +3.25 m`, `1.80 m` wide):** `2-light` horizontal window (`Z = +2.15..+3.25 m`) over a **tall white spandrel panel** (`Z = +0.85..+2.15 m`) + base louver (`Z = +0.20..+0.85 m`).
   - **Southern Half of Vol 3 East Wall (`Y ∈ [155.20, 165.50] m`):** Deeply shaded in `H2a`, **now resolved by the 1969 *The Logos* architectural completion drawing (`I3`)**, which confirms **1 matching southern 3-story dormitory window/spandrel stack at `Y ∈ [159.60, 161.40] m`** (`ctr Y ≈ 160.50 m`, identical to the northern stack at `Y ≈ 167.2 m`!).

### 4.4 South Elevations — Volume 1 (`Y = 131.50 m`) & Volume 2 Step-Out (`Y = 142.70 m`) (`A2, P1, D1`)

1. **Volume 1 South Facade (`Y = 131.50 m`, scanning West `X = -396.10 m` → East `X = -383.85 m`, `A2`):**
   - **3 Symmetrical Window Bays × 2 Floors** (`white exterior casings, 1/1 dark sash, cream interior blinds; resolved in sunlit off-nadir 2023 3-inch ortho A2`):
     - **Bay 1 (`West`, ctr `X = -393.80 m`):** `1F` (`1.30 × 1.65 m, Z = +2.25..+3.90 m`) & `2F` (`1.20 × 1.40 m, Z = +4.85..+6.25 m`).
     - **Bay 2 (`Center-East under South Cross-Gable`, ctr `X = -389.20 m`):** `1F` (`1.50 × 1.65 m` paired/wide window, `Z = +2.25..+3.90 m`) & `2F` (`1.20 × 1.40 m, Z = +4.85..+6.25 m`).
     - **Bay 3 (`East under South Cross-Gable`, ctr `X = -385.80 m`):** `1F` (`1.30 × 1.65 m, Z = +2.25..+3.90 m`) & `2F` (`1.20 × 1.40 m, Z = +4.85..+6.25 m`).
   - **SE South Cross-Gable Attic Louver (`ctr X = -387.50 m, Z = +6.85..+7.45 m`):** White rectangular louvered attic vent (`0.60 × 0.60 m`) centered in the brick cross-gable peak (`A2`).
   - **South Walled Brick Patio & SW HVAC Condensers (`A1, A2, D1`):** Low running-bond brick garden wall (`Z = +0.00..+1.35 m`, `0.10 m` pale limestone coping) enclosing `X ∈ [-396.2, -382.2], Y ∈ [128.6, 131.5] m`; **two `0.95×0.95×0.95 m` grey-white split-system HVAC condenser cubes** on concrete pad at `X = -397.1 m, Y = 129.3` & `130.6 m`.
2. **Volume 2 South Step-Out (`Y = 142.70 m, X ∈ [-403.65, -396.10] m`) & Upper 3F Return (`X ∈ [-396.10, -385.65] m`):**
   - **West Step-Out (`X ∈ [-403.65, -396.10] m`, `A2`):** Topped by `+8.35 → +10.80 m` dark-shingle Neo-Mansard slope, with **1 centered 3-story vertical `1.65 m`-wide paired-window & white-spandrel stack** at **`X_ctr = -399.85 m`** (`visible white spandrel band in A2`).
   - **Upper 3F Wall Above Vol 1 Roof (`Y = 143.80 m, X ∈ [-388.2, -386.6] m`, `P1`):** **`1` silver-aluminum `2-light` horizontal sliding window** (`1.40 × 1.20 m, Z = +7.00..+8.20 m`) plus dark-brown vertical downspout at `X = -386.0 m` (`directly visible on far left edge of P1!`).

### 4.5 West Alley Elevations — Volume 2 (`X = -403.65 m`) & Volume 3 (`X = -401.55 m`) (`A1, D1`)

- **Volume 2 West Dormitory Wall (`X = -403.65 m`, scanning South `Y = 142.70 m` → North `Y = 158.00 m`, `A1`):**
  - Topped by continuous `+8.35 → +10.80 m` Neo-Mansard shingle cornice.
  - **5 Verified 3-Story Vertical Paired-Window & White-Spandrel Dormitory Stacks** (`each 1.70 m wide`: `1F/2F/3F` `2-light` silver-aluminum sliders `1.20 m` tall separated by `1.10 m` white spandrel panels at `Z = +3.15..+4.25 m` & `+6.25..+7.35 m`, directly resolved in `A1` 3-inch off-nadir ortho!):
    - `W2_S1`: **`Y_ctr = 145.20 m`** · `W2_S2`: **`Y_ctr = 147.80 m`** · `W2_S3`: **`Y_ctr = 150.40 m`** · `W2_S4`: **`Y_ctr = 153.80 m`** · `W2_S5`: **`Y_ctr = 157.00 m`**.
- **Volume 3 West Dormitory Wall (`X = -401.55 m`, stepped `2.10 m` East, `Y ∈ [158.00, 170.40] m`, `A1`):**
  - **2 Three-Story Vertical Window/Spandrel Stacks** resolved in `A1` brightness scan at **`Y_ctr = 162.20 m`** and **`Y_ctr = 169.00 m`** (`with solid brick pier between Y = 163.2 and 168.0 m`).
- **Volume 1 West Return (`X = -396.10 m, Y ∈ [131.50, 142.70] m`) & Volume 3 North Wall (`Y = 170.40 m, X ∈ [-401.55, -392.75] m`):**
  - Screened from aerial off-nadir angles (`UNSEEN`); model clean variegated red-brown running-bond brick without fabricated windows (`preserving the verified North parapet mechanical/hatch curb at X = -396.8, Y = 169.3..170.4 m`).

---

## 5. Signature Architectural Profiles, Multi-View Materials & Interior/Glazing Note

1. **Signature Geometric Profiles Requiring Real 3D Depth (`Never Bake Flat`):**
   - **East Classical Portico (`Vol 1A`, `P2, P3a, H1, D1`):** `4` freestanding **square fluted white columns** (`0.38 × 0.38 m` shafts with `5` recessed vertical flutes per face, `0.48 m` moulded base plinths & necking/capitals, `Z = +1.78 → +6.45 m` at `X_ctr = -380.15 m`, `Y = 135.30, 136.95, 138.95, 140.60 m`) + `2` matching `0.12 m`-deep fluted pilasters on the brick wall (`X = -383.85 m, Y = 135.30 & 140.60 m` + NE corner pilaster at `Y = 143.65 m` in `P1`), supporting a `0.35 m`-tall stepped white classical entablature, `0.35 m` boxed soffit, and white-tympanum pedimented gable (`ridge +8.22 m`).
   - **Split-Face CMU Terrace, Picket Railings & `AKL 1934` Plaque (`P2, P3a`):** Terrace wall (`Z = 0.00..+1.66 m`) in grey split-face CMU (`0.20 × 0.40 m` blocks) with `0.12 m` overhanging cast-stone coping (`+1.66..+1.78 m`), `0.97 m`-tall white metal vertical-picket guardrails (`0.04 m` rails, `0.02 m` pickets @ `0.11 m` o.c.), `7`-riser concrete steps (`X = -379.80 → -377.60 m`, `Y ∈ [136.95, 138.95] m`) with white tubular pipe handrails, and flush `0.55 × 0.35 m` grey limestone **`Α Κ Λ / 1934`** step tablet at `X = -377.2 m, Y = 137.95 m`.
   - **Diagonal Arched Limestone Monument Sign & Flagpole (`P1, P3a, A1`):** Centered at **`(-377.40, 140.80 m)`**, rotated so front faces `~115°` (ESE toward Waldron St): `2.15 m` wide × `1.55 m` tall curved-arch Indiana limestone tablet (`0.22 m` thick) set on a continuous beveled limestone sill (`Z = +0.42..+0.56 m`) over a 2-course brick base (`Z = 0.00..+0.42 m`), flanked by two **`0.62 × 0.62 m` brick piers** (`Z = 0.00..+1.93 m`) with `0.70 × 0.70 × 0.12 m` beveled limestone caps (`Z_top = +2.05 m`). Engraved black serif `ΑΚΛ / ALPHA KAPPA LAMBDA / KAPPA CHAPTER EST. 1934` + polychrome green/gold shield crest on front; plain limestone on back (`P3a`). Behind center at `(-378.40, 140.20 m)`: `0.12 m` tapered dark-bronze flagpole to **`Z = +9.50 m`** with gold ball finial (`P1, P3a`).
2. **Multi-View Material & Colour Specification (`Photographic Visual Estimates — Not Calibrated Spectrophotometry`):**
   - **Variegated Multi-Tone Red-Brown Wirecut Brick (`P1, P2` overcast vs `A1, A2` direct sun):** Rich russet-red to plum-brown/charcoal-flecked running-bond masonry (`course 0.068 m`, `brick_w 0.203 m`, `roughness ~0.86`, base linear sRGB approx `(0.24, 0.095, 0.075)` with `0.18` clinker color variation and warm light-grey mortar `(0.44, 0.42, 0.39)`).
   - **Neo-Mansard & Vol 1 Pitched Shingles (`P1, A2`):** Deep charcoal-slate architectural asphalt shingles (`linear sRGB ~(0.045, 0.050, 0.056)`, `roughness ~0.88`).
   - **Vols 2 & 3 Flat Roof Membranes (`A2, A3`):** Weathered off-white TPO/PVC membrane (`linear sRGB ~(0.72, 0.73, 0.74)`, `roughness ~0.68`).
   - **Indiana Limestone (`Sign, Caps, Chimney Shoulder` — `P1, P3a`):** Warm buff-grey limestone (`linear sRGB ~(0.52, 0.50, 0.45)`, `roughness ~0.78`).
   - **Split-Face CMU Terrace (`P2`):** Medium neutral cool grey (`linear sRGB ~(0.22, 0.23, 0.24)`, `roughness ~0.90`).
   - **White Architectural Trim, Columns, Railings, `AKL` Letters & Spandrel Panels (`P1, P2, H2a`):** Crisp painted off-white (`linear sRGB ~(0.80, 0.80, 0.78)`, `roughness ~0.42`).
   - **Window Frames & Downspouts (`P1, H2b`):** Natural anodized **silver-aluminum** (`metallic ~0.75, roughness ~0.32, linear sRGB ~(0.58, 0.60, 0.62)`) on Vols 2–3 `2-light` sliders; **dark bronze-brown** (`linear sRGB ~(0.06, 0.045, 0.04)`) on NE storefront entry, mansard rake fascia, flagpole, and downspouts.
3. **Second-Pass Interior Layout & Through-Glazing Specification ([interior_layout.md](interior_layout.md)):**
   - **Full Interior Evidence (`I1–I7`):** See [interior_layout.md](interior_layout.md) for the complete 4-level vertical reconciliation (`16,406 sq ft` Assessor GFA across `Vol. 1` `1F=+1.78 / 2F=+4.55 m` + sunken `+1.15 → +5.75 m` double-height East marble foyer `I1/P3b`, `Vols. 2 & 3` `1F=+1.05 / 2F=+4.28 / 3F=+6.95..+7.35 m` + `Vol. 2B` `+0.15 m` storefront exit `I2`, `1968` two-story central entryway & `2F` terrazzo gallery `I4`, `1F` formal living room & fireplace hearth, `64`-man capacity in `5` two-man study-room areas + separate `Vol. 3` cold-air sleeping dormitories `I3`, and unmodeled `Z ≈ -1.85 m` lower-level dining/kitchen/lounge `I6`).
   - **Through-Glazing & Slab Clearance (`Rule 7 & §1.5`):** Use reflective/transmissive architectural glass (`sp_kit.mat_glass`) with partially open cream/dark curtains and horizontal venetian blinds (`P1, P3b, I1, I7`), omit the `Vol. 1` `2F` slab inside the East Foyer clerestory well (`X ∈ [-387.8, -383.85], Y ∈ [136.6, 139.3] m`), and conceal `Vols. 2–3` slabs (`+1.05, +4.28, +6.95/+7.35 m`) strictly inside opaque white spandrel bands so zero slabs cut across glazing.

---

## 6. Explicit Gap and Conflict Register

| ID | Affected Face / Feature | Why Unresolved & Sources Checked | Modeling Rule & Impact |
|---|---|---|---|
| **GAP-1** | **Vol. 3 North Elevation (`Y = 170.40 m`) & Vol. 1 West Short Return (`X = -396.10 m`)** | Facing private grass lot (`421 Waldron`) and shaded rear parking apron; Tippecanoe County `Layer 49` Ricoh camera file paths (`R0022011–14.JPG`) return HTTP `404` on public WFS, KartaView returns HTTP `401`, and `A2`'s northward sensor slant looks parallel/away from North wall. | **Low visual impact:** Roofline, `X = -396.8 m` North hatch curb, and footprint are measured to `±0.02 m` in LiDAR (`D1`). Model clean uninterrupted variegated brick without invented windows. |
| **GAP-2** | **Vol. 2 East 1F Wall Behind Monument Sign (`X = -385.65 m, Y ∈ [144.0, 152.5] m`)** | Screened by monument sign & `1F` mansard pent in `2022` (`P1`). *(Note: `Vol. 3` East's southern 3-story window/spandrel stack at `Y ≈ 160.5 m` is now **resolved** by the 1969 *The Logos* completion drawing `I3`).* | **Minor impact:** `1F` mansard pent (`P1`) and solid brick backing for the `1F` Formal Living Room (`I3`) are verified; keep lower brick bays behind sign clean rather than inventing unverified doors/ornament. |
| **GAP-3** | **Baseline Footprint Discrepancy (`LiDAR 409920` vs `FID 784` / `OSM way/301841244`)** | First-pass asset (`bounds Y_max = 178.42 m`) included `421 Waldron St`'s detached NW garage (`IoU = 0.7573`), whereas `manifest.json` `source_bounds_world_m` (`Y_max = 170.59 m`) matches `OSM way/301841244` (`417 Waldron` only). | **Document in `change_log.md` & `TODO_handoff.md`:** Build strictly within `417 Waldron St` (`FID 784` / `OSM way/301841244`) and cite Tippecanoe Parcel `79-07-19-127-028` (`A3`) so reviewers verify `no_footprint_regression` against the true building footprint (`source_bounds_world_m`). |
