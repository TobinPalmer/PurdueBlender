# evaluator_data.py - data for evaluator.py (hicks_library r01 primary review). Points are strings -> exact Fractions.
R = 'audit/hicks_library/second_pass/review_r01/'
W15 = 'WILCOX15_NE: 2015 photo (Purdue/Rebecca Wilcox), full-res 1920 px, purdue.edu/operations/wp-content/uploads/2026/04/Hicks-Undergraduate-Library.jpg'
EA150 = 'EA150_S: e-Archives pulibraries/150 (1982, elevated frontal S face)'
EA198 = 'EA198_SE: e-Archives pulibraries/198 (1982, SSE eye level)'
EA146 = 'EA146_S: e-Archives pulibraries/146 (1982, from State St)'
EA151 = 'EA151_W: e-Archives pulibraries/151 (1982, WSW eye level)'
ORTHO = 'ESRI_Z20_Z21: Esri/Indiana GIO orthophoto 2023-02-11'

CRITERIA = {
 'windows_openings': {'label': 'Windows and openings', 'max': '3.0',
  'citations': [W15, EA150, EA198, EA146, EA151, ORTHO, R + 'window_counts.json'],
  'deductions': [
   {'points': '0.5', 'reason': 'S face: both slot windows above the SW and SE berms are missing (reference 2 slots + recess; model recess only). Raycast at z 2.2: solid brick x -13.08..-3.73 and 3.38..13.12.',
    'evidence': [EA150, EA198, EA146], 'view': [R + 'sheet_03_south_face_1982.jpg', 'renders el_s, m_150_s, m_198_se']},
   {'points': '0.25', 'reason': 'W face: the slot above the SW berm (about y -6.0..-3.1) is missing; raycast solid brick y -7.55..-2.41 at z 2.2.',
    'evidence': [EA151], 'view': [R + 'sheet_04_west_face_1982.jpg', 'renders el_w, m_151_w']},
   {'points': '0.3', 'reason': 'E face (the only face in a modern photo, main entry with the yellow name sign): the door pair is modelled at y 0.99..2.90, 3.4 m N of the S jamb (photo u 742-837 px through the fitted camera); the photo shows it at the S end of the recess (u 597-640 px, about y -1.8..0.05 depending on recess depth) with all fixed bays N of it. Model has 2 full bays S of the door and 1 N.',
    'evidence': [W15], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', R + 'sheet_02_phys23_details.jpg', 'renders phys23, el_e, c_e_door']},
   {'points': '0.1', 'reason': 'E slot: extent y -5.95..-3.61 and head z 2.64 match the photo, but the sill is too low (frame bottom 1.88 vs about 2.05-2.10 m): 0.76 m tall vs about 0.55 m.',
    'evidence': [W15, EA198], 'view': [R + 'sheet_02_phys23_details.jpg', R + 'sheet_08_details.jpg', 'render c_e_slot', 'scratch/proj_phys23.json']},
   {'points': '0.15', 'reason': 'W recess: 3 full-height fixed bays (1.62/1.59/1.56 m) from z 0.10 plus a 0.19 m sliver; 1982 photo shows 4 bays of about 1.2 m on a solid light sill about 0.65 m high N of the door.',
    'evidence': [EA151], 'view': [R + 'sheet_04_west_face_1982.jpg', 'render el_w']},
   {'points': '0.1', 'reason': 'N recess: bay division not supported (0.28-0.29 m slivers beside the piers, 0.63 m sub-bays beside the door); pier side faces in the photo read deeper than the 0.55 m square piers.',
    'evidence': [W15], 'view': ['render el_n', 'render c_n_glass', 'scratch/n_recess_zoom.jpg']},
   {'points': '0.1', 'reason': 'Supported points withheld: S door position/bay count not visible in any reference; N face only seen at a grazing angle.',
    'evidence': [EA150, W15], 'view': ['renders el_s, el_n']},
  ]},
 'signature_architecture': {'label': 'Signature architecture', 'max': '2.5',
  'citations': [W15, EA150, EA198, EA151, ORTHO],
  'deductions': [
   {'points': '0.35', 'reason': 'The slot-window family over the berm crests (S x2, E, W) is a defining motif of the S (State St) and W elevations; only the E slot is modelled, so the S face reads as a blank box over its recess.',
    'evidence': [EA150, EA198, EA151, W15], 'view': [R + 'sheet_03_south_face_1982.jpg', R + 'sheet_04_west_face_1982.jpg']},
   {'points': '0.15', 'reason': 'Brick detailing: no vertical control joints (visible on the E face in 2015) and no soldier-course heads at the recess/slot heads (1982).',
    'evidence': [W15, EA198], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', 'render el_e']},
   {'points': '0.05', 'reason': 'Coping reads as a heavy dark band in eye-level views; the photo shows a thin cap line.',
    'evidence': [W15], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', 'render c_coping']},
  ]},
 'proportions_massing_roof': {'label': 'Proportions, massing and roof', 'max': '2.0',
  'citations': [ORTHO, 'LIDAR18 (modeler analysis)', 'GIS_FID197 ring', W15],
  'deductions': [
   {'points': '0.15', 'reason': 'Recess depth: glazing 1.6 m behind the face on all sides. Through the fitted camera the 2015 photo shows the E recess S return wall at u 491-557 px vs the model 497-625 px, i.e. about 0.8 m (+-0.2) deep; N pier sides suggest about 1.1 m (LiDAR lower bound 1.12 m on N). The soffit reads as a deep bright ceiling instead of a shallow shaded band.',
    'evidence': [W15, 'LIDAR18 lower bound (D4)'], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', 'scratch/e_jamb_zoom4.jpg', 'scratch/proj_phys23.json']},
   # (roof perimeter bevel: not deducted - the 2023 orthophoto cannot resolve a sloped membrane strip; see uncertainties)
    # (no deduction)
  ]},
 'materials_colour': {'label': 'Materials and colour', 'max': '1.5',
  'citations': [W15, EA146, ORTHO, 'scratch/colour_stats.json'],
  'deductions': [
   {'points': '0.15', 'reason': 'Wall brick too light, red-pink and uniform; the photo shows dark purple-brown brick with dark headers and strong variegation (same pixel box E wall: photo median RGB 78,66,64, luminance CV 0.36; render 92,75,68, CV 0.28).',
    'evidence': [W15], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', 'render phys23']},
   {'points': '0.15', 'reason': 'Berm pavers: uniform salmon with prominent light joints; the photo shows buff to orange-brown pavers varying unit to unit with dark, recessed joints.',
    'evidence': [W15], 'view': [R + 'sheet_10_e_recess_depth_and_materials.jpg', 'render c_hiptoe']},
   {'points': '0.05', 'reason': 'Coping colour dark charcoal; references show a light grey/bronze cap (2015 thin light line, 1982 light coping, 2023 white membrane to the edge).',
    'evidence': [W15, EA150, ORTHO], 'view': ['render c_coping', 'render el_n']},
  ]},
 'consistency': {'label': 'Consistency across views', 'max': '1.0',
  'citations': [W15, EA150, EA151],
  'deductions': [
   {'points': '0.25', 'reason': 'Fidelity is uneven between faces: the E face carries a slot over its SE berm while the S and W faces, which have the same motif in the references, are blank; W/E entrance glazing patterns differ from the references.',
    'evidence': [EA150, EA151, W15], 'view': ['renders el_e, el_s, el_w, se_eye, sw_eye']},
   {'points': '0.05', 'reason': 'N face coverage only grazing: consistency of the N bays cannot be confirmed.',
    'evidence': [W15], 'view': ['render el_n']},
  ]},
}

GATES = {
 'identity': {'result': 'pass', 'evidence': 'SHA-256 of modular/buildings/hicks_library.blend = c8fefc15785e5308c9db92a72a73533572d97f37cb05df5b62541c0220d2faa8 as expected (checked at the start, before each Blender run and by evaluator.py); building id hicks_library, revision r01, commit d738235; one scene Building_hicks_library, collection Asset_hicks_library, root AssetRoot_hicks_library.'},
 'reference_coverage': {'result': 'pass', 'evidence': 'Every face and the roof is covered by at least one dated public reference once the reviewer-found Purdue e-Archives photos are included (viewpoint_coverage.json): E and N by the 2015 Wilcox photo (1920 px original; N only grazing), S by e-Archives 150/198/146 (1982), W by e-Archives 151 (1982), roof and plan by the 2023 orthophoto, LiDAR 2018 and the GIS ring. Caveats, reflected in the scores: S and W only 1982; the modeler reference_index.json lacks all e-Archives photos (finding F12); the S door/bays and the N bay division are not resolvable (points withheld).'},
 'no_unresolved_material_discrepancy': {'result': 'fail', 'evidence': 'modular/AGENTS.md: a known wrong window pattern or other material exterior mismatch must be corrected. Known wrong window patterns remain: 3 of the 4 slot windows are missing (S face x2, W face x1), the E entrance door pair is in the wrong bay (3.4 m N of the S jamb instead of at the S end), and the W glazing has 3 full-height bays instead of 4 bays on a sill (window_counts.json; sheets 02, 03, 04, 10).'},
 'reopen': {'result': 'pass', 'evidence': 'The byte-identical review copy (same SHA) opened without errors in fresh Blender 5.2.3 LTS background sessions launched by run_blender.py and rendered every view (cache renders/review_meta_part1.json, review_meta_part2.json); the modeler r01/fresh_open.json agrees (scene, collection and identity root present, 346 objects, no libraries or images).'},
 'collection': {'result': 'pass', 'evidence': 'Asset_hicks_library is linked to the scene and holds all 346 objects (scene_objects_outside_asset = []); AssetRoot_hicks_library is an EMPTY with no parent and identity transform, 34 direct children; the above-grade exterior is HIKS_SP_Exterior (11 objects). Unscored hygiene: 311 furnishing objects are not parented to the root.'},
 'portability': {'result': 'pass', 'evidence': '0 images, 0 libraries, 0 linked or override ids, 0 node groups; 30 procedural materials; no objects without material; no hidden render objects (review_meta_part1.json).'},
 'no_footprint_regression': {'result': 'pass', 'evidence': 'HIKS_SP_Exterior bounds x -15.551..15.690, y -10.087..8.773 (31.24 x 18.86 m) match the GIS FID197 berm-toe ring bbox 31.25 x 18.88 m within 0.02 m; the 26.2 x 13.9 m box (0.38 deg) and the notches align with the 2023 orthophoto (r01/comparisons/cmp_plan_orthophoto.jpg, sheet_06).'},
}

THRESHOLD_APPROVAL = "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction."

HYGIENE = [
 '311 furnishing objects (HIKS_2013_Study_Furnishing_Interpretation 219, HIKS_R2_2013_Furnishing_Details 92) are not parented to AssetRoot_hicks_library, so moving the root would leave them behind (pre-existing from the first pass; not a gate failure because the collection and root rules are met).',
 'Inspection cameras Cam_HIKS_01..07 appear to keep first-pass framings; only Cam_HIKS_08_PHYS23_NE_Match is fitted for r01. Re-aim or remove them so the shared views are reproducible.',
 'r01/renders/ is framed on the whole Asset collection (bounds include the 10 m deep soil plinth), so its cameras sit low; renders_grade/ (framed on HIKS_SP_Exterior) is the usable set.',
]

UNCERTAINTIES = [
 'S and W faces are documented only by 1982 photos; the slots and the W bay pattern are assumed to survive (the E slot of the same family still exists in 2015). A dated post-1982 photo of S/W could change findings F1, F2 and F6.',
 'S door position and bay count are not visible in any reference (trees, glare): neither credit nor deduction.',
 'N face is seen only at a grazing angle; pier sizes and bay division are unverified (0.1 + 0.05 withheld).',
 'Recess depth is measured on one oblique photo through the modeler-fitted camera (radial k1 0.219): E about 0.8 m +-0.2; N may differ (LiDAR lower bound 1.12 m).',
 'The E door position depends on the recess depth used in the projection (about y -1.8..-0.6 at 1.1 m, -1.15..0.05 at 0.8 m); either way it is at the S end of the recess, not where modelled.',
 'Berm crest height: 1982 photo 150 suggests about 2.0 m, LiDAR 1.47-1.69 m, model 1.75 m: not deducted.',
 'Berm finish after the masonry work with metal coverings planned for May-Aug 2026 (Purdue BoT documents) is unknown; no post-work photo found.',
 'Colour numbers are indicative (unknown white balance, different light); the darker purple-brown brick and the dark paver joints are judged on the 2015 photo (1982 colour film reads the brick lighter/tan).',
 'The PHYS23 reference is dated 2015-06-04 by EXIF; the modeler lists it as 2023, its republication date.',
 'The roof perimeter bevel in the model can be neither confirmed nor refuted by the 2023 orthophoto: not deducted.',
 'Part-2 reviewer renders were made at 60% resolution and 0.6x samples because of CPU contention (5 concurrent Blender jobs); measurements rely on the 1 cm raycast and the full-resolution part-1 PHYS23 render.',
]

FINDINGS = [
 {'id': 'F1', 'facade_or_feature': 'S face - slot windows over the SW and SE berms', 'priority': 'high',
  'problem': 'Both slots are missing, so the S (State Street) face reads as a blank brick box over its central recess; 1982 photos 150/198/146 show two long slots. Raycast at z 2.2: solid brick x -13.08..-3.73 and 3.38..13.12.',
  'required_correction': 'Add two slots at about x -11.2..-5.8 and 5.4..11.2, glazing about 0.5-0.55 m tall (sill about z 2.05-2.10 on/just above the berm crest, head about z 2.6 on the recess-head line), same frame, glass and soldier-course head as the corrected E slot.'},
 {'id': 'F2', 'facade_or_feature': 'W face - slot window over the SW berm', 'priority': 'high',
  'problem': 'Missing: 1982 photo 151 shows a slot at about y -6.0..-3.1; raycast finds solid brick y -7.55..-2.41 at z 2.2.',
  'required_correction': 'Add a slot at about y -6.0..-3.1 with the same section as the corrected E slot; keep no slot over the NW berm.'},
 {'id': 'F3', 'facade_or_feature': 'E face (main entry) - entrance door pair', 'priority': 'high',
  'problem': 'Door pair modelled at y 0.99..2.90 (3.4 m N of the S jamb) with 2 full fixed bays S of it and 1 N; the 2015 photo shows the door pair (yellow name sign) at the S end of the recess with all fixed bays N of it.',
  'required_correction': 'Move the door pair to the S end of the recess (about y -1.8..0.05 depending on the corrected recess depth; check with Cam_HIKS_08_PHYS23_NE_Match), keep at most a narrow panel or stile S of it, divide the glazing N of the door into equal fixed bays, and move the sign with the door.'},
 {'id': 'F4', 'facade_or_feature': 'All faces - depth of the glazed recesses', 'priority': 'medium-high',
  'problem': 'Glazing sits 1.6 m behind the face everywhere; through the fitted 2015 camera the E recess S return ends at u 557 px vs the model 625 px, i.e. about 0.8 m deep (+-0.2); N pier sides suggest about 1.1 m (LiDAR lower bound 1.12 m on N). The deep, bright soffit changes the read of every face.',
  'required_correction': 'Re-fit the set-back per face (E about 0.8 m, N about 1.1-1.2 m, S/W from the 1982 photos), then re-check the door and slot projections against the photo.'},
 {'id': 'F5', 'facade_or_feature': 'E face - slot window over the SE berm', 'priority': 'medium',
  'problem': 'Frame bottom at z 1.88 makes the slot 0.76 m tall; the photo puts the sill at about z 2.05-2.10 (about 0.55 m tall). Ends (y -5.95..-3.61) and head (z 2.64) match.',
  'required_correction': 'Raise the sill to about z 2.05-2.10; keep the head and ends.'},
 {'id': 'F6', 'facade_or_feature': 'W face - recess glazing N of the door', 'priority': 'medium',
  'problem': '3 full-height fixed bays (1.62/1.59/1.56 m) from z 0.10 plus a 0.19 m sliver; 1982 photo 151 shows 4 bays of about 1.2 m on a solid light sill about 0.65 m high, and a wide stile by the door.',
  'required_correction': 'Re-divide into 4 bays of about 1.2 m over a solid sill about 0.65 m high; remove the sliver; keep the S-end door (already correct).'},
 {'id': 'F7', 'facade_or_feature': 'N face - recess bay division and piers', 'priority': 'low-medium',
  'problem': '0.28-0.29 m slivers beside the piers and 0.63 m sub-bays beside the door look like a mechanical division; in the photo the pier side faces read deeper than the 0.55 m square piers.',
  'required_correction': 'Use equal bays between piers and door (no slivers unless a reference shows them); run the piers the full corrected recess depth.'},
 {'id': 'F8', 'facade_or_feature': 'All faces - wall brick', 'priority': 'medium',
  'problem': 'Too light, red-pink and uniform: in the same E-wall pixel box the photo median is RGB 78,66,64 with luminance CV 0.36; the render is 92,75,68 with CV 0.28.',
  'required_correction': 'Darken to a purple-brown blend with dark headers and stronger unit-to-unit variation; check on the PHYS23 matched view.'},
 {'id': 'F9', 'facade_or_feature': 'Berms - brick pavers', 'priority': 'medium',
  'problem': 'Uniform salmon with a prominent light joint grid; the photo shows buff to orange-brown pavers varying unit to unit with dark recessed joints.',
  'required_correction': 'Re-colour to a variegated buff/orange-brown blend with dark, recessed joints.'},
 {'id': 'F10', 'facade_or_feature': 'All faces - brick detailing', 'priority': 'medium',
  'problem': 'No vertical control joints (visible on the E face in 2015 and in 1982 photo 198) and no soldier-course heads over the recess and slot openings (1982 photo 198).',
  'required_correction': 'Add control joints at the photo positions (E face first) and soldier-course heads over every recess and slot.'},
 {'id': 'F11', 'facade_or_feature': 'Coping', 'priority': 'low',
  'problem': 'Reads as a thick dark charcoal band in eye-level views and in plan; the 2015 photo shows a thin light grey line, 1982 photos a light coping, the 2023 orthophoto a white edge.',
  'required_correction': 'Make the coping a thin light grey (or light bronze) cap; keep the 4.80 m top.'},
 {'id': 'F12', 'facade_or_feature': 'Reference set and dossier', 'priority': 'medium',
  'problem': 'reference_index.json lacks the Purdue e-Archives photos, which are the only S and W evidence, and uses the 616 px copy of the 2015 photo (dated 2023); this is why the S/W slots and the W bay pattern were missed.',
  'required_correction': 'Add e-Archives 146/150/151/198 (and 206 as design intent) with the credit "Courtesy Purdue University Libraries, Archives and Special Collections" as reduced derivatives, the 1920 px original of the Wilcox photo (EXIF 2015-06-04), and update coverage_matrix.md and viewpoint_log.json.'},
 {'id': 'F13', 'facade_or_feature': 'Asset hygiene (unscored)', 'priority': 'low',
  'problem': '311 furnishing objects are not parented to AssetRoot_hicks_library; Cam_HIKS_01..07 appear to keep first-pass framings.',
  'required_correction': 'Parent the furnishings to the root (keep transforms); re-aim or remove the stale cameras.'},
]

CA = 'C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/hicks_library/review_r01/'
ASC = 'Courtesy Purdue University Libraries, Archives and Special Collections'

SEPARATES = {
 'windows_openings': {'lost': 1.5, 'to_recover': 'Add the S slots x2 and the W slot (F1, F2: 0.75); move the E door pair to the S end of its recess and re-divide the E bays (F3: 0.3); raise the E slot sill (F5: 0.1); W recess as 4 bays on a sill (F6: 0.15); regular N bays and full-depth piers (F7: 0.1); the 0.1 withheld for coverage needs new evidence (a dated photo of the S recess, a frontal N view).'},
 'signature_architecture': {'lost': 0.55, 'to_recover': 'Slot family on the S and W faces (0.35); vertical control joints and soldier-course heads (0.15, F10); thin light coping (0.05, F11).'},
 'proportions_massing_roof': {'lost': 0.15, 'to_recover': 'Re-fit the glazing set-back per face: E about 0.8 m, N about 1.1-1.2 m (F4).'},
 'materials_colour': {'lost': 0.35, 'to_recover': 'Darker, variegated purple-brown wall brick (0.15, F8); variegated buff/orange-brown pavers with dark joints (0.15, F9); light coping (0.05, F11).'},
 'consistency': {'lost': 0.3, 'to_recover': 'Fixing F1, F2, F3 and F6 makes the faces consistent with each other and with the references (0.25); the 0.05 for N coverage needs a better N reference.'},
 'ceiling_with_current_evidence': '9.85: 0.15 stays withheld for the S-door and N-face coverage gaps until better references exist.',
}

EVIDENCE = {
 'references': [
  {'id': 'WILCOX15_NE (modeler id PHYS23_NE)', 'date': '2015-06-04 (EXIF)', 'url': 'https://www.purdue.edu/operations/wp-content/uploads/2026/04/Hicks-Undergraduate-Library.jpg',
   'credit': 'Purdue University / Rebecca Wilcox', 'local_copy': CA + 'refs/Hicks-Undergraduate-Library.jpg (1920 x 1278)',
   'covers': 'E face (whole, oblique), N face (grazing), NE/SE berms, coping', 'note': 'Full-resolution original found by the reviewer; the modeler used a 616 px copy dated 2023 (republication).'},
  {'id': 'EA150_S', 'date': '1982', 'url': 'https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/150', 'credit': ASC,
   'local_copy': CA + 'refs/earchives/pulibraries_150.jpg', 'covers': 'S face (elevated, frontal), roof, SW/SE berms'},
  {'id': 'EA198_SE', 'date': '1982', 'url': 'https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/198', 'credit': ASC + ' (gift of D.F. Moses)',
   'local_copy': CA + 'refs/earchives/pulibraries_198.jpg', 'covers': 'S face oblique, S part of the E face; soldier-course heads, control joints'},
  {'id': 'EA146_S', 'date': '1982', 'url': 'https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/146', 'credit': ASC,
   'local_copy': CA + 'refs/earchives/pulibraries_146.jpg', 'covers': 'S face from State St (partly screened)'},
  {'id': 'EA151_W', 'date': '1982', 'url': 'https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/151', 'credit': ASC,
   'local_copy': CA + 'refs/earchives/pulibraries_151.jpg', 'covers': 'W face (near-frontal): recess, S-end door, 4 bays on a sill, SW slot'},
  {'id': 'EA206_SKETCH', 'date': '1980', 'url': 'https://earchives.lib.purdue.edu/digital/collection/pulibraries/id/206', 'credit': 'Walter Scholer and Associates; ' + ASC,
   'local_copy': CA + 'refs/earchives/pulibraries_206.jpg', 'covers': 'S/E design intent only (not scored)'},
  {'id': 'ESRI_Z20_Z21', 'date': '2023-02-11', 'local_copy': 'audit/hicks_library/second_pass/sources/esri_aerial_crop_z20.jpg (wide crop); sheet_06 uses the modeler +-30 m mosaic cache/hicks_library/scratch/aerial_z20_raw.jpg', 'covers': 'roof, plan, berms, walks'},
  {'id': 'LIDAR18', 'date': '2018-04-20', 'local_copy': 'audit/hicks_library/second_pass/research/lidar/lidar_analysis.json, lidar_refine.json', 'covers': 'heights, berm slopes, recess-depth lower bound 1.12 m on N (modeler analysis, used as supporting data)'},
  {'id': 'GIS_FID197', 'covers': 'berm-toe footprint ring (bbox 31.25 x 18.88 m)'},
 ],
 'reviewer_files': [R + 'viewpoint_coverage.json', R + 'window_counts.json', R + 'sheet_01..sheet_10 (JPEG, each <= 2 MB)', R + 'evaluator.py', R + 'evaluator_data.py', R + 'review.md', R + 'report.md'],
 'reviewer_analyses_cache': [
  CA + 'renders/raycast.json and scratch/rays_summary.txt (1 cm raycast of every face, z 0.3-3.0 m)',
  CA + 'scratch/proj_phys23.json (model points projected through Cam_HIKS_08 into the 1920 px photo: recess depth, E door, E slot)',
  CA + 'scratch/colour_stats.json, colour_crops.jpg (same-box colour statistics photo vs render)',
  CA + 'scratch/e_jamb_zoom4.jpg, e_recess_zoom.jpg, n_recess_zoom.jpg (photo zooms)',
  CA + 'renders/review_meta_part1.json (gate data, part-1 view settings), renders/review_meta_part2.json (part-2 view settings)',
 ],
 'modeler_material_checked': [
  'audit/hicks_library/second_pass/reference_index.json, change_log.md, sources/',
  'research/second_pass/buildings/hicks_library/ (README.md, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md)',
  'audit/hicks_library/second_pass/research/ (lidar/, cam_fit_phys23_v2.json, aerial/)',
  'audit/hicks_library/second_pass/r01/comparisons/cmp_phys23.jpg, cmp_plan_orthophoto.jpg',
  'audit/hicks_library/second_pass/r01/closeups/c_erecess.jpg, c_nrecess.jpg, c_door_n.jpg',
  'audit/hicks_library/second_pass/r01/interior_cuts/cut_x.jpg, cut_y.jpg, cut_z.jpg',
  'audit/hicks_library/second_pass/r01/fresh_open.json',
 ],
}

SHEETS = ['sheet_01_phys23_NE_matched.jpg', 'sheet_02_phys23_details.jpg', 'sheet_03_south_face_1982.jpg', 'sheet_04_west_face_1982.jpg',
          'sheet_05_east_north_faces.jpg', 'sheet_06_plan_orthophoto.jpg', 'sheet_07_obliques_roof.jpg', 'sheet_08_details.jpg',
          'sheet_09_interior_presence.jpg', 'sheet_10_e_recess_depth_and_materials.jpg']
LOGS = '.git/next30/logs/blender_hicks_library_20261207_'

REVIEWED_VIEWS = {
 'reviewer_renders_full_settings': {
  'note': ('Run 1 (Blender started 15:02Z, log ' + LOGS + '095824_290688.log): raycast, then phys23, el_n, el_s, el_e, el_w and roof saved 15:06-15:12Z; '
           'killed by the 15:12Z PAUSE. el_e, el_w and roof are kept from run 1. Run 2 (Blender started 15:29Z, log ' + LOGS + '102945_22924.log) '
           're-did the raycast, phys23, el_n and el_s at the same settings (saved 15:33-15:58Z) and was then stopped because five Blender jobs shared the CPU.'),
  'views': [
   {'name': 'phys23', 'file': CA + 'renders/phys23.jpg', 'type': 'perspective through Cam_HIKS_08_PHYS23_NE_Match (modeler fit to the 2015 photo; checked by the reviewer with projected model points, scratch/proj_phys23.json)', 'res': [1848, 1227], 'samples': 24},
   {'name': 'el_n', 'file': CA + 'renders/el_n.jpg', 'type': 'orthographic N elevation', 'res': [1600, 520], 'samples': 16},
   {'name': 'el_s', 'file': CA + 'renders/el_s.jpg', 'type': 'orthographic S elevation', 'res': [1600, 520], 'samples': 16},
   {'name': 'el_e', 'file': CA + 'renders/el_e.jpg', 'type': 'orthographic E elevation (run 1)'},
   {'name': 'el_w', 'file': CA + 'renders/el_w.jpg', 'type': 'orthographic W elevation (run 1)'},
   {'name': 'roof', 'file': CA + 'renders/roof.jpg', 'type': 'orthographic top view, 36 m (run 1)'},
   {'name': 'raycast', 'file': CA + 'renders/raycast.json', 'type': '1 cm horizontal raycast of every face at z 0.3-3.0 m (summary scratch/rays_summary.txt)'},
  ]},
 'reviewer_renders_reduced': {
  'note': ('Run 3 (log ' + LOGS + '110145_14632.log; queued 16:01Z, rendered 16:31-16:57Z, exit 0): 60% resolution and 0.6x samples because of CPU contention. '
           'Used for presence, framing and defects, not for measurements. Settings per view in renders/review_meta_part2.json.'),
  'folder': CA + 'renders/',
  'views': ['m_150_s (approx. pose of e-Archives 150)', 'm_151_w (approx. pose of e-Archives 151)', 'm_198_se (approx. pose of e-Archives 198)',
            'c_e_door', 'c_e_slot', 'c_n_glass', 'c_s_glass', 'c_w_glass', 'c_coping', 'c_hiptoe',
            'cut_x', 'cut_y', 'cut_z', 'ne_eye', 'se_eye', 'sw_eye', 'nw_eye', 'plan60 (ortho 60 m, local origin)', 'se_high'],
 },
 'comparison_sheets': [R + s for s in SHEETS],
 'modeler_views_consulted': [
  'audit/hicks_library/second_pass/r01/renders_grade/ (primary set) and r01/renders/',
  'audit/hicks_library/second_pass/r01/comparisons/cmp_phys23.jpg, cmp_plan_orthophoto.jpg',
  'audit/hicks_library/second_pass/r01/closeups/c_erecess.jpg, c_nrecess.jpg, c_door_n.jpg',
  'audit/hicks_library/second_pass/r01/interior_cuts/cut_x.jpg, cut_y.jpg, cut_z.jpg',
 ],
}

INTERIOR = {
 'scored': False,
 'presence': 'partial',
 'summary': ('The asset keeps the first-pass interior. At grade there is an entrance lobby behind the recess glazing (floor about z 0.03, ceiling about z 3.0 with light panels '
             'that show through the glass). Below grade there are two levels: a furnished study level at about z -5.3 and a lower level down to about z -9.95. They have columns, '
             'a central spiral stair in a railed opening, two carpeted study zones with tables and chairs, desks along the north side, a few low stacks, doors and a tunnel stub '
             'to the north. There are no partitioned rooms and the lower level is mostly empty. This is floors plus some furnishing and one stair, not a full evidence-based '
             'layout, so the presence level is partial (AGENT_BRIEF 1.6). The through-glazing close-ups of all four recesses show a dark interior with ceiling panels and '
             'reflections. No voids, clipping or slabs across the glass were found, so no exterior points were deducted for the interior.'),
 'reviewed_views': [CA + 'renders/' + v + '.jpg' for v in ('cut_x', 'cut_y', 'cut_z', 'c_s_glass', 'c_w_glass', 'c_n_glass', 'c_e_door')]
                   + [R + 'sheet_09_interior_presence.jpg', 'audit/hicks_library/second_pass/r01/interior_cuts/cut_x.jpg, cut_y.jpg, cut_z.jpg (modeler)'],
 'accepted': None,
 'note': 'Exterior-only mode (AGENT_BRIEF 1.6): there is no interior score, interior accepted is n/a (null), and overall_accepted equals accepted.',
}
