# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924)

Updated 2026-12-08 01:05Z (server restart ~00:53Z: task-2098 and the reviewer's job were killed; r02 re-queued as
task-2242 at ~01:00Z with the same command; reviewer 17d1c53d messaged to resume and re-run its job).

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode (joined 17:38Z), 1.8.
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/` (incl. `interior_layout.md`), `audit/stewart_center/second_pass/sources/`
  and `reference_index.json`. I don't edit them; evidence questions go as `stewart_center RESEARCH REQUEST <n>`.
  Requests 1-14 answered (14 = Loeb lobby section and west doors, research commit 5820e720). No request open.
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`.
  Since 22:10Z there are no per-building branches: the coordinator pushes committed work to origin/master.
- Primary reviewer r01: `17d1c53d-bc51-40a4-a6a5-b2c4ae098a39` (folder `review_r01`). Its render job renders its own copy
  `cache/stewart_center/review_r01/stewart_center.blend` (slot taken 00:19Z). Its evaluator re-checks the SHA of
  `modular/buildings/stewart_center.blend` (brief 10 rule 11), so the r02 run is **staged**: it builds and renders
  `cache/stewart_center/r02/stewart_center.blend` and the official path is only replaced (byte copy, SHA checked) after
  review_r01 has finished.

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
- Offline dry run of the full builder (stub bpy, `brain/.../scratch/dryrun_builder.py`, 00:27Z): DRYRUN_OK, 1174
  objects (247 STW2), oob 0, Z max 24.0, theatre 180, loeb 1011, fowler 388, 0 bad faces. Stubs cannot catch real
  bpy API misuse.
- task-1790 (test build, queue position 17) was killed at 00:29Z and replaced by the official staged r02 run
  task-2098 (queued ~00:30Z, `--wait 50400 --timeout 21600`):
  `run_revision.ps1 -Rev r02 -Prev r01 -Stage -Samples 16 -Scale 0.6 -IntViews <27 views>`, wrapper log
  `cache/stewart_center/logs/r02_run_revision.log`, chain log `logs/r02_chain.log`.
- 00:45Z soft-render check (numpy z-buffer of the dry-run meshes, `scratch/soft_render.py`): lobby plans/sections
  coherent; the old `int_loeb_lobby` / `int_loeb_2h10` cameras looked into the SW stair-room wall, so both were moved
  (commit 0a5c4308): 1H05 (-68.3, 15.0, 2.7) -> (-73.7, 23.0, 2.6); 2H10 (-67.2, 14.8, 6.9) -> (-72.5, 27.0, 5.6).
  Note: the dry-run dump double-applies rigid moves to first-pass objects (they start at r01 positions), so use
  `_nofp` views for rooms with rigid-moved furniture (e.g. HSSE tables appear in the foyer there; not in the build).
- Tools: `chain.py` now runs a snapshot of the builder (`<cache rev dir>/builder_snapshot.py`, sha in the log and in
  build_report.json) and `run_revision.ps1` keeps that snapshot as `_rNN.py`, so builder edits while a job waits in the
  queue no longer corrupt the per-revision copy (commit 934b9ac4).

## Next steps
1. review_r01 result: verify result.json (SHA, sums), commit `review_r01`, update status.json; still-valid findings go
   into the builder (r03 if r02 is already built).
2. task-2098 result: BUILD_OK, oob 0, Z max <= 24.0, seat counts, builder_sha256; inspect sp set, interiors, matched.
   If review_r01 is done: `run_revision.ps1 -Rev r02 -NoChain -Install`, then fresh_open_check on the official path
   (express lane) -> `r02/fresh_open_check_installed.json`; change_log r02 entry, status.json, commit, new primary
   reviewer r02. If the renders show serious bugs: no review; fix and run r03.

## Open findings / watch list
- 2H10 semicircular bays sit over the recessed door-bay soffits (top 4.9) and read as 0.3 m pits (consequence of the
  door-recess deviation); judge in the int_loeb_2h10 test render.
- Deviations to log for r02: recessed west door bays (real doors flush, stairs project ~1.8 m west past the bounds),
  planter omitted, straight rear wall (real wall curves), vomitory geometry, well stopped at 0.0 (real floor -3.0),
  stair rooms reach +5.2 only, fly tower south wall at Y 7.5 (research 7.2).
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).

## Restarts / pauses
- 13:07Z force-cancel, 15:25Z laptop restart, 22:10Z server restart: all jobs and subagents stopped each time.
