# Potter Engineering (potter_engineering) second pass: HANDOFF

Agent conversation: 1463f8f8-c3e0-48b5-8ca0-fa6236444b1b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: audit/second_pass_rossen_next30/AGENT_BRIEF.md (authority). Mode: exterior_and_interior (wave 1).

## State (updated 2026-12-07 ~10:50Z)
- Phase: building r01 (not yet reviewed). Research files done and committed (reference_index.json, coverage_matrix.md,
  viewpoint_log.json, discrepancy_checklist.md, interior_layout.md, dossier).
- Base asset SHA-256: db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f (first pass). Exact copy:
  cache/potter_engineering/assets/base_db9c22c8cd12.blend. The r01 builder STARTS FROM THIS BASE FILE (keeps the
  first-pass Room 205 vignette objects, replaces everything else).
- Builder: modular/buildings/build_potter_engineering_second_pass.py (main) + modular/buildings/second_pass/
  build_potter_engineering_{lib,ext_a,ext_b,int_a,int_b}.py. Run:
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering -- <cache>\assets\base_db9c22c8cd12.blend --python <wc>\modular\buildings\build_potter_engineering_second_pass.py -- <wc>\modular\buildings\potter_engineering.blend <wc>\audit\potter_engineering\second_pass\r01\build_report.json`
- Coplanar resolver (lib.resolve_coplanar): same-facing coplanar overlapping faces are clipped by rank (trim/glass/
  metal > coping/sills/membrane > walls > concrete). Offsets use the group's mean float64 normal (float32 vertex
  noise made thin faces drift ~2e-4 m and escape clustering). QA: tools/coplanar_export.py + coplanar_analyze.py.
- QA tools in audit/potter_engineering/second_pass/tools/: render_details.py (sections, plans, interiors, glazing,
  matched views), snapshot_builder.py (writes ..._rNN.py snapshot), coplanar_export/analyze, face_probe.py,
  resolver_debug.py.
- Grade renders: tools/sp_render_grade.py (batch tool). sp_render.py puts its ground at min z - 0.02, so the
  basement reads as a grey plinth in official renders (harness artefact, discrepancy item 17).
- ALWAYS pass ABSOLUTE output paths to Blender render/save calls. Every command starts with Set-Location <wc>.

## Next steps
1. Finish r01: check build/coplanar QA, low-res check renders, cache copy r01_<sha12>.blend, snapshot builder r01.
2. Final r01 renders (official, grade, details, comparisons, before/after) -> audit/.../r01/ (JPEG).
3. change_log.md r01 entry, discrepancy checklist item 19, status.json (in_review), commit via git_sync.
4. Primary review r01 (review_r01/), then fix findings -> r02 ... confirmation -> finish (brief 11).

## Open findings
- No reviews yet.
- Discrepancy item 19 (LiDAR overhang of the east fins: fins on GIS line 58.3 vs first-pass 58.87) open.
