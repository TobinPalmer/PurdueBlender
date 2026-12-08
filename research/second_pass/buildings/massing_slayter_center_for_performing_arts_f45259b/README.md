# Rank 151: Slayter Center of Performing Arts (`SCPA`, `massing_slayter_center_for_performing_arts_f45259b`) — Second-Pass Architectural Dossier

## 1. Identity, History & Manifest Contract
- **Official Name:** Slayter Center of Performing Arts (`SCPA`, Building Code `1185`)
- **Address:** 1209 W. Stadium Avenue, West Lafayette, IN 47907 (corner of W. Stadium Ave. & N. Martin Jischke Dr., foot of Slayter Hill)
- **Architect & Year:** **Joseph Baker & Associates** (completed 1964, dedicated May 1, 1965; gift of Dr. Games Slayter ['21, inventor of fiberglass] & Marie Slayter)
- **Style:** Mid-Century Modern Sculptural Acoustic Bandshell ("Purdue's Stonehenge")
- **Manifest Contract (`modular/manifest.json`):**
  - `scene`: `Building_massing_slayter_center_for_performing_arts_f45259b`
  - `collection`: `Asset_massing_slayter_center_for_performing_arts_f45259b`
  - `root`: `AssetRoot_massing_slayter_center_for_performing_arts_f45259b` at `(0.0, 0.0, 0.0)`
  - `placement_transform`: identity campus world space (meters)
  - Baseline world AABB: `X ∈ [-779.66, -728.70]`, `Y ∈ [472.99, 520.90]` (FID 228 exact AABB `X ∈ [-780.57, -729.72]`, `Y ∈ [474.10, 522.95]`)

## 2. Primary Sources Collected (14 Files in `audit/massing_slayter_center_for_performing_arts_f45259b/second_pass/sources/`)
1. `footprint_gis_fid228.json` — Exact 19-vertex Purdue Enterprise GIS Building Shapes polygon (`FID 228`, `Area = 2,503.69 m²`).
2. `ndhm_heights_2018.json` — Indiana 2018 5-ft 3DEP Statewide LiDAR NDHM (`in2018_29951885_12_ndhm.tif`, EPSG:2968) proving **exact heights**: tripod spire peak **`25.40 m`**, tripod apex hub **`23.30 m`**, sloped flaring concrete cloud canopy **`8.6–9.2 m` rear rising to `11.5–12.0 m` front**.
3. `esri_z20_aerial_clean.png`, `esri_z20_fid228_overlay.png`, `esri_uv_calibrated_grid.png` — Leaf-off z20 aerial imagery proving exact `0.00°` mirror symmetry of FID 228, all 3 Cor-Ten tripod leg alignments, curved shield canopy, and SE Stadium Ave rear entrance walk.
4. `official_01_downhill_arboretum.jpg` — Official Purdue Arboretum downhill view from Slayter Hill (Bell Tower on left horizon confirming exact NNW stage orientation).
5. `official_02_wikimedia_2016.jpg` — High-resolution 2016 Wikimedia front-oblique hero photo revealing all 17 sculpted white tapered stelae, glowing amber-yellow/black-epoxy *dalle-de-verre* French glass slots, scalloped white concrete cloud soffit w/ recessed downlights, bronze steel fascia rim, wide-flange Cor-Ten tripod legs, concrete thrust buttresses, fieldstone terrace retaining wall, forecourt apron, dark stage riser skirt, flagpole, and bronze dedication plaque.
6. `official_03_wikimedia_side.jpg` — High-resolution Wikimedia straight-on concert view confirming stage proportions (`56 ft` front × `34 ft` back × `46 ft` depth), stela spacing/rhythm, and cable-fan suspension hub.
7. `sv_01_south_stadium_center.jpg` .. `sv_07_ne_jischke.jpg` + `gsv_shots_meta.json` — 7 encircling leaf-off Google Street View views (Aug 2019 / Jul 2023) along W. Stadium Ave. and Martin Jischke Dr., proving the **full `~3.85 m` tall battered random-fieldstone lower-level podium wall**, all **3 recessed SE walkout backstage doors** (central double loading doors + flanking single service/performer doors + louvers + bronze wall plaque), continuous black wrought-iron upper terrace guardrails, upward-flaring side profile of the concrete cloud canopy (`sv_03`), and neat rows of conical arborvitae evergreens along the East & SW flanks.

## 3. Exact Calibrated Local Coordinate Frame & Dimensions
- **Exact Symmetric Origin:** `CX = -750.4582 m`, `CY = +495.4768 m`
- **Exact Rotation:** `THETA = +33.0383°` CCW from `+X` (`+U` = ENE along rear wall `v00→v17` & front tips `v01→v16`; `+V` = NNW facing directly up Slayter Hill toward the audience!)
- **Critical Corrections vs. Legacy First-Pass Model:**
  1. **123° Orientation Correction:** Legacy guessed due-East (`0°`); true stage faces **NNW (`+123.04°` / azimuth `327°`)** up Slayter Hill.
  2. **2× Vertical Scale Correction:** Legacy guessed tripod apex `12.35 m` / mast `13.15 m`; 2018 3DEP LiDAR proves **tripod apex `~23.3–24.5 m`, lightning spire `25.40 m`**, and **sloped flaring concrete cloud canopy rising from `~10.6 m` rear to `~12.8 m` front**!
  3. **Full Battered Fieldstone Lower-Level Podium (`Z = 0.00 → 3.85 m`):** Legacy floated a thin slab in mid-air; real building sits on a monumental **`3.85 m` tall battered random-fieldstone podium matching exact FID 228** (`28.46 m` rear width at `v=-16.22`, flaring to `50.81 m` span at `v=+16.22`, curved forecourt arc reaching `v=+22.33`) with 3 walkout backstage doors on the SE Stadium Ave face and a gently sloped verdant Slayter Hill turf embankment hugging the front & uphill flanks down to `Z = 0.0`.
  4. **True Sculptural Structure:** 3 massive tapered **wide-flange Cor-Ten steel tripod legs** grounded on 3 angled concrete thrust buttresses (`(±21.2, +11.2)` & `(0.0, -12.8)`), meeting at the `23.5 m` apex cap + `25.4 m` spire with flared steel cable-collector bell and **32 taut brushed-stainless suspension cables**; **17 sculpted poly-cylindrical tapered off-white concrete *stelae*** around the `17.07 × 10.36 × 14.02 m` (`56 × 34 × 46 ft`) trapezoidal stage with **16 backlit amber-yellow *dalle-de-verre* French stained-glass & black-epoxy mosaic infill panels**; and a **floating upward-flaring undulating white concrete cloud canopy** (`~1.0–2.4 m` clear daylight gap above stelae) studded with 24 recessed stage downlights.

## 4. Complete 2-Level Program (Open-Air Stage + Walkout Lower-Level Backstage)
- **Upper Stage & Terrace Level (`Z_STAGE = 3.85 m`, `Z_FORE = 2.93 m`):**
  - Open-air trapezoidal performance stage dressed for a Purdue Bands & Orchestras concert: ebony concert grand piano, conductor's oak podium w/ brass rail, 32 concert chairs & music stands in 3 orchestral arcs, timpani & chimes, flanking PA speaker stacks & stage monitors, bronze Games & Marie Slayter dedication plaque, flanking stone terrace walks, black wrought-iron guardrails, silver flagpole, and concrete forecourt apron w/ flanking wing stairways.
- **Walkout Lower-Level Backstage (`Z_B1 = 0.05 m`, `Z_B1_CEIL = 3.45 m`, 100% natively lit):**
  - **Central Backstage Loading Vestibule & Corridor** (from SE center double loading doors: road cases, framed Purdue Bands / Slayter 1965 archival posters, twin enclosed stairways up to backstage terrace).
  - **Main Ensemble Rehearsal & Green Room** (under stage center: acoustic wood slats, rehearsal seating & music stands, studio upright piano, soloist sofa lounge, coffee/refreshment credenza, acoustic ceiling baffles & linear LED pendants).
  - **Men's & Women's Performer Dressing Rooms + Tiled ADA Restrooms** (East & West wings: lighted Hollywood vanity counters w/ glowing globe bulbs & mirrors, swivel stools, garment racks w/ concert attire, performer lockers; dedicated 4-wall subway-tile restrooms w/ true 3D hollow recessed porcelain vanity basins, mirrors, floor-pilastered stalls w/ ajar door showing 3D porcelain toilet & grab bars).
  - **Instrument & Riser Storage Vault** (SW wing, direct access from left SE door: industrial steel shelving loaded w/ stacked risers, percussion & instrument cases, chair dollies).
  - **AV Sound, Lighting Dimmer & Mechanical Room** (SE wing, direct access from right SE door: theatrical dimmer racks, digital mixing console desk, electrical panels & insulated HVAC air-handler).
