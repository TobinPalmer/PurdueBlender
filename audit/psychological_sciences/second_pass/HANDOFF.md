# psychological_sciences (PSYC): second-pass handoff

Agent: Rossen second-pass agent, conversation `0873d7ff-89d4-4212-823e-213a9930e5b8`. Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6). Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any compaction).

## Resumed 2026-12-08 ~02:22Z (coordinator UNPAUSE)

- The r02 chained job from the Paused entry below was re-queued unchanged at ~02:22Z (queue position 4 of 4). The builder is as committed in 02502a3b.
- RESEARCH REQUEST 11 (text in the Paused entry) sent to the research lead at ~02:23Z; coordinator told `RR-PENDING psychological_sciences 11` (leads do not wake from modeler messages).
- RESEARCH ANSWER 11 arrived 02:47Z (lead commit b1b475e2) and went into the builder before the queued job started (~03:00Z; py_compile, signature check and a plain-Python polygon check pass; not yet run in Blender): the 14.50 shelf is a LiDAR artifact (retracted); neck north edge y 19.12 (was 19.6); the NE strip's upper west face at x ~31.5 over the main deck (was 32.384), with the step-over ladder moved along; two white goosenecks on the neck deck at (29.0, 18.0) and (29.6, 17.8); stem east wall stays at -3.06 (the lead retracted its -2.0).
- If interrupted again: re-queue the same job (Paused entry, "Re-run first").

## Paused 2026-12-08 ~01:25Z (coordinator request: halve running agents)

- Stopped at: r02 builder final (docstring updated, py_compile + signature check pass) and committed with this entry; the queued r02 job (task-1960, still waiting for a slot at queue position 15 of 26) was killed before it started, so no r02 build, render or output exists and nothing is partial. No reviewer subagent is running (the r01 reviewer `05d51d88-5eb7-464d-9aa0-ba38b9725e35` is finished; do not reuse it).
- Re-run first: the one chained r02 job: `python audit/second_pass_rossen_next30/tools/run_blender.py --building psychological_sciences --timeout 10800 --wait 36000 --tail 40 -- --python audit/psychological_sciences/second_pass/tools/rev_pipeline.py -- r02 "<cache>\assets\r00_baseline_d7ea1a71cb28.blend" "<WC>\modular\buildings\psychological_sciences.blend" "<WC>\audit\psychological_sciences\second_pass\r02" --matched-views "file:<WC>\audit\psychological_sciences\second_pass\tools\r02_all_views.txt"`. Then make_comparisons (r02 vs r01), change_log r02, status, commit, fresh primary reviewer `review_r02`.
- Not sent yet (the pause says no messages to other agents): RESEARCH REQUEST 11 to the research lead `c9682f05-3ba2-43a1-97ac-33c4e6c784e1`: (a) is the 14.50 "NW neck shelf" real or a median artifact of interleaved 12.6 deck / 16.3-16.45 coping returns, the neck's north edge (~19.15 vs 19.6 modelled) and the 2 goosenecks' position and height; (b) the NE strip proper's west face (x ~31.45 vs 32.38 modelled); (c) the stem east wall (LiDAR coping x -2.94..-3.05 vs the lead's S-face span starting at x -2.0).


## Status 2026-12-08 ~01:10Z (r02 re-queued after the 00:53Z restart)

- The 00:53Z server restart / force-cancel killed the queued r02 job before it got a slot; nothing was built and no r02 outputs exist. The same chained job was re-queued at ~01:08Z (queue position 16 of 16; 15 of 26 at ~01:20Z).
- Builder additions made while the job waits (the build reads the builder when the job starts, so they are part of r02; py_compile + static signature check against sp_kit pass, not yet run in Blender): main parapet ring without the NE-strip/neck edges (local `roof_parapet`), split NE-strip / neck parapet rings with metal caps, neck south-wall door 0.9 x 2.1 m at x ~29.8, step-over ladder at x ~32.4 (sizes ESTIMATE), penthouse metal cap (research answer 10a + the lead's EARCH-2622 zoom).
- Still not modelled: the lead's 14.50 "NW neck shelf" (raw LiDAR shows interleaved 12.6 deck and 16.3-16.45 coping returns, so the ~14.5 cell medians look like an artifact; RESEARCH REQUEST 11), the 2 goosenecks, drains/crickets.

## Status 2026-12-07 ~23:55Z (r02 queued, split research mode)

- r02 job: one chained main-lane job (build -> fresh open -> 13 official views -> 24 matched views from `tools/r02_all_views.txt`), queued since 22:35Z after the 22:10Z server restart (queue position ~9 of 28 at 23:50Z). Command: the rev_pipeline line below with `r02`, `--timeout 10800 --wait 36000` and `--matched-views "file:<WC>\audit\psychological_sciences\second_pass\tools\r02_all_views.txt"`. The r02 builder has not run in Blender yet; a static call-signature check against `sp_kit.py` (232 calls) found no mismatch.
- Builder r02 includes the research lead's RESEARCH ANSWER 9/10 (lead commit ad513529, builder commit d11769c6): lantern sizes from the lead's w004 measurement, a narrow blank coffer at the north-face east end, stem shaft top 16.27 under a dark hood, NE-strip roof hood, 9 west-wing roof curbs; and D8/D9 (2e33ab92): NE strip without F1 slots, vestibule metal copings.
- Not modelled yet (r03 candidates, research answer 10a): NE neck split with the 14.50 NW shelf, 2 goosenecks, step-over ladder at x 32.38, S-facing bulkhead door (needs a gap in the merged main parapet), drains/crickets.
- If interrupted: re-queue the same job; when it finishes run `tools/make_comparisons.py <r02> --baseline <r01> --prev-label r01 --label r02`, write the r02 change_log entry, update status.json, commit with `git_sync --paths`, then spawn a fresh primary reviewer `review_r02` from `review_prompt_template.md`.

## Status 2026-12-07 ~18:25Z (r02 in progress, split research mode)

- **Split research mode** since 17:38Z (brief 1.7). Research lead `c9682f05-3ba2-43a1-97ac-33c4e6c784e1` (Gemini Pro) owns `research/second_pass/buildings/psychological_sciences/`, `second_pass/sources/` and `second_pass/reference_index.json`. This agent does no primary web research and commits only with `git_sync --paths`. RESEARCH REQUESTS 1-7 were sent ~17:42Z; the lead reported `RESEARCH READY ab440528` (8 gaps) and registered EVENTS-PSYC-2022 (main-block E face) and PEIRCE-P1 (stem W face left of Peirce Hall).
- r01: exterior 6.1 (`review_r01/`, primary, reviewer `05d51d88-5eb7-464d-9aa0-ba38b9725e35`, finished).
- r02 builder `modular/buildings/build_psychological_sciences_second_pass.py` (REV='r02'): E face from the EVENTS-PSYC-2022 camera solve (`tools/measure_events_e.py`, `research/events_e_solve*.json`); colours from `tools/sample_colors.py` -> `research/events_colors.json`; N/S corner module layouts; stem W face precast from PEIRCE-P1; F4 metal cap; F4/stem extents from the LiDAR. Matched views `m_events_e`, `m_peirce_p1`, `c_e_windows` added to `tools/render_matched.py`.
- If interrupted: re-run the r02 build (command below, add `--skip-official --matched-views ...`), then the official views with `--skip-build`, make_comparisons, change_log, status, commit, and a fresh primary review `review_r02`.

## State at r01 (2026-12-07 ~12:05Z)

- Phase: **in_review**. Current revision **r01**, SHA-256 `3e2648a40998623975a577ac57243449a93e7eb2928f2a05831184567c3c3c28` (289,360 bytes), exact copy `cache/psychological_sciences/assets/r01_3e2648a40998.blend`.
- r01 is described in `change_log.md`; renders in `r01/` (13 official views), `r01/matched/` (6 matched + 8 close-ups), `r01/comparisons/` (7 reference pairs, 13 before/after vs `baseline_next30/`), `r01/contact_sheet.jpg`.
- Primary review: `review_r01/` (spawned after the r01 commit). Reviewer prompt template: `review_prompt_template.md`.
- First-pass baseline: SHA `d7ea1a71...`, `baseline_next30/` (committed b49ebbb), cache copy `r00_baseline_d7ea1a71cb28.blend`.

## How to rebuild / re-render (one Blender slot)

```
python audit/second_pass_rossen_next30/tools/run_blender.py --building psychological_sciences --timeout 5400 --tail 30 -- --python audit/psychological_sciences/second_pass/tools/rev_pipeline.py -- rNN "<cache>\assets\r00_baseline_d7ea1a71cb28.blend" "<WC>\modular\buildings\psychological_sciences.blend" "<WC>\audit\psychological_sciences\second_pass\rNN"
python audit/psychological_sciences/second_pass/tools/make_comparisons.py "<WC>\audit\psychological_sciences\second_pass\rNN" --label rNN [--baseline <prev rev dir>]
```

Change `REV` in the builder first. The pipeline copies the builder to `..._rNN.py`, records SHA/size, makes the cache copy, writes `fresh_open_check.json`, `asset_inventory.json`, `pipeline_log.json`, the 13 views and `matched/`. Flags: `--skip-build`, `--skip-official`, `--skip-matched`, `--matched-views`, `--res`, `--samples`.

## Evidence summary

- Research deliverables: `reference_index.json`, `coverage_matrix.md`, `discrepancy_checklist.md` (D1-D13), `viewpoint_log.json`, dossier `research/second_pass/buildings/psychological_sciences/README.md` (second-pass section with the opening schedule and LiDAR heights).
- Registered photos: w004 (N face east part), w001/w022 (N face west part), k7_006 (N face), s7_001 (from WSW), k7_005 (cartoon N elevation), PSYC-V1 (vestibule colour). PSYC-V2 / P1 / building1.jpg show **Peirce Hall** (D1).
- Heights: LiDAR 2018 (z0 189.80): wing 4.4, main + stem 12.6 (coping 13.0-13.3), NE strip 16.0, F4 17.0, penthouse ~20.

## Open items / ideas for later revisions

- Matched cameras for w004 and s7_001 are only approximate (the reference views look closer and wider); refine if a reviewer asks.
- k7_006 / w001 suggest deeper window recesses and chunkier separators (precast fins) between panes than r01's thin mullions.
- The cartoon (k7_005) shows a tall brick element with a chimney at the west end and draws the 4th floor east part light grey; w001 shows brick at the west part. Unresolved; r01 uses brick for the whole 4th floor.
- NE door: OSM node (32.92, 21.5) sits in the re-entrant corner; r01 puts the door on the NE corner east face (the cartoon shows a door at the east end of the north elevation).
- Interior status cutaways (brief 1.6) on the final revision into `interior_status/`.
