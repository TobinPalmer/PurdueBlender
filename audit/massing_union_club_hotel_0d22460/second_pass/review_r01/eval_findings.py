"""Gates, interior note, evidence, views, window counts, findings, uncertainties and notes for the
r01 primary review of massing_union_club_hotel_0d22460. Imported by evaluator.py."""

R = 'research/second_pass/buildings/massing_union_club_hotel_0d22460/'
S = 'audit/massing_union_club_hotel_0d22460/second_pass/sources/'

GATES = {
    'identity': {'result': 'pass', 'evidence': 'Asset modular/buildings/massing_union_club_hotel_0d22460.blend, scene '
                 'Building_massing_union_club_hotel_0d22460, collection Asset_massing_union_club_hotel_0d22460, footprint '
                 'object "Union Club Hotel" at campus (235.8, -284.8); matched photos (porte-cochere "UNION CLUB HOTEL", '
                 'tower, oriel) align with the model in six solved cameras. SHA-256 38af9560...e885 matches.'},
    'reference_coverage': {'result': 'fail', 'evidence': 'Only the east faces from y 0 to 77 (porte-cochere, E_part, '
                           'S_body east, tower, middle block east) and the roof are covered by photographs (CDG, MARR-01/02, '
                           'SHIEL, SHIEL-2, DD33, ESRI, LIDAR). All west faces, the north face, the north courtyard faces '
                           'and most of the 5-storey 1955 north block (about 70 % of facade area) have no photograph; 2019 '
                           'plan sheets L02/L03 give window positions only. Reviewer searches (Commons geosearch 250 m, '
                           'web search) found nothing more. Needed: ground or oblique photos of the west (plaza/parking) '
                           'side, the north face and courtyard, or archival elevations of the 1955 addition. See '
                           'viewpoint_coverage.json.'},
    'no_unresolved_material_discrepancy': {'result': 'fail', 'evidence': 'Photo- and plan-contradicted items remain: S_body '
                           'east window count (+2 pairs per upper floor), F bay 3.4-4.5 m south of its reference position, '
                           'middle-block east count (+1 pair per floor), 5 dormers 4-7 m off and the wrong dormer form, '
                           'tower parapet crenellated instead of a flat coped parapet with carved panels.'},
    'reopen': {'result': 'pass', 'evidence': 'Reviewer fresh open of the cache copy in Blender 5.2.3 (fresh_open_check.json): '
               'SHA match, scene/collection/AssetRoot present, root at identity, 183 objects / 182 meshes, no objects without '
               'material; all reviewer renders produced from that copy.'},
    'collection': {'result': 'pass', 'evidence': 'Asset_massing_union_club_hotel_0d22460 with AssetRoot at identity; '
                   'inspection_copy.json not_under_root = []. Hygiene note: a default "Collection" (Cube, Light, Camera) '
                   'and an orphan "Material" exist in the file outside the asset collection (not in the reviewed renders).'},
    'portability': {'result': 'pass', 'evidence': 'linked_libraries = [], external_images = [] (only the "Render Result" '
                    'viewer image); 11 materials, all procedural/internal (fresh_open_check.json, inspection_copy.json).'},
    'no_footprint_regression': {'result': 'pass', 'evidence': 'World bounds X 235.652-276.932, Y -284.826 to -165.255 vs '
                                'GIS source bounds X 235.802-276.507, Y -284.826 to -165.414 (manifest.json): south edge '
                                'exact, other edges within 0.15-0.42 m (eaves, porte-cochere overhang per LIDAR). Footprint '
                                'object 106 vertices, digest 97e4e7cd...481b identical to the modeler r01 check; '
                                'orientation and scale unchanged.'},
}

INTERIOR = {
    'presence': 'none',
    'summary': 'No interior geometry: the cutaways along both axes show closed solid volumes that render black (no slabs, '
               'rooms, partitions or ceilings). Glass is opaque (UCH_Glass, transmission 0), so nothing is visible through '
               'the windows; no interior_layout.md (exterior-only mode, brief 1.6). Unscored.',
    'reviewed_views': ['renders/x_ns.jpg', 'renders/x_we.jpg', 'renders/x_we_north.jpg', 'renders/g_vest.jpg',
                       'renders/g_mid.jpg'],
}

EVIDENCE = [
    {'id': 'CDG', 'path': R + 'sources/circle_design_group_exterior.jpeg', 'use': 'S_body east windows, F bay, D bay; camera rms 1.5 px'},
    {'id': 'MARR-02', 'path': R + 'sources/marriott_exterior_dusk.jpg', 'use': 'east face south part, dormers, Block A corner'},
    {'id': 'MARR-01', 'path': R + 'sources/marriott_exterior.jpg', 'use': 'tower parapet and panels, oriel, middle block east, north block (far)'},
    {'id': 'SHIEL', 'path': S + 'shiel_ext_2024.jpg', 'use': 'porte-cochere S face, lettering, E_part gable'},
    {'id': 'SHIEL-2', 'path': S + 'shiel_ext2_2024.jpg', 'use': 'porte-cochere, E_part gable; left edge is the PMU (outside asset)'},
    {'id': 'DD33', 'path': S + 'commons_DD33_2012_porte_cochere_east.jpg', 'use': 'porte-cochere E gable, E_part skylight, dormer gap y 20-28 (2012, pre-renovation)'},
    {'id': 'ESRI', 'path': S + 'esri_z20_aerial_clean.jpg', 'use': 'roof plan, dormer positions (lean ~0.3 x height checked against LIDAR tower)'},
    {'id': 'LIDAR', 'path': R + 'lidar_roof_heights.json', 'use': 'eave/ridge/flat-top heights of every wing'},
    {'id': 'PLAN-L02/L03', 'path': S + 'bot2019_plan_L02_tile0_northup.jpg (+ L03 sheet, cache bot/img_13.jpg, img_17.jpg)', 'use': 'window rhythm on all faces at levels 2-3'},
    {'id': 'GIS', 'path': R + 'sources/purdue_footprint_live_2026-10-30.geojson', 'use': 'footprint ring'},
    {'id': 'sheets', 'path': 'comparisons/*.jpg', 'use': 'reference | render sheets, zoom pairs (z_*.jpg), roof overlays (cmp_roof_ortho_*.jpg)'},
    {'id': 'tables', 'path': 'window_counts.md, viewpoint_coverage.json, fresh_open_check.json, inspection_copy.json, tools/review_views.json', 'use': 'counts, coverage, gates, cameras'},
]

REVIEWED_VIEWS = (['renders/%s.jpg' % v for v in (
    'north', 'east', 'south', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
    'eye_north', 'eye_east', 'eye_south', 'eye_west',
    'm_cdg', 'm_marr02', 'm_marr01', 'm_shiel', 'm_shiel2', 'm_dd33',
    'c_porte_se', 'c_tower_se', 'c_mid_east', 'c_court_e', 'c_north_ne', 'c_north_nw', 'c_west_s', 'c_west_n',
    'g_vest', 'g_mid', 'x_ns', 'x_we', 'x_we_north')]
    + ['renders/roof_ortho.jpg', 'comparisons/cmp_roof_ortho_full.jpg (roof ortho aligned to ESRI)'])

WINDOW_COUNTS = {
    'table': 'window_counts.md',
    'S_body_east_F2_F3': {'reference': 6, 'model': 8, 'source': 'CDG, MARR-02, DD33, PLAN'},
    'middle_east_F1_F3': {'reference': 5, 'model': 6, 'source': 'MARR-01, PLAN'},
    'tower_east_oriel': {'reference': '3 facets x 3 floors', 'model': 'same', 'source': 'MARR-01'},
    'dormers': {'reference': 9, 'model': 9, 'note': '5 of 9 are 4-7 m off position', 'source': 'MARR-01/02, DD33, ESRI'},
    'S_body_west_F2_F3': {'reference': '1 single + 5 pairs', 'model': '6 pairs', 'source': 'PLAN only'},
    'middle_west_F2_F3': {'reference': '1 single + 5 pairs', 'model': '6 pairs', 'source': 'PLAN only'},
    'north_west_F1_F5': {'reference': '10 (grouped pairs)', 'model': '10 (even singles)', 'source': 'PLAN only'},
    'north_face': {'reference': 'unverified (plan module)', 'model': '7 per floor'},
}

def Fd(face, problem, fix, prio):
    return {'facade_or_feature': face, 'problem': problem, 'required_correction': fix, 'priority': prio}

FINDINGS = [
    Fd('S_body east face (y 9-41), floors 2-3', '8 window groups per floor vs 6 in the reference (extra pairs; 32.4 should be ~34.8).',
       'Per floor: keep the D-bay pair; main-wall pairs ~16.5, ~22.7, ~28.7, ~34.8 (floor 1 north of E_part: ~28.7, ~34.8); F-bay pair ~39.4. Delete the pairs at 14.0 and 20.4 and re-space the rest.', 'high'),
    Fd('F bay (front gable, S_body east)', 'y 34.1-37.9, 3.8 m wide; reference apex ~39.4-40.5, plan bay ~36.7-41.6.',
       'Move the bay to y ~36.7-41.6 (~4.9 m wide) with its gable and pair centred ~39.4-40; re-check the recessed wall/pair north of it against CDG.', 'high'),
    Fd('Middle block east face (y 47-77), floors 1-3', '5 pairs + NE bay per floor vs 4 pairs + NE bay.',
       'Use 4 pairs at ~50.9, 57.0, 63.0, 69.1 plus the NE-bay pair ~74.5 on every floor.', 'high'),
    Fd('Dormers (S_body and middle block)', 'Counts right; S_body east 17.3/26.3, S_body west 14.0/26.0, middle east 51.0/61.5 are 4-7 m off; narrow steep doghouse form.',
       'Move to S_body east ~19.5-20.5 and ~31-33.5, S_body west ~21 and ~34, middle east ~55 and ~67.5 (middle west ~50/56.5/68.5 ok); rebuild as broad (~2.7 m) gable dormers with louvres and trim.', 'high'),
    Fd('Tower parapet', 'Full regular crenellation; reference is a flat stone-coped parapet with small raised corner blocks and carved light-stone shield panels (S and E faces).',
       'Replace the crenellation with a flat coped parapet at LiDAR 15.0-15.2, small corner blocks and carved panels; give the lower stepped section north of the tower its small crenellation.', 'high'),
    Fd('Render artefacts', 'Black square voids on tower merlons; black slivers at wall bases, kneelers, eave corners; black band under the porte soffit; black squares at window frame corners and mullion junctions.',
       'Close gaps/overlaps and fix normals so no black voids render (check c_tower_se, g_vest, g_mid views).', 'medium'),
    Fd('Block A NE corner (y 0.4-4.8)', 'Large quoins not present on the building.', 'Plain brick corner with stone caps/bands; quoins belong to the PMU bay outside the asset.', 'medium'),
    Fd('S_body west face (plan only)', '6 even pairs, straight wall.', 'Single ~11.0; pairs ~16.5, 22.6, 28.8, 34.9; stepped bay (+0.4 m) y 36.8-42.1 with pair ~39.5; check the L02 glazed screen 12.6-19.6.', 'medium'),
    Fd('Middle block west face (plan only)', 'Pair at 47.0, 5.2 m rhythm, straight wall.', 'Single ~46.4; pairs ~50.9, 57.0, 63.4, 69.1; step-out with pair ~74.5.', 'medium'),
    Fd('North block west and courtyard faces', 'Even singles; plans (and MARR-01 at distance) show grouped pairs.',
       'West: 81.6; 85.7/87.4; 91.2/93.1; 98.7/100.6; 106.0/107.8; 113.9. Courtyard x 15.33: 84.7/86.6, 91.6/93.5, 98.7/100.6.', 'medium'),
    Fd('North block NE (N_proj, cross gable)', 'Flat parapet box rising above the eave; MARR-01 shows slate mansard with a stone-coped gable end there, and a louvred cross gable not matched to NCrossBay x 23.9.',
       'Model a pitched/coped gable end over the 2.4 m projection (ridge ~18.0 per LiDAR) instead of the parapet box; verify the cross-gable position against MARR-01.', 'medium'),
    Fd('E_part skylight', 'Dark flat panel x 27.3-28.6.', 'Six-pane light glazing in dark frames near the ridge (x ~26.7, y ~19-23).', 'low'),
    Fd('Porte-cochere lettering', 'Letters thinner/smaller than the photo.', 'Larger bold "UNION CLUB HOTEL" per SHIEL/SHIEL-2; flags optional.', 'low'),
    Fd('Materials', 'Brick pinkish/uniform; glass opaque flat dark.', 'Deeper red-orange variegated brick; glass with reflectance/depth.', 'low'),
    Fd('File hygiene', 'Default Collection (Cube, Light, Camera) and orphan Material in the .blend outside the asset collection; a 2 MB .blend1 backup beside the asset (git-ignored).', 'Remove the default Collection and orphan Material at the next save; delete the .blend1 locally.', 'low'),
]

UNCERTAINTIES = [
    'Plan positions use the calibration y = 44.3 + (sheet_x - 1700)/18.25 anchored on the oriel centre and the north face (about +-0.5 m).',
    'CDG suggests the wall north of the F bay and the tower south face sit further north/east than modelled (or the tower is taller); this conflicts with LiDAR (tower y 40.85-47.3, parapet 15.0-15.2) and was not deducted.',
    'MARR-01 far right (~110 m): the north block appears ~1.8 m lower in the photo than in the render; LiDAR (eave 16.0-16.6, flat top 18.4-18.8) agrees with the model, so not deducted; NE gable positions are approximate.',
    'ESRI z20 is not a true ortho (lean about 0.3 x height; overlay calibrated to roof outlines near 10 m); dormer positions from it are +-1 m and agree with MARR-01/02 and DD33.',
    'DD33 is a 2012 pre-renovation photo (old lettering, older C link); used for massing, skylight and dormer evidence only.',
    'Porte-cochere width (model about 7.4 m vs GIS ring 6.63 m; LiDAR shows a 0.6 m overhang) and C-link parapet height (LiDAR sparse) not deducted.',
    'D bay: photo/plan put its pair at ~11.6-11.85, LiDAR apex cells at y 8-10.5; the model (bay 8.68-12.5, pair 10.59) lies between, so not deducted.',
    'Floor-1 rhythm of the S_body east face north of E_part and of the courtyard notch is hidden by trees in all photos.',
    'West, north and courtyard faces are unverified beyond plan rhythm (no photos).',
]

NOTES = [
    'Review mode exterior-only (brief 1.6); interior recorded unscored as presence none.',
    'Modeler matched cameras are unreliable: their MARR-01 camera (46, 2, 1.7, hdg 343) gives 152 px rms on the reviewer point pairs (tools/m01_pairs.json) and does not frame the photo; MARR-02 and SHIEL also misframe. Reviewer solves (tools/review_views.json): CDG rms 1.5 px, SHIEL-2 5.6, DD33 7.3, MARR-01 10, MARR-02 14.6, SHIEL 16.5.',
    'SHIEL-2 left edge (Tudor-arched window) is the PMU east wing south of y 0.4, outside the asset; not deducted.',
    'N_proj flat roof at 18.0 is LiDAR-consistent; the deduction is for the photo-contradicted roof form only.',
    'Builder heights agree with LiDAR: south mansard 10.2/12.4 (LiDAR 9.8-10.0/12.2-12.5), middle 10.4/12.8 (10.3-10.5/12.6-13.0), north 16.3/18.6 (16.0-16.6/18.4-18.8), tower parapet 15.1 (15.0-15.2), stair penthouse 20.4 + 0.45 (20.3-21.5), porte ridge 8.0 (7.8-8.1), E_part ridge 7.2 (7.2).',
]
