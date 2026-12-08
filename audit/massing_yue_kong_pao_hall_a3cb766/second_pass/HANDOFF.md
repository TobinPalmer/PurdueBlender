# HANDOFF: Yue-Kong Pao Hall (`massing_yue_kong_pao_hall_a3cb766`), second pass (Rossen next30)

Modeler: Opus subagent `84a9606f-6b7f-4dad-9dd0-395bbd8b1654`. Research lead (Gemini, split mode, brief 1.7): `ac0f522a-1295-4fe3-862f-57052d10ef7d`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6); threshold 9.5 (buildings.json). Think-like-claude rules apply (brief 1.8).

## RESUMED (2026-12-07 21:23 EST = 02:23Z, coordinator UNPAUSE at 02:21Z)
- Re-queued both main-lane jobs at 02:23Z: (a) wrapper pid 11276 (ticket 18 of 21; --timeout 21600 --wait 28800),
  (b) wrapper pid 39840 (ticket 20 of 21). All 5 main slots were busy. If a restart kills them, re-queue with the
  commands below (same arguments).
- Done while waiting: the PTF p01 aspect camera (modeler_measurements_2.md 11.4). camera_fit.json record
  `m_ptf01_aspect`, `camera_fit/PTF_p01_unsqueezed.jpg` (2170 x 833), and `tools/render_matched.py` m_ptf01 now
  renders un-squeezed (2170 x 833, lens 27.163, shift (-0.0407, 0.1201)). Job (a)'s matched step reads
  render_matched.py when that step starts, so it will use the new camera.
- Re-queue commands (run from the working copy):
  - (a) r02 build + official 13 views + matched views:
     `$A=(Get-Location).Path; $CC='C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766'; python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 --no-quick --timeout 21600 --wait 28800 --tail 40 -- --python "$A\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\tools\build_and_render.py" -- --out "$CC\assets\r02_build.blend" --builder "$A\modular\buildings\second_pass\build_massing_yue_kong_pao_hall_a3cb766_second_pass_r02.py" --base "$CC\assets\baseline_b7b9c7be7aba.blend" --sp-out "$A\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\r02" --sp-res 1100 --sp-samples 24 --matched-out "$CC\renders\r02_matched" --matched-scale 1.0 --matched-samples 16`
  - (b) the 5 missing baseline views:
     `python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 --no-quick --timeout 10800 --wait 28800 --tail 15 -- --python "$A\scripts\second_pass\sp_render.py" -- "$CC\assets\baseline_b7b9c7be7aba.blend" "$A\audit\massing_yue_kong_pao_hall_a3cb766\second_pass\baseline_next30" --views roof,eye_south,eye_north,eye_east,eye_west --collection Asset_massing_yue_kong_pao_hall_a3cb766`
- Then continue with "Next steps" below.

## State (2026-12-07 21:27 EST)
- Phase: building r02, the first official revision. Builder frozen as `_r02.py`, `_part2_r02.py`, `_part3_r02.py` (sha12 729271bfc907 / dc2beaebb604 / 92a5aacea34f). r01 (`_r01.py` copies, commit d04a5360) was never built: its job died in the 22:10Z and 00:53Z restarts, and r02 contains all of it. No reviews yet.
- Main-lane tickets (a) and (b) are queued (see RESUMED). (a) `tools/build_and_render.py` for r02: build to `cache/<id>/assets/r02_build.blend`, reopen check, official 13 views (1100 px, 24 samples) into `r02/`, matched views into `cache/<id>/renders/r02_matched`; (b) baseline views roof + eye_* into `baseline_next30/`, rendered from the cache copy of the baseline (same SHA), so the repo asset may change at any time.
- Plan: when (a) finishes, check the log (DRIVER_ASSET sha, DRIVER_REOPEN, RENDERED), copy the asset to the repo path and to `cache/<id>/assets/r02_<sha12>.blend`, run fresh_open_check + inspect_detail (express lane), make before/after pairs and matched pairs, update change_log/status, commit, then start the primary review.
- Baseline asset SHA `b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d` (825,451 B), exact copy in `cache/<id>/assets/baseline_b7b9c7be7aba.blend`.
- Baseline fresh-open (`baseline_next30/fresh_open_check.json`): scene + collection present, **no AssetRoot**, 363 mesh objects, no libraries/images, every object has a material, world bounds x 13.071..108.377, y -570.277..-507.398, **z -0.065**..18.87 (3 first-pass window frame objects dip below z=0). Baseline renders committed: 8 of 13 views (the other 5 are ticket (b)). Baseline interior cutaways were lost in the restart; not needed (exterior-only; final-revision cutaways are made at the finish).
- Research: the lead's sources and reference_index.json are in place; I analyse them read-only. My own measurements: `modeler_measurements.md` sections 1-9 and `modeler_measurements_2.md` sections 10-11 (SW wall from PTF p01; west stair tower check and the PTF p01 pixel aspect). Section 8 replaced the lead's side-bay schedule and section 10 the lead's SW-wall schedule; the lead was told in RESEARCH REQUEST 3 (see Open evidence items).

## Key files
- `modeler_measurements.md`: grid frame (rotation -1.968 deg, origin (14,-570)), simplified GIS ring in (u,v), LiDAR massing heights, south facade and SW wall measurements with methods; estimates marked.
- `tools/`: my analysis scripts (LiDAR massing/profiles, ortho overlay, contact sheets, interior cutaways, detail inspection).
- Builder: `modular/buildings/second_pass/build_massing_yue_kong_pao_hall_a3cb766_second_pass.py` (+ `_part2.py`, `_part3.py`; working copies), frozen copies `..._second_pass_rNN.py` / `_part2_rNN.py` / `_part3_rNN.py` (the main file loads the parts with its own `_rNN` suffix). Driver: `tools/build_and_render.py` (build, reopen check, sp_render set, matched views in one Blender job). Matched cameras: `camera_fit/` (`tools/cam_fit.py`), views in `tools/render_matched.py`.

## Baseline object classes (from inspect_detail.json)
- Interior objects to keep (regex): `^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|Gallery display wall|Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|Studio mirror wall|Studio theatre seat)`.
- Known clashes with the planned GIS/LiDAR massing (to fix and log): floor plates 04/05 (z 12.25/15.25, 92x30 m boxes) extend north over the 11-12 m north blocks; plates 00-03 use the old massing ring, not the GIS ring; black-box room (y to -510) extends north of the NE block wall (v 59.5) for u ~51-67.
- Everything else (perimeter brick walls, south piers, glazing, roofs, penthouse, lettering, canopy) is first-pass exterior and gets rebuilt.

## Next steps
1. Ticket (b) done: check `EXIT_RENDER=0`, commit the 5 baseline views.
2. Ticket (a) done: see the plan above; record the r02 SHA in change_log; primary review (fresh reviewer, brief section 10 + the skill rule-1 line).
3. PTF p01 matched camera: done (11.4). When the r02 matched render exists, pair m_ptf01 with `camera_fit/PTF_p01_unsqueezed.jpg` to check the Blender camera against the photo.
4. Sheets after (a): `python audit/massing_yue_kong_pao_hall_a3cb766/second_pass/tools/make_pairs.py r02 <cache>\renders\r02_matched` writes `r02/r02_contact.jpg` and `r02/pairs/` (before/after vs baseline_next30, matched pairs, close-up contact sheet). The reviewer prompt is filled by a script in the modeler's brain scratch folder (`fill_review_prompt.py`, template `review_prompt_template.md`; rules pasted verbatim from brief section 10).

## Open evidence items
- The lead answered Q1-Q14 on 2026-12-07 at 18:20Z (research commit 1ac8bccb: dossier README, coverage_matrix,
  discrepancy_checklist, reference_index). The two lines this section used to carry ("asked Q9", "asked Q10-Q14")
  were stale.
- North facade and NE Sheetz St face: the lead found no ground-level photos (coverage_matrix gap 1). The model uses
  the CAD plans p05/p08/p10/p12 and LiDAR heights there; a reviewer may still mark these faces as thin evidence.
- Brick colour: dossier material map (README section 5): russet-brown brick on the south, SW and SE wings,
  light-buff/tan brick on the main spine and north wings. Box C is pale grey/tan panel.
- Sent to the lead as RESEARCH REQUEST 3 (about 02:38Z on 12-08; coordinator told `RR-PENDING ... 3`): (A) please
  reconcile the dossier with my side-bay schedule (measurements section 8), side-bay details and P4 heights
  (section 9), facade joint grid, SW-wall schedule (section 10) and the PTF p01 squeeze (section 11); (B) photos of
  E2/E3, lower W1/W2, the SW wall's north end, and anything new on the north/NE faces. No answer yet.
