# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 21:36 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply. Work lives on master.

## RESUMED 02:21Z (21:21 EST) after the pause
- 21:21 EST express dry run of the current builder (incl. the dentil-height edit): exit 0, 39 objects, 34580 faces,
  178 consoles, roof_top 17.911, same dsp_shifts (log `.git/next30/logs/blender_<id>_20261207_212136_39224.log`).
  Cache copy `scratch/build_good_a4b.py`.
- 21:23 EST re-queued in the main lane: Job A (r01 chain, background task-1815, position 12 of 12) and Job B (11
  baseline views from the cache copy, task-1816, position 13 of 13). Do not edit the builder once Job A's build
  step has started (check its log).
- 21:28-21:34 EST (Job A still waiting, position 11 of 25): louver back plate / stone jambs / centre stile and the
  bronze-toned portico header scrolls added to the builder (see `r01/change_log.md`); py_compile + express dry run
  21:33 EST exit 0, 41 objects, 34676 faces (log `..._20261207_213356_30392.log`); cache copy
  `scratch/build_good_a4c.py`. Job A's build step reads the builder when it starts, so r01 includes these fixes.
  `tools/geom_preview.py` is now a z-buffer rasteriser (previews are not evidence).

## PAUSED (coordinator, 01:21Z = 20:21 EST, user request to halve running agents)
- No Blender job of this building is queued or running. The two main-lane jobs queued at 20:19 EST (positions 25
  and 26 of 26, neither had started) were cancelled at the pause so they do not take slots from active agents.
- Nothing of r01 has been built or rendered yet; the asset is still the first-pass file.

## Exact resume point
1. Express dry run of the current builder (the dentil height / relief top edit after the 20:18 run has only passed
   py_compile):
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_matthews_hall_mthw_9326885 -- --python "<abs>\audit\massing_matthews_hall_mthw_9326885\second_pass\tools\mthw_build_diag.py"`
   then Select-String the log for MTHW_BUILD_SUMMARY. Expect 39 objects, ~34.6k faces, brackets 178, roof_top 17.911,
   dsp_shifts as in `r01/change_log.md`. On failure restore `cache/<id>/scratch/build_good_a4.py` (20:18 state).
2. Re-queue both main-lane jobs (background, separate calls):
   - Job A (r01): `run_blender.py --building <id> --no-quick --timeout 14400 --tail 30 -- --python "<abs>\audit\<id>\second_pass\tools\chain.py" -- "<abs>\audit\<id>\second_pass\r01\chain_spec_r01.json"`
     (builder -> fresh_open_check -> 13 std views -> close-ups -> matched views).
   - Job B (baseline, 11 views): `run_blender.py --building <id> --no-quick --timeout 10800 --tail 20 -- --python "<abs>\scripts\second_pass\sp_render.py" -- "<abs cache>\assets\base_ce113b68.blend" "<abs>\audit\<id>\second_pass\baseline_next30" --views east,west,northeast,northwest,southeast,southwest,roof,eye_south,eye_north,eye_east,eye_west --collection Asset_massing_matthews_hall_mthw_9326885`
     (cache copy verified byte-identical to the first-pass asset: SHA-256 ce113b68...ff69, 141440 bytes, 20:19 EST).
3. When Job A finishes: log tail, `r01/fresh_open.json` (SHA, gates), renders; copy the asset to
   `cache/<id>/assets/r01_<sha12>.blend`, the builder to `..._second_pass_r01.py` (brief 5) and the cache; sheets
   (`tools/sheet.py`) vs photos and vs baseline; status `in_review`; commit; then the first independent primary review
   (reviewer rule 1 line from brief 1.8 in the prompt, template `cache/<id>/scratch/reviewer_prompt_template.md`).

## State
- Asset: first-pass file `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256 `ce113b68201797cc...ff69`.
  Exact cache copy `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Baseline: inspection, fresh-open, north + south renders done; 11 views still to render (Job B).
- Research: answers 1-4 adopted (`r01/change_log.md`). Answer 4 (research commit 4097d78e) confirmed the own S01
  readings (pier group, frieze relief, dentils, window tiers) and the single eave consoles: 26 on S at 0.93-0.96, first
  ~0.24 m from the corners. Adopted 20:00-20:21 EST: BRACKET_PITCH 0.93 / BRACKET_C0 0.24 (S 26, E 61, N 26, W 61 + 4
  diagonal), S portico width 8.48 (A3 value; own S06 / S01 readings bracket it), dentil teeth 0.134 tall, relief top
  4.77. No open research request.
- Builder known-good copies in the cache: `scratch/build_good_1908.py` (pre-A3), `scratch/build_good_a3.py` (commit
  56721d2f), `scratch/build_good_a4.py` (20:18 dry-run state, before the dentil-height edit).
- `tools/geom_preview.py` + `tools/mthw_geom_probe.py`: offline numpy preview of the dry-run mesh (painter's algorithm,
  sliver artifacts on long triangles). Never evidence.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
- `tools/mthw_build_diag.py`: read-only dry run of the builder (never saves; express lane).
- `tools/mthw_api_probe.py`: Blender 5.2.3 node-socket / boolean-solver probe.
- `tools/sheet.py`, `tools/make_rev_spec.py`, `tools/views_rev.json`: comparison sheets and revision chain specs.
- `tools/match/match_tool.py grid|fit`: photo picks -> Blender camera fit + wireframe overlay (numpy/PIL, no Blender).
- `cache/<id>/scratch/crop_ruler.py <src> <out> x0 y0 x1 y1 scale [step]`: photo crops with source-pixel rulers.
