"""Review data for the PSYC second-pass primary review r01 (exterior-only mode). Imported by evaluator.py.
Every deduction cites reference evidence and a review render (cache/psychological_sciences/review_r01/renders/).
Sheets in this folder: cmp_w004, cmp_w001, cmp_k7_006, cmp_s7_001, cmp_k7_005, cmp_V1, cmp_ORT1, official_views_contact,
ortho_elevations_NS, ortho_elevations_EW, closeups_contact, interior_cutaways, dsm_compare (.jpg).
"""
S = 'audit/psychological_sciences/second_pass/sources/'
W004 = S + 'wayback_2001_psych_dept_building2_w004(_x3).jpg'
W001 = S + 'wayback_1999_psychmap_w001(_crop_x3).jpg'
K7006 = S + 'k7_006_clinical_buildfr_2003(_x3).jpg'
COV = 'review_r01/viewpoint_coverage.json (57% of est. 2597 m2 facade area unreferenced, 19% thumbnail-only s7_001)'
DSM = 'review_r01/dsm_compare.json + dsm_compare.jpg (LiDAR 2018 DSM vs review ray-cast, 1860 core cells)'

CRITERIA = {
 'windows_openings': {'max': 3.0, 'deductions': [
  {'points': 1.0, 'reason': 'Placement, counts and sizes on the E main face, S courtyard face, stem E/W/S faces and west-wing faces '
   'are extrapolated from the north-face vocabulary (modeler D5/D6 "estimate"). About 57% of facade area has no reference and 19% is '
   'seen only at thumbnail resolution, so these elevations cannot be credited as verified (AGENTS.md: missing coverage reduces supported points).',
   'evidence': COV + '; reference_index.json; discrepancy_checklist D5, D6', 'view': 'o_east, o_south, o_west, v_southeast, v_southwest, c_s_face, c_stem_e, c_west_wing'},
  {'points': 0.25, 'reason': 'Upper-row frames/divisions read as thin flat mullions on one continuous glass island per row, set only '
   '~0.15-0.25 m back. w004 shows the lower row as projecting fin-like mullions in deep recesses; w001 shows deep reveals with strong head shadows.',
   'evidence': W004 + '; ' + W001 + '; cmp_w004.jpg, cmp_w001.jpg', 'view': 'm_w004, m_w001, c_n_oblique, c_n_ribbons'},
  {'points': 0.1, 'reason': 'Even on the photographed north face only ~10 F1 openings (east part) are visible; the remaining slots and '
   'the main entrance are hidden by foliage. The entrance composition (model 4-panel storefront + transom at x -8) differs from the '
   'k7_005 cartoon (triple door), which is schematic, so it is unverified.',
   'evidence': W004 + '; k7_005 cartoon; cmp_k7_005.jpg', 'view': 'o_north, c_main_door, m_k7005'},
 ]},
 'signature_architecture': {'max': 2.5, 'deductions': [
  {'points': 0.3, 'reason': 'NW corner contradicts two photographs and LiDAR. In the model the brick F4 west wall stands at x~-11.9, about 1 m '
   'behind the main-block corner, with a recessed brick corner pier (x -13.1..-11.4, top 13.28 m). w001 and k7_006 show the F4 west edge flush '
   'with the corner and sky beyond, as the modeler\'s own D3 states. LiDAR reads 17-18 m at x -14..-12 over y -5..20.',
   'evidence': W001 + '; ' + K7006 + '; discrepancy_checklist D3; ' + DSM + ' (zones x -14..-12)', 'view': 'm_w001 (F4 edge px 790 vs precast end px 825), m_k7006 (px 1200 vs 1237), c_nw_corner, v_northwest'},
  {'points': 0.05, 'reason': 'Lanterns sit about 0.3-0.5 m low: they straddle the brick top in the matched render, but in w004 they are mounted wholly on the precast above it.',
   'evidence': W004 + '; cmp_w004.jpg', 'view': 'm_w004, c_lantern_slots'},
  {'points': 0.05, 'reason': 'The entrance-glass lettering "Psychological Sciences Building" with the gold slash motif (V1, 2014) is absent on every model entrance.',
   'evidence': 'PSYC-V1 door lettering 2014 (sources/); cmp_V1.jpg', 'view': 'c_e_vestibule, c_main_door'},
  {'points': 0.5, 'reason': 'Defining features outside the north face have no photographic reference: the main north entrance (cartoon only, foliage in w004), '
   'both stem vestibules, the NE door, the courtyard face, the large windowless precast panel on the stem S face and the roof equipment. '
   'Their character is unverified.',
   'evidence': COV + '; discrepancy_checklist D5, D6', 'view': 'c_main_door, c_e_vestibule, c_stem_e, c_s_face, v_south, v_roof'},
 ]},
 'proportions_massing_roof': {'max': 2.0, 'deductions': [
  {'points': 0.3, 'reason': 'The brick F4 block is about 1 m too small on its W, E and S sides (and over the stem) vs LiDAR. The LiDAR F4 spans about x -12.5..27.8 '
   'against the model\'s about -11.9..26.8, and continuous 1-2 cell strips show LiDAR 17-18 m where the model has the 12.64-13.28 m base roof (44 S + 25 E + 19 W + 7 over-stem = 95 cells). '
   'The F4 north edge shows no such strip, so this is not a gridding artefact. The W edge is confirmed by w001/k7_006.',
   'evidence': DSM + ' zones 1, 2, 4, 6, 7, 10', 'view': 'o_top, v_roof, v_southeast, cmp_ORT1'},
  {'points': 0.15, 'reason': 'The stem 3-storey east wall sits about 1.5-2 m west of the LiDAR edge: LiDAR 13 m at x -4..-2, y -21..-17, where the model has '
   'the 3.34 m east vestibule deck. LiDAR also reads the stem about 11 m wide against the model\'s ~9.2 m, so the stem/vestibule massing on the east side is off.',
   'evidence': DSM + ' zone 8', 'view': 'o_top, c_stem_e, v_southeast'},
  {'points': 0.1, 'reason': 'Roof items: the penthouse is about 1 m too far west (8 cells: model 20.31 m where LiDAR is 17 m), the stem exhaust unit is about 3 m too tall '
   '(16.2 vs 13 m) and a small >19 m roof unit near (7, 0) is missing.',
   'evidence': DSM + ' zones 5, 9', 'view': 'v_roof, o_top, o_east'},
  {'points': 0.1, 'reason': 'Storey heights, coping/parapet lines and setbacks of the E, S and stem elevations are checked only against the LiDAR DSM, not against any photograph.',
   'evidence': COV, 'view': 'o_east, o_south, o_west'},
 ]},
 'materials_colour_depth': {'max': 1.5, 'deductions': [
  {'points': 0.3, 'reason': 'Facade depth is too shallow. The ribbon recesses are ~0.15-0.25 m against the deep reveals in w004/w001. '
   'w004 shows a dark shadow line where the precast band meets the brick top (the band is proud or overhangs); the model has only a thin light ledge.',
   'evidence': W004 + '; ' + W001 + '; ref zoom of w004 NE part', 'view': 'm_w004, c_n_oblique, c_ne_corner, c_lantern_slots'},
  {'points': 0.15, 'reason': 'Glass is one opaque, uniform, near-black material (PSYC_SP_Glass: alpha 1, transmission 0, roughness 0.06) on '
   'continuous 41 m islands. Ribbons read as flat dark strips, with none of the reflection or tint variation seen in the photos.',
   'evidence': 'renders/inventory.json; ' + W001 + '; PSYC-V1', 'view': 'c_n_ribbons, c_e_face, v_eye_north'},
  {'points': 0.15, 'reason': 'Colours rest only on low-resolution 1995-2003 photographs and one 2014 door photo. The model brick reads slightly pinker and more saturated '
   'than the brown-red brick of w004/V1. Materials of the E, S and stem faces are unverified.',
   'evidence': W004 + '; PSYC-V1; discrepancy_checklist D10', 'view': 'c_ne_corner, c_e_vestibule, m_w004'},
 ]},
 'consistency_views': {'max': 1.0, 'deductions': [
  {'points': 0.15, 'reason': 'Matched views are only approximate: the w004 camera is closer than the photo, the s7_001 match is poor (building small, '
   'thumbnail reference), and the NW corner differs from both w001 and k7_006.',
   'evidence': 'cmp_w004.jpg, cmp_s7_001.jpg, cmp_w001.jpg, cmp_k7_006.jpg', 'view': 'm_w004, m_s7001, m_w001, m_k7006'},
  {'points': 0.25, 'reason': 'Whole-building consistency can be checked against references only on the north face and the west-wing silhouette. '
   'The E, S and stem elevations are internally consistent with the north vocabulary but unverified.',
   'evidence': COV, 'view': 'official_views_contact.jpg, ortho_elevations_NS.jpg, ortho_elevations_EW.jpg'},
 ]},
}

GATES = {
 'identity': {'pass': True, 'evidence': 'Purdue GIS feature 239, BLDG_ABBR PSYC, 703 3rd Street, NUM_LEVELS 5 (ring in research/.../live_feature_239_2026-10-30.geojson). '
  'Department-captioned photos w001/w022, w004, k7_006, k7_005 and s7_001 show this building; PSYC-V1 lettering. Modeler D1 (Peirce Hall photos excluded) is confirmed.'},
 'reference_coverage': {'pass': False, 'evidence': 'viewpoint_coverage.json: only ~24% of facade area is photo-covered (north face, partly hidden by foliage), 19% is seen only in '
  'the 1995 thumbnail s7_001, and 57% (E, S courtyard, stem faces, west-wing N) has no reference. All usable photos are low-resolution 1995-2003 images; there is no current '
  'photograph of any elevation, no aerial oblique, and no entrance close-up registered to a face. Inadequate for a 9.5 verification.'},
 'no_unresolved_material_discrepancy': {'pass': False, 'evidence': 'Unresolved: (1) NW corner F4 set back about 1 m with a recessed corner pier, against w001 + k7_006 + LiDAR and the modeler\'s own D3; '
  '(2) F4 extents about 1 m short on the W/E/S edges and the stem east wall 1.5-2 m short vs LiDAR (dsm_compare.json); (3) shallow upper-row reveals / missing precast shadow line vs w004/w001.'},
 'reopen': {'pass': True, 'evidence': 'renders/gate.json: the cache copy (SHA 3e2648a4...3c28) opened cleanly in Blender 5.2.3 LTS (run_blender.py, exit 0, REVIEW_RENDER_OK 40); '
  'scene Building_psychological_sciences; 150 objects.'},
 'collection': {'pass': True, 'evidence': 'gate.json: collection Asset_psychological_sciences is linked to the scene with no child collections; EMPTY AssetRoot at identity with no parent; '
  'objects_not_under_root = []; 109 MESH, 40 FONT, 1 EMPTY; no objects without material (7 interior objects hidden in render).'},
 'portability': {'pass': True, 'evidence': 'gate.json: no linked libraries, no images or external file paths; the only font is the builtin Bfont.'},
 'no_footprint_regression': {'pass': True, 'evidence': 'dsm_compare.json: outside_ring_model_cells_gt_1m = 0. World bounds x[-38.918, 38.908], y[-24.465, 24.547] vs ring x[-38.858, 38.858], '
  'y[-24.345, 24.344] (<=0.2 m overshoot at copings); the o_top ring overlay (cmp_ORT1.jpg) follows the GIS ring; orientation and scale are kept.'},
}

FINDINGS = [
 {'facade_or_feature': 'NW corner / F4 west edge', 'priority': 'high', 'problem': 'F4 brick wall inset ~1 m (x~-11.9) behind a recessed brick corner pier (x -13.1..-11.4, 13.28 m); photos and LiDAR show the F4 flush with the corner.',
  'required_correction': 'Extend the F4 west wall to the main-block west face (~x -13.1/-12.5 per LiDAR) so it is flush with the corner as in w001/k7_006, and remove the recessed corner pier or justify it with a photo.'},
 {'facade_or_feature': 'F4 block footprint (E, S, W edges and over the stem)', 'priority': 'high', 'problem': 'About 1 m undersized vs LiDAR (95 cells in edge strips).',
  'required_correction': 'Re-fit the F4 outline to the LiDAR 16.5-19 m region (about x -12.5..27.8, with the south edge ~1 m further south incl. over the stem), then re-check that the north edge stays put.'},
 {'facade_or_feature': 'Stem east wall / east vestibule', 'priority': 'medium', 'problem': 'The 3-storey stem east wall is ~1.5-2 m west of the LiDAR edge; the stem reads ~11 m wide in LiDAR vs ~9.2 m.',
  'required_correction': 'Move the stem east wall out to the LiDAR edge (x ~-1 to -2 at y -21..-8) and shrink or re-place the east vestibule to match the LiDAR 2-6 m cells.'},
 {'facade_or_feature': 'North-face upper ribbons (F2/F3)', 'priority': 'medium', 'problem': 'Shallow recess with thin flush mullions; the photos show deep reveals and projecting fin-like mullions.',
  'required_correction': 'Deepen the ribbon recess (head and sill reveals ~0.4-0.6 m) and model the narrow piers as projecting precast fins with depth, matching the w004 oblique and the w001 head shadows; apply the same to all ribbons.'},
 {'facade_or_feature': 'Precast band / brick-top junction', 'priority': 'medium', 'problem': 'w004 shows a dark shadow line (precast proud of or overhanging the brick); the model has a thin light ledge.',
  'required_correction': 'Make the precast spandrel project ~0.1-0.2 m beyond the brick face (or add a recessed shadow joint) so the junction casts the dark line seen in w004.'},
 {'facade_or_feature': 'E, S, stem and west-wing elevations', 'priority': 'high', 'problem': 'About 57% of facade area has no reference; window counts and features are estimates.',
  'required_correction': 'Obtain registered photos of the E face, S courtyard face, stem faces and west wing (Purdue archives/e-Archives, Flickr pages, Commons, recent campus imagery) and re-verify counts. Otherwise the coverage gate stays failed.'},
 {'facade_or_feature': 'Glazing material', 'priority': 'low', 'problem': 'One opaque near-black glass on continuous islands reads as flat strips.',
  'required_correction': 'Use a glass with reflection and slight tint variation (or per-pane variation). If it is made transmissive, first fix the slab/storey mismatch, which would then show through.'},
 {'facade_or_feature': 'North lanterns', 'priority': 'low', 'problem': 'Mounted ~0.3-0.5 m low, straddling the brick top.',
  'required_correction': 'Raise both lanterns so the bracket sits wholly on the precast above the brick top, as in w004.'},
 {'facade_or_feature': 'Roof: penthouse, exhaust unit, roof unit', 'priority': 'low', 'problem': 'Penthouse ~1 m too far west; stem exhaust unit ~3 m too tall; a >19 m unit near (7, 0) is missing.',
  'required_correction': 'Shift the penthouse ~1 m east to the LiDAR >19 m region (about x -7.6..-2.1), lower the stem exhaust unit to ~13 m, and add the small roof unit.'},
 {'facade_or_feature': 'Entrance glazing lettering', 'priority': 'low', 'problem': 'The V1 "Psychological Sciences Building" lettering with the gold slash is absent.',
  'required_correction': 'Add the lettering decal to the entrance door glass once its face is registered (likely a stem vestibule); keep it as text or curve geometry, with no external image.'},
 {'facade_or_feature': 'Main north entrance', 'priority': 'low', 'problem': 'The 4-panel storefront + transom differs from the k7_005 triple door and no photo shows it.',
  'required_correction': 'Find a photo of the north entrance and match its panel count, canopy and reveal; until then record it as an estimate.'},
 {'facade_or_feature': 'Interior slabs vs exterior storeys (unscored)', 'priority': 'low', 'problem': 'Slabs S0-S4 (z 0.28-12.12) put 5 levels inside the 3-storey base; S1 cuts the F1 slots at 3.24 m and S2 sits at the F2 sill. Hidden only because the glass is opaque.',
  'required_correction': 'Set the floor slabs to the exterior storey lines (F2 floor below the 6.1 m sill, F3 below 9.6 m, F4 at the base roof), so the interior does not clash once glazing is transparent.'},
]

EVIDENCE = {
 'references_used': [W004, W001 + ' (= w022)', K7006, 'k7_005 cartoon (schematic, low weight)', 's7_001 (1995 WSW thumbnail)', 'PSYC-V1 door lettering 2014 (face not registered)',
  'GIS ring FID 239 (live_feature_239_2026-10-30.geojson)', 'LiDAR 2018 DSM grid (audit/psychological_sciences/second_pass/research/lidar_fine_map.txt / lidar_analysis.json)'],
 'reviewer_searches': 'Commons geosearch around PSYC and web searches found no additional registered PSYC exterior photos (see viewpoint_coverage.json).',
 'dsm': {'cells': 1860, 'mean_abs_m': 0.619, 'median_abs_m': 0.36, 'p90_abs_m': 0.96, 'within_1m': 0.913, 'within_1_5m': 0.926, 'model_low_gt_1_5m': 122, 'model_high_gt_1_5m': 16, 'outside_ring_gt_1m': 0},
 'window_counts': 'review_r01/window_counts.json (model raw: window_counts_model_raw.json)',
 'sheets': ['cmp_w004.jpg', 'cmp_w001.jpg', 'cmp_k7_006.jpg', 'cmp_s7_001.jpg', 'cmp_k7_005.jpg', 'cmp_V1.jpg', 'cmp_ORT1.jpg', 'official_views_contact.jpg',
  'ortho_elevations_NS.jpg', 'ortho_elevations_EW.jpg', 'closeups_contact.jpg', 'interior_cutaways.jpg', 'dsm_compare.jpg'],
 'render_cache': 'C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/psychological_sciences/review_r01/renders (Cycles CPU, run_blender.py, exit 0, REVIEW_RENDER_OK 40)',
 'what_matches': 'NE brick pier with recessed bands; tall narrow deep-set F1 slots in red-brown brick on the east part of the N face; buff precast spandrel; 2 lanterns; '
  'alternating wide/narrow upper-row panes at the west end; brick F4 penthouse level; 1-storey west wing with light fascia and tall windowless brick masses behind (s7_001); '
  'dark bronze storefront frames (V1); footprint follows GIS ring; DSM 91% of cells within 1 m.',
}

REVIEWED_VIEWS = ['v_north', 'v_northeast', 'v_east', 'v_southeast', 'v_south', 'v_southwest', 'v_west', 'v_northwest', 'v_roof', 'v_eye_north', 'v_eye_east',
 'v_eye_south', 'v_eye_west', 'o_north', 'o_south', 'o_east', 'o_west', 'o_top', 'm_w004', 'm_w001', 'm_k7006', 'm_s7001', 'm_k7005', 'c_e_face', 'c_e_vestibule',
 'c_lantern_slots', 'c_main_door', 'c_ne_corner', 'c_nw_corner', 'c_n_oblique', 'c_n_ribbons', 'c_stem_e', 'c_sw', 'c_s_face', 'c_west_wing',
 'x_sec_north_y10', 'x_sec_west_x10', 'x_plan_z2', 'x_plan_z8', 'x_persp_cut']

UNCERTAINTIES = [
 'All usable photos are 1995-2003 low-resolution images; later changes (doors, signage, glazing) cannot be excluded.',
 'The w004 ground line is hidden by shrubs, so the brick-base and spandrel heights (model 4.06 m / 2.04 m) are checked only by ratio against the window row (~1.2 photo vs 1.36 model) and are not deducted.',
 'The LiDAR 17 m cells at x 6..13, y 20..23 (13 cells) may be tree canopy or a real F4 north projection; not deducted.',
 'LiDAR 1 m gridding can shift edges by up to one cell; F4 and stem deductions rely on the absence of a strip on the F4 north edge and, for the W edge, on photos.',
 'The face of the V1 entrance (lettering) is not registered.',
 'The modeler matched cameras are estimates; the reviewer re-used them, and the s7_001 match is weak.',
 'The automated window classifier placed 2 exterior-glass islands >1.5 m inside the ring (probably re-entrant faces); no defect was seen in the orthos, but they were not individually located.',
]

INTERIOR = {'scored': False, 'presence': 'partial',
 'summary': 'Floor slabs S0-S4 (z 0.28/3.24/6.20/9.16/12.12) give 5 levels inside the 3-storey base, so they do not match the exterior storeys: S1 crosses the F1 slots and S2 sits at the F2 sill (hidden only by opaque glass). '
  'Each level has one row of 5-7 labelled rooms (reception/waiting, participant suite, research seminar, offices, behavioural lab, graduate hub, interview/testing, research support) with desks, chairs, monitors, '
  'a reception counter and observation glazing. No stairs, cores or signature space were seen, the F4 appears empty, and 7 interior objects are hidden in render. Exterior glass is opaque, so nothing is visible from outside.',
 'reviewed_views': ['x_sec_north_y10', 'x_sec_west_x10', 'x_plan_z2', 'x_plan_z8', 'x_persp_cut', 'c_n_ribbons', 'interior_cutaways.jpg']}
