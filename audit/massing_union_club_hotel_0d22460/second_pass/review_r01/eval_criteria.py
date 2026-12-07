"""Criteria and deductions for the r01 primary review of massing_union_club_hotel_0d22460.
Imported by evaluator.py. Positions are research-local metres (x east, y north).
Reference keys: CDG, MARR-01, MARR-02, SHIEL, SHIEL-2, DD33, ESRI, LIDAR, PLAN-L02/L03 (see eval_findings.EVIDENCE).
Views are reviewer renders in renders/ and sheets in comparisons/ of this folder.
"""


def D(points, reason, evidence, view):
    return {'points': points, 'reason': reason, 'evidence': evidence, 'view': view}


CRITERIA = {
    'windows_and_openings': {
        'max': 3.0,
        'supported_by': 'East (public) faces: CDG (camera rms 1.5 px), MARR-02, MARR-01, SHIEL, SHIEL-2, DD33. '
                        'West, north and courtyard faces: 2019 BOT plan sheets L02/L03 only. Roof openings: ESRI + photos.',
        'deductions': [
            D(0.6, 'S_body east face (main photographed face), floors 2-3: 8 window groups per floor (D bay 10.59; '
                   'pairs 14.0, 17.2, 20.4, 23.6, 28.8, 32.4; F bay 36.0) where the reference has 6 (D bay ~11.6; '
                   'pairs ~16.5, ~22.7, ~28.7, ~34.8; F bay ~39.4). Two extra pairs per floor; between the D-bay gable '
                   'and the porte-cochere gable the photo shows one pair, the render two; 32.4 should be ~34.8.',
              'CDG, MARR-02, DD33 (y 20-30 span), PLAN-L02/L03; window_counts.md',
              'comparisons/z_marr02_east.jpg, comparisons/cmp_m_cdg.jpg, comparisons/z_cdg_right.jpg, '
              'comparisons/z_dd33_right.jpg'),
            D(0.3, 'Middle block east face, floors 1-3: 5 pairs (50.0, 55.2, 60.4, 65.6, 70.8) + NE-bay pair per floor; '
                   'reference 4 pairs (~50.9, 57.0, 63.0, 69.1) + NE-bay pair ~74.5. One extra pair per floor (3 total) '
                   'and a 5.2 m rhythm instead of ~6.1 m.',
              'MARR-01, PLAN-L02/L03', 'comparisons/z_marr01_tower.jpg, comparisons/cmp_m_marr01.jpg, renders/c_mid_east.jpg'),
            D(0.05, 'F-bay pair at 36.0 vs ~39.4-40.5: window placement on the main face (the bay massing is '
                    'deducted separately under proportions).', 'CDG, MARR-02, PLAN-L03',
              'comparisons/cmp_m_cdg.jpg, renders/m_marr02.jpg'),
            D(0.2, 'Dormer positions: counts are right but 5 of 9 dormers are 4-7 m off: S_body east 17.3/26.3 vs '
                   '~19.5-20.5/~31-33.5; S_body west 14.0/26.0 vs ~21/~34; middle east 51.0/61.5 vs ~55/~67.5.',
              'MARR-02, DD33 (no dormer in y 20-28; dormer edge at ~29), MARR-01, ESRI (lean checked against LIDAR tower)',
              'comparisons/cmp_roof_ortho_south.jpg, comparisons/cmp_roof_ortho_mid.jpg, comparisons/z_dd33_right.jpg, '
              'comparisons/z_marr01_tower.jpg'),
            D(0.25, 'Plan-only faces: rhythm and window types differ from the plans. S_body west has 6 even pairs '
                    '(11.5-37.5) vs plan single ~11.0 + pairs 16.5/22.6/28.8/34.9 + stepped-bay pair 39.5; middle '
                    'west has a pair at 47.0 vs plan single 46.4; north-block west and courtyard faces use even singles '
                    'where plans (and MARR-01 at distance) show grouped pairs.',
              'PLAN-L02/L03 (tools/plan_wall.py strips), MARR-01 far right',
              'renders/c_west_s.jpg, renders/c_west_n.jpg, renders/west.jpg, renders/c_court_e.jpg, comparisons/z_marr01_tower.jpg'),
            D(0.1, 'Glazing close-ups show black square artefacts at every frame corner and mullion/transom junction and '
                   'black slivers at door bases; the glass is a flat opaque dark panel.',
              'close-up renders (no reference shows such voids)', 'renders/g_mid.jpg, renders/g_vest.jpg'),
            D(0.15, 'Coverage reduction: about 70 % of facade area (all west faces, north face, north courtyard faces, '
                    '1955 north block) has no photograph; counts there are plan estimates and cannot earn full points.',
              'viewpoint_coverage.json', 'renders/west.jpg, renders/north.jpg, renders/eye_west.jpg, renders/eye_north.jpg'),
        ],
        'to_max': 'Fix the S_body east and middle-block east counts/rhythm, move the D/F-bay pairs and five dormers, follow '
                  'the plan rhythm (singles, grouped pairs, step-outs) on the west/courtyard faces, remove frame-corner '
                  'artefacts; full points also need photos of the west/north/courtyard faces.',
    },
    'signature_architecture': {
        'max': 2.5,
        'supported_by': 'MARR-01 (tower, oriel, middle block), MARR-02/CDG (gables, C link, dormers), SHIEL/SHIEL-2/DD33 '
                        '(porte-cochere, E_part gable, skylight).',
        'deductions': [
            D(0.35, 'Tower parapet: the model has a full regular crenellation (merlon 0.9 m, crenel 0.6 m) and no carved '
                    'panels; the photo shows a flat stone-coped parapet with small raised corner blocks and carved '
                    'light-stone (shield) panels on the S and E faces. The tower is the landmark of the composition.',
              'MARR-01', 'comparisons/z_marr01_tower.jpg, renders/c_tower_se.jpg, renders/m_marr01.jpg'),
            D(0.2, 'Dormer form: narrow (~1.7 m) steep doghouse dormers; the reference dormers are broad (~2.7 m) '
                   'gables with louvres and stone/timber trim.', 'MARR-02, DD33, MARR-01',
              'comparisons/z_dd33_right.jpg, comparisons/z_marr02_east.jpg, comparisons/z_marr01_tower.jpg'),
            D(0.1, 'Block A NE corner carries large alternating quoins that the building does not have (plain brick '
                   'corners with stone caps/bands); the quoins in the photos belong to the PMU bay outside the asset.',
              'MARR-02 left crop, CDG, DD33', 'comparisons/z_marr02_left.jpg, comparisons/z_dd33_left.jpg'),
            D(0.05, 'Lower stepped section north of the tower lacks its small crenellation (plain sloped coping).',
              'MARR-01', 'comparisons/z_marr01_tower.jpg'),
            D(0.05, 'E_part ridge skylight is a dark flat panel at x 27.3-28.6; reference is a 6-pane light-glazed '
                    'skylight with dark frames near the ridge (LiDAR ridge x 26.7, no returns at y 19-23).',
              'DD33, LIDAR', 'comparisons/z_dd33_right.jpg'),
            D(0.05, '"UNION CLUB HOTEL" letters thinner and smaller than the bold beam lettering; flags/floodlights absent.',
              'SHIEL, SHIEL-2', 'comparisons/cmp_m_shiel.jpg, comparisons/cmp_m_shiel2.jpg'),
            D(0.1, 'Coverage reduction: west/north/courtyard details (canted bay, entrances, chimneys, trim) unverified.',
              'viewpoint_coverage.json', 'renders/c_west_s.jpg, renders/c_north_nw.jpg'),
        ],
        'to_max': 'Rebuild the tower parapet (flat coping, corner blocks, carved panels), broad louvred gable dormers, '
                  'remove the Block A quoins, add the stepped-section crenellation, skylight glazing and bolder lettering.',
    },
    'proportions_massing_roof': {
        'max': 2.0,
        'supported_by': 'GIS ring (footprint digest identical to the verified r01 manifest), LIDAR heights for every wing, '
                        'ESRI roof plan, CDG/MARR-02 for the F bay.',
        'deductions': [
            D(0.15, 'F bay (stone-coped front-gable bay on S_body east) at y 34.1-37.9 (3.8 m wide); the reference '
                    'gable apex is at ~39.4-40.5 and the plan bay spans ~36.7-41.6 (~4.9 m): 3.4-4.5 m too far south, '
                    '~1 m too narrow.', 'CDG (apex u ~819.5 vs model 756), MARR-02, PLAN-L02/L03',
              'comparisons/cmp_m_cdg.jpg, comparisons/z_cdg_right.jpg'),
            D(0.1, 'West-face setbacks missing: S_body west stepped bay (+0.4 m, y 36.8-42.1) and the middle-block west '
                   'step-out at ~74.5 are modelled as straight walls.', 'PLAN-L02/L03', 'renders/c_west_s.jpg, renders/c_west_n.jpg'),
            D(0.1, 'North block NE: MARR-01 shows slate mansard with a stone-coped gable end at the NE corner where '
                   'the model has a flat parapet box (N_proj, roof 17.4 + 0.52 parapet) rising above the eave; LiDAR '
                   '18.0 over the 2.4 m projection fits a narrow gable as well. The louvred cross gable in the photo '
                   'could not be matched to the model NCrossBay at x 23.9 (verify).',
              'MARR-01 (distant), LIDAR, ESRI', 'comparisons/z_marr01_tower.jpg, comparisons/cmp_roof_ortho_north.jpg'),
            D(0.1, 'Coverage reduction: west/north/courtyard massing details only from plans and aerial lean.',
              'viewpoint_coverage.json', 'renders/northwest.jpg, renders/west.jpg'),
        ],
        'to_max': 'Move/widen the F bay, add the west-face step-outs, verify and model the north-block cross gable and '
                  'NE gable end. Heights already agree with LiDAR (eaves, flat tops, tower 15.0-15.2, penthouse 20.3-21.5).',
    },
    'materials_and_colour': {
        'max': 1.5,
        'supported_by': 'All photos (brick, limestone dressings, variegated slate, stone copings).',
        'deductions': [
            D(0.1, 'Brick reads pinkish and uniform; the photos show a deeper red-orange brick with dark variegated '
                   'headers.', 'MARR-01, DD33, SHIEL', 'comparisons/z_marr01_tower.jpg, comparisons/z_dd33_left.jpg'),
            D(0.1, 'Glass is an opaque flat dark material (UCH_Glass, transmission 0) with no reflection or depth; '
                   'windows read as dark panels in every view.', 'MARR-01, MARR-02 (reflective/lit glazing)',
              'renders/g_mid.jpg, comparisons/z_marr01_tower.jpg'),
            D(0.05, 'Coverage reduction: materials of the west/north faces unverified.', 'viewpoint_coverage.json',
              'renders/eye_west.jpg'),
        ],
        'to_max': 'Warmer, more varied brick; glass with reflectance/depth; verify unseen faces.',
    },
    'consistency_across_views': {
        'max': 1.0,
        'supported_by': 'Reviewer matched views, obliques, close-ups.',
        'deductions': [
            D(0.1, 'Black square voids on the tower merlons, visible in every view of the tower.', 'MARR-01 (none)',
              'renders/c_tower_se.jpg, renders/m_marr01.jpg, renders/m_cdg.jpg, renders/c_mid_east.jpg'),
            D(0.1, 'Black slivers and gaps at wall bases, gable kneelers, eave corners and a black band under the '
                   'porte-cochere soffit.', 'SHIEL, MARR-02 (none)',
              'renders/g_vest.jpg, renders/c_porte_se.jpg, comparisons/z_marr02_east.jpg, comparisons/z_dd33_right.jpg'),
        ],
        'to_max': 'Close the gaps/overlaps that render black (merlons, kneelers, bases, soffit).',
    },
}
