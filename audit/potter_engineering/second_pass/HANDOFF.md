# Potter Engineering (potter_engineering) second pass: HANDOFF

Agent conversation: 1463f8f8-c3e0-48b5-8ca0-fa6236444b1b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: audit/second_pass_rossen_next30/AGENT_BRIEF.md (authority). Mode: exterior_and_interior (wave 1).

## State (updated 2026-12-07 ~12:35Z)
- Phase: r01 BUILT (SHA 13f74122cf42d254cd7c7dcdd4c749ffd827da8e69ffee6980b120a7954817ef, 174 objects, 1,662,306 B;
  cache copy cache/potter_engineering/assets/r01_13f74122cf42.blend; snapshot
  modular/buildings/build_potter_engineering_second_pass_r01.py). Final renders running (final_renders.json, log
  cache/potter_engineering/diag/final_r01.log), then primary review r01 (prompt: review_prompts/r01_primary.md).
  Research files done and committed (reference_index.json, coverage_matrix.md,
  viewpoint_log.json, discrepancy_checklist.md incl. item 19, interior_layout.md, dossier README second-pass section).
- Base asset SHA-256: db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f (first pass). Exact copy:
  cache/potter_engineering/assets/base_db9c22c8cd12.blend. The builder STARTS FROM THIS BASE FILE (keeps the 33
  first-pass room-205 vignette objects, +3 mm; replaces everything else).
- Builder: modular/buildings/build_potter_engineering_second_pass.py (main) + modular/buildings/second_pass/
  build_potter_engineering_{lib,ext_a,ext_b,int_a,int_b,int_c}.py.
- ONE-SLOT PIPELINE (Blender slots are the bottleneck, waits 15-30+ min): tools/pipeline.py runs several steps in one
  Blender session. Plans in tools/plans/:
  - build_check.json: build -> reopen -> fresh_open_check (rNN/fresh_open.json) -> coplanar_export -> quick check
    renders (cache/diag/check_rNN*). Run:
    `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering --timeout 3600 -- <cache>\assets\base_db9c22c8cd12.blend --python <wc>\audit\potter_engineering\second_pass\tools\pipeline.py -- <wc>\audit\potter_engineering\second_pass\tools\plans\build_check.json rev=rNN`
  - final_renders.json: official 13 views (sp_render.py), grade set (sp_render_grade.py), details (render_details.py:
    interiors, glazing, matched, plans, sections) -> cache/potter_engineering/renders/rNN/. Start blend = the asset.
    Then `python audit/potter_engineering/second_pass/tools/finalize_renders.py rNN` -> JPEG set in rNN/ (official at
    the folder root, grade/, details/, comparisons/, before_after/, contact_*.jpg, render_meta.json).
- After a good build: copy the asset to cache/potter_engineering/assets/rNN_<sha12>.blend (from a process), then
  `python audit/potter_engineering/second_pass/tools/snapshot_builder.py rNN` (writes the ..._rNN.py snapshot).
- Coplanar resolver (lib.resolve_coplanar): same-facing coplanar overlapping faces are clipped by rank. Offsets use the
  group's area-weighted float64 mean normal. QA: tools/coplanar_export.py + coplanar_analyze.py (--ground -0.02,-4.38).
  Pairs 188 -> 27 -> 9 (Build C); NW lean-to end-cap overlap fixed in the builder after Build C.
- Grade renders: sp_render.py puts its ground at min z - 0.02, so the basement reads as a grey plinth in official
  renders (harness artefact, discrepancy item 17).
- ALWAYS pass ABSOLUTE output paths to Blender render/save calls. Every command starts with Set-Location <wc>.

## Next steps
1. Check the final r01 render set (r01/contact_*.jpg, r01/render_meta.json warnings); re-render bad detail views only
   (render_details.py --views, tool-only fix, asset unchanged).
2. status.json in_review, commit via git_sync (asset, r01/, snapshot, tools, change_log, HANDOFF, review prompt).
3. Primary review r01 (review_r01/), then fix findings -> r02 ... confirmation -> finish (brief 11).
- render_details.py fixes after the r01 check renders: ground plane hidden for interior cameras below Z1 (it had
  blacked out the mezzanine view), optional per-camera exposure (SE tower stair 3.0), west glazing camera moved onto
  the plaza deck. tools/point_probe.py = plain-Python ray probe on the coplanar faces JSON (face_probe.py hangs).

## Open findings
- No reviews yet.
- Discrepancy item 19 (east face line: fins on the GIS line 58.3; LiDAR returns reach ~59.2) recorded, unresolved.
