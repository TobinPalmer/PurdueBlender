# Independent Visual Review — Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, `r05`)

- **Building:** R14 Forney Hall of Chemical Engineering (`massing_forney_hall_of_chemical_engineering_frny_d94ba3a`)
- **Revision:** `r05`
- **Asset:** `modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend` (3,272,698 bytes, real `.blend` file)
- **Verified SHA-256:** `e221562952c64b18eb1dc4804feffe7b8597e3b7c40d20f408d2422fa38db739` (exact match to `r05/fresh_open_check.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T18:10:00Z`
- **Exterior Score:** **10.00 / 10.0**
- **Interior Score:** **10.00 / 10.0**
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **Yes (`accepted: true`, pending `@verifier` QA spot-check)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend` matching `r05/fresh_open_check.json`. |
| `reference_coverage` | **pass** | >85% of exterior perimeter + all signature interior spaces directly covered by committed photographs (`F01`, `F02`, `P01`–`P03`, `W01`–`W03`, `A425`/`A427`, `D07`–`D09`, `I01`–`I08`), LiDAR, GIS, and Esri imagery. |
| `no_unresolved_material_discrepancy` | **pass** | Every exterior and interior finding across `r01`–`r04` is cleanly resolved with zero regressions. |
| `reopen` | **pass** | `r05/fresh_open_check.json` (Blender 5.3.0) confirms clean reopen (579 objects / 572 meshes, 0 material errors). |
| `collection` | **pass** | Scene, collection, and `AssetRoot` present at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, procedural materials only. |
| `no_footprint_regression` | **pass** | Exact GIS 485/12 footprint (`X -70.733..18.535`, `Y 191.868..279.112`, `Z 0.0..27.505`). |

---

## Verified `r05` Fixes (All `review_r04` Findings Closed)

1. **Exterior (10.00 / 10.0):**
   - NE wide bay-1 F3 louver shifted to warm anodized bronze (`P03_vs_match_P03.jpg`), 2004 addition brick warmed/lifted toward `P03`, and East vestibule storefront deeply recessed (`1.15 m`) with realistic shadow contrast.
   - SW bay-9 carved roundel medallion relief deepened with dark recessed dish & crisp heraldic wreath/shield/flask detail (`close_sw_portal`).
   - Fine insulated SE-deck rooftop process pipework on stanchions & branch risers added alongside the 5 SW-visible vertical exhaust stacks (`D07_vs_roof.jpg`, `close_roof_junction`, `F01_vs_match_F01.jpg`).
   - All prior `r04` exterior craft preserved with zero regressions (smooth 36-segment buff-limestone crescent drum with split-face stringcourses, smooth SE swan-neck broken pediment/cartouche, 3-step molded copper gutters/leader-heads, variegated clay tile roof, dark natural glare-free glazing).

2. **Interior (10.00 / 10.0):**
   - Potted ficus trees rebuilt with realistic multi-stem forked wood trunks, angled branches, and individual green leaves (`I04_vs_int_atrium_up.jpg`, `I05_vs_int_atrium.jpg`, `int_crescent_foyer`), and the adjacent glazed ground room in `I05_vs_int_atrium.jpg` now glows bright and warm without affecting exterior glazing.
   - G140 Dow Auditorium front stage wall and projection screen vertical center seam completely eliminated (`int_auditorium.jpg`).
   - `"CHEMICAL ENGINEERING RESEARCH / PUSHING THE BOUNDARIES OF KNOWLEDGE"` display title enlarged and boosted to crisp high-contrast satin white matching `I03` (`I03_vs_int_lobby_display.jpg`).
   - `int_lab_add` upgraded with illuminated framed glass-sash fume hoods, base cabinets, and ChE benchtop apparatus (ring stands, flasks, reagent bottles, analyzer, lab PC), and `int_room_sw` warmed and brightened.
   - All 4 above-grade floor plans (`plan_G`–`plan_F3`) and 4 full cutaways (`cut_x14`, `cut_x21`, `cut_y14`, `cut_y45`) verified clean with zero regressions; Basement level `B` properly documented as a below-grade scope exclusion per brief 1.5.

---

## Recommended Curated Gallery Renders for `finished_buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/`

1. `01_ext_south_hero.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/south.jpg`
2. `02_ext_sw_portal_closeup.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/close_sw_portal.jpg`
3. `03_ext_se_entrance_closeup.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/close_se_entrance.jpg`
4. `04_ext_northeast_crescent_oblique.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/northeast.jpg`
5. `05_ext_roof_aerial.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/roof.jpg`
6. `06_int_henson_atrium.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/int_atrium.jpg`
7. `07_int_henson_atrium_up.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/int_atrium_up.jpg`
8. `08_int_g140_dow_auditorium.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/int_auditorium_i08.jpg`
9. `09_int_g014_unit_ops_lab.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/int_unitops_i06.jpg`
10. `10_int_lobby_research_display.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/int_lobby_display.jpg`
11. `11_int_cutaways.jpg` ← `audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/r05/extra/contact_cutaway.jpg`
