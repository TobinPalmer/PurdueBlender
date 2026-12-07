# HANDOFF: Yue-Kong Pao Hall (`massing_yue_kong_pao_hall_a3cb766`), second pass (Rossen next30)

Modeler: Opus subagent `84a9606f-6b7f-4dad-9dd0-395bbd8b1654`. Research lead (Gemini, split mode, brief 1.7): `ac0f522a-1295-4fe3-862f-57052d10ef7d`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6); threshold 9.5 (buildings.json). Think-like-claude rules apply (brief 1.8).

## State (2026-12-07 18:25 EST)
- Phase: building. r01 builder written and frozen (`_r01.py`, `_part2_r01.py`, `_part3_r01.py`; sha12 729271bfc907 / 819d5f358035 / 92a5aacea34f, commit d04a5360). r01 is an internal iteration build (not copied to the repo asset path, not reviewed). No reviews yet.
- Main-lane tickets queued from my session (2 = the limit): (a) chained r01 driver `tools/build_and_render.py` (build to `cache/<id>/assets/r01_build.blend`, reopen check, 13 iteration views 700 px / 8 samples to `cache/<id>/renders/r01_iter`, matched views to `cache/<id>/renders/r01_matched`); (b) baseline views roof + eye_* into `baseline_next30/` (reads the repo asset, so the repo asset must not change until it has started). Both were re-queued after the 22:10Z server restart; queue position 21-22 of 29 at 23:24Z.
- Plan: when (b) finishes, freeze `_r02` copies of the working builders (with any fixes from the r01 iteration renders if they are already in) and queue r02 as one job: build + official 13 views (1100 px, 24 samples) into `r02/` + matched views. Then repo asset copy, fresh_open_check (express lane), records, primary review.
- Baseline asset SHA `b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d` (825,451 B), exact copy in `cache/<id>/assets/baseline_b7b9c7be7aba.blend`.
- Baseline fresh-open (`baseline_next30/fresh_open_check.json`): scene + collection present, **no AssetRoot**, 363 mesh objects, no libraries/images, every object has a material, world bounds x 13.071..108.377, y -570.277..-507.398, **z -0.065**..18.87 (3 first-pass window frame objects dip below z=0). Baseline renders committed: 8 of 13 views (the other 5 are ticket (b)). Baseline interior cutaways were lost in the restart; not needed (exterior-only; final-revision cutaways are made at the finish).
- Research: the lead's sources and reference_index.json are in place; I analyse them read-only. My own measurements: `modeler_measurements.md` sections 1-8 (section 8 replaced the lead's side-bay schedule; the lead has not been told yet, planned with the r02 FYI).

## Key files
- `modeler_measurements.md`: grid frame (rotation -1.968 deg, origin (14,-570)), simplified GIS ring in (u,v), LiDAR massing heights, south facade and SW wall measurements with methods; estimates marked.
- `tools/`: my analysis scripts (LiDAR massing/profiles, ortho overlay, contact sheets, interior cutaways, detail inspection).
- Builder: `modular/buildings/second_pass/build_massing_yue_kong_pao_hall_a3cb766_second_pass.py` (+ `_part2.py`, `_part3.py`; working copies), frozen copies `..._second_pass_rNN.py` / `_part2_rNN.py` / `_part3_rNN.py` (the main file loads the parts with its own `_rNN` suffix). Driver: `tools/build_and_render.py` (build, reopen check, sp_render set, matched views in one Blender job). Matched cameras: `camera_fit/` (`tools/cam_fit.py`), views in `tools/render_matched.py`.

## Baseline object classes (from inspect_detail.json)
- Interior objects to keep (regex): `^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|Gallery display wall|Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|Studio mirror wall|Studio theatre seat)`.
- Known clashes with the planned GIS/LiDAR massing (to fix and log): floor plates 04/05 (z 12.25/15.25, 92x30 m boxes) extend north over the 11-12 m north blocks; plates 00-03 use the old massing ring, not the GIS ring; black-box room (y to -510) extends north of the NE block wall (v 59.5) for u ~51-67.
- Everything else (perimeter brick walls, south piers, glazing, roofs, penthouse, lettering, canopy) is first-pass exterior and gets rebuilt.

## Next steps
1. Ticket (b) done: check `EXIT_RENDER=0`, commit the 5 baseline views, freeze `_r02` copies, queue the r02 job.
2. Ticket (a) done: check the driver log (asset SHA, reopen line, INTERIOR_FIX lines, rendered views), contact sheet + matched pairs, note defects, fix them in the working files and the `_r02` copies if the r02 job has not started yet; record the r01 SHA in change_log; commit.
3. r02 done: copy to the repo asset path + `cache/<id>/assets/r02_<sha12>.blend`, fresh_open_check for that SHA, before/after pairs vs baseline_next30, change_log, status.json in_review, commit, primary review (fresh reviewer, brief section 10 + the skill rule-1 line).

## Open evidence items
- Brick colour (photos disagree: salmon/red vs buff/tan; white-balance check planned).
- North facades and the two ~5 m north structures (no photos yet; asked Q9).
- Box C, NE block and east-face details; glass box mullion grids (asked Q10-Q14).
