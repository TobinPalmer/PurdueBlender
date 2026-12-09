# Chauncey Cooperative (`massing_chauncey_cooperative_fid805`) — Second-Pass Exterior Research Dossier

- **Building Name:** Chauncey Cooperative House (historically *Chauncey House*; Purdue's longest-running men's student cooperative, founded Fall 1937)
- **Street Address:** 215 S. Chauncey Avenue, West Lafayette, IN 47906 (west side of S. Chauncey Ave, immediately south of Tommy R. Johnston Neighborhood Park at 221 W. Wood St and north of 223 S. Chauncey Ave)
- **Stable ID / Queue Rank / Owner / Mode:** `massing_chauncey_cooperative_fid805` | Rank `150` | `Rossen` | **`exterior_only`** (`AGENT_BRIEF.md` §1.6)
- **Asset & Collection:** `modular/buildings/massing_chauncey_cooperative_fid805.blend` -> Scene `Building_massing_chauncey_cooperative_fid805`, Collection `Asset_massing_chauncey_cooperative_fid805`, root empty `AssetRoot` at `(0, 0, 0)`
- **Manifest Origin (`placement_origin_xy_m`):** **`[476.038305, -651.340747]`** m in Purdue campus frame (`LAT0 = 40.4274`, `LON0 = -86.9137`; `X = (lon + 86.9137) * 84810.604165`, `Y = (lat - 40.4274) * 111040.0`)
- **Vertical Datum (`z = 0.000 m`):** Immediate surrounding lawn & driveway median grade = **`181.183 m` NAVD88 (`594.43 ftUS`)** (`2018 USGS 3DEP QL2 LiDAR`, `S13`)
- **Target Reference Condition:** **Post-Summer-2014 contemporary exterior (`2014–2026`)** — white `0.110 m` horizontal clapboard siding, post-2004 white `1-over-1` replacement sashes with matte black louvered shutters, post-Summer-2014 medium-grey architectural asphalt shingle roof (**pre-2014 brick chimney removed above roofline**), L-shaped East & SE wraparound Victorian porch (`"CHAUNCEY"` gable pediment, open vertical-spindle frieze, `"2 1 5"` column, rusticated grey rock-faced concrete-block piers & 2-course pierced checkerboard balustrade), South 2F steel fire escape, and reddish-brown `"CHAUNCEY COOPERATIVE EST. 1937"` front-lawn monument sign
- **Source Index:** [`../../../../audit/massing_chauncey_cooperative_fid805/second_pass/reference_index.json`](../../../../audit/massing_chauncey_cooperative_fid805/second_pass/reference_index.json) (`S01–S14`)

---

## 1. Identity, Historical Chronology & Era Reconciliation

1. **Construction (`c. 1894–1895`) & Pre-Cooperative Era (`1900–1937`):**
   - Primary house records (`HIST-CHAUNCEY-ICS`, `wb_2004_history.htm`) document that **Elizabeth Cason purchased Lot #16 in Ellsworth's Subdivision** (part of Elihu Chauncey's 1836 estate) in **1894** and built the 2.5-story Folk Victorian / Queen Anne vernacular residence shortly thereafter (`c. 1894–1895`). Tippecanoe County Assessor parcel **`79-07-19-428-003.000-026`** (`PIN 164028000070`, `GIS-TIPP-984182104`) records **`3,076 sq ft` (`285.8 m²`)** finished living area (`Year_Built = 1910`, standard Tippecanoe pre-1915 placeholder also assigned to 223 S. Chauncey & 238 Pierce St).
   - **John M. Rynerson** owned the house (`1900–1905`); **Mrs. Nellie Blickenstaff** purchased it in **1921** and leased it to student chapters prior to cooperative conversion (**Kappa Delta Rho** in *1923–1924 Debris*, **Themis** in *1927–1928 Debris*, and **Purdue Commons Club** in *1931–1932 Debris*).
2. **Chauncey Cooperative Founding (`Fall 1937` – Present):**
   - Organized in April 1937 by Purdue students with Rev. William A. McFadden (founder of Purdue cooperative housing) and occupied in **Fall 1937** (`capacity 22 members`). Listed continuously by Purdue FSCL (`https://www.purdue.edu/fscl/councils/cooperatives/houses.php`) and Purdue Campus GIS (`BLDG_ABBR = "SOC"`, `BUILDING_1 = "6918"`, `ADDRESS = "215 S Chauncey"`, `OWNER = "COOP"`, `GlobalID = {F14FB6BD-6DEE-4320-9611-09DEFB040B1C}`; `FID = 805` in Oct 2026 snapshot, `FID = 732` in Dec 2026 live layer with `0.000000 m` vertex difference).
3. **Documented Exterior Renovations (Critical Era Reconciliation):**
   - **Pre-1956 -> Modern:** *1956 Debris* (`S06A`) shows 19th-century iron ridge cresting and unshuttered wood windows; the iron ridge cresting was removed mid-century, and black louvered shutters were added to primary windows by 2003 (`S03A`).
   - **2004 Whole-House Window Replacement (`wb_2004_news.htm`):** Documented in Aug 2004 (*"replacing all the windows to help make energy use more efficient"*), establishing crisp white `1-over-1` vinyl/clad double-hung sashes (`no vertical muntins!`). Window A/C units seen in summer/fall photos (`S01`) are seasonal movable items — omit permanent A/C boxes.
   - **Attic Louver Shutters (`2004–2005` vs `2008`):** `S03A` (`2004`) and `S03B` (`2005`) show **symmetric left + right black shutters** flanking the paired East attic louver; in Sept 2008 (`S01`), the left shutter had temporarily blown off. Model the **complete symmetric pair** (or note if matching `S01`).
   - **Summer 2014 Roof Replacement & Chimney Removal (`HIST-CHAUNCEY-ICS`, `S09` vs `S10`, `S13`):** Announced `2014-04-07` (*"Chauncey's New Roof Expected Over Summer '14"*). Comparing the 2013 (`S10`) vs. 2023 (`S09`) 3-inch IndianaMap orthophotos and 2018 QL2 LiDAR (`S13`) proves **100%** that Summer 2014 re-roofing replaced the dark weathered shingles with **medium-grey architectural asphalt shingles** and **demolished the interior red-brick chimney stack above the roofline** (leaving only a small `0.15 m` dark plumbing vent pipe at `X = +0.5, Y = +0.8 m`). **Do NOT model a rooftop brick chimney in the contemporary state.**
4. **Site Boundaries & Critical Orientation Check:**
   - **East (`+X`):** **S. Chauncey Avenue** sidewalk (`X ≈ +12.5..+14.2 m`) and street curb (`X ≈ +15.2 m`). **Front gable & wraparound porch face EAST (`+X`)!**
   - **North (`+Y`):** House's gravel/paved **North parking drive** (`Y = +3.5..+9.5 m`), separated by **9 black steel pipe bollards** (`Y ≈ +9.8 m`, `S04`, `S10`) from **Tommy R. Johnston Neighborhood Park** (`221 W. Wood St` basketball court, `S11`).
   - **South (`-Y`):** Narrow grass side yard (`Y = -7.8..-12.5 m`) bordering the 2.5-story Victorian house at **`223 S. Chauncey Ave`** (`PIN 164028000060`, visible as the pink house on the left of `S01`!).
   - **West (`-X`):** Gravel/asphalt rear parking lot (`X = -12.5..-30 m`) and a separate detached 1-story white garage (`X = -41.5..-32.3 m`, `32 m` West — outside `FID 805`, do not include in asset). No party walls, bridges, or shared structures exist.

---

## 2. Coordinate Frame, Footprint Reconciliation & Site Grading

### 2.1 Resolving Purdue GIS `FID 805` vs. Tippecanoe County `Layer 37` & `2018 QL2 LiDAR` (`S12`, `S13`)
Keep `placement_origin_xy_m = [476.038305, -651.340747]` and `AssetRoot = (0, 0, 0)` **100% locked**. Cross-checking Purdue GIS `FID 805/732` (`cyan` in `S12`), Tippecanoe County Building Footprints (`Layer 37`, `Record 984182104`), the 2023 true-nadir 3-inch orthophoto (`S09`, `S12`), and 2018 QL2 LiDAR (`S13`) reveals why `FID 805` has 16 outer vertices (`253.35 m²`):

| Dataset / Sub-Polygon | Vertices | Area (`m²`) | Local `X` (`m`) | Local `Y` (`m`) | Physical Meaning (`Proven in S12 + S13`) |
| --- | ---: | ---: | :---: | :---: | --- |
| **Purdue GIS `FID 805 / 732`** (`outer envelope`) | 16 | `253.35` | `[-12.19, +10.50]` | `[-7.12, +7.77]` | Traces West 1F shed (`-12.19`), South fire escape (`V12..V15`), and East porch (`+10.46`), **but erroneously traced across the jet-black North house shadow & parked pickup truck on the gravel driveway (`V04..V08`, `Y = +3.5..+7.77 m`, where LiDAR `z = 0.0–1.8 m`)!** |
| **2.5-Story Main Clapboard Shell** (`Tipp FID 158446` + LiDAR lock `dx=+1.70, dy=-0.98 m`) | 12 | `134.25` | **`[-8.06, +7.77]`** | **`[-6.41, +3.42]`** | True 2.5-story structural clapboard walls (`15.83 m = 52.0 ft` E–W × `7.32 m = 24.0 ft` East front wing widening to `9.83 m = 32.2 ft` N–S cross-wing). |
| **1F L-Shaped East & SE Wraparound Porch** (`Tipp FID 158449` + LiDAR lock) | 6 | `34.17` | **`[+2.83, +10.24]`** | **`[-7.71, +1.46]`** | `2.47 m` (`8.1 ft`) deep East front porch (`Y = -7.71..+1.46 m`, `9.17 m` wide) wrapping `7.41 m` West along SE ell (`Y = -7.71..-5.22 m`). |
| **1F West Rear Shed Addition** (`Tipp FID 158448` + LiDAR lock) | 5 | `11.80` | **`[-11.95, -8.06]`** | **`[-2.64, +1.35]`** | `1-story` West utility/kitchen addition (`~3.89 m` E–W in LiDAR `S13B` × `3.99 m` N–S, `4.27:12` shed roof w/ small skylight curb). |
| **1F SW Rear Entry / Mudroom** (`Tipp FID 158447` + LiDAR lock) | 4 | `7.60` | **`[-9.03, -6.56]`** | **`[-5.70, -2.64]`** | `1-story` SW rear entry porch/mudroom (`2.47 m × 3.06 m`, `2.31:12` low hip/shed roof). |

### 2.2 Construction-Ready Structural Vertex Table (`2.5-Story Main Shell`, Counter-Clockwise, Local `m`)
Principal building axes have a slight `~0.8°` CW rotation (`or may be built cleanly to the exact vertex coordinates below`, matching `S12` & `S13` to `<0.10 m`):
- **`S07` (NE Front Corner):** `(+7.81, +2.07)` -> **`S08` (SE Front Corner):** `(+7.73, -5.25)` — **East Principal Front Gable Wall** (`length 7.32 m = 24.0 ft`, ridge centered at `Y = -1.56 m`).
- **`S08` (`+7.73, -5.25`) -> `S09` (`+2.86, -5.19`):** **South Wall of East Front Wing** (`length 4.87 m`, sheltered under SE wraparound porch).
- **`S09` (`+2.86, -5.19`) -> `S10` (`+2.84, -6.41`):** **East-Facing Step of South Cross-Wing** (`length 1.22 m = 4.0 ft`, inside SE porch end).
- **`S10` (`+2.84, -6.41`) -> `S11` (`-2.03, -6.36`):** **South Cross-Gable End Wall** (`length 4.87 m = 16.0 ft`, carries `2×2` windows & 2F steel fire escape projecting South to `Y = -6.96 m`).
- **`S11` (`-2.03, -6.36`) -> `S00` (`-2.02, -5.75`):** **West-Facing Step of South Cross-Wing** (`0.61 m = 2.0 ft`).
- **`S00` (`-2.02, -5.75`) -> `S01` (`-6.59, -5.70`):** **South Wall of West Rear Wing** (`length 4.57 m = 15.0 ft`).
- **`S01` (`-6.59, -5.70`) -> `S02` (`-6.56, -2.65`) -> `S03` (`-8.08, -2.64`) -> `S04` (`-8.02, +3.46`):** **Stepped West Rear Wall** (`recessed behind the 1F SW addition S01-S02 and 1F West shed addition S03-S04`; upper 2nd-floor wall under the `15.6:12` West hip runs straight along `X = -8.05 m` from `Y = -5.70` to `+3.46 m`, or steps above `S01-S02` at `X = -6.58 m`).
- **`S04` (`-8.02, +3.46`) -> `S05` (`+2.95, +3.34`):** **North Cross-Wing Park Wall** (`length 10.97 m = 36.0 ft`, `3×2F` windows + oval window + `1F` window + North side door).
- **`S05` (`+2.95, +3.34`) -> `S06` (`+2.94, +2.12`):** **East-Facing Re-Entrant Jog Wall** (`length 1.22 m = 4.0 ft`, carries the `0.62 × 1.68 m` transom-top hall window facing East!).
- **`S06` (`+2.94, +2.12`) -> `S07` (`+7.81, +2.07`):** **North Wall of East Front Wing** (`length 4.87 m = 16.0 ft`, carries `1×1F` & `1×2F` shuttered `1/1` windows).
- **`no_footprint_regression` Note:** With the 1F West shed (`X` to `-11.95 m`), East porch + steps (`X` to `+11.65 m`), SE porch (`Y` to `-7.71 m`), and a thin flush North driveway/walkway curb border (`z = 0.00..0.06 m` out to `FID 805` `V05..V08` if desired, or keeping structural bounds documented in `TODO_handoff.md` per `maclure_cooperative`), overall X/Y alignment matches `FID 805` without extruding fake walls over the driveway. **Keep all geometry `z >= 0.000 m`** (`sp_render.py` ground rule; surrounding LiDAR grade is flat within `±0.08 m` across East/North/South yards `[181.10–181.16 m]` and `+0.16 m` at the West lot `[181.34 m]`).

---

## 3. Roof, Massing & 2018 QL2 LiDAR Dimensional Constraints

All heights are **measured** from the 2018 USGS 3DEP QL2 LiDAR point cloud (`in2018_30001880_12.copc.laz`, `EPSG:2966` NAD83(HARN) Indiana West ftUS + `NAVD88` Geoid12B ftUS, single/last returns `<= 12.7 m` excluding overhanging W/NW tree canopy, `S13`) relative to `z = 0.000 m` (`181.183 m NAVD88`):

| Roof Plane / Sub-Volume | Plan Span (Local `m`) | Measured Pitch | Eave / Base `z` (`m`) | Ridge / Peak `z` (`m`) | LiDAR RANSAC `RMSE` & Notes (`S09, S13`) |
| --- | --- | :---: | ---: | ---: | --- |
| **East Front Gable (N & S Slopes)** | `X = +1.50..+8.22` (`+0.45 m` rake overhang), `Y = -5.55..+2.37` | **`15.5:12` (`52.3°`)** | **`+7.38 m`** | **`+12.22 m`** (at East apex) -> **`+12.50 m`** (center) | `RMSE = 0.054–0.059 m` (`68` inliers); steep Victorian front gable facing East (`+X`). |
| **North Cross-Wing Hip Roof** | `X = -8.35..+3.25`, `Y = -1.56..+3.72` (`+0.30 m` boxed eave) | **`12.6:12` (`46.4°`)** | **`+7.42 m`** | **`+12.50 m`** (`at X = -2.3, Y = -1.5 m`) | `RMSE = 0.066 m` (`27` inliers); **hipped** North slope (`NO North gable!`), diagonal NE & NW hip ridges (`S01`, `S09`). |
| **South Cross-Gable (E & W Slopes)** | `X = -2.33..+3.14`, `Y = -6.80..-1.56` (`+0.39 m` rake overhang) | **`15.0–15.5:12` (`51.8°`)** | **`+7.38 m`** | **`+11.85 m`** (N–S cross-ridge) | `RMSE = 0.057–0.058 m` (`35` inliers); vertical clapboard **South Gable End** at `Y = -6.41 m` (`S06A`, `S09`). |
| **West Rear Hip & SW Slope** | `X = -8.38..-2.00`, `Y = -6.00..+3.72` | **`15.5:12` (`52.3°`)** | **`+6.57 m`** (W) / **`+7.38 m`** (S) | **`+12.50 m`** (`at X = -3.5, Y = -1.5 m`) | `RMSE = 0.043–0.061 m` (`77` inliers); triangular West hip descends slightly lower (`+6.57 m`) on `X = -8.06 m`. |
| **L-Shaped East & SE Wraparound Porch** | `X = +2.65..+10.45`, `Y = -7.90..+1.65` | **`3.96:12` (`18.3°`)** | **`+3.20 m`** (fascia) | **`+4.05 m`** (wall ledger) | `RMSE = 0.039–0.048 m` (`61` inliers); hipped SE corner; **East `"CHAUNCEY"` gable pediment** (`Y = -4.35..-1.65 m`) peaks at **`+4.55 m`**. |
| **1F West Rear Shed Addition** | `X = -12.05..-8.06`, `Y = -2.75..+1.45` | **`4.27:12` (`19.6°` W)** | **`+2.60 m`** (West) | **`+3.96 m`** (at `X = -8.06 m`) | `RMSE = 0.018 m` (`20` inliers); small white `0.75 × 0.75 m` skylight/vent curb centered at `(-9.5, -0.5)` (`S09`). |
| **1F SW Rear Entry / Mudroom** | `X = -9.15..-6.56`, `Y = -5.80..-2.64` | **`2.31:12` (`10.9°` W)** | **`+3.78 m`** (West) | **`+4.20 m`** (at `X = -6.56 m`) | `RMSE = 0.022 m` (`16` inliers). |
| **Rooftop Plumbing Vent Pipe** | `(X = +0.50 m, Y = +0.80 m)` on North slope | Vertical cylinder | `+9.80 m` | **`+10.25 m`** (`Ø 0.14 m` dark pipe) | Replaces pre-2014 brick chimney removed in Summer 2014 (`S09` vs `S10`). |

---

## 4. Per-Face & Per-Floor Opening Schedules

**Clapboard Course Calibration (`S01`, `S02` Panel A 1:1 native pixel count):** White horizontal lap siding has **16 courses** across the `1.77 m` vertical band between 2F window heads (`z = +6.18 m`) and the East attic louver sill (`z = +7.95 m`), establishing **`0.110 m` (`4.33 in`) clapboard exposure** (`~9.1 courses/m`). All double-hung windows (`post-2004 replacement`, `wb_2004_news.htm`) have **clean white `1-over-1` sashes** (`0` vertical muntins!), `0.10 m` flat white wood exterior casings, and `0.045 m` projecting white wood sills.

### 4.1 East Principal Facade (`X = +7.77 m`, Facing S. Chauncey Ave., South -> North, `Y = -5.25..+2.07 m`)
Reproducible starting corner: **SE Front Corner (`S08`, `X = +7.73 m, Y = -5.25 m`)** moving **North (`+Y`)** to **NE Front Corner (`S07`, `X = +7.81 m, Y = +2.07 m`)**:

| Level | Bay ID | Center `Y` (`m`) | Opening Type, Sash & Trim Details | Sash / Casing `W × H` (`m`) | Sill / Head `z` (`m`) | Evidence & Notes |
| --- | --- | ---: | --- | :---: | :---: | --- |
| **1F** | *(South Wall Zone)* | `-5.25..-3.35` | **Solid horizontal clapboard wall** under porch (`0 openings` South of entry door) | — | — | **Verified** (`S03C`, `S01`) |
| **1F** | `E1-DOOR` | **`-2.65`** | **Main Entrance Door:** white painted wood/storm door w/ large upper rectangular glass lite (`0.58 × 0.95 m`) + solid lower panel, `0.11 m` white casing; **black horizontal wall mailbox** (`0.34 × 0.16 m`) mounted to right at `Y = -2.02 m, z = +1.85 m` | `0.94 × 2.12` | `+0.72 / +2.84` (above `+0.72 m` porch deck) | **Verified** (`S01`, `S02B–C`, `S03C`, `S08A2`) |
| **1F** | `E1-WIN` | **`+0.05`** | **Wide Victorian Cottage / Picture Window** (`under porch`, **no shutters**): large fixed clear lower sash (`~70%` height) + upper transom sash (`~30%` height), `0.10 m` white wood casing (black porch swing hangs in front of North side) | `1.45 × 1.68` | `+1.28 / +2.96` | **Verified** (`S03C` frontal + `S08B` close-up) |
| **2F** | `E2-S` | **`-3.15`** | **Double-hung `1-over-1` white sash** + **pair of matte black louvered shutters** (`0.36 × 1.72 m` each) | `1.12 × 1.68` | `+4.32 / +6.00` (casing to `+6.10`) | **Verified** (`S01`, `S02A`, `S03A–B`, `S10`) |
| **2F** | `E2-N` | **`-0.05`** | **Double-hung `1-over-1` white sash** + **pair of matte black louvered shutters** (`0.36 × 1.72 m` each; interior shown in `S05B`) | `1.12 × 1.68` | `+4.32 / +6.00` | **Verified** (`S01`, `S02A`, `S05B`, `S10`) |
| **3F / Attic** | `E3-LOUV` | **`-1.56`** | **Paired Rectangular White Attic Louver Vent:** two `0.46 × 1.16 m` horizontal-slat white louvers divided by a `0.09 m` white mullion, flanked by **pair of matte black shutters** (`0.34 × 1.24 m` each; both present `2004–2005` `S03A–B`, left missing `2008` `S01` — model symmetric pair) | `1.01 × 1.16` (outer w/ shutters `1.75 × 1.26`) | `+7.95 / +9.11` | **Verified** (`S01`, `S02A`, `S03A–B`, `S10`) |

### 4.2 North Elevation (`Facing North Driveway & Tommy Johnston Park`, East -> West, `X = +7.81..-8.02 m`)
Completely exposed in the 5-MP `2576×1932` photograph (`S01`, `S02C–D`) across **three distinct structural planes** moving from **NE Front Corner (`S07`)** West (`-X`):

1. **Plane N-A — North Wall of East Front Wing (`Y = +2.07 m`, `X = +7.81 -> +2.94 m`, length `4.87 m`, faces `+Y` North):**
   - **1F (`N1-1`, centered at `X = +5.45 m`):** Tall `1-over-1` white double-hung window (`0.88 × 1.72 m`, `sill z = +1.18 m, head z = +2.90 m`) + **pair of black louvered shutters** (`0.30 × 1.74 m`). White aluminum downspout runs vertically at `X = +7.65 m` from eave gutter (`z = +7.38 m`) to grade (`S01`, `S02C`).
   - **2F (`N2-1`, centered at `X = +5.45 m`):** Vertically aligned `1-over-1` white double-hung window (`0.88 × 1.68 m`, `sill z = +4.32 m, head z = +6.00 m`) + **pair of black louvered shutters** (`S01`).
2. **Plane N-B — East-Facing Re-Entrant Jog Wall (`X = +2.94 m`, `Y = +2.12 -> +3.34 m`, width `1.22 m`, faces `+X` EAST toward S. Chauncey Ave!):**
   - **1F (`NJOG-1`, centered at `Y = +2.73 m`):** **Tall narrow stair/hall window (`0.62 × 1.68 m`, `sill z = +1.18 m, head z = +2.86 m`, NO shutters)** with a distinct **upper hinged hopper/transom sash (`0.62 × 0.42 m`)** over a tall `1-over-1` lower sash (`S01`, `S02C–D`). **2F above is solid white clapboard** (`S01`).
3. **Plane N-C — North Cross-Wing Main Wall (`Y = +3.40 m`, `X = +2.95 -> -8.02 m`, length `10.97 m`, faces `+Y` North under horizontal boxed eave `z = +7.42 m`):**
   - **2F (`3 shuttered bays`, East -> West, `S01`, `S02D`, `S04`):**
     - `N2-2` at **`X = +1.15 m`**: `1-over-1` white sash (`0.88 × 1.68 m`, `z = +4.32..+6.00 m`) + **black louvered shutters**.
     - `N2-3` at **`X = -2.35 m`**: `1-over-1` white sash (`0.88 × 1.68 m`, `z = +4.32..+6.00 m`) + **black louvered shutters** (camera origin of `S04`!).
     - `N2-4` at **`X = -6.15 m`**: `1-over-1` white sash (`0.88 × 1.68 m`, `z = +4.32..+6.00 m`) + **black louvered shutters**.
   - **Mid-Stair / Mezzanine Signature Feature (`N-OVAL`, centered at `X = -4.25 m`, `z_center = +3.45 m`, between `N2-3` & `N2-4`):**
     - **Vertical Oval / Elliptical Victorian Window** (`width 0.62 m × height 0.86 m`, `z = +3.02..+3.88 m`, **no shutters**) framed in a **`0.09 m` wide molded white curved wood casing** with recessed dark glass (`S01`, `S02D`)!
   - **1F (`East -> West`, `S01`, `S02D`):**
     - *East half (`X = +2.95..-1.0 m`):* **Solid white clapboard wall** (`0 openings` below `N2-2`!).
     - `N1-2` at **`X = -2.35 m`** (aligned under `N2-3`): `1-over-1` white sash (`0.88 × 1.56 m`, `sill z = +1.34 m, head z = +2.90 m`) + **black louvered shutters**.
     - `N1-DOOR` at **`X = -5.15 m`**: **Secondary North Egress Door** (`white painted flush/panel door, 0.90 × 2.05 m, z = +0.38..+2.43 m`, small concrete step at grade). Above/west of door (`X = -5.95 m, z = +2.85 m`) is a **curved galvanized metal kitchen range exhaust hood** (`0.42 × 0.45 m`, `+0.26 m` projection, `S02D`).

### 4.3 South Elevation (`Facing SE Porch & 223 S. Chauncey Ave.`, East -> West, `X = +7.73..-6.59 m`)
Proven by `S02B`, `S05A` (interior looking South), `S06A` (`1956 Debris` close-up of South Cross-Gable + fire escape), `S07B` (`1968 Debris` SE oblique), `S08C` (`1997 Debris` SE balustrade), and `S09–S12` (2013/2023 orthophotos):
1. **Recessed SE Wraparound Porch Ell (`S08->S09` South wall at `Y = -5.22 m, X = +2.86..+7.73 m`, plus `S09->S10` East-facing `1.22 m` step at `X = +2.85 m, Y = -5.19..-6.41 m`):**
   - **1F (`under SE porch roof`, no shutters):** `SE1-1` (`1-over-1` white sash `0.90 × 1.68 m`, `z = +1.24..+2.92 m`) centered at `X = +5.30 m` on `Y = -5.22 m` (`S07B`, `S05A`); and `SE1-STEP` (`1-over-1` narrow sash `0.72 × 1.68 m`, `z = +1.24..+2.92 m`) on the East-facing `1.22 m` step wall (`X = +2.85 m, Y = -5.80 m`, directly visible between columns in `S02B`!).
   - **2F (`above SE porch roof` on `Y = -5.22 m`):** `SE2-1` (`1-over-1` white sash `0.90 × 1.68 m` + black shutters, `z = +4.32..+6.00 m`, estimated symmetric with `N2-1` at `X = +5.30 m`).
2. **South Cross-Gable End (`S10->S11`, `Y = -6.39 m`, `X = +2.84 -> -2.03 m`, width `4.87 m`, `15.5:12` gable to `z = +11.85 m` — Verified in `S06A`, `S05A`, `S09`, `S10`):**
   - **1F (`2 symmetric bays`):** `SG1-E` (`X = +1.45 m`) and `SG1-W` (`X = -0.65 m`), `1-over-1` white sashes (`0.92 × 1.68 m`, `z = +1.22..+2.90 m`; confirmed from inside 1F chapter room in `S05A`!).
   - **2F (`2 symmetric bays`):** `SG2-E` (`X = +1.45 m`) and `SG2-W` (`X = -0.65 m`), `1-over-1` white sashes (`0.92 × 1.68 m`, `z = +4.32..+6.00 m`, `S06A`).
   - **3F / Attic (`estimate E`):** Centered single white louver vent (`0.60 × 0.90 m`, `z = +7.95..+8.85 m`) matching East gable style.
   - **Attached 2nd-Floor Steel Fire Escape (`Verified in S06A + 2013/2023 Orthophotos S09, S10, S12`):** Open black-painted steel bar-grating balcony (`X = -1.95..+0.15 m`, `Y = -6.39..-6.98 m`, deck `z = +4.25 m`, `0.92 m` iron X-braced guardrail) outside `SG2-W`, with a `0.65 m` wide steel stair descending diagonally West/East to `z = +1.10 m` (`cantilevered/drop flight` above `SG1-W`/`SG1-E` as in `S06A`).
3. **South Wall of West Rear Wing (`S00->S01`, `Y = -5.72 m`, `X = -2.02 -> -6.59 m`, length `4.57 m`):**
   - **Constrained Estimate (`E`):** One vertical stack (`SW1-1` at `z = +1.28..+2.88 m`, `SW2-1` at `z = +4.32..+5.92 m`, centered at `X = -4.30 m`), `0.88 × 1.60 m` `1-over-1` white sashes.

### 4.4 West Rear Elevation (`X = -8.06 m` 2F Wall + Two 1-Story Rear Additions `X = -11.95..-6.56 m`)
Wall planes and roof slopes are **measured** in 2018 QL2 LiDAR (`S13`) and 2023 3-inch orthophoto (`S09`, `S12`); ground-level fenestration facing the private rear parking lot is **constrained estimate (`E`, Gap `G1`)**:
- **2F West Wall (`X = -8.06 m`, `Y = -5.70..+3.46 m`, below `+6.57 m` West hip eave):** Two `1-over-1` white double-hung windows (`0.88 × 1.45 m`, `z = +4.32..+5.77 m`, lowered head to clear `+6.57 m` eave) at `Y = +1.20 m` and `Y = -3.20 m`.
- **1F West Shed Addition (`X = -11.95..-8.06 m`, `Y = -2.64..+1.35 m`, `4.27:12` roof `z = +2.60..+3.96 m`):** White horizontal clapboard walls, small `0.75 × 0.75 × 0.18 m` white skylight/curb on roof at `(-9.5, -0.5)` (`S09`), 1 rear `1-over-1` utility window (`0.80 × 1.15 m`, `z = +1.15..+2.30 m`) on West face (`X = -11.95 m, Y = -0.6 m`).
- **1F SW Rear Entry / Mudroom (`X = -9.03..-6.56 m`, `Y = -5.70..-2.64 m`, `2.31:12` roof `z = +3.78..+4.20 m`):** Rear parking-lot egress door (`0.92 × 2.05 m`, white painted panel/half-glass door + 2 concrete steps) on West face (`X = -9.03 m, Y = -4.15 m`) facing the West parking lot (`S09`, `S12`).

---

## 5. Defining Architectural Profiles & Depths (Model as Real 3D Geometry)

1. **L-Shaped Victorian Wraparound Porch (`S01–S03`, `S06–S08`):**
   - **Rusticated Rock-Faced Concrete-Block Piers & Pierced Checkerboard Balustrade:** Base course of grey rock-faced concrete block (`0.20 m` tall × `0.30 m` thick) from `z = 0.00..+0.52 m`; **2 courses of alternating solid/open checkerboard rock-faced blocks** (`0.20 × 0.40 m` units with `0.18 × 0.18 m` square through-openings!) from `z = +0.52..+1.18 m`; topped by a **continuous smooth light-grey precast concrete coping slab** (`0.36 m` wide × `0.14 m` thick, `z = +1.18..+1.32 m`, `S08C`). Six full-height **`0.48 × 0.48 m` rusticated rock-faced block piers** (`z = 0.00..+1.38 m` with precast pier caps) sit at: `(10.14, -7.65)` SE corner, `(10.18, -4.25)` South of steps, `(10.20, -1.75)` North of steps, `(10.24, +1.40)` NE corner, `(6.40, -7.67)` SE mid-span, and `(2.86, -7.63)` SW porch end.
   - **Square Tapered White Wood Columns & `"2 1 5"` Numerals:** Rising from each pier cap (`z = +1.38 m`) to the frieze bottom rail (`z = +2.92 m`): `0.26 × 0.26 m` molded base plinth tapering gently to `0.21 × 0.21 m` capital (`S02B`, `S08C`). Mount vertical black serif numerals **`"2"`, `"1"`, `"5"`** (`0.11 m` tall each) on the East face of Column 3 (`Y = -1.75 m, z = +2.15..+2.65 m`, `S02C`).
   - **Open Victorian Vertical-Spindle Frieze (`z = +2.92..+3.30 m`):** Continuous `0.06 m` bottom & top white wood rails (`0.38 m` overall depth below soffit) infilled with `0.03 × 0.03 m` square white vertical spindles spaced `0.10 m` o.c. (`open daylight/sky visible through gaps!`, `S02B`, `S03C`, `S08B–C`).
   - **`"CHAUNCEY"` Porch Pediment (`Y = -4.35..-1.65 m, X = +10.22 m`):** `2.70 m` wide triangular gable (`z = +3.30..+4.55 m`) with `0.16 m` molded white raking fascia overhanging `+0.18 m` East of a flush white clapboard tympanum reading **`"CHAUNCEY"`** in `0.16 m` black serif capitals (`S02B`, `S03C`).
   - **Front Concrete Steps & White Wood Handrails (`X = +10.20..+11.65 m, Y = -3.95..-2.05 m`):** **5 cast-concrete risers** (`width 1.90 m`, tread `0.30 m`, riser `0.144 m` from `z = 0.00 m` sidewalk apron to `+0.72 m` porch deck), flanked by **white painted `2×4` wood handrails** (`top rail sloped to z = +0.85 m above nosings, vertical end posts + 1 diagonal knee brace per side`, `S02B`, `S03C`).
2. **Boxed Cornices, Gable Rakes, Oval Window & Lawn Sign:**
   - **Raking & Eave Trim:** `0.22 m` white painted wood fascia + `0.40 m` soffit overhang on all `15.5:12` gables, with **short `0.38 m` boxed eave returns** at the base of the East & South gables (`S01`, `S02A`) and a continuous `0.14 m` white aluminum K-style/box gutter + `0.08 m` white downspouts (`S02C–D`).
   - **Oval Stairwell Window (`N-OVAL`, `S02D`):** True 3D elliptical white casing (`0.62 × 0.86 m` outer, `0.09 m` wide, `+0.045 m` proud of clapboard) with `0.09 m` deep recessed dark glazing.
   - **Front Lawn Monument Sign (`S01`, `S02B–C`, `S10`):** Positioned in East front lawn at **`(X = +11.65 m, Y = +0.15 m)`**: two thick `0.18 × 0.18 m` chamfered reddish-brown wood posts (`z = 0.00..+0.98 m`, spaced `1.28 m` o.c.) framing a `1.10 × 0.68 × 0.08 m` reddish-brown signboard (`z = +0.22..+0.90 m`) with raised/painted white capitals **`"CHAUNCEY / COOPERATIVE / EST. 1937"`** inside a low `1.80 × 0.90 × 0.08 m` brick-edged mulch bed.

---

## 6. Multi-View Material & Color Comparison Map

Photographic color estimates sampled across bright sky-lit daylight (`S01`/`S02`), diffuse overcast (`S03B`), under-porch warm shade (`S02B–C`), and nadir orthophotos (`S09` vs `S10`), converted to linear RGB for Cycles Principled BSDF authoring:

| Material / Surface | Sky-Lit / Overcast (`S01` / `S03B`) | Warm Shade / Ortho (`S02C` / `S09`) | Recommended Procedural Base Color (Linear RGB) | Roughness / Scale & Authoring Notes |
| --- | :---: | :---: | :---: | --- |
| **Painted Crisp White Horizontal Clapboard & Trim** | `#eef5fe` (bright sky) / `#ebedf0` (`S03B`) | `#9b8e8a` (warm porch bounce) | **`(0.79, 0.79, 0.77)`** clapboard; **`(0.84, 0.84, 0.82)`** glossier trim | `Roughness ~0.48` (clapboard), `~0.36` (trim); **`0.110 m` (`9.1/m`) horizontal lap-siding bevel/bump** (`NOT ivory/beige — real house is crisp bright white!`). |
| **Post-2014 Medium-Grey Architectural Shingles** | — (`S01` is pre-'14 `#3c414d`) | `#898a8b` (`S09` lit South slope) / `#5c5e61` (N slope) | **`(0.19, 0.195, 0.202)`** w/ ±14% architectural tab mottling | `Roughness ~0.88`; distinctly lighter medium-charcoal grey than pre-2014 roof (`S09` vs `S10`). |
| **Matte Black Louvered Shutters & Fire Escape** | `#31395a` (sky reflection) / `#20232a` (`S03B`) | `#181a1e` | **`(0.025, 0.027, 0.032)`** | `Roughness ~0.58` (shutters w/ `0.035 m` louver slats); `Metallic ~0.4, Roughness ~0.55` on South steel fire escape. |
| **Rusticated Grey Concrete Block Piers & Foundation** | `#505a73` (cool sky shade) | `#686c72` (`S03C` overcast) | **`(0.16, 0.17, 0.185)`** block; **`(0.38, 0.38, 0.36)`** precast coping/steps | `Roughness ~0.86`; rock-faced split-stone bump on `0.40 × 0.20 m` courses; smooth concrete on coping & 5 front steps. |
| **Reddish-Brown Wood Lawn Monument Sign** | `#6a2f39` – `#7a332d` | `#5c2622` | **`(0.145, 0.032, 0.028)`** barn-red/mahogany | `Roughness ~0.55`; crisp white `(0.84, 0.84, 0.82)` `"CHAUNCEY / COOPERATIVE / EST. 1937"` text. |
| **Window Glazing & Interior Curtains/Blinds** | Dark sky reflection + pale curtains (`S02A`, `S05B`) | Warm interior depth (`S03C`) | Glass **`(0.05, 0.07, 0.085)`**, `Roughness ~0.06`, reflective + semi-transmissive | Back windows with recessed pale curtain/blind planes + dark-lit interior rooms so **zero voids or slabs** cut across glass. |

---

## 7. Interior Evidence Inventory & `exterior_only` Glazing Constraints

Per `AGENT_BRIEF.md` §1.6 (`mode: exterior_only`), interior modeling is **out of scope**, except preserving existing interior objects and preventing glazing defects:
- **Existing First-Pass Interior (`build_chauncey_cooperative_fid805.py` lines 305–328):** `partial` / `placeholder` schematic geometry (`2` floor plates at `z = 1.04..1.20 m` and `4.12..4.28 m`, `6` partitions, schematic kitchen counter, dining table + `6` chairs, sofa, coffee table, and `8` beds). **Carry over** these interior objects under `AssetRoot`, **clipping their XY extent to the true `134.25 m²` 2.5-story clapboard shell** (so nothing pokes outside the recessed walls!) and adjusting slab heights to **`1F z = +0.62..+0.72 m`** and **`2F z = +3.95..+4.10 m`** (with a stairwell cutout around `X = -4.8..-3.6 m, Y = +2.0..+3.4 m` so the 2F slab **never cuts across the `N-OVAL` window at `z = +3.02..+3.88 m`**!).
- **Available Public Interior Evidence (Recorded for Future Interior Pass):** Six high-resolution (`16 MP` / `5 MP`) 2014 interior photos cached in `refs/ics_images_*.jpg` document: (1) Commercial-style oak-cabinet kitchen w/ stainless range hood & island (`BrendanFag.jpg`), (2) 1F blue-paneled chapter/dining study room w/ South windows (`HouseJobs3.jpg`, `Rush.jpg`), (3) 1F red-walled living room w/ woodwainscot & leather sofas (`LivingRoom.jpg`), and (4) 2F `"Front Room Upper"` (`FRUP.jpg`) w/ custom wood loft beds & ceiling fan. (`chauncey.jpg` & `Chauncey_007.jpg` were taken at an off-site formal banquet venue, not inside 215 S. Chauncey). No public floor plan is posted online.

---

## 8. Evidence-Led Construction Brief (Builder Priorities)

1. **Gate Compliance & 180° Orientation Fix (`CRITICAL`):** Export `Asset_massing_chauncey_cooperative_fid805` with **`AssetRoot` at `(0, 0, 0)`**, `0` linked libraries, `0` external images, all `z >= 0.000 m`, and `placement_origin_xy_m = [476.038305, -651.340747]` locked. **Flip the house 180°** so the steep front gable, wraparound porch, steps, and lawn sign face **EAST (`+X`) onto S. Chauncey Ave**.
2. **True 4-Volume Plan & 4-Way Cross-Roof (`§2.2` & `§3`):** Build the 12-vertex 2.5-story white clapboard shell (`X = [-8.06, +7.77] m, Y = [-6.41, +3.42] m`) topped by the **`15.5:12` East Front Gable** (`+12.22 m`), **`12.6:12` North Cross-Hip** (`+7.42 m` horizontal eave -> `+12.50 m` central peak), **`15.5:12` South Cross-Gable** (`+11.85 m`), and **`15.5:12` West Rear Hip** (`+6.57 m` West eave), finished in **post-2014 medium-grey architectural shingles with NO brick chimney** (only the `Ø 0.14 m` dark vent pipe at `X = +0.5, Y = +0.8 m`). Add the **L-shaped 1F East/SE Wraparound Porch** and **two 1F West/SW Rear Additions**.
3. **Signature Victorian Details (`§4` & `§5`):** Model the **rusticated rock-faced concrete-block piers + 2-course pierced checkerboard balustrade + precast coping**, **square tapered white columns (`"2 1 5"` on Column 3)**, **open vertical-spindle frieze**, **`"CHAUNCEY"` porch gable pediment**, **5 concrete front steps + white wood handrails**, **reddish-brown `"CHAUNCEY COOPERATIVE EST. 1937"` monument sign**, **paired East attic louver + black shutters**, **`1.22 m` East-facing jog transom-top window**, **North molded white oval stairwell window**, and **South 2F steel fire-escape balcony & stair**.

---

## 9. Explicit Gap & Blocked-Source Register

| ID | Affected Face / Feature | Why Current Evidence Is Incomplete | Sources / Approaches Tried | What Would Resolve It & Model Impact |
| --- | --- | --- | --- | --- |
| **G1** | **West Rear Elevation (`X = -8.06..-11.95 m`) & SW Bay Ground-Level Openings** | 2018 QL2 LiDAR (`S13`), Tippecanoe `Layer 37` (`FID 158447, 158448`), and 2023 3-inch orthophoto (`S09`, `S12`) measure exact wall planes, roof slopes (`4.27:12` & `2.31:12`), and the `0.75 m` skylight curb, but no public street-level photo looks East from the private rear parking lot. | Queried `web.ics.purdue.edu/~chauncey/` (live + Wayback `2003–2020`), `purduecooperatives.org` Wayback (`2005–2014`), Purdue e-Archives *Debris* (`1923–2008`, 30+ scans), Wikimedia Commons (`600 m` geosearch), Indiana SHAARD, and Tippecanoe County WFS Layer 49 (`CyclicalPhotos` `RIMG0224–0227.JPG` & `RIMG0104–0106.JPG` return HTTP `403` on `beacon.schneidercorp.com` — respected per hard rules). | Ground photo from the West parking lot looking East. Impact: Low — rear utility faces are hidden from S. Chauncey Ave & Tommy Johnston Park and tightly constrained by measured `+2.60 m` / `+3.78 m` / `+6.57 m` eaves; labeled as `Estimate (E)`. |
| **G2** | **Post-2014 East Attic Left Shutter Restoration & Post-2014 Street View Unavailability** | `S03A–B` (`2004–2005`) show both black shutters on the East attic louver; `S01` (`2008-09-22`) shows the left attic shutter missing; first-pass `evidence.md` noted March 2026 Google Street View shows the same white clapboard / dark-shuttered exterior, and unofficial GSV endpoints are prohibited (`AGENT_BRIEF.md` §6). | Checked all post-2008 `web.ics.purdue.edu/~chauncey/` (`2013–2014`) photos, 2013/2018/2023 3-inch orthophotos (`S09`, `S10` shows symmetric dark framing in 2013), and Purdue FSCL pages. | Permitted post-2020 East sidewalk photo. Impact: Minimal — model the complete symmetric pair of attic shutters (`per 2004–2005 S03 & 2013 S10`). |
