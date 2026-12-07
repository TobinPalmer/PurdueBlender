# HANDOFF: american_railway_building (Rossen second pass, exterior-only)

Updated: 2026-12-07 ~11:20Z. r01 is committed in 072a734, and its primary review is running. Read `audit/second_pass_rossen_next30/AGENT_BRIEF.md` first.

## State

- **Phase:** in_review.
  - Current revision: r01. Asset SHA-256 `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c`.
  - Cache copy: `cache/american_railway_building/assets/r01_fbd1abc7cfc2.blend`.
  - Commit: 072a734.
- **Primary review r01:** started about 11:12Z. Reviewer conversation `7c7f1247-8bdb-4b00-8523-7aa7d4d563e6`; review folder `review_r01/`. Do not change the asset or the r01 renders until it returns.
- **Baseline cache copy:** `cache/american_railway_building/assets/r00_baseline_27999a009409.blend` (first pass, graded 8.5).
- **r01 folder** `r01/` contains:
  - the 13 official views
  - `change_log.md`, including the S03 camera refit note
  - `fresh_open_check.json`, `build_summary.json`, `render_meta.json`
  - `comparisons/`
  - Matched renders and close-ups are in `cache/american_railway_building/dev/r01_final/`, outside git.
- **Research:**
  - `reference_index.json`, `coverage_matrix.md`, `discrepancy_checklist.md`, `lidar_stats.json`
  - `viewpoint_log.json`: V03 is the S03 camera, v2 fit.
  - `research_s03_fit.json` is v2: SW and SE points, rms 3.04 px. The v1 SW-only fit is kept as `research_s03_fit_v1.json`.
  - `research_spoint02_fit.json`
  - Dossier addendum in `research/second_pass/buildings/american_railway_building/README.md`.
- **interior_status:** provisional `partial` (from r00). Re-check it with cutaways at the end.

## r02 work in progress (builder only; the asset is untouched)

- The builder now says `REV = "r02"`.
- `ARB_OUT` / `ARB_SUMMARY` env overrides let dev builds go to the cache. A dev build makes no cache asset copy. Use `dev_batch.py <tag> --out <cache path>.blend` while a review is running.
- Candidate brick change, dev tag r02a:
  - The brick Color output now carries a per-unit random value. A ramp maps it to 4 unit classes: dark purple-brown, dark red, red and light red-orange.
  - The r01 mean albedo is kept.
  - The bump is inverted, so joints are recessed.
  - Check the S03 colour ratios against r01 (1.00-1.10) before adopting it.

## Builder

- `modular/buildings/second_pass/build_american_railway_building_second_pass.py`, frozen per revision as `..._second_pass_rNN.py`. It:
  - starts from the baseline cache copy (SHA check)
  - deletes the 402 first-pass exterior objects and keeps the 291 interior objects
  - removes the foliage library
  - rebuilds the exterior (RAILX_* objects)
  - writes the asset plus a cache copy `assets/rNN_<sha12>.blend`
- **Building frame:** origin O = (-0.478138, -0.657878), rot z 39.37 deg.
  - Corners: A = (+L/2, +W/2), B = (+L/2, -W/2), C = (-L/2, -W/2), D = (-L/2, +W/2), with L 15.855, W 8.282.
  - u per face: SE from C, NW from A, SW from D, NE from B.

## Tools

The tools are in `tools/`. Run them from the working copy, starting with `Set-Location <WC>;`.

- `dev_batch.py <tag> [--out <path>] [--views a,b|none]`: build, fresh-open check, S03 matched render, crops and a colour check, into `cache/.../dev/<tag>`.
- `package_rev.py rNN [--prev rMM]`:
  - copies the builder
  - renders the official 13 views (sp_render) into `rNN/`
  - puts matched renders into `cache/.../dev/rNN_final`
  - writes comparison JPEGs into `rNN/comparisons/`
  - writes `render_meta.json`
  - It uses the v2 S03 camera.
- `s03_refresh.py rNN`: re-renders S03 only, plus its 4 comparisons.
- Other tools: `render_matched.py`, `crop_compare.py`, `compare_sheets.py`, `fit_s03.py`, `fit_s03b.py`, `fit_spoint02.py`.
- Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building american_railway_building -m "..."`

## Next steps

1. When review_r01 returns:
   - Verify `result.json`: the SHA, and that the score equals the sum of the awards.
   - Commit it and add it to the status.json reviews.
2. Fix every supported finding in r02:
   - Set `REV` to r02 (already done).
   - Run a dev build at the canonical path, then `package_rev.py r02 --prev r01`.
   - Write the change log, update status.json, commit.
   - Get a fresh primary review.
3. When a primary review reaches 9.5 with every gate passing, run a confirmation review (`review_rNN_confirm/`), then follow brief 1.2.
4. Finish:
   - Restore the best confirmed asset byte-for-byte.
   - Interior cutaways.
   - README, TODO_handoff, status.json done fields.
   - Send the DONE message.

## Open findings

None yet; review_r01 is pending. Known minor differences, from my own S03 check:
- The stoop reads thin, because the ground is flat at z 0.
- The interior seen through the SW arch is brighter than in the photo.
- The brick unit contrast is lower than in the photo.
- The fixtures are generic.
