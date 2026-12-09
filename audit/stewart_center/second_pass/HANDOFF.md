# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924, continued by builder 74e8b4c3)

## 2026-12-09 12:05Z update (r04 built; review 2 of 3 next)
- review_r03 (ext 8.9 / int 8.15, gates pass, not accepted) committed 16309b16e. All its findings were addressed in r04
  (see change_log r04). Only partial fixes, or not modelled:
  - Loeb lobby well below 0.0 (below-grade rule);
  - curved Loeb rear wall (deviation kept);
  - Admissions south-wall visit rooms (no new work);
  - mural stays 17.7 m long; its figure field is procedural (dark Voronoi), not a literal figurative copy.
- **r04 is the official asset**:
  - sha `0db1d493b2854cc1f95926df5857c4764e420df77cea4580180cdd37fd30f492`, 1216 objects, oob 0, notes [];
  - fresh_open_check clean; Blender 5.2.3 (r03 was also 5.2.3, so nothing from 5.3 was overwritten);
  - cache copy `assets/r04_0db1d493b285.blend`; builder snapshot `build_stewart_center_second_pass_r04.py`
    (sha 90e22615...).
- Renders in `r04/`: 13 sp views, 29 interiors, 21 matched, 34 comparison pairs, before/after vs r03.
- Next reviewer folder: `audit/stewart_center/second_pass/review_r04` (session review 2 of 3).
- Possible next steps:
  - foyer still reads bright (white plaster and marble);
  - Loeb cove lines are subtle;
  - the HSSE north wall sits about 8 m further north than the plan, so the 108.19 room is registered to the wall.

## 2026-12-09 07:20Z update (session 2026-12-08 addendum: 3-review cap, coordinator workflow spawns reviewers)
- The 2026-12-08 r03 jobs A/B never got a slot (killed by a restart). r03 was rebuilt from the frozen builder in ONE
  chain job (`run_revision.ps1 -Rev r03 -Prev r01 -Steps build,fresh,sp,int,matched -IntViews <29 views>`), non-staged.
- **r03 is now the official asset**: sha `f89b20617d0f1aecd725604dd4a010a41db9e923f42096043e20f63e35babe0c`, 1181 objects,
  oob 0, notes [], fresh_open_check clean, Blender 5.2.3; cache copy `assets/r03_f89b20617d0f.blend`. Renders in `r03/`
  (13 sp views, 29 interiors, 21 matched, 34 comparison pairs, before/after vs r01). No black seams visible in the sp set.
- Next reviewer folder: `audit/stewart_center/second_pass/review_r03` (review 1 of 3 this session).
- The live builder has small uncommitted-at-build r04 WIP (Admissions P plate, `wkst_pod`); it is NOT in r03.
- Old jobs/staging below (task-2520/2558, `r03b/`) are obsolete; `cache/r03b` and `r03/steps_override.txt` were removed.

Updated 2026-12-08 03:00Z (after the ~02:19Z server restart killed the staged r02 run task-2242).

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode, 1.8 (think-like-claude).
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/`, `audit/stewart_center/second_pass/sources/` and
  `reference_index.json`. Requests 1-14 answered (14 = research commit 5820e720). Leads do not wake from agent
  messages: after a request, also send the coordinator `RR-PENDING stewart_center <n>`.
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`; the coordinator
  pushes to origin/master (no per-building branches).
- Reviewer r01 `17d1c53d-bc51-40a4-a6a5-b2c4ae098a39` is finished (do not reuse; each round gets a new reviewer).

## State
- Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0); copy `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **r01** (official asset until r03 is verified) sha `329aa63f2959...b436`, 1121 objects. review_r01 (primary,
  committed d288a462): exterior 6.60, interior 7.30, gate `no_unresolved_material_discrepancy` failed.
- **r02** = builder with research answers 1-14 (exterior north face/dock, NE entrance, west setback, pavilion portals,
  east gable, south bays, decks; theatre facing west with 180 seats; Loeb lobby per answer 14; foyer north wall;
  attic 462; HSSE / Trustees / Welcome finishes). Built and rendered STAGED only (`r02/`, cache `r02/`, 1174 objects,
  oob 0). Not installed and not reviewed: the renders still showed black coplanar seams. Recorded as an unreviewed
  intermediate.
- **r03** builder (commit f9c5299b) = r02 plus:
  - section 98 coplanar twin-face resolver (`REP['twin_passes']`); offline test: 16,560 twin pairs -> 51 left
    (mostly horizontal limestone/limestone tops at z 9.8 and coping/brick at z 9.5);
  - West Foyer exterior: three separate deep limestone frames (centres -6.1/-2.5/1.1) in a brick recess, dark door
    leaves, light grille band, 4 x 2 upper grid, separate six-riser flights with limestone cheeks (ea_1324);
  - West Foyer interior: Land Grant mural (procedural `Mural`), stepped coffered ceiling with square downlights and
    3 area lights, diamond-insert terrazzo floor, plaster west lining, lit poster (ea_1350);
  - Fowler: 15 large round opal diffusers; Ringel: stub walls refit as one low white bench (open room);
  - Loeb_Balcony_Seats_1-3 parked inside the solid Fowler stage platform (may not be deleted);
  - six flat 9.1 m decks in Ballast; darker ribbed barrel `Tile`.
- Offline dry run of the r03 builder: BUILD_OK 1181 objects, theatre 180 / Loeb 1011 / Fowler 388, notes [].
  oob=2 there is the known dry-run double-move of first-pass objects (Ringel_Wall_* fit 28x); verify oob 0 in the real
  build_report.

## Running (queued ~02:43Z / ~03:10Z; ~23 jobs were ahead in the 5-slot queue)
- Both jobs build from the FROZEN r03 builder `cache/stewart_center/r03_builder_frozen.py` (sha256 AA1ED093..., same
  as commit f9c5299b) via `<cache rev dir>/builder_source.txt` (chain.py override files, read when the job gets its
  slot), so the live builder can be edited for r04 meanwhile. The build is deterministic, so both outputs must have the
  same SHA; check that before using the job B interiors as r03 evidence.
- Job A task-2520: `run_revision.ps1 -Rev r03 -Prev r01 -Steps build,fresh,sp,matched -Tag A` with
  `cache/r03/steps_override.txt` = `build,fresh,sp` (non-staged: writes the official asset). Logs
  `cache/stewart_center/logs/r03A_chain.log`, `r03_run_revision_A.log`.
- Job B task-2558: `run_revision.ps1 -Rev r03b -Stage -Steps build,int -Tag B -IntViews <15 views>` (own staged build
  in `cache/r03b/`, interiors in `cache/r03b/interiors` -> `audit/.../r03b/interiors`; move them to `r03/interiors`
  after the SHA check, then delete `r03b/` and `build_stewart_center_second_pass_r03b.py`).
- If a restart kills them: re-queue the same commands (the override files stay in place); then
  `run_revision.ps1 -Rev r03 -Prev r01 -NoChain` for the post-processing.

## Next steps
1. Verify r03: BUILD_OK, build_report oob 0, Z max <= 24.0, seats 180/1011/388, `twin_passes`, `notes` without
   mat_tile / mat_mural / mat_diamond / area-light fallbacks; fresh_open_check; inspect sp set + interiors.
2. change_log r02 + r03 entries, status.json, commit asset + `_r03.py` + `r03/`.
3. New primary reviewer r03 (template `review_prompt_template.md`, no scores, rule 1 skill line).
4. Prepare r04 while r03 is reviewed: Welcome offices 102A-E + conference room, Admissions offices, HSSE alcoves,
   NE block 1F corridor/offices, Loeb house fascia/coves/aisles, plaster linings with window openings in the Loeb
   lobby / Welcome / Admissions; RESEARCH REQUEST 15 (spandrel colour, pavilion window counts, West Foyer 4x3 vs 4x2
   grid and frame proportions, Room 462, dormer and NE court positions, 1913 east-face openings).

## Open findings / deviations
- Recessed west Loeb door bays (real doors flush, stairs project past the bounds), straight Loeb rear wall, well
  stopped at 0.0 (real floor -3.0), stair rooms to +5.2 only, fly tower south wall at Y 7.5 (research 7.2).
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).
- West Foyer frames keep the dossier heights (1.1-7.7) and 0.7 m gaps; ea_1324 suggests squatter frames (request 15).

## Restarts / pauses
- 13:07Z force-cancel, 15:25Z laptop restart, 22:10Z, ~00:53Z and ~02:19Z server restarts: all jobs stopped each time.
