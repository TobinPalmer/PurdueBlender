# Peirce Hall (peirce_hall): second-pass change log

Mode: exterior-only (brief 1.6). Interior out of scope; existing interior objects kept (only the visible-defect
exception below). Base asset: first pass, sha256 `2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509`
(grade 8.8), exact copy `cache/peirce_hall/assets/r00_baseline_2bdd1fd2981f.blend`.
Evidence labels as in `research/second_pass/buildings/peirce_hall/second_pass_findings.md`
(M = measured: LiDAR / GIS; E = photo evidence; A = assumption / analogy, labelled).

## r01 (2026-12-07)

- Builder: `modular/buildings/build_peirce_hall_second_pass.py`, frozen copy `modular/buildings/build_peirce_hall_second_pass_r01.py`
  (`PEIRCE_REVISION=r01`, input = the r00 cache copy above, sha verified by the builder).
- Output: `modular/buildings/peirce_hall.blend`, sha256 `1f8f8df68c1f36a989fc154d6039ddd0dbb7b9d32c26b06b1402cb51b2c35992`,
  585,985 bytes, compressed. Cache copy `cache/peirce_hall/assets/r01_1f8f8df68c1f.blend`.
- Reports: `r01/build_report.json`, `r01/fresh_open_r01.json` (all checks true, world bounds x -19.755..19.69,
  y -12.77..12.77, z 0..12.84), `r01/below_grade_r01.json` (0 objects below grade).
- Pre-review rebuild: a first r01 build (sha `9e3499b14f05...`, committed in aa3b6a7, never reviewed) showed two
  defects in its own sp_render set: black squares at every convex coping corner (per-face coping boxes overlapping
  at the corners) and the sp_render ground plane 1.4 m below the building (the 12 hidden interior objects used
  `hide_viewport`, which drops them from the depsgraph, so after a fresh open their runtime world matrix is identity
  and their bboxes sat at the origin, z -1.375; see `r01/below_grade_r01_prereview.json`). Fixed before any review:
  coping is now one mitred ring solid; hidden interior objects use `hide_render` + eye-hide (`hide_set`). The
  label stays r01; the superseded cache copy `r01_9e3499b14f05.blend` is kept only as a record.

### Exterior changes (discrepancy checklist D1-D13)

| # | change | evidence |
|---|---|---|
| D1 | P1 bay facade moved from the north face to the **west** face: 3 groups x 3 bays per floor (group centres y 8.7, 3.2, -2.35; pitch 1.54); ground double-hung (3x2 upper lights over a single lower light), middle-row blind panels, top-row 6-over-6 | E: P1 (+ zooms in `evidence/p1/`) |
| D1 | louvred upper sash in the west ground window at y 7.16 | E: P1 ground-row zoom |
| D1 | north face rebuilt: west segment groups at x -15.0 (pitch 1.5) and -9.5 incl. the door with white louvre at x -16.5; east segment groups at x 9.5 and 15.3 | E: PS-SIGN (west segment), SC-SV (east segment) |
| D1 | east face: groups at y 8.7, 3.2, -2.35 with real middle-row windows (3x3 / 3x3) | E: SC-SV (north group); A: middle and south groups by analogy |
| D2 | unsupported north canopy entrance and steps removed | no source for them |
| D3 | connector / party-wall zone kept blank; no windows on faces without evidence | M: GIS + LiDAR |
| D4 | SW low zone rebuilt as a one-storey enclosure (deck 3.10, south wall 3.38 + coping to 3.50), grey horizontal-louvre screen (x -19.60, y -11.52..-7.60, to 2.45 m), pale pier, SW brick pier, black steel fence with braced gate | M: LiDAR 3.1 / 3.5 m; E: P1 low-zone zoom |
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
