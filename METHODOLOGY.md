# Photographic building review

**Every building must earn more than 9.0 out of 10 for its exterior and more than 9.0 for its interior.** Compare the original scores before rounding. A 9.0 fails. A 10 outside cannot offset a 9 inside. Rank the work by the lower score first and use README rank to break ties. Investigate missing or stale reviews before treating a building as complete.

This policy covers every campus library, including previous perfect scores. Keep ownership, technical checks, and the Tobin-only master and placement workflow in [AGENT.md](AGENT.md) and [modular/AGENTS.md](modular/AGENTS.md). A building review requires only its standalone library.

## Two levels of review

1. **Provisional screening** identifies where to work. Inspect the current saved model and available sources, give separate judgments to the precision supported, and describe the visible issue or evidence gap. A solo review always remains provisional. The [December baseline](audit/campus_photo_review/README.md) is a campus-wide screen. Its tenths are estimates, not measured accuracy percentages.
2. **Independent acceptance** requires a reviewer who did not build or edit the revision. The reviewer must reopen the file, inspect original images directly, obtain missing angles and score both rubrics before consulting prior grades. Only a current independent review passing every gate counts as verified.

## Evidence and comparison

1. Confirm the building, wing, address, construction phase and revision. Look beyond the original evidence packet for additional photographs. Start with Purdue departments, housing galleries, tours, archives, architects and contractors. Seek independent viewpoints. Record publisher, link, capture date when known, retrieval date, what the image establishes and any ambiguity. Link to third-party photos unless redistribution is permitted.
2. Cover each facade, corners, entrances, roof and service side. Inside, follow a route from the entrance through circulation and stairs to representative occupied rooms and defining spaces. Include distinct wings and floor types. For open venues and garages evaluate the actual occupied, service and circulation areas. Never award a default interior score.
3. Distinguish real photos from plans, composites, neighborhood views, proposed designs and model renders. An aerial can establish roof shape. It cannot verify a room. Do not count repeated crops as separate angles. Where evidence conflicts, check dates and renovations. Record areas with no direct support and keep coverage open.
4. SHA-256 the saved standalone file. Start Blender 5.3 with factory settings and automatic script execution disabled. Reopen without saving, check the collection, dependencies and bounds, and verify the hash again. Compare with the LFS object ID. Reuse views only with a documented connection to this revision. Any changed hash needs fresh inspection.
5. Align camera height and angle to the reference. Render opposing obliques, each elevation, roof, entry, eye-level interiors and a cutaway. Add closer views wherever a feature remains ambiguous. Save camera poses, lighting changes and image paths. Check dark, obstructed or misplaced probes from another position or inspect geometry before concluding that something is absent.
6. For each finding identify the reference, corresponding model view, observed difference, uncertainty and suggested correction. Separate missing evidence from visible defects. Correct supported discrepancies, save a new revision and repeat the review. Keep prior findings and hashes.

## Scoring

Use two independent ten-point sums for acceptance. Justify each award and deduction with evidence. Score the relevant equivalent feature for unusual buildings and document the choice.

| Exterior | Points | Interior | Points |
|---|---:|---|---:|
| Openings, rhythm, frames and glazing | 3 | Spatial layout, levels and circulation | 3 |
| Entrances and defining architectural features | 2.5 | Distinctive rooms, purpose and recognizable features | 2.5 |
| Proportions, wings, setbacks and roof | 2 | Furniture, equipment and fixtures | 2 |
| Materials, trim and depth | 1.5 | Materials, finishes and lighting | 1.5 |
| Consistency across elevations and obliques | 1 | Consistency along the walkthrough and between floors | 1 |

A 10 requires complete coverage without material discrepancies. The 9 range indicates a close match with localized issues, the 8 range repeated simplifications, the 7 range substantial mismatches, and the 6 range major layout or use errors. Below 6, describe missing or unusable portions explicitly. A confirmed absent interior earns zero. If evidence is insufficient to judge, leave the assessment incomplete. A score never substitutes for adequate coverage.

## Publication

- Save the dated report, evidence index, review views, criterion breakdowns, unresolved issues and evaluator output together. Keep prior reports addressable. Update the entry keyed by asset path in [results.json](audit/campus_photo_review/results.json) with the stable rank, name, `asset_sha256`, numeric `exterior` and `interior`, `finding`, `references`, `views`, repository-relative `report` link and `status`. Use `provisional` for solo work. The original entries link by rank to the baseline.
- For independent acceptance set `status` to `independent` and `review` to the repository-relative JSON result. Include `method` equal to `photo-v1`, `reviewer`, `reviewed_at`, `asset_sha256`, `exterior_score`, `interior_score`, criteria, evidence, reviewed views, findings, uncertainties, `gates` and `accepted`. The reviewer must confirm all five gates with boolean true values. These are `identity`, `coverage` of both sides, clean `reopen`, `portability` and `discrepancies` resolved. Grant acceptance only when both sums exceed 9 and all gates pass.
- Run `python3 scripts/update_readme_10_of_10.py` from the repository root. The historical filename is retained for compatibility. The table distinguishes numerical progress from verified acceptance. A missing file, changed digest or incomplete score cannot count. Publish the report, results and README together. For an independent 10 on both sides, also follow the gallery and naming rules in AGENT.md.
