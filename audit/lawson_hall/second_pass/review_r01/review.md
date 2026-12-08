# Lawson Hall (`lawson_hall`) r01: independent second-pass visual review (primary, exterior-only)

| Field | Value |
| --- | --- |
| Building | Lawson Computer Science Building (Lawson Hall), README second-pass rank 26 |
| Building id / revision | `lawson_hall` / r01 |
| Asset | `modular/buildings/lawson_hall.blend` (collection `Asset_lawson_hall`, scene `Building_lawson_hall`, root `AssetRoot_lawson_hall`) |
| Asset SHA-256 | `d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e` (matched at start, at every resume and at evaluation) |
| Review type / mode | primary / **exterior-only** (AGENT_BRIEF section 1.6): the official exterior rubric is the score; the interior is an unscored presence note |
| Acceptance threshold | 9.5 (`threshold_approval` copied verbatim into result.json) |
| Exterior score | **7.60 / 10** (exact 38/5) |
| `accepted` / `overall_accepted` | **false / false** |
| Failed gates | `reference_coverage`, `no_unresolved_material_discrepancy` |
| Interior | not scored; presence **complete**, with caveats (see the interior section) |
| Machine-readable result | [result.json](result.json), written by [evaluator.py](evaluator.py) from [evaluator_data.py](evaluator_data.py) |
| Reviewer | Independent second-pass visual review agent (Antigravity subagent 11ecfda2-0ddb-477c-95cf-460027ad825c) |

## Summary

Much of r01 is right. The footprint, massing, roof heights and penthouse outline match the GIS ring, the LiDAR heights,
the 3-inch ortho and two photographs with solved cameras. Every signature element is present: the curved glass Commons
on the east, the SE limestone pavilion with its lettered convex canopy, the stone tower, the L3 bow bay and the NE stone
stair tower. Window counts match on the north part of the east face (L3 11, L2 11, L1 8 storefronts) and on the west face
(L3 19, L2 19, L1 8 + porch + 7, plan counts).

The score is held down by these differences against the references:

- **South L2:** 7 punched windows where every source shows 6, in the wrong rhythm.
- **East Commons:** a brick parapet, two spandrel bands, a 13 x 6 grid and light glass. The references show glass running
  to a thin silver cap, a 10 x 6 grid with no spandrels, and near-black glass.
- **Roof:** light grey membrane with no crickets; the ortho shows charcoal membrane with 4 crickets.
- **SE pavilion:**
  - the cornice is too heavy and too high, and the guard rail is missing;
  - the tower terrace door is modelled as a window;
  - the storefront is flat instead of a projecting vestibule box.
- **North face:**
  - three openings the plans do not show;
  - a raised landing where the LiDAR shows a flush grate;
  - the L2/L3 interior floor slabs poke about 1.7 m out through the wall and read as two grey exterior plates.
- **Tolopka Terrace deck:** coplanar with the Floor_3 slab, and it renders black from above.
- **Coverage:** no public photograph exists of the west, SW-block west or north elevations (about 45-50 % of the
  perimeter). This fails the `reference_coverage` gate, and the points for those faces cannot be supported.

## Method

1. **SHA and copy.** I hashed the official asset (it matched), copied it to the reviewer cache, and rendered and probed
   only that copy. Blender ran only through `audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall`
   (Cycles CPU; inspections in the express lane). No `.blend` was saved.
2. **Official set verified.** I re-ran `scripts/second_pass/sp_render.py` on the copy. Its `north.png` is pixel-identical
   to the modeler's (mean absolute difference 0.0), so the 13-view official set counts as verified for this SHA.
3. **References.** I started from `reference_index.json` and the dossier (`facade_schedule.md`, `discrepancy_checklist.md`,
   `coverage_matrix.md`, `viewpoint_log.json`), rasterised the three floor-plan PDFs at 200 dpi, and ran my own searches
   (Wikimedia Commons, Flickr, KartaView, Purdue CS/news/archives, the architect's portfolio). Face-by-face coverage is in
   [viewpoint_coverage.json](viewpoint_coverage.json).
4. **Matched and own views.**
   - Solved cameras for Gibraltar Design GD-3-2 (rms 6.8 px) and the 2006 lawson-ext photograph (rms 7.2 px).
   - Cameras placed by eye for Flickr 2018, W23 and the 2024 science entrance photograph.
   - Orthographic N/E/S/W elevations and a top view; eye-level obliques and close-ups.
   - Two glazing close-ups and three cutaways (one per axis).
   - 16 of the 18 planned own views were rendered; the 2 optional ones were skipped with the modeler's agreement.
   - Side-by-side sheets (reference | render) are listed under Evidence.
5. **Read-only ray probes on the copy.**
   - Horizontal scans that count openings on every face and level (14,670 rays).
   - Point probes of slabs, cornice and Commons (182 rays).
   - A 13,300-ray vertical grid for the roof heightmap and the footprint overlay.
   - An inventory of all 584 asset objects.
   - The south, north, east and west counts in the table below were re-measured this way at each floor, not only read by
     eye. The bow-bay panels, the pavilion bands and the storefront bays were read on orthographic views and matched views.
6. **Scoring.**
   - I used the official exterior rubric (windows 3.0, signature 2.5, proportions 2.0, materials 1.5, consistency 1.0).
   - Each deduction cites the reference evidence and the render view; deductions are summed exactly with Fractions.
   - Coverage gaps cost points under each criterion they affect.
   - Interior defects visible from outside are charged to the exterior (brief rule 7).
   - The interior presence level follows the definitions in brief section 1.6.

## Limitations

- The west and north faces are scored only from plans, LiDAR and the vertical ortho. A photograph could reveal further
  differences or confirm the model.
- The m_w23, m_science_2024 and Flickr cameras were placed by eye, so they are used only qualitatively.
- Two visible scene lights outside the asset (`LWSN_Sun`, `LWSN_Sky_Fill`) light every render. The colour judgements
  therefore rely on material values plus the references.
- The skipped optional views (c_bow_south, c_west_south) are covered by o_south_elev, m_lawson_ext_fit, o_west_elev and the
  official south, southwest and west views.

## Exterior score (official rubric)

| Criterion | Max | Awarded | Deducted |
| --- | ---: | ---: | ---: |
| Windows and openings | 3 | 1.9 | 1.1 |
| Signature architecture | 2.5 | 2.05 | 0.45 |
| Proportions, massing and roof | 2 | 1.85 | 0.15 |
| Materials and colour | 1.5 | 1 | 0.5 |
| Consistency across views | 1 | 0.8 | 0.2 |
| **Total** | **10** | **7.6** (exact 38/5) | 2.4 |

- `accepted`: **false** (threshold 9.5, all gates must pass). `overall_accepted`: **false** (exterior-only mode, equal to `accepted`).
- Failed gates: `reference_coverage`, `no_unresolved_material_discrepancy`.
- `valid`: true (asset SHA-256 at evaluation `d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e`).

## Deductions by criterion

### Windows and openings: 1.9 / 3

Supported by: GD-3-2 (gibraltar_design_se_2017.jpg); cs_2006_movie_south_frontal.jpg; w23_commons + crops a-f; purdue_news_2006_lawson-ext.jpg; flickr_tim1522 2018; purdue_science_2024_entrance.jpg; cs_2006_dedication_terrace_door.jpg; lawson_1-3.PDF window marks.

1. **-0.3**: South brick face L2 has 7 punched windows where every reference shows 6, and the rhythm is wrong: a ray scan of the model at z 7.2 finds 7 openings, each 1.0 m wide, centred at x -14.45, -12.25, -9.30, -6.35, -3.40, -0.45, +2.50 (2.2 m between the first two, then 2.95 m; the westernmost edge at x -14.95 is only ~0.6 m from the SW corner at -15.55). The references show 6 windows at x -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 (3.38 m module, 1.58 m SW and 2.15 m SE corner piers).
   - Evidence: [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); [cs_2006_movie_south_frontal.jpg](../sources/cs_2006_movie_south_frontal.jpg); [w23_crop_b_south_L2L3.jpg](../sources/w23_crop_b_south_L2L3.jpg); lawson_2.PDF offices 2116N-2116H (one window each)
   - Views: `<cache>/own/o_south_elev.png`; [cmp_06_south_face_movie.jpg](cmp_06_south_face_movie.jpg); [cmp_07_south_L2L3_w23.jpg](cmp_07_south_L2L3_w23.jpg); [official south.png](../r01/renders/south.png); `<cache>/rays2_out.json (ray scan S_z7.2)`
2. **-0.1**: SE stone tower L3 opening is a 6-light window with a transom row and a sill at about z 11.06. The references show the Tolopka Terrace door: a glazed door with sidelights and a 6-light transom whose bottom sits on the terrace deck (about z 10.05), flanked by 2 sconces.
   - Evidence: [w23_crop_c_se_tower_terrace.jpg](../sources/w23_crop_c_se_tower_terrace.jpg); [cs_2006_dedication_terrace_door.jpg](../sources/cs_2006_dedication_terrace_door.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg)
   - Views: `<cache>/own/o_south_elev.png`; [cmp_10_tower_opening.jpg](cmp_10_tower_opening.jpg); [cmp_09_gd_tower_terrace.jpg](cmp_09_gd_tower_terrace.jpg)
3. **-0.1**: SE main entrance is a flat, continuous ~10-bay storefront with a light transom row. The references show a central vestibule box projecting about 0.65 m [sidelight | double door | centre bay | double door | sidelight] with 4 transom lights above a door-head rail, flanked by 2 recessed wide single-pane windows with knee rails. The steps carry 4 full-flight rails plus a short centre loop (model: 2 centre rails).
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [purdue_science_2024_entrance.jpg](../sources/purdue_science_2024_entrance.jpg); [w23_crop_e_se_storefront_steps.jpg](../sources/w23_crop_e_se_storefront_steps.jpg)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; [cmp_11_entrance_storefront.jpg](cmp_11_entrance_storefront.jpg); [cmp_05_science_entrance.jpg](cmp_05_science_entrance.jpg)
4. **-0.1**: East Commons curtain-wall grid: the model has 13 columns x 6 rows, 2 opaque spandrel strips and a 0.95 m sill on a stone base. The references show 10 curved bays (9 mullions) x 6 rows (5 thin transoms), no spandrel bands, and glass from a ~0.20 m grade curb.
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg); [w23_crop_f_commons_edge.jpg](../sources/w23_crop_f_commons_edge.jpg); lawson_1-3.PDF east strip (9 mullion ticks)
   - Views: [official east.png](../r01/renders/east.png); `<cache>/own/m_lawson_ext_fit.png`; [cmp_12_commons_curtain_wall.jpg](cmp_12_commons_curtain_wall.jpg); [cmp_12b_commons_gd.jpg](cmp_12b_commons_gd.jpg); `<cache>/own/o_east_elev.png`; `<cache>/own/c_commons.png`
5. **-0.15**: North face openings contradict the plans. L1 has 5 windows plus a door: the plan has 4 punched windows at x -5.45, -2.41, +0.57, +3.54 and no door, and NW corner office 1179 has no north window (model adds a window at x ~ -10.9 and a door at x ~ -0.9). L3 has 2 windows: the plan has only the wide 2-light corridor window at x +1.0..+4.2 (model adds a pair at x ~ -9.9). L2 (1 window) matches.
   - Evidence: lawson_1.PDF and lawson_3.PDF north strips (reviewer raster, cache plan_north.jpg); facade_schedule.md North face (corrected counts)
   - Views: [official north.png](../r01/renders/north.png); [official eye_north.png](../r01/renders/eye_north.png); `<cache>/own/o_north_elev.png`; `<cache>/own/c_north.png`
6. **-0.05**: West face: a full-height vertical slot window on the SW stair (about Y -23). The plans draw that stair wall solid with zero window marks on all three floors, unlike the NE stair.
   - Evidence: lawson_1-3.PDF west strip (reviewer raster, cache plan_west_S.jpg); facade_schedule.md SW block west face
   - Views: [official west.png](../r01/renders/west.png); `<cache>/own/o_west_elev.png`
7. **-0.05**: NE stair tower east face: the full-height slot window is only ~0.5 m wide (ray scans E_z2.5, E_z7.2 and E_z12: glass at y 37.75..38.25 on all three levels) and almost disappears in the solved GD-3-2 camera. The reference shows a distinct dark slot about 1.0-1.3 m wide (dossier facade_schedule: ~1.3 m, z ~1.0-13.5).
   - Evidence: [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); facade_schedule.md NE stair tower
   - Views: `<cache>/own/m_gd_fit.png`; [cmp_16_ne_corner_gd.jpg](cmp_16_ne_corner_gd.jpg); `<cache>/own/o_east_elev.png`; `<cache>/rays2_out.json (ray scans E_z2.5, E_z7.2, E_z12)`
8. **-0.25**: Coverage gap: the west elevation (~62 m + 23 m SW block) and the north elevation (~28 m) have no photograph. The model matches the plan counts on the west (L2 19, L3 19, L1 8 + blank core + porch doors + 7), but window type, sill/head heights, frames and porch/vestibule glazing cannot be confirmed, so those points are not supported.
   - Evidence: viewpoint_coverage.json faces.west_face_incl_porch_and_sw_entrance / north_face_incl_north_vestibule
   - Views: [official west.png](../r01/renders/west.png); [official north.png](../r01/renders/north.png); `<cache>/own/o_west_elev.png`

### Signature architecture: 2.05 / 2.5

Supported by: purdue_news_2006_lawson-ext.jpg (matched camera); GD-3-2 (matched camera); w23_commons crops; cs_2006_movie_se_wide.jpg; cs_2006_dedication_terrace_rail.jpg.

1. **-0.1**: Commons curtain wall: above the glass cap (z 15.30) the model carries a ~0.35 m brick parapet band (z 15.35-15.70) and a stone coping (15.75-15.85), about 0.55 m of masonry in all (ray scans V_y-10.4 and V_y-12.4). The references show the glass rising to a thin silver cap at about 15.45 m with no brick parapet, so the defining all-glass drum is lost at the top. (The spandrel strips and the grid are deducted under windows and openings, the glass colour under materials.)
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg); [w23_crop_f_commons_edge.jpg](../sources/w23_crop_f_commons_edge.jpg)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; [official east.png](../r01/renders/east.png); [cmp_12_commons_curtain_wall.jpg](cmp_12_commons_curtain_wall.jpg); `<cache>/own/c_commons.png`; `<cache>/own/o_east_elev.png`; `<cache>/rays2_out.json (ray scans V_y-10.4, V_y-12.4)`
2. **-0.15**: SE pavilion cornice and terrace parapet profile too heavy, and the guard rail is missing: a stepped multi-fascia stone crown (z 10.25-11.05, projecting ~0.2 m beyond the ashlar face) about twice the depth of the reference, which shows a slim moulded cornice with a flat coping (10.75 m) and a thin 2-rail silver tubular guard (11.15 m). The model has no guard at all (ray scan G finds nothing between the cornice top at 11.05 m and 11.7 m along the terrace diagonal). The pavilion therefore reads as a massive cream crown, and in the matched GD view it hides the tower L3 door band and sconces, which the reference shows fully above it. (The height datum error is deducted separately under proportions.)
   - Evidence: [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [flickr_tim1522_49472634441_b.jpg](../sources/flickr_tim1522_49472634441_b.jpg); [cs_2006_dedication_terrace_rail.jpg](../sources/cs_2006_dedication_terrace_rail.jpg)
   - Views: `<cache>/own/m_gd_fit.png`; `<cache>/own/m_lawson_ext_fit.png`; [cmp_09_gd_tower_terrace.jpg](cmp_09_gd_tower_terrace.jpg); [cmp_01_lawson_ext.jpg](cmp_01_lawson_ext.jpg); [cmp_15_pavilion_cornice_lounge.jpg](cmp_15_pavilion_cornice_lounge.jpg); `<cache>/own/c_tower_terrace.png`; `<cache>/rays2_out.json (ray scan G)`
3. **-0.05**: North entrance area invented: a ~0.9 m raised brick landing with steps and rails sits at x -3..+1 in front of a wall door. The LiDAR (24 returns at -0.08..+0.11 m) and the L1 plan (no exit door in the north wall) show a flush concrete-curbed areaway grate there. (The grey plates beside the L2/L3 corridor windows are interior floor slabs poking through the wall and are deducted under consistency, rule 7; the door itself is deducted under windows and openings.)
   - Evidence: indiana_lidar_2018 (dossier facade_schedule North L1); lawson_1.PDF north strip; [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg)
   - Views: [official north.png](../r01/renders/north.png); [official eye_north.png](../r01/renders/eye_north.png); `<cache>/own/o_north_elev.png`; `<cache>/own/c_north.png`
4. **-0.05**: L3 bow bay framed by a thick cream surround on the top and sides. The references show thin silver frames with the brick running directly above the bay (20 courses to the coping).
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [w23_crop_b_south_L2L3.jpg](../sources/w23_crop_b_south_L2L3.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; `<cache>/own/o_south_elev.png`; [cmp_01_lawson_ext.jpg](cmp_01_lawson_ext.jpg); [cmp_07_south_L2L3_w23.jpg](cmp_07_south_L2L3_w23.jpg)
5. **-0.1**: Coverage gap: no photograph of the west porch, the SW and north vestibules, the NE stair tower north wall or the north elevation, so their defining details are unsupported.
   - Evidence: viewpoint_coverage.json
   - Views: [official northwest.png](../r01/renders/northwest.png); [official west.png](../r01/renders/west.png); [official north.png](../r01/renders/north.png)

### Proportions, massing and roof: 1.85 / 2

Supported by: GIS footprint ring; indiana_lidar_2018 heights; indiana_gio_2023_ortho_3in.jpg; matched views m_lawson_ext_fit / m_gd_fit.

1. **-0.05**: Roof detail: the 4 diamond drainage crickets on the east half of the main roof are not modelled (uniform flat deck).
   - Evidence: [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg)
   - Views: [official roof.png](../r01/renders/roof.png); `<cache>/own/o_roof_top.png`; [cmp_13_roof.jpg](cmp_13_roof.jpg); [cmp_14_roof_footprint_overlay.jpg](cmp_14_roof_footprint_overlay.jpg)
2. **-0.05**: SE pavilion top datum too high against the L3 lounge window and the terrace: in the solved lawson-ext camera (rms 7.2 px) the model cornice top crosses the lounge 3114 4x2 window at about mid-height and hides its lower row, while the reference cornice top sits just below the window sill; on the orthographic south view the cornice top is about z 11.0 against the 10.75 m coping datum.
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg); facade_schedule.md SE pavilion (coping 10.75, guard 11.15)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; [cmp_15_pavilion_cornice_lounge.jpg](cmp_15_pavilion_cornice_lounge.jpg); `<cache>/own/o_south_elev.png`
3. **-0.05**: Coverage gap: west and north wall heights, parapets and the vestibule/porch massing rest on LiDAR, plans and the vertical ortho only.
   - Evidence: viewpoint_coverage.json
   - Views: [official west.png](../r01/renders/west.png); [official north.png](../r01/renders/north.png)

### Materials and colour: 1 / 1.5

Supported by: purdue_news_2006_lawson-ext.jpg (sun); cs_2006_movie_se_wide.jpg (overcast); w23_commons (winter sun); indiana_gio_2023_ortho_3in.jpg (roof).

1. **-0.2**: Roof membrane is light grey and the penthouse roof near-white. The 3-inch ortho shows charcoal/black membrane over the main roof, penthouse and vestibule roofs, with white copings.
   - Evidence: [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg); esri_world_imagery_2023
   - Views: [official roof.png](../r01/renders/roof.png); `<cache>/own/o_roof_top.png`; [cmp_13_roof.jpg](cmp_13_roof.jpg); [cmp_14_roof_footprint_overlay.jpg](cmp_14_roof_footprint_overlay.jpg)
2. **-0.15**: Commons vision glass is light blue-grey and reads transparent. The references show very dark, near-black reflective glass in silver mullions, in both sun and overcast light.
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg); [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; [official southeast.png](../r01/renders/southeast.png); [cmp_12_commons_curtain_wall.jpg](cmp_12_commons_curtain_wall.jpg); `<cache>/own/c_commons.png`
3. **-0.05**: Frames: SE storefront framing is white and the L2 punched-window frames dark grey; the references show uniform clear-anodized silver aluminium.
   - Evidence: [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg); [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg); [w23_crop_b_south_L2L3.jpg](../sources/w23_crop_b_south_L2L3.jpg)
   - Views: `<cache>/own/m_lawson_ext_fit.png`; `<cache>/own/o_south_elev.png`; [cmp_11_entrance_storefront.jpg](cmp_11_entrance_storefront.jpg)
4. **-0.05**: Brick reads mauve/pink-brown in neutral light; the references show warm russet-brown brick (dossier calibration targets G/B ~1.7-1.8).
   - Evidence: [w23_commons_CC_BY_SA_2048.jpg](../sources/w23_commons_CC_BY_SA_2048.jpg); [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg); [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg)
   - Views: [official west.png](../r01/renders/west.png); [official southeast.png](../r01/renders/southeast.png); `<cache>/own/m_lawson_ext_fit.png`
5. **-0.05**: Coverage gap: west/north wall materials (banding, stone at the vestibules and porch) cannot be confirmed from photographs.
   - Evidence: viewpoint_coverage.json
   - Views: [official west.png](../r01/renders/west.png); [official north.png](../r01/renders/north.png)

### Consistency across views: 0.8 / 1

Supported by: official 13-view set; own matched and orthographic views.

1. **-0.05**: Four hidden below-grade furniture objects (LWSN_Table_Leg, .001, .003, LWSN_Chair_Base.063; z min -0.345) set the asset bounds, so the sp_render ground drops to about -0.365 and the site apron reads as a raised white tray edge in the official obliques.
   - Evidence: `<cache>/own/gates_reopen.json (lowest_objects)`; `<cache>/official/inspection.json (bounds z -0.345)`
   - Views: [official southeast.png](../r01/renders/southeast.png); [official southwest.png](../r01/renders/southwest.png); [official northeast.png](../r01/renders/northeast.png)
2. **-0.1**: Interior floor slabs poke through the north wall and read as invented exterior plates (rule 7). LWSN_R8_Floor_2_GIS_Outline_Slab (z 4.9-5.1) and LWSN_R8_Floor_3_GIS_Outline_Slab (z 9.8-10.0) follow the GIS ring into the north areaway bump, so both reach y 42.3 while the north wall face is at y 40.61: about 1.7 m of each slab sticks out of the brick at x -3.0..+0.96 and shows as two grey sunshade-like plates beside the L2 and L3 corridor windows in the north views. The vertical ray grid confirms it (24 first hits on the Floor_3 slab at z 10.000 over x -3.0..+0.5, y 41.0..42.0, outside the wall). No source shows any projection there: the plans draw a plain wall, and the LiDAR returns and the 3-inch ortho show only the flush grate at grade.
   - Evidence: lawson_2.PDF and lawson_3.PDF north strips (plain wall, no projection); indiana_lidar_2018 (dossier facade_schedule North L1: 24 returns at -0.08..+0.11 m); [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg); `<cache>/objects_groups.txt (slab bounds y -42.5..42.3)`; `<cache>/rays3_out.json (24 Floor_3 first hits north of y 40.65)`
   - Views: [official north.png](../r01/renders/north.png); [official eye_north.png](../r01/renders/eye_north.png); `<cache>/own/c_north.png`; `<cache>/own/c_nw_eye.png`; `<cache>/own/c_ne_eye.png`; `<cache>/own/o_north_elev.png`; [cmp_17_north_slabs_terrace_deck.jpg](cmp_17_north_slabs_terrace_deck.jpg)
3. **-0.05**: The Tolopka Terrace deck (SE pavilion roof) renders as a black patch in the top view, where the 3-inch ortho shows light paving with furniture. The paving and the Floor_3 slab are coplanar at z 10.000 (vertical ray grid over x 5..14, y -41.5..-33: 136 first hits on LWSN_R8_Floor_3_GIS_Outline_Slab and 115 on LWSN_SP_paving, all at z 10.000); coincident faces like these z-fight and shade each other, the likely cause. The lower lounge and terrace-door panes also read black in the close tower view, consistent with them reflecting the deck. The parapet hides the deck in all 13 official views, so the deduction is kept small.
   - Evidence: [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg); `<cache>/rays3_out.json (terrace window: 136 slab and 115 paving first hits at z 10.000)`
   - Views: `<cache>/own/o_roof_top.png`; `<cache>/own/c_tower_terrace.png`; [cmp_17_north_slabs_terrace_deck.jpg](cmp_17_north_slabs_terrace_deck.jpg); [cmp_14_roof_footprint_overlay.jpg](cmp_14_roof_footprint_overlay.jpg)

## Window and opening counts (reference vs model)

| Facade | Floor | Reference | Model | Match | Source / note |
| --- | --- | --- | --- | :---: | --- |
| South brick face | L1 | 2 storefronts (3 col x 3 row) in cast-stone zone x -10.21..+0.03 | 2 storefronts (3 col) | yes | w23_crop_a, GD-3-2, movie frontal |
| South brick face | L2 | 6 punched windows | 7 punched windows | **no** | GD-3-2, movie frontal, w23_crop_b, lawson_2.PDF |
| South brick face | L3 | bow bay 8 panels x 3 rows | bow bay 8 x 3 | yes | w23_crop_b, GD-3-2, lawson-ext |
| SE pavilion | L1 | projecting box: 2 double doors + 2 sidelights + centre bay; 2 flanking recessed windows | flat ~10-bay storefront incl. 2 door pairs | **no** | lawson-ext, science 2024, w23_crop_e |
| SE pavilion | L2 | 8-light band + 1 narrow window per cheek | 8-light band + 1 per cheek | yes | lawson-ext, science 2024 |
| SE tower | L3 | terrace door + sidelights + 6-light transom | 6-light window + transom row, no door | **no** | w23_crop_c, dedication terrace door |
| L3 lounge 3114 east wall | L3 | 4 col x 2 row window | corner window present (see m_lawson_ext_fit) | yes | lawson-ext, GD-3-2 |
| SE brick block east face | L1-L3 | 0 windows, 3 stone bars | 0 windows, 3 bars | yes | lawson-ext, GD-3-2, movie se_wide |
| East Commons | L1-roof | 10 bays x 6 rows, no spandrels | 13 columns x 6 rows + 2 spandrel strips | **no** | lawson-ext, GD-3-2, movie se_wide, plan mullion ticks |
| East face north part | L3 | 11 | 11 at y 1.6 + 3.1k (ray scans E_z12 / E_z7.2) | yes | flickr 2018, GD-3-2, lawson_3.PDF |
| East face north part | L2 | 11 | 11 at y 1.6 + 3.1k (ray scans E_z12 / E_z7.2) | yes | flickr 2018, GD-3-2, lawson_2.PDF |
| East face north part | L1 | 8 storefront bays (dossier: 7 wide + 1 narrower northernmost, ~1.8 m) | 8 storefront bays on the 4.57 m module (y 1.03..33.00), all ~2.85 m wide | yes | flickr 2018, lawson_1.PDF - Count matches. The narrower northernmost bay is not confirmed by a photograph (plan ambiguous at 200 dpi, photos foreshortened), so its width is not deducted (see UNCERTAINTIES). |
| NE stair tower east face | L1-L3 | 1 full-height slot, ~1.0-1.3 m wide | 1 full-height slot, ~0.5 m wide (y 37.75..38.25) | yes | lawson_1-3.PDF, GD-3-2 right edge (cmp_16), Flickr frame edge - Count matches; the width is deducted under windows and openings (0.05). |
| North face | L1 | 4 punched windows + north vestibule (1 door pair); no door in the wall | 5 windows + 1 door with raised landing + vestibule | **no** | lawson_1.PDF (plan only) |
| North face | L2 | 1 wide 2-light window | 1 2-light window | yes | lawson_2.PDF (plan only) |
| North face | L3 | 1 wide 2-light window | 2 windows (2-light at x +1..+4.2 and a pair at x ~ -9.9) | **no** | lawson_3.PDF (plan only) |
| West face (main wall) | L3 | 19 | 19 | yes | lawson_3.PDF (plan only) |
| West face (main wall) | L2 | 19 | 19 | yes | lawson_2.PDF (plan only) |
| West face (main wall) | L1 | 8 (north run) + blank core + porch double door + 7 (south run) | 8 + blank core + porch door + 7 | yes | lawson_1.PDF (plan only) |
| SW block west face | L1-L3 | SW stair and SW classroom wall solid (0 openings); SW vestibule with 2 door pairs | full-height slot window on the SW stair; glazed SW vestibule | **no** | lawson_1-3.PDF (plan only) |

## Gates

| Gate | Result | Evidence |
| --- | :---: | --- |
| `identity` | pass | The asset is Lawson Hall on its own site and orientation: the floor-slab object LWSN_SP_floor spans x -15.553..16.962, y -42.543..40.611, which equals the GIS LWSN ring bounds (x -15.55..16.96, y -42.54..42.27, the north bump being the flush grate). Matched cameras solved on two photographs (rms 6.8 px GD-3-2, 7.2 px lawson-ext) line up the massing, and the signature elements (curved east Commons, SE limestone pavilion with convex lettered canopy, stone tower, L3 bow bay, NE stone stair tower) are all present. |
| `reference_coverage` | **fail** | modular/AGENTS.md requires adequate exterior-reference coverage. The whole west elevation (~62 m), the SW block west wall (~23 m) and the north elevation (~28 m), about 45-50 % of the perimeter, have no photograph in any public source found by the dossier or the reviewer (Wikimedia Commons, Flickr, KartaView, Purdue CS/news/archives, architect portfolio). Plans, LiDAR and the 3-inch ortho constrain counts and massing only. See viewpoint_coverage.json. |
| `no_unresolved_material_discrepancy` | **fail** | Several model-vs-reference contradictions are unresolved in r01 and are listed as corrections in the dossier itself (facade_schedule.md, updated 2026-12-07 13:58): south L2 has 7 windows against 6 in GD-3-2, the 2006 movie frontal still, W23 and the L2 plan; the Commons has a brick parapet, spandrels and a 13x6 grid against glass-to-cap 10x6 in four photographs; the roof is light grey against charcoal in the 3-inch ortho; north L1/L3 have 3 openings the plans do not show, plus a raised landing where LiDAR shows a flush grate; and the L2/L3 floor slabs run ~1.7 m through the north wall as plates that no source shows. |
| `reopen` | pass | Reviewer re-opened the cache copy in Blender 5.2.3 (own/gates_reopen.json): 1 scene Building_lawson_hall, collection Asset_lawson_hall in the scene, AssetRoot_lawson_hall parent None with matrix deviation 0.0 from identity, 584 asset objects all under the root (582 meshes, 1 light, 1 empty); the official sp_render run on the copy also loaded cleanly (official/inspection.json). |
| `collection` | pass | Asset_lawson_hall exists and holds all 584 objects under AssetRoot_lawson_hall at identity (loc 0, rot 0, scale 1). |
| `portability` | pass | bpy.data.libraries = [], images = [] (no external or packed images), fonts = [] (lettering is mesh), checked on the reviewer copy (own/gates_reopen.json). |
| `no_footprint_regression` | pass | Building shell bounds match the GIS ring: floors x -15.553..16.962 / y -42.543..40.611, brick to y -42.553..42.268 (GIS -42.54..42.27). The asset bounds (x -19.6..19.0, y -45.09..44.3) exceed the ring only by the site apron, the west porch (x -18.0, proven by LiDAR/ortho), the SW and north vestibules, the SE canopy/steps and paving, which the dossier documents as outside the GIS ring. Overlay audit/lawson_hall/second_pass/review_r01/cmp_14_roof_footprint_overlay.jpg: the roof shell sits inside the GIS ring, and the penthouse outline from the reviewer heightmap (13,300 vertical rays) matches the dossier. The L2/L3 slab edges that run ~1.7 m past the north wall into the areaway bump stay within the GIS ring (y 42.3); they are interior geometry showing through the wall and are deducted under consistency, not counted as a shell footprint regression. |

## Findings and required corrections

1. **South brick face, L2 punched windows** (high priority)
   - Problem: 7 windows (centres x -14.45, -12.25, -9.30, -6.35, -3.40, -0.45, +2.50; westernmost edge ~0.6 m from the SW corner); references show 6.
   - Correction: Model 6 punched windows (1.09 x 1.64 m frames, z 6.43-8.07 on a 6.06-6.43 stone sill) centred at x -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 (3.38 m module; 1.58 m SW and 2.15 m SE corner piers).
2. **East Commons curtain wall** (high priority)
   - Problem: Brick parapet band above the glass, 2 opaque spandrel strips, 13 x 6 grid, 0.95 m sill on a stone base, light blue-grey glass.
   - Correction: Run the glass from a ~0.20 m grade curb to a ~0.18 m silver cap at 15.45 m with no brick parapet; 10 curved bays (9 mullions) x 6 rows (transoms at 2.40, 4.70, 7.50, 10.10, 12.75 m); no spandrel bands; very dark slate glass (base ~0.04, 0.065, 0.075) in clear-anodized mullions. Before removing the spandrel strips, cut the L2 slab (LWSN_R8_Floor_2_GIS_Outline_Slab, top z 5.10) back out of the two-storey Commons 1130 volume (dossier: upper Commons atrium void at L2). Today the slab spans the whole Commons, and only the 4.85-5.20 spandrel hides its edge.
3. **Roof membrane (main roof, penthouse, vestibules)** (high priority)
   - Problem: Light grey main roof and near-white penthouse roof; the 4 east drainage crickets are missing.
   - Correction: Charcoal EPDM (~0.025, 0.026, 0.028, roughness 0.75) on the main roof, penthouse and vestibule/porch roofs with light metal copings; add the 4 diamond crickets on the east half (indiana_gio_2023_ortho_3in.jpg).
4. **SE stone tower, L3 opening** (medium priority)
   - Problem: 6-light window with a transom row, sill ~11.06; no door.
   - Correction: Glazed terrace door with sidelights (~3.6 m wide, silver frame) under a 6-light transom, bottom on the terrace deck (~10.05), flanked by 2 silver sconces (w23_crop_c, cs_2006_dedication_terrace_door).
5. **SE pavilion cornice / Tolopka Terrace parapet** (medium priority)
   - Problem: Cornice top ~11.0 m with a heavy stepped profile; hides the tower door band in the matched GD view.
   - Correction: Moulded cornice at z ~10.1-10.75 with about half the current projection/depth, brick inner parapet with flat stone coping at 10.75 and a 2-rail silver tubular guard to 11.15 (cs_2006_dedication_terrace_rail); re-check against m_gd_fit.
6. **SE main entrance storefront and steps** (medium priority)
   - Problem: Flat continuous ~10-bay storefront with a light transom row and white frames; 2 step rails.
   - Correction: Central vestibule box projecting ~0.65 m: [sidelight | double door | centre bay | double door | sidelight], door-head rail ~3.05 m, 4 transom lights to ~4.15 m; 2 recessed wide single-pane flanking windows with knee rails; clear-anodized silver framing; 4 full-flight rails + 1 short centre loop on 7 risers.
7. **North face openings** (medium priority)
   - Problem: L1 has 5 windows + a door (extra window at x ~ -10.9, door at x ~ -0.9); L3 has an extra 2-light pair at x ~ -9.9.
   - Correction: L1: 4 punched windows at x -5.45, -2.41, +0.57, +3.54, no door, solid wall at office 1179; L3: only the wide 2-light corridor window at x +1.0..+4.2 (lawson_1/3.PDF).
8. **North wall, L2/L3 floor slabs (the north plates)** (medium priority)
   - Problem: LWSN_R8_Floor_2_GIS_Outline_Slab (z 4.9-5.1) and LWSN_R8_Floor_3_GIS_Outline_Slab (z 9.8-10.0) follow the GIS ring into the north areaway bump (to y 42.3), so ~1.7 m of each sticks out of the brick (wall face y 40.61) at x -3.0..+0.96 and reads as two grey exterior plates.
   - Correction: Trim both slabs back to the inside face of the north wall (follow the wall line, not the GIS bump; no slab edge outside y 40.61), then re-check north.png and eye_north.png for any remaining plate.
9. **Reference coverage (west and north)** (medium priority)
   - Problem: No photograph of the west, SW block west or north elevations; the reference_coverage gate cannot pass.
   - Correction: Obtain documented public photographs of the west and north elevations (e.g. a new CC photo walk or a Purdue archive image); until then these faces stay plan/LiDAR-supported only.
10. **North entrance area (areaway)** (low priority)
   - Problem: ~0.9 m raised brick landing with steps and rails in front of a wall door at x -3..+1.
   - Correction: Replace the landing, steps and rails with a flush (z ~0.05) concrete-curbed steel areaway grate at x -3.0..+0.96, y 40.6..42.27 (LiDAR: 24 returns at -0.08..+0.11 m); remove the door (see North face openings).
11. **Tolopka Terrace deck (SE pavilion roof)** (low priority)
   - Problem: LWSN_SP_paving and the Floor_3 slab are coplanar at z 10.000 over the terrace; the deck renders as a black patch from above.
   - Correction: Raise the terrace paving to ~10.05 (the terrace door sill datum) or cut the Floor_3 slab out under the terrace, and give the deck the light paving colour seen in indiana_gio_2023_ortho_3in.jpg; re-check in a top view.
12. **West face, SW stair wall** (low priority)
   - Problem: Full-height vertical slot window on the SW stair (Y ~ -23).
   - Correction: Solid brick on L1-L3 with the water table, belt course and coping continuing (plans show zero window marks).
13. **NE stair tower east slot** (low priority)
   - Problem: Full-height slot only ~0.5 m wide (y 37.75..38.25); it almost vanishes in the matched GD-3-2 view.
   - Correction: Widen the slot to ~1.3 m (dossier facade_schedule NE stair tower), dark glass in a silver frame, z ~1.0-13.5, centred on the stair; re-check against cmp_16 (GD-3-2 right edge).
14. **L3 bow bay surround** (low priority)
   - Problem: Thick cream surround on the top and sides of the bay.
   - Correction: Thin clear-anodized frames; brick directly above the bay head (about 20 courses to the 15.85 m coping); keep the stone sill ledge (9.95-10.45).
15. **Frames and brick colour** (low priority)
   - Problem: White storefront frames, dark grey L2 punched-window frames; brick slightly mauve/pink.
   - Correction: Uniform clear-anodized silver (~0.56, 0.58, 0.58) for all frames; brick median ~(0.22, 0.115, 0.068) warm russet with buff mortar (facade_schedule section 3).
16. **Asset hygiene / ground and scene lights** (low priority)
   - Problem: Four hidden below-grade furniture objects set z min -0.345, dropping the sp_render ground and showing the apron as a raised tray. Two visible scene lights outside the asset (LWSN_Sun, LWSN_Sky_Fill) also light every sp_render view.
   - Correction: Delete LWSN_Table_Leg, LWSN_Table_Leg.001, LWSN_Table_Leg.003 and LWSN_Chair_Base.063 (or move them into the interior at their proper height) so the asset bounds start at z 0; remove LWSN_Sun and LWSN_Sky_Fill so the official set uses only the sp_render lighting.

## Interior presence note (unscored, exterior-only mode)

- `scored`: false; `presence`: **complete**
- Unscored presence note (exterior-only mode, brief 1.6, rule 8). Level: complete, with caveats. The asset holds floor plates at L1 (0.90), L2 (LWSN_R8_Floor_2_GIS_Outline_Slab, top 5.10) and L3 (LWSN_R8_Floor_3_GIS_Outline_Slab, top 10.00), a plan-derived partition layout on all three floors (59 LWSN_Plan_Partition walls on L1, LWSN_R8_Floor_2/3_Plan_Derived_Partitions), 2 door leaves, restroom fixtures, 8 L1 office desks, ceilings, stairs with landings and rails, and the signature spaces: Commons 1130 with the Harris video wall, LCD frames, 4 tables and 8 chairs; lecture hall 1142 with 7 tiers and 63 seats; the SE lobby with the Echo spiral sculpture, the Kurz display case and kiosks. Caveats (not scored): the L2 slab spans the two-storey Commons (no atrium void); the 57 stair-flight objects all lie between z 0.8 and 4.2, so no stair reaches L2 (5.10) or L3; partitions are only 2.5-2.8 m tall; L2 and L3 have no furniture; the L2 slab top (5.10) is below the dossier L2 datum (5.40 +/- 0.15); ceilings were not checked floor by floor. Through the glazing (g_commons, g_storefront, c_commons) no void, clipping or slab across a window was seen; the only interior geometry that shows outside is the pair of north slab edges through the wall, deducted under exterior consistency.
- Scope exclusions: Basement (fully below grade: labs, 2 lecture rooms, south mechanical room) is not modelled; dossier facade_schedule.md: out of scope under the sp_render ground rule. Old interior meshes LWSN_Interior_Public_Core and LWSN_Interior_Glass_Partitions sit outside the asset in the render-hidden collection LWSN_Previous_Interior_Reference (world x -281..-265) and were not counted.
- Reviewed views: `<cache>/own/x_cut_x8.png`; `<cache>/own/y_cut_m20.png`; `<cache>/own/z_cut_L2.png`; `<cache>/own/g_commons.png`; `<cache>/own/g_storefront.png`; `<cache>/own/c_commons.png`; `<cache>/own/c_tower_terrace.png`; [interior_presence_cutaways.jpg](interior_presence_cutaways.jpg)

## What separates this score from 10

- Windows/openings: fix the south L2 count (6 at the measured centres), the tower terrace door band, the SE vestibule-box storefront, the 10x6 Commons grid without spandrels from a grade curb, the north L1/L3 counts and the SW stair slot; west/north photos are needed to support the rest.
- Signature: remove the Commons brick parapet (glass to a silver cap), slim and lower the pavilion cornice so the tower door band and lounge window read as in GD-3-2 and lawson-ext, replace the raised north landing with the flush areaway grate, thin the bow surround.
- Proportions/roof: add the 4 roof crickets; correct the pavilion top height; west/north massing rests on LiDAR only.
- Materials: charcoal roof membrane, very dark Commons glass, clear-anodized frames throughout, warmer russet brick.
- Consistency: trim the L2/L3 GIS slabs back inside the north wall (they form the north plates), separate the terrace paving from the Floor_3 slab, and delete the hidden below-grade objects so the ground sits at z 0.
- Gates: reference_coverage needs west/north photographs; no_unresolved_material_discrepancy clears once the corrections above are made.
- Interior: Not scored (exterior-only review mode, AGENT_BRIEF section 1.6).

## Uncertainties

- West (~62 m + 23 m SW block) and north (~28 m) faces are plan/LiDAR/ortho-only; their scores rest on plan marks, and a photograph could reveal further differences (or confirm the model).
- m_w23 and m_science_2024 cameras were not solved (positioned by eye), so those comparisons are used qualitatively; the Flickr camera is approximate. The two key matched views (GD-3-2, lawson-ext) are solved at 6.8-7.2 px rms.
- Pavilion cornice height: the ~0.3 m (ortho) to ~0.8 m (matched-view apparent, includes the larger projection) excess is an estimate; the deduction rests on the visible effect (it hides the lounge window and tower door band that the references show).
- Brick hue judged across different lighting (official grey-sky set vs sunlit photos); the deduction is kept small.
- Only north.png of the official set was re-rendered by the reviewer; the other 12 official views are accepted on the pixel-identity check plus the same SHA and deterministic pipeline.
- East L1 northernmost storefront: the dossier reads it as narrower (~1.8 m), while the model makes all 8 bays ~2.85 m wide. lawson_1.PDF is ambiguous at 200 dpi and the Flickr and lawson-ext photos are too foreshortened to measure, so no deduction is made.
- NE stair slot width (~1.0-1.3 m) is estimated from the right edge of GD-3-2, a foreshortened view. The 0.05 deduction rests on the slot reading clearly in the photograph but almost vanishing in the solved model view.
- The two-storey Commons void (L2 slab cut back) comes from the dossier and plans, not from an exterior photograph. In r01 it is a prerequisite for the Commons correction (so that no slab edge shows once the spandrels go), not a scored defect.
- The reviewer rendered 16 of the 18 planned own views (a server restart cut the job). The modeler agreed to skip the 2 optional ones (c_bow_south, c_west_south); their faces are covered by o_south_elev, m_lawson_ext_fit, o_west_elev and the official south, southwest and west views.
- Two visible scene lights outside the asset (LWSN_Sun 4.2, LWSN_Sky_Fill 1.2) stay on during sp_render, so the official set and the reviewer renders are lit by them on top of the standard rig. The colour deductions therefore rest on material base values plus the references, not on rendered pixel colour alone.
- Tolopka Terrace deck: the black patch shows only in the top view (the parapet hides it in all 13 official views), so it costs only 0.05. That the coplanar faces cause it is an inference from the ray grid.

## Hygiene notes (unscored)

- Hidden below-grade objects inside the asset: LWSN_Table_Leg, LWSN_Table_Leg.001, LWSN_Table_Leg.003, LWSN_Chair_Base.063 (hide_render/hide_viewport true, at the origin, z -0.345..0.345); the change log says they were hidden, not deleted.
- Scene objects outside the asset collection: LWSN_Interior_Public_Core and LWSN_Interior_Glass_Partitions (old interior meshes in the render-hidden collection LWSN_Previous_Interior_Reference, world x -281..-265), plus 4 cameras (Cam_LWSN_TopDown, Cam_LWSN_SE_University, Cam_LWSN_NE_Aerial, Cam_LWSN_SW_WestWing).
- Two visible scene lights outside the asset, LWSN_Sun (energy 4.2) and LWSN_Sky_Fill (1.2), stay enabled in sp_render, so every official and reviewer render is lit by them on top of the standard rig; remove them so the official set uses only the sp_render lighting (scene_extras.json).
- LWSN_Lobby_Glow (450 W area light, in the asset) sits inside the Commons at local (10.5, -10.0, 9.4); the change-log location "(-272, 34, 9.4) far west" is wrong or a world coordinate.

## Evidence

### Comparison sheets (reference | model render)

- [cmp_01_lawson_ext.jpg](cmp_01_lawson_ext.jpg)
- [cmp_02_gd_se.jpg](cmp_02_gd_se.jpg)
- [cmp_03_flickr_se.jpg](cmp_03_flickr_se.jpg)
- [cmp_04_w23_se_high.jpg](cmp_04_w23_se_high.jpg)
- [cmp_05_science_entrance.jpg](cmp_05_science_entrance.jpg)
- [cmp_06_south_face_movie.jpg](cmp_06_south_face_movie.jpg)
- [cmp_07_south_L2L3_w23.jpg](cmp_07_south_L2L3_w23.jpg)
- [cmp_08_south_L1_w23.jpg](cmp_08_south_L1_w23.jpg)
- [cmp_09_gd_tower_terrace.jpg](cmp_09_gd_tower_terrace.jpg)
- [cmp_10_tower_opening.jpg](cmp_10_tower_opening.jpg)
- [cmp_11_entrance_storefront.jpg](cmp_11_entrance_storefront.jpg)
- [cmp_12_commons_curtain_wall.jpg](cmp_12_commons_curtain_wall.jpg)
- [cmp_12b_commons_gd.jpg](cmp_12b_commons_gd.jpg)
- [cmp_13_roof.jpg](cmp_13_roof.jpg)
- [cmp_14_roof_footprint_overlay.jpg](cmp_14_roof_footprint_overlay.jpg)
- [cmp_15_pavilion_cornice_lounge.jpg](cmp_15_pavilion_cornice_lounge.jpg)
- [cmp_16_ne_corner_gd.jpg](cmp_16_ne_corner_gd.jpg)
- [cmp_17_north_slabs_terrace_deck.jpg](cmp_17_north_slabs_terrace_deck.jpg)
- [own_views_sheet.jpg](own_views_sheet.jpg)
- [interior_presence_cutaways.jpg](interior_presence_cutaways.jpg)

### Matched-camera solves

- `m_gd_fit`: GD-3-2: camera local (36.03,-77.71,1.6), heading 323.3 deg, 36.7 mm-eq, rms 6.8 px (tools/camfit.py)
- `m_lawson_ext_fit`: lawson-ext 2006: camera local (24.12,-57.14,1.6), heading 316.9 deg, 29.2 mm-eq, rms 7.2 px

### Official render verification

The reviewer ran scripts/second_pass/sp_render.py on the cache copy (SHA d403c2ca...); its north.png is pixel-identical to the modeler's audit/lawson_hall/second_pass/r01/renders/north.png (mean absolute difference 0.0, tools/pixcmp.py). The sp_render pipeline is deterministic for a given SHA, so the 13-view official set is cited as verified evidence for this SHA. official/inspection.json: 584 objects, bounds [-19.6,-45.087,-0.345]..[19.0,44.3,19.25], Blender 5.2.3.

### Measurements and probes

Window centres and datums on the south face measured on own o_south_elev.png (orthographic, 31.82 px/m at full resolution, centre x -1.5, z 9). Counts on the north, west and east faces read on the verified official north/west/east renders at 3-4x crops (cache v_north_off3.jpg, v_west_L/R.jpg, v_east_commons4.jpg) and on own orthographic elevations where produced. Every facade count and the key datums were then re-measured with read-only ray probes on the cache copy (express lane, tools/probe_rays_lawson.py). rays2_out.json holds 14,670 rays: 0.05 m horizontal scans S z2.5/7.2, N z2.5/7.2/12, W and E z2.5/7.2/12, vertical Commons scans V_y-10.4/-12.4 and the terrace-guard scan G. rays1_out.json holds 182 rays: Commons slab points A_void, Commons wall B_cw, pavilion cornice C_*, floor plates D_*, south L2 E_s_L2. Object inventory: objects_dump.json (584 objects, 56 materials; grouped in objects_groups.txt). Key probe results: south L2 has 7 openings 1.0 m wide; the Commons has 13 bays (2 jambs plus 12 mullions at y -18.25, -16.83, -15.38, -13.88, -12.43, -10.93, -9.43, -7.93, -6.43, -4.95, -3.50, -2.08), 6 glass rows, spandrels at z 4.85-5.20 and 9.80-10.15, a 0.95 sill on a 0-0.90 cast-stone base, glass cap 15.30, brick band 15.35-15.70, coping to 15.85; the east north part has 11 each on L3 and L2 at y 1.6 + 3.1k; east L1 has 8 storefronts ~2.85 m wide on the 4.57 m module; west has L3 19, L2 19, L1 7 + porch door (y 5.35-7.40) + 8, with the SW stair slot 1.1 m wide at y -22.70 on all levels; the NE stair slot is ~0.5 m (y 37.75..38.25); north L1 has openings at x -10.95, -5.45, -2.40, -0.92 (door), +0.58, +3.55 plus the vestibule at +4.9..+7.45, and north L3 has a pair at x -10.5/-9.3 plus the wide window at +1.05..+4.15; the pavilion cornice runs z 10.25-11.05 with no guard rail up to 11.7; the L2 slab (top 5.10) is hit at all 12 Commons points (x 8-15.8, y -1.5..-18.5). rays3_out.json holds 13,300 vertical rays on a 0.5 m grid over the whole site, cast down from z 40 (tools/make_rays3.py; heightmap v_heightmap.png): main roof 15.08, copings 15.88-16.13, tower top 17.08-17.10, penthouse at x -11.5..+2.5 for y -18..+26 with the L-leg to x -15.5 for y -30..-20 and the north overrun (18.0) at x -7.5..-1.0, y 28-31.5, all matching the dossier; over the Tolopka Terrace (x 5..14, y -41.5..-33) the first hits at z 10.000 split between the Floor_3 slab (136) and LWSN_SP_paving (115), so the two are coplanar; north of the north wall (y > 40.65) 24 rays first hit the Floor_3 slab at z 10.000 over x -3.0..+0.5, y 41.0..42.0 (tools/final_counts.py).

Probe and inspection files (reviewer cache): `<cache>/objects_dump.json`, `<cache>/objects_groups.txt`, `<cache>/rays1_out.json`, `<cache>/rays2_out.json`, `<cache>/tools/inspect_objects_lawson.py`, `<cache>/tools/probe_rays_lawson.py`, `<cache>/tools/make_rays.py`, `<cache>/tools/make_rays2.py`, `<cache>/tools/openings.py`, `<cache>/rays3.json`, `<cache>/rays3_out.json`, `<cache>/scene_extras.json`, `<cache>/v_heightmap.png`, `<cache>/tools/make_rays3.py`, `<cache>/tools/heightmap.py`, `<cache>/tools/hm_regions.py`, `<cache>/tools/hm_cells.py`, `<cache>/tools/final_counts.py`, `<cache>/tools/inspect_scene_extras_lawson.py`

### References inspected

- [purdue_news_2006_lawson-ext.jpg](../sources/purdue_news_2006_lawson-ext.jpg)
- [gibraltar_design_se_2017.jpg](../sources/gibraltar_design_se_2017.jpg)
- [flickr_tim1522_49472634441_b.jpg](../sources/flickr_tim1522_49472634441_b.jpg)
- [w23_commons_CC_BY_SA_2048.jpg](../sources/w23_commons_CC_BY_SA_2048.jpg)
- [w23_crop_a_south_L1.jpg](../sources/w23_crop_a_south_L1.jpg)
- [w23_crop_b_south_L2L3.jpg](../sources/w23_crop_b_south_L2L3.jpg)
- [w23_crop_c_se_tower_terrace.jpg](../sources/w23_crop_c_se_tower_terrace.jpg)
- [w23_crop_d_se_drum_canopy.jpg](../sources/w23_crop_d_se_drum_canopy.jpg)
- [w23_crop_e_se_storefront_steps.jpg](../sources/w23_crop_e_se_storefront_steps.jpg)
- [w23_crop_f_commons_edge.jpg](../sources/w23_crop_f_commons_edge.jpg)
- [cs_2006_movie_south_frontal.jpg](../sources/cs_2006_movie_south_frontal.jpg)
- [cs_2006_movie_se_wide.jpg](../sources/cs_2006_movie_se_wide.jpg)
- [cs_2006_dedication_terrace_door.jpg](../sources/cs_2006_dedication_terrace_door.jpg)
- [cs_2006_dedication_terrace_rail.jpg](../sources/cs_2006_dedication_terrace_rail.jpg)
- [cs_2005_movie_steel_slabs.jpg](../sources/cs_2005_movie_steel_slabs.jpg)
- [purdue_science_2024_entrance.jpg](../sources/purdue_science_2024_entrance.jpg)
- [indiana_gio_2023_ortho_3in.jpg](../sources/indiana_gio_2023_ortho_3in.jpg)
- [cs_2006_lawson-dedication4.jpg](../sources/cs_2006_lawson-dedication4.jpg)
- [cs_2006_building-update-march1.jpg](../sources/cs_2006_building-update-march1.jpg)
- research/second_pass/buildings/lawson_hall/sources/plans/lawson_1_first_floor.pdf, lawson_2_second_floor.pdf, lawson_3_third_floor.pdf (rasterised at 200 dpi by the reviewer)
- research/second_pass/buildings/lawson_hall/facade_schedule.md, discrepancy_checklist.md, coverage_matrix.md, research_report.md (dossier, updated 2026-12-07 13:58, commit 0337e88c)
- Gibraltar Design GD-3-2 full-resolution copy in the cache (refs_gd/Purdue-Lawson-Computer-Science-3-2.jpg)

### Reviewed views

- `<cache>/own/m_lawson_ext_fit.png`
- `<cache>/own/m_gd_fit.png`
- `<cache>/own/m_flickr.png`
- `<cache>/own/m_w23.png`
- `<cache>/own/m_science_2024.png`
- `<cache>/own/o_south_elev.png`
- `<cache>/own/o_north_elev.png`
- `<cache>/own/o_east_elev.png`
- `<cache>/own/o_west_elev.png`
- `<cache>/own/o_roof_top.png`
- `<cache>/own/c_sw_eye.png`
- `<cache>/own/c_nw_eye.png`
- `<cache>/own/c_ne_eye.png`
- `<cache>/own/c_north.png`
- `<cache>/own/c_tower_terrace.png`
- `<cache>/own/c_commons.png`
- `<cache>/own/c_base_se_block.png`
- `<cache>/own/g_commons.png`
- `<cache>/own/g_storefront.png`
- `<cache>/own/x_cut_x8.png`
- `<cache>/own/y_cut_m20.png`
- `<cache>/own/z_cut_L2.png`
- [official north.png](../r01/renders/north.png)
- [official south.png](../r01/renders/south.png)
- [official east.png](../r01/renders/east.png)
- [official west.png](../r01/renders/west.png)
- [official northeast.png](../r01/renders/northeast.png)
- [official northwest.png](../r01/renders/northwest.png)
- [official southeast.png](../r01/renders/southeast.png)
- [official southwest.png](../r01/renders/southwest.png)
- [official eye_north.png](../r01/renders/eye_north.png)
- [official eye_south.png](../r01/renders/eye_south.png)
- [official eye_east.png](../r01/renders/eye_east.png)
- [official eye_west.png](../r01/renders/eye_west.png)
- [official roof.png](../r01/renders/roof.png)
- `<cache>/official/north.png (reviewer sp_render run on the copy)`

### Asset hash

- At start: d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e (matched expected; the cache copy hashes the same)
- At evaluation: `d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e` (valid: true)
