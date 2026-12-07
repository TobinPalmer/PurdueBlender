# Purdue Graduate Student Center — Second-Pass Exterior Research Dossier

- **Building ID:** `massing_purdue_graduate_student_center_af9c5c7` · **Second-pass rank:** 42 · **Mode:** `exterior_only` (`AGENT_BRIEF.md` §1.6, §1.7)
- **Official name & address:** Purdue Graduate Student Center (`PGSC`), 504 Northwestern Avenue, West Lafayette, IN 47906 (Purdue GIS `FID 526`).
- **Host structure:** Ground-level southwest brick colonnade and enclosed student-center pavilion nested at the southwest corner of the **Northwestern Avenue Parking Garage** (`PGNW`, Bldg ID `1142`, Purdue GIS `FID 550`).
- **Reference condition:** Current post-2014 PGSC exterior condition (`REF-01`, `REF-02`, `REF-06`), cross-checked against 2017–2018 USGS 3DEP / Indiana QL2 LiDAR (`REF-09`), OpenStreetMap (`REF-07`), and 2007 Purdue e-Archives oblique aerial (`REF-04`).

---

## 1. Identity, Chronology, and 3D Asset Ownership Boundary

### 1.1 Resolved Chronology
Earlier provisional notes flagged an apparent 1985 vs. 1986 vs. 1973 date conflict; public Purdue GIS (`GIS-01`, `GIS-02`) and archival records (`HIST-01`, `H2`, `H3`) resolve the sequence cleanly:
1. **1973-11-01 (`GIS-02`):** Original **Northwestern Avenue Parking Garage (`PGNW`, Bldg 1142)** completed as a 5-tier (7-half-level) precast concrete double-tee parking structure (`ENG-01`, CE Solutions structural record).
2. **1985-06-01 to 1986 (`GIS-01`, `HIST-01`, `H2`, `H3`):** Ground-floor southwest corner renovated and extended toward Northwestern Avenue with a 1-story red-brown brick arcade/pavilion to open Purdue's **Visitor Information Center (`VIC`)** (`GIS-01` still stores legacy path `G:\GIS\web_pages\html_pages\VIC.html`).
3. **January 2013 – August 2014 (`HIST-01`, PGSG `purduegradstudents.com`):** Visitor Information Center relocated to Purdue Memorial Union in Jan 2013; space reopened in August 2014 as the **Purdue Graduate Student Center (`PGSC`)**, housing PGSG and BGSA, with updated raised fascia lettering (`PURDUE GRADUATE STUDENT CENTER`) and window graphics (`REF-01`, `REF-02`).

### 1.2 Spatial Boundary & Master Integration Constraint
- **Plan containment (`[MEASURED: GIS-01, GIS-02]`):** PGSC's 9-vertex polygon (`FID 526`, local area `555.45 m²`) is `99.999%` nested inside the `FID 550` garage polygon (`8,293.23 m²`) in plan, occupying the southwest corner where `PGNW`'s 5-level diagonal wing bends due east toward the south stair/elevator tower (`REF-06`, `REF-10`).
- **Master scene Boolean cutout (`audit/purdue_graduate_student_center/master_integration.json`):** `purdue_campus_master.blend` clears a watertight Boolean cavity in `MasterOverride_NorthwesternParkingGarage_PGSC` (`FID 526` buffered `+0.20 m` in XY, `z = -0.50 .. +4.50 m`). The standalone `PGSC` asset owns **only** the 1-story brick student-center shell and its colonnade (`z <= 4.35 m`), NOT the upper concrete parking decks (`z = 4.5 .. 15.5 m`) or the concrete stair/elevator tower east of `v1`.
- **GIS-to-LiDAR horizontal registration offset (`[MEASURED: REF-06, REF-09 vs GIS-01/GIS-02]`):** Purdue's `BuildingShapesZip4` vector layer (`FID 526` and `FID 550` together) exhibits a uniform rigid shift of **`Δx ≈ +1.50 m, Δy ≈ -1.35 m`** relative to NAD83/WGS84 LiDAR (`REF-09`) and IndianaMap orthophotography (`REF-06`). Because both `PGSC` and `PGNW` in `modular/manifest.json` use `FID 526`/`FID 550` coordinates (`anchor = [153.0099, 261.4364] m`), **keep the asset anchored in the `FID 526` local frame** so placement and the `no_footprint_regression` gate remain exact, while applying LiDAR-measured relative depths and heights.

---

## 2. Coordinate Frames, Footprint Geometry, and Collinear Arcade Discovery

### 2.1 Local & Frontage-Aligned Coordinate Systems
- **Asset Local Frame (`[MEASURED: GIS-01, buildings.json]`):** Origin at `FID 526` campus-XY bounding-box center `[153.009934, 261.436409] m`; `+X` East, `+Y` North, `+Z` Up. Existing manifest `local_bounds_m`: `X = [-17.118, +15.634] m`, `Y = [-14.799, +13.577] m`, `Z = [0.000, +3.650] m`.
- **Frontage-Aligned Orthonormal Axes (`u_SE`, `v_NE`):** Northwestern Avenue frontage runs at compass bearing **`139.8°` SE** (`319.8°` NW):
  - `u_SE = +0.6455 * x - 0.7638 * y` (position SE along Northwestern Ave)
  - `v_NE = +0.7638 * x + 0.6455 * y` (depth NE into building perpendicular to Northwestern Ave)

### 2.2 Complete `FID 526` Vertex & Edge Schedule (`[MEASURED: GIS-01]`)

| Edge | Start `v_i` `(x, y)` m | End `v_j` `(x, y)` m | `(u_SE, v_NE)` start -> end (m) | Length (m) | Outward Normal | Physical Architectural Role |
|---|---|---|---|---:|---|---|
| `v6-v5` | `(-11.816, 3.465)` | `(-15.634, 0.272)` | `(-10.27, -6.79) -> (-10.30, -11.77)` | **4.977** | `320.1°` (NW) | **NW Return:** projects SW from concrete garage spandrel (`v6`) toward sidewalk; brick arcade extends ~2.0 m further SW to `Pier 1` with open walk-through portal. |
| `v5-v4` | `(-15.634, 0.272)` | `(-11.987, -4.093)` | `(-10.30, -11.77) -> (-4.61, -11.80)` | **5.688** | `230.1°` (SW) | **Bay 1 Recessed Storefront Line:** enclosed glazed lobby wall recessed `~2.00 m` NE behind the straight outer brick colonnade (`Pier 1` to `Pier 2`). |
| `v4-v3` | `(-11.987, -4.093)` | `(-12.899, -4.855)` | `(-4.61, -11.80) -> (-4.62, -12.99)` | **1.188** | `320.1°` (NW) | **Interior-Loggia Brick Step:** perpendicular brick wall right of entry doors (`REF-02`) stepping forward `1.19 m` from Bay 1 storefront to Bay 2 brick wall behind `Pier 2`. |
| `v3-v2` | `(-12.899, -4.855)` | `(-5.540, -13.541)` | `(-4.62, -12.99) -> (+6.77, -12.97)` | **11.383** | `229.7°` (SW) | **Bay 2 Recessed Window Wall:** running/common-bond brick wall with 2 narrow vertical windows, recessed `~0.60 m` behind outer `Pier 2`–`Pier 3` plane. |
| `v2-v1` | `(-5.540, -13.541)` | `(15.604, -13.577)` | `(+6.77, -12.97) -> (+20.44, +3.16)` | **21.143** | `180.1°` (S) | **South Elevation:** ground-level enclosure wall running due East beneath the 2-bay south concrete garage return (`REF-04`), ending at stair tower (`v1`). |
| `v1-v0` | `(15.604, -13.577)` | `(15.634, 2.235)` | `(+20.44, +3.16) -> (+8.38, +13.38)` | **15.812** | `90.1°` (E) | **East Interior Partition:** enclosed inside ground deck of `PGNW`. |
| `v0-v8` | `(15.634, 2.235)` | `(9.761, 2.198)` | `(+8.38, +13.38) -> (+4.62, +8.87)` | **5.873** | `359.6°` (N) | **North-East Step Partition:** enclosed inside ground deck of `PGNW`. |
| `v8-v7` | `(9.761, 2.198)` | `(0.291, 13.577)` | `(+4.62, +8.87) -> (-10.18, +8.99)` | **14.804** | `50.2°` (NE) | **North-East Interior Partition:** enclosed inside ground deck of `PGNW`. |
| `v7-v6` | `(0.291, 13.577)` | `(-11.816, 3.465)` | `(-10.18, +8.99) -> (-10.27, -6.79)` | **15.775** | `320.1°` (NW) | **North-West Interior Partition:** abuts ground-level vehicle entry/exit bay inside `PGNW`. |

### 2.3 Key Discovery: Strictly Collinear Outer Brick Colonnade vs. Stepped Enclosed Wall
- **Visual & LiDAR proof (`REF-01`, `REF-02`, `REF-06`, `REF-07`, `REF-09`):** Contrary to the first-pass builder (which broke a thin metal canopy around the `v4-v3` jog), **there is NO jog in the outer brick fascia, coping, or pier line.** `FID 526` traced the *enclosed conditioned wall* (`v5-v4` recessed storefront + `v4-v3` step + `v3-v2` window wall), excluding the open-air covered colonnade in front of `v5-v4`.
- **Measured projection (`[MEASURED: LiDAR REF-09]`):** In nadir LiDAR (`n = 144` roof returns, `n = 39` coping returns), the 1-story flat roof + outer parapet projects **`6.95–7.15 m`** SW from the concrete garage spandrel wall (`v_NE = -6.86 m` to `-13.99 m`). Mapped into the `FID 526` frame (where garage spandrel `v6` is at `v_NE = -6.79 m` and `v3-v2` is at `v_NE = -12.98 m`), the **`0.813 m`-deep outer brick piers (`Piers 1–3`) and continuous brick fascia** sit along **`v_NE = -13.58 .. -13.79 m` (outer face) to `-12.77 .. -12.98 m` (inner face)** across the full `17.07 m` span from `u_SE = -10.30 m` (`Pier 1`, local `≈ (-16.82, -0.73)`) to `u_SE = +6.77 m` (`Pier 3`, local `≈ (-6.02, -13.95)`).
- **Footprint gate safety:** Placing the outer pier/fascia line at `v_NE ≈ -13.60 .. -13.78 m` across `u_SE = [-10.30, +6.77] m` keeps local XY bounds within `X ≈ [-16.95, +15.63] m`, `Y ≈ [-14.20, +13.58] m` — **strictly inside** the manifest's `local_bounds_m` (`[-17.118, +15.634] × [-14.799, +13.577] m`), preserving `FID 526` on the enclosed shell with zero footprint regression.
- **SE Freestanding Brick Arcade (`Piers 4–6`, `Bays 3–5` — Outside `FID 526` & `FID 550`):**
  - `REF-02`, `REF-03`, `REF-04`, `REF-06`, `REF-07` (`OSM way/1103303762`), and `REF-09` (`66` LiDAR returns at `z = +4.31 m`) prove the brick fascia + piers continue dead-straight SE from `Pier 3` (`v2`, `u_SE = +6.77 m`) for **`20.3–21.4 m`** (`[MEASURED: OSM 20.5 m; LiDAR 21.4 m]`) to `Pier 6` near local `(7.3, -29.2)` (`u_SE ≈ +27.0 m`), forming **3 open un-roofed plaza bays (`Bays 3, 4, 5`, center-to-center spacing `~6.75 m`)** with no enclosed building behind them.
  - **Modeler gate constraint:** Because `(7.3, -29.2)` extends **`14.4 m` south of `buildings.json` `local_bounds_m` (`ymin = -14.799 m`)** and `15.6 m` outside `FID 526`, adding `Piers 4–6` to `Asset_massing_purdue_graduate_student_center_af9c5c7` risks failing the automated `no_footprint_regression` gate unless explicitly excluded or approved. Keep the standalone asset within `FID 526` / manifest XY bounds (`ending cleanly at Pier 3 / v2`), and note the un-assigned SE plaza screen wall in `TODO_handoff.md`.

---

## 3. Heights, Vertical Datum, Roof Form, and Brick-Course Calibration

### 3.1 Measured LiDAR Elevations (`REF-09`: USGS 3DEP / Indiana 2017 QL2 LiDAR)
CRS: `EPSG:3857` horizontal reprojected to campus local XY; `NAVD88` vertical metres (`74,562` points inspected in `[-90..+120] m` box):
- **SW Sidewalk Ground Datum (`z = 0.00 m` model):** **`190.18 m` NAVD88** (`[MEASURED: REF-09, n = 90 Class-2 bare-earth returns, p25 = 190.16 m, p75 = 190.19 m, IQR = 0.03 m]`). NW garage apron median = `190.20 m`; S courtyard plaza slopes down eastward to `189.81 m` median (`-0.37 m`), **keep asset `min_z = 0.00 m`** per `AGENT_BRIEF.md` §1.5/1.6 (`sp_render.py` ground-plane rule).
- **Outer Brick Parapet + Metal Coping Top (`z_top`):** **`4.32 m` ± `0.05 m`** above sidewalk (`[MEASURED: REF-09, SW parapet coping p75 = 194.50 m, p90 = 194.52 m, n = 39; SE freestanding arcade top median = 194.47 m, p75 = 194.50 m, n = 30; 194.50 - 190.18 = 4.32 m]`).
  - *Master-cutout check:* `4.32 m` clears `purdue_campus_master.blend`'s `z = 4.50 m` Boolean cutout (`0.18 m` clearance) without collision.
- **Projecting 1-Story Flat Roof Deck (`Bay 1` + `Bay 2` strip SW of garage spandrel):** **`4.01 m` ± `0.06 m`** median (`[MEASURED: REF-09, n = 144 roof returns, median = 194.19 m = +4.01 m]`), sloping gently SW for drainage from **`+4.18 m`** against the concrete garage wall (`v_NE = -6.8 m`) down to **`+3.92 m`** behind the `0.95 m`-thick outer parapet/fascia (`v_NE = -12.85 m`), forming an **interior parapet kerb of `0.31–0.40 m`** (`REF-06`, `REF-09`).
- **Portion Nested Beneath Host Garage (`v_NE > -6.79 m`):** Capped by a flat ceiling/roof slab at **`z = 4.18–4.32 m`** (`[ESTIMATED: matches outer fascia/roof junction and clears z = 4.50 m master cutout; host garage F02 = 10 ft = 3.05 m nominal deck interval in GIS-02, first spandrel bottom aligns right above PGSC coping at z ≈ 4.35 m in REF-01]`).

### 3.2 Exact 54-Course Masonry Vertical Schedule (`REF-01`, `REF-11`)
Counting courses directly on `Pier 1` and `Pier 2` in `REF-11` (`1920×1080` native pixels) gives **54 total brick course heights** (`36` pier courses + `18` fascia courses) below the sheet-metal coping. Calibrated to LiDAR `z_top = 4.32 m` (`pixel ratio` on `Pier 2`: `163 px` pier / `85 px` brick fascia / `8 px` coping = `256 px` total), each brick + mortar course equals **`77.4 mm` (`3.05 in` — standard US 3-inch / Engineer brick course, `4 courses ≈ 1 ft`)**:

| Vertical Zone (bottom to top) | Brick Courses / Construction | Z Range above Grade (m) | Height (m) | Basis & Source |
|---|---|---:|---:|---|
| **Colonnade Pier Shaft** (`Piers 1–3`) | `36` courses in **7-stretcher : 1-header American common bond** (`4` header courses at courses `8, 16, 24, 32` down from soffit; `3` stretcher courses at base) | `0.00 – 2.75` | **2.75** | `[MEASURED: 36 courses & 163/256 × 4.32 m in REF-11 + REF-09]` |
| **Recessed Soffit Ceiling** (`Bay 1` & `Bay 2`) | Smooth matte off-white/cream soffit recessed ~1 course above outer lintel bottom, with circular recessed can downlights | `z ≈ 2.82` | — | `[ESTIMATED: ~0.07 m reveal behind lower soldier lintel in REF-01, REF-02, ±0.04 m]` |
| **Fascia Lower Soldier Lintel** | `1` upright soldier course (`3` course heights tall, continuous across piers & spans) | `2.75 – 2.99` | **0.24** | `[MEASURED: REF-11]` |
| **Fascia Lower Stretcher Field** | `6` running-bond stretcher courses (carries `PURDUE GRADUATE STUDENT CENTER` letters at `z ≈ 3.14–3.45 m`) | `2.99 – 3.46` | **0.47** | `[MEASURED: REF-11]` |
| **Fascia Central Header Accent** | `1` continuous header/rowlock course (`[▪][▪][▪]` square brick ends across entire fascia) | `3.46 – 3.54` | **0.08** | `[MEASURED: REF-11, REF-02]` |
| **Fascia Upper Stretcher Field** | `5` running-bond stretcher courses | `3.54 – 3.94` | **0.40** | `[MEASURED: REF-11]` |
| **Fascia Upper Soldier Cornice** | `1` upright soldier course (`3` course heights tall directly beneath coping) | `3.94 – 4.18` | **0.24** | `[MEASURED: REF-11]` |
| **Sheet-Metal Parapet Coping** | Formed dark warm-gray/bronze-taupe metal cap (`~0.03 m` drip overhang, vertical seams every `~3.0 m`) | `4.18 – 4.32` | **0.14** | `[MEASURED: 8/256 × 4.32 m in REF-11 + REF-09]` |

---

## 4. Per-Face Opening Schedule & Signature Profiles (1-Story Exterior)

### 4.1 Southwest Principal Frontage (`Northwestern Avenue`, NW corner `u_SE = -10.30 m` -> SE corner `u_SE = +6.77 m`)
Starting at the **NW outer corner (`Pier 1`, `u_SE = -10.30 m`)** and moving **SE (`+u_SE`)** along the strictly collinear `17.07 m` outer colonnade line (`REF-01`, `REF-02`, `REF-11`):

1. **`Pier 1` (NW Corner Pier):** Square **`0.813 m × 0.813 m`** (`4 × 4` modular brick lengths = `32 × 32 in` `[MEASURED: exact 4-brick count per row on Pier 1 & 8-header count on Pier 2 in REF-11]`), `z = 0.00 .. 2.75 m` under continuous `1.57 m` fascia+coping (`z = 2.75 .. 4.32 m`).
2. **`Bay 1` Clear Arcade Opening (`u_SE = -9.49 .. -4.61 m`, clear width `4.88 m` `[MEASURED: GIS-01 + REF-01]`):**
   - **Signage on fascia above Bay 1:** Raised dimensional sans-serif block capitals reading **`PURDUE GRADUATE STUDENT CENTER`** in one line centered across Bay 1 (`span ≈ 4.6 m`, letter height **`0.31 m`** `[MEASURED: 4 brick courses in REF-11]`, `z ≈ 3.14 .. 3.45 m`, projection **`0.03 m`** `[ESTIMATED: shadow relief in REF-02 ±0.01 m]`).
   - **Left third inside Bay 1 (`u_SE ≈ -9.49 .. -8.30 m`, width `~1.19 m`):** **Open covered walk-through breezeway** connecting straight through to the open NW return portal (`REF-01` shows sunlit trees & pedestrian apron right through the left side of Bay 1!).
   - **Inner Storefront Corner Pier (`u_SE ≈ -8.30 .. -7.85 m`, recessed at `v_NE = -11.78 m`):** Brick corner pier (`~0.45–0.60 m` `[ESTIMATED: REF-01]`) framing the enclosed lobby corner.
   - **Recessed Dark-Bronze Storefront & Main Entrance (`v5-v4` plane at `v_NE = -11.78 m`, `2.00 m` recessed behind outer pier face; total width `~3.85 m` from `u_SE ≈ -7.85 .. -4.00 m`, full height `z = 0.00 .. 2.82 m` `[MEASURED/ESTIMATED: REF-01, REF-02]`):**
     - *Left Fixed Window Grid (`width ≈ 1.85 m`):* **2 equal columns × 4 equal horizontal rows** (`8` panes; dark bronze `0.055 m` mullions at `z ≈ 0.10, 0.75, 1.44, 2.13, 2.80 m`; graphic film wraps in `REF-01`/`REF-02` are interior/window signage — dark tinted glass with subtle interior backing is appropriate).
     - *Center-Right Paired Entrance Doors (`width ≈ 1.52–1.60 m`, two `0.76–0.80 m` leaves):* Door height **`2.13 m`** (`7'-0"` `[MEASURED: 104/136 soffit ratio in REF-11]`), `0.18 m` bottom rail, `0.06 m` stiles, vertical tubular dark-bronze/stainless pull handles (`z ≈ 0.90 .. 1.35 m`), topped by a **single undivided glazed transom** (`z = 2.13 .. 2.80 m`) spanning both doors (`REF-02`).
     - *Right Narrow Sidelight (`width ≈ 0.42 m`, visible in `REF-02`):* **1 column × 4 horizontal rows** aligned with the left 2×4 mullion grid!
   - **Perpendicular Brick Step Wall (`v4-v3`, at `u_SE ≈ -4.61 m`):** Solid running-bond brick wall (`depth ≈ 1.19 m` `[MEASURED: GIS-01]`, `z = 0.00 .. 2.82 m`) returning SW from the right edge of the sidelight to meet the back of `Pier 2` (`REF-02`).
3. **`Pier 2` (Intermediate Pier at `u_SE ≈ -4.61 .. -3.80 m`):** Square **`0.813 m × 0.813 m`** (`4 × 4` bricks `[MEASURED: REF-11]`), `z = 0.00 .. 2.75 m`.
4. **`Bay 2` Shallow-Recessed Brick Window Wall (`v3-v2`, `u_SE = -3.80 .. +5.96 m`, clear span `9.76 m` between `Pier 2` and `Pier 3`):**
   - **Wall plane:** Common-bond brick (`7 stretchers : 1 header`) recessed **`0.55 m`** (`[ESTIMATED: ~2.7 bricks visible on Pier 2 inner return in REF-11, ±0.08 m]`) NE behind the outer face of `Piers 2–3`, under a continuous `0.55 m` off-white soffit (`z ≈ 2.80 m`).
   - **Openings (`2` identical narrow fixed windows, `REF-01`, `REF-11`):**
     - **`Window 1` (NW):** Center `1.45 m` SE of `Pier 2` inner corner (`left jamb = 1.14 m = 5.5 bricks SE of Pier 2` `[MEASURED: REF-11]`); width **`0.61 m`** (`3` bricks / `8` upright soldiers `[MEASURED: REF-11]`), sill **`z = 0.85 m`** (`Course 11`), head **`z = 2.09 m`** (`Course 27`, opening height **`1.24 m`**), dark-bronze `0.05 m` aluminum frame recessed `~0.08 m` in brick jambs, single undivided dark tinted lite.
     - **`Window 2` (SE):** Identical **`0.61 m × 1.24 m`** (`z = 0.85 .. 2.09 m`), center **`~1.75 m` NW of `Pier 3` left face** (`[MEASURED: pixel homography REF-01, REF-02]`), leaving a **`~5.95 m`** solid brick center field between `Window 1` and `Window 2`.
     - **Signature Soldier-Course Spandrel Panels (`REF-11`):** Directly above BOTH `Window 1` and `Window 2` (`z = 2.09 .. 2.80 m`, `0.61 m` wide) are **3 stacked upright soldier courses** (`0.24 m` each), and directly below each sill (`z = 0.37 .. 0.85 m`, `0.61 m` wide) are **2 stacked upright soldier courses** flush with the brick wall!
   - *Movable site furnishings (exclude from building asset per `research_standard.md` §4):* Two square concrete blocks in Bay 1, two round concrete flower planters beneath Windows 1–2, and one precast bench between Windows 1–2.
5. **`Pier 3` (SE Corner Pier at `v2`, `u_SE = +5.96 .. +6.77 m`):** Square **`0.813 m × 0.813 m`** brick pier (`z = 0.00 .. 2.75 m`) terminating the `FID 526` SW frontage cleanly under the `4.32 m` fascia/coping.

### 4.2 Northwest Return (`v5-v6` Arcade Return, facing `320.1°` NW toward Garage Vehicle Portal)
Starting at **`Pier 1` (`v_NE = -13.78 m`)** and moving **NE (`+v_NE`)** `~6.99 m` back to the precast concrete garage column at `v6` (`v_NE = -6.79 m`) (`REF-01`, `REF-06`, `REF-09`):
1. **Continuous NW Return Fascia & Coping (`z = 2.75 .. 4.32 m`):** Identical `18`-course brick fascia (lower soldier, stretcher field, header band, upper soldier) + `0.14 m` dark metal coping returning `90°` NE from `Pier 1` to abut the garage column (`REF-01`).
2. **Open Walk-Through Portal (`v_NE = -12.97 .. -11.78 m`, clear width `~1.2–2.0 m`, `z = 0.00 .. 2.75 m`):** Completely open pedestrian breezeway (`REF-01`).
3. **NW Storefront Return (`v_NE = -11.78 .. -10.20 m`, width `~1.55 m`, `z = 0.00 .. 2.80 m`):** Dark-bronze 4-row fixed storefront glazing wrapping `90°` NE from the Bay 1 storefront corner (`visible inside left margin of REF-02`), transitioning NE-ward (`v_NE = -10.20 .. -6.79 m`, `~3.4 m`) into **solid common-bond red-brown brick wall** (`[ESTIMATED: dark brick visible behind garage column in REF-01 / SV60, ±0.4 m]`) meeting `v6`.

### 4.3 South Elevation (`v2-v1`, length `21.143 m`, facing `180.1°` South onto Tree Courtyard)
- **Evidence (`REF-04` 2007 oblique aerial, `REF-06` leaf-off ortho):** `v2-v1` runs due East beneath `2` structural bays (`~10.5 m` each) of the 5-level precast garage south return, ending at `v1` against the west wall of the glazed/precast stair & elevator tower (`g13..g19`). The SW brick arcade does **not** turn onto `v2-v1` (instead continuing SE across the courtyard as `Piers 4–6`, leaving an acute ~40° junction at `v2` with narrow daylight gap visible beside `Pier 3` in `REF-02`).
- **Schedule (`[ESTIMATED from REF-04 oblique aerial; no ground close-up exists]`):** `REF-04` shows dark red-brown brick enclosure wall at ground level under the precast concrete spandrel (`z = 0.00 .. 4.18 m`, capped by roof/parapet trim to `4.32 m`); tree canopy hides whether small secondary windows or a flush service door exist near `v1`. Model as clean common-bond brick matching the PGSC shell (no invented window arrays; a plain recessed brick wall or single understated service door near `v1` must be marked estimated).

### 4.4 Interior-of-Garage Faces (`v1-v0` `15.81 m` E, `v0-v8` `5.87 m` N, `v8-v7` `14.80 m` NE, `v7-v6` `15.78 m` NW)
- **Evidence & constraint:** Entirely enclosed inside the ground parking deck of `PGNW` (`FID 550`); zero public interior garage photos depict these walls (`unobtainable` from public sources). Because standalone `sp_render.py` renders `east`, `north`, `northeast`, and `northwest` exterior views of `Asset_massing_purdue_graduate_student_center_af9c5c7` in isolation, finish these four walls cleanly in matching PGSC brick (`z = 0.00 .. 4.18 m`) with continuous `0.14 m` top coping (`z = 4.18 .. 4.32 m`) and no invented windows (`[ESTIMATED: clean enclosure convention]`).

---

## 5. Facade-Specific Material and Color Map

Photographic colors are uncalibrated daylight observations compared across direct sun (`REF-01`, `REF-02`) and overcast/diffuse views (`PRIOR-SV`), never asserted as measured reflectance:
1. **Primary Masonry (`Piers`, `Fascia`, `Bay 2` & `S/Rear` Walls — `REF-01`, `REF-02`, `REF-11`):** Variegated **flash-burned / ironspot red-brown & dark plum-charcoal brick** (`~65%` warm medium terracotta-red, `~25%` deep maroon-brown, `~10%` dark manganese/ironspot brown-black bricks scattered randomly per unit) in `7:1` American common bond, with **high-contrast light buff/cream mortar** (`~10 mm` joints; mortar brightness strongly defines the grid at medium distance).
2. **Parapet Coping Cap (`REF-01`, `REF-02`, `REF-11`):** Matte **dark warm bronze-gray / charcoal-taupe** prefinished sheet metal (`roughness ~0.45`, low metallic sheen; appears lighter gray only on the sky-reflecting top horizontal face in `REF-02`).
3. **Storefront, Doors & Narrow Window Frames (`REF-01`, `REF-02`, `REF-11`):** **Dark bronze / anodized charcoal-brown aluminum** (`roughness ~0.30`), paired with **dark neutral-gray/bronze tinted reflective glass** (semi-transmissive in `sp_render` Cycles so interior ceiling/walls read faintly without black-box voids).
4. **Colonnade Soffit Ceiling (`REF-01`, `REF-02`):** Smooth matte **warm off-white / light cream** gypsum/stucco panel (`z ≈ 2.82 m`) with small dark-rimmed circular recessed downlights.
5. **Raised Fascia Lettering (`REF-01`, `REF-02`):** Matte/satin **off-white / pale silver-cream** dimensional block letters (`PURDUE GRADUATE STUDENT CENTER`).
6. **Flat Roof Surface (`REF-06`, `REF-09`):** **Medium warm tan-gray ballasted / single-ply membrane** (`z = 3.92 .. 4.18 m`) inside the `0.31–0.40 m` brick/metal parapet wall.

---

## 6. Interior Evidence Note (`exterior_only` Mode, `AGENT_BRIEF.md` §1.6)

Interior modeling is **out of scope** in `exterior_only` mode (keep existing first-pass schematic interior objects from `f3133fc447a1...` adjusted only so nothing clips the recessed `v5-v4` storefront or `v3-v2` windows, and ensure clean interior backing/floor/ceiling behind all glazing). Documented public interior evidence (`P1`, `wp_media_hits.json`, `purduegradstudents_pgsc.html`):
- **Ground floor (`100` level):** Lobby reception desk inside Bay 1 entrance, **The Lounge** (`the-lounge-1.jpg`, `the-lounge-2.jpg` — acoustic tile ceiling, green/brown wood-framed lounge seating, **no exterior windows visible in Lounge photos**, indicating the two Bay 2 narrow windows likely light perimeter offices/rooms), **Room 105 A & B** (`room-105-a-and-b-1/2.jpg` — windowless divisible 60-person conference room), **The Kitchen** (`kitchen-1/2.jpg`), **Room 108** (`room-108-1.jpg`, 12-person boardroom), and **Room 112** (`room-112-1.jpg`, 4-person interview room).
- **Below grade:** **Basement Study Area** (`basement-study-area-1/2.jpg`, windowless remodeled lower-level study room explaining GIS `NUM_LEVELS=2`; fully below grade and **must NOT be modeled below `z = 0.00 m`** per `sp_render.py` ground-plane constraint).

---

## 7. Specific Gap and Conflict Register

| Feature / Face | Why Unresolved in Public Sources | Sources Tried | Modeling Treatment & Impact |
|---|---|---|---|
| **South Face (`v2-v1`) ground close-up** | Occluded at street level by angle from Northwestern Ave and by courtyard trees in `REF-04`/`REF-06`. | Purdue OGSPS/PGSG WP APIs, e-Archives (`5` collections), Wikimedia Commons (`400 m` geosearch), Flickr, KartaView, Purdue GIS. | Low impact inside campus master (tucked under garage); medium in standalone `south` render — use clean common-bond brick + continuous `4.32 m` coping, explicitly labeled estimated. |
| **Interior-of-garage walls (`v1-v0-v8-v7-v6`)** | Inside covered ground parking deck of `PGNW`; no public interior garage photos or public floor plans (`VIC.html` is internal campus path; Archives `UA62` PDFs return HTTP 403). | Purdue Campus Map/ADA GIS layers, CE Solutions portfolio (`ENG-01`), PlugShare, Commons, Flickr, e-Archives. | Zero impact in integrated campus; for standalone `north/east` renders, finish cleanly in matching PGSC brick + coping (`estimated`). |
| **SE Freestanding Arcade (`Piers 4–6`) ownership** | Physically continuous with PGSC colonnade (`REF-02`, `REF-07`, `REF-09`) for `20.5–21.4 m` SE of `v2`, but omitted from both `FID 526` (`PGSC`) and `FID 550` (`PGNW`). | `GIS-01`, `GIS-02`, `OSM way/1103303762`, `REF-06`, `REF-09`, `REF-10`. | Extending asset `14.4 m` south of manifest `local_bounds_m` risks failing `no_footprint_regression`; terminate asset cleanly at `Pier 3` (`v2`) and record SE plaza arcade for master integration in `TODO_handoff.md`. |
