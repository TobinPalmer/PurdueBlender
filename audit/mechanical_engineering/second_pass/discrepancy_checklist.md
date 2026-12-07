# Mechanical Engineering: discrepancy checklist (second pass, r03)

Modeler's checklist: what earlier reviews and the baseline got wrong, and what r03 does about each item. The r03
status column is the modeler's claim, to be verified by the independent review (`review_r03/`). Earlier checklist:
`rossen_local_2026-10-30/discrepancy_checklist.md` (r0 to r1-r5 local work, carried into r03).

## Exterior

| # | Discrepancy (source) | Evidence | r03 status |
| --- | --- | --- | --- |
| E1 | Grey untextured shell, null material slots after booleans (Tobin r02 review, priority 1) | M01, M02 | Rebuilt: every shell is a new mesh with procedural brick, stone, tile, metal and glass materials; `all_meshes_have_material` is checked in `r03/build_record.json` |
| E2 | Low 1942 bar left floating upper walls, openings and high roof patches (Tobin r02, priority 1) | M13, M10, LiDAR | Rebuilt: no Tobin r02 shell piece is kept; separate 1932 / 1929 / 1942-48 / Gatewood volumes at LiDAR heights (1942 parapet 8.4 m) |
| E3 | Generic repeated window grid instead of per-wing, per-floor families (Tobin r02, priority 1) | M01, M02, M03, M05-M07, M11, onboarding photo | Per-wing families from the local r1 work, re-measured for r03 (rows, sills, heads); counts per face in the dossier |
| E4 | Historic portal: transom, crest and carving missing, lettering style (Tobin r02) | M01, M11, msktd_06, study p65 | Surround, fanlight grid, name panel, crest and triple top windows; r03 pavilion details. Carving only approximated (open) |
| E5 | Gatewood portal, approaches and secondary entries unresolved (Tobin r02) | M02, M03 | Gatewood portal rebuilt (porch, side door, upper wall, bronze plaque); west side entrance and dock from LiDAR |
| E6 | 1929, 1948 and Gatewood roofs generalised flat; rooftop structures missing (Tobin r02) | M10, M13, LiDAR, study p46 | 1929 central gable, 1942/48 flat parapets, Gatewood hipped ring roofs with sunken light wells; skylights (p46); rooftop enclosure, metal box and stacks from LiDAR |
| E7 | Rear, service and court faces lack current evidence (Tobin r02 gate) | M10, M13, study p65, LiDAR | Partly open: court faces follow the aerial, LiDAR and plans; marked estimated in `coverage_matrix.md` |
| E8 | Local r1 review (5.90): Gatewood portal bay, pavilion windows, 1942 door slab, portal soffit and lettering, sill/coping z-fighting, gutter colour, band alignment | `review_r01/` (local) | Fixed in local r2, carried into r03 |
| E9 | Opaque or dark windows hide everything behind them (all earlier revisions) | brief 1.5, M02 | Fresnel glass over lit interiors (r03) |

## Interior

| # | Discrepancy (source) | Evidence | r03 status |
| --- | --- | --- | --- |
| I1 | First-pass interior: estimated floor slabs and slide-12 partitions only; slabs at 13.5 m poked above the low wings | I01-I06 | Superseded: kept hidden in `ME_FirstPass_Interior_Superseded_r03` (transforms baked); new interior from the plans |
| I2 | No floor levels tied to the facades | exterior rows, I01-I06 | Slabs per wing between window heads and sills (levels table in `interior_layout.md`) |
| I3 | Signature spaces missing (atrium, clock, classroom 1130, portal stair) | I03, I04, I12, I14, I15, I18 | Modelled (see `interior_layout.md`, "Signature spaces") |
| I4 | Earlier unreviewed r03 test build: brick-red strips at window reveals and sill steps inside | test renders `study_x/r03b_test` | Two-layer walls: interior finish on inner reveals, jambs, sill steps and covered run ends |
| I5 | Same test build: z-fight at the Gatewood courtyard light well (floor 3 ceiling) | same | Bulkhead and ceiling hole offset 0.12 m outside the well walls |
| I6 | Same test build: brick strip along the raised base of the east-wing walls inside | same | Inner layer of the base piece takes the interior finish |
| I7 | Basement not modelled | I01 (p42) | Documented under "Below grade (not modelled: sp_render ground constraint)" (brief 1.5) |

## Open items after r03

- Carved ornament on the historic portal (approximated with stepped blocks and rings).
- Absolute brick colour (matched by eye, not calibrated).
- Exact 1942 east-entrance position; post-2025 ramps and rails (site features).
- Matched camera poses are estimates.
- Interior room uses, furniture and equipment are estimates; level changes between the 1929 wing and the rest are not
  modelled (doors shown closed).
