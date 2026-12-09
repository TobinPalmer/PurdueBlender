# Hi Vine (`massing_hi_vine_dbdf0c5`) — Second-Pass `revision_r02` Changelog

- **Building:** Rank 125 — Hi Vine (`Hi ViNE`, 302 Vine St., West Lafayette, IN 47906; OSM Way `860826644`)
- **Asset:** `modular/buildings/massing_hi_vine_dbdf0c5.blend`
- **SHA-256:** `84ff6042b52524340f9bfab37d6c704c9f7f0be49db07e453119cc23b3b0949b`
- **Scene / Collection / Root:** `Building_massing_hi_vine_dbdf0c5` / `Asset_massing_hi_vine_dbdf0c5` / `AssetRoot_massing_hi_vine_dbdf0c5` at `(0.0, 0.0, 0.0)` (identity campus world space, `Z ∈ [0.000, 19.700] m`)
- **Reopened Strict Technical Audit (`verify_r02.json`):**
  - `245` objects: `15` procedural PBR meshes (`239,424` verts / `166,706` faces), `229` invisible native Cycles `AREA` lights (`0 / 229` bad visible lights), `1` root empty
  - `82` materials, `14 / 14` packed RGBA images (`0` external images, `0` external libraries, `0` stray/cameras/fonts), thin-sheet non-TIR glazing (`HV_Glass_Clear`, `HV_Glass_Shower`)
  - **`sat_diff_material_overlaps: 0`** | **`sat_same_material_overlaps: 0`** (strict `<= 6.0 mm` same-facing 2D-clipped polygon SAT across all inter- & intra-object pairs)
  - **`blocked_glazing_count: 0 / 536`**
- **Render Verification Suite (`revision_r02/renders/`, 32 Cycles PNGs, calibrated to `SINGLE_SCATTERING` `bg=0.16` neutral daylight):**
  - 9 exteriors (`ext_01..ext_09`), 3 floor plans (`plan_f1`, `plan_f2`, `plan_f6`), 10 eye-level interiors (`int_01..int_10`), and ALL 10 exact `@verifier-3` `review_r01` probe cameras (`ext_p01..ext_p03`, `int_p01..int_p07`).

---

## Resolution of All 7 `review_r01` Findings (`#463`)

### `EXT-1` — Undistorted 1:1 Retail Signage & Non-Blown-Out `JAVA HOUSE` Emblem (`ext_p01`, `ext_p02`, `ext_01`, `ext_04`)
- Regenerated `HV_Sign_Bottle_Tex` (`1600×200`, `8:1` exact aspect) as crisp alpha-cutout crimson channel letters mounted directly on the dark brick (`backing=False`), `HV_Sign_Everbowl_Tex` (`1280×256`, `5:1`) as crisp white alpha-cutout circular `e` + `everbowl` wordmark directly on dark brick (`backing=False`), and `HV_Sign_AJs_Tex` (`1800×200`, `9:1`).
- Rebuilt `HV_Sign_JavaHouse_Tex` as full-color chroma-key RGBA artwork with the dark-ringed circular coffee-cup emblem and calibrated low emission (`0.03`) so it never blows out to a white circle under `bg=0.16` daylight.
- Added 2 new packed interior menu boards (`HV_Menu_Everbowl_Tex`, `HV_Menu_HotBox_Tex` -> `14` total packed RGBA images) with verified left-to-right orientation.

### `EXT-2` — Sealed SE Parapet Corner, 3D Sloped Parking Ramp & SW Limestone Belt Course (`ext_p01`, `ext_p03`, `ext_02`, `ext_03`)
- Extended SE tunnel East/West walls and 3F–5F East stucco return wall cleanly to `Y_S_IN`, eliminating the vertical triangular parapet corner slit (`ext_p03`).
- Replaced the 1-sided ramp quad with a solid 3D sloped concrete slab (`sloped_slab_y`) rising from North St. (`Z=0.04`) onto the 2F open-air parking deck (`Z=3.85`) + dual pairs of yellow safety bollards and painted yellow directional lane arrow marking the open 2F ramp entry throat (`ext_02`, `ext_03`, `ext_p03`, `plan_f2`).
- Extended the continuous `3.968..4.142` limestone belt course across the SW return wall (`Y_SW_CUT_N`), eliminating the dark overhang gap above HotBox Pizza (`ext_p01`).
- Rebuilt the Village Bottle Shoppe stepped North-West return corner (`X_N_STEP`) overlapping `Y_N_GAR` wall depth with warm drywall interior lining + added the missing North stepped alcove floor/ceiling slab (`F1`–`F5`), eliminating the corner daylight crack and dark strip (`int_p01`).

### `EXT-3` — Deepened Purdue Red-Brown Brick, Natural Organic Planter Hedges & Furnished SW Patio (`ext_p01`, `ext_p02`, `ext_01..07`)
- Deepened `HV_Brick_Red` to rich Purdue ironspot red-brown `(0.115, 0.025, 0.015) / (0.062, 0.015, 0.010)` with crisp mortar and `HV_Brick_Dark` to `(0.026, 0.017, 0.013) / (0.045, 0.029, 0.021)` calibrated to `bg=0.16` daylight.
- Upgraded `add_organic_shrub` to a varied, asymmetric 9-lobe irregular evergreen cluster and populated each Vine St. brick planter with 5 varied dark/mid-forest-green shrubs over dark mulch (`ext_p02`).
- Furnished the SW corner Java House raised limestone patio with L-shaped evergreen shrub + multi-stemmed spiky purple botanical lavender planter beds and 2 outdoor oak/charcoal bistro tables with 4 patio chairs (`ext_p01`, `plan_f1`).

### `INT-1` — Solid 1F Retail Demising Walls, Physical Ceiling Pendants & Full Commercial Merchandising (`int_p01..03`, `int_03`, `plan_f1`)
- Added full-height drywall demising partition at `X=496.45..496.65` (`Y=-160.10..-148.10`) cleanly separating HotBox Pizza from Weida Leasing Lobby elevators (`int_p03`, `plan_f1`).
- Installed physical suspended linear LED pendants/bars + bright native `AREA` lights across EVERY 1F retail suite (`Java House`, `HotBox Pizza`, `AJ's Burgers`, `everbowl`, `Village Bottle Shoppe`).
- Fully merchandised all 4 Vine St. retail suites:
  - **Village Bottle Shoppe (`int_p01`):** 3 open-shelf 4-tier wood/charcoal gondolas stocked with colorful wine/beer bottles, backlit 6-door glass walk-in beer/wine cooler bank, checkout counter + POS.
  - **everbowl (`int_p02`):** 10 colorful superfood cold-well topping pans behind glass sneeze guard, POS, right-way-round backlit `everbowl • CRAFT SUPERFOOD` menu board, smoothie blenders & oak dining tables.
  - **HotBox Pizza (`int_p03`):** double-deck stainless pizza ovens w/ glowing interiors & exhaust canopy hood cleanly separated from the right-way-round backlit `HOTBOX PIZZA • FRESH PIES & STIX` menu board, red order counter, POS, slice warmer, stacked pizza boxes & oak tables.
  - **AJ's Burgers (`int_03`):** twin T-shaped 5-faucet chrome draft-beer towers w/ wood/brass tap handles, 56 stocked liquor bottles on illuminated oak back-bar shelves, 2 sleek dark OLED sports TVs & framed campus art.

### `INT-2` — Sealed SW Corner Threshold, Smooth Monolithic Stair Soffits, 6F Elevator/Stair Access Vestibule & Tailored Cushions (`int_01`, `int_05`, `int_09`, `int_10`, `plan_f6`)
- Added seamless threshold bridge slabs/ceilings around the SW corner column (`X_SW_W..X_SW_W+0.25`, `1F`–`5F`) and extended 2F–5F SW Apartment East wall cleanly to `-160.22` (`int_01`, `int_05`).
- Rebuilt NW & SE switchback stairwells with solid 3D sloped (`sloped_slab_y`) monolithic white-plaster waist soffits under BOTH flights (zero sawtooth!), anchored iron balusters cleanly ON the stair treads, and moved stairwell downlights onto the South arrival landing ceiling clear of balusters (`int_09`).
- Added a **6F Brushed-Silver ACM Elevator & Stair Access Vestibule** (`X ∈ [491.40, 494.32], Y ∈ [-160.18, -155.80], Z = 16.50..19.70 m`) housing the 6F stainless elevator doors + brass call button and an enclosed 5F->6F access stair flight opening directly into the 6F Glass Penthouse Sky Lounge (`plan_f6`, `int_10`, `ext_08`, `ext_09`).
- Replaced flat disc sofa cushions with crisp tailored 2-tier beveled rectangular cushions (`int_05`, `int_10`).

### `INT-3` — Native Illumination & Physical Ceiling Fixtures Across ALL F2–F5 Apartments, Bedrooms & En-Suite Bathrooms (`int_p04`, `int_p05`, `int_p07`, `int_08`)
- Expanded native invisible Cycles `AREA` lights to **`229` total lights** (`0` bad visible) backed by physical ceiling LED drums across **EVERY F2–F5 apartment living/kitchen (`155 W`), bedroom (`120 W`), AND en-suite tiled bathroom (`95 W`)** so zero rooms or bathrooms are dark anywhere (`int_p04`, `int_p07`).

### `INT-4` — Complete Apartment Furnishing, Shaker Kitchens, Door Casings, Baseboards, Parlor Palms, Parcel Lockers, Round Spin Flywheels & Natural Wood Grain (`int_p04..07`, `int_02`, `int_06`, `int_08`)
- Furnished **100% of apartment bedrooms** with layered queen beds (upholstered headboard, pillows, sheet cuff, duvet, gold throw), 2-drawer walnut nightstands + glowing bedside lamps, study desks + laptops + chairs, 3-drawer dressers w/ brass pulls, framed art & continuous white baseboards sealing all exterior wall-to-floor seams (`int_p05`).
- Upgraded **100% of apartment kitchens** with split-door stainless fridges w/ dual chrome handles, 4-burner ranges w/ 5 knobs + dark oven glass window, microwaves w/ keypads, Shaker walnut upper/lower cabinets w/ chrome pulls & 3D recessed stainless sinks (`int_08`, `int_p07`), and full-coverage tiled en-suite bathrooms w/ full-height subway tile & chrome towel bars (`int_p04`).
- Added 3-sided crisp white interior doorway casings (`add_cased_opening`) across Java House, 2F Study/Fitness portal, and all apartment bedroom & bathroom doorways (`int_01`, `int_06`, `int_08`, `int_p06`, `int_p07`).
- Upgraded Weida Leasing Lobby with multi-frond potted parlor palms and articulated 4×5 compartment parcel lockers w/ illuminated blue touchscreen kiosk (`int_02`), replaced spin-bike flywheels with true 20-segment round cylindrical chrome flywheels + cranks & pedals (`int_06`), and replaced `ShaderNodeTexWave` in `make_wood_mat` with stretched 3D `ShaderNodeTexNoise` eliminating zebra-striped wood grain everywhere.
