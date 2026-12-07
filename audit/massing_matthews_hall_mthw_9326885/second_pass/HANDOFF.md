# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 13:45 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply.

## State
- Asset unchanged: `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256 `ce113b68201797cc...ff69`
  (141440 bytes). Exact cache copy: `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Baseline inspection done (`baseline_next30/inspect_full.json`): one collection, one shell mesh
  "Matthews Hall (MTHW)", no AssetRoot, interior level none (cutaways pending).
- RESEARCH READY received (commit 9d2d0c79): dossier `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md`.
- Phase: building r01. No revision and no review yet.
- Queued in Blender (main queue, one call, `tools/chain.py` + `baseline_next30/chain_spec.json`): baseline
  fresh-open check, 13 standard views, 2 section cutaways.

## Builder
The 12:44 draft `modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py` is obsolete
(hip roofs on the wing/projection, wrong heights, 1.30 m eave). It is being replaced by a new builder that follows the
dossier: brick walls inset 1.05 m from the FID 235 drip line, truncated 28.8 deg hip roof with flat deck at 17.91 m,
bracketed coffered eave, flat-roofed north wing (deck 10.09 m) and NE projection (coping 6.48 m), south portico.

## Next steps
1. Finish the new builder; build r01 on the asset (main queue), fresh-open check, renders, matched comparisons.
2. Commit r01, then the first independent primary review.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
- `tools/sheet.py`, `tools/make_rev_spec.py`, `tools/views_rev.json`: comparison sheets and revision chain specs.
