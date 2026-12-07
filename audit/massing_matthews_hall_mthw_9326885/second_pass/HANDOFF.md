# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 14:25 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply.

## State
- Asset unchanged so far: `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256 `ce113b68201797cc...ff69`
  (141440 bytes). Exact cache copy: `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Baseline inspection done (`baseline_next30/inspect_full.json`): one collection, one shell mesh
  "Matthews Hall (MTHW)", no AssetRoot, interior level none (cutaways pending).
- RESEARCH READY received (commit 9d2d0c79): dossier `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md`.
  RESEARCH REQUEST 1 (east bay schedule, pavilion, S21) sent about 13:55, no answer yet.
- New r01 builder written: `modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py`.
  Dry run passed at 14:23 (express lane, in memory, asset NOT saved): `r01/diag_build.json`, 33 meshes, 116 wall
  cutters, main wall 637 faces, bounds z 0..19.35, roof deck 17.91.
- Queued in Blender (main queue, ONE call, `tools/chain.py` + `baseline_next30/chain_spec.json`, 8 steps):
  baseline fresh-open check, 13 views, cutaways (steps 0-2, on the unchanged base file), then the r01 steps
  from `r01/chain_spec.json`: builder (saves the asset), fresh-open check, 13 views, close-ups, cutaways.

## Builder (r01) in short
Brick walls 1.05 m inside the FID 235 drip line; truncated 28.8 deg hip roof in barrel tile, deck 17.91; coffered
soffit with paired brackets; S portico from the dossier; E face 6 + portal + 8 bays at 3.345 m (modeler fit on s04,
deviates from the dossier's 6+1+6 at 4.15, see change_log once written); W face an EST mirror with a centre door;
flat-roofed north wing with blind openings, NE projection, junction penthouse, west landing + ramp.

## Next steps
1. When the chain finishes: read MTHW_BUILD_SUMMARY + `r01/fresh_open.json`, cache copies, review renders,
   matched comparisons, change_log, status, commit r01.
2. Fix visible defects, then the first independent primary review.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
- `tools/mthw_build_diag.py`: read-only dry run of the builder (never saves).
- `tools/mthw_api_probe.py`: Blender 5.2.3 node-socket / boolean-solver probe.
- `tools/sheet.py`, `tools/make_rev_spec.py`, `tools/views_rev.json`: comparison sheets and revision chain specs.
