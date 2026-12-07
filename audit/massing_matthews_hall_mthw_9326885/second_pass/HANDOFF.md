# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 12:50 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`.

## State
- Asset unchanged: `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256 `ce113b68201797cc...ff69`
  (141440 bytes). Exact cache copy: `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Phase: research. No revision and no review yet.
- Queued in Blender (one call, `tools/chain.py` + `baseline_next30/chain_spec.json`): baseline fresh-open check,
  13 standard views, 2 section cutaways, then a test build of the draft builder on a cache copy
  (`cache/.../scratch/test_build.blend`) with fresh-open check and 7 quick views. The test never touches the asset.
- A separate queued call runs `tools/inspect_full.py` (object list, scenes, materials) into
  `baseline_next30/inspect_full.json`.

## Draft builder
`modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py` (sp_kit based, untested):
GIS FID 235 wall plan, solid wall prism with recessed openings, stone water table / belt course / string course /
bed mould, bracketed boxed eave (cream soffit, dark brackets and fascia), hip roofs (main block, north wing,
NE projection), one-storey limestone portico with 4 columns and 3 doors on the south face, downspouts.
Heights, roof pitch, colours and the east/west/wing window rhythms are ESTIMATES or PROVISIONAL placeholders
until the research dossier arrives (marked in the code).

## Next steps
1. Read baseline outputs (fresh_open.json, 13 views, cutaways) and the inspection; set the interior level.
2. On RESEARCH READY: read the dossier, replace placeholders, build r01 on the asset, render, compare, commit,
   then the first independent primary review.

## Open questions sent to the research lead (MODELER HELLO, Q1-Q7)
Portico face, per-face/per-floor opening schedules, roof form and heights (LiDAR), floor heights/basement,
portico details, materials, additions/history.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
