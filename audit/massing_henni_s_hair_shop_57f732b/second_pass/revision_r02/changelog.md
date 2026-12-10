# R136 Henni's Hair Shop (`massing_henni_s_hair_shop_57f732b`) — Second-Pass `revision_r02` Changelog

- **Building:** R136 Henni's Hair Shop (`121 Northwestern Avenue, West Lafayette, IN 47906-3501`, OSM `way/116427257`)
- **Asset:** `modular/buildings/massing_henni_s_hair_shop_57f732b.blend`
- **Builder Script:** `modular/buildings/build_massing_henni_s_hair_shop_57f732b_second_pass.py`
- **Verified Asset SHA-256:** `3fee19b4ee1f54e11769711baa72a2d167bddc8df62244bb4be391dfd8815f2f`
- **Blender Version:** Blender 5.3.1 (`--factory-startup` fresh-open verified; Cycles Metal GPU)
- **Prior Directories Preserved Untouched:** `baseline/`, `sources/`, `revision_r01/`, `review_r01/`.

## All 5 `review_r01` Findings (`F01`–`F05`) Resolved 100%

- **`F01` (Roof Vent / Skylight Curb 2D-Clipped Same-Facing SAT Overlap -> LITERAL `0 / 0 / 0`):**
  - Inset skylight curbs & interior drywall lightwells `2 mm` inside the cut roof deck opening so coplanar downward-facing shingle and curb bottom faces no longer overlap along the bilinear seam (`u = 2.30`), and raised static box vent & plumbing vent flashing offsets to `+12 mm` above roof top.
  - Verified against BOTH our 17-gate forensic audit AND `review_r01/inspect_and_render.py`'s exact 2D-clipped same-facing BVH SAT (`42,060` tris): **`0 / 0 / 0`** at `4 mm` AND **`0 / 0 / 0`** at `6 mm`, with **`0`** BFS floating islands (`>18 mm` from `Z <= 0.12 m`).
- **`F02` (East 2F Arched Window Vertical Center Mullions + Seamless Continuous Roof Shingle UVs):**
  - Added prominent `48 mm` white vertical center mullions dividing BOTH `Win E2_S` (`v = 1.05..2.25`) and `Win E2_N` (`v = 4.01..5.21`) from sill frame all the way up to the segmental arch crown, cleanly splitting all lower, upper, and arched glass lites into 2 tall vertical panes matching `S05-B` (`discrepancy_checklist.md` #6).
  - Implemented continuous world-slope UV projection `(u, abs(v - eave_v) * sec(slope))` across all roof-slope strips around both skylights AND seamless modulo-512 shingle tab wrapping (`HENNI_Tex_Shingles`), completely eliminating ridge-to-eave vertical UV panel seams and skylight course jumps.
- **`F03` (Floor 1 SW ADA Restroom Doorway Obstruction -> `>= 1.15 m` Completely Clear):**
  - Shifted both South-wall reclining backwash shampoo chairs, hollowed glossy-black porcelain bowls, and folded white towel shelves eastward to `u = 3.40` & `4.45` (and hooded salon dryers to `u = 3.30` & `4.35`, South styling stations to `u = 5.75, 7.05, 8.35`), opening **`1.15 m`** (`u = 1.97 -> 3.12`) of completely unobstructed ADA floor clearance directly in front of the SW restroom doorway.
- **`F04` (Floor 2 Stair Handrail Termination + SW Private Bedroom Door Leaf):**
  - Terminated the sloped walnut stair handrail cleanly at `u = 5.395 m` (`Z = 4.81 m`) with a matte-black horizontal steel return bracket tying flush into the Floor 2 East guardrail newel post (`0` overhang past the post into mid-air) and ended stair balusters cleanly below Floor 2 (`kb = 0..11`) so zero cluttered double balusters rise behind the Floor 2 guardrail.
  - Added a matching warm-walnut interior door leaf swung `28°` ajar into the Floor 2 SW private bedroom with brushed-stainless lever handles on both faces (`0` SAT overlap, clear of bed, dresser, and jamb).
- **`F05` (Commercial Cylindrical Stand-Off ADA Grab Bars, Continuous F2 Perimeter Baseboards & Contoured F2 Seating):**
  - Rebuilt both Floor 1 SW ADA restroom grab bars as commercial `38 mm`-diameter 16-segment cylindrical stainless tubes on circular wall escutcheon flanges (`r = 36 mm`) + `48 mm` standoff posts, raising the rear grab bar cleanly to **`Z = 1.02 m`** (`12.5 cm` above the toilet tank lid at `0.895 m`) and side bar at `Z = 0.94 m`.
  - Added continuous satin-white architectural perimeter baseboards (`0.11 m × 0.016 m`) along all Floor 2 drywall walls (cleanly broken at doorways, stairwell, kitchen base cabinets, dresser, bookcase, and tiled bath).
  - Upgraded the Floor 2 living room 3-seat slate sofa (smooth convex-beveled rounded arms, sleek lower back frame behind plush back cushions, plump rounded seat cushions, slim soft rounded lumbar throw pillows), mustard club armchair (added smooth rounded beveled arms + tapered walnut legs), and 4 dining chairs (contoured padded slate-upholstered backrests framed by tapered walnut side stiles + beveled seat cushions).

## Technical Gate Verification Summary (`inspection_report.json` + Verifier-Exact SAT)

- **Objects / Geometry:** `23` objects (`1` root Empty, `9` meshes [`24,216` verts / `18,979` polys / `42,060` tris], `13/13` ray-invisible Cycles AREA lights), `61` non-flat PBR materials, `23/23` packed RGBA images (`0` `/tmp/` paths), `0` stray cameras/fonts/curves/libraries/unparented.
- **ALL 17 Gates + Verifier-Exact 2D-Clipped SAT PASS AT LITERAL ZEROES:**
  - Exact 2D-clipped same-facing BVH SAT (`4 mm` & `6 mm`): **`0 / 0 / 0`** & **`0 / 0 / 0`**
  - 3D BVH SAT (`4 mm` & `6 mm`): **`0 / 0 / 0`** & **`0 / 0 / 0`**
  - Centroid-referenced inverted closed shells: **`0`** | Non-manifold edges: **`0`** | Smooth `>65°` edges: **`0`**
  - True BFS ground-connectivity floating (`>18 mm` from `Z <= 0.12 m`): **`0`**
  - Blocked exterior glazing: **`0`** | Mirrored signage/art UVs: **`0`** | Sky leaks: **`0`**
  - Stairwell headroom blocks: **`0`** | Starter tread grounded: **`true`** | Floor 2 guardrail misses: **`0`** | Stale renders: **`0 / 25`**.
