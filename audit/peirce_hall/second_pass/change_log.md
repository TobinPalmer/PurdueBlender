# Peirce Hall (peirce_hall): second-pass change log

Mode: exterior-only (brief 1.6). Interior out of scope; existing interior objects kept (only the visible-defect
exception below). Base asset: first pass, sha256 `2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509`
(grade 8.8), exact copy `cache/peirce_hall/assets/r00_baseline_2bdd1fd2981f.blend`.
Evidence labels as in `research/second_pass/buildings/peirce_hall/second_pass_findings.md`
(M = measured: LiDAR / GIS; E = photo evidence; A = assumption / analogy, labelled).

## r01 (2026-12-07)

- Builder: `modular/buildings/build_peirce_hall_second_pass.py`, frozen copy `modular/buildings/build_peirce_hall_second_pass_r01.py`
  (`PEIRCE_REVISION=r01`, input = the r00 cache copy above, sha verified by the builder).
- Output: `modular/buildings/peirce_hall.blend`, sha256 `d629e82487eec929199e1f2e163357e7b7ba798dc31f47d08541ee2d5bd50b7e`,
  585,276 bytes, compressed. Cache copy `cache/peirce_hall/assets/r01_d629e82487ee.blend`.
- Reports: `r01/build_report.json`, `r01/fresh_open_r01.json` (all checks true, world bounds x -19.755..19.69,
  y -12.77..12.77, z 0..12.84), `r01/below_grade_r01.json` (0 objects below grade), `r01/coplanar_r01.json`
  (18 exterior hits left, all invisible: downward faces at z 0, roof-unit bottoms on the membrane, screen post tops
  buried under the fascia).
- Pre-review rebuild: a first r01 build (sha `9e3499b14f05...`, committed in aa3b6a7, never reviewed) showed two
  defects in its own sp_render set: black squares at every convex coping corner (per-face coping boxes overlapping
  at the corners) and the sp_render ground plane 1.4 m below the building (the 12 hidden interior objects used
  `hide_viewport`, which drops them from the depsgraph, so after a fresh open their runtime world matrix is identity
  and their bboxes sat at the origin, z -1.375; see `r01/below_grade_r01_prereview.json`). Fixed before any review:
  coping is now one mitred ring solid; hidden interior objects use `hide_render` + eye-hide (`hide_set`). The
  label stays r01; the superseded cache copy `r01_9e3499b14f05.blend` is kept only as a record.
- Pre-review rebuild 2: the second build (sha `1f8f8df68c1f...`, committed in 4cd3d2e, never reviewed) still showed
  black patches in its renders (a black slab in the low-zone close-up, black squares at the screen post/rail
  junctions). A new check, `tools/coplanar_check.py` (exports every face, finds same-facing coincident faces: they
  render black in Cycles), found 2,431 exterior hits. Fixed before any review:
  - low enclosure: south wall now starts at the jog wall (x -18.45), SW pier and jog wall stop under their coping
    (3.38), new jog coping piece, pale pier 2 cm above the deck (3.12);
  - windows: head and bottom rail sit between the jambs (no overlapping corner boxes), horizontal muntins 3 mm
    shallower than the vertical ones, glass at 0.142 m (inside the lower-sash members instead of on their face);
    door head between its jambs;
  - base band: x-axis faces run 3 cm past convex corners (closed corner), and stop at the other wall's face at
    concave corners (the ends were buried in the walls);
  - louvre screen (P1 low-zone zoom: light grey, fills the opening up to the fascia): light-grey material,
    overlapping blades (pitch 0.10, rise 0.12) up to 2.77 m, top rail 2.74-2.80 recessed from the post faces,
    grey back plate (r01 had open dark slats to 2.45 m and a 0.28 m black band under the fascia).
  Result: 18 exterior hits, all invisible (see Reports). The label stays r01; superseded cache copies
  `r01_1f8f8df68c1f.blend` and `r01_068e46112be8.blend` (an intermediate build that still had the frame-corner
  hits) are kept only as records.
- `tools/render_peirce.py` now uses the Standard view transform, as sp_render does. The brick albedo comes from P1
  sRGB samples, so Standard is the faithful inverse; AgX shifted the brick toward pink-brown.

### Exterior changes (discrepancy checklist D1-D13)

| # | change | evidence |
|---|---|---|
| D1 | P1 bay facade moved from the north face to the **west** face: 3 groups x 3 bays per floor (group centres y 8.7, 3.2, -2.35; pitch 1.54); ground double-hung (3x2 upper lights over a single lower light), middle-row blind panels, top-row 6-over-6 | E: P1 (+ zooms in `evidence/p1/`) |
| D1 | louvred upper sash in the west ground window at y 7.16 | E: P1 ground-row zoom |
| D1 | north face rebuilt: west segment groups at x -15.0 (pitch 1.5) and -9.5 incl. the door with white louvre at x -16.5; east segment groups at x 9.5 and 15.3 | E: PS-SIGN (west segment), SC-SV (east segment) |
| D1 | east face: groups at y 8.7, 3.2, -2.35 with real middle-row windows (3x3 / 3x3) | E: SC-SV (north group); A: middle and south groups by analogy |
| D2 | unsupported north canopy entrance and steps removed | no source for them |
| D3 | connector / party-wall zone kept blank; no windows on faces without evidence | M: GIS + LiDAR |
| D4 | SW low zone rebuilt as a one-storey enclosure (deck 3.10, south wall 3.38 + coping to 3.50), grey horizontal-louvre screen (x -19.60, y -11.52..-7.60, overlapping light-grey blades to 2.77 m, top rail under the fascia at 2.80, grey back plate), pale pier, SW brick pier, black steel fence with braced gate | M: LiDAR 3.1 / 3.5 m; E: P1 low-zone zoom |
| D4 | main south wall, projection and wing modelled as separate faces rising above the low zone (blind + top rows only) | M: GIS + LiDAR; AER/A: bay positions |
| D5 | roof slab top 10.81, limestone coping 11.15-11.40 (one mitred ring, 4 cm proud) | M: LiDAR |
| D6 | roof units at the LiDAR max-z cells: AHU box + fan to 12.30 / 12.84, small unit to 11.55, stack to 12.65 | M: LiDAR; AER |
| D7 | new window types per row (white frames, muntins, sills, reveals, blinds at pseudo-random heights) | E: P1 |
| D8 | first-pass belt courses removed; pale base band 0-0.62 m (cut at openings) and coping kept | E: P1 |
| D9 | new `Peirce2 ...` exterior materials (procedural world-UV brick from the P1 colour samples, limestone, white frames, glass, blinds, membrane, metals, concrete); interior materials untouched | E: P1 colour samples |
| D13 | `scene.render.filepath` was Tobin's absolute path (`C:\Users\Tobin\Documents\Blender\PurdueMap\audit\peirce_hall\peirce_exterior.png`, a render setting, not an image datablock): reset to `//` | portability |
| - | notch low element (concrete, x 6..12, y -9.5..-7.25, 0.88 m) | M: LiDAR |
| - | notch north wall windows at x 6.2, 7.8, 9.4, 11.0, 14.0, 15.65, 17.3 | AER |

D12 (PSYC-V2 photo reinterpretation) is a dossier note only. D14 (east areaway) is terrain outside the asset: not modelled.

### Interior items touched (visible-defect exception, brief 1.6)

Interior objects are kept. Only the following were changed because they would otherwise show outside or through
the new envelope:

1. **Floor plates (3)** `Interior floor ... GIS footprint` at z 0.35, 3.95, 7.65: reshaped to the new inner outline
   (inset 0.38 m, 2 cm into the walls). The full-footprint plates floated over the low zone and crossed the new walls (D11).
2. **Third-floor mural (16 objects** `Third-floor mural*`): moved +0.45 m north, out of the new 0.40 m notch north
   wall; the top-row blinds in front of it (notch north wall, x 4.4-11.8) are closed (D10).
3. **Hidden (not deleted), 12 objects**, `hide_render` + eye-hide, custom property `peirce2_hidden_reason`:
   `Interior 1/2/3 storage cabinet 3`, `Interior 1/2/3 west room partition -10.8`,
   `Interior 1/2/3 west room partition -7.0`, `Interior 1/2/3 west spine west partition`
   (they would stick out of the second-pass envelope).

### Assumptions (labelled A in the findings)

- East middle and south groups and the wing / projection / main-south bay positions have no clear photo; they follow
  the photographed groups' rhythm and the aerial bay positions (coverage_matrix.md lists the gap).
- Blind heights are pseudo-random (stable hash), as in P1, except the closed blinds in front of the mural.

## r02 (2026-12-07)

- Builder: `modular/buildings/build_peirce_hall_second_pass.py` with `PEIRCE_REVISION=r02`, frozen copy
  `modular/buildings/build_peirce_hall_second_pass_r02.py` (same bytes); input = the r00 cache copy (sha verified).
- Output: `modular/buildings/peirce_hall.blend`, sha256 `890e3d134ba25f179001c421b709718614a9809d6f46ab7f60e6bbcb40e0f639`,
  595,310 bytes. Cache copy `cache/peirce_hall/assets/r02_890e3d134ba2.blend` (sha re-checked after the copy).
- Reports, all run on that sha after the last save:
  - `r02/build_report.json`: 687 objects; openings N 36, E 27, NotchN 21, WingE 3, WingS 0, WingW 2, ProjS 0,
    ProjW 0, MainS 6, W 27; `mural_x_range` 4.5..11.7.
  - `r02/fresh_open_r02.json`: scene, collection and root present, root identity, no linked libraries, no external
    images, no objects without material; bounds x -19.755..19.69, y -12.75..12.77, z 0..12.84.
  - `r02/below_grade_r02.json`: 0 objects below grade.
  - `r02/coplanar_r02.json`: 21 exterior hits. 18 are downward faces at z 0 or on the membrane at z 10.81
    (enclosure, unit, curb and duct bottoms). 3 are upward louvre-screen rail caps at z 2.80, 0.006-0.011 m2 each,
    same material on both sides. None is expected to be visible; the r02 renders are the check.

### Changes against the r01 review (`review_r01/result.json` findings F0-F8)

| r01 finding | r02 change | evidence |
|---|---|---|
| F0 (gate): north face east segment, middle row blind | 6 glazed middle-row windows (east-face middle type) at x 7.96, 9.50, 11.04, 13.76, 15.30, 16.84; sill 3.85, head 6.60. The sill is 3.85 rather than 3.70 so that the lower rail sits above the 3.95 floor plate seen through the glass | E: SC-SV |
| F1: brick reads muted | mortar Size 0.0095 -> 0.005 (the Blender joint is 2x Size: mortar area about 34% -> 19%); brick C1 (0.355, 0.090, 0.053), C2 (0.413, 0.108, 0.064); mortar darker and warmer (0.32, 0.29, 0.25), all linear. Predicted wall average linear (0.35, 0.125, 0.088) = sRGB about (160, 100, 85): an estimate until the render patch check | E: P1 colour samples (163, 97, 83) / (171, 103, 82) |
| F2: wing south face is a party wall | WingS: plain brick, no openings, no base band | M: LiDAR, CL50 roof at 11.03 continues south of y -12.7 |
| F3: notch / main-south bay positions | NotchN 4-bay group x 5.39, 6.93, 8.47, 10.01 (ground / blind / top); 3-bay group x 13.93, 15.47, 17.01 with glazed middle row; MainS 3 bays x -15.97, -14.37, -12.77 (pitch 1.6; blind / top) | AER (CL50 crop, lean factor about 0.24) + LiDAR edges |
| F4: roof equipment | new south unit (x -14.1..-12.6, y 3.6..5.6, 1.4 m on a curb) and duct (x -13.75..-12.95, y 5.55..8.25) completing the N-S run along x about -13; stack replaced by a fan (curb, housing x -11.25..-10.25, y -3.1..-2.1, hood r 0.55 at (-10.75, -2.6), top roof + 2.0); pipe y -6.58..-3.15 on 2 supports; small vent at (5.25, 0.45), 0.75 m | M: LiDAR max-z cells; AER |
| F5: projection height | projection walls to 10.85, low coping 10.85-11.00, projection roof top 10.90; main south parapet and high coping continue behind the projection along y -7 (main outline `OUTER_MAIN`) | M: LiDAR profiles (edge 10.98-11.00, inner 10.90-10.93, parapet 11.2-11.3) |
| F6: membrane too light and cool | membrane linear (0.155, 0.150, 0.127) = sRGB about (110, 108, 100) | AER sample (107, 107, 99) |
| F7: north door, NW corner | door 1.10 x 2.05 with a 0.10 white surround, white upper panel 0.95..1.95 with louvre strips 1.25..1.85, dark lower panel 0..0.95; NW group moved 0.15 m west (bays x -16.65, -15.15, -13.65; corner to door 3.0 m) | E: PS-SIGN crop, scale from brick courses (estimate, about +-0.1 m) |
| F8: projection south face | ProjS and ProjW: no openings, new material `Peirce2 pale panel` (0.58, 0.56, 0.51). An inference: the aerial shows a uniform pale band without window marks on the upper face; the lower face is hidden by trees. The material (pale cladding or louvre) is unresolved | AER (inference); RESEARCH REQUEST 1 open |

### Other r02 notes

- Closed blinds: NotchN top-row windows that overlap the interior mural's x-range (now computed from the mural
  object bboxes at build time, 4.5..11.7, +-0.10 m) get closed blinds. In r01 the range was fixed at 4.4..11.8.
  Visible-defect rule: the mural panels would otherwise show through the glass.
- LiDAR frame: the clip reads about +0.5 m east of the GIS frame (the E and WingE copings appear 0.2-1.0 m outside
  the modelled faces). The GIS outline is kept; the heights are used as measured.
- Interior: unchanged from r01 (3 plates reshaped, 16 mural objects +0.45 m, 12 hidden). The interior plates still
  use the full outline.
- Evidence questions after the split (brief 1.7): RESEARCH REQUESTs 1-8 sent to the research lead
  (5b8a379c-8252-4d61-a570-880af650deb5); it answered RESEARCH READY bd134184 (gaps G1-G9).

### Remaining uncertainties (r02)

- ProjS / ProjW finish and openings; MainS middle row (aerial only).
- East middle and south groups, north centre-west group, WingE / WingW and the notch faces: aerial or analogy only.
- Brick wall average and membrane colour are predictions until the r02 render patch checks.

### r02 pre-review rebuild 2 (2026-12-08; this is the asset sent to review)

- Same builder file and base; builder edits in commits f90488b3, 1dfa74e6 and 964ff68d. The frozen copy
  `modular/buildings/build_peirce_hall_second_pass_r02.py` was re-copied from the live builder (both sha256
  `f3ce12c2f93ca66f29c1041bacd52069cb19bdf536adc8c55f0f4ad8fa43ed85`).
- Output `modular/buildings/peirce_hall.blend`, sha256 `86275803271da366792a4215e2e6912135b1f4c3dca27dad23408c276ea68d3c`,
  611,970 bytes. Cache copy `cache/peirce_hall/assets/r02_86275803271d.blend` (sha re-checked). The first r02 build
  (890e3d13...) is superseded and was never reviewed; its bytes stay in commit d22e74ea and in the cache copy.
- Reports, all run on 86275803 after the last save:
  - `r02/fresh_open_r02.json`: sha matches; scene, collection and root present, root identity; 687 objects; no linked
    libraries, no external images, no objects without material; bounds x -19.755..19.69, y -12.75..12.77, z 0..12.84.
  - `r02/below_grade_r02.json`: 0. `r02/build_report.json`: openings N 36, E 27, NotchN 21, WingE 9, WingS 0, WingW 2,
    ProjS 0, ProjW 0, MainS 6, W 27.
  - `r02/coplanar_r02.json`: 6 hits, each 0.007 m2 or less, all on the low-enclosure louvre screen (4 downward faces at
    z 0, 2 upward rail caps at z 2.80, same material on both sides). Not seen in the r02 renders.
- Renders (one main-lane job, `tools/render_set.py`, sha checked inside the job): `r02/views/` (15 render_peirce views),
  `r02/sp/` (official sp_render set), `r02/comparisons/` (reference | render sheets and r01 | r02 before/after sheets).

| change | detail | evidence |
|---|---|---|
| WingE east face (D22) | 3 bays at y -7.75, -9.30, -10.85; middle and top rows glazed (IGIO13), ground row by analogy (A); openings 3 -> 9 | E: 2013 east-lean ortho, `sources/evidence_2013_east_face_and_winge_annotated.jpg` |
| NW roof chain (RESEARCH ANSWER 9, fdef89e3) | three curbed units along x -14.45..-13.00, no duct. North: curb y 8.3-10.0, hood base y 8.4-9.9 to roof + 0.55, stem r 0.45 to 12.30, cap r 0.72 12.30-12.55, motor dome r 0.30 to 12.84 (LiDAR top). Middle: unit y 6.1-7.8 to 11.90 (estimate). South: unit y 3.6-5.6 to roof + 1.50 | M: LiDAR max-z cells (cells sit about 0.5 m east of GIS); 2018 nadir, 2023 south-lean and 2013 leaf-off orthos registered to the coping edges, `sources/evidence_roof_units_2018_2013_registered.jpg` |
| NE roof unit | box x 3.4-4.6, y 8.4-10.0, top 11.55 (LiDAR) on a curb; low white hood x 3.5-4.5, y 7.4-8.3, top 11.40 (estimate); vent mast at (3.48, 9.92), r 0.05, 11.50-12.15 (estimate) | same |
| fan, pipe, vent | fan at (-10.9, -2.8): 1.4 m curb, 1.2 m housing, hood r 0.62 to 12.65 (LiDAR). Pipe along x -10.9 on two stands, over the main-south coping at 11.46-11.58 and down the wall face to the 3.11 m low roof (the drop is an estimate). White vent x 5.5-6.1, y -0.2..0.4, top 11.60 | same |
| roof unit material | `Peirce2 unit light grey` linear (0.60, 0.61, 0.61), roughness 0.4, metallic 0.3 | AER: units read near-white |
| brick and mortar | brick C1 (0.355, 0.082, 0.050), C2 (0.413, 0.099, 0.061); mortar (0.52, 0.36, 0.28); mortar Size 0.0042 (joints about 16 % of the wall) | E: P1-ORIG 1200 px, research answer 5 |
| limestone, pale base | limestone (0.59, 0.45, 0.37); separate pale base (0.60, 0.57, 0.485) | E: P1-ORIG coping (205, 185, 175), base band (206, 202, 190) |

Colour method and check:
- Prediction: the r01 p1_match render over the r01 wall albedo gives a lighting factor E = (1.04, 1.053, 1.096) per
  channel (`tools/predict_p1_colours.py`, `r02/colour_prediction_r01_basis.json`). Brick G and B were lowered so that the
  predicted render falls inside the P1-ORIG range.
- Check on the r02 p1_match render (`r02/colour_check_p1_match.json`, fixed wall boxes): mean of sRGB pixels
  (168.1, 102.3, 88.0), inside the target (R 161-173, G 97-103, B 82-88); sRGB of the linear mean (168.1, 102.7, 88.5),
  B 0.5 above the range. The target is an estimate taken from photo pixels. Not tuned further.
- `r02/comparisons/p1_orig_vs_p1_match.jpg` is the matched-view comparison (3-3-3 grouping, blind middle row, pale base).

Other:
- `tools/render_peirce.py`: photo-size fallback (P1 478 x 310, SC-SV 1280 x 720, from the r01 meta) when another
  building's source photo is missing from the sparse checkout. `tools/post_render.py` reads such files from git HEAD.

### Remaining uncertainties (r02 as reviewed)

- ProjS / ProjW finish and openings (aerial inference); MainS middle row (aerial only).
- East middle and south groups, the north centre-west group, WingW, the notch faces and the WingE ground row: aerial or
  analogy only.
- Roof unit heights other than the LiDAR tops (middle NW unit, NE hood and mast, pipe drop) are estimates.
