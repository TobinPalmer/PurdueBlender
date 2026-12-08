# PAUSED NOTES: american_railway_building r02 primary review (exterior-only)

Paused 2026-12-08 ~03:20Z on the modeler's instruction (the user paused all agents). No new Blender job will be queued until a resume message arrives. The render job already running (run_blender pid 34540, started 02:17Z) is being allowed to finish.

## Done

- SHA check: asset `modular/buildings/american_railway_building.blend` = `d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d` (expected), re-verified after the 02:16Z restart. Review copy `cache/american_railway_building/review_r02/american_railway_building_r02_copy.blend` has the same SHA. No .blend saved, the asset is untouched.
- Rules and dossier read: brief 1.6, 2-4, 10; modular/AGENTS.md review section; research_standard.md; think-like-claude section 11; reference_index.json (S01-S16), dossier README, findings_r02_requests.md, r02 change_log.md, discrepancy_checklist.md, coverage_matrix.md, HANDOFF.md, review_r01/review.md, S03/S05 fits, fresh_open_check.json.
- My own fresh open of the copy (express lane, exit 0) -> `cache/.../review_r02/fresh_open_copy.json`: collection + AssetRoot at identity, 314 objects, no linked libraries, no external images. Supports the reopen, collection and portability gates.
- My own inspection (exit 0) -> `inspect_copy.json` / `inspect_summary.txt`: opening counts and positions, frieze datums, tablet, date stones, storefront, yard extent, interior objects (16 hidden from render).
- References inspected myself (full frames + zoom crops): S03, S05, S10, S11, S12, S13, p.104, S14, S15, spoint_00, the modeler's r02 comparison sheets.
- `viewpoint_coverage.json` written in this folder (coverage per face, gaps G1/G2/G1b/G3 = 0.20 total).

## Renders in cache (`cache/american_railway_building/review_r02/renders/`, as of 03:20Z)

match_s03, match_s05, match_s10, match_s11, match_p104, approx_s12; elev_SE/NW/SW/NE; obl_S_cornerC, obl_E_cornerB, obl_N_cornerA, obl_W_cornerD; roof, roof_oblique; close_sw_tablet, close_sw_upper, close_sw_entrance, close_se_storefront, close_nw_louver, close_gate_cornerB; glaze_se_ground, glaze_nw_upper, glaze_sw_arch, glaze_se_storefront; cut_long, cut_cross, plan_ground, plan_upper (+ review_render_meta.json).

Still rendering in the running job: approx_s13_1926, close_sw_datestone, close_se_door_oblique, close_se_arches, close_se_corner_frieze, close_nw_alley_fromD, close_nw_alley_fromA, close_ne_face, close_ne_yard_above, close_cornice_cornerC, close_base_cornerC. The driver skips views that exist, so the same command resumes only the missing ones.

## Left to do (after resume)

1. Check review_render_meta.json for errors; re-render only failed/missing views (same command, skip-existing).
2. Run `cache/.../review_r02/make_sheets_r02.py` (plain Python + PIL) -> comparison sheets (cmp_s03/s05/s10/s11 + crop pairs, cmp_p104, cmp_s12, cmp_s13_1926, views_*) and colour_stats.json in this folder (each JPEG <= 2 MB).
3. Inspect the sheets; window-count table per face and floor; classify interior presence from the cutaways (expected 'partial').
4. Write evaluator.py -> result.json, then review.md; re-check the SHA; send the rule 13 message.

## Provisional observations (not final scores)

- r02 appears to fix every r01 item (frieze belts, SE storefront, tablet, keystones, corner blocks, water table, fence colour/height, roof vents); to be confirmed on my renders.
- Candidate small deductions: brick tone lighter/more orange than S03; lamp shades possibly oversize vs S03; SW upper glass tint vs S10 (clear) / S03; coverage gaps 0.20 (see viewpoint_coverage.json).
- Yard: the black slatted fence and grey unit visible in S03 beyond corner B back-project to ~5 m beyond the NE wall and up to ~3 m SE of the SE wall line, outside FID 110. Treated as site context or uncertainty, not a defect of the asset. The coverage matrix's reading 'black fence = NE/NW runs' is geometrically impossible from the S03/S10 stations.
