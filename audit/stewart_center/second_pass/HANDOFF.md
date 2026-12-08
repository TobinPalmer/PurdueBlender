# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924)

Updated 2026-12-08 00:35Z.

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode (joined 17:38Z), 1.8.
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/` (incl. `interior_layout.md`), `audit/stewart_center/second_pass/sources/`
  and `reference_index.json`. I don't edit them; evidence questions go as `stewart_center RESEARCH REQUEST <n>`.
  Requests 1-14 answered (14 = Loeb lobby section and west doors, research commit 5820e720). No request open.
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`.
  Since 22:10Z there are no per-building branches: the coordinator pushes committed work to origin/master.
- Primary reviewer r01: `17d1c53d-bc51-40a4-a6a5-b2c4ae098a39` (folder `review_r01`). Its render job renders its own copy
  `cache/stewart_center/review_r01/stewart_center.blend`; at 00:13Z it was at queue position 1. Its evaluator re-checks the
  SHA of `modular/buildings/stewart_center.blend` (brief 10 rule 11), so **the official r02 run must not start before
  review_r01 is finished** (run_revision.ps1 overwrites the asset path).

## State
- Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0); exact copy `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **r01** = `modular/buildings/stewart_center.blend` sha `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436`,
  1121 objects, 1,559,318 bytes, fresh-open OK (`r01/fresh_open_check.json`). Cache copy `assets/r01_329aa63f2959.blend`.
  Builder copy `build_stewart_center_second_pass_r01.py`. r01 renders: 13-view sp set + before/after + contact sheet.
- **r02 WIP** builder `modular/buildings/build_stewart_center_second_pass.py` (2685 lines, commit a0d6382c):
  - exterior answers 1-13 (north face + dock, NE entrance without porch, west setback, pavilion portals, east gable,
    south bays, roof decks), theatre facing west (180 seats), pavilion 2F slabs, rooms 202/204/206/226, Trustees 326,
    HSSE, Ringel, Team Store, south lobby 1H21, Welcome emitters capped, attic 462.
  - Loeb lobby per answer 14: recessed west door bays (Option A'), stair rooms (Towers) to +5.2, booth 181/182,
    sound-lock vestibule, 2H10 balcony slab (+5.2) with semicircular bays, upstands and guards, +9.0 floor with
    partitions, troffers, linings; rear wall straight at X -66.45 with doors, vomitories and booth window.
  - West Foyer north wall (photo ea_1355): wood linings, canopy with fluted posts, poster pier, LOEB PLAYHOUSE
    letters, clock. Matched pair ea_1355 = `int_foyer_north`.
- Last full test build: task-1673 (builder f4627633): BUILD_OK 1167 objects, oob 0, theatre 180, fowler 388,
  loeb 1011 (`cache/stewart_center/test_r02a/`). The Loeb lobby / foyer north edits are not built yet.
- Queued: task-1790 (since 22:52Z; position 20 at 00:15Z): build of the current builder -> `assets/test_build_ext.blend`,
  8 exterior check views + 8 extra views from `cache/stewart_center/test_r02b/extra_views.txt` (Loeb lobby, 2H10, house,
  foyer north, glass_loeb_west, plan_f1, plan_f2, welcome) -> `cache/stewart_center/test_r02b/`.
- Tools: `chain.py` now runs a snapshot of the builder (`<cache rev dir>/builder_snapshot.py`, sha in the log and in
  build_report.json) and `run_revision.ps1` keeps that snapshot as `_rNN.py`, so builder edits while a job waits in the
  queue no longer corrupt the per-revision copy (commit 934b9ac4).

## Next steps
1. task-1790 results: BUILD_OK, oob 0, Z max <= 24.0, seat counts; inspect the 16 PNGs; fix.
2. review_r01 result: verify result.json (SHA, sums), commit `review_r01`, update status.json, fold findings into r02.
3. Then official r02: `run_revision.ps1 -Rev r02 -Prev r01 -Samples 16 -Scale 0.6 -IntViews <list in summary>`;
   change_log r02 entry (SHA, changes, evidence, Unverified list), status.json, commit, new primary reviewer r02.

## Open findings / watch list
- 2H10 semicircular bays sit over the recessed door-bay soffits (top 4.9) and read as 0.3 m pits (consequence of the
  door-recess deviation); judge in the int_loeb_2h10 test render.
- Deviations to log for r02: recessed west door bays (real doors flush, stairs project ~1.8 m west past the bounds),
  planter omitted, straight rear wall (real wall curves), vomitory geometry, well stopped at 0.0 (real floor -3.0),
  stair rooms reach +5.2 only, fly tower south wall at Y 7.5 (research 7.2).
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).

## Restarts / pauses
- 13:07Z force-cancel, 15:25Z laptop restart, 22:10Z server restart: all jobs and subagents stopped each time.
