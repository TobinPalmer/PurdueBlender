# knoy_hall second pass: handoff

Updated 2026-12-07 12:45 EST (17:45Z). Modeler conversation a13ac93f-37d1-4e5b-b2b7-fd857a1ca218. Mode: exterior and interior. Target 10/10 both; acceptance 9.5/9.5 plus a confirmation review (brief 1.1).

## Split research mode (brief 1.7, joined 17:38Z)

- Research lead (Gemini Pro): conversation `16d77049-5e1c-4132-8cf5-bcf1bada17ee`. It owns `research/second_pass/buildings/knoy_hall/`, `audit/knoy_hall/second_pass/sources/`, `reference_index.json`, and (handed over in this building) `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`. The modeler does not edit those files and does no primary web research.
- RESEARCH REQUESTs sent 17:40Z: 1 south face schedule; 2 west faces (bumps, service doors, BSA bsa_n248); 3 N/NW faces, tower, NE-end pane counts; 4 material colour references; 5 interior photos/plans, basement depth. Research lead's first gap report: `research/second_pass/buildings/knoy_hall/research_report.md` (commit 8f4aae83).
- Modeler commits always use `git_sync --paths <own files>`. On DONE also send the research lead `knoy_hall FINISHED`.

## State

- Phase: **r01 primary review.** Asset on disk = r01, SHA `2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5` (exact copy `cache/knoy_hall/assets/r01_2dfb059bc7f3.blend`). r00 base: `cache/knoy_hall/assets/r00_45e8c72b9620.blend`.
- r01 = iteration build r01c (`cache/knoy_hall/iter/r01c/`), builders `modular/buildings/build_knoy_hall_second_pass_r01.py` + `build_knoy_hall_geometry_r01.py` (never overwrite these).
- r01 folder: `build_log.json`, `fresh_open.json`, official 13-view sp_render set (9 views 12:59Z + 4 eye views 14:44Z), `extra/` (31 views: matched, close, glaze, interior; 900 px / 16 samples), `comparisons/` (8 matched sheets + before/after vs baseline_next30), `render_meta.json`.
- **Not rendered for r01:** the 16 plan/section/cut3d cutaways (Blender queue; reviewers render their own). Render them for r02 in a separate `-ExtraViews` chunk.
- The main builder `build_knoy_hall_second_pass.py` already holds the r02 brick-colour change.
- `tools/finalize_rev.ps1 -Rev rNN -Src <iter blend> -BuildLog <iter log> -ExpectSha <sha> [-ExtraViews a,b] [-ExtraTimeout 9000]` does copy, cache copy, builder copies, reopen, sp_render, extra renders and sheets in one call.
- Review prompt template: `tools/reviewer_prompt_template.md` ({REV}, {SHA}, {TYPE}, {FOLDER}); it carries the brief 1.8 rule-1 line and the below-grade rule.

## Iteration loop

1. Edit `modular/buildings/build_knoy_hall_second_pass.py` / `build_knoy_hall_geometry.py`.
2. Build into `cache/knoy_hall/iter/rNNx/` with `run_blender.py ... -- <r00 base> --python <builder> -- --out <abs> --log <abs>`; check with `render_knoy_extra.py --views ...` at 700 px / 8 samples.
3. Finalize with `finalize_rev.ps1`, update `change_log.md`, `status.json`, this file; commit with git_sync `--paths`; spawn a fresh primary reviewer.

## Open items

- S/W/N/NW opening schedules are estimates (no public photos; blocker in status.json; research lead is re-trying).
- r02 candidates: warmer brick (done in builder), darker walk concrete, stair B underside lighting, int_lab_L3 camera (views file), cutaway renders.
- Below grade: upper/lower basement, B029, G007 and the high-bay lab are documented, not modelled (brief 1.5); r01 min z is -0.15 m, no ground drop.
