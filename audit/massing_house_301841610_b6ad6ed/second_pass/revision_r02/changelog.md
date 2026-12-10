# R216 — Purdue University Evans Scholars House (`massing_house_301841610_b6ad6ed`) — `revision_r02` Changelog

## Overview
Complete surgical resolution of **ALL 6 `review_r01` findings (`R01-F01`–`R01-F06`)** on **Purdue University Evans Scholars House** (**1001 Hilltop Drive, West Lafayette, IN 47906**, Purdue GIS `FID 631` `SOES`, OSM Way `301841610`) with **ZERO technical regressions** — every single verifier-parity gate passes at literal zeroes.

## Resolution of All `review_r01` Findings (`R01-F01`–`R01-F06`)
1. **`R01-F01` (Ext+Int Materials & Portable Packed Image Paths):**
   - Switched all 6 `ShaderNodeTexBrick` materials (`ES_RedBrick`, `ES_Firebrick`, `ES_SubwayTile`, `ES_ShingleRoof`, `ES_BathTile`, `ES_KitchenTile`) from `Object` to building-aligned `UV` coordinates (`0` `bad_object_coord_brick_mats`) AND added eave-aligned horizontal UV projection on all 14 sloped roof facets!
   - Deepened `ES_RedBrick` to rich warm Georgian red-russet horizontal running-bond brick (`(0.16, 0.036, 0.022)`–`(0.27, 0.068, 0.038)` w/ warm grey mortar).
   - Darkened `ES_ShingleRoof` to medium-dark charcoal-slate architectural shingles w/ horizontal course relief + crisp charcoal architectural ridge caps along all main roof ridges.
   - Deepened `ES_EvansGreen` & `ES_AwningGreen` to authentic dark Evans forest green (`(0.004, 0.032, 0.013)`–`(0.009, 0.052, 0.020)` linear RGB) and `ES_ShrubLeaf` to deep rich evergreen.
   - Replaced wavy diagonal `ShaderNodeTexWave` ripples on `ES_OakFloor` & wood grain with straight UV-aligned oak hardwood planks (`wood_plank=True`) and straight natural stretched UV wood grain (`ES_WarmOak`, `ES_Walnut`, `ES_Mahogany`).
   - Cleared `/tmp/` filepaths (`img.filepath = ""`, `img.filepath_raw = ""`) on all `6/6` packed RGBA image datablocks (`0` non-portable image paths).
2. **`R01-F02` (Exterior Details — Pediment Medallion, Monument Sign, HVAC & Hedges):**
   - Mounted East pediment Evans Scholars crest on a **true circular turned gold-rimmed medallion** (`add_medallion_u`, 28-segment gold rim + right-reading circular UV crest disc) with `"EVANS SCHOLARS"` and `"PURDUE 1967"` cleanly inset inside the green ring.
   - Darkened & bolded the engraved lettering on `Tex_ES_MonumentSign` (`"EVANS SCHOLARS / 1001 HILLTOP DRIVE"`) for razor-sharp contrast & legibility.
   - Upgraded all 4 NE HVAC condensers with recessed dark coil cores, 4 corner housing posts, 7 horizontal side intake louver slats on all 3 exposed sides, circular top fan shroud, motor hub, 8 radial wire grille spokes & dual copper/insulated refrigerant conduits.
   - Upgraded foundation shrubs from small 3-ball clusters to lush 15-cluster layered evergreen boxwood hedges along the South, East & West foundation beds.
3. **`R01-F03` (Interior Doorway Clearances & 1F Director En-Suite Bath):**
   - Relocated the 1F Director's En-Suite Bath door from the South wall onto the **West bath wall (`u = -19.34, v = -5.60`)** and shifted the Director's Suite hallway entry door to `u = -19.95` (opening cleanly into the Director's sitting hall), moving the dresser & wardrobe onto the solid North partition (`v = -3.54`) — leaving the South partition (`v = -7.74`) 100% solid behind the Director's queen bed headboard w/ centered `ES_ArtGolf`!
   - Outfitted the 1F Director's En-Suite Bath w/ a full tiled walk-in shower (marble curb, drain, subway-tile walls, chrome rod, pleated linen curtain, showerhead & mixing valve), shaker vanity doors/brass pulls/recessed toe-kick, porcelain toilet, chrome towel bar w/ folded green towel, mirror sconces & white baseboards.
   - Updated both 2F Communal Spa Baths so Stall #1 & Stall #2 doors are closed and **Northmost Stall #3** swings ajar — 100% clear of the South entry doorways!
4. **`R01-F04` (1F Powder Room Vanity, 2F East Spa Bath Frosted Window & Kitchen Coffee Station):**
   - Added recessed toe-kick, 3 paneled shaker cabinet doors (`ES_Wainscot`), brass pulls & chrome towel ring to the 1F Guest Powder Room vanity.
   - Assigned visibly milky translucent frosted privacy glazing (`ES_FrostedGlass`, `vc > 4.5`) to BOTH 2F East Spa Bath exterior windows (`v = 5.40` & `v = 9.80`) AND repositioned `int_14_2f_east_spa_bath_showers.png` camera cleanly inside the bath clear of all stalls.
   - Upgraded the 1F Commercial Kitchen coffee station into a detailed stainless base cabinet counter w/ 3 shaker doors & chrome pulls, marble top, stainless dual-carafe commercial brewer w/ glass carafes, ceramic mugs & flush bracketed stainless upper wall shelf w/ canisters.
5. **`R01-F05` (Interior Props — Urns, Billiards/TV Console, Golf Bags & Laundry Brackets):**
   - Replaced low-poly faceted spheres in the East Foyer & Dining floral urns with `add_floral_urn()` (turned brass pedestal vase, multi-stem arched walnut sprigs, layered leaf blades & cream/gold blossom buds).
   - Recessed all 6 billiards pockets flush inside the inner playing corners below the mahogany rail tops, and upgraded the TV Lounge walnut media console w/ recessed plinth, 4 framed mahogany doors, brass pulls & soundbar.
   - Upgraded all 5 caddie locker golf bags w/ base cuffs, front zippered ball pockets, angled leather carry straps, white top collars & 5 staggered steel shafts with sculpted driver/iron club heads, and switched the 3 laundry shelf brackets to crisp `ES_WhiteTrim`.
6. **`R01-F06` (Unbroken Trim & Furnished 2F Stairwell Landings):**
   - Separated baseboard-only exclusions (`MILLWORK_BASE_EXCLUDE_UV`) from full exclusions so crown molding now runs **100% continuously unbroken across the NE Fireside Great Room North wall above the fireplace crest**.
   - Fixed `add_missing_millwork` perpendicular-wall cuts to trigger ONLY on **inside corners** (`protrudes`), eliminating outside-corner baseboard/crown cutbacks across the Director's Suite and entire building.
   - Furnished BOTH previously bare **2F East & West Stairwell Overlook Landings** with woven area rugs, walnut study tables w/ 4 Evans-green chairs, loveseat / leather reading armchair, stocked walnut bookcase, marble-topped console w/ floral urn, potted plants & framed chapter art + brass sconces.

## Strict Verifier-Parity Fresh-Open Technical Audit (`metadata.json`)
- **Verified Asset:** `modular/buildings/massing_house_301841610_b6ad6ed.blend` (SHA-256 `b9f6f88681d1f1d09b951bc67fa5bf9c4a86c39a297345b0c99a344ecb69a49d`)
- **Contract:** `Building_massing_house_301841610_b6ad6ed` · `Asset_massing_house_301841610_b6ad6ed` · `AssetRoot_massing_house_301841610_b6ad6ed` · `53` objects (`7` meshes = `124,918` verts / `103,034` polys, `45/45` invisible Cycles AREA lights, `6/6` packed RGBA textures w/ `0` `/tmp/` paths, `0` stray/unparented/cameras/fonts/external libs)
- **Materials:** `62` total · **`0` flat 2-node shaders** · **`0` Object-coord `ShaderNodeTexBrick` shaders** · `61` bumped PBR materials
- **BVH/Plane-Bucketed SAT (`>= 0.1 cm²`):**
  - `4 mm`: **`diff = 0`, `cross = 0`, `same = 0`**
  - `6 mm`: **`diff = 0`, `cross = 0`, `same = 0`**
- **Closed-Shell Winding:** **`0 / 8,824` inverted**
- **Symmetric Surface-to-Surface Floating Audit:** **`0 / 5,067` @ `18 mm`** and **`0 / 5,067` @ `25 mm`**
- **Exterior Glazing Blockage:** **`0 / 312` blocked**
- **Right-Reading UV Mirror Audit:** **`0 / 24` mirrored**
- **Interior Containment:** **`0 / 83,946` outside / above roof / below slab**
