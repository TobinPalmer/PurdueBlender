# University Hall (university_hall) interior audit

**Grade: 4/10.** Level 1 and level 2 have the right skeleton: four corner classrooms, the central commons with its open two-storey void, the elevator and the two west stairs. The ground floor and level 3 are mostly invented or empty, restrooms exist on one floor only and in the wrong place, and the small rooms around the elevator core are missing on every floor.

Audit only. Nothing in the model was changed.

## Sources and method

Model: `modular/buildings/university_hall.blend` on master, cut with Blender at z = 1.4 (ground), 4.0 (level 1), 8.3 (level 2) and 12.6 (level 3), plus vertex checks for stairs, fixtures, furniture and columns.

Plans in `research/second_pass/buildings/university_hall/references/`:
- `University_Hall_evacuation_plan_undated_01..04.jpg`: posted evacuation signs for ground and levels 1 to 3. Taken here as the current layout and used as the main comparison. The photos are undated.
- `university_hall_floor_plans_2022 (2).pdf`: renovation plans dated 2022-09-28, all areas marked as to be renovated. Used as a cross-check only.

Accuracy: the sign photos were compared side by side, not registered to scale. Findings are about which rooms, walls and stairs exist, not about offsets under about 1 m. Directions assume north is up on the plans and in the model; the west stairs and elevator agree with that.

Severity: S1 = missing or invented structure that breaks the floor. S2 = wrong or missing room, circulation or structure. S3 = wrong detail. S4 = minor.

## Ground level

1. **S1. North suite missing.** Sign: suite 029 with offices 029A to 029H, 029J and 029K around a central room. Model: one partial enclosure in an otherwise open wing, with loose desks.
2. **S1. South suite missing.** Sign: suite 001 with offices 001A to 001D along its north side. Model: one partial enclosure and loose desks.
3. **S1. Central east suite missing.** Sign: 037 with 037A to 037E, walled off from the west corridor. Model: open floor with counters and a row of seats.
4. **S1. Restrooms in the wrong place.** Sign: 016, 018 and 020 sit between the west corridor and the central core, south of the elevator, with rooms 021 and 013 against the west windows. Model: toilet stalls and fixtures run along the west wall (x about -15.5 to -11.3, y -5 to 5.6), where 021 and 013 belong.
5. **S2. Rooms 013, 014, 021 and 023 missing or replaced.** No matching room walls.
6. **S2. Corridor GH02 missing.** Sign: a north-south corridor linking the two west stairs past the elevator. Model: no corridor walls.
7. **S2. Vestibules GH03 and GH04 missing.** Sign: double-door vestibules at both east entrances. Model: none.
8. **S2. Hall walls incomplete.** Sign: halls GH01 and GH06 are bounded by thick walls with shafts on the core side. Model: the core-side walls are missing.

## Level 1

What matches: classrooms 101, 107, 127 and 129, the walls between them, commons 113 and the elevator position.

9. **S1. No restroom.** Sign: 119 (with 121) west of the elevator. Model: no fixtures and no enclosing room.
10. **S2. Room 136 missing.** Sign: a small room directly east of the elevator (the 2022 plan labels it a huddle room). Model: open.
11. **S2. Vestibules 1H03 and 1H04 missing** at the east entrances.
12. **S2. Hall wall thickness and shafts missing.** Sign: deep double walls with shafts between halls 1H01/1H06 and commons 113. Model: single thin walls.
13. **S2. West corridor edge at the stairs is wrong.** Sign: stairwells 1S01 and 1S02 are enclosed, with doors. Model: flights stand mostly open to the hall bays with only short wall pieces.

## Level 2

What matches: classrooms 201, 207, 227 and 229, the open void over the commons, rooms 235 and 245, and the elevator.

14. **S1. No restroom.** Sign: 219 (with 221). Model: nothing.
15. **S2. Rooms 213 and 217 missing.** Sign: two enclosed rooms west of the void, reached from a corridor. Model: one undivided strip.
16. **S2. Room 236 missing** east of the elevator.
17. **S2. West corridor missing.** The route between stairs 2S01 and 2S02 has no walls on its west side.
18. **S2. Stair enclosures incomplete**, as on level 1.

## Level 3

This floor does not match. Only rooms 335 and 345 and the elevator are recognisable.

19. **S1. Central suite 337 missing.** Sign: 337 corridor with 337A to 337C on the east windows and 337D to 337F behind it. Model: one long room along the east wall and open floor elsewhere.
20. **S1. West side missing.** Sign: 313, 314, 321 and corridor 3H02. Model: open floor with tables.
21. **S1. No restrooms.** Sign: 316, 318 and 320. Model: nothing.
22. **S1. North suite 331 wrong.** Sign: 331C to 331F along the north windows plus 331A and 331B near the hall. Model: two large rooms on the north side; 331A, 331B and the individual offices are missing.
23. **S1. South suite 301 wrong.** Sign: one large room 301 with two small offices, 301A and 301B, in its north-west part. Model: two large rooms against the south facade, on the opposite side of the wing.
24. **S2. Room 300 and hall areas 3H06, 3H07 and room 327 missing.** No reception counter or walls.
25. **S2. Stairs 3S01 and 3S02 unenclosed.** Treads stop at this floor with no stairwell walls.

## Whole building

26. **S3. Columns.** The signs show a few columns at the edges of the commons and void. Model: six full-height columns in the middle, plus a stray one inside the south stair hall (about x -14.7, y -8.7).
27. **S3. Furniture does not follow rooms.** On the ground level and level 3, desks and tables are placed in open wings where the signs show separate offices.

## What is roughly right

- Footprint with its stepped west and east bays.
- Floor levels for ground and levels 1 to 3.
- Four classrooms on level 1 and four on level 2, each furnished.
- The two-storey void over the commons.
- Elevator shaft and doors on every floor.
- Two stair locations on the west side, with flights connecting ground to level 3.

## Not verifiable

- Door positions and swings, finishes, colours, furniture counts and ceiling heights: the signs and 2022 plans do not settle them.
- Attic and tower interior: no plan.
- Whether the signs match the building as it stands today: they are undated.

## Suggested rebuild order

1. Level 3 partitions from sign 04.
2. Ground level partitions from sign 01, moving the restrooms to 016 to 020.
3. Restrooms on levels 1, 2 and 3.
4. Core rooms (136, 236, 213, 217), vestibules, hall walls and stair enclosures.
5. Columns and furniture.
