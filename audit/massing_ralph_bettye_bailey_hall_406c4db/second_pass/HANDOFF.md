# HANDOFF: Ralph & Bettye Bailey Hall (massing_ralph_bettye_bailey_hall_406c4db)

Modeler (Opus) conversation `3fc4a902-eab8-401f-8a2b-b1ca07c0aa0c`; research lead (Gemini Pro) `15f2a75e-8e91-46b0-b386-3a4658a7bc2c`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Mode: exterior-only (brief 1.6) + split research (1.7) + think-like-claude (1.8).

## State (2026-12-07 18:10Z)

- Baseline SHA `99e0f25c9028…` verified; cache copy `cache/<id>/assets/baseline_99e0f25c9028.blend`.
- Baseline Blender job queued (driver spec `baseline_next30/driver_spec.json`, reads the cache copy).
- Research dossier ready (`research/second_pass/buildings/<id>/README.md`, commit 818d30ec). Sources P1–P8, R1, A1, A2, D1 in `sources/`.
- Builder r01 not yet written. No reviews yet.

## Model decisions for r01 (dossier + my own photo measurements)

- Datum: z = 0 at the west sidewalk (187.20 m NAVD88); N/E/S grade about +0.18. FF1 +0.62.
- Masses (dossier LiDAR): main two-storey C-shaped red-brick mass, deck 10.17, coping 10.50–10.64; buff recessed bays (west entrance wall x ≈ -11.16, north curtain-wall bay y ≈ 18.29) with coping 10.03–10.19 and no parapet behind; one-storey east block LR1 deck 7.53, coping 7.86–8.00; SE mechanical well deck 5.45 with screen walls to 8.00 and two RTUs (tops 8.33). The first-pass west "tower" goes.
- Trim: buff watertable 0–1.13 with cast-stone cap; two frieze bands near 9.3–9.5 and 9.7–9.9 on red brick; no band between floors; soldier-course heads, projecting cast-stone sills, clear-anodised frames, dark grey-green glass, white TPO roofs.
- Openings, north curtain wall: my reading of P4 is 9 columns (narrow ≈0.47 / wide ≈1.07 alternating) × 7 rows, z 0.57–8.09; the dossier says 7 × 6. I use my reading and asked the research lead to recheck (RESEARCH REQUEST 2).
- Lounge north windows: P4 gives two 2.0 m windows per floor at x -5.75…-7.75 and -9.47…-11.47; F1 1.37–3.99, F2 ≈6.12–8.05 (dossier F1 1.23–3.65). Using mine; flagged to the research lead.
- West entrance, logo panel, letters, sculpture, south canopy, overhead door, east doors: see the dossier README; estimates are marked in `change_log.md`.

## Next steps

1. Write the builder `modular/buildings/second_pass/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass.py` (+ parts) with sp_kit `Asset`, keeping the first-pass schematic plate as `BALY_Interior_FirstFloorSchematic`.
2. Queue the r01 driver job (build → fresh-open → inspect → cutaways → matched views → 13-view sp_render).
3. Check outputs, comparisons, change log, commit, then spawn the primary reviewer (brief section 10, exterior-only mode).
