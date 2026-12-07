# HANDOFF: american_railway_building (Rossen second pass, exterior-only)

Updated: 2026-12-07 ~10:40Z (r01 packaged, primary review next). Read `audit/second_pass_rossen_next30/AGENT_BRIEF.md` first.

## State

- Phase: in_review. Current revision r01, asset SHA-256 `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c` (cache copy `cache/american_railway_building/assets/r01_fbd1abc7cfc2.blend`).
- Baseline cache copy: `cache/american_railway_building/assets/r00_baseline_27999a009409.blend` (first pass, graded 8.5).
- r01 folder: `r01/` (13 official views, `change_log.md`, `fresh_open_check.json`, `build_summary.json`, `render_meta.json`, `comparisons/`). Matched renders and close-ups live in `cache/american_railway_building/dev/r01_final/` (outside git).
- Research: `reference_index.json`, `coverage_matrix.md`, `viewpoint_log.json` (V03 = S03 fitted camera), `discrepancy_checklist.md`, `research_s03_fit.json`, `research_spoint02_fit.json`, `lidar_stats.json`, dossier addendum in `research/second_pass/buildings/american_railway_building/README.md`.
- interior_status provisional: `partial` (r00); re-check with cutaways at the end.

## Builder

- `modular/buildings/second_pass/build_american_railway_building_second_pass.py` (frozen per revision as `..._second_pass_rNN.py`). Starts from the baseline cache copy (SHA check), deletes the 402 first-pass exterior objects, keeps the 291 interior objects, removes the foliage library, rebuilds the exterior (RAILX_* objects) and writes the asset plus a cache copy `assets/rNN_<sha12>.blend`.
- Building frame: origin O = (-0.478138, -0.657878), rot z 39.37 deg. A = (+L/2, +W/2), B = (+L/2, -W/2), C = (-L/2, -W/2), D = (-L/2, +W/2), L 15.855, W 8.282. u per face: SE from C, NW from A, SW from D, NE from B.

## Tools (`tools/`, run from the working copy with `Set-Location <WC>;`)

- `dev_batch.py <tag> [--views a,b]`: build + fresh-open check + S03 matched render + crops + colour check into `cache/.../dev/<tag>`.
- `package_rev.py rNN [--prev rMM]`: builder copy, official 13 views (sp_render) into `rNN/`, matched renders into `cache/.../dev/rNN_final`, comparison JPEGs into `rNN/comparisons/`, `render_meta.json`.
- `render_matched.py`, `crop_compare.py`, `compare_sheets.py`, `fit_s03.py`, `fit_spoint02.py`.
- Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building american_railway_building -m "..."`

## Next steps

1. Commit r01; primary review r01 (fresh reviewer, Review mode: exterior-only (brief 1.6)) into `review_r01/`.
2. Fix findings in r02+ (package with `--prev r01`), confirmation review when a primary review reaches 9.5 with all gates passing.
3. Finish: restore the best confirmed asset byte-for-byte, interior cutaways, README, TODO_handoff, status done fields, DONE message.

## Open findings

None yet (no review).
