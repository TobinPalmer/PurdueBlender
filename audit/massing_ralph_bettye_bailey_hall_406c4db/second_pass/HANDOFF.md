# HANDOFF: Ralph & Bettye Bailey Hall (massing_ralph_bettye_bailey_hall_406c4db)

Modeler (Opus) conversation `3fc4a902-eab8-401f-8a2b-b1ca07c0aa0c`; research lead (Gemini Pro) `15f2a75e-8e91-46b0-b386-3a4658a7bc2c`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Mode: exterior-only (brief 1.6) + split research (1.7) + think-like-claude (1.8). No per-building branch any more: the coordinator pushes committed work to master (brief section 3, 22:10Z).

## State (2026-12-07 23:50Z)

- Baseline SHA `99e0f25c9028...` verified; byte copy at `cache/<id>/assets/baseline_99e0f25c9028.blend`. Baseline inspect + fresh-open done: `baseline_next30/inspect_baseline.json`, `fresh_open_baseline.json`.
- r01 built 19:30Z: SHA `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452`, 447,222 bytes, 37 objects, bounds x -14.95..14.89, y -21.30..19.245, z 0..10.64; fresh-open clean; byte copy `cache/<id>/assets/r01_852e1b35d5f0.blend`. Only iteration renders (`r01/iter/`) and 5 matched views (`r01/matched/`) exist; r01 is superseded by r02 before review (change_log.md, r01 section, lists the matched-view findings).
- r02 written and frozen 23:14Z: `build_<id>_second_pass_r02.py` + `second_pass/..._{geom,part2,part3,part4}_r02.py`. Changes: CW transom at 1.25, colour calibration, west site works + ADA ramp + rails (new part4, ANSWER 3), tapered roof membranes + drains, buff parapet fill, idempotent rebuild from the r01 file. Checks done: py_compile, geom self-check (EXIT 0, 40 openings, roof fans 26 + 8 triangles), name check, express-lane probe `tools/probe_r02_part4.py` -> `r02/probe_r02_part4.json` (interior kept, all new objects closed, no duplicate materials).
- Main-lane jobs (both `--timeout 14400`, queued 22:37Z; at 23:28Z job A was 16th of 27 in the queue and job B 17th):
  - Job A = `jobs/jobA_r01_official.json`, REWRITTEN for r02 (filename kept because the queued command names it): guard (official asset == r01 SHA, frozen r02 file SHAs) -> frozen r02 build (saves the official asset) -> fresh-open -> inspect -> official 13-view r02 set -> 11 matched views (`r02/cams.json`) -> r02 cutaways. Background task prints `JOBA_DRIVER_EXIT=`.
  - Job B = `jobs/jobB_baseline_official.json`: official baseline 13-view set -> baseline cutaways. Prints `JOBB_DRIVER_EXIT=`.
- Research: REQUEST 5 (east/south-east/upper-south coverage, low urgency) sent 23:40Z. READY 818d30ec, ANSWER 1, ANSWER 2 (8b55b8d0), ANSWER 3 (cb7a1581). REQUEST 4 (north CW bottom transoms) was sent 22:41Z. ANSWER 4 (8fa6e488, received 23:30Z) confirms 9 x 8 with lines 0.63/1.24/1.69/3.46/3.91/6.03/6.45/7.56/8.01; frozen r02 is within 1 cm, so nothing changes. Next request number: 6.
- Lettering weight: measured with `tools/stem_measure.py`; the stem-to-cap-height ratio is 0.18 in both photo P7 and the r01 render. The r01 note "lighter" is retracted in the change log, and no change is planned.
- Reviewer prompt template (brief section 10 fields, rule-1 skill line): `cache/<id>/tmp/reviewer_prompt_template.md` (fill REV, SHA, TYPE, FOLDER, CACHE). No reviews yet.

## Model summary (details and estimates in change_log.md)

- Footprint = GIS FID 411 ring (22 vertices). Masses: MAIN 2-storey C (deck 10.00 under a tapered membrane 10.03-10.22, red parapet to 10.48, cast-stone coping to 10.64); LR1 1-storey (deck 7.38, membrane 7.40-7.58, coping 8.00); SE well (deck 5.45, screen walls to 8.00, two RTUs to 8.33).
- Trim: buff watertable + cast-stone cap; twin cast-stone friezes; soldier lintels and stone sills; buff bays e16 (W entrance) and e21 (N curtain wall) with buff copings 10.03-10.20.
- Openings from RESEARCH ANSWER 2 homographies and the P3 plan; N curtain wall 9 columns x 8 rows (r02).
- Details: N logo panel, black pin letters (W and N), black/white wall sculptures, W segmental canopy, S canopy on two pier columns, S apron, recess floors, E stoops; r02 west site works (curbs, planters, 5-riser stair, plaza, bench alcove, ADA ramp, rails).
- Interior: first-pass first-floor schematic room zones carried as `BALY_Interior_FirstFloorSchematic` (not reviewed: exterior-only rule).

## Next steps

0. New helper tools (23:50Z):
   - `tools/post_job_check.py <rev> [--copy]`: one-command check after a job. It covers SHA and size, fresh-open gates, inspection, the 13 official views, matched views and cutaways. With `--copy` it also makes the cache byte copy.
   - `tools/colour_runs.py <rev_dir>` (uses `tools/colour_compare.py`): linear-RGB chromaticity of red and buff brick, matched views vs photos P1/P4/P5. The r01 baseline is `r01/colour_vs_photos.json`. r01 red brick b/g was 0.95-0.97 against 0.63-0.88 in the photos (too blue, so mauve); r/g was 1.43-1.45 against 1.25-2.53 (fine); buff matches.
   - Reviewer timing: launch the r02 primary reviewer once the job A build and fresh-open are verified AND job B has finished. That keeps the reviewer's render job as the building's 2nd main-lane job at most (brief section 4).
1. When job A finishes: check `JOBA_DRIVER_EXIT`, `BALY_BUILD_SUMMARY` (expect 41 objects), fresh-open, SHA + size; byte copy `cache/<id>/assets/r02_<sha12>.blend`; compare sheets (`tools/compare_sheets.py r02 baseline_next30`, needs job B); re-measure brick/buff colour on the matched views; change-log entry; commit.
2. Primary reviewer for r02 (template; `invoke_subagent` self/inherit, role "Bailey Hall Independent Reviewer r02"), then fixes / confirmation per brief sections 7 and 10.
3. r02 frozen files and the job A guard must not change once the job can start. All later fixes go into the working files for r03.
