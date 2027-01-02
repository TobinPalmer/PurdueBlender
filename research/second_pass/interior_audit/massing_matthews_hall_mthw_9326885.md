# Matthews Hall (massing_matthews_hall_mthw_9326885) interior audit

**Grade: 6.5/10, level 2 only.** Level 2 follows the blueprint closely: auditorium MTHW 210, the corridor, the east rooms and the south stair. The big failure is the north stair, which is on the wrong side of the corridor. Levels 1 and 3 have no blueprint and are not graded.

Audit only. Nothing in the model was changed.

## Sources and method

Model: `modular/buildings/massing_matthews_hall_mthw_9326885.blend` on master, cut with Blender at z = 2.0, 6.4 (level 2) and 11.0.

Blueprint: `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/references/Matthews_Hall_floor_plan_2024_01.pdf` (Purdue Road School 2024 session map, level 2 only, not dimensioned). It is drawn with north at the bottom, so it was turned 180 degrees and scaled to the model's 23.7 m by 56.3 m main block. Expect about 1 m of error. Coordinates below are metres east (X) and north (Y) of the main block's south-west corner.

Severity: S1 = missing or invented structure that breaks the floor. S2 = wrong or missing room, circulation or structure. S3 = wrong detail. S4 = minor.

## Level 2 findings

1. **S1. North stair on the wrong side.** Blueprint: the stair at the north end is in the north-east corner (about X 14.4 to 23.7, Y 52 to 56), with doors to the corridor. Model: the stair is in the north-west corner (about X 7 to 10, Y 49 to 52), and the north-east corner is an ordinary room. Level 1 has the same stair position, so it is wrong there too.
2. **S2. Elevator about 3 m too far east.** Blueprint: about X 4.3 to 7.4, Y 19.5 to 21.8. Model: about X 7.7 to 10.3.
3. **S3. West side has an inner wall and second narrow passage** (about X 7.4, Y 28 to 56) that the blueprint does not show. The blueprint draws rooms 214 to 229 as one block, so this may be invented detail; it cannot be confirmed either way.
4. **S3. North-east exterior stair is a closed box.** Blueprint: an open stair with treads beside MTHW 210. Model: a plain projection with no visible treads in the level 2 cut.
5. **S4. East stair screen.** Blueprint: a bank of four door leaves between the corridor and the main east stair. Model: a broken wall line with openings; the door bank is not reproduced in the cut.

## What matches

- MTHW 210: position, width, depth and the south entrance from the corridor.
- Central corridor: position and width.
- Rooms 201, 207, 209 and 231: positions and dividing walls.
- Rooms 202 to 206 block.
- Main east stair and south stair positions.

## Not verifiable

- Levels 1 and 3, basement and attic: no blueprint. The building's `interior_layout.md` says most of their partitions are estimates.
- Interior of rooms 214 to 229, MTHW 210 seating and stage, restrooms, finishes, furniture and stair flight geometry: the blueprint does not show them.

## Suggested fix order

1. Move the north stair to the north-east corner on all levels.
2. Move the elevator west.
3. Check the west-side partitions against a better source before keeping them.
4. Find level 1 and level 3 plans before grading or detailing those floors.
