# Math Sciences (math_sciences) — second-pass HANDOFF

Owner: Rossen second-pass agent (conversation 77675a53-9589-46d1-9714-53e7b87e4bd9). Coordinator:
caedf53d-cd98-484b-9f9e-864ecb70a98c. Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority).
Mode: **exterior-only** (brief 1.6). Interior kept as-is; record `interior_status` at the end (cutaways).

## State (update on every step)

- Baseline r00 `6b9b873d0f82…` (first pass, 8.1). Baseline renders: `baseline_next30/`.
- Research: `research/` (reference_index.json, coverage_matrix.md, evidence_notes.md), `opening_schedule.md`,
  `discrepancy_checklist.md` (18 rows), `viewpoint_log.json`, dossier README second-pass section.
- **r01** built: SHA-256 `604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77`, 580 objects, inside the
  manifest bounds, cache copy `cache/math_sciences/assets/r01_604fd8fde85f.blend`. Change log: `change_log.md`.
- r01 revision folder: being produced by `tools/make_revision.py r01 --prev baseline_next30 --coplanar <cache json>`
  (one Blender slot via `tools/multi_run.py`: fresh-open, 13 official views, close-ups, coplanar audit).
- Reviews: none yet.

## How to rebuild / render

- Build (always from the r00 cache copy; verifies BASE_SHA): `python audit/second_pass_rossen_next30/tools/run_blender.py
  --building math_sciences -- --python modular/buildings/build_math_sciences_second_pass.py` (helpers: `_sp_lib`,
  `_sp_tower`, `_sp_ground`). Quick iteration: `tools/iter_build.py <tag> --views a,b` (4 slots; slow).
- Revision folder: `python audit/math_sciences/second_pass/tools/make_revision.py rNN --prev <prev folder>
  [--coplanar <abs json>]` → prints `MAKE_REV_OK`. Uses ONE run_blender slot (multi_run.py); `--no-multi` = old way.
- Coplanar check: `tools/coplanar_audit.py` (Blender) + `tools/coplanar_summary.py <json> [prefixes]`.
  Overlapping coplanar exposed faces render black in Cycles — keep new geometry off existing planes.

## Next steps

1. When make_revision r01 finishes: check fresh_open_r01.json, the contact sheets, close-ups (NW/NE corners, vestibule,
   neck canopy, storefront interiors) and the coplanar summary. Fix and rebuild if a defect remains.
2. Update status.json (phase in_review, r01, SHA), commit with git_sync.
3. Primary reviewer r01 (brief §10 verbatim rules; folder `review_r01/`). Wait for its message.
4. Loop per brief §7 steps 6–7; confirmation reviewer at ≥9.5; then §1.2 / §1.3; finish per §11 with cutaways in
   `interior_status/`, README.md + TODO_handoff.md, DONE line to the coordinator.

## Open findings / human-review items

North faces and NW vestibule have no photo; 35.5 m element nature; east canopy depth (clipped at x 18.55);
louvre band extent; pane pattern (STATS vs HIST824); single-window positions (±0.4 m); south projection unit sizes;
RCAC 2025–26 east showcase window position.
