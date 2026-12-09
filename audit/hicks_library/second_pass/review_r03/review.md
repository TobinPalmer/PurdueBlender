# Independent Second-Pass Visual Review — Hicks Undergraduate Library (`hicks_library`, `r03`)

- **Reviewer:** `rev-w2-a` (Independent visual review agent)
- **Reviewed at:** `2026-12-08T16:20:00Z`
- **Mode:** `exterior_only` (Wave 2 — interior inspected for presence/through-glazing defects only, not scored)
- **Asset path:** `modular/buildings/hicks_library.blend`
- **Verified SHA-256 on disk:** `4baa83081fa49493ecbef387f492ee957ddf61b43449d771534745949f0d5cfd` (matches `status.json`, `r03/fresh_open.json`, and `r03/build_log.json`)
- **Exterior Score:** **9.05 / 10.0** (major gain from r01 `7.15 / 10.0`)
- **Interior Score:** `null` (`interior_status`: `partial`)
- **Exterior Gates:** **6/7 PASS**, 1 FAIL (`no_unresolved_material_discrepancy`)
- **Full 10/10 Acceptance (`accepted`):** **`false`** (`exterior_accepted_10: false`)

## Criterion Breakdown

| Criterion | Max | Awarded | Deducted | Key Observations |
| --- | ---: | ---: | ---: | --- |
| Windows & openings | 3.00 | 2.70 | -0.30 | Major fixes landed: both South slots, West slot, East S-end door, West 4 bays on 0.66 m brick knee wall, North doorless 3\|4\|3 bays + 2 full-depth piers, and South central door + 2+2 bays. Deductions: -0.15 uneven East storefront mullions with unsupported 0.45 m sliver bay beside the door (`hp_edoor.jpg`, `c_erecess2.jpg`); -0.05 placeholder bar signage & duplicated yellow card on West door (`w_elev.jpg` vs `lib17_west_1200x1200.jpg`); -0.10 S/N modern eye-level coverage limits. |
| Signature architecture | 2.50 | 2.15 | -0.35 | Berm slots, vertical control joints, light-grey coping, and knee walls added cleanly. Deductions: -0.25 prominent spurious smooth dark-grey fascia slab below a proud soldier course across all four recesses (`hp_edoor.jpg`, `hp_eslot.jpg`, `hp_nface.jpg` vs `WILCOX15_NE`, `LIB17_WEST`, `EA205` where flush brick soldier courses meet the soffit directly); -0.05 oversized dark-grey block under the berm limestone toe-cap (`hp_toecap.jpg`); -0.05 minor flashing/lap-seam/2026-D9 items. |
| Proportions, wings, roof | 2.00 | 1.95 | -0.05 | Exact GIS FID 197 footprint, 0.75–0.80 m tightened recess depths, `4.80 m` parapet, and south planting island align tightly with `cmp_phys23.jpg` and `cmp_plan_orthophoto.jpg`; -0.05 minor berm-crest range (`1.75` vs `1.85 +/- 0.10 m`) and south island boundary truncation. |
| Materials & colour | 1.50 | 1.35 | -0.15 | Wall brick median matches `WILCOX15_NE` closely (`83,71,69` vs `85,73,70`); light-grey coping fixed. Deductions: -0.10 berm pavers still noticeably darker/duller brown than sunlit warm terracotta-buff in `WILCOX15_NE` (`photo_stats.txt`) + flat dark-grey toe-cap pedestal; -0.05 low brick unit-to-unit variegation CV (`0.05` vs `0.14-0.30`) + non-existent grey fascia material. |
| Whole-building consistency | 1.00 | 0.90 | -0.10 | All four elevations now share consistent slot/berm/recess architecture and clean glazing backing (`cut_x.jpg`). Deductions: -0.05 spurious grey fascia slab repeats on all four faces; -0.05 reduced r03 render set omits SW, SE, and NW 3/4 oblique views. |
| **Total** | **10.00** | **9.05** | **-0.95** | **Fails `no_unresolved_material_discrepancy` gate.** |

## Major Improvements Since r01 (7.15 -> 9.05)

- Added the three missing slot windows (South x2, West x1) with sloped paver sills and deep-set glazing, and corrected the East slot sill/head.
- Relocated the East main entrance door pair to the south end of the recess and tightened all recess depths from 1.6 m to 0.75–0.80 m.
- Rebuilt West recess as S-end door + 4 equal bays on a 0.66 m brick knee wall (matching `lib17_west_1200x1200.jpg`) and North recess as doorless 3|4|3 bays between full-depth 1.42 m piers with continuous lawn (`earchives_pulibraries_205.jpg`).
- Darkened wall brick to purple-brown, added vertical control joints and light-grey gravel-stop coping, added the south stadium planting island, and parented all 311 loose furnishings to `AssetRoot_hicks_library`.

## Required Corrections (Remaining Material Findings)

1. **Remove spurious dark-grey recess fascia slab & make soldier lintels flush (high / gate failure, -0.25 + -0.05 consistency):** Across `hp_edoor.jpg`, `hp_eslot.jpg`, `hp_nface.jpg`, `lib17_west_1200x1200.jpg`, and `earchives_pulibraries_205.jpg`, the brick soldier course is flush with the running-bond wall and terminates directly at the recessed soffit with NO exterior dark-grey fascia slab beneath it.
2. **Fix East storefront mullion spacing (high / gate failure, -0.15):** Eliminate the unsupported `0.45 m` sliver bay immediately north of the East door (`y=0.0..0.45`) so the fixed glazing reads as regular equal bays matching `WILCOX15_NE`.
3. **Brighten berm pavers & refine corner toe-cap pedestal (medium, -0.15 combined):** Bring berm pavers up toward the warm sunlit terracotta-buff of `WILCOX15_NE`, and replace the tall dark-grey block under the triangular limestone toe-cap with a compact cap recessed flush into the brick toe curb (`hp_toecap.jpg`).
4. **Wall brick variegation, signage, full oblique renders & interior (low / campus 10/10):** Increase wall brick CV, replace grey text bars and remove the yellow notice card from the West door, render full 3/4 oblique views in the next revision, and upgrade the partial interior for full campus 10/10 acceptance.

## Interior Presence (`exterior_only`)

- **Level:** `partial` (retained subterranean first-pass study floor + spiral stair + 311 furnishings now parented to `AssetRoot_hicks_library`, plus shallow grade-level lobby floor/ceiling/core backing).
- **Through-glazing check:** Verified clean in `r03/interior_cuts/cut_x.jpg`, `c_erecess2.jpg`, and `c_nrecess.jpg` (no voids, clipping, or slabs intersecting glazing).
