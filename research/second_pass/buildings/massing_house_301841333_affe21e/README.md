# Second-Pass Research Dossier — R194 Delta Delta Delta (`massing_house_301841333_affe21e`)

## 1. Identity & Location Verification
- **Official Name:** Delta Delta Delta Sorority — Gamma Iota Chapter House ("Tri Delta")
- **Purdue GIS Record:** `BuildingShapesZip4` FeatureServer `FID 627` (`BLDG_ABBR: SODDD`, `BUILDING_N: Delta Delta Delta`, `OWNER: GREEK`, `ADDRESS: 1200 Tower Dr`, `Extrution: 35` ft ≈ `10.67 m`)
- **OpenStreetMap:** Way `301841333` (`40.433633° N, -86.923775° W`), immediately east of the iconic Purdue Water Tower on the north side of Tower Dr, West Lafayette, IN 47906.
- **Historical Context:** Gamma Iota chapter was founded at Purdue University on April 9, 1988 as Tri Delta's centennial chapter; the purpose-built two-story Neo-Classical / Collegiate Georgian Revival chapter house was completed c. 1989.
- **Asset Contract (`modular/manifest.json`):**
  - `id`: `massing_house_301841333_affe21e`
  - `scene`: `Building_massing_house_301841333_affe21e`
  - `collection`: `Asset_massing_house_301841333_affe21e` (sole collection)
  - `root`: `AssetRoot_massing_house_301841333_affe21e` (identity Empty at `(0,0,0)`)
  - `local_coordinates`: `true` (`placement_origin_xy_m = [-855.1682348028055, 694.7302276340654]`)
  - Baseline local envelope: `X = [-28.88, +28.91]`, `Y = [-18.71, +16.13]`, `Z = [0.0, 10.05]` (`source_bounds_world_m` max Z = `16.0`, GIS extrusion = `10.67 m`)
  - Building rotation in local XY: **`-4.98°`** (almost East-West, South front facing Tower Dr)

## 2. Verified Architectural Profile (All 4 Elevations & Roof)
Verified across 4-direction z21 Microsoft Bing Bird's Eye 45° obliques, Esri z19 aerial orthophoto, and Purdue Panhellenic close-up exterior photography (`sources/`):

1. **Plan & Massing (Double-Cruciform Classical Mansion, `57.8 m × 34.8 m`):**
   - Exact 55-vertex baseline foundation ring preserved (`u in [-28.46, +28.44]`, `v in [-13.97, +14.13]`):
     - **Central Spine:** `u in [-9.92, +9.75]`, `v in [-7.02, +7.65]` (`19.7 m × 14.7 m`)
     - **West N-S Cross Wing (SW + NW projections):** `u in [-22.55, -9.92]`, `v in [-13.39, +14.09]` (`12.6 m × 27.5 m`)
     - **East N-S Cross Wing (SE + NE projections):** `u in [+9.75, +22.52]`, `v in [-13.39, +14.13]` (`12.8 m × 27.5 m`)
     - **West End Bay:** `u in [-28.46, -22.55]`, `v in [-4.56, +5.18]` (`5.9 m × 9.7 m`)
     - **East End Bay:** `u in [+22.52, +28.44]`, `v in [-4.51, +5.18]` (`5.9 m × 9.7 m`)
     - **South Semicircular Classical Rotunda Portico:** centered at `u ≈ 0.28, v ≈ -9.85`, projecting out to `v = -13.97` with curved limestone entry plaza and central limestone stairs descending to Tower Dr (`v ≈ -18.5`)
     - **North Rear 1-Story Flat-Roofed Vestibule:** `u in [-3.86, +1.03]`, `v in [+7.65, +10.28]`
2. **Signature Double-Cross-Gabled Roof (Major Upgrade over Baseline!):**
   - Unlike the baseline's inaccurate flat roof edge + undersized central hip, all 4 Bird's Eye obliques and the Esri z19 ortho prove a crisp **double-cruciform cross-gabled architectural shingle roof**:
     - Six crisp **triangular gable ends** (SW, SE, NW, NE, West End, East End) framed with white rake/fascia moldings, cornice returns, and circular/louvered gable attic vents.
     - Main East-West central ridge (`v = +0.32`, `Z_RIDGE = 10.65 m`, matching GIS 35 ft = `10.67 m`!) intersects symmetrically with the West N-S cross ridge (`u = -16.24`) and East N-S cross ridge (`u = +16.14`), while the slightly narrower `9.7 m` West & East end gables intersect cleanly into the outer cross slopes at `Z ≈ 9.95 m`.
     - Medium charcoal-gray architectural asphalt shingles, crisp white eaves/gutters/downspouts, central ridge exhaust vent, east ridge vent, and NW kitchen/mechanical roof exhaust curb & vent.
3. **Two-Tone Masonry, Limestone Belt Course & Arched Sunburst Windows:**
   - **Lower Story (1F):** Warm buff-tan running-bond brick (`panhellenic_ddd_exterior_arched_windows.jpg`, `bing_birdseye_z21_*`) topped by a crisp continuous white limestone/cast-stone horizontal belt course around the entire perimeter at the 2F floor line (`Z ≈ 3.70–3.92 m`).
   - **Upper Story (2F) & Gable Tympanums:** Slightly lighter warm cream-buff brick/masonry rising to crisp white horizontal cornice moldings (`Z ≈ 7.35 m`).
   - **1F Arched Sunburst Windows:** Tall semicircular-arched 1F windows with white radial fanlight sunburst mullions over 2×3 divided lights and recessed soldier-course brick arch surrounds along the South recessed courtyard bays, SW & SE South gable fronts, and SE East wing wall (`panhellenic_ddd_exterior_arched_windows.jpg`, `bing_birdseye_z21_south_closeup.jpg`, `bing_birdseye_z21_east_closeup.jpg`).
   - **2F & North/Side Rectangular Windows:** Crisp white multi-pane double-hung windows with projecting white limestone sills and lintels.
4. **South Semicircular Classical Rotunda Portico:**
   - Four monumental 2-story white classical Tuscan/Doric columns on limestone plinth bases supporting a curved white classical entablature, molded frieze with raised **`Δ Δ Δ`** Greek letters (silver-gold/cerulean accent), and dark charcoal flat membrane portico roof bordered by a crisp white semicircular parapet coping.
   - Curved limestone entry patio with black wrought-iron bistro patio sets inside the courtyard alcoves, flanked by low curved planter walls and central limestone entry steps with dark iron handrails.
   - Double paneled cerulean-navy/white formal entry doors with fanlight transom and flanking sidelights.
5. **East End Ground-Level Enclosed Brick Egress Stair Projection:**
   - Visible on `bing_birdseye_z21_east_closeup.jpg` & `south_closeup.jpg`: low sloping brick parapet wall shielding the exterior egress stair on the East end gable face.

## 3. Baseline Deficiencies Addressed in Second Pass
- Baseline (`massing_house_301841333_affe21e.blend`) had 1,328 fragmented objects, leaked `Collection` and `Presentation_Camera_Lights` (camera + 2 lights), a flat roof slab with an inaccurate tiny central hipped cap, flat untextured shaders, thin single-sided wall quads, and an almost empty schematic interior (only 3 floating slab boxes + 4 tables).
- `revision_r01` rebuilds the entire asset cleanly in a consolidated 7-mesh hierarchy (`DDD_ExteriorShell`, `DDD_ArchitecturalTrim`, `DDD_Roofs`, `DDD_Glazing`, `DDD_SiteAndPorch`, `DDD_InteriorStructure`, `DDD_InteriorFurnishings`) + invisible native Cycles AREA lights, exact double-cross-gabled roof, authentic masonry/trim/shingle PBR shaders + packed Tri Delta custom artwork/crest/rug textures, and a complete walkable 2-story furnished sorority house interior.
