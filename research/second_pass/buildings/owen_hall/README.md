# Second-Pass Research Dossier — Rank 149: Richard Owen Residence Hall (`owen_hall`)

## 1. Identity, History & Manifest Contract
- **Official Name:** Richard Owen Residence Hall (`OWEN`, `buildingidlong = 25`, Purdue GIS `OBJECTID = 38`)
- **Address:** 1160 W. Stadium Avenue (corner of W. Stadium Ave. & N. Martin Jischke Dr., immediately west of Ford Dining Court and south of Slayter Hill), West Lafayette, IN 47906
- **Built:** 1955–1958 (occupied 1957; originally *Men's Residence Hall H-1*, dedicated June 5, 1965 for Richard Owen, first president of Purdue University). Architect: Walter Scholer & Associates — iconic Purdue Mid-Century Modern H-plan sister hall to Wiley (`WILY`) and Tarkington (`TARK`), home of over 700 Purdue students and the student-run **Hussar Club**.
- **Manifest / Master Placement Contract (`modular/manifest.json`):**
  - **Asset File:** `modular/buildings/owen_hall.blend`
  - **Scene:** `Building_owen_hall`
  - **Collection:** `Asset_owen_hall`
  - **Root Empty:** `AssetRoot_owen_hall` at `(0.0, 0.0, 0.0)`
  - **Coordinate Frame:** `local_coordinates = true`, `placement_origin_xy_m = [-591.1124877929688, 537.5999908447266]`
  - **Local Footprint Bounds (Purdue GIS `OBJECTID 38`, 44 vertices):** `X = [-46.808, +40.815]` (`87.62 m` E–W), `Y = [-51.970, +55.588]` (`107.56 m` N–S), principal axis `-0.16°`.
  - **Baseline Backup (ignored by `.gitignore`):** `audit/owen_hall/second_pass/baseline/owen_hall_baseline.blend` (SHA-256 `20ccd340d7cc2ab06ac6e94a84394c3d8ae0ec84573a1222e9ed541dbb19e981`).

## 2. Major Corrections Over Legacy First-Pass (`8.0/10` Extruded GIS Shell)
1. **Corrected Surveyed 2018 LiDAR Heights (`-5.85 m` Overheight Fix!):** Legacy first-pass extruded the entire GIS outline flat to `15.2–16.0 m` (`4` tall arbitrary brick floors). Direct sampling of Indiana 2018 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`, `ndhm_heights_owen.json`) proves exact real-world roof elevations:
   - **West & East Residential Wings (`Lower + 1F/2F/3F`):** **`10.14 m`** (`West med = 10.13–10.16 m`, `East med = 10.09–10.13 m`; rooftop stair/exhaust penthouses up to `10.95 m`).
   - **6 Projecting Indiana Limestone Glazed Stairwell Towers (`3` West + `3` East):** **`10.42 m`** (`~0.28 m` proud of wing roof parapets, verified in `official_owen_exterior_purdue.jpg` & `sv_04..06`).
   - **Central Commons Pavilion (`Lower + Main Floor`):** **`5.68 m`** (`med = 5.68 m`) with **South Rooftop Mechanical Screen Bar** rising to **`6.75 m`** (`p90 = 6.83 m`, visible in `sv_01` & `sv_11`).
   - **SE All-Limestone Main Entrance Pavilion:** **`6.16 m`** (`med = 6.18 m`, verified in `sv_01` right & `esri_z19_aerial_clean.png`).
   - **4 Enclosed Corridor Links (`NW`, `SW`, `NE`, `SE`):** **`4.80 m`** (`med = 4.75–4.83 m`), framing **2 true open-air inner lightwells/courtyards** (`West_Inner_Lightwell p25 = 0.05 m`) erroneously filled solid by GIS `OBJECTID 38` & legacy first-pass!
   - **North Loading Dock & Canopy (`v = +26.0..+29.3`):** **`4.22 m`** (`p90 = 4.22 m`, verified in `sv_08`).
2. **Authentic 1957 Owen Hall Exterior Architecture (1:1 to `official_owen_exterior_purdue.jpg` & April 2026 `sv_01..12`):**
   - **4-Tier Split-Level Facade Rhythm (`24` bays per long facade = `2 + [Stair] + 10 + [Stair] + 10 + [Stair] + 2`):**
     - **Ground / Daylit Lower Level (`Z_BSMT_FLOOR = -1.05 m`, grade `0.00..1.65 m`):** Smooth pale warm-buff **Indiana Bedford Limestone** ashlar base with punched 4-pane horizontal aluminum awning windows.
     - **Floors 1, 2 & 3 (`Z = 1.65..10.14 m`, `2.80 m` floor-to-floor):** Warm Purdue russet-red brick piers, continuous thin limestone floor stringcourses (`Z = 1.65, 4.45, 7.25 m`) & roof parapet coping (`9.96..10.14 m`), and **Owen Hall's signature 1957 Teal / Seafoam-Green Porcelain Enamel Spandrel Panels** directly below every 4-pane silver-anodized aluminum awning window!
     - **Wing End Walls (`sv_02`, `sv_03`, `sv_07`, `sv_09`):** **2 symmetric vertical window columns** on both North end walls (`sv_07`, `sv_09`) and **1 centered vertical window column** on both South end walls (`sv_02`, `sv_03`).
     - **Six Projecting Glazed Stairwell Towers (`S1W–S3W`, `S1E–S3E`):** Smooth limestone frames & proud coping (`10.42 m`), 3-bay full-height silver-aluminum curtain walls showing real interior staircases, white double entry doors, 6 concrete steps up from grade `0.00` to `1.65 m` 1F landing & dual tubular steel handrails.
   - **Monumental 7-Bay South Central Commons Loggia (`sv_01`, `sv_11`):** Eight projecting buff limestone fins framing 7 deeply recessed bays with teal-green spandrel bands, tall clear upper glazing, deep overhanging limestone cornice, and lower-level basement windows, flanked by the **SE All-Limestone Main Entrance Pavilion** (3-bay dark-framed glass curtain wall + double doors + foundation boxwood shrubs) and **SW Glazed Link Entrance**.
   - **North Service & Loading Dock (`sv_08`):** Warm red brick North wall w/ projecting flat-canopy concrete loading dock, overhead freight door, service door, dock bumpers & paired awning windows.
   - **Zero Leaked Cameras / Zero External Deps:** Removes all 5 leaked cameras from baseline `.blend` and uses 100% portable procedural PBR + packed RGBA textures.

## 3. Complete 4-Level Walkable Native-Lit Interior Program (1:1 to `official_owen_ground_plan_purdue.png`)
- **Central Commons Pavilion (`Lower Level Z = -1.05 m` & `Main Floor Z = 1.65 m`):**
  - **Main Floor (`Z = 1.65..5.25 m`):** SE Main Entrance Vestibule & **Main Lobby / Front Reception Desk** (mid-century terrazzo floor, warm walnut wall paneling, curved Front Desk w/ monitors & `OWEN HALL` plaque, mailboxes/package room, `HUSSAR CLUB` display); **Grand 7-Bay South Main Lounge & Piano Room** overlooking Stadium Ave. courtyard (mid-century sofas, armchairs, coffee tables, accent rugs, upright piano, fireplace/TV media wall, sunlit teal-spandrel loggia windows); **Academic Study Center & Computer/Print Lab** (study tables, computer workstations, printer kiosk, whiteboards, glass partitions); **Student Kitchenette** (shaker cabinets, quartz counter w/ true 3D recessed stainless sink, stove/range, fridge, microwave, island); and **North Service/Utility Core** connecting to loading dock.
  - **Lower Level (`Z = -1.05..1.50 m`):** **Owen Recreation Lounge / Hussar Club Game Room** (pool table w/ pockets & balls, ping-pong table, foosball, wood-paneled walls, Purdue & Owen Hall memorabilia, lounge sofas + wall TV) + **Central Commercial Laundry Room** (12 stainless front-load washers & dryers, folding counters, hampers, utility sink) + Lower Utility/Mechanical core.
- **West & East Residential Wings (`4` Walkable Floors: `Lower`, `1F`, `2F`, `3F`, 100% Partitioned, Furnished & Natively Lit):**
  - Double-loaded central N–S corridors (`H100E/H`, `H100A/D`) connected by **4 glazed/limestone bridges (`NW/SW/NE/SE`)** and **6 full-height glazed switchback stairwell towers (`S1W–S3W`, `S1E–S3E`)** with smooth sloped white-plaster waist soffits, terrazzo treads & guardrails.
  - **100% of Residential Dorm Rooms (~240 rooms across Lower–3F)** subdivided strictly on opaque brick piers (`0` blocked exterior glazing!) and furnished with twin beds (Purdue gold/navy linens), desks w/ chairs & laptops, wardrobes, dressers & area rugs.
  - **Stacked Tiled Community Restrooms & Showers** (`172/174` West Center & `122/124` East Center on every floor): 4-wall ceramic subway tile, multi-basin quartz vanities w/ true 3D hollow recessed porcelain basins & mirrors, floor-pilastered slate toilet stalls (with ajar stall door & 3D ceramic toilets), and tiled shower stalls w/ chrome showerheads!

## 4. Primary Sources Indexed (`audit/owen_hall/second_pass/sources/`)
17 verified primary sources archived & indexed in `source_index.json` (`official_owen_exterior_purdue.jpg`, `official_owen_ground_plan_purdue.png`, `sv_01..sv_12` April 2026 leaf-off rectilinear GSV, `esri_z19_aerial_clean.png`, `esri_z19_footprint_overlay.png`, `purdue_gis_fid38.json`, `ndhm_heights_owen.json`).
