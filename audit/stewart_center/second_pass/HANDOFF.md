# stewart_center second pass: HANDOFF (Rossen agent 19ed0924)

Updated 2026-12-07 15:13Z.

## Paused 2026-12-07 15:13Z (coordinator pause request: laptop restart)
- Stopped right after the r01 test build; the preview render was killed (partial).
- **Valid:** test build of the current builder (commit 95912e6 + this commit):
  `cache/stewart_center/assets/test_build.blend`, sha 698c992eb3af..., BUILD_OK, 1121 objects, 1.56 MB,
  oob 0, notes [], seats Loeb 1011 (743 + 268), Fowler 388, Theatre 300; bbox X[-74.3, 64.25] Y[-51.79, 44.2] Z[0, 24.0].
  Report: `cache/stewart_center/assets/test_build_report.json`. Log: `cache/stewart_center/logs/test_build.log`.
- **Partial (re-run):** `cache/stewart_center/preview_c/` has only plan_f2.png (1 of 14 views).
- **Re-run first:** the preview render (command below). No reviewer has been launched yet (none to resume).
- `audit/stewart_center/second_pass/change_log.md` is a DRAFT for r01: the `{SHA}`, `{BYTES}`, `{OBJS}`,
  `{MESHES}`, `{LIGHTS}`, `{VERTS}`, `{BX}/{BY}/{BZ}`, `{CREATED}` and `{MOVED}` placeholders are filled after the official build.

## State
- Mode exterior_and_interior (wave 1). Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0).
- Builder: `modular/buildings/build_stewart_center_second_pass.py` (~2030 lines). Run on the exact base copy
  `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`:
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- <base copy> --python modular/buildings/build_stewart_center_second_pass.py -- --out <ABS out.blend> --report <ABS report.json>`
  It deletes the first-pass exterior families (GIS/South/Ext/North/...), rebuilds all faces, roofs and the
  interior shell, moves/refits every first-pass interior object (none deleted), adds new interior geometry
  through a (group, material) accumulator (objects `STW2_<group>_<mat>`), purges, packs and saves compressed.
- Interior evidence renders: `audit/stewart_center/second_pass/tools/render_interiors.py` (plan cuts with a
  cut-plane fill light, sections, interior views, glazing close-ups, aerial; `--matched` builds the 17
  photo-matched cameras from `viewpoint_log.json`). Never saves the blend.
- `tools/compose_matched.py` (photo vs render side-by-sides; untested), `tools/contact_sheet.py`.
- Reviewer prompt template (rules copied verbatim from brief section 10):
  `audit/stewart_center/second_pass/review_prompt_template.md`.
- Below-grade Ground/Basement documented in `interior_layout.md` §4 (brief §1.5 rule); nothing below z = 0.
- No official revision built yet; no reviews yet.

## Next steps
1. Preview (after the restart):
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- <C>\assets\test_build.blend --python audit/stewart_center/second_pass/tools/render_interiors.py -- --out <C>\preview_c --views plan_f2,plan_f3,int_theatre,int_loeb_stage,int_loeb_lobby,int_corridor,int_hsse,sec_theatre_x20,int_over_theatre,int_trustees,int_classroom,int_hsse_upper,int_lounge,int_preevent --samples 16 --scale 0.5`
   (`<C>` = `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center`, absolute paths).
   Contact sheets, fix cameras/exposure/clashes.
2. Official r01 build to `modular/buildings/stewart_center.blend` (report to `audit/stewart_center/second_pass/r01/build_report.json`),
   copy builder to `..._r01.py`, fresh_open_check, cache copy `r01_<sha12>.blend`.
3. r01 renders: sp_render 13-view set (ABSOLUTE out dir), render_interiors full set + `--matched`,
   compose_matched comparisons, before/after sheet vs `baseline_next30`, render_meta; fill change_log r01; status.json; commit.
4. Primary review r01 (new reviewer, template above), then iterate r02+.

## Open findings / watch list
- Plan cuts: merged accumulator objects cannot be hidden per level; the fill light fixes the dark floors.
- Theatre ceiling rebuilt (light slots + 40 downlight cans); int_theatre was black before; verify in the preview.
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).
