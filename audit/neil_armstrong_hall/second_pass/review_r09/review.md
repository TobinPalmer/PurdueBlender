# Independent Second-Pass Visual Review — Neil Armstrong Hall (`neil_armstrong_hall`, `r09`)

- **Reviewer:** `rev-w1-d` (independent visual reviewer)
- **Reviewed at:** 2026-12-08T16:10:00Z
- **Mode:** `exterior_and_interior` (Wave 1)
- **Saved Asset:** `modular/buildings/neil_armstrong_hall.blend`
- **Verified Asset SHA-256:** `98cdcb520153ca09ddbf7d3d1cf1ac5848e89022a260a666ef736f4ff2b7c543` (`r09`; note `r10` was only built in cache and never installed)
- **Exterior Score:** **6.20 / 10.0**
- **Interior Score:** **7.25 / 10.0**
- **Accepted (10.0/10 threshold):** **NO (`accepted: false`)**

## Exterior Rubric Summary (6.20 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows & openings | 3.0 | 2.00 | Opaque white NW doors bay (`-0.35`); unimplemented/unrendered East tower & SE door bay (`-0.35`); south rear 4 door pairs vs 2 + bare courtyard return windows (`-0.20`); projecting SW upper window hoods (`-0.10`) |
| Signature architecture | 2.5 | 1.65 | Missing East tower/prow (`-0.35`); opaque box-like south sunshades (`-0.25`); spurious SW brick belt course + stray white vertical bar (`-0.15`); undersized recessed statue (`-0.10`) |
| Proportions, wings & roof | 2.0 | 1.00 | ~12.8 m west-wing overshoot vs GIS (`-0.45`); missing ~100 m mechanical penthouse & east roof court (`-0.35`); ~1.3 m floating building from Z=-1.40 hidden strays (`-0.20`) |
| Materials, color & depth | 1.5 | 1.15 | Opaque white NW entrance panels & glaring W3 ceiling light grid (`-0.20`); black south frame artifact & flat roof/vestibule materials (`-0.15`) |
| Whole-building consistency | 1.0 | 0.40 | Missing all 13 official `sp_render` views (`-0.45`); visible floating shadow gap in every exterior view (`-0.15`) |
| **Total** | **10.0** | **6.20** | |

## Interior Rubric Summary (7.25 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels & slabs | 3.0 | 2.50 | Z=-1.40 hidden strays / -0.25 stair foot (`-0.25`); missing stacked L2/L3 NW skywalk bridges & open east tower levels (`-0.25`) |
| Layout follows evidence | 3.0 | 2.20 | West wing L1 missing Amelia's Cafe, angled atrium vestibule, and 150-seat ARMS 1010 (`-0.45`); W3 desk grid vs Suite 3000 offices (`-0.20`); west-wing footprint stretch & black ceiling caps in `plan_L2` (`-0.15`) |
| Signature interior spaces | 2.0 | 1.15 | ARMS 1010 bare box with ~36 cube chairs (`-0.45`); NW lobby missing ACM vestibule, skywalks, X-37B, Hall of Heroes mural (`-0.25`); Kurz Atrium capsule shape/thick rods, legacy floor compass, plain grey vestibule (`-0.15`) |
| Materials, ceilings, lighting & glazing | 2.0 | 1.40 | Plain grey L2 corridor & dim east lobby vs terrazzo/mustard piers (`-0.25`); skewed high-bay stair & blank white walls (`-0.20`); emissive white screens & harsh W3 ceiling grids through glass (`-0.15`) |
| **Total** | **10.0** | **7.25** | |

## Gates
- **Pass:** `identity`, `reference_coverage`, `reopen`, `collection`, `portability`
- **Fail:** `no_unresolved_material_discrepancy`, `no_footprint_regression`

## Top Required Corrections
1. Fix hidden stray transforms (`Z_min = -1.40 m`) so the building rests solidly at grade.
2. Correct the ~12.8 m West Wing / NW prow footprint overshoot against Purdue GIS FID 399 ARMS.
3. Add the full main-bar mechanical penthouse, open east roof court with trusses, and Research Answer 8 East glazed stair tower + 2.2 m SE door bay, then render the complete 13-view `sp_render` set.
4. Make the NW entrance doors bay transparent with 2 pairs of glazed doors in a silver-ACM vestibule, add stacked L2/L3 skywalk bridges and the X-37B model, and rebuild ARMS 1010 as the 150-seat 3-segment faceted amphitheater.
