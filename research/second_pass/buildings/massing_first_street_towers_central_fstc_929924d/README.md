# First Street Towers, Central (FSTC) — Second-Pass Research Dossier

- **Asset ID:** `massing_first_street_towers_central_fstc_929924d`
- **Building Name:** First Street Towers, Central (`BLDG_ABBR: FSTC`)
- **Address:** 1250 First Street, West Lafayette, IN 47906 (Purdue University Residential Village)
- **Architect / Opened:** RATIO Architects (RATIO Design), opened July 2009 — LEED Gold collegiate residence hall
- **Scene / Collection / Root:** `Building_massing_first_street_towers_central_fstc_929924d` / `Asset_massing_first_street_towers_central_fstc_929924d` / `AssetRoot_massing_first_street_towers_central_fstc_929924d`
- **Coordinate System:** Identity transform in Purdue campus world space (`ORIGIN_LAT=40.4274, ORIGIN_LON=-86.9137`), matching exact 136-vertex Purdue ArcGIS `BuildingShapesZip4` **FID 664** footprint (`1,484.93 m²`, `74.28 m E–W × 37.21 m N–S`).
- **Baseline Backup:** `audit/massing_first_street_towers_central_fstc_929924d/second_pass/baseline/baseline.blend`

---

## 1. Verified Geospatial & Dimensional Measurements

### 1.1 Exact GIS FID 664 Footprint
- **World XY Bounds (Baseline):** `X = [-958.692, -883.960]` (`74.73 m`), `Y = [-289.771, -252.028]` (`37.74 m`), `Z = [0.00, 24.68]` (`24.68 m`).
- **Principal Wall Alignment:** Orthogonally aligned at `THETA = -0.103320°` from East (`+U` = East, `+V` = North) with local construction origin `OX = -958.504041, OY = -289.443527`:
  - **U Extent:** `0.000 m .. 74.278 m` (mirror-symmetric around `u_mid = 37.139 m`).
  - **V Extent:** `0.000 m .. 37.212 m` (South First Street front at `v = 0.000 m`; North Courtyard wings to `v = 37.212 m`).
- **Footprint Architectural Zones (Exact GIS Decomposition):**
  1. **South Central Community Pavilion (`u = 31.06..43.22`, `v = 0.205..3.86`):** `12.16 m` wide projecting South entry & central lounge volume with 4 masonry piers (`1.08 m` wide) framing 3 recessed `2.75 m`-wide full-height dark-bronze curtain-wall bays (`v = 0.492`).
  2. **Flanking South Entrance Forecourts (`u = 23.53..31.06` & `u = 43.22..50.75`, `v = 3.86`):** Two `7.53 m`-wide recessed south facades flanking the entrance pavilion.
  3. **SW & SE South Wing Projections (`u = 13.07..23.53` & `u = 50.75..61.20`, `v = 0.00..3.86`):** `10.46 m`-wide wing ends with signature `0.305 m` recessed `3.76 m` central glazing bays between `3.35 m` corner brick piers.
  4. **Central Core Spine (`u = 13.07..61.20`, `v = 3.86..19.99`) + North Vertical Core Projection (`u = 30.58..43.70`, `v = 19.99..21.77`):** Houses the Ground Floor community hub, twin passenger elevators, and twin enclosed fire stairwells rising through all 6 floors to the rooftop penthouse.
  5. **SW & SE Corner Glazed Student Lounge Bays (`u = 9.44..13.07` & `u = 61.20..64.83`, `v = 12.85..16.56`):** `3.63 m × 3.71 m` stepped corner glazed bays bridging the central core to the West and East residential wings.
  6. **West & East Residential Wings (`u = 0.00..17.57` & `u = 56.71..74.28`, `v = 16.49..26.95`) + NW & NE North Wings (`u = 7.11..17.57` & `u = 56.71..67.17`, `v = 26.95..37.21`):** `10.46 m`-wide double-loaded residential wings with `~4.15 m` vertical brick reveal pilasters demarcating single-occupancy student suite bays, and `0.305 m` recessed central end-wall glazing bays.

### 1.2 Vertical Architecture & Story Datums (`Z = 0.00 .. 24.68 m`)
- **Grade / Foundation Base:** `Z = 0.00 m` (Indiana limestone plinth & water table `0.00..1.15 m`).
- **Floor 1 (Ground Floor Community Center & Lobby):** `Z_FLR = 0.16 m`, `Z_CLG = 3.96 m` (`3.80 m` clear height; slab `3.96..4.26 m`).
- **Floors 2–6 (5 Upper Single-Occupancy Residential Levels):** `3.50 m` floor-to-floor (`3.20 m` clear ceiling + `0.30 m` structural slab/plenum):
  - **F2:** `4.26 .. 7.46 m` | **F3:** `7.76 .. 10.96 m` | **F4:** `11.26 .. 14.46 m` | **F5:** `14.76 .. 17.96 m` | **F6:** `18.26 .. 21.46 m`.
- **Flat Membrane Roof & Stepped Parapet:** Charcoal EPDM roof deck at `Z = 21.82 m`; stepped Purdue brick parapet with dark-bronze roof-side counterflashing & Indiana limestone coping at `Z = 23.00 m` (rising to `Z = 23.60 m` over the South Central Pavilion & corner vertical accents).
- **Central Rooftop Elevator & Mechanical Penthouse:** Over the North-Central Core (`u = 29.0..45.3`, `v = 13.5..21.4`), rising cleanly to `Z = 24.68 m` (exact baseline height match!) with louvered mechanical intake vents, flanking rooftop AHUs/RTUs with fans, shrouds & supply/return ductwork, roof access hatch, and roof drains.

---

## 2. Verified Exterior Architecture & Material Palette

- **Style:** Contemporary Collegiate Modernism (RATIO Architects, 2009) harmonizing with Purdue University's traditional campus vernacular.
- **Materials (100% Portable Procedural PBR, Neutral Daylight Calibrated):**
  - **Purdue Red-Brown Running-Bond Brick:** Variegated multi-tone red-brown brick with recessed mortar joints and crisp wall-aligned metric UVs.
  - **Indiana Buff Limestone:** Base plinth (`0.00..1.15 m`), horizontal belt courses at F2 sill/floor line and F6 cornice, continuous window sills & lintel bands, South entrance portal surrounds, and stepped parapet coping stones.
  - **Dark-Bronze Anodized Aluminum Curtain Wall & Frames:** Mullions, transoms, recessed single-room window frames, spandrel trim, main entrance canopy fascia, and roof-side parapet counterflashing.
  - **Clear Architectural Glazing:** Subtle exterior sky Fresnel reflection with 95% shadow ray transmission so finished furnished interior rooms and lounges are clearly visible from outside (zero opaque or blocked glazing).
  - **Main Entrance Signage & Canopy:** Gently arched dark-bronze & limestone cantilevered entrance canopy (`v = -0.30..0.49`) over the double automatic glass vestibule doors, surmounted by smooth beveled 3D brushed-gold/champagne mesh lettering **`FIRST STREET TOWERS`** and **`CENTRAL`** mounted cleanly on the limestone frieze.

---

## 3. Complete 6-Floor Interior Program (100% Native Cycles Illumination)

All inward-facing exterior walls and window jambs/reveals are lined with clean warm-ivory interior drywall & trim directly on the structural wall faces (**zero exposed exterior brick indoors**). Physical acoustic ceiling grids with recessed LED troffers and modern architectural pendants are paired strictly with invisible native Cycles `AREA` lights (`visible_camera = visible_glossy = visible_transmission = False`).

### 3.1 Ground Floor (F1 — First Street Towers Community Center Hub)
- **Grand Main Lobby, Reception Front Desk & Mailroom (`u = 31.4..42.9`, `v = 0.5..13.8`):** Glazed entrance vestibule, curved oak & limestone front reception desk with monitors and staff seating, recessed wooden pigeonhole mailroom cubbies & parcel rack, lounge seating, ceramic planters, and framed wall art.
- **Fireside Community Lounge (`u = 13.4..31.0`, `v = 0.35..11.4`):** Modern Indiana limestone fireplace hearth with warm glowing embers & mantel, cushioned collegiate sofas, coffee tables on legs, open-front filled oak bookcases, ceramic planters, and sunlit window study tables.
- **Multipurpose Meeting & Study Room (`u = 43.2..60.9`, `v = 0.35..11.4`):** Modular walnut conference tables, upholstered seating, presentation podium, wall-mounted whiteboard & 85" display screen, bookshelves, and wood-slat acoustic paneling.
- **Community Kitchen & Cafe Counter (`u = 9.8..24.0`, `v = 13.8..19.65`):** Glazed West corner cafe dining area + full U-shaped kitchen with seamed oak cabinets & brushed steel pulls, quartz counter, recessed stainless sink & gooseneck faucet, stainless refrigerator, range/hood, and central prep island.
- **Music Practice Rooms (`u = 24.0..30.8`, `v = 13.8..19.65`):** Acoustic vision-glass doors, primary room with gloss-black upright piano (keys, pedals, music rack & bench) and acoustic wall panels; secondary ensemble/keyboard room.
- **ADA Public Restrooms (`u = 43.5..52.0`, `v = 13.8..19.65`):** Men's & Women's restrooms with subway tile walls, speckled mosaic tile floors, quartz vanities strictly clear of door swing with recessed porcelain undermount sinks & arched chrome faucets, framed mirrors, hinged stall partitions & doors with latches and chrome ADA grab bars, and sculpted porcelain toilets.
- **Fitness Studio & Ground-Floor Laundry (`u = 52.0..64.5`, `v = 13.8..19.65`):** Commercial front-load stainless washers/dryers & folding counters; sunlit East corner fitness room with rubber flooring, treadmills, stationary bikes, weight bench & wall mirror.
- **West & East Wing F1 Spaces:** Computer/Print Study Lab (West Wing), Student Game/Rec Lounge (East Wing), and Ground-Floor ADA Single Suites (NW & NE North Wings).
- **Central Elevator Lobby & Enclosed Fire Stairwells (`u = 30.8..43.5`, `v = 13.8..21.4`):** Twin brushed-stainless passenger elevators flanked by West & East continuous steel-stringer fire stairwells with framed vision-glass fire doors and guardrails on all open edges.

### 3.2 Upper Floors (Floors 2–6 — Residential Suites & Glazed Floor Lounges)
- **Central Glazed Floor Study Lounge (`u = 31.4..42.9`, `v = 0.5..11.2`):** Overlooking First Street through the 3-bay curtain wall, furnished with cushioned sofas, study tables, kitchenette counter, glass railing overlook, and warm pendant lighting.
- **West & East Corner Glazed Study Lounges (`u = 9.8..13.2` & `u = 61.1..64.5`, `v = 13.2..16.2`):** Sunlit glazed study alcoves at the wing junctions.
- **Double-Loaded Residential Corridors:** Carpeted corridors with crisp baseboards, acoustic ceiling tiles, recessed LED troffers, and framed student suite entry doors featuring **side lever handles on BOTH sides** and **flush brushed-brass room number plates**.
- **Furnished Single-Occupancy Student Suites with Private En-Suite Bathrooms:** Lining all residential wing facades so **every single exterior window opens directly into a furnished student bedroom or glazed lounge** — each suite includes a Twin XL oak bed with crisp bedding & Purdue gold/charcoal accents, oak desk with 5-star caster chair & stand monitor, seamed oak wardrobe with pulls, plus a private en-suite bathroom (vanity with recessed sink & chrome faucet, mirror, sculpted porcelain toilet, and tiled walk-in shower).
- **Floor Laundry Room (`u = 26.5..30.8`, `v = 13.8..19.65`):** Commercial front-load washers/dryers and folding counter on every upper floor.

---

## 4. Sources & Verification References
1. **Purdue University GIS BuildingShapesZip4 (FID 664):** Official surveyed 136-vertex structural footprint preserved verbatim from `baseline.blend` (`1,484.93 m²`, `X=[-958.692, -883.960]`, `Y=[-289.771, -252.028]`, `Z=[0.0, 24.68]`).
2. **Purdue University Residences — First Street Towers:** Official hall profile documenting 1250 First St address, single-occupancy rooms (`9'8" × 13'9"`) with private attached bathrooms, floor lounges/kitchenettes, central lobby/front desk/mailroom, community kitchen, music practice rooms, and multipurpose rooms (`housing.purdue.edu`).
3. **RATIO Architects (RATIO Design) Project Profile (Opened July 2009):** Architectural design record for Purdue First Street Towers — modern Purdue red-brown brick + Indiana limestone base/spandrels/copings + projecting glazed corner/central student lounges + LEED Gold collegiate residence design.
4. **Purdue Emergency Preparedness — FST (`1250 First Street`):** Building identity and address verification.
