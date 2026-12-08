# Wetherill Laboratory of Chemistry: second-pass handoff

Agent conversation: `7bf5eb53-f13f-46ee-80d3-fdb5f27cfe6d` (Rossen batch, rank 4). Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any restart). Mode: exterior_and_interior.

## r02 READY FOR REVIEW 2026-12-08 ~06:42Z (builder turn 1 of the coordinator workflow)

- r02 asset sha `6e18481186d414e33e2c3a72d99dd34ad7d0ff695dbd699e8d5016b1d18ce7af` (14,104,180 B; cache copy
  `assets/r02_6e18481186d4.blend`). First session built + fresh-open + probe + gate PASS, then stopped mid render_extra;
  second session `--steps extra,sp` (log `cache/.../session_r02b_blender.log`) rendered 38 extra + 13 official views,
  SHA unchanged. `make_package.py r02 --prev r01` wrote 14 comparison sheets. change_log r02 entry written.
- Next reviewer folder: `audit/wetherill_laboratory_of_chemistry/second_pass/review_r02` (review 1 of 3 this session;
  the workflow spawns reviewers). After it: fix findings -> r03 (start with the per-floor CAD layouts below).

## RESUMED 2026-12-08 ~05:15Z (addendum SESSION_2026-12-08: coordinator workflow spawns reviewers, cap 3 reviews)

- r01 review never finished (no result.json); its partial folder was committed in ff558d40 and does not count.
- Building the frozen r02 builder as-is (`build_..._second_pass_r02.py`, identical to builder_src assembly apart
  from CRLF; dry run OK, 389,468 faces, 112 materials) in one run_blender session:
  `blender_session.py --rev r02 --scale 0.6 --samples 12 --gate-min 0.1`, logs `cache/.../session_r02.log` and
  `session_r02_blender.log`. Then `make_package.py r02 --prev r01 --skip-sp --skip-extra --scale 0.6 --samples 12`.
- The per-floor CAD layouts below (resume point of the pause) are deferred to r03, after review 1 of r02.

## PAUSED 2026-12-08 ~03:20Z (coordinator: the user paused all agents)

- Official asset is still **r01** (sha 7d83dc50..., 12,674,201 B); do not overwrite it until
  `review_r01/result.json` exists. r01 primary reviewer `e5663b36-7288-4c4d-9931-c93399e5cb48` has no
  result yet; told to PAUSE (kill its queued render job C, write `cache/.../review_r01/RESUME_NOTE.md`).
  Its drafts are in `cache/wetherill_laboratory_of_chemistry/review_r01/` (draft scores ext 7.25 / int 7.35).
- r02 builder committed in e0e4f785 (passes `safe_build.py r02`, NOT built or rendered): colours from the r01
  review, C6 Brown-link breezeway (door 1H02 at y 7.49 + 5 Row D windows, CAD F1), S5 stair removed, F1 vestibule
  and 116B/D/F offices; earlier r02 work in 6bdb006e / 83d570ef (roof equipment, library, 281, WTHR 200 ...).
- Killed while still queued (never started): preview3 (`preview_session.py`, builder `_r02.py`, out-blend
  `cache/.../assets/r02_preview.blend`, out `cache/.../renders/r02_preview3`, `--views top_roof --cams
  scratch/cams_r02_p3.json --scale 0.6 --samples 8`, timeout 5400). No Blender process of mine is running.
- **Resume point:** per-floor CAD layouts for r02 (the r01 floors use a generic corridor ring). CAD readings so
  far: F3 and F4 have NO north corridor (y 17.7..19.6) and no east corridor north of the middle corridor; F2
  has the north corridor only west of x ~17.9 (NE block 216/217); F2-F4 middle corridors run east through the
  east range to the Brown link door; F5 is an open attic (column grid ~6.3 m) with rooms 535/537, 560-562, 565,
  501-505 + corridor 599A, 506/596A, 513, 516, elevator 599Q (x 13.8..18.1, y 8.7..14.6), stair 599J (S3).
  Order: F5, F4, F3, F2, F1 (114 one room; 199T/182A under the rake). Then safe_build, commit, ONE preview
  (top_roof + plan cuts + library/roof cams), docs, and the r02 official chain once result.json exists.
- Re-queue first after resume: the preview above (after the layout batch passes safe_build).

## State 2026-12-07 ~23:50Z (after the 22:10Z server restart)

- The restart killed the queued r01 session; the coordinator committed my WIP (c26aa3e0). Relaunched the one-slot
  r01 session at 22:25Z (`blender_session.py --rev r01`, builder `..._second_pass_r01.py`, logs
  `cache/.../session_r01.log` and `session_r01_blender.log`). At ~23:00Z it had built, passed the fresh-open check
  and the monitor gate, and rendered the extra views through `int_2h01_east`; the sp_render set and
  `make_package.py r01` follow in the same task. Its outputs (`r01/fresh_open_check.json`, `r01/extra/`, the asset)
  are NOT verified or committed yet.
- r02 builder committed in a116f915 (not built): room 281 West Study Lounge (`builder_src/p6b2_commons_west.py`,
  from `leighty_commons_1.jpg` / `_3.jpg`), portal head +2.6 and west parapet per Commons photo 1, S2_2/S2_3
  partition removed on floor 2, step '281 lounge' in p7 and in `tools/dry_run.py` (that file has its own step list:
  add every new build step to both), `blender_session.py --builder` picks `..._second_pass_<rev>.py`.
  `safe_build.py r02`: dry run OK, 350,960 faces, 98 materials, static checks clean.
- New `deviations.md`: deliberate deviations, estimates, and the open r02 candidates (WTHR 200 18 rows + balcony
  + ceiling 10.2; tiered 104/160/172; SW stair; per-wall court windows; Mellon Library; connector breezeway; roof
  overruns).
- Research conflict: the RR10 proof sheet `sources/south_west_wing_5_names_proof.jpg` says the SW wing has 7
  columns (model: 7, two blank panels), but research README.md:173-175, research discrepancy_checklist.md:9 and
  interior_layout.md:126 still say 5 columns / no blank panels. RESEARCH REQUEST 11 asks the lead to reconcile.
- Next: when the r01 task ends, verify (SHA, fresh-open, gate crop, every render, package), cache copy,
  change_log r01 entry, status.json, commit; then the int_281 / m_commons camera edits in render_extra and the
  make_package pair; then the r01 primary reviewer (none started yet).

## State 2026-12-07 ~18:25Z (resumed after the 15:25Z reboot; split research mode since 17:37Z; superseded)

- Asset on disk: still the r01 draft `847190a3...` (11.65 MB, committed in e1cece0; its fresh-open check is
  `r01/fresh_open_check.json`). NOT the final r01: builder_src has edits not yet built - p2 darker red-brown brick
  (photo sRGB ~118/47/37), p5 E court monitor as a 4-box ring curb outside the glass instead of the solid block (fix
  attempt #1 for the black monitor panes seen in the r01_test4 cut plan; root cause NOT confirmed), render_extra
  matched-view suns.
- Also in builder_src since 18:00Z (assembled r01 builder 3615 lines; `tools/dry_run.py` OK, NOT built yet; the queued
  session builds whatever is assembled when its slot starts): p6b lobby remodel per `audit/wetherill_lab/reference_commons.jpg`
  (marble_dark cladding + piers instead of the oak wainscot, 2-step coffer with cove light strips, 8 glass-cylinder
  pendants; the new `mat_marble` / `mat_reeded` node code has not run in Blender yet); p6a SE stair S7 from the 2006
  plan hatch (hole (32.6, -20.075, 36.4, -17.825), walls y -20.175 and x 36.5, door y -18.95 in the x 29.6 corridor end
  wall, room SEL removed from `rooms_of`; dry-run probe of the S7 box on floors 1-4: only stair/core/partition faces);
  p6c3 corridor light runs shortened (strips poked 0.045 m through the x +-29.5 / y 19.6 end walls) + S7 landing lights.
  The SW plan stair stays omitted: its mid-landings would cross the west window column at s 8.9 (y -20.11..-18.61).
- The r01 build, fresh-open check, probe, monitor gate, render_extra (33 views, scale 0.6, 12 spp) and the official
  sp_render set run in ONE Blender session: `tools/blender_session.py` (writes `r01/session_steps.json`), queued
  17:52Z through run_blender with `--timeout 21600 --wait 28800` (queue ~23 deep, 5 slots). Logs:
  `cache/.../session_r01.log`, `cache/.../session_r01_blender.log`. Afterwards: `tools/make_package.py r01 --skip-sp
  --skip-extra --scale 0.6 --samples 12` (comparisons, before/after, render_meta.json) and the gate crop
  `cache/.../renders/r01_gate/crop_monitor.png`.
- If the session dies: read `r01/session_steps.json` (finished steps), stop any leftover
  `run_blender.py --building wetherill...` python process, `assemble_builder.py r01`, relaunch (command in Builder).
- Monitor gate: the session stops after the gate render if the mean display value in the monitor is < 0.10 (black).
  Then find the root cause from the PROBE lines (object/material hit at the monitor points) and make fix attempt #2;
  if that fails too, record both attempts instead of guessing again.
- Research (brief 1.7): research lead `c89286f2-b2f6-4067-95d4-93a61be95db4` owns the dossier folder,
  `second_pass/sources/` and `reference_index.json`; I commit with git_sync `--paths` only. Sent RESEARCH REQUEST 1-8.
  RESEARCH READY 36dbbfc1: `research_report.md` (10 ranked gaps; top: east facade schedule; Commons/lobby finishes,
  where first-pass `audit/wetherill_lab/reference_commons.jpg` shows dark burgundy veined stone piers, a stepped
  coffered ceiling with cove light, pendants and a frosted-glass study counter, unlike r01's oak wainscot).
- No reviewer started yet.
- Lesson: to stop a queued Blender job, also stop the `run_blender.py --building wetherill...` python process.

## Paused 2026-12-07 ~15:15Z (superseded)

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
- Render helpers (never save): `tools/render_extra.py` (interior views, glazing/detail close-ups, plan/axo/section cutaways via in-memory bisect), `tools/contact_sheet.py`, `tools/probe_points.py` (ray probes at the monitor + overlap list).
- One-slot session (current way): `python audit/second_pass_rossen_next30/tools/run_blender.py --building wetherill_laboratory_of_chemistry --timeout 21600 --wait 28800 --log <cache>\session_rNN_blender.log -- --python <ABS tools\blender_session.py> -- --rev rNN --scale 0.6 --samples 12 --gate-min 0.1`, then `python audit/wetherill_laboratory_of_chemistry/second_pass/tools/make_package.py rNN --prev <previous> --skip-sp --skip-extra --scale 0.6 --samples 12`.

## Known deviations / open items

- Basement not modelled (no evidence of plan; below grade).
- SW and SE stairs of the plan not modelled (slots used by rooms SWL/SEL); candidate fix.
- Bounds grew vs the first pass (x -39.33..39.37, y -38.05..31.79, z -0.62..22.60) because the facades follow the researched ring + 0.66 m cornice; footprint matches the research, explain in change log.

## Next steps

1. When the session ends: read the build/fresh/probe/gate lines, the new SHA, `r01/fresh_open_check.json` (must be for the new SHA), the check sheets; fix defects (a rebuild keeps the r01 name until it is reviewed).
2. make_package r01, change_log r01 entry (SHA, MB, counts, cache copy, brick + monitor before/after), status.json, commit (`--paths`, own files).
3. Primary review r01 (fresh reviewer, brief section 10 incl. the new rule 1 line), then fix findings + research answers -> r02.
