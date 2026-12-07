# Stewart Center: discrepancy checklist (first pass r4 vs evidence)

- **Base:** first-pass r4 asset, SHA-256 `a10c5e28e0e90f83352e871c3deda5a747198d2398969f4491c756cf95a72b9a`, graded 8.0 in the first pass.
- **Evidence:** ids refer to `audit/stewart_center/second_pass/reference_index.json`.
- **Status:** each item says how the second pass resolves it, with the revision that does so filled in when it is built.

## Exterior

| # | First pass | Evidence | Resolution in the second pass |
| --- | --- | --- | --- |
| E1 | The Loeb Playhouse block and the fly tower sit at the NE of the building | pmu_plan_first, lidar2017, pced_stew_clean, ea_1323: the Loeb is at the NW (X −74.15..−38.8, Y 7.2..37.25), with the fly tower east of it (X −38.8..−24.5) | Rebuild the Loeb block and fly tower at the NW; the existing Loeb interior moves with them |
| E2 | Fly loft at 22.5 m | lidar2017: fly tower roof at 23.3–23.6 m | Fly tower top at 23.5 m with coping and mast (manifest Z max becomes about 23.6; listed in TODO_handoff) |
| E3 | Hovde-style columned portico on the south face | ea_1332, ea_1328, ea_1348: no portico. The south front is a brick wall with limestone-framed bays, two entrance pavilions, a cornice and a tile hip band | Remove the portico; build the south front bay by bay |
| E4 | Flat roof at about 16.4 m over the whole building | lidar2017, esri, ea_1348, pced_stew_clean: red-orange tile hip bands about 4 m deep from the 13.0 eave up to the 16.0 deck on the main block, south wing and Loeb; flat 9.5 m roofs over the West Foyer, west wing and Fowler; scene shop 9.5; north strip 5.0; penthouse 20–21; NE wings with ridges at 16.5–17 | Hipped frustum roofs over a membrane deck (light) and the Loeb ballast deck (grey); the low roofs; penthouse; NE wing hips |
| E5 | Invented north curtain wall, canopy and benches | No evidence of a curtain wall; the north side is the Loeb, scene shop and service strip (esri, lidar2017) | Remove them. North openings are estimated (service and dock doors, a few windows) and labelled as estimates |
| E6 | Invented east portal | pmu_plan_first, esri, lidar2017: a small east vestibule bump at X 60.1–64.3 with an at-grade landing and steps | Replace with the vestibule, a door, steps and rails |
| E7 | South window counts and forms wrong | ea_1332, ea_1348: Fowler block blank with 4 pilasters; SW pavilion 3 tall bays plus 3 upper windows; main section 8 bays (tall 4-light window, dark spandrel, 3-light upper window); SE pavilion 3 tall bays with the entrance; east section 3 bays plus 3 upper | Build exactly that schedule (dossier §4) |
| E8 | West entrance generic | ea_1324, pced_stew_clean, ea_1330/1331: 3 tall limestone-framed bays (4×3 glazing grid, grille band, doors with sidelights), wide 6-riser stair with handrails, cheek walls with lamp pylons, pier windows (3 S, 2 N) | Build the three bays, the stair, the rails, the pylons and the pier windows |
| E9 | Loeb west face generic | ea_1323, pced_stew_clean: 6 small square windows high up, string course about 8.0, glazed lobby entrance about 10 m wide with canopy | Build them |
| E10 | West wing with windows | ea_1327, ea_1338, pced_stew_clean: blank brick with a relief panel | Blank brick wall with coping, base and a relief panel at Y about −38 |
| E11 | Main block west wall above the foyer roof not modelled | ea_1335, pced_stew_clean: third-floor windows | 5 three-light windows at 9.8–11.4 (the count is an estimate) |
| E12 | PMU walkway extends beyond the footprint ring | Footprint ring (lidar2017, esri): the walkway is not part of Stewart Center | Remove; nothing outside the manifest bounds |
| E13 | Bike racks inside the asset | Site furniture, not the building | Remove |
| E14 | Materials: generic brick and stone | pced_stew_clean, ea_lib_774: red-brown brick in running bond, warm pale limestone, red-orange tile, dark bronze frames | New procedural brick, tile, limestone, bronze and glass materials |

## Interior

| # | First pass | Evidence | Resolution in the second pass |
| --- | --- | --- | --- |
| I1 | Loeb interior placed at the NE with the stage to the north | pmu_plan_first, conv_loeb_seating_map: the house is at the NW with the stage to the east | Move the whole Loeb interior (seats, balcony, ceiling, proscenium, curtain, stage, lights) to the NW with the stage facing east, refitted to the real 29 m house width |
| I2 | Loeb seat count and layout | conv_loeb_seating_map: about 1,011 seats, 3 blocks with 2 aisles, curved rows, single balcony | Re-layout to orchestra and balcony rows, reusing the first-pass seat objects (shared seat meshes) |
| I3 | Fowler Hall missing | pced_fowler_IMG_0953, conv_fowler_seating_map: 388 seats, 20 straight rows, centre aisle, stage to the west, pink plaster, maroon ceiling | Add Fowler Hall in the SW (X −71..−43.7, Y −48..−32.7) |
| I4 | Welcome Center at the north | pmu_plan_first, pt_welcome_*: Boilermaker Station Welcome Center is in the SE (X 38.5..60.4, Y −47..−34.5) | Move the Welcome objects (desk, screens, lanterns) to the SE |
| I5 | N–S concourse | pmu_plan_first, ea_1344/1345: the main corridor runs E–W (Y −32.2..−27.6) | Refit the concourse to the E–W corridor with terrazzo, marble wainscot and an acoustic ceiling |
| I6 | Ringel Gallery as a rectangle | pmu_plan_first: diamond-shaped gallery | Move it into the diamond (centre about (−36.6, −22.7)) |
| I7 | HSSE Library roughly right | pmu_plan_first: X −57.4..4.0, Y −27..7.1, with an oval rotunda | Keep, raise to the first-floor level, clear the rotunda, add the rotunda ring |
| I8 | Interior floors at about 0.5 m | Exterior sills and entrance steps, ea_1946: first floor about +1.1 | Raise every first-floor interior to +1.1; slabs at +5.2 and +9.0 where floors exist; none across the tall windows or the double-height pavilion halls |
| I9 | No West Foyer, Admissions, Team Store, South lobby, Theatre, upper floors or NE block interior | pmu_plan_first / second / third, ea_1350/1352, wa_* | Add simple but evidence-based rooms, finishes and furniture (estimates labelled in interior_layout.md) |
| I10 | Below-grade levels | pmu_plan_ground, pmu_plan_basement | Not modelled because of the render-harness ground rule; documented in interior_layout.md |
