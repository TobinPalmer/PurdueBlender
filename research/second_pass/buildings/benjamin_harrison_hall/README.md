# Second-Pass Research Dossier — Rank 193: Benjamin Harrison Hall (`benjamin_harrison_hall`)

## 1. Identity, Manifest Contract & Orientation Verification
- **Official Name:** Benjamin Harrison Residence Hall (`HARR`, Building #1073)
- **Address:** 107 MacArthur Drive, West Lafayette, IN 47906
- **Opened:** 1966 (named for 23rd U.S. President and Purdue Trustee Benjamin Harrison)
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `benjamin_harrison_hall`
  - `kind`: `detailed` (**LOCAL coordinates around `(0, 0, 0)`**, placed in master campus at `placement_origin_xy_m = [-1110.0, -260.0]`)
  - `file`: `modular/buildings/benjamin_harrison_hall.blend`
  - `scene`: `Building_benjamin_harrison_hall`
  - `collection`: `Asset_benjamin_harrison_hall`
  - `root_empty`: `AssetRoot_benjamin_harrison_hall` at `(0.0, 0.0, 0.0)`
- **Authoritative Footprint (`Purdue ArcGIS BuildingShapesZip4`, FID 85, `BLDG_ABBR = HARR`):**
  - **28-vertex closed polygon**, `Shape__Area = 7,989.05 m²`, centroid `(40.425057° N, 86.926855° W)`.
  - **Exact Local Bounds:** `X = [-33.871, +36.275]` (`70.15 m` E–W), `Y = [-43.152, +43.222]` (`86.37 m` N–S).
- **CRITICAL ORIENTATION CORRECTION (First-Pass Defect Resolved):**
  - The legacy first-pass `.blend` had the building **reversed East–West**, placing the breeze-block solar screen and main entrance on the West service-lot face and inventing a solid windowless brick wall on the inner North Tower face.
  - Cross-referencing **Esri World Imagery z19 + GIS FID 85 overlay** (`esri_z19_harrison_gis_overlay.jpg`), **10 multi-angle Google Street View captures** (`sv_01..10`), and **3 official Purdue photos** (`purdue_harrison_exterior_hero.jpg`, `purdue_harrison_entrance_and_tower.jpg`, `purdue_harrison_facade_window_detail.jpg`) proves beyond doubt:
    1. **EAST (`+X`, facing MacArthur Drive at `X ≈ +88 m`):** Pedestrian quad, X-patterned concrete walkways, trimmed boxwood hedge, **8-bay precast-concrete breeze-block solar screen** spanning the East facade of the 2-story Center Pavilion (`X ≈ +29.0 m, Y = -19.2..+19.2 m`), **NE Main Glazed Entrance Pavilion** (`X ≈ +14..+24, Y = +19.5..+30.5`) with 6 wide concrete steps & brushed-steel railings, matching **SE Courtyard Entrance**, and **3D silver raised `HARRISON HALL` lettering** + bike racks on the East brick end wall of the North Tower (`X = +36.3 m`).
    2. **WEST (`-X`, facing shared McCutcheon/Harrison service lot):** Stepped service wing (`X = -33.87..-24.5 m`) housing the recessed delivery loading dock, roll-up door, back-of-house kitchen/mechanical service, and West connector bridges.
    3. **SOUTH (`-Y`, facing State Street at `Y ≈ -88 m`) & NORTH (`+Y`, facing First St / lawn):** Symmetrical 8-story residential towers (`66.7 m` long × `12.7 m` deep) with **16 evenly spaced vertical window/sky-blue spandrel ribbons** on BOTH outer and inner faces, and **1 vertical window ribbon** offset toward the outer corner on each narrow East/West end wall.
    4. **TWO OPEN-AIR INNER COURTYARDS:** Both North (`Y = +19.5..+30.5`) and South (`Y = -30.5..-19.5`) gaps between the Center Pavilion and the twin towers are bridged by **two separate connectors** (West bridge + East glazed entrance bridge) framing sunlit landscaped open-air inner courtyards (`Z = 0.0 m`).

## 2. Verified 2018 Indiana 5-ft 3DEP LiDAR NDHM Heights (`ndhm_heights_harrison_2018.json`)
Measured directly from statewide 2018 Indiana 3DEP 5-ft NDHM GeoTIFF (`in2018_29951885_12_ndhm.tif`, NAD83 / Indiana West EPSG:2966) and mapped in `ndhm_harrison_heatmap.png`:

| Building Zone | Local `X` Range (m) | Local `Y` Range (m) | 2018 LiDAR Median / P90 (m) | Second-Pass Model Target |
| :--- | :---: | :---: | :---: | :--- |
| **North Tower Main Roof (8 stories)** | `-30.5 .. +36.3` | `+30.5 .. +43.2` | `20.67 / 20.74 m` | `20.75 m` parapet (`F1 = 3.15 m` limestone plinth + `7 × 2.50 m` brick floors) |
| **South Tower Main Roof (8 stories)** | `-30.5 .. +36.3` | `-43.2 .. -30.5` | `20.64 / 20.72 m` | `20.75 m` parapet (symmetrical 8 stories) |
| **Tower Central Mechanical/Cooling Penthouse** | `-5.5 .. +17.5` | `±32.8 .. ±40.8` | `25.84 – 26.06 m` | `26.05 m` enclosed piers + open structural cooling-tower frame (`sv_08`) |
| **Tower East Mechanical Penthouse** | `+17.5 .. +29.0` | `±32.8 .. ±40.8` | `25.25 – 25.49 m` | `25.35 m` enclosed rooftop mechanical house |
| **Center Pavilion Main Roof (East/Core)** | `-24.5 .. +29.0` | `-19.5 .. +19.5` | `6.15 – 6.26 m` | `6.20 m` dark EPDM roof + pale limestone fascia & coping |
| **Center Pavilion SW Service Wing** | `-33.87 .. -24.5` | `-19.5 .. -3.5` | `5.55 – 5.70 m` | `5.70 m` roof w/ recessed West loading dock |
| **Center Pavilion Raised Square Monitor** | `-8.5 .. +9.5` | `-7.5 .. +10.5` | `9.93 – 10.02 m` | `9.95 m` fluted silver-white vertical corrugated metal clerestory (`sv_01`) |
| **North & South East Entrance Bridges** | `+14.0 .. +24.0` | `±19.5 .. ±30.5` | `4.50 – 5.15 m` | `4.85 m` glazed entrance pavilion w/ limestone fascia & 6 exterior steps |
| **North & South West Connector Bridges** | `-8.5 .. -2.5` | `±19.5 .. ±30.5` | `5.08 – 5.55 m` | `5.45 m` brick & glazed corridor bridge |
| **North & South Inner Courtyards** | `-2.5 .. +14.0` | `±19.5 .. ±30.5` | `0.02 – 0.22 m` | `0.00 m` open-air landscaped inner courtyards |
| **Surrounding Grade (Plaza / Lawn)** | `±48.0` | `0.0` | `0.02 m` | `0.00 m` campus grade |

## 3. Architectural Material & Facade Palette (Photo-Verified)
- **Variegated Purdue Russet-Red Brick (`purdue_harrison_facade_window_detail.jpg`):** Running-bond warm red-brown brick with dark charcoal clinker accent bricks and pale grey mortar joints.
- **Indiana Bedford Limestone Ground Plinth & Trim (`purdue_harrison_entrance_and_tower.jpg`):** Smooth warm-buff ashlar limestone cladding `F1` (`Z = 0.0..3.15 m`) with recessed horizontal coursing joints, projected limestone water-table sill ledge, entrance fascia, and parapet copings.
- **Signature Sky-Blue / Slate-Blue Porcelain Enamel Spandrels:** Smooth satin powder-blue panels (`RGB ~ (0.34, 0.50, 0.62)`) alternating vertically with **3-pane aluminum-framed hopper/awning windows** (`purdue_harrison_facade_window_detail.jpg`).
- **Precast Concrete Breeze-Block Solar Screen (`purdue_harrison_exterior_hero.jpg`):** 8 full bays (`4 blocks wide × 6 blocks tall` per bay) of 3D perforated mid-century breeze blocks with crisp pale limestone beam above, dark-teal vertical steel mullions between bays, and recessed brick/glazed pavilion curtain wall behind.
- **Fluted Silver-White Central Rooftop Penthouse (`sv_01_east_macarthur_center.jpg`):** Vertical standing-rib aluminum/galvanized cladding crowning the central commons clerestory (`Z = 6.20..9.95 m`).
- **Signage & Site Details:** Raised brushed-aluminum 3D `HARRISON HALL` lettering on North Tower East brick facade, red FDC standpipe, lush boxwood foundation hedges, multi-branch deciduous shade trees, black U-loop bike racks with bicycles, concrete plazas, and stainless step handrails.

## 4. Walkable Interior Program (Grounded in Purdue University Residences & OEP)
Built cleanly inside the exact GIS envelope with zero SAT overlaps, zero blocked exterior glazing, watertight ceilings/walls, cased oak/aluminum doorways, baseboards, acoustic ceilings/luminaires, and rich TrueType packed signage:
1. **NE Main Glazed Vestibule & Grand Main Lobby (`1F Center East`):** Double glass doors, terrazzo floor, walnut & stone **Harrison Hall Front Desk** w/ backlit `HARRISON HALL • EST. 1966` wall sign, mailroom mailboxes & parcel lockers, mid-century lounge groupings, and the signature **Main Lobby Piano** (official Purdue Housing feature!).
2. **Harrison Grillé Café & Late-Night Dining (`1F Center South-East`):** Iconic counter-service dining venue directly off the Main Lobby — glowing `HARRISON GRILLÉ` menu boards, stainless grill/hood/fryer prep line, glass pastry & grab-and-go display case, stainless sneeze guard, POS counter, booth & bistro seating, and sunny views through the breeze-block solar screen!
3. **Cavalier Club Student Government & Recreation Lounge (`1F Center Core`):** Official Harrison Hall student organization room (`CAVALIER CLUB` crest & board), slate billiard table w/ emerald pendant & cue rack, ping-pong table w/ thin mesh net & paddles, curved-back ergonomic seating, and big-screen Purdue athletics TV wall.
4. **Quiet Study Commons, Music Practice Room & Print Center (`1F Center North`):** Acoustic oak-baffle study room w/ collaborative tables, open glowing laptops, engineering whiteboards, study carrels, upright piano music practice alcove, and campus print/computer kiosk.
5. **Central Community Laundry & Student Kitchenette (`1F Center West`):** Circular-porthole front-load washers & stacked dryers, BoilerExpress kiosk, folding tables w/ hollow laundry baskets & HE jugs, plus full residential community kitchenette (French-door fridge, 4-burner range w/ hood, microwave, subway-tile backsplash, oak cabinets).
6. **1F Ground-Floor ADA Restrooms (`1F Center`):** Ceramic tile floor, 4-wall subway tile wainscot, 3-sink quartz vanity w/ articulated oak cabinets, curved gooseneck faucets, soap pumps, reflective mirrors, brushed-stainless towel dispenser & bin, frosted privacy window, and floor-pilastered stalls w/ wide-open ADA stall exposing sculpted porcelain toilet, flushometer, chrome grab bars & TP roll.
7. **North & South Tower Residential Floors (`F2..F8`, showcase furnished floor `F3` + full circulation & structural floors across all 8 stories):**
   - **Double-Loaded Residential Corridor:** Oak-trimmed room doors w/ numbered plaques, cork wing bulletin boards, illuminated EXIT signs, elevator lobby w/ dual brushed-steel elevator doors, and enclosed switchback fire stairwells at tower ends.
   - **Furnished Standard Double Dorm Rooms (`11'-4" × 16'-0"` = `3.45 m × 4.88 m`, official Purdue Housing dimensions!):** Twin XL lofted/grounded wooden beds w/ Purdue bedding, dual study desks w/ curved ergonomic chairs & open laptops, dressers, closets, area rug, Purdue posters/corkboard, and clear sightlines out the 3-pane awning windows!
   - **Tower Community Floor Restroom & Floor Study Lounge:** Complete tiled multi-stall restroom (open stall w/ sculpted toilet/grab bars, 3-sink vanity, shower stalls) and cozy glazed floor lounge overlooking the open-air inner courtyard!

## 5. Primary Source Index (`audit/benjamin_harrison_hall/second_pass/sources/source_index.json`)
All **21 primary sources** are saved locally with verified SHA-256 hashes in `audit/benjamin_harrison_hall/second_pass/sources/`:
- `purdue_gis_harr_fid85.json` (`80658b616c37...`) & `harr_local_polygon.json` (`3a34acf644c5...`) — Official Purdue ArcGIS FID 85 28-vertex footprint.
- `esri_z19_harrison_clean.jpg` (`8016268def0c...`) & `esri_z19_harrison_gis_overlay.jpg` (`8680d4ddf2f5...`) — Esri World Imagery z19 aerial & registered GIS polygon overlay.
- `ndhm_heights_harrison_2018.json` (`1f1c5a4f9718...`) & `ndhm_harrison_heatmap.png` — 2018 Indiana 5-ft 3DEP LiDAR NDHM heights across 16 zones.
- `sv_01_east_macarthur_center.jpg` .. `sv_10_north_first_st_ne.jpg` + `gsv_panos_discovered.json` — 10 real multi-angle Google Street View captures across East MacArthur Dr, South State St, West service lot, and North First St.
- `purdue_harrison_exterior_hero.jpg` (`969c3e26c28a...`), `purdue_harrison_entrance_and_tower.jpg` (`3846cf987a8c...`), `purdue_harrison_facade_window_detail.jpg` (`d1d63594c881...`), and `purdue_oep_harr.html` (`4df31c7c6e18...`) — Official Purdue University Residences & OEP documentation and exterior photography.
