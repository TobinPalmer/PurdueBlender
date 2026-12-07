# Potter Engineering (potter_engineering) second pass: HANDOFF

Agent conversation: 1463f8f8-c3e0-48b5-8ca0-fa6236444b1b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: audit/second_pass_rossen_next30/AGENT_BRIEF.md (authority). Mode: exterior_and_interior (wave 1).

## Paused 2026-12-07 ~15:12Z (coordinator pause request: laptop restart)
- Stopped at: r02 builder edits and r02 documentation done (committed with this entry); **r02 NOT built yet**.
  The queued r02 build (build_check.json) was killed while it waited for a Blender slot, before it started, so there
  are no partial r02 outputs. The asset on disk is still r01 (SHA 13f74122cf42..., verified 14:44Z).
- No reviewer subagent exists (r01 was never reviewed). No timers pending.
- Re-run first: the r02 build (command below, `rev=r02`), then check r02/build_report.json (world_bounds z min >= 0,
  below_grade counts, objects, no_mat), r02/fresh_open.json, coplanar_analyze `--ground -0.02`, and the check sheets.
- Then: cache copy assets/r02_<sha12>.blend, snapshot_builder.py r02, final_renders.json rev=r02, finalize_renders.py
  r02 --baseline baseline_next30, change_log r02 entry, status.json (in_review, r02, SHA), commit, fill the SHA into
  review_prompts/r02_primary.md (placeholder `__SHA__`), spawn the primary reviewer.

## State
- r01 (SHA 13f74122cf42d254cd7c7dcdd4c749ffd827da8e69ffee6980b120a7954817ef, 174 objects; cache copy
  cache/potter_engineering/assets/r01_13f74122cf42.blend; snapshot modular/buildings/build_potter_engineering_second_pass_r01.py)
  was built and committed but **never reviewed**: its final renders were killed at 13:07Z (user force-cancel; only 6 of
  13 official PNGs in cache/renders/r01/official, partial, ignore) and it is superseded by the brief 1.5 ruling
  (commit 2ef0d01): fully below-grade levels are documented, not modelled.
- r02 = r01 minus everything below z = 0:
  - ext_a: `ZF = 0.0` (foundation boxes start at grade; tower foundation prism skipped).
  - ext_b: plaza plinth walls from grade, 1S05 foundation prism skipped, build_foundation_extras() (B044/B038A walls,
    sunken dock apron) not called.
  - int_a: `BELOW_GRADE = False` -> LEVELS F1/F2/F3; S1S04 floor opening closed; mezzanine deck, rails and shelving
    skipped; tower stairs start with a D floor at F1 (pairs F1-F2, F2-F3); 1S04/MS04/1S05 interior flights skipped;
    elevators from z 0 with stops F1+ (1E01 F1-F3, 1E02 F1).
  - lib: `clip_below_grade()` safety net in finalize() (drops faces below z 0, clips crossing faces, counts per bucket
    in GRADE_STATS -> build_report "below_grade"). Ideally it reports nothing clipped.
  - main: REVISION "r02".
- Docs already updated for r02: interior_layout.md "Below grade (not modelled: sp_render ground constraint)" section,
  discrepancy items 4/12/14/17/18, coverage_matrix rows, dossier README second-pass section.
- Render tools: render_details.py (mezzanine plan cut removed; mezzanine interior replaced by int_area160_workshop_F1 -
  verify that camera lands inside area 160), finalize_renders.py (no basement/mezzanine plan pairs; grade group
  optional), plans/final_renders.json (grade step removed).

## How to run
- Base asset SHA-256: db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f (first pass). Exact copy:
  cache/potter_engineering/assets/base_db9c22c8cd12.blend. The builder STARTS FROM THIS BASE FILE (keeps the 33
  first-pass room-205 vignette objects, +3 mm; replaces everything else).
- Builder: modular/buildings/build_potter_engineering_second_pass.py (main) + modular/buildings/second_pass/
  build_potter_engineering_{lib,ext_a,ext_b,int_a,int_b,int_c}.py.
- ONE-SLOT PIPELINE (Blender slots are the bottleneck): tools/pipeline.py runs several steps in one Blender session.
  Plans in tools/plans/:
  - build_check.json: build -> reopen -> fresh_open_check (rNN/fresh_open.json) -> coplanar_export -> quick check
    renders (cache/diag/check_rNN*). Run:
    `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering --timeout 3600 -- <cache>\assets\base_db9c22c8cd12.blend --python <wc>\audit\potter_engineering\second_pass\tools\pipeline.py -- <wc>\audit\potter_engineering\second_pass\tools\plans\build_check.json rev=rNN`
  - final_renders.json: official 13 views (sp_render.py) and details (render_details.py: interiors, glazing, matched,
    plans, sections) -> cache/potter_engineering/renders/rNN/. Start blend = the asset. Then
    `python audit/potter_engineering/second_pass/tools/finalize_renders.py rNN --baseline baseline_next30`.
- After a good build: copy the asset to cache/potter_engineering/assets/rNN_<sha12>.blend (from a process), then
  `python audit/potter_engineering/second_pass/tools/snapshot_builder.py rNN` (writes the ..._rNN.py snapshot).
- Coplanar resolver (lib.resolve_coplanar) with float64 mean normals; QA: tools/coplanar_export.py + coplanar_analyze.py
  (`--ground -0.02` from r02). r01 had 8 remaining pairs (invisible or sub-0.03 m2).
- ALWAYS pass ABSOLUTE output paths to Blender render/save calls. Every command starts with Set-Location <wc>.
- tools/point_probe.py = plain-Python ray probe on the coplanar faces JSON (face_probe.py hangs on the full asset).

## Open findings
- No reviews yet.
- Discrepancy item 19 (east face line: fins on the GIS line 58.3; LiDAR returns reach ~59.2) recorded, unresolved.
- North face: window AC units are visible in a few upper-row windows in streetview_north_panels_service_2017 but are
  not modelled (candidate small fix).
