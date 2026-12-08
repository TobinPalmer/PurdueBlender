# Independent Visual Review: Ralph & Bettye Bailey Hall (BALY) (`massing_ralph_bettye_bailey_hall_406c4db`) — `r01`

- **Rank:** 44 (Wave 2, `exterior_only`)
- **Asset:** `modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend`
- **SHA-256 (verified on disk):** `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452`
- **Reviewer:** `rev-w2-b` (independent visual review of committed `r01` asset)
- **Exterior Score:** **7.20 / 10.0** (`accepted: false`)
- **Interior Score:** `null` (`interior_status: "placeholder"`, flat schematic first-floor plate only)

## Score Breakdown

| Criterion | Awarded | Max | Summary |
| --- | ---: | ---: | --- |
| Windows & openings | 2.20 | 3.00 | Strong west/north punched-window and storefront geometry. Deducted for 3 missing F2 south office windows above the canopy & shifted SW wing pair (-0.35), missing north curtain-wall bottom transom (`9×7` vs `9×8`, -0.15), and unphotographed east/C-notch faces + unrendered cardinal elevations (-0.30). |
| Signature architecture | 1.90 | 2.50 | Recognizable north/west `RALPH & BETTYE / BAILEY HALL` signage, musical-note sculptures, curved west canopy, friezes, and south loading canopy. Deducted for missing west entrance site works (plaza, planter curbs, 180° two-run ADA switchback ramp, -0.40) and west lettering clipping the right brick return + simplified sculpture relief (-0.20). |
| Proportions, massing & roof | 1.50 | 2.00 | Accurate 2-story C-plan, 1-story `LR1` high bay, and GIS FID 411 footprint. Deducted for twin generic grey RTU boxes instead of the 4-fan packaged AHU with hood & duct bridges (-0.25), flat roofs lacking tapered drainage crickets & drains (-0.15), and missing cardinal/NE/SW renders (-0.10). |
| Materials, colour & depth | 1.10 | 1.50 | Red brick renders washed-out/pinkish-grey with blue sky sheen on shaded walls (-0.25); flat matte glazing lacks reflections & SE well deck is dark grey instead of white TPO (-0.15). |
| Whole-building consistency | 0.50 | 1.00 | Available views are clean and artifact-free, but the official 13-view set was never rendered (only 3 low-res `700 px, 8-sample` iteration renders + 5 of 11 matched views exist, -0.50). |
| **Total** | **7.20** | **10.00** | **Not accepted (`failed_gates`: `reference_coverage`, `no_unresolved_material_discrepancy`)** |

## Key Findings

1. **High — South F2 windows & SW wing alignment:** Add the 3 flush F2 office windows (`S2_W5..S2_W7`) above the south loading canopy (`D4`) and shift `e13` SW wing pairs to clear the canopy edge.
2. **High — West entrance site works:** Replace the isolated 5-riser stair stub with the full retaining planter curbs, square planter box, paved plaza, bench alcove, and 180° two-run ADA ramp (`P1`, `P2`, `D3`).
3. **High — SE mechanical well & roof drainage:** Replace the twin generic boxes on a dark deck with the single packaged 4-fan cool-grey AHU + south hood + duct bridges on white TPO (`A1`, `D4`), and add tapered drainage crickets & drains to MAIN and `LR1`.
4. **Medium — North curtain wall & west lettering:** Add the bottom curtain-wall transom at `z = 1.24–1.25 m` (`9×8`), fit/center west `BAILEY HALL` lettering inside the buff wall without clipping the right return corner, and refine the musical-note sculpture flag relief.
5. **Medium — Brick/glass materials & full render set:** Warm/saturate red brick with lower specular IOR level, add sky reflections to glazing, and render the complete 13-view + 11 matched view set when `r04` is built.
