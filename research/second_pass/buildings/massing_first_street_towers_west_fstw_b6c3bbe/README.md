# R188 First Street Towers, West (FSTW) — Second-Pass Architectural Research Dossier

- **Building ID:** `massing_first_street_towers_west_fstw_b6c3bbe`
- **Building Name:** First Street Towers, West (`First Street Towers, Western` in Purdue GIS)
- **Abbreviation:** `FSTW` (alt `RSHW`)
- **Street Address:** 1270 1st Street, West Lafayette, IN 47906-4239 (complex mailing address 1250 First Street)
- **Architect / Year Completed:** RATIO Architects (now RATIO Design); opened August 2009 ($52M three-tower residential complex: FSTW, FSTC, FSTE)
- **Owner:** Tobin Mac (Building Upgrade)
- **Asset File:** `modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend`
- **Scene / Export Collection:** `Building_massing_first_street_towers_west_fstw_b6c3bbe` / `Asset_massing_first_street_towers_west_fstw_b6c3bbe`
- **Coordinate System:** Campus local meters (`ORIGIN_LAT = 40.4274`, `ORIGIN_LON = -86.9137`), preserving exact identity world-space coordinates from Purdue GIS `FID 858`.

---

## 1. Identity, Footprint & Geodetic Verification

1. **Purdue GIS `BuildingShapesZip4` (`FID 858`, preserved in baseline `.blend`):**
   - `BLDG_ABBR = "FSTW"`, `BUILDING_N = "First Street Towers, Western"`, `ADDRESS = "1270 1st Street"`, `NUM_LEVELS = 6`.
   - Exact projected world bounds: `X = [-1004.9240, -967.6313]` m (`37.293 m` E–W), `Y = [-316.7076, -242.3680]` m (`74.340 m` N–S), footprint area `~1,302 m²`.
   - **Exact Local Coordinate Frame (verified from the 68-vertex FID 858 wall ring):**
     - Spine center: `CX = -990.226 m`, `CY = -279.525 m`, campus grid rotation `THETA = -0.1024°` (`-0.001787 rad`), matching the FSTC/FSTE complex axis.
     - **Asymmetric H-plan (exact E–W mirror twin of FSTE `FID 651` within `<= 12 mm`):**
       - Central N–S Spine: `u = -5.36 .. +5.36 m` (`10.72 m` wide)
       - **Deeper East Wings (NE & SE, facing FSTC Courtyard):** extend East to `u = +22.54 m` (`17.18 m` projection east of spine; `v = +19.59..+30.05 m` and `v = -30.05..-19.59 m`, `10.46 m` wide)
       - **Shorter West Wings (NW & SW, facing MacArthur Drive):** extend West to `u = -14.65 m` (`9.29 m` projection west of spine; `v = +13.61..+24.08 m` and `v = -24.08..-13.61 m`, `10.47 m` wide)
       - **Eastward-Shifted North & South Terminal Wings:** `u = +1.83 .. +12.29 m` (`10.46 m` wide), projecting North/South to `v = ±37.16 m`
       - **Stepped NW & SW Junctions:** `u = -1.80 .. +1.83 m`, `v = ±27.71 m`
       - **Twin Central Faceted Bow Towers:** `v = -6.58 .. +6.58 m` (`13.16 m` span), projecting East to `u = +7.57 m` (East Courtyard primary portal) and West to `u = -7.59 m` (West MacArthur Dr secondary portal).
2. **OpenStreetMap Cross-Check (`audit/.../sources/osm_fstw_context.json`):**
   - `way 283274997`: `name="First Street Towers, West (FSTW)"`, `addr:housenumber="1270"`, `addr:street="First Street"`, `building="dormitory"`.
   - Confirms `MacArthur Drive` (`way 1315532365`) immediately West, `1st Street` immediately North, and concrete courtyard walkways radiating from both East and West facades.
3. **Esri World Imagery (`esri_z19_fstw_aerial.jpg` & `esri_z18_fst_complex_aerial.jpg`):**
   - Directly confirms the exact asymmetric H-plan, the mirror symmetry between FSTW (west) and FSTE (east) flanking FSTC (center), all 6 wing-end pitched gables + central E–W cross-gable, pale Indiana limestone raking copings, dark charcoal-slate roofs, curved concrete walkways in both East and West courtyards, and surrounding street trees/hedges.

---

## 2. Height, Floor Datums & Roof Geometry

- **Ground Datum (`Z = 0.00 m`):** Grade sits at `Z = 0.00 m`; warm Indiana limestone plinth base spans `Z = 0.00 .. 0.55 m`; finished 1F slab at `Z = 0.35 m` (stepped slightly above exterior walkways with ADA-flush threshold ramps at portals).
- **6 Full Stories (`NUM_LEVELS = 6`, source-verified; story heights photo-calibrated estimates):**
  - **Level 1 (Ground Floor / Lobby, Amenities & Ground Suites):** `Z = 0.35 .. 3.85 m` (`3.50 m` floor-to-floor, `3.30 m` clear to suspended acoustic ceiling at `Z = 3.65 m`).
  - **Levels 2–6 (5 Upper Residential Living Cluster Floors):** `3.15 m` floor-to-floor (`FLOOR_Z = [3.85, 7.00, 10.15, 13.30, 16.45]`, `CLG_Z = [6.80, 9.95, 13.10, 16.25, 19.40]`, `2.95 m` clear ceiling height).
  - **Eave Limestone Cornice:** `Z = 19.35 .. 19.65 m` (`Z_EAVE = 19.60 m`).
- **Analytical Intersecting Pitched Slate Roof (`ROOF_SLOPE = 0.673`, `~33.9°` pitch):**
  - Wing ridges (`10.46 m` span): `Z_RIDGE_W = 23.12 m`.
  - Spine ridge (`10.72 m` span): `Z_RIDGE_S = 23.21 m`.
  - Central E–W cross-gable ridge over the twin faceted limestone bows: `Z_RIDGE_C = 23.38 m` (gable coping apex `~23.95 m`, matching complex proportions and Esri shadow geometry).
  - All 6 wing-end brick gables + 2 central bow brick gables feature twin horizontal limestone bands, pale limestone raking copings, and narrow centered vertical limestone-framed gable slit windows.

---

## 3. Facade, Window & Material Schedule (Per-Elevation Summary)

All material colors and architectural profiles are calibrated directly against `purdue_fst_hero_exterior.jpg`, `purdue_fst_2009_uns_ext.jpg`, and `esri_z19_fstw_aerial.jpg`:
- **Primary Masonry:** Variegated Purdue russet-red / warm red-brown running-bond brick (`~203 × 57 mm` modular courses) with warm light-gray mortar and subtle brick-to-brick color variation.
- **Trim & Accent Stone:** Warm cream-buff Indiana limestone — raised ground plinth, 1F/2F stringcourse cornice band, full-height Floors 2–6 faceted bow cladding with carved cantilevered corbel soffit sealing cleanly to the 1F cornice ledge, 4-sided picture-frame window surrounds (projecting sill, jambs, lintel), 5-story stacked vertical bay window ribbons on all 6 wing ends, gable horizontal bands, and raking gable copings.
- **Roofing & Rainwater Goods:** Charcoal-slate architectural shingles with crisp ridge/valley intersections, dark-bronze eave fascia, and dark-bronze vertical corner rainwater downspouts.
- **Windows & Glazing:** Cream-white aluminum divided-light frames/mullions (2×2 residential double-hung / casement appearance; multi-pane tall ribbons on faceted bows & 5-story wing-end bays). Single-sheet outward-normal glazing with realistic cool sky Fresnel reflection from exterior and crystal-clear unobstructed daylight views from interior (frosted privacy glazing on 1F ADA restroom exterior windows).
- **Entrances & Signage:**
  - **East Courtyard Primary Entry Portal (`u = +5.36`, `v = 0`, facing FSTC):** Brick-and-limestone segmental arched entry portal, recessed dark-bronze anodized aluminum glazed double doors + sidelights + transoms, crisp bronze-and-gold header plaque (`FIRST STREET TOWERS — WEST TOWER • 1270 FIRST STREET`) mounted above the arch, and an architectural bronze dedication wall plaque (`PURDUE UNIVERSITY RESIDENCES — FIRST STREET TOWERS WEST — 1270 FIRST STREET • WEST LAFAYETTE, INDIANA`).
  - **West Street Entry Portal (`u = -5.36`, `v = 0`, facing MacArthur Drive):** Matching segmental arched brick-and-limestone entry portal with recessed bronze glazed double doors, transom, and secondary header plaque.
- **Per-Elevation Opening Rhythm:**
  - **East Courtyard Spine (`u = +5.36`, `v = -19.59..+19.59`):** Central faceted limestone bow (`v = -6.58..+6.58`) with twin angled 2-column glazing bays (Floors 2–6) above the 1F segmental-arched portal; flanked north and south by 1 narrow bay beside the bow + 3 regular window bays + 1 corner utility/stair bay per floor (6 stories).
  - **East Courtyard Wing Inner Faces (NE `v = +19.59`, SE `v = -19.59`, `17.18 m` length):** 5 evenly spaced vertical window columns across Floors 1–6 (matching sunlit window rhythm visible in `esri_z19_fstw_aerial.jpg` and room module spacing `~3.05 m`).
  - **East Wing Terminal Gables (NE & SE `u = +22.54`):** Centered 5-story stacked limestone bay ribbon flanked by single punched residential windows on Floors 1–6, topped by triangular brick gable with twin limestone bands, limestone raking coping, and vertical slit window.
  - **North & South Terminal Gables (`v = ±37.16`):** Centered 5-story stacked limestone bay ribbon flanked by residential windows, brick gable with limestone bands, raking coping, and gable slit.
  - **West Courtyard Spine (`u = -5.36`, `v = -13.61..+13.61`):** Matching faceted limestone bow (`v = -6.58..+6.58`) above the West segmental-arched portal, flanked by 2 punched window columns on each side.
  - **West Wing Inner & Terminal Faces (NW & SW `u = -14.65`, `9.29 m` projection):** 2–3 punched window columns along courtyard returns; 5-story stacked limestone bay ribbons + brick gables on West terminal ends (`u = -14.65`).
- **Courtyard Hardscape & Landscape (within FSTW footprint bounds):**
  - **East Courtyard (`u = +5.36..+22.54`, `v = -19.59..+19.59`):** Concrete entry plaza + Y-fork/radial walkways approaching the East portal, low limestone-curbed central planter with evergreen shrubs, lush multi-frond evergreen foundation hedges along courtyard walls, 4 multi-pitch deciduous courtyard trees with mulch rings centered cleanly in the lawn quadrants well clear of walkways, dark-bronze pedestrian bollards, and cantilevered dark-bronze courtyard pole lamps.
  - **West Courtyard (`u = -14.65..-5.36`, `v = -13.61..+13.61`):** Concrete entry apron approaching MacArthur Drive, flanking lawn panels, evergreen foundation hedges, and pedestrian bollards/lamps.

---

## 4. Explicit Evidence Gaps & Uncertainties

1. **As-Built CAD Drawings:** Tower-specific as-built CAD elevations and floor plans for FSTW are not publicly published by Purdue Physical Facilities or RATIO Design; upper-floor window schedules on north/west elevations are synthesized from `esri_z19_fstw_aerial.jpg`, exact `FID 858` room-module geometry, and complex-level Purdue exterior photographs (`purdue_fst_hero_exterior.jpg`, `purdue_fst_2009_uns_ext.jpg`).
2. **Absolute Heights:** `NUM_LEVELS = 6` is verified in Purdue GIS `FID 858`; floor-to-floor heights (`3.50 m` 1F, `3.15 m` 2F–6F, `19.60 m` eave, `23.38 m` central ridge) are photo-calibrated estimates matching the verified complex geometry (`FSTE` / `FSTC`).
3. **Interior Program Placement:** Exact 1F amenity room assignments (Reception Lobby, Titan Club Lounge, Community Kitchenette, Activity/Computer Room, Music Practice Suite, Resident Laundry, Dual ADA Restrooms) and 2F–6F 22-suite cluster layouts are evidence-grounded architectural reconstructions derived from Purdue University Residences official room specs (`9'-8" × 13'-9"`), `purdue_fst_single_room_layout.svg`, and `purdue_fst_2009_uns_open.jpg`.
