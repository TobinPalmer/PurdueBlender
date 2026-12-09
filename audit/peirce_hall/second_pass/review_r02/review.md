# Independent Second-Pass Visual Review — Peirce Hall (`peirce_hall`, `r02`)

- **Reviewer:** `rev-w2-a` (Independent visual review agent)
- **Reviewed at:** `2026-12-08T16:25:00Z`
- **Mode:** `exterior_only` (Wave 2 — interior inspected for presence/through-glazing defects only, not scored)
- **Asset path:** `modular/buildings/peirce_hall.blend`
- **Verified SHA-256 on disk:** `86275803271da366792a4215e2e6912135b1f4c3dca27dad23408c276ea68d3c` (matches `status.json`, `HANDOFF.md`, `change_log.md` r02 rebuild 2, and `r02/fresh_open_r02.json`)
- **Exterior Score:** **9.50 / 10.0** (up from r01 `8.60 / 10.0`)
- **Interior Score:** `null` (`interior_status`: `partial`)
- **Exterior Gates:** **7/7 PASS** (`no_unresolved_material_discrepancy` resolved from r01)
- **Full 10/10 Acceptance (`accepted`):** **`false`** (`exterior_accepted_10: false`; meets the older 9.5/10 exterior-only bar with all exterior gates passing, but exterior is 9.50 < 10.0 and interior remains partial/unupgraded)

## Criterion Breakdown

| Criterion | Max | Awarded | Deducted | Key Observations |
| --- | ---: | ---: | ---: | --- |
| Windows & openings | 3.00 | 2.80 | -0.20 | Every r01 opening defect fixed: NE segment middle row replaced with 6 real tall glazed windows (`SC-SV`), WingS 9 invented party-wall openings removed, NotchN shifted to 4 blind-middle + 3 glazed-middle (`ORTHO-2023`), MainS pitch fixed to 1.60 m, and WingE upgraded to 3 glazed bays (`ORTHO-2013`). Deductions: -0.15 coverage limits (~30% of openings lack direct eye-level photos, including North centre-west group after re-identifying `WB-BANNER-2010`/`WB-BLDG1-2002` as West face, plus East/NE/NotchN/WingE ground rows & WingW); -0.05 NotchN/WingE confirmed only via leaning 3-in orthos. |
| Signature architecture | 2.50 | 2.40 | -0.10 | NE 3-storey glazed identity, West 3×3×3 blind-middle motif, SW louvre enclosure + braced gate, updated NW service door (`cu_north_door.jpg`), and windowless off-white south shaft projection (`ProjS`/`ProjW`) all align well; -0.05 featureless flat `ProjS`/`ProjW` block (ortho-only); -0.05 unphotographed elevation & branch-occluded NW door detail limits. |
| Proportions, wings, roof | 2.00 | 1.95 | -0.05 | Exact GIS FID 506 outline, LiDAR roof/coping match, lowered `10.90/11.00 m` south projection with main coping behind, and all four rooftop equipment groups (NW 3-unit chain, SW fan + south exhaust pipe, NE unit + hood + mast, SE vent) registered tightly to `ORTHO-2018`/`ORTHO-2013`; -0.05 estimated secondary unit heights/pipe drop. |
| Materials & colour | 1.50 | 1.40 | -0.10 | Major brick fix: sunlit West wall mean `(168.1, 102.3, 88.0)` lands right inside `P1-ORIG` target (`p1_orig_vs_p1_match.jpg`), and roof membrane darkened to mid-dark warm grey (`roof_ortho2018_2013_vs_sp_roof.jpg`); -0.05 uniform masonry/limestone weathering; -0.05 flat untextured roof membrane & `ProjS`/`ProjW` cladding. |
| Whole-building consistency | 1.00 | 0.95 | -0.05 | Clean, watertight across all 13 `sp_render` and 15 `render_peirce` views with no visible coplanar patches or glazing bleed; -0.05 stark flat `ProjS`/`ProjW` block, uniform closed blinds on 4 NotchN top bays (hiding interior mural), and analogy-based ground zones. |
| **Total** | **10.00** | **9.50** | **-0.50** | **All 7 exterior gates PASS.** |

## Resolution of r01 Findings

All 8 geometric/material findings from `review_r01` (8.60/10) were substantively resolved in `r02`:
- **NE middle row (r01 high/gate):** Replaced 6 blind panels with 6 tall white-framed double-hung windows (`3+3`) matching `SC-SV`.
- **Brick & mortar colour (r01 high):** Narrowed mortar joints (`0.0095 -> 0.0042`) and shifted brick to saturated orange-red (`168.1, 102.3, 88.0` vs `P1-ORIG` `161-173, 97-103, 82-88`).
- **WingS party wall (r01 medium):** Removed all 9 invented openings and base course along the CL50 shared party wall.
- **NotchN, MainS & WingE bays (r01 medium + new ORTHO-2013):** Re-registered NotchN bays (`5.39..10.01` blind-middle + `13.93..17.01` glazed-middle), set MainS pitch to `1.60 m`, and expanded WingE to 3 glazed bays (`winge_vs_2013_east.jpg`).
- **Roof equipment, projection height & membrane (r01 medium/low):** Added complete NW 3-unit chain, SW fan + exhaust pipe over MainS coping, NE unit/hood/mast, and SE vent registered to `ORTHO-2018`/`ORTHO-2013`; lowered `ProjS`/`ProjW` to `10.90/11.00 m` in windowless pale cladding; darkened roof membrane to mid-dark warm grey; enlarged NW service door white surround and upper louvre panel.

## Independent Source-Attribution Catch (`WB-BANNER-2010` & `WB-BLDG1-2002`)

Visual inspection of `sources/wayback_2010_psych_banner_north_face.jpg` and `sources/wayback_2002_psych_building1_north_nw.jpg` shows that both photographs were taken from north of the Psychological Sciences sign looking **South along University Street** with Peirce Hall on the left — depicting the **West face** (`3+3+3` bays, Bay 3 special panel, yellow fire hydrant down the sidewalk), **not** the North face. Consequently, the North centre-west group (`x = -11.04..-7.96`, 9 openings) remains without direct photo verification and is retained in the `-0.15` coverage deduction. `reference_index.json` and `second_pass_findings.md` should correct this attribution.

## Remaining Findings (to reach 10.0/10)

1. **Correct `WB-BANNER-2010` / `WB-BLDG1-2002` face attribution (medium):** Re-tag as West face and note North centre-west as still unphotographed.
2. **Surface & cladding refinement (low, -0.15 combined):** Add subtle masonry/limestone weathering, gravel/membrane mottling on the roof, and subtle panel/joint detail on `ProjS`/`ProjW`.
3. **Coverage limits & Interior (required for full campus 10/10):** Ground-level photos of North centre-west, East/NE/Notch ground rows, and `ProjS` would close exterior coverage gaps; a full evidence-based interior upgrade is required for full campus 10/10 acceptance (`accepted: true`).

## Interior Presence (`exterior_only`)

- **Level:** `partial` (660 retained first-pass interpretive interior objects across three reshaped floor plates, schematic partitions, stairs, furnishings, and third-floor mural moved +0.45 m north; 12 envelope-crossing objects hidden with `hide_render`).
- **Through-glazing check:** Clean across all exterior views with no voids, clipping, or slabs intersecting glazing.
