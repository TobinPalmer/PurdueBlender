# Lambertus Hall second pass: HANDOFF

Agent: Rossen second-pass agent, conversation `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Re-read it after any restart. Mode: exterior_and_interior.

## State

- **Phase: building.** Research is done and written up:
  - dossier second-pass section in `research/second_pass/buildings/lambertus_hall/README.md`
  - `interior_layout.md`, `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md` in the same folder
  - `audit/lambertus_hall/second_pass/reference_index.json` and `sources/` (made by `tools/make_sources.py`)
- **Baseline:** `baseline_next30/`. Base asset SHA `2dfe8e5e...7b4` (first pass, graded 8.0). It has no AssetRoot and a stray gp_draw brush-library link.
- **Next:** build r01 with `modular/buildings/build_lambertus_hall_second_pass.py`, which rebuilds from factory settings, adds AssetRoot, and has no libraries.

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
