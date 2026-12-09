# Second-Pass Rebuild Changelog — `revision_r02`
**Building:** Rank 107 — Alpha Chi Rho Fraternity, Alpha Phi Chapter ("The White House", 27 N. Russell St., SW corner of W. First St. & N. Russell St., West Lafayette, IN 47906; Purdue GIS `FID 775`, `BLDG_ABBR = SOACR`)
**Asset ID:** `massing_alpha_chi_rho_0cb591a`
**Asset Path:** `modular/buildings/massing_alpha_chi_rho_0cb591a.blend`
**Asset SHA-256:** `3801c3dfdfbcf40419c399175a11c1c6635e60f26587e953ad364ef0a43da101`
**Builder Script:** `modular/buildings/build_massing_alpha_chi_rho_0cb591a_second_pass.py`
**Review Render & Audit Script:** `audit/massing_alpha_chi_rho_0cb591a/second_pass/render_axp_review.py`

---

## 1. Strict Reopened Technical & Geometric Audit (`renders/inspection.json`)
- **Manifest Contract Preserved:** `Scene = Building_massing_alpha_chi_rho_0cb591a`, `Collection = Asset_massing_alpha_chi_rho_0cb591a`, `Root = AssetRoot_massing_alpha_chi_rho_0cb591a` at `(0, 0, 0)` in exact **campus world space (`identity`, meters)** aligned to the 14-vertex Purdue GIS `FID 775` footprint (`OX = -490.0, OY = -260.0, THETA = -0.006990 rad [-0.4005°]`).
- **Bounds:** `min = [-504.7248, -277.2256, -2.7500]`, `max = [-473.8804, -246.0131, 12.4600]` (`30.844 × 31.212 × 15.210 m`).
- **Objects & Geometry:** `51` total objects (`9` portable procedural PBR meshes [`72,981` polygons], `41` native invisible Cycles `AREA` lights, `1` root empty).
- **Zero Technical Defects:**
  - `stray_objects`: `0` | `cameras_in_saved_file`: `0`
  - `bad_visible_lights`: `0 / 41` (`visible_camera = visible_glossy = visible_transmission = False`)
  - `unpacked_images`: `0` | `external_libraries`: `0` | `packed_images`: `6` self-contained RGBA graphics (`AXP_Addr27_Tex`, `AXP_BalconySign_Tex`, `AXP_Composite_Tex`, `AXP_CrestBanner_Tex`, `AXP_Monument_Tex`, `AXP_SuiteArt_Tex`)
  - **Exact Polygon-Level 2D-Clipped SAT @ `<= 6.5 mm`, `>= 0.005 m²` (INCLUDING ALL intra-object pairs!):**
    - **`coplanar_overlap_count`: `0`** (down from `3`)
    - **`same_mat_overlap_count`: `0`** (down from `353`)
  - **4-Quadrant Exterior Glazing Audit:** **`0 / 81` blocked panes** (`100%` unobstructed, thin-sheet non-TIR glazing)

---

## 2. All 7 `review_r01` Findings Resolved (`#363`)

1. **`SAT-1` (Zero Diff-Mat & Zero Intra-Object Same-Mat Overlaps @ `<= 6.5 mm`):**
   - Upgraded `render_axp_review.py` to match `@verifier-2`'s exact polygon SAT audit at `<= 6.5 mm` including intra-object pairs.
   - Offset all packed sign/art quads (`AXP_BalconySign_Mat`, `AXP_SuiteArt_Mat`, `AXP_CrestBanner_Mat`) `>= 10 mm` proud of backing frames; eliminated every intra-object coplanar overlap across shutters, silver entry door, portico column stiles/rails, fire-escape & stairwell guardrail corner posts, interior partition T-junctions & door jambs, sofas, bookcases, stair risers/piers, bed sheet cuffs, West wing roof step wall, and balcony deck/post junctions (`0` diff-mat / `0` same-mat!).
2. **`EXT-1` (Sealed 2F/3F West Landing -> Corner Balconies & 3F Balcony Soffits):**
   - Added solid exterior clapboard walls with interior cream plaster liners separating the 2F & 3F West Stair Landing from BOTH the NW (`V_TOW_N`) and SW (`V_TOW_S`) recessed corner balconies up to `Z_WEST_EAVE` (`ext_12_west_balconies_probe.png`, `int_15_f2_west_landing_probe.png`).
   - Sealed the overhead white balcony soffit ceilings cleanly on BOTH 3F NW & 3F SW corner balconies — eliminating 100% of exposed interior rooms and black attic voids (`ext_05`, `ext_07`, `ext_12`).
3. **`EXT-2` (North Facade Architectural/Mechanical Fidelity & SW Roof Gable Fix):**
   - Sculpted the stainless kitchen make-up air housing on a concrete pad with recessed dark intake louvers, service access panel/latch, cantilevered sloped intake duct hood, curved segmented cylindrical vertical exhaust riser with flanged wall collar, and adjacent utility meter/conduit (`ext_11_north_detail_probe.png` vs `sv_03`, `sv_04`).
   - Replaced the solid gray box beneath the North polygonal bay with a true brick-framed recessed basement opening housing a `4×3` translucent frosted glass-block grid (`AXP_Glass_Block` thin-sheet shader, zero TIR!).
   - Added the projecting 2F clapboard stair-landing bay with paired 6-over-6 windows and hipped gray-shingled roof cap directly above the 1F North gabled side porch (`ext_11`, `ext_04` vs `sv_03`, `sv_04`).
   - Shifted the narrow North windows West of the side porch (`u = 1.05..1.85`) cleanly clear of the `u = 2.22` interior partition (`ext_11`).
   - Re-colored the W. First St. retaining wall from stark white to weathered tan-brown split-face masonry block (`AXP_Retaining_Block`) topped by a limestone coping cap and concrete entry steps (`ext_03`, `ext_04`).
   - Removed the erroneous South-facing West-wing gable prism at `V_W_S` so zero white triangle sliver protrudes through the SW roof slope (`ext_09`).
4. **`EXT-3` (Paneled Portico Columns, Louvered Shutters, Crisp Front Entry `27`, Rich Brick & Lush Shrubs):**
   - Articulated all 4 square East Portico columns with recessed vertical shaft panels, proud corner stiles/rails, 2-tier molded base plinths & stepped capitals (`ext_10_portico_close_probe.png` vs `sv_02`).
   - Built true 3D louvered deep-garnet shutters with outer stiles, top/mid/bottom rails & horizontal louver slats on every shuttered bay (`ext_01`, `ext_02`, `ext_10`).
   - Upgraded the silver `27` front entry with dark-bronze anodized sidelight/door frames, vertical brushed-stainless D-pull hardware, kickplate, and bold high-contrast black `27` transom numbers (`ext_10`).
   - Deepened and warmed `AXP_Brick` to rich variegated red-orange Purdue brick (`ext_05`, `ext_11`, `ext_12`).
   - Upgraded foundation landscaping to lush 2-tone multi-cluster organic leafy shrubs (`26–32` foliage clusters over dark mulch beds) and dense clustered creamy-white hydrangea panicles (`ext_01`, `ext_02`, `ext_06`).
5. **`INT-1` (West Stairwell Safety Guardrails, Grounded Piers, Zero Raw Brick Indoors & Seamless Interior Walls):**
   - Installed continuous walnut-and-white guardrails and slab fascia along the open East edge of `st_west` on **ALL 3 FLOORS (`1F`, `2F`, `3F`)** (`int_13`, `int_15`).
   - Grounded the West & Main stairwell mid-landing structural piers cleanly on the basement floor and mid-landing oak decks (`int_15`, zero floating column/stub).
   - Added seamless cream-plaster jamb casings covering BOTH East end-faces of the West Red-Brick Stair Tower walls from Basement through 3F — **zero raw exterior brick visible anywhere indoors** (`int_12`, `int_13`, `int_15`).
   - Added native invisible Cycles ceiling drums on BOTH 1F and 2F West stair tower landings (`int_13`, `int_15`).
   - Converted `_emit_punched_wall_bands` interior plaster liners to seamless edge-to-edge interior quads — eliminating **100% of horizontal window-sill/head seam grooves**, Kitchen right-wall siding lines, and SW Study corner seams across EVERY room (`int_03..int_07`, `int_13..int_16`).
6. **`INT-2` (Zero Functional Collisions & Complete Trim):**
   - Shifted 2F South-End Master Suite North partition to `v = -12.30` and relocated the walnut wardrobe to `u = 6.4, v = -12.68` against the solid interior partition — 100% clear of every exterior window (`int_07`).
   - Shifted the Commercial Kitchen 6-burner range (`v = 5.65`), stainless exhaust hood (`4.69..6.61` — `89 cm` clear of the `7.50` doorway!), double sink (`2.10..4.46`), and subway backsplash (`2.05..6.72`) completely clear of the open West doorway (`int_04`).
   - Extended the Parlor West wall cleanly to `v = 9.54` with an open walnut-cased archway into the warmly illuminated North Side Vestibule (eliminating the floating open door leaf at the right edge of `int_02`).
   - Added continuous walnut baseboards around ALL 2F & 3F West Wing & Balcony Suite exterior walls, cleanly stopping at sliding balcony doors (`int_15`, `plan_02`, `plan_03`).
7. **`INT-3` (Material Realism, Organic Hearth Fire, Community Bath Upgrades, Circular Laundry Washers & Rich Furnishings):**
   - Deepened upholstery with matte low-specular PBR (`spec=0.06`, `rough=0.92`) to true oxblood-garnet (`(0.048, 0.004, 0.007)`) and hunter-green (`(0.008, 0.044, 0.017)`) across Parlor, 2F Study Lounge, Dining Hall, Chapter Hall & Laundry (`int_02`, `int_05`, `int_12`).
   - Rebuilt the Parlor hearth fire with a wrought-iron grate, dark charred split logs, red-orange ember bed, and organic layered amber-orange flame tongues (`int_02`).
   - Upgraded BOTH 2F & 3F Community Bathrooms (`int_06`): capped shower subway tile cleanly at stall height (`z_fl + 2.16`), added chrome rain showerheads, pipe arms, mixing valves, drains & recessed tiled soap niches with bottles inside BOTH showers, upgraded vanity mirror to true reflective `AXP_Mirror`, added wall paper-towel dispenser, stainless waste bin, chrome flush levers & TP dispensers!
   - Upgraded Basement Commercial Laundry (`int_12`): circular brushed-chrome front-load washer portholes with dark curved glass & rotary dials, layered soft beveled folded towel stacks + laundry baskets, stainless commercial utility sink & dual oak wall shelves stocked with detergent bottles!
   - Replaced sterile white rugs with procedural woven warm area rugs (`AXP_Rug_Warm`), articulated Dining Hall sideboard (4 oak panel doors, brass pulls & serving trays) and Kitchen reach-in fridges (split doors, louver grilles & kickplates), draped beveled bed duvets with folded white top-sheet cuffs, beveled Chapter Hall pews & lectern, and richly furnished the 3F Portico Lounge (`int_16`), 1F West Lounge (`int_13`), 1F SW Study (`int_14`) & Basement Rec foreground (`int_10`)!

---

## 3. Review Render Inventory (`32` PNGs)
- **Exterior (`renders/` — 12 PNGs):** `ext_01_east_front_match.png` .. `ext_09_roof_aerial_ortho.png` + 3 close-up probes (`ext_10_portico_close_probe.png`, `ext_11_north_detail_probe.png`, `ext_12_west_balconies_probe.png`) + `inspection.json`.
- **Interior (`renders_interior/` — 16 Eye-Level + 4 Floor-Plan Cutaways = 20 PNGs):** `int_01_f1_grand_foyer.png` .. `int_12_bsmt_laundry.png` + 4 interior probes (`int_13_f1_west_lounge_probe.png`, `int_14_f1_sw_study_probe.png`, `int_15_f2_west_landing_probe.png`, `int_16_f3_portico_lounge.png`) + `plan_00_basement.png` .. `plan_03_f3.png`.
