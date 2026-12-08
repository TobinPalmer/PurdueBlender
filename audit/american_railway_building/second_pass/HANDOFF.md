# HANDOFF: american_railway_building (Rossen second pass, exterior-only)

Updated: 2026-12-07 ~22:40Z (after the 22:10Z server restart; the coordinator committed the WIP as 46e759f5, pushed to master in f4baef05). Read `audit/second_pass_rossen_next30/AGENT_BRIEF.md` first (sections 1.6 exterior-only, 1.7 split research mode, 1.8 think-like-claude, 10 reviewer rules).

## PAUSED 2026-12-08 03:19Z (user paused all agents)

- **Where I stopped:** r02 is built, rendered and committed (2531d3ac; asset SHA `d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d`, cache copy `assets/r02_d3daff2cde17.blend`). The primary review r02 is in progress.
- **Reviewer:** conversation `e363fdd4-b8c3-4797-bec7-cfd1bccacd1d` (revived once after the 02:16Z restart). Its render job (run_blender pid 34540, started 02:17Z, renders into `cache/american_railway_building/review_r02/renders/`) was already rendering at the pause and was allowed to finish. The reviewer was told to save partial notes in `review_r02/` and stop. Done so far: SHA check, asset copy, fresh-open and inspection of the copy, `review_r02/viewpoint_coverage.json`, most of its renders.
- **Partial outputs:** `review_r02/` (incomplete; no result.json yet). Nothing of the modeler's is partial.
- **Re-run first on resume:** message the reviewer to resume (it re-queues its render job if that was lost). Set status phase back to `in_review`. Do not change the asset or `r02/` until result.json is written.
- **Next after the review:** see "Next steps" below (r03 on the findings; my own S03 colour boxes show the brick slightly redder and more uniform than the photo: chroma R 0.505 vs 0.484, per-pixel std 0.07 vs 0.13).

## Mode and contacts

- **Exterior-only** (brief 1.6): only the exterior is scored; the interior gets a level (`interior_status`) at the end.
- **Split research mode** (brief 1.7, since ~17:40Z): research lead conversation `89c4112d-78de-450c-ba65-871ecf261f99` (Gemini Pro). It owns `research/second_pass/buildings/american_railway_building/`, `second_pass/sources/` and `second_pass/reference_index.json`; the modeler does not edit them and does no primary web research. Requests go as `american_railway_building RESEARCH REQUEST <n>: ...`. Requests 1-6 are answered in `findings_r02_requests.md` (commit 405cde47). At the finish send it `american_railway_building FINISHED`.
- Commit only with `git_sync.py --building american_railway_building --paths <own paths> -m "..."`.

## State

- **Phase:** in_review (r02 built and rendered; primary review r02 next).
- **Asset on disk:** r02. SHA-256 `d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d`, cache copy `cache/american_railway_building/assets/r02_d3daff2cde17.blend`.
- **r01** (reviewed 8.80): SHA-256 `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c`.
  - Cache copy: `cache/american_railway_building/assets/r01_fbd1abc7cfc2.blend`.
  - Baseline cache copy: `cache/american_railway_building/assets/r00_baseline_27999a009409.blend` (first pass, graded 8.5).
- **Commits:** f5a1ecd baseline, a289706 research, e35f9ef research checkpoint, 24c294e dev tools, 072a734 r01, d51b9c9 review_r01 + status, 1dbdf1e r02 WIP, 8265192 pause note, 46e759f5 r02e builder WIP (coordinator commit after the restart). No per-building branch any more: the coordinator pushes committed work straight to master.
- **Primary review r01** (`review_r01/`, reviewer conversation `7c7f1247-8bdb-4b00-8523-7aa7d4d563e6`): exterior **8.80** (windows 2.65, signature 1.90, proportions 1.95, materials 1.30, consistency 1.00); failed gate `no_unresolved_material_discrepancy`.
- **interior_status:** provisional `partial`; re-check with cutaways at the end (`tools/interior_cutaways.py`).
- **Dev builds of r02:** r02c complete (cache `dev/r02c`); r02d partial (build, fresh-open check and S03 only; killed after 3.5 h on an overloaded machine); r02e cancelled while still queued (no outputs).
- **Final r02 build** (first queued 22:35Z; that job reached queue position 1 and was killed by the 00:58Z server restart without starting; re-queued 00:58Z; finished 01:55Z, CHAIN_OK, PACKAGE_DONE) as ONE chained main-lane job (brief 4 "Current load"): builder + `tools/chain_rev.py` (fresh-open check -> S03 matched view at scale 1.0 -> all matched/close-up views at scale 0.6 into `cache/.../dev/r02_final` -> the 13 official views into `r02/`), then `package_rev.py r02 --prev r01 --skip-official --skip-matched` (frozen builder copy, comparison JPEGs, `r02/render_meta.json`). If it is lost, re-run exactly that (command in the chain_rev.py header; outputs `r02/`, `r02/fresh_open_check.json`, `cache/.../dev/r02_final`).

## r02 contents

See `r02/change_log.md` (15 rows; SHA placeholder `ASSET_SHA_PENDING`) and `discrepancy_checklist.md` (D04, D16-D24). In short: frieze belts, SE storefront, barn lamps (smaller domes in r02e), rectangular keystones, smaller corner blocks, three-stone serif tablet with a raised margin, both date blocks inscribed '1926' (0.41 x 0.29), brick hue correction, soldier water table on all faces, fence colours (khaki SE, dark NE/NW), measured roof vents and drain (S14), NW frieze louver (S11), SE landing pad and mat (S10/S14).

## Builder

- `modular/buildings/second_pass/build_american_railway_building_second_pass.py`, frozen per revision as `..._second_pass_rNN.py`. It starts from the baseline cache copy (SHA check), deletes the 402 first-pass exterior objects, keeps the 291 interior objects, removes the foliage library, rebuilds the exterior (RAILX_* objects) and writes the asset plus a cache copy `assets/rNN_<sha12>.blend`. `ARB_OUT` / `ARB_SUMMARY` env overrides send dev builds to the cache.
- **Building frame:** origin O = (-0.478138, -0.657878), rot z 39.37 deg; corners A = (+L/2, +W/2), B = (+L/2, -W/2), C = (-L/2, -W/2), D = (-L/2, +W/2), L 15.855, W 8.282; u per face: SE from C, NW from A, SW from D, NE from B. Building-frame x = -L/2 + u_from_SW(SE), y = -W/2 + v_from_SE.

## Tools

The tools are in `tools/`. Run them from the working copy, starting with `Set-Location <WC>;`.

- `dev_batch.py <tag> [--out <path>] [--views a,b|none] [--scale f] [--s03-scale f]`: build, fresh-open check, S03 matched render, crops and colour boxes, into `cache/.../dev/<tag>`. With no `--out` it writes the canonical asset and the cache copy.
- `chain_rev.py` (Blender side, run after the builder in the same job): `<asset> <official_out|-> <matched_out|-> [--foc json] [--s03 fit.json] [--s03-scale] [--views] [--scale] [--samples] [--official-views] [--res]`. Prints `CHAIN start/done/FAILED`, `CHAIN_SUMMARY`, `CHAIN_OK`; exit 1 if a step failed. Use it instead of `dev_batch.py`, which queues one job per step.
- `package_rev.py rNN [--prev rMM] [--skip-official] [--skip-matched]`: copies the builder, renders the 13 official views into `rNN/`, S03 at scale 1.0 and all matched/close-up views (`--views all`, scale 0.6) into `cache/.../dev/rNN_final`, comparison JPEGs into `rNN/comparisons/`, and `render_meta.json`.
- `render_matched.py` views include `close_nw_louver`, `close_se_pad_base`, `close_roof` (new in r02e) besides the S03/S05 matched views and the earlier close-ups.
- `s03_refresh.py rNN`, `interior_cutaways.py`, `crop_compare.py`, `compare_sheets.py`, fit and frieze scripts.
- Camera fits: `research_s03_fit.json` (v2), `research_spoint02_fit.json` (S05; source px = view px x 1.31).

## Next steps

1. Primary review r02 (`review_r02/`) running since 02:08Z: reviewer conversation `e363fdd4-b8c3-4797-bec7-cfd1bccacd1d` (if it was stopped by a restart, message it to resume). Do not change the asset or `r02/` while it runs. r02 committed in 2531d3ac.
2. Iterate (r03...) on its findings.
3. Fresh primary review (`review_r02/`), with the current reviewer rules 1-13 verbatim (rule 1 includes the think-like-claude line).
4. Iterate (r03...) until a primary review reaches 9.5 with every gate passing; then a confirmation review; then brief 1.2 / 1.3.
5. Finish: restore the best confirmed asset byte-for-byte, interior cutaways, README, TODO_handoff, final_report.md (skill section 10), status.json done fields, DONE to the coordinator, FINISHED to the research lead.

## Open items

- Not fixable without new sources: NE wall below the fence, yard equipment (generic), NW bays 1-4 post-2017 at ground level.
- Modelling limits: membrane slope not modelled (hidden by the parapet); landing pad curb not modelled (grade is flat at z 0).
