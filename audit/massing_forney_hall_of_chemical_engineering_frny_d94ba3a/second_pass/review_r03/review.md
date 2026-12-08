# Independent Visual Review — Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, `r03`)

- **Building:** R14 Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`)
- **Revision:** `r03`
- **Asset:** `modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend` (2,423,651 bytes, real `.blend` file)
- **Verified SHA-256:** `0d0d7fcd447e02a223dcb2a8644dd774cc8abda419ed5f7e8cbb069239712b26` (exact match to `status.json`, `r03/build_info.json`, and `r03/fresh_open_check.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T16:25:00Z`
- **Exterior Score:** **9.25 / 10.0** (strong improvement over `r01` 8.55)
- **Interior Score:** **8.35 / 10.0** (adjusted from `r01` 8.75 after checking `I04`/`I05` atrium finishes and unpartitioned `plan_F1`–`F3` floors alongside major upgrades in G140 & G014)
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **No (`accepted: false`)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend` matching `status.json`, `build_info.json`, and `fresh_open_check.json`. |
| `reference_coverage` | **pass** | >85% of exterior perimeter (`F01`, `F02`, `P01`–`P03`, `W01`–`W03`, `A425`/`A427`, `D07`–`D09`) and all signature interior spaces (`I01`–`I08`) covered by committed photos + LiDAR/GIS. |
| `no_unresolved_material_discrepancy` | **pass** | Every `r01` exterior material discrepancy (NW void, dark diamond spandrels, slab slits, SE entrance pediment, S-corner downspout, NE crescent/NW facade grammar, coping z-fighting) is fixed in `r03`. |
| `reopen` | **pass** | `r03/fresh_open_check.json` confirms clean reopen in Blender 5.2.3 LTS (576 objects / 569 meshes). |
| `collection` | **pass** | Scene, collection, and `AssetRoot` present at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, procedural materials only. |
| `no_footprint_regression` | **pass** | GIS 485/12 footprint preserved (`X -70.733..18.535`, `Y 191.868..279.112`, `Z 0.0..27.5`). |

---

## Exterior Assessment (9.25 / 10.0)

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Windows and openings | 2.75 | 3.0 | Full 1939 SW/SE + 2004 addition NE/NW opening fidelity & NW void fixed; deducted for ~10–15% obscured unphotographed perimeter bays (-0.15) and flush East vestibule storefront / slightly heavy NE window muntins vs `P03` (-0.10). |
| Signature architecture | 2.35 | 2.5 | Exceptional 1939 stonework, basket-weave spandrels, SE swan-neck pediment/cartouche, SW portal, and 2004 curved limestone crescent; minor crescent chord faceting (-0.05), blank SW medallion disc & blocky SE scrolls (-0.05), simplified gutter/leader-head detail (-0.05). |
| Proportions, wings, roof & silhouette | 1.85 | 2.0 | Accurate L-plan + addition massing, L-shaped atrium skylight deck, and dark penthouses; SW-visible cluster of 4–5 slender exhaust stacks (`F01`/`P02`) absent from matched views and minor SE/NW roof equipment simplified vs `D07` (-0.15). |
| Materials, color & depth | 1.35 | 1.5 | Excellent mottled brick, copper patina, and clean daylight glazing; addition crescent drum reads cool grey vs warm golden-buff limestone in `P03` (-0.10), uniform hip-roof tiling with bright ridge seams (-0.05). |
| Whole-building consistency | 0.95 | 1.0 | Clean, cohesive geometry across all 13 official views and close-ups; minor unphotographed strips & crescent tonal delta (-0.05). |
| **Total** | **9.25** | **10.0** | |

### What separates Exterior from 10.0
1. Add the 4–5 slender vertical exhaust stacks visible above the SW roofline in `F01`/`P02` and add secondary rooftop ducts/units from `D07`.
2. Smooth the curved limestone crescent arc, shift its albedo warmer golden-buff and recess the East vestibule storefront doors to match `P03`.
3. Add carved relief to the SW bay-9 medallion and refine SE pediment scrolls.

---

## Interior Assessment (8.35 / 10.0)

*Scope exclusion:* Basement level `B` (rooms `B121`, `B137`, `B142 A–F`) is documented in `interior_layout.md` as fully below grade and excluded per brief 1.5 (`sp_render` ground constraint).

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 2.90 | 3.0 | Clean G/F1/F2/F3 slab alignment, double-height G014, raked G140, and open Henson Atrium; minor red-brick west window reveals inside G014 (`I07`) & tight skylight framing (-0.10). |
| Layout follows evidence | 2.35 | 3.0 | Strong G140, G014, and lobby display layouts; F1–F3 wings lack room-dividing cross-partition walls (`plan_F1`–`F3` read as open warehouse halls) (-0.40), no public floor plans (-0.15), barren crescent foyer (-0.10). |
| Signature interior spaces | 1.50 | 2.0 | Standout G140 Dow Auditorium (`I08`), G014 Unit Ops Lab (`I06`), and `I03` lobby research display; Henson Atrium renders very dark and misses `I04`/`I05` golden-ochre piers, white soffits, cylindrical pendants, and display cases (-0.30), G014 red-brick reveals/rail detail (-0.10), cool-grey G140 (-0.05), dim/tight `I01` hex wall (-0.05). |
| Materials, ceilings & lighting | 1.60 | 2.0 | Dim/underlit Henson Atrium, `int_i01_wall`, `int_lab_add`, and `int_room_sw` (-0.25); cool-grey G140 vs warm cream `I08` & G014 brick reveals (-0.15). |
| **Total** | **8.35** | **10.0** | |

### What separates Interior from 10.0
1. Add plausible bay-aligned interior cross-partition walls and doors across F1–F3 separating offices, classrooms, and labs.
2. Brighten the Henson Atrium and add its signature `I04`/`I05` golden-ochre piers, white cantilevered bridge soffits, cylindrical pendant lights, and lobby display cases.
3. Apply the `r04` WIP cream CMU window reveals in G014, warm the G140 wall/desk color toward `I08`, brighten `int_i01_wall`/`int_room_sw`/`int_lab_add`, and furnish the crescent foyer.
