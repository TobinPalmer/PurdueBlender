# Second-Pass Research Dossier — Rank 169: Eleanor B. Shreve Residence Hall (`massing_shreve_hall_06d270a`)

## 1. Identity, History & Manifest Contract
- **Official Name:** Eleanor B. Shreve Residence Hall (`SHRV`, Purdue GIS `BuildingShapes` `FID = 258`, `BUILDING_1 = 1191`)
- **Address:** 1275 Third Street (bounded by Third Street to the north, MacArthur Drive to the west, Earhart Drive to the east, and the Earhart–Shreve service court to the south), West Lafayette, IN 47906-4268
- **Built / Opened:** **1970** (designed by **Walter Scholer & Associates** as Purdue's architectural twin to Earhart Hall across the south service court, mirrored north-for-south so Shreve's ceremonial limestone colonnade & twin entry porticos face **North** onto Third Street). Named for **Eleanor Burns Shreve** (educator, author, and wife of Purdue chemical engineering pioneer R. Norris Shreve). Today Shreve Hall houses ~870 co-ed students on single-gender floors and is home to Purdue's flagship **University Residences Support Center (URSC)** (academic computer lab, collaborative study hall, conference & meeting rooms) occupying the central 2-story North colonnade commons.
- **Manifest / Master Placement Contract (`modular/manifest.json`):**
  - **Asset File:** `modular/buildings/massing_shreve_hall_06d270a.blend`
  - **Scene:** `Building_massing_shreve_hall_06d270a`
  - **Collection:** `Asset_massing_shreve_hall_06d270a`
  - **Kind / Coordinate Frame:** `massing` — **identity campus world coordinates** (meters: X East, Y North, Z Up; campus origin `40.4274, -86.9137`).
  - **Purdue GIS FID 258 World Bounds (24-vertex exact footprint polygon):**
    - `X = [-998.293, -912.158]` (`86.135 m` E–W)
    - `Y = [-104.985, -30.641]` (`74.344 m` N–S)
    - Center `(-955.226, -67.813)`, principal axis `+0.318°` CCW (~cardinal).
  - **Purdue GIS Floor Elevation Schedule (`FID 258` raw attributes, in feet):**
    - `B = -11.3 ft (-3.44 m)`, `F01 = 0.0 ft`, `F02 = 8.7 ft (2.65 m)`, `F03 = 17.4 ft (5.30 m)`, `F04 = 26.1 ft (7.96 m)`, `F05 = 34.8 ft (10.61 m)`, `F06 = 43.5 ft (13.26 m)`, `F07 = 52.2 ft (15.91 m)`, `F08 = 60.9 ft (18.56 m)`, `R = 69.5 ft (21.18 m)`.

---

## 2. Major Architectural Corrections Over Legacy First-Pass (`29.0 m` Uniform 10-Story Extrusion)
The legacy first-pass asset misread Purdue GIS `NUM_LEVELS = 10` (`B + F01..F08 + R`) as 10 stories above grade and extruded the entire 86.1 m × 74.3 m footprint flat up to `29.0 m`. Direct cross-verification against **Indiana 2018 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`)**, **Esri z19 leaf-off aerial**, **14 rectilinear Google Street View captures (`sv_01..14`, including April 2026 leaf-off North facade views)**, and **published exterior/interior photographs** establishes Shreve Hall's true multi-tiered H-plan architecture:

### A. Surveyed 2018 Indiana 3DEP LiDAR NDHM Height Schedule (`ndhm_heights_shreve_2018.json`, EPSG:2966)
| Structural Zone | World XY Envelope (m) | LiDAR NDHM (m) | Modeled Roof / Parapet Z (m) |
| :--- | :--- | :---: | :---: |
| **West 8-Story Residential Tower** | `X [-998.29, -985.85], Y [-104.98, -31.07]` | `20.75–20.83` | **21.00 m** (roof deck `20.72 m`, coping `21.00 m`) |
| **East 8-Story Residential Tower** | `X [-924.60, -912.16], Y [-104.54, -30.64]` | `20.71–21.04` | **21.00 m** (roof deck `20.72 m`, coping `21.00 m`) |
| **West & East Tower Rooftop Penthouses** | `X [-994,-987]` & `[-924,-916]`, `Y [-65,-45]` | `25.81–25.85` | **25.85 m** (fluted pale-silver metal + caged steel ladder) |
| **North 2-Story URSC Colonnade Pavilion** | `X [-974.66, -936.10], Y [-54.5, -41.04]` | `6.28–6.65` (med `6.42`) | **6.45 m** (limestone cornice + 11 vertical limestone fins) |
| **NW & NE Covered Entry Porticos** | `X [-986.2,-974.6]` & `[-936.1,-924.5]`, `Y [-54.5,-44.5]` | `5.02–5.22` (med `5.15`) | **5.15 m** (flat limestone canopy + brick parapet + 2-tier steps) |
| **Central 2-Story Main Commons Block** | `X [-986.0, -924.5], Y [-70.5, -54.5]` | `7.37–7.84` | **7.50 m** |
| **Central N–S Elevated Spine** | `X [-964.5, -945.7], Y [-91.8, -54.5]` | `7.84–8.69` | **8.40 m** |
| **Central Rooftop Mechanical Penthouse** | `X [-960.5, -951.5], Y [-88.0, -60.0]` | `11.26–11.68` | **11.55 m** (fluted pale-silver metal penthouse, `sv_01/02/04/06`) |
| **SW & SE Low 1-Story Wings** | `X [-986.0,-964.5]` & `[-945.7,-924.5]`, `Y [-85.7,-70.5]` | `3.96–4.15` | **4.20 m** (red brick w/ limestone coping) |
| **South Loading Dock Canopy & Bay** | `X [-961.3, -948.7], Y [-97.6, -91.8]` | `4.26` | **4.35 m** (dark metal canopy, freight dock, roll-up doors) |

### B. Exact Per-Face & Per-Floor Window / Opening Schedule (Verified from `sv_01..14`, `shreve_entrance_photo_ref`, `esri_z19`)
1. **Tower Vertical Stack (BOTH West & East Towers — EXACTLY 8 Floors Above Grade):**
   - **Ground Level (`F1`, `Z = 0.00..2.30 m`):** Smooth pale **Indiana Bedford Limestone ashlar base** with recessed 3-tier silver-aluminum awning windows and crisp projecting limestone belt course (`Z = 2.15..2.32 m`).
   - **7 Upper Residential Floors (`F2..F8`, `Z = 2.32..21.00 m`, `7 × 2.63 m` + `0.27 m` coping):** Warm Purdue russet-red running-bond brick piers alternating with **continuous full-height recessed vertical ribbons** of 3-tier silver/white aluminum awning windows and **warm pale-taupe / buff-gray opaque spandrel panels** (`sv_02`, `sv_07`, `sv_08`, `sv_13`).
   - **Roofline:** Pale white/light-gray membrane roof with thin silver-aluminum coping (`Z = 21.00 m`), topped by the **20 m × 6 m fluted pale-silver metal rooftop mechanical penthouse** (`Z = 21.00..25.85 m`, North-of-center `Y = -65..-45`) and dark roof walkway/duct pad extending south (`esri_z19`).
2. **Outer Long Tower Facades (West face on MacArthur Dr `sv_07..09`; East face on Earhart Dr `sv_05`, `sv_11..13`, `73.85 m`):**
   - **Exact Symmetric 22-Bay Structural Rhythm:**
     - `2` vertical window-and-spandrel columns (North end)
     - `[2-bay Solid Brick North Stairwell Shaft]` — **0 upper windows**; centered **white double exit door** in limestone surround atop **5 concrete steps** w/ tubular handrails (`sv_07`, `sv_05`)
     - `14` continuous vertical window-and-spandrel columns across the middle (`sv_05`, `sv_08`, `sv_12`)
     - `[2-bay Solid Brick South Stairwell Shaft]` — **0 upper windows**; symmetric white double exit door + 5 concrete steps (`sv_13`)
     - `2` vertical window-and-spandrel columns (South end)
   - Total per outer long facade: **18 vertical columns × 8 floors = 144 windows** + **2 stairwell exit portals**.
3. **Tower Short End Walls (`12.04 m` wide — NW, NE, SW, SE):**
   - **EXACTLY ONE (1)** centered full-height vertical window-and-spandrel column (1 limestone base + 7 brick upper) on all 4 end walls (`sv_03`, `sv_04`, `sv_10`, `sv_13`, `sv_14`).
   - **Signature Lettering (`sv_02`, `sv_03`, `shreve_entrance_photo_ref`):** Brushed-aluminum dimensional letters **`SHREVE HALL`** mounted on the courtyard-facing half of BOTH the East Tower and West Tower North end walls just above the limestone belt course (`Z ≈ 3.45 m`). Absent on South end walls.
4. **Inner Courtyard-Facing Tower Walls (`sv_02`, `sv_06`):**
   - **North projecting wing (`Y = -45.4..-31.1`, `14.3 m`):** **5 vertical window-and-spandrel columns** (all 8 floors, `sv_02`, `sv_06`).
   - **Central core above Commons (`Y = -85.6..-45.4`, `40.2 m`):** **SOLID BLANK RED BRICK** (`0` windows, `sv_06`).
   - **South projecting wing (`Y = -104.9..-85.6`, `19.3 m`):** **6 vertical window-and-spandrel columns** (all 8 floors, `sv_06`).
5. **North Ceremonial Commons & URSC Colonnade Facade (3rd Street, `sv_01..06`, `shreve_entrance_photo_ref`):**
   - **NE & NW Covered Residential Entry Porticos (`Z = 5.15 m`):** 2-tier broad concrete entry stairs (5 lower steps -> landing -> 5 upper steps) with bright silver aluminum central & side handrails; 2 tall square Indiana limestone piers supporting a flat overhanging limestone-fascia canopy (with recessed light-well cutout near tower brick wall & square soffit downlights); low red-brick parapet above; broad silver-aluminum glazed lobby entrance wall with paired white/silver glass double doors, sidelights, and transoms.
   - **Central North 2-Story URSC Colonnade Pavilion (`X = -974.66..-936.10`, `Z = 6.45 m`):**
     - **East End (`X = -939.6..-936.1`):** Solid buff **Indiana limestone corner volume** rising full 2-story height flush with the roof cornice (`sv_01`, `sv_03`).
     - **10 Recessed 2-Story Glazed Colonnade Bays (`X = -971.4..-939.6`):** Framed by **11 projecting vertical buff Indiana limestone fins** (`0.40 m × 0.65 m`) and continuous overhanging limestone cornice (`Z = 6.45 m`). **Bay 1 (Eastmost)** features paired white/silver glazed double **URSC entrance doors** at ground level + tall 2F glazing above; **Bays 2..10** feature continuous 1F clear study-hall glazing, warm pale-taupe horizontal spandrel panels, and tall 2F clear glazing (central silver vertical mullion + upper horizontal transom).
     - **West End (`X = -974.66..-971.4`):** Solid **red-brick return wing** with **1 small vertical 2F silver window** (`sv_04`, `sv_06`).
   - **North Courtyard Terrace:** Concrete retaining wall framing the raised shrub/mulch terrace directly north of the colonnade, ADA ramp with tubular handrails, symmetric X-crossing concrete sidewalks to 3rd Street, picnic tables, courtyard lamp posts, and trimmed boxwood hedges along tower limestone bases.

---

## 3. Complete Walkable Native-Lit Interior Program (Shreve Hall Official Amenities)
Verified from Purdue University Residences (`purdue_shreve_page.html`, `purdue_ursc_page.html`, `purdue_shreve_ursc_interior_2021.jpg`, `purdue_shreve_closet_diagram.png`):
1. **Main 1F Residence Lobby, 24-Hour Front Desk & Mailroom (North Porticos & Central 1F):**
   - Warm mid-century speckled **terrazzo floor**, warm walnut wall paneling, curved **24-Hour Front Reception Desk** with dual staff monitors, **Purdue Shreve Hall / Eleanor Burns Shreve** heritage wall tribute plaque, mailbox/package wall, and seating alcoves.
2. **University Residences Support Center (URSC — 1F & 2F North Colonnade Commons, `purdue_shreve_ursc_interior_2021.jpg`):**
   - **1F Collaborative Study Hall & Purdue IT Computer Lab:** Brightly lit open study pavilion overlooking the 10-bay North limestone colonnade — white structural columns, rows of collaborative maple study tables with ergonomic rolling chairs, **Purdue IT PC & Mac computer lab bank**, whiteboard walls, and **URSC Reception / Checkout Desk** (`purdue_shreve_ursc_interior_2021.jpg`).
   - **2F Upper URSC Overlook, Private Study & Classroom Meeting Rooms:** Sunlit 2F glass-walled private group study rooms, **HDMI TV collaborative booths**, two classroom-style conference/meeting rooms with presentation screens, and open mezzanine study tables overlooking Third Street.
3. **Formal Grand Lounge, Piano Alcove, Recreational Room, Student Kitchenette & Central Laundry (Central Core 1F/2F):**
   - **Grand Formal Lounge:** Mid-century sofas, upholstered armchairs, walnut coffee tables, area rugs, **grand piano**, and fireplace/feature wood wall.
   - **Student Recreation Room:** Slate **billiards table**, **ping-pong table**, lounge TV media wall, and vending alcove.
   - **Student Community Kitchenette:** Wood shaker cabinetry, quartz counters, 3D recessed stainless sink, stove/oven, microwave, refrigerator.
   - **Central Laundry Room & South Service Core:** Rows of stainless front-load commercial washers & dryers, folding tables, and South loading dock freight vestibule.
4. **West & East 8-Story Residential Towers (All 8 Levels `F1`–`F8` Partitioned, Representative Floors Fully Furnished & Natively Lit):**
   - Double-loaded central N–S residential corridors anchored by **4 enclosed switchback concrete/terrazzo stairwells** (aligned strictly to the 4 solid-brick exterior stairwell shafts & white exit portals!) and **twin central elevator lobbies**.
   - **Standard Double Student Dorm Rooms (`11.5' × 16'` = `3.51 m × 4.88 m`, aligned strictly on brick piers -> 0 blocked glazing):** Lofted/twin wood-frame beds with Purdue gold/navy bedding & pillows, paired oak study desks with ergonomic chairs, desk lamps & laptops, built-in dressers with mirrors, walk-in closets (`purdue_shreve_closet_diagram.png`), and area rugs.
   - **Floor Study Lounges** at tower ends/cores and **Stacked Tiled Community Restrooms & Showers** (4-wall ceramic tile, multi-basin quartz vanities w/ 3D recessed sinks & mirrors, floor-pilastered toilet stalls w/ 3D ceramic toilets, and tiled shower stalls) tucked inside the blank-brick mid-core.

---

## 4. Primary Sources Indexed (`audit/massing_shreve_hall_06d270a/second_pass/sources/`)
All **30 primary sources** are archived locally with SHA-256 checksums in `source_index.json`:
- `purdue_building_shapes_shrv_fid258.json` (Purdue GIS FID 258, 24-vertex exact polygon + official floor elevation table `B, F01..F08, R`)
- `ndhm_heights_shreve_2018.json` & `ndhm_shreve_height_map.png` (2018 Indiana 5-ft 3DEP LiDAR NDHM, `in2018_29951885_12_ndhm.tif`)
- `esri_z19_shreve_clean.png` & `esri_z19_shreve_gis_overlay.png` (Esri World Imagery z19 leaf-off aerial + GIS overlay)
- `sv_01..sv_14` + `gsv_shots_meta.json` (14 verified rectilinear Google Street View captures covering North 3rd St April 2026 leaf-off, NW/NE corners, West MacArthur Dr, East Earhart Dr, and SW/SE obliques)
- `purdue_shreve_ursc_interior_2021.jpg`, `purdue_ursc_banner.jpg`, `purdue_shreve_closet_diagram.png`, `purdue_shreve_room_dto.jpg`, `purdue_shreve_desk.jpg`, `purdue_shreve_loft.jpg`, `purdue_shreve_bed.jpg`, `shreve_entrance_photo_ref.jpg`, `purdue_shreve_page.html`, `purdue_ursc_page.html`

### Explicit Uncertainties & Evidence Limits
- **South Interior Service Court Facade:** Google Street View does not enter the private Earhart–Shreve service parking lot; the South 4.2 m low wings, 8.4 m central spine, 11.55 m central penthouse, and 4.35 m dark metal loading dock canopy are verified from Esri z19 leaf-off aerial (`esri_z19_shreve_clean.png`), 2018 Indiana 3DEP LiDAR NDHM (`ndhm_heights_shreve_2018.json`), Purdue GIS FID 258 exact stepped dock notches, and the SW/SE corner GSV views (`sv_10`, `sv_14`).
- **Private Residential Floor Plans:** Individual student room assignments and back-of-house service room partitions are evidence-consistent architectural reconstructions calibrated to Purdue's published `11.5' × 16'` room standard, closet/furniture diagrams, URSC interior photography, and Shreve's verified exterior window/stairwell/blank-core structure.
