# R206 Fairway Cooperative / Beta Upsilon Chi (`massing_fairway_cooperative_2101b77`) — Second-Pass Research Dossier

## 1. Building Identity & Site Contract
- **Asset ID:** `massing_fairway_cooperative_2101b77`
- **Historical & Current Identity:** Fairway Cooperative House / Beta Upsilon Chi (BYX) Alpha Chi Chapter House ("Fairway House"), originally founded in 1957 (359 Vine St) and constructed at its current site in **2003** for ~60 resident men.
- **Address:** **1320 David Ross Road, West Lafayette, IN 47906**
- **GIS / OSM Provenance:**
  - OSM Way `220568267` (`Fairway Cooperative`, `building:levels=3`, 14 vertices, centroid `40.431913, -86.927047`)
  - Purdue GIS `BuildingShapesZip4` `FID=4` (`BLDG_ABBR=BUC`, `BUILDING_N=Beta Upsilon Chi`, `1320 David Ross Rd`)
- **Campus Coordinate Frame (Preserved Exactly):**
  - Scene: `Building_massing_fairway_cooperative_2101b77`
  - Collection: `Asset_massing_fairway_cooperative_2101b77` (clean single-collection asset with root Empty `AssetRoot_massing_fairway_cooperative_2101b77`, removing the first-pass `Preview_only_context_exclude_from_master` stray cameras/lights/ground!)
  - Local-to-World Transform (exact alignment with OSM Way `220568267`):
    - `ORIGIN = V00 = (-1148.6409, 524.7750, 0.0)`
    - `U_AXIS` (NW -> SE along long axis, `-59.003°`): `(0.514994, -0.857194, 0.0)`
    - `V_AXIS` (SW -> NE across building depth, `+30.997°`): `(0.857194, 0.514994, 0.0)`
    - Exact 14-vertex plan: Main rectangular house `u = 0.00..34.76 m`, `v = 0.00..15.39 m`; SW covered front porch `u = 19.30..32.21, v = -2.44..0.00`; SE covered porch `u = 34.76..36.93, v = 2.51..9.29`; South octagonal corner gazebo `V05..V11` (`u = 32.2..40.7, v = -6.14..2.51`).
  - Note on 2025–2026 Expansion: Groundbreaking for an East addition occurred in Sept 2025 (targeted Fall 2026 completion). Because the campus GIS/OSM polygon (`Way 220568267`, `FID 4`) and current Esri/Google aerials represent the completed **existing 2003 Fairway House** footprint, `revision_r01` faithfully models the existing 2003 3-story house inside the exact 14-vertex footprint boundary with zero footprint protrusion.

## 2. Architectural Character (Verified Across 360° 4K Drone Photography)
- **Masonry & Facade Palette:**
  - **Lower Walkout Ground Level (`Z = 0.00..3.15 m`):** Alternating horizontal cream and warm buff-tan split-face concrete masonry unit (CMU) bands (`fairway1.jpeg`, `construct1.jpeg`).
  - **Main First & Upper Second Floors (`Z = 3.15..9.45 m`):** Warm **golden-tan / ochre-buff running-bond brick** (NOT red brick!) articulated by subtle recessed vertical dark-brown brick accent pilaster strips between window bays, a thin recessed horizontal accent brick belt course, and crisp white continuous cornice soffit/fascia/gutters.
  - **Fenestration:** Crisp white 6-over-6 double-hung residential sash windows with white frames/muntins and stone sills across all 4 elevations; wide 3-pane casement windows and paired white 4-lite French walkout doors on the exposed NW/NE ground walkout level; signature **oval wheel-mullioned oculus window** (dark outer frame + white radiating spoke muntins) illuminating the West stairwell landing (`fairway1.jpeg`, `fairway2.jpeg`).
- **Signature Porches & Octagonal Gazebo:**
  - **SW Covered Front Porch (`u = 19.30..32.21`):** Elevated to Main First Floor level (`Z = 3.15 m`) with stepped concrete entry stairs descending to grade, 6 white square columns on golden-brick masonry pedestals, crisp white picket balustrade, sloped light-silver-gray shingle roof, and a projecting white gabled pediment inscribed **`BYX`** framing the dark double front entry doors with sidelights.
  - **South Octagonal Corner Gazebo Pavilion (`V05..V11`):** Seamlessly attached to both the SW front porch and SE side porch; 8 white square columns on brick piers, white picket railings, outdoor lounge seating, 8-sided hipped light-silver-gray shingle roof, and an **octagonal white louvered cupola** with mini shingle spire roof.
  - **SE Covered Side Porch (`u = 34.76..36.93, v = 2.51..9.29`):** White gabled entry pediment, 3 white square columns on brick piers, white picket railing, and SE parking entry door (`birdseye.jpeg`).
- **Signature Roof Architecture (`Z = 9.45..13.65 m`):**
  - Steep **light-silver-gray architectural shingle hipped roof** (~`32°` pitch).
  - **4 evenly spaced white gabled louvered dormers** on the SW front roof slope (`fairway1.jpeg`, `fairway2.jpeg`).
  - **Tall projecting golden-tan brick chimney** (`u = -0.9..0.0, v = 7.4..9.4, Z = 0.0..12.2 m`) on the NW end wall with banded stone base, stone shield crest plaque, and limestone cap (`construct1.jpeg`, `drawfront.png`).
  - **Recessed NE Rooftop Mechanical Well** (`u = 8.5..24.5, v = 8.8..15.39`): white horizontal clapboard vertical parapet wall featuring prominent dark navy **`BYX`** lettering facing NE, white TPO flat roof deck, white tubular safety guardrail along the NE eave, and **6 detailed commercial HVAC RTU/condenser units** with louvers and ductwork (`construct1.jpeg`, `birdseye.jpeg`, `google_z20_aerial.png`).
