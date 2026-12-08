# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 22:16 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply. Work lives on master (git_sync only).

## Current state (22:16 EST)
- Phase `building`. Nothing of r01 is built or rendered yet; the asset is still the first-pass file.
- Main lane, both still waiting (queue position 7 of 30 at 22:14 EST):
  - Job A = background task-1815: r01 chain (`tools/chain.py` + `r01/chain_spec_r01.json`): builder -> fresh_open_check
    -> 13 sp_render views -> close-ups (`tools/views_rev.json`) -> matched views (`tools/views_match.json`).
  - Job B = background task-1816: 11 baseline views of the first-pass cache copy -> `baseline_next30/`.
- The builder is read when Job A's build step starts. Edits since the 21:23 queueing (all express dry-run checked,
  all committed): louver back plate + bronze header (21:33), N7 sign (c27b9bd5), A3 E portal top 5.38 + back wall +
  arch slip sill (77d026b2), pale blinds behind the glass (c1b6f470), E water table cut across the portal (22:15). Current builder = cache
  `scratch/build_good_a4g.py` (dry run 22:15 EST: exit 0, 42 meshes, 34842 faces, 47777 verts, bounds unchanged).
- Research: answers 1-4 adopted; no open research request; the lead is asleep (any request also needs
  `RR-PENDING <id> <n>` to the coordinator).

## Exact resume point
1. Check Job A: `Get-Content <brain>\.system_generated\tasks\task-1815.log -Tail 1`. If it still waits, the builder may
   be edited (dry run first). If it has started, put further edits into r02. If the server restarted and the tasks are
   gone, re-queue (background, separate calls):
   - Job A: `python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --no-quick --timeout 14400 --tail 30 -- --python "<abs>\audit\<id>\second_pass\tools\chain.py" -- "<abs>\audit\<id>\second_pass\r01\chain_spec_r01.json"`
   - Job B: `python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --no-quick --timeout 10800 --tail 20 -- --python "<abs>\scripts\second_pass\sp_render.py" -- "<abs cache>\assets\base_ce113b68.blend" "<abs>\audit\<id>\second_pass\baseline_next30" --views east,west,northeast,northwest,southeast,southwest,roof,eye_south,eye_north,eye_east,eye_west --collection Asset_massing_matthews_hall_mthw_9326885`
2. When Job A finishes: log tail, `r01/fresh_open.json` (SHA, collection / root identity, no libraries or external
   images, bounds), then `python tools\post_build.py r01` (run from `second_pass/`): checks the SHA, copies the asset
   to `cache/<id>/assets/r01_<sha12>.blend` and the current builder to `..._second_pass_r01.py` + cache
   `scratch/build_r01.py`, writes sheets to `r01/comparisons/`. If the builder changed after the build step started,
   use `--no-copy` and copy the matching `build_good_*.py` by hand.
3. Look at the renders / sheets (portico, header, dentils, reliefs, eave, gutters, leaders, louvers, windows + blinds,
   jack arches, tablets, wing, penthouse, N7 sign, E portal, matched alignment, z-fighting). status `in_review`, SHA
   into `r01/change_log.md` line 4, commit renders / sheets / frozen builder.
4. First independent primary review on that SHA: template `cache/<id>/scratch/reviewer_prompt_template.md` (contains
   the brief 1.8 reviewer rule 1 line), subagent `self`, model `inherit`, role "Matthews Hall Independent Reviewer r01".

## History
- 20:21 EST paused (coordinator); 2 queued jobs cancelled. 21:21 EST resumed; Jobs A / B re-queued 21:23 EST.
- 17:10 EST server restart: coordinator committed WIP as 9be2efe0.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/post_build.py rNN [--no-copy]`: post-build bookkeeping (SHA check, asset / builder copies, sheets).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
- `tools/mthw_build_diag.py` / `tools/mthw_geom_probe.py`: read-only in-memory dry run / mesh dump of the builder
  (never save; express lane). `tools/geom_preview.py`: numpy z-buffer preview of a dump (never evidence).
- `tools/mthw_api_probe.py`: Blender 5.2.3 node-socket / boolean-solver probe.
- `tools/sheet.py`, `tools/make_rev_spec.py`, `tools/views_rev.json`: comparison sheets and revision chain specs.
- `tools/match/match_tool.py grid|fit`: photo picks -> Blender camera fit + wireframe overlay (numpy/PIL, no Blender).
- `cache/<id>/scratch/crop_ruler.py <src> <out> x0 y0 x1 y1 scale [step]`: photo crops with source-pixel rulers.
