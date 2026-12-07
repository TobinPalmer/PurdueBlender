# knoy_hall second pass: handoff

Updated 2026-12-07 02:35 EST. Agent conversation a13ac93f-37d1-4e5b-b2b7-fd857a1ca218. Mode: exterior and interior. Target 10/10 both, acceptance 9.5/9.5 (brief 1.1).

## State

- Phase: **building r01**. Asset on disk is still the first-pass baseline r00, SHA `45e8c72b96205df43fc0bd89251e2766fc4c754ce14d6e4b257eccf33cbe1016` (exact copy in `cache/knoy_hall/assets/r00_45e8c72b9620.blend`).
- Baseline renders and fresh-open check: `baseline_next30/` (all gates pass).
- Research checkpoint done: `reference_index.json` (18 sources), `sources/`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md` (14 items, all open), `research/second_pass/buildings/knoy_hall/interior_layout.md`, dossier section "Second-pass additions (2026-12-07)".

## r01 plan (rebuild exterior shell from the registered ring; keep and fix interior)

- Geometry module `modular/buildings/build_knoy_hall_geometry.py` (pure Python): ring v0..v28, derived points, regions R1..R5, roof polygons, levels (FFL 0.45/4.92/9.39/13.86/18.33; roofs 4.40/5.32/9.79/14.27/18.73/22.40), face schedule; `--selftest`, `--dump`.
- bpy builder `modular/buildings/build_knoy_hall_second_pass.py` (+ `_r01` copies): opens the cached r00 base, deletes the old shell objects (logged), builds stepped brick walls with real openings and reveals, recessed glass, bronze frames, cream copings, roof slabs and membrane, porch/storefront/letters/ramp, PV and solar thermal, penthouse, tower and flagpole; rebuilds slabs at the new FFLs; rebuilds partitions/doors/fixtures/stairs/columns at the new levels, clipped to each storey; adds ceilings with troffers, VCT/terrazzo floors, lobby, lab benches, elevator shaft; parents everything to AssetRoot; packs and saves compressed.
- No below-grade geometry (keeps sp_render cameras above ground); basement documented as not modelled.

## Next steps

1. Write builder, selftest, build r01, fresh-open check, cache copy.
2. Render r01 (sp_render full set + own extra views: close-ups, cutaways, signature spaces, through-glazing, matched views), comparisons, change_log, commit.
3. Primary review r01 (fresh reviewer, brief section 10).
