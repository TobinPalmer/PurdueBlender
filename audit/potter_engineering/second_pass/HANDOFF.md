# Potter Engineering (potter_engineering) second pass: HANDOFF

Agent conversation: 1463f8f8-c3e0-48b5-8ca0-fa6236444b1b. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: audit/second_pass_rossen_next30/AGENT_BRIEF.md (authority).

## State
- Phase: research. Baseline done (13 views as JPEG + fresh_open.json in baseline_next30/; full-size PNGs in cache renders/baseline_next30).
- Plan registration done (cache pdf/plan_registration_sp.json): x_local = tx - s*y_pdf, y_local = ty - s*x_pdf (PDF pts, 0-based page idx): basement p51 s0.1665 tx112.59 ty77.18; first p53 s0.1665 tx112.19 ty76.98; second p54 s0.1675 tx113.07 ty77.09; third p55 s0.1675 tx113.47 ty77.09. Mezz (p52) / penthouse (p56) reuse full-floor transform.
- IMPORTANT: always pass ABSOLUTE output paths to sp_render.py / Blender render/save calls.
- Base asset SHA-256: db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f (first pass, graded 8.0 on old rubric).
- Root object is `AssetRoot_potter_engineering` (identity). In the base file nothing is parented to it (parented 0).
- Base content: 500 objects (488 mesh, 11 curve, 1 empty), 16 materials, no images, no libraries.
  - Exterior: POTR_Official_864_Structural_Envelope, POTR_Official_864_Roof, 208 POTR_RealOpening_Glazing, 208 POTR_Precast_406mm_Overhang, POTR_All_Window_Frames_Batch.
  - Interior: 4 slabs (POTR_Interior_Slab_Level_0..3_EstimatedElevation), POTR_Full_Basement_Walls, POTR_Historic2016_Plan51/53/54/55_MergedPartitions, penthouse Room401 massing/roof, 4S04 enclosure, 401A room, 3 stair cores (flights, landings, rails), Room 205 lab vignette.

## Key facts (see research files for detail)
- Local frame: +X east, +Y north, origin = campus XY (77.4, -10.0). Campus XY: X=(lon+86.9137)*111412.84*cos(40.4274), Y=(lat-40.4274)*111040.
- GIS footprint (local): main square x 8.7..58.3, y 2.15..51.75; west projection x 0.42..8.7, y 19.3..45.4; south projection x 8.7..25.4, y -7.5..2.2; NE round-ended tower x 48.2..52.7 to y 59.4; SE round-ended tower x 48.35..52.7 to y -5.46; NW notch (loading dock) x 7.1..18.5 north of y 46.8; NW brick projection x 18.5..22.5, y 51.75..55.1; small rounded feature at SW x 3.4..8.7, y -0.6..2.6.
- Levels: basement -4.674 below F1; F1 = +0.61 m above grade; F2 = F1+4.267; F3 = F1+8.534; main roof = F1+12.80 (= 13.41 m above grade, LiDAR p50 13.41); penthouse/towers to ~18.3-18.8 m (LiDAR p90/p99).
- Precast panel module 5'-4" (1.6256 m), windows 5.4 sf, 1'-4" (0.406 m) precast overhangs. Seven large first-storey windows on the south face. Curved brick stair towers.

## Next steps
1. (done) Baseline committed.
2. Research files: reference_index.json, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md, interior_layout.md; dossier update. Commit.
3. Builder r01 (modular/buildings/build_potter_engineering_second_pass.py), render, review.

## Open findings
- (none yet; no reviews)
