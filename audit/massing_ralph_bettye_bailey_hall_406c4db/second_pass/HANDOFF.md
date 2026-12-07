# HANDOFF: Ralph & Bettye Bailey Hall (massing_ralph_bettye_bailey_hall_406c4db)

Modeler (Opus) conversation `3fc4a902-eab8-401f-8a2b-b1ca07c0aa0c`; research lead (Gemini Pro) `15f2a75e-8e91-46b0-b386-3a4658a7bc2c`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Mode: exterior-only (brief 1.6) + split research (1.7) + think-like-claude (1.8). No per-building branch any more: the coordinator pushes committed work to master (brief section 3, 22:10Z).

## State (2026-12-07 22:55Z)

- Baseline SHA `99e0f25c9028...` verified; byte copy at `cache/<id>/assets/baseline_99e0f25c9028.blend`. Baseline inspect + fresh-open done: `baseline_next30/inspect_baseline.json`, `fresh_open_baseline.json`.
- r01 built (job 1 started 19:30Z): official asset SHA `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452`, 447,222 bytes, 37 objects (36 meshes + AssetRoot), bounds x -14.95..14.89, y -21.30..19.245, z 0..10.64. Fresh-open check clean (`r01/fresh_open_r01.json`: root at identity, no libraries, no external images, no objects without material). Byte copy `cache/<id>/assets/r01_852e1b35d5f0.blend`. The coordinator committed these outputs in ed95a50e.
- Job 1 was cancelled by the 22:10Z server restart after the iteration renders (`r01/iter/`: roof, northwest, southeast) and 5 of 11 matched views (`r01/matched/` P1 P2 P4 P5 P7). Baseline iteration renders were never made (not needed once the official baseline set exists).
- Re-queued after the restart (main queue, `--timeout 14400`, positions 19 and 20 of 20 at 22:41Z):
  - Job A (`jobs/jobA_r01_official.json`): SHA guard (r01) -> official 13-view r01 set -> the 6 missing matched views (`r01/cams_iter_rest.json`, opened from the r01 cache copy) -> r01 cutaways. The spec is read when the job starts, so it can still be switched to an r02 build + checks + official set if r02 is ready first (the guard must then name the r02 builder files).
  - Job B (`jobs/jobB_baseline_official.json`): official 13-view baseline set (brief section 7 step 2) -> baseline cutaways.
- r01 matched-view check (my sheets in `cache/<id>/tmp/r01_matched/`): masses, parapets, friezes, logo panel, lettering and sculptures read right in P2/P4/P5/P7. Defects found: (1) north curtain wall has 8 rows in P4 (two transoms near the bottom, at about 1.25 and 1.70), not the dossier's 7: RESEARCH REQUEST 4 sent 22:55Z; (2) brick reads pinker and the buff greyer than the photos (colour tweak planned); (3) west site works (curbs, planters, ADA ramp, step cheeks, rails) missing: specified in RESEARCH ANSWER 3 (cb7a1581), planned for r02; (4) roof crickets/drains (ANSWER 3) planned for r02.
- Research: READY 818d30ec, ANSWER 1, ANSWER 2 (8b55b8d0), ANSWER 3 (cb7a1581, D3 west site CAD/LiDAR + roof crickets). REQUEST 4 open. Next request number: 5.
- Reviewer prompt template (brief section 10 fields, rule 1 skill line): `cache/<id>/tmp/reviewer_prompt_template.md` (fill REV, SHA, TYPE, FOLDER, CACHE).
- No reviews yet.

## r01 model (details and estimates in change_log.md)

- Footprint = GIS FID 411 ring (22 vertices). Masses: MAIN 2-storey C (roof 10.17, red parapet to 10.48, cast-stone coping to 10.64); LR1 1-storey (7.53, coping 8.00); SE well (deck 5.45, screen walls to 8.00, two RTUs to 8.33). South door notches are recessed only below the canopy soffit (4.74); flush above (estimate).
- Trim: buff watertable 0-1.15 + cast-stone cap to 1.25; twin cast-stone friezes 9.15-9.36 / 9.56-9.77 (2-storey) and 6.51-6.72 / 6.92-7.13 (1-storey); soldier lintels and stone sills on punched windows; buff bays e16 (W entrance) and e21 (N curtain wall) with buff copings 10.03-10.20.
- Openings from RESEARCH ANSWER 2 homographies and the P3 plan; N curtain wall 9 columns x 7 rows z 0.62-8.01; W storefront with 2 glass leaves on a 0.62 landing.
- Details: N logo panel, black pin letters (W and N), black/white wall sculptures (N and W), W segmental canopy, S canopy on two pier columns, W steps + handrails, S apron, recess floors, E stoops.
- Interior: first-pass first-floor schematic room zones carried as `BALY_Interior_FirstFloorSchematic` (not reviewed: exterior-only rule).

## Next steps

1. Write r02 in the working builder files: new part4 (west site works and ramp per ANSWER 3, roof crickets + drains), curtain-wall transoms (after ANSWER 4), colour tweak. Check with py_compile, the plain-Python plan check and an express-lane dry-run probe (no save, no render) before any main-lane build.
2. If r02 is verified before job A starts: freeze `_r02` copies and switch job A to guard(r02 files) -> r02 build -> fresh-open -> inspect -> official 13-view r02 set -> r02 matched views -> cutaways. Otherwise let job A render r01 and review r01 while r02 waits for the next slot.
3. When an official set exists: comparison sheets (`tools/compare_sheets.py`), change-log entry, commit, then the primary reviewer (brief section 10, exterior-only).
