# Change log: Yue-Kong Pao Hall (`massing_yue_kong_pao_hall_a3cb766`), second pass

## baseline (2026-12-07)
- Asset SHA `b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d`, unchanged first-pass asset (builder `modular/buildings/build_massing_yue_kong_pao_hall_a3cb766.py`).
- Inspection: `baseline_next30/inspect_detail.json` (363 mesh objects, 25,382 verts, all parents None, no AssetRoot, no libraries, no images).
- Fresh-open: `baseline_next30/fresh_open_check.json` (root_present false; z min -0.065 from 'Window head-sill', 'Window jamb', 'Window jamb.001').
- No asset changes.

## r01 (internal iteration build, not reviewed)
- Builder: `modular/buildings/second_pass/build_massing_yue_kong_pao_hall_a3cb766_second_pass_r01.py` (+ `_part2_r01.py`, `_part3_r01.py`); sha12 main 613ce207770b, part2 25d33d985aba, part3 5f174f54b129. Base: cache copy of the baseline asset (SHA b7b9c7be...).
- What it does: deletes the first-pass exterior objects; keeps the 88 interior objects (KEEP regex in the builder) and moves or re-meshes the ones that would poke through the new walls (each fix is printed as `INTERIOR_FIX` in the build log); rebuilds the exterior from measured values (modeler_measurements.md sections 6-7); adds AssetRoot at identity as the parent of everything.
- The LiDAR refinements in modeler_measurements.md section 7 were folded into the r01 files before the first build. Dry run (express lane, not saved): 178 objects (89 new, 88 kept + root), bounds [13.982, -570.165, 0.0] to [108.884, -506.305, 24.5], no `INTERIOR_OUTSIDE`. LiDAR diag: 82.9 % of cells within 0.3 m, 0 OVER clusters (`cache/<id>/scratch/diag_lidar_r01_folded.txt`).
- Build and iteration renders (700 px, 8 samples) are queued as one chained driver job (`tools/build_and_render.py`); the asset SHA is recorded here when it finishes. r01 is not copied to the repo asset path and is not reviewed; r02 is the first official revision.
