# Delta Gamma Sorority (Beta Iota Chapter) — Second-Pass Exterior Research Dossier

- **Queue / README Rank:** 76 · **Stable ID:** `massing_house_301840872_582df9d` · **Model Owner:** Rossen
- **Target Scope:** `exterior_and_interior` (`AGENT.md` 10/10 exterior + 10/10 interior target; exterior dossier compiled `2026-12-08`, interior dossier added `2026-12-09`)
- **Official Identity:** Beta Iota Chapter of Delta Gamma Sorority (`SODG`), Purdue Building `#6925`, ArcGIS `BuildingShapesZip4` Layer 0 **FID 783** (`GlobalID {9A6B8762-C063-4618-AB52-5E114886CA6D}`), OSM Way `301840872`, **303 Waldron Street**, West Lafayette, IN 47906
- **Updated:** 2026-12-09 · **Status:** **Construction-ready exterior + interior brief** (reconciles all prior 1951 / 1959 U-plan / rectangular-GIS conflicts via primary 1955–2000 *Purdue Debris* archives, 2005–2023 3-inch IGIO orthophotos, 2018 3DEP QL2 LiDAR plane fits at `0.020–0.104 m` RMSE, 2020 Purdue News `2580×1720` elevated SE hero photography, 2014–2026 chapter/Panhellenic facade close-ups, and 2018–2026 + archival interior photography in [`interior_layout.md`](interior_layout.md); explicit North rear wall ground-photo gap documented in Section 8).

Companion files: [`interior_layout.md`](interior_layout.md) · [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/massing_house_301840872_582df9d/second_pass/reference_index.json`](../../../../audit/massing_house_301840872_582df9d/second_pass/reference_index.json).

---

## 1. Identity, Resolved Chronology, Phasing & Site Boundaries

### 1.1 Architectural Chronology — Resolving the 1951 vs. 1959 U-Shaped Plan Conflict (`S01–S16`)
First-pass audit records (`audit/delta_gamma_fid783/evidence.json`) flagged an unresolved conflict between Purdue records stating Delta Gamma had operated at 303 Waldron Street since **1951**, national chapter histories describing a **May 1958–February 1959 Georgian U-shaped house with a courtyard**, and Purdue GIS `FID 783` showing a filled `22.44 × 29.50 m` rectangle. Primary archival photographs across seven decades resolve every piece of this history without contradiction:

1. **1940 Charter & 1951–1958 Early Wood-Frame House (`debris/50651`, `S13`):**
   - Beta Iota of Delta Gamma was chartered at Purdue in **1940** and began operating at **303 Waldron Street** in **1951** (`S13`, Purdue BOT Dec 12, 2025 memo) inside an earlier 2.5-story white clapboard Victorian/Colonial wood-frame residence documented in the *1955 Purdue Debris* (`ptr 50651`).
2. **May 1958 – February 1959 Purpose-Built U-Shaped Georgian Brick House (`S09, S11, S12`):**
   - Replaced the clapboard house on the same corner parcel in **1958–1959**. Both the *1960 Purdue Debris* (p. 460, `S11`) and *1977 Purdue Debris* (p. 296, `S11`) show the newly completed **2-story-plus-basement Georgian Revival U-shaped polychrome red-and-clinker brick chapter house**: two symmetrical red-brick wings (`SE Wing` `E13` and `NE Wing` `E04`, eave `Z = 8.80 m`) with staggered red-brick corner quoins (`S12`), `8-over-8` / `6-over-6` white Georgian sash over recessed white 2-panel wood spandrel aprons, rowlock brick sills, and white shutters (`S09, S12`), framing an **open East courtyard facing N. Waldron Street** backed by a 2-story recessed white-stucco center bar.
3. **1989–1990 West Rear Expansion (`S01, S03, S04, S05, S10, S12`):**
   - Documented directly in the *1990 Purdue Debris* (p. 187, *"Kicking Back In Their New Additions — Change marked the year for the women of Delta Gamma with a new addition to their house"*, `S12`). Extended the building `~6.9 m` westward (`X = -402.44 .. -395.5 m`) along the West rear alley with a slightly lower cornice/eave (`Z = 8.06 m`, **`-0.74 m` below the `8.80 m` 1959 wing eaves**), bridged on both the South (`E00`) and North (`E03`) roofs by **asymmetric cross-gables (`peaks Z = 10.93 m & 10.85 m` at `X ≈ -395.5 m`)** fitted with triangular white horizontal-slat gable louvers (`S04, S05`), plus the West rear service canopy and L-shaped concrete ADA ramp (`S10`). The *1993 Purdue Debris* (p. 193, `S12`) proves the East courtyard was still open in 1992–1993 behind the raised red-brick front patio wall (`with carved "303" limestone plaque and "Δ Γ" brick relief`).
4. **c. 1994–1999 Neo-Georgian East Courtyard Infill & Unified Truncated-Deck Hip Roof (`S01–S08, S12`):**
   - Completed before Fall 1999 (*2000 Purdue Debris* p. 177, `S12`) and structurally unchanged across all 2005, 2013, 2018, and 2023 orthophotos (`S01, S02`). Enclosed the open East courtyard flush with the 1959 wings (`Edges E05–E12`, `Y = 20.09 -> 9.54 m`) as a **3-bay smooth warm-taupe/greige EIFS/stucco Neo-Georgian entrance pavilion** featuring a `0.55 m` projecting central entrance tower (`E09`) topped by a **curved matte-black standing-seam metal barrel/eyebrow dormer (`Z_apex = 9.83 m`)** with a semi-elliptical leaded arched fanlight, 3-part L2 window, raised gold/brass `Δ Γ` letters, keystone-entablature doorways with leaded transoms, and twin black coach lanterns (`S06–S08`), while uniting the entire `22.44 × 29.50 m` plan under a **truncated deck-on-hip roof** (`brown asphalt architectural shingles` around a `9.5 × 17.5 m` **flat black EPDM central deck** at `Z = 10.75 m` with **4 white dome skylights** and **2 symmetrical red-brick chimneys**).
5. **2025–2026 University Acquisition & Leaseback (`S13, S16`):**
   - On December 12, 2025 (`S13`) and April 2026 (`S16`), the Purdue Board of Trustees and Indiana State Budget Committee (`Item B-1-26-3-11`) approved purchasing `303 Waldron St` (**nearly 18,000 GSF, two stories plus basement** on `0.36 acres`, superseding Purdue GIS's placeholder `NUM_LEVELS = 1`) and the `401 Waldron St` parking lot (`0.14 acres`) for `$8.3M`, leasing `303 Waldron St` back to Delta Gamma while a new chapter house is planned at `500 N. Russell St / 503 Waldron St`.
   - **Target modeling condition:** **Current standing 2020–2026 exterior** (`S01, S04–S10`).

### 1.2 Site Context & Ownership Boundaries (`S01, S02, S04, S13`)
- **Immediate neighbors & streets:**
  - **East (`X > -368 m`):** N. Waldron Street (closed to through traffic at W. 3rd St by removable bollards), opposite `302 Waldron St` (`massing_house_301934833_f6640d1`).
  - **South (`Y < -6 m`):** W. 3rd Street Student Success Corridor bike/pedestrian promenade (with the giant painted Purdue Motion `"P"` at the 3rd & Waldron intersection, `S02, S04`), opposite University Street Parking Garage (`PGU`, SE) and Marc & Sharon Hagle Hall (`HAGL`, SW).
  - **West (`X < -406 m`):** Paved N–S service alley immediately east of **Bechtel Innovation Design Center (`BIDC`, `1090 3rd St`, `X = [-450.3, -413.7] m`)** (`S02, S10`).
  - **North (`Y > 29.5 m`):** 10-stall private asphalt parking row (`Y = 30..42 m`), immediately south of **Kappa Kappa Gamma (`325 Waldron St`, `massing_house_301840871_5d1bc06`)** (`S02`).
- **Included in building shell (`Asset_massing_house_301840872_582df9d`):** Complete 14-vertex main building (`E00–E13`), truncated deck-on-hip roof + SW/NW cross-gables + East barrel dormer + 2 chimneys + 4 skylights, attached **East raised front patio (`Z = +1.02 m`) + red-brick retaining/cheek walls + `"303"` limestone plaque + central 6-riser East concrete stairs & handrails**, attached **West rear entry canopy & L-shaped concrete ADA ramp**, and small perimeter AC condensers along `E00` if desired within bounds.
- **Excluded site landscaping (do NOT include in `Asset_<id>` per `AGENT_BRIEF.md` section 5):** The freestanding diagonal red-brick `"DELTA GAMMA"` street-corner monument sign at `(-374, -6.5)`, the freestanding lawn ship's anchor at `(-376, +2.0)`, movable wooden picnic tables on the East patio, hedges, and the SE blue spruce / patio trees (which must never hide facade architecture in review renders).

---

## 2. Coordinate Frame & Complete 14-Vertex GIS Footprint (`FID 783`)

- **Coordinate system (`modular/manifest.json`):** `kind = "massing"`, `placement_origin_xy_m = null`, `placement_transform = "identity; object coordinates retained in campus world space"`. All coordinates are in **campus world metres** (`+X` east, `+Y` north, `+Z` up above adopted reference grade `Z = 0.000 m = 188.714 m NAVD88`), parented to an **`AssetRoot`** empty at `(0.0, 0.0, 0.0)` identity transform inside collection `Asset_massing_house_301840872_582df9d`.
- **WGS84 conversion:** `X = (lon + 86.9137) * 111412.84 * cos(radians(40.4274))`, `Y = (lat - 40.4274) * 111040.0`. Orthogonal building walls are rotated **`-0.85°` clockwise** from true East/North (`E00` outward normal azimuth `180.9°`; `E13` outward normal azimuth `90.9°`).
- **Purdue GIS `FID 783` wall base (`S15`, Measured):** Closed 14-vertex clockwise ring (`X = [-402.442, -379.573] m` = `22.87 m` axis-aligned / **`22.435 m` true E–W width**; `Y = [-0.491, 29.332] m` = **`29.50 m` true N–S length**; campus-XY plan area **`657.41 m²`**, 2 stories + basement ≈ `3 × 657 m² = 1,972 m² ≈ 21,200 gross exterior sq ft`, matching the state budget record's `~18,000 GSF` excluding attic/unexcavated zones). Note: OSM Way `301840872` is a simplified 4-node rectangle (`source_bounds_world_m: X = [-402.94, -379.54], Y = [-0.97, 29.14]`); **`FID 783` is the exact architectural wall base** (`S01`).

### 2.1 Complete 14-Edge Perimeter & Architectural Zone Map (`FID 783` + `S01, S04–S10`, Measured)

| Edge | Start `->` End Vertex (Campus `X, Y` m) | Length (m) | Outward Normal | Architectural Zone, Cladding & Eave Elevation `Z` |
| :--- | :--- | ---: | :---: | :--- |
| **`E00`** | `V00(-380.009, -0.491) -> V01(-402.442, -0.157)` | **`22.435`** | **South** (`180.9°`) | **South W. 3rd St Elevation:** East `12.8 m` (`X > -392.8`) = **1959 South Brick Wing** (`Z_eave = 8.80 m`, 3 shuttered bays); West `9.6 m` (`X < -392.8`) = **1990 West Brick Addition** (`Z_eave = 8.06 m`, unshuttered windows + SW white-louvered cross-gable at `X = -395.6 m`). |
| **`E01, E02`** | `V01(-402.442, -0.157) -> V02(-402.139, 20.127) -> V03(-402.003, 29.332)` | **`29.492`** (`20.286 + 9.206`, collinear) | **West** (`270.9°`) | **West Rear Alley Elevation (`1990 Addition`):** Polychrome red brick (`Z_eave = 8.06 m`), 9-bay upper window rhythm + projecting 1-story rear entry canopy (`Y = 10.0..11.6 m`) + L-shaped concrete ADA ramp (`Y = 11.6..19.8 m`). |
| **`E03`** | `V03(-402.003, 29.332) -> V04(-379.573, 29.000)` | **`22.432`** | **North** (`0.8°`) | **North Parking-Lot Elevation:** West `6.7 m` (`X < -395.3`) = **1990 West Addition** (`Z_eave = 8.00 m`); NW cross-gable at `X = -395.3 m`; East `15.7 m` (`X > -395.3`) = **1959 North Brick Wing** (`Z_eave = 8.75 m`). |
| **`E04, E05`** | `V04(-379.573, 29.000) -> V05(-379.706, 20.085) -> V06(-379.723, 18.936)` | **`10.065`** (`8.916 + 1.149`, collinear) | **East** (`90.9°`) | **NE 1959 Red-Brick Wing — East Waldron St Facade (`Z_eave = 8.80 m`):** Polychrome red/clinker brick, corner quoins at `V04`, **3 × 2 shuttered Georgian window bays** + basement window (`S07`). |
| **`E06, E07, E08`** | `V06(-379.723, 18.936) -> V07(-380.357, 18.943) -> V08(-380.405, 15.798) -> V09(-379.854, 15.791)` | `0.634` (S), **`3.146`** (E), `0.551` (N) | S / **East** / N | **Central Stucco Pavilion — North Recessed Side Bay (`Z_eave = 8.72 m`):** Recessed `0.63 m` behind `E05`; smooth warm-greige EIFS stucco, L1 white paneled door + leaded transom + keystone header, L2 `3×4` sash window (`S04–S08`). |
| **`E09`** | `V09(-379.854, 15.791) -> V10(-379.899, 12.621)` | **`3.170`** | **East** (`90.8°`) | **Central Stucco Pavilion — Projecting Main Entrance Tower (`+0.55 m` proud):** Double entry doors + leaded transom + keystone header + 2 coach lanterns (`L1`), floodlight, gold `Δ Γ`, 3-part window (`L2`), & **curved black barrel dormer (`Z_apex = 9.83 m`)** with arched fanlight (`S04–S08`). |
| **`E10, E11, E12`** | `V10(-379.899, 12.621) -> V11(-380.451, 12.631) -> V12(-380.496, 9.544) -> V13(-379.859, 9.536)` | `0.551` (S), **`3.088`** (E), `0.637` (N) | S / **East** / N | **Central Stucco Pavilion — South Recessed Side Bay (`Z_eave = 8.72 m`):** Symmetrical `0.55–0.64 m` recess mirroring `E07`; smooth warm-greige stucco, L1 white paneled door + leaded transom + keystone header, L2 `3×4` sash window (`S06–S08`). |
| **`E13`** | `V13(-379.859, 9.536) -> V00(-380.009, -0.491)` | **`10.029`** | **East** (`90.9°`) | **SE 1959 Red-Brick Wing — East Waldron St Facade (`Z_eave = 8.80 m`):** Polychrome red/clinker brick, corner quoins at `V00`, **3 × 2 shuttered Georgian window bays** (`S04, S05, S11`). |

---

## 3. Measured 2018 3DEP LiDAR Heights, Roof Topology & Vertical Datums

### 3.1 Surrounding Site Slope & `SP_Ground` Modeling Constraint (`S03`, Measured)
- **Dataset & CRS:** USGS / Indiana Statewide 3DEP QL2 LiDAR tile `in2018_29951885_12.copc.laz`, acquired **2018-04-20**, native compound CRS `EPSG:2966` (`NAD83(HARN) / Indiana West (ftUS)`) + `NAVD88 height - Geoid12B (ftUS)` (`1 ftUS = 0.3048006096 m`), `26,324` cropped local points (`1,935` inside `1.5 m` building buffer).
- **Measured Class-2 Bare-Earth Grades Around the Parcel:**
  - **East — N. Waldron Street sidewalk (`X = -372..-362 m`, `n = 378`):** **`188.714 m` NAVD88 (`619.14 ftUS`)** (`Adopted Reference Datum Z = 0.000 m`).
  - **South — W. 3rd Street sidewalk (`Y = -14..-3 m`, `n = 406`):** **`189.110 m` NAVD88 (`+0.40 m`)**.
  - **West — Rear service alley (`X = -413..-403.5 m`, `n = 414`):** **`190.211 m` NAVD88 (`+1.50 m`)**.
  - **North — Private parking lot (`Y = 30..43 m`, `n = 482`):** **`190.426 m` NAVD88 (`+1.71 m`)**.
- **Critical `sp_render.py` Ground Constraint (`AGENT_BRIEF.md` sections 1.5 & 1.6):**
  - Because `sp_render.py` places `SP_Ground` horizontally at `min_z` of `Asset_<id>`, **all model geometry must satisfy `min_z = 0.000 m`** (corresponding to `188.714 m` NAVD88 at the East Waldron Street front walk, where the 6-riser front steps begin at `Z = 0.00 m` and rise to the `Z = +1.02 m` East patio). Carry all brick walls cleanly down to `Z = 0.00 m` so no wall floats above `SP_Ground` on any elevation, while keeping L1 (`Z_slab = 1.02 m`) and L2 (`Z_slab = 4.85 m`) at their true architectural elevations!

### 3.2 Complete 3D Roof, Dormer, Chimney & Patio Schedule (`S01–S06`, Measured)

| Roof / Mass Element | Campus XY Span (`X`, `Y` m) | Base / Eave `Z` (`m`) | Top / Ridge `Z` (`m`) | Fitted Slope & Material | Basis & Precision |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **1. Central Flat EPDM Roof Deck** | `X = -395.60 .. -385.85` (`9.75 m` W)<br>`Y = 5.75 .. 23.25` (`17.50 m` L) | **`10.75`** (membrane) | **`10.94`** (perimeter metal curb rim) | `2.4°` gentle East drain (`10.90` W to `10.62` E); **matte black EPDM (`#242629`)** + flashed curb | **Measured** (`S03` `n = 298`, `RMSE = 0.022 m` + `S01, S04`; `±0.03 m`). |
| **2. 1959 Wings Hip Slopes (`E, S-east, N-east`)** | `X = -395.60 .. -379.12` (`+0.45 m` boxed eave overhang beyond `E13, E04, E00-E, E03-E`) | **`8.80`** at wall (`8.65` outer fascia bottom) | **`10.75–10.94`** (at central deck curb) | **`18.4°`** East (`3.99:12`, `RMSE 0.086 m`, `n=153`), **`19.5°`** South (`4.25:12`, `n=104`); **warm brown asphalt architectural shingles (`#5C4942`)** | **Measured** (`S03` + `S04, S05`; `45°` hip ridges from `V00` & `V04` to SE & NE deck corners; `±0.06 m`). |
| **3. 1990 West Addition Hip Slopes (`W, S-west, N-west`)** | `X = -402.90 .. -395.60` (`+0.45 m` boxed eave overhang beyond `E01–E02, E00-W, E03-W`) | **`8.06`** at wall (`7.87` outer fascia bottom; **`-0.74 m` step!**) | **`10.75–10.94`** (at `X = -395.60` deck curb) | **`22.83°`** West (`5.05:12`, `RMSE 0.020 m`, `n=176`), **`22.88°`** North (`5.06:12`, `RMSE 0.020 m`, `n=91`); **matching brown shingles** | **Measured** (`S03` + `S04, S05`; `±0.03 m`). |
| **4. SW & NW Asymmetric Cross-Gables** | Centered at **`X = -395.55 m`** (span `X = -399.5 .. -392.8 m`) on **South (`Y = -0.8..4.5`)** & **North (`Y = 24.5..29.6`)** | `8.06` (W rake) / `8.80` (E rake) | **`10.93`** (SW peak)<br>**`10.85`** (NW peak) | N–S gable ridges projecting to South/North wall planes; **white horizontal-slat triangular louver vent** (`~2.4 m` W × `1.25 m` H) + patina apron | **Measured** (`S01, S03, S04, S05`; `±0.06 m`). |
| **5. East Curved Barrel / Eyebrow Dormer (`E09`)** | `X = -383.05 .. -379.55` (`3.50 m` E–W; `+0.30 m` front hood overhang), `Y = 12.55 .. 15.85` (`3.30 m` W) | **`8.45`** (springline at eaves) | **`9.83`** (horizontal barrel crown) | Semicircular barrel vault (`R ≈ 1.65 m`), **matte charcoal-black standing-seam metal** (`5` transverse seams) intersecting East hip at `X = -383.05 m` | **Measured** (`S03` `n=38`, intersection residual `0.003 m` + `S04–S07`; `±0.05 m`). |
| **6. Twin Symmetrical Red-Brick Chimneys** | • **NE Chimney:** `(-385.10, 22.60)`<br>• **SE Chimney:** `(-385.10, 3.52)`<br>Each `0.95 m` (N–S) × `0.75 m` (E–W) | Emerges through hip at `~10.4 m` | **NE: `12.41`** (`11.85` masonry + clay pot)<br>**SE: `11.66`** (`11.35` masonry + clay pot) | Polychrome red brick shaft, stepped brick corbel necking, **precast limestone cap (`0.14 m` H)**, and single orange-terracotta cylindrical flue pot (`Ø 0.28 m`) | **Measured** (`S01, S03, S04, S05`; `±0.08 m`). |
| **7. `2×2` White Dome Skylights & Deck Vents** | **`(-393.0, 9.7)`**, **`(-388.2, 9.8)`**, **`(-393.2, 17.1)`**, **`(-388.2, 17.1)`** + 3 small central vents along `X ≈ -390.7` | `10.75` (deck) | **`11.18`** (`+0.43 m` curb + white acrylic dome) | Square galvanized metal curbs (`0.85 × 0.85 × 0.22 m`) topped by **translucent white domed skylights** (`0.21 m` rise) | **Measured** (`S01, S02, S03, S04, S05`; `±0.08 m`). |
| **8. East Raised Front Patio & Central Steps** | Patio: `X = -379.85 .. -371.00`, `Y = 9.50 .. 19.00` (`8.85 × 9.50 m`)<br>Steps: `X = -371.00 .. -369.10`, `Y = 13.10 .. 15.30` | `0.00` (Waldron sidewalk) | Deck **`1.02`**<br>Wall cap **`1.68`** | Poured light-tan concrete patio (`Z = 1.02 m`), **polychrome red-brick retaining walls** (`0.30 m` thick, `Z = 0.00..1.57 m`) + **light-gray precast concrete coping (`Z = 1.57..1.68 m`)**, **6 concrete risers (`2.20 m` W)** + black steel pipe handrails | **Measured** (`S01, S03` `n=131`, `S04–S08, S12`; `±0.05 m`). |
| **9. West Rear Service Canopy & L-Shaped ADA Ramp** | Canopy: `X = -405.4 .. -402.2`, `Y = 10.0 .. 11.6`<br>Ramp: `X = -404.8 .. -402.1`, `Y = 11.6 .. 19.8` | Base `0.00` (`1.50` real alley) | Landing **`1.02–1.50`**<br>Canopy **`2.85`** | Low-slope hipped/shed rear service hood + poured concrete ramp & landing with metal pipe guardrails | **Measured** (`S01, S03, S10`; `±0.15 m`). |

---

## 4. Per-Face & Per-Floor Opening Schedules

### Vertical Story, Slab & Sill/Head Datums (Above `Z = 0.000 m = 188.714 m` NAVD88)
Cross-calibrated from LiDAR eave/patio/dormer heights (`S03`), frontal `2744 × 3662` pavilion brick/stone coursing (`S06`), and `2580 × 1720` elevated SE imagery (`S04, S05`):
- **Reference Ground (`SP_Ground`):** `Z = 0.00 m`
- **Basement Daylight Windows (`E04`, `E13`, `E00`):** `Z = 0.25 .. 0.85 m` (`0.90 m` W × `0.60 m` H white-framed 2-lite hopper windows)
- **Floor 1 Interior Slab (`L1`) & East Front Patio Deck:** **`Z = 1.02 m`** *(doors on `E07, E09, E11` step directly off `Z = 1.02 m` patio!)*
- **1959 Wings (`E13, E04, E00-East`) L1 Window Unit:** Rowlock brick sill **`Z = 1.48 m`** · White 2-panel wood spandrel apron **`Z = 1.55 .. 2.12 m`** · Glazed `8-over-8` sash **`Z = 2.12 .. 3.92 m`** (`1.80 m` sash H; **`2.37 m` total shuttered unit H `1.55..3.92 m`**, `1.22 m` sash W flanked by `2 × 0.38 m` white 2-panel shutters = `1.98 m` overall bay width!)
- **Central Stucco Pavilion (`E07, E09, E11`) L1 Door + Transom + Keystone Entablature:** Door **`Z = 1.02 .. 3.12 m`** (`2.10 m` H) · Bevelled leaded glass transom **`Z = 3.20 .. 3.82 m`** (`0.62 m` H) · Projecting white molded entablature + central keystone **`Z = 3.82 .. 4.14 m`**
- **Floor 2 Interior Slab (`L2`):** **`Z = 4.85 m`** *(sits safely inside `3.92..5.80 m` spandrel on all faces — zero window intersection!)*
- **1959 Wings (`E13, E04, E00-East`) L2 Window Unit:** Rowlock brick sill **`Z = 5.75 m`** · Glazed `8-over-8` (`or 6-over-6`) sash **`Z = 5.82 .. 7.52 m`** (`1.70 m` H × `1.22 m` W, flanked by `2 × 0.38 m × 1.70 m` white 2-panel shutters; **no wood apron below L2**) · Brick frieze + white molded cornice/soffit **`Z = 8.48 .. 8.80 m`**
- **1990 West Addition (`E00-West, E01–E02, E03-West`) Windows (`Z_eave = 8.06 m`):**
  - **L1:** Sill/apron **`Z = 1.85 .. 3.65 m`** (`0.88 m` W, `6-over-6` white sash, **no shutters**; leftmost bay on `E00` has a `0.50 m` white lower panel `1.85..2.35 m` + sash `2.35..3.65 m`)
  - **L2:** Sill **`Z = 5.45 m`**, head **`Z = 6.95 m`** (`0.88 m` W × `1.50 m` H `6-over-6` white sash, **no shutters**, `1.11 m` below `8.06 m` eave)
- **Attic Floor / Ceiling Slab (`L3`):** **`Z = 8.05 m`** *(below barrel dormer arched fanlight sill at `Z = 8.38 m`!)*

### 4.1 East Principal Facade (`Edges E13, E12..E06, E05..E04`, `29.50 m` Total N–S, Facing N. Waldron St) — **Verified (`S04–S09, S11, S12`)**

1. **Southeast 1959 Red-Brick Wing (`Edge E13`, `10.029 m` S-to-N from `V00(-380.01, -0.49)` to `V13(-379.86, 9.54)`):**
   - **Outer SE Corner (`V00`, `s = 0.00..0.38 m`):** Staggered red-brick Georgian quoins (`alternating 0.38 m / 0.24 m widths × 5-course 0.34 m blocks, +0.025 m proud`, `S12`).
   - **3 Identical Shuttered Georgian Window Bays (`Bays E13-1, E13-2, E13-3`, centered at `s = 2.05, 5.15, 8.25 m` north of `V00`, i.e. `Y = +1.56, +4.66, +7.76 m` along `X ≈ -379.93 m`):**
     - **L1 (`Z = 1.55 .. 3.92 m`):** `1.22 m` W `8-over-8` white sash (`Z = 2.12..3.92 m`) over `0.57 m` tall white 2-panel wood spandrel apron (`Z = 1.55..2.12 m`) + rowlock brick sill (`1.48..1.55 m`), flanked by `0.38 m` W white 2-panel Georgian shutters.
     - **L2 (`Z = 5.82 .. 7.52 m`):** `1.22 m` W `8-over-8` white sash + rowlock sill (`5.75..5.82 m`), flanked by `0.38 m` W white 2-panel shutters.
   - **Inner Corner (`V13`, `Y = 9.54 m`):** Full-height dark-bronze square rainwater downspout (`0.09 × 0.09 m`).

2. **Central c. 1994–1999 Neo-Georgian Stucco Entrance Pavilion (`Edges E12–E06`, `9.40 m` S-to-N from `Y = 9.54` to `18.94 m`, Smooth Taupe-Greige Stucco):**
   - **South Recessed Bay (`Edge E11`, `Y = 9.54 .. 12.63 m`, `3.088 m` W at `X = -380.47 m`, centered at `Y = 11.09 m`):**
     - **L1 (`Z = 1.02 .. 4.14 m`):** Single white 2-panel/glazed Georgian door (`1.02 m` W × `2.10 m` H) + `0.12 m` jamb pilasters + bevelled leaded transom (`1.02 × 0.62 m`) + projecting white keystone entablature (`1.48 m` W × `0.32 m` H, `Z = 3.82..4.14 m`).
     - **L2 (`Z = 6.20 .. 7.72 m`):** Single narrow **`3 cols × 4 rows` (`6-over-6`)** white sash window (`0.90 m` W × `1.52 m` H) with projecting stucco sill (`Z = 6.13..6.20 m`), no shutters (`S06`).
   - **Center Projecting Entrance Tower (`Edge E09`, `Y = 12.62 .. 15.79 m`, `3.170 m` W at `X = -379.88 m`, `+0.55 m` proud, centered at `Y = 14.21 m`):**
     - **L1 (`Z = 1.02 .. 4.22 m`):** Symmetrical **white glazed double entry doors** (`1.84 m` clear W × `2.10 m` H) framed by `0.15 m` fluted/molded white pilasters, wide **3-arch bevelled/etched leaded glass rectangular transom** (`1.84 × 0.65 m`, `Z = 3.20..3.85 m`), and **projecting white classical entablature with tapered center keystone** (`2.36 m` W × `0.37 m` H, `Z = 3.85..4.22 m`). Flanked at `Y = 13.02 m` & `15.40 m`, `Z = 2.55..3.05 m` by **two black hexagonal/tapered coach wall lanterns** (`0.24 m` W × `0.50 m` H, `S06, S08`).
     - **Spandrel Insignia & Floodlight (`Z = 4.55 .. 5.75 m`):** Compact matte-black rectangular wall floodlight (`0.32 × 0.14 m`) centered at `Z = 4.65 m`; above it at **`Z = 5.05 .. 5.72 m`**, **large 3D brushed-brass/gold Greek letters `Δ` (left, `0.62 m` W × `0.62 m` H) and `Γ` (right, `0.52 m` W × `0.62 m` H, staggered `-0.12 m` lower per `S06, S07`!)**, `0.06 m` thick.
     - **L2 (`Z = 6.20 .. 7.72 m`):** Wide **3-part white window (`1.76 m` W × `1.52 m` H)** divided by two `0.06 m` mullions into 3 equal vertical casement/fixed lites (`0.54 m` each) over a projecting stucco sill (`S06`).
     - **Barrel Dormer Lunette (`Z = 8.38 .. 9.52 m`):** **Semi-elliptical / semicircular arched fanlight window** (`1.90 m` base W × `1.14 m` H) with white curved arch molding and decorative etched glass, set inside the `Z_apex = 9.83 m` black standing-seam barrel dormer (`S05, S06`).
   - **North Recessed Bay (`Edge E07`, `Y = 15.80 .. 18.94 m`, `3.146 m` W at `X = -380.38 m`, centered at `Y = 17.37 m`):**
     - Exact mirror of `E11`: L1 single white door + leaded transom + keystone entablature (`Z = 1.02..4.14 m`, black wall mailbox beside right jamb in `S08`); L2 narrow `3×4` white sash window (`0.90 × 1.52 m`, `Z = 6.20..7.72 m`).

3. **Northeast 1959 Red-Brick Wing (`Edges E05–E04`, `10.065 m` S-to-N from `V06(-379.72, 18.94)` to `V04(-379.57, 29.00)`):**
   - Exact symmetrical mirror of `E13`: dark-bronze downspout at `V06` (`Y = 18.94 m`), **3 identical shuttered Georgian window bays (`E04-1, E04-2, E04-3` centered at `Y = 20.80, 23.90, 27.00 m` along `X ≈ -379.65 m`)** on L1 (`Z = 1.55..3.92 m` with white wood spandrel aprons) and L2 (`Z = 5.82..7.52 m`), white-framed basement window (`0.90 × 0.60 m`, `Z = 0.28..0.88 m`) below `E04-2`/`E04-3` (`S07`), and staggered red-brick corner quoins at `V04`.

### 4.2 South Facade (`Edge E00`, `22.435 m` W-to-E from `V01(-402.44, -0.16)` to `V00(-380.01, -0.49)`, Facing W. 3rd St) — **Verified (`S01, S04, S05, S10, S11, S12`)**
Horizontal coordinate `s` measured **West-to-East** from SW corner `V01` (`s = 0.00 m`) to SE corner `V00` (`s = 22.435 m`):
1. **1989–1990 West Brick Addition Zone (`s = 0.00 .. 9.60 m`, `X = -402.44 .. -392.84 m`, Lower Eave `Z = 8.06 m`, ZERO Shutters):**
   - **`s = 2.20 m` (`X = -400.24 m`):**
     - **L1 (`Z = 1.85 .. 3.65 m`):** `0.88 m` W white `6-over-6` sash (`2.35..3.65 m`) over `0.50 m` white lower wood apron panel (`1.85..2.35 m`), no shutters (`S05` `u = 1329`).
     - **L2 (`Z = 5.45 .. 6.95 m`):** `0.88 m` W × `1.50 m` H white `6-over-6` sash + rowlock sill, no shutters (`S05` `u = 1328`).
   - **`s = 5.55 m` & `s = 7.05 m` (`X = -396.89` & `-395.39 m`):**
     - **L1 (`Z = 1.95 .. 3.55 m`):** **2 closely-spaced unshuttered white `6-over-6` windows** (`0.88 m` W × `1.60 m` H each, `0.62 m` brick pier between them, `S05` `u = 1355, 1368`).
     - **L2 (`Z = 5.45 .. 6.95 m`):** Single centered `0.88 × 1.50 m` unshuttered white `6-over-6` sash at **`s = 6.30 m`** (`X = -396.14 m`, `S05` `u = 1370`).
   - **SW Asymmetric Cross-Gable (`s = 4.10 .. 9.60 m`, Peak `X = -395.55 m`, `Z = 10.93 m`):**
     - Triangular white horizontal-slat louver vent (`2.40 m` base W × `1.25 m` H, `Z = 8.35..9.60 m`, `10` louver slats + copper/green sill flashing, `S05` `u = 1383..1443`).
   - **Masonry Phase Seam (`s = 9.60 m`, `X = -392.84 m`):** Full-height dark-bronze downspout + `+0.74 m` eave step up to `Z = 8.80 m` (`S05` `u = 1390`).
   - **Ground Mechanical Units (`s = 3.5, 6.2, 8.6, 15.8 m`):** 4 compact gray exterior AC condenser cubes (`~0.85 × 0.85 × 0.85 m` on concrete pads along base, `S01, S05, S10`).
2. **1959 Original South Brick Wing Zone (`s = 9.60 .. 22.435 m`, `X = -392.84 .. -380.01 m`, `12.84 m` W, Upper Eave `Z = 8.80 m`):**
   - **3 Symmetrical Shuttered Georgian Bays (`s = 11.40, 15.65, 19.90 m`, i.e. `X = -391.04, -386.79, -382.54 m`):**
     - Verified by left-edge shutter peek at `s = 11.4 m` (`S05` `u = 1408`), 2023 off-nadir South strip (`S10`), and archival pre-spruce South-wing photography (`S11, S12`): each bay carries the standard `1.22 m` W `8-over-8` white sash + `2 × 0.38 m` white 2-panel shutters on L1 (`Z = 1.55..3.92 m`, with white 2-panel wood spandrel apron) and L2 (`Z = 5.82..7.52 m`), plus staggered brick corner quoins at `V00` (`s = 22.05..22.44 m`). **ZERO doors and ZERO porches exist on `Edge E00`.**

### 4.3 West Rear Alley Facade (`Edges E01–E02`, `29.492 m` S-to-N from `V01(-402.44, -0.16)` to `V03(-402.00, 29.33)`) — **Partially Verified (`S01, S03, S10`)**
Horizontal coordinate `s` measured **South-to-North** from SW corner `V01` (`s = 0.00 m`) to NW corner `V03` (`s = 29.49 m`) along the `1989–1990` West addition wall (`Z_eave = 8.06 m`, polychrome red brick, **unshuttered** white-framed windows matching `E00-West`):
- **Floor 2 (`L2`, `Z = 5.45 .. 6.95 m`) — Measured directly off `IGIO 2013` 3-inch West-lean strip (`S10`, `±0.20 m`):**
  - **`s = 2.8 m`** (`Y = 2.6 m`): single `0.88 × 1.50 m` sash
  - **`s = 5.2 m` & `s = 6.3 m`** (`Y = 5.0, 6.1 m`): paired twin `0.88 × 1.50 m` sashes
  - **`s = 9.0 m`** (`Y = 8.8 m`): single `0.88 × 1.50 m` sash
  - **`s = 13.6 m`** (`Y = 13.4 m`, over rear entry landing): wider double/paired window (`1.55 × 1.50 m`)
  - **`s = 16.0 m`** (`Y = 15.8 m`): single `0.88 × 1.50 m` sash
  - **`s = 18.2 m`** (`Y = 18.0 m`): single `0.88 × 1.50 m` sash
  - **`s = 21.0 m`** (`Y = 20.8 m`): single `0.88 × 1.50 m` sash
  - **`s = 23.7 m` & `s = 24.8 m`** (`Y = 23.5, 24.6 m`): paired twin `0.88 × 1.50 m` sashes
  - **`s = 27.1 m`** (`Y = 26.9 m`): single `0.88 × 1.50 m` sash (`11` sashes in `9` bay groups).
- **Floor 1 (`L1`) & Attached West Rear Service Entry / ADA Ramp (`S01, S03, S10`):**
  - **Service Entry Vestibule / Canopy (`s = 10.2 .. 11.8 m`, `Y = 10.0 .. 11.6 m`):** White rear service door at `Z = 1.50..3.60 m` sheltered by a low-pitched brown-shingle/dark-metal hood (`Z_roof = 2.65..3.15 m` in `S03`, projecting `~2.4–3.2 m` west) with short south steps and an **L-shaped poured-concrete ADA ramp (`Y = 11.6 .. 19.8 m`, `1.35 m` W + dark metal pipe guardrails)** descending north along the West wall (`S01, S10`).
  - Outside `s = 9.8 .. 19.8 m`, align L1 `0.88 × 1.60 m` white `6-over-6` windows (`Z = 2.05 .. 3.65 m`, above the `+1.50 m` real West alley grade) beneath the corresponding L2 bays (`s = 2.8, 5.2, 6.3, 9.0, 21.0, 23.7, 24.8, 27.1 m`; labeled **module-aligned L1 estimate** where ramp/car shadows partially obscure sills in `S10`).

### 4.4 North Parking-Lot Facade (`Edge E03`, `22.432 m` W-to-E from `V03(-402.00, 29.33)` to `V04(-379.57, 29.00)`) — **Constrained Massing / Estimated Fenestration (`S01, S02, S03, S11`)**
- **Measured Massing & Roof Constraints (`S01, S03`):**
  - Western `6.73 m` (`X = -402.00 .. -395.27 m`) is the **1990 West Addition** (`Z_eave = 8.00 m`); Eastern `15.70 m` (`X = -395.27 .. -379.57 m`) is the **1959 North Brick Wing** (`Z_eave = 8.75 m`), joined at **`X = -395.27 m`** by the **NW Asymmetric Cross-Gable (`apex Z = 10.85 m`)** with matching white horizontal-slat triangular louver vent (`S01, S03`). Two ground mechanical pads sit at `X ≈ -399.5, -396.5 m` (`S01`).
- **Fenestration (Explicit Ground-Photo Gap — Symmetrical Architectural Estimate):**
  - Because `Edge E03` faces a narrow dead-end private parking aisle in permanent north shadow with zero public street views, apply the **exact mirrored two-zone rhythm of `Edge E00`**: `2` unshuttered `6-over-6` bays (`X ≈ -399.8, -396.2 m`) on L1/L2 of the 1990 West zone, and `3` shuttered Georgian `8-over-8` bays (`X ≈ -391.0, -386.8, -382.5 m`) on L1/L2 of the 1959 East zone, with staggered red-brick quoins at NE corner `V04`. Do **not** invent unverified North doors or porches.

---

## 5. Signature Architectural Details, Profiles & Depths (`S04–S09, S12`)

1. **Curved Barrel / Eyebrow Dormer & Semi-Elliptical Fanlight (`Edge E09`, `S05, S06`):**
   - Semicircular barrel vault (`outer width 3.30 m`, `radius ~1.65 m`, `springline Z = 8.45 m`, `crown Z = 9.83 m`) projecting `0.30 m` east of `E09` (`front arch fascia 0.18 m thick in dark charcoal metal`) and extending `3.45 m` west (`X = -379.58 -> -383.05 m`) with `5` transverse standing-seam ribs to intersect the `18.4°` shingle hip slope. Recessed `0.22 m` inside the arch sits the white-trimmed semi-elliptical leaded fanlight (`1.90 m` W × `1.14 m` H).
2. **Neo-Georgian Stucco Pavilion Relief & Keystone Entablatures (`Edges E06–E12`, `S06, S08`):**
   - Smooth EIFS/stucco wall (`#B3ABA0`) articulated by `0.025 m` incised horizontal floor-band joints (`at Z = 4.95 m`) and vertical pilaster margin grooves (`0.32 m` wide along outer jambs).
   - Over all three L1 entrances (`E11, E09, E07`), model the **projecting white classical entablatures (`+0.14 m` proud, `0.32–0.37 m` H)** with molded crown/dentil profiles and a **raised central tapered keystone (`+0.18 m` proud, `0.22 m` W × `0.38 m` H)** (`S06, S08`).
3. **1959 Georgian Window + Wood Spandrel Apron + Shutter Assembly (`S05, S07, S09, S12`):**
   - Glazing recessed `0.10 m` inside brick masonry openings; `8-over-8` (`4 cols × 2 rows` per sash) white muntin grid (`0.024 m` bars) + `0.05 m` meeting rail.
   - Under every **L1** window on the 1959 wings (`E13, E04, E00-East`), model the signature **recessed white 2-panel wood spandrel apron (`1.22 m` W × `0.57 m` H, `Z = 1.55..2.12 m`, recessed `0.06 m` inside brick jambs)** resting on a `0.07 m` projecting red-brick rowlock sill (`Z = 1.48..1.55 m`), so the flanking **white 2-panel shutters (`0.38 m` W × `2.37 m` H, `+0.03 m` proud of brick)** span the full combined height of sash + wood apron (`S09, S12`)!
4. **East Raised Brick Patio, `"303"` Limestone Plaque & Central Steps (`S04, S06, S08, S12`):**
   - Red-brick perimeter wall (`0.30 m` thick, `Z = 0.00..1.57 m`) + `0.11 m` overhanging light-gray precast concrete coping (`Z = 1.57..1.68 m`), broken at center East (`Y = 13.10..15.30 m`) for **6 concrete treads (`X = -371.00..-369.10 m`)** with two black `0.04 m` tubular steel handrails (`Z = +0.88 m` above nosings).
   - Inset flush into the East face of the South cheek wall (`X = -371.00 m, Y = 11.40..12.60 m, Z = 0.72..1.34 m`) is the **`1.15 m` W × `0.62 m` H buff Indiana limestone address plaque** with V-carved serif numerals **`"3 0 3"`** (`S06, S12`).

---

## 6. Multi-View Material & Color Comparison (Photographic Estimates — 2020–2026 Target)

Cross-checked across winter overcast neutral daylight (`S06`), crisp summer sun (`S04, S05`), open porch shade (`S08`), close flash/dusk brick detail (`S09`), and 2005–2023 leaf-off orthophotos (`S01, S02`). *(Photographic PBR shader estimates, not colorimetric measurements.)*

| Architectural Element | Material, Bond & Scale | Est. sRGB Hex | Blender Linear RGB | Roughness / Metallic | Supporting Sources & Daylight Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Primary Wall & Patio Brick** | Polychrome Georgian red-crimson face brick (`0.203 × 0.057 m` + `0.010 m` **crisp off-white mortar `#E8E3D9`** = `0.067 m` course) with **`~12%` dark purple-charcoal clinker headers (`#3B2D30`)** | `#9B473B` (base)<br>`#3B2D30` (clinker) | `(0.33, 0.063, 0.043)`<br>`(0.044, 0.025, 0.029)` | `R = 0.85, M = 0.00` | `S06` overcast (`#8E4237`), `S04/S05` direct sun (`#A85242`), `S09` close bond & clinker distribution. |
| **Central Pavilion EIFS / Stucco (`E06–E12`)** | Smooth matte warm taupe / limestone-greige architectural stucco | `#B3ABA0` | `(0.45, 0.40, 0.35)` | `R = 0.76, M = 0.00` | `S06` neutral overcast (`#ACA396`) & `S08` shade (`#BBB6B0`); reads warmer `#C4B094` in golden `S07`. |
| **Georgian Trim, Shutters, Doors & Cornice** | Painted semi-matte Colonial warm white wood/composite | `#EDEBE6` | `(0.85, 0.83, 0.79)` | `R = 0.48, M = 0.00` | `S04, S05, S06, S08, S09`. |
| **Sloped Hip & Cross-Gable Shingles** | Medium-dark weathered warm brown architectural asphalt shingles (`~0.14 m` tab exposure) | `#5C4942` | `(0.107, 0.065, 0.053)` | `R = 0.86, M = 0.00` | `S01, S02, S04, S05` (consistent across 2005–2023). |
| **Barrel Dormer Roof & Flat EPDM Deck** | Barrel dormer: matte charcoal-black standing-seam metal (`R=0.52, M=0.25`); Deck: matte black EPDM (`R=0.84, M=0.00`) | `#242629` | `(0.018, 0.019, 0.022)` | `R = 0.52–0.84` | `S01, S04, S05, S06`. |
| **Patio Coping, `"303"` Plaque & Steps** | Coping/steps: weathered light-gray precast concrete (`#A6A198`); `"303"` plaque & chimney caps: warm buff Indiana limestone (`#CCC3B2`) | `#A6A198` / `#CCC3B2` | `(0.38, 0.35, 0.31)` / `(0.60, 0.54, 0.44)` | `R = 0.78, M = 0.00` | `S04, S06, S08, S12`. |
| **Raised `Δ Γ` Letters (`E09`)** | Brushed satin gold / warm brass 3D letters | `#CBB47A` | `(0.59, 0.46, 0.20)` | `R = 0.32, M = 0.85` | `S05, S06`. |
| **Gutters, Downspouts & Coach Lanterns** | Dark bronze / matte black painted aluminum & iron | `#22201F` | `(0.016, 0.014, 0.014)` | `R = 0.45, M = 0.40` | `S05, S06, S07, S08`. |
| **Window Glazing & Interior Blinds** | Clear/neutral dark-reflective glass (`IOR 1.50, R = 0.06`, partial transmission) backed by **white horizontal mini-blinds (`#E6E4DF`)** | `#232B30` (glass) | `(0.017, 0.024, 0.028)` | `R = 0.06` | `S05, S06, S09, S14` (prevents black-void defects). |

---

## 7. Evidence-Led Construction Brief & Interior Companion (`interior_layout.md`)

1. **Preserve asset contract & footprint (`AGENT_BRIEF.md` sections 1.6 & 5):**
   - Keep `Asset_massing_house_301840872_582df9d` in **campus world coordinates** (`placement_origin_xy_m = null`), create `AssetRoot` at `(0, 0, 0)` identity transform parenting all objects, and enforce **`min_z = 0.000 m`** across every mesh.
   - Trace the exact 14-vertex `FID 783` wall base (`X = [-402.442, -379.573] m, Y = [-0.491, 29.332] m`), removing both the buggy `+6.0 m` East cantilevered gable overhang (`X = -373.56 m`) and the erroneous South porch (`Y = -4.23 m`). Note: existing manifest `bounds_world_m` extends to `X = -373.56 m` on the East, so the real East patio + steps (`X = -379.85 .. -369.10 m`) and compact West rear entry/ramp (`keep X >= -404.8 m`) fit cleanly while vastly improving footprint fidelity; record exact updated bounds in `TODO_handoff.md`.
2. **Model the 3 architectural facade families accurately (never one uniform grid):**
   - **1959 Red-Brick Georgian Wings (`E13`, `E04–E05`, `E00-East`, `E03-East`):** `Z_eave = 8.80 m`, polychrome red+clinker brick to grade, staggered corner quoins, `8-over-8` white sash + white 2-panel shutters, and recessed white 2-panel wood spandrel aprons under every L1 sash.
   - **c. 1994–1999 Neo-Georgian Stucco Central Pavilion (`E06–E12`):** Smooth warm-greige stucco, `0.55 m` projecting `E09` tower, curved black standing-seam barrel dormer (`Z_apex = 9.83 m`) + arched fanlight, 3-part L2 window, gold `Δ Γ`, floodlight, 3 keystone-entablature doors with leaded transoms, and twin coach lanterns.
   - **1989–1990 West Brick Addition (`E00-West`, `E01–E02`, `E03-West`):** Lower `Z_eave = 8.06 m` (`-0.74 m` step!), unshuttered `6-over-6` white windows, SW & NW white-louvered asymmetric cross-gables (`X = -395.55 m`, `peaks 10.93 / 10.85 m`), and West rear canopy + ADA ramp.
3. **Complete Multi-Level Interior & Through-Glazing Specification (see [`interior_layout.md`](interior_layout.md) & `S17`–`S24`):**
   - Follow [`interior_layout.md`](interior_layout.md) in full (`AGENT_BRIEF.md` §1.5): place floor slabs at **`Z = +1.02 m` (`L1`), `Z = +4.85 m` (`L2`), and `Z = +8.05 m` (`L3`)** (`zero window/transom cuts`), build the calibrated `L1` Grand East Foyer (`101`, warm chandelier behind `E09` transom), two-bay Formal Banquet Dining Hall (`102`, twin 12-light chandeliers, structural pilasters, driftwood plank wall, `16-lite` French doors), SE Formal Living Room & Hearth (`103`), Commercial Kitchen (`104`) & Honey-Oak Kitchenette (`105`), `L2` 3–5 woman Study/Dressing Suites (`201–225`, window desks + 1 daybed/room + white mini-blinds), and `L3` `"Cold Air"` 80-bed double-bunk dormitory (`301`, cherry hardwood + ~40 oak bunks + blackout curtains), while omitting the below-grade Basement (`"The Bum"` & `"Binder Room"`, `S19`) below `Z = 0.00 m` per `sp_render.py` ground constraint (`back Z = 0.25..0.85 m` basement hoppers with `Z >= +0.02 m` interior shadowboxes).

---

## 8. Explicit Gap & Source Conflict Register

| ID | Affected Face / Feature | Why Unresolved & Sources Tried | Modeling Handling & Impact |
| :--- | :--- | :--- | :--- |
| **G1** | **North Parking-Lot Facade (`Edge E03`, `22.43 m`) Window Count & Ground Openings** | Faces a narrow private dead-end parking aisle (`Y = 30..42 m`) in deep north shadow; checked IGIO 2005–2023 orthos, Kartaview (`0` photos), Wikimedia, Flickr, Purdue e-Archives (`2,939` hits), and chapter blogs — no ground-level North photo exists. | Roof planes, `8.00 -> 8.75 m` eave step, and NW cross-gable (`10.85 m` at `X = -395.27 m`) are **measured** (`S01, S03`); apply the mirrored two-zone window module of `Edge E00` as a **labeled symmetrical estimate** without inventing unverified doors. |
| **G2** | **West Rear Facade (`Edges E01–E02`) Lower-Floor (`L1`) Sills & Rear Door Detail** | Upper `L2` 9-bay rhythm, canopy roof (`Z = 2.65–3.15 m`), and L-shaped ADA ramp are directly resolved in `IGIO 2013` (`S10`) & LiDAR (`S03`), but L1 bays behind the ramp/parked cars lack a close alley ground photo (`BIDC` dusk photo `S10` shows only dark silhouette). | Align L1 `6-over-6` unshuttered windows vertically under measured L2 bays outside the `Y = 10.0..19.8 m` canopy/ramp zone; model a clean white paneled service door under the `Y = 10.0..11.6 m` canopy (`labeled estimate`). |
| **G3** | **Purdue GIS `NUM_LEVELS = 1` & 1951 vs. 1959 Plan Conflict** | **RESOLVED:** `NUM_LEVELS = 1` is an undocumented placeholder on private Greek houses in `BuildingShapesZip4`; 1951 was the earlier clapboard house, Feb 1959 the U-shaped brick house (`S11`), 1989–90 the West addition (`S12`), and c. 1994–99 the East stucco courtyard infill (`S06, S12`). | Model **2 above-grade stories + barrel dormer/cross-gable attic** (`basement below grade omitted per sp_render.py ground constraint`). |
