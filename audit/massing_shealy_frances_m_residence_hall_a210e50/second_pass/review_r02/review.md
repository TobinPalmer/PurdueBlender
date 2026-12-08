# Independent Visual Review — Rank 129: Frances M. Shealy Residence Hall (`r02`)

- **Building ID:** `massing_shealy_frances_m_residence_hall_a210e50`
- **Asset:** `modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend`
- **Verified Disk SHA-256:** `e83b127ce17a9921125d213940868a9faa80e47ae47dc7a437e00fed85bf1239` (5,805,803 bytes — exact match with `r02/fresh_open_check.json`; **40/40 PNGs strictly post-date final `.blend`**)
- **Reviewer:** `v-1` (Independent Visual Reviewer)
- **Scores:** **Exterior `9.15 / 10.0`** · **Interior `8.05 / 10.0`** · **Gates: `6 / 7 PASS`** (`no_unresolved_material_discrepancy` FAIL) · **Accepted:** `false`

---

## Summary of `r02` Progress

Massive leap from `r01` (`8.10 / 5.40`):
- **All `r01` critical roof/SAT/shell blockers resolved:** `0/0` strict 6.5 mm 2D-clipped SAT overlaps across `110,725` polygons, `0/439` blocked glazing, `0/141` bad visible lights, `10/10` packed RGBA textures; zero white ceiling triangles poking through South roof valley (`probe_ext_01`), zero slate in 3F glass (`probe_ext_03`), sculpted Lion-and-Shield overdoor relief & four-centered Tudor North portal (`ext_02`), straight-sloped North gable w/ 2-step corner kneelers (`probe_ext_02`), flush brick wall-gables (`ext_03..06`), zero 4F roof tents indoors (`probe_int_03`), symmetric East & West staircases (`B<->F04`), and 100% partitioned/lit wings across all 5 levels (`plan_00..03`).

---

## Concrete Fixes Required for `r03` -> `10.0 / 10.0`

### Exterior (`9.15 / 10.0`)
1. **`EXT-R2-1` (Glazing Reflectance, 1F Bay Plinths, & North Door):**
   - Add Cycles `Backfacing`/Fresnel exterior sky reflection to window glass so daylight elevations (`ext_01..10`, `probe_ext_02/03`) stop looking like glass-less openings while keeping interior views clear.
   - Wrap BOTH 1F polygonal bay bases below the water-table (`ext_01`, `ext_03`, `ext_05`) in **running-bond red brick with staggered Indiana limestone corner quoins** (`sv_02`, `sv_05`).
   - Refine the North arched dark-oak entry door (`ext_02`) into a continuous beveled stile-and-rail Tudor leaf (removing the horizontal panel seam under the glass) with a dark-bronze wrought pull handle.
2. **`EXT-R2-2` (Hedges, Cupola Dome, & North Gable Peak):**
   - Replace the pixelated voxel-stair South courtyard hedges (`ext_07`, `ext_12`) and flat-shaded polygonal North front shrubs (`ext_01`) with smooth organic multi-clump evergreen plantings in low stone-curbed dark mulch beds.
   - Smooth-shade/subdivide the verdigris-copper cupola dome (`ext_14`, 24+ segments w/ standing-seam ribs & dark louvered lantern openings) and seal the dark triangular underside of the North gable ridge peeking above the South ridge in `probe_ext_01`.

### Interior (`8.05 / 10.0`)
3. **`INT-R2-1` (Watertightness, Community Bath Stalls, & Stairwell):**
   - Seal the **bright white daylight ceiling-corner triangle leaks** in BOTH `int_15_basement_laundry.png` (top center-left) and `probe_int_04_b_east_gym.png` (center-left), PLUS the **blue sky floor-corner slit** at bottom-left of `probe_int_04`.
   - Cover the **raw red exterior brick speck** at top-left of `int_11_f2_community_bath.png`, seal the vertical vanity front-right seam, and rebuild real **floor-pilastered toilet stalls** (floor clearance, chrome headrail & hinges, ajar door revealing a 3D 2-piece porcelain toilet — replacing the closed solid white walls with glued brown planks!).
   - Seal the **unsealed dark horizontal floor-slab slot** across the far stairwell wall and the **black top-left ceiling cutout gap** in `int_12` & `probe_int_02`, replace stepped jagged stair undersides with clean continuous sloped soffits, and mount oak wall handrails w/ brackets.
4. **`INT-R2-2` (Baseboards, Lobby Wainscoting, & Rug Diversity):**
   - Remove the floating brown wood strip 1.6 m up the Basement exterior walls (`int_14`, `int_15`, `probe_int_04`) and install **continuous grounded oak baseboards** along ALL Basement, F1, F2, F3, and F4 walls (currently missing in `int_02`, `int_04`, `int_05`, `int_08..10`, `int_13..15`, `probe_int_03/04`), and seal the tiny black floor corner notch right of the brick tunnel portal in `int_14`.
   - Replace the two lonely brown squares flanking the North Lobby door (`int_03`) with continuous paneled dark-oak Tudor wainscoting wrapping the Lobby walls, and seal the bright slit around the North door vision lite.
   - Replace the ~30× repeated identical bullseye target rug (`SHLY_Rug_Tex`) with **2–3 distinct refined rug textures** (e.g., muted Persian collegiate rug for public rooms, soft neutral woven rug for dorm rooms).
5. **`INT-R2-3` (Signage, Lighting Fixtures, & Furniture Craftsmanship):**
   - Print legible engraved room numbers on corridor brass plaques (`probe_int_01`).
   - Upgrade F1 Lobby chandeliers (`int_01..03`) from coarse 8-sided solid octagonal discs to open brass Tudor ring chandeliers w/ smooth curves & candle sconces; smooth-shade 24-seg curved emerald banker lamp shades (`int_04`, `int_08`, `int_13`); soften boxy sofa arms & rigid white brick pillows (`int_01`, `int_02`, `int_06`) and give study chairs contoured backs.
   - Enrich Windsor student rooms (`int_09`, `int_10`) with full visible desk/chair/lamp/laptop/wardrobe/curtains/wall decor (especially `int_10`, which currently shows only a bed, rug & crest).
   - Recess the Basement pool table pockets flush into the rail aprons instead of protruding dark-gray octagonal pegs (`int_14`).
   - Upgrade Basement East Gym (`probe_int_04`) treadmills to sloped-console models w/ continuous side handrails and replace the solid dark-brown coffin dumbbell box with an open 2-tier steel A-frame hex-dumbbell rack.
