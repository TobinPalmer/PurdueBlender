# Wetherill Laboratory of Chemistry: second-pass handoff

Agent conversation: `7bf5eb53-f13f-46ee-80d3-fdb5f27cfe6d` (Rossen batch, rank 4). Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any restart).

## State (2026-12-07)

- Phase: building r01. Asset on disk = base (first pass) SHA `e94d053c69ce3ca462e0bbee0f44f8c395c39e880964c72c9b8425ef847790c7`; exact copy in the cache `assets/base_e94d053c69ce.blend` (made by the builder run if missing).
- Baseline: `baseline_next30/` (fresh-open check: root `AssetRoot_wetherill_laboratory_of_chemistry`, 362 objects / 338 meshes, no libs, no external images; 13-view renders).
- Research done: `research_notes.md` (working notes with all measurements), `reference_index.json` (28 sources), `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `sources/` (22 downscaled snapshots), dossier README section "Second pass (Rossen batch)", `research/.../interior_layout.md`.
- Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry\` (refs/, web/, scripts/, assets/).

## Key decisions

- Levels: 1st -0.6, 2nd 2.6, 3rd 6.6, 4th 10.6, 5th attic 14.5, flat roof 17.5, basement -4.2.
- Roof: tile hipped band eave 14.9 -> curb 18.0 (6 m wide), flat roof 17.5, wells: W court (roof 3.3), WTHR 200 (roof 11.3), E court (roof 3.5-5.2).
- WTHR 200: bench at the north (1st floor), rake up to the 2nd-floor back doors on the south.
- Frieze "WETHERILL CHEMISTRY LABORATORY"; panels BOYLE (pavilion W), BERZELIUS (pavilion E), BUNSEN/CURIE/DALTON (E wing from the pavilion), FARADAY/GIBBS/PASTEUR/RAMSAY (W wing, placement assumed).

## Next steps

1. Write builder `modular/buildings/second_pass/build_wetherill_laboratory_of_chemistry_second_pass.py` (+ `_r01.py` copy); build, fresh-open check, cache copy.
2. Render full set + close-ups + interiors + comparisons into `second_pass/r01/`; change_log; commit.
3. Primary review r01 (fresh reviewer, brief section 10).
