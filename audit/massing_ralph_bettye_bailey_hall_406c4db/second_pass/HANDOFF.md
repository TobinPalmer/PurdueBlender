# HANDOFF: Ralph & Bettye Bailey Hall (massing_ralph_bettye_bailey_hall_406c4db)

Modeler (Opus) conversation `3fc4a902-eab8-401f-8a2b-b1ca07c0aa0c`; research lead (Gemini Pro) `15f2a75e-8e91-46b0-b386-3a4658a7bc2c`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`. Mode: exterior-only (brief 1.6) + split research (1.7) + think-like-claude (1.8).

## State (2026-12-07 19:15Z)

- Baseline SHA `99e0f25c9028...` verified; byte copy at `cache/<id>/assets/baseline_99e0f25c9028.blend`. Baseline inspect + fresh-open done (express lane): `baseline_next30/inspect_baseline.json`, `fresh_open_baseline.json`.
- r01 builder written and frozen: `modular/buildings/build_<id>_second_pass_r01.py` + `modular/buildings/second_pass/build_<id>_second_pass_{geom,part2,part3}_r01.py` (byte copies of the working files). Plain-Python plan check passes (`python .../build_<id>_second_pass_geom.py`: 40 openings, no errors). Not yet run in Blender.
- One combined main-queue job (background task-95, still waiting for a slot) runs `baseline_next30/driver_spec.json`: baseline 13-view renders (cache copy) -> r01 build -> r01 fresh-open -> r01 inspect -> r01 13-view renders -> r01 matched views (`r01/cams.json`) -> baseline and r01 cutaways. The spec was extended to the r01 steps at 19:12Z while the job was still queued (noted in the spec).
- Research: RESEARCH READY 818d30ec, ANSWER 1, ANSWER 2 (8b55b8d0, homography-rectified schedules). No open requests. Next request number: 3.
- No reviews yet.

## r01 model (details and estimates in change_log.md)

- Footprint = GIS FID 411 ring (22 vertices). Masses: MAIN 2-storey C (roof 10.17, red parapet to 10.48, cast-stone coping to 10.64); LR1 1-storey (7.53, coping 8.00); SE well (deck 5.45, screen walls to 8.00, two RTUs to 8.33). South door notches are recessed only below the canopy soffit (4.74); flush above (estimate).
- Trim: buff watertable 0-1.15 + cast-stone cap to 1.25; twin cast-stone friezes 9.15-9.36 / 9.56-9.77 (2-storey) and 6.51-6.72 / 6.92-7.13 (1-storey, +-0.14); soldier lintels and stone sills on punched windows; buff bays e16 (W entrance) and e21 (N curtain wall) with buff copings 10.03-10.20.
- Openings from RESEARCH ANSWER 2 homographies (N lounge, W lounge, W long wing, SW wing) and the P3 plan (E e4, S doors); N curtain wall 9 columns x 7 rows z 0.62-8.01; W storefront with 2 glass leaves on a 0.62 landing.
- Details: N logo panel (stone border, buff field), black pin letters (W and N), black/white wall sculptures (N and W), W segmental canopy, S canopy on two pier columns, W steps + handrails, S apron, recess floors, E stoops.
- Interior: first-pass first-floor schematic room zones carried as `BALY_Interior_FirstFloorSchematic` (not reviewed: exterior-only rule).

## Next steps

1. When task-95 ends: check `DRIVER_EXIT`, the log tail, every output; record the r01 SHA; copy the asset to `cache/<id>/assets/r01_<sha12>.blend`; build comparison sheets (`r01/comparisons/`), finish the r01 change-log entry, interior status from the cutaways; commit.
2. Fix clear defects first (new revision if the asset changes), then spawn the primary reviewer (brief section 10, exterior-only).
