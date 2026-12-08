# Hovde Hall (`hovde_hall`) r01: independent primary review

| Item | Value |
| --- | --- |
| Asset | `modular/buildings/hovde_hall.blend` |
| SHA-256 | `bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb`. Checked on the repo asset before the review (22:28Z) and on the review copy; recorded in every render metadata file; re-hashed by `evaluator.py` when `result.json` was written. |
| Review | primary; mode **exterior and interior** (brief 1.5); fresh-context reviewer |
| **Exterior score** | **6.80 / 10** (acceptance threshold 9.5; target 10.0) |
| **Interior score** | **8.30 / 10** |
| accepted / interior accepted / overall | **false / false / false** |
| Failed gates | `no_unresolved_material_discrepancy` |

Machine-readable result: [result.json](result.json) (written by [evaluator.py](evaluator.py) from [review_data.json](review_data.json)). Window counts: [window_counts.md](window_counts.md). Reference coverage and gaps: [viewpoint_coverage.json](viewpoint_coverage.json). Sheets: `sheets/` (list at the end).

## Summary

The overall form is right. Massing, roof and proportions are close to the evidence:

- the footprint is within 3.2 % of the Purdue GIS outline;
- the deck and ridge heights agree with the 2018 LiDAR;
- the hipped tile roof has two flat decks and the front-to-rear cross roof;
- the hexastyle Corinthian portico, the three-lane grand stair and the five-bay front wings are right, including the alternating F01 hoods;
- the rear pavilions and the floor-to-floor heights are right.

Floor slabs agree with every row of windows. No void, slab or partition shows through any window.

Two of the four faces are wrong, and several defining details are missing:

- **Both end faces.** Each has 5 bays where the references show 6. Each is a uniform 5-bay grid, limestone through F02, where the references show a 4-bay frontispiece framed by colossal pilasters between brick outer bays, with hooded F01 windows. The documented twin G entrance is missing.
- **Front pavilions.** A G door replaces the centre window, the F01 hoods are missing, and F01-F02 are brick where the references show limestone.
- **Brick and tile colour.** The brick reads grey-mauve and the tile salmon, against the warm red-brown brick and deeper terracotta tile in the photographs.
- **Smaller defects:**
  - rear wings: blank bays and stair-bay doors at grade;
  - rear projection: no attic windows, cream spandrels, no oculus;
  - stair-foot lanterns and plaques, portico doors, the centre door hood and the acroterion.

The interior is plausible, labelled, and free of slab or window conflicts. Its deductions are:

- the documented Elliott Hall bridge connection at F01 has no opening;
- there is no elevator and there are no restrooms;
- the Trustees' Room and the President's office depart from the photographs they are built from;
- there is no central stair at G and there are no G corridor end doors;
- the lobby and F02 corridor portraits are missing;
- the rear stair-bay entrance levels are wrong.

## Scores

**Exterior (official score)**

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 1.40 | W1 0.60, W2 0.25, W3 0.25, W4 0.20, W5 0.10, W6 0.10, W7 0.10 |
| Signature architecture | 2.5 | 1.70 | S1 0.40, S2 0.10, S3 0.10, S4 0.05, S5 0.10, S6 0.05 |
| Proportions, massing and roof | 2.0 | 1.95 | P1 0.05 |
| Materials and colour | 1.5 | 0.75 | M1 0.25, M4 0.20, M3 0.20, M2 0.10 |
| Consistency across views | 1.0 | 1.00 | none |
| **Total** | **10.0** | **6.80** | |

**Interior (separate score)**

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs agree with openings and floor counts | 3.0 | 2.85 | I1 0.15 |
| Layout follows evidence (estimates plausible, consistent and labelled) | 3.0 | 2.35 | L2 0.20, L4 0.15, L1 0.10, L3 0.10, L5 0.10 |
| Signature interior spaces | 2.0 | 1.35 | T 0.30, P 0.15, Lobby 0.10, Corridor 0.10 |
| Interior materials, ceilings and lighting; nothing wrong through glazing | 2.0 | 1.75 | IM1 0.10, IM2 0.10, IM3 0.05 |
| **Total** | **10.0** | **8.30** | |

## What separates each score from 10

**Exterior: 3.20 points lost**: windows and openings 1.60, signature architecture 0.80, materials and colour 0.75, proportions/massing/roof 0.05; consistency is full. Grouped by the fix that recovers them:

| # | Fix | Deductions | Points |
| --- | --- | --- | ---: |
| 1 | Rebuild both end faces. Each needs 6 bays per floor: two brick outer bays and a 4-bay frontispiece framed by 5 colossal pilasters through F01-F02. Add pedimented/corniced hoods over the four central F01 windows and the twin recessed G doors either side of a central pier, with the corridor ending at those doors. | W1 0.60, W2 0.25, S1 0.40, M1 0.25 | 1.50 |
| 2 | Front pavilions: put a window in place of the G door (three G windows). Add a triangular pediment hood over the centre F01 window and corniced hoods over the outer two. Use limestone between the colossal pilasters at F01-F02, with brick only at F03. | W3 0.25, S2 0.10, M4 0.20 | 0.55 |
| 3 | Warm the brick to red-brown (about hue 20-25 deg, saturation 0.3-0.35 in matched light). Darken the mortar contribution at distance. Deepen the tile to terracotta. | M3 0.20 | 0.20 |
| 4 | Rear wings: put G and F01 windows in the u 1.5 / u 37.5 bays, and make the stair window normal width. Raise the stair-bay door to the half-landing in a limestone surround, with exterior steps and a railing. | W4 0.20, S5 0.10 | 0.30 |
| 5 | Rear projection: add 3 attic windows over the three central bays, give F02 and F03 equal height, use red-brown spandrels, and add the pediment oculus. | W5 0.10, M2 0.10, S4 0.05 | 0.25 |
| 6 | Portico and stair foot: glazed metal-framed portico doors with grilles and the centre-door pediment hood; lantern pedestals with lanterns and the dark name plaques; a carved anthemion acroterion. | W6 0.10, S3 0.10, S6 0.05 | 0.25 |
| 7 | Roof decks: about four rooftop units of different sizes per deck, plus drainage crickets. | P1 0.05 | 0.05 |
| 8 | Reference gaps: the portico side returns and the NW rear wing G/F01 are not covered by any current photograph. Recoverable only with new current photographs. | W7 0.10 | 0.10 |

Fixes 1 and 2 alone would reach about 8.85. All of fixes 1-6 would reach about 9.85 (the threshold is 9.5), as long as no new defect is introduced.

**Interior: 1.70 points lost**: floor levels 0.15, layout 0.65, signature spaces 0.65, materials/lighting 0.25.

| # | Fix | Deductions | Points |
| --- | --- | --- | ---: |
| 1 | Open the F01 Elliott Hall bridge connection across the three central rear bays, and re-plan the stair hall so the bridge reaches the cross-axis. | L2 0.20 | 0.20 |
| 2 | Add the elevator, with a shaft and doors on every floor at the SE rear accessible entrance, and restrooms (at least on G and F01). Label both as estimates. | L4 0.15 | 0.15 |
| 3 | Trustees' Room from pada 196/197: reeded panelling, a ledge with about 15-20 small portraits, fluted pilasters, a single centred double door with an overdoor, and upholstered armchairs. Remove or tone down the screens, microphones and emblem. | T 0.30, IM1 0.10, part of IM2 0.10 | 0.40-0.50 |
| 4 | President's suite: walnut panelling with fluted strips and a large painting. Remove the undocumented fireplace or label it. Model the HOVD 200 reception from the 2026 photograph. Use real furniture and cloth flags. | P 0.15, L5 0.10, part of IM2 | 0.25-0.35 |
| 5 | Add a central stair from G to F01 (BEP main staircase), and G corridor end doors (with exterior fix 1). | L1 0.10, L3 0.10 | 0.20 |
| 6 | Raise the rear stair-bay entrances to the half-landing, and rework the G-F01 stair flights to suit. | I1 0.15 | 0.15 |
| 7 | Lobby: a John Purdue portrait and the 1975 Hovde plaque. F02 corridor: the 12 past-president portraits. | Lobby 0.10, Corridor 0.10 | 0.20 |
| 8 | Wood wainscot or dado and wood trim in the corridors and principal rooms (1936 specification). | IM3 0.05 | 0.05 |

The placeholder deduction (IM2, 0.10) is shared between fixes 3 and 4; the interior total lost is 1.70.

## Exterior deductions (official score)

### Windows and openings: 1.40 / 3.0

- **-0.60** W1. Both end faces (SE and NW) have 5 bays on every floor where the references show 6: F01, F02 and F03 each have 5 windows instead of 6, at a uniform 4.2 m spacing, so the count and the rhythm of all four rows are wrong on two of the four faces (6 windows missing above G). The ends appear in every oblique view of the building.
  - Evidence: Commons 77510 public-domain postcard (audit/hovde_hall/second_pass/sources/commons_77510_hall_of_music_and_admin_pd.jpg: SE end, 6 windows at F01, F02 and F03); Street View 2009 NW oblique (crop cache z_sv09_nw_zoom.jpg: brick outer bay with one window column beside the limestone frontispiece, current); Street View 2017 (crop cache z_sv17_x4.jpg); e-Archives pbuildings 374, 388, 405 (SE end) and 604 (NW end), analysis-only, cache.
  - Render: cache views o_end_se.jpg, o_end_nw.jpg, x_end_se.jpg, x_end_nw.jpg, m_77510.jpg; sheets s03_commons77510_vs_o_end_se.jpg, s04_commons77510_vs_m_77510.jpg; window_counts.md
- **-0.25** W2. The twin G entrance of each end face (two recessed doors in the central bays either side of a central pier, at the ends of the main corridor) is missing; the model has 5 G windows and no door on both ends, and the corridor ends in a window.
  - Evidence: BEP (audit/hovde_hall/second_pass/sources/purdue_oep_hovd_bep_2026.html): Ground Floor exit 2, doors at both the north and south ends of the main hallway; Commons 77510; e-Archives pbuildings 374, 405, 604.
  - Render: cache views o_end_se.jpg, o_end_nw.jpg, x_end_se.jpg, c_section_cross.jpg (G corridor ends in a window); sheet s04
- **-0.25** W3. Both front pavilions have a central G door between two windows; the references show three G windows and no door. Two doors too many and two windows missing on the most visible face.
  - Evidence: Street View 2017 front-SE oblique (research/second_pass/buildings/hovde_hall/sources/streetview_front_southeast_oblique_2017.png, crop cache z_sv17_x4.jpg, current); e-Archives debris 25666 (1937 frontal photograph, both pavilions), analysis-only.
  - Render: cache views o_front.jpg (crop zz_ofront_sepav_x3.jpg), x_front_pav_se.jpg, x_front_nw.jpg, m_tyler2013.jpg
- **-0.20** W4. In each rear wing the bay next to the stair bay (u 1.5 SE, u 37.5 NW) is blank at G and F01; Street View 2019 shows a normal window at both floors in that bay of the SE wing (the NW wing is hidden by trees at G/F01 and is taken as the mirror). Four windows missing (two verified, two inferred). The low stair-bay window is also about 1.0 m wide in the model where the photograph shows a window of the normal bay width.
  - Evidence: streetview_southeast_rear_oblique_2019.png (current): crops cache z_sv19_bay_u15_x5.jpg (F01 window in the bay) and z_sv19_wing_x3.jpg (G window), modeler pair cache z_rear2019_pair.jpg. This contradicts the dossier note (interior_layout.md, windowless G/F01 wall at SE rear-wing bay 4).
  - Render: cache views o_rear.jpg (crop zz_orear_nwwing_x25.jpg), m_rear2019.jpg; sheets s05_sv2019_vs_m_rear2019.jpg, s12_sv2019crop_vs_rear_wing.jpg
- **-0.10** W5. Rear central projection: Street View 2019 shows a row of 3 small attic windows in the frieze above F03 over the three central bays, and F02 and F03 windows of equal height; the model has no attic windows and its F03 windows are clearly shorter than its F02 windows. The G and F01 rows are behind the Elliott Hall connector and are not scored.
  - Evidence: streetview_southeast_rear_oblique_2019.png, crops cache z_sv19_proj_rows_x6.jpg (row heights measured against the wing rows) and z_sv19_rearcentre_x6.jpg (current).
  - Render: cache views x_rear_centre.jpg, o_rear.jpg (crop zz_orear_centre_x25.jpg), m_rear2019.jpg; sheet s11_sv2019crop_vs_rear_centre.jpg
- **-0.10** W6. Portico doors: the model has solid timber leaves under lattice transoms; the references show glazed, metal-framed doors with grilles, and the pediment hood over the centre door is missing.
  - Evidence: herzog_2016_02.jpg (crop cache z_h02_portico.jpg); Tyler 2013 (maps_front_stairs_tyler_2013.png).
  - Render: cache views m_herzog02.jpg, g_portico_doors.jpg, m_tyler2013.jpg; sheets s01_herzog02_vs_m_herzog02.jpg, s08_tyler2013_vs_m_tyler2013.jpg
- **-0.10** W7. Unsupported points: the openings of the portico side returns (1 door + 1 window per floor in the model) are supported only by one 1937-40 photograph, and the NW rear wing G/F01 rows are not visible in any current reference.
  - Evidence: viewpoint_coverage.json (gaps); e-Archives pbuildings 601; streetview_northwest_rear_oblique_2009.png (trees).
  - Render: cache views o_end_se.jpg, o_end_nw.jpg (portico returns), o_rear.jpg; sheet s07_sv2009_vs_m_nw2009.jpg

Verified correct / notes: Correct: front wings 5 per floor with the F01 triangular/segmental hood alternation; portico 3 doors + 2 windows at F01 and 5 + 5 above; front pavilions 3/3/3 at F01-F03; rear pavilions W-D-W and 3/3/3; rear wings F02 4 + low stair window and F03 5; rear projection F02/F03 5/5. Full table in window_counts.md.

### Signature architecture: 1.70 / 2.5

- **-0.40** S1. End-face composition: the references show a 4-bay frontispiece framed by 5 colossal pilasters rising through F01-F02, with pedimented/corniced hoods over the four central F01 windows; the model has a uniform 5-bay grid with 6 thin pilaster strips and no F01 hoods. Both ends. To avoid double counting, the missing twin-door entrance is charged under W2, the window count under W1 and the brick outer bays under M1.
  - Evidence: Commons 77510 (public domain); Street View 2009 (crop cache z_sv09_nw_zoom.jpg, NW end: brick outer bay, hooded F01 windows on the frontispiece); e-Archives pbuildings 374, 388, 405, 604 (analysis-only); Street View 2017/2019 oblique edges.
  - Render: cache views o_end_se.jpg, o_end_nw.jpg, x_end_se.jpg, x_end_nw.jpg, m_77510.jpg; sheets s03, s04
- **-0.10** S2. Front pavilion F01 window hoods are missing: the references show a triangular pediment over the centre F01 window and flat corniced hoods over the two outer ones, on both pavilions; the model has plain surrounds.
  - Evidence: e-Archives debris 25666 (1937, crop cache z_d25666_sepav_x2.jpg); streetview_front_southeast_oblique_2017.png (crop cache z_sv17_x4.jpg, centre pediment visible, current).
  - Render: cache views o_front.jpg (crop zz_ofront_sepav_x3.jpg), x_front_pav_se.jpg, x_front_nw.jpg
- **-0.10** S3. Grand stair foot: the limestone lantern pedestals with their lanterns and the dark name plaques on the cheek blocks are missing; the model has plain blocks (the white guardrails and the two centre handrails are present).
  - Evidence: maps_front_stairs_tyler_2013.png, purdue_2015_front.jpg, purdue_flowers.jpg, herzog_2016_02.jpg (plaques), crop cache z_lanterns_h02_t13.jpg; e-Archives pbuildings 1123/2741.
  - Render: cache views m_herzog02.jpg, m_tyler2013.jpg; sheets s01, s08
- **-0.05** S4. The rear central projection pediment has no oval oculus.
  - Evidence: e-Archives pbuildings 404 (crop cache z_pb404_centre_x4.jpg); too small to confirm in Street View 2019.
  - Render: cache views x_rear_centre.jpg, o_rear.jpg (crop zz_orear_centre_x25.jpg)
- **-0.10** S5. Rear stair-bay entrances: Street View 2019 shows the door raised to about the G-F01 half-landing (sill roughly 2 m above grade) in a limestone surround, reached by an exterior flight of steps with a railing; the model has plain doors at grade with no steps or surround (both rear wings).
  - Evidence: streetview_southeast_rear_oblique_2019.png (crops cache z_sv19_wing_x3.jpg and z_rear2019_pair.jpg); interior_layout.md admits the grade-level vestibule is an estimate the exterior does not reveal.
  - Render: cache views o_rear.jpg, m_rear2019.jpg, g_rear_stair.jpg; sheet s05
- **-0.05** S6. The portico acroterion is a small plain block; the reference shows a tall carved anthemion.
  - Evidence: herzog_2016_02.jpg, herzog_2016_01.jpg.
  - Render: cache views m_herzog02.jpg, m_herzog01.jpg; sheets s01, s09_herzog01_vs_m_herzog01.jpg

Verified correct / notes: Correct: hexastyle Corinthian portico with dentilled pediment, the three-lane grand stair with its cheek walls and rails, alternating F01 hoods on the front wings, keystoned F02 heads, the main cornice with antefix-like blocks and the F03 belt course, front and rear pavilion pilasters with finials, the rear projection with 6 pilasters and full-width pediment, hipped tile roof with the central cross roof.

### Proportions, massing and roof: 1.95 / 2.0

- **-0.05** P1. Roof-deck equipment is simplified: two identical boxes per flat deck where the aerial shows about four units of different sizes per deck and the drainage crickets. Visible only from above.
  - Evidence: Esri World Imagery (research/second_pass/buildings/hovde_hall/sources/aerial_world_imagery.png), rotated crop cache z_aerial_rot.jpg.
  - Render: cache view o_roof.jpg; sheet s02_aerial_vs_o_roof.jpg

Verified correct / notes: Verified: footprint section at z 3.2 m against the Purdue GIS footprint, 1433.5 vs 1463.6 m2, symmetric difference 3.2 %, Hausdorff 2.38 m at the stair front (cache an_fp.txt); LiDAR 2018 p50/p99 17.19/19.36 m against deck 17.3 m and ridge 19.5 m; overall plan aspect 3.28 vs 3.3 in the aerial; hip perimeter with two flat decks occupying 0.63 of the depth in both; central front-rear cross roof width ratio 0.205 vs 0.208; pavilion hip steps; portico column height and pediment pitch agree with Herzog 01 within measurement error (sheet s09); floor-to-floor heights agree with the window rows in every matched view. The wrong end-face bay count and the shorter rear-projection F03 windows are charged under windows (W1, W5), not here.

### Materials and colour: 0.75 / 1.5

- **-0.25** M1. End faces: G-F02 is limestone across the full width in the model; the references show brick outer bays either side of the limestone frontispiece, so the brick/stone distribution of two faces is wrong.
  - Evidence: Commons 77510 (public domain); Street View 2009 (crop cache z_sv09_nw_zoom.jpg, brick outer bay at the NW end); Street View 2017 (crop cache z_sv17_x4.jpg); e-Archives pbuildings 374/405/604.
  - Render: cache views o_end_se.jpg, o_end_nw.jpg, x_end_se.jpg, x_end_nw.jpg, m_77510.jpg; sheets s03, s04
- **-0.20** M4. Front pavilions: the model fills the bays between the colossal pilasters at F01-F02 with brick; the references show limestone there (brick only at F03).
  - Evidence: purdue_flowers.jpg (crop cache z_flowers_left_x3.jpg); Street View 2017 (crop cache z_sv17_x4.jpg, SE front pavilion light stone at F01-F02, brick at F03); e-Archives debris 25666.
  - Render: cache views x_front_pav_se.jpg, x_front_nw.jpg, o_front.jpg, m_tyler2013.jpg; sheet s08
- **-0.20** M3. Brick and roof colour: the model's brick reads grey-pink/mauve and the tile salmon, where every current photograph shows a warm red-brown brick and a deeper terracotta tile. Matched-view probe on sheet s09: reference brick median hue 22 deg, saturation 0.35, RGB (155,122,102); render brick hue 16 deg, saturation 0.17 or less, RGB (156,136,129); tile RGB (128,66,57) vs (172,120,111). The modeler's official overcast view eye_north gives the same bias: brick RGB (69,56,53)-(71,58,58), hue 0-11 deg, saturation 0.18-0.23; tile RGB (122,84,79), saturation 0.33. In close-up (g_wing_windows) the brick units are red, but the near-white mortar lowers the saturation at viewing distance. Lighting explains part of the gap, but the overcast Street View 2019 also shows deep red-brown brick.
  - Evidence: herzog_2016_01.jpg and herzog_2016_02.jpg (Commons), streetview_southeast_rear_oblique_2019.png; probe script cache colour_probe.py.
  - Render: cache views m_herzog01.jpg, m_herzog02.jpg, m_rear2019.jpg, g_wing_windows.jpg; official audit/hovde_hall/second_pass/r01/eye_north.png; sheets s01, s05, s09
- **-0.10** M2. Rear central projection: the panels between the F02 and F03 windows are cream limestone in the model; Street View 2019 shows red-brown spandrel panels.
  - Evidence: streetview_southeast_rear_oblique_2019.png (crops cache z_sv19_proj_rows_x6.jpg, z_sv19_rearcentre_x6.jpg).
  - Render: cache views x_rear_centre.jpg, o_rear.jpg; sheet s11

Verified correct / notes: Correct: Indiana limestone trim, portico, belt courses, cornice and pilasters; limestone G base on the front and rear; brick wings and F03; terracotta-type tile on all slopes; light membrane decks; white sash frames with 2-light F03 sashes and transomed four-light F02 sashes, as in herzog_2016_01 (crops cache zz_h01_portico_win.jpg, zz_h01_leftwing_x2.jpg) and in the model (zz_xfps_top.jpg, g_wing_windows).

### Consistency across views: 1.00 / 1.0

No deductions.

Verified correct / notes: No through-glazing defect found in the glazing close-ups (g_wing_windows, g_portico_doors, g_end_se, g_rear_stair) or in the orthographic and matched views: ceilings, light panels and blinds sit at plausible heights behind every window, and no slab, wall or void crosses a window. The model reads the same in all views; the face-level errors above are charged once under their own criteria.

## Exterior findings and required corrections

1. **SE and NW end faces (whole face, G-F03)** (priority high)
   - Problem: Both ends are a uniform 5-bay limestone grid with 6 thin pilaster strips, 5 G windows, no door and no F01 hoods. The references show 6 bays: a 4-bay limestone frontispiece of 5 colossal pilasters between brick outer bays (one window column each), triangular pediment hoods over the 4 central F01 windows, carved spandrel panels, and at G the twin recessed corridor doors either side of a central pier with a bronze lantern (W1, W2, S1, M1).
   - Required correction: Rebuild both ends to 6 bays on every floor: G: W W D D W W, with the twin recessed doors on the corridor axis and the pier lantern; F01-F03: 6 windows each. Use the 5-pilaster limestone frontispiece over bays 2-5 and brick outer bays 1 and 6 at F01-F02, with keystoned jack-arch heads and limestone sills. Add the four F01 pediment hoods and the spandrel panels, and keep brick F03 with 5 finials. Use the end-face coordinates in second_pass_findings.md and check against Commons 77510 and Street View 2009.
2. **NE front, SE and NW pavilions** (priority high)
   - Problem: The pavilions have a central G door between two windows (references: 3 G windows, no door), plain F01 surrounds (references: a pediment over the centre F01 window and flat corniced hoods over the outer two), and brick between the colossal pilasters at F01-F02 (references: limestone; brick only at F03) (W3, S2, M4).
   - Required correction: Replace each pavilion G door with a window (3 W). Add the centre pediment and the two corniced hoods at F01. Face the F01-F02 bays between the pilasters in limestone.
3. **Brick and roof tile colour (all faces)** (priority medium)
   - Problem: The brick reads mauve/maroon: hue 0-16 deg, saturation 0.17-0.23 in both the sunlit matched view and the official overcast eye_north. Every photograph shows a warm orange-red-brown (hue about 22 deg, saturation 0.35). The near-white mortar lowers the saturation at viewing distance, and the tile is pink-salmon instead of deep terracotta (M3).
   - Required correction: Warm the brick base colour toward orange-red-brown and use a mortar closer in value to the brick, so the wall still reads red-brown at distance. Deepen and saturate the tile toward terracotta (in sun, about RGB 128,66,57). Re-check in a matched view against herzog_2016_01.
4. **SW rear wings (bays u 1.5 / 37.5; stair bays u -1.6 / 40.6)** (priority medium)
   - Problem: Each bay next to a stair bay is blank at G and F01, where Street View 2019 shows windows; the stair window is 1.0 m wide instead of the bay width. The stair-bay door is at grade with no surround; the photograph shows it raised to the half-landing in a limestone surround, reached by exterior steps with a railing (W4, S5).
   - Required correction: Add G and F01 windows in bays u 1.5 and 37.5 and widen the stair windows to the normal bay width. Raise the stair-bay doors to the half-landing, with a limestone surround and exterior steps with a railing. Re-plan the G-F01 stair to match (see interior I1).
5. **SW rear central projection** (priority medium)
   - Problem: The model has no row of 3 small windows in the frieze above the upper tall row. Its upper-row (F03) windows are clearly shorter than the F02 windows, where the photograph shows equal heights. The spandrels between the rows are cream (photograph: red-brown panels), and the pediment has no oval oculus (W5, M2, S4).
   - Required correction: Add the 3 frieze/attic windows over the central bays, give the upper row the F02 window height, use red-brown spandrel panels and add the oculus. First reconcile the row levels with the dossier's split research, which reads these rows differently (see uncertainties).
6. **Grand stair foot and portico (NE front)** (priority low)
   - Problem: The stair foot has plain blocks where there should be limestone lantern pedestals with lanterns and dark name plaques (S3). The portico doors are solid timber under lattice transoms (photographs: glazed metal-framed doors with grilles), the centre door has no hood (W6), and the acroterion is a plain block instead of a carved anthemion (S6).
   - Required correction: Add the lantern pedestals, lanterns and plaques. Use glazed metal-framed portico doors, add the hood over the centre door, and model the anthemion acroterion.
7. **Roof decks** (priority low)
   - Problem: Each flat deck has two identical equipment boxes; the aerial shows about four units of different sizes and drainage crickets (P1).
   - Required correction: Place about four units of varied size per deck, following the aerial.

## Interior deductions (separate score)

### Floor levels and slabs agree with openings and floor counts: 2.85 / 3.0

- **-0.15** I1. Rear stair-bay entrances: Street View 2019 shows the stair-bay door raised to about the G-F01 half-landing (sill roughly 2 m above grade, reached by exterior steps with a railing). The model puts the door at grade and runs one straight 24-riser G-F01 flight up from a grade-level vestibule, so the interior levels do not match the opening. interior_layout.md line 66 admits this arrangement is an estimate that 'the exterior does not reveal'. Both rear wings.
  - Evidence: research/second_pass/buildings/hovde_hall/sources/streetview_southeast_rear_oblique_2019.png (crops cache z_sv19_wing_x3.jpg, z_rear2019_pair.jpg); interior_layout.md lines 61-66.
  - Render: cache views c_plan_G.jpg (straight flights in both stair rooms), o_rear.jpg, m_rear2019.jpg; sheet s05

Verified correct / notes: Verified on the review copy (cache an_slab.txt) and in the cutaways. Floors: G 0.02, F01 3.99, F02 7.97 and F03 11.60. F03 sits behind the belt course, a deviation from the GIS attribute that the dossier documents and that agrees with the sills. The attic slab is at 13.75. Every row of heads clears the slab above: G 2.54 < 3.69, F01 6.57 < 7.67, F02 10.55 < 11.30; F03 sills are at 12.14. The staff-stair half-landings at 5.98 and 9.79 clear the stair window (6.3-9.2). The top of the imperial-stair landing (6.906) passes above the F01 head (6.57). No slab, wall or void crosses a window in g_wing_windows, g_portico_doors, g_end_se, g_rear_stair, c_section_cross or c_section_long. Four storeys plus an attic agree with the BEP: 'four floors, a basement and an attic'.

### Layout follows evidence (estimates plausible, consistent and labelled): 2.35 / 3.0

- **-0.20** L2. The Elliott Hall bridge connection is missing. The BEP places First Floor exit 1 'across from the Elliott Hall of Music bridge', and e-Archives pbuildings 404 shows the enclosed bridge joining the three central bays of the rear projection at F01. The model fills that wall with five F01 windows and puts the imperial stair (central flight, landing against the rear wall) in front of it, so the documented bridge has no opening or passage.
  - Evidence: audit/hovde_hall/second_pass/sources/purdue_oep_hovd_bep_2026.html (First Floor exits); e-Archives pbuildings 404 (analysis-only, cache z_pb404_centre_x4.jpg); interior_layout.md line 110.
  - Render: cache views c_plan_F01.jpg, c_section_cross.jpg, i_stair_hall.jpg, x_rear_centre.jpg
- **-0.15** L4. A four-storey office building with no elevator and no restrooms. The BEP refers to 'The building's elevator'. The dossier's split research (interior_layout.md line 112) puts that elevator in the foyer of the SE rear-pavilion accessible entrance, with accessible restrooms on G and F01, and uses them to explain the blank G/F01 wall at rear-wing bay 4 (u 1.5). The model has neither, and that bay is an ordinary office. Every room on every floor is an office or meeting room.
  - Evidence: purdue_oep_hovd_bep_2026.html (building alarms: 'The building's elevator'); interior_layout.md lines 111-112; cache an_obj.txt (no elevator, lift, restroom or WC object).
  - Render: cache views c_plan_G.jpg, c_plan_F01.jpg, c_plan_F02.jpg, c_plan_F03.jpg
- **-0.10** L1. G has no central stair. The BEP places the main staircase 'in the center of the basement' and says it 'leads to the Ground Floor', which implies a central stair arriving at G and, in all likelihood, continuing to the F01 main floor. In the model the main stair starts at F01: the G central block holds two front offices and a rear entrance hall, and G reaches the F01 lobby only by the two staff stairs at the far ends of the rear wings. The basement flight itself is excluded (scope_exclusions); the above-grade part is not.
  - Evidence: purdue_oep_hovd_bep_2026.html (Basement exit 1); interior_layout.md line 111.
  - Render: cache views c_plan_G.jpg (crop zz_planG_centre_x2.jpg), c_plan_F01.jpg, c_section_cross.jpg
- **-0.10** L3. The G corridor has no end doors. BEP Ground Floor exit 2 is 'Doors at both the north and sound [south] ends of the main hallway'; in the model the G corridor ends in a window at both ends. (The missing exterior doors are charged under exterior W2; this item charges the interior circulation.)
  - Evidence: purdue_oep_hovd_bep_2026.html (Ground Floor exits); e-Archives pbuildings 374/405/604 (twin end doors, analysis-only).
  - Render: cache views c_plan_G.jpg, x_end_se.jpg (crop zz_xendse_g_x2.jpg: the corridor seen through the end window), g_end_se.jpg
- **-0.10** L5. President's suite: the March 2026 photograph of HOVD 200 shows a reception with dark-metal glazed entry doors under a '200 / Office of the President' sign, a curved wood reception counter with a glass screen, cream waiting chairs and a stepped coved ceiling with downlights. The model has two anterooms with secretary desks, and no reception or glazed entry. interior_layout.md line 129 records this photograph, but r01 does not use it.
  - Evidence: audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg; interior_layout.md lines 102 and 129.
  - Render: cache views c_plan_F02.jpg, i_presidents.jpg; sheet s13_oep200_2026_vs_i_presidents.jpg

Verified correct / notes: Plausible and labelled: a double-loaded corridor on every floor, with partitions on bay lines so that no partition meets a window; the President's suite at F02 centre and the Trustees' Room in the F02 NW front wing, which agree with the BEP room numbering (HOVD 200 in the centre, HOVD 247 in the NW wing; interior_layout.md line 104); staff stairs in the outermost rear-wing bays, which agree with the BEP Staff Entrance stairwell (B-G-F01-F02-F03); F03 offices below an attic slab, as the BEP describes; G front offices with the portico side-return doors, compatible with BEP Ground Floor exit 1. Every space without a photograph is labelled as an estimate in interior_layout.md (status line 5).

### Signature interior spaces: 1.35 / 2.0

- **-0.30** T. The Trustees' Room departs from the photographs it is built from. pada 196/197 show reeded vertical-board panelling; a ledge carrying a long row of about 15-20 small framed Trustee portraits; fluted wood pilasters between the windows; leather armchairs; and a single centred wood-panelled double door framed by fluted pilasters under a corniced overdoor. The model has flat panelling, about six frames on the ledge, plain dark pier boxes, slab-sided chairs and two plain doors near the room ends. It adds modern fittings no photograph shows: red blotters, red-lit microphones, two wall screens and a large gold seal emblem on the corridor wall. The room is correctly placed by the BEP room numbering, and its carpet, blinds, radiators, long table and ceiling are right.
  - Evidence: e-Archives pada 196 (1942) and pada 197 (1954), analysis-only, cache sheets ea_pada196_vs_i_trustees.jpg and ea_pada197_vs_i_trustees.jpg; interior_layout.md lines 56-57 and 131.
  - Render: cache views i_trustees.jpg, c_plan_F02.jpg
- **-0.15** P. President's office: the 1960s photographs show medium-dark walnut panelling with reeded/fluted pilaster strips and a large framed painting. The model has flat dark panelling and no painting. It also has a fireplace on the corridor wall that no photograph documents (kept from the first pass), and flags that are flat red and blue rectangles.
  - Evidence: e-Archives puhistphot 784 (1965), analysis-only, cache sheet ea_puhist784_vs_i_presidents.jpg; interior_layout.md lines 53 and 128.
  - Render: cache views i_presidents.jpg, c_plan_F02.jpg
- **-0.10** Lobby. The two documented fittings of the F01 main lobby are missing. The 1942 Trustees' minutes record the portrait of John Purdue hung 'in the main lobby', and the campus historic database lists the 1975 plaque/portrait of Frederick L. Hovde on floor 1. The model shows four generic, unidentified half-length portraits. Its coffered plaster ceiling and floor seal medallion are first-pass inventions with no record (the 1936 specification lists 'acoustical ceilings'), although they are honestly labelled as estimates.
  - Evidence: interior_layout.md lines 41, 114 and 118 (bot/18840, bot/27769, campus_db 132); audit/hovde_hall/second_pass/sources/purdue_campus_db_132.html.
  - Render: cache views i_lobby_front.jpg, i_lobby_axis.jpg
- **-0.10** Corridor. F02 corridor: the official portraits of Purdue's twelve past presidents hang in the second-floor hallway outside the executive offices. The model's F02 corridor has bare walls; no corridor portrait object exists.
  - Evidence: interior_layout.md line 119 (purdue:uns_past_presidents_2007); cache an_obj.txt.
  - Render: cache views i_corridor.jpg, c_plan_F02.jpg

Verified correct / notes: Present and plausible: the double-height imperial stair hall in the rear projection, with a marble landing, terrazzo treads, dark wood handrails, a dado and a pendant lantern (estimate; no photograph exists; i_stair_hall, i_stair_gallery); the F01 lobby, with a marble floor, wainscot, brass ring pendants and gilt-framed portraits (estimate); the President's suite at F02 centre; the Trustees' Room in the F02 NW front wing. The stair hall is not deducted: it is labelled, plausible for the type and era, and consistent with the rear windows.

### Interior materials, ceilings and lighting; nothing wrong through glazing: 1.75 / 2.0

- **-0.10** IM1. The two wall screens in the Trustees' Room render as blown-out white rectangles (full-strength emission). They are the brightest objects in the room and read as holes in the panelling.
  - Evidence: pada 196/197 show no screens; interior_layout.md line 57 (first-pass screens re-placed).
  - Render: cache view i_trustees.jpg
- **-0.10** IM2. Placeholder-quality fittings in the signature rooms: box-shaped sofa and armchairs in the President's office; flags as flat coloured rectangles; a green emissive object on the President's desk; the Trustees' gold seal as a flat gold plate; the brass 'P' of the lobby floor seal as a plain gold rectangle.
  - Evidence: puhistphot 784 and pada 197 (real upholstered furniture and fabric flags); interior_layout.md lines 40 and 53.
  - Render: cache views i_presidents.jpg, i_trustees.jpg, i_lobby_axis.jpg
- **-0.05** IM3. Corridors and offices are plain painted plaster, with no wainscot and no wood trim apart from the door casings, although the 1936 specification records 'interior wood trim, wainscoting'. The corridors read as a modern office fit-out.
  - Evidence: interior_layout.md line 114 (earchives bot/27769).
  - Render: cache views i_corridor.jpg, i_office.jpg

Verified correct / notes: The suspended acoustic-tile ceilings with recessed panels agree with the 1936 'acoustical ceilings' and the 2016 conference-room photograph. Emission strengths are modest except for the screens. Blinds sit at varied heights, as in the 2019 rear capture. Nothing wrong shows through the glazing in g_wing_windows, g_portico_doors, g_end_se or g_rear_stair: no void, no clipping, and no slab or partition across a window.

### Interior scope exclusions

- Level B (basement, finished floor about -3.05 m): interior_layout.md line 18 documents it under the heading 'Below grade (not modelled: sp_render ground constraint)'. It is fully below grade, with no areaways or basement windows in the 2013-2019 photographs. Not deducted (reviewer rule 8). This includes the basement flight of the BEP main staircase; only the missing above-grade stair at G is charged (L1).
- Elliott Hall of Music connector and bridge structure: not part of this asset. Only the missing connection inside Hovde Hall is charged (L2).
- Attic (mechanical room per the BEP, above the 13.75 m slab): not assessed; nothing of it shows through the glazing.

## Interior findings and required corrections

1. **F01 rear projection: Elliott Hall bridge connection** (priority high)
   - Problem: The bridge documented at F01 across the three central rear bays (BEP First Floor exit 1; pbuildings 404) has no opening or passage. The model puts five windows and the imperial stair there (L2).
   - Required correction: Open the F01 bridge connection across the central rear bays. Re-plan the stair hall so a passage runs from the bridge to the cross-axis opposite the front doors, and move or reshape the imperial stair to suit.
2. **Elevator and restrooms (all floors)** (priority high)
   - Problem: There is no elevator and there are no restrooms anywhere, although the BEP documents the building's elevator and the dossier places it at the SE rear-pavilion accessible entrance, with accessible restrooms on G and F01 (L4).
   - Required correction: Add one passenger elevator shaft, cars and doors on every floor at the accessible entrance. Add restrooms on G and F01 (and plausibly on F02-F03), and label their positions as estimates.
3. **F02 Trustees' Room (NW front wing)** (priority medium)
   - Problem: The panelling is flat instead of reeded; there are about 6 frames instead of a long row of small portraits, and plain piers instead of fluted pilasters. There are two plain doors instead of the single centred double door with fluted pilasters and a corniced overdoor, and slab chairs instead of leather armchairs. Undocumented AV and a gold seal emblem are added, and the two screens are blown out (T, IM1, IM2).
   - Required correction: Rebuild the room from pada 196/197: reeded vertical-board panelling with the ledge and a row of about 15-20 small framed portraits; fluted pilasters between the windows; one centred double door with a pilaster and overdoor frame; upholstered armchairs. Remove the screens, microphones and emblem, or lower their emission to a believable level.
4. **F02 President's suite (centre)** (priority medium)
   - Problem: The office has flat panelling, no large painting, an undocumented fireplace, box furniture and flat flags. There is no reception matching the 2026 photograph of HOVD 200: glazed metal doors under the '200' sign, a curved wood counter and a coved ceiling with downlights (P, L5, IM2).
   - Required correction: Use walnut panelling with fluted strips and hang a large framed painting (puhistphot 784). Remove the fireplace, or label it as unsupported. Model the HOVD 200 reception from oep_aed_hovd_200_2026.jpg. Replace the placeholder furniture and flags with proper upholstered pieces and cloth flags.
5. **Central stair at G; G corridor end doors** (priority medium)
   - Problem: G has no central stair (the BEP puts the main staircase 'in the center', arriving at the Ground Floor), and the G corridor ends in windows instead of the documented end doors (L1, L3).
   - Required correction: Add a central stair at G rising to F01 under the main stair hall, or document why it is omitted. End the G corridor at the twin end doors when the end faces are rebuilt (exterior W2).
6. **Rear stair-bay entrances, G-F01 levels** (priority medium)
   - Problem: The door is at grade with a straight 24-riser flight, but the photograph shows the entrance raised to the half-landing (I1).
   - Required correction: Raise the entrance to the half-landing level, about 2 m, with exterior steps. Arrange the G-F01 stair with a landing at the door, keeping the slab and window checks.
7. **F01 lobby and F02 corridor portraits** (priority low)
   - Problem: The lobby's John Purdue portrait and the 1975 Hovde plaque/portrait are not represented; the four portraits are generic. The F02 corridor has none of the 12 past-president portraits. The coffers and floor seal are unrecorded (labelled estimates) (Lobby, Corridor).
   - Required correction: Identify a lobby portrait as John Purdue and add the 1975 Hovde plaque/portrait on F01. Hang the 12 past-president portraits in the F02 hallway outside the executive offices. Consider a plainer ceiling consistent with the 1936 'acoustical ceilings'.
8. **Corridors and offices finish** (priority low)
   - Problem: The walls are plain plaster with no wainscot or wood trim, although the 1936 specification records wood trim and wainscoting (IM3).
   - Required correction: Add a wood wainscot or dado and wood trim in the corridors and the principal rooms.

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| `identity` | **pass** | SHA-256 of modular/buildings/hovde_hall.blend computed before the review (22:28Z) and again on my cache copy (cache/hovde_hall/review_r01/hovde_hall_r01_review_copy.blend): bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb, equal to the expected SHA in the review request. Every review render records the same SHA in cache views/render_meta.json. Re-hash by evaluator.py at 2026-12-07T18:49:47-05:00: bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb (equals the reviewed SHA). |
| `reference_coverage` | **pass** | viewpoint_coverage.json: every exterior face has at least one current photograph. NE front: Herzog 2016 01/02 (Commons), Tyler 2013 photosphere, purdue_2015_front, purdue_flowers, Street View 2017. SE end: Street View 2017 and 2019 (oblique), Commons 77510 public-domain postcard, e-Archives pbuildings 374/388/405. NW end: Street View 2009, e-Archives pbuildings 604. SW rear: Street View 2019 (SE half, all floors), Street View 2009 (NW half, F02-F03 only), e-Archives pbuildings 404/414. Roof: Esri World Imagery aerial, Mahlmann aerials, LiDAR 2018. Gaps that reduce supported points: portico side returns (only e-Archives pbuildings 601, 1937-40), NW rear wing G/F01 (trees), lobby and main stair hall (no photograph of any kind). The exterior gaps lower the supported points (W7). Because of the interior gaps, the lobby and the stair hall are judged on plausibility and labelling, with no deduction for the gap itself. Neither gap blocks the review. |
| `no_unresolved_material_discrepancy` | **fail** | Material exterior mismatches remain unresolved in r01 (modular/AGENTS.md: a known wrong window pattern or other material exterior mismatch must be corrected): (1) both end faces have 5 bays instead of 6 on every floor and lack the twin G entrance, the brick outer bays and the 4-bay limestone frontispiece (Commons 77510, e-Archives pbuildings 374/388/405/604, Street View 2009/2017/2019); (2) both front pavilions have a G door where the references show a window, brick where the references show limestone between the pilasters at F01-F02, and no F01 window hoods (e-Archives debris 25666, Street View 2017, purdue_flowers); (3) the rear wing bay next to each stair bay is blank at G and F01 where Street View 2019 shows windows; (4) the rear central projection has no attic windows, F03 windows shorter than F02 and cream spandrels where Street View 2019 shows 3 attic windows in the frieze above F03, equal F02/F03 windows and red-brown spandrel panels. The modeler's own discrepancy_checklist.md rows 24-28 are still open. |
| `reopen` | **pass** | fresh_open_check_review_r01.json: the copy opens in Blender 5.2.3 LTS in a fresh process; scene, collection Asset_hovde_hall and root AssetRoot_hovde_hall present; root transform is identity; 500 objects, 492 meshes; every review render job re-opened the same copy without errors. |
| `collection` | **pass** | fresh_open_check_review_r01.json: collection_present true, root_present true (AssetRoot_hovde_hall), root_is_identity true; sp_render-style renders with --collection Asset_hovde_hall frame the whole building (cache views o_front, o_rear, o_end_se, o_end_nw, o_roof). |
| `portability` | **pass** | fresh_open_check_review_r01.json: linked_libraries [] and external_images [] (all textures packed or procedural); objects_without_material []. |
| `no_footprint_regression` | **pass** | Horizontal section of HOVD2_Facade_Walls at z 3.2 m (cache an_fp.txt) against the Purdue GIS footprint (research/second_pass/buildings/hovde_hall/sources/purdue_footprint.json): model 1433.5 m2 vs GIS 1463.6 m2, symmetric difference 46.7 m2 (3.2 %), Hausdorff 2.38 m (at the portico/stair front, v 12.48 vs 13.61). Model bounds u -15.59..54.55, v -11.10..12.48 against GIS u -15.72..54.66, v -11.07..13.61. LiDAR p50/p99 roof heights 17.19/19.36 m against model deck 17.3 m and ridge 19.5 m. |

## Notes for the modeler (not scored)

1. **Matched cameras.** The viewpoint-log cameras for the three Street View captures (m_rear2019, m_nw2009 and m_se2017) do not reproduce the photographs. The building is much smaller in the render than in the photograph, and the azimuth is off by varying amounts (sheets s05, s06, s07). The r01 comparison sheets for those views are therefore weak evidence. Refit the cameras for the next revision: move them closer and widen the horizontal field of view. Elliott Hall is not in the asset, so it does not hide the rear centre as it does in the 2019 photograph. I based those faces on crops of the photographs against my close-up renders (sheets s11 and s12, and the cache crops cited in the deductions). The matches for m_tyler2013, m_herzog01 and m_herzog02 are close.
2. **Dossier statements I did not follow**, because the current photographs contradict them:
   - `interior_layout.md` line 112 describes a windowless G/F01 wall at SE rear-wing bay 4 (elevator and restrooms behind it). Street View 2019 shows a window at both floors in that bay (W4, crop `z_sv19_bay_u15_x5.jpg`).
   - The split research in `second_pass_findings.md` (lines 142-150) reads the visible rear-projection rows as F01/F02 plus 3 F03 windows with blank flanks. That reading is inconsistent with the dossier's own bridge roof height of about 7.5 m. I read the rows as F02/F03 plus 3 attic windows (perspective alignment with the wing rows; the connector top meets the F02 sill). W5 stands under either reading (see `window_counts.md`).
3. **Missing r01 views.** The modeler's interior, cutaway, glazing, plan and section views were not rendered for r01. I rendered my own: 8 interior views, 4 glazing close-ups, 2 sections and 4 plans (sheets s14 and s15).
4. **Interior estimates.** The F01 lobby (coffered ceiling, floor seal), the imperial stair hall and the office layout have no photograph or plan. They are labelled as estimates and are plausible, so they are not deducted beyond the documented fittings listed above. If the stair hall is re-planned for the bridge (interior fix 1), keep the landing above the F01 heads and the half-landings clear of the windows. The current model gets both right.

## Uncertainties

1. NW rear wing: Street View 2009 shows only the F02-F03 rows; the G/F01 rows are hidden by trees. W4 counts the NW wing as the mirror of the SE wing.
2. Portico side returns: their openings are seen only in e-Archives pbuildings 601 (1937-40); part of W7.
3. No photograph exists of the F01 lobby, the main stair hall, the offices or the corridors. These are judged on plausibility, type and era, and consistency with the exterior and the BEP.
4. The dossier (interior_layout.md line 112) explains a windowless G/F01 wall at rear-wing bay 4 by an elevator and restrooms. Street View 2019 shows windows in that bay, so I follow the photograph.
5. Rear central projection: G/F01 are behind the brick Elliott connector and are not scored. The dossier's split research (second_pass_findings.md lines 142-150) reads the visible rows as F01/F02 plus 3 F03 windows with blank flanks. I read them as F02/F03 plus 3 attic windows, because the rows align with the wing rows in perspective and the connector top meets the wing F02 sill line (window_counts.md). Under either reading, the model's upper rear rows do not match the photograph; the levels should be settled before the rebuild against the connector roof height in the LiDAR.
6. The m_se2017 camera is only approximate (azimuth off: SE end about 160 px vs 100 px in the photograph). The SE pavilion and SE end comparisons rely on crops z_sv17_x4.jpg and z_sv17_zoom.jpg, not on the full sheet s06. The m_rear2019 and m_nw2009 cameras, also taken from the modeler's viewpoint log, reproduce the azimuth only roughly and do not reproduce the scale (sheets s05 and s07). The rear and NW comparisons therefore use crops of the photographs (z_sv19_*, z_sv09_*) against close-up renders and sheets s11 and s12.
7. Trustees' Room: the pendant count differs between pada 196 (3, 1942) and pada 197 (2, 1954), so it is not deducted. Full Board meetings moved to Stewart Center around 1980, and HOVD 247 is now the Board office. The room is judged against the historic photographs that the dossier itself builds from.
8. Colour values depend on lighting. Both lightings checked (my sunlit matched view and the modeler's overcast eye_north) show the same bias, but the target values are approximate.
9. The bot/18840, bot/27769, bot/4187, uns_past_presidents_2007 and convocations accessibility records are quoted from the dossier; I did not re-fetch them. I verified the BEP and campus_db 132 pages myself.

## Review method and evidence

- **Review copy.** `cache/hovde_hall/review_r01/hovde_hall_r01_review_copy.blend`, byte-identical to the asset. It was never saved.
- **Fresh open.** [fresh_open_check_review_r01.json](fresh_open_check_review_r01.json): opens cleanly; `Asset_hovde_hall` with `AssetRoot_hovde_hall` at identity; no linked libraries or external images.
- **Renders.** 37 views of the copy were rendered through `run_blender.py` (Blender 5.2.3 LTS, CYCLES CPU, 16-24 samples, AgX view transform, OpenImageDenoise denoiser). They are in `cache/hovde_hall/review_r01/views/`, with `render_meta.json` recording the camera, settings and SHA of every view:
  - orthographic sides and roof;
  - two aerials;
  - ground-level obliques and close-ups;
  - matched views;
  - glazing close-ups;
  - cross and long sections and plans of G, F01, F02 and F03;
  - eight interior views.
- **Modeler's renders.** The 13 official r01 `sp_render` views (contact sheet `cache/hovde_hall/review_r01/zc_r01_official.jpg`) were inspected and agree with my renders.
- **Measurements on the copy** (cache text files):
  - `an_fp.txt`: footprint section against the GIS outline;
  - `an_slab.txt`: slab, landing, sill and head levels;
  - `an_win.txt` and `an_glass.txt`: openings and glazing;
  - `an_obj.txt`: object inventory;
  - `an_mat.txt` and `an_matprobe.txt`: materials;
  - `colour_probe.py`: brick and tile colour probes against the photographs.
- **References.** Every reference listed in `viewpoint_coverage.json` was opened and inspected. Purdue e-Archives images have no cleared rights. They were used for analysis only and kept in the cache; the comparison sheets made from them stay in the cache and are cited here:

| Cache sheet (`cache/hovde_hall/review_r01/`) | Archive item | My render |
| --- | --- | --- |
| `ea_pb374_vs_x_end_se.jpg` | e-Archives pbuildings 374 (SE end face, 1940s) | `x_end_se` |
| `ea_pb604_vs_x_end_nw.jpg` | e-Archives pbuildings 604 (NW end face, 1960s) | `x_end_nw` |
| `ea_d25666_vs_x_front_pav_se.jpg` | e-Archives debris 25666 (front, 1937) | `x_front_pav_se` |
| `ea_pb404_vs_x_rear_centre.jpg` | e-Archives pbuildings 404 (rear projection and Elliott bridge) | `x_rear_centre` |
| `ea_pada196_vs_i_trustees.jpg` | e-Archives pada 196 (Trustees' Room, 1942) | `i_trustees` |
| `ea_pada197_vs_i_trustees.jpg` | e-Archives pada 197 (Trustees' Room, 1954) | `i_trustees` |
| `ea_puhist784_vs_i_presidents.jpg` | e-Archives puhistphot 784 (President's office, 1965) | `i_presidents` |

## Sheets in this folder

All are JPEG, 2 MB or less.

- [`s01_herzog02_vs_m_herzog02.jpg`](sheets/s01_herzog02_vs_m_herzog02.jpg) (reference | render, 354 KB)
- [`s02_aerial_vs_o_roof.jpg`](sheets/s02_aerial_vs_o_roof.jpg) (reference | render, 159 KB)
- [`s03_commons77510_vs_o_end_se.jpg`](sheets/s03_commons77510_vs_o_end_se.jpg) (reference | render, 270 KB)
- [`s04_commons77510_vs_m_77510.jpg`](sheets/s04_commons77510_vs_m_77510.jpg) (reference | render, 248 KB)
- [`s05_sv2019_vs_m_rear2019.jpg`](sheets/s05_sv2019_vs_m_rear2019.jpg) (reference | render, 192 KB)
- [`s06_sv2017_vs_m_se2017.jpg`](sheets/s06_sv2017_vs_m_se2017.jpg) (reference | render, 157 KB)
- [`s07_sv2009_vs_m_nw2009.jpg`](sheets/s07_sv2009_vs_m_nw2009.jpg) (reference | render, 120 KB)
- [`s08_tyler2013_vs_m_tyler2013.jpg`](sheets/s08_tyler2013_vs_m_tyler2013.jpg) (reference | render, 197 KB)
- [`s09_herzog01_vs_m_herzog01.jpg`](sheets/s09_herzog01_vs_m_herzog01.jpg) (reference | render, 336 KB)
- [`s10_purdue2015_vs_o_front.jpg`](sheets/s10_purdue2015_vs_o_front.jpg) (reference | render, 300 KB)
- [`s11_sv2019crop_vs_rear_centre.jpg`](sheets/s11_sv2019crop_vs_rear_centre.jpg) (reference | render, 73 KB)
- [`s12_sv2019crop_vs_rear_wing.jpg`](sheets/s12_sv2019crop_vs_rear_wing.jpg) (reference | render, 84 KB)
- [`s13_oep200_2026_vs_i_presidents.jpg`](sheets/s13_oep200_2026_vs_i_presidents.jpg) (reference | render, 105 KB)
- [`s14_interior_views_contact.jpg`](sheets/s14_interior_views_contact.jpg) (render only, 172 KB)
- [`s15_glazing_cutaway_contact.jpg`](sheets/s15_glazing_cutaway_contact.jpg) (render only, 271 KB)
