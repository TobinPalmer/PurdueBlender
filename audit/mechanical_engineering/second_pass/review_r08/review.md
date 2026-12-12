# Independent r08 review — Mechanical Engineering

**Provisional exterior 9.12/10; interior 9.06/10. Not accepted.** These are independently assessed decimal totals, not rounded up. They are provisional because this review did not reproduce all principal-elevation and roof cameras. The current target is 10.0 in both categories and all gates; neither score or coverage reaches it. Scores differ from the historical r07 review (9.22/9.18); they are independent judgments under limited coverage, not an asserted r08 regression.

## File mapping and provenance

- Reviewed candidate `modular/buildings/mechanical_engineering.blend`, SHA-256 `6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070`. Candidate maps to intended asset `modular/buildings/mechanical_engineering.blend`.
- Exact frozen r07 cross-check library, SHA-256 `8199925d3460870e50ce2b1517477050aebc071cb3d72d5159797ff98e62681a`.
- This directory maps to `audit/mechanical_engineering/second_pass/review_r08/`. `evaluate.py` takes the candidate and frozen r07 file paths, verifies hashes, compares captured mesh coordinate/topology hashes and world matrices, and sums exact decimal criteria into `result.json`. `inspect.py`, `candidate.json` and `baseline.json` document fresh-open data; the comparison does not cover every modifier, shader node, UV layer, evaluated geometry, or visibility setting. No master or alignment inspection was performed.
- Actual source copies and rendered artifacts are hashed in `artifact_sha256.json`; original source paths, provider, dates and index hashes are in the existing `audit/mechanical_engineering/second_pass/reference_index.json`. Original M24 SchoolDesigns/Scholer c. 2011–12, retrieved 2026-11-03; I14 Scholer c. 2011–12, retrieved 2026-12-07. I27 MSKTD 2025 renovation, I28 MSKTD 2025, and I39 Purdue/Jared Pike 2025 are copied for inspection. Their source copyright is retained.

## Direct comparison and camera provenance

`comparison_M24.jpg` and `comparison_I14.jpg` juxtapose the real source, exact frozen baseline and freshly opened candidate. Fresh renders use Blender 5.3 Cycles, 960×640, 16 samples with denoising, AgX, identical artificial world/sun/area light and camera between versions. `render.py` and `probe_render.py` are the full reproducible camera/light setup. The usable M24 camera was `(-75,55,12)` aimed at `(-25,-5,8)`, 38 mm; it is a **rough analogue**, wider and more frontal than the source, not an accurately solved photograph match. The atrium camera was `(-29,-6,9.6)` aimed at `(-5,-9,9.8)`, 24 mm, also approximate; the clock, rails and ceiling give useful landmarks. Candidate and baseline camera metadata files were overwritten by the subsequent exterior probing run: the scripts are authoritative for both views. `candidate_m24.png` is the initial wrong-side probe, not the scored M24 angle. `candidate_probe_ne.png` clips into a wall and is not used as a façade comparison.

- **M24:** entrance, three opening levels and return are recognizable. Windows and mullions remain visibly heavy and the brick reads more uniform than in the photograph. The r08 masonry color change is modest under identical rendered lighting; image age, illumination and viewpoint prevent a calibrated color verdict. The camera shows less of the return and more adjacent wing than the source, so exact bay/return matching is not established.
- **I14:** the geometry and overhead rhythm are recognizable, with a brighter light well and pale ceiling. The r08-versus-baseline difference is subtle under this setup. The fresh render is much darker than I14 despite added review light; lighting and exposure are not matched, so the discrepancy cannot isolate material reflectance or prove geometry. The atrium needs source-matched lighting/exposure and detail checks before claiming closure.
- **I27 stair:** the photo shows large stacked daylight openings and a more open stair. Historical baseline render `r07_rv_stair_landing_matched.png` is darker and enclosed, but camera placement is imperfect; obtain a matching view and section before concluding which geometry differs.
- **I28 corridor:** the source index calls this the 1932 bar; the historical render is labeled 1929. This unresolved identity conflict prevents treating their differences as proof of a wrong 1929 layout. A plan-linked photograph is needed.
- **I39 connector:** the photo shows a connecting corridor/ramp. The historical 1023 stair render does not establish a match to that connector. The Gatewood landing and ramp remain open pending a location-confirmed view or section.

For unchanged categories the frozen baseline cross-check and retained r07 evidence provide support, not a substitute for a new full all-sides examination. Object names, vertex coordinates, polygon indices and world matrices match in both files; the two localized ceiling material assignments differ. Fresh direct inspection is concentrated on M24 and I14; historical r07 views are explicitly prefixed `r07_`, and their connection to the baseline rests on the previous review's provenance. Prior rear/court gaps remain open.

## Rubric and gates

| Exterior criterion | Award | Maximum |
|---|---:|---:|
| Windows/openings | 2.75 | 3.00 |
| Signature architecture | 2.35 | 2.50 |
| Proportions/roof | 1.90 | 2.00 |
| Materials/depth | 1.25 | 1.50 |
| Whole-building consistency | 0.87 | 1.00 |
| Total | **9.12** | **10.00** |

| Interior criterion | Award | Maximum |
|---|---:|---:|
| Floor levels/slabs | 2.80 | 3.00 |
| Layout/evidence | 2.78 | 3.00 |
| Signature spaces | 1.78 | 2.00 |
| Materials/ceilings/lighting | 1.70 | 2.00 |
| Total | **9.06** | **10.00** |

`result.json` contains individual deductions and citations. Identity, candidate reopen, expected collection, and basic linked-library/unpacked-image portability checks **pass**. Exterior reference coverage, unresolved exterior discrepancies, and unresolved interior discrepancies **fail**. No-regression gate is **partial**, because static mesh and world matrices match but evaluated geometry/modifiers were not exhaustively compared. Master integration is **not checked**, a separate Tobin-only gate. The candidate is not accepted.
