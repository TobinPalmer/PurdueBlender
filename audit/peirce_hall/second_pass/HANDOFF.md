# Peirce Hall (peirce_hall): second-pass HANDOFF (Rossen)

Mode: **exterior-only** (brief 1.6). Branch at finish: `rossen/second-pass-peirce_hall`.
Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c. Agent: f05851aa-65bf-4ccf-b2d4-6438faf01e90.

## State
- Base (first pass, 8.8): sha256 2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509, exact copy in
  `cache/peirce_hall/assets/r00_baseline_2bdd1fd2981f.blend`.
- r01 built 2026-12-07 ~03:58 EST: sha256 9e3499b14f054beeb9d1ec4a39a7dc20733c9382e9a010255f0917344cfdfc39
  (`cache/peirce_hall/assets/r01_9e3499b14f05.blend`), fresh-open check clean (`r01/fresh_open_r01.json`).
- Builder: `modular/buildings/build_peirce_hall_second_pass.py` (frozen copy per revision: `build_peirce_hall_second_pass_rNN.py`).
  Run: `python audit/second_pass_rossen_next30/tools/run_blender.py --building peirce_hall -- --python <ABS builder> -- <ABS cache base> <base sha> <ABS modular/buildings/peirce_hall.blend> <ABS audit/peirce_hall/second_pass/rNN/build_report.json>`
- Renders: `scripts/second_pass/sp_render.py` (13 standard views) + `audit/peirce_hall/second_pass/tools/render_peirce.py`
  (photo-matched `p1_match`, `sv_match`, close-ups, cutaways `--cutaway x|y|z`). Render into the cache, convert with
  `tools/to_jpeg_sheet.py`, compare with `tools/compare_sheet.py`.

## Evidence summary
See `research/second_pass/buildings/peirce_hall/second_pass_findings.md` (M/E/A labels), `coverage_matrix.md`,
`discrepancy_checklist.md`, `viewpoint_log.json`, and `audit/peirce_hall/second_pass/reference_index.json`.

## Interior
Interior: partial: first-pass interpretive interior kept (660 objects: floor plates, stairs, partitions, furniture, third-floor mural);
plates reshaped to the new outline, mural moved out of the new wall, 12 objects outside the new envelope hidden. Not reviewed (exterior-only rule of 2026-12-07).

## Next
Renders and comparisons for r01, change_log entry, then a fresh primary review in `review_r01/`.
