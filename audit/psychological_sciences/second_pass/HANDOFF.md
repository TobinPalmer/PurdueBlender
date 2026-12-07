# psychological_sciences (PSYC): second-pass handoff

Agent: Rossen second-pass agent, conversation `0873d7ff-89d4-4212-823e-213a9930e5b8`. Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6). Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any compaction).

## Paused 2026-12-07 ~15:15Z (coordinator pause for a laptop restart)

- Stopped right after the **r01 primary review returned: exterior 6.1/10**, not accepted. Failed gates: reference_coverage and no_unresolved_material_discrepancy. Interior presence: partial.
- Reviewer: `05d51d88-5eb7-464d-9aa0-ba38b9725e35`, finished; no need to resume it.
- `review_r01/` is complete and committed in the pause commit, and status.json records the review.
- **No partial outputs.** No Blender job, timer or reviewer is running.
- **First thing to re-run after the resume:** nothing needs re-running. Start r02:
  1. Fix the review_r01 findings in the builder: F4 west wall flush with the main-block west face and the corner pier removed; F4 footprint re-fitted to the LiDAR (W/E/S edges about 1 m out, S edge over the stem); stem east wall moved out to x about -1..-2; deeper ribbon reveals with projecting fins; a precast/brick shadow joint; glass reflection; lanterns raised; penthouse shifted east; stem exhaust unit lowered and the small roof unit added; V1 lettering.
  2. Set REV='r02' and run rev_pipeline.py (command below).
  3. Then make_comparisons, change_log, status, commit, and a new primary review `review_r02`.
- Coverage gap (finding 3): look for face-registered photos of the E face, the S courtyard, the stem faces and the west-wing N face.

## State (2026-12-07 ~12:05Z)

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
