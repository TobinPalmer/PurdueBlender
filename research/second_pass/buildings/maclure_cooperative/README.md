# Second-Pass Research: Maclure Cooperative (`maclure_cooperative`)

- **Rank:** 137 (Tobin Second-Pass Queue)
- **Asset ID:** `maclure_cooperative`
- **Asset Path:** `modular/buildings/maclure_cooperative.blend`
- **Official Name:** Maclure Cooperative (Purdue Cooperative Council women's student cooperative house, founded 1966; ~23 undergraduate women members)
- **Address:** 128 Wiggins Street, West Lafayette, IN 47906 (NE corner of Wiggins Street & Chauncey Avenue)
- **Purdue GIS Record:** `FID = 822`, `BLDG_ABBR = SOMC`, `OWNER = COOP`, `GlobalID = {67A0F2B9-9BDA-45EB-BE77-2EEF7AEF78A1}`
- **Manifest Placement Contract:**
  - `scene`: `Building_maclure_cooperative`
  - `collection`: `Asset_maclure_cooperative`
  - `root empty`: `AssetRoot_maclure_cooperative` at `(0.0, 0.0, 0.0)`
  - `local_coordinates`: `true`
  - `placement_origin_xy_m`: `[588.724845, -56.856275]` (shoelace centroid of FID 822 polygon under project tangent transform `LAT0=40.4274, LON0=-86.9137`)
  - Local footprint bounds (`FID 822` 12-vertex ring): `X = [-5.577, +6.374]` (`11.950 m` E–W), `Y = [-9.487, +8.805]` (`18.292 m` N–S), footprint area `193.02 m²`.

---

## Critical First-Pass Errors Corrected in Second Pass
1. **90° Orientation Error (CRITICAL):** The first-pass model (`build_maclure_cooperative.py`) mistakenly placed the entire street-facing front facade, cross-gable, raised deck, front stairs, recessed entry door, and `MACLURE est. 1966` boulder on the **West** elevation (`-X`, facing Chauncey Avenue). Cross-checking OSM street geometry (`Wiggins Street` on the South, `Chauncey Avenue` on the West), `esri_z20_fid822_overlay.png`, the 12-vertex GIS `FID 822` polygon (`V06..V11`), and official tour photos (`01_1F_img-8297.jpg`, `35_EXT_img-8619.jpg`, `36_EXT_img-6426.jpg`) proves **100%** that the hero front facade, front deck, cross-gable, recessed SE entry porch, stairs, and boulder face **SOUTH (`-Y`) toward Wiggins Street**, with the brick apartment neighbor (`124/126 Wiggins St`) immediately to the East (`+X`) and Chauncey Avenue running North–South immediately to the West (`-X`).
2. **2.1 m Height Error (CRITICAL — Measured via Indiana 2018 3DEP LiDAR NDHM):** First-pass estimated `6.0 m` walls and `9.0 m` ridge. Direct pixel-level measurement from Indiana 2018 3DEP 5-ft LiDAR NDHM (`in2018_30001885_12_ndhm.tif`, saved as `ndhm_heights_2018.json`) establishes:
   - Main North–South & South East–West Roof Ridges: **`11.10 m`** (`p95 = 11.105 m`; continuous `10.94–11.13 m` ridge returns along `X ≈ -1.5..0.0 m`)
   - Central Red-Brick Chimney Top: **`12.00–12.15 m`** (LiDAR return `12.00 m` right on the front ridge junction)
   - Main Roof Eaves: **`6.95 m`** (`6.4–7.2 m` along West/South/East eaves)
   - SE Recessed Covered Front Porch Roof: **`3.30–3.60 m`** (LiDAR returns `3.22–3.59 m` at `X ≈ +4.5..+5.5 m, Y ≈ -9.1..-4.6 m`)
   - Ground elevation (USGS 3DEP EPQS): `184.79 m` NAVD88.
3. **Roof Topology & Wing Geometry:** Replaced simple N–S prism + misplaced West gable with the exact cross-gabled c. 1900 Victorian farmhouse roof verified in `esri_z20_fid822_overlay.png`:
   - Main N–S gable wing (`X = -5.56..+4.08`, `Y = -5.00..+8.80`, ridge `11.10 m`)
   - Front E–W cross-wing (`X = -5.56..+4.08`, `Y = -9.03..-0.50`, ridge `11.10 m` with West gable facing Chauncey Ave and central brick chimney rising through the ridge)
   - SE projecting South front cross-gable (`X = +0.69..+4.07`, `Y = -9.49..-4.20`, ridge `9.75 m`, 3F horizontal 2-pane sliding attic window)
   - East projecting mid-wing cross-gable over `V02..V05` (`X = +4.08..+6.37`, `Y = -3.26..+3.45`)
   - NE rear kitchen shed/stepped roof over `V01..V02` (`X = +4.08..+5.46`, `Y = +3.45..+8.80`)
   - SE 1-story hipped/shed covered front entry porch roof (`X = +4.07..+6.37`, `Y = -9.49..-3.26`, `Z = 3.35..4.15 m`)
   - 1-story West dining-room bay window bumpout visible in `35_EXT_img-8619.jpg` and `02_1F_img-8298.jpg`.
4. **Elimination of `FONT` Objects & Legacy Z-Fighting:** First-pass used an un-portable Blender `FONT` object for the boulder inscription and overlapping clapboard strip cubes (`348` fragmented objects). Second pass uses clean semantic procedural PBR meshes + crisp packed RGBA PNG textures (`MACLURE est. 1966` stone plaque, interior boards/art/composites), thin-sheet non-TIR glazing, invisible native Cycles `AREA` lights paired with physical ceiling fans/domes/troffers/cans, and `0 / 0` exact polygon SAT (`<= 6.0 mm`).

---

## Verified Primary Sources (`audit/maclure_cooperative/second_pass/sources/`)
1. **Purdue GIS Building Footprint (`official_gis_fid822.geojson`):** Exact 12-vertex polygon (`FID = 822`, `BLDG_ABBR = SOMC`, `128 Wiggins St`, `193.02 m²`).
2. **Indiana 2018 3DEP 5-ft LiDAR NDHM (`ndhm_heights_2018.json`):** Extracted directly from `https://giselevationingov.s3.amazonaws.com/ndhmoptimized/statewide/2018/SPW/5ft/in2018_30001885_12_ndhm.tif` (EPSG:2968 NAD83 Indiana West ftUS) — full `13 × 17` 5-ft height grid centered on `(3001908.71, 1886256.51)` ftUS.
3. **Esri World Imagery Z20 (`esri_z20_stitched.jpg`, `esri_z20_fid822_overlay.png`):** High-resolution stitched 3×3 Z20 aerial mosaic and pixel-registered `FID 822` local-meter overlay verifying exact roof ridge lines, cross-gables, SE porch canopy, West bay window, and North 5-space parking lot.
4. **Official Maclure Cooperative Virtual Tour (`our_home.html`, `tour/01_1F..39_EXT` + `tour/manifest.json`):** All **39 official exterior and interior photographs** documenting every single room and floor:
   - **Exterior (`35_EXT..39_EXT`):** Crisp white horizontal clapboard siding, charcoal architectural asphalt shingle roof, tall red-brick chimney w/ dark flashing, muted burgundy louvered shutters (`2` per single window, `4` across paired 2F SW windows), white corner boards & gutters/downspouts, full-width raised warm cedar/mahogany stained wooden front deck with dense vertical balusters, diagonal lattice skirting, SE 4-riser porch stairs, freestanding A-frame wooden porch swing, deck picnic table, curved stacked-stone landscaping border w/ dark mulch, grasses, tulips & SW hibiscus, and sculpted gray garden boulder inscribed `MACLURE / est. 1966` with uplight beside the SE steps.
   - **First Floor (`01_1F..16_1F`, `Z = +0.76..+3.72 m`):**
     - **Foyer (`SE`):** White ceramic tile floor w/ signature burgundy-rose **`M`** inlay, glass-top oak entry door opening East onto the covered porch, dark-green cast-iron radiator, `Maclure Tagboard`, golden-oak fluted casings.
     - **Formal Living Room (`SW`):** Sage-mint walls, original 1900 dark-walnut Corinthian fireplace mantel & tall overmantel mirror w/ white brick surround, coal grate & tiled hearth, upright walnut piano & bench w/ white `M`, twin oval parlor chairs, tailored beige sofa, espresso coffee table on cream rug, brass 5-blade ceiling fan.
     - **Study / Communal Dining Room (`West Mid`):** Blush-pink walls, original 7-panel golden-oak double pocket doors to Living Room, West bay window, white dining table & cane-back chairs on navy-white quatrefoil rug, wall-mounted white Studying Bar w/ 4 chrome swivel stools, `WELCOME TO MACLURE` letterboard, brass-bracket floating shelf & clock.
     - **Remodeled PC '20 Kitchen (`North`):** Warm-gray lower & white upper shaker cabinets, white quartz counters, white subway tile backsplash, twin side-by-side black commercial gas ranges under wide stainless exhaust hood, central shaker island w/ chalkboard & spice rack, stainless commercial fridge, deep stainless sink w/ spring sprayer, dishwasher, coffee corner, `Late Plate Board`, North backdoor to 5-car parking lot.
     - **East 1F Suite (`Office`, `Guest Bath`, `Guest Bedroom`):** PC '21 remodeled Office (mahogany desk, 5-star chair, printer stand, Maclure composite frames), sky-blue Guest Bath (pedestal sink, toilet, glass shower), PC '21 Guest Bedroom (queen bed, nightstand, floor lamp).
   - **Second Floor (`17_2F..27_2F`, `Z = +3.92..+6.68 m`):**
     - **Central 2F Hall:** Hardwood floors, main oak stair from 1F, stair ascending to 3F CAD, `Duties & Dallies` & `Proud to be a Lady of Maclure!` bulletin boards.
     - **5 Student Study Rooms:** *"The Tea"* (5-person SW front room: lavender walls, paired tall windows, sage 3-seat sofa, steamer-trunk coffee table, cube storage wall, mini-fridge, study bar), *"The Yeehaw Room"* (2-person SE gable room: blue-gray walls, twin white desks, honey-oak 5-drawer dresser, floating shelves, iron daybed), *"The Burrow"* (3-person West mid room w/ fold-down wall desk), *"The Boxcar"* (2-person NW), *"The Pink Room"* (3-person NE).
     - **Second Floor Community Bath (`East Bumpout`):** Dark slate tile floor, cream walls w/ navy trim, 2 walk-in tiled showers w/ patterned curtains & bath mats, 3 dark charcoal toilet stalls, double-sink vanity w/ mirror, soap/towel dispensers & linear LED ceiling fixtures.
   - **Third Floor / Attic Cold Air Dorm (`CAD`) (`28_CAD..29_CAD`, `Z = +6.88..+9.42 m`, ridge `11.10 m`):**
     - Signature midnight-navy painted beadboard pitched eaves, collar-tie ceiling & plank floor; white-baluster guardrail around central stair opening from 2F; twin single beds + 3 sets of bunk beds along sloped eaves w/ cozy quilts & box fans; storage closets; glowing red `EXIT` sign over rear fire-escape door; gable windows at South & North ends.
   - **Basement (`30_BSM..34_BSM`, `Z = -1.95..+0.56 m`):**
     - **BUM Lounge (`South`):** Camel-tan L-shaped microfiber sectional on oatmeal carpet, sage-green vertical beadboard outer walls w/ high hopper windows & white curtains, white-painted historic brick foundation wall w/ walnut-and-iron TV console & smart TV, boxed structural ceiling beam, recessed LED cans, olive X-braced barn door + `Boiler Room` door.
     - **Laundry Room (`NW/North`):** White-painted brick walls, wood-plank floor, 3 white washers/dryers, extra white fridge, member cubby shelves w/ detergent & baskets, black water-softener brine tank & twin resin tanks, overhead insulated steam pipes, red fire-alarm panel.
     - **Boiler / Mechanical Room (`NE`):** Cast-iron boiler, steam headers, water heater, breaker panels, basement stair rising to 1F.
