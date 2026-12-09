# Exterior Research Dossier: Martin C. Jischke Hall of Biomedical Engineering (`massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a`)

- **Stable Asset ID:** `massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a`
- **Second-Pass Queue Rank / Owner / Mode:** Rank `134` · Owner `Rossen` · Mode `exterior_only` (`AGENT_BRIEF.md` §1.6)
- **Official Building Name & Codes:** Martin C. Jischke Hall of Biomedical Engineering (`BLDG_ABBR = MJIS`, `OTHER_ABBR = BMED`, `BUILDING_1 = 1410`, `Building_F = 4000-WADM-1410`)
- **Street Address:** `206 S. Martin Jischke Drive, West Lafayette, IN 47907-2032`
- **Primary Occupant:** Weldon School of Biomedical Engineering (Purdue University College of Engineering)
- **Research Date:** `2026-12-09` (extends first-pass `audit/martin_c_jischke_hall`, retrieved `2026-10-26`)

---

## 1. Identity, Reference Date, Chronology, and Site Boundaries

### 1.1 Two-Phase Construction History & Target Reference State
Martin C. Jischke Hall of Biomedical Engineering sits at the northern gateway of Purdue's Discovery Park on the east side of S. Martin Jischke Drive, north of Hockmeyer Hall (`240 S. Martin Jischke Dr`) and west of Ray W. Herrick Laboratories (`140–177 S. Martin Jischke Dr`):

1. **Original Building (Completed Fall 2006; formally dedicated 2006/2008):**
   - **Architect:** BSA LifeStructures, Inc. (Kalevi Huotilainen, Design Principal), funded in part by the Whitaker Foundation (`$25M`, `~91,000–92,000 GSF`, 3 stories above grade + full basement).
   - **Plan Scope:** Occupied `loc_x = 0.00..59.40 m`, `loc_y = 0.00..57.94 m` (North-South main bar along S. Martin Jischke Drive + short southeast leg ending at the `8.12 m`-wide South red-brick stair/mechanical shaft `loc_x = 51.28..59.40 m`). Intentionally engineered in 2006 for a future eastward expansion toward Herrick Labs.
2. **Innovation Wing Addition (Groundbreaking June 2018; Grand Opening September 6, 2019; Portfolio Photography August 2020):**
   - **Architect:** BSA LifeStructures, Inc. · **Construction Manager:** Walsh Construction Co. (`$14M–$18M`, `29,500–30,405 GSF`, 3 stories above grade + mechanical/basement integration).
   - **Plan Scope:** Extends east from `loc_x = 56.02..85.09 m`, `loc_y = 0.93..29.95 m`, seamlessly continuing the 2006 architectural vocabulary (cool off-white architectural metal panels, warm running-bond red brick with recessed coursing reveals, blue-green curtain walls, and projecting corner glass boxes + vertical blade fins).
3. **Target Modeling Condition (Post-2019 Completed Facility, 2020–2026):**
   - Both Purdue GIS (`FID 407` in repo / `FID 10` live, `2,924.0 m²` footprint = `31,474 sq ft`), `INDIANAMAP-2023-ORTHO`, `ESRI-Z20-GIS`, `COMMONS-2019-SW` (`2019-08-27`), `EDUSNAP-05-SE` (`2020-08-20`), `BSA-N30-SE-DUSK` (`2020-08-20`), and `EDUSNAP-06-NE` (`2020-08-20`) depict the **completed L-shaped 2006 + 2019 facility**.
   - **Historical vs. Rendering Reconciliation:**
     - `PUR-UNS-2006-SW` (`2006-09`) and `COMMONS-2006-NW` (`2006-11`) predate the 2019 addition (`loc_x > 59.4 m` absent), **but** cross-checks against `COMMONS-2019-SW` and `EDUSNAP-06-NE` prove the 2006 West, SW, NW, 2006 South (`loc_x 0..59.4`), and 2006 East (`loc_y 24.3..57.9`) facades were **unchanged** in 2019 except for adding the 3-line brushed-metal building sign on the SW brick blade wall (`COMMONS-2019-SW`) and connecting the Innovation Wing east of `loc_x = 59.4 m`.
     - `PUR-RENDER-2018` (`wodicka-wing.jpg`) was a pre-construction rendering that omitted several built details (e.g., the NE 1-story white-framed glazed corner lounge box `loc_x 78.2..83.1` and exact mullion/brick proportions); **always follow built photographs `EDUSNAP-05-SE`, `BSA-N30-SE-DUSK`, and `EDUSNAP-06-NE` over `PUR-RENDER-2018`**.

### 1.2 Site Context & Ownership Boundaries
- **Standalone Structure:** MJIS has **no skybridges or above-grade tunnels** to neighboring buildings (`INDIANAMAP-2023-ORTHO`, `ESRI-Z20-GIS`).
- **Neighbors (read-only; outside MJIS asset):**
  - **East (`81 m` center-to-center):** `ray_w_herrick_laboratories` (`HLAB`, `FID 877`, across the paved N–S pedestrian mall at `loc_x ≈ 95 m`).
  - **North (`84 m`):** `massing_herrick_laboratories_2138103` (`Herrick Acoustics / HERL`, `FID 566`, across the north asphalt service/parking lot).
  - **South (`110 m`):** `hockmeyer_hall_of_structural_biology_hock_4d524ab` (`HOCK`, `FID 462`, across the E–W pedestrian mall & lawn south of `loc_y = -6 m`).
  - **West (`112 m`, across S. Martin Jischke Drive):** `massing_purdue_police_department_19f467e` (`Terry House / TERY`, `FID 626`).
- **Attached Architectural Site Wall (In Scope):** At the NW service corner (`loc_x ≈ 2.8, loc_y ≈ 49..57`), a low (`~2.8 m`) running-bond red-brick loading-dock screen wall with precast base and coping extends west/north to screen the service dock (`COMMONS-2006-NW`, `INDIANAMAP-2023-ORTHO`). Keep any screen-wall geometry strictly inside or flush with the existing asset/GIS vicinity without encroaching on S. Martin Jischke Drive sidewalks (`loc_x < -4 m`).

---

## 2. Coordinate Frames & 178-Segment CAD GIS Plan Geometry

### 2.1 Coordinate Frames
- **Manifest Placement Frame:** `kind: "massing"`, `placement_transform: "identity; object coordinates retained in campus world space"` (`X` east, `Y` north, `Z` up in metres from `40.4274° N, -86.9137° W`, `KX = 84719.229 m/deg`, `KY = 111040.0 m/deg`).
- **GIS Footprint Verification (`FID 407` repo = `FID 10` live, `0.000000 m²` symmetric difference):**
  - `179` ring points (`178` segments), area **`2,924.0 m²`** (`31,474 sq ft`).
  - **Campus XY Bounds:** `X ∈ [-655.195, -570.104] m` (span **`85.091 m`**), `Y ∈ [-607.907, -549.968] m` (span **`57.939 m`**). *(Note: cantilevered West/South upper glass boxes project ~`0.20–0.45 m` beyond the ground-wall ring, matching manifest `bounds_world_m` `X ∈ [-655.395, -569.901]`, `Y ∈ [-608.107, -549.765]`.)*
- **Research-Local Frame `(x, y)` used in tables below:**
  $$\text{Campus } X = -655.195 + x, \qquad \text{Campus } Y = -607.907 + y$$
  so `x ∈ [0.00, 85.09] m` (west to east) and `y ∈ [0.00, 57.94] m` (south to north).
- **Plan Orientation Grid (Dual-Axis Geometry!):**
  Inspection of the 178 GIS CAD segments reveals **two distinct orthogonal coordinate grids** intersected by the concave West arc:
  1. **True Cardinal Grid (`0.0° / 90.0°`):** Used on the **SW Pavilion** (`x = 0.00..0.03`, `y = 1.88..15.73`), **NW Pavilion outer walls** (`y = 47.98..57.13`), and **entire South Facade** (`y = 0.00..2.59` from `x = 14.15` to `81.56 m`, `dir = 179.9° / 89.9°`)!
  2. **Rotated Discovery Park Lab Grid (`+7.4°` CCW from East / `97.4°` / `-82.6°`):** Used on the **North Mechanical Wall** (`E04`, `dir = +7.4°`), **2006 East Curtain-Wall Wing** (`E05–E37`, `dir = -82.6°`), **West Entrance Return** (`v142`, `dir = +7.4°`), **2019 Innovation Wing North Curtain Wall** (`E60`, `dir = +7.4°`), and **2019 Innovation Wing East Brick Walls** (`E65–E68`, `dir = -82.6° / -172.6°`)!
  *Builders MUST preserve this exact `0.0°` vs `+7.4°` dual-grid geometry from the GIS CAD ring rather than forcing the building onto a single rectangle.*

### 2.2 Key CAD Plan Corners & Concave Arc Parameters (Measured from `FID 407`)
- **Concave West Curtain-Wall & Brick Arc (`v143..v175`, `y = 24.13..47.98 m`):**
  - Algebraic least-squares circle fit to all 33 CAD vertices yields **exact concentric circles** centered at **`Local (-65.99, 20.43) m`** (`Campus (-721.18, -587.48) m`):
    - **Outer Brick Pier Radius:** **`R_pier = 78.244 m`** (`256.71 ft`)
    - **Recessed `F1` Window Plane Radius:** **`R_window = 78.420 m`** (`257.28 ft`, inward reveal **`0.176 m`** = `7 in`)
    - **Arc Span:** From `(x=12.25, y=24.13)` (`θ = +2.7°`) northward to `(x=7.35, y=47.98)` (`θ = +20.6°`), containing **7** `1.83 m` (`6.00 ft`) window bays separated by `1.32 m` (`4.33 ft`) brick piers!
- **2006 East Facade CAD Pier/Window Comb (`E06–E36`, `x = 38.38 -> 42.09 m`, `y = 53.40 -> 28.26 m`, `dir = -82.6°`):**
  - **8** recessed `1.83 m` (`6.00 ft`) ground-floor window bays (`0.46 m` = `18 in` deep reveal) separated by **7** `1.52 m` (`5.00 ft`) brick piers, flanked by a `4.57 m` solid brick NE corner pier (`y = 53.40..57.94`) and `4.01 m` south end bay (`y = 28.32..24.34`).
- **South Facade CAD Pier Comb (`x = 26.93..75.94 m`, `dir = 179.9°`):**
  - **2006 South Run (`x = 26.93..51.28 m`):** **7** projecting `F1` white-panel piers (`0.91 m` wide × `0.72 m` deep, outer face `y = 1.83..1.87 m`) framing **6** recessed `2.41 m`-wide bays (`y = 2.55..2.59 m`).
  - **2006 South Red-Brick Shaft (`x = 51.28..59.40 m`, `L = 8.12 m`):** Projects south to `y = 1.35 m`.
  - **Expansion-Joint Glass Slot (`x = 59.40..61.00 m`, `L = 1.61 m`):** Recessed to `y = 2.06 m`.
  - **2019 South Run (`x = 61.00..74.59 m`):** `1.35 m` west pier + **3** intermediate `1.05 m`-wide × `0.70 m`-deep `F1` piers (`y = 1.83..1.85 m`) framing **4** `2.28 m`-wide bays (`y = 2.53..2.55 m`), terminated at `x = 74.59..75.94 m` by the `1.35 m`-wide **SE White Blade Fin** projecting to `y = 0.93 m`.

---

## 3. LiDAR, GIS Attribute, and Orthophoto Shadow Elevation Constraints

### 3.1 Dataset Provenance & Registration
- **LiDAR Source (`LIDAR-2018-QL2`):** USGS 3DEP / Indiana Statewide QL2 LiDAR tile `in2018_29951880_12` (`CRS: NAD83(HARN) / Indiana West ftUS EPSG:2966 + NAVD88 Geoid12B ftUS`, `z_scale = 0.30480061 m/ft`, acquired Spring 2018; `50,400` points in MJIS bbox).
- **Horizontal Registration:** Balanced 4-wall `p1/p99` fit against `FID 407` aligns LiDAR roof edges via `x_gis = x_lid - 2.11 m`, `y_gis = y_lid + 0.80 m` (`±0.37–1.16 m` edge spread from point spacing and eaves).
- **Surrounding Ground Datum (Class 2, `1.5–18 m` ring, `n = 10,035` pts):**
  - Median **`188.641 m` (`618.90 ft` NAVD88)**: West sidewalk `188.57 m` (`-0.07 m`), South mall `188.68 m` (`+0.04 m`), East mall `188.62 m` (`-0.02 m`), North service lot `188.78 m` (`+0.14 m`).
  - **Result:** Site grade is flat within **`±0.14 m`** (`Z = 0.00 m` local model ground on all 4 sides; basement `B = -5.49 m` is 100% below grade with zero walkout wells — **do not model below `Z = 0.00 m`** per `sp_render.py` ground constraint).

### 3.2 Master Vertical Elevation Schedule (`Z` above `188.641 m` Ground Datum)

| Level / Roof / Architectural Element | Local `Z` (m) | Basis & Uncertainty |
| --- | ---: | --- |
| **Finished Grade (`F1` Floor Slab)** | **`0.00 m`** | `LIDAR-2018-QL2` Class 2 median `188.641 m` (`±0.14 m` across W/S/E/N). |
| **Precast Concrete Water-Table / Sill Band** | **`0.45–0.60 m`** | Brick-course count (`7–9` courses) in `BSA-N30-SE-DUSK` & `PUR-UNS-2006-SW` (`±0.05 m`). |
| **`F1` Window / Storefront Head & Cantilever Soffit** | **`4.35 m`** | Brick-course & panel ratio below `5.49 m` `F2` slab across `BSA-N30-SE-DUSK`, `EDUSNAP-05-SE`, `PUR-EVENTS-W` (`±0.12 m`). |
| **`F2` White Fascia / Curtain-Wall Sill Band** | **`4.35–5.10 m`** | `0.75 m` metal fascia/spandrel band wrapping `F2` slab structure (`±0.10 m`). |
| **Second Floor Slab (`F02`)** | **`5.49 m`** (`18.0 ft`) | Purdue GIS `FID 407` attribute `"F02": 18` ft, corroborated by `5.65–5.81 m` 1-story roofs (`±0.10 m`). |
| **NE 1-Story Corner Lounge & NW 1-Story Canopy Roofs** | **`5.65–5.81 m`** | `LIDAR-2018-QL2` NW roof `med = 5.81 m` (`n=45`); NE lounge brick-course match `~5.65 m` (`±0.10 m`). |
| **North Loading Dock Inner Canopy Roof** | **`6.74 m`** | `LIDAR-2018-QL2` (`x 13..22, y 52..57`, `med = 6.74 m`, `±0.15 m`). |
| **Third Floor Slab (`F03`)** | **`10.36 m`** (`34.0 ft`) | Purdue GIS `FID 407` attribute `"F03": 34` ft (`16.0 ft = 4.88 m` `F2–F3` lab floor-to-floor, `±0.10 m`). |
| **Main 3-Story Structural Roof Slab (`R`)** | **`15.24 m`** (`50.0 ft`) | Purdue GIS `FID 407` attribute `"R": 50` ft (`16.0 ft = 4.88 m` `F3–Roof`). |
| **Main 3-Story TPO Roof Membrane (`2006` & `2019`)** | **`15.61 m`** | `LIDAR-2018-QL2` (`n=3,661`, `p10=15.56, med=15.61, p90=15.69 m`, `±0.08 m`). |
| **Main Curtain-Wall & White-Panel Parapet Coping** | **`16.08 m`** | `LIDAR-2018-QL2` (`med=16.06 m, p90=16.22 m`) + `INDIANAMAP-2023-ORTHO` 2019 N shadow `19.38 m × 0.830 = 16.08 m` (`±0.12 m`). |
| **SW Cantilevered Corner Glass Box Cornice (`x 14.5..18.5`)** | **`16.55 m`** | Projects `~0.47 m` above `16.08 m` parapet in `COMMONS-2019-SW` (`±0.15 m`). |
| **2006 North/NE/South & 2019 NE Red-Brick Parapets** | **`16.95–17.10 m`** | `LIDAR-2018-QL2` (`n=69`, `med=17.08 m`) + `EDUSNAP-06-NE` & `EDUSNAP-05-SE` (`±0.12 m`). |
| **SE Cantilevered Corner Glass Box (`x 75.9..81.6`) & SE Brick Mass** | **`17.20 m` / `17.65 m`** | `EDUSNAP-05-SE` & `BSA-N30-SE-DUSK`: glass box steps `+1.1 m` above `16.08 m` parapet; SE brick block `+0.45 m` higher (`±0.18 m`). |
| **NW, SW & Courtyard Stepped White-Panel Pavilions** | **`17.51–17.75 m`** | `LIDAR-2018-QL2`: SW `med=17.51 m`, NW `med=17.57 m`, Courtyard Connector `p10=17.68 m` (`±0.12 m`). |
| **NW Red-Brick Blade Fin & SE White-Panel Blade Fin** | **`18.06 m`** | `LIDAR-2018-QL2` NW fin `med=18.06 m`; SE white fin matches `~2.0 m` rise above `16.08 m` parapet in `EDUSNAP-05-SE` (`±0.15 m`). |
| **West-Central Raised Spine & Corrugated Rooftop Mech Screen** | **`18.66–18.74 m`** | `LIDAR-2018-QL2` raised spine `med=18.66 m` (`n=504`); silver metal screen top `p90=18.64..18.82 m` (`±0.12 m`). |
| **SW Monumental Brick Blade Wall, SW White Pylon, Courtyard Penthouse, RTUs & Twin Exhaust Flues** | **`19.50–19.65 m`** | `LIDAR-2018-QL2` SW blade `19.56 m`, SW white pylon `19.57 m`, Courtyard penthouse `19.50 m`, RTU peaks `19.62 m`; 2019 twin South flues `~19.4 m` (`COMMONS-2019-SW` + `INDIANAMAP-2023-ORTHO` shadow, `±0.25 m`). |

---

## 4. Per-Face & Per-Floor Opening Schedules

### 4.1 West Elevation (`x = 0.00..12.39 m, y = 57.13 -> 1.88 m`, North to South)
*Sources: `PUR-EVENTS-W`, `COMMONS-2006-NW`, `PUR-UNS-2006-SW`, `COMMONS-2019-SW`, `GIS-CAD` `v133..v178`.*

1. **NW Pavilion West Face (`x = 2.15..7.35 m, y = 57.13 -> 47.98 m`, `Z = 0.00..17.57 m`):**
   - **NW 1-Story Service Projection (`x 2.15..3.86, y 48.90..57.13, Z = 0.00..5.81 m`):** Windowless off-white panel fascia overhanging dark service recess at north end, connecting to freestanding `~2.8 m` red-brick loading-dock screen wall extending NW (`COMMONS-2006-NW`).
   - **Main NW White-Panel Wall (`x ~3.86..7.35`):**
     - `F1` (`Z = 0.00..4.35 m`): Off-white panel wall on north half; **1 recessed single-leaf anodized-aluminum glazed door + 2-pane transom** (`W ≈ 1.2 m, Z = 0.00..3.6 m`) immediately north of the NW brick blade fin (`PUR-EVENTS-W`).
     - `F2–F3` (`Z = 4.35..16.20 m`): **Cantilevered 2-Story Curtain-Wall Box** projecting `~0.45 m` west (`0.75 m` white soffit fascia at `Z = 4.35..5.10 m`), divided into **2 wide vertical columns × 6 horizontal tiers** on West + **1 narrow return column** on North/South returns (`PUR-EVENTS-W`, `COMMONS-2006-NW`).
2. **NW Red-Brick Blade Fin (`x = 7.35..8.05 m, y = 47.98 -> 47.12 m`, `Z = 0.00..18.06 m`):**
   - Solid running-bond red-brick fin (`0.92 m` thick N–S, projecting `~0.7 m` west of the adjacent curtain wall), rising `+1.98 m` above the `16.08 m` curve parapet.
3. **Concave Curved Central Facade (`x = 7.75 -> 12.39 m, y = 47.16 -> 24.13 m`, concentric `R = 78.244 / 78.420 m`, `Z = 0.00..16.08 m`):**
   - **`F1` Red-Brick Base (`Z = 0.00..4.35 m`):** Running-bond red brick with continuous `0.15 m` buff precast water-table band at `Z = 0.50..0.65 m`. Contains **7 identical punched windows** (`GIS v145, v149, v153, v157, v161, v165, v169`): each **`1.83 m` wide × `2.80 m` tall** (`sill Z = 0.65 m, head Z = 3.45 m`), recessed `0.18 m` behind `1.32 m`-wide brick piers, divided into **`2×2` lights** (narrow upper transom + tall lower panes, silver-anodized frames).
   - **`F2–F3` Concave Curtain Wall (`Z = 5.10..15.65 m`, between `0.75 m` lower white spandrel `4.35..5.10 m` and `0.43 m` upper white parapet band `15.65..16.08 m`):** **15 equal vertical columns** along the `~23.4 m` arc (`~1.56 m` module) × **6 horizontal tiers** (`F2` lower vision `5.10..6.20`, upper vision `6.20..8.65`, opaque blue-green spandrel `8.65..10.36`; `F3` lower vision `10.36..11.45`, upper vision `11.45..13.95`, top spandrel `13.95..15.65 m`), continuing seamlessly around the inner corner onto the `4.96 m` north wall of the West Entrance recess (`v142`) for **3 more columns**.
4. **Recessed West Public Entrance & SW Pavilion North Return (`x = 7.13..12.25 m, y = 24.13 -> 17.12 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** Deep covered entrance loggia; full-height anodized-aluminum double-door entrance storefront at back wall (`x = 12.25, y = 20.4..24.1`); square white-clad corner column (`0.61 × 0.91 m`, `v139–v140`) supporting the SW Pavilion corner at `(x=7.4, y=20.3)`.
   - **SW Pavilion North Return (`y = 17.12..20.40, x = 0.03..7.91`, `Z = 0.00..17.51 m`):** Open `F1` covered colonnade bay (`y 17.1..20.4`) + **1 vertical stack of `2×2` square windows (`W ≈ 1.85 m × H ≈ 2.60 m`) on `F2` and `F3`** (`PUR-EVENTS-W`, `COMMONS-2006-NW`).
5. **SW White-Panel Pavilion West Face (`E110`, `x = 0.00..0.03 m, y = 15.73 -> 1.88 m`, `L = 13.85 m`, `Z = 0.00..17.51 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** At north end (`y = 13.6..15.7 m`), **1 rectangular open corner portal/pass-through** (`W ≈ 1.8 m × H = 4.35 m`) into the West entrance walk; south of `y = 13.6 m`, windowless `3×3` off-white architectural panel wall (`PUR-UNS-2006-SW`).
   - **`F2–F3` (`Z = 4.35..15.85 m`):** **Cantilevered 2-Story Curtain-Wall Box** (`y = 2.50..11.20 m`, `W ≈ 8.70 m`, projecting `~0.45 m` west to `x ≈ -0.45 m`), divided into **5 equal vertical columns × 6 horizontal tiers** above a `0.75 m` white soffit fascia (`Z = 4.35..5.10 m`), abutting the **SW Monumental Red-Brick Blade Wall** at `y = 1.88..2.50 m`.

### 4.2 South Elevation (`x = 0.00..81.56 m, y = 0.00..3.66 m`, West to East)
*Sources: `PUR-UNS-2006-SW`, `COMMONS-2019-SW`, `EDUSNAP-05-SE`, `BSA-N30-SE-DUSK`, `GIS-CAD` `E53–E109`.*

1. **SW Soffit Setback & Monumental Red-Brick Blade Wall (`x = 0.00..14.45 m`):**
   - `x = 0.00..13.87 m` (`E109`, `y = 1.88 -> 3.66 m`): White-panel south return of SW Pavilion (`F1` windowless; `F2–F3` ends behind the brick blade wall).
   - `x = 13.87..14.45 m, y = 1.50..3.66 m`: **SW Monumental Red-Brick Blade Wall** (`Z = 0.00..19.56 m`, `6` horizontal 2-course brick reveals + precast base band + 3-line brushed-metal building sign on West face at `Z ≈ 2.2..3.6 m`).
2. **SW Cantilevered Corner Glass Box & Recessed SW Public Entrance (`x = 14.45..18.45 m, y = 1.49..3.66 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** Recessed `2.15 m` north (`y = 3.66 m`); glazed aluminum storefront (`3` columns wide) with centered double doors + transom.
   - **`F2–F3` (`Z = 4.35..16.55 m`):** Projecting corner glass box (`y = 1.49 m`) with `0.75 m` white soffit fascia (`4.35..5.10 m`) and `0.45 m` white top cornice (`16.10..16.55 m`): **4 vertical columns** on South × **1 wide column** on West return × **6 horizontal tiers**.
3. **SW Tall White-Panel Pylon & 3-Story Stairwell Curtain Wall (`x = 18.45..27.17 m, y = 0.00..1.87 m`):**
   - `x = 18.45..23.40 m` (`y = 0.00 m`): Windowless off-white panel pylon rising to **`Z = 19.57 m`** (`4`-panel grid wide above `F1`, with forward vertical pier `x 18.45..20.0` framing the SW entrance).
   - `x = 23.40..27.17 m` (`y ≈ 1.87 m`, recessed `~1.87 m` north of pylon face): **Full-height 3-story clear stairwell curtain wall** (`Z = 0.00..16.08 m`, **2 vertical columns × 9 horizontal lights**).
4. **2006 South Academic/Lab White-Panel Run (`x = 26.93..51.28 m`, `L = 24.35 m`, `Z = 0.00..16.08 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** **7** projecting white-panel piers (`0.91 m` wide × `0.72 m` deep, outer face `y = 1.85 m`) framing **6** deeply recessed `2.41 m` bays (`y = 2.57 m`), each holding **1 centered `2×2` window** (`W ≈ 1.80 m × H ≈ 2.80 m, sill Z = 0.65 m`).
   - **`F2` (`sill Z ≈ 6.35 m, head Z ≈ 9.25 m`) & `F3` (`sill Z ≈ 11.20 m, head Z ≈ 14.10 m`):** Flush white-panel upper wall at `y = 1.85 m` overhanging the `F1` recesses, with **6 `2×2` windows on `F2` + 6 `2×2` windows on `F3`** (`W ≈ 1.80 m × H ≈ 2.90 m`), centered over the 6 `F1` bays (`COMMONS-2019-SW`).
5. **2006 South Red-Brick Stair/Mechanical Shaft (`x = 51.28..59.40 m`, `L = 8.12 m`, `y = 1.35 m`, `Z = 0.00..17.10 m`):**
   - Solid windowless running-bond red brick (`0.50 m` proud of the white-panel wall), precast water-table band at `Z = 0.55 m`, `6` horizontal 2-course brick reveals, aluminum coping at `Z = 17.10 m` (`EDUSNAP-05-SE`).
6. **2006/2019 Expansion-Joint Glass Slot (`x = 59.40..61.00 m`, `L = 1.60 m`, `y = 2.06 m`, `Z = 0.00..16.08 m`):**
   - Full-height 3-story recessed curtain-wall slot (**1 vertical column × 9 tiers**, recessed `0.70 m` north of the brick shaft).
7. **2019 Innovation Wing South White-Panel Run (`x = 61.00..74.59 m`, `L = 13.59 m`, `Z = 0.00..16.08 m`):**
   - Same overhanging flush `F2–F3` white-panel wall (`y = 1.84 m`) above `0.70 m`-deep `F1` pier recesses (`y = 2.54 m`), divided by `1.35 m` west pier + **3** `1.05 m` intermediate piers into **4 bays** (`2.28 m` pitch):
     - **Bays 1–3 (`x = 62.35..71.27 m`):** **3 full-width `2×2` windows per floor** (`F1`, `F2`, `F3`, `W ≈ 1.80 m × H ≈ 2.90 m`).
     - **Bay 4 (`x = 72.31..74.59 m`, adjacent to SE white fin):** **1 half-width `1×2` narrow vertical window per floor** (`F1`, `F2`, `F3`, `W ≈ 0.90 m × H ≈ 2.90 m` — verified in `EDUSNAP-05-SE` & `BSA-N30-SE-DUSK`!).
8. **SE Tall White-Panel Blade Fin (`x = 74.59..75.94 m`, `W = 1.35 m`, `y = 0.93..2.58 m`, `Z = 0.00..18.05 m`):**
   - Projects `0.91 m` south of the `F2–F3` wall (`1.65 m` south of `F1` window plane), `2`-panel grid wide, rising to `Z = 18.05 m`.
9. **SE Cantilevered Corner Glass Box & Recessed SE Public Entrance (`x = 75.94..81.56 m, y = 2.57..6.40 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** Glazed corner vestibule (`4` columns wide on South × `3` columns deep on East return) with centered double doors + transom on South and internal glass airlock cube (`EDUSNAP-04-INT-VEST`, `BSA-N30-SE-DUSK`).
   - **`F2–F3` (`Z = 4.35..17.20 m`):** Cantilevered corner curtain-wall box (`0.75 m` white soffit fascia `4.35..5.10 m`, `0.45 m` white top cornice `16.75..17.20 m`): **4 vertical columns** on South × **3 vertical columns** on East return × **6 horizontal tiers** (vision + blue-green spandrels).

### 4.3 East Elevation of 2019 Innovation Wing (`x = 81.07..85.09 m, y = 6.40 -> 29.95 m`, South to North)
*Sources: `EDUSNAP-05-SE`, `BSA-N30-SE-DUSK`, `EDUSNAP-06-NE`, `GIS-CAD` `E61–E68`.*

1. **SE Red-Brick Block South Return (`E68`, `x = 81.07..85.09 m, y = 6.40..6.93 m`, `L = 4.06 m`, facing South, `Z = 0.00..17.65 m`):**
   - Running-bond red brick (`6` horizontal 2-course reveals + precast base band) with **1 tall single-leaf silver-anodized glazed stair egress door + 2-pane vertical transom** (`x ≈ 83.6..84.6 m, Z = 0.00..4.35 m`, `BSA-N30-SE-DUSK`); windowless on `F2–F3`.
2. **SE Red-Brick Block East Face (`E67`, `x = 85.09 -> 83.81 m, y = 6.93 -> 16.73 m`, `L = 9.88 m`, `dir = -82.6°`, `Z = 0.00..17.65 m`):**
   - Solid windowless running-bond red brick with continuous precast base band and `6` horizontal 2-course brick reveals (`EDUSNAP-05-SE`).
3. **Mid-East `1.06 m` Step-Out & 3-Story Glass Slot (`E66`, `x = 83.81 -> 84.86 m, y = 16.73 -> 16.86 m`, `L = 1.06 m`, facing SSE):**
   - Full-height **1-column × 9-tier** recessed vertical curtain-wall slot (`Z = 0.55..16.80 m`, seen in both `EDUSNAP-05-SE` & `EDUSNAP-06-NE`).
4. **NE Red-Brick Block East Face (`E65`, `x = 84.86 -> 83.09 m, y = 16.86 -> 29.26 m`, `L = 12.53 m`, `Z = 0.00..16.95 m`):**
   - `F2–F3`: Solid windowless running-bond red brick with horizontal 2-course brick reveals.
   - `F1`: Near south end (`y ≈ 17.8..18.8 m`), **1 narrow tall vertical window** (`Z = 0.65..3.45 m`, visible at far left of `EDUSNAP-06-NE`); northern section (`y ≈ 24.5..29.95 m`) wrapped by the **NE 1-Story Glazed Corner Box**.
5. **NE 1-Story White-Panel Glazed Corner Lounge (`E61–E64`, `x = 78.19..83.09 m, y = 28.63..29.95 m`, `Z = 0.00..5.65 m`):**
   - Off-white metal panel corner piers + `1.30 m` fascia parapet (`Z = 4.35..5.65 m`) framing clear storefront glazing (`Z = 0.55..4.35 m` over precast curb): **3 columns × 2 rows** on East face (`y 25.0..29.1`) and **3 columns × 2 rows** on North face (`x 78.2..82.1`, `EDUSNAP-06-NE`).

### 4.4 North-East L-Courtyard Elevations (`2019 North` + `Connector` + `2006 East`)
*Sources: `EDUSNAP-06-NE`, `INDIANAMAP-2023-ORTHO`, `LIDAR-2018-QL2`, `GIS-CAD` `E05–E60`.*

1. **2019 Innovation Wing North Facade (`E60`, `x = 78.29 -> 56.02 m, y = 28.63 -> 25.75 m`, `L = 22.46 m`, `dir = +7.4°`, `Z = 0.00..16.08 m`):**
   - `x = 74.5..78.29 m` (`~3.8 m` east end): Solid 3-story red-brick corner pier (`Z = 0.00..16.95 m`) rising behind the NE 1-story white-framed corner box.
   - `x = 56.02..74.50 m` (`~18.5 m` glazed run):
     - `F1` (`Z = 0.00..4.35 m`): **12-column clear storefront ribbon** (`6` structural double-bays: eastern 4 double-bays sit on `0.55 m` brick/precast sill curb; western 2 double-bays drop to grade with glass egress/courtyard doors).
     - `Z = 4.35..5.10 m`: Continuous `0.75 m` off-white metal fascia band.
     - `F2–F3` (`Z = 5.10..15.65 m`, `0.43 m` white parapet cap to `16.08 m`): **12 vertical curtain-wall columns × 6 horizontal tiers** (vision + blue-green spandrels).
2. **Courtyard Stepped White-Panel Connector (`E38–E59`, `x = 42.60..56.02 m, y = 22.05..26.21 m`, `Z = 0.00..17.75 m`):**
   - **Forward White Tower (`x = 51.65..56.02, y = 25.3..26.2, Z = 0.00..17.75 m`):**
     - `F1` (`Z = 0.00..4.35 m`): **2-bay open white-panel pier portico** (`0.45 m` deep piers `E52–E59`) sheltering recessed glass courtyard entrance doors (`EDUSNAP-06-NE`).
     - `F2` & `F3`: **2 `2×2` windows per floor** (`4` total) on North face + **1 `2×2` window per floor** on the `2.87 m` West step-back return (`E38`, `x ≈ 51.7`).
   - **Inner L-Corner Re-Entrant (`E34–E37`, `x = 42.60..51.73, y = 22.05..25.12, Z = 0.00..16.08 m`):** Full-height 3-story clear/spandrel curtain wall (**2 columns** facing North + **2 columns** facing East).
3. **2006 Main Wing East Facade (`E05–E37`, `x = 42.60 -> 38.24 m, y = 24.34 -> 57.94 m`, `L = 33.6 m`, `dir = 97.4°`, `Z = 0.00..16.08 m`):**
   - **`F1` (`Z = 0.00..4.35 m`):** Running-bond red brick (`0.55 m` precast sill band) with **8 deeply recessed (`0.46 m`) `1.83 m`-wide `2×2` windows** (`y` centers at `29.17, 32.49, 35.81, 39.14, 42.47, 45.79, 49.12, 52.44 m`), separated by `1.52 m` brick piers.
   - **`F2–F3` (`Z = 5.10..15.65 m`, `0.75 m` lower fascia + `0.43 m` top coping to `16.08 m`):** Flat **18-column × 6-tier** blue-green glass curtain wall (`y = 24.34..53.40 m`, `~1.61 m` column pitch).
   - **NE Red-Brick Corner Pier (`E05`, `y = 53.40..57.94 m`, `L = 4.57 m`, `Z = 0.00..17.08 m`):** Solid windowless red-brick tower rising `+1.00 m` above the `16.08 m` curtain wall (`EDUSNAP-06-NE`).

### 4.5 North Service & Loading Dock Elevation (`E00–E04`, `x = 2.80..38.24 m, y = 55.18..57.94 m`, West to East)
*Sources: `COMMONS-2006-NW`, `INDIANAMAP-2023-ORTHO`, `LIDAR-2018-QL2`, `GIS-CAD` `E00–E04`.*
- **NW White Pavilion North Face (`E02`, `x = 2.80..9.2 m, y = 57.11 m, Z = 0.00..17.57 m`):** Off-white panel wall with **1 stack of `2×2` square windows (`W ≈ 1.85 m × H ≈ 2.60 m`) on `F2` and `F3`** (`x ≈ 5.0..6.9 m`), above the `5.81 m` 1-story NW service projection (`COMMONS-2006-NW`).
- **Recessed Vertical Transition Slot (`x ≈ 9.2..10.5 m`):** Full-height dark-framed `1`-column vertical glass slot between the NW white pavilion and the North brick block (`COMMONS-2006-NW`).
- **Loading Dock Canopy & Pocket (`x = 10.5..16.97 m, y = 55.18..57.10 m, Z = 5.81–6.74 m`):** 1-story service dock structure (`LIDAR-2018-QL2` `5.81 / 6.74 m`) screened on the west by the `~2.8 m` freestanding red-brick yard wall; lower service/overhead doors are occluded from public viewpoints (`Gap G01` — model clean dark-metal service/overhead door bays consistent with the paved truck apron in `INDIANAMAP-2023-ORTHO`).
- **North 3-Story Red-Brick Mechanical/Research Block (`E04`, `x = 16.97..38.24 m, y = 55.18 -> 57.94 m`, `L = 21.45 m`, `dir = +7.4°`, `Z = 0.00..17.08 m`):** Upper `F2–F3` masonry verified by `COMMONS-2006-NW` as **solid windowless running-bond red brick** with horizontal 2-course recessed brick reveals; lower `F1` behind pine trees is service/mechanical wall (`Gap G01`).

---

## 5. Signature Architectural Details with Depth & Profiles

1. **Three Projecting Vertical Blade Walls (`NW`, `SW`, `SE`):**
   - **SW Monumental Red-Brick Blade Wall (`x = 13.87..14.45 m, y = 1.50..3.66 m, Z = 0.00..19.56 m`):**
     - `0.58 m` thick E–W × `2.16 m` projection south of `y = 3.66 m` (`0.38 m` proud of the cantilevered SW corner glass box), rising **`3.48 m` above** the `16.08 m` main parapet.
     - Articulated by a `0.15 m` smooth buff precast water-table band at `Z = 0.50..0.65 m`, **`6` horizontal recessed 2-course brick reveal bands** (`~0.04 m` inset every `~2.45 m` vertically), and a thin silver-grey prefinished aluminum parapet cap (`~0.08 m` tall).
     - **Dimensional Building Signage (`COMMONS-2019-SW`):** Mounted on the **West** face (`x = 13.87 m`, `y ≈ 1.7..3.4 m`, `Z ≈ 2.20..3.55 m`): 3 left-aligned lines of brushed silver aluminum sans-serif letters (~`0.22 m` cap height, `0.03 m` stand-off depth): `MARTIN C. JISCHKE` / `HALL OF` / `BIOMEDICAL ENGINEERING`.
   - **NW Red-Brick Blade Fin (`x = 7.35..8.05 m, y = 47.12..47.98 m, Z = 0.00..18.06 m`):**
     - `0.86–0.92 m` thick N–S, projecting `~0.70 m` west of the adjacent concave curtain wall, rising `1.98 m` above the `16.08 m` curve parapet, with matching precast base band and horizontal brick reveal courses (`PUR-EVENTS-W`, `COMMONS-2006-NW`).
   - **SE Tall White-Panel Blade Fin (`x = 74.59..75.94 m, y = 0.93..2.58 m, Z = 0.00..18.05 m`):**
     - `1.35 m` wide E–W × `0.91 m` proud of the `F2–F3` South panel wall (`1.65 m` proud of the `F1` window recess), rising `1.97 m` above the `16.08 m` South parapet, clad in off-white architectural metal panels (`2` vertical seam columns × `11` horizontal panel courses, `EDUSNAP-05-SE`, `BSA-N30-SE-DUSK`).

2. **Cantilevered `F2–F3` Glass Curtain-Wall Boxes (`NW West`, `SW West`, `SW Corner`, `SE Corner`):**
   - Cantilever **`0.45 m`** outward over `F1` walls (`NW West` and `SW West`) or span flush over deep **`2.15–3.87 m`** corner entrance recesses (`SW Corner` and `SE Corner`).
   - Supported visually on a crisp **`0.75 m`-tall off-white metal soffit/fascia band** (`Z = 4.35..5.10 m`) with flat white metal soffit ceilings (`recessed downlights` visible in `PUR-UNS-2006-SW` and `BSA-N30-SE-DUSK`).
   - Aluminum curtain-wall mullions: **`0.065 m` face width × `0.14 m` exterior cap projection** (`EDUSNAP-02-INT-SE`, `BSA-N30-SE-DUSK`); corner mullions meet cleanly at `90°` mitered aluminum corner posts.

3. **South Overhanging White-Panel Wall & Deep `F1` Pier Colonnade (`x = 26.93..51.28 m` & `61.00..74.59 m`):**
   - Ground-floor piers (`0.91–1.05 m` wide × `0.70–0.72 m` deep) carry the flush `F2–F3` panel facade at `y = 1.84..1.87 m`, creating deep shadow-casting `0.72 m` niches at `F1` (`Z = 0.00..4.35 m`).
   - Punched `2×2` windows on `F2–F3` are inset **`0.12–0.15 m`** inside crisp panel-return reveals with thin aluminum sills.

4. **Coursed Red-Brick Reveal Bands (`2006` & `2019` Brick Masses):**
   - All tall 3-story red-brick masses (`SW Blade Wall`, `2006 South Stair Shaft`, `SE Brick Block`, `NE Brick Block`, `2006 NE Pier`, `North Brick Block`) feature **horizontal 2-course recessed brick reveals** (`~35 mm` deep) aligned with the architectural panel joint grid (`every ~2.44 m` vertically), plus a continuous **`0.15 m` smooth buff-white precast concrete water-table band** at `Z ≈ 0.50..0.65 m` (`BSA-N30-SE-DUSK`, `EDUSNAP-05-SE`, `EDUSNAP-06-NE`).

---

## 6. Roof, Penthouse, and Equipment Plan

Cross-checked across `INDIANAMAP-2023-ORTHO` (`7.4 cm/px`), `ESRI-Z20-GIS`, `LIDAR-2018-QL2`, `EDUSNAP-06-NE`, and `COMMONS-2019-SW`:

1. **Main 3-Story Flat Roof Decks (`Z = 15.61 m`):**
   - Bright **white TPO/PVC single-ply membrane** with visible diamond drainage crickets (`INDIANAMAP-2023-ORTHO`), enclosed behind `16.08 m` off-white metal-coped parapets (and `16.95–17.75 m` stepped brick/panel corner volumes).
2. **West-Central Raised Spine Roof (`x = 17.0..24.5 m, y = 16.0..44.0 m, Z = 18.66 m`, oriented on `+7.4°` lab grid):**
   - Rectangular white-membrane step-up (`~7.5 m` wide × `28.0 m` long) immediately west of the mechanical well (`INDIANAMAP-2023-ORTHO`, `LIDAR-2018-QL2` `med = 18.66 m`).
3. **2006 Central Mechanical Screen Enclosure & Twin RTUs (`x = 24.5..33.8 m, y = 22.5..48.8 m`):**
   - Surrounded on N, E, S by a **corrugated horizontal silver-grey metal screen wall** (`Z = 16.08..18.74 m`, visible above the East curtain wall in `EDUSNAP-06-NE`).
   - Houses **2 large rectangular silver-grey packaged RTU/air-handler units** (`y ≈ 25..34 m` and `y ≈ 36..46 m`, top **`Z = 19.62 m`** in `LIDAR-2018-QL2`).
4. **South-Central Connector Mechanical / Monitor Box (`x = 45.0..56.8 m, y = 9.5..18.5 m, Z = 19.50 m`):**
   - Rectangular dark-interior / white-walled rooftop equipment & louver well (`~11.8 m` E–W × `9.0 m` N–S, rim **`Z = 19.50 m`** in `LIDAR-2018-QL2`, clearly framed in `INDIANAMAP-2023-ORTHO` & `ESRI-Z20-GIS`).
5. **2019 Innovation Wing Twin Cylindrical Exhaust Flues (`x ≈ 62.5..65.5 m, y ≈ 6.5..9.0 m, Z_top ≈ 19.4 m`):**
   - Two side-by-side vertical pale-grey metal lab exhaust stacks (`diameter ≈ 0.85 m` each, spaced `~1.6 m` on center) mounted on a curb on the western third of the 2019 roof, casting two parallel north shadows on `INDIANAMAP-2023-ORTHO` and rising prominently above the South parapet in `COMMONS-2019-SW`.

---

## 7. Multi-View Facade Material & Colour Map

All RGB values below are **uncalibrated photographic median samples** (`crop_detail_checks_and_colors.py`); lighting variations across sunny afternoon (`COMMONS-2019-SW`), sunny morning (`EDUSNAP-05-SE`), overcast (`COMMONS-2006-NW`), and dusk (`BSA-N30-SE-DUSK`, `EDUSNAP-06-NE`) are separated from intrinsic material albedo:

| Material Zone | Intrinsic Surface Specification | Multi-View Photographic sRGB Observations | Recommended Procedural Blender Target (Linear RGB, Roughness, Metallic) |
| --- | --- | --- | --- |
| **Architectural Metal / Composite Cladding Panels** (`NW`, `SW`, `South F2–F3 & F1 piers`, `SE fin`, `Courtyard Connector`, `NE 1-story box`, curtain-wall spandrel fascias) | Smooth matte cool off-white / very pale silver-grey insulated architectural panels on a `~1.50 m × 1.22 m` (`5 ft × 4 ft`) open-joint reveal grid (`15 mm` dark shadow seams). **Identical color across 2006 & 2019 wings** (`EDUSNAP-05-SE`). | Direct sun: `#dde7e9` (`COMMONS-2019-SW`), `#dad6c5` (`PUR-EVENTS-W` warm afternoon); open shade: `#afb9c0` (`EDUSNAP-05-SE`); overcast: `#808c9c` (`COMMONS-2006-NW`). | Cool off-white `(0.68, 0.71, 0.73)`, `Roughness = 0.42`, `Metallic = 0.08`, procedural panel-seam bump/darken grid. |
| **Running-Bond Red-Brown Brick** (`West F1`, `2006 East F1`, `NW & SW Blade Walls`, `2006 S Shaft`, `2006 NE Pier`, `North Wing`, `2019 SE & NE East Masses`) | Standard modular wire-cut/smooth red-brown clay brick in running stretcher bond with buff-grey mortar (`~10 mm` joints) and `2`-course recessed horizontal reveal bands every `~2.44 m`. **2019 brick matches 2006 brick** (`EDUSNAP-05-SE`). | Direct sun: `#957264` (`COMMONS-2019-SW`), `#a17f69` (`PUR-UNS-2006-SW`); grazing/dusk/overcast: `#4c3d3f` (`EDUSNAP-05-SE`), `#4f474c` (`COMMONS-2006-NW`). | Warm red-brown brick `(0.24, 0.11, 0.085)` with subtle course variation + buff mortar `(0.42, 0.40, 0.36)`, `Roughness = 0.82`, `Metallic = 0.0`. |
| **Precast Concrete Water-Table / Sill Band** (`Z = 0.50..0.65 m` on all brick walls) | Smooth pale buff-white architectural precast band (`0.15 m` tall, flush/proud `0.02 m`). | Sunlit `#dfd9ce`; dusk `#9c9994` (`BSA-N30-SE-DUSK`). | Pale warm limestone/precast `(0.62, 0.59, 0.54)`, `Roughness = 0.72`. |
| **Curtain-Wall & Window Vision Glass** (`West curve`, `2006 East`, `2019 North`, `NW/SW/SE boxes`, `2×2` punched windows) | Low-E insulated **blue-green (aquamarine)** architectural glass: semi-transparent in daylight (`EDUSNAP-05-SE`, `COMMONS-2019-SW`) and fully transparent to warm lit ceilings at dusk (`EDUSNAP-06-NE`, `BSA-N30-SE-DUSK`). | Sky-reflecting daylight: `#8daea2` (`PUR-EVENTS-W`), `#527983` (`PUR-UNS-2006-SW`), `#4d7d95` (`EDUSNAP-05-SE`). | Blue-green tinted glass `(0.42, 0.64, 0.62)`, `Roughness = 0.06`, `IOR = 1.52`, partial transmission (`~0.55–0.65`) over interior slabs/ceilings. |
| **Curtain-Wall Spandrel Glass** (between `F2` head & `F3` sill, and `F3` head & parapet) | Back-painted / opaque deep teal-green spandrel glass matching the vision tint without transmitting slab edges (`BSA-N30-SE-DUSK`, `ZOOM-WEST-SW`). | Deeper teal `#2c5660` (`PUR-UNS-2006-SW`, `BSA-N30-SE-DUSK`). | Opaque glossy blue-green spandrel `(0.05, 0.16, 0.19)`, `Roughness = 0.08`, `Metallic = 0.05`. |
| **Curtain-Wall Mullions, Doors & Rooftop Screen** | Clear/silver-grey anodized aluminum frames (`0.065 m × 0.14 m`) and corrugated silver-grey metal equipment screen (`EDUSNAP-06-NE`). | Neutral silver-grey `#8d959b` (`BSA-N30-SE-DUSK`). | Anodized silver aluminum `(0.38, 0.41, 0.43)`, `Roughness = 0.35`, `Metallic = 0.75`. |
| **Main Roof Membrane** | Bright white reflective TPO membrane (`INDIANAMAP-2023-ORTHO`, `ESRI-Z20-GIS`). | `#e8eaec` in nadir orthophoto. | Off-white TPO `(0.72, 0.73, 0.74)`, `Roughness = 0.68`. |

---

## 8. Interior Evidence & Through-Glazing Backing Note (`exterior_only` Mode)

Per `AGENT_BRIEF.md` §1.6, MJIS is in **`exterior_only`** mode: interiors are **not** modeled in detail or scored, and the current first-pass asset contains **zero interior geometry** (`level: "none"` — 1 hollow shell object).

- **Public Interior Evidence Available (for future interior pass reference only):**
  - Purdue BME Facilities & Safety pages (`fp_purdue_floor_plans.html`, `fp_purdue_building_information.html`) document 4 levels: Basement (`B = -5.49 m`, Machine Shop `B035`, isolated-slab optics labs; **fully below grade — omit per `sp_render` ground rule**), `F1` (`0.00 m`, lobbies, active-learning classrooms, Ann E. Rundell undergrad labs), `F2` (`5.49 m`, wet research labs, conference room, team collaboration), and `F3` (`10.36 m`, faculty BSL-2/molecular research labs & admin).
  - BSA LifeStructures / Education Snapshots (`edusnap_0`–`edusnap_4`, `bsa_extra_0`, `bsa_extra_1`, cached in `cache/.../refs/downloaded/`) provide 7 high-resolution interior photos of the 2019 Innovation Wing: `F1` SE terrazzo/carpet lobby & glass vestibule cube (`EDUSNAP-04-INT-VEST`), `F1` North active-learning classroom with round white columns (`bsa_5`), `F2/F3` SE cantilevered corner glass lounge with linear pendant clusters (`EDUSNAP-02-INT-SE`), open wet labs (`edusnap_0`), and graduate collaboration bullpens (`bsa_extra_0`).
- **Required Exterior Through-Glazing Support (`AGENT_BRIEF.md` §1.6):**
  - Because MJIS features expansive clear/blue-green curtain walls (`West curve`, `2006 East`, `2019 North`, `NW/SW/SE cantilevered corner boxes`, `SW 3-story stair window`), the second-pass builder **must** place clean `F1` (`0.00 m`), `F2` (`5.49 m`), and `F3` (`10.36 m`) floor slabs + acoustic-ceiling planes (`Z ≈ 4.20, 8.65, 13.95 m` — aligned **behind** the opaque spandrel bands, never cutting across clear vision panes!) + neutral off-white core/corridor backing walls (and simple stair flights behind the clear `SW` stair window `x 23.4..27.2` and `SE` stair door `x 83.6..84.6`) so exterior renders read naturally without black voids or see-through sky leaks.

---

## 9. Evidence-Led Construction Brief & Explicit Gap Register

### 9.1 Construction Priorities for the Second-Pass Builder
1. **Exact Dual-Grid Footprint:** Build directly from the 178-vertex `FID 407` CAD ring in campus world coordinates (with `AssetRoot` at identity inside `Asset_massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a`), preserving the `0.0°` cardinal South/SW/NW grid, `+7.4°` rotated Discovery Park lab grid, and concentric `R = 78.244 / 78.420 m` concave West arc.
2. **Stepped Heights:** Replace the uniform `14.2 m` box with the LiDAR/GIS-verified vertical hierarchy (`15.61 m` white TPO decks, `16.08 m` main parapets, `16.95–17.65 m` brick masses, `17.51–17.75 m` white corner/connector pavilions, `18.06 m` NW & SE blade fins, `18.66–18.74 m` raised spine & corrugated mechanical screen, `19.50–19.62 m` SW brick blade wall, SW white pylon, Courtyard penthouse & RTU/flue peaks, and `5.65–5.81 m` 1-story NE/NW corner volumes).
3. **Correct South Wall Geometry:** Model the `0.70–0.72 m` South piers at **`F1` only** beneath a **flush overhanging `F2–F3` white-panel wall**, with `6 × (2×2)` bays (`2006`), `8.12 m` solid brick shaft + `1.60 m` recessed 3-story glass slot, and `3 × (2×2) + 1 × (1×2)` bays (`2019`).
4. **Curtain Walls, Blade Fins & Signage:** Model real 3D mullion grids (`0.065 × 0.14 m`), distinct vision vs. opaque spandrel glass, cantilevered `0.75 m` white soffit fascias, horizontal 2-course brick reveals + `0.15 m` precast water-table bands, and the 3-line brushed-aluminum `MARTIN C. JISCHKE / HALL OF / BIOMEDICAL ENGINEERING` sign on the SW brick blade wall's West face.

### 9.2 Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Evidence Is Limited & Sources Tried | Modeling Impact & Defensible Treatment |
| --- | --- | --- | --- |
| **G01** | **North Service / Loading-Dock Lower Wall (`x = 10.5..38.2 m, y = 55.2..57.9 m, Z = 0.0..4.5 m`)** | Screened from S. Martin Jischke Dr by the `~2.8 m` freestanding brick yard wall (`COMMONS-2006-NW`) and from the north parking lot by dense evergreen pines (`INDIANAMAP-2023-ORTHO`, `ECN-CAM92-ROOF`). Checked Purdue BME pages, Wikimedia Commons, BSA LifeStructures, Education Snapshots, Walsh Group, and repo neighbor audits (`HERL`, `HLAB`, `LSPS`, `DCDH`); no close ground photo inside the enclosed dock exists. | **Minor exterior impact** (hidden in recess). Upper `F2–F3` solid red-brick wall (`Z = 17.08 m`), `GIS-CAD` wall steps (`E02–E04`), paved truck apron (`INDIANAMAP-2023-ORTHO`), and `5.81 / 6.74 m` LiDAR dock canopy heights are verified; model clean dark-metal service/overhead dock door bays under the `5.81–6.74 m` canopy and label as a functional estimate. |
| **G02** | **Post-2019 Airborne LiDAR Over the 2019 Innovation Wing (`x = 56.0..85.1 m`)** | USGS TNM check (`2026-12-09`) confirms the newest public 3DEP LPC over Tippecanoe County is `IN_Indiana_Statewide_LiDAR_2017_B17` (flown Spring 2018, pre-superstructure of the 2019 wing). | **Resolved to `±0.15–0.25 m`** by combining `INDIANAMAP-2023-ORTHO` (`7.4 cm/px`) north-shadow calibration (`19.38 m × 0.830 = 16.08 m` parapet) with direct photographic tie-in to the LiDAR-measured `2006` South parapet & `17.10 m` brick shaft in `EDUSNAP-05-SE` and `EDUSNAP-06-NE`. |
| **G03** | **Exact Inner Window/Door Arrangement Deep Inside the Recessed `West` (`x = 12.25, y = 20.4..24.1`) & `SW` (`y = 3.66, x = 14.5..18.5`) Entrance Pockets** | Both entrances sit `2.15–5.0 m` inside deep shadowed loggias in `PUR-EVENTS-W`, `PUR-UNS-2006-SW`, and `COMMONS-2019-SW`. | Storefront frame grid and double anodized-aluminum doors are partially visible in `PUR-EVENTS-W` and `COMMONS-2019-SW` and match BSA LifeStructures' documented `SE` entrance storefront (`BSA-N30-SE-DUSK`, `EDUSNAP-04-INT-VEST`) to high architectural confidence. |
