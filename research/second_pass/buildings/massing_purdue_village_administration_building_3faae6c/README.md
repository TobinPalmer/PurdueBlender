# Rank 189 — Purdue Village Administration Building (`PVAB`, `massing_purdue_village_administration_building_3faae6c`)

## 1. Authoritative Identity & Manifest Contract
- **Official Name:** Purdue Village Administration Building (`PVAB`)
- **Historical Names (Purdue Archives Record 74):**
  - *Married Student Housing Office, Shops and Storage Building* (1980)
  - *Married Student Housing Administration Building* (1980–1999)
  - *Purdue Village Administration Building (`PVAB`)* (1999–present)
- **Address:** 250 Harrison Street, West Lafayette, IN 47906-3316 (adjacent to Airport Road on the West, Harrison Street on the South/East, and Purdue Village visitor lot on the North)
- **Built:** 1980 ($1,162,000; Architect: Purdue University Planning and Engineering Department; Contractor: Buildings Systems, Inc.; Gross Area: 23,360 sq ft / 2,170 m²)
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_purdue_village_administration_building_3faae6c`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement transform)
  - `file`: `modular/buildings/massing_purdue_village_administration_building_3faae6c.blend`
  - `scene`: `Building_massing_purdue_village_administration_building_3faae6c`
  - `collection`: `Asset_massing_purdue_village_administration_building_3faae6c`
  - **GIS FID:** Purdue Campus ArcGIS `BuildingShapesZip4` **FID 524** (`BLDG_ABBR = PVAB`, `BUILDING_1 = 1127`), corroborated by OSM Way `283274993`.

## 2. Footprint, Local Rotated Frame & 2018 3DEP LiDAR Verification
- **Exact 14-Vertex GIS Ring (`V0..V13`):**
  - World X range: `-904.512 m` to `-834.826 m` (`69.69 m`)
  - World Y range: `-832.559 m` to `-761.797 m` (`70.76 m`)
  - Plan Area: `2,481.33 m²` (26,708.8 sq ft including covered NE dock overhang & SW dock platform)
  - Principal Long Axis (SW -> NE, parallel to `V8 -> V7`): **`+45.29°`** (CCW from +X East)
  - Principal Cross Axis (SE -> NW, parallel to `V7 -> V6`): **`+135.33°`** (CCW from +X East)
  - **Main Warehouse/Shops Bar (`V13-V0-V5-V6-V7-V8`):** `67.69 m` (SW–NE) × `31.17 m` (SE–NW)
  - **NW Administrative Office Wing (`V0-V1-V2-V3-V4-V5`):** `22.17 m` (SW–NE) × `16.65 m` (SE–NW) with chamfered East-facing entrance notch `V3-V4-V5` (`2.94 m` E-facing door bay + `4.73 m` recessed angled glazed return)
  - **SW Raised Loading Dock Projection (`V9-V10-V11-V12`):** `7.75 m` × `2.55 m` projecting SW from the SW gable wall

- **Major Ground-Truth Corrections vs. Legacy First-Pass (`8.5/10`, 122-face 4.2 m flat box):**
  1. **True Entrance Orientation Solved:** Legacy first-pass lacked aerial/GSV evidence and guessed the entrance onto the `V7-V8` SE fenced service yard. Esri z19 aerial (`esri_z19_pvab_current_gis_overlay.jpg`), 2019 GSV (`sv_04_north_lot_w_zoom.jpg`, `sv_07_north_lot_e_zoom.jpg`), and the official Purdue Archives photo (`purdue_archives_building74.jpeg`) prove 100% that the public entrance is in the **North courtyard notch (`V2-V3-V4-V5-V6`)** directly at the end of the concrete sidewalk from the North visitor parking lot!
  2. **True 2-Tier Roof Height & Gable Form Solved (`in2018_29951880_12_ndhm.tif`):**
     - **NW Administrative Office Wing:** Flat membrane roof at **`Z = 4.02 m`** (`p10=3.91, med=4.02, p90=4.13 m`) with horizontal parapet to **`4.15 m`**.
     - **Main Warehouse & Shops Hall:** Taller pre-engineered steel low-slope gabled roof (`Buildings Systems, Inc.`), rising from **`Z = 5.25 m`** at the NW & SE eaves (`SE_Edge_Mid med=5.22 m`, `NE_Main_Hall_East med=5.42 m`) to **`Z = 6.35 m`** along the SW–NE center ridge (`Center_Core med=6.14–6.32 m`, `SW_Shops_Wing_Mid med=6.23–6.42 m`, `NE_Main_Hall_North med=6.23–6.47 m`).
  3. **True Cladding & Architectural Articulation Across All 4 Elevations:**
     - **NW Office Wing (`V0-V1-V2-V3-V4-V5`):** Full-perimeter overhanging **pale off-white vertically ribbed metal fascia/mansard** (`Z = 2.95..4.15 m`), wrapping full-height down `V2-V3` (`9.90 m`) around corner `V2` onto the NE end of `V1-V2`; dark reddish-brown running-bond brick wall below fascia along `V1-V2` and `V0-V1` with a large 3-bay bronze storefront window and 4+ tall narrow bronze-framed floor-to-fascia slot windows (`sv_04`, `sv_06`, `sv_01`); recessed dark bronze storefront double doors (`V3-V4-V5`) with `"Purdue Village"` etched transom graphic, wall-pack light, keypad, slatted bench, trash receptacle, and colorful foundation plantings (`purdue_archives_building74.jpeg`).
     - **Main Warehouse & Shops Hall (`V13-V0-V5-V6-V7-V8`):** **Warm taupe/tan vertically ribbed steel siding** over a **`0.85 m` exposed light-gray poured concrete foundation stem wall**, white-trimmed gable rakes and eave gutters (`sv_01..08`).
     - **NE Recessed Covered Loading Dock & Drive-In Portico (`V6-V7`):** Deep roof-covered service portico (`sv_05`, `sv_07`) featuring a grade-level white sectional drive-in garage door (2 oval vision lites), elevated `1.05 m` concrete loading dock with stairs & steel pipe railings, personnel service door, and 3 additional tall overhead sectional dock bays.
     - **SW Raised Loading Dock (`V9-V12`):** Concrete dock platform (`Z = 1.05 m`) with black steel pipe guardrails, NW access stairs (`sv_02`, `sv_08`), overhead dock door, and canopy.
     - **SE Service Yard Facade (`V7-V8`) & Roof:** Warm taupe ribbed siding, personnel door w/ concrete stoop (`sv_03`), utility meters, overhead shop bay, paired rooftop HVAC/RTU units on the SE roof slope, and 6 square exhaust vents along the NW roof slope (`esri_z19_pvab_current.jpg`).

## 3. Walkable Interior Program (Grounded in Purdue Archives Record 74)
1. **Admin Reception & Resident Services Lobby (NW Wing East, inside `V3-V4-V5`):** Oak/quartz front counter with `"PURDUE VILLAGE ADMINISTRATION"` crest, key-control board, resident seating lounge (plush sofas, coffee table, indoor plants), information display.
2. **Housing Administration & Leasing Offices (NW Wing North/West, along `V1-V2` & `V0-V1`):** Director's office + 3 staff leasing/operations offices with walnut desks, curved ergonomic swivel chairs, lit monitors, file cabinets, bookshelves, daylight from the brick-pier slot windows & 3-bay storefront.
3. **Conference Room & Staff Breakroom/Kitchenette (NW Wing Center):** 10-seat conference table with open laptops & wall presentation monitor; maple breakroom kitchenette with French-door stainless fridge, microwave, sink, coffee brewer, subway tile backsplash.
4. **ADA Staff & Visitor Restroom Suite (NW Wing South):** Sealed tiled ceiling, ceramic tile floor, 4-wall white subway tile wainscot with dark slate cap, articulated double-sink quartz vanity with framed mirror & stainless towel/waste chute, floor-pilastered stalls with outward-swung open ADA stall showing porcelain toilet, flushometer, chrome grab bars & TP dispenser.
5. **Work-Order Dispatch, Mail & Records Room (Transition Core):** Maintenance dispatch counter, mail/package sorting racks, work-order status board.
6. **Central Residence Halls & Purdue Village Furnishings Warehouse (Main High-Bay Hall, SW–Center):** Exposed open-web steel gable roof trusses (`5.25–6.35 m`), industrial high-bay LED fixtures, sealed concrete floor with yellow safety aisle striping, heavy-duty steel pallet racking stocked with mattresses, desks, mini-fridges, microwaves & boxed appliances, electric forklift & pallet jacks.
7. **Plumbing, Electrical & Paint Maintenance Shops (Main Hall NW/SW):** Heavy workbenches with vises, pegboard tool walls, red rolling tool chests, pipe/conduit storage racks, paint bench & yellow flammables cabinet.
8. **Grounds Maintenance & Fleet Service Garage (Main Hall NE, opening to `V6-V7` Dock & Drive-In Bay):** Parked Purdue Housing white maintenance utility van, commercial riding turf mower, parts shelving, raised interior dock staging area & overhead sectional bay doors.

## 4. Primary Source Index (30 SHA-256-Indexed Files)
All 30 primary sources and their SHA-256 hashes are recorded in `audit/massing_purdue_village_administration_building_3faae6c/second_pass/sources/source_index.json`, including:
- `arcgis_fid524_raw.json` & `pvab_gis_vertices_analysis.json` (Purdue Campus GIS FID 524)
- `osm_way_283274993_raw.json` (OSM footprint corroboration)
- `historic_database_record74_payload.json` & `purdue_archives_building74.jpeg` (Purdue University Archives official record & entrance photo)
- `esri_z19_pvab_current.jpg`, `esri_z19_pvab_current_gis_overlay.jpg`, `esri_z19_pvab_wayback_2019.jpg`, `esri_z19_pvab_wayback_2019_gis_overlay.jpg` (high-res aerials)
- `ndhm_2018_pvab_heightmap.png` & `ndhm_heights_pvab_2018.json` (2018 Indiana 5-ft 3DEP LiDAR NDHM tile `in2018_29951880_12_ndhm.tif`)
- `sv_01_airport_w_{wide,zoom}.jpg` .. `sv_09_se_harrison_2_{wide,zoom}.jpg` & `gsv_panos_discovered.json` (18 multi-angle Google Street View captures across all 4 elevations)
