# Independent Visual Review — Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, `r04`)

- **Building:** R14 Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`)
- **Revision:** `r04`
- **Asset:** `modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend` (3,193,494 bytes, real `.blend` file)
- **Verified SHA-256:** `870356a3f346f34e60b303415079c3517133882a07fe042b0d2b58bb469e3961` (exact match to `r04/fresh_open_check.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T17:52:00Z`
- **Exterior Score:** **9.65 / 10.0** (up from `r03` 9.25)
- **Interior Score:** **9.50 / 10.0** (up +1.15 from `r03` 8.35)
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **No (`accepted: false`)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend` matching `r04/fresh_open_check.json`. |
| `reference_coverage` | **pass** | >85% of exterior perimeter + all signature interior spaces backed by committed photos (`F01`, `F02`, `P01`–`P03`, `W01`–`W03`, `A425`/`A427`, `D07`–`D09`, `I01`–`I08`), LiDAR, GIS, and Esri imagery. |
| `no_unresolved_material_discrepancy` | **pass** | Every exterior and interior `review_r03` finding is cleanly fixed in `r04`. |
| `reopen` | **pass** | `r04/fresh_open_check.json` (Blender 5.3.0) confirms clean reopen (579 objects / 572 meshes). |
| `collection` | **pass** | Scene, collection, and `AssetRoot` present at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, procedural materials only. |
| `no_footprint_regression` | **pass** | GIS 485/12 footprint preserved (`X -70.733..18.535`, `Y 191.868..279.112`, `Z 0.0..27.505`). |

---

## Exterior Assessment (9.65 / 10.0)

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Windows and openings | 2.85 | 3.0 | Full 1939 + 2004 fidelity & deeply recessed East vestibule storefront; deducted for ~10–15% obscured unphotographed perimeter bays (-0.10) and dark-charcoal vs bronze NE bay-1 F3 louver / minor vestibule transom detail (-0.05). |
| Signature architecture | 2.45 | 2.5 | Outstanding 3D SW carved medallion, smooth SE swan-neck pediment/cartouche, molded copper gutters/leader-heads, and 36-segment buff-limestone crescent with split-face stringcourses; tiny deduction for subtle medallion seal relief & obscured NE end trim (-0.05). |
| Proportions, wings, roof & silhouette | 1.95 | 2.0 | 5 slender vertical lab exhaust stacks accurately triangulated above SW roofline in both `match_F01` and `match_P02` + W stack, 3-fan row, ducts, vents, hatches; minor SE-deck pipework simplification (-0.05). |
| Materials, color & depth | 1.45 | 1.5 | Warm golden-buff crescent limestone, variegated brick/clay tile, patinated copper, glare-free glazing; 2004 addition brick leans slightly dark brown-red vs `P03` & 1939 roof covering estimate (-0.05). |
| Whole-building consistency | 0.95 | 1.0 | Spotless across all 13 official views, close-ups, glazing checks, and comparisons; minor deduction solely for ~10–15% obscured unphotographed perimeter strips (-0.05). |
| **Total** | **9.65** | **10.0** | |

---

## Interior Assessment (9.50 / 10.0)

*Scope exclusion:* Basement level `B` (rooms `B121`, `B137`, `B142 A–F`) is documented in `interior_layout.md` as fully below grade and excluded per brief 1.5 (`sp_render` ground constraint).

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.00 | 3.0 | Flawless alignment across all 4 above-grade levels, double-height G014 (now with cream CMU window reveals), raked G140, open Henson Atrium, and 4 crisp cutaways/plans. |
| Layout follows evidence | 2.85 | 3.0 | Complete bay-aligned F1–F3 office/suite partitions & doors, closed SW corridor bay, and furnished crescent foyer; minor deduction for unobtainable public floor plans & bare lab benchtops in `int_lab_add` (-0.15). |
| Signature interior spaces | 1.80 | 2.0 | Superb Henson Atrium (`I04`/`I05`), G014 Unit Ops (`I06`), G140 Dow Auditorium (`I08`), and `I03` lobby display; deducted for smooth cartoon-clay-blob ficus trees & dim adjacent glazed room (-0.10), sharp vertical center shading seam on G140 front wall/screen in `int_auditorium` (-0.05), and slightly small/low-contrast `I03` title lettering (-0.05). |
| Materials, ceilings & lighting | 1.85 | 2.0 | Warm balanced lighting with dark natural exterior glazing; deducted for `int_auditorium` front-wall center seam (-0.05), blobby ficus tree geometry/material (-0.05), and slightly dim `int_room_sw`/`int_lab_add` (-0.05). |
| **Total** | **9.50** | **10.0** | |

### Remaining Polish Items Toward 10.0
1. Replace the smooth green clay-sphere potted ficus trees in Henson Atrium and crescent foyer with layered multi-leaf foliage clusters, and brighten the adjacent glazed ground room in `I05_vs_int_atrium.jpg`.
2. Fix the crisp vertical center shading/brightness seam down the front stage wall and projection screen in `int_auditorium`.
3. Enlarge/sharpen the `"CHEMICAL ENGINEERING RESEARCH / PUSHING THE BOUNDARIES OF KNOWLEDGE"` title in `I03_vs_int_lobby_display.jpg`, warm/brighten `int_room_sw` & `int_lab_add`, and add fume hoods/simple benchtop apparatus in `int_lab_add`.
4. Exterior micro-polish: shift NE bay-1 F3 louver to warm bronze, lift 2004 addition brick warmth slightly toward `P03`, and deepen SW medallion carved relief contrast.
