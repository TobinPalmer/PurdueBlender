# Rank 104: Alpha Tau Omega Fraternity House — Gamma Omicron Chapter ("Maltese Manor")

- **Asset ID:** `massing_house_301840870_c45a5f4`
- **Address:** 314 N. Russell Street, West Lafayette, IN 47906 (SE corner of N. Russell St. & W. 4th St.)
- **National Register of Historic Places:** Listed March 20, 2002 — **NRHP #02000197**
- **Purdue GIS:** `FID 785` (`SOATO`, 17 vertices, `X=[-436.873, -413.695]`, `Y=[46.099, 83.938]`, orthogonal WORLD frame `OX=-425.2839, OY=65.0183, THETA=+1.4017°`)
- **Architect / Builder:** Robert Frost Daggett (1920 Collegiate Gothic / Tudor Revival Manor) & Allan V. Stackhouse; 1940s NE brick kitchen wing; 1963–1964 South brick addition
- **Manifest Contract (`kind = massing`, WORLD campus coordinates):**
  - `scene`: `Building_massing_house_301840870_c45a5f4`
  - `collection`: `Asset_massing_house_301840870_c45a5f4`
  - `root`: `AssetRoot_massing_house_301840870_c45a5f4` at `(0, 0, 0)`

## Ground-Truth Sources Archived (`22` SHA-256-indexed files)
All sources are archived in `audit/massing_house_301840870_c45a5f4/second_pass/sources/` (`source_index.json`):
1. **Purdue GIS BuildingShapes FID 785** (`purdue_gis_fid785.json`) & orthogonal geometry/LiDAR summary (`ato_geometry_lidar_summary.json`).
2. **2018 5-ft Indiana 3DEP LiDAR NDHM** (`in2018_29951885_12_ndhm.tif`) — exact surveyed roof, dormer, tower, kitchen wing, and chimney elevations across every bay.
3. **National Register of Historic Places Nomination #02000197** (`nrhp_02000197_nomination.pdf`) & **7 official NRHP exterior/interior photographs** (`nrhp_photo_01..07`: West crenellated tower & wall dormers, North chimney & half-timbered oriel bay, East rear addition & shed dormers, 1F Formal Living Room & limestone Tudor-arch inglenook fireplace, 1F polygonal flagstone foyer, grand polygonal-newel oak staircase w/ ascending ATO paddles, and ashlar limestone hearth lounge).
4. **2022 West Lafayette Historic Preservation Commission Review** (`west_lafayette_2022_historic_review.pdf` & `wl_2022_historic_district_map.png`).
5. **Esri World Imagery z19 & z20 aerials** (`esri_z19_context.jpg`, `esri_z20_tight.jpg`, `esri_z20_overlay.jpg`).
6. **6 Full-Color 2023-07 Google Street View captures** (`gsv_01..06`) proving authentic dark russet-chocolate clinker brick, warm buff Indiana limestone quoins/buttresses/archway, crisp **white multi-pane wood windows**, espresso half-timbered cream-stucco North oriel bay, dark slate roof shingles, and arched mahogany Gothic entry door.

## Major Second-Pass Corrections vs. Legacy 8.5/10 Asset
1. **LiDAR-Verified Vertical Profile:**
   - 1920 North Wing steep slate hip ridge raised from estimated `12.05 m` to LiDAR-verified **`13.10 m`** (eave `7.45 m`, West wall dormers `10.85 m`).
   - Crenellated Gothic Entry Tower corrected from oversized `12.14 m` down to LiDAR & photo-verified **`10.15 m`** parapet/merlons sitting cleanly below the main slate roof ridge (`nrhp_photo_01`, `gsv_03`).
   - Massive North Exterior Tapered Brick Chimney added at **`15.25 m`** matching 2018 LiDAR (`15.2–15.3 m`) and `nrhp_photo_02` (plus central chimney `13.85 m` and South chimney `13.10 m`).
   - 1-story NE Kitchen Wing raised to LiDAR-verified **`4.50 m`** flat parapet with North stainless exhaust blower (`nrhp_photo_02`) and East service door/stoop (`nrhp_photo_03`).
   - 1963 South Addition roof ridge **`12.00 m`** with authentic flush 3-story East brick wall (`9.55 m` per `nrhp_photo_03` & LiDAR) and East 3F shed dormer on the 1920 wing.
2. **True Materials & Crisp White Multi-Pane Windows (`gsv_01..04`):** Deep variegated chocolate-russet clinker brick, weathered buff Indiana limestone quoins/buttresses/archway/coping, **crisp white multi-pane wood windows** (replacing legacy dark mullions), espresso half-timbered & cream-stucco 2F North Oriel Bay, variegated dark charcoal-slate shingles, and arched walnut/mahogany Gothic entry door w/ wrought-iron lanterns & raised `Α Τ Ω` crest.
3. **Full NRHP-Authentic 3-Floor Fraternity Interior (Zero Schematic Labels/Cams/Fonts):**
   - **Floor 1 (`Z = 1.15..4.15 m`):** Polygonal Indiana Limestone **Flagstone Grand Foyer** (`nrhp_photo_05`), iconic full-height **Octagonal Dark-Oak Newel Staircase** w/ turned balusters & ascending wall of **6 walnut ATO Fraternity Paddles** (`nrhp_photo_06`), **Formal Living Room & Inglenook** w/ floor-to-ceiling dressed Indiana limestone Tudor-arch fireplace, carved Latin chapter motto plaque, dark-oak fluted inglenook columns, coffered ceiling beams & wainscoting (`nrhp_photo_04`), **Billiards & Trophy Lounge** w/ slate-green pool table, smooth 3D spheres, cue rack & Gothic oak trophy case, **Formal Chapter Dining Hall** w/ long banquet tables, **1940s Commercial Chapter Kitchen** (4-wall white subway tile, 6-burner range, ducted hood, prep island, hollow stainless sink), **Chapter Study Library**, and **4-wall subway-tiled ADA Guest Restroom**!
   - **Floor 2 (`Z = 4.25..7.15 m`):** Double-loaded walnut-trimmed corridor, **Academic Study & Alumni Lounge** (featuring the cantilevered North half-timbered oriel bay alcove!), **7 furnished 2-man Chapter Bedroom Suites**, and **Brothers' Tiled Restroom**.
   - **Floor 3 (`Z = 7.25..9.75 m`):** Vaulted **Gamma Omicron Chapter Ritual & Meeting Hall** (raised dais, Maltese Cross royal-blue & old-gold `Α Τ Ω` banner, Shaker lectern, oak officer chairs & tiered chapter benches), **3F Dormer Suites**, and **1963 Cold-Air Dormitory Bunk Hall**!
4. **Strict Zero-Collision Site Envelope:** Parcel bounded strictly inside `X ∈ [-444.5, -407.0]`, `Y ∈ [39.5, 92.0]` — **>= 2.8 m clear of East neighbor Kappa Kappa Gamma (`X = -404.18`)**, **>= 8.6 m clear of South neighbor Bechtel (`Y = 30.82`)**, and **> 30 m clear of West/North neighbors** (`0` manifest collisions!).
