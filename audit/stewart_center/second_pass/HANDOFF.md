# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924)

Updated 2026-12-07 23:00Z.

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode (joined 17:38Z), 1.8.
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/` (incl. `interior_layout.md`), `audit/stewart_center/second_pass/sources/`
  and `reference_index.json`. I don't edit them; evidence questions go as `stewart_center RESEARCH REQUEST <n>`.
  Requests 1-8 answered at b2a5515c (18:53Z); 9-13 answered in the dossier committed in fa23cbe8 (research_report:
  all 13 requests and gaps G1-G11 closed). Request 14 (Loeb lobby section) sent 22:00Z, resent ~22:55Z: open.
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`.
  Since 22:10Z there are no per-building branches: the coordinator pushes committed work to origin/master.
- Primary reviewer r01: `17d1c53d-bc51-40a4-a6a5-b2c4ae098a39` (folder `review_r01`). Stopped by the 22:10Z restart,
  asked to RESUME at ~22:35Z (it keeps its context and re-runs its killed Blender jobs).

## State
- Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0); exact copy `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **r01** = `modular/buildings/stewart_center.blend` sha `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436`,
  1121 objects, 1,559,318 bytes, fresh-open OK (`r01/fresh_open_check.json`). Cache copy `assets/r01_329aa63f2959.blend`.
  Builder copy `build_stewart_center_second_pass_r01.py`. r01 renders: 13-view sp set + before/after + contact sheet.
- **r02 WIP** (builder `modular/buildings/build_stewart_center_second_pass.py`, ~2470 lines; last commit ba49427b).
  Not yet built in Blender:
  - exterior, answers 1-8: north face + covered dock, NE dormers/vestibule/bays, west 3F windows, silver south frames
    + blinds, east doors; west vent top 24.0; main roof frustum without bottom cap; decks overlapping the south-range
    deck 3 cm lower (fixes the r01 black roof patches).
  - exterior, answers 9-13: south tall bays without transom bars; twin pavilion portals (off-white framed doors
    1.1-3.1, 2-light transom to 4.4, light-grey spandrel to 6.0, 2-2-2 3F windows); west setback X -57.5 with 3
    three-light 3F windows and X -43.4 with 1 window (Y -29.8); blank fly tower and blank 3F wall above the scene
    shop; Y 14.2 windows at X -12.5/-8.5/-0.5/2.8/6.2/9.5; NE north entrance = limestone ground storey with 2 pairs
    of white doors + transom on the stacks wall, open landing +1.1, 6 steps, E-W ramp from X 41.83, guard rails (no
    porch block, no awning); 1913 east gable pavilion (3-light 1F group, round-arched 2F/3F window, limestone
    pediment and tile gable roof; twin west gable roof); the 2 "E dormers" on the south range removed (orthophoto
    shows the gable facet there).
  - theatre faces west (screen X 12.4), 9 treads + rear cross-aisle, 180 taupe seats, oak panels, clouds, downlights.
  - pavilion 2F slabs (SOUTH2 = SOUTH3), rooms 202/204/206, 226 Work Room, Trustees 326 fit-out (carpet, cherry, seal).
  - HSSE (radial piers, carpet, herringbone disc, iDesk), Ringel oak floor.
  - Team Store storefront (2 glazed bays, header, gold lettering band), 110A storage, 3 round racks, 2 mannequins,
    linear LED strips + cans; south lobby 1H21 (cream terrazzo + inlay grid, 4 marble columns, red marble portal).
  - Welcome Center: first-pass emitters capped (screen 0.8, lamp 1.5, green glass 1.2; cause of the blown window in
    r01 `south.png`), maple / white desk finishes.
  - Attic 462 (archives/exhibit room X -40..-14, Y -18.5..-1.0: striped carpet, cream walls, cases, shelving, table).
- `tools/render_interiors.py`: int_theatre faces west; views int_teamstore, int_south_lobby, int_attic, glass_welcome;
  exterior check views ext_ne_north, ext_east_gable, ext_ne_aerial, ext_sw_pav, ext_se_pav, ext_west_setback, ext_north.
- Test chains (cache only, 8 samples, scale 0.45):
  - task-1673 (queued 22:29Z): build + 9 interior views -> `cache/stewart_center/test_r02a/` (log `logs/test_r02a_chain.log`).
  - task-1790 (queued 22:52Z): build + 8 exterior check views -> `cache/stewart_center/test_r02b/` (asset
    `assets/test_build_ext.blend`, log `logs/test_r02b_chain.log`).
- Pipeline: `audit/stewart_center/second_pass/tools/run_revision.ps1 -Rev rNN -Prev rMM [-IntViews a,b] [-Scale s]`
  (chain.py in ONE slot: build, fresh, sp, int, matched; then copies builder to `_rNN.py`, cache copy, sheets).
  Do not edit the builder while a chain runs. Post-processing only: `-NoChain`.
- Reviewer prompt template (rules identical to brief section 10, plus the 1.8 reviewer rule 1 line): `review_prompt_template.md`.

## Next steps
1. When the test chains end: check BUILD_OK, build_report (Z max <= 24.0, 180 theatre seats), the PNGs; fix.
2. Loeb lobby (stairs to 1S06/1S07 positions, 2H10 slab + overlook bays, clock) after RESEARCH ANSWER 14.
3. On review_r01: verify result.json (SHA, sums), commit it, update status.json, fold findings into r02.
4. Official r02 (`run_revision.ps1 -Rev r02 -Prev r01`, reduced interior list), docs, commit, new primary review r02.

## Open findings / watch list
- Loeb lobby: plan shows a 2H10 floor at +5.2 over the lobby strip, but photo ea_1355 shows the house wall panelled
  continuously from the canopy past the clock (REQUEST 14).
- Fly tower south wall kept at Y 7.5 (research 7.2; 0.3 m, within the CAD tolerance): note in the r02 change_log.
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).
- Resolved by answers 9-13: fly-tower 3F windows (blank), pavilion +5.2 slab edge (hidden by the grey spandrel).

## Restarts / pauses
- 13:07Z force-cancel, 15:25Z laptop restart, 22:10Z server restart: all jobs and subagents stopped each time.
  Test build task-1650 (queued 20:00Z) never got a slot before the 22:10Z restart; re-queued as task-1673.
