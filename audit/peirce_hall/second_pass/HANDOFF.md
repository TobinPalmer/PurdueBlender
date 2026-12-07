# Peirce Hall (peirce_hall): second-pass HANDOFF (Rossen)

Mode: **exterior-only** (brief 1.6). Branch at finish: `rossen/second-pass-peirce_hall`.
Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c. Agent: f05851aa-65bf-4ccf-b2d4-6438faf01e90.

## State
- Base (first pass, 8.8): sha256 2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509, exact copy in
  `cache/peirce_hall/assets/r00_baseline_2bdd1fd2981f.blend`.
- r01 (final pre-review build, 2026-12-07 ~04:21 EST): sha256 1f8f8df68c1f36a989fc154d6039ddd0dbb7b9d32c26b06b1402cb51b2c35992
  (`cache/peirce_hall/assets/r01_1f8f8df68c1f.blend`), fresh-open check clean (`r01/fresh_open_r01.json`), 0 objects
  below grade (`r01/below_grade_r01.json`). Commit 4cd3d2e. The earlier r01 build 9e3499b14f05 (commit aa3b6a7) is
  superseded and was never reviewed (see change_log.md).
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
r01 renders (`r01/views/`, `r01/sp/`, `r01/comparisons/`) from the background job, commit them, then a fresh primary
review in `review_r01/` (reviewer prompt per brief section 10). `below_grade_query.py` in `tools/` checks for
objects whose bbox dips below z 0 (sp_render puts its ground at the bbox minimum).
