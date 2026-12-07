# HANDOFF: american_railway_building (Rossen second pass, exterior-only)

Updated: 2026-12-07 (research checkpoint). Read `audit/second_pass_rossen_next30/AGENT_BRIEF.md` first.

## State

- Phase: research done -> building r01. No reviews yet. Asset on disk = baseline `27999a00...` (first pass, graded 8.5).
- Baseline cache copy: `cache/american_railway_building/assets/r00_baseline_27999a009409.blend`.
- Research: `reference_index.json`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `research_spoint02_fit.json`, `lidar_stats.json`, dossier addendum in `research/second_pass/buildings/american_railway_building/README.md`.
- interior_status provisional: `partial` (r00).

## Builder plan (r01)

- Builder: `modular/buildings/second_pass/build_american_railway_building_second_pass.py` (+ `_r01.py` copy). Starts from the baseline cache copy (SHA check), deletes the first-pass exterior objects by prefix (RAIL_Masonry, RAIL_BeltCourse, RAIL_StoneCorner, RAIL_Cornice, RAIL_Roof_Membrane, RAIL_Rooftop, RAIL_L0_, RAIL_L1_, RAIL_Lintel, RAIL_Facade, RAIL_Planter, RAIL_Shrub; never the bare 'RAIL_L', which matches RAIL_Lounge_Ottoman) and asserts 291 interior objects remain; removes the foliage library; re-meshes the two interior slabs (they protrude through the NE wall) to the rectangle offset -0.35; nudges FocusBooth_Seat; adds AssetRoot at identity.
- Building frame: origin O = (-0.478138, -0.657878), ex = (0.7731, 0.6343), ey = (-0.6343, 0.7731), rot z 0.6871 rad. A = (+L/2, +W/2), B = (+L/2, -W/2), C = (-L/2, -W/2), D = (-L/2, +W/2), L 15.855, W 8.282. u per face: SE x' = -L/2 + u; NW x' = L/2 - u; SW y' = W/2 - u; NE y' = -W/2 + u.
- Datums and schedule: dossier addendum.

## Commands (prefix `Set-Location <working copy>;`, absolute output paths)

- Build: `python audit/second_pass_rossen_next30/tools/run_blender.py --building american_railway_building -- --python modular/buildings/second_pass/build_american_railway_building_second_pass.py`
- Renders: `... run_blender.py --building american_railway_building -- --python scripts/second_pass/sp_render.py -- modular/buildings/american_railway_building.blend <ABS out> --collection Asset_american_railway_building`
- Fresh open: `... run_blender.py --building american_railway_building -- modular/buildings/american_railway_building.blend --python audit/second_pass_rossen_next30/tools/fresh_open_check.py -- Asset_american_railway_building Building_american_railway_building AssetRoot <ABS out.json>`
- Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building american_railway_building -m "..."`

## Next steps

1. Write and run the r01 builder; fresh-open check; cache copy.
2. Full render set + matched views (S05 fitted camera, S03, S02 p.104) + close-ups + before/after; change_log; status; commit.
3. Primary review r01 (fresh reviewer, Review mode: exterior-only (brief 1.6)).

## Open findings

None yet (no review).
