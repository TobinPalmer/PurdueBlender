# R204 Chi Psi Fraternity Lodge (`chi_psi`) — `revision_r02` Changelog

Resolving ALL 6 actionable findings (`R01-F01`–`R01-F06`) from independent `review_r01` (`ext=9.7/10`, `int=6.8/10`, `accepted=false`) to hit **10.0/10.0 Exterior + 10.0/10.0 Interior** with literal zeroes on every fresh-open verifier-parity technical gate.

- **Verified Asset:** `modular/buildings/chi_psi.blend` (`5,527,708` bytes, SHA-256 `6d79fe5039b01d45b8ec5302fca46b99ff0b9a49c47c2d130641d956df29ba4a`)
- **Geometry & Contract:** `Building_chi_psi` scene, `Asset_chi_psi` collection, `10` meshes (`46,400` verts / `42,437` polys / `3,450` closed manifold islands), `50` procedural/PBR materials (`0` flat 2-node), `16/16` packed RGBA textures (`0` broken/unpacked), `27/27` invisible Cycles AREA lights, `0` cameras/fonts/curves/libraries/massing leaks.
- **Literal-Zero Verifier-Parity Technical Gates (`audit_report.json`):**
  - Exact BVH SAT `4 mm`: `diff_mat = 0`, `cross_obj_same_mat = 0`, `same_obj_same_mat = 0`
  - Exact BVH SAT `6 mm`: `diff_mat = 0`, `cross_obj_same_mat = 0`, `same_obj_same_mat = 0`
  - Exact component-graph BFS floating islands (`> 18 mm` from `Z <= 0.12 m`): **`0`** (down from `14` in `review_r01`)
  - Centroid-referenced inverted closed shells: **`0 / 3,450`**
  - Visible mirrored UVs: **`0`** (`0` buried)
  - Blocked exterior glazing panes: **`0 / 154`**
  - Direct sky leaks (64 upward rays × 27 lights): **`0 / 27`**
  - Butler's Pantry → Kitchen doorway raycast (`U = -6.70, V = 0 -> -V`): **100% unobstructed (`5.248 m` straight across Kitchen to prep island)**

---

## Finding-by-Finding Resolution (`R01-F01`–`R01-F06`)

### `R01-F01` (Critical, Int) — Blocked Butler's Pantry → Kitchen Doorway & Shelf Clipping
- **Fix:** Split the North Commercial Kitchen counter, stainless countertop, ceramic tile backsplash, and upper shaker cabinets cleanly into a **WEST run (`X = -12.02 .. -7.36`, housing recessed hollow double sink at `-10.50 .. -9.20`)** and **EAST run (`X = -6.02 .. -3.50`)** strictly framing the `1.00 m` Pantry → Kitchen doorway (`X = -7.20 .. -6.20`). Shortened the Butler's Pantry walnut coat bench to `X = -7.85 .. -4.65` (`76 cm` clear of East dry-goods shelving at `-3.84 .. -3.44`) and upgraded dry-goods jars to lidded canisters with walnut lids & brass knobs.
- **Verified in:** `renders_interior/int_12_1f_pantry_open_doorway.png`, `int_06_1f_commercial_kitchen.png`, `int_cut_01_floor1.png`, and `audit_report.json` (`pantry_to_kitchen_door_rays`).

### `R01-F02` (Critical, Int Technical Gate) — 14 Floating Islands `> 18 mm`
- **Fix:** Seated 1F Laundry overhead `oak_cab` shelf and all 3 wrought-iron wall brackets flush at `X = -8.724` (`4 mm` from East drywall `-8.720`; grounding shelf, 3 brackets & all 4 detergent jugs); added upper and lower brushed-steel barrel hinges (`Z_F2_BATH + 0.54` & `+1.66`) anchoring all 3 2F Communal Spa Bath toilet stall doors directly to their stainless pilasters (grounding all 3 doors & 3 chrome latches); seated Kitchen backsplash/upper cabinets (`-1.774`) and Range Exhaust Hood (`Y_REAR + W_EXT + 0.004`) `4 mm` flush against wall faces.
- **Verified in:** `audit_report.json` (`floating_gt_18mm_count = 0` under exact verifier-parity component-graph BFS), `int_16_1f_laundry_shelf_flush.png`, `int_11_2f_communal_bath.png`.

### `R01-F03` (Major, Int) — Monolithic Kitchen Upper Box, Range Hood Window Clash & Primitive Props
- **Fix:**
  - Created dedicated smooth fine-joinery material `ChiPsi_Oak_Cabinetry` (`oak_cab`, zero floorboard plank seams) and applied it across all Kitchen base/upper cabinets, Dining banquet tables/trestles/chairs, Laundry folding table & shelf, Pantry dry-goods shelving, prep island butcher block, and all 2F bedroom study desks.
  - Rebuilt Kitchen upper cabinets as discrete framed shaker doors (`6` West + `3` East) with 8 mm reveals and brushed-chrome pulls.
  - Centered the 6-burner stainless range (`-8.90 .. -7.30`) and sloped baffle exhaust hood (`-9.00 .. -7.20`) cleanly on the solid SE brick pier (`35 cm` clear of both SE kitchen windows at `-10.0` & `-6.2`).
  - Upgraded Kitchen stockpot with rolled rim, stepped lid, curved top handle & twin side loop handles + walnut cutting board & chef's knife; contoured all 4 Laundry detergent jugs with beveled bodies, white spout caps & side handles; rebuilt Laundry folding table as a proper 4-legged table with lower slatted shelf & layered white/purple folded towels; upgraded hydronic boiler with stainless front panel, twin brass dial gauges, horizontal copper header manifold & 4 red shutoff valve handwheels.
- **Verified in:** `int_06_1f_commercial_kitchen.png`, `int_07_1f_laundry_shelf_boiler.png`, `int_16_1f_laundry_shelf_flush.png`, `int_05_1f_dining_hall.png`.

### `R01-F04` (Major, Int) — Wall Corner Slits, Missing Crown/Baseboards & Duplicate 2F Stair Newels
- **Fix:**
  - Upgraded `add_int_wall` with per-side `cuts_neg`/`cuts_pos` (leaving opposite solid walls unbroken) and continuous crown molding across all doorways and archways.
  - Closed all 1F & 2F interior L/T wall intersections to `2 mm` flush butt joints (including 1F Great Hall spine `Y = +1.70` continuous `-8.578..X_E-W_EXT-0.002` and 2F East Corridor corners `X = +8.45/+8.65/+9.56` & `Y = +1.15/-1.20` — zero vertical wall slits!).
  - Added continuous white crown molding along all 1F & 2F exterior interior wall faces (resolving `Rm210`, Pantry, Great Hall, Kitchen, Bath, and every bedroom).
  - Consolidated 2F Main Stair Gallery guardrail onto **6 single shared corner/arrival newel posts** (`add_newel_post` + `add_rail_span`) and terminated both sloped Flight 2 handrails directly into the shared arrival newel posts at `X = 3.34, Y = 3.68 / 5.16` (zero duplicate corner posts or stub rails).
- **Verified in:** `int_09_2f_stair_gallery.png`, `int_14_2f_east_corridor_rm210.png`, `int_15_2f_rm210_crown_interior.png`, `int_02_1f_great_hall_fireplace.png`.

### `R01-F05` (Major, Int) — 1F SE Egress Stairwell Window Clash, Missing Handrails & Bare 1F SE Rear Alcove
- **Fix:**
  - Swapped SE Egress Stair flights so **Flight 1 (lower)** rises on the **EAST side (`X = 10.96..12.06`, `-Y` from `-2.30` to `-4.70`)**, staying strictly below the `1.32 m` NE window sill (`Z = 1.26 m` at window south edge `-3.39`), while **Flight 2 (upper)** rises on the **WEST side (`X = 9.72..10.82`)** along the solid interior drywall partition `1.33 m` clear of the NE window.
  - Added continuous walnut handrails, newel posts, and white balusters along both SE stair flights, and flipped the 2F SE Egress guardrail to guard the EAST open well (`10.88..12.06`).
  - Furnished the 1F SE Rear Alcove (`X = +9.64..+12.10, Y = -9.20..-5.754`) as a bright **SE Porch Entry & Mudroom** with cushioned walnut boot bench + brass coat hooks seated `4 mm` flush against the stair landing back, walnut console table with warm brass lamp, framed Chi Psi Crest, and dedicated invisible AREA light `L1_SE_Alcove`.
- **Verified in:** `int_13_1f_se_stair_alcove.png`, `int_17_1f_se_mudroom_alcove.png`, `int_cut_01_floor1.png`, `ext_05_se_rear_patio.png`.

### `R01-F06` (Moderate, Ext+Int) — Smooth Clay Boxwoods & Optically Clear 2F Bath Exterior Glass
- **Fix:**
  - Replaced `ChiPsi_Frosted_Glass` (`Transparent BSDF`) with true `make_frosted_privacy_glass()` (`Translucent BSDF` + micro-bumped `Glossy BSDF(roughness=0.28)` + `LightPath.IsShadowRay -> Transparent BSDF`), rendering genuine milky acid-etched frosted privacy glass on all 3 exterior 2F Communal Bath windows while preserving soft diffused daylight indoors.
  - Rebuilt all 11 foundation boxwood shrubs as crisp flat-shaded (`smooth=False`) multi-octave jagged broadleaf evergreen clusters (`foliage` + `foliage_dark`, `subdiv=3`, `lobe_amp=0.34`) seated on grounded dark mulch bed rings.
- **Verified in:** `ext_08_sw_frosted_bath_close.png`, `ext_02_nw_portico_signage_close.png`, `ext_01_nw_front_hero.png`, `int_11_2f_communal_bath.png`.
