# Rank 84: Bechtel Innovation Design Center (`bechtel_innovation_design_center_bidc`, `BIDC`)

**Address:** 1090 W. Third Street, West Lafayette, IN 47907 (NE corner of W. Third St & N. Russell St)
**Architect:** Shive-Hattery (opened September 2017, ~32,000–34,465 GSF across Basement, Floor 1 & Floor 2)
**Manifest Contract:**
- `id`: `bechtel_innovation_design_center_bidc`
- `kind`: `detailed` (**LOCAL coordinates around `(0, 0, 0)`**; master placement origin `[-431.493128, 14.837793]`)
- `file`: `modular/buildings/bechtel_innovation_design_center_bidc.blend`
- `scene`: `Scene` (preserve exact baseline scene name!)
- `collection`: `Asset_bechtel_innovation_design_center_bidc`
- `root`: `AssetRoot_bechtel_innovation_design_center_bidc` at `(0.0, 0.0, 0.0)`
- **Authoritative 24-vertex Purdue GIS FID 912 local footprint:** `X = [-18.6115, +17.6388]`, `Y = [-17.7293, +15.8097]` (~36.25 m E–W × 33.54 m N–S), including projecting SW glass entry vestibule (`1H02`), angled South 3rd St storefront (`(-12.58, -14.18) -> (+2.01, -15.74)`), South structural piers, and NW high-bay step.

---

## Primary Ground-Truth Sources Archived (`23` SHA-256-indexed files)
Located in `audit/bechtel_innovation_design_center_bidc/second_pass/sources/source_index.json`:
1. **Official Purdue GIS FID 912 & Published 3-Level Floor Plans:** `gis_feature_912.json`, `first_floor_plan.png`, `second_floor_plan.png`, `basement_plan.png`.
2. **Official Shive-Hattery & Purdue High-Res Architectural Photos (`1200×800`):**
   - `architect_photo.jpg`: Iconic twilight SW hero of canted South 3rd St glass curtain wall, charcoal canopy w/ brushed-silver `BECHTEL INNOVATION DESIGN CENTER` signage, horizontal SW sun louvers, glass vestibule & warm wood/magenta/teal interior visible through glass.
   - `shive_n17.jpg`, `shive_n20.jpg`, `shive_n22.jpg`: Floor 2 Design Studio (`203`) & Collaboration Gallery (`2H01`) — circular grey acoustic soffit cloud w/ recessed downlights, 4 massive raw weathered-steel columns, exposed white steel trusses & galvanized spiral HVAC ducts, reclaimed-oak plank piers, speckled charcoal geometric carpet, glass-and-stainless atrium guardrail overlooking diagonal stair (`1S01/2S01`), Haas CNC control simulators & dual-monitor CAD benches, curved turquoise/charcoal modular lounge sofa, magenta lounge pods & teardrop media tables.
   - `shive_n29.jpg`: Floor 1 South Lobby Gallery (`1H01`) — reclaimed-oak plank portal frames, slanted suspended linear LEDs, interior storefront glazing into `103` Gene Haas Manufacturing, and high-top collaboration tables w/ magenta stools.
   - `shive_n33.jpg`: Floor 1 Gene Haas Manufacturing Shop (`103`) — polished light-grey epoxy floor, turquoise-blue & grey acoustic CMU block walls, Delta Unisaw table saw, Haas CNC Router, blue rolling multi-drawer tool chest, overhead black air-filtration boxes, extruded aluminum drop-down busbar grid, yellow-and-black stanchions, and `103A` Manufacturing Operations check-in desk backed by a turquoise wall & digital display.
   - `purdue_about_photo.jpg`, `purdue_engr_2018.jpg`: Additional Purdue official BIDC references.
3. **High-Res Aerials & 2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`):**
   - `esri_z19.jpg`, `esri_z20.jpg`, `esri_z20_gis_overlay.jpg`, `bidc_lidar_stats.json`, `bidc_ndhm_heatmap.png`.
   - **Surveyed Roof Elevations (`524` pixels):** Main white TPO roof deck `Z = 9.75 m` (`med = 9.86 m`), silver ACM parapet top `Z = 10.25 m` (`SW_Atrium max = 10.27 m`), central diagonal raised atrium skylight monitor `Z = 11.40 m` (`p90 = 11.41 m`), NW high-bay corrugated metal clerestory `Z = 11.20 m`, NE rooftop mechanical screen & AHU exhaust stack `Z = 11.50–12.40 m` (`max = 12.51 m`).
4. **360° Google Street View Captures (`sv_01..06`):**
   - `sv_01_south_3rd_mid.jpg`, `sv_02_sw_3rd_russell.jpg`: Close-up brushed-silver `BECHTEL INNOVATION DESIGN CENTER` canopy letters, `THIS IS A BOILER MAKER SPACE` vestibule graphic, charcoal canopy, canted 2F curtain wall, SW sun louvers, Third St cast-iron streetlamps, cylindrical corner planters & trees in slotted iron grates.
   - `sv_03_se_3rd_east.jpg`, `sv_06_east_alley.jpg`: **Critical correction vs legacy all-gray box** — entire East facade & SE bay are **warm Purdue red-brown brick** with a sleek 2-story **SE flush corner glass tower**, 3 tall upper-East brick portrait windows, and Purdue blue-light Emergency kiosk & yellow fire hydrant on the SE plaza!
   - `sv_04_west_russell_mid.jpg`, `sv_05_nw_russell_north.jpg`: West Russell St **silver-gray ACM panel wall** with **staggered tall vertical slot windows** & upper recessed clerestory ribbon, glass vestibule West double doors, **NW red-brick Multipurpose High-Bay corner** topped by corrugated silver metal, and NW corrugated metal bike-rack screen!

---

## Major Corrections Over Legacy Baseline
1. **True Multi-Material Exterior Envelope:** Replaces legacy's flat uniform gray box with the real **3-material Shive-Hattery composition** — (a) **outward-slanted 2F South glass curtain wall** inside a silver ACM portal frame w/ SW horizontal sun louvers & charcoal-slate entry canopy bearing `BECHTEL INNOVATION DESIGN CENTER`; (b) **West Russell St silver-gray ACM wall** w/ staggered rhythmic vertical slit windows & upper clerestory ribbon; and (c) **East & NW warm Purdue red-brown brick volumes** w/ SE 2-story corner glass tower, 3 tall East portrait windows & corrugated silver-metal NW/North high-bay clerestory.
2. **Surveyed LiDAR Rooftop Architecture:** Replaces guessed flat roof w/ exact white TPO deck (`9.75 m`), silver parapet (`10.25 m`), central trapezoidal raised atrium skylight (`11.40 m`), NW corrugated mechanical penthouse (`11.20 m`), and NE screened AHU/exhaust plant (`12.40 m`).
3. **True 2-Level Walkable Makerspace Interior (1:1 to Published Floor Plans & Shive-Hattery Photos):** Replaces legacy's 4 schematic grey boxes with a museum-grade walkable **Floor 1** (`1H02` SW Vestibule, `1H01` Reclaimed-Oak South Lobby Gallery, `1S01` Diagonal Monumental Stair, `103` Gene Haas Manufacturing Shop w/ Delta Unisaw, Haas CNC Mills/Router, blue tool chests, turquoise CMU wall, overhead busbar grid & `103A` Operations Desk, `103B` Hot Work Welding Bay, `137` 2-Story High-Bay Multipurpose Assembly, `137B` Paint Booth, `122` SE Conference Room, and 4-wall subway-tiled `130/132` ADA Restroom) and **Floor 2** (`2H01` Sunlit South Collaboration Gallery overlooking the slanted curtain wall & diagonal atrium, `203` Design Studio w/ circular acoustic ceiling cloud, 4 massive raw weathered-steel columns, spiral HVAC ducts, Haas CNC control simulators, CAD benches, curved turquoise banquette & magenta lounge pods, `229` 3D Printing & Rapid Prototyping Lab w/ Bambu/industrial 3D printer farm & laser cutters, `221` Cafe / Coffee Bar, `222` Operations Office, and 2F ADA Restroom).
