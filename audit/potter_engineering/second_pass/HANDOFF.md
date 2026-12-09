# Potter Engineering (potter_engineering) second pass: HANDOFF

Agent conversation: 1463f8f8-c3e0-48b5-8ca0-fa6236444b1b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: audit/second_pass_rossen_next30/AGENT_BRIEF.md (authority). Mode: exterior_and_interior (wave 1).

## Session 2026-12-09 (builder conversation 28473c80-f12c-4b47-82b6-882fecf5d5d8)
- review_r03 (independent review rev-w1-b, Tobin-run commit bdd5bec9e, exterior 7.80, interior 8.85, not accepted,
  failed gate no_unresolved_material_discrepancy) is review 1 of 3 for this session. It is consumed by r04.
- **r04 is built, rendered and ready for review 2:** asset SHA-256 6d082f19a8f1907c0590a22f1e930e2c3b3b83f476d01e047a9ac60e6eab809c (Blender 5.2.3; cache copy
  `assets/r04_6d082f19a8f1.blend`). `r04/fresh_open.json` passes. The render set is finalized in
  `audit/potter_engineering/second_pass/r04/`. Changes are listed per finding in change_log r04. The prompt is
  `review_prompts/r04_primary.md`.
- Review folder for the next reviewer: `audit/potter_engineering/second_pass/review_r04/`.
- The asset was last saved by Blender 5.2.3 (not 5.3), so overwriting it was safe.
- Raw-byte sha_check MISMATCH comes from the CRLF checkout only; the LF-normalised hashes match the snapshot header.
- Next: when review 2 returns, record it in status.json, fix the findings as r05 (`plans/build_final.json rev=r05`),
  render, commit. Cap: 3 reviews this session.

## Session 2026-12-08 (addendum SESSION_2026-12-08.md; builder conversation 658a8275-184e-48db-aa56-ec597fff717a)
- Branch is now `master`. Review cap: at most 3 reviews this session; the coordinator workflow spawns reviewers
  (builders no longer spawn them). Reviews this session: 0.
- **r03 is built, rendered and ready for review 1:** asset SHA-256
  0d24efae659cf49a2068bbe862b475338b885b87de06126b770ed5cc8268558a (cache copy `assets/r03_0d24efae659c.blend`),
  fresh-open check `r03/fresh_open.json` passes. Render set: `tools/plans/renders_after_build.json` on the saved asset
  (exit 0, `cache/diag/blender_r03_renders2.log`), finalized with `finalize_renders.py r03 --baseline baseline_next30`
  into `audit/potter_engineering/second_pass/r03/`. change_log r03 placeholders filled; `review_prompts/r03_primary.md`
  has the SHA. Review folder for the next reviewer: `audit/potter_engineering/second_pass/review_r03/`.
- Raw-byte `sha_check.py` now says MISMATCH only because the master checkout wrote CRLF; LF-normalised hashes match
  the snapshot headers (change_log r03 QA).
- Next: when review 1 returns, check result.json (SHA, sums), commit the review folder, record the score in status.json,
  fix every evidence-backed finding as r04 (build with `plans/build_final.json rev=r04`), render, commit.

## r03c went live (2026-12-08 ~02:59Z, while r03 still waited for a slot)
- The corridor/partition re-trace (plan in "Paused" below) was verified in the scratch wc and copied to the live
  files at 02:59:11Z with the pipe log still "waiting" (queue position 2): `int_b.py` 55ae151cfc56, `int_c.py`
  2b1eeed789c4, `tools/render_details.py` 16973d125cfe (two corridor cameras). Snapshot r03 re-written; sha_check ALL
  MATCH; live dry run exit 0, problems 0, 133 objects (bucket list = scratch run); `tools/door_check.py` 0/0/0/0.
  Details and QA (pre-build checks only): change_log r03 (r03c row, QA, Remaining uncertainties), checklist item 28.
- task-2830 (r03 pipeline) is still queued (queue position 1 at ~03:04Z) and will build these modules. Do not edit
  the live modules, render_details.py, viewpoint_log.json or build_final.json until its build step has finished.
- Next: when task-2830 exits 0, verify the r03 outputs (build_report, fresh_open, renders), finalize renders, fill the
  r03 placeholders in change_log and `review_prompts/r03_primary.md`, commit, then start the r03 primary reviewer.

## Resumed (2026-12-08 02:20Z, coordinator UNPAUSE)
- r03 pipeline relaunched unchanged at 02:21Z (task-2830; queued, position 6 of 6, no Blender output yet). The
  corridor/partition re-trace continues in the scratch wc while it waits (plan in "Paused" below).

## Paused (2026-12-08 01:23Z, coordinator PAUSE to halve the number of running agents)
- **Stopped at:** the r03 pipeline was still queued (task-2721, queue position 3, no Blender output). I killed it at
  01:22Z per the pause; no potter python/blender process is left. The live builder is r03b, committed in ab56bd0d
  (sha_check ALL MATCH ~00:48Z). Nothing in the repo is partial; the worktree asset is still r02 (15f3a42e3e02).
- **Re-run first:** the r03 pipeline with the same command as task-2721 (Current state below / "How to run"):
  `run_blender.py --building potter_engineering --no-quick --timeout 28800 --wait 57600 --log <cache>\diag\blender_r03.log
  -- <cache>\assets\base_db9c22c8cd12.blend --python <W>\...\tools\pipeline.py -- <W>\...\tools\plans\build_final.json
  rev=r03`, wrapped in the potter-process check, output `*> <cache>\diag\pipe_r03.log`. No queue spot is held now.
- **No reviewer running** (none started for r03; no conversation id to resume).
- **In progress (analysis only, no repo file edited): corridor/partition re-trace** for r03c (live-edit rule, only
  while r03 still waits for a slot) or r04. Wall runs scanned on the registered plans with the agent scratch tool
  `scan_walls.py` (outputs `scan_retrace1-3.txt`, overlays `ovl_pre3_F{1,2,3}_east.png` in
  `<appDataDir>\brain\1463f8f8-...\scratch\`). Plan registration checked first: exterior walls on the plans sit within
  ~0.1-0.3 m of the model (east x 58.1-58.3, west x 8.4-8.6, north y 51.75-52.3). Plan vs model:
  - F1-F3 corridor walls y 38.9-39.1 / 41.5-41.9 (model 40.1 / 42.6, ~1 m north).
  - East corridor x 48.3-48.4 / 50.9-51.0 on all floors (model F1 47.8 / 50.3, F2-F3 49.5 / 52.3).
  - F2/F3 core block: west wall x 21.4 (model 20.8), east 48.4 (49.5), south y 26.8 (27.5), F2 middle wall y 32.95
    (33.6); south corridor's south wall y 24.2 (24.8). F2 offices x 28.46 / 31.83 / 34.96 / 38.29 / 41.58 (the room
    areas of 235A, 233, 237A+235B and 237 agree); F2 south band x 31.8 / 38.3 / 44.9; F3 x 31.75 / 34.8, 335 y 35.95.
  - North rooms: F1 x 22.85 / 25.75 / 29.35 / 44.5 (136 group y 48.45 / 45.4; 127A/B y 45.3 / 47.85); F2 x 31.8 /
    43.25 / 48.4 (227 south wall y 46.9); F3 x 28.4 / 32.4 / 38.2 / 48.4 (336A south wall y 43.7).
  - East rooms (dividers y): F1 47.67 / 40.08 / 31.6 / 22.4 / 17.25 (wall x 54.85); F2 48.5 / 45.2 / 41.95 / 38.6 /
    35.3 / 32.0 / 12.2 (wall x 54.8 at y 12.2-32.0; east-part dividers 27.0 / 22.1 / 17.2); F3 48.5 / 41.92 / 32.0 /
    22.1 / 12.2, east part 45.2 / 38.6 / 35.25, walls x 54.2 and 53.05.
  - F1 135 complex: x 42.95 (model 43.5), y 32.4 (33.0), x 40.8 (40.5), 135C south wall y 28.4 (30.4); room 141 east
    wall x 31.4 (31.0).
  - Dependents: BASE_RUNS, F1 terrazzo rects, F2/F3 east carpet, K.S. Fu carpet and the int_c SKIP box, room 141
    carpet and workbenches (int_c), cameras `int_corridor_F1_north` (y 41.35 -> ~40.3) and `int_corridor_F1_east`
    (x 49.05 -> ~49.6).
- **Resume plan:** relaunch r03 first, then do the re-trace in the scratch wc while it waits; go live (r03c) only if
  it is verified (overlays, dry run, ray previews) before Blender starts, otherwise carry it into r04.

## Current state (2026-12-08 ~01:05Z)
- **r03b, then r03 re-queued at 01:01Z.** The ~01:00Z server restart cancelled task-1941 while it was still waiting
  for a slot (no Blender output). Relaunched unchanged as task-2721 at 01:01Z (queue position 4 of 4). Before that,
  while the job was queued, the live builder got the r03b changes (change_log.md r03, rows marked r03b): NW core
  re-trace (stair 1S03-4S04 y 31.95-38.45, elevator y 35.3-38.45, 146, 1H04, F2/F3 rooms west of the elevator, 4S04
  roof hole), room 141 arena in the NW corner with the pilaster screen and the pool east of it (RA10 c), arm roof door
  at x 24.0-25.5 (RA10 b), and two room 141 cameras in render_details.py (`int_room141_potr_lab_F1` from (25.5, 24.2),
  new `int_room141_pool_arena_F1`). Snapshot re-written ~00:48Z; sha_check ALL MATCH (lib 1b3f4a7cf771, ext_a
  b83e90c77c16, ext_b 0fd16cc5f594, int_a 1ade20cbce1d, int_b f6a54ab043e1, int_c 90b2bfb8569e, main e1f61dafc416);
  dry run exit 0, problems 0. Pre-check outputs: qa/r03b_*. New tools: tools/plan_overlay.py, tools/ray_preview.py.
- **r03 is queued** as one Blender session started from the first-pass base: `tools/plans/build_final.json rev=r03` =
  build -> reopen -> fresh_open_check (r03/fresh_open.json) -> coplanar_export (cache/diag/faces_r03.json) -> reopen ->
  13 official sp_render views (1100 px, 24 samples; cache/renders/r03/official) -> reopen -> render_details interiors,
  glazing, matched (1100 px, 20 samples, viewpoints from viewpoint_log.json; cache/renders/r03/details) -> reopen ->
  render_details plans, sections (1100 px, 12 samples). Launched 22:54Z as agent background task-1941 (queue position
  27 at launch, CPU saturated: expect hours of waiting and ~5-6 h of running). Logs: cache/diag/pipe_r03.log (wrapper),
  cache/diag/blender_r03.log (Blender). Command (exit 75 = queue wait expired: relaunch it unchanged):
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering --no-quick --timeout 28800 --wait 57600 --log <cache>\diag\blender_r03.log -- <cache>\assets\base_db9c22c8cd12.blend --python <wc>\audit\potter_engineering\second_pass\tools\pipeline.py -- <wc>\audit\potter_engineering\second_pass\tools\plans\build_final.json rev=r03`
- The r03 snapshot `modular/buildings/build_potter_engineering_second_pass_r03.py` was written from the live builder at
  22:48Z, before the job, and re-written ~23:15Z after one lib change (brick material: 9.6 mm joint, orange-red colour;
  change_log.md r03) and again at ~23:27Z after one ext_b change (penthouse fin pitch 1.07 -> 1.8 m, checklist item
  25), both while the job still waited (queue position 27, then 25); all six module sha256 values and the main builder
  matched the live files after each rewrite (`tools/sha_check.py <wc> <snapshot>`), and the dry run passed again after the second
  change (exit 0, problems 0; Penthouse_Precast 657 -> 447 faces = 35 fewer fins). Re-written twice more for the
  research answers RA8/RA9 (commit a659c95d), still before a slot was free (queue position 22-24): ~23:41Z (ext_b: one
  continuous 1.778 m fin rhythm on the west face, `ph_strip_wall` s_start/face_len; int_c + lib: room 141 Intex frame
  pool 3.0 x 2.0 x 0.84 m beside a separate black-netted arena 3.5 x 5.0 x 2.5 m, new Pool_Liner/Pool_Frame materials,
  Water recoloured) and ~23:44Z (ext_b: 3 hatches at the lead's ortho fit, 2 minor roof vents), then once more at
  ~23:53Z (ext_a: West precast frame 0.406 m west per RA9 c - fin/cornice faces x 8.294, panels and F1 wall 8.70,
  F1 piers 8.50 - with a new `thick` parameter that keeps the inner faces in place; tested first in a scratch copy).
  After the last rewrite: sha_check ALL MATCH (lib 1b3f4a7cf771, ext_a e4f2e109c8f9, ext_b 7e5cf0b5fdb1, int_a
  6128f96f6e7a, int_b 30db7cd90b80, int_c cbfe9226e21b, main e1f61dafc416); dry run exit 0, problems 0, 149 buckets,
  132 objects, z min 0 (bucket list in the agent scratch `dryrun_r03e_buckets.txt`; only the West precast panels/fins
  and 1S05 brick face counts changed vs the ~23:44Z list). pipeline.py runs the LIVE builder and reads build_final.json, viewpoint_log.json and
  render_details.py only when Blender starts, so **do not edit those files or the builder modules until the r03 build
  step has finished**, or the snapshot would not match the build. Prepare r04 changes in scratch copies. (Exception
  used once: a change made while the job is still waiting for a slot is safe if the snapshot is re-written right after
  it and the six module sha256 values are checked against the live files.)
- Pre-build dry run (~23:20Z): `python audit/potter_engineering/second_pass/tools/dryrun_build.py <wc>` runs the live
  modules outside Blender with a stub bpy and a pure-Python Vector -> exit 0: all six build steps ran; 149 buckets,
  132 non-empty objects, 175,978 verts and 44,774 faces after the coplanar resolver; z min 0.0; every face material is
  defined; the six new r03 buckets are present; no Penthouse_Window bucket. It does not test bpy calls (the lib's node
  types and socket names are the same as in the r02 lib, which built).
- What r03 changes: change_log.md "r03" (west window triplets, east F1 storefronts, D-tower doors without curve slots,
  NE/SE canopies, dock fascia, penthouse fins + brick arm, roof equipment from the 2023 ortho, west plaza trees/curb;
  room 102 open to lobby 1H01 with the laptop counter, room 141 SMART lab, exposed-aggregate tower walls, door colours,
  F1 wall base, red-orange casework in 205). Evidence: research lead's RA7 (commit 0ee6353a) and reference_index.json.
- r02 (SHA 15f3a42e3e02f6e5f745159010dcfcde8776ab09ed5c8e1a0de8a362beef096e, cache/assets/r02_15f3a42e3e02.blend,
  committed by the coordinator in 27d4dd29) built and passed the fresh-open check, but its render session stalled after
  8/13 official views (no log output after 19:49Z; stopped by the 22:10Z server restart). Superseded by r03, never
  reviewed. Its 8 official PNGs stay in cache/renders/r02/official for before/after pairs only.
- RESEARCH REQUESTS 8 and 9 were answered by the lead at 23:32Z (RA8/RA9, commit a659c95d): plaza strip raised
  (a), tower doors paired 1.48 m (b), SE canopy on the tower wall without west posts (c), dock west return no evidence
  (d), no furniture photos for 102/1H01 or 234, room 141 pool + separate netted arena with sizes (e); fin pitch ~1.80 m
  (RA9 a), all 26 roof units confirmed plus vents/hatches (RA9 b), west precast fins/cornice at x 8.29 and F1 piers at
  8.50 (RA9 c, modelled at ~23:53Z). RESEARCH REQUEST 10 sent ~23:56Z, answered ~00:01Z on 2026-12-08 (RA10, commit b724f5c8):
  belt band flush on the fin line (a); a double roof door in the arm's north wall, x ~24.8, y 39, study p.57 (b); room
  141 arena in the NW corner with the pool east of it (c); tower doors flush dark hollow-metal pairs (d). All four are
  modelled or confirmed in r03b. The
  next request number is 11. Discrepancy checklist items 10, 16, 19 and 21-26 record
  the r03 evidence conflicts and how RA8/RA9 settled them.
- When the r03 job ends with exit 0: read the pipe/blender log tails; check r03/build_report.json (SHA = worktree asset
  SHA, below_grade empty, z min 0, no fallback materials) and r03/fresh_open.json; confirm the new buckets
  (Tower_NE/SE_Door_Frames, Penthouse_Arm_Brick, Site_Tree_Trunks, F1_Wall_Base, F1_Room102_Carpet, F1_Room141_Carpet)
  and that no Penthouse_Window_* bucket is left; `coplanar_analyze.py <cache>\diag\faces_r03.json --ground -0.02`; copy
  the asset to cache/assets/r03_<sha12>.blend; `finalize_renders.py r03 --baseline baseline_next30`; before/after pairs
  against r02 official / the baseline; fill __R03_SHA__, __R03_RESULT__, __R03_QA__ in change_log.md; status.json;
  commit; fill review_prompts/r03_primary.md; spawn the primary reviewer (fresh subagent, prompt = r03_primary.md).

## Earlier state (r02 session, 2026-12-07 ~17:21Z)
- r02 is being rebuilt with one combined Blender session, `tools/plans/build_final.json` (build -> reopen ->
  fresh_open_check -> coplanar_export -> official sp_render set -> render_details; renders to
  cache/potter_engineering/renders/r02/). Logs: cache/diag/pipe_r02c.log (wrapper), cache/diag/blender_r02c.log (Blender).
- What r02 contains beyond r01: the brief 1.5 below-grade removal (list below) + two north-face F3 window AC units
  (ext_a `north_ac_units()`, materials POTR_SP_AC_Unit_White/_Grille in lib; discrepancy item 20) + room 141: the
  1.4 m equipment block that hid the lab in the interior view became a tool bench with stools (int_c), and the
  int_room141 camera in render_details.py moved to (22.5, 33.2) looking WSW over the workstations (r02 only; the r03
  room 141 cameras are in change_log.md r03).
- A first r02 build (SHA 4262397e867d..., without the AC units and the room 141 change) finished at 15:01Z and was
  never committed, rendered or reviewed. Its cache outputs (assets/r02_4262397e867d.blend, diag/check_r02*,
  diag/faces_r02.json, diag/sheet_check_r02.jpg) were deleted at ~15:49Z, before brief 1.8, so the rebuild could reuse
  the r02 names; its r02/build_report.json, r02/fresh_open.json and the r02 snapshot are overwritten by the rebuild.
- The first launch of the combined session (15:49Z) ran the pre-FIFO run_blender.py (no queue ticket) and was still
  waiting at 17:17Z; it was killed (process confirmed gone) and relaunched at 17:18Z with the FIFO run_blender.py.
- After the session: verify r02/build_report.json (SHA, below_grade empty, z min 0) and r02/fresh_open.json, run
  coplanar_analyze `--ground -0.02`, copy the asset to cache/assets/r02_<sha12>.blend, snapshot_builder.py r02,
  finalize_renders.py r02 --baseline baseline_next30, check the sheets (AC units in the north views, room 141 view),
  change_log r02 entry, status.json, commit, fill the SHA into review_prompts/r02_primary.md (reviewer rules re-copied
  verbatim from the brief at 1e3e3e3f, incl. the rule 1 think-like-claude line), spawn the primary reviewer.
- Brief 1.8 (think-like-claude skill) applies from 17:16Z: proof rules for claims, final_report.md (skill section 10
  format) before the final commit.
- Brief 1.7 split research mode applies from 17:37Z (joining a running building). Research lead (Gemini Pro):
  1deb894a-7a83-4bf5-b4f6-d6fcfa55ee35. It owns research/second_pass/buildings/potter_engineering/,
  audit/potter_engineering/second_pass/sources/ and reference_index.json; I no longer edit those, do no primary web
  research, and always commit with `--paths`. RESEARCH REQUESTs 1-6 were sent at ~17:45Z (interior photos, Malott
  Commons, west face, east face line, north AC units, hidden tower slots). Send `potter_engineering FINISHED` to the
  lead with the DONE. coverage_matrix.md, discrepancy_checklist.md and viewpoint_log.json live in this audit folder
  (outside the lead's write set), so I keep them and fold the lead's answers in.
- Item 19 was re-checked at 17:40Z with a tower-calibrated LiDAR edge fit (tools/lidar_face_calibration.py, commit
  8f2946d5); the GIS line x 58.3 is kept and the checklist row gives the numbers.

## State
- r01 (SHA 13f74122cf42d254cd7c7dcdd4c749ffd827da8e69ffee6980b120a7954817ef, 174 objects; cache copy
  cache/potter_engineering/assets/r01_13f74122cf42.blend; snapshot modular/buildings/build_potter_engineering_second_pass_r01.py)
  was built and committed but **never reviewed**: its final renders were killed at 13:07Z (user force-cancel; only 6 of
  13 official PNGs in cache/renders/r01/official, partial, ignore) and it is superseded by the brief 1.5 ruling
  (commit 2ef0d01): fully below-grade levels are documented, not modelled.
- r02 = r01 minus everything below z = 0:
  - ext_a: `ZF = 0.0` (foundation boxes start at grade; tower foundation prism skipped).
  - ext_b: plaza plinth walls from grade, 1S05 foundation prism skipped, build_foundation_extras() (B044/B038A walls,
    sunken dock apron) not called.
  - int_a: `BELOW_GRADE = False` -> LEVELS F1/F2/F3; S1S04 floor opening closed; mezzanine deck, rails and shelving
    skipped; tower stairs start with a D floor at F1 (pairs F1-F2, F2-F3); 1S04/MS04/1S05 interior flights skipped;
    elevators from z 0 with stops F1+ (1E01 F1-F3, 1E02 F1).
  - lib: `clip_below_grade()` safety net in finalize() (drops faces below z 0, clips crossing faces, counts per bucket
    in GRADE_STATS -> build_report "below_grade"). Ideally it reports nothing clipped.
  - main: REVISION "r02".
- Docs already updated for r02: interior_layout.md "Below grade (not modelled: sp_render ground constraint)" section,
  discrepancy items 4/12/14/17/18, coverage_matrix rows, dossier README second-pass section.
- Render tools: render_details.py (mezzanine plan cut removed; mezzanine interior replaced by int_area160_workshop_F1 -
  verify that camera lands inside area 160), finalize_renders.py (no basement/mezzanine plan pairs; grade group
  optional), plans/final_renders.json (grade step removed).

## How to run
- Base asset SHA-256: db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f (first pass). Exact copy:
  cache/potter_engineering/assets/base_db9c22c8cd12.blend. The builder STARTS FROM THIS BASE FILE (keeps the 33
  first-pass room-205 vignette objects, +3 mm; replaces everything else).
- Builder: modular/buildings/build_potter_engineering_second_pass.py (main) + modular/buildings/second_pass/
  build_potter_engineering_{lib,ext_a,ext_b,int_a,int_b,int_c}.py.
- ONE-SLOT PIPELINE (Blender slots are the bottleneck): tools/pipeline.py runs several steps in one Blender session.
  Plans in tools/plans/:
  - build_check.json: build -> reopen -> fresh_open_check (rNN/fresh_open.json) -> coplanar_export -> quick check
    renders (cache/diag/check_rNN*). Run:
    `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering --timeout 3600 -- <cache>\assets\base_db9c22c8cd12.blend --python <wc>\audit\potter_engineering\second_pass\tools\pipeline.py -- <wc>\audit\potter_engineering\second_pass\tools\plans\build_check.json rev=rNN`
  - final_renders.json: official 13 views (sp_render.py) and details (render_details.py: interiors, glazing, matched,
    plans, sections) -> cache/potter_engineering/renders/rNN/. Start blend = the asset. Then
    `python audit/potter_engineering/second_pass/tools/finalize_renders.py rNN --baseline baseline_next30`.
  - build_final.json: build_check's build/reopen/fresh-open/coplanar steps followed by the final_renders steps, in one
    session started from the base blend (saves a slot wait per revision).
- After a good build: copy the asset to cache/potter_engineering/assets/rNN_<sha12>.blend (from a process), then
  `python audit/potter_engineering/second_pass/tools/snapshot_builder.py rNN` (writes the ..._rNN.py snapshot).
- Coplanar resolver (lib.resolve_coplanar) with float64 mean normals; QA: tools/coplanar_export.py + coplanar_analyze.py
  (`--ground -0.02` from r02). r01 had 8 remaining pairs (invisible or sub-0.03 m2).
- ALWAYS pass ABSOLUTE output paths to Blender render/save calls. Every command starts with Set-Location <wc>.
- tools/point_probe.py = plain-Python ray probe on the coplanar faces JSON (face_probe.py hangs on the full asset).

## Open findings
- No reviews yet.
- Discrepancy item 19 (east face line: fins on the GIS line 58.3; LiDAR returns reach ~59.2) recorded, unresolved.
- North-face window AC units: added in the r02 rebuild (item 20); to be checked in the r02 north renders.
