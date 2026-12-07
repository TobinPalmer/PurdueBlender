# Lambertus Hall second pass: HANDOFF

Agent: Rossen second-pass agent, conversation `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (re-read after any restart).

## State

- Phase: research. Baseline done (`baseline_next30/`). No revision built yet.
- Base asset SHA `2dfe8e5e...7b4` (first pass, 8.0). No AssetRoot; stray brush library link (gp_draw) present.

## Notes / gotchas

- `sp_render.py` with a *relative* output dir writes to `C:\audit\...` (drive root). Always pass an **absolute** output dir.
- `inspect_blend.py` does not list the brush library (Blender drops it on load). Verify with
  `python <cache>/scripts/scan_blend_strings.py <asset> "Program Files" essentials_brushes-gp_draw`.
- Scratch scripts: `cache/lambertus_hall/scripts/` (contact.py, scan_blend_strings.py, dl.py, page_images.py).
- Downloaded photos: `cache/lambertus_hall/img/` with `cache/lambertus_hall/img_manifest.json`.

## Next steps

1. Research: higher-zoom aerial tiles; BSA project-story PDF images; photo search for north/east facades; write interior_layout.md, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md, reference_index.json.
2. Build r01 with a new builder `modular/buildings/build_lambertus_hall_second_pass.py` (AssetRoot, evidence-based facades, improved interior, no libraries).
3. Render, change log, commit, primary review.
