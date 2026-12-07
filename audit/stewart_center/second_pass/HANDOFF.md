# stewart_center second pass: HANDOFF (Rossen modeler 19ed0924)

Updated 2026-12-07 19:06Z.

## Mode and partners
- Mode exterior_and_interior (wave 1); brief 1.5 (below-grade rule), 1.7 split research mode (joined 17:38Z), 1.8.
- Research lead (Gemini Pro): `aa2fc6d8-9b1d-4279-b18b-e5bac962b13c`. It owns
  `research/second_pass/buildings/stewart_center/` (incl. `interior_layout.md`), `audit/stewart_center/second_pass/sources/`
  and `reference_index.json`. I don't edit them; evidence questions go as `stewart_center RESEARCH REQUEST <n>`.
  Requests 1-8 sent 17:46Z; ANSWERS 1-8 + RESEARCH UPDATE at commit b2a5515c (18:53Z, 18 new sources).
- Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Commit only with `git_sync --paths <my files>`.

## State
- Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0); exact copy `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`.
- **r01** = `modular/buildings/stewart_center.blend` sha `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436`,
  1121 objects, 1,559,318 bytes, fresh-open OK (`r01/fresh_open_check.json`). Cache copy `assets/r01_329aa63f2959.blend`.
  Builder copy `build_stewart_center_second_pass_r01.py` (= commit 95912e6a builder).
- r01 renders: only the 13-view sp_render set + before/after + contact sheet (chain stopped at 19:00Z after sp:
  8-16 min/view under machine load). No r01 interiors/matched/comparisons.
- Primary review r01: launched after the r01 commit (folder `review_r01`; reviewer id in status.json / below).
- Pipeline: `audit/stewart_center/second_pass/tools/run_revision.ps1 -Rev rNN -Prev rMM [-IntViews a,b] [-Scale s]`
  (chain.py in ONE slot: build, fresh, sp, int, matched; then copies builder to `_rNN.py`, cache copy, sheets).
  Do not edit the builder while a chain runs. Post-processing only: `-NoChain`.
- Builder `modular/buildings/build_stewart_center_second_pass.py` (~2030 lines; sections 1-12 exterior,
  13-25 interior, 99 export).
- Reviewer prompt template (rules identical to brief section 10, checked 17:48Z): `review_prompt_template.md`.

## Next steps
1. While review_r01 runs: implement r02 in the builder from research answers b2a5515c (north face + covered dock,
   NE dormers/vestibule/ramp/bays, west 3F windows, silver south frames + transoms + blinds, east entrance doors,
   theatre facing west 9 rows, pavilion 2F slabs, Trustees 326, Loeb lobby stairs + 2H10, finishes), fix the blown
   Welcome desk and the black rectangles in `r01/roof.png`. Test builds go to the cache only.
2. On review_r01: verify result.json (SHA, sums), commit it, update status.json, fold findings into r02.
3. Build r02 (`run_revision.ps1 -Rev r02 -Prev r01`, reduced interior list), docs, commit, primary review r02.

## Open findings / watch list
- Research answer 1 puts 7 small 3F windows on a wall at Y about 8.2 at X -37..-16.5; X -37..-26.5 fall inside the
  fly tower footprint (X -38.83..-24.46, Y 7.5..42.06): ask the research lead to re-check.
- Pavilion 2F slab at +5.2 vs portal upper glazing 4.6-8.1: hide the slab edge (blinds / setback), don't move spandrels.
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).
