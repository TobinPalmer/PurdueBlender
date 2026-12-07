# Grissom Hall (`massing_grissom_hall_01fd0e0`) — Second Pass Revision `r04` Changelog

- **Asset**: `modular/buildings/massing_grissom_hall_01fd0e0.blend`
- **SHA-256**: `2109e2a082c829327cdbe449ae7532c8db78fc6828014cdf54cc2ed8e44912eb`
- **Reopen Verification**: `audit/massing_grissom_hall_01fd0e0/second_pass/revision_r04/reopen_verification.json` (`129` objects: `63` meshes, `65` invisible native Cycles area lights, `1` root empty; `0` leaked objects, `0` visible lights, `0` cameras, `0` unpacked images).

## Fixes Addressing Every `@verifier-1` Finding from `review_r03`

### Exterior
1. **`EXT-1` — 1906 South Facade Round-Arched Limestone Portal & 4 Limestone-Capped Brick Pilasters**:
   - Replaced flat South doorway lintel behind the four paired stone columns with an 18-segment semicircular limestone archivolt arch (`R_in = 1.15 m`, `R_out = 1.52 m`, springline `Z = 2.45 m`), molded impost blocks, spandrel corner infills, and projecting carved keystone.
   - Added 4 projecting limestone-capped red-brick pilasters (`u = 0.68, 8.38, 30.92, 38.62`, dividing the 1906 South elevation into `1 + 3 + 1` bays per `pbuildings_292/293/275.jpg`), matching SW/SE return pilasters, limestone pedestal bases, and twin bronze vertical downspouts (`u = 9.16, 30.14`).
2. **`EXT-2` — Window Solar Roller Shades, Furnished 1F East Colonnade Flank & Detailed Flat Annex Roofs**:
   - Added translucent woven white upper solar roller shades (`GRIS_Roller_Shade`) with brushed-aluminum hem bars behind the top transom of all non-frosted tall 1F/2F windows.
   - Populated the 1F SE Lobby & East Colonnade flank (`u = 28..37.5, v = 15.5..25.8`) with bistro study tables & chairs, cobalt lounge grouping, potted plants, and integrated the multilingual `"Welcome"` wall cleanly between white architectural piers and soffit header (`u = 22.6..27.6, v = 19.45..19.85`).
   - Upgraded `GRIS_Flat_Membrane` to procedural speckled gravel-ballast with micro-bump; added realistic galvanized rooftop HVAC RTUs with dark louver grilles, fan curbs, supply ducts on sleepers, white aluminum roof access hatch & roof drains on Mid-West Annex; exhaust mushroom fan & drain on West Entry Pavilion; detailed louvered metallic air-handler penthouse, exhaust stack & duct on North Annex.

### Interior
3. **`INT-1` (CRITICAL) — GRIS 103 Continuous Curved Tablet-Arm Supports & Black/Oak Rolling AV Cart**:
   - Rebuilt `add_node_chair()` using `add_rod()` continuous arbitrary-axis tubular aluminum swing-arm rods running from under-seat hub -> swept elbow -> bolted under-tablet dark-steel mounting plate (zero floating tablet desks).
   - Replaced plain beige box podium in GRIS 103 with the authentic matte-black rolling AV instructor cart on 4 rubber casters, warm oak vertical corner trim rails, horizontal oak louver slats, monitor, folding oak side flip shelf, articulated white overhead ELMO document camera, plus wall-mounted white classroom speaker & black wall phone (`msktd_project-pug-4.jpg`).
4. **`INT-2` — Birch Corridor Doors, Alcove LEDs, 2F Open-Web Steel Trusses, 3F North End Windows & Corridor Ducts/Pendants/Frosted Glass**:
   - Upgraded `add_int_wall()` to build closed warm birch corridor door leaves with recessed vertical vision-glass slits, brushed-stainless bottom kickplates, and lever handles on 1F/2F/3F classrooms, conference rooms, labs, and restrooms.
   - Added twin recessed linear LED strips inside the 1F navy-blue Collaboration Alcove ceiling bulkhead (`msktd_project-pug-7.jpg`).
   - Replaced 2F Grad Hub ACT ceiling & ladders with white exposed structural deck, diagonal Warren-web (`\/\/\/\/`) open-web steel bar joists, and longitudinal white sprinkler/bridging pipes (`msktd_project-pug-2.jpg`).
   - Rebuilt the 3F North exterior wall (`u = 18.03..39.38`, `dado_f3=True`) opening the 3F Faculty Corridor North end with the real triple oak-trimmed window (`u = 27.05..30.15`), exposed historic red-brick apron (`Z_FL_3..11.62`), and white fin-tube baseboard radiator (`msktd_project-pug-3.jpg`).
   - Added exposed white rectangular HVAC supply duct, side diffusers, hanger rods, white sprinkler pipes, and 7 smooth 24-segment white cylindrical drum pendant lights down the 3F corridor ceiling, plus recessed downlights in the twin lime-green soffits.
   - Upgraded `add_glass_front(frosted_band=True)` to split clear/frosted/clear glazing cleanly (zero coplanar overlap) with brushed-aluminum Room Number plaques across all 14 3F offices, 4 2F NW offices, 2F Teaming Room, 2F NHanCE Lab, and 1F Work Café Huddle Room.
5. **`INT-3` — Signature Spaces & Rich Office Furnishings**:
   - **1F Student Excellence Center**: Smoothed circular white ceiling ring to 72 segments with 12 recessed round soffit downlights; replaced radial baffles with parallel linear E–W white acoustic baffles (`pug-f.jpg`); upgraded `GRIS_Mosaic_Column` to richer cobalt/emerald/lime tile contrast with dark charcoal plinths and white square capitals; smoothed curved study bar to 24 segments with lower `1.24 m` privacy lip, 6 chartreuse/lime ergonomic drafting stools on its outer arc & power grommets; richly furnished both 1F Glass Advising Suites (lime walls, oak shelving + books, maple credenzas, framed wall art, potted plants, advisor + guest chairs); added dark brushed-aluminum center power trough and 6 smooth plum stools to maple high-top bar.
   - **2F GRIS 225 Oval Conference Room**: Replaced chunky blocks with neat rows of slim black-bound Purdue IE dissertations (`GRIS_Book_Dissertations`), framed engineering awards, lathed maple display vessels, vertical slotted aluminum shelf standards & central drywall pilaster; smoothed oval table to 64 segments with recessed power grommets, sculpted triangular Polycom conference phone, and warm oak/maple West-wall side credenza (`pug-5.jpg`).
   - **3F Faculty Offices**: Mounted desks, gray fabric tackboards, 4 vertical slotted shelf standards, 2-tier honey-maple wall shelving with enclosed upper maple binder flipper cabinet, books, under-desk 3-drawer maple cushion-top pedestals, monitors, Cisco phones, and guest chairs on each office's South-facing teal wall (`vy1`, with freestanding L-desk clear of North window in Office #7) so all Room 331 furnishings read clearly through the frosted-band sliding glass looking North down the corridor (`pug-3.jpg`). Applied same orientation to 2F NW offices.
6. **`INT-4` — Striated Carpet Tile, Silky-Smooth Chairs, Populated Floor Zones & Frosted Restrooms**:
   - Upgraded architectural carpet to crisp linear striated carpet tile (`_make_striated_carpet`).
   - Smoothed all swivel chairs, Node chairs, and bar/drafting stools to 16–24 segments.
   - Populated every formerly bare zone across `plan_01..03`: 1F GRIS 102 Work Café coffee/kitchenette counter (cabinets, white counter, sink, dual-carafe brewer) + enclosed frosted-glass Huddle Room with wall TV & round table + 4 round study tables; 1F SE Lobby lounge & bistro tables; 2F Central Grad Hub round study tables, mobile whiteboard & SE overlook lounge; 2F NW offices & Mid-West NHanCE Lab (6 dual-monitor benches + telemetry rack); 3F South Lobby wraparound reception desk, credenza, waiting lounge & East overlook study area.
   - Added frosted privacy glass to all courtyard-facing Men's & Women's restroom windows plus stainless soap dispensers, recessed paper-towel/waste receptacles, and electric hand dryers in all 6 restrooms.
   - Added 3 invisible native Cycles area lights (`F1_SE_Lobby`, `F1_WorkCafe_Huddle`, `F2_GradHub_W`) -> 65 native area lights total.
