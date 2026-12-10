# Independent Visual Review — R136 Henni's Hair Shop (`massing_henni_s_hair_shop_57f732b`) — `review_r01`

- **Reviewer:** `verifier-2` (Independent Visual Reviewer #2)
- **Asset Verified:** `modular/buildings/massing_henni_s_hair_shop_57f732b.blend` (`4,342,806` bytes)
- **Asset SHA-256:** `99dfd99033ed681efea4af13468f9291a77612cd3deb5558d610065733a524c7` (exact match)
- **Blender Version:** `5.3.1` (`--factory-startup` fresh-open verification)
- **Score:** **Exterior `8.9 / 10.0` · Interior `7.5 / 10.0` · Overall `8.2 / 10.0`**
- **Decision:** **`ACCEPTED = FALSE`** (5 targeted, high-impact exterior & interior fixes `F01`–`F05` required to reach strict `10.0 / 10.0`)

---

## 1. Executive Assessment

`revision_r01` is an impressively faithful reconstruction of **121 Northwestern Ave (Henni's Hair Shop)** against primary sources `S01`–`S08`: the flush black-bronze storefront, open-truss sloped awning exposing 7 cream steel trusses and 6 drum soffit lights, double-sided backlit `henni's / hairshop` blade sign with crimson underline & J-conduit, red/amber Paul Mitchell banners, glowing neon `OPEN` oval, corrected blank South party wall + 2.35 m North brick/awning return, and authentic Floor 1 salon floor (`S06-A/B/C`) are already near-10/10.

However, our independent fresh-open Blender 5.3.1 forensic audit and 6 targeted Cycles verification probes (`review_r01/renders/r01_v_*.png`) identified **5 concrete defects (`F01`–`F05`)** that must be fixed in `revision_r02` before 10.0/10.0 acceptance.

---

## 2. Independent Technical Gate Audit (`inspection_report.json`)

| Gate | Independent Result | Status |
|---|---|---|
| Asset SHA-256 | `99dfd99033ed681efea4af13468f9291a77612cd3deb5558d610065733a524c7` | PASS |
| Scene / Collection / Root | `Building_massing_henni_s_hair_shop_57f732b` / `Asset_...` / `AssetRoot_...`, `0` unparented, `0` stray cameras/fonts/curves/libs | PASS |
| Packed Textures & Lights | `23/23` packed RGBA (`0` `/tmp/` paths); `13/13` camera/glossy/transmission-invisible AREA lights | PASS |
| Material Depth | `61/61` non-flat PBR shaders (`0` 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood, `HENNI_Frosted_Privacy_Glass` present) | PASS |
| Manifold / Winding / Floating | `1,542` closed shells · `0` inverted · `0` non-manifold · `0` BFS floating `>18 mm` · `0` direct sky leaks | PASS |
| **Exact BVH SAT (`39,112` tris)** | **`4 mm`: `1 / 0 / 0` · `6 mm`: `1 / 0 / 0`** (`HENNI_Roof_Shingles` vs `HENNI_Roof_Vent_Dark`, `0.0 mm`, `0.12 cm²` at `uvz=(1.489, 4.383, 8.608)`) | **FAIL (`F01`)** |

---

## 3. Actionable Findings (`F01`–`F05`)

### `F01` (Minor — Technical Gate Failure, Exterior Roof)
- **Location:** `HENNI_Roof_And_Fixtures` NW static box vent flashing at local `uvz = (1.489, 4.383, 8.608)`.
- **Issue:** Independent 2D-clipped same-facing BVH SAT flags `1` `diff_mat` coplanar overlap (`dist_mm = 0.0`, `area = 0.12 cm²`) between `HENNI_Roof_Shingles` and `HENNI_Roof_Vent_Dark` at both `4 mm` and `6 mm`.
- **Required Fix:** Offset static box vent flashing flanges `>= 6 mm` normal off the shingle roof deck plane (or cleanly terminate flashing undersides off-plane) so both `4 mm` and `6 mm` SAT return literal `0 / 0 / 0`.

### `F02` (Major — Exterior East 2F Arched Windows & Roof Shingle UV Seams)
- **Location:** East 2F arched windows `Win E2_S` & `Win E2_N` (`u = 11.77, z = 5.13..6.75`); North & South roof slopes.
- **Issue:**
  1. Primary photo `S05-B` (and `discrepancy_checklist.md` #6) clearly shows a prominent **white vertical center mullion** dividing each 2F segmental-arched window into 2 tall vertical panes; `revision_r01` has only a horizontal middle bar and no vertical center mullion (`r01_v_ext_01_east_2f_arches_blade.png`, `ext_08`).
  2. Both roof shingle slopes exhibit **visible ridge-to-eave vertical UV panel seams** and **shifted/misaligned shingle courses** directly above and below both cut-through skylights (`r01_v_ext_02_roof_skylights_seams.png`, `ext_09`).
- **Required Fix:**
  1. Add the vertical white center mullion to both `Win E2_S` and `Win E2_N` matching `S05-B`.
  2. Assign one continuous slope-aligned world UV coordinate `(u, slope_dist)` across all triangles of each roof slope (including strips around both skylights) so shingle courses align seamlessly with zero vertical seams or course jumps.

### `F03` (Major — Interior F1 Shampoo Chair Severely Blocking SW ADA Restroom Doorway)
- **Location:** Floor 1 SW ADA restroom doorway (`u = 1.98, v = 0.72..1.58`) vs West-most shampoo station (`u = 2.38..2.95, v = 0.31..1.81`).
- **Issue:** Only `~0.40 m` separates the SW ADA restroom door from the West-most shampoo chair, which visually and physically blocks nearly half of the ADA doorway (`r01_v_int_01_f1_ada_door_clearance.png`, `int_06`, `cut_01`).
- **Required Fix:** Shift both South-wall shampoo chairs, bowls, and towel shelves eastward by `~0.65–0.75 m` (slightly tightening spacing toward the 3 South styling stations) so at least **`1.10 m`** of completely unobstructed clearance sits in front of the SW ADA restroom door.

### `F04` (Major — Interior F2 Protruding Stair Handrail & Missing SW Bedroom Door)
- **Location:** F2 stairwell guardrail East end (`u = 5.487, v = 5.16..5.33, z = 4.82`) & F2 SW private bedroom doorway (`u = 3.53..3.65, v = 2.65..3.48`).
- **Issue:**
  1. The sloped walnut stair handrail (`u = 2.280..5.502, z = 1.007..4.823`) cuts diagonally across the Floor 2 guardrail balusters and **juts out past the East end post into mid-air**, with truncated stair balusters ending behind the mid-rail (`r01_v_int_03_f2_stair_handrail_protrude.png`, `int_09`).
  2. The Floor 2 SW private bedroom doorway (`int_11`, `cut_02`) has a dark espresso frame but **no door leaf**.
- **Required Fix:**
  1. Terminate the sloped stair handrail cleanly into the East vertical guardrail newel post (`u <= 5.47 m`, zero protrusion past the post) and remove/integrate redundant overlapping stair balusters above `Z = 3.85 m`.
  2. Add a matching warm-walnut door leaf + brushed-stainless lever handle (closed or swung `~25°` into the bedroom) in the F2 SW private bedroom doorway.

### `F05` (Moderate — Interior F1 ADA Grab Bars, Missing F2 Baseboards & Blocky 2F Seating)
- **Location:** F1 SW ADA Restroom (`u = 0.26..1.17, v = 0.26..1.21, z = 0.92..0.96`); F2 drywall perimeter; F2 living & dining seating.
- **Issue:**
  1. F1 ADA grab bars are flat rectangular wall-glued bars with no stand-off flanges, and the rear bar (`z = 0.92..0.955`) visually rests right on top of the toilet tank lid (`z = 0.895`) (`r01_v_int_02_f1_ada_grabbar_toilet.png`, `int_07`).
  2. Floor 2 drywall walls have **0 perimeter baseboards** (`int_09`–`int_12`), leaving raw wall-to-oak seams.
  3. F2 living room sofa (thin tall back slab, hard square arms, upright brick throw pillows), mustard armchair, and flat-slab dining chairs (`int_10`, `int_11`) read much blockier than Floor 1's beveled salon chairs.
- **Required Fix:**
  1. Rebuild both F1 ADA grab bars as cylindrical (`38 mm` dia) stainless tubes on circular wall escutcheon flanges (`40 mm` stand-off) and raise the rear bar to `Z = 1.00–1.02 m` cleanly above the tank lid.
  2. Add continuous perimeter baseboards along all Floor 2 drywall walls (broken cleanly at doorways and bath tile).
  3. Refine the F2 sofa, armchair, throw pillows, and dining chairs with soft, contoured beveled upholstery matching Floor 1's salon seating polish.

*(Note: Independent close-up probe `r01_v_int_04_f2_bath_vanity_door_clip.png` confirmed the F2 NW bathroom vanity clears the door casing cleanly by `~28 cm` with zero clipping.)*

---

## 4. Scoring Breakdown

### Exterior — `8.9 / 10.0`
- **Windows, glazing & openings:** `2.5 / 3.0` (`-0.5` `F02`)
- **Signature architectural features:** `2.5 / 2.5`
- **Proportions, roof & silhouette:** `1.8 / 2.0` (`-0.2` `F01`/`F02`)
- **Materials, color & depth:** `1.2 / 1.5` (`-0.3` `F02`)
- **Whole-building consistency:** `0.9 / 1.0` (`-0.1` `F01`)

### Interior — `7.5 / 10.0`
- **Architectural layout, circulation & floorplan fidelity:** `1.2 / 2.0` (`-0.8` `F03`/`F04`)
- **Furnishings, fixtures & equipment realism:** `1.8 / 2.5` (`-0.7` `F05`)
- **Materials, lighting, trim & signage:** `1.6 / 2.0` (`-0.4` `F05`)
- **Zero clipping, floating & geometry integrity:** `1.6 / 2.0` (`-0.4` `F04`)
- **Cutaway & room-by-room visual polish:** `1.3 / 1.5` (`-0.2` `F03`–`F05`)
