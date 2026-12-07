# Wetherill Laboratory of Chemistry: second-pass handoff

Agent conversation: `7bf5eb53-f13f-46ee-80d3-fdb5f27cfe6d` (Rossen batch, rank 4). Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any restart). Mode: exterior_and_interior.

## Paused 2026-12-07 ~15:15Z (coordinator pause request: laptop restart)

- CORRECTION to commit e1cece0's message ("unbuilt", "asset unchanged 65a3fff0"): that is wrong. Killing the
  rebuild task stopped its PowerShell but not its run_blender child, which got a slot at ~15:11Z and completed the
  build. The asset on disk (and committed in e1cece0) is the rebuilt r01 draft with all the edits listed below:
  SHA `847190a37c0bc5a17322dc1e846b541620aff5cd64477776c4b0fea624590e96`, 11.65 MB, 235 objects, 218 meshes,
  369,956 faces, 77 materials, 0 libraries, 0 file images, min-z violations 0, bounds unchanged
  (-39.33, -38.05, -0.62)..(39.37, 31.79, 22.60). Full build log:
  `.git/next30/logs/blender_wetherill_laboratory_of_chemistry_20261207_100103_253592.log` (`build_r01e.log` in the
  cache only has the slot-wait lines because its writer was killed).
- Edits in this build (builder_src): p2 brighter interior paints, `lobby_light`, `plaster_warm`; p6b warm lobby
  walls/panels/sconces, sculpture emission cap 1.0; p5 E court monitor deck = laylight with bars; p3b north recess row
  D panel at col 3 and louvered brick vents under rows C/B/A; `tools/render_extra.py` matched cameras m_north_service /
  m_northwest / m_northeast. change_log has bullets for them (SHA/MB placeholders still unfilled).
- NOT done for 847190a3: cache copy (cache still holds only `assets/r01_65a3fff0a364.blend`, the previous draft),
  fresh-open check (`r01/fresh_open_check.json` is still for 65a3fff0), quick renders (`renders/r01_test4` empty).
- No reviewer subagent has been started (no review in flight).
- Re-run first: verify the asset still hashes to 847190a3; copy it to `assets/r01_847190a37c0b.blend`; quick renders
  of m_north_service, m_northwest, m_northeast, int_lobby, int_hall200, int_commons, int_lab_n3, int_lab_w3,
  cut_plan_f2 (scale 0.5, 12 samples) + contact sheets; check them; then the fresh-open check, the full r01 package,
  change_log placeholders, status.json, commit, primary review r01.
- Lesson: to stop a queued Blender job, also stop the `run_blender.py --building wetherill...` python process.

## State (2026-12-07 ~11:00Z, superseded by the pause entry above)

- Phase: r01 built, being checked (fresh-open check + test renders), then the full r01 package and the primary review.
- Base (first pass) SHA `e94d053c69ce3ca462e0bbee0f44f8c395c39e880964c72c9b8425ef847790c7`; exact copy `cache/.../assets/base_e94d053c69ce.blend`.
- r01 asset SHA `08372398488fd8496873ecec2728452204e0c2de349925ff5fb8f681ca83ad5c` (11.19 MB, 229 objects, 212 meshes, 342k faces, 71 materials, 0 libraries, 0 file images); cache copy `assets/r01_083723984884.blend`. If r01 is rebuilt before its review, the SHA/cache name change; check `change_log.md`.
- Baseline: `baseline_next30/` (fresh-open check: 362 objects / 338 meshes, no libs, no external images; 13-view renders).
- Research: `research_notes.md`, `reference_index.json` (28 sources), `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `sources/`, dossier README section "Second pass (Rossen batch)", `research/.../interior_layout.md`.
- Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry\` (refs/, web/, scripts/, assets/, renders/).

## Builder

- Source parts: `second_pass/tools/builder_src/` in order p1_core, p2_materials_mesh, p3a_facade_kit, p3b_faces, p4_pavilion, p5_cornice_roof_courts, p6a_interior_shell, p6b_interior_spaces, p6c1_lab_kit, p6c2_lab_fit, p6c3_rooms_corridors, p7_cleanup_main.
- Assemble: `python audit/wetherill_laboratory_of_chemistry/second_pass/tools/assemble_builder.py rNN` -> `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass.py` (+ `_rNN.py` copy); runs static checks (exit 1 on problems).
- Build: `python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry -- --python modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass.py -- --base <cache base copy> --out <ABS asset path>`.
  The builder opens the base (SHA-checked), deletes the first-pass shell prefixes, rebuilds exterior + interior meshes by name, keeps/re-hangs the other first-pass objects (sculpture, rooftop units, Commons letters), checks bounds and z >= -0.62, purges and saves compressed.
- Render helpers (never save): `tools/render_extra.py` (interior views, glazing/detail close-ups, plan/axo/section cutaways via in-memory bisect), `tools/contact_sheet.py`.

## Known deviations / open items

- Basement not modelled (no evidence of plan; below grade).
- SW and SE stairs of the plan not modelled (slots used by rooms SWL/SEL); candidate fix.
- Bounds grew vs the first pass (x -39.33..39.37, y -38.05..31.79, z -0.62..22.60) because the facades follow the researched ring + 0.66 m cornice; footprint matches the research, explain in change log.

## Next steps

1. Check `r01/fresh_open_check.json` and the test renders in `cache/.../renders/r01_test/`; fix defects (rebuild keeps the r01 name until it is reviewed).
2. Full r01 package in `second_pass/r01/` (13-view sp_render, render_extra interiors/close-ups/cutaways, comparisons, before/after vs baseline, render_meta.json), change_log, status, commit.
3. Primary review r01 (fresh reviewer, brief section 10), then fix findings -> r02.
