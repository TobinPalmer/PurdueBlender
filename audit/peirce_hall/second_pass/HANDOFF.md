# Peirce Hall (peirce_hall): second-pass HANDOFF (Rossen)

Mode: **exterior-only** (brief 1.6). Branch at finish: `rossen/second-pass-peirce_hall`.
Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c. Agent: f05851aa-65bf-4ccf-b2d4-6438faf01e90.

## State
- Base (first pass, 8.8): sha256 2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509, exact copy in
  `cache/peirce_hall/assets/r00_baseline_2bdd1fd2981f.blend`.
- r01 (final pre-review build, 2026-12-07 ~05:16 EST): sha256 d629e82487eec929199e1f2e163357e7b7ba798dc31f47d08541ee2d5bd50b7e
  (`cache/peirce_hall/assets/r01_d629e82487ee.blend`), fresh-open check clean (`r01/fresh_open_r01.json`), 0 objects
  below grade (`r01/below_grade_r01.json`), coplanar check clean apart from invisible faces (`r01/coplanar_r01.json`).
  Commit f874a9a. Earlier r01 builds 9e3499b14f05 (aa3b6a7) and 1f8f8df68c1f (4cd3d2e) are superseded and were
  never reviewed (see change_log.md).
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
review in `review_r01/` (reviewer prompt per brief section 10). `tools/below_grade_query.py` checks for objects whose
bbox dips below z 0 (sp_render puts its ground at the bbox minimum); `tools/coplanar_check.py` (export in Blender,
then `analyze` in plain Python) finds same-facing coincident faces, which render black in Cycles.

## Paused 2026-12-07 ~15:12Z (coordinator pause request: laptop restart)

- **State:** r01 reviewed (primary 8.60, gate `no_unresolved_material_discrepancy` failed; `review_r01/`, commit d189e72).
  r02 builder edits are written but **not yet built or tested**: `modular/buildings/build_peirce_hall_second_pass.py`
  (findings 1-8: NE middle row glazed `dh_m` 3.85-6.60, brick/mortar retune, WingS plain party wall, notch bays
  5.39/6.93/8.47/10.01 + 13.93/15.47/17.01 (3-bay group `dh_m`), MainS bays -15.97/-14.37/-12.77, roof units + fan +
  pipe + vent, projection lowered (walls 10.85, low coping 11.0, roof 10.90, pale finish, no openings; MainS / WingW
  run on behind it under the high coping ring `OUTER_MAIN`), membrane (0.155,0.150,0.127), PS-SIGN door 1.10 x 2.05,
  NW group -15.15).
- **New evidence tools (committed with this pause):** `tools/aerial_lidar_r02.py`, `tools/lidar_edges_r02.py`,
  `tools/lidar_profiles_r02.py` (outputs in `cache/peirce_hall/r02_evidence/`), `tools/list_review_cache.py`.
  LiDAR profile result: E / WingE copings exist (the LiDAR frame is ~0.5 m east of GIS in x); projection edge 11.0 and
  roof 10.9; main south parapet 11.2-11.3 continues behind the projection; WingS edge 11.03 (CL50 roof continues).
- **Partial outputs:** none (no Blender job was running; `modular/buildings/peirce_hall.blend` is still r01
  `d629e82487ee`).
- **Re-run first:** the r02 build (`$env:PEIRCE_REVISION='r02'` + run_blender build command), then fresh_open,
  below_grade, coplanar checks, cache copy, freeze `build_peirce_hall_second_pass_r02.py`, renders, change_log r02.
- **Reviewer to resume:** none running (r01 reviewer 6384768f finished).

## Resumed 2026-12-07 15:38Z; state at ~18:10Z

- **Split research mode** (brief 1.7, joined 12:30 EST): research lead 5b8a379c-8252-4d61-a570-880af650deb5 owns
  `research/second_pass/buildings/peirce_hall/`, `audit/peirce_hall/second_pass/sources/` and `reference_index.json`.
  I don't edit those files and do no primary web research. RESEARCH REQUESTs 1-8 sent ~17:45Z (south projection /
  MainS photos, east groups, north centre-west, notch faces, brick colour, roof ortho, CL50 junction, plans);
  RESEARCH READY bd134184 (gaps G1-G9). Commit only with `git_sync --paths`; send `peirce_hall FINISHED` to the
  research lead with DONE.
- **Brief 1.8** (think-like-claude): proof rules for claims; `final_report.md` (skill section 10 format) before the
  final commit; the new reviewer rule 1 line goes into every reviewer prompt.
- **r02 built** (sha 890e3d134ba25f179001c421b709718614a9809d6f46ab7f60e6bbcb40e0f639, cache
  `r02_890e3d134ba2.blend`, frozen builder `build_peirce_hall_second_pass_r02.py`): fresh_open PASS, below_grade 0,
  coplanar 21 hidden hits (commit d22e74ea). Change log r02 section written.
- **Running:** r02 renders in the main Blender queue: `render_peirce.py` (14 views into `cache/peirce_hall/renders/r02_pr`)
  and `sp_render.py` (13 views into `cache/peirce_hall/renders/r02_sp_final`).
- **Next:** JPEGs into `r02/views`, `r02/sp`, comparison sheets in `r02/comparisons` (P1 wall-patch colour,
  SC-SV middle row, PS-SIGN door, roof vs aerial, before/after vs r01); commit; then a fresh primary reviewer for
  r02 in `review_r02/`.


## Resumed 2026-12-07 22:35Z (after the 22:10Z server restart)

- The queued rebuild job (task-934, queued 18:51Z, never started) was lost; the 890e3d13 "before" render job was cancelled on purpose (r01 renders serve as the before set).
- Builder state is committed: f90488b3 (WingE 3 bays, roof units on the 2018/2023 orthos, P1-ORIG colours), 1dfa74e6 (roof units per RESEARCH ANSWER 9: three NW curb units incl. a mushroom hood, NE low hood + mast), 964ff68d (brick G/B and pale base tuned with an r01-render lighting factor; tools/predict_p1_colours.py, r02/colour_prediction_r01_basis.json). Coordinator WIP 3270c80a added tools/post_render.py.
- Re-queued at 22:35Z: one main-lane job, build_and_render.py r02 -> cache renders/r02c_pr (15 render_peirce views, 16 samples, scale 0.75) and renders/r02c_sp (sp_render set), timeout 18000 s.
- Next after it finishes: express fresh_open / below_grade / coplanar on the new SHA; `python audit/peirce_hall/second_pass/tools/post_render.py r02 <cache>/renders/r02c_pr <cache>/renders/r02c_sp`; freeze the builder as build_peirce_hall_second_pass_r02.py; change_log + status; one git_sync; then the r02 primary review (prompt template in the agent scratch folder: reviewer_prompt_template.md).
- Branch rule changed (brief section 3): no per-building branch; the coordinator pushes committed work to master.

## 2026-12-08 02:05Z: r02 (rebuild 2) built, checked and rendered; primary review next

- Asset sha 86275803271da366792a4215e2e6912135b1f4c3dca27dad23408c276ea68d3c (commit 414d5860), cache
  `assets/r02_86275803271d.blend`. Checks on that sha: fresh_open PASS, below_grade 0, coplanar 6 tiny louvre hits.
- The 00:24Z render job was lost in the ~00:50Z restart; re-run 00:59Z -> 01:54Z into cache `renders/r02d_pr` and
  `renders/r02d_sp` (PEIRCE_RENDER_SET_OK 8627...). Packaged with `tools/post_render.py` into r02/views, r02/sp,
  r02/comparisons and r02/colour_check_p1_match.json (sRGB-mean wall (168.1, 102.3, 88.0), inside the P1-ORIG range).
- Frozen builder re-copied: `build_peirce_hall_second_pass_r02.py` = live builder (sha256 f3ce12c2...).
- Change log: "r02 pre-review rebuild 2" section. Next: fresh primary reviewer r02 in `review_r02/`.

## PAUSED 2026-12-08 03:20Z (coordinator: user paused all agents)

- Asset on disk = r02, sha 86275803271da366792a4215e2e6912135b1f4c3dca27dad23408c276ea68d3c (committed 414d5860; r02 renders,
  comparisons, frozen builder, change_log in cf58bab5; status 87e09d2d). Cache copy `assets/r02_86275803271d.blend`.
- Where I stopped: the r02 primary review is in progress. Reviewer conversation dffca039-0a5f-48b9-a0e9-421824cabb94
  (started 02:00Z, resumed 02:18Z after the 02:15Z restart). It has been told to PAUSE (kill queued Blender jobs, keep notes).
  Its partial files: `audit/peirce_hall/second_pass/review_r02/` (uncommitted reviewer WIP; commit only when its result.json is
  written) and `cache/peirce_hall/review_r02/` (review copy, inspect json, refs).
- Modeler Blender jobs: none running or queued. A peirce_hall queue ticket (pid 32036, since 02:40Z) belongs to the reviewer.
- On resume: (1) git_sync --sync-only; (2) send the reviewer a RESUME message (sha unchanged, re-queue its own renders);
  (3) when its result arrives: verify result.json (sha, sums, gates), commit review_r02, add the review to status.json, then
  fix findings (r03) or start the blind confirmation review if accepted.
