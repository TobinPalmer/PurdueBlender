# Chi Omega (Chi Beta Chapter) — Second-Pass Research Dossier

- **Asset ID:** `massing_chi_omega_a9eb08d`
- **Building Name:** Chi Omega Sorority — Chi Beta Chapter (`BLDG_ABBR: SOCO`)
- **Address:** 402 Waldron Street, West Lafayette, IN 47906 (NE corner of Waldron St & 5th St)
- **Scene / Collection / Root:** `Building_massing_chi_omega_a9eb08d` / `Asset_massing_chi_omega_a9eb08d` / `AssetRoot_massing_chi_omega_a9eb08d`
- **Coordinate System:** Identity transform in Purdue campus world space (`ORIGIN_LAT=40.4274, ORIGIN_LON=-86.9137`), matching exact 14-vertex Purdue ArcGIS `BuildingShapesZip4` **FID 781** footprint (`704.18 m²`, `25.84 m E–W × 30.47 m N–S`).
- **Baseline Backup:** `audit/massing_chi_omega_a9eb08d/second_pass/baseline/massing_chi_omega_a9eb08d_baseline.blend` + `footprint_ccw.json`.

---

## 1. Verified Geospatial & LiDAR Measurements

### 1.1 Exact GIS FID 781 Footprint (`footprint_ccw.json`)
- **World XY Bounds:** `X = [-336.8065, -310.9678]` (`25.839 m`), `Y = [113.8360, 144.3034]` (`30.467 m`).
- **Principal Wall Alignment:** Virtually cardinal, tilted `-0.136°` from East (`+U` = East along `v0->v1`, `+V` = North along `v1->v2`).
- **Origin for Local Construction Frame:** `v0 = (-336.0401, 113.8952)`, `THETA = -0.136°`:
  - **South Facade (5th St, `v0->v1`):** `u = [0.00, 24.87]`, `v = 0.00` (`24.87 m` long).
  - **East Facade (Alley, `v1->v2->v3->v4`):** `u = 24.87` (`v = 0.00..9.35`, SE gable), stepping `+0.14 m` East to `u = 25.01` (`v = 9.35..27.69`, 3-story NE flat-roofed wing).
  - **North Facade (`v4->v5->v6->v7`):** NE wing `u = [12.39, 25.01]` at `v = 27.69`; stepping `+2.72 m` North to NW 1-story sun room `u = [4.04, 12.39]` at `v = 30.42`.
  - **NW Terrace Edge (`v7->v8->v9`):** Sun room West wall `u = 4.04, v = [22.78, 30.42]` (`7.63 m`), returning West to Main block NW corner `u = -0.14, v = 22.78`.
  - **West Facade (Waldron St, `v9->v10->v11->v12->v13->v0`):** Symmetrical 3-part front (`22.78 m` total): North bay `5.47 m`, projecting monumental portico (`u = -0.78`, `11.86 m` wide, `v = [5.46, 17.32]`), South bay `5.46 m`.

### 1.2 Measured Roof Heights — Indiana 2018 3DEP LiDAR NDHM (`ndhm_heights_2018.json`)
Source: `in2018_29951885_12_ndhm.tif` (5 ft × 5 ft normalized digital height model, EPSG:2968). The prior first-pass model estimated `eave=7.8 m, peak=10.3 m`, severely under-measuring the true steep Colonial Revival roof:
- **Main West 2.5-Story Block (`u = [0.0, 13.5]`, `v = [0.0, 22.78]`):**
  - Main cornice / eave height: **`7.90 m`** (LiDAR `7.8–8.0 m`).
  - Continuous West rooftop balustrade parapet: **`7.90–8.85 m`**.
  - Steep N–S main gable ridge (`u ≈ 8.2 m`): **`13.70 m`** (LiDAR `13.5–13.7 m`, ~38° pitch).
  - Twin broad red-brick chimneys straddling the ridge: **North chimney `14.80 m`** (LiDAR `14.79 m`), **South chimney `14.50 m`** (LiDAR `14.48 m`).
- **South-East 2.5-Story E–W Gabled Wing (`u = [13.5, 24.87]`, `v = [0.0, 9.35]`):**
  - Eave height: **`7.90 m`**, E–W ridge line (`v = 4.68 m`): **`12.50 m`** (LiDAR `12.4–12.6 m`).
- **North-East 3-Story Flat-Roofed Rear Addition (`u = [12.39, 25.01]`, `v = [9.35, 27.69]`):**
  - Classical white cornice `9.45–9.75 m`, flat roof deck **`9.70 m`**, white-coped parapet **`10.00 m`** (LiDAR `9.6–10.0 m`).
  - Rooftop stair/mechanical bulkhead (`u ≈ 21..23, v ≈ 12..17`): **`11.15 m`** (LiDAR `11.0–11.2 m`).
- **North-West 1-Story Sun Room / Conservatory (`u = [4.04, 12.39]`, `v = [22.78, 30.42]`):**
  - Cornice & flat roof terrace deck: **`4.15 m`** (LiDAR `4.1–4.2 m`), wrapped by a white rooftop terrace balustrade **`4.15–5.10 m`** (LiDAR `4.9–5.3 m`).

---

## 2. Verified Exterior Architecture (20 Sources, April 2026 Leaf-Off Street View + Orthophoto)

### 2.1 Architectural Style & Palette
Classic **1920s Georgian / Southern Colonial Revival** sorority chapter house in rich reddish-brown variegated running-bond brick, crisp painted-white wooden classical trim/columns/balustrades/cornices, warm buff Indiana limestone sills & flat-arch keystones, deep charcoal-black louvered exterior shutters (West front outer bays & NW sun room), and weathered medium-grey slate shingle steep gable roofs contrasting with dark charcoal EPDM membrane on the 3-story NE flat-roofed rear wing.

### 2.2 Facade-by-Facade Fenestration Inventory
1. **West Front (Waldron St — `sv_01`, `sv_02`, `sv_05`, `sv_06`, `sv_16`):**
   - Strictly symmetrical **5-bay facade**.
   - **Monumental Full-Height 2-Story Portico (`v = [5.46, 17.32]`):** Supported by **4 pairs (8 total) of slender square white classical columns** with molded plinths and capitals, carrying a crisp white classical entablature bearing centered dark-bronze **`Χ Ω`** Greek letters on the frieze, crowned by a **continuous white rooftop balustrade** running across all 22.78 m of the West eave (wrapping both SW and NW flat-roofed 1-bay corner terraces).
   - **Main Entry Portal (Bay 3, Center):** Recessed warm-mahogany paneled double/single entrance framed by a white pilastered classical surround with **`402`** house number on the frieze, narrow flanking sidelights, brass carriage lanterns, and a decorative **miniature white balustraded Juliet balcony** seated directly on the door entablature beneath the 2F center window.
   - **1F Windows:** 4 tall **round-arched 6-over-6 white sash windows with radial fanlight arches** (Bays 1, 2, 4, 5) — Bays 1 & 5 flanked by dark charcoal louvered shutters; dark wood porch benches inside the portico under Bays 2 & 4.
   - **2F Windows:** 5 **rectangular 6-over-6 white sash windows** (Bays 1–5) — Bays 1 & 5 with dark charcoal shutters.
   - **3F / Attic Band:** Continuous white-trimmed horizontal attic clerestory/shed-dormer window band nestled cleanly behind the central rooftop balustrade beneath the steep grey-slate main roof slope, flanked by twin tall brick chimneys (`14.50 m` S, `14.80 m` N).
2. **South Facade (5th St — `sv_07`, `sv_08`, `sv_09`, `sv_10`):**
   - **7 symmetrical bays** divided cleanly into 3 architectural segments:
     - **Bay 1 (SW 1-bay corner terrace, `u = 0.0..3.8`):** Flat-roofed at `Z = 7.90 m` with white rooftop balustrade wrapping from the West front; 1F round-arched fanlight window + 2F rectangular 6-over-6 window, both with white limestone keystones & sills.
     - **Bays 2–4 (Main South Brick Gable End, `u = 3.8..13.5`):** Steep triangular red-brick gable rising to `Z = 13.70 m` with crisp white raking cornice & eave returns; 1F = 3 tall round-arched fanlight windows; 2F = 3 rectangular 6-over-6 windows; **3F/Attic centerpiece = grand triple Palladian (Venetian) window** (tall arched center sash flanked by rectangular sidelights, continuous limestone sill).
     - **Bays 5–7 (SE Gabled Wing, `u = 13.5..24.87`):** Steep grey-slate South slope rising to `Z = 12.50 m` with **3 symmetrical hipped/shed white-framed attic dormers** aligned above the 3 bays; 1F = 3 tall round-arched fanlight windows; 2F = 3 rectangular 6-over-6 windows; dark vertical downspout marking the seam between gable and wing.
3. **East Rear Facade (East Alley — `sv_10`, `sv_11`, `sv_12`, `sv_13`, `sv_14`):**
   - **South third (`v = 0.0..9.35`):** Completely blank solid red-brick triangular gable end wall with crisp white raking cornice & eave returns.
   - **North two-thirds (`v = 9.35..27.69`, 3-story NE flat-roofed wing):** Steps `+0.14 m` East; topped by crisp white classical frieze & parapet cap (`Z = 10.00 m`); features a prominent **recessed semicircular brick arched portal/service entry** on 1F right at the South junction (`v ≈ 10.5..12.8`), secondary service door + utility windows further North on 1F, and **4 crisp vertical columns of rectangular 6-over-6 white sash windows** on 2F and 3F.
4. **North Facade & NW Sun Room (`sv_03`, `sv_04`, `sv_14`, `sv_15`, `sv_16`, `indiana_ortho_gis_overlay.jpg`):**
   - **NW 1-Story Brick Sun Room (`u = 4.04..12.39, v = 22.78..30.42`):** 1-story (`4.15 m`) brick conservatory with white cornice, continuous white rooftop terrace balustrade (`5.10 m`), 2 shuttered colonial windows facing West onto the patio, and 2–3 colonial windows + terrace door facing North.
   - **Main North Brick Gable (`v = 22.78`, rising above Sun Room):** Red-brick triangular gable rising to `13.70 m` with 2F/3F colonial windows.
   - **NE 3-Story Flat-Roofed Wing North Wall (`u = 12.39..25.01, v = 27.69`):** 3 stories tall (`10.00 m`) with crisp white cornice and 3 vertical bays of 6-over-6 colonial windows across 1F–3F.

---

## 3. Complete Walkable 3-Level Interior Program (100% Native Illumination)

Floor datums aligned precisely to window sills/heads and LiDAR roof heights:
- **Floor 1 (Grand Public & Dining Level):** `Z_FLR = 0.45 m`, `Z_CLG = 3.85 m` (`3.40 m` clear Georgian ceiling height; 1F arched windows `Z = 1.05..3.35 m`).
  - **Grand Entry Foyer & Sweeping Colonial Staircase** (center West, directly inside the 402 front doors: black-and-white checkered marble/terrazzo floor, paneled cream wainscoting, arched transoms, grand oak & white-spindle staircase ascending to 2F with continuous code-compliant handrail & dense vertical balusters, brass chandelier).
  - **Formal Living Parlor / Drawing Room** (SW quadrant: tall arched windows along Waldron & 5th St, classical white-mantel brick fireplace directly aligned with the South brick chimney, tufted sofas, Persian rug, grand baby-grand piano, wainscot paneling, built-in bookshelves).
  - **Library / Study Salon & Sun Room Conservatory** (NW quadrant + NW 1-story sun room: fireplace aligned with the North brick chimney, walnut study tables & reading armchairs, floor-to-ceiling bookcases; bright glass-lined 1-story Sun Room conservatory with wicker/upholstered lounge seating & potted palms).
  - **Formal Chapter Dining Hall** (SE wing along 5th St: sunlit by 3 tall South arched windows, long formal banquet dining tables with upholstered Chi Omega cardinal-and-straw accents, sideboard buffet, brass chandeliers).
  - **Commercial Chapter Kitchen & Rear Service Vestibule** (NE wing 1F, connected to Dining Hall via swinging butler's pantry doors and to the East brick arched rear portal: stainless prep islands, 6-burner commercial range + exhaust hood, double-door stainless reach-in coolers, recessed double sink, dish shelving, rear service stairwell & ADA powder room).
- **Floor 2 (Chapter Room, Study Lounge & Residential Suites):** `Z_FLR = 4.25 m`, `Z_CLG = 7.45 m` (`3.20 m` clear ceiling height; 2F windows `Z = 5.05..6.85 m`).
  - **Upper Stair Hall & Front Gallery** (West center, open to the grand staircase with code-compliant 3-sided white-spindle balustrade, study alcoves, portrait gallery, access onto the NW 2F rooftop sun-terrace door).
  - **Formal Chapter / Study Lounge** (SW corner & center-south overlooking 5th St: chapter meeting table, tiered upholstered seating, cardinal/straw banner crest, whiteboard/display credenza).
  - **Double-Loaded Residential Corridors** connecting West main block, SE wing, and NE 3-story wing, with **Code-Compliant Main & Rear Stairwells** (dense vertical balusters, plastered soffits, landing sconces).
  - **Furnished Sorority Bedrooms** (warm hardwood/carpeted floors, twin/loft beds with crisp bedding & throw pillows, study desks with task lamps & ergonomic chairs, dressers, closets, framed art).
  - **Tiled Multi-Fixture Community Bathroom** (NE wing interior: ceramic tile wainscot & mosaic floor, marble multi-basin vanity with recessed oval porcelain basins, gooseneck faucets, wall mirrors, pilastered toilet stalls with overhead headrail, tiled shower stalls, ADA grab bars).
- **Floor 3 (Attic Dormer Suites & NE 3F Residential Wing):** `Z_FLR = 7.85 m`, `Z_CLG = 9.50–10.60 m` (sloped white plaster ceilings cleanly sealed beneath the 13.70 m main & 12.50 m SE slate roofs, plus flat `9.45 m` ceiling in the 3-story NE wing).
  - **Palladian Window Study Suite** (South gable 3F, framed by the iconic triple Palladian window overlooking 5th St!).
  - **West Clerestory & South 3-Dormer Residential Suites** (furnished attic dormer bedrooms with sloped white plaster ceilings and dormer window nooks).
  - **NE Wing 3F Residential Corridor, Bedrooms & 3F Community Bathroom** + rear stairwell & roof hatch access.
