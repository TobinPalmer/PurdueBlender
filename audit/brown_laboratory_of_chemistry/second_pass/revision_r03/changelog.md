# Herbert C. Brown Laboratory of Chemistry (`brown_laboratory_of_chemistry`, Rank 23) — Second-Pass Revision `r03` Changelog

- **Asset Path:** `modular/buildings/brown_laboratory_of_chemistry.blend`
- **Asset SHA-256:** `13d913d4c1aec6c91fa9622ab71d32514654d1632391f5c63edb15bd03cef43b`
- **Scene / Collection:** `Building_brown_laboratory_of_chemistry` / `Asset_brown_laboratory_of_chemistry`
- **Objects:** 106 (`AssetRoot_brown_laboratory_of_chemistry` + 4 portable procedural PBR meshes [191,704 verts, 129,728 faces] + 101 embedded native Cycles architectural area lights [`visible_camera=False`, `visible_glossy=False`]; 0 cameras/sun lights in asset, 0 external libraries, 0 unpacked images)
- **Bounds (Local meters, X=East, Y=North, Z=Up, GIS FID 247 `+0.49207°` CCW around origin `[145.5986824, -90.6512413]`):**
  - `bounds_min = [-56.1502, -19.7579, -0.0061]` (flush on grade at `Z = 0.00 m`; subterranean basement omitted from above-grade campus mesh so building never floats in campus master or `sp_render.py`)
  - `bounds_max = [+58.2663, +19.7068, +24.0800]` (`114.4165 x 39.4647 x 24.0861 m`)

## Complete Second-Pass Architectural & Interior Summary (`r01`–`r03`)

### Exterior (Grounded in 11 GSV Panoramas + Esri World Imagery + 1999 South Oblique + Purdue Chemistry Official Photos + GIS FID 247)
1. **Main 5-Story Laboratory Block (`FL_H = 3.85 m`, Main Roof `19.25 m`, Parapet `20.80 m`, Pier Crowns `22.25 m`):**
   - Exact 56-vertex GIS FID 247 perimeter rotated `+0.49207°` CCW.
   - Warm red-brown running-bond brick wrapping cleanly around all exterior corners (inner CMU layer inset strictly inside corners — zero white corner slivers).
   - **10 Sculpted Precast Concrete Exhaust Piers (5 North + 5 South):** Twin-cheek central-spine profile with horizontal floor panel reveals and dark-bronze coping, rising `1.45 m` above the continuous vertical-panelled precast roof parapet fascia (`0.60 m` recessed joint rhythm).
   - **48 Main Full-Height Vertical Dark-Bronze Window & Spandrel Ribbons (6 bays x 4 on North + 6 bays x 4 on South):** Alternating clear vision glazing (with crisp upper transom bar strictly below acoustic ceilings — zero slab/ceiling clipping) and dark-bronze reflective opaque spandrel glass.
   - **Symmetric Brutalist Precast Concrete North & South Main Entrance Porticos:** 4 sculpted fluted portal piers framing 3 unobstructed open entry bays (`u = -0.45 .. +6.15`) with white cylindrical pier sconces, recessed bronze double entrance doors + sidelights, brushed-bronze 3D `BROWN LAB` signage, and flanking vertical precast concrete arcade screens.
2. **West Wetherill Bridge Connector (Floors 2–4 over Open Ground Breezeway):**
   - Completely open Ground-floor pedestrian breezeway on 4 square pale precast concrete pilotis columns with recessed ceiling downlights and glazed West vestibule doors (`1199P`).
   - Floors 2–4 clad in pale precast concrete with projecting structural pier + deep vertical precast fins framing 8 west + 3 east vertical dark-bronze glass/spandrel ribbons on BOTH North & South faces, plus bronze-framed West connector doors (`U_BR_W`).
3. **East Stairwell / Lab Wing & Rooftop Equipment:**
   - 3 east + 2 north + 2 south vertical window ribbons, East Ground Entrance precast canopy hood & glazed double doors (`1199R`), solid brick Bay 6 East return, and low brick NE cryogen tank service yard.
   - Central raised mechanical penthouse (`23.4 m x 11.6 m`, `Z = 23.60 m`) with intake louvers & ridge curb, plus **8 symmetric fume-hood exhaust fan houses** (4 N–S pairs) with **48 vertical stainless-steel exhaust stacks** and rooftop maintenance walkway H-grid matching `esri_aerial_brwn_zoom.png`.

### Walkable 5-Floor Interior (Traced from Official Purdue Chemistry Plans `brwn-1`..`brwn-5` + Official Purdue Lab/NMR Photos)
1. **Vertical Circulation & Core (All 5 Floors, Zero Clipping):**
   - Double-loaded terrazzo spine corridor (`1199A`–`5199A`) with painted cream CMU walls, framed oak lab doors with narrow vertical glass vision lites & gold room plaques, recessed LED troffers, glowing red `EXIT` signs, 2 brushed-stainless passenger elevators (`E`/`F`), 1 freight elevator (`G`), and tiled lit Men's/Women's Restrooms (`43`/`45`).
   - **3 Open-Shaft 5-Story Switchback Stairwells (`H` West, `J` Center, `K` East):** Floor/ceiling slabs cleanly cut open across all 3 shafts; fully enclosed in painted CMU walls (zero exposed red brick or bridge holes), with continuous sloped oak handrails, steel balusters, top-floor shaft guardrails, and full-height stairwell shaft lighting.
2. **Floor-Specific Grounded Chemistry Spaces:**
   - **Floor 1:** North Main Entrance Lobby (`1199C/Q`) with framed bronze corridor portal, molded-oak/leather lobby bench, and illuminated **Herbert C. Brown 1979 Nobel Prize Showcase** (3D borane molecular model + glassware + gold citation plaque); South Entrance Lobby (`1199B`); General Chemistry Suite (`1142/1144`); West Room (`1106`); East Offices; and 10 full chemistry labs.
   - **Floor 2:** Wetherill Bridge **Department of Chemistry Main Office (`2100`)**, **Procurement (`2107`)**, & **Copy Center (`2105`)** with oak credenzas, desks, monitors, keyboards, & 5-caster armrest ergonomic swivel chairs; Prep Labs & 11 chemistry labs.
   - **Floor 3:** **Central Instrument Facility (`3154`, Bay 4 North)** with warm terracotta lab tile, **3 Bruker Ascend 500 MHz Superconducting NMR Cryostats** on 3 isolation legs with yellow 5-Gauss safety rails, magnetic-field warning plaques, cryogen dewars, and operator workstations; **Simpson Laser Lab (`3184`, East Wing)** with stainless pneumatic optical table, anodized black laser cavity, 5 stainless/gold mirror mounts, & sample chamber; Biology/Grutzner bridge labs; and analytical/synthetic research labs.
   - **Floor 4:** Sunlit Wetherill Bridge **Large Conference Room (`4100`)** with 14 armrest swivel chairs, framed aluminum whiteboard w/ marker tray mounted cleanly on solid East plaster wall, & oak lectern; **5 Organic Faculty Offices (`4103 A–E`)**; **Science IT (`4182/4184`)** server racks; and 11 research labs.
   - **Floor 5:** West Instrument Room (`5120`), Emeritus Offices (`5184/5186`), and 11 top-floor research chemistry labs (all equipped with double-sided black-epoxy island benches, oak drawers, 2-tier reagent racks, amber/blue glassware flasks, gooseneck lab sinks, 4-legged chrome stools, illuminated vented fume hoods with sliding glass sashes & ceiling exhaust ducts, and yellow/blue chemical safety cabinets).
3. **100% Native Architectural Lighting:** All 14 `r03` interior & cutaway renders were rendered using ONLY the asset's built-in invisible-to-camera area lights + outdoor daylight sky (zero injected review fill lights).
