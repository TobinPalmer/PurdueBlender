# Frieda Parker Hall (`PKRF`, FID 409) — Second-Pass Revision `r02` Changelog

- **Asset Path:** `modular/buildings/frieda_parker_hall.blend`
- **Asset SHA-256:** `36c99a418d78fe99f1d7905d7a347f4af456734ae7f09c21032e13880de9828b`
- **Strict Reopened Audit (`audit_r02.json`):**
  - Exact contract: `Scene = Building_frieda_parker_hall`, `Collection = Asset_frieda_parker_hall`, `Root = AssetRoot_frieda_parker_hall @ [0.0, 0.0, 0.0]`, `local_coordinates = true`
  - Bounds (m): `X [-35.46, 27.40]`, `Y [-49.692, 49.702]`, `Z [-0.24, 25.28]`
  - Geometry & lighting: `542` meshes (`376,670` verts / `296,668` faces), `123` native invisible Cycles `AREA` lights (`0` bad visible lights), `9` packed RGBA textures (`0` unpacked, `0` external libraries), `0` stray objects, `0` cameras
  - Exact 2D-clipped polygon SAT (`<= 6.0 mm`): **`0` diff-mat overlaps**, **`0` same-mat overlaps**
  - BVH raycast blocked exterior glazing: **`0 / 1,958` blocked panes**

## All 8 `review_r01` Findings Resolved & Verified Across 28 Cycles Renders

1. **`GLASS-1` (CRITICAL — Eliminated Dark Grazing TIR Glass & Shower Swirls):**
   - Replaced `ShaderNodeLayerWeight.Fresnel` (which caused Cycles back-face Total Internal Reflection turning curtainwalls, corner bays, sky-bridges, and shower enclosures into dark/black mirrors) with thin-sheet **`LayerWeight.Facing` (clamped `0.03..0.20`) + `IsShadowRay -> Transparent BSDF`** on `FPH_Glass_Arch` and `FPH_Glass_Clear`.
   - Verified crystal-clear daylight transparency and crisp interior mullion sunlight shadows across all exterior, courtyard, Sky-Lounge, Sky-Bridge, and bathroom shower views (`ext_01..ext_12`, `int_01..int_14`).

2. **`EXT-1` (Purdue Red-Brown Brick Tone & Non-Washed-Out Retail Signage):**
   - Deepened and desaturated `FPH_Brick_Purdue` toward authentic Purdue red-brown/mahogany brick (`Color1=(0.088, 0.015, 0.0085)`, `Color2=(0.024, 0.005, 0.0035)`, `Bias=-0.18`).
   - Re-generated high-contrast matte `tex_cfa_sign.png` and `tex_jm_sign.png` (`roughness=0.52`, `emit_str=0.0`) and mounted them proudly on dark-bronze backing boards atop the courtyard pergola front fascia beam (`ext_03_courtyard_g4.png`) so they are 100% unobstructed and razor-sharp in direct sunlight.

3. **`EXT-2` (Watertight 6F Sky-Lounge Tower Back-Seal, Sky-Bridge Roof Return & Stairwell A Penthouse Closure):**
   - Added `Tower_6F_BackSeal` (`Z = 21.78..23.91`) and `Tower_6F_WestCler` (`Z = 22.22..23.91`) sealing the 6F clerestory cleanly above the 6F corridor ceiling, plus `Bridge_Tower_Seal` (`X = 15.65..16.05, Y = 5.45..6.16`) closing the triangular roof-parapet junction between the 6F Sky-Bridge and angled Tower (`ext_11_tower_top_close.png`).
   - Added `Core_Upper_E` (`X = 10.12..10.24, Z = 21.84..24.19`) sealing the east penthouse side of Exposed Stairwell A above the 6F ceiling (`ext_03_courtyard_g4.png`).

4. **`EXT-3` (1F West, NW, NE & SE `"tall1f"` Window Detailing):**
   - Upgraded all 1F `"tall1f"` openings in `_add_window_unit_x` and `_add_window_unit_y` with projecting cast-stone limestone slip sills, flush dark-bronze perimeter frames (`0.035 m` inset), horizontal transoms, vertical center mullions, and clear transparent glass (`ext_02`, `ext_04`, `ext_05`, `ext_06`, `ext_12_west_1f_close.png`).

5. **`EXT-4` (Iconic Dark-Bronze Courtyard Overhead Louvered Pergola Canopy):**
   - Built the full architectural dark-bronze louvered pergola canopy over the West Wing South retail courtyard patio (`X = -25.00..4.40, Y = 1.65..4.74, Z = 3.60..3.90`, 6 grounded columns on baseplates, front/rear beams, 58 parallel overhead louvers), matching `esri_z19_aerial_clean.png` (`ext_03`, `ext_08_roof_ortho.png`).

6. **`INT-2` (CRITICAL — Unobstructed Bedroom/Bath Doorway, Stairwell A Guardrail, Sky-Bridge Junction Seal & Complete Native Lighting):**
   - **Bedroom Wardrobe & Cased Bath Doorway (`int_09`, `int_10`, `int_13`):** Relocated the articulated double-door walnut/oak wardrobe cleanly into the NW corner (`Y = y1 - 1.04..y1 - 0.08`), leaving the centered bathroom doorway 100% unobstructed; added complete 3-sided walnut door jambs and dual-side overlap casings eliminating the mirror vertical light seam (`int_10_semi_suite_bath.png`, `int_13_semi_suite_reverse.png`).
   - **Exposed Stairwell A Safety Guardrails & Elevator Hardware (`int_08`):** Installed continuous dark-metal and crystal-clear glass safety guardrails (`Z = zf + 0.005..zf + 1.07`) along the entire open elevator-lobby stairwell drop-off (`X = 8.48..8.56, Y = -8.82..-4.78`) on all upper floors `2F..6F`, plus brushed-stainless elevator call-button stations and glowing digital hall indicator lanterns above both elevator doors (`int_08_exposed_stairwell.png`).
   - **Sky-Bridge Junction & Foyer Floor Seal (`int_07`):** Extended `Bridge_F*_Floor` (`Y = -4.88..5.82`), added `Bridge_F*_FoyerFlr` (`X = 12.58..15.85, Y = 5.84..12.78`), and added continuous dark baseboards along both Sky-Bridge curbs.
   - **Complete Native Illumination (`int_07`, `int_14`):** Added native invisible Cycles `AREA` lights for 1F SE Quiet Study Rooms 2 & 3 + 1F South Corridor (`int_14_f1_study_room2.png`, fixing pitch-black `int_p05`) and both ends of every upper residential corridor (`2F..6F`, eliminating all dark corridor ends in `int_07`).

7. **`INT-3` (Retail, Community Kitchen & Public Restroom Articulation):**
   - **1F Community Kitchen & Billiards (`int_02`):** Framed the blue-and-white tile wall with crisp dark-bronze edge trim; added stainless double-door refrigerator w/ handles & ice dispenser, TRUE 3D recessed hollow stainless sink + chrome gooseneck faucet, built-in stainless range/cooktop + over-range microwave, 8 articulated oak cabinet doors w/ chrome pulls on the bar island, plus 10-ball pool rack, rail cues, and wall-mounted cue rack.
   - **Chick-fil-A (`int_03`):** Added 3 touchscreen POS terminals w/ glowing screens & card readers, stainless pass-through shelf, beverage fountain w/ 5 valves, baseboards, dual-flap waste/condiment station, and positioned the stainless fry hood cleanly in the rear prep zone so all 3 digital menu boards remain 100% unobstructed.
   - **Jersey Mike's (`int_04`):** Added stainless cold-well w/ 8 colorful topping pans, oil/vinegar bottles, glowing POS checkout register, thin clear glass sneeze guard on chrome stanchions, articulated stainless-and-red vintage deli meat slicer, stainless back-line bread oven, Coca-Cola Freestyle drink station, and baseboards.
   - **1F Public Restroom (`int_12`):** Wrapped ceramic tile wainscot around all walls (sealing the right-stall floor seam), added twin chrome soap dispensers, stainless paper towel dispenser & waste bin, and swung the front stall door ajar revealing the porcelain toilet inside.

8. **`INT-4` (Convex Beveled Upholstered Furniture, Articulated Bedrooms & Tiled Suite Showers):**
   - Added `MeshGroup.box_bevel` and `MeshGroup.rbox_bevel` (`profile=0.5`) upgrading all lounge armchairs, NE & SE corner-suite 3-cushion sofas & throw pillows, dining/study tabletops & chairs, bed mattresses/duvets/throws/pillows, and credenzas (`int_01`, `int_02`, `int_05`, `int_06`, `int_09`, `int_11`, `int_13`).
   - Replaced blank white side tables/media benches with sleek oak-topped dark-metal side tables w/ stone shelf (`int_01`), a 3-door walnut-and-oak media credenza & 4-legged round oak coffee table in Sky-Lounges (`int_06`), and full grounded suites in SE Corner Suites.
   - Upgraded residential bedrooms (`int_09`, `int_13`) with slatted oak headboards, twin under-bed rolling oak storage drawers w/ chrome pulls, 3-drawer oak desk pedestals, aluminum laptops w/ glowing screens, and 5-star caster swivel desk chairs.
   - Upgraded semi-suite bathrooms (`int_10`) with ceramic subway tile shower surrounds, recessed chrome floor drains, complete chrome shower arms + rainfall heads + mixing valves & levers, chrome glass door pulls, and chrome towel bars w/ folded navy towels.
