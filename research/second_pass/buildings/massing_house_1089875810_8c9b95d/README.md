# Second-Pass Architectural Research Dossier — Stewart Cooperative House (`SOST`, 800 Northwestern Ave.)

- **Asset ID:** `massing_house_1089875810_8c9b95d`
- **Rank:** 139 (Tobin second-pass rebuild)
- **Building Name:** Stewart Cooperative House (formerly Rochdale Cooperative House)
- **Address:** 800 Northwestern Ave., West Lafayette, IN 47906 (NE corner of Northwestern Ave. & Dodge St., directly across Northwestern Ave. from Mackey Arena)
- **Purdue GIS Record:** `BuildingShapesZip4` FeatureServer Layer 0, `FID = 802`, `BLDG_ABBR = SOST`, `Shape__Area = 449.52 m²` (ground footprint area `260.02 m²`, 16-vertex polygon)
- **Manifest Contract (`modular/manifest.json`):**
  - `scene`: `Building_massing_house_1089875810_8c9b95d`
  - `collection`: `Asset_massing_house_1089875810_8c9b95d`
  - `placement_transform`: `identity; object coordinates retained in campus world space`
  - Local building frame derived from exact FID 802 East wall (`v04 -> v03`):
    - `OX = -105.301473 m`, `OY = +676.582782 m`, `THETA_U = +2.587513°` (CCW from Campus East `+X`)
    - Footprint span: `U = 0.000 .. 12.322 m` (`12.32 m` E-W; main rectangular body `U = 1.32 .. 12.32` = `11.00 m` wide + two projecting semi-octagonal West bay towers `U = 0.00 .. 1.32`), `V = 0.000 .. 22.859 m` (`22.86 m` N-S)

---

## 1. Verified Primary Sources (`24` artifacts in `audit/massing_house_1089875810_8c9b95d/second_pass/sources/`)

1. **Purdue GIS FID 802 Exact 16-Vertex Footprint (`baseline/footprint_gis_fid802.json`):** Exact corners defining the `11.00 × 22.86 m` rectangular block plus twin symmetrical projecting **semi-octagonal West limestone bay towers** at `V = 5.10..9.35 m` (South tower) and `V = 17.06..21.23 m` (North tower).
2. **Esri World Imagery z19 Aerial + FID 802 Overlay (`esri_z19_fid802_overlay.jpg`):** Proves Northwestern Ave. runs along the **West** side (Mackey Arena across to the West), Dodge St. runs along the **South** side with curved walkway leading directly to the **South Sun Porch** entrance (`V = 0.00`), and the roof features a distinctive **flat/low-crowned central upper roof deck (`U = 5..10, V = 7..20`)** framed by steep gabled/mansard slate-shingle skirts and twin North dormers.
3. **Indiana 2018 5-ft 3DEP LiDAR NDHM (`ndhm_heights_2018.json`, tile `in2018_29951885_12_ndhm.tif`):** Measured real-world heights above grade (`Z = 0.00 m`):
   - **South Sun Porch Eave (`V = 0.00`):** `4.05 m` (`3.82–4.11 m` LiDAR)
   - **Main 2F Wall Eaves (West `U = 1.32`, North `V = 22.86`):** `6.65–7.10 m`
   - **West Semi-Octagonal Castellated Bay Tower Parapets:** `7.05 m` (capped below the 3F gable windows)
   - **East 3F Tudor Half-Timbered Shed Dormer Eave (`U = 12.32, V = 10..16`):** `10.05 m` (`9.97–10.16 m` LiDAR)
   - **Main Cross-Gable Ridges & Central Upper Roof Deck (`V = 7..20`):** **`11.80 m`** (`11.65–11.85 m` LiDAR)
   - **Monumental South Limestone Chimney (`U = 4.6..6.6, V = 3.2..4.8`):** **`13.20 m`** (`13.08–13.22 m` LiDAR)
   - **North Limestone Chimney (`U = 7.8..9.4, V = 19.2..20.5`):** **`13.45 m`** (`13.32–13.52 m` LiDAR)
4. **8 April 2026 Leaf-Off Encircling Google Street View Photos (`sv_01..sv_08`, `sv_probes.json`):** Complete unobstructed 4-elevation photographic proof:
   - **South Elevation (`sv_05`, `sv_01`, `sv_06`):** Iconic sweeping **bell-cast / catslide gray-slate shingle roof** curving from `11.80 m` down to `4.05 m` over the **3-bay segmental-arched South Sun Porch** (center arched glazed entrance door w/ concrete steps & black iron handrail + twin wide dark-bronze segmental-arched picture windows w/ warm limestone/stucco aprons); central **Tudor half-timbered horizontal shed dormer** (tan stucco + dark-brown vertical timbering + wide dark-framed window) below the **13.20 m limestone chimney**; 2 small upper attic eyebrow dormers near ridge; diagonal herringbone-wood **`STEWART [blue ichthys] COOPERATIVE HOUSE / EST. 1986`** lawn sign in raised dark mulch bed at SW corner.
   - **West Elevation (`sv_02`, `sv_04`, `sv_08`):** Coursed warm buff-tan Indiana limestone ashlar; **twin steep limestone cross-gables** (`V = 5.1..9.35` & `17.06..21.23`) each fronted by a **2-story projecting semi-octagonal castellated limestone bay tower** w/ tall dark-framed windows on all 3 faces, stepped parapet coping, and centered 3F gable window above; arched dark-oak entry door in the North bay tower w/ stone steps; recessed center patio (`V = 9.35..17.06`) w/ raised stone terrace wall, white Adirondack chairs, wide 1F picture window, paired 2F windows, and **2 steep slate-clad 3F shed dormers** in the central roof slope.
   - **North Elevation (`sv_04`, `sv_08`):** Symmetric 3-bay coursed limestone facade with daylight basement windows, 3 tall 1F dark-framed windows, 3 tall 2F windows, and **twin Tudor half-timbered gabled dormers** straddling the **13.45 m North limestone chimney**.
   - **East Elevation (`sv_06`):** Mirror-twin steep limestone cross-gables, dramatic curved SE catslide roof profile + 4th wide segmental-arched window on the East side of the South Sun Porch, **long 3F Tudor half-timbered shed dormer** (tan stucco + dark-brown vertical timber battens + 4 windows) spanning between the twin gables, and **3-story black steel zigzag exterior fire escape** bolted to the NE gable end.
5. **14 Official Stewart Cooperative Photos (`official_about_stewart_sign.jpg`, `official_about_rochdale.jpg`, `tour_01..tour_12`):** Authentic interior architecture & finishes:
   - **1F Grand Foyer (`tour_03`, `tour_08`):** Dark walnut hardwood floor, tall crisp **white vertical beadboard wainscoting** (`1.85 m`) + warm taupe upper frieze & white crown molding, **column-framed recessed U-shaped cushioned window seat** under the wide West picture window w/ powder-blue curtains, patterned blue rug, black cube bookcase w/ books & trophies, console table, mirror, and red `EXIT` sign.
   - **1F Great Room / South Sun Porch (`V = 0..5.10`), Dining Room, Commercial Kitchen (`tour_11`) & Study:** Sun-drenched South arched-window Great Room w/ fireplace hearth (directly beneath the `13.20 m` chimney!), cozy sofas, coffee table, piano & cross/faith wall art; beadboard Dining Hall w/ long fellowship tables; Commercial Cooperative Kitchen w/ weekly meal-plan board (`tour_11`), stainless range, hood, prep island, double fridge & 3D recessed sink.
   - **2F & 3F Sister Suites & Bay Tower Rooms (`tour_01`, `tour_09`, `tour_10`):** Custom **white wooden lofted study-bunks** (loft bed above wide study desk + twin black 5-star swivel chairs), sage-green NW bay tower study lounge (`tour_09`) w/ slate-blue sofa & bay-window desk, terracotta-rust SW bay tower lounge (`tour_10`) w/ daybed & pillows looking across Northwestern Ave. toward Mackey Arena, tiled 2F/3F Community Bathrooms w/ 3D recessed vanity basins, mirrors, stalls & showers, plus 3F attic dormitory/hallways w/ the painted **Psalm 3:5 mountain mural door** (`tour_06`) & red `EXIT` signs (`tour_05`).
   - **Basement Level (`tour_04`, `tour_12`):** Cheerful light robin's-egg blue **Laundry Room** w/ teal wall bubbles, commercial white top-load washers & front-load Speed Queen dryers w/ chrome exhaust ducts, folding table & dusty-blue `5×4` detergent cubby wall (`tour_12`); Basement Chapter / Devotional Fellowship Room; Basement Bathroom & Mechanical/Storage Room.

---

## 2. Planned Second-Pass Build Architecture (`revision_r01` Targeting `10.0 / 10.0`)

- **Exact 4-Level Vertical Datum (calibrated to LiDAR):**
  - `Z_BSM = -2.20 m` (Walkable Basement slab top; ceiling `Z = +0.55 m`, daylight windows on North/East/West!)
  - `Z_GRADE = 0.00 m` (Site grade; raised lawn berm + concrete South entry steps & West stone stairs)
  - `Z_F1 = +0.75 m` (First Floor finished top; ceiling `Z_F1_CLG = 3.70 m`)
  - `Z_F2 = +3.90 m` (Second Floor finished top; ceiling `Z_F2_CLG = 6.60 m`)
  - `Z_F3 = +6.80 m` (Third Floor Attic finished top; flat collar ceiling `Z_F3_CLG = 9.40 m`, tucked cleanly below `11.80 m` main roof!)
  - `Z_RIDGE = 11.80 m` (Exact LiDAR central roof deck & twin cross-gable peaks), `Z_CHIM_S = 13.20 m`, `Z_CHIM_N = 13.45 m`.
- **Zero-Defect Geometry & Shader Discipline (Built-In From Day 1):**
  - Exact 16-vertex FID 802 alignment (`identity` Campus World Space), thin-sheet non-TIR `STW_Glass`, 100% procedural PBR + 6 self-contained packed RGBA PNGs (`STW_LawnSign_Tex`, `STW_PsalmDoor_Tex`, `STW_MealBoard_Tex`, `STW_DaysRemember_Tex`, `STW_FaithArt_Tex`, `STW_RugBlue_Tex`), 100% native invisible Cycles `AREA` lights paired with physical luminaires in EVERY room/hall/stairwell, 4-sided white interior window casings/reveals (ZERO raw exterior limestone indoors!), continuous baseboards/beadboard, grounded stairwells w/ monolithic sloped soffits & code guardrails, and verified **`0` diff-mat / `0` same-mat polygon SAT (`<= 6.0 mm`)** & **`0` blocked glazing** before rendering!
