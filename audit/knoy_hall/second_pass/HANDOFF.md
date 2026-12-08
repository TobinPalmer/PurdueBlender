# knoy_hall second pass: handoff

Updated 2026-12-07 19:15 EST (00:15Z Dec 8). Modeler conversation a13ac93f-37d1-4e5b-b2b7-fd857a1ca218. Mode: exterior and interior. Target 10/10 both; acceptance 9.5/9.5 plus a confirmation review (brief 1.1).

## Split research mode (brief 1.7, joined 17:38Z)

- Research lead (Gemini Pro): conversation `16d77049-5e1c-4132-8cf5-bcf1bada17ee`. It owns `research/second_pass/buildings/knoy_hall/`, `audit/knoy_hall/second_pass/sources/`, `reference_index.json`, and (handed over in this building) `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`. The modeler does not edit those files and does no primary web research.
- RESEARCH REQUESTs sent 17:40Z: 1 south face schedule; 2 west faces (bumps, service doors, BSA bsa_n248); 3 N/NW faces, tower, NE-end pane counts; 4 material colour references; 5 interior photos/plans, basement depth. Later: 6 and 7 (7 = ENT/SED L1 band: sill/head/panes, the light striped band, fascia projection, lettering), 8 and 9. REQUESTs 1-10 answered (REQUEST 10 = tower roof ladder/door, commit fa291a4d). Next request number: 11. Research lead's first gap report: `research/second_pass/buildings/knoy_hall/research_report.md` (commit 8f4aae83).
- Modeler commits always use `git_sync --paths <own files>`. On DONE also send the research lead `knoy_hall FINISHED`.

## State

- Phase: **r01 primary review running** (reviewer conversation `fe15887a-2049-4a04-9c54-883d113814fe`, folder `review_r01/`; do not change the asset or r01 renders until it returns). Asset on disk = r01, SHA `2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5` (exact copy `cache/knoy_hall/assets/r01_2dfb059bc7f3.blend`). r00 base: `cache/knoy_hall/assets/r00_45e8c72b9620.blend`.
- r01 = iteration build r01c (`cache/knoy_hall/iter/r01c/`), builders `modular/buildings/build_knoy_hall_second_pass_r01.py` + `build_knoy_hall_geometry_r01.py` (never overwrite these).
- r01 folder: `build_log.json`, `fresh_open.json`, official 13-view sp_render set (9 views 12:59Z + 4 eye views 14:44Z), `extra/` (31 views: matched, close, glaze, interior; 900 px / 16 samples), `comparisons/` (8 matched sheets + before/after vs baseline_next30), `render_meta.json`.
- **Not rendered for r01:** the 16 plan/section/cut3d cutaways (Blender queue; reviewers render their own). Render them for r02 in a separate `-ExtraViews` chunk.
- The main builders (`build_knoy_hall_second_pass.py`, `build_knoy_hall_geometry.py`, REV r02; commits 69a199c1, 236d6e5d) hold the r02 WIP: geometry r02 (west bumps removed, west step at y 4.85, LiDAR risers on D, PITCH module, porch to the v23 corner with the diagonal wall, ENT/SED 0.50 m recess, W_N entrance alcove); builder: strip windows with soldier-course aprons and mitred sill flashing, W_N alcove (4 dark leaves, side walls, soffit, sconce), recess walls/soffit, porch rebuild (paving, soffit, cheek wall, diagonal wall, 4 limestone seats, 6-bay storefront, vestibule), lobby closing wall behind the diagonal, walk-colour walk/stoops (roof doors no longer get stoops), W_N walk + 5 seats, PH_S louver/tan doors, roof hood, R3 duct + 4 curbs, PH_S caged ladder. Estimates are labelled in the code.
- The r02a build died in the 22:10Z restart; r02b was killed. Iteration job **r02d** (task-2220, queued 23:22Z, position 24 of 28 at 00:10Z) runs `tools/iter_driver.py`: build from r00 -> `tools/inspect_r02_checks.py` (min z, volume containment, ray hits) -> 21 views at 700 px / 8 samples (incl. int_stair_B, plan_L1/L2, sections, cut3d_L2), all into `cache/knoy_hall/iter/r02d/` (run.txt, build_log.json, checks.json, renders/). It reads the builder and `knoy_views.json` when its slot starts, so every edit must keep the builder runnable.
- **Interior r02 edits in the main builder** (estimates from the p24 massing-study plan, `audit/complete_knoy/2018-05-31_knoy_massing_studies.pdf` page 24, 4-anchor fit with `tools/p24_core_extract.py`, residuals 0.18-0.22 m; overlay check `tools/p24_overlay_parts.py`): set A = stair B remapped to x -16.55..-12.1, y -2.45..5.15 (floor landings north, mid landings south, stray pads removed), lift 2E01 at x -9.14..-6.98, y -0.80..1.80 (y1 shortened from 2.15 so the car clears the L4 glass; estimate), slab and ceiling holes for both; set C = stair-hall walls (L1-L4), core walls from p24 (L2-L4, W5 diagonal L2-L3), old first-pass stair/WC symbol lines removed (cut rects HALL_CUT/CORE_CUT + off-axis drops `drop_symbols`). Dry run 00:11Z: exit 0, 233 objects, partition_stats L2/L3 drop_symbol 10, drop_core_diag 4, added 12; L4 added 9.
- int_stair_B camera now stands on the L2 north floor landing looking south up flight 1.
- match_p38 camera in `tools/knoy_views.json` is now the solved p38 camera (47.9 mm, shift_y 0.146).
- `tools/finalize_rev.ps1 -Rev rNN -Src <iter blend> -BuildLog <iter log> -ExpectSha <sha> [-ExtraViews a,b] [-ExtraTimeout 9000]` does copy, cache copy, builder copies, reopen, sp_render, extra renders and sheets in one call.
- Review prompt template: `tools/reviewer_prompt_template.md` ({REV}, {SHA}, {TYPE}, {FOLDER}); it carries the brief 1.8 rule-1 line and the below-grade rule.

## Iteration loop

1. Edit `modular/buildings/build_knoy_hall_second_pass.py` / `build_knoy_hall_geometry.py`.
2. After every builder edit: `python -m py_compile` and the 4-second dry run in the express lane: `run_blender.py --building knoy_hall --quick --timeout 900 -- <r00 base> --python <builder> -- --dry --log <abs json>`, then `tools/summ_build_log.py <json> <txt>`. A crash inside a queued main-lane job costs hours.
3. Build into `cache/knoy_hall/iter/rNNx/` with `run_blender.py ... -- <r00 base> --python <builder> -- --out <abs> --log <abs>`; check with `render_knoy_extra.py --views ...` at 700 px / 8 samples.
4. Finalize with `finalize_rev.ps1`, update `change_log.md`, `status.json`, this file; commit with git_sync `--paths`; spawn a fresh primary reviewer.

## Open items

- S/W/N/NW opening schedules are estimates (no public photos; blocker in status.json; research lead is re-trying).
- r02 candidates: warmer brick (done in builder), darker walk concrete, stair B underside lighting, int_lab_L3 camera (views file), cutaway renders.
- Next builder edits (plan): D = polygon slab holes + tower-lobe freight hoistway 2E02 (door SE); E = REQUEST 10 tower roof (remove TW_ne_sw door, tan door + sconce on TW_sw_10, caged ladder on TW_13_ne); then lobby vestibule inner doors, low-contrast VCT, lab fit-outs, partitions pulled back from the NW_9_10 and D glass, PV, brick/mortar colours, dark-bronze copings (r01 reviewer draft findings).
- Below grade: upper/lower basement, B029, G007 and the high-bay lab are documented, not modelled (brief 1.5); r01 min z is -0.15 m, no ground drop.
