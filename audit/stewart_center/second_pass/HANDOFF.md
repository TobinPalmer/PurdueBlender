# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924)

Updated 2026-12-07 22:45Z.

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode (joined 17:38Z), 1.8.
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/` (incl. `interior_layout.md`), `audit/stewart_center/second_pass/sources/`
  and `reference_index.json`. I don't edit them; evidence questions go as `stewart_center RESEARCH REQUEST <n>`.
  Requests 1-8 answered at b2a5515c (18:53Z). Requests 9-13 (19:10-19:29Z) and 14 (22:00Z, Loeb lobby section) open.
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`.
  Since 22:10Z there are no per-building branches: the coordinator pushes committed work to origin/master.
- Primary reviewer r01: `17d1c53d-bc51-40a4-a6a5-b2c4ae098a39` (folder `review_r01`). Stopped by the 22:10Z restart,
  asked to RESUME at ~22:35Z (it keeps its context and re-runs its killed Blender jobs).

## State
- Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0); exact copy `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **r01** = `modular/buildings/stewart_center.blend` sha `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436`,
  1121 objects, 1,559,318 bytes, fresh-open OK (`r01/fresh_open_check.json`). Cache copy `assets/r01_329aa63f2959.blend`.
  Builder copy `build_stewart_center_second_pass_r01.py`. r01 renders: 13-view sp set + before/after + contact sheet.
- **r02 WIP** (builder `modular/buildings/build_stewart_center_second_pass.py`, ~2390 lines; committed in 3c37a5d7,
  6cef8890 and the coordinator's fa23cbe8). Not yet built in Blender:
  - exterior: research answers 1-8 (north face + covered dock, NE dormers/vestibule/ramp/bays, west 3F windows,
    silver south frames + transoms + blinds, east doors), west vent top 24.0, main roof frustum without bottom cap.
  - theatre faces west (screen X 12.4), 9 treads + rear cross-aisle, 180 taupe seats, oak panels, clouds, downlights.
  - pavilion 2F slabs (SOUTH2 = SOUTH3), rooms 202/204/206, 226 Work Room, Trustees 326 fit-out (carpet, cherry, seal).
  - HSSE (radial piers, carpet, herringbone disc, iDesk), Ringel oak floor.
  - Team Store storefront (2 glazed bays, header, gold lettering band), 110A storage, 3 round racks, 2 mannequins,
    linear LED strips + cans; south lobby 1H21 (cream terrazzo + inlay grid, 4 marble columns, red marble portal).
  - Welcome Center: first-pass emitters capped (screen 0.8, lamp 1.5, green glass 1.2; cause of the blown window in
    r01 `south.png`), maple / white desk finishes.
  - Attic 462 (archives/exhibit room X -40..-14, Y -18.5..-1.0: striped carpet, cream walls, cases, shelving, table).
- `tools/render_interiors.py`: int_theatre faces west; new views int_teamstore, int_south_lobby, int_attic, glass_welcome.
- Test chain (cache only, task-1673, queued 22:29Z, waiting for a slot): build + 9 interior views at 8 samples
  into `cache/stewart_center/test_r02a/` (log `cache/stewart_center/logs/test_r02a_chain.log`).
- Pipeline: `audit/stewart_center/second_pass/tools/run_revision.ps1 -Rev rNN -Prev rMM [-IntViews a,b] [-Scale s]`
  (chain.py in ONE slot: build, fresh, sp, int, matched; then copies builder to `_rNN.py`, cache copy, sheets).
  Do not edit the builder while a chain runs. Post-processing only: `-NoChain`.
- Reviewer prompt template (rules identical to brief section 10, plus the 1.8 reviewer rule 1 line): `review_prompt_template.md`.

## Next steps
1. When the test chain ends: check BUILD_OK, build_report (Z max <= 24.0, 180 theatre seats), interior PNGs; fix.
2. Loeb lobby (stairs / 2H10 gallery / clock) after RESEARCH ANSWER 14.
3. On review_r01: verify result.json (SHA, sums), commit it, update status.json, fold findings into r02.
4. Official r02 (`run_revision.ps1 -Rev r02 -Prev r01`, reduced interior list), docs, commit, new primary review r02.

## Open findings / watch list
- Research answer 1 puts 7 small 3F windows on a wall at Y about 8.2 at X -37..-16.5; X -37..-26.5 fall inside the
  fly tower footprint (X -38.83..-24.46, Y 7.5..42.06): REQUEST 9 asks the research lead to re-check.
- Loeb lobby: plan shows a 2H10 floor at +5.2 over the lobby strip, but photo ea_1355 shows the house wall panelled
  continuously from the canopy past the clock (REQUEST 14).
- Pavilion 2F slab at +5.2 vs portal upper glazing 4.6-8.1: hide the slab edge (blinds / setback), don't move spandrels.
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).

## Restarts / pauses
- 13:07Z force-cancel, 15:25Z laptop restart, 22:10Z server restart: all jobs and subagents stopped each time.
  Test build task-1650 (queued 20:00Z) never got a slot before the 22:10Z restart; re-queued as task-1673.
