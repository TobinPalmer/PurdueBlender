# lawson_hall: pending shell work

Written by the lawson_hall agent (conversation fb59ef2e-8bc2-491e-aef0-28f4f892c1a6).
Gates: 06:28-06:47Z, 06:55Z, and again at ~09:23Z (right after a context compaction). GATED was sent each time.
Run every command from `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30`.

## Committed so far (from .git/logs/HEAD)

- 08:09Z `lawson_hall baseline: fresh-open check, 13-view Cycles baseline renders, contact sheet, provisional interior status, research tools`
- 08:31Z `lawson_hall research: reference snapshots (Purdue News 2006, CS building updates, W23 crops, Flickr comparison copy) and research batch tools`

## Probably uncommitted (written after 08:31Z)

- `research/second_pass/buildings/lawson_hall/{facade_schedule.md, coverage_matrix.md, discrepancy_checklist.md, viewpoint_log.json}` and the second-pass section of `README.md`
- `audit/lawson_hall/second_pass/reference_index.json`, this file

## Commands needed once the shell returns, in order

1. Commit the research docs (this also pulls origin/master):
   `python audit/second_pass_rossen_next30/tools/git_sync.py --building lawson_hall -m "lawson_hall research: facade schedule, coverage matrix, viewpoint log, discrepancy checklist, reference index, dossier second-pass update"`
2. One batched listing of my audit, research and cache folders (to recover file names after the compaction), plus the
   base-asset object table from `tools/deep_inspect.py` if the earlier JSON is not found.
3. Write and run the r01 builder (`modular/buildings/second_pass/build_lawson_hall_second_pass.py` plus `_r01.py`):
   start from the base asset (SHA 7a190341...), keep every interior object (shift slabs/partitions up per floor so no
   slab crosses a window row; discrepancy item 9), rebuild the exterior from `facade_schedule.md`, reset
   `scene.render.filepath` to `//`, save compressed to `modular/buildings/lawson_hall.blend`.
4. Fresh-open check, cache copy `cache/lawson_hall/assets/r01_<sha12>.blend`, 13-view render set into
   `audit/lawson_hall/second_pass/r01/renders` (absolute path), close-ups, matched comparisons, before/after sheet.
5. change_log.md, status.json, HANDOFF.md, commit, then the primary review r01.
