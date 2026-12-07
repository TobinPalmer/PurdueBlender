"""Independent second-pass visual review r01 of Mechanical Engineering (asset revision r1).

    python evaluate.py            # writes result.json next to this file

Each criterion starts from its rubric maximum (modular/AGENTS.md) and subtracts independently assessed deductions.
Every deduction cites the source evidence (research/second_pass/buildings/mechanical_engineering/sources/... or a
reviewer crop of it, src_crop_*.jpg) and the reviewer render in this folder (rv_*.png / strip_*.jpg). Automated
checks (inspect_asset.json, zfight_exact.json, probe_checks.json, rv_stats.json) support but do not replace the
visual comparison. The score is the unrounded sum of awarded points; nothing is rounded up.
"""
import json, os, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET = 'modular/buildings/mechanical_engineering.blend'
EXPECTED = '78ad49c8ba0d34ae346430ee037d0807dd3316706f4c64466d1d63f4a55185f7'
SRC = 'research/second_pass/buildings/mechanical_engineering/sources/'
RV = 'audit/mechanical_engineering/second_pass/review_r01/'

sha = hashlib.sha256(open(os.path.join(ROOT, ASSET), 'rb').read()).hexdigest()
assert sha == EXPECTED, f'asset hash changed: {sha}'


def D(points, what, source, view, correction):
    return dict(points=points, finding=what, source=source, model_view=view, required_correction=correction)


criteria = {
    'windows_openings': dict(max=3.0, credits=[
        '1932 NW (mall) face: basement + two tall floors + short top floor, stone water table between basement and '
        'floor 1; 3 wide bays NE of the portal pavilion and ~14 bays SW of it, consistent with the 2015 NE-corner '
        'photo and the M13 aerial (src_crop_2015_ne_corner.jpg, src_crop_m13_1932_bays.jpg vs rv_ortho_nw_1932.png, '
        'rv_close_ne_corner_2015.png).',
        'Gatewood mall face: 4 pilaster bays with narrow tall ground windows, tall 3-light floor-2 windows and short '
        'floor-3 windows (M02/M12 vs rv_ortho_nw_gatewood.png, strip_gatewood_portal_bay.jpg).',
        'Triple short windows above the historic portal crest (2015 photo, M13 vs rv_close_old_portal_m01.png).'],
        deductions=[
        D(0.45, 'Gatewood portal bay has no visible windows above the arch. The photographs show two large floor-2 '
          'windows on a continuous stone sill and two floor-3 windows in this bay. The builder places a floor-3 window, '
          'then covers it with a full-width brick box (gw_portal "wall above the arch", z 7.41-16.0); only its stone '
          'sill floats on the blank wall. Ray probes at floor 2/3 hit brick.',
          SRC + 'commons_2024.jpg (M02), src_crop_m02_portalbay.jpg, ' + SRC + 'purdue_tour_exterior.jpg (M12)',
          RV + 'rv_ortho_nw_gatewood.png, rv_close_gw_portal.png, strip_gatewood_portal_bay.jpg, probe_checks.json',
          'Model the portal bay as a recessed panel with 2 floor-2 + 2 floor-3 windows (one over the arch, one over '
          'the side glazed entry), continuous stone sill; delete the overlapping wall box.'),
        D(0.25, 'Gatewood window columns are mis-placed around the portal: an extra floor-2/3 window column '
          '("bay_upper", u -20.71..-18.27) sits where the photos show a solid wide brick pier, and the SW corner stub '
          '(u -28.61..-26.09) has floor-2/3 windows where the photos show blank brick with the 2011 plaque.',
          'src_crop_m02_portalbay.jpg, src_crop_m12_portalbay.jpg',
          RV + 'rv_ortho_nw_gatewood.png, rv_close_gw_m02.png',
          'Solid pier between the 4th bay and the portal bay; blank brick on the projecting SW mass at this run.'),
        D(0.2, 'Historic portal pavilion: the narrow window columns that flank the portal on floors 1 and 2 (both '
          'sides) are built but hidden behind the 0.18 m pavilion brick skin; only basement slivers show.',
          'src_crop_2015_ne_corner.jpg, ' + SRC + 'purdue_2025_current.jpg (M01), src_crop_m13_1932_bays.jpg',
          RV + 'rv_close_old_portal.png, rv_ortho_nw_1932.png, probe_checks.json (1932_pavilion_narrow_* hit brick)',
          'Cut the narrow windows through the pavilion skin (or stop the skin at their jambs).'),
        D(0.15, '1932 SW end: the 2.3 m strip visible between the 1932 NW corner and Gatewood is blank brick; '
          'M02/M12 show a window column with patterned panel and stone bands on this end.',
          SRC + 'commons_2024.jpg, ' + SRC + 'purdue_tour_exterior.jpg',
          RV + 'rv_close_gw_m02.png, rv_obl_west_aerial.png, probe_checks.json (1932_SW_end_v1.2_*)',
          'Add the observed window column/panel on the exposed SW-end strip (v 0..2.3).'),
        D(0.15, '1942/48 east entrance door is completely covered by a solid 2.7 x 3.2 m stone slab (stone box drawn '
          'over the opening); the photo shows an open stone frame around a recessed double door with steps.',
          'src_crop_2015_north_east_entries.jpg (2015 study, East Elevation)',
          RV + 'rv_close_1942_entry.png, rv_ortho_ne_end.png, strip_east_entry_2015.jpg, probe_checks.json',
          'Replace the slab with a frame (jambs + head) so the door glazing is visible.'),
        D(0.1, 'Gatewood ground floor: stone blocks are centred over each narrow window; in M02/M12 the stone blocks '
          'cap the piers between windows and the windows rise to the band. The glazed side entry to the right of the '
          'arch inside the recess is missing.',
          'src_crop_m02_portalbay.jpg, src_crop_m12_portalbay.jpg',
          RV + 'strip_gatewood_portal_bay.jpg, rv_close_gw_portal.png',
          'Move the stone blocks onto the piers; add the recessed side glazing/doors right of the arch.'),
        D(0.1, 'Sash divisions/basement are generic: 1932 windows 2x3 lights vs ~2x4 in M01/2015; basement openings '
          'uniform small windows vs large openings and glass block near the NE corner; 1942 windows shown wide '
          '1-mullion vs taller multi-pane units in the east-entry photo.',
          'src_crop_2015_ne_corner.jpg, ' + SRC + 'purdue_2025_current.jpg, src_crop_2015_north_east_entries.jpg',
          RV + 'rv_close_1932_ne_bays.png, rv_close_1942_entry.png',
          'Refine light divisions and the observed basement openings.'),
        D(0.35, 'Unverified elevations carried as estimates (no current/near photos): Gatewood west, south and '
          'courtyard faces, 1929 SE/SW faces, 1942 SE/SW faces, 1932 SE court face; the 1942 NE face only from 2015. '
          'Roughly half of the exterior wall area has no opening evidence, including the GIS-stepped "sawtooth" south '
          'face of the east service block that receives one window bay per 1-3 m step.',
          'coverage_matrix.md (modeler) confirmed by review of the sources folder',
          RV + 'rv_obl_sw_ground.png, rv_obl_s_ground.png, rv_ortho_se_rear.png',
          'Obtain street-level views of these faces; until then they remain unverified.'),
    ]),
    'signature_architecture': dict(max=2.5, credits=[
        'Historic portal in the correct pavilion (4th/5th bay from the NE corner), broad stone arch with keystone, '
        'gridded half-round fanlight, two-line name panel, transom over paired doors, crest above, triple top windows '
        '(M01/M11/2015 vs rv_close_old_portal.png, rv_close_old_portal_m01.png).',
        'Gatewood portal: square stone piers with banded joints, spring-level lintel, semicircular voussoir ring, '
        'projecting keystone and brick-filled head over a recessed entry (M02/M12 vs rv_close_gw_portal.png).'],
        deductions=[
        D(0.4, 'Historic portal carving is reduced to plain blocks/rings: no carved floral/scroll spring blocks, no '
          'decorated segments, no layered jamb mouldings; crest is a plain square box vs the elongated carved '
          'octagonal relief.',
          SRC + 'purdue_2025_current.jpg (M01), ' + SRC + 'pepper_completed_exterior.jpg (M11)',
          RV + 'rv_close_old_portal.png, strip_old_portal_m01.jpg',
          'Add relief geometry for spring blocks, carved arch bands and the crest outline.'),
        D(0.15, 'Name lettering floats 0.11 m in front of the name panel (text at v 0.32, panel face at v 0.43) and '
          'casts a duplicate shadow, reading as doubled text; in M01 it is incised in the stone. The arch head soffit '
          'inside the recess shows flat red brick (rectangular wall void top at z 6.75) instead of a stone intrados.',
          SRC + 'purdue_2025_current.jpg',
          RV + 'rv_close_old_portal.png, rv_close_old_portal_m01.png, probe_checks.json (name_*_uvz)',
          'Place lettering flush/incised; add a curved stone intrados through the recess depth.'),
        D(0.35, 'Gatewood portal context wrong: blank wall and floating sill above the arch, missing side glazing, so '
          'the portal reads as a lone arch on a blank panel rather than the arch under two windows seen in M02/M12.',
          'src_crop_m02_portalbay.jpg, src_crop_m12_portalbay.jpg', RV + 'rv_close_gw_portal.png',
          'See the window findings for this bay.'),
        D(0.2, '1942 east entrance surround is a solid slab; the observed frame with the small arched lamp medallion '
          'and steps is missing; diamond/herringbone brick panels at the top of the 1942 wall are absent.',
          'src_crop_2015_north_east_entries.jpg', RV + 'rv_close_1942_entry.png',
          'Model the open stone frame and medallion; add the patterned top panels if supported.'),
        D(0.0, '1932 recessed bays with corbelled heads and herringbone spandrels are approximated by 0.10 m piers and '
          'a flat patterned-brick texture; counted under material/depth.', 'src_crop_2015_ne_corner.jpg',
          RV + 'rv_close_1932_ne_bays.png', 'See material/depth.'),
    ]),
    'proportions_roof_silhouette': dict(max=2.0, credits=[
        'Five wings modelled as separate volumes with LiDAR heights; reviewer re-ran model_dsm.py + lidar_compare.py '
        'on the saved asset: MAE 0.512 m, 91.7 % of cells within 1 m (rv_stats.json), reproducing the modeler value.',
        '1932 truncated hip with wide dark crown and terracotta vents, 1929 central gable between flat zones, flat '
        '1942/48 roofs with penthouse and hatches, Gatewood hipped rings with light wells, white flat connector roofs, '
        'metal box and brick rooftop enclosure all match M10/M13 (strip_top_m10.jpg, strip_aerial_m13.jpg).'],
        deductions=[
        D(0.15, 'Gatewood east service block south face follows every GIS digitising step (6 deep 1-3 m jogs) producing '
          'a sawtooth silhouette not visible as such in M10; no ground photo supports it.',
          SRC + 'aerial_world_imagery.png (M10)', RV + 'rv_obl_s_ground.png, rv_obl_south_aerial.png, strip_top_m10.jpg',
          'Verify with imagery; simplify to the observed wall line if the steps are digitising artefacts.'),
        D(0.1, 'Gatewood adjacent volumes have mismatched floor/band datums (west wing bands 4.6/10.15 vs courtyard '
          'block 4.6/9.35/17.4) producing jogs at the junctions; no evidence for the courtyard block\'s 4-row family.',
          'none (unseen faces)', RV + 'rv_obl_sw_ground.png', 'Verify storey count/datums of the courtyard block.'),
        D(0.1, 'Roof plan otherwise LiDAR-based; light-court infill (4.6 m) omitted and 2018 data predates the '
          '2023-25 rooftop changes, so current roof equipment is unverified.', 'lidar_profiles.md', RV + 'rv_roof_junction.png',
          'Record as uncertainty; no action required for ownership.'),
    ]),
    'material_color_depth': dict(max=1.5, credits=[
        'Separate darker red-brown 1930s brick and brighter Gatewood brick with light mortar, smooth vs weathered '
        'limestone, dark bronze frames, red clay tile, gray/white/dark membranes, copper downpipes '
        '(M01/M02/2015 vs rv_close_* renders).'],
        deductions=[
        D(0.15, '1932 eave/gutter and cornice are dark gray metal; M01, M02 and the 2015 photo show a pale '
          'green copper-patina gutter/cornice on the 1932 bar (Gatewood eave is dark bronze, correctly).',
          SRC + 'purdue_2025_current.jpg, ' + SRC + 'commons_2024.jpg, src_crop_2015_ne_corner.jpg',
          RV + 'rv_close_old_portal_m01.png, rv_close_ne_corner_2015.png', 'Use a copper-patina material on the 1932 eave.'),
        D(0.1, 'Herringbone/diamond spandrel panels read only as a slightly different running bond (no herringbone '
          'pattern or relief); 1932 bays lack the recessed panel/corbel-table depth seen at the NE corner.',
          'src_crop_2015_ne_corner.jpg', RV + 'rv_close_1932_ne_bays.png',
          'Herringbone texture or geometry; recess the bay panels and add corbelled heads.'),
        D(0.1, 'Coplanar z-fighting: every window sill top coincides with the wall-under-window top across the 0.2 m '
          'reveal, and coping tops coincide with wall tops (together ~330 m2 of coincident stone/brick faces, zfight_exact.json) (parapets: 1929 '
          '13.0, 1942 8.4, Gatewood 13.3/19.2), duplicated brick boxes above the Gatewood portal.',
          'n/a (geometry check)', RV + 'zfight_exact.json, inspect_asset.json',
          'Offset sills/coping by a few mm or trim the wall boxes.'),
        D(0.05, 'Stone band directly under the Gatewood mall eave (z 14.85-15.15) is not seen in M02/M12 (brick runs '
          'to the dark eave); Gatewood 17.4 m band is hidden by the 0.12 m piers and reads as dashes.',
          SRC + 'commons_2024.jpg', RV + 'rv_ortho_nw_gatewood.png, rv_ortho_se_rear.png',
          'Remove the unsupported band; keep bands proud of piers.'),
        D(0.1, 'Unverified faces carry estimated materials; colours are uncalibrated (modeler states this).',
          'coverage_matrix.md', RV + 'rv_obl_sw_ground.png', 'Record as uncertainty.'),
    ]),
    'whole_building_consistency': dict(max=1.0, credits=[
        'Consistent wing identities and roof zones across the aerial, oblique, elevation and top views '
        '(rv_obl_*_aerial.png, rv_top_ortho.png).'],
        deductions=[
        D(0.2, 'The Gatewood portal-bay blank wall/floating sill and the missing pavilion windows are visible in every '
          'mall-side view (elevation, M02 match, aerial).', 'M02, M12, 2015, M13',
          RV + 'rv_ortho_nw_mall_full.png, rv_obl_north_aerial.png, rv_close_gw_m02.png', 'See window findings.'),
        D(0.2, 'Rear/south/west views rely on unverified estimated families; only the mall side and roof are '
          'evidence-matched.', 'coverage_matrix.md', RV + 'rv_obl_sw_ground.png, rv_obl_s_ground.png, rv_ortho_se_rear.png',
          'Add current views of these faces.'),
    ]),
}

total = 0.0
for k, c in criteria.items():
    c['deduction_total'] = round(sum(d['points'] for d in c['deductions']), 4)
    c['awarded'] = round(c['max'] - c['deduction_total'], 4)
    total += c['awarded']

gates = {
    'correct_identity': dict(passed=True, note='585 Purdue Mall, five wings per Purdue M13 labels; separate American Railway asset untouched.'),
    'adequate_exterior_reference_coverage': dict(passed=False, note='No current photos of Gatewood W/S/court faces, 1929/1942 SE/SW ends, 1932 SE face; 1942 NE face only 2015.'),
    'no_unresolved_material_exterior_discrepancies': dict(passed=False, note='Gatewood portal bay windows missing/misplaced, pavilion windows hidden, 1942 door covered, 1932 SW end windows missing.'),
    'saved_file_reopen': dict(passed=True, note=f'Reviewer opened the saved file headless (hash {sha[:12]}...), 38 objects in collection, renders/inspection succeeded; file never saved by reviewer.'),
    'expected_collection_export': dict(passed=True, note='Asset_mechanical_engineering with AssetRoot_mechanical_engineering at origin, all objects parented; reference collections hide_render and not exported.'),
    'portable_dependencies': dict(passed=True, note='No linked libraries; one image (old r0 orthophoto) is packed although its stored filepath is an absolute C:/Users/Tobin path (packed, so not a runtime dependency).'),
    'no_regression_footprint_orientation_scale': dict(passed=True, note='Root unchanged at (0,0,0); local frame unchanged; roof DSM MAE improved 4.05 -> 0.51 m vs 2018 LiDAR (reproduced).'),
}

result = dict(
    building_id='mechanical_engineering', revision='r1', asset_path=ASSET, asset_sha256=sha,
    reviewer='independent second-pass visual review agent (Claude, did not author r1)',
    reviewed_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    score=total, max_score=10,
    criteria=criteria,
    evidence=[SRC + f for f in ('purdue_2025_current.jpg', 'commons_2024.jpg', 'purdue_tour_exterior.jpg',
                                'pepper_completed_exterior.jpg', 'purdue_2026_gatewood.jpg', 'gatewood_history.jpg',
                                'study_2015_pdf_page_65.png', 'purdue_five_wings_diagram.jpg', 'aerial_world_imagery.png',
                                'purdue_footprint.json')] +
             ['research/second_pass/buildings/mechanical_engineering/data/lidar/in2018_30001885_12.mechanical_engineering_clip.laz'] +
             [RV + f for f in ('src_crop_m02_portalbay.jpg', 'src_crop_m12_portalbay.jpg', 'src_crop_2015_ne_corner.jpg',
                               'src_crop_2015_north_east_entries.jpg', 'src_crop_m13_1932.jpg', 'src_crop_m13_1932_bays.jpg')],
    reviewed_views=sorted(RV + f for f in os.listdir(HERE) if f.startswith(('rv_', 'strip_')) and f.endswith(('.png', '.jpg'))),
    findings=[dict(criterion=k, **d) for k, c in criteria.items() for d in c['deductions'] if d['points'] > 0],
    uncertainties=[
        'Photo-matched camera poses are estimates; M12/M04 are evening exposures; M02 is shaded.',
        'Total 1932 NW bay count (~3 + pavilion + 14) is consistent with M13 but not countable bay-by-bay at full length.',
        '1932 NE end column count (model 4) cannot be resolved from the 2015 oblique (4-5 columns possible).',
        '2015 east/north entrance photos predate the 2023-25 renovation; the exact wing/position of the glass-block entry is unconfirmed.',
        'Crest height: 2015 photo puts it at floor-2 level (as modelled); M01 perspective suggests slightly lower.',
        'Courtyard light well, Gatewood west/south faces, 1929/1942 SE ends and the 1932 SE face are unseen.',
        'LiDAR (2018) predates current rooftop equipment.'],
    gates=gates,
    acceptance_threshold=9.9, threshold_approval=None,
)
result['accepted'] = bool(total >= result['acceptance_threshold'] and all(g['passed'] for g in gates.values()))
json.dump(result, open(os.path.join(HERE, 'result.json'), 'w'), indent=1)
print('score', total, 'accepted', result['accepted'])
for k, c in criteria.items():
    print(f"  {k}: {c['awarded']} / {c['max']}")
