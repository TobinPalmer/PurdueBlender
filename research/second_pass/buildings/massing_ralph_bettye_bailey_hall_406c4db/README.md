# Ralph & Bettye Bailey Hall (BALY) — Second-Pass Exterior Research Dossier

- **Queue rank:** 44 · **Stable ID:** `massing_ralph_bettye_bailey_hall_406c4db` · **Mode:** `exterior_only` (brief 1.6 / 1.7)
- **Official name & address:** Ralph & Bettye Bailey Hall (`BALY`), Purdue GIS `FID = 411` (`BUILDING_1 = 1666`), Purdue Libraries Building `#304`, **359 Northwestern Avenue**, West Lafayette, IN 47906 (southeast corner of **North Grant Street** and **Northwestern Avenue**).
- **Architect / Engineers / Contractor:** **Schmidt Associates** (Architect of Record, project `2010-050.BHR`, plan dated `2013-02-21` [P3]); **Lynch, Harrison & Brumleve, Inc. (LHB)** (Structural Engineer [P6]); **Kettelhut Construction, Inc.** (General Contractor, `$4.04M` contract awarded May 2013, total project `$7.6M–$8.18M` [H4]).
- **Chronology & reference condition:** Constructed 2013–2014; occupied June 2014 (`OCCUPIED = 2014-06-09` [G2]); dedicated **October 10, 2014** (open house Oct 11, 2014 [H4]) as the **15,300-GSF** home of **Purdue Musical Organizations (PMO)**. Current reference date: **March–April 2026** ([P1] captured `2026-04-02`, [P7] `2026-03`), cross-checked with 2023 6-inch IGIO orthophoto [A1], Esri World Imagery [A2], 2018 3DEP QL2 LiDAR [L4], 2014–2018 Purdue photos [P2, P4, P5, P6, P8], and OSM [OSM1]. No exterior additions or alterations have occurred between October 2014 and April 2026.

---

## 1. Site Registration, Coordinate Frame, and Boundaries

### 1.1 Exact Orientation & Plan Registration (Resolved)
Earlier provisional notes left plan `P3` and photos `P1/P2` unregistered. Cross-registration of `FID 411` [G2], 2023 orthophoto [A1], unrotated `BALY-First-Floor.jpg` (`1275×1650`, [P3]), frontal North photo [P4], NE oblique [P5], West/SW oblique [P1], and OSM [OSM1] resolves orientation with zero ambiguity:
- **Unrotated `BALY-First-Floor.jpg` [P3] is already North-Up** (the previously saved `BALY-First-Floor-edited.jpg` was rotated 90° CCW; rotating it **90° CW** restores true North-Up: plan-left of `-edited` = **North**, plan-top = **East**, plan-right = **South**, plan-bottom = **West**).
- **West street (`x < -12.3 m`):** **North Grant Street** (4-lane N–S street with turn arrows; Dudley Hall / Lambertus Hall lie across Grant Street to the west).
- **Northeast street:** **Northwestern Avenue** (runs NW–SE diagonally northeast of the North/NE lawn).
- **South neighbors (`y < -22 m`):** BALY's curved south drop-off/loading driveway and parking lot (`OSM WAY 1097616388`) separate BALY from **Pi Kappa Phi** (`OSM WAY 860826643`, white/grey gable house visible behind the south canopy in [P1, P2]) and **University Church** (`320 North St`, green steeple in [P2]). No bridges, tunnels, or shared walls connect BALY to any neighbor.
- **South Outdoor Loading Canopy Ownership (Verified BALY):** Both Purdue Newsroom dedication records (*"ground-floor storage room equipped with a motorized garage door and outdoor canopy for loading/unloading risers and sound equipment"* [H4]), Schmidt Associates' First Floor Plan [P3] (dashed canopy with 2 square columns directly outside `VESTIBULE 102 SF` and `STORAGE 381 SF`), OSM (`WAY 1088705265`, `covered=yes`), [P1], [A1], and 2018 LiDAR [L4] prove the white flat canopy on the south face belongs **100% to Bailey Hall**.

### 1.2 Local Coordinate System & Official 22-Vertex Footprint (`FID 411`)
- **Project conversion:** `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0` (metres, `+X` East, `+Y` North, `+Z` Up).
- **Manifest placement origin (Measured [G2/G4]):** `placement_origin_xy_m = [308.008896, -22.748264]` (centroid of `FID 411`).
- **Enclosed structural wall envelope (Measured [G2/G4]):** Local `X ∈ [-12.301, +14.022] m` (**26.323 m** E–W), Local `Y ∈ [-16.701, +18.940] m` (**35.642 m** N–S), local plan area **842.124 m²** (`9,064.5 sq ft`), perimeter **129.526 m**. *(Note: raw GIS `Shape__Area = 1455.691` is native EPSG:3857 map units², not ground m².)*
- **Calibrated `P3` Plan Fit (Measured [P3, G2]):** Linear least-squares registration of `P3` (`1275×1650` north-up) to all outer wall steps of `FID 411` yields isotropic scale `28.67 px/m` in X (`±0.03 m` residual) and `28.81 px/m` in Y (`±0.14 m` residual).

| Vertex / Edge (CW) | Start `(x, y)` m | End `(x, y)` m | Length (m) | Outward Normal | Architectural Wall Segment |
|---|---|---|---:|---|---|
| `e0` (`v0→v1`) | `(+1.917, +18.301)` | `(+1.916, +18.924)` | **0.622** | West (`-X`) | North curtain-wall east cheek return |
| `e1` (`v1→v2`) | `(+1.916, +18.924)` | `(+7.830, +18.940)` | **5.915** | North (`+Y`) | **North NE Logo Block** (`WOMEN'S RR` north wall) |
| `e2` (`v2→v3`) | `(+7.830, +18.940)` | `(+7.867, +5.935)` | **13.005** | East (`+X`) | **East Recessed 2-Story Wall** (`RR / ELEV / CUSTODIAN`) |
| `e3` (`v3→v4`) | `(+7.867, +5.935)` | `(+13.959, +5.952)` | **6.093** | North (`+Y`) | **North Return of 1-Story East Wing** (`L.R. 1`) |
| `e4` (`v4→v5`) | `(+13.959, +5.952)` | `(+14.022, -16.628)` | **22.581** | East (`+X`) | **East Outer 1-Story Wall** (`L.R. 1 / ELEC / PLUMB`) |
| `e5` (`v5→v6`) | `(+14.022, -16.628)` | `(+3.855, -16.657)` | **10.167** | South (`-Y`) | **South SE Mechanical/Storage Wall** (`PLUMB / STORAGE`) |
| `e6–e8` (`v6→v9`) | `(+3.855, -16.657)` | `(+1.418, -16.663)` | **2.437** w × **0.394** d | South (`-Y`) | **South Motorized Overhead Door Recess** (`STORAGE 381 SF`) |
| `e9` (`v9→v10`) | `(+1.418, -16.663)` | `(+0.403, -16.666)` | **1.015** | South (`-Y`) | Brick pier between overhead door and South Vestibule |
| `e10–e12` (`v10→v13`) | `(+0.403, -16.666)` | `(-2.035, -16.673)` | **2.437** w × **0.825** d | South (`-Y`) | **South Entrance Vestibule Recess** (`VESTIBULE 102 SF`) |
| `e13` (`v13→v14`) | `(-2.035, -16.673)` | `(-12.202, -16.701)` | **10.167** | South (`-Y`) | **South 2-Story `S.R. 1` Wall** (4 windows/floor) |
| `e14` (`v14→v15`) | `(-12.202, -16.701)` | `(-12.265, +5.866)` | **22.568** | West (`-X`) | **West South Wing** (`L.R. 2 / S.R. 2 / S.R. 1`, 6 windows/floor) |
| `e15–e17` (`v15→v18`) | `(-12.265, +5.866)` | `(-12.277, +10.121)` | **4.267** w × **1.104** d | West (`-X`) | **West Main Entrance Recess** (`VESTIBULE 144 SF`) |
| `e18` (`v18→v19`) | `(-12.277, +10.121)` | `(-12.301, +18.884)` | **8.763** | West (`-X`) | **West North Lounge Wing** (`LOUNGE 533 SF`, 3 windows/floor) |
| `e19` (`v19→v20`) | `(-12.301, +18.884)` | `(-4.761, +18.905)` | **7.540** | North (`+Y`) | **North NW Lounge Wing** (`LOUNGE`, 2 windows/floor) |
| `e20–e21` (`v20→v0`) | `(-4.761, +18.905)` | `(+1.917, +18.301)` | **6.677** w × **0.622** d | North (`+Y`) | **North Recessed 2-Story Curtain Wall** (`STAIR / LOBBY`) |

---

## 2. Massing, Story Reconciliation, LiDAR Heights, and Roof Zones

### 2.1 Reconciliation of 15,300 GSF vs GIS `NUM_LEVELS=5`
- **Actual floor count (Verified [H4, P1–P5, L4]):** **2 above-grade stories** over the main C-shaped West/North/South-Central block (`~6,235 sq ft` Floor 2), **1 tall story** over the East/Southeast rehearsal & mechanical projection (`~2,830 sq ft`), and **0 basement levels** (Purdue Libraries DB `#304` inventories all 38 rooms: 15 on Floor 1, 23 on Floor 2 `210–242`, none below grade [H4]). `9,065 SF (F1) + 6,235 SF (F2) = 15,300 GSF`, matching Purdue Newsroom's **15,300 sq ft** exactly [H4]. GIS `NUM_LEVELS=5` / `CountOfFLO=5` is an undocumented GIS coding artifact and must NOT be modeled as 5 stories.

### 2.2 Site Grade Slope & Vertical Datum (`Z = 0.00 m`)
From 2018 Indiana 3DEP QL2 LiDAR (`in2018_30001885_12.las`, acquired `2018-04-20`, EPSG:2968 / NAVD88 Geoid12B `ftUS`, `RMSEz ≤ 0.10 m` [L3, L4]), class-2 ground returns within 3.5 m of the walls measure:
- **Grant Street West sidewalk (`x ∈ [-16.0, -12.3] m`):** **187.21 m NAVD88** median (`187.36 m` at NW `y ∈ [8,18]`, sloping gently south to `187.12 m` at SW `y ∈ [-16,-2]`; roadway gutter is `186.95 m`).
- **North lawn (`187.39 m`), NE lawn (`187.38 m`), East side (`187.30 m`), South driveway (`187.34 m`):** nearly flat at **187.35 m ± 0.05 m NAVD88**.
- **Model `Z = 0.00 m` Datum Convention:** Set **`Z = 0.00 m` at `187.20 m NAVD88` (West sidewalk base)** so all West steps, ramp, and walls sit at `Z ≥ 0.00 m` (preventing `sp_render.py`'s `SP_Ground` from dropping below grade). On North/East/South, local lawn/driveway grade is `+0.15 to +0.18 m` relative to `Z = 0.00 m`.
- **First-Floor Finished Threshold (`Z_FF1`):** On the West side, **4 concrete treads / 5 risers** (`~0.62 m` total rise, Estimated ±0.06 m from [P1, P2]) lead from the West sidewalk (`Z = 0.00 m`) up to the recessed West Vestibule landing at **`Z = +0.62 m`** (`187.82 m NAVD88`).

### 2.3 Spatial Roof Segmentation & Upper Step-Back Geometry (Measured from LiDAR [L4] + Aerials [A1, A2])
Spatial binning (1 m × 1 m grid) of the 1,858 interior LiDAR returns resolves the exact 3D massing and proves that the dark L-shape on the east-middle roof in [A1] is **shadow cast by the C-shaped 2-story upper walls onto a stepped-down 1-story roof**, NOT a raised penthouse:

1. **Main 2-Story C-Shaped Upper Mass:**
   - Covers the entire West half (`x ∈ [-12.30, +1.50] m`, `y ∈ [-16.70, +18.91] m`), PLUS the **Northeast 2-story wing** (`x ∈ [+1.50, +7.87] m`, `y ∈ [+5.94, +18.94] m`), PLUS the **South-Central 2-story stair/corridor wing** (`x ∈ [+1.50, +7.85] m`, `y ∈ [-16.66, -5.30] m`, housing `STAIR 283 SF` to Floor 2!).
   - Around the east-middle `L.R. 1` volume (`y ∈ [-5.30, +5.94] m`), the 2-story red-brick upper wall steps west to **`x ≈ +1.50 m`** (aligned with the West corridor wall of `L.R. 1` in [P3]; LiDAR 1 m grid transitions sharply from `10.6–10.9 m` at `x = 1..2 m` to `7.78 m` at `x = 2..14 m`!).
   - **TPO Roof Membrane & Drain Crickets (Measured [L4, A1, D3], `n = 758`):** **`Z = +10.03 m` (drains) to `+10.22 m` (perimeter/ridge)** (`197.23–197.42 m NAVD88`), bright white TPO/PVC membrane [A1, A2]. Correcting [A1] for `+1.10 m E, +0.35 m N` relief lean at `Z = +10.2 m` and matching LiDAR minima [L4] locates **2 internal roof drains** at **North Drain `(-2.70, +11.00) m, Z = +10.03 m`** and **South Drain `(-2.40, -6.80) m, Z = +10.03 m`**, separated by a large **4-vertex N–S tapered-insulation diamond ridge cricket** peaking at `Z = +10.22 m` with vertices **`(-2.70, +11.00)` (N), `(-6.30, +2.10)` (W), `(-2.40, -6.80)` (S), `(+1.20, +2.10) m` (E)**, plus diagonal hip/valley creases from each drain to the outer roof corners.
   - **Red-Brick Parapet Coping Top (Measured [L4], `n = 46` rim returns, cross-checked with [P4]):** **`Z = +10.64 m`** (`197.84 m NAVD88`, `+10.46 m` above North lawn; uncertainty `±0.05 m`). Parapet rises `~0.45 m` above the adjacent roof membrane.
   - **Recessed Buff-Brick Parapet Coping Top (West Entrance `e16` & North Curtain Wall `e21`):** **Measured `Z = +10.19 m`** (`197.39 m NAVD88`, `n = 47` returns in [L4]; confirmed in [P2, P4] as **stepped down `0.45 m`** below the flanking `Z = +10.64 m` red-brick parapets!).

2. **East-Middle 1-Story High-Bay Rehearsal Roof (`L.R. 1`, `x ∈ [+1.50, +13.99] m`, `y ∈ [-5.30, +5.95] m`):**
   - **TPO Roof Membrane & Drain Cricket (Measured [L4, A1, D3], `n = 132`):** **`Z = +7.40 m` (drain) to `+7.58 m` (perimeter)** (`194.60–194.78 m NAVD88`), white TPO membrane sloping inward along 4 corner valley creases to **1 central roof drain at `(+8.60, +1.50) m, Z = +7.40 m`**.
   - **Outer North (`e3`) & East (`e4`) Brick Parapet Coping Top (Measured [L4], `n = 39`, + [P5]):** **`Z = +8.00 m`** (`195.20 m NAVD88`, `±0.06 m`). Photo [P5] (far left) confirms `e3` is clad in the same red brick, twin cast-stone frieze bands, and cast-stone coping cap at this lower `Z = +8.00 m` parapet height.

3. **Southeast Recessed Rooftop Mechanical Well (`x ∈ [+7.85, +14.02] m`, `y ∈ [-16.65, -5.30] m`, over `ELECTRICAL / PLUMBING / east STORAGE`):**
   - **Not ground level** (only 4 edge-spill LiDAR points `< 3 m`; 180 points sit `> 5 m` [L4]).
   - **Sunken Mechanical Roof Deck (Measured [L4], `p10–p25`):** **`Z = +5.45 m`** (`192.65 m NAVD88`, `±0.10 m`).
   - **Outer East (`e4` south half) & South (`e5`) Brick Screen Parapet:** Continues horizontally at **`Z = +8.00 m`** (`195.20 m NAVD88` [L4, A1]), seamlessly matching the `L.R. 1` parapet height so street views see a continuous 1-story brick facade hiding the mechanical well! An internal east–west parapet divider at `y ≈ -5.30 m` (`Z ≈ +8.00 m`) separates `L.R. 1`'s white TPO roof from the sunken dark/grey mechanical well [A1, A2].
   - **2 Packaged Rooftop HVAC Units (RTUs) inside the Well (Measured [L4, A1, A2]):** Two grey rectangular metal units sitting on the `Z = +5.45 m` well deck (`Unit N` approx `x ∈ [8.8, 12.6] m, y ∈ [-11.5, -8.8] m`; `Unit S` approx `x ∈ [9.2, 12.6] m, y ∈ [-15.0, -12.0] m`), with flat tops at **Measured `Z = +8.33 m`** (`195.53 m NAVD88`, `p75–p90` in [L4]), protruding `~0.33 m` above the `Z = +8.00 m` screen wall.

---

## 3. Vertical Trim Bands, Coursing, and Floor-to-Floor Heights

All elevations below are referenced to **`Z = 0.00 m` (`187.20 m NAVD88` West sidewalk datum)**, derived by **4-corner planar projective homography rectification (`D2`)** of [P4] (North Curtain Wall & North NW Wing) and [P1] (West North Lounge Wing `e18` & West Long Wing `e14`), anchored to measured LiDAR parapet/ground datums [L4] and modular brick coursing (`1 course = 0.06773 m`):

- **Floor-to-floor heights:** Floor 1 slab `Z_FF1 ≈ +0.62 m`; Floor 2 slab `Z_FF2 ≈ +5.00 m` (**Estimated `4.38 m ± 0.10 m`** floor-to-floor, centered inside North Curtain Wall Row 4 spandrel zone `Z = +3.92..+6.03 m` [P4/D2]); Main roof structure `Z ≈ +10.15 m`.
- **Watertable Base (Measured via homography [P4, P1, D2, P7]):** Wraps **all outer brick walls** horizontally to **`Z = +1.25 m`** (`+1.07 m` above North/East/South grade; `+0.63 m` above West planter soil). Consists of **smooth buff/tan running-bond modular brick** (`Z = 0.00 to +1.15 m`) capped by a **beveled smooth cast-stone drip cap** (`Z = +1.15 to +1.25 m`, `0.10 m` tall, projecting `~0.035 m` proud). *(Exception: at the North Curtain Wall `e21`, the buff-brick + precast sill curb steps down to **`Z = +0.62 m`**, `+0.44 m` above North lawn [P4/D2].)*
- **No Inter-Story Stone Band:** Earlier first-pass builder added a stone band at `Z = 4.0 m`. **Photos [P1, P2, P4, P5] prove there is NO horizontal band between Floor 1 and Floor 2** — the spandrel between F1 window heads and F2 sills is uninterrupted running-bond red brick with vertical control joints.
- **Twin Upper Cornice / Frieze Bands (Measured via 3 independent homographies [P4, P1, D2, P5], agreeing within `±0.02 m`):** Every red-brick parapet carries **two parallel smooth cast-stone horizontal bands** (vertically jointed blocks, proud `~0.025 m`):
  - **2-Story Red-Brick Walls:** Lower Frieze Band **`Z = +9.15 to +9.36 m`** (`0.21 m` = 3 courses); `0.20 m` (3 courses) red-brick gap; Upper Frieze Band **`Z = +9.56 to +9.77 m`** (`0.21 m` = 3 courses); `0.71 m` (~10.5 courses) red brick above; **Cast-stone parapet coping cap** **`Z = +10.48 to +10.64 m`** (`0.16 m` tall, overhanging wall by `~0.03 m`).
  - **1-Story East/SE Red-Brick Walls (`e3, e4, e5`, verified in [P5] left edge):** Identical top-down parapet stack anchored to `Z = +8.00 m` coping top: Lower Frieze Band `Z = +6.51 to +6.72 m`, `0.20 m` red-brick gap, Upper Frieze Band `Z = +6.92 to +7.13 m`, `0.71 m` red brick, **Cast-stone coping cap** `Z = +7.84 to +8.00 m` (Estimated `±0.06 m` from [P5] + [L4]).
- **Window Trim:** Every punched/lounge window in red brick has a **flush 3-course (`0.20 m`) vertical red-brick soldier-course lintel** directly above the frame head and a **projecting smooth cast-stone sill** (`0.09 m` tall, projecting `~0.04 m` outward, flush width with masonry opening) [P1, P4, D2]. Frames are recessed `~0.08–0.10 m` into the brick reveal.

---

## 4. Per-Face, Per-Floor Opening Schedules

All window frames, mullions, curtain-wall grids, and storefront doors are **clear-anodized brushed silver/light-grey aluminum** (`~0.06–0.07 m` outer frame/mullion face width) with dark grey-green low-E insulated glazing [P1, P2, P4, P5, D2].

### 4.1 West Facade (`x ≈ -12.20 to -12.30 m`, facing North Grant Street — Homography Measured [P1, D2, P2, P3])
Ordered **North (`y = +18.88 m`) to South (`y = -16.70 m`)**:

| Segment & Bays | Floor 1 (`Z` sill → head) | Floor 2 (`Z` sill → head) | Local `y` Span (m) & Width | Mullion Division (`cols × rows`) | Source & Method |
|---|---|---|---|---|---|
| **North Lounge Wing** (`e18`, `y ∈ [+10.12, +18.88]`) | **3 tall windows**, **`Z = +1.28 → +3.90 m`** (`2.62 m` h; sits on watertable cap `Z=+1.25 m`, horizontal mullions at `Z=+1.68` & `+3.45 m`) | **3 windows**, **`Z = +5.90 → +7.96 m`** (`2.06 m` h; `+0.09 m` stone sill below; horizontal mullions at `Z=+6.38` & `+7.50 m`) | `W_N1`: **`y ∈ [+16.25, +18.23]`** (**1.98 m** w)<br>`W_N2`: **`y ∈ [+14.08, +15.14]`** (**1.06 m** w)<br>`W_N3`: **`y ∈ [+10.97, +12.95]`** (**1.98 m** w) | `W_N1, W_N3`: **3 cols** (`0.39 \| 1.20 \| 0.39 m`) × **3 rows** on BOTH F1 (`0.40 \| 1.77 \| 0.45 m`) and F2 (`0.48 \| 1.12 \| 0.46 m`).<br>`W_N2`: **1 col × 3 rows** on BOTH F1 and F2! | Measured via 4-pt homography [P1, D2] (`±0.05 m`) |
| **Main Entrance Recess** (`e15–e17`, `y ∈ [+5.87, +10.14]`, recessed to `x = -11.16 m`) | **Centered Storefront**: `Z = +0.62 → +3.95 m` (`3.33 m` h × **3.15 m** w, `y ∈ [+6.43, +9.58]`, flanked by `0.56 m` red-brick jamb piers inside recess) | Solid **buff-brick wall** carrying **3D eighth-note sculpture** (`Z = +4.95 → +8.75 m`) & **2-line lettering** (`Z = +4.10 → +4.85 m`) up to coping `Z = +10.19 m` | Recess opening `4.27 m` w × `1.10 m` deep (`x = -12.27 → -11.16 m`) | **4 vertical bays** (`0.46 m` sidelight \| `2 × 0.91 m` double doors w/ mid push-rail \| `0.46 m` sidelight; doors `2.20 m` h) + **2 transom rows** (`Z = +2.82 → +3.95 m`) | Measured [P1, P2, P3] (`±0.08 m`) |
| **South Rehearsal Wing** (`e14`, `y ∈ [-16.70, +5.87]`, `22.57 m` long) | **6 punched windows** (3 pairs), **`Z = +2.31 → +3.75 m`** (`1.44 m` h; `1.06 m` = 15 brick courses above watertable; `0.09 m` stone sill `Z=+2.22..+2.31`) | **6 punched windows** (3 pairs, aligned over F1), **`Z = +6.36 → +7.80 m`** (`1.44 m` h; `0.09 m` stone sill `Z=+6.27..+6.36`) | Pair 1: `W_S1` **`[+3.85, +5.02]`**, `W_S2` **`[+1.45, +2.62]`**<br>Pair 2: `W_S3` **`[-2.30, -1.12]`**, `W_S4` **`[-4.73, -3.55]`**<br>Pair 3: `W_S5` **`[-8.43, -7.25]`**, `W_S6` **`[-10.85, -9.65]`**<br>(All **1.18 m** w; `~1.23 m` intra-pair pier, `~2.55 m` inter-pair pier, `5.85 m` blank brick at SW end `[-16.70, -10.85]`) | **1 col × 2 rows** on both F1 & F2 (**NO vertical center mullion!** Single horizontal transom bar `0.38 m` below head: `Z=+3.37 m` F1, `Z=+7.42 m` F2). | Measured via 4-pt homography [P1, D2] (`±0.05 m`, agrees w/ local `P3` within `0.08 m`) |

### 4.2 North Facade (`y ≈ +18.29 to +18.94 m`, facing Corner Lawn — Homography Measured [P4, D2, P5])
Ordered **West (`x = -12.30 m`) to East (`x = +7.83 m`)**:
- **NW Lounge Wing (`e19`, `x ∈ [-12.30, -4.76] m`, `7.54 m` wide, `y = +18.90 m`):**
  - **2 wide windows per floor (Measured via homography [P4, D2], `±0.04 m`):** West bay `N_W2` **`x ∈ [-11.31, -9.35] m`** (**1.96 m** w; `0.99 m` NW corner pier) and East bay `N_W1` **`x ∈ [-7.52, -5.56] m`** (**1.96 m** w; `1.83 m` center brick pier; `0.80 m` pier to curtain-wall corner `-4.76 m`).
  - **Floor 1:** **`Z = +1.28 → +3.90 m`** (`2.62 m` h, sits on `Z=+1.25 m` watertable cap), **3 cols (`0.39 | 1.18 | 0.39 m`) × 3 rows** (mullions at `Z = +1.68` & `+3.45 m`, aligned 1-to-1 with Curtain Wall Rows 2–4!).
  - **Floor 2:** **`Z = +5.90 → +7.96 m`** (`2.06 m` h, `+0.09 m` stone sill below), **3 cols (`0.39 | 1.18 | 0.39 m`) × 3 rows** (mullions at `Z = +6.38` & `+7.50 m`, aligned 1-to-1 with Curtain Wall Rows 6–8!).
- **Center Recessed Curtain Wall (`e21`, `x ∈ [-4.76, +1.92] m`, **6.68 m** wide, recessed `0.62 m` south to `y = +18.29 m`):**
  - **Clear-anodized silver aluminum curtain wall**, **`Z = +0.63 → +8.01 m`** (**7.38 m** tall), sitting on a `0.63 m` buff-brick + precast sill curb, with smooth buff-brick spandrel wall above (`Z = +8.01 → +10.03 m`) and cast-stone coping (`Z = +10.03 → +10.19 m`).
  - **Measured `9 columns × 8 rows` (`72` lights, 7 intermediate transoms) via 4-pt homography on [P4] & high-res [P5] [`D2`] (`±0.03 m`):**
    - **9 Alternating Columns (`N–W–N–W–N–W–N–W–N`):** 5 narrow bays (`0.50 m` center-to-center / `0.44 m` clear glass) alternating with 4 wide bays (`1.05 m` center-to-center / `1.11 m` clear outer-inclusive; mullion centerlines W→E: `-4.81, -4.31, -3.27, -2.77, -1.72, -1.23, -0.18, +0.32, +1.38, +1.88 m`; `0.065 m` mullion face width).
    - **8 Horizontal Rows (`9` frame/transom lines at `Z = +0.63, +1.24, +1.69, +3.46, +3.91, +6.03, +6.45, +7.56, +8.01 m`):** Row 1 `0.60 m` (`+0.63→+1.24`, bottom knee band below `Z=+1.25 m` watertable cap!), Row 2 `0.45 m` (`+1.24→+1.69`, aligns w/ NW Lounge F1 bottom row!), Row 3 `1.77 m` (`+1.69→+3.46`, F1 main vision), Row 4 `0.45 m` (`+3.46→+3.91`, F1 top transom), Row 5 `2.12 m` (`+3.91→+6.03`, Floor 2 slab/spandrel zone), Row 6 `0.42 m` (`+6.03→+6.45`, aligns w/ NW Lounge F2 bottom row), Row 7 `1.11 m` (`+6.45→+7.56`, F2 main vision), Row 8 `0.45 m` (`+7.56→+8.01`, F2 top transom).
- **NE Logo Block (`e1`, `x ∈ [+1.92, +7.83] m`, `5.92 m` wide, `y = +18.93 m`):**
  - **0 windows** on Floor 1 & Floor 2. Centered **inset/flush buff-brick logo panel** (`x ∈ [+2.69, +7.07] m`, **4.38 m** outer width × **7.09 m** outer height, `Z = +1.54 → +8.63 m`) framed on all 4 sides by a **`0.18 m` wide smooth cast-stone border** (`0.77 m` red-brick piers left & right) [P4, P5]. Carries the **North 3D eighth-note sculpture** and **`RALPH & BETTYE` / `BAILEY HALL`** dimensional letters (Section 5.2).

### 4.3 South Facade (`y ≈ -16.70 to -16.63 m` — Partially Photographed [P1] + Plan/LiDAR/Aerial Constrained [P3, A1, L4])
Ordered **West (`x = -12.20 m`) to East (`x = +14.02 m`)**:
- **SW 2-Story `S.R. 1` Wing (`e13`, `x ∈ [-12.20, -2.04] m`, `10.17 m` wide, parapet `Z = +10.64 m`):**
  - **4 narrow punched windows on Floor 1 AND 4 matching narrow windows on Floor 2** (arranged as **2 pairs**, directly visible in [P1] SW oblique return and local-segment calibrated on [P3]!):
    - Pair 1 (West): `S_W1` **`x ∈ [-9.87, -8.93] m`** (**0.94 m** w), `S_W2` **`x ∈ [-8.65, -7.71] m`** (**0.94 m** w; `0.28 m` narrow brick pier between!).
    - Center brick pier: `2.75 m` wide (`x ∈ [-7.71, -4.96] m`).
    - Pair 2 (East): `S_W3` **`x ∈ [-4.96, -4.02] m`** (**0.94 m** w), `S_W4` **`x ∈ [-3.71, -2.77] m`** (**0.94 m** w; `0.31 m` pier between).
    - Heights & mullions: F1 **`Z = +2.31 → +3.75 m`** (`1.44 m` h), F2 **`Z = +6.36 → +7.80 m`** (`1.44 m` h), **1 col × 2 rows** (`0.38 m` upper transom + `1.06 m` vision, silver aluminum frame, cast-stone sill, brick soldier lintel) — Confirmed in [P1, D2] + [P3] (`±0.08 m`).
- **South Entrance Vestibule Recess (`e10–e12`, `x ∈ [-2.04, +0.40] m`, `2.44 m` wide, recessed `0.83 m` north to `y = -15.84 m`, under canopy):**
  - **Floor 1:** Clear-anodized aluminum **double-glazed entrance doors + transom** (`~1.85 m` w × `2.85 m` h, `Z = +0.18 → +3.03 m`, Estimated from [P3] door swings + standard storefront module; obscured behind canopy pier in [P1]).
  - **Floor 2 (above canopy roof `Z = +5.12 m`):** `x ∈ [-2.04, +7.85] m` is the 2-story South-Central stair/corridor mass (`Z_parapet = +10.64 m`). Direct photo of `x ∈ [-2.04, +7.85]` Floor 2 is unavailable; **Estimated 0 or 1 corridor/stair window** — safest evidence-led treatment is **solid red brick with continuous twin frieze bands (`Z = +9.29/+9.70 m`)** unless a close South photo is obtained (logged in Gap Register).
- **Center Brick Pier (`e9`, `x ∈ [+0.40, +1.42] m`, `1.02 m` wide):** Red brick with watertable base.
- **Motorized Overhead Loading Door Recess (`e6–e8`, `x ∈ [+1.42, +3.86] m`, **2.44 m (8.0 ft)** wide, recessed `0.39 m` north to `y = -16.26 m`, under canopy):**
  - **Floor 1:** **Motorized sectional/roll-up overhead equipment garage door** (`2.44 m` wide × **Estimated `3.05 m (10.0 ft)` high**, `Z = +0.18 → +3.23 m`, painted light grey/tan metal panels) into `STORAGE 381 SF`, confirmed by [H4] text + [P3] plan threshold + [G2] `2.437 m` GIS notch!
- **SE 1-Story Storage / Mechanical Screen Wall (`e5`, `x ∈ [+3.86, +14.02] m`, `10.17 m` wide):**
  - `x ∈ [+3.86, +7.85] m` rises to 2-story `Z = +10.64 m` (or steps down at `x = +7.85 m` to **`Z = +8.00 m`** per LiDAR `east_wing_1m_grid`!). East of `x = +7.85 m`, wall is `Z = +8.00 m` enclosing the sunken mechanical roof well (`PLUMBING / STORAGE`). **0 windows, 0 doors** on `e5` in [P3]; continuous red brick + buff-brick watertable + twin cast-stone frieze bands + coping.

### 4.4 East Facade (`x = +7.85 m` & `x = +13.99 m`, facing Northwestern Ave Lawn/Drive — Plan + NE Photo + LiDAR Constrained)
- **Recessed NE 2-Story Wall (`e2`, `x = +7.85 m`, `y ∈ [+5.94, +18.94] m`, `13.01 m` long, parapet `Z = +10.64 m`):**
  - **Photographed in [P5] (northern ~7 m) + mapped in [P3]:** Floor 1 (`WOMEN'S RR / MEN'S RR / ELEV / CUSTODIAN`) has **0 windows, 0 doors** [P3, P5]. Northern half of Floor 2 visible in [P5] also has **0 windows** (solid red brick with buff-brick watertable, twin frieze bands, and coping). Southern half of Floor 2 (`y ∈ [+5.94, +12.0] m`, obscured by small tree in [P5]) has offices `210–242` in DB `#304` — may have 0–2 punched windows, unverified by direct photo (do not invent unsupported windows; document as obscured).
- **North Step Return of 1-Story East Wing (`e3`, `y = +5.95 m`, `x ∈ [+7.87, +13.96] m`, `6.09 m` wide, parapet `Z = +8.00 m`):**
  - **Verified in [P5] & [P3]:** **0 windows, 0 doors**; red brick with twin cast-stone frieze bands (`Z = +6.65/+7.06 m`) and cast-stone coping (`Z = +8.00 m`).
- **Outer 1-Story East Wall (`e4`, `x = +13.99 m`, `y ∈ [-16.63, +5.95] m`, `22.58 m` long, continuous parapet `Z = +8.00 m`):**
  - **Floor 1 Only (1-story mass + SE mechanical screen, Verified by LiDAR [L4]):** No public street-level photo of `e4` exists, so openings follow **calibrated Schmidt Associates Floor 1 Plan [P3]**:
    - **`L.R. 1` 4 Windows (`y ∈ [-1.97, +4.56] m`):** `E_W1` **`[+3.26, +4.56]`**, `E_W2` **`[+1.52, +2.81]`**, `E_W3` **`[-0.23, +1.07]`**, `E_W4` **`[-1.97, -0.68] m`** (each **Measured `1.29 m` wide** via local-segment calibration on [P3], `~1.18 m` clear frame matching `L.R. 2`; sill/head **Estimated `Z = +2.31 → +3.75 m`**, `1 col × 2 rows`, matching the identical `L.R. 2` rehearsal-room windows on the West face!).
    - **2 Flush Hollow-Metal Service/Egress Doors (`0.97 m` wide × Estimated `2.15 m` tall, `Z = +0.18 → +2.33 m`):** `E_D1` at **`y ∈ [-4.69, -3.72] m`** (SE egress from `L.R. 1` onto concrete pad) and `E_D2` at **`y ∈ [-11.15, -10.17] m`** (service door into `PLUMBING 297 SF`) [P3]. Remainder of `e4` (`ELECTRICAL / PLUMBING`) is solid red brick with watertable, twin frieze bands (`Z = +6.51/+6.92 m`), and `Z = +8.00 m` coping.
  - **Stepped-Back Upper 2-Story C-Notch Walls around `L.R. 1` (`Z = +7.53 → +10.64 m`):**
    - East-facing upper wall at `x ≈ +1.50 m`, `y ∈ [-5.30, +5.94] m`; South-facing upper wall at `y = +5.94 m`, `x ∈ [+1.50, +7.87] m`; North-facing upper wall at `y ≈ -5.30 m`, `x ∈ [+1.50, +7.85] m`. Cladding is red brick with twin frieze bands & `Z = +10.64 m` coping [A1, L4]; upper window presence in the notch is unverified by ground photo (0 windows recommended rather than invented bays).

---

## 5. Signature Architectural Details

1. **West Entrance Canopy (`e16`, `y ∈ [+5.87, +10.14] m` — Measured/Estimated [P1, P2]):**
   - Cantilevered between the North and South red-brick cheek walls (`4.27 m` wide), projecting from the recessed storefront (`x = -11.16 m`) out to **`x ≈ -12.42 m`** (`~1.26 m` total depth, front fascia `~0.15 m` proud of `x = -12.27 m` brick plane; **0 support columns**).
   - **Profile:** Horizontal flat top (`Z = +4.35 m`) and **segmental-arched soffit** springing from `Z = +3.80 m` at `y = +5.87 / +10.14 m` to `Z = +4.02 m` at center `y = +8.00 m` (`0.55 m` end fascia tapering to `0.33 m` crown), clad in smooth matte off-white/light-silver painted aluminum panels.
2. **Dual 3D Eighth-Note Sculptures & Dimensional Building Signage (West Entrance Bay [P1, P2, P7] & North Logo Block [P4, P5]):**
   - **Identical motif on BOTH West (`x = -11.16 m`, centered at `y = +8.00 m`) and North (`y = +18.93 m`, centered at `x = +4.88 m`):**
   - **3D Sculpture (`2.00 m` wide × `3.85 m` tall on North [P4]; `~1.85 m × 3.60 m` on West [P1]):** Two overlapping painted-aluminum angular relief planes mounted on standoffs:
     - **Foreground Left Wedge (matte charcoal-black, `~0.28 m` proud of wall):** Inverted right-angled wedge (`~1.05 m` wide; top slopes down-right at ~28°, left edge tapers slightly inward to bottom point), pierced near its lower-right by a **`~0.55 m` circular cutout** exposing the white notehead behind.
     - **Midground Right Notehead + Stem + Flag (matte off-white / pale silver-grey, `~0.16 m` proud of wall):** Circular notehead at lower-left, vertical center seam/stem rising `~0.50 m` higher than the black wedge's top, and an angular eighth-note flag sweeping down-right at ~45° on top and tapering down-left to a bottom tip below the notehead, with a curved inner hook cutout.
   - **Pin-Mounted Dimensional Sans-Serif Capital Letters (matte black/dark bronze, `~0.04 m` thick on `0.03 m` standoffs [P4, P5, P7]):**
     - Line 1: **`RALPH & BETTYE`** (`0.29 m` cap height, `~2.75 m` span; `Z ≈ +3.00 m` North / `+4.60 m` West).
     - Line 2: **`BAILEY HALL`** (`0.52 m` cap height, `~3.20 m` span; `Z ≈ +2.25 m` North / `+3.95 m` West, centered directly above the West curved canopy).
3. **South Outdoor Loading Canopy (`Porte-Cochere`, Verified BALY [P1, P3, A1, A2, L4, OSM1, H4]):**
   - **Plan bounds (Measured from [P3] calibrated + [L4] 92 roof returns + [A1]):** Spans **`x ∈ [-3.45, +5.55] m` (`9.00 m` E–W width)**, projecting south from the South wall (`y = -16.67 m`) to **`y = -21.30 m` (`4.63 m` N–S projection)**, covering both `VESTIBULE 102 SF` and the `STORAGE` motorized garage door.
   - **Height & Fascia (Measured [L4] + [P1]):** Flat white-membrane roof top at **`Z = +5.12 m`** (`192.32 m NAVD88`, **4.98 m** above South driveway `187.34 m`), horizontal off-white prefinished metal fascia (`~0.38 m` deep, flat pale soffit `Z ≈ +4.74 m`).
   - **2 Support Columns (`P1` SW view + `P3` `[X]` boxes):** Centered at **`(-2.52, -20.38) m`** and **`(+4.03, -20.38) m`**; each has a square **masonry pier base** (`~0.76 × 0.76 m` plan, buff/red brick with cast-stone cap up to `Z ≈ +1.25 m`, visible in [P1] behind bicycles!) supporting a slender **white-painted square/round steel column (`~0.22 m` width)** rising to `Z = +4.74 m`.
   - *(Footprint gate note for modeler: `FID 411` traces the enclosed walls `y ≥ -16.701 m`; this attached BALY canopy extends to `y = -21.30 m`, similar to entrance steps/ramps on `x ∈ [-15.2, -12.3] m` in baseline bounds `[-15.21, +14.31] × [-16.99, +19.23]`. Document clearly in `change_log.md` as source-verified attached BALY canopy per `P3/A1/L4/H4`.)*
4. **West-Frontage Site Works — Retaining Planter Curbs, Steps, Top Landing, and 180° Switchback ADA Ramp (Measured from contrast-enhanced `P3` CAD + georeferenced `A1` + `L4` LiDAR + `P1/P6` [`D3`]):**
   All heights below use the model **`Z = 0.00 m` = Grant Street sidewalk surface** right at `x = -15.80 m` (where LiDAR measures a `+0.56 m` soil step across `x = -15.8 m`, putting top landing `Z_FF1 = +0.62 m`):
   - **Outer Concrete Retaining Planter Curb (`x_outer = -15.80 m`, thickness `0.25 m` → `x ∈ [-15.80, -15.55] m`, Measured `P3 CAD + A1 + L4`, `±0.10 m`):** Cast-in-place smooth grey architectural concrete, split into **3 segments** along `x = -15.80 m`:
     1. **North Planter Run (`y ∈ [+10.80, +18.88] m`, top `Z = +0.65 m`):** Returns **East** at the NW building corner (`y ∈ [+18.63, +18.88] m, x ∈ [-15.80, -12.30] m`) and returns **East** as the north cheek of the steps (`y ∈ [+10.80, +11.05] m, x ∈ [-15.80, -14.35] m`). Encloses North planter bed (`x ∈ [-15.55, -12.30] m`, mulch/soil `Z = +0.55 m`; note `P1` 2026 also shows a small `Z = +0.62 m` bench alcove at `y ∈ [+10.80, +12.60], x ∈ [-14.35, -12.30] m`).
     2. **Square Corner Planter Box South of Steps (`y ∈ [+2.55, +4.70] m, x ∈ [-15.80, -14.35] m`, `1.45 × 2.15 m`, `0.22 m` walls, top `Z = +0.65 m`, soil `Z = +0.55 m`):** Bounded by north wall along steps (`y = +4.70 m`), west wall (`x = -15.80 m`), south wall (`y = +2.55 m`), and east wall (`x = -14.35 m`) bordering the top landing (`P3 CAD, P1, P6`).
     3. **Sidewalk Ramp-Entry Gap (`y ∈ [+1.15, +2.55] m`):** `1.40 m`-wide **open gap** in the `x = -15.80 m` curb (`Z = 0.00 m` paved bottom landing `x ∈ [-15.80, -14.25] m`) where wheelchair users enter from the Grant Street sidewalk (`P1, P6, A1, L4`).
     4. **South Planter & Ramp Retaining Run (`y ∈ [-11.00, +1.15] m`):** Runs along `x ∈ [-15.80, -15.55] m` from `y = +1.15 m` (top `Z = +0.52 m`, returning East `0.25 m` at ramp entry) southward past the U-turn landing to terminate at **`y = -11.00 m`** (just below the south jamb of `W_S6`, top `Z = +0.38 m` or level `+0.48 m`, with a short E–W end return `y ∈ [-11.00, -10.75] m, x ∈ [-15.80, -14.80] m` into the sloping mulch bed; south of `y = -11.00 m` has NO concrete curb — Confirmed across `P1`, `P3 CAD`, `A1`, and `L4`!).
   - **5-Riser Concrete Entrance Steps & Extended Top Plaza Landing (`Measured P3 CAD + P1/P6` [`D3`]):**
     - **Steps (`y ∈ [+4.95, +10.80] m` clear width `5.85 m` between `0.25 m` cheek curbs; `x ∈ [-15.80, -14.35] m` = `1.45 m` run):** **5 risers (`0.124 m` each) / 4 treads (`0.362 m` each)** rising from `Z = 0.00 m` at `x = -15.80 m` to `Z = +0.62 m` at top nosing `x = -14.35 m` (`P1, P2, P3 CAD`).
     - **Top Plaza Landing (`Z = +0.62 m`):** Spans `x ∈ [-14.35, -12.27] m` across `y ∈ [+4.70, +10.80] m` (**extending `1.17 m` south of the `y = +5.87 m` entrance recess corner** to meet the top of Inner Ramp Run 2 at `y = +4.70 m`!), plus into the recessed vestibule threshold `x ∈ [-12.27, -11.16] m, y ∈ [+5.87, +10.13] m` (`P3 CAD, D3`).
     - **3 White Painted Pipe Stair Handrails (`~0.042 m` OD tubular steel, height `0.90 m` above stair nosings/landing = `Z = +0.90 → +1.52 m`):** Positioned at **`y = +5.10 m` (south), `y = +7.88 m` (center), and `y = +10.65 m` (north)** (`±0.10 m` [P1, P6, P3]). Each has a **`0.30 m` horizontal + downward loop return** beyond the bottom riser (`x = -16.10 → -15.80 m` at `Z = +0.90 m`) and a **`0.35 m` horizontal extension** onto the top landing (`x = -14.35 → -14.00 m` at `Z = +1.52 m`), supported on 2 vertical posts per rail.
   - **180° Switchback (Dog-Leg) Two-Run ADA Ramp (`Measured P3 CAD + L4 + P1/P6` [`D3`]):**
     - **Level Foot Entry Apron (`Z = 0.00 m`):** `x ∈ [-15.80, -14.25] m, y ∈ [+1.15, +2.55] m`.
     - **Outer Ramp Run 1 (sloping UP southward `Z = 0.00 → +0.28 m`):** Clear deck `x ∈ [-15.55, -14.25] m` (`1.30 m` wide), running from **`y = +1.15 m` (`Z = 0.00 m`)** south to **`y = -2.30 m` (`Z = +0.28 m`, `3.45 m` run = 1:12.3 ADA slope)**. Bounded on West by the outer retaining curb (`x ∈ [-15.80, -15.55]`) and on East by a **`0.20 m` center concrete divider curb wall** (`x ∈ [-14.25, -14.05] m, y ∈ [-2.30, +2.55] m`, top `Z ≈ +0.55 m`).
     - **Intermediate 180° U-Turn Landing (`Z = +0.28 m`):** Level concrete platform `x ∈ [-15.55, -12.75] m` (`2.80 m` E–W) × `y ∈ [-3.95, -2.30] m` (`1.65 m` N–S). Closed on South by an **E–W concrete retaining wall** (`y ∈ [-4.20, -3.95] m, x ∈ [-15.80, -12.26] m`, top `Z = +0.52 m`) holding back the South shrub planter (`y ∈ [-11.00, -4.20] m`, soil `Z ≈ +0.42 m`) (`P3 CAD, D3`).
     - **Inner Ramp Run 2 (sloping UP northward `Z = +0.28 → +0.62 m`):** Clear deck `x ∈ [-14.05, -12.75] m` (`1.30 m` wide), running from **`y = -2.30 m` (`Z = +0.28 m`)** north to **`y = +4.70 m` (`Z = +0.62 m`, `7.00 m` gentle 1:20.6 slope)** where it meets the Top Plaza Landing (`DN` arrow at `y = +4.70 m` on `P3 CAD`!).
     - **Ramp Handrails / Guardrails (White painted `~0.042 m` tubular steel, two-rail system with top rail `0.90 m` + mid-rail `0.45 m` above ramp surface + vertical posts every `~1.6 m` [P1, P6]):** Installed along **both sides of Outer Run 1** (`x = -15.50` & `-14.30 m`, `y ∈ [-2.30, +1.15] m`), **around the South/East perimeter of the U-turn landing** (`y = -3.90 m`), and along **both sides of Inner Run 2** (`x = -14.00` & `-12.80 m`, `y ∈ [-2.30, +4.70] m`, returning `0.30 m` onto the landings).
   - **Inner Wall Planter Strip (`x ∈ [-12.75, -12.26] m`, `0.49 m` wide, `y ∈ [-3.95, +4.70] m`, Measured `P3 CAD` + Estimated `Z` [`D3`]):**
     - Bounded on West by a **`0.15 m` concrete curb** (`x ∈ [-12.75, -12.60] m`, top `Z = +0.65 m` at north tapering/stepping with ramp curb to `+0.45 m` at `y = -3.95 m`) and on East by the `x = -12.26 m` building watertable; narrow soil/gravel bed at `Z ≈ +0.55 m` (merges south of `y = -4.20 m` into the full-width `x ∈ [-15.55, -12.20] m` South shrub planter bed). *(Movable benches, bike racks, and campus street lampposts remain site furniture — exclude or keep separate per `research_standard.md` §4.)*

---

## 6. Facade Materials and Daylight Color Comparison

Cross-comparing overcast April daylight [P1], close March portrait light [P7], bright summer sun [P2, P4, P5, P6], and overhead orthophotos [A1, A2] separates intrinsic material color from illumination:
1. **Main Wall Red Brick (Photographic estimate [P1, P4, P5, P7, P8]):** Standard modular clay brick (`203 × 68 mm` face with mortar, running bond), variegated collegiate blend (~75% warm russet/terracotta red, ~15% deeper burgundy-red, ~10% dark brown/charcoal clinker accents; matte rough clay `roughness ~ 0.85`; light grey-buff concave mortar joints).
2. **Accent Wall & Watertable Buff Brick (Verified in close-up [P7, P5, P4]):** Smooth/velour **warm cream-buff modular brick** in running bond (NOT monolithic limestone panels!), used for: (a) lower watertable courses (`Z < +1.13 m`), (b) West recessed entrance bay wall, (c) North curtain-wall upper spandrel, and (d) North logo panel field; light matching buff-grey mortar (`roughness ~ 0.82`).
3. **Cast Stone / Indiana Limestone Trim [P1, P4, P5]:** Smooth pale warm-cream/buff architectural cast stone / limestone (slightly lighter and smoother than the buff brick, jointed in ~1.2 m long blocks, `roughness ~ 0.78`) used ONLY for: watertable bevel cap, window sills, twin upper frieze bands, North logo-panel 4-sided frame, South canopy pier caps, and all parapet copings.
4. **Window, Curtain-Wall, and Door Frames [P1, P4, P5]:** **Clear-anodized brushed silver/light-grey aluminum** (`metallic ~ 0.75, roughness ~ 0.32`, light neutral silver-grey — NOT dark bronze/black!).
5. **Glazing [P1, P4, P5]:** Neutral dark grey-green tinted low-E insulated glass (moderately reflective in exterior daylight [P4], transmitting faint interior ceiling/partition tones in [P1]).
6. **Canopies & Sculpture [P1, P4, P5, P7]:** West curved canopy & South porte-cochere fascia/columns = smooth matte **off-white / light silver-white painted metal** (`roughness ~ 0.35`); Sculpture = **matte charcoal-black** left wedge + **matte off-white/light-silver** right note/flag; Building letters = **matte charcoal-black** painted metal.
7. **Roofs & Mechanical [A1, A2]:** Main 2-story and `L.R. 1` 1-story roofs + South canopy top = **bright off-white TPO/PVC membrane** (`roughness ~ 0.75`); SE sunken mechanical well deck = medium grey membrane/pads with **2 medium-grey sheet-metal HVAC RTUs**.

---

## 7. Interior Evidence Note (Brief 1.6 Exterior-Only Scope) & Gap Register

- **Interior Evidence Inventory (Out of Scope — Exterior-Only Mode):** First-floor room layout and square footages are documented in Schmidt Associates' `BALY-First-Floor.jpg` [P3] (Lobby 692 SF, Reception 125 SF, Stewart Lounge 533 SF, L.R.1 1356 SF, L.R.2 999 SF, S.R.1 702 SF, S.R.2 171 SF, Storage 381 SF, Stairs, Elevator, Restrooms, Mechanical). Purdue Libraries DB `#304` (`lib_campus_buildings_304_data.json` [H4]) lists all 15 Floor 1 rooms and 23 Floor 2 rooms (`210–242`: Ziek Conference Room 221, Kroemer Music Library 225, Director's Office 230, practice rooms, offices) and confirms **no basement**. No Second Floor plan or interior photo set is publicly posted on `purdue.edu`. For exterior glazing support (brief 1.6), simple Floor 2 slab at `Z ≈ +5.05 m`, interior backing walls, and visible north curtain-wall stair/landing hint prevent black voids or slab-across-window defects.

### Specific Unresolved Gaps & Conflicts
| Affected Face / Feature | Limitation & Sources Checked | Impact & Builder Guidance |
|---|---|---|
| **East 1-story outer wall (`e4`) & SE South wall (`e5`) street-level views** | Checked Purdue News/OEP/Libraries/PMO, Schmidt Associates, LHB, Kettelhut, Wikimedia Commons, Flickr, KartaView, Panoramax; Beacon GIS is HTTP 403 gated. No street-level photo of `e4/e5` exists publicly. | **Low–Moderate:** Footprint (`G2`), `Z = +8.00 m` parapet & `Z = +5.45 m` SE roof well (`L4, A1`), twin frieze bands (`P5` north return of `e3`), and exact Floor 1 openings (`4 windows + 2 doors` on `e4`, `0` on `e5` in `P3`) are constrained; only exact `E_W1..E_W4` sill height (`Est. Z = +1.98 m` matching `L.R. 2`) and small wall louvers/vents are estimated. |
| **Upper Floor 2 wall in East C-notch & South-Central bay (`x ∈ [-2.0, +7.85] m`)** | Obscured from West/North street photos; no Second Floor plan published (`BALY-Second-Floor.jpg` HTTP 404 on OEP). | **Low:** Keep unphotographed inner C-notch and South-Central Floor 2 walls as clean red brick with continuous twin frieze bands & coping rather than inventing unverified windows. |
| **GIS `NUM_LEVELS=5` / Library JSON `153000` sq ft** | Resolved source errors: GIS `5` is undocumented schema code; Library JSON `153000` is a trailing-zero typo for Purdue Newsroom's verified `15,300 sq ft` (2 stories + 1-story east wing). | **Resolved:** Model 2 stories (`Z = +10.64 m`) + 1-story east wing (`Z = +8.00 m`). |
