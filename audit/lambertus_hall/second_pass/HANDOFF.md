# Lambertus Hall second pass: HANDOFF

Agent: Rossen second-pass agent, conversation `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Re-read it after any restart. Mode: exterior_and_interior.

## Paused 2026-12-07 15:09Z (coordinator pause for the laptop restart)

- **Built:** r01 at 15:01Z (exit 0). Asset `modular/buildings/lambertus_hall.blend` is r01.
  - SHA-256 `8719cf4c06ec82a7d6bd3be170029f0f9612c34824651df882a7cdfea4ac3820`, 586,868 bytes.
  - Build log: objects 506, mesh_objects 505, rooms 143, libraries 0, brushes 0, scenes [Building_lambertus_hall], bounds (−4.371, −34.197, 0) .. (24.6, 35.736, 23.5).
  - Cache copy: `cache/lambertus_hall/assets/r01_8719cf4c06ec.blend`.
  - Builder copy: `modular/buildings/build_lambertus_hall_second_pass_r01.py`.
- **Not done (killed while it waited for a Blender slot):** fresh-open check, brush scan, official renders, extra renders, comparisons. No r01 render output exists yet.
- **Re-run first:** `powershell -NoProfile -ExecutionPolicy Bypass -File audit\lambertus_hall\second_pass\tools\run_rev.ps1 -Rev r01 -SkipBuild`. It skips the build and re-checks the SHA on disk (it must still be 8719cf4c…).
- **Then:**
  - fill the `@...@` placeholders in `change_log.md`;
  - update status.json (phase in_review) and commit;
  - spawn the primary reviewer (`tools/make_reviewer_prompt.py r01 <sha> primary review_r01`).
- No reviewer has been spawned yet, so there is no reviewer conversation to resume.

## State

- **Phase: building (r01 built, renders pending).** Research is done and written up:
  - dossier second-pass section in `research/second_pass/buildings/lambertus_hall/README.md`
  - `interior_layout.md` (now with the "Below grade (not modelled: sp_render ground constraint)" section), `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md` in the same folder
  - `audit/lambertus_hall/second_pass/reference_index.json` and `sources/` (made by `tools/make_sources.py`)
- **Baseline:** `baseline_next30/`. Base asset SHA `2dfe8e5e...7b4` (first pass, graded 8.0). It has no AssetRoot and a stray gp_draw brush-library link.
- **Pipeline tools:**
  - `tools/run_rev.ps1`: build, fresh-open, brush scan, sp_render, render_extra, tojpg, sheets, comparisons.
  - `tools/make_reviewer_prompt.py`: fills the template and pastes rules 1–13 verbatim from the brief.

## Key facts (details in the dossier)

- **Footprint:** GIS ring FID 433 (39 vertices). The south side is a party wall with the Dudley hinge (FID 432 strip).
- **Levels:** L1 0, L2 4.4, L3 8.4, L4 12.4, L5 16.2, roof 20.3, parapet 21.5. All estimates.
- **West face:** three brick segments.
  - Each has a tall bay of 7/7/8 lites with fins and an L5 ribbon.
  - The notches are glazed slots.
  - "LAMBERTUS HALL" letters on the S pier.
- **North and east faces:** plan-derived; no photos exist.
- **Roof:** duct, fan cluster, RTU and penthouse, positioned from the aerial.

## Notes and gotchas

- **sp_render output path.** `sp_render.py` with a relative output dir writes to `C:\audit\...` (the drive root). Always pass an absolute output dir.
- **Brush-library check.** `inspect_blend.py` does not list the brush library, because Blender drops it on load. Verify with `python <cache>/scripts/scan_blend_strings.py <asset> "Program Files" essentials_brushes-gp_draw`.
- **Plan crops.** Use `cache/lambertus_hall/scripts/plan_strip.py` (copy in `tools/`).
- **Downloaded photos:** `cache/lambertus_hall/img/`, listed in `cache/lambertus_hall/img_manifest.json`.
