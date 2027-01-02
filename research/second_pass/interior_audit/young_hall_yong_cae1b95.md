# Ernest C. Young Hall (YONG): interior audit

**Plan fidelity 3.5/10.** The slab shape, ten floors, both end stair towers, the west elevator position and the idea of perimeter offices are right. The whole service core of the central block is missing (center stair, restroom rooms, double corridor), the ground floor is generic, and floors 2-10 repeat one layout.

Reviewed: 2027-01-01. Grade only, nothing changed.

- Asset: `modular/buildings/young_hall_yong_cae1b95.blend`, SHA-256 `04b7fadc53b207bf2555100e377c4b075f500c9633959e42a5cae8830ea6c12e`.
- Method: horizontal cuts at z = 1.5, 5.4, 13.3 and 21.3 m, plus top views clipped at floors 1, 2, 4, 7 and 10. Opened in Blender 5.0.1 (file was written by a newer version).
- Evidence: third-party copies of Purdue floor drawings (B, 1, 4-10, penthouse). Floors 2-3 were checked against third-party sheets that carry an all-rights-reserved notice; they are for grading only and are not committed or attached.
- Currency: Purdue's emergency plan for YONG (revised 07/10/2026, https://www.purdue.edu/operations/emergency-preparedness/yong/) has no floor plans, but its room directory uses numbers that fit these sheets (for example 101, 105, 170, 409, 448, 455). The basement and floor 1 drawings are old scans with hand edits, so treat their small rooms with caution.

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | Floors 2-10, central block | Two corridors wrapping a service core | One central corridor with rooms straight off it. No core |
| Critical | All floors, center | A third, enclosed stair near the elevator lobby | No center stair. Only the two end towers |
| Critical | Typical floors (4-10) | Four large restroom rooms in the core, plus shower and support rooms | One token bath space by the west elevator area, where the plan has offices |
| High | Floor 1 | Corridor along the east front, office suites at both ends (105 suite, 170s suite), many small rooms, center stair by the lobby | Central corridor with a few large equal rooms |
| High | Central block, floors 2-10 | About 16 offices along each long side (about 4 m wide) | About 8-10 per side, roughly 6-7 m wide |
| High | Floors 2-3 | Their own layouts: end-wing suites and open work areas | Same repeat as the floors above |
| Medium | Floors 4-10, end wings | Room sizes and merged rooms vary floor to floor | Identical on every floor, four rooms per side |
| Medium | End stair towers | One stair filling each tower | Two short runs split by a middle passage |
| Medium | Penthouse | Machine room with stair access and elevator room | Roof massing only |
| Medium | Basement | Full basement floor | Not modeled (same below-ground render limit as other buildings, flag for that sweep) |

## What matches
- Long north-south slab with narrower end wings, and ten above-ground floors.
- North and south end stair towers.
- Elevator bank on the west side of the central block.
- End wings as a single double-loaded corridor, with about the right room count.

## Limits
- Counts and widths are read from scaled sheets and are approximate.
- Stair geometry was not checked riser by riser, and floor heights and furniture were not graded against a source.
- Floors 5, 6, 8 and 9 were compared from the sheets at overview resolution; model cuts were taken at four heights.
