# Electrical Engineering / Brown Family Hall (BHEE) — Second-Pass Revision Log (`r01` -> `r03`)

## Baseline Defects Corrected
- Baseline `electrical_engineering.blend` (SHA-256 `535ff224bd0105389a2fea01c5542e219d48716ad6089b173a42efbe0a7b4612`) placed the main triple entrance portal & `ELECTRICAL ENGINEERING` inscription on the **wrong side** (SE end of Duncan Annex instead of the NE Northwestern Avenue frontage), extruded `FID 109` (Building Equipment curved SW canopy) into an erroneous 18 m 4-story brick wing, used a flat roof across the entire footprint instead of hipped red clay tile roofs & U-shaped upper massing, and omitted the 3-arch connector, Duncan High Voltage Laboratory facade, EE 129 auditorium, and upper-floor walkable interiors.

## `r01` Initial Full Exterior + Multi-Floor Interior Rebuild
- Rebuilt from verified GIS footprint `FID 292` (67.90 m × 55.30 m main block + 11.80 m connector + 18.44 m × 37.39 m Duncan Annex) and `FID 109` (curved SW connector concrete canopy/terrace) in building-aligned `(u, v, z)` coordinates (`-50.80°` / `+39.20°`), preserving exact collection `Asset_electrical_engineering`, scene `Building_electrical_engineering`, `AssetRoot_electrical_engineering`, and local bounds.
- Built true punched-opening masonry walls (zero boolean artifacts, translucent Fresnel glass opening directly into lit interiors):
  - **NE Main Street Facade (19 bays: 8 + 3 + 8)**: 3 limestone portals D1–D3 with steps/handrails/lamp posts/brick plaza, raised `MAX W AND MAILEEN BROWN FAMILY HALL`, lowered central C1–C3 stair windows with brick panels above, 7-bay incised `ELECTRICAL ENGINEERING` limestone entablature transitioning to brick frieze at flanks, 2×3 main & 2×2 attic windows, top louvers on bays +2/+3, projecting brick piers with stone capitals, limestone water table, deep bracketed eaves.
  - **SE Main Flank (8 exposed bays + 4 attic bays over connector)**: projecting piers, stone bands, top louver on bay 3, copper corner downspouts.
  - **NW Main Flank (14 bays + 2nd-floor enclosed glazed skybridge stub toward ME)**.
  - **SW Campus Facades**: 4-bay SE & NW wing ends (SE blind 1st-floor panels + projecting brick dock; NW ground accessible entry), 2-story SW lab bar + 3 projecting 1-story `Elec Support` alcoves, courtyard lightwell walls, and 2-story center EE 129 auditorium shell.
  - **3-Arch Connector & FID 109 Canopy**: NE face with 3 semicircular limestone arches + keystones, wall lanterns, 3 tall 2×4 upper windows; SW face with 4 tall glazing bays above curved precast concrete `FID 109` canopy with metal railing & brick piers.
  - **Duncan High Voltage Laboratory Annex**: SE face with incised `DUNCAN HIGH VOLTAGE LABORATORY`, classical pedimented limestone portal, double-sided stairs, 6 pilasters, central upper window + 2 huge 2-story glazing bays; NW glazing slot; NE & SW 4-pilaster brick bays + SW service door.
- Built complete walkable 4-story Main Block + Connector + 3-level Duncan Annex interior strictly aligned to floor datums (`Z = 0.00, 3.50, 7.75, 11.70 m`; Duncan `0.00, 4.10, 8.25 m`) and punched window openings: grand terrazzo staircase & Alumni Wall, double-height curved tiered EE 129 Lecture Hall, 1F gold-origami ceiling & teal-wall teaming lounge, ground green-wall collaboration lounge, SW renovated ECE instructional labs (benches, oscilloscopes, dual monitors, magenta/navy columns, white ducts, linear LEDs), 3-arch connector lobby, Duncan EE 170 classroom & 2-story overlook atrium, elevators, and secondary stairs.

## `r02` Exterior & Interior Architectural Refinement
- Fixed semicircular arch spandrel sweep sign on the 3-arch connector so all 3 arches are 100% open crystal-clear glass openings.
- Moved raised `MAX W AND MAILEEN BROWN FAMILY HALL` signage proud of projecting brick piers (`+0.155 m`) and widened incised `ELECTRICAL ENGINEERING` across the full 7-bay stone frieze.
- Replaced 3 overlapping wing roofs with a **unified U-shaped hipped red clay tile roof**: continuous peaked hipped ridge along the NE bar mitering cleanly into NW & SE flat-well hipped wings (100% match to `aerial_world_imagery.png`), deepened heritage Purdue red-brown brick and clay tile shaders.
- Added sloped wrought-iron stair handrails, vertical pickets & aligned dark spandrel rails on Duncan SE; anchored SE rooftop guardrail with stanchions; opened the 4-story Grand Terrazzo Stairwell vertically through all ceilings; added cross-partitions, tiled Ground restrooms, corridor study booths, and denser room furniture across NW, SE, 2nd & 3rd floors.

## `r03` Zero-Collision Interior Polish (Current Reviewed Asset)
- **Asset SHA-256**: `e636fa078705a7e19abd303936321691ef8fd666357a212025b3082bfc2d7ae4` (363 mesh objects, zero external unpacked dependencies).
- Shifted ECE lab magenta & navy structural columns onto the open aisle line (`v = -12.50 m`) eliminating column/bench intersection.
- Replaced solid vestibule walls inside the 3-arch connector center arch with a true framed black-aluminum + clear glass storefront vestibule and glazed double doors with push-bars (`msktd_2019_01.jpg`).
- Hollowed out the 1st-floor corridor historical display case niche so oak shelves, gold trophies, and ECE equipment show through the front glass.
- Recessed 1st-floor corridor study booths cleanly into the brick courtyard wall alcove (`v = 21.55–22.65 m`), keeping the entire 67 m corridor center unobstructed.
- Grounded all blue lounge armchairs in the Connector Lobby and Duncan 2nd-floor Atrium Overlook with 4 dark-metal legs and armrests.
