# Hampton Hall of Civil Engineering (HAMP) interior audit

**Grade: 3/10.** The outline and wing shapes match the plans well. Inside, most rooms are missing, four floors stand in for a building with basements and a fourth floor, and large rooms are put where the plans show something else.

Audit only. Nothing in the model was changed.

## Sources and method

Model: `modular/buildings/hampton_hall_of_civil_engineering_hamp_9715f0e.blend` on master, cut with Blender at z = 1.6, 5.6, 9.6 and 13.4 and turned about 50.7 degrees to match the plan orientation.

Blueprint: `research/second_pass/buildings/hampton_hall_of_civil_engineering/references/MSKTD_HAMP_existing_floor_plans_pp124-132.pdf` (existing plans, sub-basement to fifth floor, colour coded, not dimensioned). Ground to third floor were compared side by side.

Accuracy: a quick pass by visual comparison, not a registered overlay. Floors are paired bottom up (model z 1.6 = ground floor, which has the curved entrance lobby). Room numbers are not legible at the resolution used and are not cited. The `references/*.svg` sheet was not used.

Severity: S1 = missing or invented structure that breaks the floor. S2 = wrong or missing room, circulation or structure. S3 = wrong detail.

## Whole building

1. **S1. No sub-basement or basement.** The plans show both, the basement covering most of the footprint. Model: nothing below ground.
2. **S1. No fourth floor.** The plans show a full fourth floor in the west block and east wing. Model: interior floors stop at the third floor. The fifth floor (small, mostly roof) is also absent.
3. **S1. Office and lab subdivision mostly missing.** Every plan floor has dozens of small offices and labs along double-loaded corridors. Model: each wing has only a handful of long walls and large boxes.
4. **S2. Same generic layout repeated.** The model's west-block and east-wing walls are nearly identical from floor to floor, while the plans differ clearly between floors (for example the office ring on ground, first and third).
5. **S2. Restrooms.** Plan: two restroom groups on each floor, centre-west and east. Model: restroom tile in one stack only (centre-west).

## Ground floor

6. **S1. West office ring missing.** Plan: a ring of small offices round a central core of offices at the west end. Model: a few large rooms.
7. **S1. Central classrooms missing.** Plan: a block of four classrooms behind the main entrance corridor. Model: that area is largely open.
8. **S1. North research lab cluster missing.** Plan: a large connected lab area north of the classrooms. Model: a few free lines and posts, no matching rooms.
9. **S1. Lecture seating in the wrong place.** Model: rows of seats in the south part, just east of the main entrance. Plan: offices, mechanical and service rooms there.
10. **S2. Corridors incomplete.** The long south corridor that links the west block to the east wing is not formed by walls in the model.

## First to third floors

11. **S1. West block.** Plan: corridor loops lined with small offices, and labs in the core. Model: long walls only, with no room-by-room layout.
12. **S1. Central south range empty.** Plan: classrooms, labs and offices along the corridor between the west block and east wing. Model: almost no walls (second floor has two large rooms).
13. **S2. East wing.** Plan: large labs and classrooms on second and third, each different. Model: a thin centre corridor with a few equal cross walls, and the south half of the wing mostly blank.

## What is roughly right

- Footprint, wing shapes, the curved ground-floor entrance and orientation.
- The main corridors of the west block and east wing run in about the right direction.
- One restroom stack.
- Stair flights exist at several corners.

## Not verified

- Exact stair and elevator positions and flight geometry, door positions, finishes and furniture.
- Floors above the third and below ground were not compared room by room because the model has nothing there.

## Suggested rebuild order

1. Add basement and fourth floor shells.
2. Build corridors from each floor's own plan.
3. Add rooms per floor, starting with ground.
4. Move the lecture seating and add the east restrooms.
