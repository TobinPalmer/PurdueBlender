# R198 Redeemer Lutheran Church — `revision_r01` Changelog

- **Building ID:** `massing_redeemer_lutheran_church_2e5ce2f`
- **Address:** 510 East Lindberg Avenue (at N. Salisbury St), West Lafayette, IN 47906 (OSM Way `473799725`)
- **Asset File:** `modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend`
- **Verified SHA-256:** `98b0469b0235e513d38a2be2c6aa67fe4cf600410c0caca944b5acb71cff5a40` (`1,948,729` bytes)
- **Builder Script:** `modular/buildings/build_massing_redeemer_lutheran_church_2e5ce2f_second_pass.py`

## Architectural Upgrade Summary (First-Pass Massing -> Second-Pass `revision_r01`)

### 1. Ground-Truth 3-Wing Massing & Exterior Architecture
- **Replaced inaccurate first-pass generic north-wing gable box** with photogrammetrically verified 3-wing architecture matching ESRI/Bing/Google multi-sun aerials and `redeemerwlin.org` photography:
  - **Kite-Plan Sloping-Ridge Sanctuary (`V15` SW Prow `118.2°` at `Z=8.10 m` -> `V9` NE Chancel Apex `61.9°` at `Z=6.00 m`, low `90°` eaves `V16`/`V14` at `Z=3.10 m`):** Dark charcoal architectural shingle roof planes, protruding white glulam ridge nose beams, louvered gable peak vents, continuous white fascia & half-round gutters with downspouts.
  - **Signature SW Sawtooth Entry Prow (`V15`):** Running-bond terracotta-brown brick (explicit horizontal-course UV mapping), tapered brushed-steel architectural cross on WSW prow, crisp standoff-mounted 3D `Redeemer / Lutheran / Church` signage on South prow, twin dark-bronze double entry doors with crystal-clear sidelights, concrete entry stoops, and blue/purple/amber stained-glass transoms.
  - **Razor-Horizontal Cathedral Stained-Glass Gables & Side Windows:** Custom packed RGBA leaded stained-glass textures (`redeemer_stained_glass_gable.png`, `redeemer_stained_glass_side.png`) set in dark-bronze mullions and sloped gables with limestone sills and split front/back muntins.
  - **Stepped 3-Bay Sawtooth North Fellowship & Education Wing (`Z=3.30 m` EPDM roof deck, `Z=3.52 m` white parapet coping):** Exact 24-vertex GIS perimeter (`V0..V8`, `V17..V23`), horizontal ribbon classrooms windows with crystal-clear non-TIR architectural glass, north parking-lot canopy entry, 3 ground HVAC condenser pads along the west sawtooth alcoves, and roof hatch/vents.
  - **Flat-Roofed SE Sacristy & Mechanical Annex (`V10..V14`, `Z=3.45 m` EPDM deck, `Z=3.68 m` white coping):** Two detailed galvanized rooftop HVAC RTUs with louvered intakes, duct curbs, and service doors.

### 2. Full Furnished Multi-Wing Interior
- **Main Sanctuary & Elevated Octagonal Chancel (matching `redeemer_home_02_2018.jpg`, `redeemer_services_banner.jpg`, `redeemer_sermons_Pulpit1.jpg`):**
  - Exposed blond-oak glulam ridge beam + 7 structural rafter pairs + warm tongue-and-groove cedar plank ceiling decking, ceiling fan, 8 glowing cylinder pendant fixtures, and track spotlights.
  - 5-faceted curved stacked-bond brick reredos behind the chancel with recessed pale vertical mortar ribs and sealed mitered `V8`/`V10` corners.
  - Cantilevered blond-oak altar table draped with custom packed purple Luther-Rose antependium (`redeemer_antependium_purple.png`), brushed aluminum cross, brass candlesticks with wax candles, peace lilies in ceramic pots, fluted oak lectern/pulpit with open Bible & gooseneck microphone, carved oak baptismal font, Korg digital stage keyboard on X-stand, acoustic guitar on stand & combo amplifier, dual lyric screens, and 4 seasonal liturgical banners (`redeemer_liturgical_banners.png`).
  - 16 fan-angled blond-oak pews with burgundy upholstered seat cushions, bookracks, hymnals, continuous center/side carpet aisles, dark fin-tube baseboard convectors along perimeter walls, and a Baldwin upright oak piano + bench in the SE music alcove.
- **SW Narthex & Elevated Choir/AV Balcony:**
  - Warm oak welcome counter with bulletin stacks, framed Luther Rose display stand (`redeemer_luther_rose.png`) centered at the SW prow apex, grey diamond carpet inlay, blond-oak glulam balcony columns, wainscot parapet fascia, audio/video console desk & choir chairs, and enclosed oak staircase with handrail.
- **North Fellowship & Education Wing (All 7 Rooms Furnished):**
  - **Fellowship Hall:** 4 banquet tables with 24 blue fellowship chairs, oak coffee buffet bar with dual brushed-steel coffee urns, open kitchen pass-through serving window, dry-erase board, and recessed 2×4 LED troffers.
  - **Commercial Kitchen:** Stainless double-door refrigerator, 6-burner commercial range with stainless exhaust hood & duct, oak base cabinets with stone countertop & recessed sink, and 2-tier stainless center prep island.
  - **Children's Sunday School / Preschool:** 2 round oak tables, 8 pastel preschool chairs on a play rug, and a 16-bin oak cubby storage shelf facing the 4-bay west ribbon window.
  - **Pastor's Study & Conference/Bible Study Room:** Executive desk, bookshelves, chairs, and conference table with 6 chairs.
  - **Men's & Women's ADA Restrooms:** Partitions, toilets, sinks/vanities, mirrors, and tiled floors.
- **SE Sacristy & Mechanical Room:** Vestment wardrobe, work counter, HVAC air handler, and domestic water heater.

### 3. Technical Verification (Fresh-Open Blender 5.3.1 C++ BVH Audit)
- **World-Space & Scene Contract:** `scene_ok=true`, `collection_ok=true`, `root_empty_ok=true`, `0` cameras, `0` fonts, `0` external libraries, `0` unparented objects, `0` bad lights (`17` invisible Cycles AREA lights).
- **Geometry & Materials:** `6` meshes (`21,600` verts, `18,110` polys), `57` textured/procedural PBR materials (`0` flat untextured), `5 / 5` packed RGBA textures (`0` unpacked).
- **Zero-Defect Gates:**
  - SAT Triangle-Overlap (`4 mm` & `6.2 mm`, both same-facing & opposite-facing): **`0 / 0`** at both tolerances.
  - Closed Manifold Shell Orientation (centroid-relative signed volume at campus `Y ~ +2,100 m`): **`1,788` shells, `0` inverted**.
  - Floating Furniture / Fixture Islands (`>= 25 mm`): **`0`**.
  - Interior Footprint Protrusions: **`0`**.
  - Blocked Exterior Glazing: **`0 / 178`**.
- **Visual Verification:** All 14 Cycles METAL GPU renders (`r01_ext_01..06`, `r01_int_01..07`, `r01_cut_01`) rendered at `1280×854` (`64 spp`, denoised) and individually inspected.
