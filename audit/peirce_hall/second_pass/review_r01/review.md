# Peirce Hall (`peirce_hall`) r01: independent second-pass visual review

| Field | Value |
| --- | --- |
| Reviewer | Independent second-pass visual review agent (primary review) |
| Review mode | exterior-only (brief 1.6): exterior scored; interior recorded as an unscored presence note |
| Asset | `modular/buildings/peirce_hall.blend` (collection `Asset_peirce_hall`, scene `Building_peirce_hall`, root `AssetRoot_peirce_hall`) |
| SHA-256 at start and at end | `d629e82487eec929199e1f2e163357e7b7ba798dc31f47d08541ee2d5bd50b7e` (585,276 bytes); unchanged, so `valid: true` |
| Scoring files | `evaluator.py` + `review_data_1..4.json` → `result.json` |

## Verdict

- **Exterior score: 8.60 / 10** (unrounded 8.6000). Below the 9.5 acceptance threshold, so **not accepted**.
- **Gate failed:** `no_unresolved_material_discrepancy`. The middle row of the north face's east segment is a known wrong window pattern. All other gates pass.
- **Interior:** not scored (exterior-only mode). Presence level: **partial**.
- `accepted: false`, `overall_accepted: false`.

| Criterion | Max | Awarded | Deducted |
| --- | ---: | ---: | ---: |
| Windows and openings | 3.0 | 2.25 | 0.75 |
| Signature architecture | 2.5 | 2.30 | 0.20 |
| Proportions, massing and roof | 2.0 | 1.85 | 0.15 |
| Materials and colour | 1.5 | 1.25 | 0.25 |
| Consistency across views | 1.0 | 0.95 | 0.05 |
| **Total** | **10.0** | **8.60** | **1.40** |

## What was done

- **Asset handling:** checked the SHA, then copied the asset to `cache/peirce_hall/review_r01/peirce_hall_review_copy.blend` (same SHA). Only that copy was rendered; no `.blend` was saved.
- **Renders:** all through `run_blender.py`, Cycles on the CPU, Standard view transform:
  - the official `sp_render.py` set (13 views, `sp/`, sheet `sheet_sp_official.jpg`);
  - 30 review renders of my own (`views/`), made with `cache/.../review_render.py`:
    - orthographic elevations;
    - eye-level obliques;
    - two roof obliques;
    - an aerial view with a 16° lean, matched to the Esri tile;
    - camera-matched views for P1, SC-SV and PS-SIGN;
    - close-ups;
    - four close-ups that look through the glazing;
    - two cutaways and two plan cuts.
- **Fresh open of the copy:** 688 objects (687 meshes plus the root), no errors. Checked:
  - `AssetRoot` has an identity matrix;
  - there are no libraries or external images;
  - the census of hidden objects.
- **LiDAR:**
  - Decoded the IndianaMap 2018 QL2 clip independently (laspy + pyproj, EPSG:2968).
  - Compared it with a heightmap of the model, 780 cells at 1 m (`cmp_lidar_vs_model_heights.jpg`).
- **Colour:**
  - Sampled matched patches of P1 and the P1-matched render (`cache colour_samples.json`).
  - Cross-checked on the official `sp/eye_west.jpg` and a close-up (`cache colour_check2.json`).
- **Modeler notes:** verified against the references rather than trusted. See `evidence.modeler_claims_verified` in `result.json`.

## References and coverage

| ID | Source | Faces covered |
| --- | --- | --- |
| P1 | `research/second_pass/buildings/peirce_hall/sources/purdue_events_facade_2022.jpg` (478x310, near-frontal) | west face; low-zone screen, gate and pier |
| PS-SIGN | `research/second_pass/buildings/psychological_sciences/sources/psych_sciences_sign_2014_original.jpg` (2448x3264, Commons CC BY-SA 3.0) | north end of the west face; west segment of the north face (oblique, largely hidden by branches) |
| SC-SV | `research/second_pass/buildings/stanley_coulter_hall/sources/streetview_northwest_context_2017.png` | north face east segment; east face north group (oblique, low resolution) |
| SC-N-FAR | `research/second_pass/buildings/stanley_coulter_hall/sources/streetview_north_{close,middle,service}_2017.png` (reviewer addition) | east face north group, part of the middle group |
| AER | Esri World Imagery exports in the CL50, SC and PSYC dossiers | roof, roof units; top-row bays of the south-facing walls (via the lean) |
| LIDAR | `research/second_pass/buildings/peirce_hall/data/lidar/in2018_29951885_12.peirce_hall_clip.laz` | all heights; party walls; notch element |
| GIS | `audit/peirce_hall/second_pass/gis_rings_local.json` | footprint |

**Searches:**
- Five Wikimedia Commons API queries and two web searches found no further public photographs of Peirce.
- The SC-N-FAR frames were found in the repository.

**Gaps that reduce points** (`viewpoint_coverage.json`):
- the east face's south group;
- the east and north-east ground rows (hidden by hedges and fence);
- the north face's west-centre group;
- the wing's east and west faces and the projection faces;
- floor-by-floor detail of the notch wall;
- P1's low resolution, which rules out checks at muntin or sill-profile level.

**Comparison sheets** (reference | render):
- `cmp_p1_vs_render.jpg`
- `cmp_pssign_vs_render.jpg`
- `cmp_scsv_vs_render.jpg`
- `cmp_scsv_zoom_ne_corner.jpg`
- `cmp_aerial_vs_render.jpg`
- `cmp_aerial_zoom_south_walls.jpg`
- `cmp_lidar_vs_model_heights.jpg`
- `evidence_sc_streetview_far_crops.jpg`

**Overview sheets:**
- `sheet_elevations.jpg`
- `sheet_views.jpg`
- `sheet_interior_presence.jpg`
- `sheet_sp_official.jpg`

## Window counts per face and floor

| Face | Floor | Reference | Reference count | Model count | Result |
| --- | --- | --- | --- | --- | --- |
| West (x -19.65) | ground | P1 | 9 (3x3; louvred upper sash at y 7.16) | 9 (louvred sash at y 7.16) | match |
| West | second | P1 | 9 blind panels (south group shorter) | 9 blind panels (south group shorter) | match |
| West | third | P1 | 9 | 9 | match |
| North, NW group (x -16.5..-13.5) | ground | PS-SIGN | door (white louvre) + 2 windows visible | door + 2 windows | match (door detail differs) |
| North, NW group | second | PS-SIGN | blind panels with sills (2 visible) | 3 blind panels | match |
| North, NW group | third | PS-SIGN | 2 visible (third out of frame) | 3 | match |
| North, west-centre group (x -11..-8) | all | none | no coverage | 3 / 3 blind / 3 | unverified (estimate) |
| North, connector zone (x -4.67..4.67) | all | GIS + LiDAR | 0 | 0 | match |
| North, east segment (x 7.2-17.3) | ground | SC-SV (hedge) | not visible | 6 | unverified |
| North, east segment | second | SC-SV | **6 real glazed windows (3+3)** | **6 blind panels** | **MISMATCH (type)** |
| North, east segment | third | SC-SV | 6 (3+3) | 6 | match |
| East (x 19.65), north group | ground | SC-SV / SC-N-FAR | hidden | 3 | unverified |
| East, north group | second | SC-SV, SC-N-FAR | 3 real tall windows | 3 real 9-over-9 | match |
| East, north group | third | SC-SV, SC-N-FAR | 3 | 3 | match |
| East, middle group | second/third | SC-N-FAR (partial) | real windows partly visible | 3 / 3 | partial match |
| East, south group | all | none | no coverage | 3 / 3 / 3 | unverified (analogy) |
| Notch north wall (y -6.5) | third | AER | 7 (4 at about 5.3-9.9; 3 framed at about 13.6-16.8) | 7 (6.2-11.0; 14.0-17.3) | count match, positions off 0.4-1.1 m |
| Notch north wall | second | AER | three-bay group: bright marks (glazing or sills) | 7 blind panels | uncertain |
| Notch north wall | ground | AER | not visible | 7 | unverified |
| Main south wall above low zone (y -7.0) | third | AER | 3 at about -16.0/-14.4/-12.8 | 3 at -16.6/-14.6/-12.6 | count match, pitch 2.0 vs about 1.6 m |
| Main south wall above low zone | second | AER | faint sill marks | 3 blind panels | plausible (low confidence) |
| Projection south (y -9.0) | second/third | AER | no windowed brick strip discernible | 2 blind + 2 top | uncertain |
| Wing east (x 3.74) | all | none | no coverage | 1 / 1 blind / 1 | unverified |
| Wing west (x -3.7) | third | none | no coverage | 1 + 1 blind | unverified |
| Wing south (y -12.7) | all | LiDAR (mass continues into CL50) | 0 expected (party wall) | 3 / 3 blind / 3 + base course | **MISMATCH (invented)** |
| Low zone, west side | ground | P1 | grey louvre screen, brick pier, pale pier, fence and gate | same | match |

## Deductions per criterion

### Windows and openings: 2.25 / 3.0

| Points | Reason | Evidence | View |
| ---: | --- | --- | --- |
| 0.30 | The middle row of the north face's east segment (x 7.2-17.3) is modelled as 6 blind recessed panels with sills. SC-SV shows 6 real tall white-framed glazed windows (3+3) of the east-face middle-row type. This is a wrong window pattern on a public face. | SC-SV; `cmp_scsv_zoom_ne_corner.jpg`; `evidence_sc_streetview_far_crops.jpg` | sv_match, el_N, ne_eye, cu_ne |
| 0.15 | The wing's south face (y -12.7) is dressed as an exterior elevation: 9 openings plus a base course. LiDAR shows the mass continuing south into the CL50 footprint at about 11.0 m, with parapet lines, so this face is a party wall. | `cmp_lidar_vs_model_heights.jpg`; the aerial (CL50 roof directly south of the wing) | el_S, se_eye, sw_eye, roof_sw |
| 0.10 | Aerial bay positions differ from the model. Notch four-bay group: about 5.3/6.8/8.4/9.9 against 6.2-11.0 in the model. Notch three-bay group: about 13.6/15.3/16.8 against 14.0-17.3, and it reads as a distinct framed type. Main south wall top row: pitch about 1.6 m against 2.0 m. | `cmp_aerial_zoom_south_walls.jpg` | aerial_lean, el_S, cu_notch |
| 0.20 | Supported points are reduced because about 45% of the modelled openings have no photo coverage (listed under gaps). | `viewpoint_coverage.json` | el_N, el_E, el_S, se_eye, cu_notch |

**What is right:**
- The west face (27 openings) matches P1 exactly. That covers:
  - group positions and pitch (1.54 m);
  - the window type of each row;
  - the louvred sash at y 7.16;
  - the shorter blind panels of the south group.
- The north-west group and the east-face north group agree with PS-SIGN and SC-SV.
- Nothing wrong shows through the glazing.

### Signature architecture: 2.30 / 2.5

| Points | Reason | Evidence | View |
| ---: | --- | --- | --- |
| 0.05 | The west-face blind-panel motif is carried round onto the north face's east segment, so that elevation reads like the west face rather than the east face's three-storey window grid. | `cmp_scsv_zoom_ne_corner.jpg` | sv_match, ne_eye |
| 0.05 | North service door (x -16.5): PS-SIGN shows a broad white surround and a white louvre or panel over roughly the upper half of the opening. The model has a thin frame and a small louvre strip over a full-height dark door. The blank corner also reads slightly narrower in the photo. | PS-SIGN full-resolution crops (`cache d_ps_n_low.jpg`, `d_ps_n_top.jpg`); `cmp_pssign_vs_render.jpg` | cu_north_door, nw_eye, pssign_a |
| 0.10 | Details on the unphotographed elevations repeat the photographed module by analogy and cannot be confirmed. | `viewpoint_coverage.json` | el_N, el_E, el_S |

**Captured well:**
- the 3-bay groups;
- blind recessed middle panels with pale sills;
- white double-hung windows with muntins;
- the louvred sash;
- the pale base course and mitred limestone coping;
- the one-storey louvre-screen enclosure with its brick pier, pale pier and braced gate;
- the blank connector zone.

### Proportions, massing and roof: 1.85 / 2.0

| Points | Reason | Evidence | View |
| ---: | --- | --- | --- |
| 0.10 | The roof equipment is incomplete. A 5-6 m long N-S rooftop element at x about -13, y 4..10.5 (1.1-1.6 m high) is missing; the aerial also shows it as a chain of units. The stack/fan sits about 1.5 m from its LiDAR peak at about (-10.5, -2.5). | `cmp_lidar_vs_model_heights.jpg`; `cmp_aerial_vs_render.jpg` | roof, roof_ne, roof_sw, aerial_lean |
| 0.05 | The south projection is solid to coping height (11.40 m); LiDAR gives its roof at 10.94 m. | cache `lidar_compare.json`, zone "projection" | roof_sw, el_S |

**What is right:**
- Across the 780 LiDAR cells the median difference is -0.03 m and the 90th-percentile absolute difference is 0.20 m.
- Heights, LiDAR vs model:
  - main roof 10.83 vs 10.81 m;
  - wing 10.86 vs 10.81 m;
  - low zone 3.13 vs 3.10 m;
  - parapets 11.25-11.38 vs 11.40 m.
- The outline is within ±0.11 m of the GIS ring.
- In the P1-matched view, floor lines, coping and base align.

### Materials and colour: 1.25 / 1.5

| Points | Reason | Evidence | View |
| ---: | --- | --- | --- |
| 0.20 | At viewing distance the wall reads muted pink-brown.<br>• P1 brick medians: (163,97,83) and (171,103,82).<br>• P1-matched render: (151,120,111) and (155,120,111), about half the red chroma.<br>• Official `sp/eye_west.jpg`: (113-119, 90-95, 85-89), R/G about 1.25 against P1's 1.55-1.6.<br>In close-up the brick units are near P1 (163,110,97), but the light, wide mortar joints desaturate the wall average. | P1 vs p1_match (`cmp_p1_vs_render.jpg`); cache `colour_samples.json`, `colour_check2.json` | p1_match, sp/eye_west, cu_west_mid, glz_w_top |
| 0.05 | The roof membrane renders light cool grey (152,155,162). The aerial shows a mid-dark warm grey (mean 107,107,99). | Esri aerial vs aerial_lean | aerial_lean, roof |

The set of materials is correct: brick, limestone, pale base and sills, white frames, glass with blinds, a grey louvre screen and black steel.

**Settings check:** every review render and sp_render use the Standard view transform, so the colour gap is not an AgX artefact.

### Consistency across views: 0.95 / 1.0

| Points | Reason | Evidence | View |
| ---: | --- | --- | --- |
| 0.05 | Fidelity is uneven. West and north-west views are close to the references, but views from the south and south-east show the wing's party face, the misplaced notch bays and assumed bays. | the review renders | el_S, se_eye, sw_eye, cu_notch |

**What was ruled out:**
- No voids, clipping, black coplanar patches or slabs across windows were found.
- The closed white blinds on the notch top row hide the mural (change_log D10). This is acceptable.

## Gates

| Gate | Result | Evidence (short) |
| --- | --- | --- |
| identity | pass | P1, PS-SIGN, SC-SV, SC-N-FAR, aerial, LiDAR and GIS all locate the same building; the P1 matched view aligns the whole west grid. |
| reference_coverage | pass | Frontal west, oblique NW and NE, aerial, LiDAR and GIS. Gaps are listed and deducted. Adequate for scoring, not for 10/10. |
| no_unresolved_material_discrepancy | **fail** | North face east segment middle row: 6 blind panels in the model against 6 glazed windows in SC-SV. modular/AGENTS.md requires a known wrong window pattern to be corrected whatever the total. The wing's south-face openings also contradict the LiDAR party wall. |
| reopen | pass | Fresh open of the review copy in Blender 5.2.3: 688 objects, no errors. |
| collection | pass | `Asset_peirce_hall` is in the scene. `AssetRoot_peirce_hall` is at identity with no parent. All 688 objects descend from the root. |
| portability | pass | No libraries, no external images, `blend_paths()` is empty. |
| no_footprint_regression | pass | Bounds x -19.755..19.69, y -12.77..12.77 lie inside the manifest bounds. The outline is within ±0.11 m of GIS. |

## Interior presence (unscored, exterior-only mode)

**Presence: partial.**

**What exists:** the first-pass interpretive interior in `Interior_Interpretive` (491 objects):
- three floor plates at z 0.35/3.95/7.65;
- room partitions, office and shared-table furniture, corridor benches, storage cabinets and door leaves;
- two stairs;
- a third-floor mural behind the closed notch top-row blinds.

**Hidden objects:** 12 interior objects are hidden with `hide_render` because they would cross the new envelope. This is recorded in the change log, as brief 1.6 allows.

**Why not complete:** there is no evidence-based layout, no `interior_layout.md` and no identified signature space.

**Through the glazing:** nothing defective is visible.

**Views:** cut_x, cut_y, plan_z1, plan_z3, glz_w_top, glz_w_ground, glz_e_mid and glz_n_top (`sheet_interior_presence.jpg`).

## Findings and required corrections

| # | Priority | Facade / feature | Problem | Required correction |
| ---: | --- | --- | --- | --- |
| 1 | high | North face, east segment (x 7.2-17.3), middle row | 6 blind recessed panels; SC-SV shows 6 real tall white-framed glazed windows (3+3) like the east-face middle row. | Replace them with real middle-row windows of the east-face type (same head and sill heights as the east middle row) at bay centres 7.96, 9.5, 11.04, 13.76, 15.3 and 16.84. Re-render the SC-SV matched view. |
| 2 | high | Brick (all facades) | The wall average reads muted pink-brown (see Materials). | Darken or tint the mortar toward the brick (or narrow the joints) and raise the brick's red chroma slightly, until the wall average in the P1-matched view is about (155-165, 95-105, 80-90). Verify with patch comparisons on the P1 match and on sp eye_west. |
| 3 | medium | Wing south face (y -12.7) | A finished elevation with 9 openings and a base course on a party wall that continues into CL50. | Make it a plain party wall (no windows, blind panels or base course), or remove the face where it abuts CL50. Document the junction. |
| 4 | medium | Notch north wall (y -6.5); main south wall above the low zone (y -7.0) | Bay positions and pitch differ from the aerial (see Windows). | Re-measure on the full-resolution aerial, registering on the wing east face, the east wall and the roof outline. Move the bays to the measured positions. Give the three-bay group its own type if its second row is glazing. Set the main south pitch to about 1.6 m. |
| 5 | medium | Roof equipment | The long N-S element is missing and the stack is about 1.5 m off. | Model the unit or duct run along x about -13 from y about 4 to 10.5 at the LiDAR heights, and move the stack/fan to about (-10.5, -2.5). |
| 6 | low | South projection roof | Solid to 11.4 m; LiDAR gives 10.94 m. | Drop the roof surface to about 10.9 m and keep the coping ring at its edges. |
| 7 | low | Roof membrane | Light cool grey. | Darken it to a mid-dark warm grey (aerial mean about 107,107,99). |
| 8 | low | North service door (x -16.5) and NW blank corner | Thin frame and a small louvre strip, where PS-SIGN shows a broad white surround and a white panel over about the upper half. | Enlarge the white louvre/panel and the surround to PS-SIGN proportions. Check the door width and the corner distance with a solved PS-SIGN camera. |
| 9 | low | Unphotographed bays: north centre-west group; east south and middle groups; east ground rows; wing east and west; projection south | Modelled by analogy. Over the projection the aerial shows no clear windowed brick strip. | Search more public sources (Purdue archives or facilities, CC-licensed photos from the CL50, PSYC and Stadium Mall sides). Keep assumptions labelled. Reconsider the projection's south face against the aerial. |

## Uncertainties

- **PS-SIGN** is heavily obscured by branches. The north-west group is confirmed only at feature level: spacing and corner distance are known to about ±0.4 m.
- **The Esri tile** is registered about 4-5 m north and 0.3-0.8 m east of the model frame, and resolves about 0.3 m. Aerial bay positions are therefore good to about ±0.5 m, and the marks in the notch three-bay group's middle row could be glazing or bright sills.
- **The projection's south face** is inconclusive on the aerial, so it was treated as a coverage gap, not as a contradiction.
- **Brick colour** depends on light and white balance. Even so, all three photos (P1 and PS-SIGN in sun, SC-SV overcast) read redder than every render.
- **The wing's south face:** LiDAR at about 1 m spacing shows continuous mass, but a narrow gap at the junction cannot be ruled out.
- **Unseen faces:** no photo shows the east ground row, the north-east ground row, the east south group, the north centre-west group or the wing and projection faces.
- **Interior:** not scored (exterior-only mode).

## What separates the score from 10

- **Windows and openings (-0.75).**
  - Glaze the 6 middle-row openings on the north face's east segment (0.30).
  - Remove the invented openings on the wing's party face (0.15).
  - Move the notch and main-south bays to the aerial positions and pitch (0.10).
  - The 0.20 coverage deduction can only be recovered with new photographic evidence for the unphotographed bays.
- **Signature architecture (-0.20).**
  - Give the north-east segment the window-grid character (0.05).
  - Match the north door's white surround and louvre panel (0.05).
  - The 0.10 coverage deduction again needs evidence.
- **Proportions, massing and roof (-0.15).**
  - Add the long N-S roof element and move the stack (0.10).
  - Lower the projection's roof to 10.9 m (0.05).
- **Materials and colour (-0.25).**
  - Match the wall's average colour to P1, mainly through the mortar contrast and brick chroma (0.20).
  - Darken the roof membrane (0.05).
- **Consistency across views (-0.05).** Fixing findings 3 and 4 removes the unevenness in views from the south and south-east.
- **Gate.** Correcting finding 1 resolves the failed `no_unresolved_material_discrepancy` gate. That is required for acceptance at any score.

If findings 1-8 were fully resolved, the only deductions left would be the 0.30 coverage-limited points. On this evidence that caps the exterior at about 9.7, and any new revision still needs a fresh review.

## Files in this folder

- **Scoring:** `result.json` (written by `evaluator.py` from `review_data_1..4.json`)
- **Coverage:** `viewpoint_coverage.json`
- **Renders:** `sp/` (the official sp_render set) and `views/` (review renders)
- **Comparison and overview sheets:** `cmp_*.jpg`, `evidence_sc_streetview_far_crops.jpg`, `sheet_*.jpg`
- **Cache:** scripts (`review_render.py`, `lidar_compare.py`, `colour_samples.py`, `colour_check2.py`, crop tools) and their outputs are in `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\review_r01\`
