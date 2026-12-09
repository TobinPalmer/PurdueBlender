# R163 First Street Towers, East (FSTE) — Second-Pass Architectural Research Dossier

- **Building ID:** `massing_first_street_towers_east_fste_c9b22d3`
- **Building Name:** First Street Towers, East (`First Street Towers Eastern` in Purdue GIS)
- **Abbreviation:** `FSTE` (alt `RSHE`)
- **Street Address:** 1230 1st Street, West Lafayette, IN 47906-4239 (complex mailing address 1250 First Street)
- **Architect / Year Opened:** RATIO Architects; opened August 2009 ($52M complex across East, Central, and West towers)
- **Owner:** Tobin
- **Asset File:** `modular/buildings/massing_first_street_towers_east_fste_c9b22d3.blend`
- **Scene / Export Collection:** `Building_massing_first_street_towers_east_fste_c9b22d3` / `Asset_massing_first_street_towers_east_fste_c9b22d3`
- **Coordinate System:** Campus local meters (`ORIGIN_LAT = 40.4274`, `ORIGIN_LON = -86.9137`), preserving exact GIS FID 651 world placement.

---

## 1. Verified Primary Sources

1. **Purdue University GIS BuildingShapesZip4 (`FID=651`)**
   - Local snapshot: `audit/first_street_towers_east/sources/purdue_buildingshapeszip4_fste_fid651_2026-10-26.geojson`
   - Verified attributes: `BLDG_ABBR="FSTE"`, `OTHER_ABBR="RSHE"`, `BUILDING_N="First Street Towers Eastern"`, `ADDRESS="1230 1st Street"`, `NUM_LEVELS=6`, `CountOfFLO=6`, `Extrution=52`.
   - Projected campus footprint bounds: `X = [-875.1398, -837.8526]` m (`37.29 m` E–W), `Y = [-316.9298, -242.5901]` m (`74.34 m` N–S), area `1,302.27 m²` (`523` raw vertices).
   - **Geometry analysis:** Symmetric H-plan with a `10.63 m`-wide central N–S spine (`X = -857.88..-847.25`), four `10.48 m`-deep perpendicular wings (NW, SW, NE, SE), North & South `10.48 m`-wide terminal projections, and **twin central faceted bay/bow projections** (`Y = -286.34..-273.18`, projecting `~2.25 m` on both East and West courtyard faces). Every wing's `~10.50 m` structural width corresponds precisely to a double-loaded corridor (`~2.1 m`) flanked by `13'9"` (`4.19 m`) single rooms.

2. **Official Purdue Exterior & Interior Photographs + Esri Aerial Imagery (Inspected Locally in `audit/massing_first_street_towers_east_fste_c9b22d3/second_pass/sources/`)**
   - `purdue_first_street_towers_2009_exterior.jpg` (Purdue News Service / Andrew Hancock, Aug 2009 — courtyard vocabulary, brick/limestone palette, faceted limestone bow, gables, divided-light windows)
   - `first_street_towers_exterior_official_640x360.jpg` (Purdue University Residences — 5-story wing-end vertical limestone bay ribbons, courtyard pole lamps, bollards, evergreen foundation hedges)
   - `purdue_first_street_towers_openhouse_2009.jpg` (Purdue News Service / Andrew Hancock, Aug 2009 — authentic 1F Front Desk & Entry Lobby: dark speckled terrazzo floor, light-oak & gray-stone tiered reception desk, conical brushed-silver pendant lamps, cream drywall, glazed entry storefront & glowing `EXIT` sign)
   - `esri_z19_fste_aerial.jpg` (Esri World Imagery z19 stitched aerial centered at `40.42488, -86.92380` — confirms exact FSTE asymmetric H-plan: deeper `17.18 m` West wings vs `9.29 m` East wings, westward-shifted North/South terminal wings, twin central faceted limestone bow towers with E–W cross-gable, 6 wing-end pitched charcoal-slate gables with bright pale limestone raking copings, and curved West courtyard concrete walkways + teardrop planter lawn directly approaching the West bow entry portal)
   - **Verified Complex-Level Architectural Vocabulary:**
     - **6 full stories** (slightly taller 1F brick-and-limestone arcade/base + 5 upper residential floors).
     - **Masonry Palette:** Rich Purdue variegated russet-red / warm red-brown running-bond brick with warm-gray mortar, paired with warm cream-buff Indiana limestone trim.
     - **Signature Central Faceted Limestone Bow Tower:** Full-height Floors 2–6 Indiana limestone cladding with twin angled vertical multi-pane window ribbons flanking a central vertical limestone pier, topped by a triangular brick gable with horizontal limestone bands, limestone raking coping, and a narrow vertical centered gable slit window.
     - **Wing-End Gables & Stacked Bay Ribbons:** Terminal wing ends feature steep triangular brick gables with limestone raking copings, twin horizontal limestone stringcourses, and 5-story stacked limestone-framed vertical bay window ribbons centered on the wing ends.
     - **Roofing:** Steep-pitched dark charcoal/slate architectural shingle hip-and-gable roofs (`~32°`) behind the brick gable ends, with dark-bronze corner downspouts.
     - **Window Expression:** Tall rectangular divided-light windows set inside crisp 4-sided pale Indiana limestone picture-frame surrounds (sill, jambs, lintel) with cream-white aluminum frames/mullions and dark sky-reflective glazing.
     - **Ground-Floor Entry & Courtyard:** Brick-and-limestone segmental arched entry portal with recessed bronze glazed double doors, sidelights, metallic lettering (`First Street Towers`), flanking limestone-trimmed loggia piers, concrete entry walkways, low limestone-curbed central planter, lush evergreen foundation hedges, ornamental courtyard trees, and dark-bronze pedestrian bollards & pole lamps.

3. **Purdue University Residences Program & Room Specifications**
   - Local snapshots: `audit/first_street_towers_east/sources/purdue_residence_page_2026-10-26.html` and `sources/purdue_first_street_towers_opening_2009.html`
   - **Verified Program Facts:**
     - Single-occupancy air-conditioned rooms with **en-suite private bathrooms** in every room.
     - Official room dimensions: **`9'-8"` × `13'-9"`** (`2.95 m × 4.19 m`), built-in closet `3'-2"` (`0.97 m`) wide.
     - Room furnishings: Twin-XL bed (`77" × 36"`), Brill-style 3-drawer desk with desktop organizer & study chair, 3-drawer dresser, desk lamp, bookshelf, towel bar, curtains, wastebasket.
     - **Living Cluster Organization (22 rooms per floor cluster):** Carpeted corridors and shared living room with upholstered seating, flat-panel TV, coffee bar/kitchenette (sink with garbage disposal, microwave, 2 per floor), dinette table & chairs, study counter with chairs, shared floor study room, mop-sink room, and elevator.
     - **Building Amenities:** Free resident laundry room in each building, activity room with whiteboards, computer & print station, music practice room, Titan Club residence hall lounge/community kitchen hub.

4. **Street Frontage Reference**
   - `audit/first_street_towers_east/sources/osm_roads_near_fste_2026-10-26.json` (OSM way `5332639`, `1st Street`, `13.27 m` north of FSTE's north facade).

---

## 2. Height & Vertical Datum Strategy

- **Ground Datum:** `Z = 0.00 m` (limestone plinth `0.00..0.55 m`; finished 1F floor slab `Z = 0.35 m`, preserving the original `WALL_BASE = 0.35 m` elevation).
- **6 Stories (`NUM_LEVELS = 6`):**
  - Level 1 (Ground Floor / Public Amenities & Entry Base): `Z = 0.35..3.85 m` (`3.50 m` floor-to-floor, `3.30 m` clear ceiling)
  - Levels 2–6 (5 Upper Residential Cluster Floors): `3.15 m` floor-to-floor (`Z = 3.85, 7.00, 10.15, 13.30, 16.45 m`, top plate `19.60 m`, `2.95 m` clear ceiling)
  - Eave Limestone Cornice: `Z = 19.35..19.70 m`
  - Pitched Dark-Slate Multi-Gable Roof & Brick Gable Parapets: `32°` slope rising to **`Z = 23.25 m`** ridge / `23.55 m` gable coping apex (closely consistent with the complex photo proportions and prior `23.25 m` envelope).
- *Note on uncertainty:* Exact as-built interior CAD plans and East-wing-specific exterior elevations are not publicly published; room-cluster layout, entry placements, and interior finishes are source-guided architectural interpretations consistent with Purdue's official First Street Towers photographs and room specifications.

---

## 3. Second-Pass Upgrade Plan (`r01`)

1. **Exterior Craft:** Replace the flat-box first-pass shell with true punched masonry walls on the exact GIS FID 651 footprint, calibrated Purdue russet-red brick, warm Indiana limestone trim/belt courses/picture-frame window surrounds, full-height twin faceted limestone bow window towers (West & East courtyards), 6 terminal brick gables with limestone copings & stacked vertical bay ribbons, true intersecting pitched dark-slate shingle roof planes, ground-floor arched limestone entry portals & loggia colonnade, dark-bronze downspouts, packed bronze signage, landscaped courtyards with sculpted organic evergreen hedges, ornamental trees, and contemporary campus bollards/pole lights.
2. **Glazing & Optics:** Single-sheet outward-normal exterior glass quads using `Backfacing + LayerWeight(Fresnel) + LightPath(Is Shadow Ray)` for dark cool sky-reflective exteriors and crystal-clear daylight views from inside, with `0` blocked exterior glazing.
3. **Complete 6-Floor Walkable Interior:**
   - **1F:** Grand Central Lobby & Reception Desk, Mailboxes/Package Lockers, Activity/Study Room with Whiteboards & Computer/Print Station, Music Practice Room with Upright Piano, Free Resident Laundry Room (8 washers + 8 dryers + dual folding islands), Titan Club Lounge & Community Kitchenette, Elevator Core, Dual Enclosed Fire Stairwells (Floors 1–6), and 6 ADA/ground single private-bath rooms.
   - **2F–6F:** Full 22-room single-occupancy living clusters per floor (each room with furnished bedroom + tiled en-suite private bathroom), Twin Daylight Cluster Living Rooms & Coffee-Bar Dinettes inside the West & East Faceted Bow Windows, Shared Floor Study Room, Mop-Sink Alcove, and Double-Loaded Carpeted Corridors with engraved bronze room plaques (`201`–`622`) and glowing `EXIT` signs.
4. **Lighting, Portability & Geometry Hygiene:** 100% native invisible Cycles `AREA` lights backed 1:1 by physical ceiling luminaires (`0` bad visible lights), 100% packed TrueType RGBA signage/art/rug textures, `0/0` strict 2D-clipped SAT (`<= 6.0 mm`), and zero stray cameras/lights/fonts in the saved `.blend`.
