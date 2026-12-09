"""Evaluator for the stewart_center r03 primary review. Writes result.json and window_counts.json."""
import hashlib, json, os, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET = os.path.join(ROOT, 'modular', 'buildings', 'stewart_center.blend')
EXPECTED = 'f89b20617d0f1aecd725604dd4a010a41db9e923f42096043e20f63e35babe0c'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center\review_r03'
THRESH = 9.5
APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to grade models ... "
            "Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can make, including the interior.' "
            "Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that "
            "plateaus below 9.5 is finished as 'best achievable' (not accepted) per the same instruction.")
sha = hashlib.sha256(open(ASSET, 'rb').read()).hexdigest()
valid = sha == EXPECTED

def D(points, reason, evidence, view):
    return {'points': points, 'reason': reason, 'evidence': evidence, 'view': view}

EXT = {
 'windows_and_openings': (3.0, [
   D(0.15, 'West Foyer: upper glazing is 4 columns x 2 rows where ea_1324 shows 4 x 3 above the grille band; the door leaves render as dark near-opaque panels where the photo shows glazed doors with visible mullions',
     'comparisons/ea_1324_vs_match_ea_1324.jpg', 'match_ea_1324, ext_west_foyer'),
   D(0.15, 'Loeb west entrance: 3 large dark panes over red-brown panels with recessed door bays at each end, where ea_1336 shows a flush, white-framed multi-light (about 7 light) screen in its limestone frame (recess is a documented deviation, still visible)',
     'comparisons/ea_1336_vs_rv_west_eye_loeb.jpg', 'rv_west_eye_loeb, sp west'),
 ]),
 'signature_features': (2.5, [
   D(0.10, 'West-wing limestone relief is a squarish geometric plaque at mid height; ea_1327 shows a tall figurative relief high on the wall',
     'comparisons/ea_1327_vs_eye_west.jpg', 'sp eye_west, rv_sw_low'),
   D(0.10, 'Loeb house rear (west) wall built straight where the plans show a curve (documented deviation; changes the NW massing seen in sp northwest)',
     'pmu_plan_first; HANDOFF deviations', 'sp northwest, rv_nw_high'),
   D(0.05, '1913 east end gable is a plain classical pediment; ea_lib_1904 shows a richer limestone-trimmed gable (survival of the ornament after 1958 is uncertain)',
     'comparisons/ea_lib_1904_vs_ext_east_gable.jpg', 'ext_east_gable'),
 ]),
 'proportions_and_roof': (2.0, [
   D(0.10, 'Fly-tower roof skylight and the NE court flat deck are not confirmed by any photograph (orthophoto resolution only); fly-tower south wall at Y 7.5 vs 7.2; otherwise massing, hips, 11 dormers and the Z 24.0 vent agree with LiDAR and the aerial',
     'sp roof; comparisons/ea_2770_aerial_2005_vs_match_ea_2770_aerial_2005.jpg', 'sp roof, rv_nw_high'),
 ]),
 'materials_and_colour': (1.5, [
   D(0.30, 'Brick reads salmon-pink in every neutral-light view (sp and reviewer views); the drone and modern photos show a deep red-brown brick with dark headers. Both main and pavilion walls are affected, so the whole building reads lighter and pinker than the real one',
     'comparisons/pmu_stewart_1_se_drone_vs_match_pmu_stewart_1_se_drone.jpg, comparisons/pced_stew_clean_vs_match_pced_stew_clean.jpg', 'all exterior views'),
   D(0.10, 'Roof tile reads orange-salmon where the drone photos show a saturated terracotta red',
     'comparisons/pmu_stewart_1_se_drone_vs_match_pmu_stewart_1_se_drone.jpg', 'sp southeast, rv_south_eye'),
 ]),
 'consistency_and_cleanliness': (1.0, [
   D(0.05, 'The main-range spandrel stripe pattern reads busy and orange at distance against the photos\' dark ribbed panels; no coplanar seams, black bands or floating parts were found',
     'renders/south.jpg', 'sp south, rv_south_eye'),
 ]),
}
INT = {
 'levels_and_vertical_structure': (3.0, [
   D(0.20, 'The Loeb lobby well stops at 0.0 and the stair rooms are built only to +5.2 (documented); otherwise 1F/2F/3F slabs, the attic room 462, the Loeb rake, balcony and 2H10 slab all line up with the windows in the sections',
     'views/sec_loeb_y22, views/rv_sec_y-30, views/sec_south_y-40', 'sections'),
 ]),
 'layout_against_plans': (3.0, [
   D(0.20, 'Welcome Center is one open room; pmu_plan_first shows offices 102A-E and a conference room along its south side',
     'comparisons/pmu_plan_first_vs_plan_f1.jpg', 'plan_f1, int_welcome'),
   D(0.15, 'HSSE study rooms and carrels are orthogonal boxes; the plan shows the polygonal (canted) study rooms around the rotunda',
     'comparisons/pmu_plan_first_vs_plan_f1.jpg', 'plan_f1, int_hsse'),
   D(0.10, 'Admissions visit rooms and offices along the south wall are simplified to an open floor with cubicles',
     'comparisons/pmu_plan_first_vs_plan_f1.jpg', 'plan_f1, int_admissions'),
 ]),
 'signature_spaces': (2.0, [
   D(0.25, 'Loeb house: side walls lack the vertical acoustic battens and framed panels, the ceiling coves lack their lighting lines, the balcony face is plain, and the seats are bright red where the photos show maroon',
     'comparisons/conv_loeb_house_vs_int_loeb_stage.jpg, comparisons/pced_loeb_IMG_9719_vs_int_loeb_house.jpg', 'int_loeb_stage, int_loeb_house'),
   D(0.20, 'West Foyer mural is a pale abstract marbled texture; ea_1350 shows a dark, dense figurative mural over the full band',
     'comparisons/ea_1350_vs_int_foyer.jpg', 'int_foyer'),
   D(0.15, 'Welcome Center and Admissions lose their identity: no yellow/black chevron carpet, video wall or Boilermaker Station desk; no wood and orange furniture or clad columns in Admissions',
     'comparisons/pt_welcome_5114_vs_int_welcome.jpg, comparisons/wa_admissions_lounge_vs_int_admissions.jpg', 'int_welcome, int_admissions'),
   D(0.10, 'Theatre pre-event lobby is a bare grey room; wa_theater_preevent shows wood panelling, a chevron floor, graphics and a bench',
     'audit/stewart_center/second_pass/r03/comparisons/wa_theater_preevent_vs_int_preevent.jpg', 'int_preevent (modeler render, same SHA)'),
 ]),
 'materials_lighting_glazing': (2.0, [
   D(0.40, 'The exterior brick shows as the interior finish of the outer walls in classrooms, lounges, Welcome, Admissions, Trustees 326, the Loeb lobby and the south lobby; the reference photos show painted or panelled walls (e.g. Trustees: light walls; Admissions: white walls and clad columns)',
     'comparisons/bot_stew326_trustees_2024_vs_int_trustees.jpg, renders/int_classroom.jpg, renders/int_south_lobby.jpg', 'int_classroom, int_lounge, int_welcome, int_trustees, int_loeb_lobby, int_south_lobby'),
   D(0.10, 'West Foyer is blown out to near-white, flattening the coffered ceiling and terrazzo',
     'comparisons/ea_1350_vs_int_foyer.jpg', 'int_foyer'),
 ]),
}

def score(table):
    crit, total = {}, 0.0
    for k, (mx, ds) in table.items():
        aw = round(mx - sum(d['points'] for d in ds), 4)
        crit[k] = {'max': mx, 'awarded': aw, 'deductions': ds}
        total += aw
    return crit, round(total, 4)

ext_crit, ext_score = score(EXT)
int_crit, int_score = score(INT)
fo = json.load(open(os.path.join(CACHE, 'fresh_open_check.json')))
lb = {'x': (-74.335, 74.65), 'y': (-60.375, 60.375)}
wb = fo['world_bounds']
in_bounds = lb['x'][0] <= wb[0][0] and wb[0][1] <= lb['x'][1] and lb['y'][0] <= wb[1][0] and wb[1][1] <= lb['y'][1]
GATES = {
 'identity': {'pass': valid and fo['asset_sha256'] == EXPECTED, 'note': 'asset SHA %s; cache copy and fresh-open SHA match' % sha[:12]},
 'reference_coverage': {'pass': True, 'note': 'all 8 compass faces plus roof covered by references and reviewer renders (viewpoint_coverage.json); north service side judged on plans, orthophotos and LiDAR'},
 'no_unresolved_material_discrepancy': {'pass': True, 'note': 'r01 discrepancies (invented porch, invented north openings, pavilion subdivision, setback windows, 1H15 doors, 1913 gable) are all resolved; remaining items are finish and fidelity deductions, not contradictions of the evidence'},
 'reopen': {'pass': fo['scene_present'] and fo['collection_present'] and fo['root_present'] and fo['root_is_identity'], 'note': 'fresh open in Blender %s: scene, collection and identity root present, %d objects' % (fo['blender'], fo['object_count'])},
 'collection': {'pass': fo['collection_present'] and not fo['objects_without_material'], 'note': 'all 1181 objects under the identity root EMPTY, none without material'},
 'portability': {'pass': not fo['linked_libraries'] and not fo['external_images'], 'note': 'no linked libraries, no external images'},
 'no_footprint_regression': {'pass': in_bounds and wb[2][0] >= -0.001, 'note': 'bounds X %.2f..%.2f Y %.3f..%.2f Z 0..%.1f inside registry local_bounds; Z 24.0 above registry 22.5 is the LiDAR-backed fly-tower vent' % (wb[0][0], wb[0][1], wb[1][0], wb[1][1], wb[2][1])},
}
gates_failed = [k for k, g in GATES.items() if not g['pass']]
accepted = valid and ext_score >= THRESH and not gates_failed
int_accepted = valid and int_score >= THRESH

F = lambda f, p, c, pr: {'facade_or_feature': f, 'problem': p, 'required_correction': c, 'priority': pr}
FINDINGS = [
 F('Exterior brick (all faces)', 'Brick reads salmon-pink in neutral light; photos show deep red-brown with dark headers', 'Darken and desaturate the brick base colour toward the drone photo (about sRGB 120/55/45 average including mortar), add darker header/clinker variation, and re-check it against pmu_stewart_1_se_drone in the sp lighting', 'high'),
 F('Interior outer-wall linings', 'Exterior brick shows as the inside face of outer walls in classrooms, lounges, Welcome, Admissions, Trustees, Loeb lobby and south lobby', 'Add a plaster or painted lining (or panelling where photographed) on the inner face of every outer wall, keeping window reveals; keep brick visible only where a photo shows it', 'high'),
 F('Loeb Playhouse house', 'No vertical acoustic battens or framed wall panels, no cove lighting lines, plain balcony face, seats bright red', 'Model the vertical battens and framed panels on both side walls, add emissive cove strips at each ceiling step and on the balcony fascia, and change seat fabric to maroon (conv_loeb_house)', 'high'),
 F('West Foyer mural', 'Pale abstract marbled texture where ea_1350 shows a dark, dense figurative mural', 'Replace the mural material with a darker, high-contrast figurative pattern (procedural or the documented image) across the full band, and lower the foyer exposure so the coffers and terrazzo read', 'medium'),
 F('Welcome Center 1F', 'Single open room; plan shows offices 102A-E and a conference room; no chevron carpet, video wall or Boilermaker Station desk', 'Partition offices 102A-E and the conference room per pmu_plan_first, add the yellow/black chevron carpet, the video wall and the curved wood Boilermaker Station desk (pt_welcome_5114)', 'medium'),
 F('Loeb west entrance', '3 large dark panes over red-brown panels with recessed door bays; ea_1336 shows a flush white-framed multi-light screen', 'Bring the door bays flush and subdivide the screen into about 7 white-framed lights with doors in the same plane, no solid lower panels', 'medium'),
 F('West Foyer bays', 'Upper glazing 4x2 not 4x3; door leaves read as dark solid panels', 'Add a third transom row to each upper grid and give the doors clear glass with light frames and sidelights (ea_1324)', 'medium'),
 F('Admissions and theatre pre-event lobby', 'Generic grey rooms; photos show clad columns, wood, orange furniture, chevron floor and wood panelling', 'Add the column cladding, wood accents and coloured furniture in Admissions, and wood panelling, chevron floor and bench in the pre-event lobby (wa_admissions_lounge, wa_theater_preevent)', 'medium'),
 F('HSSE library plan', 'Study rooms orthogonal; plan shows canted polygonal rooms around the rotunda', 'Re-cut the study rooms and carrel blocks to the canted outlines in pmu_plan_first', 'low'),
 F('West-wing relief', 'Squarish geometric plaque at mid height; ea_1327 shows a tall figurative relief high on the wall', 'Make the relief a tall portrait panel (about 1:1.6) set high on the wall, with sculpted relief depth', 'low'),
 F('Roof tile', 'Reads orange-salmon instead of terracotta red', 'Shift the tile base colour toward a saturated terracotta red and add per-tile variation', 'low'),
 F('Vertical circulation', 'Loeb lobby well stops at 0.0 and stair rooms are only built to +5.2 (documented)', 'Carry the stair rooms and the lobby well through to the floors they serve', 'low'),
]

# window_counts.json from the markdown table
rows = []
for line in open(os.path.join(HERE, 'window_counts.md'), encoding='utf-8'):
    if line.startswith('| ') and not line.startswith('| Facade') and not line.startswith('| ---'):
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        rows.append(dict(zip(['facade', 'section', 'floor', 'reference', 'model', 'match', 'sources', 'render'], c)))
json.dump({'building_id': 'stewart_center', 'revision': 'r03', 'rows': rows,
           'matched': sum(r['match'].startswith('yes') and '/' not in r['match'] for r in rows), 'total': len(rows)},
          open(os.path.join(HERE, 'window_counts.json'), 'w'), indent=1)

reviewed_ext = ['sp/' + v for v in ['south', 'north', 'east', 'west', 'southeast', 'southwest', 'northeast', 'northwest', 'roof', 'eye_south', 'eye_north', 'eye_east', 'eye_west']] + \
    ['views/' + v for v in ['rv_south_eye', 'rv_north_eye', 'rv_east_eye', 'rv_west_eye_loeb', 'rv_nw_high', 'rv_se_mid', 'rv_ne_low', 'rv_sw_low', 'ext_west_foyer', 'ext_sw_pav', 'ext_se_pav', 'ext_ne_north', 'ext_east_gable', 'ext_west_setback',
     'glass_south', 'glass_west', 'glass_loeb_west', 'glass_welcome', 'match_pmu_stewart_1_se_drone', 'match_pced_stew_clean', 'match_wm_hawkins_se_oblique', 'match_pulibraries_150_south_1982', 'match_ea_1324', 'match_ea_1332', 'match_ea_1348', 'match_ea_1321', 'match_ea_1326', 'match_ea_1330', 'match_ea_2770_aerial_2005']]
reviewed_int = ['views/' + v for v in ['int_loeb_house', 'int_loeb_stage', 'int_loeb_lobby', 'int_foyer', 'int_foyer_north', 'int_fowler', 'int_theatre', 'int_hsse', 'int_ringel', 'int_corridor', 'int_admissions', 'int_welcome', 'int_trustees', 'int_classroom', 'int_attic', 'int_south_lobby', 'int_lounge',
     'plan_f1', 'plan_f2', 'plan_f3', 'sec_loeb_y22', 'sec_south_y-40', 'sec_hsse_x-27', 'sec_theatre_x20', 'rv_sec_x-60', 'rv_sec_x40', 'rv_sec_y-30']]
comps = sorted(os.listdir(os.path.join(HERE, 'comparisons')))
result = {
 'building_id': 'stewart_center', 'revision': 'r03', 'asset_path': 'modular/buildings/stewart_center.blend', 'asset_sha256': sha,
 'reviewer': 'independent second-pass visual reviewer (primary, session round 1 of 3)',
 'reviewed_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'review_type': 'primary',
 'score': ext_score, 'max_score': 10, 'criteria': ext_crit,
 'evidence': {'comparison_sheets': ['comparisons/' + c for c in comps], 'key_renders': ['renders/' + r for r in sorted(os.listdir(os.path.join(HERE, 'renders')))],
              'window_counts': 'window_counts.md', 'viewpoint_coverage': 'viewpoint_coverage.json',
              'reviewer_render_dir': CACHE, 'fresh_open_check': os.path.join(CACHE, 'fresh_open_check.json'), 'probe': os.path.join(CACHE, 'probe_r03.json'),
              'prior_review': 'audit/stewart_center/second_pass/review_r01/result.json (r01: ext 6.60, int 7.30)'},
 'reviewed_views': reviewed_ext,
 'findings': FINDINGS,
 'uncertainties': [
   'No street-level photograph of the north service side; north openings judged on plans, orthophotos and LiDAR.',
   'Brick and tile colour judged in the neutral sp lighting; photos vary with sun and season, but every modern photo is darker and redder than the model.',
   'Whether the 1913 gable ornament in ea_lib_1904 survived the 1958 work is not documented; deduction kept small.',
   'Fly-tower skylight and NE court deck are consistent with orthophotos but no oblique photo confirms them.',
   'The NE entrance recess upper windows render with dark sashes; no photo is sharp enough to confirm the frame colour.',
   'Pre-event lobby judged on the modeler render int_preevent (same SHA); the reviewer camera set did not include it.'],
 'gates': GATES, 'acceptance_threshold': THRESH, 'threshold_approval': APPROVAL, 'accepted': accepted,
 'interior': {'score': int_score, 'max_score': 10, 'criteria': int_crit,
              'findings': [f for f in FINDINGS if f['facade_or_feature'] in ('Interior outer-wall linings', 'Loeb Playhouse house', 'West Foyer mural', 'Welcome Center 1F', 'Admissions and theatre pre-event lobby', 'HSSE library plan', 'Vertical circulation')],
              'evidence': [c for c in comps if 'int_' in c or 'plan_' in c], 'reviewed_views': reviewed_int, 'accepted': int_accepted,
              'scope_exclusions': ['Ground level (-3.0) and Basement (-7.0) not modelled (interior_layout.md section 4; sp_render ground constraint)',
                                   'Back-of-house rooms without any photograph are judged on plans only']},
 'overall_accepted': accepted and int_accepted, 'valid': valid, 'gates_failed': gates_failed,
}
json.dump(result, open(os.path.join(HERE, 'result.json'), 'w'), indent=1)
print('valid', valid, 'ext', ext_score, 'int', int_score, 'accepted', accepted, 'int_accepted', int_accepted, 'gates_failed', gates_failed)
