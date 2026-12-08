# Twin Pines Cooperative — Second-Pass Exterior Research Dossier (Rank 60)

**Building ID:** `massing_twin_pines_cooperative_8f606f9` · **Purdue GIS:** `BLDG_ABBR = SOTP`, `FID = 766` (2026-10-30) / `652` (2026-12-08 live), `GlobalID = {61638F5B-31F9-4A81-973E-5BF99284CD71}`  
**Address:** 322 Waldron Street, West Lafayette, IN 47906 (SE corner of W. 4th Street & N. Waldron Street)  
**Mode:** `exterior_only` (AGENT_BRIEF.md section 1.6 & session addendum C) · **Updated:** 2026-12-08  
**Status:** Construction-ready exterior brief for West, South, North, and Roof (resolving a 90° orientation error in the first-pass asset); **explicit ground-photo gap on East rear wall (`V05->V04`)**, where roof, wall bounds, eave height, and parking-lot walkway are measured from 3-inch orthophotos and 3DEP LiDAR.

Companion files: [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/.../reference_index.json`](../../../../audit/massing_twin_pines_cooperative_8f606f9/second_pass/reference_index.json).

---

## 1. Identity, Reference Date, Boundaries & Architectural History

- **Verified Identity & Street Context:** Twin Pines Cooperative (`SOTP`) occupies **322 Waldron Street**, immediately south of **W. 4th Street** (note: OSM Way `5333766` confirms the east–west cross street at `Y ≈ +92 m` is **W. 4th Street**, while 3rd Street lies one block south at `Y ≈ -15 m`) and east of **N. Waldron Street** (`X ≈ -356 m`). Immediate neighbors (`Purdue GIS live query, 2026-12-08`):
  - **North across W. 4th St:** Chi Omega (`402 Waldron St`, `SOCO`, center `[-327.3, 129.3]`, seen in `S08, S12`).
  - **East across cooperative parking lot (`X = -315..-310 m`):** Richard & Patricia Lawson Computer Science Building (`305 N. University St`, `LWSN`, west wall at `X ≈ -296 m`, seen in `S01, S02, S08, S09`).
  - **South:** `318 Waldron St` (`318W`, brown hipped-roof house at `[-331.7, 46.2]`, seen in `S01, S02`).
  - **West across N. Waldron St:** Kappa Kappa Gamma (`325 Waldron St`, `SOKKG`, center `[-392.6, 63.2]`).
- **Provenance & Construction Phases (`S13, S14`):**
  - Purdue Extension publication `AESMimeoHE` ptr `5868` p. 8 (`S14`) and the *1955 Purdue Debris* p. 448 (`S13`) establish that the Home Demonstration Clubs of Indiana raised `$30,000` between 1948 and 1953 (supplemented by a Purdue Research Foundation loan) to acquire and **completely remodel an existing early-20th-century (c. 1905–1920) two-story American Foursquare / Colonial Revival house at 322 Waldron Street**, which opened as Twin Pines Cooperative in **Fall 1954** for 24–27 women and a housemother.
  - Historical name disambiguation: an earlier 1938 women's cooperative called "Twin Pines" at 103 Russell Street was renamed **Shoemaker Cooperative** in 1940 (`prior dossier`); it has no physical connection to 322 Waldron Street.
  - Addition history: Indiana State Board of Accounts Reel 894 Item 162 (`TP-PLAN`) lists an undated "Twin Pines Co-Operative House ... Addition" drawing. Multi-year Indiana GIO orthophotos (`2005, 2013, 2018, 2023`, `S01–S02`) prove that the **eastern/northeastern two-story hipped extension (`X = -326.8..-317.2 m`)** was completed well before 2005 and has remained structurally unchanged from 2005 through April 2026.
- **Target Exterior Reference Condition (2024–2026):** Between November 2011 (`S08, S09`: white clapboard siding with black shutters) and 2023–2026 (`S05–S07, S10–S12`), the house was repainted in **light warm gray-sage clapboard siding** with **medium-dark olive-sage shutters and front door** and **warm off-white trim/columns**, without altering windows, columns, porch railings, bay window, roof, or the South wooden ADA ramp. Model the **2024–2026 current exterior condition**.
- **Ownership & Site Object Boundary:** Permanently attached architecture includes the West covered porch + concrete steps, the South 2-story canted bay, and the attached South wooden ADA ramp (`S01, S02, S08`). Exclude movable/landscape items (the freestanding yard sign at `[-345.2, 71.5]`, the movable white `"Twin Pines"` lawn bench on the North lawn, the painted glacial boulder, parked cars, and pine trees) so review renders remain unobstructed (`AGENT_BRIEF.md` section 5).

---

## 2. Coordinate Frame, Footprint Reconciliation & Georeferencing

- **Campus World Coordinate Frame:** Unlike relocated local-origin assets, `massing_twin_pines_cooperative_8f606f9` has `"placement_origin_xy_m": null` in `buildings.json` and `"placement_transform": "identity; object coordinates retained in campus world space"` in `modular/manifest.json`. All coordinates below are in **campus world metres (`+X` east, `+Y` north, `+Z` up above local ground `Z = 0.00 m` = `190.10 m NAVD88`)** using the project conversion `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`.
- **Resolving `Purdue GIS FID 766` vs. `OSM Way 301934836` (`S01–S04, S16`):**
  - Prior research noted an `IoU = 0.738` discrepancy between `Purdue GIS FID 766` (`25.08 × 11.70 m`, `243.6 m²`, 14 vertices) and `OSM Way 301934836` (`24.61 × 13.51 m`, `291.0 m²`, 6 vertices).
  - Overlaying both polygons on native 3-inch leaf-off orthophotos (`S02b, S03`) and 2018 3DEP LiDAR (`S04`) **resolves this conflict completely**:
    1. **`Purdue GIS FID 766` (`S16`) accurately traces the real structural walls and West front porch to `±0.15–0.25 m`!**
    2. **`OSM Way 301934836`** crudely generalized the West porch (`X = -342.23`) + West wall (`X = -340.10`) into `X = -341.33`, and swept the **`1.55 m` wide South wooden ADA ramp + south concrete walk (`Y = 66.2..68.0 m`)** into the southern building edge (`Y = 65.46 m`).
    3. Meanwhile, the first-pass builder (`build_massing_twin_pines_cooperative_8f606f9.py`) mistakenly placed a `2.15 m` porch + steps on the **South** side of the OSM box (`protruding down to Y = 61.83 m`!). Building the structural walls to `FID 766` (`Y = 67.41..79.12 m`) **plus** the attached South wooden ADA ramp (`Y = 66.35..68.00 m`) and `0.50 m` roof eaves (`X = -342.45..-316.65, Y = 66.35..79.62 m`) matches the real building AND sits cleanly inside the verified manifest/OSM campus footprint without the erroneous `Y = 61.83 m` protrusion.

### Exact Projected Vertices of Purdue GIS `FID 766` (`S16`, Campus XY Metres)

| Vertex / Edge | Start `(X, Y)` m | End `(X, Y)` m | Length (m) | Architectural Meaning (Verified in `S01–S08`) |
| :--- | :---: | :---: | :---: | :--- |
| `V00 -> V01` | `(-340.134, 76.528)` | `(-340.137, 76.927)` | `0.40` | West main wall stub north of West porch (`NW house corner = V01`) |
| `V01 -> V02` | `(-340.137, 76.927)` | `(-326.821, 77.012)` | `13.32` | **North Recessed Main Wall** (faces W. 4th St lawn & `"Twin Pines"` bench) |
| `V02 -> V03` | `(-326.821, 77.012)` | `(-326.832, 79.057)` | `2.05` | **Northeast Wing West Step-Back Wall** (faces West; downspout at inner corner `V02`) |
| `V03 -> V04` | `(-326.832, 79.057)` | `(-317.220, 79.115)` | `9.61` | **Northeast Wing North Wall** (faces W. 4th St behind eastern pine tree) |
| `V04 -> V05` | `(-317.220, 79.115)` | `(-317.150, 68.109)` | `11.01` | **East Rear Elevation** (faces 8-stall cooperative parking lot & concrete walk) |
| `V05 -> V06` | `(-317.150, 68.109)` | `(-331.102, 68.022)` | `13.95` | **South Long Rear Wall** (sunlit in `S01`; concrete walk along base) |
| `V06 -> V09` | `(-331.102, 68.022)` | `(-335.200, 68.069)` | `4.10` span | **South 2-Story 3-Sided Canted Bay** (`GIS` squares corners at `Y = 67.42`; real side facets are canted `~40°`: `(-335.20, 68.05) -> (-334.45, 67.42) -> (-331.85, 67.42) -> (-331.10, 68.03)`, projection `0.62 m`) |
| `V09 -> V10` | `(-335.200, 68.069)` | `(-340.062, 68.039)` | `4.86` | **South Facade West Segment** (`SW house corner = V10`; behind wooden ADA ramp) |
| `V10 -> V11` | `(-340.062, 68.039)` | `(-340.067, 68.706)` | `0.67` | West main wall stub south of West porch (behind ADA ramp top landing) |
| `V11 -> V12` | `(-340.067, 68.706)` | `(-342.184, 68.692)` | `2.12` | **West Front Porch South End** (abuts wooden ADA ramp landing at `Z = 0.64 m`) |
| `V12 -> V13` | `(-342.184, 68.692)` | `(-342.233, 76.513)` | `7.82` | **West Front Porch Street Edge** (faces N. Waldron St; `3` front columns + steps) |
| `V13 -> V00` | `(-342.233, 76.513)` | `(-340.134, 76.528)` | `2.10` | **West Front Porch North Return** (horizontal fretwork railing) |

*(Note: GIS edges have a uniform `+0.35°` counterclockwise azimuth relative to the campus XY axes.)*

---

## 3. 3DEP LiDAR & Orthophoto Dimensional Constraints (Roof, Levels & Grade)

- **LiDAR Dataset & Datum (`S04`):** Indiana Statewide 2018 USGS 3DEP QL2 LiDAR (`in2018_29951885_12.copc.laz`, captured `2018-04-20`, `EPSG:2968` NAD83(HARN) Indiana West `ftUS` + `NAVD88 ftUS`, `12,174` returns cropped to block).
- **Surrounding Ground Flatness (`Class 2`, `n = 1,327`):** Immediate perimeter median grade is **`190.10 m NAVD88` (`623.68 ftUS`)**, remarkably flat across all four sides:
  - West lawn / porch base: `190.05 m` (`-0.05 m`) · North lawn: `190.10 m` (`0.00 m`) · South drive/strip: `190.11 m` (`+0.01 m`) · East parking lot: `190.13 m` (`+0.035 m`).
  - **Modeling constraint (`sp_render.py`):** Keep `min_z = 0.00 m` across all objects in `Asset_massing_twin_pines_cooperative_8f606f9` so `SP_Ground` sits flush at grade without creating a sunken plinth.
- **GIS Attribute Conflict Resolved:** Purdue GIS lists `NUM_LEVELS = 1, CountOfFLO = 1, R = 0, Extrution = 12` (`undocumented placeholder attributes applied to all private Greek/Co-op houses in layer 0 — note Chi Omega FID 683 also has NUM_LEVELS=1, R=0!`). Real photographs (`S05–S11`) and 3DEP LiDAR (`S04`) prove **2 full stories + steep hipped attic (`ridge Z = 10.19 m`)** over a partially raised basement.

### Measured 3D Roof Topology & Least-Squares Plane Fits (`S01, S02, S04`)

All roof eaves share a uniform boxed-soffit overhang of **`0.48–0.50 m`** beyond the structural walls, with outer eave fascia/gutter bottom at **`Z = 5.85–5.95 m`** (`wall top plate Z ≈ 6.30 m`).

| Roof Facet / Feature | Fitted Pitch & Rise | Measured Campus Coordinates & Elevation `Z` (m above `190.10 m` datum) | Basis & Precision |
| :--- | :---: | :--- | :--- |
| **Main South Slope** | **`40.56°`** (`10.27:12`) | Eave `Y = 67.54, Z = 5.94 m` rising north to Main Ridge `Y = 72.48, Z = 10.19 m` (`X = -340.6..-316.65`) | LiDAR `n = 156` single returns, `RMSE = 0.064 m` (`S04`) |
| **Main North Slope** | **`41.03°`** (`10.44:12`) | Eave `Y = 77.47, Z = 5.85 m` rising south to Main Ridge `Y = 72.48, Z = 10.19 m` (`X = -340.6..-326.8`) | LiDAR `n = 144` single returns, `RMSE = 0.079 m` (`S04`) |
| **Main E–W Ridge** | Horizontal + ridge vent | **`(-335.65, 72.48, 10.20)` to `(-321.85, 72.50, 10.17)`** (`length = 13.80 m`) | Plane intersection + `S02` 3-inch ortho |
| **West Hip (South Half)** | **`38.95°`** (`9.70:12`) | Eave `X = -340.60, Z = 5.90 m` rising east to `(-335.65, 72.48, 10.20)` | LiDAR `n = 52`, `RMSE = 0.075 m` (`S04`) |
| **West Front Cross-Gable** | `~42°` N/S slopes | Centered at **`Y = 74.95 m`** (`span Y = 72.95..76.95 m`, `4.00 m` wide); gable wall at `X = -340.13` (`rake overhang X = -340.55`), **ridge `Z = 9.52 m`** running east from `X = -340.55` to intersect main roof at `X ≈ -336.4, Y = 74.95` | LiDAR `n = 88` (`max 9.52 m`) + `S02, S08` |
| **South Bay Cross-Gable** | `~40°` E/W slopes | Centered at **`X = -333.15 m`** (`span X = -335.35..-330.95 m`); front rake at `Y = 67.10`, **ridge `Z = 7.99 m`** running north to intersect Main South Slope at `Y = 69.85` | LiDAR `n = 30` (`max 7.99 m`) + `S01, S02, S08` |
| **N–S Transverse Ridge (East)** | Horizontal | **`(-321.85, 72.50, 10.17)` north to `(-321.85, 74.55, 10.07)`** (`length = 2.05 m`, matching the `2.05 m` northward widening of the NE Wing!) | `S02` 3-inch ortho + LiDAR (`Z = 10.07 m` at `-322, 73..74`) |
| **East Hip (Full Width)** | **`40.22°`** (`10.15:12`) | Single continuous trapezoidal hip from `Y = 67.55` to `Y = 79.60` at east eave `X = -316.65, Z = 5.90 m` rising west to the `2.05 m` N–S Transverse Ridge at `X = -321.85` (`45°` SE & NE hip lines) | LiDAR `n = 108`, `RMSE = 0.069 m` + `S02` |
| **NE Wing North & West Slopes** | **`41.9°`** N / `~36°` W | North slope from eave `Y = 79.60, Z = 5.85 m` (`X = -327.3..-316.65`) south to `(-321.85, 74.55, 10.07)`; West hip along `2.05 m` step (`X = -327.3, Y = 77.45..79.60`) meeting Main North Slope along **45° valley from `(-327.3, 77.45, 5.85)` to `(-321.85, 72.50, 10.17)`** | LiDAR `n = 68` (`RMSE 0.082 m`) + `S02` |
| **East Hip Dormer & Ridge Curb** | Small gable + flat box | (1) Rectangular exhaust curb `~0.6 × 1.1 m` just east of N–S ridge at **`(X = -321.0, Y = 73.6, Z = 9.82 m)`**; (2) Small triangular east-facing attic vent dormer (`~1.1 m` W) at **`(X = -319.4, Y = 73.8, Z ≈ 8.5 m)`** | `S01, S02` + LiDAR `n = 45` (`S04`) |
| **Central Red-Brick Chimney** | Vertical shaft | Centered at **`(X = -329.6, Y = 71.95)`** (just south of Main Ridge), **`0.85 m (E–W) × 0.65 m (N–S)`**, top cap **`Z = 10.55 m`** + 2 dark clay flue pots | `S01, S02` + LiDAR (`Z = 10.55 m`) |
| **West Front Porch Roof** | **`11.29°`** (`2.39:12`) | Low-pitch shed/shallow-hipped roof over `X = -342.45..-340.10, Y = 68.45..76.75`: outer west fascia **`Z = 3.35–3.50 m`** rising east to **`Z = 3.80 m`** flashing against West wall | LiDAR `n = 21`, `RMSE = 0.051 m` + `S05, S08` |

### Vertical Story, Floor-Slab & Window Sill/Head Schedule (Estimated from LiDAR + Porch/Course Photogrammetry)

- **Grade (`SP_Ground`):** `Z = 0.00 m`
- **Rusticated Block Foundation Top / First-Floor Slab (`L1`) & Porch Deck:** **`Z = 0.64 m`** (`4` concrete step risers `@ 0.16 m` in `S08`; `14` clapboard courses `@ 0.189 m = 2.65 m` from `Z = 0.64 m` deck to `Z = 3.29 m` porch ceiling soffit in `S05, S07`)
- **Floor 1 Standard Windows:** Sill **`Z = 1.32 m`** · Head **`Z = 2.84 m`** (`height = 1.52 m`, matching Front Door casing head at `Z = 2.84 m` + `0.26 m` `"322"` entablature board to `Z = 3.10 m` in `S05–S08`)
- **Floor 1 High Utility / South-West Window (`X = -337.6 m`):** Sill **`Z = 2.15 m`** · Head **`Z = 2.80 m`** (`height = 0.65 m`, `S08`)
- **North Stair Half-Landing Window (`X = -335.6 m`):** Sill **`Z = 2.10 m`** · Head **`Z = 2.82 m`** (`straddles interior stair run; see Section 7 slab-cutout constraint`, `S10, S15`)
- **Second-Floor Slab (`L2`):** **`Z = 3.55 m`** (concealed behind `Z = 3.35..3.80 m` West porch roof)
- **Floor 2 Standard Windows:** Sill **`Z = 4.02 m`** (`0.22 m` above `3.80 m` porch roof flashing in `S05, S08`) · Head **`Z = 5.52 m`** (`height = 1.50 m`, `0.38 m` below `Z = 5.90 m` eave soffit)
- **Attic Floor Slab (`L3`):** **`Z = 6.25 m`** · **West Attic Cross-Gable Window (`Y = 74.95 m`):** Sill **`Z = 6.95 m`** · Head **`Z = 8.00 m`** (`0.82 × 1.05 m` in `S08`)


---

## 4. Per-Face & Per-Floor Opening Schedules

All coordinates are in **campus world metres (`X` east, `Y` north, `Z` up)**. Window dimensions specify **clear masonry/rough opening (`W × H`)** framed by `0.10 m` flat warm-white exterior wood casing (`+0.025 m` proud of siding) and `0.04 m` projecting lug sill. Where shutters are listed, mount **one pair of `0.34 m` wide × `H` raised-panel shutters** (`2-panel` on L2/short windows, `3-panel` on tall L1 windows; `+0.03 m` proud of siding) painted **dark olive-sage (`#4F5B54`)**.

### 4.1 West Front Elevation (`X = -340.10 m`, `Y = 76.93 -> 68.04 m`, facing N. Waldron Street — `S05–S08, S13`)

Starting at **NW Corner `V01 (-340.14, 76.93)`** moving **South (`-Y`)** to **SW Corner `V10 (-340.06, 68.04)`** (`total wall width = 8.89 m`):

| Floor | Bay ID | Center `Y` (m) | Opening Type & Divisions | Size `W × H` (m) | `Z` Range (m) | Shutters & Trim | Source Proof |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- | :--- |
| **L1** | `W-1A` | **`74.65`** | **Main Front Entry Door** (`2` vertical recessed panels below + `1` large upper glass lite w/ white horizontal mini-blinds behind; brushed-nickel handle on South/right side) | `0.96 × 2.12` | `0.64 .. 2.76` | Wide `0.14 m` white pilasters + **`0.30 m` tall white entablature header (`Z = 2.76..3.06 m`)** with centered black raised numerals **`"3 2 2"`**; small dark-olive `"322 Waldron"` plaque on siding at `Y = 73.75, Z = 1.65 m` (`black mailbox in 2011 removed by 2024`) | `S05, S06, S07, S08, S13` |
| **L1** | `W-1B` | **`70.85`** | Broad Living-Room `1-over-1` double-hung window (white sash) | `1.38 × 1.56` | `1.28 .. 2.84` | White `0.11 m` casing + **pair of `0.36 m` 3-panel dark-olive shutters** | `S08` (+ right edge of `S05, S06`) |
| **L2** | `W-2A` | **`74.95`** | `1-over-1` double-hung window (aligned with Cross-Gable axis, slightly north of L1 door!) | `1.12 × 1.50` | `4.02 .. 5.52` | White `0.10 m` casing + **pair of `0.34 m` 2-panel dark-olive shutters** (`verified in S05!`) | `S05, S08` |
| **L2** | `W-2B` | **`70.85`** | `1-over-1` double-hung window (vertically aligned over `W-1B`) | `1.12 × 1.50` | `4.02 .. 5.52` | White `0.10 m` casing + **pair of `0.34 m` 2-panel dark-olive shutters** | `S08` |
| **L3 (Attic)** | `W-3A` | **`74.95`** | Centered **West Cross-Gable Attic Window** (`2×2` or `2-over-1` white sash in triangular gable tympanum `Y = 72.95..76.95, Z = 6.10..9.52 m`) | `0.80 × 1.05` | `6.95 .. 8.00` | White `0.10 m` casing, **NO shutters** | `S08` |

### 4.2 South Elevation (`Y = 68.05 m` & Canted Bay `Y = 67.42 m`, `X = -340.06 -> -317.15 m` — `S01, S02, S08, S12b`)

Starting at **SW Corner `V10 (-340.06, 68.04)`** moving **East (`+X`)** to **SE Corner `V05 (-317.15, 68.11)`** (`total span = 22.91 m`):

1. **West Segment (`V10 -> V09`, `X = -340.06..-335.20 m`, `4.86 m` wide, behind top half of wooden ADA ramp):**
   - **L1 (`S-1A` at `X = -337.65 m`):** High horizontal 2-lite sliding window, `0.86 × 0.65 m`, `Z = 2.15..2.80 m`, white casing, **NO shutters** (`S08, S12b` Panel B).
   - **L2 (`S-2A` at `X = -337.65 m`):** Standard `1-over-1` window, `1.02 × 1.50 m`, `Z = 4.02..5.52 m`, white casing (`shutters absent on S bay/west zone in S08`) (`S01, S08`).
2. **2-Story 3-Sided Canted Bay Window (`V09 -> V06`, `X = -335.20..-331.10 m`, centered at `X = -333.15 m`, projecting `0.62 m` south to `Y = 67.42 m` under `Z = 7.99 m` cross-gable — **NO shutters anywhere on bay**):**
   - **West `~40°` Canted Facet (`(-335.20, 68.05) -> (-334.45, 67.42)`, `0.97 m` face width):**
     - `S-1B` (L1) & `S-2B` (L2): Narrow `1-over-1` windows, `0.66 × 1.50 m` (`L1 Z = 1.32..2.82 m`, `L2 Z = 4.02..5.52 m`), white casing (`unobstructed in S08, S12b` Panel B).
   - **Center Flat South Facet (`(-334.45, 67.42) -> (-331.85, 67.42)`, `2.60 m` face width):**
     - `S-1C` (L1) & `S-2C` (L2) at `X = -333.15 m`: Wide `1-over-1` (or mullioned paired `1-over-1`) windows, `1.52 × 1.50 m` (`L1 Z = 1.32..2.82 m`, `L2 Z = 4.02..5.52 m`), white casing (`sunlit glazing band in S01, S02b`). Cross-gable tympanum above `Z = 5.95..7.99 m` is solid clapboard (`S01`).
   - **East `~40°` Canted Facet (`(-331.85, 67.42) -> (-331.10, 68.03)`, `0.97 m` face width):**
     - `S-1D` (L1) & `S-2D` (L2): Narrow `1-over-1` windows matching West facet, `0.66 × 1.50 m`, white casing (`sunlit in S01, S02b`).
3. **Long Rear Wing Wall (`V06 -> V05`, `X = -331.10..-317.15 m`, `13.95 m` wide — constrained by `S01/S02b` 1 m ruler + `S08/S12b` foreshortened view):**
   - **Grade Entry Bay (`S-1E` at `X = -329.55 m`, immediately east of canted bay where concrete ADA ramp foot pad widens to `Y = 67.1..68.0 m` in `S02`):** Secondary side entrance door (`0.92 × 2.08 m`, `Z = 0.08..2.16 m`, white casing + black wall sconce at `Z = 2.35 m` visible in `S08/S12b` Panel B) beneath **L2 window `S-2E` (`X = -329.55 m`, `1.00 × 1.48 m`, `Z = 4.02..5.50 m`)**.
   - **Remaining Rear Wing Bays (`X = -328.0..-317.15 m`, observed as sunlit window marks in `S01/S02b` and foreshortened L2 casings in `S08`):**
     - **L2 (`4` single `1-over-1` windows, `0.98 × 1.48 m`, `Z = 4.02..5.50 m`, white casing):** `S-2F` at **`X = -327.1 m`**, `S-2G` at **`X = -324.8 m`**, `S-2H` at **`X = -321.1 m`**, `S-2I` at **`X = -319.7 m`** (eastern `2.5 m` corner zone `-319.2..-317.15` is solid wall in `S01`).
     - **L1 (`aligned under L2 bays where sunlit marks appear in S01`):** `S-1F` (`X = -327.1 m`), `S-1G` (`X = -324.8 m`), `S-1H` (`X = -321.1 m`), `S-1I` (`X = -319.7 m`), `0.98 × 1.45 m`, `Z = 1.35..2.80 m` *(L1 heights on east half marked estimated from `S01` off-nadir strip; shutters optional/absent on rear utility wing in `S01`)*.

### 4.3 North Elevation (`V04 -> V00`, `X = -317.22 -> -340.14 m`, facing W. 4th Street — `S09, S10, S11, S12, S12b, S15`)

Starting at **NE Corner `V04 (-317.22, 79.12)`** moving **West (`-X`)** to **NW Corner `V01 (-340.14, 76.93)`**:

1. **Northeast Wing North Wall (`V04 -> V03`, `X = -317.22..-326.83 m`, `Y = 79.09 m`, `9.61 m` wide — partially screened by eastern pine in `S09, S12`):**
   - **L1 (`S12, S12b` Panel A left):** `N-1A` at **`X ≈ -321.2 m`** (standard/wide `1-over-1` window, `1.05 × 1.48 m`, `Z = 1.32..2.80 m`, dark-olive shutters) and `N-1B` at **`X ≈ -324.4 m`** (smaller horizontal/square window, `0.90 × 0.85 m`, `Z = 1.95..2.80 m`, short dark-olive shutters). *(Eastmost `3 m` `X = -317.2..-320.2` obscured by shrubs/pine trunk; leave solid rather than inventing unseen bays.)*
   - **L2 (`S09, S12`):** Two `1-over-1` windows (`1.00 × 1.48 m`, `Z = 4.02..5.50 m`, dark-olive shutters) at **`N-2A` (`X ≈ -320.8 m`)** and **`N-2B` (`X ≈ -324.6 m`)**.
2. **`2.05 m` West-Facing Step-Back Return (`V03 -> V02`, `X = -326.83 m`, `Y = 79.06 -> 77.01 m`):**
   - Solid clapboard return (`no openings`) with white vertical corner boards at `V03` and `V02` and a **white aluminum downspout** descending at inner corner `V02` (`S09, S12b` Panel C).
3. **Recessed Main North Wall (`V02 -> V01`, `X = -326.82..-340.14 m`, `Y = 76.97 m`, `13.32 m` wide — verified across `S09, S10, S11, S12, S15`):**
   - **L1 (`3` tall windows + `1` half-level stair slider + solid west third):**
     - `N-1C` at **`X = -329.0 m`**, `N-1D` at **`X = -331.1 m`**, `N-1E` at **`X = -333.1 m`**: Three tall `1-over-1` double-hung windows (`1.00 × 1.52 m`, `Z = 1.32..2.84 m`), white casing + **3-panel dark-olive shutters** (`S10` left edge + `S12b` Panel A).
     - `N-STAIR` at **`X = -335.6 m`** (centered directly behind the white `"Twin Pines"` lawn bench in `S10, S11, S12`): **Half-level 2-lite horizontal vinyl sliding stair-landing window**, **`0.96 m W × 0.70 m H`**, **`Z = 2.12..2.82 m`**, `0.10 m` white wood casing + **short 2-panel dark-olive shutters** (`0.32 × 0.78 m`; added after 2011).
     - **Western zone (`X = -336.5..-340.14 m`, `3.6 m` to NW corner `V01`):** **100% solid unfenestrated clapboard wall** on L1 (`verified in S05, S07, S09, S12`).
   - **L2:**
     - `N-2C` at **`X = -329.0 m`**, `N-2D` at **`X = -331.1 m`**, `N-2E` at **`X = -333.1 m`**: Three `1-over-1` windows (`1.00 × 1.50 m`, `Z = 4.02..5.52 m`), white casing + **2-panel dark-olive shutters** (`N-2C, N-2D` unobstructed in `S09`; bottom of `N-2E` shutter confirmed at top-left of `S10`!).
     - **Western zone (`X = -334.2..-340.14 m`):** **Solid unfenestrated clapboard wall** on L2 (`verified in S09` behind western pine trunk).

### 4.4 East Rear Elevation (`V05 -> V04`, `X = -317.18 m`, `Y = 68.11 -> 79.12 m`, `11.01 m` wide — Explicit Ground-Photo Gap)

- **Measured Geometry (`S01, S02, S04, S16`):** Straight `11.01 m` N–S two-story clapboard wall (`eave Z = 5.90 m`) under the continuous `40.22°` East Hip (`with triangular attic louver dormer at (-319.4, 73.8, Z ≈ 8.5 m)`). A concrete sidewalk runs along `X = -316.5..-315.3 m` separating the wall from 8 perpendicular parking stalls, with a small concrete stoop/pad zone visible at `Y ≈ 73.0..74.5 m` in `S02`.
- **Honest Construction Rule (`research_standard.md` item 3):** Because no public ground-level or oblique photograph exposes the East wall under the parking-lot trees, **do NOT invent an elaborate window grid** (the first-pass asset's 6 arbitrary `2×2` East windows were unsupported). If minimal utilitarian rear backing openings are needed at all, keep them understated or leave unseen bays plain clapboard with corner boards, boxed `0.48 m` eave soffit, gutter, and the **verified East Hip + attic vent dormer**.

---

## 5. Signature Architectural Details, Profiles & Depths

1. **West Front Porch (`2.12 m` deep × `7.82 m` wide, `X = -342.23..-340.07, Y = 68.69..76.53 m` — `S05–S08`):**
   - **Foundation & Deck:** Gray-taupe rock-faced concrete block skirt (`Z = 0.00..0.54 m`), `0.10 m` overhanging gray painted concrete deck slab (`top Z = 0.64 m`). Four concrete step risers (`width ~2.55 m`, centered on the **northern bay `Y = 73.35..75.90 m`**) descend west to `X = -343.35 m` front walk.
   - **Five Ionic Columns (`3` front on brick piers + `2` rear engaged/round at house wall):**
     - **3 Front Columns** along `X = -341.85 m` at **`Y = 76.15 m` (NW)**, **`Y = 73.10 m` (Center — asymmetrically dividing the `3.05 m` North entry bay from the `4.05 m` South living-room bay!)**, and **`Y = 69.05 m` (SW)**:
       - **Brick Piers:** `0.68 × 0.68 m` square variegated red-brown brick (`11–12` courses, `Z = 0.64..1.39 m`) + **`0.76 × 0.76 × 0.09 m` beveled cast-stone cap (`Z = 1.39..1.48 m`)**.
       - **Tapered Round Shafts & Ionic Scroll Capitals:** Molded torus base (`dia 0.38 m`, `Z = 1.48..1.58 m`), smooth entasis wood shaft tapering from `dia 0.30 m` (`r = 0.15 m`) to `dia 0.25 m` (`r = 0.125 m`, `Z = 1.58..3.12 m`), necking ring, **egg-and-dart echinus + prominent dual spiral Ionic volutes (`width 0.44 m` N–S × `0.30 m` E–W, `Z = 3.12..3.28 m`)**, and abacus meeting the `Z = 3.28..3.52 m` boxed porch entablature (`S05, S06`).
     - **2 Rear Wall Columns** along `X = -340.25 m` at **`Y = 76.15 m`** (`engaged 3/4 round shaft + Ionic scroll capital on low plinth, clearly visible behind NW column in S05, S06, S08!`) and **`Y = 69.05 m`** (`on brick pier against SW porch wall in S08`).
   - **Porch Entablature, Ceiling & Lantern (`S05, S06`):** Vertical-ribbed/beaded white fascia/frieze (`Z = 3.28..3.52 m`) with black `"322"` numerals centered at `Y = 74.65 m` on the outer west frieze; beaded tongue-and-groove white ceiling (`Z = 3.29 m`) with **one black octagonal flush-mount glass ceiling lantern** at `(-341.05, 74.65, 3.25)`.
   - **Signature Horizontal Fretwork Balustrade (`S06, S07, S08`):** Installed in **3 runs** (`South front bay Y = 69.40..72.75 at X = -341.85`; `North return X = -341.50..-340.30 at Y = 76.15`; `South return` / ramp transition): top rail `Z = 1.38 m`, bottom rail `Z = 0.78 m`, filled **not** by vertical balusters, but by **horizontal geometric lattice bars framing a central `0.55 × 0.22 m` rectangle painted dark olive-sage (`#4F5B54`)** (`2` framed modules across the `3.35 m` South front bay; `1` module on North return — see `S06, S07, S08`!).
2. **Clapboard Siding, Corner Boards & Boxed Eaves (`S05, S07, S08, S10, S11`):**
   - Traditional beveled horizontal wood/fiber-cement lap siding across **all** stories and gable triangles: **`0.189 m` (`7.5 in.`) vertical course exposure**, `~0.015 m` overlap step shadow.
   - Crisp **`0.11 m` wide flat white vertical corner boards** on every external/internal wall corner (`V00–V11`), **`0.16 m` white frieze board** under all eaves/rakes, and **`0.48 m` horizontal boxed white eave soffits** with white K-style aluminum gutters and downspouts (verified at NW corner `V01` onto porch roof + `V13`, SW porch corner `V12` in `S08`, and North step corner `V02` in `S09`).
3. **South Wooden ADA Ramp (`S01, S02, S04, S08`):**
   - Level timber platform (`X = -342.18..-340.06, Y = 66.35..68.69, deck Z = 0.64 m`) flush with the South end of the West porch, transitioning into an **`~10.5 m` inclined timber ramp (`Y = 66.35..67.90`)** sloping gently down at `~3.5°` (`1:16` ADA slope!) eastward past the canted bay to land on the concrete walk pad at **`X = -329.5 m, Z = 0.00 m`**. Guardrail (`0.85 m` tall above ramp deck: `Z = 1.49 m` west -> `0.85 m` east) has `0.10 × 0.10 m` wood posts `@ ~1.8 m` centers, `2×4` top/bottom rails, and `0.04 m` square vertical wood pickets `@ 0.12 m` centers in unpainted weathered brown-gray wood.

---

## 6. Multi-View Material & Color Calibration (2024–2026 Current Condition)

Photographic pixel medians were sampled across **overcast diffuse daylight** (`S10, S11, S12`), **late-afternoon direct West sun** (`S05`), **open porch shade** (`S06, S07`), and **nadir sunlight** (`S01`) (`stage_sources_and_calibrate.py`). These are photographic estimates normalized against adjacent white trim, not spectrophotometer measurements:

| Surface / Element | Observed Multi-View Appearance | Recommended Neutral-Daylight sRGB | Approx. Blender Linear RGB & Roughness | Supporting Sources |
| :--- | :--- | :---: | :---: | :--- |
| **Horizontal Clapboard Siding** | Light muted warm gray-sage / putty-sage (`#C4C6B6` in neutral overcast `S11`; warms to `#DCD3B8` in golden sun `S05`; darker `#888E8C` in underexposed shade `S10`) | **`#BEC2B5`** `(190, 194, 181)` | `(0.51, 0.54, 0.46)`, `roughness = 0.68` | `S05–S07, S10–S12` *(replaces 2011 white)* |
| **Raised-Panel Shutters, Front Door & Rail Accent** | Medium-dark muted olive-sage green (`#5E655E` overcast `S11`; `#57625B` porch shade `S07`; `#46514E` `S10`) | **`#4F5B54`** `(79, 91, 84)` | `(0.078, 0.105, 0.089)`, `roughness = 0.52` | `S05, S07, S10, S11` *(replaces 2011 black)* |
| **Columns, Capitals, Casings, Sash, Soffits & Rails** | Clean warm architectural off-white (never bluish stark `#FFFFFF`) | **`#EFECE4`** `(239, 236, 228)` | `(0.86, 0.84, 0.78)`, `roughness = 0.48` | `S05–S07, S10, S11` |
| **Porch Brick Piers (`11–12` courses)** | Variegated red-brown wire-cut clay brick with light buff-gray recessed mortar | **`#835C49`** `(131, 92, 73)` | `(0.23, 0.11, 0.07)`, `roughness = 0.82` | `S05, S06, S08` |
| **Pier Caps, Steps & Sidewalks** | Weathered light limestone / broom-finished concrete | **`#C4BFB4`** `(196, 191, 180)` | `(0.55, 0.52, 0.46)`, `roughness = 0.85` | `S01, S05, S06, S08` |
| **Porch Deck Surface** | Medium neutral gray painted concrete (`S07`) | **`#868681`** `(134, 134, 129)` | `(0.24, 0.24, 0.22)`, `roughness = 0.65` | `S07` |
| **Rock-Faced Block Foundation** | Medium-dark gray-taupe rusticated concrete masonry (`Z = 0.00..0.64 m`) | **`#6E6D68`** `(110, 109, 104)` | `(0.15, 0.15, 0.14)`, `roughness = 0.88` | `S05, S06, S08` |
| **Roof Asphalt Shingles** | Medium-dark weathered charcoal-slate architectural 3-tab/dimensional shingles | **`#585C5E`** `(88, 92, 94)` | `(0.098, 0.109, 0.114)`, `roughness = 0.86` | `S01, S02, S08, S09` |
| **South ADA Wooden Ramp** | Unpainted weathered brown-gray pressure-treated / cedar lumber | **`#786B59`** `(120, 107, 89)` | `(0.19, 0.15, 0.10)`, `roughness = 0.85` | `S01, S02, S08` |

---

## 7. Interior Evidence & `exterior_only` Glazing Constraints (Brief 1.6)

- **Current Asset Interior Status:** `none` (the baseline `.blend` contains a single hollow unified exterior shell `Twin Pines Cooperative` with opaque blue-gray window boxes and zero interior geometry).
- **Available Public Interior Evidence (Noted Only — Out of Modeling Scope):**
  1. `S15` (`wix_twin_pines_accommodations.jpg` + `8677d5_4f81f960...` in cache): Shows the ground-floor entrance foyer (`dark espresso wood/LVT floor, warm cream walls, oak Mission-style open-baluster staircase ascending eastward along the North main wall, modern black geometric cage chandelier`).
  2. *1955 Purdue Debris* p. 448 (`S13`) & *1984 Purdue Debris* p. 392 (`cache`): Communal cooperative kitchen photos. No public floor plan (`SOTP.html` referenced in Purdue GIS `Floorplans = G:\GIS\web_pages\html_pages\SOTP.html` is an internal local path, not publicly posted).
- **Mandatory Exterior Glazing Support (`AGENT_BRIEF.md` section 1.6):**
  - Replace opaque window boxes with reflective/transmissive architectural glass, simple interior room backing + floor slabs at **`Z = 0.64 m` (`L1`), `Z = 3.55 m` (`L2`), and `Z = 6.25 m` (`Attic`)**, and **warm-white horizontal Venetian blinds / curtains** (`clearly visible behind `W-1A`, `W-2A`, and `N-STAIR` in `S05, S07, S10`).
  - **Critical Slab Cutout:** Cut a stairwell opening at **`X = -336.5..-334.5 m, Y = 75.2..76.95 m`** in any `L2` backing slab/partition so no horizontal slab cuts across or sits immediately behind `N-STAIR` (`Z = 2.12..2.82 m`), and ensure `L2 = 3.55 m` clears all `L1` window heads (`Z = 2.84 m`) and `L2` sills (`Z = 4.02 m`).

---

## 8. Explicit Gap & Conflict Register

| Gap / Conflict | Affected Area | Sources Exhausted | Modeling Consequence & Resolution |
| :--- | :--- | :--- | :--- |
| **1. East Rear Wall (`V05->V04`) Ground Photo Gap** | `X = -317.18 m, Y = 68.11..79.12 m` (`11.01 m` wide) | Checked all 7 Twin Pines Wix pages (`19` media files), Purdue e-Archives (`/twinpines` 44 items, `/debris` 230 hits 1940–1993, `/ua175`, `/AESMimeoHE`), 94 neighbor Lawson Hall construction/dedication photos (2004–2006), 2015 CC-BY Flickr campus aerials, Wikimedia Commons, and IGIO 2005/2013/2018/2023 aerials | Wall footprint, `5.90 m` eave, `40.22°` East Hip, attic vent dormer (`-319.4, 73.8`), ridge curb, and parking-lot walk/stoop zone are **measured** (`S01–S04, S16`); exact East wall window/door count remains **unverified** (model clean clapboard + corner/eave trim without invented ornament). |
| **2. South Rear Wing L1 Lower-Wall Occlusion** | `V06->V05` (`X = -328..-317.15 m`, Floor 1) | `S01` sunlit off-nadir ortho + `S08` foreshortened oblique | Upper L2 bay spacing (`4` windows east of `X=-329.5` side entry) is constrained by `S01 + S08`; exact L1 sill height/sash divisions on the easternmost 2 bays are **estimated** to match the `1-over-1` house module. |
| **3. Non-Digitized Archival Leads (`MSP19.004.006` & `Reel 894`)** | 1954-11-30 News photo & undated addition plan | Purdue MSP19 finding aid & Indiana State Archives Reel 894 inventory | Offline physical holdings only; largely superseded for exterior geometry by 1955 *Debris* (`S13`), `AESMimeoHE` (`S14`), 2005–2023 3-inch IGIO orthophotos (`S01–S02`), and 2018 3DEP LiDAR (`S04`). |

---

## 9. Appendix: Preserved 2026-10-30 First Research Pass Record

All original source snapshots and `source_manifest.json` from the 2026-10-30 provisional pass remain intact in [`research/second_pass/buildings/massing_twin_pines_cooperative_8f606f9/sources/`](sources/). Crosswalk from prior IDs to the expanded 2026-12-08 index (`reference_index.json`):
- `GIS-766` -> **`S16`** (now registered against 3-inch IGIO orthos `S01–S03` and 3DEP LiDAR `S04`, proving `FID 766` is the true structural wall + West porch line).
- `OSM-301934836` -> **`S03`** (reconciled: 6-node community outline swept the South ADA ramp into the wall box).
- `TP-2011` (`purdue_hhs_ambassadors_twin_pines_exterior.jpg`) -> **`S08`** (now paired with newly extracted companion North facade photo **`S09`** `coop+house2.jpg` from the same 2011 blog post, and compass-anchored to **SW looking NE**).
- `TP-WIX` (`wix_twin_pines_tp.jpg`) -> **`S06`** (now supplemented by **`S05, S07, S10, S11`** from `/twinpines`, `/recruitment`, and `/socials`, resolving the 2024–2026 gray-sage & dark-olive repaint).
- `SV-1` (`streetview_XKAFcpWp8-dXtncTT3msZQ_yaw0/90/180/270.jpg`) -> **`S12` / `V10`** (retained as one single intersection station at W. 4th & N. Waldron; `yaw90` zoomed in `S12b` to verify North L1 openings).
- `TP-1954` & `TP-PLAN` -> Retained in Gap Register Item 3, now supplemented by digitized 1954–55 Purdue e-Archives records **`S13`** (*1955 Debris* p. 448) and **`S14`** (`AESMimeoHE` ptr `5868` p. 8).
