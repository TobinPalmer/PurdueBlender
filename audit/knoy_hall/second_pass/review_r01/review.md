# Independent Second-Pass Visual Review — Knoy Hall (`knoy_hall`, `r01`)

- **Reviewer:** `rev-w1-d` (independent visual reviewer)
- **Reviewed at:** 2026-12-08T16:18:00Z
- **Mode:** `exterior_and_interior` (Wave 1)
- **Saved Asset:** `modular/buildings/knoy_hall.blend`
- **Verified Asset SHA-256:** `2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5` (`r01`)
- **Exterior Score:** **6.20 / 10.0**
- **Interior Score:** **6.75 / 10.0**
- **Accepted (10.0/10 threshold):** **NO (`accepted: false`)**

## Exterior Rubric Summary (6.20 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows & openings | 3.0 | 1.50 | West phantom strips (~66 panes on blank central block & W3 L2) + missing RS4S_e L4 strip (`-0.55`); wrong ~1.5 m pane module (~2/3 real counts) & South SE pier/door errors (`-0.45`); missing NW 4-leaf entrance + J15/J19 door swap (`-0.35`); NE14 phantom panes & plan-only N/NE coverage (`-0.15`) |
| Signature architecture | 2.5 | 1.45 | Main entrance lacks overhanging cantilevered brick fascia open to v23, 6-bay storefront, pale soffit & bollard-seats (`-0.50`); missing 8-course double-soldier brick sill aprons under every strip (`-0.35`); missing NW entrance alcove & rooftop L5 doors/ladders (`-0.20`) |
| Proportions, wings & roof | 2.0 | 1.50 | Demolished 2020 west MGL bumps retained (`-0.25`); ENT/SED fascia step & low SED strip (`-0.15`); generic rooftop boxes (`-0.10`) |
| Materials, color & depth | 1.5 | 1.10 | Brick reads cool/muddy cocoa-brown vs warm variegated red-brown (`-0.25`); heavy pale copings & dark porch soffit (`-0.15`) |
| Whole-building consistency | 1.0 | 0.65 | Large East vs West/South fidelity gap (`-0.25`); unphotographed N/NE perimeter faces (`-0.10`) |
| **Total** | **10.0** | **6.20** | |

## Interior Rubric Summary (6.75 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels & slabs | 3.0 | 2.40 | No plan/section cutaway renders for r01 (`-0.35`); Stair B floating treads, black slab edge & un-reconciled placement (`-0.25`) |
| Layout follows evidence | 3.0 | 2.00 | Sparse 45-piece L1 trace & un-reconciled p24 stair/elevator cores (`-0.45`); missing cutaways, blocked `int_lab_L3` view & 27 close-pane partition clashes (`-0.35`); undifferentiated generic labs (`-0.20`) |
| Signature interior spaces | 2.0 | 1.10 | Main lobby grey floor vs warm speckled tan terrazzo, dark dim lockers, 4-bay frame (`-0.35`); missing documented Polytechnic signature labs (`-0.35`); unenclosed floating Stair B (`-0.20`) |
| Materials, ceilings, lighting & glazing | 2.0 | 1.25 | High-contrast grey checkerboard VCT floors (`-0.30`); dim corridors/lobby, black stair soffit & featureless door slabs (`-0.30`); 27 close-pane partition clashes behind glazing (`-0.15`) |
| **Total** | **10.0** | **6.75** | |

## Gates
- **Pass:** `identity`, `reopen`, `collection`, `portability`, `no_footprint_regression`
- **Fail:** `reference_coverage`, `no_unresolved_material_discrepancy`

## Top Required Corrections
1. Rebuild West and South ribbon-window schedules to the ~0.91 m module, delete the ~66 phantom panes on `W_3_4`/`JOG_2_3`/`W3 L2`, add the `RS4S_e` L4 strip, South SE solid pier + L1 egress door, and the recessed 4-leaf NW entrance; remove the demolished west MGL bumps.
2. Rebuild the East main entrance with the overhanging cantilevered brick fascia open to `v23`, 6-bay dark-bronze storefront, pale plaster soffit, and 4 square bollard-seats, and add 8-course double-soldier brick sill aprons under every ribbon window.
3. Reconcile interior Stair B (`2S02`), elevators (`2E01`/`2E02`), and Liu L1 rooms; replace checkerboard VCT with low-contrast mottled VCT and warm tan terrazzo in the lobby; apply `glass_fix` partition clearance; fit out signature labs; and render plan/section cutaways.
