# Second-Pass Research Dossier — Rank 165: Amelia Earhart Residence Hall (`massing_earhart_hall_0f14209`)

## 1. Identity, History & Manifest Contract
- **Official Name:** Amelia Earhart Residence Hall (`ERHT`, Purdue GIS `BuildingShapes` `FID = 61`, `BUILDING_1 = 1044`)
- **Address:** 1275 First Street (bounded by First Street to the south, MacArthur Drive to the west, Earhart Drive to the east, and the Earhart–Shreve service court to the north), West Lafayette, IN 47906
- **Built:** **1964** by **Walter Scholer & Associates** (Purdue's iconic mid-century H-plan high-rise residence hall twin to Shreve Hall, built 1970). Named for aviation pioneer and former Purdue career counselor/aeronautics advisor **Amelia Earhart**; home of the student-run **Itasca Club** and the nationally award-winning **Earhart Dining Court** (2003 marketplace-style renovation by Scholer Corp. & Ricca Newmark Design, FCSI Award for Excellence in Design).
- **Manifest / Master Placement Contract (`modular/manifest.json`):**
  - **Asset File:** `modular/buildings/massing_earhart_hall_0f14209.blend`
  - **Scene:** `Building_massing_earhart_hall_0f14209`
  - **Collection:** `Asset_massing_earhart_hall_0f14209`
  - **Kind / Coordinate Frame:** `massing` — **identity campus world coordinates** (meters: X East, Y North, Z Up; campus origin `40.4274, -86.9137`).
  - **Purdue GIS FID 61 World Bounds (109-vertex polygon):**
    - `X = [-997.573, -911.430]` (`86.144 m` E–W)
    - `Y = [-209.650, -139.099]` (`70.551 m` N–S)
    - Center `(-954.501, -174.374)`, principal axis `-0.103°` (~cardinal).
  - **Baseline SHA-256 (first-pass 8.0/10 massing):** `4a5e0da6703f732583ffffc7a8697cd9515f84c6b9be1e0aefa0a0b1ec5f9994`

---

## 2. Major Architectural Corrections Over Legacy First-Pass (`8.0/10` Extruded Shell)
The legacy first-pass asset extruded the ENTIRE 86.1 m × 70.6 m GIS outline flat up to 24.75 m as one uniform 8-story brick block. Direct verification against **Indiana 2018 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`)**, **Esri z19 leaf-off aerial**, **15 rectilinear Google Street View captures (2019–2026)**, and **2 published exterior photographs** establishes the true multi-tiered H-plan architecture:

### A. Surveyed 2018 Indiana 3DEP LiDAR NDHM Height Schedule (`ndhm_heights_earhart_2018.json`, EPSG:2966)
| Structural Zone | World XY Envelope (m) | LiDAR NDHM (m) | Modeled Roof / Parapet Z (m) |
| :--- | :--- | :---: | :---: |
| **West 8-Story Residential Tower** | `X [-997.55, -985.20], Y [-209.48, -139.10]` | `20.75–21.15` | **21.00 m** (roof deck `20.72 m`, coping `21.00 m`) |
| **East 8-Story Residential Tower** | `X [-923.74, -911.43], Y [-209.65, -139.23]` | `20.72–21.14` | **21.00 m** (roof deck `20.72 m`, coping `21.00 m`) |
| **West & East Tower Rooftop Mechanical Penthouses** | `X [-994.3,-988.3]` & `[-920.6,-914.6]`, `Y [-194.5,-174.5]` | `25.82–25.98` | **25.85 m** (fluted pale-silver metal + steel ladder) |
| **Central South 10-Bay Colonnade & SW Dining Entrance Pavilion** | `X [-973.7, -935.3], Y [-199.15, -187.5]` (+ canopy to `-202.68`) | `6.35–6.49` | **6.45 m** (canopy `3.45 m`, upper parapet `6.45 m`) |
| **SW & SE Covered Residential Entry Porticos** | `X [-985.2,-973.7]` & `[-935.3,-923.7], Y [-197.4,-187.5]` | `5.0–5.3` | **5.10 m** (overhanging limestone canopy + brick parapet) |
| **Central Dining Court / Kitchen Main Mid-Block** | `X [-985.2, -923.7], Y [-187.5, -171.5]` | `7.14–7.70` | **7.50 m** |
| **Central N–S Elevated Core Spine** | `X [-963.6, -944.9], Y [-171.5, -144.5]` | `7.72–8.70` | **8.40 m** |
| **Central Rooftop Mechanical Penthouse** | `X [-957.6, -950.8], Y [-183.5, -155.0]` | `11.00–12.00` | **11.45 m** (ribbed pale metal penthouse visible in `sv_02`, `sv_15`) |
| **NW & NE Low 1-Story Kitchen / Service Wings** | `X [-985.2,-963.6]` & `[-944.9,-923.7], Y [-171.5,-154.8]` | `3.70–4.20` | **4.20 m** (red brick 1-story w/ limestone coping, `sv_12`) |
| **NW Projecting Service/Freezer Block & North Loading Dock** | `X [-974.2,-963.6], Y [-154.7,-142.7]` & dock `X [-959.6,-945.1]` | `4.07–4.60` | **4.50 m** (concrete loading bay, roll-up freight doors, canopy) |

### B. Exact Per-Face & Per-Floor Window / Opening Schedule (Verified from `sv_01..16`, `pinola`, `odyssey`)
1. **Tower Vertical Stack (BOTH West & East Towers — EXACTLY 8 Floors Above Grade):**
   - **Ground / Daylit Lower Level (`F1` / Ground, `Z = 0.00..2.30 m`):** Smooth pale **Indiana Bedford Limestone ashlar base** with recessed ground-floor windows (`Z = 0.25..1.85 m`) and crisp projecting limestone belt-course cap (`Z = 2.15..2.32 m`).
   - **7 Upper Residential Floors (`F2`..`F8`, `Z = 2.32..21.00 m`, `7 × 2.63 m = 18.41 m` + `0.27 m` coping):** Warm Purdue russet-red running-bond brick piers alternating with **continuous full-height recessed vertical ribbons** of 3-tier silver/white aluminum awning windows (`~1.22 m × 1.46 m`) and **warm pale-taupe / buff-gray opaque spandrel panels** between floors (`sv_06`, `sv_09`, `sv_11`, `pinola`).
   - **Roofline:** Thin silver-aluminum / limestone gravel-stop coping at `Z = 21.00 m`, topped by the **20 m long × 6 m wide fluted pale-silver metal rooftop mechanical penthouse** (`Z = 21.00..25.85 m`) with a vertical steel caged roof-access ladder on the outer side (`sv_05`, `sv_09`, `sv_10`).
2. **Outer Long Tower Facades (West face of West Tower `sv_05..07`; East face of East Tower `sv_09..11`, `70.40 m` long):**
   - **Exact Symmetric 22-Bay Structural Rhythm (`22 × 3.20 m = 70.40 m`):**
     - `2` vertical window columns (South end)
     - `[2-bay Solid Brick South Stairwell Shaft]` — **ZERO windows above**; centered **white double exit door** in limestone surround atop **5 concrete steps** with tubular steel handrails at base (`sv_05`, `sv_09`).
     - `14` continuous vertical window columns across the middle (`sv_06`, `sv_09`, `sv_10`, `sv_11`).
     - `[2-bay Solid Brick North Stairwell Shaft]` — **ZERO windows above**; symmetric white double exit door + 5 steps (`sv_07`, `sv_11`, `sv_16`).
     - `2` vertical window columns (North end).
   - Total per outer long facade: **18 vertical window-and-spandrel columns** × 8 floors = **144 windows** + **2 stairwell exit portals**.
3. **Tower Short End Walls (SW, SE, NW, NE — `12.20 m` wide, `sv_04`, `sv_12`, `sv_13`, `odyssey`):**
   - **EXACTLY ONE (1) centered vertical window-and-spandrel column** running full 8-story height (1 limestone base window + 7 brick upper windows) on all 4 end walls.
   - **Signature Lettering (East Tower South End Wall ONLY, `sv_04`, `sv_15`, `odyssey`):** Individual brushed-aluminum dimensional letters **`EARHART HALL`** mounted left of the centered window strip above the limestone belt course (`Z ≈ 3.35 m`). Verified ABSENT on West Tower South end wall (`sv_13`).
4. **Inner Courtyard-Facing Tower Walls (`sv_01`, `sv_02`, `pinola`):**
   - **South projecting wing (`Y = -209.5..-193.7`, `15.8 m`):** **5 vertical window-and-spandrel columns** (all 8 floors, `sv_02`, `pinola`).
   - **Middle core above Central Commons (`Y = -193.7..-154.8`, `38.9 m`):** **SOLID BLANK RED BRICK** (0 windows, verified in `sv_01`, `sv_02`).
   - **North projecting wing (`Y = -154.8..-139.2`, `15.6 m`):** **5 vertical window-and-spandrel columns** (symmetric to South inner wing, `sv_01`, `sv_02`).
5. **South Central Commons & Earhart Dining Court Facade (`sv_01`, `sv_02`, `sv_14`, `sv_15`, `pinola`, `odyssey`, GIS FID 61):**
   - **SW Covered Residential Entry Portico (`X = -983.1..-975.8`, `sv_02`):** 2 stout limestone piers supporting flat overhanging limestone-fascia canopy (`Z = 5.10 m`), wide **5-step concrete entry stairway**, and recessed dark-bronze glazed lobby vestibule with paired white/silver double doors.
   - **SW 3-Bay Earhart Dining Court Entrance Pavilion (`X = -973.7..-966.4`, `sv_02`, `pinola`):**
     - Upper 2F: **3 wide dark-glazed overlook bays** framed by limestone piers and capped by a dark bronze/copper-brown roof fascia (`Z = 6.45 m`).
     - Ground 1F: Projecting flat **Dining Court Entrance Canopy** (`Y` extending to `-202.68 m`, soffit `Z = 3.10 m`, bronze fascia `3.10..3.60 m` w/ silver drip edge), centered dark lettering **`EARHART DINING COURT`** on the warm buff limestone header beam above **2 pairs of silver-framed glass double doors + sidelights** (`pinola`).
     - **Signature Landmark — Amelia Earhart Bronze Statue (`pinola`, `sv_02`, `esri_z19`):** Standing centered on a circular brick-paver plaza directly south of the Dining Court doors (`X ≈ -969.7, Y ≈ -205.5`): sculpted **8-foot dark-patinated bronze statue of Amelia Earhart holding an airplane propeller**, mounted on a rounded buff **Indiana limestone pedestal** inscribed *"Amelia Earhart / Aviator, Mentor, Inspirer of Dreams"*.
   - **10-Bay South Limestone Fin Colonnade (`X = -966.5..-936.0`, `sv_01`, `sv_15`, `odyssey`, exact GIS FID 61 fins):**
     - **11 projecting vertical buff Indiana limestone fins** (`0.406 m` wide × `0.66 m` deep, spaced at exact `3.046 m` / `10.0 ft` centers from GIS FID 61) framing **10 recessed 2-story glazed bays**!
     - Each bay features tall upper dining/lounge glazing (split by 1 thin vertical silver mullion + 1 upper transom bar), a smooth warm pale-taupe horizontal spandrel panel across the 2F floor slab, and ground-level glazing below, topped by a continuous overhanging limestone cornice (`Z = 6.45 m`).
   - **SE Narrow Glazed Exit Bay (`X = -936.0..-932.5`, `sv_15`):** 2-story silver-framed glazed vertical bay with a single white/silver glass exit door at grade directly west of the SE portico.
   - **SE Covered Residential Entry Portico (`X = -932.5..-925.9`, `sv_15`):** Exact mirror of the SW residential portico (5 steps, limestone piers, recessed glazed vestibule + double doors, brick parapet).
6. **North Service Elevation & Loading Dock (`esri_z19`, `sv_12`, GIS FID 61):**
   - Low 1-story (`4.20–4.50 m`) red-brick NW & NE kitchen/receiving wings with limestone base and coping; recessed central **North Loading Dock** (`X = -959.6..-945.1, Y = -148.4..-143.8`) with elevated concrete dock platform, dual sectional steel freight roll-up doors, black rubber dock bumpers, steel canopy, and yellow safety bollards; rising behind to the `8.40 m` central brick core and `11.45 m` central ribbed-metal penthouse.
7. **Courtyard & Site Context (Within Earhart Ownership Parcel):**
   - Circular brick-paver Earhart Statue Plaza, concrete South courtyard walkways & low lawn retaining curb, organic multi-frond trimmed boxwood hedges lining the South colonnade and tower foundations (`sv_01`, `sv_02`, `sv_14`, `sv_15`), dark-bark mulch beds, courtyard pedestrian lamp posts (`pinola`, `sv_02`), and concrete tower stair entrance walks.

---

## 3. Complete Walkable Native-Lit Interior Program
1. **Central Commons Ground Floor / 1F (`Z = 0.00..3.15 m`) & 2nd Floor / Main Level (`Z = 3.30..6.20 m`):**
   - **Earhart Dining Court — Marketplace Serving Hall & Multi-Zone Dining (`1F` & `2F` South/Central):**
     - **Entry Check-In Vestibule & Host Podium** inside the SW Dining Court doors (`EARHART DINING COURT` + Purdue Dining swipe kiosk & **On-The-GO!** grab-and-go counter).
     - **Exhibition Marketplace Serving Stations** (warm maple architectural millwork, granite counters, stainless-steel hoods, sneeze guards, overhead station signs): **Mongolian Grill** (circular/curved griddle stir-fry focal island with ingredient bowls & woks), **Totally Italian** (brick-accented pizza oven & pasta counter), **American Grill** (flat-top burger/sandwich station), and **Salad Stop** (refrigerated granite salad island).
     - **Varied Dining Neighborhoods** along the sunlit 10-bay South Limestone Colonnade (`1F` & `2F` Main Dining overlooks): custom maple-and-upholstered **dining booths**, freestanding **4-top & 6-top maple tables** with curved-back dining chairs, and **high-top barstool counters**, demarcated by warm quarry-tile/wood-plank flooring transitions and dropped maple-slat acoustic ceiling soffits.
     - **North Commercial Kitchen, Dish Return & Loading Dock Core:** Stainless prep tables, commercial ranges/ovens, walk-in cooler doors, and direct access to the North Loading Dock.
   - **Main Residence Lobby, 24-Hour Front Desk & Grand Piano Lounge (SW/SE Portico Entrances & Central `1F/2F`):**
     - Speckled warm-ivory mid-century **terrazzo floor**, warm walnut wall paneling, curved **24-Hour Front Reception Desk** with dual monitors, mail/package cubbies, and crisp **`EARHART HALL`** / **`ITASCA CLUB`** / **Amelia Earhart aviation heritage tribute wall** (framed historic Electra 10E flight route & portrait plaques).
     - **Grand Formal Lounge & Study Hub:** Mid-century sofas, upholstered armchairs, walnut coffee tables, area rugs, **grand piano**, TV media wall, Purdue IT print/computer stations, and student kitchenette (shaker cabinets, quartz counter, 3D recessed stainless sink, microwave, fridge).
     - **Lower / Ground Utility & Central Laundry Room:** Rows of commercial stainless front-load washers & dryers, folding tables, vending alcove, and basement TV/recreation lounge (billiards & ping-pong).
2. **West & East 8-Story Residential Towers (All 8 Levels `F1`–`F8` Partitioned, Corridors Connected, Representative Floors Fully Furnished & Natively Lit):**
   - **Double-loaded central N–S residential corridors** running full length of both towers, anchored by **4 enclosed concrete-and-terrazzo switchback stairwells** (2 per tower matching the exact solid-brick stairwell shafts & exterior white exit doors!) and **central twin elevator lobbies** on every floor.
   - **Standard Double Student Dorm Rooms** (`11'6.5" × 16'4"` = `3.52 m × 4.98 m` per Purdue's official `earhart_standard_room_layout.svg`, subdivided strictly on opaque brick piers -> **0 blocked exterior glazing!**): furnished with twin/lofted beds (Purdue gold/navy linens & pillows), dual desks with curved-back chairs & laptops, built-in dressers with mirrors, walk-in closets, and area rugs.
   - **Floor Study Lounges** (central core overlooking inner walls / end-wall corridor windows) with collaborative study tables, whiteboards, and lounge seating.
   - **Stacked Tiled Community Restrooms & Showers** (in the blank-brick mid-core of each tower, aligned across floors): 4-wall glazed ceramic subway tile, multi-basin quartz vanities with 3D recessed porcelain sinks & mirrors, floor-pilastered toilet stalls (with ajar stall door & 3D ceramic toilets), and tiled shower stalls with chrome fixtures.

---

## 4. Primary Sources Indexed (`audit/massing_earhart_hall_0f14209/second_pass/sources/`)
All **24 primary sources** are archived locally with SHA-256 checksums in `source_index.json`:
- `purdue_building_shapes_erht_2026-10-26.geojson` & metadata (Purdue GIS FID 61, 109 vertices)
- `ndhm_heights_earhart_2018.json` (Indiana 2018 5-ft 3DEP LiDAR NDHM, `in2018_29951885_12_ndhm.tif`)
- `esri_z19_earhart_clean.png` & `esri_z19_earhart_gis_overlay.png` (Esri World Imagery z19 leaf-off aerial + GIS overlay)
- `pinola_earhart_daw05955_L_2026-10-12.jpg` & `odyssey_earhart_exterior_2015.jpg` (published exterior closeups)
- `earhart_standard_room_layout.svg` (official Purdue Housing standard double room diagram)
- `sv_01..sv_16` (15 verified rectilinear Google Street View captures covering South, SW, SE, West, NW, East, and NE faces across 2019–2026, with March 2026 leaf-off South/SE coverage)

### Explicit Uncertainties & Evidence Limits
- **North Loading Dock Street-Level View:** Google Street View does not enter the interior North Earhart–Shreve service parking lot; the North loading dock bay, low 4.2 m brick NW/NE kitchen wings, and central 8.4 m brick core are verified from Esri z19 leaf-off aerial (`esri_z19_earhart_clean.png`), 2018 Indiana 3DEP LiDAR NDHM (`ndhm_heights_earhart_2018.json`), Purdue GIS FID 61 exact dock notches (`v007..v024`), and the NE oblique (`sv_12`).
- **Private Residential & Back-of-House Interiors:** Internal partition layouts for private student dorm floors and commercial kitchen back-of-house are evidence-consistent architectural reconstructions calibrated to Purdue's official standard double room plan (`earhart_standard_room_layout.svg`), Purdue Dining Court documentation, and Earhart's verified exterior window/stairwell/blank-core geometry.
