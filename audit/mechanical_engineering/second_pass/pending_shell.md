# mechanical_engineering: pending shell work

> RESOLVED (2026-12-07 ~17:30Z). The shell came back at 08:34Z; every step below was run or superseded. The research docs and the reference sha fill were committed (3253527 and later); r03 is now built with `tools/build_rev.py`, which does the restore, assemble, build, fresh-open check and cache copy in one call, and rendered with `tools/render_rev.py`. The current state is in `HANDOFF.md` and `status.json`. This file is kept as a record only.

Written 2026-12-07 ~07:00Z after a second harness permission gate: a write_file into `cache\mechanical_engineering\scripts\` and a `run_command` that `cd`s into the cache both timed out at the prompt. The coordinator got the GATED notice. No retries; until SHELL RESUMED only file-tool work inside the working copy.

## Uncommitted when the gate hit

- Nothing. The last commit is 3253527 (research checkpoint). `git_sync --sync-only` at ~06:57Z: exit 0, already contains origin/master 885ff523.
- File-tool work written during the gate (all in my write set, uncommitted until the shell returns):
  - this file
  - `research/second_pass/buildings/mechanical_engineering/interior_layout.md`
  - `audit/mechanical_engineering/second_pass/coverage_matrix.md`, `discrepancy_checklist.md`, `viewpoint_log.json`, `reference_index.json` (sha256 fields filled later by `tools/fill_reference_sha.py`)
  - `audit/mechanical_engineering/second_pass/tools/fill_reference_sha.py`, `tools/ruler.py`
  - r03 driver builder draft `modular/buildings/build_mechanical_engineering_second_pass.py` (+ `_r03.py` copy once final)

## Commands once SHELL RESUMED (in order, every one from the working copy)

1. `cd C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30; python audit/second_pass_rossen_next30/tools/git_sync.py --building mechanical_engineering -m "mechanical_engineering: research docs written during the shell gate (interior layout, coverage, discrepancies, viewpoints, reference index draft)"`
2. `python -W ignore audit/mechanical_engineering/second_pass/tools/fill_reference_sha.py` (fills sha256/size in reference_index.json), then commit again.
3. Metrology of M02 with `audit/mechanical_engineering/second_pass/tools/ruler.py` (output into the cache folder, which is outside git).
4. Build r03: `python audit/second_pass_rossen_next30/tools/run_blender.py --building mechanical_engineering --timeout 1800 -- C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\modular\buildings\mechanical_engineering.blend --python modular/buildings/build_mechanical_engineering_second_pass.py`
5. Fresh-open check: `python audit/second_pass_rossen_next30/tools/run_blender.py --building mechanical_engineering -- <abs asset> --python audit/second_pass_rossen_next30/tools/fresh_open_check.py -- Asset_mechanical_engineering Building_mechanical_engineering AssetRoot_mechanical_engineering <abs>\audit\mechanical_engineering\second_pass\r03\fresh_open_r03.json`
6. Copy the asset to `cache\mechanical_engineering\assets\r03_<sha12>.blend`.
7. Quick low-res renders, then the full 13-view `sp_render.py` set with ABSOLUTE out dir `...\audit\mechanical_engineering\second_pass\r03`, plus close-ups, cutaways, interior and through-glazing views, comparisons.
8. change_log.md, status.json, HANDOFF.md; commit; primary review (review_r03).
