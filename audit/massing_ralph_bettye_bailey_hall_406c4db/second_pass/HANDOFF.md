# HANDOFF: Ralph & Bettye Bailey Hall (massing_ralph_bettye_bailey_hall_406c4db)

Modeler (Opus) conversation `3fc4a902-eab8-401f-8a2b-b1ca07c0aa0c`; research lead (Gemini Pro) `15f2a75e-8e91-46b0-b386-3a4658a7bc2c`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Mode: exterior-only (brief 1.6) + split research (1.7) + think-like-claude (1.8). No per-building branch: the coordinator pushes committed work to master (brief section 3).

## PAUSED (coordinator, 2026-12-08T01:22:28Z; user request to halve running agents)

Exact resume point:
- All work is committed. Official asset is still r01 (`852e1b35d5f0...`); r04 is frozen and not built yet.
- NO Blender jobs are queued. At the coordinator's request (2026-12-08T01:23:44Z) both queued jobs were KILLED before they started
  (task-1446 = job A: r04 build + official set + matched + cutaways + swatches; task-1447 = job B: baseline set).
  No run_blender process for this building remains, so no Blender work was done and the official asset is r01.
- ON RESUME, RE-QUEUE BOTH: job A (r04) AND job B (official baseline set + baseline cutaways). Job B is needed for
  compare_sheets and the baseline cutaways before the r04 primary review.
  - First confirm the official asset SHA is still r01 (`852e1b35d5f0...`; job A's guard step checks it too).
  - Job A is still specced for r04 (`jobs/jobA_r01_official.json`, rewritten 00:43Z); re-queue it with the
    same command from the repo root: `python audit/second_pass_rossen_next30/tools/run_blender.py --building <id>
    --timeout 14400 --wait 36000 --no-quick -- "<cache>/assets/r01_852e1b35d5f0.blend" --python
    "audit/<id>/second_pass/tools/driver.py" -- "audit/<id>/second_pass/jobs/jobA_r01_official.json"`
    (job B: `baseline_99e0f25c9028.blend` and `jobs/jobB_baseline_official.json`).
  - If the re-queued job A fails part-way: read the DRIVER_STEP lines; if the build step failed the official asset may still be r01
    (check the SHA before anything else).

## State (2026-12-08 01:25Z)

- Baseline SHA `99e0f25c9028...`; byte copy `cache/<id>/assets/baseline_99e0f25c9028.blend`; baseline inspect + fresh-open in `baseline_next30/`.
- Official asset is still r01: SHA `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452`, 37 objects; byte copy `cache/<id>/assets/r01_852e1b35d5f0.blend`. r01 has iteration renders only; superseded before review.
- r02 (23:14Z) and r03 (before 00:20Z) were frozen but NEVER BUILT: each was superseded by the next revision while job A was still queued. Frozen files are never edited.
- r04 = r03 + RESEARCH ANSWER 6, frozen before 00:25Z. Files: `modular/buildings/build_<id>_second_pass_r04.py` + `modular/buildings/second_pass/build_<id>_second_pass_{geom,part2,part3,part4}_r04.py`. SHAs are in change_log.md (r04) and in the job A guard. The working files equal the `_r04` files.
- r04 pre-build checks: compile, name check, dup check, geom `openings 43 errors []`, express probe `r04/probe_r04.json` (all checks true; AHU 384 v / 224 f closed).
- Flush F2 window path (never run in a full build) checked by code reading 01:13Z: part 2 passes the three flush windows to sp_kit Wing.opening like any other opening; Wing.opening/build never compare u with the edge length, the part past a notch corner lies over the open notch (no wall there) and _cut_flush cuts the same pockets into the notch infill (exercised by the r04 probe: 2 pocket backs). No crash path found, r04 left unchanged.
- Main-lane jobs (both `--timeout 14400`). The ~01:06Z server restart cancelled the 22:37Z queue entries (task-641/642, neither had started, no Blender work lost); re-queued 01:07Z, job A 17th of 17, job B 19th of 19:
  - Job A = background task-1446, spec `jobs/jobA_r01_official.json` (filename kept; rewritten atomically 00:43Z for r04). Steps: guard (official == r01 SHA + r04 SHAs) -> r04 build -> fresh-open `r04/fresh_open_r04.json` -> inspect `r04/inspect_r04.json` -> official 13 views in `r04/` -> 11 matched views `r04/matched` (`r04/cams.json`) -> cutaways (`interior_status`, prefix r04) -> LAST swatch panels `r04/swatches` (`jobs/swatches_r04.json`). Prints `JOBA_DRIVER_EXIT=`.
  - Job B = background task-1447, `jobs/jobB_baseline_official.json`: official baseline set -> `baseline_next30/` + baseline cutaways. Prints `JOBB_DRIVER_EXIT=`.
  - If job A started before 00:43Z it would have built r02; the log tail at 00:45Z still showed it waiting, so it builds r04.
- Research: ANSWERS 1-6 received (ANSWER 5 87d9bc46, ANSWER 6 9305a94b). Next request number: 7.
- Reviewer prompt template: `cache/<id>/tmp/reviewer_prompt_template.md` (fill REV, SHA, TYPE, FOLDER, CACHE; contains the rule-1 skill line). No reviews yet.

## Model summary (details and estimates in change_log.md)

- Footprint = GIS FID 411 ring. MAIN 2-storey C (deck 10.00, tapered membrane 10.03-10.22, coping 10.64); LR1 1-storey (deck 7.38, membrane 7.40-7.58, coping 8.00); SE well (white TPO deck 5.45, screen walls to 8.00, one 4-fan AHU to 8.33 with hood, ducts and plenum per ANSWER 6).
- Trim: buff watertable + cast-stone cap; twin cast-stone friezes; soldier lintels and stone sills; buff bays e16 (W entrance) and e21 (N curtain wall, 9 x 8).
- Openings from ANSWER 2 homographies, P3 plan and ANSWER 5 (three flush F2 windows above the S canopy; SW wing S windows at D4 positions).
- Red brick (0.384, 0.144, 0.078), variation 0.20, specular 0.25 (estimate; to be checked with the swatch panels).
- Interior: first-pass first-floor schematic `BALY_Interior_FirstFloorSchematic` carried unchanged (not reviewed: exterior-only rule).

## Next steps

1. When job A ends: check `JOBA_DRIVER_EXIT`, the DRIVER_STEP lines, `BALY_BUILD_SUMMARY` (expect about 41 objects); `python tools/post_job_check.py r04 --copy` (SHA, size, fresh-open gates, inspection, views, matched, cutaways; byte copy to cache); `tools/colour_runs.py r04`; `python tools/swatch_measure.py <ABS r04/swatches>`; look at the key views (south F2 windows, infill pockets, AHU/deck in the roof aerial, brick colour, P1/P7 matched vs photos).
2. Primary reviewer r04 once the build + fresh-open are verified AND job B is done (template; invoke_subagent self/inherit, role "Bailey Hall Independent Reviewer r04", folder review_r04; no scores in the prompt).
3. When job B ends: `tools/compare_sheets.py r04 baseline_next30`; check the baseline cutaways.
4. Then fixes as r05 (review findings + swatch-calibrated colours) in one job; confirmation per brief sections 7 and 10.
5. Tools: post_job_check.py, colour_runs.py (+colour_compare.py), compare_sheets.py, swatch_measure.py, render_swatches.py, probe_r03_parts.py (`-- <src> <out.json> [suffix]`), probe_swatches.py, guard_sha.py, inspect_asset.py, matched_views.py, cutaways.py, driver.py, stem_measure.py.
