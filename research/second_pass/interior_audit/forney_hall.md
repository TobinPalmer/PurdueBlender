# Forney Hall of Chemical Engineering (FRNY): interior plan audit

**Plan fidelity: 2.8/10 (fail), medium confidence on room-level detail.** The L-shaped shell, the atrium's position and the main corridors are right. The auditorium is on the wrong level, the two-story teaching lab is in the wrong wing, the basement is missing, and most room layouts do not match any floor. This rates agreement with the plans, not the project's strict grade. No model edits were made.

Reviewed January 1, 2027. Asset: `modular/buildings/forney_hall_of_chemical_engineering_frny_d94ba3a.blend`, Git LFS SHA-256 `86145f7d0272633fab148bea2cfece951174799c083cdea0baf2237dbd595944`, opened read-only. Horizontal mesh sections (rotated 50.5 degrees to plan orientation) were compared by eye with the sheets; no dimensioned overlay. Blender 5.0.1 warned that the file was saved by a newer version.

## Evidence and scope

- **A:** Purdue Engineering evacuation sheets "Updated: Fall 2010", basement, ground and first floor, in the repo under `research/second_pass/buildings/forney_hall_of_chemical_engineering_frny_d94ba3a/references/`.
- **B:** Third-party rehosted Purdue drawings, basement and floors 1-3 (file dates 2016-17), and 4-5 (2008-09). Unlicensed, read-only, not in the repo, no images attached. File dates do not prove a drawing revision.
- **C:** [Purdue Building Emergency Plan](https://www.purdue.edu/operations/emergency-preparedness/frny/), revised 04/02/2026: original 1938 section with a two-story teaching lab; 2005 addition with a 200+ seat lecture hall spanning basement and ground.
- **D:** [East wing renovation approval](https://engineering.purdue.edu/ChE/news/2014/forney-east-wing-renovation-approved), occupancy planned September 2016.

Scope: basement, ground, floors 1-3. Floors 4-5 are attic and mechanical, not scored. Room layout inside the renovated east wing has the least certainty. The critical findings below rest on A and C and do not depend on it.

## Discrepancies

| Severity | Where | Plan shows | Saved model has |
|---|---|---|---|
| Critical | Auditorium G140 (A, B, C) | Spans basement and ground. Rows fill the curved north-east bay at ground and step down to a basement floor. | Sits entirely at ground level and above (schematic volume 0.15 to 7.05 m), just inboard of the curve, with no basement bowl. The curved bay is treated as a separate foyer. The old dossier calls the grade-level placement intentional, but the plans and emergency plan show a two-level hall. |
| Critical | Teaching lab G014 (A, C) | Two-story lab at the far end of the original east wing, with its upper level and stair on floor 1 (1006/1013). | Lab rig and double-height space are in the 2005 addition. The real east-wing location is filled with ordinary small rooms. |
| Critical | Basement (A, B, C) | Full occupied level: auditorium floor, lounge suite B134/B142, classroom B124, restrooms, labs under the 1938 wings. | Not modeled (lowest mesh 0.00 m). Intentional under the project's below-grade render rule, still a real gap. Needs a policy decision before the fix sweep. |
| Critical | Floor 1-3 addition (A, B) | Large research labs, a row of perimeter offices and an interior office block, served by east-west corridors. | A dense grid of small rooms, with corridors running north-south where the plans run east-west. Lab and office zones do not correspond. |
| Major | Ground floor addition (A) | Curved-tier room G124, labs G111/G135, restrooms and elevators around the lobby. | Large plain rectangles; G124's tiers and the service core are missing. |
| Major | Floor 1 street wing (A, B) | 1060 office suite, large rooms 1043 and 1033 beside the main entrance stair. | Uniform small offices. |
| Major | Floors 2-3 wings (B) | Mixed suites (2060, 2043, 2037; 3059, 3062, 3053) and varied lab sizes. | Same repeated office bay on every floor. |
| Major | Stairs (A, B) | Enclosed stairs at the main entrance (1S01), street wing (1S03), by the elevators (1S05), and two in the addition. | Flights at the two street-side corners where the plan has no stair; the main entrance, street-wing, elevator-side and one addition stair were not found. East-wing and north addition stairs roughly match. |
| Major | Elevators and restrooms (A, B) | One elevator in the east wing, two by the atrium, restroom pairs on each floor. | No identifiable elevator or restroom objects or enclosures. |

## What matches

L-shaped exterior and curved bay, atrium between the street wing and addition, east-wing and street-wing corridors, and the east-wing middle stair.

## Limits

Visual comparison only. No current survey. Furniture, lab equipment, doors and code matters were not graded. The dossier's statement that no public floor plans exist is out of date.

## Follow-up, January 1, 2027

`modular/buildings/build_forney_hall_of_chemical_engineering_frny_d94ba3a_plan_lower.py` adds the basement (walls from `drive_frny-b.pdf`, five stair flights) and restroom cores on the ground and next two floors. Not re-scored.

Still open: auditorium level, teaching lab wing, floor 1 to 3 partitions, elevator shafts. Basement height (-4.3 m) is an estimate, auditorium tiers and curved walls are not modeled, and the ground slab is not opened above the new stairs.
