# Mechanical Engineering second pass (Rossen batch): handoff

Updated: 2026-12-07 (agent 39cc46f6-be52-46b7-8f55-e8f13170cd6d)

## State

- Phase: research (no r03 asset yet). The asset on disk is still Tobin r02, sha e8439df6be09...
- Mode: exterior_and_interior (wave 1).
- Commits so far in this batch: 25f1120 (Rossen local r1-r5 reference import), e61ba27 (status.json), d7f3193 (baseline_next30 notes and fresh-open of Tobin r02), 8f257ca (13 interior gallery photos).
- Base decision: build r03 from Rossen local r5 builder (rossen_local_2026-10-30/build_mechanical_engineering_second_pass_rossen_local_r5.py), drop the RAIL building (separate asset), add the interior starting from the first-pass asset 546c12c (sha 06dd926b..., cached in cache/mechanical_engineering/base_assets/).

## Research done (cache only, still to be committed)

- Study 2015 (MSKTD) existing plans p42-p47 (basement..fourth) extracted to cache/study_x/x436..x446.
- Scholer Gatewood portfolio photos (atrium, tiered classroom, lab, exterior), Purdue ME history/reopening photos, Commons ME toys photo and c.1930-45 postcard.
- OSM neighbour positions in the ME local frame (WALC directly south of Gatewood; Brown EE east; MSEE north; Potter south).
- Esri z17 context mosaic; WALC-dossier 2017 elevated photo whose far-left building is probably the Gatewood west face (uncertain).
- Safety plans 2025 pages 11-15 are already in the repo at audit/complete_me/me_safety2025_page_11..15.png (from audit/complete_me/safety2025.pdf).

## Next steps

1. Copy downscaled source snapshots into sources/ (script drafted: cache/scripts/r03_sources_copy.py), commit.
2. Write reference_index.json (r03), coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md, dossier updates and interior_layout.md; commit.
3. Build r03 (exterior from local r5 with every local review_r01 finding fixed; interior from first-pass lineage), render the full set with absolute paths, change log, commit, primary review.

## Blockers

- None. (The harness permission gate of 06:28-06:47Z on 2026-12-07 was lifted by the coordinator at 06:52Z.)

## Metrology note (M02 = research/.../sources/commons_2024.jpg, read by eye, to be measured properly)

- Gatewood mall face, column next to the portal mass, linear ground->eave(16.0) scale: row 1 0.2-3.9, stone blocks top ~3.3, row 2 8.3-11.6, row 3 13.3-15.0 (linear values overstate mid heights by ~0.3-0.8 m for an upward-tilted camera).
- There is a tall blank brick band between the ground-floor windows and row 2 (double-height Gatewood floor 1). r5 gw rows (5.6-9.4, 10.6-13.0) are too low.
- 1932 SW end column in the same photo (eave 16.2): row 1 4.2-6.8, row 2 8.5-11.0, row 3 12.9-14.6 (linear). Gatewood row 2 sill is ~0.2-0.3 m below the 1932 row 2 sill, so Gatewood floor 2 ~= ME floor 2 (direct connection, per Purdue reopening news).
