# HANDOFF: Yue-Kong Pao Hall (`massing_yue_kong_pao_hall_a3cb766`), second pass (Rossen next30)

Modeler: Opus subagent `84a9606f-6b7f-4dad-9dd0-395bbd8b1654`. Research lead (Gemini, split mode, brief 1.7): `ac0f522a-1295-4fe3-862f-57052d10ef7d`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6); threshold 9.5 (buildings.json). Think-like-claude rules apply (brief 1.8).

## State (2026-12-07 13:08 EST)
- Phase: research / baseline. No revision built yet; no reviews.
- Baseline asset SHA `b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d` (825,451 B), exact copy in `cache/<id>/assets/baseline_b7b9c7be7aba.blend`.
- Baseline fresh-open (`baseline_next30/fresh_open_check.json`): scene + collection present, **no AssetRoot**, 363 mesh objects, no libraries/images, every object has a material, world bounds x 13.071..108.377, y -570.277..-507.398, **z -0.065**..18.87 (3 first-pass window frame objects dip below z=0).
- Baseline 13-view render set + interior cutaways: queued in the main Blender queue (background task in my session; outputs go to `baseline_next30/` and `interior_status/baseline/`).
- Research: RESEARCH REQUEST 1 (Q1-Q7, 17:10Z) and 2 (Q8-Q14, 17:47Z) sent to the lead; no RESEARCH READY yet. I analyse the lead's downloaded evidence in place (read-only).

## Key files
- `modeler_measurements.md`: grid frame (rotation -1.968 deg, origin (14,-570)), simplified GIS ring in (u,v), LiDAR massing heights, south facade and SW wall measurements with methods; estimates marked.
- `tools/`: my analysis scripts (LiDAR massing/profiles, ortho overlay, contact sheets, interior cutaways, detail inspection).
- Builder (to be written): `modular/buildings/build_massing_yue_kong_pao_hall_a3cb766_second_pass.py` (+ `_part2.py`), frozen copies `_rNN.py`.

## Baseline object classes (from inspect_detail.json)
- Interior objects to keep (regex): `^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|Gallery display wall|Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|Studio mirror wall|Studio theatre seat)`.
- Known clashes with the planned GIS/LiDAR massing (to fix and log): floor plates 04/05 (z 12.25/15.25, 92x30 m boxes) extend north over the 11-12 m north blocks; plates 00-03 use the old massing ring, not the GIS ring; black-box room (y to -510) extends north of the NE block wall (v 59.5) for u ~51-67.
- Everything else (perimeter brick walls, south piers, glazing, roofs, penthouse, lettering, canopy) is first-pass exterior and gets rebuilt.

## Next steps
1. When baseline renders/cutaways land: contact sheet, cutaway check, commit.
2. Write builder r01 (sp_kit, (u,v) frame), save/reopen, fresh-open, cache copy, full render set + matched views + close-ups, change_log, commit.
3. Primary review r01 (fresh reviewer, brief section 10 + skill rule-1 line).

## Open evidence items
- Brick colour (photos disagree: salmon/red vs buff/tan; white-balance check planned).
- North facades and the two ~5 m north structures (no photos yet; asked Q9).
- Box C, NE block and east-face details; glass box mullion grids (asked Q10-Q14).
