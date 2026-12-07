# Yue-Kong Pao Hall — second-pass exterior research dossier

- **Queue / README rank:** 40 · **Stable ID:** `massing_yue_kong_pao_hall_a3cb766` · **Mode:** `exterior_only` (brief 1.6 & 1.7)
- **Official name & address:** Yue-Kong Pao Hall of Visual and Performing Arts (`PAO`, Purdue GIS FID 72, Bldg #1385), 552 West Wood Street, West Lafayette, IN 47907
- **Updated:** 2026-12-07 · **Status:** Build-ready exterior brief (all 4 cardinal massings, roof tiers, floor datums, two-tone materials, and opening schedules verified from 2018 3DEP QL2 LiDAR, 2018/2023 leaf-off orthophotos, Purdue GIS FID 72, recovered 20-page `PurdueTheatreFacilities.pdf` CAD plans/sections, and multi-angle exterior photography).

---

## 1. Identity, phasing, intended exterior condition & site boundaries

1. **Identity & campus context (`P1`, `PTF_plans_and_sections_2008`, `Esri_z20_ortho_and_Purdue_GIS_FID72`, `Purdue_Sylvan_2026_and_Maps`):**
   - Bounded by **Wood Street / Pao Hall Plaza** on the south (`y ≈ -570`), **Marsteller Street / Agriculture Mall** on the west (`x ≈ 14`), **Sheetz Street** (opposite Hawkins Hall) on the east (`x ≈ 109`), and **Service Drive / Marsteller Street Parking Garage** on the north (`y ≈ -508..-504`).
   - Houses the Patti and Rusty Rueff School of Design, Art, and Performance (Art & Design, Dance, Music, and Theatre), including the 300-seat **Nancy T. Hansen Theatre** (SE quadrant, `A2/A5`) and the 100–155-seat **Carole and Gordon Mallett Theatre** (north-central, `B1/B2`).
2. **Two-phase construction & project team:**
   - **Phase I (2001–2003):** Initial construction (`$25,749,998`, opened Fall 2003 as *Visual and Performing Arts Building*, `VPA`) housing art/design and dance studios (`Purdue_Sylvan_2026_and_Maps` Historic DB #20).
   - **Phase II (2004–2005):** Build-out of Hansen & Mallett Theatres, costume/scene shops, and music spaces (`+$17,692,700`, total `$43.4M–$47M`); officially dedicated **September 12, 2005** as *Yue-Kong Pao Hall of Visual and Performing Arts*, with inaugural theatre productions in Spring 2006 (`uns_2005_dedication.html`, `PTF` p. 2). Reported gross area varies slightly by accounting basis: `164,755 GSF` (Purdue Historic DB), `166,000–166,700 GSF` (FRP / 2005 Purdue News), `176,213 GSF` (`PTF` p. 3).
   - **Verified engineering & consulting credits:** Structural engineer **Fink Roberts & Petrie, Inc. (FRP)** (`FRP_01`); acoustical design **JaffeHolden**; theatre/electronics consulting **Auerbach Pollock Friedlander**; Wood Street plaza landscape **Rundell Ernstberger Associates (REA)** (`REA_01`). Primary building Architect of Record and General Contractor remain **unverified** (conflicting web snippets; Purdue e-Archives 2001–2004 Board of Trustees minutes returned `HTTP 504`).
3. **Current exterior reference condition & exclusions:**
   - **Reconciled 2018 vs. 2023 roof change (`Indiana_Orthophotos_2023_2018`):** In Spring 2018 leaf-off imagery, the lower curved south wing roof (`x = 18..76, y = -566..-544`) had a medium-gray membrane matching the rest of the building; by Spring 2023 (and in current `Esri_z20_ortho_clean.jpg`), that south roof was re-roofed in **bright white TPO/PVC membrane**, while all other roof decks remain medium warm-gray/charcoal membrane. Model the **current (post-2023)** condition.
   - **Site boundary rule:** Exclude freestanding plaza and lawn items from the building asset: limestone plaza seatwalls, brick diamond paving, streetlamps, bollards, and public sculptures (*Brickhead Conversations* heads, *Transformation*, *Repose*, stickwork *Sidewinder* / driftwood horse, and 2026 *Sylvan*). Attach only permanent building-shell elements (canopies, projecting metal entry vestibules, exterior exit stairs/handrails attached to the wall, north column-supported work canopy, and `C10` loading dock).

---

## 2. Footprint, local frame, and structures outside the GIS FID 72 ring

- **Coordinate frame:** Massing asset uses **campus world coordinates directly** (`placement_origin_xy_m = null`; `+X` east, `+Y` north, metres), via documented local projection `X = (lon + 86.9137) * 84810.6041654`, `Y = (lat - 40.4274) * 111040.0`.
- **Purdue GIS FID 72 polygon (`purdue_gis_fid72_raw.json`, Measured):** 145-vertex closed ring, bbox `X = [14.054, 108.832] m` (`94.78 m` E-W), `Y = [-569.692, -508.637] m` (`61.06 m` N-S), local area `4,571.04 m²`, perimeter `339.46 m`. Long axis is rotated **`-0.37°` clockwise** from true East-West (`v000 (15.18, -508.64)` to `v043 (108.83, -509.24)`).
- **OpenStreetMap `way/117396586` (`Indiana_3DEP_LiDAR_2018` summary, Measured):** 34 vertices, area `4,990.66 m²`, bbox `[13.281, -570.057, 108.167, -507.608]`, `IoU = 0.8962` vs. FID 72. The `~420 m²` area difference occurs because OSM spans straight across the north recessed court (`y ≈ -511.1`), whereas FID 72 traces the enclosed 3-story north wall (`y = -520.0`).

### Key plan vertices & resolved perimeter anomalies (Measured: FID 72 + `PTF_p08` + LiDAR)

| Perimeter segment / feature | FID 72 vertices | Campus XY `(x, y)` in metres | Length / size | Architectural identity (verified from `PTF_p05/p08` & photos) |
| --- | --- | --- | --- | --- |
| **NW 2-story pavilion north wall** | `v000 -> v001` | `(15.18, -508.64) -> (24.79, -508.97)` | `9.62 m` | Enclosed 2-story studio north wall (`z_parapet = 11.35 m`). |
| **NW pavilion east step** | `v001 -> v006` | `(24.79, -508.97) -> (24.43, -519.33)` | `10.37 m` | Step south into the north outdoor work court. |
| **North-central 3-story recessed wall** | `v008 -> v031` | `(24.54, -519.43) -> (66.65, -520.79)` | `42.13 m` | Enclosed 3-story north spine wall (`z_parapet = 16.30 m`). |
| **North 5.1 m Structure #1 (OUTSIDE FID 72)** | *(outside ring)* | `x = 24.5..66.7, y = -520.0..-510.5` | `42.2 × ~9.2 m` | **Covered Outdoor Sculpture/Ceramics Work Canopy (`z = 5.10 m`):** Flat roof supported on steel columns along `y ≈ -511.2` + angled screen wall & small kiln enclosure (`x ≈ 42..46`), over ground-level paved courtyard (`Class 2` ground `z = +0.04 m` visible beneath). |
| **Mallett (`B1`) & Dressing (`C8`) north wall** | `v031 -> v032 -> v041` | `step N to (66.94, -512.26) -> (91.30, -513.10)` | `8.53 m` step, `24.37 m` E-W | Enclosed 2-story high-bay north wall (`z_slab = 10.74 m`, `z_parapet = 11.45 m`). |
| **North 5.0 m Structure #2 (OUTSIDE FID 72)** | *(outside ring)* | `x = 81.5..91.4, y = -513.0..-504.5` | `~9.9 × 8.5 m` | **`C10` Peter Schneider Loading Dock (`z ≈ 5.0 m`):** 1-story enclosed loading dock bay (`PTF_p08` blue `C10` upper lobe with curved NW curb corner; roof box shown on `PTF_p13`) with raised interior dock platform and truck door facing east/north. |
| **NE Scene Shop (`C10`) north wall** | `v041 -> v042 -> v043` | `step N to (91.45, -508.64) -> (108.83, -509.24)` | `4.46 m` step, `17.39 m` E-W | Enclosed double-height Scenery Construction Lab (`z_slab = 10.74 m`, `z_parapet = 11.45 m`). |
| **NE wing east wall (Sheetz St)** | `v043 -> v045` | `(108.83, -509.24) -> (107.99, -533.71)` | `24.48 m` | North `12.24 m` is `11.45 m` high (`C10`); south `12.24 m` steps up to `16.30 m` 3-story spine. |
| **East 4-story glass stair tower** | `v045 -> v047 -> v048` | `x = 102.52..107.99, y = -544.42..-533.71` | `5.15 m` E proj × `10.73 m` N-S | Full-height glazed curtain-wall stair tower (`z_roof = 14.71 m`). |
| **SE slanted theatre wall** | `v056 -> v057` | `(104.03, -545.54) -> (98.91, -569.69)` | `24.69 m` | Angled Hansen Theatre east wall (`z_parapet = 12.53 m`, 3 blind niches). |
| **South concave plaza wall** | `v057 -> v134` | `(98.91, -569.69)` arc to `(21.17, -566.94)` | `78.2 m` chord (`~78.6 m` arc) | Shallow concave brick/glass arc (`apex y = -565.37` near `x = 50.5`; `z_parapet = 12.52 m`). |
| **Two South GIS Bumps (`Bays 1 & 7`)** | `v105..v112` & `v075..v082` | `x = 45.67..48.58` (to `y = -567.19`) & `x = 71.19..74.09` (to `y = -568.08`) | `2.85 m` wide × `1.82 m` S proj | **1-story (`z ≈ 3.05 m`) silver anodized-aluminum entry vestibules** ("airlock portals") with double glass doors on their south faces (`P1`, `REA_01`, `Pinola_2024_1`, `PTF_p08`). |
| **SW slanted studio wall** | `v134 -> v135` | `(21.17, -566.94) -> (17.73, -542.49)` | `24.69 m` | Angled Art & Design studio west wall (`z_parapet = 12.55 m`, 3 glazed `3×5` windows). |
| **West 4-story glass stair tower** | `v139 -> v140 -> v143` | `x = 14.05..19.15, y = -541.36..-530.47` | `5.10 m` W proj × `10.89 m` N-S | Symmetric twin glazed curtain-wall stair tower (`z_roof = 14.72 m`). |
| **NW buff wing west wall (Marsteller St)** | `v143 -> v145` | `(14.47, -530.47) -> (15.18, -508.64)` | `21.85 m` | South `11.1 m` is 3-story (`16.30 m`); north `10.8 m` steps down to 2-story (`11.35 m`). |

---

## 3. Measured LiDAR heights, roof tiers, equipment & architectural floor datums

### 3.1 Surrounding grade (Measured: 2018 Indiana 3DEP QL2 LiDAR, `EPSG:2968 + EPSG:6360` NAVD88 ftUS × `1200/3937`)
- **Reference ground datum (`z = 0.00 m`):** `187.334 m` NAVD88 (median of `n = 15,800` Class 2 ground points outside FID 72, IQR `0.58 m`).
- **Directional grade offsets relative to `187.334 m`:**
  - **West (Marsteller St, `n = 1,896`):** `+0.20 m` (`187.535 m`, IQR `0.09 m`)
  - **South (Wood St Plaza, `n = 4,693`):** `+0.12 m` (`187.452 m`, IQR `0.34 m`)
  - **North (Service Drive / Loading, `n = 3,589`):** `-0.02 m` (`187.318 m`, IQR `0.13 m`; **no below-grade loading-dock ramp dip** — min north strip bin is `-0.29 m`)
  - **East (Sheetz St, `n = 3,370`):** **`-0.64 m`** (`186.693 m`, IQR `0.43 m`; site slopes gently down ~0.84 m W-to-E). *Note (brief 1.5): keep model `min_z >= 0.0 m` so `sp_render.py` places `SP_Ground` flush at `z = 0.0 m` without exposing an artificial plinth.*

### 3.2 Exact reconciliation of GIS floor attributes vs. Architectural Sections (`PTF_p17`, `PTF_p19`, Measured)
In `PurdueTheatreFacilities.pdf` p. 17 (*Nancy T. Hansen Theatre Longitudinal Section*, where `MAIN FLOOR LEVEL = 100'-0"`), every Purdue GIS floor attribute (`B=-16, G=0, F02=18, F03=34, F04=50, R=75`) is confirmed to be **architectural elevation in feet relative to Main Floor (`G = 0 ft`)**:

| Level ID | GIS field | Section benchmark (`PTF` pp. 17, 19) | Height rel. `G` (ft) | Height `z` (m) | Exterior correspondence |
| --- | ---: | --- | ---: | ---: | --- |
| **Basement / Pit (`B`)** | `-16` | `LOWER FLOOR / PIT FLOOR @ 84'-0"` (Mallett Pit `@ 97'-0"` = `-3'`) | `-16'-0"` | `-4.88 m` | Fully below grade (do not model below `z = 0` per brief 1.5). |
| **Ground / Main (`G` / `F01`)** | `0` | `MAIN FLOOR LEVEL @ 100'-0"` | `0'-0"` | **`0.00 m`** | Plaza, West, East & North main entrances; stage level. |
| **Second Floor (`F02`)** | `18` | `SECOND FLOOR LEVEL @ 118'-0"` (Tech Control `@ 117'-0"`; Mallett Control `@ 114'-0"`) | `+18'-0"` | **`5.49 m`** | Aligns with West/East 2-story bay heads (`~5.6 m`) & spandrel mullion band on SW studio windows and 7 tall plaza bays. |
| **Third Floor (`F03`)** | `34` | `THIRD FLOOR LEVEL @ 134'-0"` (Hansen Gallery `@ 126'-0"`, Fly Gallery `@ 124'-0"`; Mallett Grid `@ 120'-0"`) | `+34'-0"` | **`10.36 m`** | Matches 2-story roof slabs (`10.71 m` S, `10.70 m` NW, `10.74 m` NE) and head of 7 tall plaza bays (`~10.20 m`). |
| **Fourth / Mech & Loading (`F04`)** | `50` | Mech Penthouse floor `~150'-0"` / `LOWER LOADING GALLERY @ 152'-0"` | `+50'–52'` | **`15.24–15.85 m`** | Matches Main 3-story spine roof slab (**`15.59 m`** LiDAR). |
| **Fly-Tower Grid & Roof (`R`)** | `75` | `UPPER LOADING @ 160'-0"`, **`GRID IRON @ 166'-0"` (`+66'`)**, Roof slab `~177'-0"` | `+75'–77'` | **`22.86–23.48 m`** | Matches Hansen Fly Tower LiDAR roof slab (**`23.48 m`**) & parapet (**`24.46 m`**). |

### 3.3 Complete Roof & Massing Tier Schedule (Measured: 2018 3DEP LiDAR `n = 52,652` + 2023 Leaf-Off Ortho + `PTF_p13`)

| Mass / roof tier | Campus XY bounds (`x`, `y` in m) | Slab `z` (m) | Parapet top `z` (m) | Cladding & roof membrane (2023 current) | Rooftop equipment / drains (`PTF_p13` + ortho + LiDAR) |
| --- | --- | ---: | ---: | --- | --- |
| **1. South Curved Plaza Wing** | `x = 17.7..76.0`, `y = -567.5..-544.4` (plus narrow SE strip `x = 76..99, y = -569.7..-565.8` at `11.74 m`) | **`10.71`** (`±0.03`) | **`12.52`** (`±0.04`) | Warm russet-brown brick wall, pale silver coping; **bright white TPO membrane** | 4 roof-drain crickets along `y ≈ -556`; **prominent white rectangular HVAC ductwork** running N-S at `x = 71.5..76.0, y = -561..-545` (`z = 12.2..13.9 m`). |
| **2. SE Theatre-House Box (`Box C`)** | `x = 76.04..99.79`, `y = -565.80..-546.69` (inset ~2.5 m inside S & E brick walls) | **`13.48`** (`±0.06`) | **`13.92`** (`±0.06`) | Pale gray/tan architectural panel step above `12.52 m` brick parapet; **medium-gray membrane** | Internal roof drains (`PTF_p13`), clean flat deck. |
| **3. West & East Glass Stair Towers** | **W:** `x = 14.05..19.15, y = -541.36..-530.47`<br>**E:** `x = 102.52..107.99, y = -544.42..-533.71` | **`14.72` (W)**<br>**`14.71` (E)** | **`14.95–15.05`** | Clear/blue-green glass curtain wall + silver mullions + dark top spandrel; **gray membrane** | Single central drain cricket; no equipment. |
| **4. Main 3-Story Central Spine** | `x = 14.47..108.41`, `y = -544.4..-519.5` (extends S to `y = -533.7` on E, `y = -530.5` on W) | **`15.59`** (`±0.04`) | **`16.30`** (`±0.04`) | **Light-buff / tan brick** with recessed panel joints & silver/dark metal coping; **medium-gray membrane** | 3 diamond roof-drain crickets along `y ≈ -526`; small RTU/exhaust clusters at `x = 18..32` (`z ≤ 18.0 m`) and `x = 48.5..53.6, y = -526..-522` (`z ≤ 19.1 m`). |
| **5. NW 2-Story Studio Pavilion** | `x = 14.47..24.79`, `y = -519.4..-508.64` | **`10.70`** (`±0.10`) | **`11.35`** (`±0.10`) | **Light-buff / tan brick**; **medium-gray membrane** | Screened mechanical/exhaust well in S half (`PTF_p13` louvered grate; `z_equip ≤ 15.1 m` near `16.3 m` wall). |
| **6. NE 2-Story Mallett & Scene Shop** | `x = 66.65..91.30, y = -520.0..-512.3` (`B1/C8`) + `x = 91.30..108.83, y = -521.5..-508.6` (`C10`) | **`10.74`** (`±0.08`) | **`11.45`** (`±0.08`) | **Light-buff / tan brick**; **medium-gray membrane** | Small exhaust mushrooms (`z ≤ 13.8 m` max, mostly `~11.5 m`). |
| **7. Central-West L-Penthouse (`Box A`)** | **W lobe:** `x = 31.08..47.42, y = -544.45..-529.64`<br>**E lobe:** `x = 47.51..74.55, y = -544.50..-534.12` | **`21.01`** (`±0.05`) | **`21.75`** (`±0.10`) | **Pale gray/off-white horizontal-ribbed metal panels** + white coping; **medium-gray membrane** | 5-column louver bank on S wall (`x ≈ 33..38, z ≈ 18.2..20.5 m`); 2 small vents at `x ≈ 53.8, y ≈ -538.5` (`z ≤ 22.38 m`). |
| **8. Hansen Theatre Fly Tower** | `x = 74.52..101.18`, `y = -545.00..-534.55` (`26.66 × 10.45 m`) | **`23.48`** (`±0.04`) | **`24.46`** (`±0.05`) | Tan/buff masonry collar `z = 14.7..17.5 m`, **white/light-gray horizontal-ribbed metal panels** `z = 17.5..24.46 m`, white coping; **gray membrane** | **4 rectangular stage smoke hatches in a 2×2 grid** (`x = 85.5..92.5, y = -540.5..-536.8`, top `z = 23.85 m`, peak `24.39 m`). |
| **9. North Outdoor Canopy & `C10` Dock** | **Canopy:** `x = 24.5..66.7, y = -520.0..-510.5`<br>**`C10` Dock:** `x = 81.5..91.4, y = -513.0..-504.5` | **`5.10`** (`±0.05`)<br>**`~5.00`** | **`5.25–5.40`** | Steel-column canopy w/ dark gray membrane & skylight (`x ≈ 35, y ≈ -514`); enclosed light-buff masonry `C10` dock bay | Flat low roofs in north shadow. |


---

## 4. Per-face & per-floor opening schedules, depth profiles & signature details

Every dimension below is marked **Measured** (from FID 72, LiDAR, or orthographic CAD plans/sections) or **Calibrated / Estimated** (proportionally scaled from rectified/perspective photos against LiDAR parapet datums, with stated uncertainty).

### 4.1 South (Wood St Plaza) Concave Facade (`v134 -> v057`, `x = 21.17 -> 98.91`, parapet `z = 12.52 m`)

Walking **west-to-east** (`x = 21.17` SW acute corner to `x = 98.91` SE acute corner; concave arc peaks north at `y = -565.37` near `x = 50.5`):

| Zone (West -> East) | Campus `X` span (m) | Width / rhythm | Vertical `Z` span (m) | Mullion grid, doors, canopies & reveal depth | Sources |
| --- | --- | --- | --- | --- | --- |
| **SW solid brick pier** | `21.17 .. 24.0` | `~2.8 m` solid | `0.00 .. 12.52` | Warm russet-brown brick to sharp SW acute corner (`~82°`). | `PTF_p08/p10`, `Pinola_2024_2` |
| **West 2-story bays `W1, W2, W3`** (`C13` offices & W plaza entry) | `24.0 .. 38.6` (`W1`: `24.0..27.8`; `W2`: `29.4..33.2`; `W3`: `34.8..38.6`) | **3 bays** (`~3.8 m` wide each, `~1.6 m` brick piers) | `0.00 .. 5.60` (`±0.20`, Calibrated vs `F02 = 5.49 m`) | Each bay has **3 columns** (`narrow ~0.85 m | wide center ~2.10 m | narrow ~0.85 m`) split at **`z ≈ 3.00 m`** by a **projecting flat pale-silver aluminum canopy** (`~0.18 m` fascia, `~1.1 m` S projection, `~4.2 m` width):<br>• **Below canopy (`z = 0..2.90 m`):** `W1, W2` have 3 cols × 2 rows fixed glass; **`W3` (`x = 34.8..38.6`, aligned with `x = 36.5` sidewalk)** has an **entrance door assembly** in the left/center columns + sidelights.<br>• **Above canopy (`z = 3.10..5.60 m`):** 3 cols × 2 rows (lower tall vision row + upper ~0.75 m transom row). Glass inset `~0.18 m` from brick plane. | **M:** `PTF_p08/p10`, 2023 ortho<br>**P:** `P1` (`W3` close-up), `Pinola_2024_2` (all 3 bays), `P4` |
| **West-central blank brick field** | `38.6 .. 45.67` | `7.07 m` solid | `0.00 .. 12.52` | Warm russet-brown brick divided by vertical & horizontal recessed control joints (`~3.5–4.3 m` W × `~2.5 m` H panel grid). | `P1`, `REA_01`, `P4` |
| **7 Central Tall 3-Story Glazed Bays (`Bays 1–7`, Mennen Lobby)** | `45.67 .. 74.09` (`28.42 m` total, centered at `x = 59.88` vs wall midpoint `59.8`) | **7 bays** (`2.83 m` wide each) + **6 brick piers** (`1.45 m` wide each), pitch **`4.28 m` o.c.** | `0.15 .. 10.20` (`±0.20`, Calibrated vs `12.52 m` parapet & `F03 = 10.36 m`) | **Mullion grid per bay:** **3 columns** (`0.65 m | 1.53 m | 0.65 m`) × **6 primary horizontal bands** (`P1`, `REA_01`):<br>• **Row 1 (`z = 0.0/0.15 .. 2.25 m`):** Door/ground height.<br>• **Row 2 (`z = 2.25 .. 3.05 m`):** `0.80 m` transom band aligning with vestibule roofs.<br>• **Rows 3–6 (`z = 3.05 .. 10.20 m`):** **4 equal tall upper rows** (`~1.79 m` each; note `F02 = 5.49 m` falls behind the mullion between Rows 3 & 4!).<br>**Base condition by bay (`P1`, `REA_01`, `PTF_p08`):**<br>• **`Bay 1` (`x = 45.67..48.58`) & `Bay 7` (`x = 71.19..74.09`):** **Projecting 1-story silver aluminum-panel vestibule boxes** (`2.85 m` W × **`1.82 m` S projection** × **`3.05 m` H**), solid silver metal side cheeks, south face with centered **double aluminum-and-glass doors + narrow left/right sidelights + upper transom** (`Pinola_2024_1`).<br>• **`Bay 3` (`x ≈ 54.2..57.1`) & `Bay 5` (`x ≈ 62.8..65.6`):** **Flush double aluminum-and-glass doors** in the `1.53 m` center column (`z = 0.0..2.25 m`).<br>• **`Bays 2, 4, 6`:** Flush fixed glazing down to a `~0.15 m` low curb/sill (`no doors`). | **M:** FID 72 `v075..v112`, `PTF_p08/p10`<br>**P:** `P1`, `REA_01`, `P2`, `Pinola_2024_1` |
| **Raised facade sign** | `~46.5 .. 73.5` (centered over `Bays 1–7`) | `~27.0 m` run | `10.65 .. 11.08` (`±0.15`, Calibrated) | Pin-mounted brushed silver/warm-white dimensional letters (`~0.05 m` deep): **`YUE-KONG PAO HALL of VISUAL and PERFORMING ARTS`** (exact mixed case: lowercase `of` and `and`, no bullet; caps `~0.42 m`, lowercase `~0.28 m`). | `P1`, `P2`, `P4`, `Pinola_2024_1` |
| **East-central blank brick field** | `74.09 .. 81.5` | `~7.4 m` solid | `0.00 .. 12.52` | Warm russet-brown brick with matching recessed control-joint grid. | `P1`, `REA_01`, `P3` |
| **East 2-story bays `E1, E2, E3`** (`A2/A4` lobby & E plaza entry) | `81.5 .. 95.2` (`E1`: `81.5..85.1`; `E2`: `86.6..90.2`; `E3`: `91.6..95.2`) | **3 bays** (`~3.6 m` wide each, `~1.5 m` brick piers) | `0.00 .. 5.60` (`±0.20`, Calibrated) | Symmetric eastern counterpart to `W1–W3` (`PTF_p08/p10`): three `3-column` 2-story glazed openings (`z = 0..5.60 m`). **`E3` (`x = 91.6..95.2`, aligned with `x = 91.5` east sidewalk)** has double glass entry doors + a **projecting flat pale-silver aluminum canopy at `z ≈ 3.00 m`** (`P3` crop, `Pinola_2024_1`). `E1, E2` are fixed 2-story windows (`P1` right crop shows `E1` flush without projecting canopy, or shallow head trim). | **M:** `PTF_p08/p10`, 2023 ortho<br>**P:** `P1`, `P3`, `Pinola_2024_1` |
| **SE solid brick pier** | `95.2 .. 98.91` | `~3.7 m` solid | `0.00 .. 12.52` | Warm russet-brown brick meeting the SE acute corner (`~79°`). | `P3`, `PTF_p08` |

- **Set-back 3rd-Floor South Wall (`y = -544.4`, rising from `10.71 m` south roof to `16.30 m` / `21.75 m`, Measured in plan `PTF_p12`):**
  - **West studio segment (`x = 18.0..31.1`, light-buff brick up to `16.30 m`):** 4 punched studio windows + 1 centered roof-access door (`[win] [win] [door] [win] [win]`, windows `z ≈ 11.5..13.8 m` Estimated).
  - **Central faculty-office segment (`x = 31.1..74.5`, below the `21.75 m` ribbed penthouse):** **7 punched 2-lite office windows** (`z ≈ 11.5..13.8 m` Estimated) along `F03`; above `z ≈ 16.0 m`, the wall transitions to **pale gray horizontal-ribbed metal panels** (`z = 16.0..21.75 m`) featuring a **5-column × 2-row dark mechanical louver bank** at `x ≈ 33.0..38.5, z ≈ 18.2..20.5 m` (`PTF_p01`).

---

### 4.2 West (Marsteller St) Facade (`x = 14.05..21.17`, `y = -566.94 -> -508.64`)

Walking **south-to-north** (`PTF_p01` 1633 px twilight + `FRP_01` + `PTF_p06/p08/p10/p12`):

1. **SW Slanted Studio Wall (`v134 (21.17, -566.94) -> v135 (17.73, -542.49)`, length `24.69 m`, parapet `z = 12.55 m`):**
   - Material: **Warm russet-brown brick** with horizontal & vertical recessed control joints and thin dark/silver parapet coping.
   - Openings (**Measured count = 3**, Calibrated sizes `±0.15 m`): **3 tall rectangular curtain-wall studio windows**, centered along the `24.69 m` wall (`~3.10 m` wide each, separated by `~2.3 m` brick piers, `~5.4 m` end piers; `z_sill ≈ 1.50 m` [~20 brick courses], `z_head ≈ 9.35 m`, height `~7.85 m`, recessed `~0.18 m`).
   - Mullion grid per window: **3 columns** (`0.75 m | 1.60 m | 0.75 m`) × **5 horizontal rows** from bottom to top: Row 1 (`~0.85 m` bottom hopper/transom), Row 2 (`~2.05 m` F1 vision), Row 3 (`~0.85 m` spandrel band hiding `F02 = 5.49 m` slab), Row 4 (`~2.05 m` F2 lower vision), Row 5 (`~2.05 m` F2 upper vision). Clear silver anodized aluminum frames.
2. **West 4-Story Glass Curtain-Wall Stair Tower (`x = 14.05..19.15, y = -541.36..-530.47`, `5.10 m` W proj × `10.89 m` N-S, roof `z = 14.72 m`, curb `14.95 m`):**
   - **West face (`10.89 m` wide × `14.72 m` tall):** **6 equal columns** (`~1.81 m` each) × **9 horizontal rows** (`3 rows per story × 3 stories`; top Row 9 `z ≈ 13.3..14.7 m` is translucent blue-green spandrel/clerestory glass). **Double silver aluminum-and-glass entry doors** occupy the **northernmost 2 columns** (`cols 1–2`, `y ≈ -534.1..-530.5`) of Row 1 (`z = 0.0..2.25 m`), approached by a concrete walk/steps (`PTF_p01`, `PTF_p08`, OSM node `8726374637`).
   - **South & North return faces (`5.10 m` deep × `14.72 m` tall):** **3 equal columns** (`~1.70 m` each) × **9 rows**; Row 9 (`z ≈ 13.3..14.7 m`) uses **dark charcoal opaque spandrel glass** (`PTF_p01`).
   - **Visible interior through glazing (`PTF_p01`, `FRP_01`):** Open steel switchback stairs + landings, backed at `x = 19.15` by a **vibrant terracotta/vermilion red-orange wall** (important exterior-glazing visual cue!).
3. **NW Light-Buff Brick Wing (`v143 (14.47, -530.47) -> v145 (15.18, -508.64)`, length `21.85 m`):**
   - Material: **Smooth light-buff / tan brick** with floor-level horizontal control joints (`z ≈ 5.5 m, 10.4 m`) and dark-bronze metal coping.
   - **South 3-story half (`y = -530.47..-519.4`, length `11.1 m`, parapet `z = 16.30 m`):** **1 paired window unit per floor on `F1, F2, F3`** (`3 units` stacked vertically near `y ≈ -525`). Each paired unit (`~2.4 m` total width × `~1.8 m` height; sills `z ≈ 1.2, 6.5, 11.4 m` Calibrated `±0.2 m`) comprises **two `~1.05 m` wide windows separated by a `~0.30 m` central mullion/pier**, each with a lower horizontal hopper bar (`PTF_p01`).
   - **North 2-story pavilion (`y = -519.4..-508.64`, length `10.8 m`, parapet `z = 11.35 m`):** Steps down cleanly from `16.30 m` to `11.35 m`; **1 identical paired window unit per floor on `F1` and `F2`** (`2 units` stacked vertically near `y ≈ -514`, `PTF_p01`).

---

### 4.3 East (Sheetz St) Facade (`x = 98.91..108.83`, `y = -569.69 -> -509.24`)

Walking **south-to-north** (`P3` 7376 px Commons panorama + `PTF_p08/p10/p12` + LiDAR):

1. **SE Slanted Theatre Wall (`v057 (98.91, -569.69) -> v056 (104.03, -545.54)`, length `24.69 m`, parapet `z = 12.53 m`):**
   - Material: **Warm russet-brown brick** matching the South & SW wing, thin pale/brown metal parapet coping.
   - Signature blind niches (**Measured count = 3** in `P3_east_flytower_connector_crop.jpg`): Because the windowless Nancy T. Hansen Theatre auditorium (`A2`) sits immediately behind this wall, the 3 tall studio-window bays of the SW wall are expressed here as **3 tall recessed blind-brick niches** (`~3.0 m` wide × `~7.5 m` tall, `z ≈ 1.8..9.3 m` Calibrated `±0.25 m`, spaced evenly along the northern/central two-thirds of the wall):
     - Each niche has **flushpale-cream precast/limestone vertical jamb surrounds** (`~0.35 m` wide on left & right) + a **dark charcoal-gray rectangular steel/louver lintel band** (`~0.55 m` tall) at the head, enclosing a recessed (`~0.15–0.20 m` deep) **vertical-corbel/stack-panel brick infill** (`P3` crop).
   - Ground-level north-end recess (`x ≈ 102.5..104.0, y ≈ -546.2..-544.3`): Recessed **double egress door** from Hansen stage/house (`PTF_p08`).
2. **East 4-Story Glass Curtain-Wall Stair Tower (`x = 102.52..107.99, y = -544.42..-533.71`, `5.15 m` E proj × `10.73 m` N-S, roof `z = 14.71 m`):**
   - Symmetric architectural twin of the West Glass Stair Tower (`P3` crop + `PTF_p08–p13`): **6 columns × 9 rows** on the East (`10.73 m`) face, **3 columns × 9 rows** on the `5.15 m` South & North returns, silver anodized aluminum mullions, blue-gray reflective/transmissive glass with dark top spandrel band, and **ground-level double exit doors** on its **North return / NE corner** (`y ≈ -533.7`, opening onto concrete steps down to Sheetz St grade `-0.64 m`, `PTF_p08` & OSM node `8726374630`).
3. **NE Light-Buff Wing — East Sheetz St Face (`v045 (107.99, -533.71) -> v043 (108.83, -509.24)`, length `24.48 m`):**
   - **South 3-story spine end (`y = -533.71..-521.47`, length `12.24 m`, parapet `z = 16.30 m`):** Light-buff brick; `PTF_p08` shows a **double egress door** just north of the stair tower (`y ≈ -532.5`) opening to exterior concrete steps, and `PTF_p12` shows **1 punched 3rd-floor window** (`z ≈ 11.4..13.2 m` Estimated).
   - **North 2-story Scene Shop `C10` (`y = -521.47..-509.24`, length `12.24 m`, parapet `z = 11.45 m`):** Steps down from `16.30 m` to `11.45 m` (light-buff brick). `PTF_p08` shows exterior exit stairs along the base, and `PTF_p10` (`Second Level Plan` + `PTF_p09` interior shop photo) shows **3 paired high clerestory windows** (`z ≈ 7.2..9.0 m` Estimated) spaced evenly along this `12.24 m` upper shop wall!

---

### 4.4 North (Service Drive / Loading Dock) Facade (`y = -520.8..-504.5`, `x = 15.18 -> 108.83`)

Verified from orthographic CAD plans (`PTF_p05, p06, p08, p10, p12, p13`), `PTF_p09` interior `C10` photo, 2018/2023 leaf-off orthophotos, and 2018 LiDAR (**0 ground-level street photos exist**; sill/head heights marked *Estimated* from the verified NW buff-wing module `±0.25 m`):

1. **NW 2-Story Pavilion North Wall (`x = 15.18..24.79, y = -508.64..-508.97`, length `9.62 m`, parapet `z = 11.35 m`, light-buff brick):**
   - `PTF_p08` & `p10`: Blank masonry north wall with an exterior recessed areaway grate along its base (`PTF_p08`), plus **1 ground service door** on its east return (`x = 24.6, y ≈ -511`).
2. **North-Central 3-Story Recessed Spine (`x = 24.54..66.65, y = -519.43..-520.79`, length `42.13 m`, parapet `z = 16.30 m`, light-buff brick) + `5.10 m` Covered Work Court:**
   - **Ground (`F1`, `z = 0..5.10 m`, `PTF_p08`):** Sheltered beneath the **`5.10 m` flat steel-column canopy** (`x = 24.5..66.7, y = -520.0..-510.5`, supported by steel columns along `y ≈ -511.2`, an angled screen wall from `(28, -509)` to `(46, -514)`, and a small angled kiln shed at `x ≈ 42..46`). Along `y = -520.0` are **4 service/studio exit doors** (3 single doors at `x ≈ 29, 39, 49` + 1 double door at `x ≈ 64` at the stair base).
   - **Second Floor (`F2`, `z ≈ 6.5..8.3 m` Est., `PTF_p10`):** Solid from `x = 24.5..45`; **4 punched studio windows** (`2 pairs`) between `x ≈ 46..64`.
   - **Third Floor (`F3`, `z ≈ 11.4..13.2 m` Est., `PTF_p12`):** **13 regular punched windows** distributed across all studio/classroom bays from `x ≈ 17` to `x ≈ 105` along the continuous `y = -520.0..-521.5` 3rd-floor north wall (**note:** above the `10.74 m` NE roof `x = 66.7..108.4`, this 3rd-floor north wall at `y ≈ -520.8` is exposed from `z = 10.74 m` to `16.30 m` and carries **5 of those 13 windows** overlooking the NE roof!).
3. **Mallett Theatre (`B1`) & Dressing (`C8`) North Wall (`x = 66.65..91.30, y = -512.26..-513.10`, length `24.37 m`, parapet `z = 11.45 m`, light-buff brick):**
   - **`B1` segment (`x = 66.7..81.5`):** Windowless acoustic black-box wall on `F1 & F2` (`PTF_p08, p10`).
   - **`C8 / C10` Loading Dock Projection (`x = 81.5..91.4, y = -513.0..-504.5`, roof `z ≈ 5.0 m`):** 1-story enclosed **Peter Schneider Loading Dock** (`PTF_p08` blue `C10` north projection) with raised truck dock & overhead coiling loading door facing the north/east apron; above its `5.0 m` roof on `F2` (`y = -513.0, x = 82..91`, `PTF_p10`) are **2 punched `C6` costume-shop windows** (`z ≈ 6.5..8.3 m` Est.).
4. **NE Scene Shop (`C10`) North Wall (`x = 91.45..108.83, y = -508.64..-509.24`, length `17.39 m`, parapet `z = 11.45 m`, light-buff brick):**
   - `F1` (`PTF_p08`): Solid double-height shop wall (adjacent to loading dock).
   - `F2` high zone (`PTF_p10` + `PTF_p09` photo): **3 paired high clerestory windows** (`z ≈ 7.2..9.0 m` Est.) matching the 3 East `C10` clerestory windows!

---

## 5. Facade-specific material & colour map (multi-lighting comparison)

Cross-comparing diffuse shade (`Commons_sign_soffit_2016`), neutral twilight (`PTF_p01`), bright midday sun (`P1`, `REA_01`), and low morning sun (`P2`, `P3`) resolves all apparent brick-color shifts (*uncalibrated sRGB references for procedural shading only, not colorimetric measurements*):

1. **Foreground Wing Brick (South Curved Plaza Wall + SW Studio Wall + SE Theatre Wall, `z = 0..12.53 m`):**
   - **Warm medium-dark russet / tan-brown wire-cut face brick** (approx. daylight albedo sRGB `#8B6248` to `#9A6E50`; looks golden-ochre in raking morning sun `P3/FRP_01` and deeper russet-brown in midday/twilight `P1/REA_01/PTF_p01`, distinctly browner/lighter than Hawkins Hall's dark maroon-red brick in `P1` background). Running bond with recessed medium-gray mortar and crisp dark-brown recessed control joints (`~3.5–4.3 m × ~2.5 m` grid). **No limestone base plinth** exists on the building wall (brick runs down to grade/paving; the first-pass model's white base strips were erroneous interpretations of plaza benches!).
2. **Rear 3-Story Spine & NW/NE Wings Brick (`y > -544`, `z = 0..16.30 m`):**
   - **Distinctly lighter warm buff / cream-tan brick** (approx. sRGB `#C2AE8E` to `#CBB799`, proved side-by-side against the russet-brown foreground brick under identical twilight illumination in `PTF_p01` and morning sun in `P3`), with recessed panel control joints and thin dark-bronze/gray metal coping.
3. **High Fly Tower (`z = 17.5..24.46 m`) & Central-West Penthouse (`Box A`, `z = 16.0..21.75 m`):**
   - **Off-white / light cool-gray horizontal-ribbed architectural metal panels** (approx. sRGB `#DCE0E3` in sun, `#B8C0C6` in shade; rib pitch `~0.25–0.30 m` horizontal corrugations, crisp white prefinished metal coping `P3`, `REA_01`, `PTF_p01`), sitting atop a `z = 14.7..17.5 m` smooth tan/buff collar (`#C8B594`).
4. **Curtain-Wall Frames, Vestibules & Canopies:**
   - **Clear-anodized / satin silver-white aluminum** (`#C8CDD2`, low roughness ~0.28, metallic ~0.75) for all mullions, transoms, projecting `3.05 m` entry vestibules (`Bays 1 & 7`), and `3.00 m` flat canopies (`W1–W3, E3`). Perforated warm-champagne metal underside soffits (`Commons_sign`).
5. **Glazing:**
   - **Cool blue-gray / blue-green low-E architectural glass** (approx. tint `#4A6B7C`, moderate exterior reflection + subtle interior transmission). Dark charcoal spandrel glass (`#232A30`) in Row 9 of the stair-tower return faces; **terracotta red-orange (`#B8432A`)** interior core wall visible inside the West & East glass stair towers (`PTF_p01`, `FRP_01`).
6. **Roof Membranes (Current post-2023 state, `Indiana_Orthophotos_2023_2018`):**
   - **South Curved Wing (`10.71 m` deck):** **Bright white TPO membrane** (`#E2E4E6`) + white sheet-metal HVAC ductwork (`x = 71.5..76.0`).
   - **All other roof decks (`13.48 m`, `14.71 m`, `15.59 m`, `10.70–10.74 m`, `21.01 m`, `23.48 m`, `5.10 m`):** **Medium warm-gray / weathered charcoal EPDM membrane** (`#5A5B58`) with bright white/silver perimeter metal copings.

---

## 6. Interior evidence note & glazing-support rules (Exterior-only mode, brief 1.6)

Per `AGENT_BRIEF.md` section 1.6, interior modeling is out of scope, and existing interior objects in `massing_yue_kong_pao_hall_a3cb766.blend` are retained unless they clip/mar exterior glazing views. For the repository's interior-evidence inventory:
- **Public interior evidence recovered in cache (`helper_arch/PurdueTheatreFacilities.pdf`):** Full Lower, 1st, 2nd, and 3rd Level composite room plans (pp. 6, 8, 10, 12), Hansen Theatre seating/lobby plans & longitudinal section (pp. 14–17), Mallett Theatre plans & lateral section (p. 19), 14 official Jon Denker / Purdue CAPS interior photographs of Hansen Theatre, Mennen Lobby, Mallett Theatre, Scenery Lab, Costume Lab, Lighting Lab, and Recording Studios (pp. 7, 9, 11, 14–16, 18, 20), plus room-number donor records in `purdue_hist_db.html`.
- **Exterior glazing-support constraints for the modeler:** Place interior floor slabs strictly at **`z = 0.00 m` (`G`), `z = 5.49 m` (`F02`), and `z = 10.36 m` (`F03`)** (with `F04` at `15.59 m` in the central spine) so slabs align behind horizontal spandrel mullions and never slice across clear vision lites on the South 7 tall bays, SW 3 studio windows, or `6×9` glass stair towers. Include open switchback stair flights and the **terracotta red-orange core wall** behind the West & East glass stair towers.
