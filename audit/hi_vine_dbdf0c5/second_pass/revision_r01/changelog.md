# Rank 125: Hi Vine (`Hi ViNE`, 302 Vine St., West Lafayette, IN 47906) — `revision_r01` Changelog

## Asset & Verification Summary
- **Asset ID:** `massing_hi_vine_dbdf0c5` (OSM Way `860826644`)
- **Asset Path:** `modular/buildings/massing_hi_vine_dbdf0c5.blend`
- **Asset SHA-256:** `070b8da030ab2f8176d89d573524439e22678ab907df095149de578baeaba4da`
- **Manifest Contract Preserved:**
  - `Scene`: `Building_massing_hi_vine_dbdf0c5`
  - `Collection`: `Asset_massing_hi_vine_dbdf0c5`
  - `Root Empty`: `AssetRoot_massing_hi_vine_dbdf0c5` at `(0.0, 0.0, 0.0)`
  - `Placement`: Campus world space (`identity` transform), bounds `X ∈ [481.500, 525.165]`, `Y ∈ [-172.140, -89.680]`, `Z ∈ [0.000, 19.700]` m (`43.665 × 82.460 × 19.700` m; exact `Z_min = 0.000` & `Z_max = 19.700` m!).
- **Strict Reopened Geometry & Material Audit (`verify_r01.json`):**
  - `99` objects (`15` semantic procedural PBR meshes [`198,030` verts / `146,964` faces], `83` native invisible Cycles `AREA` lights, `1` root empty)
  - `0` stray/leaked objects, `0` cameras, `0` font objects, `0 / 83` bad visible lights
  - `70` procedural PBR materials, `12` self-contained packed RGBA textures (`0` external images, `0` external libraries)
  - **Exact 2D-Clipped Same-Facing Polygon SAT (`<= 6.0 mm`, `>= 0.003 m²`, local-origin referenced):**
    - **`sat_diff_material_overlaps: 0`**
    - **`sat_same_material_overlaps: 0`**
  - **4-Quadrant BVH Glazing Blockage Audit:** **`blocked_glazing_count: 0 / 532`** (100% thin-sheet non-TIR `Transparent + LayerWeight-Facing Glossy` glass)

## Architectural & Interior Highlights (Matched 1:1 to 17 Verified Primary Sources)
### Exterior Architecture (`ext_01`–`ext_09` vs 10 Mar-2026 Street View Views + Weida Promo + Esri z19 Overlay)
1. **Corrected True L-Shaped 5-Story Brick Massing + 2-Level NE Courtyard Parking Structure:** Replaced the legacy first-pass solid 6-story monolithic box with Hi Vine's authentic **5-story L-shaped brick building** (`1F` espresso-brown commercial brick base `0..4.10 m` + `2F–5F` variegated Purdue ironspot red & dark-brown striped brick apartments `4.10..16.50 m`, parapet `17.25 m`) wrapping a **2-level NE interior courtyard structured parking garage** (`1F` covered concrete garage entered from North Wiggins St. w/ hanging white `CLEARANCE 7'-0"` bar + `2F` open-air elevated concrete parking deck at `Z = 3.85 m`, parapet `4.65 m` w/ limestone coping & vertical concrete expansion pilasters).
2. **Iconic SW 6-Story Glass Curtain-Wall Tower (`Z = 0..19.70 m`):** Rising one full story above the 5F parapet (6F Penthouse Resident Sky Lounge), articulated with brushed-silver ACM spandrel bands, full corner curtain-wall glazing, projecting brushed-silver **`JAVA [logo] HOUSE`** canopy (`302` bold fascia numbers + alpha-cutout free-standing white channel letters), raised split-face Indiana limestone corner patio retaining wall & planted shrubs, and alpha-cutout brushed-aluminum vertical **`Hi ViNE`** channel letters mounted directly onto the SW red-brick pier (zero placard box!).
3. **NW 6-Story Brushed-Silver ACM Stairwell Tower (`Z = 0..19.20 m`):** Paneled silver ACM grid with 4 stacked North stair windows, alpha-cutout charcoal vertical **`Hi ViNE`** letters on West face, and projecting silver 1F corner entrance canopy.
4. **Verified March-2026 West Vine St. & South North St. Facades:**
   - **West Vine St. (`ext_04`):** `Village Bottle Shoppe`, `everbowl`, `AJ's Burgers Beer Beef` (w/ wrought-iron fenced sidewalk patio inside the `1.56 m` recessed warm-gray brick central bay topped by 2F–5F Juliet balconies), `HotBox Pizza`, alternating brick window piers with dark vertical spandrel stripes, 4 deeply recessed balcony stacks with warm-gray parapet friezes & black iron railings, and sidewalk dark-brick planters w/ organic multi-lobe evergreen shrubs.
   - **South North St. (`ext_02`, `ext_03`):** Staggered brick & warm-gray link bays, projecting **`WEIDA APARTMENTS`** (`302 OFFICE`) leasing entrance with owl logo sign, black sloped retail awnings, recessed balcony stacks, and the **SE 2-story tall (`Z = 0..7.15 m`) split-face limestone open drive-through garage portal** & sloped concrete ramp up to the 2F parking deck topped by 3F–5F apartments & warm stucco East wall.
5. **White TPO Roof & Clustered HVAC (`ext_08`, `ext_09`):** 100% watertight white TPO roof across all staggered L-wing bays with 7 grouped rooftop HVAC condenser clusters matching `esri_z19_aerial_hivine.jpg`.

### Complete 6-Level Walkable Native-Lit Interior (`int_01`–`int_10`, `plan_f1`, `plan_f2`, `plan_f6`)
- **Zero raw exterior brick indoors** (cavity dual-leaf exterior walls + interior drywall/white sill window reveals), smooth-shaded curved upholstery/cylinders, natural wide-plank oak flooring, continuous baseboards, and **100% native invisible Cycles `AREA` lights** (`83` lights paired with physical LED pendants, ceiling drums & garage strips; zero review lights!).
- **Level 1 Commercial Retail, Leasing & Parking (`int_01`–`int_04`, `plan_f1`):**
  - **Java House Corner Café (`int_01`):** Airtight column-notched slab/ceiling, walnut slat back wall w/ backlit `JAVA HOUSE • COLD BREW BAR` menu, quartz bar counter, articulated stainless espresso machine (group heads, portafilters, ceramic mugs), brass cold-brew tap, glass pastry case, linear pendants & round oak café tables.
  - **Weida Leasing Lobby (`int_02`):** Oak & quartz reception desk w/ brass kickplate & twin staff monitors, navy accent wall w/ `WEIDA APARTMENTS` owl sign, potted greenery planters, framed campus art, lounge sofa/armchairs on geometric rug, mail/parcel lockers & twin brushed-steel elevator portals.
  - **AJ's Burgers (`int_03`), HotBox Pizza, everbowl & Village Bottle Shoppe:** Long walnut/granite pub bar, cognac barstools, chrome draft towers, stocked back-bar shelves, twin sports TVs, bright overhead linear pendants, grounded pedestal dining tables & retail gondolas.
  - **1F Covered Parking Garage (`int_04`):** Brightly lit concrete columns, white painted stall lines & concrete wheel stops.
- **Levels 2–5 Luxury Apartments, Amenities & Enclosed Stairwells (`int_05`–`int_09`, `plan_f2`):**
  - **SW Corner "2-Walls-of-Windows" Showcase Apartment (`int_05`):** Panoramic corner glazing, airtight column-notched floor/ceiling, sealed bedroom wall, quartz kitchen island & barstools, tailored slate sofa, cognac club chair & rug.
  - **2F Resident Fitness Center & Quiet Study Lounge (`int_06`):** Sculpted 3D treadmills (angled uprights, handrails, console screens), spin bikes (triangular frame, chrome flywheel, handlebars, saddle), loaded 2-tier dumbbell rack, full wall mirror overlooking courtyard balconies, plus walnut study table, navy chairs & stocked bookcase.
  - **Double-Loaded Residential Corridors (`int_07`) & Typical Luxury Apartments (`int_08`):** Carpeted corridors with cased espresso doors, brass levers, LED drums & glowing red EXIT sign; furnished apartments with full unbroken kitchen runs (stainless fridge, range, microwave, granite countertop, **TRUE 3D hollow recessed stainless sink**, gooseneck faucet, subway tile & upper espresso cabinets), living area w/ grounded coffee table, sofa & woven rug, separate bedroom w/ queen bed, and en-suite tiled bathroom w/ **TRUE 3D hollow recessed porcelain vanity sink** & glass walk-in shower.
  - **Twin Enclosed Code-Compliant Switchback Stairwells (`int_09`):** Continuous full-height structural corner columns (zero floating stubs!), smooth monolithic sloped white waist soffits (zero sawtooth!), oak handrails, iron balusters & upper drop-off guardrails.
- **Level 6 SW Corner Glass Penthouse Sky Lounge (`int_10`, `plan_f6`):** Wraparound 4-sided panoramic glass views, twin linear pendants, tailored slate sofa, cognac armchairs, marble/brass coffee table, woven rug, walnut study table, coffee credenza, framed campus art & articulated cased glazed rooftop access door.
