# Grissom Hall (`massing_grissom_hall_01fd0e0`) — Second Pass Revision `r05` Changelog

- **Asset**: `modular/buildings/massing_grissom_hall_01fd0e0.blend`
- **SHA-256**: `45f03ad6783cdeadcc6f8ed73f6214129adedd34bfa5d4200986cae0ce8b6a0a`
- **Reopen Verification**: `audit/massing_grissom_hall_01fd0e0/second_pass/revision_r05/reopen_verification.json` (`129` objects: `63` meshes, `65` invisible native Cycles area lights, `1` identity root empty; `0` leaked objects, `0` visible lights, `0` cameras, `0` unpacked images).

## Cumulative Fixes Since `review_r03` (`r04` + `r05` self-QA polish)

### Exterior (`EXT-1`, `EXT-2`)
1. **`EXT-1` — 1906 South Facade Round-Arched Limestone Portal & 4 Limestone-Capped Brick Pilasters**:
   - Replaced flat South doorway lintel behind the 4 paired stone columns with an 18-segment semicircular limestone archivolt arch (`R_in = 1.15 m`, `R_out = 1.52 m`, springline `Z = 2.45 m`), molded impost blocks, spandrel corner infills, and stepped carved keystone.
   - Added 4 projecting limestone-capped red-brick pilasters (`u = 0.68, 8.38, 30.92, 38.62`, dividing South into `1 + 3 + 1` bays per `pbuildings_292/293/275.jpg`), matching SW/SE return pilasters, limestone pedestal bases, and twin bronze rainwater downspouts (`u = 9.16, 30.14`).
2. **`EXT-2` — Window Solar Roller Shades, Furnished 1F East Colonnade Flank & Detailed Flat Annex Roofs**:
   - Added translucent woven white upper solar roller shades (`GRIS_Roller_Shade`) with brushed-aluminum hem bars behind the top transom of all non-frosted tall 1F/2F windows.
   - Furnished 1F SE Lobby & East Colonnade flank (`u = 28..37.5, v = 15.5..25.8`) with bistro study tables & chairs, cobalt lounge grouping, potted plants, and architectural pier/header framing around the multilingual `"Welcome"` wall.
   - Upgraded `GRIS_Flat_Membrane` to procedural speckled gravel-ballast + micro-bump; added galvanized rooftop HVAC RTUs with dark louver grilles, fan curbs, supply ducts on sleepers, white aluminum roof access hatch & drains on Mid-West Annex; exhaust fan & drain on West Entry Pavilion; detailed louvered metallic air-handler penthouse, exhaust stack & duct on North Annex.

### Interior (`INT-1`, `INT-2`, `INT-3`, `INT-4` + `r05` self-QA zero-clipping polish)
3. **`INT-1` (CRITICAL) — GRIS 103 Continuous Curved Tablet-Arm Supports & Black/Oak Rolling AV Cart**:
   - Rebuilt `add_node_chair()` using `add_rod()` continuous tubular aluminum swing-arm rods bolted from under-seat hub -> swept elbow -> under-tablet dark-steel mounting plate (zero floating tablet desks).
   - Replaced plain beige box podium in GRIS 103 with the authentic matte-black rolling AV instructor cart on 4 rubber casters, warm oak corner trim rails, horizontal oak louver slats, monitor, folding oak side flip shelf, articulated white overhead ELMO document camera, plus wall-mounted white classroom speaker & black wall phone (`msktd_project-pug-4.jpg`).
4. **`INT-2` — Birch Corridor Doors, Alcove LEDs, 2F Open-Web Steel Trusses, 3F North End Windows & Corridor Ducts/Pendants/Frosted Glass**:
   - Added closed warm birch corridor doors with recessed vertical vision-glass slits, brushed-stainless bottom kickplates & lever handles across 1F/2F/3F classrooms, conference rooms, labs & restrooms.
   - Added twin recessed linear LED bars inside the 1F navy-blue Collaboration Alcove ceiling bulkhead (`pug-7.jpg`).
   - Replaced 2F Grad Hub ceiling with white exposed structural deck + diagonal Warren-web (`\/\/\/\/`) open-web steel bar joists + longitudinal white sprinkler/bridging pipes (`pug-2.jpg`).
   - Opened the North end of the 3F Faculty Corridor with the real triple oak-trimmed window (`u = 27.05..30.15`), exposed historic brick apron & white fin-tube baseboard radiator (`pug-3.jpg`), plus exposed white rectangular HVAC supply duct, side diffusers, sprinkler pipes, 7 smooth 24-segment white cylindrical drum pendant lights & recessed lime-soffit downlights.
   - Upgraded `add_glass_front(frosted_band=True)` to split clear/frosted/clear glazing cleanly (zero coplanar overlap) with brushed-aluminum Room Number plaques across all 14 3F offices, 4 2F NW offices, 2F Teaming Room, 2F NHanCE Lab & 1F Work Café Huddle Room.
5. **`INT-3` — Signature Spaces & Rich Office Furnishings**:
   - **1F Student Excellence Center**: Smoothed circular white ceiling ring to 72 segments with 12 recessed round downlights; switched to parallel linear E–W white acoustic baffles (`pug-f.jpg`); upgraded `GRIS_Mosaic_Column` tile contrast + dark charcoal plinths + white square capitals; smoothed curved study bar to 24 segments with 6 chartreuse/lime ergonomic drafting stools (`-36°..+52°`, 100% clear of the SE mosaic column); richly furnished both 1F Glass Advising Suites (lime walls, oak shelving + books, maple credenzas, framed wall art, potted plants, advisor + guest chairs); added brushed-aluminum center power trough & 6 smooth plum stools to maple high-top bar.
   - **2F GRIS 225 Oval Conference Room**: Authentic neat rows of slim black-bound Purdue IE dissertations (`GRIS_Book_Dissertations`), framed awards, lathed maple vessels, vertical slotted aluminum shelf standards & central drywall pilaster; smoothed 64-segment oval maple table with recessed power grommets, triangular Polycom console & West-wall side credenza (`pug-5.jpg`).
   - **3F Faculty Offices & 2F NW Offices**: Mounted desks, gray fabric tackboards, 4 vertical slotted shelf standards, 2-tier honey-maple shelving + enclosed maple upper binder flipper cabinets, books, 3-drawer maple pedestals, monitors, Cisco phones & guest chairs on South-facing teal walls (`vy1`, with freestanding desk clear of North window in Northmost Office #7) so all Room 331 furnishings read clearly through the frosted-band sliding glass looking North down the corridor (`pug-3.jpg`).
6. **`INT-4` + `r05` Self-QA Zero-Clipping Polish**:
   - Crisp linear striated architectural carpet tile (`_make_striated_carpet`).
   - Smoothed all swivel chairs, Node chairs & bar stools to 16–24 segments; fixed `add_swivel_chair()` rear spine bracket strictly below `z_seat` and behind the seat rim (eliminating the tiny rear seat-rim notch caught in `r04` self-QA).
   - Populated every floor zone across `plan_01..03`: 1F Work Café kitchenette counter & upper cabinets relocated cleanly to solid North-East stair-shaft drywall (`u = 31.40..36.20`, zero window overlap!), Work Café NW frosted-glass Huddle Room aligned cleanly to the solid North brick pier (`u = 24.55`, between Windows 1 & 2) with `inset_in_end=0.0` eliminating the vertical brick seam; 1F SE Lobby; 2F Central Grad Hub, NW offices & NHanCE Lab; 3F South Lobby reception, waiting lounge & East overlook study area.
   - Frosted privacy glass on all courtyard-facing Men's & Women's restroom windows + soap dispensers, paper-towel/waste receptacles & hand dryers in all 6 restrooms.
