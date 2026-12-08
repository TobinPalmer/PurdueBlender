# Pi Kappa Alpha (Pike, Beta Phi Chapter) — Second-Pass Exterior Research Dossier

- **Queue / README Rank:** 108 · **Stable ID:** `massing_house_301841252_e4f8f05` · **Model Owner:** Rossen
- **Mode:** `exterior_only` (addendum section C; brief sections 1.6, 1.7, 6)
- **Official Identity:** Beta Phi Chapter of Pi Kappa Alpha (`SOPKA`), Purdue Building `#6964`, ArcGIS `BuildingShapesZip4` Layer 0 **FID 790** (`2026-10-26` snapshot; live `FID 701`, `GlobalID {BA1D2CD1-CF6F-4B2F-93D7-98DAB0C875BD}`), OSM Way `301841252`, **629 N. University Street**, West Lafayette, IN 47906
- **Updated:** 2026-12-08 · **Status:** **Construction-ready exterior brief** (reconciles the GIS portico-overhang polygon, 1964–2026 roof/chimney/plaza/pediment chronology, 2018 3DEP QL2 LiDAR `5:12` side-gable plane fits at `0.023–0.027 m` RMSE with `7 mm` ridge closure, original 1964 Basement/First/Second Floor architectural plans from *The Shield & Diamond* March 1965, `3648×2736` East elevation brick-course metrology, 2013/2023 3-inch off-nadir West/South/North facade strips, and multi-view 2012–2024 close-ups).

Companion files: [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`audit/massing_house_301841252_e4f8f05/second_pass/reference_index.json`](../../../../audit/massing_house_301841252_e4f8f05/second_pass/reference_index.json).

---

## 1. Identity, Reference Date, Chronology & Site Boundaries

### 1.1 Architectural Chronology & Renovation History (`S01–S14`)
1. **1922 Charter & Earlier Houses (`S11, S12`):**
   - Originating from the local *Emanon Club* (Littleton & Columbia Streets), **Beta Phi Chapter of Pi Kappa Alpha** was chartered on **April 12, 1922** (`S11, S12`). From the mid-1920s until 1964, the chapter occupied `149 Andrew Place` (remodeled in 1949 after a 1944 third-floor fire).
2. **1962–1964 Purpose-Built Georgian / Greek Revival Chapter House at 629 University St (`S11, S12`):**
   - Beta Phi exchanged `149 Andrew Place` with the **Purdue Research Foundation** for three and one-half lots at the southwest corner of **W. Stadium Avenue and N. University Street**, signing contracts on **November 3, 1962**, breaking ground on **May 5, 1963**, and occupying the completed `$400,000`, **80-man, 3-story-plus-full-basement** masonry house in **September 1964** (*The Shield and Diamond*, Vol. 78, No. 3, March 1965, pp. 4–5, `S11, S12`). Note: Purdue GIS attributes `NUM_LEVELS = 1` and `CountOfFLO = 1` are unpopulated placeholders; the real building has **3 full above-grade stories (`F1, F2, F3`) plus a full basement**.
   - **Original 1964 state (`S12`):** Unchanged structural footprint and `11`-bay East / `13`-bay West window rhythm, **stepped `5:12` side-gable asphalt-shingle roof** (NOT hipped), rectangular masonry boiler/fireplace chimney on the West slope, smooth portico tympanum with a **circular 8-wedge roundel louver** (no frieze text), and simple entry portal without `"629"`.
3. **Post-1964 Exterior Updates — Reconciling Photo Epochs (`S01, S02, S04, S06, S08, S09`):**
   - **Pediment & Frieze (`by 1988–2012`, `S04, S06, S13`):** The 1964 circular pediment louver was covered with **white horizontal lap siding**, and **`"PI KAPPA ALPHA"`** dark garnet/bronze serif capitals were mounted across the vertical-grooved white portico frieze.
   - **Roof Shingles (`2005/2013 -> 2018 -> 2023`, `S01, S02`):** In `2005` and `2013` (`S01, S02`) — and in the chapter's undated pre-2018 `3648×2736` hero photo (`S04`, uploaded to WordPress in `2023-09`) — the roof had **light silver-gray 3-tab asphalt shingles** (NOT standing-seam metal). Between `2013` and `2018`, the house was re-roofed in **dark charcoal/weathered-wood architectural asphalt shingles** (`S01, S02`).
   - **Boiler Flue Conversion (`between 2018-04 and 2023-02`, `S01, S02, S03, S06`):** Following the `$1.2M–$1.5M` capital campaign for a **new high-efficiency boiler, fire sprinklers, and electrical overhaul** (`S06`, Feb 2012), the upper masonry chimney shaft above the West roof slope (`recorded at Z_max = 13.66 m in 2018 LiDAR S03 and 2005–2018 orthos S02`) was taken down below the roof plane and replaced at the exact same location (`X = -283.3 m, Y = 406.5 m`) by a **cylindrical galvanized metal boiler exhaust stack with rain cap** (`S01, S02`). The structural **exterior brick fireplace/chimney breast on the West wall (`F1–F3`)** remains part of the masonry shell (`S10, S11`).
   - **East Front Plaza & `"629"` Portal Numerals (`between 2018 and Oct 15, 2022`, `S01, S02, S08, S09`):** The older concrete front apron with red-brick border bands and giant inlaid `"Π Κ Α"` brick letters (`seen in S04, S06, and 2005–2018 orthos`) was replaced by **October 15, 2022 (`S08`)** with a **clean brushed light-gray poured-concrete front plaza** (`with sawcut control joints and full-width 2-riser street steps`), and **`"629"` black serif numerals** were added inside the lower entrance door pediment (`S08, S09`).
   - **Target modeling condition:** **Current standing 2022–2026 exterior** (`S01 [2023]`, `S08 [2022]`, `S09 [2024]`). Do NOT mix pre-2018 silver-gray shingles, the demolished upper brick chimney shaft, or the removed `"Π Κ Α"` brick-inlaid apron into the current model.

### 1.2 Site Context & Ownership Boundaries (`S01, S02`)
- **Immediate neighbors & streets (`S02`):**
  - **North (`Y > 432 m`):** **W. Stadium Avenue**, directly opposite **Lambert Fieldhouse (`LAMB`, `800 W. Stadium Ave`)**.
  - **Northeast / East (`X > -256 m`):** **N. University Street** and the Stadium/University intersection, directly opposite the **Neil Armstrong Hall of Engineering (`ARMS`, `701 W. Stadium Ave`)** plaza/statue (`NE`) and **Purdue University Student Health Center (`PUSH`, `601 Stadium Mall Dr`, `SE`)**.
  - **South (`Y < 372 m`):** Shared drive/lawn bordering **Alpha Gamma Rho (`SOAGR`, `607 University St`)**.
  - **West (`X < -286 m`):** Angled chapter asphalt parking lot (`~22 stalls`), bordering **Sigma Phi Epsilon (`SOSFE`, `690 Waldron St`)** and **Acacia (`SOA`, `608 Waldron St`)**.
- **Included in `Asset_massing_house_301841252_e4f8f05`:** Complete 3-story brick building shell, stepped `5:12` side-gable shingle roof, 4-column East Tuscan portico + cross-gable pediment, cylindrical West roof boiler flue, attached **East concrete porch (`Z = 0.78 m`), 2-riser porch steps, brushed concrete front plaza (`Z = 0.42 m`) & 2-riser street steps (`to Z = 0.00 m`)**, West exterior brick fireplace breast, West rear entry stoop & basement service stair (`curb/walls >= Z = 0.00 m`), and North low fenced HVAC condenser enclosure (`Y = 424.9..428.8 m`, optional compact mass within bounds).
- **Excluded site landscaping (per `AGENT_BRIEF.md` section 5):** Deciduous/evergreen lawn trees, foundation hedges, and movable maroon-and-gold wooden chapter benches (never include foliage that obscures facade bays in review renders).

---

## 2. Coordinate Frame & Complete 12-Vertex GIS Footprint (`FID 790`) Reconciliation

- **Coordinate system (`modular/manifest.json`):** `kind = "massing"`, `placement_origin_xy_m = null`, `placement_transform = "identity; object coordinates retained in campus world space"`. All geometry uses **campus world metres** (`+X` east, `+Y` north, `+Z` up above East University St sidewalk datum `Z = 0.000 m = 190.705 m NAVD88`), parented under an **`AssetRoot`** empty at `(0.0, 0.0, 0.0)` identity transform inside collection `Asset_massing_house_301841252_e4f8f05`.
- **WGS84 conversion:** `X = (lon + 86.9137) * 111412.84 * cos(radians(40.4274))`, `Y = (lat - 40.4274) * 111040.0`. Orthogonal building walls are rotated **`-0.19°` clockwise** (`az = 89.81°` for East-facing walls; virtually axis-aligned).

### 2.1 Critical Discovery: Portico Roof Overhang Inside `FID 790` (`S01, S04, S07, S08, S11`)
Both `Purdue GIS FID 790` (`537.67 m²`) and `OSM Way 301841252` (`544.73 m²`, Hausdorff `0.446 m`) were photogrammetrically traced from nadir aerial roof outlines (`S01`). Cross-checking `FID 790` against `S04, S06, S07, S08` and the 1964 architectural plans (`S11`) proves a critical distinction that the first-pass builder got wrong:
- **Outer North (`E00`) & South (`E08`) Recessed Wings (`X ≈ -274.25` to `-274.10 m`):** True structural brick wall line (`11.61–11.63 m` E–W building depth from West wall `E10` at `X ≈ -285.80 m`).
- **Intermediate North (`E02`) & South (`E06`) Steps (`X ≈ -272.99` to `-272.94 m`):** True structural brick wall steps **`+1.19 to +1.24 m` East** (`E01` & `E07`), widening the central `24.02 m` building block (`Y = 391.61 .. 415.63 m`) to **`12.83 m` E–W depth**.
- **Central `10.59 × 1.37 m` Projection (`E03–E04–E05`, `X = -271.62 .. -271.58 m`, `Y = 398.35 .. 408.94 m`):** **THIS IS NOT A BRICK WALL STEP — IT IS THE 4-COLUMN PORTICO PORCH DECK & PEDIMENT ROOF OVERHANG!** Every ground photograph (`S04, S06, S07, S08`) and both 1964 floor plans (`S11`) prove that the **East brick facade runs 100% FLUSH along `X ≈ -272.97 m` behind all 4 columns across the entire `24.02 m` central block (`7` window bays `E03–E09`)**, while the concrete porch deck (`X = -272.97 .. -271.58 m`) and portico pediment roof extend out to `E04` (`X = -271.60 m`).
- **Preserving `no_footprint_regression`:** Because the portico porch deck (`Z = 0.00..0.78 m`) and portico entablature/pediment (`Z = 9.75..11.45 m`) occupy `E03–E04–E05` (`X = -271.60 m`) while the structural brick walls occupy `E00, E01, E02, [collinear behind portico], E06, E07, E08, E09, E10, E11`, the evaluated 2D building footprint matches `FID 790` to the millimetre while eliminating the first-pass model's fictional windowless brick protrusion!

### 2.2 Complete 12-Edge `FID 790` Perimeter & Architectural Role Table (`Measured`)

| Edge | Start `->` End Vertex (Campus `X, Y` m) | Length (m) | Outward Az | True Architectural Element (`S01, S04, S07, S11`) |
| :--- | :--- | ---: | :---: | :--- |
| **`E00`** | `V00(-274.261, 424.921) -> V01(-274.230, 415.628)` | **`9.294`** | `89.8°` (E) | **East Facade — North Recessed Brick Wing:** `2` shuttered window bays (`E10, E11`) + `2.6 m` blank brick at NE Stair #3 (`V00`). |
| **`E01`** | `V01(-274.230, 415.628) -> V02(-272.993, 415.632)` | **`1.237`** | `359.8°` (N) | **North Step-Back Return Wall:** Solid red brick (`zero openings`), white collector-head downspout in inside corner (`S05, S07`), triangular roof step above. |
| **`E02`** | `V02(-272.993, 415.632) -> V03(-272.969, 408.941)` | **`6.691`** | `89.8°` (E) | **East Facade — North Intermediate Brick Wall:** `2` shuttered window bays (`E08, E09`), flush with brick wall behind portico. |
| **`E03`** | `V03(-272.969, 408.941) -> V04(-271.616, 408.945)` | **`1.353`** | `359.8°` (N) | **Portico North Side Edge:** Open colonnade side (`porch deck base Z=0.00..0.78 m + North entablature return Z=9.75..10.32 m`). Brick wall continues straight `V03 -> V06`! |
| **`E04`** | `V04(-271.616, 408.945) -> V05(-271.581, 398.356)` | **`10.589`** | `89.8°` (E) | **Portico Front Edge:** 4 white Tuscan columns (`C1..C4` at `X ≈ -271.95 m`), `"PI KAPPA ALPHA"` entablature & pediment (`X_front = -271.58 m`); `3` brick bays (`E05, E06, E07`) sit flush at `X = -272.965 m` behind! |
| **`E05`** | `V05(-271.581, 398.356) -> V06(-272.962, 398.349)` | **`1.380`** | `179.7°` (S) | **Portico South Side Edge:** Open colonnade side (`porch deck base + South entablature return`, `S06`). |
| **`E06`** | `V06(-272.962, 398.349) -> V07(-272.938, 391.613)` | **`6.736`** | `89.8°` (E) | **East Facade — South Intermediate Brick Wall:** `2` shuttered window bays (`E03, E04`), flush with `V06 -> V03`. |
| **`E07`** | `V07(-272.938, 391.613) -> V08(-274.126, 391.609)` | **`1.188`** | `179.8°` (S) | **South Step-Forward Return Wall:** Solid red brick (`zero openings`), white collector-head downspout in inside corner (`S06, S12`), white-trimmed triangular roof step above (`S12`). |
| **`E08`** | `V08(-274.126, 391.609) -> V09(-274.097, 382.404)` | **`9.205`** | `89.8°` (E) | **East Facade — South Recessed Brick Wing:** `2` shuttered window bays (`E01, E02`) + `2.6 m` blank brick at SE Stair #1 (`V09`) (`S04, S12`). |
| **`E09`** | `V09(-274.097, 382.404) -> V10(-285.729, 382.365)` | **`11.632`** | `179.8°` (S) | **South Gable End Elevation:** Full-height `5:12` red-brick gable (`Z_peak = 12.63 m`), white raking fascia & `1.60 m` Greek Revival cornice returns, small peak louver, centered `F1` corridor exit door (`X = -280.28 m`), **zero `F2/F3` windows** (`S10, S11`). |
| **`E10`** | `V10(-285.729, 382.365) -> V11(-285.869, 424.882)` | **`42.517`** | `269.8°` (W) | **West Rear Parking-Lot Elevation:** Straight red-brick wall, `13` unshuttered bays (`W01–W13`), `Stair #2` rear entry & half-landing windows (`W07`), projecting fireplace chimney breast (`Y = 407.8..409.6 m`), 3 downspouts, Kitchen basement stair (`S01, S10, S11`). |
| **`E11`** | `V11(-285.869, 424.882) -> V00(-274.261, 424.921)` | **`11.607`** | `359.8°` (N) | **North W. Stadium Ave Gable Elevation:** Full-height `5:12` red-brick gable (`Z_peak = 12.63 m`), white raking fascia & `1.60 m` cornice returns (`S07`), small peak louver, centered `F1` hooded exit door (`X = -280.52 m`, `S11, S12`), **zero `F2/F3` windows**, fenced HVAC enclosure (`Y = 424.9..428.8 m`, `S10`). |

---

## 3. Measured 2018 3DEP QL2 LiDAR Heights, Registration & Stepped `5:12` Roof Geometry

### 3.1 Site Grades & `sp_render.py` Ground Constraint (`S03`, Measured)
- **Dataset & CRS:** USGS / Indiana Statewide 3DEP QL2 LiDAR COPC tile `in2018_29951885_12.copc.laz` (`acquired 2018-04-20`, compound CRS `EPSG:2966` `NAD83(HARN) Indiana West ftUS` + `NAVD88 Geoid12B ftUS`, `1 ftUS = 0.3048006096 m`; `134,001` points cropped within `±80 m`, `2,504` roof returns).
- **Measured Class-2 Bare-Earth Grades Around the Building:**
  - **East — N. University St sidewalk (`X = -266..-261, Y = 395..412`, `n = 308`):** **`190.705 m` NAVD88 (`625.67 ftUS`)** -> **Adopted Reference Datum `Z = 0.000 m`**.
  - **East — Front concrete plaza apron (`X = -270.5..-266.2, Y = 398.5..408.8`, `n = 131`):** **`191.128 m` NAVD88 (`Z = +0.423 m`)** — rises via **2 full-width street-edge steps** (`S08`).
  - **North — W. Stadium Ave sidewalk/lawn (`Y = 429.5..440`, `n = 630`):** **`190.665 m` NAVD88 (`Z = -0.040 m`)**; enclosed North HVAC yard grade (`n = 93`): **`+0.66 m`**.
  - **West — Rear asphalt parking lot (`X = -298..-286.5`, `n = 1,335`):** **`191.329 m` NAVD88 (`Z = +0.624 m`)**.
  - **South — Shared lawn/drive toward 607 University St (`Y = 372..381.8`, `n = 411`):** **`191.665 m` NAVD88 (`Z = +0.960 m`)**.
- **Critical `SP_Ground` Rule (`AGENT_BRIEF.md` sections 1.5 & 1.6):** `sp_render.py` places `SP_Ground` at the minimum `Z` of `Asset_<id>`. **Enforce `min_z = 0.000 m` strictly across every mesh** (the first-pass asset dropped `min_z` to `-0.22 m` via buried step bottoms). Terminate all exterior brick walls, column porch bases, and concrete step bases cleanly at **`Z = 0.000 m`**, and do **not** model below-grade basement areaway pits below `Z = 0.000 m`.

### 3.2 Horizontal Datum Registration & `7 mm` Symmetrical `5:12` Roof Closure (`S01, S03`, Measured)
In raw campus-XY coordinates, the LiDAR roof cloud is shifted **`+0.69 m` East** relative to `Purdue GIS FID 790` due to the approximate campus-local Web Mercator vs. NAD83(HARN) projection offset (`LiDAR outer-wing ridge X = -279.35 m` vs `FID 790` outer-wing midpoint `X = -280.04 m`). Accounting for this `+0.69 m` horizontal shift reconciles every roof plane with **7-millimetre closure**:
- **True Roof Pitch (all 4 main side-gable slopes):** **`22.62°` = exact `5:12` pitch (`dz/dx = ±0.4167`)**, measured directly by robust IRLS plane fits (`S03`):
  - West Continuous Slope (`n = 724`): **`22.76°` (`5.03:12`), `RMSE = 0.027 m`**
  - East Central Slope (`n = 254`): **`22.61°` (`5.00:12`), `RMSE = 0.027 m`**
  - East North-Wing Slope (`n = 157`): **`22.52°` (`4.97:12`), `RMSE = 0.024 m`**
  - East South-Wing Slope (`n = 121`): **`22.54°` (`4.98:12`), `RMSE = 0.023 m`**
- **Level Symmetrical Eave Datum (at structural brick wall plane):** **`Z_shingle_at_wall = 10.21 m`** (`(9.908 + 10.509)/2 = 10.208 m`). With a **`0.42 m` horizontal boxed eave overhang** beyond all East and West brick walls (`drip edge Z = 10.21 - 0.42 * 0.4167 = 10.035 m`, white fascia height `0.22 m`, **flat white boxed soffit bottom `Z = 9.95 m`**):
  1. **North (`Y = 415.63..424.92`) & South (`Y = 382.37..391.61`) Outer Wings (`11.61–11.63 m` brick width, half-span `5.81 m`):**
     - **N–S Ridge (`at X ≈ -280.04 m` North / `-279.92 m` South):** `Z_ridge = 10.21 + 5.81 * (5/12) =` **`12.63 m`** (`LiDAR measured: 12.631 m North, 12.639 m South`!).
     - Terminates flush at **North (`E11`) & South (`E09`) brick gable walls** (`+0.25 m` rake bargeboard overhang).
  2. **Central `24.02 m` Block (`Y = 391.61..415.63`, `12.83 m` brick width from `-285.80` to `-272.97`, half-span `6.415 m`):**
     - Because the West wall stays straight (`X = -285.80 m`) while the East wall steps `+1.22 m` East (`X = -272.97 m`), the **West roof slope continues upward as ONE unbroken `5:12` plane** to **`X_ridge = -279.38 m`**, **`Z_ridge = 10.21 + 6.415 * (5/12) =` `12.88–12.89 m`** (`LiDAR measured: 12.890 m` — **`+0.26 m` higher ridge** and **`+0.61 m` further East** than the outer-wing ridges!).
     - At `Y = 391.61 m` (`E07`) and `Y = 415.63 m` (`E01`), the East central slope steps forward over the lower outer-wing East slope, forming a **small vertical white-trimmed triangular roof-step gable return** (`S01, S05, S12`).
  3. **East 4-Column Portico Cross-Gable Pediment (`Y = 398.35..408.94 m`, width `10.59 m`, half-width `5.295 m`):**
     - Projects East to `X = -271.58 m`. Entablature architrave/frieze spans **`Z = 9.75 .. 10.35 m`**; pediment raking slopes rise at **`~12.0°` (`2.55:12` classical Greek Revival pitch, `S04, S06` + `S03`)** from `Z_base = 10.35 m` (`at Y = 398.35 & 408.94 m`) to **`Z_peak = 11.48 m` (`at Y = 403.65 m`)**, running West as an E–W ridge until it intersects the main East central `5:12` roof slope in two diagonal valleys (`at X ≈ -276.0 m`).
  4. **Post-2018 Cylindrical Metal Boiler Flue (`S01, S02, S03`):**
     - Located on the West central roof slope at **`X = -283.30 m, Y = 406.50 m`** (`emerges through shingles at Z ≈ 11.25 m`); galvanized steel cylinder **`Ø 0.36 m`**, top rain cap **`Z = 12.35 m`** (`~1.1 m` above roof surface, verified by 2023 shadow length in `S01`).

---

## 4. Per-Face & Per-Floor Opening Schedules

### 4.1 Calibrated Vertical Story, Slab & Graduated Georgian Window Datums (`S03, S04, S05, S08, S09`)
Cross-calibrated between 3DEP LiDAR (`Z_eave = 10.21 m`, `Z_plaza = 0.42 m`, `S03`) and native `3648×2736` projective brick-course metrology (`S05`, accuracy `±0.03 m`):
- **Reference Sidewalk Grade (`SP_Ground`):** **`Z = 0.00 m`** (`190.705 m` NAVD88)
- **East Brushed Concrete Front Plaza (`2 street risers`):** **`Z = 0.42 m`** (`X = -271.58 .. -264.80 m`, `Y = 398.35 .. 408.94 m`)
- **Portico Porch Deck & Floor 1 Interior Slab (`L1`, `2 porch risers`):** **`Z = 0.78 m`**
- **East `F1` Full-Height Shuttered French-Proportion Window Bays (`E01–E05, E07–E11`):**
  - **White 2-panel recessed wood spandrel apron:** **`Z = 0.78 .. 1.88 m`** (`1.10 m` H × `1.04 m` W, set directly below sash sill between full-height shutters; along lawn bays `E01–E04` & `E08–E11`, low red brick runs `Z = 0.00 .. 0.78 m` below the apron!)
  - **Glazed `1-over-1` white double-hung sash:** **`Z = 1.88 .. 3.69 m`** (`1.81 m` H × `0.98 m` clear sash W; meeting rail at `Z = 2.78 m`)
  - **Flanking white louvered shutters (`F1` only):** **`Z = 0.78 .. 3.69 m`** (**`2.91 m` full height** × `0.34 m` W each!)
- **Floor 2 Interior Slab (`L2`):** **`Z = 4.25 m`** *(sits cleanly inside `3.69 .. 5.05 m` brick spandrel — zero window clipping)*
- **East `F2` Standard Shuttered Window Bays (`E01–E11`, all 11 bays):**
  - **Projecting cut Indiana limestone slip sill:** **`Z = 5.05 .. 5.16 m`** (`0.11 m` H × `1.12 m` W × `0.06 m` projection)
  - **Glazed `1-over-1` white sash:** **`Z = 5.16 .. 6.97 m`** (`1.81 m` H × `0.98 m` W; meeting rail at `Z = 6.07 m`)
  - **Flanking white louvered shutters (`F2`):** **`Z = 5.16 .. 6.97 m`** (**`1.81 m` H** × `0.34 m` W each)
- **Floor 3 Interior Slab (`L3`):** **`Z = 7.45 m`** *(sits cleanly inside `6.97 .. 8.07 m` brick spandrel — zero window clipping)*
- **East `F3` Classical Shorter Attic/Frieze Shuttered Window Bays (`E01–E11`, all 11 bays — `26%` shorter than `F2`!):**
  - **Projecting cut Indiana limestone slip sill:** **`Z = 8.07 .. 8.18 m`** (`0.11 m` H × `1.12 m` W × `0.06 m` projection)
  - **Glazed `1-over-1` white sash:** **`Z = 8.18 .. 9.51 m`** (**`1.33 m` H** × `0.98 m` W; meeting rail at `Z = 8.85 m`)
  - **Flanking white louvered shutters (`F3`):** **`Z = 8.18 .. 9.51 m`** (**`1.33 m` H** × `0.34 m` W each)
- **Brick Wall Top & Vertical-Grooved White Frieze Board:** **`Z = 9.65 .. 9.95 m`** (`0.30 m` H continuous white frieze board below **`Z = 9.95 m` boxed soffit** and **`Z = 10.21 m` eave/gutter**).

### 4.2 East Principal Elevation — Complete 11-Bay Schedule (`South V09 -> North V00`, `42.52 m`; `S04–S09, S11, S12`)
Starting corner: **SE Corner `V09(-274.097, 382.404)`**, proceeding **North (`+Y`)** to **NE Corner `V00(-274.261, 424.921)`** (`32` shuttered windows + `1` central Greek Revival entrance portal; **4 full-height white square aluminum collector-head downspouts** at `Y = 382.55 m`, `391.72 m`, `415.52 m`, and `424.78 m`):

| Bay ID | Wall Plane `X` (m) | Center `Y` (m) | `F1` (`Z = 0.78..3.69 m`) | `F2` (`Z = 5.05..6.97 m`) | `F3` (`Z = 8.07..9.51 m`) | Backing Spaces (`S11`) & Verified Notes (`S04–S09, S12`) |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| *(SE Pier)* | `-274.10` | `382.40..385.0` | Solid red brick + SE downspout | Solid red brick | Solid red brick | `STAIR #1` (`2.6 m` blank SE corner pier; verified in `S12A`). |
| **`E01`** | `-274.11` | **`386.45`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | South wing (`E08`): `F1` Room 5; `F2/F3` Room 13 (`S04, S05D, S11, S12A`). |
| **`E02`** | `-274.12` | **`389.59`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | South wing (`E08`): `F1` Room 6; `F2/F3` Room 14 (`S04, S05D, S06, S12A`). |
| *(Step `E07`)* | `-274.13 -> -272.94` | `391.61` | `1.19 m` S-facing brick return + downspout | Solid brick return | Solid brick + triangular roof step | Unfenestrated step-forward (`S06, S12A`). |
| **`E03`** | `-272.95` | **`394.01`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` frosted sash + `1.81m` shutters | `1/1` frosted sash + `1.33m` shutters | South intermediate (`E06`): `F1` Housemother Bdrm; `F2/F3` Tiled Bath (`S04, S06, S08, S11`). |
| **`E04`** | `-272.96` | **`397.14`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` frosted sash + `1.81m` shutters | `1/1` frosted sash + `1.33m` shutters | South intermediate (`E06`): `F1` Suite Living Rm; `F2/F3` Tiled Shower (`S04, S06, S08, S11`). |
| *(Col `C1`)* | `-271.95` (col) | **`398.71`** | Portico Column `C1` (`1.01 m` E of brick) | Column `C1` shaft | Column `C1` capital (`Z=9.50..9.75`) | South portico corner column (`S04, S06, S08`). |
| **`E05`** | `-272.96` | **`400.31`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | Inside Portico (between `C1` & `C2`): `F1` Entry Hall; `F2/F3` Sleeping Dorm (`S04, S08, S09`). |
| *(Col `C2`)* | `-271.95` (col) | **`401.94`** | Portico Column `C2` | Column `C2` shaft | Column `C2` capital | South-center portico column (`S04, S08, S09`). |
| **`E06`** | `-272.97` | **`403.60`** | **`"629"` Greek Revival Portal**, sidelights, 6-panel door & 2 coach lanterns (`Z=0.78..4.08m`) + **brass `Π Κ Α` (`Z=4.35m`)** | `1/1` sash + sill + `1.81m` shutters + **ΠΚΑ Coat-of-Arms shield (`Z=7.30..7.88m`)** | `1/1` sash + sill + `1.33m` shutters | **Center Axis Bay** (between `C2` & `C3`): `F1` Main Foyer (`S14`); `F2/F3` Dorm (`S04, S05A, S08, S09`). |
| *(Col `C3`)* | `-271.95` (col) | **`405.24`** | Portico Column `C3` | Column `C3` shaft | Column `C3` capital | North-center portico column (`S04, S08, S09`). |
| **`E07`** | `-272.97` | **`406.90`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | Inside Portico (between `C3` & `C4`): `F1` Living Room; `F2/F3` Dorm (`S04, S08, S09`). |
| *(Col `C4`)* | `-271.95` (col) | **`408.50`** | Portico Column `C4` | Column `C4` shaft | Column `C4` capital | North portico corner column (`S04, S07, S08`). |
| **`E08`** | `-272.98` | **`410.10`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | North intermediate (`E02`): `F1` Living Room; `F2/F3` 16-Man Dorm (`S04, S05B, S07, S08`). |
| **`E09`** | `-272.99` | **`413.23`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | North intermediate (`E02`): `F1` Living Room; `F2/F3` 16-Man Dorm (`S04, S05B, S07, S08`). |
| *(Step `E01`)* | `-272.99 -> -274.23` | `415.63` | `1.24 m` N-facing brick return + downspout | Solid brick return | Solid brick + triangular roof step | Directly verified unobstructed in `S07`! |
| **`E10`** | `-274.24` | **`417.67`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | North wing (`E00`): `F1` Living Room N; `F2/F3` Room 15 (`S04, S05C, S07, S11`). |
| **`E11`** | `-274.25` | **`420.91`** | `1/1` sash + wood apron + `2.91m` shutters | `1/1` sash + sill + `1.81m` shutters | `1/1` sash + sill + `1.33m` shutters | North wing (`E00`): `F1` Living Room N; `F2/F3` Room 16 (`S04, S05C, S07, S11`). |
| *(NE Pier)* | `-274.26` | `422.3..424.92` | Solid red brick + NE downspout | Solid red brick | Solid red brick | `STAIR #3` & `STORAGE` (`2.6 m` blank NE pier; verified directly in `S07`!). |

### 4.3 West Rear Parking-Lot Elevation — Complete 13-Bay Schedule (`E10`, `42.52 m`; `S01, S10, S11`)
Starting corner: **SW Corner `V10(-285.729, 382.365)`**, proceeding **North (`+Y`)** to **NW Corner `V11(-285.869, 424.882)`**.
- **Unshuttered rear fenestration (`S10A`):** Unlike the formal East facade, **NO windows on `E10` have shutters**. Standard rear bedroom/living windows use `0.98 m` W white `1-over-1` sash + projecting `0.11 m` limestone slip sills (`F1` sill `Z = 1.77 m`, sash `1.88..3.58 m`; `F2` sill `5.05 m`, sash `5.16..6.86 m`; `F3` sill `8.07 m`, sash `8.18..9.51 m`).
- **3 White Square Downspouts (`S10A`):** Located at **`Y = 384.1 m`**, **`Y = 404.9 m`**, and **`Y = 421.1 m`**.

| Bay / Feature | Center `Y` (m) | `F1` (`Z = 0.78..3.60 m`) | `F2` (`Z = 5.05..6.86 m`) | `F3` (`Z = 8.07..9.51 m`) | Basis (`S10A` 2013 3-in Ortho + `S11` 1964 Plans) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`W01`** | **`384.65`** | `1/1` window (Room 1) | `1/1` window (Room 1) | `1/1` window (3F Rm 1) | **Measured** (`S10A` `Y=384.8`, `S11` `Y=384.5`). |
| **`W02`** | **`387.80`** | `1/1` window (Room 2) | `1/1` window (Room 2) | `1/1` window (3F Rm 2) | **Measured** (`S10A` `Y=388.0`, `S11` `Y=387.7`). |
| **`W03`** | **`391.10`** | `1/1` window (Room 3) | `1/1` window (Room 3) | `1/1` window (3F Rm 3) | **Measured** (`S10A` `Y=391.4`, `S11` `Y=390.8`). |
| **`W04`** | **`394.40`** | `1/1` window (Room 4) | `1/1` window (Room 4) | `1/1` window (3F Rm 4) | **Measured** (`S10A` `Y=394.6`, `S11` `Y=394.2`). |
| **`W05`** | **`397.70`** | `1/1` frosted window (Men's Toilet) | `1/1` window (Room 5) | `1/1` window (3F Rm 5) | **Measured** (`S10A` `Y=397.8`, `S11` `Y=397.6`). |
| **`W06`** | **`400.75`** | `1/1` frosted window (Powder Rm) | `1/1` window (Room 6) | `1/1` window (3F Rm 6) | **Measured** (`S10A` `Y=400.9`, `S11` `Y=400.7`). |
| **`W07` (`Stair #2`)** | **`403.85`** | **Rear Service/Entry Door** (`Z = 0.62..2.75 m`, white frame + concrete stoop) | **Half-Landing Window 1** (`Z = 2.75..4.15 m`) | **Half-Landing Window 2** (`Z = 5.95..7.35 m`) | **Measured** (`S10A` visibly offset half-story + `S11` Stair #2!). |
| **`W08`** | **`406.90`** | Living Rm exterior door/window (`Z = 0.78..2.95 m`) | `1/1` window (Room 7) | `1/1` window (3F Rm 7) | **Measured** (`S10A` `Y=406.9`, `S11` `Y=406.9`). |
| **Chimney Breast** | **`408.50`** (`407.6..409.4`) | **Projecting Brick Fireplace Breast** (`1.80 m` W × `0.42 m` W-projection, `Z = 0.00..9.95 m`, tapering at `F2` to `1.35 m` W) | Brick Chimney Pier (`1.35 × 0.35 m`) | Brick Chimney Pier (`to soffit`) | **Measured** (`S10A, S11`; upper chimney above roof replaced by round metal flue at `(-283.3, 406.5)`). |
| **`W09`** | **`410.30`** | Solid brick wall (fireplace flank) | `1/1` window (Room 8) | `1/1` window (3F Rm 8) | **Measured** (`S10A` `Y=410.1`, `S11` F2 `Y=410.7`). |
| **`W10`** | **`413.30`** | `1/1` window (Living Rm N) | `1/1` window (Room 9) | `1/1` window (3F Rm 9) | **Measured** (`S10A` `Y=413.2`, `S11` F1 `413.3` / F2 `413.5`). |
| **`W11`** | **`416.35`** | `1/1` window (TV & Trophy Rm S) | `1/1` window (Room 10) | `1/1` window (3F Rm 10) | **Measured** (`S10A` `Y=416.2`, `S11` `Y=416.3..416.6`). |
| **`W12`** | **`419.40`** | `1/1` window (TV & Trophy Rm N) | `1/1` window (Room 11) | `1/1` window (3F Rm 11) | **Measured** (`S10A` `Y=419.3`, `S11` `Y=419.4`); low concrete curb + metal pipe guardrail (`Z = 0.62..1.65 m`, `X = -287.2..-285.8, Y = 416.5..422.5`) marks Basement Kitchen stair (`S03, S11`; keep `min_z >= 0.00 m`!). |
| **`W13`** | **`422.45`** | `1/1` window (Office) | `1/1` window (Room 12) | `1/1` window (3F Rm 12) | **Measured** (`S10A` `Y=422.3`, `S11` `Y=422.6`). |

### 4.4 South (`E09`) & North (`E11`) Gable End Elevations (`11.63 m` & `11.61 m`; `S07, S10B–D, S11, S12B`)
- **Identical `5:12` Masonry Gable Architecture:** Both `E09` (`Y = 382.38 m`) and `E11` (`Y = 424.90 m`) carry **full-height stretcher-bond red brick continuously from `Z = 0.00 m` up to the `5:12` (`22.62°`) gable peak (`Z = 12.63 m`)**, bordered along both rakes by `0.24 m` white painted raking fascia/bargeboards (`+0.25 m` gable overhang) and **symmetrical `1.60 m`-long white Greek Revival boxed cornice returns** (`Z = 9.65 .. 10.21 m`) wrapping inward from the West and East eaves (`directly observed in S07 and S10B`).
- **Attic Gable Louvers (`S10B, S12B`):** Single centered rectangular/square white-framed attic louver (`~0.75 m` W × `0.90 m` H) centered at `X ≈ -280.0 m`, `Z ≈ 11.10 .. 12.00 m`.
- **Zero `F2` & `F3` Windows (`S10B, S11, S12B`):** Both the 1964 `Second Floor Plan` (`S11`) and the 2023 South-lean 3-inch orthophoto (`S10B`) prove there are **NO windows on `F2` or `F3` on either `E09` or `E11`** (the first-pass model's `2×3` window grids on North and South are 100% fictitious and must be removed!).
- **Ground-Floor (`F1`) Corridor Exit Doors (`S11, S12B`):**
  - **South Gable (`E09`):** Single white-trimmed exit door centered on the N–S corridor (`X = -280.28 m, Y = 382.38 m`, `1.00 m` W × `2.15 m` H, `Z = 0.78 .. 2.93 m`, with concrete stoop/steps to `Z = 0.00 m`).
  - **North Gable (`E11`):** Single white-trimmed exit door centered on the N–S corridor (`X = -280.52 m, Y = 424.90 m`, `Z = 0.78 .. 2.93 m`) topped by a **small projecting white curved/pedimented door hood** (`Z = 2.95 .. 3.45 m`, `~1.6 m` W × `0.75 m` projection, shown in `S12B`), plus the low dark-fenced North mechanical/HVAC condenser yard (`X = -284.5 .. -275.5 m, Y = 424.9 .. 428.6 m`, fence height `Z ≈ 2.2 m` enclosing 2 square HVAC condenser units, `S03, S10C–D`).

---

## 5. Signature Architectural Details, Profiles & Depths (`S04–S09, S12`)

1. **4-Column Tuscan Portico (`C1..C4` at `Y = 398.71, 401.94, 405.24, 408.50 m`, `X_center = -271.95 m`):**
   - **Porch Deck (`Z = 0.00 .. 0.78 m`):** Spans `X = -272.97 .. -271.58 m` (`1.39 m` projection from brick wall) × `Y = 398.35 .. 408.94 m` (`10.59 m` width).
   - **Pedestal & Base Stack (`S05A, S09`):** Square chamfered buff limestone plinth (`0.76 × 0.76 m`, `Z = 0.78 .. 1.06 m`) -> square 3-course red-brick collar (`0.68 × 0.68 m`, `Z = 1.06 .. 1.28 m`) -> white molded Attic/Tuscan double-torus base (`Ø 0.64 m`, `Z = 1.28 .. 1.50 m`).
   - **Column Shaft & Capital (`S05A, S06, S09`):** Smooth white tapered cylindrical Tuscan shaft (`Z = 1.50 .. 9.50 m`, `8.00 m` H; base radius `0.27 m` tapering to neck radius `0.23 m`), topped by molded circular Tuscan necking + echinus + square abacus (`0.62 × 0.62 m`, `Z = 9.50 .. 9.75 m`).
   - **Entablature & Pediment (`S04, S05A, S06`):** Boxed white entablature (`X = -272.97 .. -271.52 m`, `Y = 398.28 .. 409.02 m`, `Z = 9.75 .. 10.35 m`, flat white soffit underneath, **vertical-grooved white paneling** on East front and North/South side returns) bearing **`"PI KAPPA ALPHA"`** in 3D dark garnet-bronze serif letters (`0.38 m` cap height, centered at `Z = 10.03 m`). Above `Z = 10.35 m`, triangular pediment rises to **`Z_peak = 11.48 m`** with **`0.18 m`-deep molded white raking cornices** framing a **`0.08 m`-recessed horizontal white lap-siding tympanum** (`~0.14 m` clapboard exposure, `S05A, S06`).
2. **Central `"629"` Greek Revival Entrance Portal (`Bay E06`, `Y = 403.60 m`, `S05A, S08, S09`):**
   - **Outer Fluted Pilaster Surround (`X = -272.97 .. -272.79 m`, `+0.18 m` projection, `Y = 402.32 .. 404.88 m` [`2.56 m` W]):** Left and right `0.24 m`-wide white pilasters, each with **4 vertical flutes**, base plinths, and molded capitals (`Z = 0.78 .. 3.12 m`), supporting a molded horizontal architrave/frieze (`Z = 3.12 .. 3.42 m`) and **triangular pediment (`Z = 3.42 .. 4.08 m`, `+0.26 m` cornice projection)** with black serif **`"629"`** numerals (`0.14 m` H) centered in the smooth white tympanum (`S09`).
   - **Recessed Door & Sidelight Assembly (`recessed 0.22 m` inside surround, `S09`):** Deep white paneled jamb reveals leading to two narrow vertical sidelights (`0.26 m` W × `2.10 m` H, fitted with horizontal Venetian blinds) flanking a **single white 6-panel Colonial entry door** (`0.96 m` W × `2.12 m` H, `Z = 0.78 .. 2.90 m`, dark keypad lockset on right).
   - **Flanking Coach Lanterns & Wall Insignia (`S05A, S08, S09`):** Two **black/bronze hexagonal coach lanterns** mounted on brick at `Y = 402.08 m` & `405.12 m`, `Z = 2.25 m`; three-dimensional **cast antique-brass `"Π Κ Α"` Greek letters** (`0.28 m` H, `Y = 403.15 .. 404.05 m`, `Z = 4.35 m`) above the door pediment; and the **polychrome Pi Kappa Alpha diamond/shield coat-of-arms plaque** (`0.48 m` W × `0.58 m` H, white corner diamonds over dark garnet/gold shield, centered at `Y = 403.60 m, Z = 7.30 .. 7.88 m`) between `F2` head and `F3` sill (`S05A`).
3. **East Front Concrete Plaza & Dual 2-Riser Steps (`S01, S08, S09`):**
   - **Upper Porch Steps (`X = -271.58 .. -270.96 m`):** 2 concrete risers (`0.18 m` each, full `10.59 m` portico width `Y = 398.35 .. 408.94 m`) descending from porch deck (`Z = 0.78 m`) to front plaza (`Z = 0.42 m`).
   - **Brushed Concrete Front Plaza (`X = -270.96 .. -265.40 m`, `Y = 398.35 .. 408.94 m`):** Level light-gray concrete slab (`Z = 0.00 .. 0.42 m`) with rectilinear expansion joints (`S01, S08`).
   - **Street-Edge Steps (`X = -265.40 .. -264.76 m`):** 2 full-width concrete risers (`0.21 m` each) descending from plaza (`Z = 0.42 m`) to the University St sidewalk datum (`Z = 0.00 m`, `S08`), plus a black metal pipe handrail at the North end (`S04, S06`).
4. **Window Reveal, Sash, Sill & Louvered Shutter Profile (`S05B, S09C`):**
   - Brick openings recessed **`0.09 m` inward** from outer brick face; white `1-over-1` sash frames (`0.055 m` stile/rail width, `0.035 m` meeting rail) with upper sash stepped `0.02 m` proud of lower sash; cut limestone slip sills (`0.11 m` H, projecting `0.06 m` past brick); fixed white painted wood louvered shutters (`0.34 m` W × `0.035 m` thick, mounted `+0.03 m` proud of brick face with fine horizontal louver blades inside `0.055 m` stiles).

---

## 6. Multi-View Material & Color Comparison Map (`S01, S04, S06, S08, S09`)

Cross-compared across direct afternoon/morning sun (`S06, S09A`), diffuse overcast daylight (`S08, S09B`), open portico shade (`S08`), and 2023 nadir orthophotography (`S01`):

| Surface / Element | Sunlit (`S09A`) | Overcast / Diffuse (`S04, S09B`) | Portico Shade (`S08`) | Recommended Procedural Base Color (sRGB / Linear) & Roughness |
| :--- | :---: | :---: | :---: | :--- |
| **Stretcher-Bond Wire-Cut Brick** (`0.203 × 0.067 m` face, `0.076 m` course) | `#6C4D3C` | `#745346` | `#846B68` (sky refl) | **`#764536` (`Linear 0.185, 0.060, 0.038`)**, subtle per-brick value/hue variation `±8%`, Roughness **`0.84`**, mortar bump `0.004 m`. *(First-pass `(0.36, 0.085, 0.048)` was far too saturated cartoon red with zero mortar grid!)* |
| **Recessed Buff-Tan Mortar Joints** (`~10 mm` bed/head joints) | `#B8A497` | `#B2A296` | `#9E9894` | **`#B6A698` (`Linear 0.465, 0.380, 0.315`)**, Roughness **`0.90`**. |
| **White Painted Wood & Trim** (columns, pediment, frieze, portal, shutters, sash, downspouts) | `#EAE7E1` | `#D8D5D0` | `#CFD6DF` | **`#E8E6E0` (`Linear 0.807, 0.791, 0.745`)**, Roughness **`0.42`** (satin exterior alkyd/acrylic paint). |
| **Cut Indiana Limestone** (window slip sills & column plinths) | `#C2BDB2` | `#B0ACA4` | `#A4A4A2` | **`#B8B3A8` (`Linear 0.480, 0.451, 0.392`)**, fine grain noise, Roughness **`0.78`**. |
| **2023 Architectural Asphalt Shingles** (all sloped roof planes) | `#666462` (`S01`) | `#585654` | `#464648` | **`#585654` (`Linear 0.098, 0.093, 0.089`)**, subtle course/granule procedural bump, Roughness **`0.86`**. *(Remove all standing-seam ribs!)* |
| **Brushed Poured Concrete** (East plaza, porch deck & steps) | `#CECDC8` | `#C2C1BC` | `#AAB4C0` | **`#C6C5C0` (`Linear 0.565, 0.558, 0.527`)**, expansion joint grooves, Roughness **`0.76`**. |
| **Cast Brass `Π Κ Α` Letters** (`"PI KAPPA ALPHA"` frieze letters = dark bronze `#2E201B`) | `#6E5835` | `#524028` | `#35271C` | **`#9A7B42` (`Linear 0.325, 0.200, 0.055`)**, Metallic **`0.85`**, Roughness **`0.36`**. |
| **Clear Window Glazing + Venetian Blinds** (`S08, S09, S14`) | Sky/tree reflection | Warm blind slats | Pale slats | Glass: **`#161E22`**, Roughness **`0.06`**, IOR `1.50`, Transmission `0.72` over **`#DDDAD2` horizontal Venetian blind backing plane** `0.12 m` behind glass (frosted translucent glass on `E03–E04` F2/F3 & `W05–W06` F1 bathrooms). |

---

## 7. Exterior-Only Interior Evidence Inventory (`Brief 1.6`; `S11, S14`)

- **Baseline First-Pass Asset Interior Status (`LFS sha256 6c20697dd4bd3c76387a1aa8e51ec1853adbe27ec5edb4987796ee406e12686f`):** **`none`**. Inspection of `modular/buildings/build_massing_house_301841252_e4f8f05.py` and `audit/massing_house_301841252_e4f8f05/reopen_validation.json` (`608` objects) confirms the first-pass model is a closed solid brick prism (`House_301841252`) with surface-mounted opaque dark glass boxes and **zero interior slabs, walls, or rooms**.
- **Public Interior Evidence Available (`not modeled per exterior_only rule of 2026-12-07`):**
  1. **Original 1964 Architectural Floor Plans (`S11`, *Shield & Diamond* Mar 1965, p. 5):** Full plans of the **Basement** (`Dining Room, Kitchen, Lounge, Workshop, Laundry, Mech Equip, Stairs #1 & #2`), **First Floor** (`Central Foyer/Hall, large N-E Living Room with West fireplace, TV & Trophy Room, Office, Housemother Suite, Rooms 1–6, Stairs #1–#3`), and **Second/Third Floors** (`24-Man & 16-Man East Sleeping Dorms, Tiled Shower/Bath, West Study Rooms 1–12, Rooms 13–16`).
  2. **2023 Chapter Renovation Interior Gallery (`S14`, `pikapurdue.org/photo-gallery/completed-chapter-house-renovations/`):** Eight `2560×1920` photographs (`Foyer`, `First-floor-hallway-with-trophy-cases`, `Living-Room`, `Alumni-Room`, `Hallway`, `Pool-Table`, `Fridge`, `Stairwell`) plus 2015–2016 reunion dining/living photos, showing stained oak wainscoting/trim, acoustic/coffered ceilings, and **white horizontal Venetian blinds inside every exterior window**.
- **Required Minimal Exterior Glazing Support (`Brief 1.6`):** Cut real recessed window openings through the brick shell (or recessed dark shadow boxes) backed by **interior floor slabs at `Z = 0.78 m` (`L1`), `Z = 4.25 m` (`L2`), and `Z = 7.45 m` (`L3`)**, a ceiling plane at `Z = 9.70 m`, and **recessed off-white horizontal-slat blind planes `0.10–0.14 m` behind the clear reflective glass** so exterior views show zero voids, black holes, light leaks, or slab-across-window intersections.

---

## 8. Explicit Gap & Conflict Register

| ID | Affected Face / Feature | Why Evidence Is Limited & Sources Tried | Bounding Constraints & Modeling Treatment |
| :--- | :--- | :--- | :--- |
| **`G1`** | **West Rear Elevation (`E10`) Lower `F1` & Basement Areaway Stairs** | Faces a private chapter parking lot (`X < -286 m`) with no public street access; unofficial Street View endpoints are prohibited (`brief §6`). Checked all 539 `pikapurdue.org` media files, 2004–2026 reunion galleries, Purdue e-Archives, Wikimedia, and IGIO orthos. | **Tightly bounded:** `S10A` (`2013` 3-inch West-lean ortho) + `S11` (`1964` First & Basement Floor Plans) + `S03` (`3DEP LiDAR`) establish all `13` upper bays (`W01–W13`), `F1` window bays, `W07` (`Stair #2`) rear entry door + 2 half-landing windows, `Y = 407.6..409.4 m` brick fireplace breast, and `Y = 416.5..422.5 m` Kitchen stair curb/guardrail (`keep min_z >= 0.00 m`). |
| **`G2`** | **North (`E11`) & South (`E09`) Ground-Level `F1` Exit Doors & North HVAC Yard** | Screened at ground level by mature trees/fencing along Stadium Ave (`North`) and private shared drive (`South`); no close ground photos in chapter or Purdue archives. | **Tightly bounded:** `S11` (`1964` First & Second Floor Plans) + `S10B–D` (`2018/2023` off-nadir orthos) + `S07` + `S12B` (`1964` architect drawing) prove full-height `5:12` red-brick gables, `1.60 m` white Greek Revival cornice returns, **zero `F2/F3` windows**, centered `F1` corridor exit doors (`X = -280.28 m` S, `X = -280.52 m` N with small white hood), and the fenced North condenser yard (`Y = 424.9..428.6 m`). |
| **`G3`** | **1962–1963 Architect of Record Name** | Not named in Purdue GIS (`FID 790`), *Shield & Diamond* (Mar 1965, pp. 4–5), `pbuildings/1008` metadata, or 1963–1996 *Purdue Debris* volumes. | Zero geometric impact; architectural plans (`S11`), perspective (`S12B`), LiDAR (`S03`), and photography (`S04–S09`) fully define the built exterior. |
