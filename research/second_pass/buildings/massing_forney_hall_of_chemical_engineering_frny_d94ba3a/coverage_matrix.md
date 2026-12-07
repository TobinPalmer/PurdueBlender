# Forney Hall (FRNY): coverage matrix

- **Building id:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`.
- **Source IDs:** refer to `audit/<id>/second_pass/reference_index.json`.
- **Viewpoints:** camera positions are in [viewpoint_log.json](viewpoint_log.json).
- **Cell values:**
  - **F** = frontal or near-frontal view
  - **O** = oblique view (the feature is readable)
  - **P** = partial, distant or masked
  - **A** = aerial or plan only
  - **M** = measured data (GIS / LiDAR)
  - **T** = text only
  - **–** = not shown

## 1. Exterior faces × sources

| Face / feature | F01 | F02 | P01 | P02 | A425 | A427 | A246 | D07 / ESRI | GIS / LIDAR | Coverage verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SW facade (17 bays, pavilion, portal) | O | – | O | O | O | P | – | A | M | **Strong:** four photos from both ends, bays counted three times |
| Main portal and medallion (SW bay 9) | O | – | P | P | P | – | – | – | – | **Good:** F01 is the close reference |
| S corner | O | P | O | – | O | O | – | A | M | **Strong** |
| SE facade (15 bays) | P | F | O | – | P | F | – | A | M | **Strong:** A427 frontal; F02 near-frontal (centre bays) |
| SE entrance and glass-block stair windows (bay 8) | – | F | P | – | – | O | – | – | – | **Good:** F02 / D03 close |
| NE end of the SE wing (5 bays) | – | – | – | – | – | – | P | A | M | **Weak:** low-confidence A246 interpretation |
| Head block, NW face | – | – | – | P (W corner only) | – | – | – | A | M | **Weak:** footprint and height only |
| Head block, NE face (light-well notch) | – | – | – | – | – | – | – | A | M | **None** (footprint only) |
| SW-wing courtyard face (now inside the atrium) | – | – | – | – | – | – | P? | A | M | **None for openings** (estimate) |
| 1939 hipped roofs, gutters, hip caps | O | P | O | O | O | O | – | A | M | **Strong** (pitch and ridges from LiDAR; colour from aerial) |
| SE-wing flat decks and rooftop units | – | – | – | – | – | – | – | A | M | **Aerial + LiDAR only** |
| Henson Atrium skylight | – | – | – | – | – | – | – | A | M | **Aerial + LiDAR only** (pitch estimated) |
| Addition E face (x′ 55.51) and set-back (53.5) | – | – | – | – | – | – | – | A | M | **Massing only**; openings estimated |
| Crescent (arc block) | – | – | – | – | – | – | – | A | M | **Massing only** |
| Addition NW face (y′ 62.35) and N tip | – | – | – | – | – | – | – | A | M | **Massing only** |
| Addition penthouses, plenum, stacks | P | – | – | O | – | – | – | A | M | **Good for form and height** (P02 louvred penthouse, F01 stacks); louvre pattern estimated |
| Addition roofs (white membrane) | – | – | – | – | – | – | – | A | M | **Aerial + LiDAR** |

**Reading:** every face of the 1939 street elevations (SW, S corner, SE) and their roofs is covered by several independent photos. The hidden NE and NW faces and the addition facades are known only in plan and height. Their openings are labelled estimates in README sections 4.2 and 5.

## 2. Interior spaces × sources

| Space / element | CAMPUSDB | T02 / T03 / DOSSIER0 | I01 | I02 | I03 | D07 / LIDAR | Exterior rows | Coverage verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Floor count and levels (B, G, 1, 2, 3) | T (room numbers) | – | – | – | – | – | D (window rows and bands) | **Good:** levels derived from the facade |
| Henson Atrium (location, height, skylight) | T | T (multi-level balconies) | – | – | T (the 2023 dedication was held in the atrium) | A, M | – | **Good for existence and location**; detailed geometry and skylight form estimated |
| G lobby research display (white hexagon tiles, nine banners, gold band, "P" outline, title and subtitle), wood benches on steel frames | – | – | – | – | O (wording verified) | – | – | **Feature evidence** (I03). Placed in the ceilinged ground-floor extension of the atrium, because I03 shows a ceiling about 3 m up (estimate) |
| Cream panel wall with a gold and black hexagon cluster and an orange pier | – | – | O | – | – | – | – | **Feature evidence** (I01). Placed on the atrium's NW end wall (estimate) |
| Atrium Clock (SE end wall), bubble-cap column | T | – | – | – | – | – | – | **Text evidence**; positions estimated |
| G140 auditorium (200 seats) | T | T | – | – | – | – | – | **Programme only**; plan estimated |
| G014 unit operations lab | T | – | – | – | – | – | – | **Name only**; form and position estimated |
| G124 / G125 classrooms, G111 / G118 labs | T | – | – | – | – | – | – | **Name only** |
| Corridors (finishes) | – | – | – | O | O (ceiling) | – | – | **Finish evidence** (purple lower wall, white pinboard, suspended acoustic ceiling); corridor lines estimated |
| SE stair | – | – | – | – | – | – | D (glass-block stair windows, F02/D03) | **Position from the exterior** |
| Other stairs | – | – | – | – | – | – | – | **None** (estimate) |
| Level 1–3 offices, labs, conference rooms | T | – | – | – | – | – | – | **Programme only** |
| B level | T | – | – | – | – | – | – | Below grade; **not modelled** (interior_layout section 2) |
| Public floor plans / evacuation plans | – | – | – | – | – | – | – | **None found** (README gap register) |
