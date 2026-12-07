# knoy_hall second pass: handoff

Updated 2026-12-07 11:20 EST. Agent conversation a13ac93f-37d1-4e5b-b2b7-fd857a1ca218. Mode: exterior and interior. Target 10/10 both; acceptance 9.5/9.5 plus a confirmation review (brief 1.1).

## Paused 2026-12-07 15:12Z (coordinator pause for laptop restart)

- Asset on disk = r01 `2dfb059b...` (unchanged, byte-identical to `cache/knoy_hall/assets/r01_2dfb059bc7f3.blend`).
- `r01/` is complete for the official 13-view sp_render set (9 views from the 12:59Z run, 4 eye views re-rendered 14:44Z; `render_settings.json` covers the eye views), plus `fresh_open.json`, `build_log.json`, `inspection.json`, `base_inventory.json`.
- **Partial / missing:** `r01/extra/` (the extra-view run was killed at the pause; its 22 partial JPEGs were moved to `cache/knoy_hall/iter/r01/extra_partial/` and are not trusted), `r01/comparisons/`, `r01/render_meta.json`.
- **Re-run first:** `tools/finalize_rev.ps1 -Rev r01 -Src cache/knoy_hall/iter/r01c/knoy_hall_r01c.blend -BuildLog cache/knoy_hall/iter/r01c/build_log.json -ExpectSha 2dfb059b... -SkipFresh -SkipSp -Note "..."` (extra renders, match and before/after sheets, render_meta), then commit and spawn the r01 primary reviewer.
- No reviewer has been spawned yet (no reviewer conversation to resume). The main builder already holds the r02 brick-colour change; the `_r01` builder copies are the true r01 builders and must not be overwritten.

## State

- Phase: **r01 finalized, primary review next.** Asset on disk = r01, SHA `2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5` (exact copy `cache/knoy_hall/assets/r01_2dfb059bc7f3.blend`). r00 base: `cache/knoy_hall/assets/r00_45e8c72b9620.blend`.
- r01 = iteration build r01c (`cache/knoy_hall/iter/r01c/`), builders `modular/buildings/build_knoy_hall_second_pass_r01.py` + `build_knoy_hall_geometry_r01.py`.
- r01 folder: `build_log.json`, `fresh_open.json`, official 13-view sp_render set, `extra/` (matched, close, glaze, cut, interior views from `tools/render_knoy_extra.py` + `tools/knoy_views.json`), `comparisons/`, `render_meta.json`.
- `tools/finalize_rev.ps1 -Rev rNN -Src <iter blend> -BuildLog <iter log> -ExpectSha <sha>` does copy, cache copy, builder copies, reopen, sp_render, extra renders and sheets in one call.
- Review prompt template: `tools/reviewer_prompt_template.md` ({REV}, {SHA}, {TYPE}, {FOLDER}).

## Iteration loop

1. Edit `modular/buildings/build_knoy_hall_second_pass.py` / `build_knoy_hall_geometry.py`.
2. Build into `cache/knoy_hall/iter/rNNx/` with `run_blender.py ... -- <r00 base> --python <builder> -- --out <abs> --log <abs>`; check with `render_knoy_extra.py --views ...` at 700 px / 8 samples.
3. Finalize with `finalize_rev.ps1`, update `change_log.md`, `status.json`, this file; commit with git_sync; spawn a fresh primary reviewer.

## Open items

- S/W/N/NW opening schedules are estimates (no public photos; blocker recorded in status.json).
- Ideas if reviewers flag them: warmer/more saturated brick, darker walk concrete, stair-core lighting, match_1125 camera.
