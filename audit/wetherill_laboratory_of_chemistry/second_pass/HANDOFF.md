# Wetherill Laboratory of Chemistry: second-pass handoff

Agent conversation: `7bf5eb53-f13f-46ee-80d3-fdb5f27cfe6d` (Rossen batch, rank 4). Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any restart).

## State (2026-12-07)

- Phase: research. No revisions built yet; asset on disk = base (first pass) SHA `e94d053c69ce3ca462e0bbee0f44f8c395c39e880964c72c9b8425ef847790c7`.
- Baseline: `baseline_next30/fresh_open_check.json` done (root name is `AssetRoot_wetherill_laboratory_of_chemistry`, 362 objects / 338 meshes, no libs, no external images). 13-view baseline render into `baseline_next30/`.
- Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry\` (refs/, web/, scripts/, assets/).

## Key findings so far

- Real roof = perimeter ring of red/brown hipped roofs with many silver exhaust stacks around a flat central roof (equipment + penthouse). First pass has a flat roof: wrong.
- South facade: limestone base story + 3 brick stories (top shorter windows), classical central limestone pavilion with 6 Ionic pilasters, 3 doors at top of broad stairs, 5 field reliefs (ANALYTICAL ... PHYSICAL), frieze "WETHERILL LABORATORY OF CHEMISTRY", scientist name panels (FARADAY, GIBBS, PASTEUR, RAMSAY | BERZELIUS, BUNSEN, CURIE, DALTON).
- East: glazed connector to Brown Lab (Brown not modelled). North: brick service wall with loading opening.

## Next steps

1. Finish baseline render; commit.
2. Research: tiles + GIS ring overlay, LiDAR height segmentation, facade opening schedules, interior evidence; write reference_index.json, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md, interior_layout.md; commit.
3. Build r01 (builder `modular/buildings/second_pass/build_wetherill_laboratory_of_chemistry_second_pass.py`), render, review.
