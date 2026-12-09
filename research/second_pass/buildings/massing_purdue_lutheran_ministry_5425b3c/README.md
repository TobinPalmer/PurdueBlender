# Purdue Lutheran Ministry ("The Little Yellow House") — Second-Pass Exterior Research Dossier

**Queue rank:** 56 · **Stable asset ID:** `massing_purdue_lutheran_ministry_5425b3c` · **Second-pass owner:** Rossen · **Scope:** Exterior + Interior (`AGENT.md` 10/10 exterior & interior target)
**Reference condition:** Purdue Lutheran Ministry (PLM), **330 West Fowler Avenue, West Lafayette, IN 47906** — current 2024–2026 exterior and interior condition (`V1–V3` March 2026 street-level stations; `P2, P3, IN1, IN2, IN11` live `www.plm.org` 2025 photos & sign emblem; `IN3–IN10` official 2024 PLM Annual Report interior photos), cross-calibrated with 2018 USGS 3DEP / Indiana QL2 LiDAR (`D1`), Tippecanoe County Assessor Sketch GIS (`G4_sketch`), 2013 & 2023 3-inch and 2018 6-inch IGIO state orthophotos (`A1, A2`), archived 2007 move-in room inventory (`I4_moving2007`), and archived 2017 close facade photograph (`P1` / `V4`).
**Updated:** `2026-12-09` · **Status:** Construction-ready exterior + interior specification (`see interior_layout.md`) with explicit gap register for occluded rear/slot wall bays and unphotographed closed-door rooms.

---

## 1. Identity, Reference Condition, Parcel Boundaries, and Chronology

1. **Verified Identity:** The target asset is **Purdue Lutheran Ministry (PLM)**, locally known on `www.plm.org` as **"The Little Yellow House"**, an ELCA campus ministry student center at **330 West Fowler Avenue** (`I1, I2, P1–P3, V1, V2`).
   - **Disambiguation from related Lutheran assets:** It is completely distinct from **Our Saviour Lutheran Church** (`massing_our_saviour_lutheran_church_118afa2`, partnering congregation east down the block at **300 W Fowler Ave**), **University Lutheran Church** (`university_lutheran_church`, **460 Northwestern Ave**), and **Redeemer Lutheran Church** (`redeemer_lutheran_church`).
   - **Historical PLM address disambiguation (2001–2004 Wayback captures):** Internet Archive CDX crawls of `plm.org` from 2001–2004 (`plm.org/images/412Russell/*`) show PLM previously occupied a different house at *412 N Russell St*. None of those pre-2005 images depict 330 W Fowler Ave and none may be used for this asset.
2. **Neighboring Structures Excluded from Asset:**
   - **East neighbor (`326 W Fowler Ave`, Tippecanoe Parcel `79-07-19-233-005.000-026`, `G3`):** A larger 2.5-story grey-tan clapboard house with red-brick porch piers and a 3-window front gable dormer stands immediately east across a narrow **`~0.85 m` separation slot** (`V1, V3, A1, D1`). Exclude completely.
   - **West neighbor (`400 Northwestern Ave`, Parcel `79-07-19-233-003.000-026`, `G3`):** Large 1928 red-brick Tudor fraternity/residence across PLM's paved West driveway/parking lot (`V1, P2`). Exclude completely.
3. **Chronology & Facade Alterations (1910 → 2013 → 2017 → 2026):**
   - Tippecanoe County Assessor GIS Layers 63/68/69/80 (`G3`) record `330 W FOWLER AVE` (`StKey 790719233004000026`, Lutz Plat, Wabash Township) with `Year_Built = 1910` and `FinishLivingArea = 1616` sq ft (nominal tax attributes, not measured plans; commercial aggregator `X1` lists 1925 without archival backing). Notice the lower mailbox in `P1` reads `330 1/2`, consistent with a converted two-story American Foursquare house that once had an upper flat (`explaining the 2nd-floor North balcony deck and exterior rear stair!`).
   - **Structural continuity (2013–2026):** Georeferenced IGIO orthophotos from **2013 (`A1`, 3-inch)**, **2018 (`A2`, 6-inch)**, and **2023 (`A2`, 3-inch)** plus **2018 LiDAR (`D1`)** and **March 2026 Street View (`V1–V3`)** prove the 3-volume massing, hipped roofs, West chimney, South enclosed porch, and North rear balcony deck + exterior staircase have remained **structurally unchanged since at least 2013**.
   - **Signage & minor trim updates (`2017 P1` → `2025–2026 P2/P3/V1`):**
     - Between 2017 (`P1`) and 2025–2026 (`P2, V1`), the South front sign changed from the horizontal `LuMin` / `PURDUE LUTHERAN MINISTRY / 330 West Fowler Avenue` banner to the **current white sign featuring the yellow house-and-chimney roofline over a rainbow watercolor cross-heart + `Purdue LUTHERAN MINISTRY` + cursive `plm.org`** (`P2, P3, V1`).
     - The white vinyl lettering (`PLM / OFFICE HOURS / PASTOR MIKE`) on the right entry sidelight in `P1` (2017) was removed (`clean transparent glass in P2 and V1`), and the lower small `330 1/2` mailbox was removed while the upper horizontal black wall mailbox remained (`P2, V1`). **Target the current 2025–2026 condition (`V1, V2, V3, P2, P3`).**

---

## 2. Coordinate Frame, Footprint Registration, and 3-Volume Plan Subdivision

- **Project Local Coordinate Frame (`modular/AGENTS.md`):**
  - Campus origin: `40.4274° N, -86.9137° W`; `KX = 111412.84 * cos(radians(40.4274)) = 84812.6335 m/deg`, `KY = 111040.0 m/deg`.
  - Asset placement origin (`ANCHOR_XY`, centroid of OSM `way/860901812`): **`[345.768593, 45.942800] m`**.
  - Local axes: **`+X` East**, **`+Y` North**, **`+Z` Up** in metres; `AssetRoot_massing_purdue_lutheran_ministry_5425b3c` at local `(0.0, 0.0, 0.0)` identity matrix.
  - **Vertical Datum (`Z = 0.00 m`) & `sp_render` Ground Constraint:** `Z = 0.00 m` is set at the **South front concrete patio / sidewalk grade (`186.54 m NAVD88`)**. Per `AGENT_BRIEF.md` §1.5/§1.6, `sp_render.py` places `SP_Ground` at the lowest `Z` of all meshes in `Asset_<id>`, so **no mesh vertex in `Asset_<id>` may go below `Z = 0.00 m`**.
- **OSM `way/860901812` Vertices in Local Metres (`G1`; Purdue `BuildingShapesZip4` `G2` has 0 features for this non-university parcel):**
  - `NW`: `(-4.1854, +6.0350) m` · `NE`: `(+4.1260, +6.0794) m` · `SE`: `(+4.1854, -6.0350) m` · `SW`: `(-4.1260, -6.0794) m`
  - Footprint wall-axis rotation: `~0.3°` CCW from cardinal (`8.31 m` E–W × `12.11 m` N–S; area `100.7 m²`).
  - *Registration Note (`A1, A2, D1`):* 2018 LiDAR roof eaves show the physical house roof centered at `x ≈ +0.25 m` (`~0.25 m` East of the generalized OSM polygon centerline), which is typical `±0.3 m` community-OSM digitization tolerance. To pass the **`no_footprint_regression` gate**, **keep the structural shell X centerline aligned to the verified OSM ring (`x ∈ [-4.16, +4.16] m`)** rather than translating the building laterally in local space; apply LiDAR roof/chimney/stair dimensions symmetrically/proportionally within the OSM local X frame.

### Critical Discovery: Three Distinct Volumes (Not One 12.1 m 2-Story Box!)

Cross-checking `V2` (full West + SW oblique), `A1/A2` (3-inch orthophotos), and `D1` (2018 QL2 LiDAR) proves that the `y ∈ [-6.08, +6.08] m` OSM polygon + South projection consists of **three stepped volumes**:

| Volume | Local `X` Wall Bounds (m) | Local `Y` Wall Bounds (m) | Stories / Roof Form | Key Measured `Z` Elevations (m above `186.54 m` South Patio) | Supporting Sources |
|---|---|---|---|---|---|
| **Vol. 1 — Main 2-Story American Foursquare Block** | `[-4.16, +4.16]` (`8.31 m` E–W) | `[-5.85, +3.65]` (`9.50 m` N–S) | **2 stories**; **4-sided hipped roof** (`8.2:12` / `34.4°` pitch) with `1.39 m` N–S ridge | Foundation top `+0.80 m`; Eave soffit `+6.25 m`; Fascia/gutter `+6.35 m`; Short N–S ridge **`+9.25..+9.35 m`**; West chimney top **`+9.91 m`** | `D1, A1, A2, V1, V2, V3` |
| **Vol. 2 — 1-Story South Enclosed Front Porch / Sunporch** | `[-4.16, +4.16]` (`8.31 m` E–W, flush w/ main block) | `[-7.75, -5.85]` (`1.90 m` S projection; eave to `-8.03 m`) | **1 story fully enclosed**; **3-sided hipped shingle roof** (`4.6:12` / `21.1°` pitch) | Foundation top `+0.80 m`; Entry threshold **`+1.08 m`**; Soffit `+3.36 m`; Gutter/eave **`+3.55 m`**; Roof tie-in at main S wall **`+4.18 m`** | `V1, V2, V3, P1, P2, A1, D1` |
| **Vol. 3 — 1-Story North Rear Wing + Rooftop Balcony Deck** | `[-3.95, +3.75]` (`~7.70 m` E–W, slight ~0.2–0.4 m side inset) | `[+3.65, +6.06]` (`2.41 m` N projection to OSM N edge) | **1 story enclosed** + **flat membrane roof deck** w/ perimeter guardrail & W-to-E exterior stair | Foundation top `+0.80 m`; Flat deck **`+3.91 m`**; Balcony guardrail **`+4.97 m`** (`1.06 m` tall); 2F N door hood **`+4.67 m`**; Rear stair `Z = +3.95 → 0.00 m` | `V2, A1, A2, D1` |

- **Footprint Gate Note (`no_footprint_regression`):** Baseline `buildings.json` `local_bounds_m` are `X: [-4.540, +4.540] m`, `Y: [-8.419, +6.379] m`, `Z: [0.020, +7.250] m`. Keeping `X` eaves within `[-4.58, +4.58] m`, South stairs/porch within `Y ≈ [-8.85, -5.85] m` (or `-8.42 m` if strict Y-min parity is preferred; document attached stairs/rear landing in `change_log.md`), and North stair flight along `y ∈ [+6.06, +7.25] m` preserves the exact OSM wall footprint while capturing the real building's attached front/rear egress stairs.

---

## 3. 2018 USGS 3DEP / Indiana QL2 LiDAR & Multi-Vintage Orthophoto Constraints

- **Dataset & Provenance (`D1`):** Purdue iDiF / USGS 3DEP Indiana Statewide QL2 LiDAR, tile `in2018_30001885_12` (` acquired 2018-04-20`), horizontal CRS `EPSG:2968` (NAD83(HARN) / Indiana West ftUS), vertical datum `NAVD88 (Geoid12B)` in US survey feet (`1 ftUS = 1200/3937 m = 0.30480061 m`). Total cropped scene: `6,424` points (`321` above-ground building returns `dz > 1.5 m`).
- **Measured Site Grade Elevations (`cls == 2` bare-earth medians):**
  - South patio / sidewalk (`y ∈ [-11.5, -6.2] m`, `n=58`): **`186.538 m NAVD88`** (**defined as `Z = 0.00 m`**).
  - W Fowler Ave roadway (`y ∈ [-18.0, -11.0] m`, `n=148`): `186.459 m` (`Z = -0.08 m`).
  - West asphalt driveway (`x ∈ [-10.0, -4.5] m`, `n=160`): `186.385 m` (`Z = -0.15 m`, virtually level; model grade cleanly at `Z = 0.00 m` per `SP_Ground` rule).
  - North rear parking lot (`y ∈ [+6.3, +14.0] m`, `n=150`): `186.507 m` (`Z = -0.03 m`).
  - East separation slot (`x ∈ [+4.1, +6.5] m`, `n=28`): `186.485 m` (`Z = -0.05 m`).
- **Least-Squares 3D Plane Fits to Main 2-Story Hipped Roof (`147` pure facet returns, chimney excluded):**
  - **West Hip Facet (`n=28`, RMSE `0.053 m`):** `pitch = 34.07°` (`8.11:12`)
  - **East Hip Facet (`n=38`, RMSE `0.028 m`):** `pitch = 34.80°` (`8.34:12`)
  - **South Hip Facet (`n=45`, RMSE `0.054 m`):** `pitch = 34.04°` (`8.11:12`)
  - **North Hip Facet (`n=36`, RMSE `0.082 m`):** `pitch = 35.59°` (`8.59:12`)
  - **Constructive Roof Specification (Symmetric in OSM Local Frame):**
    - Boxed eave perimeter (`0.42 m` overhang beyond `±4.16 m` / `[-5.85, +3.65] m` walls): `x ∈ [-4.58, +4.58] m` (`9.16 m` span), `y ∈ [-6.27, +4.07] m` (`10.34 m` span) at **eave fascia top `Z = +6.35 m`** (soffit underside `Z = +6.23 m`).
    - Uniform **`34.4°` (`8.22:12`, slope `0.685`)** 4-sided hip slopes rise `(4.58 * 0.685) = 3.14 m` to a **short North–South main ridge** at `x = 0.00 m`, **`y ∈ [-1.69, -0.51] m` (`1.18–1.39 m` long)**, **`Z_ridge = +9.30 m`** (matching observed top shingle returns `+9.21..+9.24 m` and plane apex `+9.35 m`, plus visible ridge cap shingles in `A1`!).
- **Measured Rooftop Penetrations (`D1 + A1 + V1 + V2`):**
  1. **West-Slope Red-Brick Dual-Flue Chimney:** Centered on West hip slope (`local OSM-aligned x ∈ [-2.55, -1.75] m`, width `0.80 m` E–W; `y ∈ [-0.65, -0.10] m`, depth `0.55 m` N–S), rising vertically through the roof to **crown top `Z = +9.91 m`** (`0.61 m` higher than the `+9.30 m` main ridge!). Topped by a `0.08 m` light-grey precast mortar cap (`0.03 m` overhang) with **two dark square `0.20×0.20 m` flue openings side-by-side East–West** (`A1`).
  2. **Static Slant-Back Roof Louver Vents (`~0.40×0.40×0.14 m` weathered grey/aluminum):**
     - South hip facet: `(x = +0.00 m, y = -3.65 m)` (`visible in V1, V3, A1`).
     - East hip facet: `(x = +1.70 m, y = -0.95 m)` (`visible in A1`).
     - Near-ridge West/North vents: two smaller `0.30×0.30 m` vents at `(x = -0.55 m, y = -1.25 m)` and `(x = -0.55 m, y = +0.35 m)` + one `0.08 m` diameter vertical plumbing vent pipe (`0.35 m` tall) at `(x = -0.85 m, y = +1.20 m)` (`A1`).
- **1-Story South Enclosed Porch Hipped Roof (`D1`, `n=21`, RMSE `0.016 m`):**
  - Eave perimeter: `x ∈ [-4.44, +4.44] m`, front eave `y = -8.03 m` (`0.28 m` overhang past `y = -7.75 m` porch wall) at **fascia/gutter `Z = +3.55 m`** (perforated white soffit underside `Z = +3.36 m`).
  - **3-sided hipped roof** (`front slope 21.13° = 4.64:12` + `45°` plan hip diagonals from SW and SE porch corners) rising to meet the 2-story South wall (`y = -5.85 m`) along a horizontal head flashing line (`x ∈ [-2.26, +2.26] m`) at **`Z = +4.18 m`** (`0.32 m` below 2nd-floor window sills!).
- **1-Story North Rear Wing Deck, Guardrail, Door Hood & Exterior Stair (`D1 + A1 + V2`):**
  - Flat dark-grey membrane roof deck across `x ∈ [-3.95, +3.75] m, y ∈ [+3.65, +6.06] m` at **`Z = +3.91 m`** (`14` interior returns all `3.90–3.96 m`, `< 2 cm` scatter!).
  - Open vertical-picket balcony guardrail (`top cap rail Z = +4.97 m`, `1.06 m` above deck) along West (`x = -3.90 m`), North (`y = +6.02 m`, interrupted at `x ∈ [-1.95, -0.20] m` for stair landing), and East (`x = +3.70 m`).
  - Sloped shingle **2nd-floor balcony door hood** projecting from 2nd-floor North wall (`x ∈ [+0.40, +2.25] m, y ∈ [+3.65, +4.65] m`, `Z = +4.67 m` at wall sloping to `+4.38 m` at front edge, `6` LiDAR hits + `A1` roof rectangle).
  - **North Exterior Staircase:** Top deck landing projects north (`x ∈ [-1.95, -0.20] m, y ∈ [+6.06, +7.00] m`, `Z = +3.91..+3.95 m`, guardrail `Z = +4.92 m` on West & North); straight `~1.05 m` wide wooden stair run (`y ∈ [+6.15, +7.25] m`) descends **West-to-East** from `x = -0.20 m` (`Z = +3.91 m`) down to grade at `x = +2.80 m` (`Z = 0.00 m`, `~19–20 risers`, open sloped handrails to `Z_rail = Z_tread + 0.92 m`; directly resolved by 6 monotonic LiDAR returns `4.26 → 3.69 → 3.18 → 2.55 → 1.64 → 0.53 m` and `A1`!).

---

## 4. Per-Face & Per-Floor Opening Schedules

All coordinates below are in **OSM-registered local metres** (`x ∈ [-4.16, +4.16] m` main/porch width; `Z = 0.00 m` at South patio grade). Reproducible scan direction is stated per face.

### 4.1 South Elevation — 2nd Floor Main Wall (`y = -5.85 m`, scanning West `-X` → East `+X`)
| ID | Feature | `X` Opening Span (m) | `Z` Sill → Head (m) | Dimensions (`W × H`) | Sash / Trim / Shutter Specification (`V1, V3, P1`) | Status |
|---|---|---|---|---|---|---|
| `S2_W1` | West 2F Window | `[-2.70, -1.58]` (ctr `-2.14`) | `+4.50 → +5.97` | `1.12 × 1.47 m` | **1-over-1 (`1/1`)** white double-hung sash (horizontal meeting rail at `Z = +5.23 m`, **NO vertical muntin**; `0.09 m` white side/head/sill casing; `0.08 m` glass reveal; cream horizontal mini-blinds behind glass). Flanked by **two `0.38 × 1.50 m` dark navy 2-panel louvered shutters** (`[-3.08, -2.70]` & `[-1.58, -1.20] m`). | **Verified (`V1, P1`)** |
| `S2_W2` | East 2F Window | `[+1.29, +2.41]` (ctr `+1.85`) | `+4.50 → +5.97` | `1.12 × 1.47 m` | Identical **`1/1`** white double-hung sash + cream interior blinds + **two `0.38 × 1.50 m` dark navy 2-panel louvered shutters** (`[+0.91, +1.29]` & `[+2.41, +2.79] m`). | **Verified (`V1, V3, P1`)** |

### 4.2 South Elevation — 1st Floor Enclosed Front Porch (`y = -7.75 m`, scanning West `-X` → East `+X`)
| ID | Feature | `X` Span (m) | `Z` Span (m) | Dimensions (`W × H`) | Architectural Detail & Depth (`V1, V3, P1, P2, P3`) | Status |
|---|---|---|---|---|---|---|
| `S1_D1` | Glazed Entry + Right Sidelight | `[-3.68, -1.80]` | `+1.08 → +3.24` | `1.88 × 2.16 m` overall frame | White perimeter casing (`0.09 m` wide) recessed `0.06 m` inside lap siding:<br>• **Left Door Leaf (`[-3.60, -2.50] m`, `1.10 × 2.08 m`):** White-painted aluminum/wood stile-and-rail full-light glass door (`0.12 m` stiles, `0.22 m` bottom kick rail, horizontal push bar at `Z = +2.02 m`, vertical silver D-pull handle on right stile at `x = -2.57 m, Z = +1.95..+2.22 m`, 3 silver hinges on left).<br>• **Right Sidelight (`[-2.44, -1.88] m`, `0.56 × 2.08 m`):** Full-height **clear/lightly-tinted glass** (`clean in 2025–2026 P2/V1`, NOT opaque navy!). | **Verified (`V1, P1, P2`)** |
| `S1_SGN` | PLM Sign, Sconce & Mailbox | `[-1.68, -0.05]` | `+2.15 → +3.02` | `1.63 × 0.87 m` sign | Flat rectangular white signboard (`0.025 m` proud of siding) bearing current **`Purdue LUTHERAN MINISTRY` yellow house-outline + rainbow cross-heart + `plm.org` graphic (`P2, P3, V1`)**. Above center (`x = -0.86 m, Z = +3.14..+3.26 m`): small white rectangular porch light fixture (`0.22 × 0.12 × 0.10 m`). Below right (`x ∈ [-0.72, -0.28] m, Z = +1.76..+1.98 m`): matte black horizontal wall-mount mailbox (`0.44 × 0.22 × 0.10 m`). | **Verified (`V1, P2, P3`)** |
| `S1_W1` | Projecting 4-Pane White Box Window | `[+0.25, +3.05]` | `+1.48 → +3.08` (glazing); apron to `+1.18` | `2.80 × 1.60 m` (`+0.24 m` projection) | **Shallow white-painted wood box bay projecting `0.24 m` south (`to y = -7.99 m`)**:<br>• Divided into **4 equal vertical tall fixed/casement panes** (`each clear glass ~0.58 × 1.46 m` separated by `0.09 m` white vertical mullions; **NO horizontal sash rail**; horizontal mini-blinds behind glass).<br>• Coved white cornice header (`Z = +3.08..+3.36 m`) meets the porch soffit directly.<br>• Projecting white sill (`Z = +1.44..+1.48 m`) over a flat white wood apron skirt (`Z = +1.18..+1.44 m`) supported underneath by **3 white triangular/sloped wood corbel brackets** (`x ≈ +0.42, +1.65, +2.88 m`, `Z = +0.92..+1.18 m`, visible in `P2` & `V1`). | **Verified (`V1, V3, P1, P2`)** |

### 4.3 West Elevation (`x = -4.16 m` Main & Porch; `x = -3.95 m` North Rear Wing; scanning North `+Y` → South `-Y`)
| ID | Volume / Floor | `Y` Span (m) | `Z` Span (m) | Dimensions (`W × H`) | Specification (`V2, A1`) | Status |
|---|---|---|---|---|---|---|
| `W1_REAR` | 1F North Rear Wing | `[+3.65, +6.06]` | `+0.80 → +3.91` | `2.41 m` wall run | **0 openings** (solid yellow horizontal lap siding over `Z = 0.00..+0.80 m` dark charcoal foundation; white fascia along `Z = +3.91 m`; open picket balcony guardrail `Z = +3.91..+4.97 m`). | **Verified (`V2, A1`)** |
| `W2_W1` | 2F Main — North Bay | `[+0.90, +2.00]` (ctr `+1.45`) | `+4.48 → +5.95` | `1.10 × 1.47 m` | **`1/1`** white double-hung window + cream interior blinds, flanked by **`0.36 × 1.50 m` dark navy 2-panel louvered shutters** (`[+2.00, +2.36]` & `[+0.54, +0.90] m`). | **Verified (`V2, A1`)** |
| `W1_W1` | 1F Main — North Bay | `[+0.90, +2.00]` (ctr `+1.45`) | `+1.50 → +2.95` | `1.10 × 1.45 m` | **`1/1`** white double-hung window vertically aligned under `W2_W1`, flanked by **`0.36 × 1.48 m` dark navy shutters**. Directly below in foundation (`y ∈ [+1.18, +1.72] m, Z = +0.28..+0.60 m`): **light-grey rectangular masonry/metal basement vent block (`0.54 × 0.32 m`)** (`V2`). | **Verified (`V2, A1`)** |
| `W_SGN` | West Wall PLM Sign | `[-1.85, +0.45]` (ctr `-0.70`) | `+3.05 → +4.20` | `2.30 × 1.15 m` | White rectangular framed signboard (`0.03 m` proud of siding) centered between bays and floors: left circular **gold/blue/red/white Lutheran Rose emblem** (`~0.80 m` dia); right 4-line dark navy text `Purdue / Lutheran / Ministry / www.plm.org`. | **Verified (`V2, A1`)** |
| `W2_W2` | 2F Main — South Bay | `[-3.50, -2.40]` (ctr `-2.95`) | `+4.48 → +5.95` | `1.10 × 1.47 m` | **`1/1`** white double-hung window + dark navy shutters (`[-2.40, -2.04]` & `[-3.86, -3.50] m`). | **Verified (`V2, A1`)** |
| `W1_W2` | 1F Main — South Bay | `[-3.50, -2.40]` (ctr `-2.95`) | `+1.50 → +2.95` | `1.10 × 1.45 m` | **`1/1`** white double-hung window + dark navy shutters (`vertically aligned under W2_W2`). | **Verified (`V2, A1`)** |
| `WP_W1` | 1F South Porch West Wall | `[-7.09, -6.41]` (ctr `-6.75`) | `+1.95 → +2.57` | `0.68 × 0.62 m` | **Single small white-framed 2-light (`vertical center mullion`) slider/casement window**, `0.07 m` white casing, **no shutters** (`V2`). | **Verified (`V2`)** |

### 4.4 East Elevation (`x = +4.16 m` Main & Porch; `x = +3.75 m` North Rear Wing)
- **1-Story South Porch East Return (`y ∈ [-7.75, -5.85] m`):** **Verified `0` windows** (`V1, V3`) — solid yellow horizontal lap siding over `Z = 0.00..+0.80 m` dark charcoal foundation, white vertical SE corner board, white gutter, vertical white downspout near `y = -5.90 m`, and compact grey gas meter assembly against foundation near `y = -7.1 m` (`V1` shadow boost).
- **2-Story Main Wall — Southern Third (`y ∈ [-5.85, -2.50] m`):** **Verified `0` windows** (`V1, V3` shadow boost) — solid yellow horizontal lap siding on both F1 and F2, white boxed eave/gutter, upper white downspout elbow at `y = -5.80 m` discharging onto porch roof.
- **2-Story Main Wall & 1-Story Rear Wing — Middle/Northern Slot (`y ∈ [-2.50, +6.06] m`):** **1st Floor of Main Block (`y ∈ [-1.65, +3.41] m`) VERIFIED `0` WINDOWS FROM INSIDE (`IN8, IN9` show uninterrupted vertical-grooved cream paneling along the entire East wall of the Main Student Lounge!); `2F` (`y ∈ [-2.50, +3.65] m`) and `1F` Rear Restroom (`y ∈ [+3.65, +6.06] m`) UNSEEN / OCCLUDED** inside the `~0.85 m` building-separation slot adjacent to `326 W Fowler Ave`. **Builder Rule:** Do **not** place the baseline's 4 invented windows here; keep clean uninterrupted yellow horizontal lap siding over the dark charcoal foundation so no unsupported geometry is fabricated.

### 4.5 North (Rear) Elevation (`y = +3.65 m` 2nd-Floor Main Wall & `y = +6.06 m` 1st-Floor Rear Wing Wall)
- **2nd-Floor North Wall (`y = +3.65 m`, above `Z = +3.91 m` balcony deck):**
  - **`N2_D1` (2nd-Floor Balcony Egress Door + Verified Hood, `x ∈ [+0.85, +1.80] m`):** `A1` (3-inch 2013 ortho) and `D1` (6 LiDAR hits at `Z = +4.64..+4.70 m`) directly measure a **`1.85 m` wide × `1.00 m` deep sloped shingle door canopy/hood (`x ∈ [+0.40, +2.25] m, y ∈ [+3.65, +4.65] m`, `Z = +4.67 → +4.38 m`)**. Because this hood shelters the egress point onto the code-railed rooftop balcony deck and fire-escape stair, model a conservative **estimated (`EST`) white-framed half-glazed exterior egress door** (`0.90 m` wide × `2.05 m` tall, `x ∈ [+0.88, +1.78] m, Z = +3.93..+5.98 m` — note head fits `0.25 m` below `+6.23 m` soffit, or `Z = +3.93..+4.58 m` if hood ties below head; place hood ridge at `Z = +6.05 m`? **Wait — LiDAR measured the hood top at `Z = +4.67 m`? No! If deck is `Z = +3.91 m`, `4.67 - 3.91 = 0.76 m` (`30 inches`) above deck!** Wait: why is `Z = +4.67 m` only `0.76 m` above `+3.91 m`?! **CRITICAL CHECK:** `0.76 m` above `+3.91 m` is **NOT** a `2.1 m` door hood — `0.76 m` (`30 inches`) above the `+3.91 m` deck is a **ROOFTOP SKYLIGHT / SLOPED BULKHEAD / DECK STORAGE BOX OR HVAC/CELLAR PENTHOUSE (`1.85 × 1.00 × 0.76 m`)** on the east half of the flat roof, while any 2nd-floor egress door (`EST`, `x ∈ [-1.55, -0.65] m, Z = +3.93..+5.95 m`) aligns directly with the **open West half of the deck (`Z = +3.91 m`) and the stair top landing (`x ∈ [-1.95, -0.20] m`)**!!).
  - **Correction Recorded (`think-like-claude` proof rule):** Subtracting `Z_deck = +3.91 m` from `Z_object = +4.67 m` proves the east-side feature (`x ∈ [+0.40, +2.25] m, y ∈ [+3.80, +4.70] m`) is only **`0.76 m` tall above the deck** (a low sloped skylight/curb box on the 1-story roof), whereas the clear walking path (`Z = +3.91 m`) is on the **West half (`x ∈ [-3.0, +0.2] m`)** leading straight to the `x ∈ [-1.95, -0.20] m` stair landing! Any 2nd-floor North egress door (`EST`, unverified in direct elevation) therefore belongs on the **West half (`x ∈ [-1.55, -0.65] m, Z = +3.93..+5.95 m`)**; other North 2F/1F windows are **UNSEEN** (do not invent arbitrary rear windows).

---

## 5. Signature Architectural Details, Profiles & Depths

1. **Horizontal Lap Siding & Corner Trim (`P1, P2, V1, V2, V3`):**
   - **Lap Siding Profile:** Narrow traditional clapboard / bevel-lap profile (`16` measured courses in `433 px` on `P1` = **`0.095–0.102 m` (`3.75–4.0 in`) vertical course exposure**, `~0.014 m` overlap shadow lip). Model either via procedural wave/brick bands scaled strictly to `~10.0 courses/m` in world Z (`Scale ≈ 10.0` if UV/Z-metres, checking actual rendered band spacing!) with crisp subtle step bump, OR geometric clapboard strips on close-up walls.
   - **Corner Boards:** Vertical **off-white flat trim boards** (`0.09 m` face width × `0.02 m` proud of siding) on the SW and SE corners of the 1-story enclosed porch and 2-story main block (`V1, V2, V3`; note on NW corner in `V2` the siding corner is yellow/mitered or narrow yellow corner cap, while window casings and soffits are crisp white).
2. **Boxed Eaves, Perforated Soffits, Fascia & Rainwater Goods (`P1, P2, V1, V2, V3`):**
   - **Main 2-Story Eave (`Z = +6.23..+6.38 m`):** Horizontal boxed eave projecting `0.42 m` beyond all 4 walls; flat white underside soffit (`Z = +6.23 m`), white fascia board (`0.13 m` tall), and **white painted aluminum K-style gutter** along the entire perimeter rim (`Z = +6.26..+6.38 m`).
   - **1-Story South Porch Eave (`Z = +3.36..+3.55 m`):** Projects `0.28 m` beyond South, West, and East porch walls; `P1` and `P2` show **white perforated/ribbed vinyl soffit panels** (`ribs perpendicular to wall`), white fascia, and a continuous **white K-style gutter** along South, West, and East eaves.
   - **Downspouts (`white rectangular 0.08×0.06 m`, NOT dark charcoal at all 4 corners!):**
     - **SE Upper-to-Lower Downspout (`V1, V3` shadow boost):** Drops from SE corner of 2-story gutter (`x = +4.50, y = -5.80 m`) onto the 1-story porch hip roof, and a lower white downspout descends down the East porch junction (`x = +4.18, y = -5.90 m`) with a dark flexible ground leader extending across the grass strip (`V3`).
     - **West/North Downspout (`V2`):** White downspout drops at the NW eave corner (`x = -4.20, y = +3.65 m`) onto the 1-story rear roof. **Do NOT place arbitrary dark charcoal vertical pipes floating off all 4 roof corners like the baseline asset.**
3. **Foundation Base (`V1, V2, V3`):**
   - Continuous **dark charcoal / matte black painted masonry foundation** (`Z = 0.00 → +0.80 m`), flush or recessed `0.02 m` behind the bottom drip edge of the yellow lap siding (`no pale projecting 0.48 m limestone watertable!`).
   - On the West main wall beneath `W1_W1` (`y ∈ [+1.18, +1.72] m, Z = +0.28..+0.60 m`), include the `0.54 × 0.32 m` light-grey rectangular masonry/vent panel (`V2`).
4. **South Front Entry Stairs, Cheek Wall, Wood Guardrails & Concrete Patio (`V1, V2, P2, A1`):**
   - **Concrete Staircase (`x ∈ [-3.95, -1.75] m`, `2.20 m` wide):**
     - Top concrete landing (`y ∈ [-8.55, -7.75] m`, `0.80 m` deep) at `Z = +1.05 m` (`0.03 m` below `+1.08 m` door threshold).
     - **6 risers / 5 treads** (`each riser ~0.175 m`, `each tread ~0.28 m`) descending South from `y = -8.55 m` (`Z = +1.05 m`) to `y = -9.95 m` sidewalk apron (`or compressed slightly within y >= -8.85 m if needed for strict bounds parity; keep 6 crisp risers!`).
     - Supported on the West side (`x = -3.95 m`) by a **solid stepped/rectangular matte-black masonry cheek wall** (`visible in V2`).
   - **Open Vertical-Picket Wood Guardrails & Handrails (`V1, V2, P2`):**
     - Flanking both West (`x = -3.90 m`) and East (`x = -1.80 m`) edges of the landing and steps.
     - Construction (`P2, V2`): `0.09×0.09 m` square wood posts at wall, landing break, and bottom step; flat `0.13×0.04 m` wide top cap rail (`horizontal at Z = +1.98 m on landing`, sloping down at `32°` to `Z = +0.92 m` at bottom post); bottom rail `0.10 m` above treads; `0.04×0.04 m` vertical wood pickets spaced `~0.12 m` o.c.
   - **East Front Concrete Patio Pad (`V1, V3, A1`):** Ground-level concrete slab (`x ∈ [-1.75, +4.16] m, y ∈ [-9.60, -7.75] m, Z = 0.00..+0.04 m`). Do **not** model movable bistro chairs/tables, pop-up tents, or flowerpots (`research_standard.md` §4).
5. **North Rear Balcony Deck, Guardrail & Exterior Staircase (`V2, A1, A2, D1`):**
   - **1-Story Rear Wing (`x ∈ [-3.95, +3.75] m, y ∈ [+3.65, +6.06] m`):** Yellow horizontal lap siding (`Z = +0.80..+3.91 m`) over dark charcoal foundation (`Z = 0.00..+0.80 m`); flat dark-grey EPDM/modified-bitumen roof deck at `Z = +3.91 m` with narrow white perimeter fascia (`0.14 m` tall).
   - **Low Sloped Roof Curb/Skylight Box on East Deck (`A1, D1`):** `x ∈ [+0.40, +2.25] m, y ∈ [+3.80, +4.70] m`, rising from `Z = +3.91 m` deck to `Z = +4.67 m` against/near the 2-story wall (`0.76 m` high, grey shingle/metal top).
   - **Rooftop Guardrail (`V2, A1, D1`):** `1.06 m` tall (`Z = +3.91 → +4.97 m`) around West (`x = -3.90 m`), North (`y = +6.02 m` except `[-1.95, -0.20] m` stair opening), and East (`x = +3.70 m`), with dark vertical pickets and weathered light-grey/wood top rail (`visible on left edge of V2` and bright top rail in `A1`).
   - **Exterior Rear Staircase (`A1, A2, D1`):** Projecting top landing (`x ∈ [-1.95, -0.20] m, y ∈ [+6.06, +7.00] m, Z = +3.91 m`, enclosed by `+4.92 m` guardrail on West & North) feeding a straight `1.05 m` wide wooden/metal stair stringer descending **West-to-East** (`x = -0.20 → +2.80 m, y ∈ [+6.15, +7.20] m`) from `Z = +3.91 m` to `Z = 0.00 m` grade, plus a flat ground concrete pad at NW (`x ∈ [-3.50, -2.05] m, y ∈ [+6.06, +6.85] m, Z = 0.00..+0.05 m`).

---

## 6. Multi-View Material & Color Map

Photographic colors below are cross-checked across **four distinct illumination regimes** — direct March sunlight (`V1, V3`), open sky shade (`V2` West wall), neutral overcast (`P2` close-up), and uncalibrated contrast-boosted sun (`P1`) — to separate true material reflectance from lighting (`research_standard.md` §6; linear sRGB values are uncalibrated visual estimates for Cycles/AgX procedural shaders, never presented as spectrophotometer measurements):

| Building Element | Supporting Views | Multi-Light Visual Appearance | Recommended Procedural Shader Target (Linear RGB / Roughness) |
|---|---|---|---|
| **Main & Porch Horizontal Lap Siding** | `P2` (overcast), `V2` (shade), `V1/V3` (sun), `P1` (saturated) | Soft **warm butter / golden-maize yellow** painted clapboard (`P2` overcast & `V1` sunlit prove `P1`'s deep pumpkin-orange is post-processed saturation!). Avoid baseline's burnt-orange `(0.79, 0.36, 0.075)`. | Linear RGB **`~(0.68, 0.50, 0.17)`** (`sRGB ~#DFC373` in neutral light, warming in sun), `Roughness ~0.62`, subtle `0.10 m` Z-course shadow band & bump. |
| **Window Casings, Sash, Box Window, Soffits, Gutters & Downspouts** | `V1, V2, V3, P1, P2` | Clean **crisp off-white / warm white** painted wood and aluminum/vinyl (`remains bright neutral white in V2 shade and P2 overcast`). | Linear RGB **`~(0.80, 0.80, 0.78)`**, `Roughness ~0.42`. |
| **Upper & West Louvered Shutters** | `V1, V2, V3, P1` | **Deep slate-navy / charcoal-blue** painted 2-panel louvered shutters (`reads dark slate-navy in sun V1/P1 and near-charcoal navy in shade V2`). | Linear RGB **`~(0.032, 0.048, 0.085)`**, `Roughness ~0.58`, fine horizontal louver normal/geometry. |
| **Foundation Base & West Stair Cheek Wall** | `V1, V2, V3` | **Matte dark charcoal / near-black** painted concrete/block (`reads dark charcoal grey in direct sun V1 and deep matte black-grey in shade V2`). | Linear RGB **`~(0.038, 0.040, 0.044)`**, `Roughness ~0.88`, subtle masonry block/parge noise. |
| **Main & South Porch Hipped Shingle Roofs** | `V1, V2, V3, P1, A1, A2` | **Medium weathered cool slate-grey architectural asphalt shingles** with subtle light/dark granule variegation and course tab lines (`lighter cool grey in sun V1/A2, medium charcoal-slate in V2`). | Linear RGB **`~(0.18, 0.19, 0.21)`** variegated `±0.05` shingle granule + course bands, `Roughness ~0.88`. |
| **West-Slope Chimney Brick & Cap** | `V1, V2, A1` | **Warm red-brown running-bond clay brick** with weathered dark soot/corbel band near top and **light grey concrete/mortar cap** + dark flue interiors. | Brick linear RGB **`~(0.28, 0.11, 0.07)`**, `Roughness ~0.85`; cap **`~(0.45, 0.44, 0.42)`**. |
| **Front Entry Wood Guardrails & Rear Deck Rail** | `V1, V2, P2, A1` | **Warm tan / honey-gold pressure-treated or yellow-stained wood** on front stairs (`V1, V2`); weathered grey-wood / dark-picket rail on North rear deck (`V2, A1`). | Front rail linear RGB **`~(0.55, 0.37, 0.14)`**, `Roughness ~0.68`; Concrete steps/patio **`~(0.52, 0.50, 0.46)`**, `Roughness ~0.86`. |
| **Window & Door Glazing + Interior Blinds** | `V1, V2, P1, P2` | Clear reflective architectural glass (`IOR ~1.48`, slight reflection + transmission) over **pale cream/off-white horizontal mini-blinds** (`70–85%` closed on upper/side/box windows; darker interior foyer depth behind entry door + sidelight). | Glass transmission/reflective shader + inset cream blind planes **`~(0.62, 0.60, 0.55)`** `0.06 m` behind upper/box glass. |

---

## 7. Second-Pass Interior Evidence Summary (`interior_layout.md`)

- **Full Interior Specification:** See **[interior_layout.md](interior_layout.md)** and metric floor-plan/section diagram **[IN12](../../../../audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/IN12_plm_interior_floorplans_and_section_diagram.jpg)** (`AGENT.md` 10/10 exterior + interior scope).
- **Verified Levels & Exact Area Proof (`G4_sketch, D1, IN1–IN11, I4_moving2007`):**
  - Tippecanoe Assessor Sketch Layer 37 (`Record 1964662019`) decomposes `330 W Fowler Ave` into `Vol. 1` (`24×26 ft × 2 = 1,248 sq ft`) + `Vol. 2` (`22×8 ft = 176 sq ft`) + `Vol. 3` (`24×8 ft = 192 sq ft`) = **`1,616 sq ft`** (`0 sq ft` error vs `G3` `FinishLivingArea = 1,616`), proving all 3 above-grade volumes are conditioned rooms and the below-grade cellar (`documented in I4_moving2007, omitted per sp_render Z ≥ 0.00 m rule`) is unfinished.
  - Vertical datums: `1F` finished floor **`Z = +1.08 m`** (flush across all 3 volumes, `IN2, IN4, IN10`); `1F` ceilings **`+3.32 m`** (`Porch`) and **`+3.50 m`** (`2×2 ft` acoustic grid w/ `2×4` LED troffers in `Vol. 1/3`, `IN3, IN4, IN8`); `2F` finished floor **`Z = +3.92 m`** (matching `+3.91 m` LiDAR rear balcony deck and clearing `+4.48 m` `2F` sills by `0.56 m`); `2F` ceiling **`+6.18 m`**.
- **Critical Photo Disambiguation:**
  - Live homepage photo `plm_live_img_4056.jpg` (`Advent/Breaking Bread candles on speckled vinyl tile`) and `img_3579.jpg` (`Thanksgiving Feast`) were photographed in **Our Saviour Lutheran Church's lower-level Fellowship Hall (`300 W Fowler Ave`)**, NOT inside `330 W Fowler Ave` (`verified via breaking_bread_2026_website.png`). Use **`IN1–IN11`** (`2024_Annual_Report.pdf` + live `www.plm.org` subpages) for `330 W Fowler Ave`.
  - Historic 2001–2004 Wayback images under `plm.org/images/412Russell/*` belong to PLM's former `412 N Russell St` house and **do not depict `330 W Fowler Ave`**.
- **Builder Interior Upgrade Guidance:**
  - Keep and adapt the 25 schematic furniture objects in `PLM | illustrative interior`, raising `1F` floor from `Z = +0.22 m` to **`Z = +1.08 m`**, adding the `Z = +3.92 m` `2F` slab (`historic "330 1/2" flat`), `1F` `2×2` drop ceiling + `2×4` LEDs, room partitions & honey-oak doors (`101 Sunporch, 102A/B Offices + 1S1 Stair, 103 NW "United by Faith" Dining/Coffee, 104 East Lounge, 105 2024 Kitchenette/Pantry, 106 Restroom, 201–205 Upstairs`), and inset pale-cream `1-inch` mini-blinds behind windows (`interior_layout.md` §§5–8).

---

## 8. Specific Evidence Gaps & Resolution Register

| Gap ID | Affected Face / Feature | Why Current Evidence Is Limited & Sources Tried | What Would Resolve It | Modeling Rule / Impact |
|---|---|---|---|---|
| **G-1** | **East Elevation (`x = +4.16 m`, `2F` `y ∈ [-2.50, +3.65] m` & `1F` `y ∈ [+3.65, +6.06] m`)** | Neighboring house `326 W Fowler Ave` stands `~0.85 m` east (`D1, A1, V1, V3`), blocking exterior sightlines into the northern slot. Southern third (`y ∈ [-5.85, -2.50] m`) & South Porch East return (`y ∈ [-7.75, -5.85] m`) are verified windowless outdoors (`V1, V3`), **and interior photos `IN8, IN9` now prove the entire `1F` Main Lounge East wall (`y ∈ [-1.65, +3.41] m`) also has `0` windows!** Only `2F` `y ∈ [-2.50, +3.65] m` and `1F` `Rm 106` (`y ∈ [+3.65, +6.06] m`) remain unseen. | On-site walk down the private `0.85 m` side slot or upstairs interior photos. | Leave `y ∈ [-2.50, +6.06] m` as plain yellow horizontal lap siding over dark charcoal foundation (**remove** baseline's 4 invented East windows). Zero visible impact from normal street obliques. |
| **G-2** | **North Rear Wall Openings (`y = +3.65 m` 2F wall & `y = +6.06 m` 1F wall beneath `+3.91 m` deck)** | Private interior block parking court with no public street access; `A1/A2` and `D1` fully resolve the 1-story rear wing plan, `+3.91 m` flat deck, `+4.97 m` guardrail, `+4.67 m` (`0.76 m` high) east deck curb/skylight box, NW ground pad, and W-to-E exterior staircase, while vertical wall openings under/behind the stair are in nadir shadow. | Owner rear-lot photograph or city building-inspection file. | Model the verified 1-story rear wing, `+3.91 m` deck, `+4.97 m` guardrail, `+4.67 m` east sloped curb box, and W-to-E exterior stair; include at most one conservative labeled `[EST]` 2F balcony egress door (`x ∈ [-1.55, -0.65] m`) aligned with the stair landing and leave unseen 1F rear bays uninvented. |
| **G-3** | **Exact Construction / Porch-Enclosure Permit Date & Product Specs** | Tippecanoe Assessor (`G3`) lists nominal `Year_Built = 1910` (commercial aggregator `X1` lists `1925`); Tippecanoe Beacon card portal is bot-gated (`HTTP 403`, skipped per `AGENT_BRIEF.md` §6). All imagery `2013–2026` shows the current enclosed porch and rear deck already built. | County Recorder / City of West Lafayette physical permit archive. | Non-blocking for current-condition 3D exterior modeling (`all 2013–2026 geometry is consistent`). |

---

**Source & Audit Package Links:**
- Second-pass provenance & hashes: [reference_index.json](../../../../audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/reference_index.json) and snapshots `P1–P3, A1–A2, D1–D2, IN1–IN12` in `../../../../audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/`.
- Interior dossier: [interior_layout.md](interior_layout.md) · Structured camera log: [viewpoint_log.json](viewpoint_log.json) · Coverage matrix: [coverage_matrix.md](coverage_matrix.md) · Discrepancy checklist: [discrepancy_checklist.md](discrepancy_checklist.md) · Verification report: [research_report.md](research_report.md).
- Preserved 2026-10-30 source package: [source_register.json](source_register.json) and `sources/` (`V1–V4, G1–G5, I1–I2, A1`). Prior first-pass audit: `../../../../audit/purdue_lutheran_ministry/`.
